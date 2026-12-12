from __future__ import annotations

import json
from typing import Any

from mcpilot.schema import Tool

SYSTEM_PROMPT = (
    "You are a tool-calling router. Choose exactly one tool from the available tools, "
    "or abstain if none can satisfy the user's request. Respond with a single JSON "
    'object only, no markdown: {"tool": "<name>" | null, "arguments": {...}, '
    '"reason": "<only when abstaining>"}.'
)


def tool_payload(tools: list[Tool] | list[dict[str, Any]]) -> list[dict[str, Any]]:
    payload: list[dict[str, Any]] = []
    for tool in tools:
        if isinstance(tool, Tool):
            payload.append(tool.model_dump(by_alias=True, mode="json"))
        else:
            payload.append(tool)
    return payload


def render_messages(query: str, tools: list[Tool] | list[dict[str, Any]]) -> list[dict[str, str]]:
    tools_json = json.dumps(tool_payload(tools), separators=(",", ":"), sort_keys=True)
    user = f"Available tools:\n{tools_json}\n\nUser request:\n{query}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]
