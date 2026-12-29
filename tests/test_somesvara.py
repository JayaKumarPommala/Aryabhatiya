import json
import unittest
from pathlib import Path
from aryabhatiya import delta
from combined_audit import digest
from somesvara_audit import (ROOT, PRIMARY, PROFILES, initialize, observations,
    propagate, predict, estimate_anomaly, correction, QS, QM, NM, NA, FIRST, NP)

class SomesvaraAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/somesvara.json').read_text())
        cls.obs=observations(json.loads((ROOT/'evidence/geocentric_daily.json').read_text()))
    def test_freeze_and_no_observer(self):
        self.assertEqual(self.d['frozen_sha256'],digest())
        self.assertTrue(self.d['state_only'] and self.d['no_observer'] and self.d['epoch_unchanged'])
        self.assertEqual(len(self.obs),789)
    def test_synthetic_inverse(self):
        k=137.3
        samples=[(NM*i+correction(k+(NM-NA)*i,QM))%360 for i in range(-28,1)]
        f=estimate_anomaly(samples,NM,NA,QM)
        self.assertLess(abs(delta(f['anomaly']-k)),1e-5)
        self.assertLess(f['rms_deg'],1e-6)
    def test_anchor_closure_no_future(self):
        s=initialize(self.obs,FIRST,28)
        p=propagate(s,FIRST);sl,ml,b=self.obs[FIRST]
        self.assertLess(abs(delta(p['sun']-sl-s['rotation_deg'])),1e-8)
        self.assertLess(abs(delta(p['moon']-ml-s['rotation_deg'])),1e-8)
        self.assertAlmostEqual(s['crossings'][-1]['node_at_anchor'],(s['node']-s['rotation_deg'])%360, places=10)
        a=propagate(s,FIRST+5)
        self.assertLess(abs(delta(a['node']-s['node']-5*NP)),1e-9)
    def test_heldout_all_controls(self):
        p=self.d['profiles'][PRIMARY];r=p['rows']
        self.assertEqual(len(r),49)
        self.assertEqual(sum(x['original_discrepancy'] for x in r),10)
        self.assertTrue(all(x['match'] for x in r if x['original_discrepancy']))
        self.assertEqual(p['summary']['matches'],48)
        self.assertEqual(p['summary']['new_discrepancies'],1)
        self.assertEqual(self.d['residual_checks'][0]['reference_phase'],'2025-02-28T00:45:00')
        for name,profile in self.d['profiles'].items():
            self.assertEqual(len(profile['rows']),49)
            self.assertTrue(all(x['lead_days']>0 and abs(x['phase_error_deg'])<1e-6 for x in profile['rows']))
    def test_contact_branches_retained(self):
        self.assertEqual(len(self.d['contacts']),4)
        self.assertEqual(len(self.d['contact_pair_rates']),4)
        self.assertEqual(self.d['contacts'][2]['quadrants'],['odd','even'])
        self.assertEqual(self.d['contacts'][3]['quadrants'],['even'])
        self.assertEqual(len([x for x in self.d['profiles'] if x.startswith('contact_')]),6)
        self.assertEqual(self.d['profiles']['contact_phase_2_even']['summary']['resolved'],8)

if __name__=='__main__':unittest.main()
