from __future__ import annotations

from cli_golden_harness.redaction import redact_text


def test_redaction_handles_sensitive_keywords():
    text = (
        "token=abc123456 password=hunter2 secret=sauce "
        "cookie=session123 api_key=key123 authorization=Bearer abcdefghijklmnop"
    )

    redacted = redact_text(text)

    assert "abc123456" not in redacted
    assert "hunter2" not in redacted
    assert "sauce" not in redacted
    assert "session123" not in redacted
    assert "key123" not in redacted
    assert "abcdefghijklmnop" not in redacted
    assert "[REDACTED]" in redacted

