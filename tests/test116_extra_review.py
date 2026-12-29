"""Pass 116: Extra review, as the city shows it (1.0.24, his task "Add Extra review to an attack": "A checkbox beside the
Attack button, one for the whole attack ... The rest is a report I can turn into tasks, and it names the few places in the
code worth reading myself."). The box and what the reviews run on, kept on the building and sent with the attack; a task
being reviewed, being fixed, and one whose review stopped, on its row; the report on the row, in the task's panel, in Past
attacks and once in News as the attack ends, with its picture from the Claude folder and what is left turned into tasks;
the box in a running attack. Played with the Claude folder held in memory and the watcher's file written by hand; the
watcher's side is test115's."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, close_settings, until, large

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
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t116')) { sessionStorage.setItem('nc-t116', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200); pg.evaluate("() => News._test.whole(true)")
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    KEYS = {'Draw the beds on a grid': 'k1', 'Save a plan as a file': 'k2', 'Add plant icons': 'k3', 'Tune the watering reminders': 'k4', 'Publish the app': 'k5'}
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    ON = {'going': 1, 'letting': 1, 'using': 1, 'trying': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'waving': 1, 'stopping': 1, 'chats': 1, 'env': 'env-1'}
    def watch(states, extra=None, merge=None, line=(), att=None, **kw):
        ts = [{'key': k, 'title': t, 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, 'state': states.get(k, 'working'), **(extra or {}).get(k, {})} for t, k in KEYS.items()]
        a = {'id': 'aX', 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': 0, 'state': 'running', 'env': 'env-1', 'line': list(line), 'merge': merge or {'thread': 'mcp:merge', 'state': 'idle'}, 'finish': {}, 'tasks': ts, 'review': True, 'reviewer': {'model': 'claude-opus-5-6', 'effort': 'high'}, **(att or {})}
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.17', 'threads': [], 'attacking': 1, **ON,
            'attacks': [a], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    row = lambda k: ev(f"""() => {{ const r = document.querySelector('.atk-row[data-row="{k}"]'), q = s => {{ const e = r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }};
      return {{ tone: [...r.classList].find(c => /^t-/.test(c)), word: q('.atk-state'), sub: q('.atk-tile-sub'), why: q('.atk-state-why:not(.atk-state-then)'), then: q('.atk-state-then'), act: q('.atk-act') }}; }}""")
    # ---------- the box beside Attack ----------
    def idle(**kw):
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.17', 'threads': [], 'attacking': 1, **ON,
            'attacks': [], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw}); ev("() => T3.readWatch()"); pg.wait_for_timeout(250)
    idle(); ev("() => { Attack.open(); }"); pg.click(f'[data-key="b-{gp}"]'); pg.wait_for_timeout(200)
    box = lambda: ev("() => { const e = document.querySelector('#atkReview'); return e ? [e.checked, e.disabled, e.closest('label').textContent.trim(), !!e.closest('.atk-go-row')] : null; }")
    plan = lambda: ev(f"() => getProject('{gp}').attackPlan || {{}}")
    ok('Extra review is a box beside Attack, off until ticked', box() == [False, False, 'Extra review', True] and not has('[data-key="ag-review"]'), box())
    pg.click('[data-key="more-extra"]'); pg.wait_for_timeout(80)
    ok('the i beside it says what it does and that it uses more of your usage', 'a second Claude that never saw the work reads it and uses it' in text('.atk-says') and 'your usage goes faster' in text('.atk-says'), text('.atk-says'))
    pg.click('[data-key="more-extra"]')
    pg.click('#atkReview'); pg.wait_for_timeout(100)
    ok('ticked, it is kept on the building, with what the reviews run on beside the merges\'', box()[0] and plan().get('review') is True and has('[data-key="ag-review"]') and ev("() => document.activeElement.id") == 'atkReview', plan())
    pg.click('[data-key="ag-review"]'); pg.wait_for_timeout(100)
    pg.click('.atk-foot .atk-agents [data-key^="al-"]:has-text("Claude Opus 5.6")'); pg.wait_for_timeout(100)
    ok('a model of its own picked for them, beside the merges', plan()['reviewer']['model'] == 'claude-opus-5-6' and 'merge' not in plan() and text('[data-key="ag-review"]').startswith('Opus 5.6'), plan())
    ev("() => { const b = document.querySelector('[data-key=\"ag-review\"]'); if (b.getAttribute('aria-expanded') === 'true') b.click(); }"); pg.wait_for_timeout(100)
    for t in KEYS: pg.check(f'.atk-task:has-text("{t}") input.cb')
    ev("() => { const v = document.querySelector('#attackView'); v.scrollTop = 0; }"); pg.mouse.move(1400, 20)
    pg.screenshot(path=str(SHOTS / 'test116_box.png'))
    pg.click('#atkGo'); pg.wait_for_timeout(300)
    d = [f for f in files('^t3/attack-[^/]*$') if f.get('kind') == 't3-attack'][-1]; rec = lambda: ev(f"() => getProject('{gp}').attacks[getProject('{gp}').attacks.length - 1]")
    ok('the attack asks for it, once for all its tasks, on the model picked', d['review'] is True and d['reviewer']['model'] == 'claude-opus-5-6' and 'merge' not in d and all('review' not in t for t in d['tasks']), {k: v for k, v in d.items() if k != 'tasks'})
    ok('and the record says the attack is reviewed', rec().get('review') is True, rec())
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; Attack._test.pick('{gp}', []); }}")
    pg.wait_for_timeout(100)
    ok('the box stays as you left it for the next attack', box()[0] is True)
    idle(reviewing=0)
    ok('with a T3 setup from before it, it says to run it again, and Settings, Links does too', ev("() => { const b = document.querySelector('#atkReview'); return b.closest('label').title; }") == 'Run the T3 setup again first, in Settings, Links'
       and ev("() => T3.watchWords()").endswith(' Run the T3 setup again, and in an attack a second Claude can review each finished task.'), ev("() => T3.watchWords()"))
    ev(f"() => Attack._test.pick('{gp}', getProject('{gp}').todos.filter(t => !t.done).slice(0, 2).map(t => t.id))"); pg.wait_for_timeout(100)
    ok('and the foot says nothing is reviewed until then', text('#atkWhy') == 'Run the T3 setup again, in Settings, Links: until then nothing is reviewed.', text('#atkWhy'))
    n = len(files('^t3/attack-')); pg.click('#atkGo'); pg.wait_for_timeout(300)
    d = [f for f in files('^t3/attack-[^/]*$') if f.get('kind') == 't3-attack'][-1]
    ok('an attack started so asks for no review', 'review' not in d and 'review' not in rec(), list(d))

    # ---------- on the rows ----------
    ev(f"""(ks) => {{ const p = getProject('{gp}'), now = Date.now(); p.attacks = [{{ id: 'aX', at: now - 38 * 60000, folder: {json.dumps(FOLDER)},
      tasks: Object.entries(ks).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '' }})) }}]; changed(p, {{ touch: false }}); }}""", KEYS)
    ev(f"() => {{ const a = getProject('{gp}').attacks[0]; a.review = true; }}")
    PNG = "async () => { const c = document.createElement('canvas'); c.width = 900; c.height = 560; const x = c.getContext('2d'); x.fillStyle = '#8CC084'; x.fillRect(0, 0, 900, 560); x.fillStyle = '#7A4E3A'; for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) x.fillRect(70 + i * 200, 60 + j * 160, 160, 110); const b = await new Promise(r => c.toBlob(r, 'image/png')); window.__sub.set('t3/attack-aX/review-k1.png', { text: b, t: Date.now() }); }"
    ev(PNG)
    now = lambda: ev('() => Date.now()'); T0 = now()
    R1 = {'thread': 'mcp:rv-k1', 'at': T0 - 300000, 'fixedAt': T0 - 120000, 'picture': 'review-k1.png', 'tried': 'Opened a new plan, drew four beds and dragged one across the grid. It snapped into place each time.',
          'critical': [{'title': 'A bed dragged off the grid is lost', 'why': 'It disappears and cannot be brought back.'}, {'title': 'The grid hides the paths', 'why': 'You cannot see where to walk.', 'left': 'The paths are drawn over it.'}],
          'rest': [{'title': 'Undo for moving a bed', 'text': 'A bed moved by mistake has to be dragged back by hand.'}, {'title': 'A finer grid for herbs', 'text': 'Small pots take a whole square.'}, {'title': 'Say how big a square is'}],
          'read': [{'place': 'src/js/beds.js:120', 'why': 'Every plan is saved here. A mistake would lose one.'}, {'place': '../elsewhere.js', 'why': 'Outside the folder.'}]}
    V1 = {'k1': {'version': '1.0.1', 'review': R1}}
    RV = lambda k, **o: {'step': 'review', 'review': {'thread': 'mcp:rv-' + k}, **o}
    MERGING = {'thread': 'mcp:merge', 'state': 'merging', 'current': 'k1'}
    watch({'k1': 'merging', 'k2': 'reviewing', 'k3': 'reviewing', 'k4': 'fixing', 'k5': 'working'}, merge=MERGING, extra={'k1': {'review': R1}, 'k2': RV('k2'), 'k3': RV('k3', why='Open the garden in a browser'),
          'k4': {'step': 'fix', 'review': {'thread': 'mcp:rv-k4', 'at': T0, 'critical': [{'title': 'No sound at night'}], 'rest': [], 'read': []}}})
    ok('the line over the rows says a second Claude reviews each', 'A second Claude reviews each finished task, then it is tried with what is merged and merged into main, one at a time.' in (pg.click('[data-key="more-about"]') or text('.atk-says')), text('.atk-says'))
    ok('a task being reviewed says so on its tile, at work', row('k2') == {'tone': 't-work', 'word': 'Being reviewed', 'sub': None, 'why': None, 'then': None, 'act': None}, row('k2'))
    ok('what runs, while something does, is on its tooltip', row('k3')['sub'] is None and ev("() => document.querySelector('.atk-row[data-row=\"k3\"] .atk-tile').title").startswith('Open the garden in a browser.'), row('k3'))
    def tile(key):
        """The conversation a row's tile opens."""
        ev("(k) => document.querySelector('[data-key=\"k-' + k + '\"]').click()", key)
        return large(pg)
    k = tile('k2'); ok('its tile opens the review\u2019s conversation, not the task\u2019s', k == 't:mcp:rv-k2', k)
    ok('one being fixed says how much, in its own conversation', (row('k4')['word'], row('k4')['sub'], row('k4')['tone']) == ('Fixing 1 problem', None, 't-work') and tile('k4') == 't:mcp:th-k4', row('k4'))
    line = lambda k: text(f'.atk-row[data-row="{k}"] .atk-reviewed')
    ok('a review that is in says what it came to, on its row', line('k1') == 'Reviewed: 1 problem fixed, 1 problem left as it is and 3 things to look at.Read the review' and line('k4') == 'Reviewed: 1 problem to fix.Read the review' and line('k2') is None, (line('k1'), line('k4')))
    ok('none of it asks anything of you: no red dot, no !', not has('.atk-btn-dot') and not has('.atk-lead-alert'))
    ok('the record keeps the report, not what is still going on', ev(f"() => {{ const a = getProject('{gp}').attacks[0]; return [a.tasks[0].review.rest.length, a.tasks[0].review.env, !!a.tasks[1].review]; }}") == [3, 'env-1', False])
    pg.mouse.move(1400, 20); pg.screenshot(path=str(SHOTS / 'test116_rows.png'))

    # ---------- the report ----------
    pg.click('.atk-row[data-row="k1"] .atk-read-it'); until(pg, "() => !!document.querySelector('.rv-pic img') && document.querySelector('.rv-pic img').naturalWidth > 0")
    secs = lambda: ev("() => [...document.querySelectorAll('.rv-body .cr-sec')].map(s => [s.querySelector('.cr-h').textContent, [...s.querySelectorAll('li')].map(l => l.textContent)])")
    s = dict((k, v) for k, v in secs())
    ok('it opens over the city, with its task and that a second Claude wrote it', text('#pnTitle') == 'Draw the beds on a grid' and text('.modal.rv .fv-head-text').startswith('Reviewed by a second Claude, '), text('.modal.rv .fv-head-text'))
    ok('its picture is there, read from the Claude folder, a click away from its full size', ev("() => { const i = document.querySelector('.rv-pic img'); return [i.naturalWidth, i.closest('a').target, i.closest('a').href.startsWith('blob:')]; }") == [900, '_blank', True])
    ok('what it tried, what was fixed before the merge, and what Claude left with why', 'What it tried' in s and s['Fixed before the merge'] == ['A bed dragged off the grid is lostIt disappears and cannot be brought back.'] and s['Left as it is'] == ['The grid hides the pathsYou cannot see where to walk.Claude looked again: The paths are drawn over it.'], s)
    ok('what is left is for you, each with a press that makes it a task', [x.endswith('Make it a task') for x in s['For you to look at']] == [True] * 3 and text('.rv-all') == 'Make tasks of all three', s)
    places = ev("() => [...document.querySelectorAll('.rv-place')].map(e => [e.tagName, e.textContent, e.getAttribute('href')])")
    ok('the places to read open in the building\u2019s folder, and one outside it is only words', s['Worth reading yourself'][0].startswith('src/js/beds.js:120Every plan is saved here.') and places[0][0] == 'A' and places[0][2].endswith('garden/src/js/beds.js') and places[1][:2] == ['SPAN', '../elsewhere.js'], places)
    ok('it fits its popup', ev("() => { const m = document.querySelector('.modal.rv'); return m.scrollWidth <= m.clientWidth && m.getBoundingClientRect().width <= 720; }"))
    pg.screenshot(path=str(SHOTS / 'test116_report.png'))
    todos = lambda: ev(f"() => getProject('{gp}').todos.map(t => [t.text, t.description, t.milestoneId])")
    ms = ev(f"() => getProject('{gp}').todos.find(t => t.text === 'Draw the beds on a grid').milestoneId"); n = len(todos())
    pg.click('.rv-rest li:nth-child(1) .rv-make'); pg.wait_for_timeout(150)
    made = [t for t in todos() if t[0] == 'Undo for moving a bed']
    ok('pressed, it is a task beside the one reviewed, described', len(todos()) == n + 1 and made == [['Undo for moving a bed', 'A bed moved by mistake has to be dragged back by hand.', ms]], made)
    ok('the report says so in its place, the focus kept, and cannot make it twice', text('.rv-rest li:nth-child(1) .rv-made') == 'In your tasks' and text('.rv-all') == 'Make tasks of all two' and ev("() => !!document.activeElement.closest('.rv-rest li:nth-child(1)')"), ev("() => document.activeElement.className"))
    ok('said with Open and Undo', 'Task added: Undo for moving a bed.' in (text('#toasts') or text('.toast')), text('.toast'))
    pg.click('.toast button:has-text("Undo")'); pg.wait_for_timeout(150)
    ok('Undo takes it back, and it can be made again', len(todos()) == n and text('.rv-rest li:nth-child(1) .rv-make') == 'Make it a task', len(todos()) - n)
    pg.click('.rv-all'); pg.wait_for_timeout(150)
    ok('all of them at once', len(todos()) == n + 3 and ev("() => document.querySelectorAll('.rv-made').length") == 3 and not has('.rv-all'))
    ev("() => persistNow()"); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc closes it, the focus back where it was opened', not has('.modal.rv') and ev("() => document.activeElement.dataset.key") == 'rv-aX-k1', ev("() => document.activeElement.dataset.key"))
    ev("() => T3.readWatch()"); pg.wait_for_timeout(200)
    ok('the next word from the watcher keeps what you made of it', ev(f"() => getProject('{gp}').attacks[0].tasks[0].review.rest.every(r => r.task)"))
    ev(f"() => FullView.openTask('{gp}', getProject('{gp}').todos.find(t => t.text === 'Draw the beds on a grid').id)"); pg.wait_for_timeout(300)
    ok('it is in the task\u2019s own panel too, where you are as you test it', text('.pv-task-reviewed') == 'Reviewed: 1 problem fixed, 1 problem left as it is and 3 things to look at.Read the review', text('.pv-task-reviewed'))
    pg.screenshot(path=str(SHOTS / 'test116_task.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); ev("() => { FullView.close(); Attack.open(); }"); pg.wait_for_timeout(200)

    # ---------- a review that stops, or asks ----------
    watch({'k1': 'merged', 'k2': 'stopped', 'k4': 'stopped'}, extra={**V1, 'k2': RV('k2', why='Its turn ended without a review.'), 'k4': {'step': 'fix', 'why': 'API Error: 529 Overloaded', 'review': {'thread': 'mcp:rv-k4', 'at': T0, 'critical': [{'title': 'No sound at night'}], 'rest': [], 'read': []}}})
    r = row('k2'); acts = lambda k: ev(f"""() => [...document.querySelectorAll('.atk-row[data-row="{k}"] .atk-acts .btn, .atk-row[data-row="{k}"] .atk-let')].map(b => b.textContent).sort()""")
    ok('a review that stopped says why, with Carry on and a way on without it', (r['tone'], r['word'], r['why']) == ('t-fail', 'Review stopped', 'Its turn ended without a review.') and acts('k2') == ['Carry on', 'Go on without it', 'Let go'], (r, acts('k2')))
    ok('a fix that stopped has Carry on, and no way around it', row('k4')['word'] == 'Fix stopped' and acts('k4') == ['Carry on', 'Let go'], (row('k4'), acts('k4')))
    ok('now it asks for you: the red dot and the !', has('.atk-btn-dot') and has('.atk-lead-alert'))
    pg.click('[data-key="skip-k2"]'); pg.wait_for_timeout(250); f = files('^t3/tune-')
    ok('Go on without it asks the watcher, naming only the attack and the task', len(f) == 1 and {k: f[0][k] for k in ('kind', 'attack', 'do', 'key')} == {'kind': 't3-attack-tune', 'attack': 'aX', 'do': 'skip', 'key': 'k2'} and row('k2')['word'] == 'Going on', (f, row('k2')))
    watch({'k1': 'merged', 'k2': 'stopped'}, extra={**V1, 'k2': RV('k2', why='x y')})
    ok('the leader says which', text('#atkLeadLine') == 'We need you: Save a plan as a file stopped in its review.', text('#atkLeadLine'))
    watch({'k1': 'merged', 'k2': 'stopped'}, extra={**V1, 'k2': RV('k2', back=now() + 3600000)})
    ok('out of usage in it asks nothing of you', row('k2')['word'] == 'Out of usage' and acts('k2') == ['Let go'], (row('k2'), acts('k2')))
    watch({'k1': 'merged', 'k2': 'waiting'}, extra={**V1, 'k2': RV('k2')}, threads=[{'id': 'mcp:rv-k2', 'env': 'env-1', 'title': 'Attack review', 'status': 'waiting', 'folder': FOLDER, 'updated': 1, 'pending': 1, 'approval': True}])
    ok('one that waits for your OK opens where it asks', row('k2')['word'] == 'Waiting for your OK' and tile('k2') == 't:mcp:rv-k2', row('k2'))

    # ---------- the box in the running attack ----------
    watch({'k1': 'merged'}, extra=V1)
    ok('in the running attack the box is that attack\u2019s, with what the reviews run on', box()[0] is True and text('[data-key="ag-run:review"]') == 'Opus 5.6, High', (box(), text('[data-key="ag-run:review"]')))
    pg.click('#atkReview'); pg.wait_for_timeout(250); f = files('^t3/tune-')[-1]
    ok('unticked, the watcher is asked, and the box stays as you set it until it says so', (f['do'], f['on']) == ('review', False) and box()[0] is False and 'A second Claude' not in text('.atk-run-main .atk-says'), (f, box()))
    watch({'k1': 'merged'}, extra=V1); ok('though its last word was from before', box()[0] is False)
    pg.click('#atkReview'); pg.wait_for_timeout(250); pg.click('[data-key="ag-run:review"]'); pg.wait_for_timeout(100); pg.click('.atk-foot .atk-agents [data-key^="al-"]:has-text("Claude Haiku 5.5")'); pg.wait_for_timeout(250)
    f = files('^t3/tune-')[-1]
    ok('a model picked there goes to the reviews still to come', (f['do'], f['key'], f['model']) == ('agent', 'review', 'claude-haiku-5-5') and plan()['reviewer']['model'] == 'claude-opus-5-6', f)
    ev("() => { const b = document.querySelector('[data-key=\"ag-run:review\"]'); if (b && b.getAttribute('aria-expanded') === 'true') b.click(); }")

    # ---------- a review's turn is told nowhere but on its row ----------
    ev("() => { Attack.close(); window.__heard = []; const f = Sound.claude; Sound.claude = (st, p) => { window.__heard.push(st); return f(st, p); }; }")
    def session(state, at, sid='s-rv', th='mcp:rv-k2', **o):
        ev("([n, d]) => window.__subput(n, d)", [sid + '.json', {'v': 1, 'app': 'nullovation-city', 'kind': 'claude-session', 'session': sid, 'state': state, 'cwd': 'C:\\t3\\worktrees\\rv', 'project': '',
            'task': '', 'ask': '# Attack review: Save a plan as a file', 'entry': 't3-code', 'thread': th, 'at': at, 'since': at - 1000, 'started': at - 60000, **o}]); ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(150)
    told = lambda: ev(f"""() => {{ const p = getProject('{gp}'); return {{ work: ClaudeWork.mapStatus(p).working, tick: ClaudeWork.mapStatus(p).done, news: News._test.state().items.filter(i => i.moment === 'finished').length, heard: window.__heard.filter(x => x === 'done').length }}; }}""")
    T1 = now(); watch({'k1': 'merged', 'k2': 'reviewing'}, extra={**V1, 'k2': RV('k2')}); session('working', T1 - 3000)
    ok('Claude reviewing shows as at work on the building', told() == {'work': 1, 'tick': 0, 'news': 0, 'heard': 0}, told())
    session('done', T1 - 2000, reply='Reviewed.')
    ok('its turn over, nothing is told: no tick, no chime, no news', told() == {'work': 0, 'tick': 0, 'news': 0, 'heard': 0}, told())
    D = {'doneAt': T1 - 60000}
    watch({'k1': 'merged', 'k4': 'fixing'}, extra={**V1, 'k4': {**D, 'step': 'fix', 'review': {'thread': 'mcp:rv-k4', 'at': T1 - 5000, 'critical': [{'title': 'x'}]}}}); session('done', T1 - 1000, sid='s-k4', th='mcp:th-k4', project='Garden planner', task='Tune the watering reminders', reply='Fixed.')
    ok('nor when the builder is done fixing', told() == {'work': 0, 'tick': 0, 'news': 0, 'heard': 0}, told())

    # ---------- the end: the report, said once ----------
    R3 = {'thread': 'mcp:rv-k3', 'at': T0, 'tried': 'Opened every plant.', 'critical': [], 'rest': [{'title': 'Icons for herbs'}], 'read': []}
    ev("() => { window.__sub.delete('s-rv.json'); window.__sub.delete('s-k4.json'); }")
    V1['k4'] = {'review': {'thread': 'mcp:rv-k4', 'at': T0, 'fixedAt': T0 + 1, 'critical': [{'title': 'No sound at night'}], 'rest': [], 'read': []}}
    ALL = {k: 'merged' for k in ('k1', 'k2', 'k3', 'k4', 'k5')}
    watch(ALL, extra={**V1, 'k3': {'review': R3}}, att={'state': 'finished', 'ended': now(), 'pushed': True}); pg.wait_for_timeout(200)
    items = lambda: ev("() => News._test.state().items.filter(i => i.moment === 'review').map(i => [i.v.what, i.ref.attack])")
    ok('as the attack ends its report waits in News, once', items() == [['2 problems fixed, 1 problem left as it is and 4 things to look at', 'aX']], items())
    watch(ALL, extra={**V1, 'k3': {'review': R3}}, att={'state': 'finished', 'ended': now(), 'pushed': True}); ok('and is not said again', len(items()) == 1)
    ev(f"() => {{ MapView.select('{gp}'); }}"); pg.wait_for_timeout(400)
    for _ in range(6):
        if 'A second Claude reviewed the attack' in (text('#bubble') or text('.bubble') or ''): break
        if not has('#ldFlipNext-card'): break
        pg.click('#ldFlipNext-card'); pg.wait_for_timeout(120)
    card = lambda: ev("() => { const e = [...document.querySelectorAll('.ld-read')].find(b => b.textContent === 'Read the review'); return e ? e.closest('.lc, .ld-card, .bubble, #bubble').textContent.replace(/\\s+/g, ' ') : null; }")
    ok('its leader says it on the building\u2019s card, an Attachment, with Read the review', card() and 'A second Claude reviewed the attack: 2 problems fixed, 1 problem left as it is and 4 things to look at.' in card() and 'Attachment' in card(), card())
    pg.screenshot(path=str(SHOTS / 'test116_news.png'))
    ev("() => { [...document.querySelectorAll('.ld-read')].find(b => b.textContent === 'Read the review').click(); }"); pg.wait_for_timeout(300)
    ok('it opens every task\u2019s review, one after another', text('#pnTitle') == 'The attack on Garden planner, reviewed' and ev("() => [...document.querySelectorAll('.rv-name')].map(e => e.textContent)") == ['Draw the beds on a grid', 'Add plant icons', 'Tune the watering reminders'], ev("() => [...document.querySelectorAll('.rv-name')].map(e => e.textContent)"))
    ok('and is read: it leaves News', items() == [])
    ok('a task whose review brought no picture shows none', ev("() => [...document.querySelectorAll('.rv-task')].map(e => !!e.querySelector('.rv-pic'))") == [True, False, False])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ev("() => { Attack.open(); }"); pg.wait_for_timeout(200)
    ok('the attack that is over keeps it, over its rows, each with its own', ev("() => document.querySelectorAll('.atk-over .atk-row .atk-reviewed').length") == 3 and text('.atk-over > .atk-reviewed') == 'Reviewed: 2 problems fixed, 1 problem left as it is and 4 things to look at.Read the review', text('.atk-over'))
    ev("() => { window.__sub.delete('t3/attack-aX/review-k1.png'); document.querySelector('.atk-over > .atk-reviewed .atk-read-it').click(); }"); pg.wait_for_timeout(300)
    ok('on another PC, or with its picture gone, it says where it is', text('.rv-pic') == 'Its picture is on the PC the attack ran on.', text('.rv-pic'))
    pg.keyboard.press('Escape')

    # ---------- kept, and read with care ----------
    back = ev(f"() => {{ const p = JSON.parse(JSON.stringify(getProject('{gp}'))); p.attacks[0].tasks[2].review = {{ at: 'x', rest: [1] }}; p.attacks[0].tasks[0].review.rest.push({{ text: 'no title' }}, ...Array.from({{ length: 20 }}, (_, i) => ({{ title: 'More ' + i }}))); const q = sanitizeProjects([p])[0].p; return [q.attacks[0].review, q.attacks[0].tasks[0].review.rest.length, q.attacks[0].tasks[0].review.rest[0].task === p.attacks[0].tasks[0].review.rest[0].task, 'review' in q.attacks[0].tasks[2], q.attackPlan.review, q.attackPlan.reviewer.model]; }}")
    ok('the city reads it back, with care', back == [True, 8, True, False, True, 'claude-opus-5-6'], back)
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(300); ev(f"() => Attack.openReview(getProject('{gp}'), getProject('{gp}').attacks[0])"); pg.wait_for_timeout(300)
    ok('on a phone the report fits', ev("() => { const m = document.querySelector('.modal.rv'); return m.scrollWidth <= m.clientWidth && document.documentElement.scrollWidth <= 390; }"))
    pg.screenshot(path=str(SHOTS / 'test116_phone.png'))
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
