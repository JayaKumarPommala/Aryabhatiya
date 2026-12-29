"""Causal IV.48 near-syzygy observational-state audit. Frozen historical kernel.

No reference eclipse clocks, classes, orbital elements or distances enter
the forward pass. Regular quarter-day ephemeris surrogates are not direct
measurements. Forecast horizons are explicitly separate from weekly profiles.
"""
from functools import lru_cache
import hashlib
import json
import math as m
from pathlib import Path
import canon as c
from aryabhatiya import circle,delta,calendar_jd
from pattern_audit import correction,QS,QM,latitude,inv_lat,H,root
from somesvara_audit import (observations,estimate_anomaly,propagate,NS,NM,NA,NP,
                             read,native_control,ut,compare as compare_recent)
from intersection_audit import cone_geometry,kind
from combined_audit import digest
from gola import root as bisect,minimum
from kali_transit import START,END
from diagnostics import investigation
ROOT=Path(__file__).parent

# The quarter-day protocols are uniform over all phases. The screened
# decision policy was designed AFTER inspecting the 2025–26 branch errors;
# the 2021–22 transfer is separate, not a claim of a blinded development set.
PRIMARY='contact_screen_linear'
PROFILES=(
    ('quarter_direct_linear',.5,'linear','direct'),
    ('quarter_direct_inverse',.5,'inverse','direct'),
    ('quarter_zero_linear',.5,'linear','zero'),
    ('quarter_zero_inverse',.5,'inverse','zero'),
    ('quarter_direct_one_day',1.,'linear','direct'),
    ('quarter_direct_three_quarters',.75,'linear','direct'))
MARGIN=.35

def crossings(obs,anchor,step=.25):
    results=[]
    for i in range(112,0,-1):
        t=anchor-(i-1)*step
        _,lon,b=obs[t];_,prev,b0=obs[t-step]
        if (b0<0<=b) or (b0>0>=b):
            f=-b0/(b-b0);z=t-step+step*f
            p=circle(prev+f*delta(lon-prev)-(0 if b>b0 else 180))
            results.append(dict(jd=z,node=p,at_anchor=circle(p+NP*(anchor-z)),ascending=b>b0))
    if not results:raise ArithmeticError('No prior latitude zero')
    return results

def initialize(obs,anchor,mode,method):
    data=[obs[anchor+i] for i in range(-28,1)]
    S=estimate_anomaly([x[0] for x in data],NS,0,QS)
    M=estimate_anomaly([x[1] for x in data],NM,NA,QM)
    sl,ml,b=data[-1]
    sm=circle(c.APOGEE[0]+S['anomaly'])
    rotation=delta(sm+S['correction']-sl)
    mm=circle(ml+rotation-M['correction'])
    prior=crossings(obs,anchor);node0=prior[-1]['at_anchor']
    # IV.48 |beta| <=270 arcmin is an inverse-domain test, not a clamp.
    # Choose the branch nearest the independently observed preceding zero.
    candidates=[];node=node0;valid=abs(b)<=c.INCL[1]
    if valid:
        u=inv_lat(b,mode)
        candidates=[circle(ml-u),circle(ml-(180-u))]
        if method=='direct':node=min(candidates,key=lambda x:abs(delta(x-node0)))
    rec=dict(anchor_jd=anchor,anchor_ut=ut(anchor-c.EPOCH_UT),window_days=28,
             rotation_deg=rotation,sun_mean=sm,moon_mean=mm,apsis=circle(mm-M['anomaly']),
             node=circle(node+rotation),node_zero=circle(node0+rotation),node_correction_deg=delta(node-node0),
             observed_beta=b,observed_moon=ml,observed_sun=sl,mode=mode,method=method,
             inverse_valid=valid,inverse_candidates=candidates,prior_crossings=prior,
             sun_fit=S,moon_fit=M)
    return rec

def state(s,t):
    p=propagate(s,t)
    p['beta']=latitude(p['moon']-p['node'],s['mode'])
    return p

