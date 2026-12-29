import json
from fractions import Fraction as F
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from combined_audit import digest
from epoch_499_audit import Clock, ROOT, native, run, sources, source_counts

def noop(*args,**kwargs): pass

class Epoch499Test(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/epoch_499.json').read_text())

    def test_source_and_freeze(self):
        self.assertEqual(sources(),self.d['source'])
        self.assertEqual(digest(),self.d['frozen_sha256'])
        self.assertFalse(self.d['observational_initialization'])
        self.assertFalse(self.d['observer_locations'])

    def test_native_exact(self):
        q=self.d['chronology']
        self.assertEqual(F(q['elapsed_days_exact']),F(5259725,4))
        self.assertEqual(q['completed_yuga_years'],3240000)
        self.assertEqual(q['birth_year_count'],3577)
        self.assertEqual(q['checkpoints'][3]['mean_deg_exact'],dict(Sun='0',Moon='1404/5',mandocca='357/10',pata='1761/5'))
        self.assertAlmostEqual(q['checkpoints'][3]['true_elongation'],283.2487550223,places=8)
        self.assertEqual(q['rebase_max_error_exact'],'0')
        self.assertEqual(q['rebase_checks'],136)

    def test_reference_free(self):
        clock=Clock(source_counts())
        with patch.object(Path,'read_text',side_effect=AssertionError('reference opened')):
            p=native(clock,noop)
        self.assertEqual(len(p['windows']),29)
        self.assertEqual(sum(len(w['samples']) for w in p['windows']),464)

    def test_nonunique_near_zero(self):
        q=self.d['comparison']
        self.assertEqual(q['rank_499'],2)
        self.assertEqual(q['closest_window'],600)
        self.assertFalse(q['exact_instant_sampled'])
        a,b,c=[next(w for w in self.d['windows'] if w['year']==y) for y in (400,499,600)]
        self.assertLess(a['mean_elongation'],b['mean_elongation'])
        self.assertLess(b['mean_elongation'],0)
        self.assertGreater(c['mean_elongation'],0)
        self.assertEqual((b['positive'],b['negative']),(6,10))
        self.assertLess(b['min'],0)
        self.assertGreater(b['max'],0)

    def test_replay(self):
        self.assertEqual(run(noop),self.d)
