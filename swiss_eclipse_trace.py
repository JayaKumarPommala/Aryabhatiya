"""Independent diagnostic branch of the sealed Swiss/Kali experiment.

No changes to native constants, native engine, old overlay, or 2027 forecasts.
Solar surface restriction corrects only the research cone extension. Mean-element
initialization is a separately labelled historical-only experimental profile.
Swiss substitutions are diagnostic counterfactuals, never predictions.
"""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import json
import math as m
import ctypes as ct
import canon as c
from aryabhatiya import calendar_jd, circle, delta, track, _equation
from gola import minimum, root
from diagnostics import investigation
from drift_audit import unit, cross, dot, scale, sub, norm
from swiss_full_scale import (Swiss, Clock, BASE, ORBITAL, H, T0, T1, REL,
    hash_file, seal, jdut, avg, frozen, train_models, residual)
from intersection_audit import cone_geometry, kind, beta_from_arg, RE, RS, RM
from lunar_seasonal_audit import context, SEASONS
from evidence.fetch_drift_split import schedules
from kali_drift_forecast import error_metrics

OLD=BASE/'validation/swiss_full_scale.json'
PROFILE='historical_overlay'
RADIANS=m.pi/180
# Modern dimensions for the isolated reference counterfactual ONLY, km.
REFERENCE_RADII=(6378.137,695700.,1737.4)

def arc_minimum(rows, center, half):
    """Minimum of max affine trig functions on a closed arc, with witness.
    At a minimum, either one function is stationary, at least two intersect,
    or the point lies on an endpoint. Enumerate all rather than sample angles.
    Each row means A*cos(theta)+B*sin(theta)+C <= 0.
    """
    candidates=[center-half,center+half]
    def add(x):
        x=center+(x-center+m.pi)%(2*m.pi)-m.pi
        if abs(x-center)<=half+1e-12:candidates.append(x)
    for i,(a,b,z) in enumerate(rows):
        t=m.atan2(b,a)
        add(t);add(t+m.pi)
        for d,e,f in rows[:i]:
            A,B,C=a-d,b-e,z-f
            r=m.hypot(A,B)
            if r and abs(C)<=r:
                h=m.acos(max(-1,min(1,-C/r)))
                t=m.atan2(B,A)
                add(t+h);add(t-h)
    def value(t):return max(a*m.cos(t)+b*m.sin(t)+z for a,b,z in rows)
    v,t=min((value(t),t) for t in candidates)
    return v,t

def solar_surface(g,re=RE,rs=RS,rm=RM):
    """Sun-facing meridian of a spherical target, not a named observer.
    Same centre-plane straight cone as intersection_audit; remove far-side
    intersections. Sun-centre above horizon is a geometric approximation.
    """
    x,h,d=g['axis_x'],g['axis_offset'],g['sun_moon_distance']
    k=(rs-rm)/d;kp=(rs+rm)/d;L=rm/k
    center=m.atan2(-h,-(x+d))
    half=m.acos(re/m.hypot(x+d,h))
    rows={
        'penumbra':[(-re,0,-x),(-kp*re,re,h-rm-kp*x),(-kp*re,-re,-h-rm-kp*x)],
        'umbra':[(-re,0,-x),(re,0,x-L),(k*re,re,h-rm+k*x),(k*re,-re,-h-rm+k*x)],
        'antumbra':[(-re,0,L-x),(-k*re,re,h+rm-k*x),(-k*re,-re,-h+rm-k*x)]}
    gaps={};witness={}
    for n,rr in rows.items():
        v,t=arc_minimum(rr,center,half)
        gaps[n]=v;xp=x+re*m.cos(t);yp=h+re*m.sin(t)
        witness[n]=dict(x=xp,y=yp,angle_deg=m.degrees(t),
            sun_facing_dot=-(x+d)*m.cos(t)-h*m.sin(t)-re)
    return dict(g,gaps=gaps,witness=witness)

