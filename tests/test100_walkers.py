"""Pass 100: the walkers (1.0.11, Walking Worker, Round 3, the task "Suggest uses for the walking worker, with other
workers and critters"). On the map, among the street's people: pigeons on the park paths and a plaza's paving that
flutter up when someone comes close, a duck and three ducklings that walk in to swim a round of the pond, and fireflies
over every park at night. On the panels, each on something already there, taking no room of its own: Claude's Visor
flying about the status card's leader box while Claude works, a snail on that box's bottom line while a command runs on
in the background, a cat on an empty building's progress bar, Gus's crew pacing the building view's progress bar while
Claude works, the leader strolling on its panel's line, ants on New project and Task while sync moves, a cat on
the side bar's foot, the leader at work pacing on its thought bubble and falling when it goes, and Gus's crew sweeping
on his face while the truck cleans. None show in the old art style or on Still."""
import json, pathlib, shutil, tempfile, time
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, until, work_dir

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))

work = pathlib.Path(work_dir(prefix='nc-walk-'))
garden = work / 'Garden planner'
garden.mkdir(parents=True)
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
  getFileHandle: async (n, o) => { if (!window.__sub.has(n) && !(o && o.create)) fail('NotFoundError'); return subfile(n); },
  removeEntry: async n => { window.__sub.delete(n); },
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }];
    for (const k of [...window.__sub.keys()]) if (!k.includes('/')) yield [k, subfile(k)]; } };
