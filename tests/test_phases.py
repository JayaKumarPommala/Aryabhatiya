from pathlib import Path
import json
import unittest

from aryabhatiya import Engine
from diagnostics import investigation
from phase_audit import cases, sensitivity


class EclipsePhases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1]/'validation/phases.json'
        cls.saved = json.loads(path.read_text())
        references = {r['date']:(r['ut'],r['target']) for r in cls.saved['angular']['rows']}
        with investigation('phase_regression', time='Julian UT', backend='ABH_ROOT',
                           evidence=['II.31','III.25','IV.38–42','Siddhāntadīpikā 70–95']) as event:
            cls.results = cases(Engine(),references,event)
            cls.angular = sensitivity(Engine(),references,event)

    def test_catalogue_comparison(self):
        for r,prior,minutes in zip(self.results,self.saved['cases'],
                                   [-235.255,-229.134,-224.351],strict=True):
            self.assertEqual(r['id'],prior['id'])
            self.assertAlmostEqual(r['residual_min'],minutes,places=3)
            self.assertAlmostEqual(r['computed_ut_min'],prior['computed_ut_min'],places=4)
            self.assertLess(max(map(abs,r['check_seconds'])),.01)
            self.assertLess(r['proportion']['first_nadi'],0)
            self.assertGreater(r['proportion']['gap_arcmin'],0)
        self.assertEqual(sum(v['count'] for v in self.saved['controls']),7420)
        self.assertEqual(sum(v['early'] for v in self.saved['controls'] if v['first']==1401),2473)

    def test_local_contacts(self):
        a,b,c = [r['locations'] for r in self.results]
        self.assertEqual([s['site'] for s in a],['Aśvattha','Gokarṇa'])
        for site in a+c:
            self.assertLess(site['chord_arcmin2'],0)
            self.assertGreater(site['min_clearance_arcmin'],0)
            self.assertEqual(site['contacts'],[])
        for site in a+b:
            self.assertLess(site['axis_shift_min'],0)
        self.assertAlmostEqual(a[1]['min_clearance_arcmin'],8.96458,places=4)
        self.assertGreater(b[0]['chord_arcmin2'],0)
        self.assertFalse(any(s['above'] for s in b[0]['contacts']))
        self.assertAlmostEqual(b[0]['contacts'][-1]['from_rise_min'],-39.34,places=2)
        self.assertAlmostEqual(c[0]['axis_shift_min'],0,places=4)
        self.assertAlmostEqual(c[0]['min_clearance_arcmin'],27.56553,places=4)

    def test_reference_day(self):
        self.assertEqual(len(self.angular['rows']),13)
        self.assertEqual([round(x['printed_deg'],4) for x in self.angular['tracks']],
                         [.25,304.1,99.95,143.9167])
        for r in self.angular['rows']:
            self.assertAlmostEqual(r['mean'],76.28154,places=4)
            self.assertAlmostEqual(r['mean']+r['apsis']+r['remainder'],r['gap'])
        for r in self.results:
            entry, = [s for s in self.angular['rows'] if s['id']==r['id']]
            self.assertAlmostEqual(entry['gap'],r['reference_gap_arcmin'],places=5)
            self.assertGreater(entry['apsis'],0)
