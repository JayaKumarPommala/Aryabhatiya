import json, unittest
from fractions import Fraction as F
from suryadeva_epoch_audit import ROOT, frozen, rebased, meridian_shadow_inverse, shadow, fingerprint
from kali_state_audit import Clock, source_counts
from canon import EPOCH_UT

class SuryadevaEpochTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/suryadeva_epoch.json').read_text())
    def test_seal_and_frozen(self):
        d=self.d
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['constants_changed'] or d['baseline_changed'] or d['nasa_labels_before_prediction'] or d['inputs_are_raw_observations'])
        self.assertEqual(d['prediction_sha256'],fingerprint({k:d[k] for k in (
            'epoch','anchors','long_anchors','rows','positions','actual_contact')}))
        self.assertEqual((d['summary']['phases'],d['summary']['reference_eclipses'],len(d['transfers'])),(74,12,180))
        self.assertEqual(len(d['groups']),8)
    def test_exact_checkpoint_state_and_prior_schedule(self):
        d=self.d;cl=Clock(source_counts())
        k=F(d['epoch']['day_exact']);a=list(map(F,d['epoch']['exact_angles']))
        self.assertEqual(a,[F(0),F(1404,5),F(357,10),F(1761,5)])
        for z in d['long_anchors']:
            self.assertEqual(rebased(cl,F(z['anchor_jd'])-F(EPOCH_UT),k,a),z['native_499_rebased_angles_deg'])
            self.assertLessEqual(z['solar_window_days'],730)
        self.assertEqual(sum(z['solar_window_complete'] for z in d['long_anchors']),52)
        for r in d['rows']:
            self.assertGreater(r['profiles']['suryadeva_long']['lead_days'],4)
    def test_shadow_inverse(self):
        for x in (-24,-17,0,16,23.5,24):
            p=shadow(x)
            self.assertAlmostEqual(meridian_shadow_inverse(p['shadow_height_ratio'],24),x,places=10)
    def test_results_and_impossible_contact(self):
        d=self.d;s=d['summary']['profiles']
        self.assertEqual(d['summary']['native_matches'],70)
        self.assertEqual((s['frozen_first_state']['matches'],s['frozen_first_state']['literal_matches']),(56,61))
        self.assertEqual((s['suryadeva_long']['matches'],s['suryadeva_long']['literal_matches']),(68,71))
        self.assertEqual(s['suryadeva_long']['original_repairs'],[])
        self.assertEqual(len(s['suryadeva_long']['regressions']),2)
        self.assertLess(d['actual_contact']['radicand'],0)
        self.assertEqual(d['actual_contact']['branches'],[])
        self.assertEqual(d['actual_contact_comparison'],[])
