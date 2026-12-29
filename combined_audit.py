"""Five-area audit with frozen ABH_ROOT; only attested operations in native profiles.

Reference vectors/catalogue are loaded only after all native classifications.
The first-karna pass is a convergence control, never a proposed predictor.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
import hashlib
import json
import math as m
from pathlib import Path
import canon as c
from aryabhatiya import Engine, arc, circle, delta, jya, track
import gola as g
from kali_transit import START, END, HALF, phase
from pata_audit import (ellipse_bounds, unit, sub, mul, linear_beta, exact_node,
                        minimize, native_inverse, chord_inverse, quadrant, kind_proxy)
from recent_eclipses import ut
from drift_audit import reference, snapshot, residuals, beta_steps, average
from diagnostics import investigation

ROOT=Path(__file__).parent
FREEZE=('canon.py','aryabhatiya.py','gola.py','native/canon.h','native/arya.c')
e=Engine()
MOON_RADIUS=Fraction(21600*10*10000,62832)
SUN_RADIUS=MOON_RADIUS*Fraction(c.MOON,c.SUN)
MODES=list(product(('direct','eccentric','eccentric_complement'),('refined','first_pass'),
                   ('inverse','linear'),('common','separate')))

def key(mode): return '/'.join(mode)
def accepted(mode): return mode[1]=='refined'
def read(p): return json.loads((ROOT/p).read_text())
def digest(): return {f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in FREEZE}

@lru_cache(maxsize=65536)
def karna_trace(body,t):
    i=0 if body=='Sun' else 1
    mean=track(body,t); u=c.APOGEE[0] if i==0 else track('MoonApsis',t)
    k=delta(mean-u); b=jya(k); a=jya(90-k)
    scale=c.MANDA[i][0]/360   # Sun and Moon: constant epicycles in I.10
    # III.17–21 Bhāskara: add signed offset to the koṭi; repeat until aviśeṣa.
    K=c.R; passes=[]
    for _ in range(48):
        ko=a+scale*K
        new=m.hypot(b,ko);passes.append(new)
        if abs(new-K)<1e-9:
            K=new;break
        K=new
    else: raise ArithmeticError('Bhāskara distance did not converge')
    assert abs(K-g.karna(k,c.MANDA[i]))<1e-8
    return dict(mean=mean,apsis=u,anomaly=k,bhuja=b,koti=a,scale=scale,
                refined=K,first_pass=passes[0],passes=passes,
                closure=K-m.hypot(b,a+scale*K))

def angle_from_triangle(p,K,complement=False):
    # Bhāskara III.21: R*bhuja/K, inverse jyā, restore quadrant.
    # The signed *corrected* koṭi is retained when the offset exceeds the old koṭi.
    # Never choose the original mean quadrant at that crossing (would jump).
    b=p['bhuja']; a=p['koti']+p['scale']*K
    if complement and abs(a)<abs(b):
        # Numerically equivalent koṭi inversion of the SAME triangle; not a
        # separate astronomical rule. Avoid ill-conditioning near 90 degrees.
        return circle(p['apsis']+m.copysign(90-arc(max(-c.R,min(c.R,c.R*a/K))),b))
    z=arc(max(-c.R,min(c.R,c.R*b/K)))
    return circle(p['apsis']+(z if a>=0 else 180-z))

@lru_cache(maxsize=65536)
def state(t,lonmode,kmode):
    s,mo=karna_trace('Sun',t),karna_trace('Moon',t)
    sun=e.longitude('Sun',t) if lonmode=='direct' else angle_from_triangle(s,s[kmode],lonmode=='eccentric_complement')
    moon=e.longitude('Moon',t) if lonmode=='direct' else angle_from_triangle(mo,mo[kmode],lonmode=='eccentric_complement')
    sd=float(SUN_RADIUS)*s[kmode]/c.R; md=float(MOON_RADIUS)*mo[kmode]/c.R
    length,shadow=g.shadow_cone(sd,md)
    return sun,moon,track('MoonNode',t),dict(
        sun_distance=sd,moon_distance=md,shadow_length=length,shadow_diameter=shadow,
        sun_radius=c.R*c.SUN_D/(2*sd),moon_radius=c.R*c.MOON_D/(2*md),
        umbra_radius=c.R*shadow/(2*md),sun_parallax=c.R*c.EARTH_D/(2*sd),
        moon_parallax=c.R*c.EARTH_D/(2*md))

class Profile:
    def __init__(self,mode):self.mode=mode
    def phase(self,t):
        s,mo,_,_=state(t,*self.mode[:2])
        return circle(mo-s)
    def speed(self,t,body):
        i=0 if body=='Sun' else 1
        return delta(state(t+.05,*self.mode[:2])[i]-state(t-.05,*self.mode[:2])[i])/.1

def geometry(t,solar,mode,place=None):
    S,M,N,d=state(t,*mode[:2])
    u=M-N
    beta=linear_beta(u) if mode[2]=='linear' else arc(jya(c.INCL[1])*jya(u)/c.R)
    x=60*delta(M-S-(0 if solar else 180));y=60*beta
    a,b=(d['sun_radius'],d['moon_radius']) if solar else (d['moon_radius'],d['umbra_radius'])
    sm,mm=d['sun_parallax'],d['moon_parallax']
    witness=None;alt=None
    dl=dn=0.
    if solar:
        si,co=g.sine,g.cosine
        sun=unit((co(S),si(S),0.))
        if mode[3]=='separate':
            A=sub(mul((-si(M),co(M),0.),mm),mul((-si(S),co(S),0.),sm))
            B=sub(mul((-co(M)*si(beta),-si(M)*si(beta),co(beta)),mm),(0.,0.,sm))
        else:
            A=mul((-si(S),co(S),0.),mm-sm);B=(0.,0.,mm-sm)
        if place is None:
            if mode[3]=='separate': low,high,alt,witness=ellipse_bounds((x,y),A,B,sun)
            else:low=high=max(0.,m.hypot(x,y)-(mm-sm))
        else:
            observer=g.observer_vector(t,*place)
            dl=sum(a*b for a,b in zip(A,observer))
            dn=sum(a*b for a,b in zip(B,observer))
            alt=g.altitude_sine(t,place,S)
            low=high=m.hypot(x-dl,y-dn)
    else:low=high=m.hypot(x,y)
    return dict(x=x,y=y,latitude=beta,arg=circle(u),node=N,target=a,cover=b,
                lambana=dl,nati=dn,altitude_sine=alt,outer_high=high-a-b,outer_low=low-a-b,
                inner_high=high-abs(a-b),inner_low=low-abs(a-b),
                witness=witness,centre=high,**d)

def classify(t,solar,mode,place=None):
    @lru_cache(None)
    def q(x):return geometry(x,solar,mode,place)
    outside,oo=minimize(lambda x:q(x)['outer_high'],t)
    inside,ii=minimize(lambda x:q(x)['inner_high'],t)
    separate=solar and mode[3]=='separate' and place is None
    lower,_=minimize(lambda x:q(x)['outer_low'],t) if separate else (outside,oo)
    innerlower,_=minimize(lambda x:q(x)['inner_low'],t) if separate else (inside,ii)
    w=q(ii)
    kind=('none' if lower>0 else 'uncertain' if outside>0 else
          ('total' if w['cover']>=w['target'] else 'annular') if inside<0 else
          'partial' if innerlower>0 else 'uncertain')
    return dict(kind=kind,outer_gap=outside,inner_gap=inside,outer_lower=lower,
                inner_lower=innerlower,outer_day=oo,inner_day=ii,at_outer=q(oo),at_inner=w,at_phase=q(t))

def local_iteration(t,mode,place):
    """IV.34, 38, 41–42: repeated signed lambana and contact half-chords.

    Phase iteration uses the actual relative longitude residual and local daily
    motion, exactly the three-rule relation; contacts update the chord at each
    candidate, with relative longitude anchored at phase. Diagnostic only.
    """
    p=Profile(mode)
    def s(x):return 60*(p.speed(x,'Moon')-p.speed(x,'Sun'))
    def q(x):return geometry(x,True,mode,place)
    def converge(kind,start,update):
        rows=[];x=start
        for _ in range(60):
            n=update(x)
            rows.append(dict(day=x,next=n,**{k:q(x)[k] for k in ('x','y','lambana','nati','target','cover','altitude_sine')}))
            if n is None:return dict(status='imaginary chord',steps=rows)
            if abs(n-x)<1e-9:return dict(status='converged',day=n,steps=rows)
            if abs(n-t)>.8:return dict(status='outside iteration window',steps=rows)
            x=n
        return dict(status='did not converge',steps=rows)
    mid=converge('middle',t,lambda x:x-(q(x)['x']-q(x)['lambana'])/s(x))
    result=dict(place=place,phase=mid,contacts={})
    if mid['status']!='converged':return result
    u=mid['day'];v=q(u)
    result['phase_residual_arcmin']=v['x']-v['lambana']
    result['middle_avanati_arcmin']=v['y']-v['nati']
    for name,sign,inner in (('first',-1,False),('last',1,False),('second',-1,True),('third',1,True)):
        def update(x):
            v=q(x); radius=abs(v['target']-v['cover']) if inner else v['target']+v['cover']
            # II.31 / IV.34: actual longitude correction, not a fitted time term.
            ch=g.half_duration(radius,v['y']-v['nati'],s(x))
            if ch is None:return None
            return x+(sign*ch*s(x)-(v['x']-v['lambana']))/s(x)
        row=converge(name,u,update)
        if row['status']=='converged':
            v=q(row['day'])
            row['gap_arcmin']=v['inner_high' if inner else 'outer_high']
            row['sun_above_horizon']=v['altitude_sine']>0
        result['contacts'][name]=row
    return result

def dawn(day):
    # III.25 commentary: bhujāntara = Sun equation / 360 of a day.
    # This is a conversion between mean and true sunrise, not a new Kali reset.
    t=float(day)
    for i in range(20):
        n=day+delta(e.longitude('Sun',t)-track('Sun',t))/360
        if abs(n-t)<1e-9:t=n;break
        t=n
    # g.observer_vector uses time % 1, so signed t just before day zero is valid.
    actual=g.root(lambda t:g.altitude_sine(t,(0,c.LANKA_EAST),e.longitude('Sun',t)),day-.08,day+.08)
    return dict(day=day,bhujantara_clock_day=t,offset_minutes=(t-day)*1440,
                altitude_sine=g.altitude_sine(t,(0,c.LANKA_EAST),e.longitude('Sun',t)),
                spherical_sunrise_day=actual,spherical_offset_minutes=(actual-day)*1440,
                difference_minutes=(actual-t)*1440,iterations=i+1)

def mean_abs(v):return sum(map(abs,v))/len(v)
def rms(v):return m.sqrt(sum(x*x for x in v)/len(v))
def summarize_epoch(rows):
    return dict(count=len(rows),node_sun=average([r['node_sun'] for r in rows]),
                moon_sun=average([r['moon_sun'] for r in rows]),
                beta_rms_arcmin=rms([r['beta_error_arcmin'] for r in rows]),
                beta_after_phase_rms_arcmin=rms([r['after_phase_error'] for r in rows]),
                beta_after_node_rms_arcmin=rms([r['after_node_error'] for r in rows]),
                node_contrib_mean_abs_arcmin=mean_abs([r['node_increment'] for r in rows]),
                phase_contrib_mean_abs_arcmin=mean_abs([r['phase_increment'] for r in rows]),
                inclination_contrib_mean_abs_arcmin=mean_abs([r['inclination_increment'] for r in rows]),
                max_latitude_closure_arcmin=max(abs(r['closure']) for r in rows),
                distance_ratio_min=min(r['native_ratio'] for r in rows),
                distance_ratio_max=max(r['native_ratio'] for r in rows),
                reference_ratio_min=min(r['reference_ratio'] for r in rows),
                reference_ratio_max=max(r['reference_ratio'] for r in rows),
                sun_karna_max_change=max(abs(r['sun_karna_first_delta']) for r in rows),
                moon_karna_max_change=max(abs(r['moon_karna_first_delta']) for r in rows))

def inverse_contact(t,log):
    """Synthetic contact times from the frozen direct model, not observed data."""
    z=g.eclipse(e,t,False,None)
    if not z:return None
    contacts={v['contact']:v['ahargana'] for v in z['contacts']}
    result=dict(phase_day=t,phase_ut=ut(t),native_node=track('MoonNode',t),clocks=[])
    for middle in (t,contacts['maximum']):
        v=geometry(middle,False,('direct','refined','linear','common'))
        speed=60*abs(e.speed('Moon',middle)-e.speed('Sun',middle))
        halves=[(middle-contacts['first'])*1440,(contacts['last']-middle)*1440]
        odd=halves[0]>halves[1]
        actual=quadrant(v['arg']);selected=(0 if odd else 1)+(2 if v['y']<0 else 0)
        inv=[]
        for h in halves:
            row=chord_inverse(v['target']+v['cover'],speed,2*h)
            if row['abs_latitude_arcmin'] is not None and row['abs_latitude_arcmin']<=270:
                node=circle(e.longitude('Moon',middle)-native_inverse(row['abs_latitude_arcmin'],selected))
                row.update(node=node,node_error_deg=delta(node-track('MoonNode',middle)))
            inv.append(row)
        result['clocks'].append(dict(middle_ut=ut(middle),half_durations=halves,actual_quadrant=actual+1,
                             inferred_quadrant=selected+1,latitude_arcmin=v['y'],inverses=inv))
    log('inverse_native_contacts',**result)
    return result

def noon_check(t):
    # IV.48 alternative: difference of measured lunar meridian declination
    # and ecliptic declination. Synthetic jyā rotation as already used by gola.
    M=e.longitude('Moon',t);B=linear_beta(M-track('MoonNode',t))
    si,co=g.sine,g.cosine
    dec0=arc(c.R*si(M)*si(c.OBLIQUITY))
    dec=arc(c.R*(si(M)*co(B)*si(c.OBLIQUITY)+si(B)*co(c.OBLIQUITY)))
    inferred=60*(dec-dec0)
    return dict(day=t,latitude_arcmin=60*B,meridian_difference_arcmin=inferred,
                discrepancy_arcmin=inferred-60*B)

def run(log):
    frozen=digest()
    # Native stage only: no catalogue/reference data read.
    native={};profiles={}
    for mode in MODES:
        p=Profile(mode); rows=[]
        for k in range(int(START/HALF)-1,int(END/HALF)+2):
            t=phase(p,k)
            if not START<=t<END:continue
            result=classify(t,k%2==0,mode)
            residual=delta(p.phase(t)-180*(k%2))
            if accepted(mode) and abs(residual)>1e-5:raise ArithmeticError(('Phase root',key(mode),k,residual))
            row=dict(k=k,body='SE' if k%2==0 else 'LE',day=t,phase_ut=ut(t),phase_residual_deg=residual,**result)
            rows.append(row)
            log('native_profile_phase',mode=key(mode),**row)
        assert len(rows)==49
        native[key(mode)]=rows
        profiles[key(mode)]=dict(accepted=accepted(mode),description='source rule' if accepted(mode) else 'unrefined karṇa control')
        log('native_profile_complete',mode=key(mode),count=len(rows),accepted=accepted(mode))
    baseline=native[key(MODES[0])]
    # Convert a native sunlit projection witness to a geographic site, using
    # the same inverse rotation as recent_eclipses.witness. Do not use NASA
    # observing sites: site selection is an independent native operation.
    local=[]
    for mode in MODES:
        if not accepted(mode):continue
        companion=(*mode[:3],'separate')
        for v in native[key(mode)]:
            if v['body']!='SE' or v['kind']=='none':continue
            q=next(x for x in native[key(companion)] if x['k']==v['k'])
            inside=q['kind'] in ('annular','total')
            t=q['inner_day' if inside else 'outer_day']
            witness=q['at_inner' if inside else 'at_outer']['witness']
            S=state(t,*mode[:2])[0];sun=unit((g.cosine(S),g.sine(S),0.))
            # Nudge limb witnesses into daylight while retaining overlap.
            found=None
            for f in (0.,.0001,.001,.01,.05,.1,.2,.4):
                w=unit(tuple((1-f)*a+f*b for a,b in zip(witness,sun)))
                x,y,z=w;ob=m.radians(c.OBLIQUITY)
                lat=m.degrees(m.asin(max(-1.,min(1.,y*m.sin(ob)+z*m.cos(ob)))))
                east=delta(m.degrees(m.atan2(y*m.cos(ob)-z*m.sin(ob),x))-track('Sun',t)-360*(t%1)+90+c.LANKA_EAST)
                qsite=geometry(t,True,mode,(lat,east))
                if qsite['altitude_sine']>0 and qsite['inner_high' if inside else 'outer_high']<0:
                    found=(lat,east);break
            if found is None:
                raise ArithmeticError(('No geographic witness',key(mode),v['k']))
            it=local_iteration(v['day'],mode,found)
            local_screen=classify(v['day'],True,mode,found)
            record=dict(k=v['k'],mode=key(mode),phase_ut=v['phase_ut'],native_site=found,
                        witness_day=t,witness_altitude_sine=qsite['altitude_sine'],
                        witness_outer_gap=qsite['outer_high'],witness_inner_gap=qsite['inner_high'],
                        witness_covered_fraction=min(1,qsite['cover']/qsite['target'],-qsite['outer_high']/(2*qsite['target'])),
                        witness_kind=q['kind'],direct_contact_screen=local_screen['kind'],
                        direct_outer_gap=local_screen['outer_gap'],**it)
            local.append(record);log('local_lambana_iteration',**record)
    inverses=[x for row in baseline if row['body']=='LE' and row['kind']!='none'
              if (x:=inverse_contact(row['day'],log)) is not None]
    # Source noon-shadow alternative checked on native synthetic declinations.
    noon=[noon_check(x['day']) for x in baseline]
    for row in noon:log('meridian_inverse',**row)
    dawns=[dawn(x) for x in (0, int(START), int(END))]
    for row in dawns:log('true_sunrise_clock',**row)
    # Now read DE441 and NASA comparator data; never reclassify native profiles
    # with reference angles or dates. Separate from the predictive loop above.
    recent=read('validation/recent.json')
    prior=read('validation/pata.json')
    external={x['k']:x for x in recent['rows']}
    baseline_by_k={x['k']:x for x in baseline}
    cases=[]
    for name,rows in native.items():
        counts=Counter()
        for row in rows:
            r=external[row['k']];expected=r['nasa']['kind'] if r['nasa'] else 'none'
            k=row['kind']
            counts['uncertain' if k=='uncertain' else 'match' if k==expected else
                   'miss' if k=='none' else 'extra' if expected=='none' else 'type']+=1
        profiles[name]['counts']={s:counts[s] for s in ('match','miss','extra','type','uncertain')}
        profiles[name]['max_phase_residual_deg']=max(abs(x['phase_residual_deg']) for x in rows)
        profiles[name]['max_phase_shift_min']=max(abs(x['day']-baseline_by_k[x['k']]['day'])*1440 for x in rows)
        log('profile_validation',mode=name,**profiles[name])
    for r in recent['rows']:
        expected=r['nasa']['kind'] if r['nasa'] else 'none'
        if r['status']=='neither':continue
        models={name:next(x for x in rows if x['k']==r['k']) for name,rows in native.items()}
        a=[v for n,v in models.items() if profiles[n]['accepted']]
        compact={n:{k:v[k] for k in ('kind','phase_ut','outer_gap','inner_gap','outer_lower','inner_lower')} for n,v in models.items()}
        case=dict(k=r['k'],id=r['nasa']['id'] if r['nasa'] else 'extra-'+r['phase_ut'][:10],
                  date=(r['nasa']['maximum_ut'] if r['nasa'] else r['phase_ut'])[:10],
                  expected=expected,body=r['body'],native=r['kind'] or 'none',profiles=compact,
                  accepted_types=sorted(set(v['kind'] for v in a)),
                  exterior_range=[min(v['outer_lower'] for v in a),max(v['outer_gap'] for v in a)],
                  interior_range=[min(v['inner_lower'] for v in a),max(v['inner_gap'] for v in a)])
        cases.append(case);log('case_envelope',**case)
    ev=read('evidence/de441_drift.json')
    sample={}
    for row in ev['rows']:
        jd=row[0];t=jd-c.EPOCH_UT
        a=snapshot(e,jd);b=reference(row);d=residuals(a,b);q=beta_steps(a,b)
        sm,mm=karna_trace('Sun',t),karna_trace('Moon',t)
        S,M,N,geo=state(t,'direct','refined')
        xx=state(t,'eccentric','refined');xc=state(t,'eccentric_complement','refined')
        node,retro=exact_node(t)
        # Independent revolution arithmetic vs wrapped engine, no fit.
        f=Fraction(t)*(Fraction(-c.NODE-c.SUN,c.DAYS))+Fraction(1,2)
        node_rel=float((360*f)%360)
        obj=dict(jd=jd,day=t,node_sun=d['node_sun'],moon_sun=d['moon_sun'],
                 beta_error_arcmin=60*d['beta'],after_phase_error=q['values_min'][1]-60*b['moon_beta'],
                 after_node_error=q['values_min'][2]-60*b['moon_beta'],
                 phase_increment=q['increments_min'][0],node_increment=q['increments_min'][1],
                 inclination_increment=q['increments_min'][3],closure=q['closure_min'],
                 native_ratio=geo['sun_distance']/geo['moon_distance'],
                 reference_ratio=b['sun_dist']/b['moon_dist'],
                 sun_karna_first_delta=sm['first_pass']-sm['refined'],
                 moon_karna_first_delta=mm['first_pass']-mm['refined'],
                 sun_karna_closure=sm['closure'],moon_karna_closure=mm['closure'],
                 sun_eccentric_change=delta(xx[0]-S),moon_eccentric_change=delta(xx[1]-M),
                 sun_complement_change=delta(xc[0]-S),moon_complement_change=delta(xc[1]-M),
                 node_exact_error=delta(node-N),node_sun_exact_error=delta(node_rel-delta(N-track('Sun',t))),
                 shadow_closure=geo['shadow_diameter']-(c.EARTH_D-(c.SUN_D-c.EARTH_D)*geo['moon_distance']/geo['sun_distance']))
        sample[round(jd,8)]=obj;log('epoch_five_components',**obj)
    windows=[]
    for year,start in ev['anchors']:
        obj=dict(year=year,**summarize_epoch([sample[round(start+i*ev['spacing_days'],8)] for i in range(ev['samples_per_anchor'])]))
        windows.append(obj);log('epoch_window',**obj)
    # Previous reference-duration inverse candidates: the frozen rate allows
    # only a single common nodal offset at every epoch. Compare candidates,
    # never insert them or change the rate. Three finite cases; one impossible.
    constraints=[]
    for x in prior['cases']:
        v=x.get('duration_inverse')
        if not v:continue
        choices=[dict(quadrant=p['quadrant'],offset_deg=delta(p['node']-v['native_node']))
                 for p in v.get('quadrant_candidates',[])]
        constraints.append(dict(id=x['id'],date=x['date'],radicand=v['radicand'],choices=choices))
    finite=[x for x in constraints if x['choices']]
    pairs=[]
    for i,a in enumerate(finite):
        for b in finite[i+1:]:
            vals=[abs(delta(x['offset_deg']-y['offset_deg'])) for x in a['choices'] for y in b['choices']]
            pairs.append(dict(a=a['id'],b=b['id'],min_offset_separation_deg=min(vals),combinations=len(vals)))
    triple=[max(abs(delta(x['offset_deg']-y['offset_deg'])),abs(delta(x['offset_deg']-z['offset_deg'])),
                abs(delta(y['offset_deg']-z['offset_deg']))) for x,y,z in product(*(p['choices'] for p in finite))]
    inverse_reference=dict(constraints=constraints,pairs=pairs,triple_combinations=len(triple),
                           min_triple_offset_spread_deg=min(triple))
    log('inverse_reference_constraints',**inverse_reference)
    assert frozen==digest()
    error_max={k:max(abs(r[k]) for r in sample.values()) for k in ('node_exact_error','node_sun_exact_error','sun_karna_closure','moon_karna_closure','shadow_closure','sun_eccentric_change','moon_eccentric_change','sun_complement_change','moon_complement_change')}
    accepted_names=[n for n in profiles if profiles[n]['accepted']]
    summary=dict(profiles=profiles,phases=len(baseline),native_profiles=len(profiles),
                 source_profiles=len(accepted_names),classifications=len(profiles)*len(baseline),
                 any_perfect=any(profiles[n]['counts']['match']==49 for n in accepted_names),
                 best_native_matches=max(profiles[n]['counts']['match'] for n in accepted_names),
                 cases=cases,windows=windows,reference_samples=len(sample),error_max=error_max,
                 first_epoch=sample[round(c.EPOCH_UT,8)],endpoint=sample[round(ev['today'],8)],
                 native_mean_distances=[float(SUN_RADIUS),float(MOON_RADIUS)],dawns=dawns,
                 local_count=len(local),local=[{k:v for k,v in q.items() if k not in ('phase','contacts')}|
                    dict(phase_status=q['phase']['status'],phase_steps=len(q['phase']['steps']),
                         phase_residual_arcmin=q.get('phase_residual_arcmin'),
                         middle_avanati_arcmin=q.get('middle_avanati_arcmin'),
                         contacts={k:{z:w for z,w in v.items() if z!='steps'}|dict(iterations=len(v['steps'])) for k,v in q['contacts'].items()})
                    for q in local],native_inverse=inverses,reference_inverse=inverse_reference,
                 noon_inverse=dict(samples=len(noon),max_deviation_arcmin=max(abs(r['discrepancy_arcmin']) for r in noon),
                    rms_arcmin=rms([r['discrepancy_arcmin'] for r in noon])),
                 freeze=frozen,rows=[dict(k=r['k'],phase_ut=r['phase_ut'],expected=external[r['k']]['nasa']['kind'] if external[r['k']]['nasa'] else 'none',
                          profiles={k:next(x['kind'] for x in vals if x['k']==r['k']) for k,vals in native.items()}) for r in baseline])
    log('complete_five_areas',profiles=profiles,error_max=error_max,reference_inverse=inverse_reference,
        cases=cases,local_count=len(local),best_native_matches=summary['best_native_matches'])
    return summary

if __name__=='__main__':
    with investigation('combined_five_area',profile='ABH_ROOT, constants and all kernels frozen',
        verses=['1.3','1.4','1.5','1.6','1.7','1.8','1.9','1.10','2.10','2.31','3.17','3.18','3.19','3.21','3.25',
                '4.2','4.3','4.33','4.34','4.38','4.39','4.40','4.41','4.42','4.47','4.48'],
        units='Kali fractional civil days; yojanas; degrees and arcminutes; UT; reference vectors only for comparison',
        expected='exhaust finite source profiles, classify before catalogue join, preserve all residuals') as log:
        print(json.dumps(run(log),indent=2,allow_nan=False))
