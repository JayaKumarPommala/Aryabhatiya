"""I.4–5, IV.3, 33–34, 41–42, 48: fixed-rate node trace and observed sites.
No new constants, fitted epoch, rate or modern observational initialization.
Native candidates are sealed before reference labels/observed contact times.
"""
import argparse,base64,ctypes as ct,gzip,hashlib,json,math as m,re
from collections import defaultdict,Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import canon as c
from aryabhatiya import arc,jya,circle,delta,track,calendar_jd
from gola import root
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,BASE,H,frozen,seal,hash_file,jdut,T0,T1
from swiss_eclipse_trace import phase_root,extrema,mean_elements,RE,RS,RM
from swiss_ujjain_audit import (state,global_geometry,zenith,vec,mul,sub,unit,dot,cross,norm,clamp,angle,solar_discs,
    local_state,local_solution,compact,ReferenceSite,SITE,visible_label,relative_reference)
from swiss_gati_audit import ARTIFACTS,OLD,TRACE,PRIOR,second,project,recontext
from swiss_parallax_plane_audit import sources
from kali_drift_forecast import error_metrics
from lunar_seasonal_audit import context
GATI=BASE/'validation/swiss_gati_audit.json'
OBSFILE=BASE/'evidence/lunar_contact_observations.json'
SITEFILE=BASE/'evidence/lunar_observer_sites.json'
ARTIFACTS=ARTIFACTS+(GATI,OBSFILE,SITEFILE)
PROFILES=('kali_fixed_node','cutoff_fixed_node')
RATE=-360*c.NODE/c.DAYS
CUT=calendar_jd('1900-12-31T00:00:00')
# Locations are study inputs, not new initialization. Native sightlines
# retain zero height; published elevation affects the Swiss site only.
EXTRA={
 'legend':dict(date='2005-04-08',lat=-(1+19.35/60),east=-109.5,elevation_m=10,locality='Galápagos Legend, Pacific Ocean',report='https://web.williams.edu/Astronomy/eclipse/eclipse2005/2005hybrid/ecl05_SolarPhysics.pdf',precision='Published ship position at eclipse; moving platform, deck ~10 m'),
 'discoverer':dict(date='2005-04-08',lat=-(22+37.19/60),east=-(129+38.67/60),elevation_m=12.5,locality='World Discoverer, Pacific Ocean',report='https://web.williams.edu/Astronomy/eclipse/eclipse2005/2005hybrid/ecl05_SolarPhysics.pdf',precision='Published ship position, midpoint of reported deck elevation 10–15 m'),
 'neuquen':dict(date='2020-12-14',lat=-(39+42/60+40.4/3600),east=-(70+23/60+57.6/3600),elevation_m=1082,locality='Neuquén province, Argentina',report='https://link.springer.com/article/10.1007/s11207-023-02231-5',precision='Published scientific expedition position and approximate elevation'),
 'exmouth':dict(date='2023-04-20',lat=-21.94508,east=114.13148,elevation_m=0,locality='Exmouth, Western Australia',report='https://robhawley.net/2023Australia/index.html',precision='Observer reported position; elevation unavailable, zero-height convention'),
 'surabaya':dict(date='2023-05-05',lat=-7.24917,east=112.75083,elevation_m=0,locality='Surabaya, Indonesia',report='https://commons.wikimedia.org/wiki/File:Penumbral_Lunar_Eclipse_2023_May_5-6.jpg',coordinate_source='https://www.geonames.org/1625822/surabaya.html',precision='GeoNames city point, not camera position; timestamp explicit UTC but one caption local hour inconsistent')}
DATES={'hays':'2025-03-14','will':'2025-03-14','shanos':'2026-03-03','teske':'2026-08-28'}

def source_ledger():
    out=sources()
    s=(BASE/'index.html').read_text()
    d=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',s)[1])))
    lines='\n'.join(v[1] for v in d.values()).splitlines()
    for verse,cue in [('I.4','buphinaca'),('I.5','pātasya ṣaḍrāśayaḥ')]:
        i=next(i for i,l in enumerate(lines) if cue in l)
        a=max(0,i-3);b=min(i+4,len(lines));v='\n'.join(lines[a:b])
        out.append(dict(verse=verse,cue=cue,start=a+1,end=b,sha256=hashlib.sha256(v.encode()).hexdigest()))
    return out

