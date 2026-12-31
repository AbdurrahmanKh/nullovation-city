"""Copying from a leader's conversation with one button (his task "the blocks of text should be copyiable").

A code block has its button in its corner, wherever Markdown is read: inside a building, large, and in a task's
description, where it does not start writing. A whole message has one beside it, giving it as it was written. Real clicks,
with the Claude folder held in memory and the clipboard read back."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, ready, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN, BEDS = 'C:\\Work\\Garden planner', 'Draw the beds on a grid'
CODE = 'python build.py\n    --out "C:\\Work\\x"   # ' + 'a long line that scrolls ' * 12
SAID = 'Run **this**:\n\n```bash\n' + CODE + '\n```\n\nThen this:\n\n```\none line\n```\n\nand look.'
SHORT = 'Run this:\n\n```\nfirst\n```\n\nThen:\n\n```\none line\n```\n\nand look.'       # no line long enough to wrap while it is written
MINE = 'Show me\n  the *two* ways'
M = 60_000

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1, permissions=['clipboard-read', 'clipboard-write'])
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1'], ['ghosts', '0'], ['motion', 'still']]) localStorage.setItem('nullovation-city:' + k, v); } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof Chat !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=100); ready(pg)
    js = pg.evaluate
    now = js('() => Date.now()')
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    clip = lambda: js('() => navigator.clipboard.readText()').replace('\r\n', '\n')
    clear = lambda: js("() => navigator.clipboard.writeText('-')")
    js(f"""() => {{ const p = getProject('{gp}'), at = Date.now(); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const t = p.todos.find(t => t.text === {json.dumps(BEDS)}); t.description = {json.dumps(SHORT)};
      t.threads = [{{ id: 'mcp:beds', env: 'env-1234', agent: 'Opus 5.6', effort: 'high', kind: 'build', title: t.text, at: at - 6e6, last: at - 18e5 }}]; persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    put = lambda path, doc: js("([k, v]) => window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) })", [path, doc])
    item = lambda n, by, ago, text: {'n': n, 'by': by, 'at': now - ago * M, 'run': 1, 'text': text, **({} if by == 'claude' else {'m': f'm{n}', 'read': True})}
    put('t3/chats/mcp_beds.json', {'app': 'nullovation-city', 'kind': 't3-chat', 'version': 1, 'at': now, 'id': 'mcp:beds', 'env': 'env-1234', 'title': BEDS, 'folder': GARDEN, 'status': 'completed', 'updated': now - 5 * M, 'turn': 0, 'items': [item(0, 'you', 9, MINE), item(2, 'claude', 5, SAID)], 'agent': None})
    put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now, 'running': True, 't3': '0.1.18', 'env': 'env-1234', 'models': [], 'attacking': 1, 'chats': 1, 'files': 1, 'docs': 1,
        'threads': [{'id': 'mcp:beds', 'env': 'env-1234', 'title': BEDS, 'status': 'completed', 'folder': GARDEN, 'model': 'claude-opus-5-6', 'updated': now - 5 * M, 'created': now - 90 * M, 'background': 0, 'last': {'text': SAID, 'more': False, 'at': now - 5 * M}, 'asks': [], 'approval': False}]})
    js("() => T3.readWatch()")
    js(f"() => {{ const p = getProject('{gp}'); FullView.open(p.id); T3.openHere(p, p.todos.find(t => t.text === {json.dumps(BEDS)}).threads[0]); }}")
    big = '.ch-modal'
    until(pg, "() => document.querySelectorAll('.ch-modal .md-copy').length === 2", 5000)
    ok('large, each code block has its button', pg.locator(big + ' .md-copy').count() == 2, pg.locator(big + ' .md-copy').count())
    pg.mouse.move(5, 5); clear()
    pg.locator(big + ' .md-copy').first.click()
    ok('a click copies the block alone, whole and as written', until(pg, lambda: clip() == CODE), clip())
    ok('its icon says so for a moment', js("() => document.querySelector('.ch-modal .md-copy').classList.contains('done')"))
    pg.screenshot(path=str(SH / '1560-copy-large.png'))
    ok('then is a copy button again', until(pg, "() => !document.querySelector('.ch-modal .md-copy.done')", 4000))
    at = js("() => { const x = document.querySelector('.ch-modal .md-code'), pre = x.firstChild, b = x.lastChild, a = b.getBoundingClientRect(); pre.scrollLeft = 200; const c = b.getBoundingClientRect(), r = x.getBoundingClientRect(); return { moved: pre.scrollLeft, same: a.left === c.left, inside: c.right <= r.right && c.top >= r.top && c.bottom <= r.bottom }; }")
    ok('it stays in the corner while a long line scrolls under it', at == {'moved': 200, 'same': True, 'inside': True}, at)

    for who, text in (('theirs', SAID), ('mine', MINE)):
        row = f'{big} .ch-row.{who}'
        pg.mouse.move(5, 5)
        seen = lambda: js("s => getComputedStyle(document.querySelector(s + ' .ch-copy')).opacity", row)
        ok(f'{who}: a message has one, out of sight', pg.locator(row + ' .ch-copy').count() == 1 and seen() == '0', seen())
        clear(); pg.hover(row + ' .ch-text p')
        ok(f'{who}: pointed at, it shows, clear of the words and in view', until(pg, lambda: seen() == '1') and js("s => { const c = document.querySelector(s + ' .ch-copy').getBoundingClientRect(), b = document.querySelector(s + ' .ch-b').getBoundingClientRect(), f = document.querySelector('.ch-modal .ch-flow').getBoundingClientRect(); return (c.left >= b.right || c.right <= b.left) && c.left >= f.left && c.right <= f.right; }", row))
        if who == 'theirs': pg.screenshot(path=str(SH / '1561-copy-message.png'))
        pg.click(row + ' .ch-copy')
        ok(f'{who}: it copies the message as it was written', until(pg, lambda: clip() == text), clip())
    ok('nothing runs past the side of the messages', js("() => { const f = document.querySelector('.ch-modal .ch-flow'); return f.scrollWidth <= f.clientWidth; }"))
    pg.keyboard.press('Escape'); until(pg, "() => !document.querySelector('.ch-modal')", 3000)

    # inside the building, and the description of its task
    clear(); pg.locator('#pvLeader .md-copy').last.click()
    ok('inside the building too', until(pg, lambda: clip() == 'one line'), clip())
    ok('and nothing runs past the side there', js("() => { const f = document.querySelector('#pvLeader .ch-flow'); return f.scrollWidth <= f.clientWidth; }"))
    js(f"() => {{ const p = getProject('{gp}'); FullView.openTask(p.id, p.todos.find(t => t.text === {json.dumps(BEDS)}).id); }}")
    clear(); pg.locator('.pv-desc .md-copy').last.click()
    ok('in a description it copies', until(pg, lambda: clip() == 'one line'), clip())
    ok('and does not start writing', pg.locator('.pv-desc.writing').count() == 0)
    pg.screenshot(path=str(SH / '1562-copy-description.png'))
    # the description's words stay where they are as it goes from read to written
    top = "() => { const e = document.querySelectorAll('.pv-desc p'); return Math.round(e[e.length - 1].getBoundingClientRect().top); }"
    a = js(top); pg.locator('.pv-desc p').first.click(); until(pg, "() => !!document.querySelector('.pv-desc.writing')")
    until(pg, lambda: js(top) == a, 1500)
    ok("written, the words after a block stay where they were", js(top) == a, [a, js(top)])
    pg.keyboard.press('Escape'); js("() => FullView.close()")

    # on the map a message is cut, so it has none
    js("([k, v]) => window.__put(k, v)", ['s-beds.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': 's-beds', 'state': 'done', 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': BEDS, 'ask': BEDS, 'reply': '',
        'entry': 't3-code', 'thread': 'mcp:beds', 'at': now - 5 * M, 'since': now - 9 * M, 'started': now - 90 * M}])
    js("() => { News._test.whole(true); return ClaudeWork.pollNow(); }")
    js(f"() => MapView.select('{gp}')")
    until(pg, "() => !!document.querySelector('.ch-small .md-code')", 4000)
    ok('on the map a cut message shows no button', js("() => { const x = [...document.querySelectorAll('.ch-small .md-copy')]; return x.length > 0 && x.every(b => !b.offsetParent) && !document.querySelector('.ch-small .ch-copy'); }"))
    pg.screenshot(path=str(SH / '1563-copy-map.png'))
    b.close()
print('no console errors' if not errors else 'console errors: ' + repr(errors[:5]))
