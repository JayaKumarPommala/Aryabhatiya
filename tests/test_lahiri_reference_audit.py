import unittest
import swisseph as swe
from aryabhatiya import calendar_jd, delta
from lahiri_reference_audit import record, syzygy, native_syzygy

class LahiriReferenceTests(unittest.TestCase):
    def test_common_rotation_and_lahiri_mode(self):
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        for date in ('2009-07-22T00:00:00Z','2020-06-21T00:00:00Z'):
            jd=syzygy(calendar_jd(date))
            row=record(jd,date,lambda *args,**kwargs:None)
            self.assertLess(abs(row['swiss_lahiri_elongation']),1e-5)
            self.assertLess(abs(row['rotation_agreement_deg']),1e-8)
            for key in ('common_rotation_invariance_deg','common_rotation_residual_invariance_deg','node_argument_rotation_invariance_deg','manda_argument_rotation_invariance_deg'):
                self.assertLess(abs(row[key]),1e-9)
            self.assertGreater(row['lahiri_mean_ayanamsa_deg'],23)
            self.assertLess(row['lahiri_mean_ayanamsa_deg'],25)
            self.assertEqual(row['season']['ayana'],'Dakṣiṇāyana' if date.startswith('2009') else 'Uttarāyaṇa')
            self.assertLess(abs(delta(row['arya_elongation'])),5)
            self.assertLess(abs(jd-native_syzygy(calendar_jd(date))),1)
            for body in ('sun','moon','mean_node','mean_apogee'):
                self.assertLess(abs(row['arya_minus_swiss_lahiri_hypothesis'][body]),180)
            self.assertAlmostEqual(row['swiss_relative_angles']['moon_mean_node'],delta(row['swiss_lahiri']['moon']-row['swiss_lahiri']['mean_node']),places=10)
            self.assertAlmostEqual(row['arya_relative_angles']['moon_mean_apogee'],delta(row['arya_native_zodiac']['moon']-row['arya_native_zodiac']['mandocca']),places=10)

if __name__=='__main__': unittest.main()
