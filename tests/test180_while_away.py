"""While you were away (The Secretary, Round 1, D1): back in the city after two hours or more, one bubble from your secretary
in place of the others, then the list in her panel: where to pick up, what is finished, what to keep an eye on. His note
on it: "I should be able to click the tasks to view them." Nothing to say, and there is no bubble and no list."""
import datetime, json
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, SOME, TEST_CITY, open_settings, close_settings, until

errors = []
NOON = datetime.datetime.combine(datetime.date.today(), datetime.time(12, 27))
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:900] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
KEEP = (ROOT / 'tests' / 'test181_news_opening.py').read_text(encoding='utf-8').split('KEEP = """', 1)[1].split('"""', 1)[0]      # the fake folder kept over a reload, its first read half a second late
# A hand on the mouse while the page still loads, before the city is read
EARLY = """document.addEventListener('DOMContentLoaded', () => { for (const x of [10, 60, 120]) document.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, screenX: x, screenY: 300 })); });"""
OPENED = """window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web[+]dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
GARDEN, HALL, DESK = 'C:\\Work\\Garden planner', 'C:\\Work\\City', 'C:\\Users\\x\\AppData\\Local\\Nullovation City\\secretary'
SONNET = {'provider': 'claudeAgent', 'model': 'claude-sonnet-5-6', 'effort': 'medium', 'ultracode': False}
MODELS = [{'provider': 'claudeAgent', 'id': i, 'label': 'Claude ' + n, 'efforts': ['low', 'medium', 'high'], 'effort': 'medium', 'ultracode': False} for i, n in [('claude-opus-5-6', 'Opus 5.6'), ('claude-sonnet-5-6', 'Sonnet 5.6')]]
ASK = {'request': 'req-1', 'questions': [{'id': 'q1', 'header': 'Reminders', 'question': 'When should it ring?', 'multi': False, 'custom': True, 'options': [{'label': 'Morning', 'description': ''}, {'label': 'Evening', 'description': ''}]}]}
BEDS, ICONS, PLAN, REMIND, FOUNTAIN, SKILL, BUG = 'Draw the beds on a grid', 'Add plant icons', 'Save a plan as a file', 'Tune the watering reminders', 'Draw the fountain', 'Build the block art skill', 'The green box that stays'
M, H = 60_000, 3_600_000
# A night in the garden: an attack merged three tasks, one conversation asks, one is back, two rounds came, Claude says
# one task is done, and something was asked for the evening before that nobody is on. Two calls and a phone are late.
NIGHT = """([gp, nc, garden, hall]) => {
  const at = Date.now(), H = 3600e3, g = getProject(gp), c = getProject(nc), T = (p, n) => p.todos.find(t => t.text === n), day = n => ymd(at + n * 864e5);
  const mk = (p, text, o = {}) => { const t = { ...JSON.parse(JSON.stringify(p.todos.find(x => !x.done && !x.round))), id: uid('t'), text, threads: [], ...o }; p.todos.push(t); return t; };
  g.links.push({ id: uid('l'), label: '', url: garden, icon: 'folder', shortcut: true }); c.links.push({ id: uid('l'), label: '', url: hall, icon: 'folder', shortcut: true });
  const rosa = blankLeader({ name: 'Rosa Field', role: 'Head Gardener', color: '#7FD6B5' }), talal = blankLeader({ name: 'Talal Nour', role: 'Mayor', color: '#B58CFF' });
  DB.leaders.push(rosa, talal); g.leader = rosa.id; c.leader = talal.id;
  const th = (id, title) => [{ id, env: 'env-1', agent: 'Opus 5.6', effort: 'high', kind: 'build', title, at: at - 20 * H, last: at - 2 * H }];
  T(g, 'Tune the watering reminders').threads = th('mcp:ask', 'Tune the watering reminders');
  const f = mk(g, 'Draw the fountain'); f.threads = th('mcp:fountain', f.text);
  g.attacks = [{ id: 'amy1', at: at - 9 * H, folder: garden, tasks: ['Draw the beds on a grid', 'Add plant icons', 'Save a plan as a file'].map((n, i) => ({ id: T(g, n).id, key: 'k' + i, title: n, branch: 'attack/' + i, ra: '', merged: at - [7.1, 6.3, 5.6][i] * H, version: '1.0.' + i })), end: at - 5.5 * H }];
  const round = (title, n, ago) => ({ ...makeRound({ round: { config: { title }, questions: Array.from({ length: n }, (x, i) => ({ id: 'A' + (i + 1), title: 'A' + (i + 1), question: 'This?', options: ['Yes', 'No'] })) }, answers: null }, title + '.json'), at: at - ago * H });
  mk(g, 'Choose the colors of the beds').round = round('The colors of the beds, Round 1', 6, 3);
  T(c, 'Round 3: decide the block art loop').round = round('Block art, Round 3', 2, 6);
  mk(c, 'Call Mom', { due: day(0) }); mk(c, 'Call Asem', { due: day(-1) }); mk(c, 'Call Razan', { due: day(-5) }); mk(g, 'Sync the phone', { due: day(-12) });
  mk(c, 'The green box that stays', { threads: [{ id: 'mcp:old', env: 'env-1', agent: '', effort: '', kind: 'added', title: 'Look at the wizard', at: at - 11 * H, last: at - 11 * H }] });
  persistNow(); Leaders.refreshAll(); }"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def city(w=1920, h=1000, extra='', more=(), **kw):
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, **kw)
        ctx.clock.install(time=NOON)
        ctx.add_init_script(TEST_CITY)
        ctx.add_init_script("try { if (!sessionStorage.getItem('nc-180')) { sessionStorage.setItem('nc-180', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0']]) localStorage.setItem('nullovation-city:' + k, v); " + extra + " } } catch (e) {}")
        ctx.add_init_script("try { const n = +sessionStorage.getItem('nc-gone'); if (n) { sessionStorage.removeItem('nc-gone'); localStorage.setItem('nullovation-city:lastHere', String(Date.now() - n * 3600e3)); } } catch (e) {}")      # closed for n hours before this load
        for s in (FAKE, OPENED, *more): ctx.add_init_script(s)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE)
        pg.wait_for_function("() => typeof Chat !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=200)
        pg.wait_for_timeout(500)
        return ctx, pg
    ctx, pg = city()
    js = pg.evaluate
    now = js('() => Date.now()')
    gp, hall = js("() => ['Garden planner', 'Nullovation City'].map(n => DB.projects.find(p => p.name === n).id)")
    def put(path, doc, t=0): js("([k, v, t]) => { if (k.includes('/')) window.__sub.set(k, { text: JSON.stringify(v), t: t || Date.now() + (window.__ct++) }); else window.__put(k, v); }", [path, doc, t])
    def thread(tid, title, status='completed', ago=1, folder=GARDEN, **o):
        return {'id': tid, 'env': 'env-1', 'title': title, 'status': status, 'folder': folder, 'model': 'claude-opus-5-6', 'updated': now - int(ago * M), 'created': now - 1200 * M, 'background': 0, 'last': {'text': '', 'more': False, 'at': now - int(ago * M)}, 'asks': [], 'approval': False, 'settled': False, **o}
    def watch(threads):
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1', 'threads': threads, 'models': MODELS, 'defaults': {'global': SONNET, 'projects': []},
            **{k: 1 for k in ['organizes', 'attacking', 'going', 'letting', 'tuning', 'using', 'reviewing', 'several', 'ultracode', 'committing', 'readFirst', 'waving', 'stopping', 'answering', 'chats', 'files', 'sendsLater']}, 'secretary': {'folder': DESK, 'key': 'held'}})
        js("() => T3.readWatch()"); pg.wait_for_timeout(100)
    def said(sid, state, tid, name='', since=5, ago=1, **o):
        return (sid + '.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': sid, 'state': state, 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': name, 'ask': name, 'reply': '', 'entry': 't3-code', 'thread': tid, 'at': now - int(ago * M), 'since': now - int(since * M), 'started': now - 1200 * M, **o})
    session = lambda *a, **o: put(*said(*a, **o))
    settle = lambda: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(200))
    def move():
        """a hand on the mouse"""
        for x in (700, 730, 760): pg.mouse.move(x, 420); pg.wait_for_timeout(30)
    away = lambda h: js("h => Away._test.back(h * 3600e3)", h)
    cur = lambda: js("() => Away._test.cur()")
    shown = lambda: js("() => [Away.isShowing(), News.isShowing(), Gus.isSaying(), Proxima.isSaying()]")
    bubble = lambda most=9000: until(pg, "() => Away.isShowing()", most)
    count = lambda: js("() => { const b = document.querySelector('#btnSide .sp-bn'); return b ? +b.textContent : 0; }")
    rows = lambda: js("""() => [...document.querySelectorAll('#sidePanel .sp-sec')].map(s => [...s.querySelectorAll('.sp-row')].map(r => { const b = r.querySelector(':scope > button'), d = r.querySelector(':scope > .sp-did');
      return [r.querySelector('.sp-row-t > :first-child').innerText.trim(), b ? b.id.replace(/^sp([A-Z]|Start)[-\\w]*?-?(go|Start)?$/, '$2') || b.id : d ? 'did' : '']; }))""")
    names = lambda i: js("i => [...document.querySelectorAll('#sidePanel .sp-sec')][i] ? [...[...document.querySelectorAll('#sidePanel .sp-sec')][i].querySelectorAll('.sp-row')].map(r => r.querySelector('.sp-row-t > :first-child').innerText.trim()) : null", i)
    act = lambda i, n: js("([i, n]) => { const r = [...[...document.querySelectorAll('#sidePanel .sp-sec')][i].querySelectorAll('.sp-row')][n], b = r.querySelector(':scope > button'), d = r.querySelector(':scope > .sp-did'); return b ? 'button' : d ? 'did' : ''; }", [i, n])
    done = lambda: js("() => DB.projects.flatMap(p => p.todos.filter(t => t.done).map(t => t.text)).sort()")

    # ---------- a day with nothing to say ----------
    move(); away(1.9); move(); pg.wait_for_timeout(150)
    ok('under two hours is not away', cur() is None and not js("() => Away.isShowing()"), cur())
    away(5); move(); until(pg, "() => !Away._test.cur()", 14000); pg.wait_for_timeout(200)
    ok('after five hours with nothing to say: no bubble, no list, nothing on her button', not js("() => Away.isShowing()") and js("() => Secretary._test.store().own") == [] and count() == 0, js("() => Secretary._test.store().own"))
    say = lambda *a: js("a => Away._test.sayOf(...a)", list(a)); W = lambda n: js("n => countWord(n)", n)
    s = say(0, 9 * H, 8, 0, 2, 0).lower()
    ok('her words count the hours, the tasks and the rounds, and leave out what there is none of', all(W(n) in s for n in (9, 8, 2)) and len(s) < 90 and W(3) in say(0, 3 * 24 * H, 1, 0, 0, 0).lower(), s)
    span = [js("([a, b]) => { const d = new Date(); d.setHours(0, 0, 0, 0); return Away._test.hours(+d + a * 6e4, +d + b * 6e4); }", x) for x in ([318, 410], [-20, 410], [318, 318])]
    ok(f'hours read as one span, AM or PM said once where both are the same ({span})', span[0].count('M') == 1 and span[1].count('M') == 2 and span[2].count('M') == 1, span)

    # ---------- a night with plenty ----------
    js(NIGHT, [gp, hall, GARDEN, HALL])
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    session('s-ask', 'waiting', 'mcp:ask', REMIND, 200, 150, wait='question'); session('s-fountain', 'done', 'mcp:fountain', FOUNTAIN, 400, 290, reply='The fountain is drawn.')
    T3S = [thread('mcp:ask', REMIND, 'waiting', 150, asks=[ASK]), thread('mcp:fountain', FOUNTAIN, ago=290)]
    watch(T3S); put('inbox/a.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Nullovation City', 'task': SKILL, 'thread': 'mcp:skill', 'summary': 'Built.', 'changes': [{'do': 'done', 'task': SKILL}]}, now - 190 * M)
    settle(); settle(); until(pg, "() => News.isShowing()", 6000)
    ok('(a leader has something to say by itself)', js("() => News.isShowing()"))
    away(9.25); move(); hold = js("() => [Away.holds(), Hold.why && Hold.why()]")
    ok('back after nine hours: no other bubble opens by itself while she looks what came', hold[0] is True, hold)
    ok('then one bubble from her, in place of the others', bubble() and shown() == [True, False, False, False], [cur(), shown()])
    t = js("() => document.querySelector('#spSayText').textContent").lower()
    ok('with how long, what is finished, and what waits', all(W(n) in t for n in (9, 4, 2)), t)
    ok('from your secretary, with two buttons and no count on her own while it is open', js("() => document.querySelectorAll('#spSay .ld-acts button').length") == 2 and js("() => document.querySelector('#spSay .ld-name').textContent") == 'Proxima Pace' and count() == 0, count())
    until(pg, f"() => {{ const e = document.querySelector('#spSayText'); return e && !e.querySelector('.ty, .typing') && e.innerText.toLowerCase().length >= {len(t) - 2}; }}", 6000); pg.screenshot(path=str(SH / '1800-her-bubble.png'))
    pg.click('#spLater'); pg.wait_for_timeout(600)
    ok('Later leaves what waits for you as the count on her button, where the focus goes', not js("() => Away.isShowing()") and count() == 4 and js("() => document.activeElement.id") == 'btnSide', [count(), js("() => document.activeElement.id")])
    move(); pg.wait_for_timeout(300)
    ok('and she does not say it twice', not js("() => Away.isShowing()") and cur() is None)
    pg.wait_for_timeout(900)
    ok('nor do the others open what she told: it waits in News', shown() == [False] * 4 and js("() => document.querySelectorAll('#newsList .news-tile').length") > 0, shown())

    # ---------- the list ----------
    js("() => document.activeElement.blur()"); pg.keyboard.press('Backquote'); until(pg, "() => !!document.querySelector('#sidePanel .sp-away')", 3000); pg.wait_for_timeout(250)
    ok('her key opens on the list, and the count goes', js("() => Chat.at('secretary')").startswith('o:') and count() == 0, [js("() => Chat.at('secretary')"), count()])
    ok('first where to pick up: what asks you, the rounds that came, the newest first, and the last thing you asked for that nobody is on', names(0) == [REMIND, 'The colors of the beds, Round 1', 'Block art, Round 3', BUG], names(0))
    n1 = names(1)
    ok('then what is finished: a row for each building with several, the one with the most first, one alone by its name, and what was handed back', len(n1) == 3 and '3' in n1[0] and 'Garden planner' in n1[0] and n1[1:] == [SKILL, FOUNTAIN], n1)
    ok('then what to keep an eye on: due today before late, a row for each building', [x.split(',')[0] for x in names(2)] == ['Call Mom', 'Sync the phone'] and all(x in js("() => document.querySelectorAll('#sidePanel .sp-sec')[2].innerText") for x in ('Call Asem', 'Call Razan')), names(2))
    ok('a button on each', all(act(i, n) == 'button' for i, k in ((0, 4), (1, 3), (2, 2)) for n in range(k)), [[act(i, n) for n in range(k)] for i, k in ((0, 4), (1, 3), (2, 2))])
    js("() => document.querySelector('#spD0').click()"); pg.wait_for_timeout(120)
    times = js("() => [...document.querySelectorAll('#sidePanel .sp-names li')].map(l => [l.querySelector('time').textContent, l.querySelector('a').textContent])")
    ok('a row with several opens to each of them, in the order they were merged', [x[1] for x in times] == [BEDS, ICONS, PLAN] and all(x[0].endswith('AM') for x in times), times)
    pg.screenshot(path=str(SH / '1801-the-list.png'))

    # "I should be able to click the tasks to view them"
    js("() => { window.__went = []; const a = FullView.openTask, c = Chat.openThread; FullView.openTask = (pid, tid, ...r) => { window.__went.push(getProject(pid).todos.find(t => t.id === tid).text); return window.__real ? a(pid, tid, ...r) : undefined; }; Chat.openThread = (p, th) => { window.__went.push(th.id); }; }")
    links = js("() => { const as = [...document.querySelectorAll('#sidePanel .sp-away .sp-a')]; window.__went.length = 0; for (const a of as) a.click(); return [as.length, window.__went]; }")
    ok(f'every task in it opens with a click on its name ({links[0]})', links[0] == len(links[1]) == 13 and set(links[1]) == {REMIND, 'Choose the colors of the beds', 'Round 3: decide the block art loop', BUG, BEDS, ICONS, PLAN, SKILL, FOUNTAIN, 'Call Mom', 'Call Asem', 'Call Razan', 'Sync the phone'}, links)
    js("() => { window.__went.length = 0; window.__real = true; document.querySelector('#spN0-go').click(); }"); pg.wait_for_timeout(80)
    ok('and what asks you opens its conversation with its button', js("() => window.__went") == ['mcp:ask'], js("() => window.__went"))
    pg.click('#spD0-0'); until(pg, "() => { const s = document.querySelector('#pvSide'); return FullView.isOpen() && !!s && !s.hidden; }", 3000); pg.wait_for_timeout(200)
    ok('beside her, with the list still there', js("() => Secretary.isOpen() && !!document.querySelector('#sidePanel .sp-away')") and js("() => document.querySelector('#pv').getBoundingClientRect().right <= document.querySelector('#sidePanel').getBoundingClientRect().left + 1"))
    js("() => document.querySelector('#pvSide').focus && document.querySelector('#pvSide').focus()"); pg.keyboard.press('Escape'); pg.wait_for_timeout(200); js("() => { FullView.close(); MapView.deselect(); }"); pg.wait_for_timeout(200)

    # ---------- acting on it ----------
    js("() => document.querySelector('#spD0-go').click()"); pg.wait_for_timeout(250)
    ok('Tick all ticks every one of them, one opened and closed with Esc just before too', done() == sorted([BEDS, ICONS, PLAN]) and act(1, 0) == 'did', [done(), act(1, 0)])
    ok('with one Undo for all', js("() => [...document.querySelectorAll('#toast .toast-act')].length") == 1)
    js("() => document.querySelector('#toast .toast-act').click()"); pg.wait_for_timeout(250)
    ok('which brings every one back', done() == [] and act(1, 0) == 'button', [done(), act(1, 0)])
    js(f"() => {{ const p = getProject('{gp}'); tickTask(p, p.todos.find(t => t.text === {json.dumps(ICONS)})); changed(p); Chat.refresh(); }}"); pg.wait_for_timeout(150)
    off = js("() => [...document.querySelectorAll('#sidePanel .sp-names li')].map(l => l.classList.contains('off'))")
    ok('one ticked somewhere else says so here, and the button is for the rest', off == [False, True, False] and '2' in js("() => document.querySelector('#spD0-go').textContent"), [off, js("() => document.querySelector('#spD0-go').textContent")])
    js(f"""() => {{ const p = getProject('{hall}'), t = p.todos.find(x => x.round); t.round.a = {{ meta: {{ tool: 'decision-wizard', wizard_title: t.round.title, answered: 2, total: 2 }}, answers: [{{ id: 'A1', answer: 'Yes' }}, {{ id: 'A2', answer: 'No' }}] }}; changed(p); Chat.refresh(); }}"""); pg.wait_for_timeout(150)
    ok('a round answered meanwhile says so, and its button goes', act(0, 2) == 'did' and act(0, 1) == 'button', [act(0, n) for n in range(4)])
    js("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/send-/.test(k)) window.__sub.delete(k); document.querySelector('#spStart-N3').click(); }"); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); pg.wait_for_timeout(120)
    d = js("() => [...window.__sub].filter(([k]) => k.startsWith('t3/send-')).map(([, f]) => JSON.parse(f.text))")
    ok('Start on it sends the last thing you asked for to its building, and the row says it is on its way', len(d) == 1 and d[0]['project'] == 'Nullovation City' and BUG in d[0]['message'] and act(0, 3) == 'did', [d, act(0, 3)])
    js("() => document.querySelector('#spAwayX').click()"); pg.wait_for_timeout(150)
    ok('the x closes it for a new talk, and it stays among her conversations', js("() => Chat.at('secretary')") in ('new', None) and js("() => Chat.rows('secretary').filter(r => r.key.startsWith('o:')).length") == 1, js("() => [Chat.at('secretary'), Chat.rows('secretary').map(r => r.key)]"))

    # ---------- with her panel open, in Quiet, at work, and once more later ----------
    js("() => { const k = 'nullovation-city:secretary', s = JSON.parse(localStorage.getItem(k)); s.own = []; localStorage.setItem(k, JSON.stringify(s)); }")
    away(9.25); move(); until(pg, "() => !!document.querySelector('#sidePanel .sp-away')", 9000)
    ok('with her panel open and nothing going on in it, the list shows there, with no bubble', js("() => !!document.querySelector('#sidePanel .sp-away') && !Away.isShowing()"))
    js("() => Secretary.close()"); pg.wait_for_timeout(300)
    js("() => News.quiet ? News.quiet(true) : document.querySelector('#newsQuiet').click()"); pg.wait_for_timeout(100); quiet = js("() => Hold.quiet()"); away(9.25); move(); until(pg, "() => !Away._test.cur()", 14000); pg.wait_for_timeout(200)
    ok('in Quiet she says nothing by herself: the count on her button does', quiet and not js("() => Away.isShowing()") and count() == 2, [quiet, count()])
    js("() => News.quiet ? News.quiet(false) : document.querySelector('#newsQuiet').click()"); pg.wait_for_timeout(100)
    js("() => { MapView.deselect(); document.querySelector('#search').focus(); document.querySelector('#search').value = 'beds'; document.querySelector('#search').dispatchEvent(new Event('input')); }")
    away(9.25); pg.keyboard.type('x'); until(pg, "() => { const c = Away._test.cur(); return c && c.stage === 'ready'; }", 14000); pg.wait_for_timeout(700)
    ok('while you are typing she waits for a break', not js("() => Away.isShowing()") and js("() => !!Away._test.cur()"), [cur(), js("() => Hold.doing()")])
    js("() => { const s = document.querySelector('#search'); s.value = ''; s.dispatchEvent(new Event('input')); s.blur(); }"); got = bubble(12000)
    ok('then it comes', got, [cur(), js("() => [Hold.doing(), sayRoom(), News.isHeld()]")])
    pg.click('#spShow'); until(pg, "() => !!document.querySelector('#sidePanel .sp-away')", 3000)
    ok('Show me opens the list', js("() => Secretary.isOpen() && !Away.isShowing() && !!document.querySelector('#sidePanel .sp-away')"))
    js("() => Secretary.close()"); pg.wait_for_timeout(250)
    js("() => { const k = 'nullovation-city:secretary', s = JSON.parse(localStorage.getItem(k)); for (const x of s.own) x.at -= 17 * 3600e3; localStorage.setItem(k, JSON.stringify(s)); window.dispatchEvent(new StorageEvent('storage', { key: k })); }"); pg.wait_for_timeout(120)
    ok('the next day it is gone by itself', js("() => Chat.rows('secretary').filter(r => r.key.startsWith('o:')).length") == 0)

    # ---------- a city closed for hours, and another window of it ----------
    js("() => sessionStorage.setItem('nc-gone', '6')")
    pg.reload(); pg.wait_for_function("() => typeof Away !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); got = bubble(16000)
    ok('a city closed for six hours tells it as it opens', got and W(6) in js("() => document.querySelector('#spSayText').textContent").lower(), [cur(), shown()])
    js("() => document.querySelector('#spLater').click()"); pg.wait_for_timeout(200)
    away(9); js("() => localStorage.setItem('nullovation-city:lastHere', String(Date.now() - 60e3))"); move(); pg.wait_for_timeout(200)
    ok('with a hand on another window of the city a minute ago, you were not away', cur() is None, cur())
    ctx.close()

    # ---------- closed for the night, and opened with what Claude did in its folder ----------
    ctx, pg = city(more=(KEEP, EARLY)); js = pg.evaluate; now = js('() => Date.now()')
    gp, hall = js("() => ['Garden planner', 'Nullovation City'].map(n => DB.projects.find(p => p.name === n).id)")
    js(NIGHT, [gp, hall, GARDEN, HALL])
    js("async () => { window.__set({ cf: [], sub: [], perm: 'granted' }); await ClaudeWork.init(); await ClaudeWork.pollNow(); }")
    js("""async docs => { const cf = docs.map(([n, d]) => [n, { text: JSON.stringify(d), t: Date.now() }]); sessionStorage.setItem('fake-folder', JSON.stringify({ cf, sub: [], perm: 'granted' })); sessionStorage.setItem('nc-gone', '9'); persistNow(); await Store.settled(); }""",
       [said('s-ask', 'waiting', 'mcp:ask', REMIND, 200, 150, wait='question'), said('s-fountain', 'done', 'mcp:fountain', FOUNTAIN, 400, 290, reply='The fountain is drawn.')])
    pg.reload(); pg.wait_for_function("() => typeof Away !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); got = bubble(16000)
    ok('the city closed for the night tells it as it opens, a hand on the mouse while it loaded or not, and no one else does', got and shown() == [True, False, False, False], [cur(), shown()])
    own = js("() => Secretary._test.store().own.find(x => x.k === 'away') || null") or {'need': [], 'back': []}
    ok('with what its folder said, read half a second late: the one that asks, and the one that is back', [r['key'] for r in own['need'] if r['k'] == 'conv'] == ['t:mcp:ask'] and [c['key'] for g in own['back'] for c in g['cs']] == ['t:mcp:fountain'], own)
    js("() => document.querySelector('#spLater') && document.querySelector('#spLater').click()"); pg.wait_for_timeout(1500)
    ok('and after her, the leaders keep theirs in News', shown() == [False] * 4 and js("() => document.querySelectorAll('#newsList .news-tile').length") > 0, [shown(), js("() => document.querySelectorAll('#newsList .news-tile').length")])
    ctx.close()

    # ---------- a phone ----------
    ctx, pg = city(390, 800, extra=f"localStorage.setItem('nullovation-city:lastHere', String(Date.now() - 9 * {H}));", has_touch=True, is_mobile=True); js = pg.evaluate
    js(NIGHT, [js("() => DB.projects.find(p => p.name === 'Garden planner').id"), js("() => DB.projects.find(p => p.name !== 'Garden planner').id"), GARDEN, HALL]); pg.touchscreen.tap(200, 400); pg.wait_for_timeout(900)
    ok('a phone has none of it', js("() => !Away.isShowing() && !Away.holds() && !Secretary.isOpen()"))
    ctx.close()
    b.close()
ok('no console errors', not errors, errors[:5])
