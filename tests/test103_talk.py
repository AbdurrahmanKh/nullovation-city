"""Talking to a leader with no task (1.0.15, Talk Without a Task, Rounds 1 and 2).

Talk to <leader> under the leader card inside a building opens a box: a field, Send, and the building's own T3 agent
and effort. Claude gets a Project: and a Leader: line, then the words, as a new T3 thread titled with the first words.
Its conversation says "your question", shows Claude's message in four lines with Read, as Markdown, on every card (a
task's conversation too, while Claude works), and its x closes it and settles its thread, with Undo. First the hooks,
which name a talk by its question rather than its Project: line, and the watcher, which reads the whole message."""
import importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, DATA, TEST_CITY, open_settings, close_settings, until, work_dir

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
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof Talk !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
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
    talk = lambda: js("""() => { const t = document.querySelector('#pvTalk'); if (!t) return null; const r = t.getBoundingClientRect(), c = document.querySelector('#pvLeader').getBoundingClientRect();
      return { open: t.classList.contains('open'), btn: (t.querySelector('#pvTalkBtn') || {}).textContent || '', off: !!t.querySelector('#pvTalkBtn.off'),
        why: (t.querySelector('.pv-talk-why') || {}).textContent || '', under: r.top >= c.bottom - 1 && r.top - c.bottom < 20, focus: document.activeElement && document.activeElement.id,
        agent: (t.querySelector('#pvTalkAgent') || {}).textContent || '', note: (t.querySelector('.pv-talk-note') || {}).textContent || '', place: (t.querySelector('#pvTalkIn') || {}).placeholder || '' }; }""")

    # ---------- before the Claude folder: greyed, saying why ----------
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    t = talk()
    ok(f'Talk to Ahmed sits right under the leader card inside the building ({t and t["btn"]})', t and t['btn'] == 'Talk to Ahmed' and t['under'] and not t['open'], t)
    ok('with no Claude folder it is greyed out', t and t['off'], t)
    js("() => { const b = document.querySelector('#pvTalkBtn'); b.focus(); b.click(); }"); pg.wait_for_timeout(200)
    t = talk()
    ok('a click says why under it, and opens nothing', t and not t['open'] and 'Claude folder' in t['why'] and t['focus'] == 'pvTalkBtn', t)
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)

    # ---------- a building with no folder link, and one with no leader ----------
    js(f"() => FullView.open('{other}')"); pg.wait_for_timeout(700)
    t = talk()
    ok(f'a building with no leader talks through whoever speaks for it ({t and t["btn"]})', t and t['btn'].startswith('Talk to ') and 'Ahmed' not in t['btn'], t)
    js("() => document.querySelector('#pvTalkBtn').click()"); pg.wait_for_timeout(200)
    t = talk()
    ok('with no folder link it is greyed out, saying T3 needs one', t and t['off'] and not t['open'] and "building's folder" in t['why'], t)
    js("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- the box ----------
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    t = talk()
    ok('with the Claude folder and a folder link it is on', t and not t['off'], t)
    pg.click('#pvTalkBtn'); pg.wait_for_timeout(200)
    t = talk()
    ok('a click opens the box in place, the focus in its field', t and t['open'] and t['focus'] == 'pvTalkIn' and t['place'] == 'Ask Ahmed something', t)
    ok('the building\'s own agent and effort under it, and the folder it starts in', t and t['agent'].startswith('T3 agent:') and "T3's default" in t['agent'] and 'garden' in t['note'], t)
    pg.screenshot(path=str(SH / '1030-talk-box.png'), clip=pg.query_selector('#pvTalk').bounding_box())
    pg.click('#pvTalkAgent'); pg.wait_for_timeout(200)
    models = js("() => [...document.querySelectorAll('#pvTalk .oc-agents [data-agent]')].map(x => x.dataset.agent)")
    ok(f'its arrow opens the models and efforts, as Open in Claude has them ({len(models)} models)', len(models) >= 2 and js("() => !!document.querySelector('#pvTalk .oc-efforts')"), models)
    pick = models[1]
    js(f"() => document.querySelector('#pvTalk [data-agent=\"{pick}\"]').click()"); pg.wait_for_timeout(200)
    ok('a model picked is the building\'s pick, Open in Claude\'s too, and the list stays open on it', js(f"() => T3.agentOf(getProject('{gp}')).id") == pick
       and js("() => document.activeElement && document.activeElement.dataset.agent") == pick and js("() => !!document.querySelector('#pvTalk .oc-agents')"))
    eff = js("() => { const b = [...document.querySelectorAll('#pvTalk [data-effort]')].find(x => !x.classList.contains('on')); b.click(); return b.dataset.effort; }")
    pg.wait_for_timeout(200)
    ok('an effort picked closes the list, the focus on its line', js(f"() => T3.effortOf(getProject('{gp}')).id") == eff and not js("() => !!document.querySelector('#pvTalk .oc-agents')")
       and js("() => document.activeElement && document.activeElement.id") == 'pvTalkAgent')
    pg.click('#pvTalkAgent'); pg.wait_for_timeout(150)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc closes the list first', not js("() => !!document.querySelector('#pvTalk .oc-agents')") and (talk() or {}).get('open'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    t = talk()
    ok('then the box, the focus back on Talk, and the building stays open', t and not t['open'] and t['focus'] == 'pvTalkBtn' and js("() => FullView.live()"), t)
    pg.click('#pvTalkBtn'); pg.wait_for_timeout(150)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok('Enter with nothing typed sends nothing', not js("() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))") and js("() => document.activeElement.id") == 'pvTalkIn')
    pg.fill('#pvTalkIn', QUESTION)
    js(f"() => FullView.render ? FullView.render() : FullView.open('{gp}')"); pg.wait_for_timeout(300)
    ok('what is typed stays when the building is drawn again', js("() => (document.querySelector('#pvTalkIn') || {}).value") == QUESTION)
    pg.focus('#pvTalkIn')

    # ---------- Send ----------
    js("() => window.__opened.splice(0)")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    key = js("() => [...window.__sub.keys()].find(k => k.startsWith('t3/send-'))")
    doc = js(f"() => window.__subjson('{key}')") if key else {}
    sid = doc.get('id', '')
    head = 'Project: Garden planner\nLeader: Ahmed Saleh, Mine Supervisor\n\n'
    ok('Enter writes one send: a Project: and a Leader: line, then the question, and no line asking for an update', doc.get('message') == head + QUESTION, doc.get('message'))
    ok(f'titled with the first words, cut at a word ({doc.get("title")})', doc.get('title') == js(f"() => cutWord({json.dumps(QUESTION)}, 60)") and doc.get('title', '').endswith('…') and ' ' in doc.get('title', ''), doc.get('title'))
    ok('in the building\'s folder, on its agent and effort, with no task and no thread', doc.get('folder') == GARDEN and doc.get('effort') == eff and doc.get('model') and 'thread' not in doc, doc)
    ok('its link is followed', js("() => window.__opened") == ['nullovation-t3:send/' + sid])
    t = talk()
    ok('the box closes and empties, the focus back on Talk', t and not t['open'] and t['focus'] == 'pvTalkBtn', t)
    pg.click('#pvTalkBtn'); pg.wait_for_timeout(150)
    ok('opened again, its field is empty', js("() => document.querySelector('#pvTalkIn').value") == '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    js(f"() => window.__sub.set('t3/{sid}.done.json', {{ text: JSON.stringify({{ app: 'nullovation-city', id: '{sid}', ok: true, thread: 'mcp:talk-1', env: 'env-1', project: 'Garden planner' }}), t: Date.now() }})")
    until(pg, lambda: js("() => !!T3.talkOf('mcp:talk-1')"), 5000)
    tk = js("() => T3.talkOf('mcp:talk-1')")
    ok('once T3 answers, its thread is kept with the question, in this browser', tk and tk['ask'] == QUESTION and tk['env'] == 'env-1' and 'mcp:talk-1' in js("() => localStorage.getItem('nullovation-city:t3Talks') || ''"), tk)
    toast = js("() => document.querySelector('#toast').textContent")
    ok(f'its leader says it was sent, with Check T3 ({toast[:90]})', toast.startswith('Ahmed Saleh') and 'Sent your question to Claude: “Which beds' in toast and 'Check T3' in toast, toast)

    # ---------- while Claude works on it ----------
    def watch(threads):
        js("(ts) => { const now = Date.now(); window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', at: now, running: true, t3: '0.1.17', threads: ts.map(x => ({ ...x, updated: now - (x.ago || 0) * 60000 })) }), t: now + (window.__ct++) }); }", threads)
        js("() => T3.readWatch()"); pg.wait_for_timeout(400)
    poll = lambda: (js("() => ClaudeWork.pollNow ? ClaudeWork.pollNow() : ClaudeWork.poll()"), pg.wait_for_timeout(800))
    watch([{'id': 'mcp:talk-1', 'env': 'env-1', 'title': doc.get('title'), 'status': 'running', 'folder': GARDEN, 'last': {'text': WORKING, 'more': False, 'at': 0}}])
    js(S('tk1', 'working', 1, entry='t3-code', thread='mcp:talk-1', project='Garden planner', ask=QUESTION, thought='The shed is on the west side.'))
    poll()
    js("() => News._test.flat(true)"); js("() => Leaders.redrawCard()"); pg.wait_for_timeout(300)
    line = lambda sel, moment: js(f"""() => {{ const l = [...document.querySelectorAll('{sel} .ld-line')].find(x => x.dataset.moment === '{moment}' && x.textContent.includes('your question'));
      if (!l) return null; const last = l.querySelector('.lc-last');
      return {{ says: l.querySelector('.ld-says').textContent, bold: (l.querySelector('.ld-ask-q') || {{}}).textContent || '', head: last ? last.querySelector('.lc-last-h').textContent : '',
        lis: last ? last.querySelectorAll('.lc-last-body li').length : 0, strong: last ? last.querySelectorAll('.lc-last-body strong').length : 0, read: !!(last && last.querySelector('.lc-last-read')),
        t3: !!(last && last.querySelector('.lc-last-foot .ld-t3-link')), quote: !!l.querySelector('.lc-quote'), reply: !!l.querySelector('.ld-reply') }}; }}""")
    v = line('#pvLeader', 'working')
    ok(f'the leader card says Claude is thinking about your question, given whole and bold ({v and v["says"][:80]})',
       v and v['says'].startswith('Claude is thinking about your question, “' + QUESTION + '”. Started') and v['bold'] == '“' + QUESTION + '”', v)
    ok('Claude\'s latest message from T3 under it, read as Markdown (its list a list), with Check T3 at its foot', v and v['head'] == 'Claude’s latest message' and v['lis'] == 2 and v['t3'], v)
    ok('and the reply box, as on any conversation the watcher sees', v and v['reply'], v)
    tips = js("() => [...document.querySelectorAll('#newsWork [title]')].map(x => x.title)")
    ok('the leaders at work in News name it by its question, cut at a word', any('working on “Which beds get the most sun in the afternoon…”' in x for x in tips), tips)

    # ---------- the answer ----------
    watch([{'id': 'mcp:talk-1', 'env': 'env-1', 'title': doc.get('title'), 'status': 'completed', 'folder': GARDEN, 'last': {'text': ANSWER, 'more': False, 'at': 0}}])
    js(S('tk1', 'done', 0, entry='t3-code', thread='mcp:talk-1', project='Garden planner', ask=QUESTION, reply=ANSWER[:300]))
    poll()
    js("() => Leaders.redrawCard()"); pg.wait_for_timeout(300)
    v = line('#pvLeader', 'finished')
    ok(f'once done: Claude answered your question ({v and v["says"][:70]})', v and v['says'].startswith('Claude answered your question, “' + QUESTION + '”.'), v)
    ok('Claude\'s answer in four lines as Markdown, its list and bold kept, with Read and Check T3', v and v['head'] == 'Claude’s answer' and v['lis'] == 3 and v['strong'] >= 1 and v['read'] and v['t3'], v)
    ok('no Make it a task (Round 2, row 9)', 'Make it a task' not in js("() => document.querySelector('#pvLeader').textContent"))
    pg.screenshot(path=str(SH / '1031-talk-answer.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    js("() => { const l = [...document.querySelectorAll('#pvLeader .ld-line')].find(x => x.dataset.moment === 'finished' && x.textContent.includes('your question')); l.querySelector('.lc-last-read').click(); }")
    pg.wait_for_timeout(300)
    rd = js("() => { const m = document.querySelector('.modal.panel'); return m && { title: m.querySelector('.fv-title').textContent, lis: m.querySelectorAll('.lc-read li').length, text: m.querySelector('.lc-read').textContent }; }")
    ok('Read opens the whole answer as Markdown', rd and rd['title'] == 'Claude’s answer' and rd['lis'] == 3 and 'add a task for the move' in rd['text'] and '**' not in rd['text'], rd)
    pg.screenshot(path=str(SH / '1032-talk-read.png'), clip=pg.query_selector('.modal.panel').bounding_box())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    js("() => FullView.close()"); pg.wait_for_timeout(400)

    # ---------- the status card, and the bubble ----------
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    v = line('#bubble', 'finished')
    ok('the status card shows it in four lines and Read too, as Markdown, in place of a quote of 160 characters', v and v['head'] == 'Claude’s answer' and v['lis'] == 3 and v['read'] and not v['quote'], v)
    pg.screenshot(path=str(SH / '1033-talk-card.png'), clip=pg.query_selector('#bubble').bounding_box())
    js("() => { MapView.deselect(); News._test.flat(false); }"); pg.wait_for_timeout(300)
    js("() => { const t = [...document.querySelectorAll('#newsList .news-tile')].find(x => x.textContent.includes('Ahmed')); if (t) t.querySelector('.news-face').click(); }")
    pg.wait_for_timeout(400)
    for _ in range(6):
        if 'your question' in js("() => (document.querySelector('#ldSayText') || {}).textContent || ''"): break
        js("() => { const b = document.querySelector('#ldSayNext'); if (b && !b.disabled) b.click(); }"); pg.wait_for_timeout(250)
    bub = js("() => { const b = document.querySelector('#ldSay'); if (!b || b.hidden) return null; const l = b.querySelector('.lc-last'); return { says: document.querySelector('#ldSayText').textContent, head: l && l.querySelector('.lc-last-h').textContent, read: !!(l && l.querySelector('.lc-last-read')) }; }")
    ok('the bubble from its face in News the same', bub and bub['says'].startswith('Claude answered your question') and bub['head'] == 'Claude’s answer' and bub['read'], bub)
    js("() => { const c = document.querySelector('#ldSayMin'); if (c && !document.querySelector('#ldSay').hidden) c.click(); }"); pg.wait_for_timeout(200)

    # ---------- a task's conversation shows Claude's message from T3 while it works (his note on Round 1, C1) ----------
    beds = js(f"() => getProject('{gp}').todos.find(t => !t.done).text")
    watch([{'id': 'mcp:talk-1', 'env': 'env-1', 'title': doc.get('title'), 'status': 'completed', 'folder': GARDEN, 'last': {'text': ANSWER, 'more': False, 'at': 0}},
           {'id': 'mcp:task-1', 'env': 'env-1', 'title': beds, 'status': 'running', 'folder': GARDEN, 'last': {'text': TASK_MSG, 'more': False, 'at': 0}}])
    js(S('tw1', 'working', 0, entry='t3-code', thread='mcp:task-1', project='Garden planner', task=beds, ask=beds))
    poll()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(600)
    js("() => { News._test.flat(true); Leaders.redrawCard(); }"); pg.wait_for_timeout(300)
    tw = js("""() => { const l = [...document.querySelectorAll('#pvLeader .ld-line')].find(x => x.dataset.moment === 'working' && !x.textContent.includes('your question'));
      if (!l) return null; const last = l.querySelector('.lc-last');
      return { says: l.querySelector('.ld-says').textContent, head: last && last.querySelector('.lc-last-h').textContent, lis: last ? last.querySelectorAll('li').length : 0, read: !!(last && last.querySelector('.lc-last-read')), said: [...l.querySelectorAll('.b-claude-said')].map(x => x.textContent) }; }""")
    ok('a task\'s conversation, while Claude works, shows Claude\'s latest message in four lines with Read, as Markdown, not one cut line',
       tw and tw['says'].startswith('Claude is working on this task') and tw['head'] == 'Claude’s latest message' and tw['lis'] == 2 and tw['read'] and not any('grid is drawn' in x for x in tw['said']), tw)
    pg.screenshot(path=str(SH / '1034-talk-task.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    js("() => { News._test.flat(false); Leaders.redrawCard(); }"); pg.wait_for_timeout(300)

    # ---------- closing a talk: the x settles its thread, with Undo ----------
    def flip(text):
        for _ in range(8):
            if text in js("() => document.querySelector('#pvLeader').textContent"): return True
            js("() => { const b = document.querySelector('#ldFlipNext-view'); if (b) b.click(); }"); pg.wait_for_timeout(250)
        return False
    ok('the talk\'s page on the leader card', flip('Claude answered your question'))
    xt = js("() => document.querySelector('#ldX-view').title")
    ok(f'its Noted says it closes it ({xt})', xt == 'Noted: it goes, and its T3 thread settles', xt)
    js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).forEach(k => window.__sub.delete(k))")
    pg.click('#ldX-view'); pg.wait_for_timeout(500)
    org = js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).map(k => window.__subjson(k))")
    ok('Noted asks T3 to settle its thread', len(org) == 1 and org[0]['settle'] == ['mcp:talk-1'] and org[0]['unsettle'] == [], org)
    ok('and the page goes', 'Claude answered your question' not in js("() => document.querySelector('#pvLeader').textContent") or not flip('Claude answered your question'))
    toast = js("() => document.querySelector('#toast').textContent")
    ok(f'its leader says it closed it, with Undo ({toast[:100]})', 'Closed the talk “Which beds get the most sun' in toast and 'Its T3 thread settles once Claude’s turn ends.' in toast and 'Undo' in toast, toast)
    js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).forEach(k => window.__sub.delete(k))")
    js("() => [...document.querySelectorAll('#toast .toast-act')].find(x => x.textContent === 'Undo').click()"); pg.wait_for_timeout(500)
    org = js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).map(k => window.__subjson(k))")
    ok('Undo brings the page back and makes the thread active again', len(org) == 1 and org[0]['unsettle'] == ['mcp:talk-1'] and flip('Claude answered your question'), org)
    ok('a task\'s conversation keeps its x as before', flip('Claude is working on this task') and js("() => document.querySelector('#ldX-view').title") == 'Take it away')
    js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/organize-')).forEach(k => window.__sub.delete(k))")
    pg.click('#ldX-view'); pg.wait_for_timeout(400)
    ok('and settles nothing', not js("() => [...window.__sub.keys()].some(k => k.startsWith('t3/organize-'))"))

    # ---------- T3 closed: the talk waits, keeping its question ----------
    js("() => { [...window.__sub.keys()].filter(k => k.startsWith('t3/send-')).forEach(k => window.__sub.delete(k)); window.__opened.splice(0); }")
    pg.click('#pvTalkBtn'); pg.wait_for_timeout(150)
    pg.fill('#pvTalkIn', 'Is the hose long enough?')
    pg.click('#pvTalkSend'); pg.wait_for_timeout(400)
    sid2 = js("() => (window.__opened[0] || '').split('/').pop()")
    js(f"() => window.__sub.set('t3/{sid2}.done.json', {{ text: JSON.stringify({{ app: 'nullovation-city', id: '{sid2}', ok: false, down: true, error: 'T3 Code is not running.' }}), t: Date.now() }})")
    until(pg, lambda: 'Is the hose long enough?' in js("() => localStorage.getItem('nullovation-city:t3Held') || ''"), 5000)
    held = js("() => Object.values(JSON.parse(localStorage.getItem('nullovation-city:t3Held') || '{}'))")
    ok('a send T3 could not take waits in News, kept with its kind and question', held and held[0]['kind'] == 'talk' and held[0]['ask'] == 'Is the hose long enough?', held)

    # ---------- with Open in Claude set to Claude only, T3 stays out of the city ----------
    js(f"() => {{ T3.setTiles('claude'); FullView.open('{gp}'); }}"); pg.wait_for_timeout(400)
    ok('Claude only: no Talk', not js("() => !!document.querySelector('#pvTalk')"))
    js(f"() => {{ T3.setTiles('both'); FullView.open('{gp}'); }}"); pg.wait_for_timeout(400)
    ok('both again: Talk is back', js("() => !!document.querySelector('#pvTalk')"))

    ok('no console errors', not errors, errors[:3])
    b.close()
