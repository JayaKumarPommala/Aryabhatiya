"""Refresh commentary navigation, register and reviewed JSON from a frozen reader.

Use the checked-in prior reader (git revision) when the verified GRETIL source
and transliteration dependency are not available. Reject any unrelated
template, source, style, or kernel change. Full source build: reader/build.py.
"""
import argparse
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]

def refresh(base):
    def old(p):
        return subprocess.check_output(['git','show',f'{base}:{p}'],cwd=ROOT).decode()
    def current(p):return (ROOT/p).read_text()
    def replace_once(s,a,b):
        assert s.count(a)==1, 'Unexpected frozen reader structure'
        return s.replace(a,b,1)
    page=old('index.html')
    for p in ('reader/english.txt','reader/subjects.txt','reader/build.py',
              'reader/style.css','reader/atlas.js','canon.py','aryabhatiya.py'):
        assert old(p)==current(p), f'{p} requires full source build'
    before=old('reader/template.html')
    after=current('reader/template.html')
    nav=lambda s:next(x for x in s.splitlines() if x.startswith('<details><summary>Commentaries'))
    assert before.replace(nav(before),nav(after),1)==after
    page=replace_once(page,nav(before),nav(after))
    page=replace_once(page,old('reader/commentary.js'),current('reader/commentary.js'))
    # Read exactly the embedded JSON emitted by build.py. Verify previous data
    # against the frozen Git revision and disallow deletion or mutation.
    marker=',audit='
    start=page.index(marker)+len(marker)
    data,n=json.JSONDecoder().raw_decode(page[start:])
    for k,v in data.items():
        assert v==json.loads(old('validation/'+k+'.json'))
        assert v==json.loads(current('validation/'+k+'.json'))
    reviewed={f.stem:json.loads(f.read_text()) for f in sorted((ROOT/'validation').glob('*.json'))}
    assert data.keys()<=reviewed.keys()
    page=page[:start]+json.dumps(reviewed,separators=(',',':'))+page[start+n:]
    (ROOT/'index.html').write_text(page)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',help='Git revision of the verified reader')
    refresh(p.parse_args().base)
