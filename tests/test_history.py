import json
import unittest
from pathlib import Path

import historical_audit as h
from diagnostics import investigation
from aryabhatiya import longitude, track, delta
from canon import BODIES, TRACKS


class History(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with investigation('history_regression',source='evidence/history.json and eclipse_span.csv',
                           expected='same calendar, print and degree residuals') as log:
            cls.data=h.run(log)

    def test_reviewed_export(self):
        stored=json.loads((Path(h.BASE)/'validation/history.json').read_text())
        self.assertEqual(self.data['origin'],stored['origin'])
        for key in ('report','drg','sources'):
            self.assertEqual(self.data[key],stored[key])
        for key in ('before','after','pair'):
            for a,b in zip(self.data['haridatta'][key],stored['haridatta'][key],strict=True):
                self.assertAlmostEqual(a,b,places=8)

    def test_two_clocks(self):
        r=self.data['report']
        self.assertEqual(r['matched'],45)
        self.assertEqual(r['negative_saturn'],457704)
        self.assertEqual(r['forward_local'],[1903397.5]*2)
        self.assertEqual(r['reverse_local'],[588466,588466.25])
        self.assertEqual([v['body'] for v in r['rows'] if v['midnight']!=v['sunrise']],['Mercury','Jupiter'])

    def test_conditional_origin(self):
        o=self.data['origin']
        self.assertEqual([o['solar_events'],o['lunar_events'],o['matches'],len(o['friday'])],[3539,3611,93,12])
        self.assertEqual(o['julian'],[-3101,2,18])
        for v in [o,*o['sensitivity']]:
            self.assertEqual(v['strict'],[588466])
            self.assertEqual(v['nights'],[588466])
        self.assertEqual(o['broad'],[287431,478937,588466])
        self.assertEqual([len(k) for k in o['omitted_one']],[1,3,1,1,1,1,1,1])
        self.assertEqual(o['lunar_ut_offsets'],[-1]*5)
        self.assertTrue(all(row['holdout'] for row in o['friday']))

    def test_kerala(self):
        self.assertEqual([v['offset'] for v in self.data['drg']],
                         [1222,11702,-15334,9360,-13440,-14400,180,-10740,14880])
        x=self.data['haridatta']
        self.assertEqual(x['years'],1504)
        self.assertEqual(x['minutes']['Mercury'],'2688')
        self.assertEqual([round(e,3) for e in x['after']],[-3.952,9.156,-0.254,-3.764,2.466,-8.102])
        self.assertEqual([round(e,3) for e in x['pair']],[18.090,10.568])

    def test_unaltered_equations(self):
        for day in [0,1.5,1234567.89,1872937.46,394479374.9]:
            positions={n:track(n,day) for n in TRACKS}
            for name in BODIES[:7]:
                self.assertAlmostEqual(delta(h.longitude_from_means(name,positions)-longitude(name,day)),0,places=8)
