"""Post-seal review of observed node inverse, no new initial state or fit."""
import argparse,ctypes as ct,itertools,json,math as m
from pathlib import Path
from aryabhatiya import delta,circle,calendar_jd,arc,jya
from gola import minimum
import canon as c
from diagnostics import investigation
from swiss_full_scale import Swiss,Clock,seal
from swiss_pata_epoch_audit import OLD,TRACE,RE,RS,RM,ref_node,site_state,rate,point,inverse_contact,state,second,project,reference_site
from swiss_ujjain_audit import cross,unit,sub,mul,dot

def actual_sightline(sw,j,site):
    reference_site(sw,site)
    M=sw.calc(j,1);E=sw.calc(j,14,True)
    emb=[a+b/(1+81.30056907419062) for a,b in zip(E,M)]
    p=unit(cross(emb[:3],emb[3:]));x=unit(sub((1,0,0),mul(p,p[0])));y=cross(p,x)
    zz=ct.c_double*6;out=zz();err=ct.create_string_buffer(512)
    flags=sw.FLAGS|32768
    ret=sw.lib.swe_calc_ut(j,1,flags,out,err)
    if ret<0 or ret&7!=2:raise RuntimeError((j,ret,err.value.decode()))
    lon=m.degrees(m.atan2(dot(out[:3],y),dot(out[:3],x)));q=ref_node(sw,j)
    return dict(geocentric_node_argument=q['u'],sightline_node_argument=delta(lon-q['node']),
        sightline_shift=delta(lon-q['moon']),note='Geometric topocentric vector in same projected J2000 axes; not a changed physical lunar node')

def min_span(sets):
    if any(not s for s in sets):return None
    # Enumerate discrete observational branches, not fit a correction.
    best=None
    for p in itertools.product(*sets):
        v=sorted(x%360 for x in p)
        span=360-max((b-a for a,b in zip(v,v[1:]+[v[0]+360])))
        if best is None or span<best:best=span
    return best

