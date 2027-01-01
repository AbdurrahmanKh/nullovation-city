"""The city's secretary on the PC (The Secretary, Round 1, A2 and C1): a talk with it runs in one folder of its own, outside
every project, which the helper makes with what the secretary is there for and a rule that keeps it out of his mail, and
which T3 gets as a project of its own, also where a project of T3's holds the folder above it. The send says only that it
is for the secretary, never a folder. Then the key from any window: held by the watcher, told to the city, its window
brought to the front or the installed city started. Against a T3 and a desktop held in memory; nothing reaches the real ones."""
import importlib.util, json, os, pathlib, sys, time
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
if sys.platform == 'win32':
    real = S.Desktop()
    ok('on Windows the key left of 1 is found by its place', real.u.MapVirtualKeyW(real.CODE, 1) > 0)
    ok('and the windows are read', all(isinstance(t, str) for _, t in real.windows()))

# ---------- taken out again ----------
S.registry = S.run_at_signin = lambda *a: None                    # never the PC's own registry
S.uninstall()
ok('taking the setup out takes its words and its rule out too', not (HERE / 'CLAUDE.md').exists() and not (HERE / '.claude' / 'settings.json').exists())
ok('the sign-ins are let go of', not [v for v in t3.sessions.values() if v['label'].startswith(S.ORGANIZE_LABEL)])
print('no console errors')
