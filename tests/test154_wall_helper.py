"""Pass 154: the pictures of an attack's tasks, on the watcher's side (his task "Show an attack as a wall of pictures, one
for each task"; Attack UX: Creative, Round 1, A3). While an attack runs the watcher finds the pictures each task's Claude
looked at in its conversation's transcript, keeps a copy of the newest for the city and says when they changed: only those
of the task's own work, never one you gave it or one from before it began, the same one once, and each as it was when
Claude looked. Against a T3 held in memory (fake_t3.py) and transcripts written as Claude Code writes them."""
import base64, importlib.util, json, os, sqlite3, time
from testkit import ROOT, work_dir
from fake_t3 import FakeT3

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
t3 = FakeT3(work_dir(prefix='nc-wall-'))
os.environ.clear(); os.environ.update(t3.env)                     # this process lives in the made-up home from here on
spec = importlib.util.spec_from_file_location('nc_t3', SETUP)
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
assert S.home() == t3.home and S.local_dir().is_relative_to(t3.work) and S.t3_home() == t3.t3home, 'the setup must not see the real home'
SUB = t3.claude / 't3'; FILES = SUB / 'files'

now = int(time.time() * 1000); START = now - 60 * 60000
iso = lambda ms: time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(ms / 1000)) + '.%03dZ' % (ms % 1000)
SID = {'k1': '11111111-aaaa-4bbb-8ccc-000000000001', 'k2': '22222222-aaaa-4bbb-8ccc-000000000002', 'k3': '33333333-aaaa-4bbb-8ccc-000000000003'}
db = sqlite3.connect(t3.data); db.execute('create table orchestration_v2_projection_provider_threads (provider_thread_id text, thread_id text, payload_json text)')
for k in ('k1', 'k2'): db.execute('insert into orchestration_v2_projection_provider_threads values (?, ?, ?)', ('p-' + k, 'mcp:' + k, json.dumps({'nativeThreadRef': {'nativeId': SID[k]}})))
db.commit(); db.close()
(t3.claude / (SID['k3'] + '.json')).write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-session', 'session': SID['k3'], 'thread': 'mcp:k3'}), encoding='utf-8')      # one T3's data does not name: from Claude's hooks
def path_of(k): d = t3.home / '.claude' / 'projects' / ('copy-' + k); d.mkdir(parents=True, exist_ok=True); return d / (SID[k] + '.jsonl')
n = [0]
def write(k, *lines, end='\n'):
    with open(path_of(k), 'ab') as f: f.write(('\n'.join(json.dumps(x, separators=(',', ':')) for x in lines) + end).encode('utf-8'))
