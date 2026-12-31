"""Publish compact reviewed metrics and dated forecasts; raw logs stay local."""
import argparse,json,collections
from pathlib import Path
from aryabhatiya import calendar_jd
from diagnostics import investigation
from kali_drift_forecast import error_metrics, derivative, forecast_fit
from swiss_full_scale import PROFILES, BODIES, T0,T1,T2
def review(d,log):
    s=d['summary'];nasa=json.loads(Path('evidence/nasa_phases_holdout_2000_26.json').read_text())['phases']
    ns={p:[] for p in (*PROFILES,'Swiss')};contacts={p:{k:collections.defaultdict(list) for k in ('solar','lunar_umbral')} for p in PROFILES}
    compact=[]
    for r in d['phase_rows']:
        j=calendar_jd(r['reference_ut']);phase=r['phase'];nr=min((a for a in nasa if a['angle']==(0 if phase=='new' else 180)),key=lambda a:abs(calendar_jd(a['ut'])-j))
        nj=calendar_jd(nr['ut']);assert abs(nj-j)<.1
        ns['Swiss'].append((j-nj)*1440)
        row=dict(k=r['k'],phase=phase,reference_ut=r['reference_ut'],reference_type=r['reference_type'],nasa_ut=nr['ut'],rtu=r['rtu'],ayana=r['ayana'],profiles={})
        for p,q in r['profiles'].items():
            ns[p].append((calendar_jd(q['ut'])-nj)*1440)
            g=q['geometry'];m=g['minima']['penumbra' if phase=='new' else 'outer']
            out=dict(ut=q['ut'],error_min=round(q['error_min'],5),type=q['type'],duration_min=m['duration_min'],ingress=m['ingress'],egress=m['egress'])
            if r['reference_eclipse'] and m['duration_min'] is not None and r['comparison_type']!='none':
                a,b=r['reference_eclipse']['contacts'][2:4]
                if a>0 and b>a:
                    er=dict(ingress_min=(calendar_jd(m['ingress'])-a)*1440,egress_min=(calendar_jd(m['egress'])-b)*1440,duration_min=m['duration_min']-(b-a)*1440)
                    out['contact_error']=er
                    for k,v in er.items():contacts[p]['solar' if phase=='new' else 'lunar_umbral'][k].append(v)
            row['profiles'][p]=out
        compact.append(row);log('review_contact_and_nasa',**row)
    s['nasa_phase_metrics']={k:error_metrics(v) for k,v in ns.items()}
    s['paired_contact_metrics']={p:{g:{k:error_metrics(v) for k,v in r.items()} for g,r in d1.items()} for p,d1 in contacts.items()}
    rates={}
    for k,m in d['models'].items():
        f=m['candidates'][m['selected']]
        rates[k]=dict(selected=m['selected'],historical_cv_mae=f['historical_hindcast']['mae'],first=d['historical'][0]['residual'][k],last=d['historical'][-1]['residual'][k],rate_2026=derivative(f,T1),forecast_2027=forecast_fit(f,T1+182.5))
    future=[]
    for r in d['future_phases']:
        o=dict(k=r['k'],phase=r['phase'],profiles={})
        for p,q in r['profiles'].items():
            g=q['eclipse'];m=g['minima']['penumbra' if r['phase']=='new' else 'outer']
            o['profiles'][p]=dict(ut=q['ut'],type=g['type'],ingress=m['ingress'],egress=m['egress'],duration_min=m['duration_min'],rtu=q['context']['rtu'],ayana=q['context']['ayana'],minima={k:{x:v[x] for x in ('gap','ut','ingress','egress','duration_min')} for k,v in g['minima'].items()})
        future.append(o)
    # Compact daily forecasts include all bodies, speeds, tithi and seasonal context.
    fd=[]
    for r in d['future_daily']:
        v={}
        for p,q in r['profiles'].items():
            b={k:[round(x,7) if x is not None else None for x in z] for k,z in q['bodies'].items()}
            e=(b['Moon'][0]-b['Sun'][0])%360
            v[p]=dict(bodies=b,lunar_apsis=round(q['tracks']['MoonApsis'],7),tithi=int(e/12)+1,rtu=q['context']['rtu'],ayana=q['context']['ayana'],shadow_diameter=round(q['shadow_diameter'],6))
        fd.append(dict(ut=r['ut'],profiles=v))
    assert len(compact)==len(nasa)==s['phase_count']
    log('review_summary',nasa=s['nasa_phase_metrics'],contacts=s['paired_contact_metrics'],future_phase_count=len(future),future_daily_count=len(fd),rates=rates)
    return dict(summary=s,seed=d['seed'],rotation=d['rotation'],ephe=d['ephe'],frozen=d['frozen'],seal=d['seal'],epoch_errors=d['epoch_errors'],epoch_reference=d['epoch_reference'],
        rates=rates,historical=d['historical'],models=d['models'],annual=d['annual'],phase_rows=compact,future_phases=future,future_daily=fd,definitions=d['definitions'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('target');a=p.parse_args()
    with investigation('swiss_full_scale_review',source=a.source,scope='NASA reference and Swiss matched contacts only; no refit or 2027 reference') as log:
        d=review(json.loads(Path(a.source).read_text()),log)
        Path(a.target).write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
