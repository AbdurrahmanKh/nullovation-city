"""Pass 136: waves you make and change (his task "Turn the attack's groups into waves I can create and change"; Attack Waves,
Round 1). With no analysis, a task dragged onto New wave makes the first wave, and tasks go from one to another by a drag or
with Alt and an arrow; a wave is ticked whole, renamed, moved and taken apart. The button says how many waves it runs, and
only the first starts. In the running attack every wave shows, one that is done waits for Start wave 2 unless Auto start
waves is ticked, and a wave can be changed until it starts, the watcher told when it starts by itself. Claude's waves take
the place of his only after a warning, and his come back. Played with the Claude folder held in memory and the watcher's
file written by hand; what the helper does with it is test114's."""
import json, re, sys
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, SHOTS, TEST_CITY, open_settings, close_settings, ready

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
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t136')) { sessionStorage.setItem('nc-t136', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T1, T2, T3t, T4, T5 = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app'
    ids = ev(f"() => Object.fromEntries(getProject('{gp}').todos.map(t => [t.text, t.id]))")
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    toast = lambda: ev("() => document.querySelector('#toast').textContent.replace(/\\s+/g, ' ')")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    opened = lambda: ev("() => window.__opened.slice(-1)[0]")
    focus = lambda: ev("() => document.activeElement.dataset.key || document.activeElement.id")
    plan = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').attackPlan || null))")
    row = lambda t: ev(f"""() => {{ const r = document.querySelector('.atk-task[data-id="{ids[t]}"]'), q = s => {{ const e = r && r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }};
      return r && {{ model: q('.atk-agent'), own: !!r.querySelector('.atk-agent.own'), wait: q('.atk-wait'), warn: !!r.querySelector('.atk-wait.warn') }}; }}""")
    ON = {'going': 1, 'letting': 1, 'using': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'waving': 1, 'stopping': 1, 'chats': 1, 'env': 'env-1'}
    def watch(attacks=None, threads=None, **kw):
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.17', 'threads': threads or [], 'attacking': 1,
            'attacks': attacks or [], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **{**ON, **kw}})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)
    th = lambda i, status, **kw: {'id': i, 'env': 'env-1', 'title': i, 'status': status, 'folder': FOLDER, 'model': 'claude-opus-5-5', 'updated': ev('() => Date.now()'), 'created': 0, 'background': 0, 'pending': 0, **kw}
    def answers(kind, s, **extra):
        ev("([k, id, d]) => { window.__sub.delete('t3/' + k + '-' + id + '.json'); window.__subput('t3/' + id + '.done.json', { app: 'nullovation-city', kind: 't3-sent', version: 1, id, ...d }); }", [kind, s['id'], extra])
        pg.wait_for_timeout(1400)
    n_in = [0]
    def inbox(changes, **kw):
        n_in[0] += 1
        ev("([n, d]) => window.__subput('inbox/' + n + '.json', d)", [f'2026-12-26-18{n_in[0]:02d}-garden', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'What goes together', 'changes': changes, **kw}])
        ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(300)

    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); for (const q of [p, T3.ownPick(p, 'attack'), T3.ownPick(p, 'analyze')]) {{ T3.keepAgent(q, 'claude-sonnet-5-6'); T3.keepEffort(q, 'high'); }} persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    watch()

    # ---------- waves by hand, with no analysis ----------
    heads = lambda: texts('.atk-wave .atk-wave-title')
    inwave = lambda n: texts(f'.atk-wave:nth-child({n}) .atk-task-text')
    none = lambda: texts('.atk-none .atk-task-text')
    ticks = lambda: ev("() => [...document.querySelectorAll('.atk-task')].filter(r => (r.querySelector('.cb') || {}).checked).map(r => r.querySelector('.atk-task-text').textContent)")
    strip = lambda: ev("() => { const s = document.querySelector('.atk-strip'); return s && getComputedStyle(s).display !== 'none' ? [...s.querySelectorAll('.atk-strip-box')].filter(b => getComputedStyle(b).display !== 'none').map(b => b.textContent) : null; }")
    waves = lambda: [[g.get('name', ''), [t for t in (T1, T2, T3t, T4, T5) for x in g['tasks'] if x['id'] == ids[t]]] for g in (plan() or {}).get('waves', [])]
    def lift(t):                                              # a drag begun with the mouse on a task's row, left in the air
        r = ev(f"""() => {{ const e = document.querySelector('[data-id="{ids[t]}"].atk-task, [data-id="{ids[t]}"].atk-later'); e.scrollIntoView({{ block: 'center' }}); const b = e.getBoundingClientRect(); return [b.x + 6, b.y + b.height / 2]; }}""")
        pg.mouse.move(*r); pg.mouse.down(); pg.mouse.move(r[0] + 9, r[1] + 5, steps=3); pg.wait_for_timeout(120)
    def drop(sel, nth=0):
        r = ev("([s, n]) => { const b = document.querySelectorAll(s)[n].getBoundingClientRect(); return [b.x + b.width / 2, b.y + Math.min(b.height / 2, 60)]; }", [sel, nth])
        pg.mouse.move(*r, steps=6); pg.wait_for_timeout(80); pg.mouse.up(); pg.wait_for_timeout(200)
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(250)
    before = ev(f"() => getProject('{gp}').updatedAt")
    ok('with no wave the tasks are listed by milestone, the waves one press away', texts('.atk-by-opt') == ['Waves', 'Milestones'] and text('.atk-by-opt.on') == 'Milestones' and texts('.atk-msg .atk-ms-name') == ['First release', 'Launch'], texts('.atk-by-opt'))
    pg.click('[data-key="by-waves"]'); pg.wait_for_timeout(120)
    ok('there it says how one is made, over every task', none() == [T1, T2, T3t, T4, T5], (text('.atk-first'), none()))
    ok('no button makes one (the round: Leave it out)', not ev("() => [...document.querySelectorAll('#attackView button')].some(b => /new wave/i.test(b.textContent))"))
    pg.click('[data-key="by-ms"]'); pg.wait_for_timeout(100)
    lift(T1)
    ok('while a task is dragged, New wave stands at the panel\'s top', strip() == ['+ New wave'], strip())
    ev("() => Attack.refresh()"); ok('the watcher moving on meanwhile does not break the drag', strip() == ['+ New wave'], strip())
    drop('.atk-strip-box.new')
    ok('dropped there it is the first wave, and the list goes on to the waves', text('.atk-by-opt.on') == 'Waves' and heads() == ['Wave 1'] and inwave(1) == [T1] and none() == [T2, T3t, T4, T5] and strip() is None, (heads(), inwave(1), none()))
    ok('it joins the attack: the wave is ticked', ticks() == [T1] and text('#atkGo') == 'Attack wave 1', (ticks(), text('#atkGo')))
    ok('they are his', plan()['hand'] == 'made', text('.atk-sorted'))
    lift(T2); ok('now the wave stands beside it', strip() == ['1Wave 1', '+ New wave'], strip()); pg.screenshot(path=str(SHOTS / 'test136_drag.png')); drop('.atk-strip-box.new')
    lift(T4); drop('.atk-wave', 0)
    ok('a task goes into a wave by its section too, ticked with it ("you can drag and drop to add more though")', inwave(1) == [T1, T4] and inwave(2) == [T2] and ticks() == [T1, T4, T2], (inwave(1), inwave(2), ticks()))
    ok('the button says how many waves it runs, and when each starts', '2' in text('#atkGo'), (text('#atkGo'), text('#atkWhy')))
    pg.click(f'.atk-none [data-id="{ids[T5]}"] .cb'); pg.wait_for_timeout(100)
    ok('a task in no wave is ticked as it is, and starts with the first wave ("nothing should stop me. but they will be in wave one")', ticks() == [T1, T4, T2, T5] and [[t.get('title') for t in s] for s in ev("() => Attack._test.sets()")] == [[T1, T4, T5], [T2]], (ticks(), ev("() => Attack._test.sets()")))
    pg.screenshot(path=str(SHOTS / 'test136_loose.png'))
    pg.click(f'.atk-none [data-id="{ids[T5]}"] .cb'); pg.wait_for_timeout(100)
    lift(T4); drop('.atk-none')
    ok('and dropped among those in none it is out of its wave, and of the attack', inwave(1) == [T1] and T4 in none() and ticks() == [T1, T2], (inwave(1), none(), ticks()))
    ok('sorting them is not work, and changes nothing else in the project', ev(f"() => getProject('{gp}').updatedAt") == before and ev(f"() => getProject('{gp}').milestones.map(m => m.name).join()") == 'First release,Launch')
    # by the keyboard
    key = lambda k, t: (ev(f"() => document.querySelector('[data-key=\"t-{ids[t]}\"]').focus()"), pg.keyboard.press('Alt+' + k), pg.wait_for_timeout(120))
    key('ArrowUp', T4)
    ok('Alt and the up arrow take a task into the last wave, the focus on it, and it is said', inwave(2) == [T2, T4] and focus() == 't-' + ids[T4], (inwave(2), focus(), text('#atkMoved')))
    key('ArrowDown', T4); ok('down from the last, into a wave of its own', heads() == ['Wave 1', 'Wave 2', 'Wave 3'] and inwave(3) == [T4], (heads(), inwave(3)))
    key('ArrowDown', T4); ok('and down again, out of them, the empty one going', heads() == ['Wave 1', 'Wave 2'] and T4 in none(), (heads(), none()))
    key('ArrowUp', T4); key('ArrowUp', T4); ok('up through them', inwave(1) == [T1, T4], inwave(1))

    # ---------- a wave's head ----------
    pg.click('[data-key="name-g1"]'); pg.wait_for_timeout(80); ev("() => Attack.refresh()"); pg.keyboard.type('Beds you can draw'); pg.keyboard.press('Enter'); pg.wait_for_timeout(120)
    ok('a click on its name renames it, in its place', heads() == ['Beds you can draw', 'Wave 2'] and focus() == 'name-g1', (heads(), focus()))
    pg.click('[data-key="name-g2"]'); pg.keyboard.type('Nope'); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc leaves it as it was, and the panel open', heads()[1] == 'Wave 2' and ev("() => Attack.shown()"), heads())
    pg.click('[data-key="a-g1"]'); pg.wait_for_timeout(100); off = (ticks(), text('#atkGo')); pg.click('[data-key="a-g1"]'); pg.wait_for_timeout(100)
    ok('its box takes the whole wave out and in', off == ([T2], 'Attack wave 2') and ticks() == [T1, T4, T2], (off, ticks()))
    pg.click('[data-key="m-g1"]'); pg.wait_for_timeout(100); ok('it folds, the focus kept', inwave(1) == [] and focus() == 'm-g1', (inwave(1), focus())); pg.click('[data-key="m-g1"]')
    r = ev("() => { const h = document.querySelectorAll('.atk-wave-head')[1], b = h.getBoundingClientRect(); return [b.right - 60, b.y + b.height / 2]; }")
    pg.mouse.move(*r); pg.mouse.down(); pg.mouse.move(r[0] - 9, r[1] - 5, steps=3); pg.wait_for_timeout(120); got = strip(); drop('.atk-strip-box', 0)
    ok('dragged by its head a wave takes another\'s place, New wave not offered', got == ['1Beds you can draw', '2Wave 2'] and heads() == ['Wave 1', 'Beds you can draw'] and inwave(1) == [T2], (got, heads()))
    ev("() => document.querySelector('[data-key=\"name-g1\"]').focus()"); pg.keyboard.press('Alt+ArrowDown'); pg.wait_for_timeout(120)
    ok('and with Alt and an arrow', heads() == ['Beds you can draw', 'Wave 2'] and focus() == 'name-g2', (heads(), focus()))
    quiet(); pg.click('[data-key="x-g2"]'); pg.wait_for_timeout(120)
    ok('its x takes it apart: its tasks stay, in no wave', heads() == ['Beds you can draw'] and T2 in none(), (heads(), none(), toast()))
    pg.click('#toast button:has-text("Undo")'); pg.wait_for_timeout(150); ok('with Undo', heads() == ['Beds you can draw', 'Wave 2'] and inwave(2) == [T2], heads())
    pg.click('[data-key="a-g2"]'); pg.wait_for_timeout(100)
    pg.wait_for_timeout(1500); pg.screenshot(path=str(SHOTS / 'test136_waves.png'))
    # the milestones, with waves
    pg.click('[data-key="by-ms"]'); pg.wait_for_timeout(120)
    nums = ev("() => Object.fromEntries([...document.querySelectorAll('.atk-task')].map(r => [r.querySelector('.atk-task-text').textContent, [r.querySelector('.atk-g-n') ? r.querySelector('.atk-g-n').textContent : '', r.querySelector('.cb').disabled]]))")
    ok('by milestone each task wears its wave\'s number, and one in none can be ticked too', nums == {T1: ['1', False], T2: ['2', False], T3t: ['', False], T4: ['1', False], T5: ['', False]}, nums)
    lift(T3t); drop('.atk-strip-box', 1); ok('it is dragged from there too, the list staying', text('.atk-by-opt.on') == 'Milestones' and dict(waves())[''] == [T2, T3t], waves())
    pg.screenshot(path=str(SHOTS / 'test136_milestones.png'))
    pg.click('[data-key="by-waves"]'); pg.wait_for_timeout(100)
    # ---------- the attack goes through them one at a time ----------
    ev(f"() => {{ const p = getProject('{gp}'), w = p.attackPlan.waves; w[1].name = 'A plan you can keep'; w[1].needs = 'A plan is made of the beds.'; w[1].tasks.find(x => x.id === '{ids[T3t]}').after = ['{ids[T2]}']; w[1].tasks.find(x => x.id === '{ids[T3t]}').why = 'it needs a file'; changed(p, {{ touch: false }}); Attack.refresh(); }}"); pg.wait_for_timeout(100)
    ok('a task put in the wave of the one it waits for says so in gold, and nothing stops you', row(T3t)['warn'], row(T3t))
    lift(T3t); drop('.atk-strip-box.new'); lift(T5); drop('.atk-strip-box', 2)
    ok('after it, in a wave of its own, it is as it should be', not row(T3t)['warn'] and [w[1] for w in waves()] == [[T1, T4], [T2], [T3t, T5]], (row(T3t), waves()))
    pg.click('[data-key="a-g2"]'); pg.wait_for_timeout(100)
    ok('and in gold again with that one left out of the attack', row(T3t)['warn'], row(T3t)); pg.click('[data-key="a-g2"]'); pg.wait_for_timeout(100)
    quiet(); pg.click('#atkGo'); pg.wait_for_timeout(400)
    asks = lambda: [f for f in files(r'^t3/attack-') if f.get('kind') == 't3-attack']
    a = asks()[0]
    ok('Attack in 3 waves starts the first alone', [t['title'] for t in a['tasks']] == [T1, T4] and 'then' not in a, ([t['title'] for t in a['tasks']], toast()))
    rec = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').attacks.slice(-1)[0]))")
    answers('attack', a, ok=True, attack=a['attack'], env='env-1', base='main', tasks=[{'key': t['key'], 'ok': True, 'thread': 'mcp:w1-' + str(i), 'branch': t['branch']} for i, t in enumerate(a['tasks'])])
    LAST = 'The full tests, then the push'
    rn = lambda: ev("() => [...document.querySelectorAll('.atk-rwave')].map(s => ({ n: s.querySelector('.atk-g-n').textContent, name: s.querySelector('.atk-ms-name').textContent, say: s.querySelector('.atk-rwave-say').textContent, at: [...s.classList].find(c => /^s-/.test(c)).slice(2), rows: [...s.querySelectorAll('.atk-row-title')].map(e => e.textContent), start: (s.querySelector('.atk-start') || {}).textContent || '', why: (s.querySelector('.atk-needs') || {}).textContent || '' }))")
    def run(ask, states, **kw):                                # what the watcher says of a wave's run
        return {'id': ask['attack'], 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': rec()['at'], 'state': 'running', 'env': 'env-1', 'line': [], 'on': {}, 'merge': {}, 'finish': {}, 'reviewer': {},
                'tasks': [{'key': t['key'], 'title': t['title'], 'branch': t['branch'], 'kind': 'build', 'thread': 'mcp:w-' + t['key'], 'state': states[i] if isinstance(states, list) else states, **({'version': '1.2.' + str(i)} if (states[i] if isinstance(states, list) else states) == 'merged' else {})} for i, t in enumerate(ask['tasks'])], **kw}
    w1 = lambda s, **kw: run(a, s, **kw)
    btn = lambda: ev("() => { const b = document.querySelector('#btnAttack'); return [b.textContent, !!b.querySelector('.atk-btn-dot')]; }")
    tile = lambda: text('.atk-tiles .atk-t:first-child .atk-t-sub')
    watch([w1(['working', 'merged'])]); got = rn()
    ok('it shows all its waves: the one at work with its rows, the ones after it dimmed, each waiting for the one before (A2)', [(w['n'], w['at'], w['say'], w['rows']) for w in got] == [('1', 'work', '1 of 2 merged', [T4, T1, LAST]), ('2', 'later', SOME, [T2]), ('3', 'later', SOME, [T3t, T5])], got)
    ok('each by its name, and one with a reason to come after the one before says it', [w['name'] for w in got] == ['Beds you can draw', 'A plan you can keep', 'Wave 3'] and [bool(w['why']) for w in got] == [False, True, False] and 'A plan is made of the beds.' in got[1]['why'] and '1' in got[1]['why'], got)
    ok('its tile and the button count every task', btn() == ['Attack1/5', False], (tile(), btn()))
    talk = lambda: ev("() => { const b = document.querySelector('#attackView .atk-lead .atk-merge-talk'); return b && b.getAttribute('aria-disabled') === 'false'; }")
    ok('what is merged leaves the building\'s own waves', waves()[0][1] == [T1], waves())
    pg.wait_for_timeout(1600); pg.screenshot(path=str(SHOTS / 'test136_running.png'))

    # ---------- a wave can be changed until it starts (A3) ----------
    n = len(asks())
    lift(T5); ok('the waves not started stand at the top while a task of theirs is dragged, after the one at work', [b[:1] for b in strip()] == ['1', '2', '3', '+'], strip()); drop('.atk-strip-box:not(.now)', 0)
    ok('a task goes from one to another, and nothing is asked of T3', [w['rows'] for w in rn()] == [[T4, T1, LAST], [T2, T5], [T3t]] and len(asks()) == n, rn())
    pg.click('[data-key="add"]'); pg.wait_for_timeout(100); lift(T5); drop('.atk-add .atk-tasks')
    ok('and out of the attack, among the rest of its tasks', [w['rows'] for w in rn()] == [[T4, T1, LAST], [T2], [T3t]] and texts('.atk-add .atk-task-text') == [T5] and btn()[0] == 'Attack1/4', (rn(), texts('.atk-add .atk-task-text')))
    key('ArrowUp', T5); ok('Alt and an arrow do it too', rn()[2]['rows'] == [T3t, T5] and focus() == 't-' + ids[T5], (rn(), focus()))
    lift(T5); drop('.atk-strip-box.new'); ok('or into a new wave at the end', [(w['name'], w['rows']) for w in rn()][3:] == [('Wave 4', [T5])], rn())

    # ---------- between two waves it waits for him (A1) ----------
    quiet(); watch([w1('merged', state='finishing', finish={'state': 'working'})])
    ok('the last step is the wave\'s own', text('.s-work .atk-last .atk-state') == 'Testing', (text('.atk-last'), text('#atkLeadLine'), tile()))
    ev("() => { window.__rockets = []; const f = Rocket.push; Rocket.push = (p, o) => { window.__rockets.push(o); return f(p, o); }; window.__parties = 0; const g = Celebrate.attackParty; Celebrate.attackParty = (...x) => { window.__parties++; return g(...x); }; }")
    over = w1('merged', state='finished', ended=ev('() => Date.now()'), pushed=True, merge={'thread': 'mcp:merge-w1', 'state': 'idle'})
    watch([over]); got = rn()
    ok('the wave done, the attack stays open: it is folded with a tick, and the next is ready', [(w['at'], w['say'], w['rows']) for w in got[:3]] == [('done', SOME, []), ('ready', SOME, [T2]), ('later', SOME, [T3t])] and not rec().get('end'), got)
    ok('it still says why it comes after it, and has the button', got[1]['start'] == 'Start wave 2' and 'A plan is made of the beds.' in got[1]['why'], got[1])
    ok('with the red mark on the Attack button, and its tile saying it', btn() == ['Attack2/5', True] and tile() == 'Start wave 22/5' and has('.atk-tiles .atk-t-dot'), (btn(), tile()))
    ok('the push has its rocket, and the street party waits for the last wave', [r['id'] for r in ev('() => window.__rockets')] == ['attack:' + a['attack']] and ev('() => window.__parties') == 0, ev('() => [window.__rockets, window.__parties]'))
    ok('Claude\'s crew on the map wait for him, as when a thread asks', ev(f"() => Attack.crewMood(getProject('{gp}'))") == 'ask')
    ok('nothing can join a wave now, only the ones to come: there is no button that adds', not has('#atkGo'))
    ok('between two waves, the merge talk is the one of the wave before', talk() is True, talk())
    pg.wait_for_timeout(1500); pg.screenshot(path=str(SHOTS / 'test136_between.png'))
    ev(f"() => {{ Attack.close(); MapView.select('{gp}'); }}"); pg.wait_for_timeout(400)
    ok('the building\'s card says it too', text('#bAttack') == 'AttackStart wave 22/5', text('#bAttack'))
    pg.click('#bAttack'); pg.wait_for_timeout(300)
    watch([over], folders={FOLDER: {'ok': False, 'git': True, 'branch': 'main', 'dirty': 1, 'why': 'Its folder has 1 change not committed: commit it first.'}})
    ok('a folder that is not ready holds it, saying why', ev("() => document.querySelector('.atk-start').getAttribute('aria-disabled')") == 'true', text('.atk-held'))
    n = len(asks()); ev("() => document.querySelector('.atk-start').click()"); pg.wait_for_timeout(150); ok('(and nothing is sent)', len(asks()) == n)
    watch([over]); quiet(); pg.click('.atk-start'); pg.wait_for_timeout(400)
    a2 = asks()[-1]
    ok('Start wave 2 starts it, with its task as it is now', len(asks()) == n + 1 and [t['title'] for t in a2['tasks']] == [T2] and a2['attack'] != a['attack'], (a2['tasks'][0]['title'], toast()))
    answers('attack', a2, ok=False, error='T3 did not start any of its tasks.')
    ok('T3 not starting it, it waits for you again', [(w['at'], w['rows']) for w in rn()][:2] == [('done', []), ('ready', [T2])], (rn(), toast()))
    pg.click('.atk-start'); pg.wait_for_timeout(400); a2 = asks()[-1]
    answers('attack', a2, ok=True, attack=a2['attack'], env='env-1', base='main', tasks=[{'key': t['key'], 'ok': True, 'thread': 'mcp:w-' + t['key'], 'branch': t['branch']} for t in a2['tasks']])
    w2 = lambda s, **kw: run(a2, s, **kw)
    watch([over, w2('working')])
    ok('at work, the one before staying done', [(w['n'], w['at']) for w in rn()] == [('', 'done'), ('2', 'work'), ('3', 'later'), ('4', 'later')], (rn(), tile()))
    ok('and the merge talk is the new wave\'s, disabled until its first merge', talk() is False, talk())
    pg.click(f'[data-key="rw{a["attack"]}"]'); pg.wait_for_timeout(150)
    ok('the one that is done opens on its rows, each still opening its conversation', rn()[0]['rows'] == [T1, T4] and ev("() => !!document.querySelector('.s-done button.atk-tile')"), rn()[0])

    # ---------- Auto start waves, while it runs ----------
    ok('Auto start waves is off, in the leader\'s box', not ev("() => document.querySelector('[data-key=\"r-auto\"]').checked"), text('.atk-lead'))
    n = len(asks()); pg.click('[data-key="r-auto"]'); pg.wait_for_timeout(350)
    c = asks()[-1]
    ok('ticked, the watcher is given the waves to come, with what Claude is told of each task, by a link as the click that starts an attack is', len(asks()) == n + 1 and c['do'] == 'waves' and c['attack'] == a2['attack'] and 'tasks' not in c
       and [[t['title'] for t in g['tasks']] for g in c['then']] == [[T3t], [T5]] and c['then'][0]['tasks'][0]['message'].startswith('# Task: ') and opened() == 'nullovation-t3:attack/' + c['id'], c)
    waits = c['then'][0]['tasks'][0]
    ok('each task goes with the city\'s name for it, and with what it waits for, so none starts past one let go of', (waits['id'], waits.get('after'), 'after' in c['then'][1]['tasks'][0], a2['tasks'][0]['id']) == (ids[T3t], [ids[T2]], False, ids[T2]), (waits, a2['tasks'][0]))
    answers('attack', c, ok=True, attack=a2['attack'], then=[g['attack'] for g in c['then']])
    ok('and each says it starts by itself', [w['say'] for w in rn()][2:] == [SOME, SOME], rn())
    watch([over, w2('working', then=[g['attack'] for g in c['then']])])
    lift(T5); drop('.atk-strip-box:not(.now)', 0); c = asks()[-1]
    ok('a change then is told too', c['do'] == 'waves' and [[t['title'] for t in g['tasks']] for g in c['then']] == [[T3t, T5]] and [w['rows'] for w in rn()][2:] == [[T3t, T5], []], (c, rn()))
    quiet(); answers('attack', c, ok=False, error='That wave is over already.')
    ok('one T3 does not take is put back, and said', [w['rows'] for w in rn()][2:] == [[T3t], [T5]], (rn(), toast()))
    watch([over, w2('working', then=[w['id'] for w in rec()['waves'][2:]])], waving=0)
    ok('with a T3 setup from before, waves that start by themselves stay as they are, and it says what to do', not has('.atk-later[draggable="true"]'), (text('.atk-old'), ev('() => T3.watchWords()')))
    pg.click('[data-key="r-auto"]'); pg.wait_for_timeout(250); t = files(r'^t3/tune-')[-1]
    ok('unticked, the watcher is asked to let them be', t['do'] == 'alone' and t['attack'] == a2['attack'] and [w['say'] for w in rn()][2:] == [SOME, SOME] and has('.atk-later[draggable="true"]'), (t, rn()))
    watch([over, w2('working')]); pg.click('[data-key="r-auto"]'); pg.wait_for_timeout(300); c = asks()[-1]; answers('attack', c, ok=True, attack=a2['attack'], then=[])
    a3 = {'attack': c['then'][0]['attack'], 'tasks': c['then'][0]['tasks']}
    quiet(); over2 = w2('merged', state='finished', ended=ev('() => Date.now()'), pushed=True)
    watch([over, over2, run(a3, 'starting', then=[c['then'][1]['attack']])])
    ok('with it on, the next has started by itself when one is done', [(w['at'], w['rows']) for w in rn()][1:] == [('done', []), ('work', [T3t, LAST]), ('later', [T5])], (rn(), toast()))
    ok('one attack all the way, in one record', ev(f"() => getProject('{gp}').attacks.length") == 1 and btn()[0] == 'Attack3/5', btn())
    # held: the watcher did not start it
    quiet(); over3 = run(a3, 'let', state='finished', ended=ev('() => Date.now()'), held='A task of the wave before it is not merged.')
    watch([over, over2, over3])
    ok('one that did not start by itself says why, and waits for you', rn()[3]['start'] == 'Start wave 4', (rn(), text('.atk-held')))
    ev("() => persistNow()"); was = rec(); pg.wait_for_timeout(300)
    back = ev(f"() => sanitizeProjects([JSON.parse(JSON.stringify(getProject('{gp}')))])[0].p.attacks.slice(-1)[0]")
    ok('it is read back as it was kept', back == was, [k for k in was if back.get(k) != was[k]] + [(x, y) for x, y in zip(was['tasks'] + was['waves'], back['tasks'] + back['waves']) if x != y])

    # ---------- ending it between two waves, and stopping it ----------
    pg.click('[data-key="stop"]'); pg.wait_for_timeout(120)
    ok('between two waves it can be ended there, and it asks first', text('.atk-sure-yes') == 'End it', text('.atk-sure'))
    quiet(); pg.click('.atk-sure-yes'); pg.wait_for_timeout(300); r = rec()
    ok('over, with what it merged and pushed, and its street party', r.get('end') and r.get('pushed') and not r.get('stopped') and [w['n'] for w in r['waves']] == [1, 2, 3] and ev('() => window.__parties') == 1, (r, toast()))
    ok('the wave that never started is back among the building\'s', [w[1] for w in waves()][-1] == [T5], waves())
    ev("() => document.querySelector('[data-key=\"tile-new\"]').click()"); pg.wait_for_timeout(200)
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; for (const t of p.todos) delete t.threads; p.attackPlan = {{ waves: [{{ name: 'One', tasks: [{{ id: '{ids[T1]}' }}, {{ id: '{ids[T4]}' }}] }}, {{ name: '', tasks: [{{ id: '{ids[T2]}' }}] }}, {{ name: 'Three', tasks: [{{ id: '{ids[T3t]}' }}] }}], at: Date.now(), hand: 'made', auto: true }}; changed(p); Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T4]}', '{ids[T2]}', '{ids[T3t]}']); }}"); pg.wait_for_timeout(150)
    ok('with the tick on before an attack, the foot says the next starts by itself', ev("() => document.querySelector('[data-key=\"g-auto\"]').checked"), text('#atkWhy'))
    pg.click('#atkGo'); pg.wait_for_timeout(400); a = asks()[-1]
    ok('and the click carries the waves after it', [[t['title'] for t in g['tasks']] for g in a['then']] == [[T2], [T3t]], a.get('then'))
    answers('attack', a, ok=True, attack=a['attack'], env='env-1', base='main', tasks=[{'key': t['key'], 'ok': True, 'thread': 'mcp:w-' + t['key'], 'branch': t['branch']} for t in a['tasks']])
    watch([run(a, ['merged', 'working'], then=[g['attack'] for g in a['then']])]); pg.click('[data-key="stop"]'); pg.wait_for_timeout(100)
    pg.keyboard.press('Escape')
    quiet(); watch([run(a, ['merged', 'let'], state='finished', stopped=True, ended=ev('() => Date.now()'))]); r = rec()
    ok('stopped, the whole attack is over, on this PC and not pushed', r.get('stopped') and r.get('end') and len(r['waves']) == 1, (r, toast()))
    ok('and its waves are as they were, but for what is merged', waves() == [['One', [T4]], ['', [T2]], ['Three', [T3t]]], waves())

    # ---------- Claude's waves in the place of his (B2) ----------
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; for (const t of p.todos) {{ delete t.threads; delete t.left; }} changed(p); Attack._test.show('new'); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(150)
    watch(); n = len(files(r'^t3/send-')); pg.click('#atkAnalyze'); pg.wait_for_timeout(150)
    ok('with waves of his, Analyze warns first', len(files(r'^t3/send-')) == n, text('.atk-foot .atk-sure'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100); ok('Not yet, or Esc, leaves them', not has('.atk-sure') and focus() == 'atkAnalyze', focus())
    pg.click('#atkAnalyze'); pg.wait_for_timeout(100); pg.click('.atk-foot .atk-sure-yes'); pg.wait_for_timeout(300)
    m = files(r'^t3/send-')[-1]['message']; ok('asked, Claude is told of his waves', len(files(r'^t3/send-')) == n + 1 and 'roup' not in m.replace('attack-groups', '').replace('"groups"', ''), m[:900])
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'All of it', 'tasks': [{'task': t} for t in (T1, T2, T3t)]}, {'name': 'The rest', 'needs': 'It is built on it.', 'tasks': [{'task': T4, 'after': [T1], 'why': 'x'}]}]}]); pg.wait_for_timeout(100)
    ok('Claude\'s take their place, his one press away', heads() == ['All of it', 'The rest'] and text('.atk-sorted .note').startswith('Claude\u2019s suggestion, '), (heads(), text('.atk-sorted')))
    pg.screenshot(path=str(SHOTS / 'test136_claude.png'))
    quiet(); pg.click('.atk-was'); pg.wait_for_timeout(150)
    ok('and they are back', waves() == [['One', [T4]], ['', [T2]], ['Three', [T3t]]] and plan()['hand'] == 'made' and not has('.atk-was'), waves())
    pg.click('#toast button:has-text("Undo")'); pg.wait_for_timeout(150); ok('with Undo', heads() == ['All of it', 'The rest'] and has('.atk-was'), heads())
    ok('the one in no wave is folded away', not has('.atk-none .atk-task'), text('.atk-none')); pg.click('[data-key="loose"]'); pg.wait_for_timeout(400)
    lift(T5); drop('.atk-wave', 1); ok('Claude\'s, changed by him, say so', plan()['hand'] == 'changed', text('.atk-sorted .note'))
    # ---------- the wave at work takes a task (his task "I want to be able to add to working wave") ----------
    pg.set_viewport_size({'width': 1440, 'height': 1000})
    ev(f"""() => {{ const p = getProject('{gp}'); p.attacks = []; for (const t of p.todos) {{ delete t.threads; delete t.left; }} p.attackPlan = {{ waves: [{{ name: '', tasks: [{{ id: '{ids[T1]}' }}] }}, {{ name: '', tasks: [{{ id: '{ids[T2]}' }}, {{ id: '{ids[T3t]}' }}] }}], at: Date.now(), hand: 'made' }}; changed(p); Attack._test.show('new'); Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T2]}', '{ids[T3t]}']); }}"""); pg.wait_for_timeout(150)
    watch(); quiet(); pg.click('#atkGo'); pg.wait_for_timeout(400); a = asks()[-1]
    started = lambda x, **kw: answers('attack', x, ok=True, attack=x['attack'], env='env-1', base='main', tasks=[{'key': t['key'], 'ok': True, 'thread': 'mcp:w-' + t['key'], 'branch': t['branch']} for t in x['tasks']], **kw)
    started(a); watch([run(a, 'working')])
    work = lambda: [w['rows'] for w in rn() if w['at'] == 'work'][0]
    later = lambda: [w['rows'] for w in rn() if w['at'] == 'later']
    asked = lambda: text('.s-work .atk-sure p')
    n = len(asks()); lift(T2)
    ok('while a task of a wave to come is dragged, the wave at work stands first at the top', len(strip()) == 3 and has('.atk-strip-box.now') and strip()[0].startswith('1'), strip())
    drop('.atk-strip-box.now')
    ok('dropped on it, it asks in that wave first, and nothing is sent or moved', T2 in (asked() or '') and len(asks()) == n and later() == [[T2, T3t]] and focus().startswith('sure-join:'), (asked(), later(), focus()))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(120)
    ok('Esc leaves it where it was', not has('.atk-sure') and later() == [[T2, T3t]] and focus() == 't-' + ids[T2], (later(), focus()))
    lift(T2); drop('.atk-rwave.s-work'); pg.screenshot(path=str(SHOTS / 'test136_join.png'))
    ok('its section takes it as well', T2 in (asked() or ''), asked())
    quiet(); pg.click('.atk-sure-yes'); pg.wait_for_timeout(400); x = asks()[-1]
    ok('Start it sends it into the wave at work, and it leaves the wave it waited in', len(asks()) == n + 1 and x['attack'] == a['attack'] and [t['title'] for t in x['tasks']] == [T2] and work()[:-1] == [T1, T2] and later() == [[T3t]], (x.get('tasks'), rn()))
    answers('attack', x, ok=False, error='T3 did not take it.')
    ok('one T3 does not start goes back to its wave', work()[:-1] == [T1] and later() == [[T2, T3t]], (rn(), toast()))
    key('ArrowUp', T2)
    ok('Alt and the up arrow from the first wave to come ask the same', T2 in (asked() or ''), asked())
    pg.click('[data-key^="not-join:"]'); pg.wait_for_timeout(120)
    pg.click('[data-key="add"]'); pg.wait_for_timeout(200); lift(T4); drop('.atk-rwave.s-work')
    ok('one from Add more can be dropped on it too', T4 in (asked() or ''), asked())
    quiet(); pg.click('.atk-sure-yes'); pg.wait_for_timeout(400); x = asks()[-1]; started(x)
    ok('and joins it', [t['title'] for t in x['tasks']] == [T4] and T4 in work(), rn())
    pg.click('[data-key^="see-pictures-"]'); pg.wait_for_timeout(200); lift(T2); drop('.atk-rwave.s-work')
    ok('the wave at work takes one while it shows as pictures too', T2 in (asked() or '') and has('.s-work .atk-wall .atk-card'), asked())
    pg.screenshot(path=str(SHOTS / 'test136_join_wall.png'))
    pg.click('[data-key^="not-join:"]'); pg.wait_for_timeout(120)
    now = int(ev('() => Date.now()'))
    traced = run(a, 'working'); traced['tasks'][0]['track'] = {'at': now - 60000, 's': 'w1'}
    watch([traced], tracks=1); pg.click('[data-key^="see-tracks-"]'); pg.wait_for_timeout(200); lift(T2); drop('.atk-rwave.s-work')
    ok('and while it shows as tracks', T2 in (asked() or '') and has('.s-work .tk'), asked())
    pg.screenshot(path=str(SHOTS / 'test136_join_tracks.png'))
    pg.click('[data-key^="not-join:"]'); pg.wait_for_timeout(120); pg.click('[data-key^="see-list-"]'); pg.wait_for_timeout(200)
    watch([run(a, 'working', then=[w['id'] for w in rec()['waves'][1:]])])
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks.slice(-1)[0].auto = true; changed(p, {{ touch: false }}); Attack.refresh(); }}"); pg.wait_for_timeout(150)
    lift(T2); drop('.atk-rwave.s-work')
    ok('with waves that start by themselves and a T3 setup from before, it cannot start, and says why', ev("() => document.querySelector('.atk-sure-yes').getAttribute('aria-disabled')") == 'true', asked())
    n = len(asks()); pg.click('.atk-sure-yes', force=True); pg.wait_for_timeout(200)
    ok('(and nothing is sent)', len(asks()) == n)
    watch([run(a, 'working', then=[w['id'] for w in rec()['waves'][1:]])], pulling=1); ev("() => Attack.refresh()"); pg.wait_for_timeout(100)
    ok('with the new one it can', not ev("() => document.querySelector('.atk-sure-yes').getAttribute('aria-disabled')"), asked())
    pg.click('[data-key^="not-join:"]'); pg.wait_for_timeout(120)
    watch([run(a, 'merged', state='finishing', finish={'state': 'working'})], pulling=1)
    lift(T2); got = strip(); pg.mouse.up(); pg.wait_for_timeout(150)
    ok('while the wave is at its last step it takes no task', got is not None and not any('1' == b[:1] for b in got) and not has('.atk-sure'), got)

    # how an older city kept them
    old = ev("""() => sanitizeProjects([{ id: 'x', name: 'X', todos: [], attackPlan: { groups: [{ name: 'G', needs: 'n', test: 't', tasks: [{ id: 'a' }] }], at: 5, auto: true },
      attacks: [{ id: 'a1', at: 9, folder: 'C:\\\\x', tasks: [{ id: 'a', key: 'a', title: 'A', branch: 'attack/a' }], then: [{ id: 'a2', name: 'Next', tasks: [{ id: 'b', key: 'b', title: 'B', branch: 'attack/b', ra: '' }] }] }] }])[0].p""")
    ok('groups and what followed an attack, from before, read as waves', old['attackPlan'] == {'waves': [{'name': 'G', 'needs': 'n', 'tasks': [{'id': 'a'}]}], 'at': 5, 'auto': True} and old['attacks'][0]['auto'] is True and [(w['id'], w['n'], w['name']) for w in old['attacks'][0]['waves']] == [('a1', 1, ''), ('a2', 2, 'Next')] and old['attacks'][0]['tasks'][0]['w'] == 'a1', old)
    pg.set_viewport_size({'width': 720, 'height': 1000}); pg.wait_for_timeout(300)
    wide = ev("() => { const m = document.querySelector('#attackView'); return [m.scrollWidth - m.clientWidth, [...m.querySelectorAll('.atk-task, .atk-wave-head, .atk-by')].some(e => e.getBoundingClientRect().right > m.getBoundingClientRect().right + 1)]; }")
    ok('on a narrow window nothing runs off the panel', wide == [0, False], wide); pg.screenshot(path=str(SHOTS / 'test136_narrow.png'))
    b.close()
bad = [e for e in errors if 'favicon' not in e]
ok('no console errors', not bad, bad[:5])
