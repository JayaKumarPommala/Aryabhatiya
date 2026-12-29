"""Reproduce all source-rule profiles, controls, witnesses and source inverses."""
import json
import unittest
from collections import Counter
from combined_audit import run, read, digest
from diagnostics import investigation

class CombinedAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with investigation('test_combined',profile='ABH_ROOT',expected='exact replay, all prior kernels frozen') as log:
            cls.a=json.loads(json.dumps(run(log),allow_nan=False))

    def test_replay(self):
        a=self.a
        self.assertEqual(a,read('validation/combined.json'))
        self.assertEqual(a['freeze'],digest())
        self.assertEqual((a['native_profiles'],a['source_profiles'],a['phases'],a['classifications']),(24,12,49,1176))
        self.assertEqual(a['best_native_matches'],39)
        self.assertFalse(a['any_perfect'])
        for p in a['profiles'].values():
            self.assertLess(p['max_phase_residual_deg'],1e-7)
            if p['accepted']:self.assertEqual(p['counts'],dict(match=39,miss=4,extra=2,type=4,uncertain=0))
        case=next(x for x in a['cases'] if x['id']=='LE09708')
        self.assertEqual(case['accepted_types'],['partial'])
        self.assertGreater(case['interior_range'][0],0)
        self.assertEqual(case['profiles']['eccentric/first_pass/linear/separate']['kind'],'total')
        self.assertEqual(case['profiles']['eccentric/refined/linear/separate']['kind'],'partial')

    def test_native_witness_and_contacts(self):
        a=self.a
        self.assertEqual(a['local_count'],48)
        for r in a['local']:
            self.assertEqual(r['phase_status'],'converged')
            self.assertEqual(r['witness_kind'],r['direct_contact_screen'])
            self.assertGreater(r['witness_altitude_sine'],0)
            self.assertLess(r['witness_outer_gap'],0)
            self.assertGreater(r['witness_covered_fraction'],.125)
            self.assertLess(abs(r['phase_residual_arcmin']),1e-6)
        cs=[v for r in a['local'] for v in r['contacts'].values()]
        self.assertEqual(Counter(v['status'] for v in cs),Counter({'converged':168,'imaginary chord':24}))
        self.assertLess(max(abs(v['gap_arcmin']) for v in cs if v['status']=='converged'),1e-6)

    def test_historical_and_inverse(self):
        a=self.a
        self.assertEqual(a['reference_samples'],531)
        self.assertEqual(len(a['windows']),29)
        for k in ('node_exact_error','node_sun_exact_error','shadow_closure'):
            self.assertLess(a['error_max'][k],1e-10)
        for k in ('sun_karna_closure','moon_karna_closure'):
            self.assertLess(a['error_max'][k],1e-9)
        self.assertLess(a['profiles']['eccentric_complement/refined/inverse/common']['max_phase_shift_min'],3.5)
        self.assertGreater(a['profiles']['eccentric/refined/inverse/common']['max_phase_shift_min'],90)
        self.assertEqual(a['reference_inverse']['triple_combinations'],64)
        self.assertAlmostEqual(a['reference_inverse']['min_triple_offset_spread_deg'],.7204199506730333)
        self.assertLess(a['reference_inverse']['constraints'][0]['radicand'],0)
        for r in a['native_inverse']:
            self.assertEqual(r['clocks'][0]['actual_quadrant'],r['clocks'][0]['inferred_quadrant'])
        r=a['native_inverse'][0]['clocks'][1]
        self.assertNotEqual(r['actual_quadrant'],r['inferred_quadrant'])
