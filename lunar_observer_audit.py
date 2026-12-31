"""Separate native lunar shadow contacts from viewing geometry.

Original verses fix the Earth shadow and observer horizon. The exact
spherical visible-cap construction is a labelled geometric diagnostic of
the already-implemented cone, not an additional Sanskrit predictive rule.
"""
import base64, gzip, hashlib, json, math, re
from datetime import datetime, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo
import canon as c
from aryabhatiya import delta, track
from diagnostics import investigation
from eclipse_pipeline_audit import cls, edge_result, signed_cone, independent_min
from evection_audit import at, second
from gola import observer_vector, minimum, root
from intersection_audit import RE, RS, RM
from kali_state_audit import ROOT, source_counts
from lunar_observed_phase_audit import clocks, phase, state_point, frozen as prior_frozen
from recent_eclipses import ut
from recent_lunar_observation_audit import day
from season_clock_audit import source_check
from tithi_clock_audit import fingerprint

EDGES=('penumbra','outer','inner')
def frozen():
    h=prior_frozen()
    h['lunar_observed_phase_audit.py']=hashlib.sha256((ROOT/'lunar_observed_phase_audit.py').read_bytes()).hexdigest()
    h['gola.py']=hashlib.sha256((ROOT/'gola.py').read_bytes()).hexdigest()
    return h

def source():
    p=(ROOT/'index.html').read_text()
    d=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',p)[1])))
    lines='\n'.join(v[1] for v in d.values()).splitlines()
    source_check()
    records=[]
    for verse,a,b,cue in [
        ('IV.14',6537,6569,'deśāntaraphalam'),
        ('IV.28',6806,6827,'śaṅkuḥ'),
        ('IV.32',6876,6888,'candrasya vikṣepayutaviyutāḥ'),
        ('IV.33–34',6889,6913,'kṣitije svā dṛkchāyā'),
        ('IV.37',6987,6995,'śaśinam mahatī ca bhūcchāyā'),
        ('IV.39–40',7007,7032,'bhūcchāyādīrghatvam'),
        ('IV.41–42',7033,7059,'ravigrahaṇe avanatiyutaviyutaḥ')]:
        text='\n'.join(lines[a-1:b]);assert cue in ' '.join(text.split()),(verse,cue)
        records.append(dict(verse=verse,start=a,end=b,cue=cue,sha256=hashlib.sha256(text.encode()).hexdigest()))
    return records

def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def unit(a):return mul(a,1/norm(a))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def clamp(x):return max(-1.,min(1.,x))
def angle(a,b):return math.degrees(math.atan2(norm(cross(a,b)),dot(a,b)))
def vec(lon,lat=0.):
    a,b=map(math.radians,(lon,lat));return (math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))
def lonlat(v):
    return math.degrees(math.atan2(v[1],v[0])),math.degrees(math.atan2(v[2],math.hypot(v[0],v[1])))

def zenith(t,n,lat,east):
    # Same rotation as gola.observer_vector (native Laṅkā mean dawn
    # convention), exact trigonometric representation for a unit vector.
    theta=track('Sun',t)+360*(t%1)-90+east-c.LANKA_EAST
    v=vec(theta,lat);e=math.radians(c.OBLIQUITY)
    z=(v[0],v[1]*math.cos(e)+v[2]*math.sin(e),v[2]*math.cos(e)-v[1]*math.sin(e))
    return z,theta

def native_state(cl,t,A):
    n=cl.state(t,'direct');a=at(n,False,'full',A)
    C=mul(vec(a['moon_longitude'],a['beta_deg']),a['moon_distance'])
    W=mul(vec(n['sun']),-1.)
    return n,a,C,W

def cone(C,W,S,edge):
    # Signed unit-normal cone distance identical to signed_cone.
    q=-(RS+RE)/S if edge=='penumbra' else (RS-RE)/S
    x=dot(C,W);h=sub(C,mul(W,x));v=norm(h)
    return v*math.sqrt(1-q*q)+q*x-RE

