"""Pass 152: what the T3 watcher keeps for an attack's tracks (his task "Show an attack as tracks, to see where its hours
went"). Each look notes what every task is at, and only a change is written: at work, its tests, waiting for you, waiting
its turn, tried, reviewed, merging, out of usage. With T3 closed nothing runs, and of the time the PC was off nothing is
known, but what waits for you waits all the same. How the states of a real attack turn into stretches is in test98, test111
and test115, where one runs; here the hours are the pass's own."""
import json, pathlib, runpy, types
from testkit import ROOT, work_dir

def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))

T3 = runpy.run_path(str(ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'), run_name='helper')
folder = pathlib.Path(work_dir(prefix='nc-tracks-')); (folder / 't3').mkdir()
MIN, T0 = 60000, 1_800_000_000_000
class Watch:                                              # a watcher, as far as the tracks go
    def __init__(self): self.w = types.SimpleNamespace(tracked=None, folder=folder)
    def __call__(self, run, at, closed=False): T3['Watcher'].tracks(self.w, [run], T0 + int(at * MIN), closed)
def new(**tasks): return {'state': 'running', 'merge': {}, 'finish': {}, 'tasks': {k: {'state': s, 'since': T0} for k, s in tasks.items()}}
said = lambda x: T3['track_words'](x).get('track', {}).get('s')
mins = lambda x: ' '.join(b[0] + (str(int(b[1:]) // 60) if b[1:] else '') for b in (said(x) or '').split())

# ---------- one task's evening ----------
watch, run = Watch(), new(beds='working')
beds = run['tasks']['beds']
watch(run, 0.05)
ok('a task starts on its track at the moment it was sent, not when it was first seen', T3['track_words'](beds) == {'track': {'at': T0, 's': 'w'}}, T3['track_words'](beds))
before = json.dumps(run); watch(run, 1); watch(run, 2)
ok('looks that find it the same write nothing', json.dumps(run) == before, run)
def goes(at, state, **k): beds.pop('why', None); beds.pop('back', None); beds.update(state=state, **k); watch(run, at)
now = lambda at: T0 + int(at * MIN)
goes(4, 'background', why='Run the passes the change needs'); goes(7, 'working'); goes(8, 'background', why='Wait for the page to build')
ok('its tests stand apart, and any other command of its own is its work', mins(beds) == 'w4 t3 w', said(beds))
goes(10, 'round'); goes(14, 'working'); goes(15, 'stopped', back=now(20)); goes(18, 'stopped', back=now(20))
ok('a round waits for you, and one the usage limit stopped waits for the usage', mins(beds) == 'w4 t3 w3 h4 w1 u', said(beds))
goes(21, 'stopped', back=now(20)); goes(22, 'working'); goes(25, 'done'); goes(27, 'trying'); goes(29, 'trying', why='Run the garden tests')
ok('once it is back it waits for you; and a try with what is merged is one stretch, its tests and all', mins(beds) == 'w4 t3 w3 h4 w1 u6 h1 w3 l2 y', said(beds))
goes(33, 'done'); run['merge'] = {'current': 'beds', 'state': 'merging'}; goes(34, 'merging')
for at, state in ((36, 'asks'), (37, 'merging'), (39, 'ready')): run['merge']['state'] = state; watch(run, at)
ok('its merge, which waits for you while it asks or is ready to read', mins(beds).endswith('y6 l1 m2 h1 m2 h'), said(beds))
run['merge'] = {'state': 'idle'}; goes(41, 'merged'); watch(run, 60)
ok('merged, its track is over', mins(beds) == 'w4 t3 w3 h4 w1 u6 h1 w3 l2 y6 l1 m2 h1 m2 h2' and not said(beds).endswith('h'), said(beds))

# ---------- the last step ----------
def on(a, b):
    for at in range(a, b + 1): watch(run, at)
fin = run['finish']; ok('the last step has none before it is asked for', said(fin) is None, fin)
run['state'] = 'finishing'; fin.update(sent=now(60), state='working'); watch(run, 60); on(61, 71); fin['state'] = 'stuck'; on(72, 79); fin['state'] = 'working'; watch(run, 80); fin['state'] = 'pushed'; run['state'] = 'finished'; watch(run, 81)
ok('then the full tests and the push, and what waited for you in it', mins(fin) == 'f12 h8 f1', said(fin))

# ---------- T3 closed, and the PC off ----------
watch, run = Watch(), new(a='working', b='waiting', c='starting', d='failed')
watch(run, 0)
ok('one that has not started, or never did, has no track', [said(run['tasks'][k]) for k in 'abcd'] == ['w', 'h', None, None], run['tasks'])
for at in (1, 2, 3): watch(run, at, closed=at > 1)
for at in (4, 5): watch(run, at)
ok('while T3 is closed nothing runs, but what waits for you waits', [mins(run['tasks'][k]) for k in 'ab'] == ['w2 -2 w', 'h'], [said(run['tasks'][k]) for k in 'ab'])
watch(run, 9); ok('a long look is no gap', mins(run['tasks']['a']) == 'w2 -2 w', said(run['tasks']['a']))
watch(run, 200); run['tasks']['a']['state'] = 'idle'; watch(run, 201)
ok('hours with no look, the PC off, count as nothing', mins(run['tasks']['a']) == 'w2 -2 w5 -191 w1 h' and mins(run['tasks']['b']) == 'h', [said(run['tasks'][k]) for k in 'ab'])
(folder / 't3' / 'watch.json').write_text(json.dumps({'at': now(202)}), encoding='utf-8')
run['tasks']['a']['state'] = 'working'; watch(run, 202); again = Watch(); again(run, 500)
ok('a new watcher knows from the last one\'s file when it left', mins(run['tasks']['a']).endswith('h1 w0 -298 w') or mins(run['tasks']['a']).endswith('h1 -298 w'), said(run['tasks']['a']))

# ---------- an attack that ran before tracks, and a very long one ----------
run = new(old='working'); watch = Watch(); (folder / 't3' / 'watch.json').unlink(); watch(run, 90)
ok('one at work since before the watcher kept any starts where it was first seen', T3['track_words'](run['tasks']['old'])['track'] == {'at': now(90), 's': 'w'}, run)
x = run['tasks']['old']
for i in range(1200): x['state'], x['why'] = ('background', 'tests') if i % 2 else ('working', ''); watch(run, 91 + i * 0.1)
ok('a track of a thousand short stretches is kept short, from its start to now', len(x['track']) <= T3['TRACK_MOST'] and x['track'][0][1] == now(90) and len(said(x)) < 6000, (len(x['track']), len(said(x))))
print('no console errors (this pass has no browser)')
