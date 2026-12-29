"""Claude's news as one report (0.1.68, Claude's News on the Status Card, Round 1), as pages since 0.1.96.

An update Claude sends is said by its building's leader with the finish of the task it reports on (A1): since 0.1.96 (One
Leader Card, M2) a page per type, never one mixed message: what needs your OK (opening the bubble by itself, Read, Apply,
Tick it and No), what Claude added (the note whole and the link by name, each with Delete, waiting in News) and the
finish (Claude's summary in its own words, C2, with no buttons). An update whose session still works waits for its
finish; one with no finish to sit under is said on its own. Tick it shows only when Claude asks to tick the task off
(B3). The city opens with a Claude folder held in memory, as in test24."""
import json, pathlib, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, DATA, SKILLS, TEST_CITY, open_settings, close_settings, work_dir

errors = []
def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)

# ---------- the skill's checker: an update names the task it reports on ----------
CHECK = SKILLS / 'nullovation-city' / 'scripts' / 'check_plan.py'
def check(d):
    f = pathlib.Path(work_dir(dir=str(DATA))) / 'change.json'
    f.write_text(json.dumps(d), encoding='utf-8')
    r = subprocess.run([sys.executable, str(CHECK), str(f)], capture_output=True, timeout=60)
    return r.returncode, r.stdout.decode('utf-8', 'replace')
base = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'Beds drawn', 'changes': [{'do': 'add-note', 'title': 'Beds', 'text': 'Drawn.'}]}
rc, out = check({**base, 'task': 'Draw the beds on a grid'})
ok(f'check_plan.py takes an update naming its task ({rc})', rc == 0 and 'OK' in out)
rc, out = check({**base, 'task': 7})
ok(f'and refuses a task that is not a title ({rc})', rc == 1 and '"task"' in out)

# ---------- --send (skill 0.1.7): only a checked update reaches the inbox, so the city never takes one it cannot read ----------
# Claude wrote updates straight into the inbox and checked them after; the city took a file with a Windows path in single
# backslashes, not JSON, within its 3 seconds, and said "Claude sent a file the city could not read".
def sending(home, text, name='2026-12-18-2259-garden-planner.json'):
    draft = pathlib.Path(work_dir(dir=str(DATA))) / name
    draft.write_bytes(text.encode('utf-8'))
    env = {**__import__('os').environ, 'USERPROFILE': str(home), 'HOME': str(home)}
    r = subprocess.run([sys.executable, str(CHECK), '--send', str(draft)], capture_output=True, timeout=60, env=env)
    return r.returncode, r.stdout.decode('utf-8', 'replace'), draft
home = pathlib.Path(work_dir(dir=str(DATA)))
city = home / 'city folder'
(home / '.claude').mkdir()
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(city), 'inbox': str(city / 'inbox')}), encoding='utf-8')
inbox = city / 'inbox'
good = {**base, 'task': 'Draw the beds on a grid', 'changes': [{'do': 'add-note', 'kind': 'decision', 'task': 'Draw the beds on a grid', 'title': 'Important decisions', 'text': '1. Beds in D:\\Storage\\Garden\\beds.md'}]}
rc, out, draft = sending(home, json.dumps(good, indent=2))
sent = inbox / draft.name
ok(f'--send puts a checked update in the inbox the config names, under its own name ({rc})', rc == 0 and 'SENT:' in out and sent.exists())
ok('the file in the inbox is the update, its Windows path whole, and the file given is gone',
   sent.exists() and json.loads(sent.read_text(encoding='utf-8')) == good and not draft.exists())
