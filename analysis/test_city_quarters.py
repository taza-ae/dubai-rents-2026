import unittest
from decimal import Decimal
from city_quarters import quarter, change
from economic_output import values, INDICATORS

class CityQuarterTests(unittest.TestCase):
    def test_period_boundaries(self):
        rows=[dict(month=f'2026-{i:02}',x=i) for i in range(1,13)]
        self.assertEqual(quarter(rows,'x',2026,2),15)
        self.assertEqual(quarter(rows,'x',2026,3),24)
        with self.assertRaises(ValueError):
            quarter(rows+[rows[5]],'x',2026,2)
        with self.assertRaises(ValueError):
            quarter(rows[:8],'x',2026,3)

    def test_sign_and_base(self):
        self.assertEqual(change(116741,112272),Decimal('-3.8281'))
        self.assertEqual(change(139386,145768),Decimal('4.5787'))

    def test_aggregate_repetitions(self):
        rows=[dict(Year=y,Quarter_Number=q,Title=t,Value=100 if y==2025 else 101)
              for t in INDICATORS for y in (2025,2026) for q in (1,2)]
        self.assertEqual(list(values(rows)),list(values(rows*2)))
        self.assertEqual(list(values(rows))[0][-1],Decimal('1.0'))
        with self.assertRaises(ValueError):
            list(values(rows+[dict(rows[0],Value=99)]))
