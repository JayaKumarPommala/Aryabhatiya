"""Date-dependent apakrama frame check of the completed four-case audit.

Original ecliptic trajectories, ratios, epoch and constants are frozen.
VCW tilt is only a downstream common-coordinate rotation. Mixed-tilt
Sun/Moon frames are a deliberately invalid negative control.
"""
import hashlib,json
from functools import lru_cache
from math import sqrt
import canon as c
from diagnostics import investigation
from obliquity_audit import source_boundary,xyz,rot,dot,cross,norm,lonlat,vcw
from lunar_focus_audit import frozen as prior_frozen,EDGES,ROOT,day,ut
from lunar_manuscript_audit import WitnessClock,run_phase
from kali_state_audit import Clock,source_counts
from lunar_seasonal_audit import context,SEASONS
from eclipse_pipeline_audit import signed_cone,edge_result,cls
from evection_audit import at
from intersection_audit import RE,RM,RS
from tithi_clock_audit import fingerprint

def frozen():
    h=prior_frozen()
    for p in ('obliquity_audit.py','lunar_focus_audit.py'):
        h[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return h

def rotated(n,A,eps_sun,eps_moon):
    v=at(n,False,'full',A)
    s=rot(xyz(n['sun'],0),eps_sun);m=rot(xyz(v['moon_longitude'],v['beta_deg']),eps_moon)
    S,M=v['sun_distance'],v['moon_distance']
    x=-M*dot(s,m);h=M*norm(cross(s,m))
    def g(q):return h*sqrt(1-q*q)+q*x-RE-RM
    p,u=g(-(RS+RE)/S),g((RS-RE)/S)
    return dict(penumbra=p,outer=u,inner=u+2*RM,
                sun_declination_deg=lonlat(s)[1],moon_declination_deg=lonlat(m)[1])

def native(log):
    counts,source=source_boundary();h=frozen();base=Clock(counts);cl=WitnessClock(counts,'baseline')
    log('source_boundary',**source)
    lo,hi=day('2021-01-01'),day('2027-01-01');rows=[]
    for k in range(int(lo/float(base.H))-3,int(hi/float(base.H))+4):
        if k%2==0:continue
        t,_=base.phase(k,'direct')
        if not lo<=t<hi:continue
        r=run_phase(cl,k,log);A=r['phase_amplitude'];points=[]
        ts={r['day'],*(e[v] for e in r['edges'].values() for v in ('day','first','last') if v in e)}
        for t in sorted(ts):
            n=cl.state(t,'direct');s=signed_cone(n,A);g=rotated(n,A,24,24);z=rotated(n,A,0,0)
            err=max(abs(s[e]-g[e]) for e in EDGES);zero=max(abs(s[e]-z[e]) for e in EDGES)
            assert max(err,zero)<1e-8
            point=dict(day=t,**context(n),beta_deg=s['beta'],shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*s['M']/s['S'],
                native_sun_karna=s['S'],native_moon_karna=s['M'],margin={e:s[e] for e in EDGES},
                error_24=err,error_zero=zero)
            points.append(point);log('native_checkpoint',k=k,**point)
        r.update(rtu=context(cl.state(r['day'],'direct'))['rtu'],ayana=context(cl.state(r['day'],'direct'))['ayana'],points=points)
        rows.append(r)
    assert len(rows)==74 and h==frozen()
    return dict(source=source,rows=rows,frozen_sha256=h)

def compare(p,log):
    focus=json.loads((ROOT/'validation/lunar_focus.json').read_text())
    expected={r['k']:r['expected'] for r in focus['rows']}
    historical={r['k']:r['native'] for r in focus['rows']}
    cl=WitnessClock(source_counts(),'baseline');rows=[]
    for r in p['rows']:
        k,t,A=r['k'],r['day'],r['phase_amplitude']
        assert historical[k]==r['kind']
        def eps(d):return vcw(2000+(d+c.EPOCH_UT-2451545)/365.25)
        @lru_cache(None)
        def g(d,mixed=False):
            e=eps(d);return rotated(cl.state(d,'direct'),A,24 if mixed else e,e)
        profiles={}
        for name,mixed in [('common_vcw',False),('invalid_mixed',True)]:
            edges={e:edge_result(lambda d:g(d,mixed)[e],t) for e in EDGES}
            profiles[name]=dict(kind=cls(edges),edges=edges)
        changes=[];gaps=[]
        for e,z in r['edges'].items():
            q=profiles['common_vcw']['edges'][e]
            assert ('first' in q)==('first' in z)
            gaps.append(abs(q['gap']-z['gap']))
            for key in ('first','last'):
                if key in q:changes.append(abs(q[key]-z[key])*86400)
        assert max(gaps)<1e-8 and max(changes,default=0)<.001
        n=cl.state(t,'direct');v=rotated(n,A,24,24);w=g(t)
        q=dict(k=k,date=r['ut'][:10],expected=expected[k],native=r['kind'],rtu=r['rtu'],ayana=r['ayana'],
            eps_deg=eps(t),declination_delta_sun_arcmin=60*(w['sun_declination_deg']-v['sun_declination_deg']),
            declination_delta_moon_arcmin=60*(w['moon_declination_deg']-v['moon_declination_deg']),
            native_edges=r['edges'],profiles=profiles,max_common_gap_delta_yojana=max(gaps),
            max_common_contact_delta_sec=max(changes,default=0))
        assert profiles['common_vcw']['kind']==r['kind']
        rows.append(q);log('reference_frame_check',**q)
    cases=[r for r in rows if r['native']!=r['expected']]
    scans={}
    for n in ('common_vcw','invalid_mixed'):
        scans[n]=dict(matches=sum(r['profiles'][n]['kind']==r['expected'] for r in rows),
            changed=sum(r['profiles'][n]['kind']!=r['native'] for r in rows),
            repaired=[r['date'] for r in cases if r['profiles'][n]['kind']==r['expected']],
            regressions=[r['date'] for r in rows if r['native']==r['expected'] and r['profiles'][n]['kind']!=r['expected']])
    groups={}
    for g in (*SEASONS,'Uttarāyaṇa','Dakṣiṇāyana'):
        a=[r for r in rows if g in (r['rtu'],r['ayana'])]
        groups[g]=dict(count=len(a),native_matches=sum(r['native']==r['expected'] for r in a),
            common_matches=sum(r['profiles']['common_vcw']['kind']==r['expected'] for r in a))
    by={r['k']:r for r in rows};transfers=[]
    for r in rows:
        for lun in (6,12,24):
            if r['k']+2*lun in by:
                q=by[r['k']+2*lun];transfers.append(dict(lunations=lun,dates=[r['date'],q['date']],
                    opposite_ayana=r['ayana']!=q['ayana'],native=[r['native'],q['native']],
                    common=[r['profiles']['common_vcw']['kind'],q['profiles']['common_vcw']['kind']]))
    log('seasonal_transfers',rows=transfers)
    summary=dict(phases=len(rows),native_matches=sum(r['native']==r['expected'] for r in rows),
         scans=scans,epoch_reference_deg={str(y):vcw(y) for y in (-3101,499,2026)},
         eps_range_deg=[min(r['eps_deg'] for r in rows),max(r['eps_deg'] for r in rows)],
         max_common_gap_delta_yojana=max(r['max_common_gap_delta_yojana'] for r in rows),
         max_common_contact_delta_sec=max(r['max_common_contact_delta_sec'] for r in rows),
         max_native_checkpoint_delta_yojana=max(max(q['error_24'],q['error_zero']) for r in p['rows'] for q in r['points']),
         native_checkpoints=sum(len(r['points']) for r in p['rows']),transfers=len(transfers))
    log('decision',**summary)
    return dict(summary=summary,rows=rows,cases=cases,groups=groups,transfers=transfers)

if __name__=='__main__':
    with investigation('lunar_obliquity_focus',question='Does date-dependent apakrama alter four lunar eclipse discrepancies?',units='Kali UT day; degrees; yojanas; seconds',verses=['I.8','IV.2–3','IV.30','IV.35–36','IV.39–42','IV.46','IV.48'],backend='frozen historical baseline') as log:
        p=native(log);h=fingerprint(p);log('native_frozen',sha256=h)
        d=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
        print(json.dumps(dict(native_sha256=h,frozen_sha256=p['frozen_sha256'],source=p['source'],
            constants_changed=False,baseline_changed=False,reference_before_prediction=False,repair_installed=False,**d),ensure_ascii=False,separators=(',',':'),allow_nan=False))
