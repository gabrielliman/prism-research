#!/bin/bash
# Builds the Prism image from a minimal staged context (this repo's python/ + kvcached prism/shm).
#   IMAGE=<name:tag>              image name (default gabrielliman/prism:sglang0.3.4-cu121)
#   TORCH_CUDA_ARCH_LIST="8.0;9.0" GPU architectures to compile kvcached for (default "8.9;9.0")
#   KVCACHED=<path>               an existing kvcached checkout (default: cloned next to this repo)
#   PUSH=1                        push the image after building
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
KVCACHED="${KVCACHED:-$(dirname "$REPO")/kvcached}"
IMAGE="${IMAGE:-gabrielliman/prism:sglang0.3.4-cu121}"

[ -d "$KVCACHED" ] || git clone -b prism/shm https://github.com/ovg-project/kvcached.git "$KVCACHED"
STAGE="$(mktemp -d /tmp/prism-docker-XXXXXX)"
trap 'rm -rf "$STAGE"' EXIT
rsync -a --exclude __pycache__ --exclude '*.egg-info' "$REPO/python" "$STAGE"/
rsync -a --exclude .git --exclude build --exclude '*.so' "$KVCACHED/" "$STAGE/kvcached/"
cp "$HERE/Dockerfile" "$STAGE"/
echo "kvcached $(git -C "$KVCACHED" rev-parse --short HEAD) ($(git -C "$KVCACHED" branch --show-current))"
docker build ${TORCH_CUDA_ARCH_LIST:+--build-arg TORCH_CUDA_ARCH_LIST="$TORCH_CUDA_ARCH_LIST"} -t "$IMAGE" "$STAGE"
if [ "${PUSH:-0}" = "1" ]; then docker push "$IMAGE"; fi
