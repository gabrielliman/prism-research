"""Small client for the Prism multi-model server's HTTP API.

    from prism_client import PrismClient
    client = PrismClient("http://127.0.0.1:30000")
    client.wait_until_ready()
    print(client.models())                                   # ['model_1', 'model_2', ...]
    out = client.generate("model_1", "The capital of France is", max_new_tokens=16)
    print(out.text, out.completion_tokens, out.latency_s)
    for piece in client.generate_stream("model_2", "Write a haiku about GPUs."):
        print(piece, end="", flush=True)

Every request names the model it is for (`model`, the `model_name` of the server's config). Prism loads and
unloads models on its own: a request for a model that is not on a GPU right now waits while Prism activates it
(usually 1-20 s), so give clients generous timeouts. See docs/API.md for the raw HTTP format.

Dependencies: `requests` (sync client); `aiohttp` only for AsyncPrismClient; `transformers` only for chat().
"""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Dict, Iterator, List, Optional, Sequence, Union

__all__ = ["PrismClient", "AsyncPrismClient", "GenerateResult", "PrismError"]

DEFAULT_TIMEOUT_S = 600.0  # a request may wait for its model to be swapped in behind other models


class PrismError(RuntimeError):
    """The server answered with an error (unknown model, bad parameters, aborted request, ...)."""

    def __init__(self, message: str, status: Optional[int] = None):
        super().__init__(f"[HTTP {status}] {message}" if status else message)
        self.status = status
        self.message = message


@dataclass
class GenerateResult:
    text: str
    model: str
    rid: str
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    finish_reason: Optional[Any] = None
    latency_s: float = 0.0  # client-side, request sent -> full answer
    ttft_s: Optional[float] = None  # client-side time to first token (streaming only)
    meta_info: Dict[str, Any] = field(default_factory=dict)


# ----------------------------------------------------------------------------------------------- helpers
def _payload(model: str, prompt: Union[str, Sequence[int], None], *, input_ids: Optional[Sequence[int]],
             max_new_tokens: int, temperature: float, top_p: float, stop: Union[str, List[str], None],
             slo: Optional[float], prompt_len: Optional[int], rid: Optional[str],
             sampling_params: Optional[Dict[str, Any]], stream: bool) -> Dict[str, Any]:
    if not model:
        raise ValueError("model is required: the model_name of the server config, e.g. 'model_1'")
    if (prompt is None) == (input_ids is None):
        raise ValueError("give exactly one of prompt (text) or input_ids (token ids)")
    sp = {"max_new_tokens": int(max_new_tokens), "temperature": float(temperature), "top_p": float(top_p)}
    if stop is not None:
        sp["stop"] = stop
    sp.update(sampling_params or {})
    body: Dict[str, Any] = {"model": model, "sampling_params": sp, "stream": stream, "rid": rid or uuid.uuid4().hex}
    if input_ids is not None:
        body["input_ids"] = list(input_ids)
        prompt_len = len(input_ids) if prompt_len is None else prompt_len
    else:
        body["text"] = prompt
    if slo is not None:
        body["slo"] = float(slo)
    if prompt_len is not None:
        body["prompt_len"] = int(prompt_len)
    return body


def _result(model: str, rid: str, data: Dict[str, Any], t0: float, ttft: Optional[float] = None) -> GenerateResult:
    if "error" in data:
        raise PrismError(_err_msg(data))
    meta = data.get("meta_info") or {}
    return GenerateResult(text=data.get("text", ""), model=model, rid=meta.get("id", rid),
                          prompt_tokens=meta.get("prompt_tokens"), completion_tokens=meta.get("completion_tokens"),
                          finish_reason=meta.get("finish_reason"), latency_s=time.perf_counter() - t0,
                          ttft_s=ttft, meta_info=meta)


def _err_msg(data: Any) -> str:
    if isinstance(data, dict) and isinstance(data.get("error"), dict):
        return str(data["error"].get("message", data["error"]))
    return str(data)


def _sse_data(line: Union[str, bytes]) -> Optional[str]:
    """'data: {...}' -> '{...}'; None for keep-alives, blank lines and the final [DONE]."""
    if isinstance(line, bytes):
        line = line.decode("utf-8", "replace")
    line = line.strip()
    if not line.startswith("data:"):
        return None
    line = line[5:].strip()
    return None if line in ("", "[DONE]") else line


class _Delta:
    """SGLang streams the whole text generated so far in every chunk; turn that into new pieces."""

    def __init__(self):
        self.text = ""

    def __call__(self, full: str) -> str:
        piece = full[len(self.text):] if full.startswith(self.text) else full
        self.text = full
        return piece


