"""Finding a project's building (0.2.20, from the city's UX inspection, journey J02, answered in City UX Inspection,
Round 2): Enter in Search the city goes to the first match and opens its card, Enter again to the next, Shift+Enter
back (F2.1); a search hides the bubbles and ghosts of the buildings it leaves out (F2.2)."""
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
    ev = pg.evaluate
    wait = lambda js, t=5000: until(pg, lambda: ev(js), t)
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    sel = lambda: ev("() => [App.selectedId, !document.querySelector('#bubble').hidden, document.activeElement && document.activeElement.id]")

    # ---------- F2.1: Enter goes through the matches ----------
    pg.fill('#search', 'small'); pg.wait_for_timeout(200)
    ok('"small" matches both buildings', ev("() => DB.projects.filter(matchesFilter).length") == 2)
    pg.press('#search', 'Enter'); pg.wait_for_timeout(500)
    ok(f'Enter goes to the first match in map order and opens its card, the focus staying in the field ({sel()})', sel() == [gp, True, 'search'])
    pg.screenshot(path=str(SHOTS / '720-search-enter.png'))
    pg.press('#search', 'Enter'); pg.wait_for_timeout(500)
    ok(f'Enter again goes to the next match ({sel()})', sel() == [nc, True, 'search'])
    pg.press('#search', 'Enter'); pg.wait_for_timeout(500)
    ok('and round to the first after the last', sel()[0] == gp)
    pg.press('#search', 'Shift+Enter'); pg.wait_for_timeout(500)
    ok('Shift+Enter goes back', sel()[0] == nc)
    pg.fill('#search', 'Garden'); pg.wait_for_timeout(200)
    pg.press('#search', 'Enter'); pg.wait_for_timeout(500)
    ok('one match: Enter goes to it', sel()[0] == gp)
    ev("() => MapView.deselect()")
    pg.fill('#search', 'nothing matches this'); pg.wait_for_timeout(200)
    pg.press('#search', 'Enter'); pg.wait_for_timeout(300)
    ok('no match: Enter selects nothing', sel()[:2] == [None, False])
    pg.fill('#search', ''); pg.press('#search', 'Enter'); pg.wait_for_timeout(300)
    ok('an empty search: Enter selects nothing either', sel()[:2] == [None, False])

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
    ctx.close()

    # ---------- F2.1 on a phone: Enter closes the menu and shows the match ----------
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    pg.tap('#menuToggle'); pg.wait_for_timeout(400)
    ok('the menu is open, with the search', ev("() => document.querySelector('#menu').classList.contains('open')") and pg.is_visible('#search'))
    pg.fill('#search', 'Garden'); pg.press('#search', 'Enter'); pg.wait_for_timeout(800)
    st = ev("""() => { const c = document.querySelector('#bubble').getBoundingClientRect();
      return [App.selectedId === DB.projects.find(p => p.name === 'Garden planner').id, document.querySelector('#menu').classList.contains('open'), !document.querySelector('#bubble').hidden, c.left >= 0 && c.right <= innerWidth]; }""")
    ok(f'Enter on a phone closes the menu, goes to the match and opens its card, in the screen ({st})', st == [True, False, True, True])
    pg.screenshot(path=str(SHOTS / '722-search-phone.png'))
    b.close()
print(errors or 'no console errors')
