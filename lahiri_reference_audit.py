"""Reference-frame diagnostic; no modification or recalibration of Arya."""
import json, math
import swisseph as swe
import canon as c
from aryabhatiya import calendar_jd, circle, delta, longitude, track
from diagnostics import investigation
from gola import geometry, discs

EVENTS = (("Chandrayaan-1 (reported observation)", "2009-07-22T00:00:00Z"),
          ("INSAT-3D (reported observation)", "2020-06-21T00:00:00Z"))
FLAGS = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT
SEASONS = ("Śiśira", "Vasanta", "Grīṣma", "Varṣā", "Śarad", "Hemanta")

def swiss(jd, obj, sidereal=False):
    pos, flags = swe.calc_ut(jd, obj, FLAGS | (swe.FLG_SIDEREAL if sidereal else 0))
    if not flags & swe.FLG_MOSEPH:
        raise RuntimeError(f"Unexpected Swiss backend flags {flags}")
    return pos

def syzygy(start):
    def phase(jd):
        return delta(swiss(jd, swe.MOON)[0] - swiss(jd, swe.SUN)[0])
    a = start
    fa = phase(a)
    for i in range(1, 97):
        b = start + i/24
        fb = phase(b)
        if fa <= 0 <= fb and fb-fa < 20:
            for _ in range(48):
                mid = (a+b)/2
                if phase(mid) < 0: a = mid
                else: b = mid
            return (a+b)/2
        a, fa = b, fb
    raise ValueError("No conjunction bracket in four days")

def native_syzygy(start):
    def phase(jd):
        d=jd-c.EPOCH_UT
        return delta(longitude('Moon',d)-longitude('Sun',d))
    a=start; fa=phase(a)
    for i in range(1,97):
        b=start+i/24; fb=phase(b)
        if fa<=0<=fb and fb-fa<20:
            for _ in range(48):
                mid=(a+b)/2
                if phase(mid)<0: a=mid
                else: b=mid
            return (a+b)/2
        a,fa=b,fb
    raise ValueError('No native conjunction bracket in four days')

def utc(jd):
    y,m,d,h = swe.revjul(jd, swe.GREG_CAL)
    return f"{y:04d}-{m:02d}-{d:02d}T{int(h):02d}:{int(h*60)%60:02d}:{int(h*3600)%60:02d}Z"

