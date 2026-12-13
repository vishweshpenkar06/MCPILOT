# Recording the 60-second demo

Everything is prepared; recording is a manual step (needs a screen recorder).

## Option A — asciinema (recommended, easiest)

```bash
# terminal 1: model server (Q5 GGUF, Vulkan)
LLAMA_SERVER_BIN=/tmp/opencode/llama-cpp/llama-b13171/llama-server \
MODEL_PATH=models/mcpilot-q5_k_m.gguf PORT=18080 bash scripts/serve_llamacpp.sh

# terminal 2: record
asciinema rec assets/demo.cast
uv run --no-sync python scripts/demo_cli.py "Find the docs about rate limiting in acme/api, top 3 results"
uv run --no-sync python scripts/demo_cli.py "plese read /home/dev/acme-api/config/settings.py" --preset repo
uv run --no-sync python scripts/demo_cli.py "Book a flight from Pune to Mumbai on 2026-02-23" --preset mixed
uv run --no-sync python scripts/benchmark.py --url http://127.0.0.1:18080 --n 20 --concurrency 1
exit   # stops the recording → assets/demo.cast
asciinema convert assets/demo.cast assets/demo.gif   # needs agg: https://github.com/asciinema/agg
```

## Option B — vhs tape (scripted, reproducible)

Tape file: [`demo.tape`](demo.tape). Run `vhs docs/demo.tape` (install: https://github.com/charmbracelet/vhs). It types the same commands and writes `assets/demo.gif`.

## Script beats (60 seconds)

1. (0–10s) Show the server starting: Q5 model loads on Vulkan1, health OK.
2. (10–25s) Route a docs-search query → strict JSON `search_docs` call + latency line.
3. (25–40s) Route a typo'd filesystem query → JSON call (shows robustness to messy input).
4. (40–50s) Route a flight request with the mixed preset → `book_flight`-style call or honest abstention — whichever the model returns is fine; do not edit output.
5. (50–60s) Benchmark one-liner → p95 latency on screen; end card: repo + HF links.

## Notes

- Do not show `.env`, tokens, or `nvidia-smi` output with usernames beyond what's needed.
- Keep terminal font ≥14px; use the repo root as cwd so commands are short.
- After recording, verify `assets/demo.gif` is linked from the README demo section and commit it.
