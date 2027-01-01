"""Pass 111: a finished task joins the line as it is, and its merge joins it with what is merged, as the T3 watcher does it
(his task "Analyze whether an attack should try tasks before they merge": "Why try before the merge? Maybe everything
should be tried once, after the merge, as the merge task's job."; Trying Before the Merge, Round 1, A1: "At its merge",
A1a: "Never"). Nothing is asked of a finished task's own conversation: not when something is merged that its branch
lacks, and not after a merge git finds a clash with. The merge thread is told that joining the two is its own, and what
the task asked for. Two tasks that want opposite things are found there: the merge thread takes its merge back out of
the folder and says what they disagree about, the task steps aside and waits on you, and the next one merges. Your yes
puts it back in line, and its merge is told you agree, never its own words read back. Said in the task's own
conversation instead, it goes back in line once that turn ends. A merge still in the folder is stuck there instead, and
an attack from a watcher that tried each task first goes on. Against a fake t3 command that makes real git worktrees, a
fake T3 server and a real git repository, where the clashes are real."""
import http.server, json, os, pathlib, shutil, subprocess, sys, threading, time
from testkit import Helper, ROOT, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

work = pathlib.Path(work_dir(prefix='nc-join-'))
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

# ---------- the fake t3 command ----------
LOG, FAKE_T3, WRAP = work / 't3-calls.json', work / 'fake_t3.py', work / 'wrap.py'
FAKE_T3.write_text(r'''import json, os, subprocess, sys
log, trees = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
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
if args[:2] == ['thread', 'send']: print(json.dumps({'ok': True})); sys.exit(0)
sys.exit(2)
''', encoding='utf-8')
WRAP.write_text(f'import runpy, sys\nsys.argv = [{str(FAKE_T3)!r}, {str(LOG)!r}, {str(trees)!r}] + sys.argv[1:]\nrunpy.run_path({str(FAKE_T3)!r}, run_name="__main__")\n', encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{WRAP}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
calls = lambda: json.loads(LOG.read_text()) if LOG.exists() else []
sends = lambda: [c for c in calls() if c['args'][:2] == ['thread', 'send']]
to = lambda tid: [c['message'] for c in sends() if c['args'][2] == tid]
asked = lambda: [c['message'] for c in calls() if c['args'][:2] in (['thread', 'send'], ['thread', 'start']) and '--worktree' not in c['args']]      # what the merge thread was asked, its first prompt too

# ---------- the fake T3 server: each thread's state ----------
now_iso = lambda: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())
status = {}                                               # thread -> its status
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0))); m, rid = body.get('method'), body.get('id')
        out = {'items': []}
        if m == 'tools/call':
            name, args = body['params']['name'], body['params'].get('arguments', {})
            if name == 't3_project_list': out = {'projects': [{'id': 'p-g', 'workspaceRoot': str(repo)}]}
            elif name == 't3_thread_list': out = {'threads': [{'threadId': k, 'title': k, 'status': v, 'providerInstanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'projectId': 'p-g',
                                                              'updatedAt': now_iso(), 'createdAt': now_iso(), 'itemCount': 0, 'pendingBackgroundTasks': [], 'latestRunId': 'run-1'} for k, v in status.items()]}
            elif name == 't3_pending_request': out = {'requestIds': []}
            elif name == 't3_thread_read': out = {'thread': {'threadId': args['threadId'], 'pendingRequestCount': 0}, 'items': []}
        res = {'protocolVersion': '2025-06-18'} if m == 'initialize' else {'content': [{'type': 'text', 'text': json.dumps(out)}]}
        data = json.dumps({'jsonrpc': '2.0', 'id': rid, 'result': res}).encode() if rid is not None else b''
        self.send_response(200 if rid is not None else 202); self.send_header('Mcp-Session-Id', 'mcp-1'); self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