def record(jd, event, log):
    days = jd-c.EPOCH_UT
    sun = longitude('Sun', days); moon = longitude('Moon', days)
    node = track('MoonNode', days); apsis = track('MoonApsis', days)
    solar_mean = track('Sun', days); lat = geometry('Moon',days)
    st, mt = swiss(jd,swe.SUN), swiss(jd,swe.MOON)
    ss, ms = swiss(jd,swe.SUN,True), swiss(jd,swe.MOON,True)
    sn, sa = swiss(jd,swe.MEAN_NODE,True), swiss(jd,swe.MEAN_APOG,True)
    # The common true-to-sidereal offset uses the actual returned longitudes;
    # it includes the selected nutation convention, not a guessed ayanamsa.
    offset = circle(st[0]-ss[0]); moon_offset = circle(mt[0]-ms[0])
    a=(sun-270)%360; rtu=SEASONS[int(a//60)]; nodearg=delta(moon-node)
    sin_decl=math.sin(math.radians(c.OBLIQUITY))*math.sin(math.radians(sun))
    disk=discs(days)
    x=60*delta(moon-sun); y=60*lat['latitude_deg']
    data=dict(event=event,jd_ut=jd,ut=utc(jd),ahargana_days=days,
      swiss_version=swe.version,backend='Moshier (SWIEPH files unavailable)',
      flags='MOSEPH|TRUEPOS|NONUT; geocentric ecliptic of date; sidereal LAHIRI=1',
      lahiri_mean_ayanamsa_deg=swe.get_ayanamsa_ut(jd),effective_rotation_deg=offset,
      rotation_agreement_deg=delta(moon_offset-offset),
      arya_native_zodiac=dict(sun=sun,moon=moon,node=node,mandocca=apsis,moon_latitude=lat['latitude_deg'],moon_manda_karna=lat['manda_karna']),
      swiss_tropical=dict(sun=st[0],moon=mt[0],moon_latitude=mt[1]),
      swiss_lahiri=dict(sun=ss[0],moon=ms[0],mean_node=sn[0],mean_apogee=sa[0],moon_latitude=ms[1]),
      arya_minus_swiss_lahiri_hypothesis=dict(sun=delta(sun-ss[0]),moon=delta(moon-ms[0]),mean_node=delta(node-sn[0]),mean_apogee=delta(apsis-sa[0]),moon_latitude=lat['latitude_deg']-ms[1]),
      swiss_relative_angles=dict(moon_sun=delta(ms[0]-ss[0]),moon_mean_node=delta(ms[0]-sn[0]),moon_mean_apogee=delta(ms[0]-sa[0])),
      arya_relative_angles=dict(moon_sun=delta(moon-sun),moon_mean_node=delta(moon-node),moon_mean_apogee=delta(moon-apsis)),
      arya_elongation=delta(moon-sun),swiss_tropical_elongation=delta(mt[0]-st[0]),
      swiss_lahiri_elongation=delta(ms[0]-ss[0]),
      common_rotation_invariance_deg=delta(delta(moon-sun)-delta((moon-offset)-(sun-offset))),
      node_argument_rotation_invariance_deg=delta(delta(moon-node)-delta((moon-offset)-(node-offset))),
      manda_argument_rotation_invariance_deg=delta(delta(moon-apsis)-delta((moon-offset)-(apsis-offset))),
      common_rotation_residual_invariance_deg=delta(delta((moon-sun)-(mt[0]-st[0]))-delta(((moon-offset)-(sun-offset))-((mt[0]-offset)-(st[0]-offset)))),
      geometric_chord_screen=dict(**disk,solar_center_separation_arcmin=math.hypot(x,y),solar_outer_clearance_arcmin=math.hypot(x,y)-disk['sun_radius_min']-disk['moon_radius_min'],qualification='geocentric chord screen at the logged instant; not global eclipse contact or a satellite measurement'),
      season=dict(rtu=rtu,ayana='Uttarāyaṇa' if a<180 else 'Dakṣiṇāyana',mean_sun=solar_mean,mean_rtu=SEASONS[int(((solar_mean-270)%360)//60)],mean_ayana='Uttarāyaṇa' if (solar_mean-270)%360<180 else 'Dakṣiṇāyana',true_sun=sun,season_boundary_distance_deg=min(a%60,60-a%60),ayana_boundary_distance_deg=min(a%180,180-a%180),declination_deg=math.degrees(math.asin(sin_decl)),declination_direction='increasing' if a<180 else 'decreasing',moon_node_argument_deg=nodearg,moon_node_axis_deg=(nodearg+90)%180-90))
    log('frame_comparison',**data)
    return data

def main():
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    with investigation('lahiri_isro_frame',question='Compare native Arya and Swiss under an explicitly stated Lahiri convention',sources=['Aryabhatiya I.4–8, III.2–5, IV.3, IV.33–34, IV.39–42','Bhaskara and Somesvara commentaries','Swiss Ephemeris programming interface'],units='UT JD, degrees, yojanas',backend='Arya ABH_ROOT Python; Swiss 2.10.03 Moshier geometric') as log:
        rows=[]
        phases=[]
        for name, date in EVENTS:
            root=syzygy(calendar_jd(date))
            native_root=native_syzygy(calendar_jd(date))
            item=dict(event=name,swiss_geometric_conjunction_ut=utc(root),arya_native_conjunction_ut=utc(native_root),arya_minus_swiss_minutes=(native_root-root)*1440)
            log('independent_conjunctions',**item); phases.append(item)
            for jd in (root, calendar_jd(date)+0.5): rows.append(record(jd,name,log))
        out=dict(method='ABH_ROOT native zodiac compared directly to Swiss Lahiri as an explicit hypothesis; not an assertion that Arya specifies Lahiri.',observational_limit='No timestamped navigated TMC or INSAT frame obtained. Satellite-derived residuals are unavailable.',constants_changed=False,baseline_changed=False,phases=phases,rows=rows)
        print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
