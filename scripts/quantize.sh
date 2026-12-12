#!/usr/bin/env bash
set -euo pipefail

MODEL_DIR="${1:-merged}"
LLAMA_CPP_DIR="${LLAMA_CPP_DIR:-../llama.cpp}"
OUT_DIR="${OUT_DIR:-models}"

mkdir -p "$OUT_DIR"
python3 "$LLAMA_CPP_DIR/convert_hf_to_gguf.py" "$MODEL_DIR" --outfile "$OUT_DIR/mcpilot-f16.gguf" --outtype f16
"$LLAMA_CPP_DIR/build/bin/llama-quantize" "$OUT_DIR/mcpilot-f16.gguf" "$OUT_DIR/mcpilot-q4_k_m.gguf" Q4_K_M
"$LLAMA_CPP_DIR/build/bin/llama-quantize" "$OUT_DIR/mcpilot-f16.gguf" "$OUT_DIR/mcpilot-q5_k_m.gguf" Q5_K_M
ls -lh "$OUT_DIR"
