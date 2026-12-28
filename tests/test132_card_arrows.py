"""The leader card's arrows stay where they are (1.0.37, his task "The arrows of the leader should not move").

Flipping the pages of a leader's card, on the leader card inside a building, on the status card and in the bubble, keeps
both arrows on the same spot of the screen, whatever the page holds: one that waits on you, which has no x inside the
building, keeps the x's place; the status card keeps its top, a longer page growing down and a shorter one ending higher;
a page that scrolls takes no room from the arrows; ten pages and more keep their count as wide. The x is never where an
arrow was."""
import json, sys
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until

errors, fails = [], []
def ok(label, cond, got=None):
    print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))
    if not cond: fails.append(label)

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN = 'C:\\Users\\me\\garden'
def S(session, state, mins=0, **kw):
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, project: 'Garden planner', entry: 'cli', at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"
T1, T2, T3_, T4 = 'Draw the beds on a grid', 'Pick the seed shop', 'Label the paths', 'Order the water tap'
LONG = '\n\n'.join(f'{n}. The beds stand on a grid now, and every path between them is wide enough for the cart.' for n in range(1, 5))

# where a card's arrows and x are on the screen, and which page it shows
AT = """(sel) => { const c = document.querySelector(sel); if (!c) return null; const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left * 10) / 10, Math.round(b.top * 10) / 10]; };
  const [p, n] = [c.querySelector('.lc-pg:not(.next)'), c.querySelector('.lc-pg.next')], lc = c.matches('.lc') ? c : c.querySelector('.lc');
  return { prev: r(p), next: r(n), x: r(c.querySelector('.lc-x')), noted: !!c.querySelector('.ld-noted'), type: lc.dataset.type, n: (c.querySelector('.lc-pgn') || {}).textContent, h: Math.round(lc.getBoundingClientRect().height) }; }"""
