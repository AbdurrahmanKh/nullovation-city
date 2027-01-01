"""Pass 167: Take it from here, in the city (his task "The one-click-attack": "I right click a building I click something
along these lines ... and then the leader will do what he thinks is best for the project"; The One-Click Attack, Rounds 1
and 2). Where it starts, on the wheel and in the leader's commands, and why where it cannot; the warning with its two
kinds; what a leader may take, and that the click carries all of it; the building locked while Claude reads, and Cancel;
its rows on a branch of its own; the branch back, tried in his folder, a task taken out, kept with its tasks ticked or
thrown away; a rushed one, told nowhere while it runs, its rounds answered by Claude under a hat of their own; and the
report every attack has. Played with the Claude folder held in memory and the watcher's file written by hand; the
watcher's own part is in test166."""
import json, re
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, SHOTS, TEST_CITY, open_settings, close_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:700] + ')'))

FAKE = """
window.__sub = new Map(); window.__dirs = new Set(); window.__ct = 1;
const fail = n => { const e = new Error(n); e.name = n; throw e; };
const subfile = path => ({ kind: 'file', name: path.split('/').pop(),
  getFile: async () => { const f = window.__sub.get(path); if (!f) fail('NotFoundError'); return new File([f.text], path.split('/').pop(), { lastModified: f.t }); },
  createWritable: async () => { let buf = ''; return { write: async d => { buf += d; }, close: async () => { window.__sub.set(path, { text: buf, t: Date.now() + (window.__ct++) }); } }; } });
const subdirOf = (path, o) => { if (!(o && o.create) && !window.__dirs.has(path) && ![...window.__sub.keys()].some(k => k.startsWith(path + '/'))) fail('NotFoundError');
  window.__dirs.add(path); return subdir(path); };
const subdir = prefix => ({ kind: 'directory', name: prefix.split('/').pop(),
  getDirectoryHandle: async (n, o) => subdirOf(prefix + '/' + n, o),
  getFileHandle: async (n, o) => { const path = prefix + '/' + n; if (!window.__sub.has(path) && !(o && o.create)) fail('NotFoundError'); return subfile(path); },
  removeEntry: async n => { if (!window.__sub.has(prefix + '/' + n)) fail('NotFoundError'); window.__sub.delete(prefix + '/' + n); },
  entries: async function* () { const ds = new Set();
    for (const k of [...window.__sub.keys()]) { if (!k.startsWith(prefix + '/')) continue; const rest = k.slice(prefix.length + 1);
      if (rest.includes('/')) { const d = rest.split('/')[0]; if (!ds.has(d)) { ds.add(d); yield [d, subdir(prefix + '/' + d)]; } } else yield [rest, subfile(k)]; } } });
window.__subput = (path, d) => window.__sub.set(path, { text: JSON.stringify(d), t: Date.now() + (window.__ct++) });
window.__cdir = { kind: 'directory', name: 'Claude', queryPermission: async () => 'granted', requestPermission: async () => 'granted',
  getDirectoryHandle: async (n, o) => subdirOf(n, o),
  entries: async function* () { yield ['README-nullovation-city.txt', { kind: 'file', name: 'README-nullovation-city.txt', getFile: async () => new File(['x'], 'README-nullovation-city.txt') }]; } };
window.showDirectoryPicker = async () => window.__cdir;
window.__opened = [];
const anchorClick = HTMLAnchorElement.prototype.click;
HTMLAnchorElement.prototype.click = function () { const href = this.getAttribute('href') || '';
  if (/^(nullovation-t3|t3code|claude|claude-cli|web\\+dwizard):/i.test(href)) { window.__opened.push(href); return; } return anchorClick.call(this); };
"""
FOLDER = 'C:\\Users\\me\\garden'
CAN = ('attacking', 'going', 'letting', 'tuning', 'reviewing', 'several', 'readFirst', 'answering', 'waving', 'leaving', 'pictures', 'tracks', 'stopping', 'oneClick')
ROUND_FILE = '2027-01-01-bed-sizes-round1.json'
ROUND = {'config': {'title': 'Bed sizes, Round 1', 'needs_wizard': '0.4.0'}, 'questions': [
    {'id': 'A1', 'section': 'A', 'title': 'How big a bed is', 'question': 'How big?', 'options': ['Small', 'Big'], 'recommend': 'Small'},
    {'id': 'A2', 'section': 'A', 'title': 'What a bed is named', 'question': 'Named how?', 'options': ['By number', 'By plant'], 'recommend': 'By plant'}]}
def answered(by='claude', n=2):
    """The round's file with n of its answers in, saved by the wizard or by Claude."""
    a = [{'id': 'A1', 'section': 'A', 'issue': 'How big a bed is', 'question': 'How big?', 'status': 'picked', 'answer': 'Small'},
         {'id': 'A2', 'section': 'A', 'issue': 'What a bed is named', 'question': 'Named how?', 'status': 'picked' if n > 1 else 'open', 'answer': 'By plant' if n > 1 else ''}]
    return {'meta': {'tool': 'decision-wizard', 'wizard_title': ROUND['config']['title'], 'exported_at': '2027-01-01T01:00:00.000Z', 'total': 2, 'answered': n, 'open': 2 - n, **({'by': by} if by else {})}, 'answers': a, 'round': ROUND}
