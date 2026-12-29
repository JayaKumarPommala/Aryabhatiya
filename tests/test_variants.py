from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]


class VariantAudit(unittest.TestCase):
    def setUp(self):
        records = json.loads((ROOT/'validation/variants.json').read_text())
        self.checks = {v['id']:v['checks'] for v in records.values()}

    def test_arithmetic(self):
        self.assertEqual(set(self.checks),{f'V{i:02d}' for i in range(1,23)})
        cube = self.checks['V07']
        self.assertEqual(sum(v*10**i for i,v in enumerate(cube['digits_units_first'])),12**3)
        self.assertEqual(cube['residual'],-8000)
        self.assertEqual(self.checks['V08']['degrees'],130.5)
        self.assertAlmostEqual(self.checks['V03']['widths_yojanas'][0],798.671693,places=6)
        self.assertEqual(self.checks['V18']['versed'],460)

    def test_no_epoch_shift(self):
        from epoch_audit import audit
        epoch = audit()
        rows = self.checks['V04']['rows']
        self.assertEqual(epoch['single_daylight_candidate'],588466)
        self.assertEqual([(r['id'], r['ut']) for r in rows],
                         [(r['id'],r['catalogue_minus_record_days']) for r in epoch['comparisons']])
        for prefix,counts in [('SE',[8,8,8,0,8]),('LE',[0,2,0,5,5])]:
            self.assertEqual([sum(r[k]==0 for r in rows if r['id'].startswith(prefix))
                              for k in ('ut','midnight','elapsed','current','nearest')],counts)

    def test_paired_runs(self):
        pairs = self.checks['V06']['pairs']
        self.assertEqual(sum(v[0] for v in pairs.values()),24831)
        self.assertEqual(sum(v[1] for v in pairs.values()),143)
        self.assertTrue(all(v[3]==0 for v in pairs.values()))

    def test_eclipse_witnesses(self):
        from diagnostics import investigation
        from eclipse_review import windows, diameters
        from epoch_audit import audit, LUNAR
        with investigation('eclipse_regression', time='Julian UT', backend='ABH_ROOT') as event:
            horizon = windows(audit(),event)
            projection = diameters(event)
            self.assertEqual(horizon,self.checks['V04']['horizon'])
            self.assertEqual(projection,self.checks['V17']['projection'])
            self.assertEqual(sorted(w['k'] for w in horizon['words']),list(LUNAR))
            self.assertEqual(len(horizon['windows']),13)
            self.assertTrue(all(r['inside'] for r in horizon['windows']))
            self.assertEqual([r['following_night'] for r in horizon['windows']
                              if r['id'].startswith('LE')],[False]*5)
            self.assertEqual([r['id'] for r in horizon['windows'] if not r['native_inside']],
                             ['SE08157','SE08159','LE08277'])
            self.assertAlmostEqual(projection['independent_width'],798.671693,places=6)
            self.assertAlmostEqual(projection['carried_width'],798.671146,places=6)
            angles = [v['arcmin'] for v in projection['angles']]
            self.assertAlmostEqual(angles[0],79.874139,places=6)
            self.assertEqual(angles[0],2*angles[1])
            self.assertEqual([round(v) for v in angles],[80,40,34,32,33,33])
