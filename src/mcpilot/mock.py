from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from jsonschema import ValidationError, validate

from mcpilot.schema import Tool

REPO_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
DATE_FIELDS = {"date", "start", "end", "time", "when", "datetime", "timestamp"}


def _parse_datetime(value: str) -> datetime | None:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def call_tool(
    name: str,
    arguments: dict[str, Any],
    tools: list[Tool] | None = None,
    reference_at: datetime | None = None,
) -> dict[str, Any]:
    tool = None
    if tools is not None:
        tool = next((candidate for candidate in tools if candidate.name == name), None)
        if tool is None:
            return {"ok": False, "error": f"unknown tool: {name}"}
    if tool is not None:
        try:
            validate(arguments, tool.input_schema)
        except ValidationError as exc:
            return {"ok": False, "error": exc.message}
    for field, value in arguments.items():
        lowered = field.lower()
        if lowered == "repo" and isinstance(value, str) and not REPO_PATTERN.match(value):
            return {"ok": False, "error": f"invalid repo fixture: {value}"}
        if (
            reference_at is not None
            and isinstance(value, str)
            and (lowered in DATE_FIELDS or lowered.endswith("_date") or lowered.endswith("_at"))
        ):
            if re.fullmatch(r"\d{2}:\d{2}(:\d{2})?", value):
                continue
            parsed = _parse_datetime(value)
            if parsed is None:
                return {"ok": False, "error": f"invalid ISO date for {field}: {value}"}
            reference = reference_at
            if parsed.tzinfo is None and reference.tzinfo is not None:
                parsed = parsed.replace(tzinfo=reference.tzinfo)
            if parsed.tzinfo is not None and reference.tzinfo is None:
                reference = reference.replace(tzinfo=parsed.tzinfo)
            if parsed < reference:
                return {"ok": False, "error": f"date for {field} is before reference time"}
    return {"ok": True, "data": {"tool": name, "argument_keys": sorted(arguments)}}
