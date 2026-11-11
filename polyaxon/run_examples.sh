#!/bin/bash
# Runs the README examples on Polyaxon (see prism_examples.yaml / submit.sh).
# Steps (PRISM_STEPS, default "static elastic prism1"; prism2 needs a 2-GPU job):
#   static  - README example 1: 2 models colocated, static memory, --load-format dummy
#   elastic - README example 2: 2 models colocated, elastic memory (kvcached)
#   prism1  - README example 3 (full Prism flags) on 1 GPU: 1_gpu_2_model_our.json
#   prism2  - README example 3 on 2 GPUs: 8_gpu_18_model_our.json limited to GPUs 0-1 (6 models)
#   overload - example 3 on 1 GPU, 8 models over the memory budget, trace at PRISM_TIME_SCALES
#   ovl_mem / ovl_phases / ovl_kv / ovl_compute / ovl_trace / ovl_mix - real overload scenarios (see the step below)
#   iso_lat - reference latencies of one model alone on the GPU (F2.10, polyaxon/iso_latency.py)
# PRISM_MEMORY_ARBITER=1 turns on the GPU memory arbiter, kvcached fixes and activation reservation
# (multi_model/memory_arbiter.py, kvcached_patches.py); off by default, as they change how memory is shared.
# PRISM_DETECT_DEAD_WORKERS=0 turns off dead-worker detection (on by default: it only acts on a dead worker).
# PRISM_OVL_WORKERS overrides --workers-per-gpu in the ovl_* steps (default: the number of models).
# PRISM_IDLE_THRESHOLD=<s>: the global controller's idle-eviction threshold (default 50 s); the
# controller cycle (PRISM_SCHEDULE_INTERVAL, default 5 s) then defaults to min(5, threshold).
# The README e2e benchmark (no --model-paths) always targets all 18 models, so prism1/2 pass
# --model-paths model_1..N (benchmark.py's subset path) to only send to the models served.
# Redis (install.md step 1) is started once for all steps.
# Gated base models are not in the cluster HF cache, so the configs are copied with the
# same-architecture Instruct variants that are cached there. Everything else is as in the README.
set -u
# Image: gabrielliman/prism (lmsysorg/sglang:v0.3.4.post2-cu121 + install.md steps, docker/prism).
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
RESULTS="${PRISM_RESULTS:-$ROOT/results}"; mkdir -p "$RESULTS"
exec > >(tee -a "$RESULTS/run.log") 2>&1

