# wordstat

A tiny command-line tool that reports word statistics for text. Python 3.9+, **standard library only**.

> This is a throwaway repository for an OpenHerd end-to-end test (December 2026). It can be deleted at any time.

## Goal

With its `count` and `top` commands, `wordstat.py` works like a friendly `wc` with a few extras. When every task below is done, the project is done.

## Usage

Run these examples from the repository root with Python 3.9 or newer.
Both commands read standard input if you omit the filename or use `-`.

`count` prints newline, word and character counts, followed by the filename
when reading a file. The final newline counts as a character.

```console
$ printf 'Red blue red\n' > colors.txt
$ python3 wordstat.py count colors.txt
1 3 13 colors.txt
```

`top N` prints up to N words by decreasing frequency, breaking ties
alphabetically. With `--ignore-case`, it prints the case-folded words.

```console
$ printf 'Red blue red\n' | python3 wordstat.py top 2 --ignore-case
2 red
1 blue
```

Ties sort by code point, so capitalized words come first:

```console
$ printf 'Zed apple Apple zed\n' | python3 wordstat.py top 4
1 Apple
1 Zed
1 apple
1 zed
```

Use `--stopwords PATH` with either command to skip words listed one per
line. For `count`, this changes only the word count. With `--ignore-case`,
the stopwords are case-folded too.

```console
$ printf 'red\n' > stop.txt
$ python3 wordstat.py count --stopwords stop.txt colors.txt
1 2 13 colors.txt
$ python3 wordstat.py top 2 --ignore-case --stopwords stop.txt colors.txt
1 blue
```

Add `--json` to either command to print one line of JSON instead of text.
`file` is `null` when reading standard input.

```console
$ python3 wordstat.py count --json colors.txt
{"lines": 1, "words": 3, "characters": 13, "file": "colors.txt"}
$ printf 'Red blue red\n' | python3 wordstat.py top 2 --ignore-case --json
[{"word": "red", "count": 2}, {"word": "blue", "count": 1}]
```

Options can go before or after `N` and `FILE`. Run the tests with
`python3 -m unittest`.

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
