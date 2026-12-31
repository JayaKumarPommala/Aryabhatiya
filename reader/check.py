"""Offline Playwright smoke tests and numerical comparisons against the Python profile."""
import json
import os
import random
import sys
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from aryabhatiya import Engine,delta
from canon import LANKA_EAST

def numerics(page):
    engine = Engine()
    gen = random.Random(121)
    days = [0, -1183438125, 0.25, 123.75, 1860000.5]+[gen.uniform(-3000000,3000000) for _ in range(95)]
    data = page.evaluate('days=>days.map(chart)',days)
    worst = 0
    for d,rows in zip(days,data,strict=True):
        for p in rows:
            name = p['name']
            worst=max(worst,abs(delta(p['lon']-engine.longitude(name,d))),
                      abs(p['lat']-engine.latitude(name,d)),abs(p['speed']-engine.speed(name,d)))
    print("900 body states, max numerical residual",worst)
    assert worst<1e-7
    for lat,east in [(22.5,LANKA_EAST),(-35,150),(80,35),(-90,-120)]:
        for d in days[0:6]:
            actual=page.evaluate('args=>daylight(...args)',[d,lat,east])
            expected=engine.solar_day(d,lat,east)
            assert abs(actual['duration']-expected['daylight_hours'])<1e-5
            for hit,ref in zip(actual['hits'],expected['events'],strict=True):
                assert hit['type'].lower()==ref['event']
                assert abs(hit['hour']-ref['local_mean_hours'])<1e-5
    for start in [0,1860000]:
        obs=page.evaluate('d=>eclipses(d,730,22.5,LANKA_EAST)',start)
        expected=engine.eclipses(start,start+730,22.5,LANKA_EAST)
        for e,ref in zip(obs,expected,strict=True):
            assert e['kind']==ref['kind']
            assert abs(e['magnitude']-ref['magnitude'])<1e-6
            for t,r in zip(e['contacts'],ref['contacts'],strict=True):
                assert abs(t['jd']-r['jd_ut'])<1/86400
                assert t['above']==r['center_above_horizon']
        print(start,len(obs),"eclipses")
    assert page.evaluate("Math.abs(parseDate('-3101-02-18T00:57:08',false)) < 1/86400")

