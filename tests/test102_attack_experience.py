"""Pass 102: an attack, alive (1.0.14, his task "Attack : enhance the experience": "robots go crazy under the attack,
change the 6 default to 4 for the city. also the attack button show status, it becomes active when the attack is
active. the panel will show the leader. make it more alive."; Attack Experience, Rounds 1 and 2). Claude's crew is 4;
under an attack it works until the attack ends, called back from its finish loop rather than a second crew lifting
off, and the attack gets 2 Copters a task in its building's colors, 12 drones at most, which stay for its street
party. The Attack button wears the attack: coral work stripes, its bolt flickering, how many tasks are merged, a red dot
while it waits on you, its tooltip, and a tick once it ends until the panel is opened. The building's leader stands at
the panel's top, while you pick and while it runs: its line, Claude's latest thought, a ! while it waits on you; it
paces on the rows and waves when a task merges, whose row bursts. A Copter comes and goes by the Attack button, over it
and out over the map. Played with the Claude folder held in memory and the watcher's file written by hand."""
import json
from playwright.sync_api import sync_playwright
from testkit import fast_clock, pass_time, FILE, SHOTS, TEST_CITY, open_settings, close_settings, until, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))

FAKE = """
window.__sub = new Map(); window.__dirs = new Set(); window.__ct = 1;
const fail = n => { const e = new Error(n); e.name = n; throw e; };
const subfile = path => ({ kind: 'file', name: path.split('/').pop(),
  getFile: async () => { const f = window.__sub.get(path); if (!f) fail('NotFoundError'); return new File([f.text], path.split('/').pop(), { lastModified: f.t }); },
  createWritable: async () => { let buf = ''; return { write: async d => { buf += d; }, close: async () => { window.__sub.set(path, { text: buf, t: Date.now() + (window.__ct++) }); } }; } });
const subdirOf = (path, o) => { if (!(o && o.create) && !window.__dirs.has(path) && ![...window.__sub.keys()].some(k => k.startsWith(path + '/'))) fail('NotFoundError');
  window.__dirs.add(path); return subdir(path); };
const subdir = prefix => ({ kind: 'directory', name: prefix.split('/').pop(),
  getDirectoryHandle: async (n, o) => subdirOf(prefix + '/' + n, o),
  getFileHandle: async (n, o) => { const path = prefix + '/' + n; if (!window.__sub.has(path) && !(o && o.create)) fail('NotFoundError'); return subfile(path); },
  removeEntry: async n => { if (!window.__sub.has(prefix + '/' + n)) fail('NotFoundError'); window.__sub.delete(prefix + '/' + n); },
  entries: async function* () { const ds = new Set();
    for (const k of [...window.__sub.keys()]) { if (!k.startsWith(prefix + '/')) continue; const rest = k.slice(prefix.length + 1);
      if (rest.includes('/')) { const d = rest.split('/')[0]; if (!ds.has(d)) { ds.add(d); yield [d, subdir(prefix + '/' + d)]; } } else yield [rest, subfile(k)]; } } });
window.__subput = (path, d) => window.__sub.set(path, { text: JSON.stringify(d), t: Date.now() + (window.__ct++) });
window.__cdir = { kind: 'directory', name: 'Claude', queryPermission: async () => 'granted', requestPermission: async () => 'granted',
  getDirectoryHandle: async (n, o) => subdirOf(n, o),
  getFileHandle: async (n, o) => { if (!window.__sub.has(n) && !(o && o.create)) fail('NotFoundError'); return subfile(n); },
  removeEntry: async n => { window.__sub.delete(n); },
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }];
    for (const k of [...window.__sub.keys()]) if (!k.includes('/')) yield [k, subfile(k)]; } };
window.showDirectoryPicker = async () => window.__cdir;
window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web\\+dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
"""
FOLDER = 'C:\\Users\\me\\garden'
OKF = {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1); fast_clock(ctx)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t102')) { sessionStorage.setItem('nc-t102', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); localStorage.setItem('nullovation-city:traffic', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        ev(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    btn = lambda: ev("""() => { const b = document.querySelector('#btnAttack'), c = b.querySelector('.atk-btn-count'), cs = getComputedStyle(b), ic = b.querySelector('#attackIcon svg');
      return { on: b.classList.contains('atk-on'), ended: b.classList.contains('atk-ended'), count: c ? c.textContent : null, dot: !!b.querySelector('.atk-btn-dot'), title: b.title,
        stripes: cs.backgroundImage.includes('linear-gradient'), anim: cs.animationName, bolt: ic ? getComputedStyle(ic).animationName : '', icon: ic ? ic.getAttribute('data-ic') : '' }; }""")
    line = lambda: text('#atkLeadLine')
    def watch(attacks=None, folders=OKF):
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.11', 'threads': [], 'attacking': 1,
             'attacks': attacks or [], 'folders': folders}
        ev("(d) => window.__subput('t3/watch.json', d)", d)
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)

    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500)
    close_settings(pg)
    watch([])
    sp = ev(f"() => {{ const s = News.speakerOf(getProject('{gp}')); return {{ name: s.name, role: s.role, color: s.color }}; }}")
    tasks = ev(f"() => getProject('{gp}').todos.filter(t => isOpenTask(t) && t.shift !== 'errand').slice(0, 6).map(t => ({{ id: t.id, text: t.text }}))")
    nopen = ev(f"() => getProject('{gp}').todos.filter(t => isOpenTask(t)).length")
    T = [t['text'] for t in tasks]
    WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
    word = lambda n: WORDS[n] if n < 10 else str(n)

    # ---------- the button and the leader before an attack ----------
    b0 = btn()
    ok('with no attack, the button is as before: its bolt, its word, its tooltip', not b0['on'] and not b0['ended'] and b0['count'] is None and b0['icon'] == 'attack', b0)
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(300)
    ok('picking: the building\'s leader at the panel\'s top, its face, name and role (L1, L2)', text('.atk-lead-who b') == sp['name'] and (not sp['role'] or text('.atk-lead-role') == sp['role'])
       and ev("() => !!document.querySelector('.atk-lead .atk-lead-face .ld-face')") and ev("() => document.querySelector('.atk-lead').previousElementSibling.classList.contains('pv-top')"), text('.atk-lead'))
    want = 'Pick what we take on. ' + word(nopen).capitalize() + (' task is' if nopen == 1 else ' tasks are') + ' open here.'
    ok(f'its line says what is open ({line()})', line() == want, (line(), want))
    ok('no thought and no ! while you pick', ev("() => !document.querySelector('.atk-lead-thought') && !document.querySelector('.atk-lead-alert')"))
    ev(f"() => Attack._test.pick('{gp}', {json.dumps([tasks[0]['id'], tasks[1]['id']])})"); pg.wait_for_timeout(250)
    pass_time(pg, 2200)
    ok('its line types out, its face talking, then settles', ev("() => !document.querySelector('#atkLeadLine.typing') && !document.querySelector('#atkLeadFace.talking')"))

    # ---------- an attack running ----------
    keys = ['k1', 'k2', 'k3']
    ev(f"""() => {{ const p = getProject('{gp}'); p.attacks = [...(p.attacks || []), {{ id: 'aX', at: Date.now() - 38 * 60000, folder: {json.dumps(FOLDER)},
      tasks: {json.dumps([{'id': t['id'], 'key': k, 'title': t['text'], 'branch': 'attack/x-' + k, 'ra': ''} for t, k in zip(tasks, keys)])} }}]; changed(p, {{ touch: false }}); }}""")
    started = ev(f"() => getProject('{gp}').attacks.find(a => a.id === 'aX').at")
    def view(states, line=(), state='running', merge=None, extra=None, **more):
        ts = []
        for k, s in states.items():
            x = {'key': k, 'title': T[keys.index(k)] if k in keys else 'x', 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, 'state': s}
            x.update((extra or {}).get(k, {})); ts.append(x)
        return {'id': 'aX', 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started, 'state': state, 'env': 'env-1',
                'line': list(line), 'merge': merge or {}, 'finish': {}, 'tasks': ts, **more}
    watch([view({'k1': 'working', 'k2': 'working', 'k3': 'working'})])
    b1 = btn()
    ok('the button wears the attack: coral work stripes sliding, as a task at work in T3 (B3)', b1['on'] and b1['stripes'] and b1['anim'] == 't3-stripes', b1)
    ok('its bolt flickers now and then (B2)', b1['bolt'] == 'atk-flick', b1['bolt'])
    ok('how many tasks are merged, after its word (B1)', b1['count'] == '0/3' and text('#btnAttack') == 'Attack0/3', (b1['count'], text('#btnAttack')))
    ok('no red dot while nothing waits on you', not b1['dot'])
    talk = lambda: ev("() => { const b = document.querySelector('#attackView .atk-lead .atk-merge-talk'); return b ? { off: b.getAttribute('aria-disabled') === 'true', icon: !!b.querySelector('.ic') } : null; }")
    chat = lambda: ev("() => (Chat.isFull() ? ((Chat._test.view('full').c || {}).th || {}).id || '' : null)")
    ok('before the first merge, Talk about the merge is in the leader\'s box, disabled, with its icon', talk() == {'off': True, 'icon': True}, talk())
    ev("() => document.querySelector('#attackView .atk-merge-talk').click()"); pg.wait_for_timeout(200)
    ok('and pressed, it opens nothing', chat() is None, chat())
    ok(f'its tooltip: what it is doing, the building and how long it has run ({b1["title"]})', all(v in b1['title'] for v in ('Garden planner', '38 minutes', '0 of 3')), b1['title'])
    ok('the panel shows the attack, the building\'s leader at its top', text('.atk-t.on .atk-t-name') == 'Garden planner' and text('.atk-lead-who b') == sp['name'])
    pg.screenshot(path=str(SHOTS / 'test102_running.png'))

    # Claude's latest thought, from the attack's threads at work on the building
    TH = 'The burst can hang off the moment the watcher reports the merge.'
    ev("(d) => window.__subput('s-atk1.json', d)", {'v': 1, 'app': 'nullovation-city', 'kind': 'claude-session', 'session': 's-atk1', 'state': 'working', 'cwd': FOLDER + '\\src',
        'at': ev('() => Date.now()'), 'since': ev('() => Date.now() - 60000'), 'started': ev('() => Date.now() - 60000'), 'thought': TH, 'thoughtAt': ev('() => Date.now()')})
    ev("() => ClaudeWork.pollNow()")
    ok('Claude\'s latest thought under the line, in a thought bubble (L3, thought)', until(pg, lambda: text('.atk-lead-thought') == TH, 6000) and ev("() => document.querySelector('.atk-lead-thought').classList.contains('news-thought')"), text('.atk-lead-thought'))

    # waiting on you
    watch([view({'k1': 'waiting', 'k2': 'working', 'k3': 'working'}, extra={'k1': {'why': 'Which grid size?'}})])
    b2 = btn()
    ok('a red dot on the button while the attack waits on you (B1)', b2['dot'], b2)
    ok('a red ! on the leader\'s face', ev("() => !!document.querySelector('.atk-lead-face .atk-lead-alert')"))
    watch([view({'k1': 'round', 'k2': 'working', 'k3': 'working'})])

    # merging, then merged: the row bursts and the leader waves
    watch([view({'k1': 'merging', 'k2': 'working', 'k3': 'working'}, merge={'thread': 'mcp:merge', 'state': 'merging', 'current': 'k1'})])
    b3 = btn()
    ok('merging: no dot, its tooltip says so', not b3['dot'], b3)
    ok('the leader paces on the rows\' top line (L3, pace)', until(pg, lambda: ev("() => Walkers._test.live().some(w => w.key.startsWith('atk-pace:') && w.box[2] > 0)"), 4000)
       and ev("""() => { const w = Walkers._test.live().find(w => w.key.startsWith('atk-pace:')), r = document.querySelector('.atk-rows').getBoundingClientRect();
         return Math.abs(w.box[1] + w.box[3] - (r.top - 2)) <= 1 && w.box[0] >= r.left - 4 && w.box[0] + w.box[2] <= r.right + 4; }"""), ev("() => Walkers._test.live().map(w => w.key + ' ' + w.box)"))
    ok('with the first merge begun, it can be pressed', talk() == {'off': False, 'icon': True}, talk())
    ev("() => document.querySelector('#attackView .atk-merge-talk').click()")
    ok('and opens the merge conversation large, over the panel', until(pg, lambda: chat() == 'mcp:merge', 4000), chat())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes it, back on the attack', chat() is None and text('.atk-t.on .atk-t-name') == 'Garden planner', chat())
    wave0 = ev("() => Attack.waveAt()")
    watch([view({'k1': 'merged', 'k2': 'done', 'k3': 'working'}, line=['k2'], merge={'thread': 'mcp:merge', 'state': 'idle'}, extra={'k1': {'version': '1.0.1', 'mergedAt': started + 60000}})])
    ok('a task merged: its row bursts with the building\'s particles (L3, burst)', ev("() => !!document.querySelector('body > .tick-burst')"))
    ok('and the leader stops to wave', ev("() => Attack.waveAt()") > wave0)
    ok(f'the button counts it ({btn()["count"]})', btn()['count'] == '1/3')
    ok(f'its line: merged, to go, next in line ({line()})', T[1] in line(), line())
    pg.screenshot(path=str(SHOTS / 'test102_merged.png'))

    # ---------- the map: a crew of 4, and 2 Copters a task, 12 at most ----------
    plot = ev(f"() => {{ const p = getProject('{gp}'); return p.plot.u + ',' + p.plot.v; }}")
    crew = lambda: ev(f"""() => {{ const s = Traffic._state(), k = '{plot}';
      return {{ visors: s.cdrones.filter(d => d.plot === k && !d.leaving).length, moods: s.cdrones.filter(d => d.plot === k && !d.leaving).map(d => d.mood || ''),
        copters: s.pdrones.filter(d => d.key === 'atk:' + k && !d.leaving).length, colors: [...new Set(s.pdrones.filter(d => d.key === 'atk:' + k).map(d => d.color))] }}; }}""")
    until(pg, lambda: crew()['visors'] == 4 and crew()['copters'] == 6, 8000)
    c = crew()
    ok(f'the crew is 4 Visors (D1) ({c["visors"]})', c['visors'] == 4, c)
    ok(f'and 2 Copters a task under an attack: 3 tasks, 6 Copters ({c["copters"]})', c['copters'] == 6, c)
    pcol = ev(f"() => Celebrate.colorsOf(Celebrate.kindOf(getProject('{gp}')))")
    ok('in the building\'s particle colors', c['colors'] and all(x in pcol for x in c['colors']), (c['colors'], pcol))
    ev(f"""() => {{ const p = getProject('{gp}'), a = p.attacks.find(a => a.id === 'aX');
      for (const k of ['k4', 'k5', 'k6']) a.tasks.push({{ id: 'x' + k, key: k, title: 'More ' + k, branch: 'attack/x-' + k, ra: '' }}); changed(p, {{ touch: false }}); }}""")
    until(pg, lambda: crew()['copters'] == 8, 5000)
    ok(f'6 tasks: 8 Copters, 12 drones with the Visors, no more ({crew()["copters"]})', crew()['copters'] == 8 and crew()['visors'] == 4, crew())
    ev("(d) => window.__subput('s-atk1.json', d)", {'v': 1, 'app': 'nullovation-city', 'kind': 'claude-session', 'session': 's-atk1', 'state': 'done', 'cwd': FOLDER + '\\src',
        'at': ev('() => Date.now()'), 'since': ev('() => Date.now() - 60000'), 'started': ev('() => Date.now() - 60000'), 'reply': 'ok'})
    ev("() => ClaudeWork.pollNow()"); pass_time(pg, 3000)
    c = crew()
    ok(f'between merges, with no thread at work, the crew stays and works until the attack ends (D2) ({c["moods"]})', c['visors'] == 4 and all(m == 'work' for m in c['moods']), c)
    ev(f"""() => {{ const s = Traffic._state(); for (const d of s.cdrones.filter(d => d.plot === '{plot}')) {{ d.mood = 'done'; d.loop = Math.PI * 2; d.w = 2.2; d.ang = 0; d.r = 2; }} }}""")
    pass_time(pg, 1600)
    c = crew()
    ok(f'a crew on its finish loop is called back to work, so no second crew lifts off ({c["moods"]})', c['visors'] == 4 and all(m == 'work' for m in c['moods'])
       and ev(f"() => Traffic._state().cdrones.filter(d => d.plot === '{plot}').length") == 4, c)

    # ---------- a Copter comes and goes by the Attack button, over it and out over the map (B4, B5) ----------
    cop = lambda: ev("""() => { const w = Walkers._test.live().find(w => w.key === 'atk-copter'); if (!w) return null;
      const c = document.querySelector('canvas.walker.sky'), b = document.querySelector('#btnAttack').getBoundingClientRect(), m = document.querySelector('#menu').getBoundingClientRect();
      return { phase: w.phase, x: w.box[0] + w.at[0], y: w.box[1] + w.at[1], b: [b.left, b.top, b.right, b.bottom], menu: m.right, fixed: c && getComputedStyle(c).position === 'fixed',
        over: c ? c.getBoundingClientRect().right > m.right : false }; }""")
    c0 = cop()
    ok('a Copter walker while the attack runs, on a canvas over the side bar and out over the map', c0 and c0['fixed'] and c0['over'], c0)
    seen = {'overButton': False, 'stay': None}
    def track():
        s = cop()
        if not s: return False
        if s['phase'] == 'in' and s['b'][0] <= s['x'] <= s['b'][2] and s['y'] < s['b'][1]: seen['overButton'] = True
        if s['phase'] == 'stay': seen['stay'] = s; return True
        return False
    until(pg, track, 30000)
    ok('it flies over the button itself (his note: "it can move over the button itself")', seen['overButton'], cop())
    st = seen['stay']
    ok('and settles beside it, on the floor of its row', st and st['x'] > st['b'][2] and abs(st['y'] - st['b'][3]) <= 3, st)

    # ---------- finishing, then the end ----------
    all_merged = {k: 'merged' for k in keys}
    vers = {k: {'version': '1.0.%d' % (i + 1), 'mergedAt': started + 60000 * (i + 1)} for i, k in enumerate(keys)}
    for x in ['k4', 'k5', 'k6']: all_merged[x] = 'merged'; vers[x] = {'version': '1.0.9', 'mergedAt': started + 600000}
    watch([view(all_merged, state='finishing', merge={'thread': 'mcp:merge', 'state': 'idle'}, extra=vers)])
    ok(f'finishing ({line()})', 'finishing' in btn()['title'], line())
    ev("() => Attack.close(false)"); pg.wait_for_timeout(200)
    watch([view(all_merged, state='finished', merge={'thread': 'mcp:merge', 'state': 'idle'}, extra=vers, ended=started + 3600000, pushed=True)])
    b4 = btn()
    ok('once it ends: a mint tick in the bolt\'s place, the count kept, until the panel is opened (B2)', b4['ended'] and not b4['on'] and b4['icon'] == 'tick' and b4['count'] == '6/6', b4)
    until(pg, f"() => Traffic._state().parties.has('{plot}')", 10000)      # it waits for the rocket to write its version (test173 has the rest)
    pt = ev(f"() => {{ const s = Traffic._state(), k = '{plot}'; return {{ party: s.parties.has(k), atk: s.pdrones.filter(d => d.key === 'atk:' + k && !d.leaving).length, joined: s.pdrones.filter(d => d.key === k && !d.leaving).length }}; }}")
    ok(f'its street party starts round the building (L3, party), the attack\'s 8 Copters staying for it in place of the party\'s own (M1) ({pt})', pt['party'] and pt['atk'] == 0 and pt['joined'] == 8, pt)
    pxp = ev("() => Proxima._test.state().parties.filter(x => x.key === 'attack:aX')")
    ok('the reports\' holder says it in News', len(pxp) == 1, pxp)
    pg.screenshot(path=str(SHOTS / 'test102_ended.png'))
    ok('the crew flies home once the party is over', until(pg, lambda: crew()['visors'] == 0, 50000), crew())
    ok('the Copter by the button goes', until(pg, lambda: cop() is None, 15000), cop())
    ev("() => Attack.open()"); pg.wait_for_timeout(300)
    ok('opening the panel takes the tick away, and it stays away', not btn()['ended'] and btn()['icon'] == 'attack' and ev("() => JSON.parse(localStorage.getItem('nullovation-city:attackSeen')).ids") == ['aX'], btn())
    ok('once it is over, it stays, to ask about what was merged', talk() == {'off': False, 'icon': True}, talk())
    ev(f"() => Celebrate.attackParty(getProject('{gp}'), {{ id: 'aNone', tasks: [{{ id: 'z', key: 'z' }}] }})")
    ok('an attack that merged nothing throws no party', not ev("() => Proxima._test.state().parties.some(x => x.key === 'attack:aNone')"))

    # ---------- Still holds the button ----------
    ev(f"""() => {{ const p = getProject('{gp}'); p.attacks.push({{ id: 'aS', at: Date.now(), folder: {json.dumps(FOLDER)}, tasks: [{{ id: 'xs', key: 's1', title: 'Still', branch: 'attack/s', ra: '' }}] }}); changed(p, {{ touch: false }}); Motion.set('still'); Attack.refresh(); }}""")
    pg.wait_for_timeout(300)
    bs = btn()
    ok('on Still the stripes and the bolt hold still', bs['on'] and bs['anim'] == 'none' and bs['bolt'] == 'none', bs)
    ev(f"() => {{ Motion.set('full'); const p = getProject('{gp}'); p.attacks = p.attacks.filter(a => a.id !== 'aS'); changed(p, {{ touch: false }}); Attack.refresh(); }}")

    # the Copter's first visit falling due as the attack goes: no color to take, so it waits and draws nothing
    lone = ev("""() => { const c = Walkers._test.skyCopter(() => null); c.geo = { w: 300, bx0: 24, bx1: 120, top: 64, floor: 90 };
      for (let i = 0; i < 200; i++) c.step(0.1); return c.phase(); }""")
    ok('a Copter with no attack to take its color from waits', lone == 'wait', lone)
    took = ev("""() => { const c = Walkers._test.skyCopter(() => '#F29A74'); c.geo = { w: 300, bx0: 24, bx1: 120, top: 64, floor: 90 };
      for (let i = 0; i < 90; i++) c.step(0.1); return c.phase(); }""")
    ok('and one with a color flies in', took in ('in', 'stay'), took)

    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
