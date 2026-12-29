"""Separate the calendar inference, printed tables and later mean rules."""
from datetime import date
from fractions import Fraction as F
import json
from pathlib import Path

import origin_search
from diagnostics import investigation
from epoch_audit import julian_day_number, julian_date

BASE = Path(__file__).parent
EVIDENCE = json.loads((BASE/'evidence/history.json').read_text())
ORDER = EVIDENCE['order']
TURN = 360*3600


def arcsec(text):
    d,m,s = text.split()
    return int(d)*3600+int(m)*60+F(s)


def signed(x):
    return (x+TURN//2)%TURN-TURN//2


def report(base, event):
    from canon import DAYS, REV, TRACKS, SUN
    dawn = dict(zip(TRACKS, REV, strict=True))
    night = EVIDENCE['midnight_witness']
    factor = F(60*60, SUN)
    col25, col26 = EVIDENCE['report_25'], EVIDENCE['report_26']
    noon = julian_day_number(col26['julian_noon'])
    span = [night['days']*factor, DAYS*factor]
    back = [noon+F(1,2)-s for s in span]
    forward = [F(base)+h+s for h,s in zip((0,F(1,4)),span)]
    event('clocks', calendar='Julian, Ujjayinī local mean, integer at midnight',
          days=list(map(str,span)), inferred=list(map(str,back)), noon=list(map(str,forward)))
    shift = arcsec(col25['rotation_dms'])
    rows = []
    for i,name in enumerate(ORDER):
        r = dawn[name]
        initial = (3*r*TURN//4)%TURN
        tropical = arcsec(col25['tropical_dms'][i])
        projected = round((tropical+shift)%TURN)
        err25 = signed(initial-projected)
        def mean(n):
            return int((initial + n*TURN*factor)%TURN)
        a,m = mean(r),mean(night.get(name,r))
        reference = int(arcsec(col26['modern_dms'][i]))
        err26 = signed(a-reference)
        actual = [projected,err25,m,a,err26]
        printed = [int(arcsec(col25['rotated_dms'][i])),col25['error_arcsec'][i],
                   int(arcsec(col26['midnight_dms'][i])),int(arcsec(col26['sunrise_dms'][i])),
                   col26['error_arcsec'][i]]
        row = dict(body=name,initial=initial,tropical=float(tropical),rotated=projected,
                   error25=err25, midnight=m,sunrise=a,reference=reference,error26=err26,
                   differences=[v-w for v,w in zip(actual,printed,strict=True)])
        rows.append(row)
        event('printed_comparison',expected=printed,actual=actual,**row)
    negative = round((shift-arcsec(col25['tropical_dms'][-1]))%TURN)
    return dict(rows=rows,negative_saturn=negative,rotation=int(shift),span_days=list(map(float,span)),
                reverse_local=list(map(float,back)),forward_local=list(map(float,forward)),
                forward_date=list(julian_date(int(forward[0]))),
                matched=sum(d==0 for row in rows for d in row['differences']))


def drg(rows,event):
    values = []
    for row,terms in zip(rows,EVIDENCE['drg_terms_arcsec'],strict=True):
        # Retain the node as a tabulated dhruva before applying retrograde motion.
        value = sum(terms)%TURN
        result = dict(body=row['body'],dhruva=value,offset=signed(value-row['initial']))
        event('drg_I_ii',terms=terms,root=row['initial'],**result)
        values.append(result)
    return values


def longitude_from_means(body, angles):
    """Replay only the atlas's existing equations with supplied input angles."""
    from aryabhatiya import _equation
    from canon import BODIES, APOGEE, MANDA, SIGHRA
    i = BODIES.index(body)
    mean = angles[body]
    apse = angles['MoonApsis'] if i==1 else APOGEE[i]
    sun = angles['Sun']
    fast = lambda x: _equation(x,SIGHRA[i],True)
    slow = lambda x: _equation(x,MANDA[i],False)
    if i<2:
        return (mean+slow(mean-apse))%360
    if i in (2,3):
        high,mean = mean,sun
        p = mean
        apse -= fast(high-mean)/2
    else:
        high = sun
        p = mean+slow(mean-apse)/2
        p += fast(high-p)/2
    t = mean+slow(p-apse)
    return (t+fast(high-t))%360


def haridatta(base,event):
    from aryabhatiya import delta, track, longitude
    from canon import BODIES, LANKA_EAST
    source = json.loads((BASE/'evidence/sky_20261228.json').read_text())
    instant = date.fromisoformat(source['utc'][:10])
    if source['utc'][4:]!='-12-28T12:00:00Z':
        raise ValueError('Clock requires December after the Śaka year change and 12 UTC')
    years = instant.year-78-444
    days = instant.toordinal()+1721425-base+0.25+LANKA_EAST/360
    raw = {name:track(name,days) for name in ORDER}
    altered,corrections = {},{}
    for name,rate in zip(ORDER,EVIDENCE['haridatta_arcmin_per_year'],strict=True):
        minutes = F(rate)*years
        corrections[name] = str(minutes)
        # Minus on the accumulated retrograde amount becomes plus in direct longitude.
        change = -minutes if name=='MoonNode' else minutes
        altered[name] = (raw[name]+float(change/60))%360
        event('mean',body=name,rate=rate,elapsed_years=years,minutes=str(minutes),
              before=raw[name],after=altered[name])
    reference = source['degrees']
    baseline = {n:longitude_from_means(n,raw) for n in BODIES[:7]}
    changed = {n:longitude_from_means(n,altered) for n in BODIES[:7]}
    check = max(abs(delta(baseline[n]-longitude(n,days))) for n in baseline)
    if check>1e-8:
        raise ValueError('Replay differs from original')
    def errors(pos):
        return [delta(pos[n]-pos['Sun']-(reference[n]-reference['Sun'])) for n in BODIES[1:7]]
    before,after = errors(baseline),errors(changed)
    pair = [v[-2]-v[-1] for v in [before,after]]
    event('true_positions',utc=source['utc'],elapsed=days,control=check,baseline=baseline,
          changed=changed,expected=reference,residuals=[before,after],jupiter_saturn=pair)
    return dict(rates=dict(zip(ORDER,EVIDENCE["haridatta_arcmin_per_year"])),years=years,day=days,minutes=corrections,order=BODIES[1:7],before=before,
                after=after,pair=pair,control=check)


def run(log):
    origin = origin_search.run(log)
    base = origin['zero']
    tables = report(base,log)
    return dict(origin=origin,report=tables,drg=drg(tables['rows'],log),
                haridatta=haridatta(base,log),sources=EVIDENCE['sources'])


if __name__=='__main__':
    with investigation('history', sources=EVIDENCE['sources'], texts=['I.3–5','III.10','III.22–24',
                       'Dṛggaṇita I.ii.1–6','Tables 25–26'],backend='Python fractions and ABH_ROOT',
                       units='arcseconds for tables, degrees for residuals, local mean seconds for screens',
                       expected='independent solar origin, zero print residuals, test six elongations') as log:
        result=run(log)
        log('summary',matches=result['report']['matched'],sunrise=result['report']['reverse_local'][1],
            negative_saturn=result['report']['negative_saturn'],worst_deg=max(map(abs,result['haridatta']['after'])))
        print(json.dumps(result,ensure_ascii=False,indent=2))
