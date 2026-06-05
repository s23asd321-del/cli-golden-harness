# cli-golden-harness

Local-first golden file regression testing for CLI output.

cli-golden-harness helps developers save expected command output as golden files, rerun those commands later, and compare `stdout`, `stderr`, and exit code changes. It is intentionally small, explicit, and conservative.

## Project positioning

This project is for local and CI-friendly CLI output regression tests. A suite file lists trusted local commands as argv arrays, and the tool compares their captured output against files stored beside the suite.

It is useful for:

- Regression tests for CLI tool projects.
- Open source projects that want stable command output checks.
- Teaching golden file testing with small examples.
- Local development checks before changing CLI behavior.
- CI jobs that run safe, explicit, repeatable command tests.
- Realistic checks for help text, error output, JSON output, and normalized volatile values.

It is not:

- A remote execution tool.
- A shell script execution platform.
- A CI platform replacement.
- A fuzzing tool.
- A security scanner, vulnerability scanner, or secret scanner.
- A task scheduler.

## Why golden file tests help CLI tools

CLI behavior is often a contract: help text, error text, JSON output, warnings, and exit codes matter to users and scripts. Golden file tests make those contracts visible. When output changes, reviewers can decide whether the change is intended and update the golden files explicitly.

## Safety boundary

cli-golden-harness runs local commands, so only run `golden.toml` files you trust. The first version keeps the execution model narrow:

- Commands must be argv lists, such as `["python", "-c", "print('hello')"]`.
- Shell strings are rejected.
- `shell=True` is not supported.
- Pipelines, redirection, wildcard expansion, and command concatenation are not implemented.
- Remote URLs are not supported.
- The tool does not make network requests.
- The tool uses a minimal environment by default and does not copy the full user environment.
- Environment variables must be explicitly allowlisted by name; sensitive-looking names are rejected.
- Every command has a timeout.
- Golden files can only be read or written under the config file directory.
- Golden files are updated only when `--update` is passed.
- No telemetry is collected and no files are uploaded.

This is not a sandbox and does not make an unsafe command safe.

## Installation

From a local checkout:

```bash
python -m pip install .
```

For development:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Quick start

Run the passing example:

```bash
python -m cli_golden_harness.cli run examples/basic/golden.toml
```

Or use the console entry point after installation:

```bash
cli-golden run examples/basic/golden.toml
```

Render JSON:

```bash
python -m cli_golden_harness.cli run examples/basic/golden.toml --format json
```

Render Markdown:

```bash
cli-golden run examples/basic/golden.toml --format markdown
```

## golden.toml example

```toml
version = 1
name = "basic cli golden tests"
description = "Demo golden test suite for a small CLI."

[defaults]
timeout = 5
cwd = "."
env = ["TZ", "LANG", "LC_ALL", "PYTHONHASHSEED"]

[defaults.normalize]
crlf = true

[[cases]]
name = "hello"
command = ["python", "-c", "print('hello')"]
expected_exit_code = 0
stdout = "golden/hello.stdout.txt"
stderr = "golden/hello.stderr.txt"
```

Rules:

- `version` must be `1`.
- `cases` must be non-empty.
- Case names must be unique.
- `command` must be a non-empty list of strings.
- `command` cannot be a string.
- `expected_exit_code` defaults to `0`.
- `stdout`, `stderr`, and `cwd` are relative to the config file directory.
- Each stdout/stderr golden file path must be unique within the suite.
- `env` is an optional list of environment variable names to copy from the current environment.
- `normalize` can ignore CRLF/LF differences, ANSI color, timestamps, temp paths, random IDs, trailing whitespace, and custom regex patterns.
- Golden paths must stay inside the config file directory and cannot be absolute.
- `stdin`, `shell`, and custom environment variable values are not supported in the first version.

## CLI usage

```bash
cli-golden run <config-path> [--format text|markdown|json|junit|sarif|github-annotations] [--output <file>] [--force] [--update] [--case <name>] [--timeout <seconds>] [--no-values] [--list-cases] [--dry-run] [--jobs <n>]
```

Options:

- `--format`: choose `text`, `markdown`, `json`, `junit`, `sarif`, or `github-annotations`.
- `--output`: write the report to a file instead of stdout. Existing files are not overwritten unless `--force` is passed.
- `--force`: allow `--output` to overwrite an existing file.
- `--update`: create or update stdout/stderr golden files.
- `--case`: run only one named case.
- `--timeout`: override configured timeouts.
- `--no-values`: hide stdout/stderr previews entirely.
- `--list-cases`: show selected cases without running commands.
- `--dry-run`: show the commands that would run without running them.
- `--jobs`: run cases concurrently while preserving report order. `--update` must run with one job.

