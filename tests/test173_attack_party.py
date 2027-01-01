"""An attack's own street party (his task "The attack celebration is a bit different from normal celeb"; The Attack
Celebration, Round 1). The word on it comes at once; the party waits until its building is in view, kept in the browser
(W1), and starts as the push's rocket writes its version (P1). Its Copters set off a burst for each merged task, one
after another (P2), and turn round the building in one ring, the crew in another the other way (P3), each Copter lighting
the street (P4); the building's leader stands by its door and waves (P5); and it has a tune of its own (A1). A
milestone's party is as it was."""
import json
from playwright.sync_api import sync_playwright
from testkit import *

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1); fast_clock(ctx)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t173')) { sessionStorage.setItem('nc-t173', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'none'); localStorage.setItem('nullovation-city:traffic', '1'); localStorage.setItem('nullovation-city:garbage', '0'); localStorage.setItem('nullovation-city:ghosts', '0'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    ev(f"""() => {{ const p = window.P = DB.projects.find(p => p.name === '{SAMPLE}'); const l = sanitizeLeaders([{{ id: 'ld_hana', name: 'Hana Harrow', color: '#74C997' }}])[0]; DB.leaders.push(l); p.leader = l.id;
      DB.city.drones = true; DB.city.cafe = readCafe({{ plot: freePlots()[0] }}); window.KEY = p.plot.u + ',' + p.plot.v; changed(p); persistNow(); MapView.deselect(); }}""")
    gp = ev("() => P.id")
    parties, waiting = lambda: ev("() => Celebrate._test.parties()"), lambda: ev("() => Celebrate.waiting()")
    see = lambda z=3: ev(f"() => {{ const [x, y] = MapView.plotTop(P.plot.u, P.plot.v); MapView.setCam({{ x: x, y: y, z: {z} }}); }}")
    away = lambda: ev("() => { const [x, y] = MapView.plotTop(P.plot.u, P.plot.v); MapView.setCam({ x: x + 900, y: y + 500, z: 6 }); }")
    attack = lambda n, aid, push=False: ev("""([n, aid, push]) => { const a = { id: aid, end: Date.now(), tasks: Array.from({ length: n }, (_, k) => ({ id: 't' + k, key: 'k' + k, merged: 1 })) };
      if (push) Rocket.push(P, { id: aid, versions: ['1.2.6'] }); Celebrate.attackParty(P, a); }""", [n, aid, push])
    calm = lambda: (ev("() => { Celebrate._test.end(); }"), pass_time(pg, 1500), ev("() => { Celebrate._test.forget(); Rocket._test.forget(); }"), pass_time(pg, 2500))
    drones = lambda: ev("""() => { const s = Traffic._state(), ci = Traffic.walk.lotA0(P.plot.u) + 2, cj = Traffic.walk.lotA0(P.plot.v) + 2, f = d => ({ r: Math.hypot(d.i - ci, d.j - cj), a: Math.atan2(d.j - cj, d.i - ci), alt: d.alt });
      return { copters: s.pdrones.filter(d => d.key === KEY && !d.leaving).map(f), crew: s.cdrones.filter(d => d.plot === KEY && !d.leaving && d.mood === 'party').map(f) }; }""")
    hana = lambda: ev("() => Locals._test.list().find(x => x.id === 'ld_hana')")

    # ---------- it waits for you (W1) ----------
    away(); pass_time(pg, 600)
    attack(3, 'a1')
    ok('the reports\' holder has its word at once', ev("() => Proxima._test.state().parties.some(x => x.key === 'attack:a1')"))
    pass_time(pg, 3000)
    ok('with its building out of view the party waits', parties() == [] and waiting())
    ev("() => { persistNow(); Motion.set('still'); }"); pg.reload(); ready(pg)
    ev(f"() => {{ window.P = DB.projects.find(p => p.name === '{SAMPLE}'); window.KEY = P.plot.u + ',' + P.plot.v; }}")
    away(); ev("() => (Motion.set('full'), MapView.kick())"); pass_time(pg, 1000)
    ok('and is still owed after a reload', waiting() and parties() == [])
    attack(2, 'a2')
    see(); ev("() => Motion.set('still')"); pass_time(pg, 2000)
    ok('on Still it waits too', waiting() and parties() == [])
    ev("() => (Motion.set('full'), MapView.kick())")
    ok('once you see its building it starts', until(pg, lambda: parties() == [gp], 5000) and not waiting())
    ok('one party for the two attacks, with a burst for every task of both', ev("() => Celebrate.partyOf(P.id).left > 30000"))
    calm()
    pass_time(pg, 3000)
    ok('and it comes once', parties() == [] and not waiting())

    # ---------- the rocket first (P1), then a burst for each task (P2) ----------
    # a real attack's Copters circle its building all along; here none ran, so they fly in from anywhere on the map's edge.
    # Out of view they come and stay for the rocket, and only then is it looked at: a burst with no Copter there yet is
    # the building's own, and by chance none was within reach of the first ones.
    away(); attack(5, 'a3', True)
    over = until(pg, """() => { const ds = Traffic._state().pdrones.filter(d => d.key === 'atk:' + KEY && !d.leaving), i = Traffic.walk.lotA0(P.plot.u) + 2, j = Traffic.walk.lotA0(P.plot.v) + 2;
      return ds.length === 8 && ds.every(d => Math.hypot(d.i - i, d.j - j) < 2.8); }""", 15000)
    ok('a pushed one out of view: its Copters circle the building, and neither the rocket nor the party goes yet', over and ev("() => Rocket._test.flights.length") == 0 and parties() == [] and waiting())
    see()
    ok('looked at, its rocket goes up', until(pg, "() => Rocket._test.flights.length === 1", 4000))
    ok('the party not yet, its drones staying for it', until(pg, "() => Traffic._state().pdrones.filter(d => d.key === 'atk:' + KEY && !d.leaving).length === 8", 1800) and parties() == [], drones())
    began = until(pg, lambda: parties() == [gp], 6000)
    at = ev("() => (performance.now() - Rocket._test.flights[0].t0) / 1000")
    ok(f'it starts as the version is written ({at:.1f} s after the liftoff)', began and 3.5 <= at <= 4.6, at)
    seen = {}
    def five():
        for x in ev("() => Celebrate._test.bursts()"):
            if x['at']: seen[tuple(map(round, x['at']))] = x['t0']       # two may go in one slow frame, from two Copters
        return len(seen) == 5
    until(pg, five, 6000, every=80)
    ok('five tasks, five bursts at the Copters, each in a place of its own', len(seen) == 5 and max(seen.values()) - min(seen.values()) > 1200, seen)

    # ---------- the two rings (P3), the lights (P4) and the leader (P5) ----------
    def even(ds):
        a = sorted(d['a'] for d in ds); gaps = [(a[(k + 1) % len(a)] - a[k]) % 6.2832 for k in range(len(a))]
        return max(gaps) - min(gaps) < 0.25
    until(pg, lambda: all(abs(x['r'] - 2.25) < 0.05 for x in drones()['copters']) and all(abs(x['r'] - 1.75) < 0.05 for x in drones()['crew']), 9000)
    d = drones()
    ok('the eight Copters in one ring, evenly spaced', len(d['copters']) == 8 and all(abs(x['r'] - 2.25) < 0.1 for x in d['copters']) and even(d['copters']), d)
    ok('the crew of four in a smaller, lower one', len(d['crew']) == 4 and all(abs(x['r'] - 1.75) < 0.1 and x['alt'] < 50 for x in d['crew']) and even(d['crew']), d)
    turn = lambda a, c: (c - a + 3.1416) % 6.2832 - 3.1416
    pass_time(pg, 400); e = drones()
    ok('turning against each other', turn(d['copters'][0]['a'], e['copters'][0]['a']) > 0.1 and turn(d['crew'][0]['a'], e['crew'][0]['a']) < -0.1)
    ok('each Copter lights the street', ev("() => Celebrate.items().filter(x => x.beam).length") == 8)
    ok('the street\'s strings hang as at any party', ev("() => Celebrate.items().filter(x => x.light).length") == 12)
    ok('the leader is at the party, and can be pointed at', hana()['party'] and ev("() => { const b = Locals._test.list().find(x => x.id === 'ld_hana').box, L = Locals.at((b.x0 + b.x1) / 2, b.y0 + 4); return !!L && L.id === 'ld_hana'; }"), hana())
    ok('drawn once, never in two places', ev("() => Locals.items().length + Locals.cafeItems().length - DB.leaders.filter(l => l.id !== 'ld_hana' && Locals._test.list().some(x => x.id === l.id && x.where !== 'in' && x.pos)).length") == 1)
    pg.screenshot(path=str(SHOTS / 'test173_party_day.png'))
    ev("() => Light.setMode('night')"); pass_time(pg, 900)
    pg.screenshot(path=str(SHOTS / 'test173_party_night.png'))
    ev("() => Light.setMode('day')")
    calm()
    ok('over: the rings break up, the crew goes home and the leader back to its day', drones() == {'copters': [], 'crew': []} and not hana()['party'] and ev("() => Celebrate.items().length") == 0, (drones(), hana()))

    # ---------- nobody looked for a while: the drones left, and come back for it ----------
    away(); attack(1, 'a4'); pass_time(pg, 14000)
    ok('the drones do not wait all day', ev("() => Traffic._state().cdrones.filter(d => d.plot === KEY && !d.leaving).length + Traffic._state().pdrones.filter(d => d.key === 'atk:' + KEY && !d.leaving).length") == 0)
    see(); until(pg, lambda: parties() == [gp], 5000)
    ok('they fly in when the party comes', until(pg, lambda: len(drones()['copters']) == 6 and len(drones()['crew']) == 4 and all(x['r'] < 2.5 for x in drones()['copters']), 20000), drones())
    calm()

    # ---------- the old art style, Traffic off, and a milestone's ----------
    ev("() => ArtStyle.setStyle('old')"); pass_time(pg, 500)
    attack(2, 'a5'); until(pg, lambda: parties() == [gp], 5000); until(pg, lambda: len(drones()['copters']) >= 6 and all(x['r'] < 2.5 for x in drones()['copters']), 15000)
    ok('the old style has the Copters\' ring and lights, and no leader', len(drones()['copters']) >= 6 and ev("() => Celebrate.items().filter(x => x.beam).length") > 0 and ev("() => Locals.items().length") == 0, drones())
    ev("() => ArtStyle.setStyle('new')"); calm()
    ev("() => Traffic.setOn(false)")
    attack(2, 'a6'); until(pg, lambda: parties() == [gp], 5000); pass_time(pg, 1100)
    ok('with the traffic off: its bursts and strings only', len(ev("() => Celebrate._test.bursts()")) == 2 and ev("() => Celebrate.items().filter(x => x.beam).length") == 0 and ev("() => Celebrate.items().length") == 12)
    ev("() => Traffic.setOn(true)"); calm()
    ev("""() => { const m = { id: 'm_t173', name: 'Small' }; P.milestones.push(m); for (const k of [1, 2]) P.todos.push({ id: 't_m' + k, text: 'Small ' + k, description: '', done: false, doneAt: null, milestoneId: m.id });
      for (const t of P.todos.filter(t => t.milestoneId === m.id)) tickTask(P, t); changed(P); }""")
    ok('a milestone\'s starts at once, as before', parties() == [gp] and not waiting())
    pass_time(pg, 5000)
    ok('with none of the attack\'s parts', drones()['crew'] == [] and len(drones()['copters']) == 6 and not even(drones()['copters']) and ev("() => Celebrate.items().filter(x => x.beam).length") == 0 and not hana()['party'])
    ctx.close()

    # ---------- its own music (A1, "different music") ----------
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(FILE); ready(pg)
    pg.evaluate("() => Sound.setMode('all')"); pg.mouse.click(900, 40)
    until(pg, "() => Sound._test.state() === 'running'")
    heard = lambda: pg.evaluate("() => Sound._test.log().filter(x => x.group === 'music').map(x => x.id)")
    pg.evaluate("() => { Celebrate._test.partyMs(3000); const p = DB.projects[0]; Sound.party(p, 2000, true); Sound.party(p, 2000); }")
    ok('the attack\'s party has a tune of its own, in the Music group', heard() == ['attack-party', 'party'], heard())
    lv = pg.evaluate("async () => [await Sound._test.render('party', 28), await Sound._test.render('attack-party', 28)]")
    print('NOTE levels:', lv)
    ok('as loud as a milestone\'s, within 3 dB, and never near clipping', abs(lv[0]['rmsDb'] - lv[1]['rmsDb']) <= 3 and lv[1]['peak'] < 0.9 and not lv[1]['bad'], lv)
    ok('no console errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
