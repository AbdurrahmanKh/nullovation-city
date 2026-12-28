"""Pass 111: each finished task tried early with what is already merged, as the T3 watcher does it (1.0.22, his task "Try
each finished task early with what is already merged": "Each finished task should be tried at once with everything merged
so far, tests included, without touching my folder."). A finished task whose branch lacks something merged is asked, in
its own conversation and its own copy, to merge the base in and run the tests, and joins the line only once it says it
fits and git agrees; after that git alone compares it with each new merge, and only a clash git finds is tried again. The
rest of the line goes on meanwhile. Two tasks that want opposite things wait on you, with what they disagree about and
how Claude would settle it, and your yes goes back in the watcher's words. Against a fake t3 command that makes real git
worktrees, a fake T3 server and a real git repository, where the clashes are real."""
import http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time
from testkit import ROOT, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-try-'))
home, local, claude = work / 'home', work / 'local', work / 'Claude-Hooks'
t3home, repo, trees = home / '.t3', work / 'garden', work / 'worktrees'
for d in (home / '.claude', local, claude / 't3', t3home / 'bin', t3home / 'userdata', repo, trees):
    d.mkdir(parents=True, exist_ok=True)
(t3home / 'userdata' / 'environment-id').write_text('env-1234\n', encoding='utf-8')
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1',
           GIT_AUTHOR_NAME='Test Person', GIT_AUTHOR_EMAIL='test@example.com', GIT_COMMITTER_NAME='Test Person', GIT_COMMITTER_EMAIL='test@example.com')
env.pop('T3CODE_HOME', None)
def git(folder, *args): return subprocess.run(['git', '-C', str(folder), *args], env=env, capture_output=True, text=True).stdout.strip()
git(repo, 'init', '-q', '-b', 'main')
(repo / 'app.txt').write_text('one\ntwo\nthree\nfour\nfive\nsix\nseven\neight\nnine\n', encoding='utf-8')
git(repo, 'add', '.'); git(repo, 'commit', '-q', '-m', 'Start')

# ---------- the fake t3 command: a thread named in REFUSE takes nothing ----------
LOG, REFUSE, FAKE_T3, WRAP = work / 't3-calls.json', work / 'refuse.txt', work / 'fake_t3.py', work / 'wrap.py'
FAKE_T3.write_text(r'''import json, os, subprocess, sys
log, trees, refuse = sys.argv[1], sys.argv[2], sys.argv[3]; args = sys.argv[4:]
calls = json.load(open(log)) if os.path.exists(log) else []
msg = sys.stdin.read() if '-' in args else ''
calls.append({'args': args, 'message': msg}); json.dump(calls, open(log, 'w'))
if args[:3] == ['auth', 'session', 'issue']:
    print(json.dumps({'sessionId': 'sess-1', 'token': 'rd-1', 'expiresAt': '2099-01-01T00:00:00.000Z'})); sys.exit(0)
if args[:2] == ['auth', 'session']: print('[]'); sys.exit(0)
if args[:2] == ['thread', 'start']:
    n = len([c for c in calls if c['args'][:2] == ['thread', 'start']])
    if '--worktree' in args:
        base, branch = args[args.index('--worktree') + 1], args[args.index('--branch') + 1]
        r = subprocess.run(['git', '-C', args[2], 'worktree', 'add', '-q', '-b', branch, os.path.join(trees, branch.replace('/', '-')), base], capture_output=True, text=True)
        if r.returncode: sys.stderr.write(r.stderr); sys.exit(1)
        print(json.dumps({'threadId': 'mcp:th-%d' % n, 'projectId': 'p-g', 'runId': 'r'})); sys.exit(0)
    print(json.dumps({'threadId': 'mcp:merge-%d' % n, 'projectId': 'p-g', 'runId': 'r'})); sys.exit(0)
if args[:2] == ['thread', 'send']:
    if os.path.exists(refuse) and args[2] in open(refuse).read().split(): sys.stderr.write('Thread was not found.\n'); sys.exit(1)
    print(json.dumps({'ok': True})); sys.exit(0)
sys.exit(2)
''', encoding='utf-8')
WRAP.write_text(f'import runpy, sys\nsys.argv = [{str(FAKE_T3)!r}, {str(LOG)!r}, {str(trees)!r}, {str(REFUSE)!r}] + sys.argv[1:]\nrunpy.run_path({str(FAKE_T3)!r}, run_name="__main__")\n', encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{WRAP}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
sends = lambda: [c for c in (json.loads(LOG.read_text()) if LOG.exists() else []) if c['args'][:2] == ['thread', 'send']]
to = lambda tid: [c['message'] for c in sends() if c['args'][2] == tid]

# ---------- the fake T3 server: each thread's state ----------
now_iso = lambda: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())
status, bg, pend, acts = {}, {}, {}, {}   # thread -> its status, its background commands, the requests T3 holds for you, its latest items
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0))); m, rid = body.get('method'), body.get('id')
        out = {'items': []}
        if m == 'tools/call':
            name, args = body['params']['name'], body['params'].get('arguments', {})
            if name == 't3_project_list': out = {'projects': [{'id': 'p-g', 'workspaceRoot': str(repo)}]}
            elif name == 't3_thread_list': out = {'threads': [{'threadId': k, 'title': k, 'status': v, 'providerInstanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'projectId': 'p-g',
                                                              'updatedAt': now_iso(), 'createdAt': now_iso(), 'itemCount': 0, 'pendingBackgroundTasks': bg.get(k, []), 'latestRunId': 'run-1'} for k, v in status.items()]}
            elif name == 't3_pending_request': out = {'requestIds': []}
            elif name == 't3_thread_read': out = {'thread': {'threadId': args['threadId'], 'pendingRequestCount': pend.get(args['threadId'], 0)}, 'items': acts.get(args['threadId'], [])}
        res = {'protocolVersion': '2025-06-18'} if m == 'initialize' else {'content': [{'type': 'text', 'text': json.dumps(out)}]}
        data = json.dumps({'jsonrpc': '2.0', 'id': rid, 'result': res}).encode() if rid is not None else b''
        self.send_response(200 if rid is not None else 202); self.send_header('Mcp-Session-Id', 'mcp-1'); self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
