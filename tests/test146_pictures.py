"""Pass 146: pictures and files where you write to a leader (his task "Pasting images in the chat"; Pictures in the Chat,
Round 1). Pasted or dropped, each waits over your words, a small one with its x and its number; its number goes among the
words as a gold square; Enter sends it all as one message. In a conversation they show over the words, those pasted in T3
and those Claude shows too, and a click opens one large. The conversations and the T3 watcher's word are written by hand
here, with the Claude folder held in memory; test147 has the helper and the watcher."""
import json, re, sys
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
FAKE = FAKE.replace("let buf = '';", "let buf = ''; if (window.__cfull) fail('QuotaExceededError');").replace("buf += d;", "if (window.__cslow) await new Promise(r => setTimeout(r, window.__cslow)); if (d instanceof Blob) buf = d; else buf += d;")      # a picture is written as it is
OPENED = """window.__opened = []; window.__cmark = true;
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web[+]dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
/* a screenshot, drawn: w by h, its words over a colored ground */
window.shotOf = (w, h, words, color = '#3E6B4F', type = 'image/png', name = 'image.png') => new Promise(done => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = w; c.height = h;
  g.fillStyle = color; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,.14)'; for (let x = 0; x < w; x += 40) for (let y = 0; y < h; y += 40) if ((x + y) / 40 % 2) g.fillRect(x, y, 40, 40);
  g.fillStyle = '#FFF3DC'; g.font = Math.max(14, w / 12) + 'px sans-serif'; g.fillText(words, w / 12, h / 2); c.toBlob(b => done(new File([b], name, { type: b.type })), type); });
window.give = (kind, sel, files, text = '') => { const dt = new DataTransfer(); for (const f of files) dt.items.add(f); if (text) dt.setData('text/plain', text); const el = sel ? document.querySelector(sel) : document.body;
  const e = kind === 'paste' ? new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true }) : new DragEvent(kind, { dataTransfer: dt, bubbles: true, cancelable: true }); el.dispatchEvent(e); return e.defaultPrevented; };"""
