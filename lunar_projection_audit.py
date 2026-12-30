"""Historical nodal longitude projection and higher-order jyā audit.

Pure root and previous historical profile untouched. Acyuta is a later
Kerala author, rather than a verse of ABH. Reapply the two source methods
independently, including no-eclipse phases; NASA strictly downstream.
"""
from functools import lru_cache
from statistics import mean
from math import asin, atan2, cos, sin, radians, degrees, sqrt
import json
import canon as c
from aryabhatiya import calendar_jd, circle, delta
from combined_audit import digest
from diagnostics import investigation
from eclipse_residual_audit import scan, reviewed
from evection_audit import second
from gola import root
from kali_state_audit import ROOT, source_counts
from pattern_audit import J, R, STEP, QS, QM, SR, MR, jy, aj, latitude
from reverse_samskara_audit import HistoricalClock
from season_clock_audit import AUDIT_PERIODS
from tithi_clock_audit import fingerprint
from recent_eclipses import ut

PROFILES={'prior': ('linear','none'), 'govinda': ('govinda','none'),
          'acyuta': ('linear','acyuta'), 'both': ('govinda','acyuta'),
          'exact_plane_control': ('linear','exact')}
SOURCES=[
 ['AB IV.3; Bhāskara, cached lines 6085–6114','apamaṇḍalasya candraḥ pātāt; tasmin candramāḥ bhramati','Inclined lunar circle intersects the ecliptic at the moving node; inclination four and a half degrees. The commentary does not prescribe a separate reduction of longitude.','https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'],
 ['MB IV.22, Govindasvāmin, prakaraṇa 08.73–75','गच्छद्यातेत्यादिना; त्रिभिस्ताडिताद् वेदैः द्वितीयराशौ षड्भिश्च','Second-order correction to a fractional tabular jyā cell, distinct coefficients in the three signs. Inverse by re-evaluation.','https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/'],
 ['Acyuta, Sphuṭanirṇaya IV.2, quoted in Rāśigolasphuṭānīti 47','antyakṣepaśarāhatam ... vikṣepakoṭyā haret','Later source, reduce inclined lunar longitude by sine times cosine times maximum-latitude versine divided by cosine of actual latitude; subtract in odd quadrant, add in even. Sanskrit quotation printed by K. V. Sarma, 1972, p. 13.','https://www.rarebooksocietyofindia.org/book_archive/196174216674_10153030067961675.pdf#page=28'],
 ['TS VIII.1–7, Yuktidīpikā','bhagolasthaṃ hi sarvatra pātendrāntaram iṣyate','Compose only as a historical sensitivity: ecliptic first longitude feeds the existing second-distance geometry, not a claim that ABH or TS explicitly prescribed this composition.','https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/07/'],
]

def govinda(a):
    """MB IV.22: preserve the 24 exact table knots, improve interpolation.

    First sign 3/4 (d_prev-d), second sign 3/6 (d_prev-d);
    third sign d/(1,3,... counted backward). Multiply by f(1-f).
    Symmetry supplies the preceding cell at 0: equal first differences.
    """
    a=a%360;sgn=-1 if a>180 else 1;a=a%180
    x=min(a,180-a)/float(STEP);i=min(int(x),23);f=x-i
    d=J[i+1]-J[i];p=J[i]-J[i-1] if i else d
    q=(p-d)*(.75 if i<8 else .5) if i<16 else d/(2*(23-i)+1)
    return sgn*(J[i]+d*f+q*f*(1-f))

def govinda_inverse(y):
    """Invert the same monotone interpolant, not a different sine table."""
    sign=-1 if y<0 else 1;y=abs(y)
    if y==0:return 0.
    if y>=R:
        assert y<=R+1e-9
        return sign*90.
    i=next(i for i in range(24) if J[i+1]>=y)
    lo,hi=i*float(STEP),(i+1)*float(STEP)
    for _ in range(48):
        mid=(lo+hi)/2
        if govinda(mid)<y:lo=mid
        else:hi=mid
    return sign*(lo+hi)/2

def manda(a,q,j,inv):
    b,A=j(a),j(90-a);q=float(q)
    K=(q*A+sqrt(A*A+(1-q*q)*b*b))/(1-q*q)
    return -inv(q*b),K

