"""Pass 107: Claude at Work (1.0.19, Claude at Work, Round 1).

A building shows a bubble for each thing that is true there: the spark, turning, while Claude works, a ? while something
waits for you (a session, or a change to OK), a tick once one is handed back and a cross once one stopped, each with its
number from two up. Until 1.0.18 the most pressing had the one bubble, so a question held the spark still while two
others worked, and a finish beside them showed nowhere. On the card, and in the leader's bubble, one handed back comes
before those still at work."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN = 'C:\\Users\\me\\garden'
def S(session, state, mins=0, **kw):
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return (f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', "
            f"cwd: {json.dumps(GARDEN)}, project: 'Garden planner', at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})")
WORK = ['Label the paths', 'Order the seeds']

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1100}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t107')) { sessionStorage.setItem('nc-t107', '1'); for (const [k, v] of [['light', 'day'], ['bubbles', 'all'], ['traffic', '0'], ['garbage', '0']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof News !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.evaluate("() => News._test.whole(true)")
    pg.wait_for_timeout(600)
    js = pg.evaluate
    js("() => { for (const k of ['#gusSay', '#pxSay', '#ldSay']) { const m = document.querySelector(k + ':not([hidden]) .lc-min'); if (m) m.click(); } News._test.forget(); Proxima._test.forget(); News._test.typeMs(0); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js(f"""() => {{ const p = getProject('{gp}'); p.urgency.system = 'none';
      p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Ahmed', role: 'Mine Supervisor', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id;
      addTasks(p, {json.dumps([{'text': t, 'description': ''} for t in [*WORK, 'Fence the garden', 'Dig the pond']])}, {{ id: p.milestones[0].id }}); persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)
    def settle(ms=300): js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(ms)
    def gone(*names): js("(ns) => ns.forEach(n => window.__cf.delete(n + '.json'))", list(names))
    def bubs(): return js(f"() => MapView._bubblesOf('{gp}').filter(b => b.kind === 'claude')")
    signs = lambda: [[x['color'], x['text']] for x in bubs()]
    def shot(name, z=4):
        js(f"() => MapView.setCam({{ x: 0, y: 160, z: {z} }})"); pg.wait_for_timeout(500)
        a, left = js(f"() => MapView.anchors('{gp}')"), pg.query_selector('#mapWrap').bounding_box()['x']
        pg.screenshot(path=str(SH / name), clip={'x': max(0, left + a['topX'] - 230), 'y': max(0, a['topY'] - 110), 'width': 460, 'height': 260})

    # ---------- on the map: a bubble for each ----------
    js("() => MapView.deselect()")
    js(S('q1', 'waiting', task='Fence the garden', wait='question')); settle()
    ok('a question with nobody at work is a ? alone', signs() == [['ask', '?']], signs())
    shot('1070-ask-alone.png')
    for i, t in enumerate(WORK): js(S(f'w{i}', 'working', task=t))
    settle()
    ok('with two at work, the spark with a 2 beside the ?', signs() == [['claude', '2'], ['ask', '?']], signs())
    frames = set()
    for _ in range(8): frames.add(bubs()[0]['frame']); pg.wait_for_timeout(170)
    ok('and the spark turns while the question waits', frames == {0, 1}, frames)
    ok('the ? stands still', all(x['frame'] == 0 for x in bubs()[1:]))
    shot('1071-ask-and-work.png')
    gone('q1'); js(S('d1', 'done', task='Dig the pond', reply='The pond is dug.')); settle()
    ok('one handed back shows its tick beside the two at work', signs() == [['claude', '2'], ['done', '']], signs())
    shot('1072-finish-and-work.png')
    js(S('q1', 'waiting', task='Fence the garden', wait='question')); js(S('d2', 'done', reply='Done too.')); js(S('f1', 'failed')); settle()
    ok('all four at once, in order, each with its number from two up', signs() == [['claude', '2'], ['ask', '?'], ['done', '2'], ['failed', '']], signs())
    xs = bubs()
    ok('side by side, none over another', all(a['x'] + a['w'] < c['x'] for a, c in zip(xs, xs[1:])), xs)
    shot('1073-all-four.png'); shot('1074-all-four-2x.png', 2)
    js("() => Light.setMode('night')"); pg.wait_for_timeout(2500); shot('1075-all-four-night.png'); js("() => Light.setMode('day')"); pg.wait_for_timeout(900)
    js("() => ArtStyle.setStyle('old')"); pg.wait_for_timeout(500)
    ok('the old art style has the same four', signs() == [['claude', '2'], ['ask', '?'], ['done', '2'], ['failed', '']], signs())
    shot('1076-all-four-old.png'); js("() => ArtStyle.setStyle('new')"); pg.wait_for_timeout(500)
    js("() => Motion.set('still')"); pg.wait_for_timeout(300)
    frames = set()
    for _ in range(5): frames.add(bubs()[0]['frame']); pg.wait_for_timeout(170)
    ok('on Still the spark holds still', frames == {0}, frames)
    js("() => Motion.set(null)")
    js("() => MapView.setBubbleMode('none')"); pg.wait_for_timeout(200)
    ok('No bubbles hides them all', bubs() == [])
    js("() => MapView.setBubbleMode('all')"); pg.wait_for_timeout(200)

    # a change Claude asks you to OK is a question too
    gone('q1', 'd1', 'd2', 'f1')
    js(f"() => window.__sub.set('inbox/2026-12-25-2300-garden.json', {{ text: {json.dumps(json.dumps({'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'The pond is dug.', 'changes': [{'do': 'done', 'task': 'Dig the pond'}]}))}, t: Date.now() }})")
    settle(600)
    ok('a change waiting for your OK shows the ? while two work on', signs() == [['claude', '2'], ['ask', '?']], signs())
    js(S('q1', 'waiting', task='Fence the garden', wait='question')); settle()
    ok('and counts with a session that asks', signs() == [['claude', '2'], ['ask', '?2']], signs())
    js("() => { const e = ClaudeInbox.pending()[0]; ClaudeInbox.dismiss(e, 0); }"); pg.wait_for_timeout(500); gone('q1')

    # ---------- the finish before the work ----------
    js("() => News._test.forget()"); settle()
    js(S('d1', 'done', task='Dig the pond', reply='The pond is dug.')); settle()
    js(f"""() => {{ const p = getProject('{gp}'); p.urgency = {{ system: 'finish', days: 1, lastWorked: Date.now() - 3 * 86400e3, pickedAt: Date.now() - 30 * 86400e3 }};
      const t = nextTask(p); News.add(p, 'behind_day', {{ task: t.text }}, {{ ref: {{ level: 2, tid: t.id }}, key: 'behind:' + p.id }}); persistNow(); }}"""); pg.wait_for_timeout(400)
    pages = lambda where: js(f"() => News._test.pages('{gp}', '{where}').map(x => [x.type, x.moment])")
    want = [['news', 'finished'], ['news', 'working'], ['news', 'working']]
    for where in ('card', 'view', 'say'):
        got = pages(where)
        ok(f'the one handed back comes before the two at work, after the Heads up ({where})', got == [['headsup', 'behind_day'], *want], got)
    js("() => { for (const k of ['#gusSay', '#pxSay', '#ldSay']) { const m = document.querySelector(k + ':not([hidden]) .lc-min'); if (m) m.click(); } }"); pg.wait_for_timeout(200)
    pg.locator('#newsList .news-tile', has_text='Ahmed').first.click(); pg.wait_for_timeout(400)
    seen = []
    for _ in range(6):
        seen.append(pg.text_content('#ldSay #ldSayText') or '')
        nxt = pg.locator('#ldSayNext')
        if not nxt.count() or nxt.is_disabled(): break
        nxt.click(); pg.wait_for_timeout(250)
    at = [i for i, t in enumerate(seen) if t.startswith('Claude handed')], [i for i, t in enumerate(seen) if t.startswith('Claude is working')]
    ok('and the leader\'s bubble has it after the Heads up, with neither of the two at work', len(seen) == 2 and at == ([1], []), seen)
    js("() => { const m = document.querySelector('#ldSay:not([hidden]) .lc-min'); if (m) m.click(); }"); pg.wait_for_timeout(200)
    ok('its tick is still on the map', signs() == [['claude', '2'], ['done', '']], signs())
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(800)
    ok('and goes once its card opens, the spark staying', signs() == [['claude', '2']], signs())
    pg.click('#ldFlipNext-card'); pg.wait_for_timeout(300)
    line = js("() => [document.querySelector('#bubble .ld-line').dataset.moment, (document.querySelector('#bubble .ch-small .ch-text') || {}).textContent || '']")
    ok('one click on the card reaches the finish, with Claude\'s last words', line[0] == 'finished' and line[1], line)
    pg.screenshot(path=str(SH / '1077-card-finish.png'), clip=pg.query_selector('#bubble').bounding_box())
    b.close()

ok(f'no console errors ({errors[:3]})', not errors)
