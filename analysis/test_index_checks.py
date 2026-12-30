"""Small release-independent examples for rent and unit indices."""
from decimal import Decimal
from math import expm1
from collections import defaultdict
import unittest

from official_indices import collapse, combine, TYPES
from rental_index import fit
from rent_checks import insert
from sale_checks import ROOMS

class IndexChecks(unittest.TestCase):
    def test_one_value_per_type(self):
        r={'Year':2026,'Month_Number':7,'Type':'Units - Renew','Value':'5.90'}
        self.assertEqual(collapse([r,r,dict(r,Type='Villas')]),{('2026-07',TYPES[1]):Decimal('5.9')})
        with self.assertRaises(ValueError):
            collapse([r,dict(r,Value='5.91')])

    def test_missing_source_series(self):
        with self.assertRaises(ValueError):
            list(combine({}, {}, {}, []))

    def test_whole_unit_and_per_foot_can_differ(self):
        annual,foot=defaultdict(dict),defaultdict(dict)
        for i,(rent,size) in enumerate([(60000,600),(72000,800)]):
            insert(annual,('X',1),i,rent)
            insert(foot,('X',1),i,rent/size)
        self.assertAlmostEqual(expm1(fit(annual,2)[0][1]),.20)
        self.assertAlmostEqual(expm1(fit(foot,2)[0][1]),-.10)

    def test_sale_groups(self):
        self.assertEqual(ROOMS['Studio'],0)
        self.assertEqual(ROOMS['7 B/R'],ROOMS['5 B/R'])
        self.assertNotIn('Office',ROOMS)
