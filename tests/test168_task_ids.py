"""Pass 168: a task is found by its id, not by its name (his task "Find a task by its id, not by its name, when Claude
updates the city": "One missing full stop, or a task I rename while Claude works on it, and the city can't find it").

Everything Claude gets about a task carries its id: the task's copy, the city's summary, the analysis and the one-click
attack's lists, and the watcher's messages about a merge. Claude sends it back as taskId, and the city finds the task by
it in one place (findTask), the name only a backup. The hooks keep the id from the copy, so a session is its task's
whatever the task is called by then. The skill's checker reads the city's summary and refuses a task or a project the
city does not have, and sends the update with each task's id written in. What an attack's merge conversation asks about
a task then always lands in the task's own conversation.

An id that was given is never written over: a ticked or archived copy of a repeating task keeps its own, and never
hands its tick or its note to the open copy of the same title.

His task "Let an update through when the city's summary is old": the city writes the summary only while it is open, so
once it is old the checker only warns of an id it does not have, a task added since on the phone perhaps, and the city
keeps that update in its inbox until Sync has caught up.

The checker and the hooks run in a home folder made for the pass; the city opens with a Claude folder held in memory, as
in test24."""
import importlib.util, json, os, pathlib, subprocess, sys, time
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SKILLS, DATA, TEST_CITY, open_settings, close_settings, work_dir, until, large

errors = []
def ok(label, cond, info=''): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond else f' :: {info}'))

# ---------- the skill's checker, with a city to read ----------
CHECK = SKILLS / 'nullovation-city' / 'scripts' / 'check_plan.py'
work = pathlib.Path(work_dir(prefix='nc-t168-', dir=str(DATA)))
home, city = work / 'home', work / 'Claude'
(home / '.claude').mkdir(parents=True); (city / 'city').mkdir(parents=True); (city / 'inbox' / 'done').mkdir(parents=True)
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(city)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), PYTHONUTF8='1')
BEDS, SAVE, SEEDS = 'Draw the beds on a grid.', 'Save a plan as a file', 'Plant the seeds'
def summary(projects=None):
    (city / 'city' / 'summary.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'city-summary', 'version': 1, 'projects': projects or [{'name': 'Garden planner', 'milestones': [
        {'name': 'Beds', 'open': [{'id': 't_beds', 'task': BEDS}, {'id': 't_save', 'task': SAVE}], 'waiting': [{'id': 't_water', 'task': 'Water the beds', 'repeat': 'every day', 'back': '2027-01-02'}], 'done': [SEEDS]}]}]}), encoding='utf-8')
summary()
def check(changes, send=False, project='Garden planner', **top):
    f = work / '2027-01-01-1200-garden.json'
    f.write_text(json.dumps({'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': project, 'summary': 'An update', 'changes': changes, **top}), encoding='utf-8')
    r = subprocess.run([sys.executable, str(CHECK)] + (['--send'] if send else []) + [str(f)], env=env, capture_output=True, text=True, encoding='utf-8', timeout=60)
    return r.returncode, r.stdout
def sent():
    """The updates in the inbox, taken out of it as the city takes them."""
    out = []
    for f in sorted((city / 'inbox').glob('*.json')):
        out.append(json.loads(f.read_text(encoding='utf-8'))); f.unlink()
    return out
tick = lambda **x: [{'do': 'done', **x}]
rc, out = check(tick(task=BEDS, taskId='t_beds'), task=BEDS, taskId='t_beds')
ok('the checker takes a task named by its id, with its title', rc == 0 and 'ERROR' not in out, out)
rc, out = check(tick(task='Draw the beds on a grid', taskId='t_beds'))
ok('one whose title is a full stop short is still that task, by its id', rc == 0 and 'ERROR' not in out, out)
rc, out = check(tick(task='Draw the beds on a grid'), send=True)
ok('by its title alone, a full stop short, the city has no such task: refused, and nothing sent', rc == 1 and out.count('ERROR:') == 1 and not sent(), out)
rc, out = check(tick(task='Draw every bed on a hex grid', taskId='t_gone'), send=True)
ok('and so is an id with a title the city has neither of', rc == 1 and 'ERROR' in out and not sent(), out)
rc, out = check(tick(task=BEDS.upper()), send=True, task=BEDS.upper())
got = sent()
ok('a title alone, any case, is the backup: sent, with the task\'s id written in for the city', rc == 0 and len(got) == 1 and got[0]['taskId'] == 't_beds' and got[0]['changes'][0]['taskId'] == 't_beds'
   and got[0]['changes'][0]['task'] == BEDS.upper(), (out, got))
