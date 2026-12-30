"""The Nullovation Cafe on the PC (Leaders' Hangout, Round 1, A1: "The city's watcher"): the T3 watcher starts Claude on the
cafe's talk each morning at the hour the city names, or the first time T3 is open after it, and whenever the city asks
for a break; in a folder of its own, on the model the city picked, one run at a time, its thread settled once its turn
has ended. Its words are the watcher's own. Then the skill's checker on a cafe talk and on how the leaders talk.
Against a T3 held in memory (fake_t3.py); nothing reaches the real T3."""
import importlib.util, json, os, pathlib, subprocess, sys, time
from testkit import ROOT, SKILLS, work_dir
from fake_t3 import FakeT3

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
REAL_ENV = dict(os.environ)
t3 = FakeT3(work_dir(prefix='nc-cafe-'))
os.environ.clear(); os.environ.update(t3.env)                     # this process lives in the made-up home from here on
spec = importlib.util.spec_from_file_location('nc_t3', SETUP)
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
assert S.home() == t3.home and S.local_dir().is_relative_to(t3.work) and S.t3_home() == t3.t3home, 'the setup must not see the real home'
SUB, INBOX = t3.claude / 't3', t3.claude / 'inbox'
watch = lambda: json.loads((SUB / 'watch.json').read_text(encoding='utf-8'))
starts = lambda: [c for c in t3.cli if c['args'][:2] == ['thread', 'start'] and c.get('ok')]   # the ones T3 took
ms = lambda: int(time.time() * 1000)
def config(on=True, hour='00:00', **o):
    (SUB / 'cafe.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-cafe', 'version': 1, 'at': ms(), 'on': on, 'hour': hour,
        'provider': 'claudeAgent', 'model': 'claude-sonnet-5-6', 'effort': 'medium', **o}), encoding='utf-8')
N = 0
def ask(ago=0, **o):
    global N
    N += 1
    (SUB / ('cafe-ask-a%03d.json' % N)).write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-cafe-ask', 'version': 1, 'id': 'a%03d' % N, 'at': ms() - ago, **o}), encoding='utf-8')
def talk(name='2026-12-30-0800-cafe.json', where='inbox'):
    (t3.claude / where).mkdir(parents=True, exist_ok=True)
    (t3.claude / where / name).write_text(json.dumps({'app': 'nullovation-city', 'kind': 'cafe-talk', 'version': 1, 'exchanges': [{'lines': [{'by': 'Gus Grimsby', 'text': 'Clean.'}, {'by': 'Quill', 'text': 'Noted.'}]}]}), encoding='utf-8')
def older(w, by=30000):                                           # the run began a while ago
    w.cafe.state['at'] -= by

w = S.Watcher(t3.claude, True)

# ---------- nothing until the city says the cafe stands ----------
w.look(); d = watch()
ok('the watcher says it writes the cafe\'s talks', d.get('cafe') == 1 and d['cafeState']['state'] == 'idle', d.get('cafeState'))
ok('its folder is its own, inside the Claude folder', pathlib.Path(d['cafeState']['folder']) == t3.claude / 'cafe', d['cafeState'])
ok('with no word from the city, nothing starts', not starts())
config(on=False); w.look()
ok('nor with the cafe not built', not starts() and watch()['cafeState']['state'] == 'idle')

