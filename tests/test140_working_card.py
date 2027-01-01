"""What is working on the leader's card (his task "Show what is working and what needs me on the leader's card"; Working
and Needs Me, Round 1).

While Claude is at a task its ask to tick it off waits for the turn's end; Working flashes in the card's head, with
Claude's latest thought by the face; Noted takes the x's place on what has nothing to decide; and a commit that is made
already is never asked for again. In the leader's bubble Needs you and News are tabs, with nothing at work (his task
"Remove working from the leader mini panel"); on the map only what
needs you shows, with how much more is inside (his note on A1). Since The Leader's Terminal the panel inside the building
has them as groups of rows, with the thought as if Claude types and an x in Noted's place (Round 2, C1, 6 and 9)."""
import json, sys
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, panel, panel_row, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
GARDEN = 'C:\\Users\\me\\garden'
BEDS = 'Draw the beds on a grid'
def S(session, state, **kw):
    extra = ''.join(f', {k}: {json.dumps(v)}' for k, v in kw.items())
    return f"window.__put('{session}.json', {{ v: 1, app: 'nullovation-city', kind: 'claude-session', session: '{session}', state: '{state}', cwd: {json.dumps(GARDEN)}, at: Date.now(), since: Date.now() - 120000, started: Date.now() - 300000{extra} }})"
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000})
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0']]) localStorage.setItem('nullovation-city:' + k, v); } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE)
    pg.wait_for_function("() => typeof ClaudeWork !== 'undefined' && typeof DB !== 'undefined' && DB.projects.length === 2", timeout=20000, polling=200)
    pg.wait_for_timeout(800)
    js = pg.evaluate
    js("() => { News._test.forget(); News._test.typeMs(0); Hold.setQuiet(true); News._test.whole(true); }")
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js(f"() => {{ const p = getProject('{gp}'); p.links.push({{ id: uid('l'), label: '', url: {json.dumps(GARDEN)}, icon: 'folder', shortcut: true }}); persistNow(); }}")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(400); close_settings(pg)
    settle = lambda: (js("() => ClaudeWork.pollNow()"), pg.wait_for_timeout(250))
    def drop(name, task, changes, **kw):
        d = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': 'Garden planner', 'task': task, 'summary': 'Work done', 'changes': changes, **kw}
        js(f"() => window.__sub.set('inbox/{name}', {{ text: {json.dumps(json.dumps(d))}, t: Date.now() }})")
    def put_in(*a, **kw): drop(*a, **kw); settle(); settle()
    READ = """sel => { const c = document.querySelector(sel); if (!c) return null; const q = s => c.querySelector(s), w = q('.lc-head .lc-work');
      return { type: c.dataset.type, label: [...c.querySelectorAll('.lc-head .lc-tname')].map(x => x.textContent), work: !!w, flash: w ? getComputedStyle(w.querySelector('.lc-ticon')).animationName : '',
        idea: (q('.lc-idea') || {}).textContent || '', x: !!q('.lc-x'), acts: [...c.querySelectorAll('.ld-acts .btn')].map(x => x.textContent), task: (q('.lc-tline .ld-task') || {}).textContent || '', says: (q('.ld-says') || {}).textContent || '' }; }"""
    def card(): js("() => MapView.deselect()"); js(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(400); return js(READ, '#bubble .lc')
    count = lambda: js(f"() => ClaudeInbox.count(getProject('{gp}'))")

    # ---------- at work: no tick yet, Working flashing, the thought ----------
    js(S('r1', 'working', task=BEDS, project='Garden planner', thought='The beds snap to the grid. The paths come next.')); settle()
    put_in('a.json', BEDS, [{'do': 'done', 'task': BEDS}])
    c = card()
    ok('while Claude works, its ask to tick the task off does not show', c['acts'] == ['Send'] or 'Tick it' not in c['acts'], c)
    ok('nor does the building ask, or the tab count it', count() == 0 and js("() => ClaudeInbox.total()") == 0)
    ok('the head says Working in place of News, its mark flashing', c['label'] == ['Working'] and c['flash'] == 'claude-pulse', c)
    ok("Claude's thought sits by the face, in the side bar's bubble", c['idea'] == 'The beds snap to the grid. The paths come next.' and js("() => document.querySelector('#bubble .lc-idea').classList.contains('news-thought')"), c)
    ok('a conversation at work keeps its x, with no Noted', c['x'] and 'Noted' not in c['acts'], c)
    pg.screenshot(path=str(SH / '1370-working.png'), clip=pg.query_selector('#bubble').bounding_box())
    js(f"() => {{ News._test.whole(false); FullView.open('{gp}'); }}"); pg.wait_for_timeout(700)
    v = panel(pg)
    ok('the same inside the building: its row at work, the thought as if it types, nothing to tick', v['rows'][0]['state'].startswith('Working') and v['typing'].startswith('The beds snap') and v['parts'] == [], v)
    js("() => { FullView.close(); News._test.whole(true); }"); pg.wait_for_timeout(500); js("() => MapView.deselect()")
    js("() => News.openFace('ld:proxima')"); pg.wait_for_timeout(400)
    ok("the leader's bubble has nothing of it: Claude only works there", js("() => document.querySelector('#ldSay').hidden") and js("() => !document.querySelector('#newsList .news-face')"))
    ok('the leader at work stays at the head of News', js("() => document.querySelectorAll('#newsWork .news-work').length") == 1)
    js("() => News.hide()")

    # ---------- waiting mid-turn, then handed back ----------
    js(S('r1', 'waiting', task=BEDS, project='Garden planner', wait='approval')); settle()
    c = card()
    ok('waiting for you in the middle of its turn, it is not done either, and not Working', 'Tick it' not in c['acts'] and not c['work'], c)
    js(S('r1', 'done', task=BEDS, project='Garden planner', reply='The beds are on a grid.')); settle()
    c = card()
    ok('handed back, the ask to tick it off shows, and Working is gone', 'Tick it' in c['acts'] and not c['work'] and c['type'] == 'approval' and c['idea'] == '' and count() == 1, c)
    ok('a page that waits for you keeps its x', c['x'] and 'Noted' not in c['acts'], c)
    js(S('r1', 'working', task=BEDS, project='Garden planner')); settle()
    put_in('b.json', BEDS, [{'do': 'commit', 'commits': [{'summary': 'Beds on a grid (1.0.4)', 'description': '- One', 'files': ['a.js']}]}])
    c = card()
    ok('sent back to work with a commit waiting: Need Approval and Working both, no tick, no bubble without a thought', c['label'] == ['Need Approval', 'Working'] and c['work'] and 'Tick it' not in c['acts'] and c['idea'] == '', c)
    js("() => { MapView.deselect(); News.openFace('ld:proxima'); }"); pg.wait_for_timeout(400)
    s = js(READ, '#ldSay .lc')
    ok("in the leader's bubble the same, since it needs you", s['label'] == ['Need Approval', 'Working'], s)
    js(S('r1', 'working', task=BEDS, project='Garden planner', thought='Now the paths, two tiles wide.')); settle()
    ok('and the thought follows Claude while the bubble is open', js(READ, '#ldSay .lc')['idea'] == 'Now the paths, two tiles wide.', js(READ, '#ldSay .lc'))
    js("() => News.hide()"); js(S('r1', 'working', task=BEDS, project='Garden planner')); settle()
    # another conversation, on a building of its own task, does not hold this tick back
    js(S('r1', 'done', task=BEDS, project='Garden planner', reply='Done.')); js(S('r2', 'working', ask='Something else')); settle()
    ok('another conversation at work holds back only its own', js(f"() => News.stillAt(getProject('{gp}'), {json.dumps(BEDS)}, 'a.json')") is False and count() == 2, count())
    js("() => window.__cf.delete('r2.json')")

    # ---------- a commit made already ----------
    A = 'a1' * 20
    put_in('c.json', BEDS, [{'do': 'committed', 'commits': [{'id': A, 'summary': 'Beds on a grid'}], 'branch': 'main', 'pushed': True}])
    ok('committed without the version in its Summary, it is the same commit, and leaves the card', js("() => window.__subjson('inbox/done/b.json') && window.__subjson('inbox/done/b.json').changes[0]._settled") == 'committed')
    put_in('d.json', BEDS, [{'do': 'commit', 'commits': [{'summary': 'Beds on a grid', 'description': '- One', 'files': ['a.js']}]}])
    ok('a message for what was committed a moment ago never asks', js("() => window.__subjson('inbox/done/d.json').changes[0]._settled") == 'committed' and count() == 1, count())
    drop('e1.json', BEDS, [{'do': 'commit', 'commits': [{'summary': 'Paths two tiles wide (1.0.5)', 'description': '- One', 'files': ['a.js']}]}])
    drop('e2.json', BEDS, [{'do': 'committed', 'commits': [{'id': 'b2' * 20, 'summary': 'Paths two tiles wide (1.0.5)'}], 'branch': 'main', 'pushed': True}]); settle(); settle()
    ok('nor do the two read together, as after the city was closed', js("() => window.__sub.has('inbox/done/e1.json') && !window.__sub.has('inbox/pending/e1.json')") and count() == 1, count())
    put_in('f.json', BEDS, [{'do': 'commit', 'commits': [{'summary': 'Beds on a grid (1.0.6)', 'description': '- One', 'files': ['a.js']}]}])
    ok('the same words with a later version are the next commit, and ask', js("() => window.__sub.has('inbox/pending/f.json')") and count() == 2, count())
    def watch(**kw): js(f"() => {{ window.__sub.set('t3/watch.json', {{ text: JSON.stringify(Object.assign({json.dumps({'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'running': False, 'threads': [], **kw})}, {{ at: Date.now() }})), t: Date.now() }}); return T3.readWatch(); }}"); pg.wait_for_timeout(200)
    put_in('g.json', BEDS, [{'do': 'commit', 'commits': [{'summary': 'Seeds in rows (1.0.7)', 'description': '- One', 'files': ['s.js']}]}])
    hint = lambda: (card(), js("() => (document.querySelector('#bubble .lc-commit-old') || {}).textContent || ''"))[1]
    ok('with no watcher the card says nothing of one', hint() == '')
    watch(committing=0)
    watch(committing=1)
    ok('and nothing once it can', hint() == '')

    # ---------- Noted ----------
    js(f"() => {{ for (const e of [...ClaudeInbox.pending()]) ClaudeInbox.dismiss(e); }}"); pg.wait_for_timeout(500); settle()
    c = card()
    ok('news has Noted in place of the x', c['type'] == 'news' and not c['x'] and c['acts'][-1] == 'Noted', c)
    pg.screenshot(path=str(SH / '1371-noted.png'), clip=pg.query_selector('#bubble').bounding_box())
    js("() => document.querySelector('#bubble .ld-noted').click()"); pg.wait_for_timeout(300)
    ok('Noted takes the page away, from the card and from News', js(f"() => News._test.pages('{gp}').some(x => x.moment === 'finished')") is False and js("() => News.items().length") == 0)
    put_in('h.json', '', [{'do': 'add-note', 'title': 'Soil', 'text': 'Dry.', 'kind': 'how'}])
    c = card()
    ok('what Claude added has it too, after its own buttons', c['type'] == 'attach' and c['acts'][-1] == 'Noted' and not c['x'], c)
    js("() => document.querySelector('#bubble .ld-noted').click()"); pg.wait_for_timeout(300)

    # ---------- Needs you, Working, News: groups inside, and on the map only what needs you ----------
    js("() => News._test.whole(false)")
    two, three, four = js(f"() => {{ const p = getProject('{gp}'); addTasks(p, ['Pick the seed shop', 'Label the paths', 'Order the tap'].map(text => ({{ text, description: '', due: '' }})), {{ id: p.milestones[0].id }}); persistNow(); return ['Pick the seed shop', 'Label the paths', 'Order the tap']; }}")
    js(S('r1', 'done', task=BEDS, project='Garden planner', reply='The beds are on a grid.')); settle()
    put_in('i.json', BEDS, [{'do': 'done', 'task': BEDS}])
    js(S('w1', 'working', task=two, project='Garden planner', thought='Three shops sell them.')); js(S('w2', 'working', task=three, project='Garden planner')); js(S('n1', 'done', task=four, project='Garden planner', reply='Ordered.')); settle()
    inside = lambda: js("() => { const e = document.querySelector('#bubble .lc-inside'); return e ? [e.querySelector('span:not(.lc-ticon)').textContent, e.classList.contains('lc-work')] : null; }")
    pager = lambda sel: js("s => (document.querySelector(s + ' .lc-pgn') || {}).textContent || ''", sel)
    c = card()
    ok('on the map only the page that needs you shows', c['type'] == 'approval' and c['task'] == BEDS and pager('#bubble') == '', (c, pager('#bubble')))
    ok('Claude\'s last message, a short one, whole and never faded as if cut', js("() => [document.querySelector('#bubble .ch-cut .ch-text').textContent, !!document.querySelector('#bubble .ch-cut.more')]") == ['The beds are on a grid.', False])
    ok('with how much more is inside, flashing while any of it works', inside() == ['2 working, 1 news inside', True], inside())
    pg.screenshot(path=str(SH / '1372-map.png'), clip=pg.query_selector('#bubble').bounding_box())
    js("() => document.querySelector('#ldX-card').click()"); pg.wait_for_timeout(300)
    c = js(READ, '#bubble .lc')
    ok('its x takes it off the map: and it is counted among what waits inside', c and not c['type'] and inside() == ['1 needs you, 2 working, 1 news inside', True], (c, inside()))
    TABS = "w => [...document.querySelectorAll('#ldTab-' + w + '-you, #ldTab-' + w + '-work, #ldTab-' + w + '-news')].map(b => [b.textContent, b.getAttribute('aria-selected') === 'true', b.disabled])"
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    def groups():
        """The panel's rows under their heads: each group's name with its count, and the names in it."""
        return js("""() => { const out = []; for (const e of document.querySelector('#pvLeader .ch-list').children) { if (e.classList.contains('ch-g')) out.push([e.textContent, []]); else out[out.length - 1][1].push(e.querySelector('.ch-tile-t').textContent); } return out; }""")
    g = groups(); v = panel(pg)
    ok('inside the building a group for each, with its count, open on what needs you', [x[0] for x in g] == ['Needs you1', 'Working2', 'News1'] and g[0][1] == [BEDS] and set(g[1][1]) == {two, three} and g[2][1] == [four] and v['title'] == BEDS, (g, v['title']))
    ok('the ones at work have an x, and what needs you none', [r['x'] for r in v['rows']] == [False, True, True, True], v['rows'])
    pg.focus('#pvLeader .ch-tile.on .ch-tile-b'); pg.keyboard.press('End'); pg.wait_for_timeout(200)
    ok('the arrow keys, Home and End go through the rows, the one reached opening', panel(pg)['title'] == four and js("() => document.activeElement.title") == four, panel(pg)['title'])
    js("n => [...document.querySelectorAll('#pvLeader .ch-x')].find(x => x.getAttribute('aria-label') === 'Close ' + n).click()", four); pg.wait_for_timeout(300)
    g = groups(); v = panel(pg)
    ok('closed with its x, the row goes with its group, and the one before it opens', [x[0] for x in g] == ['Needs you1', 'Working2'] and v['title'] in (two, three), (g, v['title']))
    put_in('j.json', two, [{'do': 'commit', 'commits': [{'summary': 'Shops listed (1.0.8)', 'description': '- One', 'files': ['q.js']}]}])
    g = groups()
    ok('a task at work that also asks you something is with what needs you alone (A1b)', [x[0] for x in g] == ['Needs you2', 'Working1'] and two in g[0][1], g)
    panel_row(pg, two)
    js("() => [...document.querySelectorAll('#pvLeader .lc-part .btn')].find(b => b.textContent === 'No').click()"); pg.wait_for_timeout(500)
    g = groups()
    ok('answered, it goes back among those at work', [x[0] for x in g] == ['Needs you1', 'Working2'] and two in g[1][1], g)
    js("() => FullView.close()"); pg.wait_for_timeout(500); js("() => MapView.deselect()")
    js(S('n2', 'done', task=four, project='Garden planner', reply='Ordered again.')); settle()
    js("() => { for (const e of [...ClaudeInbox.pending()]) if (e.name === 'j.json') ClaudeInbox.dismiss(e); }"); pg.wait_for_timeout(300)
    for k in range(4): js(S(f'd{k}', 'done', task=f'Old job {k}', project='Garden planner', reply='Done.'))
    settle()
    ok('with many handed back, the two at work are there still', js(f"() => News._test.pages('{gp}', 'view').filter(x => x.moment === 'working').length") == 2)
    js("() => News.openFace('ld:proxima')"); pg.wait_for_timeout(400)
    t = js(TABS, 'say')
    ok("the leader's bubble on news alone has no tabs, and none of the two at work", t == [] and pager('#ldSay') == '1 / 5', (t, pager('#ldSay')))
    put_in('k.json', four, [{'do': 'commit', 'commits': [{'summary': 'Seeds ordered (1.0.9)', 'description': '- One', 'files': ['o.js']}]}])
    js("() => { News.hide(); News.openFace('ld:proxima'); }"); pg.wait_for_timeout(400); t = js(TABS, 'say')
    ok('with something that needs you its tabs are Needs you and News, open on the first', t == [['Needs you1', True, False], ['News4', False, False]], t)
    pg.focus('#ldTab-say-you'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(300); t = js(TABS, 'say'); s = js(READ, '#ldSay .lc')
    ok('the arrow keys go between the two', t == [['Needs you1', False, False], ['News4', True, False]] and js("() => document.activeElement.id") == 'ldTab-say-news', t)
    ok('a page of its News is news', not s['work'] and s['acts'][-1] == 'Noted', s)
    pg.screenshot(path=str(SH / '1373-tabs.png'), clip=pg.query_selector('#ldSay').bounding_box())
    js("() => document.querySelector('#ldSayClose').click()"); pg.wait_for_timeout(300)
    ok('noted there, it goes on to another tab rather than closing', js("() => !document.querySelector('#ldSay').hidden"))
    # one that Claude goes back to work on leaves the open bubble, and stays in the leader's panel
    js("() => News.hide()"); js("() => News.openFace('ld:proxima')"); pg.wait_for_timeout(300); pg.click('#ldTab-say-news'); pg.wait_for_timeout(200)
    gks = lambda: js("() => { const b = News._test.bubble(); return b ? [b.gks[b.i], b.gks.length] : null; }")
    (on, n0), sid = gks(), gks()[0][2:]
    job = js(READ, '#ldSay .lc')['task'] or 'Old job ' + sid[1:]
    js("() => document.querySelector('#search').focus()")
    js(S(sid, 'working', task=job, project='Garden planner')); settle()
    ok('Claude back at work on the page in view: it leaves the bubble, the focus left where it was', gks()[0] != on and gks()[1] == n0 - 1 and js("() => document.activeElement.id") == 'search', (on, n0, gks()))
    ok("it is among those at work in the leader's panel still", js(f"() => News._test.pages('{gp}', 'view').some(x => x.gk === '{on}' && x.moment === 'working')"))
    js(S(sid, 'done', task=job, project='Garden planner', reply='Done again.')); settle()
    ok('handed back it is news again', js(f"() => News._test.say('{gp}').some(x => x.gk === '{on}' && x.items.includes('finished'))"))
    js("() => News.hide()")
    js("() => Motion.set('still')"); js(S('r1', 'working', task=BEDS, project='Garden planner')); settle()
    fl = js("() => { const e = document.createElement('div'); e.innerHTML = '<span class=\"lc-work\"><span class=\"lc-ticon\"></span></span>'; document.body.append(e); const n = getComputedStyle(e.querySelector('.lc-ticon')).animationName; e.remove(); return n; }")
    ok('on Still nothing flashes', fl == 'none', fl)
    b.close()
bad = [e for e in errors if 'favicon' not in e]
ok(f'no console errors ({bad[:3]})', not bad)