class _ChatTemplates:
    def __init__(self):
        self._tok: Dict[str, Any] = {}

    def render(self, tokenizer: str, messages: List[Dict[str, str]]) -> List[int]:
        if tokenizer not in self._tok:
            from transformers import AutoTokenizer  # optional dependency
            self._tok[tokenizer] = AutoTokenizer.from_pretrained(tokenizer)
        ids = self._tok[tokenizer].apply_chat_template(messages, add_generation_prompt=True, tokenize=True)
        if hasattr(ids, "keys"):  # newer transformers return a BatchEncoding
            ids = ids["input_ids"]
        return [int(t) for t in ids]


# ----------------------------------------------------------------------------------------------- sync client
class PrismClient:
    """Blocking client. Thread-safe enough for a thread pool (one requests.Session per client)."""

    def __init__(self, base_url: str = "http://127.0.0.1:30000", timeout: float = DEFAULT_TIMEOUT_S,
                 api_key: Optional[str] = None):
        import requests

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._s = requests.Session()
        if api_key:  # server started with --api-key
            self._s.headers["Authorization"] = f"Bearer {api_key}"
        self._chat = _ChatTemplates()

    # -- server state
    def health(self) -> bool:
        try:
            return self._s.get(f"{self.base_url}/health", timeout=5).status_code == 200
        except Exception:
            return False

    def wait_until_ready(self, timeout: float = 900.0, poll_s: float = 2.0) -> None:
        """Block until the HTTP server answers /health (models marked "on" may still be loading: requests to
        them simply queue until they are)."""
        end = time.time() + timeout
        while time.time() < end:
            if self.health():
                return
            time.sleep(poll_s)
        raise TimeoutError(f"Prism at {self.base_url} not ready after {timeout:.0f} s")

    def models(self) -> List[str]:
        r = self._s.get(f"{self.base_url}/get_model_names", timeout=10)
        r.raise_for_status()
        return list(r.json())

    # -- generation
    def generate(self, model: str, prompt: Optional[str] = None, *, input_ids: Optional[Sequence[int]] = None,
                 max_new_tokens: int = 128, temperature: float = 0.0, top_p: float = 1.0,
                 stop: Union[str, List[str], None] = None, slo: Optional[float] = None,
                 prompt_len: Optional[int] = None, rid: Optional[str] = None,
                 sampling_params: Optional[Dict[str, Any]] = None, timeout: Optional[float] = None) -> GenerateResult:
        """One completion. `slo` = seconds within which you want the first token (used by the deadline policies;
        it never cancels the request unless the server runs with --abort-exceed-slos)."""
        body = _payload(model, prompt, input_ids=input_ids, max_new_tokens=max_new_tokens, temperature=temperature,
                        top_p=top_p, stop=stop, slo=slo, prompt_len=prompt_len, rid=rid,
                        sampling_params=sampling_params, stream=False)
        t0 = time.perf_counter()
        r = self._s.post(f"{self.base_url}/generate", json=body, timeout=timeout or self.timeout)
        data = _json_or_text(r)
        if r.status_code != 200:
            raise PrismError(_err_msg(data), r.status_code)
        return _result(model, body["rid"], data, t0)

    def generate_stream(self, model: str, prompt: Optional[str] = None, *, input_ids: Optional[Sequence[int]] = None,
                        max_new_tokens: int = 128, temperature: float = 0.0, top_p: float = 1.0,
                        stop: Union[str, List[str], None] = None, slo: Optional[float] = None,
                        prompt_len: Optional[int] = None, rid: Optional[str] = None,
                        sampling_params: Optional[Dict[str, Any]] = None,
                        timeout: Optional[float] = None, result: Optional[List[GenerateResult]] = None) -> Iterator[str]:
        """Yield the generated text piece by piece. Pass `result=[]` to get the final GenerateResult appended."""
        body = _payload(model, prompt, input_ids=input_ids, max_new_tokens=max_new_tokens, temperature=temperature,
                        top_p=top_p, stop=stop, slo=slo, prompt_len=prompt_len, rid=rid,
                        sampling_params=sampling_params, stream=True)
        t0, ttft, last, delta = time.perf_counter(), None, {}, _Delta()
        with self._s.post(f"{self.base_url}/generate", json=body, stream=True, timeout=timeout or self.timeout) as r:
            if r.status_code != 200:
                raise PrismError(_err_msg(_json_or_text(r)), r.status_code)
            for line in r.iter_lines():
                chunk = _sse_data(line)
                if chunk is None:
                    continue
                last = json.loads(chunk)
                if "error" in last:
                    raise PrismError(_err_msg(last))
                piece = delta(last.get("text", ""))
                if piece:
                    ttft = ttft if ttft is not None else time.perf_counter() - t0
                    yield piece
        if result is not None:
            result.append(_result(model, body["rid"], last, t0, ttft))

    def chat(self, model: str, messages: List[Dict[str, str]], *, tokenizer: str, **kw) -> GenerateResult:
        """Chat-style request. The server takes raw text/token ids, so the chat template is applied here with the
        model's Hugging Face tokenizer (`tokenizer` = the model_path of that model in the server config)."""
        ids = self._chat.render(tokenizer, messages)
        return self.generate(model, input_ids=ids, **kw)

    def chat_stream(self, model: str, messages: List[Dict[str, str]], *, tokenizer: str, **kw) -> Iterator[str]:
        ids = self._chat.render(tokenizer, messages)
        return self.generate_stream(model, input_ids=ids, **kw)


