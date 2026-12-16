# wordstat

A tiny command-line tool that reports word statistics for text. Python 3.9+, **standard library only**.

> This is a throwaway repository for an OpenHerd end-to-end test (December 2026). It can be deleted at any time.

## Goal

`python3 wordstat.py COMMAND [FILE]` should work like a friendly `wc` with a few extras. When every task below is done, the project is done.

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

Use a UTF-8 file or read standard input by omitting the file or passing `-`.
`count` prints newline, word and character counts. Words are separated by whitespace.

```console
$ echo 'Red blue red' | python3 wordstat.py count
1 3 13
$ echo 'Red blue red' | python3 wordstat.py top 2 - --ignore-case
red 2
blue 1
```

`top N` lists up to N words by decreasing frequency, breaking ties alphabetically.
Use `--stopwords PATH` to exclude one word per line from word totals and rankings.
`--ignore-case` folds case in both input and stopwords. Both commands accept `--json`.

```console
$ echo 'red blue red' | python3 wordstat.py top 1 --json
[{"word": "red", "count": 2}]
$ echo 'red blue red' | python3 wordstat.py count --json
{"lines": 1, "words": 3, "characters": 13}
```
