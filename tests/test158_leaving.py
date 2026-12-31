"""Pass 158: "I'm leaving", told to one attack's own leader, in the city (his task "Tell an attack's leader I'm leaving, so
it goes on without me": "I say it beside the leader's line in the Attack panel, or from the leader's Commands inside the
building. It is only there while an attack runs in that building ... Once told, the leader's face sits on that attack's
tile, and what I can say becomes \"I'm back\""). The city asks the T3 watcher (t3/tune-<id>.json, do leave or back) and
says it at once; what the leader answers in a moment asks nothing of you and says when; what is yours all the same keeps
its red mark; what was asked and answered shows by task under the leader's line; a round answered for you wears a hat of
its own; and the push that waits has Push it. Played with the Claude folder held in memory and the watcher's file written
by hand; the watcher's own part is in test159."""
import json
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, SHOTS, TEST_CITY, open_settings, close_settings, until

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
ROUND = {'config': {'title': 'Bed sizes, Round 1', 'needs_wizard': '0.4.0'}, 'questions': [
    {'id': 'A1', 'section': 'A', 'title': 'How big a bed is', 'question': 'How big?', 'options': ['Small', 'Big'], 'recommend': 'Small'},
    {'id': 'A2', 'section': 'A', 'title': 'What a bed is named', 'question': 'Named how?', 'options': ['By number', 'By plant']}]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t158')) { sessionStorage.setItem('nc-t158', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page(); pg.set_default_timeout(8000)
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); until(pg, lambda: pg.evaluate("() => typeof Attack !== 'undefined' && !!document.querySelector('#btnAttack') && DB.projects.some(p => p.name === 'Garden planner')"))
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    names = ['Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app']
    keys = dict(zip(names, ['k1', 'k2', 'k3', 'k4', 'k5'])); T1, T2, T3t, T4, T5 = names
    task = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)})"
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    there = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    clear = lambda pat: ev("(p) => { for (const k of [...window.__sub.keys()]) if (new RegExp(p).test(k)) window.__sub.delete(k); }", pat)
    now = lambda: ev('() => Date.now()')
    CAN = ('attacking', 'going', 'letting', 'tuning', 'trying', 'reviewing', 'several', 'readFirst', 'answering', 'waving', 'leaving')
    def watch(attacks=None, threads=None, can=CAN, **kw):
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now(), 'running': True, 't3': '0.1.18', 'threads': threads or [], **{k: 1 for k in can},
             'attacks': attacks or [], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw}
        ev("(d) => window.__subput('t3/watch.json', d)", d)
        ev("() => T3.readWatch()"); pg.wait_for_timeout(200)
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    cmds = lambda: ev(f"() => Commands.lines(getProject('{gp}')).map(l => l.id)")
    leaving = lambda: ev(f"() => Attack.leaving(getProject('{gp}'))")

    # ---------- with no attack there is no such command ----------
    watch()
    ok('with no attack in the building, its leader\'s commands have no such line', 'leave' not in cmds() and leaving() is None, cmds())
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(200)
    ok('nor is it beside its line while you pick', not there('.atk-tell') and there('.atk-lead'))

    # ---------- an attack at work ----------
    ev(f"""(ks) => {{ const p = getProject('{gp}'), now = Date.now(); p.attacks = [{{ id: 'aX', at: now - 38 * 60000, folder: {json.dumps(FOLDER)},
      tasks: Object.entries(ks).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '' }})) }}];
      for (const [t, k] of Object.entries(ks)) p.todos.find(x => x.text === t).threads = [{{ id: 'mcp:th-' + k, env: 'env-1', agent: 'Opus 5.6', kind: 'build', title: t, at: now, last: now }}];
      changed(p, {{ touch: false }}); }}""", keys)
    started = ev(f"() => getProject('{gp}').attacks[0].at")
    def view(states, state='running', merge=None, finish=None, extra=None, **more):
        ts = [{'key': k, 'title': t, 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, 'state': states.get(k, 'working'), 'on': {'model': 'claude-opus-5-6', 'effort': 'high'}, **(extra or {}).get(k, {})} for t, k in keys.items()]
        return {'id': 'aX', 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started, 'state': state, 'env': 'env-1', 'line': [], 'merge': merge or {}, 'finish': finish or {}, 'tasks': ts, **more}
    th = lambda k, status, **kw: {'id': 'mcp:th-' + k, 'env': 'env-1', 'title': k, 'status': status, 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': now(), 'created': 0, 'background': 0, 'pending': 0, **kw}
    row = lambda k: ev(f"""() => {{ const r = document.querySelector('.atk-row[data-row="{k}"]'), q = s => {{ const e = r && r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }};
      return r && {{ tone: [...r.classList].find(c => /^t-/.test(c)), word: q('.atk-state'), sub: q('.atk-tile-sub'), goes: !!r.querySelector('[data-goes]'), act: q('.atk-act') }}; }}""")
    tile = lambda: ev("() => { const t = document.querySelector('.atk-t[data-key=\"tile-aX\"]'); return t && { led: t.classList.contains('t-led'), face: !!t.querySelector('.atk-t-face'), dot: !!t.querySelector('.atk-t-dot'), say: t.querySelector('.atk-t-say').textContent.trim() }; }")
    line = lambda: text('#atkLeadLine')
    pg.mouse.move(5, 5)
    ev(f"() => Attack.openOn(getProject('{gp}'))")
    watch([view({})]); name = leaving()['name']
    ok(f'while it runs, what you can tell its leader sits beside its line ({text(".atk-tell")})', there('.atk-lead-said .atk-tell [data-key="tell"]') and name in text('.atk-tell-to') and leaving()['on'] is False, text('.atk-lead-said'))
    ok('its box and its tile are as ever', not there('.atk-lead.led') and tile() == {'led': False, 'face': False, 'dot': False, 'say': SOME}, tile())
    ok('and its commands have the line, right under the attack\'s', cmds()[:2] == ['attack', 'leave'], cmds())
    was = line(); pg.screenshot(path=str(SHOTS / 'test158_before.png'))

    # ---------- a watcher from before cannot be told ----------
    watch([view({})], can=[k for k in CAN if k != 'leaving'])
    pg.click('[data-key="tell"]'); pg.wait_for_timeout(200)
    ok('a T3 watcher from before is not asked, and says why', not files('^t3/tune-') and leaving()['on'] is False and 'error' in (ev("() => document.querySelector('#toast').className") or ''), ev("() => document.querySelector('#toast').className"))
    watch([view({})])

    # ---------- I'm leaving ----------
    pg.click('[data-key="tell"]'); pg.wait_for_timeout(250)
    asked = files('^t3/tune-')
    ok('told: the watcher is asked, by the attack alone', len(asked) == 1 and (asked[0]['kind'], asked[0]['do'], asked[0]['attack']) == ('t3-attack-tune', 'leave', 'aX') and 'key' not in asked[0], asked)
    ok('said at once: its leader has it, in its box and on its tile', leaving()['on'] is True and there('.atk-lead.led') and tile()['led'] and tile()['face'] and name in tile()['say'], tile())
    ok('the keyboard stays on what you can say now', ev("() => document.activeElement.dataset.key") == 'tell')
    ok('its line says so', line() != was, line())
    ok('its commands say the other thing', ev(f"() => Commands.lines(getProject('{gp}')).find(l => l.id === 'leave').icon") == 'sun')
    left = now()
    watch([view({}, away={'at': left, 'said': []})]); clear('^t3/tune-')
    ok('the watcher says the same', leaving()['on'] is True and there('.atk-lead.led') and not there('.atk-said'))

    # ---------- what its leader answers in a moment, and what is yours all the same ----------
    QS = [{'request': 'rq1', 'questions': [{'id': 'q1', 'header': 'Soil', 'question': 'Which soil?', 'options': [{'label': 'Loam (Recommended)', 'description': ''}, {'label': 'Sand', 'description': ''}], 'multi': False, 'custom': True}]}]
    watch([view({'k2': 'waiting'}, extra={'k2': {'leaderAt': now() + 42000}}, away={'at': left, 'said': []})], [th('k2', 'waiting', pending=1, asks=QS)])
    r2 = row('k2')
    ok(f'a question its leader answers asks nothing of you, and says when it goes on ({r2})', r2['tone'] == 't-work' and r2['goes'] and name in r2['word'] and r2['act'] is None, r2)
    ok('no red mark for it, on its tile or the button', not tile()['dot'] and not there('.atk-lead-alert') and not there('#btnAttack .atk-btn-dot'), tile())
    watch([view({'k2': 'waiting', 'k3': 'waiting'}, extra={'k2': {'leaderAt': now() + 30000}, 'k3': {'why': 'The mock is ready: the icons in three styles.'}}, away={'at': left, 'said': []})], [th('k2', 'waiting', pending=1, asks=QS), th('k3', 'idle')])
    ok(f'a mock is yours all the same: its row asks, the tile has its mark ({row("k3")})', row('k3')['tone'] == 't-ask' and not row('k3')['goes'] and tile()['dot'] and there('.atk-lead-alert'), (row('k3'), tile()))
    ok('and the leader names it', text('#atkLeadLine a') == T3t, line())
    watch([view({'k1': 'merged', 'k2': 'merged', 'k4': 'merged', 'k5': 'merged', 'k3': 'waiting'}, extra={'k3': {'why': 'The mock is ready: the icons in three styles.'}}, away={'at': left, 'said': []})], [th('k3', 'idle')])
    alone = line()
    ok(f'when that is all that is left, its leader says so ({alone})', text('#atkLeadLine a') == T3t and alone != was, alone)
    until(pg, lambda: not there('#atkLeadLine.typing'), 6000); pg.locator('.atk-lead').screenshot(path=str(SHOTS / 'test158_yours.png'))
    ev(f"() => {{ const p = getProject('{gp}'); for (const x of p.attacks[0].tasks) delete x.merged; changed(p, {{ touch: false }}); }}")      # the pass's own: on with all five at work

    # ---------- what was asked and what was answered, and a round's own hat ----------
    ev(f"""(r) => {{ const t = {task(T4)}; giveRound(t, makeRound({{ round: r, answers: null }}, 'beds.json')); t.round.at = Date.now() - 60000; changed(getProject('{gp}'), {{ touch: false }}); Attack.refresh(); }}""", ROUND)
    ok('a round waits with its gray hat', ev(f"() => hatOf({task(T4)})") == 'open')
    SAID = [{'at': left + 61000, 'key': 'k2', 'title': T2, 'q': 'Which soil?', 'a': 'Loam'}, {'at': left + 61000, 'key': 'k2', 'title': T2, 'q': 'How deep?', 'a': ''},
            {'at': left + 62000, 'key': 'k4', 'title': T4, 'kind': 'round', 'round': 'beds.json'}, {'at': left + 63000, 'key': 'k5', 'title': T5, 'q': 'Gravel or grass for the paths?'}]
    watch([view({}, away={'at': left, 'said': SAID, 'waits': True})])
    ok('what was answered shows by task, under its leader\'s line', texts('.atk-said-task') == [T2, T4, T5] and len(texts('.atk-said li')) == 5, (texts('.atk-said-task'), texts('.atk-said li')))
    ok('each question with what Claude went with', texts('.atk-said-q')[:2] == ['Which soil?', 'How deep?'] and texts('.atk-said-a')[0] == 'Loam' and texts('.atk-said-q')[4] == 'Gravel or grass for the paths?', (texts('.atk-said-q'), texts('.atk-said-a')))
    ok('a round with each of its questions, the one Claude recommends something for by its pick', texts('.atk-said-q')[2:4] == ['How big a bed is', 'What a bed is named'] and texts('.atk-said-a')[2] == 'Small', texts('.atk-said-a'))
    rs = ev(f"() => {{ const t = {task(T4)}, s = roundState(t); return {{ done: s.done, led: s.led, hat: hatOf(t), closed: News.roundDone(t), kept: readRound(JSON.parse(JSON.stringify(t))).round.led }}; }}")
    ok(f'the round answered for you wears a hat of its own, and is closed ({rs})', rs == {'done': True, 'led': True, 'hat': 'led', 'closed': True, 'kept': True}, rs)
    color = ev("() => { const s = document.createElement('span'); s.className = 'hat hat-led'; document.body.append(s); const c = getComputedStyle(s).color, d = (s.className = 'hat hat-done', getComputedStyle(s).color); s.remove(); return [c, d]; }")
    ok(f'not your teal ({color})', color[0] != color[1], color)
    pg.click('[data-key="s-k2"]'); pg.wait_for_timeout(300)
    ok('a task\'s name there opens the task', ev("() => FullView.isOpen()"))
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ev(f"() => Attack.openOn(getProject('{gp}'))"); pg.wait_for_timeout(200)
    ev(f"""(r) => {{ const t = {task(T4)}; t.round.a = {{ meta: {{ tool: 'decision-wizard', wizard_title: r.config.title, total: 2, answered: 1, open: 1 }}, answers: [{{ id: 'A1', status: 'picked', answer: 'Big' }}, {{ id: 'A2', status: 'open' }}] }}; changed(getProject('{gp}'), {{ touch: false }}); }}""", ROUND)
    ok('an answer of your own makes it yours again', ev(f"() => hatOf({task(T4)})") == 'done')

    # ---------- I'm back ----------
    watch([view({}, away={'at': left, 'said': SAID, 'waits': True})])
    pg.click('[data-key="tell"]'); pg.wait_for_timeout(250)
    asked = files('^t3/tune-')
    ok('I\'m back asks the watcher the same way', len(asked) == 1 and (asked[0]['do'], asked[0]['attack']) == ('back', 'aX'), asked)
    ok('at once its face is off the tile, and what was answered stays in view', leaving()['on'] is False and not there('.atk-lead.led') and not tile()['face'] and len(texts('.atk-said li')) == 5, tile())
    watch([view({'k2': 'waiting'}, extra={'k2': {}}, away={'at': left, 'back': now(), 'said': SAID, 'waits': True})], [th('k2', 'waiting', pending=1, asks=QS)]); clear('^t3/tune-')
    ok('back, a question waits for you again', row('k2')['tone'] == 't-ask' and tile()['dot'] and not tile()['led'], row('k2'))

    # ---------- from the leader's commands, inside the building ----------
    ev("() => Attack.close()"); pg.wait_for_timeout(100)
    ev(f"() => Commands.lines(getProject('{gp}')).find(l => l.id === 'leave').run({{}})"); pg.wait_for_timeout(250)
    asked = files('^t3/tune-')
    ok('the command tells it too, and its leader says so', len(asked) == 1 and asked[0]['do'] == 'leave' and leaving()['on'] is True and bool(ev("() => document.querySelector('#toast').textContent.trim()")), asked)

    # ---------- the push waits ----------
    done = {k: 'merged' for k in keys.values()}
    ev(f"() => Attack.openOn(getProject('{gp}'))"); clear('^t3/(tune|go)-')
    watch([view(done, state='finishing', merge={'thread': 'mcp:merge'}, finish={'state': 'held', 'stateAt': now() - 5 * 60000}, away={'at': left, 'said': SAID, 'waits': True})])
    f = row('finish')
    ok(f'merged and tested, the push waits for you, with its button ({f})', f['tone'] == 't-ask' and f['act'] is not None and tile()['dot'] and there('.atk-lead-alert'), f)
    pg.mouse.move(5, 5); until(pg, lambda: not there('#atkLeadLine.typing'), 6000); pg.screenshot(path=str(SHOTS / 'test158_back.png'))
    pg.click('[data-key="go-finish"]'); pg.wait_for_timeout(250)
    go = files('^t3/go-')
    ok('Push it asks the watcher for the last step, and nothing else', len(go) == 1 and (go[0]['kind'], go[0]['attack'], go[0]['key']) == ('t3-attack-go', 'aX', 'finish'), go)
    ok('pressed, it is on its way', row('finish')['tone'] == 't-work' and row('finish')['act'] is None, row('finish'))

    # ---------- between two waves, and once it is over, there is nothing to tell ----------
    ev(f"""() => {{ const p = getProject('{gp}'), a = p.attacks[0]; a.waves = [{{ id: 'aX', n: 1, name: '', at: a.at, end: Date.now() }}, {{ id: 'aY', n: 2, name: '', tasks: [] }}]; for (const x of a.tasks) x.w = 'aX'; changed(p, {{ touch: false }}); Attack.openOn(p); }}"""); pg.wait_for_timeout(200)
    ok('between two waves nothing runs: nothing to tell', not there('.atk-tell') and leaving() is None and 'leave' not in cmds())
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks[0].end = Date.now(); changed(p, {{ touch: false }}); Attack.refresh(); }}"); pg.wait_for_timeout(150)
    ok('nor once it is over', not there('.atk-tell') and 'leave' not in cmds())

    # ---------- a narrow panel ----------
    ev(f"() => {{ const p = getProject('{gp}'), a = p.attacks[0]; delete a.end; delete a.waves; changed(p, {{ touch: false }}); }}")
    pg.set_viewport_size({'width': 900, 'height': 900}); watch([view({}, away={'at': now(), 'said': SAID, 'waits': True})]); ev(f"() => Attack.openOn(getProject('{gp}'))"); pg.wait_for_timeout(250)
    box = ev("() => { const v = document.querySelector('#attackView').getBoundingClientRect(), t = document.querySelector('.atk-tell').getBoundingClientRect(), s = document.querySelector('.atk-said').getBoundingClientRect(); return [t.right <= v.right + 1, s.right <= v.right + 1, document.querySelector('.atk-said').scrollWidth <= document.querySelector('.atk-said').clientWidth + 1]; }")
    ok(f'on a narrow panel nothing runs off its edge ({box})', all(box), box)
    pg.screenshot(path=str(SHOTS / 'test158_narrow.png'))
    b.close()
real = [e for e in errors if 'favicon' not in e]
print('no console errors' if not real else 'CONSOLE ERRORS: ' + ' | '.join(real[:5]))
