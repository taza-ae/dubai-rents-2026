"""Small offline checks for seasonal.py. No real contract records required."""
import csv
import gzip
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import seasonal as s


class SeasonalTests(unittest.TestCase):
    def test_screen(self):
        for amount, area in [(8000, 18), (3_000_000, 500), (16145.85, 100),
                             (753473, 100)]:
            self.assertTrue(s.qualifies(amount, area))
        for amount, area in [(7999, 18), (3_000_001, 500), (8000, 17.999),
                             (14.99 * 100 * 10.7639, 100), (700.01 * 100 * 10.7639, 100)]:
            self.assertFalse(s.qualifies(amount, area))

    def test_dates(self):
        for year in (2024, 2025):
            start = f"{year}-01-01"
            self.assertTrue(s.annual_term(start, f"{year}-12-31"))
            self.assertFalse(s.annual_term(start, f"{year}-12-29"))
            self.assertFalse(s.annual_term(start, f"{year+1}-01-02"))
        self.assertFalse(s.annual_term("2025-01-01", ""))

    def test_eligible_districts(self):
        data = s.Counts()
        for code, left, right in [("a", 100, 100), ("b", 99, 101), ("c", 102, 99)]:
            data.names[code] = code
            data.areas[2025, code]["new"] = left
            data.areas[2026, code]["new"] = right
        result = s.district_tables(data)
        self.assertEqual([r["area_id"] for r in result["districts-100.csv"]], ["a"])
        self.assertEqual(result["district-breadth.csv"][-1]["flat"], 1)

    def test_exclusion_boundary(self):
        key = ("339", False, 70, 40_000)
        for floor in (20, 50, 100, 250, 500):
            counts = Counter({(2026, 10): floor - 1, (2025, 9): 1})
            self.assertNotIn(floor, s.exclusions(key, counts))
            counts[2026, 11] += 1
            self.assertIn(floor, s.exclusions(key, counts))
        self.assertIn("two_pairs", s.exclusions(key, counts))
        for other in [("339", True, 70, 40_000), ("339", False, 70.01, 40_000),
                      ("339", False, 70, 40_001), ("338", False, 70, 40_000)]:
            self.assertNotIn("two_pairs", s.exclusions(other, counts))

    def test_exclude_from_both_years(self):
        data = s.Counts()
        for year in (2025, 2026):
            for month in s.AUTUMN:
                data.groups["1", True, 30, 20_000][year, month] = 1
        data.groups["2", False, 70, 20_000].update({(2025, 9): 20, (2026, 10): 2})
        rows = s.repeated_values(data)["repeated-values.csv"]
        row = next(r for r in rows if r["exclude"] == 20 and r["period"] == "autumn")
        self.assertEqual((row["excluded_2025"], row["excluded_2026"]), (20, 2))
        self.assertEqual(row["change"], 0)

    def test_files_and_deduplication(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            prefix = f"rent_contracts_{s.LATEST}_{s.RELEASES[s.LATEST]}_"
            with self.assertRaises(ValueError):
                s.archive(root)
            for i in range(1, 12):
                with gzip.open(root / f"{prefix}{i:04d}.csv.gz", "wt", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(s.FIELDS)
                    if i not in (1, 11):
                        continue

                    def record(key, start, reg="New", amount=40_000, subtype=""):
                        writer.writerow([start, reg, "Residential", "Unit", "", "Flat", amount,
                                         70, key, "2027-08-31", subtype, "Person", "1", "Area"])

                    record("A", "2026-08-31", amount=7000)
                    record("A", "2026-09-01", subtype="STuDio")
                    record("A", "2026-10-01")
                    record("B", "2026-11-30", "Renew")
                    record("B", "2026-11-30")
                    record("C", "2026-12-01")
                    record("D", "2018-12-31")
                    record("E", "2019-01-01")
            data = s.Counts()
            data.read(*s.archive(root))
            self.assertEqual(data.months["all", 2019, 1], 1)
            self.assertEqual(data.months["annual", 2026, 9], 1)
            self.assertEqual(data.months["ex_studio", 2026, 9], 0)
            self.assertEqual(data.months["all", 2026, 11], 1)
            self.assertEqual(sum(n for (sample, y, m), n in data.months.items()
                                 if sample == "all"), 3)
            self.assertEqual(data.areas[2026, "1"]["renew"], 1)
            self.assertEqual(data.areas[2026, "1"]["new"], 1)
            (root / f"{prefix}0008.csv.gz").unlink()
            with self.assertRaises(ValueError):
                s.archive(root)


if __name__ == "__main__":
    unittest.main()
