"""Three eclipse records. Compare like phases before testing local contact geometry."""
from fractions import Fraction
import json
from math import sqrt
from pathlib import Path
import re
from statistics import fmean
import sys

from aryabhatiya import Engine, calendar_jd, delta, longitude, track
import canon as c
from diagnostics import investigation
from eclipse_review import asvattha, windows
from epoch_audit import audit
import gola as g

MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
GOKARNA = (14.55,74.31667)  # GeoNames 1271064, present locality as proxy
RECORDS = {'SE08157': '1430-08-19', 'SE08159': '1431-08-08', 'LE08277': '1431-01-28'}
PERIOD = Fraction(c.DAYS,c.MOON-c.SUN)


def catalogue(path, first):
    """NASA phasesYYYY.html, fixed columns. Already UT, no second subtraction of ΔT."""
    year = None
    prev = None
    for line in path.read_text().splitlines():
        if re.match(r'^ *\d{3,4} +.*\d\dh\d\dm',line):
            year = int(line[:5])
        if not year or not line.startswith(' ') or ':' not in line:
            continue
        for i,target in [(8,0),(44,180)]:
            part = line[i:i+13]
            if part[:3] not in MONTHS:
                continue
            month,day,time = part.split()
            date = f'{year:04d}-{MONTHS.index(month)+1:02d}-{int(day):02d}'
            jd = calendar_jd(date+'T'+time,'julian')
            if not first <= year < first+100 or (prev and not 12 < jd-prev < 17):
                raise ValueError('Bad phase sequence at '+date)
            prev = jd
            yield date,time,target,jd


def mean_and_true(engine,t,target):
    # Both mean tracks have zero phase at Kali zero (I.3–5).
    n = round(t/float(PERIOD)-target/360)
    mean = float((n+Fraction(target,360))*PERIOD)
    phase = g.root(lambda u: delta(engine.phase(u)-target),mean-1,mean+1)
    return mean,phase


def century(path,first,engine,event):
    errors = {0:[],180:[]}
    selected = {}
    wanted = {r['date_td'] for r in audit()['comparisons']}
    for date,time,target,jd in catalogue(path,first):
        t = jd-c.EPOCH_UT
        mean,phase = mean_and_true(engine,t,target)
        errors[target].append(((mean-t)*1440,(phase-t)*1440))
        if date in wanted:
            selected[date] = (time,target)
        if date[5:7]=='01':
            event('control',date=date,ut=time,target_deg=target,mean_and_true_min=errors[target][-1])
    result = []
    for target,values in errors.items():
        if len(values) not in (1236,1237,1238):
            raise ValueError((first,target,len(values)))
        means,corrected = zip(*values)
        entry = dict(first=first,target=target,count=len(values),mean_min=fmean(means),
                     corrected_min=fmean(corrected),early=sum(v<0 for v in corrected))
        event('century',expected_min=0,**entry)
        result.append(entry)
    return result,selected


def elapsed(engine,boundary,target,event):
    """Bhāskara III.25, II.31. Repeat the past/future proportion to check the root."""
    t = boundary
    for i in range(12):
        gap = delta(engine.phase(t)-target)
        # Use the preceding day for elapsed, the following day for coming.
        direction = -1 if gap>0 else 1
        motion = direction*delta(engine.phase(t+direction)-engine.phase(t))
        dt = -gap/motion
        event('proportion',step=i,ahargana=t,gap_arcmin=60*gap,rate_arcmin_day=60*motion,
              step_nadi=60*dt)
        if i==0:
            result = dict(gap_arcmin=gap*60,rate_arcmin_day=motion*60,first_nadi=dt*60)
        if abs(dt)<1e-9:
            return t,result
        t += dt
    raise ArithmeticError('Relative-motion iteration did not converge')


def circumstances(engine,phase,k,solar,site,name,event):
    def geom(t):
        return g.separation(engine,t,solar,site)
    def edge(t):
        d,a,b,_,_ = geom(t)
        return d-a-b
    axis = g.root(lambda t: geom(t)[3],phase-.35,phase+.35)
    peak = g.minimum(edge,phase-.35,phase+.35)
    d,a,b,x,y = geom(peak)
    _,ra,rb,_,lat = geom(axis)
    boundary, = [s['jd_ut']-c.EPOCH_UT for s in g.solar_day(engine,k if solar else k-1,*site)['events']
                 if s['event']==('sunrise' if solar else 'sunset')]
    result = g.eclipse(engine,phase,solar,site)
    # IV.35–36 concern rising and setting. For a lunar event check the Moon itself.
    rise = boundary if solar else g.root(lambda t:g.altitude_sine(
        t,site,engine.longitude('Moon',t),engine.latitude('Moon',t)),boundary-.18,boundary+.18)
    contacts = [] if not result else [dict(kind=s['contact'],from_rise_min=(s['ahargana']-rise)*1440,
                                            above=s['center_above_horizon']) for s in result['contacts']]
    row = dict(site=name,latitude=site[0],east=site[1],phase_boundary_min=(phase-boundary)*1440,
               phase_rise_min=(phase-rise)*1440,axis_shift_min=(axis-phase)*1440,
               chord_arcmin2=(ra+rb)**2-lat**2,offset_arcmin=lat,axis_sum_arcmin=ra+rb,
               min_clearance_arcmin=d-a-b,closest_from_rise_min=(peak-rise)*1440,
               clearance_at_rise_arcmin=edge(rise),contacts=contacts)
    event('disc_test',expected='clearance <= 0 during visible interval for overlap',
          at_phase=geom(phase),at_axis=geom(axis),at_minimum=[d,a,b,x,y],**row)
    return row


