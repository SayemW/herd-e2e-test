#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys
from collections import Counter


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    commands = parser.add_subparsers(dest="command")
    count = commands.add_parser("count", help="Count lines, words and characters")
    count.add_argument("file", metavar="FILE")
    top = commands.add_parser("top", help="Show the most common words")
    top.add_argument("n", metavar="N", type=int)
    top.add_argument("file", metavar="FILE")
    return parser


def count_stats(stream):
    lines = words = characters = 0
    for line in stream:
        lines += line.count("\n")
        words += len(line.split())
        characters += len(line)
    return lines, words, characters


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "top" and args.n < 0:
        parser.error("N must be non-negative")
    try:
        with open(args.file, encoding="utf-8", newline="") as stream:
            if args.command == "count":
                print(*count_stats(stream), args.file)
            elif args.command == "top":
                counts = Counter(word for line in stream for word in line.split())
                for word in sorted(counts, key=lambda w: (-counts[w], w))[:args.n]:
                    print(word, counts[word])
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