def rational_node(j):
    t=Fraction.from_float(j-c.EPOCH_UT)
    return float((-360*(Fraction(c.NODE,1)*t/c.DAYS+Fraction(3*c.NODE,4)))%360)

def set_node(z,node):
    p=dict(z,tr=dict(z['tr'],MoonNode=circle(node)))
    u=delta(p['moon']-node)
    p.update(beta=arc(jya(c.INCL[1])*jya(u)/c.R),direct_beta=c.INCL[1]*jya(u)/c.R)
    return recontext(p)

def cutoff_anchor(cl):
    z=state(cl,CUT);return circle(z['tr']['MoonNode']-z['rotation'])

def candidate(z,cl,anchor,profile):
    j=z['jd']
    # Transform projected inertial longitude into the SAME internal frame.
    # 1900 anchor comes only from the previously frozen trained overlay.
    node=cl.raw(j)['MoonNode']-cl.rotation if profile=='kali_fixed_node' else anchor+RATE*(j-CUT)
    return set_node(z,node+z['rotation'])

def point(z):
    u=delta(z['moon']-z['tr']['MoonNode'])
    v=z['context']
    return dict(jd=z['jd'],node=z['tr']['MoonNode'],node_projected=circle(z['tr']['MoonNode']-z['rotation']),
        moon=z['moon'],moon_projected=circle(z['moon']-z['rotation']),sun=z['sun'],rotation=z['rotation'],
        u=u,axis=(u+90)%180-90,beta=z['beta'],context=v,s=z['s'],mo=z['mo'],mandocca=z['tr']['MoonApsis'])

def ref_node(sw,j):
    S=sw.calc(j,0);M=sw.calc(j,1);E=sw.calc(j,14,True);N=sw.calc(j,10)
    emb=[a+b/(1+81.30056907419062) for a,b in zip(E,M)]
    p=unit(cross(emb[:3],emb[3:]));x=unit(sub((1,0,0),mul(p,p[0])));y=cross(p,x)
    lm=unit(cross(M[:3],M[3:]));n=unit(cross(p,lm))
    lon=lambda v:circle(m.degrees(m.atan2(dot(v,y),dot(v,x))))
    sun,moon,mean,node=map(lon,(S[:3],M[:3],N[:3],n))
    return dict(jd=j,sun=sun,moon=moon,mean=mean,node=node,mean_rel=delta(mean-sun),node_rel=delta(node-sun),
        u_mean=delta(moon-mean),u=delta(moon-node),beta=m.degrees(m.asin(clamp(dot(unit(M[:3]),p)))),
        inclination=m.degrees(m.acos(clamp(dot(p,lm)))))

def site_state(z,solar,site):
    # Independent extension of Ujjain evaluator to the reported location;
    # same Earth sphere, same source mean-Sun clock and native radii.
    v,theta=zenith(z,site['lat'],site['east']);o=mul(v,RE)
    S=mul(vec(z['sun']),z['s']);M=mul(vec(z['moon'],z['beta']),z['mo'])
    st=sub(S,o);mt=sub(M,o)
    sa=m.degrees(m.asin(clamp(dot(unit(st),v))));ma=m.degrees(m.asin(clamp(dot(unit(mt),v))))
    g=solar_discs(st,mt) if solar else local_state(z,False,'mean')
    if not solar:g={k:v for k,v in g.items() if k in ('gaps','axis_x','axis_offset','apex','signed_umbra_radius')}
    local_lon=circle(m.degrees(m.atan2(mt[1],mt[0])))
    return dict(g,source=z,altitude=sa if solar else ma,sun_alt=sa,moon_alt=ma,theta=theta,
        geocentric_node_argument=delta(z['moon']-z['tr']['MoonNode']),
        sightline_node_argument=delta(local_lon-z['tr']['MoonNode']),lunar_parallax_min=60*angle(M,mt),
        solar_parallax_min=60*angle(S,st),observer=site['locality'])

def reference_site(sw,site):
    r=ReferenceSite(sw)
    r.geo=(ct.c_double*3)(site['east'],site['lat'],site.get('elevation_m',0))
    sw.lib.swe_set_topo(*r.geo)
    return r

def minutes(jdtext,t):return (calendar_jd(jdtext)-t)*1440

def gap_beta(z,edge,b,solar=False,site=None):
    p=dict(z,beta=b)
    return (site_state(p,solar,site) if solar else global_geometry(p,False,'mean'))['gaps'][edge]

