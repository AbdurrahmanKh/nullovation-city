"""Pass 119: reading a task's code before it lands, as the T3 helper and its watcher do it (his task "Attack System for
building real apps": "when I am doing a real project, I'd like to read the code for the branches I created"; Reading an
Attack's Code, Round 1, A1: "In the folder, before the commit", A1a: "Claude, in the folder"). With I read the code first
on, a merge stops before its commit: Claude says ready, the watcher checks that against git, counts what the task changed
and keeps Claude's notes for reading it, and waits. A change asked for in the merge conversation is at work and then ready
again; the city's Commit it is an ask, and only then is the commit asked for, with whatever changed in the folder since.
Letting go of the task, or stopping the attack, takes the merge back out of the folder. Turned on and off while the attack
runs, and carried by the group that follows. Against a fake t3 command that makes real git worktrees, a fake T3 server and
a real git repository."""
import http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time
from testkit import ROOT

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(tempfile.mkdtemp(prefix='nc-readfirst-'))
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
if args[:2] == ['thread', 'configure']: print(json.dumps({'ok': True})); sys.exit(0)
if args[:2] == ['auth', 'session']: print('[]'); sys.exit(0)
if args[:2] == ['thread', 'start']:
    n = len([c for c in calls if c['args'][:2] == ['thread', 'start']])
    if os.path.exists(refuse) and 'start' in open(refuse).read().split(): sys.stderr.write('Provider is not ready.\n'); sys.exit(1)
    if os.path.exists(refuse) and 'closed' in open(refuse).read().split(): sys.stderr.write('No running T3 Code server was found.\n'); sys.exit(1)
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
settled, stops = [], []
status, bg, pend, acts = {}, {}, {}, {}   # thread -> its status, its background commands, the requests T3 holds for you, its latest items
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def say(self, d):
        data = json.dumps(d).encode(); self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self): self.say({'resource': 'http://x/mcp'})
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        if self.path.startswith('/oauth'):
            return self.say({'/oauth/mcp/register': {'client_id': 'c1'}, '/oauth/mcp/approval': {'csrfToken': 'x'}, '/oauth/mcp/decision': {'redirectTo': 'http://127.0.0.1:9/n?code=abc'}, '/oauth/mcp/token': {'access_token': 'full-1'}}[self.path])
        body = json.loads(raw); m, rid = body.get('method'), body.get('id')
        out = {'items': []}
        if m == 'tools/call':
            name, args = body['params']['name'], body['params'].get('arguments', {})
            if name == 't3_project_list': out = {'projects': [{'id': 'p-g', 'workspaceRoot': str(repo)}]}
            elif name == 't3_thread_list': out = {'threads': [{'threadId': k, 'title': k, 'status': v, 'providerInstanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'projectId': 'p-g',
                                                              'updatedAt': now_iso(), 'createdAt': now_iso(), 'itemCount': 0, 'pendingBackgroundTasks': bg.get(k, []), 'latestRunId': 'run-1'} for k, v in status.items()]}
            elif name == 't3_pending_request': out = {'requestIds': []}
            elif name == 't3_thread_organize': settled.append((args['threadId'], args['action']))
            elif name == 't3_thread_interrupt': stops.append(args['threadId']); status[args['threadId']] = 'interrupted'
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
def attack(aid, tasks, **more):
    ident = write('attack', 't3-attack', {'attack': aid, 'project': 'Garden planner', 'folder': str(repo), 'tasks': tasks, **more})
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
starts = lambda: [c for c in (json.loads(LOG.read_text()) if LOG.exists() else []) if c['args'][:2] == ['thread', 'start']]
opt = lambda c, name: c['args'][c['args'].index(name) + 1] if name in c['args'] else None
def tune(aid, **d): write('tune', 't3-attack-tune', {'attack': aid, **d})
def let(aid, key=''): write('let', 't3-attack-let', {'attack': aid, 'do': 'let' if key else 'stop', **({'key': key} if key else {})})
rth = lambda aid, key: tv(aid, key)['review']['thread']
def reviewed(aid, key, **d): result(aid, 'review-' + key + '.json', {'result': 'reviewed', **d}); status[rth(aid, key)] = 'idle'; look()
def built(aid, key, th, text): (copy(key) / (key + '.txt')).write_text(text + '\n', encoding='utf-8'); commit(copy(key), key); done(aid, key, th)
branches = lambda: git(repo, 'branch', '--format=%(refname:short)').split()
def fits(aid, key): git(copy(key), 'merge', '-q', '--no-edit', 'main'); result(aid, 'try-' + key + '.json', {'result': 'fits'})
def later(aid, key, by=60000):                            # as if the watcher had asked a minute ago
    runs = json.loads(STATE.read_text(encoding='utf-8')); t = runs['attacks'][aid]['tasks'][key]
    for k in ('asked', 'went'): t[k] = t[k] - by if k in t else ms() - by
    STATE.write_text(json.dumps(runs), encoding='utf-8')
