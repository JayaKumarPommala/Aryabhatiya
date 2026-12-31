"""Ujjain local validation and remaining 17 global residuals; frozen source.

Native candidate runs are sealed before opening Swiss labels. Reference-only
factorial substitutions diagnose, never initialise or feed a forward prediction.
"""
import argparse, base64, ctypes as ct, gzip, hashlib, itertools, json, math as m, re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import canon as c
from aryabhatiya import calendar_jd, circle, delta, jya, arc
from gola import root, minimum
from diagnostics import investigation
from swiss_full_scale import Swiss, Clock, BASE, ORBITAL, H, T0, T1, AU, frozen, hash_file, seal, jdut
from swiss_eclipse_trace import arc_minimum, extrema, phase_root, geometry, label, PROFILE, RE, RS, RM
from lunar_seasonal_audit import context
from lunar_observer_audit import vec, angle, add, sub, unit, mul, dot, cross, norm, clamp, lonlat
from kali_drift_forecast import error_metrics
from intersection_audit import beta_from_arg
# Representative GeoNames city centre, spherical zero-height bench.
LAT,EAST,ELEV=23.18239,75.77643,0.
SITE=dict(latitude=LAT,longitude=EAST,elevation_m=ELEV,source='https://www.geonames.org/1253914/ujjain.html',
          description='Representative Ujjain city centre; ideal spherical zero-height horizon, not a surveyed instrument')
OLD=BASE/'validation/swiss_full_scale.json'; PRIOR=BASE/'validation/swiss_eclipse_trace.json'
REFERENCE=(6378.14,696000.,1738.15) # Swiss pinned swecl.c reference only, km
GLOBAL=('mean','direct','tangent','direct_tangent','literal_lunar_chord')
LOCAL=('native','overlay','mean','direct_tangent')
def source_ranges():
    p=(BASE/'index.html').read_text()
    d=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',p)[1])))
    lines='\n'.join(v[1] for v in d.values()).splitlines()
    specs=[('I.6',644,716,'candramasaḥ liptā daśayojanāni'),('I.7',757,759,'madhyamayojanakarṇena madhyamaḥ, sphuṭena sphuṭaḥ'),
        ('I.8',809,860,'śaśivikṣepaḥ apamaṇḍalāt jhārdham'),('IV.3',6085,6193,'sphuṭacandramasaḥ'),
        ('IV.14',6537,6569,'deśāntaraphalam'),('IV.33–34',6889,6916,'kṣitije svā dṛkchāyā'),
        ('IV.39–40',7007,7032,'bhūcchāyādīrghatvam'),('IV.41–42',7033,7059,'yāvat aviśeṣam'),
        ('IV.48',7163,7265,'candrasya pātabhagaṇasādhanam')]
    out=[]
    for v,a,b,cue in specs:
        t='\n'.join(lines[a-1:b]);assert cue in ' '.join(t.split()),(v,cue)
        out.append(dict(verse=v,start=a,end=b,cue=cue,sha256=hashlib.sha256(t.encode()).hexdigest()))
    return out

def exact_cone(s,mo,el,beta,solar,radii=(RE,RS,RM)):
    """Same fixed radii, analytic external tangent to two finite spheres.
    Geometry-only sensitivity, not an alternative transmitted shadow law.
    Tangent cone side uses unit-normal distance and unchanged apex.
    """
    re,rs,rm=radii;ang,b=map(m.radians,(el,beta))
    xm=mo*m.cos(b)*m.cos(ang);h0=mo*m.hypot(m.cos(b)*m.sin(ang),m.sin(b))
    if solar:
        d=m.hypot(s-xm,h0);x=(s*xm-mo*mo)/d;h=s*h0/d
        k=(rs-rm)/d;kp=(rs+rm)/d;co=m.sqrt(1-k*k);cp=m.sqrt(1-kp*kp);L=rm/k
        ce=m.atan2(-h,-(x+d));ha=m.acos(re/m.hypot(x+d,h))
        rows={'penumbra':[(-re,0,-x),(-kp*re,cp*re,cp*h-rm-kp*x),(-kp*re,-cp*re,-cp*h-rm-kp*x)],
              'umbra':[(-re,0,-x),(re,0,x-L),(k*re,co*re,co*h-rm+k*x),(k*re,-co*re,-co*h-rm+k*x)],
              'antumbra':[(-re,0,L-x),(-k*re,co*re,co*h+rm-k*x),(-k*re,-co*re,-co*h+rm-k*x)]}
        gaps={};w={}
        for edge,r in rows.items():
            v,t=arc_minimum(r,ce,ha);gaps[edge]=v;w[edge]=m.degrees(t)
        return dict(gaps=gaps,axis_x=x,axis_offset=h,apex=L,solar_witness_deg=w)
    x=-xm;h=h0;k=(rs-re)/s;kp=(rs+re)/s
    um=m.sqrt(1-k*k)*h+k*x-re;pen=m.sqrt(1-kp*kp)*h-kp*x-re
    # Outer signed normal expression is exact for h>=rm, a conservative
    # lower bound when h<rm (deep interior, where the sign is still valid).
    return dict(gaps=dict(outer=um-rm,inner=um+rm,penumbra=pen-rm),
        axis_x=x,axis_offset=h,apex=re/k,shadow_radius=(re-k*x)/m.sqrt(1-k*k),
        penumbra_radius=(re+kp*x)/m.sqrt(1-kp*kp))

