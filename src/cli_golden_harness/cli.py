"""Command line interface for cli-golden-harness."""

from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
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


def _positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("value must be a positive integer") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("value must be a positive integer")
    return number


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cli-golden",
        description="Local-first CLI output regression testing with golden files.",
    )
    subparsers = parser.add_subparsers(dest="command_name")
    run = subparsers.add_parser("run", help="Run a golden TOML suite.")
    run.add_argument("config_path", help="Path to golden.toml.")
    run.add_argument(
        "--format",
        choices=("text", "markdown", "json", "junit", "sarif", "github-annotations"),
        default="text",
        help="Report format.",
    )
    run.add_argument("--output", help="Write the report to a file instead of stdout.")
    run.add_argument("--force", action="store_true", help="Allow --output to overwrite an existing file.")
    run.add_argument("--update", action="store_true", help="Create or update stdout/stderr golden files.")
    run.add_argument("--case", dest="case_name", help="Run only one named case.")
    run.add_argument("--timeout", type=_positive_timeout, help="Override per-case timeout in seconds.")
    run.add_argument("--no-values", action="store_true", help="Do not show stdout/stderr preview values.")
    run.add_argument("--list-cases", action="store_true", help="List selected cases without running commands.")
    run.add_argument("--dry-run", action="store_true", help="Show selected commands without running them.")
    run.add_argument("--jobs", type=_positive_int, default=1, help="Number of cases to run concurrently.")
    return parser


def _write_output(output_path: str, content: str, force: bool = False) -> None:
    path = Path(output_path)
    if path.exists() and not force:
        raise FileExistsError(f"Output file already exists: {path}. Use --force to overwrite it.")
    path.write_text(content, encoding="utf-8")


def _emit_output(content: str, output_path: str | None, force: bool) -> int:
    if output_path:
        try:
            _write_output(output_path, content, force=force)
        except OSError as exc:
            print(f"Output error: {exc}", file=sys.stderr)
            return 2
    else:
        print(content, end="")
    return 0


def _format_command(command: list[str]) -> str:
    return "[" + ", ".join(repr(part) for part in command) + "]"


def _render_case_listing(cases, skipped: int, dry_run: bool) -> str:
    title = "cli-golden-harness dry run" if dry_run else "cli-golden-harness cases"
    lines = [title, f"selected={len(cases)} skipped={skipped}", ""]
    for case in cases:
        lines.append(f"- {case.name}")
        lines.append(f"  command: {_format_command(case.command)}")
        lines.append(f"  cwd: {case.cwd}")
        lines.append(f"  timeout: {case.timeout:g}s")
        lines.append(f"  expected_exit_code: {case.expected_exit_code}")
        if case.env_allowlist:
            lines.append(f"  env: {', '.join(case.env_allowlist)}")
        if case.normalize.patterns or any(
            (
                case.normalize.crlf,
                case.normalize.trailing_whitespace,
                case.normalize.ansi,
                case.normalize.timestamps,
                case.normalize.temp_paths,
                case.normalize.random_ids,
            )
        ):
            enabled = []
            for name in ("crlf", "trailing_whitespace", "ansi", "timestamps", "temp_paths", "random_ids"):
                if getattr(case.normalize, name):
                    enabled.append(name)
            if case.normalize.patterns:
                enabled.append("patterns")
            lines.append(f"  normalize: {', '.join(enabled)}")
    return "\n".join(lines) + "\n"


def _run_and_compare(case, timeout_override: float | None, update: bool):
    run_result = run_case(case, timeout_override=timeout_override)
    return compare_case(case, run_result, update=update)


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

    if args.list_cases or args.dry_run:
        listing = _render_case_listing(cases, skipped=skipped, dry_run=args.dry_run)
        return _emit_output(listing, args.output, args.force)

    if args.update and args.jobs > 1:
        print("Argument error: --update cannot be combined with --jobs greater than 1.", file=sys.stderr)
        return 2

    if args.jobs == 1 or len(cases) <= 1:
        results = [_run_and_compare(case, args.timeout, args.update) for case in cases]
    else:
        with ThreadPoolExecutor(max_workers=args.jobs) as executor:
            futures = [executor.submit(_run_and_compare, case, args.timeout, args.update) for case in cases]
            results = [future.result() for future in futures]

    suite_result = make_suite_result(suite.config_path, results, skipped=skipped)
    try:
        rendered = render_report(suite_result, args.format, no_values=args.no_values)
    except ValueError as exc:
        print(f"Report error: {exc}", file=sys.stderr)
        return 2

    output_status = _emit_output(rendered, args.output, args.force)
    if output_status != 0:
        return output_status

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
