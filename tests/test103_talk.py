"""Talking to a leader with no task (1.0.15, Talk Without a Task, Rounds 1 and 2; since The Leader's Terminal, Round 2,
M2, 15 and M3, 18, the panel's own box, a new talk on a building with nothing going on).

The box, with the building's own T3 agent and effort under it, or why nothing can be sent. Claude gets a Project: and a
Leader: line, then the words, as a new T3 thread titled with the first words. Its conversation is named by the question,
Claude's message as Markdown, cut on the map and whole inside (a task's conversation too, while Claude works), and its x
closes it and settles its thread, with Undo. First the hooks, which name a talk by its question rather than its Project:
line, and the watcher, which reads the whole message."""
import importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, DATA, TEST_CITY, open_settings, close_settings, large, panel, panel_row, until, work_dir

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:300] + ')'))

QUESTION = 'Which beds get the most sun in the afternoon, and should the tomatoes move?'

# ---------- the hooks: a talk is named by its question, not its head ----------
SCRIPT = ROOT / 'src' / 'setup' / 'nullovation-claude-status.py'
work = pathlib.Path(work_dir(prefix='nc-t103-', dir=str(DATA)))
folder = work / 'Claude'
env = dict(os.environ, HOME=str(work), USERPROFILE=str(work), PYTHONUTF8='1', T3CODE_THREAD_ID='mcp:talk-1')
env.pop('CLAUDE_CODE_ENTRYPOINT', None)
talk_prompt = 'Project: Garden planner\nLeader: Ahmed, Mine Supervisor\n\n' + QUESTION
subprocess.run([sys.executable, str(SCRIPT), 'hook', 'working', str(folder)], env=env, capture_output=True, timeout=60,
               input=json.dumps({'session_id': 's-talk', 'cwd': 'C:\\Users\\me\\garden', 'hook_event_name': 'UserPromptSubmit', 'prompt': talk_prompt}).encode('utf-8'))
d = json.loads((folder / 's-talk.json').read_text(encoding='utf-8'))
ok('a talk\'s session: its ask is the question, past its Project: and Leader: lines', d.get('ask') == QUESTION, d.get('ask'))
ok('its Project: line still names the building, it has no task, and it names its T3 thread', d.get('project') == 'Garden planner' and 'task' not in d and d.get('thread') == 'mcp:talk-1', d)
subprocess.run([sys.executable, str(SCRIPT), 'hook', 'working', str(folder)], env=env, capture_output=True, timeout=60,
               input=json.dumps({'session_id': 's-copy', 'cwd': 'C:\\Users\\me\\garden', 'hook_event_name': 'UserPromptSubmit', 'prompt': '# Task: Draw the beds\nProject: Garden planner\n\nThe beds.'}).encode('utf-8'))
d = json.loads((folder / 's-copy.json').read_text(encoding='utf-8'))
ok('a city copy is read as before: its ask its first line, its task its title', d.get('ask') == '# Task: Draw the beds' and d.get('task') == 'Draw the beds', d)
shutil.rmtree(work, ignore_errors=True)

