from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from combined_audit import digest
from kali_state_audit import source_counts
from samskara_audit import MBClock, ROOT, PROFILES, kata, historical, native, compare, clock_map

def noop(*args,**kwargs): pass

class SamskaraTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/samskara.json').read_text())
        cls.counts=source_counts()

    def test_frozen_boundary(self):
        self.assertEqual(self.d['frozen_sha256'],digest())
        self.assertTrue(self.d['constants_unchanged'])
        for key in ('observer_locations','observational_initialization','historical_correction_applied','reference_used_before_predictions'):
            self.assertFalse(self.d[key])

    def test_katapayadi_and_historical_exact_arithmetic(self):
        self.assertEqual([kata(x) for x in ('v bh v','dh n','ś t','l y','m d','v l y','r g')],[444,9,65,13,85,134,32])
        h=historical(MBClock(self.counts),noop)
        self.assertEqual(h,self.d['historical'])
        self.assertEqual(h['elapsed_saka'],1343)
        self.assertEqual([r['rounded_matches'] for r in h['years']],[3,4])
        self.assertLess(h['years'][1]['max_abs_arcsec'],30)
        self.assertEqual([r['effective_delta_revolutions_per_yuga'] for r in h['rows']],['0','-288/17','-6500/67','-3575/48'])
        self.assertGreater(h['equivalent_days_spread'],170)

    def test_bhujantara_closure_and_roots(self):
        clock=MBClock(self.counts);x=1872224.;t,steps=clock_map(clock,x,'direct','repeat_civil',True)
        self.assertLess(abs(t-x-clock.state(t,'direct')['sun_manda']/360),1e-9)
        self.assertGreater(len(steps),1)
        self.assertEqual(len(self.d['clock_closure']),24)
        self.assertEqual(max(abs(x['closure_s']) for x in self.d['clock_closure']),0)
        self.assertLess(max(s['max_coordinate_shift_min'] for s in self.d['summaries']['all'].values()),8.6)
        self.assertLess(max(s['max_physical_error_s'] for s in self.d['summaries']['all'].values()),0.0001)

    def test_previous_baseline_and_all_classes(self):
        old=json.loads((ROOT/'validation/mahabhaskariya.json').read_text())
        for period,rr in self.d['periods'].items():
            for r,p in zip(rr,old['periods'][period],strict=True):
                b=r['profiles']['direct/mean'];o=p['profiles']['baseline']
                self.assertEqual((r['k'],b['day'],b['kind'],b['gaps']),(p['k'],o['day'],o['kind'],o['min_gaps']))
                self.assertTrue(all(v['kind']==b['kind'] for v in r['profiles'].values()))
                for name,v in r['profiles'].items():
                    base=r['profiles'][name.split('/')[0]+'/mean']
                    self.assertEqual(v['day'],base['day'])
                    self.assertLess(max(abs(g-base['gaps'][e]) for e,g in v['gaps'].items()),0.000002)
        self.assertEqual(len(PROFILES)*sum(map(len,self.d['periods'].values())),1480)
        for s in self.d['summaries']['recent'].values():
            self.assertEqual((s['matches'],s['miss'],s['extra'],s['wrong_type']),(39,4,2,4))

    def test_reference_and_historical_inputs_blocked_during_forward(self):
        with patch.object(Path,'read_text',side_effect=AssertionError('reference read during native prediction')),patch('samskara_audit.historical',side_effect=AssertionError('historical inputs used in native prediction')):
            rows,closure=native(MBClock(self.counts),noop)
        self.assertEqual(hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest(),self.d['predictions_sha256'])
        self.assertEqual(closure,self.d['clock_closure'])
        result=compare(rows,noop)
        self.assertEqual(result,{k:self.d[k] for k in result})
