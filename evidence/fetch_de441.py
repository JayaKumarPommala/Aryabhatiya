import json, subprocess, time, hashlib, re
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from diagnostics import investigation
from aryabhatiya import calendar_jd
from canon import EPOCH_UT
root=Path('.aryabhatiya/horizons'); root.mkdir(parents=True,exist_ok=True)
recent=json.loads(Path('validation/recent.json').read_text())
def jd(s):return calendar_jd(s,'gregorian')
today=jd('2026-12-29T12:00:00')
# 25-year checkpoints would be sparse in lunar anomaly. Sample 16 points within each 200-year block year.
anchors=[(-3101,EPOCH_UT), *[(y,jd(f'{y:04d}-01-01T12:00:00')) for y in range(-3000,2001,200)],(499,jd('0499-03-21T12:00:00')),(2026,today-360)]
anchors.sort()
points={round(a+i*24,9) for _,a in anchors for i in range(16)}
points.add(round(today,9))
for r in recent['rows']:
 points.add(round(jd(r['nasa_phase']),9))
 if r['status']!='neither':
  points.add(round(EPOCH_UT+r['ahargana'],9))
  if r['nasa']:points.add(round(jd(r['nasa']['maximum_ut']),9))
points=sorted(points)
sources=[('sun','10','500@399'),('moon','301','500@399'),('emb','3','500@10')]
def query(item):
 name,body,center,n,dates=item
 cache=root/f'{name}-{n}-{hashlib.sha256(str(dates).encode()).hexdigest()[:12]}.txt'
 a=dict(format='text',COMMAND=f"'{body}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",CENTER=f"'{center}'",TLIST="'"+' '.join(f'{t:.9f}' for t in dates)+"'",TLIST_TYPE="'JD'",TIME_TYPE="'UT'",OUT_UNITS="'KM-S'",REF_PLANE="'ECLIPTIC'",CSV_FORMAT="'YES'",VEC_TABLE="'2'")
 url='https://ssd.jpl.nasa.gov/api/horizons.api?'+urlencode(a)
 for k in range(4):
  if cache.exists():s=cache.read_text()
  else:
   p=subprocess.run(['curl','-fsSL','--max-time','75',url],capture_output=True,text=True)
   s=p.stdout; print(name,n,p.returncode,p.stderr[:160],flush=True) if p.returncode else None
  expected_target=rf"Target body name: .*\({body}\).*source: DE441"
  expected_center=rf"Center body name: .*\({center.split('@')[-1]}\).*source: DE441"
  headers_ok=bool(re.search(expected_target,s) and re.search(expected_center,s)
                   and 'Ecliptic of J2000.0' in s and 'KM-S' in s and 'JDUT' in s)
  log('attempt',body=name,offset=n,attempt=k+1,headers_ok=headers_ok,returned_bytes=len(s))
  if '$$SOE' in s and headers_ok:
   rows=[]
   for line in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
    v=line.split(',')
    rows.append([float(v[0]),*[float(x) for x in v[2:8]]])
   if len(rows)==len(dates) and all(abs(row[0]-t)<2e-8 for row,t in zip(rows,dates)):
    cache.write_text(s)
    return name,n,rows
  cache.unlink(missing_ok=True)
  time.sleep(k+1)
 raise RuntimeError((name,n,s[:500]))
with investigation('horizons_reference',source='NASA JPL Horizons DE441 geometric state vectors',frames='J2000 ecliptic, UT time tags',expected=len(points),years=[-3101,2026]) as log:
 jobs=[(name,body,center,i,points[i:i+64]) for name,body,center in sources for i in range(0,len(points),64)]
 data={name:{} for name,*_ in sources}
 with ThreadPoolExecutor(max_workers=2) as pool:
  for name,n,rows in pool.map(query,jobs):
   data[name].update({f'{x[0]:.9f}':x[1:] for x in rows})
   log('chunk',body=name,offset=n,rows=len(rows))
   print(name,n,len(rows),flush=True)
 # Use returned row order to eliminate any floating formatting difference.
 for name in data:
  assert len(data[name])==len(points)
 tables=[list(sorted(d.items(),key=lambda kv:float(kv[0]))) for d in data.values()]
 result=[]
 for i,t in enumerate(points):
  assert all(abs(float(v[i][0])-t)<2e-8 for v in tables)
  result.append([round(t,9),*[v[i][1] for v in tables]])
 evidence=dict(source='https://ssd.jpl.nasa.gov/api/horizons.api',model='DE441',time='UT per Horizons',frame='geometric J2000 ecliptic KM-S',targets=[list(s) for s in sources],anchors=anchors,spacing_days=24,samples_per_anchor=16,today=today,rows=result)
 Path('evidence/de441_drift.json').write_text(json.dumps(evidence,separators=(',',':'))+'\n')
 log('complete',epochs=len(anchors),samples=len(result))
