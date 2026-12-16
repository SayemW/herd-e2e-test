#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import json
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
    for command in (count, top):
        command.add_argument("--json", action="store_true", help="Print JSON")
        command.add_argument("--ignore-case", action="store_true", help="Fold word case")
        command.add_argument("--stopwords", metavar="PATH", help="Skip words listed one per line")
    return parser, {"count": count, "top": top}


def main(argv=None):
    parser, commands = build_parser()
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] in commands:
        # Allow options between N and the optional file.
        args = commands[argv[0]].parse_intermixed_args(argv[1:])
        args.command = argv[0]
    else:
        args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "top" and args.n < 0:
        parser.error("N must be non-negative")
    try:
        def normalize(word):
            return word.casefold() if args.ignore_case else word

        stopwords = set()
        if args.stopwords:
            with open(args.stopwords, encoding="utf-8") as exclusions:
                stopwords = {normalize(line.strip()) for line in exclusions}

        def filtered_words(line):
            for word in line.split():
                word = normalize(word)
                if word not in stopwords:
                    yield word

        stream = nullcontext(sys.stdin) if args.file == "-" else open(
            args.file, encoding="utf-8", newline=""
        )
        with stream as source:
            if args.command == "count":
                lines = words = characters = 0
                for line in source:
                    lines += line.count("\n")
                    words += sum(1 for _ in filtered_words(line))
                    characters += len(line)
                if args.json:
                    print(json.dumps(dict(lines=lines, words=words, characters=characters)))
                else:
                    print(lines, words, characters)
            else:
                frequencies = Counter(word for line in source for word in filtered_words(line))
                ranked = sorted(frequencies, key=lambda word: (-frequencies[word], word))
                if args.json:
                    results = [dict(word=w, count=frequencies[w]) for w in ranked[:args.n]]
                    print(json.dumps(results, ensure_ascii=False))
                else:
                    for word in ranked[:args.n]:
                        print(word, frequencies[word])
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
