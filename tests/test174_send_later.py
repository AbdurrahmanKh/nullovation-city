"""Pass 174: a message that waits for its hour, on T3's side (his task "send the prompt after a time"; Send Later, Round 1).
The helper puts a send that says when aside in AppData; the watcher sends it once at its hour, or once the attack in that
folder is over: as the next turn of a busy conversation, never while Claude waits for an answer there, and as soon as T3
opens when it was closed. What could not go stays and says why. The city's asks name a message and nothing to say. Against
a T3 held in memory (fake_t3.py), the setup's own code run here, never the watcher on this PC."""
import importlib.util, json, os, time
from testkit import Helper, ROOT, work_dir
from fake_t3 import FakeT3

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
t3 = FakeT3(work_dir(prefix='nc-later-'))
os.environ.clear(); os.environ.update(t3.env)                     # this process lives in the made-up home from here on
spec = importlib.util.spec_from_file_location('nc_t3', SETUP)
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
assert S.home() == t3.home and S.local_dir().is_relative_to(t3.work) and S.t3_home() == t3.t3home, 'the setup must not see the real home'
SUB = t3.claude / 't3'; (SUB / 'files').mkdir()
KEPT = S.local_dir() / 't3-later.json'
ms = lambda: int(time.time() * 1000)
run = Helper(t3.env)
def send(ident, later, **o):
    d = {'app': 'nullovation-city', 'kind': 't3-send', 'version': 1, 'id': ident, 'at': ms(), 'project': 'Garden planner', 'folder': str(t3.garden), 'title': 'Beds', 'later': later, **o}
    (SUB / ('send-' + ident + '.json')).write_text(json.dumps(d), encoding='utf-8')
    run('open', 'nullovation-t3:send/' + ident)
    f = SUB / (ident + '.done.json')
    got = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    f.unlink(missing_ok=True)
    return got
reply = lambda ident, tid, text, when, **o: send(ident, {'pid': 'p1', **when}, action='reply', mode='auto', thread=tid, message=text, **o)
at = lambda mins: {'kind': 'at', 'at': ms() + int(mins * 60000)}
N = 0
def ask(do, mid, ago=0, **o):
    global N
    N += 1
    (SUB / ('later-ask-%04d.json' % N)).write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-later-ask', 'version': 1, 'id': 'ask-%04d' % N, 'at': ms() - ago + N, 'do': do, 'message': mid, **o}), encoding='utf-8')
def due(mid, mins=0):
    """Its hour comes, or came that many minutes ago."""
    def change(d):
        for x in d['waits']:
            if x['id'] == mid: x['when']['at'] = ms() - int(mins * 60000)
    S.keep_later(change)
w = S.Watcher(t3.claude, True)
def look():
    w.look()
    return json.loads((SUB / 'watch.json').read_text(encoding='utf-8'))
waits = lambda d: [x['id'] for x in d.get('later', [])]
one = lambda d, mid: next((x for x in d.get('later', []) if x['id'] == mid), {})
went = lambda d, mid: next((x for x in d.get('laterSent', []) if x['id'] == mid), {})
words = lambda tid: [i.get('text') for i in t3.threads[tid]['items']]

# ---------- put aside ----------
for tid in ('mcp:idle', 'mcp:busy', 'mcp:asks'): t3.thread(tid)
t3.turn('mcp:busy'); t3.turn('mcp:asks')
a = reply('later0001', 'mcp:idle', 'Water the beds', {**at(60), 'tid': 't1'})
ok('a reply for later is put aside, and T3 hears nothing of it', a.get('ok') and a.get('later') == 'later0001' and not t3.cli and not words('mcp:idle'), (a, t3.cli))
ok('it is kept in AppData, and its send is gone from the Claude folder', KEPT.exists() and not [f.name for f in SUB.rglob('*') if f.is_file() and 'Water the beds' in f.read_text(encoding='utf-8', errors='replace')])
d = look(); x = one(d, 'later0001')
ok('the watcher says it waits, for which building, task and conversation, and when', d.get('sendsLater') == 1 and [x.get(k) for k in ('pid', 'tid', 'thread', 'text')] == ['p1', 't1', 'mcp:idle', 'Water the beds'] and x['when']['kind'] == 'at', x)
ok('and sends nothing before its hour', not words('mcp:idle'))
bad = [reply('later0002', 'mcp:idle', 'x', {'kind': 'at', 'at': ms() - 3600000}), reply('later0003', 'mcp:idle', 'x', {'kind': 'soon'}), reply('later0004', 'mcp:idle', 'x', {'kind': 'attack', 'folder': 'Garden'}), reply('later0005', 'mcp:idle', 'x', at(60 * 24 * 500)),
       send('later0006', {'pid': 'p1', **at(5)}, action='answer', thread='mcp:asks', request='req-1', answers={'q1': 'Loam'})]
