"""Independent pre-syzygy displacement and geometric-reference audit.

No observed initialization, fitted correction or new forward rule. Native
roots/contacts and seasonal states are frozen before reference data opens.
NASA phase times and cached DE441 vectors remain downstream diagnostics.
"""
import hashlib,json,math
from functools import lru_cache
from statistics import mean
import canon as c
from aryabhatiya import delta,calendar_jd
from diagnostics import investigation
from eclipse_pipeline_audit import signed_cone,edge_result,independent_min,cls
from evection_audit import at,second
from gola import root
from lunar_observer_audit import ROOT,clocks,source_counts,day,ut,native as physical_native,state_point,phase
from lunar_gati_audit import frozen as prior_frozen,source as gati_source
from lunar_projection_audit import get_gap
from lunar_seasonal_audit import context
from season_clock_audit import SEASONS
from tithi_clock_audit import fingerprint,source_check
from drift_audit import RE as REF_RE, RM as REF_RM, RS as REF_RS, dot,norm,sub,scale
from intersection_audit import RE,RS,RM

EDGES=('penumbra','outer','inner')
GROUPS=(*SEASONS,'Uttarāyaṇa','Dakṣiṇāyana')
LANDMARKS=(('new',-1,0),('quarter',-.5,90),('full',0,180))
def frozen():
    h=prior_frozen()
    for p in ('lunar_gati_audit.py','drift_audit.py','tithi_clock_audit.py'):
        h[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return h

def tracks(cl,base,t,angle):
    n=cl.state(t,'direct');b=base.state(t,'direct');s=second(n)
    v=at(n,False,'full',s['amplitude_yojana'])
    # All terms are signed arcminutes. Use the actual mean-minus-target
    # branch; around each landmark the sum remains on the same branch.
    parts=dict(strict_mean=delta(b['moon_mean']-b['sun_mean']-angle)*60,
        historical_mean=delta(n['moon_mean']-b['moon_mean'])*60,
        strict_manda=b['moon_manda']*60,
        recomputed_manda=(n['moon_manda']-b['moon_manda'])*60,
        negative_solar_manda=-n['sun_manda']*60,
        projection=n['projection_deg']*60,second=s['longitude_correction_deg']*60)
    first=get_gap(cl,t,angle,False)*60;visual=get_gap(cl,t,angle,True)*60
    assert abs(delta((sum(parts.values())-visual)/60))<1e-8
    return dict(day=t,angle=angle,parts=parts,first_gap=first,visual_gap=visual,
        **context(n),moon_anomaly=n['moon_anomaly'],beta=v['beta_deg'],
        M=v['moon_distance'],S=v['sun_distance'],shadow_diameter=v['shadow_diameter_yojana'])

def physical_transfer(cl,log):
    lo,hi=day('2021-01-01'),day('2023-01-01');rows=[]
    for k in range(int(lo/float(cl.H))-3,int(hi/float(cl.H))+4):
        if k%2==0:continue
        t=phase('combined',cl,k)
        if not lo<=t<hi:continue
        A=second(cl.state(t,'direct'))['amplitude_yojana']
        @lru_cache(None)
        def g(d):return signed_cone(cl.state(d,'direct'),A)
        edges={e:edge_result(lambda d:g(d)[e],t) for e in EDGES}
        _,axis=independent_min(lambda d:g(d)['axis'],t)
        ps=state_point('combined',cl,t,A)
        r=dict(k=k,date=ut(t)[:10],day=t,amp=A,kind=cls(edges),edges=edges,axis=axis,phase_state=ps)
        points={'phase':ps,'axis':state_point('combined',cl,axis,A)}
        for e,v in edges.items():
            for side in ('day','first','last'):
                if side in v:points[e+'_'+side]=state_point('combined',cl,v[side],A)
        log('transfer_native_phase',k=k,date=r['date'],kind=r['kind'],edges=edges,checkpoints=points)
        rows.append(r)
    return rows

def native(log):
    h=frozen();src=dict(tithi=source_check(),gola=gati_source());log('source_ranges',**src)
    p=physical_native(log);cs=clocks(source_counts());cl,base=cs['combined'],cs['strict_original']
    physical=physical_transfer(cl,log)+p['rows'];rows=[]
    for r in physical:
        k=r['k'];ls={}
        for name,off,angle in LANDMARKS:
            center=(k+off)*float(cl.H)
            t=root(lambda d:get_gap(cl,d,angle,False),center-1.5,center+1.5)
            v=root(lambda d:get_gap(cl,d,angle,True),center-1.5,center+1.5)
            b=root(lambda d:get_gap(base,d,angle,False),center-1.5,center+1.5)
            ls[name]=dict(first_day=t,visual_day=v,strict_day=b,mean_day=center,
                first_state=tracks(cl,base,t,angle),visual_state=tracks(cl,base,v,angle))
            log('native_landmark',k=k,name=name,**ls[name])
        assert abs(ls['full']['visual_day']-r['day'])<1e-8
        rows.append(dict(k=k,date=r['date'],kind=r['kind'],landmarks=ls,physical=r))
    assert len(rows)==74 and frozen()==h
    return dict(rows=rows,source_ranges=src,frozen_sha256=h)

def displacement(a,b):
    # For the reference phase endpoints target changes by 90/180, so
    # difference of their signed residuals equals displacement mismatch.
    z={k:b['parts'][k]-a['parts'][k] for k in a['parts']}
    err=sum(z.values())-(b['visual_gap']-a['visual_gap'])
    assert abs(err)<1e-5,err
    return dict(parts=z,first_increment=b['first_gap']-a['first_gap'],
        visual_increment=b['visual_gap']-a['visual_gap'],closure=err)

class Reference:
    """Geometry-only DE441 comparator on fixed six-hour cached positions."""
    def __init__(self,path):
        self.raw=json.loads(path.read_text());self.rows=self.raw['rows']
        assert self.raw['cadence_days']==.25 and self.raw['time']=='UT'
        assert self.raw['frame']=='geometric J2000 ecliptic KM positions'
        self.jd0=self.rows[0][0];self.last=self.rows[-1][0]
        assert all(abs(r[0]-self.jd0-i*.25)<1e-9 for i,r in enumerate(self.rows))
    def vectors(self,t,order=6,held=False):
        jd=t+c.EPOCH_UT;u=(jd-self.jd0)*4;i=math.floor(u)
        if held:
            # Withhold nearest grid sample, sample at 12h cadence on
            # either side; four neighbors exactly +/-6h, +/-18h.
            i=round(u);inds=[i-3,i-1,i+1,i+3]
        else:inds=list(range(i-order//2+1,i+order//2+1))
        assert min(inds)>=0 and max(inds)<len(self.rows)
        w=[math.prod((u-j)/(k-j) for j in inds if j!=k) for k in inds]
        return [[sum(wi*self.rows[j][b][axis] for j,wi in zip(inds,w)) for axis in range(3)] for b in (1,2)]
    def geometry(self,t,order=6,earth_factor=1.,held=False):
        s,m=self.vectors(t,order,held);S,M=norm(s),norm(m)
        lon=lambda v:math.degrees(math.atan2(v[1],v[0]))
        gap=delta(lon(m)-lon(s)-180)
        w=scale(s,-1/S);x=dot(m,w);h=norm(sub(m,scale(w,x)))
        R=REF_RE*earth_factor;g={}
        for e in EDGES:
            q=-(REF_RS+R)/S if e=='penumbra' else (REF_RS-R)/S
            g[e]=(h*math.sqrt(1-q*q)+q*x-R+(REF_RM if e=='inner' else -REF_RM))/REF_RE
        b=math.degrees(math.asin(m[2]/M));bs=math.degrees(math.asin(s[2]/S))
        return dict(gap_deg=gap,moon_lat_deg=b,sun_lat_deg=bs,axis_earth_radii=h/REF_RE,
          signed_axis_earth_radii=math.copysign(h/REF_RE,b+bs),
          S_earth_radii=S/REF_RE,M_earth_radii=M/REF_RE,
          shadow_radius_earth_radii=(R-(REF_RS-R)*M/S)/REF_RE,
          moon_radius_earth_radii=REF_RM/REF_RE,edges=g)
    def event(self,center,order=6,earth_factor=1.):
        t=root(lambda d:self.geometry(d,order)['gap_deg'],center-.5,center+.5)
        @lru_cache(None)
        def g(d):return self.geometry(d,order,earth_factor)
        # Existing tangent margin applied to geometric reference positions
        # and already documented physical radii, not introduced to native.
        edges={e:edge_result(lambda d:g(d)['edges'][e],t) for e in EDGES}
        _,axis=independent_min(lambda d:g(d)['axis_earth_radii'],t)
        return dict(day=t,kind=cls(edges),edges=edges,at_phase=g(t),at_axis=g(axis),axis_day=axis)

def native_geometry(cl,r,t):
    n=cl.state(t,'direct');g=signed_cone(n,r['amp']);v=at(n,False,'full',r['amp'])
    return dict(gap_deg=delta(v['moon_longitude']-n['sun']-180),moon_lat_deg=v['beta_deg'],
      signed_axis_earth_radii=math.copysign(g['axis']/RE,v['beta_deg']),axis_earth_radii=g['axis']/RE,
      S_earth_radii=g['S']/RE,M_earth_radii=g['M']/RE,
      shadow_radius_earth_radii=v['shadow_diameter_yojana']/2/RE,
      moon_radius_earth_radii=RM/RE,edges={e:g[e]/RE for e in EDGES})

def margin_budget(n,r):
    # Rearrange the signed tangent-plane margin at each model's own
    # opposition: G=h−rho_eff−r_m. rho_eff includes the tiny normal
    # projection and axial-distance term; not the literal shadow radius.
    def parts(x):
        h=x['axis_earth_radii'];m=x['moon_radius_earth_radii'];g=x['edges']['outer']
        return dict(axis=h,effective_shadow_radius=h-m-g,moon_radius=m,margin=g)
    a,b=parts(n),parts(r);d={k:a[k]-b[k] for k in a}
    closure=d['axis']-d['effective_shadow_radius']-d['moon_radius']-d['margin']
    assert abs(closure)<1e-12
    return dict(native=a,geometric=b,difference=d,closure=closure)

def compare(p,log):
    old=json.loads((ROOT/'validation/eclipse_pipeline.json').read_text())
    labels={r['k']:r for r in old['comparisons'] if r['k']%2}
    phases=json.loads((ROOT/'evidence/nasa_quarter_phases_2021_26.json').read_text())['phases']
    cat=json.loads((ROOT/'evidence/nasa_umbral_durations.json').read_text())
    ob=json.loads((ROOT/'evidence/lunar_contact_observations.json').read_text())
    refs={key:Reference(ROOT/f'evidence/geocentric_quarter_{key}.json') for key in ('transfer','recent')}
    cs=clocks(source_counts());cl,base=cs['combined'],cs['strict_original']
    rows=[];vectors=[];allcases=[]
    for r in p['rows']:
        k=r['k'];label=labels[k];assert label['baseline']==r['kind']
        lm=r['landmarks'];physical=r['physical'];rs={}
        for name,off,angle in LANDMARKS:
            n=lm[name];near=[x for x in phases if x['angle']==angle and abs(day(x['ut'])-n['first_day'])<1.5]
            # First Jan 2021 full moon may have preceding new inside ledger;
            # do not fabricate an unavailable phase at a coverage edge.
            if not near:continue
            assert len(near)==1
            z=near[0];t=day(z['ut']);s=tracks(cl,base,t,angle)
            rs[name]=dict(utc=z['ut'],day=t,first_delay_min=(n['first_day']-t)*1440,
              visual_delay_min=(n['visual_day']-t)*1440,strict_delay_min=(n['strict_day']-t)*1440,
              mean_delay_min=(n['mean_day']-t)*1440,state=s)
            log('reference_landmark',k=k,name=name,**rs[name])
        assert 'full' in rs
        intervals={}
        for start,end in [('new','quarter'),('quarter','full'),('new','full')]:
            if start not in rs or end not in rs:continue
            a,b=rs[start],rs[end];q=displacement(a['state'],b['state'])
            q.update(start_gap=a['state']['visual_gap'],end_gap=b['state']['visual_gap'],
              first_interval_error_min=b['first_delay_min']-a['first_delay_min'],
              visual_interval_error_min=b['visual_delay_min']-a['visual_delay_min'],
              strict_interval_error_min=b['strict_delay_min']-a['strict_delay_min'])
            intervals[start+'_'+end]=q;log('accumulated_displacement',k=k,start=start,end=end,**q)
        row=dict(k=k,date=r['date'],expected=label['expected'],id=label['id'],kind=r['kind'],
            rtu=physical['phase_state']['rtu'],ayana=physical['phase_state']['ayana'],
            landmarks=rs,intervals=intervals)
        rows.append(row)
        # Geometry independent of NASA apparent phase times. Use only
        # regular-position caches; compare two interpolation orders.
        key='transfer' if r['date']<'2023' else 'recent'
        ref=refs[key];jd=c.EPOCH_UT+physical['day']
        if not ref.jd0+15<=jd<=ref.last-1:continue
        geom=ref.event(physical['day']);lower=ref.event(physical['day'],4);enlarged=ref.event(physical['day'],6,1+1/85)
        n0=native_geometry(cl,physical,physical['day']);n1=native_geometry(cl,physical,geom['day'])
        # At matched phase roots, relative latitude and dimensionless
        # geometry can be compared without making absolute zodiac alignment.
        # At the same clock, phase error is retained rather than erased.
        phase_ref=geom['at_phase'];checks=[]
        for e in EDGES:
            for side in ('first','last'):
                if side in geom['edges'][e] and side in lower['edges'][e]:
                    checks.append(abs(geom['edges'][e][side]-lower['edges'][e][side])*86400)
        i=round((jd-ref.jd0)*4);grid=ref.jd0+i*.25-c.EPOCH_UT
        exact=ref.geometry(grid);held=ref.geometry(grid,held=True)
        hold_delta=abs(delta(held['gap_deg']-exact['gap_deg']))*60
        hold_axis=abs(held['axis_earth_radii']-exact['axis_earth_radii'])
        # Direct regular-grid displacement change 14/7/1 days before the
        # grid nearest native opposition; no interpolation or observation
        # initialization. All positions on independently chosen grid.
        trace=[]
        for off in (-14,-7,-1,0):
            t=grid+off;ng=native_geometry(cl,physical,t);rg=ref.geometry(t)
            # Only at opposition is the lunar shadow-side construction applicable.
            if off:
                for z in (ng,rg):
                    for k2 in ('edges','axis_earth_radii','signed_axis_earth_radii','shadow_radius_earth_radii'):z.pop(k2)
            trace.append(dict(offset_days=off,day=t,native=ng,geometric=rg,
                shadow_applicable=not bool(off),season=context(cl.state(t,'direct')),
                phase_difference_arcmin=delta(ng['gap_deg']-rg['gap_deg'])*60))
        q=dict(k=k,date=r['date'],kind=r['kind'],expected=label['expected'],rtu=row['rtu'],ayana=row['ayana'],
          native_phase_delay_min=(physical['day']-geom['day'])*1440,
          apparent_geometric_reference_difference_min=(rs['full']['day']-geom['day'])*1440,
          geometry_reference=geom,reference_enlarged=enlarged,native_at_own_phase=n0,native_at_reference_phase=n1,
          native_edges=physical['edges'],direct_grid=trace,matched_phase_budget=margin_budget(n0,phase_ref),
          interpolation=dict(phase_order_difference_sec=abs(geom['day']-lower['day'])*86400,
            max_contact_order_difference_sec=max(checks,default=0),held_out_phase_arcmin=hold_delta,held_out_axis_earth_radii=hold_axis))
        vectors.append(q);log('geometric_reference',**q)
        if label['id'] in cat:
            data=cat[label['id']]
            for e,field in [('outer','umbral_minutes'),('inner','total_minutes')]:
                nd=physical['edges'][e].get('duration');gd=geom['edges'][e].get('duration')
                ed=enlarged['edges'][e].get('duration');cd=data[field]
                if cd is not None and nd is not None and gd is not None and ed is not None:
                    allcases.append(dict(date=r['date'],id=label['id'],edge=e,native_min=nd,geometric_min=gd,
                      enlarged_proxy_min=ed,nasa_min=cd,
                      native_minus_geometric_min=nd-gd,geometric_minus_enlarged_min=gd-ed,
                      enlarged_minus_nasa_min=ed-cd,closure_min=(nd-gd)+(gd-ed)+(ed-cd)-(nd-cd)))
    # Observations are compared with both reference-only proxies. A stage
    # photograph/crater bound is not an exact global limb contact.
    vdates={r['date']:r for r in vectors};measured=[];stages=[]
    for z in ob['contacts']+ob['stages']:
        r=vdates[z['date']];t=day(z['utc']);ref=refs['recent'];e=z['edge']
        if 'side' in z:
            native_t=r['native_edges'][e][z['side']];geo=r['geometry_reference']['edges'][e][z['side']]
            enl=r['reference_enlarged']['edges'][e][z['side']]
            measured.append(dict(**z,native_delay_min=(native_t-t)*1440,geometric_delay_min=(geo-t)*1440,
                enlarged_delay_min=(enl-t)*1440,native_minus_geometric_min=(native_t-geo)*1440))
        else:
            stages.append(dict(**z,native_match=signed_cone(cl.state(t,'direct'),next(x['physical']['amp'] for x in p['rows'] if x['date']==r['date']))[e]<=0,
                geometric_match=ref.geometry(t)['edges'][e]<=0,
                enlarged_match=ref.geometry(t,earth_factor=1+1/85)['edges'][e]<=0))
    log('observations_and_duration_partition',contacts=measured,stages=stages,durations=allcases)
    summary_groups={}
    for g in GROUPS:
        a=[r for r in rows if g in (r['rtu'],r['ayana'])];b=[r for r in vectors if g in (r['rtu'],r['ayana'])]
        summary_groups[g]=dict(phases=len(a),matches=sum(r['kind']==r['expected'] for r in a),
            none=sum(r['kind']=='none' for r in a),mean_full_delay_min=mean(r['landmarks']['full']['first_delay_min'] for r in a),
            geometry_phases=len(b),geometric_class_agreement=sum(r['kind']==r['geometry_reference']['kind'] for r in b))
    transfers=[];by={r['k']:r for r in rows}
    for r in rows:
        for lun in (6,12,24):
            z=by.get(r['k']+2*lun)
            if z:
                q=dict(lunations=lun,from_date=r['date'],to_date=z['date'],opposite_ayana=r['ayana']!=z['ayana'],
                    native=[r['kind'],z['kind']],reference=[r['expected'],z['expected']],
                    change_full_delay_min=z['landmarks']['full']['first_delay_min']-r['landmarks']['full']['first_delay_min'])
                transfers.append(q);log('displacement_transfer',**q)
    delay_statistics={}
    for name,_,_ in LANDMARKS:
        delay_statistics[name]={}
        for kind in ('first','visual'):
            a=[r['landmarks'][name][kind+'_delay_min'] for r in rows]
            delay_statistics[name][kind]=dict(count=len(a),late=sum(x>0 for x in a),min=min(a),max=max(a),mean=mean(a))
    interval_statistics={}
    for name in ('new_quarter','quarter_full','new_full'):
        a=[r['intervals'][name]['first_interval_error_min'] for r in rows]
        interval_statistics[name]=dict(min=min(a),max=max(a),mean=mean(a),mean_absolute=mean(map(abs,a)))
    summary=dict(phases=len(rows),matches=sum(r['kind']==r['expected'] for r in rows),native_landmarks=len(rows)*3,
      matched_landmarks=sum(len(r['landmarks']) for r in rows),transfers=len(transfers),vector_phases=len(vectors),
      vector_class_agreement=sum(r['kind']==r['geometry_reference']['kind'] for r in vectors),
      geometric_vs_catalogue_agreement=sum(r['geometry_reference']['kind']==r['expected'] for r in vectors),
      enlarged_vs_catalogue_agreement=sum(r['reference_enlarged']['kind']==r['expected'] for r in vectors),
      native_stage_matches=sum(x['native_match'] for x in stages),geometric_stage_matches=sum(x['geometric_match'] for x in stages),
      enlarged_stage_matches=sum(x['enlarged_match'] for x in stages),stage_count=len(stages),
      max_displacement_closure_arcmin=max(abs(q['closure']) for r in rows for q in r['intervals'].values()),
      max_phase_interpolation_difference_sec=max(r['interpolation']['phase_order_difference_sec'] for r in vectors),
      max_contact_interpolation_difference_sec=max(r['interpolation']['max_contact_order_difference_sec'] for r in vectors),
      max_held_out_phase_arcmin=max(r['interpolation']['held_out_phase_arcmin'] for r in vectors),
      max_held_out_axis_earth_radii=max(r['interpolation']['held_out_axis_earth_radii'] for r in vectors),
      max_margin_budget_closure=max(abs(r['matched_phase_budget']['closure']) for r in vectors),
      discrepancies_with_vectors=sum(r['kind']!=r['expected'] for r in vectors),
      delay_statistics=delay_statistics,interval_statistics=interval_statistics)
    log('summary',**summary,season_groups=summary_groups)
    # Keep complete local checkpoint logs; compact the published ledger
    # to selected reference states and derived comparison columns.
    return dict(summary=summary,season_groups=summary_groups,phase_rows=rows,vector_rows=vectors,
      duration_partition=allcases,measured=measured,stages=stages,transfers=transfers,repair_installed=False)

if __name__=='__main__':
    with investigation('lunar_displacement',question='Which pre-syzygy intervals accumulate the phase discrepancy and how much is reference shadow convention?',
      verses=['I.3–5','III.5–6','IV.3','IV.39–44'],units='Kali civil days UT, arcmin, dimensionless Earth radii, minutes',
      backend='frozen combined and strict original; downstream DE441 geometric controls only') as log:
        p=native(log);h=fingerprint(p);log('native_frozen',sha256=h,phases=len(p['rows']))
        q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
        print(json.dumps(dict(native_prediction_sha256=h,source_ranges=p['source_ranges'],frozen_sha256=p['frozen_sha256'],
            baseline_changed=False,constants_changed=False,reference_before_prediction=False,**q),ensure_ascii=False,separators=(',',':'),allow_nan=False))
