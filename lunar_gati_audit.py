"""IV.41–44 contact gati: independent differential and two-chord diagnostics.

All predicted states are frozen before any observational/catalogue data opens.
The chord inversion is a *conditional* diagnostic, not an orbit fit or repair.
"""
import base64,gzip,hashlib,json,math,re
from functools import lru_cache
from statistics import mean
import canon as c
from aryabhatiya import delta
from diagnostics import investigation
from eclipse_pipeline_audit import signed_cone,literal_state,edge_result
from evection_audit import at,second
from intersection_audit import RE,RS,RM
from lunar_observer_audit import ROOT,clocks,source_counts,day,ut,native as physical_native,state_point
from lunar_frame_clock_audit import frozen as prior_frozen
from pattern_audit import latitude
from tithi_clock_audit import fingerprint
from season_clock_audit import SEASONS

EDGES=('penumbra','outer','inner')
GROUPS=(*SEASONS,'Uttarāyaṇa','Dakṣiṇāyana')
def frozen():
    h=prior_frozen()
    for p in ('lunar_frame_clock_audit.py','eclipse_pipeline_audit.py','evection_audit.py'):
        h[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return h

def source():
    p=(ROOT/'index.html').read_text()
    b=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',p)[1])))
    l='\n'.join(v[1] for v in b.values()).splitlines()
    out=[]
    for v,a,z,cue in [('III.20',5435,5466,'sphuṭabhuktiḥ'),('IV.3',6085,6114,'sphuṭacandramasaḥ pātaḥ viśodhyate'),
                     ('IV.39–40',7007,7032,'bhūcchāyādīrghatvam'),
                     ('IV.41',7035,7043,'dinagatyantareṇa trairāśikam karma'),
                     ('IV.42',7046,7059,'yāvat aviśeṣam'),
                     ('IV.44',7073,7081,'bhuktyantaraguṇam ṣaṣṭihṛtam')]:
        s='\n'.join(l[a-1:z]);assert cue in ' '.join(s.split()),(v,cue)
        out.append(dict(verse=v,start=a,end=z,cue=cue,sha256=hashlib.sha256(s.encode()).hexdigest()))
    return out

def state(cl,t,A):
    n=cl.state(t,'direct');a=at(n,False,'full',A);s=second(n);l=literal_state(n,A)
    # Near opposition this signed branch is continuous over the audit window.
    m=delta(n['moon_mean']-n['sun_mean']-180)
    parts=dict(mean=m,moon_manda=n['moon_manda'],sun_manda=-n['sun_manda'],
        projection=n['projection_deg'],second=s['longitude_correction_deg'])
    assert abs(delta(sum(parts.values())-l['relative_arcmin']/60))<1e-8
    b0=a['latitude_before_scale_deg'];b=a['beta_deg']
    return dict(t=t,**parts,beta_first=b0,beta_scale=b-b0,S=a['sun_distance'],M=a['moon_distance'],
        first_moon=n['moon'],pata=n['pata'],mandocca=n['mandocca'],
        moon_mean=n['moon_mean'],sun_mean=n['sun_mean'],sun=n['sun'],
        second_moon=a['moon_longitude'],relative=l['relative_arcmin']/60,
        beta=b,moon_radius=l['moon_radius'],umbra_radius=l['umbra_radius'],
        shortcut_moon_rate=s['moon_second_rate_deg_day'])

def primitive(x):
    return dict((k,x[k]) for k in ('mean','moon_manda','sun_manda','projection','second','beta_first','beta_scale','M','S'))

def margin(x,edge):
    e=math.radians(sum(x[k] for k in ('mean','moon_manda','sun_manda','projection','second')))
    b=math.radians(x['beta_first']+x['beta_scale']);M=x['M'];S=x['S']
    ax=M*math.cos(b)*math.cos(e);h=M*math.hypot(math.cos(b)*math.sin(e),math.sin(b))
    q=-(RS+RE)/S if edge=='penumbra' else (RS-RE)/S
    return h*math.sqrt(1-q*q)+q*ax-RE+(RM if edge=='inner' else -RM)

def decompose(a,b,edge):
    # Two coordinate orders, averaged. Exact telescoping for each order.
    # Attribution is descriptive, order-dependent; not unique causal inference.
    keys=list(a);out=dict.fromkeys(keys,0.)
    for order in (keys,keys[::-1]):
        x=a.copy();v=margin(x,edge)
        for k in order:
            x[k]=b[k];w=margin(x,edge);out[k]+=(w-v)/2;v=w
    return out

def rates(cl,t,A,dt=.5):
    a,b=state(cl,t-dt/1440,A),state(cl,t+dt/1440,A);x=state(cl,t,A)
    # Finite centered rates in arcmin/min (degree changes *60 / elapsed minutes).
    d=lambda k:delta(b[k]-a[k])*60/(2*dt)
    g={k:d(k) for k in ('mean','moon_manda','sun_manda','projection','second','relative',
       'first_moon','pata','mandocca','moon_mean','sun_mean','sun','second_moon','beta_first','beta_scale','beta')}
    g['relative_sum']=sum(g[k] for k in ('mean','moon_manda','sun_manda','projection','second'))
    # Split first-latitude change between first longitude and retrograde node.
    f=lambda L,P:latitude(L-P,'inverse')
    aa,bb,cc,dd=f(a['first_moon'],a['pata']),f(b['first_moon'],a['pata']),f(a['first_moon'],b['pata']),f(b['first_moon'],b['pata'])
    g['beta_first_moon_motion']=((bb-aa)+(dd-cc))*30/(2*dt)
    g['beta_pata_motion']=((cc-aa)+(dd-bb))*30/(2*dt)
    g['shortcut_relative']=(x['shortcut_moon_rate']-g['sun']*24)/24
    assert abs(g['relative_sum']-g['relative'])<1e-8
    assert abs(g['beta_first_moon_motion']+g['beta_pata_motion']-g['beta_first'])<1e-8
    gg={}
    for e in EDGES:
        y,z=primitive(a),primitive(b);p=decompose(y,z,e)
        direct=(signed_cone(cl.state(b['t'],'direct'),A)[e]-signed_cone(cl.state(a['t'],'direct'),A)[e])/(2*dt)
        parts={k:v/(2*dt) for k,v in p.items()}
        err=sum(parts.values())-direct
        assert abs(err)<1e-7,(err,e)
        assert abs(margin(primitive(x),e)-signed_cone(cl.state(t,'direct'),A)[e])<1e-7
        gg[e]=dict(total=direct,parts=parts,closure=err)
    return dict(angular=g,cone=gg,state=x,step_min=dt)

def chord_speed(ro,ri,outer,inner):
    # IV.41/42 squared semichords: v²(T_o²−T_i²)=r_o²−r_i².
    if outer is None or inner is None:return None
    h,k=outer/2,inner/2
    if not (h>k>0 and ro>ri>0):return None
    v=math.sqrt((ro*ro-ri*ri)/(h*h-k*k));b2=ro*ro-(v*h)**2
    return dict(speed_arcmin_min=v,impact_squared_arcmin2=b2,impact_arcmin=math.sqrt(b2) if b2>=0 else None)

def probe(cl,row,log):
    A=row['amp'];t=row['day'];p=rates(cl,t,A);x=p['state'];v=p['angular']['relative']
    # IV.41: fixed-midpoint chord divided by relative dinabhukti, then
    # Bhaskara IV.42 moving endpoint latitude/diameters (continuous root).
    # Compare a literal one-step and moving root without changing baseline.
    ro=x['umbra_radius']+x['moon_radius'];ri=x['umbra_radius']-x['moon_radius']
    beta=x['beta']*60
    lit={e:edge_result(lambda d:literal_state(cl.state(d,'direct'),A)[e],t) for e in ('outer','inner')}
    # Reconstruct Bhaskara's repeated sparśa/mokṣa: update the chord using
    # the endpoint state and the exact mean relative motion over the interval.
    # This is a diagnostic algebraic realization of yāvat aviśeṣam.
    one={}
    for e,r in [('outer',ro),('inner',ri)]:
        rad=r*r-beta*beta
        dur=2*math.sqrt(rad)/v if rad>0 else None
        u=lit[e].get('duration')
        shortcut=2*math.sqrt(rad)/p['angular']['shortcut_relative'] if rad>0 else None
        iters={}
        if dur is not None and u is not None:
            for side,sign in [('first',-1),('last',1)]:
                d=t+sign*dur/2880
                converged=False
                for i in range(1,65):
                    z=literal_state(cl.state(d,'direct'),A)
                    R=z['umbra_radius']+(z['moon_radius'] if e=='outer' else -z['moon_radius'])
                    rr=R*R-z['latitude_arcmin']**2
                    if rr<0:break
                    speed=(z['relative_arcmin']-x['relative']*60)/((d-t)*1440)
                    # Preserve the tiny phase-solver residual instead of assuming exactly zero.
                    next_d=t+(sign*math.sqrt(rr)-x['relative']*60)/speed/1440
                    if abs(next_d-d)<1e-8:
                        d=next_d;converged=True;break
                    d=next_d
                iters[side]=dict(converged=converged,iterations=i,delta_sec=(d-lit[e][side])*86400 if converged else None)
        one[e]=dict(one_pass_min=dur,shortcut_one_pass_min=shortcut,moving_literal_min=u,native_cone_min=row['edges'][e].get('duration'),
                    one_pass_minus_moving_min=dur-u if dur is not None and u is not None else None,iterated_endpoints=iters)
    points={'phase':t,'axis':row['axis']}
    for e,z in row['edges'].items():
        for k in ('day','first','last'):
            if k in z:points[e+'_'+k]=z[k]
    probes=[]
    for key,d in points.items():
        z=rates(cl,d,A);q=rates(cl,d,A,.25)
        change=max(abs(z['angular'][k]-q['angular'][k]) for k in z['angular'])
        out=dict(point=key,utc=ut(d),day=d,**z,step_sensitivity_arcmin_min=change)
        probes.append(out)
        log('native_gati_checkpoint',k=row['k'],date=row['date'],**out,season=state_point('combined',cl,d,A))
    # Store compact native phase information; all checkpoints recorded locally.
    return dict(k=row['k'],date=row['date'],kind=row['kind'],phase_day=t,
        rtu=row['phase_state']['rtu'],ayana=row['phase_state']['ayana'],phase_rates=p['angular'],
        beta_arcmin=beta,outer_radius_arcmin=ro,inner_radius_arcmin=ri,
        one_pass=one,probe_count=len(probes),max_cone_closure=max(abs(j['closure']) for z in probes for j in z['cone'].values()),
        max_step_sensitivity=max(z['step_sensitivity_arcmin_min'] for z in probes),
        native_chord_inverse=chord_speed(ro,ri,row['edges']['outer'].get('duration',0),row['edges']['inner'].get('duration',0)))

def native(log):
    h=frozen();src=source();log('source_ranges',ranges=src)
    p=physical_native(log);cl=clocks(source_counts())['combined']
    rows=[probe(cl,r,log) for r in p['rows']]
    assert frozen()==h
    return dict(physical=p,rows=rows,source_ranges=src,frozen_sha256=h)

def integrate(cl,t,u,A,e):
    # Exact summed state change along the native arc, max step one minute.
    steps=max(1,math.ceil(abs(u-t)*1440));a=primitive(state(cl,t,A))
    total=dict.fromkeys(a,0.);first=margin(a,e)
    for k in range(1,steps+1):
        b=primitive(state(cl,t+(u-t)*k/steps,A));p=decompose(a,b,e)
        for n,v in p.items():total[n]+=v
        a=b
    last=margin(a,e);err=sum(total.values())-(last-first)
    assert abs(err)<1e-7
    return dict(initial_margin=first,final_margin=last,change=last-first,parts=total,steps=steps,closure=err)

def compare(p,log):
    old=json.loads((ROOT/'validation/lunar_observed_phase.json').read_text())
    ref={r['k']:r for r in old['rows']}
    ob=json.loads((ROOT/'evidence/lunar_contact_observations.json').read_text())
    nasa=json.loads((ROOT/'evidence/nasa_umbral_durations.json').read_text())
    cl=clocks(source_counts())['combined'];native={r['date']:r for r in p['physical']['rows']}
    rows=p['rows'];bydate={r['date']:r for r in rows};byk={r['k']:r for r in rows}
    for r in rows:
        previous=ref[r['k']]['profiles']['combined']
        assert r['kind']==previous['kind'] and abs(r['phase_day']-previous['day'])<1e-8
    measured=[];stages=[]
    for z in ob['contacts']+ob['stages']:
        t=day(z['utc']);r=native[z['date']];e=z['edge'];A=r['amp'];v=rates(cl,t,A)
        details=dict(**z,observed_state=state_point('combined',cl,t,A),rates_at_record=v['angular'],
            margin_at_record=signed_cone(cl.state(t,'direct'),A)[e])
        if 'side' in z:
            u=r['edges'][e][z['side']];x=rates(cl,u,A)
            details.update(native_utc=ut(u),delay_min=(u-t)*1440,
                rates_at_native=x['angular'],native_margin_derivative=x['cone'][e],
                native_state=state_point('combined',cl,u,A),integrated=integrate(cl,t,u,A,e))
            measured.append(details);log('observed_contact_gati',**details)
        else:
            details['stage_matches']=details['margin_at_record']<=0
            stages.append(details);log('observed_stage_gati',**details)
    # Contact timing inverse, not model initialization. Native angular radii
    # are held fixed at native syzygy, for both native self-control and observed.
    dur={};b=bydate['2025-03-14']
    for e in ('outer','inner'):
        a,z=[x for x in measured if x['edge']==e]
        obs=(day(z['utc'])-day(a['utc']))*1440;nd=native[b['date']]['edges'][e]['duration']
        dur[e]=dict(observed_min=obs,native_min=nd,required_uniform_speed_ratio=nd/obs,
                    observed_midpoint=(day(z['utc'])+day(a['utc']))/2,
                    native_midpoint=(native[b['date']]['edges'][e]['first']+native[b['date']]['edges'][e]['last'])/2)
    inverse=chord_speed(b['outer_radius_arcmin'],b['inner_radius_arcmin'],dur['outer']['observed_min'],dur['inner']['observed_min'])
    ctr=b['native_chord_inverse']
    inv=dict(observed=inverse,native_self_control=ctr,relative_rate_at_native_syzygy=b['phase_rates']['relative'],
             conditional_speed_ratio=inverse['speed_arcmin_min']/ctr['speed_arcmin_min'],
             observed_midpoint_difference_min=(dur['inner']['observed_midpoint']-dur['outer']['observed_midpoint'])*1440,
             native_midpoint_difference_min=(dur['inner']['native_midpoint']-dur['outer']['native_midpoint'])*1440)
    log('dual_chord_inverse',**inv,durations=dur)
    refs=[]
    for id,z in nasa.items():
        date=__import__('datetime').datetime.strptime(z['calendar_date'],'%Y %b %d').date().isoformat()
        if date not in bydate:continue
        r=bydate[date];n=native[date];ro=r['outer_radius_arcmin'];ri=r['inner_radius_arcmin']
        refs.append(dict(id=id,date=date,kind=r['kind'],native_outer_min=n['edges']['outer'].get('duration'),
            native_inner_min=n['edges']['inner'].get('duration'),reference_outer_min=z['umbral_minutes'],
            reference_inner_min=z['total_minutes'],conditional_inverse=chord_speed(ro,ri,z['umbral_minutes'],z['total_minutes']),
            native_inverse=r['native_chord_inverse']))
    log('catalogue_comparison',rows=refs)
    groups={}
    for g in GROUPS:
        rr=[r for r in rows if g in (r['rtu'],r['ayana'])]
        groups[g]=dict(phases=len(rr),matches=sum(r['kind']==ref[r['k']]['expected'] for r in rr),
            none=sum(r['kind']=='none' for r in rr),rate_range_arcmin_min=[min(r['phase_rates']['relative'] for r in rr),max(r['phase_rates']['relative'] for r in rr)])
    transfers=[]
    for r in rows:
        for lun in (6,12,24):
            q=byk.get(r['k']+2*lun)
            if q:
                v=dict(lunations=lun,from_date=r['date'],to_date=q['date'],opposite_ayana=r['ayana']!=q['ayana'],
                    kinds=[r['kind'],q['kind']],expected=[ref[r['k']]['expected'],ref[q['k']]['expected']],
                    relative_rate_change=q['phase_rates']['relative']-r['phase_rates']['relative'],
                    beta_change_arcmin=q['beta_arcmin']-r['beta_arcmin'])
                transfers.append(v);log('gati_season_transfer',**v)
    one=[abs(z['one_pass_minus_moving_min']) for r in rows for z in r['one_pass'].values() if z['one_pass_minus_moving_min'] is not None]
    iterations=[v for r in rows for z in r['one_pass'].values() for v in z['iterated_endpoints'].values()]
    shortcuts=[abs(z['shortcut_one_pass_min']-z['one_pass_min']) for r in rows for z in r['one_pass'].values() if z['one_pass_min'] is not None]
    summary=dict(phases=len(rows),class_matches=sum(r['kind']==ref[r['k']]['expected'] for r in rows),
        native_checkpoints=sum(r['probe_count'] for r in rows),transfers=len(transfers),
        max_cone_closure=max(r['max_cone_closure'] for r in rows),max_step_sensitivity=max(r['max_step_sensitivity'] for r in rows),
        one_pass_comparable=len(one),max_one_pass_duration_difference_min=max(one),
        max_shortcut_vs_direct_one_pass_min=max(shortcuts),iterative_endpoints=len(iterations),
        iterative_converged=sum(z['converged'] for z in iterations),
        max_iterative_root_difference_sec=max(abs(z['delta_sec']) for z in iterations if z['converged']),
        stage_matches=sum(z['stage_matches'] for z in stages),stage_count=len(stages),
        native_rate_range=[min(r['phase_rates']['relative'] for r in rows),max(r['phase_rates']['relative'] for r in rows)])
    log('summary',**summary,groups=groups)
    return dict(summary=summary,season_groups=groups,durations=dur,dual_chord=inv,measured=measured,
        stages=stages,catalogue=refs,phase_rows=rows,transfers=transfers,repair_installed=False)

if __name__=='__main__':
    with investigation('lunar_gati',question='Does native relative motion or its contact conversion reconcile the observed eclipses?',
        verses=['III.20','IV.3','IV.39–44'],units='Kali days UTC; angular rates arcmin/min; cone margins yojana',
        backend='frozen combined witness; symmetric finite change and IV.41–42 chord diagnostic; no empirical initialization') as log:
        p=native(log);h=fingerprint(p);log('native_frozen',sha256=h,phases=len(p['rows']))
        q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
        print(json.dumps(dict(native_prediction_sha256=h,source_ranges=p['source_ranges'],frozen_sha256=p['frozen_sha256'],
            baseline_changed=False,constants_changed=False,reference_before_prediction=False,**q),ensure_ascii=False,separators=(',',':'),allow_nan=False))
