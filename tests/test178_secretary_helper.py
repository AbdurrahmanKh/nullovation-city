"""The city's secretary on the PC (The Secretary, Round 1, A2 and C1): a talk with it runs in one folder of its own, outside
every project, which the helper makes with what the secretary is there for and a rule that keeps it out of his mail, and
which T3 gets as a project of its own, also where a project of T3's holds the folder above it. The send says only that it
is for the secretary, never a folder. Then what she knows of the city (his task "Let Proxima read the knowledge of Nullovation
City"): the knowledge kept in her folder from the city's repository on GitHub, only what changed fetched, and the watcher's word on
when it last came in (his task "Say when what Proxima knows is out of date"). Then the key from
any window: held by the watcher, told to the city, its window brought to the front or the installed city started. Against a T3,
a GitHub and a desktop held in memory; nothing reaches the real ones."""
import importlib.util, io, json, os, pathlib, shutil, sys, time, urllib.error
from testkit import ROOT, Helper, work_dir
from fake_t3 import FakeT3

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

t3 = FakeT3(work_dir(prefix='nc-secretary-'))
os.environ.clear(); os.environ.update(t3.env)                     # this process lives in the made-up home from here on
spec = importlib.util.spec_from_file_location('nc_t3', ROOT / 'src' / 'setup' / 'nullovation-t3-links.py')
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
assert S.home() == t3.home and S.local_dir().is_relative_to(t3.work) and S.t3_home() == t3.t3home, 'the setup must not see the real home'
SUB = t3.claude / 't3'
ms = lambda: int(time.time() * 1000)
helper = Helper(t3.env)
HERE = S.local_dir() / 'secretary'
t3.projects.append({'id': 'p-home', 'workspaceRoot': str(t3.work)})      # as on his PC: a project of T3's holds the folder hers is in
N = 0
def send(**o):
    """A talk with the secretary as the city sends it; what the helper answered, and the command T3 got."""
    global N
    N += 1
    ident, had = 'secretary-%04d' % N, len(t3.cli)
    (SUB / f'send-{ident}.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-send', 'version': 1, 'id': ident, 'at': ms(), 'project': '', 'title': 'Mention setups', 'secretary': True,
        'message': 'Secretary: Proxima Pace, Productivity Inspector\n\nI can not mention setups.', 'provider': 'claudeAgent', 'model': 'claude-sonnet-5-6', 'effort': 'medium', **o}), encoding='utf-8')
    helper('open', 'nullovation-t3:send/' + ident)
    f = SUB / f'{ident}.done.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None, t3.cli[had:]
starts = lambda cli: [c for c in cli if c['args'][:2] == ['thread', 'start']]
adds = lambda cli: [c['args'] for c in cli if c['args'][:2] == ['project', 'add']]

# ---------- her first talk: the folder, its words, its rule, its project ----------
a, cli = send()
ok('a talk with the secretary starts', a and a['ok'] is True and a['thread'] in t3.threads, a)
ok('in a folder of its own beside the helper, outside the Claude folder and every building\'s', HERE.is_dir() and t3.claude not in HERE.parents and t3.garden not in HERE.parents)
mine = [p for p in t3.projects if pathlib.Path(p['workspaceRoot']) == HERE]
ok('T3 gets that folder as a project of its own, with a name', len(mine) == 1 and mine[0].get('title'), t3.projects)
st = starts(cli)
ok('the talk runs in it, named by its id, though another project holds the folder above', len(st) == 1 and st[0]['args'][2] == mine[0]['id'] and t3.threads[a['thread']]['project'] == mine[0]['id'], st and st[0]['args'])
ok('with the words the city wrote, on the model and effort picked', st[0]['stdin'].startswith('Secretary: Proxima Pace') and st[0]['args'][st[0]['args'].index('--model') + 1] == 'claude-sonnet-5-6' and 'effort=medium' in st[0]['args'])
said = (HERE / 'CLAUDE.md').read_text(encoding='utf-8')
ok('what it is there for is in its folder: the city as it is now, and the line that hands over', str(t3.claude / 'city' / 'summary.json') in said and S.HAND_TO in said)
ok('no dash a build would refuse', '\u2014' not in said and '\u2013' not in said)
deny = json.loads((HERE / '.claude' / 'settings.json').read_text(encoding='utf-8'))['permissions']['deny']
import fnmatch
mail = ['mcp__claude_ai_Gmail__send_message', 'mcp__claude_ai_Gmail__trash_thread', 'mcp__claude_ai_Gmail__search_threads', 'mcp__claude_ai_Microsoft_365__outlook_send_mail', 'mcp__claude_ai_Microsoft_365__outlook_email_search',
        'mcp__claude_ai_Microsoft_365__outlook_batch_delete_messages', 'mcp__claude_ai_Microsoft_365__outlook_send_draft', 'mcp__claude_ai_Microsoft_365__outlook_trash_thread']
