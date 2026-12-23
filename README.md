# wordstat

A tiny command-line tool that reports word statistics for text. Python 3.9+, **standard library only**.

> This is a throwaway repository for an OpenHerd end-to-end test (December 2026). It can be deleted at any time.

## Goal

Wordstat extends `wc`-style counts with word rankings and reading time estimates. When every task below is done, the project is done.

## Usage

Run from the repository root with Python 3.9 or newer. Choose one command.

```text
python3 wordstat.py count [FILE]
python3 wordstat.py top N [FILE]
python3 wordstat.py time [FILE]
python3 wordstat.py longest [FILE]
python3 wordstat.py shortest [FILE]
```

All commands accept a
UTF-8 file path. Omit the path or use `-` to read standard input, which is
also read as UTF-8. A byte order mark at the start is skipped and not counted.
Command output is written as UTF-8, whatever the locale.

```console
$ printf 'pear apple pear\n' | python3 wordstat.py count
1 3 16
$ printf 'pear apple pear\n' | python3 wordstat.py count -
1 3 16
```

`count [FILE]` prints newline, word and character counts, in that order.
Characters are Unicode code points. For example, the flag 🇫🇮 counts as two
characters. The final newline in the example below counts as one.

```console
$ printf 'pear apple pear\n' > sample.txt
$ python3 wordstat.py count sample.txt
1 3 16
```

`top N [FILE]` prints up to N distinct words and their counts, most frequent
first. Ties are sorted alphabetically. Words are separated by whitespace
and matching is case-sensitive by default.

```console
$ printf 'pear apple pear\n' | python3 wordstat.py top 2 -
pear 2
apple 1
```

Add `--json` before or after the command for machine-readable output.
For the sample above, `count` returns `{"lines": 1, "words": 3, "chars": 16}`
and `top 1` returns `[{"word": "pear", "count": 2}]`.

### Filtering words with `top`

Use `--stopwords PATH` to exclude words listed in a UTF-8 file. Put one
word per line, or separate words with whitespace. Add `--ignore-case` to
fold case in both the input and the stopword list. The output uses the
folded spelling.

With `the` on its own line in `stopwords.txt`, this command skips both
`The` and `the` and counts `Pear` and `pear` together.

```console
$ printf 'The Pear the pear apple\n' | python3 wordstat.py top 2 --ignore-case --stopwords stopwords.txt --json
[{"word": "pear", "count": 2}, {"word": "apple", "count": 1}]
```

To read stopwords from standard input, use `--stopwords -` and provide
an explicit input file. The text and stopwords cannot both be read from
standard input in the same invocation (exit status 2).

```console
$ printf 'The Pear the pear apple\n' > sample.txt
$ printf 'the\n' | python3 wordstat.py top 2 sample.txt --ignore-case --stopwords -
pear 2
apple 1
```

### Reading time

`time [FILE]` prints how many minutes the text takes to read, at 200 words a
minute, rounded up to whole minutes. Empty text takes 0. For the example below, adding
`--json` gives `{"minutes": 1}`.

```console
$ printf 'pear apple pear\n' | python3 wordstat.py time
1
```

### Longest word

`longest [FILE]` prints the longest whitespace-separated word. If several
words share the maximum length, it prints the first. Empty input prints
nothing; with `--json`, it prints `{"word": null}`.

```console
$ printf 'pear apple strawberry pear\n' | python3 wordstat.py longest
strawberry
```

### Shortest word

`shortest [FILE]` prints the shortest whitespace-separated word. If several
words share the minimum length, it prints the first. Empty input prints
nothing; with `--json`, it prints `{"word": null}`.

```console
$ printf 'strawberry pear fig plum\n' | python3 wordstat.py shortest
fig
```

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
