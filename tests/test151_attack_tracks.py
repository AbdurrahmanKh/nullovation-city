"""Pass 151: an attack as tracks (his task "Show an attack as tracks, to see where its hours went": "a line for each task over
the hours, in colors, that shows when Claude worked, when it tested, when it waited for me or for its turn, and when it
merged. A merged task drops into main, and over the tracks it says how long each thing took in all. I switch between the
list and the tracks under the leader, while the attack runs and in Past attacks too."). Played with the Claude folder held
in memory and the T3 watcher's file written by hand, on hours of the pass's own; what the watcher keeps is in test152."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, close_settings, until, large

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))

FAKE = """
{ const T = new Date(2026, 11, 28, 22, 16).getTime(), t0 = Date.now(), real = Date.now.bind(Date), D = Date; window.__skew = 0;
  const at = () => T + (real() - t0) + window.__skew;
  window.Date = class extends D { constructor(...a) { if (a.length) super(...a); else super(at()); } static now() { return at(); } }; }
window.__sub = new Map(); window.__ct = 1;
const fail = n => { const e = new Error(n); e.name = n; throw e; };
const subfile = path => ({ kind: 'file', name: path.split('/').pop(),
  getFile: async () => { const f = window.__sub.get(path); if (!f) fail('NotFoundError'); return new File([f.text], path.split('/').pop(), { lastModified: f.t }); },
  createWritable: async () => { let buf = ''; return { write: async d => { buf += d; }, close: async () => { window.__sub.set(path, { text: buf, t: Date.now() + (window.__ct++) }); } }; } });
const subdir = prefix => ({ kind: 'directory', name: prefix.split('/').pop(), getDirectoryHandle: async n => subdir(prefix + '/' + n),
  getFileHandle: async (n, o) => { const path = prefix + '/' + n; if (!window.__sub.has(path) && !(o && o.create)) fail('NotFoundError'); return subfile(path); },
  removeEntry: async n => { window.__sub.delete(prefix + '/' + n); },
  entries: async function* () { for (const k of [...window.__sub.keys()]) if (k.startsWith(prefix + '/') && !k.slice(prefix.length + 1).includes('/')) yield [k.slice(prefix.length + 1), subfile(k)]; } });
