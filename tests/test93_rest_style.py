"""The rest of the city in the buildings' art style (0.3.28, Rest of the City Art, Round 1): the party particles and
lights, the map's bubbles and rings, the headlight beams, the shadows, Claude's drones on a task, the interface's icons
(colored), and the four parks and the code-drawn generic buildings drawn anew (three at 0.3.28, seven at 0.3.29, the
comms spire at 0.3.30), all with the new art style; Old, in Settings,
Look, brings back today's, the icons and the parks and buildings swapped in place."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, SAMPLE, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

PIX = """(c, x, y) => Array.from(c.getContext('2d').getImageData(x, y, 1, 1).data)"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { localStorage.setItem('nullovation-city:light', 'day'); } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    wait = lambda js, t=10000: until(pg, lambda: ev(js), t)
    P = f"DB.projects.find(p => p.name === '{SAMPLE}')"

    ok('with the new art style the rest of the city is drawn anew', ev('ArtStyle.isNew() && ArtMore.more()'))

    # ---------- the party particles ----------
    kinds = ev("""() => PARTICLE_IDS.map(id => { const out = []; for (let n = 0; n < ArtMore.nFrames(id); n++) { const s = ArtMore.sprite(id, n); out.push(s.at.s === 2 && s.width >= 3 && s.width <= 16); } return id + ':' + out.every(Boolean); })""")
    ok(f'every kind of particle has its sprites at the buildings\' pixel size, half a map pixel ({len(kinds)} kinds)', all(k.endswith(':true') for k in kinds), kinds)
    lit = ev("""() => { const s = ArtMore.sprite('stars', 0), d = s.getContext('2d').getImageData(0, 0, s.width, s.height).data, cols = new Set();
      for (let k = 0; k < d.length; k += 4) if (d[k + 3]) cols.add(d[k] + ',' + d[k + 1] + ',' + d[k + 2]); return cols.size; }""")
    ok(f'a star is lit and shaded, with a soft outline: more than its three colors of today ({lit})', lit >= 5)
    drawn = ev(f"""() => {{ const c = document.createElement('canvas'); c.width = 120; c.height = 120; const g = c.getContext('2d');
      const b = {{ t0: 0, parts: [{{ dx: 10, dy: -6, delay: 0, f: 0, ph: 0 }}, {{ dx: -12, dy: 4, delay: 0, f: 1, ph: 0.5 }}] }};
      g.setTransform(2, 0, 0, 2, 0, 0); ArtMore.drawBurst(g, 'hearts', b, 30, 30, 500, 1, 1500);
      const d = g.getImageData(0, 0, 120, 120).data; let n = 0; for (let k = 3; k < d.length; k += 4) n += d[k] > 0; return n; }}""")
    ok(f'a burst draws its particles ({drawn} pixels)', drawn > 60)
    tw = ev("""() => { const c = document.createElement('canvas'); c.width = 60; c.height = 60; const g = c.getContext('2d'); g.setTransform(4, 0, 0, 4, 0, 0);
      ArtMore.drawBurst(g, 'stars', { t0: 0, parts: [{ dx: 0, dy: 0, delay: 0, f: 0, ph: 0 }] }, 7, 1, 1250, 1, 1500);
      const d = g.getImageData(0, 0, 60, 60).data; let n = 0; for (let k = 3; k < d.length; k += 4) n += d[k] > 0; return n; }""")
    ok(f'and twinkles out as a small four point star ({tw} pixels at 4x)', 4 < tw < 80)

    # ---------- the party lights ----------
    lights = ev("""() => { const c = document.createElement('canvas'); c.width = 200; c.height = 120; const g = c.getContext('2d'); g.setTransform(2, 0, 0, 2, 0, 0);
      ArtMore.drawString(g, 10, 50, 80, 50, 0, 0, 11, 3);
      const d = g.getImageData(0, 0, 200, 120).data, cols = new Set(); for (let k = 0; k < d.length; k += 4) if (d[k + 3] === 255) cols.add(d[k] + ',' + d[k + 1] + ',' + d[k + 2]);
      return ['238,76,147', '255,227,138', '63,224,240'].map(x => cols.has(x)); }""")
    ok(f'the party lights hang their bulbs in the city\'s colors ({lights})', all(lights))

    # ---------- bubbles and rings ----------
    bub = ev("""() => { const c = document.createElement('canvas'); c.width = 60; c.height = 40; const g = c.getContext('2d'); g.setTransform(2, 0, 0, 2, 0, 0);
      ArtMore.drawBubble(g, { x: 2, y: 2, w: 13, h: 11, color: 'red', text: '12', icon: null }, { edge: '#5A1030', fill: '#E0356F', hi: '#FF7FA6', ink: '#FFFFFF' });
      const d = g.getImageData(0, 0, 60, 40).data, cols = {}; for (let k = 0; k < d.length; k += 4) if (d[k + 3]) { const key = d[k] + ',' + d[k + 1] + ',' + d[k + 2]; cols[key] = (cols[key] || 0) + 1; }
      return [cols['224,53,111'] || 0, cols['255,255,255'] || 0, cols['255,127,166'] || 0, Object.keys(cols).length]; }""")
    ok(f'a bubble: its fill, a finer white number, a light top edge and a shade ({bub})', bub[0] > 100 and bub[1] > 20 and bub[2] > 5 and bub[3] >= 5)
    corner = ev("""() => { const c = document.createElement('canvas'); c.width = 40; c.height = 30; const g = c.getContext('2d'); g.setTransform(2, 0, 0, 2, 0, 0);
      ArtMore.drawBubble(g, { x: 0, y: 0, w: 9, h: 11, color: 'grey', text: '3', icon: null }, { edge: '#7A7394', fill: '#F4F1F8', hi: '#FFFFFF', ink: '#2B2542' });
      const d = g.getImageData(0, 0, 3, 1).data; return [d[3], d[7], d[11]]; }""")
    ok(f'its corners rounder, cut by two pixels ({corner})', corner == [0, 0, 255])
    rings = ev("() => { const r = ArtMore.rings(); return [r.sel.half, r.sel.canvas.width, r.sel.canvas.height, r.sel.cx, r.sel.cy, r.hover.half]; }")
    ok(f'the rings are drawn at the buildings\' pixels, on the old rings\' spot ({rings})', rings == [True, 288, 148, 72, 37, True])
    glow = ev("""() => { const c = ArtMore.rings().sel.canvas, d = c.getContext('2d').getImageData(144, 0, 1, c.height).data; return [d[142 * 4 + 3], d[136 * 4 + 3], d[74 * 4 + 3]]; }""")
    ok(f'the picked ring: a solid rim, a soft glow inside it, the plot clear ({glow})', glow[0] == 255 and 0 < glow[1] < 120 and glow[2] == 0)

    # ---------- headlight beams ----------
    beam = ev("""() => { const c = document.createElement('canvas'); c.width = 80; c.height = 60; const g = c.getContext('2d'); g.setTransform(2, 0, 0, 2, 0, 0);
      ArtMore.drawBeam(g, 20, 15, [[3, 1.5], [18, 4], [14, 12]], 1);
      const d = g.getImageData(0, 0, 80, 60).data, al = new Set();
      for (let k = 3; k < d.length; k += 4) if (d[k]) al.add(d[k]); return [...al].sort((a, b) => a - b); }""")
    ok(f'a headlight beam in bands of light, brightest near the car ({beam})', len(beam) == 3)

    # ---------- shadows ----------
    sh = ev("""() => { const c = document.createElement('canvas'); c.width = 40; c.height = 20; const g = c.getContext('2d'); g.fillStyle = '#74C997'; g.fillRect(0, 0, 40, 20);
      g.setTransform(2, 0, 0, 2, 0, 0); ArtStyle.shadow(g, 10, 5, 3); g.setTransform(1, 0, 0, 1, 0, 0);
      const d = g.getImageData(0, 0, 40, 20).data, px = (x, y) => Array.from(d.slice((y * 40 + x) * 4, (y * 40 + x) * 4 + 3)); return [px(21, 10), px(15, 10), px(0, 0)]; }""")
    ok(f'a person\'s shadow is a shade of the grass it stands on, cast half a map pixel right ({sh})', sh[0][1] < sh[2][1] and sh[0][1] > sh[0][0] and sh[1] == sh[2])
    ok('a drone\'s shadow is smaller the higher it flies', ev("""() => { const n = alt => { const c = document.createElement('canvas'); c.width = 40; c.height = 20; const g = c.getContext('2d'); g.fillStyle = '#C9C2DC'; g.fillRect(0, 0, 40, 20);
      g.setTransform(2, 0, 0, 2, 0, 0); ArtMore.droneShadow(g, 10, 5, alt); const d = g.getImageData(0, 0, 40, 20).data; let k = 0; for (let i = 0; i < d.length; i += 4) k += d[i] !== 201; return k; }; return n(24) > n(90); }"""))
    pool = ev("""() => { const c = document.createElement('canvas'); c.width = 40; c.height = 20; const g = c.getContext('2d'); g.fillStyle = '#2B2542'; g.fillRect(0, 0, 40, 20);
      g.setTransform(2, 0, 0, 2, 0, 0); ArtMore.ghostShadow(g, 10, 5, 1, 'red', 1, 1); const d = g.getImageData(20, 10, 1, 1).data; return [d[0], d[1], d[2]]; }""")
    ok(f'at night a red ghost\'s shadow is a pool of its glow ({pool})', pool[0] > 60 and pool[0] > pool[1])

    # ---------- Claude's drones on a task ----------
    html = ev("() => T3.sample().innerHTML")
    ok('Claude\'s drones on a task are the Visor, Claude\'s crew on the map', 't3-drone vis' in html and 'class="f1"' not in html)
    ok('its rotor frames and looks are on the page', ev("() => { const s = document.getElementById('t3VisorCss'); return !!s && /t3-vis-rot/.test(s.textContent) && /data-lean=\"-1\"/.test(s.textContent); }"))

    # ---------- the icons ----------
    sun = ev("() => iconSvg('sun', 24)")
    ok('the icons are colored: the sun gold, lit and shaded', 'currentColor' not in sun and '#F2C75C' in sun and 'data-ic="sun"' in sun)
    ok('a sign keeps the text\'s color, lit and shaded', ev("() => { const s = iconSvg('plus', 24); return s.includes('fill:currentColor') && s.includes('color-mix'); }"))
    ok('an icon keeps its size', ev("() => iconSvg('doc', 18).includes('width=\"18\" height=\"18\"')"))
    ok("an icon given its own accent, on a colored button, keeps the text's color with it: Open in Claude's white spark", ev("() => { const s = iconSvg('claude', 14, '#FFFFFF'); return s.includes('fill:#FFFFFF') && !s.includes('#F29A74'); }"))
    ev("() => { const d = document.createElement('div'); d.id = 't93Icons'; d.innerHTML = iconSvg('moon', 20) + iconSvg('star', 16); document.body.appendChild(d); }")

    # ---------- the parks and generic buildings ----------
    keys = ev("() => Object.keys(ART_NEW).sort()")
    ok(f'the four parks and eleven generic buildings are drawn anew ({keys})', keys == ['g:comms-spire', 'g:data-tower', 'g:greenhouse-dome', 'g:habitat-pod', 'g:hangar', 'g:home', 'g:kiosk', 'g:power-station', 'g:research-lab',
       'g:workshop', 'g:worksite', 'lot:garden', 'lot:park', 'lot:plaza', 'lot:pond'])
    wait("() => Object.keys(ART_NEW).every(k => Art.get(k))")
    ok('with the new art the city shows their new drawings', ev("() => Object.keys(ART_NEW).every(k => Art.get(k) && Art.get(k).url === ART_NEW[k])"))
    ok('the other parks and buildings keep theirs', ev("() => Art.get('g:city-hall').url === GENERICS.find(g => g.id === 'city-hall').url && Art.get('lot:playground').url === LOTS.find(l => l.id === 'playground').url"))
    sizes = ev("() => Object.keys(ART_NEW).filter(k => k.startsWith('g:')).sort().map(k => { const a = Art.get(k); return [a.w + a.trimmed.left + a.trimmed.right, a.h + a.trimmed.top + a.trimmed.bottom]; })")
    ok(f'each keeps its canvas ({sizes})', sizes == [[256, 329], [256, 314], [256, 137], [256, 136], [256, 146], [256, 142], [256, 133], [256, 164], [256, 164], [256, 164], [256, 239]])

    pg.mouse.move(700, 450)
    ev(f"() => {{ const p = {P}; MapView.select(p.id); MapView.setBubbleMode('all'); Celebrate.burst(p); }}"); pg.wait_for_timeout(500)
    pg.screenshot(path=str(SHOTS / 'test93_new_day.png'))
    ev("() => { Light.setMode('night'); MapView.invalidate(); }"); pg.wait_for_timeout(500)
    pg.screenshot(path=str(SHOTS / 'test93_new_night.png'))
    ev("() => { Light.setMode('day'); MapView.invalidate(); }")

    # ---------- the Building panel's particle tiles ----------
    ev(f"() => FullView.open({P}.id)"); pg.wait_for_timeout(600)
    pg.click('#pvScene'); pg.wait_for_timeout(500); pg.click('#pvPartsChange'); pg.wait_for_timeout(500)
    n = ev("() => document.querySelectorAll('.pv-particles .pick-particle canvas').length")
    ok(f'the Building panel\'s tiles show the new particles ({n} tiles)', n == len(kinds))
    pg.screenshot(path=str(SHOTS / 'test93_tiles.png'))
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)

    # ---------- Old brings back today's ----------
    ev("() => { ArtStyle.setStyle('old'); MapView.invalidate(); }"); pg.wait_for_timeout(300)
    ok('with Old nothing of it is drawn', not ev('ArtMore.more()'))
    ok('the icons on the page are drawn again in place, in one color', ev("() => { const s = document.querySelectorAll('#t93Icons svg'); return s.length === 2 && [...s].every(x => x.innerHTML.includes('currentColor')) && s[0].getAttribute('width') === '20' && s[1].getAttribute('width') === '16'; }"))
    ok('Claude\'s drones on a task are today\'s again', 'class="f1"' in ev("() => T3.sample().innerHTML"))
    today = "k => { const [kind, id] = k.split(':'); return Art.get(k).url === (kind === 'g' ? GENERICS : LOTS).find(x => x.id === id).url; }"
    ok('the parks and generic buildings go back to today\'s drawings, every one', wait(f"() => Object.keys(ART_NEW).every({today})", 5000))
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(SHOTS / 'test93_old.png'))
    ev("() => { ArtStyle.setStyle('new'); MapView.invalidate(); }"); pg.wait_for_timeout(300)
    ok('back to New, the icons are colored again in place', ev("() => [...document.querySelectorAll('#t93Icons svg')].every(x => !x.innerHTML.includes('currentColor'))"))
    ok('and the new drawings come back, every one', wait("() => Object.keys(ART_NEW).every(k => Art.get(k).url === ART_NEW[k])", 5000))

    ok('no console errors', not errors, errors[:5])
    b.close()
