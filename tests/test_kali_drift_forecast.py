import json,unittest
from kali_drift_forecast import ROOT,TRAIN,HOLDOUT,PHASES,frozen,digest,fit,forecast_fit,selected
from aryabhatiya import calendar_jd
from canon import EPOCH_UT
from evidence.fetch_drift_split import TODAY
from math import isclose

class KaliDriftForecastTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/kali_drift_forecast.json').read_text())
    def test_frozen_and_split(self):
        d=self.d;s=d['summary']
        self.assertEqual(d['frozen_sha256'],frozen())
        self.assertFalse(s['constants_changed'] or s['empirical_overlay_installed'] or s['raw_measurements'])
        self.assertTrue(s['native_unchanged'])
        self.assertEqual(d['sources'],{p:digest(p) for p in (TRAIN,HOLDOUT,PHASES)})
        self.assertEqual((s['training_windows'],s['training_samples'],s['heldout_windows'],s['holdout_samples'],s['phase_count']),(52,832,27,433,668))
        a=json.loads((ROOT/TRAIN).read_text());b=json.loads((ROOT/HOLDOUT).read_text())
        self.assertLess(max(r[0] for r in a['rows']),calendar_jd('1901-01-01'))
        self.assertGreaterEqual(min(r[0] for r in b['rows']),calendar_jd('2000-01-01'))
        self.assertEqual(max(r[0] for r in b['rows']),TODAY)
        self.assertEqual(d['seed']['anchor_jd'],EPOCH_UT)
    def test_history_only_coefficients(self):
        d=self.d;k='mean_elongation';m=d['models'];f=selected(m,k)
        self.assertEqual(f['name'],'quadratic')
        new=fit(d['training_windows'],k,f['name'])
        for a,b in zip(new['coefficients'],f['coefficients']):self.assertAlmostEqual(a,b,places=10)
        for w in d['holdout_windows']:
            self.assertAlmostEqual(forecast_fit(f,w['mean_jd']),w['predictions'][k][f['name']],places=10)
        self.assertAlmostEqual(d['epoch']['seed_errors'][k],0,places=7)
    def test_heldout_phase_results_and_seasons(self):
        d=self.d;p=d['summary']['phase_groups'];rows=d['phase_comparisons']
        self.assertEqual(len({r['k'] for r in rows}),668)
        self.assertEqual(sum(r['angle']==180 for r in rows),334)
        for model in ('native','kali_proxy','residual_forecast','state_overlay'):
            mae=sum(abs(r['errors_min'][model]) for r in rows)/len(rows)
            self.assertAlmostEqual(mae,p['all'][model]['mae'],places=8)
        self.assertGreater(p['all']['native']['mae'],p['all']['residual_forecast']['mae'])
        self.assertGreater(p['all']['residual_forecast']['mae'],p['all']['state_overlay']['mae'])
        self.assertEqual(sum(r['count'] for r in d['summary']['transfers']),1920)
        self.assertEqual(len(d['summary']['season_position']),8)
        self.assertIn('after inspecting',d['experiment_design']['state_overlay'])
