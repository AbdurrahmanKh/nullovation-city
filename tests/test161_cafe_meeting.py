"""A meeting at the Nullovation Cafe (his task "The Cafe: Start a meeting"; Meetings at the Cafe, Round 1): called from the
cafe's card, its wheel or a task's panel, with its topic, its leaders and its model; sent to T3 by the city's own link;
written by Claude and taken from the inbox; heard whole at the cafe before any break, with a strip to pause it; and what
came of it, each next step turned into a task; and the archived tasks Claude reads before one (his task "Show a meeting
your archived tasks too"). With a Claude folder held in memory and the watcher's file written by
hand. Then the skill's checker on a cafe-meeting file."""
import copy, json, os, pathlib, re, subprocess, sys
from playwright.sync_api import sync_playwright
from testkit import FILE, TESTS, SHOTS, SKILLS, TEST_CITY, SAMPLE, until, open_settings, close_settings, ready, work_dir

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))
FAKE = re.search(r'FAKE = """(.*?)"""', (TESTS / 'test113_analyze.py').read_text(encoding='utf-8'), re.S).group(1)
CAFE_DIR = 'C:\\Claude\\cafe'
LINES = [['Hana Harrow', 'Seeds like a line. A grid is many lines that get along.'], ['Gus Grimsby', 'Easier to sweep.'], ['Quill', 'Wide paths, or narrow ones?'], ['Gus Grimsby', 'Wide. I have a barrow.'], ['Hana Harrow', 'Then one bed first, and we look at it.']]
MEET = {'app': 'nullovation-city', 'kind': 'cafe-meeting', 'version': 1, 'id': '', 'topic': 'From Claude', 'project': SAMPLE, 'lines': [{'by': a, 'text': t} for a, t in LINES],
        'agree': ['The beds sit on a grid.'], 'not': ['How wide the paths are.'], 'next': [{'text': 'Try the grid on one bed', 'description': 'One bed first, so a mistake costs one bed.', 'milestone': 'Cafe walk'}, {'text': 'Measure the barrow', 'description': 'The paths have to let it by.', 'milestone': ''}]}
