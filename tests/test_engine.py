import ctypes as ct
from fractions import Fraction
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import unittest

import aryabhatiya as a
import canon as c

ROOT = Path(__file__).resolve().parents[1]
# Reference values exported separately from archived ICRE V5.8.5 production_core.
VECTORS = {
    0: (2.101125, 5.019391741071429, 358.4504664019922, 0.8245907156117698,
        7.048766626816304, 0.0, 353.068673838798, 180.0),
    12345.5: (288.82651989350705,313.56580828221877,274.19628042264156,
              309.6541741877274,331.38193123731344,298.93723910734644,
              47.00498790191551,245.90966265346572),
    2451545-c.EPOCH_UT: (256.3851375548169,200.30279092851882,244.32989797815054,
                         222.09196015086098,302.47298089196806,7.784291014707508,
                         7.2644746255386226,110.16461813838396)
}


class Historical(unittest.TestCase):
    def test_numerals(self):
        self.assertEqual(c.REV,(4320000,57753336,17937020,7022388,2296824,
                                364224,146564,488219,-232226))
        self.assertEqual(c.DAYS,1577917500)
        self.assertEqual(c.MANDA[4],(63,81))
        self.assertEqual(c.SIGHRA[4],(238.5,229.5))
        for bad in ("", "a", "1", "kh", "kha!"):
            with self.assertRaises(ValueError):
                c.decode(bad)

    def test_jya_reading(self):
        self.assertEqual((c.decode("bhaki"),c.decode("bhakhi")),(124,224))
        self.assertEqual(c.DIFF,(225,224,222,219,215,210,205,199,191,183,174,164,
                                 154,143,131,119,106,93,79,65,51,37,22,7))
        self.assertEqual((a.jya(30),a.jya(90),a.jya(270)),(1719,3438,-3438))
        for i in range(-720,721):
            self.assertAlmostEqual(a.arc(a.jya(i/8)), i/8, places=10)
        with self.assertRaises(ValueError):
            a.arc(3439)

    def test_generated_constants(self):
        self.assertEqual(c.header(),(ROOT/"native/canon.h").read_text(encoding="utf8"))

    def test_epoch(self):
        self.assertEqual(a.calendar_jd("-3101-02-18T00:57:08Z","julian"),c.EPOCH_UT)
        self.assertEqual([a.track(name,0) for name in c.TRACKS],[0]*7+[90,180])
        for name in c.TRACKS:
            self.assertEqual(a.track(name,-3*(c.DAYS//4)),0)

    def test_dates(self):
        self.assertEqual(a.calendar_jd("2000-01-01T12:00Z"),2451545)
        self.assertEqual(a.calendar_jd("1582-10-15"),a.calendar_jd("1582-10-05","julian"))
        self.assertEqual(a.calendar_jd("0001-01-01")-a.calendar_jd("0000-01-01"),366)
        for d in ["1900-02-29","2024-13-01","2026-01-01T24:01","bad"]:
            with self.assertRaises(ValueError):
                a.calendar_jd(d)

    def test_modular_means(self):
        for name,n in zip(c.TRACKS,c.REV):
            for d in [-1e10,-1234567.125,-0.001,0,1.25,1234567.75,1e10]:
                ref = float(((Fraction(d)/c.DAYS+Fraction(3,4))*n%1)*360)
                self.assertLess(abs(a.delta(a.track(name,d)-ref)),2e-12)
                if d != -0.001:
                    self.assertEqual(a.track(name,d),a.track(name,d+c.DAYS))

    def test_reference(self):
        for d, expected in VECTORS.items():
            for b,x in zip(c.BODIES,expected):
                self.assertLess(abs(a.delta(a.longitude(b,d)-x)),1e-7)

    def test_all_padas(self):
        for q in range(108):
            row = a.divisions(q*10/3)
            self.assertEqual((row["q"],row["pada"],row["rashi"],row["nakshatra"]),
                             (q,1+q%4,a.SIGNS[q//9],a.STARS[q//4]))
        self.assertEqual(a.divisions(360),a.divisions(0))

    def test_node_and_phases(self):
        for d in (-365.5,0,4.75,1000000):
            s = a.Engine().snapshot(d,True)
            rows = s["bodies"]
            self.assertEqual((rows["Rahu"]["q"]+54)%108,rows["Ketu"]["q"])
            self.assertEqual(s["tithi"],1+int(s["elongation_deg"]/12))
            self.assertEqual(rows["Mercury"]["trace_deg"]["mean"],rows["Sun"]["trace_deg"]["mean"])
            self.assertIn("half_manda",rows["Mars"]["trace_deg"])
            self.assertIn("shifted_apsis",rows["Venus"]["trace_deg"])

    def test_phase_search(self):
        e = a.Engine()
        for target in (0,90,180,270):
            events = list(e.events(0,365,target=target))
            self.assertIn(len(events),(12,13))
            for ev in events:
                self.assertLess(abs(a.delta(e.phase(ev["ahargana"])-target)),1e-7)
        self.assertFalse(list(e.events(0,1,target=e.phase(1))))
        self.assertEqual(len(list(e.events(1,2,target=e.phase(1)))),1)

    def test_station_directions(self):
        e = a.Engine()
        for planet in c.PLANETS:
            events = list(e.events(0,810,planet=planet))
            self.assertGreaterEqual(len(events),2)
            for ev in events:
                t = ev["ahargana"]
                sign = 1 if ev["direction"] == "D2R" else -1
                self.assertGreater(sign*e.speed(planet,t-.001),0)
                self.assertLess(sign*e.speed(planet,t+.001),0)

    def test_station_grid_regression(self):
        e = a.Engine()
        for body,start in (("Venus",1178032), ("Mars",1302798)):
            def search(step):
                return list(e.events(start,start+10,planet=body,step=step))
            daily, fine = search(1),search(.125)
            self.assertEqual(len(daily),1)
            self.assertEqual(daily,fine)
            t = daily[0]["ahargana"]
            self.assertEqual(list(e.events(t-.1,t+.1,planet=body,step=1)),daily)

    def test_station_clusters(self):
        e = a.Engine()
        for planet, start in (("Venus",1151715),("Mars",1134445),("Saturn",1280312)):
            raw = list(e.events(start,start+6,planet=planet,raw=True))
            grouped = list(e.events(start,start+6,planet=planet))
            self.assertEqual(len(raw),3)
            self.assertEqual(len(grouped),1)
            self.assertEqual(grouped[0]["crossing_count"],3)
            t = grouped[0]["ahargana"]
            local = list(e.events(t-.25,t+.25,planet=planet))
            self.assertEqual(len(local),1)
            self.assertAlmostEqual(local[0]["ahargana"],t,places=6)

    def test_nonfinite(self):
        for x in [math.inf,-math.inf,math.nan]:
            with self.assertRaises(ValueError):
                a.Engine().snapshot(x)
        for kwargs in [dict(target=0,step=0),dict(planet="Moon"),dict(),dict(planet="Mars",target=0)]:
            with self.assertRaises(ValueError):
                list(a.Engine().events(0,1,**kwargs))

    def test_cli(self):
        cmd = [sys.executable,str(ROOT/"aryabhatiya.py")]
        r = subprocess.run(cmd+["--days","0","--trace"],capture_output=True,check=True)
        self.assertEqual(json.loads(r.stdout)["tithi"],1)
        self.assertNotEqual(subprocess.run(cmd+["--days","nan"],capture_output=True).returncode,0)


class Native(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not any((ROOT/name).exists() for name in ("libarya.so","libarya.dylib","arya.dll")):
            raise unittest.SkipTest("Build the optional native library first")
        cls.eng = a.Engine(True)

    def test_native_contract(self):
        lib = self.eng.lib
        self.assertEqual(lib.arya_snapshot(math.nan,None,None),-1)
        self.assertEqual(lib.arya_snapshot(0,None,None),1)
        for i in (-1,9):
            self.assertTrue(math.isnan(lib.arya_longitude(i,0)))
            self.assertTrue(math.isnan(lib.arya_track_angle(i,0)))
        self.assertTrue(math.isnan(lib.arya_longitude(0,math.inf)))

    def test_native_snapshot(self):
        rng = random.Random(499)
        out, q = (ct.c_double*9)(), (ct.c_uint8*9)()
        for d in [*VECTORS,-3*(c.DAYS//4),*[rng.uniform(-3e6,3e6) for _ in range(500)]]:
            t = self.eng.lib.arya_snapshot(d,out,q)
            self.assertEqual(t,1+int(a.Engine().phase(d)/12))
            for i,b in enumerate(a.BODIES):
                x = a.longitude(b,d)
                self.assertLess(abs(a.delta(out[i]-x)),1e-10)
                self.assertEqual(q[i],a.divisions(x)["q"])
                self.assertAlmostEqual(self.eng.lib.arya_track_angle(i,d),a.track(c.TRACKS[i],d),places=10)

    def test_native_events(self):
        for opts in (dict(planet="Mars"),dict(planet="Venus"),dict(target=0)):
            x = list(a.Engine().events(-450,450,**opts))
            y = list(self.eng.events(-450,450,**opts))
            self.assertEqual(len(x),len(y))
            for r,s in zip(x,y):
                self.assertLess(abs(r["ahargana"]-s["ahargana"]),1e-6)
