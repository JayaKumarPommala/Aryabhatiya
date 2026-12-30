import csv
import json
from collections import Counter
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from lunar_season_migration_audit import ROOT, native, frozen

class MigrationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_season_migration.json').read_text())
    def test_catalogue_and_inherited_windows(self):
        d=self.d
        cat=list(csv.DictReader((ROOT/'evidence/nasa_lunar_century.csv').read_text().splitlines()))
        self.assertEqual([r['id'] for r in cat],[f'LE{x:05d}' for x in range(9651,9879)])
        self.assertEqual(Counter(r['kind'] for r in cat),{'penumbral':86,'partial':57,'total':85})
        oldcat={r['id']:r for r in cat}
        for r in csv.DictReader((ROOT/'evidence/nasa_lunar_recurrence.csv').read_text().splitlines()):
            self.assertEqual(r,oldcat[r['id']])
        self.assertEqual(frozen(),d['frozen_sha256'])
        prior=json.loads((ROOT/'validation/lunar_seasonal.json').read_text())
        lookup={r['k']:r for r in d['rows']}
        for p in prior['comparisons']:
            r=lookup[p['k']]
            self.assertEqual((p['kind'],p['expected'],p['rtu'],p['ayana'],p['gaps']),
                             (r['kind'],r['expected'],r['rtu'],r['ayana'],r['gaps']))
    def test_migration_threshold_controls(self):
        d=self.d
        self.assertEqual((d['matched_catalogue'],len(d['rows']),len(d['cases'])),(228,1237,67))
        self.assertEqual(d['groups']['all']['total']['matches'],1170)
        self.assertEqual([(k,v['mismatches']) for k,v in d['groups']['all']['rtu'].items()],
            [('Śiśira',21),('Vasanta',12),('Grīṣma',2),('Varṣā',10),('Śarad',12),('Hemanta',10)])
        self.assertEqual(d['proximity']['all']['near']['mismatches'],67)
        self.assertEqual(d['proximity']['all']['far']['matches'],1016)
        self.assertEqual(Counter((r['expected'],r['kind']) for r in d['cases']),
          {('none','penumbral'):36,('penumbral','partial'):27,('partial','total'):1,('total','partial'):3})
        self.assertEqual(sum(len(r['wrong_edges']) for r in d['cases']),67)
        self.assertAlmostEqual(d['cycle']['half_eclipse_year_days'],173.31273754861908)
        self.assertEqual(len(d['overlap_rows']),228)
        for r in d['overlap_rows']:
            self.assertAlmostEqual(r['delta_p']-r['delta_u'],r['delta_width'],places=12)
        for v in d['overlap_summary'].values():
            self.assertGreater(v['mean_p'],0);self.assertGreater(v['mean_u'],0)
    def test_native_blind_subset(self):
        d=self.d; wanted={r['k'] for r in d['cases'][::17]}
        read=Path.read_text
        def gate(p,*a,**kw):
            if 'validation' in p.parts or 'evidence' in p.parts:raise AssertionError('Premature reference')
            return read(p,*a,**kw)
        with patch.object(Path,'read_text',gate):
            n=native(lambda *a,**kw:None,only=wanted)
        self.assertEqual(len(n['rows']),len(wanted))
        lookup={r['k']:r for r in d['rows']}
        for r in n['rows']:
            s=lookup[r['k']]
            self.assertEqual((r['kind'],r['gaps'],r['rtu'],r['ayana']),(s['kind'],s['gaps'],s['rtu'],s['ayana']))
