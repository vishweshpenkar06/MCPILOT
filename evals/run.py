from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from mcpilot import __version__
from mcpilot.data import sha256_file
from mcpilot.io import load_predictions, load_records
from mcpilot.mock import call_tool
from mcpilot.score import score_predictions

ROOT = Path(__file__).resolve().parents[1]
SPLIT_PATHS = {
    "train": ROOT / "data" / "processed" / "train.jsonl",
    "validation": ROOT / "data" / "processed" / "val.jsonl",
    "seed": ROOT / "evals" / "testset.v0.jsonl",
    "test": ROOT / "evals" / "testset.v1.jsonl",
    "v2": ROOT / "evals" / "testset.v2.jsonl",
}


def markdown_report(report: dict[str, Any]) -> str:
    overall = report["overall"]
    tool_ci = overall["tool_accuracy_ci95"]
    exact_ci = overall["exact_call_match_ci95"]
    lines = [
        "# Evaluation report",
        "",
        f"- Split: {report['metadata']['split']}",
        f"- Records: {overall['n']}",
        f"- Dataset SHA-256: `{report['metadata']['dataset_sha256']}`",
        f"- Prediction SHA-256: `{report['metadata']['prediction_sha256']}`",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| JSON valid | {overall['json_valid_rate']:.4f} |",
        f"| Contract valid | {overall['contract_valid_rate']:.4f} |",
        f"| Tool accuracy | {overall['tool_accuracy']:.4f} |",
        f"| Tool accuracy 95% CI | [{tool_ci[0]:.4f}, {tool_ci[1]:.4f}] |",
        f"| Exact call match | {overall['exact_call_match']:.4f} |",
        f"| Exact call 95% CI | [{exact_ci[0]:.4f}, {exact_ci[1]:.4f}] |",
        f"| Argument micro-F1 | {overall['argument_micro_f1']:.4f} |",
        f"| Abstention recall | {overall['abstention_recall']:.4f} |",
        f"| False abstention rate | {overall['false_abstention_rate']:.4f} |",
        f"| Execution success | {overall['execution_success_rate']:.4f} |",
        f"| Composite score | {overall['composite_score']:.4f} |",
        "",
        "## Slices",
        "",
        "| Slice | n | Tool accuracy | Exact call | Contract valid |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, values in report["slices"].items():
        lines.append(
            f"| {name} | {values['n']} | {values['tool_accuracy']:.4f} | "
            f"{values['exact_call_match']:.4f} | {values['contract_valid_rate']:.4f} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Score MCPilot predictions against a locked or validation split."
    )
    parser.add_argument("--split", choices=sorted(SPLIT_PATHS), default="validation")
    parser.add_argument("--pred", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument(
        "--dummy", action="store_true", help="Score an always-abstain dummy predictor."
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if not args.dummy and args.pred is None:
        parser.error("--pred is required unless --dummy is used")

    dataset_path = SPLIT_PATHS[args.split]
    hash_files = {"test": "testset.v1.sha256", "v2": "testset.v2.sha256"}
    if args.split in hash_files:
        hash_path = ROOT / "evals" / hash_files[args.split]
        expected = hash_path.read_text(encoding="utf-8").split()[0]
        actual = sha256_file(dataset_path)
        if actual != expected:
            raise SystemExit(f"Locked test hash mismatch: expected {expected}, got {actual}")

    records = load_records(dataset_path)
    if args.dummy:
        predictions = {
            record.id: json.dumps(
                {"tool": None, "arguments": {}, "reason": "dummy predictor"}, sort_keys=True
            )
            for record in records
        }
        prediction_sha = hashlib.sha256(
            "".join(predictions[record.id] for record in records).encode("utf-8")
        ).hexdigest()
    else:
        predictions = load_predictions(args.pred)
        prediction_sha = sha256_file(args.pred)

    scored = score_predictions(records, predictions, seed=args.seed, executor=call_tool)
    report = {
        "metadata": {
            "split": args.split,
            "dataset_path": str(dataset_path.relative_to(ROOT)),
            "dataset_sha256": sha256_file(dataset_path),
            "prediction_sha256": prediction_sha,
            "dummy": args.dummy,
            "seed": args.seed,
            "package_version": __version__,
            "generated_at": datetime.now(UTC).isoformat(),
        },
        "overall": scored["overall"],
        "slices": scored["slices"],
        "records": scored["records"],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    args.report.with_suffix(".md").write_text(markdown_report(report), encoding="utf-8")
    print(f"Wrote {args.report} and {args.report.with_suffix('.md')}")
    print(
        f"Tool accuracy: {scored['overall']['tool_accuracy']:.4f}; "
        f"exact call: {scored['overall']['exact_call_match']:.4f}"
    )


if __name__ == "__main__":
    main()
