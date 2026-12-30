#!/usr/bin/env python3
"""Check nominal apartment contract amounts in the 29 December 2026 DLD release."""
import argparse
import csv
import gzip
from collections import defaultdict
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

KEYS = """contract_id contract_start_date contract_end_date contract_reg_type_en
property_usage_en ejari_bus_property_type_en no_of_prop ejari_property_type_en
annual_amount actual_area contract_amount""".split()
TERMS = ("<365", "365-366", ">366")
WINDOWS = ("Jan-Nov", "Sep-Nov")
KINDS = ("New", "Renew")


def scan(folder):
    expected = [folder / f"rent_contracts_2026-12-29_15-14-04_{i:04}.csv.gz"
                for i in range(1, 12)]
    if sorted(folder.glob("rent_contracts_*.csv.gz")) != expected:
        raise ValueError("Use all 11 rent contract parts from the specified release only")
    seen = set()
    bins = defaultdict(lambda: [0, D(0), D(0)])
    for path in expected:
        with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as src:
            reader = csv.reader(src)
            header = next(reader)
            cid, begin, end, reg, usage, unit, count, kind, amount, area, face = [
                header.index(name) for name in KEYS]
            for row in reader:
                start = row[begin][:10]
                if not ("2019-01-01" <= start <= "2026-12-28"
                        and row[usage] == "Residential" and row[unit] == "Unit"
                        and row[count] in ("", "1") and row[kind] in ("Studio", "Flat")):
                    continue
                if not row[cid] or row[reg] not in KINDS:
                    raise ValueError("Unexpected contract key or registration type")
                try:
                    rent, sqm = float(row[amount]), float(row[area])
                except ValueError:
                    continue
                if not (8000 <= rent <= 3_000_000 and sqm >= 18
                        and 15 <= rent / (sqm * 10.7639) <= 700):
                    continue
                if row[cid] in seen:
                    continue
                seen.add(row[cid])
                # The first eligible occurrence wins even outside the comparison windows.
                if start < "2025" or start[5:7] == "12":
                    continue
                days = (date.fromisoformat(row[end][:10]) - date.fromisoformat(start)).days + 1
                if days < 1 or not row[face]:
                    raise ValueError("Missing contract value or invalid term")
                term = TERMS[0 if days < 365 else 1 if days <= 366 else 2]
                group = bins[int(start[:4]), int(start[5:7]), term, row[reg]]
                group[0] += 1
                group[1] += D(row[face])
                group[2] += D(row[amount])
        print(f"Read part {expected.index(path)+1}/11", flush=True)
    return bins


def totals(bins, year, period, days, kind):
    cells = [val for (y, m, t, k), val in bins.items()
             if y == year and (period == "Jan-Nov" or m >= 9)
             and (days == "all" or days == t) and (kind == "combined" or kind == k)]
    return tuple(map(sum, zip(*cells)))


def money(value):
    return D(value).quantize(D("0.01"), rounding=ROUND_HALF_UP)


def growth(a, b):
    return ((D(b) / a - 1) * 100).quantize(D("0.0001"), rounding=ROUND_HALF_UP)


def split_effects(n0, v0, n1, v1):
    """Symmetric two-factor decomposition shares the interaction equally."""
    p0, p1 = v0 / n0, v1 / n1
    number = (n1 - n0) * (p0 + p1) / 2
    mean = (p1 - p0) * (n0 + n1) / 2
    if abs(number + mean - (v1 - v0)) > D("0.00001"):
        raise ArithmeticError("Decomposition failed")
    return money(number), money(v1 - v0 - money(number))


def results(bins):
    rows = []
    for window in WINDOWS:
        for term in ("all", *TERMS):
            for kind in ("combined", *KINDS):
                row = dict(period=window, term_days=term, type=kind)
                x = totals(bins, 2025, window, term, kind)
                y = totals(bins, 2026, window, term, kind)
                for yr, (n, v, a) in ((2025, x), (2026, y)):
                    row[f"n_{yr}"] = n
                    for key, value in (("face", v), ("annual", a)):
                        if value != money(value):
                            raise ValueError("Amount cannot be reported at fils precision")
                        row[f"{key}_aed_{yr}"] = money(value)
                        row[f"mean_{key}_aed_{yr}"] = money(value/n)
                row["n_change_pct"] = growth(x[0], y[0])
                for j, key in ((1, "face"), (2, "annual")):
                    row[f"{key}_change_pct"] = growth(x[j], y[j])
                    row[f"mean_{key}_change_pct"] = growth(x[j]/x[0], y[j]/y[0])
                    row[f"{key}_change_aed"] = money(y[j] - x[j])
                    number, mean = split_effects(x[0], x[j], y[0], y[j])
                    row[f"{key}_count_effect_aed"] = number
                    row[f"{key}_mean_effect_aed"] = mean
                rows.append(row)
    return rows


def check(rows, reference):
    with reference.open(encoding="utf-8-sig", newline="") as src:
        table = {(r["year"], r["period"], r["term_days"], r["type"]): r
                 for r in csv.DictReader(src) if r["year"] in ("2025", "2026")}
    for r in rows:
        if r["term_days"] not in ("all", "365-366"):
            continue
        for yr in ("2025", "2026"):
            ref = table.pop((yr, r["period"], r["term_days"], r["type"]))
            if (int(ref["contracts"]), D(ref["contract_value_aed"]), D(ref["annual_rent_aed"]),
                int(ref["missing_value"])) != (r[f"n_{yr}"], r[f"face_aed_{yr}"],
                                                r[f"annual_aed_{yr}"], 0):
                raise ValueError("Reference mismatch")
    if table:
        raise ValueError("Unexpected reference rows")
    print("Verified 24 reference cells for counts, face values, annual amounts and missing values.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path)
    parser.add_argument("--check", type=Path, help="Optional contract-values.csv to reconcile")
    parser.add_argument("--output", type=Path, default=Path("lease-values.csv"))
    args = parser.parse_args()
    csv.field_size_limit(10_000_000)
    data = results(scan(args.archives))
    if args.check:
        check(data, args.check)
    with args.output.open("x", encoding="utf-8", newline="") as dst:
        writer = csv.DictWriter(dst, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
