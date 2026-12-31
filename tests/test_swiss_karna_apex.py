import json,math,unittest
from pathlib import Path
from swiss_karna_apex_audit import (PROFILES,bounds,triangle,candidate,apex,
    distance_constraints,OLD,TRACE,PRIOR)
from swiss_full_scale import frozen,seal,hash_file,Clock,ORBITAL,native_tracks
from swiss_ujjain_audit import state,REFERENCE,RE,RS,RM
from aryabhatiya import calendar_jd
from gola import karna
import canon as c

class KarnaApexTest(unittest.TestCase):
    def test_source_distance_bounds(self):
        for i in range(2):
            lo,hi=bounds(i)
            f=ORBITAL*(c.MOON/c.SUN if i==0 else 1)/c.R
            for k in range(2881):
                value=f*karna(k/8,c.MANDA[i]);self.assertLessEqual(lo,value);self.assertLessEqual(value,hi)
    def test_triangle_and_native_distance(self):
        clock=Clock(native_tracks(c.EPOCH_UT),0)
        z=state(clock,calendar_jd('2026-02-17T12:00:00'),'native')
        for p in PROFILES:
            a=candidate(z,p)
            self.assertEqual((z['s'],z['mo']),(a['s'],a['mo']))
            for t in a['triangle']:self.assertLess(abs(t['triangle_closure']),1e-8)
    def test_axial_identity(self):
        for S in (442749.,459585.,477564.):
            M=(RM*S+(RS-RM)*RE)/RS
            a=apex(dict(s=S,mo=M))
            self.assertAlmostEqual(a['axis_apex_minus_near_surface'],0.,places=8)
            self.assertAlmostEqual(a['axis_moon_excess'],0.,places=8)
    def test_invariant(self):
        re,rs,rm=REFERENCE
        z=dict(s=450000.,mo=35000.)
        for S,M in ((23500.,60.),(23800.,64.)):
            x=distance_constraints(z,dict(s=S,mo=M,sin_s=rs/re/S,sin_m=rm/re/M),bounds(0),bounds(1))
            for n,r,rr in [('Sun',RS,rs),('Moon',RM,rm)]:
                self.assertAlmostEqual(x[n]['angular_to_parallax'],r/RE/(rr/re),places=12)
    def test_reviewed_replay(self):
        d=json.loads(Path('validation/swiss_karna_apex.json').read_text());s=d['summary'];g=s['groups']['all']
        self.assertEqual(len(d['phase_results']),668);self.assertEqual(len(d['cases']),17)
        self.assertEqual(s['phase_count'],668);self.assertEqual(sum(r['count'] for r in s['season_transfers']),1920)
        for p in PROFILES:
            for sc in ('global','local'):
                self.assertEqual(sum(g.get(p+'_'+sc+'_'+o,0) for o in ('match','miss','false_positive','type_mismatch')),668)
        self.assertEqual([g['literal_bhuja_global_match'],g['literal_bhuja_global_recovered'],g['literal_bhuja_global_regression']],[651,1,1])
        self.assertEqual([g['literal_bhuja_local_match'],g['literal_bhuja_local_recovered'],g['literal_bhuja_local_regression']],[657,1,2])
        self.assertEqual([g['complementary_global_match'],g['complementary_local_match']],[651,658])
        self.assertEqual(s['incompatible_independent_distance_cases'],{'Sun':17,'Moon':17})
        self.assertEqual([sum(not r['distance_constraints'][n]['parallax_in_bound'] for r in d['cases']) for n in ('Sun','Moon')],[17,13])
        for f in (OLD,TRACE,PRIOR):self.assertEqual(hash_file(f),s['frozen_artifacts'][f.name])
        old=json.loads(OLD.read_text())
        self.assertEqual(s['forecast_sha256'],seal([old['future_daily'],old['future_phases']]))
        self.assertEqual(frozen(),old['frozen'])
        self.assertFalse(s['constants_changed'] or s['forecast_changed'] or s['baseline_changed'])
        self.assertEqual(s['future_reference_rows_used'],0)
if __name__=='__main__':unittest.main()
