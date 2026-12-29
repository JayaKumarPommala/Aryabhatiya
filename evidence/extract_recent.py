"""Read NASA century pages SE.html, LE.html and PH.html. No ABH computations."""
from pathlib import Path
import json
import re
import sys
from lxml import html

MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
SOURCES = dict(SE='https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html',
               LE='https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html',
               PH='https://eclipse.gsfc.nasa.gov/phase/phases2001.html')


def extract(folder):
    eclipses, phases = [], []
    for body in ('SE','LE'):
        for block in html.parse(str(folder/(body+'.html'))).xpath('//pre'):
            for line in block.text_content().splitlines():
                if not re.match(r'^\s*\d{5}\s+202[56] ',line):
                    continue
                n,y,m,d,time,dt,lun,saros,kind,*_=line.split()
                eclipses.append(dict(id=body+n,td=f'{y}-{MONTHS.index(m)+1:02d}-{int(d):02d}T{time}',
                                     delta_t_seconds=int(dt),lunation=int(lun),
                                     kind={'P':'partial','T':'total','A':'annular'}[kind]))
                if body=='SE':
                    eclipses[-1]['site']=[int(z[:-1])*(-1 if z[-1] in 'SW' else 1)
                                          for z in line.split()[12:14]]
    year=None
    for line in (folder/'PH.html').read_text().splitlines():
        if re.match(r'^ \d{4} +.*\d\dh\d\dm',line):
            year=int(line[:5])
        if year not in (2025,2026):
            continue
        for i,body in [(8,'SE'),(44,'LE')]:
            col=line[i:i+13]
            if col[:3] in MONTHS:
                m,d,time=col.split()
                phases.append(dict(body=body,ut=f'{year}-{MONTHS.index(m)+1:02d}-{int(d):02d}T{time}:00'))
    phases.sort(key=lambda p:p['ut'])
    return dict(sources=SOURCES,phases=phases,eclipses=sorted(eclipses,key=lambda e:e['td']))


if __name__=='__main__':
    print(json.dumps(extract(Path(sys.argv[1])),indent=2))
