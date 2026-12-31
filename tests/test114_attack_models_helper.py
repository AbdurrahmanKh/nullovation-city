"""Pass 114: an attack's tasks each on a model of its own, and the next wave started by itself, as the T3 helper and its
watcher do them (1.0.23, his task "Analyze an attack's tasks before it starts, and suggest what goes together"). A task's
model and effort go with its thread as it starts; one that goes on in its own conversation has that changed first (t3
thread configure), and keeps what it has when T3 will not; the merges have their own. In a running attack the city asks
with t3/tune-<id>.json. With Auto start waves on, the click that starts an attack carries the waves after it: the watcher
starts the next once the one before is merged whole and over, one task a look, and leaves them to him, saying why, when a
task was let go of, one did not start, the attack was stopped or the folder is not ready. The city can change the waves
to come until they start (Attack Waves, Round 1, A3): it sends them again, by a link as the click was. Each task of a wave
that starts by itself is told to read how it stands by then, and one ticked off since is not started (Attack UX:
Methodical, Round 1, 11). Against a fake t3 command that makes real git worktrees, a fake T3 server and a real git
repository."""
import http.server, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time
from testkit import Helper, ROOT, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-models-'))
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
if args[0] == 'thread' and os.path.exists(refuse + '.down'): sys.stderr.write('No running T3 Code server was found.\n'); sys.exit(1)
if args[:2] == ['thread', 'configure']:
    if 'claude-gone-1' in args: sys.stderr.write('Unknown model: claude-gone-1\n'); sys.exit(1)
    print(json.dumps({'ok': True})); sys.exit(0)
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
calls = lambda: json.loads(LOG.read_text()) if LOG.exists() else []
starts = lambda: [c for c in calls() if c['args'][:2] == ['thread', 'start']]
confs = lambda: [c['args'][2:] for c in calls() if c['args'][:2] == ['thread', 'configure']]
runs_on = lambda c: tuple(c['args'][c['args'].index(k) + 1] if k in c['args'] else '' for k in ('--model', '--option'))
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
def ask(aid, tasks, **kw):
    ident = write('attack', 't3-attack', {'attack': aid, 'project': 'Garden planner', 'folder': str(repo), 'tasks': tasks, **kw})
    helper('open', 'nullovation-t3:attack/' + ident)
    return json.loads((claude / 't3' / (ident + '.done.json')).read_text(encoding='utf-8'))
