"""Your secretary's side panel (The Secretary, Round 1): her button and her keys, a talk with her, the task she makes of what
you say, the leader your words belong to, your own + Task in her box, and what she suggests over it. Her conversations are
no building's. Against a T3 held in memory; what came while you were away is test180."""
import datetime, json
from playwright.sync_api import sync_playwright
from testkit import bot_words, FILE, ROOT, SH, SOME, TEST_CITY, open_settings, close_settings, until

errors = []
NOON = datetime.datetime.combine(datetime.date.today(), datetime.time(12))
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:900] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web[+]dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
window.pasted = async () => { const c = document.createElement('canvas'); c.width = 240; c.height = 120; const x = c.getContext('2d'); x.fillStyle = '#8FD0F7'; x.fillRect(0, 0, 240, 120);
  const dt = new DataTransfer(); dt.items.add(new File([await new Promise(r => c.toBlob(r, 'image/png'))], 'image.png', { type: 'image/png' }));
  document.querySelector('#chText-side').dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); };"""
GARDEN, DESK = 'C:\\Work\\Garden planner', 'C:\\Users\\x\\AppData\\Local\\Nullovation City\\secretary'
OPUS = {'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'high', 'ultracode': False}
SONNET = {'provider': 'claudeAgent', 'model': 'claude-sonnet-5-6', 'effort': 'medium', 'ultracode': False}
MODELS = [{'provider': 'claudeAgent', 'id': i, 'label': 'Claude ' + n, 'efforts': ['low', 'medium', 'high', 'xhigh', 'max'], 'effort': 'medium', 'ultracode': u}
          for i, n, u in [('claude-opus-5-6', 'Opus 5.6', True), ('claude-sonnet-5-6', 'Sonnet 5.6', True), ('claude-haiku-5-5', 'Haiku 5.5', False)]]
BUG, FIX = 'this is a bug, make a task for it: the beds overlap when I drag one fast', 'Fix beds that overlap when one is dragged fast'
SLOW = 'Dragging in the garden became slow, can you check it?'
M = 60_000

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def city(w=1920, h=1000, **kw):
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, **kw)
        ctx.clock.install(time=NOON)
        ctx.add_init_script(TEST_CITY)
        ctx.add_init_script("try { if (!sessionStorage.getItem('nc-177')) { sessionStorage.setItem('nc-177', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
        ctx.add_init_script(FAKE); ctx.add_init_script(OPENED)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE)
        pg.wait_for_function("() => typeof Chat !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=200)
        pg.wait_for_timeout(600)
        return ctx, pg
    ctx, pg = city()
    js = pg.evaluate
    now = js('() => Date.now()')
    gp, hall = js("() => ['Garden planner', 'Nullovation City'].map(n => DB.projects.find(p => p.name === n).id)")
    js(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Rosa Field', role: 'Head Gardener', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id; persistNow(); Leaders.refreshAll(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)

    def put(path, doc): js("([k, v]) => { if (k.includes('/')) window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) }); else window.__put(k, v); }", [path, doc])
    has = lambda k: js("k => window.__sub.has(k)", k)
    def item(n, by, ago, text, run=1, **o): return {'n': n, 'by': by, 'at': (js('() => Date.now()') if not ago else now - int(ago * M)), 'run': run, 'text': text, **({} if by == 'claude' else {'m': f'm{n}', 'read': True}), **o}
    def chat(tid, title, items, status='completed', turn=0, folder=DESK, agent=SONNET, **o):
        put('t3/chats/' + tid.replace(':', '_') + '.json', {'app': 'nullovation-city', 'kind': 't3-chat', 'version': 1, 'at': js('() => Date.now()'), 'id': tid, 'env': 'env-1', 'title': title, 'folder': folder, 'status': status, 'updated': items[-1]['at'], 'turn': turn, 'items': items, 'agent': agent, **o})
    def thread(tid, title, status='completed', ago=1, last='', folder=DESK, **o):
        at = js('() => Date.now()') if not ago else now - int(ago * M)
        return {'id': tid, 'env': 'env-1', 'title': title, 'status': status, 'folder': folder, 'model': 'claude-sonnet-5-6', 'updated': at, 'created': now - 90 * M, 'background': 0, 'last': {'text': last, 'more': False, 'at': at}, 'asks': [], 'approval': False, **o}
    rows_now = []
    def watch(threads=None, **o):
        if threads is not None: rows_now[:] = threads
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1', 'threads': rows_now, 'models': MODELS, 'defaults': {'global': OPUS, 'projects': []},
            **{k: 1 for k in ['organizes', 'attacking', 'going', 'letting', 'tuning', 'using', 'reviewing', 'several', 'ultracode', 'committing', 'readFirst', 'waving', 'stopping', 'answering', 'chats', 'files', 'sendsLater']}, 'secretary': {'folder': DESK, 'key': 'held'}, **o})
        js("() => T3.readWatch()"); pg.wait_for_timeout(100)
    settle = lambda: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(200))
    sends = lambda: js("() => [...window.__sub].filter(([k]) => k.startsWith('t3/send-')).map(([, f]) => JSON.parse(f.text))")
    clear = lambda: js("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/(send|chat-ask|organize)-/.test(k)) window.__sub.delete(k); window.__opened.length = 0; }")
    def said(d, **a):
        """the helper's answer to a send"""
        js("([id, a]) => { window.__sub.delete('t3/send-' + id + '.json'); window.__sub.set('t3/' + id + '.done.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-sent', version: 1, id, ...a }), t: Date.now() }); }", [d['id'], a])
        until(pg, f"() => !window.__sub.has('t3/{d['id']}.done.json')", 4000); pg.wait_for_timeout(120)
    store = lambda: js("() => Secretary._test.store()")
    is_on, where = lambda: js("() => Secretary.isOpen()"), lambda: js("() => document.activeElement.id || document.activeElement.tagName")
    text_in = lambda sel: js("s => [...document.querySelectorAll('#sidePanel ' + s)].map(e => e.innerText.replace(/\\s+/g, ' ').trim())", sel)
    box = lambda sel: js("s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), r: Math.round(r.right), b: Math.round(r.bottom) }; }", sel)
    key = lambda k='Backquote': (pg.keyboard.press(k), pg.wait_for_timeout(80))
    opened = lambda: until(pg, "() => { const e = document.querySelector('#sidePanel'); return !!e && Math.abs(e.getBoundingClientRect().right - innerWidth) < 1; }", 2000)
    typing = lambda words: (js("() => { const t = document.querySelector('#chText-side'); t.value = ''; t.dispatchEvent(new Event('input')); t.focus(); }"), pg.keyboard.type(words), pg.wait_for_timeout(80))
    chips = lambda: js("() => Secretary._test.chips()")
    watch([]); settle()

    # ---------- her button and her keys (A1, A2) ----------
    a, s = box('#btnAttack'), box('#btnSide')
    ok('her button sits beside Attack, as tall as it, with her face and her name', a and s and s['y'] == a['y'] and s['h'] == a['h'] and s['x'] > a['r'] and js("() => !!document.querySelector('#btnSide .ld-face') && document.querySelector('#btnSide').textContent === 'Proxima'"), [a, s])
    ok('and her key is in the map\'s line of keys', box('#khSide')['w'] > 20 and js("() => document.querySelector('#khSide').textContent") == 'Proxima' and js("() => document.querySelector('.kh-p kbd').textContent") == '`')
    js("() => document.querySelector('#btnAttack').classList.add('atk-on')"); js("() => { const b = document.querySelector('#btnAttack'), e = document.createElement('span'); e.className = 'atk-btn-count'; e.textContent = '12/12'; b.append(e); }")
    until(pg, "() => document.querySelector('#btnSide').classList.contains('small')", 2000); a, s = box('#btnAttack'), box('#btnSide')
    ok('while an attack\'s count leaves no room for her name, her face alone stays beside it', s['y'] == a['y'] and s['w'] < 44, [a, s])
    js("() => { const b = document.querySelector('#btnAttack'); b.classList.remove('atk-on'); b.querySelector('.atk-btn-count').remove(); }"); until(pg, "() => !document.querySelector('#btnSide').classList.contains('small')", 2000)

    js("() => document.querySelector('#btnAttack').focus()"); key(); opened()
    m, s = box('#mapWrap'), box('#sidePanel')
    ok('the key left of 1 opens her panel at the right edge, the cursor in its box', is_on() and where() == 'chText-side' and s['r'] == 1920 and s['w'] == 440, [where(), s])
    ok('and the map ends where it begins', m['r'] == s['x'], [m, s])
    ok('a new talk shows no words of her own, only the box', text_in('.ch-text') == [] and text_in('.ch-acts') == [], text_in('.ch-in'))
    ok('under the box + Task, and the agent a talk with her starts on', js("() => !!document.querySelector('#sidePanel #spTask')") and 'Sonnet 5.6' in bot_words(pg, '#chAgent-side'), bot_words(pg, '#chAgent-side'))
    key()
    ok('with nothing typed the key closes it, and the focus goes back where it was', not is_on() and where() == 'btnAttack' and until(pg, "() => !document.querySelector('#sidePanel')", 2000) and box('#mapWrap')['r'] == 1920, [is_on(), where(), box('#mapWrap')])
    key(); pg.keyboard.type('a'); key()
    ok('with something typed it is a letter', is_on() and js("() => document.querySelector('#chText-side').value") == 'a`', js("() => document.querySelector('#chText-side').value"))
    key('p')
    ok('and so is P in her box', js("() => document.querySelector('#chText-side').value") == 'a`p')
    typing(''); key('Escape')
    ok('Esc closes her', not is_on())
    js("() => document.activeElement.blur()"); key('p'); opened()
    ok('P opens her too', is_on() and where() == 'chText-side')
    js("() => document.activeElement.blur()"); key('p')
    ok('and with her open goes back to her box', is_on() and where() == 'chText-side')
    key('Escape'); js("() => document.activeElement.blur()")
    js(f"() => MapView.select('{gp}')"); key('Shift+Backquote'); until(pg, "() => Chat.isFull()", 2000)
    ok('Shift and the key is a leader\'s large panel', js("() => Chat.isFull()") and not is_on())
    js("() => document.querySelector('.ch-pop .ch-in-box').blur()"); key()
    ok('which gives way to her', is_on() and not js("() => Chat.isFull()"))
    key('Escape'); js("() => document.activeElement.blur()"); key('h'); until(pg, "() => QuillScreen.isOpen()", 2000); key()
    ok('and so does Quill\'s screen of rounds', is_on() and not js("() => QuillScreen.isOpen()"))
    key('Escape'); js("() => document.activeElement.blur()"); key('t'); pg.wait_for_timeout(120); key('p'); key()
    ok('in the line over the map both are letters', not is_on() and js("() => document.querySelector('#quickAddIn').value") == 'p`', js("() => document.querySelector('#quickAddIn') && document.querySelector('#quickAddIn').value"))
    ok('T still opens it over the map, not in her panel', js("() => !document.querySelector('#quickAddIn').closest('#sidePanel')"))
    js("() => { const i = document.querySelector('#quickAddIn'); i.value = ''; i.dispatchEvent(new Event('input')); }"); key('Escape')

    # ---------- a talk with her (A1, C1) ----------
    clear(); pg.click('#btnSide'); opened(); typing(BUG); key('Enter'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); d = sends()
    ok('what you type goes to T3 as a talk with the secretary, naming no folder and no building', len(d) == 1 and d[0].get('secretary') is True and d[0]['folder'] == '' and d[0]['project'] == '', d)
    ok('on Sonnet at Medium, with who she is before your words', d[0]['model'] == 'claude-sonnet-5-6' and d[0]['effort'] == 'medium' and d[0]['message'].endswith(BUG) and 'Proxima Pace' in d[0]['message'].split('\n')[0], d[0])
    ok('your words are there at once', text_in('.mine .ch-text') == [BUG], text_in('.ch-in'))
    said(d[0], ok=True, thread='mcp:s1', env='env-1'); first = item(0, 'sent', 0, d[0]['message'])
    chat('mcp:s1', 'Beds', [first], 'running', 1); watch([thread('mcp:s1', 'Beds', 'running', 0)]); settle()
    put('s-desk.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': 's-desk', 'state': 'working', 'event': 'x', 'cwd': DESK, 'project': '', 'task': '', 'ask': BUG, 'reply': '', 'entry': 't3-code', 'thread': 'mcp:s1', 'at': now, 'since': now, 'started': now})
    settle()
    ok('the conversation is hers, by your own words', [(t['id'], t['title']) for t in store()['talks']] == [('mcp:s1', BUG)], store())
    ok('and no building\'s: no bubble on one, no leader\'s row, no session without a place', js(f"() => [DB.projects.flatMap(p => ClaudeWork.sessionsOf(p)).length, Chat.rows('{gp}').length + Chat.rows('{hall}').length]") == [0, 0] and js("() => ClaudeWork.hers().length") == 1, js("() => [ClaudeWork.hers().length]"))
    ok('while Claude works it shows as typing', js("() => !!document.querySelector('#sidePanel .typing')"))
    sign = lambda: js("() => { const b = document.querySelector('#spList'), i = b.querySelector('.sp-ic'); return { work: b.classList.contains('work'), beats: getComputedStyle(i.querySelector('svg')).animationName !== 'none', dot: getComputedStyle(i, '::after').content !== 'none' }; }")
    done = lambda: js("() => document.querySelectorAll('#spDone').length")
    ok('and the icon of her conversations beats, with no dot, and no Done yet', sign() == {'work': True, 'beats': True, 'dot': False} and done() == 0, [sign(), done()])

    # ---------- a problem becomes a task (B1) ----------
    put('inbox/u1.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'thread': 'mcp:s1', 'summary': 'The overlap.', 'changes': [{'do': 'add-tasks', 'tasks': [{'text': FIX, 'description': 'Seen while dragging fast.'}]}]})
    settle(); settle()
    chat('mcp:s1', 'Beds', [first, item(3, 'claude', 0, 'I added it to Garden planner. Nothing is fixed yet.')]); watch([thread('mcp:s1', 'Beds', ago=0)])
    put('s-desk.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': 's-desk', 'state': 'done', 'event': 'x', 'cwd': DESK, 'project': '', 'task': '', 'ask': BUG, 'reply': '', 'entry': 't3-code', 'thread': 'mcp:s1', 'at': js('() => Date.now()'), 'since': now, 'started': now})
    settle(); until(pg, "() => !!document.querySelector('#sidePanel .sp-made') && !!document.querySelector('#sidePanel .theirs .ch-text')", 4000)
    T = f"getProject('{gp}').todos.find(t => t.text === {json.dumps(FIX)})"
    order = js("() => [...document.querySelectorAll('#sidePanel .ch-in > *')].map(e => e.querySelector('.sp-made') || e.matches('.sp-made') ? 'made' : e.matches('.mine') ? 'mine' : e.matches('.theirs') ? 'claude' : 'x').filter(x => x !== 'x')")
    ok('the task she made shows under her answer, with its building', order == ['mine', 'claude', 'made'] and 'Garden planner' in text_in('.sp-in')[0] and FIX in text_in('.sp-made')[0], [order, text_in('.sp-made')])
    acts = lambda: js("() => [...document.querySelectorAll('#sidePanel .sp-made button')].map(b => b.id.replace(/-.*/, '') || (b.classList.contains('ld-del') ? 'del' : b.classList.contains('lc-att-ms') ? 'ms' : b.className))")
    ok('with the model it starts on, Delete, Start on it and Open Task, and its milestone said once over it', acts() == ['spAgent', 'ms', 'del', 'spStart', 'spOpen', 'spDone'] and text_in('.sp-made')[0].count('First release') == 1, [acts(), text_in('.sp-made')])
    ok('and Rosa does not tell it a second time', js(f"() => Chat.rows('{gp}').length") == 0 and not js(f"() => News.has && News.has(getProject('{gp}'))"), js(f"() => Chat.rows('{gp}').map(r => [r.key, r.state])"))
    ok('Done is on the line of what comes next with it, once and last', js("() => [...document.querySelectorAll('#sidePanel .ch-acts button')].map(b => b.id.replace(/-.*/, ''))") == ['spStart', 'spOpen', 'spDone'], acts())
    pg.screenshot(path=str(SH / '1770-secretary-task.png'))

    # ---------- the model it starts on (Let me pick the model before I send a task from Proxima's answer) ----------
    BOT, model = '#sidePanel .sp-in .bt-chip', lambda: js(f"() => {{ const a = T3.agentOf(getProject('{gp}')); return [a.model || '', T3.effortOf(getProject('{gp}')).id]; }}")
    listed = lambda: js("() => document.querySelectorAll('#sidePanel .sp-in .bt-list').length")
    opt = lambda sel: (pg.click('#sidePanel .sp-in .bt-list ' + sel), pg.wait_for_timeout(100))
    ok('on its building\'s line stands the bot of what the building starts on, T3\'s default here', 'Opus 5.6' in bot_words(pg, BOT) and model()[0] == '' and bot_words(pg, BOT) != bot_words(pg, '#chAgent-side'), [bot_words(pg, BOT), model()])
    was = [box('#sidePanel .sp-made'), box('#sidePanel .ch-flow')]; pg.click(BOT); pg.wait_for_timeout(120); l = box('#sidePanel .sp-in .bt-list')
    ok('a press opens the list at it, over the panel, nothing moved, the focus in it', listed() == 1 and [box('#sidePanel .sp-made'), box('#sidePanel .ch-flow')] == was and l['y'] >= 0 and l['b'] <= 1000 and l['r'] <= 1920 and js("() => !!document.activeElement.closest('.bt-list')"), [l, was])
    at0 = js("() => document.activeElement.dataset.agent"); key('ArrowDown')
    ok('the arrows move in it', js("() => document.activeElement.dataset.agent") not in (None, at0), [at0, js("() => document.activeElement.dataset.agent")])
    key('Escape'); ok('Esc closes the list alone, the focus back on the bot', listed() == 0 and is_on() and where().startswith('spAgent-'), [listed(), where()])
    pg.click(BOT); pg.wait_for_timeout(100); js("() => [...document.querySelector('#sidePanel .sp-in .bt-list').querySelectorAll(TABBABLE)].filter(e => !e.disabled).pop().focus()"); key('Tab')
    ok('Tab past its end closes it too, and goes on to what comes after the bot', listed() == 0 and is_on() and js("() => { const e = document.activeElement; return !!e.closest('.sp-made') && !e.closest('.sp-in'); }"), [listed(), where()])
    pg.click(BOT); opt('[data-agent="claude-sonnet-5-6"]'); ok('a model picked keeps it open for the effort', listed() == 1 and js("() => document.activeElement.dataset.agent") == 'claude-sonnet-5-6', listed())
    pg.screenshot(path=str(SH / '1779-the-model-it-starts-on.png'))
    opt('[data-effort="low"]')
    ok('an effort picked closes it, and the bot says both', listed() == 0 and bot_words(pg, BOT).endswith('Sonnet 5.6, Low') and where().startswith('spAgent-'), [bot_words(pg, BOT), where()])
    ok('it is the building\'s own pick, and the line under her box keeps hers', model() == ['claude-sonnet-5-6', 'low'] and 'Medium' in bot_words(pg, '#chAgent-side'), [model(), bot_words(pg, '#chAgent-side')])
    ok('and Start on it names it too', 'Sonnet 5.6, Low' in js("() => document.querySelector('#sidePanel [id^=\"spStart-\"]').title"), js("() => document.querySelector('#sidePanel [id^=\"spStart-\"]').title"))
    js(f"() => {{ const p = getProject('{gp}'); window.__links = p.links; p.links = []; Chat.refresh(); }}"); pg.wait_for_timeout(80)
    ok('where nothing can be sent there is no model to pick', pg.locator(BOT).count() == 0 and js("() => document.querySelector('#sidePanel [id^=\"spStart-\"]').disabled"))
    js(f"() => {{ getProject('{gp}').links = window.__links; Chat.refresh(); }}"); pg.wait_for_timeout(80)
    clear(); pg.click('#sidePanel [id^="spStart-"]'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); d = sends()
    ok('Start on it sends the task to its building\'s folder, as Build it does', len(d) == 1 and 'secretary' not in d[0] and d[0]['project'] == 'Garden planner' and d[0]['folder'] == GARDEN and FIX in d[0]['message'], d)
    ok('on the model and the effort you picked there', (d[0]['model'], d[0]['effort']) == ('claude-sonnet-5-6', 'low'), d)
    said(d[0], ok=True, thread='mcp:fix', env='env-1'); watch([thread('mcp:s1', 'Beds', ago=0), thread('mcp:fix', FIX, 'running', 0, folder=GARDEN)]); settle(); js("() => Chat.refresh()"); pg.wait_for_timeout(100)
    ok('then it says who has it, in place of the button', acts() == ['ms', 'del', 'spOpen', 'spDone'] and 'Rosa' in ' '.join(text_in('.sp-made .sp-did')), [acts(), text_in('.sp-made')])
    pg.click('#sidePanel [id^="spOpen-"]'); until(pg, "() => FullView.isOpen()", 3000); pg.wait_for_timeout(400); v = box('#pv')
    ok('Open Task opens it beside her, and she stays', is_on() and js(f"() => FullView.shows('{gp}')") and v['r'] <= box('#sidePanel')['x'], v)
    pg.screenshot(path=str(SH / '1771-beside-a-building.png'))
    js("() => FullView.close()"); pg.wait_for_timeout(250)
    pg.click('#sidePanel .sp-made .lc-att-ms'); until(pg, "() => !!document.querySelector('#pvMsName')", 3000)
    ok('a press on the milestone over it opens that, she stays too', is_on() and js("() => document.querySelector('#pvMsName').value") == 'First release')
    js("() => FullView.close()"); pg.wait_for_timeout(250)
    js("() => document.querySelector('#sidePanel .ld-del').click()"); pg.wait_for_timeout(200)
    ok('Delete takes it out of the city, and the tile goes', js(f"() => !{T}") and text_in('.sp-made') == [], text_in('.sp-made'))
    js("() => document.querySelector('#toast .toast-act').click()"); pg.wait_for_timeout(200)
    ok('with Undo', js(f"() => !!{T}") and len(text_in('.sp-made')) == 1)

    # ---------- several tasks at once ----------
    PATHS, WATER, HOSE = 'Draw the paths between the beds', 'Say how much water each bed needs', 'Buy a new hose'
    put('inbox/u2.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'thread': 'mcp:s1', 'summary': 'Three.', 'changes': [{'do': 'add-tasks', 'tasks': [{'text': PATHS}, {'text': WATER, 'shift': 'create'}, {'text': HOSE, 'shift': 'errand'}]}]})
    settle(); settle(); until(pg, "() => document.querySelectorAll('#sidePanel .sp-made').length === 2", 4000)
    rows = lambda: js("() => [...[...document.querySelectorAll('#sidePanel .sp-made')].pop().querySelectorAll('.lc-att')].map(e => { const g = e.querySelector('.sp-go'), b = g && g.querySelector('[data-bot]'); return [e.querySelector('.ld-task, .lc-att-link, a').textContent, !!(g && g.querySelector('button')), g && g.querySelector('.sp-did') ? g.querySelector('.sp-did').textContent : '', b ? b.dataset.bot : '']; })")
    start = lambda: (clear(), pg.click('#sidePanel .sp-go button'), until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000), sends())[-1]
    ok('each has Start on it on its own row, an errand none, and one model over them all', [r[1] for r in rows()] == [True, True, False] and pg.locator(BOT).count() == 1 and bot_words(pg, BOT).endswith('Sonnet 5.6, Low'), [rows(), pg.locator(BOT).count()])
    pg.click(BOT); opt('[data-ultra]'); opt('[data-effort="high"]'); d = start()
    ok('a press sends that one alone, on what the bot says', len(d) == 1 and PATHS in d[0]['message'] and WATER not in d[0]['message'] and (d[0]['model'], d[0]['effort'], d[0].get('ultracode')) == ('claude-sonnet-5-6', 'high', True), d)
    ok('the focus goes on to the next one', where().startswith('spStart-') and js("() => document.activeElement.closest('.lc-att').textContent").startswith(WATER), where())
    ok('with Ultracode off again for it', 'Ultracode' not in bot_words(pg, BOT) and bot_words(pg, BOT).endswith('Sonnet 5.6, High'), bot_words(pg, BOT))
    going = [thread('mcp:s1', 'Beds', ago=0), thread('mcp:fix', FIX, 'running', 0, folder=GARDEN), thread('mcp:paths1', PATHS, 'running', 0, folder=GARDEN)]
    said(d[0], ok=True, thread='mcp:paths1', env='env-1'); watch(going); settle(); js("() => Chat.refresh()"); pg.wait_for_timeout(100)
    pg.click(BOT); opt('[data-agent="claude-haiku-5-5"]'); opt('[data-effort="max"]'); r = rows()
    ok('a model picked for the next one leaves the first as it went, with the bot of what it runs on', r[0][1] is False and 'Rosa' in r[0][2] and r[0][3] == 'sonnet' and r[1][1] and bot_words(pg, BOT).endswith('Haiku 5.5, Max'), [r, bot_words(pg, BOT)])
    pg.screenshot(path=str(SH / '1780-several-at-once.png'))
    d = start(); ok('and the next goes on that', WATER in d[0]['message'] and (d[0]['model'], d[0]['effort']) == ('claude-haiku-5-5', 'max'), d)
    said(d[0], ok=True, thread='mcp:water1', env='env-1'); js("() => Chat.refresh()"); pg.wait_for_timeout(100)
    ok('once none is left to start, the model goes', pg.locator(BOT).count() == 0 and not any(r[1] for r in rows()), rows())
    js(f"([a]) => {{ const p = getProject('{gp}'); p.todos = p.todos.filter(t => !a.includes(t.text)); T3.keepAgent(p, 'default'); T3.keepEffort(p, 'xhigh'); window.changed(p); Chat.refresh(); }}", [[PATHS, WATER, HOSE]]); pg.wait_for_timeout(100)

    # ---------- what is another leader's (B3) ----------
    clear(); pg.click('#spNew'); pg.wait_for_timeout(80); typing(SLOW); key('Enter'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); d = sends()[0]
    said(d, ok=True, thread='mcp:s2', env='env-1')
    talk = [item(0, 'sent', 0, d['message']), item(2, 'claude', 0, 'On which page?'), item(4, 'you', 0, 'The one with all the beds.', 2), item(6, 'claude', 0, 'This needs a look at the garden\'s own files, and Rosa has them.\n\nHand to: Garden planner', 2)]
    chat('mcp:s2', 'Slow', talk); watch([thread('mcp:s1', 'Beds', ago=5), thread('mcp:s2', 'Slow', ago=0), thread('mcp:fix', FIX, 'running', 0, folder=GARDEN)]); settle(); until(pg, "() => !!document.querySelector('#sidePanel .sp-hand')", 3000)
    last = text_in('.theirs .ch-text')[-1]
    ok('when your words belong to another leader, that leader shows with one button, and the line that says so does not', 'Hand to' not in ' '.join(text_in('.ch-text')) and last.endswith('them.') and 'Rosa Field' in text_in('.sp-hand')[0] and js("() => document.querySelectorAll('#sidePanel .sp-hand button').length") == 1, [last, text_in('.sp-hand')])
    ok('nothing goes before you press it', len(sends()) == 0 or all(x['id'] == d['id'] for x in sends()), sends())
    pg.screenshot(path=str(SH / '1772-hand-over.png'))
    clear(); pg.click('#sidePanel .sp-hand button'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); d = sends()[0]
    told = [d['message'].find(x) for x in (SLOW, 'On which page?', 'The one with all the beds.', 'Rosa has them.')]
    ok('the press sends the whole conversation there as a new talk, hers and yours in their order, and not the line that names the leader', 'secretary' not in d and d['project'] == 'Garden planner' and -1 not in told and told == sorted(told) and 'Hand to' not in d['message'] and d['message'].startswith('Project: Garden planner\nLeader: Rosa Field, Head Gardener\n\n'), d)
    ok('it goes by your own words', d['title'].startswith(SLOW[:30]), d['title'])
    said(d, ok=False, error='T3 did not take it.'); js("() => Chat.refresh()"); pg.wait_for_timeout(120)
    ok('one T3 did not take says so, with the button again', len(text_in('.sp-bad')) == 1 and js("() => document.querySelectorAll('#sidePanel .sp-hand button').length") == 1, text_in('.sp-hand'))
    clear(); pg.click('#sidePanel .sp-hand button'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); d = sends()[0]; said(d, ok=True, thread='mcp:rosa', env='env-1')
    js("() => Chat.refresh()"); pg.wait_for_timeout(120)
    ok('then it says when it went, with a link to follow it', text_in('.sp-bad') == [] and len(text_in('.sp-hand .ld-task')) == 1 and js("() => document.querySelectorAll('#sidePanel .sp-hand button').length") == 0, text_in('.sp-hand'))
    chat('mcp:rosa', 'Slow', [item(0, 'sent', 0, d['message'])], 'running', 1, folder=GARDEN, agent=OPUS); watch([*rows_now, thread('mcp:rosa', 'Slow', 'running', 0, folder=GARDEN)]); settle()
    pg.click('#sidePanel .sp-hand .ld-task'); until(pg, f"() => Chat._test.model('{gp}').on === 't:mcp:rosa'", 3000)
    ok('which opens that talk at its building', js(f"() => Chat._test.model('{gp}').on") == 't:mcp:rosa', js(f"() => Chat._test.model('{gp}').on"))
    sent_on = lambda: js("() => [...document.querySelectorAll('.ch-pop .ch-in > .ch-row.mine, .ch-pop .ch-in > * > .ch-row.mine')].map(r => [r.classList.contains('ch-ran'), r.classList.contains('on'), (r.querySelector('.ch-ran-body') || {}).innerText || ''])")
    until(pg, lambda: [x[0] for x in sent_on()] == [True], 5000); got = sent_on()
    ok('there the conversation is one message of yours, closed', len(got) == 1 and got[0][:2] == [True, False], got)
    pg.click('.ch-pop .ch-ran-h'); pg.wait_for_timeout(150); got = sent_on()
    ok('which opens to all of it', got[0][1] and all(x in got[0][2] for x in (SLOW, 'On which page?', 'The one with all the beds.', 'Rosa has them.')) and 'Rosa Field' not in got[0][2], got)
    pg.screenshot(path=str(SH / '1776-sent-on.png'))
    js("() => { Chat.closeFull(); FullView.close(); MapView.deselect(); }"); pg.wait_for_timeout(200)
    if not is_on(): js("() => Secretary.open('t:mcp:s2')"); opened()
    names = js("() => ['Hand to: Nowhere', 'Hand to: garden planner', '**Hand to:** Garden planner', 'Hand to: Garden planner\\n\\nand more'].map(s => { const h = Secretary._test.handOf('Words.\\n\\n' + s); return h ? [h.p.name, h.text] : null; })")
    ok('only a building the city has, on the last line, is one', names == [None, ['Garden planner', 'Words.'], ['Garden planner', 'Words.'], None], names)

    # what goes along: pictures over several messages, a question answered, the tasks that came of it, and a talk too long to go whole
    whole = lambda items, n, kept=None: js("([items, n, kept, pid]) => Secretary._test.whole({ doc: { id: 'mcp:w', items }, kept: kept || {} }, n, pid)", [items, n, kept, gp])
    said1 = lambda n, by, text, files=0, at=None: {'n': n, 'by': by, 'at': now + (n if at is None else at) * 1000, 'run': 1, 'text': text, 'm': '', 'from': '', 'say': False, 'more': False, 'files': [{'name': f'picture {k + 1}.png', 'file': f'f{n}-{k}.png', 'img': True, 'size': 1} for k in range(files)]}
    w = whole([said1(0, 'you', 'Old [1]', 1), said1(1, 'claude', 'Seen.'), said1(2, 'you', 'Four [4]', 4), said1(3, 'claude', 'Seen too.'), said1(4, 'you', 'More [1]', 4), said1(5, 'claude', 'Hers.\n\nHand to: Garden planner'), said1(6, 'you', 'Later words')], 5)
    ok('the newest 8 pictures go, numbered on through the conversation, in the words as in their names', [f['file'] for f in w['files']] == [f'f2-{k}.png' for k in range(4)] + [f'f4-{k}.png' for k in range(4)] and [f['name'] for f in w['files']] == [f'picture {k + 1}.png' for k in range(8)] and 'Four [4]' in w['body'] and 'More [5]' in w['body'] and 'Old [' in w['body'] and 'Old [1]' not in w['body'], w)
    ok('it ends where the leader was named', 'Hers.' in w['body'] and 'Later words' not in w['body'] and 'Hand to' not in w['body'] and 'mcp:w' not in w['body'], w['body'])
    tid, first1 = js(f"() => getProject('{gp}').todos[0].id"), js(f"() => getProject('{gp}').todos[0].text")
    js("at => { const k = 'nullovation-city:chatSent', v = JSON.parse(localStorage.getItem(k) || '[]'); v.push({ id: 'cs-w', pid: 'secretary', thread: 'mcp:w', kind: 'answer', request: 'r', qs: [{ head: '', q: 'Which bed?', a: 'The long one' }], answers: {}, text: '', at, st: 'one' }); localStorage.setItem(k, JSON.stringify(v)); window.dispatchEvent(new StorageEvent('storage', { key: k })); }", now + 1500)
    w = whole([said1(1, 'you', 'Plant them'), said1(3, 'claude', 'Between.'), said1(5, 'claude', 'Hers.\n\nHand to: Garden planner')], 5, {'did': [{'id': 'd1', 'at': now + 4000, 'pid': gp, 'todos': [tid]}, {'id': 'd2', 'at': now + 4000, 'pid': gp, 'todos': ['gone']}], 'mine': []})
    at1 = [w['body'].find(x) for x in ('Plant them', 'Which bed?', 'The long one', 'Between.', first1, 'Hers.')]
    ok('a question you answered and a task she made stand in their places', -1 not in at1 and at1 == sorted(at1) and 'gone' not in w['body'], [at1, w['body']])
    w = whole([said1(k, 'you' if k % 2 == 0 else 'claude', f'Word {k}. ' + 'x' * 15000) for k in range(12)], 11)
    ok('one too long to go whole keeps its end, within what T3\'s helper takes, and names its thread', len(w['body']) < 120000 and 'Word 11.' in w['body'] and 'Word 0.' not in w['body'] and 'mcp:w' in w['body'], [len(w['body']), w['body'][:600]])
    if not is_on(): js("() => Secretary.open('t:mcp:s2')"); opened()

    # ---------- your own + Task, in her box (B4) ----------
    pg.click('#spNew'); pg.click('#spTask'); pg.wait_for_timeout(120)
    ok('+ Task turns her box into the city\'s own line', js("() => !!document.querySelector('#quickAddIn').closest('#sidePanel')") and where() == 'quickAddIn' and not js("() => document.querySelector('#chText-side').offsetWidth"), where())
    pg.keyboard.type('/garden'); pg.wait_for_timeout(120); r = js("() => { const l = document.querySelector('#sidePanel .qa-list').getBoundingClientRect(), i = document.querySelector('#quickAddIn').getBoundingClientRect(); return [l.height > 10, l.bottom <= i.top + 2, l.top >= 0]; }")
    ok('with the same marks, its list opening upward', r == [True, True, True], r)
    key('Enter'); pg.keyboard.type('Water the tomatoes !tomorrow'); key('Enter'); pg.wait_for_timeout(150)
    W = f"getProject('{gp}').todos.find(t => t.text === 'Water the tomatoes')"
    ok('Enter adds it, and it shows in the conversation with Undo', js(f"() => !!{W} && !!{W}.due") and len(text_in('.sp-own')) == 1 and 'Water the tomatoes' in text_in('.sp-own')[0] and js("() => !!document.querySelector('#sidePanel .sp-undo')") and where() == 'chText-side', [text_in('.sp-own'), where()])
    js("() => document.querySelector('#sidePanel .sp-undo').click()"); pg.wait_for_timeout(150)
    ok('Undo takes it back out, what you typed in the line again', js(f"() => !{W}") and 'Water the tomatoes' in js("() => document.querySelector('#quickAddIn').value") and text_in('.sp-own') == [], js("() => document.querySelector('#quickAddIn') && document.querySelector('#quickAddIn').value"))
    key('Enter'); pg.wait_for_timeout(150); js(f"() => {{ {W}.text = 'Water the tomatoes, both rows'; changed(getProject('{gp}')); Chat.refresh(); }}"); pg.wait_for_timeout(120)
    ok('one changed since has no Undo', len(text_in('.sp-own')) == 1 and not js("() => document.querySelector('#sidePanel .sp-undo')"), text_in('.sp-own'))
    clear(); typing('And how much water does one need?'); key('Enter'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); said(sends()[0], ok=True, thread='mcp:s3', env='env-1')
    ok('what you added before your first words is part of that conversation', js("() => { const x = Secretary._test.store().talks.find(t => t.id === 'mcp:s3'); return x && x.mine.length; }") == 1, store()['talks'][:1])
    pg.click('#spTask'); pg.wait_for_timeout(80); key('Escape')
    ok('Esc leaves the line for her box, and she stays', is_on() and not js("() => Secretary._test.adding()") and where() == 'chText-side', where())

    # ---------- what she suggests over the box (E1) ----------
    js(f"() => {{ const p = getProject('{hall}'), t = p.todos[0]; t.due = ymd(); const r = getProject('{gp}').todos.find(x => x.text === 'Publish the app'); r.round = {{ ...makeRound({{ round: {{ config: {{ title: 'Shops, Round 1' }}, questions: [{{ id: 'A1', title: 'A1', question: 'One?', options: ['Yes', 'No'] }}] }}, answers: null }}, 'r.json') }}; persistNow(); Chat.refresh(); }}")
    pg.click('#spNew'); pg.wait_for_timeout(150); c = chips()
    ok('in a new talk: a round to finish, and what is due today', [x[1] for x in c][:2] == ['Shops, Round 1', js(f"() => getProject('{hall}').todos[0].text")], c)
    js("() => { window.__wiz = 0; const was = Rounds.wizard; Rounds.wizard = (p, t) => { if (t.round && t.round.title === 'Shops, Round 1') window.__wiz++; Rounds.wizard = was; }; }")
    clear(); pg.click('#spChip0'); pg.wait_for_timeout(150)
    ok('the round opens in the wizard, and no Claude is asked', js('() => window.__wiz') == 1 and sends() == [], [js('() => window.__wiz'), sends()])
    typing('the beds overlap when dragged fast, still'); c = chips()
    ok('words of an open task: it is one already, and opens', [x[1] for x in c] == [FIX], c)
    typing('tell Garden planner to check the paths'); c = chips()
    ok('a building\'s name: straight to its leader', [x[1] for x in c] == ['Garden planner'] and 'Rosa' in c[0][0], c)
    pg.screenshot(path=str(SH / '1773-suggests.png'))
    clear(); pg.click('#spChip0'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); d = sends()[0]
    ok('which sends the words there, and keeps a row here to follow them by', 'secretary' not in d and d['project'] == 'Garden planner' and d['message'].endswith('tell Garden planner to check the paths') and len(text_in('.sp-hand')) == 1 and js("() => document.querySelector('#chText-side').value") == '', [d, text_in('.ch-in')])
    said(d, ok=True, thread='mcp:paths', env='env-1')
    pg.click('#spNew'); js("() => pasted()"); until(pg, "() => Chat.sideBox.files() === 1 && !document.querySelector('#sidePanel .cf-b.wait')", 3000); pg.wait_for_timeout(100); c = chips()
    ok('a picture with no words: make a task of it, or what it is', len(c) == 2, c)
    clear(); pg.click('#spChip0'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); d = sends()[0]
    ok('and the first sends it so', d.get('secretary') is True and len(d.get('files') or []) == 1 and '[1]' in d['message'], d)
    said(d, ok=True, thread='mcp:s4', env='env-1')
    pic = {**d['files'][0], 'size': 900}; chat('mcp:s4', 'Picture', [item(0, 'sent', 0, d['message'], files=[pic]), item(2, 'claude', 0, 'Two beds overlap there.\n\nHand to: Garden planner')]); watch([thread('mcp:s4', 'Picture', ago=0)]); settle(); until(pg, "() => !!document.querySelector('#sidePanel .sp-hand button')", 3000)
    clear(); pg.click('#sidePanel .sp-hand button'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); d = sends()[0]
    ok('sent on to a leader, its picture goes too', [f['file'] for f in d.get('files') or []] == [pic['file']] and '[1]' in d['message'] and 'Two beds overlap there.' in d['message'], d)
    said(d, ok=True, thread='mcp:seen', env='env-1'); chat('mcp:seen', 'Picture', [item(0, 'sent', 0, d['message'], files=[pic])], 'running', 1, folder=GARDEN, agent=OPUS); watch([*rows_now, thread('mcp:seen', 'Picture', 'running', 0, folder=GARDEN)]); settle()
    pg.click('#sidePanel .sp-hand .ld-task'); until(pg, "() => !!document.querySelector('.ch-pop .ch-ran-h')", 5000); pg.click('.ch-pop .ch-ran-h'); until(pg, "() => { const i = document.querySelector('.ch-pop .ch-ran-body .cf-shot img'); return !!i && i.naturalWidth > 0; }", 4000)
    ok('and shows there in the conversation once it is open', js("() => document.querySelectorAll('.ch-pop .ch-ran-body .cf-shot').length") == 1)
    pg.screenshot(path=str(SH / '1777-sent-on-picture.png'))
    js("() => { Chat.closeFull(); FullView.close(); MapView.deselect(); }"); pg.wait_for_timeout(200)
    if not is_on(): js("() => Secretary.open('t:mcp:s4')"); opened()

    # ---------- her conversations ----------
    watch([thread('mcp:s1', 'Beds', ago=5), thread('mcp:s2', 'Slow', ago=3), thread('mcp:s3', 'Water', ago=2), thread('mcp:s4', 'Picture', ago=1), thread('mcp:fix', FIX, 'running', 0, folder=GARDEN)]); settle()
    pg.click('#spList'); pg.wait_for_timeout(120); rs = lambda: js("() => [...document.querySelectorAll('#sidePanel .ch-tile-b')].map(b => b.dataset.k)")
    got = rs()
    ok('the list has them all, the newest first, and the row of the words that went straight to Rosa', {'t:mcp:s1', 't:mcp:s2', 't:mcp:s3', 't:mcp:s4'} <= set(got) and sum(k.startswith('o:') for k in got) == 1 and [k for k in got if k in ('t:mcp:s1', 't:mcp:s2', 't:mcp:s3')] == ['t:mcp:s3', 't:mcp:s2', 't:mcp:s1'], got)
    fate = js("() => Object.fromEntries(Chat.rows('secretary').map(r => [r.key, r.color]))")
    ok('each says what became of it, in a color of its own: a task, words sent on, an answer', len({fate['t:mcp:s1'], fate['t:mcp:s2'], fate['t:mcp:s3']}) == 3 and next(t for t in store()['talks'] if t['id'] == 'mcp:s1')['how']['k'] == 'task', fate)
    pg.screenshot(path=str(SH / '1774-her-conversations.png'))
    js("() => document.querySelector('#sidePanel [data-k=\"t:mcp:s2\"]').closest('.ch-tile').querySelector('.ch-x').click()"); pg.wait_for_timeout(150)
    watch(); settle()
    ok('the x closes one, and it stays closed when T3 names it again', 't:mcp:s2' not in rs(), rs())
    js("() => document.querySelector('#toast .toast-act').click()"); pg.wait_for_timeout(150)
    ok('Undo brings it back with what came of it', 't:mcp:s2' in rs() and js("() => Chat.rows('secretary').find(r => r.key === 't:mcp:s2').color") == fate['t:mcp:s2'], rs())
    # ---------- Done, and what the icon says (End a conversation easily, its mock, A2 and B1) ----------
    at, tint = lambda: js("() => Chat.at('secretary')"), lambda: js("() => document.querySelector('#spList').getAttribute('aria-label')")
    chat('mcp:s3', 'Water', [item(0, 'sent', 2, 'How do I water them?'), item(2, 'claude', 1, 'In the morning.'), item(4, 'you', 0, 'And how much water does one need?', 2), item(6, 'claude', 0, 'A litre a day each.', 2)])
    chat('mcp:s4', 'Picture', [item(0, 'sent', 0, 'Make a task of it. [1]'), item(2, 'claude', 0, 'Which building is it for?')])
    idle = [thread('mcp:s1', 'Beds', ago=5), thread('mcp:s2', 'Slow', ago=3), thread('mcp:s3', 'Water', ago=0), thread('mcp:s4', 'Picture', ago=0)]; watch(idle); settle()
    js("() => Chat.select('secretary', 't:mcp:s4')"); pg.wait_for_timeout(200); js("() => Chat.select('secretary', 't:mcp:s3')"); pg.click('#spList'); pg.wait_for_timeout(300)
    last = lambda: js("() => { const e = document.querySelector('#sidePanel .ch-in').lastElementChild; return !!e.querySelector('#spDone'); }")
    ok('Done stands under her last answer, alone there, and the icon is at rest', done() == 1 and last() and sign() == {'work': False, 'beats': False, 'dot': False}, [done(), sign(), text_in('.ch-in')])
    pg.wait_for_timeout(1800); others = [thread('mcp:s1', 'Beds', 'running', 0), *idle[1:3], thread('mcp:s4', 'Picture', ago=0)]      # answered after you left it: only the watcher says so
    js("() => document.querySelector('#spList').focus()"); quiet = tint(); watch(others); settle()
    ok('another at work and one handed back: it beats and wears the dot, and says both', sign() == {'work': True, 'beats': True, 'dot': True} and tint() != quiet and at() == 't:mcp:s3', [sign(), tint()])
    ok('drawn again, it keeps the keyboard\'s focus', where() == 'spList', where())
    pg.screenshot(path=str(SH / '1775-done-and-the-icon.png'))
    js("() => document.body.classList.add('m-still')"); ok('on Still it does not beat, and stays coral', sign() == {'work': True, 'beats': False, 'dot': True}, sign()); js("() => document.body.classList.remove('m-still')")
    pg.click('#spTask'); pg.wait_for_timeout(120); ok('while you add a task Done is out of the way', not pg.locator('#spDone').is_visible()); pg.click('#spTask'); pg.wait_for_timeout(120)
    n = len(rs()); pg.click('#spDone'); pg.wait_for_timeout(200)
    ok('one press ends it and leaves you in a new talk, in the box', at() == 'new' and len(rs()) == n - 1 and 'mcp:s3' not in [t['id'] for t in store()['talks']] and where() == 'chText-side' and done() == 0, [at(), rs(), where()])
    js("() => document.querySelector('#toast .toast-act').click()"); pg.wait_for_timeout(200)
    ok('Undo brings it back, in view', at() == 't:mcp:s3' and len(rs()) == n and done() == 1, [at(), rs()])
    # no Done while words of yours are on their way to her (Hide Done while your message is on its way)
    WATER, MORE = [item(0, 'sent', 2, 'How do I water them?'), item(2, 'claude', 1, 'In the morning.')], 'And in the winter?'
    mark, sent = lambda: js("() => { const e = [...document.querySelectorAll('#sidePanel .mine')].pop(); return [e.innerText.includes('And in the winter?'), e.classList.contains('pending')]; }"), lambda: [(x['kind'], x['st']) for x in js("() => Chat._test.sent()") if x['thread'] == 'mcp:s3']
    def write(): clear(); typing(MORE); key('Enter'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); return sends()[0]
    d = write(); ok('from the press of Enter your words are on their way, and Done is gone', mark() == [True, True] and sent() == [('say', 'clock')] and done() == 0, [mark(), sent(), done(), text_in('.ch-in')])
    pg.screenshot(path=str(SH / '1778-on-its-way.png'))
    watch(others); settle(); ok('the watcher still saying she is through brings no Done back', sent() == [('say', 'clock')] and done() == 0, [sent(), done()])
    said(d, ok=False, error='T3 did not take it.'); ok('words T3 did not take are on no way: Done is there again', sent() == [('say', 'bad')] and done() == 1, [sent(), done()])
    clear(); pg.click('#sidePanel .ch-again'); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/send-'))", 3000); ok('sent again, it goes', sent() == [('say', 'clock')] and done() == 0, [sent(), done()])
    said(sends()[0], ok=True, thread='mcp:s3', env='env-1'); ok('T3 has them: none yet', sent() == [('say', 'one')] and done() == 0, [sent(), done()])
    late = [thread('mcp:s3', 'Water', ago=0) if x['id'] == 'mcp:s3' else x for x in others]; watch(late); settle()
    ok('nor when the watcher looked just before she began', js("() => T3.watchedThread('mcp:s3').updated > Chat._test.sent().find(x => x.thread === 'mcp:s3').at") and done() == 0, [sent(), done()])
    chat('mcp:s3', 'Water', [*WATER, item(4, 'you', 0, MORE, 2)], 'running', 2); watch([{**x, 'status': 'running'} if x['id'] == 'mcp:s3' else x for x in late]); until(pg, "() => !Chat._test.sent().some(x => x.thread === 'mcp:s3') && !!document.querySelector('#sidePanel .typing')", 4000); none = done()
    chat('mcp:s3', 'Water', [*WATER, item(4, 'you', 0, MORE, 2), item(6, 'claude', 0, 'Once a week.', 2)], queued=[{'run': 'r3', 'text': 'And indoors?'}]); watch(late); until(pg, "() => document.querySelector('#sidePanel .ch-in').innerText.includes('And indoors?') && !document.querySelector('#sidePanel .typing')", 4000)
    ok('none while she works, nor while words of yours wait for her next turn', none == 0 and sent() == [] and done() == 0 and 'And indoors?' in ' '.join(text_in('.mine')), [none, sent(), done(), text_in('.ch-in')])
    chat('mcp:s3', 'Water', [*WATER, item(4, 'you', 0, MORE, 2), item(6, 'claude', 0, 'Once a week.', 2)]); watch(others); until(pg, "() => !!document.querySelector('#spDone')", 4000); ok('once she answered it stands under her answer again', done() == 1 and last(), [done(), text_in('.ch-in')])
    js("() => Chat.select('secretary', 't:mcp:s4')"); pg.wait_for_timeout(200); ok('the dot goes once you open the one handed back', sign()['dot'] is False and sign()['work'], sign())
    js("() => Chat.select('secretary', 't:mcp:s1')"); pg.wait_for_timeout(200); ok('one at work has no Done', done() == 0)
    ow = next(k for k in rs() if k.startswith('o:')); js("k => Chat.select('secretary', k)", ow); pg.wait_for_timeout(200); had = text_in('.ch-in')
    ok('words that went straight to a leader have it too', done() == 1 and last()); pg.click('#spDone'); pg.wait_for_timeout(150); gone = ow not in rs()
    js("() => document.querySelector('#toast .toast-act').click()"); pg.wait_for_timeout(200)
    ok('and come back with Undo as they were', gone and at() == ow and text_in('.ch-in') == had, [gone, at(), text_in('.ch-in')])
    watch(idle); settle(); pg.click('#spList'); pg.wait_for_timeout(120)
    key('Escape'); ok('Esc closes the list first', is_on() and not js("() => Secretary._test.listing()"))
    key('Escape'); ok('then her', not is_on())
    watch([*rows_now, thread('mcp:own', 'Started in T3', ago=0, last='Here it is.')]); settle(); until(pg, "() => !!document.querySelector('#btnSide .sp-bn')", 3000)
    ok('one begun in her folder from T3 itself comes in, and her button counts it', js("() => Secretary._test.store().talks.some(t => t.id === 'mcp:own')") and js("() => document.querySelector('#btnSide .sp-bn').textContent") == '1', js("() => document.querySelector('#btnSide').textContent"))
    pg.click('#btnSide'); opened(); pg.wait_for_timeout(200)
    ok('which she opens on, and the count goes', js("() => Chat.at('secretary')") == 't:mcp:own' and not js("() => document.querySelector('#btnSide .sp-bn')"), js("() => Chat.at('secretary')"))
    key('Escape'); pg.wait_for_timeout(250)

    # ---------- from any window of the PC (A2) ----------
    call = lambda ago=0, front=False: (put('t3/call.json', {'app': 'nullovation-city', 'kind': 't3-call', 'version': 1, 'at': js('() => Date.now()') - ago, 'front': front}), js("() => Secretary._test.called()"), pg.wait_for_timeout(120))
    call(ago=5 * M)
    ok('an old one does nothing, and goes too', not is_on() and not has('t3/call.json'))
    call()
    ok('the watcher\'s word that the key was pressed elsewhere opens her, and is taken', is_on() and not has('t3/call.json'), has('t3/call.json'))
    call()
    ok('with her open already it goes to her box', is_on() and where() == 'chText-side', where())
    call(front=True)
    ok('pressed while the city is in front, it closes her as the key does', not is_on())
    say = lambda: js("() => [document.querySelector('#btnSide').title, T3.watchWords()]")
    held = say(); watch(secretary={'folder': DESK, 'key': 'taken'}); taken = say(); watch(); again = say()
    ok('when another program has that key, her button does not name it, and the watcher\'s line in Settings says so', len(taken[0]) < len(held[0]) and len(taken[1]) > len(held[1]) and again == held, [held, taken])

    # ---------- what she knows of the city, out of date (his task "Say when what Proxima knows is out of date") ----------
    def knows(hours, failed, off=True):
        watch(secretary={'folder': DESK, 'key': 'held', 'knows': {'at': js('() => Date.now()') - hours * 60 * M if hours else 0, 'failed': failed, 'off': off}}); js("() => Chat.refresh()")
        return (text_in('.sp-late') or [''])[0] if (box('#sidePanel .sp-late') or {'h': 0})['h'] else ''
    js("() => document.activeElement.blur()"); key(); opened()
    had = js("() => getComputedStyle(document.querySelector('#sidePanel .sp-late')).display")
    ok('up to date, and with a setup that says nothing of it, no line is there', had == 'none' and not knows(3, 0))
    ok('a look or two that failed are tried again with no word', not knows(3, 1) and not knows(3, 2))
    off = knows(3, 3)
    ok('after the third a line over her box says when it last came in', '3' in off and 'Proxima' in off and box('#sidePanel .sp-late')['b'] <= box('#chText-side')['y'], off)
    ok('and she still takes what you type', js("() => !document.querySelector('#chText-side').disabled"))
    pg.screenshot(path=str(SH / '1781-out-of-date.png'))
    ok('why tells a GitHub out of reach from one that answers', knows(3, 3, False) not in ('', off))
    none = knows(0, 1)
    ok('with nothing come in yet, the first failed look is enough, and no time is named', none and none != off and not any(x.isdigit() for x in none), none)
    pg.screenshot(path=str(SH / '1782-knows-nothing-yet.png'))
    pg.click('#spTask'); pg.wait_for_timeout(120)
    ok('+ Task has no line of it', box('#sidePanel .sp-late')['h'] == 0)
    key('Escape')
    ok('it goes as soon as it came in again', not knows(1, 0))
    knows(3, 3); js("() => { const w = T3.watched(); w.at -= 10 * 60e3; Chat.refresh(); }")
    ok('a watcher not heard from says nothing of it', box('#sidePanel .sp-late')['h'] == 0)
    watch(); key('Escape')

    # ---------- with T3 or its setup not there, and who she is ----------
    watch(secretary=None); pg.click('#btnSide'); opened(); pg.click('#spNew') if js("() => !document.querySelector('#spNew').disabled") else None; pg.wait_for_timeout(100)
    ok('with a T3 setup from before her, talking waits and says so, while + Task and the list go on', js("() => document.querySelector('#chText-side').disabled || document.querySelector('#chSend-side').disabled") and not js("() => document.querySelector('#spTask').disabled") and not js("() => document.querySelector('#spList').disabled"), text_in('.ch-box'))
    watch(); key('Escape')
    js("() => { const r = DB.leaders.find(l => l.name === 'Rosa Field'); setHolder('secretary', r.id); persistNow(); Leaders.refreshAll(); }"); pg.wait_for_timeout(120)
    ok('another leader given the position is your secretary at once, by name', js("() => document.querySelector('#btnSide').textContent") == 'Rosa' and js("() => document.querySelector('#khSide').textContent") == 'Rosa')
    js("() => { const r = DB.leaders.find(l => l.name === 'Rosa Field'); r.positions = (r.positions || []).filter(x => x !== 'secretary'); persistNow(); Leaders.refreshAll(); }"); pg.wait_for_timeout(120); js("() => document.activeElement.blur()"); key()
    ok('with no one in it there is no button, no key in the line, and no panel', js("() => document.querySelector('#btnSide').hidden && document.querySelector('.kh-p').hidden") and not is_on() and js("() => !document.querySelector('#toast').hidden"))
    js("() => { setHolder('secretary', DB.leaders.find(l => l.art === 'proxima' || l.name === 'Proxima Pace').id); persistNow(); Leaders.refreshAll(); }"); pg.wait_for_timeout(120)

    # ---------- how wide the window is ----------
    fits = []
    for w in (1640, 1440, 1366, 1200):
        pg.set_viewport_size({'width': w, 'height': 900}); js("() => Secretary.open()"); opened(); pg.wait_for_timeout(80)
        m, t = box('#mapWrap'), box('.map-tools'); fits.append((w, m['r'] == w - 440, t['x'] >= m['x'] and t['r'] <= m['r']))
        js("() => Secretary.close()"); pg.wait_for_timeout(40)
    ok('beside her the map\'s bar fits at every width', all(f[1] and f[2] for f in fits), fits)
    pg.set_viewport_size({'width': 1100, 'height': 900}); js("() => Secretary.open()"); opened()
    ok('in a window too narrow for both she lies over the map', box('#mapWrap')['r'] == 1100 and box('#sidePanel')['r'] == 1100, [box('#mapWrap'), box('#sidePanel')])
    js("() => Secretary.close()"); pg.set_viewport_size({'width': 1920, 'height': 1000})
    js("() => document.body.classList.add('m-still')"); js("() => Secretary.open()")
    ok('on Still she is there at once', js("() => getComputedStyle(document.querySelector('#sidePanel')).transitionProperty === 'none' || getComputedStyle(document.querySelector('#sidePanel')).transitionDuration === '0s'"))
    js("() => { Secretary.close(); document.body.classList.remove('m-still'); }")
    ctx.close()

    # ---------- a phone ----------
    ctx, pg = city(390, 800, has_touch=True, is_mobile=True); js = pg.evaluate
    js("() => document.activeElement && document.activeElement.blur()"); pg.keyboard.press('p'); pg.keyboard.press('Backquote'); pg.wait_for_timeout(100)
    ok('a phone has none of it: nothing is sent to Claude from there', js("() => document.querySelector('#btnSide').hidden && !Secretary.isOpen() && !Secretary.can()"))
    ctx.close()
    b.close()
ok('no console errors', not errors, errors[:5])
