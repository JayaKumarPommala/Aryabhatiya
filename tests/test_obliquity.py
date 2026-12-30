from unittest import TestCase
from unittest.mock import patch
from pathlib import Path
import json
from obliquity_audit import native, compare, frozen, source_boundary, pole, vcw, laskar
from tithi_clock_audit import fingerprint
from kali_state_audit import ROOT

class ObliquityTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/obliquity.json').read_text())

    def test_source_and_lunar_plane(self):
        _,b=source_boundary()
        self.assertEqual(b,self.d['boundary'])
        self.assertEqual(b['obliquity_deg'],24)
        self.assertEqual(b['inclination_deg'],4.5)
        self.assertEqual(b['inverse_table_deg'],24)
        self.assertEqual(b['kali_node'],180)
        self.assertEqual(b['checkpoint_node'],352.2)
        self.assertAlmostEqual(pole(0,False)[0],28.5)
        self.assertAlmostEqual(pole(180,False)[0],19.5)
        g=self.d['grid']
        self.assertEqual(g['samples'],25992)
        self.assertLess(g['max_pole_closure_deg'],1e-10)
        self.assertLess(g['max_table_difference_arcmin'],1.255)
        self.assertGreater(g['max_declination_subtraction_error_arcmin'],23)

    def test_reference_blind_replay(self):
        original=Path.read_text
        def gate(path,*a,**kw):
            if 'evidence' in path.parts or 'validation' in path.parts:
                raise AssertionError('Reference read before native freeze: '+str(path))
            return original(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *_a,**_kw:None)
        self.assertEqual(fingerprint(p),self.d['predictions_sha256'])
        self.assertEqual(frozen(),self.d['frozen_sha256'])
        for k,v in compare(p,lambda *_a,**_kw:None).items():
            self.assertEqual(v,self.d[k])

    def test_no_false_dating_or_eclipse_resolution(self):
        for f,c in zip((laskar,vcw),self.d['chronology'],strict=True):
            self.assertAlmostEqual(f(c['exact_crossings'][0]),24,places=8)
            self.assertTrue(c['kali_matches_whole_degree'])
            self.assertFalse(c['kali_matches_nearest_minute'])
            self.assertEqual(c['degree_rounding_count'],6533)
            self.assertEqual(len(c['exact_crossings']),1)
        self.assertEqual(self.d['summary']['all']['baseline_matches'],144)
        self.assertEqual(self.d['summary']['all']['rotated_matches'],144)
        self.assertEqual(self.d['summary']['recent']['rotated_matches'],49)
        self.assertEqual(self.d['summary']['all']['lunar_meridian_control_matches'],68)
        self.assertEqual(self.d['summary']['all']['lunar_baseline_matches'],70)
        self.assertLess(self.d['max_rotation_error_yojana'],1e-8)
        self.assertLess(self.d['max_contact_shift_seconds'],.001)
        self.assertEqual(len(self.d['unresolved']),4)
        self.assertEqual(self.d['season_pattern']['near_mismatches'],4)
        for r in self.d['unresolved']:
            e='penumbra' if r['expected']=='none' else 'outer'
            self.assertGreater(r['boundaries'][e]['increase_abs_beta_to_boundary_arcmin'],0)
            self.assertEqual(r['kind'],r['rotated_kind'])
            self.assertEqual(r['kind'],r['meridian_control_kind'])
        self.assertFalse(self.d['constants_changed'])
        self.assertFalse(self.d['controls_installed'])
        self.assertFalse(self.d['reference_before_predictions'])
