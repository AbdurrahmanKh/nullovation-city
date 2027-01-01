"""Pass 108: a running attack moved along from inside the city (1.0.20, his task "Move a running attack along from inside
the city"; Moving an Attack Along, Round 1). What a task needs shows on its own row (row 1, his note: "what I want is to
show the things needed on the tasks themselves"): where it stands is a tile that opens its conversation, with how many
questions wait there (rows 3 and 8: "a tile with states"), what waits for you first (Attack UX: Intention, Round 1, A2); Carry on on one that stopped, with why (row 5); Merge it now
on a merge that got stuck (row 6: "in place with a button to kick it off"), both written as t3/go-<id>.json, which names
only the attack and the task; out of usage says when it is back in place of an error (row 7). Done on a
round with questions open lists what Claude would take first (row 2 and G1), the building's leader asking whether that is
ok, and what is left goes as Claude recommends; a round leaves by itself once Claude works with your answers. A
milestone's box picks all its tasks (row 9). And no "null" under Talk. Played with the Claude folder held in memory and
the watcher's file written by hand; what the watcher does with an ask is test98's."""
import json, re
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, SHOTS, TEST_CITY, open_settings, close_settings, until, large, ready, panel, panel_row

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

FAKE = """
window.__sub = new Map(); window.__dirs = new Set(); window.__ct = 1;
const fail = n => { const e = new Error(n); e.name = n; throw e; };
const subfile = path => ({ kind: 'file', name: path.split('/').pop(),
  getFile: async () => { const f = window.__sub.get(path); if (!f) fail('NotFoundError'); return new File([f.text], path.split('/').pop(), { lastModified: f.t }); },
  createWritable: async () => { let buf = ''; return { write: async d => { buf += d; }, close: async () => { window.__sub.set(path, { text: buf, t: Date.now() + (window.__ct++) }); } }; } });
const subdirOf = (path, o) => { if (!(o && o.create) && !window.__dirs.has(path) && ![...window.__sub.keys()].some(k => k.startsWith(path + '/'))) fail('NotFoundError');
  window.__dirs.add(path); return subdir(path); };
const subdir = prefix => ({ kind: 'directory', name: prefix.split('/').pop(),
  getDirectoryHandle: async (n, o) => subdirOf(prefix + '/' + n, o),
  getFileHandle: async (n, o) => { const path = prefix + '/' + n; if (!window.__sub.has(path) && !(o && o.create)) fail('NotFoundError'); return subfile(path); },
  removeEntry: async n => { if (!window.__sub.has(prefix + '/' + n)) fail('NotFoundError'); window.__sub.delete(prefix + '/' + n); },
  entries: async function* () { const ds = new Set();
    for (const k of [...window.__sub.keys()]) { if (!k.startsWith(prefix + '/')) continue; const rest = k.slice(prefix.length + 1);
      if (rest.includes('/')) { const d = rest.split('/')[0]; if (!ds.has(d)) { ds.add(d); yield [d, subdir(prefix + '/' + d)]; } } else yield [rest, subfile(k)]; } } });
window.__subput = (path, d) => window.__sub.set(path, { text: JSON.stringify(d), t: Date.now() + (window.__ct++) });
window.__cdir = { kind: 'directory', name: 'Claude', queryPermission: async () => 'granted', requestPermission: async () => 'granted',
  getDirectoryHandle: async (n, o) => subdirOf(n, o),
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }]; } };
window.showDirectoryPicker = async () => window.__cdir;
window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web\\+dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
"""
FOLDER = 'C:\\Users\\me\\garden'
ROUND = {'config': {'title': 'Plan File, Round 1', 'tagline': 'x', 'needs_wizard': '0.4.0'}, 'questions': [
    {'id': 'A1', 'section': 'A', 'title': 'File format', 'question': 'Which format?', 'options': ['JSON', 'CSV'], 'recommend': 'JSON',
     'followups': [{'id': 'A1a', 'when': ['JSON'], 'title': 'How it is written', 'question': 'Pretty or small?', 'options': ['Pretty', 'Small'], 'recommend': 'Pretty'},
                   {'id': 'A1b', 'when': ['CSV'], 'title': 'The separator', 'question': 'Which one?', 'options': [',', ';'], 'recommend': ','}]},
    {'id': 'A2', 'section': 'A', 'title': 'What goes in', 'question': 'What goes in it?', 'type': 'batch', 'options': ['Yes', 'No'],
     'items': [{'id': 'beds', 'label': 'Beds', 'recommend': 'Yes'}, {'id': 'plants', 'label': 'Plants', 'recommend': 'Yes'}, {'id': 'notes', 'label': 'Notes', 'recommend': 'No'}]},
    {'id': 'A3', 'section': 'A', 'title': 'Largest file', 'question': 'How large at most?', 'type': 'number', 'min': 1, 'max': 50, 'unit': 'MB', 'recommend': 5},
    {'id': 'A4', 'section': 'A', 'title': 'The file name', 'question': 'What is it called?', 'options': ['plan', 'garden']}]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t108')) { sessionStorage.setItem('nc-t108', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T1, T2, T3t, T4, T5 = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app'
    task = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)})"
    tid = lambda text: ev(f"() => {task(text)}.id")
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    toast = lambda: ev("() => document.querySelector('#toast').textContent.replace(/\\s+/g, ' ')")
    opened = lambda: ev("() => window.__opened.slice(-1)[0]")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    line = lambda: text('#atkLeadLine')
    def answers(s, **extra):                                # the helper's answer to a send
        ev("([id, d]) => { window.__sub.delete('t3/send-' + id + '.json'); window.__subput('t3/' + id + '.done.json', { app: 'nullovation-city', kind: 't3-sent', version: 1, id, ...d }); }", [s['id'], extra])
        pg.wait_for_timeout(1400)
    def watch(attacks=None, threads=None, **kw):
        pg.mouse.move(5, 5)                                   # no row moves while the pointer is on the list
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.17', 'threads': threads or [], 'attacking': 1, 'going': 1,
             'attacks': attacks or [], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw}
        ev("(d) => window.__subput('t3/watch.json', d)", d)
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)

    # ---------- no null in the leader's panel ----------
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    ok('the leader\'s panel, with New talk and no word "null" (under every building until 1.0.19)', 'New talk' in text('#pvLeader') and 'null' not in text('#pvLeader'), text('#pvLeader'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500)
    close_settings(pg)
    watch()

    # ---------- picking a whole milestone (row 9) ----------
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(250)
    box = '[data-key="a-m_first"]'
    cb = lambda: ev(f"() => {{ const c = document.querySelector('{box}'); return {{ on: c.checked, some: c.indeterminate, off: c.disabled, title: c.title, name: c.getAttribute('aria-label') }}; }}")
    ok('each milestone has a box before its name', len(texts('.atk-ms-row')) == 2 and cb() == {'on': False, 'some': False, 'off': False, 'title': 'Pick all 4', 'name': SOME}, cb())
    x = ev("""() => { const l = s => document.querySelector(s).getBoundingClientRect().left; return [l('.atk-ms-row .cb'), l('.atk-task .cb')]; }""")
    ok(f'in line with the boxes of its tasks ({x})', abs(x[0] - x[1]) < 1.5, x)
    pg.click(box); pg.wait_for_timeout(120)
    ok('one click picks every task of it, and folds nothing', cb()['on'] and len(texts('.atk-task.on')) == 4, (text('#atkGo'), cb()))
    ok('the focus stays on the box', ev(f"() => document.activeElement === document.querySelector('{box}')"))
    pg.click(f'[data-key="c-{tid(T3t)}"]'); pg.wait_for_timeout(120)
    ok('then you take out the one you don\'t want: the box is half filled', cb()['some'] and not cb()['on'], cb())
    pg.click(box); pg.wait_for_timeout(100); pg.click(box); pg.wait_for_timeout(120)
    ok('all in again, and once more all out', text('#atkGo') == 'Attack' and not cb()['on'] and not cb()['some'], (text('#atkGo'), cb()))
    ev(f"() => {{ {task(T4)}.shift = 'errand'; changed(getProject('{gp}'), {{ touch: false }}); Attack.refresh(); }}"); pg.click(box); pg.wait_for_timeout(120)
    ok('an errand stays out of it', cb()['on'] and not ev(f"() => document.querySelector('[data-key=\"c-{tid(T4)}\"]').checked"), text('#atkGo'))
    ev(f"() => {{ const p = getProject('{gp}'); delete {task(T4)}.shift; {task(T5)}.shift = 'errand'; changed(p, {{ touch: false }}); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(120)
    got = ev("() => { const c = document.querySelector('[data-key=\"a-m_launch\"]'); return [c.disabled, c.title]; }")
    ok(f'a milestone with only errands has nothing to pick ({got})', got[0] is True and 'Only errands' in got[1], got)
    ev(f"""() => {{ const p = getProject('{gp}'); delete {task(T5)}.shift; for (let i = 0; i < 19; i++) p.todos.push(blankTodo ? {{ ...blankTodo('More ' + i), milestoneId: 'm_launch' }} : null); changed(p, {{ touch: false }}); Attack.refresh(); }}""") if ev("() => typeof blankTodo === 'function'") else ev(
        f"""() => {{ const p = getProject('{gp}'), t = {task(T5)}; delete t.shift; for (let i = 0; i < 19; i++) p.todos.push({{ ...JSON.parse(JSON.stringify(t)), id: 'tmore' + i, text: 'More ' + i }}); changed(p, {{ touch: false }}); Attack.refresh(); }}""")
    pg.click('[data-key="a-m_first"]'); pg.click('[data-key="a-m_launch"]'); pg.wait_for_timeout(150)
    ok('past the 20 an attack starts at once, Attack waits and says how many to take out', ev("() => document.querySelector('#atkGo').getAttribute('aria-disabled')") == 'true', (text('#atkGo'), text('#atkWhy')))
    pg.screenshot(path=str(SHOTS / 'test108_pick.png'))
    ev(f"() => {{ const p = getProject('{gp}'); p.todos = p.todos.filter(t => !/^More /.test(t.text)); changed(p, {{ touch: false }}); Attack._test.pick('{gp}', []); }}")

    # ---------- an attack on all five, each waiting in its own way ----------
    keys = {T1: 'k1', T2: 'k2', T3t: 'k3', T4: 'k4', T5: 'k5'}
    ev(f"""(ks) => {{ const p = getProject('{gp}'), now = Date.now(); p.attacks = [{{ id: 'aX', at: now - 38 * 60000, folder: {json.dumps(FOLDER)},
      tasks: Object.entries(ks).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '' }})) }}];
      for (const [t, k] of Object.entries(ks)) p.todos.find(x => x.text === t).threads = [{{ id: 'mcp:th-' + k, env: 'env-1', agent: 'Opus 5.6', kind: 'build', title: t, at: now, last: now }}];
      changed(p, {{ touch: false }}); }}""", keys)
    started = ev(f"() => getProject('{gp}').attacks[0].at")
    def view(states, line=(), state='running', merge=None, finish=None, extra=None, **more):
        ts = []
        for t, k in keys.items():
            x = {'key': k, 'title': t, 'branch': 'attack/x-' + k, 'kind': 'think' if t == T2 else 'build', 'thread': 'mcp:th-' + k, 'state': states.get(k, 'working')}
            x.update((extra or {}).get(k, {})); ts.append(x)
        return {'id': 'aX', 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started, 'state': state, 'env': 'env-1',
                'line': list(line), 'merge': merge or {}, 'finish': finish or {}, 'tasks': ts, **more}
    th = lambda k, status, **kw: {'id': 'mcp:th-' + k, 'env': 'env-1', 'title': k, 'status': status, 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': ev('() => Date.now()'), 'created': 0, 'background': 0, 'pending': 0, **kw}
    ASK = [{'request': 'r1', 'questions': [{'id': 'q1', 'header': 'Icons', 'question': 'How many icons fit in one bed?', 'options': [{'label': 'One', 'description': ''}, {'label': 'Four', 'description': ''}], 'multi': False, 'custom': True},
                                           {'id': 'q2', 'header': 'Size', 'question': 'How big?', 'options': [{'label': '16', 'description': ''}], 'multi': False, 'custom': True}]}]
    row = lambda k: ev(f"""() => {{ const r = document.querySelector('.atk-row[data-row="{k}"]'), q = s => {{ const e = r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }};
      return {{ tone: [...r.classList].find(c => /^t-/.test(c)), word: q('.atk-state'), sub: q('.atk-tile-sub'), why: q('.atk-state-why'), act: q('.atk-act') }}; }}""")
    waiting = view({'k1': 'merging', 'k3': 'waiting', 'k4': 'stopped', 'k5': 'idle'}, merge={'thread': 'mcp:merge', 'state': 'stuck', 'current': 'k1', 'why': 'Your folder has 3 changes that are not mine.', 'dirty': 3},
                   extra={'k4': {'why': 'API Error: 529 Overloaded'}})
    threads = [th('k3', 'waiting', asks=ASK, pending=1), th('k5', 'idle')]
    watch([waiting], threads)
    ok('no section of its own: a row a task, what waits for you first (row 1, his note: "this entire section is not needed")', texts('.atk-row:not(.atk-last) .atk-row-title') == [T1, T3t, T4, T5, T2] and not ev("() => !!document.querySelector('.atk-needs')"), texts('.atk-row .atk-row-title'))
    r = row('k3')
    ok(f'Claude\'s question: its tile says how many, its row what it asks (row 3) ({r})', r == {'tone': 't-ask', 'word': SOME, 'sub': '2 questions', 'why': 'How many icons fit in one bed?', 'act': None}, r)
    r = row('k5')
    ok(f'handed back: said on the tile, with nothing to press (row 4: "cancel") ({r})', r == {'tone': 't-ask', 'word': SOME, 'sub': None, 'why': None, 'act': None}, r)
    r = row('k4')
    ok(f'one that stopped says why in T3\'s words, with Carry on in its place (row 5) ({r})', r == {'tone': 't-fail', 'word': 'Stopped', 'sub': None, 'why': 'API Error: 529 Overloaded', 'act': 'Carry on'}, r)
    r = row('k1')
    ok(f'a stuck merge: why, that it goes on by itself, and Merge it now (row 6) ({r})', r == {'tone': 't-ask', 'word': 'Merge stuck', 'sub': None, 'why': SOME, 'act': SOME}, r)
    ok('one at work asks nothing', row('k2') == {'tone': 't-work', 'word': SOME, 'sub': None, 'why': None, 'act': None}, row('k2'))
    ok('the red dot on Attack while it waits', ev("() => !!document.querySelector('#btnAttack .atk-btn-dot')"))
    pg.screenshot(path=str(SHOTS / 'test108_rows.png'))
    # the tile opens the conversation, the title the task
    tile = ev("""() => { const r = document.querySelector('.atk-row[data-row="k5"]'), t = r.querySelector('.atk-tile'), a = r.getBoundingClientRect(), b = t.getBoundingClientRect();
      return { tag: t.tagName, full: Math.abs(a.height - b.height) < 1.5 && Math.abs(a.right - b.right) < 1.5, name: t.getAttribute('aria-label'), t3: !!t.querySelector('svg[data-ic="t3"]') }; }""")
    ok(f'the tile is a button as tall as its row, at its end ({tile})', tile == {'tag': 'BUTTON', 'full': True, 'name': SOME, 't3': True}, tile)
    pg.click('.atk-row[data-row="k5"] .atk-tile'); pg.wait_for_timeout(100)
    k = large(pg); ok('a click opens its conversation', k == 't:mcp:th-k5', k)
    pg.click('.atk-row[data-row="k1"] .atk-tile'); pg.wait_for_timeout(100)
    k = large(pg); ok('while it merges, the merge\'s conversation', k == 't:mcp:merge', k)
    pg.click('.atk-row[data-row="k3"] .atk-row-title'); pg.wait_for_timeout(300)
    ok('a click on the title still opens the task in its building', ev("() => FullView.isOpen()") and T3t in (text('#pvSide') or ''))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    got = ev("() => Object.fromEntries([...document.querySelectorAll('#pv .ms-list li.task')].map(li => [li.querySelector('.task-title').textContent, [li.classList.contains('t3-waits'), !!li.querySelector('.t3-open.parked')]]))")
    ok(f'in the building, a task the attack says waits on you wears it; one stopped, handed back or at work does not ({got})',
       got.get(T1) == [True, True] and got.get(T3t) == [True, True] and all(got.get(t) == [False, False] for t in (T2, T4, T5)), got)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(250)

    # ---------- Carry on and Merge it now: an ask to the watcher ----------
    quiet()
    pg.click('.atk-row[data-row="k4"] .atk-act'); pg.wait_for_timeout(250)
    goes = files('^t3/go-')
    ok('Carry on writes one ask, naming only the attack and the task', len(goes) == 1 and set(goes[0]) == {'app', 'kind', 'version', 'id', 'at', 'attack', 'key'} and goes[0]['kind'] == 't3-attack-go' and (goes[0]['attack'], goes[0]['key']) == ('aX', 'k4'), goes)
    ok('and follows no link: the watcher takes it by itself', not any('go' in x.split('/')[0] for x in ev("() => window.__opened.filter(h => /^nullovation-t3/.test(h))")), ev("() => window.__opened"))
    ok('its row says so at once', row('k4') == {'tone': 't-work', 'word': 'Going on', 'sub': None, 'why': None, 'act': None}, row('k4'))
    pg.click('.atk-row[data-row="k1"] .atk-act'); pg.wait_for_timeout(250)
    ok('Merge it now asks the same way', [g['key'] for g in files('^t3/go-')] == ['k4', 'k1'] and row('k1')['word'] == 'Going on', files('^t3/go-'))
    watch([view({'k1': 'merging', 'k3': 'waiting', 'k5': 'idle'}, merge={'thread': 'mcp:merge', 'state': 'merging', 'current': 'k1'}, extra={'k4': {'went': ev('() => Date.now()')}})], threads)
    ok('then as the watcher says it', row('k1')['word'] == 'Merging' and row('k4')['word'] == 'Working', (row('k1'), row('k4')))
    watch([waiting], threads)
    ok('stopped again, it has its button again', row('k4')['act'] == 'Carry on', (row('k4'), row('k1')))
    n = len(files('^t3/go-')); quiet()
    watch([waiting], threads, going=0)
    pg.click('.atk-row[data-row="k4"] .atk-act'); pg.wait_for_timeout(250)
    ok('a watcher from before it asks for the T3 setup again, and nothing is written', len(files('^t3/go-')) == n and row('k4')['act'] == 'Carry on', toast())
    quiet(); watch([waiting], threads, running=False)
    pg.click('.atk-row[data-row="k4"] .atk-act'); pg.wait_for_timeout(250)
    ok('with T3 closed it says so', 'T3 is closed' in toast() and len(files('^t3/go-')) == n, toast())
    watch([view({'k4': 'stopped'})], [])
    ok('from a watcher that gives no why, it stopped on an error', (row('k4')['word'], row('k4')['act']) == (SOME, 'Carry on'), row('k4'))
    watch([view({'k3': 'waiting'})], [th('k3', 'waiting', approval=True, pending=1)])
    ok('an approval waits for your OK, which T3\'s window gives', row('k3') == {'tone': 't-ask', 'word': SOME, 'sub': None, 'why': None, 'act': None}, row('k3'))
    watch([view({'k1': 'merging'}, merge={'thread': 'mcp:th-k9', 'state': 'asks', 'current': 'k1'})], [th('k9', 'waiting', asks=[{'request': 'r2', 'questions': [ASK[0]['questions'][1]]}], pending=1)])
    ok('a merge that asks has its question and how many, and no button', row('k1') == {'tone': 't-ask', 'word': SOME, 'sub': '1 question', 'why': 'How big?', 'act': None}, row('k1'))

    # ---------- out of usage (row 7) ----------
    soon = ev("() => { const d = new Date(Date.now() + 2 * 3600e3); d.setSeconds(0, 0); return d.getTime(); }")
    at = ev("(ms) => (ymd(ms) === ymd() ? 'at ' + fmtTime(ms) : Usage.dayAt(ms))", soon)
    watch([view({'k1': 'stopped', 'k2': 'stopped', 'k3': 'stopped'}, extra={k: {'back': soon} for k in ('k1', 'k2', 'k3')})])
    ok('out of usage in place of an error, with when it is back, and nothing to press', row('k1') == {'tone': 't-out', 'word': SOME, 'sub': 'Back ' + at, 'why': None, 'act': None}, row('k1'))
    ok(f'it is nothing that waits on you: no dot, and the leader says it ({line()})', re.sub('^at ', '', at) in line() and not ev("() => !!document.querySelector('#btnAttack .atk-btn-dot')"), line())
    pg.screenshot(path=str(SHOTS / 'test108_usage.png'))
    watch([view({'k1': 'stopped', 'k2': 'stopped'}, extra={k: {'back': soon} for k in ('k1', 'k2')}, resumes=True)])
    past = ev('() => Date.now() - 60000')
    watch([view({'k1': 'stopped'}, extra={'k1': {'back': past}}, resumes=True)])
    ok('the moment it is back, still by itself', row('k1') == {'tone': 't-out', 'word': SOME, 'sub': SOME, 'why': None, 'act': None}, row('k1'))
    watch([view({'k1': 'stopped'}, extra={'k1': {'back': past}})])
    ok('with the switch off, once it is back: Carry on', row('k1') == {'tone': 't-fail', 'word': 'Stopped', 'sub': None, 'why': SOME, 'act': 'Carry on'}, (row('k1'), line()))

    # ---------- a round with no answer: Go on without my answers (row 2, G1) ----------
    ev(f"""(r) => {{ const t = {task(T2)}; giveRound(t, makeRound({{ round: r, answers: null }}, 'plan-round1.json')); changed(getProject('{gp}'), {{ touch: false }}); }}""", ROUND)
    watch([view({'k2': 'round'})])
    acts = lambda: ev("() => [...document.querySelectorAll('.atk-rt-acts button')].map(b => b.textContent.trim() || 'hat')")
    rt = lambda: (text('.atk-rt-name'), text('.atk-rt-n'))
    ok('its tile holds the round and how far it is, with the hat and Done', rt() == ('Plan File, Round 1', '0/4') and acts() == ['hat', 'Done'], (rt(), acts()))
    pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(150)
    got = ev("() => [...document.querySelectorAll('.atk-look li')].map(l => [l.querySelector('.q').textContent, l.querySelector('.a').textContent])")
    ok(f'Done with none answered: the leader asks, over what Claude would go with: what it recommends, a table\'s rows each, the follow-up its pick opens, its own thinking for the rest ({got})', got == [['File format', 'JSON'],
       ['How it is written', 'Pretty'], ['What goes in', 'Yes (2), No (1)'], ['Largest file', '5 MB'], ['The file name', SOME]], got)
    ok('nothing is sent yet, the focus on Yes, go on', not files('^t3/send-') and ev("() => document.activeElement.textContent") == 'Yes, go on', ev("() => document.activeElement.textContent"))
    pg.screenshot(path=str(SHOTS / 'test108_look.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc puts it away and keeps the panel, the focus back on Done', ev("() => Attack.shown()") and not ev("() => !!document.querySelector('.atk-warn')") and ev("() => document.activeElement.textContent") == 'Done')
    pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(120); pg.click('.atk-warn button:has-text("Not yet")'); pg.wait_for_timeout(120)
    ok('Not yet too: the round keeps waiting', acts() == ['hat', 'Done'] and not ev("() => !!document.querySelector('.atk-warn')"))
    # T3 closed as it is sent: nothing reached Claude, so the round waits again
    YES = '.atk-warn button:has-text("Yes, go on")'
    pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(120); pg.click(YES); pg.wait_for_timeout(400)
    gone = not ev("() => !!document.querySelector('.atk-rt')"); quiet()
    answers(files('^t3/send-')[0], ok=False, down=True, error='T3 Code is not running. Open it, then send again.')
    st = ev(f"() => {{ const s = roundState({task(T2)}); return [s.done, s.skipped, !!{task(T2)}.round.went]; }}")
    ok(f'T3 closed: it says so, and the round is back with its buttons, skipped by nobody ({toast()}, {st})', gone and acts() == ['hat', 'Done'] and rt()[1] == '0/4' and st == [False, 0, False], (gone, acts(), rt(), st))
    pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(120); quiet(); pg.click(YES); pg.wait_for_timeout(400)
    s = files('^t3/send-')
    ok('Yes, go on tells Claude in the task\'s own thread', 'Plan File, Round 1' in s[0]['message'] and len(s) == 1 and s[0]['action'] == 'reply' and s[0]['mode'] == 'auto' and s[0]['thread'] == 'mcp:th-k2', s)
    ok('the round leaves the tile, and the row goes on', not ev("() => !!document.querySelector('.atk-rt')") and row('k2')['word'] == 'Going on', row('k2'))
    quiet(); answers(s[0], ok=True, thread='mcp:th-k2', env='env-1', continued=True)
    ok(f'and once T3 has it ({toast()})', row('k2')['word'] == 'Going on', toast())
    st = ev(f"() => {{ const t = {task(T2)}, s = roundState(t); return {{ done: s.done, skipped: s.skipped, words: roundStateText(s), hat: hatOf(t), kept: JSON.parse(JSON.stringify(readRound(t))).round.went }}; }}")
    ok(f'the round waits for no answer any more: skipped, its hat teal, kept so ({st})', st == {'done': True, 'skipped': 4, 'words': SOME, 'hat': 'done', 'kept': True}, st)

    # ---------- as soon as one is answered: Done Answering, the rest as Claude recommends ----------
    ANS = {'meta': {'tool': 'decision-wizard', 'wizard_title': 'Plan File, Round 2', 'total': 4, 'answered': 1, 'open': 3}, 'answers': [{'id': 'A1', 'status': 'picked', 'answer': 'CSV', 'followups': [{'id': 'A1b', 'status': 'open', 'answer': ''}]}]}
    r2 = json.loads(json.dumps(ROUND)); r2['config']['title'] = 'Plan File, Round 2'
    ev(f"""([r, a]) => {{ const t = {task(T2)}; giveRound(t, makeRound({{ round: r, answers: a }}, 'plan-round2.json')); changed(getProject('{gp}'), {{ touch: false }}); Attack.refresh(); }}""", [r2, ANS])
    ok('one answer in: the tile counts it', rt() == ('Plan File, Round 2', '1/4') and acts() == ['hat', 'Done'], (rt(), acts()))
    picks = ev(f"() => roundPicks({task(T2)}).map(x => [x.q, x.pick])")
    ok(f'a follow-up your answer opened counts among what is left ({picks})', picks[0] == ['The separator', ','] and picks[1] == ['What goes in', 'Yes (2), No (1)'], picks)
    pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(120)
    pg.click(YES); pg.wait_for_timeout(400); answers(files('^t3/send-')[-1], ok=False, error='T3 did not take it.')
    ok('a send T3 did not take: the round is back, and the ones left are open still', rt()[1] == '1/4' and acts() == ['hat', 'Done'], (rt(), acts()))
    quiet(); pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(120); pg.click(YES); pg.wait_for_timeout(400)
    s = files('^t3/send-')[-1]
    ok('it says "done", and to take what it recommended for the rest', s['message'].startswith('done') and '3' in s['message'] and s['thread'] == 'mcp:th-k2', s['message'])
    # the same button on the leader's card says the same while the task is in the attack, and counts them as skipped after
    left = ev(f"""() => {{ const p = getProject('{gp}'), t = {task(T2)}, s = {{ total: 4, answered: 1, open: 3, done: false }}; const a = News.leftOf(t, s); const at = p.attacks; p.attacks = []; const b = News.leftOf(t, s); p.attacks = at; return [a.tip, b.tip, b.text]; }}""")
    ok('wherever it is pressed: as Claude recommends in an attack, skipped outside one', left == [SOME, SOME, 'done'], left)

    # ---------- a round leaves by itself once Claude works with your answers (his task "You can remove the round from an attack ...") ----------
    r3 = json.loads(json.dumps(ROUND)); r3['config']['title'] = 'Plan File, Round 3'
    ALL = {'meta': {'tool': 'decision-wizard', 'wizard_title': 'Plan File, Round 3', 'total': 4, 'answered': 4, 'open': 0}, 'answers': [{'id': 'A1', 'status': 'picked', 'answer': 'CSV', 'followups': [{'id': 'A1b', 'status': 'picked', 'answer': ','}]},
           {'id': 'A2', 'status': 'batch', 'answered_items': 3, 'total_items': 3, 'items': []}, {'id': 'A3', 'status': 'picked', 'answer': 5}, {'id': 'A4', 'status': 'picked', 'answer': 'plan'}]}
    ev(f"""([r, a]) => {{ const t = {task(T2)}; giveRound(t, makeRound({{ round: r, answers: a }}, 'plan-round3.json')); changed(getProject('{gp}'), {{ touch: false }}); }}""", [r3, ALL])
    watch([view({'k2': 'round'})])
    ok('from a watcher that does not count, it waits for Done, every question answered', rt() == ('Plan File, Round 3', '4/4') and text('.atk-rt-say') == 'All answered', (rt(), text('.atk-rt-say')))
    watch([view({'k2': 'working'}, extra={'k2': {'went': ev('() => Date.now()')}})])
    ok('told in T3, Claude is at it again: the round leaves by itself, and its row says Working', not ev("() => !!document.querySelector('.atk-rt')") and row('k2')['word'] == 'Working', row('k2'))
    watch([view({'k2': 'idle'}, extra={'k2': {'went': ev('() => Date.now()')}})])
    ok('handed back after, it is not back', not ev("() => !!document.querySelector('.atk-rt')"), row('k2'))
    watch([view({'k2': 'done'}, line=['k2'])])
    ok('nor in line to merge', not ev("() => !!document.querySelector('.atk-rt')"), row('k2'))
    watch([view({'k2': 'working'}, extra={'k2': {'went': ev('() => Date.now()') - 60000}})])
    ev(f"""(r) => {{ const t = {task(T2)}; r.config.title = 'Plan File, Round 4'; giveRound(t, makeRound({{ round: r, answers: null }}, 'plan-round4.json')); changed(getProject('{gp}'), {{ touch: false }}); Attack.refresh(); }}""", r3)
    ok('a new round after it shows at once', rt()[0] == 'Plan File, Round 4', rt())
    watch([view({'k2': 'round'})])
    ok('and waits', rt() == ('Plan File, Round 4', '0/4') and ev("() => document.querySelector('.atk-row[data-row=\"k2\"]').classList.contains('t-ask')"), rt())
    watch([view({'k2': 'working'}, extra={'k2': {'went': ev('() => Date.now()')}})])
    ok('Claude at it with none of it answered: off its tile while it works', not ev("() => !!document.querySelector('.atk-rt')") and row('k2')['word'] == 'Working', row('k2'))
    watch([view({'k2': 'idle'}, extra={'k2': {'went': ev('() => Date.now()')}})])
    ok('handed back with its questions still open, the round is back: it always has a way to move along', rt() == ('Plan File, Round 4', '0/4') and acts() == ['hat', 'Done'], (rt(), acts()))
    # a brainstorm recommends nothing
    ev(f"""() => {{ const t = {task(T2)}; t.round = {{ title: 'Plan ideas', file: 'x.json', folder: '', marked: false, at: Date.now(), a: null, q: {{ config: {{ title: 'Plan ideas', kind: 'brainstorm', round: 1 }}, topic: {{ question: 'What?' }}, hold: [], sparks: [], suggest: [], recap: {{}} }} }}; changed(getProject('{gp}'), {{ touch: false }}); Attack.refresh(); }}""")
    pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(120)
    ok('a brainstorm has no list: Claude would think it through', not ev("() => !!document.querySelector('.atk-look')"), text('.atk-warn'))
    pg.click('.atk-warn button:has-text("Not yet")')

    # ---------- an answered round leaves its conversation too (his task "Fix an answered wizard round that can't be dismissed in
    # the leader's conversation"): in an attack Done Answering hides while Claude works, and Later is not offered ----------
    def attached(task_, title):
        r = json.loads(json.dumps(ROUND)); r['config']['title'] = title
        a = json.loads(json.dumps(ALL)); a['meta']['wizard_title'] = title
        ev(f"""([r, a]) => {{ const p = getProject('{gp}'), t = {task(task_)}; giveRound(t, makeRound({{ round: r, answers: a }}, 'answered.json')); changed(p, {{ touch: false }});
          News.add(p, 'round', {{ task: t.text, round: r.config.title, size: roundSize(roundState(t)) }}, {{ ref: {{ tid: t.id }} }}); }}""", [r, a])
    part = lambda: next((x['acts'] for x in panel(pg)['parts'] if x['t'] == 'wizard'), None)     # the round's buttons in the conversation in view
    def in_talk(task_, shot=''):                           # the same in a task's conversation, None with no round there
        ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
        panel_row(pg, task_)
        got = part()
        if shot: pg.screenshot(path=str(SHOTS / shot))
        ev("() => FullView.close()"); pg.wait_for_timeout(300)
        return got
    news = lambda task_: ev(f"() => News.items().filter(it => it.moment === 'round' && it.ref.tid === {task(task_)}.id).length")
    working = [th('k2', 'running'), th('k4', 'running'), th('k5', 'idle')]
    watch([view({})], working)
    attached(T4, 'Tune Watering, Round 1')
    watch([view({})], working)
    a = in_talk(T4, 'test108_round_stays.png')
    ok(f'Claude still in the turn that wrote it: the answered round stays, with nothing that closes it ({a})', a is not None and 'Done Answering' not in a and 'Later' not in a and news(T4) == 1, (a, news(T4)))
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks[0].tasks.find(x => x.key === 'k4').ra = 'Tune Watering, Round 1'; changed(p, {{ touch: false }}); Attack.fromWatch(); }}")
    a = in_talk(T4, 'test108_round_left.png')
    ok('answered before its task joined, so its answers went with the copy: it leaves the conversation and News by itself', a is None and news(T4) == 0, (a, news(T4)))
    attached(T2, 'Plan File, Round 5')
    watch([view({})], working)
    ok('answered during the attack, the same until Claude goes on with it', in_talk(T2) is not None and news(T2) == 1, (in_talk(T2), news(T2)))
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400); panel_row(pg, T2)
    watch([view({}, extra={'k2': {'went': ev('() => Date.now()')}})], working)
    ok('Claude at it with your answers: gone from the open conversation and News at once', part() is None and news(T2) == 0, (part(), news(T2)))
    ev("() => FullView.close()"); pg.wait_for_timeout(300)
    attached(T5, 'Publish, Round 1')
    watch([view({'k5': 'idle'}, extra={'k5': {'went': ev('() => Date.now()')}})], working)
    a = in_talk(T5)
    ok(f'one that rests keeps it, with Done Answering ({a})', a is not None and 'Done Answering' in a, a)

    # ---------- the last step (row 6 too) ----------
    done = {k: 'merged' for k in keys.values()}; ex = {k: {'version': '1.0.%d' % i, 'mergedAt': started + 60000 * i} for i, k in enumerate(keys.values(), 1)}
    ev(f"() => {{ delete {task(T2)}.round; changed(getProject('{gp}'), {{ touch: false }}); }}")
    watch([view(done, state='finishing', merge={'thread': 'mcp:merge', 'state': 'idle'}, finish={'state': 'stuck', 'why': 'One of the full tests fails.'}, extra=ex)])
    fin = lambda: (lambda x: [x['word'], ev("() => [...document.querySelectorAll('.atk-last .atk-state-why')].map(e => e.textContent).slice(1).join('|')"), x['act']])(row('finish'))
    ok(f'the last tests and the push say what they need where they stand, with Carry on ({fin()})', fin() == [SOME, 'One of the full tests fails.', 'Carry on'], fin())
    pg.click('.atk-last .atk-act'); pg.wait_for_timeout(250)
    ok('Carry on asks for its last step', files('^t3/go-')[-1]['key'] == 'finish' and fin() == ['Going on', '', None], (files('^t3/go-')[-1], fin()))
    pg.screenshot(path=str(SHOTS / 'test108_finish.png'))

    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
