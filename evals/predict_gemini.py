from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

from mcpilot.io import load_records, write_predictions
from mcpilot.prompts import render_messages
from mcpilot.schema import ToolCall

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
        description="Generate frontier-baseline predictions with the Gemini API."
    )
    parser.add_argument("--split", choices=sorted(SPLIT_PATHS), default="validation")
    parser.add_argument("--model", default="gemini-3.8-flash")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit(
            "GEMINI_API_KEY is not set. Create a key in Google AI Studio and export it locally."
        )
    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise SystemExit(
            "Install the baseline extra first: uv sync --extra dev --extra baseline"
        ) from exc

    client = genai.Client()
    records = load_records(SPLIT_PATHS[args.split])
    if args.limit:
        records = records[: args.limit]

    rows = []
    for record in records:
        messages = render_messages(record.query, record.tools)
        prompt = "\n\n".join(f"{message['role']}: {message['content']}" for message in messages)
        started = time.perf_counter()
        response = client.models.generate_content(
            model=args.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0,
                max_output_tokens=128,
                response_mime_type="application/json",
                response_schema=ToolCall.model_json_schema(),
            ),
        )
        latency = time.perf_counter() - started
        usage = getattr(response, "usage_metadata", None)
        rows.append(
            {
                "id": record.id,
                "raw": (response.text or "").strip(),
                "model": response.model_version
                if getattr(response, "model_version", None)
                else args.model,
                "requested_model": args.model,
                "latency_seconds": latency,
                "usage": {
                    "prompt_tokens": getattr(usage, "prompt_token_count", None),
                    "output_tokens": getattr(usage, "candidates_token_count", None),
                    "total_tokens": getattr(usage, "total_token_count", None),
                },
                "split": args.split,
            }
        )
    write_predictions(args.out, rows)
    print(f"Wrote {len(rows)} predictions to {args.out}")


if __name__ == "__main__":
    main()