def geometry(s,mo,elong,beta,solar,radii=None,surface=True):
    if radii is None:
        g=cone_geometry(s,mo,elong,beta,solar)
        return solar_surface(g) if solar and surface else g
    # Reference-only independently scaled geometry; modern lengths in km.
    re,rs,rm=radii
    from intersection_audit import cone_distance
    el,be=map(m.radians,(elong,beta));xm=mo*m.cos(be)*m.cos(el)
    h0=mo*m.hypot(m.cos(be)*m.sin(el),m.sin(be))
    if solar:
        d=m.hypot(s-xm,h0)
        g=dict(axis_x=(s*xm-mo*mo)/d,axis_offset=s*h0/d,sun_moon_distance=d)
        return solar_surface(g,re,rs,rm)
    x=-xm;h=h0;k=(rs-re)/s;w=re-k*x
    return dict(axis_x=x,axis_offset=h,apex=re/k,signed_umbra_radius=w,
        gaps=dict(outer=cone_distance(x,h,re,k,'umbra')-rm,
                  inner=rm-min(x,(w-h)/m.sqrt(1+k*k))))

def label(g,solar):
    s=kind(g,solar)
    return 'hybrid' if s=='both' else s

def native_geometry(clock,j,solar,surface=True):
    g=clock.geometry(j,PROFILE,solar)
    return solar_surface(g) if solar and surface else g

def extrema(f,j,solar,details=None):
    """Bound each minimum with a grid, including both sides of the apex."""
    names=tuple(f(j)['gaps']);grid=[j-.5+i/48 for i in range(49)]
    vals=[f(t)['gaps'] for t in grid];out={}
    for n in names:
        g=lambda t:f(t)['gaps'][n]
        candidates=[(vals[0][n],grid[0]),(vals[-1][n],grid[-1])]
        for i in range(1,len(grid)-1):
            if vals[i][n]<=min(vals[i-1][n],vals[i+1][n]):
                if vals[i][n]==vals[i-1][n]==vals[i+1][n]:continue
                t=minimum(g,grid[i-1],grid[i+1]);candidates.append((g(t),t))
        v,t=min(candidates)
        ingress=egress=None
        if v<0 and g(grid[0])>0 and g(grid[-1])>0:
            ingress=root(g,grid[0],t);egress=root(g,t,grid[-1])
        a=dict(gap=v,ut=jdut(t),ingress=jdut(ingress) if ingress is not None else None,
               egress=jdut(egress) if egress is not None else None,
               duration_min=(egress-ingress)*1440 if ingress is not None else None)
        if details:
            a.update(minimum=details(t),ingress_trace=details(ingress) if ingress is not None else None,
                     egress_trace=details(egress) if egress is not None else None)
        out[n]=a
    return dict(type=label({n:a['gap'] for n,a in out.items()},solar),minima=out)

def mean_elements(swiss,j):
    # The mean points are projected into exactly the same instantaneous
    # orbital plane as the old osculating elements, not mixed with tropical
    # ecliptic-of-date coordinates.
    mo=swiss.calc(j,1);earth=swiss.calc(j,14,True)
    emb=[a+b/(1+81.30056907419062) for a,b in zip(earth,mo)]
    h=unit(cross(emb[:3],emb[3:]))
    xx=unit(sub((1,0,0),scale(h,h[0])));yy=cross(h,xx)
    return {k:circle(m.degrees(m.atan2(dot(v,yy),dot(v,xx)))) for k,obj in
        [('MoonNode',10),('MoonApsis',12)] for v in [swiss.calc(j,obj)[:3]]}

def reference_directions(swiss,j):
    s=swiss.calc(j,0)[:3];mo=swiss.calc(j,1)[:3]
    # Exact angle between true geometric vectors, independent of longitude
    # origin and of the very small solar ecliptic latitude.
    el=m.degrees(m.atan2(norm(cross(s,mo)),dot(s,mo)))
    return norm(s),norm(mo),el

