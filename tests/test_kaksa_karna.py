import json
from unittest import TestCase
from math import isclose
from kaksa_karna_audit import ROOT, source, supplementary, frozen, rounded_state
from pattern_audit import MR, SR
from lunar_manuscript_audit import WitnessClock
from kali_state_audit import source_counts
from eclipse_pipeline_audit import edge_result, signed_cone
from evection_audit import second

class KaksaKarnaTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/kaksa_karna.json').read_text())
    def test_original_arithmetic(self):
        s=source()
        self.assertEqual(s,self.d['source'])
        self.assertEqual(supplementary(),self.d['supplementary'])
        self.assertEqual(s['travel'],12474720576000)
        self.assertEqual(s['exact_ratio'],float(MR/SR))
        self.assertEqual(s['lunar_reference_divisors'],[171885,343770,515655,687540,859425])
        self.assertAlmostEqual(s['example_diameter'],798.6711460799331,places=9)
        self.assertNotEqual(s['example_diameter'],s['example_printed_diameter'])
        self.assertLess(abs(s['ratio_delta']),1e-6)
    def test_reference_and_season_controls(self):
        d=self.d;self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['constants_changed']);self.assertFalse(d['baseline_changed'])
        self.assertFalse(d['reference_before_prediction'])
        q=json.loads((ROOT/'validation/lunar_season_migration.json').read_text())
        old={r['k']:r for r in q['rows']}
        self.assertEqual(len(d['rows']),1237)
        self.assertEqual(len(d['cases']),4)
        for r in d['rows']:
            v=old[r['k']]
            self.assertEqual((r['baseline'],r['expected'],r['baseline_gaps']), (v['kind'],v['expected'],v['gaps']))
            self.assertEqual(r['rounded'],r['baseline'])
        self.assertEqual(d['groups']['century']['baseline_matches'],1170)
        self.assertEqual(d['groups']['century']['rounded_matches'],1170)
        self.assertLess(d['groups']['century']['max_gap_delta'],.035)
        self.assertEqual([d['groups'][str(j)]['phases'] for j in (-1,0,1)],[74]*3)
        self.assertEqual([d['groups'][str(j)]['rounded_matches'] for j in (-1,0,1)],[70,70,72])
    def test_moving_residual_replay(self):
        cl=WitnessClock(source_counts(),'baseline')
        for r in self.d['cases']:
            t=r['day'];A=second(cl.state(t,'direct'))['amplitude_yojana']
            for e in ('penumbra','outer','inner'):
                v=edge_result(lambda d:signed_cone(rounded_state(cl.state(d,'direct')),A)[e],t)
                self.assertAlmostEqual(v['gap'],r['rounded_gaps'][e],places=8)
