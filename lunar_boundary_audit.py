"""Native shadow-boundary audit. Reference labels only after frozen prediction hash.

All inversions are necessary local inequalities, not corrections. The two
transmitted latitude variants are applied uniformly as diagnostic profiles.
"""
import json, math, hashlib, base64, gzip, re
from aryabhatiya import calendar_jd,delta,jya,arc
import canon as c
from diagnostics import investigation
from kali_state_audit import ROOT,Clock,source_counts
from obliquity_audit import frozen as previous_frozen,geometry_vector
from eclipse_residual_audit import scan,RE,RM,RS
from lunar_projection_audit import ProjectionClock,get_gap
from evection_audit import at,second
from pattern_audit import latitude
from solar_manda_audit import START,END
from gola import root
from tithi_clock_audit import fingerprint
from recent_eclipses import ut

WITNESSES=[
 ('IV.3',6108,6109,'sphuṭacandramasaḥ pātaḥ viśodhyate'),
 ('IV.34',6937,6938,'ardhapañcamena guṇitā trijyābhaktā vikṣepaḥ'),
 ('IV.39–40',7009,7027,'chāyāgracandravivaram'),
 ('IV.41–42',7035,7059,'yāvat aviśeṣam'),
 ('IV.48',7240,7250,'dakṣiṇavikṣepe')]
PROFILES=('full','literal_latitude','mb_latitude','mb_both')
HALF_WIDTH=10 # diagnostic local shift interval, NOT a new orbital parameter

def frozen():
    d=previous_frozen()
    for f in ('obliquity_audit.py','eclipse_residual_audit.py','evection_audit.py','pattern_audit.py','canon.py'):
        d[f]=hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
    return d

def source():
    counts=source_counts()
    page=(ROOT/'index.html').read_text()
    payload=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1])))
    lines='\n'.join(v[1] for v in payload.values()).splitlines()
    rows=[]
    for v,a,b,cue in WITNESSES:
        s='\n'.join(lines[a-1:b]);assert cue in ' '.join(s.split()),(v,cue)
        rows.append(dict(verse=v,start=a,end=b,cue=cue,sha256=hashlib.sha256(s.encode()).hexdigest()))
    return counts,rows

def intervals(arg,minimum):
    """All node displacements, degrees [-180,180], attaining |u| away
    from either node. From the inverse tabular jyā, both signed quadrants.
    At the boundary equality only tangency, not complete clearance.
    """
    out=[]
    for a,b in ((minimum,180-minimum),(180+minimum,360-minimum)):
        for k in range(-2,3):
            lo=max(-180,arg-b+360*k);hi=min(180,arg-a+360*k)
            if lo<=hi:out.append([lo,hi])
    return sorted(out)

def intersect(sets):
    out=[[-180,180]]
    for seq in sets:
        out=[[max(a,c),min(b,d)] for a,b in out for c,d in seq if max(a,c)<=min(b,d)]
    return sorted(out)

