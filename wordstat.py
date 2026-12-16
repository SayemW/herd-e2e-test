#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import json
import sys
from collections import Counter


STDIN = "-"


def read_text(path):
    """Read UTF-8 text from a file, or from standard input when path is "-".

    Line endings are kept as they are, so counts match `wc` for both.
    """
    if path == STDIN:
        if sys.stdin is None:
            raise OSError("closed")
        return sys.stdin.buffer.read().decode("utf-8", errors="strict")
    with open(path, encoding="utf-8", errors="strict", newline="") as handle:
        return handle.read()


def read_stopwords(path, ignore_case=False):
    """Read the words to skip from a UTF-8 file, one per line."""
    with open(path, encoding="utf-8", errors="strict") as handle:
        listed = handle.read().split()
    return {word.casefold() for word in listed} if ignore_case else set(listed)


def words(text, ignore_case=False, stopwords=()):
    """Split text into words, folding case and skipping stopwords when asked."""
    found = text.split()
    if ignore_case:
        found = [word.casefold() for word in found]
    return [word for word in found if word not in stopwords]


def count(text, **options):
    """Return (lines, words, characters), counted the way `wc -lwm` does.

    Options filter only the words; lines and characters are left as they are.
    """
    return text.count("\n"), len(words(text, **options)), len(text)


def top(text, n, **options):
    """Return the n most common words as (word, count), ties in alphabetical order."""
    counts = Counter(words(text, **options))
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:n]


def non_negative(value):
    number = int(value)
    if number < 0:
        raise ValueError(value)
    return number


non_negative.__name__ = "non-negative integer"


FILE_ARGUMENT = {
    "metavar": "FILE",
    "nargs": "?",
    "help": "text file to read; standard input when omitted or -",
}


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    filters = argparse.ArgumentParser(add_help=False)
    filters.add_argument("--ignore-case", action="store_true", help="fold case, so The and the are one word")
    filters.add_argument("--stopwords", metavar="PATH", help="skip the words listed in PATH, one per line")
    output = argparse.ArgumentParser(add_help=False)
    output.add_argument("--json", action="store_true", help="print JSON instead of text")
    commands = parser.add_subparsers(dest="command")
    count_parser = commands.add_parser(
        "count", parents=[filters, output], help="print lines, words and characters, like wc"
    )
    count_parser.add_argument("file", **FILE_ARGUMENT)
    top_parser = commands.add_parser(
        "top", parents=[filters, output], help="print the N most common words with their counts"
    )
    top_parser.add_argument("n", metavar="N", type=non_negative, help="how many words to print")
    top_parser.add_argument("file", **FILE_ARGUMENT)
    return parser


def main(argv=None):
    parser = build_parser()
    args, extra = parser.parse_known_args(argv)
    # Before Python 3.13, argparse leaves FILE over when an option comes between N and FILE.
    if args.command and args.file is None and len(extra) == 1 and (extra[0] == STDIN or not extra[0].startswith("-")):
        args.file = extra.pop()
    if extra:
        parser.error(f"unrecognized arguments: {' '.join(extra)}")
    if args.command is None:
        parser.print_help()
        return 1
    if args.file is None:
        args.file = STDIN
    from_stdin = args.file == STDIN
    try:
        text = read_text(args.file)
    except (OSError, UnicodeDecodeError) as error:
        parser.error(f"{'standard input' if from_stdin else args.file}: {error}")
    options = {"ignore_case": args.ignore_case, "stopwords": set()}
    if args.stopwords is not None:
        try:
            options["stopwords"] = read_stopwords(args.stopwords, args.ignore_case)
        except (OSError, UnicodeDecodeError) as error:
            parser.error(f"{args.stopwords}: {error}")
    if args.command == "count":
        lines, word_count, chars = count(text, **options)
        if args.json:
            name = None if from_stdin else args.file
            result = {"lines": lines, "words": word_count, "characters": chars, "file": name}
            print(json.dumps(result, ensure_ascii=False))
        else:
            print(f"{lines} {word_count} {chars}" if from_stdin else f"{lines} {word_count} {chars} {args.file}")
    else:
        ranked = top(text, args.n, **options)
        if args.json:
            print(json.dumps([{"word": word, "count": number} for word, number in ranked], ensure_ascii=False))
        else:
            for word, number in ranked:
                print(f"{number} {word}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
