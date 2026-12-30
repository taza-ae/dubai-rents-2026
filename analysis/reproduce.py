#!/usr/bin/env python3
"""Rebuild aggregate results for Dubai apartment leases. MIT · Taza Research."""
import argparse
import csv
import gzip
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import NamedTuple

from rental_index import IndexInput, index_tables
from tables import AUTUMN, TOP_AREAS, aggregate_tables

HEADERS = """contract_id contract_start_date contract_end_date contract_reg_type_en
property_usage_en ejari_bus_property_type_en no_of_prop ejari_property_type_en
ejari_property_sub_type_en annual_amount actual_area tenant_type_en area_id
area_name_en project_number project_name_ar contract_amount""".split()
BEDROOMS = {
    "Studio": 0, "1bed room+Hall": 1, "2 bed rooms+hall": 2,
    "2 bed rooms+hall+Maids Room": 2, "3 bed rooms+hall": 3, "4 bed rooms+hall": 4,
}


class Lease(NamedTuple):
    month: str
    kind: str
    project: str
    beds: int
    amount: int
    sqft: int


def parts(directory, prefix):
    """Reject mixed dates and gaps in the published part sequence."""
    paths = sorted(directory.glob(prefix + "_*.csv.gz"))
    labels = [re.fullmatch(prefix + r"_(.+)_(\d{4})\.csv\.gz", p.name) for p in paths]
    if not paths or not all(labels):
        raise ValueError(f"Expected {prefix}_DATE_TIME_0001.csv.gz and subsequent parts")
    if len({m[1] for m in labels}) != 1:
        raise ValueError(f"Use only one release of {prefix}")
    if [int(m[2]) for m in labels] != list(range(1, len(paths) + 1)):
        raise ValueError(f"Missing or duplicate part of {prefix}")
    if prefix == "rent_contracts" and labels[0][1].startswith("2026-12-29") and len(paths) != 11:
        raise ValueError("This release requires all 11 Rent Contracts parts")
    return paths


def projects(files):
    register = {}
    complete = Counter()
    for path in files:
        with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                key = row["project_number"].partition(".")[0]
                if not key or key in register:
                    raise ValueError("Missing or non-unique project number in Projects")
                end = row["completion_date"][:10] if row["project_status"] == "FINISHED" else ""
                register[key] = (row["area_id"], end, row["project_name"].strip())
                if end:
                    complete[end[:4], end[5:7]] += 1
    return register, complete


def in_scope(start, usage, unit, count, kind):
    return ("2019-01-01" <= start <= "2026-12-28" and usage == "Residential"
            and unit == "Unit" and count in ("", "1") and kind in ("Flat", "Studio"))


def amounts(annual, area):
    try:
        rent, sqm = float(annual), float(area)
    except ValueError:
        return None
    sqft = sqm * 10.7639
    if 8000 <= rent <= 3_000_000 and sqm >= 18 and 15 <= rent / sqft <= 700:
        return round(rent), round(sqft)
    return None


