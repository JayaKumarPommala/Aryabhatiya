import json
from fractions import Fraction as F
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from combined_audit import digest
from pratyabda_audit import AnnualClock, Clock, MB_RATIOS, MB_SOLAR, ROOT, native, run, source_check, source_counts

def noop(*args,**kwargs): pass

class PratyabdaTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/pratyabda.json').read_text())
        cls.counts=source_counts()

    def test_source_freeze(self):
        self.assertEqual(source_check(),self.d['source'])
        self.assertEqual(digest(),self.d['frozen_sha256'])
        self.assertFalse(self.d['reference_used_before_predictions'])
        self.assertFalse(self.d['observational_initialization'])
        self.assertFalse(self.d['observer_locations'])

    def test_exact_mixed_fractions(self):
        c=AnnualClock(self.counts)
        for k,n in c.tracks.items():
            self.assertEqual(MB_RATIOS[k],F(n,c.s))
        self.assertEqual(MB_SOLAR-c.solar_ratio,F(4177,13254507000))

    def test_annual_boundary_and_borrow(self):
        c=AnnualClock(self.counts)
        self.assertEqual(c.annual(3600)['correction'],F(89,4))
        self.assertEqual(c.annual(19)['correction'],F(-49,576))
        self.assertTrue(c.annual(41)['omitted_pratipad'])
        self.assertEqual([r['year'] for r in self.d['annual']['shortcut64_errors']],[813,2764])
        for y in (813,2764):
            a=c.annual(y)
            self.assertEqual(a['correction64']-a['correction'],1)
        self.assertEqual(self.d['annual']['track_closure_checks'],41040)
        self.assertEqual(self.d['annual']['signed_add_years'],87)
        self.assertEqual(self.d['annual']['omitted_mean_pratipad_years'],81)

    def test_fractional_clock_without_reference(self):
        c=AnnualClock(self.counts);b=Clock(self.counts)
        with patch.object(Path,'read_text',side_effect=AssertionError('no data reads')):
            for y in (0,1,19,41,813,2764,3600,5127):
                a=c.annual(y)
                for t in (a['caitra_dawn']-F(1,3),a['caitra_dawn'],a['solar_return'],a['caitra_dawn']+F(61,11)):
                    self.assertEqual(c.solar_total(t),t*c.solar_ratio)
                    for n in c.tracks.values():
                        self.assertEqual(c.angle(t,n),b.angle(t,n))

    def test_all_predictions_without_reference(self):
        clocks=dict(baseline=Clock(self.counts),exact=AnnualClock(self.counts),mb31=AnnualClock(self.counts,True))
        with patch.object(Path,'read_text',side_effect=AssertionError('reference opened during prediction')):
            rows=native(clocks,noop)
        self.assertEqual(sum(map(len,rows.values())),148)
        self.assertTrue(all(r['profiles']['baseline']==r['profiles']['exact'] for period in rows.values() for r in period))

    def test_exact_phase_replay(self):
        d=self.d
        self.assertEqual(d['summary']['exact_changed_classes'],0)
        self.assertEqual(d['summary']['exact_changed_phase_times'],0)
        self.assertEqual(d['summary']['shortcut_changed_classes'],0)
        self.assertLess(d['summary']['max_shortcut_shift_s'],10)
        self.assertEqual(d['summaries']['all']['exact']['early'],148)
        self.assertEqual(d['summaries']['all']['exact']['matches'],120)
        r=d['summaries']['recent']['exact']
        self.assertEqual((r['miss'],r['extra'],r['wrong_type']),(4,2,4))

    def test_replay(self):
        self.assertEqual(run(noop),self.d)