(t3home / 'userdata' / 'server-runtime.json').write_text(json.dumps({'version': 1, 'pid': os.getpid(), 'origin': f'http://127.0.0.1:{httpd.server_address[1]}', 'serverVersion': '0.1.17'}), encoding='utf-8')
helper = Helper(env)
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
BR = 'attack/20261226-'
T = lambda key, title: {'key': key, 'title': title, 'kind': 'build', 'branch': BR + key, 'thread': '', 'message': '# Task: ' + title + '\nProject: Garden planner\n\nAsked in the words of ' + key + '.'}
copy = lambda key: trees / (BR + key).replace('/', '-')
app = lambda path=repo: (pathlib.Path(path) / 'app.txt').read_text(encoding='utf-8')
def edit(path, was, now):                                 # one line of the app changed, as a task does
    f = pathlib.Path(path) / 'app.txt'; f.write_text(f.read_text(encoding='utf-8').replace(was + '\n', now + '\n'), encoding='utf-8')
def commit(path, msg): git(path, 'add', '-A'); git(path, 'commit', '-q', '-m', msg); return git(path, 'rev-parse', 'HEAD')
def done(aid, key, th): status[th[key]] = 'idle'; result(aid, 'task-' + key + '.json', {'result': 'done'}); look()
def squash(key): git(repo, 'merge', '--squash', '-q', BR + key)       # as the merge thread does it, in your folder
def says_merged(aid, key, version):                       # Claude commits what is in your folder and says so
    (repo / 'VERSION').write_text(version + '\n', encoding='utf-8')
    result(aid, 'merge-' + key + '.json', {'result': 'merged', 'commit': commit(repo, key + ' (' + version + ')'), 'version': version})
    status[view(aid)['merge']['thread']] = 'idle'; look()
def merged(aid, key, version): squash(key); says_merged(aid, key, version)
def back_out(): git(repo, 'restore', '--staged', '--worktree', '--source=HEAD', '--', 'app.txt')      # its merge taken back out of your folder, file by file
def says_clash(aid, key, **words):
    result(aid, 'merge-' + key + '.json', {'result': 'clash', **words}); status[view(aid)['merge']['thread']] = 'idle'; look()
def change(fn):                                           # what the watcher keeps of the attacks, changed by hand
    runs = json.loads(STATE.read_text(encoding='utf-8')); fn(runs['attacks']); STATE.write_text(json.dumps(runs), encoding='utf-8')
def later(aid, by=60000): change(lambda runs: runs[aid]['merge'].update(sent=runs[aid]['merge']['sent'] - by))      # as if its merge had been asked for a minute ago
clashes = lambda key: subprocess.run(['git', '-C', str(repo), 'merge-tree', '--write-tree', '--name-only', 'main', BR + key], env=env, capture_output=True).returncode == 1

