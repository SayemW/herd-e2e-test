#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys
from collections import Counter


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    sub = parser.add_subparsers(dest="command")
    count = sub.add_parser("count", help="print lines, words and characters")
    count.add_argument("file", metavar="FILE", nargs="?", default="-")
    top = sub.add_parser("top", help="print the N most common words and their counts")
    top.add_argument("n", metavar="N", type=int)
    top.add_argument("file", metavar="FILE", nargs="?", default="-")
    return parser


def count_text(text):
    """Return (lines, words, characters) of text, like `wc`."""
    return text.count("\n"), len(text.split()), len(text)


def top_words(text, n):
    counts = Counter(text.split())
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:n]


def read_file(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "top" and args.n < 0:
        parser.error("N must be non-negative")
    try:
        text = read_file(args.file)
    except OSError as err:
        print(f"wordstat: {err}", file=sys.stderr)
        return 1

    if args.command == "count":
        lines, words, chars = count_text(text)
        print(f"{lines} {words} {chars}")
    else:
        for word, count in top_words(text, args.n):
            print(f"{word} {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
