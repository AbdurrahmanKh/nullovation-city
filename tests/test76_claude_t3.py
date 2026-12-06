"""Taking a task to Claude and T3 (0.3.4, from the city's UX inspection, journey J06, answered in City UX Inspection,
Round 2): the greyed T3 tile takes the focus and a tap and says why under the tiles (F6.5); its tooltip says what T3
is (F6.12), checked on a live tile in test53 and test55. Open T3 keeping a held send (F6.1) is checked in test56, with the T3 helper."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, DATA, TEST_CITY

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

folder = str(DATA / 'garden-folder')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: 'l-t3', label: '', url: {json.dumps(folder)}, icon: 'folder', shortcut: true }}); changed(p); }}""")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(600)
    pg.locator('#pvNextClaude').scroll_into_view_if_needed(); pg.click('#pvNextClaude'); pg.wait_for_timeout(400)
    tile = ev("() => { const t = document.querySelector('.oc-panel .oc-tile[data-kind=\"t3\"]'); return t && [t.tagName, t.classList.contains('off'), t.getAttribute('aria-disabled'), t.title]; }")
    ok(f'with no Claude folder, the T3 tile is greyed, a button that says it is off ({tile})', tile and tile[0] == 'BUTTON' and tile[1] and tile[2] == 'true' and 'Claude folder' in tile[3])
    ok('nothing under the tiles says why yet', ev("() => document.querySelector('#ocWhy').hidden"))
    ev("() => document.querySelector('.oc-panel .oc-tile[data-kind=\"t3\"]').focus()"); pg.wait_for_timeout(200)
    why = ev("() => { const e = document.querySelector('#ocWhy'); return [e.hidden, e.textContent]; }")
    ok(f'F6.5 focused, it says why under the tiles, as its tooltip does ({why[1]!r})', not why[0] and why[1] == tile[3] + '.')
    pg.screenshot(path=str(SHOTS / '760-t3-why.png'), clip=pg.query_selector('.oc-panel').bounding_box())
    ev("() => { const e = document.querySelector('#ocWhy'); e.hidden = true; }")
    pg.click('.oc-panel .oc-tile[data-kind="t3"]', force=True); pg.wait_for_timeout(200)
    ok('a tap or a click says it too, and sends nothing', not ev("() => document.querySelector('#ocWhy').hidden") and ev("() => document.querySelector('.oc-panel') !== null"))
    ok('the tile is described by the line, for a screen reader', ev("() => document.querySelector('.oc-panel .oc-tile[data-kind=\"t3\"]').getAttribute('aria-describedby')") == 'ocWhy')

    b.close()
print(errors or 'no console errors')
