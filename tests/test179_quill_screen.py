"""Quill's own screen: every round that waits for you, in one place (his task "Give Quill his own screen for the rounds
that wait for me" in Nullovation City Hall, Leader Large Panel; Quill's Screen, Round 1).

Rounds, beside Status brief, and H open it large over the city. The list holds every round that wants something, the
oldest first: answered ones whose Done Answering is still to press, those that wait, and those left for later, under
their own heading. A round is read and answered there as Read does it, with its conversation's buttons: the wizard,
Claude's picks, Done Answering, and Later, which the round itself remembers, so a phone with the same city lists it under
Left for later too. The field looks through every question, answer, note and row of every round the tasks keep. A phone has
the list, and a round over it, with only the wizard. The Claude folder is held in memory."""
import json
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = []; window.__cmark = true;
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web[+]dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
GARDEN = 'C:\\Work\\Garden planner'
BEDS, SAVE, ICONS, REMIND, PUBLISH = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app'
LOOP, SKILL = 'Round 3: decide the block art loop', 'Build the block art skill'
M, DAY = 60_000, 86_400_000
one = lambda i, title, q, opts, **o: {'id': i, 'section': 'Main', 'title': title, 'question': q, 'options': opts, **o}
rnd = lambda title, *qs: {'config': {'title': title, 'project': 'Garden planner'}, 'questions': list(qs)}
ROUNDS = {
    BEDS: rnd('Beds, Round 1', one('A1', 'Bed layout', 'How should the beds be laid out?', ['A grid', 'Three rows'], recommend='A grid', because='a grid snaps.'),
              one('A2', 'Path width', 'How wide is the path?', ['Narrow', 'Wide'])),
    SAVE: rnd('Saving, Round 1', one('A1', 'File kind', 'Which file does a plan save to?', ['JSON', 'A picture'], recommend='JSON')),
    ICONS: rnd('Icons, Round 1', one('A1', 'Icon size', 'How big is an icon?', ['16 px', '32 px'], recommend='16 px'), one('A2', 'Icon color', 'Which color leads?', ['Green', 'Pink'], recommend='Green')),
    REMIND: rnd('Reminders, Round 1', one('A1', 'The hour', 'When should it come?', ['Morning', 'Evening'], recommend='Morning')),
    LOOP: rnd('Art loop, Round 1', one('A1', 'Loop length', 'How long is the loop?', ['Short', 'Long'])),
    SKILL: rnd('Skill, Round 1', one('A1', 'Skill name', 'What is it called?', ['Builder', 'Painter']),
               {'id': 'M1', 'section': 'Parts', 'title': 'Skill parts', 'question': 'Which parts come first?', 'type': 'batch', 'options': ['Build it', 'Leave it out'], 'items': [{'id': 'r1', 'label': 'Lantern prompts'}, {'id': 'r2', 'label': 'Motion prompts'}]}),
}
AGO = {BEDS: 9, SAVE: 3, ICONS: 5, REMIND: 2, LOOP: 7, SKILL: 30}          # days since each came
ANSWERS = {SAVE: [{'id': 'A1', 'issue': 'File kind', 'status': 'picked', 'answer': 'JSON'}],
           SKILL: [{'id': 'A1', 'issue': 'Skill name', 'status': 'custom', 'answer': 'The Foreman', 'comment': 'a zinnia on its badge'},
                   {'id': 'M1', 'issue': 'Skill parts', 'status': 'batch', 'answered_items': 2, 'total_items': 2, 'items': [{'id': 'r1', 'label': 'Lantern prompts', 'answer': 'Build it'}, {'id': 'r2', 'label': 'Motion prompts', 'answer': 'Leave it out', 'comment': 'too jumpy'}]}]}
