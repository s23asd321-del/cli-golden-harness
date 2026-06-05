# Examples

This directory contains small local-only examples for cli-golden-harness.

- `basic/` is expected to pass. It runs Python one-liners that print fixed output or exit with a fixed code.
- `failing/` is expected to fail. It demonstrates how changed CLI output appears in reports.
- `realistic/` is expected to pass. It demonstrates help text, stderr errors, JSON output, explicit env allowlists, and output normalization for volatile values.

The examples do not access the network, read user files, write user files outside their own golden files, or include real secrets.
