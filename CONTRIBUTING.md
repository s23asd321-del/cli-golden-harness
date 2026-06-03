# Contributing

Thanks for considering a contribution.

Before opening a pull request:

- Run `python -m pytest`.
- Run `python -m cli_golden_harness.cli run examples/basic/golden.toml`.
- Verify `examples/failing/golden.toml` still exits with code `1`.
- Update README or docs for CLI behavior changes.
- Add or update tests for new behavior.
- Check that examples do not contain real secrets or private output.

Keep the first-version safety model intact: no shell strings, no `shell=True`, no networking, no telemetry, no upload behavior, and no unnecessary dependencies.

