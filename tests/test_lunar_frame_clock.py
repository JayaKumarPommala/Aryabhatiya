import json, unittest
from lunar_frame_clock_audit import ROOT, frozen, geometry, clocks, source_counts, day
class FrameClockTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_frame_clock.json').read_text())
    def test_freeze_and_closure(self):
        d=self.d;s=d['summary']
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['baseline_changed'] or d['constants_changed'] or d['reference_before_prediction'] or d['repair_installed'])
        self.assertEqual((s['phases'],s['class_matches'],s['native_clock_probes'],s['site_phase_controls'],s['transfers']),(50,46,876,200,432))
        self.assertLess(s['max_closure_deg'],1e-9)
        self.assertEqual(len(d['season_groups']),8)
        self.assertEqual(sum(z['phases'] for z in list(d['season_groups'].values())[:6]),50)
    def test_observational_intervals(self):
        d=self.d;s=d['summary']
        for k in ('0.5','1.0'):
            z=d['shanos_clock_intervals'][k]
            self.assertFalse(z['feasible'])
            self.assertGreater(z['joint_min'][0],z['joint_min'][1])
        self.assertTrue(d['shanos_clock_intervals']['2.0']['feasible'])
        self.assertAlmostEqual(s['hays_advance_spread_min'],16.295714,places=5)
        self.assertAlmostEqual(s['shanos_earliest_visible_totality_advance_min'],32.26822,places=4)
        self.assertAlmostEqual(s['shanos_altitude_at_visible_totality_deg'],8.40353,places=4)
        self.assertLess(s['altitude_literal_max_abs_change_deg'],.007)
        for a in d['altitudes']:
            self.assertTrue(24<a['exact_shift_min']<27)
            self.assertTrue(5.8<a['hour_angle_only_shift_deg']<6.4)
    def test_recompute_site(self):
        z=self.d['altitudes'][3];p=json.loads((ROOT/'validation/lunar_observer.json').read_text())
        # Phase amplitude from the prior staged native record, not a fit.
        from evection_audit import second
        from lunar_observed_phase_audit import phase
        from lunar_observer_audit import native as physical_native
        cl=clocks(source_counts())['combined']
        r=physical_native(lambda *a,**kw:None)['rows'];r=next(r for r in r if r['date']==z['date'])
        site=p['sites'][z['source']]
        x=geometry(cl,day(z['utc']),r['amp'],site['lat'],site['east'])
        self.assertAlmostEqual(x['top_alt'],z['top_alt'],places=9)
        for val in x['closure'].values():self.assertLess(abs(val),1e-9)
