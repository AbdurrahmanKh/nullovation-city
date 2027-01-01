"""Pass 112: two tasks that want opposite things, found at the merge, as the Attack panel says it (his task "Analyze
whether an attack should try tasks before they merge"; Trying Before the Merge, Round 1, A1: "At its merge", A1a:
"Never"; the row is the one of 1.0.22: "the row says in plain words what the two disagree about and whether Claude can
settle it"). A finished task waits in line and is tried by nobody: its row says its place and asks nothing. One whose
merge found that it and a merged task disagree waits on you in its own row while the rest merge on, with Claude's own
words and, when Claude can settle it, a button for your yes, asked of the watcher as t3/go-<id>.json; one only you can
settle says where to say it. Played with the Claude folder held in memory and the watcher's file written by hand; the
watcher's side is test111's."""
import json
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, SHOTS, TEST_CITY, open_settings, close_settings, large, ready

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
FOLDER = 'C:\\Users\\me\\garden'

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t112')) { sessionStorage.setItem('nc-t112', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    KEYS = {'Draw the beds on a grid': 'k1', 'Save a plan as a file': 'k2', 'Add plant icons': 'k3', 'Tune the watering reminders': 'k4', 'Publish the app': 'k5'}
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    ON = {'going': 1, 'letting': 1, 'using': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'waving': 1, 'stopping': 1, 'chats': 1, 'env': 'env-1'}
    def watch(states, extra=None, merge=None, line=(), **kw):
        ts = [{'key': k, 'title': t, 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, 'state': states.get(k, 'working'), **(extra or {}).get(k, {})} for t, k in KEYS.items()]
        a = {'id': 'aX', 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': 0, 'state': 'running', 'env': 'env-1', 'line': list(line), 'merge': merge or {'thread': 'mcp:merge', 'state': 'idle'}, 'finish': {}, 'tasks': ts}
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.17', 'threads': [], 'attacking': 1, **ON,
            'attacks': [a], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    ev(f"""(ks) => {{ const p = getProject('{gp}'), now = Date.now(); p.attacks = [{{ id: 'aX', at: now - 38 * 60000, folder: {json.dumps(FOLDER)},
      tasks: Object.entries(ks).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '' }})) }}]; changed(p, {{ touch: false }}); }}""", KEYS)
    row = lambda k: ev(f"""() => {{ const r = document.querySelector('.atk-row[data-row="{k}"]'), q = s => {{ const e = r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }};
      return {{ tone: [...r.classList].find(c => /^t-/.test(c)), word: q('.atk-state'), sub: q('.atk-tile-sub'), why: q('.atk-state-why:not(.atk-state-then)'), then: q('.atk-state-then'), act: q('.atk-act') }}; }}""")
    V1 = {'k1': {'version': '1.0.1'}}

    # ---------- in line: its place, and nothing asked ----------
    ev("() => { Attack.open(); }"); pg.mouse.move(1400, 20)
    watch({'k1': 'merged', 'k2': 'merging', 'k3': 'done', 'k4': 'done', 'k5': 'working'}, extra=V1, merge={'thread': 'mcp:merge', 'state': 'merging', 'current': 'k2'}, line=['k3', 'k4'])
    ok('the line over the rows says how it goes', bool(pg.click('[data-key="more-about"]') or text('.atk-says')), text('.atk-says'))
    ok('finished tasks wait in line, each saying its place, and nothing is tried meanwhile', [row(k)['tone'] for k in ('k3', 'k4')] == ['t-done', 't-done'] and row('k3')['word'] != row('k4')['word']
       and row('k3')['act'] is None and row('k2')['tone'] == 't-work', (row('k2'), row('k3'), row('k4')))
    ok('they ask nothing of you: no red dot, no ! on the leader', not has('.atk-btn-dot') and not has('.atk-lead-alert'), text('#atkLeadLine'))
    watch({'k1': 'merged', 'k2': 'merging', 'k3': 'trying', 'k4': 'done', 'k5': 'working'}, extra={**V1, 'k3': {'why': 'Run the garden tests'}}, merge={'thread': 'mcp:merge', 'state': 'merging', 'current': 'k2'}, line=['k4'])
    ok('a watcher from before that still tries a task: its row is at work, and asks nothing', row('k3') == {'tone': 't-work', 'word': SOME, 'sub': None, 'why': None, 'then': None, 'act': None} and not has('.atk-btn-dot'), row('k3'))

    # ---------- two tasks that want opposite things ----------
    CLASH = {'k5': {'with': 'Draw the beds on a grid', 'why': 'The grid gives every bed one size. This task lets you drag a bed to any size.', 'settle': 'Keep the grid, and let a bed take several squares.'}}
    MERGING = {'thread': 'mcp:merge', 'state': 'merging', 'current': 'k4'}
    watch({'k1': 'merged', 'k2': 'merged', 'k3': 'done', 'k4': 'merging', 'k5': 'clash'}, extra={**V1, 'k2': {'version': '1.0.2'}, **CLASH}, merge=MERGING, line=['k3'])
    r = row('k5')
    ok('its row waits on you, saying which task it clashes with and what the two disagree about', r['tone'] == 't-ask' and (r['word'], r['sub']) == (SOME, SOME) and all(x in r['why'] for x in ('Draw the beds on a grid', 'drag a bed to any size')), r)
    ok('with how Claude would settle it, and a button for your yes', 'several squares' in r['then'] and r['act'] == SOME, r)
    ok('letting go of it stays beside it', has('.atk-row[data-row="k5"] .atk-let'))
    ok('the rest go on: one merging, one in line', row('k4')['tone'] == 't-work' and row('k3')['tone'] == 't-done', (row('k4'), row('k3')))
    ok('now you hear of it: the red dot, the !, and the leader says which two', has('.atk-btn-dot') and has('.atk-lead-alert') and 'Draw the beds on a grid' in (text('#atkLeadLine') or ''), text('#atkLeadLine'))
    g = ev("""() => { const r = document.querySelector('.atk-row[data-row="k5"]'), b = r.getBoundingClientRect(), t = r.querySelector('.atk-row-text').getBoundingClientRect(), i = r.querySelector('.atk-tile').getBoundingClientRect();
      return [t.right <= i.left + 1, Math.round(i.height) === Math.round(b.height), r.scrollWidth <= r.clientWidth]; }""")
    ok(f'the words keep to their side of the tile, which is as tall as the row ({g})', all(g), g)
    pg.screenshot(path=str(SHOTS / 'test112_clash.png'))
    ev("() => document.querySelector('[data-key=\"k-k5\"]').click()"); k = large(pg)
    ok('its tile opens the task\'s own conversation, where you can say what you want instead', k == 't:mcp:th-k5', k)
    pg.click('[data-key="go-k5"]'); pg.wait_for_timeout(250)
    f = files('^t3/go-')
    ok('Settle it that way asks the watcher, naming only the attack and the task', len(f) == 1 and set(f[0]) == {'app', 'kind', 'version', 'id', 'at', 'attack', 'key'} and (f[0]['kind'], f[0]['attack'], f[0]['key']) == ('t3-attack-go', 'aX', 'k5'), f)
    ok('and says so at once', row('k5')['tone'] == 't-work' and row('k5')['act'] is None and not has('.atk-btn-dot'), row('k5'))
    watch({'k1': 'merged', 'k2': 'merged', 'k3': 'done', 'k4': 'merging', 'k5': 'done'}, extra={**V1, 'k2': {'version': '1.0.2'}}, merge=MERGING, line=['k5', 'k3'])
    ok('taken, it is back in line for its merge, and asks nothing', row('k5')['tone'] == 't-done' and row('k5')['act'] is None and row('k5')['why'] is None and not has('.atk-btn-dot'), row('k5'))
    watch({'k1': 'merged', 'k2': 'merged', 'k3': 'done', 'k4': 'merging', 'k5': 'clash'}, extra={**V1, 'k2': {'version': '1.0.2'}, 'k5': {'with': 'Draw the beds on a grid', 'why': 'Both want the same corner.'}}, merge=MERGING, line=['k3'])
    r = row('k5')
    ok('one Claude cannot settle says so, and where to say what you want, with no button', r['act'] is None and r['tone'] == 't-ask' and r['then'] == SOME, r)
    pg.screenshot(path=str(SHOTS / 'test112_yours.png'))

    # ---------- what is told of a finished task's own conversation ----------
    ev("() => { Attack.close(); window.__heard = []; const f = Sound.claude; Sound.claude = (st, p) => { window.__heard.push(st); return f(st, p); }; }")
    now = lambda: ev('() => Date.now()')
    def session(state, at, **o):
        ev("(d) => window.__subput('s-k2.json', d)", {'v': 1, 'app': 'nullovation-city', 'kind': 'claude-session', 'session': 's-k2', 'state': state, 'cwd': 'C:\\t3\\worktrees\\k2', 'project': 'Garden planner',
            'task': 'Save a plan as a file', 'entry': 't3-code', 'thread': 'mcp:th-k2', 'at': at, 'since': at - 1000, 'started': at - 60000, **o}); ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(150)
    told = lambda: ev(f"""() => {{ const p = getProject('{gp}'); return {{ tick: ClaudeWork.mapStatus(p).done, news: News._test.state().items.filter(i => i.moment === 'finished').length, heard: window.__heard.filter(x => x === 'done').length, title: /^\\(/.test(document.title) }}; }}""")
    T0 = now(); session('working', T0 - 4000)
    watch({'k1': 'merged'}, extra=V1); session('done', T0 - 3000, reply='Built.')
    ok('the task handed back is told as ever: a tick, the chime, the news', told() == {'tick': 1, 'news': 1, 'heard': 1, 'title': True}, told())
    D = {'doneAt': T0 - 2000}
    watch({'k1': 'merged', 'k2': 'clash'}, extra={**V1, 'k2': {**D, 'with': 'Draw the beds on a grid', 'why': 'x'}})
    session('working', now() + 20000); session('done', now() + 21000, reply='Changed, as you said.')
    ok('a talk with Claude there after it finished, as when two tasks disagree, is told as any', told()['tick'] == 1 and told()['heard'] == 2, told())
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
