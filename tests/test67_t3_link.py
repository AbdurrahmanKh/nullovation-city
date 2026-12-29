"""Linking T3 threads (0.2.10, Abdurrahman's task "Link T3 Back to the city": "many times I tell Claude in T3 to create a
task in NC from a new conversation, when the task is created it is not linked to the thread. is there a way that it will
be linked to a thread? in addition is there a way to link a task to a thread manually?").

T3 starts every agent with its thread's id in T3CODE_THREAD_ID, so the hooks write it into the session file, and Claude
names it in an update as `thread`. The tasks an update adds are new, and have no T3 linked (his task "Proper T3 linking":
"When I tell you to create tasks, you always link their thread to the task I told that created the tasks, these are new
tasks and should not have a linked T3"): no T3 mark, none under T3 threads, no Check T3. The thread the update came from
(the one it names, else its session's, else the one the watcher pairs with it) is said in a line at the task panel's
foot, which opens it. It is linked only to a task he asked Claude to link ("link it to this conversation": thread: true),
or that it gives a wizard round, ticks off or commits for. A thread two open tasks go on in settles on the last one's
tick. By hand: Link a thread in the task panel, a field over the watcher's threads, and an x on each thread row that
unlinks it. First the hook and the skill's checker, then the city with a Claude folder held in memory."""
import json, os, pathlib, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until, work_dir, large, panel_row

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:300] + ')'))

# ---------- the hook writes the session's thread ----------
HOOK = ROOT / 'src' / 'setup' / 'nullovation-claude-status.py'
work = pathlib.Path(work_dir(prefix='nc-link-'))
home, claude, garden_dir = work / 'home', work / 'Claude-Hooks', work / 'garden'
for d in (home / '.claude', claude, garden_dir):
    d.mkdir(parents=True, exist_ok=True)
base_env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), PYTHONUTF8='1')
base_env.pop('T3CODE_THREAD_ID', None); base_env.pop('CLAUDE_CODE_ENTRYPOINT', None)
def hook(sid, state, event, **env):
    return subprocess.run([sys.executable, str(HOOK), 'hook', state, str(claude)], input=json.dumps({'session_id': sid, 'cwd': str(garden_dir), **event}).encode('utf-8'),
                          env=dict(base_env, **env), capture_output=True, timeout=60)
def sess(sid):
    f = claude / (sid + '.json')
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None
try:
    hook('k-1', 'working', {'hook_event_name': 'UserPromptSubmit', 'prompt': 'Add a task to the garden'}, CLAUDE_CODE_ENTRYPOINT='t3-code', T3CODE_THREAD_ID='mcp:4f2c-a1')
    s = sess('k-1')
    ok(f'in T3, the hook writes the thread the session runs in, from T3CODE_THREAD_ID ({s and s.get("thread")})', s and s.get('thread') == 'mcp:4f2c-a1' and s.get('entry') == 't3-code', s)
    hook('k-2', 'working', {'hook_event_name': 'UserPromptSubmit', 'prompt': 'In a terminal'})
    ok('outside T3 there is no thread', 'thread' not in (sess('k-2') or {'thread': 1}), sess('k-2'))
    hook('k-3', 'working', {'hook_event_name': 'UserPromptSubmit', 'prompt': 'x'}, T3CODE_THREAD_ID='bad id with spaces & "quotes"')
    ok('an id that is not a plain id is left out', 'thread' not in (sess('k-3') or {'thread': 1}), sess('k-3'))

    # ---------- the skill: a new task is linked only when he asks for it ----------
    SKILL = ROOT / '.claude' / 'skills' / 'nullovation-city'
    def check(thread, task={}):
        f = work / 'update.json'
        f.write_text(json.dumps({'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'Added a task.', **({'thread': thread} if thread else {}),
                                 'changes': [{'do': 'add-tasks', 'tasks': [{'text': 'Go over the seed budget', 'description': 'Read it and say what to change.', **task}]}]}), encoding='utf-8')
        r = subprocess.run([sys.executable, str(SKILL / 'scripts' / 'check_plan.py'), str(f)], env=base_env, capture_output=True, text=True, encoding='utf-8')
        return r.returncode, r.stdout
    rc, out = check('mcp:own-1')
    ok('the checker takes an update that names its thread, its new task linked to nothing', rc == 0 and 'linked' not in out and 'links' not in out, out)
    rc, out = check('mcp:own-1', {'thread': True})
    ok('and one that links the task, saying it is only for when he asked', rc == 0 and 'WARNING' in out and 'only when the user asked for it' in out, out)
    rc, out = check('', {'thread': True})
    ok('linked to this conversation with no thread named: refused', rc == 1 and 'names no "thread"' in out, out)
    rc, out = check('mcp:own-1', {'thread': 'mcp:own-1'})
    ok('and so is an id in place of true', rc == 1 and '"thread" on a task is true' in out, out)
    words = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    ok('the skill says a new task gets no conversation, and when to link one', 'The tasks an update adds are new' in words and '`"thread": true`' in words and 'keep that thread, so each opens' not in words)
