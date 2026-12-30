"""Residual eclipse audit: source procedure variants and finite-sphere geometry.

No fitted parameters. No change to either previous model. The extra penumbra,
common tangents and illuminated-surface hybrid check are explicit geometric
extensions, not Sanskrit claims. NASA is read only after the forward hash.
"""
from collections import Counter
from functools import lru_cache
from statistics import mean
import math, json
import canon as c
from aryabhatiya import calendar_jd, delta, circle
from combined_audit import digest
from diagnostics import investigation
from evection_audit import at, second
from gola import root
from grahananirnaya_audit import correction as midpoint_correction
from intersection_audit import cone_distance, RE, RS, RM
from nilakantha_audit import spherical
from kali_state_audit import ROOT, source_counts
from mahabhaskariya_audit import source_karna
from pattern_audit import QS, QM, SR, MR, jy
from pata_audit import minimize
from recent_eclipses import ut
from reverse_samskara_audit import HistoricalClock
from season_clock_audit import AUDIT_PERIODS
from tithi_clock_audit import fingerprint

# Predeclared combinations. prior: strict comparison of previous historical
# profile, including its limited umbral taxonomy. All others have the added
# finite-source penumbral geometry, and prove hybrid using the surface axis.
PROFILES={
    'prior':('paramesvara','direct','full','straight',False),
    'hybrid_only':('paramesvara','direct','full','straight','hybrid_only'),
    'finite_straight':('paramesvara','direct','full','straight',True),
    'finite_tangent':('paramesvara','direct','full','tangent',True),
    'raw_jya':('paramesvara','raw','full','tangent',True),
    'raw_epicycle':('paramesvara','epicycle','full','tangent',True),
    'literal_latitude':('paramesvara','direct','literal_latitude','tangent',True),
    'root_finite':('root','direct','baseline','tangent',True),
    'mb_latitude':('paramesvara','direct','mb_latitude','tangent',True),
    'mb_shortcut':('paramesvara','direct','mb_shortcut','tangent',True),
    'mb_both':('paramesvara','direct','mb_both','tangent',True),
}
WITNESSES=[
    ('AB IV.37–40; Someśvara','bhūchāyāṃ pakṣānte; tamasaḥ svaviṣkambham','Umbra by similar triangles; no explicit separate penumbral eclipse category established.','https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'),
    ('AB IV.38,41–42; Someśvara','tadādhikonaṃ grahaṇamadhyam; yāvat aviśeṣam','Phase is not necessarily eclipse middle; refine contact chords separately.','https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'),
    ('MB IV.4–6,9–12; Govindasvāmin','स्वपरिध्याहतेऽशीत्या; यावत्तुल्यो भवेत्कर्णः','Raw bhujāphala in arcminutes; repeat epicycle hypotenuse to agreement. Test both on the frozen historical mean state.','https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/08/'),
    ('MB V.6–7; Govindasvāmin, prak. 13.33–35','चन्द्रभोगदशांशः षोडशांशविलिप्तिकायुक्तः','Moon diameter g/25 minus one quarter of that result in seconds; shadow g/10 plus g/16 in seconds. Later lunar distance supplies karṇabhukti.','https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/'),
    ('MB V.14–16 and TS VIII.6–7','विक्षेप','First distance latitude 270 J(u)/K in arcmin, then transfer first to second distance. Test as a separate composition.','https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/bhAskaraH_1/mahAbhAskarIyam/sarva-prastutiH/13/'),
    ('TS IV.12–17, VIII.1–7; Laghuvivṛti','स्वभूम्यन्तरकर्णेन','Retain the already-audited second distance and first longitude nodal argument.','https://vishvasa.github.io/jyotiSham/observation/history/hindu/prakIrNam/pramANa-sankalanam/tantra_tantrasangraha/sarva-prastutiH/07/'),
]

