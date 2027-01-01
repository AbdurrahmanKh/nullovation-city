"""A note, and a task's name, opened from the leader's large view (his task "Open Notes from the Panel"; Notes from the
Panel, Round 1): a side bar that comes out of the large view and covers nothing (N1), Esc and its x straight back to the
conversation (N2), a task's name the same way (N3). Inside a building a note opens beside the view, as before."""
import datetime, json, pathlib, sys
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until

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
            **{k: 1 for k in ['organizes', 'attacking', 'going', 'letting', 'trying', 'tuning', 'using', 'reviewing', 'several', 'ultracode', 'committing', 'readFirst', 'waving', 'stopping', 'answering', 'chats']}, **o})
        js("() => T3.readWatch()"); pg.wait_for_timeout(120)
    def session(sid, state, tid, task='', since=5, ago=1, **o):
        put(sid + '.json', {'app': 'nullovation-city', 'kind': 'claude-session', 'version': 1, 'session': sid, 'state': state, 'event': 'x', 'cwd': GARDEN, 'project': 'Garden planner', 'task': task, 'ask': task, 'reply': '', 'entry': 't3-code', 'thread': tid,
            'at': now - int(ago * M), 'since': now - int(since * M), 'started': now - 90 * M, **o})
    settle = lambda: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(200))
    COPY = lambda name: js(f"() => taskForClaude(getProject('{gp}'), {task(name)})")
    icons = [item(0, 'sent', 200, 'Draw the icons.'), item(3, 'claude', 190, 'Thirty icons, drawn at 16 px.')]
    chat('mcp:icons', ICONS, icons); session('s-icons', 'done', 'mcp:icons', ICONS, 200, 190)
    watch([thread('mcp:icons', ICONS, ago=190)]); settle()
    put('inbox/2026-12-29-1.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': ICONS, 'thread': 'mcp:icons', 'summary': 'Thirty plant icons.', 'changes': [
        {'do': 'add-note', 'kind': 'decision', 'task': ICONS, 'title': 'Important decisions', 'text': '1. Icons are 16 px'},
        {'do': 'add-tasks', 'tasks': [{'text': 'Draw the winter icons'}]}]})
    settle(); settle()
    TILE, NAME = '.ch-modal .ch-file .pv-tnote', '.ch-modal .ch-file a.ld-task'
    at = lambda: js("""() => { const m = document.querySelector('.ch-modal'), s = document.querySelector('#pvSide'), R = e => e.getBoundingClientRect();
      const t = s && s.querySelector('.pv-top .pv-title'), tr = t && R(t), top = tr && document.elementFromPoint(tr.left + 5, tr.top + tr.height / 2);
      return { large: !!m, side: !!s, inside: !!(m && s && m.contains(s)), beside: !!(m && s) && R(m.querySelector('.ch-col')).right <= R(s).left + 1,
        seen: !!(t && top && (t === top || t.contains(top))), head: s ? s.querySelector('.pv-title').textContent : '', w: m ? Math.round(R(m).width) : 0, chat: m ? Math.round(R(m.querySelector('.ch-col')).width) : 0,
        view: !!document.querySelector('#pv'), focus: (document.activeElement.className || '') + ' ' + (document.activeElement.id || '') }; }""")
    SHOWS = lambda a, head: a['large'] and a['inside'] and a['beside'] and a['seen'] and a['head'] == head
    GONE = lambda a: a['large'] and not a['side'] and a['w'] == 1152
    def large():
        js(f"() => Chat.openFull(getProject('{gp}'))"); until(pg, "() => !!document.querySelector('.ch-modal .ch-file .pv-tnote')", 5000); pg.wait_for_timeout(250)
    def click(sel): pg.click(sel); pg.wait_for_timeout(300)
    def esc(): pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
    large(); ok('the large view alone is as wide as it was', GONE(at()), at())
    click(TILE); a = at()
    ok('a note opens in a side bar of the large view, beside the conversation, covering nothing, with no view opened behind it', SHOWS(a, 'Note') and not a['view'], a)
    ok(f'the view grows to make room for it ({a["w"]}, the conversation {a["chat"]})', a['w'] > 1152 and a['chat'] >= 900, a)
    pg.screenshot(path=str(SH / '1760-note.png'))
    esc(); a = at()
    ok('Esc closes it straight back to the conversation, not to its task, the focus back on the note', GONE(a) and 'pv-tnote' in a['focus'] and not a['view'], a)
    click(TILE); click('#pvSide .pv-top .icon-btn'); ok('and so does its x', GONE(at()), at())
    click(TILE); click('#pvNoteBackTask'); a = at()
    ok('Back to the task shows the task there', SHOWS(a, 'Task'), a)
    esc(); ok('and Esc goes back to the conversation', GONE(at()), at())
    click(NAME); a = at()
    ok('a task\'s name in what Claude added opens the same way', SHOWS(a, 'Task') and not a['view'], a)
    pg.screenshot(path=str(SH / '1761-task.png'))
    click('#pvTaskAddNote'); ok('a note added from there is written beside the conversation too', SHOWS(at(), 'Note'), at())
    esc(); ok('and Esc goes back to its task, where it was opened', SHOWS(at(), 'Task'), at())
    click('#pvSide .pv-full-btn'); full = js("() => { const d = document.querySelector('.desc-full'); if (!d) return false; const r = d.getBoundingClientRect(); return d.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)); }")
    ok('Full view opens over the large view', full, full)
    esc(); ok('Esc closes it alone', SHOWS(at(), 'Task') and js("() => !document.querySelector('.desc-full')"), at())
    pg.focus('#chText-full'); esc(); ok('Esc from the message box closes the side bar first', GONE(at()), at())
    esc(); ok('and the next one the large view', not at()['large'], at())
    # closed whole, what was written is kept
    large(); click(TILE); js("() => { const t = document.querySelector('#pvNoteTitle'); t.value = 'Sizes'; t.dispatchEvent(new Event('input')); }")
    click('#chClose'); a = at()
    title = js(f"() => getProject('{gp}').todos.find(t => t.text === {json.dumps(ICONS)}).notes[0].title")
    ok('the large view\'s x closes both, the words kept', not a['large'] and not a['side'] and title == 'Sizes', [a, title])
    # inside a building, as before
    js(f"() => FullView.open('{gp}')"); until(pg, "() => !!document.querySelector('#pvLeader .ch-file .pv-tnote')", 5000)
    click('#pvLeader .ch-file .pv-tnote')
    ok('inside a building a note opens beside the view, as before', js("() => { const s = document.querySelector('#pvSide'); return !!s && s.parentElement.id === 'mapWrap'; }"))
    esc(); ok('Esc there goes back to its task', js("() => document.querySelector('#pvSide .pv-title').textContent") == 'Task')
    large(); click(TILE); a = at()
    ok('the large view over a building: the same side bar, in it', SHOWS(a, 'Note'), a)
    esc(); a = at(); ok('and back to the conversation, the building still open behind', GONE(a) and a['view'], a)
    pg.set_viewport_size({'width': 800, 'height': 900}); pg.wait_for_timeout(300); click(TILE); a = at()
    r = js("() => { const s = document.querySelector('#pvSide').getBoundingClientRect(); return [s.left >= 0, s.right <= innerWidth]; }")
    ok(f'a narrow window has it over the conversation, off no edge ({r})', a['inside'] and a['seen'] and r == [True, True], [a, r])
    ok('no console errors', not errors, errors[:5])
    ctx.close()
    b.close()
