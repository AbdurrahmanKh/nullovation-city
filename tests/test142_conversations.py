"""Pass 142: whole conversations for the leader's panel (The Leader's Terminal, Rounds 1 and 2). The T3 watcher keeps
each of Claude's conversations in a file of its own in the Claude folder, follows the one in view in the city between
two looks, stops Claude's turn there and changes its model when the city asks; and the helper steers a working turn and
answers a question at full access, saying which message T3 made of it. Against a T3 held in memory (fake_t3.py), the
setup's own code run here, never the watcher on this PC."""
import importlib.util, json, os, pathlib, subprocess, sys, time
from testkit import Helper, SOME, ROOT, work_dir
from fake_t3 import FakeT3

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
t3 = FakeT3(work_dir(prefix='nc-chats-'))
os.environ.clear(); os.environ.update(t3.env)                     # this process lives in the made-up home from here on
spec = importlib.util.spec_from_file_location('nc_t3', SETUP)
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
assert S.home() == t3.home and S.local_dir().is_relative_to(t3.work) and S.t3_home() == t3.t3home, 'the setup must not see the real home'
SUB = t3.claude / 't3'
chat = lambda tid: json.loads((SUB / 'chats' / (tid.replace(':', '_') + '.json')).read_text(encoding='utf-8'))
said = lambda d: [(i['by'], i['text']) for i in d['items']]
log = lambda: (S.local_dir() / 'last-t3-watch.txt').read_text(encoding='utf-8') if (S.local_dir() / 'last-t3-watch.txt').exists() else ''
reads = lambda view='messages': [c for c in t3.calls if c[1] == 't3_thread_read' and c[2].get('view') == view and c[2].get('limit') != 1]
def view(*tids, ago=0): (SUB / 'chat-open.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-chat-open', 'version': 1, 'at': int(time.time() * 1000) - ago, 'threads': list(tids)}), encoding='utf-8')
N = 0
def ask(do, tid, ago=0, **o):
    global N
    N += 1
    d = {'app': 'nullovation-city', 'kind': 't3-chat-ask', 'version': 1, 'id': 'ask-%04d' % N, 'at': int(time.time() * 1000) - ago, 'do': do, 'thread': tid, **o}
    (SUB / ('chat-ask-' + d['id'] + '.json')).write_text(json.dumps(d), encoding='utf-8')
    return d['id']

# ---------- one look: every conversation whole ----------
t3.thread('mcp:one', 'Draw the beds on a grid')
t3.turn('mcp:one')
t3.say('mcp:one', 'mcp', '# Task: Draw the beds on a grid\r\nProject: Garden planner')
t3.say('mcp:one', 'claude', 'Reading the grid first.', say=True)
t3.say('mcp:one', 'claude', 'The beds snap to squares now.')
t3.say('mcp:one', 'notice', 'Background command "tests" completed')
t3.say('mcp:one', 'claude', 'Done: the beds are on a grid.')
t3.over('mcp:one')
t3.turn('mcp:one')
t3.say('mcp:one', 'user', 'Make the squares bigger')
t3.say('mcp:one', 'claude', 'On it.')
t3.thread('cli:long', 'A long one')
t3.turn('cli:long')
for k in range(60): t3.say('cli:long', 'claude' if k % 2 else 'user', 'Word %d. ' % k + 'x' * 1500)
t3.say('cli:long', 'claude', 'The whole of it: ' + 'abcdefghij' * 4500)
t3.over('cli:long')
w = S.Watcher(t3.claude, True)
w.look()
ok('a look keeps every conversation of Claude\'s in a file of its own, and says it does', sorted(f.name for f in (SUB / 'chats').iterdir()) == ['cli_long.json', 'mcp_one.json']
   and json.loads((SUB / 'watch.json').read_text(encoding='utf-8')).get('chats') == 1, log())
d = chat('mcp:one')
ok('its words in order, yours typed in T3, what the city sent and Claude\'s, T3\'s own notices to Claude left out', said(d) == [
   ('sent', '# Task: Draw the beds on a grid\nProject: Garden planner'), ('claude', 'Reading the grid first.'), ('claude', 'The beds snap to squares now.'),
   ('claude', 'Done: the beds are on a grid.'), ('you', 'Make the squares bigger'), ('claude', 'On it.')], said(d))
