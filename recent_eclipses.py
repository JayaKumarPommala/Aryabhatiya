"""Independent per-lunation test of the fixed Kali run, followed by NASA pairing."""
from datetime import datetime, timedelta
from math import asin, atan2, cos, degrees, radians, sin, sqrt
from pathlib import Path
import json
import sys

from aryabhatiya import Engine, calendar_jd, delta, track
import canon as c
import gola as g
from kali_transit import START, END, geometry, phase
from diagnostics import investigation

ROOT=Path(__file__).parent
REFERENCE=ROOT/'evidence/nasa_recent.json'


def ut(t):
    seconds=round((c.EPOCH_UT+t-2451545)*86400)
    return (datetime(2000,1,1,12)+timedelta(seconds=seconds)).isoformat()


def witness(e,t,row):
    """Invert the model tangent plane to locate a sunlit test observer."""
    q=geometry(e,t,True)
    sun=radians(e.longitude('Sun',t))
    ob=radians(c.OBLIQUITY)
    d,p=q['distance'],q['parallax']
    # For a noncentral overlap pick a point halfway inside its allowable band.
    frac=d/p if d<=p else (1+(d-q['target']-q['cover'])/p)/2
    along=sqrt(1-frac*frac)
    u,v=frac*q['x']/d,frac*q['y']/d
    x=along*cos(sun)-u*sin(sun)
    y=along*sin(sun)+u*cos(sun)
    lat=degrees(asin(y*sin(ob)+v*cos(ob)))
    east=delta(degrees(atan2(y*cos(ob)-v*sin(ob),x))-track('Sun',t)-360*(t%1)+90+c.LANKA_EAST)
    site=(round(lat,5),round(east,5))
    result=g.eclipse(e,row['phase'],True,site)
    if not result or not next(k for k in result['contacts'] if k['contact']=='maximum')['center_above_horizon']:
        raise ValueError(('Unconfirmed solar candidate',row,site))
    return site,result


def predict(e,row):
    t,solar=row['phase'],row['solar']
    def state(v):
        return geometry(e,v,solar)
    # Confirm scan with the reference backend and the reader's independent minimizer.
    if abs(phase(e,row['k'])-t)*86400>.01:
        raise ArithmeticError('Phase mismatch')
    edge=g.minimum(lambda v:state(v)['clearance'],t-.35,t+.35)
    q=state(edge)
    if abs(q['clearance']-row['geometry']['clearance'])>1e-5:
        raise ArithmeticError('Clearance mismatch')
    if solar:
        def axis(v):
            s=state(v)
            return s['distance']/s['parallax']
        closest=g.minimum(axis,t-.35,t+.35)
    else:
        closest=g.minimum(lambda v:state(v)['distance'],t-.35,t+.35)
    result=g.eclipse(e,t,solar,None)
    record=dict(k=row['k'],body='SE' if solar else 'LE',phase_ut=ut(t),ahargana=t,
                latitude=row['latitude'],node=track('MoonNode',t),clearance=q['clearance'],
                geocentric=result['kind'] if result else None,minimum=state(closest),
                closest_ut=ut(closest),kind=None,site=None)
    if not solar:
        def inside(v):
            w=state(v)
            return w['distance']-abs(w['cover']-w['target'])
        record['inner_gap']=inside(g.minimum(inside,t-.35,t+.35))
    if q['clearance']<=0:
        if solar:
            site,result=witness(e,closest,row)
            record.update(site=list(site),axis_ratio=axis(closest))
        if not result:
            raise ValueError('No contact')
        record.update(kind=result['kind'],local_or_umbral_peak=ut(result['maximum_jd_ut']-c.EPOCH_UT),
                      magnitude=result['magnitude'],contacts=[
                          dict(contact=v['contact'],ut=ut(v['ahargana']),above=v.get('center_above_horizon'))
                          for v in result['contacts']])
    return record


def compare(data,log):
    e=Engine()
    predicted=[]
    for row in data['alignments']:
        if START<=row['phase']<END:
            r=predict(e,row)
            predicted.append(r)
            log('prediction',**r)
    # Do not consult NASA phases to seed or adjust the prediction search.
    source=json.loads(REFERENCE.read_text())
    def jd(ts):
        return calendar_jd(ts,'gregorian')
    events=source['eclipses'].copy()
    counts={}
    for r,p in zip(predicted,source['phases'],strict=True):
        err=(c.EPOCH_UT+r['ahargana']-jd(p['ut']))*1440
        if p['body']!=r['body'] or abs(err)>=1440:
            raise ValueError(('Check NASA phase pairing',p,r))
        r.update(nasa_phase=p['ut'],phase_error_min=err,nasa=None,status='neither')
        matches=[v for v in events if v['id'][:2]==p['body'] and abs(jd(v['td'])-jd(p['ut']))<1]
        if matches:
            v,=matches
            events.remove(v)
            greatest=jd(v['td'])-v['delta_t_seconds']/86400
            r['nasa']=dict(v,maximum_ut=ut(greatest-c.EPOCH_UT))
            if 'site' in v:
                site=tuple(v['site'])
                t=r['ahargana']
                def local_gap(x):
                    d,a,b,*_=g.separation(e,x,True,site)
                    return d-a-b
                near=g.minimum(local_gap,t-.35,t+.35)
                local=g.eclipse(e,t,True,site)
                r['reference_site']=dict(clearance=local_gap(near),near=ut(near),
                    kind=local and local['kind'],above=local and local['any_contact_or_maximum_above_horizon'])
            r['status']='miss' if not r['kind'] else 'paired'
            if r['kind']:
                peak=r['closest_ut'] if r['body']=='SE' else r['local_or_umbral_peak']
                r['timing_min']=(jd(peak)-greatest)*1440
                r['same_kind']=r['kind']==v['kind']
        elif r['kind']:
            r['status']='extra'
        counts[r['status']]=counts.get(r['status'],0)+1
        log('comparison',**r)
    if events:
        raise ValueError(('Unpaired NASA entries',events))
    log('summary',counts=counts, phasings=len(predicted), run=data['scan'])
    return dict(sources=source['sources'],scan=data['scan'],counts=counts,rows=predicted)


if __name__=='__main__':
    with investigation('recent_eclipses',backend='ABH_ROOT Python replay of native phase scan',
                       calendar='2025-01-01 through 2026-12-28 Gregorian UT',
                       expected='same syzygy and eclipse type, no extra predictions',
                       verses=['1.3','1.4','1.5','4.3','4.33','4.34','4.37','4.40','4.41','4.42'],
                       units='degrees, arcminute clearances, minutes model minus reference',
                       input='evidence/nasa_recent.json') as log:
        print(json.dumps(compare(json.loads(Path(sys.argv[1]).read_text()),log),indent=2))
