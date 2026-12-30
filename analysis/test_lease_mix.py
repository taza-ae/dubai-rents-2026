"""Offline method checks using invented values. MIT."""
import unittest
from collections import Counter
from statistics import median

from lease_mix import distribution, leave_one_out, middle, paired


def fixture():
    rent_lists = [
        [[3, 4, 5], [1, 2], [12, 16, 16], [11, 11]],
        [[6, 8], [5, 6, 10], [1, 5], [2, 8, 11, 15]],
        [[19, 20], [3, 4], [9, 10, 13], [7, 9, 12]],
        [[6, 7, 9, 10], [3, 5, 8], [1, 2], [3, 4]],
    ]
    keys = [('A', '0'), ('A', '1'), ('B', '0'), ('C', '1')]
    return {k: [[(x, 1) for x in cell] for cell in cells]
            for k, cells in zip(keys, rent_lists)}


def gap(groups, i, rule):
    def med(index):
        mass, _, total = distribution(groups, index, rule)
        return middle(mass, total)
    return med(i) - med(i+1)


class TestMix(unittest.TestCase):
    def test_midpoint(self):
        self.assertEqual(middle(Counter({2: 3, 8: 3}), 6), 5)
        self.assertEqual(middle(Counter({2: 10**28, 8: 10**28+1}), 2*10**28+1), 8)

    def test_aggregate_vs_pair(self):
        groups = fixture()
        result = paired(groups, 0)
        self.assertNotEqual(result['median_group_gap_aed'], gap(groups, 0, 'equal'))
        mass, _, total = distribution(groups, 0, 'observed')
        self.assertEqual(middle(mass, total), median(a for c in groups.values() for a, _ in c[0]))

    def test_leave_one_project_out(self):
        groups = fixture()
        for summary in leave_one_out(groups):
            results = []
            for p in ('A', 'B', 'C'):
                subset = {k: v for k, v in groups.items() if k[0] != p}
                results.append(gap(subset, (summary['year']-2025)*2, summary['mix']))
            self.assertEqual(summary['smallest_gap_aed'], min(results))
            self.assertEqual(summary['largest_gap_aed'], max(results))
            self.assertEqual(summary['zero'], results.count(0))
            self.assertEqual(summary['positive'], sum(x > 0 for x in results))


if __name__ == '__main__':
    unittest.main()
