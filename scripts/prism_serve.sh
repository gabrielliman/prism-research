#!/usr/bin/env bash
# Start a Prism multi-model server with one command.
#
#   scripts/prism_serve.sh <model-config.json> [extra launch_multi_model_server flags...]
#
# What it does:
#   1. starts redis-server on 127.0.0.1:6379 if nothing answers there (Prism needs Redis >= 6.2);
#   2. registers every model of the config in python/sglang/multi_model/utils/model_info.json
#      (weights size + KV bytes per token, read from the checkpoint; no GPU needed);
#   3. applies a scheduling-policy preset (PRISM_PRESET, see docs/POLICIES.md); any PRISM_* variable you
#      export yourself wins over the preset;
#   4. launches the full Prism server (elastic KV memory, worker pool, model service, global controller)
#      and waits until every model marked "on" in the config is loaded.
# Stop it with Ctrl-C: the server, its workers and the Redis this script started are all stopped.
#
# Settings (environment variables, all optional):
#   PRISM_PRESET          scheduling policy preset (default: idle). One of:
#                           idle | prism-original | throughput | edf | edf-swap-slack | vlt |
#                           residency-vlt | max-slowdown
#   PRISM_PORT            HTTP port (default 30000)
#   PRISM_HOST            bind address (default 0.0.0.0; use 127.0.0.1 to accept local clients only)
#   PRISM_REDIS_PORT      Redis port (default 6379); started here unless a Redis already answers on it
#   PRISM_NUM_GPUS        GPUs to use (default 1)
#   PRISM_WORKERS_PER_GPU engines per GPU = max models resident on one GPU at once (default: number of
#                         models in the config, at most 16)
#   PRISM_MAX_MEM         max GB of weights + KV one engine may use (default min(67.28, 0.84 x GPU memory))
#   PRISM_LOG_DIR         where logs go (default ./prism-logs)
#   PRISM_DECISION_LOG    if set, one JSON line per scheduling cycle is written to this path
#   PRISM_STARTUP_TIMEOUT seconds to wait for the preloaded models (default 900)
set -euo pipefail

