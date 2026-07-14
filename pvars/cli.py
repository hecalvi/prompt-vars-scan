'''Command line entry point for pvars.'''
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .scanner import format_json, format_text, has_issues, scan_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='pvars',
        description='Report unused and undeclared prompt template variables.',
    )
    parser.add_argument('paths', nargs='+', type=Path, help='Markdown prompt files')
    parser.add_argument('--strict', action='store_true', help='exit 1 when findings exist')
    parser.add_argument('--json', action='store_true', help='print a JSON report')
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        results = scan_paths(args.paths)
    except OSError as exc:
        print(f'pvars: {exc}', file=sys.stderr)
        return 2
    if args.json:
        print(format_json(results))
    else:
        report = format_text(results)
        if report:
            print(report)
    if args.strict and has_issues(results):
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
