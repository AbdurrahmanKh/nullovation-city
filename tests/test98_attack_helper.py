"""Pass 98: an attack, as the T3 helper and its watcher run it (1.0.0, The New Attack System; docs/attack-plan.md). The
city's ask, t3/attack-<id>.json, is taken once through its nullovation-t3:attack/<id> link: every task's thread starts
in its own copy of the building's folder on its own branch (t3 thread start ... --worktree main --branch <branch>), or
goes on in the task's own thread, told to move into its own copy first; the watcher then keeps the attack in AppData,
puts each task in line once its turn has ended, its result file says done and git shows commits on its branch, sends one
merge at a time into the attack's merge thread in the building's folder itself, the next only once Claude says merged
and git shows the commit on main; it sends back a commit that credits Claude; it drops a merged task's copy and branch;
and once every task is merged it asks Claude to finish, and ends the attack on its word. It also answers the Attack
popup's folder checks. Since 1.0.20 it says why a task stopped, in T3's own words, or when your usage is back; a merge
stuck on changes in your folder goes again by itself once it is clean; and it takes the city's asks to carry on
(t3/go-<id>.json), sending its own words. Attack UX: Methodical, Round 1: a folder with files not committed is attacked, and
they stay as they are (A1); and each task, the merge and the last step say since when they stand as they do (5). Against a
fake t3 command that makes real git worktrees, a fake T3 server for the watcher's look, and a real git repository."""
import http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time
from testkit import ROOT, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-attack-'))
home, local, claude = work / 'home', work / 'local', work / 'Claude-Hooks'
t3home = home / '.t3'
repo, nogit, dirty, trees = work / 'garden', work / 'plain', work / 'dirty', work / 'worktrees'
for d in (home / '.claude', local, claude / 't3', t3home / 'bin', t3home / 'userdata', repo, nogit, dirty, trees):
    d.mkdir(parents=True, exist_ok=True)
(t3home / 'userdata' / 'environment-id').write_text('env-1234\n', encoding='utf-8')
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1',
           GIT_AUTHOR_NAME='Test Person', GIT_AUTHOR_EMAIL='test@example.com', GIT_COMMITTER_NAME='Test Person', GIT_COMMITTER_EMAIL='test@example.com')
env.pop('T3CODE_HOME', None)
def git(folder, *args):
    r = subprocess.run(['git', '-C', str(folder), *args], env=env, capture_output=True, text=True)
    return r.stdout.strip()
for d in (repo, dirty):
    git(d, 'init', '-q', '-b', 'main')
    (d / 'app.txt').write_text('one\ntwo\nthree\n', encoding='utf-8')
    git(d, 'add', '.'); git(d, 'commit', '-q', '-m', 'Start')
(dirty / 'app.txt').write_text('changed\n', encoding='utf-8')
midway = work / 'midway'; midway.mkdir(); git(midway, 'init', '-q', '-b', 'main')
for branch, text in (('main', 'one\n'), ('other', 'theirs\n'), ('main', 'ours\n')):      # a merge half way: both changed the same line
    git(midway, 'checkout', '-q', *(['-b', branch] if branch == 'other' else [branch] if text == 'ours\n' else ['--orphan', 'main']))
    (midway / 'app.txt').write_text(text, encoding='utf-8'); git(midway, 'add', '.'); git(midway, 'commit', '-q', '-m', text.strip())
git(midway, 'merge', 'other')
head0 = git(repo, 'rev-parse', 'HEAD')

# ---------- the fake t3 command: real worktrees for an attack's threads ----------
LOG = work / 't3-calls.json'
FAKE_T3 = work / 'fake_t3.py'
FAKE_T3.write_text(r'''import json, os, subprocess, sys
log, trees = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
calls = json.load(open(log)) if os.path.exists(log) else []
msg = sys.stdin.read() if '-' in args else ''
calls.append({'args': args, 'message': msg}); json.dump(calls, open(log, 'w'))
if args[:3] == ['auth', 'session', 'issue']:
    print(json.dumps({'sessionId': 'sess-1', 'token': 'tok-1', 'expiresAt': '2099-01-01T00:00:00.000Z'})); sys.exit(0)
if args[:3] == ['auth', 'session', 'revoke']:
    sys.exit(0)
if os.path.exists(os.path.join(trees, 'DOWN')):
    sys.stderr.write('No running T3 Code server was found.\n'); sys.exit(1)
if args[:2] == ['thread', 'start']:
    n = len([c for c in calls if c['args'][:2] == ['thread', 'start']])
    if '--worktree' in args:
        base, branch = args[args.index('--worktree') + 1], args[args.index('--branch') + 1]
        path = os.path.join(trees, branch.replace('/', '-'))
        r = subprocess.run(['git', '-C', args[2], 'worktree', 'add', '-q', '-b', branch, path, base], capture_output=True, text=True)
        if r.returncode: sys.stderr.write(r.stderr); sys.exit(1)
        print(json.dumps({'threadId': 'mcp:th-%d' % n, 'projectId': 'p-g', 'runId': 'r'})); sys.exit(0)
    print(json.dumps({'threadId': 'mcp:merge-%d' % n, 'projectId': 'p-g', 'runId': 'r'})); sys.exit(0)
if args[:2] == ['thread', 'send']:
    print(json.dumps({'ok': True})); sys.exit(0)
sys.exit(2)
''', encoding='utf-8')
WRAP = work / 'wrap.py'
WRAP.write_text(f'import runpy, sys\nsys.argv = [{str(FAKE_T3)!r}, {str(LOG)!r}, {str(trees)!r}] + sys.argv[1:]\nrunpy.run_path({str(FAKE_T3)!r}, run_name="__main__")\n', encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{WRAP}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
calls = lambda: json.loads(LOG.read_text()) if LOG.exists() else []
t3_calls = lambda kind: [c for c in calls() if c['args'][:2] == ['thread', kind]]

# ---------- the fake T3 server: the threads' states for the watcher's look ----------
now_iso = lambda: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())
status = {}                                               # thread id -> its status, as the test plays it
bg = {}                                                   # thread id -> its pendingBackgroundTasks
pend = {}                                                 # thread id -> its requests waiting for you, as a read counts them
acts = {}                                                 # thread id -> its latest items, as a read of its activity gives them
runid = {}                                                # thread id -> its latest run
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def reply(self, code, body=None, sse=False, headers=None):
        self.send_response(code)
        for k, v in (headers or {}).items(): self.send_header(k, v)
        data = b''
        if body is not None:
            text = json.dumps(body)
            data = (('event: message\ndata: ' + text + '\n\n') if sse else text).encode()
            self.send_header('Content-Type', 'text/event-stream' if sse else 'application/json')
        self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0)))
        m, rid = body.get('method'), body.get('id')
        if m == 'initialize': return self.reply(200, {'jsonrpc': '2.0', 'id': rid, 'result': {'protocolVersion': '2025-06-18'}}, sse=True, headers={'Mcp-Session-Id': 'mcp-1'})
        if rid is None: return self.reply(202)
        name, args = body['params']['name'], body['params'].get('arguments', {})
        if name == 't3_project_list': out = {'projects': [{'id': 'p-g', 'workspaceRoot': str(repo)}]}
        elif name == 't3_thread_list': out = {'threads': [{'threadId': k, 'title': k, 'status': v, 'providerInstanceId': 'claudeAgent', 'model': 'claude-opus-5-5', 'projectId': 'p-g',
                                                          'updatedAt': now_iso(), 'createdAt': now_iso(), 'itemCount': 0, 'pendingBackgroundTasks': bg.get(k, []), 'latestRunId': runid.get(k, 'run-1')} for k, v in status.items()]}
        elif name == 't3_pending_request': out = {'requestIds': []}
        elif name == 't3_thread_read': out = {'thread': {'threadId': args['threadId'], 'pendingRequestCount': pend.get(args['threadId'], 0)}, 'items': acts.get(args['threadId'], []) if args.get('view') == 'activity' else []}
        else: out = {'items': []}
        return self.reply(200, {'jsonrpc': '2.0', 'id': rid, 'result': {'content': [{'type': 'text', 'text': json.dumps(out)}]}})
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
port = httpd.server_address[1]
runtime = t3home / 'userdata' / 'server-runtime.json'
def t3_open(alive=True):
    if alive: runtime.write_text(json.dumps({'version': 1, 'pid': os.getpid(), 'origin': f'http://127.0.0.1:{port}', 'serverVersion': '0.1.11'}), encoding='utf-8')
    elif runtime.exists(): runtime.unlink()
