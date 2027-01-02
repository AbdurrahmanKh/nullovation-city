"""Pass 184: the Claude account the city uses (his task "Let me pick which Claude account the city uses"; Claude Account,
Round 1). T3 can hold more than one Claude, each signed in to its own account. The watcher says which Claudes T3 has, by
T3's names, and which one each thread runs on; the helper starts every new thread on the account he picked in the city,
T3's default too, and leaves a thread that runs on its own; each account's usage is kept apart. In the city the choice is
in the Claude menu, one press for T3's next Claude; the model list is that account's, a thread's row names its own, and
with one Claude nothing shows. What runs low or runs out names its account, in Proxima's news and on the Attack panel's line
(his task "Name the account that ran out"). First the helper and the watcher against a T3 held in memory (fake_t3.py), then the city
with a Claude folder held in memory."""
import json, os, pathlib, runpy, struct, time, zlib
from playwright.sync_api import sync_playwright
from testkit import Helper, FILE, ROOT, SHOTS, TEST_CITY, open_settings, close_settings, until, work_dir, ready
from fake_t3 import FakeT3

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

# ---------- the helper and the watcher ----------
t3 = FakeT3(work_dir(prefix='nc-account-'))
SUB = t3.claude / 't3'
MINE, WORK = 'claudeAgent', 'claudeAgent_work'
work_home = t3.work / 'work-claude'
logs, caches = t3.t3home / 'userdata' / 'logs' / 'provider', t3.t3home / 'caches'
for d in (logs, caches, t3.home / '.claude' / 'projects' / 'a', work_home / 'projects' / 'b'): d.mkdir(parents=True, exist_ok=True)
FIVE = ['low', 'medium', 'high', 'xhigh', 'max']
def model(mid): return {'id': mid, 'label': 'Claude ' + mid, 'options': [{'id': 'effort', 'values': FIVE, 'default': 'medium'}, {'id': 'ultracode', 'values': [False, True]}]}
def claude(pid, name, ids): return {'providerInstanceId': pid, 'driverKind': 'claudeAgent', 'displayName': name, 'models': [model(i) for i in ids]}
ATLAS = claude(MINE, 'Atlas', ['claude-fable-5-2', 'claude-opus-5-6', 'claude-haiku-5-6'])
BIRCH = claude(WORK, 'Birch', ['claude-opus-5-6', 'claude-sonnet-5-6', 'claude-haiku-5-5'])
CODEX = {'providerInstanceId': 'codex', 'driverKind': 'codex', 'displayName': 'Codex', 'models': [{'id': 'gpt-6.3-astra', 'label': 'GPT 6.3'}]}
t3.caps = {'providers': [CODEX, ATLAS, BIRCH]}
settings = t3.t3home / 'userdata' / 'settings.json'
def t3_settings(default=(MINE, 'claude-opus-5-6', 'xhigh')):
    settings.write_text(json.dumps({'defaultModelSelection': {'instanceId': default[0], 'model': default[1], 'options': [{'id': 'effort', 'value': default[2]}]} if default else None,
        'providerInstances': {MINE: {'driver': 'claudeAgent'}, 'codex': {'driver': 'codex'}, WORK: {'driver': 'claudeAgent', 'displayName': 'Birch', 'config': {'homePath': str(work_home)}}}}), encoding='utf-8')
t3_settings()
H = Helper(t3.env)
def look():
    r = H('watch', '--once')
    f = SUB / 'watch.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else {'error': r.stderr.decode('utf-8', 'replace')[-400:]}
def send(ident, **o):
    d = {'app': 'nullovation-city', 'kind': 't3-send', 'version': 1, 'id': ident, 'at': int(time.time() * 1000), 'project': 'Garden planner', 'folder': str(t3.garden), 'title': 'A task', 'message': 'Do it.', **o}
    (SUB / ('send-' + ident + '.json')).write_text(json.dumps(d), encoding='utf-8')
    t3.cli.clear()
    H('open', 'nullovation-t3:send/' + ident)
    f = SUB / (ident + '.done.json')
    got = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    f.unlink(missing_ok=True)
    return got
def started():
    """What the last start named: (the Claude, the model, its options), or None when it named none: T3's own default."""
    c = next((c['args'] for c in t3.cli if c['args'][:2] == ['thread', 'start']), None)
    if c is None: return 'no start'
    return (c[c.index('--provider') + 1], c[c.index('--model') + 1], sorted(c[i + 1] for i, x in enumerate(c) if x == '--option')) if '--provider' in c else None
def pick(account): (SUB / 'account.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-account', 'version': 1, 'at': 1234, 'account': account}), encoding='utf-8')
on = lambda tid: t3.threads[tid]['agent']['instanceId']

