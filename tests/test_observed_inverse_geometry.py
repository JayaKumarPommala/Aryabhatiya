import json,unittest
from pathlib import Path
class InverseGeometryTest(unittest.TestCase):
 def test_observed_midpoints_and_sample_coverage(self):
  d=json.loads(Path('validation/observed_inverse_geometry_audit.json').read_text());s=d['summary'];h=s['hays_pairs']
  for e in ('inner','outer'):
   for p in ('baseline','swiss','apsis'):
    v=h[e][p];self.assertAlmostEqual(v['last_error_min']-v['first_error_min'],v['duration_error_min']);self.assertAlmostEqual((v['first_error_min']+v['last_error_min'])/2,v['midpoint_error_min'])
  self.assertLess(h['outer']['baseline']['duration_error_min'],-14)
  self.assertEqual(len(s['solar_sites']),2)
  for site in s['solar_sites']:
   self.assertEqual(site['sample_count'],121);self.assertGreater(site['minimum']['gap_deg'],0);self.assertEqual(site['step_seconds'],30)
