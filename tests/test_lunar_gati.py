import json, unittest, math
from lunar_gati_audit import ROOT, frozen, chord_speed, rates, clocks, source_counts, day
class LunarGatiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_gati.json').read_text())
    def test_native_freeze(self):
        d=self.d;s=d['summary']
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['constants_changed'] or d['baseline_changed'] or d['repair_installed'] or d['reference_before_prediction'])
        self.assertEqual((s['phases'],s['class_matches'],s['native_checkpoints'],s['transfers']),(50,46,292,108))
        self.assertEqual((s['stage_matches'],s['stage_count']),(2,8))
        self.assertEqual(len(d['season_groups']),8)
        self.assertLess(s['max_cone_closure'],1e-8)
        self.assertLess(s['max_step_sensitivity'],1e-5)
    def test_iteration_and_conditional_inverse(self):
        d=self.d;s=d['summary'];i=d['dual_chord']
        self.assertEqual((s['iterative_endpoints'],s['iterative_converged']),(20,20))
        self.assertLess(s['max_iterative_root_difference_sec'],.001)
        self.assertLess(s['max_one_pass_duration_difference_min'],2.34)
        self.assertAlmostEqual(i['observed']['speed_arcmin_min'],.421887932,places=8)
        self.assertAlmostEqual(i['native_self_control']['speed_arcmin_min'],.452934038,places=8)
        self.assertGreater(d['durations']['outer']['required_uniform_speed_ratio'],d['durations']['inner']['required_uniform_speed_ratio'])
        x=d['catalogue'];self.assertLess(x[0]['conditional_inverse']['speed_arcmin_min'],x[0]['native_inverse']['speed_arcmin_min'])
        self.assertGreater(x[1]['conditional_inverse']['speed_arcmin_min'],x[1]['native_inverse']['speed_arcmin_min'])
        self.assertIsNone(x[-1]['conditional_inverse'])
        self.assertIsNone(chord_speed(40,20,190,None))
    def test_contact_telescoping(self):
        d=self.d
        for z in d['measured']:
            x=z['integrated'];self.assertLess(abs(x['final_margin']),1e-5)
            self.assertAlmostEqual(sum(x['parts'].values()),x['change'],places=7)
            self.assertLess(abs(z['native_margin_derivative']['closure']),1e-8)
        cl=clocks(source_counts())['combined']
        from evection_audit import second
        t=next(r['phase_day'] for r in d['phase_rows'] if r['date']=='2025-03-14')
        a=second(cl.state(t,'direct'))['amplitude_yojana'];r=rates(cl,t,a)
        self.assertAlmostEqual(r['angular']['relative'],.451309255,places=8)
        self.assertAlmostEqual(r['angular']['beta_first_moon_motion']+r['angular']['beta_pata_motion'],r['angular']['beta_first'],places=8)