t3.thread('cli:mine', 'On the first')
t3.thread('cli:other', 'On the second', agent={'instanceId': WORK, 'model': 'claude-sonnet-5-6', 'options': [{'id': 'effort', 'value': 'high'}]})
w = look()
ok('the watcher says which Claudes T3 has, in T3\'s order and by T3\'s names, no other agent among them', w.get('accounts') == [{'id': MINE, 'name': 'Atlas'}, {'id': WORK, 'name': 'Birch'}], w.get('accounts') or w)
ok('every Claude\'s models, each under its own', {m['provider'] for m in w['models']} == {MINE, WORK} and len(w['models']) == 6, w['models'])
ok('each thread with the Claude it runs on', {r['id']: r['account'] for r in w['threads']} == {'cli:mine': MINE, 'cli:other': WORK}, w['threads'])
ok('and no account picked yet', w.get('account') == '' and w.get('accountAt') == 0, (w.get('account'), w.get('accountAt')))

# until he picks: as before
a = send('acct0001', provider=MINE, model='claude-fable-5-2', effort='high')
ok('until he picks, a start goes on the Claude it names', a.get('ok') and started() == (MINE, 'claude-fable-5-2', ['effort=high']), (a, started()))
a = send('acct0002')
ok('and one on T3\'s default names none: T3\'s own', a.get('ok') and started() is None, (a, started()))

# the pick
pick(WORK); w = look()
ok('his pick, written by the city, is said back by the watcher with its time', (w.get('account'), w.get('accountAt')) == (WORK, 1234), (w.get('account'), w.get('accountAt')))
a = send('acct0003', provider=MINE, model='claude-opus-5-6', effort='high')
ok('a start that names a Claude goes on the account he picked, its model and effort as asked', a.get('ok') and started() == (WORK, 'claude-opus-5-6', ['effort=high']) and on(a['thread']) == WORK and a.get('effort') == 'high', (a, started()))
a = send('acct0004', provider=MINE, model='claude-haiku-5-6', effort='low')
ok('a model that account lists in another version goes as its own of that kind', started() == (WORK, 'claude-haiku-5-5', ['effort=low']), started())
a = send('acct0005', provider=MINE, model='claude-fable-5-2', effort='max', ultracode=True)
ok('one it does not list at all goes as asked, for T3 to say', started() == (WORK, 'claude-fable-5-2', ['effort=max', 'ultracode=true']), started())
a = send('acct0006')
ok('T3\'s default goes on the account he picked, with the default\'s own model and effort (A1)', a.get('ok') and started() == (WORK, 'claude-opus-5-6', ['effort=xhigh']) and on(a['thread']) == WORK, (a, started()))
ok('and is still T3\'s default to the city: its answer names no effort', 'effort' not in a and 'ultracode' not in a, a)
t3.projects[0]['defaultModelSelection'] = {'instanceId': MINE, 'model': 'claude-haiku-5-6', 'options': [{'id': 'effort', 'value': 'low'}]}
H('watch', '--once'); a = send('acct0007')
ok('a T3 project\'s own default wins over the PC\'s, there too', started() == (WORK, 'claude-haiku-5-5', ['effort=low']), started())
t3.projects[0].pop('defaultModelSelection'); t3_settings(('codex', 'gpt-6.3-astra', 'high')); H('watch', '--once'); a = send('acct0008')
ok('a default that is another agent\'s stays T3\'s own', a.get('ok') and started() is None, (a, started()))
a = send('acct0009', provider='codex', model='gpt-6.3-astra')
ok('and a start that names another agent goes as it came', started() == ('codex', 'gpt-6.3-astra', []), started())
t3_settings((WORK, 'claude-sonnet-5-6', 'high')); H('watch', '--once'); a = send('acct0010')
ok('a default already on that account is left to T3', a.get('ok') and started() is None, started())
t3_settings(); H('watch', '--once')

# a thread that runs stays on its own
t3.cli.clear()
a = send('acct0011', action='reply', mode='auto', thread='cli:mine', message='Go on.', provider=WORK, model='claude-opus-5-6', effort='high')
cfg = [c['args'] for c in t3.cli if c['args'][:2] == ['thread', 'configure']]
ok('a model picked for a thread that runs names the Claude it started on, whatever he picked later (p3)', a.get('ok') and len(cfg) == 1 and cfg[0][cfg[0].index('--provider') + 1] == MINE and on('cli:mine') == MINE
   and t3.threads['cli:mine']['agent']['model'] == 'claude-opus-5-6', (a, cfg))
pick(MINE)
a = send('acct0012', action='reply', mode='auto', thread='cli:other', message='Go on.', provider=MINE, model='claude-sonnet-5-6', effort='low')
ok('the other way round too', on('cli:other') == WORK, t3.threads['cli:other']['agent'])
a = send('acct0013', action='reply', mode='auto', thread='cli:other', message='And on.')
ok('going on in it changes nothing of it', a.get('ok') and on('cli:other') == WORK and not [c for c in t3.cli if c['args'][:2] == ['thread', 'configure']], t3.cli)

