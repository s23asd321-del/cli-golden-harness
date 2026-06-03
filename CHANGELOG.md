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

### Changed

- Nothing yet.

### Fixed

- Nothing yet.

### Security

- Initial safety model documents local command execution risk and rejects shell strings.

