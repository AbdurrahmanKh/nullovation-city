"""What a link in a conversation opens (his task "Analyze : everything else in T3"; Everything Else in T3, Round 1, C1).

A click on a link Claude wrote opens a wizard round in the wizard, a document to read over the city, a picture large, and
another conversation in its building's panel, inside a building, large and on the map's card. A document and a picture
come from the T3 watcher (test142 has it), answered here by hand with the Claude folder held in memory. While it cannot
bring them, and for any other link, the click goes where it went before."""
import json, re
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, ready, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
# links to the PC are noted, never followed; the watcher answers what is in window.__pc
HOOK = """window.__opened = []; window.__cmark = true; window.__pc = {}; window.__asks = []; window.__slow = 0;
document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[href]'), u = a ? a.getAttribute('href') : '';
  if (a && !e.defaultPrevented && !/^#/.test(u)) { e.preventDefault(); window.__opened.push(u); } });
setInterval(() => { for (const [k, f] of [...window.__sub]) { if (!k.startsWith('t3/chat-ask-')) continue; const d = JSON.parse(f.text); if (d.do !== 'file') continue;
  window.__sub.delete(k); window.__asks.push([d.thread, d.path]); const got = window.__pc[d.path];
  if (got !== 'silent') setTimeout(() => window.__sub.set('t3/' + d.id + '.done.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-sent', version: 1, id: d.id, at: Date.now(), ...(got || { ok: false, why: 'It is not there any more.' }) }), t: Date.now() }), window.__slow); } }, 40);
window.shotOf = async (w, h, c) => { const v = document.createElement('canvas'); v.width = w; v.height = h; const g = v.getContext('2d'); g.fillStyle = c; g.fillRect(0, 0, w, h); return new Uint8Array(await (await new Promise(r => v.toBlob(r))).arrayBuffer()); };"""
GARDEN = 'C:\\Work\\Garden planner'
BEDS, ICONS = 'Draw the beds on a grid', 'Add plant icons'
PLAN, SHOT, ROUND = 'C:\\Work\\Garden planner\\Docs here\\plan.md', 'C:\\Work\\Garden planner\\shot.png', 'D:\\City data\\Claude\\wizard-rounds\\2026-12-31-paths-round1.json'
DOC = '# The plan\n\nBeds first. See [the soil](soil/notes.md), [the drawing](../shot.png), [its site](https://example.com/plan) and ![](../shot.png)\n\n- [ ] Order seeds\n\n```\n[as written](soil/notes.md)\n```\n\n| Bed | Plants |\n| --- | --- |\n| 1 | Basil |\n'
M = 60_000

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-150')) { sessionStorage.setItem('nc-150', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1'], ['ghosts', '0'], ['motion', 'still']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
    ctx.add_init_script(FAKE); ctx.add_init_script(HOOK)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof Chat !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=100); ready(pg)
    js = pg.evaluate
    now = js('() => Date.now()')
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    other = js("() => DB.projects.find(p => p.name !== 'Garden planner').id")
    js(f"""() => {{ const p = getProject('{gp}'), at = Date.now(); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const th = (id, title) => [{{ id, env: 'env-1234', agent: 'Opus 5.6', effort: 'high', kind: 'build', title, at: at - 6e6, last: at - 18e5 }}];
      p.todos.find(t => t.text === {json.dumps(BEDS)}).threads = th('mcp:beds', {json.dumps(BEDS)});
      const q = getProject('{other}'), t = q.todos.find(isOpenTask); t.threads = th('mcp:far', t.text); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    put = lambda path, doc: js("([k, v]) => window.__sub.set(k, { text: typeof v === 'string' ? v : JSON.stringify(v), t: Date.now() + (window.__ct++) })", [path, doc])
    item = lambda n, by, ago, text: {'n': n, 'by': by, 'at': now - ago * M, 'run': 1, 'text': text, **({} if by == 'claude' else {'m': f'm{n}', 'read': True})}
    def chat(tid, title, items, folder=GARDEN):
        put('t3/chats/' + tid.replace(':', '_') + '.json', {'app': 'nullovation-city', 'kind': 't3-chat', 'version': 1, 'at': now, 'id': tid, 'env': 'env-1234', 'title': title, 'folder': folder, 'status': 'completed', 'updated': items[-1]['at'], 'turn': 0, 'items': items, 'agent': None})
    def watch(**o):
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1234', 'models': [], 'attacking': 1, 'chats': 1, 'files': 1, 'docs': 1,
            'threads': [{'id': 'mcp:beds', 'env': 'env-1234', 'title': BEDS, 'status': 'completed', 'folder': GARDEN, 'model': 'claude-opus-5-6', 'updated': now - 5 * M, 'created': now - 90 * M, 'background': 0, 'last': {'text': '', 'more': False, 'at': now - 5 * M}, 'asks': [], 'approval': False}], **o})
        js("() => T3.readWatch()"); pg.wait_for_timeout(150)
    LINKS = [('the round', ROUND.replace('\\', '/').replace(' ', '%20')), ('the plan', PLAN + ':12'), ('the shot', SHOT.replace('\\', '/')), ('the far talk', 't3-thread://v2/env-1234/mcp:far'), ('an old talk', 't3code://threads/env-1234/mcp%3Aold'),
             ('a mock', 'C:\\Work\\mock.html'), ('some code', 'C:\\Work\\a.js:3'), ('the web', 'https://example.com/x'), ('gone', 'C:\\Work\\gone.md'), ('no round', 'D:\\City data\\Claude\\wizard-rounds\\none.json'), ('another round', 'C:\\Other\\wizard-rounds\\x.json'), ('no picture', 'C:\\Work\\gone.png')]
    chat('mcp:beds', BEDS, [item(0, 'you', 9, 'Show me'), item(2, 'claude', 5, 'Here:\n\n' + '\n'.join(f'- [{t}](<{u}>)' for t, u in LINKS))])
    chat('mcp:far', 'Far', [item(0, 'you', 90, 'Far question'), item(2, 'claude', 80, 'The far answer.')], 'C:\\Far')
    chat('mcp:old', 'Old', [item(0, 'you', 900, 'Old question'), item(2, 'claude', 800, 'The old answer.')])
    watch()
    link = lambda t, at='#pvLeader': f'{at} a.md-a:text-is("{t}")'
    opened = lambda: js("() => window.__opened.splice(0)")
    asks = lambda: js("() => window.__asks.splice(0)")
    is_doc = lambda: js("() => { const m = document.querySelector('.doc-read'); return m && { title: m.querySelector('#pnTitle').textContent, dir: m.querySelector('.df-ms').textContent, text: m.querySelector('.md').innerText, wait: !!m.querySelector('.dl-wait') }; }")
    js(f"() => {{ const p = getProject('{gp}'); FullView.open(p.id); T3.openHere(p, p.todos.find(t => t.text === {json.dumps(BEDS)}).threads[0]); }}")
    until(pg, "() => !!document.querySelector('.ch-modal a.md-a')", 5000)
    ok('the conversation is there, large, with its links', js("() => document.querySelectorAll('.ch-modal a.md-a').length") == len(LINKS), js("() => document.querySelectorAll('.ch-modal a.md-a').length"))
    big = '.ch-modal'

    # ---------- a document ----------
    pg.hover(link('the plan', big)); t1 = pg.get_attribute(link('the plan', big), 'title')
    pg.hover(link('the round', big)); t2 = pg.get_attribute(link('the round', big), 'title')
    pg.hover(link('a mock', big)); t3 = pg.get_attribute(link('a mock', big), 'title')
    ok('pointed at, a link says where it opens', t1.endswith(PLAN) and t2.endswith(ROUND) and t3.endswith('mock.html') and len({t1[:-len(PLAN)], t2[:-len(ROUND)], t3.split('C:')[0]}) == 3, [t1, t2, t3])
    js("([k, v]) => { window.__pc[k] = v; window.__slow = 500; }", [PLAN, {'ok': True, 'text': '\ufeff' + DOC}])
    pg.click(link('the plan', big)); pg.wait_for_timeout(150); d = is_doc()
    ok('a click on a document opens it over the city at once, saying it is being read', d and d['title'] == 'plan.md' and d['dir'] == PLAN[:PLAN.rindex('\\')] and d['wait'], d)
    until(pg, "() => !!document.querySelector('.doc-read .md-h1')", 4000); d = is_doc()
    ok('then it reads as it should look: its title, a table, a box that does not tick, a code block as written', d and not d['wait'] and d['text'].startswith('The plan') and js("() => [document.querySelectorAll('.doc-read table').length, document.querySelector('.doc-read input.cb').disabled, document.querySelector('.doc-read pre').textContent.trim()]") == [1, True, '[as written](soil/notes.md)'], d)
    ok('asked of the watcher by the conversation it is in and its path, the line number off it, and nothing went to the PC', asks() == [['mcp:beds', PLAN]] and opened() == [] and js("() => ![...window.__sub.keys()].some(k => /done\\.json$/.test(k))"))
    pg.screenshot(path=str(SH / '1500-document.png'))
    hrefs = js("() => [...document.querySelectorAll('.doc-read a.md-a')].map(a => [a.textContent, a.dataset.href.replace(/[<>]/g, '')])")
    ok('a link beside it goes by its whole path, a picture in it is a link that opens it', hrefs == [['the soil', GARDEN + '\\Docs here\\soil\\notes.md'], ['the drawing', SHOT], ['its site', 'https://example.com/plan'], [SOME, SHOT]], hrefs)
    js("([k, v, s]) => { window.__pc[k] = v; window.__slow = 0; }", [GARDEN + '\\Docs here\\soil\\notes.md', {'ok': True, 'text': 'Loam.'}, 0])
    pg.click(link('the soil', '.doc-read')); until(pg, "() => /Loam/.test((document.querySelector('.doc-read .md') || {}).textContent)", 4000); d = is_doc()
    ok('a document it links to opens in its place', d and d['title'] == 'notes.md' and d['text'] == 'Loam.' and js("() => document.querySelectorAll('.doc-read').length") == 1, d)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc closes it alone, the conversation still open under it', not is_doc() and js('() => Chat.isFull()'))
    asks(); pg.click(link('gone', big)); until(pg, "() => /not there/.test((document.querySelector('.doc-read .md') || {}).textContent)", 4000); d = is_doc()
    pg.click('#dlShow'); ok('one that is gone says so, with a button to where the link itself goes', d and d['text'] == 'It is not there any more.' and opened() == ['file:///C:/Work/gone.md'], d)
    pg.keyboard.press('Escape')
    js("k => { window.__pc[k] = 'silent'; T3._test.times(15000, 180000, 600); }", PLAN)
    pg.click(link('the plan', big)); w0 = is_doc()
    until(pg, "() => (document.querySelector('.doc-read .md') || {}).innerText !== %s" % json.dumps((w0 or {}).get('text')), 4000); d = is_doc()
    ok('and one the watcher never answers does not wait for ever: it says something else', w0 and d and w0['wait'] and d['wait'] and d['text'] != w0['text'], [w0, d]); pg.keyboard.press('Escape'); js("() => T3._test.times(15000, 180000)")

    # ---------- a picture ----------
    js("async k => { window.__sub.set('t3/files/c-shot01.png', { text: await shotOf(300, 200, '#7FD6B5'), t: Date.now() }); window.__pc[k] = { ok: true, file: 'c-shot01.png' }; }", SHOT)
    pg.click(link('the shot', big)); until(pg, "() => { const i = document.querySelector('.cf-view img'); return i && i.naturalWidth === 300; }", 4000)
    ok('a picture opens large over the city', js("() => { const i = document.querySelector('.cf-view img'); return i ? i.naturalWidth : 0; }") == 300 and opened() == [])
    pg.screenshot(path=str(SH / '1501-picture.png')); pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
    pg.click(link('no picture', big)); until(pg, "() => window.__opened.length > 0", 4000)
    ok('one that is gone goes where its link goes', opened() == ['file:///C:/Work/gone.png'] and not js("() => ChatFiles.isOpen()"))

    # ---------- a wizard round ----------
    q = {'config': {'title': 'Paths, Round 1'}, 'questions': [{'id': 'A1', 'title': 'Width', 'question': 'How wide?', 'options': ['One', 'Two']}]}
    put('wizard-rounds/2026-12-31-paths-round1.json', q)
    pg.click(link('the round', big)); until(pg, "() => window.__opened.length > 0", 4000); o = opened()
    said = js("s => { const pad = s.replace(/-/g, '+').replace(/_/g, '/'); return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(pad), c => c.charCodeAt(0)))); }", o[0].split('open/', 1)[-1] if o and 'open/' not in o[0] else o[0].split('open/')[1]) if o else None
    ok('a round opens in the wizard, named by its file and title, as Wizard it opens it', len(o) == 1 and o[0].startswith('web+dwizard:open/') and said == {'file': '2026-12-31-paths-round1.json', 'title': 'Paths, Round 1'}, (o, said))
    js("() => localStorage.setItem('nullovation-city:wizardOpen', 'tab')"); pg.click(link('the round', big)); until(pg, "() => window.__opened.length > 0", 4000); o = opened()
    ok('in a tab, with Browser tab picked in Settings', len(o) == 1 and re.match(r'https://.*#open=', o[0]), o); js("() => localStorage.removeItem('nullovation-city:wizardOpen')")
    pg.click(link('no round', big)); until(pg, "() => window.__opened.length > 0", 4000); pg.click(link('another round', big)); pg.wait_for_timeout(200)
    o = opened(); ok('one that is not in the city\'s folder goes where its link goes', o == ['file:///D:/City%20data/Claude/wizard-rounds/none.json', 'file:///C:/Other/wizard-rounds/x.json'], o)

    # ---------- the rest as before ----------
    asks()
    for t in ('a mock', 'some code', 'the web'): pg.click(link(t, big))
    o = opened(); ok('a web page, code and an address go where they went', o == ['file:///C:/Work/mock.html', 'file:///C:/Work/a.js', 'https://example.com/x'] and asks() == [], o)
    pg.click(link('the plan', big), modifiers=['Control']); ok('and so does any link with Ctrl held', opened() == ['file:///' + PLAN.replace('\\', '/').replace(' ', '%20')] and not is_doc())

    # ---------- another conversation ----------
    lit = lambda: js("() => { const m = document.querySelector('.ch-modal'); return m && [m.getAttribute('aria-label'), m.querySelector('.ch-in').innerText.includes('The far answer.'), m.querySelector('.ch-in').innerText.includes('The old answer.')]; }")
    far = js(f"() => getProject('{other}').name")
    pg.click(link('the far talk', big)); until(pg, "() => /The far answer/.test(document.querySelector('.ch-modal .ch-in').innerText)", 5000)
    ok('a conversation it names opens here, in the panel of the building whose task keeps it', lit()[0].endswith(far) and lit()[1:] == [True, False] and opened() == [], lit())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)

    # ---------- inside the building, and on the map's card ----------
    until(pg, "() => !!document.querySelector('#pvLeader a.md-a')", 5000)
    js("([k, v]) => { window.__pc[k] = v; }", [PLAN, {'ok': True, 'text': DOC}])
    pg.click(link('the plan')); until(pg, "() => !!document.querySelector('.doc-read .md-h1')", 4000)
    ok('inside the building too', (is_doc() or {}).get('title') == 'plan.md'); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc goes back to the building, its link with the focus', not is_doc() and js("() => [FullView.live(), document.activeElement.textContent]") == [True, 'the plan'], js("() => document.activeElement.textContent"))
    pg.click(link('an old talk')); until(pg, "() => /The old answer/.test((document.querySelector('.ch-modal .ch-in') || {}).innerText)", 5000)
    ok('a conversation no task keeps and T3 no longer lists opens in the building you are in, whole', lit()[0].endswith('Garden planner') and lit()[1:] == [False, True], lit())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)

    pg.keyboard.press('Escape'); js("() => FullView.live() && FullView.close()"); pg.wait_for_timeout(200)
    js("([k, v]) => window.__put(k, v)", ['s-beds.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': 's-beds', 'state': 'done', 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': BEDS, 'ask': BEDS, 'reply': '',
        'entry': 't3-code', 'thread': 'mcp:beds', 'at': now - 5 * M, 'since': now - 9 * M, 'started': now - 90 * M}])
    js("() => { News._test.whole(true); return ClaudeWork.pollNow(); }"); pg.wait_for_timeout(300); js(f"() => MapView.select('{gp}')")
    until(pg, "() => !!document.querySelector('.ch-small a.md-a')", 5000)
    js("t => [...document.querySelectorAll('.ch-small a.md-a')].find(a => a.textContent === t).click()", 'the plan'); until(pg, "() => !!document.querySelector('.doc-read .md-h1')", 4000)
    ok('and from the card on the map, which stays as it is', (is_doc() or {}).get('title') == 'plan.md' and not js('() => Chat.isFull()') and opened() == [], is_doc()); pg.keyboard.press('Escape')

    # ---------- a watcher from before, T3 closed ----------
    for how, o in (('a watcher from before', {'docs': 0}), ('T3 closed', {'running': False})):
        watch(**o); asks(); opened()
        js(f"() => {{ const p = getProject('{gp}'); T3.openHere(p, p.todos.find(t => t.text === {json.dumps(BEDS)}).threads[0]); }}"); until(pg, "() => !!document.querySelector('.ch-modal a.md-a')", 5000)
        pg.click(link('the plan', big)); pg.click(link('the shot', big)); pg.wait_for_timeout(150); got = opened()
        ok(f'with {how}, a file goes where its link goes', len(got) == 2 and not is_doc() and asks() == [], got)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('no console errors', not errors, errors[:5])
    b.close()
