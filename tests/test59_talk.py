"""Pass 59: talking to the leaders from the map (0.1.94, City as My Terminal, Round 1, L1, L4, R1 to R3, and Brainstorm 1,
i5, i6), since The Leader's Terminal (Round 2, M3, 16) the small views of a conversation: on the status card and in the
leader's bubble what Claude asks, with its choices as buttons and Claude's pick marked, and a box that answers it, steers
a working turn, or queues. The pages flip with the arrows in the card's head. The city with a Claude folder held in
memory, the helper's answers put back by hand; the helper itself, against a fake T3, is pass 142's, and the panel inside
the building and the large view pass 141's."""
import json, pathlib, shutil, time
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, large, until, work_dir, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))

work = pathlib.Path(work_dir(prefix='nc-talk-'))
garden, other = work / 'Garden planner', work / 'Other'
for d in (garden, other): d.mkdir(parents=True, exist_ok=True)

try:
    FAKE = """
window.__sub = new Map(); window.__ct = 1;
const fail = n => { const e = new Error(n); e.name = n; throw e; };
const subfile = path => ({ kind: 'file', name: path.split('/').pop(),
  getFile: async () => { const f = window.__sub.get(path); if (!f) fail('NotFoundError'); return new File([f.text], path.split('/').pop(), { lastModified: f.t }); },
  createWritable: async () => { let buf = ''; return { write: async d => { buf += d; }, close: async () => { window.__sub.set(path, { text: buf, t: Date.now() + (window.__ct++) }); } }; } });
const subdir = prefix => ({ kind: 'directory', name: prefix.split('/').pop(),
  getDirectoryHandle: async (n, o) => subdir(prefix + '/' + n),
  getFileHandle: async (n, o) => { const path = prefix + '/' + n; if (!window.__sub.has(path) && !(o && o.create)) fail('NotFoundError'); return subfile(path); },
  removeEntry: async n => { window.__sub.delete(prefix + '/' + n); },
  entries: async function* () { } });
window.__cdir = { kind: 'directory', name: 'Claude-Hooks',
  queryPermission: async () => 'granted', requestPermission: async () => 'granted',
  getDirectoryHandle: async (n, o) => subdir(n),
  getFileHandle: async (n, o) => { if (!window.__sub.has(n) && !(o && o.create)) fail('NotFoundError'); return subfile(n); },
  removeEntry: async n => { window.__sub.delete(n); },
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }];
    for (const k of [...window.__sub.keys()]) if (!k.includes('/')) yield [k, subfile(k)]; } };
window.showDirectoryPicker = async () => window.__cdir;
window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
"""
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        ctx.add_init_script(TEST_CITY)
        ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t59')) { sessionStorage.setItem('nc-t59', '1'); localStorage.setItem('nullovation-city:light', 'day'); } } catch (e) {}")
        ctx.add_init_script(FAKE)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE); ready(pg, 2000); pg.evaluate("() => News._test.whole(true)")
        ev = pg.evaluate
        gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
        op = ev("() => DB.projects.find(p => p.name !== 'Garden planner').id")
        ev(f"""() => {{ const p = getProject('{gp}'), o = getProject('{op}');
            p.links.push({{ id: 'l-g', label: '', url: {json.dumps(str(garden))}, icon: 'folder', shortcut: true }});
            o.links.push({{ id: 'l-o', label: '', url: {json.dumps(str(other))}, icon: 'folder', shortcut: true }}); delete o.leader;
            const l = blankLeader({{ name: 'Fern Rowe', role: 'Head Gardener' }}); DB.leaders.push(l); setLeader(p, l.id); window.changed(p); window.changed(o); }}""")
        ev("() => { News._test.forget(); News.renderSection(); News._test.whole(true); News._test.sayMs(600000); }")
        ev("() => Settings.open('links')"); pg.wait_for_timeout(200)
        pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500)
        ev("() => Settings.close()"); pg.wait_for_timeout(200)
        now = int(time.time() * 1000)
        watch = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now, 'running': True, 't3': '0.1.11', 'threads': [
            {'id': 'cli:ask', 'env': 'env-1234', 'title': 'Pick the soil', 'status': 'waiting', 'folder': str(garden), 'model': 'claude-opus-5-5', 'updated': now, 'created': now - 60000, 'background': 0,
             'last': {'text': 'Two soils fit; asking which.', 'more': False, 'at': now}, 'approval': False,
             'asks': [{'request': 'req-1', 'questions': [{'id': 'q1', 'header': 'Soil', 'question': 'Which soil should the beds use?',
                       'options': [{'label': 'Loam (Recommended)', 'description': 'Holds water well'}, {'label': 'Sand', 'description': 'Drains fast'}], 'multi': False, 'custom': True}]}]},
            {'id': 'cli:run', 'env': 'env-1234', 'title': 'Fix the roof', 'status': 'running', 'folder': str(other), 'model': 'claude-opus-5-5', 'updated': now, 'created': now - 60000, 'background': 0,
             'last': {'text': 'Laying the first tiles.', 'more': False, 'at': now}}]}
        def put(k, d): ev("([k, text]) => { window.__sub.set(k, { text, t: Date.now() + (window.__ct++) }); }", [k, json.dumps(d)])
        put('t3/watch.json', watch)
        base = {'v': 1, 'app': 'nullovation-city', 'kind': 'claude-session', 'project': '', 'entry': 't3-code', 'at': now, 'since': now - 120000, 'started': now - 120000}
        put('s-ask.json', {**base, 'session': 's-ask', 'thread': 'cli:ask', 'state': 'waiting', 'wait': 'question', 'cwd': str(garden), 'task': '', 'ask': 'Pick the soil'})
        put('s-run.json', {**base, 'session': 's-run', 'thread': 'cli:run', 'state': 'working', 'cwd': str(other), 'task': '', 'ask': 'Fix the roof'})
        ev("() => { T3.readWatch(); ClaudeWork.poll(); }"); pg.wait_for_timeout(1200)
        ev("() => { document.querySelectorAll('#ldSay, #gusSay, #pxSay').forEach(e => e.hidden = true); News.hide({ read: false }); }")
        sends = lambda: ev("() => [...window.__sub].filter(([k]) => /^t3\\/send-/.test(k)).map(([k, f]) => JSON.parse(f.text))")
        clear_sends = lambda: ev("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/send-/.test(k)) window.__sub.delete(k); }")
        def answer_back(extra):
            s = sends()[0]
            ev("([s, extra]) => { window.__sub.delete('t3/send-' + s.id + '.json'); window.__sub.set('t3/' + s.id + '.done.json', { text: JSON.stringify(Object.assign({ app: 'nullovation-city', kind: 't3-sent', version: 1, id: s.id }, extra)), t: Date.now() }); }", [s, extra])
            pg.wait_for_timeout(1400)
            return s

        CARD = """(w) => { const c = document.querySelector(w === 'say' ? '#ldSay' : '#bubble .lc'); if (!c || (w === 'say' && c.hidden)) return null; const q = s => c.querySelector(s), T = e => (e ? e.textContent : '');
          const part = [...c.querySelectorAll('.lc-part')].find(x => x.querySelector('.ch-ask-q'));
          return { type: (q('.lc-tname') || {}).textContent || '', line: T(q('.lc-tline')), msg: T(q('.ch-small .ch-row:not(.mine) .ch-text')), mine: [...c.querySelectorAll('.ch-small .ch-row.mine')].map(m => [T(m.querySelector('.ch-text')), m.querySelector('.ch-mark') ? m.querySelector('.ch-mark').classList[1] : '', T(m.querySelector('.ch-bad'))]),
            box: q('textarea') ? q('textarea').placeholder : null, send: q('.ch-send') ? q('.ch-send').dataset.s : null,
            ask: part && { head: T(part.querySelector('.ch-qh')), text: T(part.querySelector('.ch-ask-q .lc-part-text')), opts: [...part.querySelectorAll('.ld-q-opt')].map(b => ({ t: b.textContent, rec: b.classList.contains('rec'), hat: !!b.querySelector('.ld-q-rec svg'), title: b.title })) } }; }"""
        card = lambda w='card': ev(CARD, w)
        toast = lambda: ev("() => { const t = document.querySelector('#toast'); return t.classList.contains('show') ? t.textContent : ''; }")

        # ---------- what Claude asks, on the status card ----------
        ev(f"() => MapView.select('{gp}', {{ glide: false }})"); pg.wait_for_timeout(400)
        c = card(); q = c['ask']
        ok('Claude\'s question on the status card: its header, the question, its choices as buttons', q and q['head'] == 'Soil' and q['text'] == 'Which soil should the beds use?' and [o['t'] for o in q['opts']] == ['Loam', 'Sand'], c)
        ok('the one Claude recommends marked with the wizard\'s hat, its words in the tooltip', q['opts'][0]['rec'] and q['opts'][0]['hat'] and not q['opts'][1]['rec'], q['opts'])
        ok('its last message over it, the conversation named by its thread, Your Answer at the head, and a box that answers it', c['msg'] == 'Two soils fit; asking which.' and c['line'] == '“Pick the soil”' and c['type'] == 'Your Answer', c)
        pg.screenshot(path=str(SHOTS / '590-talk-question.png'))
        pg.click('#chQ-card-0-0'); pg.wait_for_timeout(300)
        s = sends()
        ok('one click on Claude\'s pick answers: an answer send naming the thread, the request and the choice', len(s) == 1 and s[0]['action'] == 'answer' and s[0]['thread'] == 'cli:ask'
           and s[0]['request'] == 'req-1' and s[0]['answers'] == {'q1': 'Loam (Recommended)'}, s)
        ok('its link followed', ev("() => window.__opened.slice(-1)[0]") == 'nullovation-t3:send/' + s[0]['id'])
        c = card()
        ok('the card has the answer at once, on its way, the question gone (0.3.13, UX inspection, F16.3)', c['mine'] == [['Loam', 'clock', '']] and not c['ask'], c)
        answer_back({'ok': False, 'error': 'T3 did not take the answer: It broke.'})
        c = card()
        ok('an answer T3 did not take: a red mark with Send it, and the choices come back', c['mine'] and c['mine'][0][1] == 'bad' and c['ask'], c)
        clear_sends()
        # typed into the box: kept through a redraw, and it answers the question (R3)
        pg.click('#chText-card'); pg.keyboard.type('Loam, but sand by the')
        ev("() => Bubble.refresh()"); pg.wait_for_timeout(100)
        ok('what is typed survives the card drawn again, the focus and caret kept', ev("() => [document.activeElement.id, document.activeElement.value, document.activeElement.selectionStart]") == ['chText-card', 'Loam, but sand by the', 21])
        pg.keyboard.type(' path'); pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(300)
        s = sends()
        ok('Enter, and since 0.3.13 Ctrl+Enter too (UX inspection, F16.1), while Claude asks answers its question with what was typed (R3)', len(s) == 1 and s[0]['action'] == 'answer' and s[0]['answers'] == {'q1': 'Loam, but sand by the path'}, s)
        answer_back({'ok': True, 'thread': 'cli:ask', 'env': 'env-1234', 'answered': True})
        c = card()
        ok('once T3 takes it, his answer wears two ticks, and no toast says it', c['mine'] == [['Loam, but sand by the path', 'two', '']] and not c['ask'] and toast() == '', (c, toast()))
        clear_sends()
        ev("() => MapView.deselect()"); pg.wait_for_timeout(200)

        # ---------- a running turn: Send steers, Ctrl+Enter waits for the next turn ----------
        ev(f"() => MapView.select('{op}', {{ glide: false }})"); pg.wait_for_timeout(400)
        c = card()
        ok('a running turn: its latest message, and a box whose Send is Stop while nothing is typed', c['msg'] == 'Laying the first tiles.' and c['line'] == '“Fix the roof”' and c['box'].startswith('Message ') and c['send'] == 'stop' and not c['ask'], c)
        pg.click('#chText-card'); pg.keyboard.type('Use the red tiles.'); ok('typed, it sends', card()['send'] == 'send')
        pg.click('#chSend-card'); pg.wait_for_timeout(300)
        s = sends(); c = card()
        ok('Send steers: a reply in steer mode, the box emptied, his words on the card on their way', len(s) == 1 and s[0]['action'] == 'reply' and s[0]['mode'] == 'steer' and s[0]['message'] == 'Use the red tiles.' and s[0]['thread'] == 'cli:run'
           and ev("() => document.querySelector('#chText-card').value") == '' and c['mine'] == [['Use the red tiles.', 'clock', '']], (s, c))
        answer_back({'ok': True, 'thread': 'cli:run', 'env': 'env-1234', 'continued': True, 'queued': True})
        ok('T3 has it: one tick', card()['mine'] == [['Use the red tiles.', 'one', '']], card())
        clear_sends()
        pg.click('#chText-card'); pg.keyboard.type('Then the gutters.'); pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(300)
        s = sends()
        ok('Ctrl+Enter sends it as the next turn (Queue is behind the three dots inside the building)', len(s) == 1 and s[0]['mode'] == 'queue' and s[0]['message'] == 'Then the gutters.', s)
        answer_back({'ok': True, 'thread': 'cli:run', 'env': 'env-1234', 'continued': True})
        clear_sends()
        ev("() => MapView.deselect()"); pg.wait_for_timeout(200)

        # ---------- Claude waiting on the tests it started: working, and he can write (The Leader's Terminal, Round 2, C1, 8) ----------
        def card_now():
            ev(f"() => MapView.select('{op}', {{ glide: false }})"); pg.wait_for_timeout(400)
            got = card(); got['work'] = ev("() => !!document.querySelector('#bubble .lc-work')")
            ev("() => MapView.deselect()"); pg.wait_for_timeout(200)
            return got
        put('s-run.json', {**base, 'session': 's-run', 'thread': 'cli:run', 'state': 'background', 'until': now + 1800000, 'cwd': str(other), 'task': '', 'ask': 'Fix the roof'})
        tests_wait = {**watch['threads'][1], 'status': 'waiting', 'background': 1, 'approval': True, 'asks': [], 'last': {'text': 'The full run takes a few minutes.', 'more': False, 'at': now}}
        put('t3/watch.json', {**watch, 'at': int(time.time() * 1000), 'threads': [watch['threads'][0], tests_wait]})
        ev("() => { T3.readWatch(); ClaudeWork.poll(); }"); pg.wait_for_timeout(1200)
        c = card_now()
        ok('a watcher from before, the thread waiting on its tests: working, not waiting for your OK, and the box is there', c['work'] and not c['ask'] and c['box'] and c['send'] == 'send', c)
        tests_run = {**watch['threads'][1], 'status': 'running', 'bgWait': True, 'pending': 0, 'background': 1, 'last': tests_wait['last']}
        put('t3/watch.json', {**watch, 'at': int(time.time() * 1000), 'threads': [watch['threads'][0], tests_run]})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(800)
        c = card_now()
        ok('the watcher saying Claude waits on its own command: the same', c['work'] and c['box'] and c['send'] == 'send', c)
        put('s-run.json', {**base, 'session': 's-run', 'thread': 'cli:run', 'state': 'working', 'cwd': str(other), 'task': '', 'ask': 'Fix the roof'})
        put('t3/watch.json', {**watch, 'at': int(time.time() * 1000)})
        ev("() => { T3.readWatch(); ClaudeWork.poll(); }"); pg.wait_for_timeout(1200)

        # ---------- topics: arrows on the cards (i5's variant); pages since 0.1.96, the pager in the card's head ----------
        ev("() => Chat._test.forget()")                 # the question asked anew: answered pages are News since 0.3.13 (F16.3)
        ev(f"() => News.add(getProject('{gp}'), 'added', {{ what: 'a note, Bed layout' }})"); pg.wait_for_timeout(300)
        ev("() => { News.hide({ read: false }); }")
        ev(f"() => MapView.select('{gp}', {{ glide: false }})"); pg.wait_for_timeout(400)
        nav = ev("() => { const f = document.querySelector('#bubble .lc-head .lc-pager'); return f ? f.querySelector('.lc-pgn').textContent : ''; }")
        ok('two topics on a card: one page shows, the pager in its head saying where it is (0.1.96: "1 / 2")', nav == '1 / 2' and ev("() => document.querySelectorAll('#bubble .lc').length") == 1
           and ev("() => document.querySelectorAll('#bubble .ld-line').length") == 1, nav)
        first = ev("() => document.querySelector('#bubble .ld-line').textContent")
        pg.click('#ldFlipNext-card'); pg.wait_for_timeout(150)
        ok('the arrow flips to the next, the focus kept on it', ev("() => document.querySelector('#bubble .lc-pgn').textContent") == '2 / 2' and ev("() => document.activeElement.id") == 'ldFlipNext-card'
           and ev("() => document.querySelector('#bubble .ld-line').textContent") != first)
        pg.screenshot(path=str(SHOTS / '592-talk-topics.png'))
        pg.click('#ldFlipNext-card'); pg.wait_for_timeout(150)
        ok('and round to the first', ev("() => document.querySelector('#bubble .lc-pgn').textContent") == '1 / 2')
        ev("() => MapView.deselect()"); pg.wait_for_timeout(200)

        # ---------- the bubble: a leader's conversations as topics, flipped with arrows ----------
        ev(f"() => News.add(getProject('{gp}'), 'added', {{ what: 'a link, Seed shop' }})"); pg.wait_for_timeout(300)
        ok('what Claude added no longer opens the bubble by itself: it waits in News (0.1.96)', ev("() => document.querySelector('#ldSay').hidden")
           and ev(f"() => News.items().some(it => it.pid === '{gp}' && it.moment === 'added')"))
        ev("() => News.hide({ read: false })"); pg.wait_for_timeout(100)
        ev(f"() => News.openFace('ld:' + getProject('{gp}').leader)"); pg.wait_for_timeout(500)
        st = ev("() => News._test.bubble()")
        add_id = ev(f"() => (News.items().find(it => it.pid === '{gp}' && it.moment === 'added') || {{}}).id")
        ok('a leader\'s bubble holds its news and its conversations, each a page, by type since 0.1.96: Claude\'s question (Your Answer) before what it added (Attachment)', st and len(st['ids']) >= 2
           and st['gks'][0] == 'c:s-ask' and add_id in st['ids'][1:], st)   # each page by its group since 0.2.13
        c = card('say')
        ok('a waiting thread that asks a question is Your Answer there too, with its choices and the box', c['type'] == 'Your Answer' and c['ask'] and [o['t'] for o in c['ask']['opts']] == ['Loam', 'Sand'], c)
        ok('the arrows: the one before off at the first, "1 / N" between (0.1.96)', ev("() => document.querySelector('#ldSayPrev').disabled") and ev("() => document.querySelector('#ldSayCount').textContent").startswith('1 / '))
        pg.screenshot(path=str(SHOTS / '593-talk-bubble.png'))
        ev("() => News.hide({ read: false })"); pg.wait_for_timeout(200)
        # one Claude goes back to work on leaves the bubble, but not while it is being written to there
        def run(state, **kw):
            put('s-run.json', {**base, 'session': 's-run', 'thread': 'cli:run', 'state': state, 'cwd': str(other), 'task': '', 'ask': 'Fix the roof', **kw})
            put('t3/watch.json', {**watch, 'at': int(time.time() * 1000), 'threads': [watch['threads'][0], {**watch['threads'][1], 'status': 'running' if state == 'working' else 'idle'}]})
            ev("() => { T3.readWatch(); ClaudeWork.pollNow(); }"); pg.wait_for_timeout(600)
        there = lambda: ev("() => { const b = News._test.bubble(); return !!b && b.gks[b.i] === 'c:s-run'; }")
        run('done', reply='The roof is on.')
        ev(f"() => News.openFace(News.speakerOf(getProject('{op}')).k)"); pg.wait_for_timeout(400)
        ev("() => { for (let i = 0; i < 9 && News._test.bubble().gks[News._test.bubble().i] !== 'c:s-run'; i++) { const n = document.querySelector('#ldSayNext'); if (n && !n.disabled) n.click(); else { const t = document.querySelector('#ldTab-say-news'); if (t) t.click(); } } }"); pg.wait_for_timeout(200)
        ok('a conversation handed back is in the bubble, with its box', there() and ev("() => !!document.querySelector('#chText-say')"), ev("() => News._test.bubble()"))
        pg.click('#chText-say'); pg.keyboard.type('And the chimney')
        run('working')
        ok('Claude back at work while he writes to it there: it stays, his words in the box', there() and ev("() => [document.activeElement.id, document.activeElement.value]") == ['chText-say', 'And the chimney'], ev("() => News._test.bubble()"))
        pg.keyboard.press('Control+A'); pg.keyboard.press('Delete'); ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(600)
        run('working', thought='The tiles first.')
        ok('with nothing typed any more it leaves', not there(), ev("() => News._test.bubble()"))
        ev("() => News.hide({ read: false })"); pg.wait_for_timeout(200)
        # a leader at work opens the large view on that conversation
        put('s-run.json', {**base, 'session': 's-run', 'thread': 'cli:run', 'state': 'working', 'cwd': str(garden), 'task': '', 'ask': 'Edge the beds'})
        watch['threads'][1]['folder'] = str(garden); watch['at'] = int(time.time() * 1000)
        put('t3/watch.json', watch)
        ev("() => { T3.readWatch(); ClaudeWork.poll(); }"); pg.wait_for_timeout(1200)
        ev("() => News.hide({ read: false })"); pg.wait_for_timeout(100)
        pg.click(f'#newsWork .news-work[data-pid="{gp}"] .news-work-face'); pg.wait_for_timeout(300)
        nm = ev("() => (document.querySelector('.ch-pop .ch-title') || {}).textContent"); k = large(pg)
        ok('a click on a leader at work opens its conversation large, named by its thread\'s title in quotes since 0.1.97 (F3)', nm == '“Fix the roof”' and k == 't:cli:run', (nm, k))
        b.close()
finally:
    shutil.rmtree(work, ignore_errors=True)

real = [e for e in errors if 'Failed to load resource' not in e]
ok('no console errors', not real)
for e in real[:10]: print('  ', e)
