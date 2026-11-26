<div align="center">
<img src="pic/prism_logo.png" alt="Prism Logo" width="300"></img>
</div>

# Prism (extended): serve many LLMs on shared GPUs behind one HTTP API

This is a fork of [Prism](https://github.com/Multi-LLM/prism-research) ([paper](https://arxiv.org/abs/2505.04021)),
the multi-LLM serving system built on [SGLang 0.3.4](https://github.com/sgl-project/sglang) and
[kvcached](https://github.com/ovg-project/kvcached). You give Prism a list of models; it keeps the busiest ones on the
GPU and loads, unloads and swaps the others on demand, so more models than fit in GPU memory share the same GPUs.
Your program sends each request to one HTTP endpoint and names the model it wants.

What this version adds over upstream Prism:

- **Robustness fixes**: the server no longer dies or freezes when GPU memory runs out (memory accounting for
  pending activations, KV reserve on activation, dead-worker and dead-model-service detection, a deadlock breaker,
  SGLang/kvcached fixes). See [docs/CHANGES.md](docs/CHANGES.md).
- **More scheduling policies** for deciding which models stay on the GPU: Throughput swap, EDF, VLT,
  Residency-aware VLT, Max-slowdown swap, ... selectable with one variable. See [docs/POLICIES.md](docs/POLICIES.md).
- **One-command launch** (`scripts/prism_serve.sh`, or `scripts/prism_docker.sh` with the prebuilt image), a
  **Python client** (`clients/python`), runnable examples, and an HTTP 400 for requests naming an unknown model
  (upstream waited forever).

## Quick start (about 5 minutes with Docker)

Requirements: Linux, an NVIDIA GPU with 24 GB or more (sm_89/sm_90: RTX 4090, L40, H100, H200 with the prebuilt
image; see [docs/INSTALL.md](docs/INSTALL.md) for others), Docker with the NVIDIA container toolkit.

```bash
git clone -b prism-release <this repository> prism && cd prism

# 1. start the server: 3 small Qwen models, 2 loaded at start, 1 loaded when first requested
scripts/prism_docker.sh examples/prism/configs/quickstart_1gpu.json
#    ... wait for:  [prism] READY after ~100 s: http://0.0.0.0:30000  (models: ["qwen-0.5b","qwen-1.5b","qwen-3b"])

# 2. in another terminal: install the client and send requests
pip install -e "clients/python[all]"
python3 examples/prism/01_first_request.py
```

From your own program:

```python
from prism_client import PrismClient

client = PrismClient("http://127.0.0.1:30000")
out = client.generate("qwen-1.5b", "The capital of France is", max_new_tokens=16)
print(out.text)
```

or with nothing but HTTP:

```bash
curl http://127.0.0.1:30000/generate -H "Content-Type: application/json" \
  -d '{"model": "qwen-1.5b", "text": "The capital of France is", "sampling_params": {"max_new_tokens": 16}}'
```

## Documentation

| I want to... | Read |
| --- | --- |
| Install (Docker image or from source) | [docs/INSTALL.md](docs/INSTALL.md) |
| Run my first server and requests, step by step | [docs/QUICKSTART.md](docs/QUICKSTART.md) |
| **Call Prism from my program** (HTTP API, Python sync/async client, streaming, chat, concurrency) | [docs/API.md](docs/API.md) |
| Choose models, GPUs and memory (model config file, launcher settings) | [docs/CONFIGURATION.md](docs/CONFIGURATION.md) |
| Choose a scheduling policy | [docs/POLICIES.md](docs/POLICIES.md) |
| Fix a problem | [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) |
| Know what differs from upstream Prism | [docs/CHANGES.md](docs/CHANGES.md) |

## Repository layout

```text
scripts/prism_serve.sh       start a server (Redis, model sizes, policy preset, launch, wait until ready)
scripts/prism_docker.sh      the same inside the prebuilt Docker image
clients/python/              prism_client: PrismClient (sync) and AsyncPrismClient (asyncio)
examples/prism/              runnable examples and example model configs
prism_data/                  measured tables some policies need (swap times, decode speed alone)
python/sglang/multi_model/   the Prism server: HTTP frontend, global controller, policies, GPU schedulers
python/sglang/srt/           SGLang 0.3.4 runtime with Prism's changes
benchmark/multi-model/       upstream Prism benchmark client and traces
docker/prism/                image build (Dockerfile, build.sh)
tests/, test/multi-model/    unit tests (CPU only, no GPU needed)
```

## Citation

If you use Prism, please cite the original paper:

```bibtex
@misc{yu2025prismunleashinggpusharing,
  title={Prism: Unleashing GPU Sharing for Cost-Efficient Multi-LLM Serving},
  author={Shan Yu and Jiarong Xing and Yifan Qiao and Mingyuan Ma and Yangmin Li and Yang Wang and Shuo Yang and Zhiqiang Xie and Shiyi Cao and Ke Bao and Ion Stoica and Harry Xu and Ying Sheng},
  year={2025},
  eprint={2505.04021},
  archivePrefix={arXiv},
  primaryClass={cs.DC},
  url={https://arxiv.org/abs/2505.04021}
}
```

License: Apache 2.0 (see [LICENSE](LICENSE)), as upstream SGLang and Prism.
