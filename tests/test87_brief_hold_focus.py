"""The status brief, a bubble held over a status card, and the keyboard's place (0.3.20, from City UX Inspection, Round 3
and the rest of X3): Copy status brief opens with a summary, then the projects most urgent first, the finished ones in
one line at the end (D1); a bubble that would open by itself waits while a status card is open, and opens when it
closes (L1); after acting or closing, the focus goes back to the control that opened the layer, or to the next item
after one goes: Mirror, a generic building picked, the Building panel closed, a leader picked, a link deleted and its
Undo, Archive done tasks, Delete task, a round's Remove, the wheel's arrows and Tab, Settings and the Leaders panel
closed, and a small panel opened from the project's more menu (X3)."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))
def page(b, **kw):
    ctx = b.new_context(**kw); ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    return ctx, pg

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx, pg = page(b, viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    act = lambda: ev("() => { const a = document.activeElement; return a ? [a.id, a.className, (a.closest('[data-id]') || {}).dataset ? a.closest('[data-id]').dataset.id : null, a.getAttribute('aria-label') || ''] : null; }")

    # ---------- D1: the status brief ----------
    ev(f"""() => {{ const day = n => ymd(new Date(Date.now() + n * 86400000));
      const g = getProject('{gp}'), c = getProject('{nc}');
      g.todos[0].due = day(-2); g.todos[1].due = day(3);
      setStar(g, g.todos[2], true);                                      // starring pins it too
      setPin(c, c.todos[1], true);
      const old = createProject('Old site', {{ u: 0, v: 0 }});
      old.todos.push({{ id: 'os1', text: 'Ship it', description: '', done: true, doneAt: Date.now(), due: '', milestoneId: null }});
      const rb = createProject('Recipe box', {{ u: 0, v: 2 }});
      rb.todos.push({{ id: 'rb1', text: 'Sort the soups', description: '', done: false, doneAt: null, due: '', milestoneId: null }});
      rb.urgency = {{ system: 'finish', lastWorked: Date.now() - 3600000 }};
      for (const p of DB.projects) changed(p); }}""")
    brief = ev("() => statusBrief()")
    lines = brief.split('\n')
    head = brief.split('\n## Garden planner')[0]
    ok('D1 the brief opens with a summary, before the first project', '\n## Summary\n' in head, head)
    ok('the red buildings, each with why', '\nRed:\n- Garden planner: 1 task is due within 2 days or overdue.' in head, head)
    ok('the yellow ones, each with why', '\nYellow:\n- Recipe box: A task was finished in the last 24 hours; 1 task left to finish.' in head, head)
    ok('what is overdue, with its building and how late', '\nOverdue:\n- Draw the beds on a grid, in Garden planner (2 days overdue)' in head, head)
    ok('what is due this week, the due words reading on', '\nDue this week:\n- Save a plan as a file, in Garden planner (due ' in head, head)
    ok('the starred task', '\nStarred: Add plant icons, in Garden planner.' in head, head)
    ok('the pinned tasks, the most urgent building first', '\nPinned:\n- Add plant icons, in Garden planner\n- Build the block art skill, in Nullovation City' in head, head)
    order = [l[3:] for l in lines if l.startswith('## ') and l != '## Summary']
    ok(f'then the projects, red first, then yellow, then the rest ({order})', order == ['Garden planner', 'Recipe box', 'Nullovation City'])
    ok('the finished one in one line at the end, before the report line', lines[-3] == 'Finished, every task done: Old site.' and lines[-1].startswith('When you finish'), lines[-3:])
    ok('the leader line still follows a project\'s name', '## Garden planner\nLeader: ' in brief or '## Garden planner\nProgress: ' in brief)
    ok('no garbage, and no dashes', 'arbage' not in brief and '–' not in brief and '—' not in brief)
    calm = ev("""() => { const keep = JSON.stringify(DB.projects.map(p => p.todos.map(t => [t.due, t.done])));
      for (const p of DB.projects) { p.pin = ''; p.star = ''; p.urgency = { system: 'none' }; for (const t of p.todos) t.due = ''; }
      const s = statusBrief(); return s.split('\\n## ')[1]; }""")
    ok(f'with nothing red, due or marked, the summary says so in a line each ({calm!r})', calm.startswith('Summary\nNo building is red or yellow.\nNothing overdue.\nNothing due this week.\nNo task wears the star.\nNo task is pinned.'))
    ev("() => { for (const n of ['Old site', 'Recipe box']) { const p = DB.projects.find(x => x.name === n); DB.projects.splice(DB.projects.indexOf(p), 1); } changed(DB.projects[0]); MapView.invalidate(); }")

    # ---------- L1: a bubble waits while a status card is open ----------
    ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(400)
    ok(f'L1 a status card open: a bubble that would open by itself waits ({ev("() => Hold.why()")})', ev("() => Hold.why()") == 'card')
    ev("() => Gus.say('The city is getting dirty! We should do something about it.')"); pg.wait_for_timeout(700)
    ok('Gus\'s word waits while the card is open', ev("() => Gus.waiting() && !Gus.isSaying() && document.querySelector('#gusSay').hidden"))
    pg.screenshot(path=str(SHOTS / '870-held-over-card.png'))
    ev("() => MapView.deselect()")
    ok('and he says it once the card closes', until(pg, lambda: ev("() => Gus.isSaying() && !document.querySelector('#gusSay').hidden"), 3000))
    ev("() => Gus.hush()"); pg.wait_for_timeout(200)

    # ---------- X3: Mirror and a generic building keep the focus ----------
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    flip0 = ev(f"() => !!getProject('{gp}').flip")
    pg.focus('#pvMirror'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok(f'X3 Mirror keeps the focus on Mirror ({act()})', act()[0] == 'pvMirror' and ev(f"() => !!getProject('{gp}').flip") != flip0)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    pg.focus('.pv-scene'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    other = ev(f"() => [...document.querySelectorAll('#pvSide .pick-card')].map(b => b.dataset.id).find(id => id !== getProject('{gp}').generic)")
    pg.focus(f'#pvSide .pick-card[data-id="{other}"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok(f'a generic building picked keeps the focus on it ({act()})', act()[2] == other and 'pick-card' in act()[1] and ev(f"() => getProject('{gp}').generic") == other)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok(f'Esc closes the Building panel, the focus back on the picture ({act()})', 'pv-scene' in act()[1])
    pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    pg.click('#pvSide .pv-top .icon-btn'); pg.wait_for_timeout(300)
    ok(f'and its x does the same ({act()})', 'pv-scene' in act()[1])

    # ---------- X3: Pick a leader, and a small panel from the more menu ----------
    pg.focus('#pvMore'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    pg.click('.pv-menu .pv-menu-item:nth-child(2)'); pg.wait_for_timeout(400)
    pg.focus('#pvSide .ld-opt[data-id="gus"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok(f'a leader picked keeps the focus on its face ({act()})', act()[2] == 'gus' and ev(f"() => getProject('{gp}').leader") == 'gus')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok(f'Pick a leader closed: the focus back on the more button that opened it ({act()})', act()[0] == 'pvMore')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    pg.click('.pv-menu .pv-menu-item:has-text("Load plan or tasks")'); pg.wait_for_timeout(400)
    ok('Load plan or tasks opens its panel', ev("() => Panel.isOpen()"))
    pg.click('.modal.panel .fv-actions .icon-btn'); pg.wait_for_timeout(300)
    ok(f'closed, the focus back on the more button ({act()})', act()[0] == 'pvMore')

    # ---------- X3: a link deleted, and its Undo ----------
    pg.click('[data-sec="links"] .pv-pencil'); pg.wait_for_timeout(300)
    ids = ev(f"() => getProject('{gp}').links.map(l => l.id)")
    pg.focus(f'.link-edit[data-id="{ids[0]}"] [aria-label="Delete link"]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok(f'X3 a link deleted: the focus on the next row\'s x ({act()})', act()[2] == ids[1] and act()[3] == 'Delete link')
    pg.click('#toast .toast-act'); pg.wait_for_timeout(300)
    ok(f'its Undo: the focus on the link that came back ({act()})', act()[2] == ids[0] and act()[3] == 'Delete link')
    pg.click('[data-sec="links"] .pv-done'); pg.wait_for_timeout(300)

    # ---------- X3: Delete task, the next row ----------
    rows = ev("() => [...document.querySelectorAll('#pv li.task')].map(li => li.dataset.id)")
    pg.focus(f'#pv li.task[data-id="{rows[1]}"] .task-title'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    pg.click('#pvTaskDelete'); pg.wait_for_timeout(400)
    ok(f'X3 Delete task: the focus on the row that took its place ({act()}, {rows[2]})', act()[2] == rows[2] and 'task-title' in act()[1])
    pg.click('#toast .toast-act'); pg.wait_for_timeout(300)

    # ---------- X3: a round's Remove, the description ----------
    tid = ev(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(t => !t.done && !t.due);
      t.round = {{ title: 'Beds, Round 1', file: 'beds-round1.json', at: Date.now(), q: {{ config: {{ title: 'Beds, Round 1' }}, questions: [{{ id: 'A', title: 'Rows or squares?' }}] }} }}; changed(p); return t.id; }}""")
    ev(f"() => FullView.openTask('{gp}', '{tid}')"); pg.wait_for_timeout(500)
    pg.focus('#pvRoundRemove'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok(f'X3 a round\'s Remove: the focus where the card was, on the description ({act()})', act()[0] == 'pvTaskDescView' and not ev(f"() => getProject('{gp}').todos.find(t => t.id === '{tid}').round"))
    ev("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- X3: Archive done tasks, Open in Claude in the view ----------
    mid = ev(f"""() => {{ const p = getProject('{gp}'), m = p.milestones[0], ts = p.todos.filter(t => t.milestoneId === m.id);
      for (const t of ts.slice(0, 2)) {{ t.done = true; t.doneAt = Date.now(); }} changed(p); return m.id; }}""")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
    pg.click('#pv .ms-name-btn:has-text("First release")'); pg.wait_for_timeout(400)
    pg.focus('#pvMsArchive'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok(f'X3 Archive done tasks: the focus on Open in Claude in the view ({act()})', act()[0] == 'pvMsClaude' or ev("() => !!document.activeElement.closest('#pvMsClaude')"))
    ev("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- X3: the wheel, the arrows reach Enter, Tab goes back ----------
    ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(400)
    ev("() => document.activeElement.blur()")
    pg.keyboard.press('f'); pg.wait_for_timeout(300)
    for _ in range(4):
        pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(60)
    ok(f'X3 the wheel\'s arrows reach Enter under the shortcuts ({act()})', 'wheel-enter' in act()[1])
    pg.keyboard.press('Tab'); pg.wait_for_timeout(200)
    ok(f'Tab closes the wheel, the focus on the map, not the bar ({act()})', not ev("() => Wheel.isOpen()") and act()[0] == 'map')

    # ---------- X3: Settings and the Leaders panel ----------
    pg.focus('#btnSettings'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    ok('the gear opens Settings', ev("() => Settings.isOpen()"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok(f'X3 Settings closed: the focus back on the gear that opened it ({act()})', act()[0] == 'btnSettings')
    pg.focus('#btnOpenSettings'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    inview = ev("() => { const r = document.activeElement.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; }")
    ok(f'opened from the side bar, back on its button, in view ({act()}, {inview})', act()[0] == 'btnOpenSettings' and inview)
    pg.focus('#btnOpenLeaders'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    inview = ev("() => { const r = document.activeElement.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; }")
    ok(f'the Leaders panel closed: back on its button, in view ({act()}, {inview})', act()[0] == 'btnOpenLeaders' and inview)
    b.close()
print(errors or 'no console errors')
