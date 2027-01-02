"""The leader's panel: a building's conversations, whole (his task "Build a large panel to talk to a building's leader, like
a terminal"; The Leader's Terminal, Rounds 1 and 2).

Inside a building it takes the whole width, its rows down the side under Needs you, Working and News, each conversation
from its first message with the newest at the bottom, and a box to write in; large, over the city, it is the same with
more room. What Claude did in between stays in T3, its notes and what the city sent for him fold to a line, what Claude
added sits where it came with Delete, and what waits on him is the last thing over the box. A message of his wears its
mark; sent while Claude works it steers it, Queue waits, and with nothing typed Send is Stop. T3 closed, it is still to
read. The conversations are files the T3 watcher writes (test142 has the watcher and the helper); here they are written
by hand, with the Claude folder held in memory."""
import datetime, importlib.util, json, pathlib, re, sys
from playwright.sync_api import sync_playwright
from testkit import bot_words, SOME, FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until, work_dir

errors = []
NOON = datetime.datetime.combine(datetime.date.today(), datetime.time(12))
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = []; window.__cmark = true;
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web[+]dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
GARDEN = 'C:\\Work\\Garden planner'
BEDS, ICONS, REMIND, PLAN = 'Draw the beds on a grid', 'Add plant icons', 'Tune the watering reminders', 'Save a plan as a file'
TALK = 'Which plants grow well next to tomatoes?'
OPUS = {'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'high', 'ultracode': False}
MODELS = [{'provider': 'claudeAgent', 'id': i, 'label': 'Claude ' + n, 'efforts': ['low', 'medium', 'high', 'xhigh', 'max'], 'effort': 'medium', 'ultracode': u}
          for i, n, u in [('claude-opus-5-6', 'Opus 5.6', True), ('claude-sonnet-5-6', 'Sonnet 5.6', True), ('claude-haiku-5-5', 'Haiku 5.5', False)]]
ASK = {'request': 'req-1', 'questions': [{'id': 'q1', 'header': 'Reminders', 'question': 'When should a reminder come?', 'multi': False, 'custom': True, 'options': [
    {'label': 'In the morning (Recommended)', 'description': 'Once, at seven'}, {'label': 'When the soil is dry', 'description': 'Needs a sensor'}]}]}
M = 60_000

# ---------- what the city, its helper and its watcher send for him, each known by how it starts ----------
def prompts():
    """Every prompt the T3 setup's script writes itself, by its name."""
    import os
    os.environ.setdefault('LOCALAPPDATA', work_dir('nc-141'))
    spec = importlib.util.spec_from_file_location('nc_t3', ROOT / 'src' / 'setup' / 'nullovation-t3-links.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    r = pathlib.Path('results')
    t = {'key': 'k', 'title': BEDS, 'branch': 'attack/x', 'left': 'attack/old', 'message': '# Task: ' + BEDS + '\nProject: Garden planner', 'ask': 'Draw them.', 'state': 'working', 'review': {'critical': [{'title': 'a'}]}}
    run = {'id': 'a1', 'project': 'Garden planner', 'folder': str(ROOT), 'base': 'main', 'tasks': {'k': t}, 'order': ['k'], 'state': 'running'}
    # everything together, a merged task and work that waits for its commit (Extra Review, Round 2)
    look = lambda kind, title: {'id': 'lk1', 'kind': kind, 'of': 'final' if kind == 'whole' else kind, 'key': 'whole' if kind == 'whole' else 'k', 'title': title, 'project': 'Garden planner', 'folder': str(ROOT), 'base': 'main', 'from': 'a' * 40, 'to': 'b' * 40, 'ask': 'Draw them.', 'tasks': ['- ' + BEDS], 'review': {'critical': [{'title': 'a'}]}}
    looks = {'whole': look('whole', 'Everything together'), 'task': look('task', BEDS), 'commit': look('commit', BEDS)}
    out = {'merge': m.merge_prompt(run, t, 'k', r), 'merge again': m.merge_prompt(run, t, 'k', r, True), 'merge, read first': m.merge_prompt({**run, 'readFirst': True}, t, 'k', r), 'commit': m.commit_prompt(run, t, 'k', r),
           'finish': m.finish_prompt(run, r), 'finish again': m.finish_prompt(run, r, True), 'finish, held': m.finish_prompt(run, r, hold=True), 'push': m.push_prompt(run, r), 'away': m.leave_prompt(m.LEAVE_SAYS['round'], r / 'task-k.json'), 'let go': m.back_prompt(run, t, 'k', r), 'stopped': m.back_prompt({**run, 'state': 'stopping'}, None, 'finish', r),
           'push, reviewed': m.push_prompt({**run, 'finish': {'waits': True}}, r), 'finish, looked at': m.finish_prompt(run, r, waits=True),
           **{'look, ' + k + (' again' if again else ''): m.look_prompt(v, r, again) for k, v in looks.items() for again in (False, True)}, **{'look fix, ' + k + (' again' if again else ''): m.look_fix_prompt(v, r, again) for k, v in looks.items() for again in (False, True)},
           'carry on': m.carry_prompt(run, t, 'k', r), 'merge, agreed': m.merge_prompt(run, {**t, 'agreed': True}, 'k', r),
           'review': m.review_prompt(run, t, 'k', r), 'review again': m.review_prompt(run, t, 'k', r, True), 'fix': m.fix_prompt(run, t, 'k', r), 'fix again': m.fix_prompt(run, t, 'k', r, True), 'credit': m.credit_prompt(run, 'abc123', 'k', r), 'cafe': m.cafe_prompt(ROOT),
           **{'task' + (', ' + how if how else ''): m.task_message(run, t, r, how) for how in ['', 'move', 'kept', 'from']}}
    # an attack its leader made by itself: read, and merged on a branch of its own (his task "The one-click-attack")
    one = {**run, 'base': 'attack/one', 'home': {'folder': str(ROOT), 'base': 'main'}, 'one': {'kind': 'rushed', 'branch': 'attack/one', 'most': 6, 'models': []}}
    read = '# Take it from here: Garden planner\nProject: Garden planner'
    own = {'take': m.pick_message(one, read, r), 'on the branch': m.merge_prompt(one, t, 'k', r), 'tested': m.tested_prompt(one, r), 'tested again': m.tested_prompt(one, r, True), 'out': m.out_prompt(one, t, 'k', r), 'out again': m.out_prompt(one, t, 'k', r, True),
           'keep': m.keep_prompt(one, r), 'keep again': m.keep_prompt(one, r, True), 'keep, untested': m.keep_prompt({**one, 'one': {**one['one'], 'untested': True}}, r), 'round': m.rushed_round(one, 'k', []), 'round, left': m.rushed_round(one, 'k', ['A1']), 'task': m.task_message(one, t, r)}
    named = {n for n in dir(m) if n.endswith('_prompt')} | {'task_message', 'pick_message', 'rushed_round'}
    return out, own, named
SAID = {'merge': 'The attack sent a branch to merge: ' + BEDS, 'merge again': 'The attack asked Claude to go on with the merge of ' + BEDS, 'merge, read first': 'The attack sent a branch to merge: ' + BEDS,
        'finish, held': 'Every task is merged: the full tests. The push waits for you', 'push': 'You pressed Push it', 'away': 'You were away: its leader told Claude to go with what it recommends',
        'commit': 'You read the code of ' + BEDS + ': commit it', 'finish': 'Every task is merged: the full tests, then the push', 'finish again': 'The attack asked Claude to go on with its last step',
        'let go': 'You let go of ' + BEDS + ': take back what was begun', 'stopped': 'You stopped the attack: take back what was begun', 'carry on': 'You pressed Carry on',
        'merge, agreed': 'The attack sent a branch to merge: ' + BEDS,
        'push, reviewed': 'The review of it all is done: the push', 'finish, looked at': 'Every task is merged: the full tests, while all of it is reviewed',
        'look, whole': 'The attack asked for a review of everything together', 'look, whole again': 'The attack asked Claude to go on with the review of everything together',
        'look, task': 'The attack asked for a review of ' + BEDS, 'look, task again': 'The attack asked Claude to go on with the review of ' + BEDS,
        'look, commit': 'You asked for a review of ' + BEDS, 'look, commit again': 'You asked Claude to go on with the review of ' + BEDS,
        'look fix, whole': 'The attack sent what the review of it all found', 'look fix, task': 'You asked for a review: this is what it found', 'look fix, whole again': 'The attack asked Claude to go on with what the review found',
        'look fix, task again': 'The attack asked Claude to go on with what the review found', 'look fix, commit': 'The review found something to fix before you commit', 'look fix, commit again': 'The review found something to fix before you commit',
        'review': 'The attack asked for a review of ' + BEDS, 'review again': 'The attack asked Claude to go on with the review of ' + BEDS, 'fix': 'The attack sent what the review found', 'fix again': 'The attack sent what the review found',
        'credit': 'The attack sent a commit back: it credits Claude', 'cafe': 'The cafe asked Claude for a new talk', 'task': 'The attack sent Claude this task', 'task, from': 'The attack sent Claude this task', 'task, move': 'The attack goes on with this task', 'task, kept': 'The attack goes on with this task'}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def city(w=1440, h=1000, **kw):
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, **kw)
        ctx.clock.install(time=NOON)                                  # today at noon, going on as it does: by night, half an hour ago is yesterday
        ctx.add_init_script(TEST_CITY)
        ctx.add_init_script("try { if (!sessionStorage.getItem('nc-141')) { sessionStorage.setItem('nc-141', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
        ctx.add_init_script(FAKE); ctx.add_init_script(OPENED)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE)
        pg.wait_for_function("() => typeof Chat !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=200)
        pg.wait_for_timeout(700)
        return ctx, pg
    ctx, pg = city()
    js = pg.evaluate
    js("() => News._test.typeMs(0)")
    now = js('() => Date.now()')
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    other = js("() => DB.projects.find(p => p.name !== 'Garden planner').id")
    task = lambda name: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(name)})"

    # ---------- the lines a message of the city's folds to ----------
    texts, own, named = prompts()
    fold = lambda text, by='sent': js("([text, by]) => { const f = Chat._test.foldOf({ text, by, from: '' }); return f && f.words ? f.words : f; }", [text, by])
    got = {k: fold(v) for k, v in texts.items()}
    ok(f'every prompt the T3 setup writes folds to a line that says what it was ({len(got)})', got == SAID, {k: (got.get(k), SAID.get(k)) for k in {*got, *SAID} if got.get(k) != SAID.get(k)})
    OLD = ['This task is finished. Before its turn to merge comes, try it with what is merged already.', 'Go on trying this task with what is merged.', 'The user agrees: settle the clash the way you said.']
    ok('what an attack from before 1.2.17 asked of a task, to try it with what is merged, still folds to a line in its conversation', all(isinstance(fold(x), str) for x in OLD), [fold(x) for x in OLD])
    ones = {k: fold(v) for k, v in own.items()}; first = lambda k: ones[k.split(' again')[0].split(',')[0]]
    ok(f'so do those of an attack its leader made by itself, each step by a line of its own ({len(ones)})', all(isinstance(v, str) for v in ones.values()) and len({ones[k] for k in ('take', 'tested', 'out', 'keep', 'round')} - set(SAID.values())) == 5
       and ones['on the branch'] == got['merge'] and ones['task'] == got['task'], ones)
    ok('asked again, or with more to do, a step folds to a line too, never to his own words', all(ones[k] == first(k) or 'again' in k for k in ones), ones)
    ok(f'and none of its prompts is left out here ({len(named)})', named == {'pick_message', 'rushed_round', 'tested_prompt', 'out_prompt', 'keep_prompt', 'merge_prompt', 'commit_prompt', 'finish_prompt', 'back_prompt', 'carry_prompt', 'review_prompt', 'fix_prompt', 'credit_prompt', 'cafe_prompt', 'push_prompt', 'leave_prompt', 'look_prompt', 'look_fix_prompt', 'task_message'}, named)
    copies = js(f"""() => {{ const p = getProject('{gp}'), t = {task(BEDS)}, at = Date.now(), f = (text, by = 'sent') => (Chat._test.foldOf({{ text, by, from: '' }}) || {{}}).words || null;
      return [f(taskForClaude(p, t)), f(taskForClaude(p, t, at, {{ ask: true }})), f(taskForClaude(p, t, at, {{ ask: 'brainstorm' }})), f(projectStatusForClaude(p)), f('done'), f(T3.leftText('Beds, Round 1', 2, 'questions')),
        f(T3.commitText([{{ summary: 'Beds (0.4.2)', description: '- One', files: ['a.js'] }}])), f('Which one?'), f('done', 'you')]; }}""")
    ok('a copy of a task says what was asked of it, a round or a brainstorm too; the status, Done Answering and Commit and push say theirs', copies[:7] == ['You sent Claude this task', SOME,
       SOME, SOME, SOME, SOME, SOME], copies)
    ok('his own words never fold, and a command of the terminal\'s shows nowhere', copies[7:] == [None, None] and fold('/compact', 'you') == 'skip', copies[7:])

    odd = [fold('# Note: \n\n## Note\nx'), fold('# Milestone: \nProject: P'), fold('# Attack review: \nx')]
    ok('a heading with nothing after it folds all the same', odd == ['You sent Claude a note', 'You sent Claude a milestone', 'The attack asked for a review of a task'], odd)

    # ---------- the garden, its folder, its leader, and four conversations in T3 ----------
    js(f"""() => {{ const p = getProject('{gp}'), at = Date.now(); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Rosa Field', role: 'Head Gardener', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id;
      const th = (id, title) => [{{ id, env: 'env-1234', agent: 'Opus 5.6', effort: 'high', kind: 'build', title, at: at - 6e6, last: at - 18e5 }}];
      {task(BEDS)}.threads = th('mcp:beds', {json.dumps(BEDS)}); {task(ICONS)}.threads = th('mcp:icons', {json.dumps(ICONS)}); {task(REMIND)}.threads = th('mcp:ask', {json.dumps(REMIND)}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    def put(path, doc):
        js("([k, v]) => { if (k.includes('/')) window.__sub.set(k, { text: JSON.stringify(v), t: Date.now() + (window.__ct++) }); else window.__put(k, v); }", [path, doc])
    file = lambda k: js("k => { const f = window.__sub.get(k); return f ? JSON.parse(f.text) : null; }", k)
    def item(n, by, ago, text, run=1, **o):
        return {'n': n, 'by': by, 'at': now - int(ago * M) if ago else js('() => Date.now()'), 'run': run, 'text': text, **({} if by == 'claude' else {'m': f'm{n}', 'read': True}), **o}
    def chat(tid, title, items, status='completed', turn=0, **o):
        put('t3/chats/' + tid.replace(':', '_') + '.json', {'app': 'nullovation-city', 'kind': 't3-chat', 'version': 1, 'at': js('() => Date.now()'), 'id': tid, 'env': 'env-1234', 'title': title, 'folder': GARDEN, 'status': status, 'updated': items[-1]['at'], 'turn': turn, 'items': items, 'agent': OPUS, **o})
    def thread(tid, title, status='completed', ago=1, last='', **o):
        return {'id': tid, 'env': 'env-1234', 'title': title, 'status': status, 'folder': GARDEN, 'model': 'claude-opus-5-6', 'updated': now - int(ago * M), 'created': now - 90 * M, 'background': 0, 'last': {'text': last, 'more': False, 'at': now - int(ago * M)}, 'asks': [], 'approval': False, **o}
    def watch(threads, **o):
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': js('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1234', 'threads': threads, 'models': MODELS, 'defaults': {'global': OPUS, 'projects': []},
            **{k: 1 for k in ['organizes', 'attacking', 'going', 'letting', 'tuning', 'using', 'reviewing', 'several', 'ultracode', 'committing', 'readFirst', 'waving', 'stopping', 'answering', 'chats']}, **o})
        js("() => T3.readWatch()"); pg.wait_for_timeout(120)
    def session(sid, state, tid, task='', since=5, ago=1, **o):
        put(sid + '.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': sid, 'state': state, 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': task, 'ask': task, 'reply': '', 'entry': 't3-code', 'thread': tid,
            'at': now - int(ago * M), 'since': now - int(since * M), 'started': now - 90 * M, **o})
    settle = lambda: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(200))
    COPY = lambda name: js(f"() => taskForClaude(getProject('{gp}'), {task(name)})")
    beds = [item(0, 'sent', 62, COPY(BEDS)), item(2, 'claude', 61, "I'll look at how the beds are drawn today first."), item(5, 'claude', 58, 'The beds live in one file.'), item(9, 'claude', 50, 'Dragging works; running the tests now.'),
            item(12, 'claude', 46, 'The beds sit on a grid now.\n\n- Drag a bed and it snaps\n- **Two beds never overlap**\n\nShould a bed be able to turn?'),
            item(14, 'you', 30, 'Yes, by quarter turns.\nAnd keep the middle path wide.', 2), item(16, 'claude', 29, 'On it: a quarter turn with R.', 2), item(18, 'claude', 24, 'The turn works. Now the path.', 2)]
    icons = [item(0, 'sent', 200, COPY(ICONS)), item(3, 'claude', 190, 'Thirty icons, drawn at 16 px.')]
    talk = [item(0, 'sent', 400, f'Project: Garden planner\nLeader: Rosa Field, Head Gardener\n\n{TALK}'), item(2, 'claude', 398, 'Basil, marigold and carrots.')]
    remind = [item(0, 'sent', 12, COPY(REMIND)), item(2, 'claude', 10, 'Two ways fit what you wrote.')]
    chat('mcp:beds', BEDS, beds, 'running', 2); chat('mcp:icons', ICONS, icons); chat('mcp:talk', TALK, talk); chat('mcp:ask', REMIND, remind, 'waiting', 1, asks=[ASK])
    session('s-beds', 'working', 'mcp:beds', BEDS, since=30, ago=0, thought='The path is a kind of bed nobody plants in.'); session('s-icons', 'done', 'mcp:icons', ICONS, 200, 190); session('s-ask', 'waiting', 'mcp:ask', REMIND, 10, 10, wait='question')
    session('s-talk', 'done', 'mcp:talk', '', 400, 398, ask=TALK)
    threads = lambda **k: [thread('mcp:beds', BEDS, **{'status': 'running', 'ago': 0, **k.get('beds', {})}), thread('mcp:icons', ICONS, ago=190), thread('mcp:talk', TALK, ago=398), thread('mcp:ask', REMIND, **{'status': 'waiting', 'ago': 10, 'asks': [ASK], **k.get('ask', {})})]
    watch(threads()); settle()
    put('inbox/2026-12-29-1.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': ICONS, 'thread': 'mcp:icons', 'summary': 'Thirty plant icons.', 'changes': [
        {'do': 'done', 'task': ICONS}, {'do': 'add-note', 'kind': 'decision', 'task': ICONS, 'title': 'Important decisions', 'text': '1. Icons are 16 px\n2. One color a family'}]})
    settle(); settle()

    # ---------- inside the building: one panel across its whole width, a row for each conversation ----------
    rows = lambda: js(f"() => Chat._test.model('{gp}').rows.map(r => [r.key, r.kind, r.state])")
    on = lambda: js(f"() => Chat._test.model('{gp}').on")
    js(f"() => FullView.open('{gp}')"); until(pg, "() => document.querySelectorAll('#pvLeader .ch-tile').length === 4")
    ok('a row for each conversation, what needs him first, then what works, then the news, each with where it stands',
       rows() == [['t:mcp:icons', 'you', SOME], ['t:mcp:ask', 'you', SOME], ['t:mcp:beds', 'work', 'Working, 30 min'], ['t:mcp:talk', 'news', 'Handed back']], rows())
    box = lambda sel: js("s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, r: r.right, b: r.bottom }; }", sel)
    heads = js("() => [...document.querySelectorAll('#pvLeader .ch-g')].map(g => g.textContent)")
    ok(f'under Needs you, Working and News, with how many each has ({heads})', heads == ['Needs you2', 'Working1', 'News1'], heads)
    c, v, hero, cols = box('#pvLeader .ch'), box('#pv .pv-hero'), box('#pv .pv-hero'), box('#pv .pv-cols')
    ok(f'the panel takes the whole width, between the picture and the tasks ({c and round(c["w"])} of {round(hero["w"])})', c and abs(c['w'] - hero['w']) < 8 and c['y'] > hero['b'] - 2 and cols['y'] > c['b'] - 2, [c, hero, cols])
    ok(f'about half the window high ({round(c["h"])} of 1000)', abs(c['h'] - 480) < 3, c)
    ok('it opens on what needs him first, its row marked', on() == 't:mcp:icons' and js("() => document.querySelector('#pvLeader .ch-tile.on .ch-tile-t').textContent") == ICONS, on())
    xs = lambda: dict(js("() => [...document.querySelectorAll('#pvLeader .ch-tile')].map(t => [t.querySelector('[data-k]').dataset.k, t.querySelector('.ch-x') ? t.querySelector('.ch-x').title : ''])"))
    ok('an x on what works and on the news, none on what waits on him (C1, 9 and 11); a talk\'s settles it in T3', xs() == {'t:mcp:icons': '', 't:mcp:ask': '', 't:mcp:beds': SOME, 't:mcp:talk': SOME}, xs())
    ok('nothing left of the old card: no tabs, no arrows, no Check T3, no Noted, no Talk to', js("() => !document.querySelector('#pvLeader .lc-tab, #pvLeader .lc-pg, #pvLeader .ld-t3link, #pvLeader .lc-noted, #pvTalk') && !/Check T3|Noted|Talk to /.test(document.querySelector('#pvLeader').textContent)"))
    who = js("() => { const b = document.querySelector('#pvLeaderFace'); return [document.querySelector('#pvLeader .ld-name').textContent, b && b.title, !!document.querySelector('#chNew-mid')]; }")
    ok(f'its leader over the rows, a click on the face picking another, and New talk ({who})', who == ['Rosa Field', SOME, True], who)

    # ---------- a conversation, whole ----------
    def pick(key, w='mid'): js("([k, w]) => (w === 'full' ? document.querySelector('.ch-pop') : document.querySelector('#pvLeader')).querySelector('[data-k=\"' + CSS.escape(k) + '\"]').click()", [key, w]); until(pg, f"() => Chat._test.view('{w}').c && Chat._test.view('{w}').c.doc", 3000); pg.wait_for_timeout(60)
    FLOW = """(w) => { const v = Chat._test.view(w), T = e => e.innerText.replace(/\\s+/g, ' ').trim(), text = e => [...e.querySelectorAll('.ch-text > *:not(.ch-gapline)')].map(T).join(' / ');
      return [...v.inn.children].map(e => { const c = e.classList, m = e.querySelector('.ch-mark');
        if (c.contains('ch-day')) return ['day', T(e)];
        if (c.contains('ch-fold')) return ['fold', T(e.querySelector('.ch-fold-b span[dir]')), c.contains('on')];
        if (c.contains('typing')) return ['typing', e.querySelector('.ch-thought > span').textContent];
        if (c.contains('ch-help')) return ['help', T(e.querySelector('p')), [...e.querySelectorAll('li')].map(l => [l.className, T(l.querySelector('[dir]') || l)])];
        if (c.contains('ch-why') || c.contains('ch-stopped')) return ['says', T(e)];
        if (c.contains('ch-did')) return ['did', T(e)];
        if (c.contains('lc-part')) return ['part', e.dataset.t, [...e.querySelector('.lc-part-text').childNodes].filter(n => !(n.classList && n.classList.contains('sr-only'))).map(n => n.textContent).join('').trim(), [...e.querySelectorAll('button')].map(T)];
        if (e.querySelector('.ch-file')) return ['added', T(e.querySelector('.pv-tnote-t')), [...e.querySelectorAll('.ch-file button.ld-del')].map(T), T(e.querySelector('.ch-meta'))];
        if (c.contains('mine')) return ['mine', text(e), m ? m.classList[1] : '', !!e.querySelector('.ch-q')];
        if (c.contains('theirs')) return ['claude', text(e), !!e.querySelector('.ch-face .ld-face')];
        return ['?', e.className]; }); }"""
    flow = lambda w='mid': js(FLOW, w)
    pick('t:mcp:beds')
    f = flow()
    ok('a conversation from its first message, the newest at the bottom: the day, the task he sent folded, Claude\'s words at the left with the leader\'s face, his at the right with two ticks, and Claude\'s thought as if it types',
       [x for x in f if x[0] != 'day'] == [['fold', 'You sent Claude this task', False], ['fold', '3 notes while it worked', False], ['claude', 'The beds sit on a grid now. / Drag a bed and it snaps Two beds never overlap / Should a bed be able to turn?', True],
        ['mine', 'Yes, by quarter turns. / And keep the middle path wide.', 'two', False], ['claude', 'On it: a quarter turn with R.', True], ['fold', '1 note so far', False], ['typing', 'The path is a kind of bed nobody plants in.']], f)
    ok('Claude\'s words read as Markdown, a list and bold', js("() => { const l = document.querySelector('#pvLeader .ch-text ul li strong, #pvLeader .ch-text ul li b'); return l && l.textContent; }") == 'Two beds never overlap')
    ok('at the newest when it opens', js("() => { const f = document.querySelector('#pvLeader .ch-flow'); return f.scrollHeight - f.scrollTop - f.clientHeight < 3; }"))
    ts = js("() => [...document.querySelectorAll('#pvLeader time')].filter(e => e.offsetWidth).map(e => e.textContent)")
    ok(f'its times are on the 12 hour clock ({ts})', len(ts) > 3 and all(re.fullmatch(r'(1[0-2]|[1-9]):[0-5]\d [AP]M( to (1[0-2]|[1-9]):[0-5]\d [AP]M)?|\w{3}|\d+ \w+', t) for t in ts) and any('M' == t[-1] for t in ts), ts)
    over = js("() => [...document.querySelectorAll('#pvLeader .ch-b')].map(b => { const t = b.querySelector('.ch-meta'), g = b.querySelector('.ch-gap'); return t && g ? g.offsetWidth - t.offsetWidth : 0; }).filter(x => x < 0)")
    ok('and each has its room beside the last line', over == [], over)
    h1 = box('#pvLeader .ch')['h']; pick('t:mcp:talk'); h2 = box('#pvLeader .ch')['h']; pick('t:mcp:beds')
    ok(f'the panel keeps its height, whatever the conversation ({h1}, {h2})', h1 == h2)
    hd = js("() => { const h = document.querySelector('#pvLeader .ch-head'); return [h.querySelector('.ch-title').textContent, h.querySelector('.ch-title').tagName, h.querySelector('.ch-line').textContent, [...h.querySelectorAll('button')].map(b => b.getAttribute('aria-label') || b.textContent)]; }")
    ok(f'its head: the task\'s whole name, a link, where it stands, T3\'s mark, Open Task and the large view ({hd})', hd == [BEDS, 'A', 'Working, started 30 minutes ago', ['Open it in T3', 'Open Task', SOME]], hd)
    js("() => { window.__opened.length = 0; document.querySelector('#chT3-mid').click(); }")
    ok('T3\'s mark opens it in T3', js('() => window.__opened') == ['t3code://threads/env-1234/mcp%3Abeds'], js('() => window.__opened'))
    pg.click('#chTask-mid'); until(pg, "() => FullView.sideOpen && FullView.sideOpen()") if js("() => !!FullView.sideOpen") else pg.wait_for_timeout(400)
    ok('Open Task opens the task beside it, as a click on it in the list does', js("() => { const s = document.querySelector('#pvSide'); return !!s && !s.hidden && s.textContent.includes('Description'); }"), js("() => (document.querySelector('#pvSide') || {}).className"))
    pg.screenshot(path=str(SH / '1410-panel.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(250)

    # ---------- folds ----------
    js("() => [...document.querySelectorAll('#pvLeader button.ch-fold-b')].find(b => b.textContent.includes('notes while')).click()"); pg.wait_for_timeout(80)
    notes = js("() => [...document.querySelectorAll('#pvLeader .ch-fold.on .ch-note .md')].map(x => x.textContent)")
    ok(f'the notes open in place, each with its time ({len(notes)})', notes == ["I'll look at how the beds are drawn today first.", 'The beds live in one file.', 'Dragging works; running the tests now.'], notes)
    js("() => [...document.querySelectorAll('#pvLeader button.ch-fold-b')].find(b => b.textContent.includes('You sent')).click()"); pg.wait_for_timeout(80)
    ok('and so does what the city sent, whole', js("() => [...document.querySelectorAll('#pvLeader .ch-fold.on.mid .ch-fold-body')].map(x => x.textContent).join('')").startswith('Task: ' + BEDS))
    js("() => { for (const b of [...document.querySelectorAll('#pvLeader button.ch-fold-b[aria-expanded=\"true\"]')]) b.click(); }"); pg.wait_for_timeout(80)

    # ---------- what Claude added, and what waits on him ----------
    pick('t:mcp:icons'); f = flow()
    ok('what Claude added sits where it came, as a file does in a chat, with Delete', [x[0:3] for x in f if x[0] == 'added'] == [['added', 'Important decisions', ['Delete']]] and [x[0] for x in f].index('added') > [x[0] for x in f].index('claude'), f)
    ok('what waits on him is the last thing over the box: Tick it and No', f[-1] == ['part', 'approval', SOME, ['Tick it', 'No']], f[-1])
    js("() => document.querySelector('#pvLeader .ch-file .ld-del').click()"); pg.wait_for_timeout(200)
    ok('Delete takes the note off the task, with Undo in a toast', not [x for x in flow() if x[0] == 'added'] and js("() => [...document.querySelectorAll('#toast .toast-act')].map(b => b.textContent)") == ['Undo'], [flow(), js("() => document.querySelector('#toast').textContent")])
    js("() => document.querySelector('#toast .toast-act').click()"); pg.wait_for_timeout(200)
    ok('Undo puts it back', len([x for x in flow() if x[0] == 'added']) == 1)

    # ---------- a question of Claude's ----------
    clear = lambda: js("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/(send|chat-ask|organize)-/.test(k)) window.__sub.delete(k); window.__opened.length = 0; }")
    sends = lambda what='send': js("w => [...window.__sub].filter(([k]) => k.startsWith('t3/' + w + '-')).map(([, f]) => JSON.parse(f.text))", what)
    def said(d, **a):
        """the helper's answer to a send"""
        js("([id, a]) => { window.__sub.delete('t3/send-' + id + '.json'); window.__sub.set('t3/' + id + '.done.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-sent', version: 1, id, ...a }), t: Date.now() }); }", [d['id'], a])
        until(pg, f"() => !window.__sub.has('t3/{d['id']}.done.json')", 4000); pg.wait_for_timeout(120)
    pick('t:mcp:ask'); f = flow(); clear()
    ok('a question of Claude\'s shows with its choices, over the box', f[-1][:3] == ['part', 'answer', 'When should a reminder come?'] and f[-1][3] == ['In the morning', 'When the soil is dry'], f[-1])
    rec = js("() => { const b = document.querySelector('#chQ-mid-0-0'); return [b.classList.contains('rec'), b.title, document.querySelector('#chText-mid').placeholder]; }")
    ok(f'the one it recommends marked, its words in the tooltip; the box answers too ({rec})', rec == [True, SOME, SOME], rec)
    pg.click('#chQ-mid-0-0'); pg.wait_for_timeout(250); d = sends()
    ok('a click sends the answer to T3, with the question it is for', len(d) == 1 and d[0]['action'] == 'answer' and d[0]['request'] == 'req-1' and d[0]['answers'] == {'q1': 'In the morning (Recommended)'} and d[0]['thread'] == 'mcp:ask', d)
    said(d[0], ok=True, thread='mcp:ask', env='env-1234', answered=True); f = flow()
    ok('the question and his answer stay in the conversation, and Claude is at work again', [x for x in f if x[0] in ('claude', 'mine', 'typing')] == [['claude', 'Two ways fit what you wrote.', True], ['claude', 'Reminders / When should a reminder come?', True], ['mine', 'In the morning', 'two', False], ['typing', SOME]]
       and dict((r[0], r[1]) for r in rows())['t:mcp:ask'] == 'work', [f, rows()])

    # ---------- writing: his message at once with its mark, T3's own copy in its place ----------
    settle(); watch(threads(ask={'status': 'running', 'asks': [], 'ago': 0})); pick('t:mcp:beds'); clear()
    btn = lambda w='mid': js("w => { const b = document.querySelector('#chSend-' + w); return [b.dataset.s, b.title, b.disabled]; }", w)
    ok(f'while Claude works and nothing is typed, Send is Stop ({btn()})', btn() == ['stop', SOME, False], btn())
    pg.click('#chText-mid'); pg.keyboard.type('Call the path the walk.')
    ok(f'a word typed, and it is Send again ({btn()})', btn()[0] == 'send', btn())
    pg.keyboard.press('Shift+Enter'); pg.keyboard.type('In the file too.'); tall = box('#chText-mid')['h']
    ok(f'Shift+Enter is a new line, the box growing with it ({round(tall)})', js("() => document.querySelector('#chText-mid').value") == 'Call the path the walk.\nIn the file too.' and tall > 50)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(150); d = sends(); f = flow()
    ok('Enter sends it, steering the turn at work, into its own thread', len(d) == 1 and (d[0]['action'], d[0]['mode'], d[0]['thread'], d[0]['message']) == ('reply', 'steer', 'mcp:beds', 'Call the path the walk.\nIn the file too.') and js('() => window.__opened') == ['nullovation-t3:send/' + d[0]['id']], d)
    ok('it stands in the conversation at once, on its way, the box empty with the focus still in it', f[-2] == ['mine', 'Call the path the walk. / In the file too.', 'clock', False] and js("() => [document.activeElement.id, document.activeElement.value]") == ['chText-mid', ''], f[-2:])
    ok('and no toast says it', not js("() => document.querySelector('#toast').classList.contains('show') && /Steer|Sending/.test(document.querySelector('#toast').textContent)"))
    said(d[0], ok=True, thread='mcp:beds', env='env-1234', message='m-new', run=2, steered=True); f = flow()
    ok('T3 has it: one tick, and Claude reads it', f[-2][2] == 'one' and f[-1] == ['typing', SOME], f[-2:])
    js("() => { let once = true; T3.onChat(() => { if (once) { once = false; throw new Error('cannot be drawn'); } }); }")
    beds2 = beds + [item(20, 'sent', 0, 'Call the path the walk.\nIn the file too.', 2, m='m-new')]
    chat('mcp:beds', BEDS, beds2, 'running', 2); until(pg, "() => Chat._test.sent().every(e => e.kind === 'answer')", 4000); f = flow()
    ok('Claude read it: two ticks, T3\'s own copy in the place of the city\'s', [x for x in f if x[0] == 'mine'][-1] == ['mine', 'Call the path the walk. / In the file too.', 'two', False] and len([x for x in f if x[0] == 'mine']) == 2, f)
    beds3 = beds2 + [item(22, 'claude', 0, 'Renamed, and old files still open.', 2)]
    chat('mcp:beds', BEDS, beds3, 'running', 2); until(pg, "() => /Renamed/.test(document.querySelector('#pvLeader').textContent)", 4000); f = flow()
    ok('its first words after his show, as a reply', f[-2] == ['claude', 'Renamed, and old files still open.', True], f[-3:])
    ok('a word that could not be drawn is said once on the page, and never ended the reading', [e for e in errors if 'cannot be drawn' in e] == errors and len(errors) == 1, errors)
    errors.clear()
    ok('the newest stays in view as words come', js("() => { const f = document.querySelector('#pvLeader .ch-flow'); return f.scrollHeight - f.scrollTop - f.clientHeight < 3; }"))

    # Queue, behind the three dots, and with Ctrl+Enter
    clear(); pg.click('#chText-mid'); pg.keyboard.type('Then the icons.'); pg.click('#chMore-mid'); pg.wait_for_timeout(80)
    pg.click('#chQueue-mid'); pg.wait_for_timeout(150); d = sends()
    ok('it sends it as the next turn', len(d) == 1 and d[0]['mode'] == 'queue' and d[0]['message'] == 'Then the icons.', d)
    said(d[0], ok=True, thread='mcp:beds', env='env-1234', message='m-q', run=3, queued=True)
    ok('and its message says it goes next', [x for x in flow() if x[0] == 'mine'][-1] == ['mine', 'Then the icons.', 'one', True], flow()[-3:])
    chat('mcp:beds', BEDS, beds3, 'running', 2, queued=[{'run': 'run:3', 'text': 'Typed in T3, for later'}]); until(pg, "() => /for later/.test(document.querySelector('#pvLeader').textContent)", 4000)
    q = js("() => { const r = [...document.querySelectorAll('#pvLeader .ch-row.mine')].pop(); return [r.querySelector('.ch-text').textContent, !!r.querySelector('.ch-q'), !!r.querySelector('time')]; }")
    ok('one queued in T3\'s own window goes next too, with no time, since T3 does not say when', q == ['Typed in T3, for later', True, False], q)
    chat('mcp:beds', BEDS, beds3, 'running', 2); until(pg, "() => !/for later/.test(document.querySelector('#pvLeader').textContent)", 4000)
    js("() => Chat._test.forget()")

    # one that did not go: a red mark, why, Send it, and an x that takes it back
    pick('t:mcp:talk'); clear(); pg.click('#chText-mid'); pg.keyboard.type('And next to beans?'); pg.keyboard.press('Enter'); pg.wait_for_timeout(120); d = sends()
    ok('an idle conversation starts on it', d and d[0]['mode'] == 'auto' and d[0]['thread'] == 'mcp:talk', d)
    said(d[0], ok=False, error='T3 Code is not running', down=True)
    bad = lambda: js("() => { const e = document.querySelector('#pvLeader .ch-bad'); return e ? [e.querySelector('span').textContent, [...e.querySelectorAll('button')].map(b => b.getAttribute('aria-label') || b.textContent)] : null; }")
    ok(f'not sent: a red mark, why, Send it, and an x that takes it back ({bad()})', bad() == ['Not sent: T3 was closed.', ['Send it', SOME]] and [x for x in flow() if x[0] == 'mine'][-1][2] == 'bad', bad())
    pg.reload(); pg.wait_for_function("() => typeof Chat !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=200); pg.wait_for_timeout(900)
    ok('it waits there through a reload', js("() => Chat._test.sent().map(e => [e.st, e.text])") == [['bad', 'And next to beans?']], js("() => Chat._test.sent()"))

    # the same city after the reload: the folder given again (this one lives in the page), its files as they were
    js("() => News._test.typeMs(0)"); open_settings(pg, 'links')
    if js("() => !!document.querySelector('#btnClaudeConnect')"): pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    close_settings(pg)
    session('s-beds', 'working', 'mcp:beds', BEDS, since=30, ago=0, thought='The path is a kind of bed nobody plants in.'); session('s-icons', 'done', 'mcp:icons', ICONS, 200, 190); session('s-ask', 'working', 'mcp:ask', REMIND, 10, 0); session('s-talk', 'done', 'mcp:talk', '', 400, 398, ask=TALK)
    chat('mcp:beds', BEDS, beds3, 'running', 2); chat('mcp:icons', ICONS, icons); chat('mcp:talk', TALK, talk); chat('mcp:ask', REMIND, remind, 'running', 1); watch(threads(ask={'status': 'running', 'asks': [], 'ago': 0})); settle()
    js(f"() => FullView.open('{gp}')"); until(pg, "() => document.querySelectorAll('#pvLeader .ch-tile').length === 4"); pick('t:mcp:talk'); clear()
    pg.click('#pvLeader .ch-again'); pg.wait_for_timeout(150); d = sends()
    ok('Send it sends the same words again', len(d) == 1 and d[0]['message'] == 'And next to beans?' and [x for x in flow() if x[0] == 'mine'][-1][2] == 'clock', d)
    said(d[0], ok=False, error='This thread is archived.')
    ok(f'T3\'s own reason, when it has one ({bad()[0]})', bad()[0] == 'Not sent: This thread is archived.', bad())
    pg.click('#pvLeader .ch-forget'); pg.wait_for_timeout(100)
    ok('taken back, it is gone', bad() is None and js("() => Chat._test.sent().filter(e => e.kind !== 'answer').length") == 0)

    # ---------- what is typed stays, whatever is drawn again ----------
    pg.click('#chText-mid'); pg.keyboard.type('Half a thought'); [pg.keyboard.press('ArrowLeft') for _ in range(7)]
    same = js("() => { const a = document.querySelector('#chText-mid'); FullView.render(); const b = document.querySelector('#chText-mid'); return [a === b, document.activeElement === b, b.value, b.selectionStart]; }")
    ok(f'the building drawn again leaves the box, its words and the caret where they were ({same})', same == [True, True, 'Half a thought', 7], same)
    pick('t:mcp:beds'); e1 = js("() => document.querySelector('#chText-mid').value"); pick('t:mcp:talk')
    ok('each conversation keeps what is typed in it', e1 == '' and js("() => document.querySelector('#chText-mid').value") == 'Half a thought', e1)

    # ---------- the model a conversation goes on with (M2, 15) ----------
    pick('t:mcp:beds'); clear()
    line = lambda w='mid': bot_words(pg, '#chAgent-' + w)
    ok(f'under the box, what the conversation runs on ({line()})', 'Opus 5.6, High' in line(), line())
    pg.click('#chAgent-mid'); pg.wait_for_timeout(80)
    opts = js("() => [...document.querySelectorAll('#pvLeader .ch-agent .oc-folder-opt')].map(b => [b.textContent.replace(/\\s+/g, ' ').trim(), b.classList.contains('on')])")
    ok('its list has T3\'s models and their efforts, no default: a conversation has one', [o[0] for o in opts] == ['Claude Opus 5.6', 'Claude Sonnet 5.6', 'Claude Haiku 5.5', 'Low', 'Medium', 'High', 'Extra high', 'Max'] and [o[0] for o in opts if o[1]] == ['Claude Opus 5.6', 'High'], opts)
    js("() => [...document.querySelectorAll('#pvLeader .oc-folder-opt')].find(b => b.textContent.includes('Sonnet')).click()"); pg.wait_for_timeout(60)
    js("() => [...document.querySelectorAll('#pvLeader .oc-folder-opt')].find(b => b.textContent.trim() === 'Max').click()"); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/chat-ask-'))", 3000)
    a = sends('chat-ask')
    ok('a model, then its effort: one ask to the watcher, for Claude\'s next turn', len(a) == 1 and {k: a[0].get(k) for k in ('do', 'thread', 'model', 'effort')} == {'do': 'agent', 'thread': 'mcp:beds', 'model': 'claude-sonnet-5-6', 'effort': 'max'} and 'Sonnet 5.6, Max' in line(), [a, line()])
    chat('mcp:beds', BEDS, beds3, 'running', 2, asked={'id': a[0]['id'], 'do': 'agent', 'ok': False, 'at': now, 'why': 'It runs on something else.'}); until(pg, "() => /kept the model/.test(document.querySelector('#toast').textContent)", 4000)
    ok('T3 keeping its model is said, and the line goes back', 'Opus 5.6, High' in line(), line())
    pg.click('#chAgent-mid'); pg.wait_for_timeout(80); pg.focus('.bt-list [data-ultra]'); kept = []
    for _ in range(2): pg.keyboard.press('Space'); pg.wait_for_timeout(200); kept.append(js("() => document.activeElement.dataset.ultra"))
    ok('Ultracode, the last of its list, ticked and back: the focus stays on it', kept == ['1', '1'], kept)
    pg.keyboard.press('Tab'); pg.wait_for_timeout(80)
    ok('and Tab from it leaves the list, which closes', not js("() => !!document.querySelector('.bt-list')") and js("() => document.activeElement !== document.body && document.activeElement.id !== 'chAgent-mid'"), js("() => document.activeElement.outerHTML.slice(0, 90)"))
    until(pg, lambda: len(sends('chat-ask')) == 2, 3000)      # what was ticked goes to the watcher a moment later: not into what follows

    # ---------- with two Claudes in T3, a conversation stays on the one it started on (Claude Account, Round 1, p3) ----------
    clear()
    BIRCH = [{**m, 'provider': 'claudeAgent_work'} for m in MODELS[:1]] + [{**MODELS[0], 'provider': 'claudeAgent_work', 'id': 'claude-fable-5-2', 'label': 'Claude Fable 5.2'}]
    two = dict(models=MODELS + BIRCH, accounts=[{'id': 'claudeAgent', 'name': 'Atlas'}, {'id': 'claudeAgent_work', 'name': 'Birch'}], account='claudeAgent_work', accountAt=1)
    watch(threads(beds={'account': 'claudeAgent'}), **two); until(pg, "() => (T3.account() || {}).id === 'claudeAgent_work'", 4000)
    ok('the city on his other account, its own list is that account\'s models', js("() => T3.AGENTS.filter(a => a.provider).map(a => [a.provider, a.id])") == [['claudeAgent_work', 'claude-fable-5-2'], ['claudeAgent_work', 'claude-opus-5-6']], js("() => T3.AGENTS.map(a => a.id)"))
    ok(f'a conversation that runs on the first names its account on its line ({line()})', 'Opus 5.6, High' in line() and 'Atlas' in line() and 'Birch' not in line(), line())
    pg.click('#chAgent-mid'); pg.wait_for_timeout(80)
    opts = js("() => [...document.querySelectorAll('#pvLeader .ch-agent .oc-folder-opt')].map(b => b.textContent.replace(/\\s+/g, ' ').trim())")
    ok('and its list is its own account\'s models, whatever the city is on now', opts[:3] == ['Claude Opus 5.6', 'Claude Sonnet 5.6', 'Claude Haiku 5.5'] and 'Atlas' in js("() => document.querySelector('#pvLeader .ch-agent').textContent"), opts)
    js("() => [...document.querySelectorAll('#pvLeader .oc-folder-opt')].find(b => b.textContent.includes('Sonnet')).click()"); pg.wait_for_timeout(60)
    js("() => [...document.querySelectorAll('#pvLeader .oc-folder-opt')].find(b => b.textContent.trim() === 'Max').click()"); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/chat-ask-'))", 3000)
    a = sends('chat-ask')
    ok('a model picked for it names its own account, never the one the city is on', len(a) == 1 and (a[0].get('provider'), a[0].get('model')) == ('claudeAgent', 'claude-sonnet-5-6'), a)
    chat('mcp:beds', BEDS, beds3, 'running', 2, asked={'id': a[0]['id'], 'do': 'agent', 'ok': False, 'at': now, 'why': 'It runs on something else.'}); until(pg, "() => /Opus 5.6, High/.test(document.querySelector('#chAgent-mid').getAttribute('aria-label'))", 4000)
    watch(threads()); until(pg, "() => !T3.account()", 4000)
    ok('with one Claude in T3 again, no account is named', 'Atlas' not in line() and 'Opus 5.6, High' in line() and js("() => T3.AGENTS.filter(a => a.provider).length") == 3, line())

    # ---------- Stop ----------
    clear(); pg.click('#chSend-mid'); pg.wait_for_timeout(200); a = sends('chat-ask')
    ok(f'Stop asks the watcher to end the turn, and waits ({btn()})', len(a) == 1 and (a[0]['do'], a[0]['thread']) == ('stop', 'mcp:beds') and btn() == ['stop', 'Stopping', True], [a, btn()])
    chat('mcp:beds', BEDS, beds3, 'cancelled', 0, stopped={'why': 'You stopped it in T3.'}, asked={'id': a[0]['id'], 'do': 'stop', 'ok': True, 'at': now}); watch(threads(beds={'status': 'cancelled'}, ask={'status': 'running', 'asks': [], 'ago': 0}))
    until(pg, "() => /You stopped it here/.test(document.querySelector('#pvLeader').textContent)", 4000); f = flow()
    ok('stopped, the conversation stays in view and says he stopped it, with nothing red', f[-1] == ['says', SOME] and on() == 't:mcp:beds' and ['t:mcp:beds', 'news', SOME] in rows() and btn()[0] == 'send', [f[-1], rows()])

    # ---------- an OK, given only in T3's window ----------
    chat('mcp:beds', BEDS, beds3, 'waiting', 2, approval=True); watch(threads(beds={'status': 'waiting', 'approval': True, 'pending': 1}, ask={'status': 'running', 'asks': [], 'ago': 0})); until(pg, "() => !!document.querySelector('#chOpenT3-mid')", 4000); f = flow(); clear()
    ok('Claude waits for his OK: said over the box, with Open in T3', f[-1] == ['part', 'approval', SOME, ['Open in T3']] and ['t:mcp:beds', 'you', SOME] in rows(), [f[-1], rows()])
    t3 = lambda size='mid': js("s => { const b = document.querySelector('#chT3-' + s); return b && [b.classList.contains('settled'), b.classList.contains('call'), b.getAttribute('aria-label'), getComputedStyle(b).animationName, b.title]; }", size)
    ok(f'the big T3 has a red ! and a nod while only T3 can help (The Big T3, B1, 7) ({t3()})', t3() == [False, True, SOME, 'ch-t3-nod', 'Opens this conversation in T3'] and js("() => !!document.querySelector('#chT3-mid .ch-t3-call svg') && !document.querySelector('#chT3-mid .ch-t3-settled')"), t3())
    pg.locator('#pvLeader .ch-head').screenshot(path=str(SH / '1414-t3-call.png'))
    pg.click('#chOpenT3-mid'); ok('which opens that conversation in T3', js('() => window.__opened') == ['t3code://threads/env-1234/mcp%3Abeds'])
    clear(); pg.click('#chText-mid'); pg.keyboard.type('Go on after it.'); pg.keyboard.press('Enter'); pg.wait_for_timeout(120); d = sends()
    ok('what he writes meanwhile waits its turn', len(d) == 1 and d[0]['mode'] == 'queue', d)
    js("() => Chat._test.forget()")

    # ---------- the big T3 once its conversation is settled (The Big T3, Round 1, A1, D) ----------
    plain = [False, False, 'Open it in T3', 'none', 'Opens this conversation in T3']; busy = {'status': 'running', 'asks': [], 'ago': 0}
    chat('mcp:beds', BEDS, beds3, 'completed', 2); watch(threads(beds={'status': 'completed'}, ask=busy)); pick('t:mcp:beds'); until(pg, "() => !document.querySelector('#chT3-mid').classList.contains('call')", 3000)
    ok(f'handed back and not settled, it is as it was ({t3()})', t3() == plain, t3())
    js("() => document.querySelector('#chT3-mid').focus()")
    watch(threads(beds={'status': 'completed', 'settled': True}, ask=busy)); until(pg, "() => document.querySelector('#chT3-mid').classList.contains('settled')", 3000)
    look = js("() => { const b = document.querySelector('#chT3-mid'), i = getComputedStyle(b.querySelector('.ch-t3-ic')); return [i.opacity, i.filter, !!b.querySelector('.ch-t3-settled svg'), document.activeElement === b]; }")
    ok(f'settled in T3, it is greyed under a tick at once, the focus kept ({look})', t3() == [True, False, SOME, 'none', 'Opens this conversation in T3'] and look == ['0.5', 'grayscale(1)', True, True], [t3(), look])
    pg.locator('#pvLeader .ch-head').screenshot(path=str(SH / '1415-t3-settled.png'))
    pg.click('#chOpen'); pg.wait_for_timeout(150); ok('the large view says it too', t3('full')[0] is True, t3('full')); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    pick('t:mcp:icons'); ok('one not settled keeps the T3 it had', t3() == plain, t3()); pick('t:mcp:beds')
    kept = lambda: js("() => Object.keys(JSON.parse(localStorage.getItem('nullovation-city:t3Settled') || '{}'))")
    session('s-beds', 'done', 'mcp:beds', BEDS, since=30, ago=1); settle(); watch(threads(ask=busy)[1:]); s1 = t3()[0]; watch([], running=False); s2 = t3()[0]
    ok('T3\'s last word holds once the watcher no longer lists it, and while T3 is closed', s1 and s2 and kept() == ['mcp:beds'], [s1, s2, kept()])
    chat('mcp:beds', BEDS, beds3, 'running', 2); watch(threads(beds={'status': 'running', 'settled': True}, ask=busy)); until(pg, "() => !document.querySelector('#chT3-mid').classList.contains('settled')", 3000)
    ok('Claude at work on it again: no tick, before T3 has said so', t3() == plain, t3())
    chat('mcp:beds', BEDS, beds3, 'completed', 2); watch(threads(beds={'status': 'completed', 'settled': False}, ask=busy)); pg.wait_for_timeout(700)
    ok('gone on with, it is not settled any more', t3() == plain and kept() == [], [t3(), kept()])
    js("() => { const now = Date.now(), t = DB.projects[0].todos.find(x => (x.threads || []).some(h => h.id === 'mcp:beds')); if (t) t.threads.find(h => h.id === 'mcp:beds').settled = now; Chat._test && Chat.refresh && Chat.refresh(); }")
    ok('the city having asked T3 to settle it is not enough', t3() == plain, t3())
    js("() => { for (const p of DB.projects) for (const t of p.todos) for (const h of t.threads || []) delete h.settled; }")
    session('s-beds', 'working', 'mcp:beds', BEDS, since=30, ago=0, thought='The path is a kind of bed nobody plants in.'); settle()

    # ---------- at its tests: the box stays (C1, 8) ----------
    chat('mcp:beds', BEDS, beds3, 'running', 2, bgWait=True, waits=['Run the tests for what changed']); watch(threads(beds={'status': 'running', 'bgWait': True, 'background': 1, 'waits': ['Run the tests for what changed']}, ask={'status': 'running', 'asks': [], 'ago': 0}))
    pick('t:mcp:beds'); until(pg, "() => /Now: Run the tests/.test(document.querySelector('#pvLeader').textContent)", 4000)
    r = dict((x[0], x[2]) for x in rows())['t:mcp:beds']
    ok(f'at its tests it says what it runs, and he can write ({r})', flow()[-1] == ['typing', 'Now: Run the tests for what changed'] and btn()[0] == 'send' and not js("() => document.querySelector('#chText-mid').disabled"), [flow()[-1], r])

    # ---------- the other Claudes it has at work (his task "Show Claude's helpers while they work") ----------
    now = js('() => Date.now()'); two = [{'what': 'Read the soil pages', 'at': now - 3 * M}, {'what': 'Count the seed packets, and say which of the shelves they are on and how many of each are left', 'at': now}]
    chat('mcp:beds', BEDS, beds3, 'running', 2, bgWait=True, helpers=two); watch(threads(beds={'status': 'running', 'bgWait': True}, ask={'status': 'running', 'asks': [], 'ago': 0})); until(pg, "() => document.querySelector('#pvLeader .ch-help')", 4000); f = flow()
    ok('how many helpers work and what each is on, over Claude, who waits for them', f[-2][0] == 'help' and '2' in f[-2][1] and f[-2][2] == [['ch-help-one', x['what']] for x in two] and f[-1] == ['typing', SOME], f[-2:])
    ok('and for how long', js("() => [...document.querySelectorAll('#pvLeader .ch-help time')].map(e => e.textContent)")[0] == '3 min')
    pg.locator('#pvLeader').screenshot(path=str(SH / '1416-helpers.png'))
    many = [two[0]] + [{'what': 'walker %d' % i, 'at': now, 'of': 'Views on the paths'} for i in range(10)]
    chat('mcp:beds', BEDS, beds3, 'running', 2, helpers=many); until(pg, "() => document.querySelector('#pvLeader .ch-help-of')", 4000); g = flow()[-2]
    ok('a workflow\'s under its words, 8 at most and how many more', '11' in g[1] and [x[0] for x in g[2]] == ['ch-help-one', 'ch-help-of'] + ['ch-help-one'] * 7 + ['ch-help-more'] and g[2][1][1] == 'Views on the paths' and '3' in g[2][-1][1], g)
    ok('nothing past the panel\'s edge', js("() => { const f = document.querySelector('#pvLeader .ch-flow'); return f.scrollWidth <= f.clientWidth; }"))
    pg.locator('#pvLeader').screenshot(path=str(SH / '1417-helpers-many.png'))
    watch([], running=False); until(pg, "() => !document.querySelector('#pvLeader .ch-help')", 3000)
    ok('T3 closed, none is said to work', not [x for x in flow() if x[0] == 'help'], flow()[-2:])
    chat('mcp:beds', BEDS, beds3, 'running', 2, bgWait=True, waits=['Run the tests for what changed']); watch(threads(beds={'status': 'running', 'bgWait': True, 'background': 1, 'waits': ['Run the tests for what changed']}, ask={'status': 'running', 'asks': [], 'ago': 0})); until(pg, "() => /Now: Run the tests/.test(document.querySelector('#pvLeader').textContent)", 4000)

    # ---------- the x on a row (C1, 9 and 11) ----------
    clear(); js("() => document.querySelector('#pvLeader .ch-x[data-x=\"t:mcp:talk\"]').click()"); until(pg, "() => [...window.__sub.keys()].some(k => k.startsWith('t3/organize-'))", 3000); d = sends('organize')
    ok('closed, it goes, and its thread is asked to settle, with Undo', 't:mcp:talk' not in [x[0] for x in rows()] and d and d[0]['settle'] == ['mcp:talk'] and js("() => [...document.querySelectorAll('#toast .toast-act')].map(b => b.textContent)") == ['Undo'], [rows(), d])
    js("() => document.querySelector('#toast .toast-act').click()"); pg.wait_for_timeout(200)
    ok('Undo brings it back', 't:mcp:talk' in [x[0] for x in rows()], rows())

    # ---------- a new talk (M2, 15) ----------
    clear(); pg.click('#chNew-mid'); pg.wait_for_timeout(120); f = flow()
    hd = js("() => [document.querySelector('#pvLeader .ch-title').textContent, document.querySelector('#pvLeader .ch-line').textContent, document.querySelector('#chText-mid').placeholder, document.activeElement.id]")
    ok(f'New talk is an empty conversation, its leader saying where the building stands ({hd})', hd == ['New talk', SOME, 'Ask Rosa something new', 'chText-mid'] and len(f) == 1 and f[0][0] == 'claude' and 'to go' in f[0][1], [hd, f])
    ok(f'on the building\'s own T3 agent ({line()})', '(Opus 5.6)' in line(), line())
    pg.keyboard.type('What should I plant in January?'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200); d = sends(); new = [x for x in rows() if x[0].startswith('x:')]
    ok('sent, a thread of its own starts in the building\'s folder, naming the building and its leader first', len(d) == 1 and 'thread' not in d[0] and d[0]['folder'] == GARDEN and d[0]['title'] == 'What should I plant in January?' and d[0]['message'] == 'Project: Garden planner\nLeader: Rosa Field, Head Gardener\n\nWhat should I plant in January?', d)
    ok(f'and it is a row at once, under his words ({new})', len(new) == 1 and new[0][1:] == ['work', SOME] and on() == new[0][0] and flow()[-1] == ['mine', 'What should I plant in January?', 'clock', False], [new, flow()])
    said(d[0], ok=True, thread='mcp:new', env='env-1234')
    ok('T3 has it: the same row, now that conversation, Claude at work on it', on() == 't:mcp:new' and [x[1] for x in rows() if x[0] == 't:mcp:new'] == ['work'] and flow()[-2][:3] == ['mine', 'What should I plant in January?', 'one'], [rows(), flow()])
    chat('mcp:new', 'What should I plant in January?', [item(0, 'sent', 0, d[0]['message'], m='m-1'), item(2, 'claude', 0, 'Broad beans, and garlic.')]); base = threads(ask={'status': 'running', 'asks': [], 'ago': 0}); watch([thread('mcp:new', 'What should I plant in January?', ago=0)] + base)
    until(pg, "() => /Broad beans/.test(document.querySelector('#pvLeader').textContent)", 4000)
    ok('answered, his words as he wrote them', [x[:2] for x in flow() if x[0] != 'day'] == [['mine', 'What should I plant in January?'], ['claude', 'Broad beans, and garlic.']] and ['t:mcp:new', 'news', 'Answered you'] in rows(), [flow(), rows()])

    # ---------- large, over the city (M1, 2; O1; X1) ----------
    is_full = lambda: js("() => Chat.isFull()")
    focus = lambda: js("() => document.activeElement.id")
    pick('t:mcp:beds'); js("() => { const t = document.querySelector('#chText-mid'); t.value = 'Typed inside'; t.dispatchEvent(new Event('input')); }")
    pg.click('#chOpen'); pg.wait_for_timeout(200); m = box('.ch-modal')
    ok(f'its corner button opens it large: 80% of the window, at most 1,200 px, the window\'s height less 48 ({m})', is_full() and round(m['w']) == 1152 and round(m['h']) == 952, m)
    ok('on the same conversation, the words typed inside in its box, the focus in it', js("() => Chat._test.view('full').c.key") == 't:mcp:beds' and js("() => [document.activeElement.id, document.activeElement.value]") == ['chText-full', 'Typed inside'], js("() => [document.activeElement.id, document.activeElement.value]"))
    ok('its building named under the leader', js("() => document.querySelector('.ch-pop .ch-who-b').textContent") == 'Garden planner')
    pg.screenshot(path=str(SH / '1411-large.png'))
    asked = file('t3/chat-open.json')
    ok('the watcher is told which conversation is in view, so it follows it closely', until(pg, "() => { const f = window.__sub.get('t3/chat-open.json'); return f && JSON.parse(f.text).threads[0] === 'mcp:beds'; }", 4000), asked)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc closes it, the building still open, the focus back on the button, the words kept', not is_full() and js("() => FullView.isOpen()") and focus() == 'chOpen' and js("() => document.querySelector('#chText-mid').value") == 'Typed inside', focus())
    pg.click('#chOpen'); pg.wait_for_timeout(100); pg.mouse.click(60, 500); pg.wait_for_timeout(100); ok('a click outside closes it', not is_full())
    pg.click('#chOpen'); pg.wait_for_timeout(100); pg.click('#chClose'); pg.wait_for_timeout(100); ok('and its x', not is_full())
    js("() => { const t = document.querySelector('#chText-mid'); t.value = ''; t.dispatchEvent(new Event('input')); document.querySelector('#pv').focus(); }")
    pg.keyboard.press('Shift+Backquote'); pg.wait_for_timeout(150); a1 = is_full(); pg.keyboard.press('Shift+Backquote'); pg.wait_for_timeout(100)
    ok('Shift and the key left of 1 opens it, and closes it from its empty box', a1 and not is_full())
    pg.keyboard.press('Shift+Backquote'); pg.wait_for_timeout(100); pg.keyboard.type('a`b'); v1 = js("() => document.activeElement.value")
    ok(f'with words in the box it types itself ({v1!r})', is_full() and v1 == 'a`b'); pg.keyboard.press('Control+a'); pg.keyboard.press('Delete')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)

    # every place that opened T3 opens it here (O1)
    clear(); js("t => document.querySelector('#pv .t3-open[data-task=\"' + t + '\"]').click()", js(f"() => {task(ICONS)}.id")); pg.wait_for_timeout(150)
    ok('the T3 mark on a task\'s row opens its conversation here, not in T3', is_full() and js("() => Chat._test.view('full').c.key") == 't:mcp:icons' and js('() => window.__opened') == [], js('() => window.__opened'))
    pg.click('#chTask-full'); until(pg, "() => { const s = document.querySelector('#pvSide'); return s && !s.hidden && s.textContent.includes('T3 thread'); }", 3000)
    ok('Open Task there closes it and opens the task', not is_full() and js("() => document.querySelector('#pvSide').textContent.includes('T3 thread')"))
    js("() => document.querySelector('#pvSide .t3-thread').click()"); pg.wait_for_timeout(150)
    ok('a conversation in a task\'s panel opens here too', is_full() and js("() => Chat._test.view('full').c.key") == 't:mcp:icons' and js('() => window.__opened') == [])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(80); pg.keyboard.press('Escape'); pg.wait_for_timeout(80); js("() => FullView.close()"); pg.wait_for_timeout(150)
    js("() => document.querySelector('#newsWork .news-work-face').click()"); pg.wait_for_timeout(150)
    ok('a leader at work, at the head of News, opens it on that conversation', is_full() and js("() => Chat._test.view('full').c.key") == 't:mcp:beds' and js('() => window.__opened') == [])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    pg.keyboard.press('Shift+Backquote'); pg.wait_for_timeout(100)
    ok('on the map the key opens the building he last talked to', is_full() and js("() => Chat._test.view('full').pid") == gp); pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
    js(f"() => MapView.select('{other}', {{ glide: false }})"); pg.wait_for_timeout(100); pg.keyboard.press('Shift+Backquote'); pg.wait_for_timeout(100)
    ok('or the one he picked', is_full() and js("() => Chat._test.view('full').pid") == other); pg.keyboard.press('Escape'); pg.wait_for_timeout(80); js("() => MapView.deselect()")

    # ---------- small, on the map (M3, 16) ----------
    put('inbox/2026-12-29-2.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': ICONS, 'thread': 'mcp:icons', 'summary': 'Thirty plant icons.', 'changes': [{'do': 'done', 'task': ICONS}]}); settle(); settle()
    js(f"() => MapView.select('{gp}', {{ glide: false }})"); until(pg, "() => !!document.querySelector('#bubble .lc')", 3000); until(pg, "() => /16 px/.test(document.querySelector('#bubble').textContent)", 4000)
    card = lambda: js("""() => { const c = document.querySelector('#bubble .lc'), q = s => c.querySelector(s); return { task: (q('.lc-tline .ld-task') || {}).textContent, msg: (q('.ch-small .ch-text') || {}).textContent, says: !!q('.ld-says'), acts: [...c.querySelectorAll('.lc-part button')].map(b => b.textContent),
      box: !!q('#chText-card'), inside: (q('.lc-inside > span:not(.lc-ticon)') || {}).textContent, open: (q('#lcOpen') || {}).textContent, t3: /Check T3|Noted/.test(c.textContent) }; }""")
    c = card()
    ok('the status card is a small view of it: the task, Claude\'s last message, what needs him, the box, how much more is inside, and Open', c['task'] == ICONS and c['msg'].startswith('Thirty icons, drawn at 16 px.') and not c['says'] and c['acts'][:2] == ['Tick it', 'No'] and c['box'] and c['inside'] and c['inside'].endswith(' inside') and c['open'] == 'Open' and not c['t3'], c)
    pg.screenshot(path=str(SH / '1412-card.png'))
    js("() => document.querySelector('#bubble .ch-small .ch-b').click()"); pg.wait_for_timeout(150)
    ok('a click on the message opens the conversation large', is_full() and js("() => Chat._test.view('full').c.key") == 't:mcp:icons'); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('and closed, the card is still there', js("() => Bubble.isOpen()"))
    clear(); pg.click('#chText-card'); pg.keyboard.type('Make them 20 px.'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200); d = sends()
    ok('he can write from the card', len(d) == 1 and d[0]['thread'] == 'mcp:icons' and d[0]['message'] == 'Make them 20 px.' and js("() => { const m = document.querySelector('#bubble .ch-small .ch-row.mine'); return m && m.textContent.startsWith('Make them 20 px.') && !!m.querySelector('.ch-mark.clock'); }"), d)
    js("() => Chat._test.forget()"); js("() => MapView.deselect()"); pg.wait_for_timeout(100)
    js("() => { const f = [...document.querySelectorAll('#newsList .news-face')].find(x => /Rosa/.test(x.textContent)); f.click(); }"); until(pg, "() => !document.querySelector('#ldSay').hidden", 3000); pg.wait_for_timeout(200)
    say = js("""() => { const c = document.querySelector('#ldSay'), q = s => c.querySelector(s); return { line: (q('.ld-says') || {}).textContent, msg: !!q('.ch-small .ch-text'), box: !!q('#chText-say'), wide: !!q('#ldSayWide'), t3: /Check T3|Noted/.test(c.textContent) }; }""")
    ok('the leader\'s bubble too, with its line said over it, the box and a button that opens it large', say['line'] and say['msg'] and say['box'] and say['wide'] and not say['t3'], say)
    pg.click('#chText-say'); pg.keyboard.type('Half a word'); [pg.keyboard.press('ArrowLeft') for _ in range(5)]
    js("() => News.redraw()"); ok('drawn again, what is typed goes on where the caret was', js("() => [document.activeElement.id, document.activeElement.value, document.activeElement.selectionStart]") == ['chText-say', 'Half a word', 6], js("() => [document.activeElement.id, document.activeElement.value, document.activeElement.selectionStart]"))
    pg.click('#ldSayWide'); pg.wait_for_timeout(200); ok('which it does, the bubble gone from under it', is_full() and js("() => document.querySelector('#ldSay').hidden")); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)

    # ---------- T3 closed (M3, 20) ----------
    js(f"() => FullView.open('{gp}')"); until(pg, "() => document.querySelectorAll('#pvLeader .ch-tile').length > 2"); pick('t:mcp:beds'); n = len(flow())
    watch([], running=False); until(pg, "() => !!document.querySelector('#pvLeader .ch-shut')", 3000); clear()
    ok('T3 closed: said over the box, the conversation still to read', len(flow()) >= n - 1 and any(x[0] == 'mine' for x in flow()), flow())
    pg.click('#chOpenApp-mid'); ok('Open T3 opens it', len(js('() => window.__opened')) == 1 and js('() => window.__opened[0]').startswith('t3code://'), js('() => window.__opened'))
    watch(base); until(pg, "() => !document.querySelector('#pvLeader .ch-shut')", 3000)
    # ---------- the links in it (his task "The links in chat are not clickable and doesn't open the browser") ----------
    ctx.route('https://example.com/**', lambda r: r.fulfill(body='here', content_type='text/html'))
    chat('mcp:talk', TALK, talk + [item(4, 'you', 3, 'I read https://example.com/tomatoes, is it right?', 2),
        item(6, 'claude', 2, 'Mostly. [The guide](<https://example.com/guide one>) and [the mock](<D:/My Garden (old)/beds-mock.html>), with [the plan](D:\\Garden\\plan.md:42) beside it. Or `https://example.com/code`.', 2)])
    pick('t:mcp:talk'); until(pg, "() => document.querySelectorAll('#pvLeader .ch-text a.md-a').length === 5", 4000)
    hrefs = lambda: js("() => [...document.querySelectorAll('#pvLeader .ch-text a.md-a')].map(a => [a.textContent, a.getAttribute('href'), a.target])")
    ok('every link in a conversation goes somewhere: his own addresses, and Claude\'s, a path between < and > too', hrefs() == [['https://example.com/tomatoes', 'https://example.com/tomatoes', '_blank'], ['The guide', 'https://example.com/guide one', '_blank'],
       ['the mock', 'file:///D:/My%20Garden%20(old)/beds-mock.html', '_blank'], ['the plan', 'file:///D:/Garden/plan.md', '_blank'], ['https://example.com/code', 'https://example.com/code', '_blank']], hrefs())
    went = []
    for n in (0, 1, 4):
        with ctx.expect_page(timeout=5000) as np: pg.click(f'#pvLeader .ch-text a.md-a >> nth={n}')
        np.value.wait_for_load_state(); went.append(np.value.url); np.value.close()
    ok(f'a click opens it in a tab of the browser ({went})', went == ['https://example.com/tomatoes', 'https://example.com/guide%20one', 'https://example.com/code'], went)
    js("() => { localStorage.setItem('nullovation-city:explorerLinks', '1'); Chat._test.view('mid').blocks.clear(); FullView.render(); }"); pg.wait_for_timeout(200)
    got = js("() => [...document.querySelectorAll('#pvLeader .ch-text a.md-a')].slice(2, 4).map(a => [a.getAttribute('href'), a.title])")
    ok('with the folder links\' setup, a page on this PC is said to open in the browser, any other file in File Explorer', got == [['nullovation-folder:D%3A%5CMy%20Garden%20(old)%5Cbeds-mock.html', SOME],
       ['nullovation-folder:D%3A%5CGarden%5Cplan.md', SOME]], got)
    pg.screenshot(path=str(SH / '1414-links.png')); js("() => localStorage.removeItem('nullovation-city:explorerLinks')")
    js("() => FullView.close()")

    # ---------- a building with nothing going on, and a long About (M3, 18 and 19) ----------
    js(f"() => FullView.open('{other}')"); until(pg, "() => !!document.querySelector('#pvLeader .ch.alone')", 3000)
    q = js("""() => { const c = document.querySelector('#pvLeader .ch'); return { h: c.getBoundingClientRect().height, rows: c.querySelectorAll('.ch-tile').length, says: c.querySelector('.ch-text').textContent, head: c.querySelector('.ch-newhead').textContent, ph: c.querySelector('textarea').placeholder,
      off: c.querySelector('textarea').disabled, why: (c.querySelector('.ch-why-not') || {}).textContent || '', pick: (c.querySelector('#chPick') || {}).textContent || '', t3: /Check T3/.test(c.textContent) }; }""")
    ok(f'nothing going on: short, its leader\'s words and a new talk, said as one ({round(q["h"])} px)', q['h'] < 230 and q['rows'] == 0 and 'to go' in q['says'] and q['ph'].startswith('Ask ') and q['ph'].endswith(' something new') and not q['t3'], q)
    ok(f'with no folder link it says what is missing, and with no leader Pick a leader ({q["why"]})', q['off'] and q['pick'] == 'Pick a leader', q)
    js(f"""() => {{ const p = getProject('{other}'); p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Work\\\\Other', icon: 'folder', shortcut: true }}); changed(p); News.add(p, 'behind', {{ task: p.todos[1].text }}, {{ ref: {{ level: 1, tid: p.todos[1].id }}, key: 'behind:' + p.id }}); FullView.render(); }}"""); pg.wait_for_timeout(200)
    nw = js("() => [document.querySelector('#pvLeader .ch-text').textContent, !!document.querySelector('#pvLeader .ch-row .ch-x'), document.querySelector('#chText-mid').disabled]")
    ok(f'its news is its leader\'s words, with an x; with a folder he can write ({nw})', nw[1:] == [True, False], nw)
    js("() => document.querySelector('#pvLeader .ch-row .ch-x').click()"); pg.wait_for_timeout(150)
    ok('the x takes it away, from News too', 'to go' in js("() => document.querySelector('#pvLeader .ch-text').textContent") and not js(f"() => News.items().some(i => i.pid === '{other}')"))
    ends = """() => { const l = [...document.querySelector('.pv-hero-pic').children].pop().getBoundingClientRect().bottom, a = [...document.querySelector('.pv-about').children].pop().getBoundingClientRect().bottom; return [Math.round(l), Math.round(a), Math.round(document.querySelector('#pvScene').getBoundingClientRect().height)]; }"""
    js(f"() => {{ const p = getProject('{other}'); p.description = 'One line.'; changed(p); FullView.render(); }}"); e0 = js(ends)
    js(f"() => {{ const p = getProject('{other}'); p.description = Array(5).fill('A long About, so the picture has a hole under it unless it grows with it, line after line, until both end together.').join('\\n\\n'); changed(p); FullView.render(); }}"); e1 = js(ends)
    ok(f'the picture keeps its size beside a short About and grows beside a long one until both end together ({e0}, {e1})', e0[2] < 300 and e1[2] > e0[2] + 80 and abs(e1[0] - e1[1]) <= 12, [e0, e1])
    pg.screenshot(path=str(SH / '1413-quiet.png'))

    # ---------- an update from a conversation the city does not know, as one from a chat on claude.ai ----------
    oname, otask = js(f"() => [getProject('{other}').name, getProject('{other}').todos.find(t => !t.done).text]")
    put('inbox/2026-12-29-9.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': oname, 'task': otask, 'summary': 'The loop is planned; one line of the task changes.', 'changes': [
        {'do': 'edit-description', 'task': otask, 'description': 'Decide the loop, then draw it.'}, {'do': 'add-note', 'kind': 'decision', 'task': otask, 'title': 'Important decisions', 'text': '1. Eight frames'}]})
    settle(); settle(); until(pg, "() => document.querySelectorAll('#pvLeader .ch-tile').length === 1", 3000)
    r, f = js(f"() => Chat._test.model('{other}').rows.map(r => [r.name, r.kind, r.state, r.line])"), flow()
    ok('an update whose conversation the city does not know is a row under its task, saying what it asks and when it was sent', r == [[otask, 'you', SOME, 'Sent just now']], r)
    ok('its summary stands as Claude\'s words, then what it added and what it asks, with nothing missing said', [x[:2] for x in f if x[0] != 'day'] == [['claude', 'The loop is planned; one line of the task changes.'], ['added', 'Important decisions'], ['part', 'approval']], f)
    ok('and no box, since the city has no conversation to write into; New talk starts one', js("() => document.querySelector('.ch-mid .ch-box').hidden && !!document.querySelector('#chNew-mid')"))
    js("() => FullView.close()")

    # ---------- a task Claude adds says its milestone ----------
    js(f"""() => {{ const p = getProject('{gp}'), add = (id, text, milestoneId) => p.todos.push({{ id, text, description: '', done: false, doneAt: null, due: '', milestoneId }});
        add('tms1', 'Mulch the beds', 'm_first'); add('tms2', 'Tell the neighbours', 'm_launch'); add('tms3', 'Label the rows', 'm_first'); changed(p);
        News.report(p, {{ thread: 'mcp:talk', summary: 'Added them', undo: {{ todos: ['tms1', 'tms2', 'tms3'], ms: [], notes: [], links: [], rounds: [] }} }}); }}""")
    js(f"() => Chat.openFull(getProject('{gp}'))"); pick('t:mcp:talk', 'full')
    ADDED = """() => { const f = [...document.querySelectorAll('.ch-pop .ch-file')].pop(); return [[...f.querySelector('.lc-atts').children].map(e => e.matches('.lc-att-ms') ? '# ' + e.textContent : e.querySelector('.lc-att-name').textContent), f.querySelector('.ch-meta > span').textContent]; }"""
    m = js(ADDED)
    ok('the tasks Claude added stand under their milestone, each milestone said once', m[0] == ['# First release', 'Mulch the beds', 'Label the rows', '# Launch', 'Tell the neighbours'], m)
    ok('and the line under them does not name the building again', 'Garden planner' not in m[1], m)
    pg.screenshot(path=str(SH / '1414-milestones.png'))
    js(f"() => {{ const p = getProject('{gp}'); p.todos.find(t => t.id === 'tms3').milestoneId = 'm_launch'; changed(p); Chat.refresh(); }}"); pg.wait_for_timeout(200)
    m = js(ADDED)
    ok('a task moved since stands under the milestone it is in now', m[0] == ['# First release', 'Mulch the beds', '# Launch', 'Tell the neighbours', 'Label the rows'], m)
    pg.click('.ch-pop .lc-att-ms[data-ms="m_launch"]'); pg.wait_for_timeout(400)
    side = js("() => [Chat.isFull(), (document.querySelector('.ch-modal #pvMsName') || {}).value]")
    ok(f'a press on the milestone opens it in the side bar of the large view ({side})', side == [True, 'Launch'], side)
    pg.screenshot(path=str(SH / '1415-milestone-beside.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc closes the side bar alone', js("() => Chat.isFull() && !document.querySelector('#pvSide')"))
    js("() => { Chat.closeFull(); FullView.close(); }")

    # ---------- a small window, and a phone ----------
    js(f"() => FullView.open('{gp}')"); until(pg, "() => document.querySelectorAll('#pvLeader .ch-tile').length > 2"); pg.set_viewport_size({'width': 560, 'height': 900}); js("() => Menu.toggleDrawer(false)"); pg.wait_for_timeout(300)
    w = js("() => { const c = document.querySelector('#pvLeader .ch').getBoundingClientRect(), s = document.querySelector('#pvLeader .ch-side').getBoundingClientRect(), f = document.querySelector('#pvLeader .ch-who .ld-face').getBoundingClientRect(); return [c.right <= innerWidth, s.width >= c.width - 4, s.height < 130, document.documentElement.scrollWidth <= innerWidth, Math.round(f.width)]; }")
    ok(f'a narrow window has the leader and the rows across the top, off no edge ({w})', w == [True, True, True, True, 48], w)
    ctx.close()
    ctx, pg = city(390, 844, has_touch=True, is_mobile=True); js = pg.evaluate
    gp2 = js("() => DB.projects.find(p => p.name === 'Garden planner').id"); js(f"() => FullView.open('{gp2}')"); pg.wait_for_timeout(500)
    ph = js("() => [Chat.can(), !!document.querySelector('#pvLeader .ch-text'), !!document.querySelector('#chOpen'), document.querySelector('#pvLeader .ch-box').hidden, document.documentElement.scrollWidth]")
    ok(f'on a phone the leader\'s words alone: no box, no large view ({ph})', ph == [False, True, False, True, 390], ph)
    ctx.close()
    ok('no console errors', not errors, errors[:5])
    b.close()
