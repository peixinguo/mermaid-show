#!/usr/bin/env python3
"""Lightweight harness smoke check."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
required = [
    ROOT / "AGENTS.md",
    ROOT / "docs" / "ARCHITECTURE.md",
    ROOT / "docs" / "DEVELOPMENT.md",
    ROOT / "harness" / "project.yaml",
]
missing = [path.relative_to(ROOT).as_posix() for path in required if not path.exists()]
if missing:
    print("verify failed: missing required files:")
    for item in missing:
        print(f"- {item}")
    raise SystemExit(1)
print("verify smoke passed")
