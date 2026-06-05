"""Run local argv commands with conservative defaults."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from .models import CaseConfig, CommandRunResult


def build_minimal_env(allowlist: tuple[str, ...] = ()) -> dict[str, str]:
    """Build a small environment that avoids copying user secrets by default."""

    interpreter_dir = str(Path(sys.executable).parent)
    inherited_path = os.environ.get("PATH", os.defpath)
    env: dict[str, str] = {"PATH": interpreter_dir + os.pathsep + inherited_path}
    for key in allowlist:
        value = os.environ.get(key)
        if value is not None:
            env[key] = value
    if os.name == "nt":
        for key in ("SYSTEMROOT", "SystemRoot", "COMSPEC", "PATHEXT"):
            value = os.environ.get(key)
            if value:
                env[key] = value
    return env


def _normalize_stream(value: str | bytes | None) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def run_case(case: CaseConfig, timeout_override: float | None = None) -> CommandRunResult:
    """Execute one configured case without shell expansion."""

    timeout = timeout_override if timeout_override is not None else case.timeout
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            case.command,
            cwd=str(case.cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
            env=build_minimal_env(case.env_allowlist),
            stdin=subprocess.DEVNULL,
        )
        duration_ms = int((time.perf_counter() - started) * 1000)
        return CommandRunResult(
            exit_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            duration_ms=duration_ms,
        )
    except subprocess.TimeoutExpired as exc:
        duration_ms = int((time.perf_counter() - started) * 1000)
        return CommandRunResult(
            exit_code=None,
            stdout=_normalize_stream(exc.stdout),
            stderr=_normalize_stream(exc.stderr),
            duration_ms=duration_ms,
            timed_out=True,
            error=f"Timed out after {timeout} seconds.",
        )
    except FileNotFoundError as exc:
        duration_ms = int((time.perf_counter() - started) * 1000)
        return CommandRunResult(
            exit_code=None,
            stdout="",
            stderr=str(exc),
            duration_ms=duration_ms,
            error=f"Command not found: {case.command[0]}",
        )
    except OSError as exc:
        duration_ms = int((time.perf_counter() - started) * 1000)
        return CommandRunResult(
            exit_code=None,
            stdout="",
            stderr=str(exc),
            duration_ms=duration_ms,
            error=f"Command failed to start: {exc}",
        )
