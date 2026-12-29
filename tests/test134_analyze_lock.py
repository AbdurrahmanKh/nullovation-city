"""Pass 134: a building locked while Claude reads its tasks (his task "Analyze Lock state while analysing" in Nullovation
City Hall, Attack System: "I need to lock the panel when analyzing, make the analyzing more fun. you cannot do anything,
but you can cancel the analysis and the T3 thread will stop and settle if you do. but it needs to feel "under work" and
"being analyzed" make it fun."; Analyze Lock, Round 1). From the press on Analyze the building's tasks are notes on a case
board, one of Claude's drones going over them with a glass and another trying string from pin to pin, and at the foot
only Cancel can be pressed; other buildings and attacks stay open. The waves come with red string from each task to the
one it waits for, and the notes fly into them. Cancel, at any moment, asks the watcher to stop Claude there and settle the
thread, brings the ticks back, and takes nothing of that reading after. Then how else it ends: by itself, T3 refusing, T3
closed. Played with the Claude folder held in memory and the watcher's file written by hand; what the watcher does with
the ask is test63's, the waves themselves test113's."""
import json, sys
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, close_settings, open_settings, until, large

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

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
  getFileHandle: async (n, o) => { if (!window.__sub.has(n) && !(o && o.create)) fail('NotFoundError'); return subfile(n); },
  removeEntry: async n => { window.__sub.delete(n); },
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }];
    for (const k of [...window.__sub.keys()]) if (!k.includes('/')) yield [k, subfile(k)]; } };
