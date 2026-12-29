"""Pass 113: what goes together in an attack, and the model each task runs on (1.0.23, his task "Analyze an attack's tasks
before it starts, and suggest what goes together"; Better Attack System, Brainstorm 1 and Round 1). Analyze, beside
Attack, sends the picked tasks, or all of them, to Claude in T3, which reads them and builds nothing; the waves come
back through the inbox (attack-groups), show in the Attack panel in the milestones' place, in order, each with what to
test, and change nothing else in the project; a task that waits for another says so. Each task runs on a model and
effort of its own, picked by the analysis or by hand, before an attack and in a running one, and so do the merges. The
next wave starts by itself only with Auto start waves on, which is off; making and changing waves is test136's. The
skill's checker reads the change. Played with the Claude folder held in memory and the watcher's file written by hand;
what the helper does with it is test114's."""
import json, pathlib, re, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SHOTS, TEST_CITY, open_settings, close_settings, work_dir, large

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
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t113')) { sessionStorage.setItem('nc-t113', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    pg.wait_for_function("() => typeof News !== 'undefined'"); pg.evaluate("() => News._test.whole(true)")     # the news on the map's card too, to read it there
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
    ON = {'going': 1, 'letting': 1, 'using': 1, 'trying': 1, 'tuning': 1, 'reviewing': 1, 'several': 1, 'ultracode': 1, 'committing': 1, 'readFirst': 1, 'answering': 1, 'waving': 1, 'stopping': 1, 'chats': 1, 'env': 'env-1'}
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

    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); T3.keepAgent(p, 'claude-sonnet-5-6'); T3.keepEffort(p, 'high'); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    watch()

    # ---------- Analyze: what is read, and what Claude is asked ----------
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(250)
    reads = lambda: ev("() => document.querySelector('#atkAnalyze').title.split(', in T3')[0]")
    ok('beside Attack, Analyze, with no count in its name: it reads the tasks as one attack, never one by one', text('#atkAnalyze') == 'Analyze', text('#atkAnalyze'))
    ok('with none picked it reads every open task together, its tooltip saying so', reads() == 'Claude reads all 5 open tasks together', reads())
    ev(f"() => Attack._test.pick('{gp}', ['{ids[T1]}'])"); pg.wait_for_timeout(100)
    ok('one task has nothing to go with: it waits, its tooltip saying so', ev("() => document.querySelector('#atkAnalyze').getAttribute('aria-disabled')") == 'true' and 'two tasks or more' in ev("() => document.querySelector('#atkAnalyze').title"), text('#atkAnalyze'))
    ev("() => document.querySelector('#atkAnalyze').click()"); pg.wait_for_timeout(100)
    ok('and pressing it says why, and sends nothing', not files(r'^t3/send-') and text('#atkWhy').startswith('It takes two tasks or more'), text('#atkWhy'))
    ev(f"() => {{ const p = getProject('{gp}'); p.todos.find(t => t.id === '{ids[T5]}').shift = 'errand'; Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T2]}', '{ids[T3t]}']); }}"); pg.wait_for_timeout(100)
    ok('with tasks picked it reads those ("when I pick fewer tasks, I can analyze less")', text('#atkAnalyze') == 'Analyze' and reads() == 'Claude reads the 3 picked tasks together', reads())
    ev(f"() => Attack._test.pick('{gp}', [])"); pg.wait_for_timeout(100)
    ok('an errand is never read', reads() == 'Claude reads all 4 open tasks together', reads())
    ev(f"() => {{ delete getProject('{gp}').todos.find(t => t.id === '{ids[T5]}').shift; Attack.refresh(); }}")
    ev(f"() => {{ const p = getProject('{gp}'); p.todos.find(t => t.id === '{ids[T4]}').description = 'Water. '.repeat(4000); }}")
    before = ev(f"() => getProject('{gp}').updatedAt")
    pg.click('#atkAnalyze'); pg.wait_for_timeout(300)
    s = (files(r'^t3/send-') or [{}])[0]; m = s.get('message', '')
    ok('it goes to T3 as a send, in the building\'s folder, on the building\'s agent', s.get('folder') == FOLDER and s.get('title') == 'Attack analysis: Garden planner' and (s.get('model'), s.get('effort')) == ('claude-sonnet-5-6', 'high') and 'thread' not in s, {k: v for k, v in s.items() if k != 'message'})
    ok('it names the skill\'s file, to be read only then, and that nothing is built', m.startswith('# Attack analysis: Garden planner\nProject: Garden planner') and 'references/analysis.md' in m and 'change nothing in it, and start none of the tasks' in m, m[:600])
    ok('what counts is what the tasks are, not the files they change (his words)', 'not whether two of them change the same file' in m)
    ok('every task with its milestone and its description, one too long cut short and saying where the rest is', all('### ' + t in m for t in (T1, T2, T3t, T4, T5)) and 'Milestone: First release' in m and "the city's summary has the whole of it" in m, len(m))
    ok('the models T3 offers, strongest first, each with its efforts', re.search(r'- claude-fable-5-2 \(Fable 5\.2\): medium, high, xhigh, max\n- claude-opus-5-6', m) and 'ultrathink' not in m, m[m.find('## Models'):][:300])
    ok('and the change to send, by its name', '"do": "attack-groups"' in m and 'one attack-groups change' in m)
    answers('send', s, ok=True, thread='mcp:read-1', env='env-1', effort='high')
    ok('no task keeps its thread', not ev(f"() => getProject('{gp}').todos.some(t => (t.threads || []).length)"))
    watch(threads=[th('mcp:read-1', 'running')])
    ok('while Claude reads, the building is locked, saying so, its conversation one press away (test134 plays the rest of it)', (text('.atk-lock') or '').startswith('Claude is reading 5 tasks') and has('.atk-lock .atk-open') and not has('.atk-task'), text('.atk-lock'))
    ok('its leader says it too, and Analyze is Cancel', (text('#atkLeadLine') or '').startswith('Hands off, everyone. Claude is reading all five.') and text('#atkAnalyze') == 'Cancel', text('#atkLeadLine'))
    pg.click('.atk-lock .atk-open'); pg.wait_for_timeout(80)
    k = large(pg); ok('that opens its conversation', k == 't:mcp:read-1', k)
    watch(threads=[th('mcp:read-1', 'waiting', pending=1)])
    ok('asking you something, it says that', (text('.atk-lock') or '').startswith('Claude asks you something'), text('.atk-lock'))
    watch(threads=[th('mcp:read-1', 'idle', updated=ev('() => Date.now()') - 120000)])
    ok('its turn over with no waves, it says so, and Analyze can be pressed again', 'without sending any waves' in text('.atk-read') and text('#atkAnalyze') == 'Analyze' and ev("() => document.querySelector('#atkAnalyze').getAttribute('aria-disabled')") == 'false', text('.atk-read'))

    # ---------- the least Claude may pick (Minimum Allowed Model, Round 1) ----------
    least = lambda: ev("() => JSON.parse(JSON.stringify(DB.city.analyzeMin))")
    told = lambda: ev("() => Attack._test.told(getProject('" + gp + "'))")
    ok('beside Analyze, the least Claude may pick: every model, none on low (A1)', text('.atk-analyzes') == 'Analyzemay pickHaiku 5.5, Medium and up' and least() == {'model': '', 'effort': 'medium'}, (text('.atk-analyzes'), least()))
    ok('Claude is given no low, and the least by its name', ': low' not in m and 'claude-haiku-5-5 (Haiku 5.5): medium, high, xhigh, max' in m and 'the least I allow is Haiku 5.5, Medium.' in m, m[m.find('## Models'):][:500])
    pg.click('[data-key="ag-least"]'); pg.wait_for_timeout(120)
    ok('its list opens at the foot: the lightest model, the lowest effort, all to pick from', texts('.atk-foot .oc-col-head') == ['Lightest model', 'Lowest effort'] and texts('.atk-foot .oc-efforts .oc-folder-opt')[0] == 'Low' and focus() == 'al-m-claude-haiku-5-5', (texts('.atk-foot .oc-col-head'), focus()))
    pg.screenshot(path=str(SHOTS / 'test113_least.png'))
    pg.click('.atk-foot [data-agent="claude-sonnet-5-6"]'); pg.wait_for_timeout(120)
    ok('a model picked leaves it open for its effort', has('.atk-foot .atk-agents') and least()['model'] == 'claude-sonnet-5-6', least())
    pg.click('.atk-foot [data-effort="high"]'); pg.wait_for_timeout(120)
    ok('an effort picked closes it, the focus back beside Analyze', not has('.atk-foot .atk-agents') and focus() == 'ag-least' and text('[data-key="ag-least"]') == 'Sonnet 5.6, High and up', (focus(), text('[data-key="ag-least"]')))
    ok('Claude is then told of nothing lighter', 'claude-haiku' not in told() and 'claude-sonnet-5-6 (Sonnet 5.6): high, xhigh, max' in told() and 'the least I allow is Sonnet 5.6, High.' in told(), told()[:1500])
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'One', 'test': 'Try.', 'tasks': [{'task': T1, 'model': 'claude-haiku-5-5', 'effort': 'low'}, {'task': T2, 'model': 'claude-sonnet-5-6', 'effort': 'medium'}, {'task': T4, 'model': 'claude-opus-5-6', 'effort': 'max'}, {'task': T3t, 'model': 'claude-opus-5-6'}]}], 'merge': {'model': 'claude-haiku-5-5', 'effort': 'max'}}])
    ok('what Claude still picks under it is raised, the merges too, and what is over it stays', [row(t)['model'] for t in (T1, T2, T4, T3t)] == ['Sonnet 5.6, High', 'Sonnet 5.6, High', 'Opus 5.6, Max', 'Opus 5.6, High'] and text('.atk-model:nth-child(2)') == 'Merges:Sonnet 5.6, Max', ([row(t) for t in (T1, T2, T4, T3t)], text('.atk-model:nth-child(2)')))
    o = files(r'^t3/organize-')
    ok('the waves in, the city is done with the analysis: its conversation is asked to settle', [(x['settle'], x['unsettle'], x.get('stop')) for x in o] == [(['mcp:read-1'], [], None)], o)
    pg.click(f'[data-key="ag-{ids[T1]}"]'); pg.click('.atk-agents [data-agent="claude-haiku-5-5"]'); pg.click('.atk-agents [data-effort="low"]'); pg.wait_for_timeout(120)
    ok('he can pick whatever he wants, a low Haiku too', row(T1)['model'] == 'Haiku 5.5, Low' and row(T1)['own'], row(T1))
    ok('it is one for the whole city, kept in it and read back with care', ev("() => [sanitizeCity(DB.city).analyzeMin, sanitizeCity({ analyzeMin: { model: 'x y', effort: 'tiny' } }).analyzeMin, sanitizeCity({}).analyzeMin]")
       == [{'model': 'claude-sonnet-5-6', 'effort': 'high'}, {'model': '', 'effort': 'medium'}, {'model': '', 'effort': 'medium'}])
    ev(f"() => {{ DB.city.analyzeMin = {{ model: '', effort: 'medium' }}; const p = getProject('{gp}'), q = p.attackPlan.asked; p.attackPlan = {{ asked: {{ at: Date.now(), n: 5, thread: 'mcp:read-1', env: 'env-1' }} }}; Attack.refresh(); }}")

    # ---------- the waves come back ----------
    G = [{'name': 'Beds you can draw', 'test': 'Draw two beds and drag one across the grid.', 'tasks': [{'task': T1, 'model': 'claude-opus-5-6', 'effort': 'high'}, {'task': T4, 'model': 'claude-haiku-5-5', 'effort': 'low'}]},
         {'name': 'A plan you can keep', 'test': 'Save a plan, close the app and open it again.', 'tasks': [{'task': T2, 'after': [T1], 'why': 'it saves the beds it draws', 'model': 'claude-opus-5-5', 'effort': 'medium'}, {'task': T3t, 'after': [T1], 'why': 'the icons sit in the beds'}]},
         {'name': 'Out in the world', 'test': 'Open it on your phone.', 'tasks': [{'task': T5, 'after': [T2, T3t], 'why': 'there is nothing to show before'}, {'task': 'A task nobody has'}]}]
    inbox([{'do': 'attack-groups', 'groups': G, 'merge': {'model': 'claude-fable-5-2', 'effort': 'max'}}])
    ok('the same for a reading whose waves came with no thread named', sum(x['settle'] == ['mcp:read-1'] for x in files(r'^t3/organize-')) == 2, files(r'^t3/organize-'))
    heads = texts('.atk-wave-title')
    ok('the waves show in the milestones\' place, in order, numbered', heads == [g['name'] for g in G] and texts('.atk-wave .atk-g-n') == ['1', '2', '3'], heads)
    ok('each with what to test, in one sitting', texts('.atk-test') == ['To test: ' + g['test'] for g in G], texts('.atk-test'))
    ok('a task it names that is not here is left out', len(texts('.atk-task')) == 5)
    ok('they change nothing else in the project: its milestones and its tasks stay, and Updated too', ev(f"() => getProject('{gp}').milestones.map(m => m.name).join()") == 'First release,Launch' and ev(f"() => getProject('{gp}').updatedAt") == before)
    ok('the reading is over', not has('.atk-read') and 'asked' not in plan(), plan())
    ok('a task that waits says for what, and why', row(T2)['wait'] == 'Waits for ' + T1 + ': it saves the beds it draws.' and row(T1)['wait'] is None and row(T5)['wait'] == 'Waits for ' + T2 + ' and ' + T3t + ': there is nothing to show before.', (row(T2), row(T5)))
    ok('its leader says where to start', text('#atkLeadLine') == 'Claude sorted these into three waves. We start with \u201cBeds you can draw\u201d.', text('#atkLeadLine'))
    ok('each task wears the model picked for it', row(T1)['model'] == 'Opus 5.6, High' and row(T1)['own'] and row(T4)['model'] == 'Haiku 5.5, Medium', (row(T1), row(T4)))
    ok('one T3 no longer lists is the newest of its kind', row(T2)['model'] == 'Opus 5.6, Medium', row(T2))
    ok('one it picked none for wears nothing until picked', row(T3t)['model'] is None, row(T3t))
    ok('the merges run on the strongest', text('.atk-model:nth-child(2)') == 'Merges:Fable 5.2, Max', text('.atk-model:nth-child(2)'))
    pg.wait_for_timeout(1800)
    pg.screenshot(path=str(SHOTS / 'test113_groups.png'))

    # ---------- picking a wave ----------
    pg.click('[data-key="a-g1"]'); pg.wait_for_timeout(120)
    ok('one click picks a wave', text('#atkGo') == 'Attack wave 1' and ev("() => [...document.querySelectorAll('.atk-wave:first-child .atk-task .cb')].map(e => e.checked)") == [True, True], text('#atkGo'))
    pg.click(f'[data-key="c-{ids[T2]}"]'); pg.wait_for_timeout(120)
    ok('a task picked from the wave after, with the one it waits for, is as it should be, its wave coming later', not row(T2)['warn'] and text('#atkGo') == 'Attack in 2 waves' and text('.atk-wave:nth-child(2) .atk-ms-picked') == '1 picked', (row(T2), text('#atkGo')))
    pg.click('[data-key="a-g1"]'); pg.wait_for_timeout(120); ok('and in gold without it, since it would be built on nothing', row(T2)['warn'] and row(T2)['wait'] == 'Waits for ' + T1 + ': it saves the beds it draws.', row(T2)); pg.click('[data-key="a-g1"]'); pg.wait_for_timeout(100)
    pg.screenshot(path=str(SHOTS / 'test113_both.png'))
    pg.click(f'[data-key="c-{ids[T2]}"]')
    pg.click('[data-key="m-g2"]'); pg.wait_for_timeout(120)
    ok('a wave folds, the focus kept', len(texts('.atk-task')) == 3 and focus() == 'm-g2', (texts('.atk-task'), focus()))
    pg.click('[data-key="m-g2"]')
    pg.click('[data-key="by-ms"]'); pg.wait_for_timeout(120)
    ok('the milestones are one press away, a wait still said there', texts('.atk-msg .atk-ms-name') == ['First release', 'Launch'] and row(T2)['wait'] and focus() == 'by-ms', texts('.atk-msg .atk-ms-name'))
    pg.click('[data-key="by-waves"]')
    ev(f"() => {{ const p = getProject('{gp}'); p.todos.push(blankTodo ? {{ ...blankTodo('Say hello') }} : null); }}") if ev("() => typeof blankTodo === 'function'") else ev(f"() => {{ const p = getProject('{gp}'); p.todos.push({{ ...JSON.parse(JSON.stringify(p.todos[0])), id: 'thello', text: 'Say hello', description: '' }}); }}")
    ev("() => Attack.refresh()"); pg.wait_for_timeout(100)
    ok('a task added since is under them, in no wave, folded away', text('.atk-none-h') == 'In no wave1' and not has('.atk-none .atk-task'), texts('.atk-none'))
    pg.click('[data-key="loose"]'); pg.wait_for_timeout(100); ok('one press away', texts('.atk-none .atk-task-text') == ['Say hello'] and focus() == 'loose', texts('.atk-none')); pg.click('[data-key="loose"]')
    ev(f"() => {{ const p = getProject('{gp}'); p.todos = p.todos.filter(t => t.text !== 'Say hello'); Attack.refresh(); }}")

    # ---------- a model by hand ----------
    ev(f"() => Attack._test.pick('{gp}', ['{ids[T3t]}'])"); pg.wait_for_timeout(120)
    ok('a task picked with no model of its own says the attack\'s, quietly', row(T3t) and row(T3t)['model'] == 'Sonnet 5.6, High' and not row(T3t)['own'], row(T3t))
    pg.click(f'[data-key="ag-{ids[T3t]}"]'); pg.wait_for_timeout(120)
    ok('its list opens under the row: as the attack, then T3\'s models, the efforts greyed until one is picked', texts('.atk-agents .oc-col:first-child .oc-folder-opt') == ['As the attack', 'Claude Fable 5.2', 'Claude Opus 5.6', 'Claude Sonnet 5.6', 'Claude Haiku 5.5']
       and has('.atk-agents .oc-efforts.off') and focus() == 'al-m-', (texts('.atk-agents .oc-col:first-child .oc-folder-opt'), focus()))
    pg.keyboard.press('ArrowDown'); a1 = focus(); pg.keyboard.press('ArrowDown'); a2 = focus(); pg.keyboard.press('ArrowRight'); a3 = focus()
    ok('the arrow keys move in it', (a1, a2) == ('al-m-claude-fable-5-2', 'al-m-claude-opus-5-6') and a3.startswith('al-e-'), (a1, a2, a3))
    pg.click('.atk-agents [data-agent="claude-opus-5-6"]'); pg.wait_for_timeout(120)
    ok('a model picked keeps the list open for its effort, the focus on it', row(T3t)['model'] == 'Opus 5.6, High' and row(T3t)['own'] and has('.atk-agents') and focus() == 'al-m-claude-opus-5-6', (row(T3t), focus()))
    pg.screenshot(path=str(SHOTS / 'test113_model.png'))
    pg.click('.atk-agents [data-effort="max"]'); pg.wait_for_timeout(120)
    ok('an effort picked closes it, the focus back on the row', row(T3t)['model'] == 'Opus 5.6, Max' and not has('.atk-agents') and focus() == 'ag-' + ids[T3t], (row(T3t), focus()))
    ok('it is kept with the building, as his pick', plan()['agents'][ids[T3t]] == {'model': 'claude-opus-5-6', 'effort': 'max', 'own': True}, plan()['agents'])
    pg.click(f'[data-key="ag-{ids[T3t]}"]'); pg.keyboard.press('Escape'); pg.wait_for_timeout(120)
    ok('Esc closes the list before the panel', not has('.atk-agents') and ev("() => Attack.shown()"))
    ok('picking is not work: Updated stays', ev(f"() => getProject('{gp}').updatedAt") == before)
    n = len(files(r'^t3/organize-'))
    inbox([{'do': 'attack-groups', 'groups': [{'name': 'All of it', 'test': 'Try it.', 'tasks': [{'task': t, 'model': 'claude-haiku-5-5', 'effort': 'low'} for t in (T1, T2, T3t, T4, T5)]}]}])
    ok('waves sent from a conversation of your own settle nothing', len(files(r'^t3/organize-')) == n, files(r'^t3/organize-'))
    ok('new waves take the old ones\' place, a model picked by hand staying his', texts('.atk-wave-title') == ['All of it'] and plan()['agents'][ids[T3t]]['model'] == 'claude-opus-5-6' and plan()['agents'][ids[T1]] == {'model': 'claude-haiku-5-5', 'effort': 'medium'}, plan())
    ok('one wave has nothing after it: no tick', not has('.atk-auto'))

    # ---------- its leader says it, with Delete and Undo ----------
    quiet(); ev(f"() => {{ Attack.close(); MapView.select('{gp}'); }}"); pg.wait_for_timeout(500)
    ok('its leader says what came', 'Claude added 1 wave of tasks to attack' in (text('#bubble') or ''), text('#bubble'))
    pg.screenshot(path=str(SHOTS / 'test113_said.png'))
    pg.click('#bubble .lc-att-link'); pg.wait_for_timeout(300)
    ok('Open them in Attack opens the panel on that building', ev("() => Attack.shown()") and texts('.atk-wave-title') == ['All of it'], texts('.atk-wave-title'))
    pg.click('[data-key="g-x"]'); pg.wait_for_timeout(120)
    ok('the x lets the waves go, his own model staying', texts('.atk-msg .atk-ms-name') == ['First release', 'Launch'] and plan() == {'agents': {ids[T3t]: {'model': 'claude-opus-5-6', 'effort': 'max', 'own': True}}}, plan())
    pg.click('#toast button:has-text("Undo")'); pg.wait_for_timeout(150)
    ok('Undo brings them back', texts('.atk-wave-title') == ['All of it'], texts('.atk-wave-title'))

    # ---------- the attack: each task on its own model ----------
    inbox([{'do': 'attack-groups', 'groups': G, 'merge': {'model': 'claude-fable-5-2', 'effort': 'max'}}])
    ev(f"""() => {{ const p = getProject('{gp}'), now = Date.now(); p.todos.find(t => t.id === '{ids[T4]}').threads = [{{ id: 'mcp:old-4', env: 'env-1', agent: 'Sonnet 5.5', kind: 'think', title: 'Think: x', at: now, last: now }}];
      const a = p.attackPlan.agents; delete a['{ids[T4]}']; changed(p, {{ touch: false }}); }}""")
    ev(f"() => Attack._test.pick('{gp}', [])"); pg.click('[data-key="a-g1"]'); pg.wait_for_timeout(120)
    ok('a task with a conversation says the model it has, which it keeps until another is picked', row(T4)['model'] == 'Sonnet 5.5' and not row(T4)['own'], row(T4))
    pg.click(f'[data-key="ag-{ids[T4]}"]'); pg.wait_for_timeout(100)
    ok('and can be given another ("even for a task whose conversation has already started")', texts('.atk-agents .oc-folder-opt')[0] == 'As it is')
    pg.click('.atk-agents [data-agent="claude-opus-5-6"]'); pg.click('.atk-agents [data-effort="low"]'); pg.wait_for_timeout(100)
    ok('Attack has nothing to add with one wave ticked', text('#atkWhy') == '' and not ev("() => document.querySelector('[data-key=\"g-auto\"]').checked"), text('#atkWhy'))
    pg.click('[data-key="ag-merge"]'); pg.wait_for_timeout(100)
    ok('the merges have their own list, as the tasks run until one is picked', texts('.atk-agents .oc-folder-opt')[0] == 'As the tasks' and 'Ultrathink' not in texts('.atk-agents .oc-folder-opt'), texts('.atk-agents .oc-folder-opt'))
    pg.keyboard.press('Escape')
    pg.click('[data-key="g-auto"]'); pg.wait_for_timeout(120)
    ok('the tick is kept with the building, the focus on it', plan()['auto'] is True and focus() == 'g-auto' and text('.atk-auto') == 'Auto start waves', (plan().get('auto'), focus()))
    watch(tuning=0)
    ev(f"() => Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T4]}'])"); pg.wait_for_timeout(100)
    ok('a T3 setup from before says each task runs on the attack\'s agent until it runs again', 'Run the T3 setup again' in text('#atkWhy') and 'each task runs on a model of its own' in ev("() => T3.watchWords()"), text('#atkWhy'))
    watch()
    pg.screenshot(path=str(SHOTS / 'test113_pick.png'))
    pg.set_viewport_size({'width': 720, 'height': 1000}); pg.wait_for_timeout(300)
    over = ev("() => { const m = document.querySelector('#attackView'); return [m.scrollWidth - m.clientWidth, [...m.querySelectorAll('.atk-task, .atk-agent, .atk-by')].some(e => e.getBoundingClientRect().right > m.getBoundingClientRect().right + 1)]; }")
    ok('on a narrow window nothing runs off the panel', over == [0, False], over)
    pg.screenshot(path=str(SHOTS / 'test113_narrow.png')); pg.set_viewport_size({'width': 1440, 'height': 1000}); pg.wait_for_timeout(200)
    # Ultracode, picked by hand on a row (Ultra Think is not a thing, Round 1, A2c)
    pg.click(f'[data-key="ag-{ids[T1]}"]'); pg.wait_for_timeout(100)
    pg.click('.atk-agents [data-ultra]'); pg.wait_for_timeout(150)
    ok('a row\'s list has the Ultracode switch: ticked, the row says it, the list open, and it is his pick', row(T1)['model'] == 'Opus 5.6, High, Ultracode' and row(T1)['own']
       and ev("() => document.activeElement.dataset.ultra") == '1' and plan()['agents'][ids[T1]] == {'model': 'claude-opus-5-6', 'effort': 'high', 'ultracode': True, 'own': True}, (row(T1), plan()['agents'].get(ids[T1])))
    pg.screenshot(path=str(SHOTS / 'test113_ultracode.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    pg.click('[data-key="a-g2"]'); pg.click('[data-key="a-g3"]'); pg.wait_for_timeout(100)
    ok('with every wave ticked, the button says how many, and when each starts', text('#atkGo') == 'Attack in 3 waves' and text('#atkWhy') == 'Wave 1 starts now, with 2 tasks. Wave 2 starts by itself once it is done.', (text('#atkGo'), text('#atkWhy')))
    quiet(); pg.click('#atkGo'); pg.wait_for_timeout(400)
    a = next((f for f in files(r'^t3/attack-') if f.get('kind') == 't3-attack'), {}); at = {t['title']: t for t in a.get('tasks', [])}
    pick = lambda t: (t.get('provider'), t.get('model'), t.get('effort'))
    ok('the ask names Ultracode for that task alone', at[T1].get('ultracode') is True and 'ultracode' not in at[T4] and 'ultracode' not in a and 'ultracode' not in a['merge'])
    ok('the ask names each task\'s model and effort, the attack\'s own, and the merges\'', pick(at[T1]) == ('claudeAgent', 'claude-opus-5-6', 'high') and pick(at[T4]) == ('claudeAgent', 'claude-opus-5-6', 'low') and at[T4]['thread'] == 'mcp:old-4'
       and pick(a) == ('claudeAgent', 'claude-sonnet-5-6', 'high') and pick(a['merge']) == ('claudeAgent', 'claude-fable-5-2', 'max'), {k: v for k, v in a.items() if k not in ('tasks', 'then')})
    then = a.get('then', [])
    ok('and carries the waves after it, each a run of its own with its tasks\' copies', [[t['title'] for t in g['tasks']] for g in then] == [[T2, T3t], [T5]] and len({a['attack'], *[g['attack'] for g in then]}) == 3 and all(t['message'].startswith('# Task: ') for g in then for t in g['tasks']), [[t['title'] for t in g['tasks']] for g in then])
    ok('one with no model of its own names none: it runs as the attack does', 'model' not in then[1]['tasks'][0] and then[0]['tasks'][0]['model'] == 'claude-opus-5-6', then[1]['tasks'][0].get('model'))
    k = {t: x['key'] for t, x in at.items()}; k.update({t['title']: t['key'] for g in then for t in g['tasks']})
    answers('attack', {'id': a['id']}, ok=True, attack=a['attack'], env='env-1', base='main', tasks=[{'key': k[T1], 'ok': True, 'thread': 'mcp:th-1', 'branch': at[T1]['branch']},
        {'key': k[T4], 'ok': True, 'thread': 'mcp:old-4', 'branch': at[T4]['branch'], 'agentError': 'T3 could not change its model: no such model.'}])
    ok('once T3 has it, the switch is off again, the model picked staying (A2b); its thread keeps it', plan()['agents'][ids[T1]] == {'model': 'claude-opus-5-6', 'effort': 'high', 'own': True}
       and ev(f"() => getProject('{gp}').todos.find(t => t.id === '{ids[T1]}').threads[0].ultracode") is True, plan()['agents'][ids[T1]])
    got = ev(f"() => Object.fromEntries(getProject('{gp}').todos.filter(t => t.threads).map(t => [t.text, t.threads.map(x => [x.id, x.agent, x.effort || ''])]))")
    ok('each task keeps its conversation with the model it runs on', got == {T1: [['mcp:th-1', 'Opus 5.6', 'high']], T4: [['mcp:old-4', 'Sonnet 5.5', '']]}, got)
    ok('one T3 kept on its model is said, with why', T4 + ' goes on with the model it has. T3 could not change its model: no such model.' in toast(), toast())

    # ---------- a running attack: what each runs on, and what follows ----------
    started = ev(f"() => getProject('{gp}').attacks[0].at")
    def view(states, attack=0, names=(T1, T4), then_ids=None, on=None, extra=None, **kw):
        i = [a['attack'], *[g['attack'] for g in then]][attack]
        rows = [{'key': k[t], 'title': t, 'branch': 'attack/x-' + str(n), 'kind': 'build', 'state': states.get(t, 'working'), **({} if states.get(t) == 'starting' else {'thread': 'mcp:th-' + str(attack * 10 + n + 1) if t != T4 else 'mcp:old-4'}), **((on or {}).get(t, {})), **((extra or {}).get(t, {}))} for n, t in enumerate(names)]
        rest = [g['attack'] for g in then][attack:] if then_ids is None else then_ids
        return {'id': i, 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started + attack * 1000, 'state': 'running', 'env': 'env-1', 'line': [], 'on': {'model': 'claude-sonnet-5-6', 'effort': 'high'},
                'merge': {'on': {'model': 'claude-fable-5-2', 'effort': 'max'}}, 'finish': {}, 'tasks': rows, **({'then': rest} if rest else {}), **kw}
    O = {T1: {'on': {'model': 'claude-opus-5-6', 'effort': 'high'}}}
    watch([view({}, on=O)], [th('mcp:old-4', 'running')])
    rrow = lambda t: ev(f"() => {{ const r = document.querySelector('.atk-row[data-row=\"{k[t]}\"] .atk-agent'); return r ? r.textContent.trim() : null; }}")
    ok('each row says what it runs on: as the watcher says, else what T3 has for its conversation', rrow(T1) == 'Opus 5.6, High' and rrow(T4) == 'Opus 5.5', (rrow(T1), rrow(T4)))
    ok('the waves after it show, each starting by itself', texts('.atk-rwave-say') == ['0 of 2 merged', 'Starts by itself after wave 1', 'Starts by itself after wave 2'] and texts('.atk-later .atk-row-title') == [T2, T3t, T5], texts('.atk-rwave-say'))
    pg.click(f'.atk-row[data-row="{k[T4]}"] .atk-agent'); pg.wait_for_timeout(120)
    ok('the model of one at work can be changed too, its list with no Ultrathink', texts('.atk-agents .oc-col:first-child .oc-folder-opt')[0] == 'Claude Fable 5.2' and 'Ultrathink' not in texts('.atk-agents .oc-folder-opt'))
    pg.screenshot(path=str(SHOTS / 'test113_running.png'))
    pg.click('.atk-agents [data-agent="claude-fable-5-2"]'); pg.wait_for_timeout(200)
    t = files(r'^t3/tune-')
    ok('it asks the watcher, naming the task and the model, and says it at once', len(t) == 1 and {x: t[0].get(x) for x in ('kind', 'do', 'attack', 'key', 'provider', 'model')} == {'kind': 't3-attack-tune', 'do': 'agent', 'attack': a['attack'], 'key': k[T4], 'provider': 'claudeAgent', 'model': 'claude-fable-5-2'}
       and rrow(T4).startswith('Fable 5.2'), (t, rrow(T4)))
    quiet(); watch([view({}, on=O, extra={T4: {'agentWhy': 'T3 could not change its model: x.', 'agentAt': ev('() => Date.now()') + 1000}})], [th('mcp:old-4', 'running')])
    ok('T3 not taking it is said, and the row says what it has', T4 + ' keeps the model it has. T3 could not change its model: x.' in toast() and rrow(T4) == 'Opus 5.5', (toast(), rrow(T4)))
    watch([view({T1: 'merged'}, on=O, merge={'thread': 'mcp:mg', 'state': 'idle', 'on': {'model': 'claude-fable-5-2', 'effort': 'max'}})], [th('mcp:old-4', 'running')])
    ok('a merged one has none to change; the merges have, on the last row', rrow(T1) is None and text('.atk-last .atk-agent') == 'Fable 5.2, Max', (rrow(T1), text('.atk-last')))

    pg.click('.atk-last .atk-agent'); pg.wait_for_timeout(120); pg.click('.atk-agents [data-ultra]'); pg.wait_for_timeout(250)
    t = [x for x in files(r'^t3/tune-') if x.get('ultracode')]
    ok('ticked on the running merges, the watcher is asked for it, and the row says it', len(t) == 1 and t[0]['key'] == 'merge' and t[0]['effort'] == 'max' and text('.atk-last .atk-agent') == 'Fable 5.2, Max, Ultracode', (t, text('.atk-last')))
    pg.keyboard.press('Escape')

    # ---------- the next wave starts by itself ----------
    over = view({T1: 'merged', T4: 'merged'}, on=O, state='finished', ended=started + 900, pushed=True, then_ids=[])
    quiet(); watch([over, view({T2: 'working', T3t: 'starting'}, 1, (T2, T3t), on={T2: {'on': {'model': 'claude-opus-5-6', 'effort': 'medium'}}})])
    recs = ev(f"() => getProject('{gp}').attacks.map(a => ({{ id: a.id, end: !!a.end, tasks: a.tasks.map(t => [t.title, t.w, !!t.soon]), waves: a.waves.map(w => [w.name, !!w.at, !!w.end]) }}))")
    ok('the wave the watcher started goes on in the same attack', recs == [{'id': a['attack'], 'end': False, 'tasks': [[T1, a['attack'], False], [T4, a['attack'], False], [T2, then[0]['attack'], False], [T3t, then[0]['attack'], True]],
       'waves': [['Beds you can draw', True, True], ['A plan you can keep', True, False], ['Out in the world', False, False]]}], recs)
    ok('and it is said', 'Wave 1 of the attack on Garden planner is done: 2 tasks merged and pushed. Wave 2 started by itself: \u201cA plan you can keep\u201d.' in toast(), toast())
    ok('a task of it keeps its conversation as it starts, on its model', ev(f"() => getProject('{gp}').todos.find(t => t.id === '{ids[T2]}').threads.map(x => [x.id, x.env, x.agent, x.effort])") == [['mcp:th-11', 'env-1', 'Opus 5.6', 'medium']])
    ok('one not started yet says Starting', ev(f"() => document.querySelector('.atk-row[data-row=\"{k[T3t]}\"] .atk-state').textContent") == 'Starting')
    pg.click(f'.atk-row[data-row="{k[T2]}"] .atk-agent'); pg.wait_for_timeout(120); pg.click('.atk-agents [data-agent="claude-fable-5-2"]'); pg.wait_for_timeout(200); t = files(r'^t3/tune-')[-1]
    ok('the model of a task in it is asked of its own run', t['do'] == 'agent' and t['attack'] == then[0]['attack'] and t['key'] == k[T2] and rrow(T2).startswith('Fable 5.2'), t); pg.keyboard.press('Escape')
    quiet(); watch([over, view({T2: 'merged', T3t: 'let'}, 1, (T2, T3t), state='finished', ended=started + 2000, pushed=True, then_ids=[], held='A task of the wave before it is not merged.')])
    ok('one that did not start by itself, after a task let go of, waits, and says why', 'Test it, then start wave 3, \u201cOut in the world\u201d.' in toast() and text('.atk-start') == 'Start wave 3' and text('.atk-held') == 'It did not start by itself: a task of the wave before it is not merged.', (toast(), text('.atk-held')))
    ok('built tasks are waited for no more, and one that is not coming is said in gold', text('.atk-later .atk-wait.warn') == 'Waits for ' + T3t + ': there is nothing to show before.', text('.atk-later .atk-wait'))
    ev(f"() => {{ const a = getProject('{gp}').attacks[0]; a.end = Date.now() - 3600e3; a.waves = a.waves.filter(w => w.at); Attack.openOn(getProject('{gp}')); }}"); pg.wait_for_timeout(150)
    ok('built tasks are waited for no more', ev(f"() => document.querySelector('.atk-task[data-id=\"{ids[T5]}\"] .atk-wait')?.textContent") == 'Waits for ' + T3t + ': there is nothing to show before.', row(T5))
    ok('its leader starts at the first wave with something to build', 'We start with \u201cA plan you can keep\u201d.' in text('#atkLeadLine'), text('#atkLeadLine'))

    # ---------- kept, and read back with care ----------
    was = plan(); ev("() => persistNow()"); pg.wait_for_timeout(300); pg.reload(); pg.wait_for_timeout(2000)
    ok('a reload keeps the waves, the models and the tick', plan() == was and was['auto'] is True, plan())
    got = ev("""() => sanitizeProjects([{ id: 'x', name: 'X', todos: [], attackPlan: { groups: [{ name: '', tasks: [{ id: 'a' }] }, { name: 'G', tasks: [{ id: 'c', after: ['b', 3], why: 'w' }, { id: 'a' }, 4] }, 'no'], at: 5, agents: { a: { model: 'claude-opus-5-6', effort: 'loud' }, b: { model: 'bad model' }, c: 3 }, merge: 7, auto: 'yes', asked: { at: 'x' } } }])[0].p.attackPlan""")
    ok('what does not read is dropped', got == {'waves': [{'name': '', 'tasks': [{'id': 'a'}]}, {'name': 'G', 'tasks': [{'id': 'c', 'after': ['b'], 'why': 'w'}]}], 'at': 5, 'agents': {'a': {'model': 'claude-opus-5-6'}}}, got)
    ok('a building with none keeps no field', 'attackPlan' not in ev("() => sanitizeProjects([{ id: 'x', name: 'X', attackPlan: { groups: [] } }])[0].p"))
    b.close()

# ---------- the skill's checker ----------
CHECK = ROOT / '.claude' / 'skills' / 'nullovation-city' / 'scripts' / 'check_plan.py'
work = pathlib.Path(work_dir(prefix='nc-groups-')); home = work / 'home'; (home / '.claude').mkdir(parents=True); (work / 'claude' / 'city').mkdir(parents=True)
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'folder': str(work / 'claude')}), encoding='utf-8')
(work / 'claude' / 'city' / 'summary.json').write_text(json.dumps({'projects': [{'name': 'Garden planner', 'milestones': [{'name': 'x', 'open': [{'task': t} for t in ('One', 'Two', 'Three', 'Four')]}]}]}), encoding='utf-8')
def check(groups, **kw):
    f = work / 'u.json'
    f.write_text(json.dumps({'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 's', 'changes': [{'do': 'attack-groups', 'groups': groups, **kw}]}), encoding='utf-8')
    import os
    r = subprocess.run([sys.executable, str(CHECK), str(f)], env=dict(os.environ, HOME=str(home), USERPROFILE=str(home), PYTHONUTF8='1'), capture_output=True, text=True, encoding='utf-8')
    return r.returncode, r.stdout
g = lambda name, *tasks, **kw: {'name': name, 'test': 'Try it.', 'tasks': [t if isinstance(t, dict) else {'task': t} for t in tasks], **kw}
rc, out = check([g('A', 'One'), g('B', {'task': 'Two', 'after': ['One'], 'why': 'it needs it', 'model': 'claude-opus-5-6', 'effort': 'high'}, {'task': 'Three', 'after': ['Four'], 'why': 'it needs it'})], merge={'model': 'claude-opus-5-6'})
ok('the checker takes waves in order, a wait on an earlier wave or on a task not given', rc == 0 and 'OK' in out, out)
bad = {'a wait on the same wave': [g('A', 'One', {'task': 'Two', 'after': ['One'], 'why': 'x'})], 'a wait with no why': [g('A', 'One'), g('B', {'task': 'Two', 'after': ['One']})], 'a task in two waves': [g('A', 'One'), g('B', 'One')],
       'a title the project does not have': [g('A', 'Eleven')], 'a wave with nothing to test': [{**g('A', 'One'), 'test': ''}], 'an effort T3 has not': [g('A', {'task': 'One', 'model': 'claude-opus-5-6', 'effort': 'ultrathink'})], 'no waves': []}
for what, groups in bad.items():
    rc, out = check(groups); ok('and refuses ' + what, rc == 1 and 'ERROR' in out, out)
bad = [e for e in errors if 'favicon' not in e]
ok('no console errors', not bad, bad[:5])