ok('its rule keeps it out of both mailboxes, to read, to send and to delete', all(any(fnmatch.fnmatchcase(t, d) for d in deny) for t in mail), deny)
ok('and out of nothing else', not any(fnmatch.fnmatchcase(t, d) for d in deny for t in ('Bash', 'Read', 'WebSearch', 'mcp__claude_ai_Microsoft_365__outlook_calendar_search', 'mcp__t3-code__t3_thread_list')), deny)

# ---------- the next ones ----------
b, cli = send(title='Something else')
ok('the next talk is a conversation of its own in the same folder, added to T3 once', b['ok'] and b['thread'] != a['thread'] and not adds(cli) and starts(cli)[0]['args'][2] == mine[0]['id'], [c['args'][:3] for c in cli])
was = (HERE / 'CLAUDE.md').stat().st_mtime_ns
send()
ok('its words are not written again while they are the same', (HERE / 'CLAUDE.md').stat().st_mtime_ns == was)
(HERE / 'CLAUDE.md').write_text('Something older.', encoding='utf-8')
send()
ok('and an older version is brought up to date', (HERE / 'CLAUDE.md').read_text(encoding='utf-8') == said)
t3.projects.remove(mine[0])
c, cli = send()
ok('taken out of T3, its project comes back with the next talk', c['ok'] and len(adds(cli)) == 1 and sum(pathlib.Path(p['workspaceRoot']) == HERE for p in t3.projects) == 1, adds(cli))
d, cli = send(folder='C:\\Windows')
ok('a folder in the send says nothing: the helper knows the secretary\'s', d['ok'] and starts(cli)[0]['args'][2] == [p['id'] for p in t3.projects if pathlib.Path(p['workspaceRoot']) == HERE][0], starts(cli)[0]['args'])
r, cli = send(thread=a['thread'], action='reply', mode='auto', message='And the links too', provider='', model='', effort='')
ok('a reply goes into its conversation, as any does', r['ok'] and r.get('continued') and r['thread'] == a['thread'] and not starts(cli), r)
pic = SUB / 'files' / 'f-secretary-one.png'
pic.parent.mkdir(exist_ok=True); pic.write_bytes(b'\x89PNG\r\n\x1a\n' + b'0' * 40)
p, cli = send(files=[{'name': 'image.png', 'file': pic.name}])
ok('a talk that begins with a picture runs there too', p['ok'] and p.get('files') == 1 and pathlib.Path({q['id']: q for q in t3.projects}[t3.threads[p['thread']]['project']]['workspaceRoot']) == HERE, p)

# ---------- what stops it ----------
t3.close(); x, cli = send(); t3.open()
ok('with T3 closed nothing is sent, and the city is told', x['ok'] is False and x.get('down') is True and not starts(cli), x)
t3.projects[:] = [q for q in t3.projects if pathlib.Path(q['workspaceRoot']) != HERE]
t3.refuse['add'] = 'The folder is not allowed.'; x, cli = send(); del t3.refuse['add']
ok('where T3 takes no project for it, it never runs in the one above', x['ok'] is False and x['error'] and not starts(cli), x)

# ---------- at its hour ----------
send(later={'kind': 'at', 'at': ms() + 60000, 'pid': 'secretary', 'ask': 'Tomorrow'})
waits = S.read_later()['waits']
ok('a talk for later waits with the watcher', len(waits) == 1 and waits[0]['send'].get('secretary') is True and waits[0].get('pid') == 'secretary', waits)
S.keep_later(lambda d: d['waits'][0]['when'].update(at=ms() - 1000))
w = S.Watcher(t3.claude, True); had = len(t3.cli); w.look()
ok('and starts in the secretary\'s folder when it is due', len(starts(t3.cli[had:])) == 1 and not S.read_later()['waits'] and pathlib.Path({q['id']: q for q in t3.projects}[starts(t3.cli[had:])[0]['args'][2]]['workspaceRoot']) == HERE, [c['args'][:3] for c in t3.cli[had:]])