def attack(aid, tasks, **kw): return {t['key']: t['thread'] for t in ask(aid, tasks, **kw)['tasks']}
def tune(aid, **kw): write('tune', 't3-attack-tune', {'attack': aid, **kw}); look()
def go(aid, key): write('go', 't3-attack-go', {'attack': aid, 'key': key})
rfile = lambda aid, name: claude / 't3' / ('attack-' + aid) / name
def result(aid, name, d): rfile(aid, name).write_text(json.dumps(d), encoding='utf-8')
view = lambda aid: next(a for a in json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))['attacks'] if a['id'] == aid)
tv = lambda aid, key: next(t for t in view(aid)['tasks'] if t['key'] == key)
T = lambda key, title: {'key': key, 'title': title, 'kind': 'build', 'branch': 'attack/20261226-' + key, 'thread': '', 'message': '# Task: ' + title + '\nProject: Garden planner'}
ON = lambda model, effort='': {'provider': 'claudeAgent', 'model': model, **({'effort': effort} if effort else {})}
views = lambda: {a['id']: a for a in json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))['attacks']}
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
    ok('--help says each task runs on a model of its own, and when the next wave starts', b'each task of an attack runs on a model and effort of its own' in helper('--help').stdout.replace(b'\r', b'') and b'An attack goes in waves' in helper('--help').stdout)

    # ---------- a model for each task, and for the merges ----------
    OLD = {**T('icons', 'Add plant icons'), 'thread': 'mcp:old-1', **ON('claude-opus-5-6', 'max')}
    KEEP = {**T('water', 'Tune the watering'), 'thread': 'mcp:old-2'}
    GONE = {**T('gate', 'Paint the gate'), 'thread': 'mcp:old-3', **ON('claude-gone-1', 'low')}
    a = ask('at1', [{**T('beds', 'Draw the beds on a grid'), **ON('claude-haiku-5-5', 'low')}, T('size', 'Drag a bed to any size'), OLD, KEEP, GONE, {**T('deep', 'Dig deep'), **ON('claude-opus-5-6', 'low'), 'ultracode': True}],
            **ON('claude-sonnet-5-6', 'high'), merge=ON('claude-fable-5-2', 'xhigh'))
    th = {t['key']: t['thread'] for t in a['tasks']}
    ok('a task with a model of its own starts on it, the rest on the attack\'s', [runs_on(c) for c in starts()] == [('claude-haiku-5-5', 'effort=low'), ('claude-sonnet-5-6', 'effort=high'), ('claude-opus-5-6', 'effort=low')], [runs_on(c) for c in starts()])
    ok('a task picked with Ultracode starts with T3\'s switch on, and no other does', 'ultracode=true' in starts()[2]['args'] and starts()[2]['message'].startswith('# Task: Dig deep')
       and not any('ultracode=true' in c['args'] for c in starts()[:2]), starts()[2]['args'])
    ok('a task that has a conversation goes on in it, on the model picked for it, changed there first', confs()[0] == ['mcp:old-1', '--provider', 'claudeAgent', '--model', 'claude-opus-5-6', '--option', 'effort=max', '--json']
       and [c['args'][:3] for c in calls() if c['args'][2:3] == ['mcp:old-1']] == [['thread', 'configure', 'mcp:old-1'], ['thread', 'send', 'mcp:old-1']], confs())
    ok('one with none picked keeps the model it has', not any(c[0] == 'mcp:old-2' for c in confs()) and len(to('mcp:old-2')) == 1)
    got = next(t for t in a['tasks'] if t['key'] == 'gate')
    ok('one T3 will not change goes on with what it has, and says why', got['ok'] and 'Unknown model' in got.get('agentError', '') and len(to('mcp:old-3')) == 1, got)
    status.update({v: 'running' for v in th.values()}); look()
    on = {t['key']: t.get('on') for t in view('at1')['tasks']}
    ok('the city is told what each runs on', on == {'beds': {'model': 'claude-haiku-5-5', 'effort': 'low'}, 'size': {'model': 'claude-sonnet-5-6', 'effort': 'high'}, 'icons': {'model': 'claude-opus-5-6', 'effort': 'max'}, 'water': None, 'gate': None, 'deep': {'model': 'claude-opus-5-6', 'effort': 'low', 'ultracode': True}}, on)
    ok('and the attack and its merges, and that this watcher can change them', view('at1')['on'] == {'model': 'claude-sonnet-5-6', 'effort': 'high'} and view('at1')['merge']['on'] == {'model': 'claude-fable-5-2', 'effort': 'xhigh'} and json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))['tuning'] == 1 and json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))['ultracode'] == 1)

    # ---------- changed while it runs ----------
    n = len(sends())
    tune('at1', do='agent', key='water', **ON('claude-opus-5-6', 'high'))
    ok('a model picked on a running row is changed in its conversation, with nothing said there', confs()[-1][:5] == ['mcp:old-2', '--provider', 'claudeAgent', '--model', 'claude-opus-5-6'] and len(sends()) == n and tv('at1', 'water')['on'] == {'model': 'claude-opus-5-6', 'effort': 'high'}, tv('at1', 'water'))
    tune('at1', do='agent', key='water', **ON('claude-gone-1'))
    ok('one T3 refuses is said, and the row keeps what it had', 'Unknown model' in tv('at1', 'water')['agentWhy'] and tv('at1', 'water')['on']['model'] == 'claude-opus-5-6' and abs(tv('at1', 'water')['agentAt'] - ms()) < 60000, tv('at1', 'water'))
    n = len(confs())
    tune('at1', do='agent', key='merge', **ON('claude-opus-5-6', 'max'))
    ok('the merges\', before the first, are only kept: there is no conversation yet', view('at1')['merge']['on'] == {'model': 'claude-opus-5-6', 'effort': 'max'} and len(confs()) == n)
    edit(copy('beds'), 'one', 'one, a grid'); commit(copy('beds'), 'Beds'); done('at1', 'beds', th)
    ok('and the merge conversation starts on them', runs_on(starts()[-1]) == ('claude-opus-5-6', 'effort=max') and '--worktree' not in starts()[-1]['args'], starts()[-1]['args'])
    mt = view('at1')['merge']['thread']; status[mt] = 'running'
    tune('at1', do='agent', key='merge', **ON('claude-fable-5-2', 'high'))
    ok('once it is there, it is changed in it', confs()[-1][:5] == [mt, '--provider', 'claudeAgent', '--model', 'claude-fable-5-2'] and view('at1')['merge']['on'] == {'model': 'claude-fable-5-2', 'effort': 'high'}, confs()[-1])
    n = len(confs())
    write('tune', 't3-attack-tune', {'attack': 'at1', 'do': 'agent', 'key': 'water'}); write('tune', 't3-attack-tune', {'attack': 'at1', 'do': 'agent', 'key': 'water', 'provider': 'claudeAgent', 'model': 'no good; rm'})
    write('tune', 'other', {'attack': 'at1', 'do': 'agent', 'key': 'water', **ON('claude-opus-5-6')}); tune('at1', do='agent', key='nobody', **ON('claude-opus-5-6'))
    ok('an ask with no model, a model T3 would not know, another kind or for no task does nothing', len(confs()) == n and not list((claude / 't3').glob('tune-*.json')), confs()[n:])
    for bad in ({'tasks': [{**T('x', 'X'), 'provider': 'claudeAgent'}]}, {'tasks': [T('x', 'X')], 'merge': {'provider': 'claudeAgent', 'model': 'a b'}}, {'tasks': [T('x', 'X')], 'then': [{'attack': 'atx', 'tasks': [T('y', 'Y')]}]}, {'tasks': [T('x', 'X')], 'then': [{'attack': 'aty', 'tasks': [T('x', 'X')]}]}):
        r = ask('atx', bad.pop('tasks'), **bad)
        ok('and an attack that names one wrong, or a wave twice or a branch twice, is refused: ' + r.get('error', '')[:60], r['ok'] is False, r)
    write('let', 't3-attack-let', {'attack': 'at1', 'do': 'stop'}); [status.__setitem__(k, 'idle') for k in status]; git(repo, 'reset', '-q', '--hard'); look(4)
    ok('(that attack is stopped)', view('at1')['state'] == 'finished', view('at1')['state'])

    # ---------- the next wave, by itself ----------
    def whole(aid, key, th, version):                         # one task built, merged, and its attack over
        (copy(key) / (key + '.txt')).write_text(key, encoding='utf-8'); commit(copy(key), key); done(aid, key, th)
        status[view(aid)['merge']['thread']] = 'running'; merged(aid, key, version)
        result(aid, 'finish.json', {'result': 'committed'}); status[view(aid)['merge']['thread']] = 'idle'; look()
    status.clear()
    G2, G3 = {'attack': 'b2', 'tasks': [{**T('b1x', 'Second one'), **ON('claude-opus-5-6', 'low')}, T('b2x', 'Second two')]}, {'attack': 'b3', 'tasks': [T('b3x', 'Third')]}
    th = attack('b1', [T('b0x', 'First')], **ON('claude-sonnet-5-6', 'high'), merge=ON('claude-fable-5-2', 'max'), then=[G2, G3]); status[th['b0x']] = 'running'; look()
    ok('the click carries the waves after it, and only the first starts', view('b1')['then'] == ['b2', 'b3'] and set(views()) == {'at1', 'b1'} and len([c for c in starts() if 'Second' in c['message']]) == 0, view('b1'))
    whole('b1', 'b0x', th, '2.0.1')
    v = views()
    ok('merged whole and over, the next begins, the rest after it', v['b1']['state'] == 'finished' and 'then' not in v['b1'] and v['b2']['state'] == 'running' and v['b2']['then'] == ['b3'] and [t['state'] for t in v['b2']['tasks']] == ['starting', 'starting'], v.get('b2'))
    ok('from where the one before left the folder, on the same agents', v['b2']['base'] == 'main' and v['b2']['on'] == {'model': 'claude-sonnet-5-6', 'effort': 'high'} and v['b2']['merge']['on'] == {'model': 'claude-fable-5-2', 'effort': 'max'})
    look()
    ok('its tasks start one a look, so a look never waits for all of them', [t['state'] for t in view('b2')['tasks']] == ['working', 'starting'] and runs_on(starts()[-1]) == ('claude-opus-5-6', 'effort=low') and (copy('b1x') / 'b0x.txt').exists(), view('b2')['tasks'])
    (REFUSE.parent / 'refuse.txt.down').write_text('', encoding='utf-8'); look()
    ok('T3 closing in between, the next waits for it', tv('b2', 'b2x')['state'] == 'starting', tv('b2', 'b2x'))
    (REFUSE.parent / 'refuse.txt.down').unlink(); look()
    ok('and starts once it is back', tv('b2', 'b2x')['state'] == 'working' and tv('b2', 'b2x')['thread'], tv('b2', 'b2x'))
    th = {t['key']: t['thread'] for t in view('b2')['tasks']}; status.update({x: 'running' for x in th.values()}); look()
    (copy('b1x') / 'b1x.txt').write_text('x', encoding='utf-8'); commit(copy('b1x'), 'x'); done('b2', 'b1x', th); status[view('b2')['merge']['thread']] = 'running'
    write('let', 't3-attack-let', {'attack': 'b2', 'do': 'let', 'key': 'b2x'}); status[th['b2x']] = 'idle'; look(2)
    merged('b2', 'b1x', '2.0.2'); result('b2', 'finish.json', {'result': 'committed'}); status[view('b2')['merge']['thread']] = 'idle'; look(2)
    ok('a task let go of, which nothing in the next wave waits for, holds nothing: the next starts by itself (his task "Auto start waves should not stop because I let go of a task")',
       view('b2')['state'] == 'finished' and 'held' not in view('b2') and view('b3')['state'] == 'running', view('b2'))
    write('let', 't3-attack-let', {'attack': 'b3', 'do': 'stop'}); look(3)

    # ---------- a task let go of, and what waits for it ----------
    W = lambda key, title, after=(): {**T(key, title), 'id': 'id-' + key, **({'after': ['id-' + a for a in after]} if after else {})}
    def let_go_wave(aid, nxt, first=None, third=None):       # a wave of two: one merged, one let go of
        a, b, s = aid + 'a', aid + 'b', aid + 's'
        then = [{'attack': nxt, 'tasks': first or [W(s + 'n', 'Snow paths', [b])]}, *([{'attack': nxt + '3', 'tasks': third}] if third else [])]
        t = attack(aid, [W(a, 'Kept ' + aid), W(b, 'The snow ' + aid)], then=then); status.update({x: 'running' for x in t.values()}); look()
        (copy(a) / (a + '.txt')).write_text(a, encoding='utf-8'); commit(copy(a), a); done(aid, a, t); status[view(aid)['merge']['thread']] = 'running'
        write('let', 't3-attack-let', {'attack': aid, 'do': 'let', 'key': b}); status[t[b]] = 'idle'; look(2)
        return a
    def end_wave(aid, a, version):
        merged(aid, a, version); result(aid, 'finish.json', {'result': 'committed'}); status[view(aid)['merge']['thread']] = 'idle'; look(2)
    a = let_go_wave('w1', 'x1'); end_wave('w1', a, '2.0.20')
    ok('something in the next wave waits for the task let go of: it does not start, and says which waits for which',
       'x1' not in views() and view('w1')['state'] == 'finished' and 'Snow paths' in view('w1').get('held', '') and 'The snow w1' in view('w1').get('held', ''), view('w1'))
    a = let_go_wave('w2', 'x2', first=[W('other', 'Something else')], third=[W('later', 'Waits later', ['w2b'])]); end_wave('w2', a, '2.0.21')
    ok('one two waves on that waits for it holds nothing yet', view('x2')['state'] == 'running' and 'held' not in view('w2'), view('w2'))
    look(); th = {t['key']: t['thread'] for t in view('x2')['tasks']}; status.update({x: 'running' for x in th.values()}); look()
    whole('x2', 'other', th, '2.0.22'); look(2)
    ok('and does when its own wave is next: the attack still knows what was let go of', 'x23' not in views() and 'Waits later' in view('x2').get('held', ''), view('x2'))
    a = let_go_wave('w3', 'x3', first=[{**W('w3z', 'The snow again'), 'id': 'id-w3b'}, W('paths3', 'Snow paths', ['w3b'])]); end_wave('w3', a, '2.0.23')
    ok('put back into the next wave it is no longer let go of', view('x3')['state'] == 'running' and 'held' not in view('w3'), view('w3'))
    write('let', 't3-attack-let', {'attack': 'x3', 'do': 'stop'}); look(3)
    (claude / 'city').mkdir(exist_ok=True)
    (claude / 'city' / 'summary.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'city-summary', 'projects': [{'name': 'Garden planner', 'milestones': [{'name': 'x', 'open': [], 'done': ['The snow w4']}]}]}), encoding='utf-8')
    a = let_go_wave('w4', 'x4'); end_wave('w4', a, '2.0.24')
    ok('one ticked off since is built, so nothing waits for it', 'held' not in view('w4') and view('x4')['state'] == 'running', view('w4'))
    write('let', 't3-attack-let', {'attack': 'x4', 'do': 'stop'}); look(3)
    (claude / 'city' / 'summary.json').unlink()

    # ---------- when it does not ----------
    n = 0
    def two(aid, nxt, **kw):
        global n
        n += 1
        k = f'c{n}x'; t = attack(aid, [T(k, 'C ' + str(n))], then=[{'attack': nxt, 'tasks': [T(f'd{n}x', 'D')]}], **kw); status[t[k]] = 'running'; look()
        return k, t
    k, t = two('c1', 'd1'); tune('c1', do='alone'); ok('Auto start waves off: they are let be', 'then' not in view('c1'), view('c1'))
    whole('c1', k, t, '2.0.3'); ok('and the next does not start, with nothing to say of it', view('c1')['state'] == 'finished' and 'd1' not in views() and 'held' not in view('c1'), list(views()))
    k, t = two('c2', 'd2'); write('let', 't3-attack-let', {'attack': 'c2', 'do': 'stop'}); status[t[k]] = 'idle'; look(3)
    ok('nor after a stop', view('c2')['state'] == 'finished' and 'd2' not in views(), list(views()))
    k, t = two('c3', 'd3'); (copy(k) / 'z.txt').write_text('z', encoding='utf-8'); commit(copy(k), 'z'); done('c3', k, t); status[view('c3')['merge']['thread']] = 'running'; merged('c3', k, '2.0.4')
    (repo / 'app.txt').write_text('mine\n', encoding='utf-8'); result('c3', 'finish.json', {'result': 'committed'}); status[view('c3')['merge']['thread']] = 'idle'; look()
    ok('but a folder with changes of yours in it holds nothing: the next starts, and they stay as they are', view('c3')['state'] == 'finished' and 'held' not in view('c3') and view('d3')['state'] == 'running' and (repo / 'app.txt').read_text(encoding='utf-8') == 'mine\n', view('c3'))
    write('let', 't3-attack-let', {'attack': 'd3', 'do': 'stop'}); look(3); ok('(that one is stopped)', view('d3')['state'] == 'finished', view('d3')['state'])
    git(repo, 'checkout', '-q', '--', 'app.txt')
    k, t = two('c4', 'd4'); whole('c4', k, t, '2.0.5'); ok('(one that starts by itself)', view('d4')['state'] == 'running')
    write('let', 't3-attack-let', {'attack': 'd4', 'do': 'let', 'key': 'd4x'}); look(2)
    ok('one not started yet can be let go of: it never starts', view('d4')['state'] == 'finished' and not any('attack/20261226-d4x' in c['args'] for c in starts()), view('d4'))
    k, t = two('c5', 'd5', merge=ON('claude-sonnet-5-6', 'high')); (copy(k) / 'r.txt').write_text('r', encoding='utf-8'); commit(copy(k), 'r'); done('c5', k, t); status[view('c5')['merge']['thread']] = 'running'
    tune('c5', do='review', on=True); tune('c5', do='agent', key='review', **ON('claude-opus-5-6', 'low')); merged('c5', k, '2.0.6'); result('c5', 'finish.json', {'result': 'committed'}); status[view('c5')['merge']['thread']] = 'idle'; look()
    ok('Extra review goes on with the waves that follow, on the model picked for it', view('d5').get('review') is True and view('d5')['reviewer'] == {'model': 'claude-opus-5-6', 'effort': 'low'}, view('d5'))

    # ---------- the waves to come, changed while one runs ----------
    say = lambda: json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))
    write('let', 't3-attack-let', {'attack': 'd5', 'do': 'stop'}); look(3); ok('(that one is stopped)', view('d5')['state'] == 'finished', view('d5')['state'])
    th = attack('e1', [T('e1x', 'E one')], then=[{'attack': 'e2', 'tasks': [T('e2x', 'E two')]}, {'attack': 'e3', 'tasks': [T('e3x', 'E three')]}]); status[th['e1x']] = 'running'; look()
    n = len(starts())
    r = ask('e1', [], do='waves', then=[{'attack': 'e2', 'tasks': [T('e3x', 'E three, first'), T('e4x', 'A task added since')]}, {'attack': 'e3', 'tasks': [T('e2x', 'E two')]}])
    ok('the waves to come sent again take the place of those it had, and nothing starts', (r['ok'], r['attack'], r['then']) == (True, 'e1', ['e2', 'e3']) and len(starts()) == n, r)
    look(); ok('the watcher takes them, and says it can', view('e1')['then'] == ['e2', 'e3'] and view('e1')['state'] == 'running' and say()['waving'] == 1, view('e1'))
    whole('e1', 'e1x', th, '2.1.0'); look(2)
    ok('the next wave starts as it is now: a task moved into it, and one added since, on what the city says of them', [t['title'] for t in view('e2')['tasks']] == ['E three, first', 'A task added since'] and view('e2')['then'] == ['e3']
       and [c['message'].split('\n')[0] for c in starts()[-2:]] == ['# Task: E three, first', '# Task: A task added since'], view('e2')['tasks'])
    r = ask('e1', [], do='waves', then=[]); ok('a change for a wave that is over is refused, and says so', r['ok'] is False and bool(r['error']), r)
    r = ask('e2', [], do='waves', then=[{'attack': 'e3', 'tasks': []}]); ok('nor a wave with no task in it', bool(r['error']) and r['ok'] is False, r)
    r = ask('e2', [], do='waves', then=[]); look(); ok('all of them taken out, none follows', r['ok'] and r['then'] == [] and 'then' not in view('e2'), r)

    # ---------- a wave that starts by itself has its tasks as they are then (Attack UX: Methodical, Round 1, 11) ----------
    write('let', 't3-attack-let', {'attack': 'e2', 'do': 'stop'}); look(3); ok('(that one is stopped)', view('e2')['state'] == 'finished', view('e2')['state'])
    (claude / 'city').mkdir(exist_ok=True)
    city = lambda text: (claude / 'city' / 'summary.json').write_text(text, encoding='utf-8')
    city(json.dumps({'app': 'nullovation-city', 'kind': 'city-summary', 'projects': [{'name': 'Recipe box', 'milestones': [{'name': 'x', 'open': [], 'done': ['F changed since']}]}, {'name': 'Garden planner', 'milestones': [
        {'name': 'The plan', 'open': [{'task': 'F changed since', 'needsRound': True}], 'done': ['F ticked off', 'F changed since'], 'waiting': [{'task': 'F comes back', 'back': '2027-01-04'}]}]}]}))
    th = attack('f1', [T('f1x', 'F one')], then=[{'attack': 'f2', 'tasks': [T('f2a', 'F ticked off'), T('f2b', 'F changed since')]}, {'attack': 'f3', 'tasks': [T('f3x', 'F comes back')]}, {'attack': 'f4', 'tasks': [T('f4x', 'F by another name')]}])
    status[th['f1x']] = 'running'; look()
    ok('a task your click starts goes with its copy as it is, and nothing more of it', str(claude / 'city' / 'summary.json') not in starts()[-1]['message'] and starts()[-1]['message'].startswith('# Task: F one'))
    whole('f1', 'f1x', th, '2.2.0'); look(2)
    ok('the message says when on the 12 hour clock', re.search(r'\d\d \w+, (1[0-2]|[1-9]):[0-5]\d [AP]M', starts()[-1]['message']), starts()[-1]['message'][-1200:])
    ok('one ticked off since its wave was told is not started', [t['title'] for t in view('f2')['tasks']] == ['F changed since'] and not any('F ticked off' in c['message'] for c in starts()), view('f2')['tasks'])
    m = starts()[-1]['message']
    ok('the others are told when their copy was made, and to read first how they stand now', m.startswith('# Task: F changed since') and time.strftime('%d %b, ') in m and str(claude / 'city' / 'summary.json') in m and 'Garden planner' in m
      , m[-1200:])
    ok('one that needs its round by now is known to', tv('f2', 'f2b')['kind'] == 'think', tv('f2', 'f2b'))
    th = {t['key']: t['thread'] for t in view('f2')['tasks']}; status[th['f2b']] = 'running'; look(); whole('f2', 'f2b', th, '2.2.1'); look(2)
    ok('a wave with none left open is passed over, and one the summary does not know starts with its copy', 'f3' not in views() and [t['title'] for t in view('f4')['tasks']] == ['F by another name'] and starts()[-1]['message'].startswith('# Task: F by another name'), list(views()))
    write('let', 't3-attack-let', {'attack': 'f4', 'do': 'stop'}); look(3)
    city('not JSON')
    th = attack('g1', [T('g1x', 'G one')], then=[{'attack': 'g2', 'tasks': [T('g2x', 'G two')]}]); status[th['g1x']] = 'running'; look()
    (copy('g1x') / 'g.txt').write_text('g', encoding='utf-8'); commit(copy('g1x'), 'g'); done('g1', 'g1x', th); status[view('g1')['merge']['thread']] = 'running'; merged('g1', 'g1x', '2.2.2')
    git(repo, 'checkout', '-q', '-b', 'elsewhere'); result('g1', 'finish.json', {'result': 'committed'}); status[view('g1')['merge']['thread']] = 'idle'; look()
    ok('on another branch by then the wave waits for you, which it says', view('g1')['state'] == 'finished' and 'g2' not in views(), view('g1'))
    git(repo, 'checkout', '-q', 'main')
    th = attack('h1', [T('h1x', 'H one')], then=[{'attack': 'h2', 'tasks': [T('h2x', 'H two')]}]); status[th['h1x']] = 'running'; look(); whole('h1', 'h1x', th, '2.2.3'); look()
    said = (ROOT / '.claude' / 'skills' / 'nullovation-city' / 'references' / 'attack.md').read_text(encoding='utf-8').split('### A copy from before', 1)[-1].split('\n### ', 1)[0]
    ok('the skill\'s attack file says how a copy from before is read', all(x in said for x in ('`needsRound`', '`needsMock`', '`waiting`')), said[:300])
    ok('a summary that cannot be read stops nothing', view('h2')['state'] == 'running' and starts()[-1]['message'].startswith('# Task: H two'), list(views()))
    # ---------- one dragged into the wave at work is not built again (his task "I want to be able to add to working wave") ----------
    write('let', 't3-attack-let', {'attack': 'h2', 'do': 'stop'}); look(3)
    th = attack('i1', [T('i1x', 'I one')], then=[{'attack': 'i2', 'tasks': [T('i2x', 'I two')]}, {'attack': 'i3', 'tasks': [T('i3x', 'I three'), T('i4x', 'I four')]}]); status[th['i1x']] = 'running'; look()
    th.update(attack('i1', [T('i2x', 'I two'), T('i3x', 'I three')])); status.update({x: 'running' for x in th.values()}); look()
    ok('tasks of the waves to come join the wave at work', [t['title'] for t in view('i1')['tasks']] == ['I one', 'I two', 'I three'] and say()['pulling'] == 1, view('i1')['tasks'])
    for i, k in enumerate(('i1x', 'i2x', 'i3x')):
        git(copy(k), 'merge', '-q', '--no-edit', 'main'); (copy(k) / (k + '.txt')).write_text(k, encoding='utf-8'); commit(copy(k), k); done('i1', k, th)
        status[view('i1')['merge']['thread']] = 'running'; merged('i1', k, '2.3.' + str(i))
    result('i1', 'finish.json', {'result': 'committed'}); status[view('i1')['merge']['thread']] = 'idle'; look(3)
    ok('the next wave does not start them again: a wave with none left is passed over', 'i2' not in views() and view('i3')['state'] == 'running' and [t['title'] for t in view('i3')['tasks']] == ['I four'], (list(views()), views().get('i3')))
    write('let', 't3-attack-let', {'attack': 'i3', 'do': 'stop'}); look(3)
    th = attack('j1', [T('j1x', 'J one')], then=[{'attack': 'j2', 'tasks': [T('j2x', 'J two'), T('j3x', 'J three')]}]); status[th['j1x']] = 'running'; look()
    th.update(attack('j1', [T('j2x', 'J two')])); status.update({x: 'running' for x in th.values()}); look()
    write('let', 't3-attack-let', {'attack': 'j1', 'do': 'let', 'key': 'j2x'}); status[th['j2x']] = 'idle'; look(2)
    git(copy('j1x'), 'merge', '-q', '--no-edit', 'main'); (copy('j1x') / 'j.txt').write_text('j', encoding='utf-8'); commit(copy('j1x'), 'j'); done('j1', 'j1x', th)
    status[view('j1')['merge']['thread']] = 'running'; merged('j1', 'j1x', '2.3.9')
    result('j1', 'finish.json', {'result': 'committed'}); status[view('j1')['merge']['thread']] = 'idle'; look(3)
    ok('one that joined and was let go of since is not started again by the wave it waited in', 'j2' in views() and [t['title'] for t in view('j2')['tasks']] == ['J three'], (list(views()), views().get('j2')))
    import importlib.util
    spec = importlib.util.spec_from_file_location('helper', SETUP); H2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(H2)
    was, now = {'id': 'x', 'tasks': {}, 'order': [], 'then': ['old'], 'thenAt': 5}, {'id': 'x', 'tasks': {}, 'order': [], 'then': ['new'], 'thenAt': 9}
    a, b = dict(was), dict(now); H2.take_in(a, b); H2.take_in(b, was)
    ok('a change that comes while the watcher is at its look is not written over, and an older one never comes back', a['then'] == ['new'] and b['then'] == ['new'], (a, b))
finally:
    httpd.shutdown()
    subprocess.run(['git', '-C', str(repo), 'worktree', 'prune'], capture_output=True)
    shutil.rmtree(work, ignore_errors=True)
print('no console errors (this pass has no browser)')
