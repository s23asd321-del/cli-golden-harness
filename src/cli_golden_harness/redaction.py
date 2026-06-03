"""Best-effort redaction for short stdout/stderr previews."""

from __future__ import annotations

import re

DEFAULT_PREVIEW_LIMIT = 300

SENSITIVE_KEYWORDS = (
    "token",
    "password",
    "secret",
    "cookie",
    "api_key",
    "apikey",
    "authorization",
)

_BEARER_RE = re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{8,}", re.IGNORECASE)
_KEY_VALUE_RE = re.compile(
    r"\b(token|password|secret|cookie|api_key|apikey|authorization)\b"
    r"(\s*[:=]\s*)"
    r"([\"']?)[^\s\"';,]+",
    re.IGNORECASE,
)


def redact_text(text: str, limit: int = DEFAULT_PREVIEW_LIMIT) -> str:
    """Return a bounded, best-effort redacted preview."""

    if text is None:
        return ""
    redacted = _BEARER_RE.sub("Bearer [REDACTED]", str(text))
    redacted = _KEY_VALUE_RE.sub(lambda match: f"{match.group(1)}{match.group(2)}[REDACTED]", redacted)
    if len(redacted) <= limit:
        return redacted
    return redacted[:limit] + "... [truncated]"


def contains_sensitive_keyword(text: str) -> bool:
    """Return whether text includes a keyword that should make previews cautious."""

    lowered = text.lower()
    return any(keyword in lowered for keyword in SENSITIVE_KEYWORDS)