# ---------- the morning's run ----------
config(hour='00:00'); w.look(); d = watch(); st = starts()
ok('past its hour, with T3 open, Claude is started once', len(st) == 1, [c['args'] for c in st])
a = st[0]['args'] if st else []
ok('in the cafe\'s own folder, which T3 gets as a project first', a[2:4] == [str(t3.claude / 'cafe'), '-'] and (t3.claude / 'cafe').is_dir() and any(c['args'][:2] == ['project', 'add'] and c['args'][2] == str(t3.claude / 'cafe') for c in t3.cli), a)
ok('on the model and effort the city picked', a[a.index('--provider') + 1] == 'claudeAgent' and a[a.index('--model') + 1] == 'claude-sonnet-5-6' and 'effort=medium' in a, a)
ok('titled as the cafe\'s talk', a[a.index('--title') + 1].startswith('Cafe talk, '), a)
said = st[0]['stdin'] if st else ''
ok('its words are the watcher\'s own: the cafe\'s talk, what to read and where it goes', said.startswith('# Cafe talk\n') and str(t3.claude / 'city' / 'cafe.json') in said and str(INBOX) in said and 'references/cafe.md' in said and 'cafe-talk' in said, said[:300])
ok('they say enough for a skill from before: never a report, the one who\'s watching, 16 lines', 'never a report' in said and "the one who's watching" in said and 'at most 16 lines' in said)
ok('no dash a build would refuse', '\u2014' not in said and '\u2013' not in said)
ok('it says Claude is writing', d['cafeState']['state'] == 'writing', d['cafeState'])
tid = w.cafe.state.get('thread')
w.look(); w.look()
ok('one run at a time: the next looks start nothing', len(starts()) == 1 and watch()['cafeState']['state'] == 'writing')
ok('kept beside the watcher, never in the Claude folder', (S.local_dir() / 't3-cafe.json').exists() and not (SUB / 't3-cafe.json').exists())

# ---------- its turn ends with the talk sent ----------
talk(); t3.over(tid); w.look()
ok('a turn just ended is given a moment, for the file to land', watch()['cafeState']['state'] == 'writing')
older(w); w.look(); d = watch()
ok('then it is over, and well: a talk reached the inbox', d['cafeState']['state'] == 'idle' and d['cafeState']['last']['ok'] is True and 'error' not in d['cafeState']['last'], d['cafeState'])
ok('its thread is put to settle', S.read_organize()[0].get(tid, {}).get('do') == 'settle' or t3.threads[tid].get('settled'), S.read_organize()[0])
w.look(); w.look()
ok('the same day, nothing more by the clock', len(starts()) == 1)
w2 = S.Watcher(t3.claude, True); w2.look()
ok('nor after the watcher starts again: the day is kept', len(starts()) == 1)

# ---------- a break the city asks for ----------
ask(); w.look()
ok('an ask starts Claude at once, the day\'s talk written or not', len(starts()) == 2 and watch()['cafeState']['state'] == 'writing', len(starts()))
ok('the ask is taken once', not list(SUB.glob('cafe-ask-*.json')))
tid2 = w.cafe.state['thread']
for f in INBOX.glob('*.json'): f.unlink()
ask(); w.look()
ok('an ask while one is being written waits its turn', len(starts()) == 2)
t3.over(tid2); older(w); w.look(); d = watch()
ok('a turn that ends with nothing sent says so', d['cafeState']['state'] == 'idle' and d['cafeState']['last']['ok'] is False and len(d['cafeState']['last']['error']) > 8, d['cafeState'])
w.look()
ok('then the ask that waited starts', len(starts()) == 3)
t3.over(w.cafe.state['thread']); talk('later.json', 'inbox/done'); older(w); w.look()
ok('a talk the city already took counts too', watch()['cafeState']['last']['ok'] is True, watch()['cafeState'])
ask(ago=11 * 60 * 1000); w.look()
ok('an ask over ten minutes old is left out', len(starts()) == 3)
(SUB / 'cafe-ask-zz.json').write_text(json.dumps({'app': 'another', 'kind': 't3-cafe-ask', 'at': ms()}), encoding='utf-8'); w.look()
ok('and one the city did not write', len(starts()) == 3)

# ---------- the hour, T3 closed, and what the city may ask for ----------
w.cafe.state.pop('day', None)
later = time.strftime('%H:%M', time.localtime(time.time() + 180))
if later > time.strftime('%H:%M'):                                # not in the last minutes of the day
    config(hour=later); w.look()
    ok('before its hour, nothing starts', len(starts()) == 3)
