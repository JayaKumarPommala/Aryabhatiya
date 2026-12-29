"""Frozen no-observer eclipse intersection and inverse regression tests."""
import json
import unittest
from diagnostics import investigation
from intersection_audit import run, read, digest, cone_distance, cone_geometry, kind

class IntersectionAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stages=[]
        with investigation('test_intersection',profile='ABH_ROOT',expected='frozen replay and node constraints') as log:
            def trace(stage,**detail):
                cls.stages.append(stage)
                log(stage,**detail)
            cls.a=json.loads(json.dumps(run(trace),allow_nan=False))

    def test_replay_and_freeze(self):
        a=self.a
        self.assertEqual(a,read('validation/intersection.json'))
        self.assertEqual(a['freeze'],digest())
        self.assertEqual((a['phase_count'],a['case_count']),(49,10))
        self.assertTrue(a['no_observer'])
        for mode in a['models']:
            self.assertEqual(a['counts'][mode],dict(match=39,miss=4,extra=2,type=4))
            self.assertTrue(all(r['types'][mode]==r['native_prior'] for r in a['rows']))
        self.assertLess(a['independent_node_closure_deg'],1e-10)
        self.assertLess(a['node_crossing_closure_deg'],1e-7)
        self.assertLess(a['full_circle_inverse_check_deg'],1e-10)
        self.assertEqual(self.stages[:49],['native_intersection']*49)
        self.assertEqual(self.stages.count('inverse_shift_constraint'),98)
        self.assertEqual(self.stages.count('reverse_case'),10)

    def test_cone_geometry(self):
        self.assertEqual(cone_distance(5,2,10,1,'umbra'),0)
        self.assertEqual(cone_distance(5,2,10,1,'penumbra'),0)
        self.assertEqual(cone_distance(15,2,10,1,'antumbra'),0)
        self.assertAlmostEqual(cone_distance(15,0,10,1,'umbra'),5)
        self.assertAlmostEqual(cone_distance(5,0,10,1,'antumbra'),5)
        # At the axis the native radius determines containment, and moving
        # far enough away necessarily eliminates both solar and lunar overlap.
        for solar in (True,False):
            g=cone_geometry(450000,35000,0 if solar else 180,0,solar)
            self.assertIn(kind(g['gaps'],solar),('total','annular','both'))
            g=cone_geometry(450000,35000,0 if solar else 180,4.5,solar)
            self.assertEqual(kind(g['gaps'],solar),'none')

    def test_reverse_constraints(self):
        d=self.a
        for mode,arr in d['common_shift_constraints'].items():
            lo,hi=arr['ten_cases'][0]
            self.assertLess(lo,hi)
            self.assertLess(hi,0)
            a,b=arr['all_phases'][0]
            self.assertTrue(lo<=a<b<=hi)
            for row in d['cases']:
                intervals=row['reverse'][mode]['allowed_shifts_deg']
                self.assertTrue(any(l<=a<=b<=h for l,h in intervals))
        self.assertLess(d['common_shift_constraints']['linear']['all_phases'][0][1],
                        d['common_shift_constraints']['inverse']['all_phases'][0][0])
        for mode in d['models']:
            v=[r['reference_clock_inverse'][mode] for r in d['cases']]
            self.assertEqual(sum(not r['candidates'] for r in v),4)
            self.assertEqual(sum(len(r['candidates']) for r in v),12)
            for r in v:
                if not r['candidates']:
                    self.assertGreater(abs(r['required_manda_deg']),r['manda_limit_deg'])
                for c in r['candidates']:
                    self.assertGreater(abs(c['apsis_difference_deg']),1e-6)
                    self.assertLess(abs(c['closure_deg']),1e-8)
            self.assertEqual(sum(c['kind']==r['expected'] for r in d['cases']
                for c in r['reference_clock_inverse'][mode]['candidates']),1)
