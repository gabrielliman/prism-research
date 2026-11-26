# What differs from upstream Prism

Upstream: [Multi-LLM/prism-research](https://github.com/Multi-LLM/prism-research) (`main`) with kvcached branch
`prism/shm`. This version keeps its architecture, HTTP API and config format, and is a drop-in replacement: a config
and client that work with upstream work here.

## Robustness

Upstream Prism with SGLang can lose requests, kill workers or freeze the whole server when GPU memory runs out.
Fixes, all in this repository (kvcached itself is unmodified; its fixes are applied at run time):

| Problem upstream | Fix | Default |
| --- | --- | --- |
| The controller promises the same free memory to several activations in one cycle, so activations crash workers | Pending activations are subtracted from free memory | on (`PRISM_ACTIVATION_ACCOUNTING=1`) |
| A model is activated when its weights fit but its KV cannot grow, and freezes the GPU (memory deadlock) | Activation also requires the model's first KV pages and kvcached's 5% floor | on in presets (`PRISM_KV_RESERVE_REQS`) |
| kvcached reports ~0 free KV below its 5% floor even with reserved empty pages (kvcached #54) | Backport: reserved pages count as available | on (`PRISM_KV_RESERVED_PAGES=1`) |
| Residual deadlocks: resident models with waiting requests, nothing served | Deadlock breaker: after 30 s with no token served, evict the least valuable resident | on in presets (`PRISM_DEADLOCK_S`) |
| A prefill that finds no KV memory raises and the exception kills every worker | The prefill waits and retries; an exception in one worker ends only that worker | always |
| An activation that runs out of GPU memory (`torch.OutOfMemoryError`) brings the server down | The activation is rolled back and reported as failed | always |
| A dead worker keeps receiving its model's requests | Dead workers are detected; the model is re-activated on another worker (~4 s) | on (`PRISM_DETECT_DEAD_WORKERS=1`) |
| A dead model service makes every activation time out (300 s each) | Detected; the controller stops activating and keeps resident models serving | on (`PRISM_DETECT_DEAD_MODEL_SERVICE=1`) |
| No free worker: the controller is never told and keeps waiting | Reported as a lost model, like a dead worker | always |
| A late deactivation answer marks a re-activated model as inactive (race) | Every command carries an id; stale answers are dropped; model lifecycle is an explicit state machine | always |
| Deactivation with preemption could lose a request in the middle of a chunked prefill | Fixed in SGLang's scheduler | always |
| A request retracted during decode had its finish time and TTFT overwritten | Fixed | always |
| Thrashing: a model evicted right after it was loaded | Minimum residency | on in swap presets (`PRISM_MIN_RESIDENCY`) |
| `/get_model_names` lists only the models preloaded on the last GPU | Lists every configured model | always |
| A request for an unknown model waits forever | HTTP 400 with the list of valid names | always |

Optional and off by default: a per-GPU memory arbiter (`PRISM_MEMORY_ARBITER=1`) that reserves memory before every
KV growth and activation. It removes the remaining kvcached `abort()` crashes at a throughput cost.

## Scheduling policies

Upstream has one rule: evict a model after 50 s without requests. This version adds Throughput swap, EDF, EDF with
swap-time slack, VLT, Residency-aware VLT and Max-slowdown swap, plus the safety nets above, selected with
`PRISM_PRESET`. The upstream rule is still available (`PRISM_PRESET=prism-original`, or `PRISM_EVICTION=idle` with
`PRISM_IDLE_THRESHOLD=50`). See [POLICIES.md](POLICIES.md).

The policies use only what a real server knows: prompt lengths, the client's `max_new_tokens` and `slo`, what they
observe online (arrivals, tokens served, finished requests and their lengths) and model/hardware profiles measured
without any workload (weight sizes, KV bytes per token, swap times, decode speed alone). They never read a request's
true output length.

## Tooling

- `scripts/prism_serve.sh`, `scripts/prism_docker.sh`: one-command launch with presets.
- `clients/python/prism_client.py`: sync/async client, streaming, chat templates.
- `sglang.multi_model.utils.estimate_model_info`: model sizes from the checkpoint, no GPU (upstream's profiler
  loads the model with vLLM 0.6.3 and fails on Qwen2).
- `PRISM_DECISION_LOG`: JSON-lines log of every controller decision.
- Unit tests for the controller, policies and robustness fixes (`tests/`, `test/multi-model/test_memory_robustness.py`),
  CPU only.

## Not changed / known limits

- SGLang 0.3.4 and its supported models; CUDA graphs and radix cache stay disabled in multi-model mode.
- Deactivating a model can take several seconds (kvcached releases KV pages one by one).
- The new policies were evaluated on single-GPU servers (H200, models 1B–32B); multi-GPU placement and migration
  are upstream logic.
- The swap-time and decode-speed tables in `prism_data/` were measured on an H200.

Code comments refer to internal design notes by short ids (D45, A9.2, R2.1, F14, ...). They identify the decision
or fix that introduced the code; the notes themselves are not part of this repository.
