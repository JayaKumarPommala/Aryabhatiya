"""Read-only comparison of the frozen Āryabhaṭīya with JPL DE441.
All external quantities belong to this audit, never to the engine.
"""
import json
import math as m
from pathlib import Path
import canon as c
from aryabhatiya import Engine, arc, circle, delta, jya, track, calendar_jd
from gola import discs
from kali_transit import geometry
from diagnostics import investigation

ROOT = Path(__file__).resolve().parent
# JPL physical parameters: km, km^3/s^2. Reference calculation only.
GM_EM = 403503.235502
GM_SUN = 132712440041.9394
RE, RM, RS = 6378.137, 1737.4, 695700.
AM = 180*60/m.pi


def dot(a,b): return sum(x*y for x,y in zip(a,b))
def norm(a): return m.sqrt(dot(a,a))
def scale(a,s): return tuple(x*s for x in a)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def unit(a): return scale(a,1/norm(a))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def elements(state, gm):
    r,v = state[:3],state[3:]
    h = unit(cross(r,v))
    e = sub(scale(cross(v,cross(r,v)),1/gm),unit(r))
    ecc = norm(e)
    cosv = dot(unit(e),unit(r))
    sinv = dot(cross(unit(e),unit(r)),h)
    nu = m.atan2(sinv,cosv)
    E = m.atan2(m.sqrt(1-ecc*ecc)*sinv,ecc+cosv)
    M = E-ecc*m.sin(E)
    return h,e,delta(m.degrees(nu-M)),ecc


def reference(row):
    jd,s,mo,emb = row
    earth_h,earth_e,sun_eq,earth_ecc = elements(emb,GM_SUN+GM_EM)
    moon_h,moon_e,moon_eq,moon_ecc = elements(mo,GM_EM)
    z=earth_h
    x=unit(sub((1,0,0),scale(z,z[0])))
    y=cross(z,x)
    def lon(v): return circle(m.degrees(m.atan2(dot(v,y),dot(v,x))))
    def lat(v): return m.degrees(m.asin(dot(unit(v),z)))
    sl,ml=lon(s[:3]),lon(mo[:3])
    sb,mb=lat(s[:3]),lat(mo[:3])
    return dict(sun=sl,moon=ml,sun_beta=sb,moon_beta=mb,
        sun_mean=circle(sl-sun_eq),moon_mean=circle(ml-moon_eq),
        sun_eq=sun_eq,moon_eq=moon_eq,
        sun_apsis=lon(earth_e),moon_apsis=lon(scale(moon_e,-1)),
        node=lon(cross(z,moon_h)),incl=m.degrees(m.acos(dot(z,moon_h))),
        sun_ecc=earth_ecc,moon_ecc=moon_ecc,
        sun_dist=norm(s[:3]),moon_dist=norm(mo[:3]))


def snapshot(engine,jd):
    t=jd-c.EPOCH_UT
    sun,moon=engine.longitude('Sun',t),engine.longitude('Moon',t)
    sm,mm=track('Sun',t),track('Moon',t)
    return dict(sun=sun,moon=moon,sun_mean=sm,moon_mean=mm,
                sun_eq=delta(sun-sm),moon_eq=delta(moon-mm),
                moon_apsis=track('MoonApsis',t),sun_apsis=c.APOGEE[0],
                node=track('MoonNode',t),moon_beta=engine.latitude('Moon',t),incl=c.INCL[1])


def relative(a,body,base='sun'): return delta(a[body]-a[base])


def residuals(a,b):
    d={k:delta(a[k]-b[k]) for k in ('sun','moon','sun_mean','moon_mean','sun_eq','moon_eq')}
    for k in ('moon','moon_apsis','sun_apsis'):
        d[k+'_sun']=delta(relative(a,k)-relative(b,k))
    d['node_sun']=delta(relative(a,'node')-relative(b,'node'))
    d['mean_elongation']=delta(relative(a,'moon_mean','sun_mean')-relative(b,'moon_mean','sun_mean'))
    d['beta']=a['moon_beta']-b['moon_beta']
    d['incl']=a['incl']-b['incl']
    d['closure']=delta(d['mean_elongation']+d['moon_eq']-d['sun_eq']-d['moon_sun'])
    return d


