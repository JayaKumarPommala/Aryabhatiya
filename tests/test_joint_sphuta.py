from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import json
from joint_sphuta_audit import native,compare,frozen,translate
from tithi_clock_audit import fingerprint
from kali_state_audit import ROOT

class JointSphutaTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/joint_sphuta.json').read_text())

    def test_blind_native_replay(self):
        original=Path.read_text
        def gate(path,*a,**kw):
            if 'evidence' in path.parts or 'validation' in path.parts:
                raise AssertionError('Reference read before native freeze: '+str(path))
            return original(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *a,**kw:None)
        self.assertEqual(fingerprint(p),self.d['predictions_sha256'])
        self.assertEqual(frozen(),self.d['frozen_sha256'])
        for k,v in compare(p,lambda *a,**kw:None).items():
            self.assertEqual(v,self.d[k])

    def test_exact_translation_and_bounds(self):
        for A in (-1719,0,1719):
            v=translate(dict(moon_distance=340000,sun_distance=4500000,moon=190,sun=10),4,A)
            self.assertAlmostEqual(v['first_height'],v['second_height'],places=8)
            self.assertAlmostEqual(v['first_z'],v['second_z'],places=8)
            self.assertAlmostEqual(v['x2']-v['x1'],A,places=8)
        d=self.d
        self.assertEqual(len(d['rows']),148)
        self.assertEqual(d['vector_witnesses'],3423)
        self.assertLess(d['max_transverse_closure'],1e-8)
        self.assertLess(d['max_z_closure'],1e-8)
        self.assertEqual(d['all_obstructions_inherited'],3)
        self.assertEqual(d['all_obstructions_literal'],3)
        for tag in ('inherited','literal'):
            self.assertEqual([r['amplitude_bounds'][tag]['obstruction'] for r in d['cases']],[False,True,True,True])
            for r in d['cases']:
                a=r['amplitude_bounds'][tag]
                self.assertEqual(a['range_yojana'],[-1719,1719])
                self.assertEqual(a['best_possible_gap'],max(a['gap_at_min_amplitude'],a['gap_at_max_amplitude']))
        for row in d['rows']:
            for name,v in row['profiles'].items():
                if name!='full':
                    self.assertLess(abs(v['phase_shift_seconds']),.001)

    def test_controls_and_no_promotion(self):
        d=self.d;s=d['summary']
        self.assertEqual(s['full']['all_matches'],144)
        self.assertEqual(s['vector_inverse']['all_matches'],144)
        self.assertEqual(s['uniform_inverse']['all_matches'],143)
        self.assertEqual(s['mean_circle_conditional']['all_matches'],134)
        self.assertEqual(s['mean_circle_conditional']['repaired'],2)
        self.assertEqual(s['mean_circle_conditional']['regressed'],12)
        self.assertEqual((s['full']['solar_matches'],s['full']['lunar_matches'],s['full']['recent_matches']),(74,70,49))
        self.assertFalse(d['constants_changed'])
        self.assertFalse(d['controls_installed'])
        self.assertFalse(d['reference_before_predictions'])
