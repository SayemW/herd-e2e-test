#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import json
import os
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
    top.add_argument("--ignore-case", action="store_true", help="fold case before counting")
    top.add_argument("--stopwords", metavar="PATH", help="skip the words listed in PATH, one per line")
    for command in (parser, count, top):
        command.add_argument("--json", action="store_true", default=argparse.SUPPRESS,
                             help="print results as JSON")
    parser.set_defaults(json=False)
    return parser


def count_text(text):
    """Return (lines, words, characters) of text, like `wc`."""
    return text.count("\n"), len(text.split()), len(text)


def top_words(text, n, ignore_case=False, stopwords=()):
    if ignore_case:
        text = text.casefold()
        stopwords = {word.casefold() for word in stopwords}
    counts = Counter(word for word in text.split() if word not in stopwords)
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:n]


def read_file(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def read_stopwords(path):
    return set(read_file(path).split())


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
        stopwords = read_stopwords(args.stopwords) if args.command == "top" and args.stopwords else set()
    except OSError as err:
        print(f"wordstat: {err}", file=sys.stderr)
        return 1

    if args.command == "count":
        lines, words, chars = count_text(text)
        if args.json:
            print(json.dumps({"lines": lines, "words": words, "chars": chars}))
        else:
            print(f"{lines} {words} {chars}")
    else:
        ranked = top_words(text, args.n, args.ignore_case, stopwords)
        if args.json:
            print(json.dumps([{"word": word, "count": count} for word, count in ranked]))
        else:
            for word, count in ranked:
                print(f"{word} {count}")
    return 0


if __name__ == "__main__":
    try:
        try:
            code = main()
        finally:
            sys.stdout.flush()  # --help leaves main() by raising SystemExit
    except BrokenPipeError:
        # The reader went away (`| head`). Keep the exit-time flush quiet too.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        code = 1
    sys.exit(code)