class VariantClock(HistoricalClock):
    def __init__(self,counts,family,variant):
        super().__init__(counts,family);self.variant=variant
    @lru_cache(maxsize=32768)
    def state(self,t,mode):
        n=super().state(t,mode)
        if self.variant=='direct':return n
        n=n.copy()
        for name,q,rad in [('sun',QS,SR),('moon',QM,MR)]:
            a=n[name+'_anomaly'];e=-float(q)*jy(a)/60
            n[name+'_manda']=e;n[name]=circle(n[name+'_mean']+e)
            if self.variant=='epicycle':
                K,_=source_karna(a,q,'epicycle')
                n[name+'_distance']=float(rad)*K/c.R
        return n

def cone_parameters(r,source,d,pen,geometry):
    """Source triangle slope; exact tangent of finite circular discs.

    Tangent normal has sin(theta)=(source +/- occulter)/d. At occulter
    centre plane intercept is r/cos(theta), slope tan(theta). No fitted radii.
    """
    q=(source+r if pen else source-r)/d
    cos=math.sqrt(1-q*q) if geometry=='tangent' else 1.
    return r/cos,q/cos

def geometry(n,k,profile,amp,method):
    solar=k%2==0
    base='full' if profile.startswith('mb_') else profile
    a=at(n,solar,base,amp);S,M=a['sun_distance'],a['moon_distance']
    if profile in ('mb_latitude','mb_both'):
        # MB V.14–16 first latitude with first karna, then TS VIII.6–7
        # first/second distance transfer; algebra cancels first karna.
        a['beta_deg']=float(c.INCL[1])*jy(n['moon']-n['pata'])/(M*c.R/float(MR))
    e,b=map(math.radians,(delta(a['moon_longitude']-n['sun']),a['beta_deg']))
    xm=M*math.cos(b)*math.cos(e)
    h0=M*math.hypot(math.cos(b)*math.sin(e),math.sin(b))
    if solar:
        d=math.hypot(S-xm,h0);x=(S*xm-M*M)/d;h=S*h0/d
        r,sk=cone_parameters(RM,RS,d,False,method)
        pr,pk=cone_parameters(RM,RS,d,True,method)
        gaps={v:cone_distance(x,h,pr if v=='penumbra' else r,pk if v=='penumbra' else sk,v)-RE
              for v in ('penumbra','umbra','antumbra')}
        apex=r/sk
        return dict(gaps=gaps,axis=h,x=x,apex=apex,beta=a['beta_deg'],sun_distance=S,moon_distance=M)
    x=-xm;h=h0
    r,sk=cone_parameters(RE,RS,S,False,method)
    pr,pk=cone_parameters(RE,RS,S,True,method)
    w=r-sk*x;pw=pr+pk*x
    gaps=dict(penumbra=cone_distance(x,h,pr,pk,'penumbra')-RM,
              outer=cone_distance(x,h,r,sk,'umbra')-RM,
              inner=RM-min(x,(w-h)/math.sqrt(1+sk*sk)))
    if profile in ('mb_shortcut','mb_both'):
        # V.6–7 speed-based *angular* diameter shortcut. TS VIII.4 gives
        # lunar karna-bhukti at second distance. Use for this separate
        # lunar chord only, never replace physical radii or widen penumbra.
        g=360*c.MOON/c.DAYS*float(MR)/M*60
        m=g/25*(1-1/240)/2;u=g*(1/10+1/960)/2
        sep=spherical(delta(a['moon_longitude']-n['sun']-180),a['beta_deg'])
        # Express angular margins in equivalent yojanas for reporting only.
        gaps['outer']=(sep-u-m)*M/c.R;gaps['inner']=(sep-u+m)*M/c.R
    else:m=c.R*RM/M;u=c.R*w/M
    # Source arcminute conversion for radius comparisons; actual cone roots
    # above use physical lengths. No atmosphere / oblateness correction.
    return dict(gaps=gaps,axis=h,x=x,beta=a['beta_deg'],sun_distance=S,moon_distance=M,
                radii_arcmin={'moon':m,'umbra':u,'penumbra':c.R*pw/M},
                penumbral_signed_clearance=(h-pw)/math.sqrt(1+pk*pk)-RM,
                umbral_signed_clearance=(h-w)/math.sqrt(1+sk*sk)-RM)