ok('each with its turn, the turn at work, and what Claude said between two steps marked so', [i['run'] for i in d['items']] == [1, 1, 1, 1, 2, 2] and d['turn'] == 2 and d['status'] == 'running'
   and [i.get('say') for i in d['items']] == [None, True, None, None, None, None], d)
ok('whether Claude has read yours, T3\'s name for the message, and when', d['items'][4]['read'] is True and d['items'][4]['m'] == 'message:mcp:one:6' and abs(d['items'][4]['at'] - time.time() * 1000) < 60000, d['items'][4])
ok('its name, folder and environment, and the model it runs on', d['title'] == 'Draw the beds on a grid' and d['folder'] == str(t3.garden) and d['env'] == 'env-1234'
   and d['agent'] == {'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'high'}, {k: v for k, v in d.items() if k != 'items'})
rows = {r['id']: r for r in json.loads((SUB / 'watch.json').read_text(encoding='utf-8'))['threads']}
ok('and its row in the look says the same, its effort too, which T3\'s list leaves out', rows['mcp:one'].get('on') == {'model': 'claude-opus-5-6', 'effort': 'high'}, rows['mcp:one'].get('on'))
d = chat('cli:long')
ok('a long conversation is read back to its first word, a page at a time', len(d['items']) == 61 and d['items'][0]['text'].startswith('Word 0.') and [i['n'] for i in d['items']] == sorted(i['n'] for i in d['items']), len(d['items']))
ok('and a message longer than one read gives is read on, whole', d['items'][-1]['text'] == 'The whole of it: ' + 'abcdefghij' * 4500 and 'more' not in d['items'][-1], len(d['items'][-1]['text']))
ok('over, its turn is none', d['turn'] == 0 and d['status'] == 'completed', d['turn'])

# ---------- the other Claudes it has at work ----------
helps = lambda tid: [(x['what'], x.get('of', '')) for x in chat(tid).get('helpers', [])]
t3.helper('mcp:one', 'h1', 'Read the soil pages'); t3.helper('mcp:one', 'h2', 'Count the seed packets'); t3.helper('cli:long', 'h3', 'Elsewhere'); w.look()
ok('its helpers at work, each by what it was sent to do and since when, on its own conversation alone', helps('mcp:one') == [('Read the soil pages', ''), ('Count the seed packets', '')] and helps('cli:long') == [('Elsewhere', '')]
   and abs(chat('mcp:one')['helpers'][0]['at'] - time.time() * 1000) < 60000, chat('mcp:one').get('helpers'))
t3.helper('mcp:one', 'h1', '', done=True); t3.helper('mcp:one', 'flow', 'Three views on the paths', "export const meta = { name: 'views' }"); w.look()
ok('one that ended is gone, and a workflow is no helper itself', helps('mcp:one') == [('Count the seed packets', '')], helps('mcp:one'))
t3.helper('sub:flow', 'f1', 'the walker'); t3.helper('sub:flow', 'f2', 'the gardener'); t3.helper('sub:h2', 'n1', 'Weigh one packet'); view('mcp:one'); w.follow()
ok('its agents are, under its words, and so is one a helper sent; the one in view follows them between two looks', helps('mcp:one') == [('Count the seed packets', ''), ('Weigh one packet', ''), ('the walker', 'Three views on the paths'), ('the gardener', 'Three views on the paths')], helps('mcp:one'))
for s in ('n1', 'h2', 'f1', 'f2', 'flow', 'h3'): t3.helper('', s, '', done=True)
w.look(); (SUB / 'chat-open.json').unlink()
ok('all over, none is said', 'helpers' not in chat('mcp:one') and 'helpers' not in chat('cli:long'), helps('mcp:one'))
data = t3.data.read_bytes(); t3.data.write_bytes(b'not T3 any more'); w.look(); w.look()
ok('T3 keeping them another way: the conversations go on, and it is noted once', len(chat('mcp:one')['items']) == 6 and log().count("Reading T3's helpers") == 1, log()); t3.data.write_bytes(data); w.look()

# ---------- the next looks read only what is new ----------
t3.calls.clear(); at = (SUB / 'chats' / 'mcp_one.json').stat().st_mtime_ns
w.look()
ok('nothing new, nothing of them read again, and no file written', not [c for c in reads() if c[2].get('limit') == S.CHAT_TAIL] and (SUB / 'chats' / 'mcp_one.json').stat().st_mtime_ns == at, reads()[:3])
t3.say('mcp:one', 'claude', 'The squares are 40 px.')
t3.calls.clear(); w.look()
ok('one word more: its newest messages read once, and kept', len([c for c in reads() if c[2].get('limit') == S.CHAT_TAIL]) == 1 and said(chat('mcp:one'))[-1] == ('claude', 'The squares are 40 px.'), reads())
w = S.Watcher(t3.claude, True)                                    # the watcher started again, as at the next sign-in
t3.say('cli:long', 'user', 'And one more')
t3.calls.clear(); w.look()
ok('started again, it goes on from its files: only the newest page of each is read', len(chat('cli:long')['items']) == 62 and len([c for c in reads() if c[2]['threadId'] == 'cli:long' and c[2].get('limit') == S.CHAT_TAIL]) <= 2
   and not [c for c in reads() if c[2].get('limit') == S.CHAT_PAGE], [c[2] for c in reads()])
del t3.threads['mcp:one']['items'][-2:]; t3.threads['mcp:one']['updated'] = t3.now()
w.look()
ok('words taken back in T3 go from the file too', said(chat('mcp:one'))[-1] == ('you', 'Make the squares bigger'), said(chat('mcp:one'))[-2:])
t3.say('cli:long', 'mcp', 'Keep the hedge', read=False); t3.say('cli:long', 'claude', 'Still digging.', say=True); w.look()
had = 'read' in chat('cli:long')['items'][-2]
t3.read_all('cli:long')
for k in range(S.CHAT_TAIL - 1): t3.say('cli:long', 'claude', 'Step %d' % k, say=True)      # a page of new words ends right before it
w = S.Watcher(t3.claude, True); w.look()
i = next(i for i in chat('cli:long')['items'] if i['text'] == 'Keep the hedge')
ok('a message of yours Claude read while the watcher was away is marked read, whatever it said since', not had and i.get('read') is True and said(chat('cli:long'))[-1] == ('claude', 'Step %d' % (S.CHAT_TAIL - 2)), i)

# ---------- the one in view, followed between two looks ----------
t3.say('mcp:one', 'mcp', 'Use loam for the front beds', read=False)
w.look()
ok('a message Claude has not read yet says nothing of it', 'read' not in chat('mcp:one')['items'][-1], chat('mcp:one')['items'][-1])
t3.read_all('mcp:one')                                           # T3 changes nothing else of the thread for it
w.rest(0.7)
ok('not in view: it waits for the next look', 'read' not in chat('mcp:one')['items'][-1])
view('mcp:one')
w.rest(0.7)
ok('in view, it is followed: read, about half a second later', chat('mcp:one')['items'][-1].get('read') is True, (chat('mcp:one')['items'][-1], log()))
t3.say('mcp:one', 'claude', 'Loam it is.')
w.rest(0.7)
ok('and Claude\'s next word is there as fast', said(chat('mcp:one'))[-1] == ('claude', 'Loam it is.'))
t3.calls.clear(); w.rest(1.7)
ok('with nothing new it only looks, one message a time', t3.calls and not reads(), [c[1:] for c in t3.calls][:4])
view('mcp:one', ago=60000)
t3.say('mcp:one', 'claude', 'Nobody looks.')
w.rest(0.7)
ok('a minute after the city last said it, it is not followed any more', said(chat('mcp:one'))[-1] == ('claude', 'Loam it is.'))
t3.thread('cli:old', 'From last month', unlisted=True); t3.say('cli:old', 'user', 'Which soil?'); t3.say('cli:old', 'claude', 'Loam.')
view('cli:old'); w.look(); w.rest(0.7)
ok('one T3 no longer lists opens all the same', said(chat('cli:old')) == [('you', 'Which soil?'), ('claude', 'Loam.')], log())

# ---------- where it stands ----------
view('mcp:one')
r = t3.send('mcp:one', 'Then the paths. ' + 'p' * 1500, 'queue')
w.look(); d = chat('mcp:one')
ok('a message waiting in T3\'s queue, whole, by the turn it will be', d['queued'] == [{'run': r['runId'], 'text': 'Then the paths. ' + 'p' * 1500}], d.get('queued'))
t3.refuse['t3_queue'] = 'Not now.'; t3.say('mcp:one', 'claude', 'The hedge first.'); w.look(); d = chat('mcp:one')
ok('T3 not saying what waits in its queue holds nothing else back: the new words are there, and the queue as it last said', said(d)[-1] == ('claude', 'The hedge first.') and len(d.get('queued') or []) == 1, (said(d)[-1], d.get('queued'), log()[-200:]))
t3.refuse.clear()
t3.threads['mcp:one']['queue'].clear(); w.rest(0.7)
ok('gone from the queue, gone from the file', 'queued' not in chat('mcp:one'))
Q = [{'id': 'q1', 'header': 'Soil', 'question': 'Which soil?', 'options': [{'label': 'Loam', 'description': 'Holds water'}, {'label': 'Sand', 'description': ''}]}]
t3.ask('mcp:one', 'req-1', Q)
w.rest(0.7); d = chat('mcp:one')
ok('what Claude asks, with its choices, and its turn still going', d['status'] == 'waiting' and d['approval'] is False and d['asks'][0]['request'] == 'req-1' and d['asks'][0]['questions'][0]['options'][0]['label'] == 'Loam' and d['turn'] == 2, d.get('asks'))
t3.threads['mcp:one']['requests'].clear(); t3.threads['mcp:one'].update(status='waiting', background=[{'taskId': 'b1', 'kind': 'command', 'description': 'Run the tests', 'awaited': True}], updated=t3.now())
w.rest(0.7); d = chat('mcp:one')
ok('Claude waiting on its own tests is at work, its last word its answer for now', d['status'] == 'running' and d['bgWait'] is True and d['waits'] == ['Run the tests'] and d['turn'] == 0, {k: v for k, v in d.items() if k != 'items'})
t3.thread('cli:cut', 'Cut short'); t3.turn('cli:cut'); t3.say('cli:cut', 'user', 'Go'); t3.event('cli:cut', 'run_interrupt_result', 'Interrupted by the user.'); t3.over('cli:cut', 'interrupted')
t3.thread('cli:err', 'Broke'); t3.turn('cli:err'); t3.say('cli:err', 'user', 'Go'); t3.event('cli:err', 'error', 'API Error: 529 Overloaded', status='failed', title='Provider error'); t3.over('cli:err', 'failed')
w.look()
ok('why a turn stopped, in T3\'s words', chat('cli:cut')['stopped'] == {'why': SOME} and chat('cli:err')['stopped'] == {'why': 'API Error: 529 Overloaded'}, (chat('cli:cut').get('stopped'), chat('cli:err').get('stopped')))

# ---------- Stop, and another model ----------
t3.threads['mcp:one'].update(status='running', active=True, updated=t3.now()); w.look()
t3.calls.clear(); t3.cli.clear(); t3.signins.clear()
i = ask('stop', 'mcp:one'); w.rest(0.7); d = chat('mcp:one')
stop = [c for c in t3.calls if c[1] == 't3_thread_interrupt']
ok('Stop ends Claude\'s turn there, what it runs in the background too, as Stop does in T3', len(stop) == 1 and stop[0][2]['threadId'] == 'mcp:one' and stop[0][2]['stop'] is True and d['status'] == 'interrupted' and d['turn'] == 0, (stop, d['status'], log()))
ok('by an agent signed in at full access for it, its keys gone after', stop[0][0].startswith('full-') and t3.signins == ['register', 'approval', 'decision', 'token'] and [v['label'] for v in t3.sessions.values()] == ['Nullovation City watcher'], (t3.signins, t3.sessions))
ok('how it went is said in the conversation\'s file, and the ask is gone', d['asked'] == {'id': i, 'do': 'stop', 'ok': True, 'at': d['asked']['at']} and not list(SUB.glob('chat-ask-*.json')), d.get('asked'))
ask('stop', 'mcp:one', ago=90000); t3.calls.clear(); w.rest(0.7)
ok('a Stop from a minute and a half ago stops nothing: that turn is over', not [c for c in t3.calls if c[1] == 't3_thread_interrupt'] and not list(SUB.glob('chat-ask-*.json')))
t3.refuse['t3_thread_interrupt'] = 'No.'; ask('stop', 'mcp:one'); w.rest(0.7)
ok('one T3 refuses says why', chat('mcp:one')['asked']['ok'] is False and chat('mcp:one')['asked']['why'] == 'No.', chat('mcp:one')['asked'])
t3.refuse.clear()
ask('agent', 'mcp:one', provider='claudeAgent', model='claude-sonnet-5-6', effort='medium', ultracode=True); w.rest(0.9)
conf = [c['args'] for c in t3.cli if c['args'][:2] == ['thread', 'configure']]
ok('another model for the conversation, with its effort and Ultracode', conf == [['thread', 'configure', 'mcp:one', '--provider', 'claudeAgent', '--model', 'claude-sonnet-5-6', '--option', 'effort=medium', '--option', 'ultracode=true', '--json']]
   and chat('mcp:one')['agent']['model'] == 'claude-sonnet-5-6' and chat('mcp:one')['agent']['effort'] == 'medium' and chat('mcp:one')['asked']['ok'], (conf, chat('mcp:one').get('agent')))
for bad in ({'do': 'agent', 'thread': 'mcp:one', 'provider': 'x y', 'model': 'z'}, {'do': 'agent', 'thread': 'mcp:one', 'provider': 'claudeAgent', 'model': 'claude-sonnet-5-6', 'effort': 'ultra'}, {'do': 'say', 'thread': 'mcp:one'}, {'do': 'stop', 'thread': '../x'}):
    ask(bad.pop('do'), bad.pop('thread'), **bad)
t3.calls.clear(); t3.cli.clear(); w.rest(0.7)
ok('an ask for anything else, or for no thread T3 would know, does nothing', not t3.cli and not [c for c in t3.calls if c[1] == 't3_thread_interrupt'] and not list(SUB.glob('chat-ask-*.json')), t3.cli)

# ---------- a document or a picture a conversation names, for the city to open (Everything Else in T3, Round 1, C1) ----------
import struct, zlib
def png(path):
    c = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', 2, 2, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(b'\0' * 14)) + c(b'IEND', b''))
docs = t3.garden / 'Garden docs'; docs.mkdir()
(docs / 'plan.md').write_text('# The plan\n\nSee [the beds](beds.md#grid) and ![](shot.png).', encoding='utf-8')
(docs / 'beds.md').write_text('Beds: \u0623\u0631\u0636', encoding='utf-8'); (docs / 'secret.md').write_text('Nobody named this', encoding='utf-8'); (docs / 'keys.json').write_text('{}', encoding='utf-8')
png(docs / 'shot.png'); (docs / 'not.png').write_text('words', encoding='utf-8'); (docs / 'long.md').write_text('x' * (2 * 1024 * 1024 + 1), encoding='utf-8')
f = lambda name: str(docs / name)
t3.turn('mcp:one')
t3.say('mcp:one', 'claude', 'It is in [the plan](<' + f('plan.md').replace('\\', '/').replace(' ', '%20') + '>), with ' + ', '.join(f(n) for n in ('not.png', 'gone.md', 'long.md', 'keys.json')) + '.')
t3.over('mcp:one'); w.look()
def bring(path, tid='mcp:one', **o):
    i = ask('file', tid, path=path, **o); w.rest(0.7)
    out = SUB / (i + '.done.json'); d = json.loads(out.read_text(encoding='utf-8')) if out.exists() else None
    if d: out.unlink()
    return d and {k: v for k, v in d.items() if k in ('ok', 'text', 'file', 'why')}
t3.signins.clear(); t3.calls.clear()
refused = lambda x: bool(x) and x['ok'] is False and bool(x.get('why')) and 'text' not in x and 'file' not in x
ok('the watcher says it brings a document', json.loads((SUB / 'watch.json').read_text(encoding='utf-8')).get('docs') == 1)
ok('a file nobody named there is not read, and neither is one a document names before it was opened', all(refused(x) for x in (bring(f('secret.md')), bring(f('beds.md')), bring(f('plan.md'), 'cli:long'))))
got = bring(f('plan.md')); ok('a document Claude links comes whole, its address written the way a link is', got == {'ok': True, 'text': '# The plan\n\nSee [the beds](beds.md#grid) and ![](shot.png).'}, got)
got = bring(f('beds.md')); ok('then the ones it links to, beside it', got == {'ok': True, 'text': 'Beds: \u0623\u0631\u0636'}, got)
(docs / 'beds.md').write_text('Changed', encoding='utf-8'); ok('as it is now, not as it was', bring(f('beds.md')) == {'ok': True, 'text': 'Changed'})
got = bring(f('shot.png')); ok('a picture as a copy the city can show', got and got['ok'] and (SUB / 'files' / got['file']).read_bytes() == (docs / 'shot.png').read_bytes(), got)
got = [bring(f(n)) for n in ('not.png', 'gone.md', 'long.md')]
ok('what cannot be shown says why', all(refused(x) for x in got) and len({x['why'] for x in got}) == 3, got)
old = SUB / 'chats' / 'mcp_one.json'; d = chat('mcp:one'); d.pop('files'); d['items'] = []; old.write_text(json.dumps(d), encoding='utf-8'); w.chats.kept.pop('mcp:one'); w.chats.beside.clear()
ok('a conversation kept by a watcher from before is read whole first', (bring(f('plan.md')) or {}).get('ok') is True, log()[-300:])
t3.calls.clear()
got = [bring(x) for x in (f('keys.json'), '\\\\server\\share\\plan.md', 'plan.md', '', 7)] + [bring(f('plan.md'), ago=20 * 60_000)]
ok('no other kind of file, no other computer\'s, and no old ask', got == [None] * 6 and not list(SUB.glob('chat-ask-*.json')), got)
ok('and T3 is asked nothing for any of it', not t3.signins and not [c for c in t3.calls if c[1] != 't3_thread_read' and 'configure' not in c[1] and c[1] != 't3_queue'], [c[1] for c in t3.calls][:9])

# ---------- its files ----------
t3.close(); w.look()
ok('T3 closed, the conversations stay to read', len(list((SUB / 'chats').iterdir())) == 5 and said(chat('mcp:one')), len(list((SUB / 'chats').iterdir())))
t3.open(); old = SUB / 'chats' / 'cli_gone.json'
old.write_text('{}', encoding='utf-8'); os.utime(old, (time.time() - 30 * 86400,) * 2); w.chats.swept = 0; w.look()
ok('one nothing changed for three weeks goes', not old.exists() and (SUB / 'chats' / 'mcp_one.json').exists())
ok('no key that can write is kept, and nothing asked T3 as a web page', not any('full-' in f.read_text(encoding='utf-8', errors='replace') or 'own-' in f.read_text(encoding='utf-8', errors='replace') for f in t3.local.rglob('*') if f.is_file()) and t3.origins == 0)

# ---------- the helper: a reply, an answer ----------
def helper(ident, **o):
    d = {'app': 'nullovation-city', 'kind': 't3-send', 'version': 1, 'id': ident, 'at': int(time.time() * 1000), 'project': 'Garden planner', 'folder': str(t3.garden), 'title': '', **o}
    (SUB / ('send-' + ident + '.json')).write_text(json.dumps(d), encoding='utf-8')
    Helper(t3.env)('open', 'nullovation-t3:send/' + ident)
    f = SUB / (ident + '.done.json')
    got = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    f.unlink(missing_ok=True)
    return got
for tid in ('mcp:run', 'mcp:idle', 'mcp:ask'): t3.thread(tid)
t3.turn('mcp:run'); t3.turn('mcp:ask'); t3.ask('mcp:ask', 'req-2', Q)
t3.signins.clear()
a = helper('steer001', action='reply', mode='steer', thread='mcp:run', message='Use loam.')
it = t3.threads['mcp:run']['items'][-1]
ok('a message sent while Claude works joins its turn, and the city is told which message T3 made of it', a.get('ok') and a.get('steered') and a['delivery'] == 'steered' and a['message'] == it['messageId'] and a['run'] == it['runId'] and it['text'] == 'Use loam.', a)
ok('at full access, since T3 lets no narrower key into your threads, with its keys revoked', t3.signins == ['register', 'approval', 'decision', 'token'] and not [v for v in t3.sessions.values() if 'reply' in v['label']], t3.sessions)
a = helper('answer01', action='answer', thread='mcp:ask', request='req-2', answers={'q1': 'Loam'})
ok('an answer to Claude\'s question goes in too', a.get('ok') and a.get('answered') and t3.threads['mcp:ask']['answers'] == {'q1': 'Loam'}, a)
a = helper('start001', action='reply', mode='auto', thread='mcp:idle', message='Hello')
ok('to an idle one it starts a turn, through T3\'s command', a.get('ok') and a['delivery'] == 'started' and a['message'] == t3.threads['mcp:idle']['items'][-1]['messageId'], a)
a = helper('queue001', action='reply', mode='queue', thread='mcp:run', message='Then the paths.')
ok('Queue leaves it waiting, by the turn it will be', a.get('ok') and a['delivery'] == 'queued' and a['run'] == t3.threads['mcp:run']['queue'][-1]['queuedRunId'], a)
t3.refuse['t3_thread_send'] = 'Not now.'
a = helper('steer002', action='reply', mode='steer', thread='mcp:run', message='And water them.')
ok('a turn T3 will not steer: it goes as the next one, and says so', a.get('ok') and a.get('queued') is True and a['delivery'] == 'queued' and t3.threads['mcp:run']['queue'][-1]['whole'] == 'And water them.', a)
t3.refuse.clear(); t3.over('mcp:idle'); t3.cli.clear()
a = helper('model001', action='reply', mode='auto', thread='mcp:idle', message='Go on', provider='claudeAgent', model='claude-fable-5-2', effort='low')
ok('a reply with another model just picked has T3 change it first', a.get('ok') and [c['args'][:2] for c in t3.cli] == [['thread', 'configure'], ['thread', 'send']] and t3.threads['mcp:idle']['agent']['model'] == 'claude-fable-5-2', (a, t3.cli))
t3.over('mcp:idle'); t3.refuse['configure'] = 'That model is not offered.'
a = helper('model002', action='reply', mode='auto', thread='mcp:idle', message='Go on', provider='claudeAgent', model='claude-opus-9', effort='low')
ok('one T3 will not change it to goes on as it was, and says why', a.get('ok') and 'That model is not offered.' in a.get('agentWhy', '') and t3.threads['mcp:idle']['agent']['model'] == 'claude-fable-5-2', a)
t3.refuse.clear()
t3.sessions['left'] = {'token': 'full-x', 'label': 'Nullovation City reply abc123', 'issuedAt': '2026-01-01T00:00:00.000Z'}
t3.sessions['fresh'] = {'token': 'full-y', 'label': 'Nullovation City reply def456', 'issuedAt': t3.now()}
helper('steer003', action='reply', mode='steer', thread='mcp:run', message='One more')
ok('a key a broken run left behind goes with the next one, and one another reply uses this moment stays', 'left' not in t3.sessions and 'fresh' in t3.sessions, t3.sessions)
a = helper('empty001', action='answer', thread='mcp:ask', request='req-1', answers={'q1': ''})
ok('an empty answer is refused, and nothing runs', a['ok'] is False, a)
a = helper('shout001', action='reply', mode='shout', thread='mcp:run', message='x')
ok('a way to reply T3 does not know is refused', a['ok'] is False and bool(a['error']), a)
ok('the model a conversation runs on, Ultracode with it when it is on', S.model_selection({'instanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'options': [{'id': 'effort', 'value': 'high'}, {'id': 'ultracode', 'value': True}]}) == {'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'high', 'ultracode': True}
   and 'ultracode' not in (S.model_selection({'instanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'options': {'effort': 'low'}}) or {}), S.model_selection({'instanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'options': [{'id': 'effort', 'value': 'high'}, {'id': 'ultracode', 'value': True}]}))
t3.close()
a = helper('down0001', action='reply', mode='steer', thread='mcp:run', message='Hello?')
ok('T3 closed: it says so, marked down', a.get('ok') is False and a.get('down') is True, a)
print('no console errors (this pass has no browser)')
