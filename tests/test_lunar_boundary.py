from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import json
from lunar_boundary_audit import native,compare,frozen,intersect,intervals
from tithi_clock_audit import fingerprint
from kali_state_audit import ROOT

class LunarBoundaryTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_boundary.json').read_text())

    def test_blind_native_replay(self):
        original=Path.read_text
        def gate(path,*a,**kw):
            if 'evidence' in path.parts or 'validation' in path.parts:
                raise AssertionError('Reference read before native freeze: '+str(path))
            return original(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *a,**kw:None)
        self.assertEqual(fingerprint(p),self.d['predictions_sha256'])
        self.assertEqual(frozen(),self.d['frozen_sha256'])
        for k,v in compare(p,lambda *a,**kw:None).items():
            self.assertEqual(v,self.d[k])

    def test_intervals_and_control_elimination(self):
        self.assertEqual(intersect([intervals(0,20),[[-10,10]]]),[])
        self.assertEqual(len(self.d['rows']),74)
        self.assertEqual(self.d['local_common_intervals_deg'],[])
        self.assertEqual(len(self.d['global_necessary_intervals_deg']),2)
        self.assertEqual(self.d['control_intersection_deg'],[])
        self.assertEqual(len(self.d['control_eliminators']),4)
        self.assertEqual([r['nearest_node_displacement_deg']>0 for r in self.d['cases']],[True,False,True,False])
        self.assertLess(self.d['max_linear_height_difference_yojana'],1e-8)
        self.assertLess(self.d['max_exact_height_change_yojana'],.292)

    def test_no_promotion(self):
        d=self.d
        self.assertEqual([d['summary'][k]['all_matches'] for k in ('full','literal_latitude','mb_latitude','mb_both')],[70,70,70,69])
        self.assertEqual(d['summary']['mb_latitude']['repaired'],2)
        self.assertEqual(d['summary']['mb_latitude']['regressed'],2)
        self.assertTrue(all(v['recent_matches']==25 for v in d['summary'].values()))
        self.assertEqual(d['sector_risk']['near_boundary'],7)
        self.assertEqual(d['sector_risk']['outside_sector_boundary'],0)
        self.assertFalse(d['constants_changed'])
        self.assertFalse(d['controls_installed'])
        self.assertFalse(d['reference_before_predictions'])
