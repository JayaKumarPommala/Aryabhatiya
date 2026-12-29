"""Extract TD date, seconds of day and delta T for the 30 NASA eclipse century pages."""
month_abbr = "_ Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
from pathlib import Path
import re
import sys
from lxml import html

def extract(folder, kind):
    prev = None
    for first in range(1,1501,100):
        path = folder / f"{kind}{first:04d}-{first+99:04d}.html"
        for pre in html.parse(str(path)).xpath('//pre'):
            for line in pre.text_content().splitlines():
                if not re.match(r'^\s*\d{5}\s+\d{4} ',line):
                    continue
                n,y,m,d,t,dt,*_ = line.split()
                if (prev and int(n)!=prev+1) or not first<=int(y)<first+100:
                    raise ValueError(line)
                prev=int(n)
                h,minute,s=map(int,t.split(':'))
                yield f'{n},{y}-{month_abbr.index(m):02d}-{d},{h*3600+minute*60+s},{dt}'

if __name__=="__main__":
    print('catalogue,julian_td,seconds_td,delta_t')
    for kind in ("SE","LE"):
        for row in extract(Path(sys.argv[1]),kind):
            print(kind + row)
