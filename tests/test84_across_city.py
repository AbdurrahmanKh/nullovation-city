"""Across the city (0.3.14 to 0.3.16, from the city's UX inspection, answered in City UX Inspection, Round 2, A1): the
shared keyboard pieces, Tab kept inside a popup (X4), the arrow keys in the link icon picker (F12.9; the T3 agent list's,
F6.7, and Esc closing its list first, F6.8, are checked in test53) and the dashed focus ring (X5); Esc keeping the title and a note's
text, with Put back, and nothing said when nothing changed (X10, X11, X12, X16); Undo on Delete task and Delete note
(X13); toasts over the map's bar (X7) and Enter inside the window (X9); a phone's words (X14); the grays (X17); one name
for Claude (X20); the map back in the middle when the view closes (X21)."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, DATA, TEST_CITY, write_note

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))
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
    words = lambda: ev("() => [...document.querySelector('#toast').childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim()")
    acts = lambda: ev("() => [...document.querySelectorAll('#toast .toast-act')].map(b => b.textContent)")
    task = lambda tid: ev(f"() => {{ const t = getProject('{gp}').todos.find(t => t.id === '{tid}'); return t ? {{ text: t.text, due: t.due, description: t.description }} : null; }}")

    # ---------- X4: Tab stays inside a popup ----------
    ev("() => Proxima.openReport('weekly')"); pg.wait_for_timeout(500)
    inside = []
    for _ in range(40):
        pg.keyboard.press('Tab'); inside.append(ev("() => !!document.activeElement.closest('.modal.panel')"))
    ok(f'X4 forty Tabs in the weekly report never leave it ({inside.count(False)} out)', all(inside))
    pg.keyboard.press('Shift+Tab'); ok('nor does Shift+Tab', ev("() => !!document.activeElement.closest('.modal.panel')"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- X5: the dashed ring on a face ----------
    ev("() => Leaders.open()"); pg.wait_for_timeout(300)
    pg.focus('#ldList .ld-tile'); pg.keyboard.press('Shift+Tab'); pg.keyboard.press('Tab'); pg.wait_for_timeout(100)
    ring = ev("() => { const s = getComputedStyle(document.activeElement); return [document.activeElement.className, s.outlineStyle, s.outlineWidth]; }")
    ok(f'X5 a face in the Leaders panel, focused from the keyboard, wears the dashed ring ({ring})', 'ld-tile' in ring[0] and ring[1] == 'dashed' and ring[2] == '2px')
    ev("() => Leaders.close(false)"); pg.wait_for_timeout(200)

    # ---------- the task panel: Esc, Put back, and Delete with Undo ----------
    tid = ev(f"() => getProject('{gp}').todos.find(t => !t.done).id")
    t0 = task(tid)
    ev(f"() => FullView.openTask('{gp}', '{tid}')"); pg.wait_for_timeout(500)
    ok('X20 the task panel\'s button says Claude', ev("() => document.querySelector('#pvTaskClaude').textContent.trim()") == 'Claude')
    ok('and so does What is next\'s', ev("() => (document.querySelector('#pvNextClaude') || {}).textContent").strip() == 'Claude')
    ev("() => FullView.escape()"); pg.wait_for_timeout(300)
    ok(f'X16 opened and closed with Esc, nothing changed: nothing is said ({words()!r})', 'undone' not in words())
    ev(f"() => FullView.openTask('{gp}', '{tid}')"); pg.wait_for_timeout(400)
    pg.click('#pvTaskName'); pg.keyboard.press('Control+End'); pg.keyboard.type(' twice')
    ev(f"() => {{ const t = getProject('{gp}').todos.find(t => t.id === '{tid}'); t.due = ymd(new Date(Date.now() + 2 * 86400000)); }}")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    t1 = task(tid)
    ok(f'X11 Esc while writing the title keeps it, and undoes the rest ({t1})', t1['text'] == t0['text'] + ' twice' and t1['due'] == t0['due'])
    ok(f'X10 its toast says so, with Put back ({words()}, {acts()})', words() == 'Task changes undone, all but the title.' and acts() == ['Put back'])
    pg.click('#toast .toast-act'); pg.wait_for_timeout(400)
    ok('Put back puts back what Esc undid, the task open again', task(tid)['due'] != t0['due'] and ev("() => !!document.querySelector('#pvSide #pvTaskName, #pvSide #pvTaskTitle')"))
    pg.click('#pvTaskDelete'); pg.wait_for_timeout(300)
    ok(f'X13 Delete task, with Undo ({words()}, {acts()})', task(tid) is None and words() == 'Task deleted.' and acts() == ['Undo'])
    pg.click('#toast .toast-act'); pg.wait_for_timeout(300)
    ok('Undo puts it back in its place', task(tid) is not None and ev(f"() => getProject('{gp}').todos.findIndex(t => t.id === '{tid}')") >= 0)

    # X3: closing the task panel gives the focus back to the row that opened it
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(300)
    pg.focus(f'#pv li.task[data-id="{tid}"] .task-title'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    ok('a task opened from its row, from the keyboard', ev("() => !!document.querySelector('#pvSide #pvTaskName, #pvSide #pvTaskTitle')"))
    pg.click('#pvSide .pv-top .icon-btn'); pg.wait_for_timeout(300)
    back = ev("() => [document.activeElement.className, (document.activeElement.closest('[data-id]') || {}).dataset && document.activeElement.closest('[data-id]').dataset.id]")
    ok(f'X3 closing the panel gives the focus back to the row that opened it ({back})', back[1] == tid)

    # notes: Esc keeps what was written; Delete note with Undo
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(300)
    pg.click('#pvAddNoteBtn'); pg.wait_for_timeout(300)
    pg.fill('#pvNoteTitle', 'Seed list'); write_note(pg, 'Beans, peas, kale.')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    n = ev(f"() => getProject('{gp}').notes.find(n => n.title === 'Seed list')")
    ok(f'X12 Esc on a new note keeps it, as Esc keeps a description ({n and n["text"]})', n is not None and n['text'] == 'Beans, peas, kale.')
    ev(f"() => {{ const n = getProject('{gp}').notes.find(n => n.title === 'Seed list'); document.querySelector('.pv-note-card') && [...document.querySelectorAll('.pv-note-card')].find(c => c.textContent.includes('Seed list')).click(); }}"); pg.wait_for_timeout(300)
    pg.click('#pvNoteDelete'); pg.wait_for_timeout(300)
    ok(f'X13 Delete note, with Undo ({words()}, {acts()})', words() == 'Note deleted.' and acts() == ['Undo'])
    pg.click('#toast .toast-act'); pg.wait_for_timeout(300)
    ok('Undo puts the note back', ev(f"() => getProject('{gp}').notes.some(n => n.title === 'Seed list')"))

    # ---------- Open in Claude: the agent list ----------
    pg.locator('#pvNextClaude').scroll_into_view_if_needed(); pg.click('#pvNextClaude'); pg.wait_for_timeout(300)
    inside = []
    for _ in range(25):
        pg.keyboard.press('Tab'); inside.append(ev("() => !!document.activeElement.closest('.oc-panel')"))
    ok(f'X4 Tab stays inside Open in Claude ({inside.count(False)} out)', all(inside))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- the link icon picker ----------
    pg.click('#pvAddLinkBtn'); pg.wait_for_timeout(300)
    pg.focus('#pvLinkIcon'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    i0 = ev("() => document.activeElement.getAttribute('aria-label')")
    pg.keyboard.press('ArrowRight'); i1 = ev("() => document.activeElement.getAttribute('aria-label')")
    ok(f'F12.9 the arrows move between the icons ({i0} to {i1})', i1 != i0 and ev("() => !!document.activeElement.closest('.icon-pop')"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes it and goes back to the icon button', ev("() => !document.querySelector('.icon-pop') && document.activeElement.id === 'pvLinkIcon'"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- X21: out of the view, the building back in the middle ----------
    ev("() => FullView.close()"); pg.wait_for_timeout(900)
    a = ev(f"() => {{ const a = MapView.anchors('{gp}'), r = document.querySelector('#mapWrap').getBoundingClientRect(); return [Math.round(a.baseX), Math.round(r.width)]; }}")
    ok(f'X21 closing the view glides the building back towards the middle of the map ({a})', abs(a[0] - a[1] / 2) < a[1] * 0.2)

    # ---------- X9 and X7: Enter and the toast over the bar ----------
    bar = ev("() => document.querySelector('.map-tools').getBoundingClientRect().top")
    en = ev("() => { const e = document.querySelector('#enterBtn'); return e.hidden ? null : e.getBoundingClientRect().bottom; }")
    ok(f'X9 Enter sits over the map\'s bar ({en} over {bar})', en is None or en <= bar)
    ev("() => toast('Testing the toast.')"); pg.wait_for_timeout(300)
    tb = ev("() => document.querySelector('#toast').getBoundingClientRect().bottom")
    ok(f'X7 a toast sits over the map\'s bar, not on it ({tb} over {bar})', tb <= bar)
    pg.screenshot(path=str(SHOTS / '840-toast-over-bar.png'))

    # ---------- X17: the version under the logo ----------
    ok('X17 the version under the logo is not see-through any more', ev("() => getComputedStyle(document.querySelector('#appVersion')).opacity") == '1')
    ctx.close()

    # ---------- X14: a phone's words ----------
    ctx, pg = page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ev = pg.evaluate
    ev("() => MapView.startPlace('Bakery', 'kiosk')"); pg.wait_for_timeout(300)
    ok(f'X14 the planting banner says tap on a phone ({ev("() => document.querySelector(\'#banner span\').innerText")})', 'tap a free plot' in ev("() => document.querySelector('#banner span').innerText") and 'click' not in ev("() => document.querySelector('#banner span').innerText"))
    b.close()
print(errors or 'no console errors')
