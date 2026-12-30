import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from kali_state_audit import ROOT
from lunar_seasonal_audit import native,compare,frozen,context
from season_clock_audit import seasonal
from tithi_clock_audit import fingerprint

class SeasonalTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_seasonal.json').read_text())

    def test_half_open_textual_boundaries(self):
        for lon,season,ayana in [(270,'Śiśira','Uttarāyaṇa'),(330,'Vasanta','Uttarāyaṇa'),
            (0,'Vasanta','Uttarāyaṇa'),(30,'Grīṣma','Uttarāyaṇa'),(90,'Varṣā','Dakṣiṇāyana'),
            (150,'Śarad','Dakṣiṇāyana'),(210,'Hemanta','Dakṣiṇāyana')]:
            s=seasonal(lon);self.assertEqual((s['rtu'],s['ayana']),(season,ayana))
        self.assertEqual(seasonal(89.999999)['ayana'],'Uttarāyaṇa')
        self.assertEqual(seasonal(269.999999)['ayana'],'Dakṣiṇāyana')

    def test_native_reference_and_pattern(self):
        d=self.d
        keys=('rows','source','recurrence_step','frozen_sha256','constants_changed',
              'baseline_changed','reference_before_prediction')
        p={k:d[k] for k in keys}
        self.assertEqual(fingerprint(p),d['predictions_sha256'])
        self.assertEqual(frozen(),p['frozen_sha256'])
        self.assertEqual(compare(p,lambda *a,**kw:None),{k:d[k] for k in
          ('comparisons','summary','cases','six_lunation_pairs','pairs_summary','matched_catalogue')})
        self.assertEqual((len(d['rows']),len(d['cases']),d['matched_catalogue']),(222,4,36))
        self.assertEqual(d['summary']['all']['total']['mismatches'],10)
        self.assertEqual([(s,v['mismatches']) for s,v in d['summary']['all']['rtu'].items() if v['mismatches']],
                         [('Vasanta',3),('Śarad',7)])
        self.assertEqual((d['pairs_summary']['count'],d['pairs_summary']['opposite']),(204,198))
        prior=json.loads((ROOT/'validation/lunar_manuscript.json').read_text())
        old={r['k']:r['profiles']['baseline'] for r in prior['rows']}
        for r in d['rows']:
            self.assertEqual(r['kind'],old[r['k']]['kind'])
            self.assertEqual(r['day'],old[r['k']]['day'])
            self.assertEqual(r['gaps'],{k:v['gap'] for k,v in old[r['k']]['edges'].items()})
            for e,points in r['edge_context'].items():
                self.assertIn('day',points)
                self.assertAlmostEqual(points['day']['signed_clearance'],r['gaps'][e],places=6)
                if points.get('first'):
                    self.assertAlmostEqual(points['first']['signed_clearance'],0,places=4)
                    self.assertAlmostEqual(points['last']['signed_clearance'],0,places=4)

    def test_blind_reproduction(self):
        wanted={r['anchor'] for r in self.d['cases']}
        read=Path.read_text
        def gate(p,*a,**kw):
            if 'validation' in p.parts or 'evidence' in p.parts:raise AssertionError('Premature reference')
            return read(p,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *a,**kw:None,only=wanted)
        self.assertEqual(p['rows'],[r for r in self.d['rows'] if r['anchor'] in wanted])
