from __future__ import annotations

import random
from collections.abc import Callable
from typing import Any

from jsonschema import ValidationError, validate

from mcpilot.mock import call_tool
from mcpilot.parse import parse_with_status
from mcpilot.schema import EvalRecord, Tool

TEXT_FIELDS = {
    "body",
    "city",
    "description",
    "location",
    "message",
    "name",
    "notes",
    "query",
    "text",
    "title",
}
Executor = Callable[[str, dict[str, Any], list[Tool], Any], dict[str, Any]]


def _normalize_text(value: str) -> str:
    return " ".join(value.strip().lower().split())


def arguments_match(field: str, predicted: Any, gold: Any, schema: dict[str, Any] | None) -> bool:
    if isinstance(gold, bool) or isinstance(predicted, bool):
        return predicted is gold
    if isinstance(gold, int) and isinstance(predicted, int):
        return predicted == gold
    if isinstance(gold, float) or isinstance(predicted, float):
        if not isinstance(predicted, (int, float)) or not isinstance(gold, (int, float)):
            return False
        return abs(float(predicted) - float(gold)) <= max(1e-6, 0.01 * abs(float(gold)))
    if isinstance(gold, str) and isinstance(predicted, str):
        if field in TEXT_FIELDS and not (schema and "enum" in schema):
            return _normalize_text(predicted) == _normalize_text(gold)
        return predicted == gold
    return predicted == gold


def with_defaults(arguments: dict[str, Any], tool: Tool | None) -> dict[str, Any]:
    if tool is None:
        return dict(arguments)
    properties = tool.input_schema.get("properties", {})
    merged = dict(arguments)
    for field, schema in properties.items():
        if field not in merged and isinstance(schema, dict) and "default" in schema:
            merged[field] = schema["default"]
    return merged


def compare_arguments(
    predicted: dict[str, Any],
    gold: dict[str, Any],
    tool: Tool | None,
) -> tuple[int, int, int, bool]:
    predicted = with_defaults(predicted, tool)
    gold = with_defaults(gold, tool)
    properties = tool.input_schema.get("properties", {}) if tool else {}
    keys = set(predicted) | set(gold)
    true_positive = 0
    for field in keys:
        if field in predicted and field in gold:
            schema = properties.get(field) if isinstance(properties, dict) else None
            if arguments_match(
                field, predicted[field], gold[field], schema if isinstance(schema, dict) else None
            ):
                true_positive += 1
    false_positive = len(predicted) - true_positive
    false_negative = len(gold) - true_positive
    required = tool.input_schema.get("required", []) if tool else []
    required_ok = all(
        field in predicted
        and field in gold
        and arguments_match(field, predicted[field], gold[field], properties.get(field))
        for field in required
    )
    return true_positive, false_positive, false_negative, required_ok


def f1_from_counts(true_positive: int, false_positive: int, false_negative: int) -> float:
    denominator = 2 * true_positive + false_positive + false_negative
    return 0.0 if denominator == 0 else 2 * true_positive / denominator


def _contract_valid(record: EvalRecord, raw: str) -> tuple[bool, str | None, bool]:
    result = parse_with_status(raw)
    if result.parsed is None:
        return False, None, result.json_valid
    parsed = result.parsed
    names = {tool.name for tool in record.tools}
    if parsed.tool is not None and parsed.tool not in names:
        return False, parsed.tool, result.json_valid
    if parsed.tool is not None:
        tool = next(candidate for candidate in record.tools if candidate.name == parsed.tool)
        try:
            validate(parsed.arguments, tool.input_schema)
        except ValidationError:
            return False, parsed.tool, result.json_valid
    return True, parsed.tool, result.json_valid


def score_record(
    record: EvalRecord,
    raw: str,
    executor: Executor | None = None,
) -> dict[str, Any]:
    run_executor = executor or call_tool
    contract_valid, predicted_tool, json_valid = _contract_valid(record, raw)
    gold_tool = record.gold.tool
    tool_by_name = {tool.name: tool for tool in record.tools}
    gold_tool_obj = tool_by_name.get(gold_tool) if gold_tool else None
    pred_tool_obj = tool_by_name.get(predicted_tool) if predicted_tool else None
    parsed = parse_with_status(raw).parsed if contract_valid else None

    if not contract_valid or parsed is None:
        return {
            "id": record.id,
            "json_valid": json_valid,
            "contract_valid": False,
            "tool_correct": False,
            "exact_call": False,
            "argument_tp": 0,
            "argument_fp": 0,
            "argument_fn": 0 if gold_tool is None else len(record.gold.arguments),
            "abstention_correct": False,
            "false_abstention": False,
            "execution_success": False,
        }

    if gold_tool is None:
        abstention_correct = predicted_tool is None
        return {
            "id": record.id,
            "json_valid": True,
            "contract_valid": True,
            "tool_correct": abstention_correct,
            "exact_call": abstention_correct,
            "argument_tp": 1 if abstention_correct else 0,
            "argument_fp": 0 if abstention_correct else 1,
            "argument_fn": 0 if abstention_correct else 1,
            "abstention_correct": abstention_correct,
            "false_abstention": False,
            "execution_success": abstention_correct,
        }

    tp, fp, fn, required_ok = compare_arguments(
        parsed.arguments, record.gold.arguments, gold_tool_obj
    )
    if predicted_tool != gold_tool:
        tp, fp = 0, len(with_defaults(parsed.arguments, pred_tool_obj))
        fn = len(with_defaults(record.gold.arguments, gold_tool_obj))
        required_ok = False
    execution = (
        run_executor(predicted_tool, parsed.arguments, record.tools, record.reference_at)
        if predicted_tool
        else {"ok": False}
    )
    return {
        "id": record.id,
        "json_valid": True,
        "contract_valid": True,
        "tool_correct": predicted_tool == gold_tool,
        "exact_call": predicted_tool == gold_tool and required_ok,
        "argument_tp": tp,
        "argument_fp": fp,
        "argument_fn": fn,
        "abstention_correct": False,
        "false_abstention": predicted_tool is None,
        "execution_success": bool(execution.get("ok")),
    }