## Report examples

Text:

```text
cli-golden-harness report
Summary: total=3 passed=3 failed=0 updated=0 skipped=0
Cases:
- hello: PASS
  exit code: expected=0 actual=0
  stdout: matched
  stderr: matched
```

Markdown:

```markdown
# cli-golden-harness Report

## Summary

| Total | Passed | Failed | Updated | Skipped |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 3 | 0 | 0 | 0 |
```

JSON:

```json
{
  "tool": "cli-golden-harness",
  "version": "0.1.0",
  "summary": {
    "total": 3,
    "passed": 3,
    "failed": 0,
    "updated": 0,
    "skipped": 0
  },
  "cases": []
}
```

JUnit, SARIF, and GitHub Actions annotations are also available for CI integration:

```bash
cli-golden run examples/basic/golden.toml --format junit --output report.xml
cli-golden run examples/failing/golden.toml --format github-annotations --no-values
```

## Updating golden files

Use `--update` only when you have reviewed the command and expect the output to change:

```bash
cli-golden run examples/basic/golden.toml --update
```

`--update` can create or replace configured stdout/stderr golden files. It does not update `expected_exit_code`, delete files, move files, or auto-fix code.

If normalization is configured, `--update` writes the normalized output to the golden file. Review the diff before committing updated golden files.

## Output normalization

Some CLI output contains harmless volatility: timestamps, temporary paths, random IDs, ANSI color, platform line endings, or trailing whitespace. A suite or case can enable normalization before comparison:

```toml
[defaults.normalize]
crlf = true
ansi = true
timestamps = true
temp_paths = true
random_ids = true
trailing_whitespace = true
patterns = ["request_id=[A-Za-z0-9_-]+"]
```

Normalization is intentionally explicit. It can hide real behavior changes if used too broadly, so keep rules narrow and review `--update` diffs.

## Environment allowlist

The runner uses a minimal environment by default. To make tests more reproducible, copy only explicit non-sensitive variables:

```toml
[defaults]
env = ["TZ", "LANG", "LC_ALL", "PYTHONHASHSEED"]
```

Sensitive-looking names such as tokens, passwords, cookies, API keys, and credentials are rejected.

## Timeout behavior

Each case uses its configured timeout, or the `--timeout` override. A timeout marks that case as failed, captures any available partial output, and makes the suite exit with code `1`.

## Preview and redaction

Reports do not show full stdout/stderr by default. Failure previews and diff previews are limited to short snippets. The preview redactor looks for words such as `token`, `password`, `secret`, `cookie`, `api_key`, and `authorization`, plus obvious Bearer token shapes.

Redaction is best-effort only. It is not a secret scanner and can miss sensitive values. Review reports before sharing them.

## Exit codes

- `0`: every executed case passed.
- `1`: at least one case failed, including timeout failures.
- `2`: CLI arguments or configuration are invalid.

## Examples

- `examples/basic/` is expected to pass.
- `examples/failing/` is expected to fail and demonstrates changed output.
- `examples/realistic/` is expected to pass and demonstrates help text, stderr errors, JSON output, env allowlists, and normalization.

The examples use Python one-liners, do not access the network, and do not contain real secrets.

## Running tests

```bash
python -m pytest
```

## GitHub Actions / CI

The included workflow tests Python 3.11 and 3.12, installs the package with development dependencies, runs pytest, runs the passing example in text and JSON formats, and verifies that the failing example exits with code `1`.

Reports are not uploaded by the workflow.

## Roadmap

See [ROADMAP.md](ROADMAP.md). The first version focuses on TOML config, argv execution, stdout/stderr/exit code comparison, explicit updates, reports, tests, and docs.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New behavior should include tests, and CLI behavior changes should update the README or docs.

## Contributors

- s23asd321-del: project owner and maintainer
- OpenAI Codex: AI-assisted development support.

## Security

See [SECURITY.md](SECURITY.md). Do not paste real secrets, private command output, or full private logs into public issues.

## Privacy

See [PRIVACY.md](PRIVACY.md). By default, the tool does not network, upload files, or collect telemetry.

## Disclaimer

See [DISCLAIMER.md](DISCLAIMER.md). This tool provides CLI output regression testing assistance only.

## License

MIT. See [LICENSE](LICENSE).
