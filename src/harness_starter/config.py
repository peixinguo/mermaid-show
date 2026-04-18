from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class Layer:
    name: str
    level: int
    paths: tuple[str, ...]


@dataclass(frozen=True)
class QualityRules:
    max_file_lines: int
    block_print_in_python: bool
    block_console_log: bool
    block_bare_except: bool
    secret_patterns: tuple[str, ...]


@dataclass(frozen=True)
class ProjectConfig:
    root: Path
    project_name: str
    primary_language: str
    source_roots: tuple[str, ...]
    commands: dict[str, tuple[str, ...]]
    layers: tuple[Layer, ...]
    quality_rules: QualityRules
    agent_policy: dict[str, Any]


DEFAULT_VERIFY = ("python3 scripts/verify/smoke.py",)
REQUIRED_TOP_LEVEL = {
    "project_name",
    "primary_language",
    "source_roots",
    "commands",
    "layers",
    "quality_rules",
    "agent_policy",
}


def _normalize_command_list(value: Any) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, str):
        return (value,)
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return tuple(value)
    raise ValueError("commands entries must be a string or a list of strings")


def load_project_config(root: Path | None = None) -> ProjectConfig:
    repo_root = Path(root or Path(__file__).resolve().parents[2]).resolve()
    config_path = repo_root / "harness" / "project.yaml"
    if not config_path.exists():
        raise FileNotFoundError(f"missing config: {config_path}")

    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("harness/project.yaml must contain a mapping")

    missing = sorted(REQUIRED_TOP_LEVEL.difference(data.keys()))
    if missing:
        raise ValueError(f"harness/project.yaml missing keys: {', '.join(missing)}")

    source_roots = data["source_roots"]
    if not isinstance(source_roots, list) or not source_roots or not all(isinstance(item, str) for item in source_roots):
        raise ValueError("source_roots must be a non-empty list of strings")

    raw_commands = data["commands"]
    if not isinstance(raw_commands, dict):
        raise ValueError("commands must be a mapping")
    commands = {
        key: _normalize_command_list(raw_commands.get(key))
        for key in ("build", "test", "verify")
    }
    if not commands["verify"]:
        commands["verify"] = DEFAULT_VERIFY

    raw_layers = data["layers"]
    if not isinstance(raw_layers, list) or not raw_layers:
        raise ValueError("layers must be a non-empty list")
    layers: list[Layer] = []
    for entry in raw_layers:
        if not isinstance(entry, dict):
            raise ValueError("each layer must be a mapping")
        name = entry.get("name")
        level = entry.get("level")
        paths = entry.get("paths")
        if not isinstance(name, str) or not isinstance(level, int):
            raise ValueError("each layer requires string name and integer level")
        if not isinstance(paths, list) or not paths or not all(isinstance(item, str) for item in paths):
            raise ValueError(f"layer {name!r} paths must be a non-empty list of strings")
        layers.append(Layer(name=name, level=level, paths=tuple(paths)))

    raw_quality = data["quality_rules"]
    if not isinstance(raw_quality, dict):
        raise ValueError("quality_rules must be a mapping")
    quality = QualityRules(
        max_file_lines=int(raw_quality.get("max_file_lines", 400)),
        block_print_in_python=bool(raw_quality.get("block_print_in_python", True)),
        block_console_log=bool(raw_quality.get("block_console_log", True)),
        block_bare_except=bool(raw_quality.get("block_bare_except", True)),
        secret_patterns=tuple(str(item) for item in raw_quality.get("secret_patterns", [])),
    )

    agent_policy = data["agent_policy"]
    if not isinstance(agent_policy, dict):
        raise ValueError("agent_policy must be a mapping")

    return ProjectConfig(
        root=repo_root,
        project_name=str(data["project_name"]),
        primary_language=str(data["primary_language"]),
        source_roots=tuple(source_roots),
        commands=commands,
        layers=tuple(layers),
        quality_rules=quality,
        agent_policy=agent_policy,
    )
