"""One report under one finish, and a card that reads (0.1.95, from "seriously wtf is this UX?").

A thread started in T3 has no task of the city's, so the updates it sent for a task found no session, and each part
was said on its own: two "Claude wants your OK first" lines, what it added, Quill's round, and a finish that named the
prompt as its task. Since 0.1.96 (One Leader Card, M2) a finish's updates are a page per type, never one mixed message, so
this pass checks one Need Approval page with every change, Quill's round, one Attachment page and the finish ("Claude handed he is the main voice right now... back to you"). Now an update that names a task no
session works on goes to the one session with no task of its own, at work or finished, or whose run it was written in;
every update of a turn sits under its finish, each summary with its parts; the finish names the update's task; and a
session with no task is named by its prompt in quotes. A task in a line is a link that wraps with the words, a part's
buttons follow its words, a status card taller than the map scrolls, and Enter never sits on the card. Since The
Leader's Terminal (Round 2, M3, 16) the card of a conversation is a small view of it: Claude's last message in place of
the leader's line and the summaries, and the parts under it. The city opens with a Claude folder held in memory, as in
test24."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, panel

errors = []
def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
def S(session, state, cwd, mins=0, **kw):
    """A session file as the hooks write it, last heard from mins minutes ago."""
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(cwd)}, at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"
GARDEN = 'C:\\Users\\me\\garden'
T1, T2, T3 = 'Get Claude to understand the game and its art', 'Rebuild the Ludum Dare jam version as is', 'Write a GDD with the voice of every character'
ASK = 'he is the main voice right now because I worked a lot on that situation, once I work on other situations he will be so dominant.'
ROUND = {"config": {"title": "Understand the game and its art, Round 2", "tagline": "Claims", "product": "Garden planner", "needs_wizard": "0.4.0"},
         "questions": [{"id": "C1", "section": "Rules", "title": "Fire", "question": "Can the fire end a run?", "options": ["Right", "Wrong", "Partly"]}]}
UPD1 = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': T1,
        'summary': 'Claude studied the game and wrote the document; Round 2 asks you to check its claims.',
        'changes': [{'do': 'add-round', 'task': T1, 'file': '2026-11-25-understand-round2.json'},
                    {'do': 'edit-description', 'task': T1, 'description': 'Claude studies the game until it understands it.'},
                    {'do': 'add-note', 'kind': 'status', 'task': T1, 'title': 'Where the understanding stands', 'text': '1. Started.'},
                    {'do': 'add-link', 'label': 'Understanding the game (doc)', 'url': 'https://example.com/doc'}]}
UPD2 = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': T1,
        'summary': 'Claude fixed the game document from your Round 2 marks.',
        'changes': [{'do': 'done', 'task': T1},
                    {'do': 'add-note', 'kind': 'status', 'task': T1, 'title': 'Where the understanding stands', 'text': '1. Done.'},
                    {'do': 'edit-description', 'task': T2, 'description': 'Rebuild the jam version as it was.'},
                    {'do': 'edit-description', 'task': T3, 'description': 'Develop the voice of every character.'}]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t60')) { sessionStorage.setItem('nc-t60', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(600)
    js = pg.evaluate
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js(f"""() => {{ const p = getProject('{gp}');
      p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Ahmed', role: 'Mine Supervisor', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id;
      addTasks(p, [{{ text: {json.dumps(T1)}, description: '', due: '' }}, {{ text: {json.dumps(T2)}, description: '', due: '' }}, {{ text: {json.dumps(T3)}, description: '', due: '' }}], {{ id: p.milestones[0].id }});
      News._test.typeMs(0); News._test.sayMs(120000); persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)
    js(f"() => window.__sub.set('wizard-rounds/2026-11-25-understand-round2.json', {{ text: {json.dumps(json.dumps(ROUND))}, t: Date.now() }})")
    def settle(ms=None):
        """With no time given, the Claude folder read now, as the city reads it every 3 seconds, then a moment to draw."""
        if ms is None:
            js("() => ClaudeWork.pollNow()"); ms = 300
        pg.wait_for_timeout(ms)
    def drop(name, d, ago_min=0):
        js(f"() => window.__sub.set('inbox/{name}', {{ text: {json.dumps(json.dumps(d))}, t: Date.now() - {ago_min} * 60000 }})")
    items = lambda: js(f"() => News.items().filter(it => it.pid === '{gp}').map(it => it.moment)")
    close_say = lambda: js("() => { const c = document.querySelector('#ldSayMin'); if (!document.querySelector('#ldSay').hidden && c) c.click(); }")
    say = lambda: js("""() => { const b = document.querySelector('#ldSay'); if (b.hidden) return null;
      return { text: $('#ldSayText').textContent, type: b.dataset.type, n: ($('#ldSayCount') || {}).textContent || '', words: [...b.querySelectorAll('#ldSayMore .b-claude-said')].map(x => x.textContent),
        parts: [...b.querySelectorAll('#ldSayMore .ld-part-text')].map(x => x.textContent), lparts: [...b.querySelectorAll('.lc-part')].map(x => [[...x.querySelector('.lc-part-text').childNodes].filter(n => !(n.classList && n.classList.contains('sr-only'))).map(n => n.textContent).join(''), [...x.querySelectorAll('button.btn')].map(y => y.textContent), x.dataset.t]) }; }""")
    CARD = """() => { const b = document.querySelector('#bubble'); if (b.hidden) return null;
      return { lines: [...b.querySelectorAll('.ld-line')].map(l => ({ moment: l.dataset.moment, type: l.dataset.type, task: (l.closest('.lc').querySelector('.lc-tline') || {}).textContent || '',
        says: (l.querySelector('.ld-says') || {}).textContent || '', msg: (l.querySelector('.ch-small .ch-text') || {}).textContent || '', conv: (l.closest('.lc').querySelector('.lc-conv') || {}).textContent || '', words: [...l.querySelectorAll('.b-claude-said')].map(x => x.textContent),
        lparts: [...l.querySelectorAll('.lc-part')].map(x => [[...x.querySelector('.lc-part-text').childNodes].filter(n => !(n.classList && n.classList.contains('sr-only'))).map(n => n.textContent).join(''), [...x.querySelectorAll('button.btn')].map(y => y.textContent), x.dataset.t]) })),
        flip: (b.querySelector('.ld-flip-n') || {}).textContent || '' }; }"""
    card = lambda: js(CARD)
    flat = lambda v: js(f"() => News._test.flat({'true' if v else 'false'})")
    line = lambda c, ty: next((x for x in (c or {'lines': []})['lines'] if x['type'] == ty), None)
    def open_card(unfold=True):
        """The building's status card; unfolded, every part of a long page shows, as the checks of its parts read them (1.0.1)."""
        js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(900)
        if unfold:
            js("() => { for (let i = 0; i < 10; i++) { const b = document.querySelector('#bubble .lc-fold[aria-expanded=\"false\"]'); if (!b) break; b.click(); } }")
    FOLD = """() => { const f = document.querySelector('#bubble .lc-fold'), ps = [...document.querySelectorAll('#bubble .lc-part')];
      return { text: f ? f.textContent : null, open: f ? f.getAttribute('aria-expanded') : null, last: !!f && f === f.parentElement.lastElementChild,
        parts: ps.length, types: ps.map(x => x.dataset.t), focus: document.activeElement && document.activeElement.id }; }"""
    shut = lambda: (js("() => MapView.deselect()"), pg.wait_for_timeout(200))

    # ---------- a thread started in T3, at work with no task of the city's: its updates wait for its finish ----------
    js(S('m1', 'working', GARDEN, ask=ASK))
    settle()
    drop('2026-11-25-0700-garden.json', UPD1)
    settle()
    rep = js("() => News._test.reports()")
    ok(f'an update naming a task no session works on goes to the one session with no task of its own ({[(r["sid"], r["alone"]) for r in rep]})',
       len(rep) == 1 and rep[0]['sid'] == 'm1' and not rep[0]['alone'])
    ok(f'and nothing is said on its own meanwhile: no bubble, no item in News ({items()})', say() is None and items() == [])
    flat(True); open_card()
    c = card()
    ok(f'its working page names the update\'s task in the task\'s line, the update\'s parts on it, the label its most pressing (0.2.13, MG1) ({c and [(x["type"], x["moment"], [p[0] for p in x["lparts"]]) for x in c["lines"]]})', c
       and [(x['type'], x['moment']) for x in c['lines']] == [('approval', 'working')]
       and c['lines'][0]['says'] == 'Claude is working on this task. Started 2 minutes ago.' and c['lines'][0]['task'] == T1
       and [p[2] for p in c['lines'][0]['lparts']] == ['approval', 'wizard', 'attach'] and c['lines'][0]['lparts'][0][0] == 'A new description for this task.'
       and c['lines'][0]['lparts'][1][0] == 'Attached a wizard round with 1 question, Understand the game and its art, Round 2.')
    shut()
    js(S('m1', 'working', GARDEN, ask=ASK))                    # a second update in the same run
    drop('2026-11-25-0800-garden.json', UPD2)
    settle()
    open_card()
    c = card()
    ok(f'a second update in the same run joins the first on the same page, the ask to tick it off waiting for the turn to end ({c and [[p[0] for p in x["lparts"]] for x in c["lines"]]})', c and len(c['lines']) == 1
       and [p[0] for p in c['lines'][0]['lparts']] == ['A new description for this task.', f'A new description for {T2}.', f'A new description for {T3}.', 'Attached a wizard round with 1 question, Understand the game and its art, Round 2.',
         'Added a note, Where the understanding stands, and a link, Understanding the game (doc).']
       and c['lines'][0]['words'] == [])                       # no one-line summaries since The Leader's Terminal (Round 2, C1, 10)
    shut(); flat(False)

    # ---------- its finish: one report, every part of both updates under it ----------
    js(S('m1', 'done', GARDEN, ask=ASK, reply="I've fixed the document. It now says the Scouts Leader is the main voice today."))
    settle()
    s = say()
    ok(f'the finish opens one bubble on one page: the hand-back its head, every change of both updates a part, the oldest first ({s and (s["n"], s["text"], [p[0] for p in s["lparts"]])})', s and s['n'] == ''
       and s['type'] == 'approval' and s['text'] == 'Claude handed this task back to you. Just now.'
       and [p[0] for p in s['lparts']][:4] == ['A new description for this task.', 'Tick this task off.', f'A new description for {T2}.', f'A new description for {T3}.'])
    ok(f'every message of the turn on it, as one page, where until 0.2.12 a page per type: what asks, the round, what Claude added, the finish ({items()})', items() == ['asks', 'round', 'added', 'finished']
       and [p[2] for p in s['lparts']] == ['approval'] * 4 + ['wizard', 'attach'])
    pg.screenshot(path=str(SH / '600-one-report-bubble.png'), clip=pg.query_selector('#ldSay').bounding_box())
    close_say(); settle(300)
    # ---------- the status card shows the first 2 parts of a long page, the rest folded (1.0.1, Enter Never on the Side, L1) ----------
    open_card(unfold=False)
    fd = js(FOLD)
    ok(f'on the status card the page of 6 parts shows its first 2, the asks first, and Show 4 more after them ({fd})', fd['text'] == 'Show 4 more' and fd['open'] == 'false'
       and fd['parts'] == 2 and fd['types'] == ['approval', 'approval'] and fd['last'])
    pg.screenshot(path=str(SH / '604-folded-card.png'), clip=pg.query_selector('#bubble').bounding_box())
    pg.focus('#lcFold-card'); pg.keyboard.press('Enter')
    fd = js(FOLD)
    ok(f'Show 4 more opens the other 4 in place, Show fewer at their end, the focus kept on it ({fd})', fd['text'] == 'Show fewer' and fd['open'] == 'true'
       and fd['parts'] == 6 and fd['last'] and fd['focus'] == 'lcFold-card')
    pg.keyboard.press('Enter')
    fd = js(FOLD)
    ok(f'Show fewer folds them again ({fd["text"]}, {fd["parts"]} parts)', fd['text'] == 'Show 4 more' and fd['parts'] == 2 and fd['focus'] == 'lcFold-card')
    pg.keyboard.press('Enter'); shut()
    open_card(unfold=False)
    ok(f'opened, then the card closed and opened again: it is folded again ({js(FOLD)["parts"]} parts)', js(FOLD)['parts'] == 2)
    shut()
    open_card()
    c = card()
    ok(f'the status card has the same page, alone, Claude\'s last message in the leader\'s line\'s place ({c and (c["flip"], [(x["says"], x["msg"]) for x in c["lines"]])})', c and len(c['lines']) == 1 and c['flip'] == ''
       and c['lines'][0]['says'] == '' and c['lines'][0]['msg'].startswith("I've fixed the document.") and len(c['lines'][0]['lparts']) == 6)
    ok(f'each change with its own buttons, No in place of Dismiss ({c and [x[1] for x in c["lines"][0]["lparts"]]})', c and [x[1] for x in c['lines'][0]['lparts']][:4] == [
        ['Read', 'Apply', 'No'], ['Tick it', 'No'], ['Read', 'Apply', 'No'], ['Read', 'Apply', 'No']])

    # the task in its own line, a link that wraps
    lk = js("""() => { const a = document.querySelector('#bubble .lc-tline .ld-task'); return { tag: a.tagName, text: a.textContent, rects: a.getClientRects().length }; }""")
    ok(f'the task is in its own line, a link that wraps ({lk})', lk['tag'] == 'A' and lk['text'] == T1 and lk['rects'] >= 1)
    pk = js("""() => [...document.querySelectorAll('#bubble .lc-part')].filter(x => x.querySelector('.lc-part-acts')).map(x => { const t = x.querySelector('.lc-part-text'), a = x.querySelector('.lc-part-acts'), tr = t.getBoundingClientRect(), ar = a.getBoundingClientRect();
      const lh = parseFloat(getComputedStyle(t).lineHeight);
      return { text: [...x.querySelector('.lc-part-text').childNodes].filter(n => !(n.classList && n.classList.contains('sr-only'))).map(n => n.textContent).join(''), whole: t.scrollHeight <= t.clientHeight + 1, lines: Math.round(tr.height / lh), follows: Math.abs(ar.left - tr.left) <= 1 || (ar.left >= tr.right && ar.left - tr.right <= 12 && Math.abs(ar.top - tr.top) < lh) }; })""")
    ok(f'every part keeps to two lines, its buttons following its words, under them or beside a short line ({[(x["lines"], x["follows"]) for x in pk]})', all(x['lines'] <= 2 and x['follows'] for x in pk))
    tick = next(x for x in pk if x['text'] == 'Tick this task off.')
    reb = next(x for x in pk if x['text'] == f'A new description for {T2}.')
    ok(f'a short part reads whole: "Tick this task off." and the jam rebuild\'s line, no end cut off ({tick["whole"]}, {reb["whole"]})', tick['whole'] and reb['whole'])
    pg.screenshot(path=str(SH / '601-one-report-card.png'), clip=pg.query_selector('#bubble').bounding_box())
    pg.click('#bubble .lc-tline .ld-task'); pg.wait_for_timeout(600)
    ok('a click on the task opens it, in its project', js(f"() => FullView.shows('{gp}') && !!document.querySelector('#pvSide .pv-desc, #pvSide')") is True)
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    shut()

    # ---------- the leader card in the project view says the same ----------
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    v = panel(pg)
    ok(f'the panel inside the building has the same conversation, a row of its own, everything it asks over the box and what it added in it, the note brought up to date once, where its newest version came ({v})', [r['name'] for r in v['rows']] == [T1] and v['rows'][0]['state'] == '4 changes to OK'
       and [x['t'] for x in v['parts']] == ['approval'] * 4 + ['wizard'] and v['added'] == ['Understanding the game (doc)', 'Where the understanding stands'] and v['says'][-1:] == ["I've fixed the document. It now says the Scouts Leader is the main voice today."]
       and not js("() => !!document.querySelector('#pvLeader .lc-fold')"))
    js("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- acting on a part keeps the rest ----------
    open_card()
    pg.click('#bubble .lc-part .b-claude-tick'); pg.wait_for_timeout(1500)
    c = card()
    ok(f'Tick it ticks the task off, and the page stays for the changes still waiting on you (Round 4, C1) ({c and [p[2] for p in c["lines"][0]["lparts"]]})', js(f"() => getProject('{gp}').todos.find(t => t.text === {json.dumps(T1)}).done") is True
       and c and len(c['lines']) == 1 and [p[2] for p in c['lines'][0]['lparts']].count('approval') == 3)
    shut()
    js("() => window.__cf.delete('m1.json')"); settle()

    # ---------- the city closed: a run that finished half an hour ago still takes the updates written in it ----------
    js("() => News._test.forget()")
    js(S('m2', 'done', GARDEN, mins=30, ask='go on', reply='Done: the second pass is in.'))
    settle()
    close_say(); settle(300)
    drop('2026-11-25-0900-garden.json', {**UPD1, 'summary': 'Written while the city was closed.', 'changes': [{'do': 'add-note', 'task': T2, 'title': 'Jam notes', 'text': 'x'}], 'task': T2}, ago_min=31)
    settle()
    rep = js("() => News._test.reports()")
    ok(f'an update written during a run that finished 30 minutes ago sits under that finish ({[(r["sid"], r["alone"], bool(r["fin"])) for r in rep]})',
       len(rep) == 1 and rep[0]['sid'] == 'm2' and rep[0]['fin'] and not rep[0]['alone'])
    pgs = js(f"() => News._test.pages('{gp}', 'view').map(x => [x.type, x.moment, x.task])")
    ok(f'said with the finish of the task it names, what it added a part of its page, waiting in News; what the earlier updates still ask waits too ({pgs})', say() is None
       and [x for x in pgs if x[0] != 'approval'] == [['attach', 'finished', T2]])
    close_say(); settle(300)
    drop('2026-11-25-0910-garden.json', {**UPD1, 'summary': 'Written long after.', 'changes': [{'do': 'add-note', 'title': 'Later', 'text': 'y'}], 'task': ''}, ago_min=0)
    settle()
    rep = js("() => News._test.reports()")
    ok(f'one written after that run ended is said on its own ({[(r["sid"], r["alone"]) for r in rep][-1:]})', rep[-1]['alone'] and rep[-1]['sid'] == '')
    close_say(); js("() => window.__cf.delete('m2.json')"); settle()

    # ---------- an update on its own that asks and adds: the asks first, boxed (0.3.17, UX inspection, F7.2) ----------
    js("() => News._test.forget()")
    drop('2026-11-25-0920-garden.json', {**UPD1, 'summary': 'Alone, asking and adding.', 'changes': [{'do': 'edit-description', 'task': T2, 'description': 'New words for it.'}, {'do': 'add-note', 'task': T2, 'title': 'Alone note', 'text': 'z'}], 'task': T2}, ago_min=0)
    settle(); close_say(); settle(300); open_card()
    c = card() or {'lines': []}
    line = next((x for x in c['lines'] if x.get('lparts')), None)
    types = [q[2] for q in line['lparts']] if line else []
    ok(f'an update on its own puts what it asks first, in its red box, before what it added, as a turn of a session does ({types})', types[:1] == ['approval'] and 'attach' in types)
    shut(); js("() => window.__cf.delete('2026-11-25-0920-garden.json')"); settle()

    # ---------- a session with no task and no update: its prompt, in quotes ----------
    js("() => { News._test.forget(); News._test.flat(true); }")    # what the earlier updates still ask waits as topics of its own
    js(S('m3', 'done', GARDEN, ask=ASK, reply='Fixed.'))
    settle()
    open_card()
    fin = next((x for x in (card() or {'lines': []})['lines'] if x['moment'] == 'finished'), None)
    q = '\u201che is the main voice right now because I\u2026\u201d'          # cut at a word since 1.0.15
    ok(f'a finish with no task names the prompt in quotes, cut short, never as a task ({fin and (fin["conv"], fin["msg"])})', fin and fin['conv'] == q and fin['msg'].startswith('Fixed.') and fin['task'] == q
       and not js("() => !!document.querySelector('#bubble .ld-line[data-moment=\"finished\"]').closest('.lc').querySelector('.lc-tline .ld-task')"))
    shut()
    js(S('m3', 'working', GARDEN, ask=T3))
    settle()
    open_card()
    wk = next((x for x in (card() or {'lines': []})['lines'] if x['moment'] == 'working'), None)
    ok(f'a prompt that is a task\'s title is that task, as a link in the task\'s line ({wk and (wk["says"], wk["task"])})', wk and wk['says'].startswith('Claude is working on this task.') and wk['task'] == T3
       and js("() => (document.querySelector('#bubble .ld-line[data-moment=\"working\"]').closest('.lc').querySelector('.lc-tline .ld-task') || {}).textContent") == T3)
    shut()
    js(S('m3', 'working', GARDEN, ask='make the build faster'))
    settle()
    w = js("() => { const r = document.querySelector('#newsWork .news-thought'); return r && r.textContent; }")
    ok(f'the leader at work says the prompt in quotes too ({w})', w == 'Claude is working on \u201cmake the build faster\u201d. Started 2 minutes ago.')
    js("() => window.__cf.delete('m3.json')"); settle()

    # ---------- a card taller than the map scrolls, and Enter goes right under it, never beside it or on it (1.0.1, E1) ----------
    js("() => { News._test.forget(); News._test.flat(false); }")
    js(S('m4', 'working', GARDEN, ask=ASK))
    settle()
    drop('2026-11-25-1000-garden.json', UPD2)
    settle()
    js(S('m4', 'done', GARDEN, ask=ASK, reply='Done.'))
    settle()
    close_say(); settle(300)
    pg.set_viewport_size({'width': 1440, 'height': 640}); pg.wait_for_timeout(400)
    open_card()
    tall = js("""() => { const b = document.querySelector('#bubble'), r = b.getBoundingClientRect(), t = document.querySelector('.map-tools').getBoundingClientRect();
      return { tall: b.classList.contains('tall'), scrolls: b.scrollHeight > b.clientHeight, bottom: Math.round(r.bottom), tools: Math.round(t.top), tail: getComputedStyle(b.querySelector('.tail')).display }; }""")
    ok(f'in a short window the card scrolls, its foot over the map\'s buttons, its tail hidden ({tall})', tall['tall'] and tall['scrolls'] and tall['bottom'] <= tall['tools'] and tall['tail'] == 'none')
    eh = js("() => document.querySelector('#enterBtn').offsetHeight")
    ok(f'and it stops short of them by Enter\'s height, so Enter fits under it ({tall["bottom"]} + 8 + {eh} <= {tall["tools"]})', tall['bottom'] + 8 + eh <= tall['tools'])
    z0 = pg.text_content('#zoomLevel')
    box = pg.query_selector('#bubble').bounding_box()
    pg.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
    pg.mouse.wheel(0, 300); pg.wait_for_timeout(400)
    st = js("() => document.querySelector('#bubble').scrollTop")
    ok(f'the wheel over it scrolls the card, and the map keeps its zoom ({st}, {z0} to {pg.text_content("#zoomLevel")})', st > 0 and pg.text_content('#zoomLevel') == z0)
    js("() => Bubble.refresh()"); pg.wait_for_timeout(200)
    ok('drawn again, it keeps its place', js("() => document.querySelector('#bubble').scrollTop") == st)
    pg.screenshot(path=str(SH / '602-tall-card.png'))
    # the building under the card: Enter moves off it
    js(f"""() => {{ const c = MapView.camState(), a = MapView.anchors('{gp}'), b = document.querySelector('#bubble').getBoundingClientRect(), w = document.querySelector('#mapWrap').getBoundingClientRect();
      MapView.setCam({{ x: c.x, y: c.y + (a.baseY - (b.top - w.top + b.height * 0.6)) / c.z, z: c.z }}); }}""")
    pg.wait_for_timeout(500); js("() => Bubble.position()"); pg.wait_for_timeout(100)
    ENTER = f"""() => {{ const e = document.querySelector('#enterBtn').getBoundingClientRect(), b = document.querySelector('#bubble').getBoundingClientRect(), a = MapView.anchors('{gp}'), w = document.querySelector('#mapWrap').getBoundingClientRect(), t = document.querySelector('.map-tools').getBoundingClientRect();
      const under = a.baseY + w.top > b.top && a.baseY + w.top < b.bottom && a.baseX + w.left > b.left && a.baseX + w.left < b.right;
      return {{ under, below: a.baseY + w.top > w.bottom, overlap: e.left < b.right && e.right > b.left && e.top < b.bottom && e.bottom > b.top, shown: getComputedStyle(document.querySelector('#enterBtn')).visibility !== 'hidden',
        gap: Math.round(e.top - b.bottom), within: e.left >= b.left - 1 && e.right <= b.right + 1, clear: e.bottom <= t.top }}; }}"""
    en = js(ENTER)
    ok(f'with the building\'s door under the card, Enter stands right under the card, never beside it or on it ({en})', en['under'] and en['shown'] and not en['overlap'] and 0 <= en['gap'] <= 12 and en['within'] and en['clear'])
    pg.screenshot(path=str(SH / '603-enter-under.png'))
    # the building's door below the window: until 1.0.0 Enter was pushed up onto the card's foot
    js(f"""() => {{ const c = MapView.camState(), a = MapView.anchors('{gp}'), w = document.querySelector('#mapWrap');
      MapView.setCam({{ x: c.x, y: c.y + (a.baseY - (w.clientHeight + 80)) / c.z, z: c.z }}); }}""")
    pg.wait_for_timeout(500); js("() => Bubble.position()"); pg.wait_for_timeout(100)
    en = js(ENTER)
    ok(f'with the door below the window, Enter stands right under the card too, above the map\'s buttons ({en})', en['below'] and en['shown'] and not en['overlap'] and 0 <= en['gap'] <= 12 and en['within'] and en['clear'])
    pg.screenshot(path=str(SH / '605-enter-door-below.png'))
    pg.click('#enterBtn'); pg.wait_for_timeout(500)
    ok('and still steps inside', js(f"() => FullView.shows('{gp}')") is True)
    js("() => FullView.close()"); pg.wait_for_timeout(300)
    pg.set_viewport_size({'width': 1440, 'height': 1400}); pg.wait_for_timeout(400)    # 1400 since 0.2.13: the turn's parts are on its one page
    open_card()
    ok('in a tall window the card is whole again, with its tail', js("() => !document.querySelector('#bubble').classList.contains('tall') && getComputedStyle(document.querySelector('#bubble .tail')).display !== 'none'"))
    shut()

    print('no console errors' if not errors else 'CONSOLE ERRORS: ' + ' | '.join(errors[:5]))
    b.close()