# ---------- what she knows of the city ----------
real = {S.KNOWN_SHORT, *(f'{S.KNOWN}/{f.name}' for f in (ROOT / S.KNOWN).glob('*'))}
ok('the knowledge is where the helper looks for it, each topic a name and a size it takes', all((ROOT / p).is_file() and S.KNOWN_NAME.match(p.rsplit('/', 1)[1]) and (ROOT / p).stat().st_size < S.KNOWN_MAX for p in real) and len(real) > 30,
   [p for p in real if not (ROOT / p).is_file() or not S.KNOWN_NAME.match(p.rsplit('/', 1)[1])])
ok('her words name both, and say whose the questions on the city are', S.KNOWN_SHORT in said and S.KNOWN + '/' in said)
ok('one look alone asks GitHub nothing', not (HERE / 'docs').exists())
hub = {S.KNOWN_SHORT: b'# What holds everywhere\n', S.KNOWN + '/t3.md': b'# T3\n', S.KNOWN + '/send.md': '# Send: \u0645\u0631\u062d\u0628\u0627\n'.encode(), 'docs/attack-plan.md': b'# A plan\n'}      # the repository on main
given, asks, down, cut = {}, [], [], [-1]                          # an older file GitHub still hands out; what was asked; why it cannot be, and after how many files
def github(url):
    """The city's repository as GitHub answers: a folder's list, or a file."""
    asks.append(url)
    if down and len(files()) > cut[0]: raise down[0]
    if url.startswith(S.KNOWN_LIST):
        folder = url[len(S.KNOWN_LIST):].split('?')[0]
        return json.dumps([{'name': p.rsplit('/', 1)[1], 'type': 'file', 'sha': S.git_id(b)} for p, b in hub.items() if p.rsplit('/', 1)[0] == folder] + ([{'name': 'knowledge', 'type': 'dir', 'sha': 'x'}] if folder == 'docs' else [])).encode()
    path = url[len(S.KNOWN_FROM):]
    return given.get(path, hub[path])
S.fetch_known = github
here = lambda: {f.relative_to(HERE).as_posix(): f.read_bytes() for f in (HERE / 'docs').rglob('*') if f.is_file()}
mine = lambda: {p: b for p, b in hub.items() if p != 'docs/attack-plan.md'}
files = lambda: [u[len(S.KNOWN_FROM):] for u in asks if u.startswith(S.KNOWN_FROM)]
know = S.Knowledge()
state, HOUR = know.state, 3600_000
def aged(h):
    """As if it had last come in h hours ago."""
    f = HERE / S.KNOWN_SHORT; t = time.time() - h * 3600; os.utime(f, (t, t))
