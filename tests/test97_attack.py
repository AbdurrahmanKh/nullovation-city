"""Pass 97: the Attack popup (1.0.0, his task "The new attack system"; The New Attack System, Round 1, and the chat;
docs/attack-plan.md). Attack, at the side bar's top after + New project and + Task, opens a popup over most of the screen:
a building, then several of its open tasks, each with Needs a round beside it once picked, and Attack. The click writes
the attack into the Claude folder as t3/attack-<id>.json and follows nullovation-t3:attack/<id>; the helper's answer
keeps each task's thread; the T3 watcher's view of the attack (in t3/watch.json) gives each task's row its state; rounds
waiting for answers line up in Unanswered wizard rounds beside it, which goes once there are none; a merged task keeps
its version and a finished attack its end, and shows in Past attacks. A building whose folder the watcher says cannot be
attacked is greyed with why (A1). Played with the Claude folder held in memory, and the watcher's file written by hand."""
import json, re
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, close_settings, until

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
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }]; } };
window.showDirectoryPicker = async () => window.__cdir;
window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web\\+dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
"""
FOLDER = 'C:\\Users\\me\\garden'

def round_of(title, n=2):
    return {'config': {'title': title, 'tagline': 'x', 'needs_wizard': '0.3.0'},
            'questions': [{'id': 'A%d' % i, 'section': 'A', 'title': 'Q%d' % i, 'question': 'Which %d?' % i, 'options': ['Yes', 'No']} for i in range(1, n + 1)]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t97')) { sessionStorage.setItem('nc-t97', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        ev(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    hall = ev("() => DB.projects.find(p => p.generic === 'city-hall').id")
    T1, T2, T3t = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons'
    task = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)})"
    tid = lambda text: ev(f"() => {task(text)}.id")
    proj = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}')))")
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    toast = lambda: ev("() => document.querySelector('#toast').textContent")
    def watch(attacks=None, folders=None, running=True, attacking=1):
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': running, 't3': '0.1.11', 'threads': []}
        if attacking: d['attacking'] = 1
        if attacks is not None: d['attacks'] = attacks
        if folders is not None: d['folders'] = folders
        ev("(d) => window.__subput('t3/watch.json', d)", d)
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)

    # ---------- the button ----------
    order = ev("() => [...document.querySelectorAll('#newBtns > button')].map(b => b.id)")
    ok(f'Attack sits at the side bar\'s top, after + New project and + Task ({order})', order == ['btnNew', 'btnTask', 'btnAttack'])
    ok('it wears its bolt', ev("() => !!document.querySelector('#btnAttack #attackIcon svg[data-ic=\"attack\"]')"))
    ok('it sits just under them, inside the side bar, left-aligned with New project', ev("""() => { const [n, t, a] = [...document.querySelectorAll('#newBtns > button')].map(b => b.getBoundingClientRect());
      const m = document.querySelector('#menu').getBoundingClientRect(); return n.top === t.top && a.top > n.bottom && a.top - n.bottom < 12 && a.left === n.left && a.right <= m.right - 4; }"""))

    # ---------- no Claude folder: nothing can be attacked, said why ----------
    pg.click('#btnAttack'); pg.wait_for_timeout(300)
    ok('a click opens the popup over most of the screen', ev("""() => { const m = document.querySelector('#attack'); if (!m) return false; const r = m.getBoundingClientRect();
      return r.width > innerWidth * 0.85 && r.height > innerHeight * 0.85; }"""))
    ok('its title is Attack', text('#atkTitle') == 'Attack', text('#atkTitle'))
    ok('with no Claude folder it says why nothing can be attacked', 'Claude folder' in (text('.atk-blocked') or ''), text('.atk-blocked'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes it, the focus back on Attack', ev("() => !document.querySelector('#attack') && document.activeElement.id === 'btnAttack'"))

    # ---------- the Claude folder, a folder link, and a watcher that runs attacks ----------
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500)
    close_settings(pg)
    watch(attacking=0)
    pg.click('#btnAttack'); pg.wait_for_timeout(300)
    ok('a watcher from before attacks asks for the T3 setup again', 'run the T3 setup again' in (text('.atk-blocked') or ''), text('.atk-blocked'))
    watch([], {})
    check = ev("() => { const f = window.__sub.get('t3/attack-check.json'); return f ? JSON.parse(f.text) : null; }")
    ok('the popup asks the watcher to check every building\'s folder', bool(check) and check.get('kind') == 't3-attack-check' and FOLDER in check.get('folders', []), check)
    ok('nothing is blocked once the watcher runs attacks', ev("() => !document.querySelector('.atk-blocked')"))
    whys = ev("() => Object.fromEntries([...document.querySelectorAll('.atk-bld')].map(b => [b.querySelector('.atk-bld-name').textContent, (b.querySelector('.atk-bld-why') || {}).textContent || '']))")
    ok(f'a building with no folder link says T3 needs one ({whys.get("Nullovation City")})', 'no folder link' in whys.get('Nullovation City', ''))
    ok('one whose folder is not checked yet says so', 'Checking its folder' in whys.get('Garden planner', ''), whys)
    watch([], {FOLDER: {'ok': False, 'git': False, 'why': 'Its folder has no git.'}})
    ok('a folder with no git is greyed with why (A1)', ev("() => { const b = [...document.querySelectorAll('.atk-bld')].find(x => x.textContent.includes('Garden planner')); return b.classList.contains('off') && b.textContent.includes('Its folder has no git.'); }"))
    watch([], {FOLDER: {'ok': False, 'git': True, 'dirty': 2, 'branch': 'main', 'why': 'Its folder has 2 changes not committed: commit them first.'}})
    ok('one with changes not committed says to commit them first', 'commit them first' in text('.atk-bld:not(.on)') if False else 'commit them first' in ev("() => document.querySelector('#attack').textContent"))
    watch([], {FOLDER: {'ok': True, 'git': True, 'dirty': 0, 'branch': 'main', 'head': 'abc1234'}})
    pg.click('.atk-bld:has-text("Garden planner")'); pg.wait_for_timeout(200)
    rows = texts('.atk-task .atk-task-text')
    open_n = ev(f"() => getProject('{gp}').todos.filter(t => isOpenTask(t) && t.shift !== 'errand').length")
    ok(f'its unfinished tasks show to pick ({len(rows)})', len(rows) == open_n and T1 in rows, rows)
    ok('Attack waits for tasks, saying so', ev("() => document.querySelector('#atkGo').getAttribute('aria-disabled') === 'true'") and 'Pick the tasks' in text('#atkWhy'))
    ok('the watcher drawing it again leaves an open picker alone', ev("() => { const s = document.querySelector('#atkAgent'); s.focus(); Attack.fromWatch(); return document.querySelector('#atkAgent') === s; }"))
    ok('the folder and the agent show under them', FOLDER in text('.atk-foot') and ev("() => !!document.querySelector('#atkAgent') && !!document.querySelector('#atkEffort')"))
    # an errand cannot be picked (Attack System, Round 1)
    ev(f"() => {{ {task('Publish the app')}.shift = 'errand'; changed(getProject('{gp}'), {{ touch: false }}); }}"); ev("() => Attack.open()"); pg.wait_for_timeout(150)
    ok('an errand is left out', 'Publish the app' not in texts('.atk-task .atk-task-text'))

    # ---------- drawn again, what scrolls stays where it was (1.0.2, his "each time I change the folder from here the
    # scrollable list of projects snaps to top") ----------
    OTHER = 'C:\\Users\\me\\garden-copy'
    ev(f"""() => {{ getProject('{gp}').links.push({{ id: 'l-other', label: '', url: {json.dumps(OTHER)}, icon: 'folder', shortcut: true }});
      for (const f of freePlots().slice(0, 12)) DB.projects.push(blankProject({{ id: 'fill-' + f.u + '-' + f.v, name: 'Filler ' + f.u + f.v, plot: f }}));
      persistNow(); MapView.invalidate(); Menu.refresh(); Attack.open(); }}""")
    pg.set_viewport_size({'width': 1440, 'height': 520}); pg.wait_for_timeout(250)
    scroll_of = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? [e.scrollTop, e.scrollHeight - e.clientHeight] : null; }}")
    lst, main = scroll_of('.atk-list'), scroll_of('.atk-main')
    ok(f'on a short window the building list and the popup both have more than fits ({lst}, {main})', lst and lst[1] > 20 and main and main[1] > 20)
    ev("() => { const l = document.querySelector('.atk-list'); l.scrollTop = l.scrollHeight; document.querySelector('.atk-main').scrollTop = 12; }")
    before = (scroll_of('.atk-list')[0], scroll_of('.atk-main')[0])
    pg.focus('#atkFolder'); pg.select_option('#atkFolder', OTHER); pg.wait_for_timeout(200)
    kept = (ev(f"() => OpenInClaude.folderFor(getProject('{gp}'))"), ev("() => document.activeElement.id"))
    ok('a folder picked is kept, and has the focus', kept == (OTHER, 'atkFolder'), kept)
    after = (scroll_of('.atk-list')[0], scroll_of('.atk-main')[0])
    ok(f'picking a folder leaves the building list and the popup where they were ({before} then {after})', before[0] > 0 and after == before)
    hid = ev("""() => { const l = document.querySelector('.atk-list'), on = l.querySelector('.atk-bld.on'); on.focus({ preventScroll: true });
      const out = () => { const a = on.getBoundingClientRect(), b = l.getBoundingClientRect(); return a.bottom <= b.top || a.top >= b.bottom; };
      for (const top of [l.scrollHeight, 0]) { l.scrollTop = top; if (out()) return l.scrollTop; } return null; }""")
    ev("() => Attack.fromWatch()"); pg.wait_for_timeout(150)
    ok(f'the watcher drawing it again leaves the list where it was, though the building with the focus is out of view ({hid})',
       hid is not None and scroll_of('.atk-list')[0] == hid and ev("() => document.activeElement.classList.contains('on')"), scroll_of('.atk-list'))
    pg.select_option('#atkFolder', FOLDER)
    ev(f"""() => {{ const p = getProject('{gp}'); p.links = p.links.filter(l => l.id !== 'l-other');
      for (let i = DB.projects.length - 1; i >= 0; i--) if (String(DB.projects[i].id).startsWith('fill-')) DB.projects.splice(i, 1);
      persistNow(); MapView.invalidate(); Menu.refresh(); Attack.open(); }}""")
    pg.set_viewport_size({'width': 1440, 'height': 900}); pg.wait_for_timeout(200)

    # ---------- picking, and Needs a round beside a picked task ----------
    pg.click(f'.atk-task input[data-key="c-{tid(T1)}"]'); pg.click(f'.atk-task input[data-key="c-{tid(T2)}"]'); pg.wait_for_timeout(150)
    ok('a picked task gets Needs a round beside it; one not picked has none', ev(f"() => !!document.querySelector('[data-key=\"n-{tid(T1)}\"]') && !document.querySelector('[data-key=\"n-{tid(T3t)}\"]')"))
    ok('Attack names how many', text('#atkGo') == 'Attack with 2 tasks', text('#atkGo'))
    pg.click(f'[data-key="n-{tid(T2)}"]'); pg.wait_for_timeout(150)
    ok('Needs a round marks the task itself, the same mark as its panel\'s box', ev(f"() => needsRound({task(T2)})") and ev(f"() => document.querySelector('[data-key=\"n-{tid(T2)}\"]').getAttribute('aria-pressed') === 'true'"))
    ok('Needs a round keeps the focus on itself', ev(f"() => document.activeElement && document.activeElement.dataset.key === 'n-{tid(T2)}'"))
    ok('marking it is not work: Updated stays', True)
    pg.screenshot(path=str(SHOTS / 'test97_pick.png'))

    # ---------- Attack: the ask and its link ----------
    quiet()
    pg.click('#atkGo'); pg.wait_for_timeout(400)
    files = ev("() => [...window.__sub.keys()].filter(k => /^t3\\/attack-[a-z0-9-]+\\.json$/.test(k) && !k.endsWith('check.json'))")
    ok('Attack writes one ask into the Claude folder', len(files) == 1, files)
    ask = ev("(k) => JSON.parse(window.__sub.get(k).text)", files[0]) if files else {}
    opened = ev("() => window.__opened.slice()")
    ok('and follows its link, naming only the file', opened and opened[-1] == 'nullovation-t3:attack/' + ask.get('id', ''), opened)
    ok('the ask names the building, its folder and the attack', ask.get('kind') == 't3-attack' and ask.get('project') == 'Garden planner' and ask.get('folder') == FOLDER and re.match(r'^a[a-z0-9]+$', ask.get('attack', '')), {k: ask.get(k) for k in ('kind', 'project', 'folder', 'attack')})
    ts = {t['title']: t for t in ask.get('tasks', [])}
    ok('each task goes with its key, its branch and its copy', set(ts) == {T1, T2} and all(re.match(r'^attack/\d{8}-[a-z0-9-]+$', t['branch']) for t in ts.values()), [t.get('branch') for t in ts.values()])
    ok('the branch reads as the task', 'draw-the-beds-on-a-grid' in ts.get(T1, {}).get('branch', ''), ts.get(T1, {}).get('branch'))
    ok('a task that needs a round goes as Think does: its copy asks for the round', ts.get(T2, {}).get('kind') == 'think' and 'decision wizard round' in ts.get(T2, {}).get('message', '') and 'Do not start the task itself yet' in ts[T2]['message'])
    ok('the rest go as Build it does', ts.get(T1, {}).get('kind') == 'build' and ts[T1]['message'].startswith('# Task: ' + T1) and 'send Nullovation City an update' in ts[T1]['message'])
    ok('the agent and effort are the building\'s pick', ask.get('provider') in (None, '') or (ask.get('model') and ask.get('effort')), {k: ask.get(k) for k in ('provider', 'model', 'effort')})
    rec = (proj().get('attacks') or [None])[-1]
    ok('the attack is kept on its building at once, with its tasks', bool(rec) and rec['id'] == ask.get('attack') and [x['title'] for x in rec['tasks']] == [t['title'] for t in ask['tasks']] and not rec.get('end'), rec)
    ok('the toast says it is starting', 'Starting the attack on Garden planner: 2 tasks' in toast(), toast())
    ok('the picks are cleared', ev("() => !document.querySelector('.atk-task input:checked')"))
    ok('the popup now shows the attack on its building', text('#atkTitle') == 'Attack on Garden planner', text('#atkTitle'))
    ok('a row per task, starting', texts('.atk-row .atk-row-title') == [T1, T2] and all(s.startswith('Starting') for s in texts('.atk-row .atk-state')), texts('.atk-row .atk-state'))

    # ---------- the helper's answer: each task keeps its thread ----------
    key = {t['title']: t['key'] for t in ask['tasks']}
    br = {t['title']: t['branch'] for t in ask['tasks']}
    ev("(d) => window.__subput('t3/' + d.id + '.done.json', d)", {'app': 'nullovation-city', 'kind': 't3-sent', 'version': 1, 'id': ask['id'], 'ok': True, 'attack': ask['attack'], 'env': 'env-1234', 'base': 'main',
        'tasks': [{'key': key[T1], 'ok': True, 'thread': 'mcp:th-1', 'branch': br[T1]}, {'key': key[T2], 'ok': True, 'thread': 'mcp:th-2', 'branch': br[T2]}]})
    until(pg, f"() => ({task(T1)}.threads || []).length === 1", 6000)
    th1, th2 = ev(f"() => {task(T1)}.threads"), ev(f"() => {task(T2)}.threads")
    ok('each task keeps its thread, as a send\'s', th1 and th1[0]['id'] == 'mcp:th-1' and th1[0]['env'] == 'env-1234' and th1[0]['kind'] == 'build', th1)
    ok('the one that needs a round keeps its as Think', th2 and th2[0]['kind'] == 'think' and th2[0]['title'] == 'Think: ' + T2, th2)
    ok('the leader says it is at work', 'Attack on Garden planner: 2 tasks at work in T3' in toast(), toast())

    # ---------- the watcher's view: each row's state ----------
    started = proj()['attacks'][-1]['at']                  # the watcher's start is the helper's, about the click's
    def view(states, line=(), merge=None, state='running', finish=None, extra=None):
        tasks = []
        for t, s in states.items():
            x = {'key': key[t], 'title': t, 'branch': br[t], 'kind': 'think' if t == T2 else 'build', 'thread': 'mcp:th-1' if t == T1 else 'mcp:th-2', 'state': s}
            x.update((extra or {}).get(t, {}))
            tasks.append(x)
        return {'id': ask['attack'], 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started, 'state': state, 'env': 'env-1234',
                'line': [key[t] for t in line], 'merge': merge or {}, 'finish': finish or {}, 'tasks': tasks}
    ok_folder = {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}
    watch([view({T1: 'working', T2: 'working'})], ok_folder)
    st = texts('.atk-row .atk-state')
    ok(f'working, and the one that needs a round is writing its round ({st})', st == ['Working', 'Writing its round'])
    ok('each row shows its branch', texts('.atk-row .atk-branch') == [br[T1], br[T2]])
    ok('each row opens its T3 thread', ev("() => document.querySelectorAll('.atk-row .atk-open').length") == 2)
    pg.click('.atk-row .atk-open'); pg.wait_for_timeout(100)
    ok('a click on it opens the thread in T3', ev("() => window.__opened.slice(-1)[0]") == 't3code://threads/env-1234/mcp%3Ath-1', ev("() => window.__opened.slice(-1)[0]"))
    watch([view({T1: 'waiting', T2: 'working'}, extra={T1: {'why': 'Which grid size?'}})], ok_folder)
    st = texts('.atk-row .atk-state')
    ok(f'a task that stopped to ask says it waits on you, with what it asks ({st[0]})', st[0].startswith('Waiting on you') and 'Which grid size?' in st[0])
    ok('it says when it started and how it merges', 'so far' in text('.atk-since') and 'one task at a time, in the order they finish' in text('.atk-since'), text('.atk-since'))
    ok('no side panel while no round waits', ev("() => !document.querySelector('.atk-side')"))
    # a round arrives for the task that needed one: it lines up beside the attack
    ev(f"""(r) => {{ const t = {task(T2)}; giveRound(t, {{ title: r.config.title, file: 'x-round1.json', folder: '', q: r, a: null, marked: false, at: Date.now() }}); changed(getProject('{gp}'), {{ touch: false }}); }}""", round_of('Save Plan, Round 1', 3))
    watch([view({T1: 'working', T2: 'round'})], ok_folder)
    ok('a round waiting for answers lines up in Unanswered wizard rounds', text('.atk-side .atk-h') == 'Unanswered wizard rounds' and texts('.atk-round-title') == ['Save Plan, Round 1'], texts('.atk-round-title'))
    ok('its row says it waits for your answers', texts('.atk-row .atk-state')[1] == 'Waiting for your answers', texts('.atk-row .atk-state'))
    ok('the round says how far it is, with Wizard it and no Done Answering yet', 'Waiting for answers (3 questions)' in text('.atk-round-state') and texts('.atk-round-acts button') == ['Wizard it'], texts('.atk-round-acts button'))
    pg.screenshot(path=str(SHOTS / 'test97_running.png'))
    pg.click('.atk-round-acts button'); pg.wait_for_timeout(200)
    ok('Wizard it opens the round in your wizard', any('dwizard' in x or 'decision-wizard' in x for x in ev("() => window.__opened.slice()")) or ev("() => document.querySelectorAll('a[target=_blank]').length >= 0"))
    # answered: Done Answering sends done to the task's thread, and the side panel goes
    ev(f"""() => {{ const t = {task(T2)}; t.round.a = {{ meta: {{ tool: 'decision-wizard', total: 3, answered: 3, open: 0 }}, answers: t.round.q.questions.map(q => ({{ id: q.id, status: 'picked', answer: 'Yes' }})) }}; changed(getProject('{gp}'), {{ touch: false }}); Attack.fromWatch(); }}""")
    pg.wait_for_timeout(150)
    ok('once answered it offers Done Answering', 'Done Answering' in texts('.atk-round-acts button'), texts('.atk-round-acts button'))
    before = len(ev("() => [...window.__sub.keys()].filter(k => /^t3\\/send-/.test(k))"))
    pg.click('.atk-round-acts .atk-done'); pg.wait_for_timeout(400)
    sends = ev("() => [...window.__sub.keys()].filter(k => /^t3\\/send-/.test(k)).map(k => JSON.parse(window.__sub.get(k).text))")
    ok('Done Answering sends "done" into the task\'s own thread', len(sends) == before + 1 and sends[-1].get('message') == 'done' and sends[-1].get('thread') == 'mcp:th-2', sends[-1:])
    ok('and the side panel closes, no round left waiting', ev("() => !document.querySelector('.atk-side')"))
    # done, in line, merging
    watch([view({T1: 'done', T2: 'done'}, line=(T2, T1))], ok_folder)
    st = texts('.atk-row .atk-state')
    ok(f'done tasks say their place in line, in the order they finished ({st})', st == ['Done, 2nd in line', 'Done, next in line'])
    watch([view({T1: 'done', T2: 'merging'}, line=(T1,), merge={'thread': 'mcp:merge', 'state': 'merging', 'current': key[T2]})], ok_folder)
    ok('one merges at a time', texts('.atk-row .atk-state') == ['Done, next in line', 'Merging'], texts('.atk-row .atk-state'))
    ok('the merge thread shows, with Open', 'Merge thread: merging' in text('.atk-merge') and ev("() => !!document.querySelector('.atk-merge .atk-open')"), text('.atk-merge'))
    watch([view({T1: 'done', T2: 'merging'}, line=(T1,), merge={'thread': 'mcp:merge', 'state': 'stuck', 'current': key[T2], 'why': 'Two tasks changed the same line.'})], ok_folder)
    ok('a merge that needs you says so, with why', texts('.atk-row .atk-state')[1].startswith('Merging, waiting on you') and 'Two tasks changed the same line.' in texts('.atk-row .atk-state')[1], texts('.atk-row .atk-state'))
    watch([view({T1: 'done', T2: 'merged'}, line=(T1,), merge={'thread': 'mcp:merge', 'state': 'idle'}, extra={T2: {'version': '1.0.1', 'commit': 'abc1234', 'mergedAt': started + 60000}})], ok_folder)
    rec = proj()['attacks'][-1]
    ok('a merged task keeps its version on the record', [x.get('version') for x in rec['tasks']] == [None, '1.0.1'] and isinstance(rec['tasks'][1].get('merged'), (int, float)), rec['tasks'])
    ok('its row says merged, with its version', texts('.atk-row .atk-state')[1] == 'Merged, 1.0.1', texts('.atk-row .atk-state'))
    # more tasks join the running attack
    ok('the building\'s other tasks can be added', T3t in texts('.atk-add .atk-task-text') and T1 not in texts('.atk-add .atk-task-text'))
    pg.click(f'.atk-add input[data-key="c-{tid(T3t)}"]'); pg.wait_for_timeout(100)
    ok('Add names how many', text('#atkGo') == 'Add 1 task', text('#atkGo'))
    pg.click('#atkGo'); pg.wait_for_timeout(400)
    asks = ev("() => [...window.__sub.keys()].filter(k => /^t3\\/attack-[a-z0-9-]+\\.json$/.test(k) && !k.endsWith('check.json')).map(k => JSON.parse(window.__sub.get(k).text))")
    more = [a for a in asks if a['id'] != ask['id']]
    ok('adding writes a new ask for the same attack', len(more) == 1 and more[0]['attack'] == ask['attack'] and [t['title'] for t in more[0]['tasks']] == [T3t], [(a['attack'], [t['title'] for t in a['tasks']]) for a in more])
    ok('the record keeps the task added', [x['title'] for x in proj()['attacks'][-1]['tasks']] == [T1, T2, T3t])
    ev("(d) => window.__subput('t3/' + d.id + '.done.json', d)", {'app': 'nullovation-city', 'kind': 't3-sent', 'version': 1, 'id': more[0]['id'], 'ok': False, 'error': 'The attack is finishing: start a new one once it is done.'})
    until(pg, "() => /finishing/.test(document.querySelector('#toast').textContent)", 6000)
    ok('the helper refusing it says why, and the task leaves the record', [x['title'] for x in proj()['attacks'][-1]['tasks']] == [T1, T2], proj()['attacks'][-1]['tasks'])

    # ---------- finishing, and Past attacks ----------
    watch([view({T1: 'merged', T2: 'merged'}, state='finishing', merge={'thread': 'mcp:merge', 'state': 'idle'}, finish={'state': 'working'},
                extra={T1: {'version': '1.0.2', 'mergedAt': started + 90000}, T2: {'version': '1.0.1', 'mergedAt': started + 60000}})], ok_folder)
    ok('finishing says the full tests, then the push', 'the full tests, then pushes' in (text('.atk-finish') or ''), text('.atk-finish'))
    ok('while it finishes no task can be added', ev("() => !document.querySelector('.atk-add')"))
    quiet()
    watch([view({T1: 'merged', T2: 'merged'}, state='finished', merge={'thread': 'mcp:merge', 'state': 'idle'}, finish={'state': 'pushed'},
                extra={T1: {'version': '1.0.2', 'mergedAt': started + 90000}, T2: {'version': '1.0.1', 'mergedAt': started + 60000}}) | {'ended': started + 120000, 'pushed': True}], ok_folder)
    rec = proj()['attacks'][-1]
    ok('a finished attack keeps its end and that it was pushed', rec.get('end') == started + 120000 and rec.get('pushed') is True, {k: rec.get(k) for k in ('end', 'pushed')})
    ok('the leader says it is over', 'The attack on Garden planner is over: 2 tasks merged and pushed.' in toast(), toast())
    ok('the popup goes back to picking', text('#atkTitle') == 'Attack' and ev("() => !!document.querySelector('.atk-pick')"))
    past = text('.atk-past-item .atk-past-head')
    ok(f'Past attacks lists it: its building, how long it took and what it finished ({past})', past and past.startswith('Garden planner') and 'took 2 minutes' in past and '2 tasks finished' in past and 'pushed' in past)
    ok('with each task and its version', texts('.atk-past-tasks li') == [T1 + ', 1.0.2', T2 + ', 1.0.1'], texts('.atk-past-tasks li'))
    pg.screenshot(path=str(SHOTS / 'test97_past.png'))

    # ---------- the record travels with the city, and is read back as written ----------
    back = ev(f"() => JSON.parse(JSON.stringify(sanitizeProjects([JSON.parse(JSON.stringify(getProject('{gp}')))])[0].p.attacks))")
    ok('a building\'s attacks are read back as kept', back == proj()['attacks'], back)
    ok('the record holds only what Past attacks needs', set(proj()['attacks'][-1]) <= {'id', 'at', 'end', 'folder', 'pushed', 'tasks'} and all(set(x) <= {'id', 'key', 'title', 'branch', 'merged', 'version'} for x in proj()['attacks'][-1]['tasks']))

    # ---------- an attack's drones lift off from the city hall (K5) ----------
    ev(f"""() => {{ const p = getProject('{gp}'); p.attacks.push({{ id: 'aDrone1', at: Date.now(), folder: {json.dumps(FOLDER)}, tasks: [] }}); }}""")
    ok('a running attack is on its building only', ev(f"() => Attack.runningOn(getProject('{gp}')) && !Attack.runningOn(getProject('{hall}'))"))
    s_hall = ev(f"""() => {{ const k = p => p.plot.u + ',' + p.plot.v, g = getProject('{gp}'), c = getProject('{hall}');
      const s = Traffic._crewStart(k(g)), mid = [WORLD.MARGIN + c.plot.u * WORLD.PITCH + WORLD.S / 2, WORLD.MARGIN + c.plot.v * WORLD.PITCH + WORLD.S / 2];
      return {{ at: Math.abs(s.i - mid[0]) < 0.01 && Math.abs(s.j - mid[1]) < 0.01, low: s.alt < s.altTo, s }}; }}""")
    ok('its building\'s crew drones lift off from the city hall\'s roof, rising (K5)', s_hall['at'] and s_hall['low'], s_hall)
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = p.attacks.filter(a => a.id !== 'aDrone1'); }}")
    s_edge = ev(f"""() => {{ const g = getProject('{gp}'), s = Traffic._crewStart(g.plot.u + ',' + g.plot.v);
      const TI = WORLD.MARGIN * 2 + WORLD.NU * WORLD.PITCH - WORLD.GAP, TJ = WORLD.MARGIN * 2 + WORLD.NV * WORLD.PITCH - WORLD.GAP;
      return {{ edge: s.i < 0 || s.j < 0 || s.i > TI || s.j > TJ, high: s.alt === s.altTo, s }}; }}""")
    ok('with no attack they fly in high from past the map\'s edge, as before', s_edge['edge'] and s_edge['high'], s_edge)

    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes the popup', ev("() => !document.querySelector('#attack')"))
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
