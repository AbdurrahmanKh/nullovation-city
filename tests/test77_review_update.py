"""Reviewing an update from Claude (0.3.5, from the city's UX inspection, journey J07, answered in City UX Inspection,
Round 2): the wheel over a leaders' card with more than fits scrolls it rather than zooming the map (F7.1); Undo says
what it took back (F7.7)."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1366, 'height': 360}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    wait = lambda js, t=5000: until(pg, lambda: ev(js), t)
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")

    # ---------- F7.1: the wheel over a card with more than fits ----------
    ev(f"""() => {{ const p = getProject('{gp}'), ts = p.todos.filter(t => !t.done);
      ts[0].text = 'Draw the beds on a grid, with the paths between them, the water tap, the compost corner, the shed, the fence along the north side and the gate, and label each bed with what grows there this season and the next';
      ts[0].threads = [{{ id: 'cli:t-77', env: 'env-1', agent: '', kind: 'build', title: ts[0].text, at: Date.now(), last: Date.now() }}];   // its Check T3 takes a row
      News.add(p, 'behind_more', {{ task: ts[0].text }}, {{ ref: {{ level: 2, tid: ts[0].id }}, key: 'behind:' + p.id }});
      News.add(p, 'due_many', {{ task: ts[1].text, n: 3 }}, {{ ref: {{ day: ymd(), tid: ts[1].id }}, key: 'due:' + p.id + ':' + ymd() }});
      News.pump(); }}""")
    wait("() => !document.querySelector('#ldSay').hidden")
    sc = ev("() => { const s = scrollerOf(document.querySelector('#ldSay .lc-body')); return s ? [s.id || s.className, s.scrollHeight, s.clientHeight] : null; }")
    ok(f'on a short window the leaders\' card holds more than fits ({sc})', sc is not None)
    box = pg.query_selector('#ldSay').bounding_box()
    z0 = ev("() => document.querySelector('#zoomLevel').textContent")
    pg.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
    pg.mouse.wheel(0, 300); pg.wait_for_timeout(400)
    st = ev("() => { const s = scrollerOf(document.querySelector('#ldSay .lc-body')); return [s ? s.scrollTop : -1, document.querySelector('#zoomLevel').textContent]; }")
    ok(f'F7.1 the wheel over it scrolls the card, and leaves the zoom ({z0} then {st})', st[0] > 0 and st[1] == z0)
    pg.screenshot(path=str(SHOTS / '770-card-scrolls.png'))
    # over its head, which stays while the page scrolls under it (1.0.37)
    ev("() => { document.querySelector('#ldSay .lc-body').scrollTop = 0; }"); hd = pg.query_selector('#ldSay .lc-head').bounding_box()
    pg.mouse.move(hd['x'] + 200, hd['y'] + 16); pg.mouse.wheel(0, 300); pg.wait_for_timeout(400)
    st = ev("() => [document.querySelector('#ldSay .lc-body').scrollTop, document.querySelector('#zoomLevel').textContent]")
    ok(f'and over its head too, the head staying in view ({st})', st[0] > 0 and st[1] == z0 and pg.query_selector('#ldSay .lc-head').bounding_box()['y'] == hd['y'])
    pg.mouse.move(1200, 300); pg.mouse.wheel(0, -300); pg.wait_for_timeout(600)
    ok('over the map the wheel still zooms', ev("() => document.querySelector('#zoomLevel').textContent") != z0)

    # ---------- F7.7: Undo says what it took back ----------
    toast = lambda: ev("() => [...document.querySelector('#toast').childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim()")   # its words, not its Undo (0.3.6)
    ev(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(t => !t.done);
      t.round = {{ title: 'Stack, Round 1', file: 'stack-round1.json', at: Date.now() }};
      p.notes.push({{ id: 'n_kept', title: 'Where the stack stands', text: 'A note Claude added.', at: Date.now() }});
      ClaudeInbox.undo(p, {{ todos: [], notes: [], links: [], updated: [], rounds: [{{ id: t.id, was: {{ round: null, need: false }}, line: null }}], ms: [] }}); }}""")
    pg.wait_for_timeout(200)
    ok(f'F7.7 Undo on a round names the round it took back ({toast()})', toast() == 'Took back the wizard round, Stack, Round 1.')
    ok('and the note stays', ev(f"() => getProject('{gp}').notes.some(n => n.id === 'n_kept')"))
    ev(f"""() => {{ const p = getProject('{gp}'); ClaudeInbox.undo(p, {{ todos: [], notes: ['n_kept'], links: [], updated: [], rounds: [], ms: [] }}); }}""")
    pg.wait_for_timeout(200)
    ok(f'a note by its title ({toast()})', toast() == 'Took back the note, Where the stack stands.')
    ev(f"""() => {{ const p = getProject('{gp}');
      p.todos.push({{ id: 't_a', text: 'A', description: '', done: false, doneAt: null, due: '', milestoneId: p.milestones[0].id }}, {{ id: 't_b', text: 'B', description: '', done: false, doneAt: null, due: '', milestoneId: p.milestones[0].id }});
      p.links.push({{ id: 'l_a', label: 'Beds sketch', url: 'https://example.com/beds', icon: 'link' }});
      ClaudeInbox.undo(p, {{ todos: ['t_a', 't_b'], notes: [], links: ['l_a'], updated: [], rounds: [], ms: [] }}); }}""")
    pg.wait_for_timeout(200)
    ok(f'several, by their counts ({toast()})', toast() == 'Took back 2 tasks and 1 link from Garden planner.')
    b.close()
print(errors or 'no console errors')
