# Quickstart: from zero to many models behind one endpoint

This walks through a full session: start a server with three models, send requests, watch Prism load a model on
demand, then serve your own models. It assumes the Docker install of [INSTALL.md](INSTALL.md).

## 1. Look at the model config

`examples/prism/configs/quickstart_1gpu.json`:

```json
[
  {"model_name": "qwen-0.5b", "model_path": "Qwen/Qwen2.5-0.5B-Instruct", "tokenizer_path": "Qwen/Qwen2.5-0.5B-Instruct",
   "tp_size": 1, "init_placements": [{"gpu_ids": [0], "on": true,  "max_memory_pool_size": 4}]},
  {"model_name": "qwen-1.5b", "model_path": "Qwen/Qwen2.5-1.5B-Instruct", "tokenizer_path": "Qwen/Qwen2.5-1.5B-Instruct",
   "tp_size": 1, "init_placements": [{"gpu_ids": [0], "on": true,  "max_memory_pool_size": 4}]},
  {"model_name": "qwen-3b",   "model_path": "Qwen/Qwen2.5-3B-Instruct",   "tokenizer_path": "Qwen/Qwen2.5-3B-Instruct",
   "tp_size": 1, "init_placements": [{"gpu_ids": [0], "on": false, "max_memory_pool_size": 4}]}
]
```

- `model_name` is what clients put in the request's `model` field.
- `model_path` is the Hugging Face id (or a local directory).
- `"on": true` models are loaded on the GPU at start; `"on": false` ones wait in CPU memory until a request arrives.
- `max_memory_pool_size` caps that model's KV cache, in GB.

Full reference: [CONFIGURATION.md](CONFIGURATION.md).

## 2. Start the server

```bash
scripts/prism_docker.sh examples/prism/configs/quickstart_1gpu.json
```

What you will see:

```text
[prism] started redis-server on 127.0.0.1:6379
[prism] registering model sizes
Qwen/Qwen2.5-0.5B-Instruct estimated: {'model_size': 0.92, 'cell_size': 12288, 'num_layers': 24}
...
[prism] preset 'idle':
    PRISM_IDLE_THRESHOLD=10
    ...
[prism] 3 models (2 preloaded), 1 GPU(s), 3 workers/GPU, max 20.15 GB per engine
[prism] READY after ~105 s: http://0.0.0.0:30000  (models: ["qwen-0.5b","qwen-1.5b","qwen-3b"])
```

The first start downloads the checkpoints. Leave this terminal open; Ctrl-C stops everything. Logs are in
`prism-logs/` (`server.log` = everything, `server_file.log` = the server's own log).

## 3. Send requests

In a second terminal:

```bash
pip install -e "clients/python[all]"
python3 examples/prism/01_first_request.py
```

```text
models served: ['qwen-0.5b', 'qwen-1.5b', 'qwen-3b']
[qwen-0.5b] 0.10 s, 5 prompt + 24 new tokens, finish={'type': 'length', 'length': 24}
[qwen-1.5b] 0.13 s, 5 prompt + 24 new tokens, finish={'type': 'length', 'length': 24}
[qwen-3b] 6.70 s, 5 prompt + 24 new tokens, finish={'type': 'length', 'length': 24}
```

`qwen-3b` took ~7 s: it was not on the GPU, so Prism's controller activated it when the request arrived. The
request simply waited; the client did nothing special. With the default `idle` preset, a model that gets no request
for 10 s is unloaded again, so the GPU memory goes to whoever is busy.

More examples, each runnable as is:

| Example | Shows |
| --- | --- |
| `02_streaming.py` | token streaming, time to first token |
| `03_chat.py` | chat messages with the model's chat template, multi-turn |
| `04_concurrent_load.py` | many concurrent requests to several models with the async client; per-model latency |
| `05_curl.sh` | the raw HTTP API with curl |

```bash
python3 examples/prism/04_concurrent_load.py --rate 6 --duration 60
```

```text
model             done  err   p50 s   p90 s  tokens
qwen-0.5b          178    0    1.87    1.99   22784
qwen-1.5b          107    0    2.10    2.19   13696
qwen-3b             56    0    2.72    2.79    7168
```

## 4. Call it from your program

See [API.md](API.md). The short version:

```python
from prism_client import PrismClient
client = PrismClient("http://127.0.0.1:30000")
print(client.generate("qwen-3b", "Write a limerick about schedulers.", max_new_tokens=80).text)
```

## 5. Serve your own models

1. Copy a config from `examples/prism/configs/` and list your models (`eight_8b_models_1gpu.json` = 8 copies of
   Llama-3.1-8B on one GPU with 4 preloaded; `mixed_sizes_1gpu.json` = 3B to 32B on one 80+ GB GPU).
2. Mark as `"on"` the models you expect to be busiest, as many as fit in GPU memory with room for KV cache.
3. Pick a policy if the default does not suit you ([POLICIES.md](POLICIES.md)):

```bash
PRISM_PRESET=throughput scripts/prism_docker.sh my_models.json
```

4. Gated models (`meta-llama/*`) need `HF_TOKEN=hf_...` in the environment.

## 6. Without Docker

If you installed from source (Option B of [INSTALL.md](INSTALL.md)), use the same launcher directly:

```bash
scripts/prism_serve.sh examples/prism/configs/quickstart_1gpu.json
```
