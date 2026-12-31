"""One-time Kali seed, fixed Arya rates; 2000–2026 geometric phase diagnostic."""
import json, math, statistics
import swisseph as swe
import canon as c
from aryabhatiya import arc, calendar_jd, delta, jya, track, _equation
from diagnostics import investigation
from lahiri_reference_audit import swiss, utc
from mean_node_apogee_seed_audit import seeds, state, PROFILES

START=calendar_jd('2000-01-01T00:00:00Z')
END=calendar_jd('2027-01-01T00:00:00Z')

def swiss_phase(jd,target):
    return delta(swiss(jd,swe.MOON,True)[0]-swiss(jd,swe.SUN,True)[0]-target)

def find_bracketed(f, lo, hi, step=.25):
    a=lo; fa=f(a)
    while a<hi:
        b=min(a+step,hi);fb=f(b)
        if fa<=0<=fb and fb-fa<20:
            for _ in range(40):
                m=(a+b)/2
                if f(m)<0:a=m
                else:b=m
            yield (a+b)/2
        a,fa=b,fb

def metrics(values):
    return dict(n=len(values),mean_signed=sum(values)/len(values),mae=sum(map(abs,values))/len(values),maximum_absolute=max(map(abs,values)))

def node_rate(jd):return (360*c.REV[c.TRACKS.index('MoonNode')]/c.DAYS)
def apog_rate(jd):return (360*c.REV[c.TRACKS.index('MoonApsis')]/c.DAYS)

