#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import json
import sys
from collections import Counter
from contextlib import nullcontext
from heapq import nsmallest


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    parser.add_argument("--json", action="store_true", help="print JSON")
    commands = parser.add_subparsers(dest="command")
    count = commands.add_parser("count", help="count lines, words and characters")
    count.add_argument("file", metavar="FILE", nargs="?", default="-", help="read stdin if omitted or -")
    top = commands.add_parser("top", help="show the most common words")
    top.add_argument("n", type=int, metavar="N")
    top.add_argument("file", metavar="FILE", nargs="?", default="-", help="read stdin if omitted or -")
    for command in (count, top):
        command.add_argument("--json", action="store_true", default=argparse.SUPPRESS,
                             help="print JSON")
    return parser


def open_input(path):
    if path == "-":
        return nullcontext(sys.stdin)
    return open(path, encoding="utf-8", newline="")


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
            with open_input(args.file) as stream:
                if args.command == "count":
                    stats = count_stats(stream)
                    if args.json:
                        print(json.dumps(dict(zip(("lines", "words", "characters"), stats))))
                    else:
                        print(*stats)
                else:
                    rows = top_words(stream, args.n)
                    if args.json:
                        print(json.dumps([{"word": w, "count": c} for w, c in rows]))
                    else:
                        for word, count in rows:
                            print(count, word)
        except (OSError, UnicodeError) as error:
            parser.error(str(error))
        return 0
    print(f"{args.command}: not implemented yet", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
