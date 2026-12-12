"""The look fixes in the side bar and Settings (0.3.18, from City UX Inspection, Round 3): the side bar's foot in view
(F10.1); the tabs in two rows of four with their names (F11.1, M2); each choice row a dropdown with its icons (F11.4,
as reworked); Saving's order (F11.5); Settings' head and tabs staying at the top, opaque (F11.6, as reworked); one
short line per setting (F11.7); Traffic off crossed out where the bar shows icons only (F11.10); no dots (D2)."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))
def page(b, **kw):
    ctx = b.new_context(**kw); ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    return ctx, pg

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx, pg = page(b, viewport={'width': 1366, 'height': 560}, device_scale_factor=1)
    ev = pg.evaluate

    # ---------- F10.1 ----------
    ev("""() => { const q = DB.projects.find(p => p.name === 'Nullovation City');
      for (let k = 0; k < 8; k++) q.todos.push({ id: 'tx' + k, text: 'A task due this week, number ' + (k + 1), description: '', done: false, doneAt: null, due: ymd(new Date(Date.now() + (k % 5) * 86400000)), milestoneId: null });
      changed(q); }""")
    pg.wait_for_timeout(500)
    foot = ev("() => { const f = document.querySelector('.sb-foot').getBoundingClientRect(); return [Math.round(f.bottom), innerHeight, document.querySelector('#menu').scrollHeight > document.querySelector('#menu').clientHeight]; }")
    ok(f'F10.1 with the lists taller than the window, the foot\'s four buttons stay in view ({foot})', foot[2] and foot[0] <= foot[1])
    pg.screenshot(path=str(SHOTS / '860-foot-in-view.png'), clip={'x': 0, 'y': 0, 'width': 300, 'height': 560})

    # ---------- Settings ----------
    ev("() => { Settings.open(); Settings.showTab('look'); }"); pg.wait_for_timeout(400)
    rows = ev("() => [...new Set([...document.querySelectorAll('#setTabs .set-tab')].map(t => Math.round(t.getBoundingClientRect().top)))].length")
    names = ev("() => [...document.querySelectorAll('#setTabs .set-tab-name')].map(n => n.offsetParent ? n.textContent : '')")
    ok(f'F11.1 the tabs in two rows of four, each with its name ({rows}, {names})', rows == 2 and names == ['City', 'Life', 'Look', 'Sound', 'Projects', 'Saving', 'Links', 'T3'])
    ok('D2 no dots on the tabs or the settings', ev("() => document.querySelectorAll('.set-dot').length") == 0)

    # F11.4: a dropdown
    dd = ev("() => { const r = document.querySelector('#optLight'); return [r.querySelectorAll('.set-dd').length, !!r.querySelector('.set-dd svg'), r.querySelector('.set-dd-label').textContent, r.querySelector('.set-dd-list').hidden]; }")
    ok(f'F11.4 Time of day is one dropdown showing what is picked, with its icon, closed ({dd})', dd[0] == 1 and dd[1] and dd[3])
    pg.click('#optLight .set-dd'); pg.wait_for_timeout(200)
    opts = ev("() => [...document.querySelectorAll('#optLight .set-choice')].map(b => [b.textContent, !!b.querySelector('svg'), b.getAttribute('aria-pressed')])")
    ok(f'opened, every choice with its icon, the picked one marked, the focus on it ({opts})', len(opts) >= 4 and all(o[1] for o in opts) and [o[2] for o in opts].count('true') == 1
       and ev("() => document.activeElement.getAttribute('aria-pressed')") == 'true')
    pg.screenshot(path=str(SHOTS / '861-dropdown.png'), clip={'x': 0, 'y': 0, 'width': 300, 'height': 560})
    pg.keyboard.press('ArrowDown'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok(f'the arrows and Enter pick, the list closing, the focus back on the dropdown ({ev("() => Light.mode")})', ev("() => document.querySelector('#optLight .set-dd-list').hidden") and ev("() => document.activeElement.classList.contains('set-dd')"))
    pg.click('#optLight .set-dd'); pg.wait_for_timeout(150); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc closes it and leaves Settings open', ev("() => document.querySelector('#optLight .set-dd-list').hidden && Settings.isOpen()"))
    pg.click('#optLight .set-dd'); pg.wait_for_timeout(150); pg.mouse.click(900, 300); pg.wait_for_timeout(150)
    ok('a click elsewhere closes it', ev("() => document.querySelector('#optLight .set-dd-list').hidden"))
    ev("() => Settings.set('light', 'auto')")

    # F11.7: short lines
    n = ev("() => { const s = document.querySelector('.set-page[data-tab=look] .set-short'); return s ? [s.textContent, s.parentElement.querySelector('.set-full').hidden, s.parentElement.querySelector('.set-more').title.length] : null; }")
    ok(f'F11.7 a note is one short line, the rest behind a ? with the whole in its tooltip ({n})', n and len(n[0]) < 60 and n[1] and n[2] > len(n[0]))
    pg.click('.set-page[data-tab=look] .set-more'); pg.wait_for_timeout(100)
    ok('the ? opens the whole note in place', not ev("() => document.querySelector('.set-page[data-tab=look] .set-full').hidden"))
    ev("() => Settings.showTab('links')"); pg.wait_for_timeout(150)
    whole = ev("() => ['#btnClaudeSetup', '#btnT3Setup'].map(s => { const b = document.querySelector(s); return b ? [!!b.offsetParent, !b.closest('.note').querySelector('.set-more')] : null; }).filter(Boolean)")
    ok(f'a note that holds a control stays whole, Get the setup in view, no ? (0.3.20) ({whole})', whole and all(v and w for v, w in whole))
    ev("() => Settings.showTab('look')"); pg.wait_for_timeout(150)

    # F11.6: the head stays, opaque
    ev("() => { document.querySelector('#menu').scrollTop = 400; }"); pg.wait_for_timeout(200)
    st = ev("""() => { const t = document.querySelector('.set-top').getBoundingClientRect(), m = document.querySelector('#menu').getBoundingClientRect();
      const bg = getComputedStyle(document.querySelector('.set-top')).backgroundColor;
      const under = document.elementFromPoint(t.left + 150, t.top + t.height / 2); return [Math.round(t.top - m.top), bg, !!under.closest('.set-top')]; }""")
    ok(f'F11.6 scrolled, Settings\' head and tabs stay at the top, on an opaque panel, nothing showing through ({st})', st[0] <= 2 and st[1] not in ('rgba(0, 0, 0, 0)', 'transparent') and st[2])
    pg.screenshot(path=str(SHOTS / '862-settings-head.png'), clip={'x': 0, 'y': 0, 'width': 300, 'height': 560})

    # F11.5: Saving's order
    ev("() => { document.querySelector('#menu').scrollTop = 0; Settings.showTab('saving'); }"); pg.wait_for_timeout(200)
    order = ev("() => [...document.querySelectorAll('.set-page[data-tab=saving] > section h3.set-h')].map(h => h.textContent)")
    ok(f'F11.5 Saving: the data file, Daily backups and Backup first, then the app and Sync (0.3.23, M9) ({order})', order[:5] == ['The data file', 'Daily backups', 'Backup', 'The app', 'Sync'])
    ctx.close()

    # ---------- F11.10: Traffic off on a phone ----------
    ctx, pg = page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ev = pg.evaluate
    cross = lambda: ev("() => getComputedStyle(document.querySelector('#btnTraffic'), '::after').content")
    ok('traffic on: no cross', cross() in ('none', 'normal'))
    pg.tap('#btnTraffic'); pg.wait_for_timeout(200)
    ok(f'F11.10 traffic off: the car crossed out ({cross()})', cross() == '""')
    pg.screenshot(path=str(SHOTS / '863-traffic-off.png'), clip=pg.query_selector('.map-tools').bounding_box())
    b.close()
print(errors or 'no console errors')