def state(clock,j,profile=PROFILE):
    tr,rot,r=clock.state(j,profile,True)
    s=ORBITAL*c.MOON/c.SUN*r['Sun'][2]/c.R;mo=ORBITAL*r['Moon'][2]/c.R
    l,b=r['Moon'][:2];sl=r['Sun'][0];u=delta(l-tr['MoonNode'])
    return dict(jd=j,tr=tr,rotation=rot,sun=sl,moon=l,beta=b,direct_beta=c.INCL[1]*jya(u)/c.R,
        s=s,mo=mo,source_sun_moon=[r['Sun'][3],r['Moon'][3]],
        context=context(dict(sun=sl,moon=l,sun_mean=tr['Sun'],moon_mean=tr['Moon'],pata=tr['MoonNode'],mandocca=tr['MoonApsis'])))

def global_geometry(z,solar,method):
    b=z['direct_beta'] if method in ('direct','direct_tangent','literal_lunar_chord') else z['beta']
    s,mo=z['s'],z['mo'];el=delta(z['moon']-z['sun'])
    if method=='literal_lunar_chord' and not solar:
        w=RE-(RS-RE)*mo/s
        # The literal IV.41–42 angular chord, with moving longitude,
        # moving radii and vikṣepa; values in arcminutes.
        sep=m.hypot(60*delta(el-180),60*b);a=c.R*RM/mo;bs=c.R*w/mo
        return dict(gaps=dict(outer=sep-a-bs,inner=sep-abs(bs-a)),
            radius_moon_min=a,radius_shadow_min=bs,chord_sep_min=sep)
    if method in ('tangent','direct_tangent'):
        g=exact_cone(s,mo,el,b,solar)
        if not solar:g['gaps'].pop('penumbra')
        return g
    return geometry(s,mo,el,b,solar)

def zenith(z,lat=LAT,east=EAST):
    """Use the SAME mean Sun as the predicted profile in the mean-day clock.
    A common longitude shift is not a shift of terrestrial UT. Zenith pole
    and source obliquity remain in that profile's native source frame.
    """
    t=z['jd']-c.EPOCH_UT
    theta=z['tr']['Sun']+360*(t%1)-90+east-c.LANKA_EAST
    v=vec(theta,lat);e=m.radians(c.OBLIQUITY)
    return (v[0],v[1]*m.cos(e)+v[2]*m.sin(e),v[2]*m.cos(e)-v[1]*m.sin(e)),theta%360

def solar_discs(s,mo,rs=RS,rm=RM):
    ang=angle(s,mo);a=m.degrees(m.asin(rs/norm(s)));b=m.degrees(m.asin(rm/norm(mo)))
    return dict(separation_deg=ang,sun_radius_deg=a,moon_radius_deg=b,
                gaps=dict(outer=ang-a-b,total=ang+a-b,annular=ang+b-a))

