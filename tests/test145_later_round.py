"""A round left for later, and a round read in its conversation (his task "Wizard rounds can get stuck" in Nullovation City
Hall, Leader Large Panel; Stuck Rounds, Round 1).

Later closes a round's conversation for now: it leaves the leader's panel and News, its task keeps its gray hat and is a
plain row again, and its T3 thread settles, all with Undo. The x on its row does the same, and so does settling it in T3
himself. It comes back only when he goes back to it: a question answered, or a word written in its conversation. What else
waits there, a tick, stays; a task in a running attack has no Later. Read opens the round in its place, small until then,
with Quill talking: each question with Claude's pick, a click answering it, and one press taking every pick, which ends
the round when there is one for all of them and leaves the rest open otherwise. The answers go into the round's file as
the wizard writes them, over what the wizard saved there meanwhile. The Claude folder is held in memory."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until, large

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = []; window.__cmark = true;
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web[+]dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
GARDEN = 'C:\\Work\\Garden planner'
BEDS, ICONS, REMIND = 'Draw the beds on a grid', 'Add plant icons', 'Tune the watering reminders'
M = 60_000
OPT = [{'label': 'A grid', 'text': 'Every bed the same size.'}, {'label': 'Three rows', 'text': 'Long beds, with a path between.'}]
WHOLE = {'config': {'title': 'Beds, Round 1', 'project': 'Garden planner'}, 'questions': [
    {'id': 'A1', 'section': 'Beds', 'title': 'Bed layout', 'question': 'How should the beds be laid out?', 'options': OPT, 'recommend': 'A grid', 'because': 'a grid snaps.',
     'followups': [{'id': 'A1a', 'title': 'Grid size', 'question': 'How big is a square?', 'when': ['A grid'], 'options': ['Small', 'Big'], 'recommend': 'Small'}]},
    {'id': 'B1', 'section': 'Beds', 'title': 'Turning', 'question': 'How far does a bed turn?', 'type': 'number', 'min': 15, 'max': 90, 'step': 15, 'unit': 'degrees', 'recommend': 90},
    {'id': 'M1', 'section': 'Parts', 'title': 'The parts', 'question': 'Which parts do we build?', 'type': 'batch', 'options': ['Build it', 'Leave it out'],
     'items': [{'id': 'r1', 'label': 'Drag a bed', 'note': 'With the mouse.', 'recommend': 'Build it'}, {'id': 'r2', 'label': 'Print the plan', 'recommend': 'Leave it out'}]}]}
PART = {'config': {'title': 'Icons, Round 1', 'project': 'Garden planner'}, 'questions': [
    {'id': 'A1', 'section': 'Icons', 'title': 'Icon size', 'question': 'How big is an icon?', 'options': ['16 px', '32 px'], 'recommend': '16 px'},
    {'id': 'A2', 'section': 'Icons', 'title': 'The first plant', 'question': 'Which plant comes first?', 'options': ['Tomato', 'Basil']}]}
SMALL = {'config': {'title': 'Reminders, Round 1', 'project': 'Garden planner'}, 'questions': [
    {'id': 'A1', 'section': 'When', 'title': 'The hour', 'question': 'When should it come?', 'options': ['Morning', 'Evening'], 'recommend': 'Morning'}]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-145')) { sessionStorage.setItem('nc-145', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
    ctx.add_init_script(FAKE); ctx.add_init_script(OPENED)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof RoundRead !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=200)
    pg.wait_for_timeout(700)
    js = pg.evaluate
    js("() => News._test.typeMs(0)")
    now = js('() => Date.now()')
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    task = lambda name: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(name)})"
    js(f"""() => {{ const p = getProject('{gp}'), at = Date.now(); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Rosa Field', role: 'Head Gardener', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id;
      const th = (id, title) => [{{ id, env: 'env-1234', agent: 'Opus 5.6', effort: 'high', kind: 'think', title, at: at - 6e6, last: at - 18e5 }}];
      {task(BEDS)}.threads = th('mcp:beds', {json.dumps(BEDS)}); {task(ICONS)}.threads = th('mcp:icons', {json.dumps(ICONS)}); {task(REMIND)}.threads = th('mcp:rem', {json.dumps(REMIND)}); persistNow(); }}""")
    connect = lambda: (open_settings(pg, 'links'), pg.click('#btnClaudeConnect'), pg.wait_for_timeout(400), close_settings(pg))
    connect()
    def put(path, doc): js("([k, v]) => { if (k.includes('/')) window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) }); else window.__put(k, v); }", [path, doc])
    file = lambda k: js("k => { const f = window.__sub.get(k); return f ? JSON.parse(f.text) : null; }", k)
    def chat(tid, title, ago, words):
        put('t3/chats/' + tid.replace(':', '_') + '.json', {'app': 'nullovation-city', 'kind': 't3-chat', 'version': 1, 'at': js('() => Date.now()'), 'id': tid, 'env': 'env-1234', 'title': title, 'folder': GARDEN, 'status': 'completed', 'updated': now - ago * M, 'turn': 0,
            'items': [{'n': 0, 'by': 'sent', 'at': now - (ago + 9) * M, 'run': 1, 'text': js(f"() => taskForClaude(getProject('{gp}'), {task(title)})"), 'm': 'm0', 'read': True}, {'n': 2, 'by': 'claude', 'at': now - ago * M, 'run': 1, 'text': words}]})
    def thread(tid, title, ago=5, status='completed', **o):
        return {'id': tid, 'env': 'env-1234', 'title': title, 'status': status, 'folder': GARDEN, 'model': 'claude-opus-5-6', 'updated': js('() => Date.now()') - int(ago * M), 'created': now - 90 * M, 'background': 0, 'last': {'text': 'The round is ready.', 'more': False, 'at': now - 5 * M}, 'asks': [], 'approval': False, **o}
    def watch(**k):
        ts = [thread(i, n, **k.get(w, {})) for i, n, w in [('mcp:beds', BEDS, 'beds'), ('mcp:icons', ICONS, 'icons'), ('mcp:rem', REMIND, 'rem')]]
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1234', 'threads': ts, 'models': [], **{x: 1 for x in ['organizes', 'attacking', 'going', 'chats', 'stopping']}})
        js("() => T3.readWatch()"); pg.wait_for_timeout(150)
    def session(sid, state, tid, name, since=20, ago=5, **o):
        put(sid + '.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': sid, 'state': state, 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': name, 'ask': name, 'reply': 'The round is ready.' if state == 'done' else '', 'entry': 't3-code', 'thread': tid,
            'at': (now if state == 'done' else js('() => Date.now()')) - int(ago * M), 'since': js('() => Date.now()') - int(since * M), 'started': now - 90 * M, **o})
    settle = lambda: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(250))
    clear = lambda: js("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/(send|organize)-/.test(k)) window.__sub.delete(k); window.__opened.length = 0; }")
    asked = lambda what: js("w => [...window.__sub].filter(([k]) => k.startsWith('t3/' + w + '-')).map(([, f]) => JSON.parse(f.text))", what)
    toast = lambda: js("() => { const t = document.querySelector('#toast'); return t.classList.contains('show') ? [t.textContent, [...t.querySelectorAll('.toast-act')].map(b => b.textContent)] : null; }")
    undo = lambda: (js("() => document.querySelector('#toast .toast-act').click()"), pg.wait_for_timeout(200))
    rows = lambda: js(f"() => Chat._test.model('{gp}').rows.map(r => [r.key, r.kind, r.state])")
    xs = lambda: dict(js("() => [...document.querySelectorAll('#pvLeader .ch-tile')].map(t => [t.querySelector('[data-k]').dataset.k, t.querySelector('.ch-x') ? t.querySelector('.ch-x').title : ''])"))
    def pick(key): js("k => document.querySelector('#pvLeader [data-k=\"' + CSS.escape(k) + '\"]').click()", key); pg.wait_for_timeout(150)
    part = lambda root='#pvLeader': js("""r => { const e = [...document.querySelectorAll(r + ' .lc-part')].find(x => x.dataset.t === 'wizard'); if (!e) return null; const rr = e.querySelector('.rr');
      return { acts: [...e.querySelectorAll('.lc-part-acts > button')].map(b => b.textContent.trim()), says: rr && rr.querySelector('.ld-says').textContent, who: rr && rr.querySelector('.ld-name').textContent,
        qs: rr ? [...rr.querySelectorAll('.rr-q')].map(q => [q.querySelector('.rr-t').textContent, [...q.querySelectorAll('.rr-a, .rr-a > span[dir]')].pop().lastChild.textContent, q.querySelector('.rr-a').classList.contains('own')]) : [] }; }""", root)
    press = lambda name, root='#pvLeader': (js("([r, n]) => [...document.querySelectorAll(r + ' .lc-part[data-t=\"wizard\"] .lc-part-acts > button')].find(b => b.textContent.trim() === n).click()", [root, name]), pg.wait_for_timeout(250))
    line = lambda title: (js("t => [...document.querySelectorAll('#pvLeader .rr-q')].find(b => b.querySelector('.rr-t').textContent === t).click()", title), pg.wait_for_timeout(120))
    choice = lambda name: (js("n => [...document.querySelectorAll('#pvLeader .rr-opt, #pvLeader .rr-pill')].find(b => (b.querySelector('b') || b).textContent.trim() === n).click()", name), pg.wait_for_timeout(300))
    waits = lambda name: js(f"() => T3.waitsOnYou(getProject('{gp}'), {task(name)})")
    hat = lambda name: js(f"() => {{ const b = document.querySelector('.round-hat[data-task=\"' + {task(name)}.id + '\"]'); return b ? b.classList.contains('hat-open') ? 'gray' : 'teal' : ''; }}")
    news = lambda: js(f"() => News.items().filter(i => i.pid === '{gp}').map(i => i.moment)")

    def t3_files():
        chat('mcp:beds', BEDS, 5, 'The round is ready.'); chat('mcp:icons', ICONS, 6, 'The round is ready.'); chat('mcp:rem', REMIND, 7, 'The round is ready.')
        session('s-beds', 'done', 'mcp:beds', BEDS, 20, 5); session('s-icons', 'done', 'mcp:icons', ICONS, 30, 6); session('s-rem', 'done', 'mcp:rem', REMIND, 40, 7)
        for n, r in enumerate([WHOLE, PART, SMALL]): put(f'wizard-rounds/2026-12-30-r{n}.json', r)
    t3_files(); watch(); settle()
    for n, (name, tid, r) in enumerate([(BEDS, 'mcp:beds', WHOLE), (ICONS, 'mcp:icons', PART), (REMIND, 'mcp:rem', SMALL)]):
        f = f'2026-12-30-r{n}.json'
        put(f'inbox/2026-12-30-{n}.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': name, 'thread': tid, 'summary': 'A round for ' + name, 'changes': [{'do': 'add-round', 'task': name, 'file': f}, *([{'do': 'done', 'task': ICONS}] if name == ICONS else [])]})
    settle(); settle()
    js(f"() => FullView.open('{gp}')"); until(pg, "() => document.querySelectorAll('#pvLeader .ch-tile').length === 3")

    # ---------- Later: the button, what goes and what stays ----------
    ok('three conversations, a round waiting on each', [r[:2] for r in rows()] == [['t:mcp:icons', 'you'], ['t:mcp:beds', 'you'], ['t:mcp:rem', 'you']], rows())
    pick('t:mcp:beds'); q = part()
    ok(f'Later comes last on the round, from the moment it arrives, the round small until Read ({q})', q and q['acts'] == ['Wizard it', 'Read', 'Undo', 'Later'] and q['says'] is None, q)
    tip = 'Later: closes it for now. Its task keeps the hat'
    ok('the rows whose round alone waits have an x, Later; the one with a tick to give too has none', xs() == {'t:mcp:icons': '', 't:mcp:beds': tip, 't:mcp:rem': tip}, xs())
    ok('its task is yellow, with its gray hat', waits(BEDS) and hat(BEDS) == 'gray', [waits(BEDS), hat(BEDS)])
    clear(); before = news(); press('Later')
    ok('Later takes its conversation out of the panel, the next one in its place', [r[0] for r in rows()] == ['t:mcp:icons', 't:mcp:rem'] and js(f"() => Chat._test.model('{gp}').on") == 't:mcp:rem', [rows(), js(f"() => Chat._test.model('{gp}').on")])
    t = toast(); ok(f'the leader says it, with Undo ({t})', t and 'For later: ' + BEDS + '. Its hat stays on the task.' in t[0] and t[1] == ['Undo'], t)
    ok('its task is a plain row again, the gray hat still on it', not waits(BEDS) and hat(BEDS) == 'gray' and js(f"() => !document.querySelector('li.task[data-id=\"' + {task(BEDS)}.id + '\"]').classList.contains('t3-waits')"), [waits(BEDS), hat(BEDS)])
    ok('nothing of it waits in News', len(news()) < len(before), [before, news()])
    d = asked('organize'); ok(f'its T3 thread is asked to settle ({[x["settle"] for x in d]})', len(d) == 1 and d[0]['settle'] == ['mcp:beds'], d)
    clear(); undo()
    ok('Undo brings it back whole, its task waiting again', [r[:2] for r in rows()] == [['t:mcp:icons', 'you'], ['t:mcp:beds', 'you'], ['t:mcp:rem', 'you']] and waits(BEDS) and sorted(news()) == sorted(before), [rows(), news()])
    ok('and its thread is made active again', [x['unsettle'] for x in asked('organize')] == [['mcp:beds']], asked('organize'))
    watch(beds={'settled': True, 'ago': 0})
    ok('T3 settling it a moment after Undo leaves it no more', len(rows()) == 3, rows())

    # ---------- the x, a reload, and the way back ----------
    js("() => document.querySelector('#pvLeader [data-x=\"t:mcp:beds\"]').click()"); pg.wait_for_timeout(200)
    ok('the x on its row does the same', [r[0] for r in rows()] == ['t:mcp:icons', 't:mcp:rem'] and toast()[0].endswith('Its hat stays on the task.Undo') or 'For later: ' in toast()[0], [rows(), toast()])
    pick('t:mcp:icons'); press('Later')
    ok('a conversation with a tick to give too keeps the tick, the round gone from it', [r for r in rows() if r[0] == 't:mcp:icons'] == [['t:mcp:icons', 'you', 'Tick it off?']] and part() is None, rows())
    undo()
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    pg.reload(); pg.wait_for_function("() => typeof RoundRead !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=200); pg.wait_for_timeout(700)
    js("() => News._test.typeMs(0)"); connect(); t3_files(); settle(); watch(beds={'settled': True}); settle()
    js(f"() => FullView.open('{gp}')"); until(pg, "() => document.querySelectorAll('#pvLeader .ch-tile').length >= 2")
    ok('after a reload it is still out of the way', 't:mcp:beds' not in [r[0] for r in rows()] and not waits(BEDS), rows())
    js(f"() => document.querySelector('li.task[data-id=\"' + {task(BEDS)}.id + '\"] .t3-open').click()"); pg.wait_for_timeout(300)
    q = part('.ch-full')
    ok(f'the small T3 on its task opens it again, its round there to read and answer with no Later, and nothing back in Needs you ({q})', q and q['acts'] == ['Wizard it', 'Read'] and dict((r[0], r[1]) for r in rows())['t:mcp:beds'] == 'news' and not waits(BEDS), [q, rows()])
    clear(); pg.click('#chText-full'); pg.keyboard.type('Let us go on with this.'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok('a word written in it brings it back', waits(BEDS) and js(f"() => !News.isLater({task(BEDS)})") and any('Later' in a for a in [part('.ch-full')['acts']]), part('.ch-full'))
    large(pg); clear()
    js("() => Chat._test.forget()"); js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(200)

    # an answer saved by the wizard
    pick('t:mcp:rem'); press('Later'); ok('left for later again, for the wizard to bring back', 't:mcp:rem' not in [r[0] for r in rows()], rows())
    put('wizard-rounds/2026-12-30-r2.json', {'meta': {'tool': 'decision-wizard', 'wizard_title': 'Reminders, Round 1', 'total': 1, 'answered': 1, 'open': 0}, 'answers': [{'id': 'A1', 'issue': 'The hour', 'status': 'picked', 'answer': 'Evening'}], 'round': SMALL})
    settle(); until(pg, f"() => !News.isLater({task(REMIND)})", 9000); pg.wait_for_timeout(300)
    ok('a question answered in the wizard brings it back, its answers in', [r for r in rows() if r[0] == 't:mcp:rem'] == [['t:mcp:rem', 'you', 'Your answers are in']], rows())

    # ---------- settled in T3 himself ----------
    js("() => document.querySelector('#toast').classList.remove('show')")
    watch(rem={'settled': True, 'ago': -1}); pg.wait_for_timeout(200)
    ok('settling it in T3 leaves it for later here, with nothing said', js(f"() => News.isLater({task(REMIND)})") and not waits(REMIND) and not (toast() and 'For later' in toast()[0]), [rows(), toast()])
    session('s-rem', 'working', 'mcp:rem', REMIND, -0.1, -0.1); watch(rem={'status': 'running', 'ago': 0}); settle()
    ok('and going on with it there brings it back', js(f"() => !News.isLater({task(REMIND)})"), rows())
    session('s-rem', 'done', 'mcp:rem', REMIND, 1, 0); watch(); settle()

    # ---------- a running attack has no Later (A3) ----------
    js(f"() => {{ window.__has = Attack.has; Attack.has = t => !!t && t.text === {json.dumps(BEDS)}; Chat.refresh(); }}"); pick('t:mcp:beds')
    ok(f'a task in a running attack has no Later, and no x ({part()["acts"]})', 'Later' not in part()['acts'] and xs()['t:mcp:beds'] == '', [part(), xs()])
    js("() => { Attack.has = window.__has; Chat.refresh(); }"); pg.wait_for_timeout(100)

    # ---------- Read: the round in its place, Quill talking ----------
    js("() => { window.__said = []; const say = Sound.say; Sound.say = (who, ...a) => { window.__said.push(who); return say(who, ...a); }; News._test.typeMs(26); }")
    press('Read'); q = part()
    typing = js("() => [document.querySelector('#rrSay-mid').classList.contains('typing'), document.querySelector('#rrFace-mid').classList.contains('talking')]")
    ok(f'Read opens it there, whoever holds wizard rounds on it, his line typing out as he talks ({q["who"]}, {typing})', q['who'] == 'Quill' and typing == [True, True], [q, typing])
    ok('in his own voice', js("() => window.__said") == ['ld:quill'], js("() => window.__said"))
    until(pg, "() => !document.querySelector('#rrSay-mid').classList.contains('typing')", 6000); q = part()
    ok(f'he says how many questions there are and what Claude picks ({q["says"]})', q['says'] == 'Three questions for you. Claude has a pick for each. One press takes them, or change any you like.', q)
    ok('each question with Claude\'s pick, a follow-up of the pick under it, a table\'s rows counted', q['qs'] == [['Bed layout', 'A grid', False], ['Grid size', 'Small', False], ['Turning', '90 degrees', False], ['The parts', 'Build it (1), Leave it out (1)', False]], q['qs'])
    ok(f'and one press for all of them ({q["acts"]})', q['acts'][:3] == ['Wizard it', 'Go with Claude’s picks', 'Show less'] and q['acts'][-1] == 'Later', q['acts'])
    pg.screenshot(path=str(SH / '1450-read-open.png'))
    js("() => Chat.refresh()"); pg.wait_for_timeout(100)
    ok('drawn again, he does not start over', js("() => window.__said.length") == 1 and js("() => !document.querySelector('#rrSay-mid').classList.contains('typing')"))
    js("() => News._test.typeMs(0)")

    # ---------- answering there ----------
    line('Bed layout')
    more = js("() => { const m = document.querySelector('#pvLeader .rr-more'); return [m.querySelector('.rr-ask').textContent, m.querySelector('.rr-why').textContent, [...m.querySelectorAll('.rr-opt b')].map(b => b.textContent), [...m.querySelectorAll('.rr-opt')].map(b => !b.querySelector('.rr-hat').classList.contains('no'))]; }")
    ok(f'a line opens on the question, why Claude picks it and the choices, his hat on Claude\'s ({more})', more == ['How should the beds be laid out?', 'Claude: a grid snaps.', ['A grid', 'Three rows'], [True, False]], more)
    choice('Three rows'); until(pg, "() => (JSON.parse(window.__sub.get('wizard-rounds/2026-12-30-r0.json').text).answers || []).length", 4000)
    q = part(); f = file('wizard-rounds/2026-12-30-r0.json'); a1 = f['answers'][0]
    ok('a click answers it, its follow-up gone with the pick that asked it', q['qs'][:2] == [['Bed layout', 'Three rows', True], ['Turning', '90 degrees', False]] and q['says'].startswith('One of three answered, two to go.'), q)
    ok('the answer goes into the round\'s file as the wizard writes its own', a1 == {'id': 'A1', 'section': 'Beds', 'issue': 'Bed layout', 'question': 'How should the beds be laid out?', 'status': 'picked', 'answer': 'Three rows', 'followups': [{'id': 'A1a', 'issue': 'Grid size', 'question': 'How big is a square?', 'status': 'not_needed', 'answer': ''}]}
       and [f['meta'][k] for k in ['tool', 'wizard_title', 'total', 'answered', 'open']] == ['decision-wizard', 'Beds, Round 1', 3, 1, 2] and f['round']['config']['title'] == 'Beds, Round 1' and f['answers'][2]['total_items'] == 2, f)
    pg.screenshot(path=str(SH / '1451-read-question.png'))
    ok('Done Answering is there once something is answered', 'Done Answering' in q['acts'], q['acts'])
    choice('Three rows'); ok('a click on his own answer takes it off', part()['qs'][0] == ['Bed layout', 'A grid', False], part()['qs'])
    # the wizard saved another answer meanwhile
    f = file('wizard-rounds/2026-12-30-r0.json'); f['answers'][1] = {'id': 'B1', 'section': 'Beds', 'issue': 'Turning', 'question': 'How far does a bed turn?', 'status': 'picked', 'answer': 45, 'unit': 'degrees', 'comment': 'half turns are enough'}
    put('wizard-rounds/2026-12-30-r0.json', f)
    line('The parts')
    pg.screenshot(path=str(SH / '1453-read-table.png'))
    choice('Build it'); pg.wait_for_timeout(400); f = file('wizard-rounds/2026-12-30-r0.json')
    ok('an answer the wizard saved meanwhile is kept, with its note', f['answers'][1]['answer'] == 45 and f['answers'][1]['comment'] == 'half turns are enough' and f['answers'][2]['items'][0]['answer'] == 'Build it' and ['Turning', '45 degrees', True] in part()['qs'], [part()['qs'], f['answers']])

    # ---------- Claude's picks for the rest, which ends the round ----------
    clear(); press('Go with Claude’s picks'); pg.wait_for_timeout(400); f = file('wizard-rounds/2026-12-30-r0.json')
    ok('one press answers what is open with Claude\'s picks, his own answers kept', f['meta']['answered'] == 3 and f['answers'][0]['answer'] == 'A grid' and f['answers'][0]['followups'][0]['answer'] == 'Small' and f['answers'][1]['answer'] == 45 and [x['answer'] for x in f['answers'][2]['items']] == ['Build it', 'Leave it out'], f['answers'])
    d = asked('send'); ok('and tells Claude he is done, in its conversation', len(d) == 1 and d[0]['message'] == 'done' and d[0]['thread'] == 'mcp:beds', d)
    ok('the round goes from Needs you, its hat teal', js(f"() => News.roundDone({task(BEDS)})") and hat(BEDS) == 'teal' and dict((r[0], r[1]) for r in rows()).get('t:mcp:beds') != 'you', [rows(), hat(BEDS)])

    # ---------- a round Claude has no pick for all of ----------
    clear(); pick('t:mcp:icons'); press('Read'); q = part()
    ok(f'where Claude has no pick, the line says it is his ({q["says"]})', q['says'] == 'Two questions for you. Claude has a pick for one. The other one is yours.' and q['qs'][1] == ['The first plant', 'only you know', False] and 'Take Claude’s picks' in q['acts'], q)
    press('Take Claude’s picks'); q = part(); pg.wait_for_timeout(200)
    ok('one press takes the one there is, the other left open for the wizard, and nothing is sent', q['qs'] == [['Icon size', '16 px', True], ['The first plant', 'only you know', False]] and asked('send') == [] and 'Done Answering' in q['acts'] and 'Take Claude’s picks' not in q['acts'], [q, asked('send')])
    press('Show less'); ok('Show less puts the questions away', part()['says'] is None and 'Read' in part()['acts'], part())

    # ---------- from the map: Read opens the conversation large, on the round ----------
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); js(f"() => {{ FullView.close(); MapView.select('{gp}'); News._test.whole(true); Bubble.refresh(); }}"); pg.wait_for_timeout(400)
    acts = js("() => [...document.querySelectorAll('#bubble .lc-part .ld-acts button, #bubble .ld-acts button')].map(b => b.textContent.trim())")
    ok(f'on the map\'s card there is no Later (M1, 6) ({acts})', 'Read' in acts and 'Later' not in acts, acts)
    js("() => document.querySelector('#bubble .ld-round-read').click()"); pg.wait_for_timeout(400); q = part('.ch-full')
    ok('Read there opens the conversation large, on the round being read', js("() => Chat.isFull()") and q and q['who'] == 'Quill', q)
    pg.screenshot(path=str(SH / '1452-read-large.png'))
    large(pg)
    b.close()

print('PASS no console errors' if not errors else 'FAIL no console errors  (got ' + repr(errors[:6]) + ')')
