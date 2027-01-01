"""The leaders' lines (0.1.58): one shared set for every leader, approved word for word in Leader UX, Round 4, and the
first of them in the city: the greeting with the next task, said by the leader in its panel inside the building."""
import json
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, SHOTS, ready, TEST_CITY_NO_COUNCIL as TEST_CITY   # its own leaders only (0.2.15)

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

# word for word, as approved (Leader UX, Round 4: L1 to L3)
LINES = {
    'behind': 'We slipped behind our pace. {task} puts us back on track.',
    'behind_more': "We're falling further behind. {task} pulls us back.",
    'behind_day': 'Nothing finished here for a day. {task} gets us moving.',
    'due': '{task} is due today.',
    'due_many': '{n} tasks are due today. First up: {task}.',
    'one_left': '{milestone} is one task from done: {task}. Finish it and we throw a street party.',
    'added': 'Claude added {what}.',
    'round': 'Claude attached a wizard round with {size} to {task}: {round}.',   # since 0.2.16 (Received Round, Round 1, B2): how many questions
    'waiting': 'Claude is waiting for you on {task}.',
    'answered': 'You answered Claude on {task}.',
    'asks': 'Claude wants your OK first: {change}.',
    'failed': 'Claude stopped on an error while working on {task}.',
    'finished': 'Claude handed {task} back to you.',                         # since 0.1.69 (Leader Bubbles, Round 2, C1)
    'answers': 'Your answers are in for {round}: {n} of {total}.',
    'review': '{what}',                                                         # what the leader of reviews read, its words whole (1.3.1)
    # an attack its leader made by itself (The One-Click Attack, Round 2, part 6): back with a branch, with nothing, and nothing to take
    'back': "We're back. {what}",
    'back_none': "We're back. {what}",
    'nothing': 'I read them all, and nothing starts. {why}',
    'week': 'Last week we finished {n} tasks. Next up: {task}.',
    'week_quiet': 'Quiet week: nothing finished. {task} is a good start.',
    'working': 'Claude is working on {task}. Started {ago}.',
    'talk_working': 'Claude is thinking about your question, {ask}. Started {ago}.',
    'talk_finished': 'Claude answered your question, {ask}.',
    # City as My Terminal (0.1.91), written at the build: an approval, a message from the city taken, a send held while T3 is closed
    'waiting_ok': 'Claude needs your OK on {task}.',
    'took': 'Claude took your message on {task}. Started {ago}.',
    't3closed': 'T3 is closed, so {task} waits to be sent.',
    'greet_done': 'We finished {count} today, {togo}. Next up: {task}.',      # since 0.1.86 (General UX, Round 1, P3): where it stands
    'greet_on': "We're on pace, {togo}. Next up: {task}.",
    'greet_behind': 'We slipped behind our pace, {togo}. Next up: {task}.',
    'greet_behind_more': "We're falling further behind, {togo}. Next up: {task}.",
    'greet_day': 'Nothing finished here for a day, {togo}. Next up: {task}.',
    'greet': '{togo}. Next up: {task}.',
    'greet_empty': 'Nothing open here yet. Add the next task.',
}
# the card's lines (0.1.96, One Leader Card, Round 1, W1, word for word as approved): with the task on the card's own
# line, the words say "this task"; the greeting's other states follow the approved "We finished one today, 12 to go. This one is next."
CARD = {
    'behind': 'We slipped behind our pace. This task puts us back on track.',
    'behind_more': "We're falling further behind. This task pulls us back.",
    'behind_day': 'Nothing finished here for a day. This task gets us moving.',
    'due': 'This task is due today.',
    'due_many': '{n} tasks are due today. This one is first up.',
    'one_left': '{milestone} is one task from done: this one. Finish it and we throw a street party.',
    'round': 'Claude attached a wizard round with {size} to this task: {round}.',
    'waiting': 'Claude is waiting for you on this task.',
    'answered': 'You answered Claude on this task.',
    'waiting_ok': 'Claude needs your OK on this task.',
    'took': 'Claude took your message on this task. Started {ago}.',
    't3closed': 'T3 is closed, so your message for this task waits to be sent.',
    'failed': 'Claude stopped on an error while working on this task.',
    'finished': 'Claude handed this task back to you.',
    'working': 'Claude is working on this task. Started {ago}.',
    'week': 'Last week we finished {n} tasks. This one is next.',
    'week_quiet': 'Quiet week: nothing finished. This task is a good start.',
    'greet_done': 'We finished {count} today, {togo}. This one is next.',
    'greet_on': "We're on pace, {togo}. This one is next.",
    'greet_behind': 'We slipped behind our pace, {togo}. This one is next.',
    'greet_behind_more': "We're falling further behind, {togo}. This one is next.",
    'greet_day': 'Nothing finished here for a day, {togo}. This one is next.',
    'greet': '{togo}. This one is next.',
}
LONG = 'Draw every raised bed on the grid with its soil, its sun and the plants it holds this year'

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    say = lambda moment, v=None: ev("([m, v]) => leaderSay(m, v || {})", [moment, v])
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    tid_of = lambda text, pid=gp: ev(f"() => (getProject('{pid}').todos.find(t => t.text === {json.dumps(text)}) || {{}}).id || null")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; document.querySelectorAll('#gusSay, #pxSay').forEach(e => e.hidden = true); }")
    # the leader's own words in its panel, a bubble of a chat, the task in them a link (The Leader's Terminal, Round 2, M3, 18)
    card = lambda: ev("""() => { const c = document.querySelector('#pvLeader .ch.alone'); if (!c) return null; const b = c.querySelectorAll('.ch-row.theirs .ch-b'), s = b[0] && b[0].querySelector('.ch-text'), a = s && s.querySelector('.ld-task');
        return s ? { n: b.length, text: s.textContent, task: a ? a.textContent : null, tip: a ? a.title : null, dir: s.getAttribute('dir'), name: c.querySelector('.ld-name').textContent, role: c.querySelector('.ch-who-n > span').textContent } : { text: null }; }""")

    # ---------- the lines, word for word ----------
    got = ev("() => LEADER_LINES")
    ok(f'every line is in the city, word for word, one per moment ({len(got)} moments)', got == LINES, {k: v for k, v in got.items() if LINES.get(k) != v})
    ok('no line names its building: each speaks for it as "we"', all('{project}' not in v and '{building}' not in v for v in got.values()))
    gc = ev("() => CARD_LINES")
    ok(f'0.1.96: the card\'s lines say "this task", word for word as W1 approved ({len(gc)} moments)', gc == CARD, {k: v for k, v in gc.items() if CARD.get(k) != v})
    ok('a line that names no task says the same on the card; off the card the title stays',
       ev("() => [leaderSay('added', { what: '1 link' }, true), leaderSay('behind', { task: 'Draw the beds' })]") == ['Claude added 1 link.', SOME])

    # ---------- filling the blanks ----------
    ok('a task fills its blank', 'Draw the beds' in say('behind', {'task': 'Draw the beds'}))
    ok('a count of one reads in the singular', '1 task.' in say('week', {'n': 1, 'task': 'Save a plan'}))
    ok('and several in the plural', '5 tasks' in say('week', {'n': 5, 'task': 'Save a plan'}) and '3 tasks' in say('due_many', {'n': 3, 'task': 'Add icons'}))
    ok('a line a task starts begins with a capital', say('due', {'task': 'water the beds'}).startswith('Water the beds'))
    cut = say('finished', {'task': LONG})
    ok(f'a title past 60 characters is cut short with an ellipsis ({len(cut)} characters)', LONG[:59].rstrip() + '…' in cut and LONG not in cut)
    ok('every other blank fills as given', all(v in say('answers', {'round': 'Leader UX, Round 1', 'n': 7, 'total': 8}) for v in ('Leader UX, Round 1', '7', '8')) and '2 tasks, a note and 1 link' in say('added', {'what': '2 tasks, a note and 1 link'}) and all(v in say('working', {'task': 'Fix the map', 'ago': '12 minutes ago'}) for v in ('Fix the map', '12 minutes ago')))
    ok('a round says how many questions it has (0.2.16), and with no count says none rather than its blank',
       '4 questions' in say('round', {'task': 'Plan the beds', 'round': 'Beds, Round 2', 'size': '4 questions'}) and '{' not in say('round', {'task': 'Plan the beds', 'round': 'Beds, Round 2'}))
    ok('a blank with nothing for it stays as it is; a moment the city does not have says nothing', say('added') == 'Claude added {what}.' and say('nope') == '')

    # ---------- the greeting ----------
    ok('the greeting names the next task: the current milestone\'s first open one', 'Draw the beds on a grid' in ev(f"() => leaderGreeting(getProject('{gp}'))"))
    ev(f"() => {{ const p = getProject('{gp}'); setPin(p, p.todos.find(t => t.text === 'Publish the app'), true); }}")
    ok('a pinned task comes first, from any milestone', 'Publish the app' in ev(f"() => leaderGreeting(getProject('{gp}'))"))
    ev(f"() => {{ const p = getProject('{gp}'); setPin(p, p.todos.find(t => t.text === 'Publish the app'), false); }}")
    ok('with nothing open, it says so', ev("() => leaderGreeting({ todos: [{ id: 'a', text: 'Done', done: true, milestoneId: 'm' }], milestones: [{ id: 'm', name: 'M' }], pin: '' })")
       == 'Nothing open here yet. Add the next task.')

    # ---------- in the city: its panel, a building with nothing going on ----------
    ev(f"""() => {{ const l = blankLeader({{ name: 'Talal', role: 'Head of Nullovations', color: '#8FD0F7' }}); DB.leaders.push(l);
        setLeader(getProject('{gp}'), l.id); persistNow(); Leaders.refreshAll(); }}""")
    before = ev(f"() => {{ const p = getProject('{gp}'); return [p.updatedAt, p.activity.length]; }}")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(600); quiet()
    c = card()
    ok(f'its leader says its greeting, one bubble beside the name and role, the next task in it a link ({c})', c and c['n'] == 1 and c['task'] == 'Draw the beds on a grid' and c['tip'] == 'Open Draw the beds on a grid' and c['dir'] == 'auto' and [c['name'], c['role']] == ['Talal', 'Head of Nullovations'])
    ok('a greeting is not work: Updated stays, and nothing goes in Activity', ev(f"() => {{ const p = getProject('{gp}'); return [p.updatedAt, p.activity.length]; }}") == before)
    pg.screenshot(path=str(SHOTS / '390-leader-greeting.png'), clip=pg.query_selector('#pvLeader').bounding_box())

    first = tid_of('Draw the beds on a grid')
    pg.click(f'li.task[data-id="{first}"] .cb'); pg.wait_for_timeout(500)
    c = card()
    ok(f'ticking the next task moves the greeting on to the one after it ({c and (c["text"], c["task"])})', c['task'] == 'Save a plan as a file')
    pid = tid_of('Add plant icons')
    pg.hover(f'li.task[data-id="{pid}"]'); pg.click(f'li.task[data-id="{pid}"] .task-mark'); pg.wait_for_timeout(400)
    c = card()
    ok(f'pinning a task names it in the greeting ({c and (c["text"], c["task"])})', c['task'] == 'Add plant icons')
    ev(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(x => x.text === 'Add plant icons'); t.text = {json.dumps(LONG)}; changed(p); }}""")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    c = card()
    ok(f'a long title is said whole, a link ({c["text"]})', c['task'] == LONG and c['tip'] == 'Open ' + LONG)
    ev(f"() => {{ const p = getProject('{gp}'); for (const t of p.todos) {{ t.done = true; t.doneAt = Date.now(); }} p.pin = ''; changed(p); }}")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    ok(f'with every task done, it says nothing is open ({card()["text"]})', card()['text'] == 'Nothing open here yet. Add the next task.')

    # ---------- a building with no leader, and the status card ----------
    ev(f"() => FullView.open('{nc}')"); pg.wait_for_timeout(500)
    c = card()
    ok(f'a building with no leader, and no one holding those buildings: the Worker says it, over Pick a leader ({c})', c['name'] == 'Worker' and ev("() => document.querySelector('#chPick').textContent") == 'Pick a leader')
    ev("() => FullView.close()"); pg.wait_for_timeout(300)
    ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(600)
    sc = ev("() => { const l = document.querySelector('#bubble .b-leader'); return l ? [l.querySelector('.lc-nm').textContent, l.querySelector('.lc-role').textContent, (l.querySelector('.ld-says') || {}).textContent || null, !!l.querySelector('.lc.plain')] : null; }")
    ok(f'the status card keeps its name and role, and with no news says the greeting too, a plain card (0.1.96, S1; no greeting there before) ({sc})', sc == ['Talal', 'Head of Nullovations', 'Nothing open here yet. Add the next task.', True])

    pg.reload(); ready(pg)
    ok('nothing new is saved: the lines live in the tool, not the city', ev("() => Object.keys(DB.leaders[0]).sort().join(',')") == 'color,createdAt,id,name,portrait,role')
    b.close()
print(errors or 'no console errors')