rc, out = check(tick(task='t_save'), send=True)
got = sent()
ok('an id written where the title goes is its id, sent with the title beside it', rc == 0 and got and got[0]['changes'][0] == {'do': 'done', 'task': SAVE, 'taskId': 't_save'}, (out, got))
rc, out = check(tick(taskId='t_save'), send=True)
got = sent()
ok('and an id with no title at all', rc == 0 and got and got[0]['changes'][0] == {'do': 'done', 'task': SAVE, 'taskId': 't_save'}, (out, got))
rc, out = check(tick(task=SAVE, taskId='t_wrong'), send=True)
got = sent()
ok('an id the summary does not have is sent as it is given, for the city to find', rc == 0 and got and got[0]['changes'][0]['taskId'] == 't_wrong', (out, got))
TURN = 'Turn the compost'                                     # a repeat's copies: the one ticked has no id in the summary, the newer one is open
for where, done in (('ticked', [TURN]), ('in the archive', [])):
    summary([{'name': 'Garden planner', 'milestones': [{'name': 'Beds', 'open': [{'id': 't_new', 'task': TURN}], 'done': done}]}])
    rc, out = check(tick(task=TURN, taskId='t_old') + [{'do': 'add-note', 'kind': 'decision', 'task': TURN, 'taskId': 't_old', 'title': 'Important decisions', 'text': '1. x'}],
                    send=True, task=TURN, taskId='t_old')
    got = sent()
    ok(f'a copy {where} keeps its id on the update, its tick and its note, never the open copy\'s', rc == 0 and len(got) == 1
       and [got[0].get('taskId'), *(c.get('taskId') for c in got[0]['changes'])] == ['t_old'] * 3, (out, got))
rc, out = check([{'do': 'attack-groups', 'groups': [{'name': 'A', 'tasks': [{'task': TURN, 'taskId': 't_old'}]}]}], send=True)
got = sent()
ok('and so on a wave', rc == 0 and got and got[0]['changes'][0]['groups'][0]['tasks'][0]['taskId'] == 't_old', (out, got))
summary()
rc, out = check([{'do': 'edit-description', 'task': SEEDS, 'description': 'Plant them in rows.'}])
ok('a ticked task is known by its title: its description can be written', rc == 0 and 'ERROR' not in out, out)
rc, out = check(tick(task=SEEDS))
ok('ticking it again is only warned about', rc == 0 and out.count('WARNING:') == 1, out)
rc, out = check(tick(task='Water the beds'))
ok('a repeat that waits for its date is a task the city has', rc == 0, out)
rc, out = check([{'do': 'add-note', 'kind': 'decision', 'task': 'No such task', 'title': 'Important decisions', 'text': '1. x'}])
ok('a note for a task the city does not have is refused', rc == 1 and 'ERROR' in out, out)
rc, out = check([{'do': 'add-note', 'kind': 'decision', 'taskId': 't_beds', 'title': 'Important decisions', 'text': '1. x'},
                 {'do': 'add-note', 'kind': 'decision', 'task': BEDS, 'title': 'Important decisions', 'text': '2. y'}])