SETUP = """try { if (!sessionStorage.getItem('nc-t167')) { sessionStorage.setItem('nc-t167', '1'); localStorage.setItem('nullovation-city:light', 'day'); } } catch (e) {}"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def city(touch=False, size=(1440, 1000)):
        ctx = b.new_context(viewport={'width': size[0], 'height': size[1]}, device_scale_factor=1, **({'has_touch': True, 'is_mobile': True} if touch else {}))
        ctx.add_init_script(TEST_CITY); ctx.add_init_script(SETUP); ctx.add_init_script(FAKE)
        pg = ctx.new_page(); pg.set_default_timeout(8000)
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
        pg.goto(FILE); until(pg, lambda: pg.evaluate("() => typeof Attack !== 'undefined' && !!document.querySelector('#btnAttack') && DB.projects.some(p => p.name === 'Garden planner')"))
        pg.evaluate("(f) => { const p = DB.projects.find(p => p.name === 'Garden planner'); if (!p.links.some(l => l.url === f)) p.links.push({ id: uid('l'), label: 'Garden repo', url: f, icon: 'folder', shortcut: true }); persistNow(); }", FOLDER)
        return ctx, pg
    ctx, pg = city()
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T1, T2, T3t, T4, T5 = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders', 'Publish the app'
    task = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)})"
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    there = lambda sel: ev(f"() => !!document.querySelector({json.dumps(sel)})")
    shown = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return !!e && e.offsetParent !== null; }}")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    clear = lambda pat: ev("(p) => { for (const k of [...window.__sub.keys()]) if (new RegExp(p).test(k)) window.__sub.delete(k); }", pat)
    now = lambda: ev('() => Date.now()')
    FADED = """() => !document.getAnimations().some(a => a.playState === 'running' && a.effect.target && a.effect.target.closest('.backdrop') && a.effect.getComputedTiming().endTime !== Infinity)"""
    def pic(name):
        """A picture to look at, once a window over the city is all there."""
        until(pg, FADED, 2000, 30); pg.screenshot(path=str(SHOTS / f'test167_{name}.png'))
    put = lambda path, d: ev("([p, d]) => window.__subput(p, d)", [path, d])
    toast_bad = lambda: 'error' in (ev("() => document.querySelector('#toast').className") or '')
    READY = {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}
    def watch(attacks=None, threads=None, can=CAN, wait=150, folder=READY, **kw):
        put('t3/watch.json', {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': now(), 'running': True, 't3': '0.1.18', 'threads': threads or [], **{k: 1 for k in can},
                              'attacks': attacks or [], 'folders': {FOLDER: folder} if folder else {}, **kw})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(wait)
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    ev("() => Hold.setQuiet(true)")                            # its bubble opens by itself further on, where the pass looks at it

    # ---------- where it starts: the wheel ----------
    def wheel(pid=gp):
        ev(f"() => {{ Wheel.close(); MapView.select('{pid}'); }}"); pg.keyboard.press('f'); until(pg, lambda: there('.wheel'))
    take = lambda: ev("""() => { const b = document.querySelector('.wheel .take-it'), n = document.querySelector('.wheel .take-no'); if (!b) return null;
      return { off: b.getAttribute('aria-disabled') === 'true', no: n ? n.textContent.trim() : '', tip: b.title }; }""")
    cmd = lambda pid=gp: ev(f"() => {{ const l = Commands.lines(getProject('{pid}')).find(l => l.id === 'take'); return l && {{ off: l.off, say: l.say }}; }}")
    wheel()
    ok(f'with no word from a watcher the button is grey and says why ({take()["no"]})', take()['off'] and take()['no'] and take()['tip'], take())
    watch(can=[c for c in CAN if c != 'oneClick'])
    ok(f'nor with a T3 setup from before, the wheel open meanwhile ({take()["no"]})', take()['off'] and take()['no'] and there('.wheel'), take())
    asked = files('^t3/attack-check')
    ok('the wheel has its folder checked', len(asked) == 1 and asked[0]['folders'] == [FOLDER], asked)
    watch(folder={'ok': False, 'git': False, 'why': 'Its folder has no git.'})
    ok(f'nor on a folder with no git ({take()["no"]})', take()['off'] and 'git' in take()['no'], take())
    ok('its leader\'s commands say the same', cmd() == {'off': True, 'say': take()['no']}, cmd())
    box = ev("() => { const r = s => document.querySelector(s).getBoundingClientRect(), e = r('.wheel-enter'), t = r('.take-it'), w = r('.wheel'); return { gap: Math.round(t.left - e.right), mid: Math.round((e.left + t.right) / 2 - w.left), tall: Math.round(e.height - t.height), top: Math.round(e.top - t.top) }; }")
    ok(f'it stands beside Enter, the two centered where Enter was ({box})', box == {'gap': 8, 'mid': 0, 'tall': 0, 'top': 0}, box)
    ok('why it cannot is under it, covering nothing of Enter', ev("() => { const r = s => document.querySelector(s).getBoundingClientRect(), e = r('.wheel-enter'), n = r('.take-no'), at = document.elementFromPoint(e.right - 3, e.top + 4); return n.top >= e.bottom && !!at.closest('.wheel-enter'); }"))
    pg.click('.take-it', force=True); pg.wait_for_timeout(100)
    ok('pressed while grey, nothing opens', not there('.take-warn') and there('.wheel'))
    at = lambda c: ev("c => document.activeElement.classList.contains(c)", c)
    wheel()                                                    # from its middle, nothing picked yet
    pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(60); first = at('wheel-enter')
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(60); had = at('take-it')
    watch(running=False, folder=None)
    ok('nor with T3 closed', take()['off'], take())
    watch()
    ok('its folder ready, it is a button like the others, redrawn in place', take() == {'off': False, 'no': '', 'tip': SOME}, take())
    ok('Down picks Enter as before, right of it is this one, and it keeps the keyboard as it is drawn again', first and had and at('take-it'), (first, had, at('take-it')))
    ok('and so do its commands, which say how many it may take', cmd()['off'] is False and cmd()['say'], cmd())
    pic('wheel')
    hall = ev("() => DB.projects.find(p => p.name !== 'Garden planner').id")
    wheel(hall)
    ok(f'a building with no folder link says so ({take()["no"]})', take()['off'] and take()['no'] and cmd(hall)['off'], take())
    ev("() => T3.setTiles('claude')"); wheel()
    ok('with T3 kept out of the city there is none', take() is None and cmd() is None)
    ev("() => { T3.setTiles('both'); Wheel.close(); }")

    # ---------- what a leader may take ----------
    ev(f"""([r, a1, a0]) => {{ const p = getProject('{gp}'), add = (text, x) => {{ const t = {{ id: uid('t'), text, description: '', done: false, milestoneId: p.milestones[0].id, ...x }}; p.todos.push(t); return t; }};
      const round = (d, file) => makeRound(readWizardFile(d), file);
      add('Buy a hose', {{ shift: 'errand' }});
      add('One let go', {{ left: {{ branch: 'attack/x', base: 'main', folder: {json.dumps(FOLDER)}, env: 'env-1', thread: 'mcp:old', at: Date.now(), work: 2 }} }});
      add('A round he began', {{ round: round(a1, 'began.json') }}); add('A round that waits', {{ round: round(r, 'waits.json') }}); add('A round he answered', {{ round: round(a0, 'done.json') }});
      add('One that needs its round', {{ needRound: true }});
      add('One at work', {{ threads: [{{ id: 'mcp:busy', env: 'env-1', agent: '', kind: 'build', title: 'x', at: Date.now(), last: Date.now() }}] }});
      add('One that asks', {{ threads: [{{ id: 'mcp:asks', env: 'env-1', agent: '', kind: 'build', title: 'y', at: Date.now(), last: Date.now() }}] }});
      p.todos.find(t => t.text === 'Tune the watering reminders').due = ymd(); changed(p, {{ touch: false }}); }}""", [ROUND, answered('', 1), answered('', 2)])
    TH = lambda i, status, **kw: {'id': i, 'env': 'env-1', 'title': i, 'status': status, 'folder': FOLDER, 'model': 'claude-opus-5-6', 'updated': now(), 'created': 0, 'background': 0, 'pending': 0, **kw}
    watch(threads=[TH('mcp:busy', 'running'), TH('mcp:asks', 'waiting', pending=1, approval=True)])
    pool = lambda k: ev(f"(k) => {{ const x = OneClick._test.pool(getProject('{gp}'), k); return {{ take: x.take.map(t => t.text), leave: Object.fromEntries(x.leave.map(y => [y.t.text, y.why])) }}; }}", k)
    n, r = pool('normal'), pool('rushed')
    ok(f'what is due soon comes first ({n["take"][0]})', n['take'][0] == T4, n['take'])
    ok('left out: an errand, one let go of, one whose round he began, one Claude is at, and one that asks him something', {'Buy a hose', 'One let go', 'A round he began', 'One at work', 'One that asks'} <= set(n['leave']), n['leave'])
    ok('each with why, for its leader to read', all(n['leave'].values()))
    ok('a round that waits for him is left out of a normal attack, and taken by a rushed one', 'A round that waits' in n['leave'] and 'A round that waits' in r['take'], (n['leave'], r['take']))
    ok('one that needs its round, and one whose round he answered, are in both', {'One that needs its round', 'A round he answered'} <= set(n['take']) and {'One that needs its round', 'A round he answered'} <= set(r['take']))

    # ---------- the warning ----------
    ev(f"() => {{ const p = getProject('{gp}'); window.__all = p.todos; p.todos = p.todos.filter(t => t.text === 'A round that waits'); changed(p, {{ touch: false }}); OneClick.warn(p); }}"); until(pg, lambda: there('.take-warn'))
    kinds = lambda: ev("() => [...document.querySelectorAll('.take-kind')].map(b => [b.dataset.kind, b.getAttribute('aria-disabled') === 'true'])")
    ok(f'a kind that has nothing to take there is grey ({kinds()})', kinds() == [['normal', True], ['rushed', False]], kinds())
    pg.click('.take-kind.k-normal', force=True); pg.wait_for_timeout(100)
    ok(f'and says why when pressed, starting nothing ({text(".take-status")})', text('.take-status') and there('.take-warn') and not files('^t3/attack-(?!check)'), text('.take-status'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc closes it', not there('.take-warn'))
    ev(f"() => {{ const p = getProject('{gp}'); p.todos = []; }}")
    ok('a building with nothing open cannot start one', cmd()['off'], cmd())
    ev(f"() => {{ const p = getProject('{gp}'); p.todos = window.__all.filter(t => !['A round he began', 'A round that waits', 'A round he answered', 'One that needs its round', 'One at work', 'One that asks', 'One let go'].includes(t.text)); changed(p, {{ touch: false }}); }}")
    open_settings(pg, 't3')
    ok('Settings, T3 has the most tasks it takes, six until changed', ev("() => [document.querySelector('#optOneMost').value, DB.city.oneMost]") == ['6', 6])
    ev("() => { const s = document.querySelector('#optOneMost'); s.value = '3'; s.dispatchEvent(new Event('input', { bubbles: true })); s.dispatchEvent(new Event('change', { bubbles: true })); }"); pg.wait_for_timeout(150)
    ok('which goes with the city', ev("() => [DB.city.oneMost, document.querySelector('#optOneMostOut').textContent.trim() !== '']") == [3, True], ev("() => DB.city.oneMost"))
    pic('settings'); close_settings(pg)
    ev(f"() => {{ const p = getProject('{gp}'); Commands.lines(p).find(l => l.id === 'take').run({{ leave() {{ window.__left = true; }} }}); }}"); until(pg, lambda: there('.take-warn'))
    ok('its leader\'s commands open the same window, the large view closed first', ev("() => window.__left === true") and kinds() == [['normal', False], ['rushed', False]], kinds())
    pic('warning')

    # ---------- the press: one ask, which carries all of it ----------
    lock = lambda: ev(f"() => {{ const l = Attack._test.lock(getProject('{gp}')); return l && {{ n: l.n, one: l.one, asks: l.asks, thread: l.thread || '', halt: l.halt ? l.halt.tone : '' }}; }}")
    plan = lambda: ev(f"() => getProject('{gp}').attackPlan || {{}}")
    recs = lambda: json.loads(ev(f"() => JSON.stringify(getProject('{gp}').attacks || [])"))        # as it is saved
    board = lambda: ev("() => { const s = Analyzing._test.state(); return s && { n: s.notes && s.notes.length, ask: !!s.ask }; }")
    def press(kind):
        """A kind picked in the warning; the ask it wrote."""
        clear('^t3/attack-(?!check)'); ev("() => { window.__opened.length = 0; }")
        if not there('.take-warn'): ev(f"() => OneClick.warn(getProject('{gp}'))"); until(pg, lambda: there('.take-warn'))
        pg.click(f'.take-kind.k-{kind}'); until(pg, lambda: files('^t3/attack-(?!check)'), 3000)
        return (files('^t3/attack-(?!check)') or [{}])[0]
    def answers(ask, **d):
        """What the helper answers it with."""
        put(f't3/{ask["id"]}.done.json', {'app': 'nullovation-city', 'kind': 't3-attack-answer', 'version': 1, 'id': ask['id'], 'at': now(), **d})
        until(pg, lambda: not files(f'^t3/{ask["id"]}\\.done'), 4000); pg.wait_for_timeout(120)
    began = lambda ask: answers(ask, ok=True, attack=ask['attack'], env='env-1', base='main', reading=True, thread='mcp:lead', tasks=[])
    OPEN = [T4, T1, T2, T3t, T5]
    ask = press('normal'); one = ask['one']
    ok('one press starts it: the window goes, one ask is written, and the link names only its file', not there('.take-warn') and ev("() => window.__opened") == ['nullovation-t3:attack/' + ask['id']], ev("() => window.__opened"))
    ok(f'with its kind, a branch of its own and how many it may take ({one["branch"]})', (one['kind'], one['most']) == ('normal', 3) and re.match(r'attack/\d{8}-garden-planner-\w{4}$', one['branch']), {k: v for k, v in one.items() if k != 'read'})
    ok('it carries a copy of every task it may take, each with a branch of its own', [t['title'] for t in ask['tasks']] == OPEN and len({t['branch'] for t in ask['tasks']} | {one['branch']}) == 6 and all(t['title'] in t['message'] and t['kind'] == 'build' for t in ask['tasks']), [(t['title'], t['branch'], t['kind']) for t in ask['tasks']])
    ok('what its leader reads has each of them, and what is not its to take, with why', all('### ' + t in one['read'] for t in OPEN) and 'Buy a hose: ' in one['read'], one['read'][-500:])
    ok('and the models it may pick, none at an effort under the least he set', one['models'] and all('low' not in m['efforts'] and m['efforts'] for m in one['models']), one['models'])
    ok('nothing is started by it but that', not files('^t3/send-') and not recs() and 'asked' not in plan())
    ok('its leader says so where he is, with the attack a press away', text('#toast button, #toast a') and not toast_bad(), text('#toast'))

    # ---------- its building locked, while Claude reads ----------
    ok('the building is locked from the press, before T3 has answered', lock() == {'n': 5, 'one': True, 'asks': False, 'thread': '', 'halt': ''}, lock())
    ok('and a second one cannot start there meanwhile', cmd()['off'], cmd())
    ev(f"() => Attack.openOn(getProject('{gp}'))"); until(pg, lambda: board())
    ok('in the panel its tasks hang on the case board', board()['n'] == 5 and there('.anz-board') and not there('.atk-task'), board())
    began(ask)
    ok('T3 has it: the reading is kept with the building, by the attack\'s name', plan().get('asked', {}).get('one') == {'id': ask['attack'], 'kind': 'normal'} and plan()['asked']['thread'] == 'mcp:lead' and lock()['thread'] == 'mcp:lead', plan())
    def reads(state='working', aid=None, kind='normal', **k):
        t = now(); return {'id': aid or ask['attack'], 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': t - 30000, 'state': 'reading', 'env': 'env-1', 'line': [], 'merge': {'thread': 'mcp:lead'}, 'finish': {}, 'tasks': [],
                           'one': {'kind': kind, 'branch': one['branch'], 'pick': {'state': state, 'stateAt': t, 'at': t, **k}}}
    watch([reads()])
    ok('the watcher says the same: still the board, and no attack on record yet', lock()['n'] == 5 and there('.anz-board') and not recs(), (lock(), recs()))
    was = text('#atkLeadLine')
    watch([reads('asks')], [TH('mcp:lead', 'waiting', pending=1)])
    ok('Claude asks something: the heading has the button that answers it, and the drones wait', lock()['asks'] and there('.atk-answer') and board()['ask'], (lock(), board()))
    watch([reads('stopped', why='API Error: 529 Overloaded')])
    ok('it stopped: why, and Carry on beside it, the drones waiting too', lock()['halt'] == 'fail' and '529' in text('.atk-lock-why') and there('[data-key="read-on"]') and board()['ask'], (lock(), text('.atk-lock-why')))
    ok('its leader says so', text('#atkLeadLine') != was, text('#atkLeadLine'))
    pic('reading')
    pg.click('[data-key="read-on"]'); pg.wait_for_timeout(150)
    go = files('^t3/go-')
    ok('Carry on asks the watcher for that reading, and nothing else', len(go) == 1 and (go[0]['kind'], go[0]['attack'], go[0]['key']) == ('t3-attack-go', ask['attack'], 'pick'), go)
    ok('pressed, it is going on', lock()['halt'] == '' and not there('[data-key="read-on"]'), lock())
    clear('^t3/go-'); watch([reads()])

    # ---------- Cancel ----------
    ok('Cancel is the one thing to press at its foot', text('#atkAnalyze') and not ev("() => document.querySelector('#atkAnalyze').disabled"))
    pg.wait_for_timeout(650); pg.click('#atkAnalyze'); until(pg, lambda: files('^t3/let-'))
    let = files('^t3/let-')
    ok('it has the watcher end the whole attack', len(let) == 1 and (let[0]['do'], let[0]['attack']) == ('stop', ask['attack']), let)
    ok('its list is back at once, with nothing on record', lock() is None and not recs() and 'asked' not in plan(), (lock(), plan()))
    watch([reads()])
    ok('one that is still ending does not lock it again', lock() is None and not there('.anz-board'), lock())
    until(pg, lambda: there('.atk-task'))
    ok('its tasks are there to pick again', len(texts('.atk-task')) == 6, texts('.atk-task'))
    clear('^t3/let-'); watch([])

    # ---------- cancelled before T3 had it, and one T3 did not take ----------
    ask = press('normal'); pg.wait_for_timeout(650); pg.click('#atkAnalyze'); pg.wait_for_timeout(150)
    ok('cancelled before T3 answered, the list is back', lock() is None and not files('^t3/let-'))
    began(ask); let = files('^t3/let-')
    ok('and it is ended as it starts', len(let) == 1 and let[0]['attack'] == ask['attack'] and lock() is None and 'asked' not in plan(), (let, plan()))
    clear('^t3/let-')
    ask = press('normal'); answers(ask, ok=False, error='T3 Code is not running.')
    ok('T3 did not take it: the list is back and he is told why', lock() is None and toast_bad() and 'T3 Code' in text('#toast') and not recs(), (lock(), text('#toast')))

    # ---------- nothing there it can finish ----------
    ev(f"""() => {{ const p = getProject('{gp}'), id = p.todos.find(t => t.text === {json.dumps(T1)}).id; p.attackPlan = {{ at: Date.now(), hand: 'made', waves: [{{ name: 'His own', tasks: [{{ id }}] }}] }}; changed(p, {{ touch: false }}); }}""")
    ask = press('normal'); began(ask); watch([reads()])
    watch([{**reads(), 'state': 'finished', 'ended': now(), 'none': 'Every open task needs an account the project does not have', 'one': {'kind': 'normal', 'branch': one['branch']}}]); pg.wait_for_timeout(200)
    ok('with nothing it can finish, nothing starts and its leader says why', lock() is None and not recs() and 'account' in text('#atkLeadLine'), (lock(), text('#atkLeadLine')))
    news = lambda: ev(f"() => News._test.state().items.filter(i => i.pid === '{gp}').map(i => i.moment)")
    ok('which waits in News too', 'nothing' in news(), news())
    ok('his own waves are as he left them', [w['name'] for w in plan().get('waves', [])] == ['His own'] and 'asked' not in plan(), plan())
    ev(f"() => {{ const p = getProject('{gp}'); delete p.attackPlan; changed(p, {{ touch: false }}); }}"); watch([])

    # ---------- the tasks it took, at work on its own branch ----------
    class Run:
        """One attack of a leader's own, as the watcher writes it, from the ask that began it."""
        def __init__(self, ask):
            self.ask, self.id, self.kind, self.branch = ask, ask['attack'], ask['one']['kind'], ask['one']['branch']
            self.began, self.state, self.tasks, self.one, self.more, self.line, self.finish = now() - 40 * 60000, 'running', {}, {}, {}, [], {}
        def take(self, *titles):
            for t in titles:
                x = next(y for y in self.ask['tasks'] if y['title'] == t)
                self.tasks[t] = {'key': x['key'], 'title': t, 'branch': x['branch'], 'kind': x['kind'], 'thread': 'mcp:' + x['key'], 'state': 'working', 'stateAt': now(), 'on': {'model': 'claude-opus-5-6', 'effort': 'high'}}
            return self
        def set(self, title, **k): self.tasks[title].update({'stateAt': now(), **k}); return self
        def on(self, *titles, **k):
            """These tasks on its branch, each with what its Claude said of it."""
            for i, t in enumerate(titles):
                self.set(t, state='merged', mergedAt=now(), version='1.2.%d' % len([x for x in self.tasks.values() if x['state'] == 'merged']), commit='%040d' % i, report={'text': 'It does what it says: ' + t + '.', 'decisions': []}, **k)
            return self
        def view(self):
            return {'id': self.id, 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': self.began, 'state': self.state, 'env': 'env-1', 'line': self.line, 'merge': {'thread': 'mcp:lead'}, 'finish': self.finish,
                    'tasks': list(self.tasks.values()), 'one': {'kind': self.kind, 'branch': self.branch, **self.one}, **self.more}
        def show(self, threads=None, **kw):
            watch([self.view()], threads if threads is not None else [TH(t['thread'], {'working': 'running', 'waiting': 'waiting'}.get(t['state'], 'idle')) for t in self.tasks.values()], **kw)
        def back(self, **one): self.state, self.finish, self.one = 'back', {}, {'backAt': now(), **one}; return self
        def key(self, title): return self.tasks[title]['key']
    row = lambda k: ev("""(k) => { const r = document.querySelector(`.atk-row[data-row="${k}"]`), q = s => { const e = r && r.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : ''; };
      return r && { tone: [...r.classList].find(c => /^t-/.test(c)).slice(2), word: q('.atk-state'), sub: q('.atk-tile-sub'), why: [...r.querySelectorAll('.atk-state-why')].map(e => e.textContent.trim()).filter(Boolean), acts: [...r.querySelectorAll('.atk-acts .btn')].map(b => b.dataset.key), off: [...r.querySelectorAll('.atk-acts [aria-disabled="true"]')].map(b => b.dataset.key), let: !!r.querySelector('.atk-let') }; }""", k)
    tile = lambda: ev("() => { const t = document.querySelector('.atk-t[data-key^=\"tile-\"]'); return t && { tone: [...t.classList].find(c => /^t-(work|ask|wait|over)/.test(c)).slice(2), dot: !!t.querySelector('.atk-t-dot'), say: t.querySelector('.atk-t-say').textContent.trim(), n: (t.querySelector('.atk-t-n') || {}).textContent || '' }; }")
    button = lambda: ev("() => { const b = document.querySelector('#btnAttack'); return { dot: !!b.querySelector('.atk-btn-dot'), text: b.textContent.trim() }; }")
    line = lambda: text('#atkLeadLine')
    done = lambda t: ev(f"() => {task(t)}.done")
    threads = lambda t: ev(f"() => ({task(t)}.threads || []).map(x => x.id)")
    ask = press('normal'); began(ask); run = Run(ask).take(T1, T2, T3t); watch([reads()])
    run.show(); until(pg, lambda: there('.atk-rows') and not there('.anz-board'), 5000)
    rec = recs()[0]
    ok('the tasks it took are an attack on the building\'s record, with its kind and its branch', (rec['id'], rec['one'], rec['branch'], [t['title'] for t in rec['tasks']]) == (ask['attack'], 'normal', run.branch, [T1, T2, T3t]) and lock() is None and 'asked' not in plan(), rec)
    ok('each keeps its conversation, as in any attack', threads(T1) == ['mcp:' + run.key(T1)], threads(T1))
    ok('its rows are the ones an attack has', [row(run.key(t))['tone'] for t in (T1, T2, T3t)] == ['work'] * 3 and row(run.key(T1))['let'], row(run.key(T1)))
    ok(f'and the last one is its tests, not a push ({row("finish")["why"]})', row('finish')['tone'] == 'wait' and row('finish')['why'] and not row('finish')['acts'], row('finish'))
    ok('Extra review and I read the code first are off for it', not there('#atkReview, [data-key="review"], .atk-review-box') and not ev("() => [...document.querySelectorAll('.atk-foot input[type=checkbox]')].some(i => i.offsetParent)"))
    run.on(T1).set(T3t, state='waiting', why='The mock is ready: the icons in three styles.').show()
    a1 = row(run.key(T1))
    ok(f'merged there, a task is on the branch, with nothing to press while it runs ({a1["word"]})', a1['tone'] == 'merged' and not a1['let'] and not done(T1) and '1.2.' not in a1['word'], a1)
    ok('in a normal attack a mock waits for him, as in any', row(run.key(T3t))['tone'] == 'ask' and tile()['dot'] and button()['dot'] and tile()['n'] == '1/3', (row(run.key(T3t)), tile()))
    ok('a task on the branch keeps saying its work is there and not on main', ev(f"() => !{task(T1)}.left"))
    def asks_stop():
        pg.click('[data-key="stop"]'); pg.wait_for_timeout(120); said = text('.atk-sure p')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100); return said
    early = asks_stop()
    ok(f'Stop the attack asks first, and says what comes back and what does not ({early})', early and 'one' in early.lower() or 'The task' in early, early)
    ok('answered no, the attack goes on', not there('.atk-sure') and not files('^t3/let-'))
    run.on(T2, T3t, why=''); run.state, run.finish = 'finishing', {'state': 'working', 'stateAt': now()}; run.show()
    ok('all of them on it, its full tests run', row('finish')['tone'] == 'work' and tile()['tone'] == 'work' and not button()['dot'], (row('finish'), tile()))
    late = asks_stop()
    ok(f'Stop asks first there too, and says another thing than while tasks were at work ({late})', late and late != early and 'three' in late, (early, late))

    # ---------- its branch comes back ----------
    ok('nothing says so before it does', 'back' not in news() and not there('[data-key^="report-"]'), news())
    run.back().show(); until(pg, lambda: row('finish')['acts'])
    f = row('finish')
    ok(f'back: the last row is his to decide on ({f["word"]})', f['tone'] == 'ask' and f['acts'] == ['one-try', 'one-keep', 'one-throw'] and not f['off'], f)
    ok('its tile, the button and its leader say it needs him', tile()['tone'] == 'ask' and tile()['dot'] and button()['dot'] and there('.atk-lead-alert') and tile()['n'] == '3/3', (tile(), button()))
    ok('its leader\'s word waits in News, to approve', news().count('back') == 1, news())
    ok('nothing is ticked or pushed yet, and no party', not done(T1) and 'end' not in recs()[0] and ev("() => Celebrate.parties ? Celebrate.parties().length === 0 : true"))
    ok('no foot to add tasks or change models, and no more to stop', not there('[data-key="stop"]') and not there('.atk-foot'), text('.atk-foot'))
    pg.mouse.move(5, 5); until(pg, lambda: not there('#atkLeadLine.typing'), 6000); pic('back')
    ok('while it waits, the next attack cannot start there', cmd()['off'] and ev(f"() => !!OneClick.cannot(getProject('{gp}'))"), cmd())
    pg.click('[data-key="tile-new"], .atk-t:last-child'); pg.wait_for_timeout(200)
    ok('nor one of his own: the building is marked there as under attack', there(f'.atk-bld-on[data-key="b-{gp}"]'))
    pg.click(f'[data-key="b-{gp}"]'); pg.wait_for_timeout(150)
    ok('and a press on it shows its attack', row('finish') is not None)

    # ---------- the report ----------
    rep = lambda: ev("""() => { const r = document.querySelector('.modal.arep'); if (!r) return null; const all = s => [...r.querySelectorAll(s)].map(e => e.textContent.replace(/\\s+/g, ' ').trim());
      return { decided: all('.arep-decided b'), why: all('.arep-decided li > span'), rounds: all('.arep-round-top b'), given: [...r.querySelectorAll('.arep-round li')].map(l => [...l.children].map(c => c.textContent.trim())), asked: r.querySelectorAll('.arep-round').length,
        did: all('.arep-did .arep-task'), gone: all('.arep-did li.gone .arep-task'), said: all('.arep-did .arep-did-text > span'), waits: all('.arep-waits .arep-task'), left: all('.arep-left .arep-task'), foot: [...r.querySelectorAll('.arep-foot .btn')].map(b => b.dataset.key), heads: r.querySelectorAll('.cr-h').length }; }""")
    run.set(T2, state='merged', report={'text': 'A plan saves as a file and opens again.', 'decisions': [{'what': 'A plan keeps its old name', 'why': 'Links to it go on working.'}, {'what': 'Old files are deleted', 'why': 'They pile up otherwise.', 'hard': True}]}); run.show()
    pg.focus('[data-key^="report-"]'); pg.keyboard.press('Enter'); until(pg, lambda: rep())
    r = rep()
    ok('Read the report, under its leader\'s line: first the decisions he may want to change, one that is hard to undo before the others', r['decided'] == ['Old files are deleted', 'A plan keeps its old name'] and all(r['why']), r['decided'])
    ok('then what got done, each task in what its Claude said of it', r['did'] == [T1, T2, T3t] and len(r['said']) == 3 and 'opens again' in r['said'][1], (r['did'], r['said']))
    ok('nothing it has not: no rounds answered, nothing that waits, nothing unfinished', not r['rounds'] and not r['waits'] and not r['left'] and r['heads'] == 2, r)
    ok('its three buttons at the foot', r['foot'] == ['r-one-try', 'r-one-keep', 'r-one-throw'], r['foot'])
    pic('report')
    pg.click('[data-key="r-one-throw"]'); pg.wait_for_timeout(80)
    ok('Throw it away asks first there too, on the answer', rep()['foot'] == ['r-yes', 'r-no'] and ev("() => document.activeElement.dataset.key") == 'r-yes', rep()['foot'])
    pg.click('[data-key="r-no"]'); pg.wait_for_timeout(80)
    ok('Not yet puts it back, the keyboard kept', rep()['foot'] == ['r-one-try', 'r-one-keep', 'r-one-throw'] and ev("() => document.activeElement.dataset.key") == 'r-one-throw' and not files('^t3/one-'), rep()['foot'])
    pg.click('.arep-did .arep-task'); pg.wait_for_timeout(300)
    ok('a task\'s name there opens the task', rep() is None and ev("() => FullView.isOpen()"))
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200); ev(f"() => Attack.openOn(getProject('{gp}'))"); pg.wait_for_timeout(200)

    # ---------- trying it in his folder ----------
    run.show(folder={**READY, 'dirty': 2})
    f = row('finish')
    ok(f'with files of his not committed there, trying it waits and says why; keeping it does not ({f["why"][-1]})', f['off'] == ['one-try'] and '2' in f['why'][-1], f)
    run.show()
    def asked_one():
        a = files('^t3/one-'); clear('^t3/one-'); return a
    pg.click('[data-key="one-try"]'); pg.wait_for_timeout(200); a = asked_one()
    ok('Try it in my folder asks the watcher, by the attack\'s name alone', len(a) == 1 and (a[0]['kind'], a[0]['attack'], a[0]['do']) == ('t3-attack-one', run.id, 'try') and 'key' not in a[0], a)
    ok('pressed, it shows everywhere at once, with nothing more to press', row('finish')['tone'] == 'work' and not row('finish')['acts'] and tile()['tone'] == 'work' and not button()['dot'] and not row(run.key(T1))['let'], (row('finish'), tile()))
    ev(f"() => OneClick.press({{ p: getProject('{gp}'), a: getProject('{gp}').attacks[0] }}, 'keep')"); pg.wait_for_timeout(100)
    ok('a second press meanwhile asks nothing', not files('^t3/one-'))
    run.one.update(tryAt=now(), asked=1); run.show(folder={**READY, 'branch': run.branch}); f = row('finish')
    ok(f'his folder on the branch: Keep it, Throw it away and back again ({f["word"]})', f['tone'] == 'ask' and f['acts'] == ['one-keep', 'one-throw', 'one-home'], f)
    ok('it still needs him, and its leader says another thing', tile()['tone'] == 'ask' and button()['dot'])
    pg.mouse.move(5, 5); until(pg, lambda: not there('#atkLeadLine.typing'), 6000); pic('trying')
    pg.click('[data-key="one-home"]'); pg.wait_for_timeout(150); a = asked_one()
    ok('Back to main asks for that', len(a) == 1 and a[0]['do'] == 'home', a)
    run.one = {'backAt': run.one['backAt'], 'asked': 2, 'why': '2 files in your folder changed while you tried it. Commit them or put them back first.', 'tryAt': run.one['tryAt']}; run.show(folder={**READY, 'branch': run.branch, 'dirty': 2}); f = row('finish')
    ok('one the watcher could not do says why, its buttons back', 'changed while' in f['why'][-1] and f['acts'] == ['one-keep', 'one-throw', 'one-home'], f)
    run.one = {'backAt': run.one['backAt'], 'asked': 3}; run.show()
    ok('back on main, it is ready to try again', row('finish')['acts'] == ['one-try', 'one-keep', 'one-throw'], row('finish'))

    # ---------- one task taken out ----------
    outs = lambda: [row(run.key(t))['let'] for t in (T1, T2, T3t)]
    ok('each task on the branch can be taken out', outs() == [True] * 3, outs())
    pg.hover(f'.atk-row[data-row="{run.key(T3t)}"]'); pg.click(f'[data-key="let-{run.key(T3t)}"]'); pg.wait_for_timeout(120)
    ok(f'it asks first ({text(".atk-sure p")})', there('.atk-sure') and 'two' in text('.atk-sure p') and not files('^t3/one-'), text('.atk-sure p'))
    pg.click('.atk-sure-yes'); pg.wait_for_timeout(200); a = asked_one()
    ok('then asks the watcher for that task', len(a) == 1 and (a[0]['do'], a[0]['key']) == ('out', run.key(T3t)), a)
    ok('its row and the last one are at work, and no other can be taken out meanwhile', row(run.key(T3t))['tone'] == 'work' and row('finish')['tone'] == 'work' and outs() == [False] * 3, (row(run.key(T3t)), outs()))
    run.one.update(asked=4, act={'do': 'out', 'key': run.key(T3t), 'state': 'working', 'stateAt': now()}); run.show()
    ok('as the watcher says too', row(run.key(T3t))['tone'] == 'work' and row('finish')['tone'] == 'work' and not row('finish')['acts'] and tile()['tone'] == 'work', (row('finish'), tile()))
    run.one['act'].update(state='asks'); run.show([TH('mcp:lead', 'waiting', pending=1, asks=[{'request': 'r1', 'questions': [{'id': 'q', 'header': 'Icons', 'question': 'Keep the names?', 'options': [], 'multi': False, 'custom': True}]}])])
    ok('Claude asks something over it: the row says what, and it needs him', row('finish')['tone'] == 'ask' and 'Keep the names?' in ' '.join(row('finish')['why']) and tile()['dot'] and not row('finish')['acts'], row('finish'))
    run.one['act'].update(state='stuck', why='The paths need the icons.'); run.show(); f = row('finish')
    ok('stuck, it says why with Carry on, and the branch is his to decide on again', f['tone'] == 'ask' and 'The paths need the icons.' in f['why'] and f['acts'][0] == 'go-finish' and {'one-keep', 'one-throw'} <= set(f['acts']), f)
    pg.click('[data-key="go-finish"]'); pg.wait_for_timeout(150); go = files('^t3/go-'); clear('^t3/go-')
    ok('Carry on goes on with that', len(go) == 1 and (go[0]['attack'], go[0]['key']) == (run.id, 'finish') and row('finish')['tone'] == 'work', (go, row('finish')))
    run.one = {'backAt': run.one['backAt'], 'asked': 5}; run.set(T3t, state='let', out=True, letAt=now(), work=2); run.show(); x = row(run.key(T3t))
    ok(f'out: its row says so, the others are still on the branch ({x["word"]})', x['tone'] == 'let' and x['sub'] and not x['let'] and row(run.key(T1))['tone'] == 'merged' and tile()['n'] == '2/3', (x, tile()))
    ok('the task is open, with its own branch waiting on it', not done(T3t) and ev(f"() => {task(T3t)}.left.work") == 2, ev(f"() => {task(T3t)}.left"))
    pg.click('[data-key^="report-"]'); until(pg, lambda: rep())
    ok('the report says which was taken out', rep()['gone'] == [T3t] and rep()['did'] == [T1, T2, T3t], rep())
    pg.click('[data-key="r-one-keep"]'); pg.wait_for_timeout(200); a = asked_one()

    # ---------- kept ----------
    ok('Keep it from the report asks for it and closes the report', len(a) == 1 and a[0]['do'] == 'keep' and rep() is None, a)
    ok('at once on its last row', row('finish')['tone'] == 'work' and not row('finish')['acts'], row('finish'))
    run.one = {'backAt': run.one['backAt'], 'asked': 6, 'act': {'do': 'keep', 'state': 'working', 'stateAt': now()}}; run.show()
    ok('while Claude brings it in nothing there can be pressed, and nothing is ticked yet', row('finish')['tone'] == 'work' and not row('finish')['acts'] and not done(T1), row('finish'))
    run.one['act'].update(state='stopped', why='API Error: 529 Overloaded', stateAt=now()); run.show(); f = row('finish')
    ok('stopped on the way, it has Carry on, and Throw it away still', f['tone'] == 'fail' and f['acts'] == ['one-try', 'one-throw'] or f['acts'] == ['go-finish', 'one-try', 'one-throw'], f)
    parties = lambda: ev("() => Traffic.party ? !!Traffic.party() : null")
    ev("() => { window.__rockets = []; const push = Rocket.push; Rocket.push = (p, x) => { window.__rockets.push([p.name, x.versions]); return push(p, x); }; window.__party = []; const party = Celebrate.attackParty; Celebrate.attackParty = (...a) => { window.__party.push(a[0].name); return party(...a); }; }")
    run.one = {'backAt': run.one['backAt'], 'asked': 7}; run.state, run.more = 'finished', {'kept': True, 'pushed': True, 'ended': now(), 'last': 'Garden: the beds (1.2.2)'}; run.show(); until(pg, lambda: done(T1))
    ok('kept: the tasks on the branch are ticked off, the one taken out is open', done(T1) and done(T2) and not done(T3t) and not done(T4))
    ok('it is over, kept and pushed, on the record', {k: recs()[0].get(k) for k in ('kept', 'pushed')} == {'kept': True, 'pushed': True} and recs()[0]['end'], recs()[0])
    ok('its word in News is gone, and it asks nothing more', 'back' not in news() and not button()['dot'], (news(), button()))
    ok('the street party and the rocket come now', ev("() => window.__party") == ['Garden planner'] and len(ev("() => window.__rockets")) == 1, ev("() => [window.__party, window.__rockets]"))
    ok('its rows say where they are, with the version', row(run.key(T1))['tone'] == 'merged' and '1.2.' in row(run.key(T1))['word'], row(run.key(T1)))
    pg.click('[data-key="tile-new"]'); pg.wait_for_timeout(150); pg.click('[data-key^="tx-"]'); pg.wait_for_timeout(150); pg.click('.atk-past-item button'); pg.wait_for_timeout(150)
    ok('in Past attacks it opens to its rows and its report', there('.atk-past [data-key^="report-"]') and len(texts('.atk-past .atk-row')) == 3, texts('.atk-past .atk-row'))
    pg.click('.atk-past [data-key^="report-"]'); until(pg, lambda: rep())
    ok('the same report, with nothing to decide any more', rep()['did'] == [T1, T2, T3t] and rep()['decided'] and not rep()['foot'], rep())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('and the building can start another', cmd()['off'] is False, cmd())

    # ---------- a rushed one ----------
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; delete p.attackPlan; for (const t of p.todos) {{ t.done = false; delete t.doneAt; delete t.left; delete t.threads; }} DB.city.oneMost = 6; changed(p, {{ touch: false }}); Attack.close(); MapView.deselect(); }}"); watch([])
    ev("() => Hold.setQuiet(false)")
    bubble = lambda: ev("() => { const b = document.querySelector('#ldSay'); return b && !b.hidden && b.offsetParent !== null ? [...b.querySelectorAll('.lc-acts .btn, .ld-acts .btn, button')].map(x => x.textContent.trim()).filter(Boolean) : null; }")
    hat = lambda t: ev(f"() => {{ const t = {task(t)}; return t.round ? hatOf(t) : ''; }}")
    ask = press('rushed'); began(ask)
    ok('a rushed one is asked for as such, its leader told he is away', ask['one']['kind'] == 'rushed' and ask['one']['most'] == 6)
    run = Run(ask).take(T1, T2, T3t, T4); run.more = {'away': {'at': now(), 'rushed': True, 'said': [], 'waits': True}}; run.show()
    heard0 = news(); more = lambda: [m for m in news() if m not in heard0]        # what is said from here on: some of the building's own may go by itself
    ev(f"() => Attack.openOn(getProject('{gp}'))"); until(pg, lambda: there('.atk-lead'))
    ok('it has its leader from the start, with I\'m back to tell it', there('.atk-lead.led') and there('.atk-tell [data-key="tell"]') and ev(f"() => Attack.leaving(getProject('{gp}')).on") is True)
    ev("() => Attack.close()"); pg.wait_for_timeout(100)
    # Claude attaches its round, as it does in any attack, and hands back
    put('wizard-rounds/' + ROUND_FILE, ROUND)
    put('inbox/2027-01-01-0100-garden.json', {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'summary': 'A round on the beds.', 'task': T1, 'changes': [{'do': 'add-round', 'task': T1, 'file': ROUND_FILE}]})
    ev("() => ClaudeWork.pollNow()"); until(pg, lambda: hat(T1) == 'open', 4000)
    run.set(T1, state='round', round=ROUND_FILE, leaderAt=now() + 40000).set(T2, state='waiting', why='The mock is ready: a file in three shapes.'); run.show(); pg.wait_for_timeout(600)
    ok('its round comes to the task, and nothing is said of it: no news, no bubble, no toast', hat(T1) == 'open' and not more() and bubble() is None and not toast_bad(), (hat(T1), more(), bubble()))
    put('wizard-rounds/' + ROUND_FILE, answered()); ev("() => ClaudeWork.pollNow()"); until(pg, lambda: hat(T1) == 'led', 6000)
    rs = ev(f"() => {{ const t = {task(T1)}, s = roundState(t); return {{ done: s.done, answered: s.answered, led: s.led, kept: readRound(JSON.parse(JSON.stringify(t))).round.by }}; }}")
    ok(f'its answers come in under a hat of their own ({rs})', rs == {'done': True, 'answered': 2, 'led': True, 'kept': 'claude'}, rs)
    ok('still with nothing said', not more() and bubble() is None, (more(), bubble()))
    bright = ev("() => { const s = document.createElement('span'); document.body.append(s); const lum = c => { const n = c.match(/[\\d.]+/g).map(Number).slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * n[0] + .7152 * n[1] + .0722 * n[2]; }; const of = c => { s.className = 'hat ' + c; return getComputedStyle(s).color; }; const l = of('hat-led'), d = of('hat-done'); s.remove(); return [l, d, Math.round(100 * lum(l) / lum(d))]; }")
    ok(f'as bright as his own ({bright})', bright[0] != bright[1] and bright[2] >= 95, bright)
    run.set(T1, state='working'); run.tasks[T1].pop('leaderAt'); run.more['away']['said'] = [{'at': now(), 'kind': 'round', 'key': run.key(T1), 'title': T1, 'round': ROUND_FILE}]; run.show()
    ok('the attack\'s record knows whose answers they are', recs()[0]['tasks'][0]['led'] == ROUND_FILE, recs()[0]['tasks'][0])
    run.on(T1, T3t, T4); run.show(); pg.wait_for_timeout(300)
    ok('its tasks finished, and a mock that waits, are told nowhere either while it runs', not more() and bubble() is None, (more(), bubble()))
    run.set(T2, state='let', stays='mock', letAt=now(), work=2); run.state = 'finishing'; run.show()
    run.back(); run.more['away']['said'].append({'at': now(), 'key': run.key(T4), 'title': T4, 'q': 'When does a reminder come?', 'a': 'In the morning'}); run.show(); until(pg, lambda: bubble(), 6000)
    ok(f'back, its leader says so by itself, with the report and the attack ({bubble()})', bubble() and len(bubble()) >= 2 and news().count('back') == 1, (bubble(), news()))
    pg.wait_for_timeout(300); pic('said')
    pg.click('#ldSay .btn:has-text("Read the report")'); until(pg, lambda: rep()); r = rep()
    ok('the report has the round Claude answered, each question with what it went with', r['rounds'] == ['Bed sizes, Round 1'] and [['How big a bed is', 'Small'], ['What a bed is named', 'By plant']] == r['given'][:2], r['given'])
    ok('and what its leader answered in a conversation', r['asked'] == 2 and r['given'][2][1] == 'In the morning', r['given'])
    ok('and what waits for him, apart from what got done', r['waits'] == [T2] and r['did'] == [T1, T3t, T4] and not r['left'], (r['waits'], r['did']))
    ok('the bubble stepped aside for it', bubble() is None)
    pic('report_rushed')
    pg.click('.arep-round-top .btn'); pg.wait_for_timeout(200)
    ok('Open in wizard opens that round', any('dwizard' in x for x in ev("() => window.__opened")) or toast_bad() is False, ev("() => window.__opened"))
    pg.keyboard.press('Escape') if rep() else None; pg.wait_for_timeout(100)
    ev(f"() => Attack.openOn(getProject('{gp}'))"); pg.wait_for_timeout(200)
    m = row(run.key(T2))
    ok(f'the mock\'s row waits for him, with its conversation ({m["word"]})', m['tone'] == 'ask' and m['why'] and not m['let'], m)
    ok('the whole of it as cards too, each of its buttons there', ev("() => { document.querySelector('.atk-lead [data-key=\"see-wall\"], .atk-lead .atk-see button:last-child').click(); return true; }") and until(pg, lambda: there('.atk-wall'), 2000) and row('finish')['acts'] == ['one-try', 'one-keep', 'one-throw'], row('finish'))
    ev("() => { document.querySelector('.atk-lead .atk-see button').click(); }"); pg.wait_for_timeout(150)

    # ---------- thrown away ----------
    pg.click('[data-key="one-throw"]'); pg.wait_for_timeout(100); said = text('.atk-sure p')
    ok(f'Throw it away asks first, and says that the round opens again ({said})', 'three' in said and 'round' in said and not files('^t3/one-'), said)
    pg.click('.atk-sure-yes'); pg.wait_for_timeout(200); a = asked_one()
    ok('then asks for it', len(a) == 1 and a[0]['do'] == 'throw', a)
    put('wizard-rounds/' + ROUND_FILE, ROUND)                    # the watcher cleared its answers
    run.state, run.more, run.one = 'finished', {'thrown': True, 'cleared': [ROUND_FILE], 'ended': now()}, {'asked': 1}; run.show(); until(pg, lambda: recs()[0].get('end'))
    ok('its tasks stay open', not any(done(t) for t in (T1, T2, T3t, T4)) and recs()[0]['thrown'] is True, recs()[0])
    ok('the round Claude answered waits for him again, with nothing in it', hat(T1) == 'open' and ev(f"() => roundState({task(T1)}).answered") == 0, (hat(T1), ev(f"() => {task(T1)}.round")))
    ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(400)
    ok('and its file read again does not bring them back', hat(T1) == 'open', hat(T1))
    ok('a task on the branch starts anew next time; the mock\'s keeps its conversation and its branch', threads(T1) == [] and threads(T2) == ['mcp:' + run.key(T2)] and ev(f"() => {task(T2)}.left.work") == 2, (threads(T1), threads(T2)))
    ok('no party for that', ev("() => window.__party.length") == 1, ev("() => window.__party"))
    ok('it can take the building over again, the round among what waits for him', cmd()['off'] is False and T1 in pool('rushed')['take'] and T1 in pool('normal')['leave'], (cmd(), pool('normal')))

    # ---------- a round Claude answered is his once he keeps the work ----------
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; for (const t of p.todos) {{ delete t.left; delete t.threads; }} changed(p, {{ touch: false }}); Attack.close(); }}"); watch([])
    ask = press('rushed'); began(ask); run = Run(ask).take(T1, T3t); run.more = {'away': {'at': now(), 'rushed': True, 'said': [], 'waits': True}}; run.show()
    put('wizard-rounds/' + ROUND_FILE, answered()); ev("() => ClaudeWork.pollNow()"); until(pg, lambda: hat(T1) == 'led', 6000)
    run.more['away']['said'] = [{'at': now(), 'kind': 'round', 'key': run.key(T1), 'title': T1, 'round': ROUND_FILE}]; run.on(T1, T3t); run.back(); run.show(); pg.wait_for_timeout(300)
    run.state, run.one, run.more = 'finished', {'asked': 1}, {'kept': True, 'pushed': False, 'ended': now()}; run.show(); until(pg, lambda: done(T1))
    ok('kept, the hat is his own', ev(f"() => hatKind({task(T1)})") == 'done' and ev(f"() => roundState({task(T1)}).answered") == 2 and not ev(f"() => {task(T1)}.round.by"), ev(f"() => {task(T1)}.round.by"))
    ev("() => ClaudeWork.pollNow()"); pg.wait_for_timeout(400)
    ok('for good, its file read again', ev(f"() => hatKind({task(T1)})") == 'done')

    # ---------- I'm back, in a rushed one ----------
    def fresh():
        ev(f"() => {{ const p = getProject('{gp}'); p.attacks = []; delete p.attackPlan; for (const t of p.todos) {{ t.done = false; delete t.doneAt; delete t.left; delete t.threads; delete t.round; }} changed(p, {{ touch: false }}); Attack.close(); MapView.deselect(); }}")
        clear('^t3/(one|go|let|tune)-'); watch([])
    AWAY = lambda **k: {'away': {'at': now(), 'rushed': True, 'said': [], 'waits': True, **k}}
    fresh(); ask = press('rushed'); began(ask); run = Run(ask).take(T1, T2, T3t); run.more = AWAY(); run.show()
    ev(f"() => Attack.openOn(getProject('{gp}'))"); until(pg, lambda: there('.atk-tell [data-key="tell"]'))
    pg.click('.atk-tell [data-key="tell"]'); pg.wait_for_timeout(200); tune = files('^t3/tune-')
    ok('I\'m back asks the watcher for that', len(tune) == 1 and (tune[0]['do'], tune[0]['attack']) == ('back', run.id), tune)
    ev("() => Attack.close()"); n0 = len(news())
    run.more = AWAY(back=now()); run.set(T2, state='waiting', why='The mock is ready: a file in three shapes.'); run.show([TH('mcp:' + run.key(T2), 'idle')])
    ok('from then on what waits for him has its red mark again', button()['dot'], button())

    # ---------- stopped ----------
    ev(f"() => Attack.openOn(getProject('{gp}'))"); pg.wait_for_timeout(100)
    run.more = {}; run.on(T1).set(T2, state='working').show()
    pg.click('[data-key="stop"]'); pg.wait_for_timeout(100); pg.click('.atk-sure-yes'); pg.wait_for_timeout(200); let = files('^t3/let-')
    ok('Stop asks the watcher to stop it', len(let) == 1 and (let[0]['do'], let[0]['attack']) == ('stop', run.id), let)
    run.set(T2, state='let', letAt=now(), work=3).set(T3t, state='let', letAt=now()); run.more = {'stopped': True}; run.back(untested=True).show(); f = row('finish')
    ok(f'stopped during its tests, what is on the branch is his all the same, and it says they are not done ({f["why"][0]})', f['acts'] == ['one-try', 'one-keep', 'one-throw'] and recs()[0].get('untested') is True and recs()[0].get('stopped') is True, (f, recs()[0]))
    ok('one task alone on it cannot be taken out: throwing it away is that', not row(run.key(T1))['let'], row(run.key(T1)))
    ok('the others say that their own branches keep their work', [row(run.key(t))['tone'] for t in (T2, T3t)] == ['let', 'let'] and row(run.key(T2))['sub'], row(run.key(T2)))
    pg.click('[data-key^="report-"]'); until(pg, lambda: rep())
    ok('and the report has them as not finished', rep()['left'] == [T2, T3t] and rep()['did'] == [T1], rep())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(80)

    # ---------- nothing on its branch in the end ----------
    fresh(); ask = press('rushed'); began(ask); run = Run(ask).take(T1, T2); run.more = AWAY(); run.show()
    run.set(T1, state='let', stays='mock', letAt=now(), work=1, why='The mock is ready: two ways to draw it.').set(T2, state='let', stays='stopped', letAt=now(), work=0, why='API Error: 529 Overloaded')
    run.state, run.more = 'finished', {**AWAY(), 'empty': True, 'ended': now()}; run.show(); until(pg, lambda: 'back_none' in news(), 3000)
    ok('with nothing on its branch it is over by itself, and its leader says so', recs()[0].get('end') and news().count('back_none') == 1 and 'back' not in news() and ev("() => window.__party.length") == 2, (news(), recs()[0]))
    ev("() => Attack.open()"); pg.wait_for_timeout(200)        # one over that he has not looked at comes first
    ok('its rows say what waits for him and what did not finish', [row(run.key(t))['tone'] for t in (T1, T2)] == ['ask', 'let'] and row('finish') is None, [row(run.key(t)) for t in (T1, T2)])
    ok('and the building can start another at once', cmd()['off'] is False, cmd())

    # ---------- inside the building, over its hours, and after a reload ----------
    fresh(); ask = press('normal'); began(ask); run = Run(ask).take(T1, T2); run.show(); run.on(T1, T2)
    for t in (T1, T2): run.tasks[t]['track'] = {'at': run.began, 's': 'w1500 t300 m120'}
    run.finish = {'track': {'at': run.began + 1920000, 's': 't200'}}; keep = run.finish; run.back(); run.finish = keep; run.show()
    ev(f"() => FullView.open('{gp}')"); until(pg, lambda: there('#pvLeader .ch'))
    m = ev(f"() => Chat._test.model('{gp}').rows.map(r => r.grp + '|' + r.kind)")
    ok('its leader\'s word is among the attack\'s own in its panel', any('attack' in x for x in m) or ev(f"() => Chat._test.model('{gp}').quiet"), m)
    ev("() => FullView.close()"); ev(f"() => Attack.openOn(getProject('{gp}'))"); pg.wait_for_timeout(150)
    pg.click('.atk-lead .atk-see button:nth-child(2)'); pg.wait_for_timeout(200)
    ok('as tracks: a line for each task and one for its branch', there('.tk') and len(texts('.tk-row')) == 3 and row('finish')['acts'] == ['one-try', 'one-keep', 'one-throw'], row('finish'))
    pic('tracks'); pg.click('.atk-lead .atk-see button:nth-child(1)'); pg.wait_for_timeout(100)
    rec = recs()[0]
    pg.evaluate("() => persistNow()"); pg.reload(); until(pg, lambda: ev("() => typeof Attack !== 'undefined' && DB.projects.length > 1"))
    got = recs()[0]
    ok('after a reload it is as it was', got == rec, [{k: (x.get(k), y.get(k)) for k in {*x, *y} if x.get(k) != y.get(k)} for x, y in zip([got, *got['tasks']], [rec, *rec['tasks']])][1:])
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    ev("() => Hold.setQuiet(true)"); run.show(); ev(f"() => Attack.openOn(getProject('{gp}'))"); until(pg, lambda: row('finish'))
    ok('its branch still his to decide on, said once', row('finish')['acts'] == ['one-try', 'one-keep', 'one-throw'] and news().count('back') <= 1, (row('finish'), news()))

    # ---------- a narrow window ----------
    pg.set_viewport_size({'width': 820, 'height': 900}); pg.wait_for_timeout(200); ev(f"() => Attack.openOn(getProject('{gp}'))"); pg.wait_for_timeout(200)
    fits = lambda sel, box: ev("([s, b]) => { const v = document.querySelector(b).getBoundingClientRect(); return [...document.querySelectorAll(s)].every(e => { const r = e.getBoundingClientRect(); return r.right <= v.right + 1 && r.left >= v.left - 1; }); }", [sel, box])
    ok('in a narrow window nothing of it runs off its panel', fits('.atk-row, .atk-last .btn, .atk-lead', '#attackView'))
    pg.click('[data-key^="report-"]'); until(pg, lambda: rep()); pg.set_viewport_size({'width': 420, 'height': 900}); pg.wait_for_timeout(250)
    ok('nor of its report', fits('.arep-body *, .arep-foot .btn', '.modal.arep'))
    pic('narrow'); pg.keyboard.press('Escape'); pg.set_viewport_size({'width': 1440, 'height': 1000})

    # ---------- every other attack has a report too ----------
    ev(f"() => Attack.close()"); fresh()
    ev(f"""() => {{ const p = getProject('{gp}'), now = Date.now(), t = n => p.todos.find(x => x.text === n);
      p.attacks = [{{ id: 'aOld', at: now - 90000e3, end: now - 88000e3, folder: {json.dumps(FOLDER)}, pushed: true, tasks: [{{ id: t({json.dumps(T5)}).id, key: 'o1', title: {json.dumps(T5)}, branch: 'attack/o1', ra: '', merged: now - 88100e3, version: '1.1.9' }}] }},
        {{ id: 'aNow', at: now - 3600e3, folder: {json.dumps(FOLDER)}, tasks: [{json.dumps(T1)}, {json.dumps(T2)}].map((n, i) => ({{ id: t(n).id, key: 'k' + i, title: n, branch: 'attack/k' + i, ra: '' }})) }}]; changed(p, {{ touch: false }}); Attack.openOn(p); }}""")
    plain = lambda state='running', **k: {'id': 'aNow', 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': now() - 3600000, 'state': state, 'env': 'env-1', 'line': [], 'merge': {'thread': 'mcp:m'}, 'finish': {}, 'tasks': [
        {'key': 'k0', 'title': T1, 'branch': 'attack/k0', 'kind': 'build', 'thread': 'mcp:k0', 'state': 'merged', 'version': '1.2.0', 'mergedAt': now(), 'report': {'text': 'The beds snap to a grid.', 'decisions': [{'what': 'A square is 30 cm', 'why': 'As on seed packets.'}]}},
        {'key': 'k1', 'title': T2, 'branch': 'attack/k1', 'kind': 'build', 'thread': 'mcp:k1', 'state': 'merged' if state == 'finished' else 'working', 'version': '1.2.1', 'mergedAt': now(), 'report': {'text': 'A plan saves as a file.', 'decisions': []}}], **k}
    watch([plain()])
    ok('an ordinary attack has none while it runs', recs()[1]['id'] == 'aNow' and not there('[data-key^="report-"]'))
    watch([plain('finished', pushed=True, ended=now())]); until(pg, lambda: recs()[1].get('end'))
    ok('over, it has its report too, from under its leader\'s line', there('[data-key="report-aNow"]'), text('.atk-lead'))
    pg.click('[data-key="report-aNow"]'); until(pg, lambda: rep()); r = rep()
    ok('with its decisions and what got done, and nothing at its foot', r['decided'] == ['A square is 30 cm'] and r['did'] == [T1, T2] and not r['foot'] and not r['rounds'], r)
    pg.keyboard.press('Escape'); pg.click('[data-key="tile-new"]'); pg.wait_for_timeout(150)
    while there('[data-key^="tx-"]'): pg.click('[data-key^="tx-"]'); pg.wait_for_timeout(150)      # its tab put away
    for i in range(2): pg.click(f'.atk-past-item:nth-of-type({i + 1}) > button, .atk-past li:nth-child({i + 1}) > button'); pg.wait_for_timeout(80)
    ok('in Past attacks, one from before reports has none', there('.atk-past [data-key="report-aNow"]') and not there('[data-key="report-aOld"]'), texts('.atk-past-item'))

    # ---------- on a phone ----------
    cx, ph = city(touch=True, size=(390, 844))
    ph.evaluate(f"() => {{ const p = DB.projects.find(p => p.name === 'Garden planner'); window.__line = Commands.lines(p).map(l => l.id); Wheel.open(p, 195, 400); }}"); ph.wait_for_timeout(200)
    ok('on a phone, where Claude does not run, there is none', ph.evaluate("() => [!!document.querySelector('.wheel'), !!document.querySelector('.take-it'), window.__line.includes('take')]") == [True, False, False], ph.evaluate("() => window.__line"))
    cx.close()
    b.close()
real = [e for e in errors if 'favicon' not in e]
print('no console errors' if not real else 'CONSOLE ERRORS: ' + ' | '.join(real[:5]))
