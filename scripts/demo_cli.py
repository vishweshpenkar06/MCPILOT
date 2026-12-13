from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from mcpilot.data import load_tools
from mcpilot.parse import parse_lenient, parse_with_status
from mcpilot.prompts import render_messages

ROOT = Path(__file__).resolve().parents[1]
REPO_TOOLS = [
    "search_docs",
    "read_file",
    "list_issues",
    "get_issue",
    "create_issue",
    "close_issue",
    "list_pull_requests",
    "get_pull_request",
    "open_pull_request",
    "add_comment",
    "search_contacts",
    "get_contact",
]
MIXED_TOOLS = [
    "search_docs",
    "create_event",
    "current_weather",
    "forecast_weather",
    "run_query",
    "create_invoice",
    "create_reservation",
    "list_files",
    "route",
    "send_email",
    "search_places",
    "convert_currency",
]


def preset_tools(name: str):
    all_tools = {tool.name: tool for tool in load_tools(ROOT / "data" / "tools" / "seen.json")}
    wanted = REPO_TOOLS if name == "repo" else MIXED_TOOLS
    return [all_tools[item] for item in wanted]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Route one query through local llama.cpp and print the JSON call."
    )
    parser.add_argument("query", nargs="+", help="User request text")
    parser.add_argument("--preset", choices=["repo", "mixed"], default="repo")
    parser.add_argument(
        "--tool", action="append", default=[], help="Extra tool name from seen.json (repeatable)"
    )
    parser.add_argument(
        "--base-url", default=os.environ.get("LLAMA_BASE_URL", "http://127.0.0.1:18080")
    )
    parser.add_argument("--model", default=os.environ.get("LLAMA_MODEL", "mcpilot-q5_k_m"))
    parser.add_argument("--timeout", type=float, default=120.0)
    args = parser.parse_args()

    try:
        import httpx
    except ImportError as exc:
        raise SystemExit("Install the demo extra first: uv sync --extra dev --extra demo") from exc

    tools = preset_tools(args.preset)
    if args.tool:
        all_tools = {tool.name: tool for tool in load_tools(ROOT / "data" / "tools" / "seen.json")}
        for name in args.tool:
            if name not in all_tools:
                raise SystemExit(f"Unknown seen tool: {name}")
            tools.append(all_tools[name])
    tools = tools[:12]

    query = " ".join(args.query)
    payload = {
        "model": args.model,
        "messages": render_messages(query, tools),
        "temperature": 0,
        "max_tokens": 128,
    }
    started = time.perf_counter()
    with httpx.Client(base_url=args.base_url.rstrip("/"), timeout=args.timeout) as client:
        response = client.post("/v1/chat/completions", json=payload)
        response.raise_for_status()
    latency_ms = (time.perf_counter() - started) * 1000
    raw = response.json()["choices"][0]["message"]["content"]
    parsed = parse_with_status(raw).parsed or parse_lenient(raw)
    print(
        json.dumps(
            parsed.model_dump(mode="json") if parsed else {"raw": raw}, indent=2, sort_keys=True
        )
    )
    print(f"latency: {latency_ms:.0f} ms | model: {args.model} | tools: {[t.name for t in tools]}")


if __name__ == "__main__":
    main()