def inverse(n,k,d,v,edge,original):
    S,M=v['sun_distance'],v['moon_distance']
    b=v['beta_deg'];ratio=n['moon_distance']/M
    arg=delta(n['moon']-n['pata'])
    e=math.radians(delta(v['moon_longitude']-n['sun']-180))
    br=math.radians(b)
    x=M*math.cos(br)*math.cos(e)
    h=M*math.hypot(math.sin(br),math.cos(br)*math.sin(e))
    pen=edge=='penumbra'
    q=(RS+RE if pen else RS-RE)/S
    # Exterior tangent in the lunar meridian: normal projection of the
    # target-centre displacement minus sum of Earth/Moon radii.
    sign=-1 if pen else 1
    signed=h*math.sqrt(1-q*q)+sign*q*x-RE-RM
    gap=max(-RM,signed)
    assert abs(gap-original)<1e-7,(gap,original)
    # Exact decomposition, same state: transverse height versus limiting
    # tangent slope, physical radii. No reference value is used.
    f=lambda z:geometry_vector(S,M,n['sun'],v['moon_longitude'],z,k,0)['gaps'][edge]
    target=root(f,0,10) if f(0)<=0<=f(10) else None
    angle_bound=None;allowed=[];nearest=None
    if target is not None and target/ratio<=c.INCL[1]:
        angle_bound=arc(c.R*jya(target/ratio)/jya(c.INCL[1]))
        allowed=intervals(arg,angle_bound)
        if any(a<=0<=b for a,b in allowed):nearest=0.
        else:nearest=min((z for pair in allowed for z in pair),key=abs)
        # Independently check nearest boundary using full forward geometry.
        bn=latitude(arg-nearest,'inverse')*ratio
        if nearest!=0:assert abs(f(bn))<1e-6,(f(bn),arg,nearest)
    # Under TS VIII.6–7 the linear latitude-height proxy is unchanged by
    # K2 transfer; exact sine height differs only by the arc/chord remainder.
    before=n['moon_distance']*math.radians(v['latitude_before_scale_deg'])
    after=M*br
    assert abs(before-after)<1e-8
    return dict(day=d,ut=ut(d),gap=original,signed_clearance=signed,axis_height_yojana=h,
        axial_distance_yojana=x,normal_height_yojana=h*math.sqrt(1-q*q),
        signed_taper_term_yojana=sign*q*x,earth_plus_moon_radius_yojana=RE+RM,
        moon_first_yojana=n['moon_distance'],moon_second_yojana=M,sun_distance_yojana=S,
        latitude_arcmin=b*60,latitude_before_arcmin=v['latitude_before_scale_deg']*60,
        elongation_from_opposition_deg=math.degrees(e),node_arg_deg=arg,node_deg=n['pata'],
        linear_height_before=before,linear_height_after=after,
        exact_height_change=M*math.sin(br)-n['moon_distance']*math.sin(math.radians(v['latitude_before_scale_deg'])),
        target_abs_lat_arcmin=target*60 if target is not None else None,
        target_folded_arg_deg=angle_bound,allowed_node_displacement_intervals_deg=allowed,
        nearest_node_displacement_deg=nearest)

def native(log):
    before=frozen();counts,w=source();log('source_boundary',counts=counts,witnesses=w)
    cl=Clock(counts);clock=ProjectionClock(counts,'both')
    a,b=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    for k in range(int(a/float(cl.H))-2,int(b/float(cl.H))+3):
        if not k%2:continue
        t0,_=cl.phase(k,'direct')
        if not a<=t0<b:continue
        centre=float(k*cl.H);t=root(lambda x:get_gap(clock,x,180,True),centre-1.5,centre+1.5)
        profiles={p:scan(clock,k,t,p,'tangent',True) for p in PROFILES}
        amp=second(clock.state(t,'direct'))['amplitude_yojana']
        boundaries={}
        for e in ('penumbra','outer'):
            r=profiles['full']['edges'][e];d=r['day'];n=clock.state(d,'direct');v=at(n,False,'full',amp)
            boundaries[e]=inverse(n,k,d,v,e,r['gap'])
        ss=clock.state(t,'direct')
        row=dict(k=k,day=t,ut=ut(t),sun=ss['sun'],node=ss['pata'],boundaries=boundaries,
            profiles={p:dict(kind=v['kind'],edges=v['edges']) for p,v in profiles.items()})
        rows.append(row);log('native_lunar_boundaries',**row)
    assert len(rows)==74 and frozen()==before
    return dict(rows=rows,witnesses=w,counts=counts,frozen_sha256=before,
                constants_changed=False,controls_installed=False,reference_before_predictions=False)

