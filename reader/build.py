"""Rebuild the single-file reader from GRETIL HTML and the local template."""
from pathlib import Path
import sys
import re
from html import escape
from lxml import html
from indic_transliteration import sanscript as indic

HERE = Path(__file__).resolve().parent
titles = ['Gītikāpāda','Gaṇitapāda','Kālakriyāpāda','Golapāda']
names = ['गीतिकापादः','गणितपादः','कालक्रियापादः','गोलपादः']
intro = ['Numerals, planetary cycles and the jyā table','Arithmetic, geometry and algebra',
         'Time, cycles and planetary corrections','The sphere, daylight and eclipses']
counts = [13,33,25,50]
notes = {
'1.12':'The base e-text has bhaki (124). We follow the commentary text’s bhakhi (224) here. The differences sum to 3,438.',
'2.21':'The reading gaccha follows the commentary in place of gacca.',
'3.8':'The digit before ṣaṭka in the base transcription is omitted.',
'3.10':'The verse gives a relative interval. The reader’s era conversion is discussed separately in the epoch audit.',
'4.22':'An intrusive duplicate marker for 2.22 between these lines has been removed.',
'4.23':'The reading avalambakas follows the commentary in place of avalambaks.',
'4.28':'The reading śeṣayos follows the commentary in place of śeṣsayos.',
'4.40':'The engine evaluates the shadow proportion directly. The numerical example in the commentary is internally inconsistent.',
'4.45':'Someśvara reads utkrama, the versed sine. The krama variant uses the ordinary sine. At 30° the jyā table gives 3,438 − 2,978 = 460 for the former and 1,719 for the latter. See Yano in the reference library.',
'4.50':'The reading svāyambhuvam follows the commentary in place of svāyambhuavam.'}
def parse(path):
    lines = [s.strip() for s in html.fromstring(path.read_text(encoding='utf8')).text_content().splitlines()]
    result = {}
    pair = []
    for line in lines[lines.index('Text')+1:]:
        if line.endswith('/'):
            pair.append(re.sub('[@%#$]', '', line.strip('/')))
        if not line.startswith('AB_'):
            continue
        idx = line[3:]
        if idx=='2.22' and idx in result and len(pair)==1:
            continue
        assert idx not in result and len(pair)==2, (idx,pair)
        raw = '\n'.join(pair)
        for a,b in [('bhaki ','bhakhi '),('gacca-','gaccha-'),('5ṣaṭka','ṣaṭka'),
                    ('avalambaks','avalambakas'),('śeṣsayos','śeṣayos'),('svāyambhuavam','svāyambhuvam')]:
            raw = raw.replace(a,b)
        result[idx]=raw.splitlines()
        pair=[]
    assert list(result)==[f'{i}.{j}' for i,n in enumerate(counts,1) for j in range(1,n+1)]
    return result


import gzip, json, hashlib, base64
from refresh_commentaries import pack_audit
sys.path.insert(0,str(HERE.parent))
import canon as c
from aryabhatiya import STARS,SIGNS

# One-based starts after stripping empty lines, beginning with Āryabhaṭakṛtam.
# II.32 and II.33 share a continuous exposition. Include the two colophons at IV.50.
starts=[
 [1,135,419,508,580,644,717,809,859,957,1000,1062,1071],
 [1090,1161,1198,1299,1342,1383,1509,1584,1665,1766,1873,2007,2047,2079,2181,2222,2287,2410,2429,2521,2547,2575,2606,2627,2646,2702,2934,2982,3009,3043,3104,3188,3188],
 [4270,4329,4381,4440,4498,4717,4839,4852,4897,4959,5049,5152,5195,5236,5245,5277,5310,5395,5409,5433,5468,5629,5773,5804,5818],
 [5948,6058,6085,6138,6194,6407,6437,6445,6455,6476,6488,6517,6526,6537,6570,6590,6608,6624,6634,6664,6683,6707,6725,6742,6751,6763,6774,6806,6831,6843,6850,6876,6889,6896,6965,6972,6987,6996,7007,7020,7033,7044,7060,7071,7082,7143,7152,7163,7266,7274]]
