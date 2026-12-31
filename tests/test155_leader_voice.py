"""A leader's voice inside its building (his task "Leader has no voice anymore"; Leader Voices, Round 1).

Its words type out as it says them, in its own voice: its line as he steps into a quiet building, a new message of
Claude's, the last one of a conversation with something new, its short lines at the foot of the screen; and with no
words its hello, a call in place of the alert, and Mm-hm once Claude read his. What each voice was given is listened to
where the city hands it to the sound engine, and the calls themselves are rendered offline."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SHOTS, TEST_CITY, open_settings, close_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN = 'C:\\Work\\Garden planner'
BEDS, ICONS, REMIND = 'Draw the beds on a grid', 'Add plant icons', 'Tune the watering reminders'
M = 60_000
LONG = '\n\n'.join(f'Paragraph {i}. ' + 'The beds sit on a grid and each of them keeps its own path. ' * 4 for i in range(1, 15))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--mute-audio'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-151')) { sessionStorage.setItem('nc-151', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof LeaderVoice !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=200)
    pg.wait_for_timeout(700)
    js = pg.evaluate
    now = js('() => Date.now()')
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    task = lambda name: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(name)})"
    lid = js(f"""() => {{ const p = getProject('{gp}'), at = Date.now(); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Rosa Field', role: 'Head Gardener', color: '#7FD6B5' }}); l.voice = {{ ...Sound.voices.make({{ base: 220, speed: 0.8 }}), from: 'f-warm', pitch: 0 }}; DB.leaders.push(l); p.leader = l.id;
      const th = (id, title) => [{{ id, env: 'env-1234', agent: 'Opus 5.6', effort: 'high', kind: 'build', title, at: at - 6e6, last: at - 18e5 }}];
      {task(BEDS)}.threads = th('mcp:beds', {json.dumps(BEDS)}); {task(ICONS)}.threads = th('mcp:icons', {json.dumps(ICONS)}); persistNow(); return l.id; }}""")
    pg.mouse.click(700, 5); pg.wait_for_timeout(200)                          # the first click: the audio may start
    js("""() => { window.__said = []; const { say, call, claude } = Sound, put = x => { x.at = performance.now(); window.__said.push(x); return x; };
      Sound.say = (who, chars, step, after = 0) => { const v = say(who, chars, step, after), x = put({ kind: 'words', who, text: chars.join(''), step, after, stopped: false, real: !!v }); return { stop: () => { x.stopped = true; if (v) v.stop(); } }; };
      Sound.call = (who, kind, name) => { const secs = call(who, kind, name); put({ kind, who, name, secs }); return secs; };
      Sound.claude = (state, p) => { put({ kind: 'alert:' + state }); return claude(state, p); }; }""")
    said = lambda: js("() => window.__said")
    kinds = lambda: [x['kind'] for x in said()]
    clear = lambda: js("() => { window.__said.length = 0; }")
    words = lambda: [x for x in said() if x['kind'] == 'words']
    # the bubbles whose words type now, and the faces that talk
    typing = lambda: js("() => [...document.querySelectorAll('.ch-text.typing, .toast-msg.typing')].map(e => ({ text: e.textContent, on: [...e.querySelectorAll('.ty.on')].length, all: e.querySelectorAll('.ty').length }))")
    faces = lambda: js("() => ['.ch-who .ld-face', '.ch-face .ld-face', '#toast .ld-face'].map(s => [...document.querySelectorAll(s)].filter(e => e.offsetParent && e.classList.contains('talking')).length)")
    rest = lambda: until(pg, lambda: not typing() and faces() == [0, 0, 0] and not js("() => LeaderVoice._test.waiting()"), 9000)

    # ---------- stepping into a building with nothing going on ----------
    ok('on the map its leader says nothing', said() == [])
    js(f"() => FullView.open('{gp}')")
    got = typing(); greet = js("() => document.querySelector('#pvLeader .ch-in .ch-text').textContent")
    ok('stepping in: its hello, then its line, hidden until it is said', kinds() == ['hello', 'words'] and len(got) == 1 and got[0]['on'] == 0, [said(), got])
    h, w = said()[:2]
    ok(f"both in its own voice, the words after the hello ({w['after']:.2f} s) and at its own speed", h['who'] == w['who'] == 'ld:' + lid and h['name'] == 'Rosa Field' and 0.3 < h['secs'] < 1.2 and abs(w['after'] - h['secs'] - 0.09) < 0.06 and abs(w['step'] - 0.0325) < 1e-9 and w['real'], [h, w])
    ok('the words it says are the ones on screen', greet.startswith(w['text']) and len(w['text']) > 10, [greet, w['text']])
    ok('they type, the big face talking with them', until(pg, lambda: 3 < (typing() or [{'on': 0}])[0]['on'] and faces()[0] == 1, 3000), [typing(), faces()])
    pg.screenshot(path=str(SHOTS / '1550-step-in.png'))
    js(f"() => {{ changed(getProject('{gp}')); FullView.refresh && FullView.refresh(); Chat.refresh(); }}")
    ok('the panel drawn again, they go on where they were', typing() and typing()[0]['on'] > 3 and len(words()) == 1, [typing(), kinds()])
    rest()
    ok('then plain words again, the face at rest, the voice never cut', js("() => document.querySelectorAll('#pvLeader .ty').length") == 0 and js("() => document.querySelector('#pvLeader .ch-in .ch-text').textContent") == greet and not words()[0]['stopped'])
    clear(); js("() => { Chat.refresh(); }"); js(f"() => {{ {task('Add plant icons')}.text = {json.dumps(ICONS)}; }}"); pg.wait_for_timeout(150)
    ok('drawn again after, it says nothing more', said() == [], said())
    js("() => FullView.close()"); js(f"() => FullView.open('{gp}')")
    ok('every time he steps in', kinds() == ['hello', 'words'], kinds())
    until(pg, lambda: (typing() or [{'on': 0}])[0]['on'] > 2, 3000)
    js("() => FullView.close()"); pg.wait_for_timeout(60)
    ok('stepping out stops it', words()[0]['stopped'] and not typing())

    # ---------- conversations ----------
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    def put(path, doc): js("([k, v]) => { if (k.includes('/')) window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) }); else window.__put(k, v); }", [path, doc])
    def item(n, by, ago, text, run=1, **o):
        return {'n': n, 'by': by, 'at': now - int(ago * M) if ago else js('() => Date.now()'), 'run': run, 'text': text, **({} if by == 'claude' else {'m': f'm{n}', 'read': True}), **o}
    def chat(tid, title, items, status='completed', turn=0, **o):
        put('t3/chats/' + tid.replace(':', '_') + '.json', {'app': 'nullovation-city', 'kind': 't3-chat', 'version': 1, 'at': js('() => Date.now()'), 'id': tid, 'env': 'env-1234', 'title': title, 'folder': GARDEN, 'status': status, 'updated': items[-1]['at'], 'turn': turn, 'items': items, **o})
    def thread(tid, title, status='completed', ago=1, **o):
        return {'id': tid, 'env': 'env-1234', 'title': title, 'status': status, 'folder': GARDEN, 'model': 'claude-opus-5-6', 'updated': now - int(ago * M), 'created': now - 90 * M, 'background': 0, 'last': {'text': '', 'more': False, 'at': now - int(ago * M)}, 'asks': [], 'approval': False, **o}
    def watch(*threads):
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1234', 'threads': list(threads), 'models': [], **{k: 1 for k in ['organizes', 'going', 'chats', 'answering']}})
        js("() => T3.readWatch()"); pg.wait_for_timeout(80)
    def session(sid, state, tid, task='', since=5, ago=1, **o):
        put(sid + '.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': sid, 'state': state, 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': task, 'ask': task, 'reply': '', 'entry': 't3-code', 'thread': tid,
            'at': js('() => Date.now()') - int(ago * M), 'since': now - int(since * M), 'started': now - 90 * M, **o})
    poll = lambda: js("() => ClaudeWork.pollNow()")
    beds = [item(0, 'you', 60, 'Look at the beds.'), item(2, 'claude', 58, 'They live in one file, and here is the last word on them.'), item(4, 'you', 40, 'Now the paths.', 2)]
    icons = [item(0, 'you', 200, 'Thirty icons, please.'), item(3, 'claude', 190, 'Thirty icons, drawn at 16 px.')]
    chat('mcp:beds', BEDS, beds, 'running', 2); chat('mcp:icons', ICONS, icons)
    session('s-beds', 'working', 'mcp:beds', BEDS, since=40, ago=0); session('s-icons', 'done', 'mcp:icons', ICONS, 200, 190)
    B, I = (lambda **k: thread('mcp:beds', BEDS, **{'status': 'running', 'ago': 0, **k})), (lambda **k: thread('mcp:icons', ICONS, **{'ago': 190, **k}))
    watch(B(), I()); poll(); poll()
    view = "Chat._test.view('mid')"
    shown = lambda n: until(pg, f"() => {{ const v = {view}; return !!(v.c && v.c.doc && v.c.doc.items.length === {n}); }}", 5000)
    def pick(key): js("k => document.querySelector('#pvLeader [data-k=\"' + CSS.escape(k) + '\"]').click()", key); until(pg, f"() => {view}.c && {view}.c.doc", 3000)
    js("() => { News._test.forget && 0; }"); clear()
    js(f"() => FullView.open('{gp}')"); until(pg, f"() => {view}.c && {view}.c.doc", 4000); pg.wait_for_timeout(200)
    dots = js(f"() => Chat._test.model('{gp}').rows.map(r => [r.key, r.dot])")
    ok('stepping in where Claude works: its hello, whatever is in view', kinds()[0] == 'hello', kinds())
    rest()

    # a new message of Claude's in the conversation in view
    pick('t:mcp:beds'); rest(); clear()
    beds.append(item(6, 'claude', 0, 'The paths are kinds of beds, so I start there.', 2)); chat('mcp:beds', BEDS, beds, 'running', 2); shown(4)
    got = typing()
    ok('a new message of Claude\'s types out, said', until(pg, lambda: len(words()) == 1, 2000) and words()[0]['text'] == beds[-1]['text'] and words()[0]['after'] == 0, [said(), got])
    ok('the face beside it and the big one talk', until(pg, lambda: faces()[:2] == [1, 1], 1500), faces())
    pg.screenshot(path=str(SHOTS / '1551-message.png'))
    js("() => document.querySelector('#pvLeader .ch-text.typing').click()"); pg.wait_for_timeout(80)
    ok('a click on it shows the rest and stops the voice', not typing() and words()[0]['stopped'] and faces() == [0, 0, 0])
    clear(); beds.append(item(8, 'claude', 0, 'A note while it works.', 2)); chat('mcp:beds', BEDS, beds, 'running', 2); shown(5); pg.wait_for_timeout(150)
    ok('a note that folds away is not said', said() == [], said())
    # a long one, once the turn ends: its last words are its answer
    beds.append(item(10, 'claude', 0, LONG, 2)); chat('mcp:beds', BEDS, beds); watch(B(status='completed'), I()); session('s-beds', 'done', 'mcp:beds', BEDS, since=40, ago=0); poll(); shown(6)
    ok('its answer is, once the turn is over', until(pg, lambda: len(words()) == 1, 3000) and words()[0]['text'] == LONG.replace('\n\n', '')[:len(words()[0]['text'])], said())
    ok(f"a long one only its start, 3 seconds of it ({len(words()[0]['text'])} letters)", 80 <= len(words()[0]['text']) <= 95, words()[0]['text'])
    place = js(f"() => {{ const v = {view}, f = v.flow.getBoundingClientRect(), r = [...v.flow.querySelectorAll('.ch-row.theirs')].filter(e => !e.classList.contains('typing')).pop().getBoundingClientRect(); return [Math.round(r.top - f.top), r.height > f.height]; }}")
    ok('taller than the panel, it comes in at its first line', place[1] and 0 <= place[0] < 40, place)
    ok('a word a span, so a page of it stays light', js("() => document.querySelectorAll('.ch-text.typing .ty').length") < len(LONG) / 2)
    pg.screenshot(path=str(SHOTS / '1552-long.png'))
    ok('Claude is done: the leader calls once its words are said, and no alert plays', until(pg, lambda: 'done' in kinds(), 7000) and not [k for k in kinds() if k.startswith('alert')], kinds())
    s = said(); gap = next(x for x in s if x['kind'] == 'done')['at'] - next(x for x in s if x['kind'] == 'words')['at']
    ok(f'not over them ({gap / 1000:.1f} s after they began)', gap > 2900, gap)
    ok('the page stays at its first line', js(f"() => {view}.flow.scrollTop + {view}.flow.clientHeight < {view}.flow.scrollHeight - 100"))
    rest(); clear()
    beds.append(item(12, 'claude', 0, 'One more thing.', 2)); chat('mcp:beds', BEDS, beds); shown(7); pg.wait_for_timeout(200)
    ok('while he reads further up, a new one below is not said', not words() and not typing(), said())

    # a conversation with something new, opened by its row
    icons.append(item(5, 'claude', 0, 'Forty now, with herbs.', 1)); chat('mcp:icons', ICONS, icons); watch(B(status='completed'), I(ago=0))
    session('s-icons', 'working', 'mcp:icons', ICONS, 1, 0); poll(); session('s-icons', 'done', 'mcp:icons', ICONS, 1, 0); poll(); pg.wait_for_timeout(200)
    rest(); clear()
    has = dict(js(f"() => Chat._test.model('{gp}').rows.map(r => [r.key, r.dot])"))
    ok('the other row has its red dot', has.get('t:mcp:icons') is True, has)
    pick('t:mcp:icons'); pg.wait_for_timeout(60)
    ok('opened, its last message types out and is said', len(words()) == 1 and words()[0]['text'] == icons[-1]['text'] and len(typing()) == 1, [said(), typing()])
    rest(); clear(); pick('t:mcp:beds'); pg.wait_for_timeout(120); pick('t:mcp:icons'); pg.wait_for_timeout(200)
    ok('one seen before is there in silence', said() == [], said())

    # ---------- Mm-hm, once Claude read his ----------
    icons.append(item(7, 'you', 0, 'And roses.', 2, read=False)); chat('mcp:icons', ICONS, icons); shown(4); pg.wait_for_timeout(120)
    ok('one tick: nothing yet', said() == [], said())
    icons[-1]['read'] = True; chat('mcp:icons', ICONS, icons)
    ok('two ticks: Mm-hm', until(pg, lambda: kinds() == ['read'], 3000), kinds())
    pg.wait_for_timeout(700)

    # ---------- the calls, by what it wants ----------
    def turn(state, sid='s-icons', tid='mcp:icons', name=ICONS, **o):
        """Claude at work again, then at its end, a wait or an error; what was called."""
        session(sid, 'working', tid, name, 1, 0); poll(); clear(); session(sid, state, tid, name, 1, 0, **o); poll()
        until(pg, lambda: any(k in ('ask', 'ok', 'stopped', 'done') or k.startswith('alert') for k in kinds()), 5000)
        return [k for k in kinds() if k != 'words']
    got = {'question': turn('waiting', wait='question'), 'form': turn('waiting', wait='form'), 'OK': turn('waiting', wait='approval'), 'error': turn('failed'), 'done': turn('done')}
    ok('each its own call, and none of the city\'s alerts', got == {'question': ['ask'], 'form': ['ask'], 'OK': ['ok'], 'error': ['stopped'], 'done': ['done']}, got)
    ROUND = {'config': {'title': 'Icons, Round 1', 'needs_wizard': '0.3.0'}, 'questions': [{'id': 'A1', 'section': 'A', 'title': 'Size', 'question': 'Which size?', 'options': ['16 px', '32 px']}]}
    session('s-icons', 'working', 'mcp:icons', ICONS, 1, 0); poll(); clear()
    put('inbox/2026-12-31-1.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': ICONS, 'thread': 'mcp:icons', 'summary': 'A round.', 'changes': [{'do': 'add-round', 'task': ICONS, 'file': 'r1.json', 'round': ROUND}]})
    poll(); poll(); pg.wait_for_timeout(800)
    ok('a round while Claude still works waits for its finish', not [k for k in kinds() if k != 'words'], kinds())
    session('s-icons', 'done', 'mcp:icons', ICONS, 1, 0); poll()
    ok('then it is a question, not a Ta-da', until(pg, lambda: 'ask' in kinds(), 5000) and 'done' not in kinds(), kinds())
    pg.wait_for_timeout(700)
    other = js(f"() => DB.projects.find(p => p.id !== '{gp}').id")
    clear(); js(f"() => LeaderVoice.session(getProject('{other}'), {{ state: 'done', session: 'x', at: 1 }})"); pg.wait_for_timeout(700)
    ok('another building\'s Claude is not called by this leader', said() == [], said())

    # ---------- its short lines at the foot of the screen ----------
    rest(); clear()
    line = 'Ticked off: Draw the beds on a grid.'
    js(f"t => toast(t, '', null, {{ lead: Leaders.toastLead(getProject('{gp}')) }})", line); pg.wait_for_timeout(120)
    ok('a toast its leader says types out, said, its face talking', len(words()) == 1 and words()[0]['text'] == line and typing() and typing()[0]['text'] == line and faces()[2] == 1, [said(), typing(), faces()])
    pg.screenshot(path=str(SHOTS / '1553-toast.png'))
    js("() => toast('Copied.')"); pg.wait_for_timeout(60)
    ok('another in its place ends it', words()[0]['stopped'] and not typing())

    # ---------- large, over the city ----------
    clear(); js(f"() => Chat.openFull(getProject('{gp}'))"); pg.wait_for_timeout(200)
    ok('opening it large says nothing of its own', said() == [], said())
    icons.append(item(9, 'claude', 0, 'Roses too.', 2)); chat('mcp:icons', ICONS, icons)
    ok('a new message is said once, in the large one', until(pg, lambda: len(words()) == 1, 4000) and js("() => !!document.querySelector('.ch-pop .ch-text.typing') && !document.querySelector('#pvLeader .ch-text.typing')"), said())
    js("() => Chat.closeFull()"); pg.wait_for_timeout(60)
    ok('closed, it stops', words()[0]['stopped'] and not typing())

    # ---------- when it holds its tongue ----------
    rest(); js("() => Motion.set('still')"); clear()
    icons.append(item(11, 'claude', 0, 'And thyme.', 2)); chat('mcp:icons', ICONS, icons); shown(6); pg.wait_for_timeout(150)
    ok('on Still a message is there whole, with no voice', said() == [] and not typing(), said())
    js("() => { Motion.set(null); Sound.setMode('off'); }"); clear()
    ok('with No sound no leader calls: what the city does is as before', turn('done') == ['alert:done'], kinds())
    js("() => { Sound.setMode('all'); Sound.setVol('voices', 0); }")
    ok('with Character voices at 0 the alert plays as ever', turn('done') == ['alert:done'], kinds())
    js("() => Sound.setVol('voices', Sound.VOL_DEF)")
    js("() => { Object.defineProperty(document, 'hidden', { get: () => window.__hid, configurable: true }); window.__hid = true; document.dispatchEvent(new Event('visibilitychange')); }")
    ok('out of view the alert plays, not the leader', turn('done') == ['alert:done'], kinds())
    js("() => { window.__hid = false; document.dispatchEvent(new Event('visibilitychange')); }")
    js("() => FullView.close()"); pg.wait_for_timeout(100)
    ok('and so does it on the map', turn('done') == ['alert:done'], kinds())
    clear(); js(f"t => toast(t, '', null, {{ lead: Leaders.toastLead(getProject('{gp}')) }})", line); pg.wait_for_timeout(120)
    ok('a toast on the map stays silent', said() == [] and not typing(), said())

    # ---------- the calls themselves, rendered ----------
    who = 'ld:' + lid
    out = js("async w => { const o = {}; for (const k of ['ask', 'ok', 'stopped', 'done', 'read', 'hello']) o[k] = await Sound._test.render('call:' + k + ':' + w + '|Rosa Field', 2); o.words = await Sound._test.render('voice:' + w, 3); return o; }", who)
    ok('each is heard, short, and never clips: ' + ', '.join(f"{k} {v['seconds']} s" for k, v in out.items() if k != 'words'), all(v['bad'] == 0 and 0.02 < v['peak'] < 0.9 and 0.2 < v['seconds'] < 1.1 for k, v in out.items() if k != 'words'), out)
    ok(f"about as loud as its words ({out['words']['rmsDb']} dB)", all(abs(v['rmsDb'] - out['words']['rmsDb']) < 7 for v in out.values()), {k: v['rmsDb'] for k, v in out.items()})
    up = js("() => Object.fromEntries(Object.entries(Sound._test.CALLS).map(([k, t]) => { const n = t.flatMap(x => x[2]); return [k, Math.sign(n[n.length - 1] - n[0])]; }))")
    ok('up for a question, down when it stopped', up['ask'] == 1 and up['stopped'] == -1 and up['done'] == 1, up)
    names = js("() => ['Gus Grimsby', 'Talal', 'Proxima Pace', 'Mr. Clockwork', 'Junior', '\\u0639\\u0645\\u0631'].map(n => Sound._test.syllables(n))")
    ok(f'a hello has a beep for each syllable of its name ({names})', names[:5] == [1, 2, 3, 2, 3] and 1 <= names[5] <= 4, names)
    same = js("() => { const v = Sound.voices.make({ base: 200 }), f = n => JSON.stringify(Sound._test.helloOf(v, n)); return [f('Talal') === f('Talal'), new Set(['Talal', 'Gus', 'Quill', 'Hana', 'Coda', 'Remy'].map(f)).size, Sound._test.helloOf(v, 'Gus').length]; }")
    ok('the same every time, seldom another\'s, and two beeps at least', same[0] and same[1] >= 3 and same[2] == 2, same)

    b.close()

print('PASS no console errors' if not errors else 'FAIL no console errors  (got ' + repr(errors[:6]) + ')')
