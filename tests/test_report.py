from __future__ import annotations

import json
from xml.etree import ElementTree as ET
from pathlib import Path

from cli_golden_harness.models import CaseResult
from cli_golden_harness.report import (
    make_suite_result,
    render_github_annotations,
    render_json,
    render_junit,
    render_markdown,
    render_sarif,
)


def make_result() -> CaseResult:
    return CaseResult(
        name="demo",
        passed=False,
        exit_code_expected=0,
        exit_code_actual=0,
        stdout_matched=False,
        stderr_matched=True,
        updated=False,
        duration_ms=5,
        message="stdout differed.",
        stdout_preview_redacted="token=[REDACTED]",
        stderr_preview_redacted="",
        stdout_diff_preview_redacted="-old\n+token=[REDACTED]",
    )


def test_markdown_report_does_not_output_full_sensitive_content():
    suite = make_suite_result(Path("golden.toml"), [make_result()])

    markdown = render_markdown(suite)

    assert "VERY_SECRET_VALUE" not in markdown
    assert "[REDACTED]" in markdown


def test_json_report_can_be_loaded():
    suite = make_suite_result(Path("golden.toml"), [make_result()])

    payload = json.loads(render_json(suite))

    assert payload["tool"] == "cli-golden-harness"
    assert payload["cases"][0]["name"] == "demo"


def test_json_no_values_hides_previews():
    suite = make_suite_result(Path("golden.toml"), [make_result()])

    payload = json.loads(render_json(suite, no_values=True))

    assert payload["cases"][0]["stdout_preview_redacted"] == ""
    assert payload["cases"][0]["stderr_preview_redacted"] == ""


def test_junit_report_can_be_parsed():
    suite = make_suite_result(Path("golden.toml"), [make_result()])

    root = ET.fromstring(render_junit(suite))

    assert root.tag == "testsuite"
    assert root.attrib["failures"] == "1"


def test_junit_counts_only_executed_cases():
    suite = make_suite_result(Path("golden.toml"), [make_result()], skipped=2)

    root = ET.fromstring(render_junit(suite))

    assert root.attrib["tests"] == "1"
    assert root.attrib["skipped"] == "0"


def test_sarif_report_can_be_loaded():
    suite = make_suite_result(Path("golden.toml"), [make_result()])

    payload = json.loads(render_sarif(suite))

    assert payload["version"] == "2.1.0"
    assert payload["runs"][0]["results"][0]["ruleId"] == "cli-golden-case-failed"


def test_github_annotations_report_outputs_error():
    suite = make_suite_result(Path("golden.toml"), [make_result()])

    annotations = render_github_annotations(suite)

    assert annotations.startswith("::error")