CARD, VIEW, SAY = '#bubble .b-leader', '#pvLeader', '#ldSay'

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', ignore_default_args=['--hide-scrollbars'])   # a scrollbar takes room, as on his screen
    ctx = b.new_context(viewport={'width': 1600, 'height': 950}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t132')) { sessionStorage.setItem('nc-t132', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof News !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    def quiet():
        js("() => { for (const k of ['#gusSay', '#pxSay', '#ldSay']) { const x = document.querySelector(k); if (x && !x.hidden) { const m = x.querySelector('.lc-min'); if (m) m.click(); } } }")
    quiet()
    js("() => { News._test.forget(); News._test.whole(true); Proxima._test.forget(); News._test.typeMs(0); Hold.setQuiet(true); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Ahmed', role: 'Mine Supervisor', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id;
      addTasks(p, {json.dumps([{'text': t, 'description': '', 'due': ''} for t in (T2, T3_, T4)])}, {{ id: p.milestones[0].id }}); persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)

    # four pages: what Claude asks first (no x inside the building), one long hand-back, one short, the week
    js(f"() => window.__sub.set('inbox/2026-12-27-0900-garden.json', {{ text: {json.dumps(json.dumps({'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': T1, 'summary': 'The beds are drawn.', 'changes': [{'do': 'done', 'task': T1}]}))}, t: Date.now() }})")
    js(S('c2', 'done', 6, task=T2, reply=LONG)); js(S('c3', 'done', 3, task=T3_, reply='Done.'))
    js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(T4)});
      News.add(p, 'due', {{ task: t.text, n: 1 }}, {{ ref: {{ day: ymd(), tid: t.id }}, key: 'due:' + p.id + ':' + ymd() }}); t.due = ymd(); }}""")
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(500); quiet()

    def flips(sel, times=None):
        """Every page of a card, flipped with real clicks on one spot of the screen, the next arrow's."""
        s = [js(AT, sel)]
        x, y = s[0]['next'][0] + 11, s[0]['next'][1] + 11
        for _ in range(times or int(s[0]['n'].split('/')[1])):
            pg.mouse.click(x, y); pg.wait_for_timeout(120)
            s.append(js(AT, sel))
        return s
    def steady(s): return s[0] and s[0]['next'] and all(q and q['next'] == s[0]['next'] and q['prev'] == s[0]['prev'] for q in s)
    brief = lambda s: [(q and q['n'], q and q['type'], q and q['prev'], q and q['next'], q and q['x'], q and q['h']) for q in s]

    # ---------- the leader card, inside the building: the x's place is kept where there is none ----------
    js(f"() => FullView.open('{gp}')"); pg.wait_for_selector('#pvLeader .lc-pg.next'); pg.wait_for_timeout(500)
    s = flips(VIEW)
    ok('inside the building, the page that waits on you has no x and no Noted, and the others have Noted in its place', all(q['x'] is None and q['noted'] == (q['type'] != 'approval') for q in s) and any(q['noted'] for q in s), brief(s))
    ok('flipping through them all with the pointer on one spot, neither arrow moves, and every click flips', steady(s) and len({q['n'] for q in s}) == int(s[0]['n'].split('/')[1]), brief(s))
    pg.screenshot(path=str(SH / '1320-arrows-view.png'), clip=pg.query_selector('#pvLeader').bounding_box())
    js("() => FullView.close()"); pg.wait_for_timeout(400)

    # ---------- the status card: its top stays as its pages get longer and shorter ----------
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    s = flips(CARD)
    ok('on the status card the pages differ in height', len({q['h'] for q in s if q}) > 1, brief(s))
    ok('and neither arrow moves, across or down', steady(s), brief(s))
    pg.screenshot(path=str(SH / '1321-arrows-card.png'))
    tops = js("() => [document.querySelector('#bubble').getBoundingClientRect().top, MapView.anchors(App.selectedId).topY]")
    js("() => { const c = MapView.camState(); MapView.setCam({ x: c.x, y: c.y - 30, z: c.z }); }"); pg.wait_for_timeout(300)
    t2 = js("() => [document.querySelector('#bubble').getBoundingClientRect().top, MapView.anchors(App.selectedId).topY]")
    ok('dragging the map, the card goes with its building as it stood', abs((t2[0] - tops[0]) - (t2[1] - tops[1])) <= 1.5 and t2[1] != tops[1], (tops, t2))
    js("() => MapView.deselect()"); js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    foot = js("() => { const r = document.querySelector('#bubble').getBoundingClientRect(), m = document.querySelector('#mapWrap').getBoundingClientRect(); return [r.top - m.top, r.bottom - m.top, MapView.anchors(App.selectedId).topY]; }")
    ok('opened again, it stands on its building as before', foot[0] <= 13 or abs(foot[2] - foot[1] - 20) <= 1.5, foot)

    # ---------- a short window: a page that scrolls takes no room from the arrows ----------
    js("() => MapView.deselect()"); pg.set_viewport_size({'width': 1600, 'height': 770}); pg.wait_for_timeout(300)
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    tall = lambda: js("() => { const e = document.querySelector('#bubble'); return [e.classList.contains('tall'), e.offsetWidth - e.clientWidth]; }")
    seen, s = [tall()], [js(AT, CARD)]
    for _ in range(int(s[0]['n'].split('/')[1])):
        pg.mouse.click(s[0]['next'][0] + 11, s[0]['next'][1] + 11); pg.wait_for_timeout(120)
        seen.append(tall()); s.append(js(AT, CARD))
    ok('in a short window one page scrolls, with a scrollbar, and one does not', {q[0] for q in seen} == {True, False} and any(q[1] > 0 for q in seen), seen)
    ok('and neither arrow moves between them', steady(s), brief(s))
    js("() => MapView.deselect()")

    # ---------- the leader's bubble ----------
    pg.set_viewport_size({'width': 1600, 'height': 420}); pg.wait_for_timeout(300)
    js(f"() => News.openFace('ld:' + getProject('{gp}').leader)"); pg.wait_for_timeout(500)
    bars = lambda: js("() => { const e = document.querySelector('#ldSay .lc-body'); return e.offsetWidth - e.clientWidth; }")
    seen, s = [bars()], [js(AT, SAY)]
    for _ in range(int(s[0]['n'].split('/')[1]) - 1):
        pg.mouse.click(s[0]['next'][0] + 11, s[0]['next'][1] + 11); pg.wait_for_timeout(120)
        seen.append(bars()); s.append(js(AT, SAY))
    ok('in the bubble a page that scrolls and one that does not', any(seen) and not all(seen), seen)
    ok('and neither arrow moves, nor the x where there is one', steady(s) and len({tuple(q['x']) for q in s if q['x']}) == 1, brief(s))
    pg.screenshot(path=str(SH / '1322-arrows-bubble.png'))
    js("() => document.querySelector('#ldSayMin').click()")

    # ---------- ten pages and more ----------
    pg.set_viewport_size({'width': 1600, 'height': 950}); pg.wait_for_timeout(300)
    js("() => { " + ' '.join(S(f'd{n}', 'done', 20 + n, task=f'Old job {n}', reply='Done.') + ';' for n in range(8)) + " }")
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(500); quiet()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_selector('#pvLeader .lc-pg.next'); pg.wait_for_timeout(500)
    s = flips(VIEW)
    ok(f'with {s[0]["n"].split("/")[1].strip()} pages, neither arrow moves as the count grows', steady(s) and int(s[0]['n'].split('/')[1]) > 9, brief(s))
    js("() => FullView.close()"); js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    s = [js(AT, CARD)]
    for _ in range(int(s[0]['n'].split('/')[1])):                      # past what waits on you, to a page with Noted
        if js("() => !!document.querySelector('#bubble .ld-noted')"): break
        js("() => document.querySelector('#ldFlipNext-card').click()"); pg.wait_for_timeout(150)
    s = [js(AT, CARD)]
    for _ in range(3): js("() => document.querySelector('#bubble .ld-noted').click()"); pg.wait_for_timeout(200); s.append(js(AT, CARD))
    left = [int(q['n'].split('/')[1]) for q in s]
    ok('noting pages one after another takes each away, and the next arrow stays', all(q['next'] == s[0]['next'] for q in s) and left == list(range(left[0], left[0] - 4, -1)), brief(s))
    fit = js("""() => { const c = document.querySelector('#bubble .b-leader .lc'), t = c.querySelector('.lc-tname'), n = c.querySelector('.lc-pgn'), was = [t.textContent, n.textContent], h0 = c.querySelector('.lc-head').offsetHeight, out = [];
      n.textContent = '12 / 12'; n.style.minWidth = '48px';
      for (const k of Object.keys(NEWS_TYPES)) { t.textContent = NEWS_TYPES[k].name; const hd = c.querySelector('.lc-head'); out.push([NEWS_TYPES[k].name, hd.offsetHeight === h0 && hd.scrollWidth <= hd.clientWidth && t.getClientRects().length === 1 && t.offsetHeight < 20, hd.offsetHeight, hd.scrollWidth - hd.clientWidth, Math.round(c.querySelector('.lc-head-end').getBoundingClientRect().left - c.querySelector('.lc-type').getBoundingClientRect().right)]); }
      t.textContent = was[0]; n.textContent = was[1]; return out; }""")
    ok('every type\'s name fits beside the arrows on the status card, on one line, with 12 pages', all(q[1] for q in fit), fit)
    ok('no console errors', not errors, errors[:5])
    b.close()
print(f'\n{len(fails)} failed' if fails else '\nall passed')
sys.exit(1 if fails else 0)
