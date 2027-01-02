"""Pass 186: every attack is in waves, and Analyze for what is added to one that runs (his task "Make the attacks always
waves" in Nullovation City Hall, Attack System: "I want unified UX, the attack is waves. so I could add to the next wave
whenever I want. its weird to have 2 UX and maintain 2 flows of work. but what I also want is the ability to just pick
bunch of tasks. and go attack. nothing should stop me. but they will be in wave one so I could add the next waves. Also I
would love to be able to analyze "adding tasks" for that analysis though, the block will not block the entire screen, it
will use the one with blue scanning of tasks in the mock"). Tasks picked with no wave start as wave 1, which takes a wave
after it while it runs; an attack kept from before is read as one wave. In Add more of its tasks, Analyze has Claude read
the tasks added with what the attack builds: only their rows are locked, blue, two whole drones running a beam over them,
and the rest of the panel stays his. What Claude sends goes into the waves to come, by what each waits for; in an attack that
starts its waves by itself it waits for one press, until its waves no longer do (his task "Put the sorted tasks in when
Auto start waves is turned off"): turned off here or in another tab, T3 not taking the tick, or the next wave waiting for
him. Then Cancel, T3 refusing, Claude asking, Still, the old art style and an attack that ended meanwhile; a narrow
window, where the line wraps; and between two waves, where the added tasks are ticked for Analyze alone (his task "Let
tasks be picked for Analyze between two waves"). Played with the Claude folder held in memory and the watcher's file
written by hand; the building's own analysis and its lock are test113's and test134's, the waves test136's."""
import json, sys
from playwright.sync_api import sync_playwright
from testkit import fast_clock, pass_time, FILE, SHOTS, TEST_CITY, close_settings, open_settings, until, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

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

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1); fast_clock(ctx)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t186')) { sessionStorage.setItem('nc-t186', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T1, T2, T3t, T4, T5 = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app'
    ids = ev(f"() => Object.fromEntries(getProject('{gp}').todos.map(t => [t.text, t.id]))")
    name = {v: k for k, v in ids.items()}
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    clear = lambda pat: ev("(p) => { for (const k of [...window.__sub.keys()]) if (new RegExp(p).test(k)) window.__sub.delete(k); }", pat)
    toast = lambda: ev("() => { const t = document.querySelector('#toast'); return t.classList.contains('show') ? t.textContent.replace(/\\s+/g, ' ') : ''; }")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    focus = lambda: ev("() => document.activeElement.dataset.key || document.activeElement.id")
    plan = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').attackPlan || null))") or {}
    rec = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').attacks.slice(-1)[0]))")
    lock = lambda: ev(f"() => {{ const l = Attack._test.lock(getProject('{gp}')); return l && {{ n: l.n, asks: l.asks, thread: l.thread || '', ids: l.ids, at: l.at }}; }}")
    scan = lambda: ev("() => Scanning._test.state()") or {}
    canvas = lambda: ev("() => Scanning._test.canvas()")
    picked = lambda: ev("() => Attack._test.picked()")
    blue = lambda: [name[i] for i in ev("() => [...document.querySelectorAll('.atk-task.scan')].map(r => r.dataset.id)")]
    shot = lambda n: pg.screenshot(path=str(SHOTS / ('test186_' + n + '.png')))
    now = lambda: ev("() => Date.now()")
    ON = {'going': 1, 'letting': 1, 'using': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'stopping': 1, 'chats': 1, 'waving': 1, 'looking': 1, 'organizes': 1, 'env': 'env-1'}
    seen = {'threads': [], 'attacks': []}
    def watch(threads=None, attacks=None, **kw):
        if threads is not None: seen['threads'] = list(threads)
        if attacks is not None: seen['attacks'] = list(attacks)
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now(), 'running': True, 't3': '0.1.17', 'threads': seen['threads'], 'attacking': 1,
            'attacks': seen['attacks'], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **{**ON, **kw}})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(150)
    th = lambda i, status, **kw: {'id': i, 'env': 'env-1', 'title': 'Attack analysis: Garden planner', 'status': status, 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': now(), 'created': 0, 'background': 0, 'pending': 0, **kw}
    def answers(kind, s, **extra):
        ev("([k, id, d]) => { window.__sub.delete('t3/' + k + '-' + id + '.json'); window.__subput('t3/' + id + '.done.json', { app: 'nullovation-city', kind: 't3-sent', version: 1, id, ...d }); }", [kind, s['id'], extra])
        until(pg, lambda: not files('^t3/' + s['id']), 4000); pg.wait_for_timeout(120)
    n_in = [0]
    def inbox(changes, **kw):
        n_in[0] += 1
        ev("([n, d]) => window.__subput('inbox/' + n + '.json', d)", [f'2027-01-01-15{n_in[0]:02d}-garden', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'What goes together', 'changes': changes, **kw}])
        ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(150)
    asks = lambda: [f for f in files(r'^t3/attack-') if f.get('kind') == 't3-attack']
    def run(ask, states, **kw):                                # what the watcher says of a wave's run
        return {'id': ask['attack'], 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': rec()['at'], 'state': 'running', 'env': 'env-1', 'line': [], 'on': {}, 'merge': {}, 'finish': {}, 'reviewer': {},
                'tasks': [{'key': t['key'], 'title': t['title'], 'branch': t['branch'], 'kind': 'build', 'thread': 'mcp:w-' + t['key'], 'state': states} for t in ask['tasks']], **kw}
    rn = lambda: ev("() => [...document.querySelectorAll('.atk-rwave')].map(s => ({ n: s.querySelector('.atk-g-n').textContent, name: s.querySelector('.atk-ms-name').textContent, at: [...s.classList].find(c => /^s-/.test(c)).slice(2), rows: [...s.querySelectorAll('.atk-row-title')].map(e => e.textContent).filter(t => ids[t]), why: (s.querySelector('.atk-needs') || {}).textContent || '' }))".replace('ids[t]', json.dumps(list(ids)) + '.includes(t)'))
    later = lambda: [[name[t['id']] for t in w.get('tasks', [])] for w in rec()['waves'] if not w.get('at')]
    strip = lambda: ev("() => { const s = document.querySelector('.atk-strip'); return s && getComputedStyle(s).display !== 'none' ? [...s.querySelectorAll('.atk-strip-box')].filter(b => getComputedStyle(b).display !== 'none').map(b => b.textContent) : null; }")
    def lift(t):
        r = ev(f"""() => {{ const e = document.querySelector('[data-id="{ids[t]}"].atk-task, [data-id="{ids[t]}"].atk-later'); e.scrollIntoView({{ block: 'center' }}); const b = e.getBoundingClientRect(); return [b.x + 6, b.y + b.height / 2]; }}""")
        pg.mouse.move(*r); pg.mouse.down(); pg.mouse.move(r[0] + 9, r[1] + 5, steps=3); pg.wait_for_timeout(120)
    def drop(sel, nth=0):
        r = ev("([s, n]) => { const b = document.querySelectorAll(s)[n].getBoundingClientRect(); return [b.x + b.width / 2, b.y + Math.min(b.height / 2, 60)]; }", [sel, nth])
        pg.mouse.move(*r, steps=6); pg.wait_for_timeout(80); pg.mouse.up(); pg.wait_for_timeout(200)
    def fits(name):
        """At 420 and 360 px: how far the panel would scroll sideways, what of the row beside Add more is past its edge, and whether the row wrapped."""
        size, got = pg.viewport_size, []
        for w in (420, 360):
            pg.set_viewport_size({'width': w, 'height': 900}); pg.wait_for_timeout(80)
            got.append(ev("""() => { const v = document.querySelector('#attackView'), row = document.querySelector('[data-key="more-read"]').closest('.atk-h-row'); row.scrollIntoView({ block: 'center' });
              const b = row.querySelector('.atk-add-btn').getBoundingClientRect(), edge = row.getBoundingClientRect().right;
              return { over: v.scrollWidth - v.clientWidth, past: [...row.querySelectorAll('*')].filter(e => e.getBoundingClientRect().right > edge + 1).length, under: row.lastElementChild.getBoundingClientRect().top >= b.bottom }; }"""))
            if w == 420 and name: pg.wait_for_timeout(400); shot(name)
        pg.set_viewport_size(size); pg.wait_for_timeout(80)
        return got
    ROW = {'over': 0, 'past': 0, 'under': True}
    def press():
        """Analyze pressed in Add more of its tasks, past the moment a second press of a double click is let go; the send it wrote."""
        clear('^t3/send-'); pass_time(pg, 650); pg.click('[data-key="more-read"]')
        until(pg, lambda: len(files('^t3/send-')) == 1, 3000)
        return (files('^t3/send-') or [{}])[0]

    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); for (const q of [p, T3.ownPick(p, 'attack'), T3.ownPick(p, 'analyze')]) {{ T3.keepAgent(q, 'claude-sonnet-5-6'); T3.keepEffort(q, 'high'); }} persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    watch()

    # ---------- a bunch of tasks, and go: they are wave one ----------
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T2]}']); }}"); pg.wait_for_timeout(250)
    ok('tasks ticked with no wave made are one set, and nothing stands in the way', [[t['title'] for t in s] for s in ev("() => Attack._test.sets()")] == [[T1, T2]] and ev("() => document.querySelector('#atkGo').getAttribute('aria-disabled')") != 'true' and 'waves' not in plan(), (ev("() => Attack._test.sets()"), text('#atkWhy')))
    quiet(); pg.click('#atkGo'); pg.wait_for_timeout(400)
    a = asks()[0]; r = rec()
    ok('the attack starts with them, all at once', [t['title'] for t in a['tasks']] == [T1, T2] and 'then' not in a, a.get('tasks'))
    ok('kept as an attack of one wave, whose run is the attack\'s own, every task in it ("the attack is waves")', [(w['id'], bool(w.get('at'))) for w in r['waves']] == [(r['id'], True)] and all(t['w'] == r['id'] for t in r['tasks']) and 'auto' not in r, r)
    answers('attack', a, ok=True, attack=a['attack'], env='env-1', base='main', tasks=[{'key': t['key'], 'ok': True, 'thread': 'mcp:w-' + t['key'], 'branch': t['branch']} for t in a['tasks']])
    w1 = lambda s, **kw: run(a, s, **kw)
    watch(attacks=[w1('working')])
    ok('the panel shows it as its one wave, at work', [(w['n'], w['at'], sorted(w['rows'])) for w in rn()] == [('1', 'work', sorted([T1, T2]))], rn())
    back = ev(f"() => sanitizeProjects([JSON.parse(JSON.stringify(getProject('{gp}')))])[0].p.attacks.slice(-1)[0]")
    ok('it is read back as it was kept', back == rec(), back)
    old = ev(f"""() => {{ const q = JSON.parse(JSON.stringify(getProject('{gp}'))), a = q.attacks.slice(-1)[0], bare = x => {{ const y = JSON.parse(JSON.stringify(x)); delete y.waves; for (const t of y.tasks) delete t.w; return y; }};
      q.attacks = [{{ ...bare(a), id: 'a-done', end: a.at + 5 }}, {{ ...bare(a), id: 'a-one', one: 'normal', branch: 'attack/one' }}, bare(a)];
      return sanitizeProjects([q])[0].p.attacks.map(x => [x.id, (x.waves || []).map(w => w.id), x.tasks.map(t => t.w || '')]); }}""")
    ok('an attack kept from before is read as one wave while it runs; one that is over, and a leader\'s own on its branch, stay as they were',
       old == [['a-done', [], ['', '']], ['a-one', [], ['', '']], [r['id'], [r['id']], [r['id'], r['id']]]], old)
    pg.click('[data-key="add"]'); pg.wait_for_timeout(120); n = len(asks())
    lift(T3t); got = strip(); drop('.atk-strip-box.new')
    ok('while it runs a task of the building is dragged to New wave: the wave after it ("so I could add the next waves")', [b[:1] for b in got] == ['1', '+'] and later() == [[T3t]] and [(w['n'], w['at']) for w in rn()] == [('1', 'work'), ('2', 'later')] and len(asks()) == n, (got, later(), rn()))
    pass_time(pg, 400); shot('wave_one')

    # ---------- Analyze, in Add more of its tasks ----------
    rest = lambda: texts('.atk-add .atk-task-text')
    ok('its other tasks stand there with Analyze beside the button, which says what it would read', rest() == [T4, T5] and ev("() => { const b = document.querySelector('[data-key=\"more-read\"]'); return b.getAttribute('aria-disabled') === 'false' && !!b.title; }"), rest())
    told = ev("() => Attack._test.toldMore()")
    ok('Claude is told what the attack holds, wave by wave, and which tasks are added, each by its id', all(ids[t] in told for t in (T1, T2, T3t, T4, T5)) and told.index(ids[T1]) < told.index(ids[T3t]) < told.index(ids[T4]) and told.startswith('# Attack analysis: Garden planner'), told[:400])
    pg.click(f'.atk-add [data-id="{ids[T4]}"] .cb'); pg.wait_for_timeout(100)
    told = ev("() => Attack._test.toldMore()")
    ok('with some ticked it reads only those', told.count(ids[T5]) == 0 and picked() == [ids[T4]], picked())
    s = press(); first = lock()
    ok('a press sends that to T3, in the building\'s folder, for that task alone', s.get('message') == told and s.get('folder') == FOLDER and s.get('project') == 'Garden planner', {k: s.get(k) for k in ('project', 'folder', 'title')})
    ok('only the row Claude reads is locked: blue, with nothing to tick or drag, at once', blue() == [T4] and first and first['ids'] == [ids[T4]] and not has('.atk-task.scan .cb') and not has('.atk-task.scan[draggable="true"]') and not has('.anz-board'), (blue(), first))
    ok('the rest of the panel stays his: the other task can be ticked and dragged, the waves changed, the attack stopped', ev(f"""() => {{ const v = document.querySelector('#attackView'), free = e => !!e && !e.closest('[inert]') && !e.disabled;
      return free(v.querySelector('.atk-add [data-id="{ids[T5]}"] .cb')) && free(v.querySelector('[data-key="stop"]')) && free(v.querySelector('[data-key="add"]')) && !!v.querySelector('.atk-later[draggable="true"]') && !v.querySelector('.atk-foot[inert]'); }}"""))
    ok('Cancel stands where Analyze was, with the time it has taken, the focus kept', text('[data-key="more-read"]') and ev("() => document.querySelector('[data-key=\"more-read\"]').classList.contains('atk-cancel')") and has('.atk-more-lock .atk-lock-time') and focus() == 'more-read', focus())
    ok('what it reads is not ticked meanwhile', picked() == [], picked())
    answers('send', s, ok=True, thread='mcp:more-1', env='env-1', effort='high')
    watch(threads=[th('mcp:more-1', 'running')])
    q = plan().get('asked', {})
    ok('T3 has it: the reading is kept with the attack it is for', q.get('thread') == 'mcp:more-1' and q.get('tasks') == [ids[T4]] and q.get('add') == r['id'] and lock()['at'] == first['at'], q)

    f = fits('narrow')
    ok('in a narrow window the line wraps under its button, whole, and the panel does not scroll sideways', f == [ROW, ROW], f)

    # ---------- the scan ----------
    ok('two of Claude\'s drones hold a beam over the row, on a canvas that takes no clicks', until(pg, lambda: canvas() and scan().get('lit') and scan().get('open') == 1, 8000) and len(scan()['drones']) == 2 and ev("() => getComputedStyle(document.querySelector('.scn-cv')).pointerEvents") == 'none', scan())
    box = ev(f"""() => {{ const b = document.querySelector('.atk-task.scan').getBoundingClientRect(); return [b.left, b.right, b.top, b.bottom]; }}""")
    x = scan()
    ok('it is open round the task it reads, a drone at each side of it', x['on'] == ids[T4] and box[2] <= x['y'] <= box[3] and x['drones'][0]['x'] < box[0] + 4 and x['drones'][1]['x'] > box[1] - 4, (x, box))
    sides = lambda: ev("""() => { const v = document.querySelector('#attackView').getBoundingClientRect(), r = document.querySelector('.atk-task.scan').getBoundingClientRect(), s = Scanning._test.state();
      const im = Analyzing.visor({ lean: 0, hover: true, ph: 0 }, 0, false), at = s.drones.map(d => [d.x - im.at.x * 2, d.x + (im.width - im.at.x) * 2]);
      return { lit: s.lit && s.open === 1, whole: at[0][0] >= v.left && at[1][1] <= v.right, beside: at[0][1] <= r.left + 4 && at[1][0] >= r.right - 4, at, panel: [v.left, v.right], row: [r.left, r.right] }; }""")
    ok('both drones are whole, inside the panel, and beside the row rather than on its words', sides()['whole'] and sides()['beside'], sides())
    pass_time(pg, 500); shot('scan')
    pg.set_viewport_size({'width': 820, 'height': 900}); ev("() => document.querySelector('.atk-task.scan').scrollIntoView({ block: 'center' })"); pass_time(pg, 1500)
    ok('in a narrow window too', until(pg, lambda: sides()['lit'] and sides()['whole'] and sides()['beside'], 6000), sides())
    shot('scan_narrow'); pg.set_viewport_size({'width': 1440, 'height': 1000}); pass_time(pg, 1500)
    until(pg, lambda: sides()['lit'] and sides()['whole'], 6000)
    lit = ev("() => { const c = document.querySelector('.scn-cv'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i]) n++; return n; }")
    ok('and something is drawn', lit > 200, lit)
    watch(threads=[th('mcp:more-1', 'waiting', pending=1)])
    ok('Claude asking something, its line says so with one way to answer, and the drones wait', has('.atk-more-lock.asks [data-key="answer"]') and until(pg, lambda: scan().get('ask') is True and scan().get('open') == 0, 3000), scan())
    f = fits('narrow_asks')
    ok('with the button that answers it in the line too', f == [ROW, ROW], f)
    watch(threads=[th('mcp:more-1', 'running')])
    ok('answered, they read on', until(pg, lambda: scan().get('ask') is False and scan().get('open') == 1, 6000), scan())
    ev("() => Attack.close()"); pass_time(pg, 300)
    ok('closing the panel cancels nothing, and nothing is drawn meanwhile', lock()['thread'] == 'mcp:more-1' and not canvas() and not files('^t3/organize-'), lock())
    ev(f"() => Attack.open(getProject('{gp}'))"); pg.wait_for_timeout(200)
    ok('opened again it goes on, Add more showing by itself or one press away', lock() and (blue() == [T4] or has('.atk-add-btn.reads')), blue())
    if not blue(): pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    ok('with its row blue and the beam over it', blue() == [T4] and until(pg, lambda: canvas() and scan().get('lit'), 8000), scan())
    ev("() => Motion.set('still')"); pass_time(pg, 400)
    ok('on Still the row is blue and nothing moves', not canvas() and blue() == [T4] and has('.atk-more-lock'), canvas())
    shot('still')
    ev("() => { Motion.set('full'); ArtStyle.setStyle('old'); }"); pass_time(pg, 400)
    ok('in the old art style too', not canvas() and blue() == [T4], canvas())
    ev("() => ArtStyle.setStyle('new')"); pass_time(pg, 400)
    ok('and back in the new one the drones come again', until(pg, lambda: canvas() and scan().get('lit'), 8000), scan())

    # ---------- Cancel, and T3 refusing ----------
    clear('^t3/organize-'); pass_time(pg, 700); pg.click('[data-key="more-read"]'); pg.wait_for_timeout(200)
    o = files('^t3/organize-')
    ok('Cancel: the row is as it was, ticked again, and Analyze is back with the focus', lock() is None and blue() == [] and picked() == [ids[T4]] and 'asked' not in plan() and focus() == 'more-read' and not ev("() => document.querySelector('[data-key=\"more-read\"]').classList.contains('atk-cancel')"), (lock(), picked(), focus()))
    f = fits('')
    ok('Analyze and the model it runs on wrap there the same way', f == [ROW, ROW], f)
    ok('the watcher is asked to stop Claude there and settle the thread', len(o) == 1 and o[0].get('stop') == ['mcp:more-1'] and o[0].get('settle') == ['mcp:more-1'], o)
    ok('the beam goes out and the drones fly off', until(pg, lambda: not canvas() and not scan(), 4000), scan())
    watch(threads=[])
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'Too late', 'tasks': [{'task': T4, 'taskId': ids[T4]}]}]}], thread='mcp:more-1')
    ok('what that reading sends after it is not taken', later() == [[T3t]] and 'waves' not in plan() and 'adds' not in plan(), (later(), plan()))
    quiet(); s = press(); answers('send', s, ok=False, error='T3 is not running.')
    ok('T3 refusing it, the row is his again with its tick, and it is said', lock() is None and blue() == [] and picked() == [ids[T4]] and toast() != '', (lock(), picked(), toast()))

    # ---------- its turn over with no waves ("the rows are free again but the ticks are gone, so you tick them all again to retry") ----------
    boxes = lambda: [name[i] for i in ev("() => [...document.querySelectorAll('.atk-add .atk-task')].filter(r => r.querySelector('.cb') && r.querySelector('.cb').checked).map(r => r.dataset.id)")]
    def reads(thread, *tick):
        """These ticked and no others, and Claude at it in this conversation."""
        quiet()
        for t in (T4, T5):
            if (t in boxes()) != (t in tick): pg.click(f'.atk-add [data-id="{ids[t]}"] .cb'); pg.wait_for_timeout(60)
        s = press(); answers('send', s, ok=True, thread=thread, env='env-1', effort='high'); watch(threads=[th(thread, 'running')])
    reads('mcp:stop-1', T4, T5)
    ok('(both ticked, and read: nothing is ticked while Claude reads)', blue() == [T4, T5] and picked() == [], (blue(), picked()))
    watch(threads=[th('mcp:stop-1', 'idle')])
    ok('its turn over, the waves get a moment to come: the rows are locked still', blue() == [T4, T5] and picked() == [], (blue(), picked()))
    ok('none came: the rows are free, each ticked as it was, and it says it stopped', until(pg, lambda: blue() == [], 9000) and boxes() == [T4, T5] and lock() is None and has('.atk-read.asks'), (boxes(), picked()))
    told = ev("() => Attack._test.toldMore()"); shot('stopped')
    ok('so one press reads the same tasks again', all(ids[t] in told for t in (T4, T5)) and ev("() => document.querySelector('[data-key=\"more-read\"]').getAttribute('aria-disabled')") == 'false', told[:300])
    pg.click(f'.atk-add [data-id="{ids[T5]}"] .cb'); watch(threads=[th('mcp:stop-1', 'idle')])
    ok('they come back once: one taken out after it stays out', boxes() == [T4], boxes())
    watch(threads=[th('mcp:stop-1', 'running')])
    ok('told to go on in T3, it reads again: its rows are locked, and none is ticked under the lock', blue() == [T4, T5] and picked() == [], (blue(), picked()))
    watch(threads=[th('mcp:stop-1', 'idle', updated=now() - 120000)])
    ok('and over again, they are as he left them', until(pg, lambda: blue() == [], 9000) and boxes() == [T4], boxes())
    reads('mcp:stop-2', T5); pg.click('[data-key="add"]'); pg.wait_for_timeout(100)
    watch(threads=[th('mcp:stop-2', 'idle', updated=now() - 120000)]); pg.click('[data-key="add"]'); pg.wait_for_timeout(100)
    ok('Add more folded meanwhile: opened again, the tick is there', boxes() == [T5] and blue() == [], boxes())
    reads('mcp:stop-3', T4); ev("() => Attack.close()")
    watch(threads=[th('mcp:stop-3', 'idle', updated=now() - 120000)]); ev(f"() => Attack.open(getProject('{gp}'))"); pg.wait_for_timeout(150)
    if not has('.atk-add'): pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    ok('the panel closed meanwhile, the same', boxes() == [T4] and blue() == [], boxes())
    ev("() => Attack._test.show('new')"); watch(threads=[th('mcp:stop-3', 'idle', updated=now() - 120000)])
    had = later()
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'After all', 'tasks': [{'task': T4, 'taskId': ids[T4]}]}]}], thread='mcp:stop-3')
    ev(f"() => Attack.open(getProject('{gp}'))"); pg.wait_for_timeout(150)
    ok('waves that come after all, looked away from: the task is in the wave to come and ticked no more, so no press starts it', later() == [[T3t, T4]] and picked() == [], (later(), picked()))
    ev(f"""() => {{ const p = getProject('{gp}'), w = p.attacks.slice(-1)[0].waves[1]; w.tasks = w.tasks.filter(t => t.id !== '{ids[T4]}'); delete p.attackPlan; changed(p, {{ touch: false }}); Attack.refresh(); }}""")
    if not has('.atk-add'): pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    pg.click(f'.atk-add [data-id="{ids[T4]}"] .cb'); watch(threads=[]); clear('^t3/organize-'); pg.wait_for_timeout(100)

    # ---------- the answer, in an attack whose waves wait for him ----------
    quiet(); s = press(); answers('send', s, ok=True, thread='mcp:more-2', env='env-1', effort='high')
    watch(threads=[th('mcp:more-2', 'running')])
    until(pg, lambda: canvas() and scan().get('lit'), 8000)
    n = len(asks())
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'Reminders', 'tasks': [{'task': T4, 'taskId': ids[T4], 'after': [ids[T1]], 'why': 'it waters the beds', 'model': 'claude-opus-5-6', 'effort': 'high'}, {'task': T5, 'taskId': ids[T5]}, {'task': T1, 'taskId': ids[T1]}]}]}], thread='mcp:more-2')
    ok('what Claude sends puts the task in the wave to come, never in the one at work, and only the task it was asked about', later() == [[T3t, T4]] and [sorted(w['rows']) for w in rn()] == [sorted([T1, T2]), [T3t, T4]] and rest() == [T5], (later(), rn(), rest()))
    ok('nothing is started by it, and nothing is asked of T3', len(asks()) == n and lock() is None and 'asked' not in plan() and 'adds' not in plan() and blue() == [], (len(asks()), plan()))
    ok('the building keeps what it waits for and the model Claude named, as for any wave', [[x['id'] for x in w['tasks']] for w in plan().get('waves', [])] == [[ids[T4]]] and plan()['waves'][0]['tasks'][0].get('after') == [ids[T1]] and plan().get('agents', {}).get(ids[T4], {}).get('model') == 'claude-opus-5-6', plan())
    ok('its conversation is settled', any(o.get('settle') == ['mcp:more-2'] for o in files('^t3/organize-')), files('^t3/organize-'))
    ok('the beam runs down the panel once more, then the drones are gone', until(pg, lambda: not canvas() and not scan(), 6000), scan())
    pass_time(pg, 300); shot('sorted')

    # ---------- an attack that starts its waves by itself: the answer waits for one press ----------
    pg.click('[data-key="r-auto"]'); pg.wait_for_timeout(350); c = asks()[-1]
    ok('(Auto start waves ticked: the watcher is given the wave to come)', c.get('do') == 'waves' and [[t['title'] for t in g['tasks']] for g in c['then']] == [[T3t, T4]], c)
    answers('attack', c, ok=True, attack=a['attack'], then=[g['attack'] for g in c['then']])
    watch(attacks=[w1('working', then=[g['attack'] for g in c['then']])])
    if not has('.atk-add'): pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    s = press(); answers('send', s, ok=True, thread='mcp:more-3', env='env-1', effort='high')
    watch(threads=[th('mcp:more-3', 'running')])
    ok('the last of its tasks is read, nothing ticked', ids[T5] in s.get('message', '') and blue() == [T5] and lock()['ids'] == [ids[T5]], (lock(), blue()))
    n = len(asks())
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'Out the door', 'tasks': [{'task': T5, 'taskId': ids[T5], 'after': [ids[T4]], 'why': 'it ships them'}]}]}], thread='mcp:more-3')
    ok('Claude\'s answer is held: the attack is as it was, the watcher told nothing, and one button adds it', later() == [[T3t, T4]] and len(asks()) == n and plan().get('adds', {}).get('tasks') == [ids[T5]] and has('[data-key="adds-go"]') and rest() == [T5] and blue() == [] and lock() is None, (later(), plan().get('adds')))
    pass_time(pg, 300); shot('held')
    ev("() => persistNow()")
    kept = ev(f"() => sanitizeProjects([JSON.parse(JSON.stringify(getProject('{gp}')))])[0].p.attackPlan.adds")
    ok('kept with the building, it waits through a reload', kept == plan()['adds'], kept)

    # ---------- its waves no longer start by themselves: nothing waits for a press, and nothing starts ----------
    take = lambda: ev(f"() => {{ const q = getProject('{gp}'); return JSON.parse(JSON.stringify({{ attacks: q.attacks, attackPlan: q.attackPlan, todos: q.todos }})); }}")
    def put(d):                                                # the building as it was then, the watcher's word with it
        ev(f"(d) => {{ const q = getProject('{gp}'); Object.assign(q, JSON.parse(JSON.stringify(d))); changed(q, {{ touch: false }}); Attack.refresh(true); }}", d)
    on_it = [g['attack'] for g in c['then']]
    sorted_in = lambda: later() == [[T3t, T4], [T5]] and [w['name'] for w in rn()][2:] == ['Out the door'] and has(f'.atk-later[data-id="{ids[T5]}"] .atk-wait') and 'adds' not in plan() and not has('[data-key="adds-go"]')
    held = take()
    watch(attacks=[w1('working', then=on_it)])
    ok('while they start by themselves the watcher\'s next word changes nothing: it still waits', later() == [[T3t, T4]] and has('[data-key="adds-go"]') and len(asks()) == n, later())
    clear('^t3/tune-'); pg.click('[data-key="r-auto"]'); pg.wait_for_timeout(350)
    ok('Auto start waves turned off: what Claude sorted goes in the waves to come by itself, and nothing says it waits', 'auto' not in rec() and sorted_in(), (rec().get('auto'), later(), plan().get('adds')))
    ok('the watcher is only told to let the waves be, and the focus stays on the tick', len(asks()) == n and [t.get('do') for t in files('^t3/tune-')] == ['alone'] and focus() == 'r-auto', (len(asks()) - n, files('^t3/tune-'), focus()))
    pass_time(pg, 300); shot('let_be')
    put(held); pass_time(pg, 21000)
    ok('(held again)', later() == [[T3t, T4]] and has('[data-key="adds-go"]') and rec()['auto'] is True, later())
    watch(attacks=[w1('working')])
    ok('turned off in another tab: the same, once the watcher says so', 'auto' not in rec() and sorted_in() and len(asks()) == n, (rec().get('auto'), later()))
    put(held); watch(attacks=[w1('working', then=on_it)])
    if not has('.atk-add'): pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    pg.click(f'.atk-add [data-id="{ids[T5]}"] .cb'); on = picked(); ev("() => Attack._test.show('new')"); watch(attacks=[w1('working')])
    ev(f"() => Attack.open(getProject('{gp}'))"); pg.wait_for_timeout(150)
    ok('one ticked while it waited, and looked away from: in the wave to come and ticked no more, so no press starts it', on == [ids[T5]] and sorted_in() and picked() == [], (on, later(), picked()))
    if not has('.atk-add'): pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    late = json.loads(json.dumps(held)); adds, waves = late['attackPlan'].pop('adds'), late['attackPlan']['waves']; late['attacks'][-1].pop('auto'); put(late)
    pg.click('[data-key="r-auto"]'); pg.wait_for_timeout(350); c = asks()[-1]
    ev(f"(x) => {{ getProject('{gp}').attackPlan.adds = x; Attack.refresh(true); }}", adds)
    ok('(ticked again, and the answer comes before T3 has)', c.get('do') == 'waves' and rec()['auto'] is True and has('[data-key="adds-go"]') and later() == [[T3t, T4]], (c.get('do'), later()))
    answers('attack', c, ok=False, error='T3 is not running.')
    ok('T3 not taking the tick, it is off again and the answer goes in', 'auto' not in rec() and sorted_in(), (rec().get('auto'), later()))
    put(held); watch(attacks=[w1('working', then=on_it)]); n = len(asks())
    watch(attacks=[w1('merged', state='finished', ended=now(), then=on_it, held='its folder is not ready')])
    ok('the next wave waiting for him in spite of the tick, the answer is in the waves it stands with, and nothing started', [w['at'] for w in rn()] == ['done', 'ready', 'later'] and sorted_in() and rec()['auto'] is True and len(asks()) == n, (rn(), later()))
    put(held); watch(attacks=[w1('working', then=on_it)]); quiet(); n = len(asks())
    ok('(held once more)', later() == [[T3t, T4]] and has('[data-key="adds-go"]'), later())
    pg.click('[data-key="adds-go"]'); pg.wait_for_timeout(350); c = asks()[-1]
    ok('his press adds it: after the wave with the task it waits for, in a wave of its own by the name Claude gave, its row saying what it waits for', later() == [[T3t, T4], [T5]] and [w['name'] for w in rn()][2:] == ['Out the door'] and has(f'.atk-later[data-id="{ids[T5]}"] .atk-wait') and 'adds' not in plan(), (later(), rn()))
    ok('and the watcher is told then, by his click', len(asks()) == n + 1 and c.get('do') == 'waves' and [[t['title'] for t in g['tasks']] for g in c['then']] == [[T3t, T4], [T5]] and c['then'][1]['tasks'][0].get('after') == [ids[T4]], c)
    ok('every task of the building is in the attack now, and Analyze says so', rest() == [] and ev("() => document.querySelector('[data-key=\"more-read\"]').getAttribute('aria-disabled')") == 'true', rest())
    answers('attack', c, ok=True, attack=a['attack'], then=[g['attack'] for g in c['then']])
    pass_time(pg, 300); shot('added')

    # ---------- between two waves: a tick says what Claude reads, and starts nothing ----------
    ev(f"""() => {{ const p = getProject('{gp}'), a = p.attacks.slice(-1)[0]; p.todos.find(t => t.id === '{ids[T5]}').milestoneId = p.todos.find(t => t.id === '{ids[T4]}').milestoneId; a.waves = a.waves.slice(0, 2); a.waves[1].tasks = a.waves[1].tasks.filter(t => t.id === '{ids[T3t]}'); delete a.auto;
      p.attackPlan = {{ waves: [{{ name: '', tasks: [{{ id: '{ids[T4]}', after: ['{ids[T3t]}'], why: 'it uses the icons' }}] }}], at: Date.now(), adder: {{ model: 'claude-opus-5-6', effort: 'high', own: true, to: a.id }} }};
      changed(p, {{ touch: false }}); Attack.refresh(); }}""")
    watch(threads=[], attacks=[w1('working')])
    if not has('.atk-add'): pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    boxes = lambda: ev("() => Object.fromEntries([...document.querySelectorAll('.atk-add .atk-task')].map(r => [r.querySelector('.atk-task-text').textContent, r.querySelector('.cb') && !r.querySelector('.cb').disabled ? r.querySelector('.cb').checked : null]))")
    bot = lambda t: (ev(f"() => {{ const e = document.querySelector('.atk-add [data-key=\"ag-{ids[t]}\"]'); return e && e.title; }}") or '')
    gold = lambda t: ev(f"() => {{ const e = document.querySelector('.atk-add [data-id=\"{ids[t]}\"] .atk-wait'); return e && e.classList.contains('warn'); }}")
    pg.click(f'.atk-add [data-id="{ids[T4]}"] .cb'); pg.wait_for_timeout(100)
    ok('(a task ticked while the wave is at work would join it: on the model of what you add, in gold since what it waits for comes later)', has('#atkGo') and 'Opus' in bot(T4) and gold(T4) is True, (bot(T4), gold(T4)))
    done = lambda: w1('merged', state='finished', ended=now(), pushed=True, merge={'thread': 'mcp:merge-w1', 'state': 'idle'})
    watch(attacks=[done()])
    ok('the wave done, the next waits for him', [w['at'] for w in rn()] == ['done', 'ready'], rn())
    ok('the added tasks keep their boxes, and the one ticked before the wave ended shows it', rest() == [T4, T5] and boxes() == {T4: True, T5: False} and ev(f"() => document.querySelector('.atk-add [data-id=\"{ids[T4]}\"]').classList.contains('on')"), boxes())
    ok('nothing adds them to a wave by a tick now, and they are dragged as before', not has('#atkGo') and len(ev("() => [...document.querySelectorAll('.atk-add .atk-task[draggable=\"true\"]')].map(e => e.dataset.id)")) == 2)
    ok('the ticked one is for a wave to come: on the attack\'s own model, and not in gold, since nothing starts it', 'Sonnet' in bot(T4) and gold(T4) is False, (bot(T4), gold(T4)))
    told = ev("() => Attack._test.toldMore()"); shot('between')
    ok('Claude would read that one alone', ids[T4] in told and ids[T5] not in told, told[-900:])
    pg.click(f'.atk-add [data-id="{ids[T4]}"] .cb'); pg.wait_for_timeout(100); told = ev("() => Attack._test.toldMore()")
    ok('taken out, with none ticked, it reads them all', boxes() == {T4: False, T5: False} and focus() == 'c-' + ids[T4] and ids[T4] in told and ids[T5] in told, (boxes(), focus()))
    pg.click('.atk-add .atk-ms-cb'); pg.wait_for_timeout(100)
    ok('the milestone\'s box ticks all of its tasks', boxes() == {T4: True, T5: True} and sorted(picked()) == sorted([ids[T4], ids[T5]]), boxes())
    pg.click('.atk-add .atk-ms'); pg.wait_for_timeout(100)
    ok('folded, its head still says how many are ticked', rest() == [] and '2' in (text('.atk-add .atk-ms-picked') or ''), text('.atk-add .atk-ms-row'))
    pg.click('.atk-add .atk-ms'); pg.wait_for_timeout(100); pg.click(f'.atk-add [data-id="{ids[T4]}"] .cb'); pg.wait_for_timeout(100)
    n = len(asks()); s = press()
    ok('Analyze reads the one he picked, its row locked and the other still his to tick', ids[T5] in s.get('message', '') and ids[T4] not in s.get('message', '') and blue() == [T5] and boxes() == {T4: False, T5: None}, (blue(), boxes()))
    answers('send', s, ok=True, thread='mcp:more-5', env='env-1', effort='high')
    watch(threads=[th('mcp:more-5', 'running')]); pass_time(pg, 700); pg.click('[data-key="more-read"]'); pg.wait_for_timeout(200)
    ok('Cancel gives the row back with its tick', lock() is None and boxes() == {T4: False, T5: True}, boxes())
    watch(threads=[]); s = press(); answers('send', s, ok=True, thread='mcp:more-6', env='env-1', effort='high')
    watch(threads=[th('mcp:more-6', 'running')])
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'Out the door', 'tasks': [{'task': T5, 'taskId': ids[T5]}]}]}], thread='mcp:more-6')
    ok('what it sends goes into the wave that waits for him, and nothing starts', later() == [[T3t, T5]] and boxes() == {T4: False} and len(asks()) == n and lock() is None, (later(), boxes()))

    # ---------- the attack over before Claude answers ----------
    ev(f"""() => {{ const p = getProject('{gp}'), a = p.attacks.slice(-1)[0]; a.waves = a.waves.slice(0, 1); delete a.auto; p.attackPlan = {{ ...(p.attackPlan || {{}}), asked: {{ at: Date.now(), began: Date.now(), n: 1, tasks: ['{ids[T5]}'], thread: 'mcp:more-4', env: 'env-1', add: a.id }} }}; a.end = Date.now(); a.pushed = true; changed(p, {{ touch: false }}); Attack.refresh(); }}""")
    watch(threads=[th('mcp:more-4', 'running')], attacks=[])
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'Out the door', 'tasks': [{'task': T5, 'taskId': ids[T5]}]}]}], thread='mcp:more-4')
    ok('what it sorted is the building\'s own waves then, for the next attack', [[x['id'] for x in w['tasks']] for w in plan().get('waves', [])][-1] == [ids[T5]] and 'adds' not in plan() and 'asked' not in plan() and len(rec()['waves']) == 1, plan())
    b.close()

bad = [e for e in errors if 'favicon' not in e]
ok('no console errors', not bad, bad[:5])