def inverse_contact(z,edge,solar=False,site=None):
    # For lunar outer/inner, monotone in |beta| near conjunction/opposition.
    # Solar site: signed latitude and parallax; search both sides of the
    # minimum, retaining *all* roots within the frozen inclination.
    B=c.INCL[1];g=lambda b:gap_beta(z,edge,b,solar,site)
    if solar:
        from gola import minimum
        x=minimum(g,-B,B);grid=sorted(set([-B,0.,B,x]+[-B+i*B/48 for i in range(97)]))
    else:grid=[0.,B]
    roots=[];vals=[g(b) for b in grid]
    for a,b,ga,gb in zip(grid,grid[1:],vals,vals[1:]):
        if ga==0:roots.append(a)
        if ga*gb<0:roots.append(root(g,a,b))
        if gb==0:roots.append(b)
    if not solar:roots=sorted(set(roots+[-x for x in roots]))
    options=[]
    for beta in roots:
        # Inverse of frozen root jyā and direct Someśvara IV.48.
        for rule,y in [('inverse_jya',c.R*jya(beta)/jya(B)),('direct_jya',c.R*beta/B)]:
            if abs(y)>c.R+1e-8:continue
            u=arc(max(-c.R,min(c.R,y)))
            for w in [u,180-u]:
                Om=circle(z['moon']-w);offset=delta(Om-z['tr']['MoonNode'])
                options.append(dict(beta=beta,rule=rule,u=delta(w),node=Om,offset_deg=offset,
                    projected_kali_node=circle(Om-z['rotation']-RATE*(z['jd']-c.EPOCH_UT))))
    return dict(roots=roots,options=options,min_gap=min(vals),max_gap=max(vals),feasible_inequality=min(vals)<=0,
        frozen_gap=gap_beta(z,edge,z['beta'],solar,site))

def predict(f,j,solar,log,k,profile,site=None):
    if site is None:
        gg=lru_cache(None)(lambda x:global_geometry(f(x),solar,'mean'))
        g=extrema(gg,j,solar,lambda x:dict(source=point(f(x)),geometry=gg(x)))
        ls=lru_cache(None)(lambda x:local_state(f(x),solar,'mean'))
        loc=local_solution(ls,j,solar)
        log('native_or_control_geometry',k=k,profile=profile,global_result=g,local_result=loc)
        return dict(global_type=g['type'],local_type=loc['type'],minima={n:{k:v[k] for k in ('gap','ut','ingress','egress','duration_min')} for n,v in g['minima'].items()},local=compact(loc))
    loc=local_solution(lru_cache(None)(lambda x:site_state(f(x),solar,site)),j,solar)
    log('observing_site_geometry',k=k,profile=profile,site=site,result=loc)
    return compact(loc)

def rate(f,j,h=.25):
    return delta(f(j+h)-f(j-h))/((j+h)-(j-h))

