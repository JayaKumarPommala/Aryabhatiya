import hashlib
import json
import math
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from combined_audit import digest
from kali_state_audit import source_counts
from nilakantha_audit import (MBClock, ROOT, cycle_closure, spherical, native,
                              compare)

def noop(*args,**kwargs):pass

class NilakanthaTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/nilakantha.json').read_text())
        cls.counts=source_counts()

    def test_freeze(self):
        self.assertEqual(self.d['frozen_sha256'],digest())
        self.assertTrue(self.d['constants_unchanged'])
        for k in ('observer_locations','observational_initialization','reference_used_before_predictions'):
            self.assertFalse(self.d[k])

    def test_spherical_chord(self):
        for x in (-179,-90,-10,0,10,90,179):
            for b in (-4.5,-1,0,1,4.5):
                expect=math.degrees(math.acos(max(-1,min(1,math.cos(math.radians(x))*math.cos(math.radians(b))))))*60
                self.assertAlmostEqual(spherical(x,b),expect,places=8)
        self.assertAlmostEqual(spherical(0,4.5),270)
        self.assertAlmostEqual(spherical(4.5,0),270)

    def test_instantaneous_gati_and_cycle_closure(self):
        data=self.d['summaries']['all']['rate']
        self.assertLess(data['nil_jya']['max_error_deg_day'],data['karna']['max_error_deg_day'])
        self.assertLess(data['table_slope']['max_error_deg_day'],1e-7)
        self.assertTrue(all(r['max_root_error_s']==0 for r in data.values()))
        checks=cycle_closure(noop)
        self.assertEqual(checks,self.d['cycle_closure'])
        self.assertTrue(all(abs(x['closure_deg'])<1e-10 for x in checks))
        self.assertTrue(all(x['positive_integral_deg']>0>x['negative_integral_deg'] for x in checks))

    def test_all_cases_frozen(self):
        old=json.loads((ROOT/'validation/samskara.json').read_text())
        for period,rows in self.d['periods'].items():
            for r,p in zip(rows,old['periods'][period],strict=True):
                base=p['profiles']['direct/mean']
                self.assertEqual((r['k'],r['day'],r['geometry']['cone']['kind']),(p['k'],base['day'],base['kind']))
                self.assertTrue(all(v['kind']==base['kind'] for v in r['geometry'].values()))
        self.assertEqual(sum(map(len,self.d['periods'].values())),148)
        self.assertEqual(sum(r['period']=='recent' for r in self.d['cases']),10)
        self.assertEqual(self.d['summaries']['recent']['cone'],
                         dict(count=49,matches=39,miss=4,extra=2,wrong_type=4,changed=0))
        self.assertLess(self.d['summaries']['all']['lunar']['max_min_gap_difference_arcmin'],.001)

    def test_native_before_reference(self):
        with patch.object(Path,'read_text',side_effect=AssertionError('premature reference read')):
            rows=native(MBClock(self.counts),noop)
        self.assertEqual(hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest(),self.d['predictions_sha256'])
        self.assertEqual(json.loads(json.dumps(compare(rows,noop))),{k:self.d[k] for k in ('periods','cases','summaries')})
