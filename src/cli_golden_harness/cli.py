"""Command line interface for cli-golden-harness."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .compare import compare_case
from .config import ConfigError, load_config
from .report import make_suite_result, render_report
from .runner import run_case


def _positive_timeout(value: str) -> float:
    try:
        timeout = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("timeout must be a positive number") from exc
    if timeout <= 0:
        raise argparse.ArgumentTypeError("timeout must be a positive number")
    return timeout


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cli-golden",
        description="Local-first CLI output regression testing with golden files.",
    )
    subparsers = parser.add_subparsers(dest="command_name")
    run = subparsers.add_parser("run", help="Run a golden TOML suite.")
    run.add_argument("config_path", help="Path to golden.toml.")
    run.add_argument("--format", choices=("text", "markdown", "json"), default="text", help="Report format.")
    run.add_argument("--output", help="Write the report to a file instead of stdout.")
    run.add_argument("--update", action="store_true", help="Create or update stdout/stderr golden files.")
    run.add_argument("--case", dest="case_name", help="Run only one named case.")
    run.add_argument("--timeout", type=_positive_timeout, help="Override per-case timeout in seconds.")
    run.add_argument("--no-values", action="store_true", help="Do not show stdout/stderr preview values.")
    return parser


def _write_output(output_path: str, content: str) -> None:
    Path(output_path).write_text(content, encoding="utf-8")


def run_command(args: argparse.Namespace) -> int:
    try:
        suite = load_config(args.config_path)
    except ConfigError as exc:
        print(f"Config error: {exc}", file=sys.stderr)
        return 2

    cases = suite.cases
    skipped = 0
    if args.case_name:
        selected = [case for case in cases if case.name == args.case_name]
        if not selected:
            print(f"Config error: case not found: {args.case_name}", file=sys.stderr)
            return 2
        skipped = len(cases) - len(selected)
        cases = selected

    results = []
    for case in cases:
        run_result = run_case(case, timeout_override=args.timeout)
        results.append(compare_case(case, run_result, update=args.update))

    suite_result = make_suite_result(suite.config_path, results, skipped=skipped)
    try:
        rendered = render_report(suite_result, args.format, no_values=args.no_values)
    except ValueError as exc:
        print(f"Report error: {exc}", file=sys.stderr)
        return 2

    if args.output:
        try:
            _write_output(args.output, rendered)
        except OSError as exc:
            print(f"Output error: {exc}", file=sys.stderr)
            return 2
    else:
        print(rendered, end="")

    return 0 if suite_result.passed else 1


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command_name == "run":
        return run_command(args)
    parser.print_help(sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

