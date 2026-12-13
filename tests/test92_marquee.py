"""Marquee signs (0.3.27, his task "Build the Marquee system", from Marquee Signs, Round 1): every building has a sign
unless you turn it off (S4), drawn in code (S1) in its building's colors (S3), saying the words you write, or the
project's name until you do (S2, S2a), put in place by you (P2), its bulbs chasing day and night (L1), the same in both
art styles (R1). Where it sits waits on trying them (P1), so it can sit on the wall, stick out, stand on the roof or on
posts. It mirrors with its building, and changing it is not work."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, SAMPLE, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t92')) { sessionStorage.setItem('nc-t92', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:motion', 'full'); } } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev(f"() => DB.projects.find(p => p.name === '{SAMPLE}').id")
    P = f"DB.projects.find(p => p.id === '{gp}')"
    sign = lambda: ev(f"() => {P}.sign || null")
    shown = lambda: ev(f"() => {{ const o = Marquee.of({P}); return [o.on, o.text, o.side, o.mount, o.size, o.at]; }}")

    # ---------- every building has one, saying its project's name (S4, S2a) ----------
    ok('every building has a sign at first, drawn on the map', ev("() => DB.projects.every(p => Marquee.on(p) && MapView._signAt(p, p.plot.u, p.plot.v))"))
    ok('a new sign keeps nothing in the city', ev("() => DB.projects.every(p => !p.sign)") and ev("() => !('sign' in blankProject())"))
    ok(f'it says its project\'s name ({shown()[1]})', shown()[1] == 'GARDEN PLANNER')
    ok('a long name is cut at a word, a word like "and" left off', ev("""() => ['Congratulations, You Exist', 'Generals and Diplomats', 'Game Analysis Frameworks', 'Nullovation City Hall']
      .map(name => Marquee.defaultWords({ name }))""") == ['CONGRATULATIONS, YOU', 'GENERALS', 'GAME ANALYSIS', 'NULLOVATION CITY'])
    ok('only the font\'s letters: capitals, no accents, the rest left out', ev("() => Marquee.clean('Café #1, naïve & ok?')") == 'CAFE 1, NAIVE & OK?')
    ok('on posts at the plot\'s front edge, on the left, small, until changed', shown()[2:5] == ['left', 'posts', 'small'])

    # ---------- drawn in code, in its building's colors (S1, S3) ----------
    pal = ev(f"() => Marquee.palette({P})")
    cols = ev(f"""() => {{ const a = MapView.artFor({P}).art, d = a.src.base, s = new Set();
      for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) s.add(rgbToHex([d[i], d[i + 1], d[i + 2]])); return [...s]; }}""")
    ok(f'its frame is its building\'s own lead color ({pal["frame"]})', pal['frame'].lower() in [c.lower() for c in cols])
    ok('its words are another color, bright on a dark panel', pal['text'] != pal['frame'] and ev(f"() => rgbToHsl(...hexToRgb('{pal['panel']}'))[2]") < 0.25 and ev(f"() => rgbToHsl(...hexToRgb('{pal['text']}'))[2]") > 0.6)
    flat = ev("() => { const f = Marquee._flat('AB', false), g = Marquee._flat('AB', true); return [f.W, f.H, g.W, g.H, f.bulbs.length, [...f.role].filter(r => r === 3).length]; }")
    ok(f'a small sign is 3 by 5 letters, a big one 5 by 7 ({flat[:4]})', flat[:4] == [19, 13, 25, 15])
    ok('bulbs every other pixel round its edge', flat[4] >= 14)

    # ---------- the bulbs chase, day and night (L1); Still holds them ----------
    fr = ev(f"""() => {{ const r = Marquee.render({P}); const sum = c => {{ const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let x = 0; for (let i = 0; i < d.length; i++) x = (x * 31 + d[i]) >>> 0; return x; }};
      return r.frames.map(sum); }}""")
    ok('four frames of the chase, each different', len(fr) == 4 and len(set(fr)) == 4)
    ok('a step every 100 ms', ev("() => [0, 100, 200, 300, 400].map(t => Marquee.frameAt(t))") == [0, 1, 2, 3, 0])
    p0 = ev("MapView._paints()"); pg.wait_for_timeout(650); p1 = ev("MapView._paints()")
    ok(f'the map draws the chase with nothing else moving ({p1 - p0} drawings in 650 ms)', p1 - p0 >= 4)
    ev("() => Motion.set('still')"); pg.wait_for_timeout(200)
    p0 = ev("MapView._paints()"); pg.wait_for_timeout(500); p1 = ev("MapView._paints()")
    ok(f'Still holds the bulbs, and the map rests ({p1 - p0})', p1 - p0 <= 1 and ev("() => Marquee.frameAt(1234)") == 0)
    ev("() => Motion.set('full')")
    night = ev(f"""() => {{ Light.setMode('night'); const r = Marquee.render({P}), q = Marquee.palette({P}), c = r.frames[0], d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
      const has = hex => {{ const [R, G, B] = hexToRgb(hex); for (let i = 0; i < d.length; i += 4) if (d[i + 3] && d[i] === R && d[i + 1] === G && d[i + 2] === B) return true; return false; }};
      const out = [has(q.text), has(q.frame)]; Light.setMode('day'); return out; }}""")
    ok(f'at night its words keep their color and its frame darkens ({night})', night == [True, False])

    # ---------- the four ways to sit (P1), each side ----------
    dims = ev(f"""() => {{ const p = {P}, was = p.sign, out = {{}};
      for (const m of Marquee.MOUNTS) {{ p.sign = {{ mount: m }}; const r = Marquee.render(p); out[m] = [r.h, r.s, r.rx, r.ry]; }}
      p.sign = {{ mount: 'wall', side: 'right' }}; out.right = Marquee.render(p).s;
      p.sign = {{ mount: 'hanging', side: 'right' }}; out.hangRight = Marquee.render(p).s;
      if (was) p.sign = was; else delete p.sign; return out; }}""")
    ok(f'on posts it stands 14 building pixels higher than on the wall ({dims["posts"][0]} against {dims["wall"][0]})', dims['posts'][0] == dims['wall'][0] + 14)
    ok('on the roof, on short legs', dims['roof'][0] == dims['wall'][0] + 5)
    ok('on the left side it slants down to the right, on the right side up', dims['wall'][1] == 1 and dims['right'] == -1)
    ok('sticking out, it slants across its wall', dims['hanging'][1] == -1 and dims['hangRight'] == 1)
    ok('a hanging sign\'s anchor is its plate on the wall, at its end', dims['hanging'][2] > dims['wall'][2] + 10)

    # ---------- a click on a sign is a click on its building ----------
    at = ev(f"""() => {{ const p = {P}, s = MapView._signAt(p, p.plot.u, p.plot.v), c = s.r.frames[0], d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
      let best = null; for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (d[(y * c.width + x) * 4 + 3]) {{ const k = Math.abs(x - c.width / 2) + Math.abs(y - 6); if (!best || k < best[2]) best = [x, y, k]; }}
      return MapView.worldCss(s.x + (best[0] + 0.5) / 2, s.y + (best[1] + 0.5) / 2); }}""")
    ev("() => MapView.setCam(Object.assign(MapView.camState(), { z: 4 }))")
    ev(f"() => {{ const p = {P}; const [x, y] = MapView.plotCss(p.plot.u, p.plot.v); }}")
    ev(f"() => MapView.glideTo('{gp}')"); pg.wait_for_timeout(900)
    at = ev(f"""() => {{ const p = {P}, s = MapView._signAt(p, p.plot.u, p.plot.v), c = s.r.frames[0], d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
      let best = null; for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (d[(y * c.width + x) * 4 + 3]) {{ const k = Math.abs(x - c.width / 2) + Math.abs(y - 6); if (!best || k < best[2]) best = [x, y, k]; }}
      return MapView.worldCss(s.x + (best[0] + 0.5) / 2, s.y + (best[1] + 0.5) / 2); }}""")
    box = pg.query_selector('#map').bounding_box()
    ev("() => MapView.deselect()")
    pg.mouse.click(box['x'] + at[0], box['y'] + at[1]); pg.wait_for_timeout(400)
    ok('a click on the sign selects its building', ev("() => App.selectedId") == gp)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- the Sign in the Building panel ----------
    up0 = ev(f"() => {P}.updatedAt"); act0 = ev(f"() => {P}.activity.length")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    pg.click('#pvScene'); pg.wait_for_timeout(400)
    ok('the Building panel has Sign under Particles, Show a sign ticked', pg.is_visible('#pvSignOn') and pg.is_checked('#pvSignOn')
       and ev("() => { const s = document.querySelector('.sg'), parts = document.querySelector('.pv-particles'); return !!(s && parts && (parts.compareDocumentPosition(s) & 4)); }"))
    ok('folded at first: Change', pg.inner_text('#pvSignChange') == 'Change' and not pg.is_visible('#pvSignEdit .sg-scene'))
    pg.click('#pvSignChange'); pg.wait_for_timeout(300)
    ok('Change opens its scene, words and picks, and says Done', pg.inner_text('#pvSignChange') == 'Done' and pg.is_visible('#pvSignScene')
       and pg.is_visible('#pvSignWords') and pg.get_attribute('#pvSignMount [data-v="posts"]', 'aria-pressed') == 'true')
    ok('its words field shows the project\'s name until you write', pg.get_attribute('#pvSignWords', 'placeholder') == 'GARDEN PLANNER' and pg.input_value('#pvSignWords') == '')
    ok('a ? beside Sign holds how to move it', pg.is_visible('.sg-head .ex-btn') and not pg.is_visible('.sg .ex-line'))
    pg.fill('#pvSignWords', 'Beds & more!'); pg.wait_for_timeout(200)
    ok(f'the words you write are its words ({shown()[1]})', shown()[1] == 'BEDS & MORE!' and sign() == {'text': 'BEDS & MORE!'})
    pg.click('#pvSignSide [data-v="right"]'); pg.click('#pvSignMount [data-v="wall"]'); pg.click('#pvSignSize [data-v="big"]'); pg.wait_for_timeout(200)
    ok('Side, Sits and Size pick its side, its place and its size', shown()[2:5] == ['right', 'wall', 'big']
       and pg.get_attribute('#pvSignMount [data-v="wall"]', 'aria-pressed') == 'true' and pg.get_attribute('#pvSignMount [data-v="posts"]', 'aria-pressed') == 'false')
    ok('the focus stays on the pick', ev("() => document.activeElement && document.activeElement.dataset.v") == 'big')
    ok('Put it back waits until it is moved', not pg.is_visible('#pvSignBack'))
    a0 = shown()[5]
    pg.focus('#pvSignScene'); pg.keyboard.press('ArrowLeft'); pg.keyboard.press('Shift+ArrowUp'); pg.wait_for_timeout(200)
    ok(f'the arrow keys move it, a building pixel or four map pixels with Shift ({a0} to {shown()[5]})', shown()[5] == [a0[0] - 0.5, a0[1] - 4])
    ok('then Put it back shows', pg.is_visible('#pvSignBack'))
    sb = pg.query_selector('#pvSignScene').bounding_box(); a1 = shown()[5]
    pg.mouse.move(sb['x'] + 150, sb['y'] + 150); pg.mouse.down(); pg.mouse.move(sb['x'] + 190, sb['y'] + 130, steps=5); pg.mouse.up(); pg.wait_for_timeout(200)
    ok(f'dragging moves it by as much on the map ({a1} to {shown()[5]})', shown()[5] == [a1[0] + 10, a1[1] - 5])
    pg.click('#pvSignBack'); pg.wait_for_timeout(200)
    ok('Put it back takes it to its first spot, keeping the rest', 'at' not in (sign() or {}) and shown()[2:5] == ['right', 'wall', 'big'] and not pg.is_visible('#pvSignBack'))
    ok('changing a sign is not work: Updated stays, nothing in Activity', ev(f"() => {P}.updatedAt") == up0 and ev(f"() => {P}.activity.length") == act0)
    pg.screenshot(path=str(SHOTS / 'test92_panel.png'))

    # ---------- it mirrors with its building ----------
    ev(f"() => Marquee.set({P}, {{ at: [-20, 5], side: 'left' }})")
    before = shown()
    ev(f"() => {{ {P}.flip = true; MapView.dropCache('{gp}'); }}")
    after = shown()
    ok(f'mirroring the building turns its sign to the other side and spot ({before[2:]} to {after[2:]})', after[2] == 'right' and after[5] == [20, 5] and sign()['at'] == [-20, 5])
    pg.focus('#pvSignScene'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(100)
    ok('moved while mirrored, it keeps its place on the building', shown()[5] == [20.5, 5] and sign()['at'] == [-20.5, 5])
    ev(f"() => {{ {P}.flip = false; MapView.dropCache('{gp}'); }}")

    # ---------- turned off (S4) ----------
    pg.uncheck('#pvSignOn'); pg.wait_for_timeout(200)
    ok('Show a sign unticked takes it off the map, and Change goes', sign().get('off') is True and ev(f"() => MapView._signAt({P}, {P}.plot.u, {P}.plot.v)") is None and not pg.is_visible('#pvSignChange'))
    pg.check('#pvSignOn'); pg.wait_for_timeout(200)
    ok('ticked again, it comes back as it was', shown()[0] is True and shown()[3] == 'wall' and 'off' not in sign())

    # ---------- kept, and read back ----------
    ok('a city read back keeps a sign, only what differs', ev("""() => sanitizeProjects([{ name: 'A', sign: { text: 'hi', side: 'right', mount: 'roof', size: 'big', at: [3.3, -200], off: true } },
        { name: 'B', sign: { side: 'left', mount: 'posts', size: 'small', at: 'x', text: '' } }, { name: 'C', sign: 'junk' }]).map(x => (x.p || x).sign || null)""")
       == [{'off': True, 'text': 'HI', 'side': 'right', 'mount': 'roof', 'size': 'big', 'at': [3.5, -140]}, None, None])
    ev("() => persistNow()"); pg.wait_for_timeout(300)
    pg.reload(); pg.wait_for_timeout(2200)
    got = ev(f"() => {P}.sign"); ok('it is still there after a reload', got == {'text': 'BEDS & MORE!', 'mount': 'wall', 'size': 'big', 'at': [-20.5, 5]}, got)

    # ---------- in both art styles (R1) ----------
    ev("() => ArtStyle.setStyle('old')"); pg.wait_for_timeout(200)
    ok('the old art style keeps the signs', ev("() => DB.projects.every(p => MapView._signAt(p, p.plot.u, p.plot.v))"))
    ev("() => ArtStyle.setStyle('new')")
    ev("() => MapView.setCam(Object.assign(MapView.camState(), { z: 4 }))"); ev(f"() => MapView.glideTo('{gp}')"); pg.wait_for_timeout(900)
    pg.screenshot(path=str(SHOTS / 'test92_map.png'))

    ok('no console errors', not errors, errors[:3])
    b.close()
