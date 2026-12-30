from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import json
from mean_clock_audit import native,compare,frozen,dawn
from tithi_clock_audit import fingerprint
from kali_state_audit import ROOT

class MeanClockTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/mean_clock.json').read_text())

    def test_full_day_sweep_and_source_boundary(self):
        c=self.d['calendar'];self.assertEqual(c['dawns_checked'],1872939)
        self.assertEqual(c['month_carry_days'],936373)
        self.assertEqual(c['first_carry_day'],30)
        for k in ('omitted_tithi_closure_failures','reconstructed_day_failures','month_carry_failures'):
            self.assertEqual(c[k],0)
        self.assertEqual(dawn(30,c['civil_days'],c['solar_revolutions'],c['lunar_revolutions'])[-2:],(1,30))
        self.assertEqual(self.d['source_boundary']['zero_relative_arcsec'],10480)
        self.assertFalse(self.d['source_boundary']['installed'])
        self.assertFalse(self.d['fractional_control_adopted'])

    def test_reference_blind_replay(self):
        original=Path.read_text
        def gate(path,*a,**kw):
            if 'evidence' in path.parts or 'validation' in path.parts:
                raise AssertionError('Reference read in forward pass: '+str(path))
            return original(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *_a,**_kw:None)
        self.assertEqual(fingerprint(p),self.d['predictions_sha256'])
        self.assertEqual(frozen(),self.d['frozen_sha256'])
        for k,v in compare(p,lambda *_a,**_kw:None).items():
            self.assertEqual(v,self.d[k])

    def test_no_false_resolution(self):
        for k,n in [('all',144),('recent',49)]:
            s=self.d['summary'][k];self.assertEqual(s['changed_classes'],0)
            self.assertLess(s['max_shift_seconds'],16)
            self.assertEqual(s['profiles']['annual']['class_matches'],n)
            self.assertEqual(s['profiles']['fractional_control']['class_matches'],n)
            self.assertGreater(s['profiles']['fractional_control']['mae_min'],s['profiles']['annual']['mae_min'])
        self.assertEqual(sum(w['count'] for w in self.d['epoch_comparison']),144)
        self.assertFalse(self.d['constants_changed'])
