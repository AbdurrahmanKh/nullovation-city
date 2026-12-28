"""Check T3 (0.1.97, Check T3, Round 1; Check T3 Links, Round 1): every page of Claude's takes you to its T3 conversation.

Check T3 takes the place of Go to it on Claude's pages (M1), and since 0.2.0 on the rest (Leader Card Commands,
Round 1, O1), a link on News and a button where a page has buttons; it
opens the thread its hooks or its updates name, else its task's, never a guess (B1); none when no thread is known (B2)
or for a session in a terminal. What an attack's merge chat asks about a task opens the task's own chat (A1). A session with no task is named by its T3 thread's title once the
watcher sees it (F3); a click on a leader at work in News opens its T3 conversation too (M2's note). First the hooks:
a session file made again after three quiet days reads its task from the transcript, so the finish names the task."""
import json, os, pathlib, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, DATA, TEST_CITY, open_settings, close_settings, work_dir

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:300] + ')'))

# ---------- the hooks: a session file made again keeps its task ----------
SCRIPT = ROOT / 'src' / 'setup' / 'nullovation-claude-status.py'
work = pathlib.Path(work_dir(prefix='nc-t62-', dir=str(DATA)))
folder = work / 'Claude'
env = dict(os.environ, HOME=str(work), USERPROFILE=str(work), PYTHONUTF8='1')
env.pop('CLAUDE_CODE_ENTRYPOINT', None)
def hook(state, event):
    return subprocess.run([sys.executable, str(SCRIPT), 'hook', state, str(folder)], input=json.dumps(event).encode('utf-8'), env=env, capture_output=True, timeout=60)
def sess(name):
    f = folder / (name + '.json')
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None
def transcript(path, entries):
    path.write_text(''.join(json.dumps(e) + '\n' for e in entries), encoding='utf-8')
COPY = "[T3 Code: this message came through T3 Code's tools, not from the user typing in this chat.]\n\n# Task: Draw the beds on a grid\nProject: Garden planner\nLeader: Ahmed, Mine Supervisor\n\n## Description\nThe beds."
tr = work / 'old.jsonl'
entries = [
    {'type': 'user', 'message': {'role': 'user', 'content': COPY}},
    {'type': 'user', 'isMeta': True, 'message': {'content': [{'type': 'text', 'text': '# Task: A skill example\nProject: Nope'}]}},
    {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'content': '# Task: A file Claude read\nProject: Other'}]}},
    {'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': '# Task: Claude quoting a copy\nProject: Other'}]}},
    {'type': 'user', 'message': {'content': '<task-notification>\n# Task: A notice\n</task-notification>'}},
    {'type': 'user', 'message': {'content': 'can we start building then?'}},
]
transcript(tr, entries)
base = {'session_id': 's-old', 'cwd': 'C:\\Users\\me\\garden', 'transcript_path': str(tr)}
r = hook('working', {**base, 'hook_event_name': 'UserPromptSubmit', 'prompt': 'what is left for this task?'})
d = sess('s-old')
ok('a session file made again, after three quiet days cleared it, reads its task from the copy in the transcript', d and d.get('task') == 'Draw the beds on a grid' and d.get('project') == 'Garden planner', d)
ok('its ask is the new prompt, and the hook printed nothing', d and d.get('ask') == 'what is left for this task?' and r.stdout == b'' and r.returncode == 0, d)
transcript(tr, entries + [{'type': 'user', 'message': {'content': [{'type': 'text', 'text': '# Task: Water the beds on time\nProject: Garden planner'}]}}])
(folder / 's-old.json').unlink()
hook('working', {**base, 'hook_event_name': 'PostToolUse', 'tool_name': 'Edit'})
ok('the latest copy names it, as each prompt does, read from any event', (sess('s-old') or {}).get('task') == 'Water the beds on time', sess('s-old'))
tr2 = work / 'plain.jsonl'
transcript(tr2, [{'type': 'user', 'message': {'content': 'tidy the css'}}])
hook('working', {**base, 'session_id': 's-plain', 'transcript_path': str(tr2), 'hook_event_name': 'UserPromptSubmit', 'prompt': 'tidy the css'})
ok('a session that began on no copy has no task', 'task' not in (sess('s-plain') or {'task': 1}), sess('s-plain'))
transcript(tr2, [{'type': 'user', 'message': {'content': COPY}}])
hook('done', {**base, 'session_id': 's-plain', 'transcript_path': str(tr2), 'hook_event_name': 'Stop'})
ok('a file already there is not read again: the transcript is read only for a new file', 'task' not in (sess('s-plain') or {'task': 1}), sess('s-plain'))
hook('working', {**base, 'session_id': 's-gone', 'transcript_path': str(work / 'missing.jsonl'), 'hook_event_name': 'UserPromptSubmit', 'prompt': 'hello'})
ok('a transcript that is not there changes nothing', (sess('s-gone') or {}).get('ask') == 'hello' and 'task' not in sess('s-gone') and not (folder / 'hook-errors.log').exists())
shutil.rmtree(work, ignore_errors=True)