config(hour='00:00'); t3.close(); w.look(); d = watch()
ok('with T3 closed it waits', len(starts()) == 3 and d['running'] is False and d['cafeState']['state'] == 'idle', d.get('cafeState'))
t3.open(); w.look()
ok('and starts the first time T3 is open after its hour', len(starts()) == 4)
a = starts()[-1]['args']
t3.over(w.cafe.state['thread']); talk('again.json'); older(w); w.look()
w.cafe.state.pop('day', None); config(effort='low'); w.look(); a = starts()[-1]['args']
ok('never on low effort: T3\'s own default then', len(starts()) == 5 and '--provider' not in a, a)
t3.over(w.cafe.state['thread']); older(w); w.look()
w.cafe.state.pop('day', None); config(model='not a model!'); w.look(); a = starts()[-1]['args']
ok('a model T3 would not know is not passed on', len(starts()) == 6 and '--provider' not in a, a)
t3.over(w.cafe.state['thread']); older(w); w.look()
w.cafe.state.pop('day', None); t3.refuse['start'] = 'T3 is busy.'; w.look(); d = watch()
ok('a run T3 would not start is said', d['cafeState']['state'] == 'idle' and d['cafeState']['last']['ok'] is False and 'busy' in d['cafeState']['last']['error'], d['cafeState'])
n = len(starts()); w.look(); w.look()
ok('and not tried again at every look', len(starts()) == n)
t3.refuse.pop('start'); w.cafe.state['tried'] -= 11 * 60 * 1000; w.look()
ok('but again ten minutes later', len(starts()) == n + 1)
w.cafe.state['at'] -= 21 * 60 * 1000; w.look()
ok('a run that never ends is let go after twenty minutes', watch()['cafeState']['state'] == 'idle')
log = (S.local_dir() / 'last-t3-watch.txt').read_text(encoding='utf-8') if (S.local_dir() / 'last-t3-watch.txt').exists() else ''
ok('nothing of the cafe failed', 'The cafe failed' not in log, log[-400:])

# ---------- the skill's checker ----------
CHECK = SKILLS / 'nullovation-city' / 'scripts' / 'check_plan.py'
(t3.claude / 'city').mkdir(exist_ok=True)
(t3.claude / 'city' / 'summary.json').write_text(json.dumps({'leaders': [{'name': 'Gus Grimsby'}, {'name': 'Quill'}, {'name': 'Hana Harrow'}], 'projects': []}), encoding='utf-8')
for f in INBOX.glob('*.json'): f.unlink()
out_dir = t3.work / 'out'; out_dir.mkdir()
def check(data, send=False, name='2026-12-30-0800-cafe.json'):
    f = out_dir / name; f.write_text(json.dumps(data), encoding='utf-8')
    r = subprocess.run([sys.executable, str(CHECK)] + (['--send'] if send else []) + [str(f)], env=t3.env, capture_output=True, text=True, encoding='utf-8')
    return r.returncode, r.stdout
L = lambda by, text: {'by': by, 'text': text}
GOOD = {'app': 'nullovation-city', 'kind': 'cafe-talk', 'version': 1, 'exchanges': [{'lines': [L('Gus Grimsby', 'Not a wrapper on my street.'), L('Hana Harrow', 'The beds are on a grid now.'), L('Gus Grimsby', 'A grid. Good.')]},
    {'lines': [L('Quill', 'The one who\'s watching was up late.'), L('Gus Grimsby', 'Somebody has to be.')]}]}