def review(d,sw,log):
    old=json.loads(OLD.read_text());t=json.loads(TRACE.read_text())
    cl=Clock(t['epoch']['mean_seed'],old['rotation'],dict(old['models'],**t['mean_models']))
    observations=d['observations'];f=lambda j:state(cl,j)
    for s in observations:
        site=s['location'];solar=site['date'] in ('2005-04-08','2020-12-14','2023-04-20')
        for e in s['evidence']:
            tt=calendar_jd(e['utc']);e['swiss_sightline']=actual_sightline(sw,tt,site)
            if e['kind']=='penumbral_only':
                e['outer_inverse']=inverse_contact(f(tt),'outer')
            if solar and e['edge']=='total':
                # Even an arbitrary signed first-latitude choice cannot make
                # totality at this reported instant if the minimum gap stays
                # positive. For the later transfer use its actual beta ratio.
                # No new node is selected or propagated.
                z0=f(tt);A0=second(f(site['jd']))['A'];z2=project(z0,'second_full',A0)
                e['solar_node_feasibility']={}
                for profile,z1,B in [('mean',z0,c.INCL[1]),('second_full',z2,c.INCL[1]*z2['dvitiyasphuta']['ratio'])]:
                    g=lambda beta:site_state(dict(z1,beta=beta),True,site)['gaps']['total']
                    x=minimum(g,-B,B);values=[(g(beta),beta) for beta in (-B,x,B)]
                    gap,beta=min(values)
                    e['solar_node_feasibility'][profile]=dict(minimum_gap_deg=gap,latitude_at_minimum_deg=beta,
                        attainable=gap<=0,latitude_bound_deg=B,
                        note='Conditional at reported time/context and fixed native clock, longitude and radii; no epoch correction selected')
            if e['kind']=='duration':
                def duration(x):
                    a=x['visible_contacts'].get('total',[])
                    return 60*sum(v['duration_min'] for v in a)
                e['paired_totality_seconds']={p:duration(v) for p,v in s['native'].items()}
                e['paired_totality_seconds']['swiss_geometric_smooth_disc']=duration(s['reference'])
                # Swiss local API uses official smooth-limb contact conventions;
                # rounded UT output can differ by up to about a second.
                api=s['reference'].get('official_local')
                if api and api['contacts'][2] and api['contacts'][3]:
                    e['paired_totality_seconds']['swiss_api_rounded']=86400*(calendar_jd(api['contacts'][3])-calendar_jd(api['contacts'][2]))
            log('observed_sightline_review',site=s['site'],evidence=e)
    h=next(s for s in observations if s['site']=='hays')
    ev=[e for e in h['evidence'] if e['kind']=='contact'];assert len(ev)==4
    sets=[[q['projected_kali_node'] for q in e['inverse']['options'] if q['rule']=='inverse_jya'] for e in ev]
    direct=[[q['projected_kali_node'] for q in e['inverse']['options'] if q['rule']=='direct_jya'] for e in ev]
    span=min_span(sets);span_direct=min_span(direct)
    outer=sorted(calendar_jd(e['utc']) for e in ev if e['edge']=='outer')
    inner=sorted(calendar_jd(e['utc']) for e in ev if e['edge']=='inner')
    mid=sum(inner)/2
    # Someśvara IV.48 works with separately observed halves about the eclipse
    # middle; this midpoint is inferred from the inner contacts, not observed.
    j=h['location']['jd'];A=second(f(j))['A']
    inv=[]
    for name,ff in [('mean',f),('second_full',lambda t:project(f(t),'second_full',A))]:
        z=ff(mid);v=rate(lambda t:delta(ff(t)['moon']-ff(t)['sun']),mid,0.5/1440)
        shadow=RE-(RS-RE)*z['mo']/z['s'];s=c.R*(shadow+RM)/z['mo']
        for a in outer:
            travel=abs(a-mid)*abs(v)*60;rad=s*s-travel*travel
            beta=m.sqrt(rad) if rad>=0 else None
            y=c.R*beta/(60*c.INCL[1]) if beta is not None else None
            inv.append(dict(profile=name,half='ingress' if a<mid else 'egress',half_duration_min=abs(a-mid)*1440,
                relative_rate_deg_day=v,sum_radii_arcmin=s,travel_arcmin=travel,radicand=rad,
                inferred_beta_abs_arcmin=beta,quadrant_arc_deg=arc(y) if y is not None and y<=c.R else None))
    pair=dict(observation='Hays four reported limb contacts; inner midpoint only conditional',per_contact_root_counts=[len(v) for v in sets],
        minimal_branch_span_deg=span,minimum_direct_branch_span_deg=span_direct,
        pair_available=False,pair_reason='Other lunar evidence consists of stage/crater/photo constraints, not a second pair of full observed limb durations with signed latitude and observed eclipse middle.',
        halves=inv)
    # Targeted controls, not global scores: preserve both original residual
    # and later residual sets and identify any regressed baseline case.
    cases=d['reference_controls'];stats={}
    for p in cases[0]['results']:
        base='later' if p.startswith('second_full_') else 'mean'
        stats[p]={scope:dict(n=sum(r[base+'_'+scope]!=r['expected_'+scope] for r in cases),
            recovered=sum(r[base+'_'+scope]!=r['expected_'+scope] and r['results'][p][scope+'_type']==r['expected_'+scope] for r in cases),
            regressions=sum(r[base+'_'+scope]==r['expected_'+scope] and r['results'][p][scope+'_type']!=r['expected_'+scope] for r in cases)) for scope in ('global','local')}
    d['summary'].update(observation_inverse=pair,reference_control_targets=len(cases),reference_control_stats=stats,
        observation_stage_count=sum(len(s['evidence']) for s in observations))
    log('observation_inverse_decision',**pair);log('control_stats',stats=stats)
    return d

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--ephe',required=True);p.add_argument('--data',required=True);a=p.parse_args();path=Path(a.data)
    with investigation('swiss_pata_review',question='Observed Moon-node inverse ambiguity and paired local contacts',units='degrees, minutes, seconds; signed geometric frames') as log:
        d=review(json.loads(path.read_text()),Swiss(a.lib,a.ephe),log)
        path.write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