def _rate(rows: list[dict[str, Any]], key: str) -> float:
    return sum(bool(row[key]) for row in rows) / len(rows) if rows else 0.0


def _bootstrap_ci(values: list[bool], seed: int, resamples: int = 1000) -> tuple[float, float]:
    if not values:
        return 0.0, 0.0
    rng = random.Random(seed)
    size = len(values)
    estimates = []
    for _ in range(resamples):
        estimates.append(sum(values[rng.randrange(size)] for _ in range(size)) / size)
    estimates.sort()
    return estimates[int(0.025 * (len(estimates) - 1))], estimates[
        int(0.975 * (len(estimates) - 1))
    ]


def summarize(rows: list[dict[str, Any]], seed: int = 42) -> dict[str, Any]:
    if not rows:
        return {
            "n": 0,
            "json_valid_rate": 0.0,
            "contract_valid_rate": 0.0,
            "tool_accuracy": 0.0,
            "tool_accuracy_ci95": [0.0, 0.0],
            "exact_call_match": 0.0,
            "exact_call_match_ci95": [0.0, 0.0],
            "argument_micro_f1": 0.0,
            "abstention_recall": 0.0,
            "false_abstention_rate": 0.0,
            "execution_success_rate": 0.0,
            "composite_score": 0.0,
        }
    total_tp = sum(int(row["argument_tp"]) for row in rows)
    total_fp = sum(int(row["argument_fp"]) for row in rows)
    total_fn = sum(int(row["argument_fn"]) for row in rows)
    argument_f1 = f1_from_counts(total_tp, total_fp, total_fn)
    no_tool_rows = [row for row in rows if row.get("is_no_tool")]
    valid_rows = [row for row in rows if not row.get("is_no_tool")]
    tool_accuracy = _rate(rows, "tool_correct")
    exact_call = _rate(rows, "exact_call")
    abstention_recall = _rate(no_tool_rows, "abstention_correct") if no_tool_rows else 0.0
    false_abstention = _rate(valid_rows, "false_abstention") if valid_rows else 0.0
    tool_ci = _bootstrap_ci([bool(row["tool_correct"]) for row in rows], seed)
    exact_ci = _bootstrap_ci([bool(row["exact_call"]) for row in rows], seed + 1)
    return {
        "n": len(rows),
        "json_valid_rate": _rate(rows, "json_valid"),
        "contract_valid_rate": _rate(rows, "contract_valid"),
        "tool_accuracy": tool_accuracy,
        "tool_accuracy_ci95": [tool_ci[0], tool_ci[1]],
        "exact_call_match": exact_call,
        "exact_call_match_ci95": [exact_ci[0], exact_ci[1]],
        "argument_micro_f1": argument_f1,
        "abstention_recall": abstention_recall,
        "false_abstention_rate": false_abstention,
        "execution_success_rate": _rate(rows, "execution_success"),
        "composite_score": 0.5 * tool_accuracy
        + 0.2 * exact_call
        + 0.2 * argument_f1
        + 0.1 * abstention_recall,
    }


def score_predictions(
    records: list[EvalRecord],
    predictions: dict[str, str],
    seed: int = 42,
    executor: Executor | None = None,
) -> dict[str, Any]:
    missing = [record.id for record in records if record.id not in predictions]
    if missing:
        raise ValueError(f"missing predictions for {len(missing)} records: {missing[:5]}")
    rows: list[dict[str, Any]] = []
    for record in records:
        row = score_record(record, predictions[record.id], executor=executor)
        row["case_type"] = record.case_type
        row["is_no_tool"] = record.case_type == "no_tool"
        row["tags"] = record.tags
        rows.append(row)
    slices: dict[str, Any] = {}
    for case_type in ("seen", "unseen", "no_tool"):
        case_rows = [row for row in rows if row["case_type"] == case_type]
        if case_rows:
            slices[case_type] = summarize(case_rows, seed=seed)
    domains = sorted(
        {tag.split(":", 1)[1] for row in rows for tag in row["tags"] if tag.startswith("domain:")}
    )
    for domain in domains:
        domain_rows = [row for row in rows if f"domain:{domain}" in row["tags"]]
        slices[f"domain:{domain}"] = summarize(domain_rows, seed=seed)
    return {"overall": summarize(rows, seed=seed), "slices": slices, "records": rows}
