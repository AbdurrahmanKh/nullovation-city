"""Starting a project and planting it (0.3.1, from the city's UX inspection, journey J03, answered in City UX Inspection,
Round 2): Next with no name, or a name already in the city, says so under the field (F3.9, F3.8); closing the picker
goes back to the name (F3.3); the arrow keys and Enter plant (F3.1); Download's tooltip (F3.13) and the upload errors'
words (F3.14)."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, fixture, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    hint = lambda: ev("() => { const e = document.querySelector('#newHint'); return [e.textContent, e.classList.contains('bad')]; }")
    focus = lambda: ev("() => document.activeElement && document.activeElement.id")

    # ---------- F3.9 and F3.8: what is wrong with Next ----------
    pg.click('#btnNew'); pg.wait_for_timeout(200)
    ok(f'the name step opens with its line ({hint()})', hint() == ['Name it, pick its building, then plant it on the map.', False])
    pg.press('#newName', 'Enter'); pg.wait_for_timeout(200)
    ok(f'F3.9 Enter with no name says so under the field, the focus kept ({hint()})', hint() == ['Give it a name first.', True] and focus() == 'newName')
    pg.click('#newNext'); pg.wait_for_timeout(200)
    ok('Next with no name says so too, and opens no picker', hint() == ['Give it a name first.', True] and not ev("() => Panel.isOpen()"))
    pg.type('#newName', 'g'); pg.wait_for_timeout(100)
    ok('typing brings the line back', hint() == ['Name it, pick its building, then plant it on the map.', False])
    pg.fill('#newName', 'garden PLANNER'); pg.press('#newName', 'Enter'); pg.wait_for_timeout(200)
    ok(f'F3.8 a name already in the city, any case, is refused under the field ({hint()})',
       hint() == ['garden PLANNER is already in the city. Give it another name.', True] and not ev("() => Panel.isOpen()") and focus() == 'newName')
    pg.screenshot(path=str(SHOTS / '730-name-taken.png'), clip={'x': 0, 'y': 0, 'width': 300, 'height': 220})
    ok('and nothing is planted', ev("() => DB.projects.length") == 2)

    # ---------- F3.3: closing the picker goes back to the name ----------
    pg.fill('#newName', 'Bakery'); pg.press('#newName', 'Enter'); pg.wait_for_timeout(400)
    ok('a new name opens the picker', ev("() => Panel.isOpen()") and pg.is_visible('.pick-card'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    st = ev("() => [Panel.isOpen(), !document.querySelector('#newWrap').hidden, document.querySelector('#newName').value, document.activeElement.id]")
    ok(f'F3.3 Esc in the picker goes back one step: the name step, the name still in it, the focus there ({st})', st == [False, True, 'Bakery', 'newName'])
    pg.press('#newName', 'Enter'); pg.wait_for_timeout(400)
    pg.click('.modal.panel .fv-actions button'); pg.wait_for_timeout(300)
    st = ev("() => [Panel.isOpen(), !document.querySelector('#newWrap').hidden, document.querySelector('#newName').value, document.activeElement.id]")
    ok(f'the picker\'s x does the same ({st})', st == [False, True, 'Bakery', 'newName'])

    # ---------- F3.1: planting from the keyboard ----------
    pg.press('#newName', 'Enter'); pg.wait_for_timeout(400)
    pg.focus('.pick-card[data-id="worksite"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    ok('a building picked from the keyboard: planting, the name step gone, no aim yet',
       ev("() => MapView.placing()") and ev("() => document.querySelector('#newWrap').hidden") and ev("() => MapView._aim()") is None)
    ok('the banner says the keys', 'or pick one with the arrow keys and Enter' in ev("() => document.querySelector('#banner').textContent"))
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    first = ev("() => MapView._aim()")
    free = ev("() => freePlots().map(t => t.u + ',' + t.v)")
    ok(f'the first arrow aims at a free plot ({first})', first is not None and f"{first['u']},{first['v']}" in free)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(500)
    second = ev("() => MapView._aim()")
    ok(f'the next arrow moves the aim to another free plot ({first} to {second})', second is not None and second != first and f"{second['u']},{second['v']}" in free)
    pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(500)
    third = ev("() => MapView._aim()")
    ok(f'and another arrow moves it on ({third})', third is not None and third != second and f"{third['u']},{third['v']}" in free)
    pg.screenshot(path=str(SHOTS / '731-plant-aim.png'))
    pg.keyboard.press('Enter'); pg.wait_for_timeout(900)
    np = ev("() => { const p = DB.projects.find(p => p.name === 'Bakery'); return p && [p.plot.u, p.plot.v, p.generic]; }")
    ok(f'Enter plants it where it aims ({np})', np == [third['u'], third['v'], 'worksite'] and not ev("() => MapView.placing()"))
    ev("() => FullView.close()"); pg.wait_for_timeout(300)

    # Enter with no aim yet aims first; Esc still cancels
    ev("() => MapView.startPlace('Cafe', 'kiosk')"); pg.wait_for_timeout(300)
    ev("() => document.activeElement.blur()")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok('Enter with no aim aims at a free plot rather than planting blind', ev("() => MapView.placing()") and ev("() => MapView._aim()") is not None and ev("() => DB.projects.length") == 3)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc still cancels planting', not ev("() => MapView.placing()") and ev("() => DB.projects.length") == 3)

    # ---------- F3.13 and F3.14: the Building panel ----------
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    ok('F3.13 Download\'s tooltip promises no GIF', pg.get_attribute('button[aria-label="Download the building"]', 'title') == 'Download the building')
    pg.click('.pv-scene'); pg.wait_for_timeout(400)
    toast = lambda: ev("() => document.querySelector('#toast').textContent")
    pg.set_input_files('#pvSide input[type=file]', fixture('test.jpg')); pg.wait_for_timeout(500)
    ok(f'F3.14 a JPEG is refused in the panel\'s words ({toast()})', toast() == 'Your art needs to be a PNG, or a GIF for a live building.')
    pg.set_input_files('#pvSide input[type=file]', fixture('test-wide.png')); pg.wait_for_timeout(700)
    ok(f'F3.14 so is a wide picture ({toast()})', toast() == 'This image is 700 px wide. Building art is 256 px wide (128 works too): export it at its own pixel size.')
    b.close()
print(errors or 'no console errors')
