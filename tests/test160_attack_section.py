"""An attack's own section in the leader's panel (his task "Attack news are their own section"; its mock's A, all of the
attack, on top). What an attack is asking, building, merging and reviewing sits under Attack, over Needs you, what asks
him first; the rest of the panel holds only what is his outside it. A press on its line folds it, and it says what waits."""
import datetime, json, sys
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until

errors = []
NOON = datetime.datetime.combine(datetime.date.today(), datetime.time(12))
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN = 'C:\\Work\\Garden planner'
BEDS, ICONS, REMIND, PLAN = 'Draw the beds on a grid', 'Add plant icons', 'Tune the watering reminders', 'Save a plan as a file'
M = 60_000
ASK = {'request': 'req-1', 'questions': [{'id': 'q1', 'header': 'Reminders', 'question': 'When?', 'multi': False, 'custom': True, 'options': [{'label': 'Morning', 'description': ''}, {'label': 'Evening', 'description': ''}]}]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}); ctx.clock.install(time=NOON)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-160')) { sessionStorage.setItem('nc-160', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page(); js = pg.evaluate
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    def load():
        pg.goto(FILE); pg.wait_for_function("() => typeof Chat !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(500)
    load()
    now = js('() => Date.now()'); gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    task = lambda name: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(name)})"
    js(f"""([url, plan]) => {{ const p = getProject('{gp}'), at = Date.now(); p.links.push({{ id: uid('l'), label: '', url, icon: 'folder', shortcut: true }});
      if (!p.todos.some(t => t.text === plan)) p.todos.push({{ ...p.todos.find(t => !t.done), id: uid('t'), text: plan }});
      const th = (id, title) => [{{ id, env: 'env-1', agent: 'Opus 5.6', effort: 'high', kind: 'build', title, at: at - 6e6, last: at - 18e5 }}];
      const T = n => p.todos.find(t => t.text === n);
      for (const [n, id] of [[{json.dumps(BEDS)}, 'mcp:beds'], [{json.dumps(ICONS)}, 'mcp:icons'], [{json.dumps(REMIND)}, 'mcp:ask'], [plan, 'mcp:plan']]) T(n).threads = th(id, n);
      p.attacks = [{{ id: 'amy1', at: at - 9e6, folder: url, tasks: [{json.dumps(BEDS)}, {json.dumps(ICONS)}, {json.dumps(REMIND)}].map((n, i) => ({{ id: T(n).id, key: 'k' + i, title: n, branch: 'attack/' + i, ra: '', ...(i === 1 ? {{ merged: at - 5 * 60e3, version: '1.0.1' }} : {{}}) }})) }}]; persistNow(); }}""", [GARDEN, PLAN])
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    def put(path, doc): js("([k, v]) => { if (k.includes('/')) window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) }); else window.__put(k, v); }", [path, doc])
    def thread(tid, title, status='completed', ago=1, **o): return {'id': tid, 'env': 'env-1', 'title': title, 'status': status, 'folder': GARDEN, 'model': 'claude-opus-5-6', 'updated': now - ago * M, 'created': now - 90 * M, 'background': 0, 'last': {'text': 'x', 'more': False, 'at': now - ago * M}, 'asks': [], 'approval': False, 'settled': False, **o}
    def session(sid, state, tid, name='', since=5, ago=1, **o):
        put(sid + '.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': sid, 'state': state, 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': name, 'ask': name, 'reply': '', 'entry': 't3-code', 'thread': tid, 'at': now - ago * M, 'since': now - since * M, 'started': now - 90 * M, **o})
    threads = [thread('mcp:beds', BEDS, 'running', 0), thread('mcp:icons', ICONS, ago=9), thread('mcp:ask', REMIND, 'waiting', 3, asks=[ASK]), thread('mcp:plan', PLAN, ago=6), thread('mcp:merge', 'Attack merge: Garden planner', ago=4)]
    def watch(): put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1', 'threads': threads, 'chats': 1, 'attacking': 1, 'attacks': [{'id': 'amy1', 'project': 'Garden planner', 'state': 'running', 'merge': {'thread': 'mcp:merge', 'state': 'idle'}, 'tasks': []}]}); js('() => T3.readWatch()'); pg.wait_for_timeout(120)
    settle = lambda: (js('() => ClaudeWork.pollNow()'), pg.wait_for_timeout(250))
    session('s-beds', 'working', 'mcp:beds', BEDS, 30, 0); session('s-icons', 'done', 'mcp:icons', ICONS, 20, 9); session('s-ask', 'waiting', 'mcp:ask', REMIND, 10, 3, wait='question'); session('s-plan', 'done', 'mcp:plan', PLAN, 20, 6)
    session('s-merge', 'done', 'mcp:merge', '', 12, 4, ask='# Attack merge: Garden planner'); session('s-read', 'done', 'mcp:read', '', 100, 80, ask='# Attack analysis: Garden planner')
    watch(); settle()
    put('inbox/2026-12-31-1.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': ICONS, 'thread': 'mcp:merge', 'summary': 'Merged.', 'changes': [{'do': 'done', 'task': ICONS}]})
    settle(); settle()
    rows = lambda: js(f"() => Chat._test.model('{gp}').rows.map(r => [r.key.slice(2), r.grp])")
    on = lambda: js(f"() => Chat._test.model('{gp}').on")
    heads = lambda: js("() => [...document.querySelectorAll('#pvLeader .ch-g')].map(g => [g.textContent.replace(/\\d.*/, ''), +g.querySelector('b').textContent])")
    tiles = lambda: js("() => [...document.querySelectorAll('#pvLeader .ch-tile-b')].map(b => b.dataset.k.slice(2))")
    enter = lambda: (js(f"() => FullView.open('{gp}')"), until(pg, "() => document.querySelectorAll('#pvLeader .ch-g').length > 1"), pg.wait_for_timeout(150))
    refresh = lambda: (js('() => Chat.refresh()'), pg.wait_for_timeout(100))
    enter()

    r = rows(); a = [k for k, g in r if g == 'atk']
    ok('all of the attack in its section: what asks first, then what is to tick, what is at work, and its own conversations', a[:3] == ['mcp:ask', 'mcp:icons', 'mcp:beds'] and len(a) == 5 and 'mcp:merge' in a, r)
    ok('what is outside the attack stays out of it', [x for x in r if x[1] != 'atk'] == [['mcp:plan', 'news']], r)
    ok('the section is on top, with its count', heads() == [['Attack', 5], ['News', 1]], heads())
    ok('the panel opens on what asks him', on() == 't:mcp:ask', on())
    names = js("() => [...document.querySelectorAll('#pvLeader .ch-tile-t')].map(e => e.textContent)")
    ok('a conversation of the attack the watcher lists no more goes by what it is, not by its first line', not any('#' in n for n in names), names)
    pg.locator('#pvLeader .ch').screenshot(path=str(SH / '1600-attack-section.png'))

    pg.click('#pvLeader .ch-g-b'); pg.wait_for_timeout(150)
    say = js("() => { const s = document.querySelector('#pvLeader .ch-g-say'); return s && s.textContent; }")
    ok('a press folds it: its rows go, and its line says how many ask and how many are to tick', tiles() == ['mcp:plan'] and [w for w in say.replace(',', '').split() if w.isdigit()] == ['1', '1'], [tiles(), say])
    ok('the conversation in view stays, and the focus on the line', on() == 't:mcp:ask' and js("() => document.activeElement.className") == 'ch-g-b' and js("() => document.activeElement.getAttribute('aria-expanded')") == 'false', on())
    ok('the rows left can still be reached with Tab', js("() => document.querySelector('#pvLeader .ch-tile-b').tabIndex") == 0)
    pg.locator('#pvLeader .ch').screenshot(path=str(SH / '1601-attack-folded.png'))
    js('() => FullView.close()'); pg.wait_for_timeout(200); js(f"() => Chat.release('{gp}')"); enter()      # its status card closed too
    ok('folded as he left it, the building opens on a row in view', tiles() == ['mcp:plan'] and on() == 't:mcp:plan', [tiles(), on()])
    ok('and it is kept in this browser', js("() => localStorage.getItem('nullovation-city:attackFold')") == '1')
    pg.locator('#pvLeader .ch-g-b').press('Enter'); pg.wait_for_timeout(150)
    ok('Enter opens it again', len(tiles()) == 6, tiles())

    js(f"() => {{ getProject('{gp}').attacks[0].tasks[0].let = Date.now(); }}"); refresh()
    ok('a task let go of is his own again', dict(rows())['mcp:beds'] == 'work', rows())
    js(f"() => {{ const a = getProject('{gp}').attacks[0]; delete a.tasks[0].let; a.end = {now} - 2 * {M}; }}"); refresh()
    d = dict(rows())
    ok('the attack over, what it left stays in the section', d['mcp:icons'] == d['mcp:ask'] == d['mcp:merge'] == 'atk', rows())
    ok('and a conversation gone on since is his own', d['mcp:beds'] == 'work', rows())
    js(f"() => {{ const p = getProject('{gp}'); p.attacks.push({{ id: 'amy2', at: Date.now(), folder: '', tasks: [{{ id: {task(PLAN)}.id, key: 'z', title: 'x', branch: 'attack/z', ra: '' }}] }}); }}"); refresh()
    ok('another attack joins the same section', dict(rows())['mcp:plan'] == 'atk' and [h[0] for h in heads()].count('Attack') == 1, [rows(), heads()])

    js(f"() => Chat.openFull(getProject('{gp}'))"); pg.set_viewport_size({'width': 600, 'height': 900}); pg.wait_for_timeout(300)
    n = js("() => { const l = document.querySelector('.ch-pop .ch-list, .ch-full .ch-list'), h = l.querySelector('.ch-g-b').getBoundingClientRect(); return [h.width > 0, h.height > 0, document.documentElement.scrollWidth - innerWidth]; }")
    ok('on a narrow panel its line is there to fold, first among the rows', n[:2] == [True, True] and n[2] <= 0, n)
    b.close()
ok('no console errors', not errors, errors)