(t3home / 'userdata' / 'server-runtime.json').write_text(json.dumps({'version': 1, 'pid': os.getpid(), 'origin': f'http://127.0.0.1:{httpd.server_address[1]}', 'serverVersion': '0.1.17'}), encoding='utf-8')
helper = lambda *a: subprocess.run([sys.executable, str(SETUP), *a], env=env, capture_output=True, timeout=120, stdin=subprocess.DEVNULL)
def look(n=1):
    for _ in range(n): helper('watch', '--once')
STATE = local / 'Nullovation City' / 't3-attacks.json'
ms = lambda: int(time.time() * 1000)
seq = iter(range(1000))
def write(name, kind, d):
    ident = 'ask%05d' % next(seq)
    (claude / 't3' / (name + '-' + ident + '.json')).write_text(json.dumps({'app': 'nullovation-city', 'kind': kind, 'version': 1, 'id': ident, 'at': ms(), **d}), encoding='utf-8')
    return ident
def attack(aid, tasks):
    ident = write('attack', 't3-attack', {'attack': aid, 'project': 'Garden planner', 'folder': str(repo), 'tasks': tasks})
    helper('open', 'nullovation-t3:attack/' + ident)
    return {t['key']: t['thread'] for t in json.loads((claude / 't3' / (ident + '.done.json')).read_text(encoding='utf-8'))['tasks']}
def go(aid, key): write('go', 't3-attack-go', {'attack': aid, 'key': key})
rfile = lambda aid, name: claude / 't3' / ('attack-' + aid) / name
def result(aid, name, d): rfile(aid, name).write_text(json.dumps(d), encoding='utf-8')
view = lambda aid: next(a for a in json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))['attacks'] if a['id'] == aid)
tv = lambda aid, key: next(t for t in view(aid)['tasks'] if t['key'] == key)
T = lambda key, title: {'key': key, 'title': title, 'kind': 'build', 'branch': 'attack/20261226-' + key, 'thread': '', 'message': '# Task: ' + title + '\nProject: Garden planner'}
copy = lambda key: trees / ('attack-20261226-' + key)
def edit(path, was, now):                                 # one line of the app changed, as a task does
    f = pathlib.Path(path) / 'app.txt'; f.write_text(f.read_text(encoding='utf-8').replace(was + '\n', now + '\n'), encoding='utf-8')
