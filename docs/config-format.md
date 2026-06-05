# Config Format

Configuration files are TOML and use `version = 1`.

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

## Top-level fields

- `version`: required, must be `1`.
- `name`: optional display name.
- `description`: optional description.
- `defaults`: optional table.
- `cases`: required non-empty list of case tables.

Case names must be unique. Golden stdout/stderr paths must be unique across the suite, and one case cannot use the same file for both stdout and stderr.

## defaults

- `timeout`: positive number of seconds. Defaults to `5`.
- `cwd`: relative working directory. Defaults to `"."`.
- `env`: optional list of environment variable names to copy from the current environment.
- `normalize`: optional table of output normalization rules.

`cwd` is resolved relative to the config file directory and must stay inside that directory.

`env` is an allowlist, not a place to define values. Sensitive-looking names such as `TOKEN`, `PASSWORD`, `SECRET`, `COOKIE`, `API_KEY`, `AUTHORIZATION`, and `CREDENTIAL` are rejected.

## cases

- `name`: required non-empty string.
- `command`: required non-empty list of strings.
- `expected_exit_code`: optional integer, defaults to `0`.
- `stdout`: required relative path to expected stdout.
- `stderr`: required relative path to expected stderr.
- `timeout`: optional positive per-case override.
- `cwd`: optional per-case relative working directory.
- `env`: optional per-case environment allowlist that replaces the default list.
- `normalize`: optional per-case normalization table layered over defaults.

## normalize

Normalization is applied before comparison and before writing golden files with `--update`.

Supported fields:

- `crlf`: convert CRLF and CR line endings to LF.
- `trailing_whitespace`: strip trailing whitespace on each line.
- `ansi`: remove ANSI escape sequences.
- `timestamps`: replace common date/time strings with placeholders.
- `temp_paths`: replace common temporary paths with `[TEMP_PATH]`.
- `random_ids`: replace UUIDs and long hex IDs with `[RANDOM_ID]`.
- `patterns`: list of regular expressions to replace with `[IGNORED]`.

Example:

```toml
[[cases]]
name = "volatile-output"
command = ["python", "-c", "print('started 2026-06-06T12:34:56Z')"]
stdout = "golden/volatile-output.stdout.txt"
stderr = "golden/volatile-output.stderr.txt"
normalize = { timestamps = true }
```

## Restrictions

- Case names must be unique.
- Golden stdout/stderr paths must not be shared between cases.
- `command` cannot be a string.
- `shell=True` is not supported.
- stdin is not supported.
- Custom environment variable values are not supported in the first version.
- stdout/stderr golden paths cannot be absolute.
- stdout/stderr golden paths cannot use `..`.
- stdout/stderr golden paths must stay inside the config file directory.

## Safety notes

Only run configs you trust. This tool runs local commands and is not a sandbox.
