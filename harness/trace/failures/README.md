# Failure Trace Schema

Each failure record is one JSON file under this directory.

Required keys:
- `timestamp`: ISO8601 datetime
- `task`: task identifier
- `stage`: one of build/lint-arch/lint-quality/test/verify
- `error`: short error summary
- `attempts`: integer retry count
- `resolution`: one of fixed/escalated/open
- `notes`: optional array of strings with extra debugging context

Example:
```json
{
  "timestamp": "2026-04-15T11:20:00+08:00",
  "task": "bootstrap-harness-template",
  "stage": "lint-quality",
  "error": "console.log in src/app/ui/index.ts",
  "attempts": 1,
  "resolution": "open",
  "notes": ["Detected by lint_quality.py"]
}
```
