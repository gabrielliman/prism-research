# Troubleshooting

Logs: `prism-logs/server.log` (everything the server and its workers print) and `prism-logs/server_file.log`.
Controller decisions appear as `ACTION: activate ...` / `ACTION: deactivate ... Reason: ...` lines; set
`PRISM_DECISION_LOG=prism-logs/decisions.jsonl` for a structured record of every cycle.

## Start-up

| Symptom | Cause | Fix |
| --- | --- | --- |
| `sglang (this repo) or kvcached is not importable` | Not installed in this Python | Use the Docker wrapper, or follow [INSTALL.md](INSTALL.md) option B |
| `redis-server not found` | No Redis in this environment | Use the Docker image (it has Redis), install Redis ≥ 6.2, or run one (`docker run -d -p 6379:6379 redis:7`) |
| `Port 30000 is not available` | Another server (maybe a previous Prism) holds the port | `PRISM_PORT=30100 ...`, or stop the old one |
| Requests mix between two Prism servers, or one hangs | Both use the same Redis | Give each server its own `PRISM_REDIS_PORT` |
| `cuMemCreate` / `cuMemSetAccess ... out of memory` while starting | kvcached could not map GPU memory: GPU used by other processes, or too many workers | Check `nvidia-smi`; lower `PRISM_WORKERS_PER_GPU`; make sure no other Prism server shares the GPU |
| `Too many open files` / `EMFILE` | Many distinct models in shared memory | The launcher raises the limit; with plain Docker add `--ulimit nofile=65535:65535` |
| Killed / out of host memory while loading | Every model's weights are kept in CPU shared memory | More RAM, fewer or smaller models; `--ipc=host` (or a large `--shm-size`) in Docker |
| `401` / gated repo errors while downloading | Model needs a Hugging Face token | `HF_TOKEN=hf_... scripts/prism_docker.sh ...` |
| `You are offline and the cache ... has been updated` warning | `HF_HUB_OFFLINE=1` with a cache from another transformers version | Harmless if the models load; otherwise unset `HF_HUB_OFFLINE` |
| kvcached import or CUDA errors on A100/A10 | The published image targets sm_89/sm_90 | Rebuild with `TORCH_CUDA_ARCH_LIST` ([INSTALL.md](INSTALL.md)) |
| `not ready after 900s` | Slow downloads or large models | `PRISM_STARTUP_TIMEOUT=3600`; check `server.log` for progress |
| `PRISM_EVICTION=slowdown: no TPOT alone for ...` | `max-slowdown` needs every model in `prism_data/tpot_alone.json` | Measure it ([POLICIES.md](POLICIES.md#tables-some-policies-need-prism_data)) or pick another preset |

## Requests

| Symptom | Cause | Fix |
| --- | --- | --- |
| HTTP 400 `Unknown model` | `model` is not a `model_name` of the config | `GET /get_model_names` lists the valid names |
| HTTP 422 | Body has wrong types (e.g. `input_ids` not a flat list of ints) | Check against [API.md](API.md) |
| First request to a model takes seconds | It was not on the GPU and had to be activated | Expected. Mark busy models `"on"`; raise `PRISM_IDLE_THRESHOLD` so they stay longer |
| Answers stop early, `finish_reason.type == "length"` | `max_new_tokens` defaults to 128 | Set `max_new_tokens` |
| Chat model answers oddly / continues the prompt | Raw text sent without the chat template | Use `client.chat(...)` or apply the template yourself |
| Some models' requests wait very long under load | More demand than GPU memory; the policy keeps others resident | Try `throughput`, `residency-vlt` or `max-slowdown` ([POLICIES.md](POLICIES.md)); add GPUs; smaller `max_memory_pool_size` |
| Everything stops; GPU full, utilization 0 | A memory deadlock (models resident but no KV space) | The safety nets break it within `PRISM_DEADLOCK_S` (30 s); with `prism-original` they are off |
| Client timeouts while the server is fine | Client timeout shorter than activation + queueing | Use minutes ([API.md](API.md#integration-advice)) |

## Deactivation is slow

Unloading a model can take several seconds, occasionally tens: kvcached releases its KV memory page by page. The
policies account for it (the swap-time tables include it); nothing to fix on your side.

## Stopping cleanly

Ctrl-C on the launcher stops the server, its workers and the Redis it started. If something is left (e.g. after
`kill -9`), stray processes show up as `python3 -m sglang.launch_multi_model_server` and
`python3 -c "from multiprocessing.spawn ..."`, and as GPU memory in `nvidia-smi`; `test/killall_sglang.sh` `kill -9`s every
`multiprocessing.spawn` and `sglang.launch_server` process it can see, not only Prism's, so use it only on a machine
of your own.
