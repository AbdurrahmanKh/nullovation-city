"""Commit and push (Abdurrahman's task "Allow Committing by adding commit and Push button", Commit and Push Button,
Round 1).

Claude sends the commit message in its update as a commit change (A1, whenever its work leaves changes to commit). It
asks first, as a tick does: a part of Need Approval on Claude's page, read only (A2), before the tick (A3, his note:
"Ticking it remove its panel. so make it that commit is before ticking"), with Commit and push and No. Commit and push
sends the message into the task's T3 thread, as Done Answering sends "done"; Claude commits and pushes by the skill's
rules (references/commit.md, R1) and sends a committed change, which its leader says, with the commit's id, and the
turn's finish shows. A task ticked before the commit keeps the commit's page, and has its thread settled again once the
commit's turn ends. With no T3 thread, the message shows with No alone. A newer message for the task replaces the
older. The skill's checker takes a commit and a committed change and refuses what breaks the rules. PC only (P1)."""
import json, pathlib, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, DATA, SKILLS, TEST_CITY, open_settings, close_settings, work_dir, panel, panel_row

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:300] + ')'))

# ---------- the skill: its commit rules, and the checker ----------
SK = SKILLS / 'nullovation-city'
CHECK = SK / 'scripts' / 'check_plan.py'
def check(changes, **top):
    d = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': 'Draw the beds on a grid', 'summary': 'Beds drawn', 'changes': changes, **top}
    f = pathlib.Path(work_dir(dir=str(DATA))) / 'change.json'
    f.write_text(json.dumps(d), encoding='utf-8')
    r = subprocess.run([sys.executable, str(CHECK), str(f)], capture_output=True, timeout=60)
    return r.returncode, r.stdout.decode('utf-8', 'replace')
COMMIT = {'summary': 'Beds on a grid (1.0.4)', 'description': '- Beds: drawn on a grid of 4 by 6, each bed its own box\n- Paths: the middle path kept wide', 'files': ['src/js/beds.js', 'CHANGELOG.md']}
SHA = '3f2a1b7c9d0e4f5a6b7c8d9e0f1a2b3c4d5e6f70'

rc, out = check([{'do': 'done', 'task': 'Draw the beds on a grid'}, {'do': 'commit', 'commits': [COMMIT]}])
ok(f'check_plan.py takes a commit message beside a tick, both waiting for the user ({rc})', rc == 0 and '2 wait for the user to apply' in out, out)
rc, out = check([{'do': 'commit', 'commits': [{**COMMIT, 'summary': 'Open in Claude\'s T3 tile goes on in its thread (1.0.4)'}]}])
ok(f'a Summary naming a feature for Claude is fine ({rc})', rc == 0, out)
rc, out = check([{'do': 'commit', 'commits': [{**COMMIT, 'files': []}]}])
ok(f'a commit needs its files ({rc})', rc == 1 and '"files"' in out, out)
rc, out = check([{'do': 'commit', 'commits': [{**COMMIT, 'description': 'Drew the beds on a grid.'}]}])
ok(f'a Description is bullet points ({rc})', rc == 1 and 'bullet points' in out, out)
rc, out = check([{'do': 'commit', 'commits': [{**COMMIT, 'description': COMMIT['description'] + '\n- Co-Authored-By: Claude <noreply@anthropic.com>'}]}])
ok(f'a commit that credits Claude is refused ({rc})', rc == 1 and 'credits Claude' in out, out)
rc, out = check([{'do': 'commit', 'commits': [{**COMMIT, 'summary': 'Beds\non a grid'}]}])
ok(f'a Summary is one line ({rc})', rc == 1 and '"summary"' in out, out)
rc, out = check([{'do': 'commit', 'commits': [COMMIT]}, {'do': 'commit', 'commits': [COMMIT]}])
ok(f'one commit change an update, several commits in its list ({rc})', rc == 1 and 'one "commit" change' in out, out)
rc, out = check([{'do': 'commit', 'commits': [COMMIT, {**COMMIT, 'summary': 'Paths kept wide (1.0.5)'}]}])
ok(f'two commits in one change, in order ({rc})', rc == 0, out)
rc, out = check([{'do': 'committed', 'commits': [{'id': SHA, 'summary': COMMIT['summary']}], 'branch': 'main', 'pushed': True}])
ok(f'a committed change, with the full id, the branch and pushed ({rc})', rc == 0 and 'All apply at once' in out, out)
rc, out = check([{'do': 'committed', 'commits': [{'id': SHA[:7], 'summary': COMMIT['summary']}], 'branch': 'main', 'pushed': True}])
ok(f'a committed change names the full id ({rc})', rc == 1 and 'full id' in out, out)
rc, out = check([{'do': 'committed', 'commits': [{'id': SHA, 'summary': COMMIT['summary']}], 'branch': 'main', 'pushed': False}])
ok(f'not pushed, it says why ({rc})', rc == 1 and '"why"' in out, out)
rc, out = check([{'do': 'committed', 'commits': [{'id': SHA, 'summary': COMMIT['summary']}], 'branch': 'main'}])
ok(f'it says whether it pushed ({rc})', rc == 1 and '"pushed"' in out, out)

