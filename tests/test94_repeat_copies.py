"""Two kinds of repeat (0.3.31, Two Kinds of Repeat, Rounds 1 and 2): a repeat that makes copies. Ticking the box under
Repeat turns the task into its schedule, dimmed in its place, and a new copy of it comes on every date, done or not, so
a repeat missed three times is three tasks. Today's kind, one task that moves on, is left as it was (test28)."""
import json
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, set_due, until

errors = []
def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    task = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)} && !(t.repeat && t.repeat.copies) && !t.id.includes('-'))"
    sched = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)} && isSchedule(t))"
    copies = lambda text: ev(f"() => getProject('{gp}').todos.filter(t => t.text === {json.dumps(text)} && !t.repeat && t.id.includes('-')).map(t => ({{ id: t.id, due: t.due, done: t.done, ms: t.milestoneId, description: t.description, shift: t.shift || '' }}))")
    today = date.fromisoformat(ev("() => ymd()"))
    iso = lambda d: d.isoformat()

    # ---------- the model ----------
    ok('a repeat keeps that it makes copies, read back', ev("() => [sanitizeRepeat({ every: 'day', n: 14, copies: true }), sanitizeRepeat({ every: 'week', days: [1], copies: 'yes' })]")
       == [{'every': 'day', 'n': 14, 'copies': True}, {'every': 'week', 'days': [1]}])
    ok('its words are the schedule’s', ev("() => repeatText({ every: 'day', n: 14, copies: true })") == 'Every 14 days')
    nxt = lambda rep, due: ev(f"() => nextCopyDue({json.dumps(rep)}, {json.dumps(due)})")
    ok('every 14 days counts from the copy’s date, never from today', nxt({'every': 'day', 'n': 14}, '2026-11-09') == '2026-11-23' and nxt({'every': 'day', 'n': 14}, '2026-11-23') == '2026-12-07')
    ok('weekly on Mon and Thu goes on to the next of them', nxt({'every': 'week', 'days': [1, 4]}, '2026-10-19') == '2026-10-22' and nxt({'every': 'week', 'days': [1, 4]}, '2026-10-22') == '2026-10-26')
    ok('monthly on the 31st: November’s last day, then December’s 31st', nxt({'every': 'month', 'day': 31}, '2026-10-31') == '2026-11-30' and nxt({'every': 'month', 'day': 31}, '2026-11-30') == '2026-12-31')
    ok('yearly on 29 February: the 28th in other years', nxt({'every': 'year', 'month': 2, 'day': 29}, '2028-02-29') == '2029-02-28')

    # ticking the box on a task 7 days late, every 3 days: copies for 7, 4 and 1 days ago, the schedule on to 2 days ahead
    late7 = iso(today - timedelta(days=7))
    ev(f"() => {{ const t = {task('Tune the watering reminders')}; t.repeat = {{ every: 'day', n: 3 }}; t.due = '{late7}'; t.description = 'Check every bed'; t.shift = 'errand'; t.waiting = true; }}")
    sid = ev(f"() => {task('Tune the watering reminders')}.id")
    made = ev(f"() => setCopies(getProject('{gp}'), {task('Tune the watering reminders')}, true).map(c => c.due)")
    ok(f'the box makes every copy its date owes at once ({made})', made == [iso(today - timedelta(days=d)) for d in (7, 4, 1)])
    s = ev(f"() => JSON.parse(JSON.stringify({sched('Tune the watering reminders')} || null))")
    ok(f"A2 the task becomes the schedule, its date the next copy's ({s and s['due']})", s and s['id'] == sid and s['due'] == iso(today + timedelta(days=2)) and s['repeat'] == {'every': 'day', 'n': 3, 'copies': True} and 'waiting' not in s)
    cs = copies('Tune the watering reminders')
    ok('each copy is a plain task: its title, description and shift, due on its own date, in its milestone',
       len(cs) == 3 and all(c['description'] == 'Check every bed' and c['shift'] == 'errand' and not c['done'] and c['ms'] == s['milestoneId'] for c in cs))
    ok('a copy’s id is the schedule’s and its date, the same on every synced city', [c['id'] for c in cs] == [sid + '-' + c['due'] for c in cs])
    order = ev(f"() => getProject('{gp}').todos.filter(t => t.text === 'Tune the watering reminders').map(t => t.id)")
    ok('the copies sit just before the schedule, oldest first', order == [c['id'] for c in cs] + [sid])
    ok('the schedule always waits: never open, never in a count', ev(f"() => {{ const t = {sched('Tune the watering reminders')}; return [isSchedule(t), isWaiting(t), isOpenTask(t)]; }}") == [True, True, False]
       and ev(f"() => openTasks(getProject('{gp}')).filter(t => t.text === 'Tune the watering reminders').length") == 3)
    ok('made again, nothing more comes', ev(f"() => makeCopies(getProject('{gp}'), {sched('Tune the watering reminders')}).length") == 0)
    ok('T3 keeps a schedule’s threads as a task’s, not a ticked one’s', ev(f"() => T3.isTicked({sched('Tune the watering reminders')})") is False)
    ok('a schedule is never ticked: a tick from anywhere leaves it as it was', ev(f"() => {{ const p = getProject('{gp}'), s = {sched('Tune the watering reminders')}, due = s.due, n = p.activity.length; tickTask(p, s); return [isSchedule(s), s.due === due, !s.waiting, p.activity.length === n]; }}") == [True, True, True, True])

    # the city closed for days: a daily schedule 9 days late makes 10 copies on opening
    ev(f"() => {{ const p = getProject('{gp}'), s = {sched('Tune the watering reminders')}; p.todos = p.todos.filter(t => !t.id.startsWith('{sid}-')); s.repeat = {{ every: 'day', n: 1, copies: true }}; s.due = '{iso(today - timedelta(days=9))}'; }}")
    n = ev("() => makeAllCopies().length")
    ok(f'missed 10 times, 10 tasks: every copy a closed city missed comes when it opens ({n})', n == 10 and ev(f"() => {sched('Tune the watering reminders')}.due") == iso(today + timedelta(days=1)))
    ev(f"() => {{ {sched('Tune the watering reminders')}.due = '{iso(today - timedelta(days=2))}'; }}")
    ok('a copy already there is not made twice', ev(f"() => makeCopies(getProject('{gp}'), {sched('Tune the watering reminders')}).length") == 0
       and len(copies('Tune the watering reminders')) == 10 and ev(f"() => {sched('Tune the watering reminders')}.due") == iso(today + timedelta(days=1)))
    pr = ev(f"() => progressOf(getProject('{gp}'))")
    ok(f"a schedule is not a task to finish: the project counts its copies only ({pr['done']}/{pr['total']})", pr['total'] == ev(f"() => getProject('{gp}').todos.length") - 1)

    # the city's words for it
    ct = ev(f"() => taskForClaude(getProject('{gp}'), {sched('Tune the watering reminders')})")
    ok('Copy task says it is a schedule and when its next copy comes', 'State: a schedule: a new copy of it comes on every date, done or not; the next ' in ct and 'Repeats: Every day' in ct)
    sm = ev(f"() => ClaudeWork.citySummary().projects.find(p => p.name === 'Garden planner').milestones.find(m => m.name === 'First release').waiting")
    ok('the city summary marks it as making copies', sm and sm[0]['task'] == 'Tune the watering reminders' and sm[0].get('copies') is True)
    ms = ev(f"() => milestoneForClaude(getProject('{gp}'), getProject('{gp}').milestones[0])")
    ok('a milestone’s copy lists it with its next copy', '- Tune the watering reminders (every day, a new copy on every date, next ' in ms)

    # garbage: every late copy brings its own, as any late task (D1); the schedule none
    g = ev(f"() => Garbage.breakdown(getProject('{gp}')).late.filter(l => l.t.text === 'Tune the watering reminders').map(l => l.pts)")
    ok(f'D1 every late copy brings garbage of its own, as any late task ({sum(g)} pieces from {len(g)} copies)', len(g) == 9 and sum(g) == 5 * sum(range(1, 10)))

    # saved and read back
    ev("() => persistNow()")
    pg.reload(); pg.wait_for_timeout(2200)
    s2 = ev(f"() => JSON.parse(JSON.stringify({sched('Tune the watering reminders')} || null))")
    ok('a reload keeps the schedule and its copies', s2 and s2['repeat'].get('copies') is True and len(copies('Tune the watering reminders')) == 10)

    # unticking the box: a repeat of today's kind again, open, on its next date; the copies stay
    ev(f"() => setCopies(getProject('{gp}'), {sched('Tune the watering reminders')}, false)")
    t = ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').todos.find(t => t.id === '{sid}')))")
    ok('unticked, the schedule is a repeat of today’s kind again, open, due on its next date', t['repeat'] == {'every': 'day', 'n': 1} and t['due'] == iso(today + timedelta(days=1))
       and ev(f"() => isOpenTask(getProject('{gp}').todos.find(t => t.id === '{sid}'))") and len(copies('Tune the watering reminders')) == 10)
    ev(f"() => {{ const p = getProject('{gp}'); p.todos = p.todos.filter(t => !t.id.startsWith('{sid}-')); delete p.todos.find(t => t.id === '{sid}').repeat; changed(p); }}")

    # ---------- the task panel (A1, A2) ----------
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    late = iso(today - timedelta(days=9))
    ev(f"() => {{ const t = {task('Add plant icons')}; t.due = '{late}'; FullView.render(); }}")
    aid = ev(f"() => {task('Add plant icons')}.id")
    row = f'li.task[data-id="{aid}"]'
    pg.click(f'{row} .task-title'); pg.wait_for_timeout(400)
    ok('A1 no repeat, no box', pg.input_value('#pvRepeat') == 'none' and pg.locator('#pvRepeatCopies').count() == 0)
    pg.select_option('#pvRepeat', 'days'); pg.wait_for_timeout(250)
    pg.fill('#pvRepeatN', '14'); pg.press('#pvRepeatN', 'Tab'); pg.wait_for_timeout(250)
    ok('A1 a repeat picked: the box, not ticked, and today’s line', pg.locator('#pvRepeatCopies').count() == 1 and not pg.is_checked('#pvRepeatCopies')
       and pg.text_content('#pvSide .pv-repeat-note').startswith('Ticked, it moves on to its next date'))
    pg.screenshot(path=str(SHOTS / '940-box-off.png'), clip=pg.query_selector('#pvSide').bounding_box())
    pg.click('#pvRepeatCopies'); pg.wait_for_timeout(300)
    ok('ticked: its line says what the new kind does', pg.text_content('#pvSide .pv-repeat-note').startswith('A new copy comes on every date, done or not. Miss it 3 times and you see 3 tasks.'))
    ok(f"A2 the panel stays on the schedule, the box still ticked and focused ({pg.text_content('#pvSide .pv-task-back')})",
       pg.is_checked('#pvRepeatCopies') and ev("() => document.activeElement.id") == 'pvRepeatCopies'
       and pg.text_content('#pvSide .pv-task-back') == 'Copies itself every 14 days. Next copy ' + ev(f"() => backWhen({sched('Add plant icons')})") + '.')
    ok('the schedule has no tick, pin, star or Needs a round, and its date no x', pg.locator('#pvTaskDone').count() == 0 and pg.locator('#pvSide .pv-mark').count() == 0
       and pg.locator('#pvTaskNeed').count() == 0 and pg.locator('#pvTaskDueClear').count() == 0)
    cs = copies('Add plant icons')
    ok(f'the copy for its date came at once ({[c["due"] for c in cs]})', [c['due'] for c in cs] == [late])
    cid = cs[0]['id']
    ok('the copy is in the list, late, and the schedule after it, dimmed, saying its next copy',
       pg.locator(f'li.task[data-id="{cid}"] .cb').count() == 1 and pg.locator(f'li.task[data-id="{cid}"] .due.late').count() == 1
       and pg.locator(f'{row}.waiting').count() == 1 and pg.text_content(f'{row} .due.back').startswith('Next copy '))
    msid = ev(f"() => {sched('Add plant icons')}.milestoneId")
    ms_el = f'.ms[data-msid="{msid}"]'
    n_ms = ev(f"() => countedTasks(getProject('{gp}').todos.filter(t => t.milestoneId === '{msid}')).length")
    ok(f"the milestone counts the copy, not the schedule ({pg.text_content(ms_el + ' .ms-count')})", pg.text_content(f'{ms_el} .ms-count') == f'(0/{n_ms})')
    pg.screenshot(path=str(SHOTS / '941-schedule.png'), clip=pg.query_selector('#pvSide').bounding_box())
    pg.locator(ms_el).screenshot(path=str(SHOTS / '942-schedule-row.png'))

    # Esc takes it all back: the box, and the copy it made
    pg.focus('#pvTaskDescView'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    t = ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').todos.find(t => t.id === '{aid}')))")
    ok('Esc undoes the box and takes its copy back', 'repeat' not in t and t['due'] == late and copies('Add plant icons') == [])

    # again, kept: the copy's panel is a plain task's
    pg.click(f'{row} .task-title'); pg.wait_for_timeout(400)
    pg.select_option('#pvRepeat', 'days'); pg.wait_for_timeout(250)
    pg.fill('#pvRepeatN', '14'); pg.press('#pvRepeatN', 'Tab'); pg.wait_for_timeout(250)
    pg.click('#pvRepeatCopies'); pg.wait_for_timeout(300)
    cs = copies('Add plant icons')
    pg.click(f'li.task[data-id="{cs[0]["id"]}"] .task-title'); pg.wait_for_timeout(400)
    ok('the panel closed by opening another task, the schedule and its copy stay', len(copies('Add plant icons')) == 1 and ev(f"() => isSchedule(getProject('{gp}').todos.find(t => t.id === '{aid}'))"))
    ok('a copy’s panel: a plain task, No repeat, so no box', pg.input_value('#pvRepeat') == 'none' and pg.locator('#pvRepeatCopies').count() == 0 and pg.locator('#pvTaskDone').count() == 1)
    pg.click(f'li.task[data-id="{cs[0]["id"]}"] .cb'); pg.wait_for_timeout(400)
    ok('ticked, a copy is done like any task; the schedule stays', ev(f"() => getProject('{gp}').todos.find(t => t.id === '{cs[0]['id']}').done") is True
       and ev(f"() => isSchedule(getProject('{gp}').todos.find(t => t.id === '{aid}'))"))

    # moving the schedule's next copy to a day come makes its copies
    pg.click(f'{row} .task-title'); pg.wait_for_timeout(400)
    set_due(pg, iso(today)); pg.wait_for_timeout(150)
    ok('the schedule moved to today makes today’s copy at once', iso(today) in [c['due'] for c in copies('Add plant icons')]
       and ev(f"() => {sched('Add plant icons')}.due") == iso(today + timedelta(days=14)))
    pg.focus('#pvTaskDescView'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('and Esc takes that copy back too', iso(today) not in [c['due'] for c in copies('Add plant icons')])
    ev("() => FullView.close()"); pg.wait_for_timeout(300)

    # ---------- the building's card: the copies, not the schedule ----------
    ev(f"() => {{ const s = {sched('Add plant icons')}; s.due = '{iso(today - timedelta(days=1))}'; makeAllCopies(); changed(getProject('{gp}')); MapView.select('{gp}', {{ glide: false }}); }}")
    until(pg, lambda: pg.is_visible('#bubble'))
    sid2 = ev(f"() => {sched('Add plant icons')}.id")
    ok('the status card lists the copy, not the schedule', pg.locator(f'#bubble li[data-id="{sid2}"]').count() == 0
       and pg.locator(f'#bubble li[data-id="{sid2}-{iso(today - timedelta(days=1))}"]').count() == 1)
    ev("() => MapView.deselect()")

    # ---------- the line over the map is as today (C1) ----------
    pg.mouse.move(700, 450); ev("() => document.activeElement.blur()")
    pg.keyboard.press('t'); pg.wait_for_timeout(200)
    pg.keyboard.type('/garden Water the beds #every 14 days'); pg.keyboard.press('End')
    if ev("() => QuickAdd._list()"): pg.keyboard.press('Escape')
    ok(f"C1 #every 14 days reads as today’s kind ({pg.text_content('#quickAddHint')})", pg.text_content('#quickAddHint').endswith('Repeats every 14 days'))
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok('and adds a repeat that moves on, with no copies', ev(f"() => JSON.stringify(getProject('{gp}').todos.find(t => t.text === 'Water the beds').repeat)") == '{"every":"day","n":14}')

    ok('a new copy can call a Flutter to the roof, as a repeat coming back', ev("() => typeof Traffic.copied") == 'function')
    b.close()
print(errors or 'no console errors')