def forecast(k,s):
    solar=k%2==0;center=c.EPOCH_UT+float(k*H)
    def elong(t):
        p=state(s,t);return delta(p['moon']-p['sun']-(0 if solar else 180))
    t=bisect(elong,center-3,center+3)
    def geo(t):
        p=state(s,t)
        return cone_geometry(p['sun_distance'],p['moon_distance'],delta(p['moon']-p['sun']),p['beta'],solar)
    names=('penumbra','umbra','antumbra') if solar else ('outer','inner')
    minima={}
    for name in names:
        u=minimum(lambda v:geo(v)['gaps'][name],t-MARGIN,t+MARGIN)
        minima[name]=dict(jd=u,gap=geo(u)['gaps'][name])
    return dict(k=k,solar=solar,phase_jd=t,phase_ut=ut(t-c.EPOCH_UT),model=kind({n:v['gap'] for n,v in minima.items()},solar),
                phase_error_deg=elong(t),lead_days=t-s['anchor_jd'],anchor_jd=s['anchor_jd'],state=state(s,t),
                geometry=geo(t),minima=minima)

def screen_decision(zero_type,direct_type):
    """Conservative occurrence screen, zero-crossing central type if both
    states support overlap. This is a modern decision policy, not a new
    physical eclipse formula or a uniquely consistent state."""
    return zero_type if zero_type!='none' and direct_type!='none' else 'none'

def forward(obs,ks,log,profile_specs=PROFILES):
    @lru_cache(None)
    def init(anchor,mode,method):return initialize(obs,anchor,mode,method)
    runs={}
    # Preliminary prediction is from first regular sample <= native mean−5d.
    # The refined anchor is chosen by that forward clock, not by the target.
    preliminary={}
    for k in ks:
        a=m.floor((c.EPOCH_UT+float(k*H)-5)*4)/4
        s=init(a,'inverse','zero')
        p=forecast(k,s);preliminary[k]=p
        log('preliminary',**p)
    for name,lead,mode,method in profile_specs:
        rows=[]
        for k in ks:
            p=preliminary[k]
            a=m.floor((p['phase_jd']-lead)*4)/4
            assert a>p['anchor_jd']
            # Reject a candidate update if its own predicted search interval
            # overlaps its data cutoff; step back a quarter without refitting.
            while True:
                s=init(a,mode,method);r=forecast(k,s)
                if r['lead_days']>=MARGIN:break
                log('causal_reject',profile=name,k=k,anchor=a,predicted_lead=r['lead_days'])
                a-=.25
            assert all(x['jd']>=a for x in r['minima'].values())
            r.update(initialization=s,preliminary_phase_jd=p['phase_jd'],nominal_lead=lead)
            rows.append(r);log('forecast',profile=name,**r)
        runs[name]=rows
    # Development-set refinement: require both independent node estimates to
    # support outer contact, and retain the zero-crossing type if they do.
    # This is a conservative *decision policy* over two states, not a
    # single dynamical solution or a formula found in the Sanskrit.
    if 'quarter_direct_linear' in runs and 'quarter_zero_linear' in runs:
        screened=[]
        for a,b in zip(runs['quarter_zero_linear'],runs['quarter_direct_linear'],strict=True):
            assert a['k']==b['k'] and a['anchor_jd']==b['anchor_jd']
            supports=(a['model']!='none',b['model']!='none')
            result=dict(a,model=screen_decision(a['model'],b['model']),
                screen=dict(zero_type=a['model'],direct_type=b['model'],outer_contact_support=list(supports),
                    agrees=a['model']==b['model'],direct_beta=b['state']['beta'],
                    direct_inverse_valid=b['initialization']['inverse_valid'],
                    direct_minima=b['minima'],direct_node=b['state']['node']))
            screened.append(result);log('screen',k=a['k'],**result['screen'],decision=result['model'])
        runs[PRIMARY]=screened
    log('predictions_frozen',profiles=list(runs),count=len(ks),
        sha256=hashlib.sha256(json.dumps(runs,sort_keys=True).encode()).hexdigest())
    return runs

def phases(start,end):
    return [k for k in range(int(start/float(H))-1,int(end/float(H))+2) if start<=root(k)<end]

