"""Pass 131: a rocket for each push (his task "Launch a rocket for each push"; Fun Things, Round 1, and Push Rocket,
Round 1). A push Claude tells the city about, and an attack that ends pushed, send a rocket up from the building's roof
with the newest version in its smoke; a commit not pushed sends none, and one push never goes up twice. With no version
it goes up with smoke alone. A push you were not looking at waits until the building is on screen, then one rocket goes
up with the newest version. It goes with its liftoff sound. The skill's rules raise a project's version with every commit and report every push."""
import importlib.util, json
from testkit import *
from playwright.sync_api import sync_playwright

fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else f'  [{extra}]'))
    if not cond: fails.append(name)
errors = []

# ---------- the rules (the version with every commit, every push reported) ----------
SK = SKILLS / 'nullovation-city'
rules = (SK / 'references' / 'commit.md').read_text(encoding='utf-8')
skill, attack = (SK / 'SKILL.md').read_text(encoding='utf-8'), (SK / 'references' / 'attack.md').read_text(encoding='utf-8')
ok('the commit rules raise the project\'s version with every commit, once until it is committed, and start one where there is none',
   all(x in rules for x in ['**Raise the version:**', 'Once per commit', 'a `VERSION` file at its root with `0.1.0`', 'The project\'s own rules come first']), rules)
ok('every push Claude makes is reported with a committed change, but not an attack\'s, which the watcher tells', '## After any push' in rules and 'Never in an attack' in rules
   and 'except in an attack' in skill, rules)
ok('the attack\'s merge raises other projects\' versions by the same rules', 'as `references/commit.md` raises it' in attack, attack)

# ---------- the watcher names the newest commit it pushed ----------
spec = importlib.util.spec_from_file_location('t3links', ROOT / 'src' / 'setup' / 'nullovation-t3-links.py')
t3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(t3)
t3.git = lambda folder, *args, **kw: (0, 'Fix the beds at the finish (1.0.9)', '') if args[0] == 'log' else (0, '', '')
ok('a pushed attack carries its last commit\'s Summary, so the smoke names a finish\'s fix too', t3.last_of({'folder': 'x', 'base': 'main'}, True) == {'last': 'Fix the beds at the finish (1.0.9)'})
ok('one not pushed carries none', t3.last_of({'folder': 'x', 'base': 'main'}, False) == {})
run = {'folder': 'x', 'base': 'main', 'head': 'a' * 40}
ok('and it leaves alone the commit the attack started from, which its merges are checked against', {**run, **t3.last_of(run, True)}['head'] == 'a' * 40)

FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
SHA = lambda c: c * 40

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t131')) { sessionStorage.setItem('nc-t131', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'none'); localStorage.setItem('nullovation-city:traffic', '0'); localStorage.setItem('nullovation-city:garbage', '0'); localStorage.setItem('nullovation-city:ghosts', '0'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof Rocket !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000)
    pg.wait_for_timeout(1200)
    js = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        js(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")

    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400)
    close_settings(pg)

    air = lambda: js("() => Rocket._test.flights.map(f => ({ pid: f.pid, version: f.version }))")
    waits = lambda: js("() => Rocket._test.waits()")
    clear = lambda: (js("() => { Rocket._test.flights.length = 0; }"), pg.wait_for_timeout(100))
    up = lambda: pg.wait_for_function("() => Rocket._test.flights.length > 0", timeout=8000)
    def drop(name, commits, pushed=True):
        d = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'Committed',
             'changes': [{'do': 'committed', 'commits': [{'id': i, 'summary': s} for i, s in commits], 'branch': 'main', 'pushed': pushed}]}
        js(f"() => window.__sub.set('inbox/{name}', {{ text: {json.dumps(json.dumps(d))}, t: Date.now() }})")
        js("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(300)

    got = js("() => ['Beds on a grid (1.0.4)', 'Wizard 1.3.0 and skill 1.3.0: You choose', 'T3 v0.1.17 is read (2.1)', 'Draft the missing features', 'Move 3.5 px (v1.2.3).'].map(Rocket.versionOf)")
    ok(f'the version in a Summary: in brackets at its end, else the first three-part number, else none ({got})', got == ['1.0.4', '1.3.0', '2.1', '', '1.2.3'], got)
    got = js("() => [Rocket.newest(['1.0.9', '1.0.31', '', '1.0.26']), Rocket.newest(['1.2', '1.10']), Rocket.newest([''])]")
    ok(f'the newest of several ({got})', got == ['1.0.31', '1.10', ''], got)

    # ---------- a push goes up, with its newest version ----------
    heard = lambda: js("() => Sound._test.log().filter(e => e.id === 'liftoff')")
    drop('2026-12-26-1000-garden.json', [(SHA('a'), 'Beds on a grid (1.0.4)'), (SHA('b'), 'Seeds sorted (1.0.5)')])
    up()
    ok(f'a pushed commit sends one rocket up from its building, the newest version in its smoke ({air()})', air() == [{'pid': gp, 'version': '1.0.5'}] and waits() == {}, (air(), waits()))
    got = heard()
    ok(f'and it goes with its liftoff, in the alerts group ({got})', len(got) == 1 and got[0]['group'] == 'alerts', got)
    pg.wait_for_timeout(700)
    pg.screenshot(path=str(SH / '1310-rocket-up.png'))
    pg.wait_for_timeout(4200)
    pg.screenshot(path=str(SH / '1311-rocket-version.png'))
    pg.wait_for_function("() => Rocket._test.flights.length === 0", timeout=12000)
    ok('and it is over once its smoke has blown away', air() == [])

    drop('2026-12-26-1001-garden.json', [(SHA('a'), 'Beds on a grid (1.0.4)'), (SHA('b'), 'Seeds sorted (1.0.5)')])
    pg.wait_for_timeout(1200)
    ok('the same push said twice goes up once', air() == [] and waits() == {}, (air(), waits()))
    drop('2026-12-26-1002-garden.json', [(SHA('c'), 'Kept on this PC (1.0.6)')], pushed=False)
    pg.wait_for_timeout(1200)
    ok('a commit that was not pushed sends nothing up', air() == [] and waits() == {}, (air(), waits()))
    drop('2026-12-26-1003-garden.json', [(SHA('d'), 'Draft the missing features')])
    up()
    ok(f'with no version it goes up with smoke alone ({air()})', air() == [{'pid': gp, 'version': ''}], air())
    clear()

    # ---------- one you were not looking at waits (B1) ----------
    def waits_under(what, on, off, ids):
        js(on); pg.wait_for_timeout(200)
        drop(f'2026-12-26-11{ids}-garden.json', [(SHA(ids), 'Waters at dawn (1.0.7)')])
        pg.wait_for_timeout(1400)
        held = air() == [] and waits() == {gp: {'version': '1.0.7'}}
        quiet = len(heard())
        js(off)
        try: up()
        except Exception: pass
        ok(f'{what}: it waits, then goes up, heard, once you can see it', held and air() == [{'pid': gp, 'version': '1.0.7'}] and len(heard()) == quiet + 1, (held, air(), waits(), quiet, heard()))
        clear()

    cam = js("() => MapView.camState()")
    away = "() => MapView.setCam({ x: 2000, y: 2000, z: 8 })"
    back = f"() => MapView.setCam({{ x: {cam['x']}, y: {cam['y']}, z: {cam['z'] / cam['dpr']} }})"
    js(away); pg.wait_for_timeout(200)
    drop('2026-12-26-1200-garden.json', [(SHA('e'), 'Paths kept wide (1.0.8)')])
    drop('2026-12-26-1201-garden.json', [(SHA('f'), 'Beds numbered (1.0.10)')])
    drop('2026-12-26-1202-garden.json', [(SHA('0'), 'Notes on each bed')])
    pg.wait_for_timeout(1000)
    ok(f'off screen, three pushes make one waiting rocket, with the newest version ({waits()})', air() == [] and waits() == {gp: {'version': '1.0.10'}}, (air(), waits()))
    ok('and it is kept in this browser', js("() => JSON.parse(localStorage.getItem('nullovation-city:rockets')).wait") == {gp: {'version': '1.0.10'}})
    js(back)
    up()
    ok(f'back on the building, one goes up ({air()})', air() == [{'pid': gp, 'version': '1.0.10'}] and waits() == {}, (air(), waits()))
    clear()
    waits_under('under its status card', f"() => MapView.select('{gp}')", "() => MapView.deselect()", '1')
    waits_under('with a popup over the city', "() => Panel.open('x', (a) => {})", "() => Panel.close()", '2')
    waits_under('on Still', "() => { Motion.set('still'); MapView.invalidate(); }", "() => { Motion.set('full'); MapView.invalidate(); }", '3')

    # ---------- an attack that ended pushed ----------
    def attack(aid, pushed, last=''):
        js(f"""() => {{ const p = getProject('{gp}'), t = p.todos[0]; p.attacks = [...(p.attacks || []), {{ id: '{aid}', at: Date.now() - 60000, folder: 'C:\\\\g',
          tasks: [{{ id: t.id, key: 'k1', title: t.text, branch: 'attack/x', ra: '' }}] }}]; changed(p, {{ touch: false }}); }}""")
        view = {'id': aid, 'project': 'Garden planner', 'folder': 'C:\\g', 'base': 'main', 'started': 1, 'state': 'finished', 'ended': 2, 'pushed': pushed, **({'last': last} if last else {}),
                'env': 'e', 'line': [], 'merge': {}, 'finish': {}, 'tasks': [{'key': 'k1', 'title': 'x', 'branch': 'attack/x', 'kind': 'build', 'thread': 'mcp:t', 'state': 'merged', 'version': '1.1.0'}]}
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'running': True, 't3': '0.1.17', 'threads': [], 'attacking': 1, 'attacks': [view], 'folders': []}
        js("d => window.__sub.set('t3/watch.json', { text: JSON.stringify({ ...d, at: Date.now() }), t: Date.now() })", d)
        js("() => T3.readWatch()"); pg.wait_for_timeout(1500)

    attack('aLocal', False)
    ok('an attack that ended with nothing pushed sends none up', air() == [] and waits() == {}, (air(), waits()))
    attack('aPush', True, 'Fix the beds at the finish (1.1.1)')
    try: up()
    except Exception: pass
    ok(f'an attack that pushed sends one up, with the version of its last commit ({air()})', air() == [{'pid': gp, 'version': '1.1.1'}], (air(), waits()))
    clear()
    ok('no console errors', not errors, errors[:5])
    b.close()

print(f'\n{len(fails)} failed' if fails else '\nall passed')
sys.exit(1 if fails else 0)