def local_state(z,solar,method):
    b=z['direct_beta'] if method=='direct_tangent' else z['beta']
    v,theta=zenith(z);o=mul(v,RE);S=mul(vec(z['sun']),z['s']);M=mul(vec(z['moon'],b),z['mo'])
    st=sub(S,o);mt=sub(M,o)
    sun_alt=m.degrees(m.asin(clamp(dot(unit(st),v))));moon_alt=m.degrees(m.asin(clamp(dot(unit(mt),v))))
    if solar:
        g=solar_discs(st,mt)
    else:
        # No observer parallax in physical lunar umbra; horizon is separate.
        # Penumbra extension is explicitly kept outside original umbral scope.
        if method=='direct_tangent':g=exact_cone(z['s'],z['mo'],delta(z['moon']-z['sun']),b,False)
        else:
            g=geometry(z['s'],z['mo'],delta(z['moon']-z['sun']),b,False)
            g['gaps']['penumbra']=exact_cone(z['s'],z['mo'],delta(z['moon']-z['sun']),b,False)['gaps']['penumbra']
    return dict(**g,source=z,latitude=b,theta=theta,observer_vector=v,
        sun_alt=sun_alt,moon_alt=moon_alt,altitude=sun_alt if solar else moon_alt,
        geo_sun_alt=m.degrees(m.asin(clamp(dot(unit(S),v)))),geo_moon_alt=m.degrees(m.asin(clamp(dot(unit(M),v)))),
        solar_parallax_min=angle(S,st)*60,lunar_parallax_min=angle(M,mt)*60,
        local_mean_hours=((z['jd']+.5+EAST/360)%1)*24,ist_hours=((z['jd']+.5+5.5/24)%1)*24)

def intervals(f,lo,hi,steps=96):
    """Find negative intervals using grid and local extrema. Tangencies
    with no negative duration aren't identified as visible events."""
    ts=[lo+(hi-lo)*i/steps for i in range(steps+1)];vs=[f(t) for t in ts]
    # Keep grid immutable while deriving extra local minima (including
    # short intervals missed by grid sign samples).
    extra=[minimum(f,ts[i-1],ts[i+1]) for i in range(1,len(ts)-1)
           if vs[i]<=min(vs[i-1],vs[i+1]) and (vs[i]<vs[i-1] or vs[i]<vs[i+1])]
    ts=sorted(set(ts+extra));vs=[f(t) for t in ts];bounds=[lo]
    for a,b,x,y in zip(ts,ts[1:],vs,vs[1:]):
        if x*y<0:bounds.append(root(f,a,b))
        elif x==0:bounds.append(a)
    bounds.append(hi);bounds=sorted(set(bounds))
    return [(a,b) for a,b in zip(bounds,bounds[1:]) if b-a>1e-9 and f((a+b)/2)<0]

def intersect(a,b):
    return [(max(x,p),min(y,q)) for x,y in a for p,q in b if min(y,q)>max(x,p)]
def serialize_intervals(v):
    return [dict(first=jdut(a),last=jdut(b),duration_min=(b-a)*1440) for a,b in v]
def visible_label(edges,solar,extended=False):
    if solar:return 'total' if edges['total'] else 'annular' if edges['annular'] else 'partial' if edges['outer'] else 'none'
    return 'total' if edges['inner'] else 'partial' if edges['outer'] else 'penumbral' if extended and edges['penumbra'] else 'none'

def local_solution(f,j,solar,details=True):
    lo,hi=j-.5,j+.5;names=tuple(f(j)['gaps']);horizon=intervals(lambda t:-f(t)['altitude'],lo,hi,48)
    edges={n:intervals(lambda t:f(t)['gaps'][n],lo,hi,48) for n in names}
    vis={n:intersect(v,horizon) for n,v in edges.items()}
    # Predicted local peak: minimize exterior clearance during visible
    # overlap (otherwise mathematical minimum, with visibility flagged).
    edge='outer';w=vis[edge] or vis.get('penumbra') or []
    t=min((minimum(lambda t:f(t)['gaps'][edge],a,b) for a,b in w),
          key=lambda t:f(t)['gaps'][edge],default=None)
    checkpoints={}
    if details:
        checkpoints['phase']=f(j)
        for n,v in edges.items():
            g=lambda t:f(t)['gaps'][n];u=minimum(g,lo,hi)
            checkpoints[n+'_min']=f(u)
            for i,(a,b) in enumerate(v):
                checkpoints[n+'_first_'+str(i)]=f(a);checkpoints[n+'_last_'+str(i)]=f(b)
            for i,(a,b) in enumerate(vis[n]):
                checkpoints[n+'_visible_first_'+str(i)]=f(a);checkpoints[n+'_visible_last_'+str(i)]=f(b)
    return dict(type=visible_label(vis,solar),extended_type=visible_label(vis,solar,True),geometric_type=visible_label(edges,solar,True),
        contacts={n:serialize_intervals(v) for n,v in edges.items()},
        visible_contacts={n:serialize_intervals(v) for n,v in vis.items()},
        horizon=serialize_intervals(horizon),peak_ut=jdut(t) if t is not None else None,
        peak_altitude=f(t)['altitude'] if t is not None else None,checkpoints=checkpoints)

