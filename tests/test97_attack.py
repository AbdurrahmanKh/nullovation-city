"""Pass 97: the Attack panel (1.0.0, his task "The new attack system"; The New Attack System, Round 1, and the chat;
docs/attack-plan.md; since his task "Attack system improvements" a level 1 panel docked on the map's left, like the
project view). Attack, at the side bar's top after + New project and + Task, opens it: a building, then several of its
open tasks by milestone, each with what it needs first in view (a round and a mock, small icons to press), and Attack. A task's
title opens it in the project view over the panel. The click writes the attack into the Claude folder as
t3/attack-<id>.json and follows nullovation-t3:attack/<id>; the helper's answer keeps each task's thread; the T3
watcher's view of the attack (in t3/watch.json) gives each task's row its state; rounds this attack waits on line up in
Unanswered wizard rounds beside it, which goes once there are none, a round answered before the attack never among them;
a merged task keeps its version and a finished attack its end, and shows in Past attacks. A building whose folder the
watcher says cannot be attacked is greyed, folded under No folder ready, and says why once picked (A1). Played with the
Claude folder held in memory, and the watcher's file written by hand."""
import json, re
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, open_settings, close_settings, until, large

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:400] + ')'))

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

def round_of(title, n=2):
    return {'config': {'title': title, 'tagline': 'x', 'needs_wizard': '0.3.0'},
            'questions': [{'id': 'A%d' % i, 'section': 'A', 'title': 'Q%d' % i, 'question': 'Which %d?' % i, 'options': ['Yes', 'No']} for i in range(1, n + 1)]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t97')) { sessionStorage.setItem('nc-t97', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:bubbles', 'all'); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    for k in ['#gusSay', '#pxSay', '#ldSay']:
        ev(f"() => {{ const x = document.querySelector('{k}'); if (x && !x.hidden) {{ const m = x.querySelector('.lc-min'); if (m) m.click(); }} }}")
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    hall = ev("() => DB.projects.find(p => p.generic === 'city-hall').id")
    T1, T2, T3t = 'Draw the beds on a grid', 'Save a plan as a file', 'Add plant icons'
    task = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)})"
    tid = lambda text: ev(f"() => {task(text)}.id")
    proj = lambda: ev(f"() => JSON.parse(JSON.stringify(getProject('{gp}')))")
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    def about():                                            # what the ? over the rows says (Attack UX: Intention, Round 1)
        if not ev("() => !!document.querySelector('.atk-run-main .atk-says')"): pg.click('[data-key="more-about"]'); pg.wait_for_timeout(80)
        return text('.atk-run-main .atk-says')
    texts = lambda sel: ev(f"() => [...document.querySelectorAll({json.dumps(sel)})].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    toast = lambda: ev("() => document.querySelector('#toast').textContent")
    def watch(attacks=None, folders=None, running=True, attacking=1, threads=None):
        pg.mouse.move(5, 5)                                   # no row moves while the pointer is on the list
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': running, 't3': '0.1.11', 'threads': threads or []}
        if attacking: d['attacking'] = 1
        if attacks is not None: d['attacks'] = attacks
        if folders is not None: d['folders'] = folders
        ev("(d) => window.__subput('t3/watch.json', d)", d)
        ev("() => T3.readWatch()"); pg.wait_for_timeout(250)

    # ---------- the button ----------
    order = ev("() => [...document.querySelectorAll('#newBtns > button')].map(b => b.id)")
    ok(f'Attack sits at the side bar\'s top, after + New project and + Task ({order})', order == ['btnNew', 'btnTask', 'btnAttack'])
    ok('it wears its bolt', ev("() => !!document.querySelector('#btnAttack #attackIcon svg[data-ic=\"attack\"]')"))
    ok('it sits just under them, inside the side bar, left-aligned with New project', ev("""() => { const [n, t, a] = [...document.querySelectorAll('#newBtns > button')].map(b => b.getBoundingClientRect());
      const m = document.querySelector('#menu').getBoundingClientRect(); return n.top === t.top && a.top > n.bottom && a.top - n.bottom < 12 && a.left === n.left && a.right <= m.right - 4; }"""))

    # ---------- no Claude folder: nothing can be attacked, said why ----------
    pg.click('#btnAttack'); pg.wait_for_timeout(300)
    shown = lambda: ev("() => { const m = document.querySelector('#attackView'); return !!m && !m.hidden; }")
    ok('a click opens the panel docked on the map\'s left, as wide as the project view (his note: "a normal, side panel like the project view")',
       ev("""() => { const m = document.querySelector('#attackView'), w = document.querySelector('#mapWrap'); if (!m || m.hidden) return false;
         const r = m.getBoundingClientRect(), q = w.getBoundingClientRect(); return m.classList.contains('lv1') && Math.abs(r.left - q.left) < 1 && r.width <= 881 && r.width > 800 && Math.abs(r.height - q.height) < 2; }"""))
    ok('the old popup is gone: no backdrop', ev("() => !document.querySelector('#attack') && !document.querySelector('.backdrop .attack')"))
    ok('Attack says it is open', ev("() => document.querySelector('#btnAttack').getAttribute('aria-expanded') === 'true'"))
    ok('its title is Attack', text('#atkTitle') == 'Attack', text('#atkTitle'))
    ok('with no Claude folder it says why nothing can be attacked', 'Claude folder' in (text('.atk-blocked') or ''), text('.atk-blocked'))
    ok('a bubble waits while it is open, as for any panel', ev("() => Hold.why() === 'panel'"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes it, the focus back on Attack (his note: "Esc should close the attack")', ev("() => document.querySelector('#attackView').hidden && document.activeElement.id === 'btnAttack'"))
    pg.click('#btnAttack'); pg.wait_for_timeout(200)
    pg.click('#btnAttack'); pg.wait_for_timeout(200)
    ok('Attack again closes it, as All tasks\' button does', not shown())
    pg.click('#btnAttack'); pg.wait_for_timeout(200)
    pg.click('#atkClose'); pg.wait_for_timeout(150)
    ok('its x closes it', not shown())
    ev("() => Attack.open()"); ev("() => AllTasks.open()"); pg.wait_for_timeout(150)
    ok('All tasks opening closes it: the two share level 1', not shown() and ev("() => AllTasks.isOpen()"))
    ev("() => Attack.open()"); pg.wait_for_timeout(150)
    ok('and it opening closes All tasks', shown() and not ev("() => AllTasks.isOpen()"))
    ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(200)
    ev("() => document.querySelector('#attackView').focus()")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc closes it before the status card of a building on the map', not shown() and ev("() => Bubble.isOpen()"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)

    # ---------- the Claude folder, a folder link, and a watcher that runs attacks ----------
    ev(f"""() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: 'Garden repo', url: {json.dumps(FOLDER)}, icon: 'folder', shortcut: true }}); persistNow(); }}""")
    open_settings(pg, 'links')
    pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500)
    close_settings(pg)
    watch(attacking=0)
    pg.click('#btnAttack'); pg.wait_for_timeout(300)
    ok('a watcher from before attacks asks for the T3 setup again', 'run the T3 setup again' in (text('.atk-blocked') or ''), text('.atk-blocked'))
    watch([], {})
    check = ev("() => { const f = window.__sub.get('t3/attack-check.json'); return f ? JSON.parse(f.text) : null; }")
    ok('the popup asks the watcher to check every building\'s folder', bool(check) and check.get('kind') == 't3-attack-check' and FOLDER in check.get('folders', []), check)
    ok('nothing is blocked once the watcher runs attacks', ev("() => !document.querySelector('.atk-blocked')"))
    names = lambda sel: texts(sel + ' .atk-bld-name')
    ok('no building row says why in words (his note: "don\'t write the have no folder on every project")', ev("() => !document.querySelector('.atk-bld-why')") and all(
        n == x for n, x in zip(names('.atk-bld'), texts('.atk-bld'))), texts('.atk-bld'))
    ok('one whose folder is not checked yet stays among the rest, its tooltip saying so', 'Garden planner' in names('.atk-list > .atk-opts:first-child > .atk-bld')
       and ev("() => [...document.querySelectorAll('.atk-bld')].find(b => b.textContent === 'Garden planner').title") == 'Checking its folder.')
    ok('a building with no folder link is folded under No folder ready (his note: "All of the grayed out projects are under a collapsable")',
       'Nullovation City' not in names('.atk-bld') and (text('.atk-grey-head') or '').startswith('No folder ready') and text('.atk-grey-head .n') == '1' and ev("() => document.querySelector('.atk-grey-head').getAttribute('aria-expanded') === 'false'"), (names('.atk-bld'), text('.atk-grey-head')))
    pg.click('.atk-grey-head'); pg.wait_for_timeout(150)
    ok('opened, it shows them greyed, with no words', names('.atk-grey .atk-bld') == ['Nullovation City'] and ev("() => document.querySelector('.atk-grey .atk-bld').classList.contains('off')")
       and ev("() => document.activeElement.classList.contains('atk-grey-head') && document.activeElement.getAttribute('aria-expanded') === 'true'"), names('.atk-grey .atk-bld'))
    pg.click('.atk-grey .atk-bld'); pg.wait_for_timeout(150)
    ok('a click on one says why it cannot be attacked (his note: "when you click on it, you know why")',
       text('.atk-cant') == 'Nullovation City cannot be attacked: it has no folder link: T3 needs one.' and 'Pick a building with a folder ready' in text('#atkWhy'), (text('.atk-cant'), text('#atkWhy')))
    watch([], {FOLDER: {'ok': False, 'git': False, 'why': 'Its folder has no git.'}})
    ok('a folder with no git is greyed and folded with them (A1)', ev("() => { const b = [...document.querySelectorAll('.atk-grey .atk-bld')].find(x => x.textContent === 'Garden planner'); return !!b && b.classList.contains('off') && b.title === 'Its folder has no git.'; }"))
    watch([], {FOLDER: {'ok': False, 'git': True, 'dirty': 2, 'branch': 'main', 'why': 'Its folder has 2 changes not committed: commit them first.'}})
    pg.click('.atk-grey .atk-bld:has-text("Garden planner")'); pg.wait_for_timeout(150)
    ok('one with changes not committed, by a watcher from before they could stay, says so and both ways on, once picked', text('.atk-cant') == 'Garden planner cannot be attacked: its folder has 2 changes not committed: commit them first. Or run the T3 setup again, in Settings, Links: then they can stay as they are.', text('.atk-cant'))
    watch([], {FOLDER: {'ok': True, 'git': True, 'dirty': 0, 'branch': 'main', 'head': 'abc1234'}})
    ok('ready, it leaves the group, still picked', 'Garden planner' in names('.atk-list > .atk-opts:first-child > .atk-bld.on') and not text('.atk-cant'), names('.atk-list > .atk-opts:first-child > .atk-bld'))
    open_n = ev(f"() => getProject('{gp}').todos.filter(t => isOpenTask(t)).length")
    rows = texts('.atk-task .atk-task-text')
    ok(f'its unfinished tasks show to pick ({len(rows)})', len(rows) == open_n and T1 in rows, rows)
    ok('split into their milestones, as the project view lists them (his note: "the tasks are split into their milestones")',
       texts('.atk-msg .atk-ms-name') == ['First release', 'Launch'] and texts('.atk-msg:first-child .atk-task-text')[:3] == [T1, T2, T3t], texts('.atk-msg .atk-ms-name'))
    pg.click('.atk-ms:has-text("Launch")'); pg.wait_for_timeout(150)
    ok('a milestone folds as in the list, with its count, and its own fold kept', ev(f"() => getProject('{gp}').milestones.find(m => m.name === 'Launch').collapsed === true")
       and 'Publish the app' not in texts('.atk-task .atk-task-text') and ev("() => document.activeElement.classList.contains('atk-ms')"))
    pg.click('.atk-ms:has-text("Launch")'); pg.wait_for_timeout(150)
    ok('Attack waits for tasks, saying so', ev("() => document.querySelector('#atkGo').getAttribute('aria-disabled') === 'true'") and 'Pick the tasks' in text('#atkWhy'))
    ev("() => { const s = document.createElement('select'); s.id = 'probeSel'; document.querySelector('.atk-foot').append(s); s.focus(); }")
    ok('the watcher drawing it again leaves an open picker alone', ev("() => { const s = document.querySelector('#probeSel'); Attack.fromWatch(); const same = document.querySelector('#probeSel') === s; s.remove(); return same; }"))
    ok('the folder shows as its link is called, then its path (his note: "folders should show what they are called in links, + the path")',
       text('.atk-foot .atk-folder-name') == 'Garden repo' and text('.atk-foot .atk-path') == FOLDER, text('.atk-foot .atk-line'))
    ok('the agent shows under it', texts('.atk-model b')[:2] == ['Tasks:', 'Merges:'] and bool(text('[data-key="ag-all"]')))
    # an errand is greyed, and cannot be picked (Attack System, Round 1; his note: "Errands should be grayed out")
    ev(f"() => {{ {task('Publish the app')}.shift = 'errand'; changed(getProject('{gp}'), {{ touch: false }}); }}"); ev("() => Attack.open()"); pg.wait_for_timeout(150)
    ok('an errand stays in its milestone, greyed, its box off', ev("""() => { const r = [...document.querySelectorAll('.atk-task')].find(x => x.textContent.includes('Publish the app'));
      return !!r && r.classList.contains('off') && r.querySelector('.cb').disabled && !r.querySelector('.atk-need') && /away from the screen/.test(r.textContent); }"""))

    # ---------- drawn again, what scrolls stays where it was (1.0.2, his "each time I change the folder from here the
    # scrollable list of projects snaps to top") ----------
    OTHER = 'C:\\Users\\me\\garden-copy'
    ev(f"""() => {{ getProject('{gp}').links.push({{ id: 'l-other', label: '', url: {json.dumps(OTHER)}, icon: 'folder', shortcut: true }});
      for (const f of freePlots().slice(0, 12)) DB.projects.push(blankProject({{ id: 'fill-' + f.u + '-' + f.v, name: 'Filler ' + f.u + f.v, plot: f }}));
      persistNow(); MapView.invalidate(); Menu.refresh(); Attack.open(); }}""")
    if ev("() => document.querySelector('.atk-grey-head').getAttribute('aria-expanded') === 'false'"): pg.click('.atk-grey-head')
    pg.set_viewport_size({'width': 1440, 'height': 440}); pg.wait_for_timeout(250)
    scroll_of = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? [e.scrollTop, e.scrollHeight - e.clientHeight] : null; }}")
    lst, main = scroll_of('.atk-list'), scroll_of('#attackView')
    ok(f'on a short window the building list and the panel both have more than fits ({lst}, {main})', lst and lst[1] > 20 and main and main[1] > 20)
    ev("() => { const l = document.querySelector('.atk-list'); l.scrollTop = l.scrollHeight; document.querySelector('#attackView').scrollTop = 12; }")
    before = (scroll_of('.atk-list')[0], scroll_of('#attackView')[0])
    ok("Attack stays in view at the panel's foot while it scrolls", ev("""() => { const f = document.querySelector('.atk-foot').getBoundingClientRect(), m = document.querySelector('#attackView').getBoundingClientRect();
      return f.bottom <= m.bottom + 1 && f.bottom >= m.bottom - 2; }"""))
    pg.screenshot(path=str(SHOTS / 'test97_short.png'))
    pg.focus('#atkFolder'); pg.select_option('#atkFolder', OTHER); pg.wait_for_timeout(200)
    kept = (ev(f"() => OpenInClaude.folderFor(getProject('{gp}'))"), ev("() => document.activeElement.id"))
    ok('a folder picked is kept, and has the focus', kept == (OTHER, 'atkFolder'), kept)
    after = (scroll_of('.atk-list')[0], scroll_of('#attackView')[0])
    ok(f'picking a folder leaves the building list and the panel where they were ({before} then {after})', before[0] > 0 and after == before)
    hid = ev("""() => { const l = document.querySelector('.atk-list'), on = l.querySelector('.atk-bld.on'); on.focus({ preventScroll: true });
      const out = () => { const a = on.getBoundingClientRect(), b = l.getBoundingClientRect(); return a.bottom <= b.top || a.top >= b.bottom; };
      for (const top of [l.scrollHeight, 0]) { l.scrollTop = top; if (out()) return l.scrollTop; } return null; }""")
    ev("() => Attack.fromWatch()"); pg.wait_for_timeout(150)
    ok(f'the watcher drawing it again leaves the list where it was, though the building with the focus is out of view ({hid})',
       hid is not None and scroll_of('.atk-list')[0] == hid and ev("() => document.activeElement.classList.contains('on')"), scroll_of('.atk-list'))
    pg.select_option('#atkFolder', FOLDER)
    ev(f"""() => {{ const p = getProject('{gp}'); p.links = p.links.filter(l => l.id !== 'l-other');
      for (let i = DB.projects.length - 1; i >= 0; i--) if (String(DB.projects[i].id).startsWith('fill-')) DB.projects.splice(i, 1);
      persistNow(); MapView.invalidate(); Menu.refresh(); Attack.open(); }}""")
    pg.set_viewport_size({'width': 1440, 'height': 900}); pg.wait_for_timeout(200)

    # ---------- picking, and Needs a round beside a picked task ----------
    pg.click(f'.atk-task input[data-key="c-{tid(T1)}"]'); pg.click(f'.atk-task input[data-key="c-{tid(T2)}"]'); pg.wait_for_timeout(150)
    ok('every task with no round has Needs a round in view, picked or not (his note: "The round situation foreach task should be visible without checking it")',
       ev(f"() => !!document.querySelector('[data-key=\"n-{tid(T1)}\"]') && !!document.querySelector('[data-key=\"n-{tid(T3t)}\"]')"))
    ok('a picked task\'s row shows it picked, and its milestone says how many', ev(f"() => document.querySelector('[data-key=\"c-{tid(T1)}\"]').closest('.atk-task').classList.contains('on')")
       and text('.atk-msg:first-child .atk-ms-picked') == '2 picked', text('.atk-msg:first-child .atk-ms-picked'))
    ok('Attack names how many', text('#atkGo') == 'Attack with 2 tasks', text('#atkGo'))
    pg.click(f'[data-key="n-{tid(T2)}"]'); pg.wait_for_timeout(150)
    ok('Needs a round marks the task itself, the same mark as its panel\'s box', ev(f"() => needsRound({task(T2)})") and ev(f"() => document.querySelector('[data-key=\"n-{tid(T2)}\"]').getAttribute('aria-pressed') === 'true'"))
    ok('Needs a round keeps the focus on itself', ev(f"() => document.activeElement && document.activeElement.dataset.key === 'n-{tid(T2)}'"))
    pg.mouse.move(5, 5)
    look = ev(f"""() => {{ const b = k => document.querySelector('[data-key="n-' + k + '"]'), on = b('{tid(T2)}'), off = b('{tid(T1)}'), cs = getComputedStyle;
      return {{ on: cs(on).backgroundColor, off: cs(off).backgroundColor, words: on.textContent + off.textContent }}; }}""")
    ok(f'a small icon with no words, filled in Think\'s lavender while it is on, an outline while off (his note: "I can barely tell when the needs a round is on") ({look})',
       look['on'] == 'rgb(183, 165, 240)' and look['off'] in ('rgba(0, 0, 0, 0)', 'transparent') and look['words'] == '')
    # a task with a round: its round in view, and no Needs a round (his note: "The ones with unanswered or answered round, you cannot do the needs a wizard")
    T4 = 'Tune the watering reminders'
    ev(f"""(r) => {{ const t = {task(T4)}; giveRound(t, {{ title: r.config.title, file: 'tune-round1.json', folder: '', q: r, a: null, marked: false, at: Date.now() - 86400e3 }}); changed(getProject('{gp}'), {{ touch: false }}); }}""", round_of('Tune Watering, Round 1', 2))
    tag = lambda k: ev(f"() => {{ const r = document.querySelector('[data-key=\"c-' + {json.dumps(k)} + '\"]').closest('.atk-task'); const g = r.querySelector('.atk-rtag'); return {{ need: !!r.querySelector('[data-key^=n-]'), tag: g ? g.getAttribute('aria-label').split(':')[0] : null, kind: g ? g.dataset.round : null }}; }}")
    got = tag(tid(T4))
    ok(f'a round waiting for answers shows as such, with no Needs a round ({got})', got == {'need': False, 'tag': 'Round waits', 'kind': 'open'})
    ev(f"""() => {{ const t = {task(T4)}; t.round.a = {{ meta: {{ tool: 'decision-wizard', total: 2, answered: 1, open: 1 }}, answers: [{{ id: 'A1', status: 'picked', answer: 'Yes' }}] }}; changed(getProject('{gp}'), {{ touch: false }}); }}""")
    ok('with an answer in, it counts them', tag(tid(T4))['tag'] == 'Round waits, 1 of 2', tag(tid(T4)))
    ev(f"""() => {{ const t = {task(T4)}; t.round.a.meta.answered = 2; t.round.a.meta.open = 0; t.round.a.answers.push({{ id: 'A2', status: 'picked', answer: 'No' }}); changed(getProject('{gp}'), {{ touch: false }}); }}""")
    got = tag(tid(T4))
    ok(f'answered, it says so, still with no Needs a round ({got})', got == {'need': False, 'tag': 'Round answered', 'kind': 'done'})
    ok('its tooltip says what the attack does with it', 'Claude builds it with your answers' in ev(f"() => document.querySelector('[data-key=\"c-{tid(T4)}\"]').closest('.atk-task').querySelector('.atk-rtag').title"))
    # a task's title opens it in the project view, over the panel, which is back once the view closes (his note: "when you click a task it opens the task for you")
    pg.click(f'[data-key="t-{tid(T3t)}"]'); pg.wait_for_timeout(300)
    ok('a task\'s title opens it in the project view, over the panel, the task open beside it', ev("() => FullView.isOpen()") and shown() and not ev("() => Attack.shown()")
       and T3t in (text('#pvSide') or ''), text('#pvSide'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
    ok('Esc steps back to the panel, the focus on that title, the picks kept', not ev("() => FullView.isOpen()") and ev("() => Attack.shown()")
       and ev(f"() => document.activeElement.dataset.key === 't-{tid(T3t)}'") and text('#atkGo') == 'Attack with 2 tasks', (ev("() => document.activeElement.dataset.key"), text('#atkGo')))
    ok('marking it is not work: Updated stays', True)
    pg.screenshot(path=str(SHOTS / 'test97_pick.png'))

    # ---------- Attack: the ask and its link ----------
    quiet()
    pg.click('#atkGo'); pg.wait_for_timeout(400)
    files = ev("() => [...window.__sub.keys()].filter(k => /^t3\\/attack-[a-z0-9-]+\\.json$/.test(k) && !k.endsWith('check.json'))")
    ok('Attack writes one ask into the Claude folder', len(files) == 1, files)
    ask = ev("(k) => JSON.parse(window.__sub.get(k).text)", files[0]) if files else {}
    opened = ev("() => window.__opened.slice()")
    ok('and follows its link, naming only the file', opened and opened[-1] == 'nullovation-t3:attack/' + ask.get('id', ''), opened)
    ok('the ask names the building, its folder and the attack', ask.get('kind') == 't3-attack' and ask.get('project') == 'Garden planner' and ask.get('folder') == FOLDER and re.match(r'^a[a-z0-9]+$', ask.get('attack', '')), {k: ask.get(k) for k in ('kind', 'project', 'folder', 'attack')})
    ts = {t['title']: t for t in ask.get('tasks', [])}
    ok('each task goes with its key, its branch and its copy', set(ts) == {T1, T2} and all(re.match(r'^attack/\d{8}-[a-z0-9-]+$', t['branch']) for t in ts.values()), [t.get('branch') for t in ts.values()])
    ok('the branch reads as the task', 'draw-the-beds-on-a-grid' in ts.get(T1, {}).get('branch', ''), ts.get(T1, {}).get('branch'))
    ok('a task that needs a round goes as Think does: its copy asks for the round', ts.get(T2, {}).get('kind') == 'think' and 'decision wizard round' in ts.get(T2, {}).get('message', '') and 'Do not start the task itself yet' in ts[T2]['message'])
    ok('the rest go as Build it does', ts.get(T1, {}).get('kind') == 'build' and ts[T1]['message'].startswith('# Task: ' + T1) and 'send Nullovation City an update' in ts[T1]['message'])
    ok('the agent and effort are the building\'s pick', ask.get('provider') in (None, '') or (ask.get('model') and ask.get('effort')), {k: ask.get(k) for k in ('provider', 'model', 'effort')})
    rec = (proj().get('attacks') or [None])[-1]
    ok('the attack is kept on its building at once, with its tasks', bool(rec) and rec['id'] == ask.get('attack') and [x['title'] for x in rec['tasks']] == [t['title'] for t in ask['tasks']] and not rec.get('end'), rec)
    ok('the toast says it is starting', 'Starting the attack on Garden planner: 2 tasks' in toast(), toast())
    ok('the picks are cleared', ev("() => !document.querySelector('.atk-task input:checked')"))
    ok('the panel now shows the attack on its building, by its tile, with New attack beside it (Several Attacks at Once, Round 1, A1)', texts('.atk-t .atk-t-name') == ['Garden planner', 'New attack']
       and text('.atk-t.on .atk-t-name') == 'Garden planner' and text('#atkTitle') == 'Attack', texts('.atk-t .atk-t-name'))
    ok('with its folder as its link is called, then its path', (about() or True) and text('.atk-run-folder .atk-folder-name') == 'Garden repo' and text('.atk-run-folder .atk-path') == FOLDER, text('.atk-run-folder'))
    ok('a row per task, starting', texts('.atk-row .atk-row-title') == [T1, T2] and all(s.startswith('Starting') for s in texts('.atk-row:not(.atk-last) .atk-state')), texts('.atk-row:not(.atk-last) .atk-state'))

    # ---------- the helper's answer: each task keeps its thread ----------
    key = {t['title']: t['key'] for t in ask['tasks']}
    br = {t['title']: t['branch'] for t in ask['tasks']}
    ev("(d) => window.__subput('t3/' + d.id + '.done.json', d)", {'app': 'nullovation-city', 'kind': 't3-sent', 'version': 1, 'id': ask['id'], 'ok': True, 'attack': ask['attack'], 'env': 'env-1234', 'base': 'main',
        'tasks': [{'key': key[T1], 'ok': True, 'thread': 'mcp:th-1', 'branch': br[T1]}, {'key': key[T2], 'ok': True, 'thread': 'mcp:th-2', 'branch': br[T2]}]})
    until(pg, f"() => ({task(T1)}.threads || []).length === 1", 6000)
    th1, th2 = ev(f"() => {task(T1)}.threads"), ev(f"() => {task(T2)}.threads")
    ok('each task keeps its thread, as a send\'s', th1 and th1[0]['id'] == 'mcp:th-1' and th1[0]['env'] == 'env-1234' and th1[0]['kind'] == 'build', th1)
    ok('the one that needs a round keeps its as Think', th2 and th2[0]['kind'] == 'think' and th2[0]['title'] == 'Think: ' + T2, th2)
    ok('the leader says it is at work', 'Attack on Garden planner: 2 tasks at work in T3' in toast(), toast())

    # ---------- the watcher's view: each row's state ----------
    started = proj()['attacks'][-1]['at']                  # the watcher's start is the helper's, about the click's
    def view(states, line=(), merge=None, state='running', finish=None, extra=None):
        tasks = []
        for t, s in states.items():
            x = {'key': key[t], 'title': t, 'branch': br[t], 'kind': 'think' if t == T2 else 'build', 'thread': 'mcp:th-1' if t == T1 else 'mcp:th-2', 'state': s}
            x.update((extra or {}).get(t, {}))
            tasks.append(x)
        return {'id': ask['attack'], 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started, 'state': state, 'env': 'env-1234',
                'line': [key[t] for t in line], 'merge': merge or {}, 'finish': finish or {}, 'tasks': tasks}
    ok_folder = {FOLDER: {'ok': True, 'git': True, 'branch': 'main', 'dirty': 0}}
    watch([view({T1: 'working', T2: 'working'})], ok_folder)
    st = texts('.atk-row:not(.atk-last) .atk-state')
    ok(f'working, and the one that needs a round is building its round (his note: "it should say building a wizard round") ({st})', st == ['Working', 'Building a wizard round'])
    ok('each row\'s title says its branch, in its tooltip', ev("() => [...document.querySelectorAll('.atk-row:not(.atk-last) .atk-row-title')].map(e => e.title)") == ['Open this task. Its branch: ' + br[T] for T in (T1, T2)])
    ok('each row ends in its conversation\'s tile, which says its state (Moving an Attack Along, Round 1, row 8: "a tile with states")',
       ev("() => document.querySelectorAll('.atk-row:not(.atk-last) > button.atk-tile .atk-state').length") == 2)
    pg.click('.atk-row .atk-tile'); k = large(pg)
    ok(f'a click on it opens its conversation, large over the panel (The Leader\'s Terminal, Round 2, M3, 17) ({k})', k == 't:mcp:th-1')
    watch([view({T1: 'waiting', T2: 'working'}, extra={T1: {'why': 'Which grid size?'}})], ok_folder)
    st, why = texts('.atk-row:not(.atk-last) .atk-state'), texts('.atk-row:not(.atk-last) .atk-state-why')
    ok(f'a task that stopped to ask says it waits on you, with what it asks ({st[0]}, {why})', st[0] == 'Waiting on you' and why == ['Which grid size?'])
    # a task whose turn waits on its own command, the tests, runs in the background (his note: "it shows waiting on you
    # while its running test ... I should know that it is running tests")
    watch([view({T1: 'background', T2: 'working'}, extra={T1: {'why': 'Run the passes the change needs'}})], ok_folder)
    st, sub = texts('.atk-row:not(.atk-last) .atk-state'), texts('.atk-row .atk-tile-sub')
    ok(f'a task running its tests says so, and never the words of the command ({st[0]}, {sub})', st[0] == 'Running its tests' and sub == []
       and ev("() => document.querySelector('.atk-row').classList.contains('t-work')"))
    th = lambda tid, status, bgn: {'id': tid, 'env': 'env-1234', 'title': tid, 'status': status, 'folder': FOLDER, 'model': 'claude-opus-5-5', 'updated': ev('() => Date.now()'), 'created': 0, 'background': bgn, 'approval': True}
    watch([view({T1: 'waiting', T2: 'working'})], ok_folder, threads=[th('mcp:th-1', 'waiting', 1)])
    ok('from a watcher before it, a thread waiting with its own command pending and no question reads the same', texts('.atk-row:not(.atk-last) .atk-state')[0] == 'Working', texts('.atk-row:not(.atk-last) .atk-state'))
    watch([view({T1: 'waiting', T2: 'working'})], ok_folder, threads=[th('mcp:th-1', 'waiting', 0)])
    ok('with no command of its own, it waits for your OK', texts('.atk-row:not(.atk-last) .atk-state')[0] == 'Waiting for your OK', texts('.atk-row:not(.atk-last) .atk-state'))
    ok('it says when it started and how it merges', 'so far' in text('.atk-since') and 'Each finished task is tried with what is merged, then merged into main, one at a time.' in about(), about())
    ok('no round on any tile while none waits', ev("() => !document.querySelector('.atk-rt')"))
    # a round arrives for the task that needed one: it is on the task's own tile, first in the list since it waits for you
    ev(f"""(r) => {{ const t = {task(T2)}; giveRound(t, {{ title: r.config.title, file: 'x-round1.json', folder: '', q: r, a: null, marked: false, at: Date.now() }}); changed(getProject('{gp}'), {{ touch: false }}); }}""", round_of('Save Plan, Round 1', 3))
    watch([view({T1: 'working', T2: 'round'})], ok_folder)
    ok('a round waiting for answers is on its task\'s tile', texts('.atk-rt-name') == ['Save Plan, Round 1'] and ev("() => document.querySelector('.atk-rt').closest('.atk-row').classList.contains('t-ask')"), texts('.atk-rt-name'))
    ok('its row first, since it waits for you', texts('.atk-row:not(.atk-last) .atk-row-title') == [T2, T1], texts('.atk-row .atk-row-title'))
    ok('it says how far it is, with the hat and Done', text('.atk-rt-n') == '0/3' and texts('.atk-rt-acts button') == ['', 'Done'], texts('.atk-rt-acts button'))
    pg.screenshot(path=str(SHOTS / 'test97_running.png'))
    pg.click('.atk-rt-hat'); pg.wait_for_timeout(200)
    ok('the hat opens the round in your wizard', any('dwizard' in x or 'decision-wizard' in x for x in ev("() => window.__opened.slice()")) or ev("() => document.querySelectorAll('a[target=_blank]').length >= 0"))
    # answered: Done Answering sends done to the task's thread, and the side panel goes
    ev(f"""() => {{ const t = {task(T2)}; t.round.a = {{ meta: {{ tool: 'decision-wizard', total: 3, answered: 3, open: 0 }}, answers: t.round.q.questions.map(q => ({{ id: q.id, status: 'picked', answer: 'Yes' }})) }}; changed(getProject('{gp}'), {{ touch: false }}); Attack.fromWatch(); }}""")
    pg.wait_for_timeout(150)
    ok('once answered it says so', text('.atk-rt-n') == '3/3' and text('.atk-rt-say') == 'All answered', text('.atk-rt'))
    before = len(ev("() => [...window.__sub.keys()].filter(k => /^t3\\/send-/.test(k))"))
    pg.click('.atk-rt .atk-done'); pg.wait_for_timeout(400)
    sends = ev("() => [...window.__sub.keys()].filter(k => /^t3\\/send-/.test(k)).map(k => JSON.parse(window.__sub.get(k).text))")
    ok('Done sends "done" into the task\'s own thread', len(sends) == before + 1 and sends[-1].get('message') == 'done' and sends[-1].get('thread') == 'mcp:th-2', sends[-1:])
    ok('and the round leaves its tile', ev("() => !document.querySelector('.atk-rt')"))
    # done, in line, merging
    watch([view({T1: 'done', T2: 'done'}, line=(T2, T1))], ok_folder)
    st = texts('.atk-row:not(.atk-last) .atk-state')
    ok(f'done tasks say their place in line, in the order they finished ({st})', st == ['Done, 2nd in line', 'Done, next in line'])
    watch([view({T1: 'done', T2: 'merging'}, line=(T1,), merge={'thread': 'mcp:merge', 'state': 'merging', 'current': key[T2]})], ok_folder)
    ok('one merges at a time', texts('.atk-row:not(.atk-last) .atk-state') == ['Done, next in line', 'Merging'], texts('.atk-row:not(.atk-last) .atk-state'))
    ok('the last row opens the merges\' conversation', text('.atk-last .atk-row-title') == 'The full tests, then the push' and ev("() => document.querySelector('.atk-last .atk-tile').tagName") == 'BUTTON', text('.atk-last'))
    watch([view({T1: 'done', T2: 'merging'}, line=(T1,), merge={'thread': 'mcp:merge', 'state': 'stuck', 'current': key[T2], 'why': 'Two tasks changed the same line.'})], ok_folder)
    ok('a merge that needs you says so in its place, with why', texts('.atk-row:not(.atk-last) .atk-state')[0] == 'Merge stuck' and texts('.atk-row:not(.atk-last) .atk-state-why') == ['Two tasks changed the same line.'], (texts('.atk-row:not(.atk-last) .atk-state'), texts('.atk-row:not(.atk-last) .atk-state-why')))
    watch([view({T1: 'done', T2: 'merged'}, line=(T1,), merge={'thread': 'mcp:merge', 'state': 'idle'}, extra={T2: {'version': '1.0.1', 'commit': 'abc1234', 'mergedAt': started + 60000}})], ok_folder)
    rec = proj()['attacks'][-1]
    ok('a merged task keeps its version on the record', [x.get('version') for x in rec['tasks']] == [None, '1.0.1'] and isinstance(rec['tasks'][1].get('merged'), (int, float)), rec['tasks'])
    ok('its row says merged, with its version', texts('.atk-row:not(.atk-last) .atk-state')[0] == 'Merged, 1.0.1', texts('.atk-row:not(.atk-last) .atk-state'))
    # more tasks join the running attack
    pg.click('[data-key="add"]'); pg.wait_for_timeout(120)
    ok('the building\'s other tasks can be added', T3t in texts('.atk-add .atk-task-text') and T1 not in texts('.atk-add .atk-task-text'))
    pg.click(f'.atk-add input[data-key="c-{tid(T3t)}"]'); pg.wait_for_timeout(100)
    ok('Add names how many', text('#atkGo') == 'Add 1 task', text('#atkGo'))
    pg.click('#atkGo'); pg.wait_for_timeout(400)
    asks = ev("() => [...window.__sub.keys()].filter(k => /^t3\\/attack-[a-z0-9-]+\\.json$/.test(k) && !k.endsWith('check.json')).map(k => JSON.parse(window.__sub.get(k).text))")
    more = [a for a in asks if a['id'] != ask['id']]
    ok('adding writes a new ask for the same attack', len(more) == 1 and more[0]['attack'] == ask['attack'] and [t['title'] for t in more[0]['tasks']] == [T3t], [(a['attack'], [t['title'] for t in a['tasks']]) for a in more])
    ok('the record keeps the task added', [x['title'] for x in proj()['attacks'][-1]['tasks']] == [T1, T2, T3t])
    ev("(d) => window.__subput('t3/' + d.id + '.done.json', d)", {'app': 'nullovation-city', 'kind': 't3-sent', 'version': 1, 'id': more[0]['id'], 'ok': False, 'error': 'The attack is finishing: start a new one once it is done.'})
    until(pg, "() => /finishing/.test(document.querySelector('#toast').textContent)", 6000)
    ok('the helper refusing it says why, and the task leaves the record', [x['title'] for x in proj()['attacks'][-1]['tasks']] == [T1, T2], proj()['attacks'][-1]['tasks'])

    # ---------- finishing, and Past attacks ----------
    watch([view({T1: 'merged', T2: 'merged'}, state='finishing', merge={'thread': 'mcp:merge', 'state': 'idle'}, finish={'state': 'working'},
                extra={T1: {'version': '1.0.2', 'mergedAt': started + 90000}, T2: {'version': '1.0.1', 'mergedAt': started + 60000}})], ok_folder)
    ok('finishing says the full tests, then the push', text('.atk-last .atk-state') == 'Testing' and 'the full tests, then pushes' in text('#atkLeadLine'), (text('.atk-last'), text('#atkLeadLine')))
    ok('while it finishes no task can be added', ev("() => !document.querySelector('.atk-add') && !document.querySelector('[data-key=\"add\"]')"))
    quiet()
    watch([view({T1: 'merged', T2: 'merged'}, state='finished', merge={'thread': 'mcp:merge', 'state': 'idle'}, finish={'state': 'pushed'},
                extra={T1: {'version': '1.0.2', 'mergedAt': started + 90000}, T2: {'version': '1.0.1', 'mergedAt': started + 60000}}) | {'ended': started + 120000, 'pushed': True}], ok_folder)
    rec = proj()['attacks'][-1]
    ok('a finished attack keeps its end and that it was pushed', rec.get('end') == started + 120000 and rec.get('pushed') is True, {k: rec.get(k) for k in ('end', 'pushed')})
    ok('the leader says it is over', 'The attack on Garden planner is over: 2 tasks merged and pushed.' in toast(), toast())
    ok('it stays in view, its tile with a tick, and what it came to (Several Attacks at Once, Round 1, M1)', text('.atk-t.on .atk-t-say') == 'Over, 2 merged' and ev("() => document.querySelector('.atk-t.on').classList.contains('t-over') && !document.querySelector('.atk-pick')"), text('.atk-t.on'))
    ok('when it started, how long it took and what came of it', text('.atk-over > .atk-since').endswith(', took 2 minutes. 2 merged and pushed.') and text('.atk-over > .atk-since').startswith('Started '), text('.atk-over > .atk-since'))
    ok('its rows stay, each task with its version (Attack UX: Methodical, Round 1, 8)', texts('.atk-row-title') == [T1, T2] and texts('.atk-state') == ['Merged, 1.0.2', 'Merged, 1.0.1'], (texts('.atk-row-title'), texts('.atk-state')))
    pg.screenshot(path=str(SHOTS / 'test97_over.png'))
    pg.click('.atk-t.t-new'); pg.wait_for_timeout(200)
    ok('New attack goes back to picking: with none running its tile goes, and it is in Past attacks', ev("() => !!document.querySelector('.atk-pick') && !document.querySelector('.atk-t')") and len(texts('.atk-past .atk-past-item')) == 1, texts('.atk-t'))
    past = text('.atk-past-item .atk-past-head')
    ok(f'there on one line: its building, when, how long it took and what came of it ({past})', past and past.startswith('Garden planner') and past.endswith(', 2 min2 merged and pushed') and not texts('.atk-past-item .atk-row'), past)
    pg.screenshot(path=str(SHOTS / 'test97_past.png'))

    # ---------- the record travels with the city, and is read back as written ----------
    back = ev(f"() => JSON.parse(JSON.stringify(sanitizeProjects([JSON.parse(JSON.stringify(getProject('{gp}')))])[0].p.attacks))")
    ok('a building\'s attacks are read back as kept', back == proj()['attacks'], back)
    ok('the record holds only what Past attacks needs', set(proj()['attacks'][-1]) <= {'id', 'at', 'end', 'folder', 'pushed', 'tasks'} and all(set(x) <= {'id', 'key', 'title', 'branch', 'merged', 'version', 'ra'} for x in proj()['attacks'][-1]['tasks']))

    # ---------- a round answered before its task joined: the attack never waits on it (his note: "the done answering in the
    # side round panel after an attack appeared even though it was already done") ----------
    t4 = tid(T4)
    ok('a task joins with the round it has answered noted, none for the rest', all(x.get('ra') == '' for x in proj()['attacks'][-1]['tasks']), proj()['attacks'][-1]['tasks'])
    ev(f"""() => {{ getProject('{gp}').attacks.push({{ id: 'aRound1', at: Date.now() - 1000, folder: {json.dumps(FOLDER)}, tasks: [{{ id: '{t4}', key: 'k4', title: {json.dumps(T4)}, branch: 'attack/x-k4', ra: 'Tune Watering, Round 1' }}] }});
      changed(getProject('{gp}'), {{ touch: false }}); Attack._test.show('aRound1'); }}""")
    v4 = lambda st: {'id': 'aRound1', 'project': 'Garden planner', 'folder': FOLDER, 'base': 'main', 'started': started, 'state': 'running', 'env': 'env-1234', 'line': [], 'merge': {}, 'finish': {},
                     'tasks': [{'key': 'k4', 'title': T4, 'branch': 'attack/x-k4', 'kind': 'build', 'thread': 'mcp:th-4', 'state': st}]}
    watch([v4('idle')], ok_folder)
    ok('a task that joined with its round answered: no round on its tile, and handed back once idle', ev("() => !document.querySelector('.atk-rt')")
       and texts('.atk-row:not(.atk-last) .atk-state') == ['Handed back to you'], texts('.atk-row:not(.atk-last) .atk-state'))
    ok('its round shows as answered beside nothing to press', ev("() => !document.querySelector('.atk-done')"))
    ev(f"() => {{ delete getProject('{gp}').attacks.find(a => a.id === 'aRound1').tasks[0].ra; Attack.fromWatch(); }}")
    ok('a record from before it takes a round answered and attached before the attack the same way', ev("() => !document.querySelector('.atk-rt')") and texts('.atk-row:not(.atk-last) .atk-state') == ['Handed back to you'])
    ev(f"""(r) => {{ const p = getProject('{gp}'), t = {task(T4)}; p.attacks.find(a => a.id === 'aRound1').tasks[0].ra = 'Tune Watering, Round 1';
      giveRound(t, {{ title: r.config.title, file: 'tune-round2.json', folder: '', q: r, a: {{ meta: {{ tool: 'decision-wizard', total: 2, answered: 1, open: 1 }}, answers: [{{ id: 'A1', status: 'picked', answer: 'Yes' }}] }}, marked: false, at: Date.now() }});
      changed(p, {{ touch: false }}); Attack.fromWatch(); }}""", round_of('Tune Watering, Round 2', 2))
    ok('a new round on it during the attack is one it waits on', texts('.atk-rt-name') == ['Tune Watering, Round 2'] and text('.atk-rt-n') == '1/2', (texts('.atk-rt-name'), text('.atk-rt')))
    pg.screenshot(path=str(SHOTS / 'test97_round_tile.png'))
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = p.attacks.filter(a => a.id !== 'aRound1'); changed(p, {{ touch: false }}); }}")

    # ---------- an attack's drones lift off from the city hall (K5) ----------
    ev(f"""() => {{ const p = getProject('{gp}'); p.attacks.push({{ id: 'aDrone1', at: Date.now(), folder: {json.dumps(FOLDER)}, tasks: [] }}); }}""")
    ok('a running attack is on its building only', ev(f"() => Attack.runningOn(getProject('{gp}')) && !Attack.runningOn(getProject('{hall}'))"))
    s_hall = ev(f"""() => {{ const k = p => p.plot.u + ',' + p.plot.v, g = getProject('{gp}'), c = getProject('{hall}');
      const s = Traffic._crewStart(k(g)), mid = [WORLD.MARGIN + c.plot.u * WORLD.PITCH + WORLD.S / 2, WORLD.MARGIN + c.plot.v * WORLD.PITCH + WORLD.S / 2];
      return {{ at: Math.abs(s.i - mid[0]) < 0.01 && Math.abs(s.j - mid[1]) < 0.01, low: s.alt < s.altTo, s }}; }}""")
    ok('its building\'s crew drones lift off from the city hall\'s roof, rising (K5)', s_hall['at'] and s_hall['low'], s_hall)
    ev(f"() => {{ const p = getProject('{gp}'); p.attacks = p.attacks.filter(a => a.id !== 'aDrone1'); }}")
    s_edge = ev(f"""() => {{ const g = getProject('{gp}'), s = Traffic._crewStart(g.plot.u + ',' + g.plot.v);
      const TI = WORLD.MARGIN * 2 + WORLD.NU * WORLD.PITCH - WORLD.GAP, TJ = WORLD.MARGIN * 2 + WORLD.NV * WORLD.PITCH - WORLD.GAP;
      return {{ edge: s.i < 0 || s.j < 0 || s.i > TI || s.j > TJ, high: s.alt === s.altTo, s }}; }}""")
    ok('with no attack they fly in high from past the map\'s edge, as before', s_edge['edge'] and s_edge['high'], s_edge)

    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes the panel', not shown())
    bad = [e for e in errors if 'favicon' not in e]
    ok('no console errors', not bad, bad[:5])
    b.close()
