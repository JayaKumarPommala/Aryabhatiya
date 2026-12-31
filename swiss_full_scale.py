"""Swiss-file seeded, frozen Āryabhaṭīya experiment; 1900/2000 split, blind 2027.
No Swiss code or files are bundled; official pinned external library and files.
All statistical adjustments are research profiles, not new source constants.
"""
import argparse, ctypes as ct, collections, hashlib, json, math, os
from pathlib import Path
import numpy as np
import canon as c
from aryabhatiya import Engine, arc, calendar_jd, circle, delta, jya, track, _equation
from gola import karna, root, minimum, shadow_cone
from drift_audit import reference as sunmoon_reference, elements, unit, cross, dot, scale, sub, norm, GM_EM, GM_SUN
from kali_drift_forecast import frozen, error_metrics, forecast_fit, derivative, x, X0, CUTS
from evidence.fetch_drift_split import schedules
from recent_eclipses import ut
from diagnostics import investigation
from intersection_audit import cone_geometry, kind
from lunar_seasonal_audit import context, SEASONS

BASE=Path(__file__).resolve().parent
PIN='06678c788c5e944fae05c808113d55b88ece3733'
AU=149597870.7
OBJECTS=dict(Sun=0,Moon=1,Mercury=2,Venus=3,Mars=4,Jupiter=5,Saturn=6)
# Reference-only masses for osculating mean proxies, not engine constants.
PLANET_GM=dict(Mercury=22031.86855,Venus=324858.592,Mars=42828.3752,Jupiter=126712764.1,Saturn=37940584.8)
TRACKS=tuple(c.TRACKS)
REL=tuple(k for k in TRACKS if k!='Sun')+('SolarApsis',)
BODIES=tuple(OBJECTS)+('Rahu','Ketu')
PROFILES=('native','swiss_seed','historical_overlay')
H=c.DAYS/(2*(c.MOON-c.SUN))
ORBITAL=21600*10*10000/62832
T0=calendar_jd('2000-01-01'); T1=calendar_jd('2027-01-01'); T2=calendar_jd('2028-01-01')
RANGES=('m36','m30','m24','m18','m12','m06','_00','_06','_12','_18')
def jdut(jd):return ut(jd-c.EPOCH_UT)
def hash_file(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seal(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def angular(a,b):return delta(a-b)
def avg(a):return math.degrees(math.atan2(sum(math.sin(math.radians(v)) for v in a),sum(math.cos(math.radians(v)) for v in a)))

class Swiss:
    """Direct C library: reject every Moshier/JPL fallback bit."""
    SWIEPH=2; FLAGS=2|16|32|64|256|4096 # TRUEPOS, J2000, NONUT, SPEED, XYZ
    def __init__(self,lib,ephe):
        self.lib=ct.CDLL(str(lib));self.ephe=Path(ephe)
        self.files={f'{p}{r}.se1':hash_file(self.ephe/f'{p}{r}.se1') for p in ('sepl','semo') for r in RANGES}
        l=self.lib;l.swe_set_ephe_path.argtypes=[ct.c_char_p];l.swe_set_ephe_path(str(self.ephe).encode())
        l.swe_version.argtypes=[ct.c_char_p];l.swe_version.restype=ct.c_char_p
        self.version=l.swe_version(ct.create_string_buffer(256)).decode();assert self.version=='2.10.04',self.version
        l.swe_calc_ut.argtypes=[ct.c_double,ct.c_int32,ct.c_int32,ct.POINTER(ct.c_double),ct.c_char_p];l.swe_calc_ut.restype=ct.c_int32
        l.swe_deltat_ex.argtypes=[ct.c_double,ct.c_int32,ct.c_char_p];l.swe_deltat_ex.restype=ct.c_double
        for f in (l.swe_sol_eclipse_when_glob,l.swe_lun_eclipse_when):
            f.argtypes=[ct.c_double,ct.c_int32,ct.c_int32,ct.POINTER(ct.c_double),ct.c_int32,ct.c_char_p];f.restype=ct.c_int32
        self.calls=collections.Counter()
    def calc(self,jd,obj,helio=False):
        flags=self.FLAGS|(8 if helio else 0);out=(ct.c_double*6)();err=ct.create_string_buffer(512)
        ret=self.lib.swe_calc_ut(jd,obj,flags,out,err)
        if ret<0 or ret&7!=self.SWIEPH:raise RuntimeError((jd,obj,flags,ret,err.value.decode()))
        self.calls['strict_swieph']+=1
        return [q*AU*(1 if i<3 else 1/86400) for i,q in enumerate(out)]
    def state(self,jd):
        s=self.calc(jd,0);mo=self.calc(jd,1);earth=self.calc(jd,14,True)
        # Reconstruct Earth–Moon barycentre heliocentric state; consistent with preceding DE441 experiment.
        emb=[a+b/(1+81.30056907419062) for a,b in zip(earth,mo)]
        b=sunmoon_reference([jd,s,mo,emb]);h,_,_,_=elements(emb,GM_SUN+GM_EM)
        xx=unit(sub((1,0,0),scale(h,h[0])));yy=cross(h,xx)
        def lon(v):return circle(math.degrees(math.atan2(dot(v,yy),dot(v,xx))))
        def pos(v):
            r,vel=v[:3],v[3:];X,Y=dot(r,xx),dot(r,yy)
            return [lon(r),math.degrees(math.asin(dot(unit(r),h))),math.degrees((X*dot(vel,yy)-Y*dot(vel,xx))/(X*X+Y*Y))*86400]
        true={'Sun':pos(s),'Moon':pos(mo)}
        tr={'Sun':b['sun_mean'],'Moon':b['moon_mean'],'MoonNode':b['node'],'MoonApsis':b['moon_apsis']}
        for p in PLANET_GM:
            ge=self.calc(jd,OBJECTS[p]);he=self.calc(jd,OBJECTS[p],True)
            _,_,eq,_=elements(he,GM_SUN+PLANET_GM[p]);tr[p]=circle(lon(he[:3])-eq);true[p]=pos(ge)
        true['Rahu']=[b['node'],0,None];true['Ketu']=[circle(b['node']+180),0,None]
        return dict(tracks=tr,bodies=true,solar_apsis=b['sun_apsis'],moon_incl=b['incl'],sun_distance_km=b['sun_dist'],moon_distance_km=b['moon_dist'])
    def phase(self,jd,target):
        s=self.calc(jd,0);m=self.calc(jd,1)
        # Geometric ecliptic of date as in reference state (J2000 projected to Earth orbit).
        e=self.calc(jd,14,True);emb=[a+b/(1+81.30056907419062) for a,b in zip(e,m)]
        h=unit(cross(emb[:3],emb[3:]));xx=unit(sub((1,0,0),scale(h,h[0])));yy=cross(h,xx)
        lon=lambda r:math.degrees(math.atan2(dot(r[:3],yy),dot(r[:3],xx)))
        return delta(lon(m)-lon(s)-target)
    def eclipses(self,solar):
        f=self.lib.swe_sol_eclipse_when_glob if solar else self.lib.swe_lun_eclipse_when
        t=T0-1;rows=[]
        while True:
            arr=(ct.c_double*10)();err=ct.create_string_buffer(512)
            flags=f(t,self.SWIEPH,0,arr,0,err)
            if flags<0:raise RuntimeError(err.value.decode())
            if arr[0]>=T1:break
            typ='hybrid' if flags&32 else 'total' if flags&4 else 'annular' if flags&8 else 'partial' if flags&16 else 'penumbral' if flags&64 else 'unknown'
            if arr[0]>=T0:rows.append(dict(jd=arr[0],ut=jdut(arr[0]),type=typ,flags=flags,contacts=list(arr)))
            t=arr[0]+1
        return rows

def native_tracks(jd):return {k:track(k,jd-c.EPOCH_UT) for k in TRACKS}

def calculate(tr,luminaries=False):
    """Identical stage sequence to aryabhatiya.longitude and gola.geometry."""
    rows={}
    for i,p in enumerate(c.BODIES[:2 if luminaries else 7]):
        m=tr[p];u=tr['MoonApsis'] if i==1 else c.APOGEE[i];trace={}
        if i in (2,3):
            s,m=m,tr['Sun'];half_fast=_equation(s-m,c.SIGHRA[i],True)/2;u=circle(u-half_fast);q=m
            trace.update(half_sighra=half_fast,shifted_apsis=u)
        elif i>=4:
            s=tr['Sun'];half_slow=_equation(m-u,c.MANDA[i],False)/2;p1=circle(m+half_slow)
            half_fast=_equation(s-p1,c.SIGHRA[i],True)/2;q=circle(p1+half_fast)
            trace.update(half_manda=half_slow,half_sighra=half_fast)
        else:q=m
        slow=_equation(q-u,c.MANDA[i],False);t=circle(m+slow)
        fast=_equation(s-t,c.SIGHRA[i],True) if i>=2 else 0.
        lon=circle(t+fast);km=karna(q-u,c.MANDA[i]);ks=karna(s-t,c.SIGHRA[i],True) if i>=2 else c.R
        d=km*ks/c.R
        if i==0:beta=0.
        elif i==1:beta=arc(jya(c.INCL[i])*jya(lon-tr['MoonNode'])/c.R)
        else:beta=c.INCL[i]*jya((s if i in (2,3) else lon)-c.NODES[i-2])/d
        rows[p]=[lon,beta,d,dict(trace,mean=m,apsis=u,manda_input=q,manda=slow,sighra=fast,manda_karna=km,sighra_karna=ks)]
    rows['Rahu']=[tr['MoonNode'],0,None,{}];rows['Ketu']=[circle(tr['MoonNode']+180),0,None,{}]
    return rows

# Fit only pre-1901 window means, with expanding historical hindcasts.
def fit(ws,key,mode):
    xx=np.array([x(w['jd']) for w in ws]);raw=[w['residual'][key] for w in ws];yy=[raw[0]]
    for v in raw[1:]:yy.append(yy[-1]+delta(v-yy[-1]))
    if mode=='persistence':coeff=[yy[-1]]
    else:coeff=np.linalg.lstsq(np.column_stack([xx**i for i in range(2 if mode=='linear' else 3)]),yy,rcond=None)[0].tolist()
    return dict(coefficients=coeff,name=mode,origin_jd=X0)
def train_models(ws):
    out={}
    for key in ws[0]['residual']:
        fits={}
        for mode in ('persistence','linear','quadratic'):
            es=[]
            for cut in CUTS:
                f=fit([w for w in ws if w['year']<=cut],key,mode)
                es.extend(delta(w['residual'][key]-forecast_fit(f,w['jd'])) for w in ws if w['year'] in (cut+100,cut+200))
            fits[mode]=dict(**fit(ws,key,mode),historical_hindcast=error_metrics(es))
        selected=min(fits,key=lambda k:fits[k]['historical_hindcast']['mae'])
        out[key]=dict(selected=selected,candidates=fits)
    return out

class Clock:
    def __init__(self,seed,rotation,models=None):
        self.seed=seed;self.rotation=rotation;self.models=models
        self.offset={k:delta(seed[k]-track(k,0)) for k in TRACKS}
    def raw(self,jd):return {k:circle(v+self.offset[k]) for k,v in native_tracks(jd).items()}
    def state(self,jd,profile,luminaries=False):
        tr=native_tracks(jd) if profile=='native' else self.raw(jd);rot=0 if profile=='native' else self.rotation
        if profile=='historical_overlay':
            f=lambda k:forecast_fit(self.models[k]['candidates'][self.models[k]['selected']],jd)
            sm=circle(tr['Sun']+f('SolarApsis'))
            tr={k:circle(sm+delta(tr[k]-tr['Sun'])-f(k)) for k in REL if k!='SolarApsis'}|{'Sun':sm}
            rot=delta(sm-(self.raw(jd)['Sun']-self.rotation-f('Sun')))
        return tr,rot,calculate(tr,luminaries)
    def phase(self,jd,profile,target):
        _,_,r=self.state(jd,profile,True);return delta(r['Moon'][0]-r['Sun'][0]-target)
    def snapshot(self,jd,profile,speeds=False):
        tr,rot,r=self.state(jd,profile)
        positions={p:[circle(v[0]-rot),v[1],None] for p,v in r.items()}
        if speeds:
            _,r0,q0=self.state(jd-.05,profile);_,r1,q1=self.state(jd+.05,profile)
            for p in c.BODIES[:7]:positions[p][2]=delta(q1[p][0]-r1-q0[p][0]+r0)/.1
        s=ORBITAL*c.MOON/c.SUN*r['Sun'][2]/c.R;mo=ORBITAL*r['Moon'][2]/c.R
        n=dict(sun=r['Sun'][0],moon=r['Moon'][0],sun_mean=tr['Sun'],moon_mean=tr['Moon'],pata=tr['MoonNode'],mandocca=tr['MoonApsis'])
        return dict(bodies=positions,tracks={k:circle(v-rot) for k,v in tr.items()},solar_apsis=circle(c.APOGEE[0]-rot),
            context=context(n),sun_distance=s,moon_distance=mo,shadow_diameter=shadow_cone(s,mo)[1],rotation=rot,
            source_sun_moon=[r['Sun'][3],r['Moon'][3]])
    def geometry(self,jd,profile,solar):
        tr,rot,r=self.state(jd,profile,True);s=ORBITAL*c.MOON/c.SUN*r['Sun'][2]/c.R;mo=ORBITAL*r['Moon'][2]/c.R
        return cone_geometry(s,mo,delta(r['Moon'][0]-r['Sun'][0]),r['Moon'][1],solar)

def residual(a,b):
    r={'Sun':delta(a['tracks']['Sun']-b['tracks']['Sun'])}
    for k in REL:
        av=a['solar_apsis'] if k=='SolarApsis' else a['tracks'][k]
        bv=b['solar_apsis'] if k=='SolarApsis' else b['tracks'][k]
        r[k]=delta((av-a['tracks']['Sun'])-(bv-b['tracks']['Sun']))
    return r

def compare(a,b):
    d={}
    for p in BODIES:
        q,r=a['bodies'][p],b['bodies'][p]
        d[p]=dict(longitude=delta(q[0]-r[0]),relative_sun=delta(q[0]-a['bodies']['Sun'][0]-r[0]+b['bodies']['Sun'][0]),latitude=q[1]-r[1])
        if q[2] is not None and r[2] is not None:d[p]['speed']=q[2]-r[2]
    d['MoonApsis']=dict(longitude=delta(a['tracks']['MoonApsis']-b['tracks']['MoonApsis']),relative_sun=delta(a['tracks']['MoonApsis']-a['tracks']['Sun']-b['tracks']['MoonApsis']+b['tracks']['Sun']))
    return d

def eclipse_prediction(clock,jd,profile,solar):
    f=lambda t:clock.geometry(t,profile,solar)
    names=tuple(f(jd)['gaps'])
    # Minimize separate boundaries; all geometry remains source-constant cone extension.
    mm={}
    for n in names:
        g=lambda t:f(t)['gaps'][n]
        t=minimum(g,jd-.5,jd+.5);v=g(t)
        ingress=egress=None
        if v<0 and g(jd-.5)>0 and g(jd+.5)>0:
            ingress=root(g,jd-.5,t);egress=root(g,t,jd+.5)
        mm[n]=dict(gap=v,jd=t,ut=jdut(t),ingress=jdut(ingress) if ingress else None,egress=jdut(egress) if egress else None,
            duration_min=(egress-ingress)*1440 if ingress is not None else None,
            context=clock.snapshot(t,profile)['context'],
            ingress_context=clock.snapshot(ingress,profile)['context'] if ingress else None,
            egress_context=clock.snapshot(egress,profile)['context'] if egress else None)
    ty=kind({n:r['gap'] for n,r in mm.items()},solar)
    return dict(type='hybrid' if ty=='both' else ty,phase_geometry=f(jd),minima=mm)

def phase_predictions(clock,start,end,log):
    out=[]
    for k in range(int((start-c.EPOCH_UT)/H)-2,int((end-c.EPOCH_UT)/H)+3):
        center=c.EPOCH_UT+k*H;target=180*(k%2);solar=target==0
        if center<start-4 or center>end+4:continue
        rows={}
        for profile in PROFILES:
            t=root(lambda j:clock.phase(j,profile,target),center-4,center+4)
            rows[profile]=dict(jd=t,ut=jdut(t),context=clock.snapshot(t,profile)['context'],eclipse=eclipse_prediction(clock,t,profile,solar))
        row=dict(k=k,phase='new' if solar else 'full',center=center,profiles=rows)
        log('sealed_phase',**row);out.append(row)
    return out

def groups_stats(data):
    return {g:{p:error_metrics([r['profiles'][p]['error_min'] for r in data if g=='all' or g in (r['phase'],r['rtu'],r['ayana'])]) for p in PROFILES} for g in ('all','new','full',*SEASONS,'Uttarāyaṇa','Dakṣiṇāyana')}

def run(swiss,log):
    before=frozen();engine=Engine(native=True)
    ref0=swiss.state(c.EPOCH_UT);rot=delta(c.APOGEE[0]-ref0['solar_apsis'])
    seed={k:circle(v+rot) for k,v in ref0['tracks'].items()};clock=Clock(seed,rot)
    # Exact zero-offset algorithm parity against independently compiled C11.
    for j in (c.EPOCH_UT,calendar_jd('499-03-21'),calendar_jd('1900-01-01'),T0,T1):
        q=clock.snapshot(j,'native')
        for p in BODIES:
            assert abs(delta(q['bodies'][p][0]-engine.longitude(p,j-c.EPOCH_UT)))<1e-7
            assert abs(q['bodies'][p][1]-engine.latitude(p,j-c.EPOCH_UT))<1e-7
    epoch={p:compare(clock.snapshot(c.EPOCH_UT,p),ref0) for p in ('native','swiss_seed')}
    log('epoch_initialization',jd=c.EPOCH_UT,swiss=ref0,seed=seed,rotation=rot,offsets=clock.offset,epoch_errors=epoch,ancient_delta_t_seconds=swiss.lib.swe_deltat_ex(c.EPOCH_UT,2,ct.create_string_buffer(512))*86400)
    # Same 52 historical windows as previous audit; 16 24-day samples per window.
    hist=[]
    for year,anchor in schedules()[0]:
        rr=[];err=collections.defaultdict(list)
        for i in range(16):
            j=anchor+i*24;b=swiss.state(j);a=clock.snapshot(j,'swiss_seed');r=residual(a,b);rr.append(r)
            for k,v in compare(a,b).items():err[k].append(v['longitude'])
            log('historical_sample',year=year,jd=j,seed=a,reference=b,residual=r)
        w=dict(year=year,jd=anchor+180,residual={k:avg([r[k] for r in rr]) for k in rr[0]},planet_longitude_mae={k:error_metrics(v)['mae'] for k,v in err.items()})
        hist.append(w);log('historical_window',**w)
    clock.models=train_models(hist);log('models_chosen',models=clock.models)
    # Generate ALL 2027 predictions before reading any validation dates or events.
    future=[dict(jd=j,ut=jdut(j),profiles={p:clock.snapshot(j,p,True) for p in PROFILES}) for j in range(int(T1+.5),int(T2+.5))]
    future_phases=phase_predictions(clock,T1,T2,log)
    future_phases=[r for r in future_phases if T1<=r['profiles']['swiss_seed']['jd']<T2]
    predictions=phase_predictions(clock,T0,T1,log)
    # Daily positions computed before the reference call on each date, and all phase and 2027 predictions sealed beforehand.
    prediction_seal=seal(dict(seed=seed,models=clock.models,future=future,future_phases=future_phases,holdout_phases=predictions))
    log('predictions_sealed',sha256=prediction_seal,historical_cutoff=1900,future_reference_rows_used=0,phase_rows=len(predictions))
    accum={p:{b:collections.defaultdict(list) for b in (*BODIES,'MoonApsis')} for p in PROFILES}
    annual=collections.defaultdict(lambda:{p:collections.defaultdict(list) for p in PROFILES})
    daily=[];station={p:{b:dict(prior=None,events=[]) for b in PLANET_GM} for p in (*PROFILES,'swiss')}
    for day in range(int(T0+.5),int(T1+.5)):
        aps={p:clock.snapshot(day,p,True) for p in PROFILES};b=swiss.state(day)
        yy=int(jdut(day)[:4]);report={}
        for p,a in aps.items():
            er=compare(a,b);report[p]=er
            for body,r in er.items():
                for key,v in r.items():accum[p][body][key].append(v)
                annual[yy][p][body].append(r['longitude'])
        for p,rows in [(p,a['bodies']) for p,a in aps.items()]+[('swiss',b['bodies'])]:
            for body in PLANET_GM:
                speed=rows[body][2];v=station[p][body];pr=v['prior']
                if pr and pr[1]*speed<0:
                    t=pr[0]+abs(pr[1])/(abs(pr[1])+abs(speed))
                    v['events'].append(dict(jd=t,direction='retrograde' if speed<0 else 'direct'))
                v['prior']=(day,speed)
        if day%30==0 or day==int(T1+.5)-1:
            daily.append(dict(jd=day,ut=jdut(day),errors=report))
        log('daily_validation',jd=day,reference=b,profiles=aps,errors=report)
    ref_ecl={t:swiss.eclipses(t=='new') for t in ('new','full')}
    phase_rows=[]
    for r in predictions:
        tar=0 if r['phase']=='new' else 180
        j=root(lambda z:swiss.phase(z,tar),r['center']-4,r['center']+4)
        if not T0<=j<T1:continue
        nearby=[v for v in ref_ecl[r['phase']] if abs(v['jd']-j)<1]
        assert len(nearby)<=1
        ref=nearby[0] if nearby else None
        # Native cone supports umbral lunar eclipses only; keep penumbral reference labels separately.
        ref_type=ref['type'] if ref else 'none';target_type='none' if ref_type=='penumbral' else ref_type
        profiles={}
        for p,v in r['profiles'].items():
            profiles[p]=dict(ut=v['ut'],error_min=(v['jd']-j)*1440,type=v['eclipse']['type'],match=v['eclipse']['type']==target_type,context=v['context'],geometry=v['eclipse'])
        row=dict(k=r['k'],phase=r['phase'],reference_ut=jdut(j),reference_type=ref_type,reference_eclipse=ref,comparison_type=target_type,profiles=profiles,
            rtu=r['profiles']['native']['context']['rtu'],ayana=r['profiles']['native']['context']['ayana'])
        phase_rows.append(row);log('phase_validation',**row)
    # Match stations in unique direction with 30-day gate; record false/missed.
    stations={}
    for body in PLANET_GM:
        ev=station['swiss'][body]['events'];stations[body]={}
        for p in PROFILES:
            pe=station[p][body]['events'];used=set();errs=[]
            for a in ev:
                choices=[(abs(b['jd']-a['jd']),i,b) for i,b in enumerate(pe) if i not in used and b['direction']==a['direction'] and abs(b['jd']-a['jd'])<=30]
                if choices:
                    _,i,b=min(choices);used.add(i);errs.append(b['jd']-a['jd'])
            stations[body][p]=dict(reference=len(ev),predicted=len(pe),matched=len(errs),missed=len(ev)-len(errs),extra=len(pe)-len(errs),timing_days=error_metrics(errs) if errs else None)
    eclipses={}
    for p in PROFILES:
        eclipses[p]={}
        for label,rs in [('all',phase_rows),('solar',[r for r in phase_rows if r['phase']=='new']),('lunar_umbral',[r for r in phase_rows if r['phase']=='full'])]:
            counts=collections.Counter(('match' if r['profiles'][p]['match'] else 'miss' if r['profiles'][p]['type']=='none' else 'false_positive' if r['comparison_type']=='none' else 'type_mismatch') for r in rs)
            tp=sum(r['profiles'][p]['type']!='none' and r['comparison_type']!='none' for r in rs)
            eclipses[p][label]=dict(n=len(rs),**counts,true_positive=tp,reference_events=sum(r['comparison_type']!='none' for r in rs),predicted_events=sum(r['profiles'][p]['type']!='none' for r in rs))
    transfer=collections.Counter();lookup={r['k']:r for r in phase_rows}
    for r in phase_rows:
        for n in (6,12,24):
            z=lookup.get(r['k']+2*n)
            if z:
                opposite=r['ayana']!=z['ayana'];transfer[(n,opposite)]+=1
                log('season_transfer',lunations=n,opposite_ayana=opposite,dates=[r['reference_ut'],z['reference_ut']],errors=[[a['profiles'][p]['error_min'] for p in PROFILES] for a in (r,z)])
    metrics={p:{b:{k:error_metrics(v) for k,v in r.items()} for b,r in a.items()} for p,a in accum.items()}
    summary=dict(training_windows=len(hist),training_samples=len(hist)*16,validation_daily=len(accum['native']['Sun']['longitude']),phase_count=len(phase_rows),future_daily=len(future),future_phases=len(future_phases),
        phase_groups=groups_stats(phase_rows),planet_metrics=metrics,stations=stations,eclipses=eclipses,swiss_calls=dict(swiss.calls),season_transfers=[dict(lunations=n,opposite_ayana=o,count=v) for (n,o),v in sorted(transfer.items())],
        penumbral_reference_count=sum(r['reference_type']=='penumbral' for r in phase_rows),constants_changed=False,native_unchanged=True,future_reference_rows_used=0)
    assert before==frozen() and prediction_seal==seal(dict(seed=seed,models=clock.models,future=future,future_phases=future_phases,holdout_phases=predictions))
    log('decision',**summary)
    return dict(summary=summary,seed=seed,rotation=rot,epoch_errors=epoch,epoch_reference=ref0,ephe=dict(version=swiss.version,source_commit=PIN,files=swiss.files),
        frozen=before,seal=prediction_seal,historical=hist,models=clock.models,
        annual={y:{p:{b:error_metrics(v) for b,v in d.items()} for p,d in m.items()} for y,m in sorted(annual.items())},
        sampled_daily=daily,phase_rows=phase_rows,future_phases=future_phases,future_daily=future,
        definitions=dict(reference='Swiss geometric J2000 vectors projected to instantaneous Earth–Moon barycentre orbital plane; osculating mean proxies',seed='One-time Kali osculating mean tracks aligned by common solar apsis rotation; fixed planetary apsides, nodes and source constants retained',daily='12 UT every day; station times daily interpolated, not exact roots',eclipses='Existing global cone geometry extension; lunar penumbral-only excluded from umbral classification; no local contacts',overlay='Historical-only residual fit on seeded track states; empirical research, not source formula',future='Predictions sealed before opening 2000–2026 reference; no 2027 reference rows used; eclipse enumeration can internally find the first post-cutoff sentinel and discards it'))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    with investigation('swiss_kali_full_scale',question='One Swiss Kali initialization, through-1900 historical drift; daily 2000–26 validation and blind 2027 predictions',source_verses=['I.3–5','I.6–12','III.2–5','III.17–25','IV.3','IV.37–48'],units='UT Julian days, degrees, yojanas, minutes',backend='ABH_ROOT; pinned Swiss 2.10.04 reference only') as log:
        swiss=Swiss(a.lib,a.ephe);log('swiss_files',version=swiss.version,pin=PIN,sha256=swiss.files)
        out=run(swiss,log);Path(a.out).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
