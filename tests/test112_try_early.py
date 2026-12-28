"""Pass 112: each finished task tried early with what is already merged, as the Attack panel says it (1.0.22, his task "Try
each finished task early with what is already merged": "I only hear of it when two tasks want opposite things. Then the
row says in plain words what the two disagree about and whether Claude can settle it."). A task being tried says so on its
tile and asks nothing: no red dot, no leader's word. One that clashes waits on you in its own row, with Claude's own words
and, when Claude can settle it, a button for your yes, asked of the watcher as t3/go-<id>.json; one only you can settle
says where to say it. Played with the Claude folder held in memory and the watcher's file written by hand; the watcher's
side is test111's."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, close_settings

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
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    KEYS = {'Draw the beds on a grid': 'k1', 'Save a plan as a file': 'k2', 'Add plant icons': 'k3', 'Tune the watering reminders': 'k4', 'Publish the app': 'k5'}
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    ON = {'going': 1, 'letting': 1, 'using': 1, 'trying': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'waving': 1, 'stopping': 1, 'env': 'env-1'}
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

    # ---------- being tried: said, and nothing asked ----------
    ev("() => { Attack.open(); }"); pg.mouse.move(1400, 20)
    watch({'k1': 'merged', 'k2': 'trying', 'k3': 'trying', 'k4': 'done', 'k5': 'working'}, extra={**V1, 'k3': {'why': 'Run the garden tests'}}, line=['k4'])
    ok('the line over the rows says how it goes', 'Each finished task is tried with what is merged, then merged into main, one at a time.' in (pg.click('[data-key="more-about"]') or text('.atk-says')), text('.atk-says'))
    ok('a finished task being tried says so on its tile, at work', row('k2') == {'tone': 't-work', 'word': 'Trying it out', 'sub': None, 'why': None, 'then': None, 'act': None}, row('k2'))
    ok('while its tests run its tooltip says what runs, the row no more than before', (row('k3')['word'], row('k3')['sub']) == ('Trying it out', None) and ev("() => document.querySelector('.atk-row[data-row=\"k3\"] .atk-tile').title").startswith('Run the garden tests.'), row('k3'))
    ok('it asks nothing of you: no red dot, no ! on the leader, and its line counts it as at work', not has('.atk-btn-dot') and not has('.atk-lead-alert') and text('#atkLeadLine').startswith('One merged, four to go.'), text('#atkLeadLine'))
    ok('its tile opens its own conversation', ev("""() => { document.querySelector('[data-key="k-k2"]').click(); return window.__opened.pop(); }""").endswith('mcp%3Ath-k2'))
    ok('a round it had answered never waits while it is tried', ev(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === 'Save a plan as a file');
      t.round = {{ title: 'Save, Round 1', file: 'r.json', folder: '', q: {{ config: {{ title: 'Save, Round 1' }}, questions: [{{ id: 'A1', question: 'Which?', type: 'choice', options: ['A', 'B'] }}] }}, a: null, marked: false, at: Date.now() - 60000 }};
      Attack.refresh(); const side = document.querySelector('.atk-rt'); delete t.round; return side === null; }}"""))
    pg.screenshot(path=str(SHOTS / 'test112_trying.png'))

    # ---------- two tasks that want opposite things ----------
    CLASH = {'k5': {'with': 'Draw the beds on a grid', 'why': 'The grid gives every bed one size. This task lets you drag a bed to any size.', 'settle': 'Keep the grid, and let a bed take several squares.'}}
    MERGING = {'thread': 'mcp:merge', 'state': 'merging', 'current': 'k4'}
    watch({'k1': 'merged', 'k2': 'trying', 'k3': 'done', 'k4': 'merging', 'k5': 'clash'}, extra={**V1, **CLASH}, merge=MERGING, line=['k3'])
    r = row('k5')
    ok('its row waits on you, saying which task it clashes with and what the two disagree about', r['tone'] == 't-ask' and (r['word'], r['sub']) == ('Waiting on you', 'Two tasks disagree')
       and r['why'] == 'It clashes with \u201cDraw the beds on a grid\u201d. The grid gives every bed one size. This task lets you drag a bed to any size.', r)
    ok('and that Claude can settle it, how, with a button for your yes', r['then'] == 'Claude can settle it: Keep the grid, and let a bed take several squares.' and r['act'] == 'Settle it that way', r)
    ok('letting go of it stays beside it', text('.atk-row[data-row="k5"] .atk-let') == 'Let go')
    ok('the rest go on: one merging, one in line', row('k4')['word'] == 'Merging' and row('k3')['word'] == 'Done, next in line', (row('k4'), row('k3')))
    ok('now you hear of it: the red dot, the !, and the leader says which two', has('.atk-btn-dot') and has('.atk-lead-alert') and text('#atkLeadLine') == 'We need you: Publish the app clashes with Draw the beds on a grid.', text('#atkLeadLine'))
    g = ev("""() => { const r = document.querySelector('.atk-row[data-row="k5"]'), b = r.getBoundingClientRect(), t = r.querySelector('.atk-row-text').getBoundingClientRect(), i = r.querySelector('.atk-tile').getBoundingClientRect();
      return [t.right <= i.left + 1, Math.round(i.height) === Math.round(b.height), r.scrollWidth <= r.clientWidth]; }""")
    ok(f'the words keep to their side of the tile, which is as tall as the row ({g})', all(g), g)
    pg.screenshot(path=str(SHOTS / 'test112_clash.png'))
    pg.click('[data-key="go-k5"]'); pg.wait_for_timeout(250)
    f = files('^t3/go-')
    ok('Settle it that way asks the watcher, naming only the attack and the task', len(f) == 1 and set(f[0]) == {'app', 'kind', 'version', 'id', 'at', 'attack', 'key'} and (f[0]['kind'], f[0]['attack'], f[0]['key']) == ('t3-attack-go', 'aX', 'k5'), f)
    ok('and says so at once', row('k5')['word'] == 'Going on' and row('k5')['act'] is None and not has('.atk-btn-dot'), row('k5'))
    watch({'k1': 'merged', 'k2': 'trying', 'k3': 'done', 'k4': 'merging', 'k5': 'trying'}, extra=V1, merge=MERGING, line=['k3'])
    ok('Claude at it: tried like any', row('k5')['word'] == 'Trying it out', row('k5'))
    watch({'k1': 'merged', 'k2': 'trying', 'k3': 'done', 'k4': 'merging', 'k5': 'clash'}, extra={**V1, 'k5': {'with': 'Draw the beds on a grid', 'why': 'Both want the same corner.'}}, merge=MERGING, line=['k3'])
    r = row('k5')
    ok('one Claude cannot settle says so, and where to say what you want, with no button', r['then'] == 'Claude can\u2019t settle it by itself: say what you want in its conversation.' and r['act'] is None and r['tone'] == 't-ask', r)
    pg.screenshot(path=str(SHOTS / 'test112_yours.png'))
    watch({'k1': 'merged', 'k5': 'clash'}, extra=V1)
    ok('one with no words from Claude still says what it is', row('k5')['why'] == 'The two want opposite things.' and text('#atkLeadLine').endswith('Publish the app clashes with what\u2019s merged.'), (row('k5'), text('#atkLeadLine')))
    watch({'k1': 'merged', 'k5': 'stopped'}, extra={**V1, 'k5': {'why': 'Its turn ended without saying whether it fits with what is merged.'}})
    ok('a try that stopped has Carry on, as any', row('k5')['word'] == 'Stopped' and row('k5')['act'] == 'Carry on', row('k5'))
    Q = lambda n: {'back': ev('() => Date.now()') + n}
    watch({'k1': 'merged', 'k5': 'stopped'}, extra={**V1, 'k5': Q(3600000)})
    ok('out of usage in it asks nothing', row('k5')['word'] == 'Out of usage' and row('k5')['act'] is None and not has('.atk-btn-dot'), row('k5'))

    # ---------- a try that ends well is nothing to hear of ----------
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
    session('working', T0 - 1500); watch({'k1': 'merged', 'k2': 'trying'}, extra={**V1, 'k2': D})
    ok('Claude at the try shows as at work', ev(f"() => ClaudeWork.mapStatus(getProject('{gp}')).working") == 1)
    session('done', T0 - 1000, reply='It fits.')
    ok('its turn over, before the watcher has read what it wrote: nothing is told', told() == {'tick': 0, 'news': 0, 'heard': 1, 'title': False}, told())
    watch({'k1': 'merged', 'k2': 'done'}, extra={**V1, 'k2': {**D, 'triedAt': T0}}, line=['k2']); ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(150)
    ok('it fits, and nothing is told', told() == {'tick': 0, 'news': 0, 'heard': 1, 'title': False}, told())
    session('done', now() + 20000, reply='Yes, it saves as JSON.')
    ok('a talk with Claude there after that is told as any', told()['tick'] == 1 and told()['news'] == 1, told())
    session('working', now() + 21000); watch({'k1': 'merged', 'k2': 'trying'}, extra={**V1, 'k2': {**D, 'triedAt': T0}}); n = told()['heard']; session('done', now() + 22000, reply='The two disagree.')
    ok('a try that ends is quiet until it is known how', told()['tick'] == 0 and told()['heard'] == n, told())
    watch({'k1': 'merged', 'k2': 'clash'}, extra={**V1, 'k2': {**D, 'triedAt': T0, 'with': 'Draw the beds on a grid', 'why': 'x'}}); ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(150)
    ok('two tasks that disagree: told, the tick, the chime and the news', told()['tick'] == 1 and told()['heard'] == n + 1 and told()['news'] == 1, told())

    # ---------- a watcher from before ----------
    ok('with this watcher Settings, Links has nothing more to say', 'Run the T3 setup again' not in ev("() => T3.watchWords()"))
    watch({'k1': 'merged'}, extra=V1, trying=0)
    ok('one from before it: Settings, Links says to run the T3 setup again, and why', ev("() => T3.watchWords()").endswith(' Run the T3 setup again, and in an attack each finished task is tried early with what is merged.'), ev("() => T3.watchWords()"))
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