def reference_day(event):
    """Siddhāntadīpikā 87–95. Compare the printed positions without installing them."""
    k = 1651700
    names = ['Sun','Moon','MoonApsis','MoonNode']
    readings = [15/60,300+4+6/60,90+9+57/60,120+23+55/60]
    lat,east = asvattha()
    sunrise, = [s['jd_ut']-c.EPOCH_UT for s in g.solar_day(Engine(),k,lat,east)['events']
                if s['event']=='sunrise']
    tracks = [dict(name=b,printed_deg=d,mean_deg=track(b,k),
                   gap_min=delta(track(b,k)-d)*60,rise_gap_min=delta(track(b,sunrise)-d)*60)
              for b,d in zip(names,readings)]
    event('reference_day',k=k,sunrise=sunrise,tracks=tracks,unit='deg and arcmin')
    return tracks


def sensitivity(engine,tables,event):
    """First-order comparison in angular space only. No new longitudes or adjusted times."""
    tracks = reference_day(event)
    rows = []
    for r in audit()['comparisons']:
        date = r['date_td']
        ut,target = tables[date]
        if target != (0 if r['id'].startswith('SE') else 180):
            raise ValueError('Wrong reference phase for '+date)
        t = calendar_jd(date+'T'+ut,'julian')-c.EPOCH_UT
        gap = delta(engine.phase(t)-target)*60
        angle = delta(track('Moon',t)-track('MoonApsis',t))
        q = c.MANDA[1][0]/360
        # Smooth derivative of asin(q sin A), evaluated with the original jyā table.
        slope = q*g.cosine(angle)/sqrt(1-(q*g.sine(angle))**2)
        def compare(field):
            sun,moon,apse,_ = [v[field] for v in tracks]
            mean = moon-sun
            effect = slope*(apse-moon)
            return dict(mean=mean,apsis=effect,remainder=gap-mean-effect)
        base = compare('gap_min')
        alternate = compare('rise_gap_min')
        row = dict(id=r['id'],date=date,ut=ut,target=target,angle_deg=angle,gap=gap,
                   **base,rise_remainder=alternate['remainder'])
        event('sensitivity_arcmin',slope=slope,alternate=alternate,**row)
        rows.append(row)
    return dict(tracks=tracks,rows=rows)


def cases(engine,selected,event):
    epoch = audit()
    x = windows(epoch,event)
    site = x['latitude'],x['east']
    entries = []
    for r in x['windows']:
        code = r['id']
        if code not in RECORDS:
            continue
        date = RECORDS[code]
        time,target = selected[date]
        solar = code.startswith('SE')
        if target != (0 if solar else 180):
            raise ValueError('Wrong phase')
        k = r['k']
        event('case',code=code,k=k,date=date,reference_ut=time,target_deg=target)
        reference = calendar_jd(date+'T'+time,'julian')-c.EPOCH_UT
        mean,phase = mean_and_true(engine,reference,target)
        approx,check = elapsed(engine,k+r['start_h']/24,target,event)
        previous = k+r['native_h']/24
        native, = Engine(native=True).events(k-3,k+3,target=target)
        diffs = [(other-phase)*86400 for other in (approx,previous,native['ahargana'])]
        if max(map(abs,diffs))>.01:
            raise ArithmeticError((code,diffs))
        trace = {}
        for body in ('Moon','Sun'):
            trace[body] = {}
            longitude(body,reference,trace[body])
        gap = delta(engine.phase(reference)-target)*60
        event('phase_residual',expected_arcmin=0,actual_arcmin=gap,reference_trace=trace,
              independent_minus_root_s=diffs)
        locations = [circumstances(engine,phase,k,solar,site,'Aśvattha',event)]
        if code=='SE08157':
            locations.append(circumstances(engine,phase,k,solar,GOKARNA,'Gokarṇa',event))
        offset = (phase+c.EPOCH_UT-calendar_jd(date,'julian'))*1440
        item = dict(id=code,date=date,k=k,reference_ut=time,computed_ut_min=offset,
                    residual_min=(phase-reference)*1440,maximum_minus_phase_min=(k+r['maximum_h']/24-reference)*1440,
                    mean_minus_phase_min=(mean-phase)*1440,reference_gap_arcmin=gap,
                    check_seconds=diffs,proportion=check,locations=locations)
        event('phase_check',expected_min=0,**item)
        entries.append(item)
    if len(entries)!=len(RECORDS):
        raise ValueError('Incomplete eclipse record set')
    return entries


if __name__=='__main__':
    with investigation('three_eclipse_phases',sources=['AB I.3–5, II.31, III.25, IV.33–42',
            'Siddhāntadīpikā 70–71,81,83,87–95','NASA UT phases 0401,1301,1401',*sys.argv[1:]],
            backend='ABH_ROOT Python and C',calendar='Julian UT',jd_ut_zero=c.EPOCH_UT,
            synodic_days=str(PERIOD)) as event:
        engine = Engine()
        summary,selected = [],{}
        for first,path in zip((401,1301,1401),sys.argv[1:],strict=True):
            rows,times = century(Path(path),first,engine,event)
            summary.extend(rows)
            selected.update(times)
        print(json.dumps(dict(controls=summary,cases=cases(engine,selected,event),
                              angular=sensitivity(engine,selected,event)),indent=2,ensure_ascii=False))
