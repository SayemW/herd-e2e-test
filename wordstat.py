#!/usr/bin/env python3
"""wordstat: word statistics for text. See README.md for the tasks."""

import argparse
import json
import math
import os
import sys
from collections import Counter


def build_parser():
    parser = argparse.ArgumentParser(prog="wordstat", description="Word statistics for text.")
    sub = parser.add_subparsers(dest="command")
    count = sub.add_parser("count", help="print lines, words and characters")
    count.add_argument("file", metavar="FILE", nargs="?", default="-")
    time = sub.add_parser("time", help="print the reading time in whole minutes")
    time.add_argument("file", metavar="FILE", nargs="?", default="-")
    longest = sub.add_parser("longest", help="print the longest word")
    longest.add_argument("file", metavar="FILE", nargs="?", default="-")
    shortest = sub.add_parser("shortest", help="print the shortest word")
    shortest.add_argument("file", metavar="FILE", nargs="?", default="-")
    # argparse would show the operands below as "N [FILE] [N [FILE] ...]".
    top = sub.add_parser("top", help="print the N most common words and their counts",
                         usage="%(prog)s [-h] [--ignore-case] [--stopwords PATH] [--json] N [FILE]")
    # One list, split in main(): argparse would otherwise match an empty FILE
    # right after N and leave a FILE that follows an option unparsed.
    top.add_argument("operands", metavar="N [FILE]", nargs="+",
                     help="how many words to print, and the file to read (default: standard input)")
    top.add_argument("--ignore-case", action="store_true", help="fold case before counting")
    top.add_argument("--stopwords", metavar="PATH", help="skip the words listed in PATH, one per line")
    for command in (parser, count, time, longest, shortest, top):
        command.add_argument("--json", action="store_true", default=argparse.SUPPRESS,
                             help="print results as JSON")
    parser.set_defaults(json=False)
    return parser


def count_text(text):
    """Return (lines, words, characters) of text, like `wc`."""
    return text.count("\n"), len(text.split()), len(text)


def reading_minutes(text):
    """Return whole minutes to read text at 200 words a minute, rounded up."""
    return math.ceil(len(text.split()) / 200)


def longest_word(text):
    """Return the first longest whitespace-separated word, or None if empty."""
    return max(text.split(), key=len, default=None)


def shortest_word(text):
    """Return the first shortest whitespace-separated word, or None if empty."""
    return min(text.split(), key=len, default=None)


def top_words(text, n, ignore_case=False, stopwords=()):
    if ignore_case:
        text = text.casefold()
        stopwords = {word.casefold() for word in stopwords}
    counts = Counter(word for word in text.split() if word not in stopwords)
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:n]


def read_file(path):
    # utf-8-sig skips a leading byte order mark, which would stick to the first word.
    if path == "-":
        if sys.stdin is None:  # started with it closed (`<&-`)
            raise OSError("standard input is closed")
        # Decode the bytes here: sys.stdin's own encoding depends on the locale.
        buffer = getattr(sys.stdin, "buffer", None)
        if buffer is None:  # a text-only stand-in such as io.StringIO
            return sys.stdin.read().removeprefix("\ufeff")
        data = buffer.read()
    else:
        with open(path, "rb") as handle:
            data = handle.read()
    # The incremental utf-8-sig decoder can silently drop a partial BOM at EOF.
    return data.decode("utf-8-sig")


def read_stopwords(path):
    return set(read_file(path).split())


def use_utf8_output():
    """Write text as UTF-8 whatever the locale, like input is read."""
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:  # StringIO stand-ins in tests have none
        # Under PYTHONUNBUFFERED, --help would write at once, and argparse ignores
        # a failed write. Held back, it fails at the final flush instead.
        reconfigure(encoding="utf-8", write_through=False)


def main(argv=None):
    use_utf8_output()
    parser = build_parser()
    args, extra = parser.parse_known_args(argv)
    if args.command == "top":
        # Positionals that follow an option (`top 3 --ignore-case FILE`).
        # argparse may leave "--" here too; everything after it is a positional.
        end = extra.index("--") if "--" in extra else len(extra)
        stray = [item for item in extra[:end] if item.startswith("-") and item != "-"]
        args.operands += [item for item in extra[:end] if item not in stray] + extra[end + 1:]
        extra = stray
    if extra:
        parser.error("unrecognized arguments: " + " ".join(extra))
    if args.command is None:
        parser.print_help()
        return 1
    if args.command == "top":
        if len(args.operands) > 2:
            parser.error("unrecognized arguments: " + " ".join(args.operands[2:]))
        try:
            args.n = int(args.operands[0])
        except ValueError:
            parser.error(f"argument N: invalid int value: {args.operands[0]!r}")
        if args.n < 0:
            parser.error("N must be non-negative")
        args.file = args.operands[1] if len(args.operands) == 2 else "-"
    try:
        if args.command == "top" and args.file == "-" and args.stopwords == "-":
            parser.error("FILE and --stopwords cannot both read from stdin")
        stopwords = set()
        has_stopwords = args.command == "top" and args.stopwords is not None
        # Read stdin last, so a bad path is reported without waiting for input.
        if has_stopwords and args.stopwords != "-":
            stopwords = read_stopwords(args.stopwords)
        text = read_file(args.file)
        if has_stopwords and args.stopwords == "-":
            stopwords = read_stopwords(args.stopwords)
    except (OSError, UnicodeDecodeError) as err:
        print(f"wordstat: {err}", file=sys.stderr)
        return 1

    if args.command == "count":
        lines, words, chars = count_text(text)
        if args.json:
            print(json.dumps({"lines": lines, "words": words, "chars": chars}))
        else:
            print(f"{lines} {words} {chars}")
    elif args.command == "time":
        minutes = reading_minutes(text)
        print(json.dumps({"minutes": minutes}) if args.json else minutes)
    elif args.command == "top":
        ranked = top_words(text, args.n, args.ignore_case, stopwords)
        if args.json:
            print(json.dumps([{"word": word, "count": count} for word, count in ranked]))
        else:
            for word, count in ranked:
                print(f"{word} {count}")
    elif args.command in ("longest", "shortest"):
        finder = longest_word if args.command == "longest" else shortest_word
        word = finder(text)
        if args.json:
            print(json.dumps({"word": word}))
        elif word is not None:
            print(word)
    return 0


if __name__ == "__main__":
    if sys.stdout is None:  # started with it closed (`>&-`)
        sys.exit("wordstat: standard output is closed")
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
