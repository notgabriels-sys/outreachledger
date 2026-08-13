from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .build import BuildError, build_packet
from .check import check_document


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    arguments = parser.parse_args(argv)

    if arguments.command == "check":
        report = check_document(arguments.source)
        if arguments.json:
            print(json.dumps(report.as_dict(), ensure_ascii=False, sort_keys=True))
        elif report.ok:
            document = report.document
            assert document is not None
            print(
                f"OK: declared outreach packet for {document.profile.name!s} "
                f"contains {len(document.targets)} internally consistent target(s)."
            )
            print(f"Status: {report.public_status}.")
        else:
            for error in report.errors:
                print(f"ERROR: {error}")
        return 0 if report.ok else 1

    if arguments.command == "build":
        try:
            result = build_packet(arguments.source, arguments.output)
        except BuildError as error:
            print(f"ERROR: {error}")
            return 1
        print(f"Built Outreachledger packet: {result.output_dir}")
        print(f"Status: {check_document(arguments.source).public_status}.")
        return 0

    parser.error(f"unsupported command: {arguments.command}")
    return 2


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="outreachledger",
        description="Validate a declared outreach plan and build an offline review packet.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser("check", help="validate a local TOML document")
    check_parser.add_argument("source", type=Path, help="path to an outreach TOML file")
    check_parser.add_argument("--json", action="store_true", help="print a machine-readable report")

    build_parser = subparsers.add_parser("build", help="build a new offline review packet")
    build_parser.add_argument("source", type=Path, help="path to an outreach TOML file")
    build_parser.add_argument("--output", required=True, type=Path, help="new output directory")
    return parser


if __name__ == "__main__":
    raise SystemExit(main())
