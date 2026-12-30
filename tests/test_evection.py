import hashlib
import json
import math
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import canon as c
from combined_audit import digest
from evection_audit import ROOT, MBClock, source_counts, native, compare, second, phase_bound, PROFILES, at

def noop(*args,**kwargs):pass

class EvectionTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/evection.json').read_text())
        cls.counts=source_counts()

    def test_frozen(self):
        self.assertTrue(self.d['constants_unchanged'])
        self.assertEqual(self.d['frozen_sha256'],digest())
        for k in ('observer_locations','observational_initialization','reference_used_before_predictions'):
            self.assertFalse(self.d[k])

    def test_iv_viii_closure_and_sign(self):
        for mode in ('table','exact'):
            for u in (0,90,180,270,45,135,225,315):
                for d in (0,180,90,-90,30,-30):
                    n=dict(sun=u,moon=u+d,mandocca=0,moon_distance=34000)
                    v=second(n,mode)
                    self.assertAlmostEqual(v['moon_second'],math.hypot(34000+v['radial_yojana'],v['transverse_yojana']))
                    if d in (0,180):
                        self.assertAlmostEqual(v['longitude_correction_deg'],0)
                        self.assertAlmostEqual(v['moon_second'],34000+v['radial_yojana'])
                    if math.cos(math.radians(u))*math.sin(math.radians(d))>1e-6:
                        self.assertLess(v['longitude_correction_deg'],0)
                    if math.cos(math.radians(u))*math.sin(math.radians(d))<-1e-6:
                        self.assertGreater(v['longitude_correction_deg'],0)

    def test_phase_bound(self):
        z=phase_bound()
        self.assertEqual(z,self.d['phase_bound'])
        self.assertLess(z['phase_ratio_bound'],.084)
        self.assertGreater(z['second_distance_lower_bound'],0)
        for rows in self.d['periods'].values():
            for r in rows:
                for v in r['effects'].values():
                    self.assertLess(abs(v['phase_shift_s']),.0001)
                    self.assertLess(abs(v['iv_moon_distance_delta']),1e-6)
                    self.assertLess(abs(v['iv_solar_amplitude_delta']),1e-6)
                    for s in v['samples']:
                        self.assertLessEqual(abs(s['longitude_correction_deg']),z['phase_ratio_bound']*abs(s['first_gap_deg'])+1e-10)

    def test_source_latitude_is_first_argument(self):
        for rows in self.d['periods'].values():
            for r in rows:
                n=r['state']
                for p in ('full','literal_latitude','exact_jya_control'):
                    a=r['profiles'][p]['at_phase']
                    self.assertAlmostEqual(a['beta_deg'],a['latitude_before_scale_deg']*n['moon_distance']/a['moon_distance'])
                    self.assertEqual(a['node_argument_deg'],r['profiles']['baseline']['at_phase']['node_argument_deg'])

    def test_baseline_and_no_selection(self):
        old=json.loads((ROOT/'validation/grahananirnaya.json').read_text())
        for period,rows in self.d['periods'].items():
            for r,b in zip(rows,old['periods'][period],strict=True):
                self.assertEqual((r['k'],r['day'],r['profiles']['baseline']['kind']),(b['k'],b['day'],b['baseline']['kind']))
        s=self.d['summaries']
        self.assertEqual(s['recent']['full']['matches'],40)
        self.assertEqual(s['recent']['literal_latitude']['matches'],39)
        self.assertEqual(s['all']['full']['matches'],122)
        self.assertEqual(s['all']['literal_latitude']['matches'],121)
        self.assertEqual(s['all']['full']['regressed'],0)
        self.assertEqual(s['all']['angular']['count'],74)
        self.assertTrue(all(v==0 for m in s['all']['angular']['disagreements'].values() for v in m.values()))
        r=next(r for r in self.d['cases'] if r['reference_id']=='LE09708')
        self.assertEqual(r['profiles']['full']['kind'],'total')
        self.assertEqual(r['profiles']['literal_latitude']['kind'],'partial')
        self.assertLess(r['profiles']['full']['minima']['inner']['gap'],0)
        self.assertGreater(r['profiles']['literal_latitude']['minima']['inner']['gap'],0)
        self.assertGreater(r['reference_durations']['total_minutes'],58)
        self.assertLess(r['duration_residuals']['full']['inner']['native_min'],3)

    def test_native_before_reference(self):
        with patch.object(Path,'read_text',side_effect=AssertionError('premature reference read')):
            rows=native(MBClock(self.counts),noop)
        self.assertEqual(hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest(),self.d['predictions_sha256'])
        self.assertEqual(json.loads(json.dumps(compare(rows,noop))),{k:self.d[k] for k in ('periods','cases','summaries')})
