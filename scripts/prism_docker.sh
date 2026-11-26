#!/usr/bin/env bash
# Run the Prism server inside the prebuilt container (no local install needed).
#
#   scripts/prism_docker.sh <model-config.json> [extra server flags...]   # start the server
#   scripts/prism_docker.sh --shell                                        # open a shell in the container
#
# Needs Docker with the NVIDIA container toolkit. This repository is mounted over the copy inside the
# image, so the code you run is always this checkout. Every PRISM_* variable you export (PRISM_PRESET,
# PRISM_PORT, ...; see scripts/prism_serve.sh) is passed to the container.
#
# Settings:
#   PRISM_IMAGE   image (default gabrielliman/prism:sglang0.3.4-cu121, CUDA 12.1, GPUs sm_89/sm_90;
#                 rebuild with docker/prism/build.sh for other GPUs, see docs/INSTALL.md)
#   HF_CACHE      host Hugging Face cache to mount (default ~/.cache/huggingface)
#   HF_TOKEN      passed through, for gated models such as meta-llama/*
#   GPUS          docker --gpus value (default all)
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
IMAGE=${PRISM_IMAGE:-gabrielliman/prism:sglang0.3.4-cu121}
HF_CACHE=${HF_CACHE:-$HOME/.cache/huggingface}
mkdir -p "$HF_CACHE"

TTY=(-i); [ -t 0 ] && TTY=(-it)
args=(--rm --gpus "${GPUS:-all}" --ipc=host --network=host --ulimit nofile=65535:65535
      -v "$REPO":/sgl-workspace/sglang-multi-model
      -v "$HF_CACHE":/root/.cache/huggingface
      -e HF_HOME=/root/.cache/huggingface -e HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-0}")
[ -n "${HF_TOKEN:-}" ] && args+=(-e HF_TOKEN)
while IFS='=' read -r k _; do args+=(-e "$k"); done < <(env | grep '^PRISM_' || true)

if [ "${1:-}" = "--shell" ]; then
  exec docker run "${TTY[@]}" "${args[@]}" -w /sgl-workspace/sglang-multi-model "$IMAGE" bash
fi
[ $# -ge 1 ] || { sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; exit 1; }
CONFIG=$(realpath "$1"); shift
CFG_DIR=$(dirname "$CONFIG")
exec docker run "${TTY[@]}" "${args[@]}" -v "$CFG_DIR":/prism-config:ro -w /sgl-workspace/sglang-multi-model \
  -e PRISM_LOG_DIR="${PRISM_LOG_DIR_IN_CONTAINER:-/sgl-workspace/sglang-multi-model/prism-logs}" \
  "$IMAGE" scripts/prism_serve.sh "/prism-config/$(basename "$CONFIG")" "$@"
