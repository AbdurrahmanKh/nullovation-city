"""Pass 147: pictures and files in a message, on T3's side (his task "Pasting images in the chat"; Pictures in the Chat,
Round 1). The helper hands what the city saved in t3/files to T3 as the message's own attachments, in a conversation or a
new talk; Queue and an answer to a question, which take none, say where each is saved; and nothing but what the city saved
can go. The watcher finds what your messages hold again, those you pasted in T3 itself too, from T3's own data, and the
pictures on this PC Claude shows you, and keeps a copy of each for the city. Against a T3 held in memory (fake_t3.py)."""
import importlib.util, json, os, pathlib, sqlite3, struct, subprocess, sys, time, zlib
from testkit import ROOT, work_dir
from fake_t3 import FakeT3

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
t3 = FakeT3(work_dir(prefix='nc-files-'))
os.environ.clear(); os.environ.update(t3.env)                     # this process lives in the made-up home from here on
spec = importlib.util.spec_from_file_location('nc_t3', SETUP)
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
assert S.home() == t3.home and S.local_dir().is_relative_to(t3.work) and S.t3_home() == t3.t3home, 'the setup must not see the real home'
SUB = t3.claude / 't3'; FILES = SUB / 'files'; FILES.mkdir()

def png(w, h, shade=120):
    rows = b''.join(b'\0' + bytes([shade, 90, 160]) * w for _ in range(h))
    part = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + part(b'IDAT', zlib.compress(rows)) + part(b'IEND', b'')
