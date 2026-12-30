"""Lanterns (Fun Things, Round 1): each finished task goes up over its building as a paper lantern and stays for the
night, past midnight; a city's day starts at 5 in the morning, and the first time he is at the city on a later day the
lanterns let go and fly away in front of him, waiting while a panel is over the map. A building wears 12 at most. A
repeat counts for each tick, reopening takes one down, the mouse on one says its task and a click opens it."""
import json
from playwright.sync_api import sync_playwright
from testkit import fast_clock, pass_time, FILE, SHOTS, TEST_CITY, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else f'  got {got}'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1); fast_clock(ctx)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    ev = pg.evaluate
    until(pg, lambda: ev("() => typeof Art !== 'undefined' && !!Art.get('g:city-hall') && !!Art.get('g:research-lab')"), 15000)
    ev("() => { Light.setMode('day'); MapView.setBubbleMode('none'); Garbage.setOn(false); Ghosts.setOn(false); }")
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    hall = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    up = lambda pid=gp: ev("pid => Lanterns._test.up().filter(l => l.pid === pid)", pid)
    flying = lambda: ev("() => Lanterns._test.flying()")
    def at(iso): ev("iso => Lanterns._test.clock(() => new Date(iso).getTime())", iso)
    def only(ticks, pid=gp):
        """The building's tasks: these done at these moments, then two open ones."""
        ev("""([pid, ticks]) => { const p = getProject(pid); p.activity = []; p.todos = ticks.map((iso, k) => ({ ...JSON.parse(JSON.stringify(p.todos.find(t => t))), id: 'ln' + k, text: 'Finished ' + k, description: '', done: true, doneAt: new Date(iso).getTime(), repeat: undefined, waiting: undefined }))
          .concat([0, 1].map(k => ({ ...JSON.parse(JSON.stringify(p.todos.find(t => t))), id: 'op' + k, text: 'Open ' + k, description: '', due: null, done: false, doneAt: null, repeat: undefined, waiting: undefined }))); changed(p); Lanterns.refresh(); }""", [pid, ticks])
    def forget(): ev("() => { localStorage.removeItem('nullovation-city:lanterns'); dispatchEvent(new StorageEvent('storage', { key: 'nullovation-city:lanterns' })); }")
    def look(pid, z=4, dy=-30):
        ev("([pid, z, dy]) => { const q = getProject(pid).plot, [x, y] = MapView.plotTop(q.u, q.v); MapView.setCam({ x, y: y + dy, z }); }", [pid, z, dy]); pg.wait_for_timeout(250)

    # ---------- the day starts at 5 ----------
    day = lambda iso: ev("iso => { const d = new Date(Lanterns._test.dayStart(new Date(iso).getTime())); return [d.getDate(), d.getHours()]; }", iso)
    ok('half past one at night still belongs to the day before', day('2026-12-26T01:30') == [25, 5], day('2026-12-26T01:30'))
    ok('and 5 in the morning starts the next', day('2026-12-26T05:00') == [26, 5] and day('2026-12-26T04:59') == [25, 5])

    # ---------- up over the building ----------
    at('2026-12-25T22:00'); only([]); only([], hall)
    ok('nothing finished today, no lantern', ev("() => Lanterns._test.up().length") == 0)
    look(gp)
    ev("pid => { const p = getProject(pid), t = p.todos.find(x => x.id === 'op0'); tickTask(p, t, { now: new Date('2026-12-25T22:00').getTime() }); changed(p); }", gp)
    l0 = up()
    ok('a tick sends its lantern up at once', len(l0) == 1 and l0[0]['tid'] == 'op0' and l0[0]['born'], l0)
    ok('from the roof, and up', until(pg, lambda: up()[0]['y'] < l0[0]['y'] - 8, 4000), (l0, up()))
    ev("pid => { const p = getProject(pid), t = p.todos.find(x => x.id === 'op0'); untickTask(p, t); changed(p); }", gp)
    ok('reopened, its lantern comes down', up() == [])

    # ---------- a repeat, for each time it is ticked ----------
    ev("""pid => { const p = getProject(pid), t = p.todos.find(x => x.id === 'op1'); t.due = '2026-12-25'; t.repeat = { every: 'day', n: 1 };
      window._was = tickTask(p, t, { now: new Date('2026-12-25T21:00').getTime() }); p.activity.forEach(e => { if (e.text === 'Done: Open 1') e.at = new Date('2026-12-25T21:00').getTime(); }); changed(p); Lanterns.refresh(); }""", gp)
    ok('a repeat that moved on has its lantern too', [l['tid'] for l in up()] == ['op1'], up())
    ev("pid => { const p = getProject(pid); untickTask(p, p.todos.find(x => x.id === 'op1'), window._was); p.activity.forEach(e => { if (e.text === 'Reopened: Open 1') e.at = new Date('2026-12-25T21:01').getTime(); }); Lanterns.refresh(); }", gp)
    ok('and loses it with Undo', up() == [], up())

    # ---------- a bunch, 12 at most ----------
    T = [f'2026-12-25T{10 + k // 6:02d}:{k % 6}0' for k in range(12)]
    only(T); ls = up()
    ok('twelve tasks, twelve lanterns, each in a place of its own', len(ls) == 12 and sorted(l['slot'] for l in ls) == list(range(12)), ls)
    slots = {l['tid']: l['slot'] for l in ls}
    ev("pid => { const p = getProject(pid), t = p.todos.find(x => x.id === 'op0'); tickTask(p, t, { now: new Date('2026-12-25T21:30').getTime() }); }", gp)
    ls = {l['tid']: l['slot'] for l in up()}
    ok('one more, and the oldest lets go to make room, the others staying where they hang',
       len(ls) == 12 and 'ln0' not in ls and ls['op0'] == slots['ln0'] and all(ls[k] == v for k, v in slots.items() if k != 'ln0') and flying() == 1, (ls, flying()))
    ev("() => Light.setMode('night')"); pass_time(pg, 1700)
    pg.screenshot(path=str(SHOTS / '1240-lanterns-night.png'))
    ev("() => Light.setMode('day')"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(SHOTS / '1241-lanterns-day.png'))

    # ---------- the mouse, and a click ----------
    until(pg, lambda: flying() == 0, 20000)
    only([T[0]]); pass_time(pg, 1600)
    def css():
        q = up()[0]
        return ev("([x, y]) => { const [a, b] = MapView.worldCss(x, y), r = document.querySelector('#map').getBoundingClientRect(); return [a + r.left, b + r.top]; }", [q['x'], q['y']])
    pg.mouse.move(*css())
    ok('the mouse on one says its task', until(pg, lambda: pg.is_visible('#tip') and pg.text_content('#tip') == 'Finished 0', 2000), pg.text_content('#tip'))
    pg.mouse.click(*css())
    ok('and a click opens it in its project', until(pg, lambda: ev("() => FullView.isOpen()") and pg.locator('.pv-side').count() > 0 and 'Finished 0' in pg.locator('.pv-side').inner_text(), 3000))

    # ---------- past midnight they stay, the next day they let go ----------
    at('2026-12-26T02:00'); ev("() => { Lanterns._test.calm(); Lanterns._test.tick(); }")
    ok('past midnight it is still up', len(up()) == 1 and flying() == 0, (up(), flying()))
    at('2026-12-26T09:00'); ev("() => { Lanterns._test.away(); }")
    pg.mouse.move(700, 300)
    pass_time(pg, 1300)
    ok('the next day, with a panel over the map, it waits', len(up()) == 1 and flying() == 0, (up(), flying()))
    ev("() => FullView.close()"); pg.wait_for_timeout(400)
    ok('a building\'s status card is left open on the map', ev("() => Bubble.isOpen()"))
    ev("() => { Lanterns._test.calm(); Lanterns._test.tick(); }"); ok('and it waits for that too', len(up()) == 1 and flying() == 0)
    ev("() => MapView.deselect()"); ev("() => { Lanterns._test.away(); Lanterns._test.calm(); Lanterns._test.tick(); }")
    ok('with nobody at the city it waits too', len(up()) == 1)
    look(gp)
    ev("([pid, a]) => { const p = getProject(pid); p.todos.push({ ...JSON.parse(JSON.stringify(p.todos.find(t => t))), id: 'new', text: 'This morning', doneAt: new Date(a).getTime() }); Lanterns.refresh(); }", [gp, '2026-12-26T08:50'])
    pg.mouse.move(710, 310)
    ok('at the city, it lets go in front of you, and this morning\'s stays', until(pg, lambda: [l['tid'] for l in up()] == ['new'] and flying() == 1, 6000), (up(), flying()))
    pass_time(pg, 3500); pg.screenshot(path=str(SHOTS / '1242-lanterns-fly.png'))
    ok('and is gone out of sight', until(pg, lambda: flying() == 0, 20000), flying())
    kept = json.loads(ev("() => localStorage.getItem('nullovation-city:lanterns')"))
    ok('only what has flown is kept, in this browser', kept == {'freed': ev("() => new Date('2026-12-26T05:00').getTime()")}, kept)
    ok('nothing new in the city', 'lantern' not in ev("() => JSON.stringify(DB)").lower())
    ev("() => Lanterns.refresh()")
    ok('and it does not come back', [l['tid'] for l in up()] == ['new'])
    ev("() => Store.settled && Store.settled()"); pg.wait_for_timeout(500)

    # ---------- a browser that has never seen them, after the weekend, and Still ----------
    ev("() => Lanterns._test.away()"); forget(); only(['2026-12-20T12:00', '2026-12-25T12:00'])
    ok('the first time, only yesterday\'s are up, never the whole past', [l['tid'] for l in up()] == ['ln1'], up())
    ev("() => { localStorage.setItem('nullovation-city:lanterns', JSON.stringify({ freed: new Date('2026-12-18T05:00').getTime() })); dispatchEvent(new StorageEvent('storage', { key: 'nullovation-city:lanterns' })); }")
    ok('after days away, those of the last time are still there to let go', len(up()) == 2, up())
    ev("() => { Motion.set('still'); }"); pg.mouse.move(720, 320); ev("() => { Lanterns._test.calm(); Lanterns._test.tick(); }")
    ok('on Still they are simply gone', up() == [] and flying() == 0)
    ev("() => Motion.set('full')")

    # ---------- where they hide ----------
    only(['2026-12-26T08:00']); rest = lambda: ev("() => [Lanterns.at(...(q => [q.x, q.y])(Lanterns._test.up()[0])) !== null]")[0]
    ok('one is there to point at', rest())
    ev("() => MapView.setEditing(true)"); ok('hidden in Edit City', not rest()); ev("() => MapView.setEditing(false)")
    pg.fill('#search', 'Nullovation City'); pg.wait_for_timeout(300)
    ok('a search quiets the buildings it leaves out', up() == [], up()); pg.fill('#search', ''); pg.wait_for_timeout(300)
    ev("() => { Traffic.setOn(false); }"); look(gp); 
    y0 = up()[0]['y']; ok('with the street off they still sway', until(pg, lambda: abs(up()[0]['y'] - y0) > 0.2, 8000))
    ev("() => Settings.open('look')"); pg.wait_for_timeout(300)
    ok('Settings, Look has their switch, on', pg.is_checked('#optLanterns'))
    pg.locator('#optLanterns').scroll_into_view_if_needed(); pg.screenshot(path=str(SHOTS / '1243-lanterns-setting.png'))
    pg.uncheck('#optLanterns'); ok('off, none show, and it is kept', not rest() and json.loads(ev("() => localStorage.getItem('nullovation-city:lanterns')")).get('off') is True)
    ev("() => Settings.resetTab('look')")
    ok('Reset to defaults brings them back', rest() and pg.is_checked('#optLanterns'))
    b.close()
print(errors or "no console errors")