helper = lambda *a: subprocess.run([sys.executable, str(SETUP), *a], env=env, capture_output=True, timeout=120, stdin=subprocess.DEVNULL)
look = lambda: helper('watch', '--once')
def watch():
    f = claude / 't3' / 'watch.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None
def answer(ident):
    f = claude / 't3' / (ident + '.done.json')
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None
STATE = local / 'Nullovation City' / 't3-attacks.json'
state = lambda: json.loads(STATE.read_text(encoding='utf-8'))['attacks'] if STATE.exists() else {}
def put_state(runs): STATE.write_text(json.dumps({'attacks': runs}), encoding='utf-8')
def ask(ident, attack='att1', folder=repo, tasks=None, at=None, **kw):
    d = {'app': 'nullovation-city', 'kind': 't3-attack', 'version': 1, 'id': ident, 'at': at if at is not None else int(time.time() * 1000), 'attack': attack,
         'project': 'Garden planner', 'folder': str(folder), 'tasks': tasks if tasks is not None else TASKS, **kw}
    (claude / 't3' / ('attack-' + ident + '.json')).write_text(json.dumps(d), encoding='utf-8')
    return helper('open', 'nullovation-t3:attack/' + ident)
def result(attack, name, d): (claude / 't3' / ('attack-' + attack) / name).write_text(json.dumps(d), encoding='utf-8')
def view(attack='att1'):
    w = watch()
    return next((a for a in (w or {}).get('attacks', []) if a['id'] == attack), None)
def task_view(key, attack='att1'):
    v = view(attack)
    return next((t for t in v['tasks'] if t['key'] == key), None) if v else None
def fits(path, key, attack='att1'):                       # Claude tries a finished task with what is merged, in its own copy (1.0.22)
    git(path, 'merge', '-q', '--no-edit', 'main'); result(attack, 'try-' + key + '.json', {'result': 'fits'})
def commit_in(path, name, text, msg):
    (pathlib.Path(path) / name).write_text(text, encoding='utf-8')
    git(path, 'add', '.'); git(path, 'commit', '-q', '-m', msg)
    return git(path, 'rev-parse', 'HEAD')

TASKS = [{'key': 't_beds', 'title': 'Draw the beds on a grid', 'kind': 'build', 'branch': 'attack/20261218-draw-the-beds-on-a-grid-beds', 'thread': '',
          'message': '# Task: Draw the beds on a grid\nProject: Garden planner\n\n## Description\nBeds on a grid.\n\nWhen you finish, send Nullovation City an update with the nullovation-city skill.'},
         {'key': 't_save', 'title': 'Save a plan as a file', 'kind': 'think', 'branch': 'attack/20261218-save-a-plan-as-a-file-save', 'thread': '',
          'message': '# Task: Save a plan as a file\nProject: Garden planner\n\nPlan this task further with a decision wizard round.'},
         {'key': 't_icon', 'title': 'Add plant icons', 'kind': 'build', 'branch': 'attack/20261218-add-plant-icons-icon', 'thread': 'mcp:old-1',
          'message': '# Task: Add plant icons\nProject: Garden planner'}]

