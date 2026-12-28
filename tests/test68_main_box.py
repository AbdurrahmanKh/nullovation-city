"""The leader card's main box (0.2.13, Leaders Main Box, Rounds 3 and 4).

One conversation of Claude's on a task is one page: its head, then a part for each thing its turn sent, each with its
type's icon and its buttons, the label its most pressing part; the building's news on one task shares a page; after a
click a page whose label changed takes its new place and the next one shows; a tick ends a turn's page unless something
on it waits on you, and takes Claude's ask to tick it off with it; Done takes the round's part off every card; a new turn
takes the page over, what the last turn added leaving it; every hand-back is news; Check T3 and the x; news no longer
true leaves the leader card; Claude at work ends when T3 says the thread stopped; the leader card's face is the button,
its label soft, its name bold, Claude's last message at most a few lines with Read."""
import json, time
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings

errors = []
def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN = 'C:\\Users\\me\\garden'
def S(session, state, mins=0, **kw):
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, project: 'Garden planner', entry: 't3-code', at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"
T1, T2 = 'Draw the beds on a grid', 'Pick the seed shop'
ROUND = {"config": {"title": "Beds, Round 2", "tagline": "Sizes", "product": "Garden planner", "needs_wizard": "0.4.0"},
         "questions": [{"id": "B1", "section": "Beds", "title": "Size", "question": "How wide is a bed?", "options": ["1 m", "1.2 m"]}]}
LONG = ('Round 2 is attached to this task.\n\nIt asks how wide a bed should be, and whether the paths between them stay at sixty centimetres or grow to eighty.\n\n'
        'I also wrote down where the plan stands, as a note in the task, so the next turn starts from there.\n\nAnswer it in the wizard, then press Done and I will go on.')