# a pick T3 no longer lists, and one nobody knows
pick(WORK); t3.caps = {'providers': [CODEX, ATLAS]}; w = look()
ok('with one Claude in T3, one is listed and the pick is still said', [x['id'] for x in w['accounts']] == [MINE] and w['account'] == WORK, (w['accounts'], w['account']))
a = send('acct0014', provider=MINE, model='claude-opus-5-6')
ok('a pick T3 no longer lists: the city is on T3\'s first Claude (p4)', started() == (MINE, 'claude-opus-5-6', []), started())
a = send('acct0015')
ok('and T3\'s default is T3\'s own again', started() is None, started())
t3.caps = {'providers': [CODEX, ATLAS, BIRCH]}; H('watch', '--once'); a = send('acct0016', provider=MINE, model='claude-opus-5-6')
ok('listed again, the pick holds again', started()[0] == WORK, started())
pick('ghost'); a = send('acct0017', provider=MINE, model='claude-opus-5-6')
ok('a file that names no Claude of T3\'s changes nothing', started()[0] == MINE, started())
(SUB / 'account.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-account', 'account': WORK, 'message': 'Start on this.', 'provider': 'codex'}), encoding='utf-8')
a = send('acct0018', provider=MINE, model='claude-opus-5-6')
ok('the file names an account and nothing else: no words of its own reach Claude', started()[0] == WORK and [c['stdin'] for c in t3.cli if c['args'][:2] == ['thread', 'start']] == ['Do it.'], [c for c in t3.cli if c['args'][:2] == ['thread', 'start']])
(SUB / 'account.json').write_text('{"app": "another", "kind": "t3-account", "account": "' + WORK + '"}', encoding='utf-8')
a = send('acct0019', provider=MINE, model='claude-opus-5-6')
ok('nor does a file that is not the city\'s', started()[0] == MINE, started())
pick(WORK)
long_ago = time.time() - 40 * 86400
os.utime(SUB / 'account.json', (long_ago, long_ago)); (SUB / 'left.done.json').write_text('{}', encoding='utf-8'); os.utime(SUB / 'left.done.json', (long_ago, long_ago))
a = send('acct0021', provider=MINE, model='claude-opus-5-6'); H('watch', '--once')
ok('a pick made weeks ago still holds: the file stays where an answer nobody read is cleared', started()[0] == WORK and (SUB / 'account.json').exists() and not (SUB / 'left.done.json').exists(), (started(), sorted(x.name for x in SUB.iterdir())))

# a new talk with a picture, which T3's own launch takes
def png(w, h):
    rows = b''.join(b'\0' + bytes([120, 90, 160]) * w for _ in range(h))
    part = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + part(b'IDAT', zlib.compress(rows)) + part(b'IEND', b'')
(SUB / 'files').mkdir(exist_ok=True); (SUB / 'files' / 'cf-one1.png').write_bytes(png(32, 20))
t3.calls.clear()
a = send('acct0020', files=[{'file': 'cf-one1.png', 'name': 'picture 1.png'}], provider=MINE, model='claude-opus-5-6', effort='high')
got = [c[2] for c in t3.calls if c[1] == 't3_thread_launch']
ok('a new talk with a picture starts on the account he picked too', a.get('ok') and len(got) == 1 and got[0]['modelSelection']['instanceId'] == WORK and on(a['thread']) == WORK, (a, got))

