"""Data models for cli-golden-harness."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class ResultStatus(str, Enum):
    """High-level result status for a case."""

    PASSED = "passed"
    FAILED = "failed"
    UPDATED = "updated"
    SKIPPED = "skipped"


class Severity(str, Enum):
    """Simple severity values for user-facing messages."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass(frozen=True)
class NormalizationConfig:
    """Output normalization options applied before comparing golden files."""

    crlf: bool = False
    trailing_whitespace: bool = False
    ansi: bool = False
    timestamps: bool = False
    temp_paths: bool = False
    random_ids: bool = False
    patterns: tuple[str, ...] = ()


@dataclass(frozen=True)
class CaseConfig:
    """Validated configuration for one golden test case."""

    name: str
    command: list[str]
    expected_exit_code: int
    stdout_path: Path
    stderr_path: Path
    cwd: Path
    timeout: float
    stdout: str
    stderr: str
    normalize: NormalizationConfig = field(default_factory=NormalizationConfig)
    env_allowlist: tuple[str, ...] = ()


@dataclass(frozen=True)
class SuiteConfig:
    """Validated configuration for a golden test suite."""

    version: int
    name: str
    description: str
    config_path: Path
    config_dir: Path
    cases: list[CaseConfig]
    default_timeout: float
    default_cwd: Path
    default_normalize: NormalizationConfig = field(default_factory=NormalizationConfig)
    default_env_allowlist: tuple[str, ...] = ()


@dataclass(frozen=True)
class CommandRunResult:
    """Captured output from a local command execution."""

    exit_code: int | None
    stdout: str
    stderr: str
    duration_ms: int
    timed_out: bool = False
    error: str | None = None


@dataclass
class CaseResult:
    """Result for one executed case."""

    name: str
    passed: bool
    exit_code_expected: int
    exit_code_actual: int | None
    stdout_matched: bool
    stderr_matched: bool
    updated: bool
    duration_ms: int
    message: str
    stdout_preview_redacted: str
    stderr_preview_redacted: str
    status: ResultStatus = ResultStatus.FAILED
    stdout_diff_preview_redacted: str = ""
    stderr_diff_preview_redacted: str = ""
    normalization_applied: list[str] = field(default_factory=list)

    def to_json_dict(self) -> dict[str, Any]:
        """Return the stable JSON shape promised by the first CLI version."""

        return {
            "name": self.name,
            "passed": self.passed,
            "exit_code_expected": self.exit_code_expected,
            "exit_code_actual": self.exit_code_actual,
            "stdout_matched": self.stdout_matched,
            "stderr_matched": self.stderr_matched,
            "updated": self.updated,
            "duration_ms": self.duration_ms,
            "message": self.message,
            "stdout_preview_redacted": self.stdout_preview_redacted,
            "stderr_preview_redacted": self.stderr_preview_redacted,
            "normalization_applied": self.normalization_applied,
        }


@dataclass
class SuiteResult:
    """Result for a suite run."""

    tool: str
    version: str
    config_path: Path
    generated_at: str
    cases: list[CaseResult]
    skipped: int = 0
    summary: dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.summary:
            return
        passed = sum(1 for case in self.cases if case.passed)
        failed = sum(1 for case in self.cases if not case.passed)
        updated = sum(1 for case in self.cases if case.updated)
        self.summary = {
            "total": len(self.cases) + self.skipped,
            "passed": passed,
            "failed": failed,
            "updated": updated,
            "skipped": self.skipped,
        }

    @property
    def passed(self) -> bool:
        """Whether every executed case passed."""

        return self.summary.get("failed", 0) == 0
