"""Source-based local clock/declination closure; reverse constraints only.

No empirical correction is inserted. Exact trig expresses the jyā triangles
of IV.23–28; the approximate latitude addition in IV.21/32 is a sensitivity
witness, not a replacement for the frozen three-dimensional geometry.
"""
import base64, gzip, hashlib, json, math, re
from fractions import Fraction as F
import canon as c
from aryabhatiya import delta, track
from diagnostics import investigation
from gola import root
from lunar_observer_audit import (ROOT, native as physical_native, frozen as prior_frozen,
    native_state, observer, zenith, dot, unit, mul, sub, clamp, vec, clocks,
    source_counts, day, ut, state_point)
from tithi_clock_audit import fingerprint

def frozen():
    h=prior_frozen()
    for p in ('lunar_observer_audit.py','season_clock_audit.py'):
        h[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return h

def source():
    p=(ROOT/'index.html').read_text()
    d=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',p)[1])))
    lines='\n'.join(v[1] for v in d.values()).splitlines()
    out=[]
    for v,a,b,cue in [('IV.13',6528,6536,'ahorātracaturbhāgakāladeśāntarapramāṇāḥ'),
      ('IV.14',6539,6569,'deśāntaraphalam apanīyate'),
      ('IV.23–24',6727,6750,'krāntijyā bhujā'),
      ('IV.26',6765,6773,'kṣitijyā'),
      ('IV.27',6776,6805,'raveḥ lagnasya ca antarakālasādhanam'),
      ('IV.28',6808,6827,'sūryavat karma kartavyam'),
      ('IV.32',6878,6888,'candrasya vikṣepayutaviyutāḥ')]:
        t='\n'.join(lines[a-1:b]); assert cue in ' '.join(t.split()),(v,cue)
        out.append(dict(verse=v,start=a,end=b,cue=cue,sha256=hashlib.sha256(t.encode()).hexdigest()))
    return out

def sin(a):return math.sin(math.radians(a))
def cos(a):return math.cos(math.radians(a))
def asin(x):return math.degrees(math.asin(clamp(x)))
def equ(v):
    x,y,z=unit(v);e=c.OBLIQUITY
    return math.degrees(math.atan2(y*cos(e)-z*sin(e),x))%360,asin(y*sin(e)+z*cos(e))
def altitude(phi,dec,H):
    return asin(sin(phi)*sin(dec)+cos(phi)*cos(dec)*cos(H))
def top(h,dist):
    from lunar_observer_audit import RE
    return math.degrees(math.atan2(dist*sin(h)-RE,dist*cos(h)))
def geometry(cl,t,A,lat,east):
    n,a,C,W=native_state(cl,t,A)
    ar,dec=equ(C);sunra,sundec=equ(mul(W,-1))
    z,theta=zenith(t,n,lat,east)
    # I.3–5: E = D+S, with exact rational modular arithmetic.
    q=F(t);D=cl.D;E=cl.data['earth'];S=cl.s
    assert E==D+S
    sid=float((360*q*E/D)%360)-90+east-c.LANKA_EAST
    meanHour=delta(360*(t%1)-90+east-c.LANKA_EAST)
    meanSun=track('Sun',t)
    eot=delta(meanSun-sunra)
    trueHour=delta(meanHour+eot)
    fromMean=delta(theta-ar)
    fromApp=delta(sunra+trueHour-ar)
    # IV.23/24/26/28: horizontal half-day circle and horizon shift.
    # kṣitijyā = sin δ tan φ, day-circle radius = cos δ, then multiply by cos φ.
    horizon=sin(dec)*math.tan(math.radians(lat))
    h=altitude(lat,dec,fromMean)
    shanku=asin(cos(lat)*(cos(dec)*cos(fromMean)+horizon))
    vect=asin(dot(unit(C),z))
    alt=top(h,a['moon_distance'])
    from lunar_observer_audit import RE
    direct=asin(dot(unit(sub(C,mul(z,RE))),z))
    # Source IV.32 says to add/subtract lunar vikṣepa to the apakrama.
    # This is a scalar approximation (not the exact rotation of a tilted plane).
    approxdec=asin(sin(c.OBLIQUITY)*sin(a['moon_longitude']))+a['beta_deg']
    literal=top(altitude(lat,approxdec,fromMean),a['moon_distance'])
    # Deliberately wrong clocks, never prediction candidates.
    apparent_as_mean=top(altitude(lat,dec,delta(sunra+meanHour-ar)),a['moon_distance'])
    twice_longitude=top(altitude(lat,dec,delta(fromMean+east-c.LANKA_EAST)),a['moon_distance'])
    local_offset=F(east-c.LANKA_EAST)/360
    local_day=q+local_offset; rebased=local_day-local_offset
    assert rebased==q
    errs=dict(sidereal_deg=delta(theta-sid),mean_apparent_deg=delta(fromMean-fromApp),
      shanku_deg=shanku-h,vector_deg=vect-h,topocentric_deg=direct-alt)
    assert max(map(abs,errs.values()))<1e-6,errs
    return dict(theta=theta%360,moon_ra=ar,moon_declination=dec,sun_ra=sunra,sun_declination=sundec,
      mean_hour_angle=meanHour,true_solar_hour_angle=trueHour,equation_of_time_min=eot*4,
      lunar_hour_angle=fromMean,local_elapsed_day=float(local_day),rebased_day=float(rebased),
      lunar_half_day_radius=cos(dec),kshitijya=horizon,geo_alt=h,top_alt=alt,
      literal_declination=approxdec,literal_alt=literal,invalid_apparent_as_mean_alt=apparent_as_mean,
      invalid_double_longitude_alt=twice_longitude,closure=errs)

def native(log):
    h=frozen();p=physical_native(log);src=source();log('clock_source_ranges',ranges=src)
    cl=clocks(source_counts())['combined'];probes=[]
    for r in p['rows']:
        # Reference-free equatorial sites plus northern/southern midlatitude.
        checkpoints={'phase':r['day'],'axis':r['axis']}
        for e,v in r['edges'].items():
            for side in ('day','first','last'):
                if side in v:checkpoints[e+'_'+side]=v[side]
        for key,t in checkpoints.items():
            for lat,east in ((0.,c.LANKA_EAST),(45.,0.),(-45.,180.)):
                x=geometry(cl,t,r['amp'],lat,east)
                row=dict(k=r['k'],date=r['date'],checkpoint=key,kind=r['kind'],lat=lat,east=east,**x)
                probes.append(row);log('native_clock_closure',**row,state=state_point('combined',cl,t,r['amp']))
    assert frozen()==h
    return dict(physical=p,clock_source_ranges=src,probes=probes,frozen_sha256=h)

def compare(n,log):
    prev=json.loads((ROOT/'validation/lunar_observer.json').read_text())
    ref=json.loads((ROOT/'validation/lunar_observed_phase.json').read_text())
    ev=json.loads((ROOT/'evidence/lunar_observer_sites.json').read_text())
    obs=json.loads((ROOT/'evidence/lunar_contact_observations.json').read_text())
    rows=n['physical']['rows'];bydate={r['date']:r for r in rows}
    cl=clocks(source_counts())['combined'];sites=ev['sites'];refs={r['k']:r['expected'] for r in ref['rows']}
    assert sum(r['kind']==refs[r['k']] for r in rows)==prev['summary']['class_matches']
    controls=[];transfers=[];alts=[];contacts=[];stages=[]
    for r in rows:
        for key,s in sites.items():
            x=geometry(cl,r['day'],r['amp'],s['lat'],s['east'])
            v=dict(k=r['k'],date=r['date'],source=key,kind=r['kind'],expected=refs[r['k']],
                rtu=r['phase_state']['rtu'],ayana=r['phase_state']['ayana'],**x)
            controls.append(v);log('site_clock_phase',**v,state=r['phase_state'])
    lookup={(r['source'],r['k']):r for r in controls}
    for r in controls:
        for m in (6,12,24):
            s=lookup.get((r['source'],r['k']+2*m))
            if s:
                v=dict(source=r['source'],from_date=r['date'],to_date=s['date'],lunations=m,
                  opposite_ayana=r['ayana']!=s['ayana'],from_kind=r['kind'],to_kind=s['kind'],
                  eot_difference_min=s['equation_of_time_min']-r['equation_of_time_min'],
                  declination_difference_deg=s['moon_declination']-r['moon_declination'])
                transfers.append(v);log('clock_recurrence',**v)
    # Approximate reported altitudes: tolerance is a sensitivity, not a
    # measurement-error model. Numerically invert monotonically on ±60 min.
    for z in ev['reported_altitudes']:
        r=bydate[z['date']];s=sites[z['source']];t=day(z['utc']);lat,east=s['lat'],s['east'];A=r['amp']
        x=geometry(cl,t,A,lat,east);target=z['reported_deg']
        def alt(u):return geometry(cl,t+u/1440,A,lat,east)['top_alt']
        vals=[alt(i) for i in range(-60,61)]
        assert all(a>b for a,b in zip(vals,vals[1:]))
        def inv(h):return root(lambda u:alt(u)-h,-60,60)
        intervals={str(e):[inv(target+e),inv(target-e)] for e in (.5,1.,2.)}
        # Fixed native declination vs fixed native hour angle: altitude alone
        # is one scalar constraint. Obtain the meridian-only and declination-
        # only inversions where the branch is locally monotone.
        _,a,C,_=native_state(cl,t,A);dist=a['moon_distance']
        def fH(y):return top(altitude(lat,x['moon_declination'],x['lunar_hour_angle']+y),dist)-target
        hshift=root(fH,-15,15)
        def fd(y):return top(altitude(lat,x['moon_declination']+y,x['lunar_hour_angle']),dist)-target
        # Some points admit no small declination-only root; preserve the failure.
        ds=[i/2 for i in range(-60,61)]
        dr=[root(fd,a,b) for a,b in zip(ds,ds[1:]) if fd(a)*fd(b)<0]
        p=dict(**z,**x,residual_deg=x['top_alt']-target,exact_shift_min=inv(target),
          full_clock_intervals_min=intervals,hour_angle_only_shift_deg=hshift,
          declination_only_shift_roots_deg=dr)
        alts.append(p);log('altitude_inverse',**p,state=state_point('combined',cl,t,A))
    for z in obs['contacts']+obs['stages']:
        r=bydate[z['date']];s=sites[z['source']];t=day(z['utc']);A=r['amp'];e=z['edge']
        x=geometry(cl,t,A,s['lat'],s['east']);edge=r['edges'][e]
        if 'side' in z:
            p=dict(**z,**x,required_advance_min=(edge[z['side']]-t)*1440)
            contacts.append(p);log('contact_clock_inverse',**p,state=state_point('combined',cl,t,A))
        else:
            p=dict(**z,**x,allowed_advance_min=[(edge['first']-t)*1440,(edge['last']-t)*1440])
            stages.append(p);log('stage_clock_interval',**p,state=state_point('combined',cl,t,A))
    def intersection(intervals):return [max(a for a,b in intervals),min(b for a,b in intervals)]
    groups={}
    for e in (.5,1.,2.):
        bands=[a['full_clock_intervals_min'][str(e)] for a in alts]
        h=intersection(bands);stage=intersection([z['allowed_advance_min'] for z in stages if z['source']=='shanos'])
        joint=intersection([h,stage])
        groups[str(e)]=dict(altitude_intersection_min=h,stage_intersection_min=stage,joint_min=joint,
           feasible=joint[0]<=joint[1])
    # Use March earliest visible totality rather than physical onset as
    # additional conservative boundary; freeze exact prior modeled value.
    vis=next(z for r in prev['events'] if r['source']=='shanos' for z in r['contacts'] if z['edge']=='inner' and z['side']=='first')
    z=next(z for z in alts if z['utc'].endswith('T11:04:00'));r=bydate[z['date']];s=sites['shanos']
    earliest=(vis['day']-day(z['utc']))*1440
    # Visible-cap onset at the shifted instant (this is only a diagnostic).
    at_visible=geometry(cl,vis['day'],r['amp'],s['lat'],s['east'])['top_alt']
    season_groups={}
    for key in ('Śiśira','Vasanta','Grīṣma','Varṣā','Śarad','Hemanta','Uttarāyaṇa','Dakṣiṇāyana'):
        rr=[r for r in rows if key in (r['phase_state']['rtu'],r['phase_state']['ayana'])]
        ss=[r for r in controls if key in (r['rtu'],r['ayana'])]
        season_groups[key]=dict(phases=len(rr),class_matches=sum(r['kind']==refs[r['k']] for r in rr),
          native_none=sum(r['kind']=='none' for r in rr),site_views=len(ss),
          eot_min_range=[min(r['equation_of_time_min'] for r in ss),max(r['equation_of_time_min'] for r in ss)],
          literal_declination_max_abs_deg=max(abs(r['literal_declination']-r['moon_declination']) for r in ss))
    summary=dict(phases=len(rows),class_matches=sum(r['kind']==refs[r['k']] for r in rows),
       native_clock_probes=len(n['probes']),site_phase_controls=len(controls),transfers=len(transfers),
       max_closure_deg=max(abs(v) for r in n['probes']+controls for v in r['closure'].values()),
       literal_declination_max_abs_deg=max(abs(r['literal_declination']-r['moon_declination']) for r in n['probes']+controls),
       altitude_literal_max_abs_change_deg=max(abs(r['literal_alt']-r['top_alt']) for r in alts),
       eot_at_altitudes_min=[min(r['equation_of_time_min'] for r in alts),max(r['equation_of_time_min'] for r in alts)],
       hays_required_advances_min=[r['required_advance_min'] for r in contacts],
       hays_advance_spread_min=max(r['required_advance_min'] for r in contacts)-min(r['required_advance_min'] for r in contacts),
       shanos_earliest_visible_totality_advance_min=earliest,shanos_altitude_at_visible_totality_deg=at_visible,
       all_stage_intersection_min=intersection([r['allowed_advance_min'] for r in stages]))
    log('summary',**summary,shanos_clock_intervals=groups,season_groups=season_groups)
    return dict(summary=summary,altitudes=alts,contacts=contacts,stages=stages,shanos_clock_intervals=groups,
       season_groups=season_groups,site_phase_controls=controls,transfers=transfers,repair_installed=False)

if __name__=='__main__':
    with investigation('lunar_frame_clock',question='Can one source-supported local clock or declination interpretation resolve the observed lunar discrepancies?',
       verses=['I.3–5','III.2–5','IV.13–14','IV.23–28','IV.32'],units='Kali days, UTC, degrees, minutes; native fixed zodiac',
       backend='frozen combined witness; exact jyā geometry, no fit or observer initialization') as log:
        p=native(log);h=fingerprint(p);log('native_frozen',sha256=h,phases=len(p['physical']['rows']))
        q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
        print(json.dumps(dict(native_prediction_sha256=h,clock_source_ranges=p['clock_source_ranges'],
          frozen_sha256=p['frozen_sha256'],baseline_changed=False,constants_changed=False,
          reference_before_prediction=False,**q),ensure_ascii=False,separators=(',',':'),allow_nan=False))
