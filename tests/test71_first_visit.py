"""Opening the city for the first time (0.2.19, from the city's UX inspection, journey J01, answered in City UX
Inspection, Round 2): a new city's building is empty (F1.8); Reports on a new city prints no "null" (F1.4); selecting
a building minimizes the speech card that would cover its status card (F1.1); a backup imported sets off none of
Gus's alarms (F1.2), and Proxima's reports on it come to News at once (F1.12)."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, DATA, TEST_CITY, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')

    # ---------- the real start, with nothing saved ----------
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    got = ev("() => DB.projects.map(p => [p.name, p.generic, p.todos.length, p.milestones.length, p.notes.length, p.links.length, p.description])")
    ok(f'F1.8 a new city\'s one building is empty, as one planted with New project ({got})', got == [['Nullovation City', 'city-hall', 0, 0, 0, 0, '']])
    ev("() => MapView.select(DB.projects[0].id)"); pg.wait_for_timeout(400)
    card = ev("() => document.querySelector('#bubble').innerText")
    ok('its status card names no task of the tool\'s own', 'block art' not in card.lower() and 'Round 3' not in card)
    ev("() => { MapView.deselect(); Reports.open(); }"); pg.wait_for_timeout(400)
    px = ev("() => document.querySelector('#pxCard').textContent")
    ok(f'F1.4 Reports on a new city: the first report comes tomorrow, and no "null" under it ({px[-60:]!r})',
       px.endswith('The first report comes tomorrow.') and 'null' not in px and ev("() => !document.querySelector('#pxReports')"))
    ok('her card holds no bare text, only its head and her line', ev("() => [...document.querySelector('#pxCard').childNodes].every(n => n.nodeType === 1)"))
    pg.screenshot(path=str(SHOTS / '710-reports-new-city.png'), clip=pg.query_selector('#pxCard').bounding_box())
    ctx.close()

    # ---------- the test city, on a laptop ----------
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    wait = lambda js, t=5000: until(pg, lambda: ev(js), t)
    ev("() => Gus._test.sayMs(60000)")
    ok('the test city starts clean, with no alarm spoken today', ev("() => Garbage.totals().total") == 0 and not ev("() => Gus._test.days().filthy"))

    # a backup of this city, 40 days old, with a task two months late: about 300 pieces of garbage
    backup = json.loads(ev("""() => {
      const d = JSON.parse(JSON.stringify({ app: 'nullovation-city', version: 3, world: DB.world, city: DB.city, leaders: DB.leaders, projects: DB.projects }));
      const old = Date.now() - 40 * 86400000, late = new Date(Date.now() - 60 * 86400000);
      for (const p of d.projects) { p.createdAt = old; p.updatedAt = old; }
      const gp = d.projects.find(p => p.name === 'Garden planner');
      gp.todos.push({ id: 't_late', text: 'Order the seed trays', description: '', done: false, doneAt: null, due: ymd(late), milestoneId: gp.milestones[0].id });
      gp.todos[0].done = true; gp.todos[0].doneAt = old + 86400000;
      gp.activity = [{ at: old + 86400000, text: 'Done: ' + gp.todos[0].text }];
      return JSON.stringify(d); }"""))
    (DATA / 'first-visit-backup.json').write_text(json.dumps(backup), encoding='utf-8')
    ok('Proxima has nothing to bring before the import', ev("() => Proxima._test.queue()") == [])
    pg.set_input_files('#fileImport', str(DATA / 'first-visit-backup.json')); pg.wait_for_timeout(400)
    pg.click('.confirm-actions .btn-danger')
    wait("() => Garbage.totals().total >= 200", 5000)
    total = ev("() => Garbage.totals().total")
    pg.wait_for_timeout(1500)                                # the garbage's own check, once a second, has run since
    ok(f'F1.2 the backup brought {total} pieces of garbage, past the 200 mark', total >= 200)
    said = ev("() => [Gus.isSaying(), Gus.line(), Gus._test.days().filthy || '', Gus._test.days().dirty || '']")
    ok(f'F1.2 and no alarm spoke for it: the garbage came with the backup ({said})', said == [False, said[1], '', ''] and 'filthy' not in said[1] and 'dirty' not in said[1])
    ok('Gus still shows in News for the garbage, without speaking', ev("() => !!document.querySelector('#newsList .news-tile[data-k=\"ld:gus\"] .news-face')"))
    q = ev("() => Proxima._test.queue()")
    ok(f'F1.12 Proxima\'s reports on the imported city wait in News at once, not a minute later ({q})', 'weekly' in q and 'daily' in q)
    ok('her face is in News', ev("() => !!document.querySelector('#newsList .news-tile[data-k=\"ld:proxima\"] .news-face')"))

    # an alarm still speaks when the garbage climbs after the import: a city that came in clean, then two late tasks
    ev("""() => { const gp = DB.projects.find(p => p.name === 'Garden planner'); gp.todos = gp.todos.filter(t => t.id !== 't_late'); changed(gp); }""")
    wait("() => Garbage.totals().total === 0", 5000); pg.wait_for_timeout(1200)
    ev("""() => { Gus._test.forget(); const gp = DB.projects.find(p => p.name === 'Garden planner'), late = new Date(Date.now() - 20 * 86400000);
      gp.todos.push({ id: 't_late2', text: 'Water the seedlings', description: '', done: false, doneAt: null, due: ymd(late), milestoneId: gp.milestones[0].id }); changed(gp); }""")
    wait("() => Gus.isSaying()", 5000)
    ok(f'the 50 mark still speaks once the garbage climbs: "{ev("() => Gus.line()")}"', ev("() => Gus.line()") == 'The city is getting dirty! We should do something about it.')

    # ---------- F1.1: a building selected minimizes the speech card over its status card ----------
    ev("() => Gus.hush()"); pg.wait_for_timeout(300)
    ev("() => Gus.open()"); pg.wait_for_timeout(500)
    ok('Gus\'s card is open, with his report', pg.is_visible('#gusSay') and ev("() => document.querySelectorAll('#gusSay .gus-row').length") > 0)
    pg.screenshot(path=str(SHOTS / '711-gus-before-row.png'))
    pg.click('#gusSay .gus-row')
    pg.wait_for_timeout(700)
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    st = ev("() => [App.selectedId, !document.querySelector('#bubble').hidden, document.querySelector('#gusSay').hidden, Gus.isSaying()]")
    ok(f'F1.1 a row of his report opens the building\'s status card, and his card minimizes to News ({st})', st == [gp, True, True, False])
    ok('he waits in News, his face there', ev("() => !!document.querySelector('#newsList .news-tile[data-k=\"ld:gus\"] .news-face')"))
    pg.screenshot(path=str(SHOTS / '712-row-to-card.png'))
    ev("() => MapView.deselect()")

    # a leader's bubble (Proxima, for Garden planner, which has no leader), then E selects a building
    ev("""() => { const p = DB.projects.find(p => p.name === 'Garden planner'), t = p.todos.find(t => !t.done);
      News.add(p, 'behind_more', { task: t.text }, { ref: { level: 2, tid: t.id }, key: 'behind:' + p.id }); News.pump(); }""")
    wait("() => !document.querySelector('#ldSay').hidden", 5000)
    ok('a leader\'s bubble is open', pg.is_visible('#ldSay'))
    pg.focus('#map'); pg.keyboard.press('e'); pg.wait_for_timeout(700)
    st = ev("() => [!!App.selectedId, !document.querySelector('#bubble').hidden, document.querySelector('#ldSay').hidden]")
    ok(f'F1.1 E selects a building: its card shows, and the leader\'s bubble minimizes to News ({st})', st == [True, True, True])
    pg.screenshot(path=str(SHOTS / '713-e-to-card.png'))
    b.close()
print(errors or 'no console errors')
