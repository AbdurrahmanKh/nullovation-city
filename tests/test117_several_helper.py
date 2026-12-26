"""Pass 117: several attacks at once, as the T3 helper and its watcher run them (1.0.25, his task "Run several attacks at
once, each on its own building"; Several Attacks at Once, Round 1). Two attacks in two folders each have their own merge
conversation, line, full tests and push, so one that is stuck holds back only itself; two in one folder never run, by
whatever name the folder is written; the next group follows its own attack whatever the others do. The helper that starts
an attack and the watcher that moves the rest along are two programs: started slowly, neither writes over what the other
did meanwhile. An attack's threads are read however far down T3's list they are. Against a fake t3 command that makes real
git worktrees, a fake T3 server and two real git repositories."""
import http.server, importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time
from testkit import ROOT

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(tempfile.mkdtemp(prefix='nc-several-'))
home, local, claude = work / 'home', work / 'local', work / 'Claude-Hooks'
t3home, trees = home / '.t3', work / 'worktrees'
REPO = {'garden': work / 'garden', 'recipes': work / 'recipes'}
for d in (home / '.claude', local, claude / 't3', t3home / 'bin', t3home / 'userdata', trees, *REPO.values()):
    d.mkdir(parents=True, exist_ok=True)
(t3home / 'userdata' / 'environment-id').write_text('env-1234\n', encoding='utf-8')
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1',
           GIT_AUTHOR_NAME='Test Person', GIT_AUTHOR_EMAIL='test@example.com', GIT_COMMITTER_NAME='Test Person', GIT_COMMITTER_EMAIL='test@example.com')
env.pop('T3CODE_HOME', None)
def git(folder, *args): return subprocess.run(['git', '-C', str(folder), *args], env=env, capture_output=True, text=True).stdout.strip()
for d in REPO.values():
    git(d, 'init', '-q', '-b', 'main'); (d / 'app.txt').write_text('one\n', encoding='utf-8'); git(d, 'add', '.'); git(d, 'commit', '-q', '-m', 'Start')

# ---------- the fake t3 command: slow on a thread or branch named in SLOW, said in AT while it is at it ----------
LOG, SLOW, AT, FAKE_T3, WRAP = work / 't3-calls.json', work / 'slow.txt', work / 'at.txt', work / 'fake_t3.py', work / 'wrap.py'
FAKE_T3.write_text(r'''import json, os, subprocess, sys, time
log, trees, slow, at = sys.argv[1:5]; args = sys.argv[5:]
calls = json.load(open(log)) if os.path.exists(log) else []
msg = sys.stdin.read() if '-' in args else ''
calls.append({'args': args, 'message': msg}); json.dump(calls, open(log, 'w'))
if args[:3] == ['auth', 'session', 'issue']:
    print(json.dumps({'sessionId': 'sess-1', 'token': 'rd-1', 'expiresAt': '2099-01-01T00:00:00.000Z'})); sys.exit(0)
if args[:2] == ['auth', 'session']: print('[]'); sys.exit(0)
word = open(slow).read().strip() if os.path.exists(slow) else ''
if word and any(word in a for a in args):
    open(at, 'w').write(word); t0 = time.time()
    while os.path.exists(slow) and time.time() - t0 < 60: time.sleep(0.05)
if args[:2] == ['thread', 'start']:
    n = len([c for c in calls if c['args'][:2] == ['thread', 'start']])
    if '--worktree' in args:
        base, branch = args[args.index('--worktree') + 1], args[args.index('--branch') + 1]
        r = subprocess.run(['git', '-C', args[2], 'worktree', 'add', '-q', '-b', branch, os.path.join(trees, branch.replace('/', '-')), base], capture_output=True, text=True)
        if r.returncode: sys.stderr.write(r.stderr); sys.exit(1)
        print(json.dumps({'threadId': 'mcp:th-%d' % n, 'projectId': 'p-g', 'runId': 'r'})); sys.exit(0)
    print(json.dumps({'threadId': 'mcp:merge-%d' % n, 'projectId': 'p-g', 'runId': 'r'})); sys.exit(0)
if args[:2] == ['thread', 'send']:
    print(json.dumps({'ok': True})); sys.exit(0)
sys.exit(2)
''', encoding='utf-8')
WRAP.write_text(f'import runpy, sys\nsys.argv = [{str(FAKE_T3)!r}, {str(LOG)!r}, {str(trees)!r}, {str(SLOW)!r}, {str(AT)!r}] + sys.argv[1:]\nrunpy.run_path({str(FAKE_T3)!r}, run_name="__main__")\n', encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{WRAP}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
calls = lambda: json.loads(LOG.read_text()) if LOG.exists() else []
starts = lambda: [c for c in calls() if c['args'][:2] == ['thread', 'start']]
to = lambda tid: [c['message'] for c in calls() if c['args'][:3] == ['thread', 'send', tid]]

# ---------- the fake T3 server: its list a hundred at a time, newest first, FILL other threads ahead of the attacks' ----------
stamp = lambda ago=0: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(time.time() - ago))
status, asks, FILL = {}, {}, [0]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0))); m, rid = body.get('method'), body.get('id')
        out = {'items': []}
        if m == 'tools/call':
            name, args = body['params']['name'], body['params'].get('arguments', {})
            row = lambda k, v, ago: {'threadId': k, 'title': k, 'status': v, 'providerInstanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'projectId': 'p-g', 'updatedAt': stamp(ago), 'createdAt': stamp(ago),
                                     'itemCount': 0, 'pendingBackgroundTasks': [], 'latestRunId': 'run-1'}
            if name == 't3_project_list': out = {'projects': [{'id': 'p-g', 'workspaceRoot': str(REPO['garden'])}]}
            elif name == 't3_thread_list':
                rows = [row('mcp:other-%d' % i, 'completed', i) for i in range(FILL[0])] + [row(k, v, 3600 * 48 if FILL[0] else 0) for k, v in status.items()]
                at, n = args.get('cursor', 0), args.get('limit', 100)
                out = {'threads': rows[at:at + n], 'total': len(rows), **({'nextCursor': at + n} if at + n < len(rows) else {})}
            elif name == 't3_pending_request': out = {'requestIds': ['q1'] if args['threadId'] in asks else []} if args['action'] == 'list' else {'questions': [{'id': 'a', 'question': asks[args['threadId']], 'options': []}]}
            elif name == 't3_thread_read': out = {'thread': {'threadId': args['threadId'], 'pendingRequestCount': 1 if args['threadId'] in asks else 0}, 'items': []}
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
ms, seq = lambda: int(time.time() * 1000), iter(range(1000))
def write(name, kind, d):
    ident = 'ask%05d' % next(seq)
    (claude / 't3' / (name + '-' + ident + '.json')).write_text(json.dumps({'app': 'nullovation-city', 'kind': kind, 'version': 1, 'id': ident, 'at': ms(), **d}), encoding='utf-8')
    return ident
