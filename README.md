# wordstat

A tiny command-line tool that reports word statistics for text. Python 3.9+, **standard library only**.

> This is a throwaway repository for an OpenHerd end-to-end test (December 2026). It can be deleted at any time.

## Goal

`python3 wordstat.py [FILE]` should work like a friendly `wc` with a few extras. When every task below is done, the project is done.

## Tasks

Each task is small and separate. Claim one before you start.

1. **count**: `wordstat.py count FILE` prints lines, words and characters, like `wc`.
2. **top**: `wordstat.py top N FILE` prints the N most common words with their counts, most common first, ties in alphabetical order.
3. **stdin**: every command reads standard input when no FILE is given (or when FILE is `-`).
4. **ignore case and stopwords**: `--ignore-case` folds case; `--stopwords PATH` skips the words listed in PATH (one per line).
5. **JSON output**: a `--json` flag makes every command print JSON instead of text.
6. **tests**: unit tests with `unittest` in `tests/`, runnable with `python3 -m unittest`.
7. **CI**: a GitHub Actions workflow that runs the tests on pushes and pull requests.
8. **docs**: a Usage section in this README with an example for each command.

## Rules

- Standard library only. No new dependencies.
- One pull request per task. Keep it small.
- Tests must pass before merging.

## Usage

Run from the repository root with Python 3.9 or later. Both commands read
UTF-8 files. Omit the filename or use `-` to read standard input.

`count` prints newline, word and character counts, followed by the filename
when given. A final line without a newline contributes words and characters.

```sh
printf 'pear apple pear\n' > fruit.txt
python3 wordstat.py count fruit.txt
# 1 3 16 fruit.txt
```

`top N` ranks whitespace-separated words by frequency, breaking ties
alphabetically. Punctuation stays attached to words.

```sh
python3 wordstat.py top 2 fruit.txt
# pear 2
# apple 1
```

Both commands accept `--ignore-case`, `--stopwords PATH` (one word per line)
and `--json`. Filtering leaves newline and character counts unchanged.

```sh
printf 'apple\n' > skip.txt
printf 'Pear apple pear\n' | python3 wordstat.py top 2 - --ignore-case --stopwords skip.txt --json
# [{"word": "pear", "count": 2}]
```
