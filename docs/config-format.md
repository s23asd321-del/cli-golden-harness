# Config Format

Configuration files are TOML and use `version = 1`.

```toml
version = 1
name = "basic cli golden tests"
description = "Demo golden test suite for a small CLI."

[defaults]
timeout = 5
cwd = "."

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

## defaults

- `timeout`: positive number of seconds. Defaults to `5`.
- `cwd`: relative working directory. Defaults to `"."`.

`cwd` is resolved relative to the config file directory and must stay inside that directory.

## cases

- `name`: required non-empty string.
- `command`: required non-empty list of strings.
- `expected_exit_code`: optional integer, defaults to `0`.
- `stdout`: required relative path to expected stdout.
- `stderr`: required relative path to expected stderr.
- `timeout`: optional positive per-case override.
- `cwd`: optional per-case relative working directory.

## Restrictions

- `command` cannot be a string.
- `shell=True` is not supported.
- stdin is not supported.
- Custom environment variables are not supported in the first version.
- stdout/stderr golden paths cannot be absolute.
- stdout/stderr golden paths cannot use `..`.
- stdout/stderr golden paths must stay inside the config file directory.

## Safety notes

Only run configs you trust. This tool runs local commands and is not a sandbox.

