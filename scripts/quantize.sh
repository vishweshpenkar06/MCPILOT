#!/usr/bin/env bash
set -euo pipefail

MODEL_DIR="${1:-merged}"
LLAMA_CPP_DIR="${LLAMA_CPP_DIR:-../llama.cpp}"
LLAMA_BIN_DIR="${LLAMA_BIN_DIR:-$LLAMA_CPP_DIR/build/bin}"
CONVERT_SCRIPT="${CONVERT_SCRIPT:-$LLAMA_CPP_DIR/convert_hf_to_gguf.py}"
PYTHON_BIN="${PYTHON_BIN:-python3}"
OUT_DIR="${OUT_DIR:-models}"

mkdir -p "$OUT_DIR"
"$PYTHON_BIN" "$CONVERT_SCRIPT" "$MODEL_DIR" --outfile "$OUT_DIR/mcpilot-f16.gguf" --outtype f16
"$LLAMA_BIN_DIR/llama-quantize" "$OUT_DIR/mcpilot-f16.gguf" "$OUT_DIR/mcpilot-q4_k_m.gguf" Q4_K_M
"$LLAMA_BIN_DIR/llama-quantize" "$OUT_DIR/mcpilot-f16.gguf" "$OUT_DIR/mcpilot-q5_k_m.gguf" Q5_K_M
ls -lh "$OUT_DIR"