def commit(path, msg): git(path, 'add', '-A'); git(path, 'commit', '-q', '-m', msg); return git(path, 'rev-parse', 'HEAD')
def done(aid, key, th): status[th[key]] = 'idle'; result(aid, 'task-' + key + '.json', {'result': 'done'}); look()
def merged(aid, key, version):                            # Claude merges it in your folder and says so
    git(repo, 'merge', '--squash', '-q', 'attack/20261226-' + key); (repo / 'VERSION').write_text(version + '\n', encoding='utf-8')
    result(aid, 'merge-' + key + '.json', {'result': 'merged', 'commit': commit(repo, key + ' (' + version + ')'), 'version': version})
    status[view(aid)['merge']['thread']] = 'idle'; look()
def fits(aid, key): git(copy(key), 'merge', '-q', '--no-edit', 'main'); result(aid, 'try-' + key + '.json', {'result': 'fits'})
def later(aid, key, by=60000):                            # as if the watcher had asked a minute ago
    runs = json.loads(STATE.read_text(encoding='utf-8')); t = runs['attacks'][aid]['tasks'][key]
    for k in ('asked', 'went'): t[k] = t[k] - by if k in t else ms() - by
    STATE.write_text(json.dumps(runs), encoding='utf-8')
def older(p, by=600): os.utime(p, (time.time() - by, time.time() - by))

