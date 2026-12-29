import json
from pathlib import Path
import random
import unittest
import re
import aryabhatiya as ab
import canon as c
import gola
import epoch_audit as audit

ROOT = Path(__file__).resolve().parents[1]


class Gola(unittest.TestCase):
    def setUp(self):
        self.engine = ab.Engine()

    def test_canon(self):
        self.assertEqual((c.EARTH_D,c.SUN_D,c.MOON_D),(1050,4410,315))
        self.assertEqual(c.NODES,(20,60,40,80,100))
        self.assertEqual(c.INCL,(0,4.5,2,2,1.5,1,2))
        self.assertEqual(c.OBLIQUITY,24)
        self.assertEqual(c.KALI_YEARS,1986120000)

    def test_node_arguments(self):
        for body in ab.PLANETS:
            d = 1380.25
            g = gola.geometry(body,d)
            lon = (ab.track(body,d) if body in ('Mercury','Venus') else ab.longitude(body,d))
            self.assertAlmostEqual(g["latitude_argument_deg"],(lon-g["ascending_node_deg"])%360)
            self.assertAlmostEqual(g["karna"],g["manda_karna"]*g["sighra_karna"]/3438)
            self.assertAlmostEqual(g["latitude_deg"]*g["karna"],c.INCL[ab.BODIES.index(body)]*
                                   ab.jya(g["latitude_argument_deg"]))
            self.assertNotEqual(g["ascending_node_deg"],gola.geometry(body,d,True)["ascending_node_deg"])

    def test_lunar_node_crossing(self):
        self.assertEqual(self.engine.latitude('Sun',0),0)
        for d in range(-150,151):
            lat = self.engine.latitude('Moon',d)
            self.assertLessEqual(abs(lat),4.500001)
            self.assertGreaterEqual(lat*ab.jya(ab.longitude("Moon",d)-ab.track("MoonNode",d)),0)

    def test_shadow_example(self):
        length,width=gola.shadow_cone(459585,34377)
        self.assertEqual(length,143620.3125)
        self.assertAlmostEqual(width,798.67169294037)
        self.assertEqual(gola.half_duration(5,3,8),.5)
        self.assertIsNone(gola.half_duration(2,3,8))
        self.assertEqual(gola.half_duration(3,3,8),0)
        with self.assertRaises(ValueError):
            gola.half_duration(5,3,0)

    def test_calendar_and_horizon(self):
        for lat in (-60,0,22.5,60):
            self.assertEqual(gola.daylight_arc(lat,0),90)
            self.assertAlmostEqual(gola.daylight_arc(lat,90)+gola.daylight_arc(lat,270),180)
            day=self.engine.solar_day(92,lat,c.LANKA_EAST)
            self.assertEqual([r["event"] for r in day["events"]],["sunrise","sunset"])
            for r in day["events"]:
                t = r["jd_ut"]-c.EPOCH_UT
                self.assertLess(abs(gola.altitude_sine(t,(lat,c.LANKA_EAST),ab.longitude("Sun",t))),1e-7)
            self.assertAlmostEqual(day["daylight_nadi"],2.5*day["daylight_hours"])
        self.assertAlmostEqual(self.engine.solar_day(90,0,0)["daylight_hours"],12,delta=.02)
        self.assertAlmostEqual(self.engine.solar_day(90,0,90)["local_midnight_jd_ut"]-
                               self.engine.solar_day(90,0,0)["local_midnight_jd_ut"],-.25)

    def test_polar_and_bad_sites(self):
        for lat,state in [(80,'polar_day'),(-80,'polar_night')]:
            result=self.engine.solar_day(90,lat,0)
            self.assertEqual(result["state"],state)
            self.assertEqual(result["events"],[])
        for site in [(91,0),(0,-181),(0,None),(float("nan"),1)]:
            with self.assertRaises(ValueError):
                self.engine.eclipses(0,1,*site)

    def test_eclipse_contacts(self):
        seen=set()
        for coords in [(),(22.5,c.LANKA_EAST)]:
            for ev in self.engine.eclipses(0,750,*coords):
                seen.add((ev["body"],ev["kind"]))
                times = [r["ahargana"] for r in ev["contacts"]]
                self.assertEqual(times,sorted(times))
                self.assertIn(len(times),[3,5])
                for r in ev["contacts"]:
                    sep,a,b,_,_ = gola.separation(self.engine,r["ahargana"],ev["body"]=="Sun",coords)
                    if r["contact"]=="maximum":
                        self.assertLess(sep,a+b)
                    else:
                        self.assertAlmostEqual(sep, a+b if r["contact"] in ("first","last") else abs(a-b),delta=1e-5)
        self.assertEqual(seen,{("Sun","partial"),("Moon","partial"),("Moon","total")})

    def test_local_parallax_and_horizon(self):
        self.assertFalse(self.engine.eclipses(530,533))
        local, = self.engine.eclipses(530,533,22.5,c.LANKA_EAST)
        self.assertEqual(local["frame"],"local")
        ev, = self.engine.eclipses(11959,11960,22.5,c.LANKA_EAST)
        self.assertEqual(ev["kind"],"annular")
        self.assertFalse(ev["any_contact_or_maximum_above_horizon"])
        self.assertLess(ev["diameter_fraction_covered"],1)

    def test_epoch_recovery(self):
        r=audit.audit()
        self.assertEqual(r['proleptic_julian'],[-3101,2,18])
        self.assertEqual(len(r['all_solar_candidates']),12)
        self.assertEqual(len(r['weekday_candidates']),3)
        self.assertEqual(r['nilakantha_day_1668478']['date_td'],'1467-03-06')
        self.assertEqual([v['catalogue_minus_record_days'] for v in r['comparisons']],[0]*8+[-1]*5)
        self.assertEqual(r,json.loads((ROOT/'validation/epoch.json').read_text()))

    def test_reader(self):
        text = (ROOT/'index.html').read_text(encoding='utf8')
        self.assertEqual(re.findall(r'<article id="v([\d.]+)"',text),
                         [f'{i}.{j}' for i,n in enumerate((13,33,25,50),1) for j in range(1,n+1)])
        self.assertEqual(text.count('class="dev"'),121)
        self.assertEqual(text.count('class="iast"'),121)
        self.assertIn('भखि',text)

    def test_native_latitudes(self):
        if not any((ROOT/n).exists() for n in ['libarya.so','libarya.dylib','arya.dll']):
            self.skipTest("Build the C library first")
        gen=random.Random(3730)
        for moving in (False,True):
            py=ab.Engine(moving_nodes=moving)
            native=ab.Engine(True,moving_nodes=moving)
            for d in [0,-c.DAYS*3//4,*(gen.uniform(-3000000,3000000) for _ in range(1000))]:
                for body in ab.BODIES:
                    self.assertAlmostEqual(py.latitude(body,d),native.latitude(body,d),delta=1e-10)
            for ref,obs in zip(py.eclipses(0,750,0,75),native.eclipses(0,750,0,75),strict=True):
                self.assertEqual(ref["kind"],obs["kind"])
                self.assertAlmostEqual(ref["maximum_jd_ut"],obs["maximum_jd_ut"],delta=1e-6)
