"""A commit made by hand leaves the leader's card (his task "remove the commit option if I manually commit": "the leader
keep showing the commit anyway. maybe I need to detect if there is a commit or not."; Commits You Made Yourself, Round 1).

The city names the commit messages waiting on its cards in t3/commit-check.json; the T3 watcher looks for each in the
building's git, by its Summary, else by its files, all committed since and with nothing left; and answers in watch.json.
Then that commit's part goes and Claude's finish keeps a line with the commit's own name and id (A1), pushed or not (A2);
of several, only the ones left stay (A3). First the watcher against real repositories, T3 closed; then the city."""
import json, os, pathlib, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, work_dir

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

# ---------- the watcher, against real repositories ----------
SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-hand-'))
home, local, claude, repo, plain = work / 'home', work / 'local', work / 'Claude-Hooks', work / 'garden', work / 'plain'
for d in (home / '.claude', home / '.t3' / 'userdata', local, claude / 't3', repo / 'src', plain): d.mkdir(parents=True, exist_ok=True)
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1',
           GIT_AUTHOR_NAME='Test Person', GIT_AUTHOR_EMAIL='test@example.com', GIT_COMMITTER_NAME='Test Person', GIT_COMMITTER_EMAIL='test@example.com')
env.pop('T3CODE_HOME', None)
def git(*a, at=None):
    e = dict(env, GIT_COMMITTER_DATE=f'@{at} +0000', GIT_AUTHOR_DATE=f'@{at} +0000') if at else env
    return subprocess.run(['git', '-C', str(repo), *a], env=e, capture_output=True, text=True, encoding='utf-8').stdout.strip()
def put(name, text): (repo / name).write_text(text, encoding='utf-8')
now = int(time.time()); since = (now - 600) * 1000
git('init', '-q', '-b', 'main')
for n in ('src/a.js', 'src/b.js', 'src/c.js', 'log.md'): put(n, 'one\n')
git('add', '.'); git('commit', '-q', '-m', 'Beds on a grid (1.0.4)', at=now - 5000)
def look(commits, at=None):
    (claude / 't3' / 'commit-check.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 't3-commit-check', 'version': 1, 'at': at or int(time.time() * 1000), 'commits': commits}), encoding='utf-8')
    r = subprocess.run([sys.executable, str(SETUP), 'watch', '--once'], env=env, capture_output=True, text=True, encoding='utf-8', timeout=60)
    try: return json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))
    except Exception: return {'failed': r.stdout + r.stderr}
def ask(summary, files, n=0, folders=None, **kw): return {'key': 'a.json:0', 'n': n, 'summary': summary, 'files': files, 'folders': [str(f) for f in (folders or [repo])], 'since': since, **kw}
found = lambda d: [(c['n'], c['summary'], c['branch']) for c in d.get('commits', [])]
BEDS = ask('Beds on a grid (1.0.4)', ['src/a.js', 'log.md'])
d = look([BEDS])
ok('the watcher says it looks for commits, T3 closed too', d.get('committing') == 1 and d.get('running') is False, d)
ok('a commit from before the message, with the same Summary, is not it, and clean files alone are no commit', 'commits' not in d, d)
put('src/a.js', 'two\n'); put('log.md', 'two\n')
ok('nothing while the work waits uncommitted', found(look([BEDS])) == [])
git('add', 'src/a.js'); git('commit', '-q', '-m', 'my beds')
ok('a commit with one of its files, the other still changed, is not the whole of it', found(look([BEDS])) == [])
git('add', 'log.md'); git('commit', '-q', '-m', 'and the log')
d = look([BEDS])
ok('with every file committed and nothing left, it is found under his own words, by its files', [x[1:] for x in found(d)] == [('and the log', 'main')] and len(d['commits'][0]['id']) == 40, d)
put('src/a.js', 'three\n')
ok('a file changed again since is later work: the commit still counts', [x[1] for x in found(look([BEDS]))] == ['and the log'])
git('commit', '-q', '-am', 'beds  ON a grid (1.0.4)'); put('src/a.js', 'four\n')
ok('the same Summary is enough, whatever its case and spaces, with later work on the file', found(look([BEDS])) == [(0, 'beds  ON a grid (1.0.4)', 'main')])
git('checkout', '-q', '-b', 'side'); git('commit', '-q', '-am', 'Seeds sorted'); git('checkout', '-q', 'main')
two = [ask('Seeds sorted', ['src/b.js'], 0), ask('Water timed', ['src/c.js'], 1)]
ok('of two, only the one made; on another branch it says which', found(look(two)) == [(0, 'Seeds sorted', 'side')])
ok('in the second folder its building links, the first with no git', found(look([ask('Seeds sorted', [], folders=[plain, repo])])) == [(0, 'Seeds sorted', 'side')])
ok('from a folder inside the repository', found(look([ask('Seeds sorted', [], folders=[repo / 'src'])])) == [(0, 'Seeds sorted', 'side')])
ok('an ask over two minutes old is let be', found(look(two, at=int(time.time() * 1000) - 130000)) == [])
ok('junk in the ask does nothing', found(look([3, {}, {**two[0], 'since': 'x'}, {**two[0], 'folders': ['src', 'Z:/none']}, {**two[1], 'files': [':(glob)**', 7]}])) == [])
put('زرع.txt', 'x\n'); git('add', '.'); git('commit', '-q', '-m', 'an Arabic name')
ok('a file with an Arabic name', [x[1] for x in found(look([ask('Something else', ['زرع.txt'])]))] == ['an Arabic name'])

