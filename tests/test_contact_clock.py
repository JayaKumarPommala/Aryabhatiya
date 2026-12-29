import json
import unittest
from pathlib import Path
from unittest.mock import patch

from contact_clock_audit import Clock, ROOT, forward, run, source_check, source_counts
from combined_audit import digest

def quiet(*args,**kwargs): pass

class ContactClockTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=json.loads((ROOT/'validation/contact_clock.json').read_text())
        cls.summary=cls.report['summary']
    def test_witness_and_freeze(self):
        self.assertEqual(source_check(),self.report['source'])
        self.assertEqual(digest(),self.report['frozen_sha256'])
        self.assertFalse(self.report['observational_initialization'])
        self.assertFalse(self.report['observer_locations'])
    def test_forward_is_reference_independent(self):
        clock=Clock(source_counts())
        with patch.object(Path,'read_text',side_effect=AssertionError('read during forward pass')):
            pred=forward(clock,quiet)
        self.assertEqual(sum(map(len,pred.values())),98)
    def test_phase_closure(self):
        s=self.summary
        self.assertEqual(s['early_phases'],98)
        self.assertEqual(s['max_refined_seconds'],0)
        self.assertEqual(s['max_dawn_refined_seconds'],0)
        self.assertLess(s['phase_closure_min'],1e-5)
        self.assertGreater(s['min_abs_phase_residual_min'],79)
        for rows in self.report['periods'].values():
            for r in rows:
                o=r['ordered_manda']
                self.assertAlmostEqual(o['moon_first_min']+o['sun_second_min'],r['phase_minus_mean_min'],places=7)
                self.assertAlmostEqual(o['sun_first_min']+o['moon_second_min'],r['phase_minus_mean_min'],places=7)
    def test_lunar_chords(self):
        for mode in ('inverse','linear'):
            s=self.summary[mode]
            self.assertEqual(s['matches'],41)
            self.assertEqual(s['cone_differences'],0)
            for method,r in s['contact_results'].items():
                self.assertEqual(r['converged'],5)
                self.assertEqual(r['no_initial_chord'],93)
                self.assertEqual(r['other_outcomes'],0)
            self.assertLess(s['contact_results']['contact_daily']['max_duration_error_min'],.8)
            self.assertLess(s['contact_results']['secant']['max_duration_error_min'],1e-6)
        self.assertEqual(self.summary['missed_lunar'],4)
        self.assertEqual(len(self.report['lunar_events']),8)
        for e in self.report['lunar_events']:
            self.assertNotEqual(e['reference_class'],e['native_class'])
            self.assertEqual(e['native_class']=='none',e['native_gap_arcmin']>0)
    def test_reproduce_checked_in_report(self):
        self.assertEqual(run(quiet),self.report)
