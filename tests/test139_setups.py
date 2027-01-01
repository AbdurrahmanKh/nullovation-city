"""An old setup on this PC (Check T3 Links, Round 1, C1): a line under the logo for each one with Get the setup, gone once
it has run, and a word from whoever holds the reports, in her bubble that opens by itself, once. First the setups
themselves: each says its number in what it writes, and Claude Code's leaves it in the folder as it runs.

And the setups updating themselves (his task "Let the T3 and Claude Code setups update themselves"): the watcher takes a
newer one only from the city's repository, never a lower number and never another file, and runs it keeping the folder;
in the city, the allow given once under the logo, the ask it writes, the line waiting meanwhile and coming back with why
when a try failed, the reports' holder saying it is done, and the switch in Settings, Links."""
import json, os, pathlib, re, subprocess, sys, time
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, ROOT, SHOTS, DATA, TEST_CITY, Helper, open_settings, close_settings, until, work_dir, fast_clock, pass_time
sys.path.insert(0, str(ROOT / 'tools'))
from without_notes import without_notes

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))
SETUP = {k: ROOT / 'src' / 'setup' / f for k, f in (('claude', 'nullovation-claude-status.py'), ('t3', 'nullovation-t3-links.py'))}
NUM = {k: int(re.search(r'^SETUP = (\d+)', f.read_text(encoding='utf-8'), re.M).group(1)) for k, f in SETUP.items()}
ok(f'each setup that writes into the Claude folder carries a number ({NUM})', all(n > 0 for n in NUM.values()))
ok('the T3 watcher says its own in watch.json', "'kind': 't3-watch', 'version': 1, 'setup': SETUP" in SETUP['t3'].read_text(encoding='utf-8'))

# ---------- Claude Code's: in each session's file, and in the folder as the setup runs ----------
home = pathlib.Path(work_dir(prefix='nc-t139-', dir=str(DATA))); claude = home / 'Claude'
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), PYTHONUTF8='1', T3CODE_THREAD_ID='mcp:t-1')
run = lambda *a, **k: subprocess.run([sys.executable, str(SETUP['claude']), *a], env=env, capture_output=True, timeout=60, **k)
if os.name == 'nt': env['PATH'] = ''                                     # no clip: the clipboard is yours
r = run('--install', '--folder', str(claude), '--no-pause')
f = claude / 'claude-setup.json'
ok('the setup leaves its number in the folder it was given', f.exists() and json.loads(f.read_text(encoding='utf-8')).get('setup') == NUM['claude'], r.stdout[-300:])
T3_LINE = "[T3 Code: this message came through T3 Code's tools, not from the user typing in this chat.]\n\n"
run('hook', 'working', str(claude), input=json.dumps({'session_id': 's1', 'cwd': 'C:\\x', 'hook_event_name': 'UserPromptSubmit', 'prompt': T3_LINE + 'tidy the css'}).encode())
d = json.loads((claude / 's1.json').read_text(encoding='utf-8'))
ok(f'a session\'s file says it too, with its T3 thread ({d.get("setup")}, {d.get("thread")})', d.get('setup') == NUM['claude'] and d.get('thread') == 'mcp:t-1', d)
ok(f'and its ask is the message, past the line T3 puts over it ({d.get("ask")})', d.get('ask') == 'tidy the css', d)

# ---------- the watcher takes a newer setup by itself ----------
local = home / 'local'; box = local / 'Nullovation City'; box.mkdir(parents=True); (claude / 't3').mkdir(exist_ok=True)
env2 = dict(env, LOCALAPPDATA=str(local), NULLOVATION_QUIET='1'); env2.pop('T3CODE_HOME', None)
REAL = {k: f.read_bytes().replace(b'\r\n', b'\n') for k, f in SETUP.items()}
numbered = lambda k, n: re.sub(rb'^SETUP = \d+', b'SETUP = %d' % n, REAL[k], count=1, flags=re.M)
hooks, helper = home / '.claude' / 'hooks' / 'nullovation-city-status.py', box / SETUP['t3'].name
hooks.write_bytes(numbered('claude', 0)); helper.write_bytes(REAL['t3'])           # the PC's: hooks from before, and the helper as it is
STUB = ("APP = 'nullovation-city'\nSETUP = %d\nNAME = 'nullovation-t3-links.py'\nimport os, pathlib, shutil, sys\nif __name__ == '__main__':\n"
        "    to = pathlib.Path(os.environ['LOCALAPPDATA']) / 'Nullovation City' / NAME\n    shutil.copyfile(__file__, to)\n"
        "    (to.parent / 'ran.txt').write_text(' '.join(sys.argv[1:]))\n" % (NUM['t3'] + 1)).encode()
