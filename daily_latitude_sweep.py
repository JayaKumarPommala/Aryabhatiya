"""Exploratory daily nominal-lead sweep; all 48 candidates retained. Not a selected predictor."""
from somesvara_audit import *
from combined_audit import digest
from diagnostics import investigation
from pathlib import Path
from functools import lru_cache

def direct(s,obs,mode,method):
    a=s['anchor_jd'];_,l,b=obs[a]
    ns=circle(s['node']-s['rotation_deg'])
    if abs(b)>c.INCL[1]:
        return s,False
    arg=inv_lat(b,mode)
    choices=[circle(l-arg),circle(l-(180-arg))]
    p=min(choices,key=lambda x:abs(delta(x-ns)))
    return {**s,'node':circle(p+s['rotation_deg'])},True

def fcast(k,s,mode):
    # reuse same propagated states and same cone at all evals.
    solar=k%2==0;center=c.EPOCH_UT+float(k*H)
    def st(t):
        p=propagate(s,t); p['beta']=latitude(p['moon']-p['node'],mode);return p
    def elong(t):
        p=st(t);return delta(p['moon']-p['sun']-(0 if solar else 180))
    t=bisect(elong,center-3,center+3)
    def geom(t):
        p=st(t)
        return cone_geometry(p['sun_distance'],p['moon_distance'],delta(p['moon']-p['sun']),p['beta'],solar)
    names=('penumbra','umbra','antumbra') if solar else ('outer','inner')
    mi={}
    for name in names:
        u=minimum(lambda x:geom(x)['gaps'][name],t-.35,t+.35)
        mi[name]=dict(jd=u,gap=geom(u)['gaps'][name])
    return dict(k=k,model=kind({n:x['gap'] for n,x in mi.items()},solar),phase_jd=t,lead_days=t-s['anchor_jd'],state=st(t),minima=mi,anchor_jd=s['anchor_jd'])
before=digest()
obs=observations(read('evidence/geocentric_daily.json'))
ks=[k for k in range(int(START/float(H))-1,int(END/float(H))+2) if START<=root(k)<END]
@lru_cache(None)
def ini(a,w):return initialize(obs,a,w)
runs={}
with investigation('latitude_near_phase_exploration',verses=['1.8','4.38','4.48'],purpose='compare direct inverse and zero-crossing at fixed lead, no fitted constants') as log:
 for lead in [1,2,3,5]:
  for w in [7,14,28]:
   for mode in ['linear','inverse']:
    for method in ['direct','zero']:
     name=f'{lead}_{w}_{mode}_{method}'
     rows=[]
     for k in ks:
      a=FIRST+int((c.EPOCH_UT+float(k*H)-lead-FIRST)//1)
      s=ini(a,w)
      if method=='direct':s,valid=direct(s,obs,mode,method)
      else:valid=False
      r=fcast(k,s,mode);r['valid']=valid;rows.append(r);log('forward',profile=name,**r)
     runs[name]=rows
 log('predictions_frozen',profiles=list(runs))
 labels={r['k']:r for r in read('validation/recent.json')['rows']}
 reviewed=[]
 for n,rows in runs.items():
    bad=[]
    for r in rows:
        l=labels[r['k']];expected=l['nasa']['kind'] if l['nasa'] else 'none'
        if expected!=r['model']:bad.append((l['nasa_phase'][:10],expected,r['model'],round(r['state']['beta'],3)))
    mini=min(r['lead_days'] for r in rows)
    log('compare',profile=n,bad=bad,min_lead=mini)
    reviewed.append(dict(profile=n,disagreements=bad,matches=len(rows)-len(bad),min_lead_days=mini))
    print(n,len(bad),round(mini,2),bad,flush=True)
 assert before==digest()
 (ROOT/'validation/daily_latitude_sweep.json').write_text(json.dumps(dict(profiles=reviewed,frozen_sha256=before,no_observer=True),separators=(',',':'))+'\n')