PT = "[...x.querySelector('.lc-part-text').childNodes].filter(n => !(n.classList && n.classList.contains('sr-only'))).map(n => n.textContent).join('')"

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1300}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t68')) { sessionStorage.setItem('nc-t68', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    ctx.add_init_script("""window.__opened = []; const anchorClick = HTMLAnchorElement.prototype.click;
      HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || ''; if (/^(nullovation-t3|t3code|claude):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };""")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof News !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        js(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    js("() => { News._test.forget(); News._test.whole(true); Proxima._test.forget(); News._test.typeMs(0); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Ahmed', role: 'Mine Supervisor', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id;
      addTasks(p, [{{ text: {json.dumps(T2)}, description: '', due: '' }}], {{ id: p.milestones[0].id }});
      const t = p.todos.find(x => x.text === {json.dumps(T1)}); p.pin = t.id;
      t.threads = [{{ id: 'cli:b-1', env: 'env-1234', agent: 'Opus 5.5', kind: 'think', title: 'Think: ' + t.text, at: Date.now() - 600000, last: Date.now() - 500000 }}]; persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)
    js(f"() => window.__sub.set('wizard-rounds/2026-12-05-beds-round2.json', {{ text: {json.dumps(json.dumps(ROUND))}, t: Date.now() }})")
    def settle(ms=None):
        if ms is None:
            js("() => ClaudeWork.pollNow()"); ms = 300
        pg.wait_for_timeout(ms)
    def drop(name, d):
        js(f"() => window.__sub.set('inbox/{name}', {{ text: {json.dumps(json.dumps(d))}, t: Date.now() }})")
    def watch(status, mins=0, last=''):
        w = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': 0, 'running': True, 't3': '0.1.11',
             'threads': [{'id': 'cli:b-1', 'env': 'env-1234', 'title': 'Think: ' + T1, 'status': status, 'folder': GARDEN, 'updated': 0, 'last': {'text': last}}]}
        js("([d, mins]) => { d.at = Date.now(); d.threads[0].updated = Date.now() - mins * 60000; window.__sub.set('t3/watch.json', { text: JSON.stringify(d), t: Date.now() + (window.__ct++) }); T3.readWatch(); }", [w, mins])
        pg.wait_for_timeout(400)
    tid = lambda name: js(f"() => getProject('{gp}').todos.find(t => t.text === {json.dumps(name)}).id")
    items = lambda: js(f"() => News.items().filter(it => it.pid === '{gp}').map(it => it.moment)")
    pages = lambda where='view': js(f"() => News._test.pages('{gp}', '{where}').map(x => [x.type, x.moment, x.parts])")
    bub = lambda: js("""() => { const b = document.querySelector('#ldSay'); if (b.hidden) return null;
      return { type: b.dataset.type, label: (b.querySelector('.lc-tname') || {}).textContent, n: (b.querySelector('#ldSayCount') || {}).textContent || '', text: b.querySelector('#ldSayText').textContent,
        parts: [...b.querySelectorAll('.lc-part')].map(x => [x.dataset.t, """ + PT + """, [...x.querySelectorAll('button.btn')].map(y => y.textContent)]) }; }""")
    badge = lambda: js("() => { const t = [...document.querySelectorAll('#newsList .news-tile')].find(x => x.textContent.includes('Ahmed')); return t ? t.querySelector('.news-badge').textContent : null; }")
    click_part = lambda ty, label: js(f"() => {{ const b = [...document.querySelectorAll('#ldSay .lc-part[data-t=\"{ty}\"] button')].find(x => x.textContent === {json.dumps(label)}); if (!b) return false; b.click(); return true; }}")
    mini = lambda: (js("() => { const c = document.querySelector('#ldSayMin'); if (!document.querySelector('#ldSay').hidden && c) c.click(); }"), pg.wait_for_timeout(300))
    pending = lambda name: js(f"() => window.__subjson('inbox/pending/{name}')")
    done_file = lambda name: js(f"() => window.__subjson('inbox/done/{name}')")

    # ---------- one turn, one page (Round 3, MG1); the building's news on its task, one page (MG3) ----------
    js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(T1)}); t.due = ymd();
      p.urgency = {{ system: 'finish', days: 1, lastWorked: Date.now() - 3 * 86400e3, pickedAt: Date.now() - 30 * 86400e3 }}; window.changed(p); News.check();
      News.add(p, 'due', {{ task: t.text, n: 1 }}, {{ ref: {{ day: ymd(), tid: t.id }}, key: 'due:' + p.id + ':' + ymd() }});
      News.add(p, 'week', {{ task: t.text, n: 2 }}, {{ ref: {{ week: ymd(weekStartOf(Date.now())), tid: t.id }}, key: 'week:' + p.id }}); }}""")
    pg.wait_for_timeout(500); mini()
    watch('running', last='Writing Round 2.')
    js(S('c1', 'working', task=T1)); settle()
    drop('2026-12-05-0900-garden.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': T1, 'summary': 'Round 2 asks how wide a bed is.',
        'changes': [{'do': 'done', 'task': T1}, {'do': 'edit-description', 'task': T1, 'description': 'Beds 1.2 m wide.'},
                    {'do': 'add-round', 'task': T1, 'file': '2026-12-05-beds-round2.json'}, {'do': 'add-note', 'kind': 'status', 'task': T1, 'title': 'Where the plan stands', 'text': '1. Beds drawn.'}]})
    settle()
    watch('completed', last=LONG)
    js(S('c1', 'done', task=T1, reply=LONG)); settle(); pg.wait_for_timeout(300)
    s = bub()
    ok(f'the turn opens the bubble on one page: the hand-back its head, Need Approval its label ({s and (s["type"], s["n"], s["text"])})', s and s['type'] == 'approval' and s['label'] == 'Need Approval'
       and s['text'] == 'Claude handed this task back to you. Just now.')
    ok(f'every part of the turn on it, in the types\' order, each with its own buttons ({s and s["parts"]})', s and [x[:2] for x in s['parts']] == [
        ['approval', 'Tick this task off.'], ['approval', 'A new description for this task.'], ['wizard', 'Attached a wizard round with 1 question, Beds, Round 2.'], ['attach', 'Added a note, Where the plan stands.']]
       and s['parts'][0][2] == ['Tick it', 'No'] and s['parts'][1][2] == ['Read', 'Apply', 'No'] and s['parts'][2][2] == ['Wizard it', 'Read', 'Undo'] and s['parts'][3][2] == ['Delete'])
    pv = pages()
    ok(f'two pages for the task where there were seven: the turn, and the building\'s news on it ({pv})', pv == [['approval', 'finished', ['asks', 'round', 'added']], ['headsup', 'behind_day', ['due', 'week']]])
    pg.screenshot(path=str(SH / '680-main-box-turn.png'), clip=pg.query_selector('#ldSay').bounding_box())
    ok(f'the bubble opened by itself on what was new, the turn alone; the face in News counts two pages ({s and s["n"]}, {badge()})', s and s['n'] == '' and badge() == '2')
    mini(); js(f"() => News.openFace('ld:' + getProject('{gp}').leader)"); pg.wait_for_timeout(400)
    ok(f'its face opens both, the turn first ({(bub() or {}).get("n")})', (bub() or {}).get('n') == '1 / 2' and (bub() or {}).get('type') == 'approval')
    lab = js("() => { const l = document.querySelector('#ldSay .lc-type'), n = document.querySelector('#ldSay .lc-tname'); return [getComputedStyle(l).backgroundColor, getComputedStyle(n).color, getComputedStyle(document.querySelector('#ldSay .lc-nm')).textShadow]; }")
    ok(f'the label is a soft fill of its color, its name a light tint of it, the leader\'s name bold (Round 3, K1, K2) ({lab})', lab[0] != 'rgb(255, 77, 94)' and lab[1] != 'rgb(26, 22, 40)' and lab[2] not in ('none', ''))

    # ---------- after a click, a page whose label changed moves at once (MG1a), and the bubble skips nothing ----------
    ok('No on the tick', click_part('approval', 'No')); settle(); pg.wait_for_timeout(300)
    s = bub()
    ok(f'the page keeps its label while a change on it still waits, and stays in view ({s and (s["type"], s["n"], [x[1] for x in s["parts"]])})', s and s['type'] == 'approval' and s['n'] == '1 / 2'
       and [x[1] for x in s['parts']][:1] == ['A new description for this task.'])
    ok('No on the description', click_part('approval', 'No')); settle(); pg.wait_for_timeout(300)
    s = bub()
    ok(f'its label changes, so it takes its new place and the bubble shows the page that came next: the building\'s news (Round 3, MG1a) ({s and (s["type"], s["n"])})', s and s['type'] == 'headsup' and s['n'] == '2 / 2')
    js("() => document.querySelector('#ldSayPrev').click()"); pg.wait_for_timeout(300)
    s = bub()
    ok(f'the turn\'s page, now Decision Wizard, its round and what it added left on it ({s and (s["type"], [x[0] for x in s["parts"]])})', s and s['type'] == 'wizard' and [x[0] for x in s['parts']] == ['wizard', 'attach'])

    # ---------- Done: the round's part leaves every card at once (bug 2) ----------
    # Done Answering shows once the first answer is in (0.2.16, Received Round, Round 1, A2)
    js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(T1)});
      t.round.a = {{ meta: {{ tool: 'decision-wizard', wizard_title: 'Beds, Round 2', total: 1, answered: 1, open: 0 }}, answers: [{{ id: 'B1', status: 'picked', answer: '1.2 m' }}] }};
      window.changed(p, {{ touch: false }}); News.redraw(); }}"""); pg.wait_for_timeout(300)
    ok('Done Answering on the round', click_part('wizard', 'Done Answering')); pg.wait_for_timeout(600)
    sends = js("() => [...window.__sub].filter(([k]) => /^t3\\/send-/.test(k)).map(([k, f]) => JSON.parse(f.text).message)")
    s = bub()
    ok(f'Done sends "done" into the task\'s thread; the round\'s part goes, the page\'s label changes, so the bubble shows the page that came next (MG1a) ({sends}, {s and (s["type"], s["n"])})', sends == ['done'] and s and s['type'] == 'headsup' and s['n'] == '1 / 2'
       and js("() => { document.querySelector('#ldSayNext').click(); return document.querySelector('#ldSay').dataset.type; }") == 'attach')   # Attachment now: it went after Heads up
    ok(f'and the round\'s part has left the status card and the leader card at once (bug 2) ({pages("card")}, {pages("view")})', ['attach', 'finished', ['added']] in pages('card') and ['attach', 'finished', ['added']] in pages('view'))
    mini()

    # ---------- a new turn takes the page over (Round 4, C2, C2a); every hand-back is news (bug 3) ----------
    drop('2026-12-05-0910-garden.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': T1, 'summary': 'One more ask.',
        'changes': [{'do': 'edit-description', 'task': T1, 'description': 'Beds 1.2 m wide, paths 80 cm.'}]})
    settle()
    watch('running', last='Reading your answers.')
    js(S('c1', 'working', task=T1, thread='cli:b-1')); settle()
    pv = pages()
    ok(f'Claude at work takes the page over: what still waits on you stays on it, what the last turn added leaves it ({pv})', pv[0] == ['approval', 'working', ['asks']] and 'added' not in items())
    watch('completed', last='Paths are 80 cm now.')
    js(S('c1', 'done', task=T1, reply='Paths are 80 cm now.', thread='cli:b-1')); settle()
    ok(f'its new hand-back is news again, with no update of its own (until 0.2.12 it never reached News) ({items()})', 'finished' in items())

    # ---------- Check T3 takes nothing away (r2) ----------
    js("() => News.hide()"); js(f"() => News.openFace('ld:' + getProject('{gp}').leader)"); pg.wait_for_timeout(400)
    for _ in range(3):
        if (bub() or {}).get('type') == 'headsup': break
        js("() => document.querySelector('#ldSayNext') && document.querySelector('#ldSayNext').click()"); pg.wait_for_timeout(200)
    before = items()
    js("() => [...document.querySelectorAll('#ldSay .ld-acts .btn')].find(x => x.textContent === 'Check T3').click()"); pg.wait_for_timeout(300)
    ok(f'Check T3 on Heads up opens T3 and takes nothing away: the page and its news stay (Round 4, r2) ({items()})', items() == before and 'behind_day' in items() and (bub() or {}).get('type') == 'headsup')
    mini()

    # ---------- a tick, anywhere: Claude's ask goes with it, the page ends unless something waits (C1); news no longer true leaves the leader card (bug 4); the week moves on (r5) ----------
    drop('2026-12-05-0920-garden.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': T1, 'summary': 'Done, I think.', 'changes': [{'do': 'done', 'task': T1}]})
    settle()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    ok(f'inside the building, the leader card holds the turn and the building\'s news ({pages()})', [x[1] for x in pages()] == ['finished', 'behind_day'])
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(T1)}); window.__cw = ClaudeWork.write; tickTask(p, t); window.changed(p); }}"); settle(); pg.wait_for_timeout(500)
    f3 = done_file('2026-12-05-0920-garden.json')
    ok(f'a tick on the task\'s row marks Claude\'s ask to tick it off as ticked, and its file goes to inbox/done ({f3 and [c.get("_settled") for c in f3["changes"]]})', f3 and [c.get('_settled') for c in f3['changes']] == ['ticked']
       and not pending('2026-12-05-0920-garden.json'))
    pv = pages()
    ok(f'behind its pace and due today leave the leader card at once, while you stay inside; the turn\'s page stays for the description still waiting on you; the week moves on to its own page ({pv})', pv == [['approval', 'finished', ['asks']], ['news', 'week', []]])
    wk = js(f"() => News.items().filter(it => it.pid === '{gp}' && it.moment === 'week').map(it => it.v.task)")
    ok(f'the week names the next task once its own is ticked (r5) ({wk})', len(wk) == 1 and wk[0] != T1)
    js("() => [...document.querySelectorAll('#pvLeader .lc-part button')].find(x => x.textContent === 'No').click()"); pg.wait_for_timeout(800)
    pv = pages()
    ok(f'with nothing left waiting on you, the ticked task\'s page goes, and nothing of it waits in News (C1) ({pv}, {items()})', all(x[1] != 'finished' for x in pv) and not any(m in items() for m in ('finished', 'added', 'round', 'asks')))
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    drop('2026-12-05-0930-garden.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'Tick it.', 'changes': [{'do': 'done', 'task': T1}]})
    settle(); settle()
    f4 = done_file('2026-12-05-0930-garden.json')
    ok(f'an ask to tick off a task already done never shows: marked ticked as it comes, its file in inbox/done ({f4 and [c.get("_settled") for c in f4["changes"]]})', f4 and [c.get('_settled') for c in f4['changes']] == ['ticked']
       and 'asks' not in items() and bub() is None)

    # ---------- the x on a page with something waiting on you (r4) ----------
    js("() => MapView.deselect()")                                    # no status card open: a bubble waits for one since 0.3.20 (L1)
    drop('2026-12-05-0940-garden.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'A better description.', 'changes': [{'do': 'edit-description', 'task': T2, 'description': 'The cheap one.'}]})
    settle()
    js("() => document.querySelector('#ldSayClose') && document.querySelector('#ldSayClose').click()"); pg.wait_for_timeout(300)
    ok(f'its x takes it off the bubble and the status card; it waits on the leader card, with no x there ({pages("card")}, {pages("view")})', not any(x[0] == 'approval' for x in pages('card')) and pages('view')[0][0] == 'approval' and js("() => { FullView.open('" + gp + "'); return !document.querySelector('#pvLeader .lc[data-type=\"approval\"] .lc-x'); }"))
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    js("() => ClaudeInbox.dismiss(ClaudeInbox.pending()[0])"); settle()

    # ---------- the leader card: the face is the button, Claude's last message at most a few lines with Read ----------
    js(S('c2', 'done', task=T2, reply=LONG)); watch('completed', last=LONG); settle()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    for _ in range(4):
        if js("() => !!document.querySelector('#pvLeader .lc-last')"): break
        js("() => document.querySelector('#ldFlipNext-view') && document.querySelector('#ldFlipNext-view').click()"); pg.wait_for_timeout(200)
    lc = js("""() => { const c = document.querySelector('#pvLeader'), last = c.querySelector('.lc-last'), body = last && last.querySelector('.lc-last-body');
      return { change: !!c.querySelector('.ld-change'), face: (c.querySelector('#pvLeaderFace') || {}).title || '', long: !!last && last.classList.contains('long'), read: !!c.querySelector('.lc-last-read'),
        clipped: !!body && body.scrollHeight > body.clientHeight + 4 }; }""")
    ok(f'no Change: the face is the button that picks a leader (Round 3, P10) ({lc})', not lc['change'] and lc['face'] == 'Pick another leader, or edit Ahmed')
    ok(f'Claude\'s long last message shows a few lines, with Read (MG1b, his note) ({lc})', lc['long'] and lc['read'] and lc['clipped'])
    pg.screenshot(path=str(SH / '681-main-box-leader-card.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    pg.click('#pvLeader .lc-last-read'); pg.wait_for_timeout(300)
    rd = js("() => { const m = document.querySelector('.modal.panel.cr'); return m && [m.querySelector('#pnTitle').textContent, m.querySelectorAll('.lc-read > p').length]; }")          # as Markdown since 1.0.15, a paragraph each
    ok(f'Read opens it whole ({rd})', rd == ['Claude’s last message', 4])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.click('#pvLeaderFace'); pg.wait_for_timeout(300)
    ok('a click on the face opens Pick a leader', pg.is_visible('#pvSide') and js("() => document.querySelectorAll('#pvSide .ld-opt').length") >= 2)
    js("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- the arrows move by page, round at the ends (his task "Fix the leader card's right arrow getting stuck on one page") ----------
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(T2)}); News.add(p, 'behind_more', {{ task: t.text }}, {{ ref: {{ level: 2, tid: t.id }}, key: 'behind:' + p.id }}); }}")
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    n = int((js("() => (document.querySelector('#pvLeader .lc-pgn') || {}).textContent || '0 / 0'")).split('/')[1])
    seen = []
    for _ in range(n + 1):
        seen.append(js("() => (document.querySelector('#pvLeader .lc-pgn') || {}).textContent || ''"))
        js("() => document.querySelector('#ldFlipNext-view').click()"); pg.wait_for_timeout(200)
    ok(f'the right arrow goes through every page and round to where it began ({seen})', n >= 2 and len(set(seen[:n])) == n and seen[n] == seen[0])
    js("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- Claude at work ends once T3 says its thread stopped (Round 2, his note on 14) ----------
    js("() => { window.__cf.delete('c1.json'); window.__cf.delete('c2.json'); }"); settle()
    js(S('w1', 'working', mins=1, task=T2, thread='cli:b-1')); watch('running'); settle()
    st = lambda: js(f"() => ClaudeWork.sessionsOf(getProject('{gp}')).filter(s => s.state === 'working').map(s => s.session + ':' + s.state)")
    ok(f'Claude at work while its T3 thread runs ({st()})', st() == ['w1:working'])
    watch('interrupted', mins=0.5); settle()
    ok(f'stopped in T3 (Esc), the thread changed after Claude\'s last word and 20 seconds since: Claude at work ends at once ({st()})', st() == [] and not js("() => !!document.querySelector('#newsWork .news-work')"))
    watch('interrupted', mins=0.1); settle()
    ok(f'within the 20 seconds the hooks have to say so first, it waits ({st()})', st() == ['w1:working'])

    print('no console errors' if not errors else 'CONSOLE ERRORS: ' + ' | '.join(errors[:5]))
    b.close()
