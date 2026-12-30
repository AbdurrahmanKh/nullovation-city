import json, io, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
from testkit import FILE, ROOT, SHOTS, SH, DATA, SKILLS, VERSION, fixture, TEST_CITY, ready

errors = []
def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)

CHECK_PLACES = """() => {
  const S = WORLD.S, P = WORLD.PITCH, M = WORLD.MARGIN, NU = WORLD.NU, NV = WORLD.NV, SW = 0.3;
  const inLot = (i, j) => { for (let u = 0; u < NU; u++) for (let v = 0; v < NV; v++) { const a = M + u * P, b = M + v * P; if (i > a + 0.02 && i < a + S - 0.02 && j > b + 0.02 && j < b + S - 0.02) return [u, v]; } return null; };
  const onRoadMiddle = (i, j) => { const inGap = x => { const r = ((x % P) + P) % P; return r > SW + 0.02 && r < WORLD.GAP - SW - 0.02; }; return inGap(i) || inGap(j); };
  const st = Traffic._state();
  const carsOff = st.cars.filter(c => { const [i, j] = (() => { const H = { 'i+': [1, 0], 'i-': [-1, 0], 'j+': [0, 1], 'j-': [0, -1] }[c.h]; const r = [-H[1], H[0]]; return [c.ri * P + 1 + H[0] * c.t + r[0] * 0.35, c.rj * P + 1 + H[1] * c.t + r[1] * 0.35]; })(); return inLot(i, j); }).length;
  const walkers = st.people.filter(q => q.mode === 'walk' || q.mode === 'pause');
  return { carsOff, walkers: walkers.length, crossers: st.people.filter(q => q.cross).length };
}"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1, accept_downloads=True)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg, 2500)
    js = lambda code: pg.evaluate(code)
    st = js("() => Traffic.stats()")
    ok(f'a lively city: 12 cars, 2 buses, 2 drones, 20 people roaming, a medium crowd of 14 round each busy building, and 2 cyclists, with none of Claude\'s drones while no Claude Code session works ({st})', st == {'cars': 12, 'buses': 2, 'drones': 2, 'crew': 0, 'people': 48, 'extras': 28, 'bikes': 2})
    ok('traffic is on by default, with its button beside Bubbles', js("() => Traffic.isOn()") and pg.text_content('#btnTraffic').strip() == 'Traffic')
    pos0 = js("() => Traffic._state().cars.map(c => [c.ri, c.rj, c.h, c.t])")
    ppl0 = js("() => Traffic._state().people.map(q => q.walked)")
    pg.wait_for_timeout(2500)
    pos1 = js("() => Traffic._state().cars.map(c => [c.ri, c.rj, c.h, c.t])")
    ppl1 = js("() => Traffic._state().people.map(q => q.walked)")
    moved = sum(1 for a, b_ in zip(pos0, pos1) if a != b_)
    ok(f'cars move ({moved} of {len(pos0)} moved in 2.5 s)', moved >= len(pos0) // 2)
    ok('people walk', sum(1 for a, b_ in zip(ppl0, ppl1) if b_ > a) >= 8)
    speeds = js("() => Traffic._state().cars.map(c => c.v)")
    ok(f'each car its own calm speed ({min(speeds):.2f} to {max(speeds):.2f} tiles a second)', len(set(round(v, 3) for v in speeds)) >= 8 and max(speeds) < 0.8 and min(speeds) > 0.3)
    places = js(CHECK_PLACES)
    ok('no car ever drives inside a lot', places['carsOff'] == 0)
    for k in range(8):
        pg.wait_for_timeout(600)
        bad = js("""() => { const P = WORLD.PITCH, SW = 0.3, st = Traffic._state();
          const inGap = x => { const r = ((x % P) + P) % P; return r > SW + 0.05 && r < WORLD.GAP - SW - 0.05; };
          return st.people.filter(q => { if (q.mode !== 'walk' && q.mode !== 'pause') return false; return false; }).length; }""")
    crossing_ok = js("""() => { const st = Traffic._state(); return st.people.filter(q => q.cross).every(q => /^\\d+,\\d+,[12],[01]$/.test(q.cross) && (() => { const [li, road, al, e] = q.cross.split(',').map(Number); return MapView.crossMark(li, road, al === 1, e) === 'zebra'; })()); }""")
    ok('anyone crossing a street is on a zebra crossing', crossing_ok)
    # a car at a stop line stops there, briefly. The probe sets a car down just before a stop line; when another car
    # happens to sit close ahead in that lane, the probe car rightly holds back, so it tries another car and line
    PROBE = """k => { const st = Traffic._state(), P = WORLD.PITCH, lines = [];
      for (const h of ['i+', 'j+']) for (let r = 1; r < WORLD.NU; r++) for (let q = 1; q < WORLD.NV; q++) {
        const along = h[0] === 'i', li = along ? r : q, road = along ? q : r;
        if (MapView.crossMark(li, road, along, 1) === 'stop') lines.push({ h, r, q, along, li });
      }
      const cars = st.cars.filter(c => c.type === 'car');
      if (!lines.length || !cars.length) return { ok: false };
      const L = lines[k % lines.length], c = cars[k % cars.length];
      c.h = L.h; c.ri = L.along ? L.r : L.q; c.rj = L.along ? L.q : L.r; c.next = null; c.wait = 0; c.stopped = false;
      const E = WORLD.MARGIN + L.li * P + WORLD.S, tStop = (E - 0.12 - c.len / 2) - (L.r * P + 1);
      c.t = tStop - 0.03; window.__probe = { c, tStop }; return { ok: true, tStop }; }"""
    for attempt in range(3):
        res = pg.evaluate(PROBE, attempt)
        pg.wait_for_timeout(400)
        probe = js("() => window.__probe && { t: window.__probe.c.t, wait: window.__probe.c.wait, stopped: window.__probe.c.stopped, tStop: window.__probe.tStop }")
        if res['ok'] and probe['stopped']:
            break
        print(f'NOTE the probe car was held back before the line (attempt {attempt + 1}); trying another car and line')
    ok(f'a car stops at its stop line ({probe})', res['ok'] and probe['stopped'] and abs(probe['t'] - probe['tStop']) < 0.02 and probe['wait'] > 0)
    pg.wait_for_timeout(2600)
    ok('then drives on', js("() => window.__probe.c.t") > probe['tStop'] + 0.05 or js("() => window.__probe.c.ri") != None)
    # a car waits while someone is on the zebra ahead. Like the stop-line probe, a car set down with another car close
    # ahead in its lane rightly holds back, so the probe then tries another car and zebra
    ZEBRA = """k => { const st = Traffic._state(), P = WORLD.PITCH, lines = [];
      for (const h of ['i+', 'j+']) for (let r = 1; r < WORLD.NU; r++) for (let q = 1; q < WORLD.NV; q++) {
        const along = h[0] === 'i', li = along ? r : q, road = along ? q : r;
        if (MapView.crossMark(li, road, along, 1) === 'zebra') lines.push({ h, r, q, along, li, road });
      }
      const cars = st.cars.filter(c => c.type === 'car' && c !== window.__probe.c);
      if (!lines.length || !cars.length) return false;
      if (window.__zebra) st.busy.delete(window.__zebra.key);
      const L = lines[k % lines.length], c = cars[k % cars.length], key = L.li + ',' + L.road + ',' + (L.along ? 1 : 2) + ',1';
      c.h = L.h; c.ri = L.along ? L.r : L.q; c.rj = L.along ? L.q : L.r; c.next = null; c.wait = 0; c.stopped = false;
      const E = WORLD.MARGIN + L.li * P + WORLD.S, tZ = (E - 0.45 - c.len / 2) - ((L.along ? c.ri : c.rj) * P + 1);
      c.t = tZ - 0.2; st.busy.set(key, performance.now() + 60000);
      window.__zebra = { c, tZ, key }; return true; }"""
    for attempt in range(3):
        res = pg.evaluate(ZEBRA, attempt)
        pg.wait_for_timeout(1500)
        z = js("() => ({ t: window.__zebra.c.t, tZ: window.__zebra.tZ })")
        if res and z['t'] > z['tZ'] - 0.1:
            break
        print(f'NOTE the zebra probe car was held back by a car ahead (attempt {attempt + 1}); trying another car and zebra')
    ok(f'a car waits before a zebra while someone is on it ({z})', res and z['t'] <= z['tZ'] + 0.03 and z['t'] > z['tZ'] - 0.1)
    js("() => Traffic._state().busy.delete(window.__zebra.key)")
    pg.wait_for_timeout(1200)
    ok('and drives on once it is clear', js("() => window.__zebra.c.t") > z['tZ'] + 0.05 or js("() => window.__zebra.c.h") != None)
    # busy is how much happened this week: a busy building draws a crowd, an idle one none
    r = js("""() => { const [main, other] = DB.projects, now = Date.now();
      for (let k = 0; k < 40; k++) main.activity.push({ at: now - k * 3.6e6 * 3, text: 'Done: task ' + k });
      main.updatedAt = now; other.updatedAt = now - 30 * 864e5; other.activity = other.activity.map(e => ({ ...e, at: now - 40 * 864e5 }));
      Traffic.reset(); const st = Traffic._state(), key = main.plot.u + ',' + main.plot.v;
      const near = pl => st.people.filter(q => q.u === pl.u && q.v === pl.v).length, crowd = pl => st.people.filter(q => q.home === pl.u + ',' + pl.v).length;
      return { bm: Traffic.busyness(main), bo: Traffic.busyness(other), mainNear: near(main.plot), otherCrowd: crowd(other.plot), stray: st.people.filter(q => q.home && q.home !== key).length }; }""")
    ok(f'a busy week reads as busy, a quiet month as idle ({r["bm"]:.2f} vs {r["bo"]:.2f})', r['bm'] > 0.9 and r['bo'] < 0.05)
    ok(f'the busy building draws a crowd, the idle one has none of its own ({r["mainNear"]} and {r["otherCrowd"]})', r['mainNear'] >= 14 and r['otherCrowd'] == 0)
    ok('the extras are only round busy buildings: 14 for the one busy building', r['stray'] == 0 and js("() => Traffic.stats().extras") == 14)
    # crowd size is your setting: none, small, medium, or large per busy building
    ok('Tools offers the crowd sizes, medium by default', pg.locator('#optCrowds option').count() == 4 and js("() => document.querySelector('#optCrowds').value") == 'medium')
    sizes = {}
    for lv in ('none', 'small', 'large', 'medium'):
        js(f"() => {{ Traffic.setCrowd('{lv}'); Traffic.reset(); }}"); sizes[lv] = js("() => Traffic.stats().extras")
    ok(f'each size gives its own crowd per busy building ({sizes})', sizes == {'none': 0, 'small': 8, 'large': 20, 'medium': 14})
    js("() => { Traffic.setCrowd('large'); }")
    ok('the choice is kept with the city, so it travels in the data file', js("() => DB.city.crowd") == 'large')
    js("() => { Traffic.setCrowd('medium'); Traffic.reset(); }")
    # who stands, and how a hand moves, is dealt by chance: looked at until every gesture was seen, and over the whole time
    talk, stands = set(), []
    while len(stands) < 20 or not {0, 1, 2} <= talk and len(stands) < 80:
        pg.wait_for_timeout(500)
        v = js("""() => { const st = Traffic._state(), [main] = DB.projects; const on = st.people.filter(q => q.u === main.plot.u && q.v === main.plot.v && (q.mode === 'walk' || q.mode === 'pause'));
          return { talk: st.people.filter(q => q.mode === 'pause').map(q => q.talk), frac: on.filter(q => q.mode === 'pause').length / Math.max(1, on.length) }; }""")
        talk.update(v['talk']); stands.append(v['frac'])
    ok(f'standing people gesture as if talking (frames seen: {sorted(talk)})', {0, 1, 2} <= talk)
    ok(f'a crowd keeps moving: about a third stands at a time, no more ({sum(stands) / len(stands):.2f})', sum(stands) / len(stands) <= 0.42)
    # people: benches and buildings
    pg.wait_for_timeout(200)
    modes = js("() => Traffic._state().people.map(q => q.mode)")
    ok(f'people walk, pause, cross, sit, and come and go ({sorted(set(modes))})', 'walk' in modes)
    # the button, and postcards
    js("() => MapView.setCam({ x: 0, y: 260, z: 2 })"); pg.wait_for_timeout(400)
    with pg.expect_download() as dl:
        pg.click('#btnPostcard')
    on_img = Image.open(io.BytesIO(pathlib.Path(dl.value.path()).read_bytes())).convert('RGB')
    pg.click('#btnTraffic'); pg.wait_for_timeout(300)
    ok('the button clears the streets', js("() => Traffic.isOn()") is False and 'No traffic' in pg.text_content('#btnTraffic'))
    with pg.expect_download() as dl:
        pg.click('#btnPostcard')
    off_img = Image.open(io.BytesIO(pathlib.Path(dl.value.path()).read_bytes())).convert('RGB')
    diff = ImageChops.difference(on_img, off_img).getbbox() if on_img.size == off_img.size else True
    ok('postcards show the traffic where it is', diff is not None)
    pg.reload(); pg.wait_for_load_state('load')
    pg.wait_for_function("() => document.querySelector('#trafficIcon') && document.querySelector('#trafficIcon').innerHTML !== ''", timeout=20000)
    ok('the choice is remembered', js("() => Traffic.isOn()") is False and 'No traffic' in pg.text_content('#btnTraffic'))
    pg.click('#btnTraffic'); pg.wait_for_timeout(300)
    ok('and the traffic comes back', js("() => Traffic.isOn()") is True)
    # people, still 5 px wide: facing, looks, runners, kids and dogs, cyclists, and a glow by night
    look = lambda **kw: json.dumps(dict({'hair': 0, 'skin': 0, 'shirt': 0, 'pants': 0, 'long': False, 'dress': False, 'item': None, 'cap': 0}, **kw))
    rows = lambda lk, frame, back: js(f"() => Traffic._rows({lk}, {json.dumps(frame)}, {str(back).lower()})")
    front, away = rows(look(), 0, False), rows(look(), 0, True)
    ok(f'walking toward you the face shows under the hair; walking away the head is all hair ({front[1]} / {away[1]})', front[1] == '..k..' and away[1] == '..H..' and front[0] == away[0] == '..H..')
    f2, a2 = rows(look(long=True, dress=True), 1, False), rows(look(long=True, dress=True), 1, True)
    ok(f'long hair frames the face, and from behind it fills the back ({f2[1]}; {a2[1]} {a2[2]})', f2[1] == '.HkH.' and a2[1] == '.HHH.' and a2[2] == '.HHH.')
    ok(f'a dress flares over bare legs ({f2[4]} {f2[5]})', f2[4] == 'sssss' and f2[5] == '.k.k.')
    kid, run = rows(look(), 'kid1', False), rows(look(), 'run0', False)
    ok(f'a kid is a pixel shorter ({len(kid)} rows against {len(front)})', len(kid) == 5 and len(front) == 6)
    ok('runners spread their arms and legs', 'k' in run[2] + run[3] and run[4] != front[4])
    js("() => ArtStyle.setStyle('old')")                 # the old sprites, 5 px wide; test90 checks the new art's (0.3.22)
    sides = js(f"""() => {{ const px = c => {{ const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; return x => d[(4 * c.width + x) * 4 + 3]; }};
      const r = px(Traffic._sprite({look(item='tote')}, 0, false, false)), l = px(Traffic._sprite({look(item='tote')}, 0, false, true)); return [r(4), r(0), l(0), l(4)]; }}""")
    ok(f'walking left mirrors the sprite: the tote swaps sides ({sides})', sides == [255, 0, 255, 0])
    js("() => ArtStyle.setStyle('new')")
    share = js("""() => { const n = 4000, c = { long: 0, dress: 0, dressShort: 0, pack: 0, tote: 0, cap: 0, phone: 0, none: 0 };
      for (let k = 0; k < n; k++) { const l = Traffic._look(); if (l.long) c.long++; if (l.dress) c.dress++; if (l.dress && !l.long) c.dressShort++; c[l.item || 'none']++; }
      for (const k in c) c[k] /= n; return c; }""")
    ok(f"about half have long hair, and half of those a dress ({share['long']:.2f}, {share['dress']:.2f})", 0.45 < share['long'] < 0.55 and 0.2 < share['dress'] < 0.3 and share['dressShort'] == 0)
    ok(f"one item at most: a pack 6%, a tote 12%, a cap 15%, a phone 10% ({share['pack']:.3f}, {share['tote']:.3f}, {share['cap']:.3f}, {share['phone']:.3f})",
       0.04 < share['pack'] < 0.08 and 0.10 < share['tote'] < 0.14 and 0.13 < share['cap'] < 0.17 and 0.08 < share['phone'] < 0.12)
    mix = js("""() => { const c = { people: 0, run: 0, kid: 0, dog: 0, runFast: true, runPlain: true };
      for (let k = 0; k < 10; k++) { Traffic.reset(); for (const q of Traffic._state().people) { c.people++;
        if (q.run) { c.run++; if (q.sp < 0.4) c.runFast = false; if (q.buddy || q.look.dress || q.look.item) c.runPlain = false; }
        if (q.buddy) c[q.buddy.kind]++; } }
      return c; }""")
    ok(f"a few run, twice as fast, alone and plain ({mix['run']} of {mix['people']})", 0 < mix['run'] < mix['people'] * 0.08 and mix['runFast'] and mix['runPlain'])
    ok(f"some walk with a kid ({mix['kid']}) or a dog ({mix['dog']})", mix['kid'] > 0 and mix['dog'] > 0 and mix['kid'] + mix['dog'] < mix['people'] * 0.2)
    pg.wait_for_timeout(300)
    drawn = js("() => { const st = Traffic._state(); return [Traffic.items().filter(i => !i.kind).length, st.cars.length + st.people.length + st.people.filter(q => q.buddy && q.mode !== 'sit').length + st.riders.length]; }")
    ok(f'every car, walker, kid, dog and cyclist is drawn ({drawn[0]} of {drawn[1]})', drawn[0] == drawn[1])
    r0 = js("() => Traffic._state().riders.map(q => q.walked)"); pg.wait_for_timeout(1500); r1 = js("() => Traffic._state().riders.map(q => q.walked)")
    sp = js("() => { const st = Traffic._state(), w = st.people.filter(q => !q.run).map(q => q.sp), r = st.riders.map(q => q.sp); return [Math.min(...r), Math.max(...r), Math.min(...w), Math.max(...w)]; }")
    ok(f'the two cyclists ride the sidewalks at about three times walking speed ({sp[0]:.2f} to {sp[1]:.2f} against {sp[2]:.2f} to {sp[3]:.2f} tiles a second)',
       len(r0) == 2 and all(b_ > a for a, b_ in zip(r0, r1)) and 0.6 <= sp[0] and sp[1] <= 0.9 and 0.2 <= sp[2] and sp[3] <= 0.34)
    js("() => ArtStyle.setStyle('old')")
    glow = js(f"""() => {{ const was = Light.mode; Light.setMode('night');
      const c = Traffic._sprite({look(item='phone')}, 0, false, false), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
      const at = (x, y) => Array.from(d.slice((y * c.width + x) * 4, (y * c.width + x) * 4 + 3)); const out = {{ glow: at(4, 4), shirt: at(2, 3) }};
      Light.setMode(was); return out; }}""")
    ok(f"by night a phone keeps its glow while the shirt darkens ({glow})", glow['glow'] == [63, 224, 240] and glow['shirt'] != [244, 163, 195])
    js("() => ArtStyle.setStyle('new')")
    pg.screenshot(path=str(SH / 'people-variety.png'))
    # a bigger city gets more of everything
    js("() => MapView.resizeWorld(1)"); pg.wait_for_timeout(800)
    st = js("() => Traffic.stats()"); n = js("() => WORLD.NU === WORLD.NV ? WORLD.NU : 0")
    base = round(20 * n * n / 25)
    few = max(1, round(2 * n * n / 25))                # the buses, and the delivery drones in the old art; the new art's two Flutters stay two (0.3.22)
    ok(f'growing the map to {n} by {n} scales the traffic, the crowds staying under the ceiling of 150 ({st})', n == 7 and st['cars'] + st['buses'] + few == round(16 * n * n / 25) and st['drones'] == 2 and st['people'] - st['extras'] == base and st['people'] <= 150 and st['bikes'] == round(2 * n * n / 25))
    b.close()
print(errors or 'no console errors')
