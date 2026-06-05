# Security and Privacy

cli-golden-harness is local-first.

## Local processing

The tool reads a local TOML config, runs local commands, reads local golden files, and optionally writes local reports or golden files.

## No network by default

The first version does not make network requests, fetch remote configs, or upload reports.

## No telemetry

The tool does not collect telemetry.

## Local command risk

Running local commands is inherently risky. Only run configs and commands you trust. The tool is not a sandbox and does not guarantee that configured commands are safe.

## No shell support

The first version does not support `shell=True`, shell command strings, pipelines, redirection, wildcard expansion, or command concatenation.

## Environment allowlists

The runner does not copy the full user environment. Configs may allowlist selected non-sensitive variable names, such as `TZ` or `LANG`, to improve reproducibility. Sensitive-looking names are rejected.

## Normalization caution

Normalization can reduce noisy failures, but it can also hide meaningful output changes if rules are broad. Keep patterns narrow and review updated golden files before sharing or committing them.

`--update` runs with a single job only. Shared golden output paths are rejected by config validation so explicit updates remain easier to review.

## Redaction is not secret scanning

Preview redaction is a small auxiliary protection. It looks for common sensitive keywords and obvious Bearer token shapes, but it can miss secrets and can redact harmless output. Review golden files and reports before sharing.

## Not a security audit

cli-golden-harness does not replace a security audit, privacy review, compliance review, vulnerability scanner, or secret scanner.