def compare(p,log):
    ref=json.loads((ROOT/'validation/obliquity.json').read_text())
    by={r['k']:r for r in ref['phase_comparison'] if r['angle']==180}
    rows=[]
    for r in p['rows']:
        e=by[r['k']]
        assert r['profiles']['full']['kind']==e['kind']
        assert abs(r['day']-next(x['day'] for x in ref['rows'] if x['k']==r['k']))<1e-9
        z=dict(k=r['k'],ut=e['ut'],id=e['id'],expected=e['expected'],period=e['period'],
            native_equinox_distance_deg=e['native_equinox_distance_deg'],kinds={k:v['kind'] for k,v in r['profiles'].items()},
            boundaries=r['boundaries'])
        rows.append(z);log('reference_compare',**z)
    summary={}
    for name in PROFILES:
        def matches(rs):return sum(r['kinds'][name]==r['expected'] for r in rs)
        summary[name]=dict(all_matches=matches(rows),recent_matches=matches([r for r in rows if r['period']=='recent']),
            repaired=sum(r['kinds']['full']!=r['expected']==r['kinds'][name] for r in rows),
            regressed=sum(r['kinds']['full']==r['expected']!=r['kinds'][name] for r in rows))
    bad=[r for r in rows if r['kinds']['full']!=r['expected']]
    sets=[];small=[];cases=[]
    for r in bad:
        edge='penumbra' if r['expected']=='none' else 'outer'
        d=r['boundaries'][edge];seq=d['allowed_node_displacement_intervals_deg']
        s=intersect([seq,[[-HALF_WIDTH,HALF_WIDTH]]])
        sets.append(seq);small.append(s)
        cases.append(dict(k=r['k'],reference_ut=r['ut'],id=r['id'],expected=r['expected'],edge=edge,
                          native=r['kinds']['full'],**d,local_intervals_deg=s))
    all_local=intersect(small)
    global_set=intersect(sets)
    # For every previously correct non-eclipse/penumbral phase, absence
    # of the forbidden deeper edge must hold at ALL instants, including
    # its original minimum. Intersect these necessary conditions at fixed
    # instants. No time/rate fitting or candidate propagation.
    remainder=global_set;eliminators=[]
    for r in rows:
        if r['kinds']['full']!=r['expected'] or r['expected'] not in ('none','penumbral'):continue
        e='penumbra' if r['expected']=='none' else 'outer'
        d=r['boundaries'][e]
        assert d['target_folded_arg_deg'] is not None
        new=intersect([remainder,d['allowed_node_displacement_intervals_deg']])
        if new!=remainder:
            item=dict(ut=r['ut'],k=r['k'],edge=e,expected=r['expected'],remaining_intervals_deg=new,
                      allowed_intervals_deg=d['allowed_node_displacement_intervals_deg'])
            eliminators.append(item);log('common_displacement_control',**item)
        remainder=new
        if not remainder:break
    # Descriptive count, not a significance test or a new threshold policy.
    # Radius-defined scale: relevant exterior boundary within one half of
    # Moon radius; compare every lunar phase, whether a real eclipse or not.
    def near(r):return any(abs(d['signed_clearance'])<=RM/2 for d in r['boundaries'].values())
    sector=[r for r in rows if r['native_equinox_distance_deg']<=30]
    risk=dict(total_lunar=len(rows),near_boundary=sum(near(r) for r in rows),
      near_sector_count=len(sector),near_sector_boundary=sum(near(r) for r in sector),
      outside_sector_boundary=sum(near(r) for r in rows if r not in sector),
      near_boundary_failures=sum(near(r) for r in bad),boundary_scale_yojana=RM/2)
    out=dict(summary=summary,comparisons=rows,cases=cases,local_window_deg=HALF_WIDTH,
      local_common_intervals_deg=all_local,global_necessary_intervals_deg=global_set,control_intersection_deg=remainder,control_eliminators=eliminators,sector_risk=risk,
      max_linear_height_difference_yojana=max(abs(d['linear_height_before']-d['linear_height_after']) for r in rows for d in r['boundaries'].values()),
      max_exact_height_change_yojana=max(abs(d['exact_height_change']) for r in rows for d in r['boundaries'].values()))
    log('boundary_disposition',**{k:v for k,v in out.items() if k!='comparisons'})
    return out

def run(log):
    p=native(log);h=fingerprint(p);log('predictions_frozen',sha256=h)
    return dict(**p,**compare(p,log),predictions_sha256=h)

if __name__=='__main__':
    with investigation('lunar_boundary_frozen',verses=['4.3','4.34','4.38','4.39','4.40','4.41','4.42','4.48'],
        question='Do all residuals permit one local node displacement or a source latitude variant?',
        units='native days, yojana, degrees, arcminutes; catalogue only after freeze') as log:
        print(json.dumps(run(log),ensure_ascii=False,indent=2,allow_nan=False))
