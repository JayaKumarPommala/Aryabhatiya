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
