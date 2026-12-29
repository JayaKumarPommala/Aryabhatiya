import json
import unittest
from unittest.mock import patch
from pathlib import Path
from fractions import Fraction as F
import canon as c
from combined_audit import digest
from kali_state_audit import Clock, source_counts, forward, PRIMARY, MODES, ROOT

class KaliStateAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/kali_state.json').read_text())
        cls.clock=Clock(source_counts())

    def test_cached_source_and_exact_quarter(self):
        self.assertEqual(self.d['counts'],self.clock.data)
        self.assertEqual(self.clock.angle(0,c.APSIS),F(90))
        self.assertEqual(self.clock.angle(0,-c.NODE),F(180))
        self.assertEqual(self.clock.angle(c.DAYS,c.APSIS),F(90))
        self.assertEqual(self.clock.angle(c.DAYS,-c.NODE),F(180))
        self.assertEqual(self.d['frozen_sha256'],digest())
        self.assertLess(self.d['max_track_error_deg'],1e-9)

    def test_no_reference_reads_in_forward(self):
        # The forward stage cannot read files at all (including NASA).
        with patch.object(Path,'read_text',side_effect=AssertionError('unexpected read')):
            rows=forward(self.clock,lambda *a,**kw:None)
        for p,profiles in rows.items():
            for mode in MODES:
                expected=self.d['periods'][p][mode]['rows']
                self.assertEqual(len(profiles[mode]),49)
                self.assertEqual([r['model'] for r in profiles[mode]],[r['model'] for r in expected])
                self.assertEqual([r['state'] for r in profiles[mode]],[r['state'] for r in expected])

    def test_preserve_all_failures(self):
        for p,matches,eclipses,wrong in (('transfer',40,1,3),('recent',39,0,4)):
            for mode in MODES:
                s=self.d['periods'][p][mode]['summary']
                self.assertEqual((s['matches'],s['eclipse_matches'],s['miss'],s['extra'],s['wrong_type']),
                                 (matches,eclipses,4,2,wrong))
        self.assertFalse(self.d['observational_initialization'] or self.d['observer']
                         or self.d['reference_used_before_predictions'])

    def test_target_unresolved(self):
        for r in self.d['target']:
            self.assertEqual((r['model'],r['expected']),('none','partial'))
            self.assertGreater(r['minima']['outer']['gap'],168)
            self.assertGreater(r['least_abs_shift_deg'],3.44)
            self.assertLess(r['residual_min'],-356)
            self.assertGreater(abs(r['beta_deg'])*60,r['at_syzygy_bands'][1]['beta_max_arcmin'])

    def test_mean_cycle_pattern(self):
        p=self.d['patterns']
        self.assertAlmostEqual(p['draconic_days'],27.21224811100391)
        self.assertAlmostEqual(p['repeats'][1]['node_axis_deg'],4.020106100057088)
        self.assertAlmostEqual(p['repeats'][-1]['lunar_anomaly_deg'],-3.006300785711751)
