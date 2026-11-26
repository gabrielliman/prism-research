# Calling Prism from your program

Prism exposes one HTTP server (default port 30000) for all its models. Every generation request names its model.
You never manage GPUs yourself: if the model is not on a GPU, Prism loads it (evicting or swapping others per its
policy) and the request waits meanwhile.

- [Endpoints](#endpoints)
- [POST /generate](#post-generate): request fields, response, streaming, errors
- [Python client](#python-client-prism_client): sync, async, streaming, chat
- [Other languages](#other-languages)
- [Integration advice](#integration-advice): timeouts, concurrency, SLOs, prompt length

## Endpoints

| Method and path | What it does |
| --- | --- |
| `POST /generate` | Generate text with one model (streaming or not). The main endpoint |
| `GET /get_model_names` | JSON list of every model name the server serves (loaded or not) |
| `GET /health` | `200` once the HTTP server is up (to check a model end to end, send it a 1-token `/generate`) |

There is **no OpenAI-compatible route** (`/v1/chat/completions`) in this server; see [chat](#chat-messages) for how
to send chat messages.

## POST /generate

### Request body (JSON)

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| `model` | string | **yes** | A `model_name` from the server config. Unknown or missing → HTTP 400 |
| `text` | string | one of `text` / `input_ids` | The prompt, as raw text (no chat template is applied for you) |
| `input_ids` | list of int | one of `text` / `input_ids` | The prompt as token ids of that model's tokenizer |
| `sampling_params` | object | no | See below. `max_new_tokens` defaults to **128** |
| `stream` | bool | no | `true` → Server-Sent Events, see [streaming](#streaming) |
| `slo` | number (s) | no | Desired time to first token, counted from arrival. Used by the deadline policies (EDF, VLT); ignored by the others. Never cancels the request (unless the server runs with `--abort-exceed-slos`) |
| `prompt_len` | int | no | Prompt length in tokens. The server does not tokenize before scheduling, so the deadline/VLT policies use this to estimate prefill time (0 if absent). The Python client fills it for `input_ids` and chat |
| `rid` | string | no | Your request id (must be unique); generated if absent. Shows up in server logs |

`sampling_params` (SGLang's; full list in [docs/en/sampling_params.md](en/sampling_params.md)):

| Key | Default | Meaning |
| --- | --- | --- |
| `max_new_tokens` | 128 | Maximum tokens to generate |
| `temperature` | 1.0 | 0 = greedy |
| `top_p`, `top_k`, `min_p` | 1.0, -1, 0 | Nucleus / top-k / min-p sampling |
| `stop` | none | String or list of strings that end generation |
| `stop_token_ids` | none | Token ids that end generation |
| `ignore_eos` | false | Keep generating past the end-of-sequence token |
| `frequency_penalty`, `presence_penalty`, `repetition_penalty` | 0, 0, 1 | Penalties |
| `n` | 1 | Number of samples |
| `regex`, `json_schema` | none | Constrained decoding |

### Response (non-streaming)

```json
{
  "text": " Paris. It is the largest city in France",
  "meta_info": {
    "id": "6f1c...",
    "prompt_tokens": 6,
    "completion_tokens": 10,
    "finish_reason": {"type": "length", "length": 10},
    "arrival_timestamp": 1795711479.46,
    "prefill_finish_timestamp": 1795711479.47,
    "finish_timestamp": 1795711479.56
  },
  "index": 0
}
```

`text` holds only the generated text (not the prompt). `finish_reason.type` is `length` (hit `max_new_tokens`),
`stop` (EOS or a stop string/token; `matched` tells which) or `abort`. `meta_info` also carries per-token
`decode_timestamps` (server clock, seconds) that you can ignore.

### Streaming

With `"stream": true` the response is `text/event-stream`. Each event is a line `data: {...}` holding the same
object as above, where **`text` is the whole text generated so far** (not just the new piece); the last event is
`data: [DONE]`. The final JSON event has `finish_reason` set.

```text
data: {"text":" 1,","meta_info":{"completion_tokens":2,"finish_reason":null,...},"index":0}
data: {"text":" 1, 2,","meta_info":{"completion_tokens":4,"finish_reason":null,...},"index":0}
...
data: [DONE]
```

To print incrementally, keep what you already printed and print the new suffix (the Python client does this for you).

### Errors

| Situation | What you get |
| --- | --- |
| `model` missing or not in the config | HTTP 400, `{"error": {"message": "Unknown model 'x'; this server serves [...]"}}` |
| Malformed body (wrong types) | HTTP 422 with FastAPI's validation `detail` |
| Error during generation | HTTP 400 `{"error": {...}}`; in a stream, a `data: {"error": {...}}` event |
| Server down / restarting | connection refused |

A request is **not** rejected because its model is not loaded or the GPU is full: it waits in the model's queue until
Prism activates the model. Under heavy overload that wait can be long (tens of seconds); set client timeouts
accordingly ([advice](#integration-advice)).

## Python client (`prism_client`)

`pip install -e "clients/python[all]"`, or copy `clients/python/prism_client.py` (one file; needs `requests`, plus
`aiohttp` for async and `transformers` for chat).

### Sync

```python
from prism_client import PrismClient, PrismError

client = PrismClient("http://127.0.0.1:30000", timeout=600)   # api_key="..." if the server uses --api-key
client.wait_until_ready()                  # blocks until /health answers
print(client.models())                     # ['qwen-0.5b', 'qwen-1.5b', 'qwen-3b']

out = client.generate("qwen-1.5b", "Translate to French: good morning",
                      max_new_tokens=32, temperature=0, stop=["\n"])
print(out.text, out.prompt_tokens, out.completion_tokens, out.finish_reason, out.latency_s)

try:
    client.generate("typo-model", "hi")
except PrismError as e:
    print(e.status, e.message)             # 400 Unknown model 'typo-model'; ...
```

`generate(model, prompt=None, *, input_ids=None, max_new_tokens=128, temperature=0.0, top_p=1.0, stop=None,
slo=None, prompt_len=None, rid=None, sampling_params=None, timeout=None)` returns a `GenerateResult` with `text`,
`prompt_tokens`, `completion_tokens`, `finish_reason`, `latency_s`, `ttft_s` (streaming only), `rid` and the raw
`meta_info`. Anything in `sampling_params` overrides the named arguments. Note the client's default temperature is
0 (greedy), unlike the raw API's 1.0.

### Streaming

```python
final = []
for piece in client.generate_stream("qwen-1.5b", "Tell me a story.", max_new_tokens=200, result=final):
    print(piece, end="", flush=True)
print("\nTTFT", final[0].ttft_s, "total", final[0].latency_s)
```

### Chat messages

The server takes raw text, so chat formatting happens on the client with the model's own tokenizer
(`tokenizer` = that model's `model_path` from the server config):

```python
messages = [{"role": "system", "content": "Be brief."}, {"role": "user", "content": "What is Prism?"}]
out = client.chat("qwen-1.5b", messages, tokenizer="Qwen/Qwen2.5-1.5B-Instruct", max_new_tokens=100)
for piece in client.chat_stream("qwen-1.5b", messages, tokenizer="Qwen/Qwen2.5-1.5B-Instruct"):
    print(piece, end="")
```

The template is applied once per tokenizer and cached; the request is sent as `input_ids` with `prompt_len` set.

### Async (many concurrent requests)

```python
import asyncio
from prism_client import AsyncPrismClient

async def main():
    async with AsyncPrismClient("http://127.0.0.1:30000") as client:
        jobs = [("qwen-0.5b", "Summarize: ..."), ("qwen-3b", "Classify: ..."), ...]
        results = await asyncio.gather(*(client.generate(m, p, max_new_tokens=64) for m, p in jobs),
                                       return_exceptions=True)
        async for piece in client.generate_stream("qwen-1.5b", "Hello"):
            print(piece, end="")

asyncio.run(main())
```

`AsyncPrismClient` has the same `generate`, `generate_stream`, `chat`, `models` and `health`. One client
(one connection pool, up to 1000 connections) can drive thousands of requests in flight. See
`examples/prism/04_concurrent_load.py` for an open-loop load with per-model statistics.

## Other languages

Any HTTP client works. JavaScript (Node 18+):

```js
const r = await fetch("http://127.0.0.1:30000/generate", {
  method: "POST", headers: {"Content-Type": "application/json"},
  body: JSON.stringify({model: "qwen-1.5b", text: "Hello,", sampling_params: {max_new_tokens: 32}}),
});
const out = await r.json();
if (!r.ok) throw new Error(out.error?.message);
console.log(out.text);
```

Python with `requests` only:

```python
import requests
r = requests.post("http://127.0.0.1:30000/generate", timeout=600, json={
    "model": "qwen-1.5b", "text": "Hello,", "sampling_params": {"max_new_tokens": 32, "temperature": 0}})
r.raise_for_status(); print(r.json()["text"])
```

Streaming from the shell: `curl -N` with `"stream": true` (see `examples/prism/05_curl.sh`).

## Integration advice

- **Timeouts.** A request to a model that is not loaded waits for its activation (1-20 s, more for large models or
  when other models must leave first). Use timeouts of minutes, not seconds; the client's default is 600 s.
  If your application needs a fast answer, send `slo` and use a deadline-aware policy rather than short timeouts.
- **Concurrency.** Send requests concurrently (async client or a thread pool) instead of one at a time: SGLang
  batches requests of the same model, and Prism's policies decide on queue lengths, so they need to see the demand.
- **`slo`.** Seconds you are willing to wait for the first token. Only `edf`, `edf-swap-slack`, `vlt` and
  `residency-vlt` use it, to decide which model goes on the GPU first; the other policies ignore it. Give different
  requests different SLOs if they have different urgency.
- **`prompt_len`.** Send it if you already know the token count (the client does it for `input_ids` and chat);
  the deadline policies use it to estimate how long a request will take once its model is loaded.
- **`max_new_tokens`.** Always set it: the default is 128, which silently truncates longer answers
  (`finish_reason.type == "length"`).
- **Discover models at start.** Call `GET /get_model_names` once and validate your routing table against it.
- **Retries.** Retrying a request that failed with a connection error is safe; give it a new `rid` or none.
- **One server per Redis.** If you run several Prism servers on one host, give each its own `PRISM_PORT` and
  `PRISM_REDIS_PORT`.
