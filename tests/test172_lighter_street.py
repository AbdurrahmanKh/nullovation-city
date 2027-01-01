"""A lighter street (Traffic Too Heavy, Round 1): the small shadows are plain see-through pictures where each was a
multiply blend, with a switch of their own (A1); people who went inside come back out, the walkers of a block are
counted once a step, the lantern cords are a few strokes, nothing of the street is sorted or drawn where it is not
seen, and who stands in front of whom is worked out the cheaper way (B1); the map rests while nobody is at the PC and
goes on where it stopped, with everything else still coming (C1). And the ceiling (B1): one frame of the test city is
counted by its drawing calls, and the pass fails when a change takes it past the ceiling or brings a blend back.

The ceilings are the test city's frame as this was built, with a third of room: about 600 drawing calls by day and
790 at night (1,130 before each firefly was one picture) with the whole city in view (1.2.0 drew about 1,030 and 1,550 with the map as it opens). Raise one
only knowingly, for something worth its cost."""
import random
from playwright.sync_api import sync_playwright
from testkit import FILE, SH, TEST_CITY, SAMPLE, until, ready, fast_clock, pass_time, open_settings, close_settings

CEILING_DAY, CEILING_NIGHT = 800, 1050               # drawing calls in one frame, the whole test city in view
BLENDS = 2                                           # the garbage truck's and the airship's shadows, one each, are all that may multiply

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

# every drawing call on any canvas, and every blend set, counted from here on
COUNT = """() => { const P = CanvasRenderingContext2D.prototype, n = window.__n = { calls: 0, blends: {}, p0: 0 };
  for (const k of ['fillRect', 'drawImage', 'fill', 'stroke', 'clearRect', 'fillText', 'putImageData', 'strokeRect']) { const f = P[k]; P[k] = function () { n.calls++; return f.apply(this, arguments); }; }
  const d = Object.getOwnPropertyDescriptor(P, 'globalCompositeOperation');
  Object.defineProperty(P, 'globalCompositeOperation', { get: d.get, set(v) { if (v !== 'source-over') n.blends[v] = (n.blends[v] || 0) + 1; d.set.call(this, v); } }); }"""
ZERO = "() => { const n = window.__n; n.calls = 0; n.blends = {}; n.p0 = MapView._paints(); }"
READ = "() => { const n = window.__n; return { calls: n.calls, paints: MapView._paints() - n.p0, blends: n.blends }; }"

# the order 1.2.0 worked out, everyone compared with everyone: what the cheaper way must still give
OLD_SORT = """(plots, sprites) => {
  const all = plots.concat(sprites), n = all.length;
  const after = Array.from({ length: n }, () => []), indeg = new Array(n).fill(0);
  const ov = (a, b) => a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1;
  const edge = (x, y) => { after[x].push(y); indeg[y]++; };
  for (let x = 0; x < n; x++) for (let y = x + 1; y < n; y++) {
    const A = all[x], B = all[y];
    if (!ov(A.box, B.box)) continue;
    if (A.plot && B.plot) { if (A.key !== B.key) A.key < B.key ? edge(x, y) : edge(y, x); continue; }
    if (A.plot || B.plot) {
      const [pi, si] = A.plot ? [x, y] : [y, x], P = all[pi], f = all[si];
      const inside = f.i >= P.a0 && f.i <= P.a1 && f.j >= P.b0 && f.j <= P.b1;
      (inside || P.a1 <= f.i || P.b1 <= f.j) ? edge(pi, si) : edge(si, pi);
      continue;
    }
    A.key <= B.key ? edge(x, y) : edge(y, x);
  }
  const out = [], done = new Array(n).fill(false);
  for (let k = 0; k < n; k++) {
    let best = -1;
    for (let x = 0; x < n; x++) if (!done[x] && indeg[x] === 0 && (best < 0 || all[x].key < all[best].key)) best = x;
    if (best < 0) for (let x = 0; x < n; x++) if (!done[x] && (best < 0 || all[x].key < all[best].key)) best = x;
    done[best] = true; out.push(all[best]);
    for (const y of after[best]) indeg[y]--;
  }
  return out;
}"""
SORTS = """([seed, wild]) => { const old = %s; let s = seed; const R = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296;
  const plots = [], sprites = [];
  for (let u = 0; u < 4; u++) for (let v = 0; v < 4; v++) { if (R() < 0.25) continue;
    const a0 = u * 6, b0 = v * 6, X = (a0 - b0) * 16, Y = (a0 + b0) * 8;
    plots.push({ plot: true, key: wild ? Math.floor(R() * 9) : u + v, a0, a1: a0 + 4, b0, b1: b0 + 4, box: { x0: X - 70, x1: X + 70, y0: Y - (wild ? R() * 200 : 110), y1: Y + 70 }, n: plots.length }); }
  const m = 20 + Math.floor(R() * 90);
  for (let k = 0; k < m; k++) { const i = R() * 24, j = R() * 24, x = (i - j) * 16, y = (i + j) * 8, w = 4 + R() * (wild ? 60 : 22), hh = 6 + R() * (wild ? 50 : 14);
    sprites.push({ i, j, key: wild && R() < 0.3 ? Math.round(i + j) : i + j, box: { x0: x - w, x1: x + w, y0: y - hh, y1: y + 6 }, n: 100 + k }); }
  const a = old(plots, sprites).map(q => q.n).join(), b = MapView._depthSort(plots, sprites).map(q => q.n).join();
  return [a === b, plots.length + sprites.length]; }""" % OLD_SORT


