.PHONY: lint test gpu-check eval

lint:
	uv run --no-sync ruff check .
	uv run --no-sync ruff format --check .

test:
	uv run --no-sync pytest -q

gpu-check:
	uv run --no-sync python scripts/check_env.py --require-gpu

eval:
	uv run --no-sync python evals/run.py --split validation --pred "$(PRED)" --report "$(REPORT)"
