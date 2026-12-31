import json, unittest
from lunar_obliquity_focus import ROOT,frozen,rotated,EDGES
from canon import OBLIQUITY,INCL
from lunar_manuscript_audit import WitnessClock
from kali_state_audit import source_counts
from evection_audit import second
from eclipse_pipeline_audit import signed_cone

class LunarObliquityFocusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_obliquity_focus.json').read_text())
    def test_frozen(self):
        d=self.d;s=d['summary']
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertEqual((OBLIQUITY,INCL[1]),(24,4.5))
        self.assertFalse(d['constants_changed'] or d['baseline_changed'] or d['repair_installed'] or d['reference_before_prediction'])
        self.assertEqual((s['phases'],s['native_matches'],s['transfers'],len(d['cases'])),(74,70,180,4))
        self.assertEqual(s['scans']['common_vcw']['matches'],70)
        self.assertEqual(s['scans']['common_vcw']['changed'],0)
        self.assertLess(s['max_common_gap_delta_yojana'],1e-8)
        self.assertLess(s['max_common_contact_delta_sec'],.001)
        self.assertEqual(len(d['groups']),8)
    def test_actual_wrong_boundary_invariant(self):
        cl=WitnessClock(source_counts(),'baseline')
        for z in self.d['cases']:
            e='penumbra' if z['expected']=='none' else 'outer'
            self.assertLess(z['native_edges'][e]['gap'],0)
            self.assertLess(z['profiles']['common_vcw']['edges'][e]['gap'],0)
            t=z['native_edges'][e]['day'];n=cl.state(t,'direct');A=second(n)['amplitude_yojana']
            for angle in (0,24,z['eps_deg'],90):
                # Full common rotation, independently at original minimum.
                a=rotated(n,A,angle,angle);b=rotated(n,A,24,24)
                for f in EDGES:self.assertAlmostEqual(a[f],b[f],places=8)