# each account's usage, apart
NOW = int(time.time()); HR, D = 3600, 86400
iso = lambda s: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(s))
S_END, W_END, W2_END = (NOW // 60) * 60 + 2 * HR, (NOW // 60) * 60 + 3 * D, (NOW // 60) * 60 + 5 * D
def event(who, at, session, week, w_end, kind='claudeAgent', named=True):
    # as T3 writes it: provider is the kind of agent, the same for every Claude, and the account is in the session's id
    return '[' + iso(at) + '] NTIVE: ' + json.dumps({'provider': kind, 'protocol': 'claude-agent-sdk.query', **({'providerSessionId': 'provider-session:provider-instance:' + who + ':thread:mcp%3Aone:two'} if named else {}), 'event': {'payload': {'type': 'rate_limit_event', 'rate_limit_info': {'status': 'allowed', 'unifiedWindows': {
        'five_hour': {'utilization': session, 'resetsAt': S_END, 'status': 'allowed'}, 'seven_day': {'utilization': week, 'resetsAt': w_end, 'status': 'allowed'}}}, 'written_at': iso(at)}}}) + '\n'
def msg(mid, cwd, out):
    return json.dumps({'type': 'assistant', 'timestamp': iso(NOW - 60), 'cwd': cwd, 'message': {'id': mid, 'model': 'claude-opus-5-5', 'usage': {'input_tokens': 0, 'output_tokens': out}}}) + '\n'
(logs / 'events.one.log').write_text(event(MINE, NOW - 600, .70, .63, W_END) + event(WORK, NOW - 500, .12, .06, W2_END) + event('codex', NOW - 400, .99, .99, W_END, kind='codex') + event(WORK, NOW - 300, .98, .98, W_END, named=False), encoding='utf-8')
(t3.home / '.claude' / 'projects' / 'a' / 's1.jsonl').write_text(msg('m1', 'C:\\Work\\Garden', 300) + msg('m2', 'C:\\Work\\Other', 100), encoding='utf-8')
(work_home / 'projects' / 'b' / 's2.jsonl').write_text(msg('m3', 'C:\\Work\\Office', 500), encoding='utf-8')
u = look().get('usage') or {}
by = (u.get('by') or {}).get(WORK) or {}
ok('the usage is T3\'s first Claude\'s, by its own words only', u.get('account') == MINE and u['session']['used'] == 70 and u['week'] == {'used': 63, 'resets': W_END * 1000}, u)
ok('the other Claude\'s is kept apart, with a week of its own; another agent\'s words, and those that name no account, count for nobody', by.get('session', {}).get('used') == 12 and by.get('week') == {'used': 6, 'resets': W2_END * 1000} and list(u['by']) == [WORK], u.get('by'))
ok('each account\'s part by folder comes from its own transcripts', {x['folder']: x['n'] for x in u['parts']} == {'C:\\Work\\Garden': 750, 'C:\\Work\\Other': 250} and {x['folder']: x['n'] for x in by['parts']} == {'C:\\Work\\Office': 1000}, (u.get('parts'), by.get('parts')))
(caches / (WORK + '.json')).write_text(json.dumps({'usageLimits': {'checkedAt': iso(NOW - 20), 'windows': [{'id': 'five_hour', 'usedPercent': 31, 'resetsAt': iso(S_END)}, {'id': 'seven_day', 'usedPercent': 9, 'resetsAt': iso(W2_END)}]}}), encoding='utf-8')
u = look()['usage']
ok('T3\'s own cache of an account counts for that account alone', u['by'][WORK]['session']['used'] == 31 and u['by'][WORK]['week']['used'] == 9 and u['session']['used'] == 70 and u['week']['used'] == 63, u)
kept = json.loads((t3.local / 'Nullovation City' / 't3-usage.json').read_text(encoding='utf-8'))
ok('kept by account, in AppData', set(kept.get('by') or {}) == {MINE, WORK}, kept)
# 1.3.13 took every Claude's words for T3's first one's: what it kept is put right from the log, once
mixed = {'at': NOW * 1000, 'by': {
    MINE: {'at': (NOW - 5) * 1000, 'outs': [{'at': (NOW - 900) * 1000, 'resets': (S_END - 9 * HR) * 1000}, {'at': (NOW - 90) * 1000, 'resets': W2_END * 1000, 'week': True}],
           'weeks': {str((W_END - 7 * D) * 1000): 72, str(W_END * 1000): 63, str(W2_END * 1000): 6},
           'windows': {'session': {'at': (NOW - 5) * 1000, 'resets': S_END * 1000, 'used': 12}, 'week': {'at': (NOW - 5) * 1000, 'resets': W2_END * 1000, 'used': 6}}},
    WORK: {'at': (NOW - 5 * HR) * 1000, 'outs': [], 'weeks': {str(W2_END * 1000): 6}, 'windows': {'week': {'at': (NOW - 5 * HR) * 1000, 'resets': W2_END * 1000, 'used': 6}}}}}
at_kept = t3.local / 'Nullovation City' / 't3-usage.json'
at_kept.write_text(json.dumps(mixed), encoding='utf-8'); (caches / (WORK + '.json')).unlink()
u = look()['usage']; by = (u.get('by') or {}).get(WORK) or {}
ok('a file kept by 1.3.13: the first Claude has its own session and week back', u['session']['used'] == 70 and u['week'] == {'used': 63, 'resets': W_END * 1000}, u)
ok('its weeks and what ran out are its own, and the older ones stay', [w['used'] for w in u['weeks']] == [72, 63] and [o['resets'] for o in u['outs']] == [(S_END - 9 * HR) * 1000], (u['weeks'], u['outs']))
ok('and the other one has the session it was missing', by.get('session', {}).get('used') == 12 and by.get('week') == {'used': 6, 'resets': W2_END * 1000}, by)
once = json.loads(at_kept.read_text(encoding='utf-8')); u = look()['usage']
ok('put right once: the next start reads it as it is', once.get('v') == 2 and json.loads(at_kept.read_text(encoding='utf-8')) == once and u['week']['used'] == 63, once)
# an account T3 asked about with no session running: it has one at 0, over, rather than none
at_kept.write_text(json.dumps({**once, 'by': {MINE: once['by'][MINE]}}), encoding='utf-8')
(logs / 'events.one.log').write_text(event(MINE, NOW - 600, .70, .63, W_END), encoding='utf-8')
(caches / (WORK + '.json')).write_text(json.dumps({'usageLimits': {'checkedAt': iso(NOW - 20), 'windows': [{'id': 'five_hour', 'usedPercent': 0}, {'id': 'seven_day', 'usedPercent': 9, 'resetsAt': iso(W2_END)}]}}), encoding='utf-8')
u = look()['usage']; s = u['by'][WORK].get('session') or {}
ok('an account with no session running says so', s.get('used') == 0 and s.get('resets', 1e15) <= NOW * 1000 and u['by'][WORK]['week']['used'] == 9, u['by'])
at_kept.write_text(json.dumps({'at': kept['at'], **kept['by'][MINE]}), encoding='utf-8')
(logs / 'events.one.log').unlink(); (caches / (WORK + '.json')).unlink()
u = look()['usage']
ok('what a watcher from before kept is T3\'s first Claude\'s', u['account'] == MINE and u['week']['used'] == 63 and 'by' not in u, u)

# what ran out of usage waits for its own account's hour (his task "Show a usage meter for each Claude account")
space = runpy.run_path(str(Helper.SCRIPT), run_name='helper')
reader = next(c for c in space.values() if isinstance(c, type) and 'usage_back' in vars(c))
said = {MINE: {'account': MINE, 'week': {'used': 100, 'resets': W_END * 1000}}, WORK: {'account': WORK, 'session': {'used': 100, 'resets': S_END * 1000}, 'week': {'used': 6, 'resets': W2_END * 1000}}}
one = object.__new__(reader); one.usage = type('Said', (), {'now': lambda self, first=None: said.get(first) or said[MINE]})()
ok('each account waits for its own usage, and one nothing is known of for no other\'s', [one.usage_back(k) for k in (MINE, WORK, 'claudeAgent_gone')] == [W_END * 1000, S_END * 1000, None], [one.usage_back(k) for k in (MINE, WORK, 'claudeAgent_gone')])

# ---------- the city ----------
src = (ROOT / 'tests' / 'test102_attack_experience.py').read_text(encoding='utf-8')
FAKE = src.split('FAKE = """')[1].split('"""')[0].replace('\\\\', '\\')
GARDEN = 'C:\\Users\\me\\garden'
def row(pid, mid, label): return {'provider': pid, 'id': mid, 'label': label, 'efforts': FIVE, 'effort': 'medium', 'ultracode': True}
MODELS = [row(MINE, 'claude-fable-5-2', 'Claude Fable 5.2'), row(MINE, 'claude-opus-5-6', 'Claude Opus 5.6'), row(MINE, 'claude-sonnet-5-6', 'Claude Sonnet 5.6'),
          row(WORK, 'claude-opus-5-6', 'Claude Opus 5.6'), row(WORK, 'claude-opus-5-5', 'Claude Opus 5.5'), row(WORK, 'claude-haiku-5-5', 'Claude Haiku 5.5')]
ACCTS = [{'id': MINE, 'name': 'Atlas'}, {'id': WORK, 'name': 'Birch'}]
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1500, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t184')) { sessionStorage.setItem('nc-t184', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg, 2000)
    ev = pg.evaluate
    shown = lambda sel: ev("s => { const e = document.querySelector(s); return !!e && !e.hidden && e.getBoundingClientRect().width > 0; }", sel)
    text = lambda sel: ev("s => { const e = document.querySelector(s); return e ? e.textContent : null; }", sel)
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    tid = ev(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(t => !t.done), at = Date.now(); p.links.push({{ id: 'l-g', label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }});
      t.threads = [{{ id: 'cli:one', env: 'env-1234', agent: 'Fable 5.2', effort: 'high', kind: 'build', title: 'One', at: at - 6e6, last: at - 18e5 }},
                   {{ id: 'cli:old', env: 'env-1234', agent: 'Opus 5.5', effort: 'high', kind: 'build', title: 'Old', at: at - 9e6, last: at - 8e6 }}]; window.changed(p); return t.id; }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    now = ev("() => Date.now()")
    s_end, w_end, w2_end = now + 2 * 3600000, now + 3 * 86400000, now + 5 * 86400000
    def usage(**o):
        return {'at': now, 'account': MINE, 'session': {'used': 70, 'resets': s_end}, 'week': {'used': 63, 'resets': w_end}, 'weeks': [], 'outs': [], 'parts': [{'folder': GARDEN, 'n': 1000}],
                'by': {WORK: {'at': now, 'account': WORK, 'session': {'used': 12, 'resets': s_end}, 'week': {'used': 6, 'resets': w2_end}, 'weeks': [], 'outs': [], 'parts': []}}, **o}
    def thread(t, account): return {'id': t, 'env': 'env-1234', 'title': t, 'status': 'completed', 'folder': GARDEN, 'model': 'claude-fable-5-2', 'account': account, 'updated': now - 60000, 'created': now - 6000000, 'background': 0}
    def watch(accounts=ACCTS, models=MODELS, threads=(), **o):
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.18', 'env': 'env-1234', 'threads': list(threads), 'models': models,
             'defaults': {'global': {'provider': MINE, 'model': 'claude-opus-5-6', 'effort': 'xhigh'}, 'projects': []}, 'using': 1, 'usage': usage(), **({'accounts': accounts} if accounts is not None else {}), **o}
        ev("(text) => { window.__sub.set('t3/watch.json', { text, t: Date.now() + (window.__ct++) }); }", json.dumps(d))
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)
    listed = lambda: ev("() => T3.AGENTS.filter(a => a.provider).map(a => [a.provider, a.id])")
    kept = lambda: ev("() => { const f = window.__sub.get('t3/account.json'); return f ? JSON.parse(f.text) : null; }")
    is_on = lambda: ev("() => (T3.account() || {}).id || null")

    # one Claude in T3: nothing changes
    watch(accounts=ACCTS[:1], models=MODELS[:3], account='', accountAt=0)
    ok('with one Claude in T3 there is no choice', is_on() is None and shown('#btnUsage'))
    pg.click('#btnUsage'); pg.wait_for_timeout(150)
    ok('and the Claude menu shows none, and no other account', shown('#usagePanel') and not shown('#cuAccount') and not ev("() => document.querySelectorAll('.cu-other').length"))
    ok('the model list is as it was', [m[1] for m in listed()] == ['claude-fable-5-2', 'claude-opus-5-6', 'claude-sonnet-5-6'], listed())
    pg.keyboard.press('Escape')
    full, lines = {'used': 100, 'resets': s_end}, lambda: ev("() => Usage.notices().map(x => [x.key, x.line])")
    watch(accounts=ACCTS[:1], models=MODELS[:3], account='', accountAt=0, usage=usage(session=full))
    alone = lines()
    ok('one that runs out names no account', len(alone) == 1 and 'Atlas' not in alone[0][1] and 'Atlas' not in ev("() => Usage.attackLine().textContent"), alone)

    # two Claudes, none picked: T3's first, as before
    watch(account='', accountAt=0)
    ok('with two, until he picks, the city is on T3\'s first Claude', is_on() == MINE and kept() is None, is_on())
    ok('the model list is one of each kind for that account only', listed() == [[MINE, 'claude-fable-5-2'], [MINE, 'claude-opus-5-6'], [MINE, 'claude-sonnet-5-6']], listed())
    pg.click('#btnUsage'); pg.wait_for_timeout(150)
    sw = lambda: ev("() => { const b = document.querySelector('#cuAccount'); return b && [b.dataset.account, b.textContent.trim(), b.disabled]; }")
    other = lambda: ev("() => [...document.querySelectorAll('.cu-other')].map(e => [e.dataset.account, e.textContent])")
    ok(f'the Claude menu names the account the city is on, by T3\'s name ({sw()})', sw() == [MINE, 'Atlas', False], sw())
    ok('its meters are that account\'s', '70%' in text('#usagePanel .cu-m') and text('#usageNum') == '70%', text('#usagePanel .cu-m'))
    o = other()
    ok(f'and the other account is one small line, by its name, with its own session and week ({o})', len(o) == 1 and o[0][0] == WORK and all(v in o[0][1] for v in ('Birch', '12%', '6%')), o)
    box = ev("() => { const a = document.querySelector('#cuAccount').getBoundingClientRect(), h = document.querySelector('#usagePanel .cu-h').getBoundingClientRect(); return [a.top >= h.top - 1, a.bottom <= h.bottom + 1, a.height]; }")
    ok(f'the switch sits in the panel\'s head, small ({box})', box[0] and box[1] and box[2] <= 30, box)
    pg.screenshot(path=str(SHOTS / '1840-claude-account.png'))

    # one press
    ev("() => { document.querySelector('#toast').textContent = ''; }")      # the word that answered connecting the folder
    pg.click('#cuAccount'); until(pg, lambda: kept() is not None, 3000)
    k = kept()
    ok('one press moves the city to T3\'s next Claude, at once', is_on() == WORK and sw() == [WORK, 'Birch', False], (is_on(), sw()))
    ok('and writes the pick for the helper: a file that names the account and nothing else', k and {x: k[x] for x in k if x not in ('at',)} == {'app': 'nullovation-city', 'kind': 't3-account', 'version': 1, 'account': WORK} and isinstance(k.get('at'), int), k)
    ok('with no toast, the panel still open and the focus on the switch', shown('#usagePanel') and not (text('#toast') or '').strip() and ev("() => document.activeElement && document.activeElement.id") == 'cuAccount', text('#toast'))
    ok('the model list is now that account\'s, one of each kind, the newest', listed() == [[WORK, 'claude-opus-5-6'], [WORK, 'claude-haiku-5-5']], listed())
    o = other()
    ok('the panel, the gauge and the airship\'s word follow the account', '12%' in text('#usagePanel .cu-m') and text('#usageNum') == '12%' and 'Birch' in ev("() => Usage.title()") and o[0][0] == MINE and all(v in o[0][1] for v in ('Atlas', '70%', '63%')), (text('#usagePanel .cu-m'), o))
    ok('with nothing known of which building used it there, none is guessed', not ev("() => (Usage.rows() || []).length"), ev("() => Usage.rows()"))
    pg.screenshot(path=str(SHOTS / '1841-claude-account-next.png'))
    ev(f"() => {{ T3.keepAgent(getProject('{gp}'), 'claude-opus-5-6'); }}")
    ok('a building\'s pick goes with the account', ev(f"() => [T3.agentOf(getProject('{gp}')).provider, T3.agentOf(getProject('{gp}')).id]") == [WORK, 'claude-opus-5-6'])
    watch(account='', accountAt=0)
    ok('a word of the watcher\'s from before the press does not take it back', is_on() == WORK, is_on())
    watch(account=WORK, accountAt=k['at'])
    pg.click('#cuAccount'); until(pg, lambda: (kept() or {}).get('account') == MINE, 3000)
    ok('the next press goes round to the first', is_on() == MINE and sw() == [MINE, 'Atlas', False] and listed()[0] == [MINE, 'claude-fable-5-2'], (is_on(), sw()))
    ok('where the building\'s pick is that account\'s again', ev(f"() => T3.agentOf(getProject('{gp}')).provider") == MINE)
    pg.keyboard.press('Escape')

    # a pick made in another window comes here, by what the helper reads
    watch(account=WORK, accountAt=kept()['at'] + 5)
    ok('a pick the watcher says, newer than this window\'s, is taken: the city shows what a start really follows', is_on() == WORK and listed()[0][0] == WORK, is_on())
    pg.reload(); ready(pg, 1500)
    if ev("() => ClaudeWork.state()") != 'on': open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    ok('a reload keeps the account and its models at once', is_on() == WORK and listed()[0][0] == WORK and text('#usageNum') == '12%', (is_on(), listed(), text('#usageNum')))

    # the account he picked is gone from T3, and back
    watch(accounts=ACCTS[:1], models=MODELS[:3], account=WORK, accountAt=9e15)
    ok('T3 no longer lists it: one Claude, no choice, the first one\'s models and usage', is_on() is None and listed()[0][0] == MINE and text('#usageNum') == '70%', (is_on(), listed()))
    watch(account=WORK, accountAt=9e15)
    ok('listed again, the pick holds again', is_on() == WORK and listed()[0][0] == WORK and text('#usageNum') == '12%', is_on())

    # a thread's row names the account it runs on
    watch(account=WORK, accountAt=9e15, threads=[thread('cli:one', MINE)])
    row_text = lambda t: ev("id => { const b = [...document.querySelectorAll('.t3-thread')].find(b => b.dataset.thread === id); return b ? b.querySelector('.t3-thread-where').textContent : null; }", t)
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(300); pg.click(f'li.task[data-id="{tid}"] .task-title'); pg.wait_for_timeout(300)
    one, old = row_text('cli:one'), row_text('cli:old')
    ok(f'a thread\'s row names the Claude it runs on, its own though the city is on the other ({one})', one and 'Atlas' in one and 'Birch' not in one and 'Fable 5.2' in one, one)
    ok('and one nobody said the account of names none', old and 'Atlas' not in old and 'Birch' not in old, old)
    ok('the task keeps it, for when the watcher no longer sees the thread', ev(f"() => getProject('{gp}').todos.find(t => t.id === '{tid}').threads.map(x => [x.id, x.account || null])") == [['cli:old', None], ['cli:one', MINE]],
       ev(f"() => getProject('{gp}').todos.find(t => t.id === '{tid}').threads"))
    watch(account=WORK, accountAt=9e15)
    ok('so its row still names it', 'Atlas' in (row_text('cli:one') or ''), row_text('cli:one'))
    pg.locator('.t3-thread-row').first.screenshot(path=str(SHOTS / '1842-thread-account.png'))

    # an account nobody said the usage of
    watch(account=WORK, accountAt=9e15, usage={k: v for k, v in usage().items() if k != 'by'})
    pg.keyboard.press('Escape'); ev("() => FullView.close && FullView.close()"); pg.wait_for_timeout(200)
    ok('an account whose usage nobody said shows none of another\'s, and the switch stays', shown('#btnUsage') and text('#usageNum') == '0%')
    pg.click('#btnUsage'); pg.wait_for_timeout(150)
    ok('its panel has the switch and the other account\'s line', sw() == [WORK, 'Birch', False] and not ev("() => document.querySelectorAll('#usagePanel .cu-m').length") and [x[0] for x in other()] == [MINE], (sw(), other()))
    pg.keyboard.press('Escape')

    # what ran out names its account (his task "Name the account that ran out")
    BIRCH_SAID = usage()['by'][WORK]
    both = lambda mine=None, work=None: usage(**(mine or {}), by={WORK: {**BIRCH_SAID, **(work or {})}})
    on = lambda who, u: watch(account=who, accountAt=9e15, usage=u)
    names = lambda s, yes, no: bool(s) and yes in s and no not in s
    for label, o in (('a session that is used up', {'session': full}), ('a week that is', {'week': {'used': 100, 'resets': w_end}}), ('a session that runs low', {'session': {'used': 85, 'resets': s_end}}),
                     ('a week that does', {'week': {'used': 91, 'resets': w_end}}), ('and one that is back', {'session': {'used': 100, 'resets': now - 5000}, 'outs': [{'at': now - 600000, 'resets': now - 5000}]})):
        on(WORK, both(work=o)); got = lines()
        ok(f'{label} names the account it is of', len(got) == 1 and names(got[0][1], 'Birch', 'Atlas'), got)
    ev("() => { MapView.deselect(); Gus.hush(); News.hide(); Proxima.hush(); Hold.setQuiet(false); Proxima._test.forget(); }")
    says = lambda: text('#pxSayText') if shown('#pxSay') else None
    on(WORK, both(mine={'session': full}, work={'session': full})); mine_too = lines()
    ok('her bubble says which one ran out', until(pg, lambda: names(says(), 'Birch', 'Atlas'), 8000), says())
    until(pg, "() => !document.querySelector('#pxSayText.typing')", 8000)
    pg.screenshot(path=str(SHOTS / '1843-account-ran-out.png'))
    on(MINE, both(mine={'session': full}, work={'session': full}))
    ok('moved to the other, which starts over in the same minute, the bubble names that one', until(pg, lambda: names(says(), 'Atlas', 'Birch'), 8000), says())
    ok('each account\'s news is its own, T3\'s first as it was with one Claude', lines()[0][0] == alone[0][0] != mine_too[0][0], (alone, mine_too, lines()))
    pg.click('#pxSayClose'); pg.wait_for_timeout(200)
    on(WORK, both(mine={'session': full}, work={'session': full}))
    ok('one heard says nothing of the other, which still waits', [x['key'] for x in ev("() => Proxima._test.queue()") if isinstance(x, dict) and x['kind'] == 'usage'] == [mine_too[0][0]], ev("() => Proxima._test.queue()"))
    ev("() => { Proxima.hush(); Hold.setQuiet(true); }")

    # the Attack panel's line
    line = lambda: text('#atkUsage')
    ev(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(300)
    ok(f'the Attack panel\'s line names it too ({line()})', names(line(), 'Birch', 'Atlas'), line())
    pg.screenshot(path=str(SHOTS / '1844-attack-account.png'))
    for label, o in (('the session where it stands', {'session': {'used': 34, 'resets': s_end}}), ('the week used up', {'week': {'used': 100, 'resets': w_end}}), ('no session running', {'session': {'used': 0, 'resets': now - 5000}})):
        on(WORK, both(work=o)); ok(f'{label}, by its account ({line()})', names(line(), 'Birch', 'Atlas'), line())
    on(MINE, both(mine={'session': full})); ok(f'and it follows the city to the other account ({line()})', names(line(), 'Atlas', 'Birch'), line())
    on(WORK, {k: v for k, v in usage().items() if k != 'by'})
    ok(f'an account nobody said the usage of: no session is claimed for it ({line()})', names(line(), 'Birch', 'Atlas') and not any(c.isdigit() for c in line()), line())
    ev("() => Attack.close()")
    ok('nothing of it travels with the city', 'claudeAgent_work' not in ev("() => JSON.stringify(DB.city)") and 'Birch' not in ev("() => JSON.stringify(DB)"))
    ctx.close()

    # a phone has no Claude folder: no choice
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1, has_touch=True, is_mobile=True)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg, 2000)
    ok('on a phone, which has no Claude folder, there is no account to pick', pg.evaluate("() => T3.account()") is None and not pg.is_visible('#btnUsage'))
    ctx.close(); b.close()
bad = [e for e in errors if 'favicon' not in e]
ok('no console errors', not bad, bad[:5])
