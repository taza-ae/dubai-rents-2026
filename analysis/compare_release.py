"""Compare two sets of aggregate CSV files. Ignore purely numeric formatting."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path


def equal(a, b):
    if a == b:
        return True
    try:
        return Decimal(a) == Decimal(b)
    except InvalidOperation:
        return False


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        result = list(csv.reader(f))
    if not result or len(set(result[0])) != len(result[0]):
        raise ValueError(f'Empty file or duplicate field in {path.name}')
    if any(len(row) != len(result[0]) for row in result):
        raise ValueError(f'Variable row length in {path.name}')
    return result


def compare(left, right):
    actual, expected = read(left), read(right)
    if actual[0] != expected[0]:
        raise ValueError(f'{left.name} field names or order differ')
    if len(actual) != len(expected):
        raise ValueError(f'{left.name} has {len(actual)-1} rows, expected {len(expected)-1}')
    for line, (a, b) in enumerate(zip(actual[1:], expected[1:]), 2):
        for key, x, y in zip(expected[0], a, b):
            if not equal(x, y):
                raise ValueError(f'{left.name} row {line}, {key}: {x!r} differs from {y!r}')
    return len(expected)-1, (len(expected)-1)*len(expected[0])


def verify(actual, expected):
    names = {p.name for p in expected.glob('*.csv')}
    if not names or names != {p.name for p in actual.glob('*.csv')}:
        raise ValueError('CSV file lists differ or are empty')
    nrows = ncells = 0
    for name in sorted(names):
        rows, cells = compare(actual/name, expected/name)
        print(f'{name}  {rows} rows  {cells} fields')
        nrows += rows
        ncells += cells
    print(f'Verified {len(names)} files, {nrows:,} rows and {ncells:,} fields')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('actual', type=Path)
    parser.add_argument('expected', type=Path)
    args = parser.parse_args()
    verify(args.actual, args.expected)
