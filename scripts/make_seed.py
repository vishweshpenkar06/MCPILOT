from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import generate_data as gen  # noqa: E402

from mcpilot.data import load_tools  # noqa: E402

SEEN_PATH = ROOT / "data" / "tools" / "seen.json"
UNSEEN_PATH = ROOT / "data" / "tools" / "unseen.json"
OUTPUT_PATH = ROOT / "evals" / "testset.v0.jsonl"


def main() -> None:
    rng = random.Random(123)
    seen_tools = load_tools(SEEN_PATH)
    unseen_tools = load_tools(UNSEEN_PATH)
    records = []
    for tool in seen_tools[:35]:
        records.append(gen.make_seen_record("seed", "test", tool, seen_tools, unseen_tools, rng))
    for tool in unseen_tools[:7]:
        records.append(gen.make_seen_record("seed", "test", tool, seen_tools, unseen_tools, rng))
    for _ in range(8):
        records.append(gen.make_no_tool_record("seed", "test", seen_tools, rng))
    rng.shuffle(records)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as handle:
        for index, record in enumerate(records, start=1):
            record.id = f"seed-{index:06d}"
            handle.write(
                json.dumps(record.model_dump(mode="json", by_alias=True), sort_keys=True) + "\n"
            )
    print(f"Wrote {len(records)} seed records to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