try:
    # ---------- a finished task goes in line as it is ----------
    th = attack('at1', [T('beds', 'Draw the beds on a grid'), T('icons', 'Add plant icons'), T('water', 'Tune the watering'), T('size', 'Drag a bed to any size'), T('gate', 'Paint the gate')])
    status.update({v: 'running' for v in th.values()}); look()
    edit(copy('beds'), 'one', 'one, a grid'); commit(copy('beds'), 'Beds'); done('at1', 'beds', th)
    mt = view('at1')['merge']['thread']; status[mt] = 'running'
    ok('the first to finish merges at once', tv('at1', 'beds')['state'] == 'merging' and not sends(), view('at1'))
    (copy('icons') / 'icons.txt').write_text('icons\n', encoding='utf-8'); commit(copy('icons'), 'Icons'); done('at1', 'icons', th)
    edit(copy('water'), 'nine', 'nine, watered'); commit(copy('water'), 'Water'); done('at1', 'water', th)
    ok('two more finish while it merges: they wait in line, in the order they finished', view('at1')['line'] == ['icons', 'water'] and not sends(), view('at1')['line'])
    merged('at1', 'beds', '1.0.1'); status[mt] = 'running'
    ok('once it is in, the next one merges at once, though its branch lacks what was just merged', tv('at1', 'beds')['state'] == 'merged' and tv('at1', 'icons')['state'] == 'merging' and view('at1')['line'] == ['water'], view('at1'))
    ok('nothing is asked of a finished task\'s own conversation', [to(th[k]) for k in ('icons', 'water')] == [[], []] and not rfile('at1', 'try-icons.json').exists(), sends())
    m = to(mt)[-1]
    ok('the merge thread is asked for its merge, its branch and its result file named', helper.made_by(m) == 'merge_prompt' and BR + 'icons' in m and str(rfile('at1', 'merge-icons.json')) in m, m)
    ok('it is told that joining the two is its own, and what the task asked for, quoted', helper.holds(m, 'JOIN_IT') and '> # Task: Add plant icons\n' in m and '> Asked in the words of icons.' in m and not helper.holds(m, 'AGREED'), m)
    ok('so was the first merge, which started the conversation', helper.holds(asked()[0], 'JOIN_IT') and '> Asked in the words of beds.' in asked()[0], asked()[0])

    # ---------- a clash git finds is the merge thread's to settle, at the merge ----------
    edit(copy('size'), 'one', 'one, any size'); commit(copy('size'), 'Any size'); done('at1', 'size', th)
    edit(copy('gate'), 'five', 'five, painted'); commit(copy('gate'), 'Gate'); done('at1', 'gate', th)
    squash('icons'); edit(repo, 'five', 'five, with a plant'); says_merged('at1', 'icons', '1.0.2'); status[mt] = 'running'
    ok('(two in line now clash with what is merged, by git)', clashes('size') and clashes('gate'))
    ok('a merge that clashes with tasks in line asks nothing of them: they keep their place', view('at1')['line'] == ['size', 'gate'] and tv('at1', 'water')['state'] == 'merging'
       and [tv('at1', k)['state'] for k in ('size', 'gate')] == ['done', 'done'] and not any(to(th[k]) for k in th), (view('at1')['line'], sends()))
    merged('at1', 'water', '1.0.3'); status[mt] = 'running'
    ok('the next in line goes to its merge with the clash in it', tv('at1', 'size')['state'] == 'merging' and view('at1')['merge']['current'] == 'size' and view('at1')['line'] == ['gate'], view('at1'))

    # ---------- two tasks that want opposite things: found at the merge ----------
    squash('size')
    ok('(the clash is a real one, in your folder)', '<<<<<<<' in app())
    WHY, WAY = 'The grid gives every bed one size. This task lets you drag a bed to any size.', 'Keep the grid, and let a bed take several squares.'
    (repo / 'notes.txt').write_text('a file of yours, changed meanwhile\n', encoding='utf-8')
    result('at1', 'merge-size.json', {'result': 'clash', 'with': 'Draw the beds on a grid', 'why': WHY.replace('. ', '.\n '), 'settle': WAY}); status[mt] = 'idle'; look(); later('at1'); look()
    v = view('at1')
    ok('while its merge is still in your folder it does not step aside: the merge is stuck there, saying so', tv('at1', 'size')['state'] == 'merging' and v['merge']['state'] == 'stuck' and v['merge'].get('why') and v['line'] == ['gate'], v['merge'])
    back_out(); look(); status[mt] = 'running'
    t = tv('at1', 'size')
    ok('taken back out, it steps aside and waits on you: the other task, what they disagree about, and how Claude would settle it', t['state'] == 'clash' and t['with'] == 'Draw the beds on a grid' and t['why'] == WHY and t['settle'] == WAY, t)
    ok('a file of yours changed meanwhile holds nothing, and is as you left it', app() == 'one, a grid\ntwo\nthree\nfour\nfive, with a plant\nsix\nseven\neight\nnine, watered\n' and git(repo, 'status', '--porcelain') == '?? notes.txt', git(repo, 'status', '--porcelain'))
    ok('the next one merges meanwhile', tv('at1', 'gate')['state'] == 'merging' and view('at1')['merge']['current'] == 'gate' and view('at1')['line'] == [], view('at1'))
    squash('gate')
    ok('(its clash is a real one too)', '<<<<<<<' in app())
    (repo / 'app.txt').write_text(app(copy('gate')).replace('one\n', 'one, a grid\n').replace('five, painted', 'five, painted, with a plant').replace('nine\n', 'nine, watered\n'), encoding='utf-8')
    (repo / 'notes.txt').unlink(); says_merged('at1', 'gate', '1.0.4')
    ok('a clash where both can stay is settled by the merge thread, and nothing was ever asked of the task', tv('at1', 'gate')['state'] == 'merged' and not to(th['gate']), tv('at1', 'gate'))
    ok('the attack waits for the one that stepped aside before its last step', view('at1')['state'] == 'running' and 'current' not in view('at1')['merge'] and helper.made_by(sends()[-1]['message']) == 'merge_prompt', view('at1'))
    n = len(sends()); look(2)
    ok('waiting, nothing is asked by itself', len(sends()) == n and tv('at1', 'size')['state'] == 'clash')

    # ---------- said in its own conversation, or your yes to Claude's way ----------
    status[th['size']] = 'running'; look()
    ok('talking to Claude in its own conversation: it is at work there', tv('at1', 'size')['state'] == 'working' and not {'with', 'settle'} & set(tv('at1', 'size')), tv('at1', 'size'))
    status[th['size']] = 'idle'; look(); status[mt] = 'running'
    m = to(mt)[-1]
    ok('that turn over, it is back in line and its merge is asked for again, as its branch is then', tv('at1', 'size')['state'] == 'merging' and len(sends()) == n + 1 and BR + 'size' in m and not helper.holds(m, 'AGREED'), m)
    squash('size'); back_out(); says_clash('at1', 'size', **{'with': 'Draw the beds on a grid', 'why': WHY, 'settle': WAY})
    ok('a talk that settled nothing: the merge finds the two still disagree, and it waits on you again', tv('at1', 'size')['state'] == 'clash' and tv('at1', 'size')['settle'] == WAY, tv('at1', 'size'))
    go('at1', 'size'); look(); look()                       # the merge thread is not at it yet, and what it said before is still in its file
    ok('its word from before is taken once: still in its file, it is not read as a new one', tv('at1', 'size')['state'] == 'merging' and view('at1')['merge'].get('current') == 'size', (tv('at1', 'size'), view('at1')['merge']))
    status[mt] = 'running'
    m = to(mt)[-1]
    ok('your yes puts it back in line: its merge is asked for, told you agree', tv('at1', 'size')['state'] == 'merging' and helper.made_by(m) == 'merge_prompt' and helper.holds(m, 'AGREED') and BR + 'size' in m, m)
    ok('in the watcher\'s words, never Claude\'s own read back, and nothing goes to the task\'s conversation', 'several squares' not in m and not to(th['size']) and not {'with', 'settle', 'why'} & set(tv('at1', 'size')), (m, tv('at1', 'size')))
    n = len(sends()); look()
    ok('once', len(sends()) == n)
    squash('size'); (repo / 'app.txt').write_text(app().split('<<<<<<<')[0] + 'one, a grid of any size\n' + app().split('>>>>>>>')[1].split('\n', 1)[1], encoding='utf-8')
    says_merged('at1', 'size', '1.0.5')
    ok('settled that way, it is merged, and with every task in the last step comes', tv('at1', 'size')['state'] == 'merged' and helper.made_by(sends()[-1]['message']) == 'finish_prompt' and view('at1')['state'] == 'finishing', view('at1'))
    ok('both sides\' work is in your folder', app() == 'one, a grid of any size\ntwo\nthree\nfour\nfive, painted, with a plant\nsix\nseven\neight\nnine, watered\n', app())
    result('at1', 'finish.json', {'result': 'committed'}); look()
    ok('and it is over', view('at1')['state'] == 'finished')
    letters = lambda t: ''.join(c for c in t['track']['s'] if not c.isdigit() and c != ' ')
    got = {k: letters(tv('at1', k)) for k in ('beds', 'icons', 'water', 'gate', 'size')}
    ok('on its track a task waits its turn, then merges, with no try between; one that stepped aside waited for you', got == {'beds': 'wm', 'icons': 'wlm', 'water': 'wlm', 'gate': 'wlm', 'size': 'wlmhwmhm'}, got)

    # ---------- only you can say, letting go of one, and an attack from a watcher that tried each task first ----------
    status.clear(); th = attack('at2', [T('a', 'Compost'), T('b', 'Seeds'), T('c', 'Hoses'), T('d', 'Trellis'), T('e', 'Labels')]); status.update({v: 'running' for v in th.values()}); look()
    edit(copy('a'), 'two', 'two, compost'); commit(copy('a'), 'Compost'); done('at2', 'a', th); mt = view('at2')['merge']['thread']; status[mt] = 'running'
    for k, was, now in (('b', 'two', 'two, seeds'), ('c', 'two', 'two, hoses'), ('d', 'six', 'six, d'), ('e', 'eight', 'eight, e')): edit(copy(k), was, now); commit(copy(k), k); done('at2', k, th)
    merged('at2', 'a', '1.1.0'); status[mt] = 'running'
    squash('b'); back_out(); says_clash('at2', 'b', **{'with': 'Compost', 'why': 'Compost takes the corner this task gives the seeds.'}); status[mt] = 'running'
    t = tv('at2', 'b'); n = len(sends()); go('at2', 'b'); look()
    ok('one Claude cannot settle says so by having no way, and a press of nothing sends nothing', t['state'] == 'clash' and 'settle' not in t and len(sends()) == n and tv('at2', 'b')['state'] == 'clash', t)
    squash('c'); back_out(); says_clash('at2', 'c', **{'with': 'Compost', 'why': 'Compost takes the corner this task gives the hoses.', 'settle': 'Share the corner.'}); status[mt] = 'running'
    ok('two can wait on you at once, and the line goes on past both', [tv('at2', k)['state'] for k in 'bcd'] == ['clash', 'clash', 'merging'], view('at2')['tasks'])
    # you say what you want in the task's own conversation: its Claude brings the merged work in and settles it there
    status[th['b']] = 'running'; look(); git(copy('b'), 'merge', '-q', '--no-edit', 'main')
    (copy('b') / 'app.txt').write_text(app().replace('two, compost', 'two, compost and seeds'), encoding='utf-8'); commit(copy('b'), 'Share the corner'); status[th['b']] = 'idle'; look()
    ok('said in its own conversation and settled on its branch: back in line, behind the one that finished before', tv('at2', 'b')['state'] == 'done' and view('at2')['line'] == ['e', 'b'], view('at2'))
    write('let', 't3-attack-let', {'attack': 'at2', 'do': 'let', 'key': 'c'}); look()
    t = tv('at2', 'c')
    ok('one that waits on you can be let go of as any, its branch keeping the work', t['state'] == 'let' and t['work'] == 1 and not {'with', 'why', 'settle'} & set(t), t)
    # as a watcher from before 1.2.17 left it: d's merge is in, e is being tried in its own conversation, b waits on a clash its try found
    merged('at2', 'd', '1.1.1'); status[mt] = 'running'
    ok('(the next one merges)', tv('at2', 'e')['state'] == 'merging' and view('at2')['line'] == ['b'], view('at2'))
    def old(runs):
        head = git(repo, 'rev-parse', 'main')
        runs['at2']['tasks']['b'].update({'state': 'clash', 'trying': ms(), 'against': head, 'with': 'Compost', 'why': 'x', 'settle': 'y', 'handed': ms()}); runs['at2']['line'] = []
    change(old); merged('at2', 'e', '1.1.2'); status[mt] = 'running'
    ok('a clash a try found, from a watcher that tried each task first: it goes to its merge, which says so itself if it finds one', tv('at2', 'b')['state'] == 'merging' and not {'with', 'settle'} & set(tv('at2', 'b'))
       and not to(th['b']) and not helper.holds(to(mt)[-1], 'AGREED'), (tv('at2', 'b'), to(mt)[-1]))
    change(lambda runs: (runs['at2']['tasks']['b'].update({'state': 'trying', 'trying': ms(), 'against': git(repo, 'rev-parse', 'main'), 'asked': ms() - 60000, 'went': ms() - 60000}), runs['at2']['merge'].clear(), runs['at2']['merge'].update({'thread': mt, 'state': 'idle'})))
    n = len(sends()); look(); status[mt] = 'running'
    ok('and one it was still trying: nothing more is asked of it, and it merges as it is', tv('at2', 'b')['state'] == 'merging' and len(sends()) == n + 1 and not to(th['b']), tv('at2', 'b'))
    merged('at2', 'b', '1.1.3')
    ok('merged, and the attack goes on to its last step', tv('at2', 'b')['state'] == 'merged' and view('at2')['state'] == 'finishing' and app() == 'one, a grid of any size\ntwo, compost and seeds\nthree\nfour\nfive, painted, with a plant\nsix, d\nseven\neight, e\nnine, watered\n', (view('at2')['state'], app()))
finally:
    httpd.shutdown()
    subprocess.run(['git', '-C', str(repo), 'worktree', 'prune'], capture_output=True)
    shutil.rmtree(work, ignore_errors=True)
print('no console errors (this pass has no browser)')
