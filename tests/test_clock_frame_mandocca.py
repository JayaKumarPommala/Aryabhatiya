import json,unittest
from pathlib import Path
class ClockFrameMandoccaTest(unittest.TestCase):
 def test_complete_phase_controls(self):
  d=json.loads(Path('validation/clock_frame_mandocca_audit.json').read_text());rows=d['rows'];self.assertEqual(len(rows),668)
  self.assertEqual(len({r['k'] for r in rows}),668);self.assertEqual(len({r['rtu'] for r in rows}),6);self.assertEqual(len({r['ayana'] for r in rows}),2)
  self.assertEqual(sum(d['summary']['counts'].values()),668)
  self.assertLess(max(abs(r['frame_rotation_effect']) for r in rows),1e-10)
  self.assertTrue(all(r['one_minute_clock_effect_deg']>0 for r in rows))
  self.assertEqual(d['summary']['metrics']['all']['baseline_phase_error_deg']['n'],668)