def _json_or_text(r) -> Any:
    try:
        return r.json()
    except ValueError:
        return {"error": {"message": r.text}}


# ----------------------------------------------------------------------------------------------- async client
class AsyncPrismClient:
    """asyncio client (aiohttp), for many concurrent requests from one process.

        async with AsyncPrismClient("http://127.0.0.1:30000") as client:
            results = await asyncio.gather(*(client.generate(m, p) for m, p in jobs))
    """

    def __init__(self, base_url: str = "http://127.0.0.1:30000", timeout: float = DEFAULT_TIMEOUT_S,
                 max_connections: int = 1000, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_connections = max_connections
        self._headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self._session = None
        self._chat = _ChatTemplates()

    async def __aenter__(self) -> "AsyncPrismClient":
        await self._get()
        return self

    async def __aexit__(self, *exc) -> None:
        await self.close()

    async def _get(self):
        import aiohttp

        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout), headers=self._headers,
                connector=aiohttp.TCPConnector(limit=self.max_connections))
        return self._session

    async def close(self) -> None:
        if self._session is not None:
            await self._session.close()

    async def health(self) -> bool:
        try:
            s = await self._get()
            async with s.get(f"{self.base_url}/health") as r:
                return r.status == 200
        except Exception:
            return False

    async def models(self) -> List[str]:
        s = await self._get()
        async with s.get(f"{self.base_url}/get_model_names") as r:
            r.raise_for_status()
            return list(await r.json())

    async def generate(self, model: str, prompt: Optional[str] = None, **kw) -> GenerateResult:
        body = _payload(model, prompt, input_ids=kw.pop("input_ids", None), **_defaults(kw), stream=False)
        s, t0 = await self._get(), time.perf_counter()
        async with s.post(f"{self.base_url}/generate", json=body) as r:
            data = await _ajson_or_text(r)
            if r.status != 200:
                raise PrismError(_err_msg(data), r.status)
        return _result(model, body["rid"], data, t0)

    async def generate_stream(self, model: str, prompt: Optional[str] = None, *,
                              result: Optional[List[GenerateResult]] = None, **kw) -> AsyncIterator[str]:
        body = _payload(model, prompt, input_ids=kw.pop("input_ids", None), **_defaults(kw), stream=True)
        s, t0, ttft, last, delta = await self._get(), time.perf_counter(), None, {}, _Delta()
        async with s.post(f"{self.base_url}/generate", json=body) as r:
            if r.status != 200:
                raise PrismError(_err_msg(await _ajson_or_text(r)), r.status)
            async for line in r.content:
                chunk = _sse_data(line)
                if chunk is None:
                    continue
                last = json.loads(chunk)
                if "error" in last:
                    raise PrismError(_err_msg(last))
                piece = delta(last.get("text", ""))
                if piece:
                    ttft = ttft if ttft is not None else time.perf_counter() - t0
                    yield piece
        if result is not None:
            result.append(_result(model, body["rid"], last, t0, ttft))

    async def chat(self, model: str, messages: List[Dict[str, str]], *, tokenizer: str, **kw) -> GenerateResult:
        return await self.generate(model, input_ids=self._chat.render(tokenizer, messages), **kw)


def _defaults(kw: Dict[str, Any]) -> Dict[str, Any]:
    allowed = {"max_new_tokens": 128, "temperature": 0.0, "top_p": 1.0, "stop": None, "slo": None,
               "prompt_len": None, "rid": None, "sampling_params": None}
    unknown = set(kw) - set(allowed)
    if unknown:
        raise TypeError(f"unknown argument(s): {sorted(unknown)}")
    return {k: kw.get(k, v) for k, v in allowed.items()}


async def _ajson_or_text(r) -> Any:
    try:
        return await r.json(content_type=None)
    except Exception:
        return {"error": {"message": await r.text()}}
