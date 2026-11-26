"""Measured KV memory per worker and per model (2026-11-25, D104: no output-length oracle).

kvcached counts the KV bytes it has mapped for each worker (in-use + pre-mapped pages, all layers, K and V) in the
8-byte segment SGLang's model runner creates, /dev/shm/ipc_<gpu>_<worker>_<user> (model_runner.py). The GPU scheduler's
worker pool publishes which model each worker serves in /dev/shm/prism_gpu<gpu>_workers_<user>.json (written whole, then
renamed). Joined, they give the KV each active model occupies now: exactly what leaves the GPU with it (the pages of its
running requests, kvcached's pre-mapped pages and the prefix cache's leftovers), which the policies used to estimate as
the running requests' prompt + output_len (the load generator's exact output length, an oracle no server has).
Read with plain opens: nothing is registered with Python's resource tracker. Everything is {} without kvcached.
"""
import getpass
import glob
import json
import os
import struct
from typing import Dict, Optional

SHM_DIR = "/dev/shm"


def worker_map_path(gpu_id: int, shm_dir: Optional[str] = None, user: Optional[str] = None) -> str:
    return os.path.join(shm_dir or SHM_DIR, f"prism_gpu{gpu_id}_workers_{user or getpass.getuser()}.json")


def publish_worker_map(gpu_id: int, model_to_worker: Dict[str, int], shm_dir: Optional[str] = None,
                       user: Optional[str] = None) -> None:
    """Worker pool side: {worker_id: model} of this GPU, replaced atomically. Never raises (it only feeds metrics)."""
    path = worker_map_path(gpu_id, shm_dir, user)
    tmp = f"{path}.{os.getpid()}.tmp"
    try:
        with open(tmp, "w") as f:
            json.dump({str(w): m for m, w in model_to_worker.items()}, f)
        os.replace(tmp, path)
    except OSError:
        pass


def read_worker_map(gpu_id: int, shm_dir: Optional[str] = None, user: Optional[str] = None) -> Dict[str, str]:
    try:
        with open(worker_map_path(gpu_id, shm_dir, user)) as f:
            return {str(k): v for k, v in json.load(f).items()}
    except (OSError, ValueError):
        return {}


def kv_mapped_by_worker(gpu_id: int, shm_dir: Optional[str] = None, user: Optional[str] = None) -> Dict[str, float]:
    """GB of KV kvcached has mapped for each worker of the GPU ({} without kvcached)."""
    user = user or getpass.getuser()
    out = {}
    prefix = os.path.join(shm_dir or SHM_DIR, f"ipc_{gpu_id}_")
    for path in glob.glob(prefix + f"*_{user}"):
        worker = path[len(prefix):-len(user) - 1]
        try:
            with open(path, "rb") as f:
                raw = f.read(8)
            if len(raw) == 8:
                out[worker] = max(struct.unpack("<q", raw)[0], 0) / float(1 << 30)
        except OSError:
            continue
    return out


def kv_mapped_by_model(gpu_id: int, shm_dir: Optional[str] = None, user: Optional[str] = None) -> Dict[str, float]:
    """GB of KV each model active on the GPU occupies now ({} without kvcached or before the pool published)."""
    workers = read_worker_map(gpu_id, shm_dir, user)
    mapped = kv_mapped_by_worker(gpu_id, shm_dir, user)
    return {model: mapped[w] for w, model in workers.items() if w in mapped}
