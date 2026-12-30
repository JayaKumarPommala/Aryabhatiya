"""I.6–9 and IV.39–40: independent distance-scale and integer arithmetic audit.

The rounded witness is a diagnostic profile, not a replacement ephemeris.
Recompute each moving contact and preserve native seasons; NASA downstream.
"""
import base64
import gzip
import hashlib
import json
import re
import sys
from fractions import Fraction as F
from functools import lru_cache

import canon as c
from diagnostics import investigation
from eclipse_pipeline_audit import signed_cone, edge_result, cls
from evection_audit import second
from kali_state_audit import ROOT, source_counts
from lunar_axis_budget_audit import frozen as old_frozen
from lunar_season_migration_audit import frozen as migration_frozen
from lunar_manuscript_audit import WitnessClock
from lunar_seasonal_audit import context
from pattern_audit import MR, SR
from tithi_clock_audit import fingerprint
from season_clock_audit import SEASONS
from lunar_seasonal_audit import AYANAS

GRETIL='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
SOURCES=[
 ('I.6',647,669,'candramasaḥ liptā daśayojanāni','Only the lunar minute is explicitly ten yojanas; common travel is 12,474,720,576,000 yojanas.'),
 ('I.6; II.10',689,715,'iṣṭagrahakakṣyābhiḥ iṣṭagrahayojanakarṇāḥ ānīyante','Divide common travel by own revolutions; convert circumference to radius with 62,832:10,000; true karṇa is proportional to the settled dimensionless karṇa.'),
 ('I.7',745,759,'madhyamayojanakarṇena madhyamaḥ, sphuṭena sphuṭaḥ','Independent illustrative inverse-parallax check; solar and lunar angular diameters use their own mean or true distance.'),
 ('I.7',775,803,'candrakakṣyāpramāṇaparimāṇāni','Lunar-reference denominators apply to Venus, Jupiter, Mercury, Saturn, Mars, not the two luminaries.'),
 ('I.8',809,837,'jhārdham','24-degree obliquity and 4.5-degree lunar deviation are angular scales, not a replacement distance.'),
 ('IV.39',7009,7019,'raviyojanakarṇaḥ','The same solar yojana-karṇa determines the shadow length.'),
 ('IV.40',7022,7032,'candrakarṇena','Subtract the lunar karṇa from the shadow length; convert the shadow and disc diameters using their corresponding distances.'),
]
EDGES=('penumbra','outer','inner')
def frozen():
    d=old_frozen()
    for f in ('lunar_axis_budget_audit.py','lunar_axis_budget_compare.py'):
        d[f]=hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
    return d

def source():
    page=(ROOT/'index.html').read_text()
    data=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1])))
    lines='\n'.join(v[1] for v in data.values()).splitlines()
    records=[]
    for verse,a,b,cue,reading in SOURCES:
        s='\n'.join(lines[a-1:b]); assert cue in ' '.join(s.split()),cue
        records.append(dict(verse=verse,cue=cue,reading=reading,url=GRETIL,start=a,end=b,sha256=hashlib.sha256(s.encode()).hexdigest()))
    # Direct derivation, independent of the existing pattern-engine fractions.
    travel=c.MOON*12*30*60*10
    MC,SC=F(travel,c.MOON),F(travel,c.SUN)
    M,S=(C*10000/62832 for C in (MC,SC))
    assert (M,S)==(MR,SR)
    m,s=round(M),round(S);assert (m,s)==(34377,459585)
    assert (m,s)==(int(M),int(S)) # both example conventions coincide
    length=F(s*c.EARTH_D,c.SUN_D-c.EARTH_D)
    # Reproduce transmitted integers before judging the arithmetic.
    L=143620;W=F((L-m)*c.EARTH_D,L)
    pS,pM=F(236,60),F(3150,60)
    # I.7 provides an independent dimensional consistency witness;
    # rounded parallax is not a new scale or an observational initialization.
    return dict(passages=records,travel=travel,moon_circumference=float(MC),
      sun_circumference=float(SC),moon_mean=float(M),sun_mean=float(S),
      exact_ratio=float(M/S),rounded_mean_moon=m,rounded_mean_sun=s,
      rounded_ratio=m/s,ratio_delta=m/s-float(M/S),
      lunar_reference_divisors=[m*i for i in (5,10,15,20,25)],
      parallax_sun_arcmin=float(pS),parallax_moon_arcmin=float(pM),
      parallax_ratio=float(pS/pM),
      inverse_earth_radius_sun=float(pS*S/c.R),inverse_earth_radius_moon=float(pM*M/c.R),
      earth_radius=c.EARTH_D/2,example_shadow_length_exact=float(length),
      example_shadow_length_printed=L,example_remainder=L-m,example_diameter=float(W),
      example_direct_diameter=float(c.EARTH_D-(c.SUN_D-c.EARTH_D)*F(m,s)),
      example_printed_diameter=689,example_alternate_sun_distance=457585,
      alternate_ratio=m/457585,alternate_diameter=float(c.EARTH_D-(c.SUN_D-c.EARTH_D)*F(m,457585)),
      example_umbra_semidiameter_arcmin=float(W*c.R/(2*m)),
      example_solar_diameter_arcmin=float(F(c.SUN_D*c.R,s)),
      example_lunar_diameter_arcmin=float(F(c.MOON_D*c.R,m)),
      note='4490 digit gloss conflicts with ghriñā, spelled 4410 and IV.39. 689 diameter and later 457585 conflict with displayed arithmetic. No alternative adopted.')

