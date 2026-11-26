# Scheduling policies

When there are more models than GPU memory, someone has to decide which models stay on the GPU, which leave, and
which waiting model comes in next. In Prism that is the **global controller**: every few seconds it looks at each
model's queue and the GPUs' free memory and runs the policy, which returns activations and evictions.

Pick a policy with `PRISM_PRESET` when starting the server:

```bash
PRISM_PRESET=residency-vlt scripts/prism_docker.sh my_models.json
```

## Presets

| `PRISM_PRESET` | Policy | Decides by | Uses request `slo`? | Needs a table |
| --- | --- | --- | --- | --- |
| `idle` (default) | **Idle eviction 10 s** + safety nets | A model with no requests for 10 s leaves | no | no |
| `prism-original` | Idle eviction 50 s, as in the Prism paper | same, 50 s, no safety nets | no | no |
| `throughput` | **Throughput swap** | Swap a resident out for a waiting model when the waiting one would serve clearly more tokens/s per GB | no | no |
| `edf` | **EDF** (earliest deadline first, between models) | The model holding the most urgent request comes in first | **yes** | no |
| `edf-swap-slack` | **EDF with swap-time slack** | EDF that also counts how long the swap itself takes | **yes** | swap times |
| `vlt` | **VLT** (Virtual Lag Time) | Models whose requests are most behind their SLO come in; the longest-resident models leave | **yes** | no |
| `residency-vlt` | **Residency-aware VLT** | VLT that swaps only when the gain beats what the evicted models' requests lose, counting swap time | **yes** | swap times |
| `max-slowdown` | **Max-slowdown swap** | Brings in the model whose users are slowed down the most relative to running alone | no | swap times + decode speed alone |