HAD = 'Draw every bed from above'
PAST = 'Count the worms under each bed'      # finished weeks ago, in the archive

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t161')) { sessionStorage.setItem('nc-t161', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); localStorage.setItem('nullovation-city:sound', JSON.stringify({ mode: 'off' })); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e && !e.hidden && e.offsetParent ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    has = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return !!e && !e.hidden; }}")
    toast = lambda: ev("() => document.querySelector('#toast').textContent.replace(/\\s+/g, ' ').trim()")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    state = lambda: ev("() => Cafe.state()")
    bub = lambda: [x['kind'] for x in ev("() => MapView._bubblesOf('cafe')")]
    now_ = lambda: ev("() => Meeting._test.now()")
    P = f"DB.projects.find(p => p.name === '{SAMPLE}')"
    ev(f"""() => {{ const p = {P}; const l = sanitizeLeaders([{{ id: 'ld_hana', name: 'Hana Harrow', role: 'Head Grower', color: '#74C997' }}])[0]; DB.leaders.push(l); p.leader = l.id;
      for (let k = 0; k < 6; k++) DB.leaders.push(sanitizeLeaders([{{ id: 'ld_x' + k, name: 'Extra ' + k }}])[0]);
      const t = p.todos.find(t => !t.done); t.description = 'Beds of 4 by 6.'; p.milestones.push({{ id: 'ms_walk', name: 'Cafe walk', collapsed: false }}); p.todos.push(Object.assign(todo('{HAD}', 'ms_walk'), {{ done: true, doneAt: 5 }}));
      const old = (text, at, x) => p.todos.push(Object.assign(todo(text, 'ms_walk'), {{ done: true, doneAt: at, archived: true, archivedAt: at }}, x));
      old('Water the beds', Date.UTC(2026, 10, 2, 12)); old('{PAST}', Date.UTC(2026, 10, 3, 12), {{ description: 'Worms  tell how good the soil is.\\n\\n![picture](pictures/p-abcdef12.png) ' + 'More on worms. '.repeat(40) }}); old('Water the beds', Date.UTC(2026, 10, 9, 12));
      DB.city.cafe = readCafe({{ plot: freePlots()[0] }}); persistNow(); MapView.invalidate(); }}""")

    # ---------- read back with care ----------
    t = ev("""() => readTalks([{ id: 'm1', at: 1, heard: 'x', meeting: { topic: '  A   topic ', who: ['a', 'a', 7, 'b'], came: { agree: ['one', '', 4], next: [{ text: 'do it', task: 't9', project: 'p1' }, 'no', { text: 'more', description: ' why ', milestone: ' The  end ' }, { text: 'odd', description: 7, milestone: {} }] } }, exchanges: [{ lines: Array.from({ length: 30 }, (_, k) => ({ by: 'a', text: 'l' + k })) }, { lines: [{ by: 'a', text: 'second' }] }] },
      { id: 'm2', at: 2, meeting: { topic: '' }, exchanges: [{ lines: [{ by: 'a', text: 'x' }] }] }])""")
    ok('a meeting is read back with care: 20 lines in one exchange, its leaders once each, what came of it, not heard yet', len(t[0]['exchanges']) == 1 and len(t[0]['exchanges'][0]['lines']) == 20 and t[0]['meeting']['topic'] == 'A topic' and t[0]['meeting']['who'] == ['a', 'b'] and t[0]['heard'] is False
       and t[0]['meeting']['came'] == {'agree': ['one'], 'not': [], 'next': [{'text': 'do it', 'project': 'p1', 'task': 't9'}, {'text': 'more', 'description': 'why', 'milestone': 'The end'}, {'text': 'odd'}]}, t[0])
    ok('one with no topic is a plain talk', 'meeting' not in t[1], t[1])

    # ---------- the Claude folder, and a watcher ----------
    def watch(threads=(), **kw):
        ev("d => { window.__subput('t3/watch.json', d); return T3.readWatch(); }", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.18', 'threads': list(threads), 'attacking': 1, 'organizes': 1, 'setup': 99, 'cafe': 1, 'cafeState': {'folder': CAFE_DIR, 'state': 'idle'}, **kw}); pg.wait_for_timeout(250)
    ev("() => { Cafe._test.times(400, 6e5, 7e5, 0.3); }")
    ev("() => MapView.select('cafe')"); pg.wait_for_timeout(500)
    ok('the cafe\'s card has Meeting beside Break', has('#cafeMeet') and ev("() => [...document.querySelectorAll('.b-cafe-acts button')].map(b => b.id)") == ['cafeBreak', 'cafeMeet', 'cafeTalks'])
    pg.click('#cafeMeet'); pg.wait_for_timeout(300); pg.fill('#mtTopic', 'x'); pg.click('#mtStart'); pg.wait_for_timeout(300)
    ok('with no Claude folder nothing is sent: it says so, and the form keeps what was typed', bool(toast()) and has('#mtForm') and now_() is None and ev("() => document.querySelector('#mtTopic').value") == 'x', toast())
    pg.keyboard.press('Escape'); quiet()
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg); watch()

    # ---------- the tasks he finished a while ago, in a file of their own ----------
    filed = lambda n: (files('^city/' + n + '[.]json$') or [None])[0]
    ok('with the cafe built, the archive is written beside the summary', until(pg, lambda: filed('archive'), 4000), filed('archive'))
    arch = filed('archive'); mine = [x for x in arch['projects'] if x['name'] == SAMPLE][0]['milestones']; rows = [t for m in mine if m['name'] == 'Cafe walk' for t in m['done']]
    ok('it has what was archived under its milestone, the newest first, the copies of a repeat once, and no task still in the lists', [(t['task'], t['ticked']) for t in rows] == [('Water the beds', '2026-11-09'), (PAST, '2026-11-03')] and HAD not in json.dumps(arch), mine)
    ok('each with the start of what it was about, and no picture', rows[1]['description'].startswith('Worms tell how good the soil is. More') and len(rows[1]['description']) <= 200 and 'description' not in rows[0], rows)
    ok('the summary still leaves the archive out, and a building with nothing archived is not in it', PAST not in json.dumps(filed('summary')) and all(x['milestones'] for x in arch['projects']) and len(arch['projects']) < len(filed('summary')['projects']), [x['name'] for x in arch['projects']])

    # ---------- calling it ----------
    ev("() => { MapView.deselect(); const a = MapView.anchors('cafe'); Wheel.open(getBuilding('cafe'), a.topX, a.baseY); }"); pg.wait_for_timeout(300)
    ok('its wheel has it too', has('[data-act="Meeting"]')); pg.click('[data-act="Meeting"]'); pg.wait_for_timeout(300)
    ok('the form opens on its topic', has('#mtForm') and ev("() => document.activeElement.id") == 'mtTopic')
    pg.fill('#mtTopic', '   '); ok('with no topic it cannot start', ev("() => document.querySelector('#mtStart').disabled"))
    pg.fill('#mtTopic', 'Is a grid worth it?')
    ok('every leader is there, none picked', ev("() => document.querySelectorAll('.mt-who .ld-tile').length === DB.leaders.length && !document.querySelector('.mt-who .on')"))
    ids = ev("() => DB.leaders.map(l => l.id)")
    for i in ids[:6]: pg.click(f'.mt-who [data-id="{i}"]')
    ok('six at most: the rest cannot be picked, and the focus stays on the last one', ev("() => document.querySelectorAll('.mt-who .on').length === 6 && [...document.querySelectorAll('.mt-who .ld-tile:not(.on)')].every(b => b.disabled)") and ev("() => document.activeElement.dataset.id") == ids[5])
    for i in ids[:6]: pg.click(f'.mt-who [data-id="{i}"]')
    for i in ('ld_hana', 'gus', 'quill'): pg.click(f'.mt-who [data-id="{i}"]')
    ok('its model starts as the cafe\'s own, and Low is not offered', 'Sonnet' in text('#mtAgent'), text('#mtAgent'))
    pg.click('#mtAgent'); ok('the list has T3\'s models, without Low', ev("() => ({ low: !!document.querySelector('.mt-agent [data-effort=low]'), n: document.querySelectorAll('.mt-agent [data-agent]').length })") == {'low': False, 'n': ev("() => T3.AGENTS.filter(a => a.model).length")})
    opus = ev("() => T3.AGENTS.find(a => /opus/i.test(a.model)).model"); pg.click(f'.mt-agent [data-agent="{opus}"]'); pg.click('.mt-agent [data-effort=high]'); pg.wait_for_timeout(200)
    ok('a model and an effort picked, the list closes', 'Opus' in text('#mtAgent') and not has('.mt-agent .oc-agents'), text('#mtAgent'))
    pg.screenshot(path=str(SHOTS / '1610-form.png'))
    ev("() => { window.__opened.length = 0; }"); pg.click('#mtStart'); until(pg, lambda: len(files(r'^t3/send-')) == 1, 4000)
    sent = files(r'^t3/send-')[0]; m = now_()
    ok('Start sends one conversation, in the cafe\'s own folder, on the model picked, by a link of the city\'s', sent['folder'] == CAFE_DIR and sent['model'] == opus and sent['effort'] == 'high' and ev("() => window.__opened") == ['nullovation-t3:send/' + sent['id']] and not has('#mtForm'), sent)
    msg = sent['message']
    ok('Claude is told its id, the topic and who comes, and where the city\'s files and the inbox are', msg.startswith('# Cafe meeting') and m['id'] in msg and 'Is a grid worth it?' in msg and all(n in msg for n in ('Hana Harrow', 'Gus Grimsby', 'Quill')) and 'Proxima' not in msg and all(('C:\\Claude\\' + x) in msg for x in ('city\\cafe.json', 'city\\summary.json', 'city\\archive.json', 'inbox')), msg)
    ok('while it writes, the mug is over the cafe', 'brew' in bub(), bub())
    ev("() => MapView.select('cafe')"); pg.wait_for_timeout(400); ok('and its card says on what', 'Is a grid worth it?' in text('#cafeState'), text('#cafeState'))
    quiet(); ev("() => Meeting.form()"); ok('a second one waits for it', not has('#mtForm') and bool(toast()))
    ok('its session is the cafe\'s own, no building\'s', ev("() => Cafe.owns({ ask: '# Cafe meeting', cwd: 'C:\\\\x' })"))

    def answer(o): ev("([id, o]) => { window.__sub.delete('t3/send-' + id + '.json'); window.__subput('t3/' + id + '.done.json', { app: 'nullovation-city', kind: 't3-sent', id, ...o }); }", [files(r'^t3/send-')[0]['id'], o])
    answer({'ok': True, 'thread': 'th-1', 'env': 'env-1', 'effort': 'high'}); until(pg, lambda: (now_() or {}).get('thread') == 'th-1', 6000)
    ok('its conversation is kept once T3 has it', now_()['thread'] == 'th-1', now_())
    th = {'id': 'th-1', 'env': 'env-1', 'title': 'Cafe meeting', 'status': 'running', 'folder': CAFE_DIR, 'model': opus, 'updated': 1, 'asks': []}
    watch([th]); ok('at work, it is waited for', now_() is not None and 'over' not in now_())

    # ---------- a break waits for it ----------
    ev("""() => { DB.city.cafeTalks = readTalks([{ id: 'talk1', at: 5, exchanges: [{ lines: [{ by: 'gus', text: 'A break of theirs.' }, { by: 'quill', text: 'Is it?' }] }] }]); persistNow(); MapView.deselect(); const a = MapView.camState(); MapView.setCam({ x: a.x, y: a.y, z: 1 }); Cafe.tick(); }""")
    until(pg, lambda: state()['phase'] == 'gather', 5000)
    ok('a break gathers meanwhile', state()['phase'] == 'gather' and state()['meeting'] is None and 'cafe' in bub(), state())
    ev("([d]) => { window.__subput('inbox/2026-12-31-2300-meeting.json', d); }", [{**MEET, 'id': now_()['id'], 'next': MEET['next'] + [{'text': HAD.upper() + '.', 'description': 'x', 'milestone': ''}, 'A title alone', {'text': 'Patch the bed', 'description': 'It leaks here: ![picture](<C:\\Claude\\pictures\\p-abcdef12.png>)'}]}]); quiet(); ev("() => ClaudeWork.pollNow()")
    until(pg, lambda: state()['meeting'], 5000)
    ok('the meeting arrives: its bubble takes the break\'s place, and the mug goes', state()['phase'] == 'gather' and bool(state()['meeting']) and bub() == ['meeting'], [state(), bub()])
    ok('its file is put away, its conversation asked to settle, and it says so', len(files(r'^inbox/done/')) == 1 and until(pg, lambda: any('th-1' in (x.get('settle') or []) for x in files(r'^t3/organize-')), 4000) and 'Hana' in toast(), toast())
    ok('the topic is the one he wrote, its building the one Claude named', ev("() => { const m = DB.city.cafeTalks.find(t => t.meeting).meeting; return [m.topic, getProject(m.project).name, m.who.length]; }") == ['Is a grid worth it?', SAMPLE, 3])
    ok('a next step the project has as a task is left out, and a title alone is still taken', ev("() => DB.city.cafeTalks.find(t => t.meeting).meeting.came.next.map(x => x.text)") == [x['text'] for x in MEET['next']] + ['A title alone', 'Patch the bed'])
    ok('a picture in a description comes back by its short name', ev("() => DB.city.cafeTalks.find(t => t.meeting).meeting.came.next[3].description") == 'It leaks here: ![picture](pictures/p-abcdef12.png)')
    ev("() => { DB.city.cafeTalks.find(t => t.meeting).meeting.came.next.length = 2; Cafe.openPanel(); }"); pg.wait_for_timeout(300)
    ok('not heard yet, Conversations keeps its lines back, with a way to read it', ev("() => document.querySelectorAll('.cafe-talk .mt-came').length") == 0 and has('.mt-wait .linkish'))
    ok('it is a page of Conversations, named a meeting in the list of days', ev("() => document.querySelector('#cafePick').selectedOptions[0].textContent").endswith('meeting') and ev("() => document.querySelectorAll('#cafePanel .cafe-talk').length") == 1); pg.keyboard.press('Escape')

    # ---------- heard, with its strip ----------
    ev("() => { Locals._test.speed(6); Cafe._test.times(400, 6e5, 7e5, 0.6); Cafe.coffee(); }")
    until(pg, lambda: state()['phase'] == 'play', 20000)
    ok('Coffee plays it, its strip at the map\'s foot', state()['phase'] == 'play' and has('#mtStrip') and until(pg, lambda: (text('.mt-n') or '').startswith('1 '), 4000) and text('.mt-n').endswith(' 5'), text('.mt-n'))
    saying = lambda: ev("() => Locals._test.saying()")
    pg.click('#mtPause'); k = text('.mt-n'); who = saying(); pg.wait_for_timeout(4200)
    ok('Pause holds it on its line, the focus staying on it', text('.mt-n') == k and saying() == who and ev("() => document.activeElement.id") == 'mtPause', [k, text('.mt-n')])
    pg.click('#mtNext'); pg.wait_for_timeout(100)
    ok('the next line is said at once, by its leader', text('.mt-n').startswith(str(int(k.split()[0]) + 1)) and saying()['id'] == {'Hana Harrow': 'ld_hana', 'Gus Grimsby': 'gus', 'Quill': 'quill'}[LINES[int(k.split()[0])][0]], [text('.mt-n'), saying()])
    pg.screenshot(path=str(SHOTS / '1611-talking.png'))
    pg.click('#mtPause'); at = text('.mt-n'); pg.click('#mtBack'); pg.wait_for_timeout(100); ok('and the one before, again', int(text('.mt-n').split()[0]) == int(at.split()[0]) - 1, [at, text('.mt-n')])
    pg.click('#mtPause'); ev("() => { const a = MapView.camState(); MapView.setCam({ x: a.x, y: a.y, z: 1 }); }"); at = text('.mt-n'); pg.click('#mtPause'); pg.wait_for_timeout(1500)
    ok('gone elsewhere, it waits', text('.mt-n') == at and state()['phase'] == 'play', [at, text('.mt-n')])
    ev("() => MapView.zoomOn('cafe', 4)"); ok('and goes on once you are back', until(pg, lambda: text('.mt-n') != at, 6000))
    pg.click('#mtX'); until(pg, lambda: has('#mtCame'), 6000)
    ok('the x ends it: heard, the strip saying it is over', has('#mtCame') and ev("() => DB.city.cafeTalks.find(t => t.meeting).heard") is True and state()['phase'] == 'idle' and 'meeting' not in bub(), state())
    ok('the break it held back is still to come', state()['heard'] == 0 and ev("() => { Cafe._test.wait(0); return true; }") and until(pg, lambda: state()['phase'] in ('gather', 'play') and not state()['meeting'], 6000), state())

    # ---------- what came of it ----------
    pg.click('#mtCame'); pg.wait_for_timeout(400)
    got = ev("() => [...document.querySelectorAll('.mt-came li > span, .mt-next > span')].map(e => e.textContent)")
    ok('What came of it: what they agree on, what they do not, and what they would do next, over their lines', got == MEET['agree'] + MEET['not'] + [x['text'] for x in MEET['next']] and ev("() => document.querySelectorAll('.mt-read .cafe-line').length") == 5 and not has('#mtStrip'), got)
    pg.screenshot(path=str(SHOTS / '1612-came.png'))
    home = ev(f"() => {{ const p = {P}, m = p.milestones.find(m => m.id === defaultMilestone(p)); return m.name; }}")
    ok('the next steps stand under their building, then each under its milestone: the one Claude named, else the one at work', ev("() => [...document.querySelectorAll('.mt-came .lc-att-ms')].map(b => b.textContent)") == [SAMPLE, 'Cafe walk', home] and ev("() => [...document.querySelectorAll('.mt-next p')].map(e => e.textContent)") == [x['description'] for x in MEET['next']], ev("() => [...document.querySelectorAll('.mt-came .lc-att-ms')].map(b => b.textContent)"))
    n = ev(f"() => {P}.todos.length"); quiet(); pg.click('.mt-task >> nth=1'); pg.wait_for_timeout(300)
    ok('the second one made, the focus stays on its row', ev("() => [...document.querySelectorAll('.mt-task')].indexOf(document.activeElement)") == 1)
    pg.evaluate("() => [...document.querySelectorAll('#toast .toast-act')].pop().click()"); pg.wait_for_timeout(300); quiet()
    pg.click('.mt-task >> nth=0'); pg.wait_for_timeout(300)
    ok('Make it a task adds it to its building', ev(f"() => {P}.todos.length") == n + 1 and ev(f"() => {P}.todos.some(t => t.text === 'Try the grid on one bed')") and 'Try the grid' in toast(), toast())
    ok('with its description, in the milestone it stood under', ev(f"() => {{ const t = {P}.todos.find(t => t.text === 'Try the grid on one bed'); return [t.description, t.milestoneId]; }}") == [MEET['next'][0]['description'], 'ms_walk'])
    ok('its row then opens it, the focus kept', ev("() => DB.city.cafeTalks.find(t => t.meeting).meeting.came.next[0].task") == ev(f"() => {P}.todos.find(t => t.text === 'Try the grid on one bed').id") and ev("() => document.activeElement.classList.contains('mt-task')"))
    pg.evaluate("() => [...document.querySelectorAll('#toast .toast-act')].pop().click()"); pg.wait_for_timeout(300)
    ok('Undo takes it back', ev(f"() => {P}.todos.length") == n and 'task' not in ev("() => DB.city.cafeTalks.find(t => t.meeting).meeting.came.next[0]"))
    ev("() => { DB.city.cafeTalks.find(t => t.meeting).meeting.project = ''; }"); pg.click('.mt-task >> nth=1'); pg.wait_for_timeout(400)
    ok('about no building, it goes on the line over the map, to say whose it is', ev("() => QuickAdd.isOpen ? QuickAdd.isOpen() : !!document.querySelector('.qa, #quickAdd')") and 'Measure the barrow' in ev("() => [...document.querySelectorAll('#mapWrap input')].map(i => i.value).join('|')"))
    pg.click('#quickAddIn'); pg.keyboard.press('End'); pg.keyboard.type(' /' + SAMPLE.split()[0]); pg.wait_for_timeout(200); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    if has('#quickAddIn'): pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    ok('and keeps its description there', ev("() => DB.projects.flatMap(p => p.todos).filter(t => t.text === 'Measure the barrow').map(t => t.description)") == [MEET['next'][1]['description']])
    ev("() => { const t = DB.city.cafeTalks.find(t => t.meeting); t.meeting.project = " + P + ".id; Meeting.open(t.id); }"); pg.wait_for_timeout(300)
    pg.click('.mt-came .lc-att-ms >> nth=1'); pg.wait_for_timeout(500)
    ok('a press on a milestone opens it in its building', ev("() => FullView.isOpen()") and not has('.mt-came') and ev("() => [...document.querySelectorAll('input, textarea')].some(i => i.value === 'Cafe walk')"))
    ev("() => FullView.close()")
    ev("() => { persistNow(); }"); pg.wait_for_timeout(400); pg.reload(); ready(pg, 1500)
    ok('after a reload it is there, heard, with what came of it', ev("() => { const t = DB.city.cafeTalks.find(t => t.meeting); return t && t.heard && t.meeting.came.next.length; }") == 2)
    ev("() => { Cafe._test.times(400, 6e5, 7e5, 0.3); }")
    open_settings(pg, 'links')
    if pg.locator('#btnClaudeConnect').count(): pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500)
    close_settings(pg); watch()

    # ---------- from a task ----------
    tid = ev(f"() => {P}.todos.find(t => !t.done).id"); ev(f"id => FullView.openTask({P}.id, id)", tid); pg.wait_for_timeout(500)
    ok('a task\'s panel has it', has('#pvTaskMeet')); pg.click('#pvTaskMeet'); pg.wait_for_timeout(300)
    title = ev(f"id => {P}.todos.find(t => t.id === id).text", tid)
    ok('the task is the topic, its building\'s leader picked, the model the one used last', ev("() => document.querySelector('#mtTopic').value") == title and ev("() => [...document.querySelectorAll('.mt-who .on')].map(b => b.dataset.id)") == ['ld_hana'] and 'Opus' in text('#mtAgent'))
    pg.click('.mt-who [data-id="ld_hana"]'); pg.click('#mtStart'); until(pg, lambda: len(files(r'^t3/send-')) == 1, 4000); msg = files(r'^t3/send-')[0]['message']
    ok('Claude gets the task with its description, and picks who comes when nobody was', title in msg and SAMPLE in msg and 'Beds of 4 by 6.' in msg and 'Hana Harrow' not in msg, msg)
    quiet(); answer({'ok': False, 'error': 'T3 Code is not running.'}); until(pg, lambda: now_() is None, 6000); pg.wait_for_timeout(200)
    ok('one T3 did not take is said, and the mug goes', now_() is None and 'T3 Code is not running' in toast() and 'brew' not in bub(), toast())
    ev("() => FullView.close()"); pg.click('#toast .toast-act'); pg.wait_for_timeout(300)
    ok('Call it again has it all as it was', has('#mtForm') and ev("() => document.querySelector('#mtTopic').value") == title)
    pg.click('#mtStart'); until(pg, lambda: len(files(r'^t3/send-')) == 1, 4000); answer({'ok': True, 'thread': 'th-2', 'env': 'env-1', 'effort': 'high'}); until(pg, lambda: (now_() or {}).get('thread') == 'th-2', 6000)
    ev("() => Meeting._test.quiet(300)"); quiet(); watch([{**th, 'id': 'th-2', 'status': 'idle', 'updated': 2}]); pg.wait_for_timeout(500); still = now_() is not None; watch([{**th, 'id': 'th-2', 'status': 'idle', 'updated': 2}])
    ok('one that ended with nothing sent is said, a moment after', still and now_() is None and bool(toast()), [still, now_(), toast()])
    quiet(); ev("([d]) => { window.__subput('inbox/2026-12-31-2310-meeting.json', d); }", [{**MEET, 'lines': [{'by': 'Nobody', 'text': 'x'}]}]); ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(300)
    ok('one by nobody of the city is put aside', len(files(r'^inbox/rejected/')) == 1 and bool(toast()), toast())

    # ---------- no leaders on the map, and a narrow window ----------
    ev("([d]) => { window.__subput('inbox/2026-12-31-2320-meeting.json', d); }", [MEET]); ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(300)
    ev("() => ArtStyle.setStyle('old')"); pg.wait_for_timeout(500); ev("() => Cafe.coffee()"); pg.wait_for_timeout(400)
    ok('with no leaders on the map Coffee opens it to read, and it is heard', has('.mt-read .mt-came') and ev("() => DB.city.cafeTalks.filter(t => t.meeting).every(t => t.heard)"))
    pg.keyboard.press('Escape'); ev("() => ArtStyle.setStyle('new')")
    pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(300); ev("() => Meeting.form()"); pg.wait_for_timeout(300)
    ok('on a narrow window the form is inside the screen', ev("() => { const r = document.querySelector('.mt-pop').getBoundingClientRect(), f = document.querySelector('#mtForm'); return r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight && f.scrollWidth <= f.clientWidth; }"))
    pg.screenshot(path=str(SHOTS / '1613-narrow.png'))
    # a next step's button beside its words on a wide screen, under them on a phone
    AT = "() => [...document.querySelectorAll('.mt-came li')].filter(l => l.querySelector('.mt-task')).map(l => { const r = e => e.getBoundingClientRect(), w = r(l.querySelector('.mt-next')), b = r(l.querySelector('.mt-task')), i = r(l); return { under: b.top >= w.bottom, beside: b.left >= w.right, words: Math.round(w.width / (i.width - 12) * 100), tall: Math.round(b.height), inside: b.right <= i.right + 1 }; })"
    steps = [{'text': 'Try the grid on one bed before all the rest of them', 'description': 'One bed first, so a mistake costs one bed. Draw it at 4 by 6.'}, {'text': 'Measure the barrow, its handles and its wheel', 'description': 'The paths have to let it by, with room on each side.'}]
    OPEN = "([next, name]) => { const p = DB.projects.find(p => p.name === name); DB.city.cafeTalks = readTalks([{ id: 'mp', at: 5, heard: true, meeting: { topic: 'x', who: ['gus'], project: p.id, came: { agree: [], not: [], next } }, exchanges: [{ lines: [{ by: 'gus', text: 'x' }] }] }]); Panel.close(); Meeting.open('mp'); }"
    pg.set_viewport_size({'width': 1440, 'height': 900}); ev(OPEN, [steps, SAMPLE]); pg.wait_for_timeout(300); got = ev(AT)
    ok('on a wide screen a next step has its button beside its words', len(got) == 2 and all(x['beside'] and not x['under'] for x in got), got)
    ph = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); ph.add_init_script(TEST_CITY); pp = ph.new_page()
    pp.on('pageerror', lambda e: errors.append(str(e))); pp.goto(FILE); ready(pp); pp.evaluate(OPEN, [steps, SAMPLE]); pp.wait_for_timeout(300); got = pp.evaluate(AT)
    ok('on a phone it is under them, a finger\'s size, and the words have the whole width', len(got) == 2 and all(x['under'] and x['words'] >= 95 and x['tall'] >= 30 and x['inside'] for x in got), got)
    pp.screenshot(path=str(SHOTS / '1614-phone.png')); pp.tap('.mt-task >> nth=0'); pp.wait_for_timeout(300); got = pp.evaluate(AT)
    ok('and stays there once it is a task, to open it', pp.evaluate("() => !!DB.city.cafeTalks[0].meeting.came.next[0].task") and got[0]['under'] and got[0]['tall'] >= 30, got); ph.close()
    errs = [e for e in errors if 'favicon' not in e]
    print('no console errors' if not errs else 'CONSOLE ERRORS: ' + ' | '.join(errs[:6]))
    b.close()

