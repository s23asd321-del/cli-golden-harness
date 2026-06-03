"""Load and validate golden TOML configuration."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from .models import CaseConfig, SuiteConfig
from .paths import PathSafetyError, resolve_cwd_path, resolve_golden_path


class ConfigError(ValueError):
    """Raised when a golden.toml file is invalid."""


def _as_mapping(value: Any, field_name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ConfigError(f"{field_name} must be a table.")
    return value


def _positive_number(value: Any, field_name: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ConfigError(f"{field_name} must be a positive number.")
    number = float(value)
    if number <= 0:
        raise ConfigError(f"{field_name} must be a positive number.")
    return number


def _string(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value:
        raise ConfigError(f"{field_name} must be a non-empty string.")
    return value


def _command(value: Any, case_name: str) -> list[str]:
    if isinstance(value, str):
        raise ConfigError(f"case {case_name!r} command must be a list of strings, not a shell string.")
    if not isinstance(value, list) or not value:
        raise ConfigError(f"case {case_name!r} command must be a non-empty list of strings.")
    if not all(isinstance(item, str) and item for item in value):
        raise ConfigError(f"case {case_name!r} command must contain only non-empty strings.")
    return list(value)


def _expected_exit_code(value: Any, case_name: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ConfigError(f"case {case_name!r} expected_exit_code must be an integer.")
    return value


def load_config(config_path: str | Path) -> SuiteConfig:
    """Read and validate a golden.toml suite."""

    path = Path(config_path).expanduser()
    try:
        resolved_path = path.resolve(strict=True)
    except FileNotFoundError as exc:
        raise ConfigError(f"Config file does not exist: {path}") from exc

    try:
        with resolved_path.open("rb") as handle:
            data = tomllib.load(handle)
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"Invalid TOML in {resolved_path}: {exc}") from exc
    except OSError as exc:
        raise ConfigError(f"Could not read config file {resolved_path}: {exc}") from exc

    if data.get("version") != 1:
        raise ConfigError("version must be 1.")

    defaults = _as_mapping(data.get("defaults", {}), "defaults")
    default_timeout = _positive_number(defaults.get("timeout", 5), "defaults.timeout")
    try:
        default_cwd = resolve_cwd_path(resolved_path.parent, defaults.get("cwd", "."))
    except PathSafetyError as exc:
        raise ConfigError(str(exc)) from exc

    raw_cases = data.get("cases")
    if not isinstance(raw_cases, list) or not raw_cases:
        raise ConfigError("cases must be a non-empty list.")

    cases: list[CaseConfig] = []
    for index, raw_case in enumerate(raw_cases, start=1):
        case = _as_mapping(raw_case, f"cases[{index}]")
        name = _string(case.get("name"), f"cases[{index}].name")
        command = _command(case.get("command"), name)
        expected_exit_code = _expected_exit_code(case.get("expected_exit_code", 0), name)
        timeout = _positive_number(case.get("timeout", default_timeout), f"case {name!r} timeout")
        raw_cwd = case.get("cwd")
        try:
            cwd = resolve_cwd_path(resolved_path.parent, raw_cwd) if raw_cwd is not None else default_cwd
            stdout = _string(case.get("stdout"), f"case {name!r} stdout")
            stderr = _string(case.get("stderr"), f"case {name!r} stderr")
            stdout_path = resolve_golden_path(resolved_path.parent, stdout, f"case {name!r} stdout")
            stderr_path = resolve_golden_path(resolved_path.parent, stderr, f"case {name!r} stderr")
        except PathSafetyError as exc:
            raise ConfigError(str(exc)) from exc

        cases.append(
            CaseConfig(
                name=name,
                command=command,
                expected_exit_code=expected_exit_code,
                stdout_path=stdout_path,
                stderr_path=stderr_path,
                cwd=cwd,
                timeout=timeout,
                stdout=stdout,
                stderr=stderr,
            )
        )

    return SuiteConfig(
        version=1,
        name=str(data.get("name", "")),
        description=str(data.get("description", "")),
        config_path=resolved_path,
        config_dir=resolved_path.parent,
        cases=cases,
        default_timeout=default_timeout,
        default_cwd=default_cwd,
    )

