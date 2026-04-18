# mermaid-show

`mermaid-show` is an offline Mermaid rendering tool with a lightweight local GUI for Windows 10 (and other desktop OSes).  
Input Mermaid code on the left, render on the right, then copy or download SVG for wiki articles.

## 1) Environment Requirements
- Python 3.10+
- No internet required at runtime
- Source-code delivery supported (no `.exe` required)

All Mermaid assets are vendored in `src/mermaid_show_app/web/vendor/mermaid.bundle.txt`.

## 2) First-Time Setup

### Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

### macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## 3) Start the Tool
```bash
mermaid-show
```

After startup:
- Local URL defaults to `http://127.0.0.1:8765`
- Browser opens automatically
- No external network calls are needed

Optional flags:
```bash
mermaid-show --host 127.0.0.1 --port 8765 --no-browser
```

### Windows One-Click Start
You can also run:

```bat
start.bat
```

It will auto-create `.venv`, run `pip install -e .`, and launch `mermaid-show`.

## 4) Daily Usage (Wiki-Oriented)
1. Paste Mermaid code into the left editor.
2. Click `Render` to generate preview.
3. Choose one of:
   - `Copy SVG`: copy raw SVG XML to clipboard
   - `Download SVG`: save `diagram.svg` locally
4. In your wiki:
   - If wiki supports SVG upload: upload `diagram.svg`
   - If wiki supports inline SVG/XML: paste copied SVG content directly

## 5) Common Troubleshooting
- Port occupied: run `mermaid-show --port 8780`
- Browser not auto-opened: run URL manually from terminal output
- Mermaid syntax error: status bar will show render error details
- Clipboard policy blocked by browser/company policy: use `Download SVG` instead

## 6) Stop the Service
- In terminal, press `Ctrl + C`

## Harness Template Notes
This repository still includes harness engineering docs and scripts for structured planning and validation.

## What you get
- `AGENTS.md` as the short agent entrypoint.
- `docs/` with architecture, development, bootstrap, product-context, and plan templates.
- `scripts/` with validation, structure lint, quality lint, action pre-check, critic, refiner, and verify hooks.
- `harness/` runtime directories for tasks, traces, and memory.
- `harness/project.yaml` as the single config surface you customize per project.
- `scripts/bootstrap_template.py` to rewrite the template into a project-specific starting point.

## Quick start
```bash
cp -R ../mermaid-show my-new-project
cd my-new-project
python3 scripts/bootstrap_template.py --interactive
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python3 scripts/validate.py --task bootstrap-smoke
```

If you already know your target values, you can skip the prompts:

```bash
python3 scripts/bootstrap_template.py \
  --project-name "My New Project" \
  --project-slug my-new-project
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python3 scripts/validate.py --task bootstrap-smoke
```

Then follow `docs/BOOTSTRAP.md` to fill in source roots, commands, layer maps, and product context that are specific to the new repo.

## Bootstrap Examples
```bash
python3 scripts/bootstrap_template.py \
  --project-name "Weekly Ops" \
  --project-slug weekly-ops \
  --primary-language python \
  --source-root src \
  --build-command "python3 -m compileall -q src" \
  --test-command "python3 -m unittest discover -s tests -p 'test_*.py'" \
  --verify-command "python3 scripts/verify/smoke.py" \
  --layer shared:0:src/weekly_ops/shared \
  --layer services:1:src/weekly_ops/services \
  --layer delivery:2:src/weekly_ops/api,src/weekly_ops/cli
```

Interactive mode asks only for the essentials:
- project name
- project slug
- primary language
- primary source root
- optional command overrides
- optional layer overrides
