"""Pass 159: an attack left to its leader, as the T3 watcher does it (his task "Tell an attack's leader I'm leaving, so it
goes on without me": "While I am away, Claude's questions and rounds get what Claude recommends, the ones that wait
already too. Nothing is sent in the first minute ... All of it works with the city closed."). The city asks with
t3/tune-<id>.json, do leave or back, which names the attack alone. While he is away the watcher answers a question as
T3's window would, through a full-access sign-in, and tells a round not begun, what Claude stopped to ask, and a stuck
merge to go on, in its own words, a minute after he left and a minute after each came; two tasks that disagree are
settled Claude's way. A mock, a round he began, code he reads first, an OK and a merge stuck on his own files wait for
him, and so does what Claude says is his own ("yours": true), or hands back unchanged. What was answered is kept, and
holds the push: the last step ends before it, a wave that starts by itself still starts, and Push it pushes. Against a
fake t3 command that makes real git worktrees, a fake T3 server that signs agents in, and a real git repository."""
import http.server, json, os, pathlib, subprocess, sys, threading, time, urllib.parse
from testkit import Helper, ROOT, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))

work = pathlib.Path(work_dir(prefix='nc-leave-'))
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
(repo / 'app.txt').write_text('one\n', encoding='utf-8')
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
sys.exit(2)
''', encoding='utf-8')
WRAP.write_text(f'import runpy, sys\nsys.argv = [{str(FAKE_T3)!r}, {str(LOG)!r}, {str(trees)!r}] + sys.argv[1:]\nrunpy.run_path({str(FAKE_T3)!r}, run_name="__main__")\n', encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{WRAP}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
calls = lambda: json.loads(LOG.read_text()) if LOG.exists() else []
t3_calls = lambda *kind: [c for c in calls() if c['args'][:len(kind)] == list(kind)]
sends = lambda tid=None: [c for c in t3_calls('thread', 'send') if tid is None or c['args'][2] == tid]

# ---------- the fake T3 server: the threads' states, what they ask, and its sign-in for agents ----------
now_iso = lambda: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())
status, asks, responds, S = {}, {}, [], {'refuse': False}     # thread -> its status; thread -> its requests; what was answered; T3 not letting an agent in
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
        for k in ('stateAt', 'leaderTry', 'sent', 'asked'):
            if x.get(k): x[k] -= by
    put_state(runs)
Q = lambda i, question, *labels, **o: {'id': i, 'header': i, 'question': question, 'options': [{'label': x, 'description': ''} for x in labels], **o}
ROUND = {'config': {'title': 'Bed sizes, Round 1'}, 'questions': [{'id': 'A1', 'title': 'Size', 'question': 'How big?', 'options': ['Small', 'Big'], 'recommend': 'Small'}]}
def round_file(name, answered=None):
    d = ROUND if answered is None else {'meta': {'tool': 'decision-wizard', 'wizard_title': 'Bed sizes, Round 1', 'total': 1, 'answered': answered, 'open': 1 - answered},
                                         'answers': [{'id': 'A1', 'status': 'picked' if answered else 'open', 'answer': 'Big' if answered else '', 'comment': 'thinking' if answered == 0 else ''}], 'round': ROUND}
    (claude / 'wizard-rounds' / name).write_text(json.dumps(d), encoding='utf-8')
def merge_in(aid, key, version):                           # the merge thread did what it was asked: the branch is in, as one commit
    mt = view(aid)['merge']['thread']; git(repo, 'merge', '--squash', '-q', 'attack/20261231-' + key.replace('_', '-')); sha = commit_in(repo, 'VERSION', version + '\n', key + ' (' + version + ')')
    result(aid, 'merge-' + key + '.json', {'result': 'merged', 'commit': sha, 'version': version}); status[mt] = 'idle'
    return mt
pushed = lambda: git(repo, 'rev-parse', 'main') == git(remote, 'rev-parse', 'main')

try:
    # ---------- six tasks: a question, a round not begun, a round he began, what Claude stopped to ask, a mock, and one at work ----------
    th = attack('at1', [T('t_q', 'Pick the soil'), T('t_r', 'Size the beds'), T('t_rb', 'Name the beds'), T('t_w', 'Draw the paths'), T('t_m', 'Draw the gate'), T('t_work', 'Save a plan')])
    status.update({v: 'running' for v in th.values()}); look()
    status[th['t_q']] = 'waiting'; asks[th['t_q']] = [{'request': 'rq1', 'questions': [Q('q1', 'Which soil?', 'Loam (Recommended)', 'Sand'), Q('q2', 'How deep?', 'Shallow', 'Deep')]}]
    round_file('beds.json'); round_file('names.json', 0)
    for k, r in (('t_r', {'result': 'round', 'round': 'beds.json'}), ('t_rb', {'result': 'round', 'round': 'names.json'}), ('t_w', {'result': 'waiting', 'why': 'Gravel or grass for the paths?'}),
                 ('t_m', {'result': 'waiting', 'why': 'The mock is ready: the gate in three shapes.'})):
        status[th[k]] = 'idle'; result('at1', 'task-' + k + '.json', r)
    look(2)
    states = lambda aid: {t['key']: t['state'] for t in view(aid)['tasks']}
    ok('five wait for him, one is at work', states('at1') == {'t_q': 'waiting', 't_r': 'round', 't_rb': 'round', 't_w': 'waiting', 't_m': 'waiting', 't_work': 'working'}, states('at1'))
    ok('the watcher says it can be left to its leader', watch().get('leaving') == 1)
    later('at1'); look()
    ok('nobody left: nothing is answered, however long it waits', not responds and not sends() and 'away' not in view('at1') and not any('leaderAt' in t for t in view('at1')['tasks']), (responds, len(sends())))

    # ---------- I'm leaving: nothing in the first minute ----------
    p = tune('at1', do='leave'); look()
    v = view('at1')
    ok('told: the ask is taken once, and the attack says since when', not p.exists() and abs(v['away']['at'] - ms()) < 60000 and v['away']['said'] == [] and 'waits' not in v['away'], v.get('away'))
    lead = {t['key']: t.get('leaderAt') for t in v['tasks']}
    ok('what its leader will answer says when: the question, the round not begun and what Claude stopped to ask', all(lead[k] and 50000 < lead[k] - ms() <= 61000 for k in ('t_q', 't_r', 't_w')), lead)
    ok('a round he began, a mock and one at work are not its leader\'s', not any(lead[k] for k in ('t_rb', 't_m', 't_work')), lead)
    look(2)
    ok('nothing is sent in the first minute', not responds and not sends())
    p = tune('at1', do='back'); look()
    ok('back within the minute: a slip costs nothing', not responds and not sends() and view('at1')['away']['back'] and not any('leaderAt' in t for t in view('at1')['tasks']), view('at1')['away'])

    # ---------- a minute after he left ----------
    tune('at1', do='leave'); look(); later('at1'); n = len(t3_calls('auth', 'session', 'issue')); look()
    r = responds[-1] if responds else {}
    ok('the question is answered as T3\'s window would, by an agent signed in at full access', len(responds) == 1 and (r['tok'], r['thread'], r['request']) == ('full-1', th['t_q'], 'rq1'), responds)
    ok('each of its questions gets the leader\'s own words', set(r['answers']) == {'q1', 'q2'} and all(helper.made_by(a) == 'leave_prompt' for a in r['answers'].values()), r.get('answers'))
    ok('no key that can write is kept', any(x['args'][3] == 'mcp-sess' for x in t3_calls('auth', 'session', 'revoke')) and len([x for x in t3_calls('auth', 'session', 'issue')[n:] if 'access:write' in x['args']]) == 1
       and 'full-1' not in ''.join(f.read_text(errors='ignore') for f in (local / 'Nullovation City').glob('*')))
    told = {k: [helper.made_by(c['message']) for c in sends(th[k])] for k in th}
    ok('the round not begun and what Claude stopped to ask are told to go on, in the watcher\'s words', told['t_r'] == ['leave_prompt'] and told['t_w'] == ['leave_prompt'], told)
    ok('each names its result file', str(claude / 't3' / 'attack-at1' / 'task-t_r.json') in sends(th['t_r'])[0]['message'])
    ok('the round he began and the mock are left for him', told['t_rb'] == [] and told['t_m'] == [], told)
    ok('told, they are at work again', states('at1')['t_r'] == 'working' and states('at1')['t_w'] == 'working', states('at1'))
    s = said('at1')
    ok('what was asked and answered is kept: the question with what Claude recommends, the other its own call', [(e['key'], e.get('q'), e.get('a')) for e in s if e['key'] == 't_q'] == [('t_q', 'Which soil?', 'Loam'), ('t_q', 'How deep?', '')], s)
    ok('the round by its file, and what it stopped to ask in its words', [e for e in s if e['key'] == 't_r'][0].get('round') == 'beds.json' and [e for e in s if e['key'] == 't_w'][0]['q'] == 'Gravel or grass for the paths?' and all(e['title'] and e['at'] for e in s), s)
    ok('and it holds the push', view('at1')['away'].get('waits') is True)
    look(2)
    ok('nothing is said twice', len(responds) == 1 and len(sends()) == 2)

    # ---------- what Claude says is his own, and what comes back unchanged ----------
    status[th['t_w']] = 'running'; status[th['t_r']] = 'running'; look()
    time.sleep(0.05); status[th['t_w']] = 'idle'; result('at1', 'task-t_w.json', {'result': 'waiting', 'why': 'Only you know which neighbour to ask.', 'yours': True})
    status[th['t_r']] = 'idle'; result('at1', 'task-t_r.json', {'result': 'round', 'round': 'beds.json'}); look(2); later('at1'); look(2)
    ok('what Claude says is his own waits for him, and was not answered after all', states('at1')['t_w'] == 'waiting' and len(sends(th['t_w'])) == 1 and not [e for e in said('at1') if e['key'] == 't_w'] and 'leaderAt' not in tv('at1', 't_w'), (tv('at1', 't_w'), said('at1')))
    ok('a round handed back as it was is not told again', states('at1')['t_r'] == 'round' and len(sends(th['t_r'])) == 1 and not [e for e in said('at1') if e['key'] == 't_r'] and 'leaderAt' not in tv('at1', 't_r'), tv('at1', 't_r'))

    # ---------- a question that comes later waits its own minute; one that takes no words gets the choice Claude recommends ----------
    status[th['t_q']] = 'waiting'; asks[th['t_q']] = [{'request': 'rq2', 'questions': [Q('q3', 'Mulch too?', 'No', 'Yes (Recommended)', allowCustomAnswer=False)]}]; look(2)
    ok('a question that came a moment ago is not answered yet', len(responds) == 1 and tv('at1', 't_q').get('leaderAt', 0) > ms(), tv('at1', 't_q'))
    later('at1'); look()
    ok('a minute on it is, with the choice Claude recommends', len(responds) == 2 and responds[-1]['answers'] == {'q3': 'Yes (Recommended)'} and said('at1')[-1]['a'] == 'Yes', responds[-1:])

    # ---------- an OK only T3's window gives; T3 not letting the agent in ----------
    status[th['t_work']] = 'waiting'; look(2); later('at1'); look()
    ok('an OK is never its leader\'s to give', len(responds) == 2 and 'leaderAt' not in tv('at1', 't_work'), tv('at1', 't_work'))
    status[th['t_work']] = 'running'
    S['refuse'] = True; status[th['t_q']] = 'waiting'; asks[th['t_q']] = [{'request': 'rq3', 'questions': [Q('q4', 'Edge the beds?', 'Yes (Recommended)', 'No')]}]; look(2); later('at1'); look()
    ok('T3 not letting it in: nothing is said, and it is tried again a minute later', len(responds) == 2 and tv('at1', 't_q').get('leaderAt', 0) > ms() and len(said('at1')) == 3, (tv('at1', 't_q'), said('at1')))
    S['refuse'] = False; later('at1'); look()
    ok('then it is answered', len(responds) == 3 and responds[-1]['request'] == 'rq3' and said('at1')[-1]['q'] == 'Edge the beds?')

    # ---------- I'm back: the next questions wait for him again; what was answered stays said ----------
    tune('at1', do='back'); look()
    status[th['t_q']] = 'waiting'; asks[th['t_q']] = [{'request': 'rq4', 'questions': [Q('q5', 'One more?', 'Yes (Recommended)', 'No')]}]; look(2); later('at1'); look(2)
    v = view('at1')
    ok('back: the next question waits for him', len(responds) == 3 and v['away']['back'] >= v['away']['at'] and 'leaderAt' not in tv('at1', 't_q'), v['away'])
    ok('what was answered stays said, and still holds the push', len(v['away']['said']) == 4 and v['away'].get('waits') is True, v['away'])
    asks[th['t_q']] = []; status[th['t_q']] = 'running'

    # ---------- two tasks that want opposite things are settled Claude's way ----------
    tune('at1', do='leave'); look()
    runs = state(); t = runs['at1']['tasks']['t_work']      # as its merge left it: it stepped aside, since it and a merged task want opposite things
    t.update({'state': 'clash', 'with': 'Size the beds', 'settle': 'Keep the grid.', 'why': 'They disagree.', 'doneAt': ms(), 'ran': 'run-1', 'handed': ms()}); put_state(runs)
    n = len(sends(th['t_work'])); status[th['t_work']] = 'idle'; look(2); later('at1'); look()
    ok('two tasks that disagree, where Claude says how it would settle them: its leader says yes, and it is back in line for its merge', states('at1')['t_work'] == 'done' and view('at1')['line'] == ['t_work']
       and len(sends(th['t_work'])) == n and said('at1')[-1]['a'] == 'Keep the grid.', (states('at1'), view('at1')['line'], said('at1')[-1]))

    # ---------- the merge: stuck on something to decide it is told; stuck on his own files it waits ----------
    for k in ('t_q', 't_r', 't_rb', 't_w', 't_m'):
        runs = state(); runs['at1']['tasks'][k].update({'state': 'let', 'letAt': ms()}); put_state(runs)
    commit_in(copy('t_work'), 'plan.txt', 'plan\n', 'Save a plan'); look(3)
    mt = view('at1')['merge'].get('thread')
    ok('the last task goes on to its merge, which is told he agreed', states('at1')['t_work'] == 'merging' and bool(mt) and helper.holds(t3_calls('thread', 'start')[-1]['message'], 'AGREED'), view('at1')['merge'])
    status[mt] = 'idle'; result('at1', 'merge-t_work.json', {'result': 'stuck', 'why': 'yours.txt is changed in your folder.', 'files': ['yours.txt']}); later('at1'); look(2); later('at1'); look(2)
    ok('a merge stuck on files he changed waits for him', view('at1')['merge']['state'] == 'stuck' and 'leaderAt' not in view('at1')['merge'] and not sends(mt), view('at1')['merge'])
    status[mt] = 'running'; look(); time.sleep(0.05); status[mt] = 'idle'; result('at1', 'merge-t_work.json', {'result': 'stuck', 'why': 'Keep the old save format too?'}); later('at1', 30000); look(2)
    ok('one stuck on something to decide is its leader\'s, in a minute', view('at1')['merge'].get('leaderAt', 0) > ms(), view('at1')['merge'])
    later('at1'); look()
    ok('then it is told to go on, and merges on', helper.made_by(sends(mt)[-1]['message']) == 'leave_prompt' and view('at1')['merge']['state'] == 'merging' and said('at1')[-1]['q'] == 'Keep the old save format too?', view('at1')['merge'])

    # ---------- the push waits: the last step ends before it ----------
    status[mt] = 'running'; look(); merge_in('at1', 't_work', '1.0.1'); look(2)
    fin = sends(mt)[-1]['message']
    ok('every task in: the last step is asked to stop before the push', view('at1')['state'] == 'finishing' and helper.made_by(fin) == 'finish_prompt' and '"tested"' in fin, fin)
    status[mt] = 'running'; look(); status[mt] = 'idle'; result('at1', 'finish.json', {'result': 'tested'}); look(2)
    v = view('at1')
    ok('merged and tested, the push waits for him, the city open or not', v['state'] == 'finishing' and v['finish']['state'] == 'held' and not pushed() and 'pushed' not in v, v['finish'])
    look(3)
    ok('for as long as it takes', view('at1')['finish']['state'] == 'held' and helper.made_by(sends(mt)[-1]['message']) == 'finish_prompt')
    tune('at1', do='back'); go('at1', 'finish'); look()
    ok('Push it: the merge thread is asked for the push that waited', helper.made_by(sends(mt)[-1]['message']) == 'push_prompt' and view('at1')['finish']['state'] == 'working' and view('at1')['away'].get('ok') and 'waits' not in view('at1')['away'], view('at1'))
    look()
    ok('its old word is not taken for the push', view('at1')['state'] == 'finishing')
    status[mt] = 'running'; look(); git(repo, 'push', '-q'); status[mt] = 'idle'; result('at1', 'finish.json', {'result': 'pushed'}); look()
    v = view('at1')
    ok('pushed, and over, what was answered still said', v['state'] == 'finished' and v['pushed'] is True and pushed() and len(v['away']['said']) == 6, v)

    # ---------- nothing came up: it pushes as always ----------
    th = attack('at2', [T('u_one', 'Plant the hedge')]); status[th['u_one']] = 'running'; look(); tune('at2', do='leave'); look()
    commit_in(copy('u_one'), 'hedge.txt', 'hedge\n', 'Hedge'); status[th['u_one']] = 'idle'; result('at2', 'task-u_one.json', {'result': 'done', 'summary': 'Hedge', 'changes': ['x']}); look(3)
    mt = merge_in('at2', 'u_one', '1.0.2'); look(2)
    fin = sends(mt)[-1]['message']
    ok('left, with nothing answered: the last step pushes as always', helper.made_by(fin) == 'finish_prompt' and '"tested"' not in fin and view('at2')['away']['said'] == [], fin)
    status[mt] = 'running'; look(); status[mt] = 'waiting'; asks[mt] = [{'request': 'rf1', 'questions': [Q('f1', 'A test is flaky. Run it again?', 'Yes (Recommended)', 'No')]}]; look(2); later('at2'); look()
    a = responds[-1]['answers']['f1']
    ok('a question in the last step is answered too, and told to stop before the push', responds[-1]['thread'] == mt and helper.made_by(a) == 'leave_prompt' and '"tested"' in a and said('at2')[-1]['key'] == 'finish', a)
    look(); status[mt] = 'idle'; result('at2', 'finish.json', {'result': 'tested'}); look(2)
    ok('so its push waits as well', view('at2')['finish']['state'] == 'held' and not pushed())
    go('at2', 'finish'); look(); status[mt] = 'running'; look(); git(repo, 'push', '-q'); status[mt] = 'idle'; result('at2', 'finish.json', {'result': 'pushed'}); look()
    ok('until Push it', view('at2')['state'] == 'finished' and view('at2')['pushed'] is True)

    # ---------- a wave that starts by itself still starts, from what is merged on this PC ----------
    th = attack('w1', [T('w_one', 'Dig the pond')], then=[{'attack': 'w2', 'tasks': [T('w_two', 'Fill the pond')]}]); status[th['w_one']] = 'running'; look(); tune('w1', do='leave'); look()
    status[th['w_one']] = 'waiting'; asks[th['w_one']] = [{'request': 'rw1', 'questions': [Q('w1', 'Round or square?', 'Round (Recommended)', 'Square')]}]; look(2); later('w1'); look()
    ok('wave 1 has a question answered for him', len(said('w1')) == 1)
    commit_in(copy('w_one'), 'pond.txt', 'pond\n', 'Pond'); status[th['w_one']] = 'idle'; result('w1', 'task-w_one.json', {'result': 'done', 'summary': 'Pond', 'changes': ['x']}); look(3)
    mt = merge_in('w1', 'w_one', '1.0.3'); look(2)
    status[mt] = 'running'; look(); status[mt] = 'idle'; result('w1', 'finish.json', {'result': 'tested'}); look(2)
    v1, v2 = view('w1'), view('w2')
    ok('its push waits, and the next wave starts all the same', v1['state'] == 'finished' and not v1.get('pushed') and not pushed() and v2 and v2['state'] == 'running', (v1, v2))
    ok('the next wave is left to its leader too, and what was answered still holds its push', v2['away']['at'] == v1['away']['at'] and v2['away'].get('waits') is True and v2['away']['said'] == [], v2.get('away'))
    look(3); t2 = tv('w2', 'w_two')['thread']
    ok('it starts from what is merged on this PC', bool(t2) and (copy('w_two') / 'pond.txt').exists(), tv('w2', 'w_two'))
    status[t2] = 'running'; look(); commit_in(copy('w_two'), 'water.txt', 'water\n', 'Water'); status[t2] = 'idle'; result('w2', 'task-w_two.json', {'result': 'done', 'summary': 'Water', 'changes': ['x']}); look(3)
    mt = merge_in('w2', 'w_two', '1.0.4'); look(2)
    ok('and its own last step stops before the push, with nothing answered in it', '"tested"' in sends(mt)[-1]['message'], sends(mt)[-1]['message'])
    status[mt] = 'running'; look(); status[mt] = 'idle'; result('w2', 'finish.json', {'result': 'tested'}); look(2); go('w2', 'finish'); look()
    status[mt] = 'running'; look(); git(repo, 'push', '-q'); status[mt] = 'idle'; result('w2', 'finish.json', {'result': 'pushed'}); look()
    ok('one Push it at the end pushes both waves', view('w2')['state'] == 'finished' and view('w2')['pushed'] is True and pushed())
except Exception:
    import traceback; traceback.print_exc(); print(open(local / "Nullovation City" / "last-t3-watch.txt", errors="ignore").read()[-3000:]) if (local / "Nullovation City" / "last-t3-watch.txt").exists() else None
finally:
    httpd.shutdown()
print('no console errors')
