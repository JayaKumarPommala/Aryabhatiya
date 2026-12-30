import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from kali_state_audit import ROOT,source_counts
from lunar_revolution_audit import native,compare,frozen,recurrence
from tithi_clock_audit import fingerprint

class LunarRevolutionTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_revolution.json').read_text())

    def test_exact_recurrence(self):
        q=recurrence(source_counts(),lambda *a,**kw:None)
        self.assertEqual(q,self.d['recurrence'])
        self.assertEqual(q['chosen']['lunations'],223)
        self.assertEqual(q['joint_exact_lunations'],q['synodic_count'])
        self.assertNotEqual(q['chosen']['node_axis_deg'],0)
        self.assertNotEqual(q['chosen']['lunar_anomaly_deg'],0)

    def test_frozen_ledger_and_all_references(self):
        d=self.d
        keys=('rows','sources','recurrence','frozen_sha256','constants_changed','baseline_changed','reference_before_prediction')
        p={k:d[k] for k in keys}
        self.assertEqual(fingerprint(p),d['predictions_sha256'])
        self.assertEqual(frozen(),p['frozen_sha256'])
        self.assertEqual(compare(p,lambda *a,**kw:None),{k:d[k] for k in ('summary','cases','comparisons')})
        self.assertEqual(d['summary']['total_phases'],222)
        self.assertEqual(d['summary']['matched_catalogue_events'],36)
        self.assertEqual(d['summary']['cycles']['0']['historical_matches'],70)
        self.assertEqual(len(d['cases']),4)
        self.assertLess(d['summary']['max_gap_closure'],1e-7)
        self.assertLess(d['summary']['max_transfer_closure_deg'],1e-8)
        self.assertFalse(d['baseline_changed'])
        self.assertFalse(d['constants_changed'])

    def test_native_blind_reproduction(self):
        d=self.d;wanted={d['rows'][0]['k'],*(x['k'] for x in d['cases'])}
        read=Path.read_text
        def gate(path,*a,**kw):
            if 'validation' in path.parts or 'evidence' in path.parts:
                raise AssertionError('Premature reference access')
            return read(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *a,**kw:None,only=wanted)
        self.assertEqual(p['rows'],[x for x in d['rows'] if x['k'] in wanted])
