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
    top.add_argument("file", metavar="FILE", nargs="?", help="read stdin if omitted or -")
    for command in (count, top):
        command.add_argument("--json", action="store_true", default=argparse.SUPPRESS,
                             help="print JSON")
    for target in (parser, count, top):
        target.add_argument("--ignore-case", action="store_true",
                            default=False if target is parser else argparse.SUPPRESS,
                            help="fold case before comparing words")
        target.add_argument("--stopwords", metavar="PATH",
                            default=None if target is parser else argparse.SUPPRESS,
                            help="skip words listed one per line")
    return parser


def open_input(path):
    if path == "-":
        return nullcontext(sys.stdin)
    return open(path, encoding="utf-8", newline="")


def load_stopwords(path, ignore_case):
    if path is None:
        return set()
    with open(path, encoding="utf-8") as source:
        words = (line.strip() for line in source)
        return {word.casefold() if ignore_case else word for word in words if word}


def filtered_words(line, ignore_case, stopwords):
    for word in line.split():
        if ignore_case:
            word = word.casefold()
        if word not in stopwords:
            yield word


def count_stats(stream, ignore_case, stopwords):
    lines = words = characters = 0
    for line in stream:
        lines += line.count("\n")
        words += sum(1 for _ in filtered_words(line, ignore_case, stopwords))
        characters += len(line)
    return lines, words, characters


def top_words(stream, n, ignore_case, stopwords):
    counts = Counter(word for line in stream
                     for word in filtered_words(line, ignore_case, stopwords))
    return nsmallest(n, counts.items(), key=lambda item: (-item[1], item[0]))


def main(argv=None):
    parser = build_parser()
    args, extra = parser.parse_known_args(argv)
    # argparse leaves FILE unparsed when an option separates N and FILE.
    if args.command == "top" and args.file is None:
        if extra[:1] == ["--"] and len(extra) <= 2:
            args.file = extra[1] if len(extra) == 2 else "-"
            extra.clear()
        elif len(extra) == 1 and (extra[0] == "-" or not extra[0].startswith("-")):
            args.file = extra.pop()
        else:
            args.file = "-"
    if extra:
        parser.error("unrecognized arguments: " + " ".join(extra))
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "top" and args.n < 0:
        parser.error("N must be non-negative")
    if args.command in ("count", "top"):
        try:
            stopwords = load_stopwords(args.stopwords, args.ignore_case)
            with open_input(args.file) as stream:
                if args.command == "count":
                    stats = count_stats(stream, args.ignore_case, stopwords)
                    if args.json:
                        print(json.dumps(dict(zip(("lines", "words", "characters"), stats))))
                    else:
                        print(*stats)
                else:
                    rows = top_words(stream, args.n, args.ignore_case, stopwords)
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