def older(p, by=600): os.utime(p, (time.time() - by, time.time() - by))
def later_merge(aid, by=60000):                           # as if the watcher had asked the merge thread a minute ago
    runs = json.loads(STATE.read_text(encoding='utf-8')); m = runs['attacks'][aid]['merge']; m['sent'] -= by
    STATE.write_text(json.dumps(runs), encoding='utf-8')
mth = lambda aid: view(aid)['merge']['thread']
mv = lambda aid: view(aid)['merge']
head = lambda: git(repo, 'rev-parse', 'main')
dirty = lambda: [x for x in git(repo, 'status', '--porcelain', '--untracked-files=no').splitlines() if x.strip()]
def into_folder(key, version):                            # Claude merges it into your folder as one change, with its bookkeeping, and commits nothing
    git(repo, 'merge', '--squash', '-q', 'attack/20261226-' + key); (repo / 'VERSION').write_text(version + '\n', encoding='utf-8'); git(repo, 'add', '-A')
def says_ready(aid, key, version, **notes):
    result(aid, 'merge-' + key + '.json', {'result': 'ready', 'version': version, **notes}); status[mth(aid)] = 'idle'; look()
def ready(aid, key, version, **notes): into_folder(key, version); says_ready(aid, key, version, **notes)
def committed(aid, key, version):                         # and commits it, once told to
    result(aid, 'merge-' + key + '.json', {'result': 'merged', 'commit': commit(repo, key + ' (' + version + ')'), 'version': version}); status[mth(aid)] = 'idle'; look()
def tried(aid, key, th): fits(aid, key); status[th[key]] = 'idle'; look()
def took_back(aid, key):                                  # Claude puts your folder back as it was
    git(repo, 'reset', '-q', '--hard', 'HEAD'); result(aid, 'back-' + key + '.json', {'result': 'back'}); status[mth(aid)] = 'idle'; look()

