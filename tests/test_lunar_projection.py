from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import json
from lunar_projection_audit import (native, compare, fingerprint, reviewed, frozen,
    govinda,govinda_inverse,reduction,J,STEP,PROFILES)
from kali_state_audit import ROOT

class LunarProjectionTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_projection.json').read_text())

    def test_source_interpolation_preserves_knots_and_monotonicity(self):
        self.assertEqual([govinda(i*float(STEP)) for i in range(25)],list(J))
        v=[govinda(i/16) for i in range(1441)]
        self.assertTrue(all(a<b for a,b in zip(v,v[1:])))
        self.assertAlmostEqual(govinda_inverse(govinda(-63.123)),-63.123,places=9)
        self.assertLess(self.d['interpolation']['max_govinda_jya_error'],self.d['interpolation']['max_linear_jya_error'])

    def test_projection_quadrants_and_limit(self):
        for angle in (0,90,180,270):
            self.assertAlmostEqual(reduction({'moon':angle,'pata':0},'acyuta'),0,places=9)
        for angle,s in [(45,-1),(135,1),(225,-1),(315,1)]:
            n={'moon':angle,'pata':0}
            self.assertGreater(s*reduction(n,'acyuta'),0)
            self.assertLess(abs(reduction(n,'acyuta')-reduction(n,'exact')),0.01)
        g=self.d['summary']['all/syzygy']
        self.assertTrue(all(v['class_matches']==144 and not v['regressed'] and not v['repaired'] for v in g.values()))
        self.assertEqual(g['both']['late'],148)
        self.assertEqual(self.d['summary']['recent/syzygy']['both']['class_matches'],49)

    def test_reference_blind_forward_and_full_replay(self):
        original=Path.read_text
        def gate(path,*a,**kw):
            if 'evidence' in path.parts or 'validation' in path.parts:
                raise AssertionError('Reference read in forward pass: '+str(path))
            return original(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *_a,**_kw:None)
        self.assertEqual(fingerprint(p),self.d['predictions_sha256'])
        self.assertEqual(frozen(),self.d['frozen_sha256'])
        result=reviewed(compare(p,lambda *_a,**_kw:None))
        for k in ('rows','summary','native_solar_quadrants','geocentric'):
            self.assertEqual(result[k],self.d[k])

    def test_exact_proxy_decomposition(self):
        g=self.d['geocentric'];self.assertEqual(g['count'],49)
        for r in g['rows']:
            for v in r['profiles'].values():
                total=sum(v[k] for k in ('mean_elongation','lunar_manda','negative_solar_manda','node_projection','second_longitude'))
                self.assertAlmostEqual(total,v['true_elongation'],places=5)
        b=g['summary']['both']
        self.assertLess(b['mean_elongation']['mean'],-15)
        self.assertGreater(b['negative_solar_manda']['mae'],b['lunar_manda']['mae'])
        self.assertFalse(self.d['constants_changed'])
