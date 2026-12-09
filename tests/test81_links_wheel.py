"""Notes and links, and the shortcut wheel (0.3.9 and 0.3.10, from the city's UX inspection, journeys J12 and J13,
answered in City UX Inspection, Round 2): a folder link the browser cannot open copies its path and says so (F12.1);
Add link brings its form into view (F12.4); a bad address is told under it (F12.5), and no name is offered for it
(F12.6); the wheel's arrows go the way they point (F13.2). The link icon picker's keys (F12.9) come with the shared
keyboard fixes."""
import functools, http.server, threading
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, ROOT, TEST_CITY

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/index.html'

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=URL.rsplit('/', 1)[0])
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'local resource' not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    ev(f"() => {{ const p = getProject('{gp}'); p.links.push({{ id: 'l_dir', label: 'Garden folder', url: 'C:\\\\Projects\\\\Garden', icon: 'folder', shortcut: true }}, {{ id: 'l_web', label: 'Docs', url: 'https://example.com/docs', icon: 'web', shortcut: true }}, {{ id: 'l_gh', label: 'Repo', url: 'https://github.com/x/garden', icon: 'github', shortcut: true }}); changed(p); FullView.open('{gp}'); }}")
    pg.wait_for_timeout(600)

    # ---------- F12.1: a folder link on a page served over the web ----------
    title = ev("() => [...document.querySelectorAll('#pv .link-btn')].find(a => a.textContent.includes('Garden folder')).title")
    ok(f'served over the web, a folder link says it copies its path ({title})', title == 'Copies the path: C:\\Projects\\Garden')
    n0 = len(ctx.pages)
    ev("() => [...document.querySelectorAll('#pv .link-btn')].find(a => a.textContent.includes('Garden folder')).click()"); pg.wait_for_timeout(500)
    clip = ev("() => navigator.clipboard.readText()")
    ok(f'F12.1 a click copies its path and says how to open folders, and opens no tab ({clip})', clip == 'C:\\Projects\\Garden' and len(ctx.pages) == n0
       and ev("() => document.querySelector('#toast').textContent") == 'Path copied. To open folders in File Explorer, turn it on in Settings, Links.')

    # ---------- F12.4, F12.5, F12.6: Add link ----------
    ev("() => document.querySelector('#pv').scrollTop = 0"); pg.wait_for_timeout(100)
    pg.click('#pvAddLinkBtn'); pg.wait_for_timeout(400)
    box = ev("() => { const r = document.querySelector('.pv-add-link').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), innerHeight]; }")
    ok(f'F12.4 Add link brings its form into view, Add and Cancel with it ({box})', box[1] <= box[2] and box[0] >= 0)
    pg.fill('#pvLinkUrl', 'plaza notes'); pg.wait_for_timeout(100)
    ok(f'F12.6 no name is offered for words that are no address ({ev("() => document.querySelector(\'#pvLinkLabel\').placeholder")})', '%20' not in ev("() => document.querySelector('#pvLinkLabel').placeholder"))
    pg.press('#pvLinkUrl', 'Enter'); pg.wait_for_timeout(200)
    bad = ev("() => { const e = document.querySelector('#pvLinkBad'); return [e.hidden, e.textContent]; }")
    ok(f'F12.5 Add with a bad address says so under it, not in a toast ({bad[1]})', not bad[0] and bad[1].startswith('That address cannot be opened.') and 'cannot be opened' not in ev("() => document.querySelector('#toast').textContent"))
    pg.screenshot(path=str(SHOTS / '810-link-bad.png'), clip=pg.query_selector('.pv-add-link').bounding_box())
    pg.type('#pvLinkUrl', 'x'); pg.wait_for_timeout(100)
    ok('typing again clears it', ev("() => document.querySelector('#pvLinkBad').hidden"))
    pg.fill('#pvLinkUrl', 'https://example.com/plaza-notes'); pg.wait_for_timeout(100)
    ok('a real address is offered its name', ev("() => document.querySelector('#pvLinkLabel').placeholder") != '')
    pg.keyboard.press('Escape'); ev("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- F13.2: the wheel's arrows ----------
    ev(f"() => {{ MapView.select('{gp}'); }}"); pg.wait_for_timeout(500)
    pg.keyboard.press('f'); pg.wait_for_timeout(400)
    items = ev("() => [...document.querySelectorAll('.wheel-item')].map(a => { const r = a.getBoundingClientRect(); return [a.textContent, Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)]; })")
    ok(f'the wheel holds its shortcuts round its middle ({[i[0] for i in items]})', len(items) >= 3)
    cur = lambda: ev("() => document.activeElement.textContent")
    pg.keyboard.press('ArrowUp'); top = cur()
    ok(f'F13.2 Up from nothing picks the one at the top ({top})', top == min(items, key=lambda i: i[2])[0])
    pg.keyboard.press('ArrowDown'); down = cur()
    enter = ev("() => { const e = document.querySelector('.wheel-enter'), r = e.getBoundingClientRect(); return [e.textContent, Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)]; }")
    every = items + [enter]                                           # Enter is among what the arrows reach since 0.3.20 (F13.4)
    ok(f'Down picks what lies below it, a shortcut or Enter under them, not the next in the list ({down})', down in [i[0] for i in every if i[0] != top] and next(i for i in every if i[0] == down)[2] > next(i for i in items if i[0] == top)[2])
    here = next(i for i in every if i[0] == down)
    pg.keyboard.press('ArrowLeft' if here[1] > items[0][1] else 'ArrowRight'); side = cur()
    ok(f'Left or Right picks the one that way ({side})', side != down)
    pg.screenshot(path=str(SHOTS / '811-wheel-arrows.png'))
    b.close()
srv.shutdown()
print(errors or 'no console errors')
