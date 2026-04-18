#!/usr/bin/env python3
"""Generic repository quality lints driven by harness/project.yaml."""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from harness_starter.config import load_project_config

CODE_EXTENSIONS = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
FAIL_DIR = ROOT / "harness" / "trace" / "failures"
REQUIRED_TRACE_KEYS = {"timestamp", "task", "stage", "error", "attempts", "resolution", "notes"}


def iter_source_files() -> list[Path]:
    config = load_project_config(ROOT)
    files: list[Path] = []
    for root_name in config.source_roots:
        root = config.root / root_name
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if path.is_file() and path.suffix in CODE_EXTENSIONS:
                files.append(path)
    return sorted(files)


def check_line_count(path: Path, max_lines: int, root: Path) -> list[str]:
    count = len(path.read_text(encoding="utf-8").splitlines())
    if count <= max_lines:
        return []
    return [f"{path.relative_to(root)} has {count} lines (> {max_lines}). Split responsibilities into smaller files."]


def check_python_ast(path: Path, block_print: bool, block_bare_except: bool, root: Path) -> list[str]:
    if path.suffix != ".py":
        return []
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    errors: list[str] = []
    for node in ast.walk(tree):
        if block_print and isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print":
            errors.append(f"{path.relative_to(root)}:{node.lineno} uses print(). Use logging or a CLI output adapter.")
        if block_bare_except and isinstance(node, ast.ExceptHandler) and node.type is None:
            errors.append(f"{path.relative_to(root)}:{node.lineno} uses bare except. Catch explicit exception types.")
    return errors


def check_console_log(path: Path, enabled: bool, root: Path) -> list[str]:
    if not enabled or path.suffix not in {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}:
        return []
    errors: list[str] = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if "console.log(" in line:
            errors.append(f"{path.relative_to(root)}:{lineno} uses console.log(). Use structured logging or a UI-safe logger.")
    return errors


def check_secrets(path: Path, patterns: tuple[re.Pattern[str], ...], root: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    for pattern in patterns:
        for match in pattern.finditer(text):
            lineno = text.count("\n", 0, match.start()) + 1
            errors.append(f"{path.relative_to(root)}:{lineno} looks like a hardcoded secret. Move it to config or environment.")
    return errors


def check_failure_trace_schema(root: Path) -> list[str]:
    if not FAIL_DIR.exists():
        return []
    errors: list[str] = []
    for path in sorted(FAIL_DIR.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{path.relative_to(root)} is invalid JSON: {exc}")
            continue
        missing = sorted(REQUIRED_TRACE_KEYS.difference(payload.keys()))
        if missing:
            errors.append(
                f"{path.relative_to(root)} missing keys: {', '.join(missing)}. Follow harness/trace/failures/README.md."
            )
    return errors


def main() -> int:
    config = load_project_config(ROOT)
    secret_patterns = tuple(re.compile(pattern) for pattern in config.quality_rules.secret_patterns)
    errors: list[str] = []
    for path in iter_source_files():
        errors.extend(check_line_count(path, config.quality_rules.max_file_lines, config.root))
        errors.extend(
            check_python_ast(
                path,
                config.quality_rules.block_print_in_python,
                config.quality_rules.block_bare_except,
                config.root,
            )
        )
        errors.extend(check_console_log(path, config.quality_rules.block_console_log, config.root))
        errors.extend(check_secrets(path, secret_patterns, config.root))

    errors.extend(check_failure_trace_schema(config.root))

    if errors:
        print("quality lint failed:\n")
        for entry in errors:
            print(f"- {entry}")
        return 1
    print("quality lint passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