served, fetched = {}, []
class Watching(Helper):                               # the helper, with the city's repository on GitHub played by `served`
    def _wrap(self, space):
        super()._wrap(space)
        def fetch(name):
            fetched.append(name)
            if name not in served: raise OSError('no network')
            return served[name]
        space['fetch_setup'] = fetch
def asked(at=None, app='nullovation-city', **setups):
    (claude / 't3' / 'update-a1.json').write_text(json.dumps({'app': app, 'kind': 't3-update', 'version': 1, 'id': 'a1', 'at': at or int(time.time() * 1000), 'setups': [{'id': k, 'setup': n} for k, n in setups.items()]}), encoding='utf-8')
    del fetched[:]
    r = Watching(env2)('watch', '--once')
    try: return json.loads((claude / 't3' / 'watch.json').read_text(encoding='utf-8'))
    except Exception: return {'failed': (r.stdout + r.stderr)[-400:]}
failed = lambda d, k: [(x.get('id'), x.get('setup'), bool(x.get('why'))) for x in d.get('updateFailed', []) if x.get('id') == k]
done = lambda d: [(x.get('id'), x.get('from'), x.get('to')) for x in d.get('updated', [])]
CN, TN, CF = NUM['claude'], NUM['t3'], SETUP['claude'].name
d = asked(claude=CN)
ok('the watcher says it takes a newer setup, and takes the ask once', d.get('updating') == 1 and not (claude / 't3' / 'update-a1.json').exists(), d.get('failed'))
ok(f'with GitHub out of reach nothing changes, and it says why ({d.get("updateFailed")})', failed(d, 'claude') == [('claude', CN, True)] and hooks.read_bytes() == numbered('claude', 0) and fetched == [CF], (d.get('updateFailed'), fetched))
served[CF] = numbered('claude', 0); d = asked(claude=CN)
ok('a repository that has no newer one yet: nothing changes', failed(d, 'claude') == [('claude', CN, True)] and hooks.read_bytes() == numbered('claude', 0), d.get('updateFailed'))
served[CF] = numbered('t3', CN + 3); d = asked(claude=CN)
ok('another setup under its name is left alone', failed(d, 'claude') == [('claude', CN, True)] and hooks.read_bytes() == numbered('claude', 0), d.get('updateFailed'))
served[CF] = b'<html>not found</html>'; d = asked(claude=CN)
ok('and so is what is no setup at all', failed(d, 'claude') == [('claude', CN, True)] and hooks.read_bytes() == numbered('claude', 0), d.get('updateFailed'))
served[CF] = REAL['claude']
asked(app='another-page', claude=CN); n1 = len(fetched); asked(at=int(time.time() * 1000) - 3600000, claude=CN)
ok('an ask the city did not write, or an old one, fetches nothing', n1 == 0 and fetched == [] and hooks.read_bytes() == numbered('claude', 0), (n1, fetched))
before = json.loads((home / '.claude' / 'settings.json').read_text(encoding='utf-8'))
d = asked(claude=CN)
ok(f'the newer one from the repository is installed: the hooks are the new file ({done(d)})', hooks.read_bytes().replace(b'\r\n', b'\n') == REAL['claude'] and done(d) == [('claude', 0, CN)] and not failed(d, 'claude'), (done(d), d.get('updateFailed'), d.get('failed')))
ok('it ran as the setup does, keeping the folder and every hook', json.loads((claude / 'claude-setup.json').read_text(encoding='utf-8')).get('setup') == CN and json.loads((home / '.claude' / 'settings.json').read_text(encoding='utf-8')) == before)
d = asked(claude=CN)
ok('one that is up to date is not fetched again, and the update stays said', fetched == [] and done(d) == [('claude', 0, CN)], (fetched, done(d)))
d = asked(claude=CN + 5)
ok('a number the repository does not have changes nothing: it never goes back', failed(d, 'claude') == [('claude', CN + 5, True)] and hooks.read_bytes().replace(b'\r\n', b'\n') == REAL['claude'], d.get('updateFailed'))
served[SETUP['t3'].name] = STUB; d = asked(t3=TN + 1)
ok(f'the T3 helper takes its own newer one the same way, run as its setup ({done(d)})', helper.read_bytes() == STUB and (box / 'ran.txt').read_text().split()[:1] == ['--install'] and ('t3', TN, TN + 1) in done(d), (done(d), d.get('updateFailed'), d.get('failed')))
ok('nothing of it is left beside the helper', not (box / 'update').exists())
# ---------- the skill on claude.ai: what the watcher reads of it, and the plugin Claude uploads ----------
sys.path.insert(0, str(ROOT / 'tools'))
import pack_skill
def account():
    r = subprocess.run([sys.executable, '-c', "import importlib.util, json, sys; s = importlib.util.spec_from_file_location('h', sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); print(json.dumps(m.account_skill()))", str(SETUP['t3'])], env=env, capture_output=True, text=True, timeout=60)
    return json.loads(r.stdout) if r.stdout else r.stderr
