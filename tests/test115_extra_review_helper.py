"""Pass 115: Extra review, as the T3 helper and its watcher do it (1.0.24, his task "Add Extra review to an attack": "a
second Claude that never saw the work reviews each branch while the other tasks still build. It uses the feature too ...
and brings back a picture. Critical problems are fixed before the task merges. The rest is a report ... It comes once,
with no looping."). A finished task gets a conversation and a copy of the folder of its own, made from its branch; what is
critical goes back to the Claude that built it, once, and only then does the task join the line. A review that stops says
why and can be asked again or left out; the box can be turned on and off while the attack runs; letting go and stopping
stop a review too; its copy goes and its conversation is settled once the task is merged. Against a fake t3 command that
makes real git worktrees, a fake T3 server and a real git repository."""
import http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time
from testkit import Helper, ROOT, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-review-'))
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
def done(aid, key, th, **d): status[th[key]] = 'idle'; result(aid, 'task-' + key + '.json', {'result': 'done', **d}); look()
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
def built(aid, key, th, text, **d): (copy(key) / (key + '.txt')).write_text(text + '\n', encoding='utf-8'); commit(copy(key), key); done(aid, key, th, **d)
branches = lambda: git(repo, 'branch', '--format=%(refname:short)').split()
def later(aid, key, by=60000):                            # as if the watcher had asked a minute ago
    runs = json.loads(STATE.read_text(encoding='utf-8')); t = runs['attacks'][aid]['tasks'][key]
    for k in ('asked', 'went'): t[k] = t[k] - by if k in t else ms() - by
    STATE.write_text(json.dumps(runs), encoding='utf-8')
def older(p, by=600): os.utime(p, (time.time() - by, time.time() - by))

