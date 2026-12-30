import unittest
from revisions import by_month

class RevisionChecks(unittest.TestCase):
    def test_initial_is_not_a_change(self):
        self.assertEqual(by_month('initial',{'x':('2026-09','New')},{}),
                         [['initial','2026-09','New',1,'','','']])

    def test_new_removed_recoded_and_unchanged(self):
        a=('2026-09','New')
        b=('2026-10','Renew')
        before={'same':a,'recoded':a,'removed':b,'renewed':b}
        after={'same':a,'recoded':b,'added':a,'renewed':b}
        self.assertEqual(by_month('next',after,before),
                         [['next',*a,2,1,1,0],['next',*b,2,1,1,0]])

    def test_stable_series(self):
        contracts={'x':('2026-10','New'),'y':('2026-10','New')}
        self.assertEqual(by_month('next',contracts,contracts)[0][-4:],[2,0,0,0])

if __name__=='__main__':
    unittest.main()
