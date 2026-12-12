from __future__ import annotations

from mcpilot.schema import EvalRecord
from mcpilot.score import score_record


def reward_for_prediction(record: EvalRecord, raw: str) -> float:
    row = score_record(record, raw)
    if not row["json_valid"]:
        return -1.0
    if not row["contract_valid"]:
        return -2.0 if row["tool_correct"] is False and record.gold.tool is not None else -1.0
    reward = 1.0
    if row["tool_correct"]:
        reward += 2.0
    reward += (
        2.0 * float(row["argument_tp"]) / max(1, int(row["argument_tp"]) + int(row["argument_fn"]))
    )
    if record.case_type == "no_tool" and row["abstention_correct"]:
        reward += 1.5
    if row["false_abstention"]:
        reward -= 1.5
    if len(raw) > 2000:
        reward -= 0.5
    return reward


def batch_rewards(records: list[EvalRecord], predictions: dict[str, str]) -> dict[str, float]:
    return {record.id: reward_for_prediction(record, predictions[record.id]) for record in records}
