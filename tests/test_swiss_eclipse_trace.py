import json
import math
import unittest
from pathlib import Path
from swiss_full_scale import seal, hash_file, frozen
from swiss_eclipse_trace import arc_minimum, solar_surface, RE, RS, RM, label
from intersection_audit import cone_distance

class EclipseTraceTest(unittest.TestCase):
    def test_arc_minimum(self):
        v,t=arc_minimum([(1,0,0),(-1,0,0)],1.5,.3)
        self.assertAlmostEqual(v,0,places=12)
        self.assertAlmostEqual(t,math.pi/2,places=12)
        v,t=arc_minimum([(1,0,0)],0,.5)
        self.assertAlmostEqual(v,math.cos(.5),places=12)
    def test_far_side_antumbra_is_not_a_hybrid(self):
        d=440000.;k=(RS-RM)/d;apex=RM/k
        g=dict(axis_x=apex-RE/2,axis_offset=0.,sun_moon_distance=d)
        old={n:cone_distance(g['axis_x'],0,RM,(RS+RM)/d if n=='penumbra' else k,n)-RE
             for n in ('umbra','antumbra','penumbra')}
        self.assertEqual(label(old,True),'hybrid')
        q=solar_surface(g)
        self.assertEqual(label(q['gaps'],True),'total')
        self.assertGreater(q['gaps']['antumbra'],0)
        for w in q['witness'].values():self.assertGreaterEqual(w['sun_facing_dot'],-1e-7)
    def test_surface_matches_dense_meridian(self):
        for h in (0,100,500,700,1000):
            for x in (33000,34000,35000):
                d=440000.;g=dict(axis_x=x,axis_offset=h,sun_moon_distance=d)
                q=solar_surface(g);k=(RS-RM)/d;kp=(RS+RM)/d;L=RM/k
                center=math.atan2(-h,-(x+d));half=math.acos(RE/math.hypot(x+d,h))
                minima=dict.fromkeys(q['gaps'],float('inf'))
                for i in range(2001):
                    t=center-half+2*half*i/2000;X=x+RE*math.cos(t);Y=abs(h+RE*math.sin(t))
                    vals=dict(penumbra=max(-X,Y-RM-kp*X),umbra=max(-X,X-L,Y-RM+k*X),antumbra=max(L-X,Y+RM-k*X))
                    for n,v in vals.items():minima[n]=min(minima[n],v)
                for n,v in minima.items():
                    self.assertLessEqual(q['gaps'][n],v+1e-8)
                    self.assertLess(abs(q['gaps'][n]-v),1.)
    def test_frozen_data_and_all_phases(self):
        old=Path('validation/swiss_full_scale.json');d=json.loads(old.read_text())
        q=json.loads(Path('validation/swiss_eclipse_trace.json').read_text());s=q['summary']
        self.assertEqual(hash_file(old),s['old_artifact_sha256'])
        self.assertEqual(frozen(),d['frozen'])
        self.assertEqual(seal([d['future_phases'],d['future_daily']]),s['forecast_digest'])
        self.assertEqual(d['seal'],s['old_seal']);self.assertEqual(s['future_reference_rows_used'],0)
        self.assertEqual(len(q['phase_results']),668);self.assertEqual(len(q['cases']),20)
        self.assertEqual(s['resolved_original'],dict(surface=2,mean=3,direction_only=10,reference_geometry=19))
        self.assertEqual(s['new_discrepancies'],dict(surface=0,mean=0))
        self.assertEqual(s['groups']['all']['mean_match'],651)
        self.assertEqual(sum(r['count'] for r in s['season_transfers']),1920)
        self.assertEqual(s['old_false_positives_lower_latitude'],8)
        for k in (126498,126580):
            r=next(x for x in q['cases'] if x['k']==k)
            self.assertLess(r['whole_sphere_minima']['antumbra']['gap'],0)
            self.assertGreater(r['surface_minima']['antumbra']['gap'],0)
        self.assertEqual(next(x for x in q['cases'] if x['k']==126557)['swiss_lunar_how']['flags'],4)
        self.assertLess(max(map(abs,q['epoch']['frame_invariance_deg'].values())),1e-10)