try:
    ok('--help says a finished task is tried early, and when you hear of it', b'You hear of it only when two tasks want opposite things' in helper('--help').stdout)
    # ---------- tried at once, in its own copy ----------
    th = attack('at1', [T('beds', 'Draw the beds on a grid'), T('icons', 'Add plant icons'), T('water', 'Tune the watering'), T('size', 'Drag a bed to any size'), T('gate', 'Paint the gate')])
    status.update({v: 'running' for v in th.values()}); look()
    edit(copy('beds'), 'one', 'one, a grid'); commit(copy('beds'), 'Beds'); done('at1', 'beds', th)
    mt = view('at1')['merge']['thread']; status[mt] = 'running'
    ok('with nothing merged yet there is nothing to try: the first to finish merges at once', tv('at1', 'beds')['state'] == 'merging' and not sends(), view('at1'))
    (copy('icons') / 'icons.txt').write_text('icons\n', encoding='utf-8'); commit(copy('icons'), 'Icons'); done('at1', 'icons', th)
    edit(copy('water'), 'nine', 'nine, watered'); commit(copy('water'), 'Water'); done('at1', 'water', th)
    ok('two more finish while it merges: nothing merged that they lack, so they wait in line', view('at1')['line'] == ['icons', 'water'] and not sends(), view('at1')['line'])
    merged('at1', 'beds', '1.0.1')
    ok('once it is in, both are tried with it at once, each in its own conversation', tv('at1', 'beds')['state'] == 'merged' and [tv('at1', k)['state'] for k in ('icons', 'water')] == ['trying'] * 2 and [len(to(th[k])) for k in ('icons', 'water')] == [1, 1], view('at1'))
    m = to(th['icons'])[0]
    ok('in the watcher\'s words: its own copy, never your folder, the tests, what was merged, its result file', m.startswith('This task is finished. Before its turn to merge comes, try it with what is merged already. Do it in your own copy of the folder, never in ' + str(repo))
       and 'merge main into your branch' in m and 'run the tests for what changed' in m and '- Merged since: Draw the beds on a grid (1.0.1)\n' in m and str(rfile('at1', 'try-icons.json')) in m, m)
    ok('and that only two tasks wanting opposite things are yours to hear of', 'Only when this task and a merged one want opposite things, so both cannot stay, is it for the user to say.' in m)
    ok('nothing is merged meanwhile, and your folder is as the last merge left it', view('at1')['line'] == [] and 'current' not in view('at1')['merge'] and not git(repo, 'status', '--porcelain'), view('at1')['merge'])
    look()
    ok('until T3 starts their turn it says so, and nothing is asked twice', [tv('at1', k)['state'] for k in ('icons', 'water')] == ['trying'] * 2 and len(sends()) == 2)
    status[th['icons']] = 'running'; status[th['water']] = 'waiting'; bg[th['water']] = [{'taskId': 'b', 'kind': 'command', 'description': 'Run the garden tests', 'awaited': True}]; look()
    ok('at it, and running its tests: still being tried, saying what runs', tv('at1', 'icons')['state'] == 'trying' and 'why' not in tv('at1', 'icons') and (tv('at1', 'water')['state'], tv('at1', 'water').get('why')) == ('trying', 'Run the garden tests'), view('at1')['tasks'])
    pend[th['water']] = 1; look()
    ok('one that asks for your OK in it waits on you', tv('at1', 'water')['state'] == 'waiting', tv('at1', 'water'))
    pend.clear(); bg.clear(); status[th['water']] = 'running'; look()

    # ---------- it fits: into the line; git alone checks it from there ----------
    status[th['water']] = 'idle'; fits('at1', 'water'); look()
    ok('the first that fits merges next, though it finished second: a try never holds up the line', tv('at1', 'water')['state'] == 'merging' and tv('at1', 'icons')['state'] == 'trying', view('at1'))
    status[mt] = 'running'; status[th['icons']] = 'idle'; fits('at1', 'icons'); look()
    ok('the other waits in line, and when it was found to fit is said, so the city tells you nothing of that turn', tv('at1', 'icons')['state'] == 'done' and view('at1')['line'] == ['icons'] and abs(tv('at1', 'icons')['triedAt'] - ms()) < 60000, tv('at1', 'icons'))
    n = len(sends()); merged('at1', 'water', '1.0.2')
    ok('tried once and git finding no clash with the merge since: it merges, not tried again', tv('at1', 'icons')['state'] == 'merging' and len(sends()) == n + 1 and sends()[-1]['args'][2] == mt, (tv('at1', 'icons'), sends()[-1]))

    # ---------- a clash git finds later is tried again, quietly ----------
    status[mt] = 'running'
    edit(copy('gate'), 'five', 'five, painted'); commit(copy('gate'), 'Gate'); done('at1', 'gate', th)
    ok('one that finishes with two merged before it is tried at once, with both', tv('at1', 'gate')['state'] == 'trying' and '- Merged since: Draw the beds on a grid (1.0.1); Tune the watering (1.0.2)\n' in to(th['gate'])[0], to(th['gate']))
    fits('at1', 'gate'); look()
    ok('it fits, second in line', view('at1')['line'] == ['gate'] and tv('at1', 'gate')['state'] == 'done')
    git(repo, 'merge', '--squash', '-q', 'attack/20261226-icons'); edit(repo, 'five', 'five, with a plant'); head = commit(repo, 'Icons (1.0.3)')
    result('at1', 'merge-icons.json', {'result': 'merged', 'commit': head, 'version': '1.0.3'}); status[mt] = 'idle'; look()
    ok('a merge since that clashes with it: git sees it with no folder touched, and Claude is at it again, never the merge thread', tv('at1', 'gate')['state'] == 'trying' and len(to(th['gate'])) == 2 and 'Merged since: Add plant icons (1.0.3)' in to(th['gate'])[1]
       and 'current' not in view('at1')['merge'] and not git(repo, 'status', '--porcelain') and git(repo, 'rev-parse', 'HEAD') == head, (tv('at1', 'gate'), to(th['gate'])[-1:]))
    ok('what its earlier try said is gone', not rfile('at1', 'try-gate.json').exists())
    status[th['gate']] = 'running'; look()
    ok('you are not told: its row only says it is being tried', tv('at1', 'gate')['state'] == 'trying' and not {'why', 'with', 'settle'} & set(tv('at1', 'gate')), tv('at1', 'gate'))

    # it says it fits, but its branch does not have what is merged
    status[th['gate']] = 'idle'; result('at1', 'try-gate.json', {'result': 'fits'}); look(); later('at1', 'gate'); look()
    ok('its word is checked: a branch without what is merged is not in line', tv('at1', 'gate')['state'] == 'stopped' and tv('at1', 'gate')['why'] == 'It says it fits, but its branch does not have all that is merged.' and view('at1')['line'] == [], tv('at1', 'gate'))
    go('at1', 'gate'); look()
    ok('Carry on asks for the try again, not for the task', tv('at1', 'gate')['state'] == 'trying' and to(th['gate'])[-1].startswith('Go on trying this task with what is merged already') and 'try-gate.json' in to(th['gate'])[-1], to(th['gate'])[-1])
    status[th['gate']] = 'running'; look(); rfile('at1', 'try-gate.json').unlink(); status[th['gate']] = 'idle'; later('at1', 'gate'); look()
    ok('a turn that ends with no word says that', tv('at1', 'gate')['state'] == 'stopped' and tv('at1', 'gate')['why'] == 'Its turn ended without saying whether it fits with what is merged.', tv('at1', 'gate'))
    status[th['gate']] = 'failed'; acts[th['gate']] = [{'type': 'system_notice', 'text': 'Claude usage limit reached. This turn is paused until the 5-hour limit resets in 2h 0m.', 'updatedAt': now_iso()},
                                                       {'type': 'error', 'status': 'failed', 'title': 'Usage limit reached', 'text': 'x'}]; look()
    ok('one the usage limit stopped says when it is back', tv('at1', 'gate')['state'] == 'stopped' and abs(tv('at1', 'gate').get('back', 0) - ms() - 7200000) < 120000, tv('at1', 'gate'))
    acts.clear(); status[th['gate']] = 'idle'
    git(copy('gate'), 'merge', '-q', '--no-edit', 'main'); f = copy('gate') / 'app.txt'
    ok('(the clash is a real one)', '<<<<<<<' in f.read_text(encoding='utf-8'))
    f.write_text((repo / 'app.txt').read_text(encoding='utf-8').replace('five, with a plant', 'five, painted, with a plant'), encoding='utf-8'); commit(copy('gate'), 'With the plants')
    result('at1', 'try-gate.json', {'result': 'fits'}); look()
    ok('settled by Claude, it merges as any', tv('at1', 'gate')['state'] == 'merging' and 'why' not in tv('at1', 'gate') and 'back' not in tv('at1', 'gate'), tv('at1', 'gate'))
    status[mt] = 'running'

    # ---------- two tasks that want opposite things ----------
    edit(copy('size'), 'one', 'one, any size'); commit(copy('size'), 'Any size'); done('at1', 'size', th)
    WHY = 'The grid gives every bed one size. This task lets you drag a bed to any size.'
    status[th['size']] = 'idle'; result('at1', 'try-size.json', {'result': 'clash', 'with': 'Draw the beds on a grid', 'why': WHY.replace('. ', '.\n '), 'settle': 'Keep the grid, and let a bed take several squares.'}); look()
    t = tv('at1', 'size')
    ok('it waits on you, with the other task, what they disagree about, and how Claude would settle it', t['state'] == 'clash' and t['with'] == 'Draw the beds on a grid' and t['why'] == WHY and t['settle'] == 'Keep the grid, and let a bed take several squares.', t)
    merged('at1', 'gate', '1.0.4')
    ok('the rest merge on meanwhile, and the attack waits for it before the push', tv('at1', 'gate')['state'] == 'merged' and tv('at1', 'size')['state'] == 'clash' and view('at1')['state'] == 'running' and 'current' not in view('at1')['merge'], view('at1'))
    n = len(sends()); look(2)
    ok('waiting, nothing is asked by itself', len(sends()) == n and tv('at1', 'size')['state'] == 'clash')
    status[th['size']] = 'running'; look()
    ok('talking to Claude about it: it is at it again', tv('at1', 'size')['state'] == 'trying' and 'with' not in tv('at1', 'size'), tv('at1', 'size'))
    older(rfile('at1', 'try-size.json')); status[th['size']] = 'idle'; look()
    ok('a talk that settles nothing leaves it waiting on you, as before', tv('at1', 'size')['state'] == 'clash' and tv('at1', 'size')['why'] == WHY, tv('at1', 'size'))
    go('at1', 'size'); look()
    ok('your yes goes into its conversation, in the watcher\'s words, never Claude\'s own read back', len(to(th['size'])) == 2 and to(th['size'])[-1].startswith('The user agrees: settle the clash the way you wrote in your result file') and 'several squares' not in to(th['size'])[-1], to(th['size'])[-1])
    look()
    ok('once, and it is being tried, not waiting', len(to(th['size'])) == 2 and tv('at1', 'size')['state'] == 'trying' and 'settle' not in tv('at1', 'size'), tv('at1', 'size'))
    status[th['size']] = 'running'; look()
    git(copy('size'), 'merge', '-q', '--no-edit', 'main')
    (copy('size') / 'app.txt').write_text((repo / 'app.txt').read_text(encoding='utf-8').replace('one, a grid', 'one, a grid of any size'), encoding='utf-8'); commit(copy('size'), 'Several squares')
    result('at1', 'try-size.json', {'result': 'fits'}); status[th['size']] = 'idle'; look()
    ok('settled, it merges', tv('at1', 'size')['state'] == 'merging', tv('at1', 'size'))
    status[mt] = 'running'; merged('at1', 'size', '1.0.5')
    ok('and with every task in, the last step comes', view('at1')['state'] == 'finishing' and 'Finish the attack' in sends()[-1]['message'], view('at1')['state'])
    ok('no merge ever met a clash in your folder: both sides\' work is there', (repo / 'app.txt').read_text(encoding='utf-8') == 'one, a grid of any size\ntwo\nthree\nfour\nfive, painted, with a plant\nsix\nseven\neight\nnine, watered\n', (repo / 'app.txt').read_text(encoding='utf-8'))
    result('at1', 'finish.json', {'result': 'committed'}); look()
    ok('and it is over', view('at1')['state'] == 'finished')

    # ---------- where only you can say, a try T3 does not take, and letting go of one ----------
    status.clear(); th = attack('at2', [T('a', 'Compost'), T('b', 'Seeds'), T('c', 'Hoses'), T('d', 'Trellis')]); status.update({v: 'running' for v in th.values()}); look()
    edit(copy('a'), 'two', 'two, compost'); commit(copy('a'), 'Compost'); done('at2', 'a', th); mt = view('at2')['merge']['thread']; status[mt] = 'running'
    for k, line in (('b', 'three'), ('c', 'four'), ('d', 'six')): edit(copy(k), line, line + ', ' + k); commit(copy(k), k); done('at2', k, th)
    REFUSE.write_text(th['b'], encoding='utf-8'); merged('at2', 'a', '1.1.0')
    ok('a try T3 does not take holds nothing up: it merges as before', tv('at2', 'b')['state'] == 'merging' and [tv('at2', k)['state'] for k in 'cd'] == ['trying'] * 2, view('at2')['tasks'])
    status[mt] = 'running'; result('at2', 'try-c.json', {'result': 'clash', 'with': 'Compost', 'why': 'Compost takes the corner this task gives the hoses.'}); look()
    t = tv('at2', 'c'); n = len(sends()); go('at2', 'c'); look()
    ok('one Claude cannot settle says so by having no way, and a press of nothing sends nothing', t['state'] == 'clash' and 'settle' not in t and len(sends()) == n and tv('at2', 'c')['state'] == 'clash', t)
    write('let', 't3-attack-let', {'attack': 'at2', 'do': 'let', 'key': 'c'}); look()
    t = tv('at2', 'c')
    ok('it can be let go of as any, its branch keeping the work', t['state'] == 'let' and t['work'] == 1 and not {'with', 'why', 'settle'} & set(t), t)
    status[th['d']] = 'running'; look(); status[th['d']] = 'failed'; acts[th['d']] = [{'type': 'error', 'status': 'failed', 'title': 'Provider error', 'text': 'API Error: 529 Overloaded'}]; look()
    ok('one that stops in its try says why, in T3\'s words', tv('at2', 'd')['state'] == 'stopped' and tv('at2', 'd')['why'] == 'API Error: 529 Overloaded', tv('at2', 'd'))
    status[th['d']] = 'idle'; fits('at2', 'd'); look(); merged('at2', 'b', '1.1.1')
    ok('and once it fits it goes on', tv('at2', 'd')['state'] == 'merging', tv('at2', 'd'))
finally:
    httpd.shutdown()
    subprocess.run(['git', '-C', str(repo), 'worktree', 'prune'], capture_output=True)
    shutil.rmtree(work, ignore_errors=True)
print('no console errors (this pass has no browser)')
