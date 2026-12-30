from unittest import TestCase
from unittest.mock import patch
from pathlib import Path
import json
from first_sphuta_audit import (native, compare, frozen, plane_bound, plane_coords,
    plane_residual, triangle, PROFILES, reference_residuals)
from tithi_clock_audit import fingerprint
from pattern_audit import QS,QM,R
from kali_state_audit import ROOT

class FirstSphutaTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/first_sphuta.json').read_text())

    def test_blind_subset_native_replay(self):
        d=self.d
        indices=(0,37,73,110,147)
        chosen=[d['rows'][i] for i in indices]
        allowed={x['k'] for x in chosen}
        original=Path.read_text
        def gate(path,*args,**kwargs):
            if 'validation' in path.parts or 'evidence' in path.parts:
                raise AssertionError('Reference before native freeze: '+str(path))
            return original(path,*args,**kwargs)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *a,**kw:None,only=allowed)
        self.assertEqual(p['rows'],chosen)
        self.assertEqual(p['grid'],d['grid'])
        self.assertEqual(p['frozen_sha256'],d['frozen_sha256'])

    def test_full_native_hash_and_comparison(self):
        d=self.d
        keys=('rows','counts','witnesses','later_sources','grid','frozen_sha256',
              'constants_changed','controls_installed','reference_before_predictions')
        p={k:d[k] for k in keys}
        self.assertEqual(fingerprint(p),d['predictions_sha256'])
        self.assertEqual(frozen(),d['frozen_sha256'])
        for k,v in compare(p,lambda *a,**kw:None).items():
            self.assertEqual(v,d[k])
        self.assertEqual(reference_residuals(p,d['comparisons'],lambda *a,**kw:None),d['timing'])
        self.assertEqual(len(d['rows']),148)
        self.assertEqual(len(d['cases']),4)
        self.assertEqual(d['summary']['full']['all_matches'],144)
        self.assertEqual(d['summary']['full']['solar_matches'],74)
        self.assertEqual(d['summary']['full']['lunar_matches'],70)
        self.assertEqual(d['summary']['full']['recent_matches'],49)
        self.assertFalse(d['constants_changed'])
        self.assertFalse(d['controls_installed'])
        self.assertFalse(d['reference_before_predictions'])
        self.assertTrue(all(set(q['profiles'])==set(PROFILES) for q in d['rows']))

    def test_triangle_and_plane(self):
        for s,q in [('sun',QS),('moon',QM)]:
            d=self.d['grid'][s]
            self.assertEqual(d['samples'],2881)
            self.assertLess(d['max_iterative_closure'],1e-8)
            self.assertLessEqual(d['max_steps'],13)
            for a in (0,1,89,90,95,180,270,359):
                for kind in ('direct','bhuja','stable','angle','fixed'):
                    e,K,B,X=triangle(a,q,kind)
                    self.assertAlmostEqual(K*K,B*B+X*X,places=7)
                    self.assertGreater(K,0)
        pb=plane_bound(lambda *a,**kw:None)
        self.assertEqual(pb,self.d['plane_bound'])
        self.assertLess(pb['max_difference_arcmin'],.321)
        for mode in ('ecliptic','orbit'):
            for u in range(360):
                lon,b=plane_coords(u,17,mode)
                self.assertLess(abs(plane_residual(lon,b,17)),1e-14)
        for k,v in self.d['summary'].items():
            if PROFILES[k][3]=='plane':
                self.assertLess(v['max_plane_normal_height'],1e-8)
                self.assertLess(v['max_latitude_transfer_closure'],1e-8)
