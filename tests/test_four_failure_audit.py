import json,unittest
from pathlib import Path
from four_failure_audit import mix,gaps
class FourFailureTest(unittest.TestCase):
 def test_mixing_and_closure(self):
  n=dict(separation_deg=2.,sun_radius_deg=0.3,moon_radius_deg=0.2,altitude=40.);r=dict(separation_deg=1.,sun_radius_deg=0.2,moon_radius_deg=0.4,altitude=30.)
  self.assertEqual(mix(n,r,0)['gaps'],gaps(2.,.3,.2));self.assertEqual(mix(n,r,15)['gaps'],gaps(1.,.2,.4))
  self.assertEqual(mix(n,r,3)['sun_radius_deg'],.2);self.assertEqual(mix(n,r,3)['moon_radius_deg'],.2)
 def test_result_and_baseline(self):
  d=json.loads(Path('validation/four_failure_audit.json').read_text());self.assertEqual(d['summary']['phase_count'],668);self.assertEqual(d['summary']['recurrence_count'],1920)
  self.assertEqual(d['source_witness_note']['worded_arithmetic'],4410)
  for s in d['sites']:
   self.assertEqual(len(s['controls']),16);self.assertEqual(s['controls']['0']['type'],'partial');self.assertEqual(s['controls']['1']['type'],'annular');self.assertEqual(s['controls']['3']['type'],'total');self.assertEqual(s['controls']['15']['type'],'total')
   self.assertEqual(s['baseline']['type'],s['controls']['0']['type']);self.assertEqual(s['reference']['type'],s['controls']['15']['type'])
   self.assertGreater(s['controls']['3']['visible_contacts']['total'][0]['duration_min']*60,90)
