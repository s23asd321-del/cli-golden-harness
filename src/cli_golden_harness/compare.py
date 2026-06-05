"""Compare captured command output against golden files."""

from __future__ import annotations

import difflib
from pathlib import Path

from .models import CaseConfig, CaseResult, CommandRunResult, ResultStatus
from .normalize import describe_normalization, normalize_text
from .redaction import redact_text

DIFF_PREVIEW_LIMIT = 300


def _read_golden(path: Path) -> tuple[bool, str, str]:
    try:
        return True, path.read_text(encoding="utf-8"), ""
    except FileNotFoundError:
        return False, "", f"Missing golden file: {path}"
    except OSError as exc:
        return False, "", f"Could not read golden file {path}: {exc}"


def _write_golden(path: Path, value: str) -> str | None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")
    except OSError as exc:
        return f"Could not write golden file {path}: {exc}"
    return None


def _diff_preview(expected: str, actual: str, label: str) -> str:
    lines = difflib.unified_diff(
        expected.splitlines(keepends=True),
        actual.splitlines(keepends=True),
        fromfile=f"expected {label}",
        tofile=f"actual {label}",
        lineterm="",
    )
    return redact_text("".join(lines), limit=DIFF_PREVIEW_LIMIT)


def _compare_stream(
    path: Path,
    actual: str,
    update: bool,
    label: str,
    case: CaseConfig,
) -> tuple[bool, bool, str, str]:
    normalized_actual = normalize_text(actual, case.normalize)
    exists, expected, read_error = _read_golden(path)
    if not exists:
        if not update:
            return False, False, read_error, ""
        write_error = _write_golden(path, normalized_actual)
        if write_error:
            return False, False, write_error, ""
        return True, True, f"Created {label} golden file.", ""

    normalized_expected = normalize_text(expected, case.normalize)
    if normalized_expected == normalized_actual:
        return True, False, "", ""

    if update:
        write_error = _write_golden(path, normalized_actual)
        if write_error:
            return False, False, write_error, ""
        return True, True, f"Updated {label} golden file.", ""

    return False, False, f"{label} differed.", _diff_preview(normalized_expected, normalized_actual, label)


def compare_case(case: CaseConfig, run_result: CommandRunResult, update: bool = False) -> CaseResult:
    """Compare one command result with configured exit code and golden files."""

    normalized_stdout = normalize_text(run_result.stdout, case.normalize)
    normalized_stderr = normalize_text(run_result.stderr, case.normalize)
    stdout_preview = redact_text(normalized_stdout)
    stderr_preview = redact_text(normalized_stderr)
    normalization_applied = describe_normalization(case.normalize)

    if run_result.timed_out:
        return CaseResult(
            name=case.name,
            passed=False,
            exit_code_expected=case.expected_exit_code,
            exit_code_actual=run_result.exit_code,
            stdout_matched=False,
            stderr_matched=False,
            updated=False,
            duration_ms=run_result.duration_ms,
            message=run_result.error or "Command timed out.",
            stdout_preview_redacted=stdout_preview,
            stderr_preview_redacted=stderr_preview,
            status=ResultStatus.FAILED,
            normalization_applied=normalization_applied,
        )

    stdout_matched, stdout_updated, stdout_message, stdout_diff = _compare_stream(
        case.stdout_path, run_result.stdout, update, "stdout", case
    )
    stderr_matched, stderr_updated, stderr_message, stderr_diff = _compare_stream(
        case.stderr_path, run_result.stderr, update, "stderr", case
    )
    exit_code_matched = run_result.exit_code == case.expected_exit_code
    updated = stdout_updated or stderr_updated
    passed = exit_code_matched and stdout_matched and stderr_matched and run_result.error is None

    messages: list[str] = []
    if run_result.error:
        messages.append(run_result.error)
    if not exit_code_matched:
        messages.append(f"Exit code differed: expected {case.expected_exit_code}, got {run_result.exit_code}.")
    for message in (stdout_message, stderr_message):
        if message:
            messages.append(message)
    if not messages:
        messages.append("Passed." if passed else "Failed.")

    status = ResultStatus.PASSED if passed else ResultStatus.FAILED
    if passed and updated:
        status = ResultStatus.UPDATED

    return CaseResult(
        name=case.name,
        passed=passed,
        exit_code_expected=case.expected_exit_code,
        exit_code_actual=run_result.exit_code,
        stdout_matched=stdout_matched,
        stderr_matched=stderr_matched,
        updated=updated,
        duration_ms=run_result.duration_ms,
        message=" ".join(messages),
        stdout_preview_redacted=stdout_preview,
        stderr_preview_redacted=stderr_preview,
        status=status,
        stdout_diff_preview_redacted=stdout_diff,
        stderr_diff_preview_redacted=stderr_diff,
        normalization_applied=normalization_applied,
    )
