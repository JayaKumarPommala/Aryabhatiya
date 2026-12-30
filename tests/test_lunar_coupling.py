import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from kali_state_audit import ROOT
from lunar_coupling_audit import native,compare,frozen,attribution
from tithi_clock_audit import fingerprint

class LunarCouplingTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_coupling.json').read_text())

    def test_ledger_and_reference(self):
        d=self.d
        keys=('rows','sources','frozen_sha256','constants_changed','baseline_changed','reference_before_prediction')
        p={k:d[k] for k in keys}
        self.assertEqual(fingerprint(p),d['predictions_sha256'])
        self.assertEqual(frozen(),p['frozen_sha256'])
        self.assertEqual(compare(p,lambda *a,**kw:None),{k:d[k] for k in ('comparisons','cases','summary')})
        self.assertEqual(d['summary']['matches'],70)
        self.assertEqual(len(d['cases']),4)
        self.assertLess(d['summary']['max_node_closure_deg'],1e-9)
        self.assertLess(d['summary']['max_attr_closure_yojana'],1e-8)
        self.assertFalse(d['baseline_changed'])
        self.assertFalse(d['constants_changed'])

    def test_attribution_interaction(self):
        a=attribution({i: float((i&1 and 2 or 0)+(i&2 and 3 or 0)+(i&3==3 and 4 or 0)) for i in range(8)})
        self.assertEqual(a['terms'],{'moon_mean':4.,'mandocca':5.,'pata':0.})
        self.assertAlmostEqual(a['closure'],0.)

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