def ask(aid, where, tasks, **kw):
    ident = write('attack', 't3-attack', {'attack': aid, 'project': {'garden': 'Garden planner', 'recipes': 'Recipe box'}.get(where, 'Another'), 'folder': str(REPO.get(where, where)), 'tasks': tasks, **kw})
    helper('open', 'nullovation-t3:attack/' + ident)
    return json.loads((claude / 't3' / (ident + '.done.json')).read_text(encoding='utf-8'))
def attack(aid, where, tasks, **kw):
    th = {t['key']: t['thread'] for t in ask(aid, where, tasks, **kw)['tasks']}
    status.update({x: 'running' for x in th.values()}); look()
    return th
def result(aid, name, d): (claude / 't3' / ('attack-' + aid) / name).write_text(json.dumps(d), encoding='utf-8')
W = lambda: json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))
views = lambda: {a['id']: a for a in W()['attacks']}
view = lambda aid: views()[aid]
st = lambda aid: {t['key']: t['state'] for t in view(aid)['tasks']}
state = lambda: json.loads((local / 'Nullovation City' / 't3-attacks.json').read_text(encoding='utf-8'))['attacks']
T = lambda key, title: {'key': key, 'title': title, 'kind': 'build', 'branch': 'attack/20261226-' + key, 'thread': '', 'message': '# Task: ' + title}
copy = lambda key: trees / ('attack-20261226-' + key)
def commit(path, msg): git(path, 'add', '-A'); git(path, 'commit', '-q', '-m', msg); return git(path, 'rev-parse', 'HEAD')
def finished(aid, key, th):                               # Claude did the task and says so, its turn over
    (copy(key) / (key + '.txt')).write_text(key, encoding='utf-8'); commit(copy(key), key); result(aid, 'task-' + key + '.json', {'result': 'done'}); status[th[key]] = 'idle'
def merged(aid, where, key, version):                     # Claude merged it in the building's folder and says so
    r = REPO[where]; git(r, 'merge', '--squash', '-q', 'attack/20261226-' + key); (r / 'VERSION').write_text(version + '\n', encoding='utf-8')
    result(aid, 'merge-' + key + '.json', {'result': 'merged', 'commit': commit(r, key + ' (' + version + ')'), 'version': version}); status[view(aid)['merge']['thread']] = 'idle'