window.__subput = (path, d) => window.__sub.set(path, { text: JSON.stringify(d), t: Date.now() + (window.__ct++) });
window.showDirectoryPicker = async () => ({ kind: 'directory', name: 'Claude', queryPermission: async () => 'granted', requestPermission: async () => 'granted', getDirectoryHandle: async n => subdir(n),
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }]; } });
window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|web\\+dwizard|https):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
"""
FOLDER, MIN = 'C:\\Users\\me\\garden', 60000
ROUND = {'config': {'title': 'Plan File, Round 1', 'needs_wizard': '0.4.0'}, 'questions': [{'id': 'A%d' % i, 'section': 'A', 'title': 'Question %d' % i, 'question': 'What about %d?' % i, 'options': ['Yes', 'No'], 'recommend': 'Yes'} for i in (1, 2)]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t151')) { sessionStorage.setItem('nc-t151', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page(); pg.set_default_timeout(8000)
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    up = lambda: until(pg, lambda: pg.evaluate("() => typeof Attack !== 'undefined' && !!document.querySelector('#btnAttack') && DB.projects.some(p => p.name === 'Garden planner')"))
    pg.goto(FILE); up()
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    names = ['Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app']
    keys = ['k1', 'k2', 'k3', 'k4', 'k5']; T1, T2, T3t, T4, T5 = names
    ids = ev(f"() => Object.fromEntries(getProject('{gp}').todos.map(t => [t.text, t.id]))")
    there = lambda sel: ev("s => !!document.querySelector(s)", sel)
    text = lambda sel: ev("s => { const e = document.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }", sel)
    attr = lambda sel, name: ev("([s, n]) => { const e = document.querySelector(s); return e && e.getAttribute(n); }", [sel, name])
    focus = lambda: ev("() => document.activeElement.dataset.key || document.activeElement.id")
    now = lambda: ev('() => Date.now()')
    ev(f"() => {{ getProject('{gp}').links.push({{ id: uid('l'), label: 'The repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    ON = {k: 1 for k in ('attacking', 'going', 'letting', 'using', 'tuning', 'reviewing', 'several', 'ultracode', 'committing', 'readFirst', 'answering', 'waving', 'stopping', 'chats', 'files', 'docs', 'tracks')}
    def watch(*attacks, at=None, **kw):
        ths = [{'id': 'mcp:th-' + k, 'env': 'env-1', 'title': k, 'status': 'running', 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': now(), 'created': 0, 'background': 0, 'pending': 0, 'last': {'text': '', 'more': False, 'at': 0}} for k in keys]
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': at or now(), 'running': True, 't3': '0.1.18', 'env': 'env-1', 'threads': ths,
            'attacks': list(attacks), 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'trunk', 'dirty': 0}}, **{**ON, **kw}})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(200)
    S = lambda words: ' '.join(w[0] + (str(round(float(w[1:]) * 60)) if w[1:] else '') for w in words.split())      # stretches in minutes, as the watcher writes them
    def run(rid, start, tasks, state='running', **more):
        """What the watcher says of a run. tasks: key -> (state, its track in minutes, what else it says)."""
        out = [{'key': k, 'title': names[keys.index(k)], 'branch': 'attack/x-' + k, 'kind': 'build', 'thread': 'mcp:th-' + k, 'state': s, **({'track': {'at': start, 's': S(tr)}} if tr else {}), **x} for k, (s, tr, x) in tasks.items()]
        return {'id': rid, 'project': 'Garden planner', 'folder': FOLDER, 'base': 'trunk', 'started': start, 'state': state, 'env': 'env-1', 'line': [], 'on': {}, 'merge': {}, 'finish': {}, 'reviewer': {}, 'tasks': out, **more}
    def record(rid, start, ks, waves=None):
        ev("""([pid, rid, start, folder, ks, waves]) => { const p = getProject(pid); delete p.attackPlan;
          p.attacks = [{ id: rid, at: start, folder, tasks: ks.map(([k, t]) => ({ id: p.todos.find(x => x.text === t).id, key: k, title: t, branch: 'attack/x-' + k, ra: '', ...(waves ? { w: rid } : {}) })), ...(waves ? { waves } : {}) }];
          changed(p, { touch: false }); }""", [gp, rid, start, FOLDER, [[k, names[keys.index(k)]] for k in ks], waves])
    rec = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}').attacks.slice(-1)[0]))")
    # a row as it shows: its stretches (kind, minutes from the start, minutes long, by its pixels), its end, whether it drops into the branch
    def lanes(root='.tk'):
        return ev("""(root) => { const tk = document.querySelector(root); if (!tk) return null; const out = {};
          for (const r of tk.querySelectorAll('.tk-row')) { const L = r.querySelector('.tk-lane').getBoundingClientRect(), q = s => r.querySelector(s);
            out[r.dataset.row] = { segs: [...r.querySelectorAll('.tk-s')].map(s => { const b = s.getBoundingClientRect(); return [[...s.classList].find(c => /^s-/.test(c)).slice(2), +((b.left - L.left) / L.width).toFixed(3), +(b.width / L.width).toFixed(3)]; }),
              end: q('.tk-end').textContent.trim(), down: !!q('.tk-down'), cut: !!q('.tk-cut'), name: q('.tk-name').textContent, tips: [...r.querySelectorAll('.tk-s')].map(s => s.title) }; }
          return out; }""", root)
    kinds = lambda k, root='.tk': [s[0] for s in (lanes(root) or {}).get(k, {}).get('segs', [])]
    order = lambda: list((lanes() or {}).keys())
    key = lambda: ev("() => Object.fromEntries([...document.querySelectorAll('.tk-k')].map(k => [[...k.querySelector('.tk-s').classList].find(c => /^s-/.test(c)).slice(2), k.querySelector('b').textContent]))")
    pressed = lambda: ev("() => [...document.querySelectorAll('.atk-see .atk-by-opt')].map(b => [b.textContent, b.getAttribute('aria-pressed'), b.getAttribute('aria-disabled')])")
    see = lambda which: (pg.click(f'.atk-see [data-key^="see-{which}"]'), pg.wait_for_timeout(150))

    # ---------- a watcher from before tracks ----------
    A0 = now() - 40 * MIN
    record('aX', A0, keys[:4])
    watch(run('aX', A0, {k: ('working', '', {}) for k in keys[:4]}), tracks=0)
    ev(f"() => Attack.open(getProject('{gp}'))"); pg.wait_for_timeout(200)
    ok('while the T3 setup is from before tracks, the tracks cannot be seen, and the switch says why', pressed() == [['List', 'true', 'false'], ['Tracks', 'false', 'true'], ['Pictures', 'false', 'false']] and 'T3 setup' in attr('.atk-see [aria-disabled="true"]', 'title') and there('.atk-rows'), pressed())
    pg.locator('.atk-see [aria-disabled="true"]').click(force=True); pg.wait_for_timeout(100)
    ok('pressed, it changes nothing', there('.atk-rows') and not there('.tk'))

    # ---------- while it runs ----------
    ev("([r, pid, tid]) => { const p = getProject(pid), t = p.todos.find(x => x.id === tid); giveRound(t, makeRound({ round: r, answers: null }, 'round-x.json')); changed(p, { touch: false }); }", [ROUND, gp, ids[T2]])
    LIVE = lambda **x: run('aX', A0, {
        'k1': ('working', 'w12 t8 w', {}), 'k2': ('round', 'w6 h', {'round': 'round-x.json'}),
        'k3': ('merged', 'w10 t5 l3 y6 l1 m5', {'version': '1.0.4', 'mergedAt': A0 + 30 * MIN}), 'k4': ('done', 'w20 t10 h2 w3 l', {})}, line=['k4'], **x)
    watch(LIVE())
    ok('the switch stands in the leader\'s box, the list first', ev("() => !!document.querySelector('.atk-lead .atk-see')") and pressed() == [['List', 'true', 'false'], ['Tracks', 'false', 'false'], ['Pictures', 'false', 'false']] and there('.atk-rows'), pressed())
    see('tracks')
    L = lanes()
    ok('Tracks takes the list\'s place, the switch keeping the focus', there('.tk') and not there('.atk-rows') and focus() == 'see-tracks-aX' and [x[1] for x in pressed()] == ['false', 'true', 'false'], (focus(), pressed()))
    see('pictures'); ok('the wall of pictures is on the same switch', there('.atk-wall') and not there('.tk') and [x[1] for x in pressed()] == ['false', 'false', 'true'], pressed())
    see('tracks'); ok('and back from it, the tracks', there('.tk') and not there('.atk-wall'))
    ok('a line for each task, then the branch they go into, by its own name', set(L) == {'k1', 'k2', 'k3', 'k4', 'finish'} and L['finish']['name'] == 'trunk' and L['k1']['name'] == T1, L)
    ok('what waits for you is first, then what is at work, then what is in', order() == ['k2', 'k1', 'k4', 'k3', 'finish'], order())
    ok('each stretch in its kind, one after another', kinds('k1') == ['work', 'tests', 'work'] and kinds('k3') == ['work', 'tests', 'line', 'try', 'line', 'merge'] and kinds('k4') == ['work', 'tests', 'him', 'work', 'line'], [kinds(k) for k in keys[:4]])
    w = 1 / 1.045
    near = lambda a, b, by=0.012: abs(a - b) < by
    s = L['k1']['segs']
    ok('as long as it took, over the 40 minutes of the attack, the last one up to now', near(s[0][2], 12 / 40 * w) and near(s[1][1], 12 / 40 * w) and near(s[1][2], 8 / 40 * w) and near(s[2][1] + s[2][2], w), s)
    ok('each says its hours when pointed at', '9:48 PM to 9:56 PM' in L['k1']['tips'][1] and '8 min' in L['k1']['tips'][1] and '9:56 PM' in L['k1']['tips'][2] and '20 min' in L['k1']['tips'][2], L['k1']['tips'])
    ok('a merged task drops into the branch, with its version; the others do not', L['k3']['down'] and L['k3']['end'] == '1.0.4' and not any(L[k]['down'] for k in ('k1', 'k2', 'k4')) and ev("() => document.querySelectorAll('.tk-st').length") == 1, L)
    drop = ev("() => { const a = document.querySelector('.tk-down').getBoundingClientRect(), b = document.querySelector('.tk-st').getBoundingClientRect(); return [Math.round(a.left + a.width / 2 - b.left - b.width / 2), a.bottom >= b.top && a.bottom <= b.bottom]; }")
    ok('its line ends on its mark there', abs(drop[0]) <= 1 and drop[1], drop)
    ok('over the tracks, how long each thing took in all', key() == {'work': '1 h 11 min', 'tests': '23 min', 'him': '36 min', 'line': '9 min', 'try': '6 min', 'merge': '5 min'}, key())
    ok('the hours along the top, and now', ev("() => [...document.querySelectorAll('.tk-tick span')].map(e => e.textContent)") == ['9:40', '9:50', '10 PM', '10:10'] and there('.tk-now'), ev("() => [...document.querySelectorAll('.tk-axis span span')].map(e => e.textContent)"))
    ok('a round says how many are answered, and a task its state in a word', L['k2']['end'] == '0/2' and '?' in ev("() => document.querySelector('[data-row=k2] .s-him').textContent") and L['k1']['end'] == 'Working', [L[k]['end'] for k in keys[:4]])
    fits = ev("() => { const t = document.querySelector('.tk'); return [...t.querySelectorAll('.tk-tile, .tk-v, .tk-let')].every(e => e.scrollWidth <= e.clientWidth + 1 && e.getBoundingClientRect().right <= t.getBoundingClientRect().right); }")
    ok('and no end is cut', fits)
    until(pg, lambda: not there('#atkLeadLine.typing'), 6000); pg.screenshot(path=str(SHOTS / '1510-tracks.png'))
    pg.click('[data-row="k1"] .tk-tile'); pg.wait_for_timeout(200)
    ok('its state opens its conversation, as its tile in the list does', (large(pg) or [None])[0] is not None, True)
    pg.click('[data-row="k2"] .tk-tile'); pg.wait_for_timeout(300)
    ok('and a round\'s hat the round, in the wizard', len(ev('() => window.__opened')) == 1, ev('() => window.__opened'))
    pg.click('[data-row="k4"] .tk-name'); pg.wait_for_timeout(250)
    ok('a name opens its task over the panel', ev("() => FullView.isOpen()") and not ev("() => Attack.shown()"), ev("() => FullView.isOpen()"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('back from it, the tracks are there, the focus on the name', there('.tk') and focus() == 'r-' + ids[T4], focus())
    ev("() => { window.__skew = 10 * 60000; }"); watch(LIVE()); s2 = lanes()['k1']['segs']
    ok('ten minutes on, the same stretches are shorter and the last one longer', s2[0][2] < s[0][2] and near(s2[2][2], 30 / 50 * w), (s, s2))
    # the rows stay while the pointer is on them
    pg.hover('.tk .tk-key'); watch(run('aX', A0, {'k1': ('waiting', 'w12 t8 w20 h', {'why': 'Which grid?'}), 'k2': ('working', 'w6 h40 w', {}), 'k3': ('merged', 'w10 t5 l3 y6 l1 m5', {'version': '1.0.4', 'mergedAt': A0 + 30 * MIN}), 'k4': ('done', 'w20 t10 h2 w3 l', {})}))
    held = order(); pg.mouse.move(1300, 500); pg.wait_for_timeout(150)
    ok('no line moves under the pointer; once it leaves, what waits for you is first', held == ['k2', 'k1', 'k4', 'k3', 'finish'] and order()[0] == 'k1' and lanes()['k1']['end'] == 'Needs you', (held, order()))
    # what the list has and these do not: a review, the usage, a gap, one let go of, and a try, which an attack from before 1.2.17 has
    watch(run('aX', A0, {'k1': ('reviewing', 'w12 r8 w4 r', {}), 'k2': ('done', 'w20 y4 l', {}), 'k3': ('merged', 'w10 t5 l3 y6 l1 m5', {'version': '1.0.4', 'mergedAt': A0 + 30 * MIN}), 'k4': ('stopped', 'w10 -15 w5 u', {'back': now() + 90 * MIN})}))
    ok('a review, a try from before, and one out of usage each have their own look', kinds('k1') == ['work', 'review', 'work', 'review'] and kinds('k2') == ['work', 'try', 'line'] and kinds('k4') == ['work', 'off', 'work', 'usage'], [kinds(k) for k in keys[:4]])
    ok('and time nothing ran is counted nowhere', 'off' not in key() and lanes()['k4']['tips'][1], (key(), lanes()['k4']['tips']))
    pg.screenshot(path=str(SHOTS / '1511-tracks-more.png'))

    # ---------- the last step, and over ----------
    done = {'k1': ('merged', 'w12 t8 w10 m6', {'version': '1.0.6', 'mergedAt': A0 + 36 * MIN}), 'k2': ('let', 'w6 h12', {'letAt': A0 + 18 * MIN}),
            'k3': ('merged', 'w10 t5 l3 y6 l1 m5', {'version': '1.0.4', 'mergedAt': A0 + 30 * MIN}), 'k4': ('merged', 'w20 t10 h2 w3 l1 m8', {'version': '1.0.7', 'mergedAt': A0 + 44 * MIN})}
    watch(run('aX', A0, done, state='finishing', merge={'thread': 'mcp:th-k5', 'state': 'idle'}, finish={'state': 'stuck', 'why': 'A test fails.', 'at': A0 + 44 * MIN, 'track': {'at': A0 + 44 * MIN, 's': S('f3 h')}}))
    ok('the last step stands on the branch\'s own line, and says when it needs you', kinds('finish') == ['full', 'him'] and lanes()['finish']['end'] == 'Needs you' and lanes()['k2']['cut'], lanes()['finish'])
    END = A0 + 55 * MIN; ev("() => { window.__skew = 20 * 60000; }")
    OVER = run('aX', A0, done, state='finished', ended=END, pushed=True, finish={'state': 'pushed', 'at': A0 + 44 * MIN, 'track': {'at': A0 + 44 * MIN, 's': S('f3 h2 f6')}})
    watch(OVER); r = rec()
    ok('once it is over its record keeps every track, the last step\'s and the branch\'s name', [x.get('track', {}).get('s') for x in r['tasks']] == [S(done[k][1]) for k in keys[:4]] and r['track']['s'] == S('f3 h2 f6') and r['base'] == 'trunk', r)
    ok('its tile still shows it as tracks, the switch in the leader\'s box, with no pictures once it is over', [x[0] for x in pressed()] == ['List', 'Tracks'] and there('.tk.over') and there('.atk-lead .atk-see') and not there('.tk-now') and order() == ['k4', 'k1', 'k3', 'k2', 'finish'] and there('.tk-rocket'), order())
    ok('how many are merged, each at its place on the line, the last first', lanes()['finish']['end'].startswith('3 ') and [lanes()[k]['end'] for k in ('k4', 'k1', 'k3')] == ['1.0.7', '1.0.6', '1.0.4'], lanes())

    # ---------- Past attacks, with the watcher gone, after a reload ----------
    ev("() => Attack.close()"); ev("() => persistNow()"); pg.wait_for_timeout(300); pg.reload(); up(); pg.wait_for_timeout(200)
    ev("() => { window.__skew = 3 * 86400000; }"); ev("() => { Attack.open(); Attack._test.show('new'); }"); pg.wait_for_timeout(200)
    pg.click('[data-key="tx-aX"]'); pg.wait_for_timeout(200)                 # its tab stays until it is put away (1.3.1)
    pg.click('[data-key="past:aX"]'); pg.wait_for_timeout(200)
    ok('a past attack opens as tracks too, the choice kept on this computer', there('.atk-past-item .tk.over') and [x[1] for x in pressed()] == ['false', 'true'] and kinds('k4') == ['work', 'tests', 'him', 'work', 'line', 'merge'] and lanes()['finish']['name'] == 'trunk', (pressed(), kinds('k4')))
    pg.locator('.atk-past-item').screenshot(path=str(SHOTS / '1512-tracks-past.png'))
    see('list'); ok('List brings its rows back', there('.atk-past-item .atk-rows') and not there('.tk') and focus() == 'see-list-aX', focus())
    see('tracks')
    ev(f"() => {{ const p = getProject('{gp}'), a = p.attacks[0]; p.attacks.unshift({{ id: 'aOld', at: a.at - 86400000, end: a.end - 86400000, folder: a.folder, pushed: true, tasks: [{{ ...a.tasks[0], track: undefined }}] }}); changed(p, {{ touch: false }}); Attack._test.show('aOld'); Attack._test.show('new'); }}"); pg.wait_for_timeout(150)
    if there('.tk'): pg.click('[data-key="past:aX"]')
    pg.click('[data-key="past:aOld"]'); pg.wait_for_timeout(150)
    ok('one from before tracks has its rows, and nothing to switch', there('.atk-past-item .atk-rows') and not there('.atk-see') and not there('.tk'), pressed())

    # ---------- in waves, and an attack of days ----------
    W0 = now() - 60 * MIN
    record('w1', W0, ['k1', 'k2'], [{'id': 'w1', 'n': 1, 'name': 'Beds', 'at': W0}, {'id': 'w2', 'n': 2, 'name': 'Icons', 'tasks': [{'id': ids[T3t], 'title': T3t, 'key': 'k3', 'branch': 'attack/x-k3', 'ra': ''}]}])
    ev("() => { getProject('%s').attacks[0].auto = true; }" % gp)
    ev("() => Attack.close()"); open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    w1 = lambda **x: run('w1', W0, {'k1': ('merged', 'w12 m6', {'version': '1.1.0', 'mergedAt': W0 + 18 * MIN}), 'k2': ('merged', 'w20 y4 m6', {'version': '1.1.1', 'mergedAt': W0 + 30 * MIN})}, state='finished', ended=W0 + 36 * MIN, pushed=True, finish={'state': 'pushed', 'track': {'at': W0 + 30 * MIN, 's': S('f6')}}, **x)
    w2 = run('w2', W0 + 37 * MIN, {'k3': ('working', 'w', {})})
    watch(w1(), w2); ev(f"() => Attack.open(getProject('{gp}'))"); pg.wait_for_timeout(250)
    ok('in waves, the one at work has its own tracks, over its own hours', len(ev("() => [...document.querySelectorAll('.tk')].map(e => e.className)")) == 1 and list(lanes('.s-work .tk')) == ['k3', 'finish'] and near(lanes('.s-work .tk')['k3']['segs'][0][1], 0), lanes('.s-work .tk'))
    pg.click('.atk-rwave.s-done .atk-ms'); pg.wait_for_timeout(150)
    ok('and one that is done, opened, has the hours it took', there('.s-done .tk.over') and list(lanes('.s-done .tk')) == ['k2', 'k1', 'finish'], lanes('.s-done .tk'))
    ev("() => { window.__skew += 3 * 86400000; }"); watch(w1(), run('w2', W0 + 37 * MIN, {'k3': ('waiting', 'w30 h', {'why': 'Which icons?'})})); pg.wait_for_timeout(100)
    ticks = ev("() => [...document.querySelectorAll('.s-work .tk-tick span')].map(e => e.textContent)")
    ok(f'over days the top says the days, never more than seven ({ticks})', 2 <= len(ticks) <= 7 and all(' Jan' in t or ' Dec' in t or 'M' in t for t in ticks) and any('Jan' in t or 'Dec' in t for t in ticks), ticks)
    ev(f"() => Attack.open(getProject('{gp}'))"); pg.set_viewport_size({'width': 700, 'height': 900}); pg.wait_for_timeout(250)
    ok('in a narrow window it fits, with nothing past its edge', ev("() => { const v = document.querySelector('#attackView'); return v.scrollWidth <= v.clientWidth && document.querySelector('.tk .tk-lane').getBoundingClientRect().width > 150; }"))
    pg.screenshot(path=str(SHOTS / '1513-tracks-narrow.png'))
    bad = ev("""() => [{ at: 1, s: 'w10 zz' }, { at: 'x', s: 'w10' }, { s: 'w1' }, { at: 5, s: '' }, 7].map(track => Object.keys(readTrack({ track })).length)""")
    ok('a track that is none is dropped, and a long one is cut at a stretch', bad == [0] * 5 and ev("() => { const s = Array(2000).fill('w60').join(' '), k = readTrack({ track: { at: 1, s } }).track.s; return k.length <= 6000 && /w60$/.test(k); }"), bad)
    print('no console errors' if not errors else 'CONSOLE ERRORS: ' + repr(errors[:5]))
    b.close()
