"""Refresh commentary navigation, register and reviewed JSON from a frozen reader.

Use the prior reader when the original external Sanskrit build inputs are
unavailable. Preserve the exact reviewed JSON and Sanskrit corpus; only
lossless serialization of the validation data changes. Supports migration
from the previous plain embedded JSON to a gzip/base64 single-file payload.
"""
import argparse
import base64
import gzip
import json
import re
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
PACKED=re.compile(r'(<script id="packedAudit" type="application/octet-stream">)([^<]+)(</script>)')

def pack_audit(data):
    return base64.b64encode(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)).decode()

def unpack_audit(page):
    m=PACKED.search(page)
    if m:return json.loads(gzip.decompress(base64.b64decode(m[2])))
    start=page.index(',audit=')+len(',audit=')
    return json.JSONDecoder().raw_decode(page[start:])[0]

def refresh(base):
    def old(p):
        return subprocess.check_output(['git','show',f'{base}:{p}'],cwd=ROOT).decode()
    def current(p):return (ROOT/p).read_text()
    def replace_once(s,a,b):
        assert s.count(a)==1, 'Unexpected frozen reader structure'
        return s.replace(a,b,1)
    page=old('index.html')
    legacy=not PACKED.search(page)
    for p in ('reader/english.txt','reader/subjects.txt','reader/style.css','reader/atlas.js','canon.py','aryabhatiya.py'):
        assert old(p)==current(p), f'{p} requires full source build'
    if not legacy:
        assert old('reader/build.py')==current('reader/build.py')
    before=old('reader/template.html');after=current('reader/template.html')
    nav=lambda s:next(x for x in s.splitlines() if x.startswith('<details><summary>Commentaries'))
    page=replace_once(page,nav(before),nav(after))
    normalized=before.replace(nav(before),nav(after),1)
    legacy_tail='<script>const canon=<!--CANON-->,audit=<!--AUDIT-->;</script>\n<script><!--JS--></script></body></html>'
    new_tail=after[after.index('<script>const canon='):]
    if legacy:
        assert normalized[normalized.index('<script>const canon='):].strip()==legacy_tail
        assert normalized[:normalized.index('<script>const canon=')]==after[:after.index('<script>const canon=')]
    else:assert normalized==after
    page=replace_once(page,old('reader/commentary.js'),current('reader/commentary.js'))
    data=unpack_audit(page)
    for k,v in data.items():
        previous=json.loads(old('validation/'+k+'.json'))
        present=json.loads(current('validation/'+k+'.json'))
        # A compact reader stores a verified projection of the full ledger.
        assert isinstance(v,dict) and all(key in previous and previous[key]==value for key,value in v.items())
        assert all(key in present and present[key]==value for key,value in v.items())
    reviewed={f.stem:json.loads(f.read_text()) for f in sorted((ROOT/'validation').glob('*.json'))}
    assert data.keys()<=reviewed.keys()
    # Large per-phase tables stay in versioned JSON; the single-file reader
    # embeds the exact metadata and summaries it renders.
    for key in ('parameter_attribution_audit','phase_attribution_audit','clock_frame_mandocca_audit','observed_clock_apsis_audit'):
        if key in reviewed:
            reviewed[key]={k:v for k,v in reviewed[key].items() if k not in ('rows','sites')}
    packed=pack_audit(reviewed)
    if legacy:
        start=page.index('<script>const canon=')
        canon_start=start+len('<script>const canon=')
        _,length=json.JSONDecoder().raw_decode(page[canon_start:])
        canon=page[canon_start:canon_start+length]
        audit_start=page.index(',audit=',canon_start)+len(',audit=')
        _,length=json.JSONDecoder().raw_decode(page[audit_start:])
        runtime_start=audit_start+length+len(';</script>\n<script>')
        assert page[audit_start+length:runtime_start]==';</script>\n<script>'
        end='</script></body></html>'
        page=page.rstrip()
        assert page.endswith(end)
        runtime=page[runtime_start:-len(end)]
        page=page[:start]+new_tail.replace('<!--CANON-->',canon).replace('<!--AUDIT-->',packed).replace('<!--JS-->',runtime)
    else:
        page=PACKED.sub(lambda m:m[1]+packed+m[3],page,count=1)
    assert unpack_audit(page)==reviewed
    (ROOT/'index.html').write_text(page)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',help='Git revision of the verified reader')
    refresh(p.parse_args().base)
