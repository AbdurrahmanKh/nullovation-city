"""Pass 120: reading a task's code before it lands, as the city shows it (his task "Attack System for building real apps":
"when I am doing a real project, I'd like to read the code for the branches I created"; Reading an Attack's Code, Round
1). The box beside Extra review, kept on the building and sent with the attack; a merge that waits in your folder on its
task's row, with how much it changed, Commit it, Claude's notes for reading it and Let go; the red dot and the leader's
word while it waits; Commit it as an ask that names only the attack and the task; a change Claude makes at your word, and
the commit; the box in a running attack; a watcher from before. Played with the Claude folder held in memory and the
watcher's file written by hand; the watcher's side is test119's."""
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
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t120')) { sessionStorage.setItem('nc-t120', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    KEYS = {'Draw the beds on a grid': 'k1', 'Save a plan as a file': 'k2', 'Add plant icons': 'k3', 'Tune the watering reminders': 'k4', 'Publish the app': 'k5'}
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    def about():                                            # what the ? over the rows says (Attack UX: Intention, Round 1)
        if not ev("() => !!document.querySelector('.atk-run-main .atk-says')"): pg.click('[data-key="more-about"]'); pg.wait_for_timeout(80)
        return text('.atk-run-main .atk-says')
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    ON = {'going': 1, 'letting': 1, 'using': 1, 'trying': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'waving': 1, 'stopping': 1, 'chats': 1, 'env': 'env-1'}
    def watch(states, extra=None, merge=None, line=(), att=None, **kw):
        ts = [{'key': k, 'title': t, 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, 'state': states.get(k, 'working'), **(extra or {}).get(k, {})} for t, k in KEYS.items()]
        a = {'id': 'aX', 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': 0, 'state': 'running', 'env': 'env-1', 'line': list(line), 'merge': merge or {'thread': 'mcp:merge', 'state': 'idle'}, 'finish': {}, 'tasks': ts, 'readFirst': True, **(att or {})}
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.17', 'threads': [], 'attacking': 1, **ON,
            'attacks': [a], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    row = lambda k: ev(f"""() => {{ const r = document.querySelector('.atk-row[data-row="{k}"]'), q = s => {{ const e = r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }};
      return {{ tone: [...r.classList].find(c => /^t-/.test(c)), word: q('.atk-state'), sub: q('.atk-tile-sub'), why: q('.atk-state-why:not(.atk-state-then)'), then: q('.atk-state-then'), act: q('.atk-act') }}; }}""")
    # ---------- the box beside Extra review ----------
    def idle(**kw):
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.17', 'threads': [], 'attacking': 1, **ON,
            'attacks': [], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw}); ev("() => T3.readWatch()"); pg.wait_for_timeout(250)
    idle(); ev("() => { Attack.open(); }"); pg.click(f'[data-key="b-{gp}"]'); pg.wait_for_timeout(200)
    box = lambda: ev("() => { const e = document.querySelector('#atkFirst'); return e ? [e.checked, e.disabled, e.closest('label').textContent.trim(), !!e.closest('.atk-go-row')] : null; }")
    tip = lambda: ev("() => document.querySelector('#atkFirst').closest('label').title")
    plan = lambda: ev(f"() => getProject('{gp}').attackPlan || {{}}")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    ok('I read the code first is a box beside Attack, after Extra review, off until ticked', box() == [False, False, 'I read the code first', True]
       and ev("() => { const a = document.querySelector('#atkReview'), b = document.querySelector('#atkFirst'); return !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING); }"), box())
    ok('it says what it does', 'waits there, not committed, until you have read it and press Commit it' in tip(), tip())
    pg.click('#atkFirst'); pg.wait_for_timeout(100)
    ok('ticked, it is kept on the building, the focus still on it', box()[0] and plan().get('readFirst') is True and ev("() => document.activeElement.id") == 'atkFirst', plan())
    upd = ev(f"() => getProject('{gp}').updatedAt")
    for t in list(KEYS)[:2]: pg.check(f'.atk-task:has-text("{t}") input.cb')
    ev("() => { const v = document.querySelector('#attackView'); v.scrollTop = v.scrollHeight; }"); pg.mouse.move(1400, 20)
    pg.screenshot(path=str(SHOTS / 'test120_box.png'))
    pg.click('#atkGo'); pg.wait_for_timeout(300)
    d = [f for f in files('^t3/attack-[^/]*$') if f.get('kind') == 't3-attack'][-1]; rec = lambda: ev(f"() => getProject('{gp}').attacks[getProject('{gp}').attacks.length - 1]")
    ok('the attack asks for it, once for all its tasks', d.get('readFirst') is True and all('readFirst' not in t for t in d['tasks']) and 'review' not in d, {k: v for k, v in d.items() if k != 'tasks'})
    ok('and the record says so', rec().get('readFirst') is True, rec())
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(100)
    ok('the box stays as you left it for the next attack', box()[0] is True)
    idle(readFirst=0)
    ok('with a T3 setup from before it, it says to run it again, and Settings, Links does too', tip() == 'Run the T3 setup again first, in Settings, Links'
       and ev("() => T3.watchWords()").endswith(' Run the T3 setup again, and in an attack you can read each task\u2019s code before it is committed.'), ev("() => T3.watchWords()"))
    ev(f"() => Attack._test.pick('{gp}', getProject('{gp}').todos.filter(t => !t.done).slice(0, 2).map(t => t.id))"); pg.wait_for_timeout(100)
    ok('and the foot says each task is committed without waiting until then', text('#atkWhy') == 'Run the T3 setup again, in Settings, Links: until then each task is committed without waiting for you.', text('#atkWhy'))
    pg.click('#atkGo'); pg.wait_for_timeout(300)
    d = [f for f in files('^t3/attack-[^/]*$') if f.get('kind') == 't3-attack'][-1]
    ok('an attack started so does not ask for it', 'readFirst' not in d and 'readFirst' not in rec(), list(d))

    # ---------- a merge that waits to be read, on its task's row ----------
    ev(f"""(ks) => {{ const p = getProject('{gp}'), now = Date.now(); p.attacks = [{{ id: 'aX', at: now - 38 * 60000, folder: {json.dumps(FOLDER)}, readFirst: true,
      tasks: Object.entries(ks).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '' }})) }}]; changed(p, {{ touch: false }}); }}""", KEYS)
    T0 = ev('() => Date.now()')
    NOTES = {'at': T0 - 60000, 'version': '1.0.1', 'size': {'files': 3, 'added': 412, 'removed': 37},
             'order': [{'place': 'src/js/beds.js:120', 'why': 'Every bed is placed here: the rest follows from it.'}, {'place': 'src/style.css'}, {'place': '../elsewhere.js', 'why': 'Outside the folder.'}, {'why': 'no place'}],
             'doubts': ['A bed dragged off the grid snaps back. Nobody said what should happen.', 7], 'try': ['Open a plan.', 'Drag a bed across the grid.']}
    READY = {'thread': 'mcp:merge', 'state': 'ready', 'current': 'k1', 'ready': NOTES}
    watch({'k1': 'merging', 'k2': 'done', 'k3': 'working'}, merge=READY, line=['k2'])
    line = lambda: text('#atkLeadLine')
    r = row('k1')
    ok('its row says it is ready to read, waiting on you', (r['tone'], r['word'], r['sub']) == ('t-ask', 'Ready to read', '3 files'), r)
    ok('where it is, and how much the task changed', r['why'] == 'Its code is in your folder, not committed: 3 files changed, 412 lines added, 37 removed.', r['why'])
    ok('and how a change is asked for', r['then'] == 'For a change, ask Claude in its conversation. Then commit it.', r['then'])
    acts = lambda k: ev(f"""() => [...document.querySelectorAll('.atk-row[data-row="{k}"] .atk-acts button, .atk-row[data-row="{k}"] .atk-let')].map(b => b.textContent).sort()""")
    ok('with Commit it, What to read and Let go in its place', acts('k1') == ['Commit it', 'Let go', 'What to read'] and 'Claude commits it as it stands in your folder' in ev("() => document.querySelector('[data-key=\"go-k1\"]').title"), acts('k1'))
    ok('the line over the rows says each one waits for your reading', 'Each waits in your folder, not committed, until you have read it.' in about(), about())
    ok('it asks for you: the red dot, the !, and the leader says which', has('#btnAttack .atk-btn-dot') and has('.atk-lead-alert') and line() == 'We need you: Draw the beds on a grid is ready to read.', line())
    ok('and its tile says a task needs you', text('.atk-t.on .atk-t-say') == '1 task needs you', text('.atk-t.on .atk-t-say'))
    ok('the next one waits in line behind it', row('k2')['word'] == 'Done, next in line', row('k2'))
    ev("() => document.querySelector('[data-key=\"k-k1\"]').click()"); k = large(pg)
    ok('its tile opens the merge conversation', k == 't:mcp:merge', k)
    quiet(); pg.mouse.move(1400, 20); pg.screenshot(path=str(SHOTS / 'test120_row.png'))

    # ---------- Claude's notes for reading it ----------
    pg.click('.atk-row[data-row="k1"] .atk-read-it'); pg.wait_for_timeout(250)
    secs = lambda: ev("() => [...document.querySelectorAll('.rf-body .cr-sec')].map(s => [s.querySelector('.cr-h').textContent, [...s.querySelectorAll('li')].map(l => l.textContent)])")
    s = dict((k, v) for k, v in secs())
    ok('What to read opens them: the order, Claude\u2019s doubts, how to try it', list(s) == ['Read it in this order', 'What Claude is least sure of', 'To try it'], list(s))
    ok('the order names each place and what to look at there, as many as are places', s['Read it in this order'] == ['src/js/beds.js:120Every bed is placed here: the rest follows from it.', 'src/style.css', '../elsewhere.jsOutside the folder.'], s['Read it in this order'])
    ok('doubts and steps as Claude wrote them, what is no sentence left out', s['What Claude is least sure of'] == ['A bed dragged off the grid snaps back. Nobody said what should happen.'] and s['To try it'] == ['Open a plan.', 'Drag a bed across the grid.'], s)
    links = ev("() => [...document.querySelectorAll('.rf-body .rv-place')].map(a => [a.tagName, a.getAttribute('href') || ''])")
    ok('a place in the folder is a link to its file, one outside it stays words', links[0][0] == 'A' and 'beds.js' in links[0][1] and links[1][0] == 'A' and links[2][0] == 'SPAN', links)
    ok('titled by the task, saying where it is, its version and its size', text('.modal.rv h2, .modal.rv .panel-title, .modal.rv [id$="Title"]') is not None and 'Draw the beds on a grid' in text('.modal.rv')
       and 'In your folder, not committed, as 1.0.1: 3 files changed, 412 lines added, 37 removed.' in text('.modal.rv'), text('.modal.rv')[:200])
    ok('the steps are numbered', ev("() => getComputedStyle(document.querySelector('.rf-steps li'), '::before').content") in ('counter(rf)', '"1"'), ev("() => getComputedStyle(document.querySelector('.rf-steps li'), '::before').content"))
    ev("() => document.querySelector('.rf-body .rv-talk button').click()"); k = large(pg)
    ok('Open its conversation opens the merge\'s, where a change is asked for, the focus back on What to read once it closes', k == 't:mcp:merge' and ev("() => (document.activeElement.dataset || {}).key") == 'rf-aX-k1', (k, ev("() => (document.activeElement.dataset || {}).key")))
    pg.click('.atk-row[data-row="k1"] .atk-read-it'); pg.wait_for_timeout(250)
    quiet(); pg.screenshot(path=str(SHOTS / 'test120_notes.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes them, the focus back on What to read', not has('.rf-body') and ev("() => (document.activeElement.dataset || {}).key") == 'rf-aX-k1', ev("() => (document.activeElement.dataset || {}).key"))

    # ---------- Commit it ----------
    pg.click('[data-key="go-k1"]'); until(pg, "() => [...window.__sub.keys()].some(k => /^t3\\/go-/.test(k))"); pg.wait_for_timeout(100)
    goes = files('^t3/go-')
    ok('Commit it asks the watcher, naming only the attack and the task', len(goes) == 1 and set(goes[0]) == {'app', 'kind', 'version', 'id', 'at', 'attack', 'key'} and goes[0]['kind'] == 't3-attack-go' and (goes[0]['attack'], goes[0]['key']) == ('aX', 'k1'), goes)
    ok('pressed, it says so at once, and asks nothing more of you', (row('k1')['word'], row('k1')['tone'], row('k1')['act']) == ('Going on', 't-work', None) and not has('#btnAttack .atk-btn-dot'), row('k1'))
    watch({'k1': 'merging', 'k2': 'done', 'k3': 'working'}, merge={**READY, 'state': 'merging', 'committing': T0}, line=['k2'])
    ok('then Claude commits it', (row('k1')['word'], row('k1')['sub'], row('k1')['tone'], acts('k1')) == ('Committing', 'You read it', 't-work', []) and not has('.atk-lead-alert'), (row('k1'), acts('k1')))
    watch({'k1': 'merging', 'k2': 'done', 'k3': 'working'}, merge={**READY, 'state': 'merging'}, line=['k2'])
    ok('a change you asked for in its conversation is at work, before any commit', (row('k1')['word'], row('k1')['sub'], row('k1')['tone']) == ('Changing it', 'As you asked in its conversation', 't-work'), row('k1'))
    watch({'k1': 'merging', 'k2': 'done', 'k3': 'working'}, merge={'thread': 'mcp:merge', 'state': 'merging', 'current': 'k1'}, line=['k2'])
    ok('and a merge not yet in your folder says merging, as ever', (row('k1')['word'], row('k1')['sub']) == ('Merging', None), row('k1'))
    watch({'k1': 'merged', 'k2': 'merging', 'k3': 'working'}, merge={'thread': 'mcp:merge', 'state': 'ready', 'current': 'k2', 'ready': {'at': T0}, 'why': 'T3 Code is not running.'}, extra={'k1': {'version': '1.0.1'}})
    r = row('k2')
    ok('one with no notes and no size says where it is, with no What to read', (r['word'], r['sub'], r['why'], acts('k2')) == ('Ready to read', None, 'Its code is in your folder, not committed. T3 Code is not running.', ['Commit it', 'Let go']), (r, acts('k2')))
    ok('the merged one keeps its version', row('k1')['word'] == 'Merged, 1.0.1' and rec()['tasks'][0].get('version') == '1.0.1', row('k1'))

    # ---------- let go of while it waits ----------
    pg.click('[data-key="let-k2"]'); pg.wait_for_timeout(150)
    ok('Let go says Claude takes its merge back out of your folder', text('.atk-sure p').startswith('Claude takes its merge back out of your folder, and its branch keeps the work.'), text('.atk-sure p'))
    pg.click('[data-key="sure-k2"]'); until(pg, "() => [...window.__sub.keys()].some(k => /^t3\\/let-/.test(k))"); pg.wait_for_timeout(100)
    f = files('^t3/let-')
    ok('and asks the watcher to', len(f) == 1 and (f[0]['do'], f[0]['attack'], f[0]['key']) == ('let', 'aX', 'k2') and row('k2')['word'] == 'Letting go', (f, row('k2')))

    # ---------- the box in a running attack ----------
    quiet()
    ok('in a running attack the box is that attack\u2019s, ticked', box() == [True, False, 'I read the code first', True], box())
    pg.click('#atkFirst'); until(pg, "() => [...window.__sub.keys()].some(k => /^t3\\/tune-/.test(k)) && !document.querySelector('#atkFirst').checked")
    f = [x for x in files('^t3/tune-') if x.get('do') == 'readFirst']
    ok('unticked, the watcher is asked, for the merges still to come', len(f) == 1 and (f[0]['kind'], f[0]['attack'], f[0]['on']) == ('t3-attack-tune', 'aX', False) and 'readFirst' not in rec() and box()[0] is False, (f, rec()))
    ok('and the line over the rows no longer says they wait', 'until you have read it' not in about(), about())
    ok('the building keeps its own choice for the next attack', plan().get('readFirst') is True and ev(f"() => getProject('{gp}').updatedAt") == upd, plan())
    # another attack, whose box nobody touched here: the watcher's word on it is taken at once
    ev(f"() => {{ const a = getProject('{gp}').attacks[0]; a.id = 'aY'; a.readFirst = true; changed(getProject('{gp}'), {{ touch: false }}); }}")
    watch({'k1': 'merged', 'k2': 'working', 'k3': 'working'}, att={'id': 'aY', 'readFirst': None}, extra={'k1': {'version': '1.0.1'}})
    until(pg, f"() => !getProject('{gp}').attacks[0].readFirst")
    ok('the watcher\u2019s word on it is kept: turned off elsewhere, it is off here', 'readFirst' not in rec() and box()[0] is False, (rec().get('readFirst'), box()))
    watch({'k1': 'merged', 'k2': 'working', 'k3': 'working'}, att={'id': 'aY', 'readFirst': None}, extra={'k1': {'version': '1.0.1'}}, readFirst=0); pg.wait_for_timeout(100)
    ok('with a watcher from before, the box in a running attack says to run the setup again', tip() == 'Run the T3 setup again first, in Settings, Links' and box()[1] is True, (tip(), box()))

    # ---------- kept, and read with care ----------
    back = ev(f"() => {{ const p = JSON.parse(JSON.stringify(getProject('{gp}'))); p.attacks[0].readFirst = true; const q = sanitizeProjects([p])[0].p; p.attacks[0].readFirst = 'yes'; p.attackPlan.readFirst = 1; const z = sanitizeProjects([p])[0].p; return [q.attacks[0].readFirst, q.attackPlan.readFirst, 'readFirst' in z.attacks[0], 'readFirst' in (z.attackPlan || {{}})]; }}")
    ok('the city reads it back, with care', back == [True, True, False, False], back)
    ev("() => persistNow()"); pg.reload(); pg.wait_for_timeout(2200)
    ok('and it is kept after a reload', plan().get('readFirst') is True, plan())
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
