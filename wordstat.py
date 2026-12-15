#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import sys


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    parser.add_subparsers(dest="command")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    print(f"{args.command}: not implemented yet", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
