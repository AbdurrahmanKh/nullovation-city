"""Finding a project's building (0.3.0, from the city's UX inspection, journey J02, answered in City UX Inspection,
Round 2): Q and E go through the matches of a search; a search hides the bubbles and ghosts of the buildings it leaves
out (F2.2)."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, until, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    wait = lambda js, t=5000: until(pg, lambda: ev(js), t)
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    sel = lambda: ev("() => [App.selectedId, !document.querySelector('#bubble').hidden, document.activeElement && document.activeElement.id]")

    # ---------- Q and E go from match to match (Enter opens a match since Search That Finds the Task, test163) ----------
    pg.fill('#search', 'small'); pg.wait_for_timeout(200); ev("() => document.activeElement.blur()")
    ok('"small" matches both buildings', ev("() => DB.projects.filter(matchesFilter).length") == 2)
    pg.keyboard.press('e'); pg.wait_for_timeout(500)
    ok(f'E goes to the first match in map order and opens its card ({sel()})', sel()[:2] == [gp, True])
    pg.screenshot(path=str(SHOTS / '720-search-hop.png'))
    pg.keyboard.press('e'); pg.wait_for_timeout(500); ok('and again to the next', sel()[0] == nc)
    pg.keyboard.press('e'); pg.wait_for_timeout(500); ok('and round to the first', sel()[0] == gp)
    pg.keyboard.press('q'); pg.wait_for_timeout(500); ok('Q goes back', sel()[0] == nc)
    ev("() => MapView.deselect()")
    pg.fill('#search', 'nothing matches this'); pg.wait_for_timeout(200); ev("() => document.activeElement.blur()")
    pg.keyboard.press('e'); pg.wait_for_timeout(300)
    ok('no match: E selects nothing', sel()[:2] == [None, False])
    pg.fill('#search', ''); pg.wait_for_timeout(200)

    # ---------- F2.2: the buildings a search leaves out lose their bubbles and ghosts ----------
    ev(f"""() => {{ const p = getProject('{nc}'), t = p.todos.find(t => !t.done); t.due = ymd(new Date(Date.now() - 4 * 86400000)); changed(p); Ghosts._test.scan(); }}""")
    wait("() => Ghosts.items().length > 0")
    before = [ev(f"() => MapView._bubblesOf('{nc}').length"), ev("() => Ghosts.items().length")]
    ok(f'Nullovation City has an overdue task: its red bubble and its ghost ({before})', before[0] > 0 and before[1] > 0)
    pg.fill('#search', 'Garden'); pg.wait_for_timeout(300)
    after = [ev(f"() => MapView._bubblesOf('{nc}').length"), ev(f"() => MapView._bubblesOf('{gp}').length"), ev("() => Ghosts.items().length")]
    ok(f'searching "Garden" hides the bubbles and the ghost of Nullovation City, which it leaves out ({after})', after[0] == 0 and after[2] == 0)
    ok('a hidden bubble is not under the pointer either', ev(f"() => !MapView.bubbleAt('{nc}')"))
    pg.screenshot(path=str(SHOTS / '721-search-faded.png'))
    pg.fill('#search', ''); pg.wait_for_timeout(300)
    back = [ev(f"() => MapView._bubblesOf('{nc}').length"), ev("() => Ghosts.items().length")]
    ok(f'cleared, they are back ({back})', back == before)
    b.close()
print(errors or 'no console errors')
