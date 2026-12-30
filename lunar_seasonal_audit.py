"""Frozen seasonal/ayana diagnostics for all lunar recurrence-window phases."""
import csv
import hashlib
import json
import canon as c
from aryabhatiya import calendar_jd, delta
from diagnostics import investigation
from kali_state_audit import ROOT, Clock, source_counts
from lunar_manuscript_audit import WitnessClock, run_phase, margins, frozen as old_frozen
from lunar_revolution_audit import recurrence
from season_clock_audit import SEASONS, axis, seasonal, source_check
from solar_manda_audit import START, END
from tithi_clock_audit import fingerprint

AYANAS=('Uttarāyaṇa','Dakṣiṇāyana')
GRETIL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'

def frozen():
    before=old_frozen()
    for p in ('lunar_manuscript_audit.py','season_clock_audit.py'):
        before[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return before

def context(n):
    """Season from native true Sun; nearest and directed boundary distances."""
    s=seasonal(n['sun']);a=(n['sun']-270)%360
    se=a%60;ay=a%180
    return dict(s,mean_sun_lon=n['sun_mean'],mean_rtu=seasonal(n['sun_mean'])['rtu'],
        mean_ayana=seasonal(n['sun_mean'])['ayana'],
        previous_rtu_deg=se,next_rtu_deg=60-se,
        previous_ayana_deg=ay,next_ayana_deg=180-ay,
        nearest_rtu_deg=min(se,60-se),nearest_ayana_deg=min(ay,180-ay),
        declination_direction='increasing' if a<180 else 'decreasing',
        moon=n['moon'],moon_mean=n['moon_mean'],pata=n['pata'],mandocca=n['mandocca'],
        moon_node_deg=delta(n['moon']-n['pata']),moon_node_axis_deg=axis(n['moon']-n['pata']),
        sun_node_axis_deg=axis(n['sun']-n['pata']),moon_anomaly_deg=delta(n['moon_mean']-n['mandocca']))

def native(log,only=None):
    before=frozen();source=source_check();counts=source_counts()
    base=Clock(counts);cl=WitnessClock(counts,'baseline')
    step=2*recurrence(counts,log)['chosen']['lunations']
    lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (START,END));rows=[]
    for k in range(int(lo/float(base.H))-2,int(hi/float(base.H))+3):
        if k%2==0 or only is not None and k not in only:continue
        t,_=base.phase(k,'direct')
        if not lo<=t<hi:continue
        for j in (-1,0,1):
            n=k+j*step
            p=run_phase(cl,n,log);s=context(cl.state(p['day'],'direct'))
            # Phase plus moving edge minima and existing ingress/egress.
            edge_context={}
            for edge,v in p['edges'].items():
                one={}
                for point in ('day','first','last'):
                    if point in v:
                        state=cl.state(v[point],'direct');x=context(state)
                        g=margins(state,'baseline',p['phase_amplitude'])
                        one[point]=dict(day=v[point],**x,beta=g['beta'],sun_distance=g['S'],
                            moon_distance=g['M'],shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*g['M']/g['S'],
                            signed_clearance=g[edge])
                edge_context[edge]=one
            r=dict(anchor=k,cycle=j,k=n,day=p['day'],ut=p['ut'],kind=p['kind'],
              **s,beta=p['beta'],sun_distance=p['S'],moon_distance=p['M'],
              shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*p['M']/p['S'],
              gaps={edge:v['gap'] for edge,v in p['edges'].items()},
              edge_context=edge_context)
            log('native_seasonal_phase',**r);rows.append(r)
    assert len(rows)==3*(74 if only is None else len(only)) and frozen()==before
    return dict(rows=rows,source=source,recurrence_step=step,frozen_sha256=before,
        constants_changed=False,baseline_changed=False,reference_before_prediction=False)

def summary(rows):
    fails=[r for r in rows if r['kind']!=r['expected']]
    return dict(phases=len(rows),matches=len(rows)-len(fails),mismatches=len(fails),
        reference_events=sum(r['expected']!='none' for r in rows),
        native_events=sum(r['kind']!='none' for r in rows),
        false_positives=sum(r['expected']=='none' for r in fails),
        false_negatives=sum(r['kind']=='none' for r in fails),
        wrong_types=sum(r['kind']!='none' and r['expected']!='none' for r in fails))

