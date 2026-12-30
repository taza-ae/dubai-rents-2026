"""Offline boundary tests for the supplementary calculations and release checks."""
import tempfile
import unittest
from pathlib import Path
from compare_release import compare, equal
from reproduce import Extract
from context_tables import summary, taxi_data
from matched_checks import qualify, moving, group, statistics, by_size


class ReleaseTests(unittest.TestCase):
    def test_no_personal_data_required_for_summary(self):
        raw = [dict(snapshot=day, month='2026-'+month, type=kind, count=10)
               for day in ['2026-11-23', '2026-12-22']
               for month in ['09', '10', '11'] for kind in ['New', 'Renew']]
        result = list(summary(raw))
        self.assertEqual([r['november_calendar_ended'] for r in result], ['no', 'yes'])
        self.assertEqual([r['all_autumn'] for r in result], [60, 60])

    def test_identical_taxi_row_counts_once(self):
        rows = [dict(report_date='2025-04-30', fleet_name=str(i), fleet_size=11, trips_num=100)
                for i in range(5)]
        self.assertEqual(dict(taxi_data(rows+rows))['2025-04'],
                         (500, '2025-04-30', 55, 'identical_rows_deduplicated'))
        with self.assertRaises(ValueError):
            list(taxi_data(rows+[dict(rows[0], trips_num=99)]))

    def test_incomplete_taxi_reports_raise(self):
        with self.assertRaises(ValueError):
            list(taxi_data([dict(report_date='2025-04-30', fleet_name='A', fleet_size=11, trips_num=99)]))

    def test_name_is_optional_for_project_and_area_join(self):
        data = Extract({'101': ('5', '2026-08-01', '')}, {})
        data.new_lease('2026-09-01', '2027-08-31', 'Person', False, '5', '', '101', '')
        result = data.links['2026']
        self.assertEqual(result['linked_project_and_area'], 1)
        self.assertEqual(result['linked_to_project_completed_that_year_by_start_date'], 1)
        self.assertEqual(result['exact_arabic_name_also_matches'], 0)

    def test_unexpected_november_revision(self):
        rows = [dict(report_date=day, fleet_name=str(i), fleet_size=11, trips_num=100)
                for day in ('2026-10-31','2026-11-30') for i in range(5)]
        self.assertEqual(list(dict(taxi_data(rows))), ['2026-10'])
        rows[-1]['trips_num'] = 101
        with self.assertRaises(ValueError):
            list(taxi_data(rows))

    def test_tie_does_not_cover_more_than_the_bill(self):
        rows = list(moving([('p', 0, [-5000, -5001], [True, True])], {}))
        self.assertEqual([r['over_5000'] for r in rows], [0, 1])
        self.assertEqual([r['equal_5000'] for r in rows], [1, 0])

    def test_size_tolerance_includes_exact_boundary(self):
        def sample(n):
            return [[(50000, n)], [(51000, 1000)]] * 2
        records = {('p', '1'): sample(1000), ('q','1'): sample(1050),
                   ('r','1'): sample(950), ('s','1'): sample(1051)}
        sizes = list(by_size(list(statistics(records))))
        self.assertEqual([x['groups'] for x in sizes if x['max_size_difference_pct']==5.0], [3,3])

    def test_both_years_must_qualify(self):
        groups = {'one':[[1]*5]*4, 'two':[[1]*5]*3+[[1]*4]}
        self.assertEqual(set(qualify(groups, 5)), {'one'})

    def test_annual_term_includes_end_date(self):
        records = [(str(y)+'-09-01', new, 'p', '1', 20000, 400, str(y+1)+'-08-31', True)
                   for y in (2025,2026) for new in (True,False)]*5
        full, scenarios = group(records)
        self.assertEqual(len(full), 1)
        self.assertEqual(len(scenarios['365-366 days Person Sep-Oct min 5']), 1)
        self.assertFalse(scenarios['minimum 10'])

    def test_change_is_not_rounding(self):
        self.assertTrue(equal('100.0', '100'))
        self.assertFalse(equal('100.001', '100'))
        self.assertFalse(equal('', '0'))
        self.assertFalse(equal('renewal', 'new'))

    def test_compare_rejects_changed_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder)/'a.csv', Path(folder)/'b.csv'
            a.write_text('a,b\n1,2\n',encoding='utf-8')
            b.write_text('b,a\n2,1\n',encoding='utf-8')
            with self.assertRaises(ValueError):
                compare(a,b)


if __name__ == '__main__':
    unittest.main()