def save(name, data): (FILES / name).write_bytes(data); return name
def helper(ident, ago=0, **o):
    d = {'app': 'nullovation-city', 'kind': 't3-send', 'version': 1, 'id': ident, 'at': int(time.time() * 1000) - ago, 'project': 'Garden planner', 'folder': str(t3.garden), 'title': '', **o}
    (SUB / ('send-' + ident + '.json')).write_text(json.dumps(d), encoding='utf-8')
    subprocess.run([sys.executable, str(SETUP), 'open', 'nullovation-t3:send/' + ident], env=t3.env, capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
    f = SUB / (ident + '.done.json')
    got = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    f.unlink(missing_ok=True)
    return got
tools = lambda *names: [c[2] for c in t3.calls if c[1] in names]
last = lambda tid: t3.threads[tid]['items'][-1]
chat = lambda tid: json.loads((SUB / 'chats' / (tid.replace(':', '_') + '.json')).read_text(encoding='utf-8'))
ONE, TWO, CSV = png(320, 200), png(64, 48, 40), b'plant,row\nbasil,2\n'
save('cf-one1.png', ONE); save('cf-two2.png', TWO); save('cf-list.csv', CSV)
A, B, C = ({'file': 'cf-one1.png', 'name': 'picture 1.png'}, {'file': 'cf-two2.png', 'name': 'picture 2.png'}, {'file': 'cf-list.csv', 'name': '3 beds.csv'})

# ---------- a message with pictures ----------
for tid in ('mcp:idle', 'mcp:run', 'mcp:ask', 'mcp:two'): t3.thread(tid)
t3.turn('mcp:run'); t3.turn('mcp:ask'); t3.turn('mcp:two')
a = helper('pics0001', action='reply', mode='auto', thread='mcp:idle', message='The path [1] is too narrow, as in [2].', files=[A, B, C])
sent = tools('t3_thread_send_attachments')
ok('a message with two pictures and a file goes as one, with all three', a.get('ok') and a.get('files') == 3 and len(sent) == 1 and sent[0]['message'] == 'The path [1] is too narrow, as in [2].' and [(x['type'], x['name'], x['mimeType']) for x in sent[0]['attachments']] == [
   ('image', 'picture 1.png', 'image/png'), ('image', 'picture 2.png', 'image/png'), ('file', '3 beds.csv', 'application/octet-stream')], (a, sent))
ok('their bytes as they were, and the city hears which message T3 made of it', [u['data'] for u in t3.uploads.values()] == [ONE, TWO, CSV] and a['message'] == last('mcp:idle')['messageId'] and a['thread'] == 'mcp:idle', a)
ok('by an agent signed in at full access for it, its keys gone after', t3.signins == ['register', 'approval', 'decision', 'token'] and not t3.sessions and t3.origins == 0, (t3.signins, t3.sessions))
t3.calls.clear()
a = helper('pics0002', action='reply', mode='steer', thread='mcp:run', message='Look at this', files=[A])
ok('while Claude works it joins the turn', a.get('ok') and a.get('steered') and a.get('files') == 1 and not t3.threads['mcp:run']['queue'] and last('mcp:run')['text'] == 'Look at this', a)
a = helper('pics0003', action='reply', mode='auto', thread='mcp:run', message='', files=[B])
ok('a picture with no words is a message too', a.get('ok') and 'message' not in tools('t3_thread_send_attachments')[-1] and a['message'] == last('mcp:run')['messageId'], (a, tools('t3_thread_send_attachments')[-1]))
t3.cli.clear()
a = helper('pics0004', action='reply', mode='queue', thread='mcp:run', message='Then this one', files=[A, C])
q = t3.threads['mcp:run']['queue'][-1]['whole']
ok('Queue leaves it waiting, saying where each is saved, as T3 says it itself', a.get('ok') and a['delivery'] == 'queued' and a.get('files') == 2 and q == 'Then this one\n\n[Attached image "picture 1.png" is saved at: ' + str(FILES / 'cf-one1.png') + ']\n\n[Attached file "3 beds.csv" is saved at: ' + str(FILES / 'cf-list.csv') + ']', (a, q))
t3.refuse['t3_thread_send_attachments'] = 'Not now.'
a = helper('pics0005', action='reply', mode='steer', thread='mcp:run', message='And this', files=[B])
ok('when T3 will not take it, it still goes, as the next turn, saying where it is saved', a.get('ok') and a.get('queued') is True and 'picture 2.png" is saved at: ' in t3.threads['mcp:run']['queue'][-1]['whole'], a)
t3.refuse.clear(); t3.over('mcp:idle'); t3.cli.clear(); t3.calls.clear()
a = helper('pics0006', action='reply', mode='auto', thread='mcp:idle', message='On the new model', files=[A], provider='claudeAgent', model='claude-fable-5-2', effort='low')
ok('with another model picked, T3 changes it first', a.get('ok') and [c['args'][:2] for c in t3.cli if c['args'][0] == 'thread'] == [['thread', 'configure']] and t3.threads['mcp:idle']['agent']['model'] == 'claude-fable-5-2' and len(tools('t3_thread_send_attachments')) == 1, (a, t3.cli))

# ---------- an answer to Claude's question ----------
Q = [{'id': 'q1', 'header': 'Path', 'question': 'Which path?', 'options': [{'label': 'Wide', 'description': ''}]}]
t3.ask('mcp:ask', 'req-1', Q)
a = helper('answer01', action='answer', thread='mcp:ask', request='req-1', answers={'q1': 'Like this'}, files=[{**A, 'question': 'q1'}])
ok('an answer with a picture says where it is saved, as T3\'s own window does', a.get('ok') and a.get('answered') and a.get('files') == 1 and t3.threads['mcp:ask']['answers'] == {'q1': 'Like this\n\nAttached image picture 1.png: ' + str(FILES / 'cf-one1.png')}, (a, t3.threads['mcp:ask'].get('answers')))
t3.ask('mcp:two', 'req-2', Q + [{'id': 'q2', 'header': 'Beds', 'question': 'Which beds?', 'options': []}])
a = helper('answer02', action='answer', thread='mcp:two', request='req-2', answers={'q1': '', 'q2': ['Loam']}, files=[{**A, 'question': 'q1'}, {**B, 'question': 'q2'}])
ok('a picture alone answers, each with its own question', a.get('ok') and t3.threads['mcp:two']['answers'] == {'q1': 'Attached image picture 1.png: ' + str(FILES / 'cf-one1.png'), 'q2': ['Loam', 'Attached image picture 2.png: ' + str(FILES / 'cf-two2.png')]}, (a, t3.threads['mcp:two'].get('answers')))

# ---------- a new talk ----------
t3.calls.clear(); t3.cli.clear()
ASKS = 'Project: Garden planner\nLeader: Rosa Field, Head Gardener\n\nWhat is wrong here?'
a = helper('talk0001', message=ASKS, title='What is wrong here?', files=[A], provider='claudeAgent', model='claude-opus-5-6', effort='high', ultracode=True)
got = tools('t3_thread_launch')
ok('a new talk starts with its picture, in the building\'s project, on the model picked', a.get('ok') and a['thread'] in t3.threads and a.get('files') == 1 and a['env'] == 'env-1234' and a['effort'] == 'high' and a['ultracode'] is True and len(got) == 1 and got[0]['projectId'] == 'p-g' and got[0]['title'] == 'What is wrong here?'
   and got[0]['message'] == ASKS and got[0]['workspaceStrategy'] == {'type': 'root'} and got[0]['modelSelection'] == {'instanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'options': {'effort': 'high', 'ultracode': True}} and 'generateTitle' not in got[0], (a, got))
t3.projects[:0] = [{'id': 'p-x%d' % k, 'workspaceRoot': str(t3.work / ('Other %d' % k))} for k in range(5)]; t3.page = 2
deep = t3.garden / 'app'; deep.mkdir()
a = helper('talk0002', message=ASKS, title='A picture', files=[B], folder=str(deep), untitled=True)
ok('a folder inside a project of T3\'s, on a later page of its list, is found, T3\'s default model kept, and one with no words named by T3', a.get('ok') and tools('t3_thread_launch')[-1]['projectId'] == 'p-g' and 'modelSelection' not in tools('t3_thread_launch')[-1] and 'added' not in a and tools('t3_thread_launch')[-1]['generateTitle'] is True, (a, tools('t3_thread_launch')[-1]))
new = t3.work / 'New place'; new.mkdir()
a = helper('talk0003', message=ASKS, title='Third', files=[B], folder=str(new))
ok('a folder T3 has no project for becomes one first', a.get('ok') and a.get('added') is True and t3.projects[-1]['workspaceRoot'] == str(new) and tools('t3_thread_launch')[-1]['projectId'] == t3.projects[-1]['id'], a)
t3.refuse['t3_thread_launch'] = 'Not now.'; t3.cli.clear()
a = helper('talk0004', message=ASKS, title='Fourth', files=[A])
start = [c for c in t3.cli if c['args'][:2] == ['thread', 'start']]
ok('when T3 will not start it so, it starts as any talk does, saying where the picture is saved', a.get('ok') and len(start) == 1 and start[0]['stdin'] == ASKS + '\n\n[Attached image "picture 1.png" is saved at: ' + str(FILES / 'cf-one1.png') + ']', (a, start))
t3.refuse.clear()

# ---------- what cannot go ----------
t3.calls.clear(); t3.cli.clear(); n = len(t3.uploads)
(t3.claude / 'secret.json').write_text('{}', encoding='utf-8')
bad = {k: helper('bad0000%d' % i, action='reply', mode='auto', thread='mcp:idle', message='x', files=f) for i, (k, f) in enumerate({
    'outside': [{'file': '../../secret.json', 'name': 'x'}], 'a path': [{'file': str(t3.claude / 'secret.json'), 'name': 'x'}], 'gone': [{'file': 'cf-gone.png', 'name': 'plan.png'}], 'nine': [A] * 9, 'no list': 'cf-one1.png', 'no name': [{'name': 'x'}]}.items())}
ok('nothing but a file the city saved can go: not one elsewhere, by a path, or by no name', all(bad[k]['ok'] is False and 'did not save' in bad[k]['error'] for k in ('outside', 'a path', 'no name')) and bad['no list']['ok'] is False, bad)
ok('one that is gone says to paste it again, and nine say what T3 takes', bad['gone']['error'] == 'plan.png is no longer in the Claude folder. Paste it again.' and bad['nine']['error'] == 'T3 takes 8 files in one message.', bad)
save('cf-none.txt', b''); a = helper('bad00010', action='reply', mode='auto', thread='mcp:idle', message='x', files=[{'file': 'cf-none.txt', 'name': 'none.txt'}])
ok('an empty one is refused, and none of them reached T3', a['error'] == 'none.txt is empty.' and len(t3.uploads) == n and not t3.calls and not t3.cli, (a, t3.calls, t3.cli))
save('cf-fake.png', b'not a picture at all'); t3.over('mcp:idle')
a = helper('kind0001', action='reply', mode='auto', thread='mcp:idle', message='x', files=[{'file': 'cf-fake.png', 'name': 'a "quoted" [name].png'}])
x = tools('t3_thread_send_attachments')[-1]['attachments'][0]
ok('what only calls itself a picture goes as a file, its name with nothing T3\'s own lines are made of', x['type'] == 'file' and x['mimeType'] == 'application/octet-stream' and x['name'] == 'a  quoted   name .png', x)
t3.close(); a = helper('down0001', action='reply', mode='auto', thread='mcp:idle', message='', files=[A]); t3.open()
ok('T3 closed: it says so, marked down, and the file waits', a.get('ok') is False and a.get('down') is True and (FILES / 'cf-one1.png').exists(), a)

# ---------- the watcher: what a conversation holds ----------
def look(): w.look(); return S.local_dir() / 'last-t3-watch.txt'
t3.thread('cli:shots', 'The path is too narrow'); t3.turn('cli:shots')
p1, p2 = t3.attach(ONE), t3.attach(TWO, 'image.png'); doc = t3.attach(CSV, 'beds.csv', 'text/csv', 'file')
t3.say('cli:shots', 'user', 'This ![image.png](t3-context://v1/image/ctx-b) against ![image.png](t3-context://v1/image/ctx-a)', files=[p1, p2], refs=[('ctx-a', p1), ('ctx-b', p2)])
t3.say('cli:shots', 'user', '[User attached one or more files without additional text. Respond using the conversation context and the attached files.]', files=[p2])
t3.say('cli:shots', 'user', 'And the list', files=[doc])
t3.say('cli:shots', 'user', 'No picture at all')
t3.say('cli:shots', 'mcp', S.with_lines('From the city', S.read_files({'files': [A, C]}, t3.claude)[0]))
shot = t3.work / 'a folder' / 'the beds.png'; shot.parent.mkdir(); shot.write_bytes(TWO)
SHOWS = f'Here it is:\n\n![the beds](<{shot}>)\n\nand ![one that is gone](C:/nowhere/at-all.png), ![the web](https://example.com/a.png), ![no picture]({SETUP})'
t3.say('cli:shots', 'claude', SHOWS)
w = S.Watcher(t3.claude, True); log = look(); d = chat('cli:shots')['items']
ok('the watcher says it takes files', json.loads((SUB / 'watch.json').read_text(encoding='utf-8')).get('files') == 1)
ok('pictures pasted in T3 itself are there, in order, each where the words had it by its number', d[0]['text'] == 'This [2] against [1]' and [(f['name'], f['size']) for f in d[0]['files']] == [('image.png', len(ONE)), ('image.png', len(TWO))] and [(FILES / f['file']).read_bytes() for f in d[0]['files']] == [ONE, TWO], (d[0], log.exists() and log.read_text(encoding='utf-8')))
ok('one with no words has none, only its picture', d[1]['text'] == '' and len(d[1]['files']) == 1, d[1])
ok('what is no picture is its name and size alone, and a message with nothing says nothing of it', d[2]['files'] == [{'name': 'beds.csv', 'size': len(CSV)}] and 'files' not in d[3], d[2:4])
ok('what the city sent by where it was saved reads as its words, with its files', d[4]['text'] == 'From the city' and d[4]['files'] == [{'name': 'picture 1.png', 'size': len(ONE), 'file': 'cf-one1.png'}, {'name': '3 beds.csv', 'size': len(CSV)}], d[4])
pics = d[5].get('pics') or {}
ok('a picture on this PC that Claude shows has a copy too, a path with spaces and all; one gone, on the web or no picture has none', d[5]['text'] == SHOWS and list(pics) == [f'<{shot}>'] and (FILES / pics[f'<{shot}>']).read_bytes() == TWO, d[5])
shot.unlink(); t3.say('cli:shots', 'claude', 'One word more.'); look()
ok('its copy stays once Claude\'s own is gone', chat('cli:shots')['items'][5].get('pics') == pics, chat('cli:shots')['items'][5])
seen = []; real = w.chats.shown.load; w.chats.shown.load = lambda tid: (seen.append(tid), real(tid))
t3.say('cli:shots', 'claude', 'And one more.'); look(); first = list(seen)
t3.say('cli:shots', 'user', 'New words'); t3.say('cli:shots', 'user', 'and more'); look()
ok('T3\'s own data is opened only for a message of yours not seen before, once', first == [] and seen == ['cli:shots'], (first, seen))
q = t3.threads['mcp:run']['queue']; look()
ok('a message waiting in T3\'s queue shows its files, not where they are saved', chat('mcp:run')['queued'][0]['text'] == 'Then this one' and [f['name'] for f in chat('mcp:run')['queued'][0]['files']] == ['picture 1.png', '3 beds.csv'], chat('mcp:run').get('queued'))

old = SUB / 'chats' / 'cli_shots.json'; doc_ = json.loads(old.read_text(encoding='utf-8')); doc_.pop('files')
for i in doc_['items']: i.pop('files', None)
old.write_text(json.dumps(doc_), encoding='utf-8'); w = S.Watcher(t3.claude, True); look()
ok('a conversation kept before pictures showed is read whole once more', len(chat('cli:shots')['items'][0].get('files') or []) == 2, chat('cli:shots')['items'][0])
t3.data.unlink(); w = S.Watcher(t3.claude, True); t3.say('cli:shots', 'user', 'With T3\'s data gone', files=()); log = look()
ok('with T3\'s data not to be read, what was found before stays', len(chat('cli:shots')['items'][0].get('files') or []) == 2 and chat('cli:shots')['items'][0]['text'] == 'This [2] against [1]', chat('cli:shots')['items'][0])
ok('and a new message reads as its words, the rest going on', chat('cli:shots')['items'][-1]['text'] == 'With T3\'s data gone' and "Reading the pictures of T3's messages" in log.read_text(encoding='utf-8') and not t3.data.exists(), chat('cli:shots')['items'][-1])

save('cf-old.png', ONE)
for f in FILES.iterdir(): os.utime(f, (time.time() - 30 * 86400,) * 2)
save('cf-fresh.png', TWO); w.chats.swept = 0; look()
left = {f.name for f in FILES.iterdir()}
ok('after three weeks what no conversation shows goes, and the rest stays', 'cf-old.png' not in left and 'cf-one1.png' in left and 'cf-fresh.png' in left and chat('cli:shots')['items'][0]['files'][0]['file'] in left, left)
print('no console errors (this pass has no browser)')
