"""Pass 101: T3's models from T3 itself (1.0.13, his task "The T3 option doesn't have the newest Claude Models 5.6",
T3 New Models, Round 1). The watcher reads Claude's models from T3's orchestrator_capabilities and T3's default model,
the PC's from T3's settings and each project's own, into watch.json; the city's T3 agent list follows it: one model of
each kind, the newest (A1), the strongest kind first (A2), Claude only (C1), a pick moving to the newest of its kind
(B1, B2), each model's own efforts, and T3's default naming its model between brackets. First the watcher, run as the
setup runs it, against a fake T3 server; then the city with a Claude folder held in memory."""
import http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SHOTS, TEST_CITY, work_dir

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:300] + ')'))

SETUP = ROOT / 'src' / 'setup' / 'nullovation-t3-links.py'
work = pathlib.Path(work_dir(prefix='nc-models-'))
home, local, claude = work / 'home', work / 'local', work / 'Claude-Hooks'
t3home = home / '.t3'
garden, other = work / 'Garden planner', work / 'Other'
for d in (home / '.claude', local, claude, t3home / 'bin', t3home / 'userdata', garden, other):
    d.mkdir(parents=True, exist_ok=True)
(t3home / 'userdata' / 'environment-id').write_text('env-1234\n', encoding='utf-8')
(home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(claude)}), encoding='utf-8')
settings = t3home / 'userdata' / 'settings.json'
settings.write_text(json.dumps({'defaultModelSelection': {'instanceId': 'claudeAgent', 'model': 'claude-opus-5-5', 'options': [{'id': 'effort', 'value': 'xhigh'}]},
                                'projectSettingsFolded': True}), encoding='utf-8')
env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(local), NULLOVATION_QUIET='1', PYTHONUTF8='1')
env.pop('T3CODE_HOME', None)

# ---------- the fake t3 command, for the watcher's key ----------
FAKE_T3 = work / 'fake_t3.py'
FAKE_T3.write_text(r'''import json, sys
args = sys.argv[1:]
if args[:3] == ['auth', 'session', 'issue']:
    print(json.dumps({'sessionId': 'sess-1', 'token': 'tok-1', 'scopes': ['orchestration:read'], 'subject': 'mcp-client', 'expiresAt': '2099-01-01T00:00:00.000Z'})); sys.exit(0)
sys.exit(2)
''', encoding='utf-8')
(t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={t3home}"\r\n' f'"{sys.executable}" "{FAKE_T3}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')

# ---------- the fake T3 server ----------
SIX = ['low', 'medium', 'high', 'xhigh', 'max', 'ultrathink']
FIVE = SIX[:5]                                     # T3 lists Ultrathink too: the city leaves it out
def model(mid, label, efforts=SIX, default='medium'):
    return {'id': mid, 'label': label, 'options': [{'id': 'effort', 'values': efforts, 'default': default}, {'id': 'ultracode', 'values': [False, True]}]}
srv = {'calls': [], 'nolist': False, 'claude': [model('claude-opus-5-6', 'Claude Opus 5.6'), model('claude-sonnet-5-6', 'Claude Sonnet 5.6'), model('claude-opus-5-5', 'Claude Opus 5.5'),
       model('claude-sonnet-5-5', 'Claude Sonnet 5.5', default='high'), model('claude-fable-5-2', 'Claude Fable 5.2'), model('claude-haiku-5-5', 'Claude Haiku 5.5')]}
def caps():
    return {'providers': [
        {'providerInstanceId': 'codex', 'driverKind': 'codex', 'displayName': 'Codex', 'models': [{'id': 'gpt-6.3-astra', 'label': 'GPT 6.3'}], 'constraints': []},
        {'providerInstanceId': 'claudeAgent', 'driverKind': 'claudeAgent', 'displayName': 'Claude', 'models': srv['claude'], 'omittedModels': 10, 'constraints': []},
        {'providerInstanceId': 'kiro', 'driverKind': 'kiro', 'displayName': 'Kiro', 'models': [{'id': 'default', 'label': 'Kiro default'}], 'constraints': ['Provider instance is disabled.']}]}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def reply(self, code, body=None, headers=None):
        self.send_response(code)
        for k, v in (headers or {}).items(): self.send_header(k, v)
        data = json.dumps(body).encode() if body is not None else b''
        if body is not None: self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0)))
        if (self.headers.get('Authorization') or '') != 'Bearer tok-1': return self.reply(401, {'error': 'invalid_mcp_credential'})
        m, rid = body.get('method'), body.get('id')
        if m == 'initialize': return self.reply(200, {'jsonrpc': '2.0', 'id': rid, 'result': {'protocolVersion': '2025-06-18'}}, headers={'Mcp-Session-Id': 'mcp-1'})
        if rid is None: return self.reply(202)
        name = body['params']['name']
        srv['calls'].append(name)
        if name == 'orchestrator_capabilities' and srv['nolist']:              # a T3 whose tools have no list
            return self.reply(200, {'jsonrpc': '2.0', 'id': rid, 'error': {'code': -32602, 'message': 'Unknown tool'}})
        out = {'t3_project_list': {'projects': [
                  {'id': 'p-g', 'workspaceRoot': str(garden), 'defaultModelSelection': {'instanceId': 'claudeAgent', 'model': 'claude-sonnet-5-6', 'options': [{'id': 'effort', 'value': 'high'}]}},
                  {'id': 'p-o', 'workspaceRoot': str(other), 'defaultModelSelection': None}]},
               't3_thread_list': {'threads': [], 'total': 0},
               'orchestrator_capabilities': caps()}.get(name, {})
        return self.reply(200, {'jsonrpc': '2.0', 'id': rid, 'result': {'content': [{'type': 'text', 'text': json.dumps(out)}]}})
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
port = httpd.server_address[1]
(t3home / 'userdata' / 'server-runtime.json').write_text(json.dumps({'version': 1, 'pid': os.getpid(), 'host': '127.0.0.1', 'port': port,
    'origin': f'http://127.0.0.1:{port}', 'serverVersion': '0.1.17'}), encoding='utf-8')
