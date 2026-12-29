"""Pass 130: Needs a mock: his task "Needs Mock when thinking", designed in Needs a Mock, Round 1. A box beside Needs a
round in the task panel; a page in the hat's gray on its rows (A1), the chip and Claude's panel saying it; a line that has
Claude mock first, or send the round with its mock; on the attack's rows small icons to press in place of words (A2), and
the words of a running one; its yes given in its conversation (C1); and off by itself once Claude's Mocks note is on the
task (B1). Since skill 0.1.22 a mock that leaves more than 3 decisions brings its round by default."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, SKILLS, TEST_CITY, open_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

# ---------- the skill: a mock that leaves more than 3 decisions brings its round by default (skill 0.1.22) ----------
SK = SKILLS / 'nullovation-city'
skill, attack = (SK / 'SKILL.md').read_text(encoding='utf-8'), (SK / 'references' / 'attack.md').read_text(encoding='utf-8')
part = skill.split('## A mock for a task\n', 1)[-1].split('\n## ', 1)[0]
ok('the skill has a mock with more than 3 decisions bring a round with nothing asking for one, and asks 3 or fewer in the reply',
   all(x in part for x in ('**More than 3 decisions: a round goes with it by default,** even when nothing asks for one', 'With 3 or fewer, ask them in your reply', 'every other part of the mock is a row too')))
ok('its add-round and an attack\'s task say the same, the result naming the round\'s file',
   'or a mock leaves more than 3 decisions' in skill and 'a mock that leaves more than 3 decisions brings a round even when your copy asks for none' in attack.split('4. **A task that needs a mock.**', 1)[-1].split('\n5. ', 1)[0])

def round_of(title, n=2):
    return {'config': {'title': title, 'tagline': 'x', 'needs_wizard': '0.3.0'},
            'questions': [{'id': 'A%d' % i, 'section': 'A', 'title': 'Q%d' % i, 'question': 'Which %d?' % i, 'options': ['Yes', 'No']} for i in range(1, n + 1)]}
# the Claude folder, in memory: wizard-rounds and the inbox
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
"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t130')) { sessionStorage.setItem('nc-t130', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T1, T2, T3 = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons'
    task = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)})"
    get = lambda text: ev(f"() => JSON.parse(JSON.stringify({task(text)} || null))")
    tid = lambda text: ev(f"() => {task(text)}.id")
    proj = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}')))")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; document.querySelectorAll('#gusSay, #pxSay').forEach(e => e.hidden = true); }")
    undo = lambda: ev("() => { const b = document.querySelector('#toast.show .toast-act'); if (!b) return false; b.click(); return true; }")
    mark = '#pvSide #pvTaskNeed'
    checked = lambda: ev("() => { const b = document.querySelector('#pvSide #pvTaskNeed'); return b ? b.checked : null; }")
    def open_task(text):
        ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(450); quiet()
        pg.click(f'li.task[data-id="{tid(text)}"] .task-title'); pg.wait_for_timeout(300); quiet()
    def drop(name, data):
        ev("""async ([name, text]) => { const dt = new DataTransfer(); dt.items.add(new File([text], name, { type: 'application/json' }));
          const side = document.querySelector('#pvSide');
          side.dispatchEvent(new DragEvent('dragover', { dataTransfer: dt, bubbles: true, cancelable: true }));
          side.dispatchEvent(new DragEvent('drop', { dataTransfer: dt, bubbles: true, cancelable: true })); }""", [name, json.dumps(data)])
        pg.wait_for_timeout(300)

    box = '#pvSide #pvTaskMock'
    words = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    has = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")

    # ---------- the box in the task panel (M1, 1) ----------
    open_task(T1)
    ok('Needs a mock sits beside Needs a round, not ticked, with what it does', ev("() => { const [a, b] = [...document.querySelectorAll('#pvSide .pv-need-line .pv-need-row')], r = x => x.getBoundingClientRect(); return a.textContent.trim() === 'Needs a round' && b.textContent.trim() === 'Needs a mock' && Math.abs(r(a).top - r(b).top) < 2 && r(b).left > r(a).right && !b.querySelector('input').checked && /mock before it builds/.test(b.title); }"))
    u0, a0 = proj()['updatedAt'], len(proj()['activity'])
    pg.click(box); pg.wait_for_timeout(200)
    ok('ticked, the task is marked, the focus kept, and it is no work', get(T1).get('needMock') is True and ev("() => document.activeElement.id") == 'pvTaskMock' and proj()['updatedAt'] == u0 and len(proj()['activity']) == a0)
    pg.click('#pvTaskNeed'); pg.wait_for_timeout(200)
    ok('a task can need both', get(T1).get('needRound') is True and get(T1).get('needMock') is True)
    pg.screenshot(path=str(SHOTS / '1300-mock-panel.png'), clip=pg.query_selector('#pvSide').bounding_box())
    pg.click('#pvTaskNeed'); pg.wait_for_timeout(150)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc leaves it, with nothing to undo', get(T1).get('needMock') is True and 'undone' not in (words('#toast') or ''))

    # ---------- its mark on the rows (A1, a page), the chip (M1, 2) ----------
    ev(f"() => {{ setPin(getProject('{gp}'), {task(T1)}, true); FullView.render(); }}"); pg.wait_for_timeout(250); quiet()
    row = f'li.task[data-id="{tid(T1)}"]'
    ok("the task's row wears the page, an outline in the hat's gray, and no other row does", ev(f"() => {{ const e = document.querySelector('{row} .mock-mark'), c = getComputedStyle(e); return e.tagName === 'SPAN' && e.title === 'Needs a mock' && c.color === 'rgb(138, 131, 163)' && getComputedStyle(e.querySelector('path')).fill === 'none' && document.querySelectorAll('li.task .mock-mark').length === 1; }}"))
    ok('What is next says Needs a mock', words('#pvNextMock') == 'Needs a mock' and not has('#pvNextRound'))
    ev(f"() => {{ setNeedRound({task(T1)}, true); FullView.render(); }}"); pg.wait_for_timeout(200)
    ok('and both in one when it needs both', words('#pvNextRound') == 'Round and mock' and not has('#pvNextMock') and ev("() => document.querySelector('#pvNextRound').getBoundingClientRect().height") < 26)
    ok('the hat and the page side by side on the row', ev(f"() => {{ const a = document.querySelector('{row} .round-hat').getBoundingClientRect(), b = document.querySelector('{row} .mock-mark').getBoundingClientRect(); return b.left >= a.right && Math.abs(a.top - b.top) < 2; }}"))
    pg.screenshot(path=str(SHOTS / '1301-mock-rows.png'))
    ev("() => FullView.close()"); pg.wait_for_timeout(300)
    ev(f"() => Bubble.open('{gp}')"); pg.wait_for_timeout(500)
    ok("the status card's row wears it", has(f'.b-todos li[data-id="{tid(T1)}"] .mock-mark'))
    ev("() => MapView.deselect()"); pg.wait_for_timeout(200)
    ev("() => AllTasks.open()"); pg.wait_for_timeout(400)
    ok("All tasks' row wears it", has(f'#atList .at-row[data-id="{tid(T1)}"] .at-meta .mock-mark'))
    ev("() => AllTasks.close()"); pg.wait_for_timeout(200)
    ev("() => MapView.setCam({ x: 0, y: 230, z: 2 })"); pg.wait_for_timeout(300)
    left = ev("() => document.querySelector('#mapWrap').getBoundingClientRect().left"); a = ev(f"() => MapView.anchors('{gp}')")
    pg.mouse.move(left + a['topX'] - 30, (a['topY'] + a['baseY']) / 2); pg.mouse.move(left + a['topX'], (a['topY'] + a['baseY']) / 2)
    ok("the hover's next task line wears it", until(pg, lambda: has('#hoverTask:not([hidden]) .mock-ic')))
    pg.mouse.move(5, 5); pg.wait_for_timeout(200)

    # ---------- what Claude is told (M1, 3 to 5) ----------
    MOCK, WITH = "Make a mock first, before you build any of it", "Make a mock to go with the round"
    copy = lambda o='{}': ev(f"() => taskForClaude(getProject('{gp}'), {task(T1)}, Date.now(), {o})")
    c = copy('{ ask: true }')
    ok('asked for a round, the round comes with its mock, before the words that ask for the round', 'Needs a wizard round, with a mock, before any work.' in c and c.index(WITH) < c.index('Plan this task further') and MOCK not in c)
    c = copy("{ ask: 'brainstorm' }")
    ok('a brainstorm asks for no mock', 'mock' not in c.lower() and 'Needs a wizard round before any work.' in c)
    ev(f"() => {{ setNeedRound({task(T1)}, false); }}")
    c = copy()
    ok('on Build it, a mock first, then the update line last', 'Needs a mock before any work.' in c and c.index(MOCK) < c.index('When you finish, send Nullovation City') and WITH not in c)
    ok('a task with no mark says nothing of a mock', 'mock' not in ev(f"() => taskForClaude(getProject('{gp}'), {task(T2)})").lower())
    ok("the milestone's copy and the city summary say it", 'Needs a mock before any work.' in ev(f"() => milestoneForClaude(getProject('{gp}'), getProject('{gp}').milestones.find(m => m.name === 'First release'))")
       and ev(f"() => ClaudeWork.citySummary().projects.find(p => p.name === 'Garden planner').milestones.find(m => m.name === 'First release').open.find(t => t.task === {json.dumps(T1)})").get('needsMock') is True)
    open_task(T1); pg.click('#pvTaskClaude'); pg.wait_for_timeout(200)
    ok("Claude's panel opens on Build it and says a mock comes first", pg.get_attribute('#ocTabBuild', 'aria-selected') == 'true' and words('#ocMock') == 'Claude makes a mock first')
    pg.click('#ocTabThink'); pg.wait_for_timeout(120)
    ok('on Think, that the round comes with one', words('#ocMock') == 'The round comes with a mock')
    pg.screenshot(path=str(SHOTS / '1302-mock-claude.png'), clip=pg.query_selector('.oc-panel').bounding_box())
    pg.click('#ocBrainstorm'); pg.wait_for_timeout(120)
    ok('and nothing with a brainstorm', not has('#ocMock'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)

    # ---------- the attack's rows: small icons to press (A2) ----------
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); ev("() => FullView.close()"); pg.wait_for_timeout(300)
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', [{task(T1)}.id]); }}"); pg.wait_for_timeout(300)
    k = lambda x, t: f'[data-key="{x}-{tid(t)}"]'
    look = lambda s: ev(f"() => {{ const e = document.querySelector({json.dumps(s)}), c = getComputedStyle(e), r = e.getBoundingClientRect(); return [e.textContent, e.getAttribute('aria-pressed'), c.backgroundColor, Math.round(r.width), e.title]; }}")
    on, off = look(k('k', T1)), look(k('n', T1))
    ok(f'two small icons with no words: the page pressed and filled, the hat not ({on}, {off})', on[:4] == ['', 'true', 'rgb(183, 165, 240)', 28] and off[0] == '' and off[1] == 'false' and off[2] == 'rgba(0, 0, 0, 0)')
    ok('each tooltip says what it does', on[4] == 'Needs a mock: Claude makes a mock first, before it builds. Click to take it off' and off[4] == 'Click if it needs a round: Claude then writes its wizard round first')
    pg.click(k('n', T1)); pg.wait_for_timeout(150)
    ok('the hat pressed marks the round, and the page then says the two come together', get(T1).get('needRound') is True and 'its round comes with a mock' in look(k('k', T1))[4])
    pg.click(k('k', T1)); pg.wait_for_timeout(150)
    ok('the page pressed again takes the mock off, the focus kept', 'needMock' not in get(T1) and ev("() => document.activeElement.dataset.key") == 'k-' + tid(T1))
    R1 = round_of('Save a Plan, Round 1')
    ev(f"() => {{ giveRound({task(T2)}, {{ title: 'Save a Plan, Round 1', file: 's.json', folder: '', q: {json.dumps(R1)}, a: null, marked: false, at: Date.now() }}); changed(getProject('{gp}'), {{ touch: false }}); Attack.refresh(); }}"); pg.wait_for_timeout(200)
    w = look(k('r', T2))
    ok(f'a round waiting shows its own gray hat, which opens it, and the page beside it ({w})', w[0] == '' and w[4].startswith('Round waits. Save a Plan, Round 1') and w[4].endswith('Click to open it in your wizard') and has(k('k', T2)) and not has(k('n', T2)))
    ev("() => { window.__wiz = ''; Rounds.wizard = (p, t) => { window.__wiz = t.text; }; }"); pg.click(k('r', T2))
    ok('a click opens its round', ev("() => window.__wiz") == T2)
    pg.click(k('k', T1)); pg.click(k('k', T3)); pg.mouse.move(5, 5); pg.wait_for_timeout(200)
    pg.screenshot(path=str(SHOTS / '1303-mock-attack.png'))

    # ---------- a running attack (M1, 6; C1) ----------
    states = lambda: ev(f"""() => {{
      const p = getProject('{gp}'), T = {json.dumps([T1, T2, T3])}, KIND = ['think', 'build', 'build'], at = Date.now() - 9e5; delete {task(T2)}.round;
      p.attacks = readAttacks({{ attacks: [{{ id: 'aX', at, folder: 'C:\\\\garden', tasks: T.map((x, i) => ({{ id: p.todos.find(t => t.text === x).id, key: 'k' + i, title: x, branch: 'attack/x-' + i, ra: '', ...(i === 1 ? {{}} : {{ mock: true }}) }})) }}] }}).attacks;
      const v = {{ id: 'aX', project: p.name, folder: 'C:\\\\garden', state: 'running', base: 'main', env: 'e', started: at, line: [], merge: {{}}, finish: {{}}, tasks: T.map((x, i) => ({{ key: 'k' + i, title: x, branch: 'attack/x-' + i, kind: KIND[i], thread: 'mcp:' + i, state: window.__st[i], why: window.__why[i] || '' }})) }};
      T3.why = () => ''; T3.watched = () => ({{ running: true, at: Date.now(), threads: [], attacking: 1, branches: [] }}); T3.attacksSaid = T3.watchedAttacks = () => [v]; T3.attacking = () => true; T3.watchedThread = () => null; Attack.fromWatch = () => {{}};
      setNeedMock({task(T2)}, true); setNeedMock({task(T1)}, true); setNeedMock({task(T3)}, true); setNeedRound({task(T1)}, true);
      changed(p, {{ touch: false }}); if (!Attack.isOpen()) Attack.open(); Attack._test.show('aX'); Attack.refresh();
      return [...document.querySelectorAll('.atk-row')].map(r => [r.querySelector('.atk-state').textContent, (r.querySelector('.atk-tile-sub') || {{ textContent: '' }}).textContent, (r.querySelector('.atk-state-why') || {{ textContent: '' }}).textContent, [...r.querySelectorAll('button')].map(b => b.textContent.trim())]); }}""")
    ev("() => { window.__st = ['working', 'working', 'working']; window.__why = []; }")
    got = states(); pg.wait_for_timeout(200)
    ok(f'a round with its mock, one working though marked after it started, and one making its mock ({got})', got[0][:2] == ['Building a wizard round', 'With its mock'] and got[1][0] == 'Working' and got[2][0] == 'Making a mock')
    ev("() => { window.__st = ['working', 'working', 'waiting']; window.__why = ['', '', 'The mock is ready: the icons on a bed, before and after.']; }")
    got = states()[0]; pg.wait_for_timeout(300)                    # first now, since it waits for him
    ok(f'its mock ready, it waits on you with what it shows, and has no Build it (C1) ({got})', got[0] == 'Waiting on you' and got[1] == 'Its mock is ready' and got[2] == 'The mock is ready: the icons on a bed, before and after.' and not any('Build it' in x or 'Carry on' in x for x in got[3]))
    ok("the leader says so", until(pg, lambda: 'has a mock for you.' in (words('#atkLeadLine') or '')))
    pg.screenshot(path=str(SHOTS / '1304-mock-running.png'))
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; setNeedMock({task(T2)}, false); setNeedMock({task(T3)}, false); setNeedRound({task(T1)}, false); changed(p, {{ touch: false }}); Attack.close(); }}")

    # ---------- Claude's Mocks note takes it off (B1) ----------
    pg.reload(); pg.wait_for_timeout(2200); quiet()
    ok('reading the city keeps the mark', get(T1).get('needMock') is True and 'needMock' not in get(T2))
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(600); pg.click('#setBack'); pg.wait_for_timeout(150)
    def send(name, **note):
        ev("([n, d]) => window.__subput('inbox/' + n, d)", [name, {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': T1, 'summary': 'A mock', 'changes': [{'do': 'add-note', 'task': T1, **note}]}])
        ev("() => ClaudeWork.pollNow()")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(450)
    ok('the row wears the page before it', has(f'{row} .mock-mark'))
    send('1-decision.json', kind='decision', title='Important decisions', text='1. A grid')
    ok('another note leaves the mark', until(pg, lambda: len(get(T1).get('notes') or []) == 1) and get(T1).get('needMock') is True)
    send('2-mock.json', kind='mocks', title='Mocks', text='1. grid.html')
    ok('its Mocks note takes the mark off, on the open building too', until(pg, lambda: 'needMock' not in get(T1)) and until(pg, lambda: not has(f'{row} .mock-mark')))
    pg.wait_for_timeout(300)
    mid = ev(f"() => {task(T1)}.notes.find(n => n.kind === 'mocks').id")
    dele = ev("() => { const b = [...document.querySelectorAll('#pvLeader .ld-del')].find(x => /Mocks/.test(x.title)); if (!b) return false; b.click(); return true; }")
    ok('Delete on that note, on Claude\'s page, brings the mark back', dele and until(pg, lambda: get(T1).get('needMock') is True) and mid not in [n['id'] for n in get(T1).get('notes') or []])
    ok('and Undo takes it off again with the note back', undo() and until(pg, lambda: 'needMock' not in get(T1)) and mid in [n['id'] for n in get(T1)['notes']])
    ev(f"() => {{ setNeedMock({task(T1)}, true); changed(getProject('{gp}'), {{ touch: false }}); }}")
    send('3-mock.json', kind='mocks', title='Mocks', text='1. grid.html\n2. grid-2.html')
    ok('marked for another mock, the note brought up to date takes it off again, still one note', until(pg, lambda: 'needMock' not in get(T1)) and sum(n.get('kind') == 'mocks' for n in get(T1)['notes']) == 1)
    ev(f"() => {{ const t = {task(T2)}; t.needMock = true; t.done = true; t.doneAt = Date.now(); }}")
    ok('a done task needs none', ev(f"() => needsMock({task(T2)})") is False)

    ok('no console errors', not errors, errors[:3])
    b.close()
