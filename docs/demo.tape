Output assets/demo.gif
Require vhs
Require bash

Set Shell "bash"
Set FontSize 16
Set Width 1200
Set Height 700

Type "export LLAMA_SERVER_BIN=/tmp/opencode/llama-cpp/llama-b13171/llama-server MODEL_PATH=models/mcpilot-q5_k_m.gguf PORT=18080"
Enter
Type "bash scripts/serve_llamacpp.sh"
Enter
Sleep 12s
Type "curl -s http://127.0.0.1:18080/health"
Enter
Sleep 2s

Type "uv run --no-sync python scripts/demo_cli.py \"Find the docs about rate limiting in acme/api, top 3 results\""
Enter
Sleep 6s

Type "uv run --no-sync python scripts/demo_cli.py \"plese read /home/dev/acme-api/config/settings.py\" --preset repo"
Enter
Sleep 6s

Type "uv run --no-sync python scripts/demo_cli.py \"Book a flight from Pune to Mumbai on 2026-02-23\" --preset mixed"
Enter
Sleep 6s

Type "uv run --no-sync python scripts/benchmark.py --url http://127.0.0.1:18080 --n 20 --concurrency 1"
Enter
Sleep 15s