SKILL = re.search(r'^  version: "([\d.]+)"', (pack_skill.SKILL / 'SKILL.md').read_text(encoding='utf-8'), re.M).group(1)
ok('with no copy of the account\'s skills there is no word of it', account() is None)
def synced(kind, account, path, version, at, name='nullovation-city'):
    root = home / '.claude' / kind / 'synced' / account
    if path:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(f'---\nname: {name}\ndescription: x\nmetadata:\n  version: "{version}"\n---\n\n# x\n', encoding='utf-8')
    root.mkdir(parents=True, exist_ok=True)
    (root / '.last-complete-round').write_text('x'); os.utime(root / '.last-complete-round', (at, at))
    return root
synced('skills', 'a', 'nullovation-city/SKILL.md', '0.1.9', 1000)
ok('the uploaded skill: its version, and when this PC looked', account() == {'version': '0.1.9', 'at': 1000000, 'github': False}, account())
plug = synced('plugins', 'a', 'nullovation-city/SKILL.md', '0.1.10', 2000)
synced('plugins', 'a', '.staging/SKILL.md', '9.0.0', 2000); synced('plugins', 'a', 'other/SKILL.md', '8.0.0', 2000, 'other')
(plug / '.marketplaces.json').write_text(json.dumps({'rows': [{'name': 'My Uploads', 'source': {'source': 'claudeai'}}, {'name': 'x', 'source': {'source': 'github', 'repo': 'AbdurrahmanKh/nullovation-city'}}]}))
ok('taken from the repository: the newer of the two, by number, and where from', account() == {'version': '0.1.10', 'at': 2000000, 'github': True}, account())
synced('skills', 'b', 'nullovation-city/SKILL.md', '0.1.2', 3000)
ok('with two accounts, the one looked at last', account()['version'] == '0.1.2', account())
out = pack_skill.plugin(home / 'up')
manifest = json.loads((out / '.claude-plugin' / 'plugin.json').read_text(encoding='utf-8'))
ok(f'the plugin to upload: its manifest, with a description claude.ai takes ({len(manifest["description"])} of 500), and the whole skill',
   manifest['name'] == 'nullovation-city' and 0 < len(manifest['description']) <= 500
   and len([p for p in (out / 'skills' / 'nullovation-city').rglob('*') if p.is_file()]) == len(pack_skill.files(pack_skill.SKILL)))

