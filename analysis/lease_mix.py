#!/usr/bin/env python3
"""Dubai lease medians for the two autumns. Standard library, Python 3.9+. MIT."""
import argparse
import csv
import gzip
import math
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median

YEARS = (2025, 2026)
TYPES = ('new', 'renewal')
ROOMS = {'Studio': '0', '1bed room+Hall': '1', '2 bed rooms+hall': '2',
         '2 bed rooms+hall+Maids Room': '2', '3 bed rooms+hall': '3',
         '4 bed rooms+hall': '4'}


def archives(folder, details=False):
    """Select first qualifying contract ID in archive order, then filter dates."""
    paths = [folder / f'rent_contracts_2026-12-29_15-14-04_{i:04d}.csv.gz'
             for i in range(1, 12)]
    seen = set()
    for path in paths:
        with gzip.open(path, 'rt', encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f)
            cols = next(reader)
            keys = ('contract_id contract_start_date contract_reg_type_en property_usage_en '
                    'ejari_bus_property_type_en no_of_prop ejari_property_type_en '
                    'ejari_property_sub_type_en annual_amount actual_area project_number')
            cid, start, reg, usage, unit, count, kind, sub, annual, size, pn = map(cols.index, keys.split())
            if details:
                end = cols.index('contract_end_date')
                tenant = cols.index('tenant_type_en')
            for r in reader:
                d = r[start][:10]
                if not '2019-01-01' <= d <= '2026-12-28' or r[cid] in seen:
                    continue
                if (r[usage] != 'Residential' or r[unit] != 'Unit' or r[count] not in ('1', '')
                        or r[kind] not in ('Flat', 'Studio')):
                    continue
                try:
                    rent, area = float(r[annual]), float(r[size])
                except ValueError:
                    continue
                sqft = area * 10.7639
                if not (8000 <= rent <= 3000000 and area >= 18 and 15 <= rent / sqft <= 700):
                    continue
                if not r[cid] or r[reg] not in ('New', 'Renew'):
                    raise ValueError('Unusable ID or registration type')
                seen.add(r[cid])
                if d[:4] in ('2025', '2026') and d[5:7] in ('09', '10', '11'):
                    beds = '0' if r[kind] == 'Studio' else ROOMS.get(r[sub], '')
                    values = d, r[reg] == 'New', r[pn].partition('.')[0], beds, round(rent), round(sqft)
                    if details:
                        values += (r[end][:10], r[tenant] == 'Person')
                    yield values