def compare(p,log):
    cat=list(csv.DictReader((ROOT/'evidence/nasa_lunar_recurrence.csv').read_text().splitlines()))
    for e in cat:e['day']=calendar_jd(e['td'])-int(e['delta_t'])/86400-c.EPOCH_UT
    rows=[];matched=[]
    for r in p['rows']:
        events=[e for e in cat if abs(e['day']-r['day'])<1]
        assert len(events)<=1
        e=events[0] if events else None
        if e:matched.append(e['id'])
        q={k:v for k,v in r.items() if k!='edge_context'}
        q.update(date=r['ut'][:10],expected=e['kind'] if e else 'none',reference_id=e['id'] if e else '',
            penumbral_magnitude=-r['gaps']['penumbra']/c.MOON_D,
            reference_penumbra=float(e['penumbral_magnitude']) if e else None)
        rows.append(q); log('seasonal_reference_comparison',**q)
    assert sorted(matched)==sorted(e['id'] for e in cat)
    out={}
    for key,rs in [(str(j),[r for r in rows if r['cycle']==j]) for j in (-1,0,1)]+[('all',rows)]:
        out[key]=dict(total=summary(rs),ayana={a:summary([r for r in rs if r['ayana']==a]) for a in AYANAS},
            rtu={s:summary([r for r in rs if r['rtu']==s]) for s in SEASONS})
    # All within-window six-lunation controls, not a hand-selected eclipse pair.
    pairs=[]
    for j in (-1,0,1):
        lookup={r['k']:r for r in rows if r['cycle']==j}
        for k,a in sorted(lookup.items()):
            b=lookup.get(k+12)
            if not b:continue
            one=dict(cycle=j,first=a['date'],second=b['date'],
                first_rtu=a['rtu'],second_rtu=b['rtu'],first_ayana=a['ayana'],second_ayana=b['ayana'],
                opposite_ayana=a['ayana']!=b['ayana'],civil_days=b['day']-a['day'],
                solar_advance=(b['sun_lon']-a['sun_lon'])%360,
                node_axis_advance=axis(b['moon_node_axis_deg']-a['moon_node_axis_deg']),
                first_axis=a['moon_node_axis_deg'],second_axis=b['moon_node_axis_deg'],
                first_beta=a['beta'],second_beta=b['beta'],first_mismatch=a['kind']!=a['expected'],
                second_mismatch=b['kind']!=b['expected'])
            pairs.append(one);log('six_lunation_seasonal_transfer',**one)
    cases=[r for r in rows if r['cycle']==0 and r['kind']!=r['expected']]
    pairs_summary=dict(count=len(pairs),opposite=sum(x['opposite_ayana'] for x in pairs),
        both_mismatched=sum(x['first_mismatch'] and x['second_mismatch'] for x in pairs),
        opposite_latitude_sign=sum(x['first_beta']*x['second_beta']<0 for x in pairs),
        min_solar_advance=min(x['solar_advance'] for x in pairs),max_solar_advance=max(x['solar_advance'] for x in pairs))
    log('seasonal_summary',summary=out,pairs=pairs_summary,cases=cases)
    return dict(comparisons=rows,summary=out,cases=cases,six_lunation_pairs=pairs,
                pairs_summary=pairs_summary,matched_catalogue=len(matched))

def run(log):
    p=native(log);h=fingerprint(p);log('seasonal_predictions_frozen',sha256=h)
    q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return dict(p,predictions_sha256=h,**q)
if __name__=='__main__':
    with investigation('mandatory_lunar_seasonal_ayana',
      question='Are the residuals concentrated in native seasons or opposite ayanas?',
      verses=['III.2','III.3','III.5 and Laṭadeva','IV.3','IV.36','IV.39–42'],
      units='Kali civil days, fixed source longitude degrees, yojanas; reference downstream only',
      backend='unchanged historical combined; seasonal context only') as log:
        print(json.dumps(run(log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
