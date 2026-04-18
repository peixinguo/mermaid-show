#!/usr/bin/env python3
"""Initialize the starter template for a new repository."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

TEXT_FILES = [
    ROOT / "README.md",
    ROOT / "AGENTS.md",
    ROOT / "docs" / "BOOTSTRAP.md",
    ROOT / "docs" / "exec-plans" / "active" / "2026-04-15-bootstrap-harness-template.md",
]
DEFAULT_LAYERS = [
    {"name": "shared", "level": 0, "paths": ["src/app/shared"]},
    {"name": "core", "level": 1, "paths": ["src/app/core"]},
    {"name": "delivery", "level": 2, "paths": ["src/app/api", "src/app/cli"]},
]


def read_current_project_name() -> str:
    config_path = ROOT / "harness" / "project.yaml"
    payload = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    return str(payload.get("project_name", "Harness Starter"))


def read_current_project_slug() -> str:
    pyproject = ROOT / "pyproject.toml"
    if not pyproject.exists():
        return "harness-starter"
    text = pyproject.read_text(encoding="utf-8")
    match = re.search(r'^name\s*=\s*"([^"]+)"', text, flags=re.MULTILINE)
    if not match:
        return "harness-starter"
    return match.group(1)


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or "new-project"


def parse_layer_spec(value: str) -> dict[str, object]:
    parts = value.split(":", 2)
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("layer must use format name:level:path1,path2")
    name, level_text, paths_text = parts
    if not name:
        raise argparse.ArgumentTypeError("layer name must not be empty")
    try:
        level = int(level_text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("layer level must be an integer") from exc
    paths = [item.strip() for item in paths_text.split(",") if item.strip()]
    if not paths:
        raise argparse.ArgumentTypeError("layer must declare at least one path")
    return {"name": name.strip(), "level": level, "paths": paths}


def replace_text(path: Path, replacements: list[tuple[str, str]]) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in replacements:
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def update_text_files(project_name: str, project_slug: str) -> None:
    current_name = read_current_project_name()
    current_slug = read_current_project_slug()
    replacements = [
        (current_name, project_name),
        (current_slug, project_slug),
        ("Harness Starter", project_name),
        ("Mermaid Show", project_name),
        ("harness-starter", project_slug),
        ("mermaid-show", project_slug),
        ("bootstrap-harness-template", f"bootstrap-{project_slug}"),
    ]
    for path in TEXT_FILES:
        if path.exists():
            replace_text(path, replacements)


def update_project_config(
    project_name: str,
    primary_language: str,
    source_roots: list[str] | None,
    build_commands: list[str] | None,
    test_commands: list[str] | None,
    verify_commands: list[str] | None,
    layers: list[dict[str, object]] | None,
) -> None:
    config_path = ROOT / "harness" / "project.yaml"
    payload = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    payload["project_name"] = project_name
    payload["primary_language"] = primary_language
    if source_roots:
        payload["source_roots"] = source_roots
    if build_commands is not None:
        payload.setdefault("commands", {})["build"] = build_commands
    if test_commands is not None:
        payload.setdefault("commands", {})["test"] = test_commands
    if verify_commands is not None:
        payload.setdefault("commands", {})["verify"] = verify_commands
    if layers:
        payload["layers"] = layers
    config_path.write_text(yaml.safe_dump(payload, sort_keys=False, allow_unicode=True), encoding="utf-8")


def update_pyproject(project_slug: str) -> None:
    pyproject = ROOT / "pyproject.toml"
    if not pyproject.exists():
        return
    text = pyproject.read_text(encoding="utf-8")
    text = re.sub(r'^name\s*=\s*"[^"]+"', f'name = "{project_slug}"', text, count=1, flags=re.MULTILINE)
    pyproject.write_text(text, encoding="utf-8")


def prompt_value(label: str, default: str | None = None) -> str:
    prompt = f"{label}"
    if default:
        prompt += f" [{default}]"
    prompt += ": "
    value = input(prompt).strip()
    return value or (default or "")


def prompt_yes_no(label: str, default: bool = False) -> bool:
    hint = "Y/n" if default else "y/N"
    value = input(f"{label} [{hint}]: ").strip().lower()
    if not value:
        return default
    return value in {"y", "yes"}


def collect_interactive_values() -> argparse.Namespace:
    print("Interactive bootstrap for harness-starter")
    print("Press Enter to accept the default shown in brackets.")

    project_name = prompt_value("Project name")
    if not project_name:
        raise SystemExit("project name is required")

    suggested_slug = slugify(project_name)
    project_slug = prompt_value("Project slug", suggested_slug)
    primary_language = prompt_value("Primary language", "generic")
    source_root = prompt_value("Primary source root", "src")

    build_commands: list[str] | None = None
    test_commands: list[str] | None = None
    verify_commands: list[str] | None = None
    layers: list[dict[str, object]] | None = None

    if prompt_yes_no("Override default build/test/verify commands?", default=False):
        build = prompt_value("Build command", "python3 -m compileall -q src")
        test = prompt_value("Test command", "python3 -m unittest discover -s tests -p 'test_*.py'")
        verify = prompt_value("Verify command", "python3 scripts/verify/smoke.py")
        build_commands = [build] if build else []
        test_commands = [test] if test else []
        verify_commands = [verify] if verify else []

    if prompt_yes_no("Override default layer mapping?", default=False):
        print("Enter one layer per line as name:level:path1,path2 .")
        print("Submit an empty line when finished.")
        custom_layers: list[dict[str, object]] = []
        while True:
            raw = input("Layer: ").strip()
            if not raw:
                break
            custom_layers.append(parse_layer_spec(raw))
        if custom_layers:
            layers = custom_layers

    return argparse.Namespace(
        project_name=project_name,
        project_slug=project_slug,
        primary_language=primary_language,
        source_roots=[source_root],
        build_commands=build_commands,
        test_commands=test_commands,
        verify_commands=verify_commands,
        layers=layers,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize harness-starter for a new repository")
    parser.add_argument("--project-name", help="Human-readable project name")
    parser.add_argument("--project-slug", help="Package/repository slug; defaults to a slugified project name")
    parser.add_argument("--primary-language", default="generic", help="Primary language marker stored in harness/project.yaml")
    parser.add_argument("--source-root", action="append", dest="source_roots", help="Repeatable source root override")
    parser.add_argument("--build-command", action="append", dest="build_commands", help="Repeatable build command override")
    parser.add_argument("--test-command", action="append", dest="test_commands", help="Repeatable test command override")
    parser.add_argument("--verify-command", action="append", dest="verify_commands", help="Repeatable verify command override")
    parser.add_argument("--layer", action="append", type=parse_layer_spec, dest="layers", help="Layer format: name:level:path1,path2")
    parser.add_argument("--interactive", action="store_true", help="Prompt for missing setup values interactively")
    args = parser.parse_args()

    if args.interactive:
        interactive_args = collect_interactive_values()
        for key, value in vars(interactive_args).items():
            if value is not None:
                setattr(args, key, value)

    if not args.project_name:
        parser.error("--project-name is required unless --interactive is used")

    project_slug = args.project_slug or slugify(args.project_name)
    update_text_files(args.project_name, project_slug)
    update_project_config(
        project_name=args.project_name,
        primary_language=args.primary_language,
        source_roots=args.source_roots,
        build_commands=args.build_commands,
        test_commands=args.test_commands,
        verify_commands=args.verify_commands,
        layers=args.layers or None,
    )
    update_pyproject(project_slug)

    print(f"Initialized template for {args.project_name} ({project_slug}).")
    print("Next: review docs/PRODUCT_SENSE.md, adjust layer paths if needed, then run python3 scripts/validate.py --task bootstrap-smoke")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