def commentary(path):
    doc=html.fromstring(path.read_text(encoding='utf8'))
    lines=[s.strip() for s in doc.text_content().splitlines() if s.strip()]
    lines=lines[lines.index('Āryabhaṭakṛtam'):]
    digest=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    if digest!='dc8521e85de2afaa39a3cea54a6950cad54a07214f1e0a9afb2dd0ce0c328768':
        raise ValueError('Commentary text changed. Review line map before rebuilding.')
    assert list(map(len,starts))==counts and len(lines)==7296
    flat=sum(starts,[])
    assert flat==sorted(flat) and len(set(flat))==120
    limits=sorted(set(flat))+[len(lines)+1]
    data={}
    for a,b in zip(limits,limits[1:]):
        raw='\n'.join(lines[a-1:b-1])
        data[a]=[b-1,raw,indic.transliterate(raw,indic.IAST,indic.DEVANAGARI)]
    assert '\n'.join(v[1] for v in data.values())=='\n'.join(lines)
    packed=gzip.compress(json.dumps(data,ensure_ascii=False).encode(),mtime=0)
    return data,base64.b64encode(packed).decode()

def build(path,comment):
    verses=parse(path)
    data,packed=commentary(comment)
    subjects=(HERE/'subjects.txt').read_text().splitlines()
    readings=[line.split('|') for line in (HERE/'english.txt').read_text().splitlines()]
    assert [r[0] for r in readings]==list(verses) and len(subjects)==121
    nav,chapters=[],[]
    for i,(title,name,hint,n) in enumerate(zip(titles,names,intro,counts),1):
        nav.append(f'<a href="#ch{i}">{title} <small>{n}</small></a>')
        rows=[]
        for j in range(1,n+1):
            idx,tr,ex,formula,example=map(escape,readings.pop(0))
            assert tr and ex and bool(formula)==bool(example)
            a,b=verses[idx]
            dev=indic.transliterate(f'{a} ।\n{b} ॥ {idx} ॥',indic.IAST,indic.DEVANAGARI)
            assert not re.search('[a-zA-Z]',dev)
            start=starts[i-1][j-1]
            author=('Bhāskara I' if start<6407 else 'Someśvara')
            if start==3188: author+=' · II.32–33 together'
            if start==7274: author+=' · includes both closing texts'
            note=f'<details class="note"><summary>Textual note</summary>{escape(notes[idx])}</details>' if idx in notes else ''
            math=f'<div class="math"><b>Calculation</b><strong>{formula}</strong>{example}</div>' if formula else ''
            rows.append(f'''<article id="v{idx}"><h3><a href="#v{idx}">{idx}</a>{escape(subjects.pop(0))}</h3>
<p class="dev" lang="sa">{escape(dev)}</p><p class="iast" lang="sa-Latn">{escape(a)} |
{escape(b)} || {idx} ||</p>
<b>English translation</b><p class="tr">{tr}</p><b>Explanation</b><p class="ex">{ex}</p>{math}
<details class="comm" data-line="{start}"><summary>Sanskrit commentary · {author}</summary>
<small><a href="#sources">GRETIL</a> · lines {start}–{data[start][0]} · Devanagari generated from IAST · <a href="#c{idx}">Open in Commentaries</a></small><div></div></details>{note}</article>''')
        chapters.append(f'<section id="ch{i}"><h2>{title} <em lang="sa">{name}</em></h2><p>{hint} · {n} verses</p>'+ '\n'.join(rows)+'</section>')
    canon={k:getattr(c,k) for k in 'DAYS REV MANDA SIGHRA JYA R STEP INCL NODES APOGEE EPOCH_UT LANKA_EAST BODIES OBLIQUITY EARTH_D SUN_D MOON_D'.split()}
    canon.update(STARS=STARS,SIGNS=SIGNS)
    audit={f.stem:json.loads(f.read_text()) for f in sorted((HERE.parent/'validation').glob('*.json'))}
    page=(HERE/'template.html').read_text()
    for key,value in dict(NAV=''.join(nav),VERSES='\n'.join(chapters),COMM=packed,
                          STYLE=(HERE/'style.css').read_text(),JS=(HERE/'atlas.js').read_text().replace('/* COMMENTARY */',(HERE/'commentary.js').read_text()),
                          CANON=json.dumps(canon),AUDIT=pack_audit(audit)).items():
        page=page.replace('<!--'+key+'-->',value)
    (HERE.parent/'index.html').write_text(page,encoding='utf8')

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
