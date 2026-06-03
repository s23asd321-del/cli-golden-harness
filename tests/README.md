# Tests

The pytest suite covers configuration validation, path safety, local command execution, golden file comparison, reports, redaction, and CLI exit codes.

Tests that exercise `--update` use temporary directories so the committed example golden files are not changed.

