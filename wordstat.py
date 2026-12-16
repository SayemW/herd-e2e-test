#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys


def read_text(path):
    """Read a file as UTF-8, keeping line endings as they are."""
    with open(path, encoding="utf-8", errors="strict", newline="") as handle:
        return handle.read()


def count(text):
    """Return (lines, words, characters), counted the way `wc -lwm` does."""
    return text.count("\n"), len(text.split()), len(text)


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    commands = parser.add_subparsers(dest="command")
    count_parser = commands.add_parser("count", help="print lines, words and characters, like wc")
    count_parser.add_argument("file", metavar="FILE", help="text file to read")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    try:
        text = read_text(args.file)
    except (OSError, UnicodeDecodeError) as error:
        parser.error(f"{args.file}: {error}")
    lines, words, chars = count(text)
    print(f"{lines} {words} {chars} {args.file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
