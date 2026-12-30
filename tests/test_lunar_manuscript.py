import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from lunar_manuscript_audit import native, compare, frozen, jya, arc, manda, PROFILES
from kali_state_audit import ROOT
from pattern_audit import J, STEP, QS, QM
from tithi_clock_audit import fingerprint

class ManuscriptTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_manuscript.json').read_text())

    def test_frozen_ledger_and_reference(self):
        d=self.d
        keys=('rows','profiles','manuscripts','sources','quadrant_grid','recurrence_step',
              'frozen_sha256','constants_changed','baseline_changed','reference_before_prediction')
        p={k:d[k] for k in keys}
        self.assertEqual(fingerprint(p),d['predictions_sha256'])
        self.assertEqual(frozen(),p['frozen_sha256'])
        # JSON round-trip for list vs tuple representations.
        self.assertEqual(compare(p,lambda *a,**k:None),{k:d[k] for k in
                        ('summary','cases','comparisons','threshold','matched_catalogue')})
        self.assertEqual(len(d['rows']),222)
        self.assertEqual(len(d['cases']),4)
        self.assertEqual(d['matched_catalogue'],36)
        self.assertFalse(d['constants_changed'] or d['baseline_changed'] or d['reference_before_prediction'])
        for j,score in (('-1',70),('0',70),('1',72)):
            self.assertEqual(d['summary'][j]['baseline']['matches'],score)
        s=d['summary']['0']['suryadeva_quadrant_karna']
        self.assertEqual((s['matches'],len(s['repairs']),len(s['regressions'])),(70,2,2))
        self.assertEqual(d['summary']['1']['suryadeva_quadrant_karna']['matches'],69)
        prior=json.loads((ROOT/'validation/lunar_revolution.json').read_text())
        old={r['k']:r for rs in prior['comparisons'].values() for r in rs}
        for r in d['comparisons']:
            self.assertEqual(r['profiles']['baseline']['kind'],old[r['k']]['historical'])
            for e,v in r['profiles']['baseline']['gaps'].items():
                self.assertAlmostEqual(v,old[r['k']]['gaps'][e],places=6)

    def test_blind_native_reproduction(self):
        wanted={self.d['rows'][0]['anchor'],*(r['anchor'] for r in self.d['cases'])}
        read=Path.read_text
        def gate(path,*a,**kw):
            if 'validation' in path.parts or 'evidence' in path.parts:
                raise AssertionError('Premature reference read')
            return read(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *a,**kw:None,only=wanted)
        self.assertEqual(p['rows'],[r for r in self.d['rows'] if r['anchor'] in wanted])

    def test_quadrant_and_taxonomy(self):
        for i,y in enumerate(J):
            self.assertEqual(jya(float(STEP)*i),y)
            self.assertEqual(arc(y),float(STEP)*i)
        for q in (QS,QM):
            for a in range(0,91):
                self.assertEqual(manda(a,q),manda(a,q,False))
            for a in (0,90,180,270,360):
                self.assertAlmostEqual(manda(a,q),manda(a+360,q),places=12)
        t=self.d['threshold']
        self.assertFalse(t['source_authorized'])
        self.assertEqual((len(t['false_positives']),len(t['true_positives']),len(t['umbral_mismatches'])),(7,4,2))
        self.assertEqual(t['one_eighth_suppressed'],4)
        self.assertLess(t['diagnostic_lower_exclusive'],t['diagnostic_upper_inclusive'])