ok('two decision notes for one task, one by its id and one by its title, are still two for one task', rc == 1 and out.count('ERROR:') == 1, out)
rc, out = check([{'do': 'add-round', 'task': 'Not there', 'file': 'x-round1.json'}], task='Nor this one')
ok('the update\'s own task and a round\'s are checked too', rc == 1 and out.count('ERROR:') == 2, out)
rc, out = check(tick(taskId=7))
ok('an id that is no id is refused', rc == 1 and '"taskId"' in out, out)
NEW = 'Mulch the paths'
rc, out = check([{'do': 'add-tasks', 'tasks': [{'text': NEW, 'description': 'Mulch them before the frost.'}]}, {'do': 'add-round', 'task': NEW, 'file': 'mulch-round1.json'}])
ok('a task the update adds can be named in it at once', rc == 0 and 'ERROR' not in out, out)
rc, out = check([{'do': 'add-round', 'task': NEW, 'file': 'mulch-round1.json'}])
ok('alone, it is a task the city does not have', rc == 1, out)
for where in ('inbox', 'inbox/done'):
    f = city / where / '2027-01-01-1159-garden.json'
    f.write_text(json.dumps({'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'garden planner', 'summary': 's', 'changes': [{'do': 'add-tasks', 'tasks': [{'text': NEW, 'description': 'd'}]}]}), encoding='utf-8')
    rc, out = check([{'do': 'add-round', 'task': NEW, 'file': 'mulch-round1.json'}])
    ok(f'unless an update sent since the summary was written added it ({where})', rc == 0, out)
    f.unlink()
rc, out = check(tick(task=BEDS, taskId='t_beds'), send=True, project='Garden planer')
ok('a project the city does not have is refused, and nothing sent', rc == 1 and 'ERROR' in out and not sent(), out)
g = lambda name, *tasks: {'name': name, **({} if name == 'A' else {'needs': 'It is built on it.'}), 'tasks': list(tasks)}
rc, out = check([{'do': 'attack-groups', 'groups': [g('A', {'task': 'Draw the beds on a grid', 'taskId': 't_beds'}), g('B', {'taskId': 't_save', 'task': SAVE, 'after': ['t_beds'], 'why': 'it saves them'})]}], send=True)
got = sent()
ok('waves take each task by its id, a title a letter off, and what it waits for by id', rc == 0 and got and [t['taskId'] for w in got[0]['changes'][0]['groups'] for t in w['tasks']] == ['t_beds', 't_save'], (out, got))
rc, out = check([{'do': 'attack-groups', 'groups': [g('A', {'task': BEDS}), g('B', {'task': SAVE, 'after': ['t_beds'], 'why': 'it saves them'})]}])
ok('a wait by id meets a task placed by its title', rc == 0, out)
rc, out = check([{'do': 'attack-groups', 'groups': [g('A', {'task': BEDS, 'taskId': 't_beds'}), g('B', {'task': BEDS.lower()})]}])
ok('one task named two ways is still in two waves', rc == 1 and 'ERROR' in out, out)
R = lambda *w, **kw: {'do': 'attack-groups', 'groups': [g('A', {'task': BEDS, 'taskId': 't_beds', **({'review': w[0]} if w else {})})], **kw}
rc, out = check([R({'on': True, 'why': 'every plan stands on it'}, final={'on': False, 'why': 'one task, looked at already'})], send=True); got = sent()
ok('what is worth a second look goes with each task, and once for it all', rc == 0 and got and got[0]['changes'][0]['groups'][0]['tasks'][0]['review'] == {'on': True, 'why': 'every plan stands on it'} and got[0]['changes'][0]['final']['on'] is False, (out, got))
bad = [check([R(x)])[0] for x in (True, {'on': 'yes', 'why': 'x'}, {'on': True})] + [check([R(final={'on': True, 'why': ' '})])[0]]
ok('said with a yes or a no, and why, or it is refused', bad == [1, 1, 1, 1], bad)
rc, out = check([{'do': 'attack-groups', 'groups': [g('A', {'task': 'A task of another building', 'taskId': 't_else'})]}])
ok('and one the city does not have is refused', rc == 1 and 'ERROR' in out, out)
# ---------- a summary from a while ago: the city is closed, and a task was added on the phone ----------
def aged(minutes):
    summary(); t = time.time() - minutes * 60
    os.utime(city / 'city' / 'summary.json', (t, t))
aged(3)
rc, out = check(tick(task='Fix the gate', taskId='t_phone'), send=True)
ok('with a summary a few minutes old, an id it does not have is still refused', rc == 1 and 'ERROR' in out and not sent(), out)
aged(180)
rc, out = check(tick(task='Fix the gate', taskId='t_phone'), send=True, task='Fix the gate', taskId='t_phone')
got = sent()
ok('once it is old, the id is only warned of, once, and the update sent as written', rc == 0 and out.count('WARNING:') == 1 and 't_phone' in out and got
   and got[0]['taskId'] == 't_phone' and got[0]['changes'][0] == {'do': 'done', 'task': 'Fix the gate', 'taskId': 't_phone'}, (out, got))
rc, out = check([{'do': 'add-round', 'taskId': 't_phone', 'file': 'gate-round1.json'}, {'do': 'add-note', 'kind': 'mocks', 'taskId': 't_phone', 'title': 'Mocks', 'text': '1. gate-mock.html'}], send=True)
got = sent()
ok('a round and a task\'s note for it go too', rc == 0 and got and [c['taskId'] for c in got[0]['changes']] == ['t_phone', 't_phone'], (out, got))
rc, out = check(tick(task=SAVE, taskId='t_phone'), send=True)
got = sent()
ok('another task of the same title never takes the id\'s place', rc == 0 and got and got[0]['changes'][0]['taskId'] == 't_phone', (out, got))
rc, out = check(tick(task=BEDS), send=True)
got = sent()
ok('a task the old summary has still gets its id written in, with no warning', rc == 0 and 'WARNING:' not in out and got and got[0]['changes'][0]['taskId'] == 't_beds', (out, got))
rc, out = check(tick(task='Fix the gate'), send=True)
ok('a title alone that it does not have is refused, however old', rc == 1 and 'ERROR' in out and not sent(), out)
rc, out = check(tick(taskId='t_phone'), send=True, project='Garden planer')
ok('and so is a project it does not have', rc == 1 and 'ERROR' in out and not sent(), out)
summary()

(city / 'city' / 'summary.json').unlink()
rc, out = check(tick(task='Anything at all', taskId='t_any'), project='Any project')
ok('with no summary to read, nothing is refused for not being there', rc == 0, out)
(home / '.claude' / 'nullovation-city.json').unlink()
rc, out = check([{'do': 'attack-groups', 'groups': [g('A', {'task': 'One', 'taskId': 't_1'}), g('B', {'task': 'Two', 'after': ['t_1'], 'why': 'x'})]}])
ok('and a row that gives both ties its id to its title, so a wait by id is still met', rc == 0, out)


# ---------- the watcher: its messages about a task give its id, and it reads the summary by it ----------
HELPER = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
spec = importlib.util.spec_from_file_location('t3links_168', HELPER); t3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(t3)
run = {'project': 'Garden planner', 'base': 'main', 'folder': str(work), 'tasks': {}}
t = {'key': 'beds', 'id': 't_beds', 'title': BEDS, 'branch': 'attack/beds'}
m = t3.merge_prompt(run, t, 'beds', city / 't3' / 'a')
ok('the merge is told the task\'s id beside its title', any(x.endswith(' t_beds') for x in m.splitlines()) and any(x.endswith(' ' + BEDS) for x in m.splitlines()), m)
m = t3.merge_prompt(run, {**t, 'id': ''}, 'beds', city / 't3' / 'a')
ok('a record from before tasks had an id has no such line', not any('t_beds' in x for x in m.splitlines()), m)
summary()
says = t3.CitySays(city, 'Garden planner')
ok('a task renamed since its wave was set up is still open, by its id', says.open({'id': 't_beds', 'title': 'Its old name'}) is not None and not says.gone({'id': 't_beds', 'title': 'Its old name'}))
ok('a repeat that waits is not open, and one whose id the summary no longer has is gone', says.gone({'id': 't_water', 'title': 'x'}) and says.gone({'id': 't_ticked', 'title': BEDS}) and says.open({'id': 't_ticked', 'title': BEDS}) is None)
ok('with no id, by its title, as before', says.open({'title': SAVE}) is not None and says.gone({'title': SEEDS}) and not says.gone({'title': 'Never heard of'}))
summary([{'name': 'Garden planner', 'milestones': [{'name': 'Beds', 'open': [{'task': BEDS}], 'done': [SEEDS]}]}])
says = t3.CitySays(city, 'Garden planner')
ok('a summary from before ids is read by title', says.open({'id': 't_beds', 'title': BEDS}) is not None and says.gone({'id': 't_x', 'title': SEEDS}) and not says.gone({'id': 't_x', 'title': 'Never heard of'}))

# ---------- the hooks keep the id a copy gives ----------
HOOK = ROOT / 'src' / 'setup' / 'nullovation-claude-status.py'
folder = work / 'Hooks'
def hook(sid, prompt):
    subprocess.run([sys.executable, str(HOOK), 'hook', 'working', str(folder)], input=json.dumps({'session_id': sid, 'cwd': 'C:\\Users\\me\\garden', 'hook_event_name': 'UserPromptSubmit', 'prompt': prompt}).encode('utf-8'), env=env, capture_output=True, timeout=60)
    f = folder / (sid + '.json')
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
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
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t168')) { sessionStorage.setItem('nc-t168', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    js("() => { News._test.forget(); News._test.typeMs(0); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T = {'a': 'Sow the seeds in trays.', 'b': 'Put the watering on a timer', 'c': 'Label every bed', 'd': 'Count the seed packets'}
    js(f"""T => {{ const p = getProject('{gp}'), m = p.milestones[0].id;
      p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      const l = blankLeader({{ name: 'Ahmed', role: 'Mine Supervisor', color: '#7FD6B5' }}); DB.leaders.push(l); p.leader = l.id;
      for (const k of Object.keys(T)) p.todos.push({{ id: 't_' + k + '168', text: T[k], description: '', done: false, doneAt: null, due: null, milestoneId: m,
        ...(k === 'a' ? {{ threads: [{{ id: 'mcp:a-1', env: 'env-1234', agent: 'Opus 5.5', kind: 'build', title: T[k], at: Date.now() - 3600000, last: Date.now() - 3600000 }}] }} : {{}}) }});
      persistNow(); }}""", T)
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    js("() => { window.__cmark = true; }")
    close_settings(pg)
    ID = {k: f't_{k}168' for k in T}
    task = lambda k: js(f"() => {{ const t = getProject('{gp}').todos.find(t => t.id === '{ID[k]}'); return t && {{ text: t.text, done: !!t.done, notes: (t.notes || []).map(n => n.title), desc: t.description }}; }}")
    rename = lambda k, text: js(f"() => {{ const p = getProject('{gp}'); p.todos.find(t => t.id === '{ID[k]}').text = {json.dumps(text)}; changed(p, {{ touch: false }}); }}")
    n = [0]
    def send(changes, **top):
        n[0] += 1
        d = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'Update ' + str(n[0]), 'changes': changes, **top}
        js(f"() => window.__sub.set('inbox/2027-01-01-12{n[0]:02d}-garden.json', {{ text: {json.dumps(json.dumps(d))}, t: Date.now() }})")
        js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(400)
        return f'2027-01-01-12{n[0]:02d}-garden.json'
    asks = lambda: js(f"""() => ClaudeInbox.pending().flatMap(e => ClaudeInbox.openIdx(e).map(i => {{ const c = e.changes[i], r = ClaudeInbox.readable(getProject('{gp}'), c);
      return {{ do: c.do, ok: r.ok, id: r.t ? r.t.id : '', taskId: c.taskId || '', file: e.name }}; }}))""")
    def settle_all():
        js("async () => { for (const e of [...ClaudeInbox.pending()]) await ClaudeInbox.dismiss(e); }"); pg.wait_for_timeout(300)
        js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(300)

    # ---------- what Claude gets: the copy, and the summary ----------
    copy = js(f"() => {{ const p = getProject('{gp}'); return taskForClaude(p, p.todos.find(t => t.id === '{ID['a']}')); }}")
    line = js("() => TASK_ID_LINE")
    ok('a task\'s copy gives its id on a line of its own, near the top', (line + ID['a']) in copy.splitlines()[:6], copy.splitlines()[:6])
    d = hook('s-copy', copy)
    ok('the hooks keep it with the task\'s title and project', d.get('taskId') == ID['a'] and d.get('task') == T['a'] and d.get('project') == 'Garden planner', d)
    d = hook('s-copy', '# Task: An older copy\nProject: Garden planner\n\n## Description\nx')
    ok('a later copy with no id never keeps the one before', d.get('task') == 'An older copy' and 'taskId' not in d, d)
    note = js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === '{ID['a']}'); t.notes = [{{ id: 'n168', title: 'Trays', text: 'Forty of them.', at: Date.now(), icon: 'sticky' }}];
      const text = noteForClaude(p, t.notes[0]); delete t.notes; return text; }}""")
    ok('a note\'s copy names its task by id too, and the hooks take no task\'s id from it', (line + ID['a']) in note.splitlines() and 'taskId' not in hook('s-note', note), note)
    ms = js(f"() => {{ const p = getProject('{gp}'); return milestoneForClaude(p, p.milestones[0]); }}")
    ok('a milestone\'s copy gives each open task\'s id', all((line + i) in ms.splitlines() for i in ID.values()), ms)
    js(f"() => changed(getProject('{gp}'), {{ touch: false }})")
    until(pg, f"() => {{ const s = window.__subjson('city/summary.json'), p = s && s.projects.find(x => x.name === 'Garden planner'); return !!p && p.milestones.some(m => m.open.some(t => t.id === '{ID['a']}')); }}", timeout=8000)
    rows = js("() => window.__subjson('city/summary.json').projects.find(x => x.name === 'Garden planner').milestones.flatMap(m => m.open)")
    ok('the summary gives every open task its id', all(r.get('id') for r in rows) and {r['id']: r['task'] for r in rows}.get(ID['b']) == T['b'], rows[:3])
    told = js(f"() => {{ const p = getProject('{gp}'); Attack.openOn(p); return Attack._test.told(p); }}")
    ok('an attack\'s analysis gives each task\'s id under its title', all((line + i) in told.splitlines() for i in ID.values()), told[-600:])
    js("() => Panel.close()"); pg.wait_for_timeout(200)

    # ---------- what Claude sends back: found by its id ----------
    send([{'do': 'done', 'task': 'Sow the seeds in trays', 'taskId': ID['a']}])
    a = asks()
    ok('a tick naming the task by its id, its title a full stop short, is that task\'s', len(a) == 1 and a[0]['ok'] and a[0]['id'] == ID['a'], a)
    rename('a', 'Sow the seeds in forty trays')
    a = asks()
    ok('renamed while the tick waits, it is still that task\'s', len(a) == 1 and a[0]['ok'] and a[0]['id'] == ID['a'], a)
    js(f"async () => {{ const e = ClaudeInbox.pending()[0]; await ClaudeInbox.apply(e, 0); }}"); pg.wait_for_timeout(400)
    ok('and applying it ticks that task off', task('a')['done'] and not asks(), task('a'))
    js(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === '{ID['a']}'); t.done = false; t.doneAt = null; t.text = {json.dumps(T['a'])}; changed(p, {{ touch: false }}); }}")
    f = send([{'do': 'done', 'task': T['b'].upper()}])
    a = asks()
    ok('a title alone, any case, still finds its task, which then goes by its id', len(a) == 1 and a[0]['ok'] and a[0]['id'] == ID['b'] and a[0]['taskId'] == ID['b'], a)
    rename('b', 'Put the hose on a timer')
    a = asks()
    ok('so a task renamed after its update came is still found', len(a) == 1 and a[0]['ok'] and a[0]['id'] == ID['b'], a)
    rename('b', T['b']); settle_all()
    send([{'do': 'done', 'task': T['c'], 'taskId': 't_nowhere'}])
    a = asks()
    ok('an id the building does not have falls back on the title', len(a) == 1 and a[0]['ok'] and a[0]['id'] == ID['c'], a)
    settle_all()
    send([{'do': 'done', 'task': ID['d']}])
    a = asks()
    ok('an id written where the title goes is its id', len(a) == 1 and a[0]['ok'] and a[0]['id'] == ID['d'], a)
    settle_all()
    send([{'do': 'done', 'task': 'No such task here', 'taskId': 't_nowhere'}])
    a = asks()
    ok('a task the building does not have is still none', len(a) == 1 and not a[0]['ok'], a)
    settle_all()
    # the same title twice, as a repeat's copies are: the id says which
    js(f"""() => {{ const p = getProject('{gp}'), m = p.milestones[0].id; p.todos.push({{ id: 't_twin1', text: 'Turn the compost', description: '', done: true, doneAt: Date.now(), due: null, milestoneId: m }},
      {{ id: 't_twin2', text: 'Turn the compost', description: '', done: false, doneAt: null, due: null, milestoneId: m }}); changed(p, {{ touch: false }}); }}""")
    send([{'do': 'done', 'task': 'Turn the compost', 'taskId': 't_twin1'}])
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(400)
    twin = js(f"() => getProject('{gp}').todos.filter(t => t.id.startsWith('t_twin')).map(t => !!t.done)")
    ok('an id names its task alone: ticked already, it asks nothing, and never ticks another of the same title', not asks() and twin == [True, False], (asks(), twin))
    js(f"""() => {{ const p = getProject('{gp}'); p.todos.push({{ id: 't_twin0', text: 'Turn the compost', description: '', done: true, doneAt: Date.now() - 30 * 86400000, archived: true, due: null,
      milestoneId: p.milestones[0].id }}); changed(p, {{ touch: false }}); }}""")
    send([{'do': 'done', 'task': 'Turn the compost', 'taskId': 't_twin0'}])
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(400)
    twin = js(f"() => getProject('{gp}').todos.filter(t => t.id.startsWith('t_twin')).map(t => !!t.done)")
    ok('nor does one in the archive: its tick asks nothing', not asks() and twin == [True, False, True], (asks(), twin))
    notes = lambda: js(f"() => {{ const p = getProject('{gp}'), on = n => (n || []).map(x => x.text); return [...['t_twin0', 't_twin1', 't_twin2'].map(i => on(p.todos.find(t => t.id === i).notes)), on(p.notes).filter(x => x.startsWith('Keep'))]; }}")
    for k, i in (('1', 't_twin1'), ('0', 't_twin0')):
        send([{'do': 'add-note', 'kind': 'decision', 'task': 'Turn the compost', 'taskId': i, 'title': 'Important decisions', 'text': 'Keep it ' + k}])
    ok('a ticked copy takes its own note, and one for a copy in the archive goes on no other', notes() == [[], ['Keep it 1'], [], []], notes())
    send([{'do': 'add-note', 'kind': 'decision', 'task': 'Label all the beds', 'taskId': ID['c'], 'title': 'Important decisions', 'text': '1. Wooden labels'}])
    ok('a note goes in the task its id names', task('c')['notes'] == ['Important decisions'], task('c'))
    send([{'do': 'add-note', 'kind': 'mocks', 'title': 'Mocks', 'text': '1. labels-mock.html'}], taskId=ID['c'], task='Label the beds')
    ok('and in the update\'s own task, by its id', task('c')['notes'] == ['Important decisions', 'Mocks'], task('c'))
    send([{'do': 'edit-description', 'task': 'Count seed packets', 'taskId': ID['d'], 'description': 'Count them by kind.'}])
    js("async () => { const e = ClaudeInbox.pending()[0]; await ClaudeInbox.apply(e, 0); }"); pg.wait_for_timeout(300)
    ok('a description goes to the task its id names', task('d')['desc'] == 'Count them by kind.', task('d'))
    send([{'do': 'done', 'taskId': ID['d'], 'task': 'x'}]); f2 = send([{'do': 'done', 'task': T['d']}])
    a = asks()
    ok('a newer ask for the same task replaces the older, however each names it', [x['file'] for x in a] == [f2], a)
    settle_all()
    send([{'do': 'attack-groups', 'groups': [{'name': 'First', 'tasks': [{'task': 'Sow the seeds', 'taskId': ID['a']}]},
                                            {'name': 'Then', 'needs': 'It waters what was sown.', 'tasks': [{'task': T['b'], 'after': [ID['a']], 'why': 'it waters them'}]}]}])
    plan = js(f"() => JSON.parse(JSON.stringify(getProject('{gp}').attackPlan || null))")
    ok('waves take a task by its id, and what it waits for by id', plan and [[t['id'] for t in w['tasks']] for w in plan['waves']] == [[ID['a']], [ID['b']]] and plan['waves'][1]['tasks'][0].get('after') == [ID['a']], plan)

    # ---------- a task added on the phone: its update waits for Sync to bring it ----------
    js("() => { window.__may = Sync.mayHold; Sync.mayHold = () => true; }")
    here = lambda where, f: js(f"() => window.__sub.has('{where}/{f}')")
    f = send([{'do': 'add-note', 'kind': 'decision', 'taskId': 't_phone168', 'title': 'Important decisions', 'text': '1. A latch, not a lock'},
              {'do': 'done', 'taskId': 't_phone168'}])
    ok('an update naming a task the city does not have waits in the inbox while Sync may bring it', here('inbox', f) and not here('inbox/done', f) and not asks(), asks())
    f2 = send([{'do': 'done', 'taskId': ID['b']}])
    ok('and holds back no other update', here('inbox/done', f2) and [x['id'] for x in asks()] == [ID['b']], asks())
    js(f"() => {{ const p = getProject('{gp}'); p.todos.push({{ id: 't_phone168', text: 'Fix the gate', description: '', done: false, doneAt: null, due: null, milestoneId: p.milestones[0].id }}); changed(p, {{ touch: false }}); }}")
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(400)
    notes = js(f"() => (getProject('{gp}').todos.find(t => t.id === 't_phone168').notes || []).map(n => n.title)")
    ok('once the task is here it is taken in: its note on the task, its tick asked', here('inbox/done', f) and notes == ['Important decisions']
       and any(x['ok'] and x['id'] == 't_phone168' for x in asks()), (notes, asks()))
    settle_all()
    js("() => { Sync.mayHold = () => false; }")
    f = send([{'do': 'done', 'task': 'Never was', 'taskId': 't_nowhere'}])
    ok('with Sync caught up, or not on, nothing waits', here('inbox/done', f) and len(asks()) == 1, asks())
    settle_all()
    js("() => { Sync.mayHold = window.__may; }")
    ok('a city that does not sync waits on nothing', js("() => Sync.mayHold(Date.now())") is False)

    # ---------- a session is its task's by the id its copy gave ----------
    js("() => { for (const k of [...window.__cf.keys()]) window.__cf.delete(k); News._test.forget(); }")
    js(S('w1', 'working', 0, task=T['c'], taskId=ID['c'], project='Garden planner', ask='# Task: ' + T['c']))
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(400)
    on = lambda sid: js(f"() => {{ const p = getProject('{gp}'), s = ClaudeWork.sessionsOf(p).find(x => x.session === '{sid}'), t = s && ClaudeWork.taskOf(p, s); return t ? t.id : null; }}")
    ok('a session on a copy is on that task', on('w1') == ID['c'], on('w1'))
    rename('c', 'Label every bed and path')
    ok('and still is once the task is renamed', on('w1') == ID['c'] and js(f"() => {{ const p = getProject('{gp}'); return ClaudeWork.what(p, ClaudeWork.sessionsOf(p).find(x => x.session === 'w1')); }}") == 'Label every bed and path', on('w1'))
    js(S('w2', 'working', 0, task=T['d'], project='Garden planner', ask='# Task: ' + T['d']))
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(300)
    ok('one from hooks that keep no id goes by the title, as before', on('w2') == ID['d'], on('w2'))

    # ---------- a merged task's tick shows in the task's own conversation, never in the merges ----------
    js("() => { for (const k of [...window.__cf.keys()]) window.__cf.delete(k); for (const k of [...window.__sub.keys()]) if (k.startsWith('inbox/pending/')) window.__sub.delete(k); News._test.forget(); MapView.deselect(); Attack.close(); }")
    M = {'id': 'mcp:m-1', 'env': 'env-1234', 'title': 'Attack merge: Garden planner', 'status': 'completed', 'folder': GARDEN, 'ago': 0, 'last': {'text': 'Merged.'}}
    own = {'id': 'mcp:a-1', 'env': 'env-1234', 'title': T['a'], 'status': 'completed', 'folder': GARDEN, 'ago': 5}
    js("([ts, attacks]) => { const now = Date.now(); window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', at: now, running: true, t3: '0.1.18', attacks, threads: ts.map(x => ({ ...x, updated: now - x.ago * 60000 })) }), t: now + (window.__ct++) }); }",
       [[M, own], [{'id': 'at-1', 'state': 'running', 'line': [], 'tasks': [], 'merge': {'thread': 'mcp:m-1', 'state': ''}}]])
    js("() => T3.readWatch()"); pg.wait_for_timeout(500)
    js(S('mg', 'done', 0, entry='t3-code', thread='mcp:m-1', ask='# Attack merge: Garden planner', reply='Merged.'))
    js("() => ClaudeWork.poll()"); pg.wait_for_timeout(900)
    rename('a', 'Sow the seeds in forty trays')                            # renamed while it was built, and the merge writes its old title a full stop short
    send([{'do': 'done', 'task': 'Sow the seeds in trays', 'taskId': ID['a']}], task='Sow the seeds in trays', taskId=ID['a'], thread='mcp:m-1')
    pg.wait_for_timeout(900)
    say = lambda: js("""() => { const b = document.querySelector('#ldSay'); if (b.hidden) return null;
      return { type: b.dataset.type, tick: !!b.querySelector('.b-claude-tick'), task: (b.querySelector('.ld-task') || {}).dataset ? b.querySelector('.ld-task').dataset.task : '' }; }""")
    face = lambda: (js(f"() => {{ News.redraw(); News.openFace('ld:' + getProject('{gp}').leader); }}"), pg.wait_for_timeout(400))
    face()
    s = say()
    ok('what the merges ask about a task named by its id, renamed and a letter off, can be ticked', s and s['type'] == 'approval' and s['tick'], s)
    pg.screenshot(path=str(ROOT / 'tests' / 'shots' / '1680-merged-tick.png'))
    js("() => { const b = document.querySelector('#ldSayWide'); if (b) b.click(); }"); pg.wait_for_timeout(400)
    pg.screenshot(path=str(ROOT / 'tests' / 'shots' / '1681-own-conversation.png'))
    k = large(pg)
    ok('and it is in the conversation the task was built in, not the merges\'', k == 't:mcp:a-1', k)
    face()
    js("() => { const b = document.querySelector('#ldSay .b-claude-tick'); if (b) b.click(); }"); pg.wait_for_timeout(600)
    ok('Tick it there ticks the task off', task('a')['done'], task('a'))

    # ---------- a repeat's new copy finishes while the last copy's report is still kept (his task "Show the news when a
    # repeating task's new copy is finished"): the same title, the last one ticked off and in the archive ----------
    R = 'Water the tomatoes'
    def copies(sess_id, reported=True):
        """The last copy's report and its tick, then the new copy's finish, by hooks that keep the id or not."""
        js("() => { for (const k of [...window.__cf.keys()]) window.__cf.delete(k); for (const k of [...window.__sub.keys()]) if (k.startsWith('inbox/pending/')) window.__sub.delete(k); News._test.forget(); MapView.deselect(); }")
        js(f"""() => {{ const p = getProject('{gp}'), m = p.milestones[0].id; p.todos = p.todos.filter(t => !t.id.startsWith('t_rep'));
          p.todos.push({{ id: 't_rep1', text: '{R}', description: '', done: false, doneAt: null, due: null, milestoneId: m }}); changed(p, {{ touch: false }}); }}""")
        send([{'do': 'add-note', 'kind': 'decision', 'task': R, 'taskId': 't_rep1', 'title': 'Important decisions', 'text': '1. At dawn'}], task=R, taskId='t_rep1')
        js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === 't_rep1'); t.done = true; t.doneAt = Date.now(); t.archived = true; t.archivedAt = Date.now();
          p.todos.push({{ id: 't_rep2', text: '{R}', description: '', done: false, doneAt: null, due: null, milestoneId: t.milestoneId }}); changed(p, {{ touch: false }}); News.redraw(); }}""")
        js(S('r2', 'working', 0, task=R, project='Garden planner', ask='# Task: ' + R, **({'taskId': sess_id} if sess_id else {})))
        js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(300)
        if reported: send([{'do': 'done', 'task': R, 'taskId': 't_rep2'}], task=R, taskId='t_rep2')
        js(S('r2', 'done', 0, task=R, project='Garden planner', ask='# Task: ' + R, reply='Watered.', **({'taskId': sess_id} if sess_id else {})))
        js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(500)
    def finish():
        """The new copy's finish: kept as news, and its page, with the id of the task it is about."""
        return js(f"""() => {{ const p = getProject('{gp}'), pg = News.pagesFor(p).find(x => x.gk === 'c:r2');
          return {{ kept: News._test.state().items.some(x => x.moment === 'finished' && x.ref.session === 'r2'), said: News._test.say('{gp}').some(x => x.gk === 'c:r2'), tid: pg && pg.t ? pg.t.id : '', tick: !!pg && (pg.subs || []).some(x => x.moment === 'asks') }}; }}""")
    copies('t_rep2', reported=False)
    f = finish()
    ok('a new copy\'s finish shows though the last copy of its title, archived, was reported on', f['kept'] and f['said'] and f['tid'] == 't_rep2', f)
    copies('t_rep2')
    f = finish()
    ok('and so it does with an update of its own, its tick on the same page', f['kept'] and f['said'] and f['tid'] == 't_rep2' and f['tick'], f)
    copies('', reported=False)
    f = finish()
    ok('and with hooks that keep no id, by the open copy of that title', f['kept'] and f['said'] and f['tid'] == 't_rep2', f)
    copies('t_rep2', reported=False)
    js(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === 't_rep2'); tickTask(p, t); t.archived = true; t.archivedAt = Date.now();
      p.todos.push({{ id: 't_rep3', text: '{R}', description: '', done: false, doneAt: null, due: null, milestoneId: t.milestoneId }}); changed(p, {{ touch: false }}); News.redraw(); }}""")
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(400)
    f = finish()
    ok('ticked off in its turn, its finish is over, and never passes to the copy after it', not f['kept'] and not f['said'] and f['tid'] != 't_rep3', f)

    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
