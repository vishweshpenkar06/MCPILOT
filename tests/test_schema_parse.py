from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from mcpilot.parse import parse_lenient, parse_strict, parse_with_status
from mcpilot.schema import Tool, ToolCall

REFERENCE_AT = datetime(2026, 1, 15, 9, 0, tzinfo=UTC)


def make_tool(name: str = "search_docs") -> Tool:
    return Tool(
        name=name,
        description="Search repository documentation.",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "repo": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
                "threshold": {"type": "number"},
            },
            "required": ["query", "repo"],
            "additionalProperties": False,
        },
    )


def test_strict_parser_accepts_contract_json() -> None:
    parsed = parse_strict(
        '{"tool": "search_docs", "arguments": {"query": "auth", "repo": "acme/api"}}'
    )
    assert parsed.tool == "search_docs"


def test_strict_parser_rejects_abstention_without_reason() -> None:
    result = parse_with_status('{"tool": null, "arguments": {}}')
    assert result.json_valid is True
    assert result.parsed is None
    with pytest.raises(ValidationError):
        ToolCall.model_validate({"tool": None, "arguments": {}})


def test_invalid_json_status_does_not_crash() -> None:
    result = parse_with_status("not json")
    assert result.json_valid is False
    assert result.parsed is None


def test_lenient_parser_is_demo_only() -> None:
    raw = 'Here is the call:\n```json\n{"tool": null, "arguments": {}, "reason": "none"}\n```'
    parsed = parse_lenient(raw)
    assert parsed is not None
    assert parsed.tool is None
