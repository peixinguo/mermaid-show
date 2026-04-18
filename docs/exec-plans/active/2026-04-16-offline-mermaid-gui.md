# 2026-04-16-offline-mermaid-gui

## Objective
Build a lightweight offline Mermaid rendering tool for Windows 10 that runs from source code: user enters Mermaid text in a simple GUI and sees rendered flowchart output locally without internet access.

## Affected Areas
- code paths: `src/mermaid_show_app/`
- docs: `README.md`
- config: `pyproject.toml`

## Plan
1. Add a minimal Python launcher that serves a local static web UI and optionally opens the browser automatically.
2. Implement local HTML/CSS/JS UI with Mermaid integration, sample diagram, render/reset/copy/export actions, and no external network dependencies.
3. Update packaging and documentation with run instructions for offline Windows usage, then validate with repository checks.

## Validation
- `python3 scripts/validate.py --task offline-mermaid-gui`

## Rollback
Remove the new `src/mermaid_show_app` package and revert `README.md`/`pyproject.toml` edits to return to the previous harness-template-only state.
