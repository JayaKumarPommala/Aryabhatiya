import json,unittest
from pathlib import Path
class ObservedClockApsisTest(unittest.TestCase):
 def test_observation_controls(self):
  d=json.loads(Path('validation/observed_clock_apsis_audit.json').read_text());self.assertEqual(d['summary']['sites'],9)
  h=next(s for s in d['sites'] if s['site']=='hays');r=[e['baseline_residual_minutes'] for e in h['observations'] if e['kind']=='contact'];self.assertEqual(len(r),4);self.assertGreater(r[0],0);self.assertLess(r[-1],0)
  self.assertAlmostEqual(max(r)-min(r),d['summary']['hays_baseline_spread_minutes'])
  for name in ('legend','discoverer'):
   s=next(q for q in d['sites'] if q['site']==name);self.assertEqual(s['baseline']['type'],'partial');self.assertEqual(s['reference_apsis']['type'],'partial');self.assertGreater(s['observations'][0]['observed_seconds'],0)
