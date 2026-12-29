"""Native-only tests of lunar pāta, vikṣepa and eclipse classifications.

ABH_ROOT stays the historical baseline. Somesvara's direct rule and separately
projected parallax are executable diagnostic interpretations, not fitted profiles.
External catalogues are joined only after all native phase searches finish.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
import json
import math as m
from pathlib import Path

import canon as c
from aryabhatiya import Engine, arc, calendar_jd, circle, delta, jya, track
from diagnostics import investigation
import gola as g
from kali_transit import START, END, HALF, phase
from recent_eclipses import ut

ROOT=Path(__file__).resolve().parent
MODES={
    'root': 'ABH_ROOT: inverse jyā, common solar tangent',
    'linear': 'Someśvara IV.34: direct 4½° × J(u)/R',
    'individual': 'Someśvara IV.34: direct latitude and separate solar/lunar parallax',
    'spherical_control': 'Exact projected-longitude geometry, same inclination; control only',
    'mean_control': 'Mean Moon argument, contradicted by IV.3; negative control',
    'karna_control': 'Transfer planetary distance divisor to Moon, unsupported by IV.3; negative control',
}
e=Engine()


def exact_node(t):
    """Bhāskara I.4–5: retrograde yuga count or Kali count plus six signs."""
    day=Fraction(t)
    retro_yuga=(Fraction(c.NODE,c.DAYS)*day+c.QUARTERS*Fraction(c.NODE,4))%1
    retro_kali=(Fraction(c.NODE,c.DAYS)*day+Fraction(1,2))%1
    assert retro_yuga==retro_kali
    return float((-360*retro_yuga)%360),float(360*retro_yuga)


def linear_beta(arg):
    return c.INCL[1]*jya(arg)/c.R


def latitude(t, mode, lon, node, distance):
    arg=lon-node
    if mode=='root':
        return arc(jya(c.INCL[1])*jya(arg)/c.R)
    if mode=='spherical_control':
        return m.degrees(m.atan(m.tan(m.radians(c.INCL[1]))*m.sin(m.radians(arg))))
    if mode=='mean_control': return linear_beta(track('Moon',t)-node)
    if mode=='karna_control': return c.INCL[1]*jya(arg)/distance
    return linear_beta(arg)


def dot(a,b):return sum(x*y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def norm(a):return m.sqrt(dot(a,a))
def unit(a):return mul(a,1/norm(a))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def ellipse_bounds(d, a, b, sun):
    """Closest attainable relative dṛggati/dṛkkṣepa for a spherical observer.

    Coordinates A·o with |o|=1 form an ellipse (no NASA inputs). Its nearest point
    gives a lower bound over the visible hemisphere. A witness on the sunlit
    hemisphere gives an upper bound. This is a numerical solver of separate
    signed projections, not a new astronomical constant or fitted formula.
    """
    aa,bb,ab=dot(a,a),dot(b,b),dot(a,b)
    def solve(mu):
        det=(aa+mu)*(bb+mu)-ab*ab
        p=((bb+mu)*d[0]-ab*d[1])/det
        q=((aa+mu)*d[1]-ab*d[0])/det
        return add(mul(a,p),mul(b,q))
    o=solve(0)
    if norm(o)<=1:
        z=unit(cross(a,b))
        if dot(z,sun)<0:z=mul(z,-1)
        o=add(o,mul(z,m.sqrt(max(0,1-dot(o,o)))))
    else:
        lo,hi=0.,1.
        while norm(solve(hi))>1:hi*=2
        for _ in range(48):
            mid=(hi+lo)/2
            if norm(solve(mid))>1:lo=mid
            else:hi=mid
        o=unit(solve(hi))
    def clearance(v):return m.hypot(d[0]-dot(a,v),d[1]-dot(b,v))
    lower=clearance(o)
    # Strictly above mathematical Sun-centre horizon, 1e-8 in normalized zenith.
    if dot(o,sun)<1e-8:
        tangent=unit(sub(o,mul(sun,dot(o,sun))))
        o=add(mul(tangent,m.sqrt(1-1e-16)),mul(sun,1e-8))
    upper=clearance(o)
    return lower,max(lower,upper),dot(o,sun),o


@lru_cache(maxsize=16384)
def state(t):
    sm,mm=e.longitude('Sun',t),e.longitude('Moon',t)
    d=g.discs(t)
    node=track('MoonNode',t)
    # Moon's distance expressed in jyā units; only used in the rejected control.
    km=g.geometry('Moon',t)['karna']
    return sm,mm,node,d,km


def geometry(t,solar,mode):
    sm,mm,node,r,km=state(t)
    beta=latitude(t,mode,mm,node,km)
    x=60*delta(mm-sm-(0 if solar else 180)); y=60*beta
    a=r['sun_radius_min' if solar else 'moon_radius_min']
    b=r['moon_radius_min' if solar else 'umbra_radius_min']
    if solar:
        ps=c.R*c.EARTH_D/(2*r['sun_yojana'])
        pm=c.R*c.EARTH_D/(2*r['moon_yojana'])
        p=pm-ps
        if mode=='individual':
            # Distinct body-wise jyā projections IV.33–34. Coordinates in common
            # ecliptic signs: apparent Moon minus apparent Sun.
            S,M,B=sm,mm,beta
            si,co=g.sine,g.cosine
            s=unit((co(S),si(S),0.))
            east_s=(-si(S),co(S),0.)
            east_m=(-si(M),co(M),0.)
            north_m=(-co(M)*si(B),-si(M)*si(B),co(B))
            A=sub(mul(east_m,pm),mul(east_s,ps))
            Bv=sub(mul(north_m,pm),(0.,0.,ps))
            low,high,alt,witness=ellipse_bounds((x,y),A,Bv,s)
        else:
            low=high=max(0,m.hypot(x,y)-p)
            alt=None;witness=None
    else:
        low=high=m.hypot(x,y)
        pm=ps=p=0.;alt=None;witness=None
    return dict(x=x,y=y,latitude=beta,node=node,target=a,cover=b,parallax=p,
                sun_parallax=ps,moon_parallax=pm,centre_lower=low,centre_upper=high,
                outer_lower=low-a-b,outer_upper=high-a-b,
                inner_lower=low-abs(a-b),inner_upper=high-abs(a-b),
                sun_altitude_sine=alt,witness=witness)


def minimize(f,t):
    # Grid brackets all local minima, including both edges; deterministic, no
    # reference epoch nor observation enters the search.
    grid=[t-.35+i*.7/16 for i in range(17)]
    values=[f(x) for x in grid]
    candidates=[(values[0],grid[0]),(values[-1],grid[-1])]
    for i in range(1,len(grid)-1):
        if values[i]<=values[i-1] and values[i]<=values[i+1] and (values[i]<values[i-1] or values[i]<values[i+1]):
            k=g.minimum(f,grid[i-1],grid[i+1])
            candidates.append((f(k),k))
    return min(candidates)


def classify(t,solar,mode):
    @lru_cache(None)
    def q(x):return geometry(x,solar,mode)
    out,pout=minimize(lambda x:q(x)['outer_upper'],t)
    # Search lower bounds separately only for nonidentical ellipse bounds.
    outlo,plow=minimize(lambda x:q(x)['outer_lower'],t) if solar and mode=='individual' else (out,pout)
    inside,pin=minimize(lambda x:q(x)['inner_upper'],t)
    inlo,_=minimize(lambda x:q(x)['inner_lower'],t) if solar and mode=='individual' else (inside,pin)
    w=q(pin); outer=q(pout)
    if outlo>0:kind='none'
    elif out>0:kind='uncertain'
    elif inside<0:
        kind='total' if w['cover']>=w['target'] else 'annular'
    elif inlo>0:kind='partial'
    else:kind='uncertain'
    # A hybrid requires both disc-order signs within the region of inner overlap.
    # Test both extrema on that interval by checking ordered-radius gap over the
    # phase window; record whether the size ordering ever changes.
    grid=[q(t-.35+i*.7/16) for i in range(17)]
    diffs=[v['cover']-v['target'] for v in grid]
    return dict(kind=kind,outer_gap=out,outer_lower_bound=outlo,inner_gap=inside,
                inner_lower_bound=inlo,outer_ut=ut(pout),inner_ut=ut(pin),
                radius_difference_range=[min(diffs),max(diffs)],at_outer=outer,
                at_inner=w,at_phase=q(t))


def kind_proxy(distance,parallax,a,b):
    d=max(0,distance-parallax)
    return dict(kind='none' if d>a+b else
                ('total' if b>=a else 'annular') if d<abs(a-b) else 'partial',
                outer_gap=d-a-b,inner_gap=d-abs(a-b),centre=d)


def native_inverse(beta,quadrant):
    """IV.48: R × vikṣepa / 270 arcminutes; inverse jyā; choose quadrant."""
    if abs(beta)>60*c.INCL[1]:return None
    a=arc(c.R*abs(beta)/(60*c.INCL[1]))
    return (a,180-a,180+a,360-a)[quadrant]


def chord_inverse(radius_sum, speed, duration_min):
    half_chord=speed*duration_min/(2*1440)
    radicand=radius_sum**2-half_chord**2
    return dict(radius_sum=radius_sum,speed_arcmin_day=speed,duration_minutes=duration_min,
                half_chord=half_chord,radicand=radicand,
                abs_latitude_arcmin=m.sqrt(radicand) if radicand>=0 else None)


def quadrant(u):return int(circle(u)//90)


def run(recent,drift,durations,log=lambda *args,**kw:None):
    # Native phases are regenerated independently, even those with no eclipse.
    # Then compare to prior data by cycle number; NASA rows never seed the search.
    tracks=[]
    for k in range(int(START/HALF)-1,int(END/HALF)+2):
        t=phase(e,k)
        if not START<=t<END:continue
        solar=k%2==0
        sun,moon,node,r,km=state(t)
        n,retro=exact_node(t);arg=circle(moon-node)
        check=dict(node=node,exact_node=n,retro_arc=retro,argument=arg,
                   node_closure_deg=delta(node-n),
                   argument_closure_deg=delta(arg-circle(moon+retro)),
                   latitude_root=e.latitude('Moon',t),latitude_linear=linear_beta(arg),
                   opposite_node_latitude=linear_beta(arg-180))
        assert abs(check['node_closure_deg'])<1e-8
        assert abs(check['argument_closure_deg'])<1e-8
        assert abs(check['latitude_linear']+check['opposite_node_latitude'])<1e-12
        modes={name:classify(t,solar,name) for name in MODES}
        row=dict(k=k,body='SE' if solar else 'LE',phase_ut=ut(t),day=t,node_check=check,models=modes)
        tracks.append(row)
        log('native_phase',**row)
    assert len(tracks)==49
    # NASA data are joined AFTER the native results, and only used for validation.
    refs={x['k']:x for x in recent['rows']}
    cases_by_date={x['model_phase']:x for x in drift['cases']}
    summary={name:Counter() for name in MODES}
    selected=[]
    control_latitude_max=0.
    controls=[]
    for arg in range(0,360,5):
        beta=60*linear_beta(arg)
        control_latitude_max=max(control_latitude_max,abs(delta(native_inverse(beta,quadrant(arg))-arg)))
        # Synthetic duration based on the text's chord identity; R and i unchanged.
        # Synthetic inputs are deliberately independent from NASA.
        span=1000.;radius=300.
        duration=2*1440*m.sqrt(radius**2-beta**2)/span
        inv=chord_inverse(radius,span,duration)
        controls.append(abs(inv['abs_latitude_arcmin']-abs(beta)))
    log('inverse_control',samples=len(controls),max_beta_closure=max(controls),max_argument_closure_deg=control_latitude_max)
    for row in tracks:
        r=refs[row['k']]
        expected=r['nasa']['kind'] if r['nasa'] else 'none'
        row['expected']=expected
        assert abs(r['ahargana']-row['day'])<1e-7
        for name,v in row['models'].items():
            kind=v['kind']
            category=('uncertain' if kind=='uncertain' else 'miss' if expected!='none' and kind=='none' else
                      'extra' if expected=='none' and kind!='none' else 'type' if expected!=kind else 'match')
            summary[name][category]+=1
        if r['status']=='neither' and all(v['kind']=='none' for v in row['models'].values()):continue
        row['id']=r['nasa']['id'] if r['nasa'] else 'extra-'+r['phase_ut'][:10]
        row['date']=(r['nasa']['maximum_ut'] if r['nasa'] else r['phase_ut'])[:10]
        row['prior_kind']=r['kind'] or 'none'
        row['phase_error_min']=r['phase_error_min']
        if r['phase_ut'] in cases_by_date:
            d=cases_by_date[r['phase_ut']]
            a,b=d['model_geometry'],d['external_geometry']
            # Fixed-order diagnostic substitutions only: native radii remain
            # unaltered until the explicitly labelled all-reference control.
            row['reference_controls']={
                'centre_only':kind_proxy(b['distance'],a['parallax'],a['target'],a['cover']),
                'centre_and_parallax':kind_proxy(b['distance'],b['parallax'],a['target'],a['cover']),
                'all_reference':kind_proxy(b['distance'],b['parallax'],b['target'],b['cover']),
                'node_residual_deg':d['same_clock']['errors']['node_sun'],
                'inclination_residual_deg':d['same_clock']['errors']['incl'],
                'beta_steps':d['beta_steps'],
            }
        if row['id'] in durations:
            dt=durations[row['id']]
            # Reference maximum is used only to interrogate the native model,
            # and the reference U1-U4 duration is NOT accepted as a new input
            # in the prediction path.
            t=calendar_jd(r['nasa']['maximum_ut'],'gregorian')-c.EPOCH_UT
            q=geometry(t,False,'linear')
            speed=60*abs(e.speed('Moon',t)-e.speed('Sun',t))
            inv=chord_inverse(q['target']+q['cover'],speed,dt['umbral_minutes'])
            inv.update(source=dt,reference_maximum_ut=r['nasa']['maximum_ut'],
                       native_viksepa_arcmin=q['y'],native_node=q['node'])
            # Two possible quadrants for each signed latitude; report ambiguity.
            # For gamma sign, keep both north/south assumptions explicit because
            # gamma is relative to the shadow, not exactly ecliptic latitude.
            if inv['abs_latitude_arcmin'] is not None and inv['abs_latitude_arcmin']<=270:
                mm=e.longitude('Moon',t)
                inv['quadrant_candidates']=[dict(quadrant=i+1,
                    argument=native_inverse(inv['abs_latitude_arcmin']*(1 if i<2 else -1),i),
                    node=circle(mm-native_inverse(inv['abs_latitude_arcmin']*(1 if i<2 else -1),i)))
                    for i in range(4)]
            row['duration_inverse']=inv
        selected.append(row)
        log('case_comparison',**row)
    # Two-eclipse native-only round trip, matching the IV.48 procedure.
    # Durations here are synthetic constant-chord times, not NASA data or
    # measured contacts. The pair is chosen among the modeled umbral overlaps.
    pair=[]
    for x in tracks:
        if x['body']!='LE' or x['models']['linear']['kind']=='none':continue
        t=x['day'];q=geometry(t,False,'linear')
        w=q['target']+q['cover']
        if abs(q['y'])>=w:continue
        speed=60*abs(e.speed('Moon',t)-e.speed('Sun',t))
        duration=2*1440*m.sqrt(w*w-q['y']*q['y'])/speed
        inverse=chord_inverse(w,speed,duration)
        u=circle(e.longitude('Moon',t)-q['node'])
        recon=native_inverse(m.copysign(inverse['abs_latitude_arcmin'],q['y']),quadrant(u))
        pair.append(dict(phase_ut=x['phase_ut'],day=t,latitude_arcmin=q['y'],duration_minutes=duration,
                         argument=u,inverse_argument=recon,native_node=q['node'],
                         inverse_node=circle(e.longitude('Moon',t)-recon)))
    assert len(pair)>=2
    a,b=pair[0],pair[-1]
    recovered_rate=delta(b['inverse_node']-a['inverse_node'])/(b['day']-a['day'])
    pair_check=dict(pair=[a,b],rate_deg_day=recovered_rate,
                    residual_deg_day=recovered_rate+360*c.NODE/c.DAYS,
                    recovered_yuga_revolutions=-recovered_rate*c.DAYS/360)
    log('two_eclipse_native_control',**pair_check)
    summary={k:dict(v) for k,v in summary.items()}
    refcases=[x for x in selected if 'reference_controls' in x]
    stage_counts={n:sum(x['expected']==x['reference_controls'][n]['kind'] for x in refcases)
                  for n in ('centre_only','centre_and_parallax','all_reference')}
    max_lat_change=max(abs(x['node_check']['latitude_linear']-x['node_check']['latitude_root'])*60 for x in tracks)
    # Check entire argument circle, independent from modern eclipse phases.
    max_lat_circle=max(abs(linear_beta(i/100)-arc(jya(c.INCL[1])*jya(i/100)/c.R))*60 for i in range(36001))
    max_parallax_outer_change=max(abs(x['models']['individual']['outer_gap']-x['models']['linear']['outer_gap']) for x in tracks)
    max_parallax_inner_change=max(abs(x['models']['individual']['inner_gap']-x['models']['linear']['inner_gap']) for x in tracks)
    result=dict(profile='ABH_ROOT unchanged; commentary candidates only',modes=MODES,summary=summary,
                node_count=c.NODE,node_period_days=c.DAYS/c.NODE,node_daily_deg=-360*c.NODE/c.DAYS,
                kali_node_deg=exact_node(0)[0],inclination_deg=c.INCL[1],
                max_node_closure_deg=max(abs(x['node_check']['node_closure_deg']) for x in tracks),
                max_argument_closure_deg=max(abs(x['node_check']['argument_closure_deg']) for x in tracks),
                max_latitude_change_arcmin=max_lat_change,max_latitude_change_circle_arcmin=max_lat_circle,
                max_separate_outer_change_arcmin=max_parallax_outer_change,
                max_separate_inner_change_arcmin=max_parallax_inner_change,
                two_eclipse_control=pair_check,
                inverse_controls=dict(count=len(controls),max_beta_closure_arcmin=max(controls),max_argument_closure_deg=control_latitude_max),
                phases=len(tracks),cases=selected,reference_cases=len(refcases),reference_stage_matches=stage_counts,
                rows=[dict(k=x['k'],body=x['body'],phase_ut=x['phase_ut'],expected=x['expected'],
                           node_check=x['node_check'],models={k:{v:q[v] for v in ('kind','outer_gap','inner_gap')} for k,q in x['models'].items()})
                      for x in tracks])
    log('summary',**{k:v for k,v in result.items() if k not in ('cases','rows')})
    return result


def read(p):return json.loads((ROOT/p).read_text())


if __name__=='__main__':
    with investigation('pata_viksepa',profile='ABH_ROOT and bounded commentary alternatives',
        verses=['1.4','1.5','1.8','4.2','4.3','4.33','4.34','4.38','4.41','4.42','4.43','4.48'],
        units='fractional Kali days; degrees; arcminutes; UT minutes',
        expected='independent phase reproduction; compare all 49 to NASA after native search; no fitting',
        sources=['Bhāskara I','Someśvara','Nīlakaṇṭha Somayājī','Parameśvara']) as log:
        print(json.dumps(run(read('validation/recent.json'),read('validation/drift.json'),
                             read('evidence/nasa_umbral_durations.json'),log),indent=2,allow_nan=False))