# ---------- the watcher: the whole message, read on past T3's 20,000 characters a read ----------
spec = importlib.util.spec_from_file_location('t3links', str(ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
LONG = ''.join('Line %d of a long answer. ' % i for i in range(2400))      # about 60 KB
class FakeMcp:
    def __init__(self): self.calls = []
    def tool(self, name, args):
        self.calls.append(args)
        off = args.get('textOffset', 0) if 'itemId' in args else 0
        n = args['maxCharsPerItem']
        piece = LONG[off:off + n]
        return {'items': [{'type': 'assistant_message', 'itemId': 'it-1', 'text': piece, 'textTruncated': off + n < len(LONG), 'nextTextOffset': off + n, 'updatedAt': '2026-12-25T00:00:00Z'}],
                'thread': {'pendingRequestCount': 0}}
w = object.__new__(mod.Watcher)
w.mcp, w.last, w.pending = FakeMcp(), {}, {}
last, pending = w.latest({'threadId': 'cli:long', 'updatedAt': 'x', 'itemCount': 9, 'status': 'completed'})
ok('a read asks T3 for its most, 20,000 characters a message', w.mcp.calls[0]['maxCharsPerItem'] == 20000, w.mcp.calls[0])
ok('it reads on by the message\'s itemId from where it stopped, to the whole message, up to 60,000 characters', last['text'] == LONG[:60000] and w.mcp.calls[1].get('itemId') == 'it-1' and w.mcp.calls[1].get('textOffset') == 20000, (len(last['text']), w.mcp.calls[1:3]))
ok('past 60,000 it says more is in T3', last['more'] is (len(LONG) > 60000), last['more'])
LONG = 'A short answer.'
w2 = object.__new__(mod.Watcher); w2.mcp, w2.last, w2.pending = FakeMcp(), {}, {}
last2, _ = w2.latest({'threadId': 'cli:short', 'updatedAt': 'y', 'itemCount': 3, 'status': 'completed'})
ok('a short message is one read', last2['text'] == 'A short answer.' and last2['more'] is False and len(w2.mcp.calls) == 1, (last2, w2.mcp.calls))

# ---------- the city ----------
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
GARDEN = 'C:\\Users\\me\\garden'
ANSWER = """The **south bed** gets the most sun after noon: about 5 hours, from the shadow lines on the plan.

1. The south bed, about 5 hours.
2. The herb strip, about 4 hours.
3. The tomato bed, about 2 hours, since the shed shades it from 3 o'clock.

So yes: move the tomatoes to the south bed, and put the lettuce where they were; lettuce likes the shade after 3. The beds' sizes match, 4 by 6, so nothing else has to change.

If you want, I can add a task for the move."""
WORKING = """Reading the plan for the shed's shadow first.

1. The shed is on the west side.
2. Its roof is 2.4 m high, so its shadow reaches the tomato bed by 3 o'clock."""
TASK_MSG = """The grid is drawn: **4 by 6** beds, 60 cm paths.

Next I am lining the beds up with the water tap, so every bed is within the hose's reach. Two things on the way:

1. The north bed was 20 cm too long for the fence.
2. The compost bin sits on a path; it moves to the corner."""
def S(session, state, mins=0, **kw):
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t103')) { sessionStorage.setItem('nc-t103', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    ctx.add_init_script(OPENED)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof Chat !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        js(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    js("() => { News._test.forget(); News._test.whole(true); News._test.typeMs(0); }")
    ok('cutWord cuts at a word, with an ellipsis', js("() => [cutWord('one two three four', 12), cutWord('short', 12), cutWord('abcdefghijklmnopqrstuvwxyz', 10)]") == ['one two…', 'short', 'abcdefghi…'])
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    other = js("() => DB.projects.find(p => p.name !== 'Garden planner').id")
    js(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Ahmed Saleh', role: 'Mine Supervisor', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id; persistNow(); }}""")
    box = lambda: js("""() => { const c = document.querySelector('#pvLeader'), T = q => (c.querySelector(q) || {}).textContent || '', t = c.querySelector('#chText-mid'); if (!t) return null;
      return { shown: !c.querySelector('.ch-box').hidden, head: T('.ch-newhead'), place: t.placeholder, off: t.disabled, why: T('.ch-why-not'), agent: T('#chAgent-mid'), words: t.value, focus: document.activeElement && document.activeElement.id }; }""")
    sends = lambda: js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/send-')).map(k => window.__subjson(k))")

    # ---------- before the Claude folder: no writing, and why ----------
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    t = box()
    ok('a building with nothing going on: its leader, and a box said to be a new talk, with no task (M3, 18)', t and t['shown'] and t['head'] == 'New talka conversation of its own, with no task' and t['place'] == 'Ask Ahmed something new' and panel(pg)['quiet'], t)
    ok('with no Claude folder nothing can be written, and it says why under it', t and t['off'] and 'Claude folder' in t['why'], t)
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)

    # ---------- a building with no folder link, and one with no leader ----------
    js(f"() => FullView.open('{other}')"); pg.wait_for_timeout(700)
    t = box()
    ok(f'a building with no leader talks through whoever speaks for it ({t and t["place"]})', t and t['place'] == 'Ask Proxima something new' and panel(pg)['name'] == 'Proxima Pace', t)
    ok('with no folder link it cannot, saying T3 needs one', t and t['off'] and 'building’s folder' in t['why'], t)
    js("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- the box ----------
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    t = box()
    ok('with the Claude folder and a folder link he can write', t and not t['off'] and t['why'] == '', t)
    ok('the building\'s own agent and effort under it', t and t['agent'].startswith('T3 agent:') and "T3's default" in t['agent'], t)
    pg.screenshot(path=str(SH / '1030-talk-box.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    pg.click('#chAgent-mid'); pg.wait_for_timeout(200)
    models = js("() => [...document.querySelectorAll('#pvLeader .oc-agents [data-agent]')].map(x => x.dataset.agent)")
    ok(f'its arrow opens the models and efforts, as Open in Claude has them ({len(models)} models)', len(models) >= 2 and js("() => !!document.querySelector('#pvLeader .oc-efforts')"), models)
    pick = models[1]
    pg.click(f'#pvLeader [data-agent="{pick}"]'); pg.wait_for_timeout(200)
    ok('a model picked is the building\'s pick, Open in Claude\'s too, and the list stays open on it', js(f"() => T3.agentOf(getProject('{gp}')).id") == pick
       and js("() => document.activeElement && document.activeElement.dataset.agent") == pick and js("() => !!document.querySelector('#pvLeader .oc-agents')"))
    eff = js("() => { const b = [...document.querySelectorAll('#pvLeader [data-effort]')].find(x => !x.classList.contains('on')); b.click(); return b.dataset.effort; }")
    pg.wait_for_timeout(200)
    ok('an effort picked closes the list, the focus on its line', js(f"() => T3.effortOf(getProject('{gp}')).id") == eff and not js("() => !!document.querySelector('#pvLeader .oc-agents')")
       and js("() => document.activeElement && document.activeElement.id") == 'chAgent-mid')
    pg.click('#chAgent-mid'); pg.wait_for_timeout(150)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc closes the list first, the building still open', not js("() => !!document.querySelector('#pvLeader .oc-agents')") and js("() => FullView.live()"))
    pg.focus('#chText-mid'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok('Enter with nothing typed sends nothing', not sends() and box()['focus'] == 'chText-mid')
    pg.fill('#chText-mid', QUESTION)
    js("() => FullView.render()"); pg.wait_for_timeout(300)
    ok('what is typed stays when the building is drawn again', box()['words'] == QUESTION)
    pg.focus('#chText-mid')

    # ---------- Send ----------
    js("() => window.__opened.splice(0)")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    doc = (sends() or [{}])[0]
    sid = doc.get('id', '')
    head = 'Project: Garden planner\nLeader: Ahmed Saleh, Mine Supervisor\n\n'
    ok('Enter writes one send: a Project: and a Leader: line, then the question, and no line asking for an update', len(sends()) == 1 and doc.get('message') == head + QUESTION, doc.get('message'))
    ok(f'titled with the first words, cut at a word ({doc.get("title")})', doc.get('title') == js(f"() => cutWord({json.dumps(QUESTION)}, 60)") and doc.get('title', '').endswith('…') and ' ' in doc.get('title', ''), doc.get('title'))
    ok('in the building\'s folder, on its agent and effort, with no task and no thread', doc.get('folder') == GARDEN and doc.get('effort') == eff and doc.get('model') and 'thread' not in doc, doc)
    ok('its link is followed', js("() => window.__opened") == ['nullovation-t3:send/' + sid])
    v = panel(pg)
    ok('it is a conversation at once, named by the question, his words in it, the box empty with the focus still in it', [(r['name'], r['state'], r['on']) for r in v['rows']] == [('“' + QUESTION + '”', 'On its way', True)] and v['mine'] == [QUESTION] and box()['words'] == '' and box()['focus'] == 'chText-mid', v)
    pg.keyboard.type('And the herbs?'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    ok('he can write on while T3 starts it; Send waits for that', len(sends()) == 1 and box()['words'] == 'And the herbs?' and js("() => document.querySelector('#chSend-mid').disabled"), box())
    js(f"() => window.__sub.set('t3/{sid}.done.json', {{ text: JSON.stringify({{ app: 'nullovation-city', id: '{sid}', ok: true, thread: 'mcp:talk-1', env: 'env-1', project: 'Garden planner', effort: '{eff}' }}), t: Date.now() }})")
    until(pg, lambda: js("() => !!T3.talkOf('mcp:talk-1')"), 5000)
    tk = js("() => T3.talkOf('mcp:talk-1')")
    ok('once T3 answers, its thread is kept with the question, in this browser', tk and tk['ask'] == QUESTION and tk['env'] == 'env-1' and 'mcp:talk-1' in js("() => localStorage.getItem('nullovation-city:t3Talks') || ''"), tk)
    ok('and no toast says it: its words have T3\'s tick', not js("() => document.querySelector('#toast').classList.contains('show')") and js("() => !!document.querySelector('#pvLeader .ch-row.mine .ch-mark.one')"))

    ok('what he types while T3 starts it goes on in that conversation', box()['words'] == 'And the herbs?' and box()['focus'] == 'chText-mid', box())
    pg.fill('#chText-mid', '')

    # ---------- while Claude works on it ----------
    def watch(threads):
        js("(ts) => { const now = Date.now(); window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', at: now, running: true, t3: '0.1.17', threads: ts.map(x => ({ ...x, updated: now, last: { ...x.last, at: now } })) }), t: now + (window.__ct++) }); }", threads)
        js("() => T3.readWatch()"); pg.wait_for_timeout(400)
    poll = lambda: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(800))
    TALK = {'id': 'mcp:talk-1', 'env': 'env-1', 'title': doc.get('title'), 'folder': GARDEN}
    watch([{**TALK, 'status': 'running', 'last': {'text': WORKING, 'more': False}}])
    js(S('tk1', 'working', 1, entry='t3-code', thread='mcp:talk-1', project='Garden planner', ask=QUESTION, thought='The shed is on the west side.'))
    poll()
    v = panel(pg)
    ok('Claude at work on it: the same row, its question whole, and Claude\'s thought as if it types', [(r['name'], r['on']) for r in v['rows']] == [('“' + QUESTION + '”', True)] and v['rows'][0]['state'].startswith('Working') and v['title'] == '“' + QUESTION + '”' and v['typing'] == 'The shed is on the west side.', v)
    ok('Claude\'s latest message as Markdown, its list a list', js("() => document.querySelectorAll('#pvLeader .ch-row.theirs .ch-text li').length") == 2, v)
    tips = js("() => [...document.querySelectorAll('#newsWork [title]')].map(x => x.title)")
    ok('the leaders at work in News name it by its question, cut at a word', any('working on “Which beds get the most sun in the afternoon…”' in x for x in tips), tips)

    # ---------- the answer ----------
    watch([{**TALK, 'status': 'completed', 'last': {'text': ANSWER, 'more': False}}])
    js(S('tk1', 'done', 0, entry='t3-code', thread='mcp:talk-1', project='Garden planner', ask=QUESTION, reply=ANSWER[:300]))
    poll()
    v = panel(pg)
    ok('once done its row and head say it answered you', v['rows'][0]['state'] == 'Answered you' and v['line'].startswith('Answered you'), v)
    md = js("() => { const r = [...document.querySelectorAll('#pvLeader .ch-row.theirs .ch-text')].pop(); return [r.querySelectorAll('li').length, r.querySelectorAll('strong').length, r.textContent.includes('add a task for the move'), r.textContent.includes('**')]; }")
    ok('Claude\'s answer whole, as Markdown, its list and bold kept, with no Read to press', md == [3, 1, True, False], md)
    ok('no Make it a task (Round 2, row 9)', 'Make it a task' not in js("() => document.querySelector('#pvLeader').textContent"))
    pg.screenshot(path=str(SH / '1031-talk-answer.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    js("() => FullView.close()"); pg.wait_for_timeout(400)

    # ---------- the status card, and the bubble ----------
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    c = js("""() => { const c = document.querySelector('#bubble .lc'), t = c.querySelector('.ch-cut .ch-text'); return { name: (c.querySelector('.lc-tline') || {}).textContent, lis: t.querySelectorAll('li').length, cut: t.scrollHeight > t.clientHeight + 4 && !!c.querySelector('.ch-cut.more'), noted: (c.querySelector('.ld-noted') || {}).title }; }""")
    ok('the status card names it by its question and shows the answer cut to a few lines, as Markdown', c['name'] == '“' + QUESTION + '”' and c['lis'] == 3 and c['cut'], c)
    ok('its Noted says it settles its T3 thread', c['noted'] == 'Noted: it goes, and its T3 thread settles', c)
    pg.screenshot(path=str(SH / '1033-talk-card.png'), clip=pg.query_selector('#bubble').bounding_box())
    pg.click('#bubble .ch-cut'); k = large(pg)
    ok('a click on it opens the talk large', k == 't:mcp:talk-1', k)
    js("() => MapView.deselect()"); pg.wait_for_timeout(300)
    js("() => { const t = [...document.querySelectorAll('#newsList .news-tile')].find(x => x.textContent.includes('Ahmed')); if (t) t.querySelector('.news-face').click(); }")
    pg.wait_for_timeout(400)
    bub = js("() => { const b = document.querySelector('#ldSay'); if (!b || b.hidden) return null; return { says: document.querySelector('#ldSayText').textContent, bold: (b.querySelector('.ld-ask-q') || {}).textContent, lis: b.querySelectorAll('.ch-cut li').length }; }")
    ok('the bubble from its face in News says Claude answered your question, given whole and bold, over the same message', bub and bub['says'].startswith('Claude answered your question, “' + QUESTION + '”.') and bub['bold'] == '“' + QUESTION + '”' and bub['lis'] == 3, bub)
    js("() => { const c = document.querySelector('#ldSayMin'); if (c && !document.querySelector('#ldSay').hidden) c.click(); }"); pg.wait_for_timeout(200)

    # ---------- a task's conversation shows Claude's message from T3 while it works (his note on Round 1, C1) ----------
    beds = js(f"() => getProject('{gp}').todos.find(t => !t.done).text")
    watch([{**TALK, 'status': 'completed', 'last': {'text': ANSWER, 'more': False}},
           {'id': 'mcp:task-1', 'env': 'env-1', 'title': beds, 'status': 'running', 'folder': GARDEN, 'last': {'text': TASK_MSG, 'more': False}}])
    js(S('tw1', 'working', 0, entry='t3-code', thread='mcp:task-1', project='Garden planner', task=beds, ask=beds))
    poll()
    js(f"() => {{ News._test.whole(false); FullView.open('{gp}'); }}"); pg.wait_for_timeout(600)
    picked = panel_row(pg, beds); v = panel(pg)
    tw = js("() => [...document.querySelectorAll('#pvLeader .ch-row.theirs .ch-text')].map(x => [x.querySelectorAll('li').length, x.textContent.includes('The grid is drawn')])")
    ok('a task\'s conversation, while Claude works, shows Claude\'s latest message too, as Markdown', picked and v['title'] == beds and v['line'].startswith('Working') and [2, True] in tw, (v, tw))
    ok('the two under their groups, the talk\'s row with its own x', [(r['name'], r['state'].split(',')[0]) for r in v['rows']] == [(beds, 'Working'), ('“' + QUESTION + '”', 'Answered you')], v['rows'])
    pg.screenshot(path=str(SH / '1034-talk-task.png'), clip=pg.query_selector('#pvLeader').bounding_box())

    # ---------- closing a talk: the x on its row settles its thread, with Undo ----------
    org = lambda: js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).map(k => window.__subjson(k))")
    clear_org = lambda: js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).forEach(k => window.__sub.delete(k))")
    X = '#pvLeader .ch-x[data-x="t:mcp:%s"]'
    xt = js("s => document.querySelector(s).title", X % 'talk-1')
    ok(f'its x says it closes it ({xt})', xt == 'Close it: it goes, and its T3 conversation settles', xt)
    clear_org()
    js("s => document.querySelector(s).click()", X % 'talk-1'); pg.wait_for_timeout(500)
    o = org()
    ok('pressed, T3 is asked to settle its thread, and its row goes', len(o) == 1 and o[0]['settle'] == ['mcp:talk-1'] and o[0]['unsettle'] == [] and [r['name'] for r in panel(pg)['rows']] == [beds], (o, panel(pg)['rows']))
    toast = js("() => document.querySelector('#toast').textContent")
    ok(f'its leader says it closed it, with Undo ({toast[:100]})', 'Closed the talk “Which beds get the most sun' in toast and 'Its T3 thread settles once Claude’s turn ends.' in toast and 'Undo' in toast, toast)
    clear_org()
    js("() => [...document.querySelectorAll('#toast .toast-act')].find(x => x.textContent === 'Undo').click()"); pg.wait_for_timeout(500)
    o = org()
    ok('Undo brings the row back and makes the thread active again', len(o) == 1 and o[0]['unsettle'] == ['mcp:talk-1'] and '“' + QUESTION + '”' in [r['name'] for r in panel(pg)['rows']], o)
    clear_org()
    xt = js("s => document.querySelector(s).title", X % 'task-1')
    js("s => document.querySelector(s).click()", X % 'task-1'); pg.wait_for_timeout(400)
    ok(f'a task\'s conversation at work can be taken away too, and that settles nothing ({xt})', xt == 'Take it away, until something new happens in it' and org() == [] and beds not in [r['name'] for r in panel(pg)['rows']], (xt, org()))

    # ---------- T3 closed: the words wait where they were written ----------
    js("() => { [...window.__sub.keys()].filter(k => k.startsWith('t3/send-')).forEach(k => window.__sub.delete(k)); window.__opened.splice(0); }")
    pg.click('#chNew-mid'); pg.wait_for_timeout(150)
    pg.fill('#chText-mid', 'Is the hose long enough?')
    pg.click('#chSend-mid'); pg.wait_for_timeout(400)
    sid2 = js("() => (window.__opened[0] || '').split('/').pop()")
    js(f"() => window.__sub.set('t3/{sid2}.done.json', {{ text: JSON.stringify({{ app: 'nullovation-city', id: '{sid2}', ok: false, down: true, error: 'T3 Code is not running.' }}), t: Date.now() }})")
    until(pg, "() => !!document.querySelector('#pvLeader .ch-bad')", 5000)
    v = panel(pg)
    ok('a talk T3 could not take waits in its own conversation, with why and Send it, never lost (M3, 20)', js("() => document.querySelector('#pvLeader .ch-bad').textContent") == 'Not sent: T3 was closed.Send it' and v['mine'] == ['Is the hose long enough?']
       and next((r['state'] for r in v['rows'] if r['on']), '') == 'Not sent' and not js("() => !!localStorage.getItem('nullovation-city:t3Held')"), v)

    # ---------- with Open in Claude set to Claude only, T3 stays out of the city ----------
    js(f"() => {{ T3.setTiles('claude'); FullView.open('{gp}'); FullView.render(); }}"); pg.wait_for_timeout(400)
    ok('Claude only: no box to write in', not box()['shown'], box())
    js(f"() => {{ T3.setTiles('both'); FullView.render(); }}"); pg.wait_for_timeout(400)
    ok('both again: it is back', box()['shown'], box())

    ok('no console errors', not errors, errors[:3])
    b.close()
