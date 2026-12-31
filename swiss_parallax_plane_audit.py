"""IV.3, IV.34/38, IV.41–42: orbital plane and signed parallax controls.
Unchanged physical radii, epoch, distance, clock models and frozen forecasts.
"""
import argparse,base64,gzip,hashlib,json,math as m,re
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import canon as c
from aryabhatiya import arc,jya,circle,delta,calendar_jd
from gola import root
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,BASE,H,frozen,hash_file,seal,jdut
from swiss_eclipse_trace import phase_root,extrema,PROFILE,RE,RS,RM
from swiss_ujjain_audit import (state,global_geometry,local_state,local_solution,compact,
    source_ranges,relative_reference,SITE,zenith,vec,dot,norm,mul,sub)
from first_sphuta_audit import plane_coords,plane_residual
from lunar_seasonal_audit import context
from kali_drift_forecast import error_metrics
from swiss_karna_apex_audit import OLD,TRACE,PRIOR
LAST=BASE/'validation/swiss_karna_apex.json'
PLANES=('ecliptic_plane','orbit_plane')
LOCAL=PLANES+('lambana_only','literal_bimba')
SOURCE='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'

def sources():
    h=(BASE/'index.html').read_text()
    d=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',h)[1])))
    lines='\n'.join(v[1] for v in d.values()).splitlines()
    assert len(lines)==7296
    results=source_ranges()
    for verse,a,b,cue in [('IV.34 proportions',6922,6933,'sphuṭayojanakarṇaḥ bhāgahāraḥ'),
        ('IV.34 avanati',6934,6947,'avanativikṣepayoḥ'),
        ('IV.38',6997,7006,'lambanaghaṭikāḥ'),('IV.35–36',6965,6986,'na madhyāhnārdharātrayoḥ'),
        ('III.25',5923,5924,'sphuṭabhuktyantaraliptābhiḥ')]:
        s='\n'.join(lines[a-1:b]);assert cue in ' '.join(s.split()),(verse,s)
        results.append(dict(verse=verse,start=a,end=b,cue=cue,sha256=hashlib.sha256(s.encode()).hexdigest()))
    return results

def plane(z,p):
    r=dict(z);orig=r['moon'];n=r['tr']['MoonNode']
    lon,b=plane_coords(orig,n,'ecliptic' if p=='ecliptic_plane' else 'orbit')
    r.update(moon=lon,beta=b,projection_deg=delta(lon-orig),
             original_plane_residual=plane_residual(orig,z['beta'],n),
             plane_residual=plane_residual(lon,b,n))
    r['context']=context(dict(sun=r['sun'],moon=lon,sun_mean=r['tr']['Sun'],moon_mean=r['tr']['Moon'],
                            pata=n,mandocca=r['tr']['MoonApsis']))
    return r

def signed_parallax(z,method):
    """Commentarial proportions using tangent components; keep exact
    topocentric bimba in lambana_only to isolate centre correction.
    literal_bimba instead uses own geocentric sphuta yojana karna.
    No physical radius is changed."""
    ex=local_state(z,True,'mean');v,_=zenith(z)
    x=60*delta(z['moon']-z['sun']);y=60*z['beta']
    parts={}
    for name,lon,beta,distance,rad in [('Sun',z['sun'],0,z['s'],RS),('Moon',z['moon'],z['beta'],z['mo'],RM)]:
        l,b=map(m.radians,(lon,beta))
        E=(-m.sin(l),m.cos(l),0)
        N=(-m.cos(l)*m.sin(b),-m.sin(l)*m.sin(b),m.cos(b))
        # Signs: apparent direction shifts opposite observer tangent component.
        east=dot(v,E);north=dot(v,N)
        parts[name]=dict(drg_gati_jya=c.R*east,drg_ksepa_jya=c.R*north,
            lambana_arcmin=c.R*RE/distance*east,nati_arcmin=c.R*RE/distance*north,
            physical_radius_yoj=rad,apparent_linear_radius_arcmin=c.R*rad/distance,
            exact_geocentric_radius_arcmin=60*m.degrees(m.asin(rad/distance)))
    dl=parts['Moon']['lambana_arcmin']-parts['Sun']['lambana_arcmin']
    dn=parts['Moon']['nati_arcmin']-parts['Sun']['nati_arcmin']
    sep=m.hypot(x-dl,y-dn)
    a=60*ex['sun_radius_deg'];b=60*ex['moon_radius_deg']
    if method=='literal_bimba':
        a=parts['Sun']['apparent_linear_radius_arcmin'];b=parts['Moon']['apparent_linear_radius_arcmin']
    return dict(ex,parallax_mode=method,longitude_arcmin=x,latitude_arcmin=y,
                relative_lambana_arcmin=dl,relative_nati_arcmin=dn,
                corrected_longitude_arcmin=x-dl,corrected_latitude_arcmin=y-dn,
                parts=parts,corrected_separation_arcmin=sep,
                effective_outer_arcmin=a+b,effective_inner_arcmin=abs(a-b),
                chosen_sun_radius_arcmin=a,chosen_moon_radius_arcmin=b,
                gaps=dict(outer=(sep-a-b)/60,total=(sep+a-b)/60,annular=(sep+b-a)/60))

