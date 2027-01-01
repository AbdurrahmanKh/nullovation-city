"""Pass 175: a message that waits for its hour, in the leader's panel (his task "send the prompt after a time"; Send Later,
Round 1). The three dots hold the hours it can go at, under Queue while Claude works; what waits is one small icon with
how many, which opens a screen of all of them with Send now, Change time and an x; a row says when its message goes; one
that went late says what it was for; and ticking its task takes it back. The watcher is test174's; here it is written by
hand, with the Claude folder held in memory."""
import datetime, json
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, SOME, TEST_CITY, open_settings, close_settings, until

errors = []
NOW = datetime.datetime.combine(datetime.date.today(), datetime.time(3))      # at night: the morning is in 5 hours
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = []; window.__cmark = true;
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
GARDEN = 'C:\\Work\\Garden planner'
BEDS, ICONS = 'Draw the beds on a grid', 'Add plant icons'
M = 60_000

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.clock.install(time=NOW)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-175')) { sessionStorage.setItem('nc-175', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
    ctx.add_init_script(FAKE); ctx.add_init_script(OPENED)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof Chat !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=200)
    pg.wait_for_timeout(600)
    js = pg.evaluate
    js("() => News._test.typeMs(0)")
    now = js('() => Date.now()')
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    task = lambda name: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(name)})"
    tid = {n: js(f'() => {task(n)}.id') for n in (BEDS, ICONS)}
    js(f"""() => {{ const p = getProject('{gp}'), at = Date.now(); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Rosa Field', role: 'Head Gardener', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id;
      const th = (id, title) => [{{ id, env: 'env-1234', agent: 'Opus 5.6', effort: 'high', kind: 'build', title, at: at - 6e6, last: at - 18e5 }}];
      {task(BEDS)}.threads = th('mcp:beds', {json.dumps(BEDS)}); {task(ICONS)}.threads = th('mcp:icons', {json.dumps(ICONS)}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    def put(path, doc):
        js("([k, v]) => { if (k.includes('/')) window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) }); else window.__put(k, v); }", [path, doc])
    files = lambda head: js("h => [...window.__sub].filter(([k]) => k.startsWith('t3/' + h)).map(([k, f]) => [k, JSON.parse(f.text)])", head)
    gone = lambda k: js("k => window.__sub.delete(k)", k)
    HIGH = {'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'high', 'ultracode': False}
    def chat(t, title, items, status='completed', turn=0):
        put('t3/chats/' + t.replace(':', '_') + '.json', {'app': 'nullovation-city', 'kind': 't3-chat', 'version': 1, 'at': js('() => Date.now()'), 'id': t, 'env': 'env-1234', 'title': title, 'folder': GARDEN, 'status': status, 'updated': items[-1]['at'], 'turn': turn, 'agent': HIGH, 'items': items})
    item = lambda n, by, ago, text, **o: {'n': n, 'by': by, 'at': now - int(ago * M), 'run': 1, 'text': text, **({} if by == 'claude' else {'m': f'm{n}', 'read': True}), **o}
    thread = lambda t, title, status='completed', ago=20, **o: {'id': t, 'env': 'env-1234', 'title': title, 'status': status, 'folder': GARDEN, 'model': 'claude-opus-5-6', 'updated': now - int(ago * M), 'created': now - 90 * M, 'background': 0, 'last': {'text': 'x', 'more': False, 'at': now - int(ago * M)}, 'asks': [], 'approval': False, **o}
    BASE = {k: 1 for k in ['organizes', 'attacking', 'going', 'letting', 'trying', 'tuning', 'using', 'reviewing', 'several', 'ultracode', 'committing', 'readFirst', 'waving', 'stopping', 'answering', 'chats', 'files', 'sendsLater']}
    later, sent, busy = [], [], False                                          # what the watcher holds
    def watch(**o):
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1234',
            'threads': [thread('mcp:beds', BEDS, 'running' if busy else 'completed', 0 if busy else 20), thread('mcp:icons', ICONS, ago=50)], **BASE, 'later': later, 'laterSent': sent, **o})
        js("() => T3.readWatch()"); pg.wait_for_timeout(150)
    def helper(ok_=True):
        """The T3 helper: takes the send that says when, and puts it aside."""
        until(pg, lambda: len(files('send-')) == 1)
        k, d = files('send-')[0]; gone(k)
        if ok_: later.append({'id': d['id'], 'pid': d['later'].get('pid', ''), 'tid': d['later'].get('tid', ''), 'ask': d['later'].get('ask', ''), 'when': {x: d['later'][x] for x in ('kind', 'at', 'folder', 'hand') if x in d['later']},
            'made': d['at'], 'thread': d.get('thread', ''), 'title': d['title'], 'text': '' if d['later'].get('ask') else d['message'], 'files': d.get('files', [])})
        put('t3/' + d['id'] + '.done.json', {'app': 'nullovation-city', 'id': d['id'], **({'ok': True, 'later': d['id']} if ok_ else {'ok': False, 'error': 'No room.'})})
        pg.wait_for_timeout(900); watch()
        return d
    def asks(n=1):
        """What the city asked of the watcher, taken as it would."""
        until(pg, lambda: len(files('later-')) >= n)
        got = files('later-')
        for k, _ in got: gone(k)
        return [{k: v for k, v in d.items() if k in ('do', 'message', 'when', 'on')} for _, d in got]
    chat('mcp:beds', BEDS, [item(0, 'sent', 62, '# Task: ' + BEDS), item(2, 'claude', 20, 'The beds sit on a grid now.')])
    chat('mcp:icons', ICONS, [item(0, 'sent', 90, '# Task: ' + ICONS), item(2, 'claude', 50, 'Thirty icons, drawn at 16 px.')])
    for s, t, n, ago in (('s-beds', 'mcp:beds', BEDS, 20), ('s-icons', 'mcp:icons', ICONS, 50)):
        put(s + '.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': s, 'state': 'done', 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': n, 'ask': n, 'reply': 'x', 'entry': 't3-code', 'thread': t, 'at': now - ago * M, 'since': now - ago * M, 'started': now - 90 * M})
    watch(sendsLater=0); js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(200)
    rows = lambda: {r[0]: r[1:] for r in js(f"() => Chat._test.model('{gp}').rows.map(r => [r.key, r.grp, r.state])")}
    menu = lambda w='mid': js("w => [...document.querySelectorAll('#chMore-' + w + ' ~ .ch-menu [role=menuitem]')].map(e => [e.id.replace(/^(slBox|chQueue)-(mid|full)/, (m, a) => (a === 'chQueue' ? 'Queue' : '')), e.getAttribute('aria-disabled') === 'true'])", w)
    focus = lambda: js('() => document.activeElement.id')
    count = lambda w='mid': js("w => { const e = document.querySelector('#chLater-' + w + ' b'); return e ? +e.textContent : 0; }", w)
    cards = lambda: js("() => [...document.querySelectorAll('#pvLeader .sl-one')].map(e => [e.querySelector('.sl-words').innerText.trim(), e.classList.contains('bad')])")
    def pick(key): js("k => document.querySelector('#pvLeader [data-k=\"' + CSS.escape(k) + '\"]').click()", key); pg.wait_for_timeout(150)
    def type_(text): pg.fill('#chText-mid', text)
    js(f"() => FullView.open('{gp}')"); until(pg, "() => document.querySelectorAll('#pvLeader .ch-tile').length === 2"); pick('t:mcp:beds')

    # ---------- the three dots ----------
    pg.click('#chMore-mid')
    ok('with an older watcher the hours are greyed, and the setup is there to get', menu() == [['Setup', False], ['Am', True], ['Pick', True]], menu())
    pg.keyboard.press('Escape'); watch()
    pg.click('#chMore-mid')
    ok('the three dots are there with Claude at rest: no Queue, and with nothing typed the hours are greyed', menu() == [['Am', True], ['Pick', True]], menu())
    pg.keyboard.press('Escape')
    ok('Esc closes them and gives the focus back', menu() == [] and focus() == 'chMore-mid', focus())
    type_('Make the path wider'); pg.click('#chMore-mid')
    ok('typed, they can be picked, the first in focus', menu() == [['Am', False], ['Pick', False]] and focus() == 'slBox-midAm', (menu(), focus()))
    pg.keyboard.press('ArrowDown')
    ok('the arrow keys go through them', focus() == 'slBox-midPick', focus())
    pg.screenshot(path=str(SH / '1750-menu.png'))
    pg.click('#slBox-midAm')
    ok('picked: the box is empty, and the send says when, for which task', js("() => document.querySelector('#chText-mid').value") == '')
    d = helper(); eight = js("() => { const x = new Date(); x.setHours(8, 0, 0, 0); return x.getTime(); }")
    ok('8:00 AM today, into this conversation, with your words alone', [d['later'], d['thread'], d['message'], d['action']] == [{'kind': 'at', 'at': eight, 'pid': gp, 'tid': tid[BEDS]}, 'mcp:beds', 'Make the path wider', 'reply'], d)

    # ---------- what waits ----------
    ok('its row goes under Working and says when', rows()['t:mcp:beds'] == ['work', SOME] and '8:00 AM' in rows()['t:mcp:beds'][1], rows())
    ok('nothing of it in the conversation: one small icon with how many', count() == 1 and js("() => !document.querySelector('#pvLeader .ch-flow').innerText.includes('Make the path wider')"))
    pick('t:mcp:icons')
    ok('in every conversation of the building', count() == 1)
    busy = True; watch(); pick('t:mcp:beds'); type_('Then the hedge'); pg.click('#chMore-mid')
    ok('while Claude works, Queue is first', menu() == [['Queue', False], ['Am', False], ['Pick', False]], menu())
    pg.click('#slBox-midPick')
    ok('Pick a time opens in place, on the hour', menu() == [] and focus() == 'slBox-midTime' and js("() => document.querySelector('#slBox-midTime').value") == '08:00', (menu(), focus()))
    pg.fill('#slBox-midTime', '02:00')
    shut = js("() => document.querySelector('#slBox-midOk').disabled")
    pg.click('#pvLeader .sl-chip[data-day]:nth-child(2)')
    ok('an hour that is over cannot be picked; tomorrow it can', shut is True and js("() => document.querySelector('#slBox-midOk').disabled") is False)
    pg.screenshot(path=str(SH / '1751-pick.png'))
    pg.keyboard.press('Escape'); first = focus(); pg.keyboard.press('Escape')
    ok('Esc goes back to the hours, then closes them', first == 'slBox-midPick' and menu() == [] and focus() == 'chMore-mid', first)
    pg.click('#chMore-mid'); pg.click('#slBox-midPick'); pg.fill('#slBox-midTime', '21:30'); pg.click('#slBox-midOk'); d = helper()
    ok('the day and the hour picked', d['later']['at'] == eight + int(13.5 * 3600_000), d['later'])
    ok('Claude at work there: the row still says so, and the icon counts two', rows()['t:mcp:beds'][1].startswith('Working') and count() == 2, rows())
    busy = False; watch()

    # a new talk
    pg.click('#chNew-mid'); pg.wait_for_timeout(100); type_('Which plants go with basil?'); pg.click('#chMore-mid'); pg.click('#slBox-midAm'); d = helper(); talk = d['id']
    ok('a new talk waits too, with its question', d['later']['ask'] == 'Which plants go with basil?' and not d.get('thread') and rows().get('l:' + talk, [''])[0] == 'work', rows())
    ok('with no x on the rows that hold one', js("() => [...document.querySelectorAll('#pvLeader .ch-x')].map(x => x.dataset.x)") == ['t:mcp:icons'])

    # ---------- the screen of them all ----------
    pick('t:mcp:beds'); pg.click('#chLater-mid'); pg.wait_for_timeout(150)
    ok('the icon opens a screen of its own: every message, the soonest first', [c[0] for c in cards()] == ['Make the path wider', 'Which plants go with basil?', 'Then the hedge'], cards())
    ok('in place of the conversation and its box', js("() => ['.ch-body', '.ch-box'].every(s => document.querySelector('#pvLeader ' + s).offsetHeight === 0)") and focus() == 'slBack-mid', focus())
    pg.screenshot(path=str(SH / '1752-screen.png'))
    ids = [x['id'] for x in later]; sel = lambda k, i=0: '#sl-mid-' + ids[i] + k
    pg.click(sel('c')); pg.wait_for_timeout(80)
    ok('Change time opens the hours under that one', focus() == (sel('tAm')[1:]) and js("() => document.querySelectorAll('#pvLeader .sl-times').length") == 1, focus())
    pg.click(sel('tPick')); pg.fill(sel('tTime'), '09:15'); pg.screenshot(path=str(SH / '1753-change.png')); pg.click(sel('tOk'))
    a = asks()
    ok('another time is asked of the watcher, by the message\'s name, and shows at once', a == [{'do': 'time', 'message': ids[0], 'when': {'kind': 'at', 'at': eight + 75 * M}}] and '9:15 AM' in js("() => document.querySelector('#pvLeader').innerText"), a)
    ok('the focus back on Change time', focus() == sel('c')[1:], focus())
    later[0]['when'] = {'kind': 'at', 'at': eight + 75 * M}; watch()
    pg.keyboard.press('Escape'); pick('l:' + talk)
    ok('a new talk\'s row opens the screen too', len(cards()) == 3, cards())
    pg.click(sel('n', 2)); a = asks()
    ok('Send now', a == [{'do': 'now', 'message': talk}] and ids[2] == talk, a)
    later.pop(2); ids.pop(2); sent.append({'id': talk, 'at': now, 'thread': 'mcp:basil', 'env': 'env-1234', 'pid': gp, 'ask': 'Which plants go with basil?', 'new': True}); watch()
    ok('gone, its conversation takes its place', js(f"() => Chat._test.model('{gp}').on") == 't:mcp:basil' and cards() == [], js(f"() => Chat._test.model('{gp}').on"))
    pick('t:mcp:beds'); pg.click('#chLater-mid'); pg.wait_for_timeout(100)
    pg.click(sel('x')); a = asks(); later.pop(0); watch()
    ok('the x takes it back: its words in its own conversation\'s box again', a == [{'do': 'drop', 'message': ids[0]}] and js("() => document.querySelector('#chText-mid').value") == 'Make the path wider' and js(f"() => Chat._test.model('{gp}').on") == 't:mcp:beds' and count() == 1, a)
    type_(''); pg.click('#chLater-mid'); pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
    ok('Esc goes back to the conversation, the focus on the icon', cards() == [] and focus() == 'chLater-mid' and js("() => document.querySelector('#pvLeader .ch-body').offsetHeight > 0"), focus())

    # ---------- its task ticked ----------
    js(f"() => {{ const p = getProject('{gp}'), t = {task(BEDS)}; window.__was = tickTask(p, t); changed(p); }}")
    mine = [x['id'] for x in later if x['thread'] == 'mcp:beds']; a = asks(len(mine))
    ok('ticking the task takes its messages back', sorted(x['message'] for x in a) == sorted(mine) and {x['do'] for x in a} == {'tick'} and not [x for x in js(f"() => SendLater.of('{gp}').map(x => x.id)") if x in mine], a)
    for x in later: x.update({'off': now} if x['id'] in mine else {})
    watch()
    js(f"() => {{ const p = getProject('{gp}'), t = {task(BEDS)}; untickTask(p, t, window.__was); changed(p); }}"); a = asks(len(mine))
    ok('and Undo brings them back', {x['do'] for x in a} == {'untick'} and set(mine) <= set(js(f"() => SendLater.of('{gp}').map(x => x.id)")), a)
    for x in later: x.pop('off', None)
    watch()
    js(f"() => {{ const p = getProject('{gp}'), t = {task(BEDS)}; t.done = true; t.doneAt = Date.now(); changed(p); }}"); js("() => SendLater.tend()"); a = asks(len(mine))
    ok('a tick that came from the phone does the same', {x['do'] for x in a} == {'tick'}, a)
    for x in later: x.update({'off': now} if x['id'] in mine else {})
    shown = lambda: set(mine) <= set(js(f"() => SendLater.of('{gp}').map(x => x.id)"))
    js(f"() => {{ const p = getProject('{gp}'), t = {task(BEDS)}; t.done = false; t.doneAt = null; changed(p); }}"); watch(); a = asks(len(mine))
    ok('and one undone on the phone brings them back', {x['do'] for x in a} == {'untick'} and sorted(x['message'] for x in a) == sorted(mine) and shown(), a)
    for x in later: x.pop('off', None)
    watch()
    js(f"() => {{ const p = getProject('{gp}'); window.__snap = snapProject(p); p.todos = p.todos.filter(t => t.text !== {json.dumps(BEDS)}); changed(p); }}"); watch(); a = asks(len(mine))
    ok('its task deleted: taken back', {x['do'] for x in a} == {'tick'} and not shown(), a)
    for x in later: x.update({'off': now} if x['id'] in mine else {})
    watch(); still = files('later-')
    js(f"() => {{ const p = getProject('{gp}'); restoreProject(p, window.__snap); changed(p); }}"); watch(); a = asks(len(mine))
    ok('asked once, and Undo on the delete brings them back', not still and {x['do'] for x in a} == {'untick'} and shown(), (still, a))
    for x in later: x.pop('off', None)
    watch(); js(f"() => {{ const p = getProject('{gp}'); p.todos = p.todos.filter(t => t.text !== {json.dumps(BEDS)}); changed(p); }}"); watch(); asks(len(mine))
    js(f"() => {{ const p = getProject('{gp}'); restoreProject(p, window.__snap); changed(p); }}"); watch(); a = asks(len(mine))
    ok('the same when Undo comes before the watcher took it back', {x['do'] for x in a} == {'untick'} and shown(), a)
    for x in later: x.update({'off': now - 86400_000} if x['id'] in mine else {})
    js(f"() => {{ const t = {task(BEDS)}; window.__due = t.due; t.repeat = {{ every: 'day', n: 1 }}; t.due = ymd(); persistNow(); SendLater._test.clear(); }}"); watch(); pg.wait_for_timeout(300)
    ok('a repeat whose next day came does not: that is no Undo', files('later-') == [] and not shown(), files('later-'))
    js(f"() => {{ const t = {task(BEDS)}; t.due = window.__due; delete t.repeat; persistNow(); }}"); later.clear(); js('() => SendLater._test.clear()'); watch()

    # ---------- once the attack is over ----------
    js(f"() => {{ const p = getProject('{gp}'); p.attacks = [{{ id: 'aX', at: Date.now() - 6e5, folder: {json.dumps(GARDEN)}, tasks: [{{ id: '{tid[ICONS]}', key: 'k', title: {json.dumps(ICONS)}, branch: 'attack/x', ra: '' }}] }}]; changed(p, {{ touch: false }}); }}")
    pick('t:mcp:beds'); type_('Tidy up'); pg.click('#chMore-mid')
    ok('with an attack running in the building, once it is over is there too', [x[0] for x in menu()] == ['Am', 'Atk', 'Pick'], menu())
    pg.click('#slBox-midAtk'); d = helper()
    ok('it names the attack\'s folder, and no hour', {k: d['later'].get(k) for k in ('kind', 'folder', 'at')} == {'kind': 'attack', 'folder': GARDEN, 'at': None}, d['later'])
    js(f"() => {{ const p = getProject('{gp}'); p.attacks = []; changed(p, {{ touch: false }}); }}"); later[0]['when']['hand'] = True; watch(); a = asks()
    ok('held for waves only you start, the watcher is told once there are none', a == [{'do': 'hand', 'message': d['id'], 'on': False}], a)
    later.clear(); js('() => SendLater._test.clear()'); watch()

    # ---------- what went, and what could not ----------
    chat('mcp:beds', BEDS, [item(0, 'sent', 62, '# Task: ' + BEDS), item(2, 'claude', 20, 'The beds sit on a grid now.'), item(4, 'sent', 3, 'Make the path wider')])
    sent.append({'id': 'w1', 'at': now - 3 * M, 'thread': 'mcp:beds', 'message': 'm4', 'pid': gp, 'late': 'closed', 'was': now - 400 * M}); watch(); pg.wait_for_timeout(700)
    lines = js("() => [...document.querySelectorAll('#pvLeader .ch-row.mine .sl-late')].map(e => e.textContent)")
    ok(f'one that went late says what it was for, under it ({lines})', len(lines) == 1 and js('t => fmtTime(t)', now - 400 * M) in lines[0], lines)
    pg.screenshot(path=str(SH / '1754-late.png'))
    sent.append({'id': 'w2', 'at': now, 'thread': 'mcp:new', 'env': 'env-1234', 'pid': gp, 'ask': 'Which soil?', 'new': True}); watch()
    ok('a new talk that went is a talk, with its question', js("() => (T3.talkOf('mcp:new') || {}).ask") == 'Which soil?')
    later.append({'id': 'w3', 'pid': gp, 'thread': 'mcp:icons', 'title': ICONS, 'text': 'Hello?', 'when': {'kind': 'at', 'at': now}, 'made': now, 'why': 'T3 does not know this conversation.'}); watch()
    ok('one that could not go needs you', rows()['t:mcp:icons'][0] == 'you', rows())
    pick('t:mcp:icons'); pg.click('#chLater-mid'); pg.wait_for_timeout(100)
    ok('and says why on the screen', cards() == [['Hello?', True]] and 'T3 does not know this conversation.' in js("() => document.querySelector('#pvLeader .sl-one').innerText"), cards())
    pg.screenshot(path=str(SH / '1755-bad.png'))
    later.clear(); watch()
    ok('the last one gone, the conversation is back', cards() == [] and js("() => document.querySelector('#pvLeader .ch-body').offsetHeight > 0") and count() == 0)
    type_('Keep this'); pg.click('#chMore-mid'); pg.click('#slBox-midAm'); helper(False)
    ok('not put aside: its words are in the box again', until(pg, "() => document.querySelector('#chText-mid').value === 'Keep this'") and count() == 0, js("() => document.querySelector('#chText-mid').value"))
    type_('')

    # ---------- large ----------
    later.append({'id': 'w4', 'pid': gp, 'thread': 'mcp:icons', 'title': ICONS, 'text': 'Good morning. ' * 30, 'when': {'kind': 'at', 'at': eight}, 'made': now}); watch()
    pg.click('#chOpen'); pg.wait_for_timeout(200); pg.click('#chLater-full'); pg.wait_for_timeout(150); pg.screenshot(path=str(SH / '1756-large.png'))
    wide = js("() => [...document.querySelectorAll('.ch-pop .sl-all, .ch-pop .sl-one')].every(e => e.scrollWidth <= e.clientWidth)")
    pg.keyboard.press('Escape'); a1 = js("() => [Chat.isFull(), document.activeElement.id]"); pg.keyboard.press('Escape')
    ok('the same in the large view, where Esc goes back one step at a time', wide and a1 == [True, 'chLater-full'] and js('() => Chat.isFull()') is False, (wide, a1))
    b.close()
print('no console errors' if not errors else 'CONSOLE ERRORS: ' + ' | '.join(errors[:6]))
