import json
import unittest
from lunar_observed_phase_audit import ROOT, frozen, interval_inverse

class ObservedPhaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_observed_phase.json').read_text())
    def test_native_integrity(self):
        d=self.d
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['constants_changed'] or d['baseline_changed'] or d['reference_before_prediction'] or d['repair_installed'])
        self.assertEqual(len(d['rows']),50)
        self.assertEqual(len(d['profiles']),6)
        self.assertEqual(len(d['transfers']),108)
        self.assertEqual(d['groups']['all']['combined']['matches'],46)
        self.assertEqual(d['groups']['all']['strict_original']['matches'],41)
        self.assertEqual(d['groups']['all']['historical_suryadeva_karna']['matches'],47)
        self.assertEqual(d['summary']['combined']['stage_matches'],2)
        self.assertEqual(d['summary']['historical_suryadeva_karna']['stage_matches'],2)
        for r in d['rows']:
            self.assertAlmostEqual(r['ladder']['historical_first'],r['ladder']['historical_second'],places=8)
    def test_observed_duration_and_clock(self):
        d=self.d;v=d['durations']['combined'];o=d['obstructions']
        self.assertAlmostEqual(v['outer']['observed_duration_min'],218.5833333,places=4)
        self.assertAlmostEqual(v['inner']['observed_duration_min'],65.5,places=4)
        self.assertAlmostEqual(v['outer']['duration_residual_min'],-16.29571393,places=5)
        self.assertAlmostEqual(v['inner']['midpoint_lag_min'],22.8366484,places=5)
        self.assertFalse(o['common_fixed_phase_feasible'])
        self.assertGreater(o['common_clock_minimax_residual_min'],8)
        self.assertTrue(d['common_stage_translation_feasible'])
        self.assertGreater(d['durations']['historical_suryadeva_karna']['inner']['duration_residual_min'],v['inner']['duration_residual_min'])
    def test_literal_inverse_closures(self):
        for z in self.d['contacts']+self.d['stages']:
            i=z['trace']['literal_inverse']; x,b,r=(i[k] for k in ('relative_arcmin','latitude_arcmin','contact_radius_arcmin'))
            self.assertEqual(interval_inverse(x,b,r),i)
            if i['phase_delta_interval_arcmin']:
                for dx in i['phase_delta_interval_arcmin']:
                    self.assertAlmostEqual((x+dx)**2+b*b,r*r,places=8)
            if i['latitude_delta_interval_arcmin']:
                for db in i['latitude_delta_interval_arcmin']:
                    self.assertAlmostEqual(x*x+(b+db)**2,r*r,places=8)
            self.assertAlmostEqual(z['trace']['phase_term_sum_arcmin'],x,places=6)
        a=next(z for z in self.d['stages'] if z['utc']=='2026-03-03T11:04:00')
        self.assertIsNone(a['trace']['literal_inverse']['latitude_delta_interval_arcmin'])
        self.assertAlmostEqual(a['trace']['literal_inverse']['phase_delta_interval_arcmin'][0],14.6596995,places=5)
