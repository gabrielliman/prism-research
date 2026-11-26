# Installing Prism

Two ways. **Docker is the recommended one**: the image already has SGLang 0.3.4, kvcached, Redis and every
dependency, and your checkout is mounted into it, so you never rebuild for code changes.

## Requirements

- Linux with an NVIDIA GPU and driver supporting CUDA 12.1 (driver ≥ 530).
- GPU memory: at least the largest model's weights plus a few GB of KV cache. The quickstart needs 24 GB.
- Host RAM: Prism keeps the weights of **every** configured model in CPU shared memory (that is what makes
  activations fast), so you need RAM ≥ the sum of all model weights, plus ~20 GB.
- Disk: the Hugging Face checkpoints of your models.

## Option A: Docker (recommended)

Install Docker and the [NVIDIA container toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html),
then:

```bash
git clone -b prism-release <this repository> prism && cd prism
docker pull gabrielliman/prism:sglang0.3.4-cu121        # ~26 GB, once
scripts/prism_docker.sh examples/prism/configs/quickstart_1gpu.json
```

`scripts/prism_docker.sh` runs the container with the right options (`--gpus`, `--ipc=host`, `--network=host`, a
high open-files limit), mounts this checkout and your Hugging Face cache (`~/.cache/huggingface`, change with
`HF_CACHE=...`), forwards every `PRISM_*` variable you set, and starts `scripts/prism_serve.sh` inside. The server
listens on the host's port 30000.

Useful variables:

| Variable | Meaning |
| --- | --- |
| `HF_CACHE=/path` | Hugging Face cache on the host (models are downloaded there on first use) |
| `HF_TOKEN=hf_...` | Needed for gated models such as `meta-llama/*` |
| `HF_HUB_OFFLINE=1` | Use only models already in the cache |
| `GPUS=device=1` | Which GPUs the container sees (`docker --gpus` syntax; default all) |
| `PRISM_IMAGE=...` | Use another image (e.g. one you built) |

`scripts/prism_docker.sh --shell` opens a shell in the same container, for debugging or running the unit tests.

### Other GPU architectures

The published image compiles kvcached for sm_89 and sm_90 (RTX 4090, L40, H100, H200). For other GPUs (A100 =
8.0, A10/RTX 3090 = 8.6), build your own image:

```bash
TORCH_CUDA_ARCH_LIST="8.0;8.6;8.9;9.0" IMAGE=prism:local docker/prism/build.sh
PRISM_IMAGE=prism:local scripts/prism_docker.sh <config.json>
```

`build.sh` clones kvcached (branch `prism/shm`) next to this repository if it is not there.

## Option B: from source, in the SGLang container

This is what the image does, by hand. Use it if you cannot use the prebuilt image.

```bash
git clone -b prism-release <this repository> prism
git clone -b prism/shm https://github.com/ovg-project/kvcached.git

docker run -dit --gpus all --ipc=host --network=host --ulimit nofile=65535:65535 \
  -v "$PWD/prism":/sgl-workspace/sglang-multi-model \
  -v "$PWD/kvcached":/sgl-workspace/kvcached \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  --name prism-dev lmsysorg/sglang:v0.3.4.post2-cu121 bash
docker exec -it prism-dev bash

# inside the container
cd /sgl-workspace/sglang-multi-model && pip install -e "python[all]"
cd /sgl-workspace/kvcached && pip install -e . --no-build-isolation && python setup.py build_ext --inplace
# Redis >= 6.2 (Ubuntu 20.04's redis is 5.0, too old): build it, or point PRISM_REDIS_PORT to a Redis container
curl -fsSL https://download.redis.io/releases/redis-7.2.7.tar.gz | tar xz -C /tmp \
  && make -C /tmp/redis-7.2.7 -j BUILD_TLS=no && make -C /tmp/redis-7.2.7 install

cd /sgl-workspace/sglang-multi-model && scripts/prism_serve.sh examples/prism/configs/quickstart_1gpu.json
```

Install the Prism package **editable** (`pip install -e`): the policies find their tables in `prism_data/` relative to
the source tree.

## The client

The client side needs nothing from the above: any machine that can reach the server's port can call it with plain
HTTP. For the Python client:

```bash
pip install -e clients/python             # sync client only (needs requests)
pip install -e "clients/python[all]"      # + async client (aiohttp) and chat templates (transformers)
```

or copy `clients/python/prism_client.py` into your project: it is a single file.

## Checking the install

Unit tests (CPU only, no GPU or server), from `scripts/prism_docker.sh --shell` or any Python with numpy and torch:

```bash
python3 -m unittest tests/*/test_*.py
KVCACHED_SRC=/sgl-workspace/kvcached python3 test/multi-model/test_memory_robustness.py
```