class Extract:
    """One scan. Retain only the statistics required downstream."""

    def __init__(self, register, complete):
        self.register = register
        self.complete = complete
        self.monthly = defaultdict(Counter)
        self.segment = defaultdict(Counter)
        self.geography = defaultdict(Counter)
        self.links = defaultdict(Counter)
        self.linked_projects = defaultdict(set)
        self.by_completion = Counter()
        self.completed_projects = defaultdict(set)
        self.sample = []
        self.series = IndexInput()
        self.values = defaultdict(Counter)

    def read(self, files):
        seen = set()
        before_screen = set()
        for number, path in enumerate(files, 1):
            print(f"Reading rent part {number}/{len(files)}", file=sys.stderr, flush=True)
            with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as stream:
                reader = csv.reader(stream)
                columns = next(reader)
                # Index columns once rather than building millions of dictionaries.
                (id_col, start_col, end_col, status, usage, unit, count, kind, subtype,
                 annual, area, tenant, district, name, project, project_ar, value) = (
                     columns.index(field) for field in HEADERS)
                for row in reader:
                    start = row[start_col][:10]
                    if not in_scope(start, row[usage], row[unit], row[count], row[kind]):
                        continue
                    month, year = start[:7], start[:4]
                    cid, category = row[id_col], row[status]
                    if not cid or category not in ("New", "Renew"):
                        raise ValueError("Missing contract ID or unrecognised registration type")
                    autumn = month[5:7] in AUTUMN
                    new = category == "New"
                    counts = self.monthly[month]
                    counts[category + "_rows"] += 1
                    if new and autumn and cid not in before_screen:
                        before_screen.add(cid)
                        self.segment[year]["before"] += 1
                    numbers = amounts(row[annual], row[area])
                    if numbers is None or cid in seen:
                        continue
                    seen.add(cid)
                    counts[category] += 1
                    rent, sqft = numbers
                    if new:
                        end = row[end_col][:10]
                        days = (date.fromisoformat(end)-date.fromisoformat(start)).days + 1 if end else 0
                        counts["new_365_366_days"] += days in (365, 366)
                        counts["new_person"] += row[tenant] == "Person"
                        counts["new_without_studios"] += row[kind] != "Studio" and "studio" not in row[subtype].lower()
                    if year >= "2024" and month[5:7] != "12":
                        self.add_value(start, row[end_col][:10], category, row[annual], row[value])
                    pn = row[project].partition(".")[0]
                    beds = 0 if row[kind] == "Studio" else BEDROOMS.get(row[subtype])
                    if year >= "2024" and pn and beds is not None:
                        self.series.add(start, new, (pn, beds), rent)
                        if autumn and year >= "2025":
                            self.sample.append(Lease(month, category, pn, beds, rent, sqft))
                    if autumn and new:
                        studio = row[kind] == "Studio" or "studio" in row[subtype].lower()
                        self.new_lease(start, row[end_col][:10], row[tenant], studio,
                                       row[district], row[name], pn, row[project_ar])

    def add_value(self, start, end, category, annual, contract):
        """Use original decimal text, before rounding for project and index statistics."""
        term = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1
        annual_amount = Decimal(annual)
        value = Decimal(contract) if contract else Decimal(0)
        windows = ("Jan-Nov", "Sep-Nov") if start[5:7] in AUTUMN else ("Jan-Nov",)
        terms = ("all", "365-366") if term in (365, 366) else ("all",)
        for period in windows:
            for length in terms:
                for kind in (category, "combined"):
                    cell = self.values[start[:4], period, length, kind]
                    cell["contracts"] += 1
                    cell["annual_rent_aed"] += annual_amount
                    cell["contract_value_aed"] += value
                    cell["missing_value"] += not contract

    def new_lease(self, start, end, tenant, studio, area, name, pn, title):
        year = start[:4]
        stats = self.segment[year]
        days = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1 if end else 0
        stats["person"] += tenant == "Person"
        stats["studio"] += studio
        stats["year"] += days in (365, 366)
        stats["year_flat"] += days in (365, 366) and not studio
        stats["band"] += 330 <= days <= 400
        self.geography[year][area] += 1
        if name in TOP_AREAS:
            stats[name] += 1
        if year < "2024":
            return
        links = self.links[year]
        links["has_project_number"] += bool(pn)
        record = self.register.get(pn)
        if record is None or area != record[0]:
            return
        _, completion, project_name = record
        links["linked_project_and_area"] += 1
        if completion and completion <= start:
            links["complete_by_start"] += 1
        if completion[:4] == year and completion <= start:
            key = (year, completion[5:7])
            self.by_completion[key] += 1
            self.completed_projects[key].add(pn)
            links["linked_to_project_completed_that_year_by_start_date"] += 1
            self.linked_projects[year].add(pn)
            links["exact_arabic_name_also_matches"] += bool(project_name) and title.strip() == project_name


def write_tables(output, tables):
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (output / name).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


def compare(actual, reference):
    """Check shared results by row and column, ignoring formatting of numeric data."""
    for name, rows in actual.items():
        with (reference / name).open(encoding="utf-8-sig", newline="") as f:
            expected = list(csv.DictReader(f))
        if name == "comparisons.csv":
            expected = [x for x in expected if x["series"] in ("new", "renew")]
        if len(expected) != len(rows):
            raise ValueError(f"{name}: row count mismatch")
        for i, (a, b) in enumerate(zip(rows, expected), 2):
            for key, value in a.items():
                if str(value) != b[key]:
                    try:
                        equal = Decimal(str(value)) == Decimal(b[key])
                    except (InvalidOperation, ValueError):
                        equal = False
                    if not equal:
                        raise ValueError(f"{name}, line {i}: mismatch in {key}")
        print(f"Verified {name}: {len(rows)} rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, help="Directory of original .csv.gz parts")
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--check", type=Path, help="Directory with published CSV tables")
    args = parser.parse_args()
    if args.output.exists() and (not args.output.is_dir() or any(args.output.iterdir())):
        parser.error("Choose a new or empty output directory")
    csv.field_size_limit(10_000_000)
    data = Extract(*projects(parts(args.archives, "projects")))
    data.read(parts(args.archives, "rent_contracts"))
    tables = aggregate_tables(data)
    tables.update(index_tables(data.series))
    write_tables(args.output, tables)
    if args.check:
        compare(tables, args.check)


if __name__ == "__main__":
    main()
