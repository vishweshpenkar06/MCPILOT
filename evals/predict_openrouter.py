from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

from mcpilot.io import load_predictions, load_records, write_predictions
from mcpilot.prompts import render_messages

ROOT = Path(__file__).resolve().parents[1]
SPLIT_PATHS = {
    "train": ROOT / "data" / "processed" / "train.jsonl",
    "validation": ROOT / "data" / "processed" / "val.jsonl",
    "seed": ROOT / "evals" / "testset.v0.jsonl",
    "test": ROOT / "evals" / "testset.v1.jsonl",
    "v2": ROOT / "evals" / "testset.v2.jsonl",
}


def load_env_file() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate frontier predictions with OpenRouter.")
    parser.add_argument("--split", choices=sorted(SPLIT_PATHS), default="validation")
    parser.add_argument("--model", default="google/gemini-2.5-flash")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--max-tokens", type=int, default=128)
    args = parser.parse_args()

    load_env_file()
    api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_API_TOKEN")
    if not api_key:
        raise SystemExit("OPENROUTER_API_KEY is not set in the environment or local .env file.")

    try:
        import httpx
    except ImportError as exc:
        raise SystemExit("Install the demo extra first: uv sync --extra dev --extra demo") from exc

    records = load_records(SPLIT_PATHS[args.split])
    if args.limit:
        records = records[: args.limit]

    rows = []
    done: set[str] = set()
    if args.resume and args.out.exists():
        existing = load_predictions(args.out)
        done = set(existing)
        rows = [
            {"id": record_id, "raw": raw, "model": args.model, "split": args.split}
            for record_id, raw in existing.items()
        ]

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-Title": "MCPilot frontier baseline",
    }
    with httpx.Client(
        base_url="https://openrouter.ai/api/v1", headers=headers, timeout=args.timeout
    ) as client:
        for record in records:
            if record.id in done:
                continue
            payload = {
                "model": args.model,
                "messages": render_messages(record.query, record.tools),
                "temperature": 0,
                "max_tokens": args.max_tokens,
            }
            started = time.perf_counter()
            response = None
            for attempt in range(7):
                response = client.post("/chat/completions", json=payload)
                if response.status_code == 429 or response.status_code >= 500:
                    wait = min(60, 2**attempt * 2)
                    print(
                        f"Retry {attempt + 1} for {record.id} after HTTP "
                        f"{response.status_code}; sleeping {wait}s"
                    )
                    time.sleep(wait)
                    continue
                response.raise_for_status()
                break
            if response is None or response.status_code != 200:
                status = getattr(response, "status_code", None)
                raise RuntimeError(f"OpenRouter request failed for {record.id}: HTTP {status}")
            latency = time.perf_counter() - started
            body = response.json()
            raw = body["choices"][0]["message"]["content"] or ""
            rows.append(
                {
                    "id": record.id,
                    "raw": raw.strip(),
                    "model": body.get("model") or args.model,
                    "requested_model": args.model,
                    "latency_seconds": latency,
                    "usage": body.get("usage"),
                    "split": args.split,
                }
            )
            write_predictions(args.out, rows)
    print(f"Wrote {len(rows)} predictions to {args.out}")


if __name__ == "__main__":
    main()
