#!/usr/bin/env python3
"""Rebuild Dubai seasonal, district and repeated-value tables. MIT · Taza Research."""
import argparse
import csv
import gzip
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from statistics import median

RELEASES = {
    "2026-12-01": "12-32-34",
    "2026-12-11": "19-01-40",
    "2026-12-22": "14-04-31",
    "2026-12-24": "17-04-30",
    "2026-12-29": "15-14-04",
}
LATEST = max(RELEASES)
YEARS = range(2019, 2027)
AUTUMN = (9, 10, 11)
PERIODS = {"Jan-Feb": (1, 2), "Mar-May": (3, 4, 5), "Jun-Aug": (6, 7, 8), "Sep-Nov": AUTUMN}
SAMPLES = ("all", "annual", "ex_studio", "person")
FIELDS = """contract_start_date contract_reg_type_en property_usage_en
ejari_bus_property_type_en no_of_prop ejari_property_type_en annual_amount
actual_area contract_id contract_end_date ejari_property_sub_type_en
tenant_type_en area_id area_name_en""".split()


def archive(directory):
    files = sorted(directory.glob("rent_contracts_*.csv.gz"))
    for release, stamp in RELEASES.items():
        prefix = f"rent_contracts_{release}_{stamp}_"
        if files == [directory / f"{prefix}{i:04d}.csv.gz" for i in range(1, 12)]:
            return release, files
    raise ValueError(f"{directory}: expected 11 original files from one listed release")


def qualifies(amount, area):
    if not (8000 <= amount <= 3_000_000 and area >= 18):
        return False
    rate = amount / (area * 10.7639)
    # Avoid a binary rounding error for exact decimal endpoints.
    if abs(rate - 15) < 1e-10 or abs(rate - 700) < 1e-10:
        sqft = Decimal(str(area)) * Decimal("10.7639")
        return 15 * sqft <= Decimal(str(amount)) <= 700 * sqft
    return 15 <= rate <= 700


def annual_term(start, end):
    return bool(end) and (date.fromisoformat(end) - date.fromisoformat(start)).days + 1 in (365, 366)


class Counts:
    """Keep month totals, autumn district counts and grouped frequencies only."""

    def __init__(self):
        self.months = Counter()
        self.names = {}
        self.areas = defaultdict(Counter)
        self.groups = defaultdict(Counter)

    def read(self, release, files):
        csv.field_size_limit(10_000_000)
        # New-only counts stop in November. Districts use first qualifying
        # contract across both registration types, through 28 December.
        new_ids = set()
        district_ids = set()
        latest = release == LATEST
        for path in files:
            print("Reading", path.name, file=sys.stderr, flush=True)
            with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as source:
                rows = csv.reader(source)
                header = next(rows)
                (dt, reg, usage, unit, qty, kind, rent, sqm, cid, end, sub, tenant,
                 code, name) = (header.index(key) for key in FIELDS)
                for r in rows:
                    start = r[dt][:10]
                    if not ("2019-01-01" <= start <= "2026-12-28" and
                            r[usage] == "Residential" and r[unit] == "Unit" and
                            r[qty] in ("1", "") and r[kind] in ("Flat", "Studio")):
                        continue
                    new = r[reg] == "New"
                    if not latest and not new:
                        continue
                    try:
                        amount, area = float(r[rent]), float(r[sqm])
                    except ValueError:
                        continue
                    if not qualifies(amount, area):
                        continue
                    key = r[cid]
                    if not key or r[reg] not in ("New", "Renew"):
                        raise ValueError("Missing contract ID or unexpected registration type")
                    audit = new and start < "2026-12-01" and key not in new_ids
                    district = latest and key not in district_ids
                    if district:
                        district_ids.add(key)
                    if not audit and not district:
                        continue
                    year, month = int(start[:4]), int(start[5:7])
                    if not audit and month not in AUTUMN:
                        continue
                    studio = r[kind] == "Studio" or "studio" in r[sub].lower()
                    person = r[tenant] == "Person"
                    full = new and annual_term(start, r[end][:10])
                    if audit:
                        new_ids.add(key)
                        self.months["all", year, month] += 1
                        self.months["person", year, month] += person
                        self.months["annual", year, month] += full
                        self.months["ex_studio", year, month] += not studio
                    if district and month in AUTUMN:
                        self.add_area(r[code], r[name], year, month, new, studio,
                                      person, full, area, amount)

    def add_area(self, code, name, year, month, new, studio, person, full, area, amount):
        if not code or not name or self.names.setdefault(code, name) != name:
            raise ValueError("Ambiguous or missing area ID or label")
        cell = self.areas[year, code]
        cell["combined"] += 1
        if not new:
            cell["renew"] += 1
            return
        cell["new"] += 1
        cell[f"new_{month:02d}"] += 1
        cell["new_sep_oct"] += month <= 10
        cell["new_studio" if studio else "new_nonstudio"] += 1
        cell["new_person"] += person
        cell["new_365_366"] += full
        cell["new_nonstudio_365_366"] += full and not studio
        cell["new_nonstudio_person_365_366"] += full and not studio and person
        if year in (2025, 2026):
            self.groups[code, studio, area, amount][year, month] += 1


