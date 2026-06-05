"""Load and validate golden TOML configuration."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Any

from .models import CaseConfig, NormalizationConfig, SuiteConfig
from .paths import PathSafetyError, resolve_cwd_path, resolve_golden_path


class ConfigError(ValueError):
    """Raised when a golden.toml file is invalid."""


SENSITIVE_ENV_TERMS = (
    "token",
    "password",
    "secret",
    "cookie",
    "key",
    "authorization",
    "credential",
)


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


def _bool(value: Any, field_name: str) -> bool:
    if not isinstance(value, bool):
        raise ConfigError(f"{field_name} must be a boolean.")
    return value


def _string_list(value: Any, field_name: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list):
        raise ConfigError(f"{field_name} must be a list of strings.")
    if not all(isinstance(item, str) and item for item in value):
        raise ConfigError(f"{field_name} must contain only non-empty strings.")
    return tuple(value)


def _env_allowlist(value: Any, field_name: str) -> tuple[str, ...]:
    names = _string_list(value, field_name)
    for name in names:
        if not name.replace("_", "").isalnum() or name[0].isdigit():
            raise ConfigError(f"{field_name} contains an invalid environment variable name: {name!r}.")
        lowered = name.lower()
        if any(term in lowered for term in SENSITIVE_ENV_TERMS):
            raise ConfigError(f"{field_name} must not include sensitive-looking environment variable names.")
    return names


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


def _normalization(value: Any, field_name: str, base: NormalizationConfig | None = None) -> NormalizationConfig:
    if value is None:
        return base or NormalizationConfig()
    data = _as_mapping(value, field_name)
    allowed = {"crlf", "trailing_whitespace", "ansi", "timestamps", "temp_paths", "random_ids", "patterns"}
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise ConfigError(f"{field_name} has unsupported keys: {', '.join(unknown)}.")
    previous = base or NormalizationConfig()
    patterns = _string_list(data.get("patterns", list(previous.patterns)), f"{field_name}.patterns")
    for pattern in patterns:
        try:
            re.compile(pattern)
        except re.error as exc:
            raise ConfigError(f"{field_name}.patterns contains invalid regex: {exc}") from exc
    return NormalizationConfig(
        crlf=_bool(data.get("crlf", previous.crlf), f"{field_name}.crlf"),
        trailing_whitespace=_bool(
            data.get("trailing_whitespace", previous.trailing_whitespace),
            f"{field_name}.trailing_whitespace",
        ),
        ansi=_bool(data.get("ansi", previous.ansi), f"{field_name}.ansi"),
        timestamps=_bool(data.get("timestamps", previous.timestamps), f"{field_name}.timestamps"),
        temp_paths=_bool(data.get("temp_paths", previous.temp_paths), f"{field_name}.temp_paths"),
        random_ids=_bool(data.get("random_ids", previous.random_ids), f"{field_name}.random_ids"),
        patterns=patterns,
    )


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
    default_normalize = _normalization(defaults.get("normalize"), "defaults.normalize")
    default_env_allowlist = _env_allowlist(defaults.get("env", defaults.get("env_allowlist")), "defaults.env")
    try:
        default_cwd = resolve_cwd_path(resolved_path.parent, defaults.get("cwd", "."))
    except PathSafetyError as exc:
        raise ConfigError(str(exc)) from exc

    raw_cases = data.get("cases")
    if not isinstance(raw_cases, list) or not raw_cases:
        raise ConfigError("cases must be a non-empty list.")

    cases: list[CaseConfig] = []
    case_names: set[str] = set()
    golden_paths: dict[Path, str] = {}
    for index, raw_case in enumerate(raw_cases, start=1):
        case = _as_mapping(raw_case, f"cases[{index}]")
        name = _string(case.get("name"), f"cases[{index}].name")
        if name in case_names:
            raise ConfigError(f"case name must be unique: {name!r}.")
        case_names.add(name)
        command = _command(case.get("command"), name)
        expected_exit_code = _expected_exit_code(case.get("expected_exit_code", 0), name)
        timeout = _positive_number(case.get("timeout", default_timeout), f"case {name!r} timeout")
        normalize = _normalization(case.get("normalize"), f"case {name!r} normalize", default_normalize)
        env_allowlist = (
            _env_allowlist(case.get("env", case.get("env_allowlist")), f"case {name!r} env")
            if ("env" in case or "env_allowlist" in case)
            else default_env_allowlist
        )
        raw_cwd = case.get("cwd")
        try:
            cwd = resolve_cwd_path(resolved_path.parent, raw_cwd) if raw_cwd is not None else default_cwd
            stdout = _string(case.get("stdout"), f"case {name!r} stdout")
            stderr = _string(case.get("stderr"), f"case {name!r} stderr")
            stdout_path = resolve_golden_path(resolved_path.parent, stdout, f"case {name!r} stdout")
            stderr_path = resolve_golden_path(resolved_path.parent, stderr, f"case {name!r} stderr")
        except PathSafetyError as exc:
            raise ConfigError(str(exc)) from exc
        if stdout_path == stderr_path:
            raise ConfigError(f"case {name!r} stdout and stderr must use different golden files.")
        for stream_name, golden_path in (("stdout", stdout_path), ("stderr", stderr_path)):
            previous = golden_paths.get(golden_path)
            if previous:
                raise ConfigError(
                    f"golden file path {golden_path} is used by both {previous} and case {name!r} {stream_name}."
                )
            golden_paths[golden_path] = f"case {name!r} {stream_name}"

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
                normalize=normalize,
                env_allowlist=env_allowlist,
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
        default_normalize=default_normalize,
        default_env_allowlist=default_env_allowlist,
    )