ok('before any look nothing has come in, and nothing failed', state() == {'at': 0, 'failed': 0, 'off': False}, state())
down.append(OSError('no network')); know.turn()
ok('a PC that never reached GitHub says so', state() == {'at': 0, 'failed': 1, 'off': True}, state())
cut[0] = 1; asks.clear(); know.turn()
ok('and one cut off halfway has not had it whole', here() and state()['at'] == 0 and state()['failed'] == 2, (sorted(here()), state()))
shutil.rmtree(HERE / 'docs'); down.clear(); cut[0] = -1; asks.clear()
ok('the knowledge comes into her folder whole, at its own paths, and nothing else of the repository', know.turn() is True and here() == mine(), sorted(here()))
ok('asked for at the city\'s own repository only', all(u.startswith((S.KNOWN_LIST, S.KNOWN_FROM)) and 'AbdurrahmanKh/nullovation-city' in u for u in asks), asks)
ok('a file\'s id is the one git gives it', S.git_id(b'hello\n') == 'ce013625030ba8dba906f756967f9e9ca394464a')
ok('the watcher can say when it came in', abs(ms() - state()['at']) < 5000 and state()['failed'] == 0, state())
aged(3); asks.clear(); know.turn()
ok('with nothing new, no file is fetched again', not files() and len(asks) == 2, asks)
ok('and what she has is as new as that look', abs(ms() - state()['at']) < 5000, state())
aged(3)
hub[S.KNOWN + '/t3.md'] = b'# T3, and its models\n'; hub[S.KNOWN + '/news.md'] = b'# News\n'; del hub[S.KNOWN + '/send.md']
asks.clear(); know.turn()
ok('a topic changed, one new and one gone: two fetched, one taken out', sorted(files()) == [S.KNOWN + '/news.md', S.KNOWN + '/t3.md'] and here() == mine(), (files(), sorted(here())))
was, given[S.KNOWN + '/t3.md'] = here(), hub[S.KNOWN + '/t3.md']
hub[S.KNOWN + '/t3.md'] = b'# T3, newer\n'
ok('an older file GitHub still hands out is not taken for the new one, and the look is made again sooner', know.turn() is False and here() == was and know.said, know.said)
ok('which was no word on what she had, and GitHub did answer', state()['failed'] == 1 and state()['off'] is False, state())
given.clear()
ok('and the new one comes at the next look', know.turn() is True and here() == mine() and not know.said)
down.append(OSError('no network')); hub[S.KNOWN + '/news.md'] = b'# News, newer\n'; was = here(); aged(3)
ok('with GitHub out of reach what she knew stays', know.turn() is False and here() == was)
know.turn(); know.turn(); s = state()
ok('and the watcher says since when, how many looks failed, and that GitHub gave no answer', abs(ms() - s['at'] - 3 * HOUR) < 5000 and s['failed'] == 3 and s['off'] is True, s)
down[0] = urllib.error.HTTPError('https://api.github.com', 403, 'rate limit exceeded', {}, io.BytesIO()); know.turn()
ok('a GitHub that answers with a no was reached', state()['failed'] == 4 and state()['off'] is False, state())
down.clear(); held, hub = dict(hub), {'docs/attack-plan.md': b'# A plan\n'}
ok('and where GitHub lists none of it, too', know.turn() is False and here() == was)
hub = held; know.turn()
ok('once it comes in again nothing is said to have failed', state()['failed'] == 0 and abs(ms() - state()['at']) < 5000 and here() == mine(), state())
known = [S.KNOWN + '/news.md']
S.fetch_known = lambda url: json.dumps([{'name': n, 'type': 'file', 'sha': S.git_id(b'# Odd\n')} for n in ('../CLAUDE.md', '..\\..\\x.md', 'x.py', 'CLAUDE.md')] + [{'name': p.rsplit('/', 1)[1], 'type': 'file', 'sha': S.git_id(hub[p])} for p in ([S.KNOWN_SHORT] if url.startswith(S.KNOWN_LIST + 'docs?') else known)]).encode() if url.startswith(S.KNOWN_LIST) else hub.get(url[len(S.KNOWN_FROM):], b'# Odd\n')
know.turn()
ok('a name that is no topic\'s is never written', sorted(here()) == sorted([S.KNOWN_SHORT, *known]) and (HERE / 'CLAUDE.md').read_text(encoding='utf-8') == said, sorted(here()))

began, look = [], S.Watcher.look
S.Knowledge.start, S.CallKey.start = (lambda self: began.append('knowledge')), (lambda self: began.append('key'))
S.Watcher.look = lambda self: (S.local_dir() / 't3-watch.stop').write_text('stop', encoding='utf-8') and 1      # the watcher as it runs on the PC, for one look
quiet = os.environ.pop('NULLOVATION_QUIET'); S.watch(); os.environ['NULLOVATION_QUIET'] = quiet
S.Watcher.look = look
ok('the watcher keeps it from the moment it runs, whether or not it was ever asked', began.count('knowledge') == 1, began)

# ---------- the key, from any window ----------
watch = lambda: json.loads((SUB / 'watch.json').read_text(encoding='utf-8'))
call = lambda: json.loads((SUB / 'call.json').read_text(encoding='utf-8')) if (SUB / 'call.json').exists() else None
ok('the watcher says where the secretary\'s conversations run', pathlib.Path(watch()['secretary']['folder']) == HERE, watch().get('secretary'))
ok('one look alone holds no key', watch()['secretary']['key'] == '')
class Desk:
    """A desktop: its windows, the one in front, and how often the key is pressed before Windows ends the wait."""
    def __init__(self, windows=(), at=None, free=True, presses=1): self.list, self.at, self.free, self.left, self.shown, self.started, self.holds = list(windows), at, free, presses, [], [], 0
    def __call__(self): return self
    def hold(self): self.holds += 1; return self.free
    def pressed(self): self.left -= 1; return self.left >= 0
    def windows(self): return self.list
    def front(self): return self.at
    def show(self, h): self.shown.append(h)
    def start(self, path): self.started.append(pathlib.Path(path))
