"""Gola computations. All times in fractional Kali days. Latitudes north positive."""
from __future__ import annotations

from math import hypot, sqrt, floor
import canon as c
from aryabhatiya import arc, circle, delta, finite, jya, longitude, track


def sine(x):
    return jya(x)/c.R


def cosine(x):
    return sine(90-x)


def karna(k, pair, fast=False):
    """Commentary on III.17–25. Iterate the offset only for manda."""
    b, a = jya(k), jya(90-k)
    scale = (pair[0]+(pair[1]-pair[0])*abs(b)/c.R)/360
    if fast:
        return hypot(b*scale,c.R+a*scale)
    distance = c.R
    for _ in range(48):
        new = hypot(b,a+scale*distance)
        if abs(new-distance) < 1e-9:
            return new
        distance = new
    raise ArithmeticError("Manda distance iteration failed")


def geometry(body, days, moving=False):
    """The distance divisor applies to tārāgrahas only. IV.3 handles the Moon."""
    i = c.BODIES.index(body)
    if i >= 7:
        raise ValueError("A lunar node has no disc")
    trace = {}
    x = longitude(body,days,trace)
    km = karna(trace["manda_input"]-trace["apsis_used"],c.MANDA[i])
    ks = c.R
    if i >= 2:
        ks = karna(trace["sighrocca"]-trace["after_manda"],c.SIGHRA[i],True)
    distance = km*ks/c.R
    result = dict(manda_karna=km,sighra_karna=ks,karna=distance)
    if i == 0:
        return dict(result, latitude_deg=0.)
    if i == 1:
        node = track("MoonNode",days)
        argument = x
        lat = arc(jya(c.INCL[i])*sine(argument-node))
    else:
        node = c.NODES[i-2]
        if moving:
            years = c.KALI_YEARS + days*c.SUN/c.DAYS
            node = circle(360*c.NODE_REVS[i-2]*years/c.NODE_PERIOD)
        argument = trace["sighrocca"] if i in (2,3) else x
        lat = c.INCL[i]*jya(argument-node)/distance
    return dict(result, latitude_deg=lat, ascending_node_deg=node,
                latitude_argument_deg=circle(argument-node))


def site(latitude, east):
    if latitude is None or east is None:
        raise ValueError("Latitude and east longitude are both required")
    lat, lon = finite(latitude), finite(east)
    if abs(lat)>90 or abs(lon)>180:
        raise ValueError("Latitude must be ±90 or less and east longitude ±180 or less")
    return lat, lon


def observer_vector(days, lat, east):
    """Resolve zenith into ecliptic coordinates. Mean solar clock at Laṅkā."""
    theta = track("Sun",days)+360*(days%1)-90+east-c.LANKA_EAST
    x, y, z = cosine(lat)*cosine(theta), cosine(lat)*sine(theta), sine(lat)
    co, si = cosine(c.OBLIQUITY), sine(c.OBLIQUITY)
    return x, y*co+z*si, z*co-y*si


def altitude_sine(days, place, lon, beta=0):
    x,y,z = observer_vector(days,*place)
    return (x*cosine(lon)+y*sine(lon))*cosine(beta)+z*sine(beta)


def daylight_arc(lat, sun):
    """IV.23–27. Half-day arc for a fixed declination, degrees."""
    lat,_ = site(lat,0)
    decl = jya(c.OBLIQUITY)*sine(sun)
    radius = sqrt(c.R*c.R-decl*decl)
    lhs, rhs = decl*sine(lat), radius*cosine(lat)
    if lhs == rhs == 0:
        return None
    if lhs >= rhs:
        return 180.
    if lhs <= -rhs:
        return 0.
    return 90+arc(c.R*lhs/rhs)


def root(f,a,b):
    fa,fb = f(a),f(b)
    if fa == 0:
        return a
    if fb == 0:
        return b
    if fa*fb>0:
        raise ValueError("Root not bracketed")
    for _ in range(60):
        m = (a+b)/2
        if b-a < 1e-9 or m == a or m == b:
            return m
        fm = f(m)
        if fa*fm <= 0:
            b = m
        else:
            a,fa = m,fm
    return (a+b)/2


def minimum(f,a,b):
    for _ in range(56):
        p,q = (2*a+b)/3,(a+2*b)/3
        if f(p) < f(q):
            b=q
        else:
            a=p
    return (a+b)/2


def solar_day(engine, days, latitude, east):
    """Local mean civil day containing the instant. No imposed 12-hour symmetry."""
    place = site(latitude,east)
    lat,lon = place
    offset = 0.25+(lon-c.LANKA_EAST)/360
    start = floor(finite(days)+offset+1e-10)-offset
    def altitude(t):
        return altitude_sine(t,place,engine.longitude("Sun",t))
    # Include both extrema so a brief interval near a polar circle is sampled.
    grid = [start+k/48 for k in range(49)]
    grid += [minimum(lambda t:-altitude(t),start+.4,start+.6),
             minimum(altitude,start,start+.1),minimum(altitude,start+.9,start+1)]
    grid = sorted(set(grid))
    events = []
    for a,b in zip(grid,grid[1:]):
        va,vb = altitude(a),altitude(b)
        if va*vb < 0 or va == 0:
            t = root(altitude,a,b)
            if t < start+1 and altitude(t-.00001)*altitude(t+.00001)<0:
                events.append(dict(event="sunrise" if vb>va else "sunset",
                                   jd_ut=t+c.EPOCH_UT,local_mean_hours=24*(t-start)))
    edges = [0.]+[r["local_mean_hours"] for r in events]+[24.]
    duration = sum(b-a for a,b in zip(edges,edges[1:]) if altitude(start+(a+b)/48)>0)
    arc0 = daylight_arc(lat,engine.longitude("Sun",start+.5))
    return dict(latitude=lat,east=lon,local_midnight_jd_ut=start+c.EPOCH_UT,
                state="crossing" if events else ("polar_day" if duration else "polar_night"),
                daylight_hours=duration, daylight_nadi=duration*2.5,
                noon_half_day_arc_deg=arc0,events=events)