def says(ms, words): return {'type': 'assistant', 'timestamp': iso(ms), 'message': {'role': 'assistant', 'content': [{'type': 'text', 'text': words}]}}
def looks(ms, path, data, kind='image/png', tool='Read'):
    n[0] += 1; i = 'tu%d' % n[0]
    return [{'type': 'assistant', 'timestamp': iso(ms), 'message': {'role': 'assistant', 'content': [{'type': 'tool_use', 'id': i, 'name': tool, 'input': {'file_path': str(path)} if path else {}}]}},
            {'type': 'user', 'timestamp': iso(ms + 5), 'message': {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': i, 'content': [{'type': 'image', 'source': {'type': 'base64', 'media_type': kind, 'data': base64.b64encode(data).decode()}}]}]}}]
def file(name, ms, where=None):
    f = (where or t3.garden) / name; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b'x'); os.utime(f, (ms / 1000, ms / 1000)); return f
pic = lambda i: b'\x89PNG\r\n\x1a\n' + b'picture %d' % i
MIN = 60000

for k in SID: t3.thread('mcp:' + k); t3.turn('mcp:' + k)
tasks = {k: {'title': 'Task ' + k, 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:' + k, 'state': 'working', 'since': START} for k in SID}
run = {'id': 'aX', 'project': 'Garden planner', 'folder': str(t3.garden), 'base': 'main', 'head': '0' * 40, 'provider': '', 'model': '', 'effort': '', 'started': START, 'tasks': tasks, 'order': list(SID), 'line': [], 'merge': {}, 'finish': {}, 'state': 'running'}
S.write_attacks({'aX': run})
said = lambda: next(a for a in json.loads((SUB / 'watch.json').read_text(encoding='utf-8'))['attacks'] if a['id'] == 'aX')
def kept():
    f = SUB / 'attack-aX' / 'pictures.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None
def shown(k): return [(x['name'], (FILES / x['file']).read_bytes()) for x in (kept() or {'tasks': {}})['tasks'].get(k, [])]

# ---------- nothing looked at yet ----------
write('k1', *looks(START - 9 * MIN, file('old.png', START - 10 * MIN), pic(1)), says(START + MIN, 'I start on the beds.'))      # a conversation that goes on: what it saw before this attack
w = S.Watcher(t3.claude, True); w.look()
ok('the watcher says it keeps pictures, and with none it says nothing of the attack', json.loads((SUB / 'watch.json').read_text(encoding='utf-8')).get('pictures') == 1 and 'pictured' not in said() and kept() is None, (said(), kept()))

# ---------- what its Claude looks at ----------
shots = t3.garden / 'shots'
write('k1', *looks(START + 5 * MIN, file('mock.png', START - 5 * MIN), pic(2)),                     # a picture from before its work
      *looks(START + 6 * MIN, file('image.png', START + 5 * MIN, t3.t3home / 'userdata' / 'attachments'), pic(3)),      # one you gave it
      *looks(START + 7 * MIN, file('pasted.png', START + 6 * MIN, FILES), pic(4)),
      *looks(START + 10 * MIN, file('beds-1.png', START + 9 * MIN, shots), pic(5)),
      *looks(START + 12 * MIN, shots / 'gone.png', pic(6), 'image/jpeg'),                           # drawn, looked at and deleted since
      *looks(START + 14 * MIN, '', pic(7), tool='mcp__browser__screenshot'),
      {'type': 'user', 'timestamp': iso(START + 15 * MIN), 'message': {'role': 'user', 'content': [{'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/png', 'data': base64.b64encode(pic(8)).decode()}}]}},      # one in your own message
      {'type': 'api-request-blob', 'content': 'image tool_result "type":"image"'})
write('k3', says(START + MIN, 'Hello'), *looks(START + 3 * MIN, shots / 'icons.png', pic(9)))
w.looked.found.clear(); w.looked.hooked = (0.0, {})                # as 20 seconds later: a conversation's transcript is looked for now and then
w.look(); one = kept()
ok('its own pictures are kept, the oldest first, each with when it was', [x[0] for x in shown('k1')] == ['beds-1.png', 'gone.png', ''] and [x['at'] for x in one['tasks']['k1']] == [START + m * MIN + 5 for m in (10, 12, 14)], one)
ok('not one from before it began, nor one you gave it', not {b for _, b in shown('k1')} & {pic(i) for i in (1, 2, 3, 4, 8)}, shown('k1'))
ok('each as Claude saw it, by its kind, whatever became of its file', [b for _, b in shown('k1')] == [pic(5), pic(6), pic(7)] and one['tasks']['k1'][1]['file'].endswith('.jpg') and all(S.FILE_NAME.match(x['file']) for x in one['tasks']['k1']), one)
ok('a conversation T3\'s data does not name is found by what Claude\'s hooks said', [x[0] for x in shown('k3')] == ['icons.png'], shown('k3'))
ok('a task whose Claude looked at none has none', 'k2' not in one['tasks'])
ok('the attack says when they last changed', said().get('pictured') == one['at'], (said().get('pictured'), one['at']))

# ---------- as it goes on ----------
w.look(); ok('with nothing new, nothing is written again', kept()['at'] == one['at'])
write('k1', *looks(START + 20 * MIN, shots / 'beds-1.png', pic(5)))
w.look(); ok('the same picture looked at again is one, the latest', [b for _, b in shown('k1')] == [pic(6), pic(7), pic(5)] and kept()['at'] > one['at'], shown('k1'))
half = json.dumps(looks(START + 21 * MIN, shots / 'half.png', pic(20))[1])
with open(path_of('k1'), 'ab') as f: f.write(half[:60].encode())
w.look(); ok('a line still being written waits for its end', len(shown('k1')) == 3)
with open(path_of('k1'), 'ab') as f: f.write((half[60:] + '\n').encode())
w.look(); ok('and is read once it is whole', shown('k1')[-1][1] == pic(20), shown('k1'))
was = {x['file'] for x in kept()['tasks']['k1']}
write('k1', *[x for i in range(30, 30 + S.LOOKED_MOST) for x in looks(START + i * MIN, shots / f's{i}.png', pic(i))])
w.look(); got = kept()['tasks']['k1']
ok('only the newest are kept', len(got) == S.LOOKED_MOST and [b for _, b in shown('k1')] == [pic(i) for i in range(30, 30 + S.LOOKED_MOST)], len(got))
ok('and the files of the others go', not any((FILES / f).exists() for f in was), was)

# ---------- a watcher started anew, and its time ----------
before = kept(); w = S.Watcher(t3.claude, True); w.look()
ok('a watcher started anew finds the same, with nothing to say', kept() == before and said().get('pictured') == before['at'])
L = S.Looked(t3.claude, 0); L.step({'aX': run}); L.step({'aX': run})
ok('one short of time shows nothing half read', kept() == before)
t3.data.unlink(); (t3.claude / (SID['k2'] + '.json')).write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-session', 'session': SID['k2'], 'thread': 'mcp:k2'}), encoding='utf-8')
write('k2', says(START + MIN, 'Hello'), *looks(START + 40 * MIN, shots / 'plan.png', pic(60)))
w = S.Watcher(t3.claude, True); w.look()
ok('with T3\'s data gone, the hooks\' word is enough', [x[0] for x in shown('k2')] == ['plan.png'], shown('k2'))
runs = S.read_attacks(); runs['aX']['state'] = 'finished'; runs['aX']['ended'] = now; runs['aX']['tidied'] = True; S.write_attacks(runs)
at = kept()['at']; write('k2', *looks(START + 50 * MIN, shots / 'late.png', pic(61))); w.look()
ok('an attack that is over keeps what it had, and is read no more', kept()['at'] == at and said().get('pictured') == at, said())
t3.close(); print('no console errors (this pass has no browser)')
