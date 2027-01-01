"""Pass 182: what Extra review looks at (1.3.1, his task "Make Extra report a glorious feature", Extra Review, Round 2). The
magnifier on each task, each wave and the final result: every task with no analysis, Claude's own picks with one, and yours
over both; what an attack asks the watcher for, and what it is told while it runs. Everything together, looked at while the
full tests run: on the last step, stopped and moved on, and among the reviews. Review it, on a merged task and beside Commit
and push. And the leader who holds Reviews in the City Council, who does all of it and says what was its own idea. The
button, the page and the answers are test116's, the watcher's side is test115's. Played with the Claude folder held in
memory and the watcher's file written by hand."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, close_settings, until, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))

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
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t182')) { sessionStorage.setItem('nc-t182', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg); pg.evaluate("() => News._test.whole(true)")
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T1, T2, T3t, T4, T5 = TS = ('Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app')
    ids = ev(f"() => Object.fromEntries(getProject('{gp}').todos.map(t => [t.text, t.id]))")
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    now = lambda: ev('() => Date.now()')
    plan = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').attackPlan || {{}}))")
    rec = lambda: ev(f"() => {{ const l = getProject('{gp}').attacks || []; return l.length ? JSON.parse(JSON.stringify(l[l.length - 1])) : null; }}")
    hand = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').reviews || []))")
    press = lambda key: (ev("(k) => { const b = document.querySelector('[data-key=\"' + k + '\"]'); b.focus(); b.click(); }", key), pg.wait_for_timeout(200))
    mags = lambda: ev("() => Object.fromEntries([...document.querySelectorAll('.rv-mag')].map(b => [b.dataset.key.slice(4), b.getAttribute('aria-pressed') === 'true']))")
    asks = lambda: [f for f in files('^t3/attack-[^/]*$') if f.get('kind') == 't3-attack']
    looks_asked = lambda: [f for f in files('^t3/attack-[^/]*$') if f.get('kind') == 't3-look']
    tunes = lambda: [f for f in files('^t3/tune-') if f['do'] == 'look']
    ON = {'going': 1, 'letting': 1, 'using': 1, 'tuning': 1, 'reviewing': 1, 'looking': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'waving': 1, 'stopping': 1, 'chats': 1, 'env': 'env-1'}
    def watch(attacks=(), looks=(), threads=(), **kw):
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now(), 'running': True, 't3': '0.1.17', 'threads': list(threads), 'attacking': 1,
            'attacks': list(attacks), 'looks': list(looks), 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **{**ON, **kw}})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)
    def run(r, states=None, extra=None, w=None, **kw):
        """A run as the watcher tells it: a record of the city's, or one of its waves, each task at work but for those named."""
        ts = [t for t in r['tasks'] if w is None or t.get('w') == w]
        return {'id': w or r['id'], 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': 0, 'state': 'running', 'env': 'env-1', 'line': [], 'merge': {'thread': 'mcp:merge', 'state': 'idle'}, 'finish': {}, 'review': True, 'reviewer': {'model': 'claude-opus-5-6', 'effort': 'high'},
            'unpicked': [t['key'] for t in ts if t.get('look') is False], 'whole': '',
            'tasks': [{'key': t['key'], 'title': t['title'], 'branch': t['branch'], 'kind': 'build', 'thread': 'mcp:th-' + t['key'], 'state': (states or {}).get(t['title'], 'working'), **(extra or {}).get(t['title'], {})} for t in ts], **kw}
    def answer(doc, **d):
        ev("([id, d]) => { window.__sub.delete('t3/attack-' + id + '.json'); window.__subput('t3/' + id + '.done.json', { app: 'nullovation-city', kind: 't3-sent', version: 1, id, ...d }); }", [doc['id'], d])
        pg.wait_for_timeout(1400)
    def go():
        """Attack pressed, and the helper's answer: every task's conversation started."""
        pg.click('#atkGo'); pg.wait_for_timeout(300); d = asks()[-1]
        answer(d, ok=True, attack=d['attack'], env='env-1', base='main', tasks=[{'key': t['key'], 'ok': True, 'thread': 'mcp:th-' + t['key'], 'branch': t['branch']} for t in d['tasks']])
        return d
    n_in = [0]
    def inbox(changes, **kw):
        n_in[0] += 1; name = f'2027-01-01-18{n_in[0]:02d}-garden.json'
        ev("([n, d]) => window.__subput('inbox/' + n, d)", [name, {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'From Claude', 'changes': changes, **kw}])
        ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(350)
        return name
    told = lambda: ev("() => News._test.state().items.filter(i => i.moment === 'review').map(i => [i.key, i.v.what])")
    fresh = lambda picks=(): (ev(f"(l) => {{ const p = getProject('{gp}'); p.attacks = []; delete p.attackPlan; changed(p, {{ touch: false }}); Attack.open(); Attack._test.pick('{gp}', l); }}", [ids[t] for t in picks]), pg.wait_for_timeout(200))

    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)

    # ---------- before an attack: what is picked ----------
    watch(looking=0); fresh(TS)
    pg.click('#atkReview'); pg.wait_for_timeout(150)
    ok('a PC whose setup is from before has the button, and no magnifier', has('#atkReview.on') and mags() == {}, mags())
    watch(); ev("() => Attack.refresh()"); pg.wait_for_timeout(150)
    ok('awake, each picked task has one, lit, and the final result has one that is not', mags() == {**{ids[t]: True for t in TS}, 'final': False}, mags())
    press('rvm-' + ids[T3t])
    ok('pressed, that task is left out, as your own pick, and the button counts the rest', mags()[ids[T3t]] is False and plan()['looks'] == {ids[T3t]: {'on': False, 'own': True}} and all(n in text('.rvb-s') for n in '45'), (plan(), text('.rvb-s')))
    ok('the focus stays on it', ev("() => document.activeElement.dataset.key") == 'rvm-' + ids[T3t])
    pg.click('#atkReview'); pg.wait_for_timeout(120); ok('asleep there is none', mags() == {}); pg.click('#atkReview'); pg.wait_for_timeout(120)
    pg.click('#atkGo'); pg.wait_for_timeout(300); d = asks()[-1]
    ok('the attack asks for it so: that task alone says it is not looked at', {t['title']: t.get('look') for t in d['tasks']} == {T1: None, T2: None, T3t: False, T4: None, T5: None} and 'whole' not in d, [(t['title'], t.get('look')) for t in d['tasks']])
    ok('and its record with it', [t['title'] for t in rec()['tasks'] if t.get('look') is False] == [T3t] and not rec().get('final'), rec())
    fresh([T1, T2]); ev(f"() => {{ getProject('{gp}').attackPlan = {{ review: true }}; Attack.refresh(); }}"); pg.wait_for_timeout(120)
    press('rvm-final'); pg.click('#atkGo'); pg.wait_for_timeout(300)
    ok('with the final result picked, the attack is looked at whole before its push', asks()[-1].get('whole') == 'final' and rec().get('final') is True, asks()[-1].get('whole'))

    # ---------- Claude's own picks ----------
    fresh(TS); ev(f"() => {{ getProject('{gp}').attackPlan = {{ review: true, looks: {{ {json.dumps(ids[T2])}: {{ on: true, own: true }} }} }}; }}")
    R = lambda on, why: {'on': on, 'why': why}
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'The grid', 'tasks': [{'task': T1, 'review': R(True, 'Every plan stands on it')}, {'task': T2, 'review': R(False, 'One small file')}, {'task': T3t, 'review': R(False, 'Pictures only')}]},
        {'name': 'Going out', 'needs': 'The plants to water', 'tasks': [{'task': T4, 'review': R(True, 'It rings at night')}, {'task': T5}]}], 'final': R(True, 'Five tasks meet in one page')}])
    L = plan().get('looks', {})
    ok('its analysis picks what is worth it, with why, and a task it said nothing of stays picked', L.get(ids[T1]) == {'on': True, 'said': True, 'why': 'Every plan stands on it'} and L.get(ids[T3t]) == {'on': False, 'said': False, 'why': 'Pictures only'} and ids[T5] not in L and L.get('final', {}).get('on') is True, L)
    ok('the one you picked yourself stays as you left it, with what Claude says of it', L.get(ids[T2]) == {'on': True, 'own': True, 'said': False, 'why': 'One small file'}, L.get(ids[T2]))
    ev(f"() => {{ Attack._test.pick('{gp}', {json.dumps([ids[t] for t in TS])}); }}"); pg.wait_for_timeout(250)
    ok('the magnifiers show them, one on each wave too', mags() == {ids[T1]: True, ids[T2]: True, ids[T3t]: False, ids[T4]: True, ids[T5]: True, 'wave1': False, 'wave2': False, 'final': True}, mags())
    ok('why is on the magnifier', 'Pictures only' in ev(f"() => document.querySelector('[data-key=\"rvm-{ids[T3t]}\"]').title"))
    press('more-extra'); says = ev("() => [...document.querySelectorAll('.rv-says .rv-why')].map(u => [...u.querySelectorAll('li b')].map(b => b.textContent))")
    ok('and behind the ?, those worth it by Claude\'s own word and those not', [x[:2] for x in says] == [[T1, T4], [T2, T3t]] and len(says[0]) == 3, says)
    ev("() => document.querySelector('.rv-says').scrollIntoView({ block: 'end' })"); pg.wait_for_timeout(150); pg.screenshot(path=str(SHOTS / 'test182_picks.png')); press('more-extra')
    press('rvm-wave1'); ok('a wave picked is kept on it', [bool(w.get('look')) for w in plan()['waves']] == [True, False], plan()['waves'])
    ev("() => { const c = document.querySelector('#atkAuto'); if (c && !c.checked) c.click(); }"); pg.wait_for_timeout(120)
    pg.screenshot(path=str(SHOTS / 'test182_waves.png'))
    d = go()
    ok('the first wave is asked for with its own look at it all, and its tasks\' picks', d.get('whole') == 'wave' and [t['title'] for t in d['tasks'] if t.get('look') is False] == [T3t], (d.get('whole'), [(t['title'], t.get('look')) for t in d['tasks']]))
    a = rec(); ok('the record keeps what is picked of each wave, and the final result', a.get('final') is True and [bool(w.get('look')) for w in a['waves']] == [True, False], a['waves'])
    ok('what was said of the final result of these goes with them; your own pick of a task stays', 'final' not in plan().get('looks', {}), plan())

    # ---------- while it runs ----------
    watch([run(a, w=a['waves'][0]['id'], whole='wave')]); ev("() => Attack.open()"); pg.wait_for_timeout(250)
    K = {t['title']: t['key'] for t in a['tasks']}
    m = mags(); ok('each task at work has one, and each wave, and the final result', {k: m.get(k) for k in (K[T1], K[T3t], 'wave1', 'wave2', 'final')} == {K[T1]: True, K[T3t]: False, 'wave1': True, 'wave2': False, 'final': True}, m)
    ok('a task of the wave to come has its own', ids[T4] in m and m[ids[T4]] is True, m)
    pg.screenshot(path=str(SHOTS / 'test182_running.png'))
    n = len(tunes()); press('rvm-' + K[T1]); t = tunes()
    ok('left out while it is built, the watcher is told, by its name alone', len(t) == n + 1 and {k: t[-1].get(k) for k in ('kind', 'attack', 'key', 'on')} == {'kind': 't3-attack-tune', 'attack': a['waves'][0]['id'], 'key': K[T1], 'on': False}, t[-1:])
    watch([run(a, w=a['waves'][0]['id'], whole='wave')]); ok('the watcher\'s word from before does not undo it', mags()[K[T1]] is False and next(x for x in rec()['tasks'] if x['key'] == K[T1]).get('look') is False, mags())
    watch([run(rec(), w=a['waves'][0]['id'], whole='wave', unpicked=[K[T1], K[T2], K[T3t]])]); ok('one left out in another tab is out here too', mags()[K[T2]] is False, mags())
    watch([run(rec(), {T1: 'reviewing', T2: 'merged'}, {T1: {'step': 'review', 'review': {'thread': 'mcp:rv'}}}, w=a['waves'][0]['id'], whole='wave')])
    ok('a task being reviewed, or merged, has none', K[T1] not in mags() and K[T2] not in mags(), mags())
    n = len(tunes()); press('rvm-wave1'); t = tunes()
    ok('the wave left out: no look at it all before its push', len(t) == n + 1 and (t[-1]['key'], t[-1]['on']) == ('whole', False), t[-1:])
    press('rvm-' + ids[T4]); ok('a task of the wave to come left out stays on its row', [x.get('look') for x in rec()['waves'][1]['tasks']] == [False, None], rec()['waves'][1]['tasks'])

    # ---------- everything together ----------
    fresh([T1, T2]); ev(f"() => {{ getProject('{gp}').attackPlan = {{ review: true, looks: {{ final: {{ on: true, own: true }} }} }}; Attack.refresh(); }}"); pg.wait_for_timeout(120)
    go(); a = rec(); aid = a['id']; IN = {T1: 'merged', T2: 'merged'}; T0 = now(); C = {t: {'commit': str(i) * 40} for i, t in enumerate((T1, T2), 1)}
    look = lambda state, **kw: {'id': 'lk-1', 'kind': 'whole', 'of': 'final', 'attack': aid, 'key': 'whole', 'title': 'Everything together', 'project': 'Garden planner', 'state': state, 'stateAt': now() - 120000, 'step': 'review', 'thread': 'mcp:lk', 'env': 'env-1', 'started': now() - 180000, **kw}
    fin = lambda state='review', **kw: run(a, IN, C, state='finishing', whole='final', finish={'thread': 'mcp:fin', 'state': state, 'stateAt': now() - 60000}, **kw)
    last = lambda: ev("() => { const r = [...document.querySelectorAll('.atk-row')].pop(), q = r.querySelector('.rv-at'); return [[...r.classList].find(c => /^t-/.test(c)), q ? q.classList.contains('still') : null, q ? q.querySelectorAll('.atk-acts .btn').length : 0]; }")
    watch([fin()], [look('reviewing')]); ev("() => Attack.open()"); pg.wait_for_timeout(250)
    ok('while the full tests are in and it is still looked at, the last step says so, at work', last() == ['t-work', False, 0], last())
    pg.screenshot(path=str(SHOTS / 'test182_whole.png'))
    FOUND = {'thread': 'mcp:lk', 'at': T0, 'critical': [{'title': 'A plan saved twice is lost', 'why': 'The second save empties the first.'}], 'rest': [{'title': 'The two lists scroll apart'}], 'read': []}
    watch([fin('fixing')], [look('fixing', step='fix', fixer='mcp:fix', review=FOUND)])
    ok('a real problem in it is being fixed, and nothing is asked of you', last()[:2] == ['t-work', False] and not has('.atk-btn-dot'), last())
    whole = lambda: rec()['waves'][-1].get('whole') or {}       # on its wave, the attack's one wave being its last
    ok('its review is on the record already, as of everything together', whole().get('by') == 'whole' and whole().get('going') is True and [x['title'] for x in whole().get('critical', [])] == ['A plan saved twice is lost'], rec())
    watch([fin()], [look('stopped', why='Its turn ended without a review.')])
    ok('stopped, the attack waits for you, with a way on and a way around', last()[1:] == [True, 3] and has('.atk-btn-dot'), last())
    pg.screenshot(path=str(SHOTS / 'test182_stopped.png'))
    press('rl-on-lk-1'); g = files('^t3/go-')[-1]; ok('Carry on names it', (g['attack'], g['key']) == (aid, 'whole') and last()[1] is False, (g, last()))
    watch([fin()], [look('stopped', why='It stopped again.')]); press('rl-no-lk-1'); s = files('^t3/tune-')[-1]
    ok('Go on without it too', (s['do'], s['attack'], s['key']) == ('skip', aid, 'whole'), s)
    watch([fin()], [look('stopped', why='x', back=now() + 3600000)]); ok('out of usage in it asks nothing of you', not has('.atk-btn-dot'))
    watch([run(a, IN, C, state='finished', ended=now(), pushed=True, whole='final')], [look('done', step='fix', ended=now(), review={**FOUND, 'fixedAt': T0 + 1000})])
    w = whole(); ok('fixed, it is over: the record says so, and one message waits in News', w.get('fixedAt') and not w.get('going') and len(told()) == 1, (w, told()))
    ev(f"() => Reviews.open(getProject('{gp}'), getProject('{gp}').attacks[0])"); pg.wait_for_timeout(300)
    ok('it is in the report with the others, open at it', ev("() => [...document.querySelectorAll('.arep [data-rv]')].map(l => [l.dataset.rv, !!l.querySelector('.rvi-body')])") == [['whole-' + aid, True]], ev("() => [...document.querySelectorAll('.arep [data-rv]')].map(l => l.dataset.rv)"))
    pg.screenshot(path=str(SHOTS / 'test182_report.png')); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)

    # ---------- Review it, on a merged task ----------
    over = lambda: run(a, IN, C, state='finished', ended=now(), pushed=True)
    ev("() => Attack.open()"); pg.wait_for_timeout(150)
    if has(f'[data-key="tile-{aid}"]'): press('tile-' + aid)
    K = {t['title']: t['key'] for t in a['tasks']}
    ok('a finished task that was not reviewed has Review it, over or not', has(f'[data-key="it-{K[T1]}"]') and has(f'[data-key="it-{K[T2]}"]'))
    press('it-' + K[T1]); q = looks_asked()[-1]
    ok('pressed, one review is asked for, of what it merged, with what the task asked', (q['of'], q['attack'], q['key'], q['commit'], q['folder']) == ('task', aid, K[T1], '1' * 40, FOLDER) and T1 in q['ask'], {k: v for k, v in q.items() if k != 'ask'})
    ok('its row says it is on its way, with no second press', not has(f'[data-key="it-{K[T1]}"]') and has('.atk-row .rv-at'))
    answer(q, ok=False, error='T3 said no.')
    ok('T3 would not: said, and it can be asked again', 'T3 said no.' in text('#toast') and has(f'[data-key="it-{K[T1]}"]'), text('#toast'))
    press('it-' + K[T1]); q = looks_asked()[-1]; answer(q, ok=True)
    by = lambda state, **kw: {'id': q['look'], 'kind': 'task', 'of': 'task', 'attack': aid, 'key': K[T1], 'title': T1, 'project': 'Garden planner', 'state': state, 'stateAt': now(), 'step': 'review', 'thread': 'mcp:hand', 'env': 'env-1', 'started': now() - 60000, **kw}
    watch([over()], [by('reviewing')]); ok('while it goes its row says so', has('.atk-row .rv-at') and not has(f'[data-key="it-{K[T1]}"]'))
    pg.screenshot(path=str(SHOTS / 'test182_hand.png'))
    n = len(told()); watch([over()], [by('done', ended=now(), review={'thread': 'mcp:hand', 'at': now(), 'critical': [], 'rest': [{'title': 'Say which plan is open'}], 'read': []})])
    x = next(x for x in rec()['tasks'] if x['title'] == T1)
    ok('in, it is the task\'s review as any other, and is told once', x['review']['by'] == 'hand' and len(told()) == n + 1 and has(f'[data-key="rv-{aid}-{K[T1]}"]'), (x.get('review'), told()))
    watch([over()], []); watch([over()], [by('done', ended=now(), review={**{k: v for k, v in x['review'].items() if k in ('at', 'thread', 'critical', 'rest', 'read')}})]); ok('and not again', len(told()) == n + 1)

    # ---------- Review it, beside Commit and push ----------
    ev("() => Attack.close()")
    ev(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(T5)}); t.threads = [{{ id: 'cli:t-9', env: 'env-1', agent: 'Opus 5.6', kind: 'build', title: t.text, at: Date.now() - 600000, last: Date.now() - 60000 }}]; changed(p, {{ touch: false }}); }}""")
    TH = [{'id': 'cli:t-9', 'env': 'env-1', 'title': T5, 'status': 'done', 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': now(), 'created': 0, 'background': 0, 'pending': 0}]
    COMMIT = {'summary': 'Publish the app (1.0.4)', 'description': '- Publish: one press puts the plan online', 'files': ['src/js/publish.js', 'CHANGELOG.md']}
    watch([], [], TH); name = inbox([{'do': 'done', 'task': T5}, {'do': 'commit', 'commits': [COMMIT]}], task=T5, thread='cli:t-9')
    ev(f"() => {{ MapView.select('{gp}'); }}"); pg.wait_for_timeout(400)
    def card(sel):
        for _ in range(8):
            if ev("(s) => !!document.querySelector('.lc-commit') && !!document.querySelector(s)", sel): return True
            if not has('#ldFlipNext-card'): return False
            pg.click('#ldFlipNext-card'); pg.wait_for_timeout(120)
        return False
    ok('beside Commit and push there is Review it', card('[data-key^="rc-"]'), text('#bubble, .bubble'))
    pg.screenshot(path=str(SHOTS / 'test182_commit.png'))
    ev("() => document.querySelector('[data-key^=rc-]').click()"); pg.wait_for_timeout(300); q = looks_asked()[-1]; h1 = hand()
    ok('pressed, its work is asked for by its files, with the message it comes with and who built it', (q['of'], q['files'], q['fixer'], q['folder']) == ('commit', COMMIT['files'], 'cli:t-9', FOLDER) and COMMIT['summary'] in q['ask'] and q['attack'] == q['look'], {k: v for k, v in q.items() if k != 'ask'})
    ok('it is kept on the building, as an attack of one task', len(h1) == 1 and (h1[0]['id'], h1[0]['wait'], h1[0]['tasks'][0]['id']) == (q['look'], True, ids[T5]), h1)
    ok('and Commit and push is still there', has('.lc-commit') and not has('[data-key^="rc-"]') and has('.rv-at'))
    answer(q, ok=True)
    cm = lambda state, **kw: {'id': q['look'], 'kind': 'commit', 'of': 'commit', 'attack': q['look'], 'key': q['key'], 'title': T5, 'project': 'Garden planner', 'state': state, 'stateAt': now(), 'step': 'review', 'thread': 'mcp:cm', 'fixer': 'cli:t-9', 'env': 'env-1', 'started': now() - 60000, **kw}
    CF = {'thread': 'mcp:cm', 'at': now(), 'critical': [{'title': 'It publishes an empty plan'}], 'rest': [{'title': 'Say where it went'}], 'read': []}
    watch([], [cm('reviewing')], TH); card('.rv-at'); ok('while it goes the card says so', has('.rv-at') and not has('[data-key^="rc-"]'))
    watch([], [cm('fixing', step='fix', review=CF)], TH); x = hand()[0]
    ok('what it found is kept, and fixed first by the one who built it', x['tasks'][0]['review']['going'] is True and x['tasks'][0]['review']['fixer'] == 'cli:t-9' and 'wait' not in x, x)
    watch([], [cm('done', step='fix', ended=now(), review={**CF, 'fixedAt': now()})], TH)
    inbox([{'do': 'commit', 'commits': [{**COMMIT, 'summary': 'Publish the app, never an empty plan (1.0.4)'}]}], task=T5, thread='cli:t-9'); card('.atk-read-it')
    ok('the message sent again shows its review, with a button to read it', has('.lc-commit') and ev("() => !!document.querySelector('.rv-at .atk-read-it')") and not has('[data-key^="rc-"]'), text('#bubble, .bubble'))
    pg.screenshot(path=str(SHOTS / 'test182_commit_read.png'))
    ev("() => document.querySelector('.rv-at .atk-read-it').click()"); pg.wait_for_timeout(300)
    ok('it opens the page of that one review', ev("() => document.querySelectorAll('.modal.rv .rvi').length") == 1 and has('.modal.rv .rvi.on')); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    # one the watcher never heard of
    ev(f"() => {{ const p = getProject('{gp}'); p.reviews.push({{ id: 'lost1', at: Date.now() - 6 * 60000, end: Date.now(), hand: true, wait: true, folder: {json.dumps(FOLDER)}, entry: 'x', tasks: [{{ id: '', key: 'work', title: 'Lost', branch: '' }}] }}); }}")
    watch([], [cm('done', step='fix', ended=now(), review={**CF, 'fixedAt': x['tasks'][0]['review']['at'] + 1})], TH); ok('one the watcher never heard of goes by itself', [y['id'] for y in hand()] == [q['look']], hand())

    # ---------- the leader of reviews ----------
    ok('Reviews is one more position in the council, held by nobody at first', ev("() => [POSITION_IDS.includes('reviews'), holderOf('reviews')]") == [True, None] or ev("() => [POSITION_IDS.includes('reviews'), !holderOf('reviews')]") == [True, True])
    lid = ev("() => { const l = blankLeader({ name: 'Nadia Reed', role: 'Second Reader', color: '#E8A0C8' }); DB.leaders.push(l); l.positions = ['reviews']; persistNow(); return l.id; }")
    fresh([T1]); ev(f"() => {{ getProject('{gp}').attackPlan = {{ review: true }}; Attack.refresh(); }}"); pg.wait_for_timeout(150)
    ok('whoever holds it does the reviews, in their own color', ev("() => [Reviews.lead(DB.projects[0]).name, Reviews.lead(DB.projects[1]).name, document.querySelector('#atkReview').style.getPropertyValue('--ld')]") == ['Nadia Reed', 'Nadia Reed', '#E8A0C8'])
    pg.screenshot(path=str(SHOTS / 'test182_holder.png')); ev("() => Attack.close()")
    # their stamp: on the review you open, landing once, and in the editor while Reviews is theirs
    LOOK = f"Reviews.open(getProject('{gp}'), getProject('{gp}').reviews[0])"
    STAMP = "document.querySelector('.modal.rv .rvi.on .rv-stamp.big')"
    ev(f"() => {{ delete getProject('{gp}').reviews[0].tasks[0].review.seen; }}")
    first = ev(f"() => {{ {LOOK}; const s = {STAMP}; return [s.dataset.mark, s.style.getPropertyValue('--ld'), s.classList.contains('lands'), s.getBoundingClientRect().width > 0]; }}")
    ok('a review opened the first time is stamped in their color, and it lands', first[:3] == ['lens', '#E8A0C8', True], first)
    wide = ev(f"() => {{ const s = {STAMP}, m = document.querySelector('.modal.rv'), b = document.querySelector('.rv-page'), out = []; s.classList.add('lands'); const an = s.getAnimations()[0]; an.pause(); for (const t of [0, 100, 200, 300]) {{ an.currentTime = t; out.push(m.scrollWidth <= m.clientWidth && b.scrollWidth <= b.clientWidth); }} an.finish(); return out; }}")
    ok('landing, it never makes the page wider', wide == [True] * 4, wide)
    pg.wait_for_timeout(500); pg.screenshot(path=str(SHOTS / 'test182_stamp.png')); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('opened again it is just there', ev(f"() => {{ {LOOK}; return {STAMP}.classList.contains('lands'); }}") is False); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ev(f"() => {{ document.documentElement.classList.add('m-still'); delete getProject('{gp}').reviews[0].tasks[0].review.seen; {LOOK}; }}")
    ok('on Still it does not move', ev(f"() => getComputedStyle({STAMP}).animationName") == 'none'); pg.keyboard.press('Escape'); ev("() => document.documentElement.classList.remove('m-still')"); pg.wait_for_timeout(150)
    ev(f"() => Leaders.edit('{lid}')"); pg.wait_for_timeout(300)
    ok('their editor has the marks, the lens pressed', ev("() => [...document.querySelectorAll('#ldMarks .ld-mark')].map(b => b.getAttribute('aria-pressed'))") == ['true', 'false', 'false', 'false', 'false'])
    pg.click('#ldMarks [data-id="bell"]'); pg.wait_for_timeout(250)
    ok('another pressed is theirs, and the focus stays on it', ev(f"() => [getLeader('{lid}').mark, document.activeElement.dataset.id, markOf(holderOf('reviews')).id, document.querySelectorAll('#ldMarks [aria-pressed=true]').length]") == ['bell', 'bell', 'bell', 1])
    pg.screenshot(path=str(SHOTS / 'test182_marks.png'))
    ok('it is kept, and a mark nobody drew is not', ev(f"() => {{ const l = getLeader('{lid}'), r = m => sanitizeLeaders([{{ ...l, mark: m }}])[0].mark; return [r('bell'), r('crown') === undefined]; }}") == ['bell', True])
    other = ev("() => DB.leaders.find(l => !(l.positions || []).includes('reviews')).id"); ev(f"() => Leaders.edit('{other}')"); pg.wait_for_timeout(200)
    ok('nobody else has them', not ev("() => document.querySelector('#ldMarks').checkVisibility()"))
    ev("() => Leaders.close()"); pg.wait_for_timeout(150)
    ok('with nobody there it is the magnifier', ev(f"() => {{ const l = getLeader('{lid}'); l.positions = []; const m = Reviews.stamp(DB.projects[0], 'small').dataset.mark; l.positions = ['reviews']; return m; }}") == 'glass')
    # a task that was a review's idea
    ev(f"""() => {{ const p = getProject('{gp}'), a = p.reviews[0], y = a.tasks[0].review.rest[0], t = addTaskLine({{ p, msId: null, title: y.title, due: '' }}); y.task = t.id; changed(p); window.__idea = t.id; }}""")
    said = ev(f"() => {{ const p = getProject('{gp}'), s = Reviews.tickSaid(p, p.todos.find(t => t.id === window.__idea)); return [s && s.lead.textContent, Reviews.tickSaid(p, p.todos.find(t => t.text === {json.dumps(T1)}))]; }}")
    ok('a task of their idea is ticked off in their words, any other is not', said[0] and 'Nadia Reed' in said[0] and said[1] is None, said)
    ev(f"() => News.add(getProject('{gp}'), 'review', {{ what: 'x' }}, {{ ref: {{ attack: '{q['look']}' }}, key: 'review:t' }})"); pg.wait_for_timeout(150)
    ok('and their messages are their own', 'Nadia' in (text('#newsList') or ''), text('#newsList'))

    ev(f"() => News.openFace('ld:{lid}')"); until(pg, "() => !!document.querySelector('.lc-who .rv-stamp.mid')")
    ok('stamped with their mark', ev("() => document.querySelector('.lc-who .rv-stamp.mid').dataset.mark") == 'bell'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(SHOTS / 'test182_message.png')); ev("() => News.hide()")

    # ---------- kept, and read with care ----------
    back = ev(f"""() => {{ const p = JSON.parse(JSON.stringify(getProject('{gp}'))); p.reviews.push({{ id: 7 }}, 'x', {{ id: 'ok2', at: 5, hand: true, tasks: [] }}); p.attackPlan = {{ review: true, looks: {{ a: {{ on: true, own: true }}, b: 'x', c: {{ on: 'yes' }} }} }};
        const s = sanitizeProjects([p])[0].p; return [(s.reviews || []).map(r => r.id), s.reviews[0].tasks[0].review.critical.length, Object.keys(s.attackPlan.looks || {{}})]; }}""")
    ok('the city reads them back, with care', back[0] == [q['look']] and back[1] == 1 and back[2] == ['a'], back)
    # ---------- on a phone ----------
    ph = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1, is_mobile=True, has_touch=True); ph.add_init_script(TEST_CITY); pp = ph.new_page()
    pp.on('pageerror', lambda e: errors.append(str(e))); pp.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pp.goto(FILE); ready(pp)
    got = pp.evaluate("""() => { const p = DB.projects.find(x => x.name === 'Garden planner'), t = p.todos[0];
      p.attacks = [{ id: 'aP', at: Date.now() - 3600000, folder: 'x', review: true, tasks: [{ id: t.id, key: 'k1', title: t.text, branch: 'attack/x', merged: true, commit: 'a'.repeat(40), review: { at: Date.now(), critical: [], rest: [{ title: 'Undo for moving a bed', text: 'By hand now.' }], read: [], thread: 'mcp:x', env: 'e' } },
        { id: p.todos[1].id, key: 'k2', title: p.todos[1].text, branch: 'attack/y', merged: true, commit: 'b'.repeat(40) }] }];
      changed(p); Reviews.open(p, p.attacks[0]); const keys = [...document.querySelectorAll('.modal.rv .rvf-acts .btn')].map(b => b.dataset.key.slice(0, 2));
      return [keys, !!Reviews.askBtn(p, p.attacks[0], p.attacks[0].tasks[1]), !!document.querySelector('[data-key="rv-all"]')]; }""")
    ok('it is read there and answered with a task or No, and nothing is sent', got == [['t-', 'n-'], False, False], got)
    pp.wait_for_timeout(300)
    small = pp.evaluate("() => { const m = document.querySelector('.modal.rv'); return [m.scrollWidth <= m.clientWidth, [...m.querySelectorAll('.rvf-acts .btn')].every(b => b.offsetHeight >= 30)]; }")
    ok('it fits, each button big enough for a thumb', small == [True, True], small)
    pp.screenshot(path=str(SHOTS / 'test182_phone.png')); ph.close()
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