ok('nothing half written is left in the inbox', not list(inbox.glob('*.part')))
rc, out, draft = sending(home, json.dumps(good))
ok(f'one sent again with the same name goes in beside it, numbered ({rc})', rc == 0 and (inbox / draft.name.replace('.json', '-2.json')).exists())
before = sorted(x.name for x in inbox.iterdir())
bad = json.dumps(good, indent=2).replace('\\\\', '\\')      # what Claude wrote: D:\Storage\... with single backslashes
rc, out, draft = sending(home, bad)
ok(f'an update that is not JSON, a Windows path in single backslashes, is not sent ({rc})', rc == 1 and 'NOT SENT' in out and sorted(x.name for x in inbox.iterdir()) == before)
ok('and the checker says how a backslash is written, keeping the file to fix', 'backslash twice' in out and draft.exists())
rc, out, draft = sending(home, json.dumps({**good, 'task': 7}))
ok(f'an update with an error is not sent ({rc})', rc == 1 and 'NOT SENT' in out and '"task"' in out and sorted(x.name for x in inbox.iterdir()) == before and draft.exists())
rc, out, draft = sending(home, json.dumps({'app': 'nullovation-city', 'kind': 'tasks', 'version': 1, 'milestone': 'Launch', 'tasks': [{'text': 'Draw the beds', 'description': 'On a grid.'}]}), 'garden-tasks.json')
ok(f'a tasks file is not sent: it is loaded in the city ({rc})', rc == 1 and 'NOT SENT' in out and sorted(x.name for x in inbox.iterdir()) == before)
(home / '.claude' / 'nullovation-city.json').unlink()
(home / '.claude' / 'settings.json').write_text(json.dumps({'hooks': {'Stop': [{'hooks': [{'type': 'command', 'command': 'python', 'args': ['C:\\Users\\me\\.claude\\hooks\\nullovation-city-status.py', 'hook', 'done', str(city)]}]}]}}), encoding='utf-8')
rc, out, draft = sending(home, json.dumps(good), '2026-12-18-2301-garden-planner.json')
ok(f'with no config, it finds the inbox from the Claude Code at work hooks ({rc})', rc == 0 and (inbox / draft.name).exists())
(home / '.claude' / 'settings.json').unlink()
rc, out, draft = sending(home, json.dumps(good), '2026-12-18-2302-garden-planner.json')
ok(f'with neither, it sends nothing and says the inbox was not found ({rc})', rc == 1 and 'not found' in out and draft.exists())
skill = (SKILLS / 'nullovation-city' / 'SKILL.md').read_text(encoding='utf-8')
ok('the skill sends an update with --send and never writes into the inbox itself', 'check_plan.py --send' in skill and 'Never write into the inbox yourself' in skill)

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
def S(session, state, cwd, mins=0, **kw):
    """A session file as the hooks write it, last heard from mins minutes ago."""
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(cwd)}, at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"
GARDEN = 'C:\\Users\\me\\garden'

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t43')) { sessionStorage.setItem('nc-t43', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(600)
    js = pg.evaluate
    js("() => News._test.flat(true)")   # every line of a card at once: topics flip in pass 59 (0.1.94)
    ids = js("() => Object.fromEntries(DB.projects.map(p => [p.name, p.id]))")
    gp, nc = ids['Garden planner'], ids['Nullovation City']
    js("""() => { const p = DB.projects.find(p => p.name === 'Garden planner');
      p.links.push({ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true });
      const l = blankLeader({ name: 'Talal', role: 'Head of Gardens', color: '#7FD6B5' }); DB.leaders.push(l); p.leader = l.id;
      News._test.typeMs(0); News._test.sayMs(120000); persistNow(); }""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)
    def settle(ms=None):
        """With no time given, the Claude folder read now, as the city reads it every 3 seconds, then a moment to draw."""
        if ms is None:
            js("() => ClaudeWork.pollNow()"); ms = 300
        pg.wait_for_timeout(ms)
    def drop(name, d):
        js(f"() => window.__sub.set('inbox/{name}', {{ text: {json.dumps(json.dumps(d))}, t: Date.now() }})")
    def change(task, summary, changes, project='Garden planner'):
        d = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': project, 'summary': summary, 'changes': changes}
        if task: d['task'] = task
        return d
    say = lambda: js("""() => { const b = document.querySelector('#ldSay'); if (b.hidden) return null;
      return { text: $('#ldSayText').textContent, type: b.dataset.type, n: ($('#ldSayCount') || {}).textContent || '', where: ($('#ldSayWhere') || {}).textContent || '',
        words: [...b.querySelectorAll('#ldSayMore .b-claude-said')].map(x => x.textContent), msg: (b.querySelector('.ch-small .ch-text') || {}).textContent || '',
        parts: [...b.querySelectorAll('#ldSayMore .ld-part')].map(x => [x.querySelector('.ld-part-text').textContent, [...x.querySelectorAll('button.btn')].map(y => y.textContent)]),
        lparts: [...b.querySelectorAll('#ldSayMore .lc-part')].map(x => [[...x.querySelector('.lc-part-text').childNodes].filter(n => !(n.classList && n.classList.contains('sr-only'))).map(n => n.textContent).join(''), [...x.querySelectorAll('button.btn')].map(y => y.textContent)]),
        acts: [...b.querySelectorAll('#ldSayActs button')].map(x => x.textContent), when: b.querySelectorAll('.b-claude-when').length }; }""")
    items = lambda pid: js(f"() => News.items().filter(it => it.pid === '{pid}').map(it => it.moment)")
    fins = lambda pid: sorted(js(f"() => News.items().filter(it => it.pid === '{pid}' && it.moment === 'finished').map(it => it.v.task)"))   # the finishes waiting, by task
    close_say = lambda: js("() => { const c = document.querySelector('#ldSayClose'); if (!document.querySelector('#ldSay').hidden) c.click(); }")
    mini = lambda: js("() => { const c = document.querySelector('#ldSayMin'); if (!document.querySelector('#ldSay').hidden && c) c.click(); }")   # minimized, its pages wait in News (0.1.96)
    def face(name):
        """A click on a face in News: what waits there opens, every page its speaker has (0.1.96)."""
        js(f"() => {{ const t = [...document.querySelectorAll('#newsList .news-tile')].find(x => x.textContent.includes({json.dumps(name)})); if (t) t.querySelector('.news-face').click(); }}")
        pg.wait_for_timeout(400)
    nxt = lambda: (js("() => document.querySelector('#ldSayNext').click()"), pg.wait_for_timeout(200))
    CARD = """() => { const b = document.querySelector('#bubble'); if (b.hidden) return null;
      return [...b.querySelectorAll('.ld-line')].map(l => ({ moment: l.dataset.moment, type: l.dataset.type, task: (l.closest('.lc').querySelector('.lc-tline') || {}).textContent || '',
        says: (l.querySelector('.ld-says') || {}).textContent || '', words: [...l.querySelectorAll('.b-claude-said')].map(x => x.textContent), quote: (l.querySelector('.ch-small .ch-text') || {}).textContent || '', md: [...l.querySelectorAll(':is(.ch-small .ch-text) :is(.md-h2, strong, code, a)')].map(x => x.tagName),
        parts: [...l.querySelectorAll('.ld-part-text')].map(x => x.textContent), btns: [...l.querySelectorAll('.ld-acts button')].map(x => x.textContent), tick: !!l.querySelector('.b-claude-tick'),
        lparts: [...l.querySelectorAll('.lc-part')].map(x => [[...x.querySelector('.lc-part-text').childNodes].filter(n => !(n.classList && n.classList.contains('sr-only'))).map(n => n.textContent).join(''), [...x.querySelectorAll('button.btn')].map(y => y.textContent)]),
        h: Math.round(l.closest('.lc').getBoundingClientRect().height) })); }"""
    card = lambda: js(CARD)
    line = lambda c, m: next((x for x in (c or []) if x['moment'] == m), None)
    state = lambda: js(f"() => {{ const p = getProject('{gp}'); return {{ notes: p.notes.map(n => n.title), links: p.links.map(l => l.label), desc: p.todos.find(t => t.text === 'Draw the beds on a grid').description }}; }}")

    # ---------- A1: an update from a session still at work waits for its finish ----------
    st0 = state()
    js(S('r1', 'working', GARDEN, task='Draw the beds on a grid', project='Garden planner'))
    settle()
    drop('2026-10-24-1500-garden.json', change('Draw the beds on a grid', 'Beds drawn at 1:50; labels are left', [
        {'do': 'add-note', 'title': 'Bed layout', 'text': 'Six beds, drawn at 1:50.\nThe middle path stays wide.'},
        {'do': 'add-link', 'label': 'Beds sketch', 'url': 'https://example.com/beds'},
        {'do': 'edit-description', 'task': 'Draw the beds on a grid', 'description': 'Draw the six beds on a 1:50 grid.\nDone when: labels are on.'}]))
    settle()
    s1 = state()
    ok(f'what Claude added applies at once, as before ({s1["notes"][-1:]}, {s1["links"][-1:]})', s1['notes'][-1] == 'Bed layout' and s1['links'][-1] == 'Beds sketch' and s1['desc'] == st0['desc'])
    ok(f'but nothing is said while its session works: no bubble, and no item in News ({items(gp)})', say() is None and items(gp) == [])
    rep = js("() => News._test.reports()")
    ok(f'the update waits as a report, on the session it came from ({[(r["sid"], r["alone"], r["fin"]) for r in rep]})', len(rep) == 1 and rep[0]['sid'] == 'r1' and not rep[0]['alone'] and not rep[0]['fin'])
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    c = card()
    ok(f'the status card shows its parts meanwhile, on the working page: one page for the conversation, its label the most pressing part (0.2.13, MG1) ({c and [(x["type"], x["moment"], x["lparts"]) for x in c]})', c
       and [(x['type'], x['moment']) for x in c] == [('approval', 'working')]
       and c[0]['says'] == 'Claude is working on this task. Started 2 minutes ago.' and c[0]['task'] == 'Draw the beds on a grid'
       and [x[0] for x in c[0]['lparts']] == ['A new description for this task.', 'Added a note, Bed layout, and a link, Beds sketch.'])
    js("() => MapView.deselect()"); pg.wait_for_timeout(200)

    js(S('r1', 'done', GARDEN, task='Draw the beds on a grid', project='Garden planner', reply='I drew the **beds** at `1:50`; see [the sketch](https://example.com/beds).'))
    settle()
    s = say()
    ok(f'once it finishes, the conversation\'s one page opens the bubble by itself: the hand-back its head, Need Approval for what it asks (0.2.13, MG1) ({s and (s["type"], s["n"], s["text"])})', s and s['type'] == 'approval' and s['n'] == ''
       and s['text'] == 'Claude handed this task back to you. Just now.' and s['when'] == 1 and s['where'] == 'Garden planner·Draw the beds on a grid')
    ok(f'its parts, each with its own buttons, No in place of Dismiss: the new description, then what Claude added with Delete (0.2.13, MG1b) ({s and (s["lparts"], s["acts"])})', s
       and s['lparts'] == [['A new description for this task.', ['Read', 'Apply', 'No']], ['Added a note, Bed layout, and a link, Beds sketch.', ['Delete', 'Delete']]] and s['acts'] == [])
    ok(f'no Tick it: Claude did not ask to tick the task off, so work is left (B3) ({s and s["acts"]})', s and 'Tick it' not in s['acts'] and not js("() => !!document.querySelector('#ldSay .b-claude-tick')"))
    ok(f'a page per type in News, with one leader\'s face: what asks, what Claude added, the finish (0.1.96, M2) ({items(gp)})', items(gp) == ['asks', 'added', 'finished'] and js("() => document.querySelectorAll('#newsList .news-tile').length") == 1)
    pg.screenshot(path=str(SH / '430-report-bubble.png'), clip=pg.query_selector('#ldSay').bounding_box())

    # Read: a new description whole, in a small panel
    pg.click('#ldSay .ld-read'); pg.wait_for_timeout(300)
    rd = js("() => { const m = document.querySelector('.modal.panel.cr'); return m && { title: m.querySelector('#pnTitle').textContent, heads: [...m.querySelectorAll('.cr-h')].map(x => x.textContent), texts: [...m.querySelectorAll('.cr-text')].map(x => x.textContent), width: Math.round(m.getBoundingClientRect().width) }; }")
    ok(f'Read opens a small panel: the new description whole, over the one it would replace ({rd})', rd and rd['title'] == 'A new description for Draw the beds on a grid' and rd['heads'] == ['The new description', 'Its description now']
       and rd['texts'][0] == 'Draw the six beds on a 1:50 grid.\nDone when: labels are on.' and rd['texts'][1] == (st0['desc'] or 'No description yet.') and rd['width'] <= 560)
    pg.screenshot(path=str(SH / '431-report-read.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes it, the page still there', not js("() => !!document.querySelector('.modal.panel.cr')") and say() is not None)

    # a click on the face in News: every page its leader has
    mini(); pg.wait_for_timeout(300)
    face('Talal')
    s = say()
    ok(f'its leader\'s face in News opens it: one page, where every type had its own until 0.2.12 ({s and s["n"]})', s and s['n'] == '' and s['type'] == 'approval')
    at = js("""() => { const b = document.querySelector('#ldSay'); return { notes: [...b.querySelectorAll('.lc-note')].map(n => [n.querySelector('.pv-tnote-t').textContent, (n.querySelector('.pv-tnote-b') || {}).textContent]),
      links: [...b.querySelectorAll('a.lc-att-link')].map(a => [a.textContent, a.href]), del: [...b.querySelectorAll('.ld-del')].map(x => x.textContent) }; }""")
    ok(f'what Claude added, a part of it: the note whole and the link by name, each with Delete (C1, 0.1.96) ({s and s["lparts"]}, {at})', s
       and at['notes'] == [['Bed layout', 'Six beds, drawn at 1:50.\nThe middle path stays wide.']]
       and at['links'] == [['Beds sketch', 'https://example.com/beds']] and at['del'] == ['Delete', 'Delete'])
    pg.screenshot(path=str(SH / '433-report-attachment.png'), clip=pg.query_selector('#ldSay').bounding_box())

    # Delete, each on its own: the rest stays (0.1.96: Delete in place of Undo)
    pg.click('#ldSay .lc-att-note .ld-del'); pg.wait_for_timeout(400)
    s, s2 = say(), state()
    ok(f'Delete takes the note out, and the part stays with what is left ({s and s["lparts"]})', s2['notes'] == st0['notes'] and s2['links'][-1] == 'Beds sketch'
       and s and s['lparts'][-1][0] == 'Added a link, Beds sketch.')
    pg.click('#ldSay .ld-del'); pg.wait_for_timeout(400)
    s, s2 = say(), state()
    ok(f'Delete on the last takes the link out and the part goes; the page stays for what it asks, its news read (0.2.13) ({s and (s["n"], s["type"], s["lparts"])}, {items(gp)})', s2['notes'] == st0['notes'] and s2['links'] == st0['links']
       and s and s['type'] == 'approval' and s['n'] == '' and [x[0] for x in s['lparts']] == ['A new description for this task.'] and items(gp) == ['asks', 'finished'])
    ok(f'the finish: its words say "this task", the task in its own line (W1) ({s and (s["text"], s["where"])})', s and s['text'] == 'Claude handed this task back to you. Just now.' and s['where'] == 'Garden planner·Draw the beds on a grid')
    ok(f'under it Claude\'s own last message, as it wrote it, in place of the update\'s one-line summary (The Leader\'s Terminal, Round 2, C1, 10) ({s and (s["msg"], s["words"])})', s and s['words'] == [] and s['msg'] == 'I drew the beds at 1:50; see the sketch.')
    ok(f'News has no buttons, and no Tick it (M1), and with no thread known no Check T3 ({s and s["acts"]})', s and s['acts'] == [] and not js("() => !!document.querySelector('#ldSay .b-claude-tick')")
       and js("() => [...document.querySelectorAll('#ldSay .ld-t3-link')].map(a => a.tagName + ' ' + a.textContent)") == [])
    hgt = js("() => { const r = document.querySelector('#ldSay').getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }")
    lines = js("() => [...document.querySelectorAll('#ldSay .ld-part-text, #ldSay .lc-part-text, #ldSay .b-claude-said')].map(x => Math.round(x.getBoundingClientRect().height / parseFloat(getComputedStyle(x).lineHeight)))")
    ok(f'nothing in it takes more than two lines ({lines}, the bubble {hgt})', lines and all(n <= 2 for n in lines))
    mini(); pg.wait_for_timeout(300)

    # the status card: the same pages, for as long as the finish shows there
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    c = card()
    ok(f'the status card says the same page: Claude\'s last message, what needs your OK a part of it (0.2.13; The Leader\'s Terminal, M3, 16) ({c and [(x["type"], x["quote"], x["lparts"]) for x in c]})', c
       and [(x['type'], x['moment']) for x in c] == [('approval', 'finished')]
       and c[0]['says'] == '' and c[0]['quote'] == 'I drew the beds at 1:50; see the sketch.' and c[0]['words'] == []
       and c[0]['lparts'] == [['A new description for this task.', ['Read', 'Apply', 'No']]] and c[0]['task'] == 'Draw the beds on a grid' and not c[0]['tick'])
    ok(f'and the page keeps to a few lines, the next tasks in view under it ({c and [x["h"] for x in c]} px)', c and all(x["h"] <= 380 for x in c) and pg.is_visible('#bubble .b-todos'))   # 320 since 0.2.13: the parts join the finish; 380 since 1.0.15: Claude's message in four lines with Read (Talk Without a Task, R1)
    pg.screenshot(path=str(SH / '432-report-card.png'), clip=pg.query_selector('#bubble').bounding_box())
    pg.click('#bubble .b-claude-apply'); pg.wait_for_timeout(800)
    ok('Apply gives the task its new description, and its part goes', state()['desc'] == 'Draw the six beds on a 1:50 grid.\nDone when: labels are on.' and pg.locator('#bubble .lc-part[data-t="approval"]').count() == 0
       and js("() => window.__sub.has('inbox/done/2026-10-24-1500-garden.json') && !window.__sub.has('inbox/pending/2026-10-24-1500-garden.json')"))
    ok('with nothing left to act on, the finish shows its message still, and no Tick it', (pg.text_content('#bubble .ld-line[data-moment="finished"] .ch-small .ch-text') or '') == 'I drew the beds at 1:50; see the sketch.'
       and pg.locator('#bubble .ld-line[data-moment="finished"] .b-claude-tick').count() == 0)
    js("() => MapView.deselect()"); pg.wait_for_timeout(200)

    # ---------- B3: Tick it when Claude says the task is done ----------
    js(S('r2', 'working', GARDEN, task='Save a plan as a file', project='Garden planner'))
    settle()
    drop('2026-10-24-1510-garden.json', change('Save a plan as a file', 'Plans save as files', [
        {'do': 'add-note', 'title': 'Plan files', 'text': 'A plan saves as JSON.'}, {'do': 'done', 'task': 'Save a plan as a file'}]))
    settle()
    ok('again nothing is said while it works', say() is None)
    js(S('r2', 'done', GARDEN, task='Save a plan as a file', project='Garden planner', reply='Done.'))
    settle()
    s = say()
    ok(f'Claude asking to tick it off: Tick it on the conversation\'s page, Need Approval, opening by itself (B3; 0.2.13) ({s and (s["text"], s["lparts"])})', s and s['type'] == 'approval'
       and s['text'] == 'Claude handed this task back to you. Just now.' and s['where'] == 'Garden planner·Save a plan as a file'
       and s['lparts'] == [['Tick this task off.', ['Tick it', 'No']], ['Added a note, Plan files.', ['Delete']]] and sorted(items(gp)) == ['added', 'asks', 'finished', 'finished']
       and fins(gp) == ['Draw the beds on a grid', 'Save a plan as a file'])   # the first finish, seen on its card, waits until acted on (0.3.32, Messages Stay)
    pg.click('#ldSay .b-claude-tick'); pg.wait_for_timeout(800)
    t = js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.text === 'Save a plan as a file'); return [t.done, p.activity.slice(-3).map(e => e.text)]; }}")
    ok(f'Tick it ticks it off as a tick does, said by its leader ({t})', t[0] is True and 'Done: Save a plan as a file' in t[1] and not any(x.startswith('Claude') for x in t[1])   # Claude writes nothing in Activity since 0.1.69
       and 'Ticked off: Save a plan as a file.' in pg.text_content('#toast') and 'Talal' in pg.text_content('#toast'))
    ok(f'the tick ends the page: nothing on it waits on you, so it goes, the bubble closes, and nothing of it waits in News (Round 4, C1); the first finish still waits, never acted on (0.3.32) ({fins(gp)})',
       say() is None and items(gp) == ['finished'] and fins(gp) == ['Draw the beds on a grid'])
    close_say(); pg.wait_for_timeout(300)

    # ---------- B3, C2: a finish with no update, the start of its reply as plain words (no Tick it since 0.1.96) ----------
    js(S('r3', 'done', GARDEN, task='Tune the watering reminders', project='Garden planner', reply='## Done: the **reminders** now fire at `7:00`, see [the PR](https://x.example/pr/12).'))
    settle()
    ok(f'a finish alone waits with its leader, as before ({say() is None} {items(gp)})', say() is None and 'finished' in items(gp))
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    fin = next((x for x in (card() or []) if x['moment'] == 'finished' and x['task'] == 'Tune the watering reminders'), None)
    ok(f'its card page: the start of its reply read as Markdown (since 1.0.15, Talk Without a Task, K1: its heading, bold, code and link), News, so no Tick it, and Noted alone ({fin})', fin and fin['says'] == ''
       and fin['quote'] == 'Done: the reminders now fire at 7:00, see the PR.' and fin['md'] == ['H2', 'STRONG', 'CODE', 'A'] and fin['words'] == [] and not fin['tick'] and fin['btns'] == ['Noted'] and fin['parts'] == [])
    js("() => MapView.deselect()"); pg.wait_for_timeout(200)
    for k in ('r1', 'r2', 'r3'):
        js(f"() => window.__cf.delete('{k}.json')")
    settle()

    # ---------- an update with no finish to sit under is said on its own, as before ----------
    js(S('r4', 'working', GARDEN, task='Add plant icons', project='Garden planner'))
    settle()
    drop('2026-10-24-1520-garden.json', change('Publish the app', 'Store page written', [{'do': 'add-link', 'label': 'Store page', 'url': 'https://example.com/store'}]))
    settle()
    ok(f'one naming another task than the session works on is said on its own: an Attachment page waiting in News, no bubble by itself (0.1.96); the two finishes seen on their card still wait, their sessions gone (0.3.32) ({items(gp)}, {fins(gp)})',
       say() is None and sorted(items(gp)) == ['added', 'finished', 'finished'] and fins(gp) == ['Draw the beds on a grid', 'Tune the watering reminders'])
    face('Talal')
    s = say()
    ok(f'its face opens it, with its summary, and Delete ({s and (s["text"], s["words"], s["acts"])})', s and s['type'] == 'attach' and s['text'] == 'Claude added a link, Store page. Sent just now.'
       and s['words'] == ['Store page written'] and s['acts'] == ['Noted'] and js("() => [...document.querySelectorAll('#ldSay .ld-del')].map(x => x.textContent)") == ['Delete'])
    close_say(); mini(); js("() => window.__cf.delete('r4.json')"); settle()
    js(f"""() => {{ const p = getProject('{nc}'); addTasks(p, [{{ text: 'Rework how the leaders say what Claude asks on the status card, from the first line on', description: 'Old words.', due: '' }}], {{ id: p.milestones[0].id }}); persistNow(); }}""")
    drop('2026-10-24-1530-city.json', change('', 'A long summary of everything that happened, which is not the change asked about', [
        {'do': 'edit-description', 'task': 'Rework how the leaders say what Claude asks on the status card, from the first line on', 'description': 'New words.'}], project='Nullovation City'))
    settle()
    s = say()
    ok(f'what asks first names the change itself, never Claude\'s summary, its long title whole in the task\'s line (0.1.96) ({s and (s["text"], s["where"], s["lparts"])})', s and s['text'] == 'Claude wants your OK first. Sent just now.'
       and s['where'] == 'Nullovation City·Rework how the leaders say what Claude asks on the status card, from the first line on'
       and s['words'] == ['A long summary of everything that happened, which is not the change asked about'] and s['lparts'] == [['A new description for this task.', ['Read', 'Apply', 'No']]])
    pg.click('#ldSay .b-claude-dismiss'); pg.wait_for_timeout(700)
    ok('No keeps the description, with its toast, and the bubble goes on', js(f"() => getProject('{nc}').todos.find(t => t.text.startsWith('Rework how the leaders')).description") == 'Old words.'
       and 'Kept the description of Rework how the leaders' in pg.text_content('#toast') and say() is None)

    # ---------- 0.2.7: a newer ask replaces the older one still waiting for the same thing ----------
    # his card of 4 December: two updates of one turn each asked for a new description of its task, and the page said
    # "A new description for this task." twice, with no way to tell which came first
    js(S('r5', 'working', GARDEN, task='Add plant icons', project='Garden planner'))
    settle()
    drop('2026-10-24-1540-garden.json', change('Add plant icons', 'Round 2 asked', [
        {'do': 'edit-description', 'task': 'Add plant icons', 'description': 'First words.'},
        {'do': 'edit-description', 'task': 'Tune the watering reminders', 'description': 'Reminders at 7:00.'}]))
    settle()
    drop('2026-10-24-1555-garden.json', change('Add plant icons', 'Both rounds answered. It replaces the description sent with Round 2', [
        {'do': 'edit-description', 'task': 'Add plant icons', 'description': 'Final words.'}]))
    settle()
    f1 = js("() => window.__subjson('inbox/pending/2026-10-24-1540-garden.json')")
    ok(f'the newer description for the same task marks the older one replaced in its file, the other task\'s left waiting ({f1 and [c.get("_settled") for c in f1["changes"]]})',
       f1 and f1['changes'][0].get('_settled') == 'replaced' and not f1['changes'][1].get('_settled')
       and js("() => !window.__subjson('inbox/pending/2026-10-24-1555-garden.json').changes[0]._settled"))
    js(S('r5', 'done', GARDEN, task='Add plant icons', project='Garden planner', reply='Done.'))
    settle()
    s = say()
    ok(f'the finish asks once for each task: no second "A new description for this task." ({s and (s["text"], s["lparts"])})', s and s['type'] == 'approval'
       and s['text'] == 'Claude handed this task back to you. Just now.'
       and [x[0] for x in s['lparts']] == ['A new description for Tune the watering reminders.', 'A new description for this task.']
       and all(x[1] == ['Read', 'Apply', 'No'] for x in s['lparts']))
    pg.screenshot(path=str(SH / '434-report-replaced.png'), clip=pg.query_selector('#ldSay').bounding_box())
    js("() => [...document.querySelectorAll('#ldSay .lc-part')][1].querySelector('.ld-read').click()"); pg.wait_for_timeout(300)
    rd = js("() => { const m = document.querySelector('.modal.panel.cr'); return m && [...m.querySelectorAll('.cr-text')].map(x => x.textContent); }")
    ok(f'Read on it shows the newer description ({rd})', rd and rd[0] == 'Final words.')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    js("() => [...document.querySelectorAll('#ldSay .lc-part')][1].querySelector('.b-claude-apply').click()"); pg.wait_for_timeout(800)
    ok('Apply gives the task the newer description', js(f"() => getProject('{gp}').todos.find(t => t.text === 'Add plant icons').description") == 'Final words.'
       and js("() => window.__sub.has('inbox/done/2026-10-24-1555-garden.json')"))
    js("() => [...document.querySelectorAll('#ldSay .lc-part, #ldSayActs')].map(x => x.querySelector('.b-claude-dismiss')).filter(Boolean)[0].click()"); pg.wait_for_timeout(800)
    ok('No on the other task\'s puts the older file away, its replaced change with it', js("() => window.__sub.has('inbox/done/2026-10-24-1540-garden.json') && !window.__sub.has('inbox/pending/2026-10-24-1540-garden.json')")
       and js(f"() => getProject('{gp}').todos.find(t => t.text === 'Tune the watering reminders').description") != 'Reminders at 7:00.')
    close_say(); mini(); js("() => window.__cf.delete('r5.json')"); settle()

    # two updates read at once, as when the city was closed while Claude sent them: the older goes whole to inbox/done
    PLAN = lambda name: {'do': 'replace-plan', 'plan': {'description': 'About.', 'milestones': [{'name': name, 'tasks': [{'text': 'One task', 'description': 'x'}]}]}}
    drop('2026-10-24-1600-garden.json', change('', 'First try', [{'do': 'edit-description', 'task': 'Tune the watering reminders', 'description': 'Old.'}, PLAN('Old plan'), {'do': 'done', 'task': 'Add plant icons'}]))
    drop('2026-10-24-1605-garden.json', change('', 'Second try', [{'do': 'edit-description', 'task': 'Tune the watering reminders', 'description': 'New.'}, PLAN('New plan'), {'do': 'done', 'task': 'Add plant icons'}]))
    settle()
    f0 = js("() => window.__subjson('inbox/done/2026-10-24-1600-garden.json')")
    pend = js("() => ClaudeInbox.pending().map(e => [e.name, ClaudeInbox.openIdx(e).length])")
    ok(f'the older one, its description, plan and tick all asked again, goes to inbox/done marked replaced ({f0 and [c.get("_settled") for c in f0["changes"]]}, {pend})', f0
       and [c.get('_settled') for c in f0['changes']] == ['replaced'] * 3 and pend == [['2026-10-24-1605-garden.json', 3]])
    ok(f'and only the newer asks, one page ({items(gp)})', items(gp).count('asks') == 1)
    js("() => ClaudeInbox.dismiss(ClaudeInbox.pending().find(e => e.name === '2026-10-24-1605-garden.json'))"); settle(1200)
    close_say(); mini()

    # ---------- the start of a reply, as plain words ----------
    pr = js("""() => [News.plainReply('**Done**: see `a.py` and [the PR](https://x).'), News.plainReply('- fixed it * and more'), News.plainReply('Version 2. Then *this* and _that_ stay.'), News.plainReply('```js\\nx()\\n``` after')]""")
    ok(f'markdown comes off a reply: bold, code, links, a leading bullet ({pr})', pr == ['Done: see a.py and the PR.', 'fixed it and more', 'Version 2. Then this and _that_ stay.', 'after'])
    ok('nothing new in the city: reports are kept in this browser with the news', js("() => !('reports' in DB)") and len(js("() => News._test.reports()")) >= 4)

    b.close()

print(errors or 'no console errors')
