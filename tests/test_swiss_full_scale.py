import unittest,json
from pathlib import Path
from aryabhatiya import Engine,calendar_jd,delta
from swiss_full_scale import Clock, native_tracks, c, PROFILES
class SwissFullScaleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads(Path('validation/swiss_full_scale.json').read_text())
    def test_source_parity(self):
        e=Engine();clock=Clock(native_tracks(c.EPOCH_UT),0)
        for y in range(-3100,2028,97):
            j=calendar_jd(f'{y:04d}-07-01')
            snap=clock.snapshot(j,'native')
            for b,q in snap['bodies'].items():
                self.assertAlmostEqual(delta(q[0]-e.longitude(b,j-c.EPOCH_UT)),0,places=7)
                self.assertAlmostEqual(q[1],e.latitude(b,j-c.EPOCH_UT),places=7)
    def test_split(self):
        d=self.d;s=d['summary']
        self.assertEqual((s['training_windows'],s['training_samples'],s['validation_daily'],s['phase_count'],s['future_daily'],s['future_phases']),(52,832,9862,668,365,25))
        self.assertEqual(max(r['year'] for r in d['historical']),1900)
        self.assertEqual(s['future_reference_rows_used'],0)
        self.assertEqual(len(d['ephe']['files']),20)
        self.assertTrue(s['native_unchanged']);self.assertFalse(s['constants_changed'])
        self.assertEqual(d['future_daily'][0]['ut'],'2027-01-01T12:00:00')
        self.assertEqual(d['future_daily'][-1]['ut'],'2027-12-31T12:00:00')
        self.assertTrue(all(set(r['profiles'])==set(PROFILES) and 'reference' not in r for r in d['future_daily']))
    def test_negative_results(self):
        s=self.d['summary'];a=s['eclipses']['historical_overlay']['all'];b=s['eclipses']['swiss_seed']['all']
        self.assertEqual((a['true_positive'],a['reference_events'],a['false_positive'],a['type_mismatch']),(100,100,8,12))
        self.assertEqual((b['true_positive'],b['miss'],b['false_positive']),(0,100,112))
        self.assertAlmostEqual(s['phase_groups']['all']['historical_overlay']['mae'],12.014026948791779)
        self.assertEqual(sum(v['count'] for v in s['season_transfers']),1920)
        self.assertEqual(s['penumbral_reference_count'],21)
        self.assertEqual(s['paired_contact_metrics']['historical_overlay']['lunar_umbral']['duration_min']['n'],40)
if __name__=='__main__':unittest.main()
