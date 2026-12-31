"""Pass 153: a running attack as a wall of pictures (his task "Show an attack as a wall of pictures, one for each task";
Attack UX: Creative, Round 1, A3). The switch in the leader's box goes between its list and the wall: three cards in a row,
a task each, with the last picture its Claude looked at, its title and its tile. A picture opens large, with the ones
before it; a task with none shows its round, or what Claude said last. A wall drawn again keeps its pictures, new ones come
by themselves, and what waits for a press has its button there too. Played with the Claude folder held in memory and the
watcher's files written by hand; the watcher's own part, finding the pictures, is in test154."""
import json
from playwright.sync_api import sync_playwright
from testkit import ROOT, SOME, FILE, SHOTS, TEST_CITY, open_settings, close_settings, until, large

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

FAKE = (ROOT / 'tests' / 'test137_attack_intention.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0].replace('\\\\', '\\')
SHOT = """window.shotOf = (w, h, words, color) => new Promise(done => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = w; c.height = h;
  g.fillStyle = color; g.fillRect(0, 0, w, h); g.fillStyle = '#FFF3DC'; g.font = Math.max(12, w / 12) + 'px sans-serif'; g.fillText(words, w / 12, Math.min(h / 2, 200)); c.toBlob(done, 'image/png'); });"""
FOLDER = 'C:\\Users\\me\\garden'
Q = lambda i: {'id': 'A%d' % i, 'section': 'A', 'title': 'Question %d' % i, 'question': 'What about %d?' % i, 'options': ['Yes', 'No'], 'recommend': 'Yes'}
ROUND = {'config': {'title': 'Plan File, Round 1', 'needs_wizard': '0.4.0'}, 'questions': [Q(1), Q(2)]}
M = 60_000

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1100}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t153')) { sessionStorage.setItem('nc-t153', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE); ctx.add_init_script(SHOT)
    pg = ctx.new_page(); pg.set_default_timeout(8000)
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); until(pg, lambda: pg.evaluate("() => typeof Attack !== 'undefined' && !!document.querySelector('#btnAttack') && DB.projects.some(p => p.name === 'Garden planner')"))
    ev = pg.evaluate
    ev("() => News._test.typeMs(0)")
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    names = ['Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app']
    keys = dict(zip(names, ['k1', 'k2', 'k3', 'k4', 'k5']))
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    there = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    now = lambda: ev('() => Date.now()')
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    ev(f"""(ks) => {{ const p = getProject('{gp}'), now = Date.now(); p.attacks = [{{ id: 'aX', at: now - 38 * 60000, folder: {json.dumps(FOLDER)},
      tasks: Object.entries(ks).map(([t, k]) => ({{ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '' }})) }}];
      const t = p.todos.find(x => x.text === 'Save a plan as a file'); giveRound(t, makeRound({{ round: {json.dumps(ROUND)}, answers: null }}, 'round-x.json'));
      changed(p, {{ touch: false }}); }}""", keys)
    started = ev(f"() => getProject('{gp}').attacks[0].at")

    def shot(name, *a): ev("async ([n, a]) => { const f = await shotOf(...a); window.__sub.set('t3/files/' + n, { text: f, t: Date.now() }); }", [name, list(a)])
    def pictures(at, tasks, run='aX'):
        ev("([p, d]) => window.__subput(p, d)", ['t3/attack-' + run + '/pictures.json', {'app': 'nullovation-city', 'kind': 't3-attack-pictures', 'version': 1, 'at': at, 'tasks': {k: [{'file': f, 'at': t, 'name': 'x.png'} for f, t in v] for k, v in tasks.items()}}])
    def view(states=None, extra=None, id='aX', ks=None, **more):
        ts = [{'key': k, 'title': t, 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, 'state': (states or {}).get(k, 'working'), **(extra or {}).get(k, {})} for t, k in (ks or keys).items()]
        return {'id': id, 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started, 'state': 'running', 'env': 'env-1', 'line': [], 'merge': {}, 'finish': {}, 'tasks': ts, **more}
    said = lambda k, words: {'id': 'mcp:th-' + k, 'env': 'env-1', 'title': k, 'status': 'running', 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': now(), 'created': 0, 'background': 0, 'pending': 0, 'last': {'text': words, 'more': False, 'at': now()}}
    def watch(attacks, threads=None, **kw):
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now(), 'running': True, 't3': '0.1.18', 'threads': threads or [],
             **{k: 1 for k in ('attacking', 'going', 'letting', 'tuning', 'trying', 'reviewing', 'several', 'readFirst', 'answering', 'waving', 'pictures')},
             'attacks': attacks, 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw}
        ev("(d) => window.__subput('t3/watch.json', d)", {k: v for k, v in d.items() if v is not None})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(200)
    cards = lambda: ev("""() => [...document.querySelectorAll('.atk-card')].map(c => { const q = s => { const e = c.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }, im = c.querySelector('.atk-pic img');
      return { key: c.dataset.row, pic: !!im && im.naturalWidth > 0 ? im.naturalWidth + 'x' + im.naturalHeight : null, dots: c.querySelectorAll('.atk-pic-dots i').length, said: q('.atk-pic-said'), hat: !!c.querySelector('.atk-pic .hat'), title: q('.atk-row-title'), word: q('.atk-state'), round: q('.atk-rt-name'), act: q('.atk-act') }; })""")
    card = lambda k: next((c for c in cards() if c['key'] == k), None)

    BLUE, GREEN = '#355C8A', '#3E6B4F'
    for i, n in enumerate(('one', 'two', 'six')): shot(f'w-beds00{n}.png', 1200, 760, f'Beds {i + 1}', GREEN)
    shot('w-icons001.png', 160, 90, 'Icon', BLUE)
    t0 = now()
    pictures(t0, {'k1': [('w-beds00one.png', t0 - 30 * M), ('w-beds00two.png', t0 - 20 * M), ('w-beds00six.png', t0 - 9 * M)], 'k3': [('w-icons001.png', t0 - 3 * M)]})
    STATES, TH = {'k2': 'round', 'k5': 'merged'}, [said('k4', 'The reminders fire at **dawn** now.')]
    EXTRA = {'k2': {'round': 'round-x.json'}, 'k5': {'version': '1.0.5', 'mergedAt': t0}}
    watch([view(STATES, EXTRA, pictured=t0)], TH)
    ev(f"() => Attack.open(getProject('{gp}'))"); pg.wait_for_timeout(200)

    # ---------- the switch, and the wall ----------
    ok('a running attack opens on its list, the switch beside the leader\'s line', there('.atk-lead .atk-see') and ev("() => document.querySelector('[data-key^=see-list]').getAttribute('aria-pressed')") == 'true' and there('.atk-row[data-row="k1"]') and not there('.atk-wall'))
    pg.click('[data-key^="see-pictures"]')
    until(pg, lambda: (card('k1') or {}).get('pic') and card('k3')['pic'])
    C = {c['key']: c for c in cards()}
    ok('Pictures shows a card for each task, the focus staying on the switch', sorted(C) == sorted(keys.values()) and not there('.atk-row[data-row="k1"]') and ev("() => document.activeElement.dataset.key") == 'see-pictures-aX', list(C))
    ok('in the list\'s order, what waits for you first', cards()[0]['key'] == 'k2', [c['key'] for c in cards()])
    box = ev("() => [...document.querySelectorAll('.atk-card')].map(c => { const r = c.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top)]; })")
    ok('three in a row', len({y for _, y in box[:3]}) == 1 and len({x for x, _ in box}) == 3 and box[3][1] > box[0][1], box)
    ok('a card has its task\'s last picture, a dot for each before it, its title and its tile', C['k1']['pic'] == '1200x760' and C['k1']['dots'] == 3 and C['k1']['title'] == names[0] and C['k1']['word'], C['k1'])
    ok('the last is the one shown', ev("() => document.querySelector('.atk-card[data-row=k1] img').src === ChatFiles.look('w-beds00six.png').url"))
    ok('one picture has no dots, and a small one keeps its size', C['k3']['dots'] == 0 and ev("() => getComputedStyle(document.querySelector('.atk-card[data-row=k3] img')).objectFit") == 'scale-down', C['k3'])
    ok('a task with none shows its round, with the hat, and its round\'s tile', C['k2']['hat'] and 'Plan File, Round 1' in C['k2']['said'] and C['k2']['round'] == 'Plan File, Round 1', C['k2'])
    ok('or what Claude said last, its marks taken off', C['k4']['said'] == '\u201cThe reminders fire at dawn now\u201d', C['k4'])
    ok('and with neither, it says there is none yet', C['k5']['said'] and not C['k5']['hat'], C['k5'])
    ok('the full tests and the push stay under the wall', there('.atk-last') and ev("() => document.querySelector('.atk-last').getBoundingClientRect().top > document.querySelector('.atk-wall').getBoundingClientRect().bottom"))
    pg.screenshot(path=str(SHOTS / 'test153_wall.png'))

    until(pg, lambda: there('#atkLeadLine a') and not there('#atkLeadLine.typing'), 6000)
    pg.click('#atkLeadLine a'); pg.wait_for_timeout(120)
    ok('the task the leader names is a link to its card', there('.atk-card[data-row="k2"].found'))

    # ---------- a picture, large ----------
    pg.click('.atk-card[data-row="k1"] .atk-pic'); pg.wait_for_timeout(250)
    big = lambda: ev("() => ({ title: document.querySelector('.cf-v-t').textContent, n: document.querySelector('.cf-v-n').textContent, src: ['one', 'two', 'six'].find(n => document.querySelector('.cf-v-mid img').src === ChatFiles.look('w-beds00' + n + '.png').url) })")
    B = big(); ok('pressed, it is large, with whose it is, when it was, and which', B['title'] == names[0] and '3 of 3' in B['n'] and ('AM' in B['n'] or 'PM' in B['n']) and B['src'] == 'six', B)
    pg.screenshot(path=str(SHOTS / 'test153_large.png'))
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(120); B = big(); ok('the arrow goes to the one before', '2 of 3' in B['n'] and B['src'] == 'two', B)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc closes it alone, the focus back on the card', not there('.cf-view') and ev('() => Attack.isOpen()') and ev("() => document.activeElement.dataset.key") == 'pic-k1')

    # ---------- drawn again, and a new picture ----------
    ev("() => { window.__im = document.querySelector('.atk-card[data-row=k1] img'); }")
    watch([view(STATES, EXTRA, pictured=t0)], TH + [said('k1', 'Checking the beds.')])
    ok('drawn again by the watcher\'s word, a picture is the same element, so it never blinks', ev("() => window.__im === document.querySelector('.atk-card[data-row=k1] img') && window.__im.isConnected"))
    shot('w-beds00new.png', 900, 600, 'Beds 4', BLUE)
    pictures(t0 + 5, {'k1': [('w-beds00six.png', t0 - 9 * M), ('w-beds00new.png', t0)], 'k3': [('w-icons001.png', t0 - 3 * M)]})
    watch([view(STATES, EXTRA, pictured=t0 + 5)], TH)
    got = until(pg, lambda: card('k1')['pic'] == '900x600')
    ok('a new picture comes by itself', got and card('k1')['dots'] == 2, card('k1'))
    pictures(t0 + 9, {'k1': [('w-beds00six.png', t0 - 9 * M), ('w-gone0001.png', t0)], 'k3': [('w-icons001.png', t0 - 3 * M)]})
    watch([view(STATES, EXTRA, pictured=t0 + 9)], TH)
    got = until(pg, lambda: card('k1')['pic'] == '1200x760')
    ok('one that is no longer kept gives its place to the one before', got and card('k1')['dots'] == 0, card('k1'))
    pg.click('.atk-card[data-row="k1"] .atk-row-title'); pg.wait_for_timeout(200)
    ok('its title opens the task', ev("() => FullView.isOpen()"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    if ev("() => FullView.isOpen()"): pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('and coming back finds the wall as it was', there('.atk-wall') and ev('() => Attack.shown()'))
    pg.click('.atk-card[data-row="k1"] .atk-tile'); pg.wait_for_timeout(100)
    k = large(pg); ok('its tile opens its conversation', k == 't:mcp:th-k1', k)

    # ---------- what needs you, on the wall ----------
    watch([view({**STATES, 'k4': 'stopped'}, {**EXTRA, 'k4': {'why': 'API Error: 529 Overloaded'}}, pictured=t0 + 9)], TH)
    c = card('k4'); ok('a task that stopped says why and has its button there', c['act'] and '529' in text('.atk-card[data-row="k4"] .atk-state-why'), c)
    pg.click('.atk-card[data-row="k2"] .atk-done'); pg.wait_for_timeout(200)
    ok('Done on a round asks on its card, as on its row', there('.atk-card[data-row="k2"] .atk-warn'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(120)
    pg.click('[data-key^="see-list"]'); pg.wait_for_timeout(120)
    ok('List brings the rows back', there('.atk-row[data-row="k1"]') and not there('.atk-wall'))

    # ---------- a watcher from before, and waves ----------
    ok('a watcher that keeps pictures asks for nothing', not there('.atk-run-main .atk-old'))
    pg.click('[data-key^="see-pictures"]'); watch([view(STATES, EXTRA)], TH, pictures=None)
    ok('one from before says to run its setup again', there('.atk-run-main .atk-old'))
    ev(f"""() => {{ const p = getProject('{gp}'), a = p.attacks[0], id = t => p.todos.find(x => x.text === t).id; a.waves = [{{ id: 'aX', n: 1, name: 'Beds', at: a.at, end: a.at + 1000, pushed: true }}, {{ id: 'aY', n: 2, name: 'Files', at: a.at + 2000 }}, {{ id: 'aZ', n: 3, name: 'Later', tasks: [{{ id: id('Publish the app'), title: 'Publish the app' }}] }}];
      a.tasks = a.tasks.slice(0, 4); a.tasks.forEach((x, i) => {{ x.w = i < 2 ? 'aX' : 'aY'; if (i < 2) x.merged = a.at + 900; }}); changed(p, {{ touch: false }}); }}""")
    pictures(t0 + 20, {'k3': [('w-icons001.png', t0 - 3 * M)]}, 'aY')
    two = dict(list(keys.items())[2:4])
    watch([view({'k1': 'merged', 'k2': 'merged'}, None, ks=dict(list(keys.items())[:2]), state='finished', ended=started + 1000, pushed=True, pictured=t0 + 9), view(None, None, 'aY', two, pictured=t0 + 20)], TH)
    until(pg, lambda: (card('k3') or {}).get('pic'))
    ok('in waves, the one at work is a wall and one to come a list of its tasks', sorted(c['key'] for c in cards()) == ['k3', 'k4'] and there('.s-work .atk-wall') and there('.s-later .atk-row'), [c['key'] for c in cards()])
    pg.click('.s-done .atk-ms')
    ok('one that is done opens to its cards, with its own pictures', until(pg, lambda: (card('k1') or {}).get('pic') == '1200x760'), cards())
    pg.screenshot(path=str(SHOTS / 'test153_waves.png'))

    # ---------- a narrow panel ----------
    pg.set_viewport_size({'width': 560, 'height': 900}); pg.wait_for_timeout(250)
    w = ev("() => { const v = document.querySelector('#attackView'), r = v.getBoundingClientRect(); return { over: v.scrollWidth - v.clientWidth, cols: getComputedStyle(document.querySelector('.s-work .atk-wall')).gridTemplateColumns.split(' ').length, wide: r.width }; }")
    ok('a narrow panel has two in a row, with everything inside', w['over'] <= 0 and w['cols'] == 2, w)
    pg.screenshot(path=str(SHOTS / 'test153_narrow.png'))
    b.close()

ok('no console errors', not errors, errors)
