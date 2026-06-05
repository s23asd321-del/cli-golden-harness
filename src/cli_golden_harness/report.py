"""Render text, Markdown, and JSON reports."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree as ET

from . import __version__
from .models import CaseResult, SuiteResult

TOOL_NAME = "cli-golden-harness"


def make_suite_result(config_path: Path, cases: list[CaseResult], skipped: int = 0) -> SuiteResult:
    """Create a suite result with a stable timestamp."""

    return SuiteResult(
        tool=TOOL_NAME,
        version=__version__,
        config_path=config_path,
        generated_at=datetime.now(UTC).isoformat(timespec="seconds"),
        cases=cases,
        skipped=skipped,
    )


def _status_word(case: CaseResult) -> str:
    if case.passed and case.updated:
        return "UPDATED"
    if case.passed:
        return "PASS"
    return "FAIL"


def _match_word(value: bool) -> str:
    return "matched" if value else "changed"


def render_text(result: SuiteResult, no_values: bool = False) -> str:
    """Render a terminal-friendly text report."""

    summary = result.summary
    lines = [
        "cli-golden-harness report",
        f"Config: {result.config_path}",
        (
            "Summary: "
            f"total={summary['total']} passed={summary['passed']} failed={summary['failed']} "
            f"updated={summary['updated']} skipped={summary['skipped']}"
        ),
        "",
        "Cases:",
    ]
    for case in result.cases:
        lines.append(f"- {case.name}: {_status_word(case)}")
        lines.append(f"  exit code: expected={case.exit_code_expected} actual={case.exit_code_actual}")
        lines.append(f"  stdout: {_match_word(case.stdout_matched)}")
        lines.append(f"  stderr: {_match_word(case.stderr_matched)}")
        if case.message:
            lines.append(f"  message: {case.message}")
        if case.normalization_applied:
            lines.append(f"  normalization: {', '.join(case.normalization_applied)}")
        if not case.passed and not no_values:
            if case.stdout_diff_preview_redacted:
                lines.append("  stdout diff preview:")
                lines.append(_indent(case.stdout_diff_preview_redacted, "    "))
            elif case.stdout_preview_redacted:
                lines.append(f"  stdout preview: {case.stdout_preview_redacted}")
            if case.stderr_diff_preview_redacted:
                lines.append("  stderr diff preview:")
                lines.append(_indent(case.stderr_diff_preview_redacted, "    "))
            elif case.stderr_preview_redacted:
                lines.append(f"  stderr preview: {case.stderr_preview_redacted}")
    if result.skipped:
        lines.append("")
        lines.append(f"Skipped cases: {result.skipped}")
    return "\n".join(lines) + "\n"


def _indent(value: str, prefix: str) -> str:
    return "\n".join(prefix + line for line in value.splitlines())


def render_markdown(result: SuiteResult, no_values: bool = False) -> str:
    """Render a Markdown report."""

    summary = result.summary
    lines = [
        "# cli-golden-harness Report",
        "",
        "## Summary",
        "",
        "| Total | Passed | Failed | Updated | Skipped |",
        "| ---: | ---: | ---: | ---: | ---: |",
        (
            f"| {summary['total']} | {summary['passed']} | {summary['failed']} | "
            f"{summary['updated']} | {summary['skipped']} |"
        ),
        "",
        "## Case results",
        "",
        "| Case | Status | Exit code | Stdout | Stderr | Duration |",
        "| --- | --- | --- | --- | --- | ---: |",
    ]
    for case in result.cases:
        lines.append(
            f"| `{case.name}` | {_status_word(case)} | "
            f"{case.exit_code_expected} / {case.exit_code_actual} | "
            f"{_match_word(case.stdout_matched)} | {_match_word(case.stderr_matched)} | "
            f"{case.duration_ms} ms |"
        )

    lines.extend(["", "## Failures", ""])
    failures = [case for case in result.cases if not case.passed]
    if not failures:
        lines.append("None.")
    for case in failures:
        lines.append(f"### {case.name}")
        lines.append("")
        lines.append(case.message)
        if not no_values:
            if case.stdout_diff_preview_redacted:
                lines.append("")
                lines.append("```diff")
                lines.append(case.stdout_diff_preview_redacted)
                lines.append("```")
            elif case.stdout_preview_redacted:
                lines.append("")
                lines.append("```text")
                lines.append(case.stdout_preview_redacted)
                lines.append("```")
            if case.stderr_diff_preview_redacted:
                lines.append("")
                lines.append("```diff")
                lines.append(case.stderr_diff_preview_redacted)
                lines.append("```")
            elif case.stderr_preview_redacted:
                lines.append("")
                lines.append("```text")
                lines.append(case.stderr_preview_redacted)
                lines.append("```")

    lines.extend(["", "## Updated golden files", ""])
    updated = [case.name for case in result.cases if case.updated]
    if updated:
        lines.extend(f"- `{name}`" for name in updated)
    else:
        lines.append("None.")

    lines.extend(
        [
            "",
            "## Safety notes",
            "",
            "- This report was generated from local commands listed as argv arrays in the config.",
            "- The first version does not support `shell=True` or shell command strings.",
            "- Stdout/stderr previews are short and redacted on a best-effort basis only.",
        ]
    )
    return "\n".join(lines) + "\n"


def render_json(result: SuiteResult, no_values: bool = False) -> str:
    """Render a machine-readable JSON report."""

    cases = []
    for case in result.cases:
        payload = case.to_json_dict()
        if no_values:
            payload["stdout_preview_redacted"] = ""
            payload["stderr_preview_redacted"] = ""
        cases.append(payload)

    payload = {
        "tool": result.tool,
        "version": result.version,
        "config_path": str(result.config_path),
        "generated_at": result.generated_at,
        "summary": result.summary,
        "cases": cases,
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def render_junit(result: SuiteResult) -> str:
    """Render a minimal JUnit XML report."""

    summary = result.summary
    suite = ET.Element(
        "testsuite",
        {
            "name": "cli-golden-harness",
            "tests": str(len(result.cases)),
            "failures": str(summary["failed"]),
            "skipped": "0",
        },
    )
    for case in result.cases:
        testcase = ET.SubElement(
            suite,
            "testcase",
            {
                "classname": "cli-golden-harness",
                "name": case.name,
                "time": f"{case.duration_ms / 1000:.3f}",
            },
        )
        if not case.passed:
            failure = ET.SubElement(testcase, "failure", {"message": case.message or "Case failed."})
            details = [case.message]
            if case.stdout_diff_preview_redacted:
                details.append(case.stdout_diff_preview_redacted)
            if case.stderr_diff_preview_redacted:
                details.append(case.stderr_diff_preview_redacted)
            failure.text = "\n".join(part for part in details if part)
    return ET.tostring(suite, encoding="unicode") + "\n"


def render_sarif(result: SuiteResult) -> str:
    """Render a SARIF report with one result per failed case."""

    payload = {
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": result.tool,
                        "version": result.version,
                        "rules": [
                            {
                                "id": "cli-golden-case-failed",
                                "name": "CLI golden case failed",
                                "shortDescription": {"text": "A CLI golden case did not match expected output."},
                            }
                        ],
                    }
                },
                "results": [
                    {
                        "ruleId": "cli-golden-case-failed",
                        "level": "error",
                        "message": {"text": f"{case.name}: {case.message}"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": str(result.config_path)},
                                }
                            }
                        ],
                    }
                    for case in result.cases
                    if not case.passed
                ],
            }
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def _escape_annotation(value: str) -> str:
    return value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A").replace(":", "%3A")


def render_github_annotations(result: SuiteResult) -> str:
    """Render GitHub Actions workflow command annotations."""

    lines: list[str] = []
    for case in result.cases:
        if case.passed:
            continue
        title = _escape_annotation(f"cli-golden failed: {case.name}")
        message = _escape_annotation(case.message or "Case failed.")
        lines.append(f"::error title={title}::{message}")
    if not lines:
        lines.append("cli-golden-harness: all cases passed")
    return "\n".join(lines) + "\n"


def render_report(result: SuiteResult, report_format: str, no_values: bool = False) -> str:
    """Render a report in one of the supported output formats."""

    if report_format == "text":
        return render_text(result, no_values=no_values)
    if report_format == "markdown":
        return render_markdown(result, no_values=no_values)
    if report_format == "json":
        return render_json(result, no_values=no_values)
    if report_format == "junit":
        return render_junit(result)
    if report_format == "sarif":
        return render_sarif(result)
    if report_format == "github-annotations":
        return render_github_annotations(result)
    raise ValueError(f"Unsupported report format: {report_format}")
