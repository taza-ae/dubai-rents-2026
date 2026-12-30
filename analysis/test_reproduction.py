"""Offline checks using only synthetic values. MIT · Taza Research."""
import csv
import gzip
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from rental_index import fit
from reproduce import HEADERS, Extract, Lease, amounts, compare, in_scope
from tables import match, summary


class ReproductionTests(unittest.TestCase):
    def test_exact_contract_sums_and_periods(self):
        data = Extract({}, {})
        for _ in range(3):
            data.add_value("2024-09-01", "2025-08-31", "New", "10000.10", "9980.07")
        data.add_value("2024-03-01", "2024-06-30", "Renew", "8000.22", "2700.33")
        annual = data.values["2024", "Jan-Nov", "all", "combined"]
        self.assertEqual(annual["contracts"], 4)
        self.assertEqual(annual["annual_rent_aed"], Decimal("38000.52"))
        self.assertEqual(annual["contract_value_aed"], Decimal("32640.54"))
        autumn = data.values["2024", "Sep-Nov", "365-366", "New"]
        self.assertEqual(autumn["contract_value_aed"], Decimal("29940.21"))
        self.assertEqual(autumn["missing_value"], 0)
        self.assertEqual(autumn, data.values["2024", "Jan-Nov", "365-366", "combined"])
        self.assertNotIn(("2024", "Sep-Nov", "all", "Renew"), data.values)

    def test_missing_amount_and_inclusive_leap_year(self):
        data = Extract({}, {})
        data.add_value("2024-01-01", "2024-12-31", "Renew", "10000.50", "")
        annual = data.values["2024", "Jan-Nov", "365-366", "combined"]
        self.assertEqual(annual["contracts"], 1)
        self.assertEqual(annual["missing_value"], 1)
        self.assertEqual(annual["contract_value_aed"], Decimal(0))
        self.assertEqual(annual["annual_rent_aed"], Decimal("10000.50"))

    def test_one_fils_difference_fails_validation(self):
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "amount.csv"
            file.write_text("value\n36702690408.00\n", encoding="utf-8")
            table = {"amount.csv": [{"value": Decimal("36702690408.01")}]}
            with self.assertRaisesRegex(ValueError, "mismatch in value"):
                compare(table, Path(tmp))

    def test_duplicate_contract_across_files(self):
        data = Extract({}, {})
        with TemporaryDirectory() as tmp:
            paths = [Path(tmp) / f"part{i}.csv.gz" for i in (1, 2)]
            row = ["example", "2026-09-01", "2027-08-31", "New", "Residential",
                   "Unit", "1", "Flat", "1bed room+Hall", "90000.51", "83",
                   "Person", "", "", "", "", "90000.51"]
            for path in paths:
                with gzip.open(path, "wt", newline="", encoding="utf-8") as f:
                    csv.writer(f).writerows([HEADERS, row])
            data.read(paths)
        self.assertEqual(data.monthly["2026-09"]["New_rows"], 2)
        self.assertEqual(data.monthly["2026-09"]["New"], 1)
        amount = data.values["2026", "Sep-Nov", "all", "combined"]["contract_value_aed"]
        self.assertEqual(amount, Decimal("90000.51"))

    def test_eligibility_boundaries(self):
        self.assertTrue(in_scope("2024-01-01", "Residential", "Unit", "", "Studio"))
        self.assertFalse(in_scope("2024-01-01", "Residential", "Unit", "2", "Flat"))
        self.assertEqual(amounts("8000", "18"), (8000, 194))
        self.assertIsNone(amounts("7999", "18"))
        self.assertIsNone(amounts("10000", "17.99"))

    def test_pairs_require_four_cells(self):
        sample = []
        for year, rent in (("2025", 90000), ("2026", 81000)):
            for kind, amount in (("New", rent), ("Renew", 84000)):
                sample.extend([Lease(year + "-09", kind, "example", 1, amount, 700)] * 5)
        pairs = [pair for n, pair in match(sample) if n >= 5]
        result = summary(pairs)
        self.assertEqual((result["gap25"], result["gap26"]), (6000, -3000))
        self.assertEqual(result["flipped_down"], 1)
        self.assertFalse(match(sample[:-5]))

    def test_month_effects_omit_single_month_groups(self):
        cells = {"a": {0: (1, 2), 1: (1, 4)}, "b": {0: (1, 8), 1: (1, 10)},
                 "c": {1: (2, 7)}}
        effects, sizes = fit(cells, 2)
        self.assertEqual(effects, [0, 2])
        self.assertEqual(sizes, [2, 2])


if __name__ == "__main__":
    unittest.main()