class ReferenceSite:
    """Strict Swiss apparent topocentric vectors and pinned eclipse contact API."""
    def __init__(self,s):
        self.s=s;self.geo=(ct.c_double*3)(EAST,LAT,ELEV);l=s.lib
        l.swe_set_topo.argtypes=[ct.c_double]*3;l.swe_set_topo(EAST,LAT,ELEV)
        l.swe_azalt.argtypes=[ct.c_double,ct.c_int32,ct.POINTER(ct.c_double),ct.c_double,ct.c_double,ct.POINTER(ct.c_double),ct.POINTER(ct.c_double)]
        for n in ('swe_sol_eclipse_how','swe_lun_eclipse_how'):
            f=getattr(l,n);f.argtypes=[ct.c_double,ct.c_int32,ct.POINTER(ct.c_double),ct.POINTER(ct.c_double),ct.c_char_p];f.restype=ct.c_int32
        for n in ('swe_sol_eclipse_when_loc','swe_lun_eclipse_when_loc'):
            f=getattr(l,n);f.argtypes=[ct.c_double,ct.c_int32,ct.POINTER(ct.c_double),ct.POINTER(ct.c_double),ct.POINTER(ct.c_double),ct.c_int32,ct.c_char_p];f.restype=ct.c_int32
    def body(self,j,obj):
        a=(ct.c_double*6)();err=ct.create_string_buffer(512);flags=2|2048|4096|32768
        ret=self.s.lib.swe_calc_ut(j,obj,flags,a,err)
        if ret<0 or ret&7!=2:raise RuntimeError((j,obj,ret,err.value.decode()))
        r=[a[i]*AU for i in range(3)];lon,b=lonlat(r)
        inp=(ct.c_double*3)(circle(lon),b,norm(r)/AU);out=(ct.c_double*3)()
        self.s.lib.swe_azalt(j,1,self.geo,0.,10.,inp,out)
        return r,out[1],out[2]
    def solar(self,j):
        s,sa,ap=self.body(j,0);mo,ma,map_=self.body(j,1)
        return dict(**solar_discs(s,mo,REFERENCE[1],REFERENCE[2]),altitude=sa,apparent_altitude=ap,moon_alt=ma)
    def how(self,j,solar,site=True):
        f=getattr(self.s.lib,'swe_sol_eclipse_how' if solar else 'swe_lun_eclipse_how')
        a=(ct.c_double*20)();err=ct.create_string_buffer(512)
        flags=f(j,2,self.geo if site else None,a,err)
        if flags<0:raise RuntimeError(err.value.decode())
        return dict(flags=flags,altitude=a[5],apparent_altitude=a[6],magnitude=a[0],obscuration_or_pen_magnitude=a[2 if solar else 1])
    def local_api(self,j,solar):
        f=getattr(self.s.lib,'swe_sol_eclipse_when_loc' if solar else 'swe_lun_eclipse_when_loc')
        a=(ct.c_double*20)();ts=(ct.c_double*10)();err=ct.create_string_buffer(512)
        flags=f(j-1,2,self.geo,ts,a,0,err)
        if flags<0:raise RuntimeError(err.value.decode())
        # Called only on verified in-window local overlap; never retain another lunation.
        if abs(ts[0]-j)>1:return None
        return dict(flags=flags,maximum=jdut(ts[0]),contacts=[jdut(t) if t else None for t in ts],magnitude=a[0],altitude=a[5],apparent_altitude=a[6])
    def lunar(self,j):
        f=self.s.lib.swe_lun_eclipse_when;ts=(ct.c_double*10)();err=ct.create_string_buffer(512)
        flags=f(j-1,2,0,ts,0,err)
        if flags<0 or abs(ts[0]-j)>1:raise RuntimeError(('unmatched lunar reference',j,flags,err.value.decode()))
        horizon=intervals(lambda t:-self.body(t,1)[1],j-.5,j+.5,48)
        edges={n:[(ts[a],ts[b])] if ts[a]>0 and ts[b]>ts[a] else [] for n,a,b in [('outer',2,3),('inner',4,5),('penumbra',6,7)]}
        vis={n:intersect(v,horizon) for n,v in edges.items()}
        w=vis['outer'] or vis['penumbra'];t=min((max(a,min(b,ts[0])) for a,b in w),key=lambda t:abs(t-ts[0]),default=None)
        return dict(type=visible_label(vis,False),extended_type=visible_label(vis,False,True),
            contacts={n:serialize_intervals(v) for n,v in edges.items()},
            visible_contacts={n:serialize_intervals(v) for n,v in vis.items()},horizon=serialize_intervals(horizon),
            peak_ut=jdut(t) if t is not None else None,peak_altitude=self.body(t,1)[1] if t is not None else None,
            global_maximum=jdut(ts[0]),global_flags=flags)
