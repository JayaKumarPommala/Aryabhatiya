"""Downstream reference join and migration controls; never selects model parameters."""
import csv
import json
from statistics import median, mean
from lunar_season_migration_audit import ROOT, NASA, frozen
from lunar_seasonal_audit import summary, AYANAS, context
from lunar_manuscript_audit import WitnessClock, margins
from kali_state_audit import source_counts
from evection_audit import second
from season_clock_audit import SEASONS
from aryabhatiya import calendar_jd
from diagnostics import investigation
from tithi_clock_audit import fingerprint
import canon as c

KINDS=('none','penumbral','partial','total')
EDGES=('penumbra','outer','inner')

def compare(native, log):
    h=native['predictions_sha256'];p={k:v for k,v in native.items() if k!='predictions_sha256'}
    assert h==fingerprint(p) and frozen()==p['frozen_sha256']
    # Freeze simultaneous penumbral and umbral normalized clearances at the
    # NATIVE outer minimum, for every phase.  Never evaluate the model at a
    # catalogue instant or use labels to select these diagnostics.
    cl=WitnessClock(source_counts(),'baseline')
    overlaps={}
    for r in p['rows']:
        at=r['edges']['outer']['day'];n=cl.state(at,'direct')
        amp=second(cl.state(r['day'],'direct'))['amplitude_yojana']
        m=margins(n,'baseline',amp)
        assert abs(m['outer']-r['gaps']['outer'])<1e-7
        z=dict(k=r['k'],day=at,**context(n),beta=m['beta'],sun_distance=m['S'],
            moon_distance=m['M'],shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*m['M']/m['S'],
            penumbral=-m['penumbra']/c.MOON_D,umbral=-m['outer']/c.MOON_D)
        z['width_difference']=z['penumbral']-z['umbral']
        overlaps[r['k']]=z;log('native_same_instant_overlap',**z)
    overlap_sha=fingerprint(list(overlaps.values()))
    log('same_instant_overlap_frozen',sha256=overlap_sha,count=len(overlaps))
    with (ROOT/'evidence/nasa_lunar_century.csv').open() as f: catalogue=list(csv.DictReader(f))
    for e in catalogue:e['day']=calendar_jd(e['td'])-int(e['delta_t'])/86400-c.EPOCH_UT
    assert len(catalogue)==len({e['id'] for e in catalogue})
    assert all(a['day']<b['day'] for a,b in zip(catalogue,catalogue[1:]))
    rows=[]; matched=[]; overlap_rows=[]
    for r in p['rows']:
        events=[e for e in catalogue if abs(e['day']-r['day'])<1]
        assert len(events)<=1
        e=events[0] if events else None
        if e:matched.append(e['id'])
        expected=e['kind'] if e else 'none'
        wrong_edges=[edge for i,edge in enumerate(EDGES,1)
            if (KINDS.index(r['kind'])>=i)!=(KINDS.index(expected)>=i)]
        q=dict(k=r['k'],date=r['date'],kind=r['kind'],expected=expected,reference_id=e['id'] if e else '',
            native_opposition_minus_reference_greatest_min=(r['day']-e['day'])*1440 if e else None,
            rtu=r['rtu'],ayana=r['ayana'],sun_lon=r['sun_lon'],pata=r['pata'],
            node_axis=r['moon_node_axis_deg'],beta=r['beta'],gaps=r['gaps'],
            nearest_contact_gap=r['nearest_contact_gap'],nearest_contact_edge=r['nearest_contact_edge'],
            wrong_edges=wrong_edges)
        if e:
            o=overlaps[r['k']];rp,ru=float(e['penumbral_magnitude']),float(e['umbral_magnitude'])
            om=dict(date=r['date'],reference_id=e['id'],rtu=r['rtu'],ayana=r['ayana'],
                native_p=o['penumbral'],native_u=o['umbral'],reference_p=rp,reference_u=ru,
                delta_p=o['penumbral']-rp,delta_u=o['umbral']-ru,
                delta_width=o['width_difference']-(rp-ru))
            assert abs(om['delta_p']-om['delta_u']-om['delta_width'])<1e-12
            overlap_rows.append(om);log('reference_overlap_diagnostic',**om)
        rows.append(q);log('migration_reference_comparison',**q)
    assert sorted(matched)==sorted(e['id'] for e in catalogue),(len(matched),len(catalogue),set(e['id'] for e in catalogue)-set(matched))
    def group(rs):
        return dict(total=summary(rs),rtu={s:summary([r for r in rs if r['rtu']==s]) for s in SEASONS},
            ayana={a:summary([r for r in rs if r['ayana']==a]) for a in AYANAS})
    groups={'all':group(rows),'2001–2026':group([r for r in rows if r['date']<'2027']),
                         '2027–2100':group([r for r in rows if r['date']>='2027'])}
    for a in range(2001,2101,10):groups[f'{a}–{a+9}']=group([r for r in rows if a<=int(r['date'][:4])<a+10])
    # Half a native Moon radius = existing contact-proximity diagnostic, never a rule.
    width=c.MOON_D/4
    proximity={}
    for key,rs in [('all',rows)]+[(s,[r for r in rows if r['rtu']==s]) for s in SEASONS]:
        near=[r for r in rs if r['nearest_contact_gap']<=width]
        proximity[key]=dict(near=summary(near),far=summary([r for r in rs if r not in near]))
    # Per-boundary comparison: sign failures and native gap size; no fit.
    by_edge={}
    for edge in EDGES:
        wrong=[r for r in rows if edge in r['wrong_edges']]
        other=[r for r in rows if edge not in r['wrong_edges']]
        by_edge[edge]=dict(wrong=len(wrong),wrong_median_gap=median([abs(r['gaps'][edge]) for r in wrong]) if wrong else None,
            matched_median_gap=median(abs(r['gaps'][edge]) for r in other),
            wrong_max_gap=max((abs(r['gaps'][edge]) for r in wrong),default=None),
            false_crossings=sum(r['gaps'][edge]<0 for r in wrong),
            missing_crossings=sum(r['gaps'][edge]>0 for r in wrong))
    # Normalized margin at native outer minimum versus NASA at its own greatest.
    # Difference of P/U cancels the shared center term in the linear shadow
    # arithmetic, but a finite-cone/NASA convention and different instants
    # prevent attribution to a physically isolated radius error.
    def overlaps_summary(rs):
        return dict(count=len(rs),mean_p=mean(r['delta_p'] for r in rs),
            mean_u=mean(r['delta_u'] for r in rs),mean_width=mean(r['delta_width'] for r in rs),
            positive_p=sum(r['delta_p']>0 for r in rs),positive_u=sum(r['delta_u']>0 for r in rs))
    overlap_summary={k:overlaps_summary(rs) for k,rs in [('all',overlap_rows)]+
        [(s,[r for r in overlap_rows if r['rtu']==s]) for s in SEASONS]}
    # Same seasonal classification across all recurrence windows, including matched cases.
    result=dict(period=p['period'],cycle=p['cycle'],source=p['source'],ref=NASA,predictions_sha256=h,
        frozen_sha256=p['frozen_sha256'],constants_changed=False,baseline_changed=False,
        reference_before_prediction=False,groups=groups,proximity_width_yojana=width,
        proximity=proximity,edges=by_edge,rows=rows,overlap_sha256=overlap_sha,
        overlap_summary=overlap_summary,overlap_rows=overlap_rows,
        cases=[r for r in rows if r['kind']!=r['expected']],matched_catalogue=len(matched))
    log('migration_summary',**{k:v for k,v in result.items() if k not in ('rows','cases','overlap_rows')})
    assert fingerprint(p)==h and frozen()==p['frozen_sha256']
    return result

if __name__=='__main__':
    import sys
    with investigation('century_lunar_season_migration_reference',
        question='After native phase freeze, inspect all lunar eclipse classes and contact edges by season and interval',
        reference=NASA,baseline='frozen historical combined',units='yojanas, native degrees, minutes') as log:
        d=json.load(open(sys.argv[1]))
        print(json.dumps(compare(d,log),ensure_ascii=False,separators=(',',':'),allow_nan=False))