def press(desk):
    if (SUB / 'call.json').exists(): (SUB / 'call.json').unlink()
    k = S.CallKey(t3.claude, desk); k.turn()
    return k, call()
k, c = press(Desk([(7, 'T3 Code'), (5, 'Nullovation City'), (6, 'Decision Wizard')], at=7))
ok('pressed in another program, the city hears of it', c and c['kind'] == 't3-call' and abs(ms() - c['at']) < 5000 and c['front'] is False, c)
ok('it names nothing to say', set(c) == {'app', 'kind', 'version', 'at', 'front'}, c)
ok('and its window comes to the front, no other', k.desktop.shown == [5] and not k.desktop.started, k.desktop.shown)
k, c = press(Desk([(5, '(2) Nullovation City'), (7, 'T3 Code')], at=5))
ok('with the city in front already nothing moves, and it says so', c['front'] is True and not k.desktop.shown and not k.desktop.started, c)
for title, mine in (('Nullovation City - Google Chrome', True), ('(3) Nullovation City - Google Chrome', True), ('Nullovation City - (1) Nullovation City', True), ('Nullovation City and 2 more pages - Personal - Microsoft\u200b Edge', True),
                    ('Nullovation City - Claude - Google Chrome', False), ('nullovation-city - Visual Studio Code', False), ('Nullovation City data', False), ('Decision Wizard', False)):
    k, _ = press(Desk([(9, title)], at=1))
    ok(('a window titled ' if mine else 'never one titled ') + title.replace('\u200b', ''), (k.desktop.shown == [9]) is mine, k.desktop.shown)
os.environ['APPDATA'] = str(t3.work / 'roaming')
menu = t3.work / 'roaming' / 'Microsoft' / 'Windows' / 'Start Menu' / 'Programs' / 'Chrome Apps'
k, c = press(Desk([(7, 'T3 Code')], at=7))
ok('with no window of the city and no installed city, nothing starts', c and not k.desktop.shown and not k.desktop.started)
menu.mkdir(parents=True); (menu / 'Nullovation City.lnk').write_bytes(b'')
k, c = press(Desk([(7, 'T3 Code')], at=7))
ok('with no window of it open, the installed city starts', k.desktop.started == [menu / 'Nullovation City.lnk'] and not k.desktop.shown, k.desktop.started)
k, c = press(Desk([(5, 'Nullovation City')], at=7, free=False))
ok('a key another program has is said, and nothing is answered', k.state == 'taken' and c is None and not k.desktop.shown, (k.state, c))
k = S.CallKey(t3.claude, Desk(presses=3)); k.turn()
ok('it is held for as long as the watcher runs', k.state == 'held' and k.desktop.holds == 1 and k.desktop.left == -1, (k.state, k.desktop.left))
def broken(): raise OSError('no desktop')
k = S.CallKey(t3.claude, broken); k.turn()
ok('a PC with no desktop holds none, and the watcher goes on', k.state == '')
w.call.state = 'held'; w.look()
ok('the city is told that the key is held', watch()['secretary']['key'] == 'held', watch()['secretary'])
ok('and when what she knows last came in', watch()['secretary']['knows'] == S.Knowledge().state() and watch()['secretary']['knows']['at'] > 0, watch()['secretary'])
if sys.platform == 'win32':
    real = S.Desktop()
    ok('on Windows the key left of 1 is found by its place', real.u.MapVirtualKeyW(real.CODE, 1) > 0)
    ok('and the windows are read', all(isinstance(t, str) for _, t in real.windows()))

# ---------- taken out again ----------
S.registry = S.run_at_signin = lambda *a: None                    # never the PC's own registry
S.uninstall()
ok('taking the setup out takes its words, its rule and what she knew out too', not (HERE / 'CLAUDE.md').exists() and not (HERE / '.claude' / 'settings.json').exists() and not (HERE / 'docs').exists())
ok('the sign-ins are let go of', not [v for v in t3.sessions.values() if v['label'].startswith(S.ORGANIZE_LABEL)])
print('no console errors')
