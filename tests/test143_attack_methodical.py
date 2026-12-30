"""Pass 143: the Attack panel as Attack UX: Methodical, Round 1 decided it (his task "Attack UX enhancements: Methodical", the
second of three passes over it). Picking: the tasks in no wave fold behind one line, its milestones folding as in the list,
numbers are in the plain font, and a folder with files not committed can be attacked, the panel saying how many stay as they
are. While it runs: how long, Auto start waves and Stop sit in the leader's box, every tile says for how long its task has
stood so, Claude's latest words one pointing away, the wave at work says how many of its tasks are merged, and with T3
closed, or its watcher stopped, the leader says nothing moves, the button that ends that under it, the rows what they wait
for. Over: its rows stay, what is not ticked first, and a past attack is a line that opens to them. And the small ones: what
is opened comes into view, clear of the foot, an answered round keeps its place, Attack inside a building opens its attack,
the leader's line fits the rows, may pick ... and up, the hour alone when usage is back, and what is left of an attacked wave
goes to In no wave. Played with the Claude folder held in memory and the watcher's file written by hand; the watcher's own
part is in test98 and test114."""
import json, re
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, close_settings, until, large

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

FAKE = """
window.__skew = 0; { const real = Date.now.bind(Date); Date.now = () => real() + window.__skew; }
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
FOLDER, CITY = 'C:\\Users\\me\\garden', 'C:\\Users\\me\\city'
NO_WAVES = 'Drag one into a wave to add it'
MIN = 60000
ROUND = {'config': {'title': 'Plan File, Round 1', 'needs_wizard': '0.4.0'}, 'questions': [{'id': 'A%d' % i, 'section': 'A', 'title': 'Question %d' % i, 'question': 'What about %d?' % i, 'options': ['Yes', 'No'], 'recommend': 'Yes'} for i in (1, 2)]}
def ANS(n): return {'meta': {'tool': 'decision-wizard', 'wizard_title': 'Plan File, Round 1', 'total': 2, 'answered': n, 'open': 2 - n}, 'answers': [{'id': 'A%d' % i, 'status': 'picked' if i <= n else 'open', 'answer': 'Yes' if i <= n else ''} for i in (1, 2)]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1, accept_downloads=True)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t143')) { sessionStorage.setItem('nc-t143', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page(); pg.set_default_timeout(8000)
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); until(pg, lambda: pg.evaluate("() => typeof Attack !== 'undefined' && !!document.querySelector('#btnAttack') && DB.projects.some(p => p.name === 'Garden planner')"))
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id"); nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    names = ['Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app']
    T1, T2, T3t, T4, T5 = names; keys = dict(zip(names, ['k1', 'k2', 'k3', 'k4', 'k5']))
    ids = ev(f"() => Object.fromEntries(getProject('{gp}').todos.map(t => [t.text, t.id]))")
    task = lambda t: f"getProject('{gp}').todos.find(t => t.id === '{ids[t]}')"
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    there = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    toast = lambda: ev("() => document.querySelector('#toast').textContent.replace(/\\s+/g, ' ')")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    opened = lambda: ev("() => window.__opened.slice(-1)[0]")
    focus = lambda: ev("() => document.activeElement.dataset.key || document.activeElement.id")
    now = lambda: ev('() => Date.now()')
    line = lambda: text('#atkLeadLine')
    attr = lambda sel, name: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e && e.getAttribute('{name}'); }}")
    font = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e && getComputedStyle(e).fontFamily.split(',')[0].replace(/\"/g, ''); }}")
    READY = {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}
    ON = {k: 1 for k in ('attacking', 'going', 'letting', 'using', 'trying', 'tuning', 'reviewing', 'several', 'ultracode', 'committing', 'readFirst', 'answering', 'waving', 'stopping', 'chats')}
    def watch(attacks=None, threads=None, at=None, **kw):
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': at or now(), 'running': True, 't3': '0.1.18', 'env': 'env-1', 'threads': threads or [],
            'attacks': attacks or [], 'folders': {FOLDER: READY, CITY: READY}, **{**ON, **kw}})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(200)
    th = lambda i, status='running', last='', **kw: {'id': i, 'env': 'env-1', 'title': i, 'status': status, 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': now(), 'created': 0, 'background': 0, 'pending': 0, 'last': {'text': last, 'more': False, 'at': now()}, **kw}
    ev(f"""() => {{ for (const [id, f] of [['{gp}', {json.dumps(FOLDER)}], ['{nc}', {json.dumps(CITY)}]]) getProject(id).links.push({{ id: uid('l'), label: 'The repo', url: f, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    waves = lambda *w: ev(f"(w) => {{ const p = getProject('{gp}'); if (w.length) p.attackPlan = {{ at: Date.now(), waves: w.map(([name, ids]) => ({{ name, test: '', tasks: ids.map(id => ({{ id }})) }})), hand: 'made' }}; else delete p.attackPlan; changed(p, {{ touch: false }}); Attack.refresh(); }}", [[n, [ids[t] for t in ts]] for n, ts in w])
    plan = lambda: ev(f"() => ((getProject('{gp}').attackPlan || {{}}).waves || []).map(w => [w.name || '', w.tasks.map(x => x.id)])")
    name_of = {v: k for k, v in ids.items()}
    planned = lambda: [[n, [name_of[i] for i in x]] for n, x in plan()]

    # ---------- the tasks in no wave fold behind one line (2) ----------
    watch(); waves(['Beds', [T1]], ['Plans', [T2]])
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(200)
    loose = lambda: texts('.atk-none .atk-task-text')
    ok('under the waves, the tasks in no wave are one line with how many (2)', text('.atk-none') == 'In no wave3' and attr('[data-key="loose"]', 'aria-expanded') == 'false' and loose() == [], text('.atk-none'))
    pg.click('[data-key="loose"]'); pg.wait_for_timeout(150)
    ok('opened, they stand by milestone, and it says how one gets into a wave', loose() == [T3t, T4, T5] and texts('.atk-none .atk-ms-name') == ['In no wave', 'First release', 'Launch'] and text('.atk-none-row .note') == NO_WAVES and focus() == 'loose', (loose(), texts('.atk-none .atk-ms-name'), text('.atk-none-row')))
    ok('with no box to tick: a wave takes one by a drag', not there('.atk-none .cb'))
    ms = ev(f"() => getProject('{gp}').milestones[0].id")
    pg.click(f'.atk-none [data-key="m-{ms}"]'); pg.wait_for_timeout(120)
    ok('a milestone folds there with the list\'s own fold', loose() == [T5] and ev(f"() => getProject('{gp}').milestones[0].collapsed") is True and focus() == 'm-' + ms, (loose(), focus()))
    pg.click(f'.atk-none [data-key="m-{ms}"]'); watch()
    ok('the watcher moving on leaves it open', loose() == [T3t, T4, T5], loose())
    pg.screenshot(path=str(SHOTS / 'test143_loose.png'))
    pg.click('[data-key="loose"]'); pg.wait_for_timeout(100); ok('and it folds again', loose() == [] and focus() == 'loose')
    pg.click('[data-key="loose"]'); pg.click(f'[data-key="b-{nc}"]'); pg.wait_for_timeout(100); pg.click(f'[data-key="b-{gp}"]'); pg.wait_for_timeout(120)
    ok('another building looked at, it is folded again', loose() == [] and there('[data-key="loose"]'))
    alt = lambda k, t: (ev(f"() => document.querySelector('[data-key=\"t-{ids[t]}\"]').focus()"), pg.keyboard.press('Alt+' + k), pg.wait_for_timeout(150))
    alt('ArrowDown', T2)
    ok('a task taken out of its wave with the keyboard is seen where it went, the focus on it', T2 in loose() and focus() == 't-' + ids[T2] and planned() == [['Beds', [T1]], ['Plans', []]], (loose(), focus(), planned()))
    waves(); ev("() => { Attack._test.pick(Attack.building(), []); Attack.close(); Attack.open(); }"); pg.wait_for_timeout(150)
    ev(f"() => Attack._test.pick('{gp}', [])"); pg.click('[data-key="by-waves"]'); pg.wait_for_timeout(120)
    alt('ArrowDown', T1)
    ok('a first wave made by hand leaves the rest open, to sort into it', planned() == [['', [T1]]] and loose() == [T2, T3t, T4, T5], (planned(), loose()))

    # ---------- numbers you can read (3), the leader's line (15) and what Claude may pick (16) ----------
    waves(['Beds 2 by 5', [T1, T3t]], ['', [T2]]); pg.wait_for_timeout(100)
    ok('a wave\'s own name keeps its words in the pixel font, its numbers in the plain one', text('.atk-wave .atk-wave-title') == 'Beds 2 by 5' and texts('.atk-wave:nth-child(1) .atk-num') == ['2', '5'] and font('.atk-wave .atk-num') == 'Readex Pro' and font('.atk-wave .atk-wave-title') == 'Pixelify Sans', texts('.atk-wave:nth-child(1) .atk-num'))
    waves(['Beds you can draw', [T1, T3t]], ['', [T2]]); ev(f"() => Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T3t]}', '{ids[T2]}'])"); pg.wait_for_timeout(150)
    ok('the number in the button is in the plain font, its words in the pixel font (3)', text('#atkGo') == 'Attack in 2 waves' and text('#atkGo .atk-num') == '2' and font('#atkGo .atk-num') == 'Readex Pro' and font('#atkGo') == 'Pixelify Sans', (text('#atkGo'), font('#atkGo .atk-num'), font('#atkGo')))
    ok('so are the number of a wave with no name, how many it has, and how many are in none', text('.atk-wave:nth-child(2) .atk-num') == '2' and font('.atk-none .n') == 'Readex Pro' and font('.atk-wave .n') == 'Readex Pro', (text('.atk-wave:nth-child(2) .atk-wave-title'), font('.atk-none .n'), font('.atk-wave .n')))
    pg.click('[data-key="by-ms"]'); pg.wait_for_timeout(100); pg.click('.atk-task.on .cb'); pg.wait_for_timeout(100)
    ok('and how many are picked', font('.atk-ms-picked') == 'Readex Pro' and text('.atk-ms-picked').endswith(' picked'), text('.atk-ms-picked')); pg.click('[data-key="by-waves"]')
    ev(f"() => Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T3t]}', '{ids[T2]}'])"); pg.wait_for_timeout(100)
    ok('a wave\'s name is in quotes in the leader\'s line (15)', line() == 'Two waves, one after another. We start with \u201cBeds you can draw\u201d.', line())
    ev(f"() => Attack._test.pick('{gp}', [])"); pg.wait_for_timeout(100); ok('before anything is picked too', line() == 'We go in two waves. We start with \u201cBeds you can draw\u201d.', line())
    waves(['', [T1]], ['Plans', [T2]]); pg.wait_for_timeout(100); ok('one with no name goes by its number', line() == 'We go in two waves. We start with wave 1.', line())
    waves(['Plans', [T2]]); pg.wait_for_timeout(100); ok('and one alone', line() == 'One wave to build: \u201cPlans\u201d.', line())
    pg.click('[data-key="x-g1"]'); pg.wait_for_timeout(100); ok('and in what the city says of it', 'Took \u201cPlans\u201d apart.' in toast(), toast())
    ok('what Claude may pick reads as what it may pick (16)', text('.atk-analyzes') == 'Analyzemay pickHaiku 5.5, Medium and up', text('.atk-analyzes'))

    # ---------- a folder with files not committed (A1) ----------
    dirty = lambda n, ok_=True, **k: {FOLDER: {'ok': ok_, 'git': True, 'branch': 'main', 'dirty': n, **k}, CITY: READY}
    waves(); ev(f"() => Attack._test.pick('{gp}', ['{ids[T1]}'])"); watch(folders=dirty(2))
    ok('a folder with files not committed can be attacked, saying how many stay as they are (A1)', not there('.atk-cant') and text('.atk-stays') == '2 files changed there stay as they are. Each task starts from your last commit.' and attr('#atkGo', 'aria-disabled') == 'false', (text('.atk-cant'), text('.atk-stays')))
    ok('its building stands among the rest', ev(f"() => !document.querySelector('[data-key=\"b-{gp}\"]').classList.contains('off')") and line() == 'One picked. Press Attack and we go.', line())
    pg.screenshot(path=str(SHOTS / 'test143_dirty.png'))
    watch(folders=dirty(1)); ok('one says it of one', text('.atk-stays') == '1 file changed there stays as it is. Each task starts from your last commit.', text('.atk-stays'))
    watch(); ok('a clean folder says nothing', not there('.atk-stays'))
    watch(folders=dirty(2, False, why='Its folder has 2 changes not committed: commit them first.'))
    ok('a watcher from before still refuses it, and says what to run', text('.atk-cant').endswith('its folder has 2 changes not committed: commit them first. Or run the T3 setup again, in Settings, Links: then they can stay as they are.') and attr('#atkGo', 'aria-disabled') == 'true', text('.atk-cant'))
    watch(folders={FOLDER: {'ok': False, 'git': False, 'why': 'Its folder has no git.'}, CITY: READY})
    ok('a folder with no git is refused as before, with nothing more to say', text('.atk-cant').endswith('its folder has no git.'), text('.atk-cant'))

    # ---------- an attack at work: one block at the top (4), and how long on every tile (5) ----------
    pg.mouse.move(5, 5)
    ev(f"""(ks) => {{ const p = getProject('{gp}'), now = Date.now(); delete p.attackPlan; p.attacks = [{{ id: 'aX', at: now - 99 * {MIN}, folder: {json.dumps(FOLDER)},
      tasks: Object.entries(ks).slice(0, 4).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '', w: 'aX' }})),
      waves: [{{ id: 'aX', n: 1, name: 'Beds you can draw', test: 'Draw two beds.', at: now - 99 * {MIN} }}, {{ id: 'aY', n: 2, name: '', test: '', tasks: [{{ id: p.todos.find(x => x.text === {json.dumps(T5)}).id, title: {json.dumps(T5)} }}] }}] }}];
      changed(p, {{ touch: false }}); Attack.close(); }}""", keys)
    started = ev(f"() => getProject('{gp}').attacks[0].at")
    rec = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').attacks.slice(-1)[0]))")
    def view(states, at=None, merge=None, finish=None, extra=None, state='running', id_='aX', which=names[:4], **more):
        """What the watcher says of a run. states by key; at: since when each stands so, minutes ago, by key."""
        ts = [{'key': keys[t], 'title': t, 'branch': 'attack/x-' + keys[t], 'kind': 'build', 'thread': 'mcp:th-' + keys[t], 'state': states.get(keys[t], 'working'), 'on': {'model': 'claude-opus-5-6', 'effort': 'high'},
               **({'stateAt': now() - int(at[keys[t]] * MIN)} if at and keys[t] in at else {}), **(extra or {}).get(keys[t], {})} for t in which]
        return {'id': id_, 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started, 'state': state, 'env': 'env-1', 'line': [], 'on': {}, 'merge': merge or {}, 'finish': finish or {}, 'reviewer': {}, 'tasks': ts, **more}
    row = lambda k: ev(f"""() => {{ const r = document.querySelector('.atk-row[data-row="{k}"]'), q = s => {{ const e = r && r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }};
      return r && {{ tone: [...r.classList].find(c => /^t-/.test(c)), word: q('.atk-state'), sub: q('.atk-tile-sub'), why: q('.atk-state-why'), act: q('.atk-act') }}; }}""")
    word = lambda k: (row(k) or {}).get('word')
    order = lambda: ev("() => [...document.querySelectorAll('.atk-run .atk-row, .atk-over .atk-row')].map(r => r.dataset.row)")
    A = lambda **x: view({'k1': 'working', 'k2': 'background', 'k3': 'waiting', 'k4': 'merging'}, {'k1': 5.4, 'k2': 48, 'k3': 65}, merge={'thread': 'mcp:merge', 'state': 'merging', 'current': 'k4', 'at': now() - int(28.5 * MIN)},
                         extra={'k2': {'why': 'Run the tests of the plan file', 'runsAt': now() - int(3.2 * MIN)}, 'k3': {'why': 'Which icons?'}}, **x)
    SAID = [th('mcp:th-k1', last='**Drew the grid.** Next, the beds snap to it.'), th('mcp:th-k2', bgWait=True, waits=['Run the tests of the plan file'], last='The file is written.'), th('mcp:th-k3', 'completed', last='x' * 30 + ' word' * 200), th('mcp:merge')]
    watch([A()], SAID)
    ev(f"() => Attack.open(getProject('{gp}'))"); pg.wait_for_timeout(250)
    ok('how long it has run, Auto start waves and Stop the attack sit in the leader\'s box (4)', text('.atk-lead .atk-lead-side') == '1 h 39 min so far?Auto start wavesStop the attack' and not there('.atk-run .atk-stop') and not there('.atk-run .atk-auto'), text('.atk-lead'))
    y = ev("() => ['.atk-lead-who', '.atk-lead-time', '.atk-lead .atk-auto', '.atk-lead .atk-stop'].map(s => { const b = document.querySelector(s).getBoundingClientRect(); return Math.round(b.top + b.height / 2); })")
    ok(f'on the line of its name ({y})', max(y) - min(y) <= 4, y)
    gap = ev("() => Math.round(document.querySelector('.atk-run').getBoundingClientRect().top - document.querySelector('.atk-lead').getBoundingClientRect().bottom)")
    ok(f'and nothing stands between it and the waves ({gap})', 0 <= gap <= 24, gap)
    ok('its tooltip says when it started', ev("() => document.querySelector('.atk-since').title").startswith('Started '))
    ok(f'a tile says for how long (5) ({word("k1")})', word('k1') == 'Working, 5 min', row('k1'))
    ok(f'its tests since they began ({word("k2")})', word('k2') == 'Running its tests, 3 min', row('k2'))
    ok(f'one that waits for you, in hours ({word("k3")})', word('k3') == 'Waiting on you, 1 h 5 min', row('k3'))
    ok(f'a merge as before ({word("k4")})', word('k4') == 'Merging, 28 min', row('k4'))
    tips = ev("() => Object.fromEntries([...document.querySelectorAll('.atk-row[data-row]')].map(r => [r.dataset.row, r.querySelector('.atk-tile').title]))")
    ok('pointed at, a tile says Claude\'s latest words there, plain', tips['k1'] == '\u201cDrew the grid. Next, the beds snap to it\u201d. Opens its conversation', tips['k1'])
    ok('then what it runs', tips['k2'] == '\u201cThe file is written\u201d. Run the tests of the plan file. Opens its conversation', tips['k2'])
    ok(f'the start of a long one ({len(tips["k3"])})', 200 < len(tips['k3']) < 320 and tips['k3'].count('\u201d') == 1, tips['k3'])
    ok('a screen reader hears for how long too', attr('.atk-row[data-row="k1"] .atk-tile', 'aria-label') == 'Working, 5 min. Open the conversation of ' + T1, attr('.atk-row[data-row="k1"] .atk-tile', 'aria-label'))
    t3 = ev("() => { const r = document.querySelector('.atk-row[data-row=\"k3\"] .atk-tile'), a = r.querySelector('.atk-state').getBoundingClientRect(), b = r.querySelector('.atk-tile-t3').getBoundingClientRect(), g = document.createRange(); g.selectNodeContents(r.querySelector('.atk-state')); const w = [...g.getClientRects()]; return w.some(x => x.right > b.left && x.left < b.right && x.bottom > b.top && x.top < b.bottom); }")
    ok('T3\'s mark lies on none of the words', t3 is False, t3)
    until(pg, lambda: not there('#atkLeadLine.typing'), 6000); pg.screenshot(path=str(SHOTS / 'test143_running.png'))
    long = {}
    for mins in (0.2, 59.9, 599, 1210, 2820, 4400):
        watch([view({}, {'k1': mins})], SAID); long[mins] = word('k1')
    ok('under a minute it says one, and long ones get shorter', long == {0.2: 'Working, 1 min', 59.9: 'Working, 59 min', 599: 'Working, 9 h 59 min', 1210: 'Working, 20 h', 2820: 'Working, 47 h', 4400: 'Working, 3 days'}, long)
    watch([view({'k1': 'merged', 'k2': 'working', 'k3': 'done', 'k4': 'let'}, {'k1': 9, 'k3': 9, 'k4': 9}, extra={'k1': {'version': '1.0.4', 'mergedAt': now()}, 'k4': {'letAt': now()}}, line=['k3'])])
    ok('one merged, in line or let go of says none, nor does one a watcher from before says', [word(k) for k in ('k1', 'k2', 'k3', 'k4')] == ['Merged, 1.0.4', 'Working', 'Done, next in line', 'Let go'], [word(k) for k in ('k1', 'k2', 'k3', 'k4')])

    # ---------- the wave at work says how far it is (6), and the leader's line for one left (15) ----------
    say = lambda s: text(f'.atk-rwave.s-{s} .atk-rwave-say')
    ok('the wave at work says how many of its tasks are merged, one let go of not counted (6)', say('work') == '1 of 3 merged' and attr('.atk-rwave.s-work', 'aria-label') == 'Wave 1, Beds you can draw: 1 of 3 merged', (say('work'), attr('.atk-rwave.s-work', 'aria-label')))
    ev(f"() => {{ const a = getProject('{gp}').attacks[0]; for (const x of a.tasks) {{ delete x.let; delete x.merged; delete x.version; }} changed(getProject('{gp}'), {{ touch: false }}); }}")
    G = lambda n: view({k: 'merged' if i < n else 'working' for i, k in enumerate(['k1', 'k2', 'k3', 'k4'])}, extra={k: {'version': '1.0.%d' % i, 'mergedAt': now()} for i, k in enumerate(['k1', 'k2', 'k3', 'k4']) if i < n})
    watch([G(3)], SAID); ok('with one to go it says so', say('work') == '3 of 4 merged' and line() == 'Three merged, one to go.', (say('work'), line()))
    ev(f"() => {{ const a = getProject('{gp}').attacks[0]; a.tasks = a.tasks.slice(0, 1); delete a.tasks[0].merged; changed(getProject('{gp}'), {{ touch: false }}); }}")
    one = lambda s='working', **x: view({'k1': s}, which=[T1], **x)
    watch([one()], SAID); ok('one task alone never says the first to finish goes in first (15)', line() == 'One at work. It goes in once it is done.' and say('work') == '0 of 1 merged', (line(), say('work')))
    ev(f"""(ks) => {{ const p = getProject('{gp}'), a = p.attacks[0]; a.tasks = Object.entries(ks).slice(0, 4).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '', w: 'aX' }})); changed(p, {{ touch: false }}); }}""", keys)

    # ---------- T3 closed, and its watcher stopped (7) ----------
    ev(f"([r, a]) => {{ const t = {task(T2)}; giveRound(t, makeRound({{ round: r, answers: a }}, 'round-x.json')); changed(getProject('{gp}'), {{ touch: false }}); }}", [ROUND, ANS(2)])
    H = lambda **x: view({'k1': 'working', 'k2': 'round', 'k3': 'waiting', 'k4': 'merging'}, {'k1': 5, 'k3': 65}, merge={'thread': 'mcp:merge', 'state': 'merging', 'current': 'k4', 'at': now() - 5 * MIN},
                         extra={'k2': {'round': 'round-x.json', 'goesAt': now() + 42000}, 'k3': {'why': 'Which icons?'}}, **x)
    rt = lambda: ev("() => { const r = document.querySelector('.atk-rt'), s = r && r.querySelector('.atk-rt-say'); return r && [r.closest('.atk-row').dataset.row, s && s.textContent]; }")
    tile = lambda: ev("() => { const t = document.querySelector('.atk-tiles .atk-t.on'); return [t.querySelector('.atk-t-say').textContent, !!t.querySelector('.atk-t-dot')]; }")
    dot = lambda: there('#btnAttack .atk-btn-dot')
    watch([H()], SAID)
    ok('(with T3 open it needs you, a round counting its minute)', tile() == ['1 task needs you', True] and dot() and there('.atk-lead-alert') and rt()[1].startswith('Goes on in 4'), (tile(), dot(), rt()))
    watch([H()], SAID, running=False)
    ok('with T3 closed the leader says nothing moves, Open T3 under it (7)', line() == 'T3 is closed, so nothing moves until it is open.' and text('.atk-lead-do') == 'Open T3', (line(), text('.atk-lead-do')))
    ok('the rows at work say what they wait for, and one that waits for you still does', (word('k1'), word('k4'), word('k3'), row('k1')['tone']) == ('Waits for T3', 'Waits for T3', 'Waiting on you, 1 h 5 min', 't-wait') and say('work') == 'Waits for T3', [row(k) for k in ('k1', 'k3', 'k4')])
    ok('a round that counted its minute goes on once T3 is open', rt() == ['k2', 'Goes on once T3 is open'] and not there('.atk-rt [data-key^="h-"]'), rt())
    ok('its tile says it, with no red mark: nothing reaches Claude until then', tile() == ['T3 is closed', False] and not dot() and not there('.atk-lead-alert'), (tile(), dot()))
    ok('so does the button\'s tooltip', ': T3 is closed, ' in attr('#btnAttack', 'title'), attr('#btnAttack', 'title'))
    ok('and no line says to open T3 "then attack"', not there('.atk-blocked'), text('.atk-blocked'))
    until(pg, lambda: not there('#atkLeadLine.typing'), 6000); pg.screenshot(path=str(SHOTS / 'test143_t3_closed.png'))
    pg.click('.atk-lead-do'); pg.wait_for_timeout(100); ok('Open T3 opens T3 itself', opened() == 't3code://open', opened())
    watch([H()], SAID); ok('open again, all as it was', word('k1') == 'Working, 5 min' and tile() == ['1 task needs you', True] and not there('.atk-lead-do'), (word('k1'), tile()))
    watch([H()], SAID, at=now() - 95e3)
    ok('the watcher quiet for a moment says nothing yet', not there('.atk-lead-do') and word('k1').startswith('Working'), (line(), word('k1')))
    ev("() => { window.__skew += 65000; }"); ev("() => T3.readWatch()"); pg.wait_for_timeout(200)
    ok('stopped, the leader says so, with the setup that starts it again', line() == 'The T3 watcher on this PC has stopped, so nothing moves. The T3 setup starts it again.' and text('.atk-lead-do') == 'Get the setup', (line(), text('.atk-lead-do')))
    ok('the rows and the wave wait for it', word('k1') == 'Waits for the watcher' and say('work') == 'Waits for the watcher' and rt() == ['k2', 'Goes on once the watcher runs'], (word('k1'), say('work'), rt()))
    ok('and that needs you: nothing else would say it', tile() == ['T3 watcher stopped', True] and dot() and there('.atk-lead-alert') and ': the T3 watcher stopped, ' in attr('#btnAttack', 'title'), (tile(), attr('#btnAttack', 'title')))
    with pg.expect_download() as d: pg.click('.atk-lead-do')
    ok('Get the setup saves it', d.value.suggested_filename == 'nullovation-t3-links.py', d.value.suggested_filename)
    watch([H()], SAID); ok('heard from again, it goes on', word('k1').startswith('Working') and not there('.atk-lead-do'), word('k1'))

    # ---------- an answered round keeps its place (13) ----------
    I = lambda n, **x: view({'k1': 'working', 'k2': 'merged', 'k3': 'round', 'k4': 'waiting'}, extra={'k2': {'version': '1.0.4', 'mergedAt': now()}, 'k3': {'round': 'round-x.json', **x}, 'k4': {'why': 'Which times?'}})
    def give(n): ev(f"([r, a]) => {{ const t = {task(T3t)}; giveRound(t, makeRound({{ round: r, answers: a }}, 'round-x.json')); changed(getProject('{gp}'), {{ touch: false }}); Attack.refresh(); }}", [ROUND, ANS(n)])
    ev(f"() => {{ delete {task(T2)}.round; }}"); give(0); watch([I(0)], SAID); was = order()
    give(2); watch([I(2, goesAt=now() + 42000)], SAID)
    ok(f'answered whole, a round stays where it was while its minute counts (13) ({order()})', was[:2] == ['k3', 'k4'] and order() == was and rt()[1].startswith('Goes on in 4') and there('.atk-rt [data-key="h-' + ids[T3t] + '"]'), (was, order()))
    ok('and it is no more a reason for the red mark than before', tile() == ['1 task needs you', True], tile())
    ev(f"() => {{ delete {task(T3t)}.round; }}")

    # ---------- nothing opens out of view (12) ----------
    pg.set_viewport_size({'width': 1440, 'height': 620}); ev(f"""() => {{ const p = getProject('{gp}'); for (let i = 0; i < 14; i++) addTaskLine({{ p, msId: p.milestones[1].id, title: 'Loose end ' + (i + 1), due: '' }}); changed(p, {{ touch: false }}); }}""")
    watch([A()], SAID); ev("() => { document.querySelector('#attackView').scrollTop = 0; }"); pg.wait_for_timeout(100)
    seen = lambda sel: ev("(s) => { const v = document.querySelector('#attackView'), f = document.querySelector('#attackView > .atk-foot'), e = document.querySelector(s), a = v.getBoundingClientRect(), b = e.getBoundingClientRect(); return [Math.round(b.top - a.top), Math.round(a.bottom - f.offsetHeight - b.bottom), v.scrollTop]; }", sel)
    pg.click('[data-key="add"]'); pg.wait_for_timeout(100); until(pg, lambda: abs(seen('.atk-add')[0]) < 40, 4000)
    ok(f'Add more of its tasks brings its list into view (12) ({seen(".atk-add")})', abs(seen('.atk-add')[0]) < 40 and seen('.atk-add')[2] > 0, seen('.atk-add'))
    pg.click('[data-key="add"]'); ev("() => { document.querySelector('#attackView').scrollTop = 0; }"); pg.wait_for_timeout(150)
    last = ev("() => { const v = document.querySelector('#attackView'), f = v.querySelector(':scope > .atk-foot').offsetHeight, end = v.getBoundingClientRect().bottom - f; const on = [...v.querySelectorAll('.atk-row .atk-agent')].filter(e => e.getBoundingClientRect().bottom < end); return on.length ? on[on.length - 1].dataset.key : ''; }")
    pg.click(f'[data-key="{last}"]'); pg.wait_for_timeout(100); until(pg, lambda: seen('.atk-agents')[1] >= 0, 4000)
    ok(f'the list of models opens clear of the foot ({seen(".atk-agents")})', seen('.atk-agents')[1] >= 0 and seen('.atk-agents')[0] >= 0, seen('.atk-agents'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100); ev("() => { document.querySelector('#attackView').scrollTop = 0; document.querySelector('.atk-row .atk-row-title').focus(); }")
    bad = []
    for _ in range(40):
        pg.keyboard.press('Tab'); pg.wait_for_timeout(30)
        if not ev("() => document.activeElement.closest('.atk-run')"): break
        if not until(pg, lambda: ev("() => { const v = document.querySelector('#attackView'), f = v.querySelector(':scope > .atk-foot'), b = document.activeElement.getBoundingClientRect(); return b.bottom <= v.getBoundingClientRect().bottom - f.offsetHeight + 1 && b.top >= v.getBoundingClientRect().top - 1; }"), 1500): bad.append(focus())
    ok('Tab never ends on a row under the foot', not bad and _ > 5, (bad, _))
    pg.set_viewport_size({'width': 1440, 'height': 1000}); pg.wait_for_timeout(100)

    # ---------- Attack, pressed inside a building (14) ----------
    ev(f"() => {{ const p = getProject('{nc}'), t = p.todos[0]; p.attacks = [{{ id: 'aC', at: Date.now() - 9 * {MIN}, folder: {json.dumps(CITY)}, tasks: [{{ id: t.id, key: 'c1', title: t.text, branch: 'attack/c-1', ra: '' }}] }}]; changed(p, {{ touch: false }}); }}")
    other = lambda s='working': {'id': 'aC', 'project': 'Nullovation City', 'folder': CITY, 'base': 'main', 'started': now() - 9 * MIN, 'state': 'running', 'env': 'env-1', 'line': [], 'on': {}, 'merge': {}, 'finish': {}, 'reviewer': {}, 'tasks': [{'key': 'c1', 'title': 'x', 'branch': 'attack/c-1', 'kind': 'build', 'thread': 'mcp:c1', 'state': s, 'on': {}}]}
    watch([A(), other()], SAID); ev("() => Attack.close()"); pg.click('#btnAttack'); pg.wait_for_timeout(200)
    ok('Attack opens the attack that needs you', ev("() => Attack.building()") == gp, ev("() => Attack.building()"))
    ev(f"() => {{ Attack.close(); FullView.open('{nc}'); }}"); pg.wait_for_timeout(300); pg.click('#btnAttack'); pg.wait_for_timeout(200)
    ok('pressed inside a building under attack, that one\'s (14)', ev("() => Attack.building()") == nc and ev("() => Attack.shown()"), ev("() => Attack.building()"))
    ev(f"() => {{ Attack.close(); getProject('{nc}').attacks = []; changed(getProject('{nc}'), {{ touch: false }}); FullView.open('{nc}'); }}"); pg.wait_for_timeout(300); watch([A()], SAID); pg.click('#btnAttack'); pg.wait_for_timeout(200)
    ok('and inside one with none, as from the map', ev("() => Attack.building()") == gp, ev("() => Attack.building()"))

    # ---------- when your usage is back (17) ----------
    at = lambda h: ev(f"() => Usage.dayAt(Date.now() + {h} * 3600e3)")
    soon, half, far = at(1.7), at(11.9), at(12.2)
    ok(f'the hour alone while it is under 12 hours away, midnight between or not (17) ({soon}, {half}, {far})', re.fullmatch(r'at \d{1,2}:\d\d [AP]M', soon) and re.fullmatch(r'at \d{1,2}:\d\d [AP]M', half) and re.fullmatch(r'(today|[A-Z][a-z]+day) at \d{1,2}:\d\d [AP]M', far), (soon, half, far))
    watch([view({'k1': 'stopped'}, extra={'k1': {'back': now() + int(1.7 * 60 * MIN)}})], SAID)
    ok(f'on the row ({row("k1")})', word('k1') == 'Out of usage' and re.fullmatch(r'Back at \d{1,2}:\d\d [AP]M', row('k1')['sub']), row('k1'))
    ok(f'and in the leader\'s line ({line()})', re.fullmatch(r'We\u2019re out of usage until \d{1,2}:\d\d [AP]M\.', line()), line())

    # ---------- between two waves, a folder with files of yours starts all the same (A1) ----------
    ev(f"() => {{ const a = getProject('{gp}').attacks[0]; for (const x of a.tasks) {{ delete x.merged; delete x.version; }} }}")
    F = lambda states=None, **x: view(states or {'k1': 'merged', 'k2': 'merged', 'k3': 'merged', 'k4': 'let'}, extra={**{k: {'version': '1.0.%s' % k[1], 'mergedAt': now()} for k in ('k1', 'k2', 'k3')}, 'k4': {'letAt': now()}}, state='finished', ended=now(), pushed=True, **x)
    watch([F()], SAID, folders=dirty(3)); pg.wait_for_timeout(100)
    ok('files of yours in the folder do not hold the next wave, and it says how many stay', text('.s-ready .atk-start') == 'Start wave 2' and attr('.s-ready .atk-start', 'aria-disabled') == 'false' and '3 files changed there stay as they are. Each task starts from your last commit.' in texts('.s-ready .atk-test'), texts('.s-ready .atk-test'))
    ok('its number is in the plain font too', font('.atk-start .atk-num') == 'Readex Pro')
    watch([F()], SAID, running=False); ok('with T3 closed there, it says to open it, then start the wave', text('.atk-held') == 'T3 is closed: open it, then start it.' and attr('.atk-start', 'aria-disabled') == 'true' and not there('.atk-blocked'), (text('.atk-held'), text('.atk-blocked')))
    watch([F()], SAID)

    # ---------- an attack that is over keeps its rows (8) ----------
    ev(f"() => {{ const p = getProject('{gp}'); tickTask(p, {task(T1)}); changed(p); p.attackPlan = {{ at: 1, hand: 'made', waves: [{{ name: 'Beds you can draw', test: 'Draw two beds.', tasks: [{{ id: '{ids[T4]}' }}] }}, {{ name: 'Later', test: '', tasks: [{{ id: '{ids[T5]}' }}] }}] }}; const w = p.attacks[0].waves; w.length = 1; delete w[0].end; delete w[0].pushed; changed(p, {{ touch: false }}); }}")
    watch([F()], SAID); pg.wait_for_timeout(150)
    over = lambda: ev("() => [...document.querySelectorAll('.atk-over .atk-row')].map(r => [r.dataset.row, r.classList.contains('ticked'), r.querySelector('.atk-state').textContent, r.querySelector('.atk-tile').tagName])")
    ok('over, its rows stay, what you have not ticked first, a ticked one last with its tick (8)', over() == [['k2', False, 'Merged, 1.0.2', 'BUTTON'], ['k3', False, 'Merged, 1.0.3', 'BUTTON'], ['k4', False, 'Let go', 'BUTTON'], ['k1', True, 'Merged, 1.0.1', 'BUTTON']], over())
    ok('under what it came to', re.fullmatch(r'Started .+, took .+\. 3 of 4 merged and pushed\.', text('.atk-over > .atk-since') or ''), text('.atk-over > .atk-since'))
    ok('its leader said it, with nothing left to press for the attack', line().startswith('Done: three merged and pushed.') and not there('.atk-lead-side') and not there('.atk-foot'), (line(), text('.atk-foot')))
    until(pg, lambda: not there('#atkLeadLine.typing'), 6000); pg.screenshot(path=str(SHOTS / 'test143_over.png'))
    pg.click('.atk-over .atk-row[data-row="k2"] .atk-tile'); pg.wait_for_timeout(100); k = large(pg); ok('a tile opens its conversation', k == 't:mcp:th-k2', k)
    pg.mouse.move(4, 4)                                    # off the list, where no row moves under the pointer: the click left it on k2's tile
    ev(f"() => {{ tickTask(getProject('{gp}'), {task(T2)}); changed(getProject('{gp}')); }}")
    until(pg, lambda: [r[:2] for r in over()] == [['k3', False], ['k4', False], ['k1', True], ['k2', True]], 3000)
    ok('ticked now, it goes down with the ticked', [r[:2] for r in over()] == [['k3', False], ['k4', False], ['k1', True], ['k2', True]], over())
    pg.click('.atk-over .atk-row[data-row="k3"] .atk-row-title'); pg.wait_for_timeout(300)
    ok('a title opens its task', ev(f"() => FullView.isOpen() && FullView.currentId() === '{gp}'") and T3t in ev("() => (document.querySelector('#fvSide, .pv-side') || document.body).textContent"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); ev("() => FullView.isOpen() && FullView.close()"); pg.wait_for_timeout(200)

    # ---------- what is left of an attacked wave (18) ----------
    ok('a task let go of leaves its old wave for In no wave, the others staying (18)', planned() == [['Later', [T5]]], planned())
    ev(f"() => {{ Attack.open(); }}"); pg.click('[data-key="tile-new"]'); pg.wait_for_timeout(150); pg.click(f'[data-key="b-{gp}"]'); pg.wait_for_timeout(150)
    if attr('[data-key="loose"]', 'aria-expanded') == 'false': pg.click('[data-key="loose"]'); pg.wait_for_timeout(100)
    ok('where it is with the rest', T4 in loose() and texts('.atk-wave .atk-task-text') == [T5], (loose()[:3], texts('.atk-wave .atk-task-text')))
    ev(f"""() => {{ Attack.close(); const p = getProject('{gp}'); p.attackPlan = {{ at: 1, hand: 'made', waves: [{{ name: 'Beds you can draw', test: '', tasks: [{{ id: '{ids[T4]}' }}] }}, {{ name: 'Mine again', test: '', tasks: [{{ id: '{ids[T3t]}' }}, {{ id: '{ids[T4]}' }}].slice(0, 1) }}] }}; changed(p, {{ touch: false }}); Attack.open(); }}"""); pg.wait_for_timeout(150)
    ok('one an attack over before this left there goes as the panel opens, by its wave\'s name; one you made since stays', planned() == [['Mine again', [T3t]]], planned())
    ev(f"""() => {{ Attack.close(); const p = getProject('{gp}'), a = p.attacks[0]; a.stopped = true; p.attackPlan = {{ at: 1, hand: 'made', waves: [{{ name: 'Beds you can draw', test: '', tasks: [{{ id: '{ids[T4]}' }}] }}] }}; changed(p, {{ touch: false }}); Attack.open(); }}"""); pg.wait_for_timeout(150)
    ok('an attack you stopped keeps its wave, to attack again', planned() == [['Beds you can draw', [T4]]], planned())
    ev(f"() => {{ const p = getProject('{gp}'); delete p.attacks[0].stopped; delete p.attackPlan; changed(p, {{ touch: false }}); }}")

    # ---------- past attacks, a line each (9) ----------
    ev(f"""() => {{ const p = getProject('{gp}'), D = 864e5, t = p.todos; p.attacks.unshift({{ id: 'a0', at: Date.now() - 9 * D, end: Date.now() - 4 * D, folder: {json.dumps(FOLDER)}, stopped: true, dirty: 2, tasks: [{{ id: t[0].id, key: 'z1', title: t[0].text, branch: 'attack/z-1', ra: '', merged: Date.now() - 5 * D, version: '0.9.1' }}, {{ id: 'gone', key: 'z2', title: 'A task deleted since', branch: 'attack/z-2', ra: '' }}] }},
      {{ id: 'a1', at: Date.now() - 3 * D, end: Date.now() - 3 * D + 33 * {MIN}, folder: {json.dumps(FOLDER)}, tasks: [] }}); changed(p, {{ touch: false }}); Attack.close();
      localStorage.setItem('nullovation-city:attackSeen', JSON.stringify({{ upTo: Date.now(), ids: [] }})); Attack.open(); }}"""); pg.wait_for_timeout(200)
    past = lambda: texts('.atk-past-head')
    ok('a past attack is a line: its building, when, how long it took, and what it came to (9)', len(past()) == 3 and re.fullmatch(r'Garden planner\d+ \w+, \d{1,2}:\d\d [AP]M, \d+ (min|h).*3 of 4 merged and pushed', past()[0]) and past()[1].endswith('33 minNothing merged') and past()[2].endswith('5 daysStopped, 1 of 2 merged, not pushed'), past())
    ok('nothing of it is listed until it is opened', not there('.atk-past .atk-row'))
    pg.locator('.atk-past-head').nth(2).click(); pg.wait_for_timeout(200)
    ok('opened, its tasks are the rows they were', [r for r in ev("() => [...document.querySelectorAll('.atk-past .atk-row')].map(r => [r.querySelector('.atk-row-title').textContent, r.querySelector('.atk-state').textContent])")] == [['A task deleted since', 'Not finished'], [T1, 'Merged, 0.9.1']] and focus() == 'past:a0', (texts('.atk-past .atk-row'), focus()))
    ok('with what else it left to say', 'Your folder was left with 2 changes of the merge it stopped in.' in text('.atk-past-item:nth-child(3)'), text('.atk-past-item:nth-child(3)'))
    pg.locator('.atk-past-head').nth(0).click(); pg.wait_for_timeout(200)
    ok('several can stand open', len(ev("() => [...document.querySelectorAll('.atk-past .atk-rows')]")) == 2)
    pg.screenshot(path=str(SHOTS / 'test143_past.png'))
    pg.locator('.atk-past-head').nth(2).click(); pg.wait_for_timeout(150); ok('and fold again, the focus kept', len(ev("() => [...document.querySelectorAll('.atk-past .atk-rows')]")) == 1 and focus() == 'past:a0', focus())
    pg.locator('.atk-past .atk-row-title').first.click(); pg.wait_for_timeout(300); ok('a title there opens its task too', ev(f"() => FullView.isOpen() && FullView.currentId() === '{gp}'"))
    ev("() => FullView.close()"); pg.wait_for_timeout(200)

    # ---------- a wave that started by itself: its tasks as they were then (11) ----------
    ev(f"""() => {{ Attack.close(); const p = getProject('{gp}'), now = Date.now(); for (const t of p.todos) {{ delete t.round; delete t.needMock; }} p.attacks = [{{ id: 'aX', at: now - 50 * {MIN}, folder: {json.dumps(FOLDER)}, auto: true, tasks: [{{ id: '{ids[T3t]}', key: 'k3', title: {json.dumps(T3t)}, branch: 'attack/x-k3', ra: '', w: 'aX' }}],
      waves: [{{ id: 'aX', n: 1, name: '', test: '', at: now - 50 * {MIN} }}, {{ id: 'aY', n: 2, name: 'Times', test: '', tasks: [{{ id: '{ids[T4]}', key: 'k4', title: {json.dumps(T4)}, branch: 'attack/x-k4', ra: '' }}, {{ id: '{ids[T5]}', key: 'k5', title: {json.dumps(T5)}, branch: 'attack/x-k5', ra: '', mock: true }}] }}] }}]; changed(p, {{ touch: false }}); }}""")
    ev(f"([r, a]) => {{ const t = {task(T4)}; giveRound(t, makeRound({{ round: r, answers: a }}, 'round-x.json')); t.round.at = Date.now() - 20 * {MIN}; setNeedMock(t, true); setNeedMock({task(T5)}, false); changed(getProject('{gp}'), {{ touch: false }}); }}", [ROUND, ANS(2)])
    w1 = view({'k3': 'merged'}, which=[T3t], extra={'k3': {'version': '1.0.3', 'mergedAt': now()}}, state='finished', ended=now(), pushed=True)
    w2 = {**view({}, which=[T4, T5], id_='aY'), 'started': now()}
    watch([w1, w2], SAID); r = {x['key']: x for x in rec()['tasks']}
    ok('a wave that started by itself has its tasks as they stood then: a round answered since goes with it, and what it was asked for (11)', (r['k4']['ra'], r['k4'].get('mock'), r['k5']['ra'], r['k5'].get('mock')) == ('Plan File, Round 1', True, '', None) and r['k4']['w'] == 'aY', r)
    ok('its name is in quotes as the city says it', 'Wave 2 started by itself: \u201cTimes\u201d.' in toast(), toast())

    # ---------- a narrow panel ----------
    pg.set_viewport_size({'width': 700, 'height': 900}); ev(f"() => Attack.open(getProject('{gp}'))"); pg.wait_for_timeout(250)
    wide = ev("() => { const v = document.querySelector('#attackView'); return v.scrollWidth - v.clientWidth; }")
    ok(f'nothing runs off a narrow panel ({wide})', wide <= 0 and there('.atk-lead-side'), wide)
    until(pg, lambda: not there('#atkLeadLine.typing'), 6000); pg.screenshot(path=str(SHOTS / 'test143_narrow.png'))

    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
