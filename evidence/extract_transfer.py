"""Extract independent NASA 2021–2022 geocentric phase/type entries only."""
import hashlib,json,re,sys
from pathlib import Path
from lxml import html
from diagnostics import investigation
from aryabhatiya import calendar_jd
ROOT=Path(__file__).resolve().parents[1]
MONTHS='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
SOURCES=dict(SE='https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html',
             LE='https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html',
             PH='https://eclipse.gsfc.nasa.gov/phase/phases2001.html')
def extract(folder):
    eclipses=[];phases=[]
    for body in ('SE','LE'):
        for block in html.parse(str(folder/(body+'.html'))).xpath('//pre'):
            for line in block.text_content().splitlines():
                if not re.match(r'^\s*\d{5}\s+202[12] ',line):continue
                n,y,m,d,time,dt,lun,saros,kind,*_=line.split()
                if kind[0]=='N':continue # umbral lunar comparison only
                eclipses.append(dict(id=body+n,td=f'{y}-{MONTHS.index(m)+1:02d}-{int(d):02d}T{time}',
                                delta_t_seconds=int(dt),kind={'P':'partial','T':'total','A':'annular','H':'both'}[kind[0]]))
    year=None
    for line in (folder/'PH.html').read_text().splitlines():
        if re.match(r'^ \d{4} +.*\d\dh\d\dm',line):year=int(line[:5])
        if year not in (2021,2022):continue
        for i,body in [(8,'SE'),(44,'LE')]:
            col=line[i:i+13]
            if col[:3] in MONTHS:
                m,d,time=col.split();phases.append(dict(body=body,ut=f'{year}-{MONTHS.index(m)+1:02d}-{int(d):02d}T{time}:00'))
    phases.sort(key=lambda p:p['ut'])
    assert len(phases)==49 and len(eclipses)==8
    for p in phases:
        hits=[e for e in eclipses if e['id'][:2]==p['body'] and abs(calendar_jd(e['td'])-calendar_jd(p['ut']))<1]
        assert len(hits)<=1
        p['nasa']=hits[0] if hits else None
    return dict(sources=SOURCES,phases=phases,eclipses=eclipses)
if __name__=='__main__':
    folder=Path(sys.argv[1])
    with investigation('transfer_reference_extract',sources=SOURCES,note='validation only; no observer locations',years=[2021,2022]) as log:
        for k in SOURCES:log('raw',page=k,sha256=hashlib.sha256((folder/(k+'.html')).read_bytes()).hexdigest())
        result=extract(folder)
        log('complete',phases=len(result['phases']),eclipses=len(result['eclipses']))
        (ROOT/'evidence/nasa_transfer.json').write_text(json.dumps(result,indent=2)+'\n')
