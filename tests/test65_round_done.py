"""Done on a round's pages (0.2.2, Abdurrahman's task "With a new wizard round recieve: I should be able to send
Answered to T3 directly": "a button that says: done, and it will simply send "done" to t3 so it will continue the work"),
and since 0.2.16 a round just received (his task "Just recieved decision wizard round is weird", Received Round, Round 1).

A round's page says how many questions it has, with Wizard it first; your answers are counted on that same page; Done
Answering shows once the first answer is in, and a click with questions still open counts them as skipped. It sends
"done" into the round's conversation, the task's own thread or the one the watcher sees for its session, as a reply
goes, and the round's page goes with it. Inside the building the round waits over the panel's box, on its task's row
(The Leader's Terminal, Round 2, M1, 4). None with no thread to name, for a session in a terminal, on a ticked task, or while the sends cannot go through the Claude folder.
A round's messages go with their round (1.1.9): its task deleted, or the round taken off it, with Undo bringing them back;
and a row in Needs you with nothing there to answer has its x. Last, the send
the city wrote goes through the real helper against a fake t3: t3 thread send, with "done" on its input."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, DATA, TEST_CITY, open_settings, close_settings, work_dir, panel, panel_row

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:300] + ')'))

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web[+]dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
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

    # real answers in the round, as the wizard saves them, and the city's news of them
    def answer(name, n=1):
        js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(name)});
          const qs = t.round.q.questions, a = qs.map((q, i) => i < {n} ? {{ id: q.id, status: 'picked', answer: q.options[0] }} : {{ id: q.id, status: 'open', answer: '' }});
          t.round.a = {{ meta: {{ tool: 'decision-wizard', wizard_title: t.round.title, total: qs.length, answered: {n}, open: qs.length - {n} }}, answers: a }};
          window.changed(p, {{ touch: false }});
          News.add(p, 'answers', {{ round: t.round.title, n: {n}, total: qs.length }}, {{ ref: {{ tid: t.id }}, key: 'answers:' + t.id }}); }}""")
        pg.wait_for_timeout(300)
    state = lambda name: js(f"() => {{ const t = getProject('{gp}').todos.find(x => x.text === {json.dumps(name)}); const s = roundState(t); return {{ done: s.done, marked: !!t.round.marked, skipped: s.skipped }}; }}")

    # ---------- a round arrives on a task with no T3 thread: its count and Wizard it, no Done Answering ----------
    add_round(beds, 'Beds, Round 1', '0900')
    s = say()
    ok(f'the round opens by itself on Quill\'s page, saying how many questions it has (0.2.16, B2) ({s and s["text"]})',
       s and s['type'] == 'wizard' and s['text'].startswith('Claude attached a wizard round with 2 questions to this task: Beds, Round 1.'), s)
    ok(f'Wizard it first, then Read and Undo; no Done Answering, since nothing is answered yet (B1, A2) ({s and s["acts"]})', s and s['acts'] == ['Wizard it', 'Read', 'Undo'], s)
    hat = js("() => { const b = document.querySelector('#ldSayActs .ld-wizard'); return b && [b.title, !!b.querySelector('.hat.hat-open svg')]; }")
    ok(f'Wizard it wears the round\'s gray hat, and says it answers the round in your wizard ({hat})', hat == ['Answers it in your wizard', True], hat)

    # ---------- the task keeps its thread: still no Done Answering before an answer; Wizard it opens the wizard ----------
    js(f"""() => {{ const t = getProject('{gp}').todos.find(x => x.text === {json.dumps(beds)});
      t.threads = [{{ id: 'cli:t-9', env: 'env-1234', agent: 'Opus 5.5', kind: 'think', title: 'Think: ' + t.text, at: Date.now() - 600000, last: Date.now() - 60000 }}]; window.changed(getProject('{gp}')); News.redraw(); }}""")
    pg.wait_for_timeout(300)
    s = say()
    ok(f'with a thread, still no Done Answering before the first answer ({s and s["acts"]})', s and s['acts'] == ['Wizard it', 'Read', 'Undo'], s)
    ok('and the round waits on you from the moment it arrives, as before', js(f"() => News._test.pages('{gp}', 'card').some(x => x.moment === 'round' && x.ask)"))
    pg.screenshot(path=str(SH / '650-round-done.png'), clip=pg.query_selector('#ldSay').bounding_box())
    opened()
    pg.click('#ldSayActs .ld-wizard'); pg.wait_for_timeout(800)
    o = opened()
    ok(f'Wizard it opens the round in the wizard app, as the task panel\'s Wizard it does ({[x[:24] for x in o]})', len(o) == 1 and o[0].startswith('web+dwizard:open/'), o)
    s = say()
    ok(f'and takes nothing away: the page stays, the round still to answer ({s and s["acts"]})', s and s['acts'] == ['Wizard it', 'Read', 'Undo'], s)

    # ---------- the first answer: counted in place on the same page, and Done Answering (A1, A2) ----------
    answer(beds, 1)
    s = say()
    ok(f'your answers are counted in the round\'s own page ({s and s["text"]})', s and s['text'].startswith('Claude attached a wizard round with 2 questions to this task: Beds, Round 1.') and s['text'].endswith('Your answers are in: 1 of 2.'), s)
    ok(f'Done Answering shows once the first answer is in, last ({s and s["acts"]})', s and s['acts'] == ['Wizard it', 'Read', 'Undo', 'Done Answering'], s)
    ok(f'its tooltip says what it sends, where, and that the open question counts as skipped (A2a) ({s and s["done"]})',
       s and s['done'] == 'Sends “done” to Claude in its T3 thread, Think: ' + beds + ', so it goes on with your answers. The 1 open question counts as skipped', s)
    sp = js(f"() => News._test.say('{gp}').filter(x => x.type === 'wizard')")
    ok(f'one page for the round, its answers on it: never a page of their own (A1) ({sp})', len(sp) == 1 and sp[0]['moment'] == 'round' and sorted(sp[0]['items']) == ['answers', 'round'], sp)
    pg.screenshot(path=str(SH / '652-round-answers-in.png'), clip=pg.query_selector('#ldSay').bounding_box())
    opened(); clear_sends()
    pg.click('#ldSayActs .ld-done'); pg.wait_for_timeout(600)
    sd = sends()
    sent_doc = sd[0] if len(sd) == 1 else None
    ok(f'Done Answering writes one send: a reply of "done" into the task\'s thread, the way an idle thread starts on it ({sd})', sent_doc and sent_doc['kind'] == 't3-send' and sent_doc['action'] == 'reply'
       and sent_doc['mode'] == 'auto' and sent_doc['message'] == 'done' and sent_doc['thread'] == 'cli:t-9', sd)
    o = opened()
    ok(f'and follows its link, while the click counts as yours ({o})', sent_doc and o == ['nullovation-t3:send/' + sent_doc['id']], o)
    tt = toast()
    ok(f'the city says it is telling Claude, and that the open question counts as skipped ({tt})', tt and tt['text'].startswith('Telling Claude you are done. 1 question counts as skipped.'), tt)
    ok(f'the round counts as answered: the open one skipped, as Mark answered does (A2a) ({state(beds)})', state(beds) == {'done': True, 'marked': True, 'skipped': 1}, state(beds))
    ok(f'the round\'s page goes, its answers with it: one Done Answering is enough ({quill()}, {say()})', quill() == [] and say() is None)
    helper_answers(sent_doc, ok=True, thread='cli:t-9', env='env-1234', continued=True)
    tt = toast()
    ok(f'once T3 takes it, its leader says so, with Check T3 ({tt})', tt and tt['text'].startswith('AhmedGarden planner') and 'Told Claude you are done on Think: ' + beds + '.' in tt['text'] and tt['acts'] == ['Check T3'], tt)
    pg.click('#toast .toast-act'); pg.wait_for_timeout(200)
    ok('which opens that thread in T3', opened() == ['t3code://threads/env-1234/cli%3At-9'])
    ok('sending it is not work: the task stays open', js(f"() => !getProject('{gp}').todos.find(x => x.text === {json.dumps(beds)}).done"))

    # ---------- Done Answering closes that round for good; another round on the task speaks again (0.3.33) ----------
    def card():
        """The round over the panel's box, inside the building: its buttons, on its task's row."""
        panel_row(pg, beds)
        return [x['acts'] for x in (panel(pg) or {'parts': []})['parts'] if x['t'] == 'wizard']
    answer(beds, 1)
    ok(f'answers saved into the same round after Done Answering bring nothing back: no news, no bubble (0.3.33; until 0.3.32 the page came back) ({quill()}, {say()})', quill() == [] and say() is None)
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    ok(f'and nothing of it inside the building ({card()})', card() == [], card())
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    add_round(beds, 'Beds, Round 2', '0905')
    r2 = js("() => News._test.state().items.filter(i => i.moment === 'round').map(i => i.v.round)")
    ok(f'another round on the task speaks again ({quill()}, {r2})', quill() == [['round', tid(beds)]] and r2 == ['Beds, Round 2'])
    js("() => Bubble.close()"); pg.wait_for_timeout(300)
    answer(beds, 2)
    mini()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    ok(f'inside the building, on its task\'s row, Open in wizard, since it counts as answered, Read, Undo, Done Answering and Later ({card()})', card() == [['Open in wizard', 'Read', 'Undo', 'Done Answering', 'Later']], card())
    row = next((r for r in panel(pg)['rows'] if r['name'] == beds), {})
    ok(f'the row says your answers are in, under Needs you, its x Later (Stuck Rounds, Round 1) ({row})', row.get('state') == 'Your answers are in' and row.get('on') and row.get('x'), row)
    tip = js("() => (document.querySelector('#pvLeader .ld-done') || {}).title || ''")
    ok(f'nothing open now, so its tooltip says nothing of skipping ({tip})', tip.endswith(', so it goes on with your answers'), tip)
    pg.screenshot(path=str(SH / '651-answers-done.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    clear_sends()
    # T3 closed: nothing reached Claude, so the round's page is back with its buttons (1.0.20; until then it stayed closed)
    DONE = '#pvLeader .lc-part[data-t="wizard"] .ld-done'
    pg.click(DONE); pg.wait_for_timeout(500)
    sd = sends(); gone = card()
    if sd: helper_answers(sd[0], ok=False, down=True, error='T3 Code is not running. Open it, then send again.')
    tt = toast()
    ok(f'Done Answering while T3 is closed: it says so with Open T3, and the round\'s page is back with its buttons ({gone}, {card()}, {tt})', gone == [] and card() == [['Open in wizard', 'Read', 'Undo', 'Done Answering', 'Later']]
       and sorted(x[0] for x in quill()) == ['answers', 'round'] and tt and tt['text'].startswith('T3 Code is not running') and tt['acts'] == ['Open T3'], (gone, card(), quill(), tt))
    clear_sends()
    pg.click(DONE); pg.wait_for_timeout(500)
    sd = sends()
    ok(f'Done Answering there sends "done" into the same thread, and the round goes from there ({sd})', len(sd) == 1 and sd[0]['message'] == 'done' and sd[0]['thread'] == 'cli:t-9' and card() == [] and quill() == [], sd)
    if sd: helper_answers(sd[0], ok=True, thread='cli:t-9', env='env-1234', continued=True)
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    opened()

    # ---------- a thread the watcher sees for the session, with no thread on the task ----------
    add_round(other, 'Paths, Round 1', '0930')
    mini()
    js(S('d1', 'done', 1, entry='t3-code', thread='cli:w-2', task=other, project='Garden planner', ask='# Task: ' + other, reply='Sent you a round.'))
    poll()
    w = {'app': 'nullovation-city', 'kind': 't3-watch', 'at': 0, 'running': True, 't3': '0.1.11', 'threads': [
        {'id': 'cli:w-2', 'env': 'env-1234', 'title': 'Plan the paths', 'status': 'idle', 'folder': GARDEN, 'updated': 0, 'last': {'text': 'Sent you a round.'}}]}
    js("(d) => { d.at = Date.now(); d.threads[0].updated = Date.now() - 60000; window.__sub.set('t3/watch.json', { text: JSON.stringify(d), t: Date.now() + (window.__ct++) }); }", w)
    js("() => T3.readWatch()"); pg.wait_for_timeout(500)
    js(f"() => {{ News._test.flat(true); MapView.select('{gp}'); }}"); pg.wait_for_timeout(700)
    # since 0.2.13 the round and your answers join Claude's page on their task as one part (Leaders Main Box, Round 3, MG2)
    sc = lambda: js("""() => [...document.querySelectorAll('#bubble .lc-part[data-t="wizard"]')]
      .map(c => ({ text: c.querySelector('.lc-part-text').textContent, acts: [...c.querySelectorAll('button.btn')].map(x => x.textContent).filter(x => x !== 'Undo'), done: (c.querySelector('.ld-done') || {}).title || '' }))""")
    c = sc()
    ok(f'on Claude\'s page, the round\'s part says its count too, with Wizard it and Read and no Done Answering yet ({c})', len(c) == 1
       and c[0]['acts'] == ['Wizard it', 'Read'] and c[0]['text'].endswith('Attached a wizard round with 2 questions, Paths, Round 1.'), c)
    answer(other, 1); js("() => Bubble.refresh()"); pg.wait_for_timeout(400)
    c = sc()
    ok(f'its answers join it as one part; with no thread of its own, Done Answering goes into the thread its session runs in ({c})', len(c) == 1
       and c[0]['acts'] == ['Wizard it', 'Read', 'Done Answering'] and c[0]['text'].endswith('Attached a wizard round with 2 questions, Paths, Round 1. Your answers are in: 1 of 2.') and 'Plan the paths' in c[0]['done'], c)
    clear_sends()
    pg.click('#bubble .lc-part[data-t="wizard"] .ld-done'); pg.wait_for_timeout(500)
    sd = sends()
    ok(f'which names that thread ({sd})', len(sd) == 1 and sd[0]['thread'] == 'cli:w-2' and sd[0]['message'] == 'done' and sd[0]['mode'] == 'auto', sd)
    if sd: helper_answers(sd[0], ok=True, thread='cli:w-2', env='env-1234', continued=True)
    tt = toast()
    ok(f'named by the thread\'s title as T3 lists it ({tt})', tt and 'Told Claude you are done on Plan the paths.' in tt['text'], tt)

    # ---------- none for a session in a terminal, a ticked task, or with no Claude folder to send through ----------
    # each on a new round, since the one Done Answering closed says nothing more (0.3.33)
    js(f"() => MapView.deselect()"); pg.wait_for_timeout(200)
    add_round(other, 'Paths, Round 2', '0940'); mini()
    js(S('d1', 'done', 1, entry='cli', task=other, project='Garden planner', ask='# Task: ' + other, reply='Sent you a round.'))
    poll()
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(500)
    answer(other, 2); js("() => Bubble.refresh()"); pg.wait_for_timeout(400)
    c = sc()
    ok(f'a session in a terminal has no conversation in T3: no Done Answering; the round still opens in the wizard ({c})', len(c) == 1 and c[0]['acts'] == ['Open in wizard', 'Read'], c)
    js(f"() => {{ MapView.deselect(); News._test.flat(false); }}"); pg.wait_for_timeout(300)
    add_round(beds, 'Beds, Round 3', '0950'); mini()
    answer(beds, 2)
    face = lambda: (js("() => { const t = [...document.querySelectorAll('#newsList .news-tile')].find(x => x.textContent.includes('Quill')); if (t) t.querySelector('.news-face').click(); }"), pg.wait_for_timeout(400))
    js("() => { T3._why = T3.why; T3.why = () => 'T3 sends go through the Claude folder'; }")
    face()
    s = say()
    ok(f'while the sends cannot go through the Claude folder, no Done Answering ({s and s["acts"]})', s and s['type'] == 'wizard' and s['acts'] == ['Open in wizard', 'Read', 'Undo'], s)
    js("() => { T3.why = T3._why; News.redraw(); }"); pg.wait_for_timeout(300)
    ok(f'with them back, Done Answering is back ({(say() or {}).get("acts")})', (say() or {}).get('acts') == ['Open in wizard', 'Read', 'Undo', 'Done Answering'], say())
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(beds)}); window.__cw = ClaudeWork.write; ClaudeWork.write = async () => {{}}; tickTask(p, t); window.changed(p); News.redraw(); }}")
    pg.wait_for_timeout(300)
    js("() => { ClaudeWork.write = window.__cw; }")
    s = say()
    ok(f'a ticked task\'s work is over: its round\'s page goes with the tick, nothing on it waiting on you (Round 4, C1) ({s})', s is None, s)
    mini()

    # ---------- a round's messages go with their round (1.1.9): deleted with its task, or taken off it ----------
    # "Now I have a task with Red (not green) Decision wizard wording under it, and I cannot close this task": the
    # message outlived its task, in Needs you with nothing to press and no x
    pond = 'Dig the pond'
    js(f"""() => {{ const p = getProject('{gp}'), t = {{ id: uid('t'), text: '{pond}', description: '', done: false, milestoneId: p.milestones[0].id,
      threads: [{{ id: 'cli:t-20', env: 'env-1234', agent: 'Opus 5.5', kind: 'think', title: 'Think: {pond}', at: Date.now() - 600000, last: Date.now() - 60000 }}] }}; p.todos.push(t); window.changed(p); }}""")
    add_round(pond, 'Pond, Round 1', '1000')
    s = say()
    ok(f'a round for a new task opens the bubble ({s and s["text"]})', s and 'Pond, Round 1' in s['text'], s)
    # what is left of it: its news, its pages, and rows of a round (the other task's, answered before, stays)
    left = lambda: [[x for x in quill() if x[1] != tid(other)], js(f"() => News._test.pages('{gp}', 'view').filter(x => x.type === 'wizard' && x.task !== {json.dumps(other)}).length"),
                    [r for r in (panel(pg) or {'rows': []})['rows'] if r['name'] != other and (r['state'] == 'Decision Wizard' or 'question' in r['state'])]]
    js(f"() => {{ const p = getProject('{gp}'); window.__was = snapProject(p); p.todos = p.todos.filter(t => t.text !== '{pond}'); window.changed(p); }}"); pg.wait_for_timeout(500)
    ok(f'its task gone while the bubble shows it, the bubble closes and nothing waits in News ({say()}, {left()})', say() is None and left() == [[], 0, []])
    js(f"() => {{ const p = getProject('{gp}'); restoreProject(p, window.__was); window.changed(p); }}"); pg.wait_for_timeout(400); mini()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    row = lambda name: next((r for r in panel(pg)['rows'] if r['name'] == name), {})
    ok(f'back with its task, it needs you on its row, its x Later while it waits for your answers ({row(pond)})', row(pond).get('state') == '2 questions for you' and row(pond).get('x') is True, row(pond))
    js(f"() => FullView.openTask('{gp}', '{tid(pond)}')"); pg.wait_for_timeout(400)
    pg.click('#pvTaskDelete'); pg.wait_for_timeout(500)
    ok(f'the task deleted from its panel, no row is left saying Decision Wizard ({left()})', left() == [[], 0, []], left())
    wx = [r for r in panel(pg)['rows'] if not r['x']]
    ok(f'and every row left has its x ({wx})', wx == [], wx)
    pg.screenshot(path=str(SH / '653-round-task-deleted.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    pg.click('#toast .toast-act'); pg.wait_for_timeout(500)
    ok(f'Undo brings the task back, and its round with it ({row(pond)}, {quill()})', row(pond).get('state') == '2 questions for you' and ['round', tid(pond)] in quill(), row(pond))
    js(f"() => {{ const p = getProject('{gp}'); Rounds.remove(p, p.todos.find(t => t.text === '{pond}')); }}"); pg.wait_for_timeout(400)
    ok(f'the round taken off its task, its messages go too ({left()})', left() == [[], 0, []], left())
    pg.click('#toast .toast-act'); pg.wait_for_timeout(400)
    ok(f'and come back with Undo ({row(pond)})', row(pond).get('state') == '2 questions for you', row(pond))

    # ---------- a row in Needs you with nothing there to answer has its x ----------
    js(f"() => {{ const p = getProject('{gp}'); delete p.todos.find(t => t.text === '{pond}').threads; window.changed(p); FullView.close(); }}"); pg.wait_for_timeout(300)
    js(S('f1', 'failed', 1, entry='t3-code', task=other, project='Garden planner', ask='# Task: ' + other)); poll(1200); mini()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    ok(f'a round with no conversation in T3 to go back to can be closed ({row(pond)})', row(pond).get('state') == '2 questions for you' and row(pond).get('x') is True, row(pond))
    ok(f'and so can a conversation that stopped on an error ({row(other)})', row(other).get('state') == 'Stopped on an error' and row(other).get('x') is True, row(other))
    for name in (pond, other):
        js("n => [...document.querySelectorAll('#pvLeader .ch-x')].find(x => x.getAttribute('aria-label') === 'Close ' + n).click()", name); pg.wait_for_timeout(300)
    ok(f'their x takes them away, the round staying on its task ({panel(pg)["rows"]})', row(pond) == {} and row(other).get('state') != 'Stopped on an error'
       and js(f"() => getProject('{gp}').todos.find(t => t.text === '{pond}').round.title") == 'Pond, Round 1', panel(pg)['rows'])
    js("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- what is left of one is thrown away as the city opens ----------
    add_round(pond, 'Pond, Round 2', '1010'); mini()
    js(f"() => {{ const p = getProject('{gp}'); p.todos = p.todos.filter(t => t.text !== '{pond}'); window.changed(p); persistNow(); }}"); pg.wait_for_timeout(400)
    kept = "() => News._test.state().items.filter(i => i.moment === 'round' && i.v.round === 'Pond, Round 2').length"
    was = js(kept)
    pg.reload(); pg.wait_for_function("() => typeof News !== 'undefined' && typeof DB !== 'undefined' && DB && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(800)
    ok(f'passed over while an Undo can still bring its task back, thrown away once the city opens again ({was}, {js(kept)})', was == 1 and js(kept) == 0)

    # ---------- a brainstorm counts cards ----------
    ok('a brainstorm says how many cards it has, one in the singular', js("() => [roundSize({ total: 17, brainstorm: 1 }), roundSize({ total: 1, brainstorm: 2 }), roundSize({ total: 1 })]") == ['17 cards', '1 card', '1 question'])

    ok('no console errors', not errors, errors[:3])
    b.close()

# ---------- the send, through the real helper: t3 thread send, with "done" on its input ----------
SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-t65-', dir=str(DATA)))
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