window.showDirectoryPicker = async () => window.__cdir;
"""
LIVE = "() => Walkers._test.live()"
def wait(pg, js, timeout=10000):
    return until(pg, lambda: pg.evaluate(js), timeout)
def walker(pg, prefix):
    return next((w for w in pg.evaluate(LIVE) if w['key'].startswith(prefix)), None)
def box(pg, sel):
    return pg.evaluate("(s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; }", sel)
def shot(pg, name, sel, pad=16):
    b = box(pg, sel)
    if b: pg.screenshot(path=str(SHOTS / name), clip={'x': max(0, b[0] - pad), 'y': max(0, b[1] - pad), 'width': b[2] + 2 * pad, 'height': b[3] + 2 * pad})

try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2)
        ctx.add_init_script(TEST_CITY)
        ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t100')) { sessionStorage.setItem('nc-t100', '1'); localStorage.setItem('nullovation-city:light', 'day'); } } catch (e) {}")
        ctx.add_init_script(FAKE)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE); pg.wait_for_timeout(1500)
        ev = pg.evaluate
        ok('the new art style is the default, the street running', ev("() => ArtStyle.isNew() && Traffic.active()"))

        # ---------------- the map's critters ----------------
        parks = ev("() => Critters._test.parks()")
        kinds = sorted({q['id'] for q in parks})
        ok('the critters know the city\'s parks', len(parks) > 0, parks)
        flock = [q for q in parks if q['id'] in ('park', 'plaza')]
        KINDS = "() => Critters.items([]).reduce((o, i) => { o[i.kind] = (o[i.kind] || 0) + 1; return o; }, {})"
        ev("() => Light.setMode('day')"); pg.wait_for_timeout(1500)
        got = ev(KINDS)
        ok('six pigeons on each park and plaza', got.get('pigeon') == 6 * len(flock) and ev("() => Critters._test.flocks().every(f => f.n === 6)"), (got, len(flock)))
        ok('no fireflies by day', not got.get('firefly'), got)
        if flock:
            L = flock[0]
            home = ev("(L) => { const h = Critters._test.PIG_HOME[L.id][0]; return Critters._test.lotPt(L, h[0], h[1]); }", L)
            ev("(at) => Critters.items([at])", home)
            ok('someone walking close: a pigeon flutters up', any(f['flying'] > 0 for f in ev("() => Critters._test.flocks()")), ev("() => Critters._test.flocks()"))
            # a close look at a park's pigeons
            ev("(L) => { const [i, j] = Critters._test.lotPt(L, 3.2, 1.7); const [x, y] = MapView.tileToWorld(i, j); MapView.setCam({ x, y: y - 6, z: 8 }); }", L)
            pg.wait_for_timeout(1200)
            pg.screenshot(path=str(SHOTS / '1000-pigeons.png'), clip={'x': 520, 'y': 300, 'width': 520, 'height': 300})
        ponds = [q for q in parks if q['id'] == 'pond']
        if ponds:
            L = ponds[0]
            # the family half way round: in the water
            t_mid = ev("() => Critters._test.DUCK_TOTAL") * 0.5
            hashv = (L['u'] * 7 + L['v'] * 13) % 10
            skew = ((t_mid - hashv * 7) % ev("() => Critters._test.DUCK_CYC")) * 1000
            ev("(s) => Critters._test.skew(s - performance.now())", skew)
            got = ev(KINDS)
            ok('half way round, the duck and its three ducklings are on the pond', got.get('duck') == 1 * len(ponds) and got.get('duckling') == 3 * len(ponds), got)
            ev("(L) => { const [i, j] = Critters._test.lotPt(L, 2, 2); const [x, y] = MapView.tileToWorld(i, j); MapView.setCam({ x, y: y - 4, z: 8 }); }", L)
            pg.wait_for_timeout(1000)
            pg.screenshot(path=str(SHOTS / '1001-ducks.png'), clip={'x': 470, 'y': 250, 'width': 500, 'height': 400})
            ev("(s) => Critters._test.skew(s - performance.now())", ((2.0 - hashv * 7) % ev("() => Critters._test.DUCK_CYC")) * 1000)
            pg.wait_for_timeout(600)
            pg.screenshot(path=str(SHOTS / '1002-ducks-walk-in.png'), clip={'x': 470, 'y': 250, 'width': 500, 'height': 400})
            ev("() => Critters._test.skew(0)")
        ok('every city here has a pond or a park to test on', bool(ponds) and bool(flock), kinds)
        ev("() => Light.setMode('night')"); pg.wait_for_timeout(2500)
        flies = ev(KINDS).get('firefly', 0)
        ok('at night, fireflies blink over every park', flies >= len(parks) * 3, (flies, len(parks)))
        pg.screenshot(path=str(SHOTS / '1003-fireflies.png'), clip={'x': 420, 'y': 200, 'width': 600, 'height': 450})
        ev("() => Light.setMode('day')"); pg.wait_for_timeout(1500)
        ev("() => ArtStyle.setStyle('old')")
        ok('the old art style: no critters', ev("() => Critters.items([]).length") == 0)
        ev("() => ArtStyle.setStyle('new')")
        ev("() => MapView.frameAll()")

        # ---------------- the panels ----------------
        gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
        ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: 'l-g', label: '', url: {json.dumps(str(garden))}, icon: 'folder', shortcut: true }});
            const l = blankLeader({{ name: 'Fern Rowe', role: 'Head Gardener', color: '#74C997' }}); DB.leaders.push(l); setLeader(p, l.id); window.changed(p); }}""")
        task = ev(f"() => getProject('{gp}').todos.find(t => !t.done).text")
        ev("() => Settings.open('links')"); pg.wait_for_timeout(200)
        pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500)
        ev("() => Settings.close()"); pg.wait_for_timeout(300)
        def put(sid, **o):
            now = int(time.time() * 1000)
            d = {'v': 1, 'app': 'nullovation-city', 'kind': 'claude-session', 'session': sid, 'cwd': str(garden), 'task': task, 'project': '', 'state': 'working',
                 'at': now, 'since': now - 120000, 'started': now - 120000}
            d.update(o)
            ev("([k, text]) => { window.__sub.set(k, { text, t: Date.now() + (window.__ct++) }); }", [sid + '.json', json.dumps(d)])
            ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(400)

        # the side bar's foot: a cat now and then, on the buttons' tops
        foot_h = ev("() => document.querySelector('.sb-foot').getBoundingClientRect().height")
        wait(pg, "() => Walkers._test.live().some(w => w.key === 'cat-foot' && w.phase !== 'wait')", timeout=14000)
        w = walker(pg, 'cat-foot')
        top = ev("() => Math.min(...[...document.querySelectorAll('.sb-foot .btn')].map(b => b.getBoundingClientRect().top))")
        ok('a cat walks the side bar\'s foot, standing on its buttons\' top edge', w and w['phase'] in ('in', 'stay') and w['box'][1] + w['box'][3] == round(top) - 2, (w, top))
        ok('it takes no room: the foot keeps its height', abs(ev("() => document.querySelector('.sb-foot').getBoundingClientRect().height") - foot_h) < 0.5)
        wait(pg, "() => Walkers._test.live().some(w => w.key === 'cat-foot' && w.phase === 'stay')", timeout=12000)
        pg.wait_for_timeout(1500)
        shot(pg, '1010-cat-foot.png', '.sb-foot')

        # Claude at work: the Visor on the status card, the crew in the building view, the leader on its thought
        put('w-1', thought='The beds go in the order they are planted, so the cat can sit on the last one.', thoughtAt=int(time.time() * 1000))
        ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(800)
        for k in range(4):
            if 'Claude is working' in ev("() => document.querySelector('#bubble').innerText"): break
            ev("() => { const b = document.querySelector('#bubble .lc-pg:not([disabled])[aria-label*=\"ext\"]') || [...document.querySelectorAll('#bubble button')].find(b => /next/i.test((b.getAttribute('aria-label') || '') + (b.title || ''))); if (b) b.click(); }"); pg.wait_for_timeout(400)
        wait(pg, f"() => Walkers._test.live().some(w => w.key === 'visor:{gp}' && w.box[2] > 0)", timeout=4000)
        w = walker(pg, 'visor:')
        lc = box(pg, '#bubble .b-leader .lc')
        ok('Claude at work: a Visor flies in the status card\'s leader box, the box its whole canvas', w and w['kind'] == 'box' and w['box'] == lc, (w, lc))
        ok('no snail while Claude works in the foreground', walker(pg, 'snail:') is None)
        link = ev("() => { const a = document.querySelector('#bubble .b-leader .lc a, #bubble .b-leader .lc button'); if (!a) return null; const r = a.getBoundingClientRect(); const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return e === a || a.contains(e); }")
        ok('a click goes through it to what is under it', link is True, link)
        pg.wait_for_timeout(1200)
        shot(pg, '1011-visor.png', '#bubble .b-leader .lc')
        pg.wait_for_timeout(900)
        shot(pg, '1011-visor-b.png', '#bubble .b-leader .lc')
        ok('the leader at work paces on its thought bubble in News', wait(pg, "() => Walkers._test.live().some(w => w.key.startsWith('pacer:') && w.box[2] > 0)", timeout=3000))
        w = walker(pg, 'pacer:')
        th = box(pg, '#newsWork .news-thought')
        ok('its feet on the bubble\'s top, kept off its round corners', w and w['box'][1] + w['box'][3] == th[1] and w['box'][0] == th[0] + 10 and w['box'][2] == th[2] - 20, (w, th))
        pg.wait_for_timeout(1500)
        shot(pg, '1012-pacer.png', '#sbNews', pad=4)
        ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(900)
        ev("() => document.querySelector('#pv [data-sec=\"todos\"] .fv-prog').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(300)   # under the leader's panel, below the window's foot
        wait(pg, f"() => Walkers._test.live().some(w => w.key === 'crew:{gp}' && w.box[2] > 0)", timeout=3000)
        w = walker(pg, 'crew:')
        bar = box(pg, '#pv [data-sec="todos"] .fv-prog .bar')
        ok('the building view: Gus\'s crew paces on the Tasks bar while Claude works', w and w['box'][1] + w['box'][3] == bar[1] - 2 and w['box'][0] == bar[0] - 2 and w['box'][2] == bar[2] + 4, (w, bar))
        pg.wait_for_timeout(1500)
        shot(pg, '1013-crew.png', '#pv [data-sec="todos"] .fv-prog', pad=24)
        # the leader strolls on its panel's bottom line, now and then
        ev("() => document.querySelector('#pvLeader').scrollIntoView({ block: 'center' })")
        wait(pg, "() => Walkers._test.live().some(w => w.key.startsWith('stroll:') && w.phase === 'stay')", timeout=24000)
        w = walker(pg, 'stroll:')
        card = box(pg, '#pvLeader .ch')
        ok('the leader strolls on its panel\'s bottom line, stops and waves', w and w['phase'] == 'stay' and w['box'][1] + w['box'][3] == card[1] + card[3], (w, card))
        pg.wait_for_timeout(900)
        shot(pg, '1014-stroll.png', '#pvLeader .ch')
        ev("() => FullView.close()"); pg.wait_for_timeout(700)
        ok('the view closed, its walkers go', walker(pg, 'crew:') is None and walker(pg, 'stroll:') is None, ev(LIVE))

        # a command running on in the background: the snail on the box's bottom line
        now = int(time.time() * 1000)
        put('w-1', state='background', until=now + 30 * 60000, thought='')
        ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(600)
        wait(pg, f"() => Walkers._test.live().some(w => w.key === 'snail:{gp}' && w.box[2] > 0)", timeout=3000)
        w = walker(pg, 'snail:')
        lc = box(pg, '#bubble .b-leader .lc')
        ok('a command running on: a snail crawls on the leader box\'s bottom line', w and w['box'][1] + w['box'][3] == lc[1] + lc[3] and w['box'][0] == lc[0] and w['box'][2] == lc[2], (w, lc))
        wait(pg, "() => !Walkers._test.live().some(w => w.key.startsWith('visor:'))", timeout=3000)
        ok('the Visor flew off', walker(pg, 'visor:') is None)
        got = pg.evaluate("() => { const v = Walkers._test.visor(); v.step(0.05, 200, 80); v.ending = true; v.step(0.05, 200, 80); v.ending = false; for (let i = 0; i < 20; i++) v.step(0.05, 200, 80); return v.at().every(Number.isFinite); }")
        ok('one whose first hover Claude stopping cut short flies on when Claude starts again (1.0.23)', got is True, got)
        pg.wait_for_timeout(2000)
        shot(pg, '1015-snail.png', '#bubble .b-leader .lc')

        # the thought gone: the leader falls out of the screen
        put('w-1', state='done', reply='Done.', thought='')
        ok('the thought gone, the leader falls from it', wait(pg, "() => Walkers._test.live().some(w => w.falling)", timeout=3000), ev(LIVE))
        ok('it falls over the page', ev("() => !!document.querySelector('body > canvas.walker.falling')"))
        ok('and is gone once out of the screen', wait(pg, "() => !document.querySelector('canvas.walker.falling')", timeout=4000))
        for _ in range(2): pg.keyboard.press('Escape')

        # an empty building: the cat on its progress bar
        empty = ev("""() => { const f = freePlots()[0]; const p = blankProject({ name: 'New building', generic: 'kiosk', plot: { u: f.u, v: f.v } });
          DB.projects.push(p); window.changed(p); MapView.invalidate(); return p.id; }""")
        pg.wait_for_timeout(400)
        ev(f"() => MapView.select('{empty}')"); pg.wait_for_timeout(600)
        wait(pg, f"() => Walkers._test.live().some(w => w.key === 'cat-card:{empty}' && w.phase === 'stay')", timeout=12000)
        w = walker(pg, 'cat-card:')
        bar = box(pg, '#bubble .b-prog .bar')
        ok('an empty building\'s card: the cat on its progress bar', w and w['box'][1] + w['box'][3] == bar[1] - 2 and w['box'][0] == bar[0] - 2, (w, bar))
        pg.wait_for_timeout(1600)
        shot(pg, '1016-cat-card.png', '#bubble', pad=4)
        ev(f"() => {{ addTasks(getProject('{empty}'), [{{ text: 'A first task' }}], {{ name: 'To do' }}); window.changed(getProject('{empty}')); }}")
        ok('a task added: the cat leaves', wait(pg, f"() => !Walkers._test.live().some(w => w.key === 'cat-card:{empty}')", timeout=3000))
        for _ in range(2): pg.keyboard.press('Escape')

        # sync sending, then bringing changes in: ants on New project and Task
        ev("() => { window.__mv = { going: '', n: 0, dir: '' }; Sync.connected = () => true; Sync.moves = () => window.__mv; }")
        pg.wait_for_timeout(700)
        ok('no ants for moves before the city looked', walker(pg, 'ants') is None)
        ev("() => { window.__mv = { going: 'out', n: 1, dir: 'out' }; }")
        wait(pg, "() => Walkers._test.live().some(w => w.key === 'ants' && w.at.length >= 2)", timeout=4000)
        w = walker(pg, 'ants')
        nb, tb = box(pg, '#btnNew'), box(pg, '#btnTask')
        ok('sync sends: ants carry bits across New project and Task, on their tops', w and w['box'][1] + w['box'][3] == nb[1] - 2 and w['box'][0] == nb[0] - 2 and w['box'][0] + w['box'][2] == tb[0] + tb[2] + 2, (w, nb, tb))
        ok('left to right', ev("() => Walkers._test.live().find(w => w.key === 'ants').at[0]") > ev("() => Walkers._test.live().find(w => w.key === 'ants').at.slice(-1)[0]"))
        pg.wait_for_timeout(1200)
        shot(pg, '1017-ants.png', '#newBtns', pad=14)
        ev("() => { window.__mv = { going: '', n: 1, dir: 'out' }; }")
        ok('the send over, the line marches off and is gone', wait(pg, "() => !Walkers._test.live().some(w => w.key === 'ants')", timeout=15000))
        ev("() => { window.__mv = { going: 'in', n: 2, dir: 'in' }; }")
        wait(pg, "() => Walkers._test.live().some(w => w.key === 'ants' && w.at.length >= 2)", timeout=4000)
        at = ev("() => Walkers._test.live().find(w => w.key === 'ants').at")
        ok('sync brings changes in: they carry them back, right to left', at[0] < at[-1], at)
        ev("() => { window.__mv = { going: '', n: 2, dir: 'in' }; }")

        # the garbage truck cleaning: Gus's crew sweeps on his face
        ev(f"() => Garbage._test.force('{gp}', 40)"); pg.wait_for_timeout(1200)
        ev("() => { window.__trucks = Garbage.trucks; Garbage.trucks = () => 1; News.renderSection(); }")
        ok('the truck cleaning: Gus\'s crew sweeps on top of his face in News', wait(pg, "() => Walkers._test.live().some(w => w.key === 'sweep' && w.box[2] > 0)", timeout=3000))
        w = walker(pg, 'sweep')
        face = ev("() => { const l = Gus.holder(); const f = document.querySelector('#newsList .news-tile[data-k=\"ld:' + l.id + '\"] .ld-face').getBoundingClientRect(); return [Math.round(f.left), Math.round(f.top), Math.round(f.width)]; }")
        ok('its feet on the face\'s top edge', w and w['box'][1] + w['box'][3] == face[1] - 2 and w['box'][0] == face[0] - 2, (w, face))
        pg.wait_for_timeout(2200)
        shot(pg, '1018-sweep.png', '#sbNews', pad=4)
        ev("() => { Garbage.trucks = window.__trucks; }")
        ok('the truck gone, so is the crew', wait(pg, "() => !Walkers._test.live().some(w => w.key === 'sweep')", timeout=3000))
        ev(f"() => Garbage._test.force('{gp}', null)")

        # the old art style and Still: none
        put('w-2', state='working')
        ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(800)
        wait(pg, "() => Walkers._test.live().some(w => w.key.startsWith('visor:'))", timeout=3000)
        ev("() => ArtStyle.setStyle('old')"); pg.wait_for_timeout(700)
        ok('the old art style: no walkers, no canvases', ev(LIVE) == [] and ev("() => document.querySelectorAll('canvas.walker').length") == 0, ev(LIVE))
        ev("() => ArtStyle.setStyle('new')")
        ok('back to the new style, they come back', wait(pg, "() => Walkers._test.live().some(w => w.key.startsWith('visor:'))", timeout=3000))
        ev("() => Motion.set('still')"); pg.wait_for_timeout(700)
        ok('Still: no walkers', ev(LIVE) == [] and ev("() => document.querySelectorAll('canvas.walker').length") == 0, ev(LIVE))
        ev("() => Motion.set('full')")
        ok('no console errors', not errors, errors[:5])
        b.close()
finally:
    shutil.rmtree(work, ignore_errors=True)