def frames(pg, k=40):
    """One frame's drawing calls over k beats of the street: the middle one, and the most of each blend in one frame."""
    calls, blends = [], {}
    for _ in range(k):
        pg.evaluate(ZERO); pass_time(pg, 50); r = pg.evaluate(READ)
        if not r['paints']: continue
        calls.append(r['calls'] / r['paints'])
        for key, v in r['blends'].items(): blends[key] = max(blends.get(key, 0), v / r['paints'])
    calls.sort()
    return (round(calls[len(calls) // 2]) if calls else 0), blends, len(calls)


with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    fast_clock(ctx)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t172')) { sessionStorage.setItem('nc-t172', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:motion', 'full'); } } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    cdp = ctx.new_cdp_session(pg)
    mine = cdp.send('Target.getTargetInfo')['targetInfo']['browserContextId']          # the pass's own context, which is not the browser's first
    cdp.send('Browser.grantPermissions', {'permissions': ['idleDetection'], 'browserContextId': mine})
    cdp.send('Emulation.setIdleOverride', {'isUserActive': True, 'isScreenUnlocked': True})   # a browser with no window takes nobody to be there
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    P = f"DB.projects.find(p => p.name === '{SAMPLE}')"
    ev(COUNT)

    # ---------- the ceiling: one frame of the test city ----------
    for _ in range(6): ev("() => document.querySelector('#zoomOut').click()"); pass_time(pg, 400)
    pass_time(pg, 2500)
    whole = ev("() => MapView._drawn()")
    ok(f'the whole test city is in view, its street running ({whole})', whole['plots'] == 25 and whole['items'] > 60 and ev("() => Traffic.active()"), whole)
    day, blends, n = frames(pg)
    ok(f'one frame by day stays under its ceiling: {day} drawing calls of at most {CEILING_DAY} (over {n} frames)', n >= 20 and 0 < day <= CEILING_DAY, day)
    ok(f'and sets a multiply for no more than the truck and the airship ({blends})', blends.get('multiply', 0) <= BLENDS, blends)
    pg.screenshot(path=str(SH / 't172-day.png'))
    ev("() => Light.setMode('night')"); pass_time(pg, 2500)
    night, blends, n = frames(pg)
    ok(f'one frame at night stays under its ceiling: {night} drawing calls of at most {CEILING_NIGHT} (over {n} frames)', n >= 20 and 0 < night <= CEILING_NIGHT, night)
    ok(f'with no more multiplies than by day ({blends})', blends.get('multiply', 0) <= BLENDS, blends)
    pg.screenshot(path=str(SH / 't172-night.png'))
    flies = ev("""() => { const c = document.createElement('canvas'); c.width = c.height = 8; const g = c.getContext('2d'), all = Traffic.items().filter(q => q.kind === 'firefly');
      const was = window.__n.calls; for (const q of all) q.draw(g); return [all.length, window.__n.calls - was]; }""")
    ok(f'each firefly is one picture: {flies[1]} drawing calls for {flies[0]} of them', flies[0] > 0 and flies[1] == flies[0], flies)

    # ---------- A1: a shadow is a plain tint, the multiply's color on the sidewalk ----------
    SHADOW = """() => { const walk = worldColor('walk'), at = draw => { const c = document.createElement('canvas'); c.width = 40; c.height = 20; const g = c.getContext('2d', { willReadFrequently: true });
        g.fillStyle = walk; g.fillRect(0, 0, 40, 20); g.setTransform(2, 0, 0, 2, 0, 0); draw(g); g.setTransform(1, 0, 0, 1, 0, 0);
        return [[20, 10], [20, 11], [17, 10], [2, 2]].map(([x, y]) => Array.from(g.getImageData(x, y, 1, 1).data).slice(0, 3)); };
      window.__n.blends = {};
      const plain = at(g => ArtStyle.shadow(g, 10, 5, 3)), set = { ...window.__n.blends };
      const blend = at(g => { g.globalCompositeOperation = 'multiply'; g.fillStyle = '#A79DC8'; g.fillRect(8, 5, 5, 0.5); g.fillRect(8.5, 5.5, 4, 0.5); g.globalCompositeOperation = 'source-over'; });
      return { plain, blend, set }; }"""
    far = lambda s: max(abs(a - c) for k in (0, 1, 2) for a, c in zip(s['plain'][k], s['blend'][k]))
    sh = ev(SHADOW)
    ok(f'at night a shadow is the color a multiply gave on the sidewalk, within 2 steps of 255 ({sh["plain"][0]} for {sh["blend"][0]})', far(sh) <= 2 and sh['plain'][0] != sh['plain'][3], sh)
    ok('and is laid with no blend at all', not sh['set'], sh['set'])
    ev("() => Light.setMode('day')"); pass_time(pg, 1500)
    sh = ev(SHADOW)
    ok(f'by day too ({sh["plain"][0]} for {sh["blend"][0]})', far(sh) <= 2 and sh['plain'][0] != sh['plain'][3] and not sh['set'], sh)
    drone = ev("""() => { const c = document.createElement('canvas'); c.width = 40; c.height = 20; const g = c.getContext('2d', { willReadFrequently: true }); g.fillStyle = worldColor('walk'); g.fillRect(0, 0, 40, 20);
      window.__n.blends = {}; g.setTransform(2, 0, 0, 2, 0, 0); ArtMore.droneShadow(g, 10, 5, 24);
      const d = g.getImageData(20, 10, 1, 1).data, e = g.getImageData(2, 2, 1, 1).data; return [d[0] < e[0], Object.keys(window.__n.blends).length]; }""")
    ok('a drone\'s shadow the same way', drone == [True, 0], drone)

    # the switch: Settings, Look
    open_settings(pg, 'look')
    ok('Settings, Look has a Shadows switch, on', ev("() => document.querySelector('#optShadows').checked && ArtMore.shadows()"))
    pg.click('#optShadows')
    until(pg, "() => !ArtMore.shadows()")
    off = ev("""() => { const c = document.createElement('canvas'); c.width = 40; c.height = 20; const g = c.getContext('2d', { willReadFrequently: true }); g.fillStyle = '#C9C2DC'; g.fillRect(0, 0, 40, 20);
      g.setTransform(2, 0, 0, 2, 0, 0); ArtStyle.shadow(g, 10, 5, 3); ArtMore.droneShadow(g, 10, 12, 24); ArtMore.truckShadow(g, 10, 8); ArtMore.ghostShadow(g, 14, 5, 1, 'red', 0, 1);
      const d = g.getImageData(0, 0, 40, 20).data; let k = 0; for (let i = 0; i < d.length; i += 4) k += d[i] !== 201; return k; }""")
    ok('off, nothing on the street casts one', off == 0 and ev("() => localStorage.getItem('nullovation-city:shadows')") == '0', off)
    pg.click('#optShadows')
    ok('on again, they are back', until(pg, "() => ArtMore.shadows()") and ev("() => localStorage.getItem('nullovation-city:shadows')") == '1')
    close_settings(pg)

    # ---------- B1: people who went inside come back out ----------
    ev("() => { window.__looks = new Set(Traffic._state().people.map(q => q.look)); window.__first = window.__looks.size; }")
    for _ in range(5):
        ev("() => { const out = Traffic._state().people.filter(q => !q.home && q.mode !== 'fade'); for (const q of out.slice(0, 10)) q.dead = true; }")
        pass_time(pg, 400)
        ev("() => { for (const q of Traffic._state().people) window.__looks.add(q.look); }")
    met = ev("() => [window.__first, window.__looks.size, Traffic._state().indoors.length, Traffic._state().people.length]")
    ok(f'50 walkers go in and 50 come out, and no more than the dozen who stay in a while are new faces ({met[1] - met[0]} new, {met[2]} indoors, {met[3]} out)',
       met[1] - met[0] <= 16 and 0 < met[2] <= 16 and met[3] >= 40, met)
    same = ev("""() => { const s = Traffic._state(), q = s.people.find(q => !q.home && q.mode !== 'fade'), look = q.look, at = q.u + ',' + q.v; q.dead = true; return [at, s.people.indexOf(q)]; }""")
    ev("() => { window.__went = Traffic._state().people.find(q => q.dead).look; }")
    pass_time(pg, 200)
    ok('whoever went into a building is kept, with their look', ev("() => { const s = Traffic._state(); return s.indoors.some(o => o.look === window.__went) || s.people.some(q => q.look === window.__went); }"))

    # ---------- B1: the walkers of a block counted once a step, the buildings listed once ----------
    asked = ev("""() => { const real = MapView.layout; let n = 0; MapView.layout = function () { n++; return real.apply(this, arguments); };
      const f0 = MapView._frames(); window.__asked = () => { const out = [n, MapView._frames() - f0]; MapView.layout = real; return out; }; }""")
    pass_time(pg, 1000)
    asked = ev("() => window.__asked()")
    ok(f'a step of the street asks for the list of buildings a few times, not once a walker ({asked[0]} times in {asked[1]} wakes of the loop)', asked[1] >= 10 and asked[0] <= asked[1] * 8, asked)

    # ---------- B1: nothing of the street drawn where it is not seen ----------
    ok('with the whole city in view every plot is sorted', ev("() => MapView._drawn().plots") == 25)
    none = ev("() => Traffic.items(() => false).length")
    every = ev("() => Traffic.items().length")
    ok(f'the street hands over nobody that is not seen ({none} of {every})', none == 0 and every > 60, [none, every])
    half = ev("() => { const all = Traffic.items(), mid = all.map(q => q.box.x0).sort((a, b) => a - b)[all.length >> 1], some = Traffic.items(b => b.x1 >= mid); return [all.length, some.length, some.every(q => q.box.x1 >= mid - 40)]; }")
    ok(f'and only those in the part that is ({half[1]} of {half[0]})', 0 < half[1] < half[0] and half[2], half)
    for _ in range(6): ev("() => document.querySelector('#zoomIn').click()"); pass_time(pg, 400)
    pass_time(pg, 1500)
    close = ev("() => MapView._drawn()")
    ok(f'zoomed in, what is off the screen is neither sorted nor drawn ({close["plots"]} plots and {close["items"]} figures, of {whole["plots"]} and {whole["items"]})',
       0 < close['plots'] < whole['plots'] and close['items'] < whole['items'], close)
    pg.screenshot(path=str(SH / 't172-close.png'))
    ev(f"() => MapView.select({P}.id)") if ev("() => typeof MapView.select === 'function'") else None
    for _ in range(6): ev("() => document.querySelector('#zoomOut').click()"); pass_time(pg, 400)
    pass_time(pg, 1000)

    # ---------- B1: who stands in front of whom, the cheaper way, in the order of before ----------
    rnd = random.Random(172)
    tame = [ev(SORTS, [rnd.randrange(1, 2 ** 31), False]) for _ in range(60)]
    wild = [ev(SORTS, [rnd.randrange(1, 2 ** 31), True]) for _ in range(60)]
    ok(f'60 made-up streets come out in the order 1.2.0 gave them (up to {max(t[1] for t in tame)} plots and figures)', all(t[0] for t in tame), [k for k, t in enumerate(tame) if not t[0]])
    ok('and 60 that could never be, with ties and rings in their order', all(t[0] for t in wild), [k for k, t in enumerate(wild) if not t[0]])

    # ---------- B1: a lantern's cord in a few strokes ----------
    ev(f"""() => {{ const p = {P}, t0 = p.todos.find(t => t);
      p.todos = Array.from({{ length: 6 }}, (_, k) => ({{ ...JSON.parse(JSON.stringify(t0)), id: 'ln' + k, text: 'Finished ' + k, done: true, doneAt: Date.now() - k * 60000 }})); changed(p); Lanterns.refresh(); }}""")
    until(pg, "() => Lanterns._test.up().length === 6")
    pass_time(pg, 3000)
    cord = ev("""() => { const P = CanvasRenderingContext2D.prototype, f = P.fillRect; let thin = 0; const cells = new Set();
      P.fillRect = function (x, y, w, hh) { if (w === 0.5) { thin++; for (let k = 0; k < hh * 2; k++) cells.add(x + ',' + (y + k / 2)); } return f.apply(this, arguments); };
      const c = document.createElement('canvas'); c.width = 8; c.height = 8; try { Lanterns.drawAir(c.getContext('2d')); } finally { P.fillRect = f; }
      return [Lanterns._test.up().length, thin, cells.size]; }""")
    ok(f'6 lanterns hang by {cord[2]} half pixels of cord, laid in {cord[1]} strokes', cord[0] == 6 and cord[2] >= 60 and cord[1] <= cord[2] * 0.7, cord)

    # ---------- B1: the lamps count a building's finished milestones when they change, and follow at once ----------
    lamp = lambda: ev(f"() => (Lamps._test.now().find(l => l.id === {P}.id) || {{ n: 0 }}).n")
    fill = lambda k: ev(f"""k => {{ const p = {P}; p.milestones = []; p.todos = [];
      for (let m = 0; m < 3; m++) {{ p.milestones.push({{ id: 'ms' + m, name: 'Stage ' + (m + 1), collapsed: false }});
        for (const q of [1, 2]) p.todos.push({{ id: 'lt' + m + '_' + q, text: 'Step ' + q, description: '', done: m < k, doneAt: m < k ? 1e12 + m : null, due: '', milestoneId: 'ms' + m }}); }}
      MapView.invalidate(); }}""", k)
    fill(1); one = until(pg, lambda: lamp() == 1)
    fill(2); two = until(pg, lambda: lamp() == 2)
    ev(f"() => {{ const t = {P}.todos.find(t => t.id === 'lt1_2'); t.done = false; t.doneAt = null; MapView.invalidate(); }}")
    back = until(pg, lambda: lamp() == 1)
    ok('a lamp follows a milestone finished, another, and one opened again', one and two and back, [one, two, back, lamp()])

    # ---------- C1: nobody at the PC ----------
    away = lambda gone: cdp.send('Emulation.setIdleOverride', {'isUserActive': not gone, 'isScreenUnlocked': True})
    WHERE = "() => Traffic._state().people.map(q => [q.u, q.v, q.p, q.mode]).concat(Traffic._state().cars.map(c => [c.s, c.r, 0, '']))"
    moved = lambda a, c: sum(1 for x, y in zip(a, c) if x != y)
    away(True); pass_time(pg, 1500)
    ok('the browser can say nobody is there, and until he switches it on the map never rests', ev("() => Idle.can && !Idle.isOn() && !Idle.resting()"))
    away(False); pass_time(pg, 300)
    open_settings(pg, 'look')
    ok('Settings, Look has the switch, off', ev("() => { const r = document.querySelector('#idleRow'), i = document.querySelector('#optIdle'); return !r.hidden && !i.checked && document.querySelector('#idleRefused').hidden; }"))
    pg.click('#optIdle')
    ok('his click asks the browser, and switches it on', until(pg, "() => Idle.isOn() && document.querySelector('#optIdle').checked") and ev("() => localStorage.getItem('nullovation-city:idle-rest')") == '1')
    close_settings(pg)
    pass_time(pg, 1000)
    here = ev(WHERE); pass_time(pg, 1000)
    ok('with him there the street runs', moved(here, ev(WHERE)) > 5 and not ev("() => Idle.resting()"))
    away(True)
    ok('5 minutes with no mouse or key, or a locked screen: the map rests', until(pg, "() => Idle.resting()"))
    pass_time(pg, 300)
    here, f0, p0 = ev(WHERE), ev("() => MapView._frames()"), ev("() => MapView._paints()")
    pass_time(pg, 5000)
    f1, p1, there = ev("() => MapView._frames()"), ev("() => MapView._paints()"), ev(WHERE)
    ok(f'at rest nobody moves and nothing is drawn: {f1 - f0} wakes of the loop and {p1 - p0} drawings in 5 seconds', moved(here, there) == 0 and f1 - f0 <= 8 and p1 - p0 <= 1, [moved(here, there), f1 - f0, p1 - p0])
    ok('everyone stays on the street where they stood, unlike Still', ev("() => Traffic.active() && Traffic.items().length") > 60)
    ok('what moves in the page itself holds as on Still, while Motion stays as he set it', ev("() => document.documentElement.classList.contains('m-still') && Motion.held() && Motion.mode() === 'full'"))
    # what is not the map's own pace still comes
    ev(f"""() => {{ const p = {P}; p.todos.push({{ id: 'late1', text: 'Late one', description: '', done: false, doneAt: null, due: '2020-01-01', milestoneId: p.milestones[0].id }}); changed(p); }}""")
    pass_time(pg, 1500)
    p2 = ev("() => MapView._paints()")
    red = ev(f"() => MapView._bubblesOf({P}.id).some(b => b.color === 'red')")
    ok('a bubble that changes is still drawn, on the resting map', red and p2 > p1 and ev("() => Idle.resting()"), [red, p2 - p1])
    pass_time(pg, 3000)
    ok('which then rests again, with nobody having moved', ev("() => MapView._paints()") - p2 <= 1 and moved(here, ev(WHERE)) == 0)
    pg.screenshot(path=str(SH / 't172-resting.png'))
    stood = {k: (u, v, at) for k, u, v, at in ev("() => Traffic._state().people.map((q, k) => [q.__k = k, q.u, q.v, q.p])")}
    away(False)
    ok('his first move ends it', until(pg, "() => !Idle.resting()") and until(pg, "() => !document.documentElement.classList.contains('m-still') && !Motion.held()"))
    pass_time(pg, 100)
    near = {k: (u, v, at) for k, u, v, at in ev("() => Traffic._state().people.filter(q => q.__k != null).map(q => [q.__k, q.u, q.v, q.p])")}
    on = [k for k in near if near[k][:2] == stood[k][:2] and abs(near[k][2] - stood[k][2]) < 0.2]
    ok(f'everyone goes on from where they stopped ({len(on)} of {len(stood)} within a step of it)', len(on) >= len(stood) - 3 and len(stood) > 40, [len(on), len(near), len(stood)])
    pass_time(pg, 1500)
    ok('and the street runs again', moved(here, ev(WHERE)) > 5)
    # a locked screen rests it too
    cdp.send('Emulation.setIdleOverride', {'isUserActive': True, 'isScreenUnlocked': False})
    ok('a locked screen rests it too', until(pg, "() => Idle.resting()"))
    away(False); until(pg, "() => !Idle.resting()")
    # off again
    open_settings(pg, 'look')
    pg.click('#optIdle')
    until(pg, "() => !Idle.isOn()")
    away(True); pass_time(pg, 1500)
    ok('switched off, the map runs whoever is there', not ev("() => Idle.isOn() || Idle.resting()") and ev("() => localStorage.getItem('nullovation-city:idle-rest')") == '0')
    away(False)
    close_settings(pg)
    ctx.close()

    # ---------- a browser that says no ----------
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    cdp = ctx.new_cdp_session(pg)
    cdp.send('Browser.setPermission', {'permission': {'name': 'idle-detection'}, 'setting': 'denied', 'browserContextId': cdp.send('Target.getTargetInfo')['targetInfo']['browserContextId']})
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    open_settings(pg, 'look')
    pg.click('#optIdle')
    no = until(pg, "() => Idle.refused()")
    ok('a browser that does not allow it: the switch stays off, and the row says so', no and ev("() => !Idle.isOn() && !document.querySelector('#optIdle').checked && !document.querySelector('#idleRefused').hidden"))
    close_settings(pg)
    ctx.close()

    # ---------- a browser with no such thing: no switch ----------
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { delete window.IdleDetector; } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    open_settings(pg, 'look')
    ok('where the browser has no such thing there is no switch, and the map never rests',
       ev("() => !Idle.can && document.querySelector('#idleRow').hidden && document.querySelector('#idleNote').hidden && document.querySelector('#idleRefused').hidden && !Idle.resting()"))
    close_settings(pg)
    ctx.close()
    b.close()

ok('no console errors', not errors)
if errors: print(errors[:5])
