import json,unittest
from pathlib import Path
from aryabhatiya import calendar_jd,delta
from swiss_full_scale import Clock,frozen,seal,hash_file,H
from swiss_ujjain_audit import state
from swiss_gati_audit import ARTIFACTS,OLD,TRACE,PROFILES,second,project,gati
from swiss_eclipse_trace import phase_root
import canon as c

class GatiAuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old=json.loads(OLD.read_text());t=json.loads(TRACE.read_text())
        cls.cl=Clock(t['epoch']['mean_seed'],cls.old['rotation'],dict(cls.old['models'],**t['mean_models']))
    def test_native_piecewise_derivative(self):
        a=gati(lambda x:state(self.cl,x),2451545.)
        for v in a['bodies']:
            self.assertAlmostEqual(v['table_derivative'],v['finite'],places=6)
            self.assertAlmostEqual(v['mean']+v['manda'],v['finite'],places=6)
        self.assertAlmostEqual(a['relative'],a['relative_mean']+a['lunar_manda']+a['negative_solar_manda'],places=6)
    def test_parva_and_distance(self):
        f=lambda x:state(self.cl,x)
        for k in sorted(r['k'] for r in self.old['phase_rows'])[-2:]:
            j=phase_root(self.cl,c.EPOCH_UT+k*H,180*(k%2))
            z=f(j);q=second(z)
            self.assertLess(abs(q['e']),1e-6)
            p=project(z,'second_full',q['A'])
            self.assertAlmostEqual(p['mo'],q['K2'])
            self.assertAlmostEqual(p['beta']*p['mo'],z['beta']*z['mo'])
            self.assertAlmostEqual(p['s'],z['s']+q['A'])
            self.assertEqual(p['tr']['MoonNode'],z['tr']['MoonNode'])
            self.assertAlmostEqual(delta(p['moon']-z['moon']),q['e'])
    def test_reviewed(self):
        d=json.loads(Path('validation/swiss_gati_audit.json').read_text());s=d['summary'];rows=d['phase_results']
        self.assertEqual(len(rows),668);self.assertEqual(len(set(r['k'] for r in rows)),668)
        self.assertEqual(sum(r['count'] for r in s['season_transfers']),1920)
        self.assertEqual(sum(r['mean_global']!=r['expected_global'] for r in rows),17)
        self.assertEqual(sum(r['mean_local']!=r['reference_local'] for r in rows),10)
        self.assertEqual(sum(r['mean_global']!=r['expected_global'] for r in d['reference_rate_control']),17)
        self.assertLess(s['phase_ratio_bound'],1)
        for p in PROFILES:
            self.assertLess(s['max_phase_shift_min'][p],.001)
            for scope,field,expect,base in [('global','global_types','expected_global','mean_global'),('local','local_types','reference_local','mean_local')]:
                g=s['groups']['all']
                self.assertEqual(g[p+'_'+scope+'_match'],sum(r[field][p]==r[expect] for r in rows))
                self.assertEqual(g[p+'_'+scope+'_recovered'],sum(r[field][p]==r[expect]!=r[base] for r in rows))
                self.assertEqual(g[p+'_'+scope+'_regression'],sum(r[field][p]!=r[expect]==r[base] for r in rows))
        self.assertLess(max(s['max_solver_shift_min'].values()),.002)
        for p in ARTIFACTS:self.assertEqual(s['frozen_artifacts'][p.name],hash_file(p))
        self.assertEqual(s['forecast_sha256'],seal([self.old['future_daily'],self.old['future_phases']]))
        self.assertEqual(frozen(),self.old['frozen'])
        self.assertFalse(s['constants_changed'] or s['baseline_changed'] or s['forecast_changed'])
        self.assertEqual(s['future_reference_rows_used'],0)
if __name__=='__main__':unittest.main()