def reduction(n,method):
    """Signed Acyuta projection and exact-plane independent numeric control.

    The tabulated correction is a jyā: convert with inverse jyā. The
    original inclination is retained; beta here is the first orbit latitude.
    """
    F=delta(n['moon']-n['pata']);i=float(c.INCL[1])
    if method=='none':return 0.
    if method=='exact':
        a=radians(F);w=radians(i)
        return delta(degrees(atan2(cos(w)*sin(a),cos(a)))-F)
    beta=latitude(F,'inverse')
    # J(F) J(90-F) (R-J(90-i)) / [R J(90-beta)] -> jyā units.
    y=jy(F)*jy(90-F)*(R-jy(90-i))/(R*jy(90-beta))
    return -aj(y)

class ProjectionClock(HistoricalClock):
    def __init__(self,counts,name):
        super().__init__(counts,'paramesvara');self.name=name
    @lru_cache(maxsize=32768)
    def state(self,t,mode):
        n=super().state(t,mode)
        interp,project=PROFILES[self.name]
        n=n.copy()
        n['longitude_before_interpolation']=n['moon']
        n['solar_before_interpolation']=n['sun']
        if interp=='govinda':
            for key,q,rad in (('sun',QS,SR),('moon',QM,MR)):
                e,K=manda(n[key+'_anomaly'],q,govinda,govinda_inverse)
                n[key+'_manda']=e
                n[key]=circle(n[key+'_mean']+e)
                n[key+'_distance']=float(rad)*K/R
        n['moon_orbit_longitude']=n['moon']
        z=reduction(n,project)
        n['projection_deg']=z
        n['moon']=circle(n['moon']+z)
        return n

def get_gap(clock,t,angle,visual):
    n=clock.state(t,'direct')
    e=second(n)['longitude_correction_deg'] if visual else 0.
    return delta(n['moon']+e-n['sun']-angle)

def state_note(clock,t):
    n=clock.state(t,'direct')
    return dict(day=t,ut=ut(t),sun=n['sun'],moon=n['moon'],apsis=n['mandocca'],pata=n['pata'],
                sun_mean=n['sun_mean'],moon_mean=n['moon_mean'],sun_manda=n['sun_manda'],moon_manda=n['moon_manda'],
                lunar_anomaly=n['moon_anomaly'],node_arg=delta(n['moon_orbit_longitude']-n['pata']),
                projection_deg=n['projection_deg'],interpolation_moon_deg=delta(n['moon_orbit_longitude']-n['longitude_before_interpolation']),
                interpolation_sun_deg=delta(n['sun']-n['solar_before_interpolation']),
                visual_correction=second(n)['longitude_correction_deg'])

def frozen():
    # Also freeze previously published historical and geometry sources.
    import hashlib
    base=digest()
    for f in ('reverse_samskara_audit.py','eclipse_residual_audit.py','evection_audit.py','pattern_audit.py','kali_state_audit.py'):
        base[f]=hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
    return base

