"""Standalone historical Āryabhaṭīya. Public times are Kali ahargaṇa unless marked JD."""
from __future__ import annotations

import argparse
from bisect import bisect_left
import ctypes as ct
import json
import math
from pathlib import Path
import re
import sys

from canon import (APOGEE, BODIES, DAYS, EPOCH_UT, JYA, MANDA, PLANETS,
                   QUARTERS, R, REV, SIGHRA, STEP, TRACKS)

STARS = ("Aśvinī Bharaṇī Kṛttikā Rohiṇī Mṛgaśīrṣa Ārdrā Punarvasu Puṣya Āśleṣā "
         "Maghā Pūrvaphalgunī Uttaraphalgunī Hasta Citrā Svātī Viśākhā Anurādhā "
         "Jyeṣṭhā Mūla Pūrvāṣāḍhā Uttarāṣāḍhā Śravaṇa Dhaniṣṭhā Śatabhiṣaj "
         "Pūrvabhādrapadā Uttarabhādrapadā Revatī").split()
SIGNS = "Meṣa Vṛṣabha Mithuna Karka Siṃha Kanyā Tulā Vṛścika Dhanus Makara Kumbha Mīna".split()


def finite(x):
    x = float(x)
    if not math.isfinite(x):
        raise ValueError("Expected a finite number")
    return x


def circle(x):
    x = x % 360.0
    return 0.0 if x == 360 else x


def delta(x):
    return (x + 180) % 360 - 180


