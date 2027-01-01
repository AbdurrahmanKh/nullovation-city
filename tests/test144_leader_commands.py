"""The leader's commands (his task "More Actions by the leader"; Leader Commands, Round 1).

One button, Commands, beside New talk in the leader's panel, inside a building and large, opens a list. Each line says
what it would do there now, and one that cannot run is greyed with why. Start an attack opens the Attack panel with the
building picked, or the attack that runs there; Archive done tasks puts all of them away with Undo; Start the next task
sends the next one Claude can do; Check what is done and Suggest new tasks are each a talk of their own, which stands in
the conversation as a command, its sign in a square. Under them a building has commands of its own (Your Own Commands,
Round 1): added, changed and deleted in a form in the list's place, sent at once as a new talk, kept with the building
and merged one by one. On a phone there is Archive done tasks alone. The Claude folder is held in memory."""
import json, re
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = []; window.__cmark = true;
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
GARDEN = 'C:\\Users\\me\\garden'

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def city(w=1440, h=1000, **kw):
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, **kw)
        ctx.add_init_script(TEST_CITY)
        ctx.add_init_script("try { if (!sessionStorage.getItem('nc-144')) { sessionStorage.setItem('nc-144', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
        ctx.add_init_script(FAKE); ctx.add_init_script(OPENED)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE)
        pg.wait_for_function("() => typeof Commands !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=60000, polling=200)
        pg.wait_for_timeout(700)
        pg.evaluate("() => News._test.typeMs(0)")
        return ctx, pg
    # the garden: two milestones, one with nothing left in it, and a task of every kind the next one has to step over
    SETUP = """() => { const p = DB.projects.find(p => p.name === 'Garden planner'), ms = (id, name) => ({ id, name, collapsed: false });
      p.milestones = [ms('m1', 'First release'), ms('m2', 'Launch'), ms('m3', 'Old work')]; p.pin = ''; p.notes = []; p.attacks = [];
      const t = (id, text, milestoneId, o = {}) => ({ id, text, description: '', done: false, doneAt: null, due: '', milestoneId, ...o }), day = 864e5, now = Date.now();
      p.todos = [t('d1', 'Pick a name', 'm1', { done: true, doneAt: now - day }), t('d2', 'Draw the logo', 'm1', { done: true, doneAt: now - 2 * day }), t('a1', 'Buy seeds', 'm1', { shift: 'errand' }),
        t('a2', 'Draw the beds on a grid', 'm1', { threads: [{ id: 'mcp:beds', env: 'env-1', agent: 'Opus 5.6', effort: 'high', kind: 'build', title: 'Draw the beds on a grid', at: now - day, last: now - day }] }),
        t('a3', 'Add plant icons', 'm1'), t('a4', 'Save a plan as a file', 'm2', { needRound: true }), t('a5', 'Print a plan', 'm2'), t('d3', 'Sketch it on paper', 'm3', { done: true, doneAt: now - 3 * day })];
      persistNow(); return p.id; }"""
    ctx, pg = city()
    js = pg.evaluate
    gp = js(SETUP)
    other = js("() => DB.projects.find(p => p.name !== 'Garden planner').id")
    P = f"getProject('{gp}')"
    lines = lambda sel='#pvLeader': js("""s => [...document.querySelectorAll(s + ' .ch-cmd-list .ch-cmd-row:not([id$=-add])')].map(b => [b.querySelector('b').textContent, b.querySelector('.ch-cmd-w > span').textContent, b.getAttribute('aria-disabled') === 'true'])""", sel)
    focus = lambda: js("() => document.activeElement && document.activeElement.id")
    toast = lambda: js("() => { const t = document.querySelector('#toast'); return t.classList.contains('show') ? t.textContent : ''; }")
    sends = lambda: js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/send-')).map(k => window.__subjson(k)).sort((a, b) => a.at - b.at)")
    def answer(doc, thread, **o):
        js("([k, v]) => window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) })", [f"t3/{doc['id']}.done.json", {'app': 'nullovation-city', 'id': doc['id'], 'ok': True, 'thread': thread, 'env': 'env-1', 'project': 'Garden planner', **o}])
    def open_cmds(size='mid'):
        if not js(f"() => !!document.querySelector('#chCmd-{size}[aria-expanded=true]')"): pg.click(f'#chCmd-{size}')
        pg.wait_for_timeout(120)

    # ---------- with nothing to run Claude through ----------
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    ok('Commands is by its leader\'s name on a building with nothing going on', js("() => !!document.querySelector('#pvLeader .ch.alone .ch-who-n #chCmd-mid')"))
    open_cmds()
    ls = lines()
    WAIT = 'Connect the Claude folder first'
    ok('with no Claude folder every line of Claude\'s is greyed and says why; archiving is not', ls == [['Start an attack', WAIT, True], ['Take it from here', WAIT, True], ['Start the next task', WAIT, True], ['Check what is done', WAIT, True], ['Suggest new tasks', WAIT, True], ['Archive done tasks', 'All 3 of them', False]], ls)
    ok('a command of his own can be written all the same', js("() => { const b = document.querySelector('#chCmd-mid-add'); return !!b && !b.hasAttribute('aria-disabled'); }"))
    pg.click('#chCmd-mid-check', force=True); pg.wait_for_timeout(150)
    ok('a greyed line does nothing', len(lines()) == 6 and not sends())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(120)
    ok('Esc closes the list, the focus back on Commands, the building still open', lines() == [] and focus() == 'chCmd-mid' and js("() => FullView.isOpen()"), focus())
    js("() => FullView.close()")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500); open_cmds()
    ok('with no folder link, it says T3 needs one', [l[1] for l in lines() if l[2]] == [SOME] * 5, lines())
    pg.keyboard.press('Escape'); js("() => FullView.close()")
    js(f"() => {{ const p = {P}; p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }}); const l = blankLeader({{ name: 'Rosa Field', role: 'Head Gardener', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id; persistNow(); }}")

    # ---------- the list ----------
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500); open_cmds()
    want = [['Start an attack', '5 open tasks', False], ['Take it from here', SOME, True], ['Start the next task', 'Add plant icons', False], ['Check what is done', 'Goes through the 5 open tasks', False], ['Suggest new tasks', 'As a wizard round', False], ['Archive done tasks', 'All 3 of them', False]]
    ok('each line says what it would do here now', lines() == want, lines())
    ok('the next task steps over an errand and one with a conversation of its own', js(f"() => Commands._test.next({P}).id") == 'a3')
    r = js("() => { const l = document.querySelector('#pvLeader .ch-cmd-list'), r = l.getBoundingClientRect(), hit = [...l.querySelectorAll('.ch-cmd-row')].every(b => { const q = b.getBoundingClientRect(), e = document.elementFromPoint(q.left + 60, q.top + q.height / 2); return b.contains(e); }); return { hit, foot: r.bottom <= innerHeight, wide: r.width, over: [...l.querySelectorAll('b')].every(b => b.scrollWidth <= b.clientWidth + 1) }; }")
    ok('the list is whole, over what is under the short panel', r['hit'] and r['foot'] and r['over'], r)
    pg.screenshot(path=str(SH / '1440-commands-quiet.png'), clip={'x': 300, 'y': 0, 'width': 1100, 'height': 1000})
    seen = [focus()]
    for _ in range(5): pg.keyboard.press('ArrowDown'); seen.append(focus())
    ok('the arrow keys go through it, round at the end or staying there', [s.split('-')[-1] for s in seen[:6]] == ['attack', 'take', 'next', 'check', 'suggest', 'archive'], seen)
    pg.mouse.click(1420, 980); pg.wait_for_timeout(150)
    ok('a click elsewhere closes it', lines() == [])
    nx = lambda: js(f"() => (Commands._test.next({P}) || {{}}).id || ''")
    js(f"() => {{ {P}.pin = 'a5'; }}")
    ok('a pinned task comes first', nx() == 'a5', nx())
    js(f"() => {{ const p = {P}; p.pin = ''; p.todos.find(t => t.id === 'a5').due = ymd(Date.now()); }}")
    ok('then one due soon', nx() == 'a5', nx())
    js(f"() => {{ const p = {P}; p.todos.find(t => t.id === 'a5').due = ''; p.todos.find(t => t.id === 'a3').round = makeRound(readWizardFile({{ config: {{ title: 'Icons, Round 1' }}, questions: [{{ id: 'A1', section: 'Icons', title: 'Size', question: 'Which size?', options: [{{ label: '16' }}, {{ label: '32' }}] }}] }}), 'icons-round1.json'); }}")
    has = js(f"() => !!{P}.todos.find(t => t.id === 'a3').round")
    ok('one whose round waits for his answers is stepped over', has and nx() == 'a4', (has, nx()))
    js(f"() => {{ {P}.todos.find(t => t.id === 'a3').round.marked = true; {P}.todos.find(t => t.id === 'a3').round.went = true; }}")
    ok('and is next once the round is closed', nx() == 'a3', nx())
    js(f"() => {{ delete {P}.todos.find(t => t.id === 'a3').round; }}")

    # ---------- Archive done tasks ----------
    open_cmds(); pg.click('#chCmd-mid-archive'); pg.wait_for_timeout(300)
    st = js(f"() => {{ const p = {P}; return [p.todos.filter(t => t.archived).map(t => t.id), liveMilestones(p).map(m => m.name)]; }}")
    ok('it archives every done task at once, a milestone with nothing else going too', st == [['d1', 'd2', 'd3'], ['First release', 'Launch']], st)
    ok('its leader says so, with Undo, and the focus stays on Commands', 'Rosa Field' in toast() and 'Undo' in toast() and focus() == 'chCmd-mid', (toast(), focus()))
    open_cmds()
    ok('then there is none to archive', lines()[5] == ['Archive done tasks', SOME, True], lines())
    pg.keyboard.press('Escape')
    js("() => [...document.querySelectorAll('#toast button')].find(b => b.textContent === 'Undo').click()"); pg.wait_for_timeout(200)
    ok('Undo puts them all back', js(f"() => {P}.todos.filter(t => t.archived).length") == 0 and js("() => document.querySelectorAll('#pv .task.done').length") == 3)
    js(f"() => FullView.openTask('{gp}', 'd1')"); pg.wait_for_timeout(400); open_cmds(); pg.click('#chCmd-mid-archive'); pg.wait_for_timeout(300)
    ok('a done task open beside the view closes as it goes', js("() => !document.querySelector('.pv-side')") and js(f"() => {P}.todos.filter(t => t.archived).length") == 3)
    js(f"() => {{ {P}.todos.forEach(t => {{ delete t.archived; delete t.archivedAt; }}); FullView.render(); }}")

    # ---------- Start the next task ----------
    open_cmds(); pg.click('#chCmd-mid-next'); until(pg, lambda: len(sends()) == 1, 20000)
    doc = (sends() or [{}])[0]
    ok('it sends the task as Build it does, in the building\'s folder', doc.get('title') == 'Add plant icons' and doc.get('message') == js(f"() => taskForClaude({P}, {P}.todos.find(t => t.id === 'a3'), Date.now(), {{ kind: 't3' }})") and doc.get('folder') == GARDEN, doc)
    ok('while T3 starts it the next one is offered, not the same again', nx() == 'a4', nx())
    answer(doc, 'mcp:icons')
    on = lambda: js(f"() => Chat._test.model('{gp}')")
    until(pg, lambda: on()['on'] == 't:mcp:icons', 20000)
    ok('once T3 has it, its conversation opens in the panel and the task keeps it', on()['on'] == 't:mcp:icons' and js(f"() => T3.latest({P}.todos.find(t => t.id === 'a3')).id") == 'mcp:icons' and [(r['name'], r['state']) for r in on()['rows']] == [('Add plant icons', 'Working, just now')], (on(), js(f"() => {P}.todos.find(t => t.id === 'a3').threads")))
    side = js("() => { const a = document.querySelector('#chNew-mid'), b = document.querySelector('#chCmd-mid'), r = x => x.getBoundingClientRect(); return a && b ? [Math.abs(r(a).top - r(b).top) < 2, r(b).left > r(a).right, r(b).right <= r(document.querySelector('#pvLeader .ch-side')).right] : null; }")
    ok('with a conversation going, New talk and Commands are side by side under the leader', side == [True, True, True], side)
    open_cmds()
    pg.screenshot(path=str(SH / '1441-commands-side.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    pg.click('#chCmd-mid-next'); until(pg, lambda: len(sends()) == 2, 20000)
    doc = sends()[-1]
    ok('a task that needs a round is thought through first', js('() => ROUND_LINE') in doc.get('message', '') and doc.get('title') == 'Think: Save a plan as a file', doc.get('title'))
    answer(doc, 'mcp:save'); until(pg, lambda: on()['on'] == 't:mcp:save', 20000)

    # ---------- Check what is done, and Suggest new tasks ----------
    # each command in the conversation: its name, its sign, its mark, whether it is open
    ran = lambda sel='#pvLeader': js("""s => { const sign = h => Object.keys(ICONS).find(n => { const d = document.createElement('div'); d.innerHTML = iconSvg(n, 20); return d.innerHTML === h; }) || '';
      return [...document.querySelectorAll(s + ' .ch-ran')].map(r => [r.querySelector('b').textContent, sign(r.querySelector('.ch-ran-ic').innerHTML), (r.querySelector('.ch-mark') || { classList: [] }).classList[1] || '', r.classList.contains('on')]); }""", sel)
    open_cmds(); pg.click('#chCmd-mid-check'); until(pg, lambda: len(sends()) == 3, 20000)
    doc = sends()[-1]; msg = doc.get('message', '')
    ok('Check what is done goes as a talk of its own, by its name', doc.get('title') == 'Check what is done' and msg.startswith('Project: Garden planner\nLeader: Rosa Field, Head Gardener\n') and 'thread' not in doc, doc)
    ok('it lists every open task by milestone, an errand said to be left, no done one', '## Open tasks (5)' in msg and re.search(r'### Launch\n- Save a plan as a file \[id \S+\]\n- Print a plan \[id \S+\]', msg) and 'Pick a name' not in msg, msg)
    named = js(f"() => openTasks({P}).map(t => '- ' + t.text + ' [id ' + t.id + ']')")
    ok('each line carries its task\'s id, which the ticks are asked to name it by', all(x in msg for x in named) and 'taskId' in msg, (named, msg))
    ok('and only looks, asking for the ticks', 'change nothing' in msg and '`done` change' in msg)
    m = on()
    ok('its conversation is open at once, the box ready', [r['name'] for r in m['rows'] if r['key'] == m['on']] == ['“Check what is done”'] and focus() == 'chText-mid' and ran() == [['Check what is done', 'tick', 'clock', False]], (m, focus(), ran()))
    answer(doc, 'mcp:check'); until(pg, lambda: on()['on'] == 't:mcp:check', 20000)
    fold = js("t => (Chat._test.foldOf({ text: t, by: 'sent', from: '' }) || {}).words", msg)
    ok('what Claude got folds to a line', fold == 'You pressed Check what is done', fold)
    js("""([msg, at]) => { const k = 't3/chats/mcp_check.json'; window.__sub.set(k, { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-chat', version: 1, at, id: 'mcp:check', env: 'env-1', title: 'Check what is done', folder: '', status: 'completed', updated: at, turn: 0,
        items: [{ n: 0, by: 'sent', at, run: 1, text: msg, m: 'm0', read: true }, { n: 2, by: 'claude', at: at + 1, run: 1, text: 'One is done.' }], queued: [] }), t: at }); }""", [msg, js('() => Date.now()')])
    js("""() => { const now = Date.now(); window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', version: 1, at: now, running: true, t3: '0.1.18', chats: 1, threads: [{ id: 'mcp:check', env: 'env-1', title: 'Check what is done', status: 'completed', folder: '', updated: now, created: now, last: { text: 'One is done.', more: false, at: now }, asks: [], approval: false }] }), t: now }); return T3.readWatch(); }""")
    until(pg, lambda: ran() == [['Check what is done', 'tick', 'two', False]], 20000)
    ok('in the conversation it is a command with its sign, his own copy of it gone once T3 has it', ran() == [['Check what is done', 'tick', 'two', False]] and len(js("() => [...document.querySelectorAll('#pvLeader .ch-row.mine')].map(x => 1)")) == 1 and not js("() => document.querySelector('#pvLeader .ch-fold')"), ran())
    pg.click('#pvLeader .ch-ran-h'); pg.wait_for_timeout(150)
    bd = js("() => document.querySelector('#pvLeader .ch-ran-body').textContent")
    ok('a click opens it to what Claude got, without the names over it', ran()[0][3] and 'Print a plan' in bd and 'Rosa Field' not in bd and '# Command' not in bd, bd[:200])
    pg.screenshot(path=str(SH / '1444-command-open.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    pg.click('#pvLeader .ch-ran-h'); pg.wait_for_timeout(150)
    ok('and a second click closes it', ran() == [['Check what is done', 'tick', 'two', False]], ran())
    tk = js(f"() => Commands.readBack({P}, '# Take it from here: Garden planner\\nProject: Garden planner\\nLeader: Rosa Field, Head Gardener\\n\\nYou lead this building.')")
    ok('the one-click attack stands as one too; his own words and a task\'s copy do not', tk == {'name': 'Take it from here', 'icon': 'leader', 'words': 'You lead this building.', 'plain': False} and js(f"() => [Commands.readBack({P}, 'Check what is done'), Commands.readBack({P}, '# Task: Print a plan')]") == [None, None], tk)
    open_cmds(); pg.click('#chCmd-mid-suggest'); until(pg, lambda: len(sends()) == 4, 20000)
    doc = sends()[-1]; msg = doc.get('message', '')
    ok('Suggest new tasks asks for a wizard round, on a task it adds for it', doc.get('title') == 'Suggest new tasks', msg)
    ok('it asks Add, Idea or No for each, and an idea becomes a note with the idea bulb', all(w in msg for w in ('Add, Idea or No', 'add-note', '"icon": "bulb"')) and 'Later' not in msg, msg)
    js("([k, v]) => window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) })", [f"t3/{doc['id']}.done.json", {'app': 'nullovation-city', 'id': doc['id'], 'ok': False, 'error': 'T3 said no.'}])
    until(pg, "() => !!document.querySelector('#pvLeader .ch-again')", 20000)
    pg.click('#pvLeader .ch-again'); until(pg, lambda: len(sends()) == 5, 20000)
    ok('one T3 did not take waits with Send it, which sends all of it again', len(sends()) == 5 and sends()[-1].get('message') == msg, len(sends()))

    # ---------- commands of his own ----------
    own = lambda: js(f"() => ({P}.commands || []).map(c => [c.name, c.text, c.icon])")
    F = '#chCmd-mid'
    form = lambda: js("() => { const f = document.querySelector('#pvLeader .ch-own'); return f && [f.querySelector('input').value, f.querySelector('textarea').value, f.querySelector('[aria-pressed=true]').dataset.sign, !f.querySelector('#chCmd-mid-save').disabled, !!f.querySelector('#chCmd-mid-delete')]; }")
    at0 = js(f"() => {P}.updatedAt")
    open_cmds(); pg.click(F + '-add'); pg.wait_for_timeout(150)
    ok('Add a command turns the list into a form, empty, the name ready', form() == ['', '', 'chat', False, False] and focus() == 'chCmd-mid-name' and lines() == [], (form(), focus()))
    pg.keyboard.type('Get me the skill'); pg.keyboard.press('Enter')
    ok('Enter in the name goes on to the words; it cannot be saved without them', focus() == 'chCmd-mid-text' and not form()[3], form())
    pg.keyboard.type('Give me the newest skill file.\nSay which version it is.')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(120)
    ok('Esc closes it and keeps the building open', form() is None and js("() => FullView.isOpen()") and focus() == 'chCmd-mid' and own() == [], focus())
    open_cmds()
    ok('what was half written is still there', form() == ['Get me the skill', 'Give me the newest skill file.\nSay which version it is.', 'chat', True, False], form())
    pg.click(F + '-back'); pg.wait_for_timeout(120)
    ok('the arrow goes back to the list, keeping it too', len(lines()) == 6 and focus() == 'chCmd-mid-add', focus())
    pg.click(F + '-add'); pg.click('#pvLeader .ch-own-sign[data-sign=disk]'); pg.evaluate("() => FullView.render()"); pg.wait_for_timeout(200)
    ok('a sign is picked, and the page drawn again leaves the form as it is', form()[2:] == ['disk', True, False], form())
    pg.screenshot(path=str(SH / '1445-own-form.png'), clip={'x': 300, 'y': 0, 'width': 1100, 'height': 1000})
    pg.click(F + '-save'); pg.wait_for_timeout(200)
    cid = js(f"() => {P}.commands[0].id")
    ok('Save puts it under the city\'s, the focus on it, and counts as no work', own() == [['Get me the skill', 'Give me the newest skill file.\nSay which version it is.', 'disk']] and lines()[6] == ['Get me the skill', 'Give me the newest skill file. Say which version it is.', False] and focus() == 'chCmd-mid-own-' + cid and js(f"() => {P}.updatedAt") == at0, (own(), lines(), focus()))
    pg.click(F + '-add'); pg.fill(F + '-name', 'List the updates'); pg.fill(F + '-text', 'One row each.'); pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(200)
    ok('Ctrl+Enter saves too, and they stand as they were added', [l[0] for l in lines()[6:]] == ['Get me the skill', 'List the updates'], lines())
    pg.hover(F + '-own-' + cid); pg.wait_for_timeout(120)
    pg.screenshot(path=str(SH / '1446-own-list.png'), clip={'x': 300, 'y': 0, 'width': 1100, 'height': 1000})
    ok('the other building has none of them', js(f"() => getProject('{other}').commands") is None)

    n = len(sends())
    pg.click(F + '-pen-' + cid); pg.wait_for_timeout(120)
    ok('the pencil opens it filled in, with its bin, and sends nothing', form() == ['Get me the skill', 'Give me the newest skill file.\nSay which version it is.', 'disk', True, True] and len(sends()) == n, form())
    pg.fill(F + '-name', 'Something else'); pg.click(F + '-cancel'); pg.wait_for_timeout(120)
    ok('Cancel leaves it as it was', own()[0][0] == 'Get me the skill' and focus() == 'chCmd-mid-own-' + cid, (own(), focus()))
    pg.click(F + '-pen-' + cid)
    ok('and what was written is gone', form()[0] == 'Get me the skill', form())
    pg.fill(F + '-text', 'Give me the newest skill file.'); pg.click(F + '-save'); pg.wait_for_timeout(150)
    ok('Save changes it in its place', own() == [['Get me the skill', 'Give me the newest skill file.', 'disk'], ['List the updates', 'One row each.', 'chat']], own())
    pg.click(F + '-pen-' + cid); pg.click(F + '-delete'); pg.wait_for_timeout(200)
    ok('the bin deletes it, with Undo', [c[0] for c in own()] == ['List the updates'] and 'Get me the skill' in toast() and 'Undo' in toast(), (own(), toast()))
    js("() => [...document.querySelectorAll('#toast button')].find(b => b.textContent === 'Undo').click()"); pg.wait_for_timeout(200)
    ok('Undo puts it back in its place', [c[0] for c in own()] == ['Get me the skill', 'List the updates'], own())

    open_cmds(); pg.click(F + '-own-' + cid); until(pg, lambda: len(sends()) == n + 1, 20000)
    doc = sends()[-1]
    ok('a press sends it at once as a new talk, by its name, the building and its leader over it', doc.get('title') == 'Get me the skill' and doc.get('message') == 'Project: Garden planner\nLeader: Rosa Field, Head Gardener\n\n# Command: Get me the skill\n\nGive me the newest skill file.' and 'thread' not in doc and doc.get('folder') == GARDEN, doc)
    ok('it stands in its own conversation with its sign, the box ready', ran() == [['Get me the skill', 'disk', 'clock', False]] and focus() == 'chText-mid', (ran(), focus()))
    pg.click('#pvLeader .ch-ran-h'); pg.wait_for_timeout(150)
    ok('opened, it shows his own words', js("() => document.querySelector('#pvLeader .ch-ran-body').textContent") == 'Give me the newest skill file.')
    pg.screenshot(path=str(SH / '1447-own-sent.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    card = js(f"""() => {{ const e = Chat.lastEl({{ pid: '{gp}', key: 'x', th: null, doc: null, talk0: {{ id: JSON.parse(localStorage.getItem('nullovation-city:chatSent')).pop().id }}, pages: [] }}, 'card'); e.id = 'tryCard'; Object.assign(e.style, {{ position: 'fixed', left: '20px', top: '20px', width: '320px', zIndex: 999, background: '#1D182C', padding: '12px' }}); document.body.append(e);
      const r = [e.querySelector('.ch-ran b').textContent, !!e.querySelector('.ch-ran button'), e.scrollWidth <= e.clientWidth]; return r; }}""")
    ok('on the map\'s card it is a command too, one that does not open', card == ['Get me the skill', False, True], card)
    pg.screenshot(path=str(SH / '1448-own-card.png'), clip={'x': 0, 'y': 0, 'width': 380, 'height': 120}); js("() => document.querySelector('#tryCard').remove()")
    js("([k, v]) => window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) })", [f"t3/{doc['id']}.done.json", {'app': 'nullovation-city', 'id': doc['id'], 'ok': False, 'error': 'T3 said no.'}])
    until(pg, "() => !!document.querySelector('#pvLeader .ch-ran .ch-forget')", 20000)
    ok('one T3 did not take says so on it', ran()[0][2] == 'bad', ran())
    pg.click('#pvLeader .ch-ran .ch-forget'); pg.wait_for_timeout(200)
    ok('and can be taken back', ran() == [] or ran()[0][0] != 'Get me the skill', ran())

    r = js(f"""() => {{ const q = structuredClone({P}), bad = [{{ id: 'x1', name: ' ', text: 'a' }}, {{ id: 'x2', name: 'No words' }}, null, {{ id: q.commands[0].id, name: 'Same  id', text: 'b', icon: 'nope' }}];
      q.commands = [...q.commands, ...bad]; const back = readCommands(q).commands; return [back.map(c => [c.name, c.icon]), new Set(back.map(c => c.id)).size, readCommands({{}}), readCommands({{ commands: [] }})]; }}""")
    ok('read from a file it keeps what is whole: no name or no words, and it goes', r == [[['Get me the skill', 'disk'], ['List the updates', 'chat'], ['Same id', 'chat']], 3, {}, {}], r)
    r = js(f"""() => {{ const base = Sync._test.sharedOf(), id = '{gp}', a = structuredClone(base), z = structuredClone(base), none = structuredClone(base), c = base.projects[id].commands;
      a.projects[id].commands.push({{ id: 'cA', name: 'Here', text: 'a', icon: 'star' }}); a.projects[id].commands[0].icon = 'flag'; z.projects[id].commands.push({{ id: 'cZ', name: 'There', text: 'z', icon: 'web' }}); z.projects[id].commands.splice(1, 1); none.projects[id].commands = undefined; delete none.projects[id].commands;
      const m = Sync._test.merge(base, a, z, true).projects[id].commands.map(x => [x.name, x.icon]).sort(), gone = Sync._test.merge(base, base, none, true).projects[id]; return [m, 'commands' in gone]; }}""")
    ok('two cities merge them one by one, and with none left the field goes', r == [[['Get me the skill', 'flag'], ['Here', 'star'], ['There', 'web']], False], r)

    # ---------- the attack, and the large view ----------
    js(f"() => {{ FullView.close(); Chat.openFull({P}); }}"); pg.wait_for_timeout(400); open_cmds('full')
    ok('the large view has the same list', [l[0] for l in lines('.ch-pop')] == [w[0] for w in want] + ['Get me the skill', 'List the updates'], lines('.ch-pop'))
    pg.screenshot(path=str(SH / '1442-commands-large.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(120)
    ok('Esc closes the list and leaves the large view', lines('.ch-pop') == [] and js("() => Chat.isFull()"))
    open_cmds('full'); pg.click('#chCmd-full-attack'); pg.wait_for_timeout(400)
    ok('Start an attack opens the Attack panel with this building picked, the large view closed', js("() => Attack.isOpen() && !Chat.isFull()") and js("() => Attack.building()") == gp)
    js("() => Attack.close()")
    js(f"() => {{ const p = {P}, now = Date.now(); p.attacks = [{{ id: 'atk1', at: now, end: 0, folder: {json.dumps(GARDEN)}, pushed: false, tasks: [{{ id: 'a3', key: 'k3', title: 'Add plant icons', branch: 'attack/x', ra: '', merged: now, version: '1.0.1' }}, {{ id: 'a4', key: 'k4', title: 'Save a plan as a file', branch: 'attack/y', ra: '', merged: 0, version: '' }}, {{ id: 'a5', key: 'k5', title: 'Print a plan', branch: 'attack/z', ra: '', merged: 0, version: '', let: now }}] }}]; FullView.open('{gp}'); }}")
    pg.wait_for_timeout(500); open_cmds()
    ok('while an attack runs here the line opens it, one let go of not counted', lines()[0] == [SOME, '1 of 2 merged', False], lines())
    ok('and a task of it is not offered as the next, one let go of is', lines()[2][1] == 'Print a plan', lines())
    pg.click('#chCmd-mid-attack'); pg.wait_for_timeout(400)
    ok('it opens the attack', js("() => Attack.isOpen()") and js("() => Attack.building()") == gp)
    js("() => Attack.close()")

    # ---------- a building with no leader, and one with nothing open ----------
    js(f"() => {{ getProject('{other}').links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN + '2')}, icon: 'folder', shortcut: true }}); getProject('{other}').todos = []; FullView.open('{other}'); }}"); pg.wait_for_timeout(500); open_cmds()
    ls = lines()
    ok('a building with no leader has the button too; with nothing open its lines say so', [l[1:] for l in ls] == [[SOME, True]] * 4 + [['As a wizard round', False], [SOME, True]], ls)
    pg.keyboard.press('Escape')
    js("() => { T3.setTiles('claude'); FullView.render(); }"); pg.wait_for_timeout(300); open_cmds()
    ok('with T3 kept out of the city, Archive done tasks is alone', [l[0] for l in lines()] == ['Archive done tasks'], lines())
    ctx.close()

    # ---------- a phone ----------
    ctx, pg = city(390, 844, has_touch=True, is_mobile=True)
    js = pg.evaluate; gp = js(SETUP)
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    pg.tap('#chCmd-mid'); pg.wait_for_timeout(200)
    r = js("() => { const l = document.querySelector('#pvLeader .ch-cmd-list'); const q = l && l.getBoundingClientRect(); return l && [l.textContent, q.left >= 0, q.right <= innerWidth]; }")
    ok('on a phone the list has Archive done tasks alone, on the screen', r == ['Archive done tasksAll 3 of them', True, True], r)
    pg.screenshot(path=str(SH / '1443-commands-phone.png'))
    pg.tap('#chCmd-mid-archive'); pg.wait_for_timeout(300)
    ok('and it archives them', js("() => DB.projects.find(p => p.name === 'Garden planner').todos.filter(t => t.archived).length") == 3)
    ctx.close(); b.close()

ok('no console errors', not errors, errors[:5])
