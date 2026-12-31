import json,unittest
from pathlib import Path
class ISROEclipseAuditTest(unittest.TestCase):
 def test_scope_and_native_reference(self):
  d=json.loads(Path('validation/isro_eclipse_audit.json').read_text());s=d['summary'];self.assertEqual((s['events'],s['phase_count'],s['recurrence_count']),(2,668,1920));self.assertEqual(s['raw_frame_count'],0);self.assertEqual(s['quantitative_satellite_validations'],0)
  self.assertEqual({r['k'] for r in d['results']},{126416,126686})
  for r in d['results']:
   self.assertFalse(r['raw_frames_obtained']);self.assertTrue(r['overlay_presence_matches_report']);self.assertIn('not evaluated',r['shadow_position_verdict']);self.assertIn('not evaluated',r['contact_timing_verdict'])
