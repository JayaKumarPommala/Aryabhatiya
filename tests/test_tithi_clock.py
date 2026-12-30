"""Independent direct-tithi / calculator closure and comparison gates."""
import json
from fractions import Fraction as F
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import canon as c
from combined_audit import digest
from kali_state_audit import Clock, source_counts, ROOT
from tithi_clock_audit import Tithi, source_check, native, fingerprint, compare

class TithiClockTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review=json.loads((ROOT/'validation/tithi_clock.json').read_text())
        cls.source=source_check()
        cls.direct=Tithi(Clock(source_counts()),cls.source)

    def test_source_revolutions(self):
        self.assertEqual(self.source['lunar_years'],4452778)
        self.assertEqual(self.source['excess_years'],132778)
        self.assertEqual(self.direct.N,c.MOON-c.SUN)
        self.assertEqual(self.direct.L-self.direct.X,c.SUN)
        self.assertEqual(self.direct.T,c.DAYS+25082580)
        self.assertEqual(self.direct.day_per_tithi,F(c.DAYS,30*(c.MOON-c.SUN)))

    def test_day_label_not_offset(self):
        for d in [F(0),F(1,2),F(1),F(1873000)+F(1,86400)]:
            q=self.direct.civil(d)
            self.assertEqual(F(q['elapsed_day_exact']),d)
            self.assertEqual(q['current_day_label'],d//1+1)

    def test_reference_blocked_native(self):
        read=Path.read_text
        def gate(path,*args,**kwargs):
            if 'evidence' in path.parts or 'validation' in path.parts:
                raise AssertionError('Native attempted reference read: '+str(path))
            return read(path,*args,**kwargs)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *_a,**_b: None)
        self.assertEqual(fingerprint(p),self.review['predictions_sha256'])
        self.assertEqual(p['native_summary']['boundaries'],2372)
        self.assertEqual(p['native_summary']['integer_tithi_boundaries'],2224)
        self.assertEqual(p['native_summary']['quarter_phases'],296)
        self.assertLess(p['native_summary']['max_native_root_diff_s'],.001)
        self.assertLess(p['native_summary']['max_iteration_diff_s'],.001)
        self.assertEqual(p['native_summary']['exact_civil_checks'],2378)
        self.assertEqual(digest(),p['frozen_sha256'])
        r=compare(p,lambda *_a,**_b:None)
        self.assertEqual(r['groups'],self.review['groups'])
        self.assertEqual(r['interval_summary'],self.review['interval_summary'])

    def test_reference_phase_sequence(self):
        ref=json.loads((ROOT/'evidence/nasa_quarter_phases_2021_26.json').read_text())['phases']
        syz=[]
        for period in ('transfer','season_holdout','recent'):
            syz+=json.loads((ROOT/('evidence/nasa_'+period+'.json')).read_text())['phases']
        self.assertEqual([(r['ut'],r['angle']) for r in ref if r['angle']%180==0],
                         [(r['ut'],0 if r['body']=='SE' else 180) for r in syz])
        self.assertEqual(len(ref),296)
        for a,b in zip(ref,ref[1:]):
            self.assertEqual((b['angle']-a['angle'])%360,90)

    def test_later_geometry_not_calendar(self):
        s=self.review['groups']
        self.assertEqual(s['quadratures']['improved'],97)
        self.assertEqual(s['quadratures']['regressed'],51)
        self.assertLess(s['quadratures']['visual']['mae_min'],s['quadratures']['first']['mae_min'])
        self.assertEqual(s['syzygies']['first'],s['syzygies']['visual'])
        self.assertEqual(s['syzygies']['first']['early'],148)
        self.assertGreater(s['all']['visual']['minimax_constant_shift_lower_bound_min'],240)
        self.assertGreater(self.review['historical_constant_translation_bound_min'],122)
        self.assertEqual(digest(),self.review['frozen_sha256'])
