"""Command-line interface for Kenyan Languages Toolkit."""

from __future__ import annotations

import argparse
import json
from typing import Iterable, Optional, Sequence, Tuple

from klt.config import get_config
from klt.core.registry import list_languages, process_text


def _split_language_and_text(values: Sequence[str]) -> Tuple[Optional[str], str]:
    if not values:
        raise ValueError("text is required")
    if len(values) == 1:
        return None, values[0]
    return values[0], " ".join(values[1:])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="klt")
    parser.add_argument(
        "--list-languages", action="store_true", help="List supported languages."
    )
    parser.add_argument("--json", action="store_true", help="Output JSON.")

    subparsers = parser.add_subparsers(dest="command")

    for command in ("tokenize", "clean"):
        subparser = subparsers.add_parser(command)
        subparser.add_argument(
            "values",
            nargs="+",
            help="LANG TEXT, or TEXT with configured default language.",
        )
        subparser.add_argument("--json", action="store_true", help="Output JSON.")

    return parser


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    output_json = bool(getattr(args, "json", False))

    if args.list_languages:
        languages = list_languages()
        if output_json:
            print(json.dumps({"languages": languages}, ensure_ascii=False))
        else:
            for language in languages:
                print(language)
        return 0

    if args.command is None:
        parser.print_help()
        return 0

    try:
        language, text = _split_language_and_text(args.values)
        if language is None:
            language = get_config().default_language
        result = process_text(language, text, args.command)
    except ValueError as exc:
        parser.error(str(exc))

    if output_json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(" ".join(result["tokens"]))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