def blank(solar):
    return dict(type='none',extended_type='none',contacts={},visible_contacts={},horizon=[],peak_ut=None,peak_altitude=None)

def relative_reference(swiss,j):
    # Use same projected orbital frame as earlier Swiss.state; rotate to
    # Sun-centred direction so its tiny off-plane latitude is not lost.
    S=swiss.calc(j,0)[:3];M=swiss.calc(j,1);E=swiss.calc(j,14,True)
    emb=[a+b/(1+81.30056907419062) for a,b in zip(E,M)]
    pole=unit(cross(emb[:3],emb[3:]));xx=unit(S);yy=unit(cross(pole,xx));zz=cross(xx,yy)
    el=m.degrees(m.atan2(dot(M[:3],yy),dot(M[:3],xx)))
    beta=m.degrees(m.asin(clamp(dot(unit(M[:3]),zz))))
    s,mo=norm(S),norm(M[:3]);re,rs,rm=REFERENCE
    return dict(el=el,beta=beta,s=s/re,mo=mo/re,sin_s=rs/s,sin_m=rm/mo)

def factorial(z,ref,solar,mask):
    # Four independent reference-only factors: phase angle, latitude,
    # parallax distance in Earth radii, angular disc radii. All combinations
    # are dimensionless (RE=1), never source-state adjustments.
    el=ref['el'] if mask&1 else delta(z['moon']-z['sun'])
    b=ref['beta'] if mask&2 else z['direct_beta']
    s,mo=(ref['s'],ref['mo']) if mask&4 else (z['s']/RE,z['mo']/RE)
    a,bb=(ref['sin_s'],ref['sin_m']) if mask&8 else (RS/z['s'],RM/z['mo'])
    g=exact_cone(s,mo,el,b,solar,(1.,a*s,bb*mo))
    if not solar:g['gaps'].pop('penumbra')
    return g

def compact(r):return {k:v for k,v in r.items() if k!='checkpoints'}
def groups(rows,profiles,refkey,key):
    out=defaultdict(Counter)
    for r in rows:
        for group in ('all',r['phase'],r['rtu'],r['ayana']):
            for p in profiles:
                v=r[key][p];ref=r[refkey]
                decision='match' if v==ref else 'miss' if v=='none' else 'false_positive' if ref=='none' else 'type_mismatch'
                out[group][p+'_'+decision]+=1
                out[group][p+'_events']+=v!='none'
            out[group]['reference_events']+=r[refkey]!='none'
    return {k:dict(v) for k,v in out.items()}

