"""A lighter city (0.2.14): the map's loop sleeps until something is due, where it woke with every frame of the screen;
what moves at its own pace is drawn on one shared beat, 20 times a second, where the street, the ghosts and the
buildings' frames each kept their own and the map was drawn about 40 times a second; only the buildings and parks in
view ask for a drawing; and a change of light draws each frame's tiles when it is first shown, where every tile of
every frame was drawn again at once. Checked by how often the loop wakes and the map is drawn, never by the clock's
load."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SH, TEST_CITY, until

errors = []
def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)

# how often the loop woke and the map was drawn over a stretch of time, a second each
RATE = """ms => new Promise(res => { const f = MapView._frames(), p = MapView._paints(), t = performance.now();
  setTimeout(() => { const s = (performance.now() - t) / 1000; res([(MapView._frames() - f) / s, (MapView._paints() - p) / s]); }, ms); })"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t69')) { sessionStorage.setItem('nc-t69', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:motion', 'full'); } } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    js = pg.evaluate
    until(pg, lambda: js("() => typeof Art !== 'undefined' && !!Art.get('prop:bin:back') && !!Art.get('g:city-hall')"))
    pg.wait_for_timeout(600)
    rate = lambda ms=3000: js(RATE, ms)

    # ---------- the whole city in view, the street running ----------
    js("() => { Traffic.setOn(true); MapView.frameAll(); }"); pg.wait_for_timeout(400)
    wakes, paints = rate()
    ok(f'the street running and every building playing, the map is drawn on one beat, 20 times a second ({paints:.1f}), where it was drawn about 40 times', 17 <= paints <= 21.5)
    ok(f'and the loop wakes for little else ({wakes:.1f} times a second), where it woke with every frame of the screen', paints <= wakes <= 27)
    car = "() => Traffic._state().cars.map(c => [c.ri, c.rj, c.h, Math.round(c.t * 100)])"
    a = js(car); pg.wait_for_timeout(1500); c = js(car)
    ok(f'the street still moves ({a[0]} to {c[0]})', a != c)

    # ---------- the street off: the buildings' and parks' frames alone, on the same beat ----------
    js("() => Traffic.setOn(false)"); pg.wait_for_timeout(300)
    wakes, paints = rate()
    ok(f'with the street off, the buildings and parks still play, drawn at most 20 times a second ({paints:.1f})', 3 <= paints <= 21.5 and wakes <= 27)
    hall = "() => Art.indexAt(Art.get('g:city-hall'), performance.now())"
    f0 = js(hall); until(pg, lambda: js(hall) != f0, 3000)
    ok('a building goes on to its next frame', js(hall) != f0)
    ok('a frame comes when its time is up: the wait for the next is never longer than the frame lasts', js("() => { const a = Art.get('g:city-hall'), n = Art.nextIn(a, performance.now()); return n > 0 && n <= Math.max(...a.delays); }"))
    ok('a still picture never asks for a drawing', js("() => Art.nextIn(Art.get('prop:bin:back'), performance.now())") is None or js("() => Art.nextIn(Art.get('prop:bin:back'), performance.now()) === Infinity"))

    # ---------- only what is in view asks for a drawing ----------
    js("() => { MapView.setCam({ x: -1e9, y: -1e9, z: 8 }); MapView.invalidate(); }"); pg.wait_for_timeout(500)       # the corner of the map's own box: haze, no plot
    seen = js("() => MapView._playing()")
    wakes, paints = rate(2000)
    ok(f'with no building or park in view ({seen} playing in it), the map rests: drawn {paints:.1f} times a second', seen == 0 and paints <= 1 and wakes <= 3)
    js("() => MapView.frameAll()"); pg.wait_for_timeout(400)
    wakes, paints = rate(2000)
    ok(f'and with them back in view it plays again ({js("() => MapView._playing()")} playing, drawn {paints:.1f} times a second)', paints >= 3 and js("() => MapView._playing()") >= 2)

    # ---------- Still: nothing wakes ----------
    js("() => { Traffic.setOn(true); Motion.set('still'); MapView.kick(); }"); pg.wait_for_timeout(400)
    wakes, paints = rate(1500)
    ok(f'on Still the loop does not wake at all ({wakes:.1f} wakes, {paints:.1f} drawings a second)', wakes <= 1 and paints <= 1)
    js("() => { Motion.set('full'); MapView.kick(); }"); pg.wait_for_timeout(300)
    wakes, paints = rate(1500)
    ok(f'and Full sets it going again ({paints:.1f})', paints >= 15)

    # ---------- what follows your hand still draws with the screen ----------
    box = pg.locator('#map').bounding_box()
    before = js("() => MapView._paints()")
    pg.mouse.move(box['x'] + 700, box['y'] + 450); pg.mouse.down()
    for k in range(30):
        pg.mouse.move(box['x'] + 700 + 4 * k, box['y'] + 450 + 2 * k); pg.wait_for_timeout(16)
    pg.mouse.up()
    drawn = js("() => MapView._paints()") - before
    ok(f'dragging the map draws it with the hand, more often than the beat ({drawn} drawings in half a second)', drawn >= 14)
    js("() => MapView.frameAll()"); pg.wait_for_timeout(300)
    z0 = js("() => MapView.camState().z")
    f = js("() => MapView._frames()"); js("() => document.querySelector('#zoomIn').click()"); pg.wait_for_timeout(260)
    ok(f'a zoom glides on the screen\'s own frames ({js("() => MapView._frames()") - f} in a quarter of a second)', js("() => MapView._frames()") - f >= 9 and js("() => MapView.camState().z") > z0)
    pg.wait_for_timeout(500)

    # ---------- a change of light: each frame's tiles when first shown ----------
    js("() => { Traffic.setOn(false); MapView.frameAll(); }"); pg.wait_for_timeout(600)
    made = "() => { let n = 0, all = 0; for (const id of [...GENERICS.map(g => 'g:' + g.id), ...LOTS.map(l => 'lot:' + l.id)]) { const a = Art.get(id); if (!a) continue; all += a.frames.length; n += a.frames.filter(Boolean).length; } return [n, all]; }"
    took, (n, total) = js("() => { const t = performance.now(); Light.setMode('night'); return [performance.now() - t, (" + made + ")()]; }")
    ok(f'turning to night draws no frame\'s tiles ahead of time ({n} of {total} frames), where every one was drawn at once', total > 300 and n == 0)
    ok(f'so the change is quick ({took:.0f} ms)', took < 250)
    pg.wait_for_timeout(1500)
    n2, _ = js(made)
    ok(f'frames are drawn as they are shown ({n2} after a second and a half)', 0 < n2 < total)
    same = js("""() => { const a = Art.get('g:city-hall'), i = a.frames.findIndex((f, k) => f && f.length && k > 0); if (i < 0) return null;
      const q = a.frames[i][0], src = a.src.patches[i][0].rgba, d = q.c.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, q.w, q.h).data; let bad = 0, lit = 0;
      for (let k = 0; k < d.length; k += 4) { if (!src[k + 3]) continue; const v = Light.rgb(src[k], src[k + 1], src[k + 2]); if (d[k] !== v[0] || d[k + 1] !== v[1] || d[k + 2] !== v[2]) bad++; if (v[0] !== src[k] || v[1] !== src[k + 1] || v[2] !== src[k + 2]) lit++; }
      return [bad, lit]; }""")
    ok(f'a tile drawn late wears the night\'s colors, pixel for pixel ({same})', same is not None and same[0] == 0 and same[1] > 0)
    pg.screenshot(path=str(SH / '690-light-city-night.png'))
    js("() => Light.setMode('day')"); pg.wait_for_timeout(400)
    n3, _ = js(made)
    ok(f'back to day, the night\'s tiles are let go ({n3} kept at the change)', n3 <= n2)
    pg.wait_for_timeout(1200)
    day = js("""() => { const a = Art.get('g:city-hall'), i = a.frames.findIndex((f, k) => f && f.length && k > 0); if (i < 0) return null;
      const q = a.frames[i][0], src = a.src.patches[i][0].rgba, d = q.c.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, q.w, q.h).data; let bad = 0;
      for (let k = 0; k < d.length; k += 4) if (src[k + 3] && (d[k] !== src[k] || d[k + 1] !== src[k + 1] || d[k + 2] !== src[k + 2])) bad++; return bad; }""")
    ok(f'and the day\'s are its own colors again ({day} pixels off)', day == 0)
    pg.screenshot(path=str(SH / '691-light-city-day.png'))

    print('console errors:', errors[:5]) if errors else None
    ok('no console errors', not errors)
    b.close()
