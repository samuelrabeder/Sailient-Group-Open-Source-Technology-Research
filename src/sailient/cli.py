"""Command-line entry point for the Sailient toolkit."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from typing import NoReturn

from . import __version__
from .config import validate_config
from .core import SailientError, ValidationResult
from .data import validate_data
from .policy import validate_policy
from .sanitize import sanitize_file


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # argparse's default diagnostic can echo arbitrary input arguments.
        raise SailientError(
            "invalid-usage", "Invalid arguments. Run sailient --help for usage.", exit_code=2
        )


def _json_flag(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--json", action="store_true", help="Write machine-readable JSON.")


def _build_parser() -> argparse.ArgumentParser:
    parser = _Parser(prog="sailient", description="Local validation and log sanitization.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    data = commands.add_parser("validate", help="Validate a JSON or CSV data file.")
    data.add_argument("file", help="Local JSON or CSV file.")
    data.add_argument("--schema", help="Local Draft 2020-12 JSON Schema.")
    _json_flag(data)

    sanitize = commands.add_parser("sanitize", help="Redact configured patterns in a local log.")
    sanitize.add_argument("file", help="Local UTF-8 log file.")
    sanitize.add_argument("--config", help="Local sanitizer config (JSON or YAML).")
    sanitize.add_argument(
        "--format",
        choices=("auto", "text", "json", "jsonl"),
        default="auto",
        help="Input format (defaults to extension-based selection).",
    )
    _json_flag(sanitize)

    for name in ("policy", "config"):
        group = commands.add_parser(name, help=f"Work with {name} documents.")
        nested = group.add_subparsers(dest=f"{name}_command", required=True)
        validate = nested.add_parser("validate", help=f"Validate a JSON or YAML {name} file.")
        validate.add_argument("file", help=f"Local {name} file.")
        _json_flag(validate)

    return parser


def _write_result(result: ValidationResult, *, as_json: bool) -> int:
    if as_json:
        print(json.dumps(result.as_dict(), ensure_ascii=False, separators=(",", ":")))
    elif result.valid:
        print("Valid.")
    else:
        for issue in result.issues:
            print(f"{issue.code}: {issue.message}", file=sys.stderr)
    return 0 if result.valid else 1


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI. Exit codes: 0 success, 1 invalid input, 2 I/O or usage."""
    supplied = list(sys.argv[1:] if argv is None else argv)
    # This also makes failed argument parsing machine-readable when requested.
    as_json = "--json" in supplied
    try:
        args = _build_parser().parse_args(supplied)
        as_json = args.json
        if args.command == "sanitize":
            output = sanitize_file(args.file, config=args.config, format=args.format)
            if as_json:
                print(json.dumps({"content": output}, ensure_ascii=False, separators=(",", ":")))
            else:
                sys.stdout.write(output)
            return 0

        result: ValidationResult
        if args.command == "validate":
            result = validate_data(args.file, schema=args.schema)
        elif args.command == "policy":
            result = validate_policy(args.file)
        else:
            result = validate_config(args.file)
        return _write_result(result, as_json=as_json)
    except SailientError as error:
        if as_json:
            print(json.dumps({"error": error.issue.as_dict()}, ensure_ascii=False))
        else:
            print(f"{error.issue.code}: {error.issue.message}", file=sys.stderr)
        return error.exit_code
    except (OSError, UnicodeError):
        return 2
