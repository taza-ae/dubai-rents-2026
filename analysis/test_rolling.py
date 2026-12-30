"""Check period definitions and the limits of the six-month record."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from rolling import rolling


class RollingChecks(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dest = Path(folder.name)/'result.csv'
        self.data = Path(__file__).resolve().parents[1]/'data'
        with (self.data/'monthly.csv').open(encoding='utf-8-sig', newline='') as stream:
            self.months = list(csv.DictReader(stream))

    def make_input(self):
        src = self.dest.parent/'input.csv'
        with src.open('w', encoding='utf-8', newline='') as f:
            out = csv.DictWriter(f,fieldnames=list(self.months[0]))
            out.writeheader()
            out.writerows(self.months)
        return src

    def test_each_window(self):
        windows = rolling(self.make_input(), self.dest)
        self.assertEqual(len(windows), 90)
        self.assertEqual(self.dest.read_bytes(), (self.data/'six-month.csv').read_bytes())
        for i, w in enumerate(windows):
            self.assertEqual(w['start_month'], self.months[i]['month'])
            self.assertEqual(w['end_month'], self.months[i+5]['month'])
            self.assertEqual(w['all'], w['new']+w['renewals'])
            if i:
                for field in list(w)[2:]:
                    self.assertEqual(w[field]-windows[i-1][field],
                                     int(self.months[i+5][field])-int(self.months[i-1][field]))

    def test_peak_and_sensitivity(self):
        w = rolling(self.make_input(), self.dest)
        self.assertEqual([w[-1][k] for k in ['new','renewals','all']], [126570,154450,281020])
        self.assertEqual([w[-13][k] for k in ['new','renewals','all']], [110927,166620,277547])
        best = max(w[:-1], key=lambda x: x['new'])
        self.assertEqual((best['new'], best['start_month'], best['end_month']),
                         (123139, '2021-09', '2022-02'))
        for field in ('new','new_365_366_days'):
            self.assertGreater(w[-1][field], max(t[field] for t in w[:-1]))
        for field in ('all','new_person','new_rows_before_screen','new_without_studios'):
            self.assertLess(w[-1][field], max(t[field] for t in w[:-1]))

    def test_season_and_rank(self):
        periods = rolling(self.make_input(), self.dest)
        same = [r for r in periods if r['start_month'].endswith('-06')]
        self.assertEqual(len(same), 8)
        def rank(records, field):
            return 1 + sum(row[field] > records[-1][field] for row in records)
        checks = {'new': (126570, 1, 1), 'new_person': (90894, 2, 1),
                  'new_365_366_days': (114372, 1, 1), 'new_without_studios': (95969, 2, 1),
                  'new_rows_before_screen': (129275, 3, 1), 'renewals': (154450, 27, 3),
                  'all': (281020, 5, 1)}
        for field, expected in checks.items():
            self.assertEqual((periods[-1][field], rank(periods, field), rank(same, field)), expected)

    def test_duplicate_month(self):
        self.months[9]['month'] = self.months[8]['month']
        with self.assertRaises(ValueError):
            rolling(self.make_input(), self.dest)

    def test_bad_total(self):
        self.months[6]['all'] = '0'
        with self.assertRaises(ValueError):
            rolling(self.make_input(), self.dest)