# ---------- the skill's checker ----------
d = pathlib.Path(work_dir('nc-meet-')); home = d / 'home'; city = d / 'Claude'
(home / '.claude').mkdir(parents=True); (city / 'inbox').mkdir(parents=True); (city / 'city').mkdir()
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(city), 'summary': str(city / 'city' / 'summary.json'), 'inbox': str(city / 'inbox')}), encoding='utf-8')
(city / 'city' / 'summary.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'city-summary', 'version': 1, 'leaders': [{'name': n} for n in ('Hana Harrow', 'Gus Grimsby', 'Quill')], 'projects': [{'name': SAMPLE, 'milestones': [{'name': 'Cafe walk', 'open': [{'task': 'The pick model is all over the place'}], 'done': [HAD]}]}]}), encoding='utf-8')
env = {**os.environ, 'HOME': str(home), 'USERPROFILE': str(home), 'PYTHONUTF8': '1'}
def check(x, *a):
    f = d / 'm.json'; f.write_text(json.dumps(x), encoding='utf-8')
    r = subprocess.run([sys.executable, str(SKILLS / 'nullovation-city' / 'scripts' / 'check_plan.py'), *a, str(f)], capture_output=True, text=True, env=env, encoding='utf-8'); return r.returncode, r.stdout
good = {**MEET, 'id': 'mt1'}
ok('the checker takes a meeting', check(good)[0] == 0, check(good))
bad = {'no id': {'id': ''}, 'a stranger': {'lines': good['lines'] + [{'by': 'Mayor Nobody', 'text': 'x'}]}, '21 lines': {'lines': good['lines'] * 5}, 'one line': {'lines': good['lines'][:1]}, 'no next': {'next': None}, 'five of one': {'agree': ['a'] * 5}, 'a next of a title alone': {'next': ['Measure the barrow']}, 'one with no description': {'next': [{'text': 'Measure the barrow'}]}, 'a milestone nobody has': {'next': [{**MEET['next'][0], 'milestone': 'Elsewhere'}]},
       'a task it has, in other words': {'next': [{'text': 'Give picking a model one mark all over the city', 'description': 'x'}]}, 'one it has done': {'next': [{'text': HAD, 'description': 'x'}]}, 'a long line': {'lines': good['lines'] + [{'by': 'Quill', 'text': 'x' * 281}]}, 'a dash': {'topic': 'a \u2014 b'}}
ok('and refuses ' + ', '.join(bad), all(check({**good, **v})[0] == 1 for v in bad.values()), {k: check({**good, **v}) for k, v in bad.items() if check({**good, **v})[0] != 1})
ok('--send puts it in the inbox', check(good, '--send')[0] == 0 and len(list((city / 'inbox').glob('*.json'))) == 1)
again = {**good, 'next': [{'text': 'Count worms under every bed again', 'description': 'x', 'milestone': ''}]}
ok('with no archive to read, as in an older city, the checker goes by the summary', check(again)[0] == 0, check(again))
(city / 'city' / 'archive.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'city-archive', 'version': 1, 'projects': [{'name': SAMPLE, 'milestones': [{'name': 'Long gone', 'done': [{'task': PAST, 'ticked': '2026-11-03'}]}]}]}), encoding='utf-8')
got = check(again)
ok('a task finished weeks ago, in other words, is turned down by its title', got[0] == 1 and PAST in got[1], got)
ok('a milestone that is only in the archive is none to put a task in', check({**good, 'next': [{**MEET['next'][0], 'milestone': 'Long gone'}]})[0] == 1)
ok('what is new, and a meeting about another project or none, still goes through', check(good)[0] == 0 and check({**again, 'project': ''})[0] == 0, [check(good), check({**again, 'project': ''})])
