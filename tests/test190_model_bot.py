"""Pass 190: the model as a bot, everywhere one is picked (his task "The pick model is all over the place"; Pick the Model,
Rounds 1 and 2). The four bodies and their colors, a model that is not known dim, one button size, each bot in its middle
and out of it only by its size; the bars, all in the effort's color; at Max Opus and Fable angry and shaking, never on
Still, and the two small ones of Ultracode; its list over everything at it, nothing moved, in the window, Esc, a click
elsewhere and Tab past either end closing it; an effort pressed on T3's default, which takes the default's model; the attack's tasks, Analyze, the
merges and the reviews each with a pick of its own, started once from the building's; what you add to an attack; what the
least strikes through; the attack's boxes on a narrow window; the bot on a task's conversation; and no bot with empty bars
while somebody knows its effort: an attack on T3's default, before and after the watcher read what each conversation runs
on. Played with the Claude folder held in memory."""
import json
from playwright.sync_api import sync_playwright
from testkit import bot_words, FILE, SHOTS, TEST_CITY, open_settings, close_settings, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:500] + ')'))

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

MODELS = [{'provider': 'claudeAgent', 'id': 'claude-' + i, 'label': 'Claude ' + n, 'efforts': ['low', 'medium', 'high', 'xhigh', 'max'], 'effort': 'high', 'ultracode': True}
          for i, n in (('fable-5-2', 'Fable 5.2'), ('opus-5-6', 'Opus 5.6'), ('sonnet-5-6', 'Sonnet 5.6'), ('haiku-5-5', 'Haiku 5.5'))]
