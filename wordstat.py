#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys
from collections import Counter
from contextlib import nullcontext


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    commands = parser.add_subparsers(dest="command")
    count = commands.add_parser("count", help="Count lines, words and characters")
    count.add_argument("file", nargs="?", default="-", help="Read stdin if omitted or -")
    top = commands.add_parser("top", help="List the N most frequent words")
    top.add_argument("n", type=int)
    top.add_argument("file", nargs="?", default="-", help="Read stdin if omitted or -")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "top" and args.n < 0:
        parser.error("N must be non-negative")
    try:
        stream = nullcontext(sys.stdin) if args.file == "-" else open(
            args.file, encoding="utf-8", newline=""
        )
        with stream as source:
            if args.command == "count":
                lines = words = characters = 0
                for line in source:
                    lines += line.count("\n")
                    words += len(line.split())
                    characters += len(line)
                print(lines, words, characters)
            else:
                frequencies = Counter(word for line in source for word in line.split())
                ranked = sorted(frequencies, key=lambda word: (-frequencies[word], word))
                for word in ranked[:args.n]:
                    print(word, frequencies[word])
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
