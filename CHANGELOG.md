# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by Keep a Changelog.

## Unreleased

### Added

- Initial local-first CLI golden file harness.
- TOML suite config using Python standard library `tomllib`.
- Safe argv command execution with `shell=False`.
- stdout, stderr, and exit code comparison.
- Explicit golden file update mode with `--update`.
- Text, Markdown, and JSON reports.
- Bounded, best-effort stdout/stderr preview redaction.
- Examples, tests, documentation, and GitHub templates.
- Realistic examples for help text, stderr errors, JSON output, and normalized volatile output.
- Explicit output normalization for CRLF, ANSI color, timestamps, temporary paths, random IDs, trailing whitespace, and regex patterns.
- Explicit environment variable allowlists for selected non-sensitive variables.
- `--list-cases`, `--dry-run`, `--jobs`, `--force`, JUnit, SARIF, and GitHub Actions annotation reports.

### Changed

- `--output` now refuses to overwrite existing files unless `--force` is passed.

### Fixed

- Nothing yet.

### Security

- Initial safety model documents local command execution risk and rejects shell strings.
