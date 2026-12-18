"""All tasks (All tasks, Rounds 1 to 3): every open task in the city in one list, with shifts: Create, Think or Errand on
a task, one or none. Since 0.1.64 (SideBar Cleanup) a large panel docked on the map's left like the project view, with
the side bar's lists beside it, rather than in the side bar. Reworked after he used it (All Tasks, Round 4, A1: "A place
to finish tasks"): one column of buildings with every open task under its building, a building picked from a dropdown,
a task opening beside the list with Enter in its panel, and Claude at work on a task's row; with the UX inspection's
fixes in its scope (F9.3 to F9.5, F9.7, F9.10, F9.12)."""
import json
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SHOTS, TEST_CITY, open_settings, close_settings, set_due, until

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN = 'C:\\Users\\me\\garden'
def S(session, state, mins=0, **kw):
    """A session file as the hooks write it, in Garden planner's folder, last heard from mins minutes ago."""
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script(FAKE)                            # a Claude folder held in memory, for Claude at work on a row (Round 4, C1)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    task = lambda pid, text: f"getProject('{pid}').todos.find(t => t.text === {json.dumps(text)})"
    get = lambda pid, text: ev(f"() => JSON.parse(JSON.stringify({task(pid, text)} || null))")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; document.querySelectorAll('#gusSay, #pxSay').forEach(e => e.hidden = true); }")
    rows = lambda: ev("() => [...document.querySelectorAll('#atList .at-row')].map(r => r.querySelector('.at-task').firstChild.textContent)")
    groups = lambda: ev("() => [...document.querySelectorAll('#atList > section > .at-gh')].map(h => (h.querySelector('.at-nm') || h).textContent.replace(/\\d+$/, ''))")
    blur = lambda: ev("() => document.activeElement && document.activeElement.blur()")
    def settle(js):                                      # the words field redraws once typing pauses: wait for it, up to 3 seconds
        try: pg.wait_for_function(js, timeout=3000)
        except Exception: pass
    count_is = lambda n: f"() => document.querySelectorAll('#atList .at-row').length === {n}"
    nth_day = lambda n: (date.today() + timedelta(days=n)).isoformat()
    quiet()

    # ---------- the shift on a task: the model ----------
    m = ev("() => readTaskMarks('+create Fix the export')")
    ok('+create in a line gives the shift and leaves the title', m['shift'] == 'create' and m['title'] == 'Fix the export')
    ok('the start of a shift is enough: +t is Think, +err is Errand',
       ev("() => readTaskMarks('Plan it +t').shift") == 'think' and ev("() => readTaskMarks('+err Buy milk').shift") == 'errand')
    ok('a + word that names no shift stays in the title, and so do +1 and C++ (K4: none can be added)',
       ev("() => { const r = readTaskMarks('Learn +music in C++ for +1 day'); return r.shift === '' && r.title === 'Learn +music in C++ for +1 day'; }"))
    ok('the line under an add field says the shift it read', 'Shift: Errand' in ev(f"() => readTaskLine('Buy seeds +errand', {{ project: getProject('{gp}') }}).parts.join(' | ')"))
    ok('the empty field names the mark', ev("() => { const el = document.createElement('p'); taskLineHint(el, '', {}); return el.textContent; }").endswith('+create shift'))
    ok('reading a city keeps a shift and drops one it does not know (K4)',
       ev("() => { const ps = sanitizeProjects([{ name: 'X', todos: [{ text: 'a', shift: 'think' }, { text: 'b', shift: 'banana' }], milestones: [] }]).map(x => x.p); return ps[0].todos[0].shift === 'think' && !('shift' in ps[0].todos[1]); }"))
    ok('a tasks file and a plan carry a shift',
       ev("() => readTasks({ tasks: [{ text: 'a', shift: 'errand' }, { text: 'b', shift: 'x' }] }).tasks.map(t => t.shift).join(',')") == 'errand,'
       and ev("() => readPlan({ name: 'P', milestones: [{ name: 'M', tasks: [{ text: 'a', shift: 'create' }] }] }).milestones[0].tasks[0].shift") == 'create')

    # the city for the rest: dated tasks, shifts, a star, a building behind its pace
    ev(f"""() => {{
      const P = getProject('{gp}'), N = getProject('{nc}');
      const T = (p, text) => p.todos.find(t => t.text === text);
      Object.assign(T(P, 'Draw the beds on a grid'), {{ due: '{nth_day(-3)}', shift: 'create' }});
      Object.assign(T(P, 'Save a plan as a file'), {{ due: '{nth_day(0)}', shift: 'create', description: 'Write it as JSON next to the beds' }});
      Object.assign(T(N, 'Try the project view for a week'), {{ due: '{nth_day(1)}', shift: 'think' }});
      Object.assign(T(P, 'Publish the app'), {{ due: '{nth_day(30)}', shift: 'errand' }});
      Object.assign(T(N, 'Build the block art skill'), {{ shift: 'create' }});
      Object.assign(T(N, 'Round 3: decide the block art loop'), {{ shift: 'think' }});
      const ms = N.todos[0].milestoneId;
      for (const x of ['Extra one', 'Extra two', 'Extra three']) N.todos.push(Object.assign(todo(x, ms)));
      normalizeOrder(N);
      setStar(N, T(N, 'Build the block art skill'), true);
      N.urgency = {{ system: 'pace', days: 1, lastWorked: Date.now() - 6 * 86400000, pickedAt: Date.now() - 20 * 86400000 }};
      changed(N); changed(P);
    }}""")
    quiet()
    ok('the city: Nullovation City is behind its pace', ev(f"() => Garbage.breakdown(getProject('{nc}')).sys > 0"))

    copy = ev(f"() => taskForClaude(getProject('{nc}'), {task(nc, 'Try the project view for a week')})")
    ok('Copy task carries the shift', 'Shift: Think' in copy)
    ok('and a task with none carries no Shift line', 'Shift:' not in ev(f"() => taskForClaude(getProject('{gp}'), {task(gp, 'Add plant icons')})"))
    mcopy = ev(f"() => milestoneForClaude(getProject('{gp}'), getProject('{gp}').milestones[0])")
    ok("a milestone's copy names each open task's shift", '### Draw the beds on a grid' in mcopy and mcopy.count('Shift: Create') == 2)
    summ = ev("() => ClaudeWork.citySummary()")
    open_gp = [t for g in next(x for x in summ['projects'] if x['name'] == 'Garden planner')['milestones'] for t in g['open']]
    ok("the summary for Claude has each open task's shift, in words", next(t for t in open_gp if t['task'] == 'Publish the app')['shift'] == 'Errand'
       and 'shift' not in next(t for t in open_gp if t['task'] == 'Add plant icons'))
    before = ev(f"() => [getProject('{gp}').updatedAt, getProject('{gp}').activity.length]")
    ev(f"() => setShift(getProject('{gp}'), {task(gp, 'Tune the watering reminders')}, 'think')")
    ok('setting a shift is not work: Updated and Activity stay', ev(f"() => [getProject('{gp}').updatedAt, getProject('{gp}').activity.length]") == before
       and get(gp, 'Tune the watering reminders')['shift'] == 'think')
    ev(f"() => setShift(getProject('{gp}'), {task(gp, 'Tune the watering reminders')}, '')")
    ok('and an empty one takes it off', 'shift' not in get(gp, 'Tune the watering reminders'))

    # ---------- where a shift shows ----------
    ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(500)
    ok("the status card's row wears its small mark", ev("() => { const li = [...document.querySelectorAll('#bubble .b-todos li')].find(l => l.textContent.includes('Draw the beds')); const m = li && li.querySelector('.shift-mark.small.shift-create'); return !!m && m.getAttribute('aria-label') === 'Shift: Create'; }"))
    ev("() => QuickAdd.open()"); pg.fill('#quickAddIn', 'Buy seed packets +errand'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok("the line over the map reads +errand, for the selected building", (get(gp, 'Buy seed packets') or {}).get('shift') == 'errand')
    ev("() => MapView.deselect()")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(600)
    ok("the project view's row wears its small mark", ev("() => { const r = [...document.querySelectorAll('.task')].find(l => l.textContent.includes('Publish the app')); return !!r && !!r.querySelector('.shift-mark.small.shift-errand'); }"))
    ev(f"() => FullView.close()"); pg.wait_for_timeout(200)
    ev(f"() => FullView.open('{nc}')"); pg.wait_for_timeout(600)
    ok('What is next wears the full mark of its task', ev("() => { const b = document.querySelector('.pv-next'); const m = b && b.querySelector('.pv-next-shift.shift-mark.full.shift-create'); return !!m && b.textContent.includes('Build the block art skill') && m.textContent === 'Create'; }"))
    ev(f"() => FullView.close()"); pg.wait_for_timeout(200)

    # the task panel's Shift row: a click picks, a second click takes it off, Esc undoes, and alone it is not work
    up = ev(f"() => getProject('{gp}').updatedAt")
    ev(f"() => FullView.openTask('{gp}', {task(gp, 'Publish the app')}.id)"); pg.wait_for_timeout(600)
    ok('the task panel has a Shift row with the three, its own pressed',
       ev("() => [...document.querySelectorAll('#pvSide .pv-shift')].map(b => b.dataset.shift + ':' + b.getAttribute('aria-pressed')).join(' ')") == 'create:false think:false errand:true')
    pg.click('#pvSide .pv-shift[data-shift="think"]'); pg.wait_for_timeout(150)
    ok('a click picks another, and the focus stays on it', get(gp, 'Publish the app')['shift'] == 'think'
       and ev("() => document.activeElement.dataset.shift") == 'think' and ev("() => document.querySelector('#pvSide .pv-shift[data-shift=\"think\"]').getAttribute('aria-pressed')") == 'true')
    pg.click('#pvSide .pv-shift[data-shift="think"]'); pg.wait_for_timeout(150)
    ok('a click on the pressed one takes it off', 'shift' not in get(gp, 'Publish the app'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc in the panel undoes it, as every edit there', get(gp, 'Publish the app')['shift'] == 'errand')
    ev(f"() => FullView.openTask('{gp}', {task(gp, 'Publish the app')}.id)"); pg.wait_for_timeout(500)
    pg.click('#pvSide .pv-shift[data-shift="create"]'); pg.wait_for_timeout(150)
    pg.click('#pvSide .pv-top button[title="Close"]'); pg.wait_for_timeout(300)
    ok('closing the panel after a shift alone leaves Updated', ev(f"() => getProject('{gp}').updatedAt") == up and get(gp, 'Publish the app')['shift'] == 'create')
    pg.screenshot(path=str(SHOTS / '350-task-shift.png'))
    ev(f"() => {{ setShift(getProject('{gp}'), {task(gp, 'Publish the app')}, 'errand'); FullView.close(); }}"); pg.wait_for_timeout(300)
    quiet()

    # ---------- the panel: ways in and out ----------
    foot = ev("() => [...document.querySelectorAll('.sb-foot button')].map(b => b.id)")
    ok('A1 an All tasks button at the side bar\'s foot, before Leaders, Reports and Settings', foot == ['btnOpenAllTasks', 'btnOpenLeaders', 'btnOpenReports', 'btnOpenSettings'])
    ok('its tooltip names L', ev("() => document.querySelector('#btnOpenAllTasks').title") == 'All tasks (L)')
    ev("() => document.querySelector('#menu').scrollTop = 1e6"); pg.wait_for_timeout(150)
    box = pg.locator('.sb-foot').bounding_box(); pg.screenshot(path=str(SHOTS / '351-foot.png'), clip={'x': 0, 'y': box['y'] - 30, 'width': 292, 'height': box['height'] + 60})
    pg.click('#btnOpenAllTasks'); pg.wait_for_timeout(300)
    geo = ev("() => { const a = document.querySelector('#allTasks').getBoundingClientRect(), w = document.querySelector('#mapWrap').getBoundingClientRect(); return [Math.round(a.left - w.left), Math.round(a.width), Math.round(a.height - w.height), document.querySelector('#mapWrap').contains(document.querySelector('#allTasks'))]; }")
    ok(f'SideBar Cleanup: it opens as a large panel docked on the map\'s left, like the project view ({geo})', pg.is_visible('#allTasks') and geo == [0, 880, 0, True])
    ok('and the side bar keeps its lists beside it (level 0), the map in view past it', pg.is_visible('#sbLists') and pg.is_visible('#btnRecap') and pg.is_visible('#map')
       and ev("() => document.querySelector('#btnOpenAllTasks').getAttribute('aria-expanded')") == 'true')
    ok('the focus goes to the panel, not the field, so L closes it again', ev("() => document.activeElement.id") == 'allTasks')
    pg.click('#atClose'); pg.wait_for_timeout(200)
    ok('its close button closes it, the focus back on the button', not pg.is_visible('#allTasks') and pg.is_visible('#sbLists') and ev("() => document.activeElement.id") == 'btnOpenAllTasks')
    pg.click('#btnOpenAllTasks'); pg.wait_for_timeout(250); pg.click('#btnOpenAllTasks'); pg.wait_for_timeout(250)
    ok('the button opens it and closes it again', not pg.is_visible('#allTasks'))
    blur(); pg.keyboard.press('Escape')
    pg.keyboard.press('KeyL'); pg.wait_for_timeout(250)
    ok('A1 L opens it', pg.is_visible('#allTasks'))
    blur(); pg.keyboard.press('KeyL'); pg.wait_for_timeout(250)
    ok('and L again closes it', not pg.is_visible('#allTasks'))
    pg.keyboard.press('KeyL'); pg.wait_for_timeout(200); blur(); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes it', not pg.is_visible('#allTasks'))
    pg.click('#search'); pg.keyboard.press('KeyL'); pg.wait_for_timeout(200)
    ok('L typed in a field does nothing', not pg.is_visible('#allTasks') and ev("() => document.querySelector('#search').value") == 'l')
    pg.fill('#search', ''); blur()
    pg.keyboard.press('KeyL'); pg.wait_for_timeout(200); pg.keyboard.press('KeyL'); pg.wait_for_timeout(200)
    ok('L, then L again with nothing in between: open, then closed', not pg.is_visible('#allTasks'))
    blur(); pg.keyboard.press('KeyL'); pg.keyboard.press('Comma'); pg.wait_for_timeout(250)
    ok('SideBar Cleanup: Settings opens in the side bar and leaves it open on the map, a level apart', pg.is_visible('#settings') and pg.is_visible('#allTasks'))
    blur(); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes All tasks first, over the side bar\'s panel', not pg.is_visible('#allTasks') and pg.is_visible('#settings'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    blur(); pg.keyboard.press('KeyR'); pg.wait_for_timeout(250); blur(); pg.keyboard.press('KeyL'); pg.wait_for_timeout(250)
    ok('Reports and All tasks show together too', pg.is_visible('#reports') and pg.is_visible('#allTasks') and not pg.is_visible('#sbLists'))
    blur(); pg.keyboard.press('KeyR'); pg.wait_for_timeout(250)
    ok('and R closes Reports, the lists back beside All tasks', not pg.is_visible('#reports') and pg.is_visible('#sbLists') and pg.is_visible('#allTasks'))
    ev("() => AllTasks.close()"); pg.wait_for_timeout(150)
    ok('the controls guide names L', 'L opens and closes the list' in ev("() => document.querySelector('#setHelp').textContent"))

    # ---------- what it shows (All Tasks, Round 4: one column of buildings) ----------
    ev("() => AllTasks.open()"); pg.wait_for_timeout(300)
    today = date.today(); end = today - timedelta(days=(today.weekday() - 5) % 7) + timedelta(days=7)
    week = sum(1 for n in (0, 1) if today + timedelta(days=n) < end)
    ok('D1 the count line: open, overdue, due this week', pg.inner_text('#atSum') == f'13 open, 1 overdue, {week} due this week', pg.inner_text('#atSum'))
    g = groups()
    ok('B2 the starred task first, in its own purple card', g[0] == 'Starred' and pg.is_visible('#atList .at-star') and rows()[0] == 'Build the block art skill', g)
    ok('and not again further down', rows().count('Build the block art skill') == 1)
    ok('Round 4, B1: no day groups and no No due date', not ev("() => !!document.querySelector('#atList [data-group], #atList .at-nodate')")
       and not any(x in g for x in ('Overdue', 'Today', 'Tomorrow', 'Later', 'No due date')), g)
    order = ev("""() => DB.projects.filter(p => openTasks(p).length).map(p => [p.name, { red: 0, yellow: 1 }[urgencyOf(p).color] ?? 2])
      .sort((a, b) => a[1] - b[1] || a[0].localeCompare(b[0])).map(x => x[0])""")
    ok(f'every building with its tasks, dated or not: the red first, then the yellow, then the rest, by name ({g[1:]})', g[1:] == order and g[1:] == ['Garden planner', 'Nullovation City'])
    bld = lambda name: ev(f"() => {{ const s = [...document.querySelectorAll('#atList .at-bld')].find(x => x.querySelector('.at-nm').textContent === {json.dumps(name)}); return s ? [...s.querySelectorAll('.at-row')].map(r => r.querySelector('.at-task').firstChild.textContent) : null; }}")
    more = lambda name: ev(f"() => {{ const s = [...document.querySelectorAll('#atList .at-bld')].find(x => x.querySelector('.at-nm').textContent === {json.dumps(name)}); const m = s && s.querySelector('.at-more'); return m ? m.textContent : ''; }}")
    ok('in a building, those due soon or late first, the latest first, then its own order: what its status card puts first',
       bld('Garden planner') == ['Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons'], bld('Garden planner'))
    ok('and a dated task stays with its building', bld('Nullovation City') == ['Try the project view for a week', 'Round 3: decide the block art loop', 'Make block art for each project'], bld('Nullovation City'))
    ok('C3 kept: 3 a building, then Show all', more('Garden planner') == 'Show all 6' and more('Nullovation City') == 'Show all 6', [more('Garden planner'), more('Nullovation City')])
    meta = lambda text: ev(f"() => {{ const r = [...document.querySelectorAll('#atList .at-row')].find(r => r.querySelector('.at-task').firstChild.textContent === {json.dumps(text)}); return r ? r.querySelector('.at-meta').textContent : null; }}")
    ok('a late task says how late, in red', ev("() => !!document.querySelector('#atList .at-bld .due.late')") and '! 3 days overdue' in meta('Draw the beds on a grid'))
    ok('a task due today or tomorrow says so', meta('Save a plan as a file').endswith('TodayFirst release') and 'Tomorrow' in meta('Try the project view for a week'), [meta('Save a plan as a file'), meta('Try the project view for a week')])
    ok('B1 a row under its building says its milestone, after its shift', meta('Draw the beds on a grid').startswith('Create') and meta('Draw the beds on a grid').endswith('First release')
       and 'Garden planner' not in meta('Draw the beds on a grid'))
    ok('the starred row says its project and milestone', meta('Build the block art skill').endswith('Nullovation City · Block art'), meta('Build the block art skill'))
    ok('an undated row says its milestone only', meta('Make block art for each project') == 'Block art')
    pg.click('#atList .at-bld .at-more')
    ok('Show all opens the rest in place, the focus on the first of them', len(bld('Garden planner')) == 6 and not more('Garden planner')
       and ev("() => document.activeElement.textContent") == 'Tune the watering reminders', bld('Garden planner'))
    later = today + timedelta(days=30)
    ok('a task due later names its day', ev(f"() => weekdayOf('{later.isoformat()}') + ' ' + fmtDate(parseYmd('{later.isoformat()}'))") in meta('Publish the app'))
    cols = ev("() => [...document.querySelectorAll('#atList > section')].map(c => Math.round(c.getBoundingClientRect().left))")
    ok(f'Round 4, B1 (two columns changed: "a full on[e]"): one column, every section on the same left ({cols})', max(cols) - min(cols) <= 6 and not ev("() => !!document.querySelector('#atList .at-col')"))
    pg.screenshot(path=str(SHOTS / '352-all-tasks.png'))
    hgt = ev("() => document.getElementById('atList').getBoundingClientRect().bottom")
    pg.set_viewport_size({'width': 1440, 'height': max(900, int(hgt) + 60)}); pg.wait_for_timeout(300)
    pg.screenshot(path=str(SHOTS / '353-all-tasks-list.png'), clip={'x': 290, 'y': 0, 'width': 882, 'height': max(900, int(hgt) + 40)})
    pg.set_viewport_size({'width': 1440, 'height': 900}); pg.wait_for_timeout(200)
    ev("() => AllTasks.close(); AllTasks.open()"); pg.wait_for_timeout(200)
    ok('it opens on everything each time, folds and all (L1: opening on the last pick left out)', len(bld('Garden planner')) == 3)

    # the shift chips
    chips = lambda: ev("() => [...document.querySelectorAll('#atShifts .at-chip')].map(c => c.dataset.shift + ':' + c.querySelector('.n').textContent + ':' + c.getAttribute('aria-pressed')).join(' ')")
    ok('L1 a chip for each shift with its count, and No shift', chips() == 'create:3:false think:2:false errand:2:false none:6:false', chips())
    pg.click('#atShifts [data-shift="create"]'); pg.wait_for_timeout(200)
    ok('a click shows one shift across the city', sorted(rows()) == sorted(['Build the block art skill', 'Draw the beds on a grid', 'Save a plan as a file']), rows())
    ok('and the rows drop their marks, every one being that shift', not ev("() => !!document.querySelector('#atList .at-meta .shift-mark')"))
    ok('the count line counts what the list shows', pg.inner_text('#atSum').startswith('3 open, 1 overdue'), pg.inner_text('#atSum'))
    ok('a pressed chip\'s count in the chip\'s own ink (F9.12)', ev("() => getComputedStyle(document.querySelector('#atShifts [data-shift=\"create\"] .n')).color") == ev("() => getComputedStyle(document.querySelector('#atShifts [data-shift=\"create\"]')).color"))
    opts = lambda: ev("() => [...document.querySelectorAll('#atBldList .at-opt')].map(o => o.querySelector('.at-opt-nm').textContent + ':' + o.querySelector('.n').textContent).join(' ')")
    ok('the building dropdown counts the shift picked, only buildings with one listed', opts() == 'All buildings:3 Garden planner:2 Nullovation City:1', opts())
    pg.screenshot(path=str(SHOTS / '354-create.png'))
    pg.click('#atShifts [data-shift="create"]'); pg.wait_for_timeout(200)
    ok('a second click shows every shift', len(rows()) == 7, rows())

    # Round 4, B1: the building, from a dropdown (his note: "You pick a building from a drop down.")
    ok('Round 4, B1: a dropdown in place of the tiles, saying All buildings and its count', not ev("() => !!document.querySelector('#atTiles, .at-tile')")
       and pg.inner_text('#atBldBtn').replace('\n', ' ').split() == ['All', 'buildings', '13', '▾'] and ev("() => document.querySelector('#atBldBtn').getAttribute('aria-haspopup')") == 'listbox')
    pg.click('#atBldBtn'); pg.wait_for_timeout(150)
    ok('a click opens it: All buildings, then each building with open tasks, by name, with its count', pg.is_visible('#atBldList') and opts() == 'All buildings:13 Garden planner:6 Nullovation City:7'
       and ev("() => document.querySelector('#atBldBtn').getAttribute('aria-expanded')") == 'true', opts())
    ok('F9.3: each building named, with its picture', ev("() => [...document.querySelectorAll('#atBldList .at-opt[data-p]')].every(o => o.querySelector('.at-pic > *') && o.querySelector('.at-opt-nm').textContent)"))
    ok('the focus on the one picked', ev("() => document.activeElement.dataset.k") == 'bld-all')
    pg.locator('#atBldList .at-opt', has_text='Garden planner').hover(); pg.wait_for_timeout(100)
    ok('pointing at a building lights it on the map (D1)', ev("() => MapView._lit()") == gp)
    pg.screenshot(path=str(SHOTS / '357-building-pick.png'))
    pg.focus('#atBldList .at-opt[data-k="bld-all"]'); pg.keyboard.press('ArrowDown'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok('the arrow keys and Enter pick one: only its tasks, all of them, the list closed and the focus back on the dropdown',
       set(ev("() => [...document.querySelectorAll('#atList .at-row')].map(r => r.dataset.p)")) == {gp} and len(rows()) == 6 and not pg.is_visible('#atBldList')
       and ev("() => document.activeElement.id") == 'atBldBtn' and pg.inner_text('#atBldBtn').split('\n')[0].startswith('Garden planner'))
    ok('the chips count within it', chips().startswith('create:2:false think:0:false errand:2:false'), chips())
    pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(100)
    ok('the down arrow on it opens it, the picked one focused', pg.is_visible('#atBldList') and ev("() => document.activeElement.dataset.k") == 'bld-' + gp)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc closes the list first, All tasks staying, the focus on the dropdown', not pg.is_visible('#atBldList') and pg.is_visible('#allTasks') and ev("() => document.activeElement.id") == 'atBldBtn')
    pg.click('#atBldBtn'); pg.wait_for_timeout(100); pg.mouse.click(700, 700); pg.wait_for_timeout(100)
    ok('a click elsewhere closes it', not pg.is_visible('#atBldList') and ev("() => AllTasks._state().building") == gp)
    pg.click('#atBldBtn'); pg.click(f'#atBldList [data-p="{nc}"]'); pg.wait_for_timeout(200)
    ok('a building picked shows all its tasks, unfolded', len(bld('Nullovation City')) == 6 and not ev("() => !!document.querySelector('#atList .at-more')"), bld('Nullovation City'))
    pg.click('#atBldBtn'); pg.click('#atBldList [data-k="bld-all"]'); pg.wait_for_timeout(200)
    ok('All buildings shows every building', len(rows()) == 7 and ev("() => AllTasks._state().building") == '')

    # D1 the words field
    pg.fill('#atFind', 'json'); settle(count_is(1))
    ok('D1 the words field finds a task by its description', rows() == ['Save a plan as a file'])
    pg.fill('#atFind', 'move in'); pg.wait_for_timeout(300); settle(count_is(1))
    ok('by its milestone', rows() == ['Try the project view for a week'])
    pg.fill('#atFind', 'garden'); settle(count_is(6))
    ok('by its project, with nothing folded', len(rows()) == 6 and not ev("() => !!document.querySelector('#atList .at-more')"), rows())
    ok('the focus stays in the field while typing', ev("() => document.activeElement.id") == 'atFind')
    pg.fill('#atFind', 'zzz'); settle("() => !!document.querySelector('#atList .at-empty')")
    ok('nothing fits: it says so, with a way back', pg.inner_text('#atList .at-empty') == 'No task fits.')
    pg.click('#atList button'); pg.wait_for_timeout(200)
    ok('Show every task clears the field', ev("() => document.querySelector('#atFind').value") == '' and len(rows()) == 7)

    # sorting: No shift, and one click on a shift
    pg.click('#atShifts [data-shift="none"]'); pg.wait_for_timeout(200)
    ok('No shift gathers the untagged tasks', rows() == ['Add plant icons', 'Tune the watering reminders', 'Make block art for each project', 'Extra one', 'Extra two'], rows())
    first = pg.locator('#atList .at-row').first
    ok('a row with no shift wears the hollow mark, without being pointed at (Shifts UX, C1)', first.locator('.shift-mark.none').is_visible()
       and ev("() => document.querySelectorAll('#atList .at-row .shift-mark.none').length") == 5)
    hl = ev("() => { const r = document.querySelector('#atList .at-row'); const a = r.querySelector('.shift-mark.none').getBoundingClientRect(), b = r.querySelector('.at-where').getBoundingClientRect(); return [Math.round(a.top), Math.round(b.top)]; }")
    ok(f'F9.10: the hollow mark sits on its milestone\'s line ({hl})', abs(hl[0] - hl[1]) <= 4)
    first.locator('.shift-mark.none').click(); pg.wait_for_timeout(150)
    ok('a click opens the three-part pick by it, the focus on Create', pg.is_visible('.shift-pop')
       and pg.locator('.shift-pop .sp-b').all_inner_texts() == ['Create', 'Think', 'Errand'] and ev("() => document.activeElement.dataset.shift") == 'create')
    pg.screenshot(path=str(SHOTS / '355-sort.png'))
    up = ev(f"() => getProject('{gp}').updatedAt")
    pg.keyboard.press('ArrowRight'); pg.keyboard.press('ArrowRight'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok('L1 a click tags it, and it leaves the untagged', get(gp, 'Add plant icons')['shift'] == 'errand' and 'Add plant icons' not in rows())
    ok('the focus goes on to the next row to sort', ev("() => document.activeElement.textContent") == 'Tune the watering reminders')
    ok('tagging is not work', ev(f"() => getProject('{gp}').updatedAt") == up)
    pg.click('#atShifts [data-shift="none"]'); pg.wait_for_timeout(200)

    # F9.5 a shift given by mistake changes from its full mark
    mark = '#atList .at-row[data-id="%s"] .at-meta .shift-mark' % ev(f"() => {task(gp, 'Draw the beds on a grid')}.id")
    ok('F9.5: a row\'s full mark is a button, named for what it does', ev(f"() => {{ const m = document.querySelector('{mark}'); return m.tagName + '|' + m.className + '|' + m.getAttribute('aria-label'); }}")
       == 'BUTTON|shift-mark full shift-create|Shift: Create. Change it: Draw the beds on a grid')
    pg.click(mark); pg.wait_for_timeout(150)
    ok('a click opens the same pick, "Change its shift", its own filled and focused', pg.is_visible('.shift-pop') and pg.inner_text('.shift-pop .lbl') == 'Change its shift'
       and ev("() => document.activeElement.dataset.shift") == 'create' and ev("() => document.querySelector('.shift-pop .sp-b.on').dataset.shift") == 'create')
    pg.click('.shift-pop .sp-b[data-shift="think"]'); pg.wait_for_timeout(200)
    ok('a pick changes it, the focus back on the row\'s mark', get(gp, 'Draw the beds on a grid')['shift'] == 'think'
       and ev("() => document.activeElement.className") == 'shift-mark full shift-think')
    pg.click(mark); pg.click('.shift-pop .sp-b[data-shift="think"]'); pg.wait_for_timeout(200)
    ok('a click on its own takes it off, the hollow mark in its place with the focus', 'shift' not in get(gp, 'Draw the beds on a grid')
       and ev("() => document.activeElement.className") == 'shift-mark none')
    ev(f"() => setShift(getProject('{gp}'), {task(gp, 'Draw the beds on a grid')}, 'create')"); pg.wait_for_timeout(150)

    # D1 pointing at a row lights its building; the arrows, Enter and Space
    pg.locator('#atList .at-row', has_text='Draw the beds on a grid').hover(); pg.wait_for_timeout(150)
    ok('D1 pointing at a row lights its building on the map', ev("() => MapView._lit()") == gp)
    pg.mouse.move(1350, 500); pg.wait_for_timeout(150)
    ok('and moving off puts it out', ev("() => MapView._lit()") is None)
    cam0 = ev(f"() => MapView.anchors('{gp}')")
    pg.focus('#atFind'); pg.keyboard.press('ArrowDown')
    ok('D1 the down arrow goes from the field to the first row', ev("() => document.activeElement.textContent") == 'Build the block art skill')
    pg.keyboard.press('ArrowDown')
    ok('and on to the next', ev("() => document.activeElement.textContent") == 'Draw the beds on a grid' and ev("() => MapView._lit()") == gp)
    bg = ev("() => getComputedStyle(document.activeElement.closest('.at-row')).backgroundColor")
    ok(f'F9.7: the focused row shows as a row, lit as when pointed at ({bg})', bg not in ('rgba(0, 0, 0, 0)', 'transparent'))
    pg.keyboard.press('ArrowUp'); pg.keyboard.press('ArrowUp')
    ok('up from the first row goes back to the field', ev("() => document.activeElement.id") == 'atFind')
    pg.keyboard.press('ArrowDown'); pg.keyboard.press('ArrowDown'); pg.keyboard.press('ArrowDown')
    ok('the third row', ev("() => document.activeElement.textContent") == 'Save a plan as a file')
    ok('and the map stays where it is: the list keeps its arrow keys', ev(f"() => MapView.anchors('{gp}')") == cam0)
    acts = ev(f"() => getProject('{gp}').activity.length")
    pg.keyboard.press('Space'); pg.wait_for_timeout(150)
    ok('Space ticks it, struck through for a moment', get(gp, 'Save a plan as a file')['done'] and ev("() => !!document.querySelector('#atList .at-row.ticked')")
       and not ev("() => FullView.isOpen()"))
    ok('a tick counts as a tick: its Done line', ev(f"() => getProject('{gp}').activity.slice(-1)[0].text") == 'Done: Save a plan as a file' and ev(f"() => getProject('{gp}').activity.length") == acts + 1)
    pg.wait_for_timeout(900)
    ok('then it goes', 'Save a plan as a file' not in rows())

    # Round 4, C1: a task opens beside the list
    pg.focus('#atFind'); pg.keyboard.press('ArrowDown'); pg.keyboard.press('ArrowDown'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    beds = ev(f"() => {task(gp, 'Draw the beds on a grid')}.id")
    ok('Round 4, C1: Enter opens the task in its panel beside the list, with no project view', ev("() => FullView.beside()") and ev("() => FullView.besideTask()") == beds
       and not ev("() => FullView.isOpen()") and ev("() => document.querySelector('#pvTaskName').textContent") == 'Draw the beds on a grid')
    geo = ev("() => { const a = document.querySelector('#allTasks').getBoundingClientRect(), s = document.querySelector('#pvSide').getBoundingClientRect(); return [Math.round(a.left), Math.round(a.right), Math.round(s.left), Math.round(s.right), innerWidth]; }")
    ok(f'the list stays in view beside it, narrowed to make room, nothing past the window ({geo})', pg.is_visible('#allTasks') and ev("() => AllTasks.shown()")
       and geo[1] <= geo[2] + 2 and geo[3] <= geo[4] and geo[1] - geo[0] >= 420)
    ok('its row is marked open', ev(f"() => {{ const r = document.querySelector('#atList .at-row[data-id=\"{beds}\"]'); return r.classList.contains('on') && r.querySelector('.at-task').getAttribute('aria-current') === 'true'; }}"))
    ok('its panel names its building, with Enter', pg.inner_text('#pvSide .pv-beside-where') == 'Garden planner' and pg.is_visible('#pvTaskEnter') and pg.inner_text('#pvTaskEnter') == 'Enter')
    ok('the map stays where it is', ev(f"() => MapView.anchors('{gp}')") == cam0)
    pg.screenshot(path=str(SHOTS / '358-beside.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc closes the panel, All tasks staying at its width, the focus back on the row', not ev("() => !!document.querySelector('#pvSide')") and pg.is_visible('#allTasks')
       and ev("() => Math.round(document.querySelector('#allTasks').getBoundingClientRect().width)") == 880 and ev("() => document.activeElement.textContent") == 'Draw the beds on a grid'
       and not ev(f"() => document.querySelector('#atList .at-row[data-id=\"{beds}\"]').classList.contains('on')"))
    # F9.4: back from dating a task, the focus on its row
    pg.click('#atList .at-bld .at-more'); pg.wait_for_timeout(150)
    pg.locator('#atList .at-task', has_text='Tune the watering reminders').click(); pg.wait_for_timeout(400)
    set_due(pg, nth_day(1)); pg.click('#pvSide .pv-top button[aria-label^="Close"]'); pg.wait_for_timeout(300)
    ok('F9.4: closed after dating it, the focus is on its row, in its new place', ev("() => document.activeElement.textContent") == 'Tune the watering reminders'
       and get(gp, 'Tune the watering reminders')['due'] == nth_day(1) and bld('Garden planner')[:2] == ['Draw the beds on a grid', 'Tune the watering reminders'], bld('Garden planner'))
    ok('and its Activity says it was edited, once', ev(f"() => getProject('{gp}').activity.filter(a => a.text === 'Edited task: Tune the watering reminders').length") == 1)
    pg.locator('#atList .at-task', has_text='Tune the watering reminders').click(); pg.wait_for_timeout(300)
    pg.locator('#atList .at-task', has_text='Add plant icons').click(); pg.wait_for_timeout(300)
    ok('another task opens in its place, one panel', ev("() => document.querySelectorAll('#pvSide').length") == 1 and ev("() => document.querySelector('#pvTaskName').textContent") == 'Add plant icons')
    pg.click('#pvTaskEnter'); pg.wait_for_timeout(600)
    ok('Enter in its panel steps inside the building, the task open beside the view', ev(f"() => FullView.shows('{gp}')") and not ev("() => FullView.beside()")
       and ev("() => document.querySelector('#pvSide #pvTaskName').textContent") == 'Add plant icons' and ev("() => AllTasks.isOpen() && !AllTasks.shown()"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc closes the task, then the view: All tasks is back, the focus on the row it opened', not ev("() => FullView.isOpen()") and pg.is_visible('#allTasks')
       and ev("() => document.activeElement.textContent") == 'Add plant icons')
    pg.locator('#atList .at-task', has_text='Tune the watering reminders').click(); pg.wait_for_timeout(300)
    done0 = ev(f"() => getProject('{gp}').activity.filter(a => a.text === 'Done: Tune the watering reminders').length")
    pg.locator('#atList .at-row', has_text='Tune the watering reminders').locator('.cb').click(); pg.wait_for_timeout(300)
    ok('a tick in the list on the task open beside it closes its panel, the tick written once', not ev("() => !!document.querySelector('#pvSide')")
       and ev(f"() => getProject('{gp}').activity.filter(a => a.text === 'Done: Tune the watering reminders').length") == done0 + 1)
    pg.wait_for_timeout(900)
    ev(f"() => {{ untickTask(getProject('{gp}'), {task(gp, 'Tune the watering reminders')}); changed(getProject('{gp}')); }}"); pg.wait_for_timeout(200)
    blur(); pg.keyboard.press('KeyL'); pg.wait_for_timeout(200)
    ok('L closes it then', not pg.is_visible('#allTasks'))
    ev(f"() => {{ AllTasks.open(); FullView.open('{gp}'); }}"); pg.wait_for_timeout(400)
    ok('under the project view, it is open but not shown', ev("() => AllTasks.isOpen() && !AllTasks.shown()"))
    blur(); pg.keyboard.press('KeyL'); pg.wait_for_timeout(300)
    ok('so L brings it to the front, the view closing', pg.is_visible('#allTasks') and not ev("() => FullView.isOpen()") and ev("() => document.activeElement.id") == 'allTasks')
    pg.locator('#atList .at-task', has_text='Draw the beds on a grid').click(); pg.wait_for_timeout(300)
    blur(); pg.keyboard.press('KeyL'); pg.wait_for_timeout(300)
    ok('L closes All tasks with a task open beside it, the panel with it', not pg.is_visible('#allTasks') and not ev("() => !!document.querySelector('#pvSide')") and not ev("() => FullView.beside()"))
    ev("() => AllTasks.open()"); pg.wait_for_timeout(300)
    # a building selected with it open glides into the open part of the map, right of the panel
    ev(f"() => MapView.select('{nc}')"); pg.wait_for_timeout(700)
    a = ev(f"() => MapView.anchors('{nc}')")
    ok(f'a building selected with it open glides beside it ({round(a["topX"])})', a['topX'] > 880)
    ev("() => MapView.deselect()"); pg.wait_for_timeout(150)
    # the Claude icon on a row: the Open in Claude panel, by the new standard
    row = pg.locator('#atList .at-row', has_text='Draw the beds on a grid'); row.hover(); pg.wait_for_timeout(100)
    ok('SideBar Cleanup: a row shows the Claude icon in place of Copy task', row.locator('.at-claude.oc-icon').is_visible() and not ev("() => !!document.querySelector('#atList .at-copy')"))
    row.locator('.at-claude').click(); pg.wait_for_timeout(200)
    ok('it opens the Open in Claude panel with Build it, Think and Copy', pg.is_visible('.oc-panel') and pg.is_visible('#ocTabThink')
       and ev("() => !!document.querySelector('.oc-panel .oc-tile[data-kind=\"copy\"]')"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc closes the panel first, All tasks staying', not pg.is_visible('.oc-panel') and pg.is_visible('#allTasks'))
    # tagging here shows in the project view
    pg.click('#atShifts [data-shift="none"]'); pg.wait_for_timeout(200)
    row = pg.locator('#atList .at-row', has_text='Tune the watering reminders'); row.locator('.shift-mark.none').click(); pg.click('.shift-pop .sp-b[data-shift="create"]'); pg.wait_for_timeout(200)
    pg.click('#atShifts [data-shift="none"]'); pg.wait_for_timeout(200)
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    ok('a tag given here shows in the project view', ev("() => { const r = [...document.querySelectorAll('.task')].find(l => l.textContent.includes('Tune the watering reminders')); return !!r && !!r.querySelector('.shift-mark.shift-create'); }"))
    ev("() => FullView.close()"); pg.wait_for_timeout(200)

    # a tick with the square, a repeat, and what stays out
    ev(f"() => {{ const P = getProject('{gp}'); P.todos.push(Object.assign(todo('Water the beds', P.milestones[0].id), {{ due: '{nth_day(0)}', repeat: {{ every: 'day', n: 1 }} }})); normalizeOrder(P); changed(P); }}")
    pg.wait_for_timeout(200); quiet()
    pg.locator('#atList .at-row', has_text='Water the beds').locator('.cb').click(); pg.wait_for_timeout(100)
    ok('ticked, it holds its place for its moment, struck through', ev("() => { const r = document.querySelector('#atList .at-row.ticked'); return !!r && r.closest('.at-bld').dataset.p; }") == gp)
    pg.wait_for_timeout(250)
    ok('a repeat ticked here moves on, with its toast', get(gp, 'Water the beds')['waiting'] and 'comes back' in ev("() => document.querySelector('#toast').textContent"))
    pg.wait_for_timeout(900)
    ok('and waits out of the list', 'Water the beds' not in rows())
    ok('done tasks stay out', 'Save a plan as a file' not in rows())
    quiet()

    # the square keeps the focus, and a ticked starred task stays in its card for its moment
    pg.locator('#atList .at-star .cb').click()
    st = ev(f"""() => {{ const f = document.activeElement.dataset.k || ''; tidyMarks(); Menu.refresh();
      return {{ f, card: !!document.querySelector('#atList .at-star .at-row.ticked'), star: getProject('{nc}').star,
        create: document.querySelector('#atShifts [data-shift="create"] .n').textContent }}; }}""")
    ok('a tick with the square keeps the focus on it', st['f'].startswith('cb-'), st)
    ok('a ticked starred task stays in its card while it is struck through, after its star is cleared', st['card'] and st['star'] == '', st)
    ok('the chips leave the held row out of their counts', st['create'] == '2', st)
    settle("() => !document.querySelector('#atList .at-star')")
    ok('then it goes, and the card with it', not pg.is_visible('#atList .at-star'))
    quiet()

    # Due this week's "and N more"
    ev("() => AllTasks.close()")
    ev(f"() => {{ const P = getProject('{gp}'); for (let i = 0; i < 9; i++) P.todos.push(Object.assign(todo('Soon ' + i, P.milestones[0].id), {{ due: '{nth_day(2)}' }})); normalizeOrder(P); changed(P); }}")
    pg.wait_for_timeout(200)
    ok('A1 Due this week\'s "and N more" is a button', ev("() => document.querySelector('#dueList .due-more-btn').textContent").startswith('and '))
    pg.click('#dueList .due-more-btn'); pg.wait_for_timeout(250)
    ok('and it opens All tasks', pg.is_visible('#allTasks'))
    ev(f"() => {{ const P = getProject('{gp}'); P.todos = P.todos.filter(t => !t.text.startsWith('Soon ')); changed(P); }}")
    ev("() => AllTasks.close()")

    # kept: a shift travels with the city
    pg.reload(); pg.wait_for_timeout(2200)
    ok('a shift is kept after a reload', get(gp, 'Publish the app')['shift'] == 'errand' and get(gp, 'Add plant icons')['shift'] == 'errand')
    quiet()

    # ---------- Round 4, C1: Claude at work on a task's row ----------
    ev(f"() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }}); persistNow(); }}")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    ev("() => { News._test.forget(); Hold.setQuiet(true); }")
    ev(S('s-work', 'working', 0, project='Garden planner', task='Draw the beds on a grid'))
    ev(S('s-wait', 'waiting', 1, project='Garden planner', task='Tune the watering reminders', wait='approval'))
    ev(S('s-done', 'done', 2, project='Garden planner', task='Add plant icons', reply='Drew the icons.'))
    ev(S('s-fail', 'failed', 3, project='Garden planner', task='Buy seed packets'))
    ev(f"() => {{ const t = {task(gp, 'Publish the app')}; t.threads = [{{ id: 'cli:pub-1', env: 'env-1234', agent: 'Opus 5.5', kind: 'build', title: 'Publish the app', at: Date.now() - 600000, last: Date.now() - 60000 }}]; changed(getProject('{gp}')); }}")
    ev(S('s-t3', 'working', 0, thread='cli:pub-1', entry='t3-code', ask='Ship it'))
    ev("() => ClaudeWork.pollNow()")
    ev("() => AllTasks.open()")
    pg.click('#atBldBtn'); pg.click(f'#atBldList [data-p="{gp}"]'); pg.wait_for_timeout(200)
    cw = lambda text: ev(f"() => {{ const r = [...document.querySelectorAll('#atList .at-row')].find(r => r.querySelector('.at-task').firstChild.textContent === {json.dumps(text)}); const m = r && r.querySelector('.at-cw'); return m ? [m.className, m.title] : null; }}")
    until(pg, lambda: cw('Draw the beds on a grid') is not None, 5000)
    w = cw('Draw the beds on a grid')
    ok('Round 4, C1: a task Claude works on wears Claude\'s spark on its row, saying when it started', w and w[0] == 'at-cw working' and w[1].startswith('Claude is working on it. Started '), w)
    w = cw('Tune the watering reminders')
    ok('waiting for your OK: its ? and so it says', w and w[0] == 'at-cw waiting' and w[1].startswith('Claude needs your OK on it.'), w)
    w = cw('Buy seed packets')
    ok('stopped on an error: its cross', w and w[0] == 'at-cw failed' and w[1].startswith('Claude stopped on an error'), w)
    w = cw('Publish the app')
    ok('a session in a T3 thread the task keeps counts too', w and w[0] == 'at-cw working', w)
    w = cw('Add plant icons')
    ok('handed back: a tick, with Tick it', w and w[0] == 'at-cw done' and w[1].startswith('Claude handed it back to you.')
       and pg.locator('#atList .at-row', has_text='Add plant icons').locator('.at-tickit').inner_text() == 'Tick it', w)
    ok('a row with no session wears none', cw('Draw the beds on a grid') and cw('Soon 0') is None and ev("() => document.querySelectorAll('#atList .at-cw').length") == 5)
    pg.screenshot(path=str(SHOTS / '359-claude-rows.png'))
    pg.locator('#atList .at-row', has_text='Add plant icons').locator('.at-tickit').click(); pg.wait_for_timeout(200)
    ok('Tick it ticks the task off, its leader saying so, the row struck through', get(gp, 'Add plant icons')['done']
       and 'Ticked off: Add plant icons.' in ev("() => document.querySelector('#toast').textContent") and ev("() => !!document.querySelector('#atList .at-row.ticked')"))
    pg.wait_for_timeout(900)
    ev(S('s-work', 'idle', 0, project='Garden planner', task='Draw the beds on a grid')); ev("() => ClaudeWork.pollNow()")
    until(pg, lambda: cw('Draw the beds on a grid') is None, 5000)
    ok('once the session is no longer at work, its mark goes', cw('Draw the beds on a grid') is None)
    ev("() => AllTasks.close()")

    # a narrow window: L opens All tasks over the map, the drawer closed
    pg.set_viewport_size({'width': 700, 'height': 900}); pg.wait_for_timeout(300)
    ev("() => Menu.toggleDrawer(true)"); blur(); pg.keyboard.press('KeyL'); pg.wait_for_timeout(400)
    ok('on a narrow window L opens All tasks over the whole map, the drawer closing', not ev("() => document.querySelector('#menu').classList.contains('open')") and pg.is_visible('#allTasks')
       and ev("() => Math.round(document.querySelector('#allTasks').getBoundingClientRect().width)") == 700)
    ok('with nothing past its edge', ev("() => { const m = document.querySelector('#allTasks'); return m.scrollWidth <= m.clientWidth + 1; }"))
    pg.screenshot(path=str(SHOTS / '356-narrow.png'))
    pg.locator('#atList .at-task').first.click(); pg.wait_for_timeout(400)
    over = ev("() => { const s = document.querySelector('#pvSide').getBoundingClientRect(); return [Math.round(s.left), Math.round(s.right)]; }")
    ok(f'a task opened there covers the list, inside the window ({over})', over[1] <= 700 and over[0] >= 0)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('and Esc brings the list back', pg.is_visible('#allTasks') and not ev("() => !!document.querySelector('#pvSide')"))

    # F9.12: on a phone the chips are a finger's height
    ph = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ph.add_init_script(TEST_CITY)
    pp = ph.new_page()
    pp.on('pageerror', lambda e: errors.append(str(e))); pp.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pp.goto(FILE); pp.wait_for_function("() => typeof AllTasks !== 'undefined' && DB.projects.length === 2", timeout=20000); pp.wait_for_timeout(600)
    pp.evaluate("() => AllTasks.open()"); pp.wait_for_timeout(300)
    hs = pp.evaluate("() => [...document.querySelectorAll('#atShifts .at-chip')].map(c => Math.round(c.getBoundingClientRect().height))")
    ok(f'F9.12: on a phone the shift chips are 30 px tall ({hs})', hs and all(x == 30 for x in hs))
    ok('and the building dropdown fits the screen', pp.evaluate("() => document.querySelector('#atBldBtn').getBoundingClientRect().right") <= 390)
    pp.screenshot(path=str(SHOTS / '35a-phone.png'))
    ph.close()

    print('errors:', errors)
    ok('no console errors', not errors)
    b.close()
