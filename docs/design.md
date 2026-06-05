# Design

cli-golden-harness is intentionally small and split by responsibility.

## Module structure

- `config.py` reads and validates `golden.toml`.
- `paths.py` resolves relative paths and prevents golden file path escape.
- `runner.py` executes one local argv command with `shell=False`.
- `normalize.py` applies explicit output normalization before comparison.
- `compare.py` compares captured output with golden files and handles explicit updates.
- `report.py` renders text, Markdown, and JSON reports.
- `redaction.py` creates bounded, best-effort redacted previews.
- `cli.py` parses arguments and maps outcomes to exit codes.
- `models.py` contains dataclasses shared across modules.

## Data flow

1. The CLI loads a TOML config.
2. Config validation resolves safe paths relative to the config file directory.
3. Each selected case is run as an argv list.
4. stdout, stderr, exit code, duration, and timeout state are captured.
5. The compare layer applies explicit normalization and checks stdout, stderr, and exit code against expected values.
6. Reports are rendered without full stdout/stderr by default.
7. The CLI exits with `0`, `1`, or `2`.

`--list-cases` and `--dry-run` stop after config loading and case selection. They show what would run without executing commands.

When `--jobs` is greater than `1`, cases run concurrently with a thread pool. Each case keeps its own timeout and duration. Results are reported in config order.

`--update` is restricted to one job because it writes golden files. Config validation also rejects shared golden output paths so updates are predictable.

## Why no shell support in the first version

Shell execution changes the safety model. It introduces expansion, redirection, pipelines, command chaining, profile behavior, and platform-specific parsing. The first version uses argv lists only so the command boundary is clear.

## Why no remote URL support

The tool is meant to be local-first and repeatable. Remote URLs add networking, availability, trust, and data exposure questions. The first version does not fetch remote configs, execute remote content, or upload reports.

## Why a minimal environment

Copying the full user environment may pass secrets or private tokens to child commands. The first version passes a small environment with `PATH` so commands can be found, while avoiding automatic propagation of unrelated user variables.

Explicit allowlists can copy selected non-sensitive variables such as `TZ`, `LANG`, `LC_ALL`, and `PYTHONHASHSEED`. Sensitive-looking names are rejected.

## Why normalization is explicit

Output normalization is useful for timestamps, temp paths, random IDs, ANSI color, line endings, and trailing whitespace. It can also hide real behavior changes if configured too broadly, so the first design keeps every rule opt-in and visible in config.