def run(sw,log):
    d=json.loads(OLD.read_text());t=json.loads(TRACE.read_text());h=frozen()
    assert h==d['frozen'] and sw.files==d['ephe']['files']
    hashes={p.name:hash_file(p) for p in ARTIFACTS};forecast=seal([d['future_daily'],d['future_phases']])
    cl=Clock(t['epoch']['mean_seed'],d['rotation'],dict(d['models'],**t['mean_models']))
    anchor=cutoff_anchor(cl);src=source_ledger()
    sites={k:dict(v,date=DATES[k],elevation_m=0) for k,v in json.loads(SITEFILE.read_text())['sites'].items()}|EXTRA
    log('source_ranges',sources=src,rate=RATE,epoch=c.EPOCH_UT,source_node=rational_node(c.EPOCH_UT),cutoff=jdut(CUT),cutoff_projected_node=anchor)
    # Annual native trace, including exact source node against independent
    # rational arithmetic. Reference values are opened only after sealing.
    annual=[]
    stamp_labels={calendar_jd(f'{y:04d}-01-01T00:00:00'):f'{y:04d}-01-01T00:00:00' for y in range(-3100,2027)}
    stamp_labels.update({c.EPOCH_UT:'Kali zero (frozen JD)',calendar_jd('2026-12-31T00:00:00'):'2026-12-31T00:00:00',CUT:'1900-12-31T00:00:00'})
    stamps=sorted(stamp_labels)
    for j in stamps:
        if j<c.EPOCH_UT:continue
        a=state(cl,j,'native');b=state(cl,j,'swiss_seed');truth=rational_node(j)
        r=dict(jd=j,rational=truth,native=point(a),seed=point(b),raw_residual=delta(a['tr']['MoonNode']-truth))
        annual.append(r);log('native_epoch_trace',**r)
    native=[]
    for k in sorted(r['k'] for r in d['phase_rows']):
        solar=k%2==0;j=phase_root(cl,c.EPOCH_UT+k*H,0 if solar else 180)
        f=lru_cache(None)(lambda x:state(cl,x));z=f(j)
        rec=dict(k=k,jd=j,phase='new' if solar else 'full',source=point(z),profiles={})
        for p in PROFILES:
            ff=lru_cache(None)(lambda x:candidate(f(x),cl,anchor,p))
            rec['profiles'][p]=dict(predict(ff,j,solar,log,k,p),phase=point(ff(j)))
        log('native_phase',**rec);native.append(rec)
        if len(native)%100==0:print('native phases',len(native),flush=True)
    # Site dates are report associations, not eclipse labels/time evidence.
    # Select nearest native phase in the correct parity before reference data.
    for name,v in sites.items():
        solar=name in ('legend','discoverer','neuquen','exmouth');mid=calendar_jd(v['date']+'T12:00:00')
        a=min((r for r in native if (r['phase']=='new')==solar),key=lambda r:abs(r['jd']-mid));assert abs(a['jd']-mid)<1.5
        j=a['jd'];f=lru_cache(None)(lambda x:state(cl,x));A=second(f(j))['A']
        fs={'mean':f,'second_full':lru_cache(None)(lambda x:project(f(x),'second_full',A))}
        fs.update({p:lru_cache(None)(lambda x,p=p:candidate(f(x),cl,anchor,p)) for p in PROFILES})
        v['k']=a['k'];v['jd']=j;v['native']={p:predict(ff,j,solar,log,a['k'],p,v) for p,ff in fs.items()}
    fingerprint=seal([annual,native,sites]);log('predictions_sealed',sha256=fingerprint,phases=len(native),site_count=len(sites),reference_used=False)
    # Reference: unwrap projected mean and osculating node over annual steps.
    # Absolute longitude is in projected J2000 x frame, not tropical longitude.
    drift=[];cum={'mean':0.,'node':0.,'seed':0.};prev=None
    for a in annual:
        j=a['jd'];r=ref_node(sw,j);s0=a['seed']['node_projected']
        if prev:
            for v,x,y in [('mean',r['mean'],prev['reference']['mean']),('node',r['node'],prev['reference']['node']),('seed',s0,prev['seed_projected'])]:
                inc=delta(x-y);assert abs(inc)<45;cum[v]+=inc
        w=dict(jd=j,ut=stamp_labels[j],source_node=a['rational'],seed_projected=s0,reference=r,
            native_unwrapped_deg=RATE*(j-c.EPOCH_UT),cumulative=dict(cum),
            drift_mean_deg=cum['seed']-cum['mean'],drift_osculating_deg=cum['seed']-cum['node'],
            seed_minus_mean=delta(s0-r['mean']),seed_minus_node=delta(s0-r['node']),
            context=a['seed']['context'])
        drift.append(w);prev=w;log('reference_epoch_trace',**w)
    labels={r['k']:r for r in json.loads(PRIOR.read_text())['phase_results']}
    later={r['k']:r for r in json.loads(GATI.read_text())['phase_results']}
    rows=[];cases=[];metrics=defaultdict(list);groups=defaultdict(Counter);controls=[]
    for a in native:
        k=a['k'];r=labels[k];g=later[k];solar=k%2==0;j=a['jd'];jr=calendar_jd(r['reference_ut'])
        f=lru_cache(None)(lambda x:state(cl,x));rr=lru_cache(None)(lambda x:ref_node(sw,x));b=rr(jr)
        z=f(jr);q=point(z);A=second(f(j))['A']
        ps={'mean':q,**{p:point(candidate(z,cl,anchor,p)) for p in PROFILES}}
        for name,p in ps.items():
            p['node_error_mean']=delta(p['node_projected']-b['mean']);p['node_error_osculating']=delta(p['node_projected']-b['node'])
            p['u_error_mean']=delta(p['u']-b['u_mean']);p['u_error_osculating']=delta(p['u']-b['u'])
            p['beta_error']=p['beta']-b['beta']
            nodefun=lambda x:point(f(x) if name=='mean' else candidate(f(x),cl,anchor,name))['node_projected']
            p['projected_rate']=rate(nodefun,jr)
        b['mean_rate']=rate(lambda x:rr(x)['mean'],jr);b['node_rate']=rate(lambda x:rr(x)['node'],jr)
        row=dict(k=k,reference_ut=r['reference_ut'],phase=a['phase'],rtu=r['rtu'],ayana=r['ayana'],
            expected_global=r['expected_global'],expected_local=r['reference_local'],mean_global=r['previous_mean'],mean_local=r['local_types']['mean'],
            later_global=g['global_types']['second_full'],later_local=g['local_types']['second_full'],
            global_types={p:a['profiles'][p]['global_type'] for p in PROFILES},
            local_types={p:a['profiles'][p]['local_type'] for p in PROFILES},native_phase=a['source'],common=ps,reference=b)
        for group in ('all',a['phase'],r['rtu'],r['ayana']):
            for p in ps:
                for key in ('node_error_mean','node_error_osculating','u_error_mean','u_error_osculating','beta_error'):
                    metrics[group+'_'+p+'_'+key].append(ps[p][key])
                for key in ('mean','node'):metrics[group+'_'+p+'_rate_minus_'+key].append(ps[p]['projected_rate']-b[key+'_rate'])
            for p in PROFILES:
                for scope,exp,base in [('global',row['expected_global'],row['mean_global']),('local',row['expected_local'],row['mean_local'])]:
                    v=row[scope+'_types'][p];groups[group][p+'_'+scope+'_match']+=v==exp
                    groups[group][p+'_'+scope+'_recovered']+=v==exp!=base
                    groups[group][p+'_'+scope+'_regression']+=v!=exp==base
        # Reference-only moving node controls on union of original/later
        # global and Ujjain residuals. Mean vs instantaneous node; anchored
        # rate-only in projected frame. Never substitute inclination.
        if any(row[q]!=row[e] for q,e in [('mean_global','expected_global'),('later_global','expected_global'),('mean_local','expected_local'),('later_local','expected_local')]):
            cases.append(row)
            result={}
            for base in ('mean','second_full'):
                for mode in ('ref_mean_node','ref_true_node','ref_true_node_rate_only'):
                    # Work in Sun-relative frame for absolute substitution;
                    # rate-only uses inertial projected change with native anchor.
                    ref0=rr(j)['node'];n0=point(f(j))['node_projected']
                    def cf(x,mode=mode,base=base):
                        zz=f(x);ref=rr(x)
                        node=zz['sun']+ref['mean_rel' if mode=='ref_mean_node' else 'node_rel'] if mode!='ref_true_node_rate_only' else n0+delta(ref['node']-ref0)+zz['rotation']
                        pp=set_node(zz,node)
                        return pp if base=='mean' else project(pp,'second_full',A)
                    result[base+'_'+mode]=predict(lru_cache(None)(cf),j,solar,log,k,base+'_'+mode)
            controls.append(dict(k=k,reference_ut=r['reference_ut'],expected_global=row['expected_global'],expected_local=row['expected_local'],
                mean_global=row['mean_global'],later_global=row['later_global'],mean_local=row['mean_local'],later_local=row['later_local'],
                results={p:{q:v[q] for q in ('global_type','local_type','minima')} for p,v in result.items()}))
        rows.append(row);log('reference_phase_comparison',**row)
    # Real observations: lunar contact/stage evidence, solar totality at
    # documented sites, and penumbral photo. No observed time used in native scan.
    obs=json.loads(OBSFILE.read_text());reports={n:[] for n in sites}
    for r in obs['contacts']+obs['stages']:
        reports[r['source']].append(dict(r,kind='contact' if 'side' in r else 'stage'))
    reports['legend']=[dict(kind='duration',edge='total',seconds=29.5,uncertainty_seconds=1,utc='2005-04-08T21:15:22',note='Measured duration; UT midpoint from published contact context, not independently timed midpoint')]
    reports['discoverer']=[dict(kind='duration',edge='total',seconds=33.,uncertainty_seconds=1,utc='2005-04-08T19:51:35',note='Measured duration; published times and midpoint context')]
    reports['neuquen']=[dict(kind='stage',edge='total',utc='2020-12-14T16:07:58',note='Scientific expedition reports totality and maximum; not independent limb contact')]
    reports['exmouth']=[dict(kind='stage',edge='total',utc='2023-04-20T03:30:05.6',note='Timestamped corona photograph; beads not treated as smooth-limb contact')]
    reports['surabaya']=[dict(kind='penumbral_only',edge='penumbra',utc='2023-05-05T17:22:00',note='Photo explicit UTC; one caption local hour inconsistent; city representative')]
    output=[]
    for name,v in sites.items():
        k=v['k'];solar=name in ('legend','discoverer','neuquen','exmouth');j=v['jd'];f=lru_cache(None)(lambda x:state(cl,x));A=second(f(j))['A']
        rr=reference_site(sw,v);jr=calendar_jd(labels[k]['reference_ut'])
        if solar:
            ref=local_solution(lru_cache(None)(rr.solar),jr,True,False);ref['official_local']=rr.local_api(jr,True)
        else:ref=rr.lunar(jr)
        evidence=[]
        for r in reports[name]:
            tt=calendar_jd(r['utc']);z=f(tt);zz=project(z,'second_full',A);refp=ref_node(sw,tt)
            q=dict(r,native_state=point(z),later_state=point(zz),reference_node=refp,
                native=site_state(z,solar,v),later=site_state(zz,solar,v),swiss_altitude=rr.body(tt,0 if solar else 1)[1],
                swiss_how=rr.how(tt,solar))
            if r['kind'] in ('contact','stage','penumbral_only'):
                edge=r['edge']
                if edge!='penumbra':
                    q['inverse']=inverse_contact(z,edge,solar,v)
                    if r['kind']=='contact':
                        # ±60s is sensitivity, not measured clock uncertainty.
                        q['inverse_sensitivity']=[inverse_contact(f(tt+i/1440),edge,solar,v) for i in (-1,1)]
                if r['kind']=='contact':
                    q['timing_errors_min']={}
                    for p,l in v['native'].items():
                        a=l['contacts'].get(edge,[]);q['timing_errors_min'][p]=minutes(a[0 if r['side']=='first' else -1][r['side']],tt) if a else None
                    a=ref['contacts'].get(edge,[]);q['timing_errors_min']['swiss']=minutes(a[0 if r['side']=='first' else -1][r['side']],tt) if a else None
            evidence.append(q);log('observation_comparison',site=name,evidence=q)
        output.append(dict(site=name,location={k:x for k,x in v.items() if k not in ('native',)},native=v['native'],reference=compact(ref),evidence=evidence))
    lookup={r['k']:r for r in rows};ctrs=Counter()
    for r in rows:
        for n in (6,12,24):
            b=lookup.get(r['k']+2*n)
            if b:
                o=r['ayana']!=b['ayana'];ctrs[n,o]+=1;log('season_transfer',lunations=n,opposite_ayana=o,first=r,second=b)
    # Store annual drift anchors and every annual record (lightweight).
    summary=dict(phase_count=len(rows),annual_count=len(annual),site_count=len(output),native_seal=fingerprint,
        rate_deg_day=RATE,period_days=c.DAYS/c.NODE,source_epoch_node=rational_node(c.EPOCH_UT),mean_seed_projected=annual[0]['seed']['node_projected'],
        cutoff_projected_node=anchor,max_rational_closure_deg=max(abs(a['raw_residual']) for a in annual),
        drift_end=drift[-1],groups={k:dict(v) for k,v in groups.items()},metrics={k:error_metrics(v) for k,v in metrics.items()},
        season_transfers=[dict(lunations=n,opposite_ayana=o,count=v) for (n,o),v in sorted(ctrs.items())],
        frozen_artifacts=hashes,forecast_sha256=forecast,constants_changed=False,baseline_changed=False,forecast_changed=False,future_reference_rows_used=0)
    assert len(rows)==668 and frozen()==h and all(hash_file(p)==hashes[p.name] for p in ARTIFACTS)
    log('decision',**summary)
    return dict(sources=src,summary=summary,annual=[{k:v for k,v in a.items() if k!='context'} for a in drift],phase_results=rows,cases=cases,reference_controls=controls,observations=output)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    with investigation('swiss_pata_epoch',question='Kali pāta epoch, frozen revolution, true moon-node angle, documented observer sites',units='UT JD; degrees; yojanas; minutes',backend='frozen profiles + reference-only Swiss comparisons') as log:
        out=run(Swiss(a.lib,a.ephe),log);Path(a.out).write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