try:
    r = helper('--help')
    ok('--help says what an attack is', b'nullovation-t3:attack/<id>' in r.stdout and b'--worktree <base> --branch <branch>' in r.stdout, r.stdout[-300:])

    # ---------- the folder checks, for the Attack popup ----------
    t3_open()
    (claude / 't3' / 'attack-check.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-attack-check', 'version': 1, 'at': int(time.time() * 1000),
                                                                'folders': [str(repo), str(nogit), str(dirty), str(midway), str(work / 'gone'), 'not absolute']}), encoding='utf-8')
    look(); w = watch()
    f = (w or {}).get('folders', {})
    ok('the watcher says it runs attacks', w and w.get('attacking') == 1, w and w.get('attacking'))
    ok('a repository with a commit, on a branch, nothing uncommitted, can be attacked', f.get(str(repo), {}).get('ok') is True and f[str(repo)].get('branch') == 'main', f.get(str(repo)))
    ok('a folder with no git cannot, and says so', f.get(str(nogit), {}).get('ok') is False and f[str(nogit)].get('why') == 'Its folder has no git.', f.get(str(nogit)))
    ok('one with a change not committed can too, and says how many there are', f.get(str(dirty), {}).get('ok') is True and f[str(dirty)].get('dirty') == 1 and 'why' not in f[str(dirty)] and f[str(repo)].get('dirty') == 0, f.get(str(dirty)))
    ok('one in the middle of a merge cannot, and says so', f.get(str(midway), {}).get('ok') is False and f[str(midway)].get('why') == 'Its folder is in the middle of a merge: finish it, or undo it, first.', f.get(str(midway)))
    ok('one not found says so; a path that is not absolute is left out', 'not found' in f.get(str(work / 'gone'), {}).get('why', '') and 'not absolute' not in f, list(f))
    sub = repo / 'sub'; sub.mkdir()
    (claude / 't3' / 'attack-check.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-attack-check', 'version': 1, 'at': int(time.time() * 1000), 'folders': [str(sub)]}), encoding='utf-8')
    look()
    ok('a folder inside a repository cannot, naming the repository\'s own folder', 'inside a git repository' in watch().get('folders', {}).get(str(sub), {}).get('why', ''), watch().get('folders'))
    (claude / 't3' / 'attack-check.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-attack-check', 'version': 1, 'at': int(time.time() * 1000) - 600000, 'folders': [str(repo)]}), encoding='utf-8')
    look()
    ok('an old ask is not answered', 'folders' not in watch(), list(watch()))

    # ---------- asks it refuses ----------
    r = ask('refuse01', at=int(time.time() * 1000) - 600000)
    ok('an ask over two minutes old is refused', answer('refuse01') and answer('refuse01')['ok'] is False and 'too old' in answer('refuse01')['error'], answer('refuse01'))
    r = ask('refuse02', tasks=[dict(TASKS[0], branch='feature/x')])
    ok('a branch outside attack/ is refused', 'branch git would not take' in answer('refuse02')['error'], answer('refuse02'))
    r = ask('refuse03', folder=nogit)
    ok('a folder with no git is refused, saying why', answer('refuse03')['error'] == 'Its folder has no git.', answer('refuse03'))
    r = ask('refuse04', folder=midway)
    ok('nor one in the middle of a merge', 'in the middle of a merge' in answer('refuse04')['error'], answer('refuse04'))
    ok('nothing started for any of them', not t3_calls('start') and not t3_calls('send') and not state())

    # ---------- the attack starts ----------
    r = ask('attack01')
    a = answer('attack01')
    ok('the ask is taken once, and the answer says the attack started on main', r.returncode == 0 and a and a['ok'] is True and a['attack'] == 'att1' and a['base'] == 'main' and a['env'] == 'env-1234', a)
    ok('the ask file is gone', not (claude / 't3' / 'attack-attack01.json').exists() and not (claude / 't3' / 'attack01.running.json').exists())
    got = {t['key']: t for t in a['tasks']}
    ok('each new task has a thread of its own, the one that had one keeps it', got['t_beds']['thread'] == 'mcp:th-1' and got['t_save']['thread'] == 'mcp:th-2' and got['t_icon']['thread'] == 'mcp:old-1', got)
    starts = t3_calls('start')
    ok('each new task\'s thread starts in its own copy of the folder, on its own branch, from main', len(starts) == 2 and all(c['args'][2] == str(repo) and c['args'][c['args'].index('--worktree') + 1] == 'main' for c in starts)
       and [c['args'][c['args'].index('--branch') + 1] for c in starts] == [TASKS[0]['branch'], TASKS[1]['branch']], [c['args'] for c in starts])
    made = sorted(git(repo, 'for-each-ref', '--format=%(refname:short)', 'refs/heads/attack/').split())
    ok('git made the copies, each on its branch', made == sorted(t['branch'] for t in TASKS[:2]) and all((trees / t['branch'].replace('/', '-')).is_dir() for t in TASKS[:2]), made)
    m0 = starts[0]['message']
    ok('its copy goes with what the attack needs said after it: the skill\'s attack file, its branch, its result file', m0.startswith('# Task: Draw the beds on a grid') and '## Attack' in m0 and 'references/attack.md' in m0
       and '- Your branch: ' + TASKS[0]['branch'] in m0 and str(claude / 't3' / 'attack-att1' / 'task-t_beds.json') in m0, m0[-600:])
    sends = t3_calls('send')
    ok('a task with a thread goes on in it, told first to move into its own copy', len(sends) == 1 and sends[0]['args'][2] == 'mcp:old-1' and 't3_worktree_handoff with branch "' + TASKS[2]['branch'] + '" and baseRef "main"' in sends[0]['message'], sends)
    ok('its result folder is made', (claude / 't3' / 'attack-att1').is_dir())
    s = state().get('att1')
    ok('the watcher keeps the attack in AppData, not the Claude folder', s and s['folder'] == str(repo) and s['base'] == 'main' and s['head'] == head0 and s['order'] == ['t_beds', 't_save', 't_icon'] and s['state'] == 'running', s)
    r = ask('attack02', attack='att2', tasks=[dict(TASKS[0], key='t_other', branch='attack/20261218-other-oth1')])
    ok('a second attack in the same folder is refused, naming the one there', answer('attack02') and answer('attack02')['ok'] is False and answer('attack02')['error'] == 'An attack works in this folder already, the one on Garden planner.', answer('attack02'))

    # ---------- the watcher moves it on ----------
    status.update({'mcp:th-1': 'running', 'mcp:th-2': 'running', 'mcp:old-1': 'running'})
    look()
    v = view()
    ok('watch.json carries the attack: its building, folder, base, and every task working', v and v['project'] == 'Garden planner' and v['base'] == 'main' and v['env'] == 'env-1234'
       and [t['state'] for t in v['tasks']] == ['working', 'working', 'working'], v)
    ok('each task with its title, branch, kind and thread', task_view('t_save') and task_view('t_save')['kind'] == 'think' and task_view('t_save')['branch'] == TASKS[1]['branch'] and task_view('t_save')['thread'] == 'mcp:th-2')
    status['mcp:th-2'] = 'waiting'; pend['mcp:th-2'] = 1    # T3 holds a request for you: its question, or an approval
    look()
    ok('a thread waiting on you says so', task_view('t_save')['state'] == 'waiting')
    pend.pop('mcp:th-2')
    # T3 shows a thread waiting while its turn waits on its own command in the background (his note: "it shows waiting on
    # you while its running test"); T3's window says Working, and only a request T3 holds for you waits on you (his task
    # "The Yellow T3 when its running test should look like its working too")
    bg['mcp:th-2'] = [{'taskId': 'b1', 'kind': 'command', 'description': 'Run the passes the change needs', 'awaited': True}]
    look()
    ok('a thread waiting on its own command runs in the background, saying what the command is', task_view('t_save')['state'] == 'background'
       and task_view('t_save').get('why') == 'Run the passes the change needs', task_view('t_save'))
    row = next((x for x in json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))['threads'] if x['id'] == 'mcp:th-2'), {})
    ok('its thread is said running, with what it waits on, and no approval', row.get('status') == 'running' and row.get('waits') == ['Run the passes the change needs'] and not row.get('approval')
       and row.get('bgWait') is True and row.get('pending') == 0, row)
    pend['mcp:th-2'] = 1
    look()
    ok('one that also asks you something while its tests run waits on you', task_view('t_save')['state'] == 'waiting' and not task_view('t_save').get('why'), task_view('t_save'))
    bg['mcp:th-2'] = [{'taskId': 'b1', 'kind': 'command', 'description': 'A watch', 'awaited': False}]
    look()
    ok('one it does not wait for, a request held for you, leaves it waiting on you', task_view('t_save')['state'] == 'waiting' and not task_view('t_save').get('why'), task_view('t_save'))
    bg.pop('mcp:th-2'); pend.pop('mcp:th-2')
    status['mcp:th-2'] = 'idle'; result('att1', 'task-t_save.json', {'result': 'waiting', 'why': 'Which file format?'})
    look()
    ok('a task that stopped to ask waits on you, with what it asks', task_view('t_save')['state'] == 'waiting' and task_view('t_save').get('why') == 'Which file format?', task_view('t_save'))
    result('att1', 'task-t_save.json', {'result': 'round'})
    look()
    ok('a task that attached its round waits for your answers', task_view('t_save')['state'] == 'round')
    # one says done with no commit on its branch: handed back, said why
    status['mcp:th-1'] = 'idle'; result('att1', 'task-t_beds.json', {'result': 'done'})
    look()
    ok('a task that says done with no commit on its branch is handed back, with why', task_view('t_beds')['state'] == 'idle' and 'no commits' in task_view('t_beds').get('why', ''), task_view('t_beds'))
    # it commits: done, in line, and the first merge goes at once
    wt_beds = trees / TASKS[0]['branch'].replace('/', '-')
    commit_in(wt_beds, 'beds.txt', 'beds\n', 'Draw the beds')
    status['mcp:th-1'] = 'running'; look(); status['mcp:th-1'] = 'idle'
    look()
    v = view()
    ok('done once its turn ended, its file says done and its branch has commits; the merge starts at once', task_view('t_beds')['state'] == 'merging' and v['merge'].get('current') == 't_beds' and v['line'] == [], v['merge'])
    merges = [c for c in t3_calls('start') if '--worktree' not in c['args']]
    ok('the merge thread starts in the building\'s folder itself, titled for the attack', len(merges) == 1 and merges[0]['args'][2] == str(repo) and merges[0]['args'][merges[0]['args'].index('--title') + 1] == 'Attack merge: Garden planner', [c['args'] for c in merges])
    mm = merges[0]['message'] if merges else ''
    ok('its prompt is the watcher\'s own: the branch, the task, the result file', '- Merge this branch now: ' + TASKS[0]['branch'] in mm and '- Its task: Draw the beds on a grid' in mm and 'merge-t_beds.json' in mm and 'Project: Garden planner' in mm, mm)
    # a second task is done while the first merges: it waits in line
    wt_icon_branch = TASKS[2]['branch']
    git(repo, 'branch', wt_icon_branch, 'main')           # the handed-off thread's copy, as T3 would make it
    wt_icon = trees / 'icon-copy'; git(repo, 'worktree', 'add', '-q', str(wt_icon), wt_icon_branch)
    commit_in(wt_icon, 'icons.txt', 'icons\n', 'Add plant icons')
    status['mcp:th-3'] = 'running'
    status['mcp:old-1'] = 'idle'; result('att1', 'task-t_icon.json', {'result': 'done'})
    status['mcp:merge-3'] = 'running'
    n_before = len(t3_calls('send'))
    look()
    ok('a task done while another merges waits its turn: one merge at a time', task_view('t_icon')['state'] == 'done' and view()['line'] == ['t_icon'] and len(t3_calls('send')) == n_before, view()['line'])
    # the merge: Claude merges and commits in the folder, says merged
    git(repo, 'merge', '--squash', '-q', TASKS[0]['branch']); sha1 = commit_in(repo, 'VERSION', '1.0.1\n', 'Beds on a grid (1.0.1)\n\n- Beds: drawn on a grid')
    result('att1', 'merge-t_beds.json', {'result': 'merged', 'commit': sha1, 'version': '1.0.1'})
    look()
    ok('while the merge thread still works, nothing moves', task_view('t_beds')['state'] == 'merging')
    status['mcp:merge-3'] = 'waiting'; bg['mcp:merge-3'] = [{'taskId': 'b2', 'kind': 'command', 'description': 'Run the passes the merge needs', 'awaited': True}]
    look()
    ok('a merge thread waiting on its own tests is merging, not waiting on you', view()['merge']['state'] == 'merging' and task_view('t_beds')['state'] == 'merging', view()['merge'])
    status['mcp:merge-3'] = 'running'; bg.pop('mcp:merge-3')
    status['mcp:merge-3'] = 'idle'
    look()
    ok('once its turn ends and git shows the commit on main, the task is merged, with its version and commit', task_view('t_beds')['state'] == 'merged' and task_view('t_beds')['version'] == '1.0.1' and task_view('t_beds')['commit'] == sha1, task_view('t_beds'))
    ok('its copy of the folder and its branch are gone', not wt_beds.exists() and TASKS[0]['branch'] not in git(repo, 'branch', '--list'), git(repo, 'branch', '--list'))
    # the next in line has not been with it yet: it is tried in its own conversation first (1.0.22; test111's)
    sends = t3_calls('send')
    ok('the next one is tried with it first, in its own conversation, and nothing merges meanwhile', task_view('t_icon')['state'] == 'trying' and sends[-1]['args'][2] == 'mcp:old-1' and 'current' not in view()['merge'], sends[-1])
    fits(wt_icon, 't_icon'); look()
    sends = t3_calls('send')
    ok('the next in line goes into the same merge thread', sends[-1]['args'][2] == 'mcp:merge-3' and '- Merge this branch now: ' + TASKS[2]['branch'] in sends[-1]['message'] and view()['merge']['current'] == 't_icon', sends[-1])
    # a merge that credits Claude is sent back
    git(repo, 'merge', '--squash', '-q', TASKS[2]['branch'])
    sha2 = commit_in(repo, 'VERSION', '1.0.2\n', 'Plant icons (1.0.2)\n\n- Icons\n\nCo-Authored-By: Claude <noreply@anthropic.com>')
    result('att1', 'merge-t_icon.json', {'result': 'merged', 'commit': sha2, 'version': '1.0.2'})
    status['mcp:merge-3'] = 'idle'
    look()
    v = view()
    ok('a commit that credits Claude is not taken: the merge waits on it, saying why', task_view('t_icon')['state'] == 'merging' and v['merge'].get('state') == 'stuck' and 'credits Claude' in v['merge'].get('why', ''), v['merge'])
    ok('and it is sent back to be fixed, once', 'credits Claude' in t3_calls('send')[-1]['message'] and sha2 in t3_calls('send')[-1]['message'])
    n = len(t3_calls('send')); look()
    ok('only once', len(t3_calls('send')) == n)
    git(repo, 'commit', '-q', '--amend', '-m', 'Plant icons (1.0.2)\n\n- Icons'); sha3 = git(repo, 'rev-parse', 'HEAD')
    result('att1', 'merge-t_icon.json', {'result': 'merged', 'commit': sha3, 'version': '1.0.2'})
    look()
    ok('fixed, it is merged', task_view('t_icon')['state'] == 'merged' and task_view('t_icon')['commit'] == sha3, task_view('t_icon'))
    ok('no finish while a task still waits for your answers', view()['state'] == 'running' and 'Finish the attack' not in t3_calls('send')[-1]['message'])
    # a merge that says merged with a commit not on main gets stuck after a while
    status['mcp:th-2'] = 'running'; look()
    wt_save = trees / TASKS[1]['branch'].replace('/', '-')
    commit_in(wt_save, 'save.txt', 'save\n', 'Save a plan'); status['mcp:th-2'] = 'idle'; result('att1', 'task-t_save.json', {'result': 'done'})
    look()
    fits(wt_save, 't_save'); look()
    ok('answered, built and tried with what is merged, it merges next', task_view('t_save')['state'] == 'merging' and view()['merge']['current'] == 't_save')
    result('att1', 'merge-t_save.json', {'result': 'merged', 'commit': git(wt_save, 'rev-parse', 'HEAD'), 'version': '1.0.3'})
    runs = state(); runs['att1']['merge']['sent'] -= 60000; put_state(runs)
    look()
    v = view()
    ok('saying merged with a commit not on main leaves it waiting on you, said why', task_view('t_save')['state'] == 'merging' and v['merge']['state'] == 'stuck' and 'not on main' in v['merge']['why'], v['merge'])
    git(repo, 'merge', '--squash', '-q', TASKS[1]['branch']); sha4 = commit_in(repo, 'VERSION', '1.0.3\n', 'Save a plan (1.0.3)\n\n- Save')
    result('att1', 'merge-t_save.json', {'result': 'merged', 'commit': sha4, 'version': '1.0.3'})
    look()
    ok('then merged', task_view('t_save')['state'] == 'merged')
    # every task merged: finish
    fin = t3_calls('send')[-1]
    ok('once every task is merged, the watcher asks Claude to finish: the full tests, then the push', fin['args'][2] == 'mcp:merge-3' and 'Finish the attack' in fin['message'] and 'finish.json' in fin['message'] and view()['state'] == 'finishing', fin['message'])
    result('att1', 'finish.json', {'result': 'committed'})
    look()
    v = view()
    ok('on its word the attack is finished, with its end', v['state'] == 'finished' and isinstance(v.get('ended'), int) and v['finish']['state'] == 'committed' and not v.get('pushed'), v)
    left = git(repo, 'for-each-ref', '--format=%(refname:short)', 'refs/heads/attack/')
    ok('every attack branch is gone from the repository', not left, left)
    ok('a new attack can start once it is finished', ask('attack03', attack='att3', tasks=[dict(TASKS[0], key='t_new', branch='attack/20261218-new-task-new1')]).returncode == 0 and answer('attack03')['ok'], answer('attack03'))

    # ---------- moved along from inside the city (1.0.20, Moving an Attack Along, Round 1) ----------
    runs = state(); runs.pop('att3', None); put_state(runs)
    MOVE = [{'key': k, 'title': t, 'kind': kind, 'branch': 'attack/20261226-' + k.replace('_', '-'), 'thread': '', 'message': '# Task: ' + t + '\nProject: Garden planner'}
            for k, t, kind in (('m_err', 'Tune the reminders', 'build'), ('m_rnd', 'Plan the seasons', 'think'), ('m_mrg', 'Publish the app', 'build'))]
    ask('attack05', attack='att5', tasks=MOVE)
    th = {t['key']: t['thread'] for t in answer('attack05')['tasks']}
    mv = lambda k: task_view(k, 'att5')
    sent = lambda: t3_calls('send')
    asked = []
    def go(key, attack='att5', at=None, **kw):
        ident = 'go%06d' % len(asked); asked.append(ident)
        p = claude / 't3' / ('go-' + ident + '.json')
        p.write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-attack-go', 'version': 1, 'id': ident, 'at': at if at is not None else int(time.time() * 1000), 'attack': attack, 'key': key, **kw}), encoding='utf-8')
        return p
    def back(name, by=60000, attack='att5'):              # as if what the watcher sent, or a task's start, were a minute ago
        runs = state(); (runs[attack][name] if name in ('merge', 'finish') else runs[attack]['tasks'][name])['since' if name not in ('merge', 'finish') else 'sent'] -= by; put_state(runs)
    def older(name, by=600):                              # a result file written ten minutes ago
        p = claude / 't3' / 'attack-att5' / name; os.utime(p, (time.time() - by, time.time() - by))
    status.update({v: 'running' for v in th.values()}); look()
    ok('the watcher says it takes the city\'s asks to carry on', watch().get('going') == 1, watch().get('going'))
    ok('three at work', [t['state'] for t in view('att5')['tasks']] == ['working'] * 3)

    # why one stopped, in T3's own words
    err = th['m_err']
    status[err] = 'failed'
    acts[err] = [{'type': 'error', 'status': 'failed', 'title': 'Provider error', 'text': 'API Error: 529\n  Overloaded', 'updatedAt': now_iso()},
                 {'type': 'error', 'status': 'completed', 'title': 'Retrying', 'text': 'Lost for a moment', 'updatedAt': now_iso()}]
    look()
    ok('a task that stopped says why, in T3\'s words, not an error it got over', mv('m_err')['state'] == 'stopped' and mv('m_err').get('why') == 'API Error: 529 Overloaded' and 'back' not in mv('m_err'), mv('m_err'))
    status[err], runid[err], acts[err] = 'interrupted', 'run-2', [{'type': 'run_interrupt_result', 'text': 'Run interrupted by user', 'updatedAt': now_iso()}]
    look()
    ok('one you stopped in T3 says that', mv('m_err').get('why') == 'You stopped it in T3.', mv('m_err'))
    status[err], runid[err], acts[err] = 'failed', 'run-3', []
    look()
    ok('with nothing written there, it says its turn ended', mv('m_err').get('why') == 'T3 ended its turn before the work was done.', mv('m_err'))
    t0 = int(time.time()) - 3600
    acts[err] = [{'type': 'system_notice', 'text': 'Claude usage limit reached. This turn is paused until the 5-hour limit resets in 4h 8m.', 'updatedAt': time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(t0))},
                 {'type': 'error', 'status': 'failed', 'title': 'Usage limit reached', 'text': 'Usage limit reached', 'updatedAt': now_iso()}]
    runid[err] = 'run-4'
    look()
    ok('one the usage limit stopped says when it is back, from T3\'s notice and its time, and no error', mv('m_err').get('back') == t0 * 1000 + (4 * 60 + 8) * 60000 and 'why' not in mv('m_err'), mv('m_err'))
    ok('T3 does not carry on by itself until its own switch is on', 'resumes' not in view('att5'))
    settings = t3home / 'userdata' / 'settings.json'
    settings.write_text(json.dumps({'autoResumeLimitedThreads': True}), encoding='utf-8'); look()
    ok('with Resume after usage limits on in T3, the attack says so', view('att5').get('resumes') is True, view('att5').get('resumes'))
    settings.unlink()

    # Carry on: the city's ask, the watcher's words
    n = len(sent()); p = go('m_err'); look()
    ok('Carry on goes into the task\'s own conversation, in the watcher\'s words: from where it stopped, its branch, its result file', len(sent()) == n + 1 and sent()[-1]['args'][2] == err
       and sent()[-1]['message'].startswith('Carry on with this task from where you stopped') and '- Your branch: attack/20261226-m-err' in sent()[-1]['message'] and 'task-m_err.json' in sent()[-1]['message'], sent()[-1])
    ok('the ask is taken once, and the task is at work, its stop forgotten', not p.exists() and mv('m_err')['state'] == 'working' and 'back' not in mv('m_err') and 'why' not in mv('m_err'), mv('m_err'))
    look()
    ok('until T3 starts its turn it stays so, and nothing is sent twice', mv('m_err')['state'] == 'working' and len(sent()) == n + 1, mv('m_err'))
    status[err], runid[err] = 'running', 'run-5'; look()
    n = len(sent())
    left = [go('m_err'), go('m_err', at=int(time.time() * 1000) - 900000), go('m_rnd', app='another-app'), go('nobody'), go('m_err', attack='att1'), go('../x')]
    look()
    ok('one at work is left alone; an ask too old, another app\'s, for no task of it or an attack over does nothing, each file taken', len(sent()) == n and not any(x.exists() for x in left) and mv('m_err')['state'] == 'working',
       ([x.name for x in left if x.exists()], len(sent()) - n))
    status[err], runid[err] = 'failed', 'run-6'; acts[err] = []; look()
    ok('carried on and stopped again a moment later: it says so at once', mv('m_err')['state'] == 'stopped', mv('m_err'))
    t3_open(False); p = go('m_err'); look()
    ok('with T3 closed the ask waits', p.exists() and len(sent()) == n)
    t3_open(); look()
    ok('and goes once T3 is open', not p.exists() and len(sent()) == n + 1 and mv('m_err')['state'] == 'working', mv('m_err'))
    status[err], runid[err] = 'running', 'run-7'

    # a round, and what an earlier turn wrote
    rnd = th['m_rnd']
    status[rnd] = 'idle'; result('att5', 'task-m_rnd.json', {'result': 'round'}); look()
    ok('a round attached waits for your answers', mv('m_rnd')['state'] == 'round' and 'went' not in mv('m_rnd'), mv('m_rnd'))
    status[rnd] = 'running'; look()
    ok('Claude at it again, with your answers or without: it says since when', mv('m_rnd')['state'] == 'working' and isinstance(mv('m_rnd').get('went'), int), mv('m_rnd'))
    older('task-m_rnd.json'); back('m_rnd'); status[rnd] = 'idle'; look()
    ok('its turn ended with no new word: handed back, not waiting for the round it had written before', mv('m_rnd')['state'] == 'idle' and isinstance(mv('m_rnd').get('went'), int), mv('m_rnd'))
    result('att5', 'task-m_rnd.json', {'result': 'round'}); look()
    ok('a new round waits again', mv('m_rnd')['state'] == 'round' and 'went' not in mv('m_rnd'), mv('m_rnd'))
    # a turn that came and went between two looks, as one the usage limit stops at once
    status[rnd], runid[rnd], acts[rnd] = 'failed', 'run-1b', [{'type': 'error', 'status': 'failed', 'title': 'Provider error', 'text': 'Gone in a second'}]; look()
    ok('a turn over before the watcher saw it at work: it says it stopped, not that the round still waits', mv('m_rnd')['state'] == 'stopped' and mv('m_rnd').get('why') == 'Gone in a second' and isinstance(mv('m_rnd').get('went'), int), mv('m_rnd'))
    status[rnd], runid[rnd] = 'idle', 'run-1c'; result('att5', 'task-m_rnd.json', {'result': 'round'}); look()
    ok('one that attached another round in it waits on that', mv('m_rnd')['state'] == 'round' and 'went' not in mv('m_rnd'), mv('m_rnd'))
    look()
    ok('and goes on waiting while nothing new happens there', mv('m_rnd')['state'] == 'round' and 'went' not in mv('m_rnd'))
    runid[rnd] = 'run-1d'; result('att5', 'task-m_rnd.json', {'result': 'round'}); look()
    ok('a second round in a short turn waits as the first did', mv('m_rnd')['state'] == 'round' and 'went' not in mv('m_rnd'), mv('m_rnd'))

    # answered whole, it goes on by itself after a minute (Attack UX: Intention, Round 1, A1)
    ok('every task is told to name its round\'s file in its result', '{ "result": "round", "round": "<its file name>" }' in next(c['message'] for c in t3_calls('start') + t3_calls('send') if '- With a wizard round' in c['message']))
    rounds = claude / 'wizard-rounds'; rounds.mkdir(exist_ok=True)
    def answers(opened, note='', **meta):                   # as the wizard writes them into the round's own file
        (rounds / 'plan round 1.json').write_text(json.dumps({'meta': {'tool': 'decision-wizard', 'total': 2, 'answered': 2 - opened, 'open': opened, 'exported_at': str(time.time()), **meta},
            'answers': [{'id': 'A1', 'status': 'picked', 'answer': 'Yes', 'comment': note}, {'id': 'A2', 'status': 'open' if opened else 'picked', 'answer': '' if opened else 'No'}]}), encoding='utf-8')
    def minute():                                           # as if the minute was up
        runs = json.loads(STATE.read_text(encoding='utf-8')); t = runs['attacks']['att5']['tasks']['m_rnd']; t['goesAt'] = int(time.time() * 1000) - 1
        STATE.write_text(json.dumps(runs), encoding='utf-8')
    told = lambda: [c['message'] for c in t3_calls('send') if c['args'][2] == rnd]
    n = len(told())
    result('att5', 'task-m_rnd.json', {'result': 'round', 'round': 'plan round 1.json'}); answers(1); look()
    ok('with a question open it keeps waiting, and nothing counts', 'goesAt' not in mv('m_rnd') and mv('m_rnd').get('round') == 'plan round 1.json', mv('m_rnd'))
    answers(0); look(); g = mv('m_rnd').get('goesAt')
    ok('the last question answered: a minute until it goes on', mv('m_rnd')['state'] == 'round' and isinstance(g, int) and 50000 < g - time.time() * 1000 <= 60000, mv('m_rnd'))
    answers(0); look()
    ok('the wizard saving the same answers again starts nothing over', mv('m_rnd').get('goesAt') == g, mv('m_rnd'))
    minute(); answers(0, 'but smaller'); look()
    ok('a note changed starts the minute again', mv('m_rnd').get('goesAt', 0) > time.time() * 1000 + 50000 and len(told()) == n, mv('m_rnd'))
    ident = 'hold0001'
    (claude / 't3' / ('tune-' + ident + '.json')).write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-attack-tune', 'version': 1, 'id': ident, 'at': int(time.time() * 1000), 'attack': 'att5', 'do': 'hold', 'key': 'm_rnd'}), encoding='utf-8')
    look()
    ok('Wait stops it, said to the city', mv('m_rnd').get('held') is True and 'goesAt' not in mv('m_rnd'), mv('m_rnd'))
    minute(); look()
    ok('however long it waits', len(told()) == n and mv('m_rnd')['state'] == 'round')
    answers(0, 'no, bigger'); look()
    ok('until an answer or a note changes', 'held' not in mv('m_rnd') and mv('m_rnd').get('goesAt', 0) > time.time() * 1000, mv('m_rnd'))
    minute(); older('task-m_rnd.json'); look()
    ok('the minute up, Claude is told "done" in the task\'s own conversation, once', told()[n:] == ['done'] and mv('m_rnd')['state'] == 'working' and isinstance(mv('m_rnd').get('told'), int) and mv('m_rnd')['went'] == mv('m_rnd')['told'], (told()[n:], mv('m_rnd')))
    look()
    ok('and not again while T3 starts its turn', len(told()) == n + 1 and mv('m_rnd')['state'] == 'working', mv('m_rnd'))
    status[rnd] = 'running'; look(); status[rnd], runid[rnd] = 'idle', 'run-1e'; result('att5', 'task-m_rnd.json', {'result': 'round', 'round': 'plan round 1.json'}); look()
    ok('the same answers are never sent twice', mv('m_rnd')['state'] == 'round' and 'goesAt' not in mv('m_rnd'), mv('m_rnd'))
    result('att5', 'task-m_rnd.json', {'result': 'round', 'round': '../secrets.json'}); (claude / 'secrets.json').write_text(json.dumps({'meta': {'tool': 'decision-wizard', 'total': 1, 'open': 0}, 'answers': []}), encoding='utf-8'); look()
    ok('a name that is not a file in wizard-rounds is not read', 'goesAt' not in mv('m_rnd'), mv('m_rnd'))
    answers(0, 'ideas', kind='brainstorm'); result('att5', 'task-m_rnd.json', {'result': 'round', 'round': 'plan round 1.json'}); look()
    ok('a brainstorm waits for you', 'goesAt' not in mv('m_rnd'), mv('m_rnd'))
    status[rnd] = 'running'; look(); older('task-m_rnd.json'); status[rnd], runid[rnd] = 'failed', 'run-2'; acts[rnd] = [{'type': 'error', 'status': 'failed', 'title': 'Provider error', 'text': 'Boom'}]; look()
    ok('one that stopped after its round says it stopped, not that it waits for answers', mv('m_rnd')['state'] == 'stopped' and mv('m_rnd').get('why') == 'Boom', mv('m_rnd'))
    status[rnd], runid[rnd] = 'running', 'run-3'; look()

    # a merge stuck on what waits in your folder
    wt = trees / 'attack-20261226-m-mrg'; commit_in(wt, 'publish.txt', 'publish\n', 'Publish')
    status[th['m_mrg']] = 'idle'; result('att5', 'task-m_mrg.json', {'result': 'done'}); look()
    mt = view('att5')['merge'].get('thread'); status[mt] = 'running'; look()
    ok('its merge starts', mv('m_mrg')['state'] == 'merging' and view('att5')['merge']['state'] == 'merging', view('att5')['merge'])
    was = (repo / 'app.txt').read_text(encoding='utf-8'); (repo / 'app.txt').write_text('yours\n', encoding='utf-8')
    (repo / 'notes.txt').write_text('left there while testing\n', encoding='utf-8')
    status[mt] = 'idle'; result('att5', 'merge-m_mrg.json', {'result': 'stuck', 'why': 'Your folder has a change that is not mine.', 'files': ['app.txt']}); back('merge'); look()
    m = view('att5')['merge']
    ok('stuck on a change of yours: why, and how many wait in your folder', m['state'] == 'stuck' and m['why'] == 'Your folder has a change that is not mine.' and m.get('dirty') == 1, m)
    n = len(sent()); look()
    ok('while they wait there, nothing is sent', len(sent()) == n and view('att5')['merge']['state'] == 'stuck')
    (repo / 'app.txt').write_text(was, encoding='utf-8'); look()
    m = view('att5')['merge']
    ok('once the file it named is put back the merge goes on by itself, whatever else waits in the folder, in the same conversation', (repo / 'notes.txt').exists() and len(sent()) == n + 1 and sent()[-1]['args'][2] == mt and 'Go on with this merge: it did not end.' in sent()[-1]['message']
       and '- Merge this branch now: attack/20261226-m-mrg' in sent()[-1]['message'] and m['state'] == 'merging' and 'dirty' not in m and 'why' not in m, (m, sent()[-1]['message'][-400:]))
    look()
    ok('once, not at every look', len(sent()) == n + 1)
    older('merge-m_mrg.json'); back('merge'); look()
    m = view('att5')['merge']
    ok('handed back with no new word: it says that, not what the try before it said', m['state'] == 'stuck' and m['why'] == 'The merge thread handed back without saying merged.' and 'dirty' not in m, m)
    n = len(sent()); look()
    ok('a folder with nothing of the merge\'s files changed moves nothing by itself', len(sent()) == n)
    (repo / 'publish.txt').write_text('yours\n', encoding='utf-8'); back('merge'); look()
    ok('with no file named, one the branch changes too is what holds it, a new one as well', view('att5')['merge'].get('dirty') == 1 and view('att5')['merge']['state'] == 'stuck' and len(sent()) == n, view('att5')['merge'])
    (repo / 'app.txt').write_text('yours\n', encoding='utf-8'); look()
    ok('one it does not touch is not counted', view('att5')['merge'].get('dirty') == 1, view('att5')['merge'])
    (repo / 'publish.txt').unlink(); look()
    ok('and does not hold it back: it goes on once the other is gone', len(sent()) == n + 1 and view('att5')['merge']['state'] == 'merging' and 'dirty' not in view('att5')['merge'], view('att5')['merge'])
    (repo / 'app.txt').write_text(was, encoding='utf-8'); (repo / 'notes.txt').unlink(); older('merge-m_mrg.json'); back('merge'); look(); n = len(sent())
    go('m_mrg'); look()
    ok('Merge it now sends it again', len(sent()) == n + 1 and 'Go on with this merge' in sent()[-1]['message'] and view('att5')['merge']['state'] == 'merging', view('att5')['merge'])
    status[mt], runid[mt] = 'failed', 'run-2'; acts[mt] = [{'type': 'system_notice', 'text': 'Claude usage limit reached. This turn is paused until the weekly limit resets in 1d 2h.', 'updatedAt': now_iso()},
                                                            {'type': 'error', 'status': 'failed', 'title': 'Usage limit reached', 'text': 'x'}]
    back('merge'); look()
    m = view('att5')['merge']
    ok('a merge the usage limit stopped says when it is back too', m['state'] == 'stopped' and abs(m.get('back', 0) - (time.time() + 26 * 3600) * 1000) < 120000 and 'why' not in m, m)

    # the last step
    runs = state(); r5 = runs['att5']
    for k in r5['tasks']: r5['tasks'][k]['state'] = 'merged'
    r5['merge'], r5['line'] = {'thread': mt, 'state': 'idle'}, []; put_state(runs)
    status[mt], runid[mt] = 'idle', 'run-3'; look()
    ok('every task in: the watcher asks Claude to finish', view('att5')['state'] == 'finishing' and 'Finish the attack, as the nullovation-city skill' in sent()[-1]['message'], sent()[-1]['message'])
    result('att5', 'finish.json', {'result': 'stuck', 'why': 'One of the full tests fails.'}); back('finish'); look()
    ok('stuck there it says why', {k: v for k, v in view('att5')['finish'].items() if k not in ('at', 'stateAt')} == {'state': 'stuck', 'why': 'One of the full tests fails.'} and isinstance(view('att5')['finish'].get('at'), int), view('att5')['finish'])
    n = len(sent()); go('finish'); look()
    ok('Carry on goes on with the last step from where it is', len(sent()) == n + 1 and sent()[-1]['args'][2] == mt and 'Go on with finishing the attack from where it is now: as the nullovation-city skill' in sent()[-1]['message']
       and 'finish.json' in sent()[-1]['message'] and set(view('att5')['finish']) == {'state', 'at', 'stateAt'} and view('att5')['finish']['state'] == 'working', (view('att5')['finish'], sent()[-1]['message']))
    status[mt] = 'running'; look(); status[mt] = 'idle'; result('att5', 'finish.json', {'result': 'committed'}); look()
    ok('and the attack ends on its word', view('att5')['state'] == 'finished', view('att5')['state'])
    for k in ('m_err', 'm_rnd', 'm_mrg'): status.pop(th[k], None)

    # ---------- a folder with files not committed (Attack UX: Methodical, Round 1, A1) ----------
    ask('dirty001', attack='attd', folder=dirty, tasks=[{'key': 'd_one', 'title': 'Draw the pond', 'kind': 'build', 'branch': 'attack/20261230-pond', 'thread': '', 'message': '# Task: Draw the pond\nProject: Garden planner'}])
    ok('an attack starts there, its task in a copy made from the last commit, and what you changed stays as it is', answer('dirty001')['ok'] and (trees / 'attack-20261230-pond' / 'app.txt').read_text(encoding='utf-8') == 'one\ntwo\nthree\n'
       and (dirty / 'app.txt').read_text(encoding='utf-8') == 'changed\n' and git(dirty, 'status', '--porcelain') == 'M app.txt', (answer('dirty001'), git(dirty, 'status', '--porcelain')))
    runs = state(); runs.pop('attd'); put_state(runs)

    # ---------- for how long each stands as it does (Attack UX: Methodical, Round 1, 5) ----------
    ask('since001', attack='att6', tasks=[{'key': 's_one', 'title': 'Count the minutes', 'kind': 'build', 'branch': 'attack/20261230-minutes', 'thread': '', 'message': '# Task: Count the minutes\nProject: Garden planner'}])
    ts, sv = answer('since001')['tasks'][0]['thread'], lambda: task_view('s_one', 'att6')
    near = lambda v, minutes=0: isinstance(v, int) and abs(time.time() * 1000 - minutes * 60000 - v) < 30000
    def change(f):
        runs = state(); f(runs['att6']); put_state(runs)
    def ago(minutes, key): change(lambda r: r['tasks']['s_one'].update({key: r['tasks']['s_one'][key] - minutes * 60000}))
    status[ts] = 'running'; look()
    ok('a task at work says since when', near(sv()['stateAt']) and 'runsAt' not in sv(), sv())
    ago(40, 'stateAt'); status[ts] = 'waiting'; bg[ts] = [{'taskId': 'b9', 'kind': 'command', 'description': 'Run the tests', 'awaited': True}]; look()
    ok('its own tests are the same stretch of work, and say since when they run', sv()['state'] == 'background' and near(sv()['stateAt'], 40) and near(sv()['runsAt']), sv())
    ago(5, 'runsAt'); look()
    ok('for as long as they run', near(sv()['runsAt'], 5) and near(sv()['stateAt'], 40), sv())
    bg.pop(ts); status[ts] = 'running'; look()
    ok('and once they are over it is at work since it began', near(sv()['stateAt'], 40) and 'runsAt' not in sv(), sv())
    status[ts] = 'idle'; result('att6', 'task-s_one.json', {'result': 'waiting', 'why': 'Which unit?'}); look()
    ok('one that waits on you, since it asked', sv()['state'] == 'waiting' and near(sv()['stateAt']), sv())
    ago(30, 'stateAt'); look(); ok('(for half an hour)', near(sv()['stateAt'], 30), sv())
    runid[ts] = 'run-2'; look()
    ok('and anew once a turn of it came and went between two looks', sv()['state'] == 'waiting' and near(sv()['stateAt']), sv())
    status[ts] = 'running'; look()
    change(lambda r: [r['tasks']['s_one'].pop(k) for k in ('stand', 'stateAt')] and r['tasks']['s_one'].update({'went': int(time.time() * 1000) - 25 * 60000})); look()
    ok('one a watcher from before left at work takes the time that one kept', near(sv()['stateAt'], 25), sv())
    commit_in(trees / 'attack-20261230-minutes', 'minutes.txt', 'm\n', 'Minutes'); status[ts] = 'idle'; result('att6', 'task-s_one.json', {'result': 'done'}); look()
    m6 = view('att6')['merge']['thread']; status[m6] = 'running'; look()
    change(lambda r: r['merge'].update({'sent': r['merge']['sent'] - 60000, 'at': r['merge']['at'] - 12 * 60000, 'stateAt': r['merge']['stateAt'] - 12 * 60000}))
    status[m6] = 'idle'; result('att6', 'merge-s_one.json', {'result': 'stuck', 'why': 'Both change the same line.'}); look()
    ok('a merge that got stuck says since when, and still when it began', view('att6')['merge']['state'] == 'stuck' and near(view('att6')['merge']['stateAt']) and near(view('att6')['merge']['at'], 12), view('att6')['merge'])
    git(repo, 'merge', '--squash', '-q', 'attack/20261230-minutes'); result('att6', 'merge-s_one.json', {'result': 'merged', 'commit': commit_in(repo, 'VERSION', '1.2.0\n', 'Minutes (1.2.0)'), 'version': '1.2.0'}); look()
    result('att6', 'finish.json', {'result': 'stuck', 'why': 'A test fails.'}); change(lambda r: r['finish'].update({'sent': r['finish']['sent'] - 60000, 'stateAt': r['finish']['stateAt'] - 60000})); look()
    ok('and so does the last step', view('att6')['finish']['state'] == 'stuck' and near(view('att6')['finish']['stateAt']), view('att6')['finish'])
    runs = state(); runs.pop('att6'); put_state(runs)

    # ---------- T3 closed ----------
    (trees / 'DOWN').write_text('x')
    runs = state(); runs.pop('att3', None); put_state(runs)
    r = ask('attack04', attack='att4', tasks=[dict(TASKS[0], key='t_down', branch='attack/20261218-down-down')])
    ok('with T3 closed, nothing starts and it says T3 is not running', answer('attack04')['ok'] is False and answer('attack04').get('down') is True and 'not running' in answer('attack04')['error'], answer('attack04'))
    ok('and no attack is kept', 'att4' not in state())
    t3_open(False); look()
    ok('with T3 closed the watcher still says the attacks it keeps, moving none', watch()['running'] is False and [a['id'] for a in watch()['attacks']] == ['att1', 'att5'])
finally:
    httpd.shutdown()
    shutil.rmtree(work, ignore_errors=True)
print('no console errors (this pass has no browser)')
