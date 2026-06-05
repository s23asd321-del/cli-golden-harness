from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

from cli_golden_harness.models import CaseConfig
from cli_golden_harness.runner import build_minimal_env, run_case


def make_case(tmp_path: Path, command: list[str], timeout: float = 5) -> CaseConfig:
    return CaseConfig(
        name="demo",
        command=command,
        expected_exit_code=0,
        stdout_path=tmp_path / "out.txt",
        stderr_path=tmp_path / "err.txt",
        cwd=tmp_path,
        timeout=timeout,
        stdout="out.txt",
        stderr="err.txt",
    )


def test_runner_uses_shell_false(monkeypatch, tmp_path):
    captured = {}

    def fake_run(*args, **kwargs):
        captured.update(kwargs)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    run_case(make_case(tmp_path, [sys.executable, "-c", "print('ok')"]))

    assert captured["shell"] is False
    assert captured["capture_output"] is True
    assert captured["text"] is True


def test_runner_captures_stdout(tmp_path):
    result = run_case(make_case(tmp_path, [sys.executable, "-c", "print('hello')"]))

    assert result.stdout == "hello\n"


def test_runner_captures_stderr(tmp_path):
    result = run_case(make_case(tmp_path, [sys.executable, "-c", "import sys; print('warn', file=sys.stderr)"]))

    assert result.stderr == "warn\n"


def test_runner_captures_exit_code(tmp_path):
    result = run_case(make_case(tmp_path, [sys.executable, "-c", "import sys; sys.exit(7)"]))

    assert result.exit_code == 7


def test_timeout_produces_failed_result(tmp_path):
    result = run_case(make_case(tmp_path, [sys.executable, "-c", "import time; time.sleep(2)"], timeout=0.1))

    assert result.timed_out is True
    assert result.exit_code is None


def test_minimal_env_includes_explicit_allowlist(monkeypatch):
    monkeypatch.setenv("TZ", "UTC")
    monkeypatch.setenv("PASSWORD", "not-copied")

    env = build_minimal_env(("TZ",))

    assert env["TZ"] == "UTC"
    assert "PASSWORD" not in env