DEFAULT = {'global': {'provider': 'claudeAgent', 'model': 'claude-opus-5-6', 'effort': 'xhigh'}, 'projects': []}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t190')) { sessionStorage.setItem('nc-t190', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); localStorage.setItem('nullovation-city:motion', 'full'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page(); pg.set_default_timeout(8000)
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    up = lambda: until(pg, "() => typeof Attack !== 'undefined' && !!document.querySelector('#btnAttack') && DB.projects.some(p => p.name === 'Garden planner')")
    pg.goto(FILE); up()
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T1, T2, T3t, T4 = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons', 'Tune the watering reminders'
    ids = {t: ev(f"() => getProject('{gp}').todos.find(t => t.text === {json.dumps(t)}).id") for t in (T1, T2, T3t, T4)}
    there = lambda sel: ev("s => !!document.querySelector(s)", sel)
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    focus = lambda: ev("() => document.activeElement.dataset.key || document.activeElement.dataset.agent || document.activeElement.id")
    saved = lambda k='t3Agent': ev("k => JSON.parse(localStorage.getItem('nullovation-city:' + k) || '{}')", k)
    spot = lambda: ev("() => { const a = document.activeElement; return [a.tagName, a.id, a.className, a.textContent.slice(0, 40)].join('|'); }")
    def tabs(sel, where):
        """Tab out of a bot's list, at both ends: it closes, and the focus is where the bot's own Tab goes, with no list open."""
        def key(k, at=None):
            if at: pg.focus(at)
            pg.keyboard.press(k); pg.wait_for_timeout(80)
        def opened(): pg.click(sel); pg.wait_for_timeout(120)
        on = lambda: [there('.bt-list'), ev("s => document.activeElement === document.querySelector(s)", sel)]
        key('Tab', sel); after = spot(); key('Shift+Tab', sel); before = spot()
        last = ev("() => TABBABLE") ; opened()
        ends = ev("(q) => { const f = [...document.querySelector('.bt-list').querySelectorAll(q)].filter(x => !x.disabled); f.forEach((x, i) => { x.dataset.t190 = i; }); return f.length; }", last)
        key('Tab', '[data-t190="0"]'); ok(f'Tab inside the list keeps it open, {where}', there('.bt-list') and ev("() => document.activeElement.dataset.t190") == '1', spot())
        key('Tab', f'[data-t190="{ends - 1}"]'); ok(f'Tab past its end closes it, the focus on what comes after the bot, {where}', not there('.bt-list') and spot() == after, (there('.bt-list'), spot(), after))
        opened(); key('Shift+Tab', '.bt-list button'); ok(f'back past its start closes it, the focus on the bot, {where}', on() == [False, True], (on(), spot()))
        opened(); key('Shift+Tab', sel); ok(f'back from the bot closes it too, the focus on what comes before, {where}', not there('.bt-list') and spot() == before, (there('.bt-list'), spot(), before))
    def watch(attacks=None, **kw):
        ev("(d) => window.__subput('t3/watch.json', d)", {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.18', 'threads': [],
            **{k: 1 for k in ('attacking', 'going', 'letting', 'tuning', 'reviewing', 'several', 'readFirst', 'answering', 'waving', 'ultracode')}, 'models': MODELS, 'defaults': DEFAULT,
            'attacks': attacks or [], 'folders': {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}, **kw})
        ev("() => T3.readWatch()"); pg.wait_for_timeout(200)

    # ---------- the picks start as the building's stood, once ----------
    ev(f"""() => {{ localStorage.setItem('nullovation-city:t3Agent', JSON.stringify({{ '{gp}': 'claude-sonnet-5-6' }})); localStorage.setItem('nullovation-city:t3Effort', JSON.stringify({{ '{gp}': 'high' }}));
      localStorage.removeItem('nullovation-city:t3OwnPicks'); }}"""); pg.reload(); up()
    want = {gp: 'claude-sonnet-5-6', gp + ':attack': 'claude-sonnet-5-6', gp + ':analyze': 'claude-sonnet-5-6'}
    ok('the attack and Analyze start on what the building had', saved() == want and set(saved('t3Effort').values()) == {'high'} and len(saved('t3Effort')) == 3, (saved(), saved('t3Effort')))
    ev(f"() => T3.keepAgent(getProject('{gp}'), 'default')"); pg.reload(); up()
    ok('once: after that the building\'s pick moves neither', saved() == {k: v for k, v in want.items() if k != gp}, saved())
    ev("() => { localStorage.removeItem('nullovation-city:t3Agent'); localStorage.removeItem('nullovation-city:t3Effort'); }")

    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg); watch()

    # ---------- the bots ----------
    look = ev("""() => { const box = document.createElement('div'); box.id = 'probe'; box.style.cssText = 'position:fixed;left:400px;top:200px;z-index:80;display:grid;gap:12px;padding:20px;background:#1D1930'; document.body.append(box);
      const at = (model, effort, code) => { const b = Bots.button({ model, effort, code }, { words: model }); box.append(b); const r = b.getBoundingClientRect(), q = b.querySelector('.bt').getBoundingClientRect(), s = b.querySelector('.bt');
        const fills = [...b.querySelectorAll('.bt-bars rect')].map(x => x.getAttribute('fill')), lit = fills.filter(f => f !== '#4B4268');
        return { bot: b.querySelector('.bt-at').dataset.bot, size: [r.width, r.height], w: q.width, h: q.height, off: Math.abs((q.top + q.bottom) / 2 - (r.top + r.bottom) / 2), over: Math.max(0, r.top - q.top), lit: lit.length, hues: new Set(lit).size, fills: [...new Set([...s.querySelectorAll('rect')].map(x => x.getAttribute('fill')))].join(),
          moves: getComputedStyle(s).animationName !== 'none', kids: b.querySelectorAll('.bt-kid').length, cut: b.querySelector('.bt-n').scrollWidth > b.querySelector('.bt-n').clientWidth }; };
      return { haiku: at('claude-haiku-5-5', 'low'), sonnet: at('claude-sonnet-5-6', 'medium'), opus: at('claude-opus-5-6', 'high'), fable: at('claude-fable-5-2', 'xhigh'), wild: at('claude-opus-5-6', 'max'), wilder: at('claude-fable-5-2', 'max'), calm: at('claude-sonnet-5-6', 'max'), code: at('claude-opus-5-6', 'high', true), other: at('claude-tern-1', 'high'), none: at('', '') }; }""")
    K = ['haiku', 'sonnet', 'opus', 'fable']
    ok('each model has a bot of its own, by its id', [look[k]['bot'] for k in K] == K and len({look[k]['fills'] for k in K}) == 4)
    ok('a model the city does not know has a dim one, never another\'s', look['other']['bot'] == look['none']['bot'] == 'none' and look['other']['fills'] not in [look[k]['fills'] for k in K])
    ok('every button is one size, and no name is cut', len({tuple(v['size']) for v in look.values()}) == 1 and not any(look[k]['cut'] for k in K), {k: (v['size'], v['cut']) for k, v in look.items()})
    ok('the bots grow from Haiku to Fable, each in the middle of the button, out of it only by its own size', look['haiku']['h'] < look['sonnet']['h'] < look['opus']['h'] < look['fable']['h']
       and all(look[k]['off'] <= 1 for k in K) and look['haiku']['over'] == 0 and all(look[k]['over'] <= max(0, (look[k]['h'] - 28) / 2) for k in K), {k: (look[k]['h'], look[k]['off'], look[k]['over']) for k in K})
    ok('the bars count the effort, all of them in one color', [look[k]['lit'] for k in K] == [1, 2, 3, 4] and look['wild']['lit'] == 5 and look['none']['lit'] == 0 and all(v['hues'] <= 1 for v in look.values()), {k: (v['lit'], v['hues']) for k, v in look.items()})
    ok('at Max, Opus and Fable have other eyes and shake, all the time; Sonnet does neither', look['wild']['moves'] and look['wilder']['moves'] and look['wild']['fills'] != look['opus']['fills'] and not look['calm']['moves'] and not look['opus']['moves'] and look['calm']['fills'] == look['sonnet']['fills'])
    ok('with Ultracode two small ones come with it', look['code']['kids'] == 2 and look['opus']['kids'] == 0)
    pg.screenshot(path=str(SHOTS / 'test190_bots.png'), clip={'x': 390, 'y': 190, 'width': 200, 'height': 460})
    ok('on Still nothing shakes', ev("() => { Motion.set('still'); const n = [...document.querySelectorAll('#probe .mad .bt')].map(e => getComputedStyle(e).animationName); Motion.set('full'); return n.join(); }") == 'none,none')
    ev("() => document.querySelector('#probe').remove()")

    # ---------- its list, in Claude's panel: over everything, nothing moved ----------
    ev(f"() => FullView.openTask('{gp}', '{ids[T1]}')"); pg.wait_for_timeout(500)
    pg.locator('#pvTaskClaude').scroll_into_view_if_needed(); pg.click('#pvTaskClaude'); pg.wait_for_timeout(200)
    size = lambda: ev("() => { const r = document.querySelector('.oc-panel').getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round); }")
    was = size(); ok('on T3\'s default the bot is the default\'s, its words saying it is T3\'s default', ev("() => document.querySelector('#ocAgentPick .bt-at').dataset.bot") == 'opus' and "T3's default (Opus 5.6), Extra high" == bot_words(pg, '#ocAgentPick'), bot_words(pg, '#ocAgentPick'))
    pg.click('#ocAgentPick'); pg.wait_for_timeout(150)
    at = ev("""() => { const l = document.querySelector('.bt-list'), r = l.getBoundingClientRect(), b = document.querySelector('#ocAgentPick').getBoundingClientRect(); return { in: r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight,
      near: Math.min(Math.abs(r.top - b.bottom), Math.abs(b.top - r.bottom)), top: document.elementFromPoint(r.left + 40, r.top + 60).closest('.bt-list') === l }; }""")
    ok('its list opens at it, over everything, in the window, and the panel stays as it was', at['in'] and at['near'] <= 10 and at['top'] and size() == was, (at, was, size()))
    ok('each model in it wears its bot, each effort its bars', ev("() => [...document.querySelectorAll('.bt-list [data-agent] .bt-i')].map(e => e.dataset.bot).join()") == 'opus,fable,opus,sonnet,haiku' and ev("() => document.querySelectorAll('.bt-list [data-effort] .bt-bars').length") == 5)
    ok('on T3\'s default the default\'s own effort is marked, and the others can be pressed', ev("() => [...document.querySelectorAll('.bt-list [data-effort]')].filter(b => b.classList.contains('on')).map(b => b.dataset.effort).join()") == 'xhigh' and not there('.oc-efforts.off'))
    pg.screenshot(path=str(SHOTS / 'test190_list.png'))
    pg.click('.bt-list [data-effort="high"]'); pg.wait_for_timeout(120)
    ok('an effort pressed there takes the default\'s model with it, no longer the default', (saved().get(gp), saved('t3Effort').get(gp)) == ('claude-opus-5-6', 'high') and bot_words(pg, '#ocAgentPick') == 'Claude Opus 5.6, High' and not there('.bt-list') and focus() == 'ocAgentPick', (saved(), saved('t3Effort'), focus()))
    pg.click('#ocAgentPick'); pg.wait_for_timeout(100); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc closes the list alone, the focus back on the bot', not there('.bt-list') and there('.oc-panel') and focus() == 'ocAgentPick')
    pg.click('#ocAgentPick'); pg.wait_for_timeout(100); ev("() => document.querySelector('#ocTabThink').click()"); pg.wait_for_timeout(150)
    ok('a click elsewhere closes it, and does what it was for', not there('.bt-list') and ev("() => document.querySelector('#ocTabThink').classList.contains('on')"))
    pg.click('#ocTabBuild'); pg.wait_for_timeout(100); tabs('#ocAgentPick', 'in Claude\'s panel')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100); ev("() => { OpenInClaude.close(); FullView.close(); }"); pg.wait_for_timeout(400)

    # ---------- the attack: a pick for each thing ----------
    ev(f"() => {{ T3.keepAgent(getProject('{gp}'), 'claude-fable-5-2'); Attack.open(); Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T2]}']); }}"); pg.wait_for_timeout(250)
    D = "T3's default (Opus 5.6), Extra high"
    bots = lambda: {k: bot_words(pg, f'[data-key="ag-{k}"]') for k in ('read', 'all', 'merge')}
    ok('Claude\'s panel\'s pick moves nothing in the attack', bots() == {'read': D, 'all': D, 'merge': D}, bots())
    tabs('[data-key="ag-all"]', 'in the attack\'s foot'); tabs(f'[data-key="ag-{ids[T1]}"]', 'on a task\'s row'); ok('the attack\'s panel stays open', ev("() => Attack.shown()"))
    pg.click('[data-key="ag-read"]'); pg.wait_for_timeout(100); pg.click('.atk-agents [data-agent="claude-opus-5-6"]'); pg.click('.atk-agents [data-effort="max"]'); pg.wait_for_timeout(120)
    ok('Analyze\'s pick is its own', bots() == {'read': 'Opus 5.6, Max', 'all': D, 'merge': D} and focus() == 'ag-read', (bots(), focus()))
    pg.click('[data-key="ag-all"]'); pg.wait_for_timeout(100); pg.click('.atk-agents [data-agent="claude-sonnet-5-6"]'); pg.click('.atk-agents [data-effort="medium"]'); pg.wait_for_timeout(120)
    ok('the tasks\' is its own, and the merges follow it until they have one', bots() == {'read': 'Opus 5.6, Max', 'all': 'Sonnet 5.6, Medium', 'merge': 'Sonnet 5.6, Medium'} and ev(f"() => T3.agentOf(getProject('{gp}')).id") == 'claude-fable-5-2', bots())
    pg.click(f'[data-key="ag-{ids[T1]}"]'); pg.wait_for_timeout(100); pg.click('.atk-agents [data-effort="high"]'); pg.wait_for_timeout(120)
    ok('an effort pressed first on a task takes the model it runs on', ev(f"() => getProject('{gp}').attackPlan.agents['{ids[T1]}']") == {'model': 'claude-sonnet-5-6', 'effort': 'high', 'own': True}, ev(f"() => getProject('{gp}').attackPlan"))

    # ---------- what the least strikes through ----------
    out = lambda: ev("() => [...document.querySelectorAll('.atk-agents .oc-folder-opt.out')].map(b => b.dataset.agent || b.dataset.effort).join()")
    pg.click('[data-key="ag-least"]'); pg.wait_for_timeout(120); first = out()
    pg.hover('.atk-agents [data-agent="claude-opus-5-6"]'); pg.wait_for_timeout(60); m = out(); said = ev("() => document.querySelector('.atk-least-says').textContent")
    pg.hover('.atk-agents [data-effort="xhigh"]'); pg.wait_for_timeout(60); e = out()
    ok('pointed at, every model lighter and every effort lower is struck through', first == 'low' and m == 'claude-sonnet-5-6,claude-haiku-5-5,low' and e == 'low,medium,high', (first, m, e))
    ok('with the same in words', 'Fable' in said and 'Opus' in said and 'Haiku' in said, said)
    pg.screenshot(path=str(SHOTS / 'test190_least.png')); pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
    ok('Esc leaves the panel open', ev("() => Attack.shown()") and not there('.atk-agents'))

    # ---------- a narrow window: the boxes as low as they go (his task "Make the attack's boxes shorter on a narrow window") ----------
    LOW = """() => { const r = e => e.getBoundingClientRect(), v = document.querySelector('#attackView'), f = document.querySelector('.atk-foot'), boxes = [...document.querySelectorAll('.atk-box')], out = [];
      for (const b of boxes) { const q = r(b), its = [...b.querySelectorAll('button, label, .bt-w')].map(r);
        its.forEach((x, i) => { if (x.left < q.left || x.right > q.right + .5 || x.top < q.top || x.bottom > q.bottom + .5) out.push('off ' + i); its.forEach((y, k) => { if (k > i && x.left < y.right - 1 && y.left < x.right - 1 && x.top < y.bottom - 1 && y.top < x.bottom - 1) out.push(i + ' on ' + k); }); }); }
      const say = document.querySelector('.rvb-s'); if (say && say.scrollWidth > say.clientWidth) out.push('cut ' + say.textContent);
      return { foot: f.offsetHeight / v.clientHeight, tasks: [...v.querySelectorAll('.atk-task')].filter(e => r(e).top >= r(v).top && r(e).bottom <= r(f).top + 1).length, tops: boxes.map(b => Math.round(r(b).top - r(boxes[0]).top)), off: out, wide: v.scrollWidth - v.clientWidth }; }"""
    def low(w, hh): pg.set_viewport_size({'width': w, 'height': hh}); pg.wait_for_timeout(200); return ev(LOW)
    pg.click('#atkReview'); pg.wait_for_timeout(120); got = low(1000, 700)
    ok('at 1,000 by 700 the boxes leave four tasks in view, Analyze\'s over the other two', got['tasks'] >= 4 and got['foot'] < 1 / 3 and got['tops'][0] < got['tops'][1] == got['tops'][2] and not got['off'], got)
    pg.screenshot(path=str(SHOTS / 'test190_narrow.png'))
    pg.focus('#atkAnalyze'); went = []
    for _ in range(9): went.append(ev("() => { const r = document.activeElement.getBoundingClientRect(), b = document.activeElement.closest('.atk-box'); return b ? [[...document.querySelectorAll('.atk-box')].indexOf(b), Math.round((r.top + r.bottom) / 2 / 20), Math.round(r.left)] : null; }")); pg.keyboard.press('Tab')
    ok('Tab goes through them as they read, box by box, line by line', all(went) and went == sorted(went), went)
    ev("() => { document.querySelector('#atkGo .atk-num').textContent = '20'; }"); pg.wait_for_timeout(60); long = ev(LOW)
    ok('the longest Attack takes no more room', long['foot'] == got['foot'] and not long['off'], long)
    sizes = {w: low(w, 700) for w in (985, 945, 900, 850, 800)}
    ok('narrower still, nothing is cut, over another, or off its box, and the tasks keep half the panel', all(not x['off'] and x['wide'] <= 0 and x['foot'] <= .52 for x in sizes.values()), sizes)
    wide = low(1440, 1000); ok('at a normal size the three stand side by side', len(set(wide['tops'])) == 1 and not wide['off'], wide)
    pg.click('#atkReview'); pg.wait_for_timeout(120)

    # ---------- what goes to T3 ----------
    pg.screenshot(path=str(SHOTS / 'test190_foot.png'))
    pg.click('#atkAnalyze'); until(pg, lambda: len(files('^t3/send-')) == 1, 4000); s = files('^t3/send-')[0]
    ok('the analysis runs on Analyze\'s pick', (s.get('model'), s.get('effort')) == ('claude-opus-5-6', 'max'), {k: v for k, v in s.items() if k != 'message'})
    ok('while Claude reads, only Cancel is left in the foot\'s boxes', ev("() => [...document.querySelectorAll('.atk-foot button')].filter(b => !b.closest('[inert]')).map(b => b.id).join()") == 'atkAnalyze')
    pg.wait_for_timeout(700); pg.click('#atkAnalyze'); pg.wait_for_timeout(300)
    ev(f"() => Attack._test.pick('{gp}', ['{ids[T1]}', '{ids[T2]}'])"); pg.wait_for_timeout(150)
    pg.click('#atkGo'); until(pg, lambda: any(f.get('kind') == 't3-attack' for f in files('^t3/attack-[^/]*$')), 4000)
    d = [f for f in files('^t3/attack-[^/]*$') if f.get('kind') == 't3-attack'][-1]
    ok('the attack runs on its own, the task with one of its own on that', (d['model'], d['effort']) == ('claude-sonnet-5-6', 'medium') and [(t.get('model'), t.get('effort')) for t in d['tasks']] == [('claude-sonnet-5-6', 'high'), (None, None)], {k: v for k, v in d.items() if k != 'tasks'})

    # ---------- more tasks, on a model picked for them ----------
    ev("(d) => { window.__sub.delete('t3/attack-' + d.id + '.json'); window.__subput('t3/answer-' + d.id + '.json', { app: 'nullovation-city', kind: 't3-answer', version: 1, id: d.id, ok: true, env: 'env-1', tasks: d.tasks.map((t, i) => ({ key: t.key, ok: true, thread: 'mcp:n' + i, branch: t.branch })) }); }", d)
    ev("() => window.dispatchEvent(new Event('focus'))"); pg.wait_for_timeout(1500)
    run = {'id': d['attack'], 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': ev('() => Date.now()'), 'state': 'running', 'env': 'env-1', 'line': [], 'merge': {}, 'finish': {}, 'on': {'model': 'claude-sonnet-5-6', 'effort': 'medium'},
           'tasks': [{'key': t['key'], 'title': t['title'], 'branch': t['branch'], 'kind': 'build', 'thread': f'mcp:n{i}', 'state': 'working', 'since': ev('() => Date.now()'), 'on': {'model': 'claude-sonnet-5-6', 'effort': 'high' if not i else 'medium'}} for i, t in enumerate(d['tasks'])]}
    watch([run]); ev("() => Attack.open()"); pg.wait_for_timeout(200)
    rows = ev("() => [...document.querySelectorAll('.atk-row .atk-agent')].map(b => { const r = b.getBoundingClientRect(); return [b.querySelector('.bt-at').dataset.bot, r.width, r.height]; })")
    ok('at work, every row has the same bot button, of one size', len(rows) >= 2 and len({tuple(r[1:]) for r in rows}) == 1 and rows[0][0] == 'sonnet', rows)
    pg.click('[data-key="add"]'); pg.wait_for_timeout(200); pg.check(f'.atk-task[data-id="{ids[T3t]}"] input.cb'); pg.wait_for_timeout(120)
    ok('what you add runs as the attack does, until another is picked', bot_words(pg, '[data-key="ag-add"]') == 'Sonnet 5.6, Medium' == bot_words(pg, f'[data-key="ag-{ids[T3t]}"]'), bot_words(pg, '[data-key="ag-add"]'))
    pg.click('[data-key="ag-add"]'); pg.wait_for_timeout(100); pg.click('.atk-agents [data-agent="claude-opus-5-6"]'); pg.click('.atk-agents [data-effort="high"]'); pg.wait_for_timeout(120)
    ok('picked beside Add, the tasks you add say it', bot_words(pg, '[data-key="ag-add"]') == 'Opus 5.6, High' == bot_words(pg, f'[data-key="ag-{ids[T3t]}"]'), bot_words(pg, f'[data-key="ag-{ids[T3t]}"]'))
    ok('it is kept with the building, read back with care', ev(f"() => {{ const q = readAttackPlan(JSON.parse(JSON.stringify(getProject('{gp}')))).attackPlan, bad = readAttackPlan({{ attackPlan: {{ adder: {{ model: 'claude-opus-5-6' }} }} }}); return [q.adder.model, q.adder.to === getProject('{gp}').attacks.at(-1).id, !!(bad.attackPlan || {{}}).adder]; }}") == ['claude-opus-5-6', True, False])
    pg.screenshot(path=str(SHOTS / 'test190_add.png'))
    got = low(1000, 700); ok('adding on a narrow window, Extra review and Add side by side, as low', got['foot'] < 1 / 3 and len(got['tops']) == 2 and len(set(got['tops'])) == 1 and not got['off'], got)
    pg.screenshot(path=str(SHOTS / 'test190_add_narrow.png')); pg.set_viewport_size({'width': 1440, 'height': 1000}); pg.wait_for_timeout(150)
    n = len(files('^t3/attack-[^/]*$')); pg.click('#atkGo'); until(pg, lambda: any(f.get('kind') == 't3-attack' and f['id'] != d['id'] for f in files('^t3/attack-[^/]*$')), 4000)
    g = [f for f in files('^t3/attack-[^/]*$') if f.get('kind') == 't3-attack'][-1]
    ok('and it goes with each of them', g['attack'] == d['attack'] and [(t['title'], t.get('model'), t.get('effort')) for t in g['tasks']] == [(T3t, 'claude-opus-5-6', 'high')], [(t['title'], t.get('model')) for t in g['tasks']])

    # ---------- an attack on T3's default: what each conversation really runs on ----------
    lit = lambda sel: ev("s => { const b = document.querySelector(s + ' .bt-bars'); return b ? [...b.querySelectorAll('rect')].filter(r => r.getAttribute('fill') !== '#4B4268').length : null; }", sel)
    chip = lambda k: f'[data-key="ag-run:{k}"]'
    k0, k1 = [t['key'] for t in d['tasks']]
    plain = {k: v for k, v in run.items() if k != 'on'}; plain['tasks'] = [{k: v for k, v in t.items() if k != 'on'} for t in run['tasks']]; plain['merge'] = {'thread': 'mcp:m', 'state': 'working'}
    th = lambda i, model='claude-opus-5-6', **kw: {'id': i, 'env': 'env-1', 'title': 'x', 'status': 'running', 'folder': FOLDER, 'model': model, 'account': 'claudeAgent', 'updated': ev('() => Date.now()'), 'created': ev('() => Date.now()'), **kw}
    ev(f"() => {{ for (const t of getProject('{gp}').todos) delete t.threads; }}")
    watch([plain], threads=[th('mcp:n0'), th('mcp:n1'), th('mcp:m')]); ev("() => Attack.open()"); pg.wait_for_timeout(200)
    got = {k: (bot_words(pg, chip(k)), lit(chip(k))) for k in (k0, k1, 'merge')}
    ok('on T3\'s default, every row and the merges show the default\'s effort', set(got.values()) == {('Opus 5.6, Extra high', 4)}, got)
    pg.screenshot(path=str(SHOTS / 'test190_default_run.png'))
    watch([plain], threads=[th('mcp:n0', on={'model': 'claude-opus-5-6', 'effort': 'medium'}), th('mcp:n1', on={'model': 'claude-opus-5-6', 'effort': 'max', 'ultracode': True}), th('mcp:m', on={'model': 'claude-opus-5-6'})])
    got = {k: (bot_words(pg, chip(k)), lit(chip(k))) for k in (k0, k1, 'merge')}
    ok('once T3 says what each runs on, they show that, and one with no effort named its model\'s own', got == {k0: ('Opus 5.6, Medium', 2), k1: ('Opus 5.6, Max, Ultracode', 5), 'merge': ('Opus 5.6, High', 3)}, got)
    pg.click(chip(k0)); pg.wait_for_timeout(120)
    ok('its list marks that effort', ev("() => [...document.querySelectorAll('.atk-agents [data-effort].on')].map(b => b.dataset.effort).join()") == 'medium'); pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
    watch([plain], threads=[th('mcp:n0', 'claude-sonnet-5-6'), th('mcp:n1'), th('mcp:m')])
    ok('on another model than the default\'s, with nobody\'s word, no effort is made up', (bot_words(pg, chip(k0)), lit(chip(k0))) == ('Sonnet 5.6', 0), bot_words(pg, chip(k0)))
    watch([], defaults={'global': {'provider': 'claudeAgent', 'model': 'claude-opus-5-6'}, 'projects': []})
    ok('a T3 default with no effort named shows its model\'s own', ev("() => T3.pickOf(null, '').x") == {'model': 'claude-opus-5-6', 'effort': 'high', 'code': False}, ev("() => T3.pickOf(null, '').x"))
    watch()

    # ---------- a task's conversation ----------
    ev(f"() => {{ Attack.close(); getProject('{gp}').todos.find(t => t.id === '{ids[T4]}').threads = [{{ id: 'mcp:z', env: 'env-1', agent: 'Fable 5.2', effort: 'high', kind: 'build', title: 'x', at: Date.now(), last: Date.now() }}]; FullView.openTask('{gp}', '{ids[T4]}'); }}"); pg.wait_for_timeout(500)
    ok('a task\'s conversation wears the bot of its model, unframed, before its words', ev("() => { const w = document.querySelector('.t3-thread-where'); return [w.firstElementChild.dataset.bot, !w.querySelector('.bt-chip'), w.textContent.includes('Fable 5.2')]; }") == ['fable', True, True])
    pg.locator('.t3-thread-where').first.scroll_into_view_if_needed(); pg.screenshot(path=str(SHOTS / 'test190_thread.png'))
    linked = ev(f"""async () => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === '{ids[T4]}'); delete t.threads;
      window.__subput('t3/watch.json', {{ ...JSON.parse(window.__sub.get('t3/watch.json').text), at: Date.now(), threads: [{json.dumps(th('mcp:q', on={'model': 'claude-opus-5-6', 'effort': 'low'}))}] }}); await T3.readWatch();
      T3.link(p, t, T3.watchedThread('mcp:q')); return [t.threads[0].agent, t.threads[0].effort]; }}""")
    ok('one linked by hand keeps its effort with its model, for when T3 no longer lists it', linked == ['Opus 5.6', 'low'], linked)
    ev(f"() => {{ delete getProject('{gp}').todos.find(t => t.id === '{ids[T4]}').threads[0].effort; }}"); watch([], threads=[th('mcp:q', on={'model': 'claude-opus-5-6', 'effort': 'medium'})])
    kept = ev(f"() => getProject('{gp}').todos.find(t => t.id === '{ids[T4]}').threads[0].effort")
    ok('and one kept with none gets it once the watcher says it', kept == 'medium', kept)

    print('no console errors' if not errors else 'CONSOLE: ' + repr(errors[:5]))
    ok('no console errors', not errors, errors[:5])
    b.close()
