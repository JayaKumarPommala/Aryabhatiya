"""Offline replay of the frozen pāta/vikṣepa investigation."""
import json
import unittest
from pata_audit import run, read, exact_node, linear_beta
from canon import NODE, DAYS, INCL
from diagnostics import investigation


class PataAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recent = read('validation/recent.json')
        with investigation('test_pata',profile='ABH_ROOT; source candidates and isolated reference controls',
                           expected='reproduce 49 phases without fit or external phase inputs') as log:
            cls.a = json.loads(json.dumps(run(cls.recent,read('validation/drift.json'),
                                     read('evidence/nasa_umbral_durations.json'),log),allow_nan=False))

    def test_exact_replay_and_constants(self):
        a=self.a
        self.assertEqual(a,read('validation/pata.json'))
        self.assertEqual((NODE,DAYS,INCL[1]),(232226,1577917500,4.5))
        self.assertEqual(exact_node(0),(180,180))
        self.assertEqual(a['phases'],49)
        self.assertEqual(len(a['cases']),10)
        self.assertLess(a['max_node_closure_deg'],1e-12)
        self.assertLess(a['max_argument_closure_deg'],1e-12)
        self.assertAlmostEqual(linear_beta(90),4.5)
        self.assertAlmostEqual(linear_beta(270),-4.5)
        self.assertLess(a['max_latitude_change_circle_arcmin'],0.167)

    def test_native_classifications(self):
        a=self.a
        expected=dict(match=39,miss=4,extra=2,type=4)
        for m in ('root','linear','individual','spherical_control','karna_control'):
            self.assertEqual(a['summary'][m],expected)
        self.assertEqual(a['summary']['mean_control'],dict(match=39,miss=2,extra=2,type=6))
        for r in a['cases']:
            self.assertEqual(r['models']['root']['kind'],r['prior_kind'])
            self.assertEqual(r['models']['individual']['kind'],r['prior_kind'])
            self.assertAlmostEqual(r['node_check']['latitude_linear'],-r['node_check']['opposite_node_latitude'])
            self.assertEqual(r['phase_ut'],next(x['phase_ut'] for x in self.recent['rows'] if x['k']==r['k']))
        self.assertTrue(all(r['models']['individual']['kind']!='uncertain' for r in a['rows']))
        for r in a['cases']:
            m=r['models']['individual']
            self.assertLessEqual(m['outer_lower_bound'],m['outer_gap']+1e-9)
            self.assertLessEqual(m['inner_lower_bound'],m['inner_gap']+1e-9)
        self.assertLess(a['max_separate_outer_change_arcmin'],0.186)
        self.assertLess(a['max_separate_inner_change_arcmin'],0.186)

    def test_reference_controls_and_observational_inverse(self):
        a=self.a
        self.assertEqual(a['reference_stage_matches'],dict(centre_only=8,centre_and_parallax=10,all_reference=10))
        fail=[r['id'] for r in a['cases'] if r['reference_controls']['centre_only']['kind']!=r['expected']]
        self.assertEqual(fail,['SE09565','SE09566'])
        self.assertEqual(a['inverse_controls']['count'],72)
        self.assertLess(a['inverse_controls']['max_beta_closure_arcmin'],1e-12)
        self.assertLess(abs(a['two_eclipse_control']['residual_deg_day']),1e-14)
        self.assertAlmostEqual(a['two_eclipse_control']['recovered_yuga_revolutions'],NODE,places=7)
        durations=[r['duration_inverse'] for r in a['cases'] if 'duration_inverse' in r]
        self.assertEqual(len(durations),4)
        self.assertLess(durations[0]['radicand'],0)
        self.assertIsNone(durations[0]['abs_latitude_arcmin'])
        self.assertTrue(all(len(d['quadrant_candidates'])==4 for d in durations[1:]))
