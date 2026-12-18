"""Pass 98: an attack, as the T3 helper and its watcher run it (1.0.0, The New Attack System; docs/attack-plan.md). The
city's ask, t3/attack-<id>.json, is taken once through its nullovation-t3:attack/<id> link: every task's thread starts
in its own copy of the building's folder on its own branch (t3 thread start ... --worktree main --branch <branch>), or
goes on in the task's own thread, told to move into its own copy first; the watcher then keeps the attack in AppData,
puts each task in line once its turn has ended, its result file says done and git shows commits on its branch, sends one
merge at a time into the attack's merge thread in the building's folder itself, the next only once Claude says merged
and git shows the commit on main; it sends back a commit that credits Claude; it drops a merged task's copy and branch;
and once every task is merged it asks Claude to finish, and ends the attack on its word. It also answers the Attack
popup's folder checks. Against a fake t3 command that makes real git worktrees, a fake T3 server for the watcher's look,
and a real git repository."""
import http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time
from testkit import ROOT

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(tempfile.mkdtemp(prefix='nc-attack-'))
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
                                                          'updatedAt': now_iso(), 'createdAt': now_iso(), 'itemCount': 0, 'pendingBackgroundTasks': bg.get(k, [])} for k, v in status.items()]}
        elif name == 't3_pending_request': out = {'requestIds': []}
        elif name == 't3_thread_read': out = {'thread': {'threadId': args['threadId'], 'pendingRequestCount': pend.get(args['threadId'], 0)}, 'items': []}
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
                                                                'folders': [str(repo), str(nogit), str(dirty), str(work / 'gone'), 'not absolute']}), encoding='utf-8')
    look(); w = watch()
    f = (w or {}).get('folders', {})
    ok('the watcher says it runs attacks', w and w.get('attacking') == 1, w and w.get('attacking'))
    ok('a repository with a commit, on a branch, nothing uncommitted, can be attacked', f.get(str(repo), {}).get('ok') is True and f[str(repo)].get('branch') == 'main', f.get(str(repo)))
    ok('a folder with no git cannot, and says so', f.get(str(nogit), {}).get('ok') is False and f[str(nogit)].get('why') == 'Its folder has no git.', f.get(str(nogit)))
    ok('one with a change not committed cannot, and says to commit it', f.get(str(dirty), {}).get('ok') is False and f[str(dirty)].get('why') == 'Its folder has 1 change not committed: commit it first.', f.get(str(dirty)))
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
    r = ask('refuse04', folder=dirty)
    ok('a folder with a change not committed is refused', 'commit it first' in answer('refuse04')['error'], answer('refuse04'))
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
    ok('a second attack while one runs is refused', answer('attack02')['ok'] is False and 'running already' in answer('attack02')['error'], answer('attack02'))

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
    ok('answered and built, it merges next', task_view('t_save')['state'] == 'merging' and view()['merge']['current'] == 't_save')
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

    # ---------- T3 closed ----------
    (trees / 'DOWN').write_text('x')
    runs = state(); runs.pop('att3', None); put_state(runs)
    r = ask('attack04', attack='att4', tasks=[dict(TASKS[0], key='t_down', branch='attack/20261218-down-down')])
    ok('with T3 closed, nothing starts and it says T3 is not running', answer('attack04')['ok'] is False and answer('attack04').get('down') is True and 'not running' in answer('attack04')['error'], answer('attack04'))
    ok('and no attack is kept', 'att4' not in state())
    t3_open(False); look()
    ok('with T3 closed the watcher still says the attacks it keeps, moving none', watch()['running'] is False and [a['id'] for a in watch()['attacks']] == ['att1'])
finally:
    httpd.shutdown()
    shutil.rmtree(work, ignore_errors=True)
print('no console errors (this pass has no browser)')
