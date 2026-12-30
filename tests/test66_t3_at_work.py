"""T3 at work (0.2.9, Abdurrahman's task "Animate T3 when its working", from the T3 at Work mock and his answer in the
chat: "pick from: I1 (default), I4, I6, I7, I10, I13. Task picks: R5, R6, R17. Drones (now its own option): On/Off on
default. Working now block: On/Off").

While Claude works on a task in T3, the task moves in the project view and in All tasks: its T3 mark in one of six ways
(Blink by default), the whole task in one of three (Work stripes by default), Claude's drones round the mark (on), and a
Working now group at the top of the building's tasks (off). Settings has a T3 tab for them, kept in this browser.
Nothing moves while Motion is Still, on a ticked task, or once the thread stops; with no watcher, Claude's hooks say
it. A task that waits on you (his task "Stop the working animation on a task that waits for me") wears the same look
still and yellow, the drones parked by its mark, hovering there with a ? each, all gone while the mouse is on the row."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:300] + ')'))

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN = 'C:\\Users\\me\\garden'
BEDS, PLAN = 'Draw the beds on a grid', 'Save a plan as a file'
def S(session, state, mins=0, **kw):
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t66')) { sessionStorage.setItem('nc-t66', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); localStorage.setItem('nullovation-city:motion', 'full'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        js(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    js("() => { News._test.forget(); Hold.setQuiet(true); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js(f"() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true }}); persistNow(); }}")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    close_settings(pg)
    # two tasks keep a T3 thread each: the beds' runs, the plan's waits on you
    js(f"""() => {{ const p = getProject('{gp}');
      p.todos.find(t => t.text === {json.dumps(BEDS)}).threads = [{{ id: 'cli:b-1', env: 'env-1234', agent: 'Opus 5.5', kind: 'build', title: {json.dumps(BEDS)}, at: Date.now() - 600000, last: Date.now() - 60000 }}];
      p.todos.find(t => t.text === {json.dumps(PLAN)}).threads = [{{ id: 'cli:p-1', env: 'env-1234', agent: 'Opus 5.5', kind: 'build', title: {json.dumps(PLAN)}, at: Date.now() - 900000, last: Date.now() - 120000 }}];
      window.changed(p); }}""")
    def watch(beds='running', plan='waiting', age=0, plan_extra=None):
        w = {'app': 'nullovation-city', 'kind': 't3-watch', 'at': 0, 'running': True, 't3': '0.1.11', 'threads': [
            {'id': 'cli:b-1', 'env': 'env-1234', 'title': BEDS, 'status': beds, 'folder': GARDEN, 'updated': 0, 'last': {'text': 'Drawing the grid.'}},
            {'id': 'cli:p-1', 'env': 'env-1234', 'title': PLAN, 'status': plan, 'folder': GARDEN, 'updated': 0, 'last': {'text': 'Which file name?'}}]}
        if plan_extra: w['threads'][1].update(plan_extra)
        js("([d, age]) => { d.at = Date.now() - age; for (const t of d.threads) t.updated = d.at; window.__ct = (window.__ct || 0) + 1; window.__sub.set('t3/watch.json', { text: JSON.stringify(d), t: Date.now() + window.__ct }); }", [w, age])
        js("() => T3.readWatch()"); pg.wait_for_timeout(500)
    def row(name, where='#pv'):
        return js("""([name, where]) => { const li = [...document.querySelectorAll(where + ' li.task:not(.pv-now-row), ' + where + ' li.at-row')].find(x => (x.querySelector('.task-title, .at-task') || {}).textContent === name);
          if (!li) return null; const m = li.querySelector('.t3-open'), ic = m && m.querySelector('.t3-ic');
          return { cls: [...li.classList].filter(c => c.startsWith('t3')), mark: m ? [...m.classList].filter(c => c === 'working' || c === 'waiting' || c.startsWith('t3m-')) : null,
            drones: m ? m.querySelectorAll('.t3-drone').length : 0, dots: m ? m.querySelectorAll('.t3-dots i').length : 0,
            markAnim: ic ? getComputedStyle(ic).animationName : null, btnAnim: m ? getComputedStyle(m).animationName : null,
            fxAnim: m && m.querySelector('.t3-fx') ? getComputedStyle(m.querySelector('.t3-fx')).animationName : null,
            fxShown: m && m.querySelector('.t3-fx') ? getComputedStyle(m.querySelector('.t3-fx')).display : null,
            dronesShown: m && m.querySelector('.t3-drones') ? getComputedStyle(m.querySelector('.t3-drones')).display : null,
            rowAnim: getComputedStyle(li).animationName, before: getComputedStyle(li, '::before').animationName, after: getComputedStyle(li, '::after').animationName }; }""", [name, where])
    def look_set(**kw):
        for k, v in kw.items(): js("([k, v]) => T3.setLook(k, v)", [k, v])
        pg.wait_for_timeout(200)

    # ---------- the defaults: Blink, Work stripes, drones, no Working now ----------
    watch()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    r = row(BEDS)
    ok(f'a task Claude works on in T3 wears Work stripes, the default ({r and r["cls"]})', r and r['cls'] == ['t3-working', 't3t-stripes'] and r['rowAnim'] == 't3-stripes', r)
    ok(f'its mark blinks, the status card\'s Claude dot\'s beat, the default ({r and (r["mark"], r["markAnim"])})', r and r['mark'] == ['working', 't3m-blink'] and r['markAnim'] == 'claude-pulse', r)
    ok(f'and two of Claude\'s drones work round the mark, on by default ({r and r["drones"]})', r and r['drones'] == 2, r)
    w = row(PLAN)
    WAITS = ['t3-waits', 't3t-stripes']
    ok(f'a task whose thread waits on you stops, its stripes still and its drones parked ({w and (w["cls"], w["mark"], w["drones"])})', w and w['cls'] == WAITS and w['mark'] == ['waiting'] and w['drones'] == 2 and w['rowAnim'] == 'none' and w['markAnim'] == 'none' and w['btnAnim'] == 'none', w)
    plain = row('Add plant icons')
    ok('a task with no thread is as it was', plain and plain['cls'] == [] and plain['mark'] is None, plain)
    ok('no Working now group by default', js("() => !document.querySelector('#pv .pv-now')"))

    # ---------- it waits on you: yellow, parked and hovering, pointed at or not ----------
    ROW = f"[...document.querySelectorAll('#pv .ms-list li.task')].find(li => li.querySelector('.task-title').textContent === {json.dumps(PLAN)})"
    def waits():
        return js(f"""() => {{ const li = {ROW}, m = li.querySelector('.t3-open'), c = m.querySelector('.t3-crew'), d = m.querySelector('.t3-drone');
          return {{ bg: getComputedStyle(li).backgroundImage, mark: getComputedStyle(m).color, q: [...m.querySelectorAll('.t3-q path, .t3-q rect[fill="#EFB302"]')].length > 0,
            marks: m.querySelectorAll('.t3-q').length, crew: c ? getComputedStyle(c).visibility : null, rot: d ? getComputedStyle(d).animationName : null }}; }}""")
    y = waits()
    ok(f'the stripes are yellow 3, and the mark yellow ({y["mark"]})', 'rgb(77, 61, 28)' in y['bg'] and y['mark'] == 'rgb(239, 179, 2)', y)
    ok('a yellow ? over each of the two drones, their rotors turning', y['marks'] == 2 and y['q'] and y['crew'] == 'visible' and y['rot'] == 't3-vis-ask', y)
    PARKED = "() => T3._crew().drones.filter(d => d.key.startsWith('parked:pv:') && d.shown)"
    seen = set(); far = []
    for _ in range(40):
        for x, y2 in js(f"""() => [...{ROW}.querySelectorAll('.t3-park')].map(e => {{ const m = new DOMMatrix(getComputedStyle(e).transform); return [m.m41, m.m42]; }})"""):
            seen.add((x, y2)); far.append(max(abs(x), abs(y2)))
        pg.wait_for_timeout(100)
    ok(f'and they hover in their place, a couple of pixels, whole ones ({len(seen)} spots, {max(far)} px at most)',
       len(seen) >= 3 and max(far) <= 3 and all(x == int(x) and y2 == int(y2) for x, y2 in seen) and len(js(PARKED)) == 2, sorted(seen))
    li = pg.query_selector('#pv .ms-list li.task.t3-waits')
    bb = li.bounding_box()
    pg.screenshot(path=str(SH / '668-t3-waits.png'), clip={'x': bb['x'] - 40, 'y': bb['y'] - 70, 'width': bb['width'] + 80, 'height': bb['height'] + 100})
    pg.hover('#pv .ms-list li.task.t3-waits'); pg.wait_for_timeout(300)
    h = waits()
    ok(f'while the mouse is on it, the yellow and the drones stay ({h["crew"]})', 'rgb(77, 61, 28)' in h['bg'] and h['crew'] == 'visible' and h['mark'] == 'rgb(239, 179, 2)', h)
    pg.screenshot(path=str(SH / '669-t3-waits-hover.png'), clip={'x': bb['x'] - 40, 'y': bb['y'] - 70, 'width': bb['width'] + 80, 'height': bb['height'] + 100})
    EDGE = f"() => {{ const li = {ROW}; return [li.matches(':hover'), getComputedStyle(li).boxShadow, getComputedStyle(li, '::after').display, getComputedStyle(li, '::after').content]; }}"
    look_set(task='runner'); e = js(EDGE)
    ok('so does Runner\'s yellow frame', e[0] and 'rgba(239, 179, 2' in e[1], e)
    look_set(task='pulse'); e = js(EDGE)
    ok('and Pulse line\'s yellow line', e[0] and e[2] == 'block' and e[3] == '""', e)
    look_set(task='stripes')
    js("() => FullView.close()"); pg.wait_for_timeout(300); js("() => AllTasks.open()"); pg.wait_for_timeout(500)
    AT = '#atList li.at-row.t3-waits'
    pg.hover(AT); pg.wait_for_timeout(300)
    a = js(f"() => {{ const li = document.querySelector('{AT}'); return [li.matches(':hover'), getComputedStyle(li).backgroundImage, getComputedStyle(li.querySelector('.t3-crew')).visibility]; }}")
    ok('and in All tasks, the yellow and the drones', a[0] and 'rgb(69, 55, 25)' in a[1] and a[2] == 'visible', a)
    ab = pg.query_selector(AT).bounding_box()
    pg.screenshot(path=str(SH / '66a-t3-waits-all-hover.png'), clip={'x': ab['x'] - 10, 'y': ab['y'] - 40, 'width': ab['width'] + 20, 'height': ab['height'] + 80})
    js("() => AllTasks.close()"); js(f"() => FullView.open('{gp}')")
    pg.mouse.move(5, 5); pg.wait_for_timeout(500)

    # ---------- a wizard round with questions open waits too ----------
    ICONS = 'Add plant icons'
    js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(ICONS)});
      t.threads = [{{ id: 'cli:r-1', env: 'env-1234', agent: 'Opus 5.5', kind: 'think', title: t.text, at: Date.now() - 900000, last: Date.now() - 500000 }}];
      t.round = {{ title: 'Icons, Round 1', file: 'icons.json', folder: '', a: null, marked: false, at: Date.now() - 400000, q: {{ meta: {{ title: 'Icons, Round 1' }}, questions: [{{ id: 'A1', title: 'Size', question: 'How big?', options: [{{ id: 'a', label: '16' }}] }}] }} }};
      window.changed(p); FullView.render(); }}""")
    pg.wait_for_timeout(400)
    r = row(ICONS)
    ok(f'a task whose round has a question open waits, though its thread handed back ({r and (r["cls"], r["mark"])})', r and r['cls'] == WAITS and r['mark'] == ['waiting'] and r['drones'] == 2, r)
    ok('its mark says it waits on you', 'waiting on you' in js(f"() => [...document.querySelectorAll('#pv .ms-list li.task')].find(li => li.querySelector('.task-title').textContent === {json.dumps(ICONS)}).querySelector('.t3-open').title"))
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(ICONS)}); t.round.marked = true; t.round.went = true; window.changed(p); FullView.render(); }}"); pg.wait_for_timeout(400)
    ok('its questions closed, Claude gone on without answers, it is handed back, plain again', (row(ICONS) or {}).get('cls') == [])
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(ICONS)}); delete t.round; delete t.threads; window.changed(p); FullView.render(); }}"); pg.wait_for_timeout(400)

    # ---------- Claude waiting on the tests it started is working (T3 While Tests Run, Round 1, "Build as drawn") ----------
    def where(name):
        js(f"() => FullView.openTask('{gp}', getProject('{gp}').todos.find(t => t.text === {json.dumps(name)}).id)"); pg.wait_for_timeout(400)
        got = js("() => (document.querySelector('.t3-thread-where') || {}).textContent || null")
        js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
        return got
    for label, extra in (('a watcher from before: waiting, a command pending, no question', dict(plan='waiting', plan_extra={'background': 1, 'approval': True, 'asks': []})),
                         ('the watcher saying Claude waits on its own command', dict(plan='running', plan_extra={'background': 1, 'bgWait': True, 'pending': 0}))):
        watch(**extra)
        r = row(PLAN)
        ok(f'{label}: the task moves as any task at work, Work stripes, Blink and the drones ({r and (r["cls"], r["mark"], r["drones"])})',
           r and r['cls'] == ['t3-working', 't3t-stripes'] and r['mark'] == ['working', 't3m-blink'] and r['drones'] == 2, r)
        ok(f'{label}: its thread says working, not waiting for your OK', where(PLAN) == 'Opus 5.5, working', where(PLAN))
    watch(plan='waiting', plan_extra={'background': 1, 'pending': 1, 'approval': True, 'asks': []})
    w = row(PLAN)
    ok(f'one that asks for your OK while its tests run waits on you, yellow and still ({w and (w["cls"], w["mark"])})', w and w['cls'] == WAITS and w['mark'] == ['waiting'] and w['rowAnim'] == 'none', w)
    ok('and its thread says waiting for your OK', where(PLAN) == 'Opus 5.5, waiting for your OK', where(PLAN))
    js("() => AllTasks.open()"); pg.wait_for_timeout(600)
    watch(plan='waiting', plan_extra={'background': 1, 'approval': True, 'asks': []})
    a = row(PLAN, '#allTasks')
    ok(f'in All tasks too, the task waiting on its tests moves ({a and (a["cls"], a["mark"])})', a and a['cls'] == ['t3-working', 't3t-stripes'] and a['mark'] == ['working', 't3m-blink'] and a['drones'] == 2, a)
    js("() => AllTasks.close()"); pg.wait_for_timeout(300)
    watch()
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    ok('back to waiting on you, the plan is still again', (row(PLAN) or {}).get('cls') == WAITS)
    li = pg.query_selector('#pv li.task.t3-working')
    pg.wait_for_timeout(300)
    bb = li.bounding_box()
    pg.screenshot(path=str(SH / '660-t3-work-default.png'), clip={'x': bb['x'] - 40, 'y': bb['y'] - 60, 'width': bb['width'] + 80, 'height': bb['height'] + 120})

    # ---------- Claude's drones at random, and in step when drawn again (0.2.18, "Drones in task list are cut") ----------
    # where each drone's middle shows once the frame is drawn, from the mark's middle, as the screen has it: from the
    # drone's own box, since the Visor of the new art style is larger than the old drone's 14 by 10 (1.0.10)
    POS = """async (where) => { await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const m = document.querySelector(where + ' .t3-open.working'); if (!m) return null;
      const r = m.getBoundingClientRect(), cx = r.x + r.width / 2, cy = r.y + r.height / 2;
      return [...m.querySelectorAll('.t3-drone')].map(d => { const q = d.getBoundingClientRect(); return [Math.round(q.x + q.width / 2 - cx), Math.round(q.y + q.height / 2 - cy)]; }); }"""
    CREW = "(p) => T3._crew().drones.filter(d => d.key.startsWith(p + ':') && d.shown)"
    def flight(where, redraw, n=40):
        """Samples the drones about every 100 ms for n samples, the city drawing them again every fifth: how far they
        went between two frames, the spots they flew to, how far from the mark, and how many drawings were new."""
        prev, big, spots, xs, ys, fresh, legs0 = None, 0, [set(), set()], [], [], 0, js("() => T3._crew().legs")
        for k in range(n):
            if k % 5 == 4:
                js(f"() => {{ for (const d of document.querySelectorAll('{where} .t3-open.working .t3-drone')) d.__was = 1; }}")
                js(redraw)
                fresh += js(f"() => [...document.querySelectorAll('{where} .t3-open.working .t3-drone')].every(d => !d.__was)") is True
            p = js(POS, where) or []
            if prev and len(prev) == len(p) == 2:
                for a, c in zip(prev, p): big = max(big, abs(a[0] - c[0]), abs(a[1] - c[1]))
            for i, q in enumerate(p[:2]): spots[i].add(tuple(q)); xs.append(q[0]); ys.append(q[1])
            prev = p
            pg.wait_for_timeout(70)
        return {'big': big, 'spots': [len(s) for s in spots], 'x': (min(xs), max(xs)) if xs else None, 'y': (min(ys), max(ys)) if ys else None,
                'fresh': fresh, 'legs': js("() => T3._crew().legs") - legs0}
    STEP = """(where) => document.getAnimations().filter(a => a.animationName && /^(t3-|claude-pulse$)/.test(a.animationName) && a.effect.target.closest(where))
      .map(a => [a.animationName, a.startTime])"""
    crew0 = js(CREW, 'pv')
    ok(f'two drones, each on a leg of its own, never in step ({[(d["kind"], round(d["ends"])) for d in crew0]})',
       len(crew0) == 2 and all(d['flying'] for d in crew0) and abs(crew0[0]['ends'] - crew0[1]['ends']) > 1, crew0)
    f = flight('#pv', "() => FullView.refreshThreads()")
    ok(f'they fly at random round the mark, from spot to spot ({f["spots"]} spots, x {f["x"]}, y {f["y"]})',
       min(f['spots']) >= 4 and -59 <= f['x'][0] and f['x'][1] <= 19 and -15 <= f['y'][0] and f['y'][1] <= 3, f)
    ok(f'the city draws the mark again {f["fresh"]} times, and each drone picks up where it was: {f["big"]} px at most between two frames',
       f['fresh'] == 8 and f['big'] <= 8, f)
    ok(f'the page wakes once a leg, about once a second a drone ({f["legs"]} legs in about 4 seconds)', 2 <= f['legs'] <= 20, f)
    st = js(STEP, '#pv li.task.t3-working')
    ok(f'the stripes, the blink and the rotors keep the page\'s clock, so a row drawn again carries on ({st})',
       {'t3-stripes', 'claude-pulse', 't3-vis-rot'} <= {s[0] for s in st} and all(s[1] == 0 for s in st), st)

    # ---------- Settings, T3 ----------
    open_settings(pg, 't3')
    st = js("""() => ({ tabs: [...document.querySelectorAll('#setTabs .set-tab')].map(b => b.dataset.tab),
      marks: [...document.querySelectorAll('#optT3Mark .set-choice')].map(b => [b.textContent, b.getAttribute('aria-pressed')]),
      tasks: [...document.querySelectorAll('#optT3Task .set-choice')].map(b => [b.textContent, b.getAttribute('aria-pressed')]),
      drones: document.querySelector('#optT3Drones').checked, now: document.querySelector('#optT3Now').checked,
      sample: (() => { const li = document.querySelector('#t3Sample li.task'); return li && [...li.classList].join(' ') + ' | ' + [...li.querySelector('.t3-open').classList].join(' '); })(),
      changed: document.querySelector('#setTabs [data-tab="t3"]').classList.contains('changed') })""")
    ok(f'Settings has a T3 tab, last, beside Links ({st["tabs"]})', st['tabs'] == ['city', 'life', 'look', 'sound', 'projects', 'saving', 'links', 't3'], st['tabs'])
    ok(f'The T3 mark: Blink, Orbit, Ping, Shine, Typing dots and Swap, Blink pressed ({st["marks"]})',
       st['marks'] == [['Blink', 'true'], ['Orbit', 'false'], ['Ping', 'false'], ['Shine', 'false'], ['Typing dots', 'false'], ['Swap', 'false']], st['marks'])
    ok(f'The task: Runner, Work stripes and Pulse line, Work stripes pressed ({st["tasks"]})', st['tasks'] == [['Runner', 'false'], ['Work stripes', 'true'], ['Pulse line', 'false']], st['tasks'])
    ok('Drones on and Working now off, and no dot on the tab', st['drones'] is True and st['now'] is False and not st['changed'], st)
    ok(f'a task as the picks make it shows under the heading ({st["sample"]})', st['sample'] and 't3-working t3t-stripes' in st['sample'] and 't3m-blink' in st['sample'], st['sample'])
    pg.screenshot(path=str(SH / '661-t3-settings.png'), clip=pg.query_selector('#menu').bounding_box())

    # ---------- each pick, live on the row ----------
    expect = {'Orbit': ('t3m-orbit', 'fxAnim', 't3-orbit'), 'Ping': ('t3m-ping', 'fxAnim', 't3-ping'), 'Shine': ('t3m-shine', 'fxAnim', 't3-shine'),
              'Typing dots': ('t3m-dots', 'dots', 3), 'Swap': ('t3m-swap', 'btnAnim', 't3-swap'), 'Blink': ('t3m-blink', 'markAnim', 'claude-pulse')}
    for label, (cls, key, want) in expect.items():
        pg.click('#optT3Mark .set-dd'); pg.click(f'#optT3Mark .set-choice:has-text("{label}")'); pg.wait_for_timeout(250)
        r = row(BEDS)
        ok(f'{label}: the row\'s mark moves so at once ({r and (r["mark"], r[key])})', r and cls in r['mark'] and r[key] == want, r)
        if label == 'Shine':
            m = pg.query_selector('#pv li.t3-working .t3-open').bounding_box()
            pg.wait_for_timeout(900)
            pg.screenshot(path=str(SH / '662-t3-mark-shine.png'), clip={'x': m['x'] - 70, 'y': m['y'] - 20, 'width': 120, 'height': 60})
    pg.click('#optT3Mark .set-dd'); pg.click('#optT3Mark .set-choice:has-text("Orbit")'); pg.wait_for_timeout(200)
    ok('a pick off the default puts the dot on its row and the tab', js("() => document.querySelector('[data-set=\"t3Mark\"]').classList.contains('changed') && document.querySelector('#setTabs [data-tab=\"t3\"]').classList.contains('changed')"))
    for label, cls, key, want in [('Runner', 't3t-runner', 'before', 't3-run'), ('Pulse line', 't3t-pulse', 'after', 't3-pulse'), ('Work stripes', 't3t-stripes', 'rowAnim', 't3-stripes')]:
        pg.click('#optT3Task .set-dd'); pg.click(f'#optT3Task .set-choice:has-text("{label}")'); pg.wait_for_timeout(250)
        r = row(BEDS)
        ok(f'{label}: the whole task moves so at once ({r and (r["cls"], r[key])})', r and r['cls'] == ['t3-working', cls] and r[key] == want, r)
        smp = js("() => [...document.querySelector('#t3Sample li.task').classList].join(' ')")
        ok(f'and the sample in Settings follows ({smp})', cls in smp, smp)
        if label == 'Pulse line':
            li = pg.query_selector('#pv li.task.t3-working').bounding_box()
            pg.screenshot(path=str(SH / '663-t3-task-pulse.png'), clip={'x': li['x'] - 20, 'y': li['y'] - 30, 'width': li['width'] + 40, 'height': li['height'] + 60})
        if label == 'Runner':
            li = pg.query_selector('#pv li.task.t3-working').bounding_box()
            pg.wait_for_timeout(700)
            pg.screenshot(path=str(SH / '664-t3-task-runner.png'), clip={'x': li['x'] - 20, 'y': li['y'] - 30, 'width': li['width'] + 40, 'height': li['height'] + 60})
    pg.click('#optT3Drones'); pg.wait_for_timeout(250)
    r = row(BEDS)
    ok(f'Drones off: none round the mark ({r and r["drones"]})', r and r['drones'] == 0, r)
    pg.click('#optT3Drones'); pg.wait_for_timeout(250)
    ok('and on again', (row(BEDS) or {}).get('drones') == 2)

    # ---------- Working now ----------
    pg.click('#optT3Now'); pg.wait_for_timeout(300)
    now = js("""() => { const b = document.querySelector('#pv .pv-now'); if (!b) return null;
      return { head: b.querySelector('.pv-now-head').textContent, rows: [...b.querySelectorAll('li.task')].map(li => [li.querySelector('.task-title').textContent, (li.querySelector('.pv-now-ms') || {}).textContent, [...li.classList].join(' ')]),
        first: b.compareDocumentPosition(document.querySelector('#pv .ms-list')) & Node.DOCUMENT_POSITION_FOLLOWING }; }""")
    ok(f'Working now on: a group above the milestones with the task working and its milestone, and not the one that waits on you ({now})',
       now and now['head'] == 'Working now(1)' and now['rows'][0][:2] == [BEDS, 'First release'] and 't3-working' in now['rows'][0][2] and len(now['rows']) == 1 and now['first'], now)
    ok('the task still shows in its milestone too', row(BEDS) is not None and 't3-working' in row(BEDS)['cls'])
    pg.screenshot(path=str(SH / '665-t3-working-now.png'), clip=pg.query_selector('#pv [data-sec="todos"]').bounding_box())
    pg.click('#pv .pv-now .task-title'); pg.wait_for_timeout(500)
    ok('its title opens the task in its panel', js(f"() => !!document.querySelector('#pvSide') && document.querySelector('#pvSide').textContent.includes({json.dumps(BEDS)})"))
    js("() => { const x = document.querySelector('#pvSide .pv-top button[aria-label^=\"Close\"]'); if (x) x.click(); }"); pg.wait_for_timeout(300)

    # ---------- All tasks ----------
    close_settings(pg)
    js("() => AllTasks.open()"); pg.wait_for_timeout(700)
    a = row(BEDS, '#allTasks')
    ok(f'All tasks: the same task moves there too ({a and (a["cls"], a["mark"])})', a and a['cls'] == ['t3-working', 't3t-stripes'] and a['mark'] == ['working', 't3m-orbit'] and a['drones'] == 2, a)
    w = row(PLAN, '#allTasks')
    ok(f'the waiting one is yellow and still there too ({w and (w["cls"], w["drones"])})', w and w['cls'] == WAITS and w['drones'] == 2 and w['rowAnim'] == 'none', w)
    at = pg.query_selector('#allTasks li.at-row.t3-working').bounding_box()
    pg.screenshot(path=str(SH / '666-t3-all-tasks.png'), clip={'x': at['x'] - 30, 'y': at['y'] - 30, 'width': at['width'] + 60, 'height': at['height'] + 60})
    f = flight("#allTasks", "() => AllTasks.render()", 25)              # drawn whole, as when what it shows changes
    ok(f'All tasks draws every row again, and the drones carry on there too, to the mark\'s right ({f["big"]} px at most, x {f["x"]})',
       f['fresh'] == 5 and f['big'] <= 8 and -19 <= f['x'][0] and f['x'][1] <= 59, f)
    st = js(STEP, '#allTasks li.at-row.t3-working')
    ok(f'and the row\'s stripes and the orbit keep the page\'s clock ({st})', {'t3-stripes', 't3-orbit'} <= {s[0] for s in st} and all(s[1] == 0 for s in st), st)
    js("() => AllTasks.close()"); pg.wait_for_timeout(300)
    ok('All tasks closed: its drones land at the end of their leg', until(pg, lambda: not any(d['flying'] for d in js("() => T3._crew().drones.filter(d => d.key.startsWith('at:'))")), 6000))
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(600)              # All tasks closed the project view

    # ---------- the thread stops, and comes back ----------
    watch(beds='completed')
    r = row(BEDS)
    ok(f'once the thread stops, the task stops moving and Working now drops it, the waiting one with it ({r and (r["cls"], r["mark"])})', r and r['cls'] == [] and 't3m-orbit' not in (r['mark'] or []) and not js("() => !!document.querySelector('#pv .pv-now')"), r)
    watch()
    ok('working again: it moves again, and Working now is back', 't3-working' in (row(BEDS) or {}).get('cls', []) and js("() => !!document.querySelector('#pv .pv-now')"))

    # ---------- Motion on Still: nothing moves ----------
    js("() => { Motion.set('still'); }"); pg.wait_for_timeout(200)
    r = row(BEDS)
    ok(f'Motion on Still: the row and its mark hold still, the drones and the orbit put away ({r and (r["rowAnim"], r["fxShown"], r["dronesShown"])})',
       r and r['rowAnim'] == 'none' and r['markAnim'] == 'none' and r['fxShown'] == 'none' and r['dronesShown'] == 'none' and 't3-working' in r['cls'], r)
    ok('a waiting one still shows its drones, parked and still', waits()['crew'] == 'visible' and waits()['rot'] == 'none'
       and until(pg, lambda: not any(d['flying'] for d in js(PARKED)), 6000), (waits(), js(PARKED)))
    ok('and its drones stop at the end of their leg', until(pg, lambda: not any(d['flying'] for d in js(CREW, 'pv')), 6000), js(CREW, 'pv'))
    js("() => { Motion.set('full'); }"); pg.wait_for_timeout(200)
    ok('Full again: it moves', (row(BEDS) or {}).get('rowAnim') == 't3-stripes')
    ok('and its drones fly on', until(pg, lambda: [d['flying'] for d in js(CREW, 'pv')] == [True, True], 3000), js(CREW, 'pv'))
    pg.emulate_media(reduced_motion='reduce')
    ok('with the system\'s reduced motion, the drones stop too', until(pg, lambda: not any(d['flying'] for d in js(CREW, 'pv')), 6000), js(CREW, 'pv'))
    pg.emulate_media(reduced_motion='no-preference')
    ok('and fly on without it', until(pg, lambda: [d['flying'] for d in js(CREW, 'pv')] == [True, True], 3000), js(CREW, 'pv'))

    # ---------- a ticked task stays still ----------
    js(f"() => [...document.querySelectorAll('#pv .ms-list li.task')].find(li => li.querySelector('.task-title').textContent === {json.dumps(BEDS)}).querySelector('.cb').click()"); pg.wait_for_timeout(500)
    r = row(BEDS)
    ok(f'a ticked task does not move, though its thread runs on ({r and r["cls"]})', r and r['cls'] == [] and 't3m-orbit' not in (r['mark'] or []), r)
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === {json.dumps(BEDS)}); untickTask(p, t); window.changed(p); FullView.render(); }}"); pg.wait_for_timeout(400)
    ok('untick it, and it moves again', 't3-working' in (row(BEDS) or {}).get('cls', []))

    # ---------- with no watcher, Claude's hooks say it ----------
    watch(age=200000)                                   # the watcher not heard from: stale
    ok('the watcher gone and no session: the task stops moving', (row(BEDS) or {}).get('cls') == [])
    js(S('h1', 'working', 0, entry='t3-code', task=BEDS, project='Garden planner'))
    js("() => ClaudeWork.poll()"); pg.wait_for_timeout(900)
    ok(f'a session of Claude\'s working on the task, in T3, makes it move, redrawn as the hooks change ({(row(BEDS) or {}).get("cls")})', 't3-working' in (row(BEDS) or {}).get('cls', []), row(BEDS))
    js("() => { window.__cf.delete('h1.json'); }"); js("() => ClaudeWork.poll()"); pg.wait_for_timeout(900)
    ok('and stops once the session goes', (row(BEDS) or {}).get('cls') == [])
    watch()

    # ---------- kept in this browser, and Reset to defaults ----------
    kept = js("() => JSON.parse(localStorage.getItem('nullovation-city:t3Look'))")
    ok(f'kept in this browser as what differs from the defaults ({kept})', kept == {'mark': 'orbit', 'now': True}, kept)
    pg.reload()
    pg.wait_for_function("() => typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(800)
    ok('after a reload the picks hold', js("() => JSON.stringify(T3.look())") == json.dumps({'mark': 'orbit', 'task': 'stripes', 'drones': True, 'now': True}, separators=(',', ':')))
    open_settings(pg, 't3')
    pg.click('#btnTabReset'); pg.wait_for_timeout(250)
    st = js("() => ({ look: T3.look(), kept: localStorage.getItem('nullovation-city:t3Look'), mark: document.querySelector('#optT3Mark [aria-pressed=\"true\"]').textContent, now: document.querySelector('#optT3Now').checked, changed: document.querySelector('#setTabs [data-tab=\"t3\"]').classList.contains('changed') })")
    ok(f'Reset to defaults on the T3 tab: Blink, Work stripes, drones on, Working now off, nothing kept ({st})',
       st['look'] == {'mark': 'blink', 'task': 'stripes', 'drones': True, 'now': False} and st['kept'] is None and st['mark'] == 'Blink' and st['now'] is False and not st['changed'], st)
    close_settings(pg)

    # ---------- a phone: the tab bar still fits ----------
    ph = b.new_context(viewport={'width': 360, 'height': 760}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ph.add_init_script(TEST_CITY)
    pp = ph.new_page()
    pp.on('pageerror', lambda e: errors.append(str(e)))
    pp.goto(FILE)
    pp.wait_for_function("() => typeof Settings !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pp.wait_for_timeout(600)
    pp.evaluate("() => { Settings.open('t3'); }"); pp.wait_for_timeout(400)
    fit = pp.evaluate("() => { const t = document.querySelector('#setTabs'), r = t.getBoundingClientRect(); return { right: Math.round(r.right), w: innerWidth, last: Math.round(document.querySelector('#setTabs [data-tab=\"t3\"]').getBoundingClientRect().right), over: t.scrollWidth > t.clientWidth + 1 }; }")
    ok(f'on a phone 360 px wide the eight tabs fit ({fit})', fit['last'] <= fit['w'] and not fit['over'], fit)
    pp.screenshot(path=str(SH / '667-t3-settings-phone.png'))
    ph.close()

    ok('no console errors', not errors, errors[:5])
    b.close()
