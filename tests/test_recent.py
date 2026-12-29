"""Reproduce the modern interval without waiting for the full Kali traversal."""
from pathlib import Path
import json
import unittest

import canon as c
from aryabhatiya import Engine, calendar_jd, track
from diagnostics import investigation
from kali_transit import START, END, HALF, phase, closest, scan
from recent_eclipses import compare

SAVED=json.loads((Path(__file__).parents[1]/'validation/recent.json').read_text())


class EclipseRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with investigation('recent_regression',expected='49 phases, 8 NASA records',
                           model='ABH_ROOT',calendar='2025–2026 UT',backend='C11 and Python') as log:
            e=Engine(True)
            rows=[]
            for k in range(int(START/HALF)-1,int(END/HALF)+2):
                t=phase(e,k)
                if START<=t<END:
                    peak,geom=closest(e,t,k%2==0)
                    rows.append(dict(k=k,phase=t,latitude=e.latitude('Moon',t),
                                     solar=k%2==0,edge_time=peak,geometry=geom))
            cls.run_data=compare(dict(alignments=rows,scan=SAVED['scan']),log)
            cls.rows=cls.run_data['rows']
            cls.short=scan(e,log,end=365)['scan']

    def test_origin(self):
        self.assertAlmostEqual(c.EPOCH_UT,calendar_jd('-3101-02-18T06:00','julian')-c.LANKA_EAST/360)
        self.assertEqual([track(k,0) for k in ('Sun','Moon','MoonApsis','MoonNode')],[0,0,90,180])
        self.assertEqual(self.short['total']['full'],12)
        self.assertEqual(self.short['total']['new'],12)
        self.assertAlmostEqual(self.short['first_phase'],SAVED['scan']['first_phase'])
        last=int(END/HALF)
        self.assertEqual(last,sum(SAVED['scan']['total'][k] for k in ('new','full')))
        self.assertAlmostEqual(phase(Engine(),last),SAVED['scan']['last_phase'])
        self.assertTrue(phase(Engine(),last+1)>END)
        self.assertLess(SAVED['scan']['max_root_error_deg'],1e-7)

    def test_catalogue(self):
        self.assertEqual(self.run_data['counts'],dict(neither=39,miss=4,paired=4,extra=2))
        self.assertEqual(len(self.rows),49)
        self.assertTrue(all(r['phase_error_min']<0 for r in self.rows))
        self.assertEqual([r['nasa']['id'] for r in self.rows if r['status']=='miss'],
                         ['LE09706','LE09707','SE09565','SE09566'])
        self.assertEqual([r['phase_ut'][:10] for r in self.rows if r['status']=='extra'],
                         ['2026-03-18','2026-09-11'])
        self.assertFalse(any(r.get('same_kind') for r in self.rows))
        self.assertEqual([r['kind'] for r in self.rows if r['status']=='paired'],
                         ['total','annular','partial','total'])

    def test_direct_search(self):
        events=Engine().eclipses(START,END)
        self.assertEqual([r['kind'] for r in events],['partial','partial','partial','total'])
        for row,expected in zip(events,[r for r in self.rows if r['geocentric']],strict=True):
            self.assertAlmostEqual(row['phase_jd_ut']-c.EPOCH_UT,expected['ahargana'],places=7)
        solar=[r for r in self.rows if r['site']]
        self.assertEqual(len(solar),4)
        for r in solar:
            self.assertTrue(next(x for x in r['contacts'] if x['contact']=='maximum')['above'])
        self.assertFalse(any(r['reference_site']['above'] for r in self.rows if 'reference_site' in r))

    def test_published_rows(self):
        for r,v in zip(self.rows,SAVED['rows'],strict=True):
            for key in ('nasa','nasa_phase','status','body','kind','phase_ut','geocentric'):
                self.assertEqual(r[key],v[key])
            self.assertAlmostEqual(r['clearance'],v['clearance'],places=5)
            self.assertAlmostEqual(r['phase_error_min'],v['phase_error_min'],places=4)
