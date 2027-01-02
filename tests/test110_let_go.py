"""Pass 110: a task let go of in a running attack, and the attack stopped, from the city (1.0.21, his task "Let go of a task
in a running attack, or stop the whole attack": "I want to take a task out of a running attack so the rest merge and get
pushed, only when I say so, and a Stop that ends the whole attack."). Let go sits on the task's own row, beside what moves
it along on one that waits on you, and while it is pointed at on one at work; Stop the attack sits on the line over the
rows. Each asks first in its place, saying what comes of it, and is asked of the watcher as t3/let-<id>.json. A task let go
of says on its rows, in its panel and in the Attack panel that work waits on a branch, and how old it is, until that branch
is merged or gone; picked again it goes on from there. A stopped attack throws no party and says nothing was pushed. Played
with the Claude folder held in memory and the watcher's file written by hand; the watcher's side is test109's."""
import json
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, SHOTS, TEST_CITY, open_settings, close_settings, ready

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
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }]; } };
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
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t110')) { sessionStorage.setItem('nc-t110', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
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
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    toast = lambda: ev("() => document.querySelector('#toast').textContent.replace(/\\s+/g, ' ')")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    left = lambda t: ev(f"() => {task(t)}.left || null")
    W = {'letting': 1, 'env': 'env-1'}
    def watch(attacks=None, threads=None, wait=250, **kw):
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.17', 'threads': threads or [], 'attacking': 1, 'going': 1, **W,
             'attacks': attacks or [], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw}
        ev("(d) => window.__subput('t3/watch.json', d)", d); ev("() => T3.readWatch()"); pg.wait_for_timeout(wait)
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    ev("() => { window.__party = []; const f = Celebrate.attackParty; Celebrate.attackParty = (p, a) => { window.__party.push(a.id); return f(p, a); }; }")
    ok('no row says work waits on a branch before any does', not ev("() => document.querySelector('.left-mark')"))

    # ---------- an attack on all five ----------
    keys = {T1: 'k1', T2: 'k2', T3t: 'k3', T4: 'k4', T5: 'k5'}
    def record(aid, ks, ago=38):
        ev(f"""([id, ks, ago]) => {{ const p = getProject('{gp}'), now = Date.now(); p.attacks = [...(p.attacks || []), {{ id, at: now - ago * 60000, folder: {json.dumps(FOLDER)},
          tasks: Object.entries(ks).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '' }})) }}];
          for (const [t, k] of Object.entries(ks)) p.todos.find(x => x.text === t).threads = [{{ id: 'mcp:th-' + k, env: 'env-1', agent: 'Opus 5.6', kind: 'build', title: t, at: now, last: now }}];
          changed(p, {{ touch: false }}); }}""", [aid, ks, ago])
    record('aX', keys)
    def view(states, line=(), state='running', merge=None, extra=None, aid='aX', ks=keys, **more):
        ts = [{'key': k, 'title': t, 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, 'state': states.get(k, 'working'), **(extra or {}).get(k, {})} for t, k in ks.items()]
        return {'id': aid, 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': 0, 'state': state, 'env': 'env-1', 'line': list(line), 'merge': merge or {}, 'finish': {}, 'tasks': ts, **more}
    row = lambda k: ev(f"""() => {{ const r = document.querySelector('.atk-row[data-row="{k}"]'), q = s => {{ const e = r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}, l = r.querySelector('.atk-let');
      return {{ tone: [...r.classList].find(c => /^t-/.test(c)), word: q('.atk-state'), sub: q('.atk-tile-sub'), why: q('.atk-state-why'), act: q('.atk-act'), let: !l ? null : getComputedStyle(l).opacity === '1' ? 'shown' : 'pointed' }}; }}""")
    line = lambda: text('#atkLeadLine')
    STUCK = {'thread': 'mcp:merge', 'state': 'stuck', 'current': 'k5', 'why': 'Your folder has a change that is not mine.', 'dirty': 1}
    ST = {'k1': 'merged', 'k2': 'waiting', 'k3': 'working', 'k4': 'stopped', 'k5': 'merging'}
    EX = {'k2': {'why': 'Which file format?'}, 'k4': {'why': 'API Error: 529 Overloaded'}, 'k1': {'version': '1.0.1'}}
    ev(f"() => {{ Attack.open(); }}"); watch([view(ST, merge=STUCK, extra=EX)]); pg.mouse.move(1400, 20); pg.wait_for_timeout(150)
    ok('Let go waits for the pointer on every row, also on those that wait on you, whose own buttons show', [row(k)['let'] for k in ('k2', 'k4', 'k5')] == ['pointed'] * 3 and row('k4')['act'] == 'Carry on', [row(k) for k in ('k2', 'k4', 'k5')])
    ok('on one at work only while it is pointed at, and on a merged one not at all', row('k3')['let'] == 'pointed' and row('k1')['let'] is None, (row('k3'), row('k1')))
    pg.hover('.atk-row[data-row="k3"]'); pg.wait_for_timeout(100)
    x = ev("""() => { const r = document.querySelector('.atk-row[data-row="k3"]'), l = r.querySelector('.atk-let').getBoundingClientRect(), t = r.querySelector('.atk-tile').getBoundingClientRect(), a = r.getBoundingClientRect(), n = r.querySelector('.atk-row-title').getBoundingClientRect();
      return { in: l.top >= a.top && l.bottom <= a.bottom && l.right <= t.left, clear: l.left > n.left + 60, h: Math.round(a.height) }; }""")
    ok(f'there it sits in the row, clear of its tile and its title ({x})', row('k3')['let'] == 'shown' and x['in'] and x['clear'] and x['h'] < 62, x)
    pg.screenshot(path=str(SHOTS / 'test110_rows.png'))

    # ---------- ticked off while it waits on you, with work on its branch ----------
    tick = lambda t, off=False: (ev(f"() => {{ const p = getProject('{gp}'); {'untickTask' if off else 'tickTask'}(p, {task(t)}); changed(p); }}"), pg.wait_for_timeout(200))
    asked = lambda: [(b['branch'], b['base']) for f in files('^t3/attack-check') for b in f['branches']]
    B = lambda there, work, br='attack/x-k2': [{'folder': FOLDER, 'branch': br, 'there': there, 'work': work}]
    pg.mouse.move(1400, 20); before = row('k2'); ok('before the tick nothing is asked of its branch', asked() == [], asked())
    tick(T2); a = row('k2')
    ok('ticked off: its row says so at once in place of what Claude asked, with Let go in view', a['word'] not in (None, before['word']) and a['why'] not in (None, before['why']) and a['let'] == 'shown' and a['tone'] == 't-ask' and a['sub'] is None, (before, a))
    ok('what is on its branch is asked of the watcher at once', asked() == [('attack/x-k2', 'main')], asked())
    watch([view(ST, merge=STUCK, extra=EX)], branches=B(True, 3)); c = row('k2')
    ok('with work there it says that too, and the leader with it', c['word'] == a['word'] and c['sub'] == SOME and c['why'] not in (None, a['why'], before['why']) and c['let'] == 'shown', (a, c))
    ok('one Let go, under its words and not beside its title', ev("""() => { const r = document.querySelector('.atk-row[data-row="k2"]'), l = r.querySelectorAll('.atk-let'); return l.length === 1 && !!l[0].closest('.atk-acts') && l[0].getBoundingClientRect().top >= r.querySelector('.atk-state-why').getBoundingClientRect().bottom; }"""))
    ok('its tile counts from the tick, not from when Claude asked', ev(f"() => {{ {task(T2)}.doneAt = Date.now() - 7 * 60000; Attack.refresh(); return document.querySelector('.atk-row[data-row=\"k2\"] .atk-for').textContent; }}").startswith('7'))
    watch([view(ST, merge=STUCK, extra=EX)]); ok('the last answer is kept while none comes', row('k2')['why'] == c['why'], row('k2'))
    pg.screenshot(path=str(SHOTS / 'test110_ticked.png'))
    watch([view({**ST, 'k5': 'working'}, extra=EX)], branches=B(True, 3)); tick(T4); d4 = row('k4')
    ok('one that stopped has Let go in the place of Carry on', d4['let'] == 'shown' and ev("() => document.querySelectorAll('.atk-row[data-row=\"k4\"] .atk-acts button').length") == 1 and d4['act'] != 'Carry on', d4); tick(T4, off=True)
    w3 = row('k3')
    tick(T3t); ok('one at work is as it was, ticked off or not', row('k3') == w3 and ('attack/x-k3', 'main') not in asked(), row('k3')); tick(T3t, off=True)
    ev("() => { [...document.querySelectorAll('.atk-see button')].find(b => b.dataset.key.startsWith('see-pictures')).click(); }"); pg.wait_for_timeout(200)
    k2 = '.atk-card[data-row="k2"] '
    ok('its card has both too', text(k2 + '.atk-state-why') == c['why'] and has(k2 + '.atk-acts .atk-let') and not has('.atk-card[data-row="k3"] .atk-let'), text(k2))
    pg.click(k2 + '.atk-let'); pg.wait_for_timeout(150); ok('pressed there, it asks there', has(k2 + '.atk-sure') and ev("() => document.activeElement.dataset.key") == 'sure-k2')
    pg.screenshot(path=str(SHOTS / 'test110_ticked_card.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100); ok('and Esc takes it back', not has('.atk-sure') and ev("() => Attack.shown() && document.activeElement.dataset.key") == 'let-k2')
    ev("() => { [...document.querySelectorAll('.atk-see button')].find(b => b.dataset.key.startsWith('see-list')).click(); }"); pg.wait_for_timeout(150)
    watch([view(ST, merge=STUCK, extra=EX)], branches=B(False, 0)); ok('its branch empty, or gone, it says no work is there', row('k2')['why'] == a['why'] and row('k2')['sub'] is None, row('k2'))
    watch([view(ST, merge=STUCK, extra=EX, one={'branch': 'attack/its-own'})], branches=B(True, 3)); pg.wait_for_timeout(200); ev("() => Attack.kit.askChecks()"); pg.wait_for_timeout(200)
    ok('an attack on a branch of its own: work there is what that branch does not have', asked() == [('attack/x-k2', 'attack/its-own')], asked())
    tick(T2, off=True); watch([view(ST, merge=STUCK, extra=EX)], branches=B(True, 3)); pg.mouse.move(1400, 20); ev("() => document.activeElement.blur()"); pg.wait_for_timeout(120)      # one with the focus is in view too
    ok('the tick undone, its row is as it was', row('k2') == before, (before, row('k2')))
    ev(f"() => {{ const x = getProject('{gp}').attacks.at(-1).tasks.find(y => y.key === 'k2'); window.__id = x.id; x.id = 'gone'; Attack.refresh(); }}"); g2 = row('k2')
    ok('one not in the building any more says that, with Let go in view', g2['let'] == 'shown' and g2['sub'] == SOME and g2['word'] not in (before['word'], c['word'], None) and not has('.atk-row[data-row="k2"] button.atk-row-title'), g2)
    ev(f"() => {{ getProject('{gp}').attacks.at(-1).tasks.find(y => y.key === 'k2').id = window.__id; Attack.refresh(); }}")
    quiet(); watch([view(ST, merge=STUCK, extra=EX)]); pg.evaluate("() => window.__sub.delete('t3/attack-check.json')"); pg.mouse.move(1400, 20); pg.wait_for_timeout(120)

    # ---------- letting go of one that waits on you ----------
    pg.click('[data-key="let-k2"]'); pg.wait_for_timeout(150)
    ok('it asks first, in its row, saying what comes of it', texts('.atk-sure button') == [SOME, 'Not yet'], text('.atk-sure'))
    ok('with the focus on Let it go, and nothing asked yet', ev("() => document.activeElement.dataset.key") == 'sure-k2' and not files('^t3/let-'))
    pg.screenshot(path=str(SHOTS / 'test110_sure.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(120)
    ok('Esc puts the question away, the panel staying, the focus back on Let go', not has('.atk-sure') and ev("() => Attack.shown() && document.activeElement.dataset.key") == 'let-k2', ev("() => document.activeElement.dataset.key"))
    pg.click('[data-key="let-k3"]', force=True); pg.wait_for_timeout(120)
    pg.click('[data-key="let-k5"]'); pg.wait_for_timeout(120)
    ok('one whose merge is stuck: its merge is taken back out of your folder; one question at a time', texts('.atk-sure p') == [SOME], texts('.atk-sure p'))
    pg.click('[data-key="not-k5"]'); pg.click('[data-key="let-k2"]'); pg.click('[data-key="sure-k2"]'); pg.wait_for_timeout(250)
    f = files('^t3/let-')
    ok('Let it go asks the watcher, naming only the attack and the task', len(f) == 1 and set(f[0]) == {'app', 'kind', 'version', 'id', 'at', 'attack', 'key', 'do'} and f[0]['kind'] == 't3-attack-let' and (f[0]['do'], f[0]['attack'], f[0]['key']) == ('let', 'aX', 'k2'), f)
    ok('its row says so at once', row('k2')['word'] == 'Letting go' and row('k2')['let'] is None and not has('.atk-sure'), row('k2'))
    watch([view({**ST, 'k2': 'letting'}, merge=STUCK, extra={k: v for k, v in EX.items() if k != 'k2'})])
    ok('and goes on saying so while Claude stops there', row('k2')['word'] == 'Letting go' and row('k2')['tone'] == 't-work', row('k2'))
    now = ev('() => Date.now()')
    LET = {'k2': {'letAt': now, 'work': 2}}
    watch([view({**ST, 'k2': 'let'}, merge=STUCK, extra={**EX, **LET})])
    ok('let go of: its row says so, and that its branch keeps the work', row('k2') == {'tone': 't-let', 'word': 'Let go', 'sub': SOME, 'why': None, 'act': None, 'let': None}, row('k2'))
    ok('its task knows where its work is', left(T2) == {'branch': 'attack/x-k2', 'base': 'main', 'folder': FOLDER, 'env': 'env-1', 'thread': 'mcp:th-k2', 'at': now, 'work': 2}, left(T2))
    ok('the attack counts the four it still has', text('#btnAttack .atk-btn-count') == '1/4' and '1 of 4 merged' in ev("() => document.querySelector('#btnAttack').title"), text('#btnAttack'))
    ok('the attack no longer has it', not ev(f"() => Attack.has({task(T2)})") and ev(f"() => Attack.has({task(T3t)})"))
    pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    pg.screenshot(path=str(SHOTS / 'test110_let.png'))

    # a merge taken back, and where that waits
    TAKE = lambda st, **o: {'thread': 'mcp:merge', 'state': st, 'current': 'k5', **o}
    st5 = {**ST, 'k2': 'let', 'k5': 'letting'}
    watch([view(st5, merge=TAKE('taking'), extra={**EX, **LET})])
    ok('a merge being taken back says so', row('k5')['word'] == 'Letting go', row('k5'))
    watch([view(st5, merge=TAKE('stuck', why='One change could be yours.'), extra={**EX, **LET})])
    ok('stuck there it waits on you, with why and Carry on', row('k5') == {'tone': 't-ask', 'word': SOME, 'sub': None, 'why': 'One change could be yours.', 'act': 'Carry on', 'let': None}, row('k5'))

    # the last one that waits, and nothing left behind it
    watch([view({'k1': 'merged', 'k2': 'let', 'k3': 'merged', 'k4': 'stopped', 'k5': 'merged'}, extra={**EX, **LET})])
    pg.click('[data-key="let-k4"]'); pg.wait_for_timeout(120)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
    quiet(); ev("() => { window.__party = []; }")
    L4 = {'k4': {'letAt': now, 'work': 0}}
    watch([view({'k1': 'merged', 'k2': 'let', 'k3': 'merged', 'k4': 'let', 'k5': 'merged'}, state='finished', ended=now, pushed=True, extra={'k1': EX['k1'], **LET, **L4})])
    ok('its street party is thrown, as for any', ev("() => window.__party") == ['aX'])
    past = ev("() => [...document.querySelectorAll('.atk-over .atk-row')].map(r => [r.querySelector('.atk-row-title').textContent, r.querySelector('.atk-state').textContent, (r.querySelector('.atk-tile-sub') || {}).textContent || ''])")
    ok('its rows say which were let go of, and where work waits, under what is merged', [r[0] for r in past[3:]] == [T2, T4] and past[3][1:] == ['Let go', SOME] and past[4][1:] == ['Let go', ''], (past, text('.atk-over > .atk-since')))
    a = ev(f"() => JSON.parse(JSON.stringify(sanitizeProjects([getProject('{gp}')])[0].p))")
    ok('it is read back as kept', a['attacks'][-1]['tasks'][1]['let'] == now and [t for t in a['todos'] if t['text'] == T2][0]['left']['work'] == 2, a['attacks'][-1])
    b2 = ev(f"""() => {{ const p = JSON.parse(JSON.stringify(getProject('{gp}'))), t = p.todos.find(x => x.text === {json.dumps(T2)}); return [{{ ...t.left, branch: 'main' }}, {{ ...t.left, at: 'x' }}, 'x', null].map(l => {{ t.left = l; return sanitizeProjects([p])[0].p.todos.find(x => x.text === {json.dumps(T2)}).left || null; }}); }}""")
    ok('nothing that is not one is read', b2 == [None] * 4, b2)

    # ---------- the reminder on its task ----------
    ev(f"() => {{ {task(T2)}.left.at = Date.now() - 12 * 86400000; Attack.close(); }}")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    rowsel = f'li.task[data-id="{tid(T2)}"]'
    ok('on its row in the building: work waiting on a branch, and how old', '12 days' in text(rowsel + ' .left-mark'), text(rowsel))
    ok('only there: one let go of with nothing on its branch says nothing', len(texts('li.task .left-mark')) == 1, texts('li.task .left-mark'))
    g = ev(f"""() => {{ const r = document.querySelector({json.dumps(rowsel)}), m = r.querySelector('.left-mark').getBoundingClientRect(), t = r.querySelector('.task-title').getBoundingClientRect(), n = document.querySelector('li.task[data-id="{tid(T1)}"] .task-title').getBoundingClientRect();
      return [m.top >= t.bottom - 2, Math.abs(m.left - t.left), Math.abs(t.left - n.left)]; }}""")
    ok(f'under its title, in line with it, the title where every title is ({g})', g[0] and g[1] < 3 and g[2] < 1, g)
    pg.screenshot(path=str(SHOTS / 'test110_building.png'))
    c = files('^t3/attack-check')[0]
    ok('opening the building asks the watcher after its branch', c['branches'] == [{'folder': FOLDER, 'branch': 'attack/x-k2', 'base': 'main'}, {'folder': FOLDER, 'branch': 'attack/x-k4', 'base': 'main'}], c)
    pg.click(rowsel + ' .task-title'); pg.wait_for_timeout(300)
    ok('its panel says it too, with the branch', 'attack/x-k2' in text('.pv-task-left'), text('.pv-task-left'))
    pg.screenshot(path=str(SHOTS / 'test110_panel.png'))
    ok('a copy for Claude says where the work is', 'attack/x-k2' in ev(f"() => taskForClaude(getProject('{gp}'), {task(T2)})") and FOLDER in ev(f"() => taskForClaude(getProject('{gp}'), {task(T2)})"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ev("() => AllTasks.open()"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(SHOTS / 'test110_all.png'))
    ev("() => AllTasks.close(false)")
    ev(f"() => {{ setPin(getProject('{gp}'), {task(T2)}, true); MapView.select('{gp}'); }}"); pg.wait_for_timeout(500)
    ok('and as its mark alone on the status card', ev(f"() => {{ const m = document.querySelector('.b-todos li[data-id=\"{tid(T2)}\"] .left-mark'); return m && [m.textContent, m.getAttribute('aria-label')]; }}") == ['', SOME])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    B = lambda there, work, br='attack/x-k2': [{'folder': FOLDER, 'branch': br, 'there': there, 'work': work}]
    watch(branches=B(True, 5)); ok('Claude gone on there by itself: the count follows', left(T2)['work'] == 5, left(T2))
    watch(branches=B(False, 0), env='env-other'); ok('another PC, where the branch never was, changes nothing', left(T2)['work'] == 5)
    ev(f"() => tickTask(getProject('{gp}'), {task(T2)})"); ok('ticked off, it says nothing more', not ev(f"() => leftWork({task(T2)})")); ev(f"() => untickTask(getProject('{gp}'), {task(T2)})")

    # ---------- picked in the next attack ----------
    watch(); ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', [{task(T2)}.id, {task(T4)}.id, {task(T3t)}.id]); }}"); pg.wait_for_timeout(250)
    pg.screenshot(path=str(SHOTS / 'test110_pick.png'))
    ev(f"() => {{ {task(T4)}.threads = []; }}")
    pg.click('#atkGo'); pg.wait_for_timeout(400)
    d = [x for x in files('^t3/attack-') if x['kind'] == 't3-attack'][0]; ts = {t['title']: t for t in d['tasks']}
    ok('it goes on from that work: its branch, and the conversation whose copy it is', ts[T2]['left'] == 'attack/x-k2' and ts[T2]['thread'] == 'mcp:th-k2' and ts[T2]['branch'] != 'attack/x-k2' and ts[T2]['branch'].startswith('attack/'), {k: v for k, v in ts[T2].items() if k != 'message'})
    ok('one whose conversation is gone from the task takes its branch with a new one', ts[T4]['left'] == 'attack/x-k4' and ts[T4]['thread'] == '' and ts[T4]['branch'] != 'attack/x-k4', {k: v for k, v in ts[T4].items() if k != 'message'})
    ok('one with nothing left behind goes as before', 'left' not in ts[T3t] and ts[T3t]['thread'] == 'mcp:th-k3')
    ok('a branch that starts from one of the same day never takes its name', len(ts[T4]['branch'].split('-')) == len(ts[T3t]['branch'].split('-')) + 2 and all(__import__('re').match(r'^attack/[a-z0-9][a-z0-9-]{0,70}$', t['branch']) for t in ts.values()), [t['branch'] for t in ts.values()])
    aid = d['attack']; rec = lambda: ev(f"() => getProject('{gp}').attacks.find(a => a.id === '{aid}')")
    ev("([id, d]) => { window.__sub.delete('t3/attack-' + id + '.json'); window.__subput('t3/' + id + '.done.json', { app: 'nullovation-city', kind: 't3-sent', version: 1, id, ...d }); }",
       [d['id'], {'ok': True, 'attack': aid, 'env': 'env-1', 'base': 'main', 'tasks': [{'key': ts[T2]['key'], 'ok': True, 'thread': 'mcp:th-k2', 'branch': 'attack/x-k2'},
                 {'key': ts[T4]['key'], 'ok': True, 'thread': 'mcp:new', 'branch': ts[T4]['branch']}, {'key': ts[T3t]['key'], 'ok': True, 'thread': 'mcp:th-k3', 'branch': ts[T3t]['branch']}]}])
    pg.wait_for_timeout(1500)
    ok('its record keeps the branch each is on', [t['branch'] for t in rec()['tasks']] == [ts[t['title']]['branch'] if t['title'] != T2 else 'attack/x-k2' for t in rec()['tasks']], rec())
    ok('while the attack works on it, its task says nothing of a branch left behind', not ev(f"() => leftWork({task(T2)})") and left(T2) is not None)
    n2 = {T2: ts[T2]['key'], T3t: ts[T3t]['key'], T4: ts[T4]['key']}
    def view2(states, extra=None, **o):
        v = view({n2[t]: s for t, s in states.items()}, aid=aid, ks=n2, extra={n2[t]: e for t, e in (extra or {}).items()}, **o)
        for t in v['tasks']: t['branch'] = next(x['branch'] for x in rec()['tasks'] if x['key'] == t['key'])
        return v
    watch([view2({T2: 'merged', T3t: 'working', T4: 'working'}, extra={T2: {'version': '1.0.2'}})])
    ok('merged, nothing waits on a branch any more', left(T2) is None, left(T2))

    # ---------- stopping it ----------
    quiet(); ev("() => { window.__party = []; for (const k of [...window.__sub.keys()]) if (k.startsWith('t3/let-')) window.__sub.delete(k); }")
    pg.click('[data-key="stop"]'); pg.wait_for_timeout(150)
    ok('Stop asks first, saying what stays', texts('.atk-sure button') == ['Stop it', 'Not yet'] and not has('.atk-stop'), text('.atk-sure'))
    pg.screenshot(path=str(SHOTS / 'test110_stop.png'))
    pg.click('[data-key="not-stop"]'); pg.wait_for_timeout(120)
    ok('Not yet puts it away', has('.atk-stop') and not files('^t3/let-') and ev("() => document.activeElement.dataset.key") == 'stop')
    pg.click('[data-key="stop"]'); pg.click('[data-key="sure-stop"]'); pg.wait_for_timeout(250)
    f = files('^t3/let-')
    ok('Stop it asks the watcher for the whole attack', len(f) == 1 and f[0]['do'] == 'stop' and f[0]['attack'] == aid and 'key' not in f[0], f)
    ok('at once: the rows say Stopping, but for the merged one', [row(n2[t])['word'] for t in (T2, T3t, T4)] == ['Merged, 1.0.2', 'Stopping', 'Stopping'], (texts('.atk-state'), text('.atk-stopping')))
    ok('with nothing more to press or add', not has('.atk-stop') and not has('.atk-let') and not has('.atk-add') and not has('[data-key="add"]'))
    S = {'state': 'stopping', 'stop': {'at': now}}
    watch([view2({T2: 'merged', T3t: 'working', T4: 'working'}, extra={T2: {'version': '1.0.2'}}, merge={'thread': 'mcp:merge', 'state': 'taking', 'current': n2[T4]}, **S)])
    ok(f'a merge half done: Claude puts your folder back first ({line()})', has('.atk-stopping .atk-open') and 'stopping' in ev("() => document.querySelector('#btnAttack').title"), (text('.atk-stopping'), line()))
    pg.screenshot(path=str(SHOTS / 'test110_stopping.png'))
    watch([view2({T2: 'merged', T3t: 'working', T4: 'working'}, extra={T2: {'version': '1.0.2'}}, **{**S, 'stop': {'at': now, 'why': 'T3 did not stop Claude: refused'}})])
    ok('T3 refusing says so', text('.atk-stopping') == 'Stopping: T3 did not stop Claude: refused.', text('.atk-stopping'))
    quiet()
    watch([view2({T2: 'merged', T3t: 'let', T4: 'let'}, extra={T2: {'version': '1.0.2'}, T3t: {'letAt': now, 'work': 1}, T4: {'letAt': now, 'work': 4}}, state='finished', ended=ev('() => Date.now()'), stopped=True, dirty=2)])
    ok('no street party for it', ev("() => window.__party") == [])
    h = text('.atk-over')
    pg.click('.atk-t.t-new'); pg.wait_for_timeout(150)
    ev(f"() => Attack.openOn(getProject('{gp}'))"); pg.wait_for_timeout(150)
    ok('both tasks say work waits on a branch', [left(t)['work'] for t in (T3t, T4)] == [1, 4] and len(texts('.atk-task .left-mark')) == 2, texts('.atk-task .left-mark'))
    pg.screenshot(path=str(SHOTS / 'test110_stopped.png'))
    ok('it is read back as stopped', ev(f"() => sanitizeProjects([getProject('{gp}')])[0].p.attacks.at(-1).stopped === true && sanitizeProjects([getProject('{gp}')])[0].p.attacks.at(-1).dirty === 2"))

    # ---------- a watcher from before, and T3 closed ----------
    record('aZ', {T1: 'z1', T5: 'z2'}, ago=3); ev("() => Attack._test.show('aZ')"); za = lambda **o: view({'z1': 'waiting', 'z2': 'working'}, aid='aZ', ks={T1: 'z1', T5: 'z2'}, **o)
    ev("() => { for (const k of [...window.__sub.keys()]) if (k.startsWith('t3/let-')) window.__sub.delete(k); }")
    watch([za()], letting=0); quiet(); pg.click('[data-key="let-z1"]'); pg.click('[data-key="sure-z1"]'); pg.wait_for_timeout(200)
    ok('a watcher from before 1.0.21: it says to run the T3 setup again, and nothing is written', bool(toast().strip()) and not files('^t3/let-'), toast())
    watch([za()], running=False); quiet(); pg.click('[data-key="stop"]'); pg.click('[data-key="sure-stop"]'); pg.wait_for_timeout(200)
    ok('T3 closed: it says so', bool(toast().strip()) and not files('^t3/let-'), toast())

    # one let go of and taken up again in the same attack shows once
    watch([za()]); ev(f"""() => {{ const a = getProject('{gp}').attacks.at(-1); a.tasks[0].let = Date.now(); a.tasks.push({{ ...a.tasks[0], key: 'z3', branch: 'attack/x-z3' }}); delete a.tasks[2].let; }}""")
    v = za(); v['tasks'] = [{**v['tasks'][0], 'state': 'let', 'letAt': now, 'work': 1}, v['tasks'][1], {**v['tasks'][0], 'key': 'z3', 'branch': 'attack/x-z3', 'state': 'working'}]; watch([v])
    ok('one let go of and taken up again in the same attack is there once', ev("() => [...document.querySelectorAll('.atk-row:not(.atk-last)')].map(r => r.dataset.row)") == ['z2', 'z3'] and text('#btnAttack .atk-btn-count') == '0/2', ev("() => [...document.querySelectorAll('.atk-row:not(.atk-last)')].map(r => r.dataset.row)"))
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
