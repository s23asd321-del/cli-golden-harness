# Report Format

cli-golden-harness supports `text`, `markdown`, `json`, `junit`, `sarif`, and `github-annotations` reports.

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
- `normalization_applied`

## junit

JUnit output is a minimal XML `testsuite` with one `testcase` per executed case. Failed cases include a `failure` element with the case message and bounded diff preview.

When `--case` skips other configured cases, JUnit reports only executed cases. Use JSON or text reports when you need the suite-level skipped count.

## sarif

SARIF output uses version `2.1.0` and emits one result per failed case with rule id `cli-golden-case-failed`. It is meant for CI surfaces that can ingest SARIF-style results.

## github-annotations

GitHub annotations output emits workflow command lines such as `::error ...` for failed cases. It is useful in GitHub Actions logs. It does not print full stdout/stderr values.

## Exit code

- `0`: all executed cases passed.
- `1`: any executed case failed.
- `2`: CLI argument or configuration error.

## stdout/stderr previews

Previews are bounded and redacted on a best-effort basis. Use `--no-values` to hide stdout/stderr previews in text and Markdown reports.

## Output files

`--output` refuses to overwrite an existing file unless `--force` is passed.