def visible_extreme(C,W,S,O,edge,verify=False):
    """Min (penumbra/outer), max (inner) over the apparent visible cap.

    At relevant contacts h>RM. The whole sphere extrema are then the
    signed cone normal points C±RM*n. If this point is hidden, the only
    constrained extrema are on the apparent limb circle. Sample and
    refine every local extremum on that circle, using the same cone.
    Return signed clearance, not a new astronomical contact law.
    """
    q=-(RS+RE)/S if edge=='penumbra' else (RS-RE)/S
    hvec=sub(C,mul(W,dot(C,W)));h=norm(hvec)
    v=unit(sub(O,C));k=RM/norm(sub(O,C))
    s=1 if edge=='inner' else -1
    g0=cone(C,W,S,edge)
    normal=add(mul(unit(hvec),math.sqrt(1-q*q)),mul(W,q))
    u=mul(normal,s);test=dot(u,v)-k
    global_edge=g0+s*RM
    if h>RM and test>=0:
        val=cone(add(C,mul(u,RM)),W,S,edge)
        assert abs(val-global_edge)<1e-7
        return dict(gap=val,global_gap=global_edge,mode='whole_sphere_extremum_visible',limb_visibility=test)
    # At h<=RM the outer global expression is a rigorous lower bound;
    # for any actual outer contact h>RM. Sample both the visible cap
    # normal point and boundary there only for stage/negative controls.
    e1=unit(cross(v,(0.,0.,1.) if abs(v[2])<.9 else (1.,0.,0.)))
    e2=cross(v,e1);r=math.sqrt(1-k*k)
    def f(p):
        u=add(mul(v,k),mul(add(mul(e1,math.cos(p)),mul(e2,math.sin(p))),r))
        return cone(add(C,mul(u,RM)),W,S,edge)
    # Minimize s=-1 -> f; maximize s=1 -> -f.
    obj=lambda p:-s*f(p)
    N=64;step=math.tau/N;ys=[obj(i*step) for i in range(N)]
    opts=[minimum(obj,(i-1)*step,(i+1)*step) for i in range(N)
          if ys[i]<=ys[(i-1)%N] and ys[i]<=ys[(i+1)%N]]
    val=-s*min(obj(p) for p in opts)
    if h<=RM:
        witness=cone(add(C,mul(v,RM)),W,S,edge)
        val=min(val,witness) if s<0 else max(val,witness)
    if verify:
        # independent coarse limb samples and hemisphere bound.
        assert -s*val<=min(obj(i*math.tau/256) for i in range(256))+1e-7
    assert (val-global_edge)*s<=1e-7
    return dict(gap=val,global_gap=global_edge,mode='apparent_limb' if h>RM else 'cap_witness_only',limb_visibility=test)

def observer(cl,t,A,lat,east,edges=EDGES,verify=False):
    n,a,C,W=native_state(cl,t,A)
    z,theta=zenith(t,n,lat,east);O=mul(z,RE);T=sub(C,O)
    Q=mul(W,dot(C,W));w=sub(Q,O)
    geo_alt=math.degrees(math.asin(clamp(dot(unit(C),z))))
    top_alt=math.degrees(math.asin(clamp(dot(unit(T),z))))
    sun_alt=math.degrees(math.asin(clamp(dot(mul(W,-1),z))))
    # North/east horizon basis (latitude ±90 not used in this audit).
    e=math.radians(c.OBLIQUITY);northpole=(0.,math.sin(e),math.cos(e))
    E=unit(cross(northpole,z));N=cross(z,E)
    az=math.degrees(math.atan2(dot(T,E),dot(T,N)))%360
    l,b=lonlat(T);lm,bm=lonlat(C)
    lv=bm-b
    local_hour=((t+.25+(east-c.LANKA_EAST)/360)%1)*24
    g=signed_cone(n,A)
    results={i:visible_extreme(C,W,a['sun_distance'],O,i,verify) for i in edges}
    for i,x in results.items():assert abs(x['global_gap']-g[i])<1e-7
    # Always retain absolute sightline parallax and the shared-parallax
    # differential; never subtract solar sightline from topocentric Moon.
    tabz=observer_vector(t,lat,east);tab_alt=math.degrees(math.asin(clamp(dot(unit(C),unit(tabz)))))
    return dict(**state_point('combined',cl,t,A),geo_alt_deg=geo_alt,top_alt_deg=top_alt,
        tabular_alt_deg=tab_alt,table_vs_exact_alt_deg=tab_alt-geo_alt,
        moon_azimuth_deg=az,sun_geo_alt_deg=sun_alt,clock_theta_deg=theta%360,
        local_mean_hour=local_hour,local_mean_offset_hours=east/15,
        moon_parallax_arcmin=angle(C,T)*60,moon_longitude_parallax_arcmin=delta(l-lm)*60,
        moon_latitude_parallax_arcmin=lv*-60,
        shadow_parallax_arcmin=angle(Q,w)*60,
        physical_axis_separation_arcmin=angle(C,Q)*60,
        apparent_axis_separation_arcmin=angle(T,w)*60,
        invalid_moon_only_separation_arcmin=angle(T,W)*60,
        visible_edges=results,disc_radius_top_deg=math.degrees(math.asin(RM/norm(T))),
        center_above_horizon=top_alt>0,upper_limb_above_horizon=top_alt+math.degrees(math.asin(RM/norm(T)))>0)

