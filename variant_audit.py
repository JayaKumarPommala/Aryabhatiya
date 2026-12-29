"""Review the 22 atlas questions with the same two GRETIL inputs as reader/build.py."""
import json
from pathlib import Path
import sys
from lxml import html
from reader.build import commentary, parse, starts
from diagnostics import investigation
import canon as c
from gola import geometry
from epoch_audit import audit
from eclipse_review import windows, diameters

ROOT = Path(__file__).parent
RES, CON, OPEN = 'Resolved', 'Conditional', 'Open'


def day_labels(rows, event):
    """Keep UT dates intact. Measure all label residuals relative to the same origin."""
    tests = []
    for r in rows:
        t = r['ut_seconds'] + 5*3600
        d = r['catalogue_minus_record_days']
        elapsed = d+(t-6*3600)//86400
        row = dict(id=r['id'], local_seconds=t%86400, ut=d, midnight=d+t//86400,
                   elapsed=elapsed, current=elapsed+1, nearest=d+(t+6*3600)//86400)
        tests.append(row)
        event('day_labels', reference=r, expected_days=0, actual_minus_record=row)
    return tests


def review(root, comm, event):
    verses = parse(root)
    data, _ = commentary(comm)
    lines = [''] + '\n'.join(v[1] for v in data.values()).splitlines()
    text = html.fromstring(root.read_text(encoding='utf8')).text_content()
    entries = {}
    def entry(title, status, decision, passages, scan=None, raw=None, **values):
        key = 'V%02d' % (len(entries)+1)
        if raw and raw not in text:
            raise ValueError((key, raw))
        sources = []
        for verse, lo, hi, phrase in passages:
            chapter, number = map(int,verse.split('.'))
            start = starts[chapter-1][number-1]
            if not start <= lo <= hi <= data[start][0] or phrase not in '\n'.join(lines[lo:hi+1]):
                raise ValueError((key,verse,lo,hi,phrase))
            sources.append(dict(verse=verse, first=lo, last=hi, phrase=phrase))
        record = dict(id=key, status=status, decision=decision, sources=sources, checks=values)
        if scan:
            record['scan'] = f'https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/{scan}'
        if raw:
            record['base'] = raw
        entries[title] = record
        event('review', title=title, root={s['verse']:verses[s['verse']] for s in sources}, **record)

    g = geometry('Mars',1380.25)
    alt = g['latitude_deg']*g['karna']/c.R
    entry('The latitude divisor', RES,
          'Bhāskara introduces the radius-only rule with apare āhuḥ (“others say”), objects to it and concludes that the Earth–planet distance divides the numerator. Sūryadeva specifies the third and fourth karṇas. Use K = KₘKₛ/R for the five planets. IV.3 separately constructs the Moon’s latitude sine. '
          f'For Mars on Kali day 1,380.25, K = {g["karna"]:.3f} gives {g["latitude_deg"]:.6f}°. The radius alone gives {alt:.6f}°.',
          [('3.25',5820,5826,'svakarṇasaṃvargaḥ'),('3.25',5829,5839,'apare āhuḥ'),
           ('4.3',6107,6111,'iṣṭavikṣepajyā')],168, day=1380.25, body='Mars', geometry=g,
          radius_only_deg=alt, difference_deg=g['latitude_deg']-alt)
    entry('Apparent motion and Pravaha', RES,
          'Someśvara frames IV.9 as a debate. He rejects the moving-Earth argument at line 6471 and places the observer among the stars borne by Pravaha. Sūryadeva also denies literal terrestrial rotation here. This settles their interpretation. The boat analogy itself admits relative motion. Count the daily turn only once.',
          [('4.9',6456,6459,'pūrvottarapakṣa'),('4.9',6471,6475,'pravahānilākṣiptāni'),
           ('4.10',6478,6486,'pravaha')],183)
    earth, sun, moon = c.EARTH_D,c.SUN_D,c.MOON_D
    m = 34377
    lengths = [459585*earth/(sun-earth),143620,457585*earth/(sun-earth)]
    widths = [earth*(x-m)/x for x in lengths]
    implied = m*earth/(earth-689)
    entry('Recomputing the shadow width', RES,
          f'Sūryadeva also uses the distance from tip to Moon. Reversing W = 1,050(L − 34,377)/L, a width of 689 would require L = {implied:,.3f} yojanas. Even using the second solar distance throughout yields {widths[2]:.6f}. The error is in the numerical example. Retain the proportion and the unaltered witness.',
          [('4.39',7009,7014,'459585'),('4.40',7022,7027,'689')],223,
          lengths_yojanas=lengths,widths_yojanas=widths,printed=689,
          residuals_yojanas=[w-689 for w in widths],implied_length=implied)
    epoch = audit()
    rows = day_labels(epoch['comparisons'],event)
    if any(r['nearest'] != 0 for r in rows):
        raise ValueError('Day-label comparison changed')
    entry('Five lunar records remain one day apart', OPEN,
          'The five word numerals agree with the printed counts. All five catalogue maxima fall in the night ending at sunrise on the named date, and none in the following night. All eight solar maxima fit the named daylight. Grahaṇamaṇḍana 26 specifies sunset for the full-moon calculation. Which sunrise Parameśvara used to label that night remains open. Keep the −1 UT day residual.',
          [('3.5',4679,4687,'ekaḥ prakṣepaḥ'),('3.10',4977,4980,'śukrādi'),
           ('4.27',6793,6801,'rātriśeṣaghaṭikābhiḥ'),('4.38',6998,7005,'pakṣānte')],
          horizon=windows(epoch,event),
          rows=rows, east_degrees=75, mean_hour=6, units='days', expected=0,
          records='https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/54',
          solar_example='https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/56')
    entry('What the calendar test cannot date', CON,
          'Wednesday advances by 1,183,438,125 mod 7 = 2 days. Bhāskara confirms Friday and retains offsets of three and six signs. Of twelve solar candidates, three are Fridays. Only JDN 588466 passes the eight daytime checks at 75° E in 1301–1500 CE. This selects 18 February 3102 BCE Julian under elapsed counting. The engine clock separately assumes 75°43′ E.',
          [('1.5',631,638,'śukrāt'),('3.10',4977,4980,'rāśitrayam')],
          shift=c.DAYS*3//4%7,candidates=epoch['weekday_candidates'], jdn=epoch['single_daylight_candidate'])
    stations = json.loads((ROOT/'validation/station_pairs.json').read_text())
    differences = sum(x['before']['over_one_second'] for x in stations.values())
    total = sum(x['grouped'] for x in stations.values())
    if any(x['refined']['max_seconds'] or
           (x['before']['over_one_second'] and x['challenge']['max_seconds'])
           for x in stations.values()):
        raise ValueError('Station disagreement requires review')
    entry('Sampling and retrograde stations', RES,
          f'The text specifies motion and reversals. Grid spacing is a software choice. Pairing by time order and direction exposed {differences} differences over one second. Rechecking each turn on a day-aligned 1/64-day grid gives identical times for all {total:,} pairs. All {differences} disputed times also agree at 1/128 day. This measures repeatability on these grids. Historical timing accuracy remains untested.',
          [('3.20',5433,5438,'vakrānuvakra'),('3.21',5468,5474,'vṛtta')],
          years_ce=[1,2026], days=[1,.125], refinement_days=1/64, challenge_days=1/128,
          challenge_max_seconds={p:x["challenge"]["max_seconds"] for p,x in stations.items() if x["challenge"]},
          pairs={p:[x['grouped'],x['before']['over_one_second'],x['before']['max_seconds'],
                    x['refined']['max_seconds']] for p,x in stations.items()})
    entry('A cube-root example fails its reverse check', RES,
          'Read vasu, aśvin, muni, indu as 8, 2, 7, 1 starting at the units place. The verbal number and the supplied answer independently identify 1,728. The digit string 9728 is inconsistent. Its point of corruption cannot be assigned to a copyist, printer or transcriber from this evidence.',
          [('2.5',1364,1371,'vasvaśvimunīndūnām')], digits_units_first=[8,2,7,1],
          stated=9728, computed=12**3, residual=12**3-9728, control=2024**3-8291469824)
    entry('Reversal of planetary order', RES,
          'The commentary names the planets in each list. I.11 repeats the reversal for even quadrants. For Mercury, jhna = 9 + 20 = 29 half-nines, giving 130½°, just as the gloss ends. Its intermediate word for nineteen would give only 85½°. Retain 29.',
          [('1.10',970,973,'budhasya'),('1.10',986,991,'śani-guru-kuja'),('1.11',1034,1038,'jhna')],
          token=c.decode('jhna'), degrees=c.SIGHRA[2][1], alternative=19*c.unit)
    entry('A boat in two arguments', RES,
          'Nausthaḥ is the observer aboard a moving boat. In IV.49 Someśvara explicitly makes one’s own intelligence the boat and astronomical knowledge the jewel. The second metaphor supplies no further rotation rule.',
          [('4.9',6457,6459,'nausthaḥ'),('4.49',7268,7273,'svamatiḥ eva nauḥ')],236)
    entry('The 24 half-chord differences', RES,
          'Bhāskara and Sūryadeva both give bhakhi. The alternative drops 100 from every cumulative sum after the first, giving J(30°) = 1,619 and R = 3,338. Only the selected row gives 2 × 1,719 = 3,438 and a decreasing sequence.',
          [('1.12',1064,1067,'bhakhi')],82,'$bhaki ', selected=[c.JYA[8],c.R],
          alternative=[c.JYA[8]-100,c.R-100], tokens=c.numbers('bhaki bhakhi'))
    entry('Sum of successive sums', RES,
          'Bhāskara repeats gaccha as the count. His closing 21 and Sūryadeva’s numbered verse settle the opening 20. For five terms the sums 1, 3, 6, 10 and 15 total 35, also 5 × 6 × 7 ÷ 6.',
          [('2.21',2549,2555,'gacchāt'),('2.21',2573,2574,'21')],113,'gacca-', total=sum(n*(n+1)//2 for n in range(1,6)))
    entry('Yuga and the day of Brahmā', RES,
          'The gloss dvādaśabhiḥ fixes two sixes as twelve. Sūryadeva’s verse likewise lacks the stray 5. The count is 12 × 1,000 × 360 = 4,320,000 human years, agreeing with I.3. The next line assigns 1,008 such yugas to a day of Brahmā.',
          [('3.8',4854,4859,'dvādaśabhiḥ')],143,'dvi-5ṣaṭka', years=12*1000*360, residual=12*1000*360-c.SUN)
    entry('The 3,600 years and the author’s age', CON,
          'Vyatītāḥ and atītāḥ denote elapsed intervals. Sūryadeva places composition at age 23. The age points back to Kali year 3,600 − 23 = 3,577. With astronomical year −3101 as origin the nominal years are 499 and 476 CE. The verse supplies neither an exact birthday nor an independent Julian anchor.',
          [('3.10',4960,4966,'tryadhikā')],145, elapsed=60*60,birth_offset=60*60-23,year=epoch['age_23_year_from_selected_epoch'])
    entry('A rotating model sphere', RES,
          'The stray AB_2.22 splits the wooden sphere from the instruction to turn it. Someśvara explains both halves together and interprets kālasamam as a complete day and night. Sūryadeva also numbers the couplet 22 in the globe chapter. Retain the genuine II.22 separately.',
          [('4.22',6709,6716,'ahorātrasamam')],195,'AB_2.22', occurrences=text.count('AB_2.22'), verses=len(verses))
    entry('Latitude and colatitude', RES,
          'The nominative avalambakaḥ supplies the perpendicular leg, koṭiḥ. This supports the restored vowel in the segmented form avalambakas. With latitude 30°, use J(60°) = 2,978 for this leg and J(30°) = 1,719 for the other.',
          [('4.23',6727,6729,'avalambakaḥ')],196,'avalambaks', legs=[c.JYA[8],c.JYA[16]])
    entry('Gnomon at a given time', RES,
          'The dual gataśeṣayoḥ points to the elapsed and remaining parts of the day. Someśvara repeats both in the time units of his explanation. Sūryadeva’s verse confirms the single ṣ. The two branches measure time from opposite horizons.',
          [('4.28',6808,6812,'gataśeṣayoḥ')],206,'śeṣsayos')
    radii = [widths[1]*r/(2*m) for r in (c.R,3439)]
    solar = [sun*c.R/s for s in (459585,457585)]
    lunar = moon*c.R/m
    entry('Width of the shadow at the Moon', OPEN,
          'The full diameter is 798.671693 yojanas or 79.874139′. Its radius is 39.937070′. Śukla’s print reads 3,438 where the e-text has 3,439. The print already gives 689 and 800 | 19. Neither follows from the stated inputs. The calculation is settled, but the original numerals still need a folio comparison.',
          [('2.18',2423,2428,'aśītiviṣkambhatamomayena'),('4.39',7009,7014,'459585'),
           ('4.40',7025,7032,'800 | 19')],223, radii_arcmin=radii,solar_diameters_arcmin=solar,
          projection=diameters(event),
          lunar_diameter_arcmin=lunar, lunar_residual_if_sexagesimal=lunar-(31+10/60))
    entry('Orientation at contact', RES,
          'Someśvara expands the compound and specifies utkramajyā after multiplying the time by six. Sūryadeva also gives utkrama. For this reading use the versed sine from noon for solar events and from midnight for lunar events. Keep the other reading distinct when comparing traditions.',
          [('4.45',7084,7090,'utkramajyā')],230, angle_deg=30, versed=c.R-c.JYA[16], ordinary=c.JYA[8])
    entry('The name Āryabhaṭīya', RES,
          'The verse and repeated gloss agree on svāyambhuvam, referring to the earlier teaching associated with Svayambhū. The title names its exposition by Āryabhaṭa. Sūryadeva’s edition has satyam where this witness has nityam. Restoring the first word leaves that independent difference intact.',
          [('4.50',7276,7281,'svāyambhuvam')],236,'svāyambhuavam')
    entry('One exposition for two verses', RES,
          'Bhāskara explicitly announces āryāsūtradvayam, a pair of verses. The two numbered quotations precede one continuous explanation. Index each verse against the common passage, giving 121 verses and 120 distinct ranges.',
          [('2.32',3189,3191,'āryāsūtradvayam'),('2.33',3192,3194,'33')], verses=len(verses),ranges=len(data))
    entry('A repeated verse number', RES,
          'IV.5 closes the illumination passage. The next heading introduces the globe, and its exposition closes with 6. Sūryadeva’s text confirms the sequence. Use IV.6 as the link while retaining the duplicate 5 in the displayed source.',
          [('4.5',6406,6406,'5'),('4.6',6407,6411,'bhūgolaḥ'),('4.6',6435,6436,'6')],181)
    entry('Two separate closing passages', RES,
          'Someśvara names himself and says he condensed Bhāskara’s exposition. A second heading introduces a separate conclusion attributed to Bhāskara. Keep both colophons outside the root count. The second closing alone cannot establish the authorship of the intervening commentary.',
          [('4.50',7284,7289,'bhāskarotpāditā'),('4.50',7290,7296,'bhāskarasya')])
    if len(entries) != 22:
        raise ValueError('Expected 22 unique findings')
    return entries


if __name__ == '__main__':
    with investigation('variants', evidence=sys.argv[1:], backend='Python ABH_ROOT, fixed nodes',
                       station_backend='native', calendar='Julian UT', local_mean_east=75) as event:
        result = review(*map(Path,sys.argv[1:]),event)
        print(json.dumps(result,ensure_ascii=False,indent=2))
