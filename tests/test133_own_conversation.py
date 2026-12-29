"""Pass 133: every attack task in its own conversation (his task "Open every attack task in its own conversation": "Claude
added 15 tasks from one conversation, and the city tied all of them to it. When I attacked 5 of them, all 5 were sent
into that one conversation instead of each opening its own. All of them also looked like they were being worked on
whenever Claude replied there."). The conversation that added a task is only where it came from: a link to open, at the
foot of its panel, and no T3 of the task's (his task "Proper T3 linking", test67). One conversation adds five tasks and
keeps working: none of the five wears a T3 mark or lights up, Build it starts a new thread, and an attack on them opens
five conversations, each in its own copy of the folder, played whole: the city's own ask through the real helper, with a
fake t3 command that makes real git worktrees. Then two tasks that share a conversation, one linked by hand, one whose
conversation really worked on it, ticks, and the tasks tied the old way."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SHOTS, TEST_CITY, open_settings, close_settings, until, work_dir, large

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))
FAKE = (ROOT / 'tests' / 'test97_attack.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0].replace('\\\\', '\\')

# ---------- a real repository, the real helper, and a t3 command that makes real worktrees ----------
SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-own-'))
home, local, claude, repo, trees = work / 'home', work / 'local', work / 'Claude-Hooks', work / 'garden', work / 'worktrees'
t3home = home / '.t3'
for d in (home / '.claude', local, claude / 't3', t3home / 'bin', t3home / 'userdata', repo, trees):
    d.mkdir(parents=True, exist_ok=True)
(t3home / 'userdata' / 'environment-id').write_text('env-1234\n', encoding='utf-8')
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1',
           GIT_AUTHOR_NAME='Test Person', GIT_AUTHOR_EMAIL='test@example.com', GIT_COMMITTER_NAME='Test Person', GIT_COMMITTER_EMAIL='test@example.com')
env.pop('T3CODE_HOME', None)
def git(*args): return subprocess.run(['git', '-C', str(repo), *args], env=env, capture_output=True, text=True).stdout.strip()
git('init', '-q', '-b', 'main'); (repo / 'app.txt').write_text('one\n', encoding='utf-8'); git('add', '.'); git('commit', '-q', '-m', 'Start')
LOG, FAKE_T3 = work / 'calls.json', work / 'fake_t3.py'
FAKE_T3.write_text(r'''import json, os, subprocess, sys
log, trees = LOG, TREES; args = sys.argv[1:]
calls = json.load(open(log)) if os.path.exists(log) else []
if '-' in args: sys.stdin.read()
calls.append(args); json.dump(calls, open(log, 'w'))
n = len([c for c in calls if c[:2] == ['thread', 'start']])
if args[:2] == ['thread', 'start']:
    base, branch = args[args.index('--worktree') + 1], args[args.index('--branch') + 1]
    r = subprocess.run(['git', '-C', args[2], 'worktree', 'add', '-q', '-b', branch, os.path.join(trees, branch.replace('/', '-')), base], capture_output=True, text=True)
    if r.returncode: sys.stderr.write(r.stderr); sys.exit(1)
    print(json.dumps({'threadId': 'mcp:own-%d' % n, 'projectId': 'p', 'runId': 'r'})); sys.exit(0)
print('{"ok": true}')
'''.replace('LOG, TREES', repr(str(LOG)) + ', ' + repr(str(trees))), encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{FAKE_T3}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')

FIVE = ['Sketch the compost corner', 'Price the raised beds', 'Write the watering guide', 'Measure the shed', 'List the seeds to buy']
CHAT, BEDS, PLAN, ICONS = 'mcp:chat-1', 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:t3Look', JSON.stringify({ now: true })); } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_function("() => typeof Attack !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(800)
    ev = pg.evaluate
    ev("() => { News._test.forget(); Hold.setQuiet(true); }")
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    task = lambda t: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(t)})"
    tid = lambda t: ev(f"() => {task(t)}.id")
    threads = lambda t: ev(f"() => ({task(t)}.threads || []).map(x => [x.id, x.kind])")
    ev(f"() => {{ getProject('{gp}').links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(str(repo))}, icon: 'folder', shortcut: true }}); persistNow(); }}")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    def watch(status='running', attacks=None, more=()):
        now = ev('() => Date.now()')
        th = lambda i, title, st: {'id': i, 'env': 'env-1234', 'title': title, 'status': st, 'folder': str(repo), 'model': 'claude-opus-5-6', 'updated': now, 'created': now - 60000, 'last': {'text': 'On it.'}}
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now, 'running': True, 't3': '0.1.17', 'attacking': 1, 'going': 1, 'several': 1, 'organizes': 1,
            'folders': {str(repo): {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, 'attacks': attacks or [], 'threads': [th(CHAT, 'Garden ideas', status), *[th(*x) for x in more]]})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(300)
    n = [0]
    def update(changes, **kw):
        n[0] += 1
        ev("([k, d]) => window.__subput(k, d)", [f'inbox/2026-12-28-10{n[0]:02d}-garden.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'thread': CHAT, 'summary': 'From the chat.', 'changes': changes, **kw}])
        ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(700)
    lit = lambda names: ev("""(names) => ({ rows: [...document.querySelectorAll('#pv .ms-list li.task.t3-working .task-title')].map(x => x.textContent).filter(x => names.includes(x)),
      now: [...document.querySelectorAll('#pv .pv-now .task-title')].map(x => x.textContent), marks: [...document.querySelectorAll('#pv .ms-list li.task')].filter(x => names.includes(x.querySelector('.task-title').textContent) && x.querySelector('.t3-open.working')).length })""", names)

    # ---------- one conversation adds five tasks and keeps working ----------
    watch()
    update([{'do': 'add-tasks', 'tasks': [{'text': t, 'description': 'From the chat.'} for t in FIVE]}])
    ok('one conversation adds five tasks, and each keeps it as where it came from', all(threads(t) == [[CHAT, 'added']] for t in FIVE), [threads(t) for t in FIVE])
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    ev(f"() => window.__subput('s-chat.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: 's-chat', state: 'working', cwd: {json.dumps(str(repo))}, entry: 't3-code', thread: '{CHAT}', ask: 'More ideas', at: Date.now(), since: Date.now() - 60000, started: Date.now() - 90000 }})")
    # the fake folder lists only its README at the top: the session is put in as the folder's own file
    ev("""() => { const was = window.__cdir.entries; window.__cdir.entries = async function* () { yield* was(); yield ['s-chat.json', { kind: 'file', name: 's-chat.json', getFile: async () => { const f = window.__sub.get('s-chat.json'); return new File([f.text], 's-chat.json', { lastModified: f.t }); } }]; }; }""")
    ev("() => ClaudeWork.pollNow()"); watch()
    ok('(the building itself says Claude works there)', ev(f"() => ClaudeWork.sessionsOf(getProject('{gp}')).some(s => s.state === 'working')"))
    got = lit(FIVE)
    ok('it keeps working, and none of the five lights up: no row, no mark, nothing in Working now', got == {'rows': [], 'now': [], 'marks': 0}, got)
    ok('nor in All tasks', ev("(names) => { const p = getProject('%s'); return p.todos.filter(t => names.includes(t.text)).every(t => !T3.isWorking(p, t) && !ClaudeWork.onTask(p, t) && !T3.latest(t)); }" % gp, FIVE))
    marks = ev("(names) => [...document.querySelectorAll('#pv .ms-list li.task')].filter(x => names.includes(x.querySelector('.task-title').textContent) && x.querySelector('.t3-open')).length", FIVE)
    ok('nor does any wear a T3 mark: they are new, with no T3 linked', marks == 0, marks)
    ev(f"() => FullView.openTask('{gp}', '{tid(FIVE[0])}')"); pg.wait_for_timeout(400)
    side = ev("() => ({ rows: document.querySelectorAll('#pvSide .t3-thread-row').length, from: (document.querySelector('#pvSide .pv-from') || {}).textContent })")
    ok('its panel lists no thread, and says at its foot where Claude added it', side == {'rows': 0, 'from': 'Claude added this task in “Garden ideas”.'}, side)
    pg.click('#pvSide .pv-from-link'); k = large(pg)
    ok('a click there opens that conversation', k == 't:mcp:chat-1', k)
    pg.screenshot(path=str(SHOTS / 'test133_origin.png'))

    # ---------- Build it opens a new conversation ----------
    ev("""() => { const x = [...document.querySelectorAll('#pvSide button')].find(b => b.textContent.trim() === 'Claude'); x.click(); }"""); pg.wait_for_timeout(300)
    note = ev("() => { const t = document.querySelector('.oc-panel [data-kind=\"t3\"]'); return { note: t.querySelector('.oc-tile-note').textContent, title: t.title, thread: !!document.querySelector('.oc-panel .oc-thread') }; }")
    ok('Build it goes to a new T3 thread, on the building\'s agent, not into that conversation', note['note'] != 'its thread' and 'a new T3 thread' in note['title'] and not note['thread'], note)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ev("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- the attack: five conversations, each in its own copy ----------
    def attack(names):
        ev("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/attack-/.test(k)) window.__sub.delete(k); }")
        ev("() => Attack.open()"); pg.wait_for_timeout(300)
        ev("() => { const x = [...document.querySelectorAll('.atk-t')].find(t => t.textContent.includes('New attack')); if (x) x.click(); }"); pg.wait_for_timeout(200)
        ev("(n) => { const x = [...document.querySelectorAll('.atk-bld')].find(b => b.textContent.includes(n)); if (x) x.click(); }", 'Garden planner'); pg.wait_for_timeout(200)
        for t in names:
            pg.click(f'[data-key="c-{tid(t)}"]'); pg.wait_for_timeout(60)
        chips = ev("(ids) => ids.map(i => { const e = document.querySelector('[data-key=\"ag-' + i + '\"]'); return e && e.title; })", [tid(t) for t in names])
        pg.click('#atkGo'); pg.wait_for_timeout(400)
        k = ev("() => [...window.__sub.keys()].find(k => /^t3\\/attack-[a-z0-9-]+\\.json$/.test(k) && !k.endsWith('check.json'))")
        return ev("(k) => JSON.parse(window.__sub.get(k).text)", k), chips
    ask, chips = attack(FIVE)
    ok('an attack on the five names no conversation for any of them', len(ask['tasks']) == 5 and all(t['thread'] == '' for t in ask['tasks']), [t['thread'] for t in ask['tasks']])
    ok('and each row said it runs as the attack does, not as an old conversation', all(c and 'conversation' not in c for c in chips), chips)
    (claude / 't3' / f'attack-{ask["id"]}.json').write_text(json.dumps(ask), encoding='utf-8')
    subprocess.run([sys.executable, str(SETUP), 'open', 'nullovation-t3:attack/' + ask['id']], env=env, capture_output=True, timeout=120, stdin=subprocess.DEVNULL)
    done = json.loads((claude / 't3' / f'{ask["id"]}.done.json').read_text(encoding='utf-8'))
    got = [t['thread'] for t in done.get('tasks', [])]
    ok('T3 opens five conversations, one a task', done.get('ok') and len(set(got)) == 5 and CHAT not in got, done)
    calls = json.loads(LOG.read_text())
    ok('nothing is sent into the conversation that added them', [c[1] for c in calls if c[0] == 'thread'] == ['start'] * 5, calls)
    copies = [x for x in git('worktree', 'list', '--porcelain').split('\n') if x.startswith('branch refs/heads/attack/')]
    ok('each in its own copy of the folder, on its own branch', len(set(copies)) == 5 and len(list(trees.iterdir())) == 5, copies)
    ev("(d) => window.__subput('t3/' + d.id + '.done.json', d)", done)
    until(pg, f"() => ({task(FIVE[4])}.threads || []).length === 2", 6000)
    ok('each task goes on in its own from now on, the one that added it still where it came from', all(ev(f"() => [T3.latest({task(t)}).id, T3.originOf({task(t)}).id]") == [got[i], CHAT] for i, t in enumerate(FIVE)), [threads(t) for t in FIVE])
    st = {'id': ask['attack'], 'project': 'Garden planner', 'folder': str(repo), 'base': 'main', 'started': ev('() => Date.now()') - 5000, 'state': 'running', 'env': 'env-1234', 'line': [], 'merge': {}, 'finish': {},
          'tasks': [{'key': t['key'], 'title': t['title'], 'branch': t['branch'], 'kind': 'build', 'thread': got[i], 'state': 'working'} for i, t in enumerate(ask['tasks'])]}
    watch(attacks=[st], more=[(got[0], FIVE[0], 'running')] + [(got[i], FIVE[i], 'completed') for i in range(1, 5)])
    ev("() => Attack.close()"); ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
    got_lit = lit(FIVE)
    ok('and only the one whose own conversation works lights up', got_lit['rows'] == [FIVE[0]] and got_lit['now'] == [FIVE[0]] and got_lit['marks'] == 1, got_lit)

    # ---------- a conversation of a task already in a running attack ----------
    ev(f"() => {{ const t = {task(ICONS)}; T3.link(getProject('{gp}'), t, {{ id: '{got[1]}', env: 'env-1234', title: 'x' }}); FullView.close(); }}")
    ev("() => Attack.open()"); pg.wait_for_timeout(300)
    ev("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/attack-/.test(k)) window.__sub.delete(k); }")
    pg.click('[data-key="add"]'); pg.wait_for_timeout(100)
    pg.click(f'[data-key="c-{tid(ICONS)}"]'); pg.wait_for_timeout(100)
    pg.click('#atkGo'); pg.wait_for_timeout(400)
    add = ev("() => { const k = [...window.__sub.keys()].find(k => /^t3\\/attack-[a-z0-9-]+\\.json$/.test(k) && !k.endsWith('check.json')); return JSON.parse(window.__sub.get(k).text); }")
    ok('a task added to the attack whose conversation another of its tasks works in opens its own', add['attack'] == ask['attack'] and [(t['title'], t['thread']) for t in add['tasks']] == [(ICONS, '')], add['tasks'])
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; for (const t of p.todos) delete t.threads; Attack.close(); persistNow(); }}"); watch('completed')

    # ---------- two that share one, one linked by hand, one that worked ----------
    ev(f"""() => {{ const p = getProject('{gp}'), w = {{ id: 'mcp:both', env: 'env-1234', title: 'Beds and plans' }};
      T3.link(p, {task(BEDS)}, w); T3.link(p, {task(PLAN)}, w); T3.link(p, {task(ICONS)}, {{ id: 'mcp:mine', env: 'env-1234', title: 'Icons' }}); }}""")
    ask, chips = attack([BEDS, PLAN, ICONS])
    got = {t['title']: t['thread'] for t in ask['tasks']}
    ok('two tasks linked to one conversation each open their own; one linked by hand alone goes on in its own', got == {BEDS: '', PLAN: '', ICONS: 'mcp:mine'}, got)
    ok('and the rows had said so', 'conversation' not in chips[1] and 'Its conversation goes on' in chips[2], chips)
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; for (const t of p.todos) delete t.threads; Attack.close(); T3.fromUpdate(p, [{task(BEDS)}.id, {task(PLAN)}.id, {task(ICONS)}.id], {{ thread: '{CHAT}' }}); }}")
    # linked by hand from its own list: the origin becomes a conversation like any other, and Undo makes it a link again
    ev(f"() => FullView.openTask('{gp}', '{tid(BEDS)}')"); pg.wait_for_timeout(400)
    pg.click('#pvT3Link'); pg.wait_for_timeout(250)
    ok('Link a thread offers the conversation that added the task', ev("() => [...document.querySelectorAll('#pvT3List .t3-find-opt .qa-label')].map(x => x.textContent)") == ['Garden ideas'])
    pg.click('#pvT3List .t3-find-opt'); pg.wait_for_timeout(300)
    ok('linked by hand, the task goes on in it', threads(BEDS) == [[CHAT, 'linked']] and ev(f"() => T3.latest({task(BEDS)}).id") == CHAT, threads(BEDS))
    ev("() => [...document.querySelectorAll('.toast button')].find(b => b.textContent === 'Undo').click()"); pg.wait_for_timeout(200)
    ok('Undo makes it only where the task came from again', threads(BEDS) == [[CHAT, 'added']], threads(BEDS))
    ev("() => FullView.close()")
    update([{'do': 'done', 'task': PLAN}], task=PLAN)
    ok('a conversation that reports a task it added as done worked on it: that one goes on there, the others do not',
       threads(PLAN) == [[CHAT, 'worked']] and ev(f"() => T3.latest({task(PLAN)}).id") == CHAT and threads(BEDS) == [[CHAT, 'added']] and threads(ICONS) == [[CHAT, 'added']], [threads(t) for t in (PLAN, BEDS, ICONS)])
    update([{'do': 'edit-description', 'task': ICONS, 'description': 'New words.'}], task=ICONS)
    ok('changing its words is not working on it', threads(ICONS) == [[CHAT, 'added']], threads(ICONS))

    # ---------- ticks ----------
    asked = lambda: ev("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).flatMap(k => JSON.parse(window.__sub.get(k).text).settle)")
    ev(f"() => {{ const p = getProject('{gp}'); tickTask(p, {task(ICONS)}); window.changed(p); }}"); pg.wait_for_timeout(300)
    ok('ticking a task leaves the conversation that added it as it is', asked() == [], asked())
    ev(f"() => {{ const p = getProject('{gp}'); tickTask(p, {task(PLAN)}); window.changed(p); }}"); pg.wait_for_timeout(300)
    ok('ticking the one it worked on settles it, the tasks it only added not holding it', asked() == [CHAT], asked())

    # ---------- the tasks tied the old way ----------
    ev(f"""() => {{ const at = Date.now() - 864e5, p = getProject('{gp}'), set = (t, id, sent) => {{ t.done = false; t.doneAt = null; t.threads = [{{ id, env: 'env-1234', agent: 'Opus 5.6', kind: 'added', title: 'Garden ideas', at, last: at + sent }}]; }};
      set({task(BEDS)}, '{CHAT}', 5000); set({task(PLAN)}, '{CHAT}', 5004); set({task(ICONS)}, 'mcp:alone', 9000); set({task(FIVE[0])}, '{CHAT}', 0); set({task(FIVE[1])}, 'mcp:alone', 0);
      const round = (t, mins) => {{ t.round = {{ ...makeRound({{ round: {{ config: {{ title: 'Beds, Round 1', project: 'Garden planner' }}, questions: [{{ id: 'B1', title: 'Beds', question: 'Rows or a grid?', options: ['Rows', 'A grid'] }}] }}, answers: null }}, 'beds-round1.json'), at: at + mins * 60000 }}; }};
      set({task(FIVE[2])}, 'mcp:round', 0); round({task(FIVE[2])}, 0); set({task(FIVE[3])}, 'mcp:later', 0); round({task(FIVE[3])}, 90); persistNow(); }}""")
    pg.wait_for_timeout(500); pg.reload()
    pg.wait_for_function("() => typeof Attack !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(500)
    got = {t: threads(t)[0] for t in (BEDS, PLAN, ICONS, FIVE[0], FIVE[1])}
    ok('several an attack sent into the conversation that added them come loose; the one task sent there alone goes on in it',
       got == {BEDS: [CHAT, 'added'], PLAN: [CHAT, 'added'], ICONS: ['mcp:alone', 'worked'], FIVE[0]: [CHAT, 'added'], FIVE[1]: ['mcp:alone', 'added']}, got)
    got = {t: threads(t)[0] for t in (FIVE[2], FIVE[3])}
    ok('one that came with its wizard round goes on in the conversation that wrote it, which waits for the answers; one given a round later does not',
       got == {FIVE[2]: ['mcp:round', 'worked'], FIVE[3]: ['mcp:later', 'added']} and ev(f"() => !!{task(FIVE[2])}.round"), got)
    ev(f"() => {{ const p = getProject('{gp}'); p.todos.splice(p.todos.indexOf({task(PLAN)}), 1); persistNow(); }}"); pg.wait_for_timeout(500); pg.reload()
    pg.wait_for_function("() => typeof Attack !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(500)
    ok('and stay loose, the others gone', threads(BEDS) == [[CHAT, 'added']], threads(BEDS))
    def link(t):
        """The conversation a task's T3 mark opens, or None with no mark; in T3 here, the Claude folder not let in again since the reload."""
        return ev(f"() => {{ const n = T3.rowButton(getProject('{gp}'), {task(t)}); window.__opened.length = 0; if (n) n.click(); return window.__opened.pop() || null; }}")
    ok('a task\'s T3 mark never opens the conversation that only added it; the one it goes on in, it does', link(BEDS) is None and link(ICONS) == 't3code://threads/env-1234/mcp%3Aalone', [link(BEDS), link(ICONS)])
    ok('no console errors', not errors, errors[:5])
    b.close()
finally:
    shutil.rmtree(work, ignore_errors=True)
