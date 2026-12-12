from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from mcpilot.io import load_predictions, load_records
from mcpilot.parse import parse_with_status
from mcpilot.score import score_record

ROOT = Path(__file__).resolve().parents[1]


def failure_label(record, raw: str) -> str | None:
    row = score_record(record, raw)
    if row["tool_correct"] and row["exact_call"]:
        return None
    parsed = parse_with_status(raw).parsed
    if not row["json_valid"] or not row["contract_valid"]:
        if parsed is None:
            return "invalid_json_or_schema"
        if parsed.tool is not None and parsed.tool not in {tool.name for tool in record.tools}:
            return "hallucinated_tool"
        return "schema_violation"
    if record.case_type != "no_tool" and parsed is not None and parsed.tool is None:
        return "false_abstention"
    if record.case_type == "no_tool" and parsed is not None and parsed.tool is not None:
        return "failure_to_abstain"
    if parsed is not None and record.gold.tool is not None and parsed.tool == record.gold.tool:
        return "right_tool_wrong_arguments"
    return "wrong_tool_similar_description"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Confusion matrix and failure taxonomy for validation predictions."
    )
    parser.add_argument("--split", default="validation")
    parser.add_argument("--records", type=Path, default=ROOT / "data" / "processed" / "val.jsonl")
    parser.add_argument("--pred", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "error_analysis.md")
    parser.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()

    records = load_records(args.records)
    predictions = load_predictions(args.pred)
    confusion: Counter[tuple[str, str]] = Counter()
    labels: Counter[str] = Counter()
    examples: list[dict[str, object]] = []
    for record in records:
        raw = predictions[record.id]
        parsed = parse_with_status(raw).parsed
        predicted_tool = (
            parsed.tool if parsed and parsed.tool else ("null" if parsed else "<invalid>")
        )
        gold_tool = record.gold.tool or "null"
        confusion[(gold_tool, predicted_tool)] += 1
        label = failure_label(record, raw)
        if label:
            labels[label] += 1
            if len(examples) < args.limit:
                examples.append(
                    {
                        "id": record.id,
                        "case_type": record.case_type,
                        "query": record.query,
                        "gold": record.gold.model_dump(mode="json"),
                        "raw": raw,
                        "label": label,
                    }
                )

    top_confusions = [
        (count, gold, pred) for (gold, pred), count in confusion.items() if gold != pred
    ]
    top_confusions.sort(reverse=True)
    lines = [
        "# Error analysis",
        "",
        f"Split: {args.split}",
        f"Predictions: `{args.pred}`",
        "",
        "## Top confusions",
        "",
        "| Count | Gold | Predicted |",
        "|---:|---|---|",
    ]
    for count, gold, predicted in top_confusions[:20]:
        lines.append(f"| {count} | {gold} | {predicted} |")
    lines.extend(["", "## Failure taxonomy", "", "| Label | Count |", "|---|---:|"])
    for label, count in labels.most_common():
        lines.append(f"| {label} | {count} |")
    lines.extend(["", "## Examples", ""])
    for example in examples:
        lines.append(f"### {example['id']} — {example['label']}")
        lines.append("")
        lines.append(f"Query: {example['query']}")
        lines.append("")
        lines.append(f"Gold: `{json.dumps(example['gold'], sort_keys=True)}`")
        lines.append("")
        lines.append(f"Raw: `{example['raw']}`")
        lines.append("")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {args.out}")
    print(f"Failures labeled: {sum(labels.values())}; distinct labels: {len(labels)}")


if __name__ == "__main__":
    main()
