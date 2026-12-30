from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import json
from combined_audit import digest
from eclipse_residual_audit import native, reference, reviewed, fingerprint, cone_parameters
from kali_state_audit import ROOT

class EclipseResidualTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'validation/eclipse_residual.json').read_text())

    def test_reference_blind_replay(self):
        original=Path.read_text
        def gate(path,*a,**kw):
            if 'evidence' in path.parts or 'validation' in path.parts:
                raise AssertionError('Reference read in forward pass: '+str(path))
            return original(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *_a,**_k:None)
        self.assertEqual(fingerprint(p),self.data['predictions_sha256'])
        self.assertEqual(digest(),self.data['frozen_sha256'])
        r=reviewed(reference(lambda *_a,**_k:None,p))
        for k in ('summary','cases','phase_rows','reference'):
            self.assertEqual(r[k],self.data[k])

    def test_hybrid_crossings_and_penumbra(self):
        data=self.data;g=data['summary']['all']
        self.assertEqual((g['hybrid_only']['matches'],g['hybrid_only']['repairs'],g['hybrid_only']['regressions']),(146,1,0))
        self.assertEqual((g['finite_tangent']['matches'],g['finite_tangent']['repairs'],g['finite_tangent']['regressions']),(144,2,3))
        by={q['id'] or q['date']:q for q in data['cases']}
        h=by['SE09559']['profiles']['finite_tangent']['hybrid']
        self.assertLess(h['signed_min'],0);self.assertGreater(h['signed_max'],0)
        self.assertEqual(len(h['crossings']),2)
        self.assertEqual(by['LE09704']['profiles']['finite_tangent']['kind'],'penumbral')
        self.assertEqual(by['LE09702']['profiles']['finite_tangent']['kind'],'partial')
        for d in ('2023-04-06','2023-09-29','2024-10-17'):
            self.assertEqual(by[d]['profiles']['finite_tangent']['kind'],'penumbral')
            self.assertEqual(by[d]['expected'],'none')

    def test_duration_and_time_separation(self):
        g=self.data['summary']['recent'];self.assertEqual(g['mb_shortcut']['matches'],49)
        self.assertLess(g['mb_shortcut']['lunar_duration_mae']['outer'],g['prior']['lunar_duration_mae']['outer'])
        self.assertLess(g['mb_shortcut']['lunar_duration_mae']['inner'],g['prior']['lunar_duration_mae']['inner'])
        self.assertEqual(g['mb_shortcut']['phase_mae'],g['prior']['phase_mae'])
        self.assertEqual(g['finite_tangent']['contacts_count'],22)
        self.assertGreater(g['finite_tangent']['time_translation_bound'],33)
        self.assertFalse(self.data['constants_changed'])
        for r in self.data['cases']:
            for q in r['profiles'].values():
                for e,v in q.get('contact_pairs',{}).items():
                    a,b={'penumbra':('P1','P4'),'outer':('U1','U4'),'inner':('U2','U3')}[e]
                    self.assertAlmostEqual(v['width_min'],q['contacts'][b]-q['contacts'][a],places=5)

    def test_exact_tangent_keeps_apex(self):
        r,k=cone_parameters(157.5,2205,400000,False,'straight')
        R,K=cone_parameters(157.5,2205,400000,False,'tangent')
        self.assertAlmostEqual(r/k,R/K,places=8)
        self.assertGreater(R,r);self.assertGreater(K,k)
