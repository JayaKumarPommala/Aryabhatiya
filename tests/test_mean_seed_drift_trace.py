import unittest
import swisseph as swe
from aryabhatiya import calendar_jd, delta
from mean_node_apogee_seed_audit import seeds, state
from mean_seed_drift_trace import find_bracketed, swiss_phase, metrics

class DriftTraceTests(unittest.TestCase):
    def test_geometric_phase_roots_and_seed_ablation(self):
        seed=seeds()
        for d in ('2009-07-22T00:00:00Z','2020-06-21T00:00:00Z'):
            t=calendar_jd(d)
            roots=list(find_bracketed(lambda j:swiss_phase(j,0),t,t+1))
            self.assertEqual(len(roots),1)
            q={p:state(roots[0],p,seed) for p in ('native','node_only','apogee_only','both')}
            self.assertAlmostEqual(q['native']['phase'],q['node_only']['phase'],places=10)
            self.assertAlmostEqual(q['apogee_only']['phase'],q['both']['phase'],places=10)
            self.assertAlmostEqual(delta(q['both']['pata']-q['native']['pata']),seed['node_offset'],places=9)
            self.assertAlmostEqual(delta(q['both']['mandocca']-q['native']['mandocca']),seed['apogee_offset'],places=9)
            self.assertGreater(abs(q['node_only']['beta']-q['native']['beta']),.5)
    def test_metrics(self):
        self.assertEqual(metrics([-2,1])['mae'],1.5)
        self.assertEqual(metrics([-2,1])['mean_signed'],-.5)

if __name__=='__main__':unittest.main()
