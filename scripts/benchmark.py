from __future__ import annotations

import argparse
import concurrent.futures
import statistics
import time


def percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round(fraction * (len(ordered) - 1)))))
    return ordered[index]


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark a llama.cpp server endpoint.")
    parser.add_argument("--url", default="http://127.0.0.1:8080")
    parser.add_argument("--n", type=int, default=20)
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--timeout", type=float, default=120.0)
    args = parser.parse_args()

    try:
        import httpx
    except ImportError as exc:
        raise SystemExit("Install the demo extra first: uv sync --extra dev --extra demo") from exc

    payload = {
        "model": "mcpilot",
        "messages": [
            {"role": "system", "content": "Respond with one JSON object only."},
            {"role": "user", "content": "Find auth docs in acme/api, top 3."},
        ],
        "temperature": 0,
        "max_tokens": 64,
    }

    def run_once() -> float:
        started = time.perf_counter()
        with httpx.Client(timeout=args.timeout) as client:
            response = client.post(f"{args.url.rstrip('/')}/v1/chat/completions", json=payload)
            response.raise_for_status()
        return time.perf_counter() - started

    started_all = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as executor:
        latencies = list(executor.map(lambda _: run_once(), range(args.n)))
    elapsed = time.perf_counter() - started_all
    result = {
        "n": args.n,
        "concurrency": args.concurrency,
        "url": args.url,
        "elapsed_seconds": elapsed,
        "calls_per_second": args.n / elapsed if elapsed else 0.0,
        "p50_seconds": percentile(latencies, 0.50),
        "p95_seconds": percentile(latencies, 0.95),
        "mean_seconds": statistics.mean(latencies) if latencies else 0.0,
    }
    print(result)


if __name__ == "__main__":
    main()
