"""Pass 116: Extra review, as the city shows it (1.0.24, his task "Add Extra review to an attack"; made his task "Make
Extra report a glorious feature", Extra Review, Round 2). Its button beside Attack and what the reviews run on, kept on the
building and sent with the attack; a task being reviewed, being fixed, and one whose review stopped, on its row; the page of
all of them, New until opened, each thing found answered there: a task, the next wave, or No; the message after the attack,
with its three numbers; the reviews under their tasks in the report; the button in a running attack; and the pictures gone
with their attack. And how a big feature was built (his task of that name, Rounds 1 and 2), folded to its headline under its
review, with Ask how it works, which a finished task with no story has alone. What is picked to be reviewed, everything together and Review it are test182's, the watcher's side is
test115's. Played with the Claude folder held in memory and the watcher's file written by hand."""
import json
from playwright.sync_api import sync_playwright
from testkit import bot_words, SOME, FILE, SHOTS, TEST_CITY, open_settings, close_settings, until, large, ready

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
    pg.goto(FILE); ready(pg); pg.evaluate("() => News._test.whole(true)")
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    KEYS = {'Draw the beds on a grid': 'k1', 'Save a plan as a file': 'k2', 'Add plant icons': 'k3', 'Tune the watering reminders': 'k4', 'Publish the app': 'k5'}
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    ON = {'going': 1, 'letting': 1, 'using': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'waving': 1, 'looking': 1, 'stopping': 1, 'chats': 1, 'env': 'env-1'}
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
    box = lambda: ev("() => { const e = document.querySelector('#atkReview'); return e ? [e.getAttribute('aria-pressed') === 'true', e.disabled, !!e.closest('.atk-box, .atk-go-row'), !!e.querySelector('.rvb-pic .ld-face, .rvb-pic canvas, .rvb-pic img'), !!e.querySelector('.rvb-z')] : null; }")
    plan = lambda: ev(f"() => getProject('{gp}').attackPlan || {{}}")
    ok('Extra review is a button beside Attack, a leader out of it, asleep until pressed', box() == [False, False, True, True, True] and not has('[data-key="ag-review"]'), box())
    pg.click('[data-key="more-extra"]'); pg.wait_for_timeout(80)
    pg.click('[data-key="more-extra"]')
    pg.click('#atkReview'); pg.wait_for_timeout(100)
    ok('pressed, it is awake and kept on the building, with what the reviews run on beside the merges\'', box()[0] and plan().get('review') is True and has('[data-key="ag-review"]') and not box()[4] and ev("() => document.activeElement.id") == 'atkReview', (box(), plan()))
    pg.click('[data-key="ag-review"]'); pg.wait_for_timeout(100)
    pg.click('.atk-foot .atk-agents [data-key^="al-"]:has-text("Claude Opus 5.6")'); pg.wait_for_timeout(100)
    ok('a model of its own picked for them, beside the merges', plan()['reviewer']['model'] == 'claude-opus-5-6' and 'merge' not in plan() and bot_words(pg, '[data-key="ag-review"]').startswith('Opus 5.6'), plan())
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
    ok('it stays as you left it for the next attack', box()[0] is True)
    idle(reviewing=0)
    ev(f"() => Attack._test.pick('{gp}', getProject('{gp}').todos.filter(t => !t.done).slice(0, 2).map(t => t.id))"); pg.wait_for_timeout(100)
    n = len(files('^t3/attack-')); pg.click('#atkGo'); pg.wait_for_timeout(300)
    d = [f for f in files('^t3/attack-[^/]*$') if f.get('kind') == 't3-attack'][-1]
    ok('an attack started so asks for no review', 'review' not in d and 'review' not in rec(), list(d))

    # ---------- on the rows ----------
    ev(f"""(ks) => {{ const p = getProject('{gp}'), now = Date.now(); p.attacks = [{{ id: 'aX', at: now - 38 * 60000, folder: {json.dumps(FOLDER)}, waves: [{{ id: 'aX', n: 1, name: '', at: now - 38 * 60000 }}],
      tasks: Object.entries(ks).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '', w: 'aX' }})) }}]; changed(p, {{ touch: false }}); }}""", KEYS)
    ev(f"() => {{ const a = getProject('{gp}').attacks[0]; a.review = true; }}")
    PNG = "async () => { const c = document.createElement('canvas'); c.width = 900; c.height = 560; const x = c.getContext('2d'); x.fillStyle = '#8CC084'; x.fillRect(0, 0, 900, 560); x.fillStyle = '#7A4E3A'; for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) x.fillRect(70 + i * 200, 60 + j * 160, 160, 110); const b = await new Promise(r => c.toBlob(r, 'image/png')); window.__sub.set('t3/attack-aX/review-k1.png', { text: b, t: Date.now() }); }"
    ev(PNG)
    now = lambda: ev('() => Date.now()'); T0 = now()
    R1 = {'thread': 'mcp:rv-k1', 'at': T0 - 300000, 'fixedAt': T0 - 120000, 'picture': 'review-k1.png', 'tried': 'Opened a new plan, drew four beds and dragged one across the grid. It snapped into place each time.',
          'critical': [{'title': 'A bed dragged off the grid is lost', 'why': 'It disappears and cannot be brought back.'}, {'title': 'The grid hides the paths', 'why': 'You cannot see where to walk.', 'left': 'The paths are drawn over it.'}],
          'rest': [{'title': 'Undo for moving a bed', 'text': 'A bed moved by mistake has to be dragged back by hand.'}, {'title': 'A finer grid for herbs', 'text': 'Small pots take a whole square.'}, {'title': 'Say how big a square is'}],
          'read': [{'place': 'src/js/beds.js:120', 'why': 'Every plan is saved here. A mistake would lose one.'}, {'place': '../elsewhere.js', 'why': 'Outside the folder.'}]}
    R1['built'] = {'by': 'righted', 'head': 'A bed no longer looks at `every` square', 'text': ['Each bed asked all 400 squares if it was on them.', 'Now `snap()` in `beds.js` works out the one square under <b>its corner</b>.'],
          'numbers': {'what': 'Time to drop a bed', 'rows': [{'name': '40 beds', 'before': '80 ms', 'now': '4 ms'}, {'name': '90 beds', 'before': '160 ms', 'now': '5 ms'}], 'note': 'On a laptop.'}, 'watch': 'A plan wider than 200 squares.', 'made': 'Canvas, and one number kept for each bed.'}
    V1 = {'k1': {'version': '1.0.1', 'review': R1}}
    RV = lambda k, **o: {'step': 'review', 'review': {'thread': 'mcp:rv-' + k}, **o}
    MERGING = {'thread': 'mcp:merge', 'state': 'merging', 'current': 'k1'}
    watch({'k1': 'merging', 'k2': 'reviewing', 'k3': 'reviewing', 'k4': 'fixing', 'k5': 'working'}, merge=MERGING, extra={'k1': {'review': R1}, 'k2': RV('k2'), 'k3': RV('k3', why='Open the garden in a browser'),
          'k4': {'step': 'fix', 'review': {'thread': 'mcp:rv-k4', 'at': T0, 'critical': [{'title': 'No sound at night'}], 'rest': [], 'read': []}}})
    pg.click('[data-key="more-about"]')
    ok('a task being reviewed says so on its tile, at work', row('k2') == {'tone': 't-work', 'word': 'Being reviewed', 'sub': None, 'why': None, 'then': None, 'act': None}, row('k2'))
    ok('what runs, while something does, is on its tooltip', row('k3')['sub'] is None and ev("() => document.querySelector('.atk-row[data-row=\"k3\"] .atk-tile').title").startswith('Open the garden in a browser.'), row('k3'))
    def tile(key):
        """The conversation a row's tile opens."""
        ev("(k) => document.querySelector('[data-key=\"k-' + k + '\"]').click()", key)
        return large(pg)
    k = tile('k2'); ok('its tile opens the review\u2019s conversation, not the task\u2019s', k == 't:mcp:rv-k2', k)
    ok('one being fixed says how much, in its own conversation', (row('k4')['word'], row('k4')['sub'], row('k4')['tone']) == ('Fixing 1 problem', None, 't-work') and tile('k4') == 't:mcp:th-k4', row('k4'))
    line = lambda k: text(f'.atk-row[data-row="{k}"] .atk-reviewed')
    ok('a review that is in says what it came to, on its row', line('k2') is None and '3' in line('k1') and has('.atk-row[data-row="k1"] .atk-read-it.unread'), (line('k1'), line('k4')))
    top = lambda: ev("() => { const e = document.querySelector('.rvl'); return e ? [e.classList.contains('new'), ...[...e.querySelectorAll('p b')].map(b => +b.textContent.match(/\\d+/)[0]), ...[...e.querySelectorAll('p span')].map(b => +b.textContent.match(/\\d+/)[0])] : null; }")
    ok('one line at the top says how many, how many not read, and how many to answer', top() == [True, 2, 2, 3], top())       # the one being fixed is in too
    ok('none of it asks anything of you: no red dot, no !', not has('.atk-btn-dot') and not has('.atk-lead-alert'))
    ok('the record keeps the report, not what is still going on', ev(f"() => {{ const a = getProject('{gp}').attacks[0]; return [a.tasks[0].review.rest.length, a.tasks[0].review.env, !!a.tasks[1].review]; }}") == [3, 'env-1', False])
    ok('a reviewed row has the small stamp, the magnifier while nobody holds Reviews', ev("() => [...new Set([...document.querySelectorAll('.atk-row .atk-reviewed .rv-stamp.small')].map(s => s.dataset.mark))]") == ['glass'])
    pg.mouse.move(1400, 20); pg.screenshot(path=str(SHOTS / 'test116_rows.png'))

    # ---------- the page of them ----------
    items = lambda: ev("() => [...document.querySelectorAll('.rvi')].map(e => [e.dataset.id, e.classList.contains('on'), e.classList.contains('unread')])")
    pg.click('.atk-row[data-row="k1"] .atk-read-it'); until(pg, "() => !!document.querySelector('.rv-pic img') && document.querySelector('.rv-pic img').naturalWidth > 0")
    ok('it opens over the city, on that task, every review a line, new until opened', items() == [['k1', True, True], ['k4', False, True]], items())
    ok('its picture is there, read from the Claude folder, a click away from its full size', ev("() => { const i = document.querySelector('.rv-pic img'); return [i.naturalWidth, i.closest('a').target, i.closest('a').href.startsWith('blob:')]; }") == [900, '_blank', True])
    must = ev("() => [...document.querySelectorAll('.rvi.on .rv-must > li')].map(l => l.textContent)")
    ok('what was fixed is on top, with what Claude left and why', len(must) == 2 and 'A bed dragged off the grid is lost' in must[0] and all(v in must[1] for v in ('The grid hides the paths', 'The paths are drawn over it.')) and not has('.rvi.on .rv-must.open'), must)
    ok('what is to look at is under it', ev("() => { const a = document.querySelector('.rvi.on .rv-must'), b = document.querySelector('.rvi.on .rvf-list'); return !!(a.compareDocumentPosition(b) & 4); }"))
    places = ev("() => [...document.querySelectorAll('.rv-place')].map(e => [e.tagName, e.textContent, e.getAttribute('href')])")
    ok('the places to read open in the building\u2019s folder, and one outside it is only words', places[0][:2] == ['A', 'src/js/beds.js:120'] and places[0][2].endswith('garden/src/js/beds.js') and places[1][:2] == ['SPAN', '../elsewhere.js'], places)
    hb = lambda at='': ev("(s) => { const e = document.querySelector(s + ' .hb'); if (!e) return null; const q = s => [...e.querySelectorAll(s)]; return { open: e.querySelector('.hb-head').getAttribute('aria-expanded') === 'true' && !!e.querySelector('.hb-body'), code: q('code').map(c => c.textContent), paras: q('.hb-body > p').length, bars: q('.hb-nums u').map(u => u.style.width), bits: q('.hb-bit').length, face: !!e.querySelector('.hb-by .rv-face'), ask: !!e.querySelector('.hb-ask') }; }", at)
    ok('how it was built is folded to its headline, after what its review found', hb('.rvi.on') == {'open': False, 'code': ['every'], 'paras': 0, 'bars': [], 'bits': 0, 'face': False, 'ask': False} and ev("() => !!(document.querySelector('.rvi.on .rvi-body').compareDocumentPosition(document.querySelector('.rvi.on .hb')) & 4)"), hb('.rvi.on'))
    pg.click('.rvi.on .hb-head'); got = hb('.rvi.on')
    ok('opened: the story with its names as code, the numbers as bars, what to watch for, what it is made with, who checked it', got == {'open': True, 'code': ['every', 'snap()', 'beds.js'], 'paras': 2, 'bars': ['50%', '3%', '100%', '3%'], 'bits': 3, 'face': True, 'ask': True}, got)
    ok('its words are words, never page', '<b>its corner</b>' in text('.rvi.on .hb-body') and ev("() => document.activeElement.className") == 'hb-head')
    ev("() => document.querySelector('.rvi.on .hb').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(300); pg.screenshot(path=str(SHOTS / 'test116_built.png')); pg.click('.rvi.on .hb-head')
    ok('and it folds again', hb('.rvi.on')['open'] is False)
    ok('it fits its popup', ev("() => { const m = document.querySelector('.modal.rv'); return m.scrollWidth <= m.clientWidth; }"))
    pg.wait_for_timeout(350); pg.screenshot(path=str(SHOTS / 'test116_report.png'))
    todos = lambda: ev(f"() => getProject('{gp}').todos.map(t => [t.text, t.description, t.milestoneId])")
    review = lambda k='k1': ev(f"(k) => getProject('{gp}').attacks[0].tasks.find(t => t.key === k).review", k)
    ok('opened, it is read, and that is kept', review()['seen'] > 0 and 'seen' not in review('k4'), review())
    ms = ev(f"() => getProject('{gp}').todos.find(t => t.text === 'Draw the beds on a grid').milestoneId"); n = len(todos())
    pg.click('[data-key="t-aX-k1-r0"]'); pg.wait_for_timeout(150)
    made = [t for t in todos() if t[0] == 'Undo for moving a bed']
    ok('Make it a task: it is beside the one reviewed, described, and in its place here to change', len(todos()) == n + 1 and made == [['Undo for moving a bed', 'A bed moved by mistake has to be dragged back by hand.', ms]] and has('.rvf.added[data-id="aX-k1-r0"] .rvf-title'), made)
    pg.fill('.rvf.added .rvf-title', 'Undo moving a bed'); pg.fill('.rvf.added .rvf-desc', 'One step back is enough.'); pg.keyboard.press('Tab'); pg.wait_for_timeout(100)
    ok('its title and description are changed there', ['Undo moving a bed', 'One step back is enough.', ms] in todos(), todos()[-1])
    pg.screenshot(path=str(SHOTS / 'test116_added.png'))
    pg.click('[data-key="b-aX-k1-r0"]'); pg.wait_for_timeout(150)
    ok('Take it back: the task goes and it asks again', len(todos()) == n and has('[data-key="t-aX-k1-r0"]') and 'task' not in review()['rest'][0])
    pg.click('[data-key="n-aX-k1-r1"]'); pg.wait_for_timeout(100)
    ok('No is kept, and is undone in its place', review()['rest'][1].get('no') is True and has('.rvf.no[data-id="aX-k1-r1"]') and not pg.click('[data-key="u-aX-k1-r1"]') and 'no' not in review()['rest'][1], review()['rest'])
    pg.click('[data-key="n-aX-k1-r1"]'); pg.wait_for_timeout(100)
    waves = lambda: ev(f"() => (getProject('{gp}').attacks[0].waves || []).map(w => [w.n, !!w.at, (w.tasks || []).map(t => t.title)])")
    pg.click('[data-key="w-aX-k1-r0"]'); pg.wait_for_timeout(200)
    ok('Add to a new wave: the attack has a second one, with the task in it, what it builds now the first', waves() == [[1, True, []], [2, False, ['Undo for moving a bed']]] and ev(f"() => getProject('{gp}').attacks[0].tasks.every(t => t.w === 'aX')"), waves())
    pg.click('[data-key="rv-all"]'); pg.wait_for_timeout(200)
    ok('the button at the foot adds all that is not answered, and not the one you said No to', waves()[1][2] == ['Undo for moving a bed', 'Say how big a square is'] and not has('[data-key="rv-all"]'), waves())
    pg.screenshot(path=str(SHOTS / 'test116_wave.png'))
    for i in (2, 0): pg.click(f'[data-key="b-aX-k1-r{i}"]'); pg.wait_for_timeout(120)
    ok('taken back, the wave made for them goes, and the attack is as it was', waves() == [[1, True, []]], waves())
    for i in (0, 2): pg.click(f'[data-key="t-aX-k1-r{i}"]'); pg.wait_for_timeout(120)
    ev("() => persistNow()"); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc closes it, the focus back where it was opened', not has('.modal.rv') and ev("() => document.activeElement.dataset.key") == 'rv-aX-k1', ev("() => document.activeElement.dataset.key"))
    ok('the row says it is read, and the line at the top counts the other', not has('.atk-row[data-row="k1"] .atk-read-it.unread') and top() == [True, 2, 1], top())
    ev("() => T3.readWatch()"); pg.wait_for_timeout(200)
    ok('the next word from the watcher keeps what you did with it', [bool(x.get('task')) for x in review()['rest']] == [True, False, True] and review()['rest'][1].get('no') is True and review()['seen'] > 0, review()['rest'])
    tid = review()['rest'][0]['task']
    ev(f"() => FullView.openTask('{gp}', '{tid}')"); pg.wait_for_timeout(300)
    ok('the task made of it says who suggested it, and opens its review', has('.rvk .rv-face') and 'Draw the beds on a grid' in text('.rvk'), text('.rvk'))
    pg.screenshot(path=str(SHOTS / 'test116_task.png'))
    pg.click(f'[data-key="rk-{tid}"]'); pg.wait_for_timeout(200); ok('on that review', items()[0][:2] == ['k1', True], items()); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('and its row in the building wears their face', has(f'.task[data-id="{tid}"] .rv-by'))
    pg.screenshot(path=str(SHOTS / 'test116_list.png'))
    ev(f"() => FullView.openTask('{gp}', getProject('{gp}').todos.find(t => t.text === 'Draw the beds on a grid').id)"); pg.wait_for_timeout(300)
    ok('the task that was reviewed has its review in its panel', has('.pv-task-reviewed .atk-read-it') and not has('.rvk'))
    ok('with how it was built under it', (hb('.pv-task-ed') or {}).get('open') is False, hb('.pv-task-ed'))
    pg.click('.pv-task-ed .hb-head'); pg.wait_for_timeout(150); pg.screenshot(path=str(SHOTS / 'test116_built_task.png'))
    box1 = lambda: ev("() => { const t = document.querySelector('#chText-full'); return Chat.isFull() && t ? [t.value, document.activeElement === t] : null; }")
    pg.click('.pv-task-ed .hb-ask'); pg.wait_for_timeout(200); got = box1(); k = large(pg)
    ok('Ask how it works opens the conversation of the Claude that built it, the headline in its box to finish', k == 't:mcp:th-k1' and got and 'A bed no longer looks at every square' in got[0] and got[1] and not files('^t3/send-'), (k, got))
    ev(f"() => FullView.openTask('{gp}', getProject('{gp}').todos.find(t => t.text === 'Draw the beds on a grid').id)"); pg.wait_for_timeout(200)
    ev("() => { const t = document.querySelector('.pv-task-ed .hb-ask'); if (!t) document.querySelector('.pv-task-ed .hb-head').click(); document.querySelector('.pv-task-ed .hb-ask').click(); }"); pg.wait_for_timeout(200)
    ok('pressed again it is asked once', box1()[0] == got[0], box1()); large(pg)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); ev("() => { FullView.close(); Attack.open(); }"); pg.wait_for_timeout(200)

    # ---------- a review that stops, or asks ----------
    watch({'k1': 'merged', 'k2': 'stopped', 'k4': 'stopped'}, extra={**V1, 'k2': RV('k2', why='Its turn ended without a review.'), 'k4': {'step': 'fix', 'why': 'API Error: 529 Overloaded', 'review': {'thread': 'mcp:rv-k4', 'at': T0, 'critical': [{'title': 'No sound at night'}], 'rest': [], 'read': []}}})
    r = row('k2'); acts = lambda k: ev(f"""() => [...document.querySelectorAll('.atk-row[data-row="{k}"] .atk-acts .btn, .atk-row[data-row="{k}"] .atk-let')].map(b => b.textContent).sort()""")
    ok('a review that stopped says why, with Carry on and a way on without it', (r['tone'], r['word'], r['why']) == ('t-fail', 'Review stopped', 'Its turn ended without a review.') and acts('k2') == ['Carry on', SOME, 'Let go'], (r, acts('k2')))
    ok('a fix that stopped has Carry on, and no way around it', row('k4')['word'] == 'Fix stopped' and acts('k4') == ['Carry on', 'Let go'], (row('k4'), acts('k4')))
    ok('now it asks for you: the red dot and the !', has('.atk-btn-dot') and has('.atk-lead-alert'))
    pg.click('[data-key="skip-k2"]'); pg.wait_for_timeout(250); f = files('^t3/tune-')
    ok('Go on without it asks the watcher, naming only the attack and the task', len(f) == 1 and {k: f[0][k] for k in ('kind', 'attack', 'do', 'key')} == {'kind': 't3-attack-tune', 'attack': 'aX', 'do': 'skip', 'key': 'k2'} and row('k2')['word'] == 'Going on', (f, row('k2')))
    watch({'k1': 'merged', 'k2': 'stopped'}, extra={**V1, 'k2': RV('k2', why='x y')})
    watch({'k1': 'merged', 'k2': 'stopped'}, extra={**V1, 'k2': RV('k2', back=now() + 3600000)})
    ok('out of usage in it asks nothing of you', acts('k2') == ['Let go'], (row('k2'), acts('k2')))
    watch({'k1': 'merged', 'k2': 'waiting'}, extra={**V1, 'k2': RV('k2')}, threads=[{'id': 'mcp:rv-k2', 'env': 'env-1', 'title': 'Attack review', 'status': 'waiting', 'folder': FOLDER, 'updated': 1, 'pending': 1, 'approval': True}])
    ok('one that waits for your OK opens where it asks', tile('k2') == 't:mcp:rv-k2', row('k2'))

    # ---------- the button in the running attack ----------
    watch({'k1': 'merged'}, extra=V1)
    ok('in the running attack the button is that attack\u2019s, with what the reviews run on', box()[0] is True and bot_words(pg, '[data-key="ag-run:review"]') == 'Opus 5.6, High', (box(), bot_words(pg, '[data-key="ag-run:review"]')))
    pg.click('#atkReview'); pg.wait_for_timeout(250); f = files('^t3/tune-')[-1]
    ok('back to sleep, the watcher is asked, and it stays as you set it until the watcher says so', (f['do'], f['on']) == ('review', False) and box()[0] is False, (f, box()))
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

    # ---------- the end: one message, the report, and the tab that stays ----------
    R3 = {'thread': 'mcp:rv-k3', 'at': T0, 'tried': 'Opened every plant.', 'critical': [], 'rest': [{'title': 'Icons for herbs'}], 'read': []}
    ev("() => { window.__sub.delete('s-rv.json'); window.__sub.delete('s-k4.json'); }")
    V1['k4'] = {'review': {'thread': 'mcp:rv-k4', 'at': T0, 'fixedAt': T0 + 1, 'critical': [{'title': 'No sound at night'}], 'rest': [], 'read': []}}
    ALL = {k: 'merged' for k in ('k1', 'k2', 'k3', 'k4', 'k5')}
    watch(ALL, extra={**V1, 'k3': {'review': R3}}, att={'state': 'finished', 'ended': now(), 'pushed': True}); pg.wait_for_timeout(200)
    told = lambda: ev("() => News._test.state().items.filter(i => i.moment === 'review').map(i => [i.v.what, i.ref.attack])")
    ok('as the attack ends one message about its reviews waits in News', told() == [[SOME, 'aX']], told())
    watch(ALL, extra={**V1, 'k3': {'review': R3}}, att={'state': 'finished', 'ended': now(), 'pushed': True}); ok('and is not said again', len(told()) == 1)
    ev(f"() => {{ MapView.select('{gp}'); }}"); pg.wait_for_timeout(400)
    nums = lambda: ev("() => { const e = document.querySelector('.rvn-row'); return e && e.offsetWidth ? [...e.querySelectorAll('b')].map(b => +b.textContent) : null; }")
    for _ in range(6):
        if nums() or not has('#ldFlipNext-card'): break
        pg.click('#ldFlipNext-card'); pg.wait_for_timeout(120)
    ok('on the card, with how many were reviewed, fixed and are to answer', nums() == [3, 2, 1], nums())
    pg.screenshot(path=str(SHOTS / 'test116_news.png'))
    ev("() => { [...document.querySelectorAll('.ld-read')].find(b => b.closest('.lc, .ld-card, .bubble, #bubble') && b.offsetWidth).click(); }"); pg.wait_for_timeout(300)
    under = lambda: ev("() => [...document.querySelectorAll('.arep .arep-did li[data-rv]')].map(l => [l.dataset.rv, !!l.querySelector('.rvi-body')])")
    ok('it opens the report, each review under its task, at the first not read', under() == [['k1', False], ['k3', True], ['k4', False]], under())
    ok('how it was built is under its task there too, and a task with no story has Ask how it works alone', hb('.arep li[data-rv="k1"]')['open'] is False and ev("() => [...document.querySelectorAll('.arep .arep-did-text .hb-ask')].map(b => b.dataset.key).sort()") == ['how-k2', 'how-k3', 'how-k4', 'how-k5'], hb('.arep li[data-rv="k1"]'))
    ok('a task whose review brought no picture shows none', not has('.rvu .rv-pic'))
    ok('and is read: it leaves News', told() == [])
    pg.screenshot(path=str(SHOTS / 'test116_under.png'))
    ok('once the attack is over, what is left goes to a new attack', has('[data-key="w-aX-k3-r0"]') and has('[data-key="rv-all"]'))
    pg.click('[data-key="rv-all"]'); pg.wait_for_timeout(300)
    ok('New attack opens on the building with it picked, and nothing starts', not has('.modal.rv') and ev("() => [Attack._test.shows(), Attack.building()]") == ['new', gp]
       and ev(f"() => Attack._test.picked().map(id => getProject('{gp}').todos.find(t => t.id === id).text)") == ['Icons for herbs'] and ev(f"() => getProject('{gp}').attacks.length") == 1, ev("() => Attack._test.picked()"))
    ok('with the face of who suggested it on its row', has('.atk-task .rv-by'))
    pg.screenshot(path=str(SHOTS / 'test116_new.png'))
    ok('the attack that is over keeps its tab, with an x', has('[data-key="tile-aX"]') and has('[data-key="tx-aX"]') and not has('.atk-past-item'))
    pg.click('[data-key="tile-aX"]'); pg.wait_for_timeout(200)
    ok('and its reviews, one line over its rows, each on its own', ev("() => document.querySelectorAll('.atk-over .atk-row .atk-reviewed').length") == 3 and len(top()) >= 2, top())
    ev(f"() => {{ const y = getProject('{gp}').attacks[0].tasks.find(t => t.key === 'k3').review.rest[0]; getProject('{gp}').todos = getProject('{gp}').todos.filter(t => t.id !== y.task); delete y.task; changed(getProject('{gp}')); Attack.refresh(); }}")
    pg.click('[data-key="tx-aX"]'); pg.wait_for_timeout(200)
    ok('put away, it is in Past attacks, which says what was not answered', not has('[data-key="tile-aX"]') and has('.atk-past-item') and '1' in (text('.atk-past-item .rv-count') or ''), text('.atk-past'))
    pg.screenshot(path=str(SHOTS / 'test116_past.png'))

    # ---------- kept, and read with care ----------
    back = ev(f"() => {{ const p = JSON.parse(JSON.stringify(getProject('{gp}'))); p.attacks[0].tasks[2].review = {{ at: 'x', rest: [1] }}; p.attacks[0].tasks[0].review.rest.push({{ text: 'no title' }}, ...Array.from({{ length: 20 }}, (_, i) => ({{ title: 'More ' + i }}))); const q = sanitizeProjects([p])[0].p; return [q.attacks[0].review, q.attacks[0].tasks[0].review.rest.length, q.attacks[0].tasks[0].review.rest[0].task === p.attacks[0].tasks[0].review.rest[0].task, 'review' in q.attacks[0].tasks[2], q.attackPlan.review, q.attackPlan.reviewer.model, JSON.stringify(q.attacks[0].tasks[0].review.built) === JSON.stringify(p.attacks[0].tasks[0].review.built), readBuilt({{ built: {{ head: 'x', text: [] }} }}), readBuilt({{ built: {{ head: 'x', text: ['a', 3, 'b', 'c', 'd'], numbers: {{ rows: [{{ name: 'n' }}] }}, by: 'me' }} }})]; }}")
    ok('the city reads it back, with care', back == [True, 8, True, False, True, 'claude-opus-5-6', True, {}, {'built': {'head': 'x', 'text': ['a', 'b', 'c'], 'by': 'told'}}], back)
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(300); ev(f"() => Reviews.open(getProject('{gp}'), getProject('{gp}').attacks[0])"); pg.wait_for_timeout(300)
    wide = ev("() => { const m = document.querySelector('.modal.rv'), r = m.getBoundingClientRect(); return [m.scrollWidth - m.clientWidth, document.documentElement.scrollWidth - 390, [...m.querySelectorAll('*')].filter(e => e.getBoundingClientRect().right > r.right).map(e => e.tagName + '.' + e.className).slice(0, 6)]; }")
    ok('on a phone the report fits', wide[0] <= 0 and wide[1] <= 0, wide)
    ev("() => document.querySelector('.arep li[data-rv=\"k1\"] .hb-head').click()"); pg.wait_for_timeout(150); ok('with how it was built open too', ev("() => { const m = document.querySelector('.modal.rv'); return m.scrollWidth - m.clientWidth; }") <= 0)
    ev("() => document.querySelector('.hb').scrollIntoView()"); pg.screenshot(path=str(SHOTS / 'test116_phone.png'))
    pg.keyboard.press('Escape'); pg.set_viewport_size({'width': 1440, 'height': 1000})
    # ---------- its pictures go with the attack ----------
    had = ev("() => window.__sub.has('t3/attack-aX/review-k1.png')")
    ev(f"() => deleteProject('{gp}')"); pg.wait_for_timeout(200)
    ok('a building deleted takes its reviews\u2019 pictures along, off the PC', had and not ev("() => window.__sub.has('t3/attack-aX/review-k1.png')"))
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
