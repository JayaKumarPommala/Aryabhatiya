import json, math
from unittest import TestCase
from lunar_inverse_geometry_audit import ROOT, EDGES, frozen, inverse, reference_partition, interval
from lunar_manuscript_audit import WitnessClock
from kali_state_audit import source_counts
from eclipse_pipeline_audit import signed_cone, literal_state, edge_result
from evection_audit import second

class InverseGeometryTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_inverse_geometry.json').read_text())
    def test_frozen_and_control_counts(self):
        d=self.d
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['constants_changed']);self.assertFalse(d['baseline_changed'])
        self.assertFalse(d['reference_before_prediction'])
        self.assertEqual(len(d['rows']),1237)
        g=d['groups']['century']
        self.assertEqual((g['extended_matches'],g['baseline_umbral_matches'],g['literal_umbral_matches']),(1170,1206,1206))
        for r in d['rows']:
            self.assertEqual(r['literal_kind'],'none' if r['kind']=='penumbral' else r['kind'])
        self.assertFalse(g['common_moon_interval']['feasible'])
        self.assertTrue(all(not v['feasible'] for v in g['normal_offset_intervals'].values()))
        self.assertFalse(d['groups']['0']['common_moon_interval']['feasible'])
    def test_four_inverse_contacts(self):
        d=self.d;cl=WitnessClock(source_counts(),'baseline')
        raw=json.loads((ROOT/'validation/kaksa_karna.json').read_text())
        cases={r['k']:r for r in raw['cases']}
        for r in d['cases']:
            i=r['inverse'];t=cases[r['k']]['day'];amp=second(cl.state(t,'direct'))['amplitude_yojana']
            a=signed_cone(cl.state(i['day'],'direct'),amp);v=inverse(a,r['edge'])
            for k in ('gap','solar_scale','moon_scale','theta_deficit_arcmin'):
                self.assertAlmostEqual(v[k],i[k],places=9)
            self.assertAlmostEqual(i['moon_scale']*(i['gap']+i['C'])-i['C'],0.,places=8)
            lit=edge_result(lambda t:literal_state(cl.state(t,'direct'),amp)['outer'],t)
            self.assertAlmostEqual(lit['gap'],r['literal_outer']['gap'],places=9)
        self.assertGreater(d['solar_conflict']['lower'],1.47)
        self.assertLess(d['solar_conflict']['upper'],.856)
    def test_reference_partition(self):
        p=self.d['reference_partition']
        self.assertEqual(p,reference_partition(self.d['cases']))
        self.assertAlmostEqual(p['native_gap_yojana']+sum(p['contributions_yojana'].values()),p['reference_gap_yojana'],places=10)
        self.assertEqual([r['terms'] for r in p['combinations'] if r['clears']],[['shadow','disc'],['axis','shadow','disc']])