def seasons(monthly):
    rows, latest = [], []
    for sample in SAMPLES:
        for release, counts in sorted(monthly.items()):
            for label, months in PERIODS.items():
                row = {"period": label}
                for year in YEARS:
                    row[str(year)] = sum(counts[sample, year, month] for month in months)
                row["change_new"] = row["2026"] - row["2025"]
                row["pct_2026_vs_2025"] = f"{100 * row['change_new'] / row['2025']:.4f}"
                rows.append(dict(sample=sample, release_date=release, **row))
                if sample == "all" and release == LATEST:
                    latest.append(row)
    return {"seasonal-audit.csv": rows, "seasons.csv": latest}


def pct(value, base):
    return round(100 * value / base, 3)


METRICS = ("new_09", "new_10", "new_11", "new_sep_oct", "new_nonstudio",
           "new_studio", "new_person", "new_365_366", "new_nonstudio_365_366",
           "new_nonstudio_person_365_366", "renew", "combined")


def district_tables(data):
    summary, details = [], []
    for year in range(2020, 2027):
        pairs = {code: (data.areas[year - 1, code], data.areas[year, code])
                 for code in data.names}
        for floor in (1, 50, 100, 250, 500):
            selected = {k: (a, b) for k, (a, b) in pairs.items()
                        if min(a["new"], b["new"]) >= floor}
            if not selected:
                continue
            before = sum(a["new"] for a, b in selected.values())
            now = sum(b["new"] for a, b in selected.values())
            moves = [b["new"] - a["new"] for a, b in selected.values()]
            rates = [100 * (b["new"] - a["new"]) / a["new"] for a, b in selected.values()]
            rising = [(a, b) for a, b in selected.values() if b["new"] > a["new"]]
            row = dict(year=year, sample="both", minimum_new=floor, areas=len(selected),
                       up=len(rising), down=sum(n < 0 for n in moves), flat=moves.count(0),
                       pct_up=pct(len(rising), len(selected)), new_before=before, new_now=now,
                       net=now - before, pct_change=pct(now - before, before),
                       median_change_pct=round(median(rates), 3),
                       gains=sum(n for n in moves if n > 0), losses=sum(n for n in moves if n < 0),
                       up_all_months=sum(all(b[m] > a[m] for m in METRICS[:3])
                                         for a, b in selected.values()),
                       up_new_down_renew=sum(b["renew"] < a["renew"] for a, b in rising),
                       up_new_down_combined=sum(b["combined"] < a["combined"] for a, b in rising))
            for metric in METRICS:
                row["up_" + metric] = sum(b[metric] > a[metric] for a, b in selected.values())
            summary.append(row)
            if (year, floor) == (2026, 100):
                for code, (a, b) in selected.items():
                    net = b["new"] - a["new"]
                    item = dict(area_id=code, area=data.names[code], new_2025=a["new"],
                                new_2026=b["new"], net=net, pct_change=pct(net, a["new"]))
                    for field in ("renew", "combined", "new_09", "new_10", "new_11"):
                        item["delta_" + field] = b[field] - a[field]
                    for field in ("renew", "combined"):
                        item[field + "_2025"] = a[field]
                        item[field + "_2026"] = b[field]
                    details.append(item)
    details.sort(key=lambda r: (-r["net"], r["area"], r["area_id"]))
    return {"district-breadth.csv": summary, "districts-100.csv": details}