try:
    ok('--help says a second Claude reviews each finished task once', b'a second Claude that never saw the work reviews each finished task' in helper('--help').stdout)
    ASK = '# Task: Draw the beds on a grid\nProject: Garden planner\n\n## Description\nBeds sit on a grid.\n\nWhen you finish, send Nullovation City an update.'
    th = attack('at1', [{**T('beds', 'Draw the beds on a grid'), 'message': ASK}, T('icons', 'Add plant icons'), T('water', 'Tune the watering')], review=True,
                reviewer={'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'high'})
    status.update({v: 'running' for v in th.values()}); look()
    W = json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))
    ok('the watcher says it can, that this attack is reviewed, and on what', W['reviewing'] == 1 and view('at1')['review'] is True and view('at1')['reviewer'] == {'model': 'claude-opus-5-6', 'effort': 'high'}, view('at1'))

    # ---------- a finished task is reviewed first, by a Claude that never saw it, in a copy of its own ----------
    n = len(starts()); built('at1', 'beds', th, 'a grid')
    s = starts()[-1]
    ok('done, it is reviewed before it goes in line, though nothing else is merging', tv('at1', 'beds')['state'] == 'reviewing' and view('at1')['line'] == [] and not view('at1')['merge'].get('current') and len(starts()) == n + 1, view('at1'))
    ok('in a new conversation, never its own', rth('at1', 'beds') not in (th['beds'], '') and not to(th['beds']))
    ok('in a copy of the folder made from its branch, on the model picked for the reviews', opt(s, '--worktree') == 'attack/20261226-beds' and opt(s, '--branch') == 'attack/20261226-beds-review' and opt(s, '--model') == 'claude-opus-5-6' and opt(s, '--option') == 'effort=high'
       and (copy('beds-review') / 'beds.txt').exists(), s['args'])
    m = s['message']
    ok('it is told what the task asked in the user\'s words, quoted, so nothing takes it for the task itself', '\n> # Task: Draw the beds on a grid\n> Project: Garden planner\n>\n> ## Description\n> Beds sit on a grid.\n' in m and '\n# Task:' not in m and m.startswith('# Attack review: Draw the beds on a grid\nProject: Garden planner\n'), m)
    ok('to see the change, use the feature, and where its picture and its word go', helper.made_by(m) == 'review_prompt' and 'git diff main...HEAD' in m and str(rfile('at1', 'review-beds.png')) in m and str(rfile('at1', 'review-beds.json')) in m, m)
    ok('that it never saw the work, and changes nothing of anyone\'s', 'Never touch ' + str(repo) in m)
    look(); ok('until T3 starts its turn it says so, asked once', tv('at1', 'beds')['state'] == 'reviewing' and len(starts()) == n + 1)
    r = rth('at1', 'beds'); status[r] = 'waiting'; bg[r] = [{'taskId': 'b', 'kind': 'command', 'description': 'Open the garden in a browser', 'awaited': True}]; look()
    ok('at it, it says what runs', (tv('at1', 'beds')['state'], tv('at1', 'beds')['why']) == ('reviewing', 'Open the garden in a browser'), tv('at1', 'beds'))
    bg.clear(); pend[r] = 1; look()
    ok('one that asks for your OK waits on you', tv('at1', 'beds')['state'] == 'waiting' and tv('at1', 'beds')['step'] == 'review', tv('at1', 'beds'))
    pend.clear(); status[r] = 'running'; look()

    told = lambda key: next(c['message'] for c in starts() if c['message'].startswith('# Task: ' + {'beds': 'Draw the beds', 'e': 'Draw the fence'}[key]))
    ok('the builder of a task that is reviewed is asked how it was built, as a story only when it is worth one', '"built"' in told('beds'), told('beds')[-900:])

    # ---------- the others go on meanwhile ----------
    built('at1', 'icons', th, 'icons'); r2 = rth('at1', 'icons'); status[r2] = 'running'; look()
    reviewed('at1', 'icons', tried='Opened a plan and saw the icons on every plant.', critical=[], rest=[{'title': 'Icons for herbs', 'text': 'Herbs share\n one icon.'}, {'text': 'no title'}, 'junk'],
             built={'head': 'One picture\n for all', 'text': ['Every icon is cut from one picture.', '', 7], 'numbers': {'rows': [{'name': 'Files', 'now': '1'}, {'name': 'no now'}]}, 'watch': '', 'junk': 1})
    rv = tv('at1', 'icons')['review']
    ok('one with nothing critical goes to the line at once, though it finished second', tv('at1', 'icons')['state'] == 'merging' and tv('at1', 'beds')['state'] == 'reviewing' and not to(th['icons']), view('at1'))
    ok('its report is there, cleaned: what it tried, the rest, and how it was built, told by the reviewer since nobody had', rv['tried'] == 'Opened a plan and saw the icons on every plant.' and rv['rest'] == [{'title': 'Icons for herbs', 'text': 'Herbs share one icon.'}] and rv['built'] == {'head': 'One picture for all', 'text': ['Every icon is cut from one picture.'], 'numbers': {'rows': [{'name': 'Files', 'before': '', 'now': '1'}]}, 'by': 'told'}
       and rv['critical'] == [] and 'picture' not in rv and abs(rv['at'] - ms()) < 60000, rv)
    mt = view('at1')['merge']['thread']; status[mt] = 'running'
    ok('its copy is there until the merge', 'attack/20261226-icons-review' in branches())
    merged('at1', 'icons', '1.0.1')
    ok('merged, its copy and its branch go, and the report stays', 'attack/20261226-icons-review' not in branches() and not copy('icons-review').exists() and tv('at1', 'icons')['review']['rest'] == rv['rest'], branches())
    look(); ok('and its conversation is settled in T3, the task\'s own left alone', (r2, 'settle') in settled and not any(t == th['icons'] for t, _ in settled), settled)

    # ---------- what is critical is fixed before the merge, once ----------
    rfile('at1', 'review-beds.png').write_bytes(b'\x89PNG\r\n\x1a\n' + b'0' * 40)
    CRIT = [{'title': 'A bed dragged off the grid is lost', 'why': 'It disappears and cannot be brought back.'}, {'title': 'The grid hides the paths', 'why': 'You cannot see where to walk.'}]
    reviewed('at1', 'beds', tried='Dragged beds about.', critical=CRIT, rest=[], read=[])
    t, m = tv('at1', 'beds'), to(th['beds'])[-1]
    ok('what is critical goes back to the Claude that built it, in its own conversation', t['state'] == 'fixing' and t['step'] == 'fix' and len(to(th['beds'])) == 1 and view('at1')['line'] == [], t)
    ok('in the watcher\'s words, naming the review\'s file, never what is in it', helper.made_by(m) == 'fix_prompt' and str(rfile('at1', 'review-beds.json')) in m and str(rfile('at1', 'fix-beds.json')) in m and 'dragged off' not in m, m)
    ok('its picture is named', t['review']['picture'] == 'review-beds.png' and t['review']['critical'] == CRIT, t['review'])
    status[th['beds']] = 'waiting'; bg[th['beds']] = [{'taskId': 'b', 'kind': 'command', 'description': 'Run the garden tests', 'awaited': True}]; look()
    ok('while it fixes them it says what runs', (tv('at1', 'beds')['state'], tv('at1', 'beds')['why']) == ('fixing', 'Run the garden tests'), tv('at1', 'beds'))
    bg.clear(); status[th['beds']] = 'idle'; result('at1', 'fix-beds.json', {'result': 'fixed'}); later('at1', 'beds'); look()
    ok('its word is checked: fixed with nothing committed is not fixed', tv('at1', 'beds')['state'] == 'stopped' and bool(tv('at1', 'beds')['why']), tv('at1', 'beds'))
    go('at1', 'beds'); look()
    ok('its track says it was reviewed, then at work on the fix, its tests apart', ''.join(c for c in tv('at1', 'beds')['track']['s'] if c.isalpha()).startswith('wrhrwt'), tv('at1', 'beds')['track'])
    ok('Carry on goes on with the fix', helper.made_by(to(th['beds'])[-1]) == 'fix_prompt' and helper.again(to(th['beds'])[-1]) and tv('at1', 'beds')['state'] == 'fixing' and len(to(th['beds'])) == 2, to(th['beds'])[-1])
    (copy('beds') / 'beds.txt').write_text('a grid, and nothing falls off\n', encoding='utf-8'); commit(copy('beds'), 'Fix')
    n = len(starts()); result('at1', 'fix-beds.json', {'result': 'fixed', 'left': [{'title': 'the grid hides the paths', 'why': 'The paths are drawn over it.'}]}); look()
    t = tv('at1', 'beds')
    ok('fixed, it goes on to its merge, as any, and nothing more is asked of its own conversation', t['state'] == 'merging' and 'step' not in t and len(to(th['beds'])) == 2 and helper.made_by(to(mt)[-1]) == 'merge_prompt', t)
    ok('one the builder found is no problem stays in the report, with why', t['review']['critical'][1].get('left') == 'The paths are drawn over it.' and 'left' not in t['review']['critical'][0] and abs(t['review']['fixedAt'] - ms()) < 60000, t['review'])
    look()
    ok('with no second review', tv('at1', 'beds')['state'] == 'merging' and len(starts()) == n, len(starts()) - n)
    status[mt] = 'running'

    # ---------- a review that stops, asked again, and one left out ----------
    built('at1', 'water', th, 'watered'); r = rth('at1', 'water'); status[r] = 'running'; look(); status[r] = 'idle'; later('at1', 'water'); look()
    ok('a review that ends with no word says that, and holds only its own task', tv('at1', 'water')['state'] == 'stopped' and tv('at1', 'beds')['state'] == 'merging', tv('at1', 'water'))
    go('at1', 'water'); look()
    ok('Carry on goes on in the same review', helper.made_by(to(r)[-1]) == 'review_prompt' and helper.again(to(r)[-1]) and tv('at1', 'water')['state'] == 'reviewing' and rth('at1', 'water') == r, tv('at1', 'water'))
    status[r] = 'running'; look(); status[r] = 'failed'; acts[r] = [{'type': 'system_notice', 'text': 'Claude usage limit reached. This turn is paused until the 5-hour limit resets in 2h 0m.', 'updatedAt': now_iso()}, {'type': 'error', 'status': 'failed', 'title': 'Usage limit reached', 'text': 'x'}]; look()
    ok('one out of usage says when it is back', tv('at1', 'water')['state'] == 'stopped' and tv('at1', 'water').get('back', 0) > ms(), tv('at1', 'water'))
    merged('at1', 'beds', '1.0.2'); tune('at1', do='skip', key='water'); look()
    t = tv('at1', 'water')
    ok('left out, it goes on to its merge without a review', t['state'] == 'merging' and 'step' not in t and t['review'].get('skipped') is True and 'at' not in t['review'], t)
    status[mt] = 'running'; merged('at1', 'water', '1.0.3')
    ok('every review copy is gone by the last step', view('at1')['state'] == 'finishing' and not [b for b in branches() if b.endswith('-review')], branches())
    result('at1', 'finish.json', {'result': 'committed'}); look()
    ok('and the attack is over, its reports still said for the city', view('at1')['state'] == 'finished' and tv('at1', 'beds')['review']['tried'] == 'Dragged beds about.')
    ok('its merge conversation was left open while it ran', (mt, 'settle') not in settled, settled)
    look(2); ok('and over, its merge conversation settles by itself, once; a task\'s own waits for its tick', settled.count((mt, 'settle')) == 1 and not any(t in th.values() for t, _ in settled), settled)

    # ---------- the box while it runs, a review T3 will not start, and none at all ----------
    status.clear(); acts.clear(); th = attack('at2', [T('a', 'Compost'), T('b', 'Seeds'), T('c', 'Hoses'), T('d', 'Trellis')]); status.update({v: 'running' for v in th.values()}); look()
    n = len(starts()); built('at2', 'a', th, 'compost')
    ok('an attack without it goes as before: no review', tv('at2', 'a')['state'] == 'merging' and 'review' not in tv('at2', 'a') and 'review' not in view('at2') and len(starts()) == n + 1, view('at2'))
    mt = view('at2')['merge']['thread']; status[mt] = 'running'
    tune('at2', do='review', on=True); look(); REFUSE.write_text('start', encoding='utf-8'); built('at2', 'b', th, 'seeds')
    ok('ticked while it runs, the next to finish is reviewed; one T3 will not start waits, saying why, never merged unseen', view('at2')['review'] is True and tv('at2', 'b')['state'] == 'stopped' and tv('at2', 'b')['step'] == 'review' and 'Provider is not ready' in tv('at2', 'b')['why'], tv('at2', 'b'))
    REFUSE.unlink(); tune('at2', do='agent', key='review', provider='claudeAgent', model='claude-haiku-5-5', effort='low'); go('at2', 'b'); look()
    ok('Carry on starts it, on the model just picked', tv('at2', 'b')['state'] == 'reviewing' and opt(starts()[-1], '--model') == 'claude-haiku-5-5' and view('at2')['reviewer'] == {'model': 'claude-haiku-5-5', 'effort': 'low'}, starts()[-1]['args'])
    built('at2', 'c', th, 'hoses'); status[rth('at2', 'c')] = 'running'; status[rth('at2', 'b')] = 'interrupted'; later('at2', 'b'); look()
    tune('at2', do='review', on=False); look()
    ok('unticked, one that stopped goes on without it, and one at work is left to finish', tv('at2', 'b')['state'] == 'done' and tv('at2', 'c')['state'] == 'reviewing' and 'review' not in view('at2'), view('at2')['tasks'])
    tune('at2', do='skip', key='c'); look()
    ok('a press on one at work does nothing', tv('at2', 'c')['state'] == 'reviewing')

    REFUSE.write_text('closed', encoding='utf-8'); tune('at2', do='review', on=True); n = len(starts()); built('at2', 'd', th, 'trellis')
    ok('with T3 closing just then nothing is said, and it is asked again once T3 is back', tv('at2', 'd')['state'] == 'working' and 'step' not in tv('at2', 'd'), tv('at2', 'd'))
    REFUSE.unlink(); look(); ok('and then it is reviewed', tv('at2', 'd')['state'] == 'reviewing' and rth('at2', 'd'), tv('at2', 'd'))

    # ---------- letting go of one being reviewed, and stopping the attack ----------
    r = rth('at2', 'c'); let('at2', 'c'); look(2)
    t = tv('at2', 'c')
    ok('let go of, its review stops too, and its copy goes; its branch keeps the work', t['state'] == 'let' and t['work'] == 1 and r in stops and 'attack/20261226-c-review' not in branches() and 'attack/20261226-c' in branches(), (t, stops))
    r = rth('at2', 'd'); status[r] = 'running'; look()
    let('at2'); look(2)
    ok('the attack stopped: the review at work stops, and nothing of it is left', r in stops and 'attack/20261226-d-review' not in branches() and 'attack/20261226-d' in branches() and tv('at2', 'd')['state'] == 'let', (stops, branches()))
    mt = view('at2')['merge']['thread']; status[mt] = 'idle'; look(2)
    ok('a stopped one is done with its merge conversation too', view('at2')['state'] == 'finished' and (mt, 'settle') in settled, settled)
    # ---------- which are reviewed is picked, and everything together at the last step (Extra Review, Round 2, parts 2 and 12) ----------
    status.clear(); acts.clear(); bg.clear(); first = git(repo, 'rev-parse', 'HEAD')
    looks = lambda: json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8')).get('looks') or []
    lk = lambda aid, key: next((x for x in looks() if x['attack'] == aid and x['key'] == key), None)
    def said(aid, key, **d): result(aid, 'review-' + key + '.json', {'result': 'reviewed', 'tried': 'Tried it.', 'critical': [], 'rest': [], 'read': [], **d}); status[lk(aid, key)['thread']] = 'idle'; look()
    th = attack('at3', [{**T('e', 'Draw the fence'), 'look': False}, {**T('f', 'Open the gate'), 'look': False}], review=True, whole='wave', reviewer={'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'high'})
    status.update({v: 'running' for v in th.values()}); look()
    ok('the watcher says it can, and which tasks get no review', json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))['looking'] == 1 and sorted(view('at3')['unpicked']) == ['e', 'f'] and view('at3')['whole'] == 'wave', view('at3'))
    built('at3', 'e', th, 'fence')
    ok('one that was not picked merges without a review, though the attack has some', tv('at3', 'e')['state'] == 'merging' and 'review' not in tv('at3', 'e'), tv('at3', 'e'))
    mt = view('at3')['merge']['thread']; status[mt] = 'running'; tune('at3', do='look', key='f', on=True); look(); STORY = {'head': 'A gate with no hinge', 'text': ['It slides.']}; built('at3', 'f', th, 'gate', built=STORY)
    ok('picked while it runs, it is', view('at3')['unpicked'] == ['e'] and tv('at3', 'f')['state'] == 'reviewing', view('at3'))
    ok('its builder told how it was built: the reviewer is told where, to hold it against the code', str(rfile('at3', 'task-f.json')) in starts()[-1]['message'] and 'It slides' not in starts()[-1]['message'], starts()[-1]['message'])
    ok('one that gets no review is asked for no story', '"built"' not in told('e'))
    reviewed('at3', 'f', tried='Opened it.', critical=[], rest=[], built=STORY)
    ok('copied as it was, it is the builder\'s, checked', tv('at3', 'f')['review']['built'] == {**STORY, 'by': 'checked'}, tv('at3', 'f')['review'])
    merged('at3', 'e', '1.1.0')
    status[mt] = 'running'; n = len(starts()); merged('at3', 'f', '1.1.1')
    v, s = lk('at3', 'whole'), starts()[-1]
    ok('as the full tests begin, a second Claude looks at all of it together, on the model of the reviews', view('at3')['state'] == 'finishing' and len(starts()) == n + 1 and helper.made_by(s['message']) == 'look_prompt' and v['state'] == 'reviewing'
       and v['of'] == 'wave' and opt(s, '--model') == 'claude-opus-5-6', (v, s['args']))
    ok('in a copy of its own, told what changed since the wave began and each commit in it', first + '..' + git(repo, 'rev-parse', 'main') in s['message'] and '(1.1.0)' in s['message'] and '(1.1.1)' in s['message'] and opt(s, '--branch') in branches(), s['message'][:900])
    ok('and the one who tests pushes nothing yet', helper.made_by(to(mt)[-1]) == 'finish_prompt', to(mt)[-1])
    status[v['thread']] = 'running'; result('at3', 'finish.json', {'result': 'tested'}); status[mt] = 'idle'; n = len(to(mt)); look()
    ok('tested, the push waits for the review', view('at3')['state'] == 'finishing' and view('at3')['finish']['state'] == 'review' and len(to(mt)) == n, view('at3')['finish'])
    rfile('at3', 'review-whole.png').write_bytes(b'\x89PNG\r\n\x1a\n' + b'0' * 40)
    said('at3', 'whole', critical=[{'title': 'The gate opens into the fence', 'why': 'You cannot get in.'}], rest=[{'title': 'Paint the gate'}], built=STORY); look()
    v = lk('at3', 'whole')
    ok('a real problem goes to the merge conversation, which has the folder', helper.made_by(to(mt)[-1]) == 'look_fix_prompt' and len(to(mt)) == n + 1 and v['state'] == 'fixing' and view('at3')['finish']['state'] == 'fixing' and v['review']['picture'] == 'review-whole.png' and 'built' not in v['review'], (v, view('at3')['finish']))
    status[mt] = 'running'; look(); status[mt] = 'idle'; result('at3', 'fix-whole.json', {'result': 'fixed'}); look()
    ok('fixed with nothing committed is not fixed, and nothing is pushed', lk('at3', 'whole')['state'] == 'stopped' and len(to(mt)) == n + 1, lk('at3', 'whole'))
    go('at3', 'whole'); look()
    ok('Carry on goes on with the fix', helper.made_by(to(mt)[-1]) == 'look_fix_prompt' and helper.again(to(mt)[-1]) and lk('at3', 'whole')['state'] == 'fixing', lk('at3', 'whole'))
    (repo / 'gate.txt').write_text('opens outwards\n', encoding='utf-8'); commit(repo, 'The gate opens outwards (1.1.2)'); status[mt] = 'running'; look(); status[mt] = 'idle'; result('at3', 'fix-whole.json', {'result': 'fixed'}); look()
    v = lk('at3', 'whole')
    ok('fixed as one more commit, and only then is the push asked for', v['state'] == 'done' and v['review'].get('fixedAt') and helper.made_by(to(mt)[-1]) == 'push_prompt' and not [b for b in branches() if 'review-' in b], (v, branches()))
    status[mt] = 'running'; look(); status[mt] = 'idle'; result('at3', 'finish.json', {'result': 'committed'}); look(2)
    ok('and the attack is over, its review kept for the city and its conversation settled', view('at3')['state'] == 'finished' and lk('at3', 'whole')['review']['rest'] == [{'title': 'Paint the gate'}] and (v['thread'], 'settle') in settled, view('at3')['finish'])

    th = attack('at4', [{**T('g', 'Plant a hedge'), 'look': False}], review=True, whole='final', since='at3'); status.update({v: 'running' for v in th.values()}); look(); built('at4', 'g', th, 'hedge', built=STORY)
    mt = view('at4')['merge']['thread']; status[mt] = 'running'; merged('at4', 'g', '1.2.0'); v = lk('at4', 'whole')
    ok('the final result is looked at from where the first wave began', first + '..' in starts()[-1]['message'] and '(1.1.0)' in starts()[-1]['message'] and v['of'] == 'final', starts()[-1]['message'][:700])
    status[v['thread']] = 'running'; look(); status[v['thread']] = 'failed'; runs = local / 'Nullovation City' / 't3-looks.json'
    d = json.loads(runs.read_text(encoding='utf-8')); d['looks'][v['id']]['went'] -= 60000; d['looks'][v['id']].pop('asked', None); runs.write_text(json.dumps(d), encoding='utf-8'); look()
    ok('one that stops says why, and the push waits', lk('at4', 'whole')['state'] == 'stopped' and lk('at4', 'whole')['why'] and view('at4')['state'] == 'finishing', lk('at4', 'whole'))
    result('at4', 'finish.json', {'result': 'tested'}); status[mt] = 'idle'; tune('at4', do='skip', key='whole'); look()
    ok('left out, it goes on to the push', lk('at4', 'whole')['state'] == 'let' and helper.made_by(to(mt)[-1]) == 'push_prompt', lk('at4', 'whole'))
    result('at4', 'finish.json', {'result': 'committed'}); look()

    # ---------- Review it, on a merged task and on what waits to be committed (part 14) ----------
    def by_hand(name, of, key, **more):
        ident = write('attack', 't3-look', {'look': name, 'of': of, 'attack': more.pop('attack', name), 'key': key, 'title': 'Plant a hedge', 'project': 'Garden planner', 'folder': str(repo), 'ask': ASK, **more})
        helper('open', 'nullovation-t3:attack/' + ident); return json.loads((claude / 't3' / (ident + '.done.json')).read_text(encoding='utf-8'))
    hedge, n = tv('at4', 'g')['commit'], len(starts())
    got = by_hand('hand1', 'task', 'g', attack='at4'); look(); m = starts()[-1]['message']
    ok('a merged task is reviewed when he asks: its own commit, in a copy of its own, and what it asked', got['ok'] and got['thread'] == lk('at4', 'g')['thread'] and len(starts()) == n + 1 and helper.made_by(m) == 'look_prompt'
       and git(repo, 'rev-parse', hedge + '^') + '..' + hedge in m and '> Beds sit on a grid.' in m, (got, m[:600]))
    ok('asked for twice, it is one review', not by_hand('hand2', 'task', 'g', attack='at4')['ok'] and len(starts()) == n + 1)
    n = len(sends()); said('at4', 'g', critical=[{'title': 'The hedge eats the path'}], built={**STORY, 'text': ['It swings.']})
    ok('a story the reviewer changed says it was put right', lk('at4', 'g')['review']['built'] == {'head': STORY['head'], 'text': ['It swings.'], 'by': 'righted'}, lk('at4', 'g')['review'])
    ok('the attack being over, what it found comes to him: nothing starts by itself', lk('at4', 'g')['state'] == 'done' and lk('at4', 'g')['review']['critical'] and not lk('at4', 'g')['review'].get('fixedAt') and len(sends()) == n, lk('at4', 'g'))

    (repo / 'pond.txt').write_text('a pond\n', encoding='utf-8'); (repo / 'mine.txt').write_text('not part of it\n', encoding='utf-8'); edit(repo, 'nine', 'nine and a half'); git(repo, 'add', 'mine.txt')
    before = (git(repo, 'status', '--porcelain'), git(repo, 'rev-parse', 'HEAD'), git(repo, 'diff', '--cached', '--name-only')); status['mcp:own'] = 'running'
    got = by_hand('hand3', 'commit', 'c1', files=['pond.txt', 'app.txt'], fixer='mcp:own'); look(); s = starts()[-1]
    copied = trees / opt(s, '--branch').replace('/', '-') if got['ok'] else None
    ok('work that waits to be committed is reviewed as it stands, and only its own files', got['ok'] and (copied / 'pond.txt').exists() and 'nine and a half' in (copied / 'app.txt').read_text(encoding='utf-8') and not (copied / 'mine.txt').exists(), got)
    ok('the folder, its branch and what is staged there stay as they were', (git(repo, 'status', '--porcelain'), git(repo, 'rev-parse', 'HEAD'), git(repo, 'diff', '--cached', '--name-only')) == before, before)
    said('hand3', 'c1', critical=[{'title': 'The pond has no water'}])
    ok('what it found waits for the one who built it to end its turn', lk('hand3', 'c1')['state'] == 'fix' and not to('mcp:own'), lk('hand3', 'c1'))
    status['mcp:own'] = 'idle'; look(); ok('and then goes to them', helper.made_by(to('mcp:own')[-1]) == 'look_fix_prompt' and lk('hand3', 'c1')['state'] == 'fixing', lk('hand3', 'c1'))
    status['mcp:own'] = 'running'; look(); status['mcp:own'] = 'idle'; result('hand3', 'fix-c1.json', {'result': 'fixed'}); look(2)
    ok('fixed, it is over, its copy gone and its builder\'s conversation left alone', lk('hand3', 'c1')['state'] == 'done' and lk('hand3', 'c1')['review']['fixedAt'] and not [b for b in branches() if 'review-' in b] and ('mcp:own', 'settle') not in settled, branches())
    ok('with none of its files left to commit it says so', not by_hand('hand4', 'commit', 'c1', files=['gone.txt'])['ok'])
    git(repo, 'reset', '-q', '--hard'); (repo / 'pond.txt').unlink()

    # a review asked for while the attack runs holds its push, and what it finds is fixed before the next merge
    th = attack('at5', [T('h', 'A bird bath'), T('i', 'A bench')]); status.update({v: 'running' for v in th.values()}); look(); built('at5', 'h', th, 'bath'); mt = view('at5')['merge']['thread']; status[mt] = 'running'; merged('at5', 'h', '1.3.0')
    by_hand('hand5', 'task', 'h', attack='at5'); look(); said('at5', 'h', critical=[{'title': 'Birds drown in it', 'why': 'It is too deep.'}]); look()
    ok('in an attack that runs, the merge conversation fixes what it found', helper.made_by(to(mt)[-1]) == 'look_fix_prompt' and lk('at5', 'h')['state'] == 'fixing', lk('at5', 'h'))
    n = len(to(mt)); status[mt] = 'running'; built('at5', 'i', th, 'bench'); look()
    ok('and the next merge waits for that', tv('at5', 'i')['state'] == 'done' and len(to(mt)) == n, view('at5'))
    (repo / 'bath.txt').write_text('shallow\n', encoding='utf-8'); commit(repo, 'A shallow bath (1.3.1)'); status[mt] = 'idle'; result('at5', 'fix-h.json', {'result': 'fixed'}); look(2)
    ok('then it goes on', lk('at5', 'h')['state'] == 'done' and tv('at5', 'i')['state'] == 'merging', view('at5')['tasks'])
    let('at5'); look(2)

    # ---------- the skill says the same ----------
    skill = ROOT / '.claude' / 'skills' / 'nullovation-city'; text = (skill / 'references' / 'review.md').read_text(encoding='utf-8'); import re
    ex = json.loads(re.search(r'```json\n(\{ "result": "reviewed".*?)```', text, re.S).group(1)); asked = next(c['message'] for c in starts() if helper.made_by(c['message']) == 'review_prompt')
    ok('the skill\'s review file asks for what the watcher reads, and as many of each', set(ex) == {'result', 'tried', 'critical', 'rest', 'built'} and all('"' + k + '"' in asked for k in ex) and 'At most 8' in text and 'at most 8.' in asked)
    ok('how it was built is written the same in the builder\'s file, the reviewer\'s and the watcher\'s words', all('"' + k + '"' in asked and '"' + k + '"' in (skill / 'references' / 'attack.md').read_text(encoding='utf-8') for k in ex['built']))
    ok('it is read for a review alone, and the attack file says how what it found is fixed', '# Attack review:' in (skill / 'SKILL.md').read_text(encoding='utf-8'))
finally:
    httpd.shutdown()
    subprocess.run(['git', '-C', str(repo), 'worktree', 'prune'], capture_output=True)
    shutil.rmtree(work, ignore_errors=True)
print('no console errors (this pass has no browser)')
