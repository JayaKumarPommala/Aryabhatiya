import json
from unittest import TestCase
from recent_lunar_observation_audit import ROOT, frozen, phase_at, day

class RecentObservationTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/recent_lunar_observation.json').read_text())
    def test_all_dates_and_frozen_baseline(self):
        d=self.d;self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['constants_changed']);self.assertFalse(d['baseline_changed'])
        self.assertFalse(d['reference_before_prediction'])
        self.assertEqual(len(d['rows']),50)
        self.assertEqual(len(d['events']),8)
        g=d['groups']['all'];self.assertEqual((g['matched_type'],g['correct_phases'],g['strict_umbral_matches']),(7,46,41))
        self.assertEqual(d['groups']['2025–26']['correct_phases'],25)
        self.assertEqual(len(d['negative_controls']),3)
        self.assertTrue(all(r['greatest_residual_min']>0 for r in d['events']))
    def test_timed_stage_constraints(self):
        d=self.d;events={r['id']:r for r in d['events']}
        for r in d['timed_stage_checks']:
            k=phase_at(events[r['id']],day(r['utc']))
            self.assertEqual(k,r['native_stage'])
            if r['stage']=='umbra_present':
                self.assertGreater(r['boundary_minus_observation_min'],0)
        a=next(r for r in d['timed_stage_checks'] if r['utc']=='2026-08-28T02:50:19')
        self.assertFalse(a['match']);self.assertAlmostEqual(a['boundary_minus_observation_min'],8.403027579,places=6)
