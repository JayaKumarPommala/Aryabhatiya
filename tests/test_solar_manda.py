from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import json
from solar_manda_audit import native, compare, frozen, source_boundary, grid
from tithi_clock_audit import fingerprint
from kali_state_audit import ROOT

class SolarMandaTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/solar_manda.json').read_text())

    def test_source_and_grid(self):
        self.assertEqual(source_boundary(),self.d['source_boundary'])
        self.assertEqual(self.d['source_boundary']['checkpoints']['year_3600']['deg'],78)
        self.assertLess(abs(self.d['source_boundary']['checkpoints']['today']['offset_arcsec']),0.217)
        g=grid(lambda *_a,**_kw:None)
        self.assertEqual(g,self.d['grid'])
        self.assertEqual(g['samples'],2881)
        self.assertEqual(g['ratio'],'3/80')
        self.assertLess(g['max_eq_shift_arcmin']['raw_arc'],1e-10)
        self.assertLess(g['max_eq_shift_arcmin']['fixed_circle'],2.45)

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
        self.assertEqual(len(self.d['rows']),148)
        self.assertEqual(sum(w['count'] for w in self.d['epochs']),464)
        self.assertEqual(len(self.d['epochs']),29)
        for win,n in [('all',144),('recent',49)]:
            s=self.d['summary'][win]['profiles']
            for v in s.values():
                self.assertEqual(v['class_matches'],n)
                self.assertEqual(v['changed_classes'],0)
            self.assertEqual(s['raw_arc'],s['combined'])
            self.assertLess(s['muktaka_control']['max_shift_seconds'],0.018)
        s=self.d['reference_summary']
        self.assertGreater(s['amplitude_and_native_shape_arcmin']['mae'],s['orientation_arcmin']['mae'])
        self.assertLess(max(abs(s['closure_arcmin'][k]) for k in ['min','max']),1e-9)
        self.assertFalse(self.d['constants_changed'])
        self.assertFalse(self.d['controls_installed'])
        self.assertFalse(self.d['reference_before_predictions'])
