from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def load_reports(results_dir: Path) -> dict[str, dict[str, Any]]:
    reports: dict[str, dict[str, Any]] = {}
    for path in sorted(results_dir.glob("*.json")):
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict) and "overall" in value:
            reports[path.stem] = value
    return reports


def svg_chart(reports: dict[str, dict[str, Any]], path: Path) -> None:
    width = 900
    left = 220
    top = 40
    row_height = 34
    max_value = 1.0
    rows = []
    y = top
    for name, report in reports.items():
        value = float(report["overall"].get("tool_accuracy", 0.0))
        bar_width = int((width - left - 120) * value / max_value)
        rows.append(
            f'<text x="10" y="{y + 18}" font-size="14">{html.escape(name)}</text>'
            f'<rect x="{left}" y="{y}" width="{bar_width}" height="20" fill="#2563eb"></rect>'
            f'<text x="{left + bar_width + 8}" y="{y + 16}" font-size="14">{value:.3f}</text>'
        )
        y += row_height
    chart_height = max(top + row_height, y + 20)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{chart_height}">'
        '<rect width="100%" height="100%" fill="white"/>' + "".join(rows) + "</svg>"
    )
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build a final summary from saved evaluation reports."
    )
    parser.add_argument("--results-dir", type=Path, default=ROOT / "evals" / "results")
    parser.add_argument("--out", type=Path, default=ROOT / "evals" / "results" / "final_summary.md")
    args = parser.parse_args()

    reports = load_reports(args.results_dir)
    lines = [
        "# Final evaluation summary",
        "",
        "| Run | n | Tool accuracy | Exact call | Contract valid | Argument F1 | Composite |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, report in reports.items():
        overall = report["overall"]
        lines.append(
            f"| {name} | {overall['n']} | {overall['tool_accuracy']:.4f} | "
            f"{overall['exact_call_match']:.4f} | {overall['contract_valid_rate']:.4f} | "
            f"{overall['argument_micro_f1']:.4f} | {overall['composite_score']:.4f} |"
        )
    lines.append("")
    lines.append("## v1 locked test vs v2 realistic test")
    lines.append("")
    lines.append("| Model | v1 tool | v2 tool | v1 exact | v2 exact | Exact gap (v2-v1) |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for name in sorted(reports):
        if not name.endswith("-test"):
            continue
        prefix = name[: -len("-test")]
        v2_name = f"{prefix}-v2"
        if v2_name not in reports:
            continue
        v1 = reports[name]["overall"]
        v2 = reports[v2_name]["overall"]
        gap = float(v2["exact_call_match"]) - float(v1["exact_call_match"])
        lines.append(
            f"| {prefix} | {float(v1['tool_accuracy']):.4f} | {float(v2['tool_accuracy']):.4f} | "
            f"{float(v1['exact_call_match']):.4f} | {float(v2['exact_call_match']):.4f} | "
            f"{gap:+.4f} |"
        )
    lines.append("")
    lines.append("Every value is read from saved JSON reports; no metric is entered by hand.")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    svg_chart(reports, args.out.with_suffix(".svg"))
    print(f"Wrote {args.out} and {args.out.with_suffix('.svg')}")


if __name__ == "__main__":
    main()