# PRISM_SUITE=<file>: run several configurations one after another in this job, so they never share
# the node with each other. Each line: <name><TAB><VAR=value ...>; results go to $RESULTS/<name>/.
if [ -n "${PRISM_SUITE:-}" ]; then
  echo "suite $PRISM_SUITE start $(date -u +%FT%TZ)"
  while IFS=$'\t' read -r name vars; do
    [ -z "$name" ] || [[ $name = \#* ]] && continue
    echo; echo "======== suite: $name ($vars) $(date -u +%T) ========"
    eval "env PRISM_SUITE= PRISM_RESULTS='$RESULTS/$name' $vars bash '$ROOT/polyaxon/run_examples.sh'" < /dev/null
    echo "======== suite: $name exit=$? $(date -u +%T) ========"
    if [ -f "$RESULTS/$name/K1_ABORT" ]; then  # D48: a kvcached CUDA driver error ends the whole job
      echo "suite ABORTED after $name: $(cat "$RESULTS/$name/K1_ABORT") $(date -u +%FT%TZ)"; exit 86
    fi
  done < "$PRISM_SUITE"
  echo "suite end $(date -u +%FT%TZ)"
  exit 0
fi

STEPS="${PRISM_STEPS:-static elastic prism1}"; STEPS="${STEPS//,/ }"  # commas or spaces
if [ -n "${PRISM_IDLE_THRESHOLD:-}" ]; then
  export PRISM_IDLE_THRESHOLD
  export PRISM_SCHEDULE_INTERVAL="${PRISM_SCHEDULE_INTERVAL:-$(python3 -c "print(min(5.0, $PRISM_IDLE_THRESHOLD))")}"
fi
STARTUP_TIMEOUT="${PRISM_STARTUP_TIMEOUT:-1200}"
echo "start $(date -u +%FT%TZ) steps: $STEPS  results: $RESULTS"
echo "idle threshold: ${PRISM_IDLE_THRESHOLD:-50 (default)} s, controller cycle: ${PRISM_SCHEDULE_INTERVAL:-5 (default)} s"

pip install -q -e python --no-deps

# The shared cache has no transformers `version.txt`, so transformers 4.46 runs its cache "migration"
# on import. Its tqdm bar creates a multiprocessing lock, which fixes the start method before
# launch_multi_model_server calls set_start_method("spawn") -> "context has already been set".
# Open-files soft limit: the container gives 1024 (hard 524288), and SGLang's set_ulimit() (65535) does not reach the
# multi-model launcher. With 4 distinct models in CPU shared memory (C10: 3B/8B/14B/32B), the launcher passes 1024 open
# descriptors at start-up and dies with EMFILE (F3, job 629687b2: 1011 fds vs 612 for C3). Only matters above 1024.
ulimit -Sn 65535 2>/dev/null || ulimit -Sn "$(ulimit -Hn)" 2>/dev/null || true
echo "open files: soft $(ulimit -Sn) hard $(ulimit -Hn)"
# Use a private HF_HOME of symlinks to the shared models (read-only use) plus that marker file.
SHARED_HUB="${HF_HOME:-/scratch/hpc4ai/hf_cache}/hub"
export HF_HOME=/tmp/hf_home
mkdir -p "$HF_HOME/hub" && echo 1 > "$HF_HOME/hub/version.txt"
for d in "$SHARED_HUB"/models--*; do ln -sfn "$d" "$HF_HOME/hub/$(basename "$d")"; done
echo "HF_HOME=$HF_HOME -> $(ls "$HF_HOME/hub" | grep -c models--) models linked from $SHARED_HUB"
echo "models: $(ls "$HF_HOME/hub" | grep models-- | sed 's/^models--//; s/--/\//' | tr '\n' ' ')"
# host_diag: the node and its memory (kvcached start-up failures depend on load on the node, not on the GPU).
host_diag() {
  echo "host: $(hostname)  $(date -u +%FT%TZ)"
  free -g | head -2
  for f in /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory.current /sys/fs/cgroup/memory/memory.limit_in_bytes \
           /sys/fs/cgroup/memory/memory.usage_in_bytes; do [ -r "$f" ] && echo "$f: $(cat "$f")"; done
  echo "vm.max_map_count: $(cat /proc/sys/vm/max_map_count 2>/dev/null)  ulimit -l: $(ulimit -l)  /dev/shm: $(df -h /dev/shm | tail -1)"
  nvidia-smi --query-gpu=pci.bus_id,memory.used,memory.total --format=csv,noheader
  nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader | wc -l | sed 's/^/GPU processes: /'
}
{ host_diag; nvidia-smi; pip freeze | grep -iE "^(sglang|vllm|torch|flashinfer|kvcached|transformers)"; } > "$RESULTS/environment.txt" 2>&1
cat "$RESULTS/environment.txt"

SERVER_PID=""; REDIS_PID=""
# Each server runs in its own process group (setsid), so stopping it also stops the spawned
# engine/scheduler children: they run as `python3 -c "from multiprocessing.spawn ..."`, hold the
# NCCL ports (server port + 1, + 2, ...: the next example's README port) and GPU memory.
# map_snapshot <tag> (D47 hypothesis 3: per-process limits, vm.max_map_count): one line per process of the server's
# process group with its memory-map count (/proc/<pid>/maps), open fds, RSS and command, then a summary line with the
# largest map count against vm.max_map_count. PRISM_MAP_TRACE=0 turns it (and the 15 s sampler) off. Diagnostic only.
map_snapshot() {
  [ "${PRISM_MAP_TRACE:-1}" = 1 ] && [ -n "$SERVER_PID" ] || return 0
  local p m rows
  echo "== $1 $(date -u +%FT%TZ) vm.max_map_count=$(cat /proc/sys/vm/max_map_count 2>/dev/null)"
  rows=$(for p in $(ps -o pid= -g "$SERVER_PID" 2>/dev/null); do
    m=$(wc -l < "/proc/$p/maps" 2>/dev/null) || continue
    echo "maps=$m pid=$p ppid=$(ps -o ppid= -p "$p" 2>/dev/null | tr -d ' ') fds=$(ls "/proc/$p/fd" 2>/dev/null | wc -l)" \
      "rss_mb=$(( $(ps -o rss= -p "$p" 2>/dev/null || echo 0) / 1024 )) $(tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | cut -c1-90)"
  done | sort -t '=' -k 2,2 -n -r)
  echo "$rows" | head -60
  echo "$rows" | awk -F'[= ]' 'NF > 1 {n++; s += $2; if ($2 > mx) mx = $2}
    END {printf "summary: %d processes, maps max %d sum %d\n", n, mx, s}'
}
MAP_PID=""
# D48 (Gabriel): a kvcached CUDA driver error (K1, the validator's pattern "cuMem... out of memory" in server.log) makes
# the level invalid and, on this node, usually the next ones too, so the job stops at once instead of wasting time:
# k1_abort writes $RESULTS/K1_ABORT, snapshots the memory maps and kills the server and the load generator; no level
# starts after it (start_server), start-up retries stop, and the suite loop exits 86 after this configuration.
# PRISM_K1_ABORT=0 restores the old behaviour (retry, keep going).
K1W_PID=""
k1_aborted() { [ "${PRISM_K1_ABORT:-1}" = 1 ] && [ -f "$RESULTS/K1_ABORT" ]; }
k1_abort() {
  [ "${PRISM_K1_ABORT:-1}" = 1 ] || return 0
  echo "K1 in $1 at $(date -u +%FT%TZ): $(grep -m1 -o 'cuMem[A-Za-z]*' "$RESULTS/$1/server.log" 2>/dev/null) out of memory" \
    > "$RESULTS/K1_ABORT"
  echo "[$1] K1 ABORT: $(cat "$RESULTS/K1_ABORT")"
  map_snapshot "k1_abort" >> "$RESULTS/$1/map_trace.log" 2>&1
  pkill -f "polyaxon/overload_load.py" 2>/dev/null
  [ -n "$SERVER_PID" ] && kill -TERM -- "-$SERVER_PID" 2>/dev/null
  return 0
}
stop_server() {
  [ -n "$MAP_PID" ] && { kill "$MAP_PID" 2>/dev/null; MAP_PID=""; }
  [ -n "$K1W_PID" ] && { kill "$K1W_PID" 2>/dev/null; K1W_PID=""; }
  [ -z "$SERVER_PID" ] && return 0
  kill -TERM -- "-$SERVER_PID" 2>/dev/null
  for _ in $(seq 1 30); do kill -0 -- "-$SERVER_PID" 2>/dev/null || break; sleep 1; done
  kill -KILL -- "-$SERVER_PID" 2>/dev/null
  SERVER_PID=""
  sleep 3
}
# wait_ports_free <port> <n>: wait until port..port+n are bindable (what the server checks).
wait_ports_free() {
  python3 - "$1" "$2" <<'PY2'
import socket, sys, time
p0, n = int(sys.argv[1]), int(sys.argv[2])
def free(p):
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try: s.bind(("", p)); return True
        except OSError: return False
for _ in range(60):
    busy = [p for p in range(p0, p0 + n + 1) if not free(p)]
    if not busy: sys.exit(0)
    time.sleep(1)
print("ports still busy:", busy); sys.exit(1)
PY2
}
cleanup() { stop_server; [ -n "$REDIS_PID" ] && kill "$REDIS_PID" 2>/dev/null; }
trap cleanup EXIT INT TERM

# install.md step 1: every mode talks to redis on localhost:6379 (install.md runs it via docker).
redis-server --port 6379 --save "" --daemonize no > "$RESULTS/redis.log" 2>&1 &
REDIS_PID=$!
for _ in $(seq 1 20); do redis-cli -p 6379 ping 2>/dev/null | grep -q PONG && break; sleep 0.5; done
echo "redis: $(redis-cli -p 6379 ping 2>&1)"

# profile_missing <config>: the GPU scheduler needs every model_path in
# python/sglang/multi_model/utils/model_info.json (weights size + KV cell size). Missing ones are
# estimated from the checkpoint (estimate_model_info.py: no GPU, within ~1% of the profiled values)
# and added to this job's uploaded copy only. profile_model_info.py is not used: its __main__ has a
# fixed model list and rewrites the file, and its vLLM 0.6.3 loader fails on Qwen2 checkpoints.
profile_missing() {
  local cfg=$1; [[ $cfg = /* ]] || cfg="$ROOT/$cfg"
  python3 -m sglang.multi_model.utils.estimate_model_info --write \
    $(python3 -c "import json;print(' '.join(sorted({m['model_path'] for m in json.load(open('$cfg'))})))")
}

# Copy a README config, swapping gated base models for the cached Instruct variants.
make_config() {
  python3 - "$1" "$2" <<'PY'
import json, sys
swap = {"meta-llama/Llama-3.1-8B": "meta-llama/Llama-3.1-8B-Instruct",
        "meta-llama/Llama-3.2-3B": "meta-llama/Llama-3.2-3B-Instruct",
        "meta-llama/Llama-3.2-1B": "meta-llama/Llama-3.2-3B-Instruct"}
cfg = json.load(open(sys.argv[1]))
for m in cfg:
    for k in ("model_path", "tokenizer_path"):
        if k in m:
            m[k] = swap.get(m[k], m[k])
json.dump(cfg, open(sys.argv[2], "w"), indent=2)
print("config", sys.argv[2], [m["model_path"] for m in cfg])
PY
}

# start_server <step> <port> <config> <extra flags...>; waits until every "on" model is ready.
# PRISM_NO_WORKER_POOL=1 drops the worker-pool flags (worker pool, model service, CPU shared-memory
# weights), to compare with and without the worker pool.
backend_args() {
  while [ $# -gt 0 ]; do
    case $1 in
      --enable-cpu-share-memory|--enable-model-service|--enable-worker-pool)
        [ "${PRISM_NO_WORKER_POOL:-0}" = 1 ] || echo "$1" ;;
      --workers-per-gpu|--num-model-service-workers)
        [ "${PRISM_NO_WORKER_POOL:-0}" = 1 ] || { echo "$1"; echo "$2"; }; shift ;;
      *) printf '%s\n' "$1" ;;
    esac
    shift
  done
}

# PRISM_STACK_DUMP_AT="<s> ..." (ovl_* steps, with PRISM_STACK_DUMPS=1; F1.1): <s> seconds into the load, send SIGUSR1
# to every process that registered for stack dumps (python/sglang/multi_model/stack_dump.py); each one appends all
# its threads' stacks to its own file, collected into <level>/stacks/ after the server stops.
stack_dumps() {
  local start=$SECONDS t p
  for t in $PRISM_STACK_DUMP_AT; do
    while [ $((SECONDS - start)) -lt "$t" ]; do sleep 1; done
    echo "[stacks] $(date -u +%T) t=${t}s"
    for p in /dev/shm/prism_stack_"${USER:-prism}"_*.pid; do
      [ -e "$p" ] && kill -USR1 "$(basename "$p" .pid | sed 's/.*_//')" 2>/dev/null
    done
  done
}

collect_stacks() {
  ls /dev/shm/prism_stack_"${USER:-prism}"_*.txt >/dev/null 2>&1 || return 0
  mkdir -p "$RESULTS/$1/stacks"
  mv /dev/shm/prism_stack_"${USER:-prism}"_*.txt "$RESULTS/$1/stacks/"
  rm -f /dev/shm/prism_stack_"${USER:-prism}"_*.pid
}

# PRISM_FAULT (ovl_* steps), injected during the load to test Prism's memory robustness:
#   kill:<model>:<s>         kill -9, <s> seconds into the load, the worker process serving <model>
#   kill_model_service:<s>   kill -9, <s> seconds into the load, the model service (P12)
#   ballast:<s>:<hold>       <s> seconds into the load, a foreign process takes all the free GPU memory
#                            (down to 1 GB) for <hold> seconds, then frees it
fault_inject() {
  local lvl=$1 f; IFS=: read -r -a f <<< "$PRISM_FAULT"
  case ${f[0]} in
    kill)
      sleep "${f[2]}"
      local w pid
      w=$(grep -o "Assign worker [0-9]* to ${f[1]}\." "$RESULTS/$lvl/server_file.log.gpu_scheduler.log" | tail -1 | awk '{print $3}')
      pid=$(cat "/dev/shm/prism_gpu0_worker${w}_${USER:-prism}.pid" 2>/dev/null)
      echo "[fault] $(date -u +%T) t=${f[2]}s kill -9 worker $w (${f[1]}), pid $pid"
      [ -n "$pid" ] && kill -9 "$pid" ;;
    kill_model_service)
      sleep "${f[1]}"
      pid=$(cat "/dev/shm/prism_model_service0_${USER:-prism}.pid" 2>/dev/null)
      echo "[fault] $(date -u +%T) t=${f[1]}s kill -9 model service, pid $pid"
      [ -n "$pid" ] && kill -9 "$pid" ;;
    ballast)
      sleep "${f[1]}"
      echo "[fault] $(date -u +%T) t=${f[1]}s ballast for ${f[2]}s"
      python3 - "${f[2]}" <<'PY'
import sys, time, torch
held = []
while True:
    free, _ = torch.cuda.mem_get_info()
    if free < 1.5 * (1 << 30):
        break
    held.append(torch.empty(int(min(free - (1 << 30), 4 << 30)), dtype=torch.uint8, device="cuda"))
print(f"[fault] ballast holds {sum(t.numel() for t in held) / (1 << 30):.1f} GB", flush=True)
time.sleep(float(sys.argv[1]))
PY
      echo "[fault] $(date -u +%T) ballast freed" ;;
  esac
}

# start_server: up to PRISM_START_ATTEMPTS (3) tries. A failed start (no request sent yet) is torn down and
# retried; each failed attempt's logs are kept as server*.attemptN.log, with host_diag in startup_diag.log.
# health_gate: before a server starts, check that the node can start Prism's workers: PRISM_HEALTH_PROCS (10)
# processes initialize kvcached at once (polyaxon/kvcached_probe.py --parallel). Some periods the node fails
# this with an empty GPU (cuMemSetAccess out of memory), and runs then also lose workers under load; wait
# PRISM_HEALTH_RETRY_S (300 s) and check again, up to PRISM_HEALTH_WAIT_S (7200 s), then give up the level so no
# data comes from an unhealthy node. PRISM_HEALTH_PROCS=0 turns it off.
health_gate() {
  local step=$1 t0=$SECONDS
  [ "${PRISM_HEALTH_PROCS:-10}" -gt 0 ] || return 0
  mkdir -p "$RESULTS/$step"
  while true; do
    if python3 polyaxon/kvcached_probe.py --parallel "${PRISM_HEALTH_PROCS:-10}" >> "$RESULTS/$step/health.log" 2>&1; then
      echo "[$step] node healthy ($(tail -1 "$RESULTS/$step/health.log"))"; return 0
    fi
    { echo "== unhealthy $(date -u +%FT%TZ)"; host_diag; } >> "$RESULTS/$step/health.log" 2>&1
    if [ $((SECONDS - t0)) -ge "${PRISM_HEALTH_WAIT_S:-7200}" ]; then
      echo "[$step] NODE UNHEALTHY for $((SECONDS - t0)) s; skipping"; return 1
    fi
    echo "[$step] node unhealthy (kvcached start-up check failed); waiting ${PRISM_HEALTH_RETRY_S:-300} s"
    sleep "${PRISM_HEALTH_RETRY_S:-300}"
  done
}

# V14 (F2.2): one node health check right after a level (no waiting), in health_after.log; PRISM_HEALTH_AFTER=0 skips.
health_after() {
  local step=$1
  k1_aborted && return 0  # D48: the job is stopping
  [ "${PRISM_HEALTH_AFTER:-1}" = 1 ] && [ "${PRISM_HEALTH_PROCS:-10}" -gt 0 ] || return 0
  if python3 polyaxon/kvcached_probe.py --parallel "${PRISM_HEALTH_PROCS:-10}" >> "$RESULTS/$step/health_after.log" 2>&1; then
    echo "[$step] node healthy after the level"
  else
    { echo "== unhealthy after the level $(date -u +%FT%TZ)"; host_diag; } >> "$RESULTS/$step/health_after.log" 2>&1
    echo "[$step] NODE UNHEALTHY after the level"
  fi
}

start_server() {
  local step=$1 k
  k1_aborted && { echo "[$step] skipped: job aborted by K1 (D48)"; return 1; }
  health_gate "$step" || return 1
  for k in $(seq 1 "${PRISM_START_ATTEMPTS:-3}"); do
    start_server_once "$@" && return 0
    { echo "== attempt $k failed"; host_diag; } >> "$RESULTS/$step/startup_diag.log" 2>&1
    k1_aborted && { for f in "$RESULTS/$step"/server*.log; do [[ $f == *attempt* ]] || mv "$f" "${f%.log}.attempt$k.log"; done
      echo "[$step] no retry: K1 (D48)"; return 1; }
    for f in "$RESULTS/$step"/server*.log; do [[ $f == *attempt* ]] || mv "$f" "${f%.log}.attempt$k.log"; done
    echo "[$step] start attempt $k failed; retrying"
    sleep 20
  done
  return 1
}

start_server_once() {
  local step=$1 port=$2 cfg=$3; shift 3
  mapfile -t args < <(backend_args "$@"); set -- "${args[@]}"
  # F6.P16: PRISM_CHUNKED_PREFILL_SIZE=<tokens> (stress test only; unset = the server default, 8192) makes chunked
  # prefills, and so a request half-way through one at a deactivation, much more frequent.
  [ -n "${PRISM_CHUNKED_PREFILL_SIZE:-}" ] && set -- "$@" --chunked-prefill-size "$PRISM_CHUNKED_PREFILL_SIZE"
  local n_on; n_on=$(python3 -c "import json;print(sum(any(p['on'] for p in m['init_placements']) for m in json.load(open('$cfg'))))")
  mkdir -p "$RESULTS/$step"
  wait_ports_free "$port" 8 || return 1
  # F2.1: the controller's decision log, one JSON line per cycle (PRISM_DECISION_LOG= empty turns it off, F2.8)
  PRISM_DECISION_LOG="${PRISM_DECISION_LOG-$RESULTS/$step/decisions.jsonl}" \
  setsid python3 -m sglang.launch_multi_model_server --model-config-file "$cfg" \
    --host 127.0.0.1 --port "$port" "$@" --log-file "$RESULTS/$step/server_file.log" \
    > "$RESULTS/$step/server.log" 2>&1 &
  SERVER_PID=$!
  if [ "${PRISM_MAP_TRACE:-1}" = 1 ]; then  # D47: memory-map counts every 15 s until stop_server
    { while sleep 15; do map_snapshot "t"; done; } >> "$RESULTS/$step/map_trace.log" 2>&1 &
    MAP_PID=$!
  fi
  if [ "${PRISM_K1_ABORT:-1}" = 1 ]; then  # D48: watch for K1 while this server lives (start-up and the level)
    { while sleep 5; do
        grep -q "cuMem.*out of memory" "$RESULTS/$step/server.log" 2>/dev/null && { k1_abort "$step"; break; }
      done; } &
    K1W_PID=$!
  fi
  # PRISM_FD_TRACE=1 (F3, C10 start-up EMFILE): every 5 s of start-up, open file descriptors of the launcher and of each
  # child (fd_trace.log), plus the shell's and the launcher's RLIMIT_NOFILE. Diagnostic only.
  [ "${PRISM_FD_TRACE:-0}" = 1 ] && { echo "shell nofile soft $(ulimit -Sn) hard $(ulimit -Hn)"; sleep 2;
    grep -i 'open files' /proc/$SERVER_PID/limits; } >> "$RESULTS/$step/fd_trace.log" 2>&1
  for i in $(seq 1 $((STARTUP_TIMEOUT / 5))); do
    if [ "${PRISM_FD_TRACE:-0}" = 1 ]; then
      { printf 't=%ss' $((i * 5)); for p in $SERVER_PID $(pgrep -P $SERVER_PID) $(pgrep -f 'sglang' | head -40); do
          printf ' %s:%s' "$p" "$(ls /proc/$p/fd 2>/dev/null | wc -l)"; done | tr ' ' '\n' | sort -u | tr '\n' ' '; echo;
        grep -i 'open files' /proc/$SERVER_PID/limits 2>/dev/null | head -1; } >> "$RESULTS/$step/fd_trace.log" 2>&1
    fi
    kill -0 $SERVER_PID 2>/dev/null || { echo "[$step] SERVER DIED"; tail -60 "$RESULTS/$step/server.log"; stop_server; return 1; }
    # kvcached aborts a worker at start-up (cuMem* out of memory): the server never becomes ready, fail fast
    if grep -q "cuMem.*out of memory" "$RESULTS/$step/server.log" 2>/dev/null; then
      echo "[$step] kvcached failed at start-up"; grep -m2 "cuMem" "$RESULTS/$step/server.log"
      map_snapshot "kvcached_failed_at_startup" >> "$RESULTS/$step/map_trace.log" 2>&1
      [ -f "$RESULTS/K1_ABORT" ] || k1_abort "$step"; stop_server; return 1
    fi
    ready=$(cat "$RESULTS/$step"/server*.log 2>/dev/null | grep -c "is fired up and ready to roll")
    if [ "$ready" -ge "$n_on" ] && curl -sf -o /dev/null "http://127.0.0.1:$port/health"; then
      echo "[$step] server ready in ~$((i * 5))s ($ready/$n_on models)"; return 0
    fi
    sleep 5
  done
  echo "[$step] SERVER NOT READY after ${STARTUP_TIMEOUT}s"; tail -60 "$RESULTS/$step/server.log"; stop_server; return 1
}

run_bench() {
  local step=$1; shift
  mkdir -p "$RESULTS/$step"
  echo "[$step] benchmark: $*"
  (cd benchmark/multi-model && timeout -k 30 "${BENCH_TIMEOUT:-0}" python3 benchmark.py "$@" \
      --results-path "$RESULTS/$step/benchmark-results" --request-path "$RESULTS/$step/output-requests") \
    > "$RESULTS/$step/benchmark.log" 2>&1
  local rc=$?
  [ $rc = 124 ] && echo "[$step] BENCHMARK TIMEOUT after ${BENCH_TIMEOUT}s"
  echo "[$step] benchmark exit=$rc"; tail -40 "$RESULTS/$step/benchmark.log"
  return $rc
}

CFG_DIR="$RESULTS/configs"; mkdir -p "$CFG_DIR"
declare -A STATUS
for step in $STEPS; do
  echo; echo "################ $step $(date -u +%T) ################"
  case $step in
    static)
      make_config benchmark/multi-model/model_configs/1_gpu_2_model_colocate_static.json "$CFG_DIR/static.json"
      start_server static 30000 "$CFG_DIR/static.json" \
          --disable-cuda-graph --disable-radix-cache --load-format dummy \
        && run_bench static --base-url http://127.0.0.1:30000 --num-models 2 \
             --model-paths model_1 model_2 --exp-name static_baseline --req-rate 10 --seed 42
      ;;
    elastic)
      make_config benchmark/multi-model/model_configs/1_gpu_2_model_colocate_elastic.json "$CFG_DIR/elastic.json"
      start_server elastic 30001 "$CFG_DIR/elastic.json" \
          --disable-cuda-graph --disable-radix-cache --enable-elastic-memory --use-kvcached-v0 \
        && run_bench elastic --base-url http://127.0.0.1:30001 --num-models 2 \
             --model-paths model_1 model_2 --exp-name elastic_memory --enable-elastic-memory \
             --req-rate 10 --seed 42
      ;;
    prism1|prism2)
      # README example 3 (full Prism flags) on 1 or 2 GPUs. 1 GPU: the repo's 1_gpu_2_model_our.json.
      # 2 GPUs: the README's 8_gpu_18_model_our.json restricted to its GPU 0 and 1 placements
      # (3 models per GPU), renamed model_1..model_6 for the benchmark.
      ngpu=${step#prism}
      if [ "$ngpu" = 1 ]; then
        make_config benchmark/multi-model/model_configs/1_gpu_2_model_our.json "$CFG_DIR/$step.json"
      else
        python3 - benchmark/multi-model/model_configs/8_gpu_18_model_our.json "$CFG_DIR/$step.src.json" "$ngpu" <<'PY2'
import json, sys
cfg = [m for m in json.load(open(sys.argv[1]))
       if m["init_placements"][0]["gpu_ids"][0] < int(sys.argv[3])]
cfg.sort(key=lambda m: m["init_placements"][0]["gpu_ids"][0])
for i, m in enumerate(cfg):
    m["model_name"] = f"model_{i + 1}"
json.dump(cfg, open(sys.argv[2], "w"), indent=2)
PY2
        make_config "$CFG_DIR/$step.src.json" "$CFG_DIR/$step.json"
      fi
      nmod=$(python3 -c "import json;print(len(json.load(open('$CFG_DIR/$step.json'))))")
      models=$(seq -f "model_%g" 1 "$nmod" | tr '\n' ' ')
      python3 -c "import json;[print(' ', m['model_name'], m['model_path'], m['init_placements'][0]['gpu_ids']) for m in json.load(open('$CFG_DIR/$step.json'))]"
      start_server "$step" 30002 "$CFG_DIR/$step.json" \
          --disable-cuda-graph --disable-radix-cache --enable-cpu-share-memory \
          --enable-elastic-memory --use-kvcached-v0 --max-mem-usage 67.28 \
          --enable-gpu-scheduler --enable-controller --policy simple-global \
          --enable-model-service --enable-worker-pool --workers-per-gpu 4 \
          --num-model-service-workers 4 --num-gpus "$ngpu" \
        && run_bench "$step" --base-url http://127.0.0.1:30002 --num-models "$nmod" --num-gpus "$ngpu" \
             --model-paths $models \
             --exp-name "prism_full_${ngpu}gpu" --e2e-benchmark --real-trace ./real_trace.pkl \
             --time-scale 1 --replication 1
      ;;
    cmp_overhead)
      # Prism's own overhead: Llama-3.2-3B (model_2 of compare_2_model.json) behind Prism (static 20 GB
      # pool, eager, no prefix cache) vs. upstream SGLang 0.3.4.post2 (/sgl-workspace/sglang in the
      # image) with the same settings.
      cfg="$CFG_DIR/compare.json"; cp polyaxon/configs/compare_2_model.json "$cfg"
      model=model_2; hf=meta-llama/Llama-3.2-3B-Instruct; tokens=187000  # 112 KiB/token
      start_server "$step" 30004 "$cfg" --disable-cuda-graph --disable-radix-cache || { STATUS[$step]=1; continue; }
      python3 polyaxon/compare/overhead.py prism 30004 $model "$RESULTS/$step/prism.json"; rc=$?
      stop_server
      wait_ports_free 30005 1
      PYTHONPATH=/sgl-workspace/sglang/python setsid python3 -m sglang.launch_server \
        --model-path $hf --port 30005 --disable-cuda-graph \
        --disable-radix-cache --max-total-tokens $tokens --chunked-prefill-size 8192 \
        > "$RESULTS/$step/engine_serve.log" 2>&1 &
      SERVER_PID=$!
      for _ in $(seq 1 120); do curl -sf -o /dev/null http://127.0.0.1:30005/health && break; sleep 5; done
      python3 polyaxon/compare/overhead.py sglang 30005 $model "$RESULTS/$step/engine.json" || rc=1
      [ $rc = 0 ]
      ;;
    wp_test)
      # Worker pool semantics (polyaxon/test_worker_pool.py): README worker-pool flags without the global
      # controller, so only the test moves models. PRISM_WP_GPUS=2 adds the migration check.
      ngpu=${PRISM_WP_GPUS:-1}
      cp polyaxon/configs/worker_pool_test.json "$CFG_DIR/$step.json"
      start_server "$step" 30006 "$CFG_DIR/$step.json" --disable-cuda-graph --disable-radix-cache \
          --enable-cpu-share-memory --enable-elastic-memory --use-kvcached-v0 --enable-gpu-scheduler \
          --enable-model-service --enable-worker-pool --workers-per-gpu 2 --num-gpus "$ngpu" \
        && { python3 polyaxon/test_worker_pool.py 30006 "$ngpu" 2>&1 | tee "$RESULTS/$step/test_worker_pool.log"; \
             [ "${PIPESTATUS[0]}" = 0 ]; }
      ;;
    switch_static|switch_elastic)
      # Model switching (activate/deactivate, RECOMPUTE/RETURN preemption, resize) on the static and
      # elastic README configs with real weights: polyaxon/test_switching.py.
      mode=${step#switch_}
      make_config benchmark/multi-model/model_configs/1_gpu_2_model_colocate_$mode.json "$CFG_DIR/$step.json"
      extra=(); [ "$mode" = elastic ] && extra=(--enable-elastic-memory --use-kvcached-v0)
      start_server "$step" 30003 "$CFG_DIR/$step.json" --disable-cuda-graph --disable-radix-cache "${extra[@]}" \
        && { python3 polyaxon/test_switching.py 30003 $([ "$mode" = elastic ] && echo --elastic) \
               2>&1 | tee "$RESULTS/$step/test_switching.log"; [ "${PIPESTATUS[0]}" = 0 ]; }
      ;;
    overload)
      # Example 3 (README Prism flags) on 1 GPU under memory + load overload: 8 models whose weights
      # (~80 GB) exceed the README budget (--max-mem-usage 67.28), 4 of them initially off, and the
      # real trace replayed at PRISM_TIME_SCALES (1 = real time, 0.1 = 10x faster). Fresh server per level.
      # --workers-per-gpu 8 (README: 4): with 4 workers and 4 models initially on, activating a 5th model
      # fails in worker_pool.handle_activate_model ("No idle worker"), the failure is never reported to the
      # global controller (gpu_scheduler.py ~297), which keeps the model ACTIVE and its requests hang.
      cfg=polyaxon/configs/1_gpu_8_model_overload.json
      cp "$cfg" "$CFG_DIR/overload.json"
      profile_missing "$cfg" || { echo "[overload] PROFILING FAILED"; STATUS[$step]=1; stop_server; continue; }
      models=$(seq -f "model_%g" 1 8 | tr '\n' ' ')
      rc=0
      for ts in ${PRISM_TIME_SCALES:-1 0.5 0.25 0.1}; do
        lvl="overload/ts$ts"
        # Trace span is 600 s at 1x; allow that plus 10 min to drain, so a stuck level can't block the rest.
        BENCH_TIMEOUT=$(python3 -c "print(int(600 * $ts + 600))")
        echo "---- $lvl $(date -u +%T)"
        { start_server "$lvl" 30002 "$CFG_DIR/overload.json" \
            --disable-cuda-graph --disable-radix-cache --enable-cpu-share-memory \
            --enable-elastic-memory --use-kvcached-v0 --max-mem-usage 67.28 \
            --enable-gpu-scheduler --enable-controller --policy simple-global \
            --enable-model-service --enable-worker-pool --workers-per-gpu "${PRISM_WORKERS_PER_GPU:-8}" \
            --num-model-service-workers 4 --num-gpus 1 \
          && run_bench "$lvl" --base-url http://127.0.0.1:30002 --num-models 8 --num-gpus 1 \
               --model-paths $models --exp-name "prism_overload_ts$ts" --e2e-benchmark \
               --real-trace ./real_trace.pkl --time-scale "$ts" --replication 1; } || rc=1
        stop_server
      done
      [ $rc = 0 ]
      ;;
    iso_lat)
      # F2.10/F2.4: reference latencies of PRISM_OVL_MODEL alone and resident on the GPU, with the ovl_* server flags
      # (polyaxon/iso_latency.py: TTFT by prompt length, batched prefill bursts, TPOT with 1 and 8 streams).
      # PRISM_ISO_REPS levels (r1, r2, ...), each with a fresh server.
      M="${PRISM_OVL_MODEL:-meta-llama/Llama-3.1-8B-Instruct}"
      python3 - "$CFG_DIR/$step.json" "$M" "${PRISM_OVL_POOL:-10}" <<'PY3'
import json, sys
out, path, pool = sys.argv[1], sys.argv[2], float(sys.argv[3])
json.dump([{"model_name": "model_1", "model_path": path, "tokenizer_path": path, "tp_size": 1,
            "init_placements": [{"gpu_ids": [0], "on": True, "max_memory_pool_size": pool}]}], open(out, "w"), indent=2)
PY3
      profile_missing "$CFG_DIR/$step.json" || { echo "[$step] PROFILING FAILED"; STATUS[$step]=1; continue; }
      rc=0
      for k in $(seq 1 "${PRISM_ISO_REPS:-5}"); do
        lvl="$step/r$k"
        echo "---- $lvl $(date -u +%T)"
        mkdir -p "$RESULTS/$lvl"
        if start_server "$lvl" 30002 "$CFG_DIR/$step.json" \
            --disable-cuda-graph --disable-radix-cache --enable-cpu-share-memory \
            --enable-elastic-memory --use-kvcached-v0 --max-mem-usage "${PRISM_OVL_MAX_MEM:-67.28}" \
            --enable-gpu-scheduler --enable-controller --policy simple-global \
            --enable-model-service --enable-worker-pool --workers-per-gpu 1 \
            --num-model-service-workers 4 --num-gpus 1; then
          nvidia-smi --query-gpu=timestamp,memory.used,memory.total,utilization.gpu --format=csv,nounits -lms 1000 \
            > "$RESULTS/$lvl/gpu.csv" 2>/dev/null &
          SMI_PID=$!
          timeout -k 30 1800 python3 polyaxon/iso_latency.py --base-url http://127.0.0.1:30002 --model model_1 \
            --out "$RESULTS/$lvl" > "$RESULTS/$lvl/load.log" 2>&1 || rc=1
          kill $SMI_PID 2>/dev/null
          tail -n 2 "$RESULTS/$lvl/load.log"
        else
          rc=1
        fi
        stop_server
        health_after "$lvl"
      done
      [ $rc = 0 ]
      ;;
    ovl_mem|ovl_phases|ovl_kv|ovl_compute|ovl_trace|ovl_trace_big|ovl_mix|ovl_zipf|ovl_bursty|ovl_diurnal|ovl_classes|ovl_sizes|ovl_tr_azfn|ovl_tr_azllm|ovl_tr_burst|ovl_tr_lmsys|ovl_h_unif|ovl_h_g09|ovl_h_g21|ovl_h_p09|ovl_h_p21|ovl_h_real|ovl_h_g09b)
      # Real overload scenarios on 1 GPU (README example 3 flags, workers-per-gpu = number of models).
      # Load: polyaxon/overload_load.py (open loop, uniform popularity, deadline = duration + drain;
      # requests still pending at the deadline are recorded as unserved). Each level: fresh server and
      # nvidia-smi sampled every second (gpu.csv), so the overload can be checked against the GPU.
      #   ovl_mem     N x PRISM_OVL_MODEL whose weights exceed the GPU, all models sending all the time
      #   ovl_phases  same models in 2 groups taking turns every PRISM_OVL_PHASE s (time sharing)
      #   ovl_kv      4 models that fit, long prompts/outputs: KV demand beyond the free memory
      #   ovl_compute 2 models, sustained rate beyond what the GPU decodes
      #   ovl_trace   8 x PRISM_OVL_MODEL (weights exceed the GPU) under Prism's e2e benchmark trace
      #               (real_trace.pkl, as benchmark.py --e2e-benchmark); levels are time scales (ts<s>)
      #   ovl_trace_big N x PRISM_OVL_MODEL (default 12, 6 on), each fed by one of the N most requested adapters
      #               of the whole real_trace.pkl (1275 requests at time scale 1): real memory overload with the
      #               trace's popularity and phases; levels are time scales (ts<s>)
      #   ovl_mix     two model sizes: 8 x PRISM_OVL_MODEL at the level's rate + 2 x PRISM_OVL_MODEL2 (smaller)
      #               at PRISM_OVL_RATE2 (fewer tokens/s than an 8B, more per GB), 5 + 2 on, ~132 GB of weights.
      #               At most 10 models: 14 workers hang at start-up (kvcached cuMemSetAccess out of memory).
      # F3 catalogue (PLANO_AGENTE.md section 5, polyaxon/workloads.py; lengths: the Azure LLM 2023 conversation
      # trace, polyaxon/traces/L_azllm_conv.csv.gz, capped at 4096/1024 tokens, unless PRISM_OVL_LOAD overrides):
      #   ovl_zipf    C6: 10 x 8B (6 on), Zipf(1) popularity whose ranks rotate (one adjacent swap every
      #               PRISM_OVL_DRIFT s, default 60); level = TOTAL rate (rate<R>), 600 s
      #   ovl_bursty  C7: 10 x 8B (6 on), per model on/off MMPP (IPP: mean on 10 s, off 20 s, CV 2.5); level = mean
      #               rate per model, 600 s
      #   ovl_diurnal C8: 10 x 8B (6 on), total rate R (1 - 0.8 cos(2 pi t / 1200)), Zipf(1) fixed popularity; one
      #               compressed day of 1200 s; level = mean TOTAL rate
      #   ovl_classes C9: C1 (PRISM_OVL_CLASS_BASE=mem, default) or C6 (=zipf) with a fraction
      #               PRISM_OVL_BATCH_FRAC (default 0.3) of batch requests: TTFT SLO PRISM_OVL_BATCH_TTFT (60 s), no
      #               TPOT limit (D19); interactive requests keep the step's SLO (S1, or PRISM_OVL_SLO_SPEC)
      #   ovl_sizes   C10: PRISM_OVL_GROUPS="path:count:on ..." (default 2 x 3B, 3 x 8B, 2 x Qwen2.5-14B,
      #               1 x Qwen2.5-32B; ~181 GB of weights), all models at the level's rate, Poisson, 600 s
      #   ovl_h_*     F14.3 H workloads (D61, D63): the mix15 (15 models, 1B-32B), one entry per model in
      #               polyaxon/configs/h_workloads.json (path, popularity share, initially on, burst); level = TOTAL rate
      #               (default 2 4), split by the shares (workloads.py --pattern shares), Poisson, 600 s; ovl_h_g09b:
      #               the 1-3B models in on/off bursts (C7's IPP)
      #   ovl_tr_*    T3 azfn / T4 azllm / T5 burst / T2 lmsys: 12 x 8B (6 on), normalized trace
      #               polyaxon/traces/<T>.csv.gz (polyaxon/trace_adapt.py), entity rank i -> model_i; level = time
      #               scale (ts<s>, window 600 s x s)
      M="${PRISM_OVL_MODEL:-meta-llama/Llama-3.1-8B-Instruct}"
      M2="${PRISM_OVL_MODEL2:-meta-llama/Llama-3.2-3B-Instruct}"; n2=0; on2=0
      kind=per_model; groups_spec=
      LEN="--lengths empirical:polyaxon/traces/L_azllm_conv.csv.gz --max-prompt 4096 --max-output 1024"
      TRACES=polyaxon/traces
      case $step in
        ovl_mem)     n=${PRISM_OVL_N:-10}; on=${PRISM_OVL_ON:-6}; pool=${PRISM_OVL_POOL:-10}
                     rates=${PRISM_OVL_RATES:-0.2 0.5}; dur=${PRISM_OVL_DURATION:-300}; drain=${PRISM_OVL_DRAIN:-300}
                     load="--input-range 256 1024 --output-range 128 512" ;;
        ovl_phases)  n=${PRISM_OVL_N:-10}; on=${PRISM_OVL_ON:-5}; pool=${PRISM_OVL_POOL:-10}
                     rates=${PRISM_OVL_RATES:-0.5}; dur=${PRISM_OVL_DURATION:-600}; drain=${PRISM_OVL_DRAIN:-300}
                     load="--input-range 256 1024 --output-range 128 512 --groups 2 --phase ${PRISM_OVL_PHASE:-150}" ;;
        ovl_kv)      n=${PRISM_OVL_N:-4}; on=$n; pool=${PRISM_OVL_POOL:-40}
                     rates=${PRISM_OVL_RATES:-0.25 0.5 1}; dur=${PRISM_OVL_DURATION:-180}; drain=${PRISM_OVL_DRAIN:-600}
                     load="--input-range 2048 4096 --output-range 1024 2048" ;;
        ovl_compute) n=${PRISM_OVL_N:-2}; on=$n; pool=${PRISM_OVL_POOL:-30}  # pool: KV cap per model (GB)
                     rates=${PRISM_OVL_RATES:-5 12.5 25 50}; dur=${PRISM_OVL_DURATION:-120}; drain=${PRISM_OVL_DRAIN:-300}
                     load="--input-range 256 768 --output-range 128 384" ;;
        ovl_trace)   n=${PRISM_OVL_N:-8}; on=${PRISM_OVL_ON:-6}; pool=${PRISM_OVL_POOL:-10}
                     rates=${PRISM_OVL_RATES:-1 0.5 0.25}; dur=; drain=${PRISM_OVL_DRAIN:-300}
                     load="--real-trace benchmark/multi-model/real_trace.pkl" ;;
        ovl_trace_big) n=${PRISM_OVL_N:-12}; on=${PRISM_OVL_ON:-6}; pool=${PRISM_OVL_POOL:-10}
                     rates=${PRISM_OVL_RATES:-1 0.5}; dur=; drain=${PRISM_OVL_DRAIN:-300}
                     load="--real-trace benchmark/multi-model/real_trace.pkl --trace-adapters $n" ;;
        ovl_mix)     n=${PRISM_OVL_N:-8}; on=${PRISM_OVL_ON:-5}; n2=${PRISM_OVL_N2:-2}; on2=${PRISM_OVL_ON2:-2}
                     pool=${PRISM_OVL_POOL:-10}
                     rates=${PRISM_OVL_RATES:-0.2}; dur=${PRISM_OVL_DURATION:-300}; drain=${PRISM_OVL_DRAIN:-300}
                     load="--input-range 256 1024 --output-range 128 512 --model-rates $(for i in $(seq $((n + 1)) $((n + n2))); do printf 'model_%s=%s ' "$i" "${PRISM_OVL_RATE2:-0.12}"; done)" ;;
        ovl_zipf)    n=${PRISM_OVL_N:-10}; on=${PRISM_OVL_ON:-6}; pool=${PRISM_OVL_POOL:-10}; kind=total
                     rates=${PRISM_OVL_RATES:-2}; dur=${PRISM_OVL_DURATION:-600}; drain=${PRISM_OVL_DRAIN:-300}
                     load="--pattern zipf_drift --zipf-alpha ${PRISM_OVL_ALPHA:-1} --drift-period ${PRISM_OVL_DRIFT:-60} $LEN" ;;
        ovl_bursty)  n=${PRISM_OVL_N:-10}; on=${PRISM_OVL_ON:-6}; pool=${PRISM_OVL_POOL:-10}
                     rates=${PRISM_OVL_RATES:-0.2}; dur=${PRISM_OVL_DURATION:-600}; drain=${PRISM_OVL_DRAIN:-300}
                     load="--pattern bursty --burst-on ${PRISM_OVL_BURST_ON:-10} --burst-off ${PRISM_OVL_BURST_OFF:-20} $LEN" ;;
        ovl_diurnal) n=${PRISM_OVL_N:-10}; on=${PRISM_OVL_ON:-6}; pool=${PRISM_OVL_POOL:-10}; kind=total
                     rates=${PRISM_OVL_RATES:-2}; dur=${PRISM_OVL_DURATION:-1200}; drain=${PRISM_OVL_DRAIN:-300}
                     load="--pattern diurnal --zipf-alpha ${PRISM_OVL_ALPHA:-1} --diurnal-amp ${PRISM_OVL_AMP:-0.8} --diurnal-period ${PRISM_OVL_DAY:-1200} $LEN" ;;
        ovl_classes) n=${PRISM_OVL_N:-10}; on=${PRISM_OVL_ON:-6}; pool=${PRISM_OVL_POOL:-10}
                     dur=${PRISM_OVL_DURATION:-300}; drain=${PRISM_OVL_DRAIN:-300}
                     cls="--batch-frac ${PRISM_OVL_BATCH_FRAC:-0.3} --batch-slo-ttft ${PRISM_OVL_BATCH_TTFT:-60}"
                     if [ "${PRISM_OVL_CLASS_BASE:-mem}" = zipf ]; then
                       kind=total; rates=${PRISM_OVL_RATES:-2}; dur=${PRISM_OVL_DURATION:-600}
                       load="--pattern zipf_drift --zipf-alpha ${PRISM_OVL_ALPHA:-1} --drift-period ${PRISM_OVL_DRIFT:-60} $LEN $cls"
                     else
                       rates=${PRISM_OVL_RATES:-0.2}; load="--input-range 256 1024 --output-range 128 512 $cls"
                     fi ;;
        ovl_sizes)   pool=${PRISM_OVL_POOL:-10}
                     groups_spec="${PRISM_OVL_GROUPS:-meta-llama/Llama-3.2-3B-Instruct:2:2 meta-llama/Llama-3.1-8B-Instruct:3:2 Qwen/Qwen2.5-14B-Instruct:2:1 Qwen/Qwen2.5-32B-Instruct:1:0}"
                     n=0; on=0; for g in $groups_spec; do IFS=: read -r _ c o <<< "$g"; n=$((n + c)); on=$((on + o)); done
                     rates=${PRISM_OVL_RATES:-0.2}; dur=${PRISM_OVL_DURATION:-600}; drain=${PRISM_OVL_DRAIN:-300}
                     load="$LEN" ;;
        ovl_h_*)     pool=${PRISM_OVL_POOL:-10}; kind=total
                     hw=$(python3 polyaxon/h_workload_args.py "${PRISM_H_WORKLOADS:-polyaxon/configs/h_workloads.json}" "$step") \
                       || { echo "[$step] no H workload definition"; STATUS[$step]=1; continue; }
                     groups_spec=$(sed -n 1p <<< "$hw"); shares=$(sed -n 2p <<< "$hw"); burst=$(sed -n 3p <<< "$hw")
                     n=0; on=0; for g in $groups_spec; do IFS=: read -r _ c o <<< "$g"; n=$((n + c)); on=$((on + o)); done
                     rates=${PRISM_OVL_RATES:-2 4}; dur=${PRISM_OVL_DURATION:-600}; drain=${PRISM_OVL_DRAIN:-300}
                     load="--pattern shares --model-shares $shares ${burst:+--burst-models $burst} $LEN" ;;
        ovl_tr_*)    n=${PRISM_OVL_N:-12}; on=${PRISM_OVL_ON:-6}; pool=${PRISM_OVL_POOL:-10}; kind=ts
                     rates=${PRISM_OVL_RATES:-1}; dur=; drain=${PRISM_OVL_DRAIN:-300}
                     tr=$(case $step in ovl_tr_azfn) echo T3_azfn;; ovl_tr_azllm) echo T4_azllm;; ovl_tr_burst) echo T5_burst;; ovl_tr_lmsys) echo T2_lmsys;; esac)
                     load="--pattern trace --trace $TRACES/$tr.csv.gz --max-prompt 4096 --max-output 1024" ;;
      esac
      case $step in ovl_trace|ovl_trace_big) kind=ts;; esac
      # PRISM_OVL_SLO_SPEC=<family:k=v,...> (F6a.1, e.g. S2:kT=10,kD=5): per-request SLO sent to the server instead of
      # PRISM_OVL_SLO_TTFT/_TPOT (overload_load.py --slo-spec; same rule and bases as slo_metrics.py).
      # PRISM_OVL_LOAD replaces the step's load arguments (lengths, --cv, --groups) to vary the workload.
      load="${PRISM_OVL_LOAD:-$load}"
      python3 - "$CFG_DIR/$step.json" "$M" "$n" "$on" "$pool" "$M2" "$n2" "$on2" "$groups_spec" <<'PY2'
import json, sys
out, path, n, on, pool = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
path2, n2, on2 = sys.argv[6], int(sys.argv[7]), int(sys.argv[8])  # ovl_mix: a second, smaller model
models = [(path, i <= on) for i in range(1, n + 1)] + [(path2, i <= on2) for i in range(1, n2 + 1)]
if sys.argv[9]:  # ovl_sizes (C10): "path:count:on ..." groups, in order
    models = []
    for g in sys.argv[9].split():
        p, c, o = g.rsplit(":", 2)
        models += [(p, i <= int(o)) for i in range(1, int(c) + 1)]
    n, on, path = len(models), sum(o for _, o in models), "mixed"
cfg = [{"model_name": f"model_{i}", "model_path": p, "tokenizer_path": p, "tp_size": 1,
        "init_placements": [{"gpu_ids": [0], "on": o, "max_memory_pool_size": pool}]}
       for i, (p, o) in enumerate(models, 1)]
json.dump(cfg, open(out, "w"), indent=2)
print(f"config {out}: {n} x {path} ({on} on)" + (f" + {n2} x {path2} ({on2} on)" if n2 else "") + f", pool {pool} GB")
PY2
      profile_missing "$CFG_DIR/$step.json" || { echo "[$step] PROFILING FAILED"; STATUS[$step]=1; continue; }
      n=$((n + n2))
      models=$(seq -f "model_%g" 1 "$n" | tr '\n' ' ')
      # PRISM_OVL_DEDICATED=all (or a list, e.g. "model_1 model_3"): instead of the scenario, each model's own requests
      # of the level, alone on the GPU: a server with only that model, resident from the start, 1 worker, the
      # scenario's pool (F2.10, the Prism paper's SLO base: P95 TTFT/TPOT of the model's workload on a dedicated GPU,
      # polyaxon/iso_dedicated.py). One level per model, <level>_ded_<model>. Pair with a large PRISM_IDLE_THRESHOLD so
      # the only model is never evicted between arrivals.
      targets=("")
      if [ -n "${PRISM_OVL_DEDICATED:-}" ]; then
        if [ "$PRISM_OVL_DEDICATED" = all ]; then targets=($models); else targets=($PRISM_OVL_DEDICATED); fi
      fi
      rc=0
      for rate in $rates; do
      for tgt in "${targets[@]}"; do
        if [ "$kind" = ts ]; then  # level = time scale; the window is the trace span (600 s) x scale
          lvl="$step/ts$rate"; dur=$(python3 -c "print(600 * $rate)"); level=(--time-scale "$rate")
        elif [ "$kind" = total ]; then  # level = total rate over all models (C6, C8)
          lvl="$step/rate$rate"; level=(--total-rate "$rate" --duration "$dur")
        else
          lvl="$step/rate$rate"; level=(--rate "$rate" --duration "$dur")
        fi
        cfg="$CFG_DIR/$step.json"; workers="${PRISM_OVL_WORKERS:-$n}"; ded=()
        if [ -n "$tgt" ]; then
          p=$(python3 -c 'import json, sys; print({m["model_name"]: m["model_path"] for m in json.load(open(sys.argv[1]))}[sys.argv[2]])' "$CFG_DIR/$step.json" "$tgt")
          cfg="$CFG_DIR/${step}_ded.json"; workers=1; ded=(--only-model "$tgt" --send-as model_1); lvl="${lvl}_ded_$tgt"
          python3 -c 'import json, sys; p = sys.argv[2]; json.dump([{"model_name": "model_1", "model_path": p, "tokenizer_path": p,
"tp_size": 1, "init_placements": [{"gpu_ids": [0], "on": True, "max_memory_pool_size": float(sys.argv[3])}]}], open(sys.argv[1], "w"), indent=2)' \
            "$cfg" "$p" "$pool"
          profile_missing "$cfg" || { echo "[$lvl] PROFILING FAILED"; rc=1; continue; }
        fi
        echo "---- $lvl $(date -u +%T)"
        mkdir -p "$RESULTS/$lvl"
        if start_server "$lvl" 30002 "$cfg" \
            --disable-cuda-graph --disable-radix-cache --enable-cpu-share-memory \
            --enable-elastic-memory --use-kvcached-v0 --max-mem-usage "${PRISM_OVL_MAX_MEM:-67.28}" \
            --enable-gpu-scheduler --enable-controller --policy simple-global \
            --enable-model-service --enable-worker-pool --workers-per-gpu "$workers" \
            --num-model-service-workers 4 --num-gpus 1; then
          FAULT_PID=; [ -n "${PRISM_FAULT:-}" ] && { fault_inject "$lvl" & FAULT_PID=$!; }
          STACK_PID=; [ -n "${PRISM_STACK_DUMP_AT:-}" ] && { stack_dumps & STACK_PID=$!; }
          nvidia-smi --query-gpu=timestamp,memory.used,memory.total,utilization.gpu --format=csv,nounits -lms 1000 \
            > "$RESULTS/$lvl/gpu.csv" 2>/dev/null &
          SMI_PID=$!
          timeout -k 30 $((${dur%.*} + ${drain%.*} + 120)) python3 polyaxon/overload_load.py \
            --base-url http://127.0.0.1:30002 --models $models "${level[@]}" --drain "$drain" "${ded[@]}" \
            $load --slo-ttft "${PRISM_OVL_SLO_TTFT:-1.0}" --slo-tpot "${PRISM_OVL_SLO_TPOT:-0.1}" \
            ${PRISM_OVL_SLO_SPEC:+--slo-spec "$PRISM_OVL_SLO_SPEC" --slo-config "$cfg" --slo-scenario "$step"} \
            --out "$RESULTS/$lvl" > "$RESULTS/$lvl/load.log" 2>&1 || rc=1
          kill $SMI_PID 2>/dev/null
          [ -n "$FAULT_PID" ] && { kill $FAULT_PID 2>/dev/null; pkill -P $FAULT_PID 2>/dev/null; }
          [ -n "$STACK_PID" ] && { kill $STACK_PID 2>/dev/null; pkill -P $STACK_PID 2>/dev/null; }
          echo "[$lvl] load exit, $(grep -c . "$RESULTS/$lvl/gpu.csv") GPU samples"; tail -n "$((n + 2))" "$RESULTS/$lvl/load.log"
        else
          rc=1
        fi
        stop_server
        collect_stacks "$lvl"
        health_after "$lvl"
      done
      done
      [ $rc = 0 ]
      ;;
    kvcached_probe)
      # How many kvcached-initialized processes (worker pool engines) fit on one GPU, for 25 and 12 GB of
      # virtual KV space each, and 25 GB without the up-front zero-page mapping (polyaxon/kvcached_probe.py).
      mkdir -p "$RESULTS/$step"
      rc=0
      for v in ${PRISM_PROBE_VIRTUAL_GB:-25 12}; do
        python3 polyaxon/kvcached_probe.py --virtual-gb "$v" --max "${PRISM_PROBE_MAX:-24}" \
          --out "$RESULTS/$step/virtual$v.json" || rc=1
      done
      python3 polyaxon/kvcached_probe.py --virtual-gb 25 --max "${PRISM_PROBE_MAX:-24}" --no-reserve \
        --out "$RESULTS/$step/virtual25_noreserve.json" || rc=1
      [ $rc = 0 ]
      ;;
    *) echo "unknown step $step"; false ;;
  esac
  STATUS[$step]=$?
  stop_server
done

echo; echo "################ summary ################"
for step in $STEPS; do echo "$step: exit=${STATUS[$step]}"; done
echo "end $(date -u +%FT%TZ)"
