from __future__ import annotations

import json
from dataclasses import dataclass

from pydantic import ValidationError

from mcpilot.schema import ToolCall


@dataclass(frozen=True)
class ParseResult:
    raw: str
    parsed: ToolCall | None
    json_valid: bool
    error: str | None = None


def parse_strict(raw: str) -> ToolCall:
    return ToolCall.model_validate(json.loads(raw))


def parse_with_status(raw: str) -> ParseResult:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        return ParseResult(raw=raw, parsed=None, json_valid=False, error=str(exc))
    try:
        parsed = ToolCall.model_validate(value)
    except ValidationError as exc:
        return ParseResult(raw=raw, parsed=None, json_valid=True, error=str(exc))
    return ParseResult(raw=raw, parsed=parsed, json_valid=True)


def parse_lenient(raw: str) -> ToolCall | None:
    decoder = json.JSONDecoder()
    for index, char in enumerate(raw):
        if char != "{":
            continue
        try:
            value, _ = decoder.raw_decode(raw[index:])
        except json.JSONDecodeError:
            continue
        try:
            return ToolCall.model_validate(value)
        except ValidationError:
            continue
    return None
