"""Search lists its matches under the field (Search That Finds the Task, Round 1): the best first, each with its building,
the other lists aside; done and archived tasks, notes, links, rounds by their title, buildings and milestones; one kind
alone; what a click and Enter open; several words; the / key; and a phone."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, ready, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))
CITY = """() => { const p = DB.projects.find(x => x.name === 'Garden planner'), c = DB.projects.find(x => x.name === 'Nullovation City'), T = Date.now(), D = 86400000;
  const add = (id, text, o) => { const t = Object.assign({ id, text, description: '', done: false, doneAt: null, due: '', milestoneId: 'm_first' }, o); p.todos.push(t); return t; };
  add('z_open', 'Water the zinnias', { due: ymd(T - 3 * D), description: 'Every **second** day.' });
  add('z_deep', 'Pick the flowers', { description: 'Ask the shop first.\\n\\n## Which\\n- [the zinnias](https://example.com/z) in the front bed' });
  add('z_done', 'Buy zinnias', { done: true, doneAt: T - 2 * D });
  const a = add('z_arch', 'Order the zinnia seeds', { done: true, doneAt: T - 30 * D, archived: true, archivedAt: T - 20 * D });
  a.notes = [{ id: 'n_arch', title: 'Old zinnia prices', text: 'Two a pack.', at: T - 31 * D }];
  const r = add('z_round', 'Decide the border', {}); r.round = makeRound({ round: { config: { title: 'Zinnia border, Round 1' }, questions: [{ id: 'A1', section: 'S', title: 'Marigolds', question: 'Marigolds too?', options: ['Yes', 'No'] }] }, answers: null }, 'b.json');
  r.notes = [{ id: 'n_task', title: 'Colors', text: 'Red zinnias only.', at: T }];
  p.notes.push({ id: 'n_own', title: 'Zinnia care', text: 'Full sun.', at: T }); p.links.push({ id: 'l_z', label: 'Zinnia shop', url: 'https://example.com/zin', icon: 'web', shortcut: true });
  p.milestones.push({ id: 'm_z', name: 'Zinnia season', collapsed: false }); add('z_ms', 'Plan ahead', { milestoneId: 'm_z' });
  c.todos.push({ id: 'z_city', text: 'Draw a zinnia park', description: '', done: false, doneAt: null, due: '', milestoneId: 'm_seed_art' }); changed(p); changed(c); }"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def page(**k):
        ctx = b.new_context(**k); ctx.add_init_script(TEST_CITY); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE); ready(pg); pg.evaluate(CITY); return pg
    pg = page(viewport={'width': 1366, 'height': 900}); ev = pg.evaluate
    ids = lambda: ev("() => [...document.querySelectorAll('#searchRows .sr-row')].map(r => r.dataset.id.replace(/:[^:]*:/, ' ').split(':')[0])")
    lit = lambda: ev("() => { const r = [...document.querySelectorAll('.sr-row.on')]; return r.length === 1 && document.querySelector('#search').getAttribute('aria-activedescendant') === r[0].id ? r[0].dataset.id.split(':')[2] : r.length; }")
    row = lambda i: pg.locator(f'.sr-row[data-id*=":{i}"]').first
    seen = lambda s: pg.is_visible(s)
    def find(q): pg.fill('#search', q); pg.wait_for_timeout(120)
    def shut(): ev("() => { FullView.close(); MapView.deselect(); }"); pg.wait_for_timeout(250)

    # ---------- the list ----------
    ok('with nothing typed, no list, and the lists as ever', not seen('#searchList') and seen('#btnRecap'))
    find('zinnia')
    got = ids()
    ok('open tasks first, before what is done', set(got[:2]) == {'task z_open', 'task z_city'} and 'task z_arch' not in got, got)
    ok('eight at first, and the rest on a press, the focus on the first of them', len(got) == 8 and seen('#searchMore button'))
    pg.click('#searchMore button'); pg.wait_for_timeout(150); got = ids()
    ok('every kind is there: tasks, notes, a link, a round and a milestone', {'task z_open', 'task z_deep', 'task z_done', 'task z_arch', 'note n_own', 'note n_task', 'note n_arch', 'link l_z', 'round z_round', 'milestone m_z', 'task z_city'} == set(got), got)
    ok('a done task after the notes, and an archived one after it', got.index('round z_round') < got.index('task z_done') < got.index('task z_arch'), got)
    ok('with the focus on the first new row', ev("() => document.activeElement === document.querySelectorAll('.sr-row')[8]"))
    ok('the ones found inside a text come last, with that text', set(got[-2:]) == {'task z_deep', 'note n_task'} and 'zinnias' in row('z_deep').locator('.sr-x').inner_text() and '](' not in row('z_deep').inner_text() and row('z_open').locator('.sr-x').count() == 0, got)
    ok('the words are marked in the title', ev("() => [...document.querySelectorAll('.sr-row mark')].every(m => /^zinnia$/i.test(m.textContent)) && document.querySelectorAll('.sr-t mark').length === 9"))
    ok('each row names its building, and a done one is crossed out with its day', all('Garden planner' in row(i).inner_text() for i in ('z_open', 'n_own', 'l_z', 'z_round', 'm_z')) and ev("() => [...document.querySelectorAll('.sr-row.past')].length") == 2 and str(ev("() => fmtDate(DB.projects.flatMap(p => p.todos).find(t => t.id === 'z_arch').doneAt)")) in row('z_arch').inner_text())
    ok('late is said in red', '3 days' in row('z_open').locator('.sr-s.late').inner_text())
    ok('the count, and the other lists aside', '11' in pg.inner_text('#count') and not seen('#btnRecap') and not seen('#sbDue') and seen('#btnOpenSettings'), pg.inner_text('#count'))
    pg.locator('#sbLists').evaluate('e => { e.scrollTop = 0; }'); pg.screenshot(path=str(SHOTS / '1630-search-list.png'))
    find('marigolds'); ok('a round is read by its title only', ids() == [] and not seen('#searchList'), ids())
    ok('with no match every building fades', ev("() => DB.projects.filter(matchesFilter).length") == 0)

    # ---------- several words, a building's name, a milestone ----------
    find('zinnias water'); ok('the words in any order', ids() == ['task z_open'], ids())
    find('garden zinnia care'); ok("the building's name counts for its words", ids() == ['note n_own'], ids())
    find('garden plan'); ok('a building found by its name comes first', ids()[0].startswith('building'), ids())
    row(ev("() => DB.projects.find(p => p.name === 'Garden planner').id")).click(); pg.wait_for_timeout(500)
    ok('and a click goes to it', ev("() => { const s = getProject(App.selectedId); return s && s.name; }") == 'Garden planner'); shut()

    # ---------- one kind alone ----------
    find('zinnia'); pg.click('.sr-tab[data-id="note"]'); pg.wait_for_timeout(120)
    ok('Notes shows the notes alone', set(ids()) == {'note n_own', 'note n_task', 'note n_arch'} and pg.get_attribute('.sr-tab[data-id="note"]', 'aria-pressed') == 'true' and ev("() => document.activeElement.dataset.id") == 'note', ids())
    pg.click('.sr-tab[data-id="note"]'); pg.wait_for_timeout(120); ok('and a second press everything', len(ids()) == 8)

    # ---------- the keyboard ----------
    pg.focus('#search'); all8 = ids(); ok('the first match is lit', lit() == all8[0].split()[1])
    pg.keyboard.press('ArrowDown'); pg.keyboard.press('ArrowDown'); pg.keyboard.press('ArrowUp')
    ok('the arrows move the light, the focus in the field', lit() == all8[1].split()[1] and ev("() => document.activeElement.id") == 'search', lit())
    find('zinnias water'); pg.press('#search', 'Enter'); pg.wait_for_timeout(500)
    ok('Enter opens the match that is lit, the list staying', seen('#pvTaskDue') and ev("() => FullView.isOpen()") and ids() == ['task z_open'])
    pg.screenshot(path=str(SHOTS / '1631-search-opened.png'))
    find('zinnia'); row('z_city').click(); pg.wait_for_timeout(500)
    ok('and from one to the next, in another building', ev("() => getProject(FullView.currentId()).name") == 'Nullovation City' and lit() == 'z_city', lit())
    pg.focus('#search'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc empties the field first, closing nothing', pg.input_value('#search') == '' and ev("() => FullView.isOpen()") and seen('#btnRecap') and ev("() => DB.projects.every(matchesFilter)"))
    shut(); find('zinnia'); ev("() => document.activeElement.blur()"); pg.keyboard.press('/'); pg.wait_for_timeout(100)
    ok('/ goes to the field, what was typed selected', ev("() => { const s = document.querySelector('#search'); return document.activeElement === s && s.selectionEnd - s.selectionStart; }") == 6)
    ev("() => { document.activeElement.blur(); Settings.open(); }"); pg.wait_for_timeout(200); ev("() => document.activeElement.blur()"); pg.keyboard.press('/'); pg.wait_for_timeout(200)
    ok('from Settings too, which closes', not seen('#settings') and ev("() => document.activeElement.id") == 'search')
    pg.keyboard.type('a/b'); ok('typed in the field it is a /', pg.input_value('#search') == 'a/b')

    # ---------- what a click opens ----------
    find('zinnia'); pg.click('#searchMore button'); pg.wait_for_timeout(150)
    row('n_own').click(); pg.wait_for_timeout(400); ok('a note opens in its building', ev("() => { const f = document.querySelector('#pvNoteTitle'); return f && f.value; }") == 'Zinnia care')
    row('n_task').click(); pg.wait_for_timeout(400); ok("a task's note in its task", ev("() => { const f = document.querySelector('#pvNoteTitle'); return f && f.value; }") == 'Colors')
    row('z_arch').click(); pg.wait_for_timeout(400); ok('an archived task to read, or restore', seen('#pvTaskBackArch'))
    row('n_arch').click(); pg.wait_for_timeout(400); ok("an archived task's note to read, over it", ev("() => Panel.isOpen()")); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    row('m_z').click(); pg.wait_for_timeout(400); ok('a milestone in its panel', ev("() => [...document.querySelectorAll('input')].some(i => i.value === 'Zinnia season')"))
    row('z_round').click(); pg.wait_for_timeout(400); ok('a round to read', ev("() => Panel.isOpen()") and pg.locator('.rd-body').count() == 1); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    a = row('l_z'); ok('a link is its address, in a new tab', a.get_attribute('href') == 'https://example.com/zin' and a.get_attribute('target') == '_blank')

    # ---------- kept up to date ----------
    shut(); find('zinnias water'); el = ev("() => { window.__row = document.querySelector('.sr-row'); Menu.refresh(); return window.__row.isConnected; }")
    ok('drawn again with nothing changed, the rows stay the same ones', el)
    ev("() => { const p = DB.projects.find(x => x.name === 'Garden planner'); tickTask(p, p.todos.find(t => t.id === 'z_open')); changed(p); }"); pg.wait_for_timeout(200)
    ok('a tick crosses its row out', pg.locator('.sr-row.past').count() == 1)
    ev("() => { const p = DB.projects.find(x => x.name === 'Garden planner'); p.todos = p.todos.filter(t => t.id !== 'z_open'); changed(p); }"); pg.wait_for_timeout(200)
    ok('and a deleted task leaves the list', ids() == [])
    ev("() => { const p = DB.projects.find(x => x.name === 'Garden planner'); p.todos[0].text = 'شراء الأرض'; changed(p); }"); find('الارض')
    ok("Arabic letters' forms count as one, and are marked", ids() != [] and pg.locator('.sr-row mark').first.inner_text() == 'الأرض')
    pg.context.close()

    # ---------- a phone ----------
    pg = page(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); ev = pg.evaluate
    pg.tap('#menuToggle'); pg.wait_for_timeout(400); pg.fill('#search', 'zinnia'); pg.wait_for_timeout(200)
    ok('on a phone the list is in the menu, inside it', pg.locator('.sr-row').count() == 8 and ev("() => { const m = document.querySelector('#menu').getBoundingClientRect(); return [...document.querySelectorAll('.sr-row, .sr-tab')].every(r => { const b = r.getBoundingClientRect(); return b.left >= 0 && b.right <= m.right; }); }"))
    pg.screenshot(path=str(SHOTS / '1632-search-phone.png'))
    pg.locator('.sr-row[data-id*=":z_open"]').tap(); pg.wait_for_timeout(600)
    ok('a tap opens the match and closes the menu', ev("() => !document.querySelector('#menu').classList.contains('open') && FullView.isOpen()") and pg.is_visible('#pvTaskDue'))
    ev("() => FullView.close()"); pg.wait_for_timeout(300); pg.tap('#menuToggle'); pg.wait_for_timeout(400)
    ok('and Menu brings the list back', pg.input_value('#search') == 'zinnia' and pg.locator('.sr-row').count() == 8)
    b.close()
print(errors or 'no console errors')