def supplementary():
    """I.8–9 and independent printed commentaries; no forward inputs."""
    page=(ROOT/'index.html').read_text()
    data=json.loads(gzip.decompress(base64.b64decode(re.search(r'<script[^>]+id="bh"[^>]*>([^<]+)</script>',page)[1])))
    lines='\n'.join(v[1] for v in data.values()).splitlines()
    records=[]
    for verse,a,b,cue,reading in (
      ('I.8',846,858,'ṣaṇṇavatyaṅgulaḥ','96 aṅgulas and four hastas per puruṣa; a uniform length-unit change cancels in normalized contact geometry.'),
      ('I.9',859,881,'prathamapātāḥ','Nodes of the five planets; second node six signs away, opposite latitude sign. Not an independent lunar-distance scale.'),
      ('I.9',918,944,'aṣṭasaptatibhāgāḥ','Solar mandocca 78 degrees. Prose discusses slowly moving apsides and a tradition of longer revolutions; not a distance conversion or a license to modify the frozen constants.')):
        passage='\n'.join(lines[a-1:b]);assert cue in ' '.join(passage.split())
        records.append(dict(verse=verse,cue=cue,reading=reading,url=GRETIL,start=a,end=b,sha256=hashlib.sha256(passage.encode()).hexdigest()))
    records.extend([
      dict(verse='Sūryadeva I.6',cue='candrakakṣāyāmekaikasyāḥ kalāyā daśa yojanatvena',reading='Ten yojanas per arcminute belongs to the lunar orbit; same total travel.',url='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!suryadeva.1.6.1'),
      dict(verse='Sūryadeva I.9',cue='saviturmandoccaṃ',reading='Solar apsis 78 degrees; fixed native value retained.',url='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!suryadeva.1.6'),
      dict(verse='Parameśvara IV.39',cue='bhūgolasya madhyātprabhṛti',reading='Shadow length starts at Earth centre; true solar distance.',url='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.4'),
      dict(verse='Parameśvara IV.40',cue='candrasya sphuṭayojanakarṇena',reading='Subtract true lunar distance; each luminary uses its own true distance.',url='https://indike.org/pramana/in.astro.siddhanta.early.aryabhatiya!paramesvara*singh1906.4')])
    return records

def rounded_state(n):
    v=n.copy()
    v['sun_distance']*=round(SR)/float(SR)
    v['moon_distance']*=round(MR)/float(MR)
    return v

