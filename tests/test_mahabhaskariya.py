import hashlib
import json
import math
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import canon as c
from combined_audit import digest
from mahabhaskariya_audit import MBClock, PROFILES, ROOT, beta, compare, native, source_karna
from kali_state_audit import source_counts
from pattern_audit import QM, MR, jy

def noop(*args, **kwargs): pass

class MahabhaskariyaTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/mahabhaskariya.json').read_text())
        cls.counts=source_counts()

    def test_frozen_profile_and_references(self):
        self.assertEqual(self.d['frozen_sha256'],digest())
        self.assertTrue(self.d['constants_unchanged'])
        for k in ('observer_locations','observational_initialization','reference_used_before_predictions'):
            self.assertFalse(self.d[k])
        self.assertEqual(len(PROFILES),24)

    def test_karna_quadrants(self):
        for anomaly in (0,90,180,270):
            ep,steps=source_karna(anomaly,QM,'epicycle')
            ec,_=source_karna(anomaly,QM,'eccentric')
            self.assertAlmostEqual(ep,ec,places=8)
            self.assertLess(abs(steps[-1]-steps[-2]),1e-9)

    def test_distance_cancellation(self):
        clock=MBClock(self.counts)
        for t in (0,123.75,1872223.761,1872700.12):
            n=clock.state(t,'direct')
            expected=float(MR)*math.radians(c.INCL[1]*jy(n['moon']-n['pata'])/c.R)
            self.assertAlmostEqual(n['moon_distance']*math.radians(beta(n,'distance')),expected,places=9)

    def test_baseline_and_all_profiles(self):
        prior=json.loads((ROOT/'validation/pratyabda.json').read_text())
        for period,rows in self.d['periods'].items():
            for r,p in zip(rows,prior['periods'][period],strict=True):
                b=r['profiles']['baseline'];old=p['profiles']['baseline']
                self.assertEqual((r['k'],b['day'],b['kind'],b['min_gaps']),(p['k'],old['day'],old['kind'],old['gaps']))
                self.assertTrue(all(q['kind']==b['kind'] for q in r['profiles'].values()))
        for p in PROFILES:
            r=self.d['summaries']['recent'][p]
            self.assertEqual((r['matches'],r['miss'],r['extra'],r['wrong_type']),(39,4,2,4))

    def test_iteration_and_contacts(self):
        self.assertLess(max(r['max_iter_error_s'] for r in self.d['rate_summary'].values()),0.00003)
        self.assertEqual(sum(r['statuses'].get('converged',0) for r in self.d['contact_summary'].values()),264)
        self.assertEqual(sum(r['statuses'].get('no_initial_chord',0) for r in self.d['contact_summary'].values()),3288)

    def test_replay_with_reference_reads_blocked(self):
        with patch.object(Path,'read_text',side_effect=AssertionError('reference opened during prediction')):
            pred,checks=native(MBClock(self.counts),noop)
        self.assertEqual(hashlib.sha256(json.dumps(pred,sort_keys=True).encode()).hexdigest(),self.d['predictions_sha256'])
        self.assertEqual(checks,self.d['checks'])
        compared=compare(pred,noop)
        self.assertEqual(json.loads(json.dumps(compared)),{k:self.d[k] for k in compared})