IDS = {BEDS: 'mcp:beds', SAVE: 'mcp:save', ICONS: 'mcp:icons', REMIND: 'mcp:rem'}
fname = lambda name: 'wizard-rounds/' + ROUNDS[name]['config']['title'].split(',')[0].lower().replace(' ', '-') + '.json'
PREFS = "try { if (!sessionStorage.getItem('nc-179')) { sessionStorage.setItem('nc-179', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}"
LOADED = "() => typeof QuillScreen !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2"

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def page(city=TEST_CITY, **k):
        ctx = b.new_context(**k)
        for s in (city, PREFS, FAKE, OPENED): ctx.add_init_script(s)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE); pg.wait_for_function(LOADED, timeout=20000, polling=200); pg.wait_for_timeout(700)
        pg.evaluate("() => News._test.typeMs(0)")
        return pg
    pg = page(viewport={'width': 1440, 'height': 900}, device_scale_factor=1); js = pg.evaluate
    now = js('() => Date.now()')
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    task = lambda name: f"DB.projects.flatMap(p => p.todos).find(t => t.text === {json.dumps(name)})"
    tid = lambda name: js(f"() => {task(name)}.id")
    shown = lambda: js("() => [...document.querySelectorAll('.qs-lists [data-round]')].map(b => [DB.projects.flatMap(p => p.todos).find(t => t.id === b.dataset.round).text, b.classList.contains('aside')])")
    groups = lambda: js("() => QuillScreen._test.all().map(x => [DB.projects.flatMap(p => p.todos).find(t => t.id === x.tid).text, x.g, x.left])")
    isopen = lambda: js("() => QuillScreen.isOpen() && !!document.querySelector('.qs')")
    cur = lambda: js("() => { const t = DB.projects.flatMap(p => p.todos).find(t => t.id === QuillScreen._test.cur()); return t ? t.text : ''; }")
    count = lambda: js("() => document.querySelector('#btnRounds .qs-c').textContent")
    has = lambda sel: js("s => !!document.querySelector(s)", sel)
    acts = lambda: {k: has('.qs-foot ' + s) for k, s in [('picks', '#qsPicks'), ('done', '#qsDone'), ('later', '.ld-later')]}
    focus = lambda: js("() => document.activeElement.id")
    row = lambda name: (pg.click('#qsR-' + tid(name)), pg.wait_for_timeout(150))
    put = lambda path, doc: js("([k, v]) => { if (k.includes('/')) window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) }); else window.__put(k, v); }", [path, doc])
    file = lambda k: js("k => { const f = window.__sub.get(k); return f ? JSON.parse(f.text) : null; }", k)
    asked = lambda what: js("w => [...window.__sub].filter(([k]) => k.startsWith('t3/' + w + '-')).map(([, f]) => JSON.parse(f.text))", what)
    clear = lambda: js("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/(send|organize)-/.test(k)) window.__sub.delete(k); window.__opened.length = 0; }")
    undo = lambda: (js("() => document.querySelector('#toast .toast-act').click()"), pg.wait_for_timeout(250))

    # ---------- with no round ----------
    ok('with no round the button has no number', count() == '' and pg.is_visible('#btnRounds') and js("() => document.querySelector('#btnRounds').parentElement === document.querySelector('#briefRow')"), count())
    pg.click('#btnRounds'); pg.wait_for_timeout(150)
    ok('and the screen opens with nothing in it, saying so', isopen() and shown() == [] and js("() => document.querySelector('#qsSay').textContent") == SOME and has('.qs-empty'), shown())
    pg.keyboard.press('Escape'); ok('Esc closes it, the focus back on the button', not isopen() and focus() == 'btnRounds', focus())

    # ---------- the rounds ----------
    def give(names, page=pg):
        for n in names:
            r = ROUNDS[n]; qs = r['questions']
            page.evaluate("""([name, r, a, at, file]) => { const t = DB.projects.flatMap(p => p.todos).find(t => t.text === name);
              const got = readRound({ round: { title: r.config.title, file, folder: '', q: r, a: a ? { meta: { tool: 'decision-wizard', wizard_title: r.config.title }, answers: a } : null, at } }); t.round = got.round; }""",
              [n, r, ANSWERS.get(n), now - AGO[n] * DAY, fname(n).split('/')[1]])
    js(f"""() => {{ const p = getProject('{gp}'), at = Date.now(); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      for (const [name, id] of {json.dumps(list(IDS.items()))}) p.todos.find(t => t.text === name).threads = [{{ id, env: 'env-1234', agent: 'Opus 5.6', effort: 'high', kind: 'think', title: name, at: at - 6e6, last: at - 18e5 }}]; }}""")
    give(ROUNDS); js(f"() => {{ const t = {task(SKILL)}; t.done = true; t.doneAt = Date.now() - 864e5; persistNow(); Menu.refresh(); }}")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    for n in ROUNDS:
        put(fname(n), {'meta': {'tool': 'decision-wizard', 'wizard_title': ROUNDS[n]['config']['title'], 'total': 1, 'answered': 1, 'open': 0}, 'answers': ANSWERS[n], 'round': ROUNDS[n]} if n in ANSWERS else ROUNDS[n])
    def watch():
        ts = [{'id': i, 'env': 'env-1234', 'title': n, 'status': 'completed', 'folder': GARDEN, 'model': 'claude-opus-5-6', 'updated': js('() => Date.now()') - 5 * M, 'created': now - 90 * M, 'background': 0, 'last': {'text': 'The round is ready.', 'more': False, 'at': now - 5 * M}, 'asks': [], 'approval': False} for n, i in IDS.items()]
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1234', 'threads': ts, 'models': [], **{x: 1 for x in ['organizes', 'attacking', 'going', 'chats', 'stopping']}})
        js("() => T3.readWatch()"); pg.wait_for_timeout(150)
    watch(); js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(300)
    js("() => QuillScreen.refresh()")
    first = [[SAVE, 'done', 0], [BEDS, 'wait', 2], [LOOP, 'wait', 1], [ICONS, 'wait', 2], [REMIND, 'wait', 1]]
    ok('every round that wants something, of every building, the answered one first, then the oldest; a finished task has none', groups() == first, groups())
    ok('the button counts those with questions open', count() == '4', count())

    # ---------- H, and the list ----------
    js("() => document.activeElement.blur()"); pg.keyboard.press('h'); pg.wait_for_timeout(200)
    ok('H opens it, the first round in view', isopen() and [r[0] for r in shown()] == [x[0] for x in first] and cur() == SAVE, [shown(), cur()])
    ok('each row has its building, its task, what is left and since when', js("n => [...document.querySelectorAll('.qs-row')].every(r => r.querySelector('.qs-th').firstChild && r.querySelectorAll('.qs-tx > *').length === 2 && [...r.querySelectorAll('.qs-n > *')].every(e => e.textContent))")
       and js(f"() => document.querySelector('#qsR-' + {task(LOOP)}.id).textContent.includes('Nullovation City')"))
    said = js("() => document.querySelector('#qsSay').textContent")
    ok(f'whoever holds wizard rounds names the oldest that waits ({said})', 'Beds, Round 1' in said and js("() => document.querySelector('.qs-who .ld-name').textContent") == 'Quill', said)
    pg.screenshot(path=str(SH / '1790-quill-screen.png'))
    pg.keyboard.press('ArrowDown'); pg.keyboard.press('ArrowDown'); a = focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    ok('the arrows move in the list and Enter picks', a == 'qsR-' + tid(BEDS) and cur() == BEDS and focus() == a, [a, cur(), focus()])
    pg.keyboard.press('n'); pg.wait_for_timeout(100); ok('no other key of the city acts behind it', isopen() and not js("() => QuickAdd.isOpen()"))
    pg.keyboard.press('h'); pg.wait_for_timeout(100); ok('H closes it', not isopen())
    pg.click('#search'); pg.keyboard.type('h'); ok('H in a field is a letter', not isopen() and pg.input_value('#search') == 'h'); pg.fill('#search', ''); js("() => document.activeElement.blur()")
    js("() => Settings.open()"); pg.wait_for_timeout(150); js("() => document.activeElement.blur()"); pg.keyboard.press('h'); pg.wait_for_timeout(150); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('over another panel, Esc closes it alone', not isopen() and js("() => Settings.isOpen()")); js("() => Settings.close()"); pg.wait_for_timeout(200)

    # ---------- read and answer ----------
    pg.click('#btnRounds'); pg.wait_for_timeout(150); row(BEDS)
    ok('a round waiting has the wizard, Claude\'s picks and Later, and no Done Answering yet', acts() == {'picks': True, 'done': False, 'later': True} and js("() => document.querySelectorAll('.qs-read .rr-q').length") == 2, acts())
    pg.click('#rrQ-quill-1'); pg.wait_for_timeout(100); pg.click('#rrO-quill-1-1')
    until(pg, f"() => roundState({task(BEDS)}).answered === 1"); until(pg, "() => !!document.querySelector('#qsDone')"); until(pg, f"() => !!JSON.parse(window.__sub.get({json.dumps(fname(BEDS))}).text).answers")
    f = file(fname(BEDS)); ok('a click answers, into the round\'s file, the focus kept and Done Answering there', f.get('answers') and [x['answer'] for x in f['answers'] if x['id'] == 'A2'] == ['Wide'] and focus() == 'rrO-quill-1-1' and acts()['done'], [f, focus(), acts()])
    ok('its row counts what is left', [BEDS, 'wait', 1] in groups() and count() == '4', groups())
    pg.screenshot(path=str(SH / '1791-quill-answer.png'))
    clear(); pg.click('#qsPicks'); until(pg, f"() => News.roundDone({task(BEDS)})")
    d = asked('send'); ok('Claude\'s picks for the rest end the round: Claude is told in its conversation', len(d) == 1 and d[0]['thread'] == 'mcp:beds' and js(f"() => roundState({task(BEDS)}).open") == 0, d)
    ok('it leaves the list, the next one in view', BEDS not in [r[0] for r in shown()] and cur() == LOOP and focus() == 'qsR-' + tid(LOOP) and count() == '3', [shown(), cur(), focus(), count()])
    row(SAVE); ok('an answered round has Done Answering and nothing of Claude\'s to take', acts()['done'] and not acts()['picks'], acts())
    clear(); pg.click('#qsDone'); pg.wait_for_timeout(300)
    d = asked('send'); ok('Done Answering sends it and the row goes', len(d) == 1 and d[0]['thread'] == 'mcp:save' and SAVE not in [r[0] for r in shown()], [d, shown()])
    row(LOOP); ok('a round with no conversation is answered and put away all the same', acts() == {'picks': False, 'done': False, 'later': True}, acts())

    # ---------- Later ----------
    clear(); row(ICONS); pg.click('.qs-foot .ld-later'); pg.wait_for_timeout(300)
    ok('Later moves it under its own heading, grayer, and the next one comes in view', shown() == [[LOOP, False], [REMIND, False], [ICONS, True]] and cur() == REMIND, [shown(), cur()])
    ok('its conversation is asked to settle, and the round says it is left', [x['settle'] for x in asked('organize')] == [['mcp:icons']] and js(f"() => {task(ICONS)}.round.later === true"), asked('organize'))
    undo(); ok('Undo puts it back', shown() == [[LOOP, False], [ICONS, False], [REMIND, False]] and js(f"() => !{task(ICONS)}.round.later && !News.isLater({task(ICONS)})"), shown())
    row(ICONS); pg.click('.qs-foot .ld-later'); pg.wait_for_timeout(300); row(ICONS)
    ok('a round left for later is still read and answered, with no Later', not acts()['later'] and acts()['picks'], acts())
    pg.screenshot(path=str(SH / '1792-quill-later.png'))
    saved = js("() => JSON.stringify({ ...DB, leaders: undefined, city: undefined })")          # the phone seats its own council, portraits and all
    pg.click('#rrQ-quill-0'); pg.wait_for_timeout(100); pg.click('#rrO-quill-0-1'); until(pg, f"() => !News.isLater({task(ICONS)})"); pg.wait_for_timeout(200)
    ok('answering it brings it back among those that wait', [ICONS, False] in shown() and js(f"() => !{task(ICONS)}.round.later"), shown())
    js(f"() => {{ News.leaveRound(getProject('{gp}'), {task(ICONS)}); }}"); pg.wait_for_timeout(150)
    js(f"() => {{ delete {task(ICONS)}.round.later; News.tendLater(); }}"); pg.wait_for_timeout(150)
    ok('one taken back in another of his cities comes back here', js(f"() => !News.isLater({task(ICONS)})") and [ICONS, False] in shown(), shown())
    js(f"() => {{ window.__has = Attack.has; Attack.has = t => !!t && t.text === {json.dumps(REMIND)}; }}"); row(REMIND)
    ok('a task in a running attack has no Later', not acts()['later'], acts()); js("() => { Attack.has = window.__has; }")

    # ---------- search ----------
    hits = lambda w: (pg.fill('#qsFind', w), pg.wait_for_timeout(120), js("() => [...document.querySelectorAll('.qs-hit')].map(b => [b.querySelector('.qs-hq').textContent, (b.querySelector(':scope > b') || {}).textContent || ''])"))[2]
    ok('a word in a question\'s title finds it, its answer beside it', hits('path wid') == [['Path width', 'Wide']], hits('path wid'))
    x = hits('zinnia'); ok('a note of a finished task\'s round is found', len(x) == 1 and x[0][0] == 'Skill name' and 'The Foreman' in x[0][1] and 'zinnia' in x[0][1], x)
    x = hits('jumpy'); ok('and a row of a table, by its note', len(x) == 1 and 'Motion prompts' in x[0][1] and 'Leave it out' in x[0][1], x)
    ok('nothing found says so', hits('qqqq') == [] and has('.qs-lists .qs-none'))
    hits('foreman'); pg.click('#qsH-0'); pg.wait_for_timeout(150)
    ok('a match opens its round on that question, with only the wizard to open', cur() == SKILL and js("() => document.querySelector('.qs-read .rr-qs > li.on .rr-t').textContent") == 'Skill name' and acts() == {'picks': False, 'done': False, 'later': False}, [cur(), acts()])
    pg.screenshot(path=str(SH / '1793-quill-search.png'))
    pg.focus('#qsFind'); pg.keyboard.press('Escape'); a = [isopen(), pg.input_value('#qsFind'), focus(), cur()]; pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc empties the field first, then closes', a[:3] == [True, '', 'qsFind'] and a[3] != SKILL and not isopen(), a)

    # ---------- over a leader's large view, a task in its side bar ----------
    js(f"() => {{ Chat.openFull(getProject('{gp}')); }}"); until(pg, "() => Chat.isFull()")
    js(f"() => FullView.openDocked(document.querySelector('.ch-modal'), '{gp}', {{ tid: {task(REMIND)}.id }})"); until(pg, "() => FullView.docked()")
    js("() => document.activeElement.blur()"); pg.keyboard.press('h'); pg.wait_for_timeout(200)
    a = [isopen(), js("() => Chat.isFull() || FullView.docked()")]; pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('H there puts both away and opens the screen alone, and Esc closes it', a == [True, False] and not isopen(), a)

    # ---------- a reload, and the task ----------
    js(f"() => {{ News.leaveRound(getProject('{gp}'), {task(ICONS)}); persistNow(); }}"); pg.wait_for_timeout(300)
    pg.reload(); pg.wait_for_function(LOADED, timeout=20000, polling=200); pg.wait_for_timeout(700)
    ok('after a reload it is still left for later', [ICONS, 'later', 1] in groups() and js(f"() => {task(ICONS)}.round.later === true"), groups())
    js("() => News._test.typeMs(0)"); pg.click('#btnRounds'); pg.wait_for_timeout(150); row(REMIND); pg.click('#qsTask'); pg.wait_for_timeout(400)
    ok('the task\'s name opens the task', not isopen() and js("() => FullView.isOpen() && FullView.currentId()") == gp)
    pg.context.close()

    # ---------- a phone, with the same city and no Claude folder ----------
    city = "try { if (!sessionStorage.getItem('nc-p')) { sessionStorage.setItem('nc-p', '1'); localStorage.setItem('nullovation-city:v1', " + json.dumps(saved) + "); localStorage.setItem('nullovation-city:parade', '9999-12-31'); } } catch (e) {}"
    pg = page(city, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); js = pg.evaluate
    pg.tap('#menuToggle'); pg.wait_for_timeout(400); pg.tap('#btnRounds'); pg.wait_for_timeout(300)
    see = lambda s: js("s => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; }", s)
    wide = lambda: js("() => document.documentElement.scrollWidth <= innerWidth && document.querySelector('.qs').scrollWidth <= innerWidth")
    ok('on a phone the list is the whole screen, the one left on the PC under Left for later', isopen() and [ICONS, True] in shown() and see('.qs-side') and not see('.qs-main') and wide(), shown())
    pg.screenshot(path=str(SH / '1794-quill-phone.png'))
    pg.tap('#qsR-' + tid(LOOP)); pg.wait_for_timeout(200)
    ok('a tap opens the round over it, to read', see('.qs-read .rr-q') and not see('.qs-side') and wide())
    ok('with only the wizard: nothing goes to Claude from there', not any(acts().values()) and js("() => document.querySelectorAll('.qs-foot button').length") == 1, acts())
    pg.tap('#rrQ-quill-0'); pg.wait_for_timeout(100); ok('its choices are only to read', js("() => [...document.querySelectorAll('.qs-read .rr-opt')].every(b => b.disabled)"))
    pg.screenshot(path=str(SH / '1795-quill-phone-round.png'))
    js("() => history.back()"); pg.wait_for_timeout(400); a = [isopen(), see('.qs-side')]
    js("() => history.back()"); pg.wait_for_timeout(400)
    ok('back goes to the list, then closes it', a == [True, True] and not isopen(), a)
    b.close()

print('PASS no console errors' if not errors else 'FAIL no console errors  (got ' + repr(errors[:6]) + ')')
