import json, unittest, math
from lunar_observer_audit import ROOT, frozen, vec, visible_extreme, mul, norm, sub, cone, RE, RM
class ObserverAuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_observer.json').read_text())
    def test_baseline_and_controls(self):
        d=self.d;s=d['summary']
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['baseline_changed'] or d['constants_changed'] or d['reference_before_prediction'] or d['repair_installed'])
        self.assertEqual((s['phases'],s['class_matches'],s['observer_phase_controls'],s['transfers']),(50,46,200,432))
        self.assertEqual(s['site_contact_count'],22)
        self.assertTrue(s['all_observations_center_above_horizon'])
        self.assertEqual((s['global_stage_matches'],s['visible_stage_matches']),(2,2))
        self.assertAlmostEqual(s['outer_duration_error_global_min'],s['outer_duration_error_visible_min'],places=5)
        self.assertLess(s['max_abs_visible_contact_shift_sec'],1.54)
        self.assertLess(s['max_abs_corner_shift_sec'],1.54)
    def test_shadow_common_displacement(self):
        for z in self.d['checks']:
            p=z['point'];m=p['moon_parallax_arcmin'];shadow=p['shadow_parallax_arcmin']
            self.assertGreater(m,20.)
            self.assertLess(abs(m-shadow),1.)
            self.assertLess(abs(p['physical_axis_separation_arcmin']-p['apparent_axis_separation_arcmin']),1.)
            self.assertEqual(z['global_stage'],z['visible_stage'])
    def test_altitude_constraints(self):
        d=self.d
        self.assertEqual(len(d['altitude_checks']),5)
        for z in d['altitude_checks']:
            self.assertGreater(z['residual_deg'],5.)
            self.assertGreater(z['inverse_meridian_shift_deg'],5.8)
            self.assertLess(z['inverse_meridian_shift_deg'],6.4)
            self.assertGreater(z['inverse_full_native_time_shift_min'],24.)
            self.assertLess(z['inverse_full_native_time_shift_min'],26.1)
        t=next(z for z in d['checks'] if z['utc']=='2026-08-28T02:50:19')
        self.assertEqual(t['local_civil'],'2026-08-27T21:50:19-05:00')
    def test_visible_cap_inequalities(self):
        for v in self.d['events']:
            for z in v['contacts']:
                t=z['point']['visible_edges'][z['edge']]
                self.assertNotEqual(t['mode'],'cap_witness_only')
                self.assertLess(abs(t['gap']),.001)
                if z['edge']=='inner':
                    self.assertLessEqual(t['gap'],t['global_gap']+1e-7)
                else:self.assertGreaterEqual(t['gap'],t['global_gap']-1e-7)
