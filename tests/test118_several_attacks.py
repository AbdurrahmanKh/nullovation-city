"""Pass 118: several attacks at once, as the city shows them (1.0.25, his task "Run several attacks at once, each on its own
building"; Several Attacks at Once, Round 1). A tile for each across the panel's top, with how many of its tasks need you
and a red mark, its building filling the tile's end; one shown at a time, each keeping what was picked in it; New attack
beside running ones, a building under attack marked and never attacked twice, nor one whose folder another attack works
in; one that is over keeping its tile until it is looked at; the button adding them together; an attacked building's status card
opening its attack; what is pressed in one leaving the others alone; and on the map each building's own drones. Played with
the Claude folder held in memory and the watcher's file written by hand; the watcher's side is test117's."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, close_settings, until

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
DIR = 'C:\\Users\\me\\'
FOLDERS = {'garden': DIR + 'garden', 'recipes': DIR + 'recipes', 'budget': DIR + 'budget'}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t118')) { sessionStorage.setItem('nc-t118', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    toast = lambda: ev("() => document.querySelector('#toast').textContent.replace(/\\s+/g, ' ')")
    # ---------- four more buildings: two of their own, one sharing the garden's folder, each with its tasks ----------
    ID = ev("""(F) => { const at = freePlots(), g = DB.projects.find(p => p.name === 'Garden planner'), out = { garden: g.id, hall: DB.projects.find(p => p.generic === 'city-hall').id };
      const link = (p, url) => p.links.push({ id: uid('l'), label: p.name + ' repo', url, icon: 'folder', shortcut: true });
      link(g, F.garden);
      const add = (key, name, folder, generic, tasks) => { const p = blankProject({ name, plot: at.shift(), generic }); link(p, folder); p.milestones.push({ id: uid('m'), name: 'First', collapsed: false });
        for (const t of tasks) p.todos.push({ id: uid('t'), text: t, description: '', done: false, doneAt: null, due: '', milestoneId: p.milestones[0].id }); DB.projects.push(p); out[key] = p.id; };
      add('recipes', 'Recipe box', F.recipes, 'kiosk', ['Add a soup', 'A shopping list']); add('budget', 'Home budget', F.budget, 'comms-spire', ['Split a bill', 'Yearly view']);
      add('shed', 'Garden shed', F.garden.toUpperCase() + '\\\\', 'workshop', ['Paint the door']);
      persistNow(); MapView.invalidate(); Menu.refresh(); return out; }""", FOLDERS)
    ON = {'going': 1, 'letting': 1, 'using': 1, 'trying': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'waving': 1, 'stopping': 1, 'chats': 1, 'env': 'env-1'}
    A = {}                                                # attack id -> its view for watch.json
    def watch(threads=(), **kw):
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.17', 'threads': list(threads), 'attacking': 1, **ON,
            'attacks': list(A.values()), 'folders': {f: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0} for f in [*FOLDERS.values(), FOLDERS['garden'].upper()]}, **kw})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)
    def view(aid, name, where, states, **kw):
        A[aid] = {'id': aid, 'project': name, 'folder': FOLDERS[where], 'base': 'main', 'started': 0, 'state': 'running', 'env': 'env-1', 'line': [], 'merge': {'thread': 'mcp:mg-' + aid, 'state': 'idle'}, 'finish': {},
                  'tasks': [{'key': k, 'title': k, 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, **(s if isinstance(s, dict) else {'state': s})} for k, s in states.items()], **kw}
    def record(aid, key, n, ago):                         # an attack on a building's first n open tasks, as the city keeps it: their keys are the attack's name and a number
        return ev("""([aid, pid, n, ago]) => { const p = getProject(pid), ts = p.todos.filter(t => !t.done).slice(0, n), at = Date.now() - ago * 60000;
          p.attacks = [...(p.attacks || []), { id: aid, at, folder: p.links.at(-1).url, tasks: ts.map((t, i) => ({ id: t.id, key: aid + (i + 1), title: t.text, branch: 'attack/x-' + aid + (i + 1), ra: '' })) }]; changed(p, { touch: false }); return ts.map(t => t.text); }""", [aid, ID[key], n, ago])
    tiles = lambda: ev("""() => [...document.querySelectorAll('.atk-t')].map(t => ({ name: t.querySelector('.atk-t-name').textContent, say: (t.querySelector('.atk-t-say') || {}).textContent || '', n: (t.querySelector('.atk-t-n') || {}).textContent || '', dot: !!t.querySelector('.atk-t-dot'), on: t.getAttribute('aria-selected') === 'true' }))""")
    shown = lambda: next((t['name'] for t in tiles() if t['on']), None)
    btn = lambda: ev("() => { const b = document.querySelector('#btnAttack'); return { on: b.classList.contains('atk-on'), over: b.classList.contains('atk-ended'), n: (b.querySelector('.atk-btn-count') || {}).textContent || '', dot: !!b.querySelector('.atk-btn-dot'), title: b.title }; }")
    card = lambda: ev("() => { const b = document.querySelector('#bAttack'); return b ? { say: b.querySelector('.b-atk-say').textContent, n: b.querySelector('.b-atk-n').textContent, dot: !!b.querySelector('.b-atk-dot') } : null; }")
    on_card = lambda key: (ev("() => Attack.close()"), ev("(id) => MapView.select(id)", ID[key]), pg.wait_for_timeout(350), card())[-1]
    tile = lambda name: pg.click(f'.atk-t:has-text("{name}")')
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg); watch()

    # ---------- a building with no attack ----------
    ev("(id) => MapView.select(id)", ID['garden']); pg.wait_for_timeout(400)
    ok('a status card with no attack running has no Attack button, the city hall\'s neither', card() is None and has('#bubble .b-title') and on_card('hall') is None)
    ev("() => MapView.deselect()")

    # ---------- one runs, and another is started ----------
    G = record('ga', 'garden', 3, 90); view('ga', 'Garden planner', 'garden', {'ga1': 'working', 'ga2': 'working', 'ga3': 'working'}); watch()
    ev("() => Attack.open()"); pg.wait_for_timeout(250)
    ok('one attack: its tile, and New attack beside it (A1)', [(t['name'], t['on']) for t in tiles()] == [('Garden planner', True), ('New attack', False)] and tiles()[0]['say'] == '3 at work' and tiles()[0]['n'] == '0/3', tiles())
    tile('New attack'); pg.wait_for_timeout(200)
    ok('New attack is the picking as before, and says so', shown() == 'New attack' and has('.atk-pick') and not has('.atk-row'))
    at = ev(f"() => {{ const b = document.querySelector('[data-key=\"b-{ID['garden']}\"]'); return [b.className, b.textContent, b.title]; }}")
    ok('a building under attack is marked with how far it is (M1, row 1)', 'atk-bld-on' in at[0] and at[1] == 'Garden planner0/3' and at[2] == 'Under attack. Click to see it', at)
    pg.click(f'[data-key="b-{ID["garden"]}"]'); pg.wait_for_timeout(200)
    ok('and a click on it shows its attack', shown() == 'Garden planner' and len(texts('.atk-row:not(.atk-last)')) == 3)
    tile('New attack'); pg.wait_for_timeout(150)
    ok('a building whose folder that attack works in counts as one with it: it waits among those not ready', not has(f'.atk-opts:not(.atk-grey) [data-key="b-{ID["shed"]}"]') and has('[data-key="grey"]'))
    ev("() => { const g = document.querySelector('[data-key=\"grey\"]'); if (g.getAttribute('aria-expanded') === 'false') g.click(); }"); pg.click(f'[data-key="b-{ID["shed"]}"]'); pg.wait_for_timeout(150)
    ok('saying why', text('.atk-cant') == 'Garden shed cannot be attacked: the attack on Garden planner works in its folder.', text('.atk-cant'))
    pg.click(f'[data-key="b-{ID["recipes"]}"]'); pg.check('.atk-task:has-text("Add a soup") input.cb'); pg.wait_for_timeout(100)
    tile('Garden planner'); pg.wait_for_timeout(150); tile('New attack'); pg.wait_for_timeout(150)
    ok('what was picked is kept while you look at another attack', text('.atk-bld.on') == 'Recipe box' and text('#atkGo') == 'Attack with 1 task', (text('.atk-bld.on'), text('#atkGo')))
    watch(several=0)
    ok('a watcher from before runs one at a time, and says what to do', text('#atkWhy') == 'Run the T3 setup again, in Settings, Links: until then one attack runs at a time.' and ev("() => document.querySelector('#atkGo').getAttribute('aria-disabled')") == 'true'
       and ev("() => T3.watchWords()").endswith(' Run the T3 setup again, and several attacks can run at once.'), text('#atkWhy'))
    watch(); n = len(files('^t3/attack-[^/]*$'))
    ok('with this one nothing is in the way', text('#atkWhy') == '' and 'Run the T3 setup again' not in ev("() => T3.watchWords()"), text('#atkWhy'))
    pg.click('#atkGo'); pg.wait_for_timeout(350)
    d = files('^t3/attack-[^/]*$')[-1]; rb = d['attack']
    ok('Attack starts a second attack, on its own building and folder, beside the first', len(files('^t3/attack-[^/]*$')) == n + 1 and d['project'] == 'Recipe box' and d['folder'] == FOLDERS['recipes']
       and ev("() => Attack.live().map(r => r.p.name)") == ['Garden planner', 'Recipe box'], d)
    ok('and the panel shows it, by its own tile', shown() == 'Recipe box' and texts('.atk-row .atk-row-title') == ['Add a soup'] and tiles()[1]['say'] == 'Starting', tiles())
    k = d['tasks'][0]['key']
    ev("(d) => window.__subput('t3/' + d.id + '.done.json', d)", {'app': 'nullovation-city', 'kind': 't3-sent', 'version': 1, 'id': d['id'], 'ok': True, 'attack': rb, 'env': 'env-1', 'base': 'main', 'tasks': [{'key': k, 'ok': True, 'thread': 'mcp:th-soup', 'branch': d['tasks'][0]['branch']}]})
    until(pg, "() => /at work in T3/.test(document.querySelector('#toast').textContent)", 6000)
    view(rb, 'Recipe box', 'recipes', {k: 'working'}); B = record('bu', 'budget', 2, 5); view('bu', 'Home budget', 'budget', {'bu1': 'working', 'bu2': 'working'}); watch()
    ok('three run, in the order they started', [t['name'] for t in tiles()] == ['Garden planner', 'Home budget', 'Recipe box', 'New attack'], tiles())

    # ---------- what needs you, on each ----------
    Q = [{'id': 'mcp:th-ga2', 'env': 'env-1', 'title': 'x', 'status': 'waiting', 'folder': FOLDERS['garden'], 'model': 'claude-opus-5-6', 'updated': 0, 'created': 0, 'pending': 1,
          'asks': [{'request': 'r', 'questions': [{'id': 'a', 'header': '', 'question': 'Which file format?', 'options': []}, {'id': 'b', 'header': '', 'question': 'And its name?', 'options': []}]}]}]
    view('ga', 'Garden planner', 'garden', {'ga1': {'state': 'merged', 'version': '1.0.1'}, 'ga2': 'waiting', 'ga3': {'state': 'stopped', 'why': 'API Error: 529 Overloaded'}})
    view('bu', 'Home budget', 'budget', {'bu1': 'merging', 'bu2': 'working'}, merge={'thread': 'mcp:mg-bu', 'state': 'merging', 'current': 'bu1'})
    watch(Q)
    t = {x['name']: x for x in tiles()}
    ok('each tile says how many of its tasks need you, with a red mark, or what it is at (A2)', (t['Garden planner']['say'], t['Garden planner']['dot'], t['Garden planner']['n']) == ('2 tasks need you', True, '1/3')
       and (t['Home budget']['say'], t['Home budget']['dot'], t['Home budget']['n']) == ('Merging, 1 at work', False, '0/2') and t['Recipe box']['say'] == '1 at work', t)
    ok('with no list of them gathered at the top (his "this entire section is not needed")', ev("() => document.querySelector('.atk-tiles').nextElementSibling.classList.contains('atk-lead')"))
    ok('the button adds them together, its red dot for any of them (M1, row 3)', btn()['on'] and btn()['n'] == '1/6' and btn()['dot'], btn())
    ok('pointing at it lists each', btn()['title'] == '3 attacks running.\nGarden planner: waiting on you, 1 of 3 merged\nHome budget: merging, 0 of 2 merged\nRecipe box: working, 0 of 1 merged', btn()['title'])
    pg.click('#atkClose'); pg.wait_for_timeout(100); ev("() => Attack.open()"); pg.wait_for_timeout(200)
    ok('opening it shows the one that needs you first', shown() == 'Garden planner', tiles())
    pic = ev("""() => { const t = document.querySelector('.atk-t'), c = t.querySelector('.atk-t-pic canvas'), a = t.getBoundingClientRect(), r = c.getBoundingClientRect(), x = t.querySelector('.atk-t-text').getBoundingClientRect(), box = t.querySelector('.atk-t-pic').getBoundingClientRect();
      return { left: r.left < a.left, top: r.height > a.height, foot: r.bottom > a.bottom, free: Math.round(x.left - r.right), cut: [Math.round(box.left - a.left), Math.round(box.right - a.right)], twice: c.width === 256 }; }""")
    ok('the building fills the tile\'s end, cut by the tile\'s own edge and by nothing on its right (his note on A1)', pic['left'] and pic['top'] and pic['foot'] and pic['free'] >= 4 and pic['cut'] == [0, 0] and pic['twice'], pic)
    pg.mouse.move(1400, 900); pg.screenshot(path=str(SHOTS / 'test118_tiles.png'))
    ok('its leader says where its own attack stands', 'We need you on two tasks' in text('#atkLeadLine'), text('#atkLeadLine'))
    ok('its rows are its own', sorted(texts('.atk-row:not(.atk-last) .atk-row-title')) == sorted(G) and 'Which file format?' in text('.atk-row[data-row="ga2"]'))

    # ---------- what is pressed in one leaves the others alone ----------
    pg.click('[data-key="stop"]'); pg.wait_for_timeout(100); ok('(Stop asks first)', has('.atk-sure'))
    tile('Home budget'); pg.wait_for_timeout(150)
    ok('a question open in one is not asked of another', shown() == 'Home budget' and not has('.atk-sure') and has('.atk-stop'))
    tile('Garden planner'); pg.wait_for_timeout(100); ok('and is put away', not has('.atk-sure'))
    pg.click('[data-key="go-ga3"]'); pg.wait_for_timeout(200)
    g = files('^t3/go-')
    ok('Carry on names its own attack', len(g) == 1 and (g[0]['attack'], g[0]['key']) == ('ga', 'ga3') and text('.atk-row[data-row="ga3"] .atk-state') == 'Going on', g)
    ok('and its tile counts what is left', tiles()[0]['say'] == '1 task needs you', tiles()[0])
    tile('Home budget'); pg.wait_for_timeout(100); pg.click('[data-key="stop"]'); pg.click('[data-key="sure-stop"]'); pg.wait_for_timeout(250)
    s = files('^t3/let-')
    ok('Stop asks for that attack alone', len(s) == 1 and (s[0]['do'], s[0]['attack']) == ('stop', 'bu') and tiles()[1]['say'] == 'Stopping' and tiles()[2]['say'] == '1 at work', tiles())
    pg.keyboard.press('Tab'); ev("() => document.querySelector('.atk-t').focus()"); pg.keyboard.press('ArrowRight')
    ok('the arrow keys go from tile to tile', ev("() => document.activeElement.dataset.key") == 'tile-bu', ev("() => document.activeElement.dataset.key"))
    pg.keyboard.press('ArrowRight'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok('and Enter shows one, the focus staying on its tile', shown() == 'Recipe box' and ev("() => document.activeElement.dataset.key") == 'tile-' + rb)

    # ---------- the attacked buildings' cards ----------
    c = on_card('garden')
    ok('an attacked building\'s card has a button saying what its own attack is at', c == {'say': '1 task needs you', 'n': '1/3', 'dot': True}, c)
    pg.screenshot(path=str(SHOTS / 'test118_card.png'))
    ok('a building that is not under attack has none, the city hall as any', on_card('hall') is None and on_card('shed') is None)
    ev("(id) => MapView.select(id)", ID['garden']); pg.wait_for_timeout(300)
    view('ga', 'Garden planner', 'garden', {'ga1': {'state': 'merged', 'version': '1.0.1'}, 'ga2': 'working', 'ga3': 'working'}); view('bu', 'Home budget', 'budget', {'bu1': 'working', 'bu2': 'working'}); watch()
    ok('and it follows the watcher while it is open', card() == {'say': '2 at work', 'n': '1/3', 'dot': False}, card())
    pg.click('#bAttack'); pg.wait_for_timeout(250)
    ok('it opens the panel on that building\'s attack', ev("() => Attack.shown()") and shown() == 'Garden planner', tiles())
    ev("() => MapView.deselect()"); tile('Recipe box'); pg.wait_for_timeout(150)

    # ---------- on the map ----------
    ev("() => { DB.city.drones = true; Traffic.setOn && Traffic.setOn(true); }"); pg.wait_for_timeout(1600)
    dr = ev("""(ids) => { const s = Traffic._state(); return Object.fromEntries(ids.map(id => { const p = getProject(id), k = p.plot.u + ',' + p.plot.v; return [p.name, [s.cdrones.filter(d => d.plot === k && !d.leaving).length, s.pdrones.filter(d => d.key === 'atk:' + k && !d.leaving).length]]; })); }""", [ID['garden'], ID['budget'], ID['recipes'], ID['shed']])
    ok('each attacked building has its own drones: four of the crew, and two Copters a task', dr == {'Garden planner': [4, 6], 'Home budget': [4, 4], 'Recipe box': [4, 2], 'Garden shed': [0, 0]}, dr)

    # ---------- one is over while the others run ----------
    ev("() => Attack.open()"); pg.wait_for_timeout(200)
    ok('with none that needs you it shows the one looked at last', shown() == 'Recipe box', tiles())
    now = ev('() => Date.now()'); party = "(id) => { const p = getProject(id); return Traffic._state().parties.has(p.plot.u + ',' + p.plot.v); }"
    view('ga', 'Garden planner', 'garden', {'ga1': {'state': 'merged', 'version': '1.0.1'}, 'ga2': {'state': 'merged', 'version': '1.0.2'}, 'ga3': {'state': 'merged', 'version': '1.0.3'}}, state='finished', ended=now, pushed=True); watch(); pg.wait_for_timeout(300)
    t = tiles()[0]
    ok('one that is over keeps its tile, with a tick, the others going on (M1, row 2)', (t['name'], t['say'], t['n'], t['on']) == ('Garden planner', 'Over, 3 merged', '', False) and shown() == 'Recipe box' and 'The attack on Garden planner is over: 3 tasks merged and pushed.' in toast(), (tiles(), toast()))
    ok('its street party is at its own building', ev(party, ID['garden']) and not ev(party, ID['budget']))
    ok('the button counts those still running', btn()['on'] and btn()['n'] == '0/3' and not btn()['over'], btn())
    ok('it can be attacked again', ev("() => { document.querySelector('.atk-t.t-new').click(); return !document.querySelector('.atk-bld-on[data-key=\"b-%s\"]'); }" % ID['garden']))
    ok('and is not among Past attacks before you looked at it', not any('Garden planner' in x for x in texts('.atk-past .atk-past-item')), texts('.atk-past .atk-past-item'))
    tile('Garden planner'); pg.wait_for_timeout(200)
    ok('looked at: what it came to, its leader saying it', (texts('.atk-row-title'), texts('.atk-state')) == (G[:3], ['Merged, 1.0.1', 'Merged, 1.0.2', 'Merged, 1.0.3']) and text('#atkLeadLine') == 'Done: three merged and pushed. Party\u2019s on!' and not has('.atk-pick'), (texts('.atk-row-title'), texts('.atk-state'), text('#atkLeadLine')))
    pg.mouse.move(1400, 900); pg.screenshot(path=str(SHOTS / 'test118_over.png'))
    tile('New attack'); pg.wait_for_timeout(200)
    ok('then its tile goes, and it is in Past attacks', [x['name'] for x in tiles()] == ['Home budget', 'Recipe box', 'New attack'] and 'Garden planner' in (texts('.atk-past .atk-past-item') or [''])[0], (tiles(), texts('.atk-past .atk-past-item')))
    pg.screenshot(path=str(SHOTS / 'test118_new.png'))

    # ---------- the next wave goes on in it, and the last ones end ----------
    ev("(id) => { const a = getProject(id).attacks.at(-1); a.auto = true; a.waves = [{ id: a.id, n: 1, name: 'First half', at: a.at }, { id: 'bv', n: 2, name: 'Second half', tasks: [{ id: 'none', key: 'bv1', title: 'Yearly view', branch: 'attack/x-bv1', ra: '' }] }]; for (const t of a.tasks) t.w = a.id; }", ID['budget'])
    tile('Home budget'); view('bu', 'Home budget', 'budget', {'bu1': 'merged', 'bu2': 'merged'}, state='finished', ended=now, pushed=True); view('bv', 'Home budget', 'budget', {'bv1': 'working'}); watch()
    ok('the wave that started by itself goes on in the same attack and tile, the one before folded', shown() == 'Home budget' and texts('.atk-row:not(.atk-last) .atk-row-title') == ['Yearly view'] and [x['say'] for x in tiles() if x['name'] == 'Home budget'] == ['Wave 2 of 2, at work'], tiles())
    ev("() => Attack.close()")
    view('bv', 'Home budget', 'budget', {'bv1': 'merged'}, state='finished', ended=now + 10, pushed=True); view(rb, 'Recipe box', 'recipes', {k: 'merged'}, state='finished', ended=now + 20, pushed=False); watch()
    ok('with none left running, the button has its tick for those not looked at', btn()['over'] and not btn()['on'] and btn()['n'] == '4/4' and btn()['title'].startswith('2 attacks are over. Open it to see.\n'), btn())
    ev("() => Attack.open()"); pg.wait_for_timeout(200)
    ok('opening it shows the last that ended', shown() == 'Recipe box' and text('.atk-t.on .atk-t-say') == 'Over, 1 merged', tiles())
    for x in ('bu',): ev("(id) => document.querySelector('[data-key=\"tile-' + id + '\"]').click()", x); pg.wait_for_timeout(120)
    tile('New attack'); pg.wait_for_timeout(150)
    ok('all looked at: no tiles, no tick, all in Past attacks', not tiles() and not btn()['over'] and btn()['n'] == '' and len(texts('.atk-past .atk-past-item')) == 3 and any('Home budget' in x and x.endswith('3 merged and pushed') for x in texts('.atk-past .atk-past-item')), (tiles(), btn()))
    # ---------- one that ends while a task covers the panel ----------
    T = record('gc', 'garden', 1, 3); view('gc', 'Garden planner', 'garden', {'gc1': 'working'}); watch()
    ok('one that comes from elsewhere does not take the place of New attack while you are in it', shown() == 'New attack', tiles())
    ev("() => { Attack.close(); Attack.open(); }"); pg.wait_for_timeout(200)
    pg.click(f'.atk-row-title:has-text("{T[0]}")'); pg.wait_for_timeout(300)
    view('gc', 'Garden planner', 'garden', {'gc1': 'merged'}, state='finished', ended=ev('() => Date.now() + 5'), pushed=True); watch()
    ok('one that ends while a task covers the panel is not looked at yet', ev("() => FullView.isOpen()") and btn()['over'], btn())
    ev("() => FullView.close()"); pg.wait_for_timeout(250)
    ok('and is once the panel is back in view', shown() == 'Garden planner' and text('.atk-t.on .atk-t-say') == 'Over, 1 merged' and not btn()['over'], (tiles(), btn()))
    ev("() => Attack.close()")

    # ---------- after a reload ----------
    pg.reload(); pg.wait_for_timeout(2200)
    ok('and it stays so after a reload', not btn()['over'] and btn()['n'] == '', btn())
    ev("() => localStorage.setItem('nullovation-city:attackSeen', 'ga')"); pg.reload(); pg.wait_for_timeout(2200); until(pg, lambda: btn()['over'])
    ok('what an older city kept, the last one\'s id, is read as it was meant: the ones after it are not looked at yet', btn()['over'] and btn()['n'] == '5/5', btn())

    # ---------- a small window ----------
    record('gz', 'garden', 1, 2); view('gz', 'Garden planner', 'garden', {'gz1': 'waiting'}); pg.set_viewport_size({'width': 1000, 'height': 800}); ev("() => Attack.open()"); pg.wait_for_timeout(300)
    w = ev("() => { const v = document.querySelector('#attackView'), r = [...document.querySelectorAll('.atk-t')].map(t => t.getBoundingClientRect()), b = v.getBoundingClientRect(); return { side: v.scrollWidth <= v.clientWidth, in: r.every(x => x.left >= b.left && x.right <= b.right) }; }")
    ok('on a small window the tiles stay inside the panel', w == {'side': True, 'in': True}, w)
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
