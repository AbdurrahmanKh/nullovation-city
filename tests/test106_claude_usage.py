"""Pass 106: how much of Claude is used (1.0.18, his task "Show Claude Usage in the City"; Claude Usage, Round 1). First
the T3 watcher, run as the setup runs it in a home folder made for the test: Claude's session and week read from T3's
provider log, how full each week got and the sessions that ran out kept once the log is gone, and each folder's part of
the week from Claude Code's transcripts, every message once, by its model's price. Then the city, the Claude folder held
in memory and the watcher's file written by hand: the gauge on the map's bar and its panel, the airship with its board, its
turn and its click, the Claude view in Bubbles, the Claude tab in Reports, Proxima when it runs low, runs out and is back,
the Attack panel's line, its switch in Settings, Life, and nothing of it with no watcher."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
from testkit import Helper, FILE, ROOT, SHOTS, TEST_CITY, open_settings, close_settings, until, work_dir, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

# ---------- the watcher ----------
SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-usage-'))
home, local, claude = work / 'home', work / 'local', work / 'Claude-Hooks'
t3home, projects = home / '.t3', home / '.claude' / 'projects'
logs = t3home / 'userdata' / 'logs' / 'provider'
for d in (home / '.claude', local, claude, logs, t3home / 'caches', projects / 'a' / 's1' / 'subagents', projects / 'b'): d.mkdir(parents=True, exist_ok=True)
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1')
env.pop('T3CODE_HOME', None)
NOW = int(time.time())
H, D = 3600, 86400
iso = lambda s: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(s))
S_END, W_END = (NOW // 60) * 60 + 2 * H, (NOW // 60) * 60 + 3 * D
def event(at, session, week, s_end=S_END, w_end=W_END, status='allowed'):
    return '[' + iso(at) + '] NTIVE: ' + json.dumps({'provider': 'claudeAgent', 'providerSessionId': 'provider-session:provider-instance:claudeAgent:thread:one:two', 'event': {'payload': {'type': 'rate_limit_event', 'rate_limit_info': {'status': status, 'unifiedWindows': {
        'five_hour': {'utilization': session, 'resetsAt': s_end, 'status': status}, 'seven_day': {'utilization': week, 'resetsAt': w_end, 'status': 'allowed'}}}, 'written_at': iso(at)}}}) + '\n'
def look():
    r = Helper(env)('watch', '--once')
    f = claude / 't3' / 'watch.json'
    d = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    return d.get('usage'), d, r.stderr.decode('utf-8', 'replace')[-400:]
def msg(mid, cwd, out, at=None, model='claude-opus-5-5', **use):
    return json.dumps({'type': 'assistant', 'timestamp': iso(at or NOW - 60), 'cwd': cwd, 'message': {'id': mid, 'model': model, 'usage': {'input_tokens': 0, 'output_tokens': out, **use}}}) + '\n'
A, B, W = 'C:\\Work\\Garden', 'C:\\Work\\Other', 'C:\\Users\\me\\.t3\\worktrees\\Garden\\attack-one'

try:
    u, d, err = look()
    ok('with nothing said yet, no usage, and the watcher says it reads it', u is None and d.get('using') == 1 and d.get('running') is False, (d, err))
    old_end = W_END - 7 * D
    (logs / 'events.one.log').write_text('noise\n' + event(NOW - 9 * D, .30, .27, NOW - 9 * D + H, old_end) + event(NOW - 8 * D, .2, .58, NOW - 8 * D + H, old_end)
        + event(NOW - 2 * D, .99, .2, NOW - 2 * D + H, status='allowed_warning') + event(NOW - 2 * D + 60, 1, .21, NOW - 2 * D + H, status='rejected') + event(NOW - 2 * D + 61, .99, .21, NOW - 2 * D + H)
        + event(NOW - D, .5, .44, NOW - D + H) + event(NOW - 600, .08, .15), encoding='utf-8')
    (logs / 'events.two.log').write_text(event(NOW - 300, .1, .16) + '[' + iso(NOW) + '] NTIVE: {"half": "a line still being wri', encoding='utf-8')
    u, d, err = look()
    ok('the session and the week as Claude last said them, in percent, with T3 closed', u and u['session'] == {'used': 10, 'resets': S_END * 1000} and u['week'] == {'used': 16, 'resets': W_END * 1000} and d['running'] is False, (u, err))
    ok('how full each week got: the highest it reached, though this one was started over early', u['weeks'] == [{'resets': old_end * 1000, 'used': 58}, {'resets': W_END * 1000, 'used': 44}], u['weeks'])
    ok('a session that ran out, once, from when it did', len(u['outs']) == 1 and u['outs'][0]['at'] == (NOW - 2 * D + 60) * 1000 and u['outs'][0]['resets'] == round((NOW - 2 * D + H) / 60) * 60000, u['outs'])
    ok('with no transcripts, no parts yet', u['parts'] == [], u.get('parts'))
    # a word that comes a moment late, and lower, from a session beside it: the highest stands
    with open(logs / 'events.two.log', 'a', encoding='utf-8') as f: f.write('tten"}\n' + event(NOW - 100, .14, .17)); f.write(event(NOW - 99, .13, .16))
    u, d, err = look()
    ok('sessions side by side, a lower word a moment later: the highest stands', u['session']['used'] == 14 and u['week']['used'] == 17, u)
    (logs / 'events.one.log').unlink(); (logs / 'events.two.log').unlink()
    u, d, err = look()
    ok('the log gone, what was read is kept, the weeks and the session out with it', u['session']['used'] == 14 and [w['used'] for w in u['weeks']] == [58, 44] and len(u['outs']) == 1, u)
    ok('kept in AppData, never in the Claude folder', (local / 'Nullovation City' / 't3-usage.json').exists() and not list(claude.rglob('t3-usage*')))
    (t3home / 'caches' / 'claudeAgent.json').write_text(json.dumps({'usageLimits': {'checkedAt': iso(NOW - 20), 'windows': [
        {'id': 'five_hour', 'usedPercent': 21, 'resetsAt': iso(S_END)}, {'id': 'seven_day', 'usedPercent': 18, 'resetsAt': iso(W_END)}, {'id': 'seven_day_fable', 'usedPercent': 90, 'resetsAt': iso(W_END)}]}}), encoding='utf-8')
    u, d, err = look()
    ok("T3's own cache counts when it is newer, one model's own week left out", u['session']['used'] == 21 and u['week']['used'] == 18, u)
    # T3 brings its cache up to date a window at a time: a session it left at 0 is old, not one Claude started over early
    (t3home / 'caches' / 'claudeAgent.json').write_text(json.dumps({'usageLimits': {'checkedAt': iso(NOW - 10), 'windows': [
        {'id': 'five_hour', 'usedPercent': 0, 'resetsAt': iso(S_END)}, {'id': 'seven_day', 'usedPercent': 19, 'resetsAt': iso(W_END)}]}}), encoding='utf-8')
    u, d, err = look()
    ok("a session T3's cache left behind at 0 takes nothing from the one Claude said", u['session'] == {'used': 21, 'resets': S_END * 1000} and u['week']['used'] == 19, u)
    # the parts
    (projects / 'a' / 's1.jsonl').write_text(json.dumps({'type': 'user', 'message': 'hello "usage" "assistant"'}) + '\n' + msg('m1', A, 10) + msg('m1', A, 400) + msg('old', A, 999999, at=W_END - 8 * D), encoding='utf-8')
    (projects / 'a' / 's1' / 'subagents' / 'x.jsonl').write_text(msg('m2', W, 100) + msg('m1', A, 400) + msg('z', A, 5000, model='<synthetic>'), encoding='utf-8')
    (projects / 'b' / 's2.jsonl').write_text(msg('m3', B, 500, input_tokens=0, cache_read_input_tokens=0) + '{"broken "assistant" "usage"\n', encoding='utf-8')
    u, d, err = look()
    parts = {x['folder']: x['n'] for x in u['parts']}
    ok('each folder\'s part of the week, in thousandths: every message once, by its last word, this week\'s only, a copy of a folder apart', parts == {A: 400, W: 100, B: 500}, parts)
    ok('the most first', [x['folder'] for x in u['parts']] == [B, A, W], u['parts'])
    (t3home / 'userdata' / 'usage-model-rates.json').write_text(json.dumps({'document': {'claude-opus-5-5': {'input_cost_per_token': 1e-6, 'output_cost_per_token': 1e-6, 'cache_read_input_token_cost': 1e-7},
        'claude-sonnet-5-5': {'input_cost_per_token': 1e-6, 'output_cost_per_token': 4e-6}}}), encoding='utf-8')
    (projects / 'b' / 's2.jsonl').write_text(msg('m3', B, 100, model='claude-sonnet-5-5') + msg('m4', B, 0, cache_read_input_tokens=1000), encoding='utf-8')
    u, d, err = look()
    parts = {x['folder']: x['n'] for x in u['parts']}
    ok("weighed by each model's price from T3's list, what is read from the cache at its own", parts == {A: 400, W: 100, B: 500}, parts)
    # the cafe's own runs: told by their words, since T3 runs them in the project that holds the folder asked for
    ask = lambda t: json.dumps({'type': 'user', 'timestamp': iso(NOW - 70), 'cwd': B, 'message': {'role': 'user', 'content': t}}) + '\n'
    (projects / 'b' / 'cafe.jsonl').write_text(ask("[T3 Code: this message came through T3 Code's tools, not from the user typing in this chat.]\n\n# Cafe talk\n\nWrite it.") + msg('c1', B, 250), encoding='utf-8')
    (projects / 'b' / 'plain.jsonl').write_text(ask([{'type': 'text', 'text': 'What does # Cafe talk mean?'}]) + msg('p1', B, 750), encoding='utf-8')
    u, d, err = look()
    ok("the cafe's runs are counted apart, on no folder, and a conversation that only names them stays its folder's", u.get('cafe') == 125 and {x['folder']: x['n'] for x in u['parts']} == {A: 200, W: 50, B: 625}, u)
    r = Helper(env)('--help')
    ok('--help says it reads it, and that it costs no usage', b'costs no usage' in r.stdout)
finally:
    shutil.rmtree(work, ignore_errors=True)

# ---------- the city ----------
src = (ROOT / 'tests' / 'test102_attack_experience.py').read_text(encoding='utf-8')
FAKE = src.split('FAKE = """')[1].split('"""')[0].replace('\\\\', '\\')
FOLDER = 'C:\\Users\\me\\garden'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def start(w=1500, hh=900, fake=True, **kw):
        ctx = b.new_context(viewport={'width': w, 'height': hh}, device_scale_factor=1, **kw)
        ctx.add_init_script(TEST_CITY)
        ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t106')) { sessionStorage.setItem('nc-t106', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); localStorage.setItem('nullovation-city:traffic', '1'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
        if fake: ctx.add_init_script(FAKE)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE); ready(pg, 2000)
        return ctx, pg
    ctx, pg = start()
    ev = pg.evaluate
    shown = lambda sel: ev("s => { const e = document.querySelector(s); return !!e && !e.hidden && e.getBoundingClientRect().width > 0; }", sel)
    text = lambda sel: ev("s => { const e = document.querySelector(s); return e ? e.textContent : null; }", sel)
    ok('with no word from the watcher, no gauge, no airship, no Claude view and no Claude tab', not shown('#btnUsage') and not ev("() => Airship.on()") and ev("() => MapView.bubbleOptions().map(o => o.value)") == ['all', 'red', 'tasks', 'none']
       and ev("() => { Reports.open(); const n = document.querySelectorAll('#rpTabs .set-tab').length; Reports.close(); return n; }") == 2)
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    ch = ev("() => DB.projects.find(p => p.name !== 'Garden planner').id")
    ev(f"""() => {{ getProject('{gp}').links.push({{ id: 'l1', label: '', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: false }});
        getProject('{ch}').links.push({{ id: 'l2', label: '', url: 'C:\\\\Work\\\\City\\\\Assets', icon: 'folder', shortcut: false }}); persistNow(); }}""")
    ev("() => Settings.open('links')"); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); ev("() => Settings.close()")
    # a session that starts over at a whole minute two hours from now, a week that does in three days
    s_end = ev("() => { const d = new Date(Date.now() + 2 * 3600e3); d.setSeconds(0, 0); return d.getTime(); }")
    w_end = ev("() => { const d = new Date(Date.now() + 3 * 86400e3); d.setHours(18, 0, 0, 0); return d.getTime(); }")
    clock = lambda ms: (lambda d: '%d:%02d %s' % (d.tm_hour % 12 or 12, d.tm_min, 'AM' if d.tm_hour < 12 else 'PM'))(time.localtime(ms / 1000))   # worked out here, not by the city
    day = lambda ms: ev("m => new Date(m).toLocaleDateString('en-GB', { weekday: 'long' })", ms)
    PARTS = [{'folder': FOLDER + '\\app', 'n': 600}, {'folder': 'C:\\Users\\me\\.t3\\worktrees\\garden\\attack-one-1', 'n': 100}, {'folder': 'C:\\Work\\City', 'n': 100}, {'folder': 'D:\\Nobody', 'n': 200}]
    def watch(session=10, week=15, parts=PARTS, outs=(), using=True, s=None, w=None, weeks=None, **more):
        use = {'at': ev("() => Date.now()"), 'session': {'used': session, 'resets': s or s_end}, 'week': {'used': week, 'resets': w or w_end}, 'weeks': weeks or [{'resets': w_end - 14 * 86400000, 'used': 27}, {'resets': w_end - 7 * 86400000, 'used': 58}, {'resets': w_end, 'used': 44}],
               'outs': list(outs), **({'parts': parts} if parts is not None else {})}
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev("() => Date.now()"), 'running': True, 't3': '0.1.17', 'threads': [], 'attacking': 1, **({'using': 1, 'usage': {**use, **more}} if using else {})}
        ev("d => { window.__subput('t3/watch.json', d); return T3.readWatch(); }", d); pg.wait_for_timeout(250)
    for k in ['#gusSay', '#pxSay', '#ldSay']: ev(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    watch(using=False)
    ok('a watcher from before it: nothing shows, and Settings, Links says to run the T3 setup again', not shown('#btnUsage'), ev("() => T3.watchWords()"))
    watch(parts=None)
    ok('the gauge comes, first on the bar, with the number nearer its limit', shown('#btnUsage') and text('#usageNum') == '15%' and ev("() => document.querySelector('.map-tools').firstElementChild.id") == 'btnUsage', text('#usageNum'))
    ok('its tooltip says both', all(v in ev("() => document.querySelector('#btnUsage').title") for v in ('10%', '15%')), ev("() => document.querySelector('#btnUsage').title"))

    # the panel
    pg.click('#btnUsage'); pg.wait_for_timeout(150)
    watch()
    pn = text('#usagePanel')
    ok('open, it follows the watcher: both meters, and when each starts over', all(v in pn for v in ('10%', '15%', clock(s_end), clock(w_end))), pn)
    rows = ev("() => [...document.querySelectorAll('.cu-row')].map(e => [e.querySelector('.n').textContent, e.querySelector('b').textContent])")
    ok('each building\'s part of all the buildings\' work: a folder\'s copy counts for it, work above a building\'s only link too, a folder no building links left out', rows == [['Garden planner', '88%'], ['Nullovation City', '13%']] or rows == [['Garden planner', '88%'], ['Nullovation City', '12%']], rows)
    mark = ev("() => { const u = document.querySelector('.cu-bar u'); return u ? parseFloat(u.style.left) : null; }")
    ok(f'the mark is where an even week would be ({mark})', mark is not None and 40 < mark < 72, mark)
    box = ev("() => { const r = document.querySelector('#usagePanel').getBoundingClientRect(), b = document.querySelector('#btnUsage').getBoundingClientRect(); return [r.left >= 0, r.right <= innerWidth, r.top >= 0, r.bottom <= b.top]; }")
    ok('it opens over its button, inside the window', all(box), box)
    pg.screenshot(path=str(SHOTS / '1060-usage-panel.png'))
    ok('while it is open a bubble waits', ev("() => Hold.why()") == 'panel')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc closes it, the focus back on the gauge', not shown('#usagePanel') and ev("() => document.activeElement.id") == 'btnUsage')
    pg.click('#btnUsage'); pg.click('#btnUsage')
    ok('a second click closes it', not shown('#usagePanel'))
    pg.click('#btnUsage'); pg.mouse.click(700, 60); pg.wait_for_timeout(100)
    ok('and a click elsewhere', not shown('#usagePanel'))
    ev("() => MapView.deselect()")
    pg.click('#btnUsage'); pg.click(f'#cu-{gp}'); pg.wait_for_timeout(300)
    ok('a building in it goes to it on the map', ev("() => App.selectedId") == gp and not shown('#usagePanel')); ev("() => MapView.deselect()")
    for v, lv in ((78, 'gold'), (94, 'red')):
        watch(session=v)
        ok(f'{v}%: {lv}', ev("() => document.querySelector('#usageNum').dataset.level") == lv and text('#usageNum') == f'{v}%')

    # the airship
    ev("() => { document.querySelectorAll('#pxSay .lc-min, #ldSay .lc-min, #gusSay .lc-min').forEach(e => e.click()); }")
    watch()
    ok('the airship flies', ev("() => Airship.on()") and until(pg, lambda: ev("() => !!Airship._test.ship.placed")))
    ok('its board says the week, then the session', ev("() => Airship._test.pages().map(p => [p.k, p.v, p.lv])") == [['WEEK', '15%', 'calm'], ['NOW', '10%', 'calm']], ev("() => Airship._test.pages()"))
    i0 = ev("() => { const s = Airship._test.ship; s.turn = 0; s.dir = 1; s.i = 10; s.j = s.lane = 14; return s.i; }"); pg.wait_for_timeout(1500)
    i1 = ev("() => Airship._test.ship.i")
    ok(f'it crosses slowly, about 0.4 tiles a second ({i1 - i0:.2f} in 1.5 s)', .3 < i1 - i0 < 1.1, i1 - i0)
    pics = ev("""() => { const get = () => Airship._test.picture().toDataURL(), out = []; for (let k = 0; k < 4; k++) { out.push(get()); Airship._test.ahead(3600); } return new Set(out).size; }""")
    ok('its board changes page every few seconds', pics == 2, pics)
    ev("() => { const s = Airship._test.ship; s.i = 14; s.j = s.lane = 16; const [X, Y] = MapView.tileToWorld(14, 16); MapView.setCam({ x: X, y: Y - 60, z: 2 }); }"); pg.wait_for_timeout(300)
    at = ev("() => { const s = Airship._test.spot(), [x, y] = MapView.worldCss(s.x + 40, s.y + 32), r = document.querySelector('#map').getBoundingClientRect(); return [x + r.left, y + r.top]; }")
    pg.mouse.move(at[0] - 1, at[1]); pg.mouse.move(*at); pg.wait_for_timeout(120)
    ok('the mouse on it says both', shown('#tip'), text('#tip'))
    pg.screenshot(path=str(SHOTS / '1061-airship.png'))
    pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(200)
    ok('a click on it opens the panel and picks no building', shown('#usagePanel') and ev("() => App.selectedId") is None); pg.keyboard.press('Escape')
    seen = ev("""() => new Promise(done => { const s = Airship._test.ship, out = []; s.dir = 1; s.turn = 0; s.i = WORLD.TI - 1.02;
        const t0 = performance.now(), go = () => { const f = Airship._test.frame(); if (out[out.length - 1] !== f) out.push(f); if (performance.now() - t0 > 4200) done([out, s.dir]); else setTimeout(go, 30); }; go(); })""")
    ok(f'at the edge it turns round, frame by frame, and comes back ({seen[0]})', seen[0][0] == 0 and seen[0][-1] == 8 and seen[0] == sorted(seen[0]) and len(seen[0]) >= 7 and seen[1] == -1, seen)
    watch(session=100, outs=[{'at': s_end - 3600000, 'resets': s_end}])
    ok('out, its board says only when Claude is back', ev("() => Airship._test.pages().map(p => [p.k, p.v + ' ' + p.half])") == [['BACK', clock(s_end)]], ev("() => Airship._test.pages()"))
    fits = ev("""() => [0, 12, 10, 22].flatMap(h => [0, 28, 59].map(m => {
        const c = Airship._test.face({ k: 'BACK', lv: 'red', ...Airship._test.hour(new Date(2026, 11, 30, h, m)) }), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, lit = [];
        for (let i = 0; i < d.length; i += 4) if (d[i] > 200) lit.push(i / 4 % c.width);
        return [Math.min(...lit), c.width - 1 - Math.max(...lit)]; }))""")
    ok(f'its board holds the hour with AM or PM, the longest too ({fits})', all(a >= 1 and b >= 1 for a, b in fits), fits)
    until(pg, "() => Airship._test.frame() === 0 || Airship._test.frame() === 8", 6000); ev("() => { const s = Airship._test.ship; s.i = 14; s.j = s.lane = 16; const [X, Y] = MapView.tileToWorld(14, 16); MapView.setCam({ x: X, y: Y - 60, z: 6 }); }"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(SHOTS / '1065-airship-back.png')); ev("() => MapView.setCam({ z: 2 })")
    watch()
    ev("() => Motion.set('still')"); ok('Still holds it off', not ev("() => Airship.on()")); ev("() => Motion.set('full')")
    pg.click('#btnTraffic'); ok('and so does Traffic off', not ev("() => Airship.on()")); pg.click('#btnTraffic')
    open_settings(pg, 'life'); pg.click('#optAirship')
    ok("Settings, Life keeps it in, a city's setting", not ev("() => Airship.on()") and ev("() => DB.city.airship") is False)
    pg.click('#btnTabReset'); pg.wait_for_timeout(150)
    ok('Reset to defaults lets it out', ev("() => Airship.on() && DB.city.airship")); close_settings(pg)

    # Bubbles
    pg.click('#btnBubbles'); pg.wait_for_timeout(100)
    ok('Bubbles offers Claude, after Tasks', ev("() => [...document.querySelectorAll('.dropup-btn')].map(e => e.dataset.value)") == ['all', 'red', 'tasks', 'claude', 'none'])
    pg.click('.dropup-btn[data-value="claude"]'); pg.wait_for_timeout(200)
    bub = {k: ev(f"() => MapView._bubblesOf('{v}').filter(x => x.kind === 'urgency').map(x => [x.color, x.text])") for k, v in (('gp', gp), ('ch', ch))}
    ok('each building wears its part of the week', bub['gp'] == [['claude', '88%']] and bub['ch'][0][1] in ('12%', '13%'), bub)
    ok('its button says Claude', text('#bubblesLabel') == 'Claude')
    pg.screenshot(path=str(SHOTS / '1062-claude-view.png'))
    watch(parts=[{'folder': FOLDER, 'n': 1000}, {'folder': 'C:\\Work\\City', 'n': 4}])
    until(pg, lambda: ev(f"() => MapView._bubblesOf('{ch}').some(x => x.text === '<1%')"), 4000)
    ok('a part under 1% says so', ev(f"() => MapView._bubblesOf('{ch}').filter(x => x.kind === 'urgency').map(x => x.text)") == ['<1%'], ev(f"() => MapView._bubblesOf('{ch}')"))
    watch(); pg.reload(); ready(pg, 1500)
    ok('a reload keeps the view and the last numbers at once', ev("() => MapView.bubbleMode()") == 'claude' and text('#usageNum') == '15%', (ev("() => MapView.bubbleMode()"), text('#usageNum')))
    ok('the city itself holds none of it', 'five_hour' not in ev("() => JSON.stringify(DB)") and not ev("() => 'usage' in DB"))
    ev("() => MapView.setBubbleMode('all')")
    if ev("() => ClaudeWork.state()") != 'on': ev("() => Settings.open('links')"); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); ev("() => Settings.close()")

    # Reports
    day_ms = 86400000
    o1 = w_end - 5 * day_ms; watch(outs=[{'at': w_end - 9 * day_ms, 'resets': w_end - 9 * day_ms + 3600000}, {'at': o1, 'resets': o1 + 3600000}, {'at': o1 + 2 * 3600000, 'resets': o1 + 3 * 3600000}])
    ev("() => Reports.open('claude')"); pg.wait_for_timeout(200)
    ok('Reports has a Claude tab', ev("() => [...document.querySelectorAll('#rpTabs .set-tab')].map(e => e.textContent)") == ['Weeks', 'Records', 'Claude'] and ev("() => Reports.tab()") == 'claude')
    wk = ev("() => [...document.querySelectorAll('#rpClaudeWeeks .rp-bar')].map(e => [e.querySelector('b').textContent, e.classList.contains('now')])")
    ok('how full each week got, this one so far, as it stands', wk == [['27%', False], ['58%', False], ['15%', True]], wk)
    lab = ev("m => new Date(m).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' }).replace(',', '')", o1)
    ok('the sessions that ran out this week', all(v in text('#rpClaudeOuts') for v in ('2', lab, clock(o1), clock(o1 + 2 * 3600000))), text('#rpClaudeOuts'))
    ok('every building\'s part', ev("() => [...document.querySelectorAll('#rpClaudeBy .rp-name')].map(e => e.textContent)") == ['Garden planner', 'Nullovation City'])
    pg.screenshot(path=str(SHOTS / '1063-reports-claude.png'))
    watch(session=12, outs=[]); ok('it follows the watcher while open', '12%' in text('#rpBody'), text('#rpBody'))
    pg.focus('#rpTabs [data-tab="claude"]'); pg.keyboard.press('ArrowRight')
    ok('the arrows go round the three tabs', ev("() => Reports.tab()") == 'weeks'); ev("() => Reports.close()")

    # Proxima
    ev("() => { Gus.hush(); News.hide(); Proxima.hush(); Hold.setQuiet(false); Proxima._test.forget(); }"); pg.wait_for_timeout(500)   # the 94% above was her word on this session
    says = lambda: text('#pxSayText') if shown('#pxSay') else None
    watch(session=79); pg.wait_for_timeout(900); ok('at 79% she says nothing', says() is None, says())
    watch(session=82)
    ok('at 80% she says it runs low, her bubble opening by itself', until(pg, lambda: all(v in (says() or '') for v in ('82%', clock(s_end))), 6000), says())
    ok('as Heads up, with who used it', text('#pxSay .lc-tname') == 'Heads up', text('#pxSay .lc-tname'))
    pg.screenshot(path=str(SHOTS / '1064-proxima-low.png'))
    pg.click('#pxSayRead'); pg.wait_for_timeout(200)
    ok('which opens the panel', shown('#usagePanel') and not shown('#pxSay')); pg.keyboard.press('Escape')
    watch(session=88); pg.wait_for_timeout(900); ok('once a session: at 88% no second word', says() is None, says())
    watch(session=100, outs=[{'at': s_end - 600000, 'resets': s_end}])
    ok('and when it runs out', until(pg, lambda: clock(s_end) in (says() or '') and '%' not in says(), 6000), says())
    ev("() => Proxima.hush()"); pg.wait_for_timeout(700)
    ok('minimized, it waits in News and does not open again', says() is None and 'usage' in [x if isinstance(x, str) else x['kind'] for x in ev("() => Proxima._test.queue()")], ev("() => Proxima._test.queue()"))
    past = ev("() => Date.now() - 2000")
    watch(session=100, s=past, outs=[{'at': past - 600000, 'resets': past}])
    ok('its time come, Claude is back, though nothing new was said', until(pg, lambda: bool(says()) and clock(s_end) not in says(), 6000) and not shown('#pxSayRead'), says())
    ok('and the gauge starts at the week\'s number, with no session running', text('#usageNum') == '15%', ev("() => Usage.title()"))
    pg.click('#pxSayClose'); pg.wait_for_timeout(200); ev("() => Proxima.hush()")
    watch(week=81); pg.wait_for_timeout(300)
    ok('the week runs low in its own words', until(pg, lambda: all(v in (says() or '') for v in ('81%', day(w_end), clock(w_end))), 6000), says())
    watch(week=100)
    ok('the same bubble says it is out', until(pg, lambda: day(w_end) in (says() or '') and clock(w_end) in says() and '%' not in says(), 6000), says())
    watch(); pg.wait_for_timeout(300); ok('no longer true, it goes by itself', not any(isinstance(x, dict) and x['kind'] == 'usage' for x in ev("() => Proxima._test.queue()")) and says() is None, says())
    ev("() => { for (const l of DB.leaders) if (l.positions) l.positions = l.positions.filter(x => x !== 'reports'); }")
    watch(session=85, s=s_end + 60000); pg.wait_for_timeout(900); ok('with no one holding the reports it goes unsaid', says() is None, says())

    # the Attack panel
    watch(session=10, folders={}); ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(200)
    ok('the Attack panel says where the session stands, over Attack', ev("() => { const a = document.querySelector('#atkUsage').getBoundingClientRect(), b = document.querySelector('#atkGo').getBoundingClientRect(); return a.bottom <= b.top; }"), text('#atkUsage'))
    watch(session=100, folders={}); ok('and when it is used up', clock(s_end) in text('#atkUsage'), text('#atkUsage'))
    watch(session=20, week=92, folders={}); ok('with the week once it runs high', '92%' in text('#atkUsage'), text('#atkUsage'))
    ev("() => Attack.close()")

    # room, and the ends of it
    for w in (1500, 1330, 1240, 1000, 800):
        pg.set_viewport_size({'width': w, 'height': 800}); pg.wait_for_timeout(150)
        r = ev("() => { const t = document.querySelector('.map-tools').getBoundingClientRect(), m = document.querySelector('#menu').getBoundingClientRect(), k = document.querySelector('.keyhint'), s = getComputedStyle(k).display; return [t.left, m.right, s === 'none' ? 0 : k.getBoundingClientRect().right]; }")
        ok(f'at {w} px the bar stays clear of the side bar and the hint ({r})', r[0] >= r[1] and r[0] >= r[2], r)
    pg.set_viewport_size({'width': 1500, 'height': 900})
    watch(at=ev("() => Date.now() - 9 * 86400e3")); ok('a word 9 days old shows nothing', not shown('#btnUsage') and not ev("() => Airship.on()"))
    ctx.close()
    ctx, pg = start(390, 844, fake=False, has_touch=True, is_mobile=True)
    ok('on a phone, which has no Claude folder, there is no gauge', not pg.is_visible('#btnUsage') and not pg.evaluate("() => Usage.has()"))
    ctx.close(); b.close()
bad = [e for e in errors if 'favicon' not in e]
ok('no console errors', not bad, bad[:5])