def bounds(f,t):
    gap,d=minimize(f,t);o=dict(gap=gap,day=d)
    if gap<0:
        # All contact edges must be outside the window. Reject instead of
        # fabricating a contact if the interval is not bracketed.
        assert f(t-.35)>0 and f(t+.35)>0
        a,b=root(f,t-.35,d),root(f,d,t+.35)
        o.update(first=a,last=b,duration=(b-a)*1440)
    return o

def scan(clock,k,t,p,method,extended):
    amp=second(clock.state(t,'direct'))['amplitude_yojana'];solar=k%2==0
    @lru_cache(None)
    def q(d):return geometry(clock.state(d,'direct'),k,p,amp,method)
    _,peak=minimize(lambda d:q(d)['axis'],t)
    edges={e:bounds(lambda d:q(d)['gaps'][e],t) for e in q(t)['gaps']}
    # Native greatest = minimum axis distance, not maximum obscuration.
    a=q(peak);hybrid=None
    if solar:
        u=edges['umbra']['gap']<=0;v=edges['antumbra']['gap']<=0
        result='none' if edges['penumbra']['gap']>0 else 'both' if u and v else 'total' if u else 'annular' if v else 'partial'
        if result=='both' and extended:
            # The central axis must actually meet the sun-facing surface.
            # Its near-side axial coordinate x-sqrt(RE^2-h^2) is relative
            # to the apex. Check continuous sign ranges on that interval.
            center=bounds(lambda d:q(d)['axis']-RE,t)
            if 'first' in center:
                lo,hi=center['first'],center['last']
                def z(d):
                    s=q(d);return s['x']-math.sqrt(max(0.,RE*RE-s['axis']**2))-s['apex']
                samples=[lo+(hi-lo)*i/64 for i in range(65)]
                vals=[z(d) for d in samples]
                # A bracketed sign change proves both visible central types;
                # no mere alias of the previous "both" label.
                crossings=[]
                for i in range(64):
                    if vals[i]*vals[i+1]<0:crossings.append(root(z,samples[i],samples[i+1]))
                hybrid=dict(central_first=lo,central_last=hi,signed_min=min(vals),signed_max=max(vals),crossings=crossings)
                if min(vals)<0<max(vals):result='hybrid'
    else:
        result='total' if edges['inner']['gap']<=0 else 'partial' if edges['outer']['gap']<=0 else 'penumbral' if extended is True and edges['penumbra']['gap']<=0 else 'none'
    r=dict(kind=result,phase=t,peak=peak,peak_shift_min=(peak-t)*1440,at_peak=a,edges=edges,hybrid=hybrid)
    if not solar:
        # III.25, IV.41: independent constant-speed chord (diagnostic).
        # All rates/positions from native model; later visual longitude is
        # handled by the finite difference, as in the prior audit.
        def sep(d):
            n=clock.state(d,'direct');a=at(n,False,'full' if p.startswith('mb_') else p,amp)
            return delta(a['moon_longitude']-n['sun']-180)
        lo,hi=t-.001,t+.001;rate=delta(sep(hi)-sep(lo))*60/(hi-lo)/1440
        r['relative_arcmin_min']=rate
        n=clock.state(t,'direct');beta=q(t)['beta']
        lit=midpoint_correction(n['sun']-n['pata'],beta,rate*1440/60,'table')
        r['literal_midpoint']=lit
        r['contact_midpoint_shift_min']=(edges['outer']['first']+edges['outer']['last']-2*t)*720 if 'first' in edges['outer'] else None
    return r

def native(log):
    before=digest();counts=source_counts();clocks={}
    for family,variant,*_ in PROFILES.values():
        if (family,variant) not in clocks:clocks[family,variant]=VariantClock(counts,family,variant)
    base=clocks['root','direct'];periods={}
    for period,(start,end) in AUDIT_PERIODS.items():
        a,b=(calendar_jd(v)-c.EPOCH_UT for v in (start,end))
        ks=[k for k in range(int(a/float(base.H))-1,int(b/float(base.H))+2)
             if a<=base.phase(k,'direct')[0]<b]
        rows=[]
        for k in ks:
            rs={}
            for name,(fam,var,p,method,extended) in PROFILES.items():
                cl=clocks[fam,var];t,err=cl.phase(k,'direct');assert abs(err)<1e-7
                v=scan(cl,k,t,p,method,extended);rs[name]=v
                log('native_residual_geometry',period=period,k=k,profile=name,phase_gap=err,
                    state=cl.state(t,'direct'),**v)
            rows.append(dict(k=k,body='SE' if k%2==0 else 'LE',profiles=rs))
        periods[period]=rows
    assert digest()==before
    return dict(periods=periods,frozen_sha256=before,profiles=PROFILES)

