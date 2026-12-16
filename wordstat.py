#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys
from collections import Counter


def read_text(path):
    """Read a file as UTF-8, keeping line endings as they are."""
    with open(path, encoding="utf-8", errors="strict", newline="") as handle:
        return handle.read()


def count(text):
    """Return (lines, words, characters), counted the way `wc -lwm` does."""
    return text.count("\n"), len(text.split()), len(text)


def top(text, n):
    """Return the n most common words as (word, count), ties in alphabetical order."""
    counts = Counter(text.split())
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:n]


def non_negative(value):
    number = int(value)
    if number < 0:
        raise ValueError(value)
    return number


non_negative.__name__ = "non-negative integer"


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    commands = parser.add_subparsers(dest="command")
    count_parser = commands.add_parser("count", help="print lines, words and characters, like wc")
    count_parser.add_argument("file", metavar="FILE", help="text file to read")
    top_parser = commands.add_parser("top", help="print the N most common words with their counts")
    top_parser.add_argument("n", metavar="N", type=non_negative, help="how many words to print")
    top_parser.add_argument("file", metavar="FILE", help="text file to read")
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
    if args.command == "count":
        lines, words, chars = count(text)
        print(f"{lines} {words} {chars} {args.file}")
    else:
        for word, number in top(text, args.n):
            print(f"{number} {word}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
