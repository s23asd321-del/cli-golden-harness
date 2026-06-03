# AGENTS.md

This project is a local CLI golden file testing tool. It runs local commands, so every new feature must be designed cautiously.

Rules for automated contributors and maintainers:

- Default behavior must not access the network.
- Do not upload user files.
- Do not collect telemetry.
- Do not use `shell=True`.
- Do not execute shell command strings.
- Do not support remote URLs in the first version.
- Do not default to reading secrets from the user environment.
- Do not print complete sensitive stdout/stderr.
- Do not add real tokens, passwords, cookies, API keys, proxy subscription links, or private logs.
- Do not add illegal, abusive, attack, bypass, cracking, piracy, or misuse content.
- Add tests for new behavior.
- Update README or docs when CLI behavior changes.
- Keep security, privacy, and legal wording conservative.
- Avoid unnecessary dependencies.
- Do not implement networking, AI features, databases, Web UI, or a plugin system in the first version.

