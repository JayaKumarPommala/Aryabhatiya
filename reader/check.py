"""Offline Playwright smoke tests and numerical comparisons against the Python profile."""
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
    page.wait_for_function("Object.keys(bh).length===120")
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
