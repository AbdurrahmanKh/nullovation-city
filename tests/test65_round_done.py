"""Done on a round's pages (0.2.2, Abdurrahman's task "With a new wizard round recieve: I should be able to send
Answered to T3 directly": "a button that says: done, and it will simply send "done" to t3 so it will continue the work").

Quill's two pages about a round, Claude attached a wizard round and Your answers are in, carry Done beside Check T3:
it sends "done" into the thread Check T3 opens, the task's own thread or the one the watcher sees for its session, as
a reply goes, and the round's other pages go with it. None with no thread to name (Check T3 opening T3 Code itself),
for a session in a terminal, on a ticked task, or while the sends cannot go through the Claude folder. Last, the send
the city wrote goes through the real helper against a fake t3: t3 thread send, with "done" on its input."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, DATA, TEST_CITY, open_settings, close_settings

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:300] + ')'))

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
def ROUND(title):
    return {'config': {'title': title, 'project': 'Garden planner', 'needs_wizard': '0.4.0'}, 'questions': [
        {'id': 'B1', 'section': 'Beds', 'title': 'Bed layout', 'question': 'How should the beds be laid out?', 'options': ['Three rows', 'A grid']},
        {'id': 'B2', 'section': 'Beds', 'title': 'Paths', 'question': 'Should paths show on the grid?', 'options': ['Yes', 'No']}]}
sent_doc = None

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t65')) { sessionStorage.setItem('nc-t65', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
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
        done: (b.querySelector('#ldSayActs .ld-done') || {}).title || '' }; }""")
    mini = lambda: (js("() => { const c = document.querySelector('#ldSayMin'); if (!document.querySelector('#ldSay').hidden && c) c.click(); }"), pg.wait_for_timeout(300))
    opened = lambda: js("() => window.__opened.splice(0)")
    sends = lambda: js("() => [...window.__sub].filter(([k]) => /^t3\\/send-/.test(k)).map(([k, f]) => JSON.parse(f.text))")
    clear_sends = lambda: js("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/send-/.test(k)) window.__sub.delete(k); }")
    toast = lambda: js("() => { const t = document.querySelector('#toast'); return t.classList.contains('show') ? { text: t.textContent, acts: [...t.querySelectorAll('.toast-act')].map(b => b.textContent) } : null; }")
    def helper_answers(s, **extra):
        js("([s, extra]) => { window.__sub.delete('t3/send-' + s.id + '.json'); window.__sub.set('t3/' + s.id + '.done.json', { text: JSON.stringify(Object.assign({ app: 'nullovation-city', kind: 't3-sent', version: 1, id: s.id }, extra)), t: Date.now() }); }", [s, extra])
        pg.wait_for_timeout(1500)
    def add_round(task, title, stamp):
        doc = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': task, 'summary': 'A round for ' + task,
               'changes': [{'do': 'add-round', 'task': task, 'file': stamp + '-round.json', 'round': ROUND(title)}]}
        js(f"() => window.__sub.set('inbox/2026-11-29-{stamp}-garden.json', {{ text: {json.dumps(json.dumps(doc))}, t: Date.now() }})")
        pg.wait_for_timeout(4500)
    tid = lambda name: js(f"() => getProject('{gp}').todos.find(t => t.text === {json.dumps(name)}).id")
    quill = lambda: js(f"() => News.items().filter(it => it.pid === '{gp}' && (it.moment === 'round' || it.moment === 'answers')).map(it => [it.moment, it.ref.tid])")

    # ---------- a round arrives on a task with no T3 thread: no Done, since there is no thread to name ----------
    add_round(beds, 'Beds, Round 1', '0900')
    s = say()
    ok(f'the round opens by itself on Quill\'s page, with Read, Undo and Check T3 and no Done: its task has no thread, so Check T3 opens T3 Code itself ({s and s["acts"]})',
       s and s['type'] == 'wizard' and s['text'].startswith('Claude attached a wizard round to this task: Beds, Round 1.') and s['acts'] == ['Read', 'Undo', 'Check T3'], s)

    # ---------- the task keeps its thread: Done, between Undo and Check T3 ----------
    js(f"""() => {{ const t = getProject('{gp}').todos.find(x => x.text === {json.dumps(beds)});
      t.threads = [{{ id: 'cli:t-9', env: 'env-1234', agent: 'Opus 5.5', kind: 'think', title: 'Think: ' + t.text, at: Date.now() - 600000, last: Date.now() - 60000 }}]; window.changed(getProject('{gp}')); News.redraw(); }}""")
    pg.wait_for_timeout(300)
    s = say()
    ok(f'once the task has a thread, Done shows beside Check T3 ({s and s["acts"]})', s and s['acts'] == ['Read', 'Undo', 'Done', 'Check T3'], s)
    ok(f'its tooltip says what it sends, and where ({s and s["done"]})', s and s['done'] == 'Sends “done” to Claude in its T3 thread, Think: ' + beds + ', so it goes on with your answers', s)
    pg.screenshot(path=str(SH / '650-round-done.png'), clip=pg.query_selector('#ldSay').bounding_box())
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(beds)}); News.add(p, 'answers', {{ round: 'Beds, Round 1', n: 2, total: 2 }}, {{ ref: {{ tid: t.id }}, key: 'answers:' + t.id }}); }}")
    pg.wait_for_timeout(300)
    ok(f'its answers come in too: two pages of Quill\'s about the round ({quill()})', sorted(m for m, _ in quill()) == ['answers', 'round'], quill())
    opened(); clear_sends()
    pg.click('#ldSayActs .ld-done'); pg.wait_for_timeout(500)
    sd = sends()
    sent_doc = sd[0] if len(sd) == 1 else None
    ok(f'Done writes one send: a reply of "done" into the task\'s thread, the way an idle thread starts on it ({sd})', sent_doc and sent_doc['kind'] == 't3-send' and sent_doc['action'] == 'reply'
       and sent_doc['mode'] == 'auto' and sent_doc['message'] == 'done' and sent_doc['thread'] == 'cli:t-9', sd)
    o = opened()
    ok(f'and follows its link, while the click counts as yours ({o})', sent_doc and o == ['nullovation-t3:send/' + sent_doc['id']], o)
    tt = toast()
    ok(f'the city says it is telling Claude ({tt})', tt and tt['text'].startswith('Telling Claude you are done.'), tt)
    ok(f'the round\'s page goes, and its answers\' page with it: one Done is enough ({quill()}, {say()})', quill() == [] and say() is None)
    helper_answers(sent_doc, ok=True, thread='cli:t-9', env='env-1234', continued=True)
    tt = toast()
    ok(f'once T3 takes it, its leader says so, with Check T3 ({tt})', tt and tt['text'].startswith('AhmedGarden planner') and 'Told Claude you are done on Think: ' + beds + '.' in tt['text'] and tt['acts'] == ['Check T3'], tt)
    pg.click('#toast .toast-act'); pg.wait_for_timeout(200)
    ok('which opens that thread in T3', opened() == ['t3code://threads/env-1234/cli%3At-9'])
    ok('sending it is not work: the task stays open, its round as it was', js(f"() => {{ const t = getProject('{gp}').todos.find(x => x.text === {json.dumps(beds)}); return !t.done && !!t.round && !t.round.marked; }}"))

    # ---------- the answers' page on the leader card: Read, Done and Check T3 ----------
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(beds)}); News.add(p, 'answers', {{ round: 'Beds, Round 1', n: 2, total: 2 }}, {{ ref: {{ tid: t.id }}, key: 'answers:' + t.id }}); }}")
    pg.wait_for_timeout(300)
    mini()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    card = lambda: js("""() => [...document.querySelectorAll('#pvLeader .lc')].filter(c => c.querySelector('.ld-line[data-moment="answers"]'))
      .map(c => [...c.querySelectorAll('.ld-acts button')].map(x => x.textContent))""")
    ok(f'on the leader card, the answers\' page has Read, Done and Check T3 ({card()})', card() == [['Read', 'Done', 'Check T3']], card())
    pg.screenshot(path=str(SH / '651-answers-done.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    clear_sends()
    pg.click('#pvLeader .lc:has(.ld-line[data-moment="answers"]) .ld-done'); pg.wait_for_timeout(500)
    sd = sends()
    ok(f'Done there sends "done" into the same thread, and the page goes from the card ({sd})', len(sd) == 1 and sd[0]['message'] == 'done' and sd[0]['thread'] == 'cli:t-9' and card() == [] and quill() == [], sd)
    if sd: helper_answers(sd[0], ok=True, thread='cli:t-9', env='env-1234', continued=True)
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    opened()

    # ---------- a thread the watcher sees for the session, with no thread on the task ----------
    add_round(other, 'Paths, Round 1', '0930')
    mini()
    js(S('d1', 'done', 1, entry='t3-code', task=other, project='Garden planner', ask='# Task: ' + other, reply='Sent you a round.'))
    poll()
    w = {'app': 'nullovation-city', 'kind': 't3-watch', 'at': 0, 'running': True, 't3': '0.1.11', 'threads': [
        {'id': 'cli:w-2', 'env': 'env-1234', 'title': 'Plan the paths', 'status': 'idle', 'folder': GARDEN, 'updated': 0, 'last': {'text': 'Sent you a round.'}}]}
    js("(d) => { d.at = Date.now(); d.threads[0].updated = Date.now() - 60000; window.__sub.set('t3/watch.json', { text: JSON.stringify(d), t: Date.now() + (window.__ct++) }); }", w)
    js("() => T3.readWatch()"); pg.wait_for_timeout(500)
    ans = lambda name: js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(name)}); News.add(p, 'answers', {{ round: t.round ? t.round.title : 'R', n: 1, total: 2 }}, {{ ref: {{ tid: t.id }}, key: 'answers:' + t.id }}); }}")
    ans(other)
    js(f"() => {{ News._test.flat(true); MapView.select('{gp}'); }}"); pg.wait_for_timeout(700)
    # since 0.2.13 the round and your answers join Claude's page on their task as one part (Leaders Main Box, Round 3, MG2)
    sc = lambda: js("""() => [...document.querySelectorAll('#bubble .lc-part[data-t="wizard"]')]
      .map(c => ({ text: c.querySelector('.lc-part-text').textContent, acts: [...c.querySelectorAll('button.btn')].map(x => x.textContent).filter(x => x !== 'Undo'), done: (c.querySelector('.ld-done') || {}).title || '' }))""")
    c = sc()
    ok(f'on the status card, the round and its answers are one part of Claude\'s page on their task; with no thread of its own, Done goes into the thread the watcher sees for its session ({c})', len(c) == 1
       and c[0]['acts'] == ['Read', 'Done'] and c[0]['text'].endswith('Attached a wizard round, Paths, Round 1. Your answers are in: 1 of 2.') and 'Plan the paths' in c[0]['done'], c)
    clear_sends()
    pg.click('#bubble .lc-part[data-t="wizard"] .ld-done'); pg.wait_for_timeout(500)
    sd = sends()
    ok(f'which names that thread ({sd})', len(sd) == 1 and sd[0]['thread'] == 'cli:w-2' and sd[0]['message'] == 'done' and sd[0]['mode'] == 'auto', sd)
    if sd: helper_answers(sd[0], ok=True, thread='cli:w-2', env='env-1234', continued=True)
    tt = toast()
    ok(f'named by the thread\'s title as T3 lists it ({tt})', tt and 'Told Claude you are done on Plan the paths.' in tt['text'], tt)

    # ---------- none for a session in a terminal, a ticked task, or with no Claude folder to send through ----------
    js(S('d1', 'done', 1, entry='cli', task=other, project='Garden planner', ask='# Task: ' + other, reply='Sent you a round.'))
    poll()
    ans(other); js("() => Bubble.refresh()"); pg.wait_for_timeout(400)
    c = sc()
    ok(f'a session in a terminal has no conversation in T3: no Done, and no Check T3 ({c})', len(c) == 1 and c[0]['acts'] == ['Read'] and not js("() => !!document.querySelector('#bubble .ld-t3-link, #bubble .ld-t3')"), c)
    js(f"() => {{ MapView.deselect(); News._test.flat(false); }}"); pg.wait_for_timeout(300)
    ans(beds); pg.wait_for_timeout(300)
    face = lambda: (js("() => { const t = [...document.querySelectorAll('#newsList .news-tile')].find(x => x.textContent.includes('Quill')); if (t) t.querySelector('.news-face').click(); }"), pg.wait_for_timeout(400))
    js("() => { T3._why = T3.why; T3.why = () => 'T3 sends go through the Claude folder'; }")
    face()
    s = say()
    ok(f'while the sends cannot go through the Claude folder, no Done, and Check T3 stays ({s and s["acts"]})', s and s['type'] == 'wizard' and s['acts'] == ['Read', 'Check T3'], s)
    js("() => { T3.why = T3._why; News.redraw(); }"); pg.wait_for_timeout(300)
    ok(f'with them back, Done is back ({(say() or {}).get("acts")})', (say() or {}).get('acts') == ['Read', 'Done', 'Check T3'], say())
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(beds)}); window.__cw = ClaudeWork.write; ClaudeWork.write = async () => {{}}; tickTask(p, t); window.changed(p); News.redraw(); }}")
    pg.wait_for_timeout(300)
    js("() => { ClaudeWork.write = window.__cw; }")
    s = say()
    ok(f'a ticked task\'s work is over: its round\'s page goes with the tick, nothing on it waiting on you (Round 4, C1) ({s})', s is None, s)
    mini()

    ok('no console errors', not errors, errors[:3])
    b.close()

