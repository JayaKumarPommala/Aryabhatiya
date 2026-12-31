import json,unittest
from pathlib import Path
from finite_acceptance_audit import classify_duration,classify_type
class FiniteAcceptanceTests(unittest.TestCase):
 def test_boundaries_and_missing(self):
  self.assertEqual(classify_duration([],30,1),('fail',None)); self.assertEqual(classify_duration([{'duration_min':29/60}],30,1)[0],'conditional_pass')
  self.assertEqual(classify_duration([{'duration_min':28/60}],30,1)[0],'conditional_fail');self.assertEqual(classify_type('partial','total'),'fail')
 def test_protocol_and_counts(self):
  x=json.loads(Path('validation/finite_acceptance_audit.json').read_text()); s=x['summary'];self.assertEqual((s['sites'],s['checks'],s['phase_count'],s['recurrence_count']),(3,9,668,1920))
  self.assertEqual(s['counts']['historical_overlay'],{'pass':1,'inconclusive':4,'fail':4})
  self.assertEqual(len({c['id'] for r in x['records'] for c in r['checks']}),9)
  h=next(r for r in x['records'] if r['site']=='hays');self.assertTrue(all(c['outcomes']['historical_overlay']=='inconclusive' for c in h['checks'] if c['kind']=='contact'))