# ---------- the city ----------
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1, accept_downloads=True)
    ctx.add_init_script(TEST_CITY); ctx.add_init_script('window.__oldSetups = true;'); ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_function("() => typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(900)
    js = pg.evaluate
    js("() => { Proxima.hush(); News._test.typeMs(0); }")
    lines = lambda: js("() => [...document.querySelectorAll('#setupAlert .save-alert')].map(x => x.innerText.trim())")
    say = lambda: js("() => { const b = document.querySelector('#pxSay'); return b.hidden ? null : { text: document.querySelector('#pxSayText').textContent, act: document.querySelector('#pxSayRead').textContent, type: document.querySelector('#pxSayCard').dataset.type }; }")
    def session(setup, name='s1', ago=0):
        js("([n, s, ago]) => window.__put(n + '.json', { v: 1, app: 'nullovation-city', kind: 'claude-session', session: n, state: 'idle', cwd: 'C:\\\\Users\\\\me\\\\garden', entry: 't3-code', at: Date.now() - ago, since: Date.now() - ago, started: Date.now() - ago, ...(s == null ? {} : { setup: s }) })", [name, setup, ago])
    def watch(setup):
        js("(s) => { window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', version: 1, at: Date.now(), running: true, t3: '0.1.18', threads: [], ...(s == null ? {} : { setup: s }) }), t: Date.now() + (window.__ct++) }); return T3.readWatch(); }", setup)
    ok('with no Claude folder there is nothing to say', lines() == [] and js("() => document.querySelector('#setupAlert').hidden"))
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    ok('nor before Claude Code or the watcher was heard from', lines() == [])
    session(None); js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(200)
    L1 = 'The Claude Code setup on this PC is old, so Check T3 can miss. Get the setup'
    ok(f'hooks that say no number are old: a line under the logo ({lines()})', lines() == [L1], lines())
    ok('right under the logo, over the lists', js("() => { const a = document.querySelector('#setupAlert').getBoundingClientRect(), s = document.querySelector('#search') || document.querySelector('#btnNew'); return a.height > 0 && a.top < s.getBoundingClientRect().top; }"))
    until(pg, "() => !document.querySelector('#pxSay').hidden", 8000)
    s = say()
    ok(f'the reports\' holder says it too, her bubble opening by itself as Heads up, with Get the setup ({s})', s and s['type'] == 'headsup', s)
    pg.screenshot(path=str(SHOTS / '1390-setup-old.png'))
    watch(None); pg.wait_for_timeout(300)
    ok(f'a watcher that says no number is old too: a line of its own ({lines()})', lines() == [L1, SOME], lines())
    ok('and a page of its own in her bubble', js("() => document.querySelector('#pxPager').textContent").strip().startswith('1 / 2'))
    with pg.expect_download() as dl: pg.click('#pxSayRead')
    path = dl.value.path()
    ok('Get the setup in her message saves the setup, without its notes', dl.value.suggested_filename == SETUP['claude'].name and pathlib.Path(path).read_text(encoding='utf-8').replace('\r\n', '\n') == without_notes(SETUP['claude'].read_text(encoding='utf-8'), SETUP['claude'].name))
    with pg.expect_download() as dl: pg.click('#setupAlert [data-setup="t3"] .linkish')
    ok('Get the setup under the logo saves its own', dl.value.suggested_filename == SETUP['t3'].name)
    ok('the lines stay until it has run', len(lines()) == 2)
    # run: the setup's own word in the folder, newer than any session's
    js("(n) => window.__put('claude-setup.json', { app: 'nullovation-city', kind: 'claude-setup', setup: n, at: Date.now() + 5 })", NUM['claude'])
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(200)
    ok(f'once it ran, its line goes, with no session needed ({lines()})', lines() == [SOME], lines())
    session(NUM['claude'], 's2', -20); js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(200)
    ok('and stays away with the next session', len(lines()) == 1)
    watch(NUM['t3']); pg.wait_for_timeout(300)
    ok('the T3 setup run, its line goes, and her word with it', lines() == [] and js("() => document.querySelector('#setupAlert').hidden") and not (say() or {}).get('text', '').startswith('Maintenance'), say())
    # said once: the line comes back, her word does not
    js("() => window.__put('claude-setup.json', { app: 'nullovation-city', kind: 'claude-setup', setup: 0, at: Date.now() + 9e4 })")
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(1500)
    ok('an old one again has its line, and she does not say it twice', lines() == [L1] and say() is None, (lines(), say()))
    # ---------- the skill on claude.ai ----------
    js("(n) => window.__put('claude-setup.json', { app: 'nullovation-city', kind: 'claude-setup', setup: n, at: Date.now() + 18e4 })", NUM['claude']); js("() => ClaudeWork.pollNow()")
    HOUR = 3600e3
    def skill(version, ago, threads=(), github=False):
        js('''([s, v, ago, threads, github]) => { window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', version: 1, setup: s, at: Date.now(), running: true, t3: '0.1.18',
          threads, cafe: 1, cafeState: { folder: 'C:\\\\me\\\\Claude\\\\cafe', state: 'idle' }, skill: { version: v, at: Date.now() - ago, github } }), t: Date.now() + (window.__ct++) }); return T3.readWatch(); }''', [NUM['t3'], version, ago, list(threads), github])
        pg.wait_for_timeout(150)
    kept = lambda: js("() => JSON.parse(localStorage.getItem('nullovation-city:skill'))")
    ok(f'the page carries the skill\'s own version ({SKILL})', js('() => SKILL_VERSION') == SKILL)
    skill('0.0.9', 0)
    ok('an older one on claude.ai says nothing within the hour: it may be on its way', lines() == [], lines())
    js("(h) => { const k = 'nullovation-city:skill', v = JSON.parse(localStorage.getItem(k)); v.at -= 2 * h; localStorage.setItem(k, JSON.stringify(v)); }", HOUR)
    pg.reload(); pg.wait_for_function("() => typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(600)
    js("() => { Proxima.hush(); News._test.typeMs(0); }")
    if not js('() => !!ClaudeWork.folder()'): open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    skill('0.0.9', 1.5 * HOUR)
    ok('nor while this PC has not looked again since', lines() == [], lines())
    skill(SKILL, 0)
    ok('the newest on claude.ai has no line', lines() == [], lines())
    skill('0.0.9', 0)
    ok(f'an old one has its line, with both versions ({lines()})', len(lines()) == 1 and '0.0.9' in lines()[0] and SKILL in lines()[0], lines())
    until(pg, "() => !document.querySelector('#pxSay').hidden", 8000)
    ok('and the reports\' holder says it too', '0.0.9' in (say() or {}).get('text', ''), say())
    pg.screenshot(path=str(SHOTS / '1391-skill-old.png'))
    skill('0.0.9', 0, github=True)
    ok('taken from the repository, its button opens claude.ai in place of Claude', js("() => { let u = ''; const o = window.open; window.open = x => { u = x; }; document.querySelector('#setupAlert [data-setup=skill] .linkish').click(); window.open = o; return u; }").startswith('https://claude.ai/') and not (kept() or {}).get('sent'))
    skill('0.0.9', 0)
    js("() => { window.__went = []; }")
    sends = lambda: js("() => [...window.__sub.entries()].filter(([k]) => k.startsWith('t3/send-')).map(([k, v]) => JSON.parse(v.text))")
    js("() => { HTMLAnchorElement.prototype.__click = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { if (!/^(nullovation-t3|t3code):/.test(this.href)) return this.__click(); window.__went.push(this.href); }; }")
    pg.click('#setupAlert [data-setup="skill"] .linkish'); pg.wait_for_timeout(300)
    got = sends()
    ok('Update with Claude sends one conversation, with both versions and how to upload it', len(got) == 1 and all(x in got[0]['message'] for x in ('0.0.9', SKILL, 'pack_skill.py --plugin', 'SavePlugin')) and got[0]['effort'] != 'low', got)
    ok(f'and the line turns calm while Claude is at it ({lines()})', len(lines()) == 1 and js("() => document.querySelector('#setupAlert [data-setup=skill]').classList.contains('calm')"), lines())
    pg.screenshot(path=str(SHOTS / '1392-skill-sent.png'))
    js("(id) => window.__sub.set('t3/' + id + '.done.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-sent', id, ok: true, thread: 't-9', env: 'e-1' }), t: Date.now() })", got[0]['id'])
    until(pg, "() => (JSON.parse(localStorage.getItem('nullovation-city:skill')) || {}).thread === 't-9'", 8000)
    ok('with Check T3 once its conversation is known', js("() => { const b = document.querySelector('#setupAlert [data-setup=skill] .linkish'); if (!b) return ''; b.click(); return window.__went.at(-1); }").endswith('/e-1/t-9'))
    row = lambda status, said='', tid='t-9': [{'id': tid, 'env': 'e-1', 'title': 'x', 'status': status, 'folder': '', 'updated': 1, 'created': 1, 'pending': 0, **({'last': {'text': said, 'at': js('() => Date.now()')}} if said else {})}]
    calm = lambda: js("() => document.querySelectorAll('#setupAlert .calm').length")
    acts = lambda: js("() => document.querySelectorAll('#setupAlert [data-setup=skill] .linkish').length")
    skill('0.0.9', 0, row('running'))
    ok('calm while it works', len(lines()) == 1 and calm() == 1, lines())
    skill('0.0.9', -1.2 * HOUR, row('waiting'))
    ok('and while it waits for your yes, even once this PC looked again', len(lines()) == 1 and calm() == 1, lines())
    js("() => Proxima.hush()")
    skill('0.0.9', 0, row('completed', 'I tried.\n\n**Not updated:** zz-said-no.'))
    ok(f'ended without updating it, the line stays at once, with why, both versions, and two buttons ({lines()})', len(lines()) == 1 and calm() == 0 and all(x in lines()[0] for x in ('zz-said-no', '0.0.9', SKILL)) and acts() == 2, lines())
    until(pg, "() => !document.querySelector('#pxSay').hidden && document.querySelector('#pxSayText').textContent.includes('zz-said-no')", 8000)
    ok('the reports\' holder says it too', 'zz-said-no' in (say() or {}).get('text', ''), say())
    pg.screenshot(path=str(SHOTS / '1394-skill-failed.png'))
    js("() => Proxima.hush()")
    skill('0.0.9', 0)
    ok('it stays once T3 no longer lists the conversation', len(lines()) == 1 and 'zz-said-no' in lines()[0], lines())
    pg.reload(); pg.wait_for_function("() => typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(600)
    js("() => { Proxima.hush(); News._test.typeMs(0); }")
    if not js('() => !!ClaudeWork.folder()'): open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    skill('0.0.9', 0)
    ok('and after a reload', len(lines()) == 1 and 'zz-said-no' in lines()[0], lines())
    skill('0.0.9', 0, row('running'))
    ok('gone on with in T3, it is calm again', len(lines()) == 1 and calm() == 1, lines())
    for how, r in (('a reply that does not say', row('completed', 'Shall I go on?')), ('a conversation that broke off', row('interrupted'))):
        skill('0.0.9', 0, r)
        ok(how + ' is no update either', len(lines()) == 1 and calm() == 0 and acts() == 2, lines())
    n = len(sends()); pg.click('#setupAlert [data-setup="skill"] .linkish >> nth=0'); pg.wait_for_timeout(300)
    new = [x for x in sends() if x['id'] != got[0]['id']]
    ok('Try again sends a new conversation, and the line is calm', len(new) == 1 and calm() == 1 and len(lines()) == 1, (n, len(sends()), lines()))
    js("(id) => window.__sub.set('t3/' + id + '.done.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-sent', id, ok: true, thread: 't-10', env: 'e-1' }), t: Date.now() })", new[0]['id'])
    until(pg, "() => (JSON.parse(localStorage.getItem('nullovation-city:skill')) || {}).thread === 't-10'", 8000)
    skill('0.0.9', 0, row('completed', 'Not updated: zz-said-no.'))
    ok('the first one\'s end says nothing of the second', calm() == 1, lines())
    skill('0.0.9', 0, row('completed', 'Updated: ' + SKILL, 't-10'))
    ok('updated, the line goes: this PC has not looked since', lines() == [], lines())
    skill('0.0.9', -1.2 * HOUR, row('completed', 'Updated: ' + SKILL, 't-10'))
    ok('and comes back when claude.ai still has the old one an hour on', len(lines()) == 1 and calm() == 0, lines())
    js("(h) => { const k = 'nullovation-city:skill', v = JSON.parse(localStorage.getItem(k)); delete v.end; delete v.thread; v.sent -= 2 * h; localStorage.setItem(k, JSON.stringify(v)); }", HOUR)
    pg.reload(); pg.wait_for_function("() => typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pg.wait_for_timeout(600)
    js("() => { Proxima.hush(); News._test.typeMs(0); }")
    if not js('() => !!ClaudeWork.folder()'): open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    skill('0.0.9', 0)
    ok('no word at all for an hour: the line says so, with Try again alone', len(lines()) == 1 and calm() == 0 and acts() == 1, lines())
    skill(SKILL, -1.2 * HOUR, row('completed'))
    ok('updated, it goes for good', lines() == [], lines())
    ok('Settings, Links gives the same setups', js("() => { let n = ''; const c = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { n = this.download; }; document.querySelector('#btnT3Setup').click(); HTMLAnchorElement.prototype.click = c; return n; }") == SETUP['t3'].name)
    # ---------- the setups update themselves ----------
    ctx2 = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1, accept_downloads=True)
    fast_clock(ctx2); ctx2.add_init_script(TEST_CITY); ctx2.add_init_script('window.__oldSetups = true;'); ctx2.add_init_script(FAKE)
    pg = ctx2.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_function("() => typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pass_time(pg, 900)
    js = pg.evaluate
    js("() => { Proxima.hush(); News._test.typeMs(0); }")
    def watch(setup, **more):
        js("([s, more]) => { window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', version: 1, at: Date.now(), running: true, t3: '0.1.18', threads: [], setup: s, ...more }), t: Date.now() + (window.__ct++) }); return T3.readWatch(); }", [setup, more])
        pass_time(pg, 100)
    asks = lambda: js("() => [...window.__sub.keys()].filter(k => k.startsWith('t3/update-')).map(k => JSON.parse(window.__sub.get(k).text))")
    offer = lambda: js("() => document.querySelectorAll('#setupAlert [data-allow]').length")
    allowed = lambda: js("() => localStorage.getItem('nullovation-city:setupsUpdate')")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pass_time(pg, 500)
    ok('Settings, Links: the switch, off until you allow it, saying what stands in its way with no watcher that takes setups', not js("() => document.querySelector('#optSetupsUpdate').checked") and allowed() is None and js("() => { const n = document.querySelector('#setupsNote'); return !n.hidden && !!n.textContent.trim(); }"))
    close_settings(pg)
    session(None); js("() => ClaudeWork.pollNow()"); watch(NUM['t3'])
    ok('an old setup with a watcher that takes none: its line, and nothing to allow', len(lines()) == 1 and offer() == 0, lines())
    watch(NUM['t3'], updating=1)
    ok('with a watcher that takes a newer one, its line offers to let them', len(lines()) == 1 and offer() == 1 and asks() == [], (lines(), asks()))
    until(pg, "() => !document.querySelector('#pxSay').hidden", 8000); js("() => Proxima.hush()")
    pg.screenshot(path=str(SHOTS / '1393-setup-allow.png'))
    pg.click('#setupAlert [data-allow]'); pass_time(pg, 300)
    a = asks()
    ok(f'allowed once: kept in this browser, and the watcher is asked for that setup by its number ({a})', allowed() == '1' and len(a) == 1 and a[0].get('kind') == 't3-update' and a[0].get('setups') == [{'id': 'claude', 'setup': NUM['claude']}], a)
    ok('the ask names the setup and carries no script', a and sorted(a[0]) == ['app', 'at', 'id', 'kind', 'setups', 'version'], a)
    ok('its line waits meanwhile, and nobody calls it old', lines() == [] and say() is None, (lines(), say()))
    MIN = 60000
    def tried(at, why='zz-no-reach.'): watch(NUM['t3'], updating=1, updateFailed=[{'id': 'claude', 'setup': NUM['claude'], 'why': why, 'at': at}])
    calm = lambda: js("() => document.querySelectorAll('#setupAlert .save-alert.calm').length")
    buttons = lambda: js("() => document.querySelectorAll('#setupAlert .linkish').length")
    quiet = lambda: len(lines()) == 1 and calm() == 1 and buttons() == 0
    tried(5); pass_time(pg, 1500)
    ok(f'a first try that failed is a calm line with why, and nobody calls ({lines()})', quiet() and 'zz-no-reach.' in lines()[0] and say() is None, (lines(), say()))
    pg.screenshot(path=str(SHOTS / '1394-setup-tries-again.png'))
    tried(5 + MIN); tried(5 + 2 * MIN)
    ok('tries close together, as a reload makes them, count as one', quiet(), lines())
    tried(5 + 10 * MIN); pass_time(pg, 1500)
    ok('a second one is still quiet', quiet() and say() is None, (lines(), say()))
    pg.reload(); pg.wait_for_function("() => typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000); pass_time(pg, 900)
    js("() => { Proxima.hush(); News._test.typeMs(0); }")
    if not js('() => !!ClaudeWork.folder()'): open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pass_time(pg, 500); close_settings(pg)
    session(None); js("() => ClaudeWork.pollNow()"); tried(5 + 10 * MIN)
    ok('a reload keeps the count', quiet() and js("() => JSON.parse(localStorage.getItem('nullovation-city:setupTries')).claude.count") == 2, lines())
    tried(5 + 20 * MIN)
    ok(f'the third brings the old line back, with why and Get the setup ({lines()})', len(lines()) == 1 and calm() == 0 and 'zz-no-reach.' in lines()[0] and offer() == 0 and buttons() == 1, lines())
    ok('and it is among what the reports\' holder says', js("() => Setups.notices().filter(n => n.key.startsWith('setup:claude:')).length") == 1)
    pg.screenshot(path=str(SHOTS / '1391-setup-could-not.png'))
    watch(NUM['t3'], updating=1)
    ok('the why gone, it waits again', lines() == [])
    pg.clock.fast_forward(125000); watch(NUM['t3'], updating=1)      # a jump: nothing in between is looked at
    ok('a wait of two minutes with no word shows the line again', len(lines()) == 1 and len(asks()) == 1, (lines(), len(asks())))
    pg.clock.fast_forward(540000); watch(NUM['t3'], updating=1); pass_time(pg, 300)
    ok(f'and one still old is asked for again later ({len(asks())})', len(asks()) == 2, len(asks()))
    js("(n) => window.__put('claude-setup.json', { app: 'nullovation-city', kind: 'claude-setup', setup: n, at: Date.now() + 5 })", NUM['claude'])
    js("() => ClaudeWork.pollNow()"); watch(NUM['t3'], updating=1, updated=[{'id': 'claude', 'from': 0, 'to': NUM['claude'], 'at': 9}])
    until(pg, "() => !document.querySelector('#pxSay').hidden", 8000)
    s = say()
    ok(f'once it updated itself the line goes, and the reports\' holder says so by herself, with nothing to press but Noted ({s})', lines() == [] and s and s['type'] == 'headsup' and js("() => document.querySelector('#pxSayRead').parentElement.hidden"), (lines(), s))
    pass_time(pg, 600); pg.screenshot(path=str(SHOTS / '1392-setup-updated.png'))
    pg.click('#pxSayClose'); pass_time(pg, 300); watch(NUM['t3'], updating=1, updated=[{'id': 'claude', 'from': 0, 'to': NUM['claude'], 'at': 9}], threads=[])
    pass_time(pg, 1500)
    ok('said once', say() is None, say())
    open_settings(pg, 'links')
    ok('Settings, Links shows it on, with nothing in its way', js("() => document.querySelector('#optSetupsUpdate').checked && document.querySelector('#setupsNote').hidden"))
    pg.locator('#optSetupsUpdate').scroll_into_view_if_needed(); pg.click('#optSetupsUpdate'); pass_time(pg, 200)
    ok('and turns it off', allowed() is None and not js("() => Setups.auto()"))
    close_settings(pg)
    n = len(asks()); js("() => window.__put('claude-setup.json', { app: 'nullovation-city', kind: 'claude-setup', setup: 0, at: Date.now() + 9e4 })"); js("() => ClaudeWork.pollNow()"); pass_time(pg, 400)
    ok('turned off, an old setup has its line and the offer again, and nothing is asked', len(lines()) == 1 and offer() == 1 and len(asks()) == n, (lines(), len(asks()), n))
    ok('no console errors', not errors, errors[:3])
    b.close()