ok('an hour that is over, one no one knows and an answer to a question are turned down', all(b.get('ok') is False and b.get('error') for b in bad) and waits(look()) == ['later0001'], bad)
t3.close()
a = reply('later0007', 'mcp:busy', 'Then the path', at(30)); d = look()
ok('with T3 closed it is put aside all the same, and listed', a.get('ok') and waits(d) == ['later0001', 'later0007'] and d['running'] is False, (a, d))
t3.open()

# ---------- at its hour ----------
due('later0001'); d = look()
ok('at its hour it goes, once, and the conversation is at work on it', words('mcp:idle') == ['Water the beds'] and waits(d) == ['later0007'] and went(d, 'later0001').get('thread') == 'mcp:idle' and 'late' not in went(d, 'later0001'), (words('mcp:idle'), d.get('laterSent')))
ok('with T3\'s own id for the message it made', went(d, 'later0001').get('message') == t3.threads['mcp:idle']['items'][-1]['messageId'], went(d, 'later0001'))
look(); look()
ok('and never again', words('mcp:idle') == ['Water the beds'])
due('later0007'); look()
ok('a busy conversation takes it as its next turn, its own turn going on', [q['whole'] for q in t3.threads['mcp:busy']['queue']] == ['Then the path'] and not words('mcp:busy'), t3.threads['mcp:busy']['queue'])
t3.ask('mcp:asks', 'req-1', [{'id': 'q1', 'header': '', 'question': 'Which soil?', 'options': []}])
reply('later0008', 'mcp:asks', 'And the hedge', at(5)); due('later0008', 10); look(); d = look()
ok('one that asks you something is waited for, and says so', waits(d) == ['later0008'] and one(d, 'later0008').get('asks') is True and 'And the hedge' not in str(t3.threads['mcp:asks']['queue']), d.get('later'))
t3.threads['mcp:asks']['requests'].clear(); t3.threads['mcp:asks'].update(status='running', updated=t3.now()); d = look()
ok('answered, it goes, and the city hears what held it', went(d, 'later0008').get('late') == 'asks' and abs(went(d, 'later0008')['was'] - (ms() - 600000)) < 60000, d.get('laterSent'))
t3.over('mcp:idle'); reply('later0009', 'mcp:idle', 'Good morning', at(5)); t3.close(); due('later0009', 42); d = look()
ok('T3 closed at its hour: it waits', waits(d) == ['later0009'] and 'Good morning' not in words('mcp:idle'))
t3.open(); d = look()
ok('and goes as soon as T3 is open, saying what it was for', words('mcp:idle')[-1] == 'Good morning' and went(d, 'later0009').get('late') == 'closed', d.get('laterSent'))
t3.over('mcp:idle')
for k, t in (('later0010', 'First'), ('later0011', 'Second')): reply(k, 'mcp:idle', t, at(5)); due(k, 2 if t == 'First' else 1)
look(); one_go = words('mcp:idle')[-1], len(t3.threads['mcp:idle']['queue']); look()
ok('two for one conversation go one after the other, in order', one_go == ('First', 0) and [q['whole'] for q in t3.threads['mcp:idle']['queue']] == ['Second'], (one_go, t3.threads['mcp:idle']['queue']))

# ---------- a new talk, and pictures ----------
(SUB / 'files' / 'cf-one1.png').write_bytes(b'\x89PNG\r\n\x1a\n' + b'0' * 40)
known = set(t3.threads)
send('later0012', {'pid': 'p1', 'ask': 'Which soil?', **at(5)}, message='Project: Garden planner\n\nWhich soil?', provider='claudeAgent', model='claude-opus-5-6', effort='high')
ok('a new talk waits with its question', one(look(), 'later0012').get('ask') == 'Which soil?' and set(t3.threads) == known)
due('later0012'); d = look(); new = set(t3.threads) - known
ok('and starts as a conversation of its own, the city told which', len(new) == 1 and went(d, 'later0012').get('thread') in new and went(d, 'later0012').get('new') is True and went(d, 'later0012').get('ask') == 'Which soil?', (new, d.get('laterSent')))
t3.over('mcp:idle'); t3.threads['mcp:idle']['queue'].clear(); t3.calls.clear()
reply('later0013', 'mcp:idle', 'Like this', at(5), files=[{'file': 'cf-one1.png', 'name': 'picture 1.png'}])
os.utime(SUB / 'files' / 'cf-one1.png', (time.time() - 60 * 86400,) * 2); w.chats.sweep()
ok('a picture it holds stays as long as it waits', (SUB / 'files' / 'cf-one1.png').exists() and one(look(), 'later0013').get('files') == [{'file': 'cf-one1.png', 'name': 'picture 1.png'}])
due('later0013'); look()
ok('and goes with it', [c[2].get('message') for c in t3.calls if c[1] == 't3_thread_send_attachments'] == ['Like this'], [c[1] for c in t3.calls])

