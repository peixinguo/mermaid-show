# Bootstrap Checklist

Use this checklist right after copying `mermaid-show` into a new repository.

## One-command initialization

Run the initializer first so the obvious placeholders are replaced consistently:

```bash
python3 scripts/bootstrap_template.py --interactive
```

The interactive mode asks for the minimum useful setup values and keeps the rest on the template defaults.

If you already know the exact target layout, you can skip prompts and pass repeatable `--source-root`, `--build-command`, `--test-command`, `--verify-command`, and `--layer name:level:path1,path2` flags to update `harness/project.yaml` in the same step.

1. Rename placeholders
   - Prefer `scripts/bootstrap_template.py` over manual search/replace.
   - If needed, verify `README.md`, `AGENTS.md`, `pyproject.toml`, and `harness/project.yaml` match the new project name.
2. Define repo shape
   - Update `source_roots` in `harness/project.yaml`.
   - Replace the sample layer paths with your actual module or directory prefixes.
3. Wire real commands
   - Set `commands.build`, `commands.test`, and `commands.verify` to the project's real commands.
4. Capture product context
   - Rewrite `docs/PRODUCT_SENSE.md`.
   - Add any subsystem notes under `docs/design-docs/`.
5. Remove demo fixtures
   - Delete or replace sample content under `tests/fixtures/` if it is not useful for your repo.
6. Dry run the harness
   - Run `python3 scripts/validate.py --task bootstrap-smoke`.
   - If it fails, inspect the trace in `harness/trace/failures/` and refine the config.

A repo is ready for daily agent work when `AGENTS.md` is short, `harness/project.yaml` is accurate, and validation passes on a clean checkout.
