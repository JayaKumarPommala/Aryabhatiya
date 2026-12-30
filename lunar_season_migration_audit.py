"""Continuous century lunar controls: seasons migrate with the source node.
Native results frozen before catalogue is opened. No model changes.
"""
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from statistics import mean
import canon as c
from aryabhatiya import calendar_jd
from diagnostics import investigation
from kali_state_audit import ROOT, Clock, source_counts
from lunar_manuscript_audit import WitnessClock, run_phase, margins
from lunar_seasonal_audit import context, summary, frozen as seasonal_frozen, AYANAS
from season_clock_audit import SEASONS, source_check
from tithi_clock_audit import fingerprint

START, END = '2001-01-01', '2101-01-01'
NASA = 'https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html'

def frozen():
    d=seasonal_frozen()
    d['lunar_seasonal_audit.py']=hashlib.sha256((ROOT/'lunar_seasonal_audit.py').read_bytes()).hexdigest()
    return d

def native(log, only=None):
    freeze=frozen(); source=source_check(); counts=source_counts()
    base=Clock(counts); cl=WitnessClock(counts,'baseline')
    # III.3: the Sun encounters retrograde pāta S-P times in D days.
    # Opposite node crossings occur twice per relative revolution.
    E=Fraction(base.D,2*(base.s-base.p))
    Y=Fraction(base.D,base.s); N=Fraction(base.D,-base.p)
    cycle=dict(node_period_days=float(N),half_eclipse_year_days=float(E),
      solar_advance_half_eclipse_year_deg=float(360*E/Y),
      solar_advance_annual_deg=float(360*2*E/Y-360),
      sidereal_year_days=float(Y),
      half_eclipse_year_exact=str(E))
    log('III.3_relative_revolutions',**cycle)
    lo,hi=(calendar_jd(x)-c.EPOCH_UT for x in (START,END))
    rows=[]
    for k in range(int(lo/float(base.H))-2,int(hi/float(base.H))+3):
        if k%2==0 or only is not None and k not in only:continue
        p=run_phase(cl,k,log)
        if not lo<=p['day']<hi:continue
        n=cl.state(p['day'],'direct');ctx=context(n); edges={}
        for edge,v in p['edges'].items():
            pts={}
            for point in ('day','first','last'):
                if point not in v:continue
                state=cl.state(v[point],'direct')
                g=margins(state,'baseline',p['phase_amplitude'])
                pts[point]=dict(day=v[point],**context(state),beta=g['beta'],
                    sun_distance=g['S'],moon_distance=g['M'],
                    shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*g['M']/g['S'],
                    gap=g[edge])
            log('native_migration_edge',k=k,edge=edge,points=pts)
            at=pts['day']
            edges[edge]=dict(gap=v['gap'],day=v['day'],beta=at['beta'],
                axis=at['moon_node_axis_deg'],sun_lon=at['sun_lon'],sun_distance=at['sun_distance'],
                moon_distance=at['moon_distance'],shadow_diameter=at['shadow_diameter'],
                duration=v.get('duration',0.))
        row=dict(k=k,day=p['day'],date=p['ut'][:10],ut=p['ut'],kind=p['kind'],**ctx,
            beta=p['beta'],sun_distance=p['S'],moon_distance=p['M'],edges=edges,
            gaps={k:v['gap'] for k,v in edges.items()},
            nearest_contact_gap=min(abs(v['gap']) for v in edges.values()),
            nearest_contact_edge=min(edges,key=lambda k:abs(edges[k]['gap'])))
        log('native_migration_phase',**row);rows.append(row)
    assert frozen()==freeze
    return dict(period=[START,END],source=source,cycle=cycle,rows=rows,
        frozen_sha256=freeze,constants_changed=False,baseline_changed=False,
        reference_before_prediction=False)

def main():
    with investigation('continuous_century_lunar_season_migration',
       question='Do the eclipse discrepancies follow the native moving node rather than a fixed season?',
       verses=['I.4–5','III.2–5','IV.3','IV.37–42'],
       units='Kali civil days; native solar longitude; signed clearance yojana',
       backend='unchanged combined baseline; no observer; no corrections') as log:
        p=native(log)
        h=fingerprint(p)
        log('migration_predictions_frozen',sha256=h,count=len(p['rows']))
        print(json.dumps(dict(p,predictions_sha256=h),ensure_ascii=False,separators=(',',':'),allow_nan=False))
if __name__=='__main__':main()
