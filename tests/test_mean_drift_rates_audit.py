import unittest
from aryabhatiya import calendar_jd, delta
from mean_drift_rates_audit import interval
from mean_node_apogee_seed_audit import seeds, state
from lahiri_reference_audit import swiss
import swisseph as swe

class MeanDriftRateTests(unittest.TestCase):
    def test_interval_units(self):
        a=dict(label='a',jd_ut=1000,node_seeded_unwrapped_deg=0,apogee_seeded_unwrapped_deg=0)
        b=dict(label='b',jd_ut=37525,node_seeded_unwrapped_deg=.4,apogee_seeded_unwrapped_deg=-.3)
        q=interval(a,b)
        self.assertAlmostEqual(q['node_deg_century'],.4)
        self.assertAlmostEqual(q['apogee_deg_century'],-.3)
    def test_direct_node_drift_1900_2026(self):
        seed=seeds(); values=[]
        for date in ('1900-01-01T12:00:00Z','2026-12-31T12:00:00Z'):
            jd=calendar_jd(date);q=state(jd,'both',seed)
            values.append((jd,delta(q['pata']-swiss(jd,swe.MEAN_NODE,True)[0])))
        rate=delta(values[1][1]-values[0][1])*36525/(values[1][0]-values[0][0])
        self.assertGreater(rate,.35)
        self.assertLess(rate,.38)

if __name__=='__main__':unittest.main()
