#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    subparsers = parser.add_subparsers(dest="command")
    count_parser = subparsers.add_parser("count", help="count lines, words, and characters")
    count_parser.add_argument("file", metavar="FILE")
    return parser


def count_text(text):
    return text.count("\n"), len(text.split()), len(text)


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    try:
        with open(args.file, encoding="utf-8", newline="") as source:
            lines, words, characters = count_text(source.read())
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    print(lines, words, characters)
    return 0


if __name__ == "__main__":
    sys.exit(main())
