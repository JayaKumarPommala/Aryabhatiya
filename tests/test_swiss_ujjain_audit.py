import json, math, unittest
from pathlib import Path
from swiss_ujjain_audit import (exact_cone, solar_discs, intervals, intersect,
    visible_label, zenith, state, source_ranges, SITE, LAT, EAST,
    RE, RS, RM, GLOBAL, LOCAL)
from swiss_full_scale import Clock, c, native_tracks, seal, frozen, hash_file
from aryabhatiya import calendar_jd
from lunar_observer_audit import norm, vec, dot
from swiss_eclipse_trace import label

class UjjainAuditTest(unittest.TestCase):
    def test_literal_sources(self):
        self.assertEqual(len(source_ranges()),9)
        self.assertAlmostEqual(LAT,23.18239)
        self.assertAlmostEqual(EAST,75.77643)
    def test_exact_cone_lunar_normal(self):
        s,mo=459585.,34377.
        g=exact_cone(s,mo,180.,.5,False)
        k=(RS-RE)/s
        x=mo*math.cos(math.radians(.5))
        h=mo*math.sin(math.radians(.5))
        self.assertAlmostEqual(g['gaps']['outer'],h*math.sqrt(1-k*k)+k*x-RE-RM,places=8)
        self.assertAlmostEqual(g['gaps']['inner']-g['gaps']['outer'],2*RM)
        self.assertLess(g['gaps']['penumbra'],g['gaps']['outer'])
    def test_zero_separation(self):
        g=solar_discs((459585.,0.,0.),(34377.,0.,0.))
        self.assertLess(g['gaps']['outer'],0)
        self.assertAlmostEqual(g['separation_deg'],0.)
        self.assertTrue(g['gaps']['total']<0 or g['gaps']['annular']<0)
        self.assertFalse(g['gaps']['total']<0 and g['gaps']['annular']<0)
    def test_narrow_and_horizon_contacts(self):
        a=intervals(lambda t:(t-.371)**2-.0001**2,0.,1.,48)
        self.assertEqual(len(a),1)
        self.assertAlmostEqual(a[0][0],.3709,places=8)
        self.assertAlmostEqual(a[0][1],.3711,places=8)
        self.assertEqual(intersect([(0.,.6)],[(.4,1.)]),[(.4,.6)])
        self.assertEqual(visible_label(dict(outer=[],inner=[],penumbra=[(.4,.6)]),False),'none')
        self.assertEqual(visible_label(dict(outer=[],inner=[],penumbra=[(.4,.6)]),False,True),'penumbral')
    def test_mean_clock_zenith(self):
        cl=Clock(native_tracks(c.EPOCH_UT),0)
        j=calendar_jd('2000-06-21T12:00:00');z=state(cl,j,'native')
        v,t=zenith(z)
        self.assertAlmostEqual(norm(v),1.,places=14)
        self.assertAlmostEqual((t-z['tr']['Sun'])%360,(360*((j-c.EPOCH_UT)%1)-90+EAST-c.LANKA_EAST)%360,places=11)
    def test_sealed_review_and_phase_coverage(self):
        old=Path('validation/swiss_full_scale.json');prior=Path('validation/swiss_eclipse_trace.json')
        d=json.loads(old.read_text());q=json.loads(Path('validation/swiss_ujjain_audit.json').read_text());s=q['summary']
        self.assertEqual(s['old_sha256'],hash_file(old));self.assertEqual(s['previous_trace_sha256'],hash_file(prior))
        self.assertEqual(s['forecast_sha256'],seal([d['future_daily'],d['future_phases']]))
        self.assertEqual(frozen(),d['frozen']);self.assertEqual(s['old_seal'],d['seal'])
        self.assertEqual(len(q['cases']),17);self.assertEqual(len(q['phase_results']),668)
        self.assertEqual(sum(r['count'] for r in s['season_transfers']),1920)
        self.assertFalse(s['constants_changed']);self.assertFalse(s['forecast_changed'])
        self.assertEqual(s['future_reference_rows_used'],0)
        self.assertEqual(s['global_groups']['all']['mean_match'],651)
        for g in (s['global_groups']['all'],s['local_groups']['all']):
            for p in GLOBAL if 'literal_lunar_chord_match'in g else LOCAL:
                self.assertEqual(sum(g.get(p+'_'+k,0) for k in ('match','miss','false_positive','type_mismatch')),668)
        for r in q['phase_results']:
            self.assertTrue(r['reference_global']!='none' or r['reference_local_extended']=='none')
        self.assertEqual(s['factorial_matches']['0'],s['global_recovered']['direct_tangent'])
        self.assertEqual(s['global_recovered'],dict.fromkeys(GLOBAL,0))
        self.assertEqual(s['local_groups']['all']['mean_match'],658)
        self.assertEqual(s['local_groups']['all']['reference_events'],32)
        self.assertEqual(s['local_groups']['all']['mean_false_positive'],9)
        self.assertEqual(s['local_groups']['all']['mean_type_mismatch'],1)
        self.assertEqual(s['factorial_matches']['15'],16)
        self.assertEqual(d['seal'],s['old_seal'])
        self.assertEqual(q['inverse_constraints']['impossible_ids'],[126252,126310,126522,126698,126756])
        visible=[r for r in q['phase_results'] if r['reference_local_extended']!='none']
        self.assertEqual(len(visible),53)
        for r in visible:
            flags=r['reference_site']['official_local']['flags']
            expected='total' if flags&4 else 'annular' if flags&8 else 'partial' if flags&16 else 'penumbral' if flags&64 else 'none'
            self.assertEqual(expected,r['reference_local_extended'])

if __name__=='__main__':unittest.main()
