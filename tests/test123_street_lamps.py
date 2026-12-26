"""Street lamps (his task "Rethink the street lamps so they don't overwhelm", from Street Lamps, Round 1): a building
with a finished milestone has one lamp and only one (A1), finer at 2, 5, 10 and 25 (A1a), and none with nothing finished
(B1). A milestone counts as the street party counts it. Pointing at the lamp says how many, a click is a click on its
building, and its switch is in Settings, Look."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, SAMPLE, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t123')) { sessionStorage.setItem('nc-t123', '1'); localStorage.setItem('nullovation-city:light', 'night'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:motion', 'full'); localStorage.setItem('nullovation-city:bubbles', 'off'); } } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    P = f"DB.projects.find(p => p.name === '{SAMPLE}')"
    lamp = lambda: ev(f"() => Lamps._test.now().find(l => l.id === {P}.id) || null")
    # n finished milestones of two tasks each, one more open one, in the made-up project
    fill = lambda n: ev(f"""n => {{ const p = {P}; p.milestones = []; p.todos = [];
      for (let k = 0; k <= n; k++) {{ p.milestones.push({{ id: 'm' + k, name: 'Stage ' + (k + 1), collapsed: false }});
        for (const q of [1, 2]) p.todos.push({{ id: 't' + k + '_' + q, text: 'Step ' + q, description: '', done: k < n, doneAt: k < n ? 1e12 + k : null, due: '', milestoneId: 'm' + k }}); }}
      MapView.invalidate(); }}""", n)
    def settle(n): fill(n); until(pg, lambda: (lamp() or {'n': 0})['n'] == n); pg.wait_for_timeout(900)

    # ---------- one lamp, however many (A1), finer by its steps (A1a), none with nothing (B1) ----------
    settle(0)
    ok('a building with nothing finished has no lamp', lamp() is None)
    got = []
    for n in (1, 2, 4, 5, 9, 10, 24, 25, 60):
        settle(n); l = lamp(); got.append(l['k'] if l else None)
        ok(f'{n} finished: one lamp', ev(f"() => Lamps._test.now().filter(l => l.id === {P}.id).length") == 1 and l['n'] == n, l)
    ok(f'it grows finer at 2, 5, 10 and 25 ({got})', got == [1, 2, 2, 3, 3, 4, 4, 5, 5])
    r = ev("() => Array.from({ length: 61 }, (_, n) => n ? Lamps.reachOf(n) : 0)")
    ok('its light reaches a little further with each one, and stops at the most', all(r[k + 1] >= r[k] for k in range(60)) and r[2] < r[3] < r[4] < r[5] and r[10] < r[11] and r[60] <= 90, r)
    ok('each step is a finer drawing', ev("() => [1, 2, 3, 4, 5].map(k => { const c = Lamps._test.sprite(k, true); return c.width * c.height; }).every((a, i, l) => !i || a > l[i - 1])"))

    # ---------- what counts ----------
    ev(f"() => {{ const p = {P}; p.milestones = [{{ id: 'a', name: 'One task' }}, {{ id: 'b', name: 'Archived' }}, {{ id: 'c', name: 'Half' }}, {{ id: 'd', name: 'Empty' }}]; const t = (id, m, done, more) => ({{ id, text: id, description: '', done, doneAt: done ? 1e12 : null, due: '', milestoneId: m, ...more }}); p.todos = [t('1', 'a', true), t('2', 'b', true, {{ archived: true }}), t('3', 'b', true, {{ archived: true }}), t('4', 'c', true), t('5', 'c', false)]; }}")
    ok('two tasks or more, all done, the archive too, as the street party counts', ev(f"() => Lamps.finished({P}).map(m => m.name)") == ['Archived'])

    # ---------- finishing one ----------
    settle(4)
    ev(f"() => {{ const p = {P}; for (const t of p.todos.filter(t => !t.done)) tickTask(p, t); }}")
    ok('the last tick of a milestone: its lamp flickers', until(pg, lambda: (lamp() or {'w': 1})['w'] < 1, 3000, 20))
    ok('then stands lit, a step finer', until(pg, lambda: (lamp() or {'k': 0, 'w': 0})['k'] == 3 and lamp()['w'] == 1, 4000))
    ev(f"() => {{ const p = {P}; untickTask(p, p.todos[p.todos.length - 1]); MapView.invalidate(); }}")
    ok('a task reopened: back to what is finished', until(pg, lambda: lamp()['n'] == 4))
    ev("() => Celebrate._test.end()"); pg.wait_for_timeout(300)

    # ---------- where it stands, and its light ----------
    ok('on its block\'s right side, clear of the street props, wherever it is', ev("""() => { const home = DB.projects.map(p => p.plot), q = DB.projects[0]; let bad = [];
      for (let u = 0; u < WORLD.NU; u++) for (let v = 0; v < WORLD.NV; v++) { if (DB.projects.some(p => p !== q && p.plot.u === u && p.plot.v === v)) continue; q.plot = { u, v };
        const keep = [q.milestones, q.todos]; q.milestones = [{ id: 'x', name: 'x' }]; q.todos = [1, 2].map(k => ({ id: 'x' + k, done: true, doneAt: 1, milestoneId: 'x' })); Lamps.place(new Map([[u + ',' + v, q]]), () => true); [q.milestones, q.todos] = keep;
        const l = Lamps._test.now()[0]; for (const r of MapView.props().filter(r => r.u === u && r.v === v && r.side === 'se')) { const [x, y] = MapView.tileToWorld(r.i, r.j); if (Math.hypot(x - l.x, (y - l.y) * 2) < 10) bad.push([u, v, r.kind]); } }
      DB.projects.forEach((p, k) => { p.plot = home[k]; }); MapView.invalidate(); return bad; }""") == [])
    settle(12)
    ev(f"() => {{ const l = Lamps._test.now().find(l => l.id === {P}.id); MapView.setCam({{ x: l.x, y: l.y, z: 4 }}); }}"); pg.wait_for_timeout(400)
    at = ev(f"() => {{ const l = Lamps._test.now().find(l => l.id === {P}.id), r = document.querySelector('#map').getBoundingClientRect(), c = MapView.worldCss(l.x, l.y - 14); return [c[0] + r.left, c[1] + r.top]; }}")
    pix = lambda x, y: ev("([x, y]) => { const m = document.querySelector('#map'), r = m.getBoundingClientRect(); return [...m.getContext('2d').getImageData(Math.round((x - r.left) * m.width / r.width), Math.round((y - r.top) * m.height / r.height), 1, 1).data].slice(0, 3); }", [x, y])
    street = (at[0] + 60, at[1] + 90); lit = pix(*street)
    pg.screenshot(path=str(SHOTS / 'test123_lamp_night.png'))
    ok('by night its light lies on the street', ev("() => !!Lamps._test.pool().c"))
    ev("() => Lamps.setOn(false)"); pg.wait_for_timeout(300); off = pix(*street); ev("() => Lamps.setOn(true)"); pg.wait_for_timeout(300)
    ok(f'and warms it ({off} to {lit})', lit[0] > off[0] and lit[0] - off[0] > lit[2] - off[2])
    p0 = ev("MapView._paints()"); c0 = ev("() => { window.__c = Lamps._test.pool().c; }"); ev("() => MapView.invalidate()"); pg.wait_for_timeout(300)
    ok('its light is kept as a picture, not drawn anew each time', ev("() => window.__c === Lamps._test.pool().c") and ev("MapView._paints()") > p0)

    # ---------- pointing, clicking ----------
    pg.mouse.move(*at); pg.wait_for_timeout(200)
    ok('pointing at it says how many, and the last', pg.is_visible('#tip') and pg.text_content('#tip') == f'{SAMPLE}: 12 milestones finished, the last Stage 12', pg.text_content('#tip'))
    pg.mouse.click(*at); pg.wait_for_timeout(500)
    ok('a click on it picks its building', ev(f"() => App.selectedId === {P}.id"))
    ev("() => MapView.deselect && MapView.deselect()"); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)

    # ---------- a search, by day, the old style, still ----------
    pg.fill('#search', 'Nullovation'); pg.wait_for_timeout(400)
    ok('a search that leaves its building out dims its lamp', lamp()['dim'] is True)
    pg.fill('#search', ''); pg.wait_for_timeout(300)
    ev("() => Light.setMode('day')"); pg.wait_for_timeout(500); pg.screenshot(path=str(SHOTS / 'test123_lamp_day.png'))
    ok('by day it stands unlit', ev("() => { const s = k => { const c = Lamps._test.sprite(3, k); return c.getContext('2d').getImageData(12, 3, 1, 1).data.join(); }; return Light.t < 0.2 && s(true) !== s(false); }"))
    ev("() => ArtStyle.setStyle('old')"); pg.wait_for_timeout(400); ok('the old art style has it too', lamp()['n'] == 12); ev("() => ArtStyle.setStyle('new')")
    ev("() => Motion.set('still')"); settle(4); fill(5); pg.wait_for_timeout(150)
    ok('on Still it comes on with no flicker', until(pg, lambda: lamp()['n'] == 5) and lamp()['w'] == 1)
    ev("() => Motion.set('full')")

    # ---------- the switch ----------
    pg.click('#btnOpenSettings'); pg.click('#setTabs [data-tab="look"]'); pg.wait_for_timeout(200)
    ok('Settings, Look: Street lamps, on by default', pg.is_visible('#optLamps') and pg.is_checked('#optLamps'))
    pg.click('#optLamps'); pg.wait_for_timeout(300)
    ok('off, no lamp', ev("() => Lamps._test.now().length") == 0 and ev("() => localStorage.getItem('nullovation-city:lamps')") == '0')
    pg.reload(); pg.wait_for_timeout(2000)
    ok('kept after a reload', ev("() => !Lamps.isOn()"))
    if not pg.is_visible('#settings'): pg.click('#btnOpenSettings')
    pg.click('#setTabs [data-tab="look"]'); pg.wait_for_timeout(200); pg.click('#btnTabReset'); pg.wait_for_timeout(300)
    ok('Reset to defaults turns them on again', ev("() => Lamps.isOn()") and pg.is_checked('#optLamps'))
    ok('nothing about lamps is kept in the city', ev("() => !JSON.stringify(DB).includes('lamps')"))
    errors[:] = [e for e in errors if 'willReadFrequently' not in e]          # the pass reading the map's pixels itself
    ok('no console errors', not errors, errors)
    b.close()
