from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from fractions import Fraction as F
import json
from combined_audit import digest
from kali_state_audit import ROOT,source_counts
from reverse_samskara_audit import (HistoricalClock, HARIDATTA, PARAMESVARA, native, compare,
                                 fingerprint, predict_window, inverse_duration)

class ReverseSamskaraTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review=json.loads((ROOT/'validation/reverse_samskara.json').read_text())

    def test_original_numbers_and_transmitted_terms(self):
        self.assertEqual(HARIDATTA,(F(-9,85),F(-65,134),F(-13,32)))
        self.assertEqual(PARAMESVARA,(F(-36,425),F(-65,134),F(-143,384)))
        self.assertEqual(digest(),self.review['frozen_sha256'])
        cl=HistoricalClock(source_counts(),'paramesvara')
        saka,dx=cl.correction_terms(1651700)
        self.assertEqual(saka,1343)
        self.assertEqual(dx,tuple(x*899/60 for x in PARAMESVARA))

    def test_replay_without_reference(self):
        read=Path.read_text
        def gate(path,*args,**kwargs):
            if 'evidence' in path.parts or 'validation' in path.parts:
                raise AssertionError('Reference read before prediction freeze: '+str(path))
            return read(path,*args,**kwargs)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *_a,**_b:None)
            separate=predict_window('2026-02-01','2026-04-01','paramesvara/full',lambda *_a,**_b:None)
        self.assertEqual(fingerprint(p),self.review['predictions_sha256'])
        r=compare(p,lambda *_a,**_b:None)
        self.assertEqual(r['summaries'],self.review['summaries'])
        self.assertEqual(r['cases'],self.review['cases'])
        self.assertFalse(separate['reference_access'])
        self.assertEqual([r['geometry']['kind'] for r in separate['phases']],['none','annular','total','none'])

    def test_all_ten_and_controls(self):
        r=self.review
        g=r['summaries']['recent']['profiles']['paramesvara/full']
        self.assertEqual((g['matches'],g['original_errors_resolved'],g['regressions']),(49,10,0))
        self.assertEqual(r['summaries']['all']['profiles']['paramesvara/full']['matches'],145)
        self.assertEqual(r['summaries']['recent']['profiles']['paramesvara/literal_latitude']['matches'],48)
        self.assertEqual(r['ablation']['4']['resolved'],9)
        self.assertEqual(len(r['cases']),10)
        self.assertTrue(all(q['kinds']['paramesvara/full']==q['expected'] for q in r['cases']))
        d=next(q for q in r['cases'] if q['id']=='LE09708')['durations']['paramesvara/full']['inner']
        self.assertAlmostEqual(d['native_min'],51.285167746,places=6)
        self.assertEqual(d['reference_min'],58.3)
        self.assertTrue(r['historical_correction_changes_effective_mean_rates'])

    def test_two_chord_latitude_elimination(self):
        r=next(q for q in self.review['inverse_durations'] if q['id']=='LE09706' and q['profile']=='paramesvara/full')
        self.assertLess(r['beta_sq_outer'],0)
        self.assertAlmostEqual(r['product_residual_pct'],15.1134450257,places=6)
        self.assertAlmostEqual(r['beta_sq_inner']-r['beta_sq_outer'],
             4*(r['required_radius_product']-r['native_radius_product']),places=8)
