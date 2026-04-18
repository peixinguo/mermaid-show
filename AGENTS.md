# Mermaid Show Agent Guide

This repository is a harness-style template. Treat repository files as the only source of truth.

## Quick Links
- Architecture rules: `docs/ARCHITECTURE.md`
- Build, test, validation commands: `docs/DEVELOPMENT.md`
- Product context placeholder: `docs/PRODUCT_SENSE.md`
- Bootstrap checklist: `docs/BOOTSTRAP.md`
- Execution plans: `docs/exec-plans/`
- Harness traces and memory: `harness/`
- Template configuration: `harness/project.yaml`

## Non-Negotiable Rules
- Read `harness/project.yaml` before structural changes.
- For medium and large tasks, write a plan in `docs/exec-plans/active/` before editing code.
- Before a structural change, run:
  - `python3 scripts/verify_action.py --action "..."`
- Before marking work done, run:
  - `python3 scripts/validate.py --task <task-id>`
- If the same validation failure repeats 3 times, stop and escalate with the failure trace.

## Commands
- Bootstrap template: `python3 scripts/bootstrap_template.py --interactive`
- Non-interactive bootstrap: `python3 scripts/bootstrap_template.py --project-name "My Project" --project-slug my-project`
- Structure lint: `python3 scripts/lint_structure.py`
- Quality lint: `python3 scripts/lint_quality.py`
- Full validation: `python3 scripts/validate.py --task <task-id>`
- Action pre-check: `python3 scripts/verify_action.py --action "..."`
- Critic: `python3 scripts/critic.py`
- Refiner: `python3 scripts/refiner.py`
- Verify hook: `python3 scripts/verify/smoke.py`

## Execution Protocol
- Task states: `RUNNING`, `BLOCKED`, `DONE`.
- Report only event changes: done, blocked, or explicit decision required.
- Move accepted plans from `docs/exec-plans/active/` to `docs/exec-plans/completed/`.

## Deliverable Checklist
- Plan file exists for non-trivial tasks.
- `harness/project.yaml` reflects current repo layout and commands.
- Validation passes or failure trace explains the blocker.
- Repeated failures feed `critic.py` and `refiner.py`.
