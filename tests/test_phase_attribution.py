import json,unittest
from pathlib import Path

class PhaseAttributionTests(unittest.TestCase):
 def test_closure_and_coverage(self):
  data=json.loads(Path('validation/phase_attribution_audit.json').read_text()); rows=data['rows']
  self.assertEqual(len(rows),668)
  self.assertEqual(len({r['k'] for r in rows}),668)
  self.assertEqual(len({r['rtu'] for r in rows}),6)
  self.assertEqual(len({r['ayana'] for r in rows}),2)
  for r in rows:
   self.assertLess(abs(r['phase_identity_closure_deg']),1e-8)
   self.assertGreater(r['reference_moon_distance_earth_radii'],0)
   self.assertGreater(r['moon_distance_earth_radii'],0)
  self.assertEqual(data['summary']['metrics']['all']['relative_phase_error_deg']['n'],668)
