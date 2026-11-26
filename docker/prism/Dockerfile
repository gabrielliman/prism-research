# Prism image: the SGLang 0.3.4 container with this repo's python/ package, kvcached (prism/shm branch) and
# redis-server installed. scripts/prism_docker.sh mounts your checkout over the copied code, so code changes
# need no rebuild; rebuild only for another GPU architecture (TORCH_CUDA_ARCH_LIST) or new dependencies.
#
# Build from a staged context holding python/ (this repo) and kvcached/ (prism/shm branch):
#   docker/prism/build.sh                                  # GPUs sm_89 (L40/RTX 4090) and sm_90 (H100/H200)
#   TORCH_CUDA_ARCH_LIST="8.0;8.6;8.9;9.0" docker/prism/build.sh   # also A100 / A10 / RTX 3090
FROM lmsysorg/sglang:v0.3.4.post2-cu121
ENV DEBIAN_FRONTEND=noninteractive

# Redis runs inside the container (scripts/prism_serve.sh starts it), so build redis-server
# here. Prism needs redis >= 6.2 (`LPOP key count`); Ubuntu 20.04 only has 5.0, and the official
# redis 7 binaries need libssl3. Built from the official source tarball without TLS.
ARG REDIS_VERSION=7.2.7
RUN cd /tmp && curl -fsSL https://download.redis.io/releases/redis-${REDIS_VERSION}.tar.gz | tar xz \
 && make -C redis-${REDIS_VERSION} -j"$(nproc)" BUILD_TLS=no \
 && make -C redis-${REDIS_VERSION} install PREFIX=/usr/local \
 && rm -rf /tmp/redis-${REDIS_VERSION}

# install the Prism package (docs/INSTALL.md option B does the same by hand)
COPY python /sgl-workspace/sglang-multi-model/python
RUN cd /sgl-workspace/sglang-multi-model && pip install -e "python[all]"

# install kvcached. It links against libcuda, which only exists at runtime with a GPU,
# so link against the CUDA driver stub while building.
COPY kvcached /sgl-workspace/kvcached
ARG TORCH_CUDA_ARCH_LIST="8.9;9.0"
RUN cd /sgl-workspace/kvcached \
 && ln -sf /usr/local/cuda/lib64/stubs/libcuda.so /usr/local/cuda/lib64/stubs/libcuda.so.1 \
 && export LIBRARY_PATH=/usr/local/cuda/lib64/stubs TORCH_CUDA_ARCH_LIST="${TORCH_CUDA_ARCH_LIST}" \
 && pip install -e . --no-build-isolation \
 && python3 setup.py build_ext --inplace \
 && rm -f /usr/local/cuda/lib64/stubs/libcuda.so.1

RUN pip list 2>/dev/null | grep -iE "^(sglang|vllm|torch|flashinfer|kvcached|transformers|redis) "

ENV HF_HOME=/root/.cache/huggingface
WORKDIR /sgl-workspace/sglang-multi-model