rc, out = check(GOOD)
ok('a talk of exchanges of 2 to 4 lines by the city\'s leaders passes', rc == 0 and 'A cafe talk: 2 exchanges, 5 lines, 3 leaders.' in out, out)
rc, out = check({**GOOD, 'exchanges': [{'lines': [L('Gus Grimsby', 'Alone.')]}]})
ok('an exchange of one line is refused', rc == 1 and 'an exchange is 2 to 4' in out, out)
rc, out = check({**GOOD, 'exchanges': [{'lines': [L('Gus Grimsby', 'One.'), L('Quill', 'Two.'), L('Gus Grimsby', 'Three.'), L('Quill', 'Four.'), L('Gus Grimsby', 'Five.')]}]})
ok('and one of five', rc == 1 and 'an exchange is 2 to 4' in out, out)
rc, out = check({**GOOD, 'exchanges': [{'lines': [L('Gus Grimsby', 'One.'), L('Quill', 'Two.'), L('Gus Grimsby', 'Three.'), L('Quill', 'Four.')]}] * 5})
ok('more than 16 lines in all are refused', rc == 1 and 'a talk is 16 at most' in out, out)
rc, out = check({**GOOD, 'exchanges': [{'lines': [L('Mayor Nobody', 'Hello.'), L('Quill', 'Who?')]}]})
ok('a speaker who is no leader of the city is refused, by name', rc == 1 and '"Mayor Nobody", who is not a leader' in out, out)
rc, out = check({**GOOD, 'exchanges': [{'lines': [L('Quill', 'x' * 281), L('Gus Grimsby', 'Long.')]}]})
ok('a line too long for a bubble is refused', rc == 1 and '280 at most' in out, out)
rc, out = check({**GOOD, 'exchanges': [{'lines': [L('Quill', 'A dash \u2014 here.'), L('Gus Grimsby', 'No.')]}]})
ok('an em dash is refused, as everywhere', rc == 1 and 'em dash' in out, out)
rc, out = check(GOOD, send=True)
sent = list(INBOX.glob('*.json'))
ok('--send puts a checked talk into the inbox, whole', rc == 0 and 'SENT' in out and len(sent) == 1 and json.loads(sent[0].read_text(encoding='utf-8'))['kind'] == 'cafe-talk' and not list(INBOX.glob('*.part')), out)
rc, out = check({**GOOD, 'exchanges': []}, send=True)
ok('and nothing with an error', rc == 1 and 'NOT SENT' in out and len(list(INBOX.glob('*.json'))) == 1, out)
TALKS = {'app': 'nullovation-city', 'kind': 'leader-talks', 'version': 1, 'leaders': [{'name': 'Gus Grimsby', 'talks': 'Short sentences in plain words. A grumble before the point.'}]}
rc, out = check(TALKS, name='talks.json')
ok('how a leader talks passes', rc == 0 and 'How 1 leaders talk' in out, out)
rc, out = check({**TALKS, 'leaders': [{'name': 'Nobody', 'talks': 'x'}, {'name': 'Quill', 'talks': 'y' * 701}, {'name': 'Gus Grimsby'}]}, name='talks.json')
ok('not for someone who is no leader, past 700 characters, or with nothing written', rc == 1 and '"Nobody" is not a leader' in out and '700 at most' in out and 'needs "talks"' in out, out)
rc, out = check(TALKS, send=True, name='talks.json')
ok('and it is sent the same way', rc == 0 and 'SENT' in out, out)
ref = (SKILLS / 'nullovation-city' / 'references' / 'cafe.md').read_text(encoding='utf-8'); skill = (SKILLS / 'nullovation-city' / 'SKILL.md').read_text(encoding='utf-8')
ok('the skill points to its cafe file, which says what a talk is and how it is sent', 'references/cafe.md' in skill and '# Cafe talk' in skill and 'never a report' in ref and "The one who's watching" in ref and '"kind": "cafe-talk"' in ref and 'check_plan.py --send' in ref and '"kind": "leader-talks"' in ref)
ok('no dash in it', '\u2014' not in ref and '\u2013' not in ref)

os.environ.clear(); os.environ.update(REAL_ENV)
print('no console errors')
