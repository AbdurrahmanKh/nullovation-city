"""Adding a task and ticking it done (0.3.2, from the city's UX inspection, journey J04, answered in City UX Inspection,
Round 2): the tick that finishes a milestone takes its one task from done off the open card (F4.1); the line over the
map keeps a half typed task until it is added, and Esc clears it (F4.5); a card opened with Q or E is the next Tab stop
(F4.8); on a phone a building tapped minimizes the leader's bubble over its card (F4.9)."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    pg.wait_for_function("() => typeof News !== 'undefined'"); pg.evaluate("() => News._test.whole(true)")     # the news on the map's card too, to read it there
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    card = lambda: ev("() => document.querySelector('#bubble').innerText")

    # ---------- F4.1: the tick that finishes a milestone ----------
    ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(400)
    ev(f"""() => {{ const p = getProject('{gp}'), m = p.milestones.find(m => m.name === 'First release'), ts = p.todos.filter(t => t.milestoneId === m.id);
      for (const t of ts.slice(0, -1)) {{ tickTask(p, t); changed(p); }} }}""")
    pg.wait_for_timeout(500)
    ok('three of four ticked: the card says First release is one task from done', 'First release is one task from done' in card())
    pg.click('#bubble input[type=checkbox]'); pg.wait_for_timeout(300)
    ok(f'F4.1 the last tick, in the card, takes the line off it at once ({card()[:80]!r})', 'one task from done' not in card())
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    ok('and the leader card in the project view does not say it either', 'one task from done' not in ev("() => document.querySelector('#pvLeader') ? document.querySelector('#pvLeader').innerText : ''"))
    ev("() => FullView.close()"); ev("() => MapView.deselect()"); pg.wait_for_timeout(300)

    # ---------- F4.5: a half typed task is kept ----------
    pg.keyboard.press('t'); pg.wait_for_timeout(200)
    start = ev("() => document.querySelector('#quickAdd input').value")
    pg.keyboard.type('Water the beds !fri #weekly'); pg.wait_for_timeout(100)
    typed = ev("() => document.querySelector('#quickAdd input').value")
    pg.mouse.click(1000, 600); pg.wait_for_timeout(400)
    ok('a click on the map closes the line', not ev("() => QuickAdd.isOpen()"))
    ev("() => MapView.deselect()")
    pg.keyboard.press('t'); pg.wait_for_timeout(200)
    ok(f'F4.5 T opens it again with what was typed ({typed!r})', ev("() => document.querySelector('#quickAdd input').value") == typed)
    pg.mouse.click(1000, 600); pg.wait_for_timeout(400); ev("() => MapView.deselect()")
    pg.click('#btnTask'); pg.wait_for_timeout(200)
    ok('so does + Task', ev("() => document.querySelector('#quickAdd input').value") == typed)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.keyboard.press('t'); pg.wait_for_timeout(200)
    ok(f'Esc clears it: the line opens as before ({start!r})', ev("() => document.querySelector('#quickAdd input').value") == start)
    ev("() => { const i = document.querySelector('#quickAdd input'); i.value = 'Weed the beds /Garden-planner'; i.dispatchEvent(new Event('input', { bubbles: true })); }")
    pg.wait_for_timeout(100); pg.keyboard.press('Escape') if ev("() => { const l = document.querySelector('#quickAdd .qa-list'); return !!l && !l.hidden; }") else None
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    added = ev("() => DB.projects.some(p => p.todos.some(t => t.text === 'Weed the beds'))")
    pg.keyboard.press('t'); pg.wait_for_timeout(200)
    ok('a task added uses the line up: the next one opens as before', added and ev("() => document.querySelector('#quickAdd input').value") != start + 'Weed the beds' and 'Weed' not in ev("() => document.querySelector('#quickAdd input').value"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.keyboard.press('t'); pg.wait_for_timeout(200)
    v0 = ev("() => document.querySelector('#quickAdd input').value")
    pg.mouse.click(1000, 600); pg.wait_for_timeout(400); ev("() => MapView.deselect()")
    pg.keyboard.press('t'); pg.wait_for_timeout(200)
    ok(f'a line closed with only what it opened with keeps no draft ({v0!r})', ev("() => document.querySelector('#quickAdd input').value") == v0)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- F4.8: Q and E, then Tab ----------
    ev("() => document.activeElement.blur()")
    pg.keyboard.press('e'); pg.wait_for_timeout(500)
    ok('E selects a building with its card, and the card has the focus', ev("() => !!App.selectedId && document.activeElement.id === 'bubble'"))
    pg.keyboard.press('Tab'); pg.wait_for_timeout(100)
    f = ev("() => { const a = document.activeElement; return [document.querySelector('#bubble').contains(a), a.tagName, a.type || '']; }")
    ok(f'F4.8 the next Tab is the card\'s first control ({f})', f[0])
    first = ev("() => { const c = [...document.querySelectorAll('#bubble button, #bubble input, #bubble a[href]')].find(e => e.offsetParent); return c === document.activeElement; }")
    ok('its very first one', first)
    pg.screenshot(path=str(SHOTS / '740-e-tab-card.png'))
    ev("() => document.querySelector('#bubble').focus()")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok('Enter with the card focused still opens the line on its building', ev("() => QuickAdd.isOpen()"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ev("() => MapView.deselect()")
    ctx.close()

    # ---------- F4.9: on a phone, a building tapped with a leader's bubble open ----------
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    pg.wait_for_function("() => typeof News !== 'undefined'"); pg.evaluate("() => News._test.whole(true)")     # the news on the map's card too, to read it there
    ev = pg.evaluate
    wait = lambda js, t=5000: until(pg, lambda: ev(js), t)
    ev("""() => { const p = DB.projects.find(p => p.name === 'Garden planner'), t = p.todos.find(t => !t.done);
      News.add(p, 'behind_more', { task: t.text }, { ref: { level: 2, tid: t.id }, key: 'behind:' + p.id }); News.pump(); }""")
    wait("() => !document.querySelector('#ldSay').hidden")
    ok('a leader\'s bubble is open on the phone', pg.is_visible('#ldSay'))
    a = ev("() => { const p = DB.projects.find(p => p.name === 'Garden planner'); const a = MapView.anchors(p.id); return [a.baseX, (a.topY + a.baseY) / 2]; }")
    ev("() => MapView.select(DB.projects.find(p => p.name === 'Garden planner').id)"); pg.wait_for_timeout(600)
    st = ev("() => [!document.querySelector('#bubble').hidden, document.querySelector('#ldSay').hidden]")
    ok(f'F4.9 a building selected on the phone: its card shows, and the bubble over it minimizes to News ({st})', st == [True, True])
    pg.screenshot(path=str(SHOTS / '741-phone-card.png'))
    b.close()
print(errors or 'no console errors')