def run(browser,width):
    page = browser.new_page(viewport=dict(width=width,height=850))
    errors = []
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(7000)
    page.goto((ROOT/'index.html').as_uri())
    page.wait_for_function("typeof bh!=='undefined' && Object.keys(bh).length===120")
    assert page.evaluate("Object.values(bh).reduce((n,v)=>n+v[1].split('\\n').length,0)") == 7296
    assert page.evaluate("catalog.every(r=>r.translation&&r.explanation&&bh[r.commentaryStart][1]&&bh[r.commentaryStart][2])")
    assert page.locator('article .math').count()==110
    page.screenshot(path=f"/tmp/ab-reader-{width}.png")
    def go(key):
        page.evaluate("key=>location.hash=key",key)
        page.wait_for_function("k=>current===k",arg=key)
    for key in page.evaluate("menu.map(n=>n.hash.slice(1))"):
        go(key)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(key,width)
        assert page.evaluate("all('#pages>section:not([hidden]),#reading:not([hidden]) article:not([hidden])').length>0"),key
    for i,n in enumerate([13,33,25,50],1):
        go(f'ch{i}')
        assert page.locator('article:visible').count()==n
    go('commentaries')
    assert page.evaluate('catalog.every(r=>studyNotes(r).length>0) && register.length===490')
    assert page.locator('#commentRows .studyCard').count()==490
    page.fill('#commentQuery','2.5')
    assert '9,728' in page.locator('#commentRows').inner_text()
    page.select_option('#commentKind','Discrepancy')
    assert page.locator('#commentRows .studyCard').count()==1
    with page.expect_download() as dl:
        page.click('#saveFindings')
    selected=json.loads(dl.value.path().read_text())
    assert selected['ranges'][0]['start']==1342
    for route,expected in [('bhaskara',76),('somesvara',45),('commentary-index',121)]:
        go(route)
        assert page.locator('#commentRows tbody tr').count()==expected
    page.fill('#commentQuery','109243')
    page.locator('#commentRows a.cite[href="#c4.40"]').click()
    page.wait_for_function("selectedPassage?.id==='4.40'")
    assert '109243' in page.locator('#original').text_content()
    page.select_option('#sourceScript','sa')
    assert 'तमसः' in page.locator('#original').text_content()
    assert page.evaluate("catalog.every(r=>{showCommentPage('commentary-index',r);return $('original').textContent===bh[r.commentaryStart][2]})")
    go('commentary-issues')
    assert page.locator('#commentRows .decision').count()==22
    assert page.evaluate("new Set(reviewed.map(f=>f.review.id)).size===22")
    page.evaluate("all('#commentRows .witness').forEach(d=>d.open=true)")
    page.wait_for_function("all('#commentRows .readingLines').every(d=>d.textContent.length)")
    assert page.evaluate("""reviewed.every(f=>f.review.sources.every((s,i)=>
        document.querySelectorAll('#commentRows [data-review="'+f.review.id+'"] .readingLines')[i]
        .textContent.includes(s.phrase)))""")
    for status,n in [('Resolved',18),('Conditional',2),('Open',2)]:
        page.click('[data-status="'+status+'"]')
        assert page.locator('#commentRows .studyCard').count()==n
        assert page.locator('#commentRows [data-result="'+status+'"]').count()==n
    page.click('.auditData summary')
    assert page.locator('.auditData tbody tr').count()==15
    for code,counts,value in [('V04',[5,13],'LE08277'),('V17',[7,6],'79.874139')]:
        panel=page.locator(f'[data-review="{code}"] .eclipseEvidence')
        panel.locator('summary').click()
        assert value in panel.inner_text()
        assert [t.locator('tbody tr').count() for t in panel.locator('table').all()]==counts
        assert panel.locator('a[href^="https://archive.org/"]').count()>=3
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    opened=json.loads(dl.value.path().read_text())['entries']
    assert [f['review']['id'] for f in opened]==['V04','V17']
    page.click('[data-status=""]')
    page.fill('#commentQuery','V06')
    assert page.locator('#commentRows .studyCard').count()==1
    page.click('.auditData summary')
    assert page.locator('.auditData tbody tr').count()==5
    go('commentary-phases')
    assert page.locator('#commentIntro tbody tr').count()==3
    assert page.locator('#commentRows .phaseTrace').count()==5
    for panel in page.locator('#commentRows .phaseTrace').all():
        panel.locator('summary').click()
    assert 'Gokarṇa' in page.locator('#commentRows').inner_text()
    assert '−39.34' in page.locator('#commentRows').inner_text()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.fill('#commentQuery','LE08277')
    assert page.locator('#commentRows .studyCard').count()==1
    with page.expect_download() as dl:
        page.click('#saveFindings')
    case=json.loads(dl.value.path().read_text())['entries'][0]['phaseCase']
    assert case['id']=='LE08277' and not case['locations'][0]['contacts']
    go('commentary-sky')
    assert page.locator('#commentRows .studyCard').count()==7
    assert page.locator('#commentRows .studyCard a[href^="https://"]').count()==3
    assert page.locator('#skyAngles tbody tr').count()==6
    assert '10.341°' in page.locator('#skyAngles').inner_text()
    for i,value in enumerate(['3.089°','5.054°','5.388°'],1):
        page.select_option('#skyDay',str(i))
        assert value in page.locator('#skyAngles').inner_text()
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    exported=json.loads(dl.value.path().read_text())
    history=[entry for entry in exported['entries'] if entry['kind']=='Historical evidence']
    assert len(history)==3 and all(entry['source']['url'].startswith('https://') for entry in history)
    assert all(any(name in entry['title'] for entry in history) for name in ('Haridatta','Parameśvara','Saha and Lahiri'))
    sky=exported['sky']
    assert sky['scan']['days']==56354196 and sky['control_day']==sky['control']['elapsed']
    go('commentary-recent')
    assert page.locator('#commentRows .studyCard').count()==12
    assert page.locator('#recentRows button').count()==10
    page.select_option('#recentFilter','all')
    assert page.locator('#recentRows button').count()==49
    page.select_option('#recentFilter','extra')
    assert page.locator('#recentRows button').count()==2
    page.select_option('#recentYear','2025')
    assert page.locator('#recentTrace').is_hidden()
    page.select_option('#recentYear','2026')
    page.locator('#recentRows button').last.click()
    assert 'total · sunlit' in page.locator('#recentTrace').inner_text()
    page.select_option('#recentFilter','paired')
    assert '0.090′' in page.locator('#recentTrace').inner_text()
    page.locator('#recentRows button').last.click()
    assert '2026-08-27 23:32:51' in page.locator('#recentTrace').inner_text()
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.fill('#commentQuery','LE09706')
    assert page.locator('#commentRows .studyCard').count()==1
    with page.expect_download() as dl:
        page.click('#saveFindings')
    saved=json.loads(dl.value.path().read_text())
    assert saved['entries'][0]['eclipse']['nasa']['id']=='LE09706'
    assert len(saved['recent']['rows'])==49
    for ev in saved['recent']['rows']:
        if ev['site'] or (ev['body']=='LE' and ev['kind']):
            kind=page.evaluate("""e=>eclipses(e.ahargana-.5,1,...(e.site||[0,0]))[0]?.kind""",ev)
            assert kind==ev['kind'],(ev['k'],kind)
    go('commentary-drift')
    assert page.locator('#commentRows .studyCard').count()==18
    assert page.locator('.driftEpoch').count()==29
    assert page.locator('.driftCase').count()==10
    assert '2026 CE' in page.locator('#driftEpochTrace').inner_text()
    page.locator('.driftEpoch').first.click()
    assert '3102 BCE' in page.locator('#driftEpochTrace').inner_text()
    page.locator('.driftCase').last.click()
    assert 'extra-2026-09-11' in page.locator('#driftCaseTrace').inner_text()
    assert 'Reference node' in page.locator('#driftCaseTrace').inner_text()
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    drift=json.loads(dl.value.path().read_text())['drift']
    assert drift['sample_count']==531 and len(drift['cases'])==10
    assert drift['max_angular_closure']<2e-12
    go('commentary-pata')
    assert page.locator('#commentRows .studyCard').count()==20
    assert page.locator('.pataCase').count()==10
    assert 'No real solution' in page.locator('#pataTrace').inner_text()
    page.select_option('#pataMode','mean_control')
    assert 'Mean Moon (rejected)' in page.locator('#pataTrace').inner_text()
    page.select_option('#pataMode','individual')
    page.locator('.pataCase').last.click()
    assert 'extra-2026-09-11' in page.locator('#pataTrace').inner_text()
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==20
    assert report['pata']['phases']==49
    assert report['pata']['reference_stage_matches']['centre_only']==8
    assert report['pata']['reference_stage_matches']['centre_and_parallax']==10
    go('commentary-combined')
    assert page.locator('#commentRows .studyCard').count()==23
    assert page.locator('#combinedMode option').count()==24
    assert page.locator('.combinedCase').count()==10
    page.select_option('#combinedMode','eccentric/first_pass/linear/separate')
    assert 'REJECTED CONVERGENCE CONTROL' in page.locator('#combinedProfile').inner_text()
    page.locator('.combinedCase').nth(5).click()
    assert 'Expected Total; Total' in page.locator('#combinedTrace').inner_text()
    page.select_option('#combinedMode','eccentric/refined/linear/separate')
    assert 'Expected Total; Partial' in page.locator('#combinedTrace').inner_text()
    page.locator('.combinedCase').last.click()
    assert 'Native geographic witness' in page.locator('#combinedTrace').inner_text()
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==23
    assert report['combined']['classifications']==1176
    assert report['combined']['local_count']==48
    go('commentary-intersection')
    assert page.locator('#commentRows .studyCard').count()==18
    assert page.locator('.intersectionCase').count()==10
    assert 'No Earth observer' in page.locator('#commentIntro').inner_text()
    page.locator('.intersectionCase').nth(2).click()
    assert 'NO REAL MANDA SOLUTION' in page.locator('#intersectionTrace').inner_text().upper()
    page.select_option('#intersectionMode','linear')
    page.locator('.intersectionCase').nth(5).click()
    assert 'Expected Total; native Partial' in page.locator('#intersectionTrace').inner_text()
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==18
    assert report['intersection']['no_observer']
    assert report['intersection']['case_count']==10
    go('commentary-solarpattern')
    assert page.locator('#commentRows .studyCard').count()==20
    assert page.locator('.solarPatternCase').count()==10
    assert page.locator('#solarPatternHeld tbody tr').count()==25
    assert page.locator('#solarPatternSteps tbody tr').count()==49
    page.locator('.solarPatternCase').nth(2).click()
    assert 'NO REAL MANDA SOLUTION' in page.locator('#solarPatternTrace').inner_text().upper()
    page.select_option('#solarPatternMode','linear')
    page.locator('.solarPatternCase').nth(5).click()
    assert 'Expected Total; native Partial' in page.locator('#solarPatternTrace').inner_text()
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==20
    assert report['solarPattern']['profiles']['inverse']['held_count']=={'forced':22,'possible':3}
    assert report['solarPattern']['impossible_entire_rounding_interval']==14
    go('commentary-somesvara')
    assert page.locator('#commentRows .studyCard').count()==20
    assert page.locator('.observedCase').count()==10
    assert page.locator('#observedAll tbody tr').count()==49
    assert '48 / 49' in page.locator('#commentIntro').inner_text()
    page.locator('.observedCase').nth(0).click()
    assert 'Expected Total; native None; initialized Total.' in page.locator('#observedTrace').inner_text()
    page.select_option('#observedProfile','single_28')
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==20
    assert report['somesvara']['profiles']['weekly_28']['summary']['resolved']==10
    assert report['somesvara']['profiles']['weekly_28']['summary']['matches']==48
    go('commentary-reversesamskara')
    assert page.locator('#commentRows .studyCard').count()==9
    assert page.locator('.reverseCase').count()==10
    page.locator('.reverseCase').filter(has_text='LE09708').click()
    assert '51.285168' in page.locator('#reverseTrace').inner_text()
    assert '58.300' in page.locator('#reverseTrace').inner_text()
    page.select_option('#reverseProfile','root/baseline')
    assert 'partial' in page.locator('#reverseTrace').inner_text()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.reverseSamskaraCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==9
    assert report['reverse_samskara']['summaries']['recent']['profiles']['paramesvara/full']['matches']==49
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    go('commentary-eclipseresidual')
    assert page.locator('#commentRows .studyCard').count()==10
    assert page.locator('#residualProfile option').count()==11
    page.locator('.residualCase').filter(has_text='LE09708').click()
    assert '53.591' in page.locator('#residualTrace').inner_text()
    page.select_option('#residualPeriod','season_holdout')
    page.select_option('#residualProfile','finite_tangent')
    page.locator('.residualCase').filter(has_text='SE09559').click()
    assert 'Bracketed apex crossings' in page.locator('#residualTrace').inner_text()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.eclipseResidualCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==10
    assert report['eclipse_residual']['summary']['all']['hybrid_only']['matches']==146
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    go('commentary-pataepoch')
    assert page.locator('#commentRows .studyCard').count()==7
    assert 'Actual observing sites' in page.locator('#commentIntro').inner_text()
    assert '651/668' in page.locator('#commentIntro').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    assert json.loads(dl.value.path().read_text())['swissPataEpoch']['summary']['phase_count']==668
    go('commentary-gatiaudit')
    assert page.locator('#commentRows .studyCard').count()==6
    assert 'Instantaneous gati' in page.locator('#commentIntro').inner_text()
    assert '651/668' in page.locator('#commentIntro').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    assert json.loads(dl.value.path().read_text())['swissGatiAudit']['summary']['phase_count']==668
    go('commentary-parallaxplane')
    assert page.locator('#commentRows .studyCard').count()==6
    assert '651/668' in page.locator('#commentIntro').inner_text()
    assert 'Latitude decomposition' in page.locator('#commentIntro').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert report['swissParallaxPlaneAudit']['summary']['phase_count']==668
    assert report['swissNodeFactors']['summary']['cases']==17
    go('commentary-karnaapex')
    assert page.locator('#commentRows .studyCard').count()==6
    assert '651/668' in page.locator('#commentIntro').inner_text()
    assert '0.038489' in page.locator('#commentIntro').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    assert json.loads(dl.value.path().read_text())['swissKarnaApexAudit']['summary']['phase_count']==668
    go('commentary-ujjain')
    assert page.locator('#commentRows .studyCard').count()==6
    assert '23.18239' in page.locator('#commentIntro').inner_text()
    assert '651/668' in page.locator('#commentIntro').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    assert json.loads(dl.value.path().read_text())['swissUjjainAudit']['summary']['original_remaining']==17
    go('commentary-swisseclipsetrace')
    assert page.locator('#commentRows .studyCard').count()==6
    assert '651/668' in page.locator('#commentIntro').inner_text()
    assert '2015-04-04' in page.locator('#commentIntro').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    assert json.loads(dl.value.path().read_text())['swissEclipseTrace']['summary']['original_discrepancies']==20
    go('commentary-swissfull')
    assert page.locator('#commentRows .studyCard').count()==5
    assert page.locator('#swissPlanets tbody tr').count()==10
    assert page.locator('#swissFuturePhases tbody tr').count()==25
    page.select_option('#swissYear','all')
    assert page.locator('#swissPhases tbody tr').count()==668
    page.select_option('#swissCases','wrong')
    assert page.locator('#swissPhases tbody tr').count()==20
    page.select_option('#swissMetric','speed')
    assert 'Mercury' in page.locator('#swissPlanets').inner_text()
    with page.expect_download() as dl:
        page.click('#saveFindings')
    assert json.loads(dl.value.path().read_text())['swissFullScale']['summary']['validation_daily']==9862
    go('commentary-kaliforecast')
    assert page.locator('#commentRows .studyCard').count()==4
    assert '12.25' in page.locator('#commentIntro').inner_text()
    assert page.locator('#kaliForecastWindows tbody tr').count()==79
    page.select_option('#kaliForecastMetric','node_mean_sun')
    assert 'quadratic' in page.locator('#kaliForecastFit').inner_text()
    page.select_option('#kaliForecastYear','all')
    assert page.locator('#kaliForecastPhases tbody tr').count()==668
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert report['kaliDriftForecast']['summary']['phase_count']==668
    go('commentary-suryadeva')
    assert page.locator('#commentRows .studyCard').count()==4
    assert page.locator('.suryadevaCase').count()==74
    page.select_option('#suryadevaFilter','wrong')
    assert page.locator('.suryadevaCase').count()==6
    page.select_option('#suryadevaFilter','original')
    assert page.locator('.suryadevaCase').count()==4
    page.locator('.suryadevaCase').filter(has_text='2023-05-05').click()
    assert 'Vikṣepa' in page.locator('#suryadevaTrace').inner_text()
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert report['suryadevaEpoch']['summary']['phases']==74
    assert report['suryadevaEpoch']['summary']['profiles']['suryadeva_long']['matches']==68
    go('commentary-obliquity')
    assert page.locator('#commentRows .studyCard').count()==10
    assert page.locator('.obliquityCase').count()==4
    assert 'Date-dependent apakrama' in page.locator('#obliquityFocusHeading').inner_text()
    assert '19.5' in page.locator('#obliquityPole').inner_text()
    page.locator('#obliquityNode').press('Home')
    assert '28.500000' in page.locator('#obliquityPole').inner_text()
    page.select_option('#obliquityPeriod','lunar')
    assert page.locator('.obliquityCase').count()==74
    page.select_option('#obliquityPeriod','all')
    assert page.locator('.obliquityCase').count()==148
    page.locator('.obliquityCase').filter(has_text='LE09702').click()
    assert 'Extra |β|' in page.locator('#obliquityTrace').inner_text()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.obliquityCase')")
    assert page.locator('#lunarBoundaryHeading').is_visible()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.lunarBoundaryAudit')")
    go('commentary-jointsphuta')
    assert page.locator('.jointCase').count()==4
    assert 'First sphuṭa' in page.locator('#jointTrace').inner_text()
    page.select_option('#jointProfile','mean_circle_conditional')
    page.locator('.jointCase').filter(has_text='LE09702').click()
    assert 'penumbral / partial / penumbral' in page.locator('#jointTrace').inner_text()
    page.select_option('#jointPeriod','lunar')
    assert page.locator('.jointCase').count()==74
    page.select_option('#jointPeriod','all')
    assert page.locator('.jointCase').count()==148
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.jointSphutaCase')")
    go('commentary-firstsphuta')
    assert page.locator('.firstCase').count()==4
    assert 'First sphuṭa' in page.locator('#firstTrace').inner_text()
    page.select_option('#firstProfile','plane_orbit')
    page.locator('.firstCase').filter(has_text='LE09702').click()
    assert 'NASA / frozen / selected' in page.locator('#firstTrace').inner_text()
    page.select_option('#firstPeriod','lunar')
    assert page.locator('.firstCase').count()==74
    page.select_option('#firstPeriod','all')
    assert page.locator('.firstCase').count()==148
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.firstSphutaCase')")
    go('commentary-pipeline')
    assert 'coupled residuals' in page.locator('#couplingHeading').inner_text()
    assert 'revolution recurrence' in page.locator('#revolutionHeading').inner_text()
    assert 'conditional contact threshold audit' in page.locator('#karnaHeading').inner_text()
    assert 'manuscript apparatus, first longitude and penumbra' in page.locator('#manuscriptHeading').inner_text()
    assert '228 reference events' in page.locator('#lunarAxisHeading').inner_text()
    assert 'Kakṣā and yojana-karṇa' in page.locator('#kaksaKarnaHeading').inner_text()
    assert '798.671146' in page.locator('#commentIntro').inner_text()
    assert 'Lunar contact reverse engineering' in page.locator('#lunarInverseHeading').inner_text()
    assert 'Recorded lunar eclipses' in page.locator('#recentRecordedHeading').inner_text()
    assert 'Reverse engineering recorded lunar contacts' in page.locator('#observedPhaseHeading').inner_text()
    assert 'Observer-specific lunar reconstruction' in page.locator('#lunarObserverHeading').inner_text()
    assert 'Local clock, apakrama and joint contact constraints' in page.locator('#lunarFrameHeading').inner_text()
    assert '32.294' in page.locator('#lunarFrameHeading').evaluate("e=>e.parentElement.innerText")
    assert 'Relative gati and the four-contact constraint' in page.locator('#lunarGatiHeading').inner_text()
    assert '0.421888' in page.locator('#lunarGatiHeading').evaluate("e=>e.parentElement.innerText")
    assert 'Pre-syzygy displacement' in page.locator('#lunarDisplacementHeading').inner_text()
    assert '31.356' in page.locator('#lunarDisplacementHeading').evaluate("e=>e.parentElement.innerText")
    assert 'Four-case reverse-engineering decision' in page.locator('#lunarFocusHeading').inner_text()
    assert '592 fresh native' in page.locator('#lunarFocusHeading').evaluate("e=>e.parentElement.innerText")
    assert 'Longboat Key' in page.locator('#commentIntro').inner_text()
    assert '1.533' in page.locator('#commentIntro').inner_text()
    assert '05:09:15' in page.locator('#commentIntro').inner_text()
    assert '16.296' in page.locator('#commentIntro').inner_text()
    assert '1.074530' in page.locator('#commentIntro').inner_text()
    assert '1,237 lunar phases' in page.locator('#lunarMigrationHeading').inner_text()
    assert '1170/1237' in page.locator('#commentIntro').inner_text()
    assert 'all 222 lunar phases' in page.locator('#lunarSeasonalHeading').inner_text()
    assert '2023-09-29' in page.locator('#commentIntro').inner_text()
    assert 'All 1,332 profile evaluations' in page.locator('#commentIntro').inner_text()
    assert 'C. 224-A' in page.locator('#commentIntro').inner_text()
    assert '4/4 for the broad signed-source envelope' in page.locator('#commentIntro').inner_text()
    assert '2041-05' in page.locator('#commentIntro').inner_text()
    assert 'LE09702' in page.locator('#commentIntro').inner_text()
    assert page.locator('.pipelineCase').count()==4
    page.locator('.pipelineCase').filter(has_text='LE09702').click()
    assert 'penumbral / partial' in page.locator('#pipelineTrace').inner_text()
    page.select_option('#pipelineStep','outer_min')
    assert 'Shadow diameter' in page.locator('#pipelineState').inner_text()
    page.select_option('#pipelinePeriod','lunar')
    assert page.locator('.pipelineCase').count()==74
    page.select_option('#pipelinePeriod','all')
    assert page.locator('.pipelineCase').count()==148
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.pipelineCheckpoint')")
    # Restore the obliquity register before its existing export assertion.
    go('commentary-obliquity')


    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==10
    assert report['obliquity']['summary']['all']['rotated_matches']==144
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    go('commentary-solarmanda')
    assert page.locator('#commentRows .studyCard').count()==7
    assert page.locator('.solarMandaCase').count()==49
    assert '119,167,416,000' in page.locator('#commentIntro').inner_text()
    page.select_option('#solarMandaPeriod','all')
    assert page.locator('.solarMandaCase').count()==148
    page.locator('.solarMandaCase').filter(has_text='LE09708').click()
    assert 'Phase residual min' in page.locator('#solarMandaTrace').inner_text()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.solarMandaCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==7
    assert report['solar_manda']['summary']['all']['profiles']['combined']['class_matches']==144
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    go('commentary-meanclock')
    assert page.locator('#commentRows .studyCard').count()==7
    assert page.locator('.meanClockCase').count()==49
    assert '1872939' in page.locator('#commentIntro').inner_text()
    page.select_option('#meanClockPeriod','all')
    assert page.locator('.meanClockCase').count()==148
    page.locator('.meanClockCase').filter(has_text='LE09708').click()
    assert 'Fractional control residual min' in page.locator('#meanClockTrace').inner_text()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.meanClockCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==7
    assert report['mean_clock']['calendar']['dawns_checked']==1872939
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    go('commentary-lunarprojection')
    assert page.locator('#commentRows .studyCard').count()==8
    assert page.locator('#projectionProfile option').count()==5
    assert page.locator('.projectionCase').count()==8
    page.locator('.projectionCase').filter(has_text='LE09708').click()
    assert '27.377' in page.locator('#projectionTrace').inner_text()
    page.select_option('#projectionFilter','syzygy')
    assert page.locator('.projectionCase').count()==49
    page.select_option('#projectionPeriod','all')
    page.select_option('#projectionFilter','all')
    assert page.locator('.projectionCase').count()==296
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.lunarProjectionCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==8
    assert report['lunar_projection']['geocentric']['count']==49
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    go('commentary-latadeva')
    assert page.locator('#commentRows .studyCard').count()==8
    assert page.locator('.latadevaCase').count()==10
    page.locator('.latadevaCase').filter(has_text='LE09708').click()
    assert '2.441901' in page.locator('#latadevaTrace').inner_text()
    assert '58.300' in page.locator('#latadevaTrace').inner_text()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.latadevaCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==8
    assert report['latadeva']['physical_recent_unresolved']==10
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    go('commentary-tithiclock')
    assert page.locator('#commentRows .studyCard').count()==9
    assert page.locator('#tithiPhase option').count()==5
    page.select_option('#tithiYear','all')
    assert page.locator('.tithiCase').count()==296
    page.select_option('#tithiPhase','First quarter')
    assert page.locator('.tithiCase').count()==74
    page.locator('.tithiCase').first.click()
    assert 'First quarter' in page.locator('#tithiTrace').inner_text()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.tithiCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==9
    assert report['tithi_clock']['native_summary']['boundaries']==2372
    go('commentary-evection')
    assert page.locator('#commentRows .studyCard').count()==9
    assert page.locator('.evectionCase').count()==10
    assert page.locator('#evectionMethod option').count()==8
    page.locator('.evectionCase').filter(has_text='LE09708').click()
    assert '2.441901' in page.locator('#evectionTrace').inner_text()
    page.select_option('#evectionMethod','literal_latitude')
    assert '0.098020' in page.locator('#evectionTrace').inner_text()
    page.select_option('#evectionPeriod','transfer')
    assert page.locator('.evectionCase').count()==9
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.evectionCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==9
    assert report['evection']['summaries']['all']['full']['matches']==122
    go('commentary-grahananirnaya')
    assert page.locator('#commentRows .studyCard').count()==8
    assert page.locator('.grahanaCase').count()==10
    page.locator('.grahanaCase').filter(has_text='LE09708').click()
    assert '4.018549' in page.locator('#grahanaTrace').inner_text()
    page.select_option('#grahanaMethod','exact_jya')
    assert '0.016963' in page.locator('#grahanaTrace').inner_text()
    page.select_option('#grahanaPeriod','transfer')
    assert page.locator('.grahanaCase').count()==9
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.grahanaCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==8
    assert report['grahananirnaya']['summaries']['all']['table']['direction_agrees']==140
    go('commentary-nilakantha')
    assert page.locator('#commentRows .studyCard').count()==8
    assert page.locator('.nilCase').count()==10
    assert page.locator('#nilMethod option').count()==3
    page.locator('.nilCase').filter(has_text='LE09708').click()
    assert '4.018549' in page.locator('#nilTrace').inner_text()
    page.select_option('#nilMethod','table_slope')
    assert 'Iterated root error' in page.locator('#nilTrace').inner_text()
    page.select_option('#nilPeriod','transfer')
    assert page.locator('.nilCase').count()==9
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.nilCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==8
    assert report['nilakantha']['summaries']['recent']['cone']['matches']==39
    go('commentary-samskara')
    assert page.locator('#commentRows .studyCard').count()==10
    assert page.locator('.samskaraCase').count()==10
    assert page.locator('#samskaraProfile option').count()==10
    assert '25.653' in page.locator('#samskaraHistory').inner_text()
    page.select_option('#samskaraYear','1342')
    assert '38.435' in page.locator('#samskaraHistory').inner_text()
    page.locator('.samskaraCase').filter(has_text='LE09708').click()
    assert '0.896342' in page.locator('#samskaraTrace').inner_text()
    page.select_option('#samskaraProfile','jya/repeat_star')
    assert 'Physical UT' in page.locator('#samskaraTrace').inner_text()
    page.select_option('#samskaraPeriod','transfer')
    assert page.locator('.samskaraCase').count()==9
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.samskaraCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert report['samskara']['historical']['years'][1]['rounded_matches']==4
    go('commentary-mahabhaskariya')
    assert page.locator('#commentRows .studyCard').count()==12
    assert page.locator('.mbCase').count()==10
    assert page.locator('#mbProfile option').count()==24
    page.locator('.mbCase').filter(has_text='LE09708').click()
    assert '5.043398' in page.locator('#mbTrace').inner_text()
    page.select_option('#mbProfile','jya/distance/chord')
    assert '0.511336' in page.locator('#mbTrace').inner_text()
    page.select_option('#mbPeriod','transfer')
    assert page.locator('.mbCase').count()==9
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.mbCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['mahabhaskariya']['profiles'])==24
    go('commentary-pratyabda')
    assert page.locator('#commentRows .studyCard').count()==10
    assert page.locator('.pratyabdaCase').count()==10
    assert 'LE09706' in page.locator('#pratyabdaTrace').inner_text()
    page.locator('.pratyabdaCase').nth(5).click()
    assert 'LE09708' in page.locator('#pratyabdaTrace').inner_text()
    page.select_option('#pratyabdaPeriod','transfer')
    assert page.locator('.pratyabdaCase').count()==10
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.pratyabdaCase')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert report['pratyabda']['annual']['track_closure_checks']==41040
    go('commentary-epoch499')
    assert page.locator('#commentRows .studyCard').count()==8
    assert page.locator('.epoch499Case').count()==29
    assert 'Window 499 CE' in page.locator('#epoch499Trace').inner_text()
    page.locator('.epoch499Case[data-year="600"]').click()
    assert 'Window 600 CE' in page.locator('#epoch499Trace').inner_text()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.epoch499Window')")
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert report['epoch499']['comparison']['rank_499']==2
    go('commentary-seasonclock')
    assert page.locator('#commentRows .studyCard').count()==10
    assert page.locator('.seasonClockCase').count()==12
    assert 'LE09698' in page.locator('#seasonClockTrace').inner_text()
    page.select_option('#seasonClockPeriod','season_holdout')
    assert page.locator('#seasonClockRows tbody tr').count()==50
    page.select_option('#seasonClockAyana','Uttarāyaṇa')
    assert page.locator('#seasonClockRows tbody tr').count()>0
    page.select_option('#seasonClockYear','2025')
    assert page.locator('#seasonClockBoundaries tbody tr').count()==6
    page.locator('.seasonClockCase').nth(5).click()
    assert 'LE09703' in page.locator('#seasonClockTrace').inner_text()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.seasonClockCase')")
    go('commentary-contactclock')
    assert page.locator('#commentRows .studyCard').count()==9
    assert page.locator('.contactClockCase').count()==8
    assert 'No umbral contact' in page.locator('#contactClockTrace').inner_text()
    page.locator('.contactClockCase').nth(1).click()
    assert 'LE09699' in page.locator('#contactClockTrace').inner_text()
    page.select_option('#contactClockPeriod','recent')
    assert page.locator('#contactClockRows tbody tr').count()==49
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.contactClockCase')")
    go('commentary-kalistate')
    assert page.locator('#commentRows .studyCard').count()==9
    assert page.locator('.kaliStateCase').count()==9
    assert 'Unresolved discrepancy' in page.locator('#kaliStateTrace').inner_text()
    assert '62.32780586' in page.locator('#kaliStateTrace').inner_text()
    page.select_option('#kaliStateFilter','all')
    assert page.locator('.kaliStateCase').count()==49
    page.select_option('#kaliStatePeriod','recent')
    page.select_option('#kaliStateFilter','disagree')
    assert page.locator('.kaliStateCase').count()==10
    page.locator('.kaliStateCase').first.click()
    assert page.evaluate("historyLog.some(r=>r.stage==='commentary.kaliStateCase')")
    go('commentary-refinement')
    assert page.locator('#commentRows .studyCard').count()==10
    assert page.locator('.refinementCase').count()==5
    assert page.locator('#refinementAll tbody tr').count()==49
    assert '49 / 49' in page.locator('#commentIntro').inner_text()
    assert 'screened None' in page.locator('#refinementTrace').inner_text()
    page.select_option('#refinementPeriod','transfer')
    assert page.locator('.refinementCase').count()==4
    page.locator('.refinementCase').nth(2).click()
    assert 'Unresolved discrepancy.' in page.locator('#refinementTrace').inner_text()
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())
    assert len(report['entries'])==10
    assert report['refinement']['profiles']['contact_screen_linear']['summary']['matches']==49
    assert report['refinement']['transfer']['contact_screen_linear']['summary']['matches']==48
    assert len(report['dailySweep']['profiles'])==48
    go('commentary-history')
    assert page.locator('#commentRows .studyCard').count()==8
    assert '45 of 45' in page.locator('#commentIntro').inner_text()
    for mode,count in [('all',12),('broad',3),('strict',1),('nights',1)]:
        page.select_option('#originMode',mode)
        assert page.locator('#originRows tbody tr').count()==count
        assert '18 Feb 3102 BCE' in page.locator('#originRows').inner_text()
    page.evaluate("all('#commentIntro details').forEach(n=>n.open=true)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert '357°1′0″' in page.locator('#commentIntro').inner_text()
    with page.expect_download() as dl:
        page.click('#saveFindings')
    report=json.loads(dl.value.path().read_text())['history']
    assert report['report']['matched']==45 and report['origin']['strict']==[588466]
    go('commentary-epoch')
    assert page.locator('#commentIntro details tbody tr').count()==13
    assert page.evaluate("$('kaliDate').value===chicagoDate()")
    page.click('#kaliExample')
    assert page.locator('#kaliElapsed').inner_text()=='1,872,937'
    assert page.evaluate('dayResult.zero===588466 && dayResult.weekday==="Monday"')
    page.fill('#kaliDate','2026-12-29')
    assert page.locator('#kaliElapsed').inner_text()=='1,872,938'
    page.fill('#kaliDate','1467-03-15')
    assert page.locator('#kaliElapsed').inner_text()=='1,668,478'
    with page.expect_download() as dl:
        page.click('#saveFindings')
    assert json.loads(dl.value.path().read_text())['backtrack']['interval']==0
    page.click('#kaliToday')
    assert page.evaluate("$('kaliDate').value===chicagoDate()")
    go('commentary-checks')
    go('diagnostics')
    with page.expect_download() as dl:
        page.click('#export')
    logged=json.loads(dl.value.path().read_text())['historyLog']
    assert all(row['utc'] and row['session'] for row in logged)
    for stage in ('commentary.combinedAudit','commentary.combinedCase','commentary.combinedMode','commentary.intersectionAudit','commentary.intersectionCase','commentary.intersectionMode','commentary.solarPatternAudit','commentary.solarPatternCase','commentary.solarPatternMode','commentary.somesvaraAudit','commentary.somesvaraCase','commentary.somesvaraProfile','commentary.refinementAudit','commentary.refinementCase','commentary.refinementPeriod'):
        assert any(row['stage']==stage for row in logged)
    for stage in ('commentary.pataAudit','commentary.pataCase','commentary.pataMode'):
        assert any(row['stage']==stage for row in logged)
    assert any(row['stage']=='commentary.driftAudit' for row in logged)
    assert any(row['stage']=='commentary.driftCase' for row in logged)
    assert any(row['stage']=='commentary.driftEpoch' for row in logged)
    assert any(row['stage']=='commentary.recentScan' for row in logged)
    assert max(abs(row['data']['phase_residual_deg']) for row in logged if row['stage']=='commentary.recentCase')<1e-6
    assert any(row['stage']=='commentary.history' for row in logged)
    assert any(row['stage']=='commentary.originFilter' and row['data']['mode']=='nights' for row in logged)
    assert any(row['stage']=='commentary.skySearch' for row in logged)
    assert all(abs(row['data']['expected']-row['data']['maximum'])<1e-6
               for row in logged if row['stage']=='commentary.sky')
    assert any(row['stage']=='commentary.phaseTrace' for row in logged)
    assert any(row['stage']=='commentary.variants' for row in logged)
    assert any(row['stage']=='commentary.evidence' for row in logged)
    checks=next(row['data']['report'] for row in logged if row['stage']=='commentary.calculations')
    assert any(r['residual']==-8000 and r['verse']=='2.5' for r in checks)
    assert all(abs(r['residual'])<1e-8 for r in checks if r['verse'] not in ('2.5','4.39','4.40'))
    assert any(r['verse']=='4.40' and 109<r['residual']<110 for r in checks)
    assert not any(r['level']=='error' for r in logged)
    page.click('#clear')
    assert page.evaluate("historyLog.length===0")
    go('corpus')
    for q,minimum in [('4.38',1),('चन्द्र',4),('grahana',2),('triangle',3)]:
        page.locator('#search').fill(q)
        assert page.locator('article:visible').count()>=minimum,q
    page.locator('#search').fill('')
    page.locator('#author').select_option('Someśvara')
    assert page.locator('article:visible').count()==45
    page.locator('#author').select_option('')
    page.locator('#field').select_option('comm')
    page.locator('#search').fill('109243')
    assert page.locator('[id="v4.40"]').is_visible()
    page.locator('#search').fill('')
    page.locator('#expand').click()
    page.wait_for_function("all('.passage').length===242")
    assert page.evaluate('all(".comm").every(e=>e.querySelector("[lang=sa-Latn]").textContent===bh[e.dataset.line][1])')
    page.locator('#view').select_option('iast')
    assert not page.locator('.dev:visible').count()
    page.locator('#larger').click()
    page.locator('#expand').click()
    go('wheel')
    page.locator('#nextDay').click()
    assert page.evaluate("activeDay===1")
    page.locator('#zero').click()
    go('gola')
    page.locator('#scan').click()
    assert page.locator('#eclipses tbody tr').count()==2
    go('parallel')
    page.locator('#benchmark').click()
    assert '63.75' in page.locator('#offset').inner_text()
    go('observations')
    page.fill('#riseS','2025-01-29T07:11:00+05:30')
    page.fill('#riseM','2025-01-29T07:14:00+05:30')
    page.fill('#riseT','29')
    page.fill('#riseTol','5')
    page.click('#assess')
    assert 'Candidate' in page.locator('#delay').inner_text()
    if width<900:
        page.locator('#menu').click()
    page.locator('#filter').fill('arithmetic')
    page.locator('nav [href="#arithmetic"]').click()
    page.wait_for_function("current==='arithmetic'")
    assert page.locator('#findings .box:visible').count()==2
    if width>900:
        numerics(page)
    assert not errors,errors
    print(width,"passed")
    page.close()

with sync_playwright() as api:
    browser=api.chromium.launch(executable_path=os.environ.get('CHROME') or which('chromium'))
    for width in [1280,390]:
        run(browser,width)
    browser.close()
