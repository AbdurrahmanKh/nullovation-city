"""The art style (0.3.22, "make the entire city uses the buildings art style"): what moves in the city, and its streets,
in the buildings' style by default, the old style kept in Settings, Look, to go back to. With the new art the drones take
on jobs: the two Flutters ship a ticked task off the map and bring a repeat back, nothing waiting when both are busy;
Claude's crew show how Claude is doing; a Copter brings Claude's update. The city's own change comes first, at once."""
from playwright.sync_api import sync_playwright
from testkit import fast_clock, pass_time, FILE, SHOTS, TEST_CITY, SAMPLE, until, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1); fast_clock(ctx)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { localStorage.setItem('nullovation-city:light', 'day'); } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    P = f"DB.projects.find(p => p.name === '{SAMPLE}')"
    jobs = lambda: ev("() => Traffic._state().drones.map(d => d.job ? d.job.kind + ':' + d.job.ph : 'wander')")
    wait = lambda js, t=10000: until(pg, lambda: ev(js), t)
    sprite = lambda: ev("() => { const s = Traffic._sprite(Traffic._look(), 0, false, false); return [s.width, s.height, s.at.s]; }")

    # ---------- the new art by default ----------
    ok('the new art is the default', ev('ArtStyle.style()') == 'new' and ev('ArtStyle.isNew()'))
    ok(f'people are drawn at the buildings\' pixel size, shown at half ({sprite()})', sprite() == [10, 13, 2])
    ok('every sprite stands on its anchor: a dog, a cyclist, a car, the truck', ev("""() => { const l = { hair: 0, skin: 0, shirt: 0, pants: 0, frame: 0 };
      return [ArtStyle.dog('#9C7C6B', 0, false).at.s, ArtStyle.bike(l, 0, false, false, { HAIR: ['#2B2542'], SKIN: ['#FFB797'], SHIRTS: ['#F4A3C3'], PANTS: ['#2B2542'], CAPS: ['#B7A5F0'], PACK: '#F29A74', TOTE: '#FFE38A', GLOW: '#3FE0F0', BIKES: ['#8E7BD0'] }).at.s,
        ArtStyle.car({ type: 'car', color: 0, h: 'i+' }, ['#F4A3C3']).at.s, ArtStyle.truck('j+', 0).at.s]; }""") == [2, 2, 2, 2])
    walk = ev("() => [0, 0.08, 0.16, 0.24, 0.32].map(w => ArtStyle.walkFrame(w))")
    ok(f'a 4-frame walk ({walk})', walk == ['w0', 'w1', 'w2', 'w3', 'w0'])
    ok('a 6-frame dance', len(set(ev("() => [0, 240, 480, 720, 960, 1200].map(t => ArtStyle.danceFrame(t, 0))"))) == 6)
    k_new = ev("() => MapView._groundHash(2, 2, -40, 0, 80, 40)")
    look = "{ hair: 0, skin: 0, shirt: 0, pants: 0, long: false, dress: false, item: 'tote', cap: 0 }"
    tote = ev(f"""() => {{ const cols = c => {{ const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, out = [];
      for (let x = 0; x < c.width; x++) {{ let n = 0; for (let y = 0; y < c.height; y++) n += d[(y * c.width + x) * 4 + 3] > 0; out.push(n); }} return out; }};
      return [cols(Traffic._sprite({look}, 0, false, false)), cols(Traffic._sprite({look}, 0, false, true))]; }}""")
    ok('walking left mirrors the new sprite: the tote swaps sides', tote[0] == tote[1][::-1] and tote[0] != tote[1])
    glow = ev("""() => { const was = Light.mode; Light.setMode('night');
      const c = Traffic._sprite({ hair: 0, skin: 0, shirt: 0, pants: 0, long: false, dress: false, item: 'phone', cap: 0 }, 0, false, false), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
      let glow = 0, pink = 0; for (let k = 0; k < d.length; k += 4) { if (d[k] === 63 && d[k + 1] === 224 && d[k + 2] === 240) glow++; if (d[k] === 244 && d[k + 1] === 163 && d[k + 2] === 195) pink++; }
      Light.setMode(was); return [glow, pink]; }""")
    ok(f"by night the new people's phones keep their glow while the shirt darkens ({glow})", glow[0] > 0 and glow[1] == 0)

    # ---------- the two Flutters ----------
    ev("() => { DB.city.street = 2; Traffic.reset(); }")
    ok(f'two Flutters deliver, whatever the street traffic ({ev("Traffic.stats().drones")})', ev('Traffic.stats().drones') == 2)
    ok('they wander, carrying nothing', jobs() == ['wander', 'wander'] and ev("() => Traffic._state().drones.every(d => !d.cargo || d.cargo === 'none')"))
    r = ev(f"() => {{ const p = {P}, n = openTasks(p).length; tickTask(p, openTasks(p)[0]); return [n, openTasks(p).length, Traffic._state().drones.filter(d => d.job).length]; }}")
    ok(f'a tick counts at once, and the nearest free Flutter takes its parcel ({r})', r[1] == r[0] - 1 and r[2] == 1)
    ok('the parcel waits on the building\'s roof', ev("() => Traffic._state().jitems.filter(it => it.kind === 'parcel' && it.e > 6).length") == 1)
    roof = ev(f"() => MapView.roofOf({P})")
    ok(f'the roof\'s spot is its right shoulder, over the plot ({roof})', roof['h'] > 6 and roof['dx'] > 0)
    ev(f"() => {{ const p = {P}; tickTask(p, openTasks(p)[0]); }}")
    ok('a second tick goes to the other Flutter', sorted(j.split(':')[0] for j in jobs()) == ['ship', 'ship'])
    r = ev(f"() => {{ const p = {P}, n = openTasks(p).length; tickTask(p, openTasks(p)[0]); return [n, openTasks(p).length, Traffic._state().drones.filter(d => d.job).length, Traffic._state().jitems.filter(it => it.kind === 'parcel').length]; }}")
    ok(f'with both busy a third tick still counts, and nothing happens or waits ({r})', r[1] == r[0] - 1 and r[2] == 2 and r[3] <= 2)
    ok('a Flutter ships it off the map, out of sight a moment', wait("() => Traffic._state().drones.some(d => d.job && d.job.ph === 'away' && d.hidden)", 15000))
    wait("() => Traffic._state().drones.every(d => !d.job)", 20000)
    ok('and both come straight back to wander', jobs() == ['wander', 'wander'])

    # ---------- a repeat comes back on its date ----------
    ev(f"""() => {{ const p = {P}, t = openTasks(p).find(x => !x.repeat); t.repeat = {{ every: 'day', n: 7 }}; t.due = ymd(Date.now() + 864e5); t.waiting = true; window.__rep = t.id; Traffic._repeats(); }}""")
    n0 = ev(f"() => openTasks({P}).length")
    ev(f"() => {{ const t = {P}.todos.find(x => x.id === __rep); t.due = ymd(Date.now()); MapView.invalidate(); }}")
    ok('a repeat whose date came is open again at once', ev(f"() => openTasks({P}).length") == n0 + 1)
    wait("() => Traffic._state().drones.some(d => d.job && d.job.kind === 'back')", 6000)
    ok('and a Flutter brings its parcel back', ev("() => Traffic._state().drones.some(d => d.job && d.job.kind === 'back')"))
    ok('setting it down on the roof with a sparkle', wait("() => Traffic._state().jitems.some(it => it.kind === 'parcel' && it.spark)", 15000))

    # ---------- a Copter brings Claude's update ----------
    ok('Claude\'s update lands: a Copter flies in', ev(f"() => Traffic.mail({P})") and ev("() => Traffic._state().jdrones.length") == 1)
    ok('it lowers an envelope on its line onto the roof', wait("() => Traffic._state().jdrones.some(c => c.cord > 3) && true", 15000) and wait("() => Traffic._state().jitems.some(it => it.kind === 'envelope')", 15000))
    wait("() => !Traffic._state().jdrones.length", 15000)
    ok('and flies off', ev("() => Traffic._state().jdrones.length") == 0)

    # ---------- Claude's crew: their moods ----------
    ev(f"""() => {{ window.__fake = {{}}; const real = ClaudeWork.statusOf; ClaudeWork.statusOf = (p, all) => __fake[p.id] || real(p, all);
      window.__claude = state => {{ const s = {{ state, at: Date.now() }}; __fake[{P}.id] = {{ state, count: 1, session: s, sessions: [s] }}; }}; }}""")
    crew = lambda: ev(f"() => {{ const p = {P}, k = p.plot.u + ',' + p.plot.v; return Traffic._state().cdrones.filter(d => d.plot === k && !d.leaving).map(d => (d.mood || '') + (d.there ? '@' : '~') + (d.next ? '>' + d.next : '')); }}")
    ev("() => __claude('working')")
    wait(f"() => Traffic._state().cdrones.filter(d => !d.leaving).length === 4", 3000)
    ok(f'Claude works: four Visors fly in ({crew()})', len(crew()) == 4 and all(c.startswith('work') for c in crew()))
    ev("() => __claude('done')")
    wait("() => Traffic._state().cdrones.some(d => d.next === 'done')", 3000)
    ok('Claude finishes while they fly in: they keep coming, to finish there', all('>done' in c or c.startswith('done') for c in crew()) and len(crew()) == 4)
    ok('there, their mood is done: a loop round the building', wait("() => Traffic._state().cdrones.some(d => d.mood === 'done' && d.loop != null)", 20000))
    wait("() => !Traffic._state().cdrones.length", 30000)
    ok('then home', ev("() => Traffic._state().cdrones.length") == 0)
    ev("() => __claude('working')")
    wait("() => Traffic._state().cdrones.filter(d => d.there).length === 4", 20000)
    ev("() => __claude('waiting')")
    wait("() => Traffic._state().cdrones.every(d => d.mood === 'ask')", 3000)
    ok('Claude asks: they stop in a row along the front, gold eyes', ev("() => Traffic._state().cdrones.every(d => d.mood === 'ask')"))
    ev("() => __claude('failed')")
    wait("() => Traffic._state().cdrones.every(d => d.mood === 'fail')", 3000)
    ok('Claude stops on an error: they sink, then limp home', ev("() => Traffic._state().cdrones.every(d => d.mood === 'fail' && d.altTo < d.alt)"))
    ev("() => { delete __fake[" + P + ".id]; }")
    pg.screenshot(path=str(SHOTS / 'test90_new_day.png'))
    ev("() => { Light.setMode('night'); MapView.invalidate(); }"); pg.wait_for_timeout(400)
    pg.screenshot(path=str(SHOTS / 'test90_new_night.png'))
    ev("() => { Light.setMode('day'); MapView.invalidate(); }")

    # ---------- the old style, in Settings, Look ----------
    ev("() => Settings.open('look')"); pg.wait_for_timeout(300)
    ok(f'Settings, Look, has Art style, New picked ({pg.text_content("#optArt .set-dd")})', pg.text_content('#optArt .set-dd').startswith('New'))
    pg.click('#optArt .set-dd'); pg.click('#optArt .set-choice[data-value="old"]'); pg.wait_for_timeout(300)
    ok('picking Old draws the old style', ev('ArtStyle.style()') == 'old' and sprite() == [5, 8, 1])
    ok('kept on this computer', ev("() => localStorage.getItem('nullovation-city:art')") == 'old')
    ok('Art style, and the Look tab, wear the dot of a setting changed', ev("() => document.querySelector('#setBody [data-set=\"art\"]').classList.contains('changed') && document.querySelector('#setTabs .set-tab[data-tab=\"look\"]').classList.contains('changed')"))
    ok('the streets are drawn as before', ev("() => MapView._groundHash(2, 2, -40, 0, 80, 40)") != k_new)
    wait("() => Traffic.stats().drones === 4", 3000)
    ok(f'the delivery drones follow the street traffic again ({ev("Traffic.stats().drones")})', ev('Traffic.stats().drones') == 4)
    r = ev(f"() => {{ const p = {P}; tickTask(p, openTasks(p)[0]); return [Traffic._state().drones.filter(d => d.job).length, Traffic.mail(p)]; }}")
    ok(f'and take on no jobs ({r})', r == [0, False])
    pass_time(pg, 600)
    pg.screenshot(path=str(SHOTS / 'test90_old.png'))
    pg.reload(); ready(pg, 2000)
    ok('Old stays after a reload', ev('ArtStyle.style()') == 'old')
    ev("() => Settings.open('look')"); pg.wait_for_timeout(300)
    pg.click('#btnTabReset'); pg.wait_for_timeout(300)
    ok('Reset to defaults brings the new art back', ev('ArtStyle.style()') == 'new' and sprite() == [10, 13, 2])

    ok('no console errors', not errors, errors[:5])
    b.close()
