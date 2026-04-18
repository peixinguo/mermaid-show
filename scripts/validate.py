#!/usr/bin/env python3
"""Run the repository validation pipeline in a fixed order."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from harness_starter.config import load_project_config

FAIL_DIR = ROOT / "harness" / "trace" / "failures"
CRITIC_CMD = [sys.executable, "scripts/critic.py"]
REFINER_CMD = [sys.executable, "scripts/refiner.py"]


def run_shell_step(name: str, command: str) -> int:
    print(f"\n== {name} ==")
    print(f"$ {command}")
    result = subprocess.run(command, cwd=ROOT, shell=True, executable="/bin/zsh")
    if result.returncode != 0:
        print(f"step failed: {name} (exit {result.returncode})")
        return result.returncode
    print(f"step passed: {name}")
    return 0


def run_builtin_step(name: str, command: list[str]) -> int:
    print(f"\n== {name} ==")
    print("$ " + " ".join(command))
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode != 0:
        print(f"step failed: {name} (exit {result.returncode})")
        return result.returncode
    print(f"step passed: {name}")
    return 0


def write_failure_trace(task: str, stage: str, return_code: int, notes: list[str] | None = None) -> Path:
    FAIL_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target = FAIL_DIR / f"{stamp}-{stage}.json"
    payload = {
        "timestamp": timestamp,
        "task": task,
        "stage": stage,
        "error": f"{stage} failed with exit code {return_code}",
        "attempts": 1,
        "resolution": "open",
        "notes": notes or [],
    }
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(f"failure trace written: {target.relative_to(ROOT)}")
    return target


def run_refinement_loop() -> None:
    for command in (CRITIC_CMD, REFINER_CMD):
        print("$ " + " ".join(command))
        result = subprocess.run(command, cwd=ROOT)
        if result.returncode != 0:
            print(f"warning: {' '.join(command)} failed with exit {result.returncode}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run build/lint/test/verify pipeline")
    parser.add_argument("--task", default="manual-validate", help="Task identifier used for failure traces")
    parser.add_argument("--no-auto-refine", action="store_true", help="Disable automatic critic/refiner execution")
    args = parser.parse_args()

    config = load_project_config(ROOT)
    steps: list[tuple[str, str | list[str]]] = []
    for command in config.commands.get("build", ()):
        steps.append(("build", command))
    steps.append(("lint-arch", [sys.executable, "scripts/lint_structure.py"]))
    steps.append(("lint-quality", [sys.executable, "scripts/lint_quality.py"]))
    for command in config.commands.get("test", ()):
        steps.append(("test", command))
    verify_commands = config.commands.get("verify", ()) or ("python3 scripts/verify/smoke.py",)
    for command in verify_commands:
        steps.append(("verify", command))

    for name, command in steps:
        if isinstance(command, str):
            code = run_shell_step(name, command)
            note = command
        else:
            code = run_builtin_step(name, command)
            note = " ".join(command)
        if code != 0:
            write_failure_trace(args.task, name, code, notes=[f"command: {note}"])
            if not args.no_auto_refine:
                print("\n== refine ==")
                run_refinement_loop()
            return code

    print("\nvalidation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
