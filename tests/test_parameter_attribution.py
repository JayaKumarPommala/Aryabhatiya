import json, unittest
from pathlib import Path
from parameter_attribution_audit import run

class AttributionTest(unittest.TestCase):
    def test_reproducible_and_complete_join(self):
        actual=run(lambda *a,**k: None)
        stored=json.loads(Path('validation/parameter_attribution_audit.json').read_text())
        self.assertEqual(actual,stored)
        self.assertEqual(len(actual['rows']),668)
        self.assertEqual(actual['summary']['latitude_residual_masks'],17)
        self.assertEqual(sum(actual['summary']['season_counts'].values()),668)
        self.assertEqual(len(actual['summary']['season_counts']),6)
        self.assertEqual(len(actual['summary']['ayana_counts']),2)
        self.assertEqual(actual['summary']['latitude_case_matches']['4'],8)
