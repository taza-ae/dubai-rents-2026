"""Synthetic contract examples for the project distribution comparison."""
from unittest import TestCase

from one_bedroom import REFERENCES, reweight


class ProjectComparisons(TestCase):
    def setUp(self):
        self.groups = [[[(60, 1)]*a, [(65, 1)]*b, [(60, 1)]*a, [(65, 1)]*b]
                       for a,b in [(1,4),(4,1)]]
        self.groups[1] = [[(v+40, s) for v,s in c] for c in self.groups[1]]

    def test_pooling_and_years(self):
        for ref in ('all','equal','2025','2026'):
            self.assertEqual([reweight(self.groups,i,REFERENCES[ref]) for i in (2,3)], [80,85])

    def test_type_weights(self):
        for ref in ('2025 new','2026 new'):
            self.assertEqual([reweight(self.groups,i,REFERENCES[ref]) for i in (2,3)], [100,105])
        for ref in ('2025 renew','2026 renew'):
            self.assertEqual([reweight(self.groups,i,REFERENCES[ref]) for i in (2,3)], [60,65])