def native(log):
    hashes=frozen();src=source();log('source_ranges',ranges=src)
    cl=clocks(source_counts())['combined'];lo,hi=day('2023-01-01'),day('2027-01-01')
    rows=[]
    for k in range(int(lo/float(cl.H))-3,int(hi/float(cl.H))+4):
        if k%2==0:continue
        t=phase('combined',cl,k)
        if not lo<=t<hi:continue
        A=second(cl.state(t,'direct'))['amplitude_yojana']
        @lru_cache(None)
        def g(d):return signed_cone(cl.state(d,'direct'),A)
        edges={e:edge_result(lambda d:g(d)[e],t) for e in EDGES}
        _,axis=independent_min(lambda d:g(d)['axis'],t)
        r=dict(k=k,date=ut(t)[:10],day=t,amp=A,kind=cls(edges),edges=edges,axis=axis,
               phase_state=state_point('combined',cl,t,A))
        p={'phase':r['phase_state'],'axis':state_point('combined',cl,axis,A)}
        for e,v in edges.items():
            for side in ('day','first','last'):
                if side in v:p[e+'_'+side]=state_point('combined',cl,v[side],A)
        log('native_phase',k=k,date=r['date'],kind=r['kind'],edges=edges,checkpoints=p)
        rows.append(r)
    assert len(rows)==50 and frozen()==hashes
    return dict(rows=rows,source_ranges=src,frozen_sha256=hashes,baseline_changed=False,constants_changed=False)

def visible_contact(cl,row,lat,east,e,side):
    t=row['edges'][e][side];A=row['amp']
    def g(d):
        n,a,C,W=native_state(cl,d,A);z,_=zenith(d,n,lat,east)
        return visible_extreme(C,W,a['sun_distance'],mul(z,RE),e)['gap']
    # Contact interval bounded tightly around global root; use entire
    # phase edge if necessary. Never create a contact for a missing edge.
    width=2/1440
    a,b=t-width,t+width
    if g(a)*g(b)>0:raise ValueError(('visible root not bracketed',row['date'],e,side,g(a),g(b)))
    d=root(g,a,b);x=observer(cl,d,A,lat,east,(e,),True)
    assert x['visible_edges'][e]['mode']!='cap_witness_only'
    assert abs(x['visible_edges'][e]['gap'])<.001
    return dict(day=d,ut=ut(d),shift_sec=(d-t)*86400,point=x)

