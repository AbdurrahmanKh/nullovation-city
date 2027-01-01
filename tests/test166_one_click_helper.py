"""Pass 166: Take it from here, as the T3 watcher does it (his task "The one-click-attack"; The One-Click Attack, Rounds 1
and 2). The click brings every task the building's leader may take. Its conversation starts in a copy of the folder on the
attack's own branch, reads, and says which it takes, at most as many as the ask allows and on the models it allows; the
watcher starts those from the copies the click brought. Everything is merged into that branch, never into the building's
own folder, the full tests are the last step, and the branch comes back: tried in the user's folder and back again, a task
taken out, kept (into main, and pushed) or thrown away. A rushed one is left to its leader from the start: Claude answers
its rounds in their own files with what it recommends, what stopped carries on, and it comes back without what only the user
can say. Against a fake t3 command that makes real git worktrees, a fake T3 server, and a real git repository."""
import http.server, json, os, pathlib, re, subprocess, sys, threading, time, urllib.parse
from testkit import Helper, ROOT, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))

work = pathlib.Path(work_dir(prefix='nc-one-'))
home, local, claude = work / 'home', work / 'local', work / 'Claude-Hooks'
t3home, repo, trees, remote = home / '.t3', work / 'garden', work / 'worktrees', work / 'remote.git'
for d in (home / '.claude', local, claude / 't3', claude / 'wizard-rounds', t3home / 'bin', t3home / 'userdata', repo, trees):
    d.mkdir(parents=True, exist_ok=True)
(t3home / 'userdata' / 'environment-id').write_text('env-1234\n', encoding='utf-8')
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1',
           GIT_AUTHOR_NAME='Test Person', GIT_AUTHOR_EMAIL='test@example.com', GIT_COMMITTER_NAME='Test Person', GIT_COMMITTER_EMAIL='test@example.com')
