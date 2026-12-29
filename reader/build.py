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


def build(path):
    verses = parse(path)
    subjects = (HERE/'subjects.txt').read_text(encoding='utf8').splitlines()
    assert len(subjects)==121
    nav,chapters=[],[]
    for i,(title,name,hint,n) in enumerate(zip(titles,names,intro,counts),1):
        nav.append(f'<a href="#ch{i}"><b>0{i}</b> {title} <small>{n}</small></a>')
        rows = []
        for j in range(1,n+1):
            idx=f'{i}.{j}'
            a,b=verses[idx]
            dev = indic.transliterate(f'{a} ।\n{b} ॥ {idx} ॥',indic.IAST,indic.DEVANAGARI)
            assert not re.search('[a-zA-Z]',dev)
            note = f'<details><summary>Textual note</summary>{escape(notes[idx])}</details>' if idx in notes else ''
            rows.append(f'<article id="v{idx}"><h3><a href="#v{idx}">{idx}</a>{escape(subjects.pop(0))}</h3>'
                        f'<p class="dev" lang="sa">{escape(dev)}</p>'
                        f'<p class="iast" lang="sa-Latn">{escape(a)} |\n{escape(b)} || {idx} ||</p>{note}</article>')
        chapters.append(f'<section id="ch{i}"><div class="lead"><span>CHAPTER 0{i} &nbsp; / &nbsp; {n} VERSES</span><h2>{title} <em lang="sa">{name}</em></h2><p>{hint}</p></div>'+ '\n'.join(rows)+'</section>')
    page=(HERE/'template.html').read_text(encoding='utf8').replace('<!--NAV-->',''.join(nav)).replace('<!--VERSES-->','\n'.join(chapters))
    (HERE.parent/'index.html').write_text(page,encoding='utf8')

if __name__=='__main__':
    build(Path(sys.argv[1]))