try:
    ok('--help says a merge stops before its commit for you to read it', b'each merge stops' in helper('--help').stdout and b'before its commit' in helper('--help').stdout)
    th = attack('at1', [T('beds', 'Draw the beds on a grid'), T('icons', 'Add plant icons'), T('water', 'Tune the watering')], readFirst=True)
    status.update({v: 'running' for v in th.values()}); look()
    W = json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))
    ok('the watcher says it can, and that this attack waits for your reading', W['readFirst'] == 1 and view('at1').get('readFirst') is True, view('at1'))
    m = starts()[0]['message']
    ok('each task is asked for its reading notes with its result', '- The user reads this task\'s code before it lands: add "reading" to your result' in m and '"order"' in m and '"doubts"' in m and '"try"' in m, m)

    # ---------- a merge stops before its commit ----------
    (copy('beds') / 'beds.txt').write_text('a grid\nof beds\n', encoding='utf-8'); edit(copy('beds'), 'two', 'two beds'); commit(copy('beds'), 'beds')
    status[th['beds']] = 'idle'
    result('at1', 'task-beds.json', {'result': 'done', 'summary': 'Beds on a grid', 'reading': {'order': [{'place': 'beds.txt:1', 'why': 'The builder\'s own order.'}], 'doubts': ['The builder\'s doubt.'], 'try': ['Open a plan.', 'Drag a bed.']}}); look()
    H0 = head(); p = starts()[-1]['message']
    ok('its merge is asked for as any, in the merge thread', tv('at1', 'beds')['state'] == 'merging' and mv('at1')['state'] == 'merging' and p.startswith('# Attack merge: Garden planner') and '- Merge this branch now: attack/20261226-beds' in p, mv('at1'))
    ok('told to do all of it but the commit, and to say ready with its notes', 'Do everything of the merge but the commit' in p and '{ "result": "ready", "version"' in p and 'nothing committed' in p and 'A message from the watcher says when to commit.' in p
       and all('"' + k + '"' in p for k in ('order', 'doubts', 'try')) and 'under "reading"' in p, p)
    status[mth('at1')] = 'running'; look()
    ok('while Claude merges, it says merging', mv('at1')['state'] == 'merging' and 'ready' not in mv('at1'))
    n = len(sends())
    ready('at1', 'beds', '1.0.1', order=[{'place': 'app.txt:2', 'why': 'The bed count\nis here.'}, {'why': 'no place'}, 'junk', {'place': 'beds.txt'}], doubts=['The grid is 4 by 6: nobody said how big.', '', 7])
    r = mv('at1').get('ready') or {}
    ok('ready, the merge waits in your folder: nothing committed, its task still merging', mv('at1')['state'] == 'ready' and mv('at1')['current'] == 'beds' and tv('at1', 'beds')['state'] == 'merging' and head() == H0 and len(dirty()) >= 2, (mv('at1'), dirty()))
    ok('it says how much the task changed, without the merge\'s own bookkeeping', r.get('size') == {'files': 2, 'added': 3, 'removed': 1}, r)
    ok('with Claude\'s notes, cleaned: the order to read it in, and its doubts', r.get('order') == [{'place': 'app.txt:2', 'why': 'The bed count is here.'}, {'place': 'beds.txt'}] and r.get('doubts') == ['The grid is 4 by 6: nobody said how big.'] and r.get('version') == '1.0.1', r)
    ok('what the merge thread left out comes from the Claude that built it', r.get('try') == ['Open a plan.', 'Drag a bed.'] and abs(r['at'] - ms()) < 60000 and 'stamp' not in r, r)
    at0 = r['at']; look(2)
    ok('and it goes on waiting: nothing is sent, the branch and its copy stay', mv('at1')['state'] == 'ready' and len(sends()) == n and 'attack/20261226-beds' in branches() and copy('beds').exists() and mv('at1')['ready']['at'] == at0, mv('at1'))
    built('at1', 'icons', th, 'icons'); built('at1', 'water', th, 'water')
    ok('the others finish meanwhile, and wait in line behind it', view('at1')['line'] == ['icons', 'water'] and tv('at1', 'icons')['state'] == 'done' and mv('at1')['current'] == 'beds', view('at1')['line'])

    # ---------- a change asked for in its conversation ----------
    status[mth('at1')] = 'running'; look()
    ok('Claude at work there again, as you asked it: at work, its notes kept', mv('at1')['state'] == 'merging' and mv('at1')['ready']['at'] == at0 and 'committing' not in mv('at1'), mv('at1'))
    edit(repo, 'three', 'three paths'); time.sleep(0.05)
    says_ready('at1', 'beds', '1.0.1', order=[{'place': 'app.txt:2'}], doubts=['The paths are new.'], **{'try': ['Walk the paths.']})
    r = mv('at1')['ready']
    ok('then ready again, with its notes as they are now', mv('at1')['state'] == 'ready' and r['doubts'] == ['The paths are new.'] and r['try'] == ['Walk the paths.'] and r['at'] == at0 and head() == H0, r)

    # ---------- Commit it ----------
    go('at1', 'beds'); look()
    c = to(mth('at1'))[-1]
    ok('Commit it asks the merge thread for the commit, in the watcher\'s words', mv('at1')['state'] == 'merging' and mv('at1').get('committing') and c.startswith('# Attack merge: Garden planner') and 'The user has read this task\'s code: commit it now' in c
       and 'with what the user or you changed in them since' in c and 'leave every other uncommitted file out' in c and str(rfile('at1', 'merge-beds.json')) in c and 'Push nothing.' in c, c)
    n = len(sends()); go('at1', 'beds'); look()
    ok('asked once: a second press sends nothing', len(sends()) == n)
    status[mth('at1')] = 'running'; look()
    (repo / 'app.txt').write_text((repo / 'app.txt').read_text(encoding='utf-8').replace('four\n', 'four, by hand\n'), encoding='utf-8')   # what you changed yourself goes in with it
    committed('at1', 'beds', '1.0.1')
    t = tv('at1', 'beds')
    ok('committed, it is merged: its version, its branch gone, the merge thread free', t['state'] == 'merged' and t['version'] == '1.0.1' and 'attack/20261226-beds' not in branches() and 'ready' not in mv('at1') and 'committing' not in mv('at1')
       and 'current' not in mv('at1') and head() != H0 and not dirty(), (t, mv('at1')))
    ok('with what you changed by hand, and what Claude changed when asked', 'four, by hand' in git(repo, 'show', 'HEAD:app.txt') and 'three paths' in git(repo, 'show', 'HEAD:app.txt'))
    ok('the next ones are tried with it first, as ever', tv('at1', 'icons')['state'] == 'trying' and tv('at1', 'water')['state'] == 'trying', view('at1'))

    # ---------- a word of ready that git does not bear out ----------
    tried('at1', 'icons', th)
    ok('(the next merge is asked for)', mv('at1').get('current') == 'icons' and mv('at1')['state'] == 'merging', mv('at1'))
    (repo / 'settings.txt').write_text('Development\n', encoding='utf-8'); runs = json.loads(STATE.read_text(encoding='utf-8')); runs['attacks']['at1']['merge']['yours'] = ['settings.txt']; STATE.write_text(json.dumps(runs), encoding='utf-8')   # left there before the merge was asked for
    H1 = head(); says_ready('at1', 'icons', '1.0.2'); later_merge('at1'); look()
    ok('ready with nothing of it in your folder is not taken, and what you left there is not taken for it: it says so', mv('at1')['state'] == 'stuck' and mv('at1')['why'] == 'It says ready to read, but nothing of it is in your folder.' and 'ready' not in mv('at1'), mv('at1'))
    (repo / 'settings.txt').unlink(); go('at1', 'icons'); look()
    again = to(mth('at1'))[-1]
    ok('Merge it now asks for the merge again, still to stop before its commit', mv('at1')['state'] == 'merging' and 'Go on with this merge' in again and 'Do everything of the merge but the commit' in again, again)
    into_folder('icons', '1.0.2'); commit(repo, 'icons, too early'); says_ready('at1', 'icons', '1.0.2'); later_merge('at1'); look()
    ok('nor one that is committed already', mv('at1')['state'] == 'stuck' and mv('at1')['why'] == 'It says ready to read, but it is committed already.', mv('at1'))
    result('at1', 'merge-icons.json', {'result': 'merged', 'commit': head(), 'version': '1.0.2'}); look()
    ok('(which is merged once it says so)', tv('at1', 'icons')['state'] == 'merged')

    # ---------- a commit that did not come ----------
    tried('at1', 'water', th); ready('at1', 'water', '1.0.3', order=[{'place': 'water.txt:1'}])
    ok('(the third waits to be read)', mv('at1')['state'] == 'ready' and mv('at1')['ready']['size'] == {'files': 1, 'added': 1, 'removed': 0}, mv('at1'))
    H2 = head(); go('at1', 'water'); look(); n = len(to(mth('at1'))); status[mth('at1')] = 'idle'; later_merge('at1'); look()
    ok('its turn over with nothing committed: stuck, and not ready again', mv('at1')['state'] == 'stuck' and mv('at1')['why'] == 'The merge thread handed back without committing it.' and 'dirty' not in mv('at1') and head() == H2, mv('at1'))
    look(); ok('nothing goes on by itself: the folder holds the merge itself', len(to(mth('at1'))) == n and mv('at1')['state'] == 'stuck')
    go('at1', 'water'); look()
    ok('Merge it now asks for the commit again, not for the merge', len(to(mth('at1'))) == n + 1 and 'commit it now' in to(mth('at1'))[-1] and mv('at1')['state'] == 'merging', to(mth('at1'))[-1])

    # ---------- let go of while it waits to be read ----------
    runs = json.loads(STATE.read_text(encoding='utf-8')); mm = runs['attacks']['at1']['merge']; mm.pop('committing'); mm['state'] = 'ready'; STATE.write_text(json.dumps(runs), encoding='utf-8')   # as if it still waited
    says_ready('at1', 'water', '1.0.3')
    ok('(it waits to be read)', mv('at1')['state'] == 'ready' and len(dirty()) >= 1)
    n = len(to(mth('at1'))); let('at1', 'water'); look()
    back = to(mth('at1'))[-1]
    ok('let go of, Claude is asked to take its merge back out of your folder', tv('at1', 'water')['state'] == 'letting' and mv('at1')['state'] == 'taking' and len(to(mth('at1'))) == n + 1 and 'take back what you had begun of this merge' in back
       and str(rfile('at1', 'back-water.json')) in back, back)
    took_back('at1', 'water'); look()
    t = tv('at1', 'water')
    ok('then it is out: your folder as it was, its branch keeping the work', t['state'] == 'let' and t['work'] == 2 and not dirty() and head() == H2 and 'attack/20261226-water' in branches() and 'ready' not in mv('at1'), (t, mv('at1')))
    ok('and the rest goes on to the full tests and the push', view('at1')['state'] == 'finishing' and 'Finish the attack' in to(mth('at1'))[-1], view('at1')['state'])
    result('at1', 'finish.json', {'result': 'committed'}); status[mth('at1')] = 'idle'; look()
    ok('(the attack ends)', view('at1')['state'] == 'finished')

    # ---------- turned on and off while it runs, and the group that follows ----------
    th = attack('at2', [T('paths', 'Lay the paths')], then=[{'attack': 'at2b', 'tasks': [T('late', 'Add a legend')]}]); status[th['paths']] = 'running'; look()
    ok('an attack started without it says so, and asks its tasks for no notes', 'readFirst' not in view('at2') and 'add "reading"' not in starts()[-1]['message'], view('at2'))
    tune('at2', do='readFirst', on=True); look()
    ok('turned on while it runs, the merges still to come wait for you', view('at2').get('readFirst') is True)
    built('at2', 'paths', th, 'paths'); p = starts()[-1]['message']
    ok('the next merge is told to stop before its commit', 'Do everything of the merge but the commit' in p and 'attack/20261226-paths' in p, p)
    tune('at2', do='readFirst', on=False); look()
    ok('turned off, later merges commit as before', 'readFirst' not in view('at2'))
    ready('at2', 'paths', '1.0.4')
    ok('the one told to wait still waits for you', mv('at2')['state'] == 'ready', mv('at2'))
    tune('at2', do='readFirst', on=True); tune('at2', do='readFirst', on='yes'); look()
    ok('an ask that names no yes or no is left out', view('at2').get('readFirst') is True)
    go('at2', 'paths'); look(); committed('at2', 'paths', '1.0.4'); result('at2', 'finish.json', {'result': 'committed'}); status[mth('at2')] = 'idle'; look(2)
    ok('the group that follows by itself takes it with it', view('at2')['state'] == 'finished' and view('at2b').get('readFirst') is True, [a['id'] for a in json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))['attacks']])
    ok('and its tasks are asked for their notes', 'add "reading" to your result' in starts()[-1]['message'] and opt(starts()[-1], '--branch') == 'attack/20261226-late', starts()[-1]['args'])

    # ---------- the attack stopped while one waits to be read ----------
    th = {'late': tv('at2b', 'late')['thread']}; status[th['late']] = 'running'; look()
    built('at2b', 'late', th, 'a legend'); ready('at2b', 'late', '1.0.5')
    H3 = head(); ok('(it waits to be read)', mv('at2b')['state'] == 'ready' and len(dirty()) >= 1, mv('at2b'))
    let('at2b'); look()
    ok('stopped, Claude is asked to put your folder back', view('at2b')['state'] == 'stopping' and 'The user stopped the attack: take back what you had begun of this merge' in to(mth('at2b'))[-1], view('at2b'))
    took_back('at2b', 'late'); look()
    v = view('at2b')
    ok('and it ends with nothing of it committed, its branch kept', v['state'] == 'finished' and v.get('stopped') is True and 'dirty' not in v and head() == H3 and not dirty() and tv('at2b', 'late')['state'] == 'let' and 'attack/20261226-late' in branches(), v)

    # ---------- files you left in the folder, which the merge does not touch ----------
    w = attack('atf', [T('fence', 'Add a fence')], readFirst=True); status[w['fence']] = 'running'; look()
    (repo / 'app.txt').write_text(git(repo, 'show', 'HEAD:app.txt') + '\nDevelopment\n', encoding='utf-8'); (repo / 'scene.txt').write_text('rewritten by Unity\n', encoding='utf-8')
    left = lambda: ((repo / 'app.txt').read_text(encoding='utf-8').endswith('Development\n'), (repo / 'scene.txt').exists())
    built('atf', 'fence', w, 'a fence'); p = starts()[-1]['message']
    ok('the merge is asked for with them there, told to leave them and when to ask', mv('atf')['state'] == 'merging' and 'do not hold this merge while it changes none of them' in p and 'commit only the merge\'s own files' in p and '"files": [' in p
       and 'Never discard, stash or commit a change that is not yours' in p, p)
    git(repo, 'merge', '--squash', '-q', 'attack/20261226-fence'); (repo / 'VERSION').write_text('1.0.5\n', encoding='utf-8')
    ok('git takes the merge in beside them', git(repo, 'diff', '--cached', '--name-only') == 'fence.txt' and left() == (True, True), git(repo, 'status', '--porcelain'))
    says_ready('atf', 'fence', '1.0.5'); ok('ready to read, beside them', mv('atf')['state'] == 'ready', mv('atf'))
    go('atf', 'fence'); look(); git(repo, 'add', '--', 'fence.txt', 'VERSION'); git(repo, 'commit', '-q', '-m', 'Add a fence (1.0.5)', '--', 'fence.txt', 'VERSION')
    result('atf', 'merge-fence.json', {'result': 'merged', 'commit': head(), 'version': '1.0.5'}); status[mth('atf')] = 'idle'; look()
    ok('committed without them: they are still there, and the attack goes on to its end', tv('atf', 'fence')['state'] == 'merged' and git(repo, 'show', '--name-only', '--format=').split() == ['VERSION', 'fence.txt'] and left() == (True, True) and view('atf')['state'] == 'finishing', (tv('atf', 'fence'), git(repo, 'show', '--name-only', '--format=')))
    result('atf', 'finish.json', {'result': 'stuck', 'why': 'A test fails.'}); look(); let('atf'); look(2)
    result('atf', 'back-finish.json', {'result': 'stuck', 'why': 'x'}); status[mth('atf')] = 'idle'; look()
    runs = json.loads(STATE.read_text(encoding='utf-8')); runs['attacks']['atf']['merge']['taking'] -= 60000; STATE.write_text(json.dumps(runs), encoding='utf-8'); look()
    ok('stopped at its last step, what you left there is not said to be the merge\'s', view('atf')['state'] == 'finished' and view('atf').get('stopped') is True and 'dirty' not in view('atf'), view('atf'))
    git(repo, 'checkout', '-q', '--', 'app.txt'); (repo / 'scene.txt').unlink()

    # ---------- the order lists only what the task changed (his task "Show only changed code in What to read") ----------
    long = ''.join('line %d\n' % n for n in range(1, 61))
    (repo / 'long.txt').write_text(long, encoding='utf-8'); commit(repo, 'A long file')
    th = attack('at3', [T('one', 'Rename a bed')], readFirst=True); status[th['one']] = 'running'; look()
    asked = starts()[-1]['message']
    ok('the task is asked for places it changed, context inside them', 'only code you changed' in asked and 'in the why of the place it explains' in asked, asked)
    edit_long = copy('one') / 'long.txt'
    edit_long.write_text(edit_long.read_text(encoding='utf-8').replace('line 30\n', 'bed 30\n'), encoding='utf-8'); commit(copy('one'), 'one')
    status[th['one']] = 'idle'
    result('at3', 'task-one.json', {'result': 'done', 'reading': {'order': [{'place': 'long.txt:55', 'why': 'Not changed.'}, {'place': 'long.txt:30', 'why': 'The builder\'s own.'}]}}); look()
    p = to(mth('at3'))[-1] if to(mth('at3')) else starts()[-1]['message']
    ok('so is the merge thread', 'Only code the task changed' in p and 'never as a place of its own' in p, p)
    git(repo, 'merge', '--squash', '-q', 'attack/20261226-one'); (repo / 'VERSION').write_text('1.0.6\n', encoding='utf-8'); git(repo, 'add', '-A')
    says_ready('at3', 'one', '1.0.6', order=[{'place': 'long.txt:30', 'why': 'The bed is renamed here.'}, {'place': 'long.txt:5', 'why': 'Not changed.'}, {'place': 'app.txt:2', 'why': 'Not changed.'}])
    r = mv('at3').get('ready') or {}
    ok('a task that changes one file and lists three places shows one', r.get('size') == {'files': 1, 'added': 1, 'removed': 1} and r.get('order') == [{'place': 'long.txt:30', 'why': 'The bed is renamed here.'}], r)
    time.sleep(0.05); says_ready('at3', 'one', '1.0.6', order=[{'place': 'long.txt:31'}, {'place': '.\\long.txt:30-32'}, {'place': 'long.txt'}, {'place': 'VERSION:1'}, {'place': '../elsewhere.js:3'}])
    r = mv('at3')['ready']
    ok('one line changed is one place, the one on it: not one beside it, the file again, the merge\'s bookkeeping or a file elsewhere', r['order'] == [{'place': '.\\long.txt:30-32'}], r['order'])
    time.sleep(0.05); says_ready('at3', 'one', '1.0.6', order=[{'place': 'long.txt:5', 'why': 'Not changed.'}])
    r = mv('at3')['ready']
    ok('with none left from the merge thread, the builder\'s own are checked and shown', r['order'] == [{'place': 'long.txt:30', 'why': 'The builder\'s own.'}], r['order'])

    # ---------- the skill says the same ----------
    skill = ROOT / '.claude' / 'skills' / 'nullovation-city'; text = (skill / 'references' / 'attack.md').read_text(encoding='utf-8'); import re
    parts = [text.split(h)[1].split('\n##')[0] for h in ('### Reading notes', '### Reading it first')]
    ok('the skill says it for the task and for the merge', all('only code' in part and 'of the entry it explains' in part for part in parts), parts)
    ex = json.loads(re.search(r'```json\n\s*(\{ "result": "ready".*?)```', text, re.S).group(1))
    ok('the skill\'s attack file asks the merge thread for what the watcher reads, and as many of each', set(ex) == {'result', 'version', 'order', 'doubts', 'try'} and '### Reading it first' in text and 'at most 8' in text and 'at most 6' in text and 'at most 8.' in p and 'at most 6.' in p, list(ex))
    ok('and to leave your other uncommitted files alone, asking only over one the merge changes', '**No file on both:**' in text and '**A file on both:**' in text and '"files": ["Config.json"]' in text and 'with nothing uncommitted' not in text and 'merge\'s own files as they stand' in text)
    ok('and the one who builds a task for its notes', '### Reading notes' in text and '"reading"' in text and '`ready`' in text)
finally:
    httpd.shutdown()
    subprocess.run(['git', '-C', str(repo), 'worktree', 'prune'], capture_output=True)
    shutil.rmtree(work, ignore_errors=True)
print('no console errors (this pass has no browser)')