def rates(f,j):
    # One-minute central derivative; finite differences of existing state,
    # not a new gati rule. Daily motion independently retained.
    z=f(j);h=1/1440;lo,hi=f(j-h),f(j+h)
    lm,lp=f(j-.5),f(j+.5)
    rel=lambda a:delta(a['moon']-a['sun'])
    return dict(relative_deg_day=delta(rel(hi)-rel(lo))/(2*h),
        latitude_deg_day=(hi['beta']-lo['beta'])/(2*h),relative_daily_deg=delta(rel(lp)-rel(lm)),
        source_phase_deg=rel(z),beta_deg=z['beta'])

def run(swiss,log):
    d=json.loads(OLD.read_text());t=json.loads(TRACE.read_text())
    hashes=frozen();assert hashes==d['frozen'] and swiss.files==d['ephe']['files']
    artifacts={p.name:hash_file(p) for p in (OLD,TRACE,PRIOR,LAST)}
    forecast=seal([d['future_daily'],d['future_phases']]);src=sources()
    log('source_ranges',sources=src,site=SITE,source=SOURCE)
    cl=Clock(t['epoch']['mean_seed'],d['rotation'],dict(d['models'],**t['mean_models']))
    ks=sorted(r['k'] for r in d['phase_rows']);assert len(ks)==668
    native=[]
    for k in ks:
        solar=k%2==0;target=0 if solar else 180;center=c.EPOCH_UT+k*H
        st=lru_cache(None)(lambda x:state(cl,x));jt=phase_root(cl,center,target)
        rec=dict(k=k,jd=jt,phase='new' if solar else 'full',state=st(jt),gati=rates(st,jt),profiles={})
        for p in PLANES:
            f=lru_cache(None)(lambda x:plane(st(x),p))
            j=jt if p=='ecliptic_plane' else root(lambda x:delta(f(x)['moon']-f(x)['sun']-target),jt-.1,jt+.1)
            gg=lru_cache(None)(lambda x:global_geometry(f(x),solar,'mean'))
            g=extrema(gg,j,solar,lambda x:dict(state=f(x),geometry=gg(x)))
            ls=lru_cache(None)(lambda x:local_state(f(x),solar,'mean'))
            loc=local_solution(ls,j,solar)
            log('native_plane_phase',k=k,profile=p,phase=jdut(j),state=f(j),gati=rates(f,j),global_result=g,local_result=loc)
            rec['profiles'][p]=dict(shift_min=(j-jt)*1440,global_type=g['type'],
                global_minima={n:{x:v[x] for x in ('gap','ut','ingress','egress','duration_min')} for n,v in g['minima'].items()},
                local=compact(loc),plane_residual=f(j)['plane_residual'],original_plane_residual=f(j)['original_plane_residual'])
        if solar:
            for p in LOCAL[2:]:
                ls=lru_cache(None)(lambda x:signed_parallax(st(x),p))
                loc=local_solution(ls,jt,True)
                log('native_parallax_phase',k=k,profile=p,phase=jdut(jt),state=ls(jt),result=loc)
                rec['profiles'][p]=dict(local=compact(loc),phase_bimba={n:ls(jt)[n] for n in
                    ('parts','chosen_sun_radius_arcmin','chosen_moon_radius_arcmin','relative_lambana_arcmin','relative_nati_arcmin')})
        else:
            # Local solar correction is inapplicable to a physical lunar shadow.
            log('solar_parallax_not_applicable',k=k,reason='physical lunar umbra; prior unchanged local lunar visibility')
        log('native_phase_gati',k=k,phase=jdut(jt),state=st(jt),gati=rec['gati'])
        native.append(rec)
        if len(native)%100==0:log('progress',completed=len(native))
    native_seal=seal(native);log('predictions_sealed',sha256=native_seal,n=len(native),reference_used=False)
    prior=json.loads(PRIOR.read_text());refrows={r['k']:r for r in prior['phase_results']}
    rows=[];cases=[];totals=defaultdict(Counter);metrics=defaultdict(list);timing=defaultdict(list)
    for a in native:
        r=refrows[a['k']];solar=a['phase']=='new';gexp=r['expected_global'];lexp=r['reference_local']
        ptypes={p:a['profiles'][p]['global_type'] for p in PLANES}
        ltypes={p:a['profiles'][p]['local']['type'] if p in a['profiles'] else r['local_types']['mean'] for p in LOCAL}
        j=calendar_jd(r['reference_ut']);z=state(cl,j);rf=relative_reference(swiss,j);h=1/1440
        rl,rh=relative_reference(swiss,j-h),relative_reference(swiss,j+h)
        ref_rate=delta(rh['el']-rl['el'])/(2*h);ref_brate=(rh['beta']-rl['beta'])/(2*h)
        rate=rates(lambda x:state(cl,x),j)
        phase_error=(a['jd']-j)*1440;common_el_error=delta(rate['source_phase_deg']-rf['el'])
        # Mean value theorem: source elapsed phase arc / elapsed time.
        # The apparent clock is not adjusted; this is diagnostic only.
        implied_dt=-common_el_error/ref_rate*1440
        row=dict(k=a['k'],phase=a['phase'],reference_ut=r['reference_ut'],rtu=r['rtu'],ayana=r['ayana'],
            expected_global=gexp,reference_local=lexp,mean_global=r['previous_mean'],mean_local=r['local_types']['mean'],
            global_types=ptypes,local_types=ltypes,phase_shifts_min={p:a['profiles'][p]['shift_min'] for p in PLANES},
            gati=dict(source=rate,reference_relative_deg_day=ref_rate,reference_latitude_deg_day=ref_brate,
                phase_error_min=phase_error,common_relative_error_deg=common_el_error,
                equivalent_phase_time_min=implied_dt,latitude_error_deg=z['beta']-rf['beta'],
                source_beta=z['beta'],reference_beta=rf['beta']))
        for group in ('all',a['phase'],r['rtu'],r['ayana']):
            for key,typ,exp,base in [('global',ptypes,gexp,r['previous_mean']),('local',ltypes,lexp,r['local_types']['mean'])]:
                for p,v in typ.items():
                    outcome='match' if v==exp else 'miss' if v=='none' else 'false_positive' if exp=='none' else 'type_mismatch'
                    totals[group][p+'_'+key+'_'+outcome]+=1
                    totals[group][p+'_'+key+'_recovered']+=base!=exp and v==exp
                    totals[group][p+'_'+key+'_regression']+=base==exp and v!=exp
            for n,v in [('phase_error_min',phase_error),('relative_gati_deg_day',rate['relative_deg_day']-ref_rate),
                        ('latitude_gati_deg_day',rate['latitude_deg_day']-ref_brate),('latitude_deg',z['beta']-rf['beta'])]:
                timing[group+'_'+n].append(v)
        if r.get('reference_site'):
            for p in LOCAL:
                loc=a['profiles'][p]['local'] if p in a['profiles'] else r.get('local',{}).get('mean',{})
                if lexp=='none' or ltypes[p]=='none':continue
                ref=r['reference_site'];x=ref['visible_contacts'].get('outer',[]);y=loc.get('visible_contacts',{}).get('outer',[])
                if x and y:
                    ea=[]
                    for edge,i in [('first',0),('last',-1)]:
                        v=(calendar_jd(y[i][edge])-calendar_jd(x[i][edge]))*1440
                        ea.append(v);metrics[p+'_'+a['phase']+'_'+edge].append(v)
                    metrics[p+'_'+a['phase']+'_midpoint'].append(sum(ea)/2)
                    metrics[p+'_'+a['phase']+'_duration'].append(sum(q['duration_min'] for q in y)-sum(q['duration_min'] for q in x))
        if gexp!=r['previous_mean'] or lexp!=r['local_types']['mean']:
            row['common_clock']=dict(source=z,reference=rf)
            row['native_plane_margins']={p:a['profiles'][p]['global_minima'] for p in PLANES}
            if solar:row['phase_bimba']={p:a['profiles'][p]['phase_bimba'] for p in LOCAL[2:]}
            cases.append(row)
        log('reference_comparison',**row);rows.append(row)
    lookup={r['k']:r for r in rows};cnt=Counter()
    for r in rows:
        for n in (6,12,24):
            b=lookup.get(r['k']+2*n)
            if b:
                opp=r['ayana']!=b['ayana'];cnt[n,opp]+=1
                log('season_transfer',lunations=n,opposite_ayana=opp,first=r,second=b)
    summary=dict(phase_count=len(rows),original_global_residuals=sum(r['mean_global']!=r['expected_global'] for r in rows),
        original_local_residuals=sum(r['mean_local']!=r['reference_local'] for r in rows),case_union=len(cases),
        groups={k:dict(v) for k,v in totals.items()},gati_metrics={k:error_metrics(v) for k,v in timing.items()},
        paired_visible_contacts={k:error_metrics(v) for k,v in metrics.items()},
        season_transfers=[dict(lunations=n,opposite_ayana=o,count=v) for (n,o),v in sorted(cnt.items())],
        max_plane_residual=max(abs(a['profiles'][p]['plane_residual']) for a in native for p in PLANES),
        max_old_plane_residual=max(abs(a['profiles'][p]['original_plane_residual']) for a in native for p in PLANES),
        max_phase_shift_min={p:max(abs(r['phase_shifts_min'][p]) for r in rows) for p in PLANES},
        native_seal=native_seal,frozen_artifacts=artifacts,forecast_sha256=forecast,
        baseline_changed=False,constants_changed=False,forecast_changed=False,future_reference_rows_used=0)
    assert frozen()==hashes and all(hash_file(p)==artifacts[p.name] for p in (OLD,TRACE,PRIOR,LAST))
    log('decision',**summary)
    return dict(site=SITE,sources=src,summary=summary,phase_results=rows,cases=cases,definitions=dict(
        ecliptic_plane='exact fixed inclined plane, input true longitude already ecliptic; geometric control',
        orbit_plane='rotate orbital longitude once; numerical alternative, not authorized by later Nīlakaṇṭha reading',
        lambana_only='separate tangent components and plane chord, retain exact topocentric angular radius and horizon',
        literal_bimba='same signed tangent components, linear geocentric own-karṇa angular bimba; radius sums and differences',
        rates='one-minute central derivative of unchanged relative longitude and latitude, plus daily motion; reference only after predictive seal',
        local_scope='lambana profiles change only solar circumstances; lunar local classes and contacts unchanged from prior mean',
        no_global_parallax_change='observer-specific correction not applied globally; global plane profiles only'))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    with investigation('swiss_parallax_plane',site=SITE,question='IV.3 inclined plane, Someśvara signed lambana/avanati, bimba readings and gati',
        units='UT JD, arcminutes, degrees/day, native yojanas',backend='frozen mean-profile candidate + Swiss comparator only') as log:
        out=run(Swiss(a.lib,a.ephe),log)
        Path(a.out).write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
