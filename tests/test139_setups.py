"""An old setup on this PC (Check T3 Links, Round 1, C1): a line under the logo for each one with Get the setup, gone once
it has run, and a word from whoever holds the reports, in her bubble that opens by itself, once. First the setups
themselves: each says its number in what it writes, and Claude Code's leaves it in the folder as it runs."""
import json, os, pathlib, re, subprocess, sys, time
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SHOTS, DATA, TEST_CITY, open_settings, close_settings, until, work_dir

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
    ok(f'the reports\' holder says it too, her bubble opening by itself as Heads up, with Get the setup ({s})', s and s['text'] == 'Maintenance call: the Claude Code setup on this PC is old, so Check T3 can miss. Get the new one and run it.'
       and s['act'] == 'Get the setup' and s['type'] == 'headsup', s)
    pg.screenshot(path=str(SHOTS / '1390-setup-old.png'))
    watch(None); pg.wait_for_timeout(300)
    ok(f'a watcher that says no number is old too: a line of its own ({lines()})', lines() == [L1, 'The T3 setup on this PC is old, so T3 and attacks can miss things. Get the setup'], lines())
    ok('and a page of its own in her bubble', js("() => document.querySelector('#pxPager').textContent").strip().startswith('1 / 2'))
    with pg.expect_download() as dl: pg.click('#pxSayRead')
    path = dl.value.path()
    ok('Get the setup in her message saves the setup, as it is in the source', dl.value.suggested_filename == SETUP['claude'].name and pathlib.Path(path).read_text(encoding='utf-8').replace('\r\n', '\n') == SETUP['claude'].read_text(encoding='utf-8'))
    ok('and says what to do with it', 'Double-click it and pick Claude again.' in js("() => document.querySelector('#toast').textContent"), js("() => document.querySelector('#toast').textContent"))
    with pg.expect_download() as dl: pg.click('#setupAlert [data-setup="t3"] .linkish')
    ok('Get the setup under the logo saves its own', dl.value.suggested_filename == SETUP['t3'].name)
    ok('the lines stay until it has run', len(lines()) == 2)
    # run: the setup's own word in the folder, newer than any session's
    js("(n) => window.__put('claude-setup.json', { app: 'nullovation-city', kind: 'claude-setup', setup: n, at: Date.now() + 5 })", NUM['claude'])
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(200)
    ok(f'once it ran, its line goes, with no session needed ({lines()})', lines() == ['The T3 setup on this PC is old, so T3 and attacks can miss things. Get the setup'], lines())
    session(NUM['claude'], 's2', -20); js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(200)
    ok('and stays away with the next session', len(lines()) == 1)
    watch(NUM['t3']); pg.wait_for_timeout(300)
    ok('the T3 setup run, its line goes, and her word with it', lines() == [] and js("() => document.querySelector('#setupAlert').hidden") and not (say() or {}).get('text', '').startswith('Maintenance'), say())
    # said once: the line comes back, her word does not
    js("() => window.__put('claude-setup.json', { app: 'nullovation-city', kind: 'claude-setup', setup: 0, at: Date.now() + 9e4 })")
    js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(1500)
    ok('an old one again has its line, and she does not say it twice', lines() == [L1] and say() is None, (lines(), say()))
    ok('Settings, Links gives the same setups', js("() => { let n = ''; const c = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { n = this.download; }; document.querySelector('#btnT3Setup').click(); HTMLAnchorElement.prototype.click = c; return n; }") == SETUP['t3'].name)
    ok('no console errors', not errors, errors[:3])
    b.close()