def slowly(word, run):                                    # run goes on in the background, held where t3 is asked about word
    AT.unlink(missing_ok=True); SLOW.write_text(word, encoding='utf-8')
    t = threading.Thread(target=run); t.start(); t0 = time.time()
    while not AT.exists() and time.time() - t0 < 20: time.sleep(0.05)
    assert AT.exists(), 't3 was never asked about ' + word
    def go(): SLOW.unlink(missing_ok=True); t.join(120)
    return go

try:
    # ---------- two at once, each merging on its own ----------
    ga = attack('ga', 'garden', [T('beds', 'Draw the beds'), T('water', 'Tune the watering')])
    rb = attack('rb', 'recipes', [T('soup', 'Add a soup'), T('list', 'A shopping list')])
    ok('two attacks run at once, each on its own building', set(views()) == {'ga', 'rb'} and all(a['state'] == 'running' and set(st(k).values()) == {'working'} for k, a in views().items()), views())
    ok('the watcher says it runs several', W()['several'] == 1)
    for name, folder in (('as it is', 'garden'), ('with a slash after it', str(REPO['garden']) + os.sep), ('in capitals', str(REPO['garden']).upper() if sys.platform == 'win32' else str(REPO['garden']))):
        a = ask('gx', folder, [T('x', 'X')])
        ok('a second in the same folder, written ' + name + ', does not start, naming the one there', a['ok'] is False and a['error'] == 'An attack works in this folder already, the one on Garden planner.' and 'gx' not in state(), a)
    finished('ga', 'beds', ga); finished('rb', 'soup', rb); look()
    mg, mr = view('ga')['merge']['thread'], view('rb')['merge']['thread']; status.update({mg: 'running', mr: 'running'}); look()
    ok('one merges in each at the same time, in a merge conversation of its own', st('ga')['beds'] == 'merging' and st('rb')['soup'] == 'merging' and mg != mr
       and {c['args'][2] for c in starts() if '--worktree' not in c['args']} == {str(REPO['garden']), str(REPO['recipes'])}, (st('ga'), st('rb'), mg, mr))
    result('ga', 'merge-beds.json', {'result': 'stuck', 'why': 'The folder has a change that is not mine.'}); status[mg] = 'idle'
    runs = state(); runs['ga']['merge']['sent'] -= 60000; (local / 'Nullovation City' / 't3-attacks.json').write_text(json.dumps({'attacks': runs}), encoding='utf-8')
    merged('rb', 'recipes', 'soup', '1.0.1'); look()
    ok('one stuck holds back only itself', view('ga')['merge']['state'] == 'stuck' and st('rb')['soup'] == 'merged', (view('ga')['merge'], st('rb')))
    finished('rb', 'list', rb); look(); git(copy('list'), 'merge', '-q', '--no-edit', 'main'); result('rb', 'try-list.json', {'result': 'fits'}); look(); status[mr] = 'running'; look()
    merged('rb', 'recipes', 'list', '1.0.2'); look()
    ok('the other goes on to its own full tests', view('rb')['state'] == 'finishing' and 'Finish the attack' in to(mr)[-1] and 'Recipe box' in to(mr)[-1] and not to(mg), (view('rb')['state'], to(mr)[-1:]))
    result('rb', 'finish.json', {'result': 'committed'}); status[mr] = 'idle'; look()
    ok('and is over, the stuck one still waiting on you', view('rb')['state'] == 'finished' and view('ga')['state'] == 'running' and view('ga')['merge']['state'] == 'stuck')

    # ---------- the helper starts one while the watcher moves another along ----------
    go = slowly('attack/20261226-cake', lambda: ask('rc', 'recipes', [T('cake', 'Add a cake')]))
    write('go', 't3-attack-go', {'attack': 'ga', 'key': 'beds'}); look()
    ok('(the watcher sends the stuck merge again while another attack is starting)', view('ga')['merge']['state'] == 'merging' and 'rc' not in state(), (view('ga')['merge'], list(state())))
    was = state()['ga']['merge']; go(); now = state()
    ok('the attack that started is kept, and what the watcher did meanwhile stands', 'rc' in now and now['ga']['merge'] == was and was['state'] == 'merging', (list(now), now['ga']['merge'], was))
    status[mg] = 'running'; status[now['rc']['tasks']['cake']['thread']] = 'running'; look()
    ok('and both go on', st('rc') == {'cake': 'working'} and st('ga')['beds'] == 'merging', (st('rc'), st('ga')))
    # the other way round: the watcher is at a merge while the helper starts one
    write('let', 't3-attack-let', {'attack': 'rc', 'do': 'let', 'key': 'cake'}); status[state()['rc']['tasks']['cake']['thread']] = 'idle'; look(2)
    merged('ga', 'garden', 'beds', '2.0.1'); look(); finished('ga', 'water', ga); look()
    git(copy('water'), 'merge', '-q', '--no-edit', 'main'); result('ga', 'try-water.json', {'result': 'fits'})
    go = slowly(mg, look)
    a = ask('rd', 'recipes', [T('tart', 'Add a tart')]); go()
    ok('an attack started while the watcher was at a merge is not lost, nor the merge', a['ok'] and 'rd' in state() and state()['ga']['merge'].get('current') == 'water' and state()['ga']['tasks']['water']['state'] == 'merging', (a, list(state()), state()['ga']['merge']))
    # tasks added to an attack as its last merge goes in: it waits for them
    status[a['tasks'][0]['thread']] = 'running'; status[mg] = 'running'; look()
    go = slowly('attack/20261226-paths', lambda: ask('ga', 'garden', [T('paths', 'Draw the paths')]))
    merged('ga', 'garden', 'water', '2.0.2'); look()
    ok('(the attack goes on to its full tests while a task is being added)', view('ga')['state'] == 'finishing')
    go(); pt = state()['ga']['tasks'].get('paths', {}).get('thread'); status[pt] = 'running'; look()
    ok('the task added opens it again: it is finished once that one is in too', view('ga')['state'] == 'running' and st('ga') == {'beds': 'merged', 'water': 'merged', 'paths': 'working'}, view('ga'))

    # ---------- the next group follows its own attack ----------
    write('let', 't3-attack-let', {'attack': 'rd', 'do': 'let', 'key': 'tart'}); status[a['tasks'][0]['thread']] = 'idle'; look(2)
    re = attack('re', 'recipes', [T('bread', 'Add a bread')], then=[{'attack': 'rf', 'tasks': [T('rolls', 'Add rolls')]}])
    finished('re', 'bread', re); look(); status[view('re')['merge']['thread']] = 'running'; merged('re', 'recipes', 'bread', '1.0.3'); look()
    result('re', 'finish.json', {'result': 'committed'}); status[view('re')['merge']['thread']] = 'idle'; look()
    ok('the next group starts by itself after its own attack, another still running elsewhere', view('re')['state'] == 'finished' and view('rf')['state'] == 'running' and view('ga')['state'] == 'running', {k: v['state'] for k, v in views().items()})

    # ---------- an attack's conversations, however far down T3's list ----------
    FILL[0] = 230; status[pt] = 'waiting'; asks[pt] = 'Straight paths or curved ones?'; look()
    row = next((t for t in W()['threads'] if t['id'] == pt), None)
    ok('one that has waited for two days, 230 others busier since, is still read, with what it asks', st('ga')['paths'] == 'waiting' and row and row['asks'][0]['questions'][0]['question'] == asks[pt], (st('ga'), row))
    ok('beside the forty others the city shows, the newest first', sum(t['id'].startswith('mcp:other') for t in W()['threads']) == 40 and W()['threads'][0]['id'] == 'mcp:other-0', len(W()['threads']))
    spec = importlib.util.spec_from_file_location('t3links', SETUP); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    class Fake:
        n = 0
        def tool(self, name, args):
            self.n += 1; at = args.get('cursor', 0)
            return {'threads': [{'threadId': 'mcp:o%d' % (at + i), 'providerInstanceId': 'claudeAgent'} for i in range(100)], 'nextCursor': at + 100}
    w = mod.Watcher(claude, once=True); w.mcp = Fake()
    w.listed({'mcp:o350'}); a = w.mcp.n; w.listed({'mcp:gone'}); b = w.mcp.n - a; w.listed({'mcp:gone'}); c = w.mcp.n - a - b; w.listed({'mcp:gone', 'mcp:o150'}); d = w.mcp.n - a - b - c; w.listed(set())
    ok('it reads on only as far as it must, and one T3 no longer has is not looked for at every look', (a, b, c, d, w.mcp.n - a - b - c - d) == (4, 5, 1, 2, 1), (a, b, c, d))
finally:
    SLOW.unlink(missing_ok=True)
    httpd.shutdown()
    for d in REPO.values(): subprocess.run(['git', '-C', str(d), 'worktree', 'prune'], capture_output=True)
    shutil.rmtree(work, ignore_errors=True)
print('no console errors (this pass has no browser)')
