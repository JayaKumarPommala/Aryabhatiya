import json,unittest
from lunar_displacement_audit import ROOT, frozen, margin_budget, displacement
class LunarDisplacementTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_displacement.json').read_text())
    def test_frozen_and_coverage(self):
        d=self.d;s=d['summary']
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(d['constants_changed'] or d['baseline_changed'] or d['repair_installed'] or d['reference_before_prediction'])
        self.assertEqual((s['phases'],s['matches'],s['matched_landmarks'],s['transfers']),(74,70,222,180))
        self.assertEqual((s['vector_phases'],s['discrepancies_with_vectors']),(50,0))
        self.assertEqual((s['geometric_vs_catalogue_agreement'],s['enlarged_vs_catalogue_agreement']),(49,50))
        self.assertEqual((s['native_stage_matches'],s['geometric_stage_matches'],s['enlarged_stage_matches'],s['stage_count']),(2,6,6,8))
        self.assertEqual(len(d['season_groups']),8)
    def test_displacement(self):
        d=self.d;s=d['summary']
        for k in ('new','full'): self.assertEqual(s['delay_statistics'][k]['first']['late'],74)
        self.assertAlmostEqual(s['interval_statistics']['new_full']['mean'],1.60119836,places=6)
        self.assertLess(s['max_displacement_closure_arcmin'],1e-8)
        for r in d['phase_rows']:
            z=displacement(r['landmarks']['new']['state'],r['landmarks']['full']['state'])
            self.assertAlmostEqual(z['first_increment'],r['intervals']['new_full']['first_increment'],places=9)
    def test_geometry_and_partition(self):
        d=self.d;s=d['summary']
        self.assertLess(s['max_phase_interpolation_difference_sec'],.04)
        self.assertLess(s['max_contact_interpolation_difference_sec'],.04)
        self.assertLess(s['max_held_out_phase_arcmin'],.005)
        for r in d['vector_rows']:
            self.assertEqual(r['matched_phase_budget'],margin_budget(r['native_at_own_phase'],r['geometry_reference']['at_phase']))
            for step in r['direct_grid']:
                self.assertEqual('edges' in step['native'],step['shadow_applicable'])
        for z in d['duration_partition']:
            self.assertAlmostEqual(z['native_min']-z['nasa_min'],z['native_minus_geometric_min']+z['geometric_minus_enlarged_min']+z['enlarged_minus_nasa_min'],places=9)
        self.assertAlmostEqual(d['measured'][0]['native_delay_min'],31.220,places=3)
        self.assertLess(max(abs(z['enlarged_delay_min']) for z in d['measured']),1.1)
