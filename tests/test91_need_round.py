"""Needs a round (0.3.25): his task "Third state: need decision round", designed in Needs a Wizard Round, Rounds 1 and 2.
A task is marked by hand as needing a wizard round, with no round yet or with its round answered (B2), by a box to tick
in the task panel's round spot, under its round's card (since 0.3.26, Wizard Button, Round 2, B1; a hat by its title,
A1a, in 0.3.25). Its rows, the hover and What is next wear the hat as a gray outline (L1), the chip saying
Needs a round (C2); Open in Claude starts on Think (B3); the copies and the summary say it; a new round, dropped or sent
by Claude, takes the mark off, and Undo brings it back. Esc in the panel leaves it, as it leaves pins."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, until, panel_row

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

def round_of(title, n=2):
    return {'config': {'title': title, 'tagline': 'x', 'needs_wizard': '0.3.0'},
            'questions': [{'id': 'A%d' % i, 'section': 'A', 'title': 'Q%d' % i, 'question': 'Which %d?' % i, 'options': ['Yes', 'No']} for i in range(1, n + 1)]}
def answered(r):
    qs = r['questions']
    return {'meta': {'tool': 'decision-wizard', 'wizard_title': r['config']['title'], 'total': len(qs), 'answered': len(qs), 'open': 0},
            'answers': [{'id': q['id'], 'section': 'A', 'issue': q['title'], 'status': 'picked', 'answer': 'Yes'} for q in qs], 'round': r}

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
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t91')) { sessionStorage.setItem('nc-t91', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); } } catch (e) {}")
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

    # ---------- the mark in the task panel: a box in the round's spot (0.3.26, Wizard Button, Round 2, B1) ----------
    open_task(T1)
    marks = ev("() => [...document.querySelectorAll('#pvSide .pv-mark')].map(b => b.dataset.mark)")
    ok(f'the title row keeps Pin as next and Star for the city, and no hat ({marks})', marks == ['pin', 'star'])
    ok("the box sits in the round's spot, under Shift", ev("() => !!document.querySelector('#pvSide .pv-round-slot > .pv-need-line > label.pv-need-row #pvTaskNeed')")
       and ev("() => { const f = document.querySelector('#pvSide .pv-fields').getBoundingClientRect(), b = document.querySelector('#pvSide .pv-need-row').getBoundingClientRect(); return b.top >= f.bottom; }"))
    ok('not ticked at first, its words Needs a round, with what it does', checked() is False and pg.text_content('#pvSide .pv-need-row').strip() == 'Needs a round'
       and pg.get_attribute('#pvSide .pv-need-row', 'title') == 'It asks Claude for a wizard round before any work, and Open in Claude starts on Think')
    u0, a0 = proj()['updatedAt'], len(proj()['activity'])
    pg.click(mark); pg.wait_for_timeout(200)
    ok('a click marks the task, ticked, the focus kept on it', get(T1).get('needRound') is True and checked() is True
       and ev("() => document.activeElement && document.activeElement.id") == 'pvTaskNeed')
    ok('a mark, not work: Updated stays and Activity writes nothing', proj()['updatedAt'] == u0 and len(proj()['activity']) == a0)
    ok('the hat by its words is an outline in the waiting gray (L1)', ev("() => { const e = document.querySelector('#pvSide .pv-need-row .hat-need'); return getComputedStyle(e).color === 'rgb(138, 131, 163)' && [...e.querySelectorAll('path')].every(p => getComputedStyle(p).fill === 'none' && getComputedStyle(p).stroke !== 'none'); }"))
    pg.screenshot(path=str(SHOTS / '910-panel-marked.png'), clip=pg.query_selector('#pvSide').bounding_box())
    pg.click('#pvSide .pv-need-row'); pg.wait_for_timeout(150)
    ok('a click on its words takes it off', 'needRound' not in get(T1) and checked() is False)
    pg.keyboard.press('Space'); pg.wait_for_timeout(150)
    ok('Space on the box marks it again', get(T1).get('needRound') is True and checked() is True)

    # Esc leaves it, as it leaves pins
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc in the panel leaves the mark, and has nothing to undo for it', get(T1).get('needRound') is True and 'undone' not in (ev("() => document.querySelector('#toast').textContent") or ''))

    # ---------- the rows, the chip, the card, All tasks, the hover (L1, C2) ----------
    ev(f"() => {{ setPin(getProject('{gp}'), {task(T1)}, true); FullView.render(); }}"); pg.wait_for_timeout(250); quiet()
    row = f'li.task[data-id="{tid(T1)}"] .round-hat'
    ok("the task's row wears the outline: a mark, not a button", ev(f"() => {{ const e = document.querySelector('{row}'); return !!e && e.tagName === 'SPAN' && e.classList.contains('hat-need') && e.title === 'Needs a round'; }}"))
    ok('in the waiting gray, drawn as an outline', ev(f"() => {{ const e = document.querySelector('{row}'); return getComputedStyle(e).color === 'rgb(138, 131, 163)' && getComputedStyle(e.querySelector('path')).fill === 'none'; }}"))
    ok('no other row wears one', ev("() => document.querySelectorAll('li.task .round-hat').length") == 1)
    ok('What is next says Needs a round, beside Pinned', pg.text_content('#pvNextRound').strip() == 'Needs a round' and ev("() => document.querySelector('#pvNextRound').tagName") == 'SPAN'
       and ev("() => !!document.querySelector('#pvNextRound .hat-need')"))
    pg.screenshot(path=str(SHOTS / '911-rows.png'))
    ev("() => FullView.close()"); pg.wait_for_timeout(300)
    ev(f"() => Bubble.open('{gp}')"); pg.wait_for_timeout(500)
    ok("the status card's row wears it", ev(f"() => !!document.querySelector('.b-todos li[data-id=\"{tid(T1)}\"] .round-hat.hat-need')"))
    pg.screenshot(path=str(SHOTS / '912-status-card.png'), clip=pg.query_selector('#bubble').bounding_box())
    ev("() => MapView.deselect()"); pg.wait_for_timeout(200)
    ev("() => AllTasks.open()"); pg.wait_for_timeout(400)
    ok("All tasks' row wears it", ev(f"() => !!document.querySelector('#atList .at-row[data-id=\"{tid(T1)}\"] .at-meta .round-hat.hat-need')"))
    ev("() => AllTasks.close()"); pg.wait_for_timeout(200)
    ev("() => MapView.setCam({ x: 0, y: 230, z: 2 })"); pg.wait_for_timeout(300)
    left = ev("() => document.querySelector('#mapWrap').getBoundingClientRect().left")
    a = ev(f"() => MapView.anchors('{gp}')")
    pg.mouse.move(left + a['topX'] - 30, (a['topY'] + a['baseY']) / 2); pg.mouse.move(left + a['topX'], (a['topY'] + a['baseY']) / 2)
    ok("the hover's next task line wears it", until(pg, lambda: ev("() => !!document.querySelector('#hoverTask:not([hidden]) .hat-need')")))
    pg.mouse.move(5, 5); pg.wait_for_timeout(200)

    # ---------- for Claude (B3, B1) ----------
    copy = ev(f"() => taskForClaude(getProject('{gp}'), {task(T1)})").split('\n')
    ok('Copy task says it needs a wizard round', 'Needs a wizard round before any work.' in copy)
    ms = ev(f"() => milestoneForClaude(getProject('{gp}'), getProject('{gp}').milestones.find(m => m.name === 'First release'))")
    ok("the milestone's copy says it under the task", 'Needs a wizard round before any work.' in ms)
    summ = ev(f"() => ClaudeWork.citySummary().projects.find(p => p.name === 'Garden planner').milestones.find(m => m.name === 'First release').open.find(t => t.task === {json.dumps(T1)})")
    ok('the city summary gives it needsRound', summ.get('needsRound') is True and 'round' not in summ)
    open_task(T1)
    pg.click('#pvTaskClaude'); pg.wait_for_timeout(200)
    ok('Open in Claude starts on Think for it (B3)', pg.get_attribute('#ocTabThink', 'aria-selected') == 'true')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)

    # ---------- a round arrives: dropped (W6) ----------
    R1 = round_of('Draw the beds, Round 1')
    drop('2026-12-12-draw-the-beds-round1.json', R1)
    t1 = get(T1)
    ok('a round dropped on the task takes the mark off: it waits for your answers now', t1.get('round') and 'needRound' not in t1)
    ok('the panel hides the mark while the round waits, and the row wears the gray hat', pg.locator(mark).count() == 0
       and ev(f"() => {{ const e = document.querySelector('{row}'); return !!e && e.tagName === 'BUTTON' && e.classList.contains('hat-open'); }}"))
    ok('Undo brings back the mark with no round', undo() and pg.wait_for_timeout(250) is None and not get(T1).get('round') and get(T1).get('needRound') is True)
    drop('2026-12-12-draw-the-beds-round1.json', answered(R1))
    ok('dropped again with its answers, the round is answered and the mark gone', get(T1)['round']['a'] and 'needRound' not in get(T1))

    # ---------- an answered round can be marked for its next one (B2) ----------
    ok('the mark shows again once the round is answered, under its card', pg.locator(mark).count() == 1 and checked() is False
       and ev("() => { const s = document.querySelector('#pvSide .pv-round-slot'); return s.firstElementChild.classList.contains('pv-round') && s.lastElementChild.matches('.pv-need-line') && !!s.lastElementChild.querySelector('#pvTaskNeed'); }"))
    ok('the row wears the teal hat until then', ev(f"() => document.querySelector('{row}').classList.contains('hat-done')"))
    pg.click(mark); pg.wait_for_timeout(200)
    ok('marked, the row wears the outline in place of the teal', ev(f"() => document.querySelector('{row}').classList.contains('hat-need')"))
    ok("the round's card keeps its own teal hat", ev("() => !!document.querySelector('#pvSide .pv-round-head .hat-done')"))
    pg.screenshot(path=str(SHOTS / '913-panel-answered-marked.png'), clip=pg.query_selector('#pvSide').bounding_box())
    copy = ev(f"() => taskForClaude(getProject('{gp}'), {task(T1)})").split('\n')
    ok('Copy task asks for its next round, with the answers after', 'Needs its next wizard round before any work.' in copy and any(l.startswith('## Wizard round: Draw the beds, Round 1') for l in copy))
    pg.click('#pvRoundRemove'); pg.wait_for_timeout(200)
    ok('Remove takes the round off and leaves the mark', not get(T1).get('round') and get(T1).get('needRound') is True)
    ok("Remove's Undo brings the round back, marked", undo() and pg.wait_for_timeout(250) is None and get(T1).get('round') and get(T1).get('needRound') is True)

    # ---------- Claude's add-round (W1) ----------
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ev("() => FullView.close()"); pg.wait_for_timeout(300)
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(600)
    pg.click('#setBack'); pg.wait_for_timeout(150)
    ok('the Claude folder connects', ev("() => ClaudeWork.state()") == 'on')
    R2 = round_of('Draw the beds, Round 2')
    ev(f"() => window.__subput('wizard-rounds/2026-12-12-draw-the-beds-round2.json', {json.dumps(R2)})")
    ev(f"""() => window.__subput('inbox/2026-12-12-1900-garden.json', {{ app: 'nullovation-city', kind: 'change', version: 1, project: 'Garden planner', summary: 'Round 2',
         changes: [{{ do: 'add-round', task: {json.dumps(T1)}, file: '2026-12-12-draw-the-beds-round2.json' }}] }})""")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(450)
    ev("() => ClaudeWork.pollNow()")
    ok("Claude's add-round replaces the round and takes the mark off", until(pg, lambda: ev(f"() => {{ const t = {task(T1)}; return !!t.round && t.round.title === 'Draw the beds, Round 2'; }}")) and 'needRound' not in get(T1))
    pg.wait_for_timeout(300)
    panel_row(pg, T1)
    ok("its Undo, on the round over the panel's box, puts back the answered round and the mark",
       ev("() => { const b = document.querySelector('#pvLeader .lc-part[data-t=\"wizard\"] .ld-undo'); if (!b) return false; b.click(); return true; }")
       and pg.wait_for_timeout(300) is None and get(T1)['round']['title'] == 'Draw the beds, Round 1' and get(T1).get('needRound') is True)

    # ---------- kept, and only where it may be ----------
    pg.reload(); pg.wait_for_timeout(2200)
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    ok('reading the city keeps the mark', get(T1).get('needRound') is True)
    ev(f"() => {{ const t = {task(T2)}; t.needRound = true; t.done = true; t.doneAt = Date.now(); }}")
    ok('a done task wears no hat and has no mark', ev(f"() => hatOf({task(T2)})") == '' and ev(f"() => needsRound({task(T2)})") is False)
    ev(f"() => {{ const t = {task(T3)}; t.round = {{ title: 'W', file: 'w.json', folder: '', q: {json.dumps(R1)}, a: null, marked: false, at: Date.now() }}; t.needRound = true; }}")
    ok('a round waiting for your answers outweighs a mark left on it: the gray hat', ev(f"() => hatOf({task(T3)})") == 'open')

    ok('no console errors', not errors, errors[:3])
    b.close()
