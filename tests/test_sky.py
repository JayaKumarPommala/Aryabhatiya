"""Independent limits and reconstruction of the saved inverse test."""
import json
from math import hypot, sqrt
import unittest

import canon as c
from diagnostics import investigation
from sky_audit import ROOT, NAMES, SOURCE, elongations, evaluate


def rate_bounds():
    """Propagate conservative upper bounds on degree/day through III.17–24."""
    a = max(c.DIFF)/c.STEP/c.R
    b = max(hypot(x,y) for x,y in zip(c.JYA,reversed(c.JYA)))/c.R

    def arc_slope(upper):
        return max(c.R*c.STEP/d for i,d in enumerate(c.DIFF) if c.JYA[i]/c.R<=upper)

    def size(pair):
        return max(pair)/360,abs(pair[1]-pair[0])/360

    v = [abs(n)*360/c.DAYS for n in c.REV]
    speeds = []
    for i in range(7):
        q,d = size(c.MANDA[i])
        slow = arc_slope(q)*a*(q+d)
        h,w = size(c.SIGHRA[i])
        fast = arc_slope(h*b)*a*(sqrt(2)*h+b*w)/(1-h*b)
        if i<2:
            speed = v[i]+slow*(v[i]+(v[7] if i else 0))
        elif i<4:
            mean = v[0]+slow*(v[0]+fast*(v[i]+v[0])/2)
            speed = mean+fast*(v[i]+mean)
        else:
            p = v[i]*(1+slow/2)
            p += fast*(p+v[0])/2
            mean = v[i]+slow*p
            speed = mean+fast*(v[0]+mean)
        speeds.append(speed)
    return [x+speeds[0] for x in speeds[1:]]


class SkyAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ROOT/'validation/sky.json').read_text())

    def test_pruning(self):
        from aryabhatiya import arc
        with investigation('sky_bounds',verses=['I.10–12','III.17–24'],
                           backend='ABH_ROOT',units='degrees/day') as event:
            rates = rate_bounds()
            event('relative_rates',upper=rates)
            for speed,limit in zip(rates,[16,256,256,256,4,4],strict=True):
                self.assertLess(speed,limit)
            def max_manda(i):
                return arc(c.R*max(c.MANDA[i])/360)
            self.assertLess(max_manda(0)+max_manda(1)+1,(c.MOON-c.SUN)*360/c.DAYS)
            self.assertLess(max_manda(0)+max_manda(6)+arc(1.01*c.R*max(c.SIGHRA[6])/360),20)

    def test_observed_and_control(self):
        r = self.report
        self.assertEqual(r['source'],json.loads(SOURCE.read_text()))
        obs = [r['source']['degrees'][b] for b in NAMES]
        for x,y in zip(elongations(obs),elongations([(z+98)%360 for z in obs])):
            self.assertAlmostEqual(x,y)
        self.assertEqual(r['control']['elapsed'],r['control_day'])
        self.assertLess(r['control']['worst_deg'],1e-6)
        self.assertEqual(r['scan']['days'],len(range(3,c.DAYS//4,7)))
        for row in r['scan']['continuous']:
            self.assertEqual(row['windows'],(c.MOON-c.SUN)//4)
            self.assertEqual(sum(row['pruned'])+row['possible'],(row['windows']+row['cells'])//2)
        self.assertEqual(r['scan']['continuous'][0]['possible'],0)
        for candidate in [*r['scan']['ranked'],r['calendar']]:
            test = evaluate(candidate['elapsed'],r['fraction'],elongations(obs))
            self.assertAlmostEqual(test['worst_deg'],candidate['worst_deg'])
            self.assertEqual(candidate['elapsed']%7,3)
