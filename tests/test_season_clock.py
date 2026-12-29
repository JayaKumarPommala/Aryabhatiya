import json
from fractions import Fraction as F
from unittest import TestCase
from unittest.mock import patch
from pathlib import Path

from season_clock_audit import Clock, ROOT, native, run, seasonal, units, source_check, source_counts
from combined_audit import digest

def noop(*args,**kwargs): pass

class SeasonClockTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/season_clock.json').read_text())

    def test_source_and_freeze(self):
        self.assertEqual(source_check(),self.d['source'])
        self.assertEqual(digest(),self.d['frozen_sha256'])
        self.assertFalse(self.d['observational_initialization'])
        self.assertFalse(self.d['observer_locations'])

    def test_boundaries_and_exact_units(self):
        for a,s,n in [(270,'Śiśira','Uttarāyaṇa'),(330,'Vasanta','Uttarāyaṇa'),
           (30,'Grīṣma','Uttarāyaṇa'),(90,'Varṣā','Dakṣiṇāyana'),(150,'Śarad','Dakṣiṇāyana'),(210,'Hemanta','Dakṣiṇāyana')]:
            self.assertEqual(seasonal(a)['rtu'],s)
            self.assertEqual(seasonal(a)['ayana'],n)
        self.assertEqual(len(self.d['boundaries']),36)
        clock=Clock(source_counts())
        for day in [0,1,F(17,123),F(-123,11),F(1872000,1)]:
            self.assertTrue(units(clock,day)['closure_exact'])

    def test_reference_free_native(self):
        clock=Clock(source_counts())
        with patch.object(Path,'read_text',side_effect=AssertionError('reference read during forward')):
            p=native(clock,noop)
        self.assertEqual(sum(map(len,p['phases'].values())),148)
        self.assertEqual(len(p['historical']),29)

    def test_groups_and_holdout(self):
        self.assertEqual(self.d['combined_summary']['early'],148)
        self.assertEqual(self.d['holdout_summary']['early'],50)
        for x in self.d['combined_groups']['ayana'].values():
            self.assertEqual(x['early'],74)
        self.assertEqual(len(self.d['holdout_extras']),2)
        self.assertEqual([r['expected'] for r in self.d['holdout_events']],['penumbral','partial','penumbral','partial'])
        for p in self.d['pairs']+self.d['holdout_pairs']:
            self.assertEqual(p['lunations'],6)
            self.assertTrue(p['opposite_ayana'])
        for x in self.d['year_transfers']:
            self.assertGreater(x['first_gap_arcmin'],0)
            self.assertLess(x['second_gap_arcmin'],0)

    def test_historical_residual(self):
        w=self.d['historical_windows']
        self.assertAlmostEqual(w[0]['mean_elongation_deg'],-9.00042622666,places=8)
        self.assertAlmostEqual(w[-1]['mean_elongation_deg'],1.86872398291,places=8)
        self.assertTrue(self.d['timing']['all_recent_mean_proxy_positive'])
        self.assertLess(self.d['timing']['max_angular_closure_deg'],1e-10)
        self.assertLess(max(r['max_closure_deg'] for r in w),1e-10)

    def test_replay(self):
        self.assertEqual(run(noop),self.d)
