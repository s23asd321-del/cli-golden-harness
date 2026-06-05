from __future__ import annotations

from pathlib import Path

from cli_golden_harness.compare import compare_case
from cli_golden_harness.models import CaseConfig, CommandRunResult, NormalizationConfig


def make_case(tmp_path: Path, expected_exit_code: int = 0) -> CaseConfig:
    return CaseConfig(
        name="demo",
        command=["python", "-c", "print('hello')"],
        expected_exit_code=expected_exit_code,
        stdout_path=tmp_path / "golden" / "out.txt",
        stderr_path=tmp_path / "golden" / "err.txt",
        cwd=tmp_path,
        timeout=5,
        stdout="golden/out.txt",
        stderr="golden/err.txt",
    )


def write_golden(tmp_path: Path, stdout: str = "hello\n", stderr: str = "") -> None:
    (tmp_path / "golden").mkdir()
    (tmp_path / "golden" / "out.txt").write_text(stdout, encoding="utf-8")
    (tmp_path / "golden" / "err.txt").write_text(stderr, encoding="utf-8")


def run_result(stdout: str = "hello\n", stderr: str = "", exit_code: int = 0) -> CommandRunResult:
    return CommandRunResult(exit_code=exit_code, stdout=stdout, stderr=stderr, duration_ms=1)


def test_stdout_match_passes(tmp_path):
    write_golden(tmp_path)

    result = compare_case(make_case(tmp_path), run_result())

    assert result.passed is True
    assert result.stdout_matched is True


def test_stdout_mismatch_fails(tmp_path):
    write_golden(tmp_path, stdout="old\n")

    result = compare_case(make_case(tmp_path), run_result(stdout="new\n"))

    assert result.passed is False
    assert result.stdout_matched is False


def test_stderr_match_passes(tmp_path):
    write_golden(tmp_path, stderr="warn\n")

    result = compare_case(make_case(tmp_path), run_result(stderr="warn\n"))

    assert result.passed is True
    assert result.stderr_matched is True


def test_exit_code_mismatch_fails(tmp_path):
    write_golden(tmp_path)

    result = compare_case(make_case(tmp_path, expected_exit_code=2), run_result(exit_code=0))

    assert result.passed is False
    assert "Exit code differed" in result.message


def test_update_creates_or_updates_golden_file(tmp_path):
    case = make_case(tmp_path)

    result = compare_case(case, run_result(stdout="created\n"), update=True)

    assert result.passed is True
    assert result.updated is True
    assert case.stdout_path.read_text(encoding="utf-8") == "created\n"


def test_missing_golden_file_fails_without_update(tmp_path):
    result = compare_case(make_case(tmp_path), run_result())

    assert result.passed is False
    assert "Missing golden file" in result.message


def test_normalized_stdout_can_match(tmp_path):
    write_golden(tmp_path, stdout="started [TIMESTAMP]\n")
    case = make_case(tmp_path)
    case = CaseConfig(
        name=case.name,
        command=case.command,
        expected_exit_code=case.expected_exit_code,
        stdout_path=case.stdout_path,
        stderr_path=case.stderr_path,
        cwd=case.cwd,
        timeout=case.timeout,
        stdout=case.stdout,
        stderr=case.stderr,
        normalize=NormalizationConfig(timestamps=True),
    )

    result = compare_case(case, run_result(stdout="started 2026-06-06T12:34:56Z\n"))

    assert result.passed is True
    assert result.normalization_applied == ["timestamps"]