def native_trace(clock,t,solar,with_surface=True):
    a=clock.snapshot(t,PROFILE);tr,rot,r=clock.state(t,PROFILE,True)
    g=native_geometry(clock,t,solar,with_surface)
    return dict(jd=t,context=a['context'],rotation=rot,tracks=a['tracks'],
        source_sun_moon=a['source_sun_moon'],sun=r['Sun'][:3],moon=r['Moon'][:3],
        sun_distance=a['sun_distance'],moon_distance=a['moon_distance'],
        geometry=g)

def fit_mean_clock(swiss,d,log):
    ref0=d['epoch_reference'];means0=mean_elements(swiss,c.EPOCH_UT)
    seed=dict(d['seed'],**{k:circle(v+d['rotation']) for k,v in means0.items()})
    clock=Clock(seed,d['rotation']);hist=[]
    # Reuse frozen training observations for all other elements. Only the
    # node and apsis targets are redefined; no holdout data enters the fit.
    for old,(year,anchor) in zip(d['historical'],schedules()[0]):
        assert old['year']==year and year<=1900
        rs=[]
        for i in range(16):
            t=anchor+i*24;b=swiss.state(t);b['tracks'].update(mean_elements(swiss,t))
            a=clock.snapshot(t,'swiss_seed');r=residual(a,b)
            log('historical_mean_elements',year=year,jd=t,source=a,reference=b,residual=r)
            rs.append(r)
        w=dict(old,residual=dict(old['residual'],**{k:avg([r[k] for r in rs]) for k in means0}))
        hist.append(w)
    clock.models=train_models(hist)
    log('mean_models_sealed',seed=seed,models=clock.models,cutoff=1900,seal=seal(clock.models))
    return clock,means0

def phase_root(clock,j,target,profile=PROFILE):
    return root(lambda t:clock.phase(t,profile,target),j-2,j+2)

def epoch_audit(swiss,d,old,mean,means0,log):
    j=c.EPOCH_UT
    tr,rot,r=old.state(j,'swiss_seed',True)
    ref=d['epoch_reference']
    # Same rotation applied to every longitude: no spurious phase or node
    # displacement; apsis must rotate with the coordinate origin too.
    invariants={name:delta(delta(a-b)-delta((a-rot)-(b-rot))) for name,a,b in [
        ('phase',r['Moon'][0],r['Sun'][0]),('node_argument',r['Moon'][0],tr['MoonNode']),
        ('solar_manda_argument',tr['Sun'],c.APOGEE[0]),('lunar_manda_argument',tr['Moon'],tr['MoonApsis'])]}
    assert max(map(abs,invariants.values()))<1e-10
    # Invert native mean-to-true equation once at the epoch, not a changed
    # revolution rate. This is a diagnostic of what seed means physically.
    targets={k:circle(ref['bodies'][k][0]+rot) for k in ('Sun','Moon')}
    inverses={}
    for i,k in enumerate(('Sun','Moon')):
        u=c.APOGEE[0] if i==0 else tr['MoonApsis'];v=targets[k]
        p=root(lambda z:delta(z+_equation(z-u,c.MANDA[i],False)-v),v-15,v+15)
        inverses[k]=dict(source_mean=tr[k],inverted_mean=circle(p),difference=delta(p-tr[k]))
    result=dict(jd_ut=j,epoch_ut='JD '+str(j)+' UT (astronomical BCE year)',rotation=rot,frame_invariance_deg=invariants,
        delta_t_seconds={str(y):swiss.lib.swe_deltat_ex(t,2,ct.create_string_buffer(512))*86400 for y,t in
            [('Kali',j),('1900',calendar_jd('1900-01-01')),('2000',T0),('2026',calendar_jd('2026-12-31'))]},
        osculating_epoch={k:ref['tracks'][k] for k in means0},mean_epoch=means0,
        mean_seed=mean.seed,old_seed=old.seed,true_phase_inversion=inverses,
        true_epoch_errors=d['epoch_errors']['swiss_seed'],
        source_sun_moon=[r['Sun'][3],r['Moon'][3]])
    log('epoch_frame_clock_mandocca',**result)
    return result

