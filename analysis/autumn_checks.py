"""Compare new lease starts in identical time windows under a common exclusion rule."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import csv
import gzip
from seasonal import archive, qualifies, FIELDS

YEARS = range(2019, 2027)
LEADERS = {'339', '526', '330', '409'}
MIN_COUNTS = [20, 50, 100, 250, 500]


def scan(files):
    seen = set()
    records = Counter()
    csv.field_size_limit(10_000_000)
    for fp in files:
        with gzip.open(fp, 'rt', encoding='utf-8-sig', newline='') as source:
            reader = csv.reader(source)
            header = next(reader)
            dt, typ, usage, unit, qty, kind, rent, sqm, cid, _, sub, _, area, _ = [
                header.index(x) for x in FIELDS]
            for row in reader:
                start = row[dt][:10]
                if not ('2019-01-01' <= start <= '2026-12-28' and
                        row[usage] == 'Residential' and row[unit] == 'Unit'
                        and row[qty] in ('1', '') and row[kind] in ('Flat', 'Studio')):
                    continue
                key = row[cid]
                if key in seen:
                    continue
                try:
                    price = float(row[rent])
                    size = float(row[sqm])
                except ValueError:
                    continue
                if not qualifies(price, size):
                    continue
                if not key or row[typ] not in ('New', 'Renew'):
                    raise ValueError('Missing ID or unrecognised type')
                seen.add(key)
                if row[typ] != 'New' or start[5:7] not in ('09', '10', '11'):
                    continue
                if not row[area]:
                    raise ValueError('Missing area ID')
                studio = row[kind] == 'Studio' or 'studio' in row[sub].lower()
                records[(row[area], studio, size, price), int(start[:4]), int(start[5:7])] += 1
    return records


def summary(records, release, end):
    # Define the frequency screen within the selected months only. Drop all
    # matching observations in every year if any one year meets the threshold.
    annual = Counter()
    for (group, year, month), count in records.items():
        if month <= end:
            annual[group, year] += count
    peak = defaultdict(int)
    for (group, year), count in annual.items():
        peak[group] = max(peak[group], count)
    tests = ['all', 'outside_339', 'outside_four'] + [f'below_{t}' for t in MIN_COUNTS]
    totals = {test: Counter() for test in tests}
    for (group, year), count in annual.items():
        area = group[0]
        totals['all'][year] += count
        if area != '339':
            totals['outside_339'][year] += count
        if area not in LEADERS:
            totals['outside_four'][year] += count
        for t in MIN_COUNTS:
            if peak[group] < t:
                totals[f'below_{t}'][year] += count
    for test, counts in totals.items():
        older = max(counts[y] for y in YEARS if y < 2026)
        diff = counts[2026] - counts[2025]
        yield dict(release=release, period='Sep-Oct' if end == 10 else 'Sep-Nov',
                   sample=test, **{str(y): counts[y] for y in YEARS},
                   change=diff, pct_change=round(100*diff/counts[2025], 3),
                   previous_high=older, above_previous_high=counts[2026]-older)


def run(folder):
    release, files = archive(folder)
    records = scan(files)
    result = [r for end in [10, 11] for r in summary(records, release, end)]
    print(release, len(result), 'samples', flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders', nargs='+', type=Path)
    parser.add_argument('--workers', type=int, default=1, choices=[1, 2, 3, 4])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if len({archive(d)[0] for d in args.folders}) != len(args.folders):
        parser.error('Supply each release once')
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = sorted(pool.map(run, args.folders), key=lambda r: r[0]['release'])
    with args.output.open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0][0]), lineterminator='\n')
        writer.writeheader()
        for batch in results:
            writer.writerows(batch)
