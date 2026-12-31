import json,unittest
from pathlib import Path
import canon as c
from aryabhatiya import calendar_jd,delta,track
from swiss_full_scale import Clock,frozen,seal,hash_file
from swiss_pata_epoch_audit import (ARTIFACTS,OLD,TRACE,PROFILES,RATE,CUT,rational_node,source_ledger,
    state,cutoff_anchor,candidate,inverse_contact,site_state,EXTRA,set_node)
from swiss_pata_review import min_span

class PataEpochTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old=json.loads(OLD.read_text());t=json.loads(TRACE.read_text())
        cls.cl=Clock(t['epoch']['mean_seed'],cls.old['rotation'],dict(cls.old['models'],**t['mean_models']))
    def test_source_epoch_and_fixed_rate(self):
        self.assertEqual(rational_node(c.EPOCH_UT),180)
        self.assertEqual(c.NODE,232226)
        for y in ('-3100-01-01','0499-01-01','1900-12-31','2000-01-01','2026-12-31'):
            j=calendar_jd(y);self.assertAlmostEqual(delta(rational_node(j)-track('MoonNode',j-c.EPOCH_UT)),0,places=8)
        self.assertLess(RATE,0);self.assertEqual(len(source_ledger()),16)
    def test_node_transplant_preserves_phase(self):
        j=calendar_jd('2025-03-14T06:35:00');z=state(self.cl,j);a=cutoff_anchor(self.cl)
        for p in PROFILES:
            v=candidate(z,self.cl,a,p)
            self.assertEqual((v['moon'],v['sun'],v['s'],v['mo']),(z['moon'],z['sun'],z['s'],z['mo']))
            self.assertLessEqual(abs(v['beta']),c.INCL[1])
            self.assertEqual(v['tr']['MoonApsis'],z['tr']['MoonApsis'])
        self.assertAlmostEqual(delta(candidate(state(self.cl,CUT),self.cl,a,'cutoff_fixed_node')['tr']['MoonNode']-state(self.cl,CUT)['tr']['MoonNode']),0)
        a0=candidate(z,self.cl,a,'cutoff_fixed_node');a1=candidate(state(self.cl,j+1),self.cl,a,'cutoff_fixed_node')
        self.assertAlmostEqual(delta(a1['tr']['MoonNode']-a1['rotation']-a0['tr']['MoonNode']+a0['rotation']),RATE)
    def test_geocentric_invariance_and_inverse(self):
        z=state(self.cl,calendar_jd('2025-03-14T06:35:00'))
        a=site_state(z,False,EXTRA['exmouth']);b=site_state(z,False,EXTRA['neuquen'])
        self.assertEqual(a['gaps'],b['gaps'])
        self.assertEqual(a['geocentric_node_argument'],b['geocentric_node_argument'])
        self.assertNotEqual(a['sightline_node_argument'],b['sightline_node_argument'])
        self.assertAlmostEqual(min_span([[359.,100],[1.,200]]),2)
        self.assertIsNone(min_span([[10],[]]))
    def test_reviewed(self):
        d=json.loads(Path('validation/swiss_pata_epoch.json').read_text());s=d['summary'];rows=d['phase_results']
        self.assertEqual(len(rows),668);self.assertEqual(len({r['k'] for r in rows}),668)
        self.assertGreater(s['annual_count'],5120);self.assertEqual(s['source_epoch_node'],180)
        self.assertLess(s['max_rational_closure_deg'],1e-8)
        self.assertAlmostEqual(d['annual'][0]['drift_mean_deg'],0)
        self.assertAlmostEqual(d['annual'][-1]['cumulative']['seed'],d['annual'][-1]['native_unwrapped_deg'],places=7)
        self.assertEqual(sum(r['count'] for r in s['season_transfers']),1920)
        for p in PROFILES:
            for scope in ('global','local'):
                exp='expected_'+scope;base='mean_'+scope;g=s['groups']['all']
                self.assertEqual(g[p+'_'+scope+'_match'],sum(r[scope+'_types'][p]==r[exp] for r in rows))
                self.assertEqual(g[p+'_'+scope+'_recovered'],sum(r[scope+'_types'][p]==r[exp]!=r[base] for r in rows))
                self.assertEqual(g[p+'_'+scope+'_regression'],sum(r[scope+'_types'][p]!=r[exp]==r[base] for r in rows))
        self.assertEqual(s['site_count'],9)
        self.assertEqual(s['full_ledger_sha256'],hash_file(Path(s['full_ledger_path'])))
        full=json.loads(Path(s['full_ledger_path']).read_text())
        self.assertEqual(len(full['annual']),len(d['annual']))
        self.assertEqual(len(full['phase_results']),len(rows))
        self.assertEqual([r['drift_mean_deg'] for r in full['annual']],[r['drift_mean_deg'] for r in d['annual']])
        self.assertEqual(len(s['observation_inverse']['per_contact_root_counts']),4)
        self.assertFalse(s['observation_inverse']['pair_available'])
        for o in d['observations']:
            for e in o['evidence']:self.assertIn('swiss_sightline',e)
        for p in ARTIFACTS:self.assertEqual(s['frozen_artifacts'][p.name],hash_file(p))
        self.assertEqual(s['forecast_sha256'],seal([self.old['future_daily'],self.old['future_phases']]))
        self.assertEqual(frozen(),self.old['frozen'])
        self.assertFalse(s['constants_changed'] or s['baseline_changed'] or s['forecast_changed'])
        self.assertEqual(s['future_reference_rows_used'],0)

if __name__=='__main__':unittest.main()