def native(previous,log):
    h=previous['predictions_sha256'];p={k:v for k,v in previous.items() if k!='predictions_sha256'}
    assert fingerprint(p)==h and migration_frozen()==p['frozen_sha256']
    before=frozen();w=source();log('source_kaksa_karna',**w)
    cl=WitnessClock(source_counts(),'baseline');rows=[]
    for r in p['rows']:
        t=r['day'];n=cl.state(t,'direct');amp=second(n)['amplitude_yojana']
        @lru_cache(None)
        def g(d):return signed_cone(rounded_state(cl.state(d,'direct')),amp)
        def point(d):
            x=cl.state(d,'direct');a=g(d)
            return dict(day=d,**context(x),beta=a['beta'],sun_distance=a['S'],moon_distance=a['M'],
              shadow_diameter=c.EARTH_D-(c.SUN_D-c.EARTH_D)*a['M']/a['S'],
              gaps={e:a[e] for e in EDGES})
        edges={e:edge_result(lambda d:g(d)[e],t) for e in EDGES}
        row=dict(k=r['k'],date=r['date'],day=t,rtu=r['rtu'],ayana=r['ayana'],
             baseline=r['kind'],rounded=cls(edges),baseline_gaps=r['gaps'],
             rounded_gaps={e:edges[e]['gap'] for e in EDGES})
        log('rounded_karna_phase',**row,phase=point(t),
            points={e:{k:point(v[k]) for k in ('day','first','last') if k in v} for e,v in edges.items()})
        rows.append(row)
    assert frozen()==before
    return dict(source=w,rows=rows,prior_native_sha256=h,frozen_sha256=before,
      constants_changed=False,baseline_changed=False,reference_before_prediction=False)

def compare(p,log):
    q=json.loads((ROOT/'validation/lunar_season_migration.json').read_text())
    ref={r['k']:r for r in q['rows']};assert len(ref)==len(p['rows'])
    rows=[]
    for r in p['rows']:
        v=ref[r['k']];assert r['baseline']==v['kind']
        s=dict(r,expected=v['expected'],reference_id=v['reference_id'],
               gap_delta={e:r['rounded_gaps'][e]-r['baseline_gaps'][e] for e in EDGES})
        rows.append(s);log('reference_comparison',**s)
    recent=json.loads((ROOT/'validation/lunar_seasonal.json').read_text())
    sets={str(j):{r['k'] for r in recent['rows'] if r['cycle']==j} for j in (-1,0,1)}
    def metrics(rs):
        return dict(phases=len(rs),baseline_matches=sum(r['baseline']==r['expected'] for r in rs),
          rounded_matches=sum(r['rounded']==r['expected'] for r in rs),
          changed=sum(r['rounded']!=r['baseline'] for r in rs),
          repairs=sum(r['rounded']==r['expected']!=r['baseline'] for r in rs),
          regressions=sum(r['baseline']==r['expected']!=r['rounded'] for r in rs),
          max_gap_delta=max(abs(v) for r in rs for v in r['gap_delta'].values()))
    groups={k:metrics(v) for k,v in [('century',rows)]+
        [(k,[r for r in rows if r['rtu']==k or r['ayana']==k]) for k in (*SEASONS,*AYANAS)]+
        [(k,[r for r in rows if r['k'] in ks]) for k,ks in sets.items()]}
    cases=[r for r in rows if r['k'] in sets['0'] and r['baseline']!=r['expected']]
    # Keep all comparisons plus exact source and current failures; full contacts remain local.
    result=dict(source=p['source'],frozen_sha256=p['frozen_sha256'],prior_native_sha256=p['prior_native_sha256'],
      predictions_sha256=fingerprint(p),constants_changed=False,baseline_changed=False,
      reference_before_prediction=False,groups=groups,cases=cases,rows=rows)
    result['supplementary']=supplementary();log('supplementary_source_witnesses',records=result['supplementary'])
    log('rounding_summary',groups=groups,cases=cases)
    return result

if __name__=='__main__':
    with investigation('kaksa_yojana_karna',question='Does the transmitted circumference to radius or displayed integer arithmetic resolve the lunar contact residuals?',
      verses=['I.6–9','II.10','IV.39–40'],units='Kali civil days, yojanas, arcminutes, native seasonal longitude',
      backend='frozen historical combined; rounded mean radii diagnostic only') as log:
        p=native(json.load(open(sys.argv[1])),log);h=fingerprint(p);log('native_predictions_frozen',sha256=h)
        q=compare(p,log);assert fingerprint(p)==h and frozen()==p['frozen_sha256']
        print(json.dumps(q,ensure_ascii=False,separators=(',',':'),allow_nan=False))
