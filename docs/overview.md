# Overview

cli-golden-harness is a local-first CLI output regression testing tool.

It helps developers run trusted local commands, capture stdout, stderr, and exit code, then compare those values with committed golden files.

## Background

Command line tools often have output that users depend on. Help text, error text, warnings, structured output, and exit codes can become part of a project's public behavior. Golden file testing makes those expected values explicit.

## Target users

- CLI tool maintainers.
- Open source maintainers who want stable output checks.
- Teachers and students learning golden file testing.
- Developers checking local CLI changes before review.
- CI maintainers running small repeatable command checks.

## Non-target users

- Users who need remote command execution.
- Users who need a sandbox or security boundary.
- Users who need a CI platform.
- Users who need fuzzing, vulnerability scanning, or secret scanning.

## Typical scenarios

- Confirm a help command did not change unexpectedly.
- Confirm JSON output remains stable.
- Confirm warnings are still written to stderr.
- Confirm failure commands still return the expected exit code.
- Confirm `--help` output remains stable.
- Confirm JSON output remains stable for downstream scripts.
- Ignore explicitly configured volatile values such as timestamps, temp paths, and random IDs.