rules = (SK / 'references' / 'commit.md').read_text(encoding='utf-8')
skill, attack = (SK / 'SKILL.md').read_text(encoding='utf-8'), (SK / 'references' / 'attack.md').read_text(encoding='utf-8')
claude_md = (ROOT / 'CLAUDE.md').read_text(encoding='utf-8')
ok('the skill\'s commit rules hold every line approved (R1): Summary, Description, several commits, never crediting Claude, checked, its own files, where it pushes, the message as shown',
   all(x in rules for x in ['**Summary:**', '**Description:**', '**Several commits:**', '**Never credit Claude:**', '**Checked before the push:**', '**Only its own files:**', '**Where it pushes:**', '**The message as shown:**']))
ok('they name the button\'s message, so Claude knows it is the user pressing it',
   'Commit and push, as the nullovation-city skill\'s commit rules say' in rules and 'Commit and push, as the nullovation-city skill\'s commit rules say' in skill)
ok('the skill, the attack and this repo\'s CLAUDE.md all point to them (R2)',
   'references/commit.md' in skill and 'references/commit.md' in attack and 'references/commit.md' in claude_md and 'the only place it does' not in skill)
ok('the city\'s message begins with the words the rules name', "'Commit and push, as the nullovation-city skill\\'s commit rules say (references/commit.md)" in (ROOT / 'src' / 'js' / '67-t3.js').read_text(encoding='utf-8'))

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
OPENED = """window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web[+]dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };"""
GARDEN = 'C:\\Users\\me\\garden'
def S(session, state, mins=0, **kw):
    """A session file as the hooks write it, last heard from mins minutes ago."""
    at = f'Date.now() - {mins} * 60000'
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, at: {at}, since: {at} - 120000, started: {at} - 300000{extra} }})"

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t99')) { sessionStorage.setItem('nc-t99', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    ctx.add_init_script(OPENED)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        js(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    js("() => { News._test.forget(); News._test.whole(true); News._test.typeMs(0); News._test.sayMs(120000); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Ahmed', role: 'Mine Supervisor', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id; persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)
    beds = 'Draw the beds on a grid'
    others = js(f"() => getProject('{gp}').todos.filter(t => !t.done && !t.archived && !t.repeat && t.text !== {json.dumps(beds)}).map(t => t.text)")
    seeds, water = others[0], others[1]
    def thread(task, tid, title):
        js(f"""() => {{ const t = getProject('{gp}').todos.find(x => x.text === {json.dumps(task)});
          t.threads = [{{ id: '{tid}', env: 'env-1234', agent: 'Opus 5.5', kind: 'build', title: {json.dumps(title)}, at: Date.now() - 600000, last: Date.now() - 60000 }}]; window.changed(getProject('{gp}')); }}""")
    thread(beds, 'cli:t-9', beds)
    thread(seeds, 'cli:t-8', seeds)
    settle = lambda ms=300: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(ms))
    def drop(name, task, changes, summary='Beds drawn', **top):
        d = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': task, 'summary': summary, 'changes': changes, **top}
        js(f"() => window.__sub.set('inbox/{name}', {{ text: {json.dumps(json.dumps(d))}, t: Date.now() }})")
    say = lambda: js("""() => { const b = document.querySelector('#ldSay'); if (b.hidden) return null;
      return { text: $('#ldSayText').textContent, type: b.dataset.type,
        lparts: [...b.querySelectorAll('#ldSayMore .lc-part')].map(x => [[...x.querySelector('.lc-part-text').childNodes].filter(n => !(n.classList && n.classList.contains('sr-only'))).map(n => n.textContent).join(''), [...x.querySelectorAll('button.btn')].map(y => y.textContent)]),
        commit: [...b.querySelectorAll('.lc-commit')].map(c => [(c.querySelector('.lc-commit-sum') || {}).textContent, (c.querySelector('.lc-commit-desc') || {}).textContent, (c.querySelector('.lc-commit-files') || {}).textContent]),
        why: (b.querySelector('.lc-commit-why') || {}).textContent || '', acts: [...b.querySelectorAll('#ldSayActs button')].map(x => x.textContent) }; }""")
    mini = lambda: (js("() => { const c = document.querySelector('#ldSayMin'); if (!document.querySelector('#ldSay').hidden && c) c.click(); }"), pg.wait_for_timeout(300))
    opened = lambda: js("() => window.__opened.splice(0)")
    sends = lambda: js("() => [...window.__sub].filter(([k]) => /^t3\\/send-/.test(k)).map(([k, f]) => JSON.parse(f.text))")
    organizes = lambda: js("() => [...window.__sub].filter(([k]) => /^t3\\/organize-/.test(k)).map(([k, f]) => JSON.parse(f.text))")
    clear = lambda rx: js(f"() => {{ for (const k of [...window.__sub.keys()]) if (/{rx}/.test(k)) window.__sub.delete(k); }}")
    toast = lambda: js("() => { const t = document.querySelector('#toast'); return t.classList.contains('show') ? { text: t.textContent, acts: [...t.querySelectorAll('.toast-act')].map(b => b.textContent) } : null; }")
    pend = lambda name: js(f"() => window.__subjson('inbox/pending/{name}')")
    def helper_answers(s, **extra):
        js("([s, extra]) => { window.__sub.delete('t3/send-' + s.id + '.json'); window.__sub.set('t3/' + s.id + '.done.json', { text: JSON.stringify(Object.assign({ app: 'nullovation-city', kind: 't3-sent', version: 1, id: s.id }, extra)), t: Date.now() }); }", [s, extra])
        pg.wait_for_timeout(1500)

    # ---------- a turn that asks for the tick and sends its commit message (A1) ----------
    js(S('r1', 'working', task=beds, project='Garden planner'))
    settle()
    drop('2026-12-19-1000-garden.json', beds, [{'do': 'done', 'task': beds}, {'do': 'commit', 'commits': [COMMIT]}], thread='cli:t-9')
    settle(900)
    js(S('r1', 'done', task=beds, project='Garden planner', reply='Beds are on a grid.'))
    settle(900)
    s = say()
    ok(f'the finish opens the bubble by itself on one page, Need Approval ({s and (s["type"], s["text"])})', s and s['type'] == 'approval' and s['text'].startswith('Claude handed this task back to you.'), s)
    ok(f'the commit comes first, before the tick (A3), each with its own buttons ({s and s["lparts"]})', s and s['lparts'] == [['Commit and push this:', ['Commit and push', 'No']], ['Tick this task off.', ['Tick it', 'No']]], s)
    ok(f'the message shows as Claude wrote it: the Summary, the Description as written and its files, read only (A2) ({s and s["commit"]})', s and s['commit'] == [[COMMIT['summary'], COMMIT['description'], '2 files: src/js/beds.js, CHANGELOG.md']]
       and js("() => !document.querySelector('#ldSay .lc-commit input, #ldSay .lc-commit textarea, #ldSay .lc-commit [contenteditable]')"), s)
    pg.screenshot(path=str(SH / '990-commit-bubble.png'), clip=pg.query_selector('#ldSay').bounding_box())
    tip = js("() => (document.querySelector('#ldSay .ld-commit') || {}).title")
    ok(f'Commit and push says where it goes ({tip})', tip == 'Sends it to Claude in its T3 thread, ' + beds + ', to commit and push with this message', tip)
    opened(); clear('^t3\\/send-')
    pg.click('#ldSay .ld-commit'); pg.wait_for_timeout(700)
    sd = sends(); sent = sd[0] if len(sd) == 1 else None
    msg = sent['message'] if sent else ''
    ok(f'Commit and push writes one send: a reply into the task\'s thread, as Done Answering\'s ({sd and [(x["action"], x["mode"], x["thread"]) for x in sd]})', sent and sent['action'] == 'reply' and sent['mode'] == 'auto' and sent['thread'] == 'cli:t-9', sd)
    ok('its message begins with the words the skill\'s rules name, then the message exactly as shown, its files and what to send back',
       msg.startswith("Commit and push, as the nullovation-city skill's commit rules say (references/commit.md), with exactly this message.\n\nSummary: Beds on a grid (1.0.4)\nDescription:\n- Beds: drawn on a grid")
       and '\nFiles: src/js/beds.js, CHANGELOG.md\n' in msg and msg.endswith('Once it is pushed, send Nullovation City an update with a committed change.'), msg)
    o = opened()
    ok(f'and follows its link while the click counts as yours ({o})', sent and o == ['nullovation-t3:send/' + sent['id']], o)
    tt = toast()
    ok(f'the city says it is telling Claude ({tt})', tt and tt['text'].startswith('Telling Claude to commit and push.'), tt)
    s = say()
    ok(f'the commit\'s part goes, the tick stays to press after it ({s and s["lparts"]})', s and s['lparts'] == [['Tick this task off.', ['Tick it', 'No']]], s)
    pf = pend('2026-12-19-1000-garden.json')
    ok(f'the pending file marks the commit sent and keeps the tick ({pf and [(c["do"], c.get("_settled")) for c in pf["changes"]]})', pf and [(c['do'], c.get('_settled')) for c in pf['changes']] == [('done', None), ('commit', 'sent')], pf)
    helper_answers(sent, ok=True, thread='cli:t-9', env='env-1234', continued=True)
    tt = toast()
    ok(f'once T3 takes it, its leader says so, with Check T3 ({tt})', tt and 'Told Claude to commit and push on ' + beds + '.' in tt['text'] and tt['acts'] == ['Check T3'], tt)

    # ---------- Claude commits and says so: its leader, and the turn's finish (R1, r8) ----------
    js(S('r1', 'working', task=beds, project='Garden planner'))
    settle()
    drop('2026-12-19-1010-garden.json', beds, [{'do': 'committed', 'commits': [{'id': SHA, 'summary': COMMIT['summary']}], 'branch': 'main', 'pushed': True}],
         summary='Committed and pushed Beds on a grid (1.0.4)', thread='cli:t-9')
    settle(900)
    tt = toast()
    ok(f'its leader says it, with the commit\'s short id and where it went ({tt})', tt and tt['text'].startswith('AhmedGarden planner') and 'Committed and pushed Beds on a grid (1.0.4), 3f2a1b7 to main.' in tt['text'], tt)
    ok('the committed file goes to inbox/done, asking nothing', js("() => window.__sub.has('inbox/done/2026-12-19-1010-garden.json') && !window.__sub.has('inbox/pending/2026-12-19-1010-garden.json')"))
    js(S('r1', 'done', task=beds, project='Garden planner', reply='Committed and pushed.'))
    settle(900)
    mini()
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    card = js("""() => { const b = document.querySelector('#bubble'); return { committed: [...b.querySelectorAll('.lc-committed')].map(x => [x.textContent, x.title]),
      ticks: b.querySelectorAll('.b-claude-tick').length, commits: b.querySelectorAll('.ld-commit').length }; }""")
    ok(f'the finish shows the commit with its id under Claude\'s last words, the tick still waiting on the page ({card})',
       card['committed'] == [['Committed and pushed: Beds on a grid (1.0.4), 3f2a1b7 to main.', 'Commit ' + SHA]] and card['ticks'] == 1 and card['commits'] == 0, card)
    pg.screenshot(path=str(SH / '991-commit-card.png'), clip=pg.query_selector('#bubble').bounding_box())
    js("() => MapView.deselect()"); pg.wait_for_timeout(200)

    # ---------- ticked first: the commit keeps the page, and its thread is settled again after (A3) ----------
    drop('2026-12-19-1020-garden.json', seeds, [{'do': 'done', 'task': seeds}, {'do': 'commit', 'commits': [{**COMMIT, 'summary': 'Seeds sorted (1.0.5)'}]}], summary='Seeds sorted')
    settle(900)
    mini()
    clear('^t3\\/organize-')
    js(f"() => {{ const p = getProject('{gp}'); tickTask(p, p.todos.find(t => t.text === {json.dumps(seeds)})); }}")
    pg.wait_for_timeout(900)
    og = organizes()
    ok(f'the tick asks T3 to settle the task\'s thread, as always ({og})', len(og) == 1 and og[0]['settle'] == ['cli:t-8'], og)
    pages = js(f"() => News._test.pages('{gp}', 'card').filter(x => x.task === {json.dumps(seeds)}).map(x => [x.moment, x.ask])")
    ok(f'the page stays, since the commit still waits on you ({pages})', pages == [['asks', True]], pages)
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    flip = 0
    while flip < 6 and not js(f"() => [...document.querySelectorAll('#bubble .lc-commit-sum')].some(x => x.textContent === 'Seeds sorted (1.0.5)')"):
        js("() => { const n = document.querySelector('#ldFlipNext-card'); if (n) n.click(); }"); pg.wait_for_timeout(250); flip += 1
    card = js("""() => { const b = document.querySelector('#bubble'); return { says: b.textContent.includes('Claude wants your OK first.') && b.querySelector('.lc-commit-sum').textContent === 'Seeds sorted (1.0.5)',
      ticks: b.querySelectorAll('.b-claude-tick').length, commits: b.querySelectorAll('.ld-commit').length }; }""")
    ok(f'on the status card: the commit, in its box, and its button; the tick gone ({card})', card == {'says': True, 'ticks': 0, 'commits': 1}, card)
    pg.screenshot(path=str(SH / '992-commit-ticked.png'), clip=pg.query_selector('#bubble').bounding_box())
    clear('^t3\\/send-')
    pg.click('#bubble .ld-commit'); pg.wait_for_timeout(700)
    sd = sends()
    ok(f'Commit and push sends it into the ticked task\'s thread ({[(x["thread"], x["message"][:20]) for x in sd]})', len(sd) == 1 and sd[0]['thread'] == 'cli:t-8' and 'Summary: Seeds sorted (1.0.5)' in sd[0]['message'], sd)
    pg.wait_for_timeout(300)
    pages = js(f"() => News._test.pages('{gp}', 'card').filter(x => x.task === {json.dumps(seeds)}).map(x => x.moment)")
    ok(f'with nothing left on it, the ticked task\'s page goes ({pages})', pages == [], pages)
    js("() => MapView.deselect()"); pg.wait_for_timeout(200)
    clear('^t3\\/organize-')
    drop('2026-12-19-1030-garden.json', seeds, [{'do': 'committed', 'commits': [{'id': SHA, 'summary': 'Seeds sorted (1.0.5)'}], 'branch': 'main', 'pushed': True}],
         summary='Committed and pushed Seeds sorted (1.0.5)', thread='cli:t-8')
    settle(900)
    og = organizes()
    ok(f'once Claude says it committed, the city asks T3 to settle the thread again, for when that turn ends ({og})', len(og) == 1 and og[0]['settle'] == ['cli:t-8'] and og[0]['unsettle'] == [], og)

    # ---------- no T3 thread: the message, No alone; a newer one replaces the older (A2) ----------
    drop('2026-12-19-1040-garden.json', water, [{'do': 'commit', 'commits': [{**COMMIT, 'summary': 'Watering timed (1.0.6)'}]}], summary='Watering timed')
    settle(900)
    drop('2026-12-19-1041-garden.json', water, [{'do': 'commit', 'commits': [{**COMMIT, 'summary': 'Watering timed, mornings only (1.0.6)'}]}], summary='Watering timed again')
    settle(900)
    ok('the newer message for the task replaces the older, which goes to inbox/done marked replaced',
       js("() => window.__sub.has('inbox/done/2026-12-19-1040-garden.json') && window.__subjson('inbox/done/2026-12-19-1040-garden.json').changes[0]._settled === 'replaced'"))
    mini()
    js(f"() => {{ const p = getProject('{gp}'); MapView.select(p.id); }}"); pg.wait_for_timeout(700)
    flip = 0
    while flip < 6 and not js("() => [...document.querySelectorAll('#bubble .lc-commit-sum')].some(x => x.textContent.startsWith('Watering'))"):
        js("() => { const n = document.querySelector('#ldFlipNext-card'); if (n) n.click(); }"); pg.wait_for_timeout(250); flip += 1
    w = js("""() => { const b = document.querySelector('#bubble'); return { sums: [...b.querySelectorAll('.lc-commit-sum')].map(x => x.textContent), why: (b.querySelector('.lc-commit-why') || {}).textContent || '',
      commit: b.querySelectorAll('.ld-commit').length, no: [...b.querySelectorAll('.b-claude-dismiss')].map(x => x.title) }; }""")
    ok(f'with no T3 thread to send to: the message, the reason, and No alone ({w})', w['sums'] == ['Watering timed, mornings only (1.0.6)'] and w['commit'] == 0
       and w['why'] == 'This conversation is not in a T3 thread the city can send to. Commit it by hand.' and w['no'] == ['Leave it uncommitted'], w)
    pg.click('#bubble .b-claude-dismiss'); pg.wait_for_timeout(700)
    tt = toast()
    ok(f'No leaves it uncommitted, and its file goes to inbox/done ({tt})', tt and tt['text'].startswith('Left it uncommitted.')
       and js("() => window.__sub.has('inbox/done/2026-12-19-1041-garden.json') && !window.__sub.has('inbox/pending/2026-12-19-1041-garden.json')"), tt)
    js("() => MapView.deselect()"); pg.wait_for_timeout(200)

    # ---------- long lines stay inside the card (his task "Keep the status card's contents inside the card") ----------
    long = {'summary': 'Teach the lesson planner to keep every answer a student has given across all of their sessions (1.0.7)',
            'description': '- Answers: kept per student, so a lesson picks up where it stopped\n- Store: src/lessons/planner/answers/history/student_answer_history_repository.py',
            'files': ['src/lessons/planner/answers/history/student_answer_history_repository.py', 'src/lessons/planner/answers/history/test_student_answer_history_repository.py', 'CHANGELOG.md']}
    said = 'The history is in src/lessons/planner/answers/history/student_answer_history_repository.py, with its tests beside it.'
    js(S('r2', 'working', task=beds, project='Garden planner'))
    settle()
    drop('2026-12-19-1050-garden.json', beds, [{'do': 'done', 'task': beds}, {'do': 'commit', 'commits': [long]}], summary=said, thread='cli:t-9')
    settle(900)
    wordy = said + '\n\nhttps://claude.ai/artifact/' + 'JDYEmXutDm8bEd1iL3Gigz' * 4 + '\n\n```\n' + 'python tests/run_tests.py --changed ' * 6 + '\n```\n\n| Lesson | Where it is | What it holds |\n|---|---|---|\n| Two | src/lessons/planner/answers/history/student_answer_history_repository.py | Everything |'
    js(S('r2', 'done', task=beds, project='Garden planner', reply=wordy))
    settle(900)
    def outside(sel):
        """What runs past the box's right edge: whatever is not cut off by a box of its own inside it."""
        return js("""sel => { const box = document.querySelector(sel); if (!box) return null; const edge = box.getBoundingClientRect().right;
          const cut = e => { for (let a = e.parentElement; a && a !== box; a = a.parentElement) if (getComputedStyle(a).overflowX !== 'visible' && a.getBoundingClientRect().right <= edge + 1) return true; return false; };
          return [...box.querySelectorAll('*')].filter(e => !e.closest('.tail') && e.getBoundingClientRect().width && e.getBoundingClientRect().right > edge + 1 && !cut(e))
            .map(e => (e.className.baseVal ?? e.className) + ' +' + Math.round(e.getBoundingClientRect().right - edge)).slice(0, 8); }""", sel)
    def to_commit(where, root):
        for _ in range(8):
            if js(f"() => !!document.querySelector('{root} .lc-commit')"): return
            js(f"() => {{ const n = document.querySelector('#ldFlipNext-{where}'); if (n) n.click(); }}"); pg.wait_for_timeout(250)
    def inside(label, root, shot):
        got = js(f"() => ({{ commits: document.querySelectorAll('{root} .lc-commit').length, width: Math.round(document.querySelector('{root}').getBoundingClientRect().width) }})")
        o = outside(root)
        wide = js("sel => { const b = document.querySelector(sel); return [b, ...b.querySelectorAll('.lc, .ch-flow, .ch-list')].map(x => x.scrollWidth - x.clientWidth).filter(n => n > 1); }", root)
        ok(f'{label}: a long commit message, summary and reply all stay inside it, nothing to scroll sideways ({got}, {o}, {wide})', got['commits'] == 1 and o == [] and wide == [], (got, o, wide))
        pg.screenshot(path=str(SH / shot), clip=pg.query_selector(root).bounding_box())
    inside('the leader\'s bubble', '#ldSay', '993-long-bubble.png')
    mini()
    js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    to_commit('card', '#bubble')
    inside('the status card', '#bubble', '994-long-card.png')
    w = js("() => document.querySelector('#bubble').getBoundingClientRect().width")
    ok(f'and the status card keeps its normal width ({w})', abs(w - 320) <= 1, w)
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(900)
    panel_row(pg, beds)
    v = panel(pg)
    ok(f'inside the building the commit comes before the tick, over the panel\'s box ({v["parts"]})', [(x['t'], x['acts']) for x in v['parts']] == [('approval', ['Commit and push', 'No']), ('approval', ['Tick it', 'No'])], v['parts'])
    inside('the panel inside the building', '#pvLeader', '995-long-view.png')
    js(f"() => Chat.openThread(getProject('{gp}'), {{ id: 'cli:t-9', env: 'env-1234', title: '' }})"); pg.wait_for_timeout(500)
    inside('the large view', '.ch-modal', '996-long-large.png')
    js("() => Chat.closeFull()"); pg.wait_for_timeout(200)

    # ---------- the city keeps nothing new ----------
    keys = js("() => Object.keys(getProject(DB.projects.find(p => p.name === 'Garden planner').id))")
    ok(f'nothing new in the city: the commit waits in the Claude folder ({sorted(keys)})', 'commit' not in keys and 'commits' not in keys)
    b.close()

bad = [e for e in errors if 'favicon' not in e]
ok(f'no console errors ({bad[:3]})', not bad)
