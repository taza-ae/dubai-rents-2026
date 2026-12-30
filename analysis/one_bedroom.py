"""Rebuild the coverage and eight fixed project mixes for one-bedroom apartments."""
import argparse
import csv
from collections import Counter
from math import lcm
from pathlib import Path

from lease_mix import archives, extracted, load, middle, save

REFERENCES = {'all': (0, 1, 2, 3), 'equal': (), '2025': (0, 1), '2026': (2, 3),
              '2025 new': (0,), '2025 renew': (1,), '2026 new': (2,), '2026 renew': (3,)}


def reweight(groups, target, indices):
    """Use a common multiple for exact half-weight ties."""
    scale = lcm(*(len(c[target]) for c in groups))
    mass = Counter()
    for c in groups:
        share = sum(len(c[j]) for j in indices) if indices else 1
        w = share * (scale // len(c[target]))
        for amount, _ in c[target]:
            mass[amount] += w
    return middle(mass, sum(mass.values()))


def publish(source, output):
    total, coded = Counter(), Counter()

    def count():
        for r in source:
            d, new, project, bedrooms, _, _ = r
            if bedrooms == '1':
                i = 2 * (int(d[:4]) - 2025) + int(not new)
                total[i] += 1
                if project:
                    coded[i] += 1
            yield r

    _, _, matched = load(count())
    groups = [c for (project, bedrooms), c in matched.items() if bedrooms == '1']
    if len(groups) != 374:
        raise ValueError('Unexpected one-bedroom sample')
    output.mkdir(exist_ok=True, parents=True)
    coverage = []
    for i, cell in enumerate(('2025 new', '2025 renew', '2026 new', '2026 renew')):
        coverage.append(dict(group=cell, all_screened=total[i], project_number=coded[i],
                             matched=sum(len(c[i]) for c in groups)))
    save(output, 'one-bedroom-coverage.csv', coverage)
    results = []
    for name, indices in REFERENCES.items():
        n1, r1, n2, r2 = [reweight(groups, i, indices) for i in range(4)]
        results.append(dict(reference=name, new25=n1, renew25=r1, new26=n2,
                            renew26=r2, gap25=n1-r1, gap26=n2-r2))
    save(output, 'one-bedroom-weights.csv', results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--archives', type=Path)
    source.add_argument('--extract', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    csv.field_size_limit(10_000_000)
    publish(archives(args.archives) if args.archives else extracted(args.extract), args.output)
