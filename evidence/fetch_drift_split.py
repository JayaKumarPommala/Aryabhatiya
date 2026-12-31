"""Build disjoint dated DE441 archives for the 1900 / 2000+ drift experiment.
The dates are fixed before requesting vectors, and no orbital values or
phase/event labels determine the schedule. Existing DE441 samples reused
only at identical epochs. Phase tables are separate downstream evidence.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json,re,subprocess,time
from urllib.parse import urlencode
from aryabhatiya import calendar_jd
from diagnostics import investigation
import canon as c

ROOT=Path(__file__).resolve().parents[1]
SRC='https://ssd.jpl.nasa.gov/api/horizons.api'
TARGETS=(('sun','10','500@399'),('moon','301','500@399'),('emb','3','500@10'))
CACHE=ROOT/'.aryabhatiya/drift_split'
TODAY=calendar_jd('2026-12-31T12:00:00')
def anchor(year):
    return calendar_jd(f'{year:05d}-01-01T12:00:00' if year<0 else f'{year:04d}-01-01T12:00:00')
def schedules():
    train=[(-3101,c.EPOCH_UT),*[(y,anchor(y)) for y in range(-3000,1901,100)],
           (499,calendar_jd('0499-03-21T12:00:00'))]
    test=[(y,anchor(y)) for y in range(2000,2027)]
    return sorted(train),test

def dates(anchors):
    return sorted({round(a+24*i,9) for _,a in anchors for i in range(16)})
def query(job,log):
    name,body,center,points=job
    path=CACHE/(name+'-'+hashlib.sha256(str(points).encode()).hexdigest()[:18]+'.txt')
    a=dict(format='text',COMMAND=f"'{body}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",
           CENTER=f"'{center}'",TLIST="'"+' '.join(f'{t:.9f}' for t in points)+"'",TLIST_TYPE="'JD'",
           TIME_TYPE="'UT'",OUT_UNITS="'KM-S'",REF_PLANE="'ECLIPTIC'",CSV_FORMAT="'YES'",VEC_TABLE="'2'")
    url=SRC+'?'+urlencode(a)
    for attempt in range(6):
        if path.exists():s=path.read_text()
        else:
            p=subprocess.run(['curl','-fsSL','--max-time','70',url],text=True,capture_output=True);s=p.stdout
            if p.returncode:log('request_error',target=name,attempt=attempt+1,stderr=p.stderr[:350],returncode=p.returncode)
        ok=bool(re.search(rf'Target body name: .*\({body}\).*source: DE441',s) and
                re.search(rf'Center body name: .*\({center.split("@")[-1]}\).*source: DE441',s)
                and 'Ecliptic of J2000.0' in s and 'KM-S' in s and 'JDUT' in s and '$$SOE' in s)
        log('reference_request',target=name,first=points[0],last=points[-1],samples=len(points),attempt=attempt+1,
            headers_ok=ok,bytes=len(s))
        if ok:
            rows=[[float(v[0]),*[float(x) for x in v[2:8]]] for v in
                  (ln.split(',') for ln in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines())]
            if len(rows)==len(points) and all(abs(r[0]-t)<2e-8 for r,t in zip(rows,points)):
                path.write_text(s)
                return name,rows,hashlib.sha256(s.encode()).hexdigest()
        path.unlink(missing_ok=True);time.sleep(attempt+1)
    raise RuntimeError((name,points[0],s[:500]))

def run(log):
    CACHE.mkdir(parents=True,exist_ok=True)
    legacy=ROOT/'evidence/de441_drift.json';old=json.loads(legacy.read_text())
    cache={round(r[0],9):r for r in old['rows']}
    train,test=schedules()
    for kind,anchors,extra in [('train',train,[]),('holdout',test,[TODAY])]:
        need=sorted(set(dates(anchors)+extra))
        found={t:cache[t] for t in need if t in cache}
        missing=sorted(set(need)-set(found))
        jobs=[(name,body,center,missing[i:i+64]) for name,body,center in TARGETS for i in range(0,len(missing),64)]
        logs=[];vectors={n:{} for n,_,_ in TARGETS}
        with ThreadPoolExecutor(max_workers=2) as pool:
            for name,rows,digest in pool.map(lambda j:query(j,log),jobs):
                vectors[name].update({round(r[0],9):r[1:] for r in rows})
                logs.append(dict(target=name,first=rows[0][0],last=rows[-1][0],count=len(rows),raw_sha256=digest))
                print(kind,name,len(rows),flush=True)
        for t in missing:
            found[t]=[t,*[vectors[n][t] for n,_,_ in TARGETS]]
        assert len(found)==len(need)
        out=dict(source=SRC,model='DE441',time='JDUT per Horizons',frame='geometric J2000 ecliptic KM-S',
            schedule='fixed 16 samples every 24 days per dated year window',targets=TARGETS,samples_per_anchor=16,
            spacing_days=24,anchors=anchors,extra=extra,reused=len(need)-len(missing),new=len(missing),
            legacy_sha256=hashlib.sha256(legacy.read_bytes()).hexdigest(),queries=logs,rows=[found[t] for t in need])
        path=ROOT/f'evidence/de441_drift_{kind}_1900.json'
        path.write_text(json.dumps(out,separators=(',',':'))+'\n')
        log('archive_sealed',path=str(path.relative_to(ROOT)),samples=len(need),reused=out['reused'],new=out['new'],
            sha256=hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':
    with investigation('drift_split_reference_fetch',cutoff='1900-12-31',holdout='2000-01-01 to 2026-12-31',
         source=SRC,units='JDUT, km, km/s') as log:run(log)
