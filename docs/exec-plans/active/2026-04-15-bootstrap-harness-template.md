# 2026-04-15-bootstrap-mermaid-show

## Objective
Establish a reusable harness-style starter repository that can be copied into a new project and customized before day-one agent work.

## Affected Areas
- repository docs and task templates
- harness configuration and runtime directories
- validation and refinement scripts

## Plan
1. Create config-driven harness scripts and docs.
2. Add tests and fixtures for the starter workflow.
3. Validate the template with its own pipeline.

## Validation
- `python3 scripts/validate.py --task bootstrap-mermaid-show`

## Rollback
Remove the added harness files if the template proves too rigid for daily use.
