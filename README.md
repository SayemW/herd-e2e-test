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

## Contributing

Fork the repository, branch from `main`, keep your pull request to one
task, and run the tests before you open it.
