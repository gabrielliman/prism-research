"""FinishReq with the number of tokens the request generated (2026-11-25, KV reserve without the output-length oracle).

The frontend knows, when a request ends, how many tokens it produced (SGLang's meta_info["completion_tokens"]); the
controller uses it for PRISM_KV_OUTPUT_EST=hist (the mean output of a model's last finished requests), the only output
estimate a real server can learn. A Prism-side subclass, so SGLang's io_struct is unchanged and the controller's
isinstance(recv_req, FinishReq) dispatch still takes it. Kept in this light module: the controller unpickles it.
"""
import dataclasses
from typing import Optional

from sglang.srt.managers.io_struct import FinishReq


@dataclasses.dataclass
class FinishReqTokens(FinishReq):
    output_tokens: Optional[int] = None


def completion_tokens(out) -> Optional[int]:
    """meta_info["completion_tokens"] of a frontend output dict, None when absent."""
    try:
        n = out.get("meta_info", {}).get("completion_tokens")
        return int(n) if n is not None else None
    except (AttributeError, TypeError, ValueError):
        return None