def main():
    with investigation('mean_seed_drift_trace',question='Why does one-time Swiss Lahiri mean-node and mean-apogee initialization worsen the two eclipse checks?',sources=['Aryabhatiya I.4–8, III.2–5, IV.3 and IV.33–42','Bhaskara I and Somesvara commentaries','Swiss Ephemeris mean-node and mean-apogee documentation'],units='UT JD, deg, deg/day, minutes, yojana',backend='frozen Arya ABH_ROOT, separate seed profiles; Swiss 2.10.03 Moshier') as log:
        seed=seeds();log('kali_seed',**seed)
        # Event times are Swiss geometric comparison points, not observations.
        references=[]
        for target in (0,180):
            for j in find_bracketed(lambda t:swiss_phase(t,target),START,END):
                references.append((j,target))
        references.sort()
        rows=[]
        for j,target in references:
            ref={k:swiss(j,obj,True) for k,obj in (('sun',swe.SUN),('moon',swe.MOON),('node',swe.MEAN_NODE),('apogee',swe.MEAN_APOG))}
            q=dict(jd=j,ut=utc(j),phase='new' if target==0 else 'full',reference=dict(sun=ref['sun'][0],moon=ref['moon'][0],moon_latitude=ref['moon'][1],mean_node=ref['node'][0],mean_apogee=ref['apogee'][0]),profiles={})
            for p in PROFILES:
                s=state(j,p,seed)
                roots=list(find_bracketed(lambda t:delta(state(t,p,seed)['phase']-target),j-1,j+1,.125))
                if len(roots)!=1:raise RuntimeError(f'phase root count {p} {j} {len(roots)}')
                q['profiles'][p]=dict(root_ut=utc(roots[0]),root_error_min=(roots[0]-j)*1440,phase_error_deg=delta(s['phase']-target),latitude=s['beta'],latitude_error=s['beta']-ref['moon'][1],node=s['pata'],node_residual=delta(s['pata']-ref['node'][0]),apogee=s['mandocca'],apogee_residual=delta(s['mandocca']-ref['apogee'][0]),moon_node=s['moon_node'],moon_karna=s['moon_karna'],season=s['season'])
            # Distinct fixed-state controls: changing one input need not isolate causality.
            n=state(j,'native',seed)
            beta_swiss_node=arc(jya(c.INCL[1])*jya(n['moon']-ref['node'][0])/c.R)
            moon_swiss_apog=(n['mean_moon']+_equation(n['mean_moon']-ref['apogee'][0],c.MANDA[1],False))%360
            q['controls']=dict(beta_if_swiss_mean_node=beta_swiss_node,phase_if_swiss_mean_apogee=delta(moon_swiss_apog-n['sun']-target))
            log('phase_comparison',**q);rows.append(q)
        if len(rows)!=668:raise AssertionError(f'expected 668 reference phases, got {len(rows)}')
        summary={p:{'phase_time_min':metrics([r['profiles'][p]['root_error_min'] for r in rows]),'phase_angle_deg':metrics([r['profiles'][p]['phase_error_deg'] for r in rows]),'latitude_deg':metrics([r['profiles'][p]['latitude_error'] for r in rows]),'node_deg':metrics([r['profiles'][p]['node_residual'] for r in rows]),'apogee_deg':metrics([r['profiles'][p]['apogee_residual'] for r in rows])} for p in PROFILES}
        seasonal={}
        for s in ('Śiśira','Vasanta','Grīṣma','Varṣā','Śarad','Hemanta'):
            sub=[r for r in rows if r['profiles']['native']['season']['rtu']==s]
            seasonal[s]={p:dict(phase_time_min=metrics([r['profiles'][p]['root_error_min'] for r in sub]),latitude_deg=metrics([r['profiles'][p]['latitude_error'] for r in sub])) for p in PROFILES}
        ayanas={}
        for a in ('Uttarāyaṇa','Dakṣiṇāyana'):
            sub=[r for r in rows if r['profiles']['native']['season']['ayana']==a]
            ayanas[a]={p:dict(phase_time_min=metrics([r['profiles'][p]['root_error_min'] for r in sub]),latitude_deg=metrics([r['profiles'][p]['latitude_error'] for r in sub])) for p in PROFILES}
        pairs=[]
        for stride,lunations in ((12,6),(24,12)):
            for i in range(len(rows)-stride):
                a,b=rows[i],rows[i+stride]
                if a['phase']!=b['phase']:raise AssertionError('phase ordering changed')
                q=dict(first=a['ut'],second=b['ut'],lunations=lunations,first_ayana=a['profiles']['native']['season']['ayana'],second_ayana=b['profiles']['native']['season']['ayana'],first_rtu=a['profiles']['native']['season']['rtu'],second_rtu=b['profiles']['native']['season']['rtu'])
                log('seasonal_transfer',**q);pairs.append(q)
        # Follow the wrapped residual in <=5-year steps. This exposes full
        # rotations hidden by a small wrapped angular difference.
        drift=[]; prev={}; cumulative={'node':0.,'apogee':0.}
        span=calendar_jd('2026-12-31T12:00:00Z')-c.EPOCH_UT
        count=math.ceil(span/(5*365.25))
        for i in range(count+1):
            jd=c.EPOCH_UT+span*i/count
            q=state(jd,'both',seed)
            raw={'node':delta(q['pata']-swiss(jd,swe.MEAN_NODE,True)[0]),'apogee':delta(q['mandocca']-swiss(jd,swe.MEAN_APOG,True)[0])}
            if i:
                for k in cumulative:cumulative[k]+=delta(raw[k]-prev[k])
            prev=raw
            item=dict(jd_ut=jd,elapsed_days=jd-c.EPOCH_UT,node_wrapped=raw['node'],apogee_wrapped=raw['apogee'],node_unwrapped=cumulative['node'],apogee_unwrapped=cumulative['apogee'])
            log('five_year_drift',**item);drift.append(item)
        rates=[]
        for label,jd in [('Kali',c.EPOCH_UT),('1900',calendar_jd('1900-01-01T12:00:00Z')),('2026',calendar_jd('2026-01-01T12:00:00Z'))]:
            h=.5
            def rate(obj):return delta(swiss(jd+h,obj,True)[0]-swiss(jd-h,obj,True)[0])/(2*h)
            r=dict(epoch=label,jd_ut=jd,arya_node_deg_day=node_rate(jd),swiss_node_deg_day=rate(swe.MEAN_NODE),arya_apogee_deg_day=apog_rate(jd),swiss_apogee_deg_day=rate(swe.MEAN_APOG))
            log('instantaneous_mean_rates',**r);rates.append(r)
        log('summary',summary=summary,seasonal=seasonal,ayanas=ayanas,rates=rates,drift_end=drift[-1],seasonal_transfers=len(pairs))
        print(json.dumps(dict(definitions=dict(reference='Swiss 2.10.03 Moshier Lahiri geometric ecliptic-of-date, no nutation; UT',baseline='strict Arya ABH_ROOT; no calibration',seed='only mean node and mean apogee initialized once at Kali epoch; source rates unchanged',caution='Kali epoch lies outside the Moshier lunar-theory fitting interval, Swiss mean elements are not observed or automatically equivalent to historical parameters, native-to-Lahiri axis alignment assumed',scope='global geocentric phase and latitude only; no eclipse-contact or satellite-image validation'),seed=seed,summary=summary,seasonal=seasonal,ayanas=ayanas,seasonal_transfers=pairs,rates=rates,drift=drift,rows=rows),ensure_ascii=False,separators=(',',':'),allow_nan=False))

if __name__=='__main__':main()
