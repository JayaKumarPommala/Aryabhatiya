"""Offline replay of independently fetched DE441 states. No model changes."""
import json
import unittest
from pathlib import Path
from drift_audit import run
from diagnostics import investigation
from canon import EPOCH_UT, REV, DAYS, INCL
from aryabhatiya import calendar_jd

ROOT=Path(__file__).resolve().parents[1]
def data(p): return json.loads((ROOT/p).read_text())


class AccumulatedDrift(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with investigation('test_drift',profile='ABH_ROOT',expected='offline exact comparison; frozen geometry') as log:
            cls.audit=run(data('evidence/de441_drift.json'),data('validation/recent.json'),log)
            cls.published=data('validation/drift.json')

    def test_replay(self):
        self.assertEqual(self.audit,self.published)
        self.assertEqual(self.audit['sample_count'],531)
        self.assertEqual(self.audit['epoch_window_count'],29)
        self.assertEqual(len(self.audit['phase_samples']),49)
        self.assertEqual(len(self.audit['cases']),10)
        self.assertEqual(self.audit['epoch']['jd'],round(EPOCH_UT,9))
        self.assertEqual(self.audit['endpoint']['jd'],calendar_jd('2026-12-29T12:00:00'))
        self.assertEqual(self.audit['ephemeris'],'DE441')

    def test_separate_terms(self):
        a=self.audit
        self.assertLess(a['max_angular_closure'],2e-12)
        self.assertLess(a['max_beta_closure_min'],1e-9)
        first,last=a['windows'][0],a['windows'][-1]
        middle=next(r for r in a['windows'] if r['year']==499)
        self.assertAlmostEqual(last['sun_mean_change'],-10.8541541978538,places=8)
        self.assertAlmostEqual(last['moon_mean_change'],.0149959980338,places=8)
        self.assertAlmostEqual(first['mean']['node_sun'],-24.29072062149,places=8)
        self.assertAlmostEqual(last['mean']['node_sun'],9.47564064093,places=8)
        self.assertLess(abs(middle['mean']['mean_elongation']),.1)
        self.assertLess(abs(middle['mean']['node_sun']),.15)
        self.assertLess(last['radius_mean']['umbra'],0)
        self.assertLess(last['radius_mean']['parallax'],-8)
        self.assertAlmostEqual(last['radius_mean']['native_distance_ratio'],13.3607596939,places=8)
        self.assertAlmostEqual(last['radius_mean']['reference_distance_ratio'],389.232112751,places=8)
        # Existing native constants stay fixed; modern values are confined to the audit.
        self.assertEqual(DAYS,1577917500)
        self.assertEqual(INCL[1],4.5)
        self.assertEqual(REV[0],4320000)

    def test_gap_accounting_and_counterfactuals(self):
        for r in self.audit['cases']:
            g,b=r['model_geometry'],r['external_geometry']
            self.assertAlmostEqual(g['clearance']-b['clearance'],sum(r['clearance_terms'].values()),places=9)
            self.assertAlmostEqual(r['clearance_delta'],sum(r['clearance_terms'].values()),places=9)
            self.assertLess(abs(r['beta_steps']['increments_min'][2]),.4)
            self.assertGreater(abs(r['beta_steps']['increments_min'][1]),37)
            if r['status']=='extra':
                self.assertLess(g['clearance'],0)
                self.assertGreater(r['distance_only'],0)
                self.assertLess(r['radii_only'],0)
            if r['status']=='miss':
                self.assertGreater(g['clearance'],0)
                self.assertLess(r['distance_only'],0)
        self.assertEqual(len([r for r in self.audit['cases'] if r['status']=='miss']),4)
        self.assertEqual(len([r for r in self.audit['cases'] if r['status']=='extra']),2)
