#!/usr/bin/env python3
"""Convert failure summaries into actionable next-step guidance."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARY_FILE = ROOT / "harness" / "memory" / "failure_patterns" / "latest-summary.json"
OUT_DIR = ROOT / "harness" / "memory" / "procedural"


def main() -> int:
    if not SUMMARY_FILE.exists():
        print("refiner: missing critic summary, run scripts/critic.py first")
        return 1

    summary = json.loads(SUMMARY_FILE.read_text(encoding="utf-8"))
    lines = [
        f"# Refinement Suggestions ({datetime.now().isoformat(timespec='seconds')})",
        "",
        f"Total traced failures: {summary.get('total', 0)}",
        "",
        "## Suggested improvements",
    ]
    stage_items = summary.get("by_stage", [])
    if stage_items:
        stage, count = stage_items[0]
        lines.append(f"- Tighten the `{stage}` stage first ({count} recurring failures).")
    for error, count in summary.get("top_errors", [])[:3]:
        lines.append(f"- Turn `{error}` into a stronger rule, test, or document hint ({count} times).")
    if len(lines) == 5:
        lines.append("- No recurring failure pattern yet; keep collecting traces.")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "latest-refinement.md"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"refiner: wrote {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