GARDEN = 'C:\\Work\\Garden planner'
BEDS, ICONS = 'Draw the beds on a grid', 'Add plant icons'
OPUS = {'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'high', 'ultracode': False}
ASK = {'request': 'req-1', 'questions': [{'id': 'q1', 'header': 'Path', 'question': 'Which path do you mean?', 'multi': False, 'custom': True, 'options': [{'label': 'The wide one', 'description': ''}, {'label': 'The narrow one', 'description': ''}]}]}
ABLE = ['organizes', 'attacking', 'going', 'letting', 'trying', 'tuning', 'using', 'reviewing', 'several', 'ultracode', 'committing', 'readFirst', 'waving', 'stopping', 'answering', 'chats', 'files']
M = 60_000

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-146')) { sessionStorage.setItem('nc-146', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
    ctx.add_init_script(FAKE); ctx.add_init_script(OPENED)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof Chat !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=30000, polling=200)
    pg.wait_for_timeout(700)
    js = pg.evaluate
    js("() => News._test.typeMs(0)")
    now = js('() => Date.now()')
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    task = lambda name: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(name)})"
    js(f"""() => {{ const p = getProject('{gp}'), at = Date.now(); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Rosa Field', role: 'Head Gardener', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id;
      const th = (id, title) => [{{ id, env: 'env-1234', agent: 'Opus 5.6', effort: 'high', kind: 'build', title, at: at - 6e6, last: at - 18e5 }}];
      {task(BEDS)}.threads = th('mcp:beds', {json.dumps(BEDS)}); {task(ICONS)}.threads = th('mcp:icons', {json.dumps(ICONS)}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)

    def put(path, doc):
        js("([k, v]) => { if (k.includes('/')) window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) }); else window.__put(k, v); }", [path, doc])
    def shot(name, *a): js("async ([n, a]) => { const f = await shotOf(...a); window.__sub.set('t3/files/' + n, { text: f, t: Date.now() }); }", [name, list(a)])
    kept = lambda: js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/files/')).map(k => k.slice(9)).sort()")
    def item(n, by, ago, text, run=1, **o):
        return {'n': n, 'by': by, 'at': now - int(ago * M) if ago else js('() => Date.now()'), 'run': run, 'text': text, **({} if by == 'claude' else {'m': f'm{n}', 'read': True}), **o}
    def chat(tid, title, items, status='completed', turn=0, **o):
        put('t3/chats/' + tid.replace(':', '_') + '.json', {'app': 'nullovation-city', 'kind': 't3-chat', 'version': 1, 'at': js('() => Date.now()'), 'id': tid, 'env': 'env-1234', 'title': title, 'folder': GARDEN, 'status': status, 'updated': items[-1]['at'], 'turn': turn, 'items': items, 'agent': OPUS, **o})
    def thread(tid, title, status='completed', ago=1, **o):
        return {'id': tid, 'env': 'env-1234', 'title': title, 'status': status, 'folder': GARDEN, 'model': 'claude-opus-5-6', 'updated': now - int(ago * M), 'created': now - 90 * M, 'background': 0, 'last': {'text': '', 'more': False, 'at': now - int(ago * M)}, 'asks': [], 'approval': False, **o}
    def watch(threads, able=ABLE):
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1234', 'threads': threads, 'models': [], 'defaults': {'global': OPUS, 'projects': []}, **{k: 1 for k in able}})
        js("() => T3.readWatch()"); pg.wait_for_timeout(120)
    def session(sid, state, tid, task='', since=5, ago=1, **o):
        put(sid + '.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': sid, 'state': state, 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': task, 'ask': task, 'reply': '', 'entry': 't3-code', 'thread': tid,
            'at': now - int(ago * M), 'since': now - int(since * M), 'started': now - 90 * M, **o})
    settle = lambda: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(200))

    # ---------- a building with nothing going on ----------
    watch([]); js(f"() => {{ MapView.select('{gp}'); FullView.open('{gp}'); }}"); pg.wait_for_timeout(600)
    pg.locator('#pvLeader').scroll_into_view_if_needed(); pg.click('#chText-mid'); js("async () => { give('paste', '#chText-mid', [await shotOf(640, 360, 'What is this?'), await shotOf(300, 360, 'And this?', '#6B4F3E')]); }"); until(pg, "() => document.querySelectorAll('#pvLeader .cf-b img:not(.off)').length === 2"); pg.wait_for_timeout(150)
    d = js("() => { const r = s => document.querySelector('#pvLeader ' + s).getBoundingClientRect(), a = r('.cf-strip'), b = r('.ch-box-row'), h = r('.ch-newhead'); return [document.querySelector('#pvLeader .ch').classList.contains('alone'), h.bottom <= a.top + 8 && a.bottom <= b.top + 1, a.width > 300]; }")
    ok('a new talk on a building with nothing going on takes pictures too, right over the box', d == [True, True, True], d)
    pg.locator('#pvLeader').screenshot(path=SH / '1468-alone.png')
    js("() => { while (document.querySelector('#pvLeader .cf-x')) document.querySelector('#pvLeader .cf-x').click(); FullView.close(); }"); pg.wait_for_timeout(300)

    # ---------- a garden with two conversations, pictures in one of them ----------
    shot('att-0001.png', 720, 420, 'The path is 12 px', '#3E6B4F'); shot('att-0002.png', 300, 420, 'The plan', '#6B4F3E'); shot('c-beds01.png', 260, 180, 'New beds', '#4F3E6B')
    beds = [item(0, 'you', 60, 'The path is too narrow, here against [2].', files=[{'name': 'image.png', 'size': 73000, 'file': 'att-0001.png'}, {'name': 'image.png', 'size': 41000, 'file': 'att-0002.png'}]),
            item(2, 'claude', 58, 'It is wider now, and the beds follow it:\n\n![the new beds](<C:/a folder/beds.png>)\n\nThe old look is in ![the old one](C:/gone/old.png).', pics={'<C:/a folder/beds.png>': 'c-beds01.png'}),
            item(4, 'you', 40, '', 2, files=[{'name': 'image.png', 'size': 41000, 'file': 'att-0002.png'}]), item(6, 'claude', 39, 'That is the plan from March.', 2),
            item(8, 'you', 30, 'Take the numbers from this', 3, files=[{'name': 'beds.csv', 'size': 2100}]), item(10, 'claude', 29, 'Taken.', 3)]
    icons = [item(0, 'you', 200, 'Draw them small.'), item(3, 'claude', 190, 'Thirty icons, drawn at 16 px.')]
    chat('mcp:beds', BEDS, beds); chat('mcp:icons', ICONS, icons)
    session('s-beds', 'done', 'mcp:beds', BEDS, 40, 29); session('s-icons', 'done', 'mcp:icons', ICONS, 200, 190)
    BOTH = lambda **k: [thread('mcp:beds', BEDS, **{'ago': 29, **k}), thread('mcp:icons', ICONS, ago=190)]
    watch(BOTH()); settle()
    js(f"() => {{ MapView.select('{gp}'); FullView.open('{gp}'); }}"); pg.wait_for_timeout(600)
    pick = lambda key: (js("k => document.querySelector('#pvLeader .ch-tile-b[data-k=\"' + k + '\"]').click()", key), pg.wait_for_timeout(200))
    pick('t:mcp:beds'); until(pg, "() => document.querySelectorAll('#pvLeader .cf-shot img:not(.off)').length === 4")
    pg.wait_for_timeout(200)

    # ---------- in a conversation ----------
    SHOWN = """() => [...document.querySelectorAll('ROOT .ch-in > .ch-row')].map(r => ({ mine: r.classList.contains('mine'), pics: [...r.querySelectorAll('.cf-shot')].map(x => x.dataset.file), nums: [...r.querySelectorAll('.cf-shots .cf-n')].map(x => x.textContent),
      docs: [...r.querySelectorAll('.cf-doc b[dir]')].map(x => x.textContent), text: [...r.querySelectorAll('.ch-text p:not(.ch-gapline)')].map(x => x.textContent).join(' / '), refs: [...r.querySelectorAll('.cf-ref')].map(x => x.textContent) }))"""
    shown = lambda root='#pvLeader': js(SHOWN.replace('ROOT', root))
    d = shown()
    ok('two pictures he pasted in T3 show over his words, side by side with their numbers, and a number in the words is a square of its own', d[0]['pics'] == ['att-0001.png', 'att-0002.png'] and d[0]['nums'] == ['1', '2'] and d[0]['refs'] == ['2'] and d[0]['text'] == 'The path is too narrow, here against 2.', d[0])
    ok('one with no words is the picture alone, with no number', d[2]['pics'] == ['att-0002.png'] and d[2]['nums'] == [] and d[2]['text'] == '', d[2])
    ok('what is no picture is its name', d[4]['docs'] == ['beds.csv'] and d[4]['pics'] == [] and d[4]['text'] == 'Take the numbers from this', d[4])
    gone = js("() => [...document.querySelectorAll('#pvLeader .ch-row.theirs a.md-a')].map(a => a.textContent)")
    ok('a picture Claude shows is drawn where it put it, and one gone from the PC stays a link', d[1]['pics'] == ['c-beds01.png'] and gone == ['the old one'], (d[1], gone))
    ratio = js("() => [...document.querySelectorAll('#pvLeader .cf-shot img')].map(i => { const r = i.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), Math.abs(r.width / r.height - i.naturalWidth / i.naturalHeight) < .03]; })")
    ok('each keeps its shape, at most 200 px high inside the building, several 130', all(x[2] for x in ratio) and max(x[1] for x in ratio) <= 200 and max(x[1] for x in ratio[:2]) <= 130, ratio)
    f = js("() => { const v = Chat._test.view('mid'); return v.flow.scrollHeight - v.flow.scrollTop - v.flow.clientHeight; }")
    ok('the newest words stay in view while the pictures come in', f < 3, f)
    pg.locator('#pvLeader').scroll_into_view_if_needed(); pg.locator('#pvLeader').screenshot(path=SH / '1460-inside.png')

    # ---------- one, large ----------
    look = lambda: js("""() => { const v = document.querySelector('.cf-view'); if (!v) return null; const i = v.querySelector('img'), r = i.getBoundingClientRect(); return { n: v.querySelector('.cf-v-n').textContent, s: v.querySelector('.cf-v-s').textContent, w: Math.round(r.width), px: getComputedStyle(i).imageRendering, on: v.contains(document.activeElement) }; }""")
    js("() => Chat.openFull(getProject('%s'))" % gp); pg.wait_for_timeout(300); pg.screenshot(path=SH / '1461-large.png')
    js("() => document.querySelectorAll('.ch-full .cf-shot')[0].click()"); until(pg, "() => /720/.test(document.querySelector('.cf-v-s').textContent)"); v = look()
    ok('a click opens a picture large, over everything, at its own size', v == {'n': '1 of 4', 's': '720 by 420', 'w': 720, 'px': 'auto', 'on': True}, v)
    pg.screenshot(path=SH / '1462-view.png')
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(100); a = look(); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(100); v = look()
    ok('the arrows go through the conversation\'s, a small one at twice its size, its pixels sharp', a['n'] == '2 of 4' and v['n'] == '3 of 4' and v['s'] == '260 by 180, at twice its size' and v['w'] == 520 and v['px'] == 'pixelated', (a, v))
    pg.keyboard.press('ArrowLeft'); pg.keyboard.press('ArrowLeft'); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(100); v = look()
    ok('round past the first to the last', v['n'] == '4 of 4', v)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc closes it alone, the conversation still open large', look() is None and js("() => Chat.isFull()"))
    js("() => document.querySelector('.ch-full .cf-ref').click()"); pg.wait_for_timeout(150); v = look(); pg.mouse.click(60, 700); pg.wait_for_timeout(100)
    ok('a click on a number in the words opens its picture, and one beside it closes it', v['n'] == '2 of 4' and look() is None and js("() => Chat.isFull()"), v)

    # ---------- pasting into the box ----------
    BOX = """s => { const v = Chat._test.view(s); return { n: [...v.files.querySelectorAll('.cf-one')].map(x => [x.querySelector('.cf-n').textContent, x.classList.contains('doc') ? x.querySelector('b[dir]').textContent : x.querySelector('.cf-b').tagName]), text: v.ta.value, hidden: v.files.hidden, hint: v.ta.placeholder, ink: v.ink.classList.contains('on') ? [...v.paint.querySelectorAll('.cf-ink')].map(x => x.textContent) : null, go: v.go.dataset.s }; }"""
    box = lambda s='full': js(BOX, s)
    paste = lambda shots, sel='#chText-full', text='': (js("async ([l, sel, text]) => give('paste', sel, await Promise.all(l.map(a => a.name ? new File([a.data], a.name, { type: a.type || '' }) : shotOf(...a))), text)", [shots, sel, text]), pg.wait_for_timeout(60), until(pg, "() => !document.querySelector('.cf-b.wait')"), pg.wait_for_timeout(60))
    js("() => { window.__said = []; const t = document.querySelector('#toast'); new MutationObserver(() => { if (t.classList.contains('show') && window.__said[window.__said.length - 1] !== t.textContent) window.__said.push(t.textContent); }).observe(t, { attributes: true, childList: true }); }")
    toasts = lambda: js("() => window.__said.splice(0)")
    TELL = {'name': 'beds.csv', 'data': 'plant,row\nbasil,2', 'type': 'text/csv'}
    was = kept(); pg.click('#chText-full')
    paste([[900, 500, 'Too narrow']]); d = box(); new = [k for k in kept() if k not in was]
    ok('a picture pasted waits over the words, a small one with its number, and is in the Claude folder already', d['n'] == [['1', 'BUTTON']] and d['text'] == '' and len(new) == 1 and re.fullmatch(r'cf-[a-z0-9]+\.png', new[0]), (d, new))
    ok('the box says you can write about it or send it as it is', d['hint'] == 'Say something about it, or send it as it is' and d['go'] == 'send', d)
    pg.keyboard.type('The path here is too narrow, it should be like '); paste([[400, 500, 'Like this', '#6B4F3E']]); pg.keyboard.type('and the numbers are in '); paste([TELL]); d = box()
    ok('one pasted among the words puts its number there, right where the caret is', d['text'] == 'The path here is too narrow, it should be like [2] and the numbers are in [3] ' and d['n'] == [['1', 'BUTTON'], ['2', 'BUTTON'], ['3', 'beds.csv']], d)
    same = js("""() => { const v = Chat._test.view('full'), a = getComputedStyle(v.ta), b = getComputedStyle(v.paint), t = v.ta.getBoundingClientRect(), q = v.paint.getBoundingClientRect(); const c = document.createElement('canvas').getContext('2d'); c.font = a.font;
      const s = v.paint.querySelector('.cf-ink').getBoundingClientRect(), at = v.ta.value.indexOf('[2]');
      return [['font', 'lineHeight', 'letterSpacing', 'paddingLeft', 'paddingTop'].every(k => a[k] === b[k]), a.color, Math.abs(q.left - t.left - v.ta.clientLeft) < .6 && Math.abs(q.top - t.top - v.ta.clientTop) < .6, Math.abs(s.left - q.left - parseFloat(b.paddingLeft) - c.measureText(v.ta.value.slice(0, at)).width) < 1.5]; }""")
    ok('the numbers read as squares in the box, laid exactly where the letters are', d['ink'] == ['[2]', '[3]'] and same == [True, 'rgba(0, 0, 0, 0)', True, True], (d['ink'], same))
    pg.screenshot(path=SH / '1463-box.png')
    pg.keyboard.press('Backspace'); pg.keyboard.press('Backspace'); one = box()['text']; pg.keyboard.press('Control+z'); back = box()['text']
    ok('one Backspace takes a number whole, and Ctrl+Z brings it back', one == 'The path here is too narrow, it should be like [2] and the numbers are in ' and '[3]' in back, (one, back))
    js("() => { const t = document.querySelector('#chText-full'); t.setSelectionRange(8, 8); }"); js("() => document.querySelectorAll('.ch-full .cf-strip .cf-n')[0].click()"); pg.wait_for_timeout(60); d = box()
    ok('a click on a number puts it in the words, where the caret was', d['text'].startswith('The path [1] here is too narrow') and js("() => document.activeElement.id") == 'chText-full', d['text'])
    js("() => document.querySelectorAll('.ch-full .cf-strip .cf-b')[1].click()"); pg.wait_for_timeout(150); v = look(); pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
    ok('a small one opens large too, among those waiting', v['n'] == '2 of 2' and v['s'] == '400 by 500' and js("() => Chat.isFull()"), v)
    first = js("() => ChatFiles._test.box(ChatFiles._test.keys()[0])[0].file")
    js("() => document.querySelectorAll('.ch-full .cf-strip .cf-x')[0].click()"); pg.wait_for_timeout(120); d = box()
    ok('one taken out goes from the words and from the folder, and the rest are numbered again', d['n'] == [['1', 'BUTTON'], ['2', 'beds.csv']] and d['text'].startswith('The path here is too narrow, it should be like [1] and the numbers are in [2]') and first not in kept(), d)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); d = box('mid')
    ok('closed, the small panel has the same waiting', not js("() => Chat.isFull()") and d['n'] == [['1', 'BUTTON'], ['2', 'beds.csv']] and '[1]' in d['text'], d)
    pick('t:mcp:icons'); e = box('mid'); pick('t:mcp:beds'); d = box('mid')
    ok('each conversation keeps its own', e['n'] == [] and e['hidden'] and e['text'] == '' and len(d['n']) == 2, (e, d))
    pg.locator('#pvLeader').screenshot(path=SH / '1464-box-inside.png')

    # ---------- sending ----------
    sends = lambda: js("() => { const l = [...window.__sub.entries()].filter(([k]) => k.startsWith('t3/send-')).map(([k, f]) => JSON.parse(f.text)); return l.sort((a, b) => a.at - b.at); }")
    clear = lambda: js("() => { for (const k of [...window.__sub.keys()]) if (k.startsWith('t3/send-')) window.__sub.delete(k); window.__opened.length = 0; }")
    def answer(doc, **o): put('t3/' + doc['id'] + '.done.json', {'app': 'nullovation-city', 'kind': 't3-sent', 'version': 1, 'id': doc['id'], 'at': js('() => Date.now()'), 'ok': True, 'thread': doc.get('thread') or 'mcp:new', 'env': 'env-1234', **o}); js("k => window.__sub.delete(k)", 't3/send-' + doc['id'] + '.json'); pg.wait_for_timeout(1300)
    clear(); pg.click('#chText-mid'); pg.keyboard.press('Control+End'); pg.keyboard.press('Enter'); pg.wait_for_timeout(250); s = sends(); d = box('mid')
    files = s[0].get('files') if s else None
    ok('Enter sends it all as one message, each file named so Claude can tell which number it is', len(s) == 1 and s[0]['action'] == 'reply' and s[0]['thread'] == 'mcp:beds' and s[0]['message'].strip() == 'The path here is too narrow, it should be like [1] and the numbers are in [2]'
       and [f['name'] for f in files] == ['picture 1.png', '2 beds.csv'] and all(f['file'] in kept() for f in files) and js('() => window.__opened') == ['nullovation-t3:send/' + s[0]['id']], s)
    ok('the box is empty after', d['n'] == [] and d['hidden'] and d['text'] == '' and d['ink'] is None, d)
    m = shown()[-1]
    ok('and the message is there at once, with its picture, the file and the numbers', m['mine'] and len(m['pics']) == 1 and m['docs'] == ['beds.csv'] and sorted(m['nums']) == ['1', '2'] and m['refs'] == ['1', '2'], m)
    pg.locator('#pvLeader').screenshot(path=SH / '1465-sent.png')
    answer(s[0], message='m12', files=2)
    chat('mcp:beds', BEDS, beds + [item(12, 'sent', 0, s[0]['message'], 4)]); until(pg, "() => !Chat._test.sent().length"); pg.wait_for_timeout(200)
    m = shown()[-1]
    ok('once T3 has it, it shows what it held, though nothing says so but what this browser kept', js("() => Chat._test.sent().length") == 0 and len(m['pics']) == 1 and m['docs'] == ['beds.csv'] and m['refs'] == ['1', '2'], m)
    watch(BOTH(status='running', ago=0)); session('s-beds', 'working', 'mcp:beds', BEDS, 1, 0); settle()
    chat('mcp:beds', BEDS, beds + [item(12, 'sent', 0, s[0]['message'], 4)], 'running', 4); pg.wait_for_timeout(900)
    stop = box('mid')['go']; clear(); pg.click('#chText-mid'); paste([[300, 200, 'As it is']], '#chText-mid'); d = box('mid'); pg.keyboard.press('Enter'); pg.wait_for_timeout(250); s = sends()
    ok('while Claude works a picture alone turns Stop into Send, and goes with no words, joining its turn', stop == 'stop' and d['go'] == 'send' and len(s) == 1 and s[0]['mode'] == 'steer' and s[0]['message'] == '' and len(s[0]['files']) == 1, (stop, d, s))
    answer(s[0], ok=False, error='T3 did not take it.'); bad = js("() => { const e = document.querySelector('#pvLeader .ch-bad'); return e && e.textContent; }"); clear(); js("() => document.querySelector('#pvLeader .ch-again').click()"); pg.wait_for_timeout(200); r = sends()
    ok('one T3 did not take says so, and Send it sends it again with its picture', bool(bad) and 'Not sent' in bad and len(r) == 1 and r[0]['files'] == s[0]['files'], (bad, r))
    answer(r[0], message='m13', files=1); clear()
    paste([[300, 200, 'Next']], '#chText-mid'); pg.keyboard.type('Then this'); pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(250); s = sends()
    ok('Ctrl+Enter queues it, its picture with it', len(s) == 1 and s[0]['mode'] == 'queue' and len(s[0]['files']) == 1, s)
    answer(s[0], message='m14', queued=True, files=1); clear()

    # ---------- answering a question ----------
    watch(BOTH(status='waiting', ago=0, asks=[ASK])); chat('mcp:beds', BEDS, beds, 'waiting', 4, asks=[ASK]); pg.wait_for_timeout(900)
    paste([[300, 200, 'This one']], '#chText-mid'); pg.click('#chText-mid'); pg.keyboard.press('Enter'); pg.wait_for_timeout(250); s = sends(); m = [x for x in shown() if x['mine']][-1]
    ok('a picture answers Claude\'s question, words or none, and stays with the answer in the conversation', len(s) == 1 and s[0]['action'] == 'answer' and s[0]['answers'] == {'q1': ''} and s[0]['files'][0]['question'] == 'q1' and len(m['pics']) == 1 and m['mine'], (s, m))
    answer(s[0], answered=True, files=1); clear()
    watch(BOTH()); chat('mcp:beds', BEDS, beds); session('s-beds', 'done', 'mcp:beds', BEDS, 40, 29); settle(); pg.wait_for_timeout(700)

    # ---------- a new talk ----------
    js("() => document.querySelector('#chNew-mid').click()"); pg.wait_for_timeout(200)
    paste([[640, 360, 'What is this?']], '#chText-mid'); pg.click('#chText-mid'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300); s = sends()
    row = js("() => document.querySelector('#pvLeader .ch-tile.on .ch-tile-t').textContent")
    ok('a new talk can be a picture alone, going by it until T3 names it', len(s) == 1 and 'thread' not in s[0] and s[0]['message'] == 'Project: Garden planner\nLeader: Rosa Field, Head Gardener\n\n' and s[0]['title'] == 'A picture' and len(s[0]['files']) == 1 and s[0]['untitled'] is True and row == 'A picture', (s, row))
    paste([[200, 200, 'And this']], '#chText-mid'); answer(s[0], thread='mcp:new', files=1)
    chat('mcp:new', 'A picture', [item(0, 'sent', 0, 'Project: Garden planner\nLeader: Rosa Field, Head Gardener', m='m90')]); watch(BOTH() + [thread('mcp:new', 'A picture', ago=0)]); pg.wait_for_timeout(900); d = box('mid'); m = shown()[-1]
    ok('once T3 has it, the conversation holds the picture, no word of the message Claude got, and what waits in its box since', len(m['pics']) == 1 and m['text'] == '' and len(d['n']) == 1, (m, d))
    chat('mcp:new', 'The path by the pond', [item(0, 'sent', 0, 'Project: Garden planner\nLeader: Rosa Field, Head Gardener', m='m90')]); pg.wait_for_timeout(900); row = js("() => document.querySelector('#pvLeader .ch-tile.on .ch-tile-t').textContent")
    ok('named by T3, it goes by that', row == 'The path by the pond', row)
    js("() => document.querySelector('#pvLeader .cf-strip .cf-x').click()"); pg.wait_for_timeout(100); clear()

    # ---------- what is pasted where ----------
    pick('t:mcp:beds'); pg.click('#chText-mid'); toasts()
    paste([[300, 200, 'cells']], '#chText-mid', 'plant\trow'); d = box('mid')
    ok('words win when a paste has both, as cells copied from a sheet do', d['n'] == [], d)
    js("() => Chat.openFull(getProject('%s'))" % gp); pg.wait_for_timeout(300); js("() => document.activeElement.blur()")
    paste([[300, 200, 'anywhere']], None); d = box()
    ok('with the panel large, a picture pasted anywhere goes to its box, the caret with it', len(d['n']) == 1 and js("() => document.activeElement.id") == 'chText-full', d)
    drag = lambda kind, sel, files=True: js("async ([k, s, f]) => give(k, s, f ? [await shotOf(300, 200, 'dropped')] : [], f ? '' : 'words')", [kind, sel, files])
    drag('dragover', '.ch-full .ch-side', False); none = js("() => document.querySelector('.cf-drop')"); took = drag('dragover', '.ch-full .ch-side'); line = js("() => { const e = document.querySelector('.ch-full .ch-body .cf-drop'); return e && e.textContent; }"); pg.screenshot(path=SH / '1466-drop.png')
    ok('one held over the panel says who gets it, wherever it is over it; words held over it say nothing', none is None and took and line == 'Drop it to send it to Rosa', (none, took, line))
    drag('drop', '.ch-full .ch-side'); pg.wait_for_timeout(300); d = box()
    ok('let go, it waits in the box', len(d['n']) == 2 and js("() => !document.querySelector('.cf-drop')"), d)
    ok('beside the panel a file is not taken, nor opened in the city\'s place', drag('dragover', '.ch-pop') and js("() => !document.querySelector('.cf-drop')") and len(box()['n']) == 2)
    toasts(); paste([[60 + k, 60, str(k)] for k in range(8)]); d = box(); t = toasts()
    ok('eight in one message, T3\'s most, and it says the rest stay out', len(d['n']) == 8 and t == ['T3 takes 8 in one message: the last 2 stay out.'], (len(d['n']), t))
    wide = js("() => { const s = Chat._test.view('full').files, b = Chat._test.view('full').box; return s.scrollWidth <= b.clientWidth + 1; }"); pg.screenshot(path=SH / '1467-eight.png')
    ok('eight fit the box', wide)
    js("() => { const k = ChatFiles._test.keys(); while (document.querySelector('.ch-full .cf-x')) document.querySelector('.ch-full .cf-x').click(); }"); pg.wait_for_timeout(200)

    # ---------- what the browser draws again, and what cannot go ----------
    SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="120"><rect width="240" height="120" fill="#7FD6CE"/></svg>'
    one = lambda: js("async () => { const x = ChatFiles._test.box(ChatFiles._test.keys()[0] || '')[0]; if (!x) return null; const f = window.__sub.get('t3/files/' + x.file).text; return { ...x, head: [...new Uint8Array(await f.slice(0, 4).arrayBuffer())], real: f.size }; }")
    drop1 = lambda: (js("() => { const x = document.querySelector('.ch-full .cf-x'); if (x) x.click(); }"), pg.wait_for_timeout(100))
    paste([{'name': 'plan.svg', 'data': SVG, 'type': 'image/svg+xml'}]); x = one(); drop1()
    ok('a picture of a kind T3 does not take is drawn again as a PNG', x and x['img'] and x['name'] == 'plan.png' and x['head'] == [137, 80, 78, 71] and [x['w'], x['h']] == [240, 120], x)
    js("""async () => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 2400; c.height = 1700; const d = g.createImageData(2400, 1700), a = new Uint32Array(d.data.buffer); let s = 7; for (let i = 0; i < a.length; i++) { s = (s * 1664525 + 1013904223) >>> 0; a[i] = 0xFF000000 | (s >>> 8); } g.putImageData(d, 0, 0);
      const b = await new Promise(r => c.toBlob(r)); window.__big = b.size; give('paste', '#chText-full', [new File([b], 'image.png', { type: 'image/png' })]); }"""); until(pg, "() => ChatFiles._test.box(ChatFiles._test.keys()[0] || '').some(x => !x.waits)", 30000); x = one(); drop1()
    ok('one over 10 MB is made smaller, to one T3 takes', js('() => window.__big') > 10485760 and x and x['img'] and x['real'] <= 10485760 and abs(x['w'] / x['h'] - 24 / 17) < .01, (js('() => window.__big'), x))
    toasts(); js("() => give('paste', '#chText-full', [new File([new Uint8Array(51 * 1024 * 1024)], 'all.zip'), new File([], 'nothing.txt'), new File(['not a picture'], 'broken.png', { type: 'image/png' })])"); pg.wait_for_timeout(600); t = toasts(); x = one(); d = box(); drop1()
    ok('one over 50 MB and an empty one stay out, each saying why', t == ['all.zip is over 50 MB, the most T3 takes. nothing.txt is empty.'], t)
    ok('what the browser cannot draw goes as a file', d['n'] == [['1', 'broken.png']] and x and not x['img'] and x['file'].endswith('.png'), (d, x))
    js("() => { window.__cfull = true; }"); paste([[90, 90, 'full']]); t = toasts(); d = box(); js("() => { window.__cfull = false; }")
    ok('one the Claude folder has no room for is said, and does not wait', d['n'] == [] and t == ['image.png could not be saved in the Claude folder.'], (d, t))
    clear(); js("() => { window.__cslow = 500; }"); js("async () => { give('paste', '#chText-full', [await shotOf(500, 300, 'slow')]); }"); pg.wait_for_timeout(120); w8 = js("() => !!document.querySelector('.ch-full .cf-b.wait')"); pg.keyboard.type('Quick'); pg.keyboard.press('Enter'); pg.wait_for_timeout(100); s0 = sends(); pg.wait_for_timeout(900); js("() => { window.__cslow = 0; }"); pg.wait_for_timeout(700); s = sends()
    ok('Enter while one is still being read waits for it, and sends it whole', w8 and s0 == [] and len(s) == 1 and s[0]['message'] == 'Quick' and len(s[0]['files']) == 1, (w8, s0, s))
    if s: answer(s[0], message='m20', files=1)
    clear()

    # ---------- an old setup, and the map ----------
    toasts(); watch(BOTH(), [x for x in ABLE if x != 'files']); paste([[90, 90, 'old']]); t = js("() => [[document.querySelector('#toast').textContent, !!document.querySelector('#toast .toast-act')]]"); d = box(); toasts()
    ok('with the setup from before, a picture says to run the new one, with it there to get', d['n'] == [] and len(t) == 1 and 'once the new T3 setup has run on this PC' in t[0][0] and t[0][1], (d, t))
    ASKS = {**ASK, 'request': 'req-2'}; watch(BOTH(status='waiting', ago=0, asks=[ASKS])); session('s-beds', 'waiting', 'mcp:beds', BEDS, 1, 0, wait='question'); settle(); js("() => { Chat.closeFull(); FullView.close(); }"); pg.wait_for_timeout(300)
    chat('mcp:beds', BEDS, beds + [item(14, 'you', 0, '', 5, files=[{'name': 'image.png', 'size': 41000, 'file': 'att-0002.png'}])], 'waiting', 5, asks=[ASKS]); js(f"() => {{ MapView.select(null); MapView.select('{gp}'); }}"); pg.wait_for_timeout(1200)
    c = js("() => { const e = document.querySelector('#bubble .ch-small'); return e && [!!e.querySelector('.cf-shot'), [...e.querySelectorAll('.mine .ch-text')].map(x => x.textContent.trim())]; }")
    ok('the card on the map names it in words', c == [False, ['A picture']], c)

    # ---------- one that is gone ----------
    watch(BOTH()); chat('mcp:beds', BEDS, beds + [item(14, 'you', 0, 'Where is it?', 5, files=[{'name': 'image.png', 'size': 900, 'file': 'att-0009.png'}], m='m99')]); js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400); pick('t:mcp:beds')
    until(pg, "() => !!document.querySelector('#pvLeader .cf-gone')", 8000); g = js("() => { const e = document.querySelector('#pvLeader .cf-gone'); return e && e.textContent; }")
    ok('a picture whose copy is gone says so in its place', g == 'This picture is no longer kept.', g)

    # ---------- a reload ----------
    n = js("() => Object.keys(ChatFiles._test.kept()).length"); size = js("() => JSON.stringify(DB).includes('cf-')")
    ok('nothing of it goes into the city\'s own data', n >= 2 and not size, (n, size))
    pg.reload(); pg.wait_for_function("() => typeof Chat !== 'undefined' && DB.projects.length === 2", timeout=30000, polling=200); pg.wait_for_timeout(500)
    k = js("() => Object.values(ChatFiles._test.kept()).map(x => x.files.length)")
    ok('what a message sent from here held is known after a reload', len(k) == n and 2 in k, k)
    b.close()
print('PASS no console errors' if not errors else 'FAIL no console errors  ' + repr(errors[:4]))