# ---------- the city ----------
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
GARDEN = 'C:\\Users\\me\\garden'
def S(session, state, mins=0, **kw):
    """A session file as the hooks write it, last heard from mins minutes ago."""
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t62')) { sessionStorage.setItem('nc-t62', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    ctx.add_init_script(OPENED)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        js(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    js("() => { News._test.forget(); News._test.typeMs(0); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Ahmed', role: 'Mine Supervisor', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id; persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)
    beds = 'Draw the beds on a grid'
    other = js(f"() => getProject('{gp}').todos.find(t => !t.done && t.text !== {json.dumps(beds)}).text")
    poll = lambda ms=900: (js("() => ClaudeWork.poll()"), pg.wait_for_timeout(ms))
    say = lambda: js("""() => { const b = document.querySelector('#ldSay'); if (b.hidden) return null;
      return { type: b.dataset.type, text: document.querySelector('#ldSayText').textContent, acts: [...b.querySelectorAll('#ldSayActs button')].map(x => x.textContent),
        links: [...b.querySelectorAll('.ld-t3-link')].map(x => [x.tagName, x.textContent, x.title]), go: !!b.querySelector('.ld-go') }; }""")
    mini = lambda: (js("() => { const c = document.querySelector('#ldSayMin'); if (!document.querySelector('#ldSay').hidden && c) c.click(); }"), pg.wait_for_timeout(300))
    def face(name):
        js(f"() => {{ const t = [...document.querySelectorAll('#newsList .news-tile')].find(x => x.textContent.includes({json.dumps(name)})); if (t) t.querySelector('.news-face').click(); }}")
        pg.wait_for_timeout(400)
    opened = lambda: js("() => window.__opened.splice(0)")

    # ---------- a finish with no thread to name: Check T3 opens T3 itself (F1) ----------
    js(S('f1', 'done', 5, entry='t3-code', ask='what is left for this task?', reply='There is no code left to write. What remains is setup and testing on your PC.'))
    poll()
    ok('the finish waits in News, as before (F2: waits with its leader)', say() is None and js("() => News.items().some(it => it.moment === 'finished')"))
    face('Ahmed')
    s = say()
    ok(f'its face opens it: a News page that names the conversation by its words, since it began on no task ({s and s["text"]})', s and s['type'] == 'news' and s['text'].startswith('Claude handed “what is left for this task?” back to you.'), s)
    ok('with no thread known there is no Check T3, and nothing opens an empty chat (Check T3 Links, Round 1, B2)', s and s['acts'] == ['Noted'] and not s['go'] and s['links'] == [], s)
    pg.screenshot(path=str(SH / '620-check-t3-finish.png'), clip=pg.query_selector('#ldSay').bounding_box())
    mini()

    # ---------- a session in a terminal has no conversation in T3 ----------
    js(S('f2', 'done', 4, entry='cli', ask='tidy the css', reply='Tidied.'))
    poll()
    js("() => News._test.flat(true)")
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    card = js("""() => [...document.querySelectorAll('#bubble .ld-line')].map(l => ({ moment: l.dataset.moment, says: l.querySelector('.ld-says').textContent,
      t3: [...l.querySelectorAll('.ld-t3-link, .ld-t3')].map(x => x.textContent), go: !!l.querySelector('.ld-go') }))""")
    fin = {c['says'].split(' back')[0]: c for c in card if c['moment'] == 'finished'}
    ok(f'on the status card the same: none on the finish with no thread known, nor on the one in a terminal, no Go to it ({[(k, v["t3"]) for k, v in fin.items()]})',
       fin.get('Claude handed “what is left for this task?”', {}).get('t3') == [] and fin.get('Claude handed “tidy the css”', {}).get('t3') == []
       and not any(c['go'] for c in card), card)
    js("() => { MapView.select(null); News._test.flat(false); }"); pg.wait_for_timeout(300)

    # ---------- what Claude asks first, on its own: Check T3 after its buttons, and the ask stays ----------
    js(f"() => window.__sub.set('inbox/2026-11-27-1200-garden.json', {{ text: {json.dumps(json.dumps({'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': other, 'summary': 'A clearer description', 'changes': [{'do': 'edit-description', 'task': other, 'description': 'Clearer.'}]}))}, t: Date.now() }})")
    pg.wait_for_timeout(4500)
    s = say()
    ok(f'Need Approval opens by itself; its task has no thread, so no Check T3, and no Go to it ({s and s["acts"]})', s and s['type'] == 'approval' and s['acts'] == ['Read', 'Apply', 'No'] and not s['go'], s)
    js(f"""() => {{ const t = getProject('{gp}').todos.find(x => x.text === {json.dumps(other)});
      t.threads = [{{ id: 'cli:t-7', env: 'env-1234', agent: 'Opus 5.5', kind: 'build', title: t.text, at: Date.now() - 600000, last: Date.now() - 60000 }}]; window.changed(getProject('{gp}')); News.redraw(); }}""")
    pg.wait_for_timeout(300)
    tip = js("() => (document.querySelector('#ldSay .ld-t3') || {}).title")
    pg.click('#ldSay .ld-t3'); pg.wait_for_timeout(200)
    ok(f'once the task has a thread, Check T3 opens it, saying where it lands ({tip})', opened() == ['t3code://threads/env-1234/cli%3At-7'] and tip.startswith('Opens its T3 thread, ' + other + ': Opus 5.5'), tip)
    js("() => { const n = document.querySelector('#ldSay .b-claude-dismiss'); if (n) n.click(); }"); pg.wait_for_timeout(400)
    mini()

    # ---------- waiting for your OK, and stopped on an error: Check T3 in place of Go to it ----------
    js(f"""() => {{ const t = getProject('{gp}').todos.find(x => x.text === {json.dumps(beds)});
      t.threads = [{{ id: 'cli:t-9', env: 'env-1234', agent: 'Opus 5.5', kind: 'build', title: t.text, at: Date.now() - 600000, last: Date.now() - 60000 }}]; window.changed(getProject('{gp}')); }}""")
    js(S('w1', 'waiting', 0, entry='t3-code', task=beds, project='Garden planner', ask='# Task: ' + beds, wait='approval', event='PermissionRequest'))
    poll(1500)
    s = say()
    ok(f'Claude needing your OK opens by itself, with Check T3 and no Go to it ({s and (s["type"], s["acts"])})', s and s['type'] == 'approval' and s['text'].startswith('Claude needs your OK on this task.') and s['acts'] == ['Check T3'] and not s['go'], s)
    pg.screenshot(path=str(SH / '621-check-t3-approval.png'), clip=pg.query_selector('#ldSay').bounding_box())
    pg.click('#ldSay .ld-t3'); pg.wait_for_timeout(200)
    ok('which opens the task\'s thread in T3', opened() == ['t3code://threads/env-1234/cli%3At-9'])
    js("() => { window.__cf.delete('w1.json'); }")
    js(S('e1', 'failed', 0, entry='t3-code', ask='run the tests'))
    poll(1500)
    s = say()
    ok(f'an error in a thread the city does not know: Critical, with no Check T3 ({s and (s["type"], s["acts"])})', s and s['type'] == 'critical' and s['acts'] == ['Noted'] and not s['go'], s)
    mini()
    js("() => { window.__cf.delete('e1.json'); }"); poll(400)

    # ---------- a page that is not Claude's: Check T3 in place of Go to it (0.2.0, Leader Card Commands, Round 1, O1) ----------
    js(f"() => {{ const p = getProject('{gp}'), t = nextTask(p); News.add(p, 'due', {{ task: t.text }}, {{ ref: {{ day: ymd(), tid: t.id }}, key: 'due:t62' }}); }}")
    pg.wait_for_timeout(900)
    s = say()
    ok(f'what is not Claude\'s has Check T3 in place of Go to it (0.2.0) ({s and (s["type"], s["acts"])})', s and s['type'] == 'headsup' and s['acts'] == ['Check T3', 'Noted'] and not s['go'] and s['links'] == [], s)
    want = js(f"() => {{ const th = T3.latest(nextTask(getProject('{gp}'))); return th && th.env ? 'thread' : 'new'; }}")
    opened()
    pg.click('#ldSayActs .ld-t3'); pg.wait_for_timeout(300)
    o = opened()
    ok(f'Check T3 there opens the task\'s T3 thread ({want}, {o})', want == 'thread' and len(o) == 1 and o[0].startswith('t3code://threads/'), o)
    mini()
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(600)
    js(f"() => {{ const p = getProject('{gp}'), t = nextTask(p); News.add(p, 'behind', {{ task: t.text }}, {{ ref: {{ level: 1, tid: t.id }}, key: 'behind:t62' }}); News._test.flat(true); Bubble.refresh(); }}")
    pg.wait_for_timeout(600)
    sc = js("""() => { const c = document.querySelector('#bubble .lc[data-type="headsup"]'); return c && { acts: [...c.querySelectorAll('.ld-acts button')].map(b => b.textContent), go: !!c.querySelector('.ld-go') }; }""")
    ok(f'on the status card the same: Check T3 on Heads up, no Go to it ({sc})', sc and sc['acts'] == ['Check T3', 'Noted'] and not sc['go'], sc)
    js("() => { News._test.flat(false); MapView.deselect(); }"); pg.wait_for_timeout(300)
    mini()

    # ---------- the conversation's title, from the watcher (F3), and a leader at work (M2's note) ----------
    js(S('k1', 'working', 0, entry='t3-code', thread='cli:w-1', ask='can you fix the reminders please', thought='Checking the reminder times.'))
    poll()
    K = f"() => ClaudeWork.what(getProject('{gp}'), ClaudeWork.sessionsOf(getProject('{gp}')).find(s => s.session === 'k1'))"
    ok(f'with no watcher, a session with no task is named by its prompt in quotes ({js(K)})', js(K) == '“can you fix the reminders please”')
    w = {'app': 'nullovation-city', 'kind': 't3-watch', 'at': 0, 'running': True, 't3': '0.1.11', 'threads': [
        {'id': 'cli:w-1', 'env': 'env-1234', 'title': 'Fix the reminders', 'status': 'running', 'folder': GARDEN, 'updated': 0, 'last': {'text': 'Looking at the times.'}}]}
    js("(d) => { d.at = Date.now(); d.threads[0].updated = Date.now(); window.__sub.set('t3/watch.json', { text: JSON.stringify(d), t: Date.now() + (window.__ct++) }); }", w)
    js("() => T3.readWatch()"); pg.wait_for_timeout(500)
    ok(f'once the watcher sees its thread, by the thread\'s title as T3 lists it ({js(K)})', js(K) == '“Fix the reminders”')
    row = js("() => { const r = document.querySelector('#newsWork .news-work'); return r ? { title: r.querySelector('.news-work-face').title, thought: r.querySelector('.news-thought').textContent } : null; }")
    ok(f'the leader at work in News names it so too, and says it can check T3 ({row})', row and row['title'] == 'Ahmed, Mine Supervisor: Claude is working on “Fix the reminders” in Garden planner. Talk about it, and check T3.' and row['thought'] == 'Checking the reminder times.', row)
    opened()
    pg.click('#newsWork .news-work-face'); pg.wait_for_timeout(400)
    s = say()
    ok(f'a click opens its bubble on that conversation, and its T3 conversation too ({s and s["text"]})', s and s['text'].startswith('Claude is working on “Fix the reminders”') and opened() == ['t3code://threads/env-1234/cli%3Aw-1'], s)
    mini()

    # ---------- 0.2.1: every message that names a T3 conversation can open it ("when I recieve anything, if it has T3
    # I should be able to click it") ----------
    # the greeting, while its next task has a T3 thread; none while it has none, not even T3 Code itself
    op = js("() => DB.projects.find(p => p.name !== 'Garden planner').id")
    js(f"""() => {{ const p = getProject('{op}'); p.urgency = {{ system: 'none', days: 1, lastWorked: null, pickedAt: null }}; for (const t of p.todos) delete t.due;
      const l = blankLeader({{ name: 'Rana', role: 'Archivist', color: '#B58CFF' }}); DB.leaders.push(l); p.leader = l.id; persistNow(); News._test.forget(); }}""")
    greet = lambda: js(f"""() => {{ const c = document.querySelector('#bubble .lc'); return c && {{ plain: c.classList.contains('plain'), says: (c.querySelector('.ld-says') || {{}}).textContent,
      links: [...c.querySelectorAll('.ld-t3-link')].map(a => [a.textContent, a.title]), acts: [...c.querySelectorAll('.ld-acts button')].map(b => b.textContent) }}; }}""")
    js(f"() => MapView.select('{op}')"); pg.wait_for_timeout(600)
    g = greet()
    ok(f'the greeting, its next task with no T3 conversation: no Check T3 ({g})', g and g['plain'] and 'This one is next.' in g['says'] and g['links'] == [], g)
    js(f"""() => {{ const p = getProject('{op}'), t = nextTask(p); t.threads = [{{ id: 'cli:g-1', env: 'env-1234', agent: 'Sonnet 5.5', kind: 'build', title: t.text, at: Date.now() - 900000, last: Date.now() - 300000 }}];
      window.changed(p); Bubble.refresh(); }}""")
    pg.wait_for_timeout(400)
    g = greet()
    ok(f'once it has a thread, Check T3 under the greeting, a link, saying where it lands ({g})', g and g['plain'] and g['acts'] == [] and len(g['links']) == 1 and g['links'][0][0] == 'Check T3'
       and g['links'][0][1].startswith('Opens its T3 thread') and 'Sonnet 5.5' in g['links'][0][1], g)
    pg.screenshot(path=str(SH / '622-check-t3-greeting.png'), clip=pg.query_selector('#bubble').bounding_box())
    opened()
    pg.click('#bubble .lc .ld-t3-link'); pg.wait_for_timeout(200)
    ok('a click opens that thread in T3', opened() == ['t3code://threads/env-1234/cli%3Ag-1'])
    js(f"() => {{ FullView.open('{op}'); }}"); pg.wait_for_timeout(700)
    lv = js("() => { const c = document.querySelector('#pvLeader .lc'); return c ? [...c.querySelectorAll('.ld-t3-link')].map(a => a.textContent) : null; }")
    ok(f'on the leader card the same ({lv})', lv == ['Check T3'], lv)
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    js("() => MapView.deselect()"); pg.wait_for_timeout(300)

    # Gus's word: the task to start with, while it has a T3 conversation
    js(f"""() => {{ const p = getProject('{op}'), t = nextTask(p); t.due = ymd(addDays(new Date(), -9)); window.changed(p); }}""")
    fx = js("() => { const r = Gus.report(); return r.fix && r.fix.t ? { task: r.fix.t.text, thread: !!T3.latest(r.fix.t) } : null; }")
    js("() => { Garbage.setOn(true); Gus.open(); }"); pg.wait_for_timeout(700)
    gus = lambda: js("() => ({ fix: document.querySelector('#gusFix').textContent, links: [...document.querySelectorAll('#gusT3 .ld-t3-link')].map(a => [a.textContent, a.title]), hidden: document.querySelector('#gusT3').hidden })")
    gs = gus()
    ok(f'Gus says the task to start with; with its T3 thread, Check T3 under it ({fx}, {gs})', fx and fx['thread'] and gs['fix'].startswith('Start with ') and not gs['hidden']
       and [l[0] for l in gs['links']] == ['Check T3'] and gs['links'][0][1].startswith('Opens its T3 thread'), gs)
    pg.screenshot(path=str(SH / '623-check-t3-gus.png'), clip=pg.query_selector('#gusSay').bounding_box())
    opened()
    pg.click('#gusT3 .ld-t3-link'); pg.wait_for_timeout(200)
    ok('a click opens it in T3', opened() == ['t3code://threads/env-1234/cli%3Ag-1'])
    js(f"() => {{ const p = getProject('{op}'); delete nextTask(p).threads; window.changed(p); Gus.render(); }}"); pg.wait_for_timeout(200)
    gs = gus()
    ok(f'a task with no T3 conversation: none, not T3 Code itself ({gs})', gs['hidden'] and gs['links'] == [], gs)
    js("() => { Gus.heard(); Garbage.setOn(false); }"); pg.wait_for_timeout(300)

    # the toasts: a send into a task's thread that T3 refused, and the city unable to ask T3 to settle a thread
    toast = lambda: js("() => { const t = document.querySelector('#toast'); return t.classList.contains('show') ? { text: t.textContent, acts: [...t.querySelectorAll('.toast-act')].map(b => b.textContent) } : null; }")
    js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(beds)});
      T3.send({{ project: p, folder: {json.dumps(GARDEN)}, text: 'Go on.', title: t.text, task: t, thread: T3.latest(t) }}); }}""")
    pg.wait_for_timeout(400)
    sid = js("() => { const k = [...window.__sub.keys()].find(k => /^t3\\/send-/.test(k)); return k ? k.slice(8, -5) : null; }")
    js("(id) => { window.__sub.delete('t3/send-' + id + '.json'); window.__sub.set('t3/' + id + '.done.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-sent', version: 1, id, ok: false, error: 'T3 has no thread cli:t-9.' }), t: Date.now() }); }", sid)
    pg.wait_for_timeout(1600)
    tt = toast()
    ok(f'a send into its thread that T3 refused: its words, with Check T3 ({tt})', tt and tt['text'] == 'T3 has no thread cli:t-9. Check T3' and tt['acts'] == ['Check T3'], tt)
    opened()
    pg.click('#toast .toast-act'); pg.wait_for_timeout(200)
    ok('which opens the thread it was sent into', opened() == ['t3code://threads/env-1234/cli%3At-9'])
    js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(beds)}); window.__cw = ClaudeWork.write;
      ClaudeWork.write = async () => {{ const e = new Error('no'); e.name = 'NotAllowedError'; throw e; }}; tickTask(p, t); window.changed(p); }}""")
    pg.wait_for_timeout(300)
    js("() => { ClaudeWork.write = window.__cw; }")
    pg.wait_for_timeout(200)
    tt = toast()
    ok(f'the city unable to ask T3 to settle the ticked task\'s thread: said, with Check T3 ({tt})', tt and tt['text'].startswith('The city could not reach T3 through the Claude folder') and tt['acts'] == ['Check T3'], tt)
    opened()
    pg.click('#toast .toast-act'); pg.wait_for_timeout(200)
    ok('which opens that thread, to settle it by hand', opened() == ['t3code://threads/env-1234/cli%3At-9'])

    # ---------- a conversation with no task, wherever it works: its hooks name its thread, and nothing else does ----------
    # His task "Check T3 from building quick view doesn't work": one that moved into a subfolder. Paired by folder and
    # time from 0.1.93 on, which opened other chats; never since Check T3 Links, Round 1, B1.
    js("() => { for (const k of [...window.__cf.keys()]) window.__cf.delete(k); MapView.deselect(); }")
    poll(400)
    js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => !x.done && x.text !== {json.dumps(beds)});
      t.threads = [{{ id: 'cli:f-1', env: 'env-1234', agent: 'Opus 5.5', kind: 'linked', title: 'Needs rating needs changing', at: Date.now() - 864e5, last: Date.now() - 864e5 }}]; window.changed(p); }}""")
    def watch(threads):
        js("(ts) => { const now = Date.now(); window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', at: now, running: true, t3: '0.1.11', threads: ts.map(x => ({ ...x, updated: now - x.ago * 60000 })) }), t: now + (window.__ct++) }); }", threads)
        js("() => T3.readWatch()"); pg.wait_for_timeout(500)
    F1 = {'id': 'cli:f-1', 'env': 'env-1234', 'title': 'Needs rating needs changing', 'status': 'completed', 'folder': GARDEN, 'ago': 0, 'last': {'text': 'Fixed the exception.'}}
    watch([F1, {'id': 'cli:f-0', 'env': 'env-1234', 'title': 'An older one', 'status': 'completed', 'folder': GARDEN, 'ago': 30}])
    sub = GARDEN + '\\app\\src'
    js(S('f9', 'done', 0, entry='t3-code', ask='I am getting an exception', reply='Fixed the exception.', cwd=sub))
    poll(1500)
    ok('with no thread named, one busy in its folder at the same moment is not taken for its own (B1: never guess)',
       js(f"() => T3.sessionThread(getProject('{gp}'), ClaudeWork.sessionsOf(getProject('{gp}')).find(s => s.session === 'f9'))") is None)
    js(S('f9', 'done', 0, entry='t3-code', ask='I am getting an exception', reply='Fixed the exception.', cwd=sub, thread='cli:f-1'))
    poll(1500)
    F9 = f"() => ClaudeWork.sessionsOf(getProject('{gp}')).find(s => s.session === 'f9')"
    th = js(f"() => {{ const w = T3.sessionThread(getProject('{gp}'), ({F9})()); return w && w.id; }}")
    ok(f'its hooks naming its thread, it is paired with it, in a subfolder too ({th})', th == 'cli:f-1', th)
    ok(f'so its finish is named by the thread\'s title ({js(K.replace("k1", "f9"))})', js(K.replace('k1', 'f9')) == '“Needs rating needs changing”')
    js("() => News._test.flat(true)")
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    fin = lambda root: js(f"""() => {{ const l = [...document.querySelectorAll('{root} .ld-line')].find(l => l.dataset.moment === 'finished' && l.textContent.includes('Needs rating needs changing'));
      return l ? [...l.querySelectorAll('.ld-t3-link, .ld-t3')].map(a => a.title) : null; }}""")
    def click_fin(root):
        js(f"""() => {{ const l = [...document.querySelectorAll('{root} .ld-line')].find(l => l.dataset.moment === 'finished' && l.textContent.includes('Needs rating needs changing'));
          const a = l && l.querySelector('.ld-t3-link, .ld-t3'); if (a) a.click(); }}""")
        pg.wait_for_timeout(200)
        return opened()
    f = fin('#bubble')
    ok(f'on the status card its Check T3 says it opens that thread ({f})', f and len(f) == 1 and f[0].startswith('Opens its T3 thread, Needs rating needs changing'), f)
    opened()
    ok('and opens it', click_fin('#bubble') == ['t3code://threads/env-1234/cli%3Af-1'])
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    ok('on the leader card inside the building the same', click_fin('#pvLeader') == ['t3code://threads/env-1234/cli%3Af-1'])
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    kept = js("() => JSON.parse(localStorage.getItem('nullovation-city:t3Sure') || '{}').f9")
    ok(f'the pairing is kept in this browser ({kept})', kept and kept['id'] == 'cli:f-1' and kept['env'] == 'env-1234' and kept['title'] == 'Needs rating needs changing', kept)
    # the watcher lists the last day's threads, while a message stays until you act on it (0.3.32)
    watch([{'id': 'cli:z-1', 'env': 'env-1234', 'title': 'Elsewhere', 'status': 'completed', 'folder': 'C:\\Users\\me\\other', 'ago': 0}])
    js("() => { Bubble.refresh(); Leaders.redrawCard(); }"); pg.wait_for_timeout(300)
    f = fin('#bubble')
    ok(f'once the watcher no longer lists the thread, Check T3 still says it opens it ({f})', f and f[0].startswith('Opens its T3 thread, Needs rating needs changing'), f)
    opened()
    ok('and opens it', click_fin('#bubble') == ['t3code://threads/env-1234/cli%3Af-1'])
    ok(f'and the finish keeps its name ({js(K.replace("k1", "f9"))})', js(K.replace('k1', 'f9')) == '“Needs rating needs changing”')
    # a session whose hooks name its thread (0.2.10) that a task keeps, once the watcher no longer lists it
    js(S('f6', 'done', 0, entry='t3-code', ask='what is left?', thread='cli:f-1'))
    watch([])
    poll(1200)
    go = js(f"() => {{ const p = getProject('{gp}'), s = ClaudeWork.sessionsOf(p).find(x => x.session === 'f6'); const g = T3.pairedOf(s); return g && [g.id, g.env]; }}")
    ok(f'a session whose hooks name its thread opens it through the task that keeps it, the watcher not listing it ({go})', go == ['cli:f-1', 'env-1234'], go)
    js("() => { News._test.flat(false); MapView.deselect(); }"); pg.wait_for_timeout(300)

    # ---------- his task "The check T3 button in the leader card often doesn't link to the right conversation" ----------
    # An update names the T3 thread it came from (`thread`, the nullovation-city skill since 0.1.3), and the city let it
    # go: a conversation with no task of its own (a thread started in T3, or a new Claude session in an old thread) had
    # its thread guessed from its folder, and with several conversations in that folder Check T3 on its page opened T3
    # Code itself; and an update no session claimed went under whichever session was busy on the building.
    js("() => { for (const k of [...window.__cf.keys()]) window.__cf.delete(k); News._test.forget(); MapView.deselect(); }")
    poll(400)
    sow, timer = 'Sow the seeds in trays', 'Put the watering on a timer'
    js(f"""() => {{ const p = getProject('{gp}'), m = p.todos.find(t => !t.done).milestoneId;
      p.todos.push({{ id: 'tk-sow', text: {json.dumps(sow)}, description: '', done: false, doneAt: null, due: null, milestoneId: m,
        threads: [{{ id: 'mcp:a-1', env: 'env-1234', agent: 'Opus 5.5', kind: 'build', title: {json.dumps(sow)}, at: Date.now() - 3600000, last: Date.now() - 3600000 }}] }});
      p.todos.push({{ id: 'tk-timer', text: {json.dumps(timer)}, description: '', done: false, doneAt: null, due: null, milestoneId: m }}); window.changed(p); }}""")
    watch([{'id': 'mcp:a-1', 'env': 'env-1234', 'title': sow, 'status': 'running', 'folder': GARDEN, 'ago': 0},
           {'id': 'mcp:b-2', 'env': 'env-1234', 'title': 'Plan the watering', 'status': 'completed', 'folder': GARDEN, 'ago': 0, 'last': {'text': 'The timer runs.'}},
           {'id': 'mcp:x-9', 'env': 'env-1234', 'title': 'Something else', 'status': 'completed', 'folder': GARDEN, 'ago': 1}])
    js(S('ca', 'working', 0, entry='t3-code', task=sow, project='Garden planner', ask='# Task: ' + sow))
    js(S('cb', 'done', 0, entry='t3-code', thread='mcp:b-2', ask='go on with the watering', reply='The timer runs.'))
    poll()
    upd = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'thread': 'mcp:b-2', 'summary': 'The watering runs on a timer.',
           'changes': [{'do': 'done', 'task': timer}]}
    js(f"() => window.__sub.set('inbox/2026-12-19-2300-garden.json', {{ text: {json.dumps(json.dumps(upd))}, t: Date.now() }})")
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(900)
    rep = js("() => News._test.reports().find(r => r.summary === 'The watering runs on a timer.')")
    ok(f'an update naming its thread goes under the session in that thread, never under one busy on another task in another thread ({rep and rep.get("sid")})',
       rep and rep.get('sid') == 'cb' and rep.get('thread') == 'mcp:b-2', rep)
    mini()
    js("() => News._test.flat(true)")
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    def conv_t3(root, says):
        return js(f"""() => {{ const l = [...document.querySelectorAll('{root} .lc')].find(c => c.dataset.type && (c.querySelector('.ld-says') || {{}}).textContent.startsWith({json.dumps(says)}));
          if (!l) return null; const a = l.querySelector('.ld-t3-link, .ld-t3'); return a ? {{ title: a.title, line: (l.querySelector('.lc-tline') || {{}}).textContent }} : {{ none: true }}; }}""")
    def conv_click(root, says):
        opened()
        js(f"""() => {{ const l = [...document.querySelectorAll('{root} .lc')].find(c => c.dataset.type && (c.querySelector('.ld-says') || {{}}).textContent.startsWith({json.dumps(says)}));
          const a = l && l.querySelector('.ld-t3-link, .ld-t3'); if (a) a.click(); }}""")
        pg.wait_for_timeout(200)
        return opened()
    c = conv_t3('#bubble', 'Claude handed this task back to you.')
    ok(f'its page names the task it was about, which keeps no thread, and Check T3 says it opens the thread the update came from ({c})',
       c and c.get('line', '').endswith(timer) and c.get('title', '').startswith('Opens its T3 thread, Plan the watering'), c)
    ok('a click opens that conversation', conv_click('#bubble', 'Claude handed this task back to you.') == ['t3code://threads/env-1234/mcp%3Ab-2'])
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    ok('on the leader card inside the building the same', conv_click('#pvLeader', 'Claude handed this task back to you.') == ['t3code://threads/env-1234/mcp%3Ab-2'])
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    w = js(f"() => {{ const p = getProject('{gp}'), s = ClaudeWork.sessionsOf(p).find(x => x.session === 'cb'); const t = T3.sessionThread(p, s); return t && t.id; }}")
    ok(f'the session is paired with the thread its update named, though its folder holds three ({w})', w == 'mcp:b-2', w)
    # its next turn sends nothing: the conversation keeps the thread its earlier update named
    js(S('cb', 'working', 0, entry='t3-code', thread='mcp:b-2', ask='commit and push it'))
    poll()
    js(S('cb', 'done', 0, entry='t3-code', thread='mcp:b-2', ask='commit and push it', reply='Committed and pushed.'))
    poll()
    js("() => { Bubble.refresh(); }"); pg.wait_for_timeout(300)
    ok('its next turn, which sent no update, still opens it', conv_click('#bubble', 'Claude handed') == ['t3code://threads/env-1234/mcp%3Ab-2'])
    # the thread known by its id alone: the watcher no longer lists it, and no task keeps it
    watch([{'id': 'mcp:z-1', 'env': 'env-1234', 'title': 'Elsewhere', 'status': 'completed', 'folder': 'C:\\Users\\me\\other', 'ago': 0}])
    js("() => { localStorage.removeItem('nullovation-city:t3Sure'); Bubble.refresh(); }"); pg.wait_for_timeout(300)
    ok('once the watcher no longer lists it, it still opens it, in the one T3 environment the city knows', conv_click('#bubble', 'Claude handed') == ['t3code://threads/env-1234/mcp%3Ab-2'])
    js("() => { News._test.flat(false); MapView.deselect(); }"); pg.wait_for_timeout(300)

    # ---------- after an attack: what its merge chat asks about a task opens the task's own chat (Check T3 Links, A1) ----------
    js("() => { for (const k of [...window.__cf.keys()]) window.__cf.delete(k); for (const k of [...window.__sub.keys()]) if (k.startsWith('inbox/pending/')) window.__sub.delete(k); News._test.forget(); MapView.deselect(); }")
    M = {'id': 'mcp:m-1', 'env': 'env-1234', 'title': 'Attack merge: Garden planner', 'status': 'completed', 'folder': GARDEN, 'ago': 0, 'last': {'text': 'Merged.'}}
    own = {'id': 'mcp:a-1', 'env': 'env-1234', 'title': sow, 'status': 'completed', 'folder': GARDEN, 'ago': 5}
    def watch_attack(attacks):
        js("([ts, attacks]) => { const now = Date.now(); window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', at: now, running: true, t3: '0.1.18', attacks, threads: ts.map(x => ({ ...x, updated: now - x.ago * 60000 })) }), t: now + (window.__ct++) }); }", [[M, own], attacks])
        js("() => T3.readWatch()"); pg.wait_for_timeout(500)
    watch_attack([{'id': 'at-1', 'state': 'running', 'line': [], 'tasks': [], 'merge': {'thread': 'mcp:m-1', 'state': ''}}])
    js(S('mg', 'done', 0, entry='t3-code', thread='mcp:m-1', ask='# Attack merge: Garden planner', reply='Merged.'))
    poll()
    js(f"() => window.__sub.set('inbox/2026-12-28-2300-garden.json', {{ text: {json.dumps(json.dumps({'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': sow, 'thread': 'mcp:m-1', 'summary': 'Merged.', 'changes': [{'do': 'done', 'task': sow}]}))}, t: Date.now() }})")
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(1200)
    s = say()
    ok(f'the merge chat asks to tick the task off ({s and s["text"]})', s and s['type'] == 'approval', s)
    tip = js("() => (document.querySelector('#ldSay .ld-t3, #ldSay .ld-t3-link') || {}).title")
    opened()
    js("() => document.querySelector('#ldSay .ld-t3, #ldSay .ld-t3-link').click()"); pg.wait_for_timeout(200)
    o = opened()
    ok(f'its Check T3 opens the chat the task was built in, not the merge chat ({tip}, {o})', o == ['t3code://threads/env-1234/mcp%3Aa-1'] and sow in (tip or ''), (tip, o))
    watch_attack([])                                                       # the watcher lets a finished attack go after two weeks
    js("() => News.redraw()"); pg.wait_for_timeout(300)
    js("() => document.querySelector('#ldSay .ld-t3, #ldSay .ld-t3-link').click()"); pg.wait_for_timeout(200)
    ok('the same once the watcher no longer knows the attack', opened() == ['t3code://threads/env-1234/mcp%3Aa-1'])
    go = js(f"() => {{ const p = getProject('{gp}'), s = ClaudeWork.sessionsOf(p).find(x => x.session === 'mg'), w = T3.sessionThread(p, s); return w && w.id; }}")
    ok(f'the merge conversation itself is still the merge chat ({go})', go == 'mcp:m-1', go)

    ok('no console errors', not errors, errors[:3])
    b.close()