finally:
    shutil.rmtree(work, ignore_errors=True)

# ---------- the city ----------
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN, CITY = 'C:\\Users\\me\\garden', 'C:\\Users\\me\\city'
BEDS, PLAN, ICONS = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons'
NEW1, NEW2, NEW3, NEW4, NEW5 = 'Sketch the compost corner', 'Price the raised beds', 'Write the watering guide', 'Measure the shed', 'List the seeds to buy'
ASKED, PLAIN, FOLLOW, ROUNDED, TICKED = 'Go over the seed budget', 'Order the gravel', 'Check the bed heights', 'Plan the pond', 'Build the shed'
def S(session, state, mins=0, **kw):
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"
def TH(id, title, folder=GARDEN, status='completed', mins=5):
    return {'id': id, 'env': 'env-1234', 'title': title, 'status': status, 'folder': folder, 'model': 'claude-opus-5-5', 'updated': mins, 'created': mins + 30, 'last': {'text': 'Done: ' + title + '.'}}
THREADS = [TH('mcp:new-1', 'Compost ideas', status='running', mins=1), TH('mcp:beds-1', BEDS, mins=8), TH('t-old', 'Garden budget chat', mins=40),
           TH('mcp:city-1', 'Night lights for the city', folder=CITY, mins=3), TH('mcp:solo-1', 'A thread on its own', mins=12)]

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t67')) { sessionStorage.setItem('nc-t67', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    ctx.add_init_script("""window.__opened = []; const anchorClick = HTMLAnchorElement.prototype.click;
      HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || ''; if (/^t3code:/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };""")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        js(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    js("() => { News._test.forget(); Hold.setQuiet(true); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    ch = js("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    js(f"""() => {{ const p = getProject('{gp}'), c = getProject('{ch}');
      p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true }});
      c.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\city', icon: 'folder', shortcut: true }});
      p.todos.find(t => t.text === {json.dumps(BEDS)}).threads = [{{ id: 'mcp:beds-1', env: 'env-1234', agent: 'Opus 5.5', kind: 'build', title: {json.dumps(BEDS)}, at: Date.now() - 900000, last: Date.now() - 480000 }}];
      persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    close_settings(pg)

    def watch(threads=THREADS, age=0, running=True):
        w = {'app': 'nullovation-city', 'kind': 't3-watch', 'at': 0, 'running': running, 't3': '0.1.11', 'threads': [dict(t) for t in threads]}
        js("([d, age]) => { d.at = Date.now() - age; for (const t of d.threads) t.updated = d.at - t.updated * 60000; window.__ct = (window.__ct || 0) + 1; window.__sub.set('t3/watch.json', { text: JSON.stringify(d), t: Date.now() + window.__ct }); }", [w, age])
        js("() => T3.readWatch()"); pg.wait_for_timeout(450)
    def drop(name, d):
        js(f"() => window.__sub.set('inbox/{name}', {{ text: {json.dumps(json.dumps(d))}, t: Date.now() }})")
        js("() => ClaudeWork.poll()"); pg.wait_for_timeout(1200)
    def upd(tasks, **kw):
        return {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'Added tasks.',
                'changes': [{'do': 'add-tasks', 'tasks': [{'text': t, 'description': 'From the chat.'} for t in tasks]}], **kw}
    threads_of = lambda name: js(f"() => {{ const t = getProject('{gp}').todos.find(x => x.text === {json.dumps(name)}); return t ? (t.threads || []).map(x => ({{ id: x.id, env: x.env, kind: x.kind, title: x.title, agent: x.agent }})) : null; }}")
    mark = lambda name: js(f"""() => {{ const li = [...document.querySelectorAll('#pv .ms-list li.task')].find(x => x.querySelector('.task-title').textContent === {json.dumps(name)}); return li ? !!li.querySelector('.t3-open') : null; }}""")
    tid = lambda name: js(f"() => getProject('{gp}').todos.find(t => t.text === {json.dumps(name)}).id")
    # the conversation a task goes on in, and whether it wears a T3 mark
    goes = lambda name: js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(name)}), th = T3.latest(t); return [th && th.id, !!T3.rowButton(p, t)]; }}")
    # the task's panel: what is under T3 threads, and the line at its foot
    def panel(name):
        js(f"() => FullView.openTask('{gp}', '{tid(name)}')"); pg.wait_for_timeout(350)
        return js("""() => { const s = document.querySelector('#pvSide .pv-t3-sec'), l = document.querySelector('#pvSide .pv-from');
          return { head: s && s.querySelector('.pv-t3-head .lbl').textContent, rows: [...document.querySelectorAll('#pvSide .t3-thread-title')].map(x => x.textContent), from: l && l.textContent }; }""")
    watch()

    # ---------- a task Claude adds is new: no T3 linked ----------
    drop('2026-12-05-1000-garden.json', upd([NEW1], thread='mcp:new-1'))
    th = threads_of(NEW1)
    ok(f'where a task Claude adds came from is kept, the thread the update names ({th})',
       th == [{'id': 'mcp:new-1', 'env': 'env-1234', 'kind': 'added', 'title': 'Compost ideas', 'agent': 'Opus 5.5'}], th)
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(600)
    ok('but the task has no T3 linked: no T3 mark on its row', mark(NEW1) is False, mark(NEW1))
    ok('and no conversation it goes on in', goes(NEW1) == [None, False], goes(NEW1))
    s = panel(NEW1)
    ok(f'none under T3 threads in its panel, as for a task you type; a line at the foot says where it came from ({s})', s == {'head': 'T3 threads', 'rows': [], 'from': 'Claude added this task in “Compost ideas”.'}, s)
    sp, fp = pg.query_selector('#pvSide .pv-tnotes').bounding_box(), pg.query_selector('#pvSide').bounding_box()
    pg.screenshot(path=str(SH / '672-t3-new-task.png'), clip={'x': fp['x'], 'y': sp['y'] - 16, 'width': fp['width'], 'height': fp['y'] + fp['height'] - sp['y'] + 16})
    pg.click('#pvSide .pv-from-link'); pg.wait_for_timeout(200)
    js("() => document.querySelector('#chT3-full').click()"); k = large(pg)
    ok(f'its name opens that conversation here, and its T3 mark in T3 (The Leader\'s Terminal) ({k})', k == 't:mcp:new-1' and js("() => window.__opened.slice(-1)[0]") == 't3code://threads/env-1234/mcp%3Anew-1', js("() => window.__opened.slice(-1)[0]"))
    ok('a task you typed has no such line', panel(ICONS)['from'] is None)
    js("() => FullView.close()"); js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)

    # ---------- no thread named: the session's, from the hooks ----------
    js(S('s-solo', 'working', 0, entry='t3-code', thread='mcp:solo-1', ask='Add two tasks for the garden'))
    js("() => ClaudeWork.poll()"); pg.wait_for_timeout(700)
    drop('2026-12-05-1010-garden.json', upd([NEW2, NEW3]))
    a, c = threads_of(NEW2), threads_of(NEW3)
    ok(f'an update naming no thread: its tasks came from the thread its session runs in, as the hooks name it ({a}, {c})',
       [x['id'] for x in a or []] == ['mcp:solo-1'] and [x['id'] for x in c or []] == ['mcp:solo-1'] and a[0]['kind'] == 'added' and a[0]['title'] == 'A thread on its own', (a, c))
    ok('and neither is linked to it, though Claude works there now', [mark(NEW2), mark(NEW3)] == [False, False] and goes(NEW2) == [None, False], (mark(NEW2), goes(NEW2)))
    js("() => { window.__cf.delete('s-solo.json'); }"); js("() => ClaudeWork.poll()"); pg.wait_for_timeout(500)

    # ---------- the thread the city started for a task: follow-ups are not its ----------
    drop('2026-12-05-1020-garden.json', upd([NEW4], thread='mcp:beds-1', task=BEDS))
    ok(f'tasks added from a thread the city started for a task have nothing of it ({threads_of(NEW4)})', threads_of(NEW4) == [], threads_of(NEW4))

    # ---------- "link it to this conversation": the task he asked it for, and no other ----------
    watch(THREADS + [TH('mcp:own-1', 'Seed budget', mins=2), TH('mcp:own-2', 'A pond plan', mins=2), TH('mcp:own-3', 'A shed', mins=2)])
    d = upd([ASKED, PLAIN], thread='mcp:own-1')
    d['changes'][0]['tasks'][0]['thread'] = True
    drop('2026-12-28-1000-garden.json', d)
    ok(f'a task he asked Claude to link to the conversation is linked to it ({threads_of(ASKED)})', [(x['id'], x['kind'], x['title']) for x in threads_of(ASKED)] == [('mcp:own-1', 'linked', 'Seed budget')] and mark(ASKED) is True and goes(ASKED) == ['mcp:own-1', True], (threads_of(ASKED), goes(ASKED)))
    ok('and the other task of the same update is not', mark(PLAIN) is False and goes(PLAIN) == [None, False], goes(PLAIN))
    d = upd([FOLLOW], thread='mcp:beds-1', task=BEDS)
    d['changes'][0]['tasks'][0]['thread'] = True
    drop('2026-12-28-1005-garden.json', d)
    ok('so is one he asked for in a conversation the city started for a task', [(x['id'], x['kind']) for x in threads_of(FOLLOW)] == [('mcp:beds-1', 'linked')], threads_of(FOLLOW))

    # ---------- one update adds a task and works on it: its round, or its tick ----------
    d = upd([ROUNDED], thread='mcp:own-2')
    d['changes'].append({'do': 'add-round', 'task': ROUNDED, 'file': '2026-12-28-pond-round1.json', 'round': {'config': {'title': 'Pond, Round 1', 'project': 'Garden planner', 'needs_wizard': '0.4.0'},
        'questions': [{'id': 'B1', 'section': 'Pond', 'title': 'Where', 'question': 'Where does the pond go?', 'options': ['By the shed', 'By the beds']}]}})
    drop('2026-12-28-1010-garden.json', d)
    ok(f'a task added with its wizard round goes on in that conversation, which waits for the answers ({threads_of(ROUNDED)})', [(x['id'], x['kind']) for x in threads_of(ROUNDED)] == [('mcp:own-2', 'worked')] and mark(ROUNDED) is True and goes(ROUNDED)[0] == 'mcp:own-2', threads_of(ROUNDED))
    # its round taken back with Undo, on its row in the leader's panel: the conversation only added the task again
    panel_row(pg, ROUNDED)
    pressed = js("() => { const b = [...document.querySelectorAll('#pvLeader .ld-undo')].find(x => x.title === 'Take back the wizard round'); if (b) b.click(); return !!b; }"); pg.wait_for_timeout(300)
    ok(f'Undo on that round takes the link back with it: a new task again, with no T3 ({threads_of(ROUNDED)})', pressed and [(x['id'], x['kind']) for x in threads_of(ROUNDED)] == [('mcp:own-2', 'added')] and mark(ROUNDED) is False and goes(ROUNDED) == [None, False], (pressed, threads_of(ROUNDED), goes(ROUNDED)))
    again = js("() => { const b = [...document.querySelectorAll('.toast button')].filter(x => x.textContent.trim() === 'Undo').pop(); if (b) b.click(); return !!b; }"); pg.wait_for_timeout(300)
    ok('and the toast\'s own Undo brings the two back', again and [(x['id'], x['kind']) for x in threads_of(ROUNDED)] == [('mcp:own-2', 'worked')] and mark(ROUNDED) is True, (again, threads_of(ROUNDED)))
    d = upd([TICKED], thread='mcp:own-3', task=TICKED)
    d['changes'].append({'do': 'done', 'task': TICKED})
    drop('2026-12-28-1015-garden.json', d)
    ok(f'and one added to be ticked off, its work done there ({threads_of(TICKED)})', [(x['id'], x['kind']) for x in threads_of(TICKED)] == [('mcp:own-3', 'worked')] and mark(TICKED) is True, threads_of(TICKED))
    settles = lambda: js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).flatMap(k => JSON.parse(window.__sub.get(k).text).settle)")
    js("() => T3._test.warned(true)")
    js(f"() => {{ const p = getProject('{gp}'); tickTask(p, p.todos.find(x => x.id === '{tid(TICKED)}')); window.changed(p); }}")
    ok('ticking it settles that conversation', until(pg, lambda: 'mcp:own-3' in settles(), 4000), settles())
    js(f"() => {{ const p = getProject('{gp}'), drop = {json.dumps([ASKED, PLAIN, FOLLOW, ROUNDED, TICKED])}; p.todos = p.todos.filter(t => !drop.includes(t.text)); window.changed(p); FullView.render(); }}")
    watch()

    # ---------- the session pairs exactly, two threads at work in one folder ----------
    two = THREADS + [TH('mcp:busy-a', 'Busy A', status='running', mins=0), TH('mcp:busy-b', 'Busy B', status='running', mins=0)]
    watch(two)
    js(S('s-b', 'working', 0, entry='t3-code', thread='mcp:busy-b', ask='Busy B'))
    js("() => ClaudeWork.poll()"); pg.wait_for_timeout(600)
    pair = js(f"() => {{ const s = ClaudeWork.sessionsOf(getProject('{gp}')).find(x => x.session === 's-b'); const w = s && T3.sessionThread(getProject('{gp}'), s); return w ? w.id : null; }}")
    ok(f'a session that names its thread is paired with it, with no guess among threads at work ({pair})', pair == 'mcp:busy-b', pair)
    js("() => { window.__cf.delete('s-b.json'); }"); js("() => ClaudeWork.poll()"); pg.wait_for_timeout(400)
    watch()

    # ---------- kept before the watcher saw it: filled in once it does ----------
    watch(age=200000)                                                # the watcher not heard from
    drop('2026-12-05-1030-garden.json', upd([NEW5], thread='mcp:late-1'))
    th = threads_of(NEW5)
    ok(f'with the watcher away, where the task came from is kept by its id ({th})', th and th[0]['id'] == 'mcp:late-1' and th[0]['env'] == '' and th[0]['kind'] == 'added', th)
    m5 = mark(NEW5)
    ok(f'the open building shows the new task at once ({m5})', m5 is False, js("() => [...document.querySelectorAll('#pv .ms-list li.task .task-title')].map(x => x.textContent)"))
    said = panel(NEW5)['from']; pg.click('#pvSide .pv-from-link'); pg.wait_for_timeout(200)
    js("() => document.querySelector('#chT3-full').click()"); large(pg)
    ok(f'its panel says so with no name yet, its T3 mark opening it in the one T3 the city knows ({said})', said == 'Claude added this task in a T3 conversation.' and js("() => window.__opened.slice(-1)[0]") == 't3code://threads/env-1234/mcp%3Alate-1', [said, js("() => window.__opened.slice(-1)[0]")])
    watch(THREADS + [TH('mcp:late-1', 'Seeds for spring', mins=2)])
    th = threads_of(NEW5)
    ok(f'once the watcher sees it, its environment, title and agent fill in ({th})', th and th[0]['env'] == 'env-1234' and th[0]['title'] == 'Seeds for spring' and th[0]['agent'] == 'Opus 5.5', th)
    said = js("() => (document.querySelector('#pvSide .pv-from') || {}).textContent")
    ok(f'and the open panel says where it came from, the row still with no mark ({said})', said == 'Claude added this task in “Seeds for spring”.' and mark(NEW5) is False, said)
    js("() => document.querySelector('#pvSide .pv-from-link').focus()"); watch(THREADS + [TH('mcp:late-1', 'Seeds for spring', status='running', mins=0)])
    ok('the watcher writing again leaves the focus on it', js("() => document.activeElement && document.activeElement.className") == 'pv-from-link')
    js("() => FullView.close()"); js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
    watch(THREADS + [TH('mcp:late-1', 'Seeds for spring', mins=2)])

    # ---------- a shared thread settles on the last open task's tick, when both go on in it ----------
    js(f"() => {{ const p = getProject('{gp}'); for (const n of [{json.dumps(NEW2)}, {json.dumps(NEW3)}]) p.todos.find(x => x.text === n).threads.forEach(x => {{ x.kind = 'linked'; }}); }}")
    orgs = lambda: js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).map(k => JSON.parse(window.__sub.get(k).text))")
    js("() => { for (const k of [...window.__sub.keys()]) if (k.startsWith('t3/organize-')) window.__sub.delete(k); T3._test.warned(true); }")
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(NEW2)}); tickTask(p, t); window.changed(p); }}"); pg.wait_for_timeout(400)
    o = orgs()
    ok(f'ticking one of two tasks that keep a thread leaves it in T3 ({o})', not any('mcp:solo-1' in x['settle'] for x in o), o)
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(NEW3)}); tickTask(p, t); window.changed(p); }}"); pg.wait_for_timeout(400)
    o = orgs()
    ok(f'ticking the last one settles it ({o})', any('mcp:solo-1' in x['settle'] for x in o), o)
    js(f"() => {{ const p = getProject('{gp}'); for (const n of [{json.dumps(NEW2)}, {json.dumps(NEW3)}]) untickTask(p, p.todos.find(x => x.text === n)); window.changed(p); FullView.render(); }}"); pg.wait_for_timeout(400)

    # ---------- a thread in another building's folder ----------
    drop('2026-12-05-1040-garden.json', upd(['A task to delete'], thread='mcp:city-1'))
    ok('a thread in another building\'s folder is where a task came from too, when the update names it', [x['id'] for x in threads_of('A task to delete') or []] == ['mcp:city-1'])
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === 'A task to delete'); p.todos.splice(p.todos.indexOf(t), 1); window.changed(p); }}")
    ok('and goes with its task when it is deleted', not js("() => !!T3.keepers('mcp:city-1').length || !!T3.addedIn('mcp:city-1').length"))

    # ---------- by hand: Link a thread ----------
    js(f"() => FullView.openTask('{gp}', getProject('{gp}').todos.find(t => t.text === {json.dumps(ICONS)}).id)"); pg.wait_for_timeout(600)
    sec = js("() => { const s = document.querySelector('#pvSide .pv-t3-sec'); return s && { head: s.querySelector('.pv-t3-head .lbl').textContent, btn: (s.querySelector('#pvT3Link') || {}).textContent, rows: s.querySelectorAll('.t3-thread').length }; }")
    ok(f'a task with no thread: the panel has T3 threads with Link a thread, as Notes has Add a note ({sec})', sec == {'head': 'T3 threads', 'btn': 'Link a thread', 'rows': 0}, sec)
    pg.click('#pvT3Link'); pg.wait_for_timeout(300)
    lst = js("""() => ({ focus: document.activeElement && document.activeElement.id, expanded: document.querySelector('#pvT3Link').getAttribute('aria-expanded'),
      opts: [...document.querySelectorAll('#pvT3List .t3-find-opt')].map(o => [o.querySelector('.qa-label').textContent, o.querySelector('.qa-note').textContent]) })""")
    names = [x[0] for x in lst['opts']]
    ok(f'Link a thread opens a field, focused, over the threads the watcher sees ({lst["focus"]}, {names})', lst['focus'] == 'pvT3Find' and lst['expanded'] == 'true' and len(names) == 6, lst)
    ok('the building\'s folder first, newest first, then the rest', names[:5] == ['Compost ideas', 'Seeds for spring', BEDS, 'A thread on its own', 'Garden budget chat'] and names[5] == 'Night lights for the city', names)
    notes = dict(lst['opts'])
    ok(f'each says where it is and how it stands: working, kept by a task, another building ({notes})',
       notes['Compost ideas'].endswith('working') and 'kept by ' + BEDS in notes[BEDS] and notes['Night lights for the city'].startswith('Nullovation City · ') and 'ago' in notes['Garden budget chat'], notes)
    sp = pg.query_selector('#pvSide .pv-t3-sec').bounding_box()
    pg.screenshot(path=str(SH / '670-t3-link-field.png'), clip={'x': sp['x'] - 16, 'y': sp['y'] - 16, 'width': sp['width'] + 32, 'height': sp['height'] + 32})
    # the watcher writing again leaves the field and what is typed alone
    pg.keyboard.type('budg'); pg.wait_for_timeout(200)
    watch()
    st = js("() => ({ focus: document.activeElement && document.activeElement.id, value: (document.querySelector('#pvT3Find') || {}).value, opts: [...document.querySelectorAll('#pvT3List .t3-find-opt .qa-label')].map(x => x.textContent), on: (document.querySelector('#pvT3List .on .qa-label') || {}).textContent })")
    ok(f'typing narrows it, the best fit ready for Enter, and the watcher writing again keeps the field as it is ({st})', st['focus'] == 'pvT3Find' and st['value'] == 'budg' and st['opts'] == ['Garden budget chat'] and st['on'] == 'Garden budget chat', st)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    th = threads_of(ICONS)
    ok(f'Enter links it: the task keeps the thread, linked by hand ({th})', th == [{'id': 't-old', 'env': 'env-1234', 'kind': 'linked', 'title': 'Garden budget chat', 'agent': 'Opus 5.5'}], th)
    after = js("""() => ({ field: !!document.querySelector('#pvT3Find'), focus: document.activeElement && document.activeElement.id, rows: [...document.querySelectorAll('#pvSide .t3-thread-title')].map(x => x.textContent),
      head: document.querySelector('#pvSide .pv-t3-head .lbl').textContent, toast: [...document.querySelectorAll('.toast')].map(x => x.textContent).join(' | ') })""")
    ok(f'the field closes, the focus back on Link a thread, the thread a row, and a toast says it with Undo ({after})',
       not after['field'] and after['focus'] == 'pvT3Link' and after['rows'] == ['Garden budget chat'] and after['head'] == 'T3 thread' and 'Linked Garden budget chat to Add plant icons.' in after['toast'] and 'Undo' in after['toast'], after)
    ok('its row on the list wears the T3 mark', mark(ICONS) is True)
    ok('and Build it goes on in it: the T3 tile names it', js(f"() => T3.latest(getProject('{gp}').todos.find(t => t.text === {json.dumps(ICONS)})).id") == 't-old')
    js("() => { const t = [...document.querySelectorAll('.toast')].find(x => x.textContent.includes('Linked Garden budget')); const u = t && [...t.querySelectorAll('button')].find(b => b.textContent === 'Undo'); if (u) u.click(); }"); pg.wait_for_timeout(300)
    ok('Undo unlinks it again', threads_of(ICONS) == [], threads_of(ICONS))
    # by click, and Esc
    pg.click('#pvT3Link'); pg.wait_for_timeout(250)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
    ok('Esc closes the field before the panel, the focus back on Link a thread', js("() => !document.querySelector('#pvT3Find') && document.activeElement.id === 'pvT3Link' && !!document.querySelector('#pvSide')"))
    pg.click('#pvT3Link'); pg.wait_for_timeout(250)
    pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(100)
    ok('Down highlights the first', js("() => (document.querySelector('#pvT3List .on .qa-label') || {}).textContent") == 'Compost ideas')
    pg.click('#pvT3List .t3-find-opt:has-text("Night lights for the city")'); pg.wait_for_timeout(400)
    ok('a click links one from another building\'s folder', [x['id'] for x in threads_of(ICONS)] == ['mcp:city-1'])
    pg.click('#pvT3Link'); pg.wait_for_timeout(250)
    pg.click('#pvT3List .t3-find-opt:has-text("Compost ideas")'); pg.wait_for_timeout(400)
    ok('a second thread links beside it, the newest first', [x['id'] for x in threads_of(ICONS)] == ['mcp:city-1', 'mcp:new-1'] and js("() => [...document.querySelectorAll('#pvSide .t3-thread-title')].map(x => x.textContent)") == ['Compost ideas', 'Night lights for the city'])
    pg.click('#pvT3Link'); pg.wait_for_timeout(250)
    left = js("() => [...document.querySelectorAll('#pvT3List .t3-find-opt .qa-label')].map(x => x.textContent)")
    ok(f'what the task keeps is left out of the list ({left})', left == [BEDS, 'A thread on its own', 'Garden budget chat'], left)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    sp = pg.query_selector('#pvSide .pv-t3-sec').bounding_box()
    pg.hover('#pvSide .t3-thread-row'); pg.wait_for_timeout(150)
    pg.screenshot(path=str(SH / '671-t3-linked-rows.png'), clip={'x': sp['x'] - 16, 'y': sp['y'] - 16, 'width': sp['width'] + 32, 'height': sp['height'] + 32})

    # ---------- the x unlinks ----------
    xs = js("() => [...document.querySelectorAll('#pvSide .t3-unlink')].map(x => [x.getAttribute('aria-label'), getComputedStyle(x).opacity])")
    ok(f'each row has an x, Unlink <thread> from this task ({xs})', [x[0] for x in xs] == ['Unlink Compost ideas from this task', 'Unlink Night lights for the city from this task'], xs)
    pg.click('#pvSide .t3-unlink[data-thread="mcp:new-1"]'); pg.wait_for_timeout(400)
    un = js("() => ({ rows: [...document.querySelectorAll('#pvSide .t3-thread-title')].map(x => x.textContent), focus: document.activeElement && document.activeElement.dataset.thread, toast: [...document.querySelectorAll('.toast')].map(x => x.textContent).join(' | ') })")
    ok(f'a click unlinks it, the focus on the next x, with a toast and Undo ({un})', un['rows'] == ['Night lights for the city'] and un['focus'] == 'mcp:city-1' and 'Unlinked Compost ideas from Add plant icons.' in un['toast'], un)
    ok('the other task keeping it still keeps it, and T3 is not asked anything', [x['id'] for x in threads_of(NEW1)] == ['mcp:new-1'] and not any('mcp:new-1' in (x['settle'] + x['unsettle']) for x in orgs()))
    js("() => { const t = [...document.querySelectorAll('.toast')].find(x => x.textContent.includes('Unlinked Compost')); const u = t && [...t.querySelectorAll('button')].find(b => b.textContent === 'Undo'); if (u) u.click(); }"); pg.wait_for_timeout(300)
    ok('Undo links it back', sorted(x['id'] for x in threads_of(ICONS)) == ['mcp:city-1', 'mcp:new-1'])

    # ---------- Esc in the panel keeps a link made while it was open ----------
    pg.click('#pvT3Link'); pg.wait_for_timeout(250)
    pg.click('#pvT3List .t3-find-opt:has-text("A thread on its own")'); pg.wait_for_timeout(300)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    ok('Esc in the task panel, undoing its edits, keeps the thread linked, as it keeps a pin', 'mcp:solo-1' in [x['id'] for x in threads_of(ICONS)])

    # ---------- the list says why it is empty ----------
    js(f"() => FullView.openTask('{gp}', getProject('{gp}').todos.find(t => t.text === 'Tune the watering reminders').id)"); pg.wait_for_timeout(500)
    watch(age=200000)
    pg.click('#pvT3Link'); pg.wait_for_timeout(250)
    info = js("() => (document.querySelector('#pvT3List .qa-opt.info') || {}).textContent")
    ok(f'with no watcher, the list says why ({info})', info == "The T3 watcher is not running, so the city cannot list T3's threads. The T3 setup starts it, in Settings, Links.", info)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    watch(running=False)
    pg.click('#pvT3Link'); pg.wait_for_timeout(250)
    info = js("() => (document.querySelector('#pvT3List .qa-opt.info') || {}).textContent")
    ok(f'with T3 closed, the list says so ({info})', info == 'T3 is closed, so the city cannot list its threads. Open T3, then look again.', info)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    watch()
    pg.click('#pvT3Link'); pg.wait_for_timeout(250)
    pg.keyboard.type('zzzz'); pg.wait_for_timeout(150)
    ok('typed with no fit: No T3 thread by that name.', js("() => (document.querySelector('#pvT3List .qa-opt.info') || {}).textContent") == 'No T3 thread by that name.')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)

    # ---------- where it shows ----------
    js("() => T3.setTiles('claude')"); js("() => FullView.render()"); pg.wait_for_timeout(300)
    ok('with Open in Claude on Claude only, a task with no thread has no T3 section', js("() => !document.querySelector('#pvSide .pv-t3-sec')"))
    js("() => T3.setTiles('both')"); js("() => FullView.render()"); pg.wait_for_timeout(300)
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(ICONS)}); tickTask(p, t); t.archived = true; t.archivedAt = Date.now(); window.changed(p); }}")
    js(f"() => FullView.openTask('{gp}', getProject('{gp}').todos.find(t => t.text === {json.dumps(ICONS)}).id)"); pg.wait_for_timeout(500)
    arc = js("() => { const s = document.querySelector('#pvSide .pv-t3-sec'); return s && { rows: s.querySelectorAll('.t3-thread').length, x: s.querySelectorAll('.t3-unlink').length, link: !!s.querySelector('#pvT3Link') }; }")
    ok(f'an archived task\'s threads are to read: no x and no Link a thread ({arc})', arc and arc['rows'] == 3 and arc['x'] == 0 and not arc['link'], arc)

    # ---------- kept in the city ----------
    js("() => persistNow()")
    pg.reload()
    pg.wait_for_function("() => typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(600)
    kinds = js(f"() => [...getProject('{gp}').todos.find(t => t.text === {json.dumps(ICONS)}).threads.map(x => x.kind), ...getProject('{gp}').todos.find(t => t.text === {json.dumps(NEW1)}).threads.map(x => x.kind)]")
    ok(f'after a reload the threads keep how they came, linked and added ({kinds})', sorted(kinds) == ['added', 'linked', 'linked', 'linked'], kinds)

    # ---------- a phone: no Link a thread, since there is no Claude folder ----------
    ph = b.new_context(viewport={'width': 390, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ph.add_init_script(TEST_CITY)
    pp = ph.new_page()
    pp.on('pageerror', lambda e: errors.append(str(e)))
    pp.goto(FILE)
    pp.wait_for_function("() => typeof FullView !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pp.wait_for_timeout(600)
    gp2 = pp.evaluate("() => DB.projects.find(p => p.name === 'Garden planner').id")
    pp.evaluate(f"() => FullView.openTask('{gp2}', getProject('{gp2}').todos[0].id)"); pp.wait_for_timeout(500)
    ok('on a phone, a task with no thread has no T3 section', pp.evaluate("() => !document.querySelector('#pvSide .pv-t3-sec')"))
    ph.close()

    ok('no console errors', not errors, errors[:5])
    b.close()
