#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    commands = parser.add_subparsers(dest="command")
    count = commands.add_parser("count", help="Count lines, words and characters")
    count.add_argument("file", metavar="FILE")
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
    if args.command == "count":
        try:
            with open(args.file, encoding="utf-8", newline="") as stream:
                stats = count_stats(stream)
        except (OSError, UnicodeError) as error:
            parser.error(str(error))
        print(*stats, args.file)
        return 0
    print(f"{args.command}: not implemented yet", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
