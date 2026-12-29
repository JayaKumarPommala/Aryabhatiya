"""Continuous Kali index. No calendar checkpoints or modern positions in the scan."""
from collections import Counter
from math import sqrt
import json
from pathlib import Path
import canon as c
from aryabhatiya import Engine, calendar_jd, delta
from diagnostics import investigation
import gola as g

START = calendar_jd('2025-01-01','gregorian')-c.EPOCH_UT
END = calendar_jd('2026-12-29','gregorian')-c.EPOCH_UT
HALF = c.DAYS/(2*(c.MOON-c.SUN))


def phase(engine, k):
    mean = k*HALF
    target = 180*(k%2)
    return g.root(lambda t: delta(engine.phase(t)-target),mean-1,mean+1)


def geometry(engine,t,solar):
    sun=engine.longitude('Sun',t)
    x=60*delta(engine.longitude('Moon',t)-sun-(0 if solar else 180))
    y=60*engine.latitude('Moon',t)
    r=g.discs(t)
    shift=c.R*c.EARTH_D/2*(1/r['moon_yojana']-1/r['sun_yojana']) if solar else 0.
    a=r['sun_radius_min' if solar else 'moon_radius_min']
    b=r['moon_radius_min' if solar else 'umbra_radius_min']
    d=sqrt(x*x+y*y)
    return dict(distance=d,parallax=shift,clearance=d-shift-a-b,x=x,y=y,target=a,cover=b)


def closest(engine,t,solar):
    # Golden section reuses a sample. Recheck the requested years with the reader's minimizer.
    def gap(u):
        return geometry(engine,u,solar)['clearance']
    l,r=t-.35,t+.35
    f=(sqrt(5)-1)/2
    p,q=r-f*(r-l),l+f*(r-l)
    a,b=gap(p),gap(q)
    for _ in range(32):
        if a<b:
            r,q,b=q,p,a
            p=r-f*(r-l)
            a=gap(p)
        else:
            l,p,a=p,q,b
            q=l+f*(r-l)
            b=gap(q)
    u=(l+r)/2
    return u,geometry(engine,u,solar)


def scan(engine,log,end=END):
    total,block=Counter(),Counter()
    recent=[]
    first=prev=None
    worst=0
    for k in range(int((end+1.35)/HALF)+1):
        t=phase(engine,k)
        if t<0 or t>=end:
            continue
        if prev is not None and not 12<t-prev<17.6:
            raise ArithmeticError((k,prev,t))
        if first is None:
            first=t
        prev=t
        worst=max(worst,abs(delta(engine.phase(t)-180*(k%2))))
        solar=k%2==0
        name='new' if solar else 'full'
        block[name]+=1
        lat=engine.latitude('Moon',t)
        row=dict(k=k,mean=k*HALF,phase=t,latitude=lat,solar=solar)
        if abs(lat)<=2.5 or t>=START-.35:
            peak,geo=closest(engine,t,solar)
            row.update(edge_time=peak,geometry=geo)
            if geo['clearance']<=0 and 0<=peak<end:
                block['solar_possible' if solar else 'lunar_umbral']+=1
            if t>=START-.35:
                recent.append(row)
                log('alignment',**row)
        if (k+1)%2000==0:
            log('block',last_index=k,last_day=t,worst_deg=worst,**block)
            total.update(block)
            block.clear()
    total.update(block)
    summary=dict(total=dict(total),first_phase=first,last_phase=prev,end_exclusive=end,
                 max_root_error_deg=worst,epoch_ut=c.EPOCH_UT,half_period_days=HALF)
    log('complete_scan',**summary)
    return dict(scan=summary,alignments=recent)


if __name__=='__main__':
    with investigation('kali_transit',model='ABH_ROOT',backend='C11 and Python gola',
        verses=['1.3','1.4','1.5','4.3','4.33','4.34','4.37','4.40','4.41','4.42'],
        units='elapsed days, latitude degrees, distances arcminutes',calendar='Julian epoch to 2026-12-28 inclusive Gregorian UT',
        expected='all alternating phases with no resets, geometry screened within 2.5 degrees') as event:
        print(json.dumps(scan(Engine(True),event),indent=2))
