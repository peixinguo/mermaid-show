# Development

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Core Commands
```bash
python3 scripts/lint_structure.py
python3 scripts/lint_quality.py
python3 scripts/validate.py --task <task-id>
python3 scripts/verify_action.py --action "import app.shared.types from app.api.handlers"
python3 scripts/critic.py
python3 scripts/refiner.py
python3 scripts/verify/smoke.py
```

## Validation Pipeline
Validation is strict and ordered:
1. Build (`commands.build` from `harness/project.yaml`)
2. Architecture lint (`scripts/lint_structure.py`)
3. Quality lint (`scripts/lint_quality.py`)
4. Test (`commands.test` from `harness/project.yaml`)
5. Verify (`commands.verify` from `harness/project.yaml`, defaults to `scripts/verify/smoke.py`)

If one stage fails, stop, write a failure trace, and fix upstream before rerunning.

## Continuous Refinement
- `python3 scripts/validate.py --task <task-id>` writes a failure trace on any failed stage.
- `python3 scripts/critic.py` summarizes recurring failures into `harness/memory/failure_patterns/latest-summary.json`.
- `python3 scripts/refiner.py` converts that summary into `harness/memory/procedural/latest-refinement.md`.
- Use `python3 scripts/validate.py --task <task-id> --no-auto-refine` when you want traces only.

## Task Planning
- Create plan files in `docs/exec-plans/active/YYYY-MM-DD-<task>.md`.
- Include objective, affected areas, validation commands, and rollback approach.
- Move plan files to `docs/exec-plans/completed/` when accepted.
