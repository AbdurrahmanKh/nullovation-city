"""Archive and delete, and talking to a leader (0.3.12 and 0.3.13, from the city's UX inspection, journeys J15 and J16,
answered in City UX Inspection, Round 2): Esc after Restore leaves the task restored (F15.2); deleting a milestone or a
project says it is for good, and what the archive loses (F15.3); archived tasks in a milestone's view are readable
(F15.8); Left and Right flip the card's pages (F16.6). Ctrl+Enter answering a question (F16.1) and the answered head
line (F16.3) are checked in test59, with the watcher."""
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
    tid = ev(f"""() => {{ const p = getProject('{gp}'), t = p.todos[0];
      Object.assign(t, {{ done: true, doneAt: Date.now() - 20 * 86400000, archived: true, archivedAt: Date.now() - 10 * 86400000 }}); changed(p); return t.id; }}""")
    state = lambda: ev(f"() => {{ const t = getProject('{gp}').todos.find(t => t.id === '{tid}'); return [t.done, !!t.archived]; }}")

    # ---------- F15.2: Restore, then Esc ----------
    ev(f"() => FullView.openTask('{gp}', '{tid}')"); pg.wait_for_timeout(500)
    pg.click('#pvTaskRestore'); pg.wait_for_timeout(300)
    ok('Restore brings it back, done', state() == [True, False])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    ok(f'F15.2 Esc after Restore closes the panel and leaves it restored ({state()})', state() == [True, False] and not ev("() => !!document.querySelector('#pvSide #pvTaskName, #pvSide #pvTaskTitle')"))

    # ---------- F15.3: deleting a milestone or a project ----------
    ev(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === '{tid}'); Object.assign(t, {{ archived: true, archivedAt: Date.now() }}); changed(p); }}""")
    ms = ev(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === '{tid}'); return [t.milestoneId, p.todos.filter(x => x.milestoneId === t.milestoneId).length]; }}")
    ev(f"() => FullView.close()"); ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
    pg.click(f'.ms[data-msid="{ms[0]}"] .ms-name-btn'); pg.wait_for_timeout(400)
    pg.click('#pvSide .btn-danger >> text=Delete milestone'); pg.wait_for_timeout(300)
    body = ev("() => document.querySelector('#cfBody').textContent")
    ok(f'F15.3 deleting a milestone says what goes, its archived tasks named, and that it is for good ({body})', body == f'Its {ms[1]} tasks go with it, 1 of them in the archive. This cannot be undone.')
    pg.click('.confirm-actions .btn:not(.btn-danger)'); pg.wait_for_timeout(200)
    pg.screenshot(path=str(SHOTS / '830-milestone-view.png'))

    # ---------- F15.8: archived tasks readable in the milestone view ----------
    op = ev("() => { const e = document.querySelector('#pvSide .pv-ms-task.archived'); return e ? +getComputedStyle(e).opacity : null; }")
    ok(f'F15.8 an archived task in the milestone view is dimmed less ({op})', op is not None and op >= 0.8)
    ev("() => FullView.close()"); pg.wait_for_timeout(200)

    # the project's delete says it is for good
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
    pg.click('#pvMore'); pg.wait_for_timeout(150)
    pg.click('.pv-menu-item >> text=Delete project'); pg.wait_for_timeout(300)
    body = ev("() => document.querySelector('#cfBody').textContent")
    ok(f'deleting a project says it cannot be undone ({body})', 'This cannot be undone' in body)
    pg.click('.confirm-actions .btn:not(.btn-danger)'); pg.wait_for_timeout(200)
    ev("() => FullView.close()"); pg.wait_for_timeout(200)

    # ---------- F16.6: Left and Right flip the card's pages ----------
    ev(f"""() => {{ const p = getProject('{gp}'), ts = p.todos.filter(t => !t.done);
      News.add(p, 'behind_more', {{ task: ts[0].text }}, {{ ref: {{ level: 2, tid: ts[0].id }}, key: 'behind:' + p.id }});
      News.add(p, 'week', {{ task: ts[1].text, n: 3 }}, {{ ref: {{ week: ymd(weekStartOf(Date.now())), tid: ts[1].id }}, key: 'week:' + p.id }});
      News._test.whole(true); MapView.select('{gp}', {{ glide: false }}); }}""")
    pg.wait_for_timeout(600)
    n = lambda: ev("() => (document.querySelector('#bubble .lc-pgn') || {}).textContent")
    ok(f'the status card holds two pages ({n()})', n() == '1 / 2')
    pg.focus('#ldFlipNext-card'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(300)
    ok(f'F16.6 Right on a page arrow flips to the next page ({n()})', n() == '2 / 2')
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(300)
    ok(f'and Left back ({n()})', n() == '1 / 2')
    ok('the focus stays on the arrows', ev("() => document.activeElement.classList.contains('lc-pg')"))
    b.close()
print(errors or 'no console errors')
