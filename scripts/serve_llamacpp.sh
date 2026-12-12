#!/usr/bin/env bash
set -euo pipefail

MODEL_PATH="${MODEL_PATH:-models/mcpilot-q5_k_m.gguf}"
LLAMA_CPP_DIR="${LLAMA_CPP_DIR:-../llama.cpp}"
LLAMA_SERVER_BIN="${LLAMA_SERVER_BIN:-$LLAMA_CPP_DIR/build/bin/llama-server}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8080}"
DEVICE="${DEVICE:-Vulkan1}"

exec "$LLAMA_SERVER_BIN" \
  -m "$MODEL_PATH" \
  --host "$HOST" \
  --port "$PORT" \
  --device "$DEVICE" \
  -c 2048 \
  -np 1 \
  -ngl 99 \
  --jinja