def reference_geometry(b,solar):
    s,mo=b['sun_dist'],b['moon_dist']
    x=60*delta(b['moon']-b['sun']-(0 if solar else 180))
    y=60*(b['moon_beta']+(-1 if solar else 1)*b['sun_beta'])
    sun,moon=AM*RS/s,AM*RM/mo
    umbra=AM*(RE*(1+mo/s)-RS*mo/s)/mo
    parallax=AM*RE*(1/mo-1/s) if solar else 0.
    distance=m.hypot(x,y)
    target,cover=(sun,moon) if solar else (moon,umbra)
    return dict(x=x,y=y,distance=distance,target=target,cover=cover,parallax=parallax,
                clearance=distance-target-cover-parallax,
                shadow_enlargement=AM*.01*RE*(1+mo/s)/mo if not solar else 0.)


def native_beta(arg): return arc(jya(c.INCL[1])*jya(arg)/c.R)


def beta_steps(a,b):
    """Same-clock substitutions in one fixed order. Values are diagnostic sensitivities."""
    a_elong,b_elong=relative(a,'moon'),relative(b,'moon')
    a_node,b_node=relative(a,'node'),relative(b,'node')
    arg=a_elong-a_node
    p=[a['moon_beta'],native_beta(b_elong-a_node),native_beta(b_elong-b_node)]
    # Projected longitude (rather than argument of latitude).
    p.append(m.degrees(m.atan(m.tan(m.radians(a['incl']))*m.sin(m.radians(b_elong-b_node)))))
    p.append(m.degrees(m.atan(m.tan(m.radians(b['incl']))*m.sin(m.radians(b_elong-b_node)))))
    assert abs(p[0]-native_beta(arg))<1e-10
    return dict(values_min=[60*x for x in p],
                increments_min=[60*(y-x) for x,y in zip(p,p[1:])],
                closure_min=60*(p[-1]-b['moon_beta']))


def average(degrees):
    return m.degrees(m.atan2(sum(m.sin(m.radians(x)) for x in degrees),
                            sum(m.cos(m.radians(x)) for x in degrees)))


def jd(t): return calendar_jd(t,'gregorian')


