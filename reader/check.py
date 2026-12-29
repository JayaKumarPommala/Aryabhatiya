"""Optional offline UI checks. Requires Playwright and a Chromium installation."""
import os
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright

with sync_playwright() as api:
    browser = api.chromium.launch(executable_path=os.environ.get("CHROME") or which("chromium"))
    for width in [1280,390]:
        page = browser.new_page(viewport=dict(width=width,height=850))
        errors = []
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(Path(__file__).resolve().parents[1].joinpath('index.html').as_uri())
        page.wait_for_function("document.querySelector('#status').textContent.length>0")
        page.screenshot(path=f"/tmp/ab-reader-{width}.png")
        assert page.locator("article").count()==121
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        for i,n in enumerate([13,33,25,50],1):
            page.locator(f'a[href="#ch{i}"]').click()
            assert page.locator(f'#ch{i} article').count()==n
            assert page.locator(f'#ch{i}').bounding_box()['y']<50
        page.locator('#search').fill('4.38')
        assert page.locator('article:visible').count()==1
        page.locator('#search').fill('चन्द्र')
        assert page.locator('article:visible').count()>3
        page.locator('#search').fill('grahana')
        assert page.locator('article:visible').count()>=2
        page.locator('#view').select_option('iast')
        assert not page.locator('.dev:visible').count()
        page.locator('a[href="#ch1"]').click()
        assert page.locator('article:visible').count()==121
        page.locator('#larger').click()
        assert not errors,errors
        print(width,"reader passed")
    browser.close()
