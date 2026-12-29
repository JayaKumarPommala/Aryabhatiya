"""Independent source reduction, solar type pattern and conditional constraints."""
import json
import unittest
from diagnostics import investigation
from pattern_audit import run, read, digest, cycles, solar_size, karna, jy, aj, QM

class SolarPattern(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stages=[]
        with investigation('test_solar_pattern',profile='ABH_ROOT',expected='frozen reproduction, no reference input until native loop closes') as log:
            def trace(stage,**detail):
                cls.stages.append(stage)
                log(stage,**detail)
            cls.a=json.loads(json.dumps(run(trace),allow_nan=False))

    def test_independent_arithmetic_and_replay(self):
        a=self.a
        self.assertEqual(a,read('validation/pattern.json'))
        self.assertEqual(a['freeze'],digest())
        self.assertTrue(a['no_observer'])
        self.assertEqual((a['phase_count'],a['case_count']),(49,10))
        self.assertEqual(self.stages[:51],['rational_cycles']+['native_independent']*49+['source_inverse_closure'])
        self.assertEqual(self.stages.count('reference_clock_inverse'),49)
        self.assertEqual(self.stages.count('chronological_interval_step'),98)
        self.assertEqual(self.stages.count('reference_constraint_step'),12)
        self.assertLess(a['max_phase_residual'],1e-7)
        for key in ('sun_deg','moon_deg','node_deg'):
            self.assertLess(a['max_replay'][key],1e-10)
        for key in ('sun_yojana','moon_yojana'):
            self.assertLess(a['max_replay'][key],1e-7)
        for mode,p in a['source_inverse'].items():
            self.assertAlmostEqual(p['recovered_node_count'],232226,places=6)
            self.assertAlmostEqual(p['recovered_apsis_count'],488219,places=6)
            self.assertLess(p['node_max_error'],1e-9)
            self.assertLess(p['apsis_max_error'],1e-9)
            self.assertEqual(a['profiles'][mode]['native_match'],39)
        old={r['k']:r['types'] for r in read('validation/intersection.json')['rows']}
        self.assertTrue(all(r['types']==old[r['k']] for r in a['rows']))

    def test_solar_threshold_pattern(self):
        a=self.a
        self.assertAlmostEqual(cycles()['steps'][2]['anomaly_advance_deg'],154.8966914586804)
        self.assertAlmostEqual(cycles()['steps'][2]['node_argument_advance_deg'],184.0201061000571)
        self.assertEqual([x['lunations'] for x in a['solar_sequence']],[6,5,6])
        p={r['id']:r for r in a['solar_pattern']}
        self.assertEqual([p[k]['central_type'] for k in ('SE09563','SE09564','SE09565','SE09566')],['total','annular','annular','total'])
        self.assertEqual([p[k]['native'] for k in ('SE09565','SE09566')],['none','none'])
        self.assertTrue(all(r['diameter_ratio']==14 and abs(r['apex_closure'])<1e-8 for r in p.values()))
        self.assertEqual(solar_size(dict(s=14*35000,mo=35000))['central_type'],'both')
        self.assertEqual(solar_size(dict(s=15*35000,mo=35000))['central_type'],'total')
        self.assertEqual(solar_size(dict(s=13*35000,mo=35000))['central_type'],'annular')

    def test_held_out_and_inverse_bound(self):
        a=self.a
        self.assertEqual(a['impossible_reference_cases'],['LE09707','SE09565','extra-2026-03-18','LE09709'])
        self.assertEqual(a['impossible_entire_rounding_interval'],14)
        self.assertEqual(a['impossible_all_reference_phases'],14)
        self.assertEqual(sum(r['clock_inverse']['impossible_entire_rounding_interval'] for r in a['cases']),4)
        for mode,p in a['profiles'].items():
            self.assertEqual(p['held_count'],dict(forced=22,possible=3))
            self.assertEqual(p['loo_count'],dict(forced=9,possible=1))
            self.assertEqual(p['shared_apsis_shift'],[])
            self.assertEqual(p['feasible_reference_cases'],6)
            self.assertEqual(p['feasible_types_with_free_node'],6)
            self.assertTrue(p['shared_node_shift_at_reference'])
            self.assertTrue(all(hi<0 for lo,hi in p['all_set']))
            self.assertEqual(len(p['trajectory']),49)
            self.assertEqual(p['trajectory'][-1]['all_so_far'],p['all_set'])
            self.assertTrue(all(r['expected'] in r['possible_types'] for r in p['held_2026']))
        for r in a['cases']:
            v=r['clock_inverse']
            for c in v['candidates']:
                self.assertLess(abs(c['manda_closure']),1e-9)
                self.assertTrue(all(not lo<=0<=hi for lo,hi in c['apsis_shift_rounded_clock_ranges']))
