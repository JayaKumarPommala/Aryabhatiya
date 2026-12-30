import json
import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from calculation_trace import trace_calculations
from eclipse_pipeline_audit import native, compare, frozen, source_contact_checks
from eclipse_backend_trace import backend_trace
from eclipse_term_trace import native_terms, reference_terms
from tithi_clock_audit import fingerprint
from kali_state_audit import ROOT
from pattern_audit import jy

class PipelineTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/eclipse_pipeline.json').read_text())

    def test_logging_is_opt_in_and_restored(self):
        events=[];before=sys.getprofile()
        with self.assertRaises(ValueError):
            with trace_calculations(lambda stage,**v:events.append((stage,v)),label='test',samples=1) as c:
                self.assertEqual(jy(0),0)
                self.assertEqual(jy(90),3438)
                raise ValueError('intentional')
        self.assertIs(sys.getprofile(),before)
        self.assertEqual(c['pattern_audit.jy'],2)
        self.assertEqual(len([v for stage,v in events if stage=='calculation_return' and v['kernel']=='pattern_audit.jy']),1)
        self.assertEqual(events[-1][0],'calculation_trace_coverage')

    def test_reviewed_native_hash_and_reference(self):
        d=self.d
        keys=('rows','sources','counts','frozen_sha256','coverage','constants_changed','baseline_changed',
              'reference_before_prediction','source_contact_checks','backend','term_rows','term_prediction_sha256')
        p={k:d[k] for k in keys}
        self.assertEqual(fingerprint(p),d['predictions_sha256'])
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertEqual(compare(p,lambda *a,**kw:None),{k:d[k] for k in ('comparisons','summary','cases','saturated')})
        self.assertEqual(source_contact_checks(p,lambda *a,**kw:None),p['source_contact_checks'])
        self.assertEqual(fingerprint(p['term_rows']),p['term_prediction_sha256'])
        self.assertEqual(reference_terms(p['term_rows'],lambda *a,**kw:None),{k:d[k] for k in ('term_comparisons','term_summary')})
        self.assertEqual(d['term_summary']['6']['matches'],72)
        self.assertGreater(d['term_summary']['6']['phase_mae_min'],200)
        self.assertEqual(d['summary']['baseline_matches'],144)
        self.assertEqual(d['summary']['recent_matches'],49)
        self.assertEqual(d['summary']['signed_matches'],70)
        self.assertEqual(len(d['cases']),4)
        self.assertLess(d['summary']['max_contact_difference_sec'],.01)
        self.assertGreater(d['summary']['saturated_minima'],0)
        self.assertFalse(d['constants_changed'])
        self.assertFalse(d['baseline_changed'])

    def test_blind_native_and_backend(self):
        d=self.d
        # Include a no-eclipse, a deep eclipse, all four failures, and a solar phase.
        wanted={d['rows'][0]['k'],d['rows'][1]['k'],*(r['k'] for r in d['cases'])}
        original=Path.read_text
        def gate(path,*a,**kw):
            if 'validation' in path.parts or 'evidence' in path.parts:raise AssertionError('Reference opened before freeze')
            return original(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *a,**kw:None,only=wanted)
            n=backend_trace(lambda *a,**kw:None,only=wanted)
            terms=native_terms(lambda *a,**kw:None,only={k for k in wanted if k%2})
        self.assertEqual(p['rows'],[r for r in d['rows'] if r['k'] in wanted])
        self.assertEqual(n['rows'],[r for r in d['backend']['rows'] if r['k'] in wanted])
        self.assertEqual(terms,[r for r in d['term_rows'] if r['k'] in wanted])
        self.assertIn('gola.root',p['coverage'])
        self.assertIn('eclipse_pipeline_audit.independent_root',p['coverage'])
        self.assertIn('aryabhatiya.Engine.longitude',n['coverage'])
