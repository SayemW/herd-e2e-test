#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys
from collections import Counter
from heapq import nsmallest


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    commands = parser.add_subparsers(dest="command")
    count = commands.add_parser("count", help="count lines, words and characters")
    count.add_argument("file", metavar="FILE")
    top = commands.add_parser("top", help="show the most common words")
    top.add_argument("n", type=int, metavar="N")
    top.add_argument("file", metavar="FILE")
    return parser


def count_stats(stream):
    lines = words = characters = 0
    for line in stream:
        lines += line.count("\n")
        words += len(line.split())
        characters += len(line)
    return lines, words, characters


def top_words(stream, n):
    counts = Counter(word for line in stream for word in line.split())
    return nsmallest(n, counts.items(), key=lambda item: (-item[1], item[0]))


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "top" and args.n < 0:
        parser.error("N must be non-negative")
    if args.command in ("count", "top"):
        try:
            with open(args.file, encoding="utf-8", newline="") as stream:
                if args.command == "count":
                    print(*count_stats(stream))
                else:
                    for word, count in top_words(stream, args.n):
                        print(count, word)
        except (OSError, UnicodeError) as error:
            parser.error(str(error))
        return 0
    print(f"{args.command}: not implemented yet", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