if [ $# -lt 1 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
  sed -n '2,30p' "$0" | sed 's/^# \{0,1\}//'; exit 0
fi
CONFIG=$(realpath "$1"); shift
[ -f "$CONFIG" ] || { echo "config not found: $CONFIG" >&2; exit 1; }
REPO=$(cd "$(dirname "$0")/.." && pwd)
PY=${PYTHON:-python3}

PORT=${PRISM_PORT:-30000}
HOST=${PRISM_HOST:-0.0.0.0}
NUM_GPUS=${PRISM_NUM_GPUS:-1}
REDIS_PORT=${PRISM_REDIS_PORT:-6379}
LOG_DIR=$(realpath -m "${PRISM_LOG_DIR:-./prism-logs}"); mkdir -p "$LOG_DIR"
STARTUP_TIMEOUT=${PRISM_STARTUP_TIMEOUT:-900}

# ---------- 0. sanity checks
$PY -c "import sglang.multi_model, kvcached" 2>/dev/null || {
  echo "sglang (this repo) or kvcached is not importable with $PY. Follow docs/INSTALL.md first." >&2; exit 1; }
$PY - "$CONFIG" <<'PY' || exit 1
import json, sys
cfg = json.load(open(sys.argv[1]))
names = [m.get("model_name") for m in cfg]
for m in cfg:
    for k in ("model_name", "model_path", "init_placements"):
        if k not in m:
            sys.exit(f"config error: model entry {m} has no '{k}' (see docs/CONFIGURATION.md)")
if len(set(names)) != len(names):
    sys.exit(f"config error: model_name values must be unique, got {names}")
PY

# ---------- 1. Redis (one per Prism server: two servers must not share a Redis port)
REDIS_PID=""
if command -v redis-cli >/dev/null && redis-cli -p "$REDIS_PORT" ping 2>/dev/null | grep -q PONG; then
  echo "[prism] using the Redis already running on 127.0.0.1:$REDIS_PORT (make sure no other Prism server uses it)"
else
  command -v redis-server >/dev/null || { echo "redis-server not found; install Redis >= 6.2 (docs/INSTALL.md)" >&2; exit 1; }
  redis-server --port "$REDIS_PORT" --bind 127.0.0.1 --save "" --appendonly no > "$LOG_DIR/redis.log" 2>&1 &
  REDIS_PID=$!
  for _ in $(seq 1 40); do redis-cli -p "$REDIS_PORT" ping 2>/dev/null | grep -q PONG && break; sleep 0.25; done
  redis-cli -p "$REDIS_PORT" ping 2>/dev/null | grep -q PONG || { echo "redis-server did not start; see $LOG_DIR/redis.log" >&2; exit 1; }
  echo "[prism] started redis-server on 127.0.0.1:$REDIS_PORT (pid $REDIS_PID)"
fi

# ---------- 2. model sizes (weights GB, KV bytes/token, layers) for the controller
echo "[prism] registering model sizes"
(cd "$REPO" && $PY -m sglang.multi_model.utils.estimate_model_info --write \
  $($PY -c "import json,sys;print(' '.join(sorted({m['model_path'] for m in json.load(open(sys.argv[1]))})))" "$CONFIG"))

# ---------- 3. policy preset. ': ${X:=v}' sets X only if you did not export it yourself.
safety() {  # the safety nets every preset uses (docs/POLICIES.md, "Safety nets")
  export PRISM_ACTIVATION_ACCOUNTING=${PRISM_ACTIVATION_ACCOUNTING:-1}
  export PRISM_DETECT_DEAD_WORKERS=${PRISM_DETECT_DEAD_WORKERS:-1}
  export PRISM_KV_RESERVE_REQS=${PRISM_KV_RESERVE_REQS:-4}
  export PRISM_DEADLOCK_S=${PRISM_DEADLOCK_S:-30}
}
SWAP_TABLE="$REPO/prism_data/c_rot_f14.json"
PRESET=${PRISM_PRESET:-idle}
case "$PRESET" in
  prism-original)  # the rule of the Prism paper: evict a model after 50 s without requests, nothing else
    export PRISM_IDLE_THRESHOLD=${PRISM_IDLE_THRESHOLD:-50} ;;
  idle)
    safety; export PRISM_IDLE_THRESHOLD=${PRISM_IDLE_THRESHOLD:-10} ;;
  throughput)
    safety; export PRISM_EVICTION=throughput PRISM_MIN_RESIDENCY=${PRISM_MIN_RESIDENCY:-10}
    export PRISM_IDLE_THRESHOLD=${PRISM_IDLE_THRESHOLD:-10} ;;
  edf)
    safety; export PRISM_EVICTION=edf PRISM_MIN_RESIDENCY=${PRISM_MIN_RESIDENCY:-10}
    export PRISM_IDLE_THRESHOLD=${PRISM_IDLE_THRESHOLD:-10} ;;
  edf-swap-slack)
    safety; export PRISM_EVICTION=edf PRISM_EDF_COST_AWARE=1 PRISM_MIN_RESIDENCY=${PRISM_MIN_RESIDENCY:-10}
    export PRISM_IDLE_THRESHOLD=${PRISM_IDLE_THRESHOLD:-10} PRISM_CROT_FILE=${PRISM_CROT_FILE:-$SWAP_TABLE} ;;
  vlt)
    safety; export PRISM_EVICTION=lvf PRISM_MIN_RESIDENCY=${PRISM_MIN_RESIDENCY:-10}
    export PRISM_IDLE_THRESHOLD=${PRISM_IDLE_THRESHOLD:-10} ;;
  residency-vlt)
    safety; export PRISM_EVICTION=lvf PRISM_LVF_COST_AWARE=1 PRISM_MIN_RESIDENCY=${PRISM_MIN_RESIDENCY:-10}
    export PRISM_SWAP_PREEMPT=${PRISM_SWAP_PREEMPT:-0} PRISM_SWAP_REARM=${PRISM_SWAP_REARM:-1}
    export PRISM_IDLE_THRESHOLD=${PRISM_IDLE_THRESHOLD:-10} PRISM_CROT_FILE=${PRISM_CROT_FILE:-$SWAP_TABLE} ;;
  max-slowdown)
    safety; export PRISM_EVICTION=slowdown PRISM_MIN_RESIDENCY=${PRISM_MIN_RESIDENCY:-10}
    export PRISM_IDLE_THRESHOLD=${PRISM_IDLE_THRESHOLD:-10} PRISM_CROT_FILE=${PRISM_CROT_FILE:-$SWAP_TABLE} ;;
  *) echo "unknown PRISM_PRESET=$PRESET (see docs/POLICIES.md)" >&2; exit 1 ;;
