"""Recreate catalogue.csv from the four saved NASA HTML pages listed in docs/EPOCH.md."""
import csv
import re
from pathlib import Path
import sys
from lxml import html

months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
rows = []
for path in sorted(Path(sys.argv[1]).glob("[SL]E1[34]01-1[45]00.html")):
    for pre in html.parse(str(path)).xpath('//pre'):
        for line in pre.text_content().splitlines():
            if re.match(r'^\d{5}\s+\d{4} ',line):
                n,y,m,d,t,dt,_,_,kind,*_ = line.split()
                rows.append((path.name[:2],n,f'{y}-{months.index(m)+1:02d}-{d}',t,dt,kind))
if len(rows)!=910:
    raise ValueError("Expected four complete century tables")
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow(['series','number','julian','greatest_td','delta_t_s','type'])
writer.writerows(sorted(rows,key=lambda r:(r[2],r[3])))
