"""Reconstruct moving, area matching, pooled medians and one-bedroom checks."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import median

from lease_mix import archives, cells, save
from one_bedroom import reweight

BILLS = (0, 1000, 2000, 2500, 3000, 4000, 5000, 6000, 7500, 8000, 10000, 12000, 15000, 20000)
SCENARIOS = ('minimum 5', 'minimum 10', '365-366 days min 5', 'Person min 5', 'Sep-Oct min 5',
             '365-366 days Person Sep-Oct min 5', '365-366 days Person Sep-Oct min 10',
             '100 sqft bins min 5')


def group(source):
    """Each group contains four lists, one for each year and registration type."""
    full = defaultdict(cells)
    one = {k: defaultdict(cells) for k in SCENARIOS}
    for start, new, project, bed, rent, area, end, person in source:
        if not project or not bed:
            continue
        slot = 2 * (int(start[:4]) - 2025) + int(not new)
        full[project, bed][slot].append((rent, area))
        if bed != '1':
            continue
        annual = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1 in (365, 366)
        early = start[5:7] != '11'
        strict = annual and early and person
        for name, keep in zip(SCENARIOS, (True, True, annual, person, early, strict, strict, True)):
            if keep:
                key = (project, area // 100 if name.startswith('100 sqft') else 0)
                one[name][key][slot].append((rent, area))
    return qualify(full, 5), {k: qualify(v, 10 if k.endswith('10') else 5) for k, v in one.items()}


def qualify(groups, minimum):
    return {k: c for k, c in groups.items() if min(map(len, c)) >= minimum}


def medians(groups):
    sample = list(groups.values())
    sizes = [sum(len(c[i]) for c in sample) for i in range(4)]
    raw = [median(a for c in sample for a, _ in c[i]) for i in range(4)]
    fixed = [reweight(sample, i, range(4)) for i in range(4)]
    return sizes, raw, fixed


def project_mix(groups):
    for index, name in enumerate(('Matched', 'Studio', '1BR', '2BR', '3BR')):
        subset = {k: v for k, v in groups.items() if index == 0 or int(k[1]) == index-1}
        size, raw, fixed = medians(subset)
        for i, year in ((0, 2025), (2, 2026)):
            yield dict(category=name, year=year, groups=len(subset), reference_contracts=sum(size),
                       renewal_count=size[i+1], renewal_pooled_median_aed=raw[i+1],
                       renewal_fixed_median_aed=fixed[i+1], new_count=size[i],
                       new_pooled_median_aed=raw[i], new_fixed_median_aed=fixed[i],
                       pooled_gap_aed=raw[i]-raw[i+1], fixed_gap_aed=fixed[i]-fixed[i+1])


def bedroom_tests(samples):
    for scenario, groups in samples.items():
        size, raw, fixed = medians(groups)
        row = dict(scenario=scenario, projects=len({p for p, _ in groups}), cells=len(groups))
        for name, values in [('n', size), ('pooled', raw), ('fixed', fixed)]:
            row.update(zip([name+s for s in ('25_new', '25_renew', '26_new', '26_renew')], values))
        row.update(pooled_gap25=raw[0]-raw[1], pooled_gap26=raw[2]-raw[3],
                   fixed_gap25=fixed[0]-fixed[1], fixed_gap26=fixed[2]-fixed[3])
        yield row


def statistics(groups):
    for (project, _), c in groups.items():
        price = [median(v for v, a in cell) for cell in c]
        size = [median(a for v, a in cell) for cell in c]
        psf = [median(v / a for v, a in cell) for cell in c]
        distance = max(abs(size[i]-size[i+1])/size[i+1] for i in (0, 2))
        yield project, distance, [price[i]-price[i+1] for i in (0, 2)], [psf[i]<psf[i+1] for i in (0, 2)]


def moving(stats, lookup):
    groups = defaultdict(list)
    for row in stats:
        groups['All'].append(row)
        if row[0] in lookup:
            groups[lookup[row[0]]].append(row)
    for area in ['All'] + sorted(set(groups) - {'All'}):
        rows = groups[area]
        projects = len({r[0] for r in rows})
        if area != 'All' and (projects < 5 or len(rows) < 15):
            continue
        for i in (0, 1):
            gaps = [r[2][i] for r in rows]
            yield dict(area=area, year=2025+i, groups=len(rows), projects=projects,
                       median_gap_new_less_renew_aed=median(gaps),
                       equal_5000=gaps.count(-5000), positive_under_5000=sum(-5000 < g < 0 for g in gaps),
                       **{'over_'+str(b): sum(g < -b for g in gaps) for b in BILLS})


def by_size(stats):
    for limit in (1., 2.5, 5., 10., 20., 'all'):
        kept = [r for r in stats if limit == 'all' or r[1] <= limit/100]
        for i in (0, 1):
            gaps = [r[2][i] for r in kept]
            yield dict(max_size_difference_pct=limit, year=2025+i, groups=len(kept),
                       projects=len({r[0] for r in kept}), cheaper=sum(g < 0 for g in gaps),
                       cheaper_psf=sum(r[3][i] for r in kept), over_5000=sum(g < -5000 for g in gaps),
                       median_gap=median(gaps))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    csv.field_size_limit(10_000_000)
    with Path(__file__).with_name('districts.csv').open(encoding='utf-8-sig') as f:
        lookup = {pn: row['area'] for row in csv.DictReader(f) for pn in row['project_numbers'].split()}
    groups, samples = group(archives(args.archives, details=True))
    stats = list(statistics(groups))
    args.output.mkdir(parents=True, exist_ok=False)
    for name, rows in [('moving', moving(stats, lookup)), ('size', by_size(stats)),
                       ('project-mix', project_mix(groups)), ('one-bedroom-checks', bedroom_tests(samples))]:
        save(args.output, name+'.csv', list(rows))


if __name__ == '__main__':
    main()