esac
# the controller decides every min(5 s, idle threshold)
export PRISM_SCHEDULE_INTERVAL=${PRISM_SCHEDULE_INTERVAL:-$($PY -c "print(min(5.0, float('${PRISM_IDLE_THRESHOLD}')))")}
echo "[prism] preset '$PRESET':"; env | grep '^PRISM_' | sort | sed 's/^/    /'

# ---------- 4. launch
N_MODELS=$($PY -c "import json,sys;print(len(json.load(open(sys.argv[1]))))" "$CONFIG")
N_ON=$($PY -c "import json,sys;print(sum(1 for m in json.load(open(sys.argv[1])) for p in m['init_placements'] if p.get('on')))" "$CONFIG")
WORKERS=${PRISM_WORKERS_PER_GPU:-$(( N_MODELS < 16 ? N_MODELS : 16 ))}
if [ -z "${PRISM_MAX_MEM:-}" ]; then
  GPU_GB=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits -i 0 | awk '{printf "%.2f", $1/1024}')
  PRISM_MAX_MEM=$($PY -c "print(round(min(67.28, 0.84 * $GPU_GB), 2))")
fi
# many distinct models in CPU shared memory need more than the usual 1024 open files
ulimit -Sn 65535 2>/dev/null || ulimit -Sn "$(ulimit -Hn)" 2>/dev/null || true

SERVER_LOG="$LOG_DIR/server.log"
echo "[prism] $N_MODELS models ($N_ON preloaded), $NUM_GPUS GPU(s), $WORKERS workers/GPU, max $PRISM_MAX_MEM GB per engine"
echo "[prism] logs: $SERVER_LOG"
cd "$LOG_DIR"
setsid $PY -m sglang.launch_multi_model_server \
  --model-config-file "$CONFIG" --host "$HOST" --port "$PORT" \
  --disable-cuda-graph --disable-radix-cache \
  --enable-cpu-share-memory --enable-elastic-memory --use-kvcached-v0 --max-mem-usage "$PRISM_MAX_MEM" \
  --enable-gpu-scheduler --enable-controller --policy simple-global \
  --enable-model-service --enable-worker-pool --workers-per-gpu "$WORKERS" \
  --num-model-service-workers 4 --num-gpus "$NUM_GPUS" --redis-port "$REDIS_PORT" \
  --log-file "$LOG_DIR/server_file.log" "$@" > "$SERVER_LOG" 2>&1 &
SERVER_PID=$!

stop() {
  trap - EXIT INT TERM
  echo; echo "[prism] stopping server"
  kill -TERM -- "-$SERVER_PID" 2>/dev/null || true
  for _ in $(seq 1 20); do kill -0 "$SERVER_PID" 2>/dev/null || break; sleep 0.5; done
  kill -KILL -- "-$SERVER_PID" 2>/dev/null || true
  [ -n "$REDIS_PID" ] && kill "$REDIS_PID" 2>/dev/null || true
}
trap stop EXIT INT TERM

for i in $(seq 1 $((STARTUP_TIMEOUT / 5))); do
  kill -0 "$SERVER_PID" 2>/dev/null || { echo "[prism] SERVER DIED during start-up; last lines:"; tail -40 "$SERVER_LOG"; exit 1; }
  ready=$(cat "$LOG_DIR"/server*.log 2>/dev/null | grep -c "is fired up and ready to roll" || true)
  if [ "$ready" -ge "$N_ON" ] && curl -sf -o /dev/null "http://127.0.0.1:$PORT/health"; then
    echo "[prism] READY after ~$((i * 5)) s: http://$HOST:$PORT  (models: $(curl -s "http://127.0.0.1:$PORT/get_model_names"))"
    echo "[prism] try:  python3 $REPO/examples/prism/01_first_request.py --url http://127.0.0.1:$PORT"
    break
  fi
  [ "$i" -eq $((STARTUP_TIMEOUT / 5)) ] && { echo "[prism] not ready after ${STARTUP_TIMEOUT}s; see $SERVER_LOG"; exit 1; }
  sleep 5
done
wait "$SERVER_PID"
