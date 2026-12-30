import hashlib
import json
import math
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import canon as c
from combined_audit import digest
from grahananirnaya_audit import ROOT, MBClock, native, compare, correction
from kali_state_audit import source_counts

def noop(*args,**kwargs):pass

class GrahananirnayaTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/grahananirnaya.json').read_text())
        cls.counts=source_counts()

    def test_freeze(self):
        self.assertEqual(self.d['frozen_sha256'],digest())
        self.assertTrue(self.d['constants_unchanged'])
        for k in ('observer_locations','observational_initialization','reference_used_before_predictions'):
            self.assertFalse(self.d[k])

    def test_quadrant_and_units(self):
        b=10.;beta=math.degrees(math.asin(math.sin(math.radians(c.INCL[1]))*math.sin(math.radians(b))))
        for mode in ('table','exact_jya'):
            q=[correction(a,beta,12,mode) for a in (b,180-b,180+b,360-b)]
            self.assertEqual([v['quadrant'] for v in q],[1,2,3,4])
            self.assertEqual([v['sign'] for v in q],[-1,1,-1,1])
            for r in q:
                self.assertTrue(r['valid'])
                self.assertAlmostEqual(r['radicand'],r['quotient']**2+r['ishta_jya']**2)
                self.assertAlmostEqual(r['shift_min'],r['nadis']*24)
                self.assertAlmostEqual(abs(r['shift_min']),abs(q[0]['shift_min']))
            self.assertEqual(correction(0,0,12,mode)['shift_min'],0)
            self.assertFalse(correction(90,c.INCL[1],12,mode)['valid'])

    def test_exact_jya_algebra(self):
        i=math.radians(c.INCL[1])
        for b in (1,5,20,60,85):
            z=math.sin(math.radians(b));h=math.sin(i)
            beta=math.degrees(math.asin(h*z))
            r=correction(b,beta,12,'exact_jya')
            self.assertAlmostEqual((r['result_jya']/c.R)**2,z*z*(1-h**4*z*z)/(1-h*h*z*z),places=14)

    def test_native_before_reference(self):
        with patch.object(Path,'read_text',side_effect=AssertionError('premature reference read')):
            rows=native(MBClock(self.counts),noop)
        self.assertEqual(hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest(),self.d['predictions_sha256'])
        self.assertEqual(json.loads(json.dumps(compare(rows,noop))),{k:self.d[k] for k in ('periods','cases','summaries')})

    def test_no_classification_changes(self):
        old=json.loads((ROOT/'validation/nilakantha.json').read_text())
        for period,rows in self.d['periods'].items():
            for r,p in zip(rows,old['periods'][period],strict=True):
                self.assertEqual((r['k'],r['day'],r['baseline']['kind']),(p['k'],p['day'],p['geometry']['cone']['kind']))
                for mode in ('table','exact_jya'):
                    q=r['profiles'][mode]
                    self.assertEqual(q['kind'],r['baseline']['kind'])
                    if not q['recentered']:
                        self.assertEqual(q['status'],'domain_rejected')
                        self.assertEqual(q['kind'],'none')
        s=self.d['summaries']['all']
        for m in ('table','exact_jya'):
            self.assertEqual((s[m]['valid'],s[m]['rejected'],s[m]['direction_agrees']),(140,8,140))
            self.assertEqual(s[m]['rejected_eclipses'],0)
            self.assertEqual(s[m]['changed'],0)
            self.assertLess(s[m]['max_gap_delta'],1e-8)
        self.assertEqual(self.d['summaries']['recent']['baseline'],dict(count=49,matches=39,miss=4,extra=2,wrong_type=4,changed=0))

    def test_contact_midpoint(self):
        s=self.d['summaries']['all']['contact']
        self.assertEqual(s['count'],8)
        self.assertLess(s['max_centre_error_min'],.22)
        self.assertGreater(s['max_shift_min'],8)
        for rows in self.d['periods'].values():
            for r in rows:
                for q in r['contact_midpoint'].values():
                    self.assertEqual(q['midpoint_day'],(q['first_day']+q['last_day'])/2)
                    self.assertAlmostEqual(q['shift_min'],(q['after_min']-q['before_min'])/2,places=6)