def run(evidence,recent,log=lambda *args,**kwargs: None):
    engine=Engine()
    rows={round(r[0],8):r for r in evidence['rows']}
    def at(t):
        row=rows.get(round(t,8))
        if row is None:
            row=min(rows.values(),key=lambda r:abs(r[0]-t))
            if abs(row[0]-t)>2e-8: raise KeyError(t)
        b=reference(row)
        a=snapshot(engine,row[0])
        d=discs(row[0]-c.EPOCH_UT)
        lunar=reference_geometry(b,False)
        solar=reference_geometry(b,True)
        radii=dict(sun=d['sun_radius_min']-solar['target'],
                   moon=d['moon_radius_min']-solar['cover'],
                   umbra=d['umbra_radius_min']-lunar['cover'],
                   parallax=c.R*c.EARTH_D/2*(1/d['moon_yojana']-1/d['sun_yojana'])-solar['parallax'],
                   native_distance_ratio=d['sun_yojana']/d['moon_yojana'],
                   reference_distance_ratio=b['sun_dist']/b['moon_dist'])
        # IV.38–39 algebra, independently reduced to a single subtraction.
        identity=c.EARTH_D-(c.SUN_D-c.EARTH_D)*d['moon_yojana']/d['sun_yojana']
        assert abs(identity-d['umbra_diameter_yojana'])<1e-9
        return dict(jd=row[0],day=row[0]-c.EPOCH_UT,arya=a,ref=b,errors=residuals(a,b),
                    radii=radii,shadow_identity_residual_yojana=d['umbra_diameter_yojana']-identity)
    epoch=at(c.EPOCH_UT)
    samples=[]
    for year,start in evidence['anchors']:
        s=[at(start+i*evidence['spacing_days']) for i in range(evidence['samples_per_anchor'])]
        for v in s: log('epoch_sample',year=year,**v)
        keys=s[0]['errors'].keys()
        radius_mean={k:sum(v['radii'][k] for v in s)/len(s) for k in s[0]['radii']}
        radius_range={k:[min(v['radii'][k] for v in s),max(v['radii'][k] for v in s)] for k in s[0]['radii']}
        means={k:average([v['errors'][k] for v in s]) for k in keys}
        spread={k:max(abs(delta(v['errors'][k]-means[k])) for v in s) for k in keys}
        # Sample-window change of the Sun mean proxy; no offset is applied to an engine output.
        item=dict(year=year,jd=start,count=len(s),mean=means,max_deviation=spread,radius_mean=radius_mean,radius_range=radius_range,first=s[0],max_closure=max(abs(v['errors']['closure']) for v in s))
        samples.append(item)
        log('epoch_window',**item)
    for s in samples:
        s['sun_mean_change']=delta(s['mean']['sun_mean']-samples[0]['mean']['sun_mean'])
        s['moon_mean_change']=delta(s['mean']['moon_mean']-samples[0]['mean']['moon_mean'])
    today=at(evidence['today'])
    cases=[]
    phases=[]
    for r in recent['rows']:
        t=jd(r['nasa_phase'])
        q=at(t)
        solar=r['body']=='SE'
        phases.append(dict(date=r['nasa_phase'],k=r['k'],body=r['body'],
                           phase_error_min=r['phase_error_min'],**q['errors']))
        log('phase_same_clock',date=r['nasa_phase'],k=r['k'],**q)
        if r['status']=='neither': continue
        own=at(c.EPOCH_UT+r['ahargana'])
        # Both are geometric separation proxies, sampled at their respective phase times.
        g=geometry(engine,own['day'],solar)
        b=reference_geometry(q['ref'],solar)
        true_time_geometry=geometry(engine,q['day'],solar)
        gaps=dict(distance=g['distance']-b['distance'],target=b['target']-g['target'],
                  cover=b['cover']-g['cover'],parallax=b['parallax']-g['parallax'])
        gap=sum(gaps.values())
        assert abs(gap-(g['clearance']-b['clearance']))<1e-8
        case=dict(id=r['nasa']['id'] if r['nasa'] else 'extra-'+r['phase_ut'][:10],
                  date=(r['nasa']['maximum_ut'] if r['nasa'] else r['phase_ut'])[:10],
                  body=r['body'],status=r['status'],model_kind=r['kind'],nasa_type=r['nasa']['kind'] if r['nasa'] else None,
                  model_phase=r['phase_ut'],reference_phase=r['nasa_phase'],phase_error_min=r['phase_error_min'],
                  model_min_clearance=r['clearance'],model_geometry=g,external_geometry=b,
                  model_at_reference_phase=true_time_geometry,clearance_terms=gaps,clearance_delta=gap,
                  same_clock=q,own_clock=own,beta_steps=beta_steps(q['arya'],q['ref']),
                  distance_only=b['distance']-g['target']-g['cover']-g['parallax'],
                  radii_only=g['distance']-b['target']-b['cover']-b['parallax'])
        if r['nasa']:
            peak=at(jd(r['nasa']['maximum_ut']))
            case['external_at_catalog_maximum']=reference_geometry(peak['ref'],solar)
        cases.append(case)
        log('eclipse_components',**case)
    extrema={k:[min(abs(r[k]) for r in phases),max(abs(r[k]) for r in phases)]
             for k in ('mean_elongation','moon_eq','sun_eq','node_sun','moon_apsis_sun','beta')}
    s=dict(source=evidence['source'],ephemeris=evidence['model'],endpoint=today,
           epoch=epoch,windows=samples,phase_samples=phases,cases=cases,phase_abs_ranges=extrema,
           sample_count=len(rows),epoch_window_count=len(samples),
           max_angular_closure=max([abs(v['closure']) for v in phases]+[s['max_closure'] for s in samples]+[abs(today['errors']['closure'])]),
           max_beta_closure_min=max(abs(v['beta_steps']['closure_min']) for v in cases))
    log('audit_summary',samples=s['sample_count'],windows=len(samples),phase_abs_ranges=extrema,
        closure=s['max_angular_closure'],beta_closure=s['max_beta_closure_min'],endpoint=today)
    return s


if __name__=='__main__':
    with investigation('accumulated_drift',profile='ABH_ROOT, unchanged',reference='DE441 offline cache',
                       verses=['1.3','1.4','1.5','1.7','1.9','1.10','1.11','1.12','3.17','3.22','3.25','4.3','4.33','4.37','4.38','4.39','4.40','4.41','4.42'],
                       units='degree and arcminute; reference km only') as log:
        print(json.dumps(run(json.loads((ROOT/'evidence/de441_drift.json').read_text()),
                             json.loads((ROOT/'validation/recent.json').read_text()),log),indent=2,allow_nan=False))
