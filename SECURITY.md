# Security Policy

## Reporting a security issue

If the repository has private security advisories enabled, report security issues there. If not, contact the maintainers through a private channel before opening public details.

Do not include real secrets, tokens, full private logs, private command output, or sensitive configuration in a public issue.

## Security model

cli-golden-harness is not a sandbox and is not a security boundary. It runs local commands from a trusted config file and compares their output with local golden files.

Only run configurations and commands you trust. This tool does not guarantee that a command is safe.

The first version does not support `shell=True`, shell command strings, pipelines, redirection, wildcard expansion, or remote URL execution.

Preview redaction is best-effort only. It can miss sensitive values and can also redact harmless values.

