import unittest
import canon as c
from aryabhatiya import Engine, calendar_jd, delta
from gola import geometry, separation
from mean_node_apogee_seed_audit import seeds, state, native_phase, ujjain_screen

class MeanSeedAuditTests(unittest.TestCase):
    def test_native_path_matches_existing_engine(self):
        seed=seeds(); engine=Engine()
        for date in ('2009-07-22T02:35:00Z','2020-06-21T06:42:00Z'):
            jd=calendar_jd(date); t=jd-c.EPOCH_UT; s=state(jd,'native',seed)
            self.assertAlmostEqual(delta(s['sun']-engine.longitude('Sun',t)),0,places=10)
            self.assertAlmostEqual(delta(s['moon']-engine.longitude('Moon',t)),0,places=10)
            self.assertAlmostEqual(s['beta'],geometry('Moon',t)['latitude_deg'],places=10)
            dist,a,b,_,_=separation(engine,t,True,(23.18239,75.77643))
            self.assertAlmostEqual(ujjain_screen(jd,'native',seed)['gap_arcmin'],dist-a-b,places=9)
    def test_seed_is_one_time_and_rates_unchanged(self):
        seed=seeds(); j=c.EPOCH_UT
        n=state(j,'native',seed); b=state(j,'both',seed)
        self.assertAlmostEqual(b['pata'],seed['swiss_mean_node'],places=10)
        self.assertAlmostEqual(b['mandocca'],seed['swiss_mean_apogee'],places=10)
        for date in ('2009-07-22T00:00:00Z','2020-06-21T00:00:00Z'):
            j=calendar_jd(date); n=state(j,'native',seed); b=state(j,'both',seed)
            self.assertAlmostEqual(delta(b['pata']-n['pata']),seed['node_offset'],places=9)
            self.assertAlmostEqual(delta(b['mandocca']-n['mandocca']),seed['apogee_offset'],places=9)
            self.assertAlmostEqual(native_phase(j,'native',seed),native_phase(j,'node_only',seed),places=9)

if __name__=='__main__': unittest.main()
