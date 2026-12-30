"""Gus Grimsby, the Garbage Man: his face in the side bar's News section and when he steps away, his report line in every
case (overdue tasks only, never urgent or needs attention), the task to start with and the rows under it, all in his
bubble (0.1.59: his own part of the side bar and its [-] are gone), a click on his face opening it to stay, a click on a
row going to a building, his lines with their blanks, the first open of the day, the alarms at 50 and 200 (once as the
total climbs past, at most once a day, the worst only), the clean city, the speech bubble (where it sits, closing, going
by itself), and the Garbage switch sending him away."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SH, TEST_CITY, FACE_OF, PORTRAIT_SUM, portrait_sum

errors = []
def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)

# The test city, made dirty on purpose: urgency systems and due dates in days from now, on the two test projects and
# any extra ones (kiosks on free plots). Each spec: (name or None for a new one, urgency or None, [due offsets]).
STATE = """(specs) => {
  const D = 864e5, now = Date.now();
  for (const p of [...DB.projects]) if (p.name.startsWith('Extra ')) deleteProject(p.id);
  for (const p of DB.projects) { p.urgency = { system: 'none', days: 1, lastWorked: null, pickedAt: null }; p.todos.forEach(t => { t.due = ''; t.done = false; }); }
  const free = [[0, 0], [4, 4], [0, 4], [4, 0], [1, 3]];
  let k = 0;
  for (const [name, urg, dues] of specs) {
    let p = name ? DB.projects.find(x => x.name === name) : null;
    if (!p) { const [u, v] = free[k]; p = createProject('Extra ' + (++k), { u, v }, null, 'kiosk'); }
    if (urg) p.urgency = { system: urg[0], days: urg[1], lastWorked: urg[2] == null ? null : now - urg[2] * D, pickedAt: now - 30 * D };
    dues.forEach((d, i) => { if (!p.todos[i]) p.todos.push({ id: 'tx' + k + '_' + i, text: 'Extra task ' + i, description: '', done: false, doneAt: null, due: '', milestoneId: null }); p.todos[i].due = ymd(now + d * D); });
    changed(p);
  }
  persistNow(); Garbage.refresh(); Gus.render();
}"""
HALL, LAB = 'Nullovation City', 'Garden planner'
READ = "() => ({ shown: !!document.querySelector('#newsList .news-tile[data-k=\"ld:gus\"]'), report: $('#gusReport').hidden ? '' : $('#gusReport').textContent, fix: $('#gusFix').hidden ? '' : $('#gusFix').textContent, rows: [...document.querySelectorAll('.gus-row')].map(b => b.textContent), line: Gus.line(), saying: !document.querySelector('#gusSay').hidden, say: $('#gusSayText').textContent, badge: (document.querySelector('#newsList .news-tile[data-k=\"ld:gus\"] .news-badge') || {}).textContent || '' })"

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t26')) { sessionStorage.setItem('nc-t26', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'none'); } } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(1500)
    js = pg.evaluate
    state = lambda specs: (js(STATE, specs), pg.wait_for_timeout(300), js(READ))[2]

    # ---------- away while the city is clean ----------
    r = js(READ)
    ok('a clean city: Gus is away, and says nothing on the first open of the day', not r['shown'] and not r['saying'] and js("() => Gus._test.days().open") == js("() => ymd(Date.now())"))
    ok('his own part of the side bar is gone: he shows in News, between This week and Due this week', js("() => { const s = [...document.querySelectorAll('#sbLists > section')].map(x => x.id || x.getAttribute('aria-label')); return !s.includes('sbGus') && s.indexOf('sbNews') === s.indexOf('This week') + 1; }"))

    # ---------- the report line, in every case approved ----------
    r = state([[HALL, None, [-2]]])
    ok(f'one late task: he shows up in News with a !, his report "You have 1 overdue task. Let\'s clean it up." ({r["report"]})', r['shown'] and r['badge'] == '!' and r['report'] == "You have 1 overdue task. Let's clean it up.")
    ok(f'the task to start with, and its row ({r["fix"]} | {r["rows"]})', r['fix'] == 'Start with Round 3: decide the block art loop, in Nullovation City.' and r['rows'] == ['Nullovation City: 1 overdue task'])
    said = lambda r: ' '.join([r['report'], r['fix'], *r['rows']]).lower()
    quiet = []                                                 # urgent and needs attention are the map's bubbles' to show
    r = state([[LAB, ['pace', 2, 4.5], []]]); quiet.append(said(r))
    ok(f'one project two periods behind: no report line, the task to start with, and its row says what clears it ({r["report"]} | {r["fix"]} | {r["rows"]})',
       r['shown'] and r['report'] == '' and r['fix'] == 'Start with any task in Garden planner.' and r['rows'] == ['Garden planner: finish any task'])
    r = state([[HALL, ['pace', 3, 4], []], [LAB, ['pace', 2, 2.5], []], [None, ['pace', 1, 1.5], []]]); quiet.append(said(r))
    ok(f'three projects one period behind ({r["report"]} | {r["rows"]})', r['report'] == '' and all(x.endswith(': finish any task') for x in r['rows']) and len(r['rows']) == 3)
    r = state([[LAB, ['finish', 1, 1.5], [-1, -3]]]); quiet.append(said(r))
    ok(f'work until finished with no task done for a day, with its late tasks: only the late tasks ({r["report"]} | {r["rows"]})',
       r['report'] == "You have 2 overdue tasks. Let's clean them up." and r['rows'] == ['Garden planner: 2 overdue tasks'])
    r = state([[HALL, ['pace', 2, 4.5], [-1]], [LAB, ['pace', 1, 2.5], [-6, -2]], [None, ['pace', 3, 3.5], [-1]]]); quiet.append(said(r))
    ok(f'all three at once ({r["report"]})', r['report'] == "You have 4 overdue tasks. Let's clean them up.")
    ok(f'the rows, the most garbage first ({r["rows"]})', r['rows'] == ['Garden planner: 2 overdue tasks', 'Nullovation City: 1 overdue task', 'Extra 1: 1 overdue task'])
    ok('he never says urgent or attention: the map\'s bubbles show those', not any(w in x for x in quiet for w in ('urgent', 'attention')))
    ok(f'the task to start with clears the most: the latest task, which also puts its project back on pace ({r["fix"]})', r['fix'] == 'Start with Draw the beds on a grid, in Garden planner.')
    rep = js("() => Gus.report()")
    ok(f'the tasks between the city and clean streets: every late task, a project behind with none counts one ({rep["tasks"]})', rep['tasks'] == 4)
    ok(f'his face in News counts them ({r["badge"]})', r['badge'] == '4')
    r = state([[HALL, ['pace', 1, 2.5], []], [LAB, None, [-1]]])
    ok('a project behind with no late task adds one task to his count', js("() => Gus.report().tasks") == 2)
    ok('never pieces: the report, the fix and the rows count tasks and projects', not any('piece' in x for x in [r['report'], r['fix'], *r['rows']]))
    state([[LAB, None, [-3]]])
    js("() => { const p = DB.projects.find(x => x.name === 'Garden planner'); p.todos[0].text = 'A very long task title that keeps going well past what fits on one short line'; changed(p); Gus.render(); }")
    ok(f'a long task title is cut short ({js("() => $(\'#gusFix\').textContent")})', js("() => $('#gusFix').textContent").endswith('…, in Garden planner.') and len(js("() => $('#gusFix').textContent")) <= 91)
    js("() => { const p = DB.projects.find(x => x.name === 'Garden planner'); p.todos[0].text = 'Draw the beds on a grid'; changed(p); }")

    # ---------- his lines and their blanks ----------
    lines = js("() => Gus.LINES")
    ok('his lines never mention pieces', not any('piece' in l.lower() for ls in lines.values() for l in ls))
    ok('his lines for a clean city, as kept', lines['clean'] == ["Clean streets. Don't get used to it.", "Not a wrapper in sight. I'll be off, then.", "Fine. Good work. Don't make me come back."])
    ok('and the alarms in Abdurrahman\'s words', lines['dirty'] == ['The city is getting dirty! We should do something about it.'] and lines['filthy'] == ['The city is filthy! This is unacceptable!'])
    state([[LAB, ['pace', 2, 4.5], []]])
    filled = js("() => Gus.LINES.open.map(l => Gus.fill(l, Gus.report()))")
    ok(f'the blanks fill: "1 task", and a project behind reads "any task in", capitalized when it starts a sentence ({filled})',
       filled == ["You're back. 1 task between this city and clean streets. Start with any task in Garden planner.",
                  'Took you long enough. 1 task waiting. Any task in Garden planner first.',
                  "I cannot clean what you don't fix. 1 task. Start with any task in Garden planner."])
    state([[HALL, None, [-2]], [LAB, None, [-1, -3]]])
    filled = js("() => Gus.LINES.open.map(l => Gus.fill(l, Gus.report()))")
    ok(f'and with three late tasks ({filled[0]})', filled[0] == "You're back. 3 tasks between this city and clean streets. Start with Save a plan as a file.")

    # ---------- his face in News opens his bubble, with his report ----------
    ok('his face in News has no dismiss: what he says comes from the garbage itself', js("() => !document.querySelector('.news-tile[data-k=\"ld:gus\"] .news-dismiss')"))
    ok('no [-] any more', not js("() => !!document.querySelector('#gusMin, #gusMini, #sbGus')"))
    js("() => Gus._test.sayMs(800)")
    pg.click('.news-tile[data-k="ld:gus"] .news-face'); pg.wait_for_timeout(300)
    r = js(READ)
    ok(f'a click on his face opens his bubble with his report and its rows ({r["report"]} | {r["rows"]})', r['saying'] and r['report'] == "You have 3 overdue tasks. Let's clean them up." and r['rows'] == ['Garden planner: 2 overdue tasks', 'Nullovation City: 1 overdue task'])
    ok('the focus moves to his first row', js("() => document.activeElement.classList.contains('gus-row')"))
    pg.wait_for_timeout(1100)
    ok('opened from his face, the bubble stays until closed', js(READ)['saying'])
    pg.screenshot(path=str(SH / '262-gus-report.png'))
    pg.click('.gus-row >> nth=0'); pg.wait_for_timeout(500)
    ok('a click on a row selects its building and opens its card', js("() => App.selectedId") == js("() => DB.projects.find(x => x.name === 'Garden planner').id") and pg.is_visible('#bubble'))
    js("() => MapView.deselect()")
    pg.focus('#gusSayClose'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc in his bubble closes it, and he stays in News', not js(READ)['saying'] and js(READ)['shown'])
    js("() => Gus._test.sayMs(14000)")

    # ---------- the first open of the day ----------
    js("() => Gus._test.forget()")
    pg.reload(); pg.wait_for_timeout(1500)
    r = js(READ)
    ok(f'the first open of the day with garbage in it: he speaks ({r["say"]})', r['saying'] and r['say'] in [js(f"() => Gus.fill(Gus.LINES.open[{i}], Gus.report())") for i in range(3)])
    ok('his report shows under his words in the bubble', r['report'] == "You have 3 overdue tasks. Let's clean them up." and len(r['rows']) == 2)

    # ---------- his face: his portrait (0.1.48) ----------
    gus = js("() => PORTRAITS.gus")
    ok('the page carries his portrait as a PNG', isinstance(gus, str) and gus.startswith('data:image/png;base64,'))
    ok('it decodes pixel for pixel, every pixel solid or see-through', js(PORTRAIT_SUM, gus) == portrait_sum('gus'))
    side, says = js(FACE_OF, '.news-tile[data-k="ld:gus"] .ld-face'), js(FACE_OF, '#gusSayFace')
    ok(f'in News: his portrait, 256 px, shown at 48 by 48 like the leaders\' faces, filling its frame ({side and {k: side[k] for k in ("nat", "w", "h", "fw", "fh")}})',
       side and side['url'] == gus and side['imgs'] == 1 and side['nat'] == [256, 256] and side['w'] == side['h'] == side['fw'] == side['fh'] == 48)
    ok(f'in his speech bubble: bigger, 100 by 100 (0.1.57; 80 before) ({says and {k: says[k] for k in ("w", "h", "fw")}})', says and says['url'] == gus and says['imgs'] == 1 and says['w'] == says['h'] == says['fw'] == 100)
    ok('shrunk smooth, as the map shrinks its buildings, on his signature coral, as every leader face since 0.2.15 (his dark coral before)', side['smooth'] and says['smooth'] and side['bg'] == says['bg'] == 'rgb(242, 154, 116)')
    box, wrap, menu = (pg.locator(s).bounding_box() for s in ('#gusSay', '#mapWrap', '#menu'))
    ok(f'the speech bubble sits at the map\'s top left, clear of the side bar ({box})', abs(box['x'] - wrap['x'] - 22) <= 2 and abs(box['y'] - wrap['y'] - 18) <= 2 and box['x'] >= menu['x'] + menu['width'])
    pg.screenshot(path=str(SH / '260-gus-says.png'))
    js("() => document.activeElement.blur()"); pg.locator('#sbNews').screenshot(path=str(SH / '261-gus-side.png'))
    pg.click('#gusSayClose'); pg.wait_for_timeout(200)
    r = js(READ)
    ok('the close button sends the bubble away; his line is kept for when his face is clicked', not r['saying'] and r['line'])
    pg.reload(); pg.wait_for_timeout(1500)
    ok('the second open of the day: he says nothing', not js(READ)['saying'])

    # ---------- the alarms ----------
    hall = js(f"() => DB.projects.find(x => x.name === '{HALL}').id")
    state([])
    js("() => { Gus._test.forget(); Gus._test.sayMs(60000); }")
    force = lambda n: (js(f"() => Garbage._test.force('{hall}', {n})"), pg.wait_for_timeout(250))
    force(30)
    ok('30 pieces: no alarm yet', not js(READ)['saying'])
    force(60)
    r = js(READ)
    ok(f'past 50: "{r["say"]}"', r['saying'] and r['say'] == 'The city is getting dirty! We should do something about it.')
    js("() => Gus.hush()"); force(30); force(70)
    ok('climbing past 50 again the same day: quiet', not js(READ)['saying'])
    force(250)
    r = js(READ)
    ok(f'past 200: "{r["say"]}"', r['saying'] and r['say'] == 'The city is filthy! This is unacceptable!')
    js("() => { Gus.hush(); Gus._test.forget(); }"); force(0); force(600)
    r = js(READ)
    ok(f'jumping past both at once: only the worst speaks ({r["say"]})', r['say'] == 'The city is filthy! This is unacceptable!' and 'dirty' not in js("() => Gus._test.days()"))
    ok('the days he spoke are kept on this computer', js("() => JSON.parse(localStorage.getItem('nullovation-city:gus')).filthy") == js("() => ymd(Date.now())"))
    js("() => Gus.hush()")

    # ---------- a clean city again ----------
    js("() => { Motion.set('still'); }"); force(40); js("() => Gus.hush()")
    force(0); pg.wait_for_timeout(300)
    r = js(READ)
    cl = js("() => Gus.clean()")
    ok(f'the last piece goes: Clean streets is News, and waits in News with his face, no bubble by itself (0.1.96) ({cl})', not r['saying'] and cl in lines['clean'] and r['shown'])
    pg.click('.news-tile[data-k="ld:gus"] .news-face'); pg.wait_for_timeout(300)
    r = js(READ)
    ok(f'his face opens it, on the card as News ({r["say"]})', r['saying'] and r['say'] == cl and js("() => document.querySelector('#gusCard').dataset.type") == 'news')
    pg.click('#gusSayClose'); pg.wait_for_timeout(200)
    ok('his x: heard, and he steps away', not js(READ)['shown'] and js("() => Gus.clean()") == '')
    # 1.1.10: Clean streets has the x of any news on his face; garbage still out has none (above)
    force(40); js("() => Gus.hush()"); force(0); pg.wait_for_timeout(300)
    pg.hover('.news-tile[data-k="ld:gus"]')
    pg.click('.news-tile[data-k="ld:gus"] .news-dismiss', timeout=3000); pg.wait_for_timeout(300)
    ok('1.1.10 the x on his face takes Clean streets away unheard, and he steps away', not js(READ)['shown'] and js("() => Gus.clean()") == '')
    js(f"() => Garbage._test.force('{hall}', null)")
    js("() => Motion.set('full')")
    state([[HALL, None, [-2]]])
    js("() => { Gus._test.sayMs(600); Gus.hush(); Gus._test.forget(); }")
    force(20); force(80)
    saying = js(READ)['saying']
    pg.wait_for_timeout(900)
    ok('his bubble no longer goes by itself: it stays until closed (0.1.96, One Leader Card, X2)', saying and js(READ)['saying'])
    js("() => Gus.hush()")
    js(f"() => Garbage._test.force('{hall}', null)"); pg.wait_for_timeout(200)

    # ---------- the Garbage switch ----------
    js("() => Garbage.setOn(false)"); pg.wait_for_timeout(300)
    r = js(READ)
    ok('Garbage off: Gus goes with it, and says nothing as it goes', not r['shown'] and not r['saying'] and js("() => Gus.line()") == '')
    js("() => Garbage.setOn(true)"); pg.wait_for_timeout(300)
    r = js(READ)
    ok('Garbage on again: he is back, quietly', r['shown'] and not r['saying'])
    state([])
    b.close()
print(errors or 'no console errors')
