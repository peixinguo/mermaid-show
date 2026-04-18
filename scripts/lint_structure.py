#!/usr/bin/env python3
"""Enforce generic layer dependency direction from harness/project.yaml."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from harness_starter.config import ProjectConfig, load_project_config

IMPORT_PATTERNS = [
    re.compile(r"^\s*from\s+([\w./\-]+)\s+import\b"),
    re.compile(r"^\s*import\s+([\w./\-, ]+)"),
    re.compile(r"require\(\s*['\"]([^'\"]+)['\"]\s*\)"),
    re.compile(r"^\s*import\s+.*?\s+from\s+['\"]([^'\"]+)['\"]"),
]
CODE_EXTENSIONS = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}


def iter_source_files(config: ProjectConfig) -> list[Path]:
    files: list[Path] = []
    for root_name in config.source_roots:
        root = config.root / root_name
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if path.is_file() and path.suffix in CODE_EXTENSIONS:
                files.append(path)
    return sorted(files)


def path_matches_prefix(path: str, prefix: str) -> bool:
    normalized_path = path.replace("\\", "/").strip("./")
    normalized_prefix = prefix.replace("\\", "/").strip("./")
    return normalized_path == normalized_prefix or normalized_path.startswith(normalized_prefix + "/")


def classify_identifier(identifier: str, config: ProjectConfig) -> tuple[int, str] | None:
    normalized = identifier.strip().strip("'\"")
    normalized = normalized.replace("\\", "/")
    normalized = normalized.replace(".", "/")
    normalized = normalized.lstrip("./")
    leaf = normalized.split("/")[-1]
    for layer in config.layers:
        if normalized == layer.name or leaf == layer.name:
            return layer.level, layer.name
        for prefix in layer.paths:
            normalized_prefix = prefix.replace("\\", "/").strip("./")
            candidates = [normalized_prefix]
            parts = normalized_prefix.split("/")
            for index in range(1, len(parts)):
                candidates.append("/".join(parts[index:]))
            for candidate in candidates:
                if path_matches_prefix(normalized, candidate):
                    return layer.level, layer.name
                candidate_leaf = candidate.rstrip("/").split("/")[-1]
                if leaf == candidate_leaf:
                    return layer.level, layer.name
    return None


def classify_source(path: Path, config: ProjectConfig) -> tuple[int, str] | None:
    return classify_identifier(path.relative_to(config.root).as_posix(), config)


def extract_import_targets(text: str) -> set[str]:
    imports: set[str] = set()
    for line in text.splitlines():
        for pattern in IMPORT_PATTERNS:
            match = pattern.search(line)
            if not match:
                continue
            value = match.group(1).strip()
            if pattern.pattern.startswith(r"^\s*import\s+") and "," in value:
                for item in value.split(","):
                    imports.add(item.strip().split(" as ")[0])
            else:
                imports.add(value)
    return {item for item in imports if item}


def check() -> list[str]:
    config = load_project_config(ROOT)
    errors: list[str] = []
    for path in iter_source_files(config):
        source_layer = classify_source(path, config)
        if source_layer is None:
            continue
        source_level, source_name = source_layer
        text = path.read_text(encoding="utf-8")
        for target in sorted(extract_import_targets(text)):
            target_layer = classify_identifier(target, config)
            if target_layer is None:
                continue
            target_level, target_name = target_layer
            if source_level < target_level:
                errors.append(
                    f"{path.relative_to(config.root)} imports {target} "
                    f"({source_name}:{source_level} -> {target_name}:{target_level}). "
                    "Lower layers cannot depend on higher layers."
                )
    return errors


def main() -> int:
    errors = check()
    if errors:
        print("structure lint failed:\n")
        for entry in errors:
            print(f"- {entry}")
        return 1
    print("structure lint passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
