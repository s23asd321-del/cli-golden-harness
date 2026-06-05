"""Output normalization helpers for stable golden comparisons."""

from __future__ import annotations

import re

from .models import NormalizationConfig

ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
ISO_TIMESTAMP_RE = re.compile(
    r"\b\d{4}-\d{2}-\d{2}"
    r"(?:[ T]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)?\b"
)
TIME_ONLY_RE = re.compile(r"\b\d{2}:\d{2}:\d{2}(?:\.\d+)?\b")
TEMP_PATH_RE = re.compile(
    r"(?:(?:/private)?/var/folders/[^\s:;\"']+|/tmp/[^\s:;\"']+|/private/tmp/[^\s:;\"']+|"
    r"C:\\\\Users\\\\[^\\s:;\"']+\\\\AppData\\\\Local\\\\Temp\\\\[^\\s:;\"']+)"
)
UUID_RE = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}\b")
HEX_ID_RE = re.compile(r"\b(?:0x)?[0-9a-fA-F]{16,64}\b")


def describe_normalization(config: NormalizationConfig) -> list[str]:
    """Return human-readable labels for enabled normalization rules."""

    labels: list[str] = []
    if config.crlf:
        labels.append("crlf")
    if config.trailing_whitespace:
        labels.append("trailing_whitespace")
    if config.ansi:
        labels.append("ansi")
    if config.timestamps:
        labels.append("timestamps")
    if config.temp_paths:
        labels.append("temp_paths")
    if config.random_ids:
        labels.append("random_ids")
    if config.patterns:
        labels.append("patterns")
    return labels


def normalize_text(text: str, config: NormalizationConfig) -> str:
    """Normalize command output according to a validated config."""

    value = text
    if config.crlf:
        value = value.replace("\r\n", "\n").replace("\r", "\n")
    if config.ansi:
        value = ANSI_RE.sub("", value)
    if config.timestamps:
        value = ISO_TIMESTAMP_RE.sub("[TIMESTAMP]", value)
        value = TIME_ONLY_RE.sub("[TIME]", value)
    if config.temp_paths:
        value = TEMP_PATH_RE.sub("[TEMP_PATH]", value)
    if config.random_ids:
        value = UUID_RE.sub("[RANDOM_ID]", value)
        value = HEX_ID_RE.sub("[RANDOM_ID]", value)
    for pattern in config.patterns:
        value = re.sub(pattern, "[IGNORED]", value)
    if config.trailing_whitespace:
        value = "\n".join(line.rstrip() for line in value.split("\n"))
    return value

