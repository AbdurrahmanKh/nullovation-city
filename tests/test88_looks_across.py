"""The look fixes across the city (0.3.19, from City UX Inspection, Round 3, the mocks): the main buttons a deeper pink
with white words at 4.5 to 1 or more (X1, M3); News' badges with a dark outline (X2, M4); a toast's buttons in a row
of their own, each on one line, under the words on a phone (X8); and numbers in the body font, where the pixel font's 2
read as 8 and its 5 as S (X15)."""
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
def lum(rgb):
    c = [x / 255 for x in rgb]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)
rgb = lambda s: tuple(int(x) for x in s[s.index('(') + 1:s.index(')')].split(',')[:3])
TOAST = "() => toast('Task added: Water the beds every morning before work.', '', [{ label: 'Open', run() {} }, { label: 'Undo', run() {} }])"

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx, pg = page(b, viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ev = pg.evaluate

    # ---------- X1: the main buttons ----------
    ev("() => { Settings.open(); Settings.showTab('look'); }"); pg.wait_for_timeout(300)
    st = ev("() => { const b = document.createElement('button'); b.className = 'btn btn-accent'; b.textContent = 'Add'; document.body.append(b); const s = getComputedStyle(b); const r = [s.backgroundColor, s.color]; b.remove(); return r; }")
    r = ratio(rgb(st[0]), rgb(st[1]))
    ok(f'X1 a main button is the deeper pink, its words white, at {r:.2f} to 1 ({st})', st[0] == 'rgb(204, 52, 120)' and st[1] == 'rgb(255, 255, 255)' and r >= 4.5)
    accent = ev("() => getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()")
    ok(f'the city\'s pink stays everywhere else ({accent})', accent.upper() == '#EE4C93')
    ev("() => Settings.close()")

    # ---------- X2: the news badge's outline ----------
    sh = ev("() => { const s = document.createElement('span'); s.className = 'news-badge'; s.textContent = '2'; document.body.append(s); const v = getComputedStyle(s).boxShadow; s.remove(); return v; }")
    ok(f'X2 News\' badge wears a dark outline ({sh})', 'rgb(26, 22, 40)' in sh and '2px' in sh)

    # ---------- X15: numbers in the body font ----------
    fam = ev("""() => ['pct', 'rp-n', 'px-num', 'lc-pgn', 'news-badge'].map(c => { const s = document.createElement('span'); s.className = c; s.textContent = '25'; document.body.append(s); const f = getComputedStyle(s).fontFamily; s.remove(); return f; })
      .concat([getComputedStyle(document.querySelector('.zoom output')).fontFamily])""")
    ok(f'X15 a card\'s percent, the report\'s counts, the page count, the badges and the zoom read in the body font ({fam})', all('Readex Pro' in f for f in fam))

    # ---------- X8: a toast's buttons, on a computer ----------
    ev(TOAST); pg.wait_for_timeout(300)
    t = ev("""() => { const t = document.querySelector('#toast'), row = t.querySelector('.toast-acts'), bs = [...row.querySelectorAll('.toast-act')];
      return [!!row, bs.map(b => b.textContent), getComputedStyle(row).display, bs.map(b => getComputedStyle(b).whiteSpace)]; }""")
    ok(f'X8 a toast\'s buttons sit in a row of their own, each on one line ({t})', t[0] and t[1] == ['Open', 'Undo'] and set(t[3]) == {'nowrap'})
    words = ev("() => [...document.querySelector('#toast').childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim()")
    ok(f'and the words read as before ({words})', words == 'Task added: Water the beds every morning before work.')
    ctx.close()

    # ---------- X8: on a phone, the row under the words ----------
    ctx, pg = page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ev = pg.evaluate
    ev(TOAST); pg.wait_for_timeout(300)
    g = ev("""() => { const t = document.querySelector('#toast'), row = t.querySelector('.toast-acts'), bs = [...row.querySelectorAll('.toast-act')];
      const txt = document.createRange(); txt.selectNodeContents(t.firstChild.nodeType === 3 ? t.firstChild : t); const words = txt.getBoundingClientRect();
      const lh = parseFloat(getComputedStyle(bs[0]).lineHeight) || 20;
      return { below: row.getBoundingClientRect().top >= words.bottom - 1, oneRow: new Set(bs.map(b => Math.round(b.getBoundingClientRect().top))).size === 1,
        oneLine: bs.every(b => b.getBoundingClientRect().height < lh * 1.8 + 12), right: Math.round(t.getBoundingClientRect().right - bs[bs.length - 1].getBoundingClientRect().right) }; }""")
    ok(f'on a phone the buttons go under the words, in one row, each on one line ({g})', g['below'] and g['oneRow'] and g['oneLine'])
    pg.screenshot(path=str(SHOTS / '880-toast-phone.png'), clip=pg.query_selector('#toast').bounding_box())
    b.close()
print(errors or 'no console errors')
