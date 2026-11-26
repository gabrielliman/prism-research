# Configuration

A Prism server is defined by two things: the **model config file** (which models, where they start) and the
**launcher settings** (environment variables read by `scripts/prism_serve.sh` / `scripts/prism_docker.sh`).

## The model config file

A JSON list, one entry per model:

```json
[
  {
    "model_name": "llama-8b",
    "model_path": "meta-llama/Llama-3.1-8B-Instruct",
    "tokenizer_path": "meta-llama/Llama-3.1-8B-Instruct",
    "tp_size": 1,
    "init_placements": [{"gpu_ids": [0], "on": true, "max_memory_pool_size": 10}]
  }
]
```

| Field | Meaning |
| --- | --- |
| `model_name` | Unique name clients use in the `model` field of a request |
| `model_path` | Hugging Face id or local checkpoint directory (safetensors) |
| `tokenizer_path` | Optional; defaults to `model_path` |
| `tp_size` | Tensor-parallel degree (GPUs per instance). Use 1 unless the model does not fit on one GPU |
| `init_placements[].gpu_ids` | GPU(s) the model starts on (as many as `tp_size`) |
| `init_placements[].on` | `true`: loaded on the GPU at start. `false`: kept in CPU memory until requested |
| `init_placements[].max_memory_pool_size` | Upper bound of this model's KV cache, in GB. KV memory is allocated on demand (kvcached), so this is a cap, not a reservation |

The same model can appear several times under different names (e.g. one per tenant): each name is served and
scheduled separately. Examples in `examples/prism/configs/`.

**Choosing `on`.** Mark as `on` the models you expect to be busiest, as many as fit at once in the GPU with room left
for KV cache. The others are loaded on first request. (All the policies were evaluated with the most popular models
loaded at start.)

**Choosing `max_memory_pool_size`.** Enough for the batch you expect: KV bytes per token × concurrent tokens. For an
8B Llama, 128 KiB per token, so 10 GB ≈ 80 k tokens in flight. Too small limits batch size; too large lets one busy
model take the memory other models need to be activated.

**Model sizes.** The controller needs each model's weight size, KV bytes per token and layer count. The launcher
computes them from the checkpoint (`python -m sglang.multi_model.utils.estimate_model_info --write <model_path>...`)
and stores them in `python/sglang/multi_model/utils/model_info.json`; this happens automatically at every start.

**Supported models.** Any decoder-only model SGLang 0.3.4 supports (Llama 2/3.x, Qwen 2/2.5, Mistral/Mixtral,
Gemma 1/2, Phi-3, ...), with safetensors weights. Embedding, reward and vision models are not supported by the
multi-model server.

## Launcher settings

All optional. Set them in the environment of `scripts/prism_serve.sh` or `scripts/prism_docker.sh`
(`PRISM_PRESET=throughput PRISM_PORT=31000 scripts/prism_docker.sh my.json`).

| Variable | Default | Meaning |
| --- | --- | --- |
| `PRISM_PRESET` | `idle` | Scheduling policy, see [POLICIES.md](POLICIES.md) |
| `PRISM_PORT` | 30000 | HTTP port |
| `PRISM_HOST` | 0.0.0.0 | Bind address (127.0.0.1 = local clients only) |
| `PRISM_REDIS_PORT` | 6379 | Redis port; started by the launcher unless one already answers. One Redis per Prism server |
| `PRISM_NUM_GPUS` | 1 | GPUs Prism manages (see [multi-GPU](#multiple-gpus)) |
| `PRISM_WORKERS_PER_GPU` | number of models (max 16) | Pre-started engines per GPU = max models resident on one GPU at the same time |
| `PRISM_MAX_MEM` | min(67.28, 0.84 × GPU GB) | Max GB of weights + KV one engine may use |
| `PRISM_LOG_DIR` | `./prism-logs` | Log directory (`server.log`, `server_file.log`, `redis.log`) |
| `PRISM_DECISION_LOG` | off | Path of a JSON-lines log with one entry per scheduling cycle (GPU memory, model states, actions); useful to understand the policy's choices |
| `PRISM_STARTUP_TIMEOUT` | 900 | Seconds to wait for the preloaded models |
| `PYTHON` | python3 | Interpreter for the launcher |

Extra arguments after the config file go straight to `python -m sglang.launch_multi_model_server`, e.g.
`--api-key SECRET` (clients then send `Authorization: Bearer SECRET`), `--abort-exceed-slos`, `--log-level debug`.

Policy knobs (`PRISM_IDLE_THRESHOLD`, `PRISM_EVICTION`, ...) are covered in [POLICIES.md](POLICIES.md). Any `PRISM_*`
variable you set yourself overrides the preset's value.

## What the launcher runs

For reference, `scripts/prism_serve.sh` starts:

```bash
python -m sglang.launch_multi_model_server --model-config-file <config> --host 0.0.0.0 --port 30000 \
  --disable-cuda-graph --disable-radix-cache \
  --enable-cpu-share-memory --enable-elastic-memory --use-kvcached-v0 --max-mem-usage <PRISM_MAX_MEM> \
  --enable-gpu-scheduler --enable-controller --policy simple-global \
  --enable-model-service --enable-worker-pool --workers-per-gpu <N> \
  --num-model-service-workers 4 --num-gpus <PRISM_NUM_GPUS> --redis-port <PRISM_REDIS_PORT>
```

This is the full Prism mode of the paper: weights in CPU shared memory, elastic KV memory, a pool of pre-started
engines per GPU, and the global controller running the policy. The policy itself (`--policy simple-global`) is
configured through the `PRISM_*` environment variables.

## Memory: how much fits

On each GPU, Prism needs for every resident model its weights plus the KV it is using, and keeps ~5% of the GPU
free (kvcached). A model is activated only when its weights and its first KV pages fit in the measured free memory
(minus activations already in flight). If not, the policy decides whether to evict someone or let the request wait.

Rules of thumb on one 80 GB GPU: ~6-7 resident 8B models with modest KV, or one 32B plus a few small ones. The
CPU side holds all models' weights: host RAM ≥ sum of weights + ~20 GB.

## Multiple GPUs

Set `PRISM_NUM_GPUS` and place models on GPUs with `gpu_ids`; the controller can then also place and migrate models
across GPUs (upstream Prism's logic). Large models use `tp_size` > 1 with that many `gpu_ids`. Note: the policies added
in this version were developed and evaluated on single-GPU servers; multi-GPU placement is upstream code that we
did not re-evaluate.
