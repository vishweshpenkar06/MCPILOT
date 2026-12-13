from __future__ import annotations

import argparse
import time
from pathlib import Path

from mcpilot.io import load_records, write_predictions
from mcpilot.prompts import render_messages

ROOT = Path(__file__).resolve().parents[1]
SPLIT_PATHS = {
    "train": ROOT / "data" / "processed" / "train.jsonl",
    "validation": ROOT / "data" / "processed" / "val.jsonl",
    "seed": ROOT / "evals" / "testset.v0.jsonl",
    "test": ROOT / "evals" / "testset.v1.jsonl",
    "v2": ROOT / "evals" / "testset.v2.jsonl",
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate predictions from a llama.cpp OpenAI-compatible server."
    )
    parser.add_argument("--split", choices=sorted(SPLIT_PATHS), default="validation")
    parser.add_argument("--base-url", default="http://127.0.0.1:8080")
    parser.add_argument("--model", default="mcpilot")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--timeout", type=float, default=120.0)
    args = parser.parse_args()

    try:
        import httpx
    except ImportError as exc:
        raise SystemExit("Install the demo extra first: uv sync --extra dev --extra demo") from exc

    records = load_records(SPLIT_PATHS[args.split])
    if args.limit:
        records = records[: args.limit]

    rows = []
    with httpx.Client(base_url=args.base_url.rstrip("/"), timeout=args.timeout) as client:
        for record in records:
            payload = {
                "model": args.model,
                "messages": render_messages(record.query, record.tools),
                "temperature": 0,
                "max_tokens": 128,
            }
            started = time.perf_counter()
            response = client.post("/v1/chat/completions", json=payload)
            response.raise_for_status()
            latency = time.perf_counter() - started
            body = response.json()
            raw = body["choices"][0]["message"]["content"]
            rows.append(
                {
                    "id": record.id,
                    "raw": raw.strip(),
                    "model": args.model,
                    "latency_seconds": latency,
                    "usage": body.get("usage"),
                    "split": args.split,
                }
            )
    write_predictions(args.out, rows)
    print(f"Wrote {len(rows)} predictions to {args.out}")


if __name__ == "__main__":
    main()