env.pop('T3CODE_HOME', None)
def git(folder, *args): return subprocess.run(['git', '-C', str(folder), *args], env=env, capture_output=True, text=True).stdout.strip()
git(repo, 'init', '-q', '-b', 'main')
for name in ('app.txt', 'tool.txt', 'old.txt'): (repo / name).write_text('one\n', encoding='utf-8')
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
    print(json.dumps([{'sessionId': 'mcp-sess', 'client': {'label': 'Nullovation City leader'}}])); sys.exit(0)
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
if args[:2] == ['thread', 'send']: print(json.dumps({'ok': True})); sys.exit(0)
if args[:2] == ['thread', 'configure']: print(json.dumps({'ok': True})); sys.exit(0)
sys.exit(2)
''', encoding='utf-8')
WRAP.write_text(f'import runpy, sys\nsys.argv = [{str(FAKE_T3)!r}, {str(LOG)!r}, {str(trees)!r}] + sys.argv[1:]\nrunpy.run_path({str(FAKE_T3)!r}, run_name="__main__")\n', encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{WRAP}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
calls = lambda: json.loads(LOG.read_text()) if LOG.exists() else []
t3_calls = lambda *kind: [c for c in calls() if c['args'][:len(kind)] == list(kind)]
sends = lambda tid=None: [c for c in t3_calls('thread', 'send') if tid is None or c['args'][2] == tid]

# ---------- the fake T3 server: the threads' states, what they ask, and its sign-in for agents ----------
now_iso = lambda: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())
status, asks, responds, halts, S = {}, {}, [], [], {'refuse': False}     # thread -> its status; thread -> its requests; what was answered; T3 not letting an agent in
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
        out, tid = {'items': []}, args.get('threadId')
        if name == 't3_project_list': out = {'projects': [{'id': 'p-g', 'workspaceRoot': str(repo)}]}
        elif name == 't3_thread_list': out = {'threads': [{'threadId': k, 'title': k, 'status': v, 'providerInstanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'projectId': 'p-g',
                                                          'updatedAt': now_iso(), 'createdAt': now_iso(), 'itemCount': 0, 'pendingBackgroundTasks': [], 'latestRunId': 'run-1'} for k, v in status.items()]}
        elif name == 't3_thread_read': out = {'thread': {'threadId': tid, 'pendingRequestCount': (len(asks.get(tid, [])) or 1) if status.get(tid) == 'waiting' else 0}, 'items': []}
        elif name == 't3_pending_request' and args.get('action') == 'list': out = {'requestIds': [q['request'] for q in asks.get(tid, [])]}
        elif name == 't3_pending_request' and args.get('action') == 'read': out = {'questions': next(q['questions'] for q in asks[tid] if q['request'] == args['requestId'])}
        elif name == 't3_thread_interrupt': halts.append(tid); status[tid] = 'interrupted'
        elif name == 't3_pending_request' and args.get('action') == 'respond':
            responds.append({'tok': tok, 'thread': tid, 'request': args['requestId'], 'answers': args['answers']})
            asks[tid] = [q for q in asks.get(tid, []) if q['request'] != args['requestId']]
            if not asks[tid]: status[tid] = 'running'
        return self.reply(200, {'jsonrpc': '2.0', 'id': rid, 'result': {'content': [{'type': 'text', 'text': json.dumps(out)}]}})
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
port = httpd.server_address[1]
(t3home / 'userdata' / 'server-runtime.json').write_text(json.dumps({'version': 1, 'pid': os.getpid(), 'origin': f'http://127.0.0.1:{port}', 'serverVersion': '0.1.18'}), encoding='utf-8')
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
def attack(aid, tasks, **more):
    ident, _ = write('attack', 't3-attack', {'attack': aid, 'project': 'Garden planner', 'folder': str(repo), 'tasks': tasks, **more})
    helper('open', 'nullovation-t3:attack/' + ident)
    a = json.loads((claude / 't3' / (ident + '.done.json')).read_text(encoding='utf-8'))
    return {t['key']: t['thread'] for t in a['tasks']}
tune = lambda aid, **d: write('tune', 't3-attack-tune', {'attack': aid, **d})[1]
go = lambda aid, key: write('go', 't3-attack-go', {'attack': aid, 'key': key})[1]
def result(aid, name, d): (claude / 't3' / ('attack-' + aid) / name).write_text(json.dumps(d), encoding='utf-8')
view = lambda aid: next((a for a in watch().get('attacks', []) if a['id'] == aid), None)
tv = lambda aid, key: next((t for t in view(aid)['tasks'] if t['key'] == key), None)
said = lambda aid: (view(aid).get('away') or {}).get('said', [])
T = lambda key, title, **o: {'key': key, 'title': title, 'kind': 'build', 'branch': 'attack/20261231-' + key.replace('_', '-'), 'thread': '', 'message': '# Task: ' + title + '\nProject: Garden planner', **o}
copy = lambda key: trees / ('attack-20261231-' + key.replace('_', '-'))
def commit_in(path, name, text, msg):
    (pathlib.Path(path) / name).write_text(text, encoding='utf-8'); git(path, 'add', '-A'); git(path, 'commit', '-q', '-m', msg)
    return git(path, 'rev-parse', 'HEAD')
def later(aid, by=61000):                                 # as if a minute had gone by: since he left, and since each thing stands as it does
    runs = state(); r = runs[aid]
    for k in ('at', 'back', 'ok'):
        if r.get('away', {}).get(k): r['away'][k] -= by
    for e in r.get('away', {}).get('said') or []: e['at'] -= by
    for x in [*r['tasks'].values(), r.get('merge') or {}, r.get('finish') or {}]:
        for k in ('stateAt', 'leaderTry', 'sent', 'asked', 'rushAt'):
            if x.get(k): x[k] -= by
    put_state(runs)
Q = lambda i, question, *labels, **o: {'id': i, 'header': i, 'question': question, 'options': [{'label': x, 'description': ''} for x in labels], **o}
MODELS = [{'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'efforts': ['medium', 'high', 'xhigh']}, {'provider': 'claudeAgent', 'model': 'claude-fable-5-2', 'efforts': ['high']}]
branch_of = lambda aid: 'attack/20270101-one-click-' + aid.lower()
own = lambda aid: trees / branch_of(aid).replace('/', '-')           # the attack's own copy of the folder
head = lambda ref='main', folder=None: git(folder or repo, 'rev-parse', '--verify', '-q', ref)
there = lambda ref: bool(head('refs/heads/' + ref))
def take(aid, kind='normal', tasks=(), **o):
    ident, _ = write('attack', 't3-attack', {'attack': aid, 'project': 'Garden planner', 'folder': str(repo), 'tasks': list(tasks), 'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'high',
                                             'one': {'kind': kind, 'branch': branch_of(aid), 'read': '# Take it from here: Garden planner', 'most': 3, 'models': MODELS, **o}})
    helper('open', 'nullovation-t3:attack/' + ident)
    return json.loads((claude / 't3' / (ident + '.done.json')).read_text(encoding='utf-8'))
ask = lambda aid, do, **o: write('one', 't3-attack-one', {'attack': aid, 'do': do, **o})[1]
let = lambda aid, do='stop', **o: write('let', 't3-attack-let', {'attack': aid, 'do': do, **o})[1]
def pick(aid, *tasks, **o): result(aid, 'pick.json', {'result': 'picked', 'tasks': [t if isinstance(t, dict) else {'task': t} for t in tasks], **o})
def leader(aid): return view(aid)['merge']['thread']
th = lambda aid, key: tv(aid, key)['thread']
def started(aid, n):                                      # one task a look
    look(n)
    for t in view(aid)['tasks']:
        if t.get('thread'): status.setdefault(t['thread'], 'running')
    look()
def finish(aid, key, name, **rep):                        # its Claude builds it and hands over
    commit_in(copy(key), name, key + '\n', 'Work on ' + key); result(aid, 'task-' + key + '.json', {'result': 'done', 'summary': 'Did ' + key, 'report': {'text': key + ' works now.', **rep}})
    status[th(aid, key)] = 'idle'; look()
def one_merge(aid, key, version):                         # the leader merges it into the attack's branch, in its own copy
    path = own(aid); git(path, 'merge', '--squash', '-q', 'attack/20261231-' + key); sha = commit_in(path, 'V-' + key, version + '\n', key.capitalize() + ' (' + version + ')')
    result(aid, 'merge-' + key + '.json', {'result': 'merged', 'commit': sha, 'version': version}); status[leader(aid)] = 'idle'; look()
    return sha
def tested(aid): status[leader(aid)] = 'running'; look(); result(aid, 'finish.json', {'result': 'tested'}); status[leader(aid)] = 'idle'; look()
def try_fits(aid, key): git(copy(key), 'merge', '-q', '--no-edit', branch_of(aid)); result(aid, 'try-' + key + '.json', {'result': 'fits'}); status[th(aid, key)] = 'idle'; look()

# ---------- the click, and the leader reading ----------
start = head()
pool = [T(k, k.capitalize() + ' the beds', **({'provider': 'claudeAgent', 'model': 'claude-fable-5-2', 'effort': 'high'} if k == 'dig' else {})) for k in ('dig', 'plant', 'water', 'weed', 'rake')]
a = take('n1', tasks=pool)
c = t3_calls('thread', 'start')[-1]
ok('the click starts its leader alone, in a copy of its own on the attack\'s branch, on the building\'s model', a['ok'] and a.get('reading') and not a['tasks'] and len(t3_calls('thread', 'start')) == 1 and c['args'][2] == str(repo)
   and c['args'][c['args'].index('--worktree') + 1] == 'main' and c['args'][c['args'].index('--branch') + 1] == branch_of('n1') and '--model' in c['args'] and own('n1').is_dir(), (a, c['args']))
ok('it gets the tasks as the city wrote them, how many at most, the models, its branch and its result file', c['message'].startswith('# Take it from here: Garden planner') and 'at most 3' in c['message'] and 'claude-fable-5-2 (high)' in c['message']
   and branch_of('n1') in c['message'] and 'pick.json' in c['message'] and str(repo) in c['message'])
status[a['thread']] = 'running'; look()
v = view('n1')
ok('the city hears that it reads, with the building\'s own folder and branch', v['state'] == 'reading' and v['one']['pick']['state'] == 'reading' and v['one']['kind'] == 'normal' and v['folder'] == str(repo) and v['base'] == 'main' and not v['tasks'] and 'away' not in v, v)
b = take('n2', tasks=pool)
ok('no other attack starts in that folder meanwhile', not b['ok'] and len(t3_calls('thread', 'start')) == 1, b)
status[a['thread']] = 'idle'; look(); n = len(sends(a['thread'])); later('n1'); runs = state(); runs['n1']['pick']['sent'] -= 60000; put_state(runs); look()
ok('ended without a word, it is asked once more', n == 0 and len(sends(a['thread'])) == 1 and 'pick.json' in sends(a['thread'])[0]['message'])
status[a['thread']] = 'running'; look()
pick('n1', {'task': 'Plant the beds', 'model': 'claude-opus-5-6', 'effort': 'xhigh'}, {'task': 'dig the beds', 'model': 'claude-opus-5-6', 'effort': 'medium'}, {'task': 'Build a castle'}, {'task': 'Water the beds', 'model': 'claude-haiku-5-5', 'effort': 'low'},
     {'task': 'Weed the beds'}, merge={'model': 'claude-fable-5-2', 'effort': 'high'}); status[a['thread']] = 'idle'; look()
v = view('n1')
ok('what it says it takes starts: only tasks it was given, no more than it may, in its order', v['state'] == 'running' and [t['key'] for t in v['tasks']] == ['plant', 'dig', 'water'] and 'pick' not in v['one'], v['tasks'])
started('n1', 3)
by = {x['args'][x['args'].index('--branch') + 1].rsplit('-', 1)[1]: x for x in t3_calls('thread', 'start')[1:]}
arg = lambda k, name: by[k]['args'][by[k]['args'].index(name) + 1]
ok('each in a copy of its own from the attack\'s branch, started in the building\'s folder', set(by) == {'plant', 'dig', 'water'} and all(arg(k, '--worktree') == branch_of('n1') and by[k]['args'][2] == str(repo) for k in by), list(by))
ok('on the model it picked, one the user picked himself first, and the attack\'s own for one that is not allowed',
   (arg('plant', '--model'), 'effort=xhigh' in by['plant']['args'], arg('dig', '--model'), arg('water', '--model'), 'effort=high' in by['water']['args']) == ('claude-opus-5-6', True, 'claude-fable-5-2', 'claude-opus-5-6', True))
ok('its merges run on what it picked for them', any(x['args'][:3] == ['thread', 'configure', a['thread']] and 'claude-fable-5-2' in x['args'] for x in calls()) and view('n1')['merge']['on']['model'] == 'claude-fable-5-2')
m = by['plant']['message']
ok('a task hears of its branch, the attack\'s, the building\'s folder and the report, and nothing of answering rounds', branch_of('n1') in m and str(repo) in m and '"report"' in m and ' answer "' not in m)

# ---------- merged on the attack's own branch, and back ----------
finish('n1', 'plant', 'plant.txt', decisions=[{'what': 'Roses first.', 'why': 'Nothing said which.'}, {'what': 'Old saves are gone.', 'why': 'They could not be read.', 'hard': True}, {'what': 'A third.'}])
ok('the first one done goes to its leader, in the same conversation', sends(a['thread'])[-1]['message'].startswith('# Attack merge: Garden planner') and 'attack/20261231-plant' in sends(a['thread'])[-1]['message'] and tv('n1', 'plant')['state'] == 'merging')
status[a['thread']] = 'running'; look()
one_merge('n1', 'plant', '1.0.1')
t = tv('n1', 'plant')
ok('it is on the attack\'s branch, and nothing of the building\'s own folder moved', t['state'] == 'merged' and t['version'] == '1.0.1' and head() == start and (own('n1') / 'plant.txt').is_file() and not (repo / 'plant.txt').exists())
ok('its own branch stays, without its copy', there('attack/20261231-plant') and not copy('plant').exists())
ok('its report is told, the decision that is hard to undo first, two at most', t['report'] == {'text': 'plant works now.', 'decisions': [{'what': 'Old saves are gone.', 'why': 'They could not be read.', 'hard': True}, {'what': 'Roses first.', 'why': 'Nothing said which.'}]}, t.get('report'))
finish('n1', 'dig', 'dig.txt'); try_fits('n1', 'dig'); status[a['thread']] = 'running'; look(); one_merge('n1', 'dig', '1.0.2')
let('n1', 'let', key='water'); look(); status[th('n1', 'water')] = 'interrupted'; look(2)
ok('a task let go of keeps its branch, and the last step comes: the full tests, no push', tv('n1', 'water')['state'] == 'let' and there('attack/20261231-water') and view('n1')['state'] == 'finishing'
   and helper.made_by(sends(a['thread'])[-1]['message']) == 'tested_prompt', view('n1')['state'])
status[a['thread']] = 'running'; look(); (own('n1') / 'plant.txt').write_text('half\n', encoding='utf-8'); result('n1', 'finish.json', {'result': 'tested'}); status[a['thread']] = 'idle'; look()
ok('said tested with files not committed in its copy, it is not', view('n1')['finish']['state'] == 'stuck' and view('n1')['state'] == 'finishing')
git(own('n1'), 'checkout', '-q', 'plant.txt'); look(); v = view('n1')
ok('tested, the branch comes back: nothing pushed, main as it was', v['state'] == 'back' and v['one']['backAt'] and head() == start == head('origin/main') and not v.get('pushed'), v['one'])
b = take('n2', tasks=pool)
ok('and no other attack starts there until it is decided', not b['ok'])

# ---------- trying it in the building's folder ----------
(repo / 'app.txt').write_text('mine\n', encoding='utf-8'); ask('n1', 'try'); look()
ok('with a file not committed there, the folder stays where it is and the city says why', 'tryAt' not in view('n1')['one'] and view('n1')['one']['why'] and git(repo, 'branch', '--show-current') == 'main' and (repo / 'app.txt').read_text() == 'mine\n')
ok('each ask is counted, one that could not be done too, so the city knows its press was seen', view('n1')['one'].get('asked') == 1, view('n1')['one'])
git(repo, 'checkout', '-q', 'app.txt'); (repo / 'dig.txt').write_text('mine too\n', encoding='utf-8'); ask('n1', 'try'); look(); one = view('n1')['one']
ok('nor over a new file of his by the name of one there: it is named, and stays as it was', 'tryAt' not in one and 'dig.txt' in one['why'] and git(repo, 'branch', '--show-current') == 'main' and (repo / 'dig.txt').read_text() == 'mine too\n', one)
(repo / 'dig.txt').unlink(); ask('n1', 'try'); look(); v = view('n1')
ok('clean, it goes on the attack\'s branch', v['one'].get('tryAt') and 'why' not in v['one'] and git(repo, 'branch', '--show-current') == branch_of('n1') and (repo / 'plant.txt').is_file(), v['one'])
(repo / 'plant.txt').write_text('changed while trying\n', encoding='utf-8'); ask('n1', 'home'); look()
ok('something changed while trying it is not taken along: it says so and stays', view('n1')['one'].get('tryAt') and view('n1')['one']['why'] and git(repo, 'branch', '--show-current') == branch_of('n1'))
git(repo, 'checkout', '-q', 'plant.txt'); ask('n1', 'home'); look()
ok('back to main, with the branch in its own copy again', 'tryAt' not in view('n1')['one'] and git(repo, 'branch', '--show-current') == 'main' and git(own('n1'), 'branch', '--show-current') == branch_of('n1'))
ask('n1', 'try'); look(); git(repo, 'switch', '-q', 'main'); runs = state(); look()
ok('switched back by hand, the city hears it too', 'tryAt' not in view('n1')['one'] and git(own('n1'), 'branch', '--show-current') == branch_of('n1'), view('n1')['one'])

# ---------- a file another program has open there: git switches without it, and says that went well ----------
if sys.platform == 'win32':
    import ctypes
    from ctypes import wintypes
    K = ctypes.WinDLL('kernel32'); K.CloseHandle.argtypes, K.CreateFileW.restype = [wintypes.HANDLE], wintypes.HANDLE
    K.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    hold = lambda path: K.CreateFileW(str(path), 0x80000000, 3, None, 3, 0x80, None)        # open to read, as Unity and editors have theirs: not to be replaced meanwhile
    whole = lambda branch: git(repo, 'branch', '--show-current') == branch and git(repo, 'status', '--porcelain') == ''
    c = own('n1'); (c / 'tool.txt').write_text('sharper\n', encoding='utf-8'); (c / 'old.txt').unlink(); git(c, 'add', '-A'); git(c, 'commit', '-q', '-m', 'Sharper tools')
    for name, how in (('tool.txt', 'changes'), ('old.txt', 'takes away')):
        h = hold(repo / name); ask('n1', 'try'); look(); one = view('n1')['one']
        ok(f'the branch {how} a file that is open elsewhere: the folder stays on main, whole, and the city names it', 'tryAt' not in one and name in one['why'] and whole('main') and git(c, 'branch', '--show-current') == branch_of('n1'), (one, git(repo, 'status', '-sb')))
        K.CloseHandle(h)
    ask('n1', 'try'); look()
    ok('closed there, the folder goes on the branch', view('n1')['one'].get('tryAt') and 'why' not in view('n1')['one'] and whole(branch_of('n1')) and not (repo / 'old.txt').exists() and (repo / 'tool.txt').read_text() == 'sharper\n')
    for name in ('tool.txt', 'dig.txt'):                   # changed there, and new there
        h = hold(repo / name); ask('n1', 'home'); look(); one = view('n1')['one']
        ok(f'the same on the way back, with one the branch {"changed" if name == "tool.txt" else "added"}: it stays there, whole', one.get('tryAt') and name in one['why'] and whole(branch_of('n1')), (one, git(repo, 'status', '-sb')))
        K.CloseHandle(h)
    ask('n1', 'home'); look()
    ok('and closed, it is back on main', 'tryAt' not in view('n1')['one'] and whole('main') and (repo / 'old.txt').is_file() and not (repo / 'dig.txt').exists())
    git(c, 'reset', '-q', '--hard', 'HEAD^'); look()

# ---------- one task taken out ----------
ask('n1', 'try'); look()
ask('n1', 'out', key='plant'); look(); v, msg = view('n1'), sends(a['thread'])[-1]['message']
ok('taking a task out puts the folder back on main and asks its leader, by the task\'s commit', helper.made_by(msg) == 'out_prompt' and tv('n1', 'plant')['commit'] in msg and v['one']['act']['do'] == 'out' and v['one']['act']['key'] == 'plant'
   and git(repo, 'branch', '--show-current') == 'main', v['one'])
status[a['thread']] = 'running'; look()
ok('while it is at it nothing else is taken', view('n1')['one']['act']['state'] == 'working' and (ask('n1', 'keep'), look()) and helper.made_by(sends(a['thread'])[-1]['message']) == 'out_prompt' and view('n1')['one']['act']['do'] == 'out')
result('n1', 'out-plant.json', {'result': 'out'}); status[a['thread']] = 'idle'; look()
ok('its word is held against git: the commit is still there', view('n1')['one']['act']['state'] == 'stuck' and tv('n1', 'plant')['state'] == 'merged')
go('n1', 'finish'); look(); status[a['thread']] = 'running'; look()
was, sha = tv('n1', 'dig')['commit'], tv('n1', 'plant')['commit']; git(own('n1'), 'rebase', '-q', '--onto', sha + '^', sha, branch_of('n1')); result('n1', 'out-plant.json', {'result': 'out'}); status[a['thread']] = 'idle'; look()
t, d = tv('n1', 'plant'), tv('n1', 'dig')
ok('carried on and dropped, the task is out with its own branch, and the other\'s commit is found under its new name', helper.again(sends(a['thread'])[-1]['message']) and t['state'] == 'let' and t['out'] and there('attack/20261231-plant') and 'act' not in view('n1')['one']
   and d['commit'] != was and d['commit'] == head(branch_of('n1'), own('n1')) and not (own('n1') / 'plant.txt').exists() and (own('n1') / 'dig.txt').is_file(), (t, d))

# ---------- kept ----------
commit_in(repo, 'by-hand.txt', 'mine\n', 'By hand'); (repo / 'app.txt').write_text('unfinished\n', encoding='utf-8')
ask('n1', 'keep'); look(); msg = sends(a['thread'])[-1]['message']
steps = lambda m: len(re.findall(r'(?m)^\d\. ', m)); whole = steps(msg)
ok('Keep it asks its leader to bring it in, by both branches and the folder', helper.made_by(msg) == 'keep_prompt' and str(repo) in msg and 'main' in msg and branch_of('n1') in msg)
status[a['thread']] = 'running'; look(); result('n1', 'keep.json', {'result': 'pushed'}); status[a['thread']] = 'idle'; look()
ok('its word is held against git here too', view('n1')['one']['act']['state'] == 'stuck' and view('n1')['state'] == 'back')
git(own('n1'), 'merge', '-q', '--no-edit', 'main'); git(repo, 'merge', '-q', '--ff-only', branch_of('n1')); look()
ok('merged but not pushed, it is not kept yet', view('n1')['state'] == 'back')
git(repo, 'push', '-q'); look(); v = view('n1')
ok('on main and pushed, it is kept: the user\'s own files as they were', v['state'] == 'finished' and v['kept'] and v['pushed'] and v.get('last') and head() == head('origin/main') and (repo / 'dig.txt').is_file() and (repo / 'app.txt').read_text() == 'unfinished\n', v)
ok('its branch and copy are gone, and those of what is in it; the ones that are not stay', not there(branch_of('n1')) and not own('n1').exists() and not there('attack/20261231-dig') and there('attack/20261231-plant') and there('attack/20261231-water'))
git(repo, 'checkout', '-q', 'app.txt')

# ---------- a rushed one: a round answered in its own file ----------
ROUND = {'config': {'title': 'Beds, Round 1'}, 'questions': [
    {'id': 'A1', 'section': 'Beds', 'title': 'Size', 'question': 'How big?', 'options': [{'label': 'Small', 'text': 'x'}, {'label': 'Big', 'text': 'y'}], 'recommend': 'Big',
     'followups': [{'id': 'A1a', 'when': ['Big'], 'title': 'Depth', 'question': 'How deep?', 'options': ['One', 'Two'], 'recommend': 'Two'}, {'id': 'A1b', 'when': ['Small'], 'title': 'Pots', 'options': ['Yes', 'No'], 'recommend': 'No'}]},
    {'id': 'B1', 'section': 'Beds', 'title': 'Rows', 'question': 'Which?', 'type': 'batch', 'options': ['Yes', 'No'], 'items': [{'id': 'r1', 'label': 'Roses', 'recommend': 'Yes'}, {'id': 'r2', 'label': 'Weeds'}]},
    {'id': 'C1', 'title': 'Color', 'question': 'Which color?', 'options': ['Red', 'Blue']},
    {'id': 'N1', 'title': 'Count', 'question': 'How many?', 'type': 'number', 'min': 1, 'max': 9, 'unit': 'beds', 'recommend': 4},
    {'id': 'K1', 'title': 'Order', 'question': 'In what order?', 'type': 'rank', 'options': ['a', 'b'], 'recommend': ['b', 'a']}]}
rounds = claude / 'wizard-rounds'
put_round = lambda name, d=ROUND: (rounds / name).write_text(json.dumps(d), encoding='utf-8')
read_round = lambda name: json.loads((rounds / name).read_text(encoding='utf-8'))
def clear(*keys):
    for k in keys:
        if copy(k).exists(): git(repo, 'worktree', 'remove', '--force', str(copy(k)))
        git(repo, 'branch', '-D', 'attack/20261231-' + k)
clear('plant', 'water')
a = take('r1', 'rushed', pool, most=5); L = a['thread']; status[L] = 'running'; look()
ok('a rushed one is left to its leader from the start', view('r1')['away'].get('rushed') and view('r1')['one']['kind'] == 'rushed', view('r1').get('away'))
pick('r1', *[t['title'] for t in pool]); status[L] = 'idle'; look(); started('r1', 5)
m = t3_calls('thread', 'start')[-1]['message']
ok('its tasks hear how to answer a round themselves, and what still waits for the user', ' answer "' in m and '--for r1/rake' in m and '"yours": true' in m)
ok('two rushed or not, a task started here says its own branch', all(there('attack/20261231-' + k) for k in ('dig', 'rake')) and len(view('r1')['tasks']) == 5)
put_round('beds.json')
r = helper('answer', 'beds.json', '--for', 'r1/dig')
ok('a question with nothing recommended is named, and nothing is written', r.returncode == 1 and b'B1.r2' in r.stdout and b'C1' in r.stdout and 'meta' not in read_round('beds.json'), r.stdout)
r = helper('answer', str(rounds / 'beds.json'), '--for', 'r1/dig', '--set', 'B1.r2=No', '--set', 'C1=Green'); d = read_round('beds.json')
by = {x['id']: x for x in d['answers']}
ok('answered, the round is whole and says by whom', r.returncode == 0 and d['meta']['tool'] == 'decision-wizard' and (d['meta']['answered'], d['meta']['open'], d['meta']['total']) == (5, 0, 5) and d['meta']['by'] == 'claude' and d['round'] == ROUND, d['meta'])
ok('each question as the wizard writes it: a pick, a typed one, a table, a number with its unit, an order, and the follow-ups that open',
   (by['A1']['status'], by['A1']['answer'], [(f['id'], f['status'], f['answer']) for f in by['A1']['followups']]) == ('picked', 'Big', [('A1a', 'picked', 'Two'), ('A1b', 'not_needed', '')])
   and (by['C1']['status'], by['C1']['answer']) == ('custom', 'Green') and [(x['id'], x['answer']) for x in by['B1']['items']] == [('r1', 'Yes'), ('r2', 'No')] and by['B1']['answered_items'] == 2
   and (by['N1']['answer'], by['N1']['unit']) == (4, 'beds') and (by['K1']['status'], by['K1']['answer']) == ('ranked', ['b', 'a']), by)
ok('no other attack\'s task may answer one', helper('answer', 'beds.json', '--for', 'n1/dig').returncode == 1 and helper('answer', 'beds.json', '--for', 'r1/nobody').returncode == 1 and helper('answer', 'beds.json').returncode == 1)
look()
ok('the city hears of it at once', [(e.get('kind'), e.get('round'), e['key']) for e in said('r1')] == [('round', 'beds.json', 'dig')], said('r1'))
# one that stops for its round after all, as with a skill from before
put_round('pots.json', {**ROUND, 'questions': ROUND['questions'][:1] + ROUND['questions'][3:]}); result('r1', 'task-plant.json', {'result': 'round', 'round': 'pots.json'}); status[th('r1', 'plant')] = 'idle'; n = len(sends(th('r1', 'plant'))); look()
ok('one that stops for its round is answered in the file at once, with no minute to wait, and told to go on', read_round('pots.json').get('meta', {}).get('by') == 'claude' and len(sends(th('r1', 'plant'))) == n + 1 and tv('r1', 'plant')['state'] == 'working'
   and len([e for e in said('r1') if e.get('round') == 'pots.json']) == 1, (tv('r1', 'plant'), said('r1')))
status[th('r1', 'plant')] = 'running'; look()

# ---------- what stopped carries on, and it comes back without what only the user can say ----------
status[th('r1', 'weed')] = 'failed'; look(); n = len(sends(th('r1', 'weed')))
ok('one that failed waits a minute', tv('r1', 'weed')['state'] == 'stopped' and n == 0)
for k in range(3):
    later('r1'); look(); status[th('r1', 'weed')] = 'running'; look(); status[th('r1', 'weed')] = 'failed'; look()
n = len(sends(th('r1', 'weed'))); later('r1'); look(2)
ok('then it is told to carry on, three times at most', n == 3 and len(sends(th('r1', 'weed'))) == 3, n)
result('r1', 'task-water.json', {'result': 'waiting', 'why': 'The mock is ready: the beds in two layouts', 'yours': True}); status[th('r1', 'water')] = 'idle'; look()
finish('r1', 'dig', 'dig2.txt'); status[L] = 'running'; look(); one_merge('r1', 'dig', '1.1.1')
finish('r1', 'plant', 'plant2.txt'); try_fits('r1', 'plant'); status[L] = 'running'; look(); one_merge('r1', 'plant', '1.1.2')
runs = state(); runs['r1']['tasks']['rake'].update({'state': 'stopped', 'back': ms() + 3600000}); put_state(runs); status[th('r1', 'rake')] = 'failed'; later('r1'); later('r1'); look()
ok('while one waits for the usage to be back, it waits with it', view('r1')['state'] == 'running' and tv('r1', 'weed')['state'] == 'stopped' and tv('r1', 'water')['state'] == 'waiting', [(t['key'], t['state']) for t in view('r1')['tasks']])
finish('r1', 'rake', 'rake.txt'); try_fits('r1', 'rake'); status[L] = 'running'; look(); one_merge('r1', 'rake', '1.1.3'); later('r1'); look(2); v = view('r1')
ok('with only what the user can say left, it comes back without that: a mock, and one that would not go on', (tv('r1', 'water')['state'], tv('r1', 'water').get('stays'), tv('r1', 'weed')['state'], tv('r1', 'weed').get('stays')) == ('let', 'mock', 'let', 'stopped')
   and there('attack/20261231-water') and v['state'] == 'finishing', [(t['key'], t['state'], t.get('stays')) for t in v['tasks']])
tested('r1')
ok('tested, its branch is back', view('r1')['state'] == 'back')

# ---------- thrown away ----------
d = read_round('pots.json'); d['answers'][0]['answer'] = 'Small'; (rounds / 'pots.json').write_text(json.dumps(d), encoding='utf-8')      # the user changed that one since
ask('r1', 'throw'); look(); v = view('r1')
ok('thrown away, the branch goes with the work on it, and main never saw any of it', v['state'] == 'finished' and v['thrown'] and not there(branch_of('r1')) and not own('r1').exists() and not any(there('attack/20261231-' + k) for k in ('dig', 'plant', 'rake'))
   and not (repo / 'dig2.txt').exists() and head() == head('origin/main'), v)
ok('a task that waits for the user keeps its branch', there('attack/20261231-water') and there('attack/20261231-weed'))
d = read_round('beds.json')
ok('the round Claude answered is open again, as the wizard saves an open one', v.get('cleared') == ['beds.json'] and (d['meta']['answered'], d['meta']['open']) == (0, 5) and 'by' not in d['meta'] and all(x['status'] == 'open' or x['status'] == 'batch' and x['answered_items'] == 0 for x in d['answers']), d['meta'])
ok('one the user changed is theirs, and stays', read_round('pots.json')['meta']['answered'] > 0)
r = helper('answer', 'beds.json', '--for', 'r1/water'); runs = state()

# ---------- the user is back while a rushed one runs ----------
clear('water', 'weed')
a = take('r2', 'rushed', pool[:1]); status[a['thread']] = 'running'; look(); pick('r2', pool[0]['title']); status[a['thread']] = 'idle'; look(); started('r2', 1)
tune('r2', do='back'); look(); put_round('late.json')
ok('once the user is back, a round waits for them again', helper('answer', 'late.json', '--for', 'r2/dig', '--set', 'B1.r2=No', '--set', 'C1=Red').returncode == 1 and 'meta' not in read_round('late.json'))

# ---------- stopped ----------
let('r2'); look(); status[th('r2', 'dig')] = 'interrupted'; look(3); v = view('r2')
ok('stopped with nothing on its branch, that branch goes and the task keeps its own', v['state'] == 'finished' and v.get('stopped') and not there(branch_of('r2')) and there('attack/20261231-dig') and th('r2', 'dig') in halts, v)
clear('dig')
a = take('s1', tasks=pool[:2]); L = a['thread']; status[L] = 'running'; look(); pick('s1', *[t['title'] for t in pool[:2]]); status[L] = 'idle'; look(); started('s1', 2)
finish('s1', 'dig', 'dig3.txt'); status[L] = 'running'; look(); one_merge('s1', 'dig', '1.2.0')
added = attack('s1', [T('weed', 'Weed the beds')]); c = t3_calls('thread', 'start')[-1]; look()
ok('a task added while it runs starts from the attack\'s branch too', added.get('weed') and c['args'][c['args'].index('--worktree') + 1] == branch_of('s1') and c['args'][2] == str(repo) and branch_of('s1') in c['message']
   and (copy('weed') / 'dig3.txt').is_file(), c['args'])
status[added['weed']] = 'running'; look()
let('s1'); look(); status[th('s1', 'plant')] = status[th('s1', 'weed')] = 'interrupted'; look(2)
ok('stopped with something on it, that is tested and comes back now', view('s1')['state'] == 'finishing' and view('s1').get('stopped') and tv('s1', 'plant')['state'] == 'let', view('s1')['state'])
status[L] = 'running'; look(); let('s1'); look(); v = view('s1')
ok('stopped once more in its tests, it comes back untested, and says so', v['state'] == 'back' and v['one'].get('untested') and L in halts, v['one'])
status[L] = 'interrupted'; ask('s1', 'keep'); look(); msg = sends(L)[-1]['message']
ok('kept untested, its leader is told to test it first', helper.made_by(msg) == 'keep_prompt' and steps(msg) == whole + 1, msg)
later('s1'); runs = state(); runs['s1']['one']['act']['sent'] -= 60000; put_state(runs); status[L] = 'failed'; look()
ok('one that stops on the way in says so, and the branch is still theirs', view('s1')['one']['act']['state'] == 'stopped' and view('s1')['state'] == 'back', view('s1')['one'])
ask('s1', 'throw'); look()
clear('dig', 'plant', 'weed')

# ---------- nothing to take, and cancelled ----------
a = take('z1', tasks=pool); status[a['thread']] = 'running'; look(); result('z1', 'pick.json', {'result': 'none', 'why': 'Every one of them needs an account.'}); status[a['thread']] = 'idle'; look(); v = view('z1')
ok('nothing it can finish: it says why, and nothing is left of it', v['state'] == 'finished' and v['none'] == 'Every one of them needs an account.' and not v['tasks'] and not there(branch_of('z1')) and not own('z1').exists(), v)
a = take('z2', tasks=pool); status[a['thread']] = 'running'; look(); let('z2'); look(); v = view('z2')
ok('cancelled while it reads, its leader is stopped and nothing starts', v['state'] == 'finished' and v['cancelled'] and a['thread'] in halts and not there(branch_of('z2')), v)
bad = take('z3', 'hasty', pool)
ok('an ask with no kind the helper knows starts nothing', not bad['ok'])
p = write('one', 't3-attack-one', {'attack': 's1', 'do': 'explode'}); look()
ok('an ask it does not know is left out', not p[1].exists() and view('s1')['state'] == 'finished')
ok('the city knows this watcher does it', watch().get('oneClick') == 1)

# ---------- the skill's file says what the watcher asks for and reads ----------
skill = ROOT / '.claude' / 'skills' / 'nullovation-city'; ref = (skill / 'references' / 'one-click.md').read_text(encoding='utf-8'); attack_md = (skill / 'references' / 'attack.md').read_text(encoding='utf-8')
heads = set(re.findall(r'(?m)^#+ (.+)$', ref)); sent = [c['message'] for c in calls() if 'references/one-click.md' in c['message']]
ok('the skill\'s front page points to it by the message that begins one', '`references/one-click.md`' in (skill / 'SKILL.md').read_text(encoding='utf-8') and '# Take it from here: ' in (skill / 'SKILL.md').read_text(encoding='utf-8'))
ok('and the messages that name a part of it name one that is there', sent and all(x in heads for m in sent for x in re.findall(r'one-click\.md says under (\w[\w ]+?):', m)), [x for m in sent for x in re.findall(r'one-click\.md says under (\w[\w ]+?):', m)])
ok('every result the watcher reads of one is in it', all('"result": "' + w + '"' in ref for w in ('picked', 'none', 'tested', 'out', 'stuck')) and all('`' + w + '`' in ref for w in ('pushed', 'committed', 'waiting', 'round')))
blocks = [json.loads(x) for x in re.findall(r'(?s)```json\n(.+?)```', ref)]
ok('its example of a pick has the shape the watcher takes', len(blocks) == 1 and blocks[0]['result'] == 'picked' and set(blocks[0]['tasks'][0]) == {'task', 'taskId', 'model', 'effort'} and set(blocks[0]['merge']) == {'model', 'effort'}, blocks)
done = json.loads(re.search(r'(?s)```json\n(\{ "result": "done".+?)```', attack_md)[1])
ok('and a task\'s part of the report is in the attack\'s file, for every attack', set(done['report']) == {'text', 'decisions'} and set(done['report']['decisions'][0]) <= {'what', 'why', 'hard'}, done.get('report'))
ok('with the command that answers a round, and where only that attack uses it', '--set' in ref and '"yours": true' in ref and 'one-click.md' in attack_md)
httpd.shutdown()
print('no console errors')
