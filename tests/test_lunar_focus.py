import json,unittest,math,hashlib
from lunar_focus_audit import ROOT,frozen,attribution,ratio,unratio,gap,ratio_swap
from pattern_audit import QS,SR
from intersection_audit import RE

class LunarFocusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_focus.json').read_text())
    def test_native_freeze_complete(self):
        d=self.d;s=d['summary']
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['constants_changed'] or d['baseline_changed'] or d['reference_before_prediction'] or d['repair_installed'])
        self.assertEqual((s['phases'],s['cases'],s['source_profile_evaluations'],s['transfers']),(74,4,592,180))
        self.assertEqual((s['native_matches'],s['native_umbral_matches'],s['geometric_matches'],s['enlarged_matches'],s['geometric_cases_agree']),(70,73,73,74,4))
        self.assertEqual(len(d['season_groups']),8)
        self.assertEqual([x['rows'] for x in d['overlaps']],[241,245])
        self.assertTrue(all(x['max_km']==0 for x in d['overlaps']))
        for k,v in d['data_sha256'].items():
            self.assertEqual(hashlib.sha256((ROOT/f'evidence/geocentric_quarter_{k}.json').read_bytes()).hexdigest(),v)
    def test_source_and_reference_gate(self):
        d=self.d
        s={v['name']:v for v in d['source_results']};r={v['name']:v for v in d['reference_controls']}
        self.assertEqual(s['strict_original']['matches'],61)
        self.assertEqual(s['historical_literal']['matches'],73)
        self.assertEqual(s['suryadeva_quadrant_karna']['matches'],70)
        self.assertEqual(len(s['suryadeva_quadrant_karna']['regressions']),2)
        self.assertEqual((r['latitude']['matches'],len(r['latitude']['repairs']),len(r['latitude']['regressions'])),(73,3,0))
        self.assertEqual((r['latitude_solar_joint']['matches'],len(r['latitude_solar_joint']['repairs']),len(r['latitude_solar_joint']['regressions'])),(71,4,3))
        self.assertLess(d['summary']['max_partition_closure'],1e-12)
        self.assertLess(d['summary']['max_phase_order_difference_sec'],.04)
    def test_geometry_and_source_scale(self):
        d=self.d
        # Source triangle inequality: even allowing both legs to attain R,
        # K/R <= sqrt(2)/(1-q); common yojana conversion cannot alter S/RE.
        bound=math.sqrt(2)*float(SR)/(1-float(QS))/RE
        self.assertAlmostEqual(bound,1286.237455,places=5)
        for r in d['rows']:
            a,b=r['native_phase'],r['reference_phase']
            self.assertLess(a[3],bound)
            self.assertGreater(b[3],bound*17)
            for x,y in zip(a,unratio(ratio(a))):self.assertAlmostEqual(x,y,places=9)
            for e,q in r['ratio_attribution'].items():
                self.assertAlmostEqual(sum(q['parts'].values()),q['change'],places=12)
            # All-solar grouped endpoints equal the simultaneous raw
            # solar distance and solar diameter swap.
            z=ratio_swap(a,b,24)
            for i in (3,4):self.assertAlmostEqual(z[i],b[i],places=9)
        for c in d['cases']:
            self.assertLess(c['native_min_gap'],0)
            self.assertGreater(c['reference_min_gap'],0)
            self.assertGreater(c['required']['required_axis_increase_arcmin'],0)
            self.assertLess(abs(c['required']['node_closure']),1e-8)
            for root in c['mandocca_inverse']['bracketed_roots']:
                self.assertLess(abs(root['distance_residual']),1e-9)
                self.assertGreater(abs(root['longitude_residual_arcmin']),1)
