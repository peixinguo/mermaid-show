#!/usr/bin/env python3
"""Summarize recurring validation failures into a durable pattern report."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAIL_DIR = ROOT / "harness" / "trace" / "failures"
OUT_DIR = ROOT / "harness" / "memory" / "failure_patterns"


def load_failures() -> list[dict[str, object]]:
    failures: list[dict[str, object]] = []
    for path in sorted(FAIL_DIR.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            failures.append(payload)
    return failures


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failures = load_failures()
    if not failures:
        print("critic: no failure traces found")
        return 0

    by_stage = Counter(str(item.get("stage", "unknown")) for item in failures)
    by_error = Counter(str(item.get("error", "unknown")) for item in failures)
    summary = {
        "total": len(failures),
        "by_stage": by_stage.most_common(),
        "top_errors": by_error.most_common(10),
    }
    target = OUT_DIR / "latest-summary.json"
    target.write_text(json.dumps(summary, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(f"critic: wrote {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
