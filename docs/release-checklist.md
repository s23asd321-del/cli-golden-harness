# Release Checklist

Before releasing:

- `python -m pytest` passes.
- `python -m cli_golden_harness.cli run examples/basic/golden.toml` passes.
- `examples/failing/golden.toml` fails with exit code `1` as expected.
- `examples/realistic/golden.toml` passes.
- README is updated.
- CHANGELOG is updated.
- Examples contain no real sensitive information.
- Docs avoid overpromising safety, security, or privacy.
- GitHub Actions passes.
- The release does not include `.venv`, `__pycache__`, `.pytest_cache`, `dist`, `build`, or `*.egg-info`.
- Consider enabling GitHub Dependabot, secret scanning, push protection, and code scanning if the repository or account supports them.
