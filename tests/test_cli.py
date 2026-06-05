from __future__ import annotations

import subprocess
import sys
import textwrap
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args: str, cwd: Path = PROJECT_ROOT):
    return subprocess.run(
        [sys.executable, "-m", "cli_golden_harness.cli", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def test_cli_passing_example_returns_zero():
    result = run_cli("run", "examples/basic/golden.toml")

    assert result.returncode == 0


def test_cli_failing_example_returns_one():
    result = run_cli("run", "examples/failing/golden.toml")

    assert result.returncode == 1


def test_cli_output_writes_report_file(tmp_path):
    output = tmp_path / "report.json"

    result = run_cli("run", "examples/basic/golden.toml", "--format", "json", "--output", str(output))

    assert result.returncode == 0
    assert output.exists()
    assert '"tool": "cli-golden-harness"' in output.read_text(encoding="utf-8")


def test_cli_case_runs_only_named_case():
    result = run_cli("run", "examples/basic/golden.toml", "--case", "hello")

    assert result.returncode == 0
    assert "hello" in result.stdout
    assert "skipped=2" in result.stdout
    assert "stderr-demo" not in result.stdout


def test_cli_no_values_hides_stdout_stderr_preview(tmp_path):
    (tmp_path / "golden").mkdir()
    (tmp_path / "golden" / "out.txt").write_text("old\n", encoding="utf-8")
    (tmp_path / "golden" / "err.txt").write_text("", encoding="utf-8")
    config = tmp_path / "golden.toml"
    config.write_text(
        textwrap.dedent(
            f"""
            version = 1

            [defaults]
            timeout = 5
            cwd = "."

            [[cases]]
            name = "hidden"
            command = [{sys.executable!r}, "-c", "print('token=SHOULD_NOT_SHOW')"]
            stdout = "golden/out.txt"
            stderr = "golden/err.txt"
            """
        ),
        encoding="utf-8",
    )

    result = run_cli("run", str(config), "--no-values", cwd=tmp_path)

    assert result.returncode == 1
    assert "SHOULD_NOT_SHOW" not in result.stdout
    assert "stdout diff preview" not in result.stdout


def test_cli_list_cases_does_not_run_commands():
    result = run_cli("run", "examples/basic/golden.toml", "--list-cases")

    assert result.returncode == 0
    assert "hello" in result.stdout
    assert "command:" in result.stdout
    assert "PASS" not in result.stdout


def test_cli_dry_run_does_not_run_commands():
    result = run_cli("run", "examples/basic/golden.toml", "--dry-run")

    assert result.returncode == 0
    assert "cli-golden-harness dry run" in result.stdout
    assert "expected_exit_code" in result.stdout


def test_cli_output_refuses_overwrite_without_force(tmp_path):
    output = tmp_path / "report.txt"
    output.write_text("existing", encoding="utf-8")

    result = run_cli("run", "examples/basic/golden.toml", "--output", str(output))

    assert result.returncode == 2
    assert output.read_text(encoding="utf-8") == "existing"


def test_cli_output_force_overwrites(tmp_path):
    output = tmp_path / "report.txt"
    output.write_text("existing", encoding="utf-8")

    result = run_cli("run", "examples/basic/golden.toml", "--output", str(output), "--force")

    assert result.returncode == 0
    assert "cli-golden-harness report" in output.read_text(encoding="utf-8")


def test_cli_jobs_runs_in_parallel_option():
    result = run_cli("run", "examples/basic/golden.toml", "--jobs", "2")

    assert result.returncode == 0


def test_cli_update_rejects_parallel_jobs():
    result = run_cli("run", "examples/basic/golden.toml", "--update", "--jobs", "2")

    assert result.returncode == 2
    assert "--update cannot be combined" in result.stderr


def test_cli_junit_sarif_and_annotations_formats():
    junit = run_cli("run", "examples/basic/golden.toml", "--format", "junit")
    sarif = run_cli("run", "examples/failing/golden.toml", "--format", "sarif")
    annotations = run_cli("run", "examples/failing/golden.toml", "--format", "github-annotations")

    assert junit.returncode == 0
    assert "<testsuite" in junit.stdout
    assert sarif.returncode == 1
    assert json.loads(sarif.stdout)["version"] == "2.1.0"
    assert annotations.returncode == 1
    assert annotations.stdout.startswith("::error")
