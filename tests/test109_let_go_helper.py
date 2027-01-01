"""Pass 109: a task let go of in a running attack, and the attack stopped, as the T3 watcher does it (1.0.21, his task
"Let go of a task in a running attack, or stop the whole attack": "What is merged stays, what isn't keeps its branch, and
no work is lost."). The city asks with t3/let-<id>.json, which names the attack, and the task or none for all of it.
Claude stops in the task's thread, as Stop does in T3's own window, through a full-access sign-in for the batch; its
branch and its copy of the folder are left exactly as they are, and what waits there is counted; a merge that had begun is
taken back out of the building's folder by Claude, never by git over your own changes, before the next one goes in; the
rest merge and are pushed; after a stop nothing is. The watcher answers for the branches left behind, and an attack with
such a task goes on from its work: in its own conversation and copy, else in a new one from its branch. One that waits on
you and is ticked off in the city is let go of by itself when its branch has nothing on it. Against a fake t3
command that makes real git worktrees, a fake T3 server that signs agents in, and a real git repository."""
import http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time, urllib.parse
from testkit import Helper, ROOT, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-letgo-'))
home, local, claude = work / 'home', work / 'local', work / 'Claude-Hooks'
t3home, repo, trees, remote = home / '.t3', work / 'garden', work / 'worktrees', work / 'remote.git'
for d in (home / '.claude', local, claude / 't3', t3home / 'bin', t3home / 'userdata', repo, trees):
    d.mkdir(parents=True, exist_ok=True)
(t3home / 'userdata' / 'environment-id').write_text('env-1234\n', encoding='utf-8')
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1',
           GIT_AUTHOR_NAME='Test Person', GIT_AUTHOR_EMAIL='test@example.com', GIT_COMMITTER_NAME='Test Person', GIT_COMMITTER_EMAIL='test@example.com')
env.pop('T3CODE_HOME', None)
def git(folder, *args): return subprocess.run(['git', '-C', str(folder), *args], env=env, capture_output=True, text=True).stdout.strip()
git(repo, 'init', '-q', '-b', 'main')
for n in ('app.txt', 'yours.txt'): (repo / n).write_text('one\n', encoding='utf-8')
git(repo, 'add', '.'); git(repo, 'commit', '-q', '-m', 'Start')
subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(remote)], env=env, capture_output=True)
git(repo, 'remote', 'add', 'origin', str(remote)); git(repo, 'push', '-q', '-u', 'origin', 'main')