def extracted(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            d = r['start']
            if d[:4] in ('2025', '2026') and d[5:7] in ('09', '10', '11'):
                if r['new'] not in ('0', '1'):
                    raise ValueError('Unrecognised type')
                yield d, r['new'] == '1', r['pn'], r['beds'], int(r['rent']), int(r['sqft'])


def cells():
    return [[], [], [], []]  # new then renewal in 2025, then new then renewal in 2026


def load(source):
    city, november = cells(), cells()
    groups = defaultdict(cells)
    for d, new, project, bedrooms, rent, sqft in source:
        i = 2 * (int(d[:4]) - 2025) + int(not new)
        pair = (rent, sqft)
        city[i].append(pair)
        if d[5:7] == '11':
            november[i].append(pair)
        if project and bedrooms:
            groups[project, bedrooms][i].append(pair)
    matched = {g: rows for g, rows in groups.items() if min(map(len, rows)) >= 5}
    if (list(map(len, city)) != [62514, 88433, 70717, 78531] or len(matched) != 790
            or len({p for p, b in matched}) != 498
            or [sum(len(x[i]) for x in matched.values()) for i in range(4)]
            != [18289, 14703, 19000, 12314]):
        raise ValueError('Counts differ from the 29 December release')
    return city, november, matched


def weight(cell, i, rule):
    if rule == 'observed':
        return len(cell[i])
    if rule == 'equal':
        return 1
    subset = {'both': cell, '2025': cell[:2], '2026': cell[2:]}[rule]
    return sum(map(len, subset))


def distribution(groups, i, rule, by_project=False):
    """Scale every weight by a common integer. All comparisons stay exact."""
    scale = math.lcm(*(len(c[i]) for c in groups.values()))
    mass, parts = Counter(), defaultdict(Counter)
    for (project, beds), c in groups.items():
        w = (scale // len(c[i])) * weight(c, i, rule)
        for rent, _ in c[i]:
            mass[rent] += w
            if by_project:
                parts[project][rent] += w
    total = sum(mass.values())
    if total != scale * sum(weight(c, i, rule) for c in groups.values()):
        raise ArithmeticError('Total mass mismatch')
    return mass, parts, total


def middle(mass, total):
    """Return midpoint when exactly half the mass lies below an empty interval."""
    running = 0
    low = None
    for value in sorted(mass):
        running += mass[value]
        if low is None and 2 * running >= total:
            low = value
        if 2 * running > total:
            return (low + value) / 2
    raise ValueError('No median')


def paired(groups, i):
    differences = [median(a for a, _ in c[i]) - median(a for a, _ in c[i+1])
                   for c in groups.values()]
    return dict(median_group_gap_aed=median(differences),
                lower=sum(x < 0 for x in differences),
                tied=differences.count(0), higher=sum(x > 0 for x in differences))


def estimate(scope, label, groups, matched=True):
    sizes = [median(s for c in groups.values() for _, s in c[i]) for i in range(4)]
    counts = [sum(len(c[i]) for c in groups.values()) for i in range(4)]
    for j, year in enumerate(YEARS):
        i = j * 2
        base = dict(scope=scope, sample=label, year=year,
                    groups=len(groups) if matched else '',
                    projects=len({p for p, b in groups}) if matched else '',
                    new_n=counts[i], renewal_n=counts[i+1],
                    observed_new_sqft=sizes[i], observed_renewal_sqft=sizes[i+1])
        pair = paired(groups, i) if matched else dict(median_group_gap_aed='', lower='', tied='', higher='')
        for rule in (('observed', 'both', 'equal', '2025', '2026') if matched else ('observed',)):
            metrics = {}
            for k, kind in enumerate(TYPES, i):
                mass, _, total = distribution(groups, k, rule)
                m = middle(mass, total)
                before = sum(w for x, w in mass.items() if x < m)
                through = before + mass[m]
                if 2*before > total or 2*through < total:
                    raise ArithmeticError('Median does not bracket 50%')
                metrics[kind + '_aed'] = m
                for field, n in [('below', before), ('through', through)]:
                    metrics[kind + '_' + field + '_pct'] = f'{float(Fraction(100*n, total)):.6f}'
            yield dict(**base, mix=rule, gap_aed=metrics['new_aed']-metrics['renewal_aed'],
                       **metrics, **pair)


def leave_one_out(groups):
    """Remove all bedroom groups of each project in turn. No project figures retained."""
    from itertools import accumulate
    from bisect import bisect_right
    for rule in ('observed', 'both', 'equal', '2025', '2026'):
        results = defaultdict(list)
        for i in range(4):
            mass, pieces, total = distribution(groups, i, rule, True)
            prices = sorted(mass)
            cumulative = list(accumulate(mass[x] for x in prices))
            for project, part in pieces.items():
                local = sorted(part)
                removed = [0] + list(accumulate(part[x] for x in local))
                remainder = total - removed[-1]

                def cross(strict):
                    lo, hi = 0, len(prices)
                    while lo < hi:
                        mid = (lo + hi) // 2
                        current = cumulative[mid] - removed[bisect_right(local, prices[mid])]
                        if 2 * current >= remainder + strict:
                            hi = mid
                        else:
                            lo = mid + 1
                    return prices[lo]

                results[project].append((cross(0) + cross(1)) / 2)
        for i, year in enumerate(YEARS):
            gaps = [m[2*i] - m[2*i+1] for m in results.values()]
            yield dict(year=year, mix=rule, projects_tested=len(gaps),
                       smallest_gap_aed=min(gaps), largest_gap_aed=max(gaps),
                       negative=sum(g < 0 for g in gaps), zero=gaps.count(0),
                       positive=sum(g > 0 for g in gaps))


def composition(groups):
    """Use only prior-autumn rents to classify a group in both years."""
    def prior(c):
        return [a for cell in c[:2] for a, _ in cell]

    for label, panel in [('All matched', groups),
                         ('One bedroom', {g: c for g, c in groups.items() if g[1] == '1'})]:
        cutoff = median(a for c in panel.values() for a in prior(c))
        upper = [c for c in panel.values() if median(prior(c)) > cutoff]
        for i in range(4):
            n = sum(len(c[i]) for c in panel.values())
            count = sum(len(c[i]) for c in upper)
            yield dict(sample=label, year=YEARS[i//2], kind=TYPES[i%2],
                       pooled_2025_median_aed=cutoff, groups=len(panel),
                       groups_above_2025_median=len(upper), contracts=n,
                       contracts_in_higher_groups=count, share_pct=f'{100*count/n:.4f}')


def save(folder, file, rows):
    rows = list(rows)
    with (folder / file).open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def publish(city, november, matched, districts, output):
    output.mkdir(parents=True, exist_ok=True)
    city_rows = list(estimate('city', 'All screened', {('', ''): city}, False))
    city_rows.extend(estimate('city', 'November only', {('', ''): november}, False))
    city_rows.extend(estimate('matched', 'All matched', matched))
    save(output, 'medians.csv', city_rows)
    details = []
    for bed in sorted({b for p, b in matched}):
        groups = {g: c for g, c in matched.items() if g[1] == bed}
        if len(groups) >= 15:
            details.extend(estimate('bedrooms', bed, groups))
    if districts:
        with districts.open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                roster = set(row['project_numbers'].split())
                groups = {g: c for g, c in matched.items() if g[0] in roster}
                if len(groups) >= 15 and len({p for p, b in groups}) >= 5:
                    details.extend(estimate('neighbourhood', row['area'], groups))
    save(output, 'subgroups.csv', details)
    save(output, 'omit_project.csv', leave_one_out(matched))
    save(output, 'composition.csv', composition(matched))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--archives', type=Path, help='Directory of 11 rent_contracts .csv.gz parts')
    source.add_argument('--extract', type=Path, help='Pre-screened tab-separated file')
    parser.add_argument('--districts', type=Path, help='Optional districts.csv project lookup')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    csv.field_size_limit(10000000)
    sample = load(archives(args.archives) if args.archives else extracted(args.extract))
    publish(*sample, args.districts, args.output)


if __name__ == '__main__':
    main()
