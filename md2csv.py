#!/usr/bin/env python3
"""Convert the first Markdown table found in a file to CSV on stdout."""

import argparse
import csv
import re
import sys

SEPARATOR_CELL = re.compile(r"^:?-+:?$")


def _split_row(line):
    """Split a Markdown table row into stripped cell values."""
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    cells = re.split(r"(?<!\\)\|", line)
    return [cell.strip().replace("\\|", "|") for cell in cells]


def _is_separator(line):
    """Return True when the line is a header delimiter such as |---|---|."""
    cells = _split_row(line)
    return bool(cells) and all(SEPARATOR_CELL.match(cell) for cell in cells)


def _table_from_block(block):
    """Build table rows from a block of consecutive pipe lines, or None."""
    if len(block) < 2 or not _is_separator(block[1]):
        return None
    return [_split_row(block[0])] + [_split_row(line) for line in block[2:]]


def extract_first_table(text):
    """Return the rows of the first Markdown table, or None if absent."""
    block = []
    for line in text.splitlines():
        if line.strip().startswith("|"):
            block.append(line)
            continue
        table = _table_from_block(block)
        if table:
            return table
        block = []
    return _table_from_block(block)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert the first Markdown table in a file to CSV."
    )
    parser.add_argument("markdown_file", help="path to the Markdown file to read")
    args = parser.parse_args(argv)

    try:
        with open(args.markdown_file, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        print(f"md2csv: {exc}", file=sys.stderr)
        return 1

    rows = extract_first_table(text)
    if rows is None:
        print("md2csv: no Markdown table found", file=sys.stderr)
        return 1

    csv.writer(sys.stdout, lineterminator="\n").writerows(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