def run(swiss,log):
    d=json.loads(OLD.read_text());before=frozen();oldhash=hash_file(OLD)
    predictions_hash=seal([d['future_phases'],d['future_daily']])
    assert before==d['frozen']
    assert swiss.files==d['ephe']['files']
    old=Clock(d['seed'],d['rotation'],d['models'])
    mean,means0=fit_mean_clock(swiss,d,log)
    init=epoch_audit(swiss,d,old,mean,means0,log)
    # Candidate phase timing and geometry are calculated before looking up
    # the validation labels. The previous result remains untouched.
    candidates=[]
    for r in d['phase_rows']:
        k=r['k'];solar=r['phase']=='new';target=0 if solar else 180
        j=phase_root(old,c.EPOCH_UT+k*H,target)
        q=phase_root(mean,c.EPOCH_UT+k*H,target)
        assert abs(j-calendar_jd(r['profiles'][PROFILE]['ut']))*86400<1.1
        def solution(clock,t):
            f=lru_cache(None)(lambda u:native_geometry(clock,u,solar))
            result=extrema(f,t,solar,lambda u:native_trace(clock,u,solar))
            return dict(ut=jdut(t),jd=t,trace=native_trace(clock,t,solar),**result)
        a=solution(old,j);b=solution(mean,q)
        log('predicted_surface_and_mean',k=k,phase=r['phase'],surface=a,mean=b)
        candidates.append((a,b))
    log('candidate_holdout_seal',sha256=seal(candidates),n=len(candidates),training_end=1900)
    rows=[];cases=[];groups=defaultdict(Counter);contact=defaultdict(lambda:defaultdict(list))
    for r,(a,b) in zip(d['phase_rows'],candidates):
        solar=r['phase']=='new';target=0 if solar else 180
        j=root(lambda t:swiss.phase(t,target),c.EPOCH_UT+r['k']*H-4,c.EPOCH_UT+r['k']*H+4)
        assert T0<=j<T1
        ref=r['reference_type'];expected='none' if ref=='penumbral' else ref
        legacy=r['profiles'][PROFILE]['type']
        # Common-time comparison, not using modern observations to set any
        # predicted node, phase, or latitude. Reference counterfactuals below
        # are explicitly never part of the engine or its forecasts.
        z=swiss.state(j);mn=mean_elements(swiss,j)
        n=old.snapshot(j,PROFILE);nn=mean.snapshot(j,PROFILE)
        ml=z['bodies']['Moon'][0];sl=z['bodies']['Sun'][0];beta=z['bodies']['Moon'][1]
        node=n['tracks']['MoonNode'];aps=n['tracks']['MoonApsis']
        source_beta=n['bodies']['Moon'][1]
        u=delta(ml-node);v=delta(ml-z['tracks']['MoonNode'])
        meanv=delta(ml-mn['MoonNode'])
        rr=dict(phase_residual_deg=delta(n['bodies']['Moon'][0]-n['bodies']['Sun'][0]-target),
            source_latitude=source_beta,swiss_latitude=beta,
            fixed_inclination_at_reference_longitude=beta_from_arg(u,'inverse'),
            fixed_inclination_at_reference_osculating_node=beta_from_arg(v,'inverse'),
            fixed_inclination_at_reference_mean_node=beta_from_arg(meanv,'inverse'),
            node_error_deg=delta(node-z['tracks']['MoonNode']),
            mean_node_error_deg=delta(nn['tracks']['MoonNode']-mn['MoonNode']),
            lunar_apsis_error_deg=delta(aps-z['tracks']['MoonApsis']),
            mean_lunar_apsis_error_deg=delta(nn['tracks']['MoonApsis']-mn['MoonApsis']),
            solar_apsis_error_deg=delta(n['solar_apsis']-z['solar_apsis']),
            sun_error_deg=delta(n['bodies']['Sun'][0]-sl),
            moon_error_deg=delta(n['bodies']['Moon'][0]-ml),
            reference_inclination=z['moon_incl'],
            native_distance_earth_radii=[n['sun_distance']/RE,n['moon_distance']/RE],
            reference_distance_earth_radii=[z['sun_distance_km']/REFERENCE_RADII[0],z['moon_distance_km']/REFERENCE_RADII[0]],
            native_sun_moon_angular_radii_deg=[m.degrees(m.asin(RS/n['sun_distance'])),m.degrees(m.asin(RM/n['moon_distance']))],
            reference_sun_moon_angular_radii_deg=[m.degrees(m.asin(REFERENCE_RADII[1]/z['sun_distance_km'])),m.degrees(m.asin(REFERENCE_RADII[2]/z['moon_distance_km']))])
        row=dict(k=r['k'],phase=r['phase'],reference_ut=r['reference_ut'],reference=ref,expected=expected,
            legacy=legacy,surface=a['type'],mean=b['type'],rtu=r['rtu'],ayana=r['ayana'],
            legacy_error_min=r['profiles'][PROFILE]['error_min'],surface_error_min=(a['jd']-j)*1440,
            mean_error_min=(b['jd']-j)*1440,residual=rr)
        # Recover reference contact times from the existing sealed paired
        # residuals (no new reference searches beyond the validation cutoff).
        prior=r['profiles'][PROFILE];old_contact=prior.get('contact_error')
        if old_contact:
            edge='penumbra' if solar else 'outer'
            for name,q in [('surface',a),('mean',b)]:
                w=q['minima'][edge]
                if w['ingress'] is not None:
                    for key in ('ingress','egress'):
                        contact[name+'_'+r['phase']][key].append(
                            (calendar_jd(w[key])-calendar_jd(prior[key]))*1440+old_contact[key+'_min'])
                    contact[name+'_'+r['phase']]['duration'].append(w['duration_min']-prior['duration_min']+old_contact['duration_min'])
        if legacy!=expected or a['type']!=expected or b['type']!=expected:
            @lru_cache(None)
            def dirs(t):return reference_directions(swiss,t)
            def direction_only(t):
                s,mo,el=dirs(t);n=old.snapshot(t,PROFILE)
                return geometry(n['sun_distance'],n['moon_distance'],el,0,solar)
            def physical(t):
                s,mo,el=dirs(t);return geometry(s,mo,el,0,solar,REFERENCE_RADII)
            cf=extrema(lru_cache(None)(direction_only),j,solar)
            pf=extrema(lru_cache(None)(physical),j,solar)
            row.update(direction_only=cf['type'],reference_geometry=pf['type'],
                surface_minima={k:{x:v[x] for x in ('gap','ut','ingress','egress','duration_min')} for k,v in a['minima'].items()},
                mean_minima={k:{x:v[x] for x in ('gap','ut','ingress','egress','duration_min')} for k,v in b['minima'].items()},
                direction_minima=cf['minima'],reference_minima=pf['minima'])
            row['whole_sphere_minima']=extrema(lru_cache(None)(lambda t:native_geometry(old,t,solar,False)),a['jd'],solar)['minima']
            if not solar and pf['type']!=expected and expected!='none':
                # Ask the pinned Swiss reference implementation at the
                # simplified cone minimum; it includes atmospheric expansion
                # and apparent positions (swecl.c lun_eclipse_how).
                t=calendar_jd(pf['minima']['inner']['ut'])
                f=swiss.lib.swe_lun_eclipse_how
                f.argtypes=[ct.c_double,ct.c_int32,ct.POINTER(ct.c_double),ct.POINTER(ct.c_double),ct.c_char_p]
                f.restype=ct.c_int32
                attrs=(ct.c_double*20)();err=ct.create_string_buffer(512)
                flag=f(t,swiss.SWIEPH,None,attrs,err)
                if flag<0:raise RuntimeError(err.value.decode())
                row['swiss_lunar_how']=dict(ut=jdut(t),flags=flag,
                    umbral_magnitude=attrs[0],penumbral_magnitude=attrs[1],
                    source='pinned swecl.c: lun_eclipse_how (apparent geometry; atmosphere and NASA convention)')
            cases.append(row)
        log('common_clock_residual',**row,reference_state=z,reference_mean_elements=mn,
            source=n,mean_source=nn)
        rows.append(row)
        for group in ('all',r['phase'],r['rtu'],r['ayana']):
            for p in ('legacy','surface','mean'):
                ty=row[p]
                decision='match' if ty==expected else 'miss' if ty=='none' else 'false_positive' if expected=='none' else 'type_mismatch'
                groups[group][p+'_'+decision]+=1
    lookup={row['k']:row for row in rows};transfer=Counter()
    for row in rows:
        for n in (6,12,24):
            z=lookup.get(row['k']+2*n)
            if z:
                opp=row['ayana']!=z['ayana'];transfer[n,opp]+=1
                log('season_transfer',lunations=n,opposite_ayana=opp,first=row,second=z)
    originals=[r for r in cases if r['legacy']!=r['expected']]
    summary=dict(phase_count=len(rows),original_discrepancies=len(originals),
        groups={k:dict(v) for k,v in groups.items()},
        resolved_original={p:sum(r[p]==r['expected'] for r in originals) for p in ('surface','mean','direction_only','reference_geometry')},
        new_discrepancies={p:sum(r['legacy']==r['expected'] and r[p]!=r['expected'] for r in rows) for p in ('surface','mean')},
        paired_contact_metrics={p:{k:error_metrics(v) for k,v in q.items()} for p,q in contact.items()},
        phase_metrics={p:error_metrics([r[p+'_error_min'] for r in rows]) for p in ('legacy','surface','mean')},
        season_transfers=[dict(lunations=n,opposite_ayana=o,count=v) for (n,o),v in sorted(transfer.items())],
        old_false_positives=sum(r['expected']=='none' for r in originals),
        old_false_positives_lower_latitude=sum(r['expected']=='none' and abs(r['residual']['source_latitude'])<abs(r['residual']['swiss_latitude']) for r in originals),
        old_seal=d['seal'],old_artifact_sha256=oldhash,forecast_digest=predictions_hash,
        future_reference_rows_used=0,constants_changed=False,baseline_changed=False)
    assert before==frozen() and oldhash==hash_file(OLD) and len(rows)==668 and len(originals)==20
    log('decision',**summary)
    return dict(summary=summary,epoch=init,mean_models={k:mean.models[k] for k in means0},cases=cases,
        phase_results=[{k:r[k] for k in ('k','reference_ut','phase','rtu','ayana','reference','expected','legacy','surface','mean','legacy_error_min','surface_error_min','mean_error_min')} for r in rows],
        definitions=dict(surface='Sun-facing Earth spherical meridian; exact affine cone constraints, not an additional Sanskrit rule',
            mean='Alternative Swiss mean node/apogee targets, historical data through 1900 only, not adopted',
            direction_only='True Swiss angular separation at every instant, source distance/radii retained; diagnostic only',
            reference_geometry='Swiss positions and modern radii, simplified spherical cone without refraction or atmospheric enlargement; diagnostic only'))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    with investigation('swiss_eclipse_trace',question='Trace twenty discrepancies without touching source constants, baseline or sealed predictions',
        source_verses=['I.3–12','III.2–5','III.10','III.17–25','IV.3','IV.37–48'],
        units='degrees, UT Julian days, yojanas, reference kilometres, minutes',backend='ABH_ROOT + strict Swiss 2.10.04') as log:
        result=run(Swiss(a.lib,a.ephe),log)
        Path(a.out).write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