def reference(log,p):
    # This separate stage is the only path that opens reference files.
    detail=json.loads((ROOT/'evidence/nasa_eclipse_residual_contacts.json').read_text())
    prior=json.loads((ROOT/'validation/reverse_samskara.json').read_text())
    prior_by_k={v['k']:v for v in prior['comparisons']}
    cases=[];compact=[];allrows=[]
    for per,rows in p['periods'].items():
        ref=json.loads((ROOT/('evidence/nasa_'+per+'.json')).read_text())
        for r,b in zip(rows,ref['phases'],strict=True):
            d=calendar_jd(b['ut'])-c.EPOCH_UT
            assert b['body']==r['body'] and abs(r['profiles']['prior']['phase']-d)<1
            old=prior_by_k[r['k']]
            event=b.get('nasa') or next((v for v in ref['eclipses'] if v['id'][:2]==r['body'] and abs(calendar_jd(v['td'])-calendar_jd(b['ut']))<1),None)
            expected=event['kind'] if event else 'none';id=event['id'] if event else ''
            assert expected==old['expected']
            q=dict(period=per,k=r['k'],body=r['body'],date=b['ut'][:10],id=id,expected=expected,profiles={})
            n=detail['events'].get(id)
            for name,v in r['profiles'].items():
                err=(v['phase']-d)*1440
                y=dict(kind=v['kind'],phase_min=err,peak_shift_min=v['peak_shift_min'])
                if r['body']=='LE' and (v['kind']!='none' or expected!='none'):
                    y['penumbral_clearance']=v['at_peak']['penumbral_signed_clearance']
                    y['umbral_clearance']=v['at_peak']['umbral_signed_clearance']
                if name=='prior':assert y['kind']==old['kinds']['paramesvara/full'] and abs(err-old['timing_min']['paramesvara'])<1e-6
                if n:
                    peak=calendar_jd(n['td'])-c.EPOCH_UT-n['dt']/86400
                    y['peak_min']=(v['peak']-peak)*1440
                    if r['body']=='LE':
                        dur={e:v['edges'][e].get('duration',0.) for e in ('penumbra','outer','inner')}
                        y['durations']=dur
                        y['duration_errors']={e:dur[e]-n['duration'][e] for e in dur}
                        y['gaps']={e:v['edges'][e]['gap'] for e in dur}
                        y['radii_arcmin']=v['at_peak']['radii_arcmin']
                        if n.get('radii_arcmin'):
                            y['radius_residuals']={e:y['radii_arcmin'][e]-n['radii_arcmin'][e] for e in y['radii_arcmin']}
                        if n.get('contacts'):
                            y['contacts']={}
                            for e,labels in [('penumbra',('P1','P4')),('outer',('U1','U4')),('inner',('U2','U3'))]:
                                if 'first' in v['edges'][e] and all(x in n['contacts'] for x in labels):
                                    for label,key in zip(labels,('first','last')):
                                        refday=calendar_jd(n['date']+'T'+n['contacts'][label])-c.EPOCH_UT
                                        # If a contact crosses midnight, choose the adjacent day
                                        # closest to the catalogue greatest (not the model).
                                        refday=min((refday-1,refday,refday+1),key=lambda x:abs(x-peak))
                                        y['contacts'][label]=(v['edges'][e][key]-refday)*1440
                        if n.get('contacts'):
                            y['contact_pairs']={e:dict(midpoint_min=(y['contacts'][a]+y['contacts'][b])/2,
                                width_min=y['contacts'][b]-y['contacts'][a]) for e,a,b in
                                [('penumbra','P1','P4'),('outer','U1','U4'),('inner','U2','U3')]
                                if a in y['contacts'] and b in y['contacts']}
                            lit=v['literal_midpoint']
                            y['literal_midpoint_shift_min']=lit.get('shift_min')
                            y['literal_peak_error_min']=err+(d-peak)*1440+lit['shift_min'] if lit['valid'] else None
                            y['contact_midpoint_shift_min']=v['contact_midpoint_shift_min']
                        if name=='finite_tangent':
                            B=v['relative_arcmin_min'];R=v['at_peak']['radii_arcmin']
                            if n['duration']['inner']>0:
                                prod=B*B*(n['duration']['outer']**2-n['duration']['inner']**2)/16
                                y['inverse_product_pct']=(prod/(R['moon']*R['umbra'])-1)*100
                    elif v['hybrid']:y['hybrid']={x:v['hybrid'][x] for x in ('signed_min','signed_max','crossings')}
                q['profiles'][name]=y
            allrows.append(q)
            if id or any(y['kind']!='none' for y in q['profiles'].values()):
                cases.append(q)
            log('reference_residuals',**q)
            compact.append([r['k'],per,expected,[round(q['profiles'][m]['phase_min'],6) for m in PROFILES],[q['profiles'][m]['kind'] for m in PROFILES]])
    summary={}
    for per in (*p['periods'],'all'):
        rs=[q for q in allrows if per=='all' or q['period']==per]
        def stat(v):return round(mean(v),6) if v else None
        summary[per]={}
        for name in PROFILES:
            v=[q['profiles'][name] for q in rs];refv=[q['profiles'][name] for q in rs if q['id']]
            dr=[x for x in refv if 'duration_errors' in x]
            co=[abs(e) for x in refv for e in x.get('contacts',{}).values()]
            intervals=[v[i+1]['phase_min']-v[i]['phase_min'] for i in range(len(v)-1)] if per!='all' else []
            residuals=[x['phase_min'] for x in v]
            summary[per][name]=dict(matches=sum(x['kind']==q['expected'] for x,q in zip(v,rs)),count=len(v),
               repairs=sum(q['profiles']['prior']['kind']!=q['expected'] and x['kind']==q['expected'] for x,q in zip(v,rs)),
               regressions=sum(q['profiles']['prior']['kind']==q['expected'] and x['kind']!=q['expected'] for x,q in zip(v,rs)),
               phase_mae=stat([abs(x) for x in residuals]),phase_bias=stat(residuals),phase_range=[min(residuals),max(residuals)],
               time_translation_bound=(max(residuals)-min(residuals))/2,interval_mae=stat([abs(x) for x in intervals]),
               peak_mae=stat([abs(x['peak_min']) for x in refv if 'peak_min' in x]),
               lunar_duration_mae={e:stat([abs(x['duration_errors'][e]) for x in dr]) for e in ('penumbra','outer','inner')},
               contacts_count=len(co),contact_mae=stat(co))
    log('summary',summary=summary)
    return dict(summary=summary,cases=cases,phase_rows=compact,reference=detail)

def reviewed(x):
    # Store six decimal places in reviewed JSON; full native data and exact
    # fingerprint remain in structured local diagnostics.
    if isinstance(x,float): return round(x,6)
    if isinstance(x,dict): return {k:reviewed(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [reviewed(v) for v in x]
    return x

def run(log):
    p=native(log);h=fingerprint(p);log('prediction_freeze',sha256=h)
    q=reference(log,p);assert fingerprint(p)==h and digest()==p['frozen_sha256']
    return dict(source=WITNESSES,frozen_sha256=p['frozen_sha256'],predictions_sha256=h,profiles=PROFILES,
                reference_before_predictions=False,constants_changed=False,observer_locations=False,**q)

if __name__=='__main__':
    with investigation('eclipse_residual_geometry',question='Can the historical-profile residuals be explained by source gati/karna and complete finite-source geometry?',
        verses=['AB IV.37–44','MB IV.4–6,9–12','TS IV.12–17,VIII.1–7'],units='Kali civil days; UT output; degrees, arcmin, yojana, minutes',
        backend='frozen historical clock, deterministic moving cone, explicit finite-sphere extension; NASA downstream only') as log:
        print(json.dumps(reviewed(run(log)),ensure_ascii=False,separators=(',',':'),allow_nan=False))
