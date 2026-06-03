# Report Format

cli-golden-harness supports `text`, `markdown`, and `json` reports.

## text

Text reports are meant for terminal reading. They show:

- Summary counts.
- Case name.
- Exit code expected and actual values.
- stdout match state.
- stderr match state.
- Short failure previews when `--no-values` is not set.

## markdown

Markdown reports include:

- Title.
- Summary.
- Case results.
- Failures.
- Updated golden files.
- Safety notes.

Markdown reports do not show full stdout/stderr by default.

## json

JSON reports are intended for automation and can be parsed with `json.loads`.

Top-level fields:

- `tool`
- `version`
- `config_path`
- `generated_at`
- `summary`
- `cases`

`summary` fields:

- `total`
- `passed`
- `failed`
- `updated`
- `skipped`

Case fields:

- `name`
- `passed`
- `exit_code_expected`
- `exit_code_actual`
- `stdout_matched`
- `stderr_matched`
- `updated`
- `duration_ms`
- `message`
- `stdout_preview_redacted`
- `stderr_preview_redacted`

## Exit code

- `0`: all executed cases passed.
- `1`: any executed case failed.
- `2`: CLI argument or configuration error.

## stdout/stderr previews

Previews are bounded and redacted on a best-effort basis. Use `--no-values` to hide stdout/stderr previews in text and Markdown reports.

