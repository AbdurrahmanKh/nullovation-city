"""Editing a task (0.3.3, from the city's UX inspection, journey J05, answered in City UX Inspection, Round 2): the row
that opened a task stays where it was in the project view (F5.2); a repeat that gives a task with no date its first
one says when it starts (F5.5)."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    tid = ev(f"() => getProject('{gp}').todos.find(t => t.text === 'Add plant icons').id")
    top = lambda: ev(f"() => {{ const r = document.querySelector('#pv li.task[data-id=\"{tid}\"]'); return r ? Math.round(r.getBoundingClientRect().top) : null; }}")

    # ---------- F5.2: the row stays where it was ----------
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    ev(f"() => document.querySelector('#pv li.task[data-id=\"{tid}\"]').scrollIntoView({{ block: 'center' }})"); pg.wait_for_timeout(200)
    before = top()
    pg.click(f'#pv li.task[data-id="{tid}"] .task-text, #pv li.task[data-id="{tid}"]', position={'x': 60, 'y': 10}); pg.wait_for_timeout(900)
    after = top()
    narrowed = ev("() => document.querySelector('#pv').getBoundingClientRect().width")
    ok(f'the task opens beside the view, which narrows on a laptop ({narrowed} px)', ev("() => !!document.querySelector('#pvSide #pvTaskName, #pvSide #pvTaskTitle')"))
    ok(f'F5.2 the row that opened it stays where it was ({before} then {after})', before is not None and after is not None and abs(after - before) <= 12 and 0 <= after <= 768)
    pg.screenshot(path=str(SHOTS / '750-row-stays.png'))

    # ---------- F5.5: Weekly on a task with no date ----------
    ok('the task has no due date', ev(f"() => getProject('{gp}').todos.find(t => t.id === '{tid}').due") == '')
    pg.select_option('#pvRepeat', 'week'); pg.wait_for_timeout(300)
    line = ev("() => { const e = document.querySelector('#pvRepeatStart'); return e ? e.textContent : null; }")
    today = ev("() => 'Starts today, ' + weekdayOf(ymd()) + ' ' + fmtDate(Date.now()) + '.'")
    ok(f'F5.5 Weekly gives it today and says so under the weekdays ({line})', line == today)
    ok('the line sits after the weekday buttons', ev("() => !!(document.querySelector('.pv-repeat-days').compareDocumentPosition(document.querySelector('#pvRepeatStart')) & Node.DOCUMENT_POSITION_FOLLOWING)"))
    pg.screenshot(path=str(SHOTS / '751-repeat-starts.png'), clip=pg.query_selector('#pvSide').bounding_box())
    pg.click('.pv-repeat-days [aria-pressed="false"]'); pg.wait_for_timeout(300)
    ok('it stays while the panel is open', ev("() => !!document.querySelector('#pvRepeatStart')"))
    ev(f"() => FullView.openTask('{gp}', '{tid}')"); pg.wait_for_timeout(500)
    ok('opened again, a task that already has its date says nothing', ev("() => !document.querySelector('#pvRepeatStart')"))
    other = ev(f"() => getProject('{gp}').todos.find(t => !t.done && !t.due && !t.repeat).id")
    ev(f"() => {{ const t = getProject('{gp}').todos.find(t => t.id === '{other}'); t.due = ymd(new Date(Date.now() + 3 * 86400000)); FullView.openTask('{gp}', '{other}'); }}"); pg.wait_for_timeout(500)
    pg.select_option('#pvRepeat', 'week'); pg.wait_for_timeout(300)
    ok('a task with a date of its own keeps it, and the panel says nothing of a start', ev("() => !document.querySelector('#pvRepeatStart')"))
    b.close()
print(errors or 'no console errors')
