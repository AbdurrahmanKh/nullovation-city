"""Pass 194: a merged task's copy of the folder that a question brings back (his task "Clean up the copy of the folder a
question brings back"). A merged task's copy and its branch go at its merge, and when its conversation is used again T3 makes
both anew. The watcher takes them away once the conversation has been quiet for ten minutes and nothing there would be lost:
no file not committed, every commit on a branch that is no attack's, no program with the folder open, no attack at work on it.
It knows the task long after its attack is forgotten, and it takes a folder with paths past 260 characters away whole. Against
a fake T3 server that says where each conversation's copy is, and a real git repository with real worktrees."""
import http.server, json, os, pathlib, subprocess, sys, threading, time
from testkit import Helper, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

work = pathlib.Path(work_dir(prefix='nc-copyback-'))
home, local, claude = work / 'home', work / 'local', work / 'Claude-Hooks'
t3home, repo, trees, kept = home / '.t3', work / 'garden', work / 'worktrees', local / 'Nullovation City'
for d in (home / '.claude', kept, claude / 't3', t3home / 'bin', t3home / 'userdata', repo, trees):
    d.mkdir(parents=True, exist_ok=True)
(t3home / 'userdata' / 'environment-id').write_text('env-1234\n', encoding='utf-8')
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1',
           GIT_AUTHOR_NAME='Test Person', GIT_AUTHOR_EMAIL='test@example.com', GIT_COMMITTER_NAME='Test Person', GIT_COMMITTER_EMAIL='test@example.com')
env.pop('T3CODE_HOME', None)
def git(folder, *args): return subprocess.run(['git', '-C', str(folder), *map(str, args)], env=env, capture_output=True, text=True).stdout.strip()
git(repo, 'init', '-q', '-b', 'main')
(repo / 'app.txt').write_text('one\n', encoding='utf-8'); (repo / '.gitignore').write_text('Library/\n', encoding='utf-8')
git(repo, 'add', '.'); git(repo, 'commit', '-q', '-m', 'Start')

FAKE_T3 = work / 'fake_t3.py'                             # it only hands the watcher its key
FAKE_T3.write_text("import json\nprint(json.dumps({'sessionId': 's', 'token': 'cb-1', 'expiresAt': '2099-01-01T00:00:00.000Z'}))\n", encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text(f'@echo off\r\n"{sys.executable}" "{FAKE_T3}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')

# ---------- the fake T3 server: each conversation, when it last moved, and where its copy is ----------
talks = {}                                                # conversation -> [its status, minutes since it moved, its branch]
at = lambda mins: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(time.time() - mins * 60))
path_of = lambda branch: trees / branch.replace('/', '-')
def thread(tid):
    st, mins, branch = talks[tid]
    return {'threadId': tid, 'title': tid, 'status': st, 'providerInstanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'projectId': 'p-g', 'createdAt': at(900), 'updatedAt': at(mins), 'itemCount': 0,
            'latestRunId': 'r', 'pendingRequestCount': 0, 'branch': branch, 'worktreePath': str(path_of(branch))}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0))); rid, p = body.get('id'), body.get('params') or {}
        name, args = p.get('name'), p.get('arguments') or {}
        out = {'projects': [{'id': 'p-g', 'workspaceRoot': str(repo)}]} if name == 't3_project_list' else {'threads': [thread(k) for k in talks]} if name == 't3_thread_list' else \
            {'thread': thread(args['threadId']), 'items': []} if name == 't3_thread_read' else {'items': []}
        d = {'protocolVersion': '2025-06-18'} if body.get('method') == 'initialize' else {'content': [{'type': 'text', 'text': json.dumps(out)}]}
        data = b'' if rid is None else json.dumps({'jsonrpc': '2.0', 'id': rid, 'result': d}).encode()
        self.send_response(202 if rid is None else 200); self.send_header('Content-Type', 'application/json'); self.send_header('Mcp-Session-Id', 'm1'); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
runtime = t3home / 'userdata' / 'server-runtime.json'
def t3_open(on=True):
    if on: runtime.write_text(json.dumps({'version': 1, 'pid': os.getpid(), 'origin': 'http://127.0.0.1:%d' % httpd.server_address[1], 'serverVersion': '0.1.18'}), encoding='utf-8')
    else: runtime.unlink()
helper = Helper(env)
look = lambda: helper('watch', '--once')

# ---------- the attacks as the watcher keeps them, and T3 making a copy again ----------
def attack(ident, tasks, state='finished', **kw):
    now = int(time.time() * 1000)
    return {'id': ident, 'project': 'Garden planner', 'folder': str(repo), 'base': 'main', 'head': git(repo, 'rev-parse', 'HEAD'), 'started': now - 7200000, **({'ended': now - 3600000, 'tidied': True} if state == 'finished' else {}),
            'state': state, 'order': list(tasks), 'line': [], 'tasks': {k: {'title': k, 'branch': b, 'kind': 'build', 'thread': 'mcp:' + k, 'state': st, 'since': now - 7200000} for k, (b, st) in tasks.items()}, **kw}
def keep(*runs): (kept / 't3-attacks.json').write_text(json.dumps({'attacks': {r['id']: r for r in runs}}), encoding='utf-8')
B = lambda k: 'attack/20270101-' + k
def back(k, mins=30, made=30, status='idle'):
    """A question in a merged task's conversation: T3 makes the copy and the branch again, `made` minutes ago."""
    git(repo, 'worktree', 'add', '-q', '-b', B(k), path_of(B(k)), 'main')
    talks['mcp:' + k] = [status, mins, B(k)]
    os.utime(path_of(B(k)) / '.git', (time.time() - made * 60,) * 2)
    return path_of(B(k))
