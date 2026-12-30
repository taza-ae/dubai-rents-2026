"""Offline examples of the historical frequency and geographical checks."""
from collections import Counter
import unittest
from autumn_checks import summary

class AutumnChecks(unittest.TestCase):
    def setUp(self):
        self.group = ('1', False, 70, 45000)
        self.data = Counter({(('2', False, 60, 55000), y, 9):1 for y in range(2019, 2027)})
        self.data[self.group,2025,9] = 3
        self.data[self.group,2026,9] = 7
        self.data[self.group,2021,10] = 19
        self.data[self.group,2021,11] = 1

    def count(self, last, rule):
        return next(row for row in summary(self.data,'example',last) if row['sample']==rule)

    def test_any_year_excludes_group_from_all_years(self):
        r = self.count(11, 'below_20')
        self.assertEqual((r['2021'], r['2025'], r['2026'], r['change']), (1,1,1,0))

    def test_no_look_ahead_for_shorter_period(self):
        r = self.count(10, 'below_20')
        self.assertEqual((r['2021'],r['2026'],r['previous_high'],r['above_previous_high']), (20,8,20,-12))

    def test_equal_terms_in_different_areas_or_property_classes(self):
        self.data[('1',True,70,45000),2026,9] = 10
        self.data[('3',False,70,45000),2026,9] = 12
        self.assertEqual(self.count(11, 'below_20')['2026'], 23)

    def test_fixed_geography(self):
        self.data[('339',True,70,45000),2026,9] = 10
        self.data[('526',True,70,45000),2026,9] = 20
        self.assertEqual(self.count(11, 'outside_339')['2026'], 28)
        self.assertEqual(self.count(11, 'outside_four')['2026'], 8)