def native(log):
    before=frozen();counts=source_counts()
    clocks={p:ProjectionClock(counts,p) for p in PROFILES}
    # Numerical table checks cover the entire quadrant, not just eclipses.
    grid=[i/16 for i in range(1441)]
    max_linear=max(abs(jy(x)-R*sin(radians(x))) for x in grid)
    max_govinda=max(abs(govinda(x)-R*sin(radians(x))) for x in grid)
    max_inverse=max(abs(govinda_inverse(govinda(x))-x) for x in grid)
    knots=[govinda(i*float(STEP))-J[i] for i in range(25)]
    assert max(map(abs,knots))==0 and max_inverse<1e-8
    interp=dict(max_linear_jya_error=max_linear,max_govinda_jya_error=max_govinda,max_inverse_deg=max_inverse,knots_unchanged=25)
    log('interpolation_check',**interp)
    periods={}
    base=clocks['prior'];root_clock=HistoricalClock(counts,'root')
    for period,(start,end) in AUDIT_PERIODS.items():
        a,b=(calendar_jd(x)-c.EPOCH_UT for x in (start,end));Q=float(base.H)/2
        rows=[]
        for j in range(int(a/Q)-2,int(b/Q)+3):
            angle=90*(j%4);center=j*Q
            # The historical prior phase and root count identify the window
            # by strict original roots, even on the calendar boundaries.
            # Use uncorrected Clock via explicit phase gap below.
            if angle%180==0:
                t0=root_clock.phase(j//2,'direct')[0]
            else:
                t0=root(lambda t:delta(root_clock.state(t,'direct')['moon']-root_clock.state(t,'direct')['sun']-angle),center-1.5,center+1.5)
            if not a<=t0<b:continue
            r=dict(j=j,angle=angle,profiles={})
            for p,cl in clocks.items():
                t=root(lambda x:get_gap(cl,x,angle,False),center-1.5,center+1.5)
                v=root(lambda x:get_gap(cl,x,angle,True),center-1.5,center+1.5)
                assert abs(get_gap(cl,t,angle,False))<1e-7
                assert abs(get_gap(cl,v,angle,True))<1e-7
                n=state_note(cl,t)
                q=dict(first=t,visual=v,state=n)
                if angle%180==0:
                    assert abs(t-v)<1e-8
                    q['eclipse']=scan(cl,j//2,t,'full','tangent',True)
                r['profiles'][p]=q
                log('native_phase_projection',period=period,j=j,angle=angle,profile=p,**q)
            rows.append(r)
        periods[period]=rows
    assert frozen()==before
    return dict(periods=periods,interpolation=interp,frozen_sha256=before)

def stats(rows,profile):
    ps=[q['profiles'][profile] for q in rows]
    err=[v['visual_error_min'] for v in ps]
    es=[(q,v) for q,v in zip(rows,ps) if q['angle']%180==0]
    events=[v for q,v in es if q['id']]
    durations=[v['duration_errors'] for v in events if 'duration_errors' in v]
    contacts=[abs(x) for v in events for x in v.get('contact_errors',{}).values()]
    return dict(count=len(err),visual_mae=mean(map(abs,err)),bias=mean(err),first_mae=mean(abs(v['first_error_min']) for v in ps),
                min=min(err),max=max(err),late=sum(x>0 for x in err),
                max_profile_shift_min=max(abs(v['visual_shift_min']) for v in ps),
                angular_gap_mae_arcmin=mean(abs(v['gap_arcmin']) for v in ps),
                phase_matches=len(es),class_matches=sum(v['kind']==q['expected'] for q,v in es),
                repaired=sum(v['kind']==q['expected'] and q['profiles']['prior']['kind']!=q['expected'] for q,v in es),
                regressed=sum(v['kind']!=q['expected'] and q['profiles']['prior']['kind']==q['expected'] for q,v in es),
                event_phase_mae=mean(abs(v['visual_error_min']) for v in events) if events else None,
                peak_mae=mean(abs(v['peak_error_min']) for v in events) if events else None,
                duration_mae={e:mean(abs(v[e]) for v in durations) for e in ('penumbra','outer','inner')} if durations else {},
                contact_mae=mean(contacts) if contacts else None,contact_count=len(contacts))

def jpl_decomposition(rows,log):
    """Same-clock independent reference diagnostics, never a forward input.

    Osculating two-body proxy means are not unique physical mean elements.
    Common longitude origin cancels; the reference plane is EMB orbital.
    """
    from drift_audit import reference as ref
    vectors=json.loads((ROOT/'evidence/de441_drift.json').read_text())
    assert vectors['model']=='DE441'
    data=[]
    clocks={p:ProjectionClock(source_counts(),p) for p in ('prior','both')}
    for q in rows:
        if q['period']!='recent' or q['angle']%180:continue
        jd=calendar_jd(q['date'])
        r=min(vectors['rows'],key=lambda row:abs(row[0]-jd))
        assert abs(r[0]-jd)<2e-8
        b=ref(r);item=dict(date=q['date'],id=q['id'],jd=r[0],reference_offset_seconds=(r[0]-jd)*86400,profiles={})
        for name,cl in clocks.items():
            n=cl.state(r[0]-c.EPOCH_UT,'direct');v=second(n)
            # Exact cyclic angular decomposition in a common geocentric
            # geometry, using a reference-dependent osculating mean proxy.
            terms=dict(mean_elongation=delta(n['moon_mean']-n['sun_mean']-b['moon_mean']+b['sun_mean']),
                       lunar_manda=delta(n['moon_manda']-b['moon_eq']),
                       negative_solar_manda=-delta(n['sun_manda']-b['sun_eq']),
                       node_projection=n['projection_deg'],second_longitude=v['longitude_correction_deg'])
            gap=delta(n['moon']+v['longitude_correction_deg']-n['sun']-b['moon']+b['sun'])
            closure=delta(sum(terms.values())-gap)
            assert abs(closure)<1e-10
            row=dict(**{k:60*a for k,a in terms.items()},true_elongation=60*gap,
                     reference_geometric_phase_gap=60*delta(b['moon']-b['sun']-q['angle']),
                     node_relative_sun=60*delta(n['pata']-n['sun']-b['node']+b['sun']),
                     apsis_relative_sun=60*delta(n['mandocca']-n['sun']-b['moon_apsis']+b['sun']),
                     closure_arcmin=60*closure)
            item['profiles'][name]=row
            log('same_clock_DE441_decomposition',date=item['date'],jd=r[0],profile=name,
                native_state=n,reference=b,arcmin=row)
        data.append(item)
    assert len(data)==49
    summary={}
    for name in clocks:
        profile=[r['profiles'][name] for r in data]
        summary[name]={k:dict(mean=mean(v[k] for v in profile),mae=mean(abs(v[k]) for v in profile),
                        min=min(v[k] for v in profile),max=max(v[k] for v in profile))
                       for k in profile[0]}
    log('same_clock_DE441_summary',summary=summary)
    return dict(source=vectors['source'],frame=vectors['frame'],count=len(data),rows=data,summary=summary,
                caveat='Instantaneous two-body osculating proxies, not independently established mean elements; no fitted corrections.')

def compare(p,log):
    # Reference files cannot affect any native root, geometry or profile selection.
    qs=json.loads((ROOT/'evidence/nasa_quarter_phases_2021_26.json').read_text())['phases']
    detail=json.loads((ROOT/'evidence/nasa_eclipse_residual_contacts.json').read_text())['events']
    old=json.loads((ROOT/'validation/eclipse_residual.json').read_text())
    base_by_k={v[0]:v for v in old['phase_rows']}
    prior_cases={r['k']:r for r in old['cases']}
    clocks={n:ProjectionClock(source_counts(),n) for n in PROFILES}
    out=[]
    for (period,rows) in p['periods'].items():
        for r in rows:
            angle=r['angle'];t=r['profiles']['prior']['first']
            found=[x for x in qs if x['angle']==angle and abs(calendar_jd(x['ut'])-c.EPOCH_UT-t)<1]
            assert len(found)==1,(period,angle,ut(t),len(found))
            b=found[0];d=calendar_jd(b['ut'])-c.EPOCH_UT
            q=dict(period=period,j=r['j'],angle=angle,date=b['ut'],id='',expected=None,profiles={})
            k=r['j']//2
            if angle%180==0:
                q['expected']=base_by_k[k][2]
                q['id']=prior_cases.get(k,{}).get('id','')
            for name,v in r['profiles'].items():
                st=v['state'];n=state_note(clocks[name],d)
                g=get_gap(clocks[name],d,angle,True)*60
                x=dict(first_error_min=(v['first']-d)*1440,visual_error_min=(v['visual']-d)*1440,
                       visual_shift_min=(v['visual']-r['profiles']['prior']['visual'])*1440,
                       gap_arcmin=g,node_arg=n['node_arg'],projection_arcmin=n['projection_deg']*60,
                       lunar_manda_change_arcmin=n['interpolation_moon_deg']*60,solar_manda_change_arcmin=n['interpolation_sun_deg']*60,
                       second_correction_arcmin=n['visual_correction']*60,solar_deg=n['sun'],lunar_anomaly=n['lunar_anomaly'])
                if angle%180==0:
                    e=v['eclipse'];x.update(kind=e['kind'],gaps={key:val['gap'] for key,val in e['edges'].items()})
                    if name=='prior':
                        assert x['kind']==base_by_k[k][4][3]
                        assert abs(x['visual_error_min']-base_by_k[k][3][3])<1e-5
                    if q['id']:
                        ref=detail[q['id']];peak=calendar_jd(ref['td'])-c.EPOCH_UT-ref['dt']/86400
                        x['peak_error_min']=(e['peak']-peak)*1440
                        if angle==180:
                            x['duration_errors']={a:e['edges'][a].get('duration',0.)-ref['duration'][a] for a in ('penumbra','outer','inner')}
                            x['contact_errors']={}
                            for edge,labels in [('penumbra',('P1','P4')),('outer',('U1','U4')),('inner',('U2','U3'))]:
                                if 'first' not in e['edges'][edge]:continue
                                for label,key in zip(labels,('first','last')):
                                    if label not in ref.get('contacts',{}):continue
                                    z=calendar_jd(ref['date']+'T'+ref['contacts'][label])-c.EPOCH_UT
                                    z=min((z-1,z,z+1),key=lambda w:abs(w-peak))
                                    x['contact_errors'][label]=(e['edges'][edge][key]-z)*1440
                q['profiles'][name]=x
                log('reverse_angle_at_reference',period=period,j=r['j'],profile=name,reference_ut=b['ut'],
                    native_state_at_reference=n,**x)
            # Exact signed modular identity: residual at a fixed reference
            # instant = old gap + Δ lunar first − Δ solar + Δ second correction.
            for name,v in q['profiles'].items():
                n=state_note(clocks[name],d);bstate=state_note(clocks['prior'],d)
                reconstructed=delta((q['profiles']['prior']['gap_arcmin']+
                    60*(delta(n['moon']-bstate['moon'])-delta(n['sun']-bstate['sun'])+
                        n['visual_correction']-bstate['visual_correction']))/60)*60
                assert abs(reconstructed-v['gap_arcmin'])<1e-8
            out.append(q);log('reference_phase_projection',**q)
    assert len(out)==len(qs)==296 and len({q['date'] for q in out})==296
    groups={}
    for per in (*p['periods'],'all'):
        rs=[q for q in out if per=='all' or q['period']==per]
        for name,rows in [('all',rs),('syzygy',[q for q in rs if q['angle']%180==0]),('quarter',[q for q in rs if q['angle']%180==90])]:
            groups[per+'/'+name]={k:stats(rows,k) for k in PROFILES}
    # Seasonal grouping uses native zodiac quadrants, not Gregorian seasons
    # or actual solstice dates; lunar anomaly sign separates manda branches.
    recent=[q for q in out if q['period']=='recent' and q['angle']%180==0]
    seasons={}
    for q in recent:
        label=str(int(q['profiles']['prior']['solar_deg']//90)*90)+'°–'+str((int(q['profiles']['prior']['solar_deg']//90)+1)*90)+'°'
        seasons.setdefault(label,[]).append(q)
    seasons={k:dict(count=len(rs),prior_bias=mean(q['profiles']['prior']['visual_error_min'] for q in rs),
                  corrected_bias=mean(q['profiles']['both']['visual_error_min'] for q in rs)) for k,rs in seasons.items()}
    log('summary',groups=groups,seasons=seasons)
    return dict(rows=out,summary=groups,native_solar_quadrants=seasons,geocentric=jpl_decomposition(out,log))

def run(log):
    p=native(log);h=fingerprint(p);log('prediction_freeze',sha256=h)
    result=compare(p,log)
    assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return dict(sources=SOURCES,profiles=PROFILES,interpolation=p['interpolation'],
                frozen_sha256=p['frozen_sha256'],predictions_sha256=h,
                constants_changed=False,observer_locations=False,reference_before_predictions=False,**result)

if __name__=='__main__':
    with investigation('lunar_projection_phase',question='Can nodal ecliptic projection and source interpolation explain the remaining Sun–Moon phase and eclipse discrepancies?',
            verses=['AB IV.3, I.10–12','MB IV.22','Sphuṭanirṇaya IV.2 / Rāśigolasphuṭānīti 47','TS VIII.1–7'],
            units='elapsed Kali civil days, UT, degrees and arcminutes, yojana, minutes',
            backend='HistoricalClock; distinct opt-in source variants; exact-plane check; NASA downstream only') as log:
        print(json.dumps(reviewed(run(log)),ensure_ascii=False,separators=(',',':'),allow_nan=False))
