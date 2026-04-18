#!/usr/bin/env python3
"""Pre-validate structural actions against harness/project.yaml."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness_starter.config import load_project_config
from scripts.lint_structure import classify_identifier

CREATE_RE = re.compile(r"create file\s+(.+)$", re.IGNORECASE)
IMPORT_RE = re.compile(r"import\s+([\w./\-]+)\s+from\s+([\w./\-]+)", re.IGNORECASE)


def validate_create_file(action: str) -> tuple[bool, str]:
    config = load_project_config(ROOT)
    match = CREATE_RE.search(action)
    if not match:
        return False, "Could not parse create-file action. Use: create file path/to/file.ext"
    path = match.group(1).strip().replace("\\", "/")
    for source_root in config.source_roots:
        prefix = source_root.rstrip("/") + "/"
        if path == source_root.rstrip("/") or path.startswith(prefix):
            return True, f"VALID: {path} is inside configured source roots."
    return False, f"INVALID: {path} is outside configured source_roots {list(config.source_roots)}."


def validate_import(action: str) -> tuple[bool, str]:
    config = load_project_config(ROOT)
    match = IMPORT_RE.search(action)
    if not match:
        return False, "Could not parse import action. Use: import <target> from <source>"
    target = match.group(1)
    source = match.group(2)
    target_layer = classify_identifier(target, config)
    source_layer = classify_identifier(source, config)
    if target_layer is None or source_layer is None:
        return False, "Unknown module/path in action. Update harness/project.yaml layer paths first."
    if source_layer[0] < target_layer[0]:
        return False, (
            f"INVALID: {source} ({source_layer[1]}:{source_layer[0]}) cannot import "
            f"{target} ({target_layer[1]}:{target_layer[0]})."
        )
    return True, (
        f"VALID: {source} ({source_layer[1]}:{source_layer[0]}) importing "
        f"{target} ({target_layer[1]}:{target_layer[0]}) follows dependency direction."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a structural action before editing code")
    parser.add_argument("--action", required=True, help="Action sentence")
    args = parser.parse_args()

    action = args.action.strip()
    lower = action.lower()
    if lower.startswith("create file"):
        ok, message = validate_create_file(action)
    elif lower.startswith("import"):
        ok, message = validate_import(action)
    else:
        ok = False
        message = "Unsupported action. Supported: 'create file ...' and 'import ... from ...'"

    prefix = "OK" if ok else "ERR"
    print(f"{prefix} {message}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