# ---------- the city ----------
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN = 'C:\\Users\\me\\garden'
A, B = 'a1' * 20, 'b2' * 20
def C(summary, *files): return {'summary': summary, 'description': '- One change', 'files': list(files)}
def S(session, state, **kw):
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, at: Date.now(), since: Date.now() - 120000, started: Date.now() - 300000{extra} }})"
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000})
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    js("() => { News._test.forget(); News._test.typeMs(0); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js(f"() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: 'C:\\\\Users\\\\me\\\\garden', icon: 'folder', shortcut: true }}); persistNow(); }}")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    beds = 'Draw the beds on a grid'
    seeds = js(f"() => getProject('{gp}').todos.find(t => !t.done && !t.archived && !t.repeat && t.text !== {json.dumps(beds)}).text")
    settle = lambda: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(300))
    def watch(commits=None, **kw):
        w = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'running': False, 'threads': [], 'committing': 1, **({'commits': commits} if commits else {}), **kw}
        js(f"() => {{ window.__sub.set('t3/watch.json', {{ text: JSON.stringify(Object.assign({json.dumps(w)}, {{ at: Date.now() }})), t: Date.now() }}); return T3.readWatch(); }}"); pg.wait_for_timeout(300)
    def drop(name, task, changes):
        d = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': task, 'summary': 'Work done', 'changes': changes}
        js(f"() => window.__sub.set('inbox/{name}', {{ text: {json.dumps(json.dumps(d))}, t: Date.now() }})"); settle(); settle()
    asked = lambda: js("() => window.__subjson('t3/commit-check.json')")
    done = lambda name: js(f"() => window.__sub.has('inbox/done/{name}') && !window.__sub.has('inbox/pending/{name}') ? window.__subjson('inbox/done/{name}').changes.map(c => c._settled) : null")
    def card():
        js("() => MapView.deselect()"); js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(500)
        r = js("() => { const b = document.querySelector('#bubble'); return { sums: [...b.querySelectorAll('.lc-commit-sum')].map(x => x.textContent), n: [...b.querySelectorAll('.lc-commit-n')].map(x => x.textContent), lines: [...b.querySelectorAll('.lc-committed')].map(x => x.textContent), ticks: b.querySelectorAll('.b-claude-tick').length }; }")
        return r
    bub = lambda: js(f"() => ClaudeInbox.count(getProject('{gp}'))")

    js(S('r1', 'working', task=beds, project='Garden planner')); settle()
    watch(committing=0)
    drop('one.json', beds, [{'do': 'done', 'task': beds}, {'do': 'commit', 'commits': [C('Beds on a grid (1.0.4)', 'src/beds.js', 'log.md')]}])
    js(S('r1', 'done', task=beds, project='Garden planner', reply='Beds are on a grid.')); settle()
    ok('a watcher from before is asked nothing', asked() is None)
    FLAGS = dict(running=True, using=1, trying=1, tuning=1, reviewing=1, several=1, ultracode=1, readFirst=1, waving=1, answering=1, stopping=1, chats=1)
    watch(**FLAGS, committing=0)
    ok('Settings says to run the T3 setup again for it', js("() => T3.watchWords()").endswith('Run the T3 setup again, and a commit you make yourself leaves the leader’s card.'))
    watch(**FLAGS)
    ok('and nothing once it looks for commits', 'setup again' not in js("() => T3.watchWords()"))
    watch(); settle()
    a = asked(); x = a and a['commits'][0]
    ok('the city asks the watcher after the message: its Summary, files, the folder its building links and when it was written',
       x and x['key'] == 'one.json:1' and x['n'] == 0 and x['summary'] == 'Beds on a grid (1.0.4)' and x['files'] == ['src/beds.js', 'log.md'] and x['folders'] == [GARDEN] and 0 <= a['at'] - x['since'] < 60000, a)
    c = card()
    ok('until it is found the card asks as before', c['sums'] == ['Beds on a grid (1.0.4)'] and c['lines'] == [] and c['ticks'] == 1, c)
    pg.screenshot(path=str(SH / 'test129_before.png'), clip=pg.query_selector('#bubble').bounding_box())
    watch([{'key': 'one.json:1', 'n': 0, 'id': A, 'summary': 'my beds', 'branch': 'main'}])
    c = card()
    ok('found in git, its part goes and Claude\'s finish keeps a line with the commit\'s own name and id (A1); Tick it stays', c == {'sums': [], 'n': [], 'lines': ['Committed: my beds, a1a1a1a on main.'], 'ticks': 1}, c)
    pg.screenshot(path=str(SH / 'test129_after.png'), clip=pg.query_selector('#bubble').bounding_box())
    ok('the pending file marks it committed and keeps the tick', js("() => window.__subjson('inbox/pending/one.json').changes.map(c => c._settled || '')") == ['', 'committed'])
    watch([{'key': 'one.json:1', 'n': 0, 'id': A, 'summary': 'my beds', 'branch': 'main'}]); settle()
    ok('said again, it is one line, and nothing more is asked', card()['lines'] == ['Committed: my beds, a1a1a1a on main.'] and asked()['commits'] == [], asked())

    # two commits, one made by hand (A3); the rest sent by the button alone
    drop('two.json', seeds, [{'do': 'commit', 'commits': [C('Seeds sorted', 'a.js'), C('Water timed', 'b.js')]}])
    ok('two commits are asked after one by one', [(x['key'], x['n']) for x in asked()['commits']] == [('two.json:0', 0), ('two.json:0', 1)], asked())
    watch([{'key': 'two.json:0', 'n': 0, 'id': B, 'summary': 'Seeds sorted', 'branch': 'main'}, {'key': 'two.json:0', 'n': 7, 'id': B}, {'key': 'gone.json:0', 'n': 0, 'id': B}, {'key': 'two.json:0', 'n': 1, 'id': 'no'}]); settle()
    left = js("() => { const e = ClaudeInbox.pending().find(x => x.name === 'two.json'); return ClaudeInbox.readCommits(e.changes[0]).map(c => c.summary); }")
    ok('of two only the one left stays, and is what the button sends', left == ['Water timed'] and [(x['key'], x['n']) for x in asked()['commits']] == [('two.json:0', 1)], left)
    sums = js(f"() => News._test.pages('{gp}', 'card').filter(x => x.moment === 'asks').length")
    ok('its page still waits on you', sums == 1, sums)
    n0 = bub()
    watch([{'key': 'two.json:0', 'n': 1, 'id': A, 'summary': 'Water timed', 'branch': 'main'}]); settle()
    pages = js(f"() => News._test.pages('{gp}', 'card').filter(x => x.moment === 'asks').length")
    ok('the last one made, the message goes to inbox/done and its page and the building\'s ? go with it', done('two.json') == ['committed'] and pages == 0 and bub() == n0 - 1, (done('two.json'), pages, n0, bub()))

    # Claude committing because he asked in the chat: gone too, with no watcher
    drop('three.json', seeds, [{'do': 'commit', 'commits': [C('Paths kept wide', 'c.js')]}])
    drop('four.json', seeds, [{'do': 'committed', 'commits': [{'id': B, 'summary': 'Paths kept wide'}], 'branch': 'main', 'pushed': True}])
    ok('Claude saying it committed, asked in the chat, takes the same message off the card', done('three.json') == ['committed'], done('three.json'))
    ok('nothing new in the city', js(f"() => !JSON.stringify(getProject('{gp}')).includes('my beds')"))
    b.close()
bad = [e for e in errors if 'favicon' not in e]
ok(f'no console errors ({bad[:3]})', not bad)