def exclusions(group, counts):
    code, studio, area, amount = group
    peak = max(sum(counts[y, m] for m in AUTUMN) for y in (2025, 2026))
    for floor in (20, 50, 100, 250, 500):
        if peak >= floor:
            yield floor
    if code == "339":
        yield "Al Mararr"
        if not studio and area == 70 and amount in (40_000, 45_000):
            yield "two_pairs"


def repeated_values(data):
    baseline = Counter()
    cuts = defaultdict(Counter)
    for group, counts in data.groups.items():
        baseline.update(counts)
        for criterion in exclusions(group, counts):
            cuts[criterion].update(counts)
    rows = []
    for criterion in (0, 20, 50, 100, 250, 500, "two_pairs", "Al Mararr"):
        for period in ("09", "10", "11", "autumn"):
            months = AUTUMN if period == "autumn" else (int(period),)
            row = dict(exclude=criterion, period=period)
            for year in (2025, 2026):
                total = sum(baseline[year, m] for m in months)
                cut = sum(cuts[criterion][year, m] for m in months)
                row[f"excluded_{year}"] = cut
                row[f"remaining_{year}"] = total - cut
            row["change"] = row["remaining_2026"] - row["remaining_2025"]
            row["pct_change"] = pct(row["change"], row["remaining_2025"])
            rows.append(row)
    return {"repeated-values.csv": rows}


def write_tables(tables, directory):
    directory.mkdir(exist_ok=True, parents=True)
    for filename, rows in tables.items():
        with (directory / filename).open("x", encoding="utf-8", newline="") as f:
            newline = "\n" if filename.startswith("season") else "\r\n"
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator=newline)
            writer.writeheader()
            writer.writerows(rows)


def check(directory, reference, tables, releases):
    for name in tables:
        with (directory / name).open(encoding="utf-8", newline="") as f:
            actual = list(csv.reader(f))
        with (reference / name).open(encoding="utf-8-sig", newline="") as f:
            expected = list(csv.reader(f))
        if name == "seasonal-audit.csv":
            expected = expected[:1] + [row for row in expected[1:] if row[1] in releases]
        if len(actual) != len(expected):
            raise ValueError(f"{name}: different row counts")
        for i, (a, b) in enumerate(zip(actual, expected), 1):
            if a != b:
                raise ValueError(f"{name}: difference at line {i}")
        print(f"Verified {name}: {len(actual) - 1} rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, nargs="+",
                        help="One directory per release, including 29 December 2026")
    parser.add_argument("--output", type=Path, default=Path("seasonal-results"))
    parser.add_argument("--check", type=Path, help="Published aggregate CSV directory")
    args = parser.parse_args()
    if args.output.exists() and (not args.output.is_dir() or any(args.output.iterdir())):
        parser.error("Choose a new or empty output directory")
    archives = dict(archive(d) for d in args.archives)
    if LATEST not in archives or len(archives) != len(args.archives):
        parser.error("Supply 29 December and at most one directory per release date")
    monthly = {}
    for release, files in sorted(archives.items()):
        data = Counts()
        data.read(release, files)
        monthly[release] = data.months
    # The final scan is always the 29 December release.
    tables = seasons(monthly)
    tables.update(district_tables(data))
    tables.update(repeated_values(data))
    write_tables(tables, args.output)
    print(f"Seasonal audit covers {len(monthly)} of {len(RELEASES)} releases")
    if args.check:
        check(args.output, args.check, tables, monthly)


if __name__ == "__main__":
    main()
