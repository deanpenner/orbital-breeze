"""Plays through the pages in a browser at desktop and phone sizes; reports errors and overlaps.
Needs Python Playwright. Set CHROME_PATH to use an installed Chrome."""
import asyncio, os, pathlib
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZES = {'desktop': (1440, 860), 'phone': (390, 844), 'small phone': (360, 640)}
BANDS = """() => { const r = s => document.querySelector(s).getBoundingClientRect(), b = r('.bar'), m = r('#brief'), d = r('#dock');
  const kids = [...document.querySelectorAll('.bar a, .bar button, .bar summary')].filter(e => !e.closest('.menu-body')).map(e => e.getBoundingClientRect()).filter(q => q.width);
  const hit = kids.some((p, i) => kids.some((q, j) => j > i && p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 1 && q.top < p.bottom - 1));
  return { phone: innerWidth <= 760, header: hit, order: b.bottom <= m.top + 1 && m.bottom < d.top, wide: Math.max(document.documentElement.scrollWidth - innerWidth, document.querySelector('#dock').scrollWidth - innerWidth) }; }"""


async def bands(pg, where):
    b = await pg.evaluate(BANDS)
    assert not b['header'], f'{where}: header items overlap'
    assert b['wide'] <= 0, f'{where}: runs off the side by {b["wide"]}px'
    if b['phone']:
        assert b['order'], f'{where}: header, mission and controls overlap'


async def pull(pg, ok):
    """Drag the selected burn's bead forward until ok() holds."""
    g = await pg.evaluate('(() => { const a = Orbit.app; return a.view.burnGeometry(a.res.burns[a.S.sel]); })()')
    (x, y), d = g['tip'], g['d']
    await pg.mouse.move(x, y); await pg.mouse.down()
    done = False
    for i in range(1, 400):
        await pg.mouse.move(x + d[0] * i, y + d[1] * i)
        if await pg.evaluate(ok):
            done = True
            break
    await pg.mouse.up(); await pg.wait_for_timeout(500)
    return done


async def play(browser, size):
    w, h = SIZES[size]
    pg = await (await browser.new_context(viewport={'width': w, 'height': h})).new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    for page, count in [('index.html', 12), ('moon.html', 7), ('launch.html', 8)]:
        await pg.goto((ROOT / page).as_uri()); await pg.wait_for_timeout(600)
        for i in range(count):   # every mission lays out cleanly
            await pg.evaluate(f'Orbit.app.goTo({i})'); await pg.wait_for_timeout(120)
            await bands(pg, f'{size} {page} mission {i + 1}')
        await pg.evaluate('Orbit.app.goTo(0)'); await pg.wait_for_timeout(700)
        await pg.click('.menu summary'); assert await pg.is_visible('#unit-imperial')
        await pg.click('#unit-imperial'); await pg.click('#unit-metric'); await pg.click('.menu summary')
        if page == 'launch.html':
            b = await (await pg.query_selector('#dial')).bounding_box()
            await pg.mouse.move(b['x'] + 90, b['y'] + 46); await pg.mouse.down()
            await pg.mouse.move(b['x'] + 125, b['y'] + 60); await pg.mouse.move(b['x'] + 134, b['y'] + 90); await pg.mouse.up(); await pg.wait_for_timeout(300)
        else:
            assert await pull(pg, '!!(Orbit.app.chk && Orbit.app.chk.ok)'), f'{size} {page}: could not pull the first burn onto its target'
        assert await pg.is_visible('#onward'), f'{size} {page}: first mission not solved'
        await bands(pg, f'{size} {page} solved')
        await pg.click('#onward'); await pg.wait_for_timeout(200)
        if page != 'launch.html':
            await pg.click('#more'); await pg.click('#add'); await pg.click('#remove'); await pg.click('#undo'); await pg.click('#zoom-in'); await pg.click('#zoom-fit')
            await bands(pg, f'{size} {page} with every control'); await pg.click('#more')
        if page == 'moon.html':
            await pg.click('.inset[data-scene="moon"]'); assert await pg.evaluate('Orbit.app.S.scene') == 'moon'
        await pg.click('#play'); assert await pg.inner_text('#play') == 'Play'
    assert not errs, errs
    print('ok', size)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME_PATH'), args=['--no-sandbox'])
        for size, r in zip(SIZES, await asyncio.gather(*[play(b, s) for s in SIZES], return_exceptions=True)):
            if r: print('FAILED', size, repr(r)[:600])
        await b.close()

asyncio.run(main())
