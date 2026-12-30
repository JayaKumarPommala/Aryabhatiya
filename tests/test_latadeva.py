"""Laṭadeva true clocks: no reference read in the native stage."""
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from fractions import Fraction as F
import canon as c
from combined_audit import digest
from kali_state_audit import ROOT, source_counts
from nilakantha_audit import MBClock
from latadeva_audit import Clocks, source_check, native, compare, fingerprint

class LatadevaTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review=json.loads((ROOT/'validation/latadeva.json').read_text())

    def test_source_clock_distinction(self):
        self.assertEqual(len(source_check()['witnesses']),7)
        cl=Clocks(MBClock(source_counts()))
        self.assertEqual(cl.periods['civil'],30)
        self.assertEqual(cl.periods['stellar_day'],F(c.DAYS,c.EARTH))
        self.assertEqual(cl.periods['lunar'],F(c.DAYS,c.MOON-c.SUN))
        self.assertEqual(cl.periods['lunar_sidereal'],F(c.DAYS,c.MOON))
        self.assertEqual(cl.periods['solar'],F(c.DAYS,12*c.SUN))
        for k in (0,126700,126701,126800):
            t=cl.phase(k)
            self.assertLess(abs(cl.coord(t,'lunar')-float(k*cl.clock.H)),1e-8)

    def test_full_reference_gate_and_repeat(self):
        read=Path.read_text
        def gate(path,*args,**kwargs):
            if 'evidence' in path.parts or 'validation' in path.parts:
                raise AssertionError('Native attempted reference read: '+str(path))
            return read(path,*args,**kwargs)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *_a,**_b:None)
        self.assertEqual(fingerprint(p),self.review['predictions_sha256'])
        r=compare(p,lambda *_a,**_b:None)
        self.assertEqual(r['summaries'],self.review['summaries'])
        self.assertEqual(r['cases'],self.review['cases'])
        self.assertEqual(r['physical_recent_unresolved'],10)
        self.assertEqual(digest(),p['frozen_sha256'])

    def test_no_false_closure(self):
        d=self.review
        self.assertEqual(d['summaries']['all']['phases'],148)
        self.assertEqual(d['summaries']['recent']['phases'],49)
        self.assertEqual(d['summaries']['all']['early'],148)
        self.assertEqual(d['summaries']['recent']['profiles']['baseline']['matches'],39)
        self.assertEqual(d['summaries']['recent']['profiles']['full']['matches'],40)
        self.assertEqual(d['summaries']['recent']['profiles']['literal_latitude']['matches'],39)
        for rs in d['periods'].values():
            for r in rs:
                self.assertLess(abs(r['root_delta_s']),.001)
                for g in r['profiles'].values():
                    self.assertEqual(g['kind'],g['mapped_kind'])
                    self.assertLess(g['max_gap_delta'],1e-5)
        march=next(r for r in d['cases'] if r['id']=='LE09708')
        self.assertAlmostEqual(march['durations']['full']['total_minutes']['native_min'],2.441901,places=5)
        self.assertEqual(march['durations']['full']['total_minutes']['nasa_min'],58.3)