# ---------- what the city asks of one ----------
t3.over('mcp:idle'); n = len(words('mcp:idle'))
reply('later0014', 'mcp:idle', 'Mulch', {**at(60), 'tid': 't2'}); new_at = ms() + 7200000
ask('time', 'later0014', when={'kind': 'at', 'at': new_at}); d = look()
ok('another time', one(d, 'later0014').get('when') == {'kind': 'at', 'at': new_at}, d.get('later'))
ask('time', 'later0014', when={'kind': 'at', 'at': 5}); ask('send', 'later0014'); ask('now', 'later0014', ago=3600000); d = look()
ok('an hour long gone, an ask no one knows and an old one change nothing', one(d, 'later0014').get('when') == {'kind': 'at', 'at': new_at} and len(words('mcp:idle')) == n)
ask('tick', 'later0014'); d = look(); off = one(d, 'later0014').get('off')
due('later0014'); look()
ok('its task ticked: it is kept back, past its hour too', off and len(words('mcp:idle')) == n)
ask('untick', 'later0014'); d = look()
ok('the tick taken back after its hour: it is gone, never sent late', not waits(d) and len(words('mcp:idle')) == n)
reply('later0015', 'mcp:idle', 'Rake', at(60)); ask('tick', 'later0015'); look(); ask('untick', 'later0015'); d = look()
ok('before its hour, it waits again', one(d, 'later0015') and 'off' not in one(d, 'later0015'), d.get('later'))
ask('drop', 'later0015'); reply('later0016', 'mcp:idle', 'Sow', at(60)); ask('now', 'later0016'); d = look()
ok('one taken back is gone; Send now sends the other, and it is not late', not waits(d) and words('mcp:idle')[-1] == 'Sow' and 'Rake' not in str(t3.threads['mcp:idle']['items']) and 'late' not in went(d, 'later0016'), (d.get('later'), words('mcp:idle')))

# ---------- once the attack is over ----------
t3.over('mcp:idle')
job = {'id': 'a1', 'project': 'Garden planner', 'folder': str(t3.garden), 'base': 'main', 'tasks': {'k': {'key': 'k', 'title': 'Beds', 'state': 'merged', 'branch': 'b'}}, 'order': ['k'], 'state': 'finishing', 'started': ms()}
after = lambda: {'kind': 'attack', 'folder': str(t3.garden)}
over = lambda **o: (S.write_attacks({'a1': {**job, **o}}), S.Later.over(after()))[1]
ok('an attack at work in the folder holds it, and one with a wave of its own to come; over, it goes', [over(), over(state='finished', then=[{}]), over(state='back'), over(state='finished')] == [False, False, False, True])
ok('so does one whose next wave only you start', S.Later.over({**after(), 'hand': True}) is False)
S.write_attacks({'a1': {**job, 'state': 'finished', 'ended': ms(), 'tidied': True}})
reply('later0017', 'mcp:idle', 'Tidy up', {**after(), 'hand': True}); d = look()
ok('it waits while the city says so', one(d, 'later0017').get('when', {}).get('hand') is True and words('mcp:idle')[-1] == 'Sow', d.get('later'))
ask('hand', 'later0017', on=False); d = look()
ok('and goes once the city says there is none left, never late', words('mcp:idle')[-1] == 'Tidy up' and not waits(d) and 'late' not in went(d, 'later0017'), (d.get('later'), words('mcp:idle')))

# ---------- what could not go ----------
reply('later0018', 'mcp:gone', 'Hello?', at(5)); due('later0018'); d = look(); n = len(t3.cli); look()
ok('a conversation T3 does not know: it stays, says why, and is not tried again by itself', one(d, 'later0018').get('why') and len(t3.cli) == n, one(d, 'later0018'))
t3.thread('mcp:gone'); ask('now', 'later0018'); d = look()
ok('Send now tries it again', words('mcp:gone') == ['Hello?'] and not waits(d), d.get('later'))
t3.over('mcp:gone'); reply('later0019', 'mcp:gone', 'Once only', at(5)); due('later0019')
S.keep_later(lambda d: d['waits'][0].update({'sending': True})); d = look()
ok('stopped in the middle of sending one, the watcher never sends it twice: it asks you to look', one(d, 'later0019').get('why') and words('mcp:gone') == ['Hello?'], one(d, 'later0019'))
S.keep_later(lambda d: d['sent'].append({'id': 'old', 'at': ms() - 8 * 86400000, 'thread': 'x'})); d = look()
ok('what went is told for a week', not went(d, 'old') and went(d, 'later0018'))
print('no console errors')
