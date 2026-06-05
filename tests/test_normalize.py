from __future__ import annotations

from cli_golden_harness.models import NormalizationConfig
from cli_golden_harness.normalize import normalize_text


def test_normalize_handles_common_volatile_output():
    config = NormalizationConfig(
        crlf=True,
        trailing_whitespace=True,
        ansi=True,
        timestamps=True,
        temp_paths=True,
        random_ids=True,
        patterns=(r"request_id=[A-Za-z0-9_-]+",),
    )
    text = (
        "\x1b[31mstarted 2026-06-06T12:34:56Z\x1b[0m  \r\n"
        "path /private/tmp/demo/file.txt\r\n"
        "id 12345678-1234-4234-9234-123456789abc\r\n"
        "trace request_id=abc123\r\n"
    )

    assert normalize_text(text, config) == (
        "started [TIMESTAMP]\n"
        "path [TEMP_PATH]\n"
        "id [RANDOM_ID]\n"
        "trace [IGNORED]\n"
    )