def shadow_cone(sun, moon):
    """IV.39–40. All inputs and outputs in yojanas."""
    if not (finite(sun)>finite(moon)>0):
        raise ValueError("Require positive distances in ascending order from Moon to Sun")
    length = sun*c.EARTH_D/(c.SUN_D-c.EARTH_D)
    return length, c.EARTH_D*(length-moon)/length


def discs(days):
    """I.6–7, II.10, III.25. Radius of an orbit from its circumference."""
    orbital = 21600*10*10000/62832
    sun = orbital*c.MOON/c.SUN*geometry("Sun",days)["karna"]/c.R
    moon = orbital*geometry("Moon",days)["karna"]/c.R
    length,shadow = shadow_cone(sun,moon)
    return dict(sun_yojana=sun,moon_yojana=moon,shadow_length_yojana=length,
                umbra_diameter_yojana=shadow,sun_radius_min=c.R*c.SUN_D/(2*sun),
                moon_radius_min=c.R*c.MOON_D/(2*moon),umbra_radius_min=c.R*shadow/(2*moon))


def half_duration(radius_sum_min, offset_min, speed_min_day):
    """IV.41–42. Same chord for exterior sum or interior difference of radii."""
    if speed_min_day <= 0:
        raise ValueError("Relative speed must be positive")
    v = radius_sum_min**2-offset_min**2
    return sqrt(v)/speed_min_day if v >= 0 else None


def separation(engine,t,solar,place):
    sun = engine.longitude("Sun",t)
    moon = engine.longitude("Moon",t)
    x = 60*delta(moon-sun-(0 if solar else 180))
    y = 60*engine.latitude("Moon",t)
    radii = discs(t)
    if solar and place:
        # IV.33–34. Relative lambana and nati, in the common tangent plane.
        ox,oy,oz = observer_vector(t,*place)
        scale = c.R*c.EARTH_D/2*(1/radii["moon_yojana"]-1/radii["sun_yojana"])
        x -= scale*(oy*cosine(sun)-ox*sine(sun))
        y -= scale*oz
    target = radii["sun_radius_min" if solar else "moon_radius_min"]
    cover = radii["moon_radius_min" if solar else "umbra_radius_min"]
    return hypot(x,y), target, cover, x, y


def eclipse(engine,phase,solar,place):
    """Refine the contact chords at changing latitude, speed and radii."""
    def geom(t):
        return separation(engine,t,solar,place)
    def edge(t,inner=False):
        d,a,b,_,_ = geom(t)
        return d-(abs(a-b) if inner else a+b)
    # Window exceeds a horizontal parallax plus two radii in either direction.
    left,right = phase-.35, phase+.35
    peak = minimum(edge,left,right)
    d,a,b,x,y = geom(peak)
    if d > a+b:
        return None
    speed = abs(engine.speed("Moon",peak)-engine.speed("Sun",peak))*60
    outer = half_duration(a+b,y,speed)
    inner = half_duration(abs(a-b),y,speed)
    kind = "partial"
    times = {"first":root(edge,left,peak),"maximum":peak,"last":root(edge,peak,right)}
    def internal(t):
        return edge(t,True)
    inside = minimum(internal,times["first"],times["last"])
    if internal(inside) < 0:
        _,ra,rb,_,_ = geom(inside)
        kind = "total" if rb>=ra else "annular"
        times.update(second=root(internal,times["first"],inside),
                     third=root(internal,inside,times["last"]))
    contacts = []
    for key,t in sorted(times.items(),key=lambda pair:pair[1]):
        row = dict(contact=key,jd_ut=t+c.EPOCH_UT,ahargana=t)
        if place:
            body = "Sun" if solar else "Moon"
            row["center_above_horizon"] = altitude_sine(
                t,place,engine.longitude(body,t),engine.latitude(body,t)) > 0
        contacts.append(row)
    mag = (a+b-d)/(2*a)
    return dict(body="Sun" if solar else "Moon",kind=kind,
                any_contact_or_maximum_above_horizon=(
                    any(r["center_above_horizon"] for r in contacts) if place else None),
                frame="local" if solar and place else "geocentric",
                phase_jd_ut=phase+c.EPOCH_UT, maximum_jd_ut=peak+c.EPOCH_UT,
                magnitude=mag,diameter_fraction_covered=min(1,b/a,mag),
                below_eighth_rule=bool(min(mag,b/a)<.125) if solar else None,
                separation_arcmin=d,relative_longitude_arcmin=x,relative_latitude_arcmin=y,
                target_radius_arcmin=a,cover_radius_arcmin=b,
                chord_half_days=outer,inner_chord_half_days=inner,
                duration_nadi=(times["last"]-times["first"])*60,contacts=contacts)


def eclipses(engine, start, end, latitude=None, east=None):
    start,end = finite(start),finite(end)
    if start>=end:
        raise ValueError("Require a positive eclipse search interval")
    place = None if latitude is None and east is None else site(latitude,east)
    out = []
    for target in (0,180):
        for event in engine.events(start-.35,end+.35,target=target,step=1):
            t = event["ahargana"]
            if abs(engine.latitude("Moon",t)) > 2:
                continue
            result = eclipse(engine,t,target==0,place)
            if result and start <= result["maximum_jd_ut"]-c.EPOCH_UT < end:
                out.append(result)
    return sorted(out,key=lambda item:item["maximum_jd_ut"])
