#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys
from collections import Counter


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    commands = parser.add_subparsers(dest="command")
    top = commands.add_parser("top", help="show the most common words")
    top.add_argument("n", type=int, metavar="N")
    top.add_argument("file", metavar="FILE")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "top":
        if args.n < 0:
            parser.error("N must be nonnegative")
        try:
            with open(args.file, encoding="utf-8") as source:
                counts = Counter(word for line in source for word in line.split())
        except (OSError, UnicodeError) as error:
            parser.error(str(error))
        ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        for word, count in ranked[:args.n]:
            print(word, count)
        return 0
    print(f"{args.command}: not implemented yet", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