# ---------- the send, through the real helper: t3 thread send, with "done" on its input ----------
SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(tempfile.mkdtemp(prefix='nc-t65-', dir=str(DATA)))
try:
    home, local, claude = work / 'home', work / 'local', work / 'Claude'
    t3home = home / '.t3'
    for d in (home / '.claude', local, claude / 't3', t3home / 'bin', t3home / 'userdata'):
        d.mkdir(parents=True, exist_ok=True)
    (t3home / 'userdata' / 'environment-id').write_text('env-1234\n', encoding='utf-8')
    (home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1')
    env.pop('T3CODE_HOME', None)
    LOG = work / 't3-calls.json'
    FAKE_T3 = work / 'fake_t3.py'
    FAKE_T3.write_text(r'''import json, os, sys
log = sys.argv[1]; args = sys.argv[2:]
data = sys.stdin.buffer.read().decode('utf-8') if '-' in args else ''
calls = json.load(open(log)) if os.path.exists(log) else []
calls.append({'args': args, 'stdin': data}); json.dump(calls, open(log, 'w'))
if args[:2] == ['thread', 'send']: print(json.dumps({'threadId': args[2]})); sys.exit(0)
sys.exit(2)
''', encoding='utf-8')
    WRAP = work / 'wrap.py'
    WRAP.write_text(f'import runpy, sys\nsys.argv = [{str(FAKE_T3)!r}, {str(LOG)!r}] + sys.argv[1:]\nrunpy.run_path({str(FAKE_T3)!r}, run_name="__main__")\n', encoding='utf-8')
    (t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{WRAP}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
    a, calls = None, []
    if sent_doc:
        d = {**sent_doc, 'at': int(time.time() * 1000)}
        (claude / 't3' / ('send-' + d['id'] + '.json')).write_text(json.dumps(d), encoding='utf-8')
        subprocess.run([sys.executable, str(SETUP), 'open', 'nullovation-t3:send/' + d['id']], env=env, capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
        f = claude / 't3' / (d['id'] + '.done.json')
        a = json.loads(f.read_text(encoding='utf-8')) if f.exists() else None
        calls = json.loads(LOG.read_text()) if LOG.exists() else []
    ok(f'the helper takes the city\'s Done as a reply: t3 thread send into its thread, "done" on its input, with no key asked for ({a}, {calls})',
       a and a.get('ok') and a.get('thread') == 'cli:t-9' and calls == [{'args': ['thread', 'send', 'cli:t-9', '-', '--json'], 'stdin': 'done'}], (a, calls))
finally:
    shutil.rmtree(work, ignore_errors=True)
