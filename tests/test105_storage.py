"""Where the city is kept (1.0.17, his emergency of 25 December 2026: "Saving failed because browser storage is full").
The city moved from localStorage, a box of 5 MB that every page of the same address shares and the Decision Wizard had
filled, into IndexedDB. Checked: the move, and the box freed; saving with the box full to its last character; the last
change before a reload or a close, twenty times; which city wins when the box holds one too; another tab following; a
save that fails, its words and the tries after it; a browser without IndexedDB; a city that cannot be opened, never
replaced by a new one; and Storage use in Settings, Saving."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:900] + ')'))

BOX = "() => localStorage.getItem('nullovation-city:v1')"
READY = "() => typeof DB !== 'undefined' && DB.projects.length > 0 && !!document.querySelector('#count').textContent"
# the Decision Wizard's rounds, up to the last character the box takes
FILL = """() => { let n = 0; for (const size of [500000, 100000, 10000, 1000, 100, 10, 1]) for (;;) {
  try { localStorage.setItem('decision-wizard-round-r' + (n++), 'x'.repeat(size)); } catch (e) { localStorage.removeItem('decision-wizard-round-r' + (n - 1)); break; } }
  let c = 0; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); c += k.length + localStorage.getItem(k).length; } return c; }"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def city(*scripts, quiet=True):
        ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        for s in scripts: ctx.add_init_script(s)
        pg = ctx.new_page()
        if quiet:
            pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        return ctx, pg
    def go(pg):
        pg.goto(FILE); pg.wait_for_function(READY, timeout=20000)
    disk = lambda pg: json.loads(pg.evaluate("() => Store._test.text()"))
    names = lambda c: sorted(x['name'] for x in c['projects'])

    # ---------- the move ----------
    ctx, pg = city(TEST_CITY); go(pg); js = pg.evaluate
    ok('a city from before 1.0.17 opens as it was', names({'projects': js("() => DB.projects.map(p => ({ name: p.name }))")}) == ['Garden planner', 'Nullovation City'])
    ok('it moved into IndexedDB', names(disk(pg)) == ['Garden planner', 'Nullovation City'])
    ok('and out of the box, which says where it went', js(BOX) is None and js("() => localStorage.getItem('nullovation-city:home')") == 'db')
    js("() => { DB.projects[0].name = 'Renamed'; persistNow(); }"); pg.reload(); pg.wait_for_function(READY)
    ok('a reload reads it from there', js("() => DB.projects[0].name") == 'Renamed' and js("() => Store.origin()") == 'db')

    # ---------- the box full, as the wizard filled it ----------
    n = js(FILL)
    ok(f'the box is full to its last character ({n})', n > 5 * 1024 * 1024 - 60, n)
    js("() => { for (let i = 0; i < 75; i++) DB.projects[0].notes.push({ id: uid('n'), title: 'Long ' + i, text: 'y'.repeat(4000), at: Date.now() }); changed(DB.projects[0]); }")
    ok('the city still saves, with nothing said under the logo', until(pg, lambda: len(disk(pg)['projects'][0]['notes']) == 75) and pg.is_hidden('#saveAlert') and js("() => Store.settled()"))
    pg.reload(); pg.wait_for_function(READY)
    ok('and opens again whole', js("() => DB.projects[0].notes.filter(x => x.text.length === 4000).length") == 75)
    open_settings(pg, 'saving'); pg.wait_for_timeout(400)
    txt = pg.text_content('#storageBox')
    ok('Storage use names the box and who fills it', 'shared with this site\'s other pages, such as the Decision Wizard: 5.0 MB' in txt and 'That box is nearly full. The city is safe outside it' in txt, txt)
    pg.locator('#storageBox').scroll_into_view_if_needed(); pg.screenshot(path=str(SHOTS / '1050-storage-full-box.png'), clip={'x': 0, 'y': 0, 'width': 340, 'height': 900})
    js("() => { for (const k of Object.keys(localStorage)) if (k.startsWith('decision-wizard-')) localStorage.removeItem(k); Settings.refresh(); }"); pg.wait_for_timeout(300)
    txt = pg.text_content('#storageBox')
    ok('with the box free again it says how small the settings are', 'of the 5 MB a site gets for them' in txt and 'nearly full' not in txt and 'The city: 3' in txt, txt)
    pg.screenshot(path=str(SHOTS / '1051-storage-use.png'), clip={'x': 0, 'y': 0, 'width': 340, 'height': 900})

    # ---------- the last change before the page goes ----------
    js("() => { for (let i = 0; i < 225; i++) DB.projects[0].notes.push({ id: uid('n'), title: 'Arabic ' + i, text: 'م'.repeat(4000), at: Date.now() }); persistNow(); }"); js("() => Store.settled()")   # as big as his city, 1.2 million letters
    lost = []
    for i in range(20):
        js(f"() => {{ DB.projects[1].description = 'Change {i}'; {'changed(DB.projects[1])' if i % 2 else 'persistNow()'}; }}")
        if i % 4 == 3:
            pg.close(); pg = ctx.new_page(); js = pg.evaluate; go(pg)
        else: pg.reload(); pg.wait_for_function(READY)
        if js("() => DB.projects[1].description") != f'Change {i}': lost.append(i)
    ok('twenty changes, each made the moment before a reload or a close, are all there after', not lost, lost)
    js("() => Store.settled()")
    ok('and the box is left empty', js(BOX) is None)

    # ---------- which city wins when the box holds one too ----------
    text = js("() => Store._test.text()")
    def boxed(change, saved_at=None):
        """Leaves a city in the box while no city is open, as a page closing or an older version would, then opens it."""
        d = json.loads(text); change(d)
        if saved_at: d = {'savedAt': saved_at, **d}
        pg.goto('about:blank'); pg.goto(FILE.replace('index.html', 'src/VERSION'))
        js("t => localStorage.setItem('nullovation-city:v1', t)", json.dumps(d, ensure_ascii=False)); go(pg)
        return js("() => DB.projects.map(p => p.name)")
    now = js("() => Date.now()")
    def rename(name, at=None):
        def f(d):
            d['projects'][0]['name'] = name
            if at: d['projects'][0]['updatedAt'] = at
        return f
    first = json.loads(text)['projects'][0]['name']
    ok('one left by a page closing on a save is taken when it is the newer', boxed(rename('Closed on a save'), now + 60000)[0] == 'Closed on a save' and js(BOX) is None)
    text = js("() => Store._test.text()")
    ok('and dropped when the save had landed', boxed(rename('Older'), now - 9e6)[0] == 'Closed on a save' and js(BOX) is None)
    ok('one from a tab still on an older version is taken when this city changed there since', boxed(rename('From the old tab', now + 120000))[0] == 'From the old tab' and js(BOX) is None)
    text = js("() => Store._test.text()")
    ok('and dropped when it is behind', boxed(rename('Behind', now - 9e6))[0] == 'From the old tab')
    def other(d): d['projects'] = [{**d['projects'][1], 'id': 'p-new', 'name': 'A new city', 'updatedAt': now + 9e6}]
    ok('another city there, made new by an older version, never takes its place', sorted(boxed(other)) == names(json.loads(text)))
    ok('it is put aside, not thrown away', js("async () => JSON.parse((await Store._test.aside()).text).projects[0].name") == 'A new city')

    # ---------- another tab ----------
    p2 = ctx.new_page(); p2.on('pageerror', lambda e: errors.append(str(e))); go(p2)
    p2.evaluate("() => { DB.projects[1].description = 'From the second tab'; changed(DB.projects[1]); }")
    ok('another tab follows a save', until(pg, lambda: js("() => DB.projects[1].description") == 'From the second tab'))
    p2.close()

    # ---------- a save that fails ----------
    js("() => { window.__put = IDBObjectStore.prototype.put; IDBObjectStore.prototype.put = function (v, k) { if (this.name === 'city') throw new DOMException('full', 'QuotaExceededError'); return window.__put.call(this, v, k); }; }")
    js("() => { DB.projects[1].description = 'Kept after all'; changed(DB.projects[1]); }")
    ok('with no room in the browser it says so, and what to do', until(pg, lambda: pg.is_visible('#saveAlert')) and pg.text_content('#saveAlert') == 'Saving failed: this browser has no room left. Free some disk space. The city keeps trying; export a backup now.', pg.text_content('#saveAlert'))
    pg.screenshot(path=str(SHOTS / '1052-save-failed.png'), clip={'x': 0, 'y': 0, 'width': 340, 'height': 400})
    js("() => { IDBObjectStore.prototype.put = window.__put; }")
    ok('it tries again by itself, and the line goes once it is saved', until(pg, lambda: pg.is_hidden('#saveAlert'), 20000) and disk(pg)['projects'][1]['description'] == 'Kept after all')
    ctx.close()

    # ---------- a browser without IndexedDB ----------
    ctx, pg = city(TEST_CITY, "Object.defineProperty(window, 'indexedDB', { value: undefined });"); go(pg); js = pg.evaluate
    js("() => { DB.projects[0].name = 'In the box'; persistNow(); }")
    ok('without IndexedDB the city stays in the box, as before', 'In the box' in (js(BOX) or '') and pg.is_hidden('#saveAlert'))
    pg.reload(); pg.wait_for_function(READY)
    ok('and opens from it', js("() => DB.projects[0].name") == 'In the box')
    ctx.close()

    # ---------- a city that cannot be opened ----------
    ctx, pg = city("try { localStorage.setItem('nullovation-city:home', 'db'); } catch (e) {}", "IDBFactory.prototype.open = function () { throw new Error('no'); };", quiet=False)
    pg.goto(FILE); pg.wait_for_selector('.no-city')
    ok('a city that lives in IndexedDB and cannot be opened is said, with Reload', pg.text_content('.no-city h1') == 'The city could not be opened' and pg.is_visible('.no-city button'))
    ok('and no new city is started over it', pg.evaluate("() => typeof DB === 'undefined' || !DB || !(DB.projects || []).length") and pg.evaluate(BOX) is None)
    pg.screenshot(path=str(SHOTS / '1053-no-city.png'))
    ctx.close()

    print('errors:', errors)
    ok('no console errors', not errors)
    b.close()