window.showDirectoryPicker = async () => window.__cdir;
window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web\\+dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
"""
FOLDER, CITY = 'C:\\Users\\me\\garden', 'C:\\Users\\me\\city'

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 950}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t134')) { sessionStorage.setItem('nc-t134', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    T1, T2, T3t, T4, T5 = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app'
    ids = ev(f"() => Object.fromEntries(getProject('{gp}').todos.map(t => [t.text, t.id]))")
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    listed = lambda: ev("() => { const n = document.querySelector('.atk-none-h[aria-expanded=\"false\"] .n'); return document.querySelectorAll('.atk-task').length + (n ? +n.textContent : 0); }")     # those folded away in no wave too
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    clear = lambda pat: ev("(p) => { for (const k of [...window.__sub.keys()]) if (new RegExp(p).test(k)) window.__sub.delete(k); }", pat)
    toast = lambda: ev("() => { const t = document.querySelector('#toast'); return t.classList.contains('show') ? t.textContent.replace(/\\s+/g, ' ') : ''; }")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    opened = lambda: ev("() => window.__opened.slice(-1)[0]")
    focus = lambda: ev("() => document.activeElement.dataset.key || document.activeElement.id")
    plan = lambda pid=gp: ev(f"() => JSON.parse(JSON.stringify(getProject('{pid}').attackPlan || null))") or {}
    lock = lambda pid=gp: ev(f"() => {{ const l = Attack._test.lock(getProject('{pid}')); return l && {{ n: l.n, asks: l.asks, thread: l.thread || '', ids: l.ids, at: l.at }}; }}")
    board = lambda: ev("() => Analyzing._test.state()") or {}
    canvas = lambda: ev("() => Analyzing._test.canvas()")
    head = lambda: text('.atk-lock')
    line = lambda: text('#atkLeadLine')
    picked = lambda: ev("() => Attack._test.picked()")
    usable = lambda: ev("() => [...document.querySelectorAll('.atk-foot button, .atk-foot input, .atk-foot select, .atk-foot a')].filter(e => !e.closest('[inert]')).map(e => e.id || e.textContent.trim())")
    shot = lambda name: pg.screenshot(path=str(SHOTS / ('test134_' + name + '.png')))
    now = lambda: ev("() => Date.now()")
    ON = {'going': 1, 'letting': 1, 'using': 1, 'trying': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'stopping': 1, 'chats': 1, 'waving': 1, 'organizes': 1, 'env': 'env-1'}
    def watch(threads=(), attacks=(), at=0, **kw):
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now() + at, 'running': True, 't3': '0.1.17', 'threads': list(threads), 'attacking': 1,
            'attacks': list(attacks), 'folders': {f: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0} for f in (FOLDER, CITY)}, **{**ON, **kw}})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(150)
    th = lambda i, status, ago=0, **kw: {'id': i, 'env': 'env-1', 'title': 'Attack analysis: Garden planner', 'status': status, 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': now() - ago, 'created': 0, 'background': 0, 'pending': 0, **kw}
    def answers(s, **extra):
        ev("([id, d]) => { window.__sub.delete('t3/send-' + id + '.json'); window.__subput('t3/' + id + '.done.json', { app: 'nullovation-city', kind: 't3-sent', version: 1, id, ...d }); }", [s['id'], extra])
        until(pg, lambda: not files('^t3/' + s['id']), 4000); pg.wait_for_timeout(120)
    n_in = [0]
    def inbox(changes, **kw):
        n_in[0] += 1
        ev("([n, d]) => window.__subput('inbox/' + n + '.json', d)", [f'2026-12-28-15{n_in[0]:02d}-garden', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'What goes together', 'changes': changes, **kw}])
        ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(150)
    def press():
        """Analyze pressed, past the moment a second press of a double click is let go; the send it wrote."""
        clear('^t3/send-'); pg.wait_for_timeout(650); pg.click('#atkAnalyze')
        until(pg, lambda: len(files('^t3/send-')) == 1, 3000)
        return (files('^t3/send-') or [{}])[0]
    def pick(names, pid=gp):
        ev("([pid, l]) => { if (!Attack.shown()) Attack.open(); Attack._test.pick(pid, l); }", [pid, [ids[t] for t in names] if pid == gp else []]); pg.wait_for_timeout(150)

    ev(f"""() => {{ const link = (id, url) => getProject(id).links.push({{ id: uid('l'), label: 'Repo', url, icon: 'folder', shortcut: true }}); link('{gp}', {json.dumps(FOLDER)}); link('{nc}', {json.dumps(CITY)});
      getProject('{gp}').attacks = [{{ id: 'a-old', at: Date.now() - 86400e3, end: Date.now() - 80000e3, folder: {json.dumps(FOLDER)}, pushed: true, tasks: [] }}]; persistNow(); }}""")
    def connect(): open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg); watch()
    connect()

    # ---------- the press locks it, before T3 has answered ----------
    pick([T1, T2, T3t])
    side = lambda: ev("() => { const b = document.querySelector('#btnAttack'); return [b.className, b.textContent, b.title]; }")
    was = side()
    ok('before: the list, its foot all usable, past attacks under it', len(texts('.atk-task')) == 5 and 'atkGo' in usable() and len(usable()) > 4 and has('.atk-past'), (len(texts('.atk-task')), usable()))
    quiet(); pg.focus('#atkAnalyze'); pg.keyboard.press('Enter'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    first = lock()
    ok('a press on Analyze locks the building at once, before T3 has answered; one more in the same moment does not cancel it', first and first['n'] == 3 and first['thread'] == '' and 'asked' not in plan(), (first, plan()))
    ok('its list is a case board, a note for each task it reads and nothing to tick (A1)', board().get('notes') == [ids[T1], ids[T2], ids[T3t]] and texts('.anz-notes .anz-note') == [T1, T2, T3t] and not has('.atk-task') and not has('.atk-ms-row'), board())
    ok('and a photo of the building on it', text('.anz-photo') == 'Garden planner' and ev("() => { const c = document.querySelector('.anz-photo canvas'); return !!c && c.width > 20; }"), text('.anz-photo'))
    ok('its heading says what Claude is at and for how long, counting', head().startswith('Claude is reading 3 tasks0:0') and until(pg, lambda: head().startswith('Claude is reading 3 tasks0:01') or head().startswith('Claude is reading 3 tasks0:02'), 3000), head())
    ok('at the foot only Cancel can be pressed, in Analyze\'s place, the focus on it', usable() == ['atkAnalyze'] and text('#atkAnalyze') == 'Cancel' and focus() == 'atkAnalyze' and ev("() => document.querySelector('#atkAnalyze').getAttribute('aria-label')") == 'Cancel the analysis', (usable(), text('#atkAnalyze'), focus()))
    ok('its leader says so', line() == 'Hands off, everyone. Claude is reading all three.', line())
    ok('no toast says it again, past attacks step aside', toast() == '' and not has('.atk-past'), toast())
    ok('the Attack button in the side bar stays as it is (M1, row 3: left out)', side() == was, side())
    ok('one send went, not two', len(files('^t3/send-')) == 1)
    ev("() => { window.__board = document.querySelector('.anz-board'); }")
    s = files('^t3/send-')[0]
    answers(s, ok=True, thread='mcp:read-1', env='env-1', effort='high')
    watch([th('mcp:read-1', 'running')])
    q = plan().get('asked', {})
    ok('T3 has it: what it reads is kept, with when it was pressed', q.get('thread') == 'mcp:read-1' and q.get('tasks') == [ids[T1], ids[T2], ids[T3t]] and q.get('n') == 3 and q.get('began') == first['at'], q)
    ok('the board is the same one, going on', ev("() => window.__board === document.querySelector('.anz-board')") and lock()['at'] == first['at'], lock())
    pg.click('.atk-lock .atk-open'); pg.wait_for_timeout(80)
    k = large(pg); ok('its conversation is one press away', k == 't:mcp:read-1', k)
    ok('a second reading cannot start meanwhile', ev("() => Attack._test.lock(getProject('" + gp + "')).thread") == 'mcp:read-1' and not files('^t3/send-'))

    # ---------- the show ----------
    ok('the drones and their glass are drawn over it, on a canvas that takes no clicks', until(pg, lambda: canvas() and board().get('open') == 1, 6000) and ev("() => getComputedStyle(document.querySelector('.anz-cv')).pointerEvents") == 'none', board())
    ok('the glass shows the note under it, larger', ev("() => { const l = document.querySelector('.anz-lens'), i = document.querySelector('.anz-lens-in'); return l.style.display === 'block' && i.querySelectorAll('.anz-note').length === 3 && /scale\\(1\\.5\\)/.test(i.style.transform); }"))
    ok('a string is tried from one pin to another', until(pg, lambda: any(x['from'] and x['to'] and not x['real'] for x in board().get('strings', [])), 15000), board().get('strings'))
    shot('board')
    d = board()['drones'][0]
    pg.mouse.click(d['x'], d['y']); pg.wait_for_timeout(60)
    ok('poke a drone and it hops, and that is all it does (M1, row 6)', any(x['poked'] for x in board()['drones']) and lock()['thread'] == 'mcp:read-1' and has('.anz-board'), board()['drones'])
    seen = []
    pg.focus('#atkAnalyze')
    for _ in range(14): pg.keyboard.press('Tab'); seen.append(ev("() => { const e = document.activeElement; return e.closest('#attackView') ? !!e.closest('[inert]') || !!e.closest('.anz-board') : null; }"))
    ok('the keyboard reaches nothing that is locked', True not in seen, seen)

    # ---------- Claude's thought, beside its leader's line ----------
    def session(name, thread, state='working', ago=1000, **kw):
        ev("([n, d]) => window.__subput(n + '.json', d)", [name, {'app': 'nullovation-city', 'kind': 'claude-session', 'session': name, 'state': state, 'event': 'PostToolUse', 'cwd': FOLDER, 'project': 'Garden planner', 'task': '', 'ask': '# Attack analysis: Garden planner',
            'reply': '', 'entry': 't3-code', 'thread': thread, 'at': now() - ago, 'since': now() - ago, 'started': now() - ago, **kw}])
        ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(150)
    session('other', 'mcp:other', ago=200, thought='Something else entirely.', thoughtAt=now())
    session('reads', 'mcp:read-1', thought='The icons sit in the beds, so the beds come first.', thoughtAt=now() - 500)
    ev("() => Attack.refresh()"); pg.wait_for_timeout(100)
    ok('its leader\'s box shows what Claude thinks as it reads, never another conversation\'s thought', 'The icons sit in the beds' in (text('.atk-lead-thought') or '') and has('.atk-lead.beside'), text('.atk-lead-thought'))
    tall = ev("() => Math.round(document.querySelector('.atk-lead').getBoundingClientRect().height)")
    ok('beside its line, so the box keeps its height', tall <= 92, tall)
    clear('^(other|reads)\\.json$')

    # ---------- only the building it reads (A2) ----------
    ok('its button in the list says so', ev(f"() => document.querySelector('[data-key=\"b-{gp}\"]').getAttribute('aria-label')") == 'Garden planner, Claude is reading its tasks' and has(f'[data-key="b-{gp}"] .atk-bld-reads'))
    pg.click(f'[data-key="b-{nc}"]'); pg.wait_for_timeout(250)
    ok('another building is as free as ever', not has('.anz-board') and len(texts('.atk-task')) == 4 and text('#atkAnalyze') == 'Analyze' and 'atkGo' in usable(), (texts('.atk-task'), usable()))
    ok('the drones wait out of sight, nothing drawn', until(pg, lambda: not canvas(), 2000))
    s2 = press()
    ok('it can be read at the same time, each with its own board', (lock(nc) or {}).get('n') == 4 and lock()['thread'] == 'mcp:read-1' and board().get('notes') and len(board()['notes']) == 4 and s2.get('title') == 'Attack analysis: Nullovation City', (lock(nc), lock()))
    answers(s2, ok=True, thread='mcp:read-c', env='env-1', effort='high'); watch([th('mcp:read-1', 'running'), th('mcp:read-c', 'running')])
    pg.wait_for_timeout(300); pg.click('#atkAnalyze'); pg.wait_for_timeout(300)
    ok('and cancelled alone', lock(nc) is None and lock()['thread'] == 'mcp:read-1' and plan(nc).get('off') == 'mcp:read-c' and 'asked' not in plan(nc), (lock(nc), plan(nc)))
    clear('^t3/organize-')
    pg.click(f'[data-key="b-{gp}"]'); pg.wait_for_timeout(250)
    ok('back on the first, it is locked as it was, the clock from the press', lock()['at'] == first['at'] and board().get('notes') == [ids[T1], ids[T2], ids[T3t]] and text('#atkAnalyze') == 'Cancel', (lock(), board()))
    ok('its notes hang there at once, with no flight', ev("() => document.querySelectorAll('.anz-pin.up').length") == 4 and ev("() => document.querySelectorAll('.anz-note').length && [...document.querySelectorAll('.anz-note')].every(n => !n.getAnimations().length)"))

    # ---------- closed and opened again ----------
    ev("() => Attack.close()"); pg.wait_for_timeout(250)
    ok('closing the panel cancels nothing, and nothing is drawn meanwhile', lock()['thread'] == 'mcp:read-1' and not canvas() and not files('^t3/organize-'))
    ev("() => Attack.open()"); pg.wait_for_timeout(300)
    ok('opened again, it is there', board().get('phase') == 'read' and head().startswith('Claude is reading 3 tasks'), (board(), head()))

    # ---------- Claude asks something (M1, row 4) ----------
    watch([th('mcp:read-1', 'waiting', pending=1)])
    ok('asking you something, the heading says that, with one clear way to answer', head().startswith('Claude asks you something0:') and text('.atk-answer') == 'Answer it' and board().get('ask') is True, (head(), board()))
    ok('its leader says it, with a red mark', line() == 'Claude has a question for us before it can sort these.' and ev("() => document.querySelector('.atk-lead-alert').getAttribute('aria-label')") == 'Claude asks you something', line())
    pg.click('.atk-answer'); pg.wait_for_timeout(80)
    k = large(pg); ok('that opens its conversation', k == 't:mcp:read-1', k)
    pg.wait_for_timeout(900); shot('asks')
    d1 = board()['drones']; pg.wait_for_timeout(500); d2 = board()['drones']
    ok('the drones wait too', d1 == d2, (d1, d2))
    ok('Cancel is there all the same', usable() == ['atkAnalyze'])
    watch([th('mcp:read-1', 'running')])
    ok('answered, it reads on', head().startswith('Claude is reading 3 tasks') and board().get('ask') is False and not has('.atk-lead-alert'), head())

    # ---------- a long wait, and who comes by (M1, rows 5 and 7) ----------
    ago = lambda secs: (ev(f"() => {{ getProject('{gp}').attackPlan.asked.began = Date.now() - {secs} * 1000; Attack.refresh(); }}"), pg.wait_for_timeout(200))
    live = lambda: [w['key'].split(':')[0] for w in ev("() => Walkers._test.live()")]
    ok('its leader stands watch on the foot\'s top line', until(pg, lambda: 'read-watch' in live(), 3000), live())
    ok('nobody else yet', not [k for k in live() if k in ('read-cat', 'read-ducks', 'read-ants')], live())
    ago(61)
    ok('after a minute its leader says it takes one', line() == 'Still reading. Good things take a minute.' and head().endswith(('1:01', '1:02')), (line(), head()))
    ok('and the cat walks by', until(pg, lambda: 'read-cat' in live(), 3000), live())
    ago(181); ok('after three the duck and her ducklings', until(pg, lambda: 'read-ducks' in live(), 3000) and 'read-cat' not in live(), live())
    ducks = lambda: next((x for x in ev("() => Walkers._test.live()") if x['key'].startswith('read-ducks')), {'box': [0, 0, 0, 0]})
    until(pg, lambda: ducks()['box'][2] > 0, 3000); w = ducks(); f = ev("() => { const r = document.querySelector('.atk-foot').getBoundingClientRect(); return [r.left, r.top, r.right]; }")
    ok('on the foot\'s top line, taking no room', w['box'][2] > 0 and abs(w['box'][1] + w['box'][3] - f[1]) <= 4 and w['host'].startswith('atk-foot'), (w, f))
    ago(301); ok('after five the ants', until(pg, lambda: 'read-ants' in live(), 3000), live())
    pg.wait_for_timeout(2500); shot('long')
    ago(3725); ok('an hour in, the time still reads', head().endswith(('1:02:05', '1:02:06')), head())

    # ---------- the waves come ----------
    G = [{'name': 'Beds you can draw', 'test': 'Draw two beds.', 'tasks': [{'task': T1, 'model': 'claude-opus-5-6', 'effort': 'high'}]},
         {'name': 'A plan you can keep', 'test': 'Save a plan and open it again.', 'tasks': [{'task': T2, 'after': [T1], 'why': 'it saves the beds it draws'}, {'task': T3t, 'after': [T1], 'why': 'the icons sit in the beds'}]}]
    ev(f"() => {{ getProject('{gp}').attackPlan.asked.began = {first['at']}; Attack.refresh(); }}"); pg.wait_for_timeout(1600)
    inbox([{'do': 'attack-groups', 'groups': G}], thread='mcp:read-1')
    x = board()
    ok('the waves are in: the building is free at once, the board ending over them', lock() is None and x.get('phase') == 'end' and has('.anz-board.over') and texts('.atk-wave-title') == ['Beds you can draw', 'A plan you can keep'] and text('.atk-none-h') == 'In no wave2', (x, texts('.atk-wave-title'), text('.atk-none-h')))
    ok('its leader says where we start', line() == 'Claude sorted these into two waves. We start with \u201cBeds you can draw\u201d.', line())
    ok('red string runs from each task to the one it waits for', until(pg, lambda: sorted((s['from'], s['to']) for s in board().get('strings', []) if s['real']) == sorted([(ids[T2], ids[T1]), (ids[T3t], ids[T1])]), 2500), board().get('strings'))
    shot('string')
    ev("() => { window.__first = document.querySelector('.atk-task'); Attack.refresh(); }")
    ok('news of the city meanwhile does not cut it short', board().get('phase') == 'end' and ev("() => window.__first.isConnected"))
    ok('and it goes by itself, leaving the list', until(pg, lambda: not board() and not has('.anz-board') and not canvas(), 6000) and listed() == 5, board())
    ok('what was ticked is ticked, and all of the foot is back', sorted(picked()) == sorted([ids[T1], ids[T2], ids[T3t]]) and len(usable()) > 4 and text('#atkAnalyze') == 'Analyze' and text('#atkGo') == 'Attack in 2 waves', (picked(), usable(), text('#atkGo')))
    pg.wait_for_timeout(300); shot('sorted')

    # ---------- a press while it ends ----------
    s = press(); answers(s, ok=True, thread='mcp:read-2', env='env-1', effort='high'); watch([th('mcp:read-2', 'running')])
    ok('with waves of Claude\'s already there it can be read again, with no warning', lock()['thread'] == 'mcp:read-2' and not has('.atk-wave'), lock())
    pg.wait_for_timeout(1500); inbox([{'do': 'attack-groups', 'groups': G}], thread='mcp:read-2')
    ev(f"() => document.querySelector('.atk-task[data-id=\"{ids[T3t]}\"] input').click()"); pg.wait_for_timeout(80)
    ok('a press as it ends does what it does everywhere, and the board makes way', ids[T3t] not in picked() and not has('.anz-board') and not board(), (picked(), board()))
    ev(f"() => Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T2]}'])"); pg.wait_for_timeout(100)

    # ---------- Cancel ----------
    quiet(); s = press(); answers(s, ok=True, thread='mcp:read-3', env='env-1', effort='high'); watch([th('mcp:read-3', 'running')])
    session('reads', 'mcp:read-3')
    ok('meanwhile Claude is at work on the building', ev(f"() => ClaudeWork.sessionsOf(getProject('{gp}')).length") == 1)
    before = plan()
    clear('^t3/organize-')                        # the readings before this one settled theirs (1.0.48)
    pg.wait_for_timeout(700); pg.focus('#atkAnalyze'); pg.keyboard.press('Enter'); pg.keyboard.press('Enter'); x = board()
    ok('Cancel: the pins pop out, and each note is its row again', x.get('phase') == 'lift' and has('.anz-board.over') and ev(f"() => document.querySelector('.atk-task[data-id=\"{ids[T1]}\"]').getAnimations().length") == 1, x)
    pg.wait_for_timeout(250)
    ok('Cancel gives the list back at once, with its ticks and its waves, a second press starting nothing', lock() is None and not files('^t3/send-') and sorted(picked()) == sorted([ids[T1], ids[T2]]) and plan().get('waves') == before['waves'] and listed() == 5, (lock(), picked()))
    ok('the focus on Analyze, its leader saying so', focus() == 'atkAnalyze' and text('#atkAnalyze') == 'Analyze' and line() == 'Stopped, and its conversation is settled. Everything is as you left it.', (focus(), line()))
    o = files('^t3/organize-')
    ok('the watcher is asked to stop Claude there and settle the thread', len(o) == 1 and {k: o[0].get(k) for k in ('app', 'kind', 'settle', 'unsettle', 'stop')} == {'app': 'nullovation-city', 'kind': 't3-organize', 'settle': ['mcp:read-3'], 'unsettle': [], 'stop': ['mcp:read-3']}, o)
    ok('no toast, and the building is no longer at work', toast() == '' and ev(f"() => ClaudeWork.sessionsOf(getProject('{gp}')).length") == 0, toast())
    session('reads', 'mcp:read-3', state='done', since=now() - 3000, reply='Stopped.')
    ok('nor does the end of its turn say anything', ev(f"() => ClaudeWork.sessionsOf(getProject('{gp}')).length") == 0)
    news = ev("() => JSON.stringify([...document.querySelectorAll('#news .nw-face, #news button')].map(e => e.title))")
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'Too late', 'test': 'x', 'tasks': [{'task': T1}]}]}], thread='mcp:read-3')
    ok('waves it had sent already are not taken', plan().get('waves') == before['waves'] and 'Too late' not in texts('.atk-wave-title') and not files('^inbox/2026'), texts('.atk-wave-title'))
    ok('its leader\'s words go once you pick something', ev(f"() => {{ document.querySelector('.atk-task[data-id=\"{ids[T3t]}\"] input').click(); return document.querySelector('#atkLeadLine').textContent; }}") != 'Stopped, and its conversation is settled. Everything is as you left it.', line())
    clear('^(reads\\.json|t3/organize-)')
    until(pg, lambda: not board(), 2500)

    # ---------- Cancel before T3 has it ----------
    s = press(); pg.wait_for_timeout(700); pg.click('#atkAnalyze'); pg.wait_for_timeout(200)
    ok('cancelled before T3 answers, the list is back all the same', lock() is None and listed() == 5 and not files('^t3/organize-'))
    answers(s, ok=True, thread='mcp:read-4', env='env-1', effort='high'); pg.wait_for_timeout(500)
    o = files('^t3/organize-')
    ok('and T3\'s answer stops the thread as it starts, locking nothing', lock() is None and 'asked' not in plan() and len(o) == 1 and o[0]['stop'] == ['mcp:read-4'] and toast() == '', (lock(), o, toast()))
    session('late', 'mcp:read-4', ago=-1500)
    ok('its first word, a moment behind, shows nowhere', ev(f"() => ClaudeWork.sessionsOf(getProject('{gp}')).length") == 0)
    clear('^(late\\.json|t3/organize-)')
    s = press(); pg.wait_for_timeout(700); pg.click('#atkAnalyze'); pg.wait_for_timeout(100); quiet()
    answers(s, ok=False, down=True, error='T3 Code is not running.'); pg.wait_for_timeout(300)
    ok('one you cancelled that T3 then does not take says nothing, and waits nowhere', toast() == '' and not ev("() => localStorage.getItem('nullovation-city:t3Held')"), toast())

    # ---------- a watcher from before ----------
    s = press(); answers(s, ok=True, thread='mcp:read-5', env='env-1', effort='high'); watch([th('mcp:read-5', 'running')], stopping=0)
    pg.wait_for_timeout(700); pg.click('#atkAnalyze'); pg.wait_for_timeout(200)
    ok('a watcher from before cannot stop it: said, with the way there', 'Claude reads on in T3. Run the T3 setup again, in Settings, Links, so Cancel stops it.' in toast() and 'Check T3' in toast(), toast())
    ok('Settings, Links says so too', ev("() => T3.watchWords()").endswith(' Run the T3 setup again, and Cancel stops an analysis in T3.'), ev("() => T3.watchWords()"))
    watch(); ok('and nothing once it can', 'setup again' not in ev("() => T3.watchWords()"))
    quiet(); clear('^t3/organize-'); until(pg, lambda: not board(), 2500)

    # ---------- it stops by itself ----------
    s = press(); answers(s, ok=True, thread='mcp:read-6', env='env-1', effort='high'); watch([th('mcp:read-6', 'running')])
    watch([th('mcp:read-6', 'idle')])
    ok('its turn over, the waves get a moment to come', lock() is not None and has('.anz-board'), lock())
    ok('then the list is back, its leader saying it stopped', until(pg, lambda: lock() is None and listed() == 5, 9000) and line() == 'Claude stopped without an answer. Nothing here changed.', (lock(), line()))
    ok('and that no waves came, until you put it away', text('.atk-read') == 'Claude stopped reading without sending any waves.' and has('.atk-read .atk-open') and text('#atkAnalyze') == 'Analyze', text('.atk-read'))
    until(pg, lambda: not board(), 2500); shot('stopped')
    pg.click('.atk-read-x'); pg.wait_for_timeout(100); ok('the x puts it away', not has('.atk-read') and 'asked' not in plan(), plan())
    s = press(); answers(s, ok=True, thread='mcp:read-7', env='env-1', effort='high'); watch([th('mcp:read-7', 'idle', ago=120000)])
    ok('one that ended a while ago is over at once', lock() is None and has('.atk-read') and line() == 'Claude stopped without an answer. Nothing here changed.', (lock(), line()))
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'After all', 'test': 'Try it.', 'tasks': [{'task': T1}, {'task': T2}]}]}], thread='mcp:read-7')
    ok('waves that come after all are taken, and its leader no longer says it stopped', until(pg, lambda: texts('.atk-wave-title') == ['After all'], 3000) and not has('.atk-read') and line() == 'Two picked. Press Attack and we go.', (texts('.atk-wave-title'), line()))

    # ---------- waves of his own ----------
    before = plan()
    ev(f"""() => {{ Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T2]}']); getProject('{gp}').attackPlan = {{ waves: [{{ name: 'Mine', tasks: [{{ id: '{ids[T1]}' }}] }}, {{ name: 'After mine', tasks: [{{ id: '{ids[T2]}' }}] }}, {{ name: 'Icons', tasks: [{{ id: '{ids[T3t]}' }}] }}], at: Date.now(), hand: 'made' }}; Attack.refresh(); }}""")
    quiet(); clear('^t3/send-'); pg.wait_for_timeout(650); pg.click('#atkAnalyze'); pg.wait_for_timeout(200)
    ok('waves of his own: Analyze warns first, locking and sending nothing', lock() is None and not files('^t3/send-') and has('.atk-sure') and texts('.atk-wave-title') == ['Mine', 'After mine', 'Icons'], (lock(), text('.atk-sure')))
    pg.click('.atk-wave:nth-of-type(3) .atk-wave-x'); pg.wait_for_timeout(100)
    pg.click('[data-key="sure-read"]'); until(pg, lambda: len(files('^t3/send-')) == 1, 3000)
    ok('his yes locks it, the focus on Cancel, the warning gone', (lock() or {}).get('n') == 2 and has('.anz-board') and focus() == 'atkAnalyze' and text('#atkAnalyze') == 'Cancel' and not has('.atk-sure'), (lock(), focus()))
    answers(files('^t3/send-')[0], ok=True, thread='mcp:mine-1', env='env-1', effort='high'); watch([th('mcp:mine-1', 'running')])
    ok('the toast of what he did just before is still there', 'Took \u201cIcons\u201d apart.' in toast(), toast())
    ev("() => [...document.querySelectorAll('#toast button')].find(b => b.textContent.trim() === 'Undo').click()"); pg.wait_for_timeout(150)
    ok('its Undo gives the wave back and leaves the building locked', lock()['thread'] == 'mcp:mine-1' and has('.anz-board') and [w['name'] for w in plan()['waves']] == ['Mine', 'After mine', 'Icons'], (lock(), plan()))
    pg.wait_for_timeout(700); pg.click('#atkAnalyze'); pg.wait_for_timeout(300)
    ok('Cancel: his waves are there as he left them', lock() is None and texts('.atk-wave-title') == ['Mine', 'After mine', 'Icons'] and plan()['hand'] == 'made' and 'was' not in plan() and not has('.atk-sure'), plan())
    until(pg, lambda: not board(), 2500); clear('^t3/(send|organize)-'); pg.wait_for_timeout(400)
    pg.click('#atkAnalyze'); pg.wait_for_timeout(100); pg.click('[data-key="sure-read"]'); until(pg, lambda: len(files('^t3/send-')) == 1, 3000)
    answers(files('^t3/send-')[0], ok=True, thread='mcp:mine-2', env='env-1', effort='high'); watch([th('mcp:mine-2', 'running')]); pg.wait_for_timeout(900)
    inbox([{'do': 'attack-groups', 'groups': G}], thread='mcp:mine-2')
    ok('Claude\'s waves come: the board ends over them, his kept beside them to bring back', lock() is None and board().get('phase') == 'end' and texts('.atk-wave-title') == ['Beds you can draw', 'A plan you can keep'] and text('.atk-was') == 'Bring mine back' and [w['name'] for w in plan()['was']['waves']] == ['Mine', 'After mine', 'Icons'], (board(), plan()))
    until(pg, lambda: not board(), 6000); pg.click('.atk-was'); pg.wait_for_timeout(100)
    ok('and they come back', texts('.atk-wave-title') == ['Mine', 'After mine', 'Icons'], texts('.atk-wave-title'))
    ev("(x) => { getProject('%s').attackPlan = x; Attack._test.pick('%s', x.waves[0].tasks.map(t => t.id)); }" % (gp, gp), before); quiet(); clear('^t3/(send|organize)-')

    # ---------- T3 does not take it, or is closed ----------
    quiet(); until(pg, lambda: not board(), 2500); s = press(); answers(s, ok=False, error='T3 could not start the thread: no such model.')
    ok('T3 refusing it: the list is back, its words in the toast', lock() is None and listed() == 5 and 'no such model' in toast(), (lock(), toast()))
    quiet(); until(pg, lambda: not board(), 2500); s = press(); answers(s, ok=False, down=True, error='T3 Code is not running.'); pg.wait_for_timeout(300)
    held = json.loads(ev("() => localStorage.getItem('nullovation-city:t3Held')") or '{}')
    ok('T3 closed: the list is back, and the analysis waits in News, as any send does', lock() is None and 'waits in News' in toast() and [len(v['tasks']) for v in held.values()] == [2], (lock(), toast(), held))
    clear('^t3/send-'); ev("(id) => { T3.retry(id); }", list(held)[0]); until(pg, lambda: len(files('^t3/send-')) == 1, 3000)
    ok('sent again, its building is locked as from Analyze', (lock() or {}).get('n') == 2 and len(board().get('notes') or []) == 2, lock())
    answers(files('^t3/send-')[0], ok=True, thread='mcp:read-8', env='env-1', effort='high'); watch([th('mcp:read-8', 'running')])
    ok('and Claude reads', lock()['thread'] == 'mcp:read-8' and not ev("() => localStorage.getItem('nullovation-city:t3Held')"), lock())

    # ---------- a reload, the watcher away, and a reading from before ----------
    ev("() => persistNow()"); pg.wait_for_timeout(300); kept, l8 = plan(), lock()
    pg.reload(); pg.wait_for_timeout(2000); connect(); watch([th('mcp:read-8', 'running')])
    ev("() => Attack.open()"); pg.wait_for_timeout(400)
    ok('after a reload it is locked still, its time going on from the press, opened on the building being read', plan() == kept and lock() == l8 and board().get('notes') == l8['ids'] and head().startswith('Claude is reading 2 tasks'), (lock(), l8, board()))
    watch([th('mcp:read-8', 'running')], at=-100000)
    ok('the watcher away, it stays locked for a while: Claude reads on', ev("() => !T3.watched()") and lock() is not None)
    ev(f"() => {{ getProject('{gp}').attackPlan.asked = {{ at: Date.now() - 1200e3, n: 5, thread: 'mcp:none', env: 'env-1' }}; Attack.refresh(); }}"); pg.wait_for_timeout(100)
    ok('one nobody can say anything of is not locked for ever: a line says it, with an x', lock() is None and text('.atk-read').startswith('Claude is reading 5 tasks together. Started ') and has('.atk-read-x'), (lock(), text('.atk-read')))
    ev(f"() => {{ getProject('{gp}').attackPlan.asked = {{ at: Date.now() - 1200e3, n: 5, thread: 'mcp:read-8', env: 'env-1' }}; }}"); watch([th('mcp:read-8', 'running')])
    ok('a reading from before this one, with no tasks kept, shows them all', lock()['n'] == 5 and len(board().get('notes') or []) == 5 and head().startswith('Claude is reading 5 tasks20:0'), (lock(), head()))

    # ---------- Motion on Still, and the old art style ----------
    ev("() => Motion.set('still')"); pg.wait_for_timeout(400)
    ok('on Still the notes hang there and nothing moves, the time and Cancel as ever', not canvas() and has('.anz-board') and ev("() => document.querySelectorAll('.anz-pin.up').length") == 6 and ev("() => getComputedStyle(document.querySelector('.anz-lens')).display") == 'none' and usable() == ['atkAnalyze'], canvas())
    shot('still')
    pg.wait_for_timeout(300); pg.click('#atkAnalyze'); pg.wait_for_timeout(100)
    ok('cancelled there, the list is back with nothing to play', lock() is None and not has('.anz-board') and not board())
    ev("() => Motion.set('full')")
    ev("() => ArtStyle.setStyle('old')"); pg.wait_for_timeout(300); ev(f"() => Attack._test.pick('{gp}', [])")
    s = press(); answers(s, ok=True, thread='mcp:read-9', env='env-1', effort='high'); watch([th('mcp:read-9', 'running')]); pg.wait_for_timeout(700)
    ok('in the old art style too', not canvas() and len(board().get('notes') or []) == 5 and ev("() => document.querySelectorAll('.anz-pin.up').length") == 6, board())
    ev("() => ArtStyle.setStyle('new')"); pg.wait_for_timeout(600)
    ok('and back in the new one it goes on', until(pg, lambda: canvas() and board().get('open', 0) > 0, 6000), board())

    # ---------- smaller windows, and an attack beside it ----------
    for w, hh, name in ((1366, 768, 'laptop'), (720, 900, 'narrow')):
        pg.set_viewport_size({'width': w, 'height': hh}); pg.wait_for_timeout(1400)
        got = ev("""() => { const m = document.querySelector('#attackView'), r = m.getBoundingClientRect(), b = document.querySelector('.anz-board').getBoundingClientRect(), f = document.querySelector('.atk-foot').getBoundingClientRect(), c = document.querySelector('#atkAnalyze').getBoundingClientRect();
          return { off: m.scrollWidth - m.clientWidth, out: [...document.querySelectorAll('.anz-board > .anz-notes > .anz-note, .anz-board > .anz-notes > .anz-photo')].filter(n => { const q = n.getBoundingClientRect(); return q.left < b.left || q.right > b.right || q.top < b.top || q.bottom > b.bottom; }).length,
            cut: [...document.querySelectorAll('.anz-board > .anz-notes > .anz-note span')].filter(s => s.getBoundingClientRect().bottom > s.parentElement.getBoundingClientRect().bottom).length, board: Math.round(f.top - Math.max(b.top, r.top)), cancel: c.right <= r.right && c.bottom <= innerHeight, w: Math.round(b.width) }; }""")
        ok(f'at {w} by {hh} the board fits its place, every note whole on it, and Cancel is in view', got['off'] <= 0 and got['out'] == 0 and got['cut'] == 0 and got['board'] > 120 and got['cancel'], got)
        shot(name)
    pg.set_viewport_size({'width': 1440, 'height': 950}); pg.wait_for_timeout(500)
    ev(f"""() => {{ getProject('{nc}').attacks = [{{ id: 'a-1', at: Date.now() - 60e3, folder: {json.dumps(CITY)}, tasks: [{{ id: getProject('{nc}').todos[0].id, key: 'k1', title: getProject('{nc}').todos[0].text, branch: 'attack/x-1', ra: '' }}] }}]; }}""")
    run = {'id': 'a-1', 'project': 'Nullovation City', 'folder': CITY, 'base': 'main', 'started': now() - 60000, 'state': 'running', 'env': 'env-1', 'line': [], 'merge': {}, 'finish': {},
           'tasks': [{'key': 'k1', 'title': 'x', 'branch': 'attack/x-1', 'kind': 'build', 'state': 'stopped', 'why': 'You stopped it in T3.', 'thread': 'mcp:k1'}]}
    watch([th('mcp:read-9', 'running')], [run]); pg.wait_for_timeout(200)
    tiles = texts('.atk-tiles [role="tab"]')
    ok('an attack on another building has its tile beside it', len(tiles) == 2 and lock() is not None and has('.anz-board'), tiles)
    pg.click('.atk-tiles [role="tab"]:first-child'); pg.wait_for_timeout(250)
    ok('and is not locked: its rows answer', not has('.anz-board') and not has('.atk-foot.locked') and ev("() => [...document.querySelectorAll('.atk-row button')].some(b => b.textContent.trim() === 'Carry on' && !b.closest('[inert]'))"), texts('.atk-row button'))
    pg.click('.atk-tiles [role="tab"]:last-child'); pg.wait_for_timeout(250)
    ok('back on New attack, still reading', has('.anz-board') and text('#atkAnalyze') == 'Cancel')
    ev("() => { window.__told = Attack._test.lock(getProject('%s')); }" % gp)

    # ---------- kept, and read back with care ----------
    got = ev("""() => ['x', { at: 5, began: 3, n: 2, thread: 'mcp:a', env: 'e', tasks: ['a', 4, '', 'b'] }, { at: 5, thread: 'mcp:a', env: 'e', began: 'no', tasks: 'no' }].map(asked => (sanitizeProjects([{ id: 'x', name: 'X', todos: [], attackPlan: { asked, off: 'mcp:c' } }])[0].p.attackPlan))""")
    ok('what is kept reads back with care', got == [{'off': 'mcp:c'}, {'asked': {'at': 5, 'n': 2, 'thread': 'mcp:a', 'env': 'e', 'began': 3, 'tasks': ['a', 'b']}, 'off': 'mcp:c'}, {'asked': {'at': 5, 'n': 0, 'thread': 'mcp:a', 'env': 'e'}, 'off': 'mcp:c'}], got)
    ok('no board stands while nothing is read', ev("() => { Attack.close(); return true; }") and until(pg, lambda: not canvas(), 2000))
    b.close()

bad = [e for e in errors if 'favicon' not in e]
ok('no console errors', not bad, bad[:5])