# ---------- the fake t3 command ----------
LOG, FAKE_T3, WRAP = work / 't3-calls.json', work / 'fake_t3.py', work / 'wrap.py'
FAKE_T3.write_text(r'''import json, os, subprocess, sys
log, trees = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
calls = json.load(open(log)) if os.path.exists(log) else []
msg = sys.stdin.read() if '-' in args else ''
calls.append({'args': args, 'message': msg}); json.dump(calls, open(log, 'w'))
if args[:3] == ['auth', 'session', 'issue']:
    print(json.dumps({'sessionId': 'sess-%d' % len(calls), 'token': 'own-1' if 'access:write' in args else 'rd-1', 'expiresAt': '2099-01-01T00:00:00.000Z'})); sys.exit(0)
if args[:3] == ['auth', 'session', 'list']:
    print(json.dumps([{'sessionId': 'mcp-sess', 'client': {'label': 'Nullovation City settle'}}])); sys.exit(0)
if args[:3] == ['auth', 'session', 'revoke']: sys.exit(0)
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
    if args[2].startswith('mcp:gone'): sys.stderr.write('Thread was not found.\n'); sys.exit(1)
    print(json.dumps({'ok': True})); sys.exit(0)
sys.exit(2)
''', encoding='utf-8')
WRAP.write_text(f'import runpy, sys\nsys.argv = [{str(FAKE_T3)!r}, {str(LOG)!r}, {str(trees)!r}] + sys.argv[1:]\nrunpy.run_path({str(FAKE_T3)!r}, run_name="__main__")\n', encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{WRAP}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
calls = lambda: json.loads(LOG.read_text()) if LOG.exists() else []
t3_calls = lambda *kind: [c for c in calls() if c['args'][:len(kind)] == list(kind)]

# ---------- the fake T3 server: the threads' states, and its sign-in for agents ----------
now_iso = lambda: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())
status, stops, S = {}, [], {'refuse': False, 'deaf': set()}   # thread -> its status; what was asked to stop; T3 not letting an agent in, threads that do not stop
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def reply(self, code, body=None, headers=None):
        self.send_response(code)
        for k, v in (headers or {}).items(): self.send_header(k, v)
        data = json.dumps(body).encode() if body is not None else b''
        self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self): return self.reply(200, {'resource': f'http://127.0.0.1:{port}/mcp'})
    def do_POST(self):
        raw, tok = self.rfile.read(int(self.headers.get('Content-Length') or 0)).decode(), (self.headers.get('Authorization') or '').replace('Bearer ', '')
        if self.path == '/oauth/mcp/register': return self.reply(201, {'client_id': 'cid'})
        if self.path == '/oauth/mcp/approval': return self.reply(200, {'csrfToken': 'csrf'})
        if self.path == '/oauth/mcp/decision':
            if S['refuse']: return self.reply(400, {'message': 'No.'})
            a, d = json.loads(raw)['authorization'], json.loads(raw)['decision']
            return self.reply(200, {'redirectTo': a['redirect_uri'] + '?' + urllib.parse.urlencode({'code': 'c-' + d['access'], 'state': a['state']})})
        if self.path == '/oauth/mcp/token': return self.reply(200, {'access_token': 'full-1' if 'c-full-access' in urllib.parse.unquote(raw) else 'sup-1'})
        body = json.loads(raw); m, rid = body.get('method'), body.get('id')
        if m == 'initialize': return self.reply(200, {'jsonrpc': '2.0', 'id': rid, 'result': {'protocolVersion': '2025-06-18'}}, {'Mcp-Session-Id': 'mcp-1'})
        if rid is None: return self.reply(202)
        name, args = body['params']['name'], body['params'].get('arguments', {})
        out = {'items': []}
        if name == 't3_project_list': out = {'projects': [{'id': 'p-g', 'workspaceRoot': str(repo)}]}
        elif name == 't3_thread_list': out = {'threads': [{'threadId': k, 'title': k, 'status': v, 'providerInstanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'projectId': 'p-g',
                                                          'updatedAt': now_iso(), 'createdAt': now_iso(), 'itemCount': 0, 'pendingBackgroundTasks': [], 'latestRunId': 'run-1'} for k, v in status.items()]}
        elif name == 't3_pending_request': out = {'requestIds': []}
        elif name == 't3_thread_read': out = {'thread': {'threadId': args['threadId'], 'pendingRequestCount': 1 if status.get(args['threadId']) == 'waiting' else 0}, 'items': []}
        elif name == 't3_thread_interrupt':
            stops.append((tok, args['threadId'], args.get('stop')))
            if args['threadId'] not in S['deaf']: status[args['threadId']] = 'interrupted'
            out = {'threadId': args['threadId'], 'runId': 'run-1', 'status': 'interrupt_requested'}
        return self.reply(200, {'jsonrpc': '2.0', 'id': rid, 'result': {'content': [{'type': 'text', 'text': json.dumps(out)}]}})
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
port = httpd.server_address[1]
(t3home / 'userdata' / 'server-runtime.json').write_text(json.dumps({'version': 1, 'pid': os.getpid(), 'origin': f'http://127.0.0.1:{port}', 'serverVersion': '0.1.17'}), encoding='utf-8')
helper = Helper(env)
def look(n=1):
    for _ in range(n): helper('watch', '--once')
watch = lambda: json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))
STATE = local / 'Nullovation City' / 't3-attacks.json'
state = lambda: json.loads(STATE.read_text(encoding='utf-8'))['attacks']
def put_state(runs): STATE.write_text(json.dumps({'attacks': runs}), encoding='utf-8')
ms = lambda: int(time.time() * 1000)
seq = iter(range(1000))
def write(name, kind, d):
    ident = 'ask%05d' % next(seq); p = claude / 't3' / (name + '-' + ident + '.json')
    p.write_text(json.dumps({'app': 'nullovation-city', 'kind': kind, 'version': 1, 'id': ident, 'at': ms(), **d}), encoding='utf-8')
    return ident, p
def attack(aid, tasks):
    ident, _ = write('attack', 't3-attack', {'attack': aid, 'project': 'Garden planner', 'folder': str(repo), 'tasks': tasks})
    helper('open', 'nullovation-t3:attack/' + ident)
    f = claude / 't3' / (ident + '.done.json'); a = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {'tasks': []}
    return a, {t['key']: t['thread'] for t in a['tasks']}
def let(aid, key=None, **o): return write('let', 't3-attack-let', {'attack': aid, **({'do': 'let', 'key': key} if key else {'do': 'stop'}), **o})[1]
def result(aid, name, d): (claude / 't3' / ('attack-' + aid) / name).write_text(json.dumps(d), encoding='utf-8')
view = lambda aid: next((a for a in watch().get('attacks', []) if a['id'] == aid), None)
tv = lambda aid, key: next((t for t in view(aid)['tasks'] if t['key'] == key), None)
T = lambda key, title, **o: {'key': key, 'title': title, 'kind': 'build', 'branch': 'attack/20261226-' + key.replace('_', '-'), 'thread': '', 'message': '# Task: ' + title + '\nProject: Garden planner', **o}
copy = lambda branch: trees / branch.replace('/', '-')
def commit_in(path, name, text, msg):
    (pathlib.Path(path) / name).write_text(text, encoding='utf-8'); git(path, 'add', '-A'); git(path, 'commit', '-q', '-m', msg)
    return git(path, 'rev-parse', 'HEAD')
