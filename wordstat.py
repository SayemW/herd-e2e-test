#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import json
import os
import sys
from collections import Counter
from contextlib import nullcontext


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    commands = parser.add_subparsers(dest="command")
    count = commands.add_parser("count", help="Count lines, words and characters")
    top = commands.add_parser("top", help="Show the most common words")
    top.add_argument("n", metavar="N", type=int)
    for command in (count, top):
        command.add_argument("file", metavar="FILE", nargs="?")
        command.add_argument("--ignore-case", action="store_true")
        command.add_argument("--stopwords", metavar="PATH")
        command.add_argument("--json", action="store_true")
    return parser


def parse_args(parser, argv):
    args, extra = parser.parse_known_args(argv)
    # argparse fills an omitted FILE before it reaches later options, so in
    # "top 2 --json FILE" or "top 2 --json -- FILE" it stays in extra.
    saw_double_dash = extra[:1] == ["--"]
    if saw_double_dash:
        extra.pop(0)
    if (getattr(args, "file", "") is None and len(extra) == 1
            and (saw_double_dash or extra[0] == "-" or not extra[0].startswith("-"))):
        args.file = extra.pop()
    if extra:
        parser.error("unrecognized arguments: " + " ".join(extra))
    if getattr(args, "file", "") is None:
        args.file = "-"
    return args


def make_tokenizer(args):
    normalize = str.casefold if args.ignore_case else str
    excluded = set()
    if args.stopwords:
        with open(args.stopwords, encoding="utf-8") as source:
            excluded = {normalize(line.strip()) for line in source}

    def tokenize(line):
        for word in line.split():
            word = normalize(word)
            if word not in excluded:
                yield word

    return tokenize


def count_stats(stream, tokenize):
    lines = words = characters = 0
    for line in stream:
        lines += line.count("\n")
        words += sum(1 for _ in tokenize(line))
        characters += len(line)
    return {"lines": lines, "words": words, "characters": characters}


def main(argv=None):
    parser = build_parser()
    args = parse_args(parser, argv)
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "top" and args.n < 0:
        parser.error("N must be non-negative")
    try:
        tokenize = make_tokenizer(args)
        source = (nullcontext(sys.stdin) if args.file == "-"
                  else open(args.file, encoding="utf-8", newline=""))
        with source as stream:
            if args.command == "count":
                stats = count_stats(stream, tokenize)
                if args.json:
                    print(json.dumps(stats))
                else:
                    names = [] if args.file == "-" else [args.file]
                    print(*stats.values(), *names)
            elif args.command == "top":
                counts = Counter(word for line in stream for word in tokenize(line))
                ranked = sorted(counts, key=lambda w: (-counts[w], w))[:args.n]
                if args.json:
                    print(json.dumps([{"word": w, "count": counts[w]} for w in ranked]))
                else:
                    for word in ranked:
                        print(word, counts[word])
    except BrokenPipeError:
        raise
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    if sys.stdin is not None:
        sys.stdin.reconfigure(encoding="utf-8", errors="strict", newline="")
    try:
        status = main()
        sys.stdout.flush()
    except BrokenPipeError:
        # The reader stopped early, as with "| head". Exit without the
        # traceback Python prints when it flushes stdout at shutdown.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        status = 1
    sys.exit(status)