def compare(n,log):
    # Only after freezing all physical states load the previous reference
    # labels and the observer records. The sites never enter native().
    old=json.loads((ROOT/'validation/lunar_observed_phase.json').read_text())
    refs={r['k']:r for r in old['rows']}
    for r in n['rows']:
        b=refs[r['k']]['profiles']['combined']
        assert b['kind']==r['kind'] and abs(b['day']-r['day'])<1e-8
        for e,v in r['edges'].items():
            assert abs(v['gap']-b['edges'][e]['gap'])<1e-7
            for side in ('first','last'):
                if side in v:assert abs(v[side]-b['edges'][e][side])<1e-8
    evidence=json.loads((ROOT/'evidence/lunar_observer_sites.json').read_text())
    observations=json.loads((ROOT/'evidence/lunar_contact_observations.json').read_text())
    sites=evidence['sites'];cl=clocks(source_counts())['combined'];bydate={r['date']:r for r in n['rows']}
    eventdates={'hays':'2025-03-14','will':'2025-03-14','shanos':'2026-03-03','teske':'2026-08-28'}
    contacts=[]
    for k,date in eventdates.items():
        r=bydate[date];site=sites[k];lat,east=site['lat'],site['east'];ce=[]
        for e,v in r['edges'].items():
            for side in ('first','last'):
                if side not in v:continue
                x=visible_contact(cl,r,lat,east,e,side)
                # Locality representative sensitivity, explicitly not a
                # confidence interval. All cardinal rectangle corners.
                f=site['sensitivity_deg']
                corners=[visible_contact(cl,r,lat+i*f,east+j*f,e,side)['shift_sec']
                         for i in (-1,1) for j in (-1,1)]
                p=dict(source=k,date=date,edge=e,side=side,global_ut=ut(v[side]),
                       **x,site_corner_shift_range_sec=[min(corners),max(corners)])
                ce.append(p);log('visible_contact',**p)
        # Horizon crossing is independent from contact geometry. Sample
        # +/- 8h from phase and bracket topocentric center crossings.
        def alt(d):return observer(cl,d,r['amp'],lat,east,())['top_alt_deg']
        grid=[r['day']+(i-48)/144 for i in range(97)]
        horizon=[]
        for a,b in zip(grid,grid[1:]):
            aa,bb=alt(a),alt(b)
            if aa*bb<0:
                d=root(alt,a,b);horizon.append(dict(ut=ut(d),kind='rise' if bb>aa else 'set'))
        contacts.append(dict(source=k,date=date,site=site,contacts=ce,horizon=horizon))
        log('observer_event',source=k,date=date,horizon=horizon,phase=observer(cl,r['day'],r['amp'],lat,east))
    bysource={z['source']:z for z in contacts};checks=[]
    for z in observations['contacts']+observations['stages']:
        r=bydate[z['date']];s=sites[z['source']];t=day(z['utc'])
        x=observer(cl,t,r['amp'],s['lat'],s['east'],(z['edge'],),True)
        v=x['visible_edges'][z['edge']];q=dict(z,point=x,global_stage=v['global_gap']<=0,
            visible_stage=v['gap']<=0)
        local=datetime.fromisoformat(z['utc']).replace(tzinfo=timezone.utc).astimezone(ZoneInfo(s['zone']))
        q['local_civil']=local.isoformat()
        if 'side' in z:
            c0=next(v for v in bysource[z['source']]['contacts'] if v['edge']==z['edge'] and v['side']==z['side'])
            q.update(global_lag_min=(r['edges'][z['edge']][z['side']]-t)*1440,
                     visible_lag_min=(c0['day']-t)*1440)
        checks.append(q);log('observed_view',**q)
    alts=[]
    for z in evidence['reported_altitudes']:
        r=bydate[z['date']];s=sites[z['source']]
        t=day(z['utc']);x=observer(cl,t,r['amp'],s['lat'],s['east'],())
        f=s['sensitivity_deg']
        corners=[observer(cl,t,r['amp'],s['lat']+i*f,s['east']+j*f,())['top_alt_deg'] for i in (-1,1) for j in (-1,1)]
        # Reverse the altitude alone: source IV.28/32 at fixed native
        # sky and altered meridian; then full clock as a separate
        # counterfactual. Neither inverse is installed or fed to contacts.
        target=z['reported_deg']
        lonshift=root(lambda u:observer(cl,t,r['amp'],s['lat'],s['east']+u,())['top_alt_deg']-target,-15,15)
        time=root(lambda d:observer(cl,d,r['amp'],s['lat'],s['east'],())['top_alt_deg']-target,t-1/24,t+1/24)
        a=dict(z,top_alt_deg=x['top_alt_deg'],geo_alt_deg=x['geo_alt_deg'],residual_deg=x['top_alt_deg']-z['reported_deg'],
               inverse_meridian_shift_deg=lonshift,inverse_meridian_minutes=lonshift*4,
               inverse_full_native_time_shift_min=(time-t)*1440,
               inverse_is_diagnostic_only=True,
               site_corner_alt_range_deg=[min(corners),max(corners)],point=x)
        alts.append(a);log('reported_altitude_comparison',**a)
    # All lunar phases for each site: class unchanged, horizon separate;
    # both ayanas, all six seasons, negative controls and recurrence.
    site_rows=[]
    for r in n['rows']:
        for k,s in sites.items():
            p=observer(cl,r['day'],r['amp'],s['lat'],s['east'],())
            q=dict(k=r['k'],date=r['date'],source=k,kind=r['kind'],expected=refs[r['k']]['expected'],
                rtu=p['rtu'],ayana=p['ayana'],top_alt_deg=p['top_alt_deg'],above_horizon=p['center_above_horizon'])
            site_rows.append(q);log('site_phase_control',**q,point=p)
    transfers=[];lookup={(p['source'],p['k']):p for p in site_rows}
    for p in site_rows:
        for m in (6,12,24):
            q=lookup.get((p['source'],p['k']+2*m))
            if q:
                v=dict(source=p['source'],from_date=p['date'],to_date=q['date'],lunations=m,
                       opposite_ayana=p['ayana']!=q['ayana'],from_kind=p['kind'],to_kind=q['kind'],
                       altitude_difference_deg=q['top_alt_deg']-p['top_alt_deg'])
                transfers.append(v);log('recurrence_control',**v)
    stages=[p for p in checks if 'side' not in p]
    case_contacts=[p for p in checks if 'side' in p]
    shifts=[abs(q['shift_sec']) for c0 in contacts for q in c0['contacts']]
    shifts_corner=[abs(v) for c0 in contacts for q in c0['contacts'] for v in q['site_corner_shift_range_sec']]
    summary=dict(phases=len(n['rows']),class_matches=sum(r['kind']==refs[r['k']]['expected'] for r in n['rows']),
        observer_phase_controls=len(site_rows),transfers=len(transfers),site_contact_count=len(shifts),
        max_abs_visible_contact_shift_sec=max(shifts),max_abs_corner_shift_sec=max(shifts_corner),
        global_stage_matches=sum(p['global_stage'] for p in stages),visible_stage_matches=sum(p['visible_stage'] for p in stages),
        stage_count=len(stages),all_observations_center_above_horizon=all(p['point']['center_above_horizon'] for p in checks),
        max_abs_altitude_residual_deg=max(abs(z['residual_deg']) for z in alts),
        altitude_inverse_native_time_range_min=[min(z['inverse_full_native_time_shift_min'] for z in alts),max(z['inverse_full_native_time_shift_min'] for z in alts)],
        altitude_inverse_meridian_range_deg=[min(z['inverse_meridian_shift_deg'] for z in alts),max(z['inverse_meridian_shift_deg'] for z in alts)],
        outer_duration_error_global_min=case_contacts[3]['global_lag_min']-case_contacts[0]['global_lag_min'],
        outer_duration_error_visible_min=case_contacts[3]['visible_lag_min']-case_contacts[0]['visible_lag_min'])
    season_groups={}
    for k in ('Śiśira','Vasanta','Grīṣma','Varṣā','Śarad','Hemanta','Uttarāyaṇa','Dakṣiṇāyana'):
        rr=[z for z in n['rows'] if k in (z['phase_state']['rtu'],z['phase_state']['ayana'])]
        ss=[z for z in site_rows if k in (z['rtu'],z['ayana'])]
        season_groups[k]=dict(phases=len(rr),class_matches=sum(z['kind']==refs[z['k']]['expected'] for z in rr),
            native_none=sum(z['kind']=='none' for z in rr),site_views=len(ss),
            center_above_horizon=sum(z['above_horizon'] for z in ss))
    log('summary',**summary,season_groups=season_groups)
    return dict(season_groups=season_groups,sites=sites,events=contacts,checks=checks,altitude_checks=alts,site_phase_controls=site_rows,transfers=transfers,summary=summary,repair_installed=False)

if __name__=='__main__':
    with investigation('lunar_observer_geometry',question='Do actual observing sites resolve the three lunar eclipse residuals?',
       verses=['IV.14','IV.28','IV.32–34','IV.37','IV.39–44'],units='Kali days, UTC, yojanas, degrees, angular minutes; spherical Earth',
       backend='frozen historical combined; separate spherical sightline/visible-cap diagnostic') as log:
        n=native(log);h=fingerprint(n);log('native_frozen',sha256=h,phases=len(n['rows']))
        q=compare(n,log);assert fingerprint(n)==h and frozen()==n['frozen_sha256']
        print(json.dumps(dict({k:v for k,v in n.items() if k!='rows'},native_prediction_sha256=h,
                             reference_before_prediction=False,**q),ensure_ascii=False,separators=(',',':'),allow_nan=False))
