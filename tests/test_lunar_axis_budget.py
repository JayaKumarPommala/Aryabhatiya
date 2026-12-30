import csv
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from lunar_axis_budget_audit import ROOT, native_state, frozen, K
from lunar_manuscript_audit import WitnessClock
from kali_state_audit import source_counts
from eclipse_pipeline_audit import independent_min, signed_cone
from evection_audit import second
from lunar_axis_budget_compare import budget, REF_K, REF_K_MIN

class AxisBudgetTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_axis_budget.json').read_text())
    def test_gamma_catalogue_and_previous_results(self):
        d=self.d
        old=list(csv.DictReader((ROOT/'evidence/nasa_lunar_century.csv').read_text().splitlines()))
        new=list(csv.DictReader((ROOT/'evidence/nasa_lunar_gamma.csv').read_text().splitlines()))
        self.assertEqual(old,[{k:v for k,v in r.items() if k!='gamma'} for r in new])
        self.assertEqual(len(new),228)
        self.assertEqual(d['frozen_sha256'],frozen())
        prev=json.loads((ROOT/'validation/lunar_season_migration.json').read_text())
        lookup={r['k']:r for r in prev['rows']}
        self.assertEqual(len(d['rows'])+len(d['non_event_controls']),1237)
        for r in d['rows']:
            v=lookup[r['k']]
            self.assertEqual((r['kind'],r['expected']),(v['kind'],v['expected']))
        for r in d['non_event_controls']:
            v=lookup[r['k']]
            self.assertEqual((r['kind'],r['gaps']),(v['kind'],v['gaps']))
        self.assertEqual(d['accuracy'],dict(events=228,non_events=1009,correct_events=197,extra_events=36,missing_events=0))
    def test_budget_and_structural_geometry(self):
        d=self.d;g=d['groups']['all']
        self.assertEqual(K,0.3);self.assertEqual(g['native_hemisphere_agree'],228)
        self.assertEqual(g['native_axis_smaller'],146)
        for r in d['rows']:
            for e in ('p','u'):
                b=r[e];self.assertAlmostEqual(b['center']+b['shadow']+b['disc'],b['residual'],places=12)
        self.assertAlmostEqual(g['midpoint_native'],1+g['mean_axial_over_sun']+g['midpoint_minus_linear'],places=12)
        self.assertGreater(g['midpoint_native']-g['midpoint_reference'],.06)
        self.assertLess(abs(g['reference_midpoint_min_radius_sensitivity']-g['midpoint_reference']),.001)
        self.assertLess(d['max_finite_vs_source_radius'],.0001)
        self.assertLess(abs(g['mean_first_distance_ratio']-g['mean_lunar_over_sun']),.001)
        self.assertLess(abs(d['bhaskara_example_ratio']-d['native_mean_orbital_ratio']),.000001)
        for s in ('Śiśira','Vasanta','Grīṣma','Varṣā','Śarad','Hemanta'):
            p=d['groups'][s]['p'];u=d['groups'][s]['u']
            self.assertGreater(p['shadow'],p['center']);self.assertGreater(u['shadow'],u['center'])
    def test_independent_native_center_blind(self):
        d=self.d; previous=json.loads((ROOT/'validation/lunar_seasonal.json').read_text())
        events={r['k']:r for r in d['rows']}
        chosen=[r for r in previous['rows'] if r['k'] in events][:4]
        self.assertEqual(len(chosen),4)
        read=Path.read_text
        def gate(p,*a,**kw):
            if 'validation' in p.parts or 'evidence' in p.parts:raise AssertionError('Premature reference')
            return read(p,*a,**kw)
        with patch.object(Path,'read_text',gate):
            cl=WitnessClock(source_counts(),'baseline')
            for r in chosen:
                t=r['day'];amp=second(cl.state(t,'direct'))['amplitude_yojana']
                _,at=independent_min(lambda x:signed_cone(cl.state(x,'direct'),amp)['axis'],t)
                n=native_state(cl.state(at,'direct'),amp)
                self.assertAlmostEqual(n['signed_gamma'],events[r['k']]['gamma_native'],places=10)
                self.assertAlmostEqual(n['umbra_radius'],events[r['k']]['u']['native_radius'],places=10)
