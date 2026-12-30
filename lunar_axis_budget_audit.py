"""Source-normalized shadow-axis and radius budget; independent native min.
NASA is strictly downstream. No prediction, parameter or baseline modification.
"""
import hashlib
import json
import math
import sys
from functools import lru_cache
from itertools import chain
import canon as c
from aryabhatiya import delta
from diagnostics import investigation
from eclipse_pipeline_audit import independent_min, signed_cone
from evection_audit import second
from kali_state_audit import ROOT, source_counts
from lunar_manuscript_audit import WitnessClock
from lunar_season_migration_audit import frozen as previous_frozen
from lunar_seasonal_audit import context
from tithi_clock_audit import fingerprint

RE,RM,RS=c.EARTH_D/2,c.MOON_D/2,c.SUN_D/2
K=RM/RE

def frozen():
    h=previous_frozen()
    h['lunar_season_migration_audit.py']=hashlib.sha256((ROOT/'lunar_season_migration_audit.py').read_bytes()).hexdigest()
    return h

def native_state(n, amp):
    g=signed_cone(n,amp);h=g['axis']/RE;x=g['x']/RE
    S,M=g['S'],g['M'];q,z=(RS+RE)/S,(RS-RE)/S
    # Rewrite the existing tangent normal in native Earth radii. These
    # effective radii are algebraic, not new eclipse parameters.
    rhoP=1+q*x+h*(1-math.sqrt(1-q*q))
    rhoU=1-z*x+h*(1-math.sqrt(1-z*z))
    p,u=-g['penumbra']/c.MOON_D,-g['outer']/c.MOON_D
    assert abs(p-(.5+(rhoP-h)/(2*K)))<1e-12
    assert abs(u-(.5+(rhoU-h)/(2*K)))<1e-12
    # IV.39–40 linear axial radius uses lunar karna rather than axial x.
    sourceU=1-(RS-RE)*M/S/RE
    return dict(**context(n),gamma=h,signed_gamma=math.copysign(h,g['beta']),
        penumbra_radius=rhoP,umbra_radius=rhoU,source_umbra_radius=sourceU,
        p=p,u=u,beta=g['beta'],sun_distance=S,moon_distance=M,
        native_moon_radius=K,axis_yojana=g['axis'],axial_yojana=g['x'],
        shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*M/S,
        gaps={e:g[e] for e in ('penumbra','outer','inner')})

def native(previous,log,only=None):
    h=previous['predictions_sha256'];p={k:v for k,v in previous.items() if k!='predictions_sha256'}
    assert fingerprint(p)==h and previous_frozen()==p['frozen_sha256']
    freeze=frozen();cl=WitnessClock(source_counts(),'baseline');rows=[]
    for r in p['rows']:
        if only is not None and r['k'] not in only:continue
        t=r['day'];amp=second(cl.state(t,'direct'))['amplitude_yojana']
        @lru_cache(None)
        def at(d):return signed_cone(cl.state(d,'direct'),amp)
        g,u=independent_min(lambda d:at(d)['axis'],t)
        axis=native_state(cl.state(u,'direct'),amp)
        outer=native_state(cl.state(r['edges']['outer']['day'],'direct'),amp)
        phase=native_state(cl.state(t,'direct'),amp)
        assert abs(axis['axis_yojana']-g)<1e-7
        assert axis['gamma']<=outer['gamma']+1e-10
        assert abs(outer['gaps']['outer']-r['gaps']['outer'])<1e-7
        row=dict(k=r['k'],date=r['date'],phase_day=t,outer_day=r['edges']['outer']['day'],
            axis_day=u,kind=r['kind'],phase=phase,outer=outer,axis=axis,
            gaps=r['gaps'])
        # Other moving minima and all contacts were already evaluated and
        # logged in the hashed century sweep. Reuse its frozen edge states.
        log('native_axis_budget_phase',**row,prior_edge_states=r['edges'])
        rows.append(row)
    assert frozen()==freeze
    return dict(rows=rows,frozen_sha256=freeze,prior_native_sha256=h,
        native_moon_radius=K,constants_changed=False,baseline_changed=False,
        method='Independent minimum of existing transverse axis; fixed first phase and signed cone')

if __name__=='__main__':
    with investigation('native_axis_and_radius_budget',
      question='Is the common overlap excess from axis distance or shadow/radius geometry?',
      verses=['I.7–9','III.2–5','IV.3','IV.39–43'],
      units='native Earth radii, yojanas, Kali civil days; no observations',
      backend='unchanged historical combined baseline') as log:
        p=native(json.load(open(sys.argv[1])),log)
        h=fingerprint(p);log('axis_budget_native_frozen',sha256=h,count=len(p['rows']))
        print(json.dumps(dict(p,predictions_sha256=h),ensure_ascii=False,separators=(',',':'),allow_nan=False))