there = lambda k: (path_of(B(k)).exists(), B(k) in git(repo, 'branch', '--list', '--format=%(refname:short)').split())
WHOLE, GONE = (True, True), (False, False)
def commit(path, name, text='x\n'):
    (path / name).write_text(text, encoding='utf-8'); git(path, 'add', '.'); git(path, 'commit', '-q', '-m', name)

try:
    t3_open()
    done = attack('at1', {k: (B(k), 'merged') for k in ('ask', 'work', 'away', 'open', 'deep', 'late', 'twice')} | {'left': (B('left'), 'let')})
    keep(done)

    # a question, and its answer
    back('ask', mins=0, status='running'); look()
    ok('while Claude answers, the copy stays', there('ask') == WHOLE, there('ask'))
    talks['mcp:ask'][:2] = ['idle', 3]; look()
    ok('and a few minutes after, for a second question', there('ask') == WHOLE, there('ask'))
    talks['mcp:ask'][1] = 11; look()
    ok('quiet for ten minutes, the copy and its branch are gone', there('ask') == GONE, there('ask'))
    ok('nothing else changed in the folder', git(repo, 'status', '--porcelain') == '' and git(repo, 'branch', '--list', '--format=%(refname:short)') == 'main', git(repo, 'branch', '--list'))
    back('ask', made=2); look()
    ok('a copy made a moment ago stays, however long the conversation was quiet: an attack may be starting on it', there('ask') == WHOLE, there('ask'))
    t3_open(False); os.utime(path_of(B('ask')) / '.git', (time.time() - 1800,) * 2); look()
    ok('with T3 closed nobody can say the conversation is quiet: it stays', there('ask') == WHOLE, there('ask'))
    t3_open(); look()
    ok('asked again, and quiet again, it goes again', there('ask') == GONE, there('ask'))

    # a change asked for after the merge
    w = back('work'); (w / 'new.txt').write_text('mine\n', encoding='utf-8'); look()
    ok('a copy that holds a file never committed stays', there('work') == WHOLE and (w / 'new.txt').read_text(encoding='utf-8') == 'mine\n', there('work'))
    commit(w, 'new.txt', 'mine\n'); look()
    ok('so does one whose commit is on no other branch', there('work') == WHOLE, there('work'))
    git(repo, 'branch', 'attack/20270102-other', B('work')); look()
    ok('another attack\'s branch does not count: that one goes too', there('work') == WHOLE, there('work'))
    git(repo, 'merge', '-q', '--ff-only', B('work')); look()
    ok('once it is on main, they go', there('work') == GONE and (repo / 'new.txt').exists(), there('work'))
    git(repo, 'branch', '-D', 'attack/20270102-other')

    # Claude left the branch there, as one that fixed something on top of main did
    w = back('away'); git(w, 'switch', '-q', '--detach', 'main'); (w / 'app.txt').write_text('one\ntwo\n', encoding='utf-8'); look()
    ok('a copy off its branch is found where T3 says it is, and its change keeps it, with the branch', there('away') == WHOLE, there('away'))
    git(w, 'commit', '-q', '-am', 'On no branch'); look()
    ok('a commit there on no branch at all keeps it too', there('away') == WHOLE, there('away'))
    git(w, 'switch', '-q', '--detach', 'main'); look()
    ok('with nothing of its own, it goes', there('away') == GONE, there('away'))

    # a program that has it open, and a deep folder
    if sys.platform == 'win32':
        w = back('open')
        with open(w / 'app.txt'):
            look()
            ok('a copy a program has open stays whole', there('open') == WHOLE and (w / '.git').exists() and (w / '.gitignore').exists(), there('open'))
        look()
        ok('and goes once it is closed', there('open') == GONE, there('open'))
        deep = '\\\\?\\' + str(back('deep').resolve()) + '\\Library\\' + '\\'.join(['d' * 60] * 5)
        os.makedirs(deep); open(deep + '\\cache.txt', 'w').close(); look()
        ok('one with paths past 260 characters, as Unity makes, goes whole', there('deep') == GONE, there('deep'))

    # what an attack is still at, and what was let go of
    back('left'); look()
    ok('a task let go of keeps its copy', there('left') == WHOLE, there('left'))
    back('twice'); again = attack('at2', {'twice': (B('twice'), 'working')}, 'running')
    again['tasks']['twice']['thread'] = 'mcp:new'; talks['mcp:new'] = ['idle', 30, B('twice')]; keep(done, again); look()
    ok('a merged task attacked again the same day, on the same branch, keeps its copy while it runs', there('twice') == WHOLE, there('twice'))
    again['tasks']['twice']['state'] = 'let'; again.update(state='finished', ended=int(time.time() * 1000), tidied=True); talks['mcp:new'][0] = 'running'; keep(done, again); look()
    ok('and while another conversation on that branch is at work', there('twice') == WHOLE, there('twice'))
    talks['mcp:new'][0] = 'idle'; look()
    ok('then it goes', there('twice') == GONE, there('twice'))
    back('pick'); one = attack('at3', {'pick': (B('pick'), 'merged')}, 'back', home={'folder': str(repo), 'base': 'main'}, one={'kind': 'normal', 'branch': 'main'}, merge={}); keep(done, one); look()
    ok('a one-click attack\'s branches stay until you keep it or throw it away', there('pick') == WHOLE, there('pick'))

    # long after
    keep(); back('late'); look()
    ok('a question long after its attack is forgotten brings back a copy that goes too', there('late') == GONE, there('late'))
    ok('and no other copy was touched on the way', [k for k in ('left', 'pick') if there(k) == WHOLE] == ['left', 'pick'])
finally:
    httpd.shutdown()
print('no console errors (this pass has no browser)')
