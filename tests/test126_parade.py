"""Saturday's parade (Fun Things, Round 1, his task "Add Saturday's parade"): once a week the buildings that finished
tasks last week roll down the avenue in front, the busiest last, each with its count, its leader waving. It waits for
the map to be in view and for the avenue to be clear of cars, says so once, and a click on a float opens the weekly
report on that week."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, SAMPLE, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

SEED = "try { if (!sessionStorage.getItem('nc-t126')) { sessionStorage.setItem('nc-t126', '1'); localStorage.removeItem('nullovation-city:parade'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:motion', 'full'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}"
STATE = "() => Parade._test.state()"
LONG = 120000                                            # a machine busy with other passes takes its time

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY); ctx.add_init_script(SEED)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2000)
    ev = pg.evaluate
    wait = lambda js, ms: until(pg, lambda: ev(js), ms)

    pump = lambda secs: ev(f"() => {{ for (let k = 0; k < {secs * 10}; k++) Parade.step(0.1); }}")   # its clock, whatever the machine's load

    # ---------- whose tasks: last week's, Saturday to Friday, by ticks, the busiest last ----------
    ok('nothing finished last week, no parade', ev("() => Parade._test.list().length === 0 && !Parade._test.start() && !Parade.on()"))
    ev(f"""() => {{
      const W = weekStartOf(Date.now()), last = addDays(W, -7), g = DB.projects.find(p => p.name === '{SAMPLE}'), n = DB.projects.find(p => p !== g);
      const line = (p, at, text) => p.activity.push({{ at, text }});
      for (let k = 0; k < 12; k++) line(g, last + (k + 1) * HOUR, 'Done: Weed bed ' + k);
      line(g, last - HOUR, 'Done: The week before'); line(g, W + 1, 'Done: This week');
      line(g, last + 20 * HOUR, 'Done: Taken back'); line(g, last + 21 * HOUR, 'Reopened: Taken back');
      line(n, last, 'Done: On its first minute'); line(n, W - 1, 'Done: On its last');
      for (const p of DB.projects) p.activity.sort((a, b) => a.at - b.at);
      const l = blankLeader(); Object.assign(l, {{ name: 'Mina', color: '#3FA79E' }}); DB.leaders.push(l); g.leader = l.id;
    }}""")
    got = ev("() => Parade._test.list().map(q => [q.p.name, q.n])")
    ok('last week\'s ticks alone, a reopened one left out, the busiest last', got == [['Nullovation City', 2], [SAMPLE, 12]], got)

    # ---------- when: the map in view, whatever Quiet says; the avenue cleared first ----------
    ev("() => { Hold.setQuiet(true); FullView.open(DB.projects[0].id); }")
    pump(10)
    ok('it waits while a building is open over the map', not ev("() => Parade.on()") and ev("() => Hold.doing()") == 'panel')
    ev("() => FullView.close()"); ev("() => MapView.deselect()"); pump(3)
    ok('it comes once the map is in view, Quiet on or not', wait("() => Parade.on()", LONG))
    AVENUE = """() => Traffic._state().cars.filter(c => (c.h[0] === 'i' && c.rj === WORLD.NV) || (c.h === 'j+' && c.rj === WORLD.NV - 1)).length"""
    ok('it sets off once the avenue is clear', wait("() => Parade._test.state().phase === 'roll'", LONG))
    ok('no car or bus on the avenue as it rolls, nor on its way to it', ev(AVENUE) == 0)
    toast = pg.inner_text('#toast')
    ok('it says so once, with the week\'s count, by whoever holds the reports', 'Saturday’s parade is on the front avenue: 14 tasks from 2 buildings last week.' in toast.replace('\n', ' ') and 'Proxima Pace' in toast and 'Watch it' in toast, toast)
    x0 = ev("() => MapView.camState()"); pg.click('#toast .toast-act')
    ok('Watch it brings the front avenue to the middle', wait("() => { const c = MapView.camState(), [i, j] = [(c.y / 8 + c.x / 16) / 2, (c.y / 8 - c.x / 16) / 2]; return Math.abs(j - (WORLD.TJ - 1)) < 0.2 && i >= 4 && i <= WORLD.TI / 2 + 0.2; }", 15000), x0)

    ev("() => Hold.setQuiet(false)")

    # ---------- what rolls ----------
    ev("() => Parade._test.ahead(18)")
    s = ev(STATE)
    ok('the quieter building first, the busiest behind it, then the crew', [f['n'] for f in s['floats']] == [2, 12] and s['head'] > s['floats'][0]['i'] > s['floats'][1]['i'] > s['tail'])
    kinds = ev("() => { const f = Parade.items(); return [f.length, f.filter(q => q.box.x1 - q.box.x0 > 60).length]; }")
    ok(f'two floats among their people ({kinds})', kinds[1] == 2 and kinds[0] >= 2 + 2 + 1 + 3)
    ok('people dance along both sidewalks', s['crowd'] == 55)
    a = ev(STATE)['floats'][0]['i']
    ok('it rolls on, down the avenue', wait(f"() => Parade._test.state().floats[0].i > {a} + 0.3", LONG))
    look = ev("""() => { const c = Parade._test.build(1), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, s = new Set(); let top = c.height;
      for (let i = 0; i < d.length; i += 4) if (d[i + 3]) { s.add(rgbToHex([d[i], d[i + 1], d[i + 2]]).toUpperCase()); top = Math.min(top, Math.floor(i / 4 / c.width)); } return [s.has('#3FA79E'), s.has('#2B2542'), s.has('#FFE38A'), top, c.at.s]; }""")
    ok(f'a float: a skirt in its leader\'s color, its count lit on a dark board, whole, at the buildings\' pixel size ({look})', look[:3] == [True, True, True] and look[3] > 0 and look[4] == 2)
    ok('its count changes the board', ev("() => Parade._test.build(0) !== Parade._test.build(1)"))
    ok('no leader, or one too grey to read: its building\'s own color', ev(f"""() => {{ const g = DB.projects.find(p => p.name === '{SAMPLE}'), l = leaderOf(g), was = l.color, pal = Marquee.palette(g).frame;
      l.color = '#59585A'; const grey = Parade._test.skirt(g); l.color = was; return grey === pal && Parade._test.skirt(DB.projects.find(p => p !== g)) === Marquee.palette(DB.projects.find(p => p !== g)).frame; }}"""))
    ok('a building with no art of its own rides too', ev("""() => { const p = DB.projects[0], g = p.generic; p.generic = null; const k = Parade._test.state().floats.findIndex(f => f.id === p.id), c = Parade._test.build(k); p.generic = g;
      return c.getContext('2d').getImageData(20, 30, 60, 40).data.some((v, i) => i % 4 === 3 && v > 0); }"""))

    # ---------- the leaders as themselves ----------
    ok('Proxima\'s small figure is read off her portrait: dark hair, a sky-blue shirt', wait("() => { const l = holderOf('reports'), k = WalkArt.lookOf(l); if (!k) return false; const [r, g, b] = hexToRgb(k.shirt), h = hexToRgb(k.hair); return b > r + 40 && Math.max(...h) < 120; }", 20000))
    ok('a leader with no portrait wears its own color', ev("() => { const l = DB.leaders.find(x => x.name === 'Mina'); return WalkArt.lookOf(l) === null && WalkArt.figure(l, 'wave0') === WalkArt.leader(l.color, 'wave0'); }"))

    # ---------- a float under the pointer ----------
    ev("() => { const s = Parade._test.state(), [x, y] = MapView.tileToWorld(s.floats[1].i + 1, WORLD.TJ - 1); MapView.setCam({ x, y, z: 4 }); }")
    pg.wait_for_timeout(500)
    pg.screenshot(path=SHOTS / 'test126_parade_day.png')
    SPOT = "() => { const s = Parade._test.state(), r = document.querySelector('#map').getBoundingClientRect(), [x, y] = MapView.tileToWorld(s.floats[1].i, WORLD.TJ - 1), [a, b] = MapView.worldCss(x, y - 5); return [r.left + a, r.top + b]; }"
    x, y = ev(SPOT); pg.mouse.move(x - 2, y); pg.mouse.move(x, y)
    tip = pg.inner_text('#tip')
    ok('the pointer on a float says its building and its count', tip == SAMPLE + ': 12 tasks finished last week', tip)
    x, y = ev(SPOT); pg.mouse.click(x, y)
    ok('a click opens the weekly report on that week', wait("() => { const r = document.querySelector('.px-report'); return r && r.dataset.kind === 'weekly'; }", 8000) and ev("() => document.querySelector('.px-panel').innerText.includes(weekLabel(addDays(weekStartOf(Date.now()), -7), true))"))
    ok('it rolls on behind the report', ev("() => Parade.on()"))
    pg.keyboard.press('Escape')

    # ---------- after dark ----------
    ev("() => Light.setMode('night')"); pg.wait_for_timeout(400)
    ev("() => { const s = Parade._test.state(), [x, y] = MapView.tileToWorld(s.floats[1].i + 1, WORLD.TJ - 1); MapView.setCam({ x, y, z: 4 }); }"); pg.wait_for_timeout(500)
    pg.screenshot(path=SHOTS / 'test126_parade_night.png')
    ev("() => Light.setMode('day')")

    # ---------- with the traffic, the new art and motion; once a week ----------
    ev("() => Traffic.setOn(false)"); a = ev(STATE)['rolled']; pg.wait_for_timeout(700)
    ok('Traffic off: it stops where it is, unseen', ev(STATE)['rolled'] == a and ev("() => Parade.floatAt(0, 0)") is None)
    ev("() => { Traffic.setOn(true); MapView.kick(); }")
    ok('and goes on with the traffic', wait(f"() => Parade._test.state().rolled > {a}", LONG))
    ok('a reload halfway keeps it for the next opening', ev("() => localStorage.getItem(Parade._test.KEY)") is None)
    ev("() => Parade._test.ahead(200)")
    ok('once the crew is off the map it is over', wait("() => !Parade.on()", LONG))
    ok('its week is kept as seen', ev("() => localStorage.getItem(Parade._test.KEY) === ymd(weekStartOf(Date.now()))"))
    pump(10)
    ok('and it does not come again this week', not ev("() => Parade.on()"))
    ok('the avenue opens again', ev("() => { Traffic.reset(); let n = 0; for (let k = 0; k < 40 && !n; k++) { Traffic.reset(); n = Traffic._state().cars.filter(c => c.h[0] === 'i' && c.rj === WORLD.NV).length; } return n > 0; }"))
    ok('nothing new in the city', ev("() => !JSON.stringify(DB.city).includes('parade')"))
    ev("() => localStorage.setItem(Parade._test.KEY, ymd(addDays(weekStartOf(Date.now()), -7)))"); pump(3)
    ok('the next week has its own', wait("() => Parade.on()", LONG))
    ev("() => ArtStyle.setStyle('old')")
    ok('the old art style has none', wait("() => !Parade.on()", LONG) and ev("() => Parade.items().length") == 0)
    ev("() => ArtStyle.setStyle('new')")
    ev("() => { DB.city.walkers = false; Parade._test.end(); Parade._test.start(); }")
    ok('walkers kept in: no one along the sidewalks', ev(STATE)['crowd'] == 0)

    # ---------- a garbage truck bound for the avenue waits for it to end ----------
    ev("() => { Garbage.setOn(true); Parade._test.end(); Parade._test.start(); }")
    ev(f"""() => {{ const g = DB.projects.find(p => p.name === '{SAMPLE}');
      for (let u = 0; u < 5; u++) {{ g.plot = {{ u, v: 4 }}; if (Garbage._test.route(g.id) === 'i-') break; }} Garbage._test.force(g.id, 12); }}""")
    pg.wait_for_timeout(300); ev(f"() => Garbage._test.force(DB.projects.find(p => p.name === '{SAMPLE}').id, 4)")
    pg.wait_for_timeout(1500)
    held = ev("() => Garbage.queued() === 1 && Garbage.trucks() === 0")
    ok('a truck bound for the avenue waits', held and ev("() => Parade.on()"))
    ev("() => { Parade._test.end(); localStorage.setItem(Parade._test.KEY, '9999-12-31'); }")
    ok('and drives in once the parade is over', wait("() => Garbage.trucks() === 1 && Garbage.onAvenue()", 15000))
    ev("() => { Parade._test.end(); localStorage.setItem(Parade._test.KEY, '9999-12-31'); }")
    b.close()
ok('no console errors', not errors)
for e in errors[:10]: print('  ', e)
