"""Path helpers with strict golden-file write boundaries."""

from __future__ import annotations

from pathlib import Path


class PathSafetyError(ValueError):
    """Raised when a configured path violates the local safety model."""


def _resolved_inside(base_dir: Path, candidate: Path) -> bool:
    try:
        candidate.relative_to(base_dir)
    except ValueError:
        return False
    return True


def _require_relative(raw_path: str, field_name: str) -> Path:
    if not isinstance(raw_path, str) or not raw_path:
        raise PathSafetyError(f"{field_name} must be a non-empty relative path.")
    path = Path(raw_path)
    if path.is_absolute():
        raise PathSafetyError(f"{field_name} must be relative to the config file directory, not absolute.")
    return path


def resolve_cwd_path(config_dir: Path, raw_path: str) -> Path:
    """Resolve a cwd path relative to the config directory."""

    relative = _require_relative(raw_path, "cwd")
    base = config_dir.resolve()
    resolved = (base / relative).resolve()
    if not _resolved_inside(base, resolved):
        raise PathSafetyError("cwd must stay inside the config file directory.")
    return resolved


def resolve_golden_path(config_dir: Path, raw_path: str, field_name: str) -> Path:
    """Resolve a golden output path and prevent writes outside the suite directory."""

    relative = _require_relative(raw_path, field_name)
    if ".." in relative.parts:
        raise PathSafetyError(f"{field_name} must not contain '..' path segments.")
    base = config_dir.resolve()
    resolved = (base / relative).resolve()
    if not _resolved_inside(base, resolved):
        raise PathSafetyError(f"{field_name} must stay inside the config file directory.")
    return resolved