branches = lambda: git(repo, 'for-each-ref', '--format=%(refname:short)', 'refs/heads/attack/').split()
def later(aid, *names, by=60000):                         # as if what was sent, or asked, were a minute ago
    runs = state(); r = runs[aid]
    for n in names:
        d, k = {'merge': (r['merge'], 'sent'), 'taking': (r['merge'], 'taking'), 'finish': (r['finish'], 'sent'), 'stop': (r.get('stop'), 'at')}.get(n) or (r['tasks'][n], 'letAt')
        d[k] -= by
    r.pop('halts', None); put_state(runs)

try:
    ok('--help says a task can be let go of, only when you say so', b'only when you say so' in helper('--help').stdout)
    # ---------- a task that waits on you, and one at work ----------
    a, th = attack('at1', [T('t_wait', 'Pick the fonts'), T('t_work', 'Draw the beds'), T('t_none', 'Plan the seasons'), T('t_mrg', 'Save a plan'), T('t_line', 'Add icons')])
    status.update({v: 'running' for v in th.values()})
    commit_in(copy('attack/20261226-t-wait'), 'fonts.txt', 'fonts\n', 'Fonts so far')
    status[th['t_wait']] = 'idle'; result('at1', 'task-t_wait.json', {'result': 'waiting', 'why': 'Which font?'}); look()
    ok('the watcher says it lets go of a task, and whose branches it reads', watch().get('letting') == 1 and watch().get('env') == 'env-1234', (watch().get('letting'), watch().get('env')))
    ok('one waits on you, four are at work', [t['state'] for t in view('at1')['tasks']] == ['waiting'] + ['working'] * 4)
    p = let('at1', 't_wait'); look()
    t = tv('at1', 't_wait')
    ok('let go of: out of the attack at once, the ask taken once', not p.exists() and t['state'] == 'let' and abs(t['letAt'] - ms()) < 60000 and 'why' not in t, t)
    ok('its branch and its copy are left as they are, and what waits there is counted', t['work'] == 1 and 'attack/20261226-t-wait' in branches() and (copy('attack/20261226-t-wait') / 'fonts.txt').exists(), (t, branches()))
    ok('nothing was asked of T3: Claude was not at it', not stops)
    c = copy('attack/20261226-t-work'); commit_in(c, 'beds.txt', 'beds\n', 'Beds'); (c / 'beds.txt').write_text('beds, half\n', encoding='utf-8'); (c / 'new.txt').write_text('new\n', encoding='utf-8')
    let('at1', 't_work'); let('at1', 't_none'); look()
    ok('one at work: Claude is stopped there first, as Stop does in T3\'s window, both in one sign-in at full access', sorted(stops) == sorted([('full-1', th['t_work'], True), ('full-1', th['t_none'], True)])
       and len([x for x in t3_calls('auth', 'session', 'issue') if 'access:write' in x['args']]) == 1, stops)
    ok('meanwhile it is being let go of', tv('at1', 't_work')['state'] == 'letting', tv('at1', 't_work'))
    ok('no key that can write is kept', any(x['args'][3] == 'mcp-sess' for x in t3_calls('auth', 'session', 'revoke')) and 'full-1' not in ''.join(f.read_text(errors='ignore') for f in (local / 'Nullovation City').glob('*')))
    look()
    t = tv('at1', 't_work')
    ok('then let go of: its commit and its two files not committed are all there, and counted', t['state'] == 'let' and t['work'] == 3 and (c / 'beds.txt').read_text(encoding='utf-8') == 'beds, half\n' and (c / 'new.txt').exists(), t)
    ok('one with nothing on its branch says so', tv('at1', 't_none')['state'] == 'let' and tv('at1', 't_none')['work'] == 0, tv('at1', 't_none'))
    n = len(stops); look()
    ok('nothing is stopped twice', len(stops) == n)
    let('at1', 't_mrg', at=ms() - 900000); let('at1', 't_mrg', app='x'); let('at1', 'nobody'); let('at1', '../x'); look()
    ok('asks too old, another app\'s, for a task it does not have, do nothing, each file taken', not list((claude / 't3').glob('let-*')) and tv('at1', 't_mrg')['state'] == 'working', tv('at1', 't_mrg'))

    # ---------- a merge that got stuck, let go of: taken back by Claude, the next one waits for the folder ----------
    commit_in(copy('attack/20261226-t-mrg'), 'app.txt', 'one\nsaved\n', 'Save'); status[th['t_mrg']] = 'idle'; result('at1', 'task-t_mrg.json', {'result': 'done'}); look()
    mt = view('at1')['merge']['thread']; status[mt] = 'running'; look()
    let('at1', 't_mrg'); look()
    ok('a merge at work goes in on its own: letting go of it does nothing', tv('at1', 't_mrg')['state'] == 'merging' and view('at1')['merge']['state'] == 'merging' and mt not in [x[1] for x in stops])
    git(repo, 'merge', '--squash', '-q', 'attack/20261226-t-mrg'); (repo / 'yours.txt').write_text('yours, not committed\n', encoding='utf-8')
    status[mt] = 'idle'; result('at1', 'merge-t_mrg.json', {'result': 'stuck', 'why': 'yours.txt is not mine.'}); later('at1', 'merge')
    commit_in(copy('attack/20261226-t-line'), 'icons.txt', 'icons\n', 'Icons'); status[th['t_line']] = 'idle'; result('at1', 'task-t_line.json', {'result': 'done'}); look()
    ok('stuck, with another task in line behind it', view('at1')['merge']['state'] == 'stuck' and view('at1')['line'] == ['t_line'], view('at1')['merge'])
    n = len(t3_calls('thread', 'send')); let('at1', 't_mrg'); look()
    s = t3_calls('thread', 'send')
    ok('let go of, Claude takes it back in the merge thread, in the watcher\'s words: only its own changes, nothing pushed', helper.made_by(s[-1]['message']) == 'back_prompt' and len(s) == n + 1 and s[-1]['args'][2] == mt and 'attack/20261226-t-mrg' in s[-1]['message'] and 'back-t_mrg.json' in s[-1]['message'], s[-1]['message'])
    ok('it is being let go of until the folder is as it was, and the next merge waits for that', tv('at1', 't_mrg')['state'] == 'letting' and view('at1')['merge']['state'] == 'taking' and view('at1')['line'] == ['t_line'], view('at1'))
    status[mt] = 'running'; look()
    status[mt] = 'idle'; later('at1', 'taking'); look()
    ok('handed back without a word: it waits on you, saying so', view('at1')['merge']['state'] == 'stuck' and tv('at1', 't_mrg')['state'] == 'letting', view('at1')['merge'])
    write('go', 't3-attack-go', {'attack': 'at1', 'key': 't_mrg'}); look()
    ok('Carry on asks for it once more', helper.made_by(t3_calls('thread', 'send')[-1]['message']) == 'back_prompt' and len(t3_calls('thread', 'send')) == n + 2 and view('at1')['merge']['state'] == 'taking', view('at1')['merge'])
    git(repo, 'restore', '--staged', '--worktree', 'app.txt'); result('at1', 'back-t_mrg.json', {'result': 'back'}); look()
    s = t3_calls('thread', 'send')
    ok('put back: the task is let go of, its branch kept, your own change still there', tv('at1', 't_mrg')['state'] == 'let' and tv('at1', 't_mrg')['work'] == 1 and 'attack/20261226-t-mrg' in branches() and (repo / 'yours.txt').read_text(encoding='utf-8').startswith('yours, not'), tv('at1', 't_mrg'))
    ok('and the next in line merges at once', helper.made_by(s[-1]['message']) == 'merge_prompt' and 'attack/20261226-t-line' in s[-1]['message'] and view('at1')['merge']['current'] == 't_line', s[-1]['message'])
    git(repo, 'restore', 'yours.txt')
    git(repo, 'merge', '--squash', '-q', 'attack/20261226-t-line'); sha = commit_in(repo, 'VERSION', '1.0.1\n', 'Icons (1.0.1)'); result('at1', 'merge-t_line.json', {'result': 'merged', 'commit': sha, 'version': '1.0.1'}); look()
    ok('with every other task let go of, the rest go on to the full tests and the push', helper.made_by(t3_calls('thread', 'send')[-1]['message']) == 'finish_prompt' and view('at1')['state'] == 'finishing', t3_calls('thread', 'send')[-1]['message'])
    git(repo, 'push', '-q'); result('at1', 'finish.json', {'result': 'pushed'}); look()
    ok('pushed, and over; the four branches let go of are still there', view('at1')['state'] == 'finished' and view('at1')['pushed'] is True and 'stopped' not in view('at1') and sorted(branches()) == sorted('attack/20261226-t-' + x for x in ('wait', 'work', 'none', 'mrg')), (view('at1'), branches()))

    # ---------- the branches left behind, as the city asks after them ----------
    B = lambda x, **o: {'folder': str(repo), 'branch': 'attack/20261226-t-' + x, 'base': 'main', **o}
    ask = {'folders': [str(repo)], 'branches': [B('wait'), B('work'), B('none'), B('gone'), B('wait', base='nope'), B('wait', folder=str(work / 'away')), {'folder': str(repo), 'branch': 'main', 'base': 'main'}, 'x']}
    (claude / 't3' / 'attack-check.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-attack-check', 'version': 1, 'at': ms(), **ask}), encoding='utf-8'); look()
    got = {(b['branch'][18:], b['there'], b['work']) for b in watch().get('branches', [])}
    ok('each is still there with its work, one gone says so, and one the folder cannot answer for is left out', got == {('wait', True, 1), ('work', True, 3), ('none', True, 0), ('gone', False, 0)}, watch().get('branches'))
    (claude / 't3' / 'attack-check.json').unlink()

    # ---------- the next attack goes on from that work ----------
    status.clear()
    a, th2 = attack('at2', [T('u_work', 'Draw the beds', branch='attack/20261226-u-work', left='attack/20261226-t-work', thread=th['t_work']),
                            T('u_wait', 'Pick the fonts', branch='attack/20261226-u-wait', left='attack/20261226-t-wait'),
                            T('u_mrg', 'Save a plan', branch='attack/20261226-u-mrg', left='attack/20261226-t-mrg', thread='mcp:gone-1'),
                            T('u_miss', 'Water it', branch='attack/20261226-u-miss', left='attack/20261226-t-gone')])
    s, br = t3_calls('thread', 'send'), {t['key']: t['branch'] for t in a['tasks']}
    kept = next((x for x in s if x['args'][2] == th['t_work']), {'message': ''})['message']
    ok('one whose conversation is kept goes on in it, in its own copy, on the same branch, told to bring it up to date first', br['u_work'] == 'attack/20261226-t-work' and helper.made_by(kept) == 'task_message' and '- Your branch: attack/20261226-t-work' in kept and 't3_worktree_handoff' not in kept and 'task-u_work.json' in kept, kept)
    ok('its files not committed are untouched', (c / 'new.txt').exists() and (c / 'beds.txt').read_text(encoding='utf-8') == 'beds, half\n')
    st = {x['args'][x['args'].index('--branch') + 1]: x for x in t3_calls('thread', 'start') if '--branch' in x['args']}
    f = st['attack/20261226-u-wait']
    ok('one with no conversation kept starts a new one, its branch from the work left', br['u_wait'] == 'attack/20261226-u-wait' and f['args'][f['args'].index('--worktree') + 1] == 'attack/20261226-t-wait' and (copy('attack/20261226-u-wait') / 'fonts.txt').exists()
       and 'attack/20261226-t-wait' in f['message'], f['message'])
    ok('so does one whose conversation is gone from T3', st['attack/20261226-u-mrg']['args'][st['attack/20261226-u-mrg']['args'].index('--worktree') + 1] == 'attack/20261226-t-mrg' and br['u_mrg'] == 'attack/20261226-u-mrg', br)
    ok('one whose branch is gone starts from main, as any', st['attack/20261226-u-miss']['args'][st['attack/20261226-u-miss']['args'].index('--worktree') + 1] == 'main' and 'Earlier work' not in st['attack/20261226-u-miss']['message'])
    status.update({v: 'running' for v in th2.values()}); look()
    (copy('attack/20261226-t-mrg') / 'loose.txt').write_text('never committed\n', encoding='utf-8')
    for k in ('u_wait', 'u_mrg'):
        commit_in(copy(br[k]), k + '.txt', 'more\n', 'More'); git(copy(br[k]), 'merge', '-q', '--no-edit', 'main')     # with all that is merged, so nothing is left to try (1.0.22)
        status[th2[k]] = 'idle'; result('at2', 'task-' + k + '.json', {'result': 'done'}); look()
        mt = view('at2')['merge']['thread']; git(repo, 'merge', '--squash', '-q', br[k]); sha = commit_in(repo, 'VERSION', k + '\n', k); result('at2', 'merge-' + k + '.json', {'result': 'merged', 'commit': sha, 'version': ''}); status[mt] = 'idle'; look()
    ok('merged, the branch it started from goes with its own', tv('at2', 'u_wait')['state'] == 'merged' and not {'attack/20261226-t-wait', 'attack/20261226-u-wait'} & set(branches()), branches())
    ok('but not one whose copy holds a file never committed', tv('at2', 'u_mrg')['state'] == 'merged' and 'attack/20261226-t-mrg' in branches() and 'attack/20261226-u-mrg' not in branches() and (copy('attack/20261226-t-mrg') / 'loose.txt').exists(), branches())

    # ---------- the whole attack stopped ----------
    base, up = git(repo, 'rev-parse', 'main'), git(repo, 'rev-parse', 'origin/main')
    git(copy('attack/20261226-u-miss'), 'merge', '-q', '--ff-only', 'main'); commit_in(copy('attack/20261226-u-miss'), 'w.txt', 'w\n', 'W'); status[th2['u_miss']] = 'idle'; result('at2', 'task-u_miss.json', {'result': 'done'}); look()
    status[mt] = 'running'; look(); n, k = len(stops), len(t3_calls('thread', 'send'))
    ok('one at work and one merging, before the stop', [tv('at2', x)['state'] for x in ('u_work', 'u_miss')] == ['working', 'merging'], view('at2'))
    let('at2'); look()
    ok('stopping: Claude is stopped everywhere, the merge thread too', view('at2')['state'] == 'stopping' and {x[1] for x in stops[n:]} == {th2['u_work'], mt}, (view('at2')['state'], stops[n:]))
    look(); v = view('at2')
    ok('the folder is as it was, so nothing has to be taken back, and the attack is over', v['state'] == 'finished' and v['stopped'] is True and not v.get('pushed') and 'dirty' not in v and len(t3_calls('thread', 'send')) == k, v)
    ok('what is merged stays on this PC, not pushed', git(repo, 'rev-parse', 'main') == base and git(repo, 'rev-parse', 'origin/main') == up and base != up and [tv('at2', x)['state'] for x in ('u_wait', 'u_mrg')] == ['merged'] * 2)
    ok('what is not keeps its branch and its work', [(tv('at2', x)['state'], tv('at2', x)['work']) for x in ('u_work', 'u_miss')] == [('let', 3), ('let', 1)] and {'attack/20261226-t-work', 'attack/20261226-u-miss'} <= set(branches()), v['tasks'])
    j = len(t3_calls('thread', 'start')); look(2)
    ok('and nothing more is sent or started', len(t3_calls('thread', 'send')) == k and len(t3_calls('thread', 'start')) == j)

    # stopped halfway through a merge that left its changes in the folder
    status.clear(); a, th3 = attack('at3', [T('v_one', 'Compost'), T('v_two', 'Seeds')]); status.update({v: 'running' for v in th3.values()}); look()
    commit_in(copy('attack/20261226-v-one'), 'app.txt', 'one\ncompost\n', 'Compost'); status[th3['v_one']] = 'idle'; result('at3', 'task-v_one.json', {'result': 'done'}); look()
    mt = view('at3')['merge']['thread']; status[mt] = 'running'; git(repo, 'merge', '--squash', '-q', 'attack/20261226-v-one'); look()
    let('at3'); look(2)
    ok('a merge half done is taken back by Claude, told the attack is stopped', helper.made_by(t3_calls('thread', 'send')[-1]['message']) == 'back_prompt' and view('at3')['state'] == 'stopping' and view('at3')['merge']['state'] == 'taking', t3_calls('thread', 'send')[-1]['message'])
    git(repo, 'restore', '--staged', '--worktree', 'app.txt'); status[mt] = 'idle'; result('at3', 'back-v_one.json', {'result': 'back'}); look()
    v = view('at3')
    ok('then it is over, both let go of', v['state'] == 'finished' and v['stopped'] is True and [t['state'] for t in v['tasks']] == ['let', 'let'] and 'dirty' not in v, v)

    # stopped where Claude cannot take it back: it does not hold the stop up
    status.clear(); a, th4 = attack('at4', [T('w_one', 'Mulch')]); status[th4['w_one']] = 'idle'
    commit_in(copy('attack/20261226-w-one'), 'app.txt', 'one\nmulch\n', 'Mulch'); result('at4', 'task-w_one.json', {'result': 'done'}); look()
    mt = view('at4')['merge']['thread']; git(repo, 'merge', '--squash', '-q', 'attack/20261226-w-one'); status[mt] = 'idle'; let('at4'); look()
    status[mt] = 'failed'; later('at4', 'taking'); look()
    v = view('at4')
    ok('a folder that could not be put back does not hold it up: the end says how many changes are left there', v['state'] == 'finished' and v['stopped'] is True and v['dirty'] == 1 and tv('at4', 'w_one')['state'] == 'let', v)
    git(repo, 'restore', '--staged', '--worktree', 'app.txt')

    # a merge that was in already when it was let go of
    status.clear(); a, th5 = attack('at5', [T('x_one', 'Trellis'), T('x_two', 'Hoses')]); status[th5['x_one']], status[th5['x_two']] = 'idle', 'running'
    commit_in(copy('attack/20261226-x-one'), 't.txt', 't\n', 'Trellis'); result('at5', 'task-x_one.json', {'result': 'done'}); look()
    mt = view('at5')['merge']['thread']; git(repo, 'merge', '--squash', '-q', 'attack/20261226-x-one'); sha = commit_in(repo, 'VERSION', 'x\n', 'Trellis (1.0.9)'); status[mt] = 'idle'; later('at5', 'merge'); look()
    let('at5', 'x_one'); look()
    ok('its commit is on main though nobody said so: Claude is asked', view('at5')['merge']['state'] == 'taking')
    result('at5', 'back-x_one.json', {'result': 'merged', 'commit': sha, 'version': '1.0.9'}); look()
    ok('it was in already: merged, not let go of', tv('at5', 'x_one')['state'] == 'merged' and tv('at5', 'x_one')['version'] == '1.0.9', tv('at5', 'x_one'))

    # T3 will not let the watcher stop it
    status.update({th5['x_two']: 'running'}); S['refuse'] = True; n = len(stops); let('at5'); look()
    ok('T3 refusing: the attack goes on stopping, saying why', bool(view('at5')['stop'].get('why')) and view('at5')['state'] == 'stopping' and len(stops) == n, view('at5'))
    S['refuse'] = False; later('at5', 'stop'); look()
    ok('after a minute a task is let go of anyway: it works in its own copy only', view('at5')['state'] == 'finished' and tv('at5', 'x_two')['state'] == 'let', view('at5'))

    # one that said so already, its word not read yet: nobody is asked; and one the usage limit stopped, which T3 would go on with
    status.clear(); a, th8 = attack('at8', [T('y_one', 'Gravel'), T('y_two', 'Fence'), T('y_three', 'Gate')]); status.update({v: 'running' for v in th8.values()})
    commit_in(copy('attack/20261226-y-one'), 'g.txt', 'g\n', 'Gravel'); status[th8['y_one']] = 'idle'; result('at8', 'task-y_one.json', {'result': 'done'}); look()
    mt = view('at8')['merge']['thread']; status[mt] = 'failed'; later('at8', 'merge'); look(); k = len(t3_calls('thread', 'send'))
    git(repo, 'merge', '--squash', '-q', 'attack/20261226-y-one'); sha = commit_in(repo, 'VERSION', 'y\n', 'Gravel (1.1.0)'); result('at8', 'merge-y_one.json', {'result': 'merged', 'commit': sha, 'version': '1.1.0'})
    let('at8', 'y_one'); look()
    ok('one whose merge had said merged a moment before is merged, and Claude is not asked', tv('at8', 'y_one')['state'] == 'merged' and len(t3_calls('thread', 'send')) == k, tv('at8', 'y_one'))
    git(copy('attack/20261226-y-two'), 'merge', '-q', '--ff-only', 'main'); commit_in(copy('attack/20261226-y-two'), 'f.txt', 'f\n', 'Fence'); status[th8['y_two']] = 'idle'; result('at8', 'task-y_two.json', {'result': 'done'}); look()
    status[mt] = 'failed'; later('at8', 'merge'); look(); k = len(t3_calls('thread', 'send'))
    (t3home / 'userdata' / 'settings.json').write_text(json.dumps({'autoResumeLimitedThreads': True}), encoding='utf-8'); let('at8'); look(2)
    ok('a merge that stopped, which T3 goes on with by itself, is told to take it back though the folder is clean: it would merge on after the stop', helper.made_by(t3_calls('thread', 'send')[-1]['message']) == 'back_prompt' and len(t3_calls('thread', 'send')) == k + 1
       and view('at8')['state'] == 'stopping', (view('at8'), len(t3_calls('thread', 'send')) - k))
    status[mt] = 'idle'; result('at8', 'back-y_two.json', {'result': 'back'}); look()
    ok('and then it is over', view('at8')['state'] == 'finished' and view('at8')['stopped'] is True and tv('at8', 'y_two')['state'] == 'let', view('at8'))
    (t3home / 'userdata' / 'settings.json').unlink()

    # ---------- ticked off in the city while it waits on you: let go of by itself, only with nothing on its branch ----------
    city = claude / 'city' / 'summary.json'; city.parent.mkdir(exist_ok=True)
    K = {'k_done': 'Water the roses', 'k_ask': 'Name the garden', 'k_kept': 'Plant a hedge', 'k_loose': 'Paint the shed', 'k_busy': 'Build a pond', 'k_last': 'Lay the path'}
    def summary(*ticked, name='Garden planner'):
        city.write_text(json.dumps({'projects': [{'name': name, 'milestones': [{'name': 'x', 'open': [{'id': 'id_' + k, 'task': v} for k, v in K.items() if k not in ticked], 'done': [K[k] for k in ticked]}]}]}), encoding='utf-8')
    def waited(*keys):                                    # as if its tick were longer ago than its Undo lasts
        runs = state()
        for k in keys: runs['at9']['tasks'][k]['tickedAt'] -= 60000
        put_state(runs)
    states = lambda *keys: [tv('at9', k)['state'] for k in keys]
    status.clear(); summary(); a, th9 = attack('at9', [T(k, v, id='id_' + k) for k, v in K.items()]); br = {t['key']: t['branch'] for t in a['tasks']}
    status.update({v: 'idle' for v in th9.values()}); status[th9['k_busy']] = status[th9['k_last']] = 'running'
    commit_in(copy(br['k_kept']), 'hedge.txt', 'h\n', 'Hedge'); (copy(br['k_loose']) / 'paint.txt').write_text('p\n', encoding='utf-8')
    for k in ('k_done', 'k_ask', 'k_kept', 'k_loose'): result('at9', 'task-' + k + '.json', {'result': 'waiting', 'why': 'It is built already.'})
    look()
    ok('four wait on you, and nothing of it while none is ticked off', states(*K) == ['waiting'] * 4 + ['working'] * 2 and not any('tickedAt' in t for t in state()['at9']['tasks'].values()), view('at9'))
    summary('k_done', 'k_kept', 'k_loose', 'k_busy'); look()
    ok('ticked off a moment ago: nothing yet, so the tick can be undone', states('k_done') == ['waiting'] and 'tickedAt' in state()['at9']['tasks']['k_done'], view('at9'))
    summary('k_kept', 'k_loose', 'k_busy'); look()
    ok('undone in time: it waits as before', states('k_done') == ['waiting'] and 'tickedAt' not in state()['at9']['tasks']['k_done'], view('at9'))
    summary('k_done', 'k_kept', 'k_loose', 'k_busy'); look(); waited('k_done', 'k_kept', 'k_loose'); n = len(stops); look()
    t = tv('at9', 'k_done')
    ok('ticked off with nothing on its branch: let go of by itself, as Let go does', t['state'] == 'let' and t['work'] == 0 and abs(t['letAt'] - ms()) < 60000 and 'why' not in t and br['k_done'] in branches() and len(stops) == n, t)
    ok('one with a commit there, or only a file not committed, still waits for you, its reason kept', states('k_kept', 'k_loose') == ['waiting'] * 2 and all(tv('at9', k).get('why') for k in ('k_kept', 'k_loose')), view('at9'))
    ok('one not ticked off waits too, and one at work is left alone though it is ticked', states('k_ask', 'k_busy') == ['waiting', 'working'], view('at9'))
    real = work / 'hidden.git'; (repo / '.git').rename(real); waited('k_loose'); (copy(br['k_loose']) / 'paint.txt').unlink(); look(); real.rename(repo / '.git')
    ok('where git cannot say what is there, it waits', states('k_loose') == ['waiting'], view('at9'))
    waited('k_loose'); look()
    ok('its file gone, nothing is left there: let go of', states('k_loose') == ['let'], view('at9'))
    summary(name='Another building'); look()
    ok('a summary without its building, or none at all, says nothing of a tick', not any('tickedAt' in t for t in state()['at9']['tasks'].values()), state()['at9']['tasks'])
    city.unlink(); look()
    ok('and nothing changes', states('k_ask', 'k_kept') == ['waiting'] * 2)
    let('at9', 'k_kept'); let('at9', 'k_busy'); look(2)
    git(copy(br['k_last']), 'merge', '-q', '--ff-only', 'main'); commit_in(copy(br['k_last']), 'path.txt', 'p\n', 'Path'); status[th9['k_last']] = 'idle'; result('at9', 'task-k_last.json', {'result': 'done'}); look()
    mt = view('at9')['merge']['thread']; git(repo, 'merge', '--squash', '-q', br['k_last']); sha = commit_in(repo, 'VERSION', 'k\n', 'Path (1.2.0)'); result('at9', 'merge-k_last.json', {'result': 'merged', 'commit': sha, 'version': '1.2.0'}); status[mt] = 'idle'; look()
    ok('the rest are merged, and one that waits still holds the full tests', view('at9')['state'] == 'running' and states('k_last', 'k_ask') == ['merged', 'waiting'], view('at9'))
    summary(*K); look(); waited('k_ask'); look()
    ok('ticked off, the last one that waited goes, and the attack goes on to the full tests and the push', states('k_ask') == ['let'] and view('at9')['state'] == 'finishing' and helper.made_by(t3_calls('thread', 'send')[-1]['message']) == 'finish_prompt', view('at9'))
    git(repo, 'push', '-q'); result('at9', 'finish.json', {'result': 'pushed'}); look(); city.unlink()

    # stopped at the last step, before and after the push
    for aid, push in (('at6', False), ('at7', True)):
        status.clear(); key = aid + '_t'; a, th6 = attack(aid, [T(key, 'Last ' + aid)]); br = a['tasks'][0]['branch']; status[th6[key]] = 'idle'
        commit_in(copy(br), aid + '.txt', 'x\n', 'X'); result(aid, 'task-' + key + '.json', {'result': 'done'}); look()
        mt = view(aid)['merge']['thread']; git(repo, 'merge', '--squash', '-q', br); sha = commit_in(repo, 'VERSION', aid, aid); result(aid, 'merge-' + key + '.json', {'result': 'merged', 'commit': sha}); status[mt] = 'idle'; look()
        status[mt] = 'running'
        if push: git(repo, 'push', '-q')
        let(aid); look(2); v = view(aid)
        ok('stopped at the last step ' + ('after' if push else 'before') + ' the push: it says ' + ('pushed, since it was' if push else 'not pushed'), v['state'] == 'finished' and v['stopped'] is True and bool(v.get('pushed')) is push and tv(aid, key)['state'] == 'merged', v)
finally:
    httpd.shutdown()
    subprocess.run(['git', '-C', str(repo), 'worktree', 'prune'], capture_output=True)
    shutil.rmtree(work, ignore_errors=True)
print('no console errors (this pass has no browser)')
