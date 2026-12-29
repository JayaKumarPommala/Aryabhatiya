import json
import unittest
from combined_audit import digest
from latitude_refinement import ROOT, PRIMARY, screen_decision, initialize, state, forecast, phases
from somesvara_audit import observations
from aryabhatiya import calendar_jd, delta
import canon as c

class LatitudeRefinement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/latitude_refinement.json').read_text())
        cls.sweep=json.loads((ROOT/'validation/daily_latitude_sweep.json').read_text())
        cls.obs=observations(json.loads((ROOT/'evidence/geocentric_quarter_recent.json').read_text()))
    def test_frozen_no_observer(self):
        self.assertEqual(self.d['frozen_sha256'],digest())
        self.assertEqual(self.sweep['frozen_sha256'],digest())
        self.assertTrue(self.d['no_observer'] and self.d['epoch_unchanged'])
        self.assertTrue(self.d['development_not_blind'] and self.d['decision_policy_not_historical'])
    def test_uniform_screen(self):
        self.assertEqual(screen_decision('partial','none'),'none')
        self.assertEqual(screen_decision('none','total'),'none')
        self.assertEqual(screen_decision('total','partial'),'total')
        self.assertEqual(screen_decision('annular','partial'),'annular')
    def test_domain_and_anchor_closure(self):
        a=calendar_jd('2025-02-27T12:00:00');s=initialize(self.obs,a,'linear','direct')
        self.assertTrue(s['inverse_valid'])
        p=state(s,a)
        self.assertAlmostEqual(p['beta'],s['observed_beta'],places=9)
        self.assertAlmostEqual(delta(p['sun']-s['observed_sun']-s['rotation_deg']),0,places=9)
        self.assertAlmostEqual(delta(p['moon']-s['observed_moon']-s['rotation_deg']),0,places=9)
        s=initialize(self.obs,calendar_jd('2025-02-23'),'linear','direct')
        self.assertFalse(s['inverse_valid'])
        self.assertEqual(s['node'],s['node_zero'])
        self.assertEqual(s['inverse_candidates'],[])
    def test_all_development_cases(self):
        p=self.d['profiles'][PRIMARY]
        self.assertEqual(p['summary']['matches'],49)
        self.assertEqual(p['summary']['resolved'],10)
        self.assertEqual(p['summary']['classification_disagreements'],5)
        self.assertEqual(p['summary']['outer_disagreements'],1)
        r=next(r for r in p['rows'] if r['reference_phase'].startswith('2025-02-28'))
        self.assertEqual((r['screen']['zero_type'],r['screen']['direct_type'],r['model']),('partial','none','none'))
        self.assertLess(r['minima']['penumbra']['gap'],0)
        self.assertGreater(r['screen']['direct_minima']['penumbra']['gap'],0)
        self.assertEqual(self.d['profiles']['quarter_zero_linear']['summary']['matches'],48)
        self.assertEqual(self.d['profiles']['quarter_direct_linear']['summary']['matches'],45)
    def test_transfer_preserves_failure(self):
        p=self.d['transfer'][PRIMARY]
        self.assertEqual(p['summary']['matches'],48)
        self.assertEqual(p['summary']['count'],49)
        self.assertEqual(p['summary']['outer_disagreements'],2)
        r,=[r for r in p['rows'] if not r['match']]
        self.assertEqual(r['ref_id'],'LE09699')
        self.assertEqual((r['model'],r['expected']),('total','partial'))
    def test_causal_and_no_target_clock(self):
        for profiles in (self.d['profiles'],self.d['transfer']):
            for p in profiles.values():
                self.assertEqual(len(p['rows']),49)
                for r in p['rows']:
                    self.assertGreaterEqual(r['lead_days'],.35)
                    self.assertGreater(r['reference_lead_days'],0)
                    self.assertTrue(all(v['jd']>=r['anchor_jd'] for v in r['minima'].values()))
                    if 'screen' in r:
                        self.assertEqual(r['model'],screen_decision(r['screen']['zero_type'],r['screen']['direct_type']))
    def test_daily_sweep_preserved(self):
        self.assertEqual(len(self.sweep['profiles']),48)
        self.assertTrue(all(x['matches']==48 for x in self.sweep['profiles'] if x['profile'].endswith('_zero')))

if __name__=='__main__':unittest.main()