All presets except `prism-original` also run with the [safety nets](#safety-nets). Every preset keeps the basic
rule of Prism: an inactive model with waiting requests is activated as soon as it fits.

### Which one to start with

- **Don't know your workload, or few models over budget:** `idle`. Simple, predictable, never moves a busy model.
- **Many models, demand moving between them, throughput matters more than latency:** `throughput`.
- **Requests carry deadlines (interactive vs batch, per-tenant latency targets):** send `slo` with each request
  and use `residency-vlt` or `edf`.
- **Fairness between models (no model starved, no SLOs available):** `max-slowdown`.

Try your workload with two or three presets; the right one depends on how many models are over the memory budget
and how demand moves between them.

## How each policy works

**Idle eviction** (`idle`, `prism-original`). Prism's original rule. A resident model with no request for
`PRISM_IDLE_THRESHOLD` seconds is evicted; a waiting model is activated when its weights fit in free memory. Nothing
busy is ever evicted, so under sustained load on more models than fit, the waiting models wait until someone goes
idle. The upstream default is 50 s; our default preset uses 10 s, which frees memory sooner.

**Throughput swap** (`throughput`). When a model with waiting requests does not fit, Prism picks on its GPU the
residents serving the fewest tokens/s per GB they occupy, until enough memory would be free. If the waiting model's
token demand (its queued tokens, aged by how long its oldest request has waited: × (1 + wait / 30 s)) beats those
residents' tokens/s by a margin (`PRISM_SWAP_MARGIN`, 20%), they are evicted for it; their running requests finish
first (`PRISM_SWAP_PREEMPT=0`), and the freed memory is held for the incoming model. Residents loaded less than
`PRISM_SWAP_MIN_RESIDENCY` (20 s) ago are not candidates, to avoid thrashing.

**EDF** (`edf`). Each request's deadline is its arrival time + `slo`. Waiting models are ordered by the earliest
deadline among their requests that can still be met. A busy resident is rotated out only for a model with an earlier
deadline. Without `slo` on requests, every deadline is infinite and EDF degenerates to idle eviction.

**EDF with swap-time slack** (`edf-swap-slack`). EDF where a request's slack also subtracts the time to swap its
model in (from the swap-time table), so deadlines that the swap would already miss do not trigger swaps.

**VLT** (`vlt`). From SuperInfer's Largest Virtual-lag First. A request's lag is how far it is past a fraction
(`PRISM_LVF_BETA_F`, 0.5) of its SLO; waiting models with the largest lag come in, evicting the longest-resident
models, busy or not.

**Residency-aware VLT** (`residency-vlt`). VLT that compares, for each candidate swap, the lag the incoming model's
requests would recover against the lag the victims' requests would accumulate while they are out, including the
swap time itself. It swaps only when the gain wins, and picks the cheapest victims per GB. Victims finish their
running requests before leaving; a swap whose freed memory got used by others is re-planned at once
(`PRISM_SWAP_REARM=1`).

**Max-slowdown swap** (`max-slowdown`). Estimates every model's current slowdown: how much longer its requests take
than they would alone (finished, running and waiting requests over the last 120 s; "alone" from the table of
decode speeds). The waiting model with the highest slowdown, counting its own swap time, comes in, evicting only
models whose slowdown after leaving would stay below its own (idle ones first). No SLO needed.

## Tables some policies need (`prism_data/`)

| File | Used by | Content |
| --- | --- | --- |
| `c_rot_f14.json` | `edf-swap-slack`, `residency-vlt`, `max-slowdown` | Median time from swap decision to the incoming model being ready, by model weight size (GB), with and without preempting the victims. Interpolated linearly between sizes |
| `c_rot.json` | default when `PRISM_CROT_FILE` is unset | An older measurement of the same, kept for compatibility |
| `tpot_alone.json` | `max-slowdown` | Seconds per output token of each `model_path` running alone |

These were **measured on one NVIDIA H200** with Llama 3.x and Qwen 2.5 models from 1B to 32B. On other hardware the
swap times are an approximation (the policies only compare them, so a consistent scale matters more than exact
values). `max-slowdown` refuses to start if a configured `model_path` is missing from `tpot_alone.json`: measure it
with the model alone on a server and add it:

```bash
python3 scripts/measure_tpot_alone.py --url http://127.0.0.1:30000 --model-path Qwen/Qwen2.5-7B-Instruct --write
```

Use another table with `PRISM_CROT_FILE=/path/c_rot.json` or `PRISM_TPOT_ALONE_FILE=/path/tpot.json`.

## Safety nets

Turned on by every preset except `prism-original`. They act only when the plain policy would get stuck or crash.

| Variable (preset value) | What it prevents |
| --- | --- |
| `PRISM_ACTIVATION_ACCOUNTING=1` | Promising the same free memory to several activations in one cycle (the main cause of worker crashes upstream) |
| `PRISM_KV_RESERVE_REQS=4` | Activating a model whose weights fit but whose first KV pages do not: it would sit on the GPU unable to serve a single request. With it on, activation requires weights + first KV pages + kvcached's 5% floor (only whether it is > 0 matters) |
| `PRISM_DEADLOCK_S=30` | A memory deadlock: if no token is served for 30 s while a resident model has waiting requests and nothing is loading, the least valuable resident is evicted |
| `PRISM_MIN_RESIDENCY=10` (swap presets) | Evicting a model less than 10 s after loading it (thrashing) |
| `PRISM_DETECT_DEAD_WORKERS=1` | A crashed engine silently keeping its model's requests: the model is re-activated on another worker |

On by default in every preset, `prism-original` included: detection of a dead model service (the controller stops
activating instead of timing out every activation; `PRISM_DETECT_DEAD_MODEL_SERVICE`), rollback of an activation that runs out of GPU memory, retry of a prefill that finds no KV
memory, and the kvcached fix that counts each engine's reserved pages as free. See [CHANGES.md](CHANGES.md).

## All knobs

Set any of these yourself to override a preset (`PRISM_IDLE_THRESHOLD=30 PRISM_PRESET=idle ...`).

| Variable | Default in code | Meaning |
| --- | --- | --- |
| `PRISM_EVICTION` | `idle` | Strategy: `idle`, `throughput`, `edf`, `lvf` (VLT), `slowdown`, and the older `pressure`, `adaptive`, `fair` |
| `PRISM_IDLE_THRESHOLD` | 50 | Seconds without requests before a model is evicted (all strategies) |
| `PRISM_SCHEDULE_INTERVAL` | 5 | Seconds between controller decisions (launcher: min(5, idle threshold)) |
| `PRISM_SWAP_PREEMPT` | 0 | 1 = evicted models drop their running requests (they are re-queued and recomputed) instead of finishing them |
| `PRISM_SWAP_MARGIN` | 0.2 | Throughput swap: relative gain required |
| `PRISM_SWAP_AGING_S` | 30 | Throughput swap: seconds of waiting that double a model's demand weight |
| `PRISM_SWAP_MIN_RESIDENCY` | 20 | Throughput swap: seconds a model must have been resident to be swapped out |
| `PRISM_HOLD_SWAP` | 1 | Memory freed for a swap is held for the incoming model until it is loaded |
| `PRISM_SWAP_REARM` | 0 | 1 = a swap whose freed memory was taken by others is re-planned at once |
| `PRISM_LVF_COST_AWARE` | 0 | 1 = Residency-aware VLT (with `PRISM_EVICTION=lvf`) |
| `PRISM_LVF_ALPHA`, `PRISM_LVF_BETA_F` | 3, 0.5 | VLT weights |
| `PRISM_EDF_COST_AWARE` | 0 | 1 = EDF with swap-time slack (with `PRISM_EVICTION=edf`) |
| `PRISM_SLOWDOWN_WINDOW_S` | 120 | Max-slowdown: window of finished requests |
| `PRISM_CROT_FILE`, `PRISM_TPOT_ALONE_FILE` | `prism_data/...` | Tables (absolute, or relative to the repository root) |
| `PRISM_KV_RESERVE_REQS`, `PRISM_DEADLOCK_S`, `PRISM_MIN_RESIDENCY` | 0 (off) | Safety nets above |
| `PRISM_ACTIVATION_ACCOUNTING`, `PRISM_DETECT_DEAD_WORKERS`, `PRISM_DETECT_DEAD_MODEL_SERVICE` | 1 | Safety nets above |
| `PRISM_KV_RESERVED_PAGES` | 1 | kvcached fix (#54 backport); 0 = kvcached as published |
| `PRISM_ACTIVATION_HEADROOM_GB` | 0 | Extra free GB required beyond the weights to activate |
| `PRISM_DECISION_LOG` | off | JSON-lines log of every decision |

## Writing your own policy

The policy lives in `python/sglang/multi_model/scheduling/policy/simple_global.py` (`SimpleGlobalPolicy.gen_actions`),
with the deadline and size-aware decisions as pure functions in `policy/deadline.py`, `policy/sizeaware.py` and
`policy/structural.py`. A new eviction rule is usually a new `PRISM_EVICTION` value: add it to the list checked in
`__init__`, write a function returning `(victim instance, gpu_id, reason)` tuples, and call it in the step that handles
models that do not fit. The unit tests in `tests/policy/` show how to drive a policy on hand-built queues and GPU states
without a GPU.
