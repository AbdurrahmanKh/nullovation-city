"""Setting up the city (0.3.8, from the city's UX inspection, journey J11, answered in City UX Inspection, Round 2): Edit
City on a phone closes the menu and brings it back (F11.2); Import backup names what goes and downloads a copy first
(F11.3); plain words (F11.8); Chrome and Edge on a computer (F11.11); Reset to defaults with Undo (F11.12); Traffic off
greys out what only shows with it (F11.17); Sound says what unlocks its controls (F11.18); the zoom's ends (F11.19); the
drop-ups say they open a list (F11.20). The data file's "Type where it is" (F11.23) is clicked in test10."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, DATA, TEST_CITY, open_settings, close_settings

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))
def page(b, init=None, **kw):
    ctx = b.new_context(accept_downloads=True, **kw); ctx.add_init_script(TEST_CITY)
    if init: ctx.add_init_script(init)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    return ctx, pg

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx, pg = page(b, viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ev = pg.evaluate
    toast = lambda: ev("() => document.querySelector('#toast').textContent")

    # ---------- F11.20: the drop-ups ----------
    a = ev("() => ['btnBubbles', 'btnLight', 'btnSound'].map(id => [document.getElementById(id).getAttribute('aria-haspopup'), document.getElementById(id).getAttribute('aria-expanded')])")
    ok(f'F11.20 Bubbles, Time of day and Sound say they open a list, closed ({a})', a == [['true', 'false']] * 3)
    pg.click('#btnBubbles'); pg.wait_for_timeout(200)
    ok('open, Bubbles says so', ev("() => document.getElementById('btnBubbles').getAttribute('aria-expanded')") == 'true')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- F11.19: the zoom's ends ----------
    for _ in range(8): pg.click('#zoomIn', force=True); pg.wait_for_timeout(120)
    pg.wait_for_timeout(500)
    ok(f'F11.19 at the closest zoom the plus greys out ({ev("() => document.querySelector(\'#zoomLevel\').textContent")})', ev("() => document.querySelector('#zoomIn').disabled") and not ev("() => document.querySelector('#zoomOut').disabled"))
    for _ in range(10): pg.click('#zoomOut', force=True); pg.wait_for_timeout(120)
    pg.wait_for_timeout(500)
    ok('at the farthest the minus does', ev("() => document.querySelector('#zoomOut').disabled") and not ev("() => document.querySelector('#zoomIn').disabled"))

    # ---------- Settings: Life ----------
    open_settings(pg, 'life')
    ok('F11.8 the sliders say normal beside 1x', ev("() => document.querySelector('#optStreetOut').textContent") == '1x, normal')
    pg.uncheck('#optTraffic'); pg.wait_for_timeout(200)
    d = ev("() => ['optCars', 'optWalkers', 'optStreet', 'optWalk', 'optCrowds'].map(id => document.getElementById(id).disabled)")
    ok(f'F11.17 Traffic off greys out Who is out, How many and Crowds ({d})', d == [True] * 5)
    pg.check('#optTraffic'); pg.wait_for_timeout(200)
    ok('and back on, they are live', ev("() => ['optCars', 'optStreet', 'optCrowds'].every(id => !document.getElementById(id).disabled)"))

    # F11.12: Reset to defaults, with Undo
    ev("() => Settings.set('street', 2)"); pg.uncheck('#optCars'); pg.wait_for_timeout(200)
    pg.click('#btnTabReset'); pg.wait_for_timeout(300)
    ok(f'F11.12 Reset to defaults says what it did, with Undo ({toast()})', toast() == 'Life is back to its defaults. Undo' and ev("() => DB.city.street") == 1 and ev("() => DB.city.cars") is True)
    pg.click('#toast .toast-act'); pg.wait_for_timeout(300)
    ok(f'Undo puts the tab back as it was ({toast()})', ev("() => [DB.city.street, DB.city.cars]") == [2, False] and toast() == 'Life is as it was.')
    ev("() => Settings.resetTab('life')")

    # F11.8: Look, City, Projects
    ev("() => Settings.showTab('look')"); pg.wait_for_timeout(200)
    ok('F11.8 Saver says what it is for', ev("() => [...document.querySelectorAll('#optMotion .set-choice')].find(b => b.textContent.includes('Saver')).title").startswith('Saver: smoother on battery'))
    ev("() => Settings.showTab('city')"); pg.wait_for_timeout(200)
    ok('Deal again is Shuffle where props stand', ev("() => document.querySelector('#btnDeal').textContent") == 'Shuffle where props stand')
    ev("() => Settings.showTab('projects')"); pg.wait_for_timeout(200)
    ok('rest days speak of a building\'s pace', "a building's pace" in ev("() => document.querySelector('.set-page[data-tab=\"projects\"]').textContent"))

    # F11.18: Sound
    ev("() => Settings.showTab('sound')"); pg.wait_for_timeout(200)
    ev("() => Settings.set('sound', 'off')"); pg.wait_for_timeout(200)
    ok(f'F11.18 No sound: a line says what unlocks the volumes ({ev("() => document.querySelector(\'#volNote\').textContent")})',
       not ev("() => document.querySelector('#volNote').hidden") and ev("() => document.querySelector('#volNote').textContent") == 'Pick Events only or All sounds to set these.'
       and ev("() => document.querySelector('#oftenNote').textContent") == 'Pick All sounds to set how often.')
    ev("() => Settings.set('sound', 'events')"); pg.wait_for_timeout(200)
    ok('Events only: City sounds', ev("() => document.querySelector('#volNote').textContent") == 'Pick All sounds to set City sounds.')
    ev("() => Settings.set('sound', 'all')"); pg.wait_for_timeout(200)
    ok('All sounds: no line', ev("() => document.querySelector('#volNote').hidden"))
    pg.screenshot(path=str(SHOTS / '800-settings-sound.png'))
    close_settings(pg)

    # ---------- F11.3: Import backup ----------
    data = json.loads(ev("() => JSON.stringify({ app: 'nullovation-city', version: 3, world: DB.world, city: DB.city, leaders: DB.leaders, projects: DB.projects.slice(0, 1) })"))
    (DATA / 'settings-import.json').write_text(json.dumps(data), encoding='utf-8')
    pg.set_input_files('#fileImport', str(DATA / 'settings-import.json')); pg.wait_for_timeout(400)
    body = ev("() => document.querySelector('#cfBody').textContent")
    ok(f'F11.3 the question names what goes ({body})', body == 'This replaces your 2 projects, 3 leaders, the map and the city’s settings with the backup’s 1 project. A copy of this city downloads first, so you can bring it back.')
    with pg.expect_download() as dl:
        pg.click('.confirm-actions .btn-danger')
    f = dl.value
    ok(f'and a copy of this city downloads before it is replaced ({f.suggested_filename})', f.suggested_filename.startswith('nullovation-city-backup-before-import-') and len(json.load(open(f.path(), encoding='utf-8'))['projects']) == 2)
    pg.wait_for_timeout(800)
    ok('then the city is replaced', ev("() => DB.projects.length") == 1)
    ctx.close()

    # ---------- F11.11: no file picker ----------
    ctx, pg = page(b, init="delete window.showSaveFilePicker; delete window.showDirectoryPicker;", viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ev = pg.evaluate
    open_settings(pg, 'saving')
    t = ev("() => [document.querySelector('#fileBox').textContent, document.querySelector('#backupBox').textContent]")
    ok(f'F11.11 with no file picker: Chrome and Edge on a computer, and what to do here ({t})',
       'Keeping a data file works in Chrome and Edge on a computer. Here, use Export backup.' in t[0] and 'Daily backups work in Chrome and Edge on a computer. Here, use Export backup.' in t[1])
    ctx.close()

    # ---------- F11.2: Edit City on a phone ----------
    ctx, pg = page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ev = pg.evaluate
    pg.tap('#menuToggle'); pg.wait_for_timeout(300)
    pg.tap('#btnOpenSettings'); pg.wait_for_timeout(300)
    ev("() => Settings.showTab('city')"); pg.wait_for_timeout(200)
    pg.tap('#btnEditCity'); pg.wait_for_timeout(400)
    st = ev("() => [MapView.editing(), document.querySelector('#menu').classList.contains('open')]")
    ok(f'F11.2 Edit City on a phone closes the menu, so its bar and arrows show ({st})', st == [True, False])
    done = ev("() => { const b = [...document.querySelectorAll('#editBar button')].find(b => /done/i.test(b.textContent)); const r = b.getBoundingClientRect(); return document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === b || b.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)); }")
    ok('its Done is in reach', done)
    pg.screenshot(path=str(SHOTS / '801-phone-edit-city.png'))
    ev("() => [...document.querySelectorAll('#editBar button')].find(b => /done/i.test(b.textContent)).click()"); pg.wait_for_timeout(400)
    st = ev("() => [MapView.editing(), document.querySelector('#menu').classList.contains('open'), Settings.isOpen()]")
    ok(f'Done brings the menu back on Settings ({st})', st == [False, True, True])
    b.close()
print(errors or 'no console errors')