def compare_transfer(runs,ks,source,log):
    labels=source['phases']
    assert len(ks)==len(labels)
    by_k={}
    for k,p in zip(ks,labels,strict=True):
        assert (k%2==0)==(p['body']=='SE')
        assert abs(c.EPOCH_UT+float(k*H)-calendar_jd(p['ut']))<2
        by_k[k]=p
    out={}
    for name,rows in runs.items():
        rr=[]
        for r in rows:
            p=by_k[r['k']];expected=p['nasa']['kind'] if p['nasa'] else 'none'
            ref_jd=calendar_jd(p['ut'])
            x=dict(r,expected=expected,reference_phase=p['ut'],ref_id=p['nasa']['id'] if p['nasa'] else None,
                   residual_min=(r['phase_jd']-ref_jd)*1440,
                   reference_lead_days=ref_jd-r['anchor_jd'],match=expected==r['model'])
            rr.append(x)
            log('transfer_comparison',profile=name,k=r['k'],expected=expected,actual=r['model'],match=x['match'],
                reference_lead=x['reference_lead_days'],residual_min=x['residual_min'])
        out[name]=dict(rows=rr,summary=dict(matches=sum(x['match'] for x in rr),count=len(rr),
             unresolved=sum(not x['match'] for x in rr),phase_mae_min=sum(abs(x['residual_min']) for x in rr)/len(rr),
             min_reference_lead_days=min(x['reference_lead_days'] for x in rr)))
    return out

if __name__=='__main__':
    before=digest()
    with investigation('quarter_day_latitude_refinement',source='Someśvara IV.48, I.8, I.10, III.21, IV.38–42; DE441 position surrogate',
                       no_observer=True,frozen=before,profiles=PROFILES,units='UT JD, deg, yojanas') as log:
        obs=observations(read('evidence/geocentric_quarter_recent.json'))
        ks=phases(START,END)
        runs=forward(obs,ks,log)
        t_obs=observations(read('evidence/geocentric_quarter_transfer.json'))
        t_ks=phases(calendar_jd('2021-01-01')-c.EPOCH_UT,calendar_jd('2023-01-01')-c.EPOCH_UT)
        # Freeze transfer predictions before reading its reference categories.
        t_runs=forward(t_obs,t_ks,log,tuple(x for x in PROFILES if x[0] in ('quarter_direct_linear','quarter_zero_linear')))
        baseline=[native_control(k) for k in ks]
        result=compare_recent({},runs,baseline,read('validation/recent.json'),log)
        for name,p in result['profiles'].items():
            print(name,p['summary']['matches'],p['summary']['resolved'],
                  [(r['reference_phase'][:10],r['expected'],r['model'],round(r['state']['beta'],3)) for r in p['rows'] if not r['match']],
                  'minlead',p['summary']['min_lead_days'],flush=True)
        for name,p in result['profiles'].items():
            for r in p['rows']:
                r['reference_lead_days']=calendar_jd(r['reference_phase'])-r['anchor_jd']
        transfer=compare_transfer(t_runs,t_ks,read('evidence/nasa_transfer.json'),log)
        for name,p in transfer.items():
            print('transfer',name,p['summary'],[(r['reference_phase'][:10],r['expected'],r['model']) for r in p['rows'] if not r['match']],flush=True)
        for label,profiles in [('development',result['profiles']),('transfer',transfer)]:
            rr=profiles[PRIMARY]['rows']
            counts=dict(count=len(rr),direct_valid=sum(r['screen']['direct_inverse_valid'] for r in rr),
                classification_disagreements=sum(not r['screen']['agrees'] for r in rr),
                outer_disagreements=sum(len(set(r['screen']['outer_contact_support']))>1 for r in rr),
                min_reference_lead_days=min(r['reference_lead_days'] for r in rr))
            log('screen_summary',period=label,**counts)
            profiles[PRIMARY]['summary'].update(counts)
        assert before==digest()
        result.update(transfer=transfer,development_not_blind=True,decision_policy_not_historical=True,primary=PRIMARY,no_observer=True,epoch_unchanged=True,frozen_sha256=before,
                      surrogate_not_raw_observation=True,profile_specs=PROFILES)
        (ROOT/'validation/latitude_refinement.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
