import json
import random
from datetime import UTC, datetime
from typing import Literal

from mcpilot.data import sample_candidates
from mcpilot.mock import call_tool
from mcpilot.prompts import render_messages
from mcpilot.reward import reward_for_prediction
from mcpilot.schema import EvalRecord, Tool, ToolCall
from mcpilot.score import score_predictions, score_record

REFERENCE_AT = datetime(2026, 1, 15, 9, 0, tzinfo=UTC)


def make_tools(count: int = 12) -> list[Tool]:
    tools = []
    for index in range(count):
        tools.append(
            Tool(
                name=f"tool_{index:02d}",
                description=f"Tool {index} for testing.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "repo": {"type": "string"},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
                        "threshold": {"type": "number"},
                        "when": {"type": "string"},
                    },
                    "required": ["query", "repo"],
                    "additionalProperties": False,
                },
            )
        )
    tools[0].name = "search_docs"
    return tools


def make_record(
    record_id: str = "test-000001",
    case_type: Literal["seen", "unseen", "no_tool"] = "seen",
    gold: ToolCall | None = None,
) -> EvalRecord:
    tools = make_tools()
    if gold is None:
        gold = ToolCall(
            tool="search_docs", arguments={"query": "auth", "repo": "acme/api", "limit": 3}
        )
    return EvalRecord(
        id=record_id,
        partition="test",
        case_type=case_type,
        query="Find auth docs in acme/api, top 3.",
        tools=tools,
        gold=gold,
        reference_at=REFERENCE_AT,
        tags=["domain:repo"],
    )


def test_valid_call_scores_exact() -> None:
    record = make_record()
    raw = json.dumps(
        {"tool": "search_docs", "arguments": {"query": "auth", "repo": "acme/api", "limit": 3}}
    )
    row = score_record(record, raw)
    assert row["contract_valid"] is True
    assert row["tool_correct"] is True
    assert row["exact_call"] is True
    assert row["execution_success"] is True


def test_invalid_json_and_hallucinated_tool_score_zero() -> None:
    record = make_record()
    invalid = score_record(record, "not json")
    hallucinated = score_record(
        record,
        json.dumps({"tool": "missing_tool", "arguments": {}}),
    )
    assert invalid["exact_call"] is False
    assert hallucinated["contract_valid"] is False
    assert hallucinated["tool_correct"] is False


def test_missing_required_argument_fails_exact_call() -> None:
    record = make_record()
    row = score_record(record, json.dumps({"tool": "search_docs", "arguments": {"query": "auth"}}))
    assert row["contract_valid"] is False
    assert row["exact_call"] is False


def test_correct_and_false_abstention() -> None:
    no_tool = make_record(
        case_type="no_tool",
        gold=ToolCall(tool=None, arguments={}, reason="No tool fits."),
    )
    correct = score_record(
        no_tool, json.dumps({"tool": None, "arguments": {}, "reason": "No tool fits."})
    )
    false = score_record(
        make_record(), json.dumps({"tool": None, "arguments": {}, "reason": "No tool fits."})
    )
    assert correct["abstention_correct"] is True
    assert correct["execution_success"] is True
    assert false["false_abstention"] is True
    assert false["tool_correct"] is False


def test_numeric_tolerance() -> None:
    gold = ToolCall(
        tool="search_docs",
        arguments={"query": "auth", "repo": "acme/api", "threshold": 100.0},
    )
    record = make_record(gold=gold)
    row = score_record(
        record,
        json.dumps(
            {
                "tool": "search_docs",
                "arguments": {"query": "auth", "repo": "acme/api", "threshold": 100.5},
            }
        ),
    )
    assert row["exact_call"] is True


def test_bootstrap_ci_is_stable_for_fixed_seed() -> None:
    records = [make_record(record_id=f"test-{index:06d}") for index in range(20)]
    predictions = {
        record.id: json.dumps(
            {"tool": "search_docs", "arguments": {"query": "auth", "repo": "acme/api", "limit": 3}}
        )
        for record in records
    }
    first = score_predictions(records, predictions, seed=7)
    second = score_predictions(records, predictions, seed=7)
    assert first["overall"]["tool_accuracy_ci95"] == second["overall"]["tool_accuracy_ci95"]
    assert first["overall"]["n"] == 20


def test_mock_execution_rules() -> None:
    tools = make_tools()
    ok = call_tool("search_docs", {"query": "auth", "repo": "acme/api"}, tools, REFERENCE_AT)
    bad_repo = call_tool("search_docs", {"query": "auth", "repo": "acme"}, tools, REFERENCE_AT)
    past_date = call_tool(
        "search_docs",
        {"query": "auth", "repo": "acme/api", "when": "2026-01-01T00:00:00Z"},
        tools,
        REFERENCE_AT,
    )
    assert ok["ok"] is True
    assert bad_repo["ok"] is False
    assert past_date["ok"] is False


def test_prompt_and_sampler_contracts() -> None:
    record = make_record()
    messages = render_messages(record.query, record.tools)
    assert messages[0]["role"] == "system"
    assert "single JSON" in messages[0]["content"]
    assert "search_docs" in messages[1]["content"]
    sampled = sample_candidates("search_docs", make_tools(), make_tools(3), random.Random(42))
    assert len(sampled) == 12
    assert [tool.name for tool in sampled] == sorted(tool.name for tool in sampled)


def test_reward_prefers_correct_call() -> None:
    record = make_record()
    good = reward_for_prediction(
        record,
        json.dumps({"tool": "search_docs", "arguments": {"query": "auth", "repo": "acme/api"}}),
    )
    bad = reward_for_prediction(
        record, json.dumps({"tool": None, "arguments": {}, "reason": "none"})
    )
    assert good > bad