def calendar_jd(date, calendar="gregorian"):
    """Proleptic Gregorian or Julian, astronomical years, UT. No implicit switch."""
    if calendar not in ("gregorian", "julian"):
        raise ValueError("Unknown calendar")
    match = re.fullmatch(r"([+-]?\d{1,6})-(\d\d)-(\d\d)(?:T(\d\d):(\d\d)(?::(\d\d(?:\.\d+)?))?Z?)?", date)
    if not match:
        raise ValueError("Use signed YYYY-MM-DD or YYYY-MM-DDThh:mm[:ss]Z")
    y, m, d, hour, minute = (int(v or 0) for v in match.groups()[:5])
    sec = float(match[6] or 0)
    greg = calendar == "gregorian"
    leap = y % 4 == 0 and (not greg or y % 100 != 0 or y % 400 == 0)
    lengths = (31, 28+leap, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    if not (1 <= m <= 12 and 1 <= d <= lengths[m-1] and hour < 24 and minute < 60 and sec < 60):
        raise ValueError("Invalid date or UT clock")
    shift = (14-m)//12
    y, m = y+4800-shift, m+12*shift-3
    correction = y//400-y//100-32045 if greg else -32083
    jdn = d + (153*m+2)//5 + 365*y + y//4 + correction
    return jdn-0.5 + (hour*3600+minute*60+sec)/86400


def jya(deg):
    a = circle(finite(deg))
    q = min(a % 180, 180-a % 180)/STEP
    i = min(int(q), 23)
    v = JYA[i] + (q-i)*(JYA[i+1]-JYA[i])
    return -v if a > 180 else v


def arc(value):
    x = abs(finite(value))
    if x > R:
        raise ValueError("Outside the jyā radius")
    i = max(0, bisect_left(JYA, x)-1)
    return math.copysign(STEP*(i+(x-JYA[i])/(JYA[i+1]-JYA[i])), value)


def track(name, days):
    n = REV[TRACKS.index(name)]
    fraction, whole = math.modf(finite(days))
    residue = ((int(whole) + QUARTERS*(DAYS//4))*n) % DAYS
    return circle((residue + fraction*n)*(360.0/DAYS))


def _equation(k, pair, fast):
    s = jya(k)
    scale = (pair[0] + (pair[1]-pair[0])*abs(s)/R)/360
    b = scale*s
    return arc(b*R/math.hypot(b, R+scale*jya(90-k))) if fast else -arc(b)


def longitude(body, days, trace=None):
    """Pass an empty dict to record all stages of the adopted procedure."""
    i = BODIES.index(body)
    if i >= 7:
        node = track("MoonNode", days)
        return circle(node + (180 if i == 8 else 0))
    m = track(body, days)
    u = track("MoonApsis", days) if i == 1 else APOGEE[i]
    if i in (2, 3):
        s, m = m, track("Sun", days)
        half_fast = _equation(s-m, SIGHRA[i], True)/2
        u = circle(u-half_fast)
        p = m
        if trace is not None:
            trace.update(half_sighra=half_fast, shifted_apsis=u)
    elif i >= 4:
        s = track("Sun", days)
        half_slow = _equation(m-u, MANDA[i], False)/2
        p1 = circle(m+half_slow)
        half_fast = _equation(s-p1, SIGHRA[i], True)/2
        p = circle(p1+half_fast)
        if trace is not None:
            trace.update(half_manda=half_slow, after_half_manda=p1, half_sighra=half_fast)
    else:
        p = m
    slow = _equation(p-u, MANDA[i], False)
    t = circle(m+slow)
    fast = _equation(s-t, SIGHRA[i], True) if i >= 2 else 0.0
    if trace is not None:
        trace.update(mean=m, apsis_used=u, manda_input=p, manda=slow, after_manda=t)
        if i >= 2:
            trace.update(sighrocca=s, sighra=fast)
    return circle(t+fast)


def divisions(x):
    q = int(circle(finite(x))*3/10)
    return dict(q=q, rashi=SIGNS[q//9], nakshatra=STARS[q//4], pada=q%4+1,
                navamsha_in_rashi=q%9+1, navamsha_sign=SIGNS[q%12])


class Engine:
    def __init__(self, native=False, moving_nodes=False):
        self.moving_nodes = bool(moving_nodes)
        self.lib = None
        if native:
            name = {"win32":"arya.dll", "darwin":"libarya.dylib"}.get(sys.platform, "libarya.so")
            self.lib = ct.CDLL(str(Path(__file__).resolve().with_name(name)))
            for f in (self.lib.arya_longitude, self.lib.arya_speed, self.lib.arya_track_angle):
                f.argtypes, f.restype = (ct.c_int, ct.c_double), ct.c_double
            self.lib.arya_latitude.argtypes = (ct.c_int,ct.c_double,ct.c_int)
            self.lib.arya_latitude.restype = ct.c_double
            self.lib.arya_phase.argtypes = (ct.c_double,)
            self.lib.arya_phase.restype = ct.c_double
            self.lib.arya_snapshot.argtypes = (ct.c_double, ct.POINTER(ct.c_double), ct.POINTER(ct.c_uint8))
            self.lib.arya_snapshot.restype = ct.c_int

    def longitude(self, body, days):
        if self.lib:
            return self.lib.arya_longitude(BODIES.index(body), finite(days))
        return longitude(body, days)

    def latitude(self, body, days):
        from gola import geometry
        days = finite(days)
        if self.lib:
            return self.lib.arya_latitude(BODIES.index(body),days,self.moving_nodes)
        if body in ("Rahu","Ketu","Sun"):
            return 0.
        return geometry(body,days,self.moving_nodes)["latitude_deg"]

    def solar_day(self, days, latitude, east):
        from gola import solar_day
        return solar_day(self,days,latitude,east)

    def eclipses(self, start, end, latitude=None, east=None):
        from gola import eclipses
        return eclipses(self,start,end,latitude,east)

    def speed(self, body, days):
        days = finite(days)
        lo, hi = days-0.05, days+0.05
        if lo == hi:
            raise ValueError("Time too large for numerical speed")
        if self.lib:
            return self.lib.arya_speed(BODIES.index(body), days)
        return delta(longitude(body, hi)-longitude(body, lo))/(hi-lo)

    def phase(self, days):
        if self.lib:
            return self.lib.arya_phase(finite(days))
        return circle(longitude("Moon", days)-longitude("Sun", days))

    def snapshot(self, days, trace=False):
        days = finite(days)
        phase = self.phase(days)
        tithi = 1+int(phase/12)
        rows = {}
        for body in BODIES:
            x = self.longitude(body, days)
            speed = self.speed(body, days)
            row = dict(longitude_deg=x, latitude_deg=self.latitude(body,days), speed_deg_day=speed, **divisions(x))
            if body in PLANETS:
                row["retrograde"] = speed < 0
            if trace and body not in ("Rahu", "Ketu"):
                audit = {}
                check = longitude(body, days, audit)
                if abs(delta(check-x)) > 1e-8:
                    raise ArithmeticError("Native and audit paths disagree")
                row["trace_deg"] = audit
                from gola import geometry
                row["geometry"] = geometry(body,days,self.moving_nodes)
            rows[body] = row
        return dict(profile="ABH_ROOT", planetary_nodes="moving" if self.moving_nodes else "fixed", backend="c11" if self.lib else "python",
                    jd_ut=days+EPOCH_UT, ahargana=days, elongation_deg=phase, tithi=tithi,
                    paksha="Śukla" if tithi<=15 else "Kṛṣṇa", paksha_tithi=(tithi-1)%15+1,
                    lunar_apsis_deg=track("MoonApsis", days), bodies=rows)

    def events(self, start, end, *, planet=None, target=None, step=0.125, raw=False):
        """Half-open [start, end). Numerical speed crossings or one phase angle."""
        start, end, step = map(finite, (start, end, step))
        if not (start < end and 0 < step <= 1 and start+step > start and end-step < end):
            raise ValueError("Require start < end and a resolvable step in (0, 1] days")
        if (planet is None) == (target is None):
            raise ValueError("Choose one phase target or planet")
        if planet is None and raw:
            raise ValueError("Raw crossings apply only to stations")
        if planet is not None:
            if planet not in PLANETS:
                raise ValueError("Stations require a visible planet")
            def error(x):
                return self.speed(planet, x)
        else:
            target = circle(finite(target))
            def error(x):
                return delta(self.phase(x)-target)
        if planet is None or raw:
            yield from self._crossings(start, end, step, planet, target, error)
            return
        # Interpolated jyā can produce a cluster of sign flips near a turn.
        # Scan beyond both edges so a short request sees the same cluster.
        crossings = self._crossings(start-6, end+6, step, planet, target, error)
        for ev in self.refine_stations(planet, group_stations(crossings), step):
            if start <= ev["ahargana"] < end:
                yield ev

    def refine_stations(self, planet, candidates, step):
        """Recheck a bracket on a day-aligned grid before choosing its extremum.

        Interpolated jyā can hide a pair of speed reversals inside one coarse step.
        Keep the existing grouping rule, allow a finer requested resolution, and
        select the nearest group of the same net direction. Leave raw mode alone.
        """
        resolution = min(step, 1/64)
        for seed in candidates:
            center = seed["ahargana"]
            lo = math.floor(center)-3
            hi = math.ceil(center)+3
            local = self._crossings(lo, hi, resolution, planet, None,
                                    lambda t: self.speed(planet,t))
            choices = [r for r in group_stations(local)
                       if r["direction"] == seed["direction"]]
            if not choices:
                raise ArithmeticError(f"No matching refined station for {planet} near {center}")
            yield min(choices,key=lambda r:abs(r["ahargana"]-center))

    def _crossings(self, start, end, step, planet, target, error):
        a, fa = start, error(start)
        while a < end:
            b = min(a+step, end)
            fb = error(b)
            # Discard the discontinuity opposite a phase target.
            if fa == 0 or (fa*fb < 0 and (planet is not None or abs(fb-fa) < 180)):
                lo, hi = a, b
                if fa == 0:
                    hi = lo
                while hi-lo > 1e-9:
                    mid = (lo+hi)/2
                    if mid in (lo, hi):
                        break
                    if error(mid)*fa > 0:
                        lo = mid
                    else:
                        hi = mid
                t = (lo+hi)/2
                event = dict(ahargana=t, jd_ut=t+EPOCH_UT)
                if planet:
                    event.update(body=planet, direction="R2D" if fb>0 else "D2R",
                                 longitude_deg=self.longitude(planet,t))
                else:
                    event.update(phase_deg=target)
                if t < end:
                    yield event
            a, fa = b, fb


def group_stations(events):
    """Group adjacent crossings within three days. Select the net extremum."""
    def resolve(group):
        direction = group[0]["direction"]
        if group[-1]["direction"] != direction:
            return None  # The motion returned to its original direction.
        origin = group[0]["longitude_deg"]
        choose = max if direction == "D2R" else min
        chosen = choose((ev for ev in group if ev["direction"] == direction),
                        key=lambda ev: delta(ev["longitude_deg"] - origin))
        return dict(chosen, crossing_count=len(group))

    group = []
    for ev in events:
        if group and ev["ahargana"]-group[-1]["ahargana"] > 3:
            result = resolve(group)
            if result:
                yield result
            group = []
        group.append(ev)
    if group:
        result = resolve(group)
        if result:
            yield result


def main():
    from diagnostics import investigation
    with investigation("engine", argv=sys.argv[1:]) as event:
        _run_cli(event)


def _run_cli(event):
    class Parser(argparse.ArgumentParser):
        def error(self, message):
            event("invalid_input", reason=message)
            super().error(message)

    parser = Parser(description=__doc__)
    when = parser.add_mutually_exclusive_group(required=True)
    when.add_argument("--days", type=float, help="Kali ahargaṇa")
    when.add_argument("--jd", type=float, help="Julian Day UT")
    when.add_argument("--date", help="UT, e.g. 0499-03-21 or --date=-3101-02-18")
    parser.add_argument("--calendar", choices=("julian","gregorian"))
    parser.add_argument("--native", action="store_true", help="Use the compiled C11 core")
    parser.add_argument("--trace", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--eclipses", action="store_true", help="Find solar and lunar events by maximum")
    mode.add_argument("--solar-day", action="store_true", help="Sunrise and sunset on the local mean date")
    parser.add_argument("--lat", type=float, help="Latitude north in degrees")
    parser.add_argument("--east", type=float, help="Longitude east in degrees")
    parser.add_argument("--moving-nodes", action="store_true", help="Use the muktaka planetary nodes")
    mode.add_argument("--stations", choices=PLANETS)
    mode.add_argument("--phase", type=float, help="Elongation crossing in degrees")
    parser.add_argument("--span", type=float, help="Search duration in days")
    parser.add_argument("--step", type=float, help="Event sampling interval in days")
    parser.add_argument("--raw", action="store_true", help="Keep all sampled speed sign changes")
    args = parser.parse_args()
    if args.raw and not args.stations:
        parser.error("--raw requires --stations")
    try:
        if args.calendar and not args.date:
            parser.error("--calendar requires --date")
        days = args.days
        if args.date:
            days = calendar_jd(args.date,args.calendar or "gregorian") - EPOCH_UT
        elif args.jd is not None:
            days = args.jd - EPOCH_UT
        engine = Engine(args.native,args.moving_nodes)
        if (args.lat is None) != (args.east is None):
            parser.error("Supply --lat and --east together")
        if args.lat is not None and not (args.solar_day or args.eclipses):
            parser.error("Observer applies to --solar-day or --eclipses")
        event("profile", backend="native" if args.native else "python",
              planetary_nodes="moving" if args.moving_nodes else "fixed",
              calendar=args.calendar or ("gregorian" if args.date else None),
              time_scale="UT", epoch_jd=EPOCH_UT, requested_day=days if math.isfinite(days) else str(days),
              period_days=DAYS, jya_radius=R, revolutions=REV)
        if args.solar_day:
            if args.lat is None or args.span is not None or args.step is not None or args.trace:
                parser.error("--solar-day needs coordinates and takes no span, step or trace")
            if args.date and "T" not in args.date:
                days += .5 - args.east/360
            result = engine.solar_day(days,args.lat,args.east)
        elif args.eclipses:
            if args.span is None or args.step is not None or args.trace:
                parser.error("--eclipses needs --span and takes no step or trace")
            result = dict(latitude=args.lat,east=args.east,
                          events=engine.eclipses(days,days+args.span,args.lat,args.east))
        elif args.stations or args.phase is not None:
            if args.span is None or args.trace:
                parser.error("Event searches require --span and exclude --trace")
            result = list(engine.events(days,days+args.span,planet=args.stations,
                                        target=args.phase,raw=args.raw,step=0.125 if args.step is None else args.step))
        else:
            if args.span is not None or args.step is not None:
                parser.error("Choose --phase or --stations for event searches")
            detailed = engine.snapshot(days, True)
            event("corrections", day=days, snapshot=detailed)
            result = detailed
            if not args.trace:
                for row in result["bodies"].values():
                    row.pop("trace_deg", None)
                    row.pop("geometry", None)
        output = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
        if args.stations or args.phase is not None:
            event("crossings", start_day=days, end_day=days+args.span, count=len(result),
                  first=result[:1], last=result[-1:])
        elif args.solar_day or args.eclipses:
            event("horizon" if args.solar_day else "eclipses", start_day=days, result=result)
        print(output)
    except (ValueError, OSError, ArithmeticError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