def run(swiss,log):
    d=json.loads(OLD.read_text());prior=json.loads(PRIOR.read_text());hashes=frozen()
    assert hashes==d['frozen'] and swiss.files==d['ephe']['files']
    oldsha=hash_file(OLD);priorsha=hash_file(PRIOR);predsha=seal([d['future_daily'],d['future_phases']])
    source=source_ranges();log('source_ranges',source=source,site=SITE)
    overlay=Clock(d['seed'],d['rotation'],d['models'])
    mean=Clock(prior['epoch']['mean_seed'],d['rotation'],dict(d['models'],**prior['mean_models']))
    # Reconstruct phase indices and predictions without reading case labels.
    ks=sorted(r['k'] for r in d['phase_rows']);native=[]
    for k in ks:
        solar=k%2==0;target=0 if solar else 180;center=c.EPOCH_UT+k*H
        jt=phase_root(mean,center,target);j0=root(lambda t:overlay.phase(t,'native',target),center-4,center+4)
        j1=phase_root(overlay,center,target)
        st=lru_cache(None)(lambda t:state(mean,t))
        globalres={}
        for p in GLOBAL:
            f=lru_cache(None)(lambda t:global_geometry(st(t),solar,p))
            globalres[p]=extrema(f,jt,solar,lambda t:dict(state=st(t),geometry=f(t)))
        local={}
        for p,cl,j,profile in [('native',overlay,j0,'native'),('overlay',overlay,j1,PROFILE),('mean',mean,jt,PROFILE),('direct_tangent',mean,jt,PROFILE)]:
            f=lru_cache(None)(lambda t:local_state(state(cl,t,profile),solar,p))
            local[p]=local_solution(f,j,solar)
        # All minima and horizon-clipped contacts retain full seasonal and
        # source-stage traces. Local geometry is not imported into global.
        log('predicted_phase',k=k,phase='new' if solar else 'full',global_profiles=globalres,local_profiles=local)
        native.append(dict(k=k,jd=jt,native_jd=j0,phase='new' if solar else 'full',source=st(jt),
            global_profiles={p:{'type':r['type'],'minima':{n:{x:v[x] for x in ('gap','ut','ingress','egress','duration_min')} for n,v in r['minima'].items()}} for p,r in globalres.items()},
            local_profiles={p:compact(r) for p,r in local.items()}))
    log('predictions_sealed',sha256=seal(native),n=len(native),site=SITE,reference_used=False)
    labels={r['k']:r for r in prior['phase_results']};rows=[];cases=[];refsite=ReferenceSite(swiss)
    assert len(ks)==668
    metrics=defaultdict(list)
    for a in native:
        r=labels[a['k']];solar=a['phase']=='new';j=calendar_jd(r['reference_ut'])
        expected=r['expected'];ref=blank(solar)
        # Non-eclipses from the frozen Swiss global register must be
        # non-eclipses at all sites; global reference events get local test.
        if r['reference']!='none':
            if solar:
                ref=compact(local_solution(lru_cache(None)(refsite.solar),j,True,False))
            else:ref=refsite.lunar(j)
            if ref['peak_ut']:
                t=calendar_jd(ref['peak_ut']);ref['swiss_how']=refsite.how(t,solar)
                # Reference API's apparent horizon may differ from the
                # primary common geometric centre-horizon comparison.
                if ref['swiss_how']['flags']& (4|8|16|64):
                    ref['official_local']=refsite.local_api(j,solar)
        settled={p:q['type'] for p,q in a['global_profiles'].items()}
        assert settled['mean']==r['mean'],(a['k'],settled,r['mean'])
        q=dict(k=a['k'],phase=a['phase'],reference_ut=r['reference_ut'],rtu=r['rtu'],ayana=r['ayana'],
            reference_global=r['reference'],expected_global=expected,previous_mean=r['mean'],global_types=settled,
            reference_local=ref['type'],reference_local_extended=ref['extended_type'],
            local_types={p:v['type'] for p,v in a['local_profiles'].items()},
            local_extended={p:v['extended_type'] for p,v in a['local_profiles'].items()})
        if ref['peak_ut'] or any(v['peak_ut'] for v in a['local_profiles'].values()):
            q.update(local=a['local_profiles'],reference_site=ref)
        for p,v in a['local_profiles'].items():
            # Compare only paired supported visible outer contacts; horizon
            # boundaries are distinct from geometric contacts.
            if ref['type']!='none' and v['type']!='none':
                x=ref['visible_contacts'].get('outer',[]);y=v['visible_contacts'].get('outer',[])
                if x and y:
                    for edge,i in [('first',0),('last',-1)]:
                        metrics[p+'_'+a['phase']+'_'+edge].append((calendar_jd(y[i][edge])-calendar_jd(x[i][edge]))*1440)
                    metrics[p+'_'+a['phase']+'_duration'].append(sum(w['duration_min'] for w in y)-sum(w['duration_min'] for w in x))
        if r['mean']!=expected:
            # Run all 16 reference-only factor combinations at the same
            # changing timestamps. No forecast is selected by these results.
            st=lru_cache(None)(lambda t:state(mean,t));rf=lru_cache(None)(lambda t:relative_reference(swiss,t))
            combos={}
            for mask in range(16):
                f=lru_cache(None)(lambda t:factorial(st(t),rf(t),solar,mask))
                result=extrema(f,a['jd'],solar)
                combos[str(mask)]=result['type']
                log('factorial_margin',k=a['k'],mask=mask,result=result)
            z=st(j);b=rf(j);direct_at=global_geometry(z,solar,'direct_tangent');g0=global_geometry(z,solar,'mean')
            q.update(factorial=combos,mean_minima=a['global_profiles']['mean']['minima'],
                candidate_minima={p:v['minima'] for p,v in a['global_profiles'].items() if p!='mean'},
                common_clock=dict(source=z,reference=b,source_gap=g0['gaps'],tangent_direct_gap=direct_at['gaps']))
            cases.append(q)
        log('reference_comparison',**q);rows.append(q)
    assert len(cases)==17
    groups_g=groups(rows,GLOBAL,'expected_global','global_types')
    groups_l=groups(rows,LOCAL,'reference_local','local_types')
    groups_e=groups(rows,LOCAL,'reference_local_extended','local_extended')
    lookup={r['k']:r for r in rows};transfers=Counter()
    for r in rows:
        for n in (6,12,24):
            z=lookup.get(r['k']+2*n)
            if z:
                opp=r['ayana']!=z['ayana'];transfers[n,opp]+=1
                log('season_transfer',lunations=n,opposite_ayana=opp,first=r['k'],second=z['k'],global_types=[r['global_types'],z['global_types']],local_types=[r['local_types'],z['local_types']])
    summary=dict(phase_count=len(rows),original_remaining=17,global_groups=groups_g,local_groups=groups_l,extended_local_groups=groups_e,
        global_recovered={p:sum(r['global_types'][p]==r['expected_global'] for r in cases) for p in GLOBAL},
        global_new_errors={p:sum(r['previous_mean']==r['expected_global'] and r['global_types'][p]!=r['expected_global'] for r in rows) for p in GLOBAL},
        local_remaining_cases={p:sum(r['local_types'][p]!=r['reference_local'] for r in cases) for p in LOCAL},
        local_visible_cases=sum(r['reference_local']!='none' for r in cases),local_visible_extended_cases=sum(r['reference_local_extended']!='none' for r in cases),
        factorial_matches={str(i):sum(r['factorial'][str(i)]==r['expected_global'] for r in cases) for i in range(16)},
        paired_visible_contacts={p:error_metrics(v) for p,v in metrics.items()},
        season_transfers=[dict(lunations=n,opposite_ayana=o,count=v) for (n,o),v in sorted(transfers.items())],
        old_sha256=oldsha,previous_trace_sha256=priorsha,forecast_sha256=predsha,old_seal=d['seal'],
        baseline_changed=False,constants_changed=False,forecast_changed=False,future_reference_rows_used=0)
    assert hash_file(OLD)==oldsha and hash_file(PRIOR)==priorsha and frozen()==hashes
    log('decision',**summary)
    return dict(site=SITE,sources=source,summary=summary,cases=cases,phase_results=rows,
        definitions=dict(global_profiles='source-fixed diagnostic variants; literal lunar chord uses native arcminute quantities',
        local_profiles='Ujjain spherical zero-height native observer; exact topocentric solar ray separation, local geometric centre horizon; physical lunar contacts plus separate penumbral extension',
        swiss_reference='Swiss apparent topocentric vectors with geometric centre horizon; Swiss eclipse APIs for lunar physical contacts and separately checked local apparent-horizon circumstances',
        factorial_bits={'1':'reference relative longitude','2':'reference latitude','4':'reference Earth-radius distance ratios','8':'reference angular radii'},factorials='reference-only counterfactuals; not forward predictions'))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    with investigation('swiss_ujjain_residuals',site=SITE,question='seventeen global discrepancies and separate local Ujjain validation',
        units='UT Julian days, degrees, arcminutes, source yojanas, reference km',backend='frozen Arya + pinned strict Swiss reference') as log:
        out=run(Swiss(a.lib,a.ephe),log)
        Path(a.out).write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
