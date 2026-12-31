import json,unittest,math
from pathlib import Path
import canon as c
from aryabhatiya import calendar_jd,delta
from swiss_full_scale import Clock,native_tracks,frozen,seal,hash_file
from swiss_ujjain_audit import state
from swiss_parallax_plane_audit import (plane,signed_parallax,rates,sources,PLANES,LOCAL,OLD,TRACE,PRIOR,LAST)
from swiss_node_factor_audit import plane_beta,factorial,shapley

class ParallaxPlaneTest(unittest.TestCase):
    def test_source_witnesses(self):
        self.assertEqual(len(sources()),14)
    def test_plane_rotation_closure(self):
        clock=Clock(native_tracks(c.EPOCH_UT),0)
        z=state(clock,calendar_jd('2026-02-17T12:00:00'),'native')
        for p in PLANES:
            v=plane(z,p)
            self.assertEqual((v['s'],v['mo']),(z['s'],z['mo']))
            self.assertLess(abs(v['plane_residual']),1e-14)
            self.assertLessEqual(abs(v['beta']),c.INCL[1])
        self.assertEqual(plane(z,'ecliptic_plane')['moon'],z['moon'])
    def test_bimba_and_relative_signed_components(self):
        clock=Clock(native_tracks(c.EPOCH_UT),0)
        z=state(clock,calendar_jd('2026-02-17T12:00:00'),'native')
        a,b=[signed_parallax(z,p) for p in LOCAL[2:]]
        self.assertEqual(a['corrected_separation_arcmin'],b['corrected_separation_arcmin'])
        self.assertEqual(a['relative_lambana_arcmin'],b['relative_lambana_arcmin'])
        self.assertEqual(a['relative_nati_arcmin'],b['relative_nati_arcmin'])
        self.assertAlmostEqual(a['corrected_longitude_arcmin'],a['longitude_arcmin']-a['relative_lambana_arcmin'])
        self.assertAlmostEqual(b['effective_outer_arcmin'],b['chosen_sun_radius_arcmin']+b['chosen_moon_radius_arcmin'])
        self.assertAlmostEqual(b['effective_inner_arcmin'],abs(b['chosen_sun_radius_arcmin']-b['chosen_moon_radius_arcmin']))
        self.assertEqual(a['parts']['Moon']['physical_radius_yoj'],c.MOON_D/2)
        self.assertEqual(a['parts']['Sun']['physical_radius_yoj'],c.SUN_D/2)
    def test_node_masks_and_attribution(self):
        n=dict(lon=90,node=5,inclination=4.5);r=dict(lon=91,node=4,inclination=5.15)
        v=factorial(n,r);s=shapley(v)
        self.assertEqual(len(v),8);self.assertAlmostEqual(v['0'],plane_beta(90,5,4.5))
        self.assertAlmostEqual(v['7'],plane_beta(91,4,5.15))
        self.assertAlmostEqual(sum(s.values()),v['7']-v['0'])
    def test_reviewed_artifacts(self):
        d=json.loads(Path('validation/swiss_parallax_plane.json').read_text());s=d['summary']
        n=json.loads(Path('validation/swiss_node_factors.json').read_text());q=n['summary']
        self.assertEqual(len(d['phase_results']),668);self.assertEqual(len(n['phase_results']),668)
        self.assertEqual(s['original_global_residuals'],17);self.assertEqual(s['original_local_residuals'],10)
        self.assertEqual(n['summary']['cases'],17);self.assertEqual(sum(r['count'] for r in s['season_transfers']),1920)
        self.assertEqual(sum(r['count'] for r in q['season_pairs']),1920)
        self.assertLess(s['max_plane_residual'],1e-12);self.assertLess(q['max_reference_plane_closure'],1e-10)
        g=s['groups']['all']
        for p in PLANES:
            self.assertEqual((g[p+'_global_match'],g[p+'_global_recovered'],g[p+'_global_regression']),(649,0,2))
        for p in LOCAL:
            self.assertEqual((g[p+'_local_match'],g[p+'_local_recovered'],g[p+'_local_regression']),(658,0,0))
        self.assertAlmostEqual(s['gati_metrics']['all_relative_gati_deg_day']['bias'],-0.2915290275821675,places=10)
        for p,sc in [(p,'global') for p in PLANES]+[(p,'local') for p in LOCAL]:
            self.assertEqual(sum(g.get(p+'_'+sc+'_'+o,0) for o in ('match','miss','type_mismatch','false_positive')),668)
        self.assertEqual(q['case_matches'],{'0':0,'1':3,'2':4,'3':1,'4':8,'5':8,'6':8,'7':8})
        self.assertEqual(q['reference_beta_outside_source_bound'],199)
        self.assertEqual(q['outside_by_phase'],{'new':100,'full':99})
        self.assertGreater(q['metrics']['all_inclination']['mae'],q['metrics']['all_node']['mae'])
        for r in n['phase_results']:
            self.assertAlmostEqual(sum(r['contributions_deg'].values())+r['native_plane_approximation_deg'],
                                   r['reference']['beta']-r['native']['beta'],places=10)
        old=json.loads(OLD.read_text());fore=seal([old['future_daily'],old['future_phases']])
        for m in (s,q):
            for p in (OLD,TRACE,PRIOR,LAST):self.assertEqual(m['frozen_artifacts'][p.name],hash_file(p))
            self.assertEqual(m['forecast_sha256'],fore)
            self.assertFalse(m['constants_changed'] or m['baseline_changed'] or m['forecast_changed'])
            self.assertEqual(m['future_reference_rows_used'],0)
        self.assertEqual(frozen(),old['frozen'])
if __name__=='__main__':unittest.main()
