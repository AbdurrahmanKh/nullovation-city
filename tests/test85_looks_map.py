"""The look fixes on the map and the panels (0.3.17, from City UX Inspection, Round 3, the mocks): "? all keys" by the
bar and the ? key (F1.3); a subtle white line round the free plots and a tip over a taken one while planting (F3.4, as
reworked); Particles up top, folded to the one picked, then the buildings, then your own art, the buildings keeping
their shape (F3.11, as reworked); a burst round the task panel's Done check (F4.2); Add on a phone (F4.14); Repeat on
Weekly's line (F5.6). An update's asks first (F7.2) is checked in test60."""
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
    ctx, pg = page(b, viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")

    # ---------- F1.3 ----------
    ok(f'F1.3 the hint by the bar names ? for all keys ({ev("() => document.querySelector(\'.keyhint\').textContent")})', ev("() => document.querySelector('.keyhint').textContent") == 'QEprevious or next·?all keys')
    ev("() => document.activeElement.blur()"); pg.keyboard.press('?'); pg.wait_for_timeout(400)
    ok('the ? key opens Settings on the controls guide', ev("() => Settings.isOpen() && !document.querySelector('#setHelp').hidden && document.querySelector('#setHelpBtn').getAttribute('aria-expanded') === 'true'"))
    ev("() => Settings.close()"); pg.wait_for_timeout(200)

    # ---------- F3.4: planting ----------
    ev("() => MapView.startPlace('Bakery', 'kiosk')"); pg.wait_for_timeout(400)
    a = ev(f"() => {{ const a = MapView.anchors('{gp}'); return [a.baseX, a.baseY - 10]; }}")
    pg.mouse.move(a[0], a[1]); pg.wait_for_timeout(300)
    tip = ev("() => { const t = document.querySelector('#tip'); return t && !t.hidden ? t.textContent : null; }")
    ok(f'F3.4 over a taken plot while planting, a tip says whose it is ({tip})', tip in ('Taken by Garden planner', 'Taken by Nullovation City'))
    pg.screenshot(path=str(SHOTS / '850-plant-white-line.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- F3.11: the Building panel ----------
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    pg.click('.pv-scene'); pg.wait_for_timeout(400)
    order = ev("() => [...document.querySelectorAll('#pvSide > *')].map(e => e.classList[0] + (e.querySelector('h3') ? ':' + e.querySelector('h3').textContent : (e.tagName === 'H3' ? ':' + e.textContent : '')))")
    ok(f'F3.11 Particles up top, then the generic buildings, then your own art ({order})', order.index('pv-h-row:Particles') < order.index('pv-h:Generic buildings') < order.index('pv-own'))
    shown = ev("() => [...document.querySelectorAll('#pvSide .pick-particle')].filter(b => b.offsetParent).map(b => b.dataset.kind)")
    ok(f'Particles folded to the one picked ({shown})', shown == ['stars'])
    pg.click('#pvPartsChange'); pg.wait_for_timeout(200)
    ok('Change opens every kind', ev("() => [...document.querySelectorAll('#pvSide .pick-particle')].filter(b => b.offsetParent).length") > 5)
    pg.click('#pvSide .pick-particle[data-kind="hearts"]'); pg.wait_for_timeout(200)
    shown = ev("() => [...document.querySelectorAll('#pvSide .pick-particle')].filter(b => b.offsetParent).map(b => b.dataset.kind)")
    ok(f'a pick folds it again to the one picked ({shown})', shown == ['hearts'] and ev(f"() => getProject('{gp}').particles") == 'hearts')
    sq = ev("() => [...document.querySelectorAll('#pvSide .pick-art canvas')].map(c => Math.abs(c.clientWidth / c.clientHeight - c.width / c.height)).reduce((m, x) => Math.max(m, x), 0)")
    ok(f'the buildings\' pictures keep their shape ({sq:.3f})', sq < 0.05)
    pg.screenshot(path=str(SHOTS / '851-building-panel.png'), clip=pg.query_selector('#pvSide').bounding_box())
    ev("() => FullView.close()"); pg.wait_for_timeout(200)

    # ---------- F4.2: a burst round the Done check ----------
    tid = ev(f"() => getProject('{gp}').todos.find(t => !t.done).id")
    ev(f"() => {{ FullView.openTask('{gp}', '{tid}'); MapView.setCam && 0; }}"); pg.wait_for_timeout(500)
    ev("() => { const m = MapView.camState(); }")
    ev(f"() => {{ for (let k = 0; k < 6; k++) MapView.hop(1); }}")
    insight = ev(f"() => {{ const a = MapView.anchors('{gp}'), w = document.querySelector('#mapWrap'); return a.topX > FullView.rightEdge() && a.topX < w.clientWidth; }}")
    pg.click('#pvTaskDone'); pg.wait_for_timeout(150)
    burst = ev("() => document.querySelectorAll('.tick-burst img').length")
    ok(f'F4.2 a tick in the task panel bursts round its Done check when the building is out of sight, and not when it shows (in sight: {insight}, {burst} pieces)', (burst == 12) != insight)
    ev("() => FullView.close()"); pg.wait_for_timeout(200)

    # ---------- F5.6: Repeat on Weekly's line ----------
    tid = ev(f"() => getProject('{gp}').todos.find(t => !t.done).id")
    ev(f"() => {{ const t = getProject('{gp}').todos.find(t => t.id === '{tid}'); t.due = ymd(); t.repeat = {{ every: 'week', days: [new Date().getDay()] }}; FullView.openTask('{gp}', '{tid}'); }}"); pg.wait_for_timeout(500)
    d = ev("() => { const s = document.querySelector('#pvRepeat'), lbl = document.querySelector('.pv-fields > :has(+ .pv-repeat)'); return Math.round(Math.abs((lbl.getBoundingClientRect().top + lbl.getBoundingClientRect().height / 2) - (s.getBoundingClientRect().top + s.getBoundingClientRect().height / 2))); }")
    ok(f'F5.6 the Repeat label sits on Weekly\'s line ({d} px apart)', d <= 8)
    ok('Add is not on a computer', not ev("() => { QuickAdd.open(); const b = document.querySelector('#qaAdd'); const s = !!b && !!b.offsetParent; QuickAdd.close(); return s; }"))
    ctx.close()

    # ---------- F4.14: Add on a phone ----------
    ctx, pg = page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ev = pg.evaluate
    ev("() => QuickAdd.open()"); pg.wait_for_timeout(300)
    ev("() => { const i = document.querySelector('#quickAdd input'); i.value = 'Water the beds /Garden-planner'; i.dispatchEvent(new Event('input', { bubbles: true })); }"); pg.wait_for_timeout(200)
    ok('F4.14 on a phone the mark keys end with Add', ev("() => !!document.querySelector('#qaAdd').offsetParent"))
    pg.tap('#qaAdd'); pg.wait_for_timeout(300)
    ok('Add adds the task', ev("() => DB.projects.some(p => p.todos.some(t => t.text === 'Water the beds'))"))
    b.close()
print(errors or 'no console errors')