def look():
    return subprocess.run([sys.executable, str(SETUP), 'watch', '--once'], env=env, capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
def watch():
    f = claude / 't3' / 'watch.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None

try:
    # ---------- the watcher ----------
    r = look(); w = watch()
    ok('a look reads T3\'s models from its own list', r.returncode == 0 and w and 'orchestrator_capabilities' in srv['calls'], (r.stderr[-300:], w))
    ms = w.get('models') or []
    ok('Claude\'s models only, in T3\'s order: no Codex, no other agent (C1)', [m['id'] for m in ms] == ['claude-opus-5-6', 'claude-sonnet-5-6', 'claude-opus-5-5', 'claude-sonnet-5-5', 'claude-fable-5-2', 'claude-haiku-5-5']
       and all(m['provider'] == 'claudeAgent' for m in ms), ms)
    ok('each with its name, the efforts T3 offers for it and its default effort', ms and ms[0]['label'] == 'Claude Opus 5.6' and ms[0]['efforts'] == FIVE and ms[0]['ultracode'] is True and ms[0]['effort'] == 'medium' and ms[3]['effort'] == 'high', ms[:4])
    d = w.get('defaults') or {}
    ok('T3\'s default for the PC, from T3\'s settings: Opus 5.5 at Extra high', d.get('global') == {'provider': 'claudeAgent', 'model': 'claude-opus-5-5', 'effort': 'xhigh'}, d)
    ok('and a project\'s own default, by its folder; a project with none is left out', d.get('projects') == [{'folder': str(garden), 'provider': 'claudeAgent', 'model': 'claude-sonnet-5-6', 'effort': 'high'}], d)
    settings.write_text(json.dumps({'projectSettingsFolded': True}), encoding='utf-8')
    look()
    ok('with no default set in T3, which then picks one by itself, the PC\'s default is none', watch()['defaults']['global'] is None, watch()['defaults'])
    settings.write_text(json.dumps({'defaultModelSelection': {'instanceId': 'claudeAgent', 'model': 'claude-opus-5-5', 'options': {'effort': 'xhigh'}}}), encoding='utf-8')
    look()
    ok('T3\'s options kept as an object read too', watch()['defaults']['global'] == {'provider': 'claudeAgent', 'model': 'claude-opus-5-5', 'effort': 'xhigh'}, watch()['defaults'])
    srv['nolist'] = True
    r = look(); w = watch()
    ok('a T3 with no model list: the look goes on, with no models said', r.returncode == 0 and w['running'] is True and 'models' not in w and 'defaults' not in w and w['threads'] == [], w)
    srv['nolist'] = False
    # a new model comes to T3, and a kind the city does not know yet
    srv['claude'] = [model('claude-opus-5-7', 'Claude Opus 5.7')] + srv['claude'] + [model('claude-haiku-5-6', 'Claude Haiku 5.6', efforts=['low', 'medium', 'high']), model('claude-tern-1', 'Claude Tern 1')]
    look(); snap = watch()
    ok('a new model in T3 is in the next look, with no new city', [m['id'] for m in snap['models']][0] == 'claude-opus-5-7' and 'claude-haiku-5-6' in [m['id'] for m in snap['models']])

    # ---------- the city ----------
    FAKE = """
window.__sub = new Map(); window.__ct = 1;
const fail = n => { const e = new Error(n); e.name = n; throw e; };
const subfile = path => ({ kind: 'file', name: path.split('/').pop(),
  getFile: async () => { const f = window.__sub.get(path); if (!f) fail('NotFoundError'); return new File([f.text], path.split('/').pop(), { lastModified: f.t }); },
  createWritable: async () => { let buf = ''; return { write: async d => { buf += d; }, close: async () => { window.__sub.set(path, { text: buf, t: Date.now() + (window.__ct++) }); } }; } });
const subdir = prefix => ({ kind: 'directory', name: prefix.split('/').pop(),
  getDirectoryHandle: async (n, o) => subdir(prefix + '/' + n),
  getFileHandle: async (n, o) => { const path = prefix + '/' + n; if (!window.__sub.has(path) && !(o && o.create)) fail('NotFoundError'); return subfile(path); },
  removeEntry: async n => { window.__sub.delete(prefix + '/' + n); },
  entries: async function* () { } });
window.__cdir = { kind: 'directory', name: 'Claude-Hooks',
  queryPermission: async () => 'granted', requestPermission: async () => 'granted',
  getDirectoryHandle: async (n, o) => subdir(n),
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }]; } };
window.showDirectoryPicker = async () => window.__cdir;
window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
"""
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        ctx.add_init_script(TEST_CITY)
        ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t101')) { sessionStorage.setItem('nc-t101', '1'); localStorage.setItem('nullovation-city:light', 'day'); } } catch (e) {}")
        ctx.add_init_script(FAKE)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE); pg.wait_for_timeout(2000)
        ev = pg.evaluate
        gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
        ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: 'l-g', label: '', url: {json.dumps(str(garden))}, icon: 'folder', shortcut: true }}); window.changed(p); }}""")
        tid = ev(f"() => getProject('{gp}').todos.find(t => !t.done).id")
        ev("() => Settings.open('links')"); pg.wait_for_timeout(200)
        pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500)
        ev("() => Settings.close()")
        def open_panel():
            ev("() => OpenInClaude.close()")
            ev(f"() => {{ const t = getProject('{gp}').todos.find(t => t.id === '{tid}'); if (t) delete t.threads; }}")
            if not ev("() => FullView.live()"):
                ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
            pg.click(f'li.task[data-id="{tid}"] .task-title'); pg.wait_for_timeout(300)
            pg.locator('#pvTaskClaude').scroll_into_view_if_needed(); pg.click('#pvTaskClaude'); pg.wait_for_timeout(200)
        line = lambda: ev("() => document.querySelector('#ocAgentPick').textContent")
        note = lambda: ev("() => document.querySelector('.oc-panel .oc-tile[data-kind=\"t3\"] .oc-tile-note').textContent")
        def listed():
            pg.click('#ocAgentPick'); pg.wait_for_timeout(150)
            out = ev("""() => ({ models: [...document.querySelectorAll('.oc-agents [data-agent]')].map(e => [e.dataset.agent, e.textContent]),
              tips: [...document.querySelectorAll('.oc-agents [data-agent]')].map(e => e.title),
              efforts: [...document.querySelectorAll('.oc-agents [data-effort]')].map(e => e.textContent) })""")
            return out
        def put_watch(d):
            ev("(text) => { window.__sub.set('t3/watch.json', { text, t: Date.now() + (window.__ct++) }); }", json.dumps(d))
            ev("() => T3.readWatch()"); pg.wait_for_timeout(400)

        # before any watcher: the city's own list, the newest of each kind
        open_panel()
        ok('with no watcher yet, T3\'s default names no model', line() == "T3 agent: T3's default>", line())
        L = listed()
        ok('the city\'s own list, one of each kind, the newest, strongest first: Fable 5.2, Opus 5.6, Sonnet 5.6, Haiku 5.5', L['models'] == [['default', "T3's default"],
           ['claude-fable-5-2', 'Claude Fable 5.2'], ['claude-opus-5-6', 'Claude Opus 5.6'], ['claude-sonnet-5-6', 'Claude Sonnet 5.6'], ['claude-haiku-5-5', 'Claude Haiku 5.5']], L['models'])
        ev("() => OpenInClaude.close()")

        # the watcher's list
        snap['at'] = int(time.time() * 1000)
        put_watch(snap)
        open_panel()
        ok('T3\'s default names its model between brackets: for Garden planner, its T3 project\'s own default, Sonnet 5.6', line() == "T3 agent: T3's default (Sonnet 5.6)>", line())
        L = listed()
        ok('the list follows T3: one of each kind, the newest (A1): Opus 5.7 and Haiku 5.6 in, Opus 5.6 and 5.5 out', [m[0] for m in L['models']]
           == ['default', 'claude-fable-5-2', 'claude-opus-5-7', 'claude-sonnet-5-6', 'claude-haiku-5-6', 'claude-tern-1'], L['models'])
        ok('the strongest kind first, Fable, Opus, Sonnet, Haiku, and a kind the city does not know yet last (A2)', [m[1] for m in L['models']]
           == ["T3's default (Sonnet 5.6)", 'Claude Fable 5.2', 'Claude Opus 5.7', 'Claude Sonnet 5.6', 'Claude Haiku 5.6', 'Claude Tern 1'], L['models'])
        ok('the default\'s tooltip says what it is now, with its effort', L['tips'][0].endswith(': now Claude Sonnet 5.6 at High'), L['tips'][0])
        ok('another building, in a folder whose T3 project has no default of its own: the PC\'s, Opus 5.5', ev(f"() => T3.agentLabel(T3.AGENTS[0], {json.dumps(str(other))})") == "T3's default (Opus 5.5)"
           and ev(f"() => T3.agentLabel(T3.AGENTS[0], {json.dumps(str(other / 'sub'))})") == "T3's default (Opus 5.5)")
        ok('a folder inside Garden planner\'s T3 project takes its default', ev(f"() => T3.agentLabel(T3.AGENTS[0], {json.dumps(str(garden / 'src'))})") == "T3's default (Sonnet 5.6)")
        pg.screenshot(path=str(SHOTS / '1010-t3-models.png'))
        # each model's own efforts
        pg.click('.oc-agents [data-agent="claude-haiku-5-6"]'); pg.wait_for_timeout(150)
        effs = ev("() => [...document.querySelectorAll('.oc-agents [data-effort]')].map(e => e.textContent)")
        ok('a model shows only the efforts T3 offers for it: Haiku 5.6, Low, Medium, High', effs == ['Low', 'Medium', 'High'], effs)
        ok('with no Extra high, the building takes the model\'s own default effort, Medium', line() == 'T3 agent: Claude Haiku 5.6, Medium∨', line())
        pg.click('.oc-agents [data-effort="high"]'); pg.wait_for_timeout(150)
        pg.click('#ocAgentPick'); pg.wait_for_timeout(150)
        pg.click('.oc-agents [data-agent="claude-opus-5-7"]'); pg.wait_for_timeout(150)
        ok('the building keeps its effort where the next model offers it: Opus 5.7 at High, its five efforts listed', line() == 'T3 agent: Claude Opus 5.7, High∨'
           and ev("() => document.querySelectorAll('.oc-agents [data-effort]').length") == 5, line())
        # B1 and B2: a pick T3 no longer lists
        ev("() => OpenInClaude.close()")
        ev(f"() => localStorage.setItem('nullovation-city:t3Agent', JSON.stringify({{ '{gp}': 'claude-opus-5-5' }}))")
        open_panel()
        ok('a building on Opus 5.5 is on the newest Opus, 5.7, by itself (B1)', line() == 'T3 agent: Claude Opus 5.7, High>' and note() == 'Opus 5.7', (line(), note()))
        ev("() => { window.__opened.length = 0; }")
        pg.click('.oc-panel .oc-tile[data-kind="t3"]'); pg.wait_for_timeout(300)
        sends = ev("() => [...window.__sub].filter(([k]) => /^t3\\/send-/.test(k)).map(([k, f]) => JSON.parse(f.text))")
        ok('and its send names Opus 5.7, at its effort', len(sends) == 1 and sends[0]['provider'] == 'claudeAgent' and sends[0]['model'] == 'claude-opus-5-7' and sends[0]['effort'] == 'high', sends)
        ev("() => { for (const k of [...window.__sub.keys()]) if (/^t3\\/send-/.test(k)) window.__sub.delete(k); }")
        ev(f"() => localStorage.setItem('nullovation-city:t3Agent', JSON.stringify({{ '{gp}': 'claude-mythos-1' }}))")
        open_panel()
        ok('a pick whose kind T3 no longer has at all falls back to T3\'s default', line() == "T3 agent: T3's default (Sonnet 5.6)>" and note() == 'default', line())
        ok('a thread on a model T3 no longer lists still says its name', ev("() => T3.shortOf('claude-opus-5-5')") == 'Opus 5.5' and ev("() => T3.shortOf('claude-fable-5')") == 'Fable 5')
        ev("() => OpenInClaude.close()")
        # a watcher from before 1.0.13, with no models: the list stays as it was
        put_watch({**snap, 'at': int(time.time() * 1000), 'models': None, 'defaults': None})
        ok('a watcher that says no models leaves the list as it was', ev("() => T3.AGENTS.map(a => a.id)") == ['default', 'claude-fable-5-2', 'claude-opus-5-7', 'claude-sonnet-5-6', 'claude-haiku-5-6', 'claude-tern-1'])
        # kept in this browser, for when the watcher is away
        kept = ev("() => JSON.parse(localStorage.getItem('nullovation-city:t3Models'))")
        ok('the list and the defaults are kept in this browser', kept and [m['id'] for m in kept['models']][0] == 'claude-opus-5-7' and kept['defaults']['global']['model'] == 'claude-opus-5-5', kept and kept.get('defaults'))
        pg.reload(); pg.wait_for_timeout(1800)
        ok('after a reload with no watcher, the list last seen, with T3\'s defaults', ev("() => T3.AGENTS.map(a => a.id)") == ['default', 'claude-fable-5-2', 'claude-opus-5-7', 'claude-sonnet-5-6', 'claude-haiku-5-6', 'claude-tern-1']
           and ev(f"() => T3.agentLabel(T3.AGENTS[0], {json.dumps(str(garden))})") == "T3's default (Sonnet 5.6)")
        b.close()
finally:
    httpd.shutdown()
    shutil.rmtree(work, ignore_errors=True)

real = [e for e in errors if 'Failed to load resource' not in e]
ok('no console errors', not real)
for e in real[:10]: print('  ', e)
