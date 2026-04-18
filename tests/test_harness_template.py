from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from harness_starter.config import load_project_config


def run_script(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=cwd,
        text=True,
        capture_output=True,
        check=False,
    )


class HarnessStarterTemplateTest(unittest.TestCase):
    def test_load_project_config(self) -> None:
        config = load_project_config(ROOT)
        self.assertEqual(config.project_name, "Mermaid Show")
        self.assertIn("src", config.source_roots)
        self.assertTrue(config.commands["verify"])

    def test_verify_action_allows_valid_import_direction(self) -> None:
        result = run_script(
            ROOT,
            "scripts/verify_action.py",
            "--action",
            "import src/app/shared/types from src/app/api/handlers",
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_verify_action_rejects_invalid_import_direction(self) -> None:
        result = run_script(
            ROOT,
            "scripts/verify_action.py",
            "--action",
            "import src/app/api/handlers from src/app/shared/types",
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("cannot import", result.stdout)

    def test_validate_supports_task_flag(self) -> None:
        result = run_script(ROOT, "scripts/validate.py", "--help")
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        self.assertIn("--task", result.stdout)

    def test_bootstrap_template_updates_names_and_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_root = Path(tmp_dir) / "repo"
            shutil.copytree(ROOT, temp_root)
            result = run_script(
                temp_root,
                "scripts/bootstrap_template.py",
                "--project-name",
                "Demo Platform",
                "--project-slug",
                "demo-platform",
                "--primary-language",
                "python",
                "--source-root",
                "src",
                "--build-command",
                "python3 -m compileall -q src",
                "--test-command",
                "python3 -m unittest discover -s tests -p 'test_*.py'",
                "--verify-command",
                "python3 scripts/verify/smoke.py",
                "--layer",
                "shared:0:src/demo/shared",
                "--layer",
                "service:1:src/demo/service",
                "--layer",
                "delivery:2:src/demo/api,src/demo/cli",
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

            readme = (temp_root / "README.md").read_text(encoding="utf-8")
            self.assertIn("demo-platform", readme)
            self.assertIn("bootstrap_template.py", readme)

            agents = (temp_root / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("Demo Platform", agents)

            pyproject = (temp_root / "pyproject.toml").read_text(encoding="utf-8")
            self.assertIn('name = "demo-platform"', pyproject)

            payload = yaml.safe_load((temp_root / "harness" / "project.yaml").read_text(encoding="utf-8"))
            self.assertEqual(payload["project_name"], "Demo Platform")
            self.assertEqual(payload["primary_language"], "python")
            self.assertEqual(payload["layers"][0]["paths"], ["src/demo/shared"])

    def test_bootstrap_template_interactive_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_root = Path(tmp_dir) / "repo"
            shutil.copytree(ROOT, temp_root)
            interactive_input = "\n".join(
                [
                    "Interactive Demo",
                    "",
                    "python",
                    "src",
                    "n",
                    "n",
                ]
            ) + "\n"
            result = subprocess.run(
                [sys.executable, "scripts/bootstrap_template.py", "--interactive"],
                cwd=temp_root,
                text=True,
                input=interactive_input,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertIn("Interactive Demo", (temp_root / "AGENTS.md").read_text(encoding="utf-8"))
            pyproject = (temp_root / "pyproject.toml").read_text(encoding="utf-8")
            self.assertIn('name = "interactive-demo"', pyproject)
            payload = yaml.safe_load((temp_root / "harness" / "project.yaml").read_text(encoding="utf-8"))
            self.assertEqual(payload["project_name"], "Interactive Demo")
            self.assertEqual(payload["primary_language"], "python")

    def test_lint_scripts_run(self) -> None:
        structure = run_script(ROOT, "scripts/lint_structure.py")
        quality = run_script(ROOT, "scripts/lint_quality.py")
        self.assertEqual(structure.returncode, 0, msg=structure.stdout + structure.stderr)
        self.assertEqual(quality.returncode, 0, msg=quality.stdout + quality.stderr)

    def test_validate_writes_failure_trace_for_invalid_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_root = Path(tmp_dir) / "repo"
            shutil.copytree(ROOT, temp_root)
            fixture_root = ROOT / "tests" / "fixtures" / "generic-invalid-layer"
            target_app = temp_root / "src" / "app"
            if target_app.exists():
                shutil.rmtree(target_app)
            shutil.copytree(fixture_root / "src" / "app", target_app)
            config_path = temp_root / "harness" / "project.yaml"
            payload = yaml.safe_load(config_path.read_text(encoding="utf-8"))
            payload["commands"]["build"] = []
            payload["commands"]["test"] = []
            payload["commands"]["verify"] = ["python3 scripts/verify/smoke.py"]
            config_path.write_text(
                yaml.safe_dump(payload, sort_keys=False, allow_unicode=True),
                encoding="utf-8",
            )

            result = run_script(temp_root, "scripts/validate.py", "--task", "fixture-invalid", "--no-auto-refine")
            self.assertNotEqual(result.returncode, 0)
            traces = sorted((temp_root / "harness" / "trace" / "failures").glob("*.json"))
            self.assertTrue(traces, msg=result.stdout + result.stderr)
            trace_payload = json.loads(traces[-1].read_text(encoding="utf-8"))
            self.assertEqual(trace_payload["stage"], "lint-arch")
            self.assertIn("notes", trace_payload)

    def test_quality_lint_reports_console_log_and_trace_schema(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_root = Path(tmp_dir) / "repo"
            shutil.copytree(ROOT, temp_root)
            fixture_root = ROOT / "tests" / "fixtures" / "generic-invalid-quality"
            target_app = temp_root / "src" / "app"
            if target_app.exists():
                shutil.rmtree(target_app)
            shutil.copytree(fixture_root / "src" / "app", target_app)
            bad_trace = temp_root / "harness" / "trace" / "failures" / "bad.json"
            bad_trace.write_text('{"timestamp": "now"}\n', encoding="utf-8")
            result = run_script(temp_root, "scripts/lint_quality.py")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("console.log", result.stdout)
            self.assertIn("missing keys", result.stdout)

    def test_critic_and_refiner_generate_outputs(self) -> None:
        sample_file = ROOT / "harness" / "trace" / "failures" / "tmp-test-failure.json"
        sample_file.write_text(
            json.dumps(
                {
                    "timestamp": "2026-04-15T12:00:00+08:00",
                    "task": "tmp-test",
                    "stage": "lint-quality",
                    "error": "console.log in src/app/ui/index.ts",
                    "attempts": 1,
                    "resolution": "fixed",
                    "notes": ["Detected during test"],
                },
                ensure_ascii=True,
            )
            + "\n",
            encoding="utf-8",
        )
        try:
            critic = run_script(ROOT, "scripts/critic.py")
            self.assertEqual(critic.returncode, 0, msg=critic.stdout + critic.stderr)
            summary_file = ROOT / "harness" / "memory" / "failure_patterns" / "latest-summary.json"
            self.assertTrue(summary_file.exists())

            refiner = run_script(ROOT, "scripts/refiner.py")
            self.assertEqual(refiner.returncode, 0, msg=refiner.stdout + refiner.stderr)
            refine_file = ROOT / "harness" / "memory" / "procedural" / "latest-refinement.md"
            self.assertTrue(refine_file.exists())
        finally:
            if sample_file.exists():
                sample_file.unlink()

    def test_config_requires_top_level_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_root = Path(tmp_dir)
            (temp_root / "harness").mkdir()
            (temp_root / "harness" / "project.yaml").write_text("project_name: only-name\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_project_config(temp_root)


if __name__ == "__main__":
    unittest.main()
