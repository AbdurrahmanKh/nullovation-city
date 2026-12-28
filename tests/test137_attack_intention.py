"""Pass 137: the Attack panel as Attack UX: Intention, Round 1 decided it (his task "Attack UX enhancements: Intention"). A
round sits on its task's own tile, its name and how many are answered, with the wizard's hat and Done, in place of the
list beside the attack; Done with questions open brings the building's leader, who asks whether that is ok over what
Claude would go with; with every question answered it counts the seconds until it goes on by itself, Wait stopping it.
What needs you comes first, then what is merged and not ticked, and no row moves under the pointer. The full tests and
the push are the list's last row from the start, a merge says for how long and what it runs, a row is one line high with
its branch in the title's tooltip and Let go beside its model, the task the leader names is a link to its row, the head
is one line with a ?, Add more of its tasks is one button, the models of the tasks, the merges and the reviews sit side
by side, and an i says what Extra review is. Played with the Claude folder held in memory and the watcher's file written
by hand; the watcher's own part, the minute and the "done" it sends, is in test98."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, close_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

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
Q = lambda i, rec='Yes': {'id': 'A%d' % i, 'section': 'A', 'title': 'Question %d' % i, 'question': 'What about %d?' % i, 'options': ['Yes', 'No'], **({'recommend': rec} if rec else {})}
ROUND = lambda title: {'config': {'title': title, 'needs_wizard': '0.4.0'}, 'questions': [Q(1), Q(2), Q(3, 'No'), Q(4, None)]}
def ANS(title, n):
    return {'meta': {'tool': 'decision-wizard', 'wizard_title': title, 'total': 4, 'answered': n, 'open': 4 - n},
            'answers': [{'id': 'A%d' % i, 'status': 'picked' if i <= n else 'open', 'answer': 'Yes' if i <= n else ''} for i in range(1, 5)]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t137')) { sessionStorage.setItem('nc-t137', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page(); pg.set_default_timeout(8000)
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); until(pg, lambda: pg.evaluate("() => typeof Attack !== 'undefined' && !!document.querySelector('#btnAttack')"))
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    names = ['Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app']
    keys = dict(zip(names, ['k1', 'k2', 'k3', 'k4', 'k5'])); T1, T2, T3t, T4, T5 = names
    task = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)})"
    tid = lambda text: ev(f"() => {task(text)}.id")
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    there = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    toast = lambda: ev("() => document.querySelector('#toast').textContent.replace(/\\s+/g, ' ')")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    now = lambda: ev('() => Date.now()')
    def watch(attacks=None, threads=None, **kw):
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now(), 'running': True, 't3': '0.1.18', 'threads': threads or [],
             **{k: 1 for k in ('attacking', 'going', 'letting', 'tuning', 'trying', 'reviewing', 'several', 'readFirst', 'answering', 'waving')},
             'attacks': attacks or [], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw}
        ev("(d) => window.__subput('t3/watch.json', d)", d)
        ev("() => T3.readWatch()"); pg.wait_for_timeout(200)
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)

    # ---------- picking: the models side by side, and the i ----------
    watch()
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(200)
    ok('what the tasks and the merges run on sit side by side, the same box (13)', texts('.atk-model b') == ['Tasks:', 'Merges:'] and len(texts('.atk-model .atk-agent')) == 2 and not there('#atkAgent'), texts('.atk-model'))
    pg.check('#atkReview'); pg.wait_for_timeout(120)
    y = ev("() => [...document.querySelectorAll('.atk-model .atk-agent')].map(e => Math.round(e.getBoundingClientRect().top))")
    ok('with Extra review ticked the reviews are third, in the same line', texts('.atk-model b') == ['Tasks:', 'Merges:', 'Reviews:'] and len(set(y)) == 1 and not there('.atk-extra .atk-agent'), (texts('.atk-model b'), y))
    pg.click('[data-key="ag-all"]'); pg.wait_for_timeout(120)
    ok('the tasks\' opens the list a task\'s does, with T3\'s default and no Ultracode', 'default' in texts('.atk-agents .oc-folder-opt')[0] and not there('.atk-agents .oc-ultra'), texts('.atk-agents .oc-folder-opt'))
    pg.click('.atk-agents [data-agent*="opus"]'); pg.wait_for_timeout(100); pg.click('.atk-agents [data-effort="medium"]'); pg.wait_for_timeout(120)
    ok(f'a model, then an effort, kept as the building\'s T3 pick ({text("[data-key=ag-all]")})', text('[data-key="ag-all"]').endswith(', Medium') and 'Opus' in text('[data-key="ag-all"]') and ev(f"() => T3.effortOf(getProject('{gp}')).id") == 'medium' and not there('.atk-agents'))
    ok('the merges follow it until they have one of their own', text('[data-key="ag-merge"]') == text('[data-key="ag-all"]'), text('[data-key="ag-merge"]'))
    ok('Extra review says nothing until its i is pressed (C1)', not there('.atk-says') and text('[data-key="more-extra"]') == 'i')
    pg.click('[data-key="more-extra"]'); pg.wait_for_timeout(100)
    ok('then what it is, in a few plain lines, the focus still on it', 'a second Claude that never saw the work reads it and uses it' in (text('.atk-foot .atk-says') or '') and ev("() => document.activeElement.dataset.key") == 'more-extra', text('.atk-foot .atk-says'))
    pg.locator('.atk-foot').screenshot(path=str(SHOTS / 'test137_models.png'))
    pg.click('[data-key="more-extra"]'); pg.uncheck('#atkReview'); pg.wait_for_timeout(100)

    # ---------- an attack at work ----------
    ev(f"""(ks) => {{ const p = getProject('{gp}'), now = Date.now(); p.attacks = [{{ id: 'aX', at: now - 38 * 60000, folder: {json.dumps(FOLDER)},
      tasks: Object.entries(ks).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '' }})) }}];
      for (const [t, k] of Object.entries(ks)) p.todos.find(x => x.text === t).threads = [{{ id: 'mcp:th-' + k, env: 'env-1', agent: 'Opus 5.6', kind: 'build', title: t, at: now, last: now }}];
      changed(p, {{ touch: false }}); }}""", keys)
    started = ev(f"() => getProject('{gp}').attacks[0].at")
    def view(states, line=(), state='running', merge=None, finish=None, extra=None, **more):
        ts = [{'key': k, 'title': t, 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, 'state': states.get(k, 'working'), 'on': {'model': 'claude-opus-5-6', 'effort': 'high'}, **(extra or {}).get(k, {})} for t, k in keys.items()]
        return {'id': 'aX', 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started, 'state': state, 'env': 'env-1', 'line': list(line), 'merge': merge or {}, 'finish': finish or {}, 'tasks': ts, **more}
    th = lambda k, status, **kw: {'id': 'mcp:' + k, 'env': 'env-1', 'title': k, 'status': status, 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': now(), 'created': 0, 'background': 0, 'pending': 0, **kw}
    order = lambda: ev("() => [...document.querySelectorAll('.atk-row')].map(r => r.dataset.row)")
    row = lambda k: ev(f"""() => {{ const r = document.querySelector('.atk-row[data-row="{k}"]'), q = s => {{ const e = r && r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }};
      return r && {{ tone: [...r.classList].find(c => /^t-/.test(c)), word: q('.atk-state'), sub: q('.atk-tile-sub'), why: q('.atk-state-why'), now: q('.atk-now'), act: q('.atk-act') }}; }}""")
    line = lambda: text('#atkLeadLine')
    pg.mouse.move(5, 5)
    bg = dict(bgWait=True, waits=['Run the passes the change to the beds needs, four at a time'])
    M = {'thread': 'mcp:merge', 'state': 'merging', 'current': 'k1', 'at': started + 10 * 60000}
    watch([view({'k1': 'merging', 'k3': 'background', 'k4': 'trying'}, merge=M, extra={'k3': {'why': bg['waits'][0]}, 'k4': {'why': bg['waits'][0]}})], [th('merge', 'running', bgWait=True, waits=['Run the tests of the beds'])])

    # ---------- the last row, the merge's time, and quieter rows ----------
    ok('the full tests and the push are the last row from the start (4)', order() == ['k1', 'k2', 'k3', 'k4', 'k5', 'finish'] and text('.atk-last .atk-row-title') == 'The full tests, then the push'
       and (row('finish')['tone'], row('finish')['word'], row('finish')['why']) == ('t-wait', 'After the last task', 'Nothing is pushed before that.'), (order(), row('finish')))
    ok('its tile opens the merges\' conversation, and there is no line for it under the list', ev("() => document.querySelector('.atk-last .atk-tile').tagName") == 'BUTTON' and 'Merge thread' not in text('#attackView'))
    ok(f'a merge says for how long, and what it runs (7) ({row("k1")})', row('k1')['word'] == 'Merging, 28 min' and row('k1')['now'] == 'Now: Run the tests of the beds', row('k1'))
    ok(f'a task at its tests says only that, never the command\'s words (9) ({row("k3")})', (row('k3')['word'], row('k3')['sub'], row('k3')['now']) == ('Running its tests', None, None) and 'four at a time' not in text('#attackView .atk-rows'), row('k3'))
    ok('they are on its tile\'s tooltip', 'four at a time' in ev("() => document.querySelector('.atk-row[data-row=\"k3\"] .atk-tile').title"))
    ok('one being tried is one line too', (row('k4')['word'], row('k4')['sub']) == ('Trying it out', None), row('k4'))
    h = ev("() => ['k2', 'k3', 'k4', 'k5'].map(k => Math.round(document.querySelector('.atk-row[data-row=\"' + k + '\"]').getBoundingClientRect().height))")
    ok(f'a row is one line high ({h})', max(h) <= 40, h)
    ok('the branch is on the title\'s tooltip, not on the row', 'attack/x-' not in text('.atk-rows') and ev("() => document.querySelector('.atk-row[data-row=\"k2\"] .atk-row-title').title") == 'Open this task. Its branch: attack/x-k2')
    LET = '.atk-row[data-row="k2"] .atk-let'
    seen = lambda: ev(f"() => +getComputedStyle(document.querySelector('{LET}')).opacity")
    was = seen(); pg.hover('.atk-row[data-row="k2"] .atk-row-title'); pg.wait_for_timeout(60)
    gap = ev(f"() => {{ const a = document.querySelector('{LET}').getBoundingClientRect(), b = document.querySelector('.atk-row[data-row=\"k2\"] .atk-agent').getBoundingClientRect(); return [Math.round(b.left - a.right), Math.round(Math.abs(a.top + a.height / 2 - b.top - b.height / 2))]; }}")
    ok(f'Let go shows on the row pointed at, right beside the model ({was}, {seen()}, {gap})', was == 0 and seen() == 1 and 0 <= gap[0] <= 8 and gap[1] <= 2, gap)
    pg.screenshot(path=str(SHOTS / 'test137_rows.png')); pg.mouse.move(5, 5); pg.wait_for_timeout(60)

    # ---------- the head, the leader's link, Add more ----------
    ok(f'the head is one line ({text(".atk-since")})', text('.atk-since').startswith('Started ') and text('.atk-since').endswith('so far. ?') and not there('.atk-run-folder'), text('.atk-since'))
    pg.click('[data-key="more-about"]'); pg.wait_for_timeout(80)
    ok('its ? says how it goes, and the folder (11)', 'merged into main, one at a time' in (text('.atk-says') or '') and 'Claude runs the full tests, then pushes.' in text('.atk-says') and FOLDER in (text('.atk-says') or ''), text('.atk-says'))
    pg.click('[data-key="more-about"]')
    ok(f'the leader names the task that merges ({line()})', line() == 'Merging ' + T1 + ' now. The first to go in.' and text('#atkLeadLine a') == T1, line())
    until(pg, lambda: not there('#atkLeadLine.typing'), 6000)
    pg.click('#atkLeadLine a'); pg.wait_for_timeout(120)
    ok('its name takes you to its row (10)', ev("() => document.querySelector('.atk-row[data-row=\"k1\"]').classList.contains('found') && document.activeElement.closest('.atk-row').dataset.row") == 'k1')
    ok('Add more of its tasks is one button (12)', not there('.atk-add') and text('[data-key="add"]') == 'Add more of its tasks' and not there('#atkGo'))
    ev(f"() => {{ const p = getProject('{gp}'); addTaskLine({{ p, msId: defaultMilestone(p), title: 'Paint the fence', due: '' }}); changed(p, {{ touch: false }}); Attack.refresh(); }}")
    pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    ok('pressed, it is the list as before, the focus kept', 'Paint the fence' in text('.atk-add') and there('#atkGo') and ev("() => document.activeElement.dataset.key") == 'add', text('.atk-add'))
    pg.check('.atk-add .atk-task .cb'); pg.wait_for_timeout(100); pick = text('#atkGo'); pg.click('[data-key="add"]'); pg.wait_for_timeout(100)
    ok(f'folded again, what was ticked is let go ({pick})', pick == 'Add 1 task to the attack' or pick == 'Add 1 task', pick)
    ok('nothing stays picked', not there('.atk-add') and ev("() => Attack._test.picked().length") == 0)

    # ---------- what needs you first ----------
    ev(f"() => {{ tickTask(getProject('{gp}'), {task(T5)}); changed(getProject('{gp}')); }}")
    A = view({'k1': 'merged', 'k2': 'working', 'k3': 'stopped', 'k4': 'merged', 'k5': 'merged'}, extra={'k3': {'why': 'It broke.'}, **{k: {'version': '1.0.' + k[1], 'mergedAt': started + 1000} for k in ('k1', 'k4', 'k5')}}, merge={'thread': 'mcp:merge', 'state': 'idle'})
    watch([A])
    ok(f'what waits for you, then merged and not ticked, then the rest, a ticked one last ({order()})', order() == ['k3', 'k1', 'k4', 'k2', 'k5', 'finish'], order())
    ok('the last row counts what waits to be pushed', row('finish')['why'] == 'Nothing is pushed yet: 3 commits wait on this PC.', row('finish'))
    pg.hover('.atk-row[data-row="k1"] .atk-row-title'); pg.wait_for_timeout(60)
    B = json.loads(json.dumps(A)); B['tasks'][1]['state'] = 'stopped'; B['tasks'][1]['why'] = 'It broke too.'; B['tasks'][2]['state'] = 'working'
    watch([B])
    ok(f'with the pointer on the list no row moves ({order()})', order() == ['k3', 'k1', 'k4', 'k2', 'k5', 'finish'] and row('k2')['word'] == 'Stopped', order())
    pg.mouse.move(5, 5); pg.wait_for_timeout(150)
    ok(f'once it leaves they take their places ({order()})', order() == ['k2', 'k1', 'k4', 'k3', 'k5', 'finish'], order())

    # ---------- a round on its task's tile ----------
    def give(t, title, n=None):
        ev(f"""([r, a]) => {{ const t = {task(t)}; giveRound(t, makeRound({{ round: r, answers: a }}, 'round-x.json')); changed(getProject('{gp}'), {{ touch: false }}); Attack.refresh(); }}""", [ROUND(title), ANS(title, n) if n is not None else None])
    rt = lambda: ev("""() => { const r = document.querySelector('.atk-rt'), q = s => { const e = r && r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; };
      return r && { row: r.closest('.atk-row').dataset.row, name: q('.atk-rt-name'), n: q('.atk-rt-n'), say: q('.atk-rt-say'), acts: [...r.querySelectorAll('.atk-rt-acts button')].map(b => b.textContent.trim() || 'hat') }; }""")
    R = lambda **x: view({'k2': 'round'}, extra={'k2': {'round': 'round-x.json', **x}})
    give(T2, 'Plan File, Round 1'); watch([R()])
    ok(f'the round is on its task\'s tile: its name, how many are answered, the hat and Done (5) ({rt()})', rt() == {'row': 'k2', 'name': 'Plan File, Round 1', 'n': '0/4', 'say': None, 'acts': ['hat', 'Done']}, rt())
    ok('and there is no list beside the attack any more', not there('.atk-side') and 'Unanswered wizard rounds' not in text('#attackView'))
    ok(f'the leader says it ({line()})', line() == 'We need you: ' + T2 + ' waits for your answers.', line())
    pg.click('.atk-rt-hat'); pg.wait_for_timeout(300)
    ok('the hat opens it in the wizard', any('dwizard' in x for x in ev('() => window.__opened')), ev('() => window.__opened'))
    pg.click('.atk-rt-head'); pg.wait_for_timeout(80)
    ok('its name opens the conversation, as any tile', ev('() => window.__opened.slice(-1)[0]') == 't3code://threads/env-1/mcp%3Ath-k2', ev('() => window.__opened'))
    give(T2, 'Plan File, Round 1', 2)
    pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(120)
    say, picks = text('.atk-warn-say'), ev("() => [...document.querySelectorAll('.atk-look li')].map(l => [l.querySelector('.q').textContent, l.querySelector('.a').textContent])")
    who = ev(f"() => News.speakerOf(getProject('{gp}')).name")
    ok(f'Done with two open: the building\'s leader asks first ({say})', say == who + ': You haven\u2019t answered all the questions: 2 of 4 are open. Is that ok?' and there('.atk-warn-face .ld-face, .atk-warn-face > *') and not files('^t3/send-'), say)
    ok(f'over what Claude would go with for them ({picks})', picks == [['Question 3', 'No'], ['Question 4', 'Claude thinks this one through itself']], picks)
    pg.screenshot(path=str(SHOTS / 'test137_warn.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
    ok('Esc keeps the round waiting, the panel open and the focus on Done', not there('.atk-warn') and ev("() => Attack.shown() && document.activeElement.textContent") == 'Done')
    pg.click('.atk-rt .atk-done'); pg.click('.atk-warn .atk-done'); pg.wait_for_timeout(250)
    s = files('^t3/send-')
    ok('Yes, go on tells Claude, the open ones as it recommends', len(s) == 1 and s[0]['message'].startswith('done. I left 2 questions of Plan File, Round 1 open on purpose.') and not there('.atk-rt') and row('k2')['word'] == 'Going on', (s, row('k2')))

    # ---------- answered: it goes on after a minute ----------
    give(T2, 'Plan File, Round 2', 4); goes = now() + 42000; watch([R(goesAt=goes)])
    x = rt()
    ok(f'every question answered: the seconds until it goes on, beside Wait (A1) ({x})', x['n'] == '4/4' and x['say'].startswith('Goes on in 4') and x['acts'] == ['hat', 'Done', 'Wait'], x)
    ok('it asks nothing of you: no red dot, and it is not first for it', not there('#btnAttack .atk-btn-dot') and there('.atk-row[data-row="k2"].t-done'))
    ok('nor does its row in the building wait on you, while it goes on by itself', ev(f"() => Attack.waitsOn(getProject('{gp}'), {task(T2)})") is False)
    pg.screenshot(path=str(SHOTS / 'test137_minute.png'))
    ok('they count down by themselves', until(pg, lambda: rt()['say'] != x['say'], 4000), rt())
    pg.click('.atk-rt [data-key^="h-"]'); pg.wait_for_timeout(150)
    asks = files('^t3/tune-')
    ok('Wait asks the watcher to let it be, naming only the attack and the task', len(asks) == 1 and (asks[0]['attack'], asks[0]['do'], asks[0]['key']) == ('aX', 'hold', 'k2') and 'message' not in asks[0], asks)
    ok(f'and it says at once that it waits for Done, which waits for you ({rt()})', rt()['say'] == 'It waits until you press Done' and rt()['acts'] == ['hat', 'Done'] and there('#btnAttack .atk-btn-dot'), rt())
    watch([R(held=True)])
    ok('held, it does', ev(f"() => Attack.waitsOn(getProject('{gp}'), {task(T2)})") is True)
    ok('so says the watcher', rt()['say'] == 'It waits until you press Done', rt())
    watch([R(goesAt=now() + 58000)])
    ok('an answer changed: the minute starts again', rt()['say'].startswith('Goes on in 5') and 'Wait' in rt()['acts'], rt())
    n = len(files('^t3/send-')); pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(250)
    s = files('^t3/send-')
    ok('Done sends it at once, with nothing to ask, and the watcher is told to let it be, so Claude hears it once', len(s) == n + 1 and s[-1]['message'] == 'done' and len(files('^t3/tune-')) == 2 and not there('.atk-warn'), (s[-1], files('^t3/tune-')))
    give(T2, 'Plan File, Round 3', 4); watch([R(goesAt=now() + 1000)])
    t0 = now(); watch([view({'k2': 'working'}, extra={'k2': {'round': 'round-x.json', 'told': t0, 'went': t0}})])
    ok(f'the watcher told Claude: the round is closed here too, its leader saying so ({toast()})', 'Claude goes on with your answers to Plan File, Round 3.' in toast() and ev(f"() => News.roundDone({task(T2)})") and not there('.atk-rt') and row('k2')['word'] == 'Working', (toast(), row('k2')))
    give(T2, 'Plan File, Round 4', 4); watch([R()], answering=0)
    ok('a watcher from before counts nothing: Done, as before', rt()['say'] == 'All answered' and rt()['acts'] == ['hat', 'Done'], rt())
    watch([R()], answering=0, using=1, ultracode=1, committing=1, stopping=1)
    ok('and Settings, Links says to run the T3 setup again for it', ev("() => T3.watchWords()").endswith('and in an attack a round you answered goes on by itself.'), ev("() => T3.watchWords()"))

    # ---------- a narrow window ----------
    give(T2, 'Plan File, Round 5', 1); watch([R()])
    pg.set_viewport_size({'width': 700, 'height': 900}); pg.wait_for_timeout(200)
    over = ev("() => { const v = document.querySelector('#attackView'); return v.scrollWidth - v.clientWidth; }")
    ok(f'nothing runs off a narrow window ({over})', over <= 0, over)
    pg.screenshot(path=str(SHOTS / 'test137_narrow.png'))
    pg.set_viewport_size({'width': 1440, 'height': 1000})

    # ---------- the last step ----------
    ev(f"() => {{ delete {task(T2)}.round; }}")
    done = {k: 'merged' for k in keys.values()}
    watch([view(done, state='finishing', merge={'thread': 'mcp:merge', 'state': 'idle'}, finish={'state': 'working', 'at': now() - 5 * 60000}, extra={k: {'version': '1.0.1', 'mergedAt': started} for k in keys.values()})], [th('merge', 'running', bgWait=True, waits=['Run every test'])])
    ok(f'at it, the last row says so ({row("finish")})', (row('finish')['tone'], row('finish')['word'], row('finish')['now']) == ('t-work', 'Testing, 5 min', 'Now: Run every test'), row('finish'))
    ok('and nothing can be added any more', not there('[data-key="add"]'))
    pg.screenshot(path=str(SHOTS / 'test137_last.png'))

    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
