"""The Nullovation Cafe (his task "the leaders hangout in the coffee place and talk about what is been done"; Fun Things,
Round 1, and Leaders' Hangout, Rounds 1 and 2). A special building, no project: planted from Special buildings after its
introduction, moved like any building. Once it stands the leaders live in the city: they stroll, think of their next
task, stay by their door while Claude works there, and drop by. Claude writes what they say; each exchange is a break:
a coffee bubble, Coffee where a building has Enter, the lines over their heads once, then quiet until the next. Break
asks Claude for a new one, Conversations shows the past ones. With a Claude folder held in memory and the watcher's
file written by hand."""
import json, re
from playwright.sync_api import sync_playwright
from testkit import bot_words, FILE, TESTS, SHOTS, TEST_CITY, SAMPLE, until, open_settings, close_settings, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:600] + ')'))
FAKE = re.search(r'FAKE = """(.*?)"""', (TESTS / 'test113_analyze.py').read_text(encoding='utf-8'), re.S).group(1)   # the Claude folder, held in memory
CAFE_DIR = 'C:\\Claude\\cafe'
TALK = {'app': 'nullovation-city', 'kind': 'cafe-talk', 'version': 1, 'exchanges': [
    {'lines': [{'by': 'Hana Harrow', 'text': 'The beds are on a grid now. I counted them twice.'}, {'by': 'Gus Grimsby', 'text': 'A grid. Finally something I can sweep around.'},
               {'by': 'Proxima Pace', 'text': 'Copy that. Grids are my favorite shape.'}]},
    {'lines': [{'by': 'Quill', 'text': 'The one who is watching was up late again.'}, {'by': 'gus grimsby', 'text': 'Somebody has to be.'}, {'by': 'Mayor Nobody', 'text': 'I am not from here.'}]}]}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t148')) { sessionStorage.setItem('nc-t148', '1'); localStorage.setItem('nullovation-city:light', 'day'); localStorage.setItem('nullovation-city:quiet', '1'); localStorage.setItem('nullovation-city:sound', JSON.stringify({ mode: 'off' })); } } catch (e) {}")
    ctx.add_init_script(FAKE)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    text = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e && !e.hidden && e.offsetParent ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }}")
    has = lambda sel: ev(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return !!e && !e.hidden; }}")
    toast = lambda: ev("() => document.querySelector('#toast').textContent.replace(/\\s+/g, ' ')")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    files = lambda pat: ev("(p) => [...window.__sub.keys()].filter(k => new RegExp(p).test(k)).map(k => JSON.parse(window.__sub.get(k).text))", pat)
    state = lambda: ev("() => Cafe.state()")
    locals_ = lambda: {x['id']: x for x in ev("() => Locals._test.list()")}
    bub = lambda: [x['kind'] for x in ev("() => MapView._bubblesOf('cafe')")]
    rect = lambda: ev("() => { const r = document.querySelector('#map').getBoundingClientRect(); return [r.left, r.top]; }")
    def click_cafe(button='left'):
        a, r = ev("() => MapView.anchors('cafe')"), rect()
        pg.mouse.click(r[0] + a['baseX'], r[1] + (a['topY'] + a['baseY']) / 2 + 10, button=button); pg.wait_for_timeout(450)
    ev(f"""() => {{ const p = DB.projects.find(p => p.name === '{SAMPLE}'); const l = sanitizeLeaders([{{ id: 'ld_hana', name: 'Hana Harrow', role: 'Head Grower', color: '#74C997' }}])[0]; DB.leaders.push(l); p.leader = l.id; persistNow(); }}""")
    P = f"DB.projects.find(p => p.name === '{SAMPLE}')"

    # ---------- the model ----------
    ok('a new city has no cafe, and its talks start empty', ev("() => DB.city.cafe === null && DB.city.cafeTalks.length === 0 && DB.city.cafeHour === '08:00' && DB.city.cafeAgent.effort === 'medium'"))
    c = ev("() => readCafe({ plot: { u: 1, v: 3 }, name: '  My   Cafe ', flip: true, junk: 1 })")
    ok('a cafe read back is a building with no project: its id, name, plot and art', c['id'] == 'cafe' and c['special'] == 'cafe' and c['name'] == 'My Cafe' and c['plot'] == {'u': 1, 'v': 3} and c['flip'] is True and c['generic'] == 'cafe' and c['todos'] == [] and 'junk' not in c, c)
    ok('with no plot it is none, and its name is the Nullovation Cafe until changed', ev("() => readCafe({ name: 'x' }) === null && readCafe(null) === null && readCafe({ plot: { u: 0, v: 0 } }).name === 'Nullovation Cafe'"))
    t = ev("""() => readTalks([{ id: 't1', at: 5, exchanges: [{ lines: Array.from({ length: 10 }, (_, k) => ({ by: 'a', text: '  line   ' + k + ' ' })) }, { lines: Array.from({ length: 10 }, () => ({ by: 'b', text: 'x'.repeat(400) })) }, { lines: [{ by: '', text: 'no one' }, { by: 'c' }] }] },
      { id: 't1', at: 6, exchanges: [{ lines: [{ by: 'a', text: 'twice' }] }] }, { id: 'bad id!', exchanges: [] }, 7, { id: 't0', at: 1, exchanges: [{ lines: [{ by: 'a', text: 'first' }] }] }])""")
    ok('talks are read with care: 16 lines at most, a line cut at 280, the oldest first, one of each id', [x['id'] for x in t] == ['t0', 't1'] and sum(len(e['lines']) for e in t[1]['exchanges']) == 16 and t[1]['exchanges'][0]['lines'][0]['text'] == 'line 0' and len(t[1]['exchanges'][1]['lines'][0]['text']) == 280, t)
    ok('and the last 30 kept', ev("() => readTalks(Array.from({ length: 34 }, (_, k) => ({ id: 't' + k, at: k, exchanges: [{ lines: [{ by: 'a', text: 'x' }] }] }))).map(x => x.id).join()") == ','.join('t' + str(k) for k in range(4, 34)))
    ok('a bad hour or a low effort reads as the default', ev("() => { const c = sanitizeCity({ cafeHour: '25:00', cafeAgent: { model: 'claude-opus-5-6', effort: 'low' } }); return c.cafeHour === '08:00' && c.cafeAgent.model === 'claude-opus-5-6' && c.cafeAgent.effort === 'medium'; }"))
    ok('How it talks is kept on a leader, its lines as written, 700 characters at most', ev("() => { const l = sanitizeLeaders([{ id: 'x', name: 'X', talks: '  Short.  \\r\\nGrumbles. ' + 'y'.repeat(900) }, { id: 'y', name: 'Y', talks: 7 }]); return l[0].talks.startsWith('Short.\\nGrumbles.') && l[0].talks.length === 700 && !('talks' in l[1]); }"))

    # ---------- Special buildings: Edit City's bar, its introduction, Build and Later ----------
    open_settings(pg, 'city'); pg.click('#btnEditCity'); pg.wait_for_timeout(400)
    ok('Edit City\'s bar has Special buildings', text('#btnSpecial') == 'Special buildings')
    pg.click('#btnSpecial'); pg.wait_for_timeout(400)
    ok('it lists the Nullovation Cafe, the leaders\' place', text('.special-card .pick-name') == 'Nullovation Cafe' and 'leaders' in text('.special-card .pick-foot') and text('#pnTitle') == 'Special buildings')
    pg.click('.special-card'); pg.wait_for_timeout(400)
    INTRO = 'Your leaders need somewhere to go. Build the cafe and they start living in the city: they stroll, they think, and they drop by for a coffee and a word with each other. Every morning Claude writes what they say, each in its own voice. When a bubble sits over the cafe, they have something new: click it and listen.'
    ok('a click opens its introduction, word for word, with its picture, Build and Later', text('#pnTitle') == 'Nullovation Cafe' and text('.cafe-intro-words') == INTRO and has('.cafe-intro-art canvas') and text('#cafeBuild') == 'Build' and text('#cafeLater') == 'Later', text('.cafe-intro-words'))
    ok('the focus is on Build', ev("() => document.activeElement.id") == 'cafeBuild')
    pg.screenshot(path=str(SHOTS / 'test148_intro.png'))
    pg.click('#cafeLater'); pg.wait_for_timeout(300)
    ok('Later builds nothing', not has('.cafe-intro') and ev("() => DB.city.cafe === null && !MapView.placing()"))
    pg.click('#btnSpecial'); pg.wait_for_timeout(300); pg.click('.special-card'); pg.wait_for_timeout(300); pg.click('#cafeBuild'); pg.wait_for_timeout(500)
    ok('Build lets you plant it like any building: aim at a free plot', ev("() => MapView.placing() && !MapView.editing()") and ev("() => document.querySelector('#bannerName').textContent") == 'Nullovation Cafe')
    n_free = ev("() => freePlots().length")
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(300); aim = ev("() => MapView._aim()")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(1300)
    ok('planted where it was aimed, and it says so', ev("() => DB.city.cafe && DB.city.cafe.plot") == aim, toast())
    ok('it takes its plot, and is no project', ev("() => freePlots().length") == n_free - 1 and ev("() => DB.projects.length") == 2 and ev("() => buildings().length") == 3 and ev("() => getProject('cafe') === null && getBuilding('cafe').id === 'cafe'"))
    ok('nothing steps inside it', not ev("() => FullView.isOpen()"))
    quiet(); close_settings(pg)
    ev("() => { Cafe._test.times(400, 1500, 2000, 0.3); Locals._test.speed(6); }")
    seen = []
    for _ in range(4): pg.keyboard.press('KeyE'); pg.wait_for_timeout(250); seen.append(ev("() => App.selectedId"))
    ok('Q and E pass it', 'cafe' not in seen and len(set(seen)) == 2, seen)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('it wears a marquee sign with its name', ev("() => { const o = Marquee.of(DB.city.cafe); return o.on && o.text; }") == 'NULLOVATION CAFE', ev("() => Marquee.of(DB.city.cafe)"))
    ok('no bubble on it with nothing to hear, in Tasks either', bub() == [] and ev("() => { MapView.setBubbleMode('tasks'); const b = MapView._bubblesOf('cafe'); MapView.setBubbleMode('bubbles'); return b.length; }") == 0, bub())

    # ---------- its card, Coffee where a building has Enter, and its wheel ----------
    ev("() => { const a = MapView.camState(); MapView.setCam({ x: a.x, y: a.y, z: 2 }); MapView.select('cafe'); }"); pg.wait_for_timeout(700)
    ok('a click opens its card: its name and that nobody said anything yet, at the hour Claude writes', text('#bubble .b-title') == 'Nullovation Cafe', text('#cafeState'))
    ok('the button under it is Coffee, with a cup, where a building has Enter', text('#enterBtn') == 'Coffee' and ev("() => document.querySelector('#doorIcon svg').dataset.ic") == 'cup', text('#enterBtn'))
    ok('the card has Break and Conversations, and a gear for its settings', text('#cafeBreak') == 'Break' and text('#cafeTalks') == 'Conversations' and ev("() => document.querySelector('#cafeGear').getAttribute('aria-label')") == 'Settings')
    pg.screenshot(path=str(SHOTS / 'test148_card.png'))
    ev(f"() => MapView.select({P}.id)"); pg.wait_for_timeout(500)
    ok('a building\'s card says Enter again', text('#enterBtn') == 'Enter' and ev("() => document.querySelector('#doorIcon svg').dataset.ic") == 'door')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    click_cafe('right')
    ok('a right-click opens its wheel of special actions: Break, Meeting, Conversations and Settings, and Coffee under them', ev("() => [...document.querySelectorAll('.wheel .wheel-item')].map(e => e.textContent)") == ['Break', 'Meeting', 'Conversations', 'Settings'] and text('.wheel .wheel-enter') == 'Coffee' and has('.wheel .wheel-cup'))
    pg.screenshot(path=str(SHOTS / 'test148_wheel.png'))
    pg.click('.wheel .wheel-item[data-act="Conversations"]'); pg.wait_for_timeout(400)
    ok('Conversations opens its panel: nothing said yet, no arrows, and none of its settings', has('#cafePanel') and bool(text('#cafePanelState')) and not has('.cafe-nav') and not has('.modal #pvSignOn') and not has('.modal #cafeTakeDown'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    click_cafe('right'); pg.click('.wheel .wheel-item[data-act="Settings"]'); pg.wait_for_timeout(400)
    ok('Settings opens its own: the hour, the model and the effort, its sign, and Take it down', ev("() => document.querySelector('#cafeOwnHour').value") == '08:00' and bot_words(pg, '#cafeOwnModel') == 'Sonnet 5.6, Medium' and has('#cafeSettings #pvSignOn') and has('#cafeSettings #cafeTakeDown'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)

    # ---------- New project's picker has them too, folded ----------
    pg.click('#btnNew'); pg.fill('#newName', 'Seed library'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    ok('New project\'s picker has Special buildings, folded', text('#specialFold') == 'Special buildings' and ev("() => document.querySelector('#specialFold').getAttribute('aria-expanded')") == 'false' and not ev("() => !!document.querySelector('.special-fold-body .special-card') && !document.querySelector('.special-fold-body').hidden"))
    pg.click('#specialFold'); pg.wait_for_timeout(200)
    ok('opened, it shows the cafe as built', text('.special-fold-body .pick-foot') == 'Built' and ev("() => document.querySelector('#specialFold').getAttribute('aria-expanded')") == 'true')
    pg.click('.special-fold-body .special-card'); pg.wait_for_timeout(400)
    ok('and its introduction, which says it stands, with Show it and Take it down', text('#cafeShow') == 'Show it' and not has('#cafeBuild'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ev("() => { MapView.cancelMode(); const w = document.querySelector('#newWrap'); if (w && !w.hidden) document.querySelector('#newName').dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); }"); pg.wait_for_timeout(200)

    # ---------- it moves with the map, and a clash is put right ----------
    was = ev("() => ({ ...DB.city.cafe.plot })")
    ev("() => MapView.addLine('nw', 1)"); pg.wait_for_timeout(300)
    ok('a line added before it moves it with the buildings', ev("() => DB.city.cafe.plot") == {'u': was['u'] + 1, 'v': was['v']}, ev("() => DB.city.cafe.plot"))
    ev("() => MapView.addLine('nw', -1)"); pg.wait_for_timeout(300)
    ok('and back', ev("() => DB.city.cafe.plot") == was)
    ev(f"() => {{ DB.city.cafe.plot = {{ ...{P}.plot }}; tidySpecials(); }}")
    ok('left on a project\'s plot, as two synced cities can leave it, it moves to the nearest free one', ev(f"() => DB.city.cafe && projectAt(DB.city.cafe.plot.u, DB.city.cafe.plot.v, DB.projects) === null && Math.abs(DB.city.cafe.plot.u - {P}.plot.u) + Math.abs(DB.city.cafe.plot.v - {P}.plot.v) === 1"), ev("() => DB.city.cafe"))
    ev(f"() => {{ DB.city.cafe.plot = {json.dumps(was)}; persistNow(); MapView.invalidate(); }}"); pg.wait_for_timeout(300)

    # ---------- the leaders live in the city ----------
    until(pg, lambda: len(locals_()) == 4)
    L = locals_()
    ok('once it stands, every leader has a life of its own, most of them indoors at first', set(L) == {'gus', 'proxima', 'quill', 'ld_hana'} and L['ld_hana']['at'] == ev(f"() => ({{ ...{P}.plot }})"), L)
    r = ev("() => { const a = Locals._test.route(0, 0, 3, 2); return { n: a.length, end: a.length ? [a[a.length - 1].u2, a[a.length - 1].v2] : null, same: Locals._test.route(1, 1, 1, 1).length }; }")
    ok('a way over the crossings from any block to any other', r['n'] >= 5 and r['end'] == [3, 2] and r['same'] == 0, r)
    ev("() => Locals._test.send('ld_hana', 'stroll')")
    until(pg, lambda: locals_()['ld_hana']['where'] == 'loop' and locals_()['ld_hana']['alpha'] == 1, 8000)
    H = locals_()['ld_hana']
    ok('one steps out of its door and strolls its block, as a small figure among the people', H['where'] == 'loop' and H['box'] is not None and any(i.get('kind') == 'leader' for i in ev("() => Traffic.items().map(i => ({ kind: i.kind }))")), H)
    ok('its next task as its thought: I should, then the task', 'draw the beds on a grid' in ev("() => Locals._test.thought('ld_hana')"), ev("() => Locals._test.thought('ld_hana')"))
    ok('a leader with no building has none', ev("() => Locals._test.thought('gus')") == '')
    ev("() => { const a = MapView.camState(), L = Locals._test.list().find(l => l.id === 'ld_hana'); MapView.setCam({ x: (L.box.x0 + L.box.x1) / 2, y: L.box.y0, z: 3 }); Locals._test.send('ld_hana', 'think'); }")
    until(pg, lambda: ev("() => Locals._test.thinking()") is not None, 4000)
    ok('now and then it thinks it, in a think bubble over its head', ev("() => document.querySelector('#loThink').style.visibility") == '', text('#loThink .lo-text'))
    pg.screenshot(path=str(SHOTS / 'test148_think.png'))
    H = locals_()['ld_hana']; c = ev("([x, y]) => MapView.worldCss(x, y)", [(H['box']['x0'] + H['box']['x1']) / 2, (H['box']['y0'] + H['box']['y1']) / 2]); r = rect()
    ev("() => Locals._test.speed(0.0001)")                       # it holds still to be pointed at
    pg.mouse.move(r[0] + c[0], r[1] + c[1]); pg.wait_for_timeout(350)
    ok('pointing at it says who it is and its building', ev("() => { const t = document.querySelector('#tip'); return t && !t.hidden ? t.textContent : null; }") == 'Hana Harrow, Head Grower: Garden planner', ev("() => document.querySelector('#tip') && document.querySelector('#tip').textContent"))
    pg.mouse.click(r[0] + c[0], r[1] + c[1]); pg.wait_for_timeout(400)
    ok('a click opens its small card: its name, role, thought, and its building to open', text('#localCard .lcd-name') == 'Hana Harrow' and text('#localCard .gc-project') == 'Head Grower' and text('#localCard .lcd-thinks') == 'I should draw the beds on a grid.' and text('#localCard .lcd-go') == 'Garden planner' and 'null' not in text('#localCard'), text('#localCard'))
    pg.screenshot(path=str(SHOTS / 'test148_leader_card.png'))
    pg.click('#localCard .lcd-go'); pg.wait_for_timeout(500)
    ok('its building opens: selected, with its card', ev(f"() => App.selectedId === {P}.id") and not has('#localCard') and text('#bubble .b-title') == SAMPLE)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ev("() => Locals._test.speed(6)")
    # while Claude works on its building, it stays by its door
    ev(f"() => {{ window.__ms = ClaudeWork.mapStatus; ClaudeWork.mapStatus = p => (p.id === {P}.id ? {{ working: 1, waiting: 0, done: 0, failed: 0 }} : window.__ms(p)); Locals._test.plan(); }}")
    until(pg, lambda: locals_()['ld_hana']['goal'] == 'work', 4000)
    pg.wait_for_timeout(2500); H = locals_()['ld_hana']
    ok('while Claude works on its building it goes there and stays by its door', H['goal'] == 'work' and H['where'] in ('loop', 'line') and H['at'] == ev(f"() => ({{ ...{P}.plot }})"), H)
    ev("() => { ClaudeWork.mapStatus = window.__ms; Locals._test.plan(); }")
    until(pg, lambda: locals_()['ld_hana']['goal'] != 'work', 4000)
    ok('and goes its own way once the work stops', locals_()['ld_hana']['goal'] in ('in', 'cafe', 'stroll', 'visit'), locals_()['ld_hana'])

    # ---------- a talk arrives; a break kicks in ----------
    ev("() => { const a = MapView.anchors('cafe'); const c = MapView.camState(); MapView.setCam({ x: c.x, y: c.y, z: 2 }); }")
    ok('a talk is taken: its speakers found by name, whatever the case, one who is no leader left out', ev("(t) => Cafe.take(t)", TALK) is True and ev("() => DB.city.cafeTalks.length === 1 && DB.city.cafeTalks[0].exchanges.map(e => e.lines.map(l => l.by).join()).join('|')") == 'ld_hana,gus,proxima|quill,gus')
    ok('a talk with nobody of the city in it is not', ev("() => Cafe.take({ exchanges: [{ lines: [{ by: 'Nobody', text: 'x' }] }] })") is False and ev("() => DB.city.cafeTalks.length") == 1)
    s = state()
    ok('nothing heard yet, and the first break a moment away', s['heard'] == 0 and s['phase'] == 'idle' and 0 < s['wait'] <= 400, s)
    until(pg, lambda: state()['phase'] == 'gather', 5000)
    ok('the break kicks in, with a coffee bubble over the place', state()['phase'] == 'gather' and state()['ex'] == 0 and bub() == ['cafe'], bub())
    ok('No bubbles hides it', ev("() => { MapView.setBubbleMode('none'); const n = MapView._bubblesOf('cafe').length; MapView.setBubbleMode('bubbles'); return n; }") == 0)
    ok('the leaders in it are called over', ev("() => ['ld_hana', 'gus', 'proxima'].every(id => Cafe.calls(id)) && !Cafe.calls('quill')"))
    until(pg, lambda: all(locals_()[k]['where'] == 'pic' and locals_()[k]['legs'] == 0 for k in ('ld_hana', 'gus', 'proxima')), 20000)
    L = locals_()
    ok('they walk to the cafe and sit down, each on a place of its own', all(L[k]['where'] == 'pic' and L[k]['legs'] == 0 for k in ('ld_hana', 'gus', 'proxima')) and len({L[k]['spot'] for k in ('ld_hana', 'gus', 'proxima')}) == 3, L)
    pg.wait_for_timeout(1500)
    ok('seen from far it waits: nothing is said while you are not close', state()['phase'] == 'gather' and state()['near'] is False and ev("() => Locals._test.saying()") is None, state())
    ev("() => MapView.select('cafe')"); pg.wait_for_timeout(600)
    ok('its card says who has something to say', all(v in text('#cafeState') for v in ('Hana', 'Gus', 'Proxima')), text('#cafeState'))

    # ---------- Coffee: the camera comes close and the exchange plays, once ----------
    pg.click('#enterBtn')
    until(pg, lambda: state()['phase'] == 'play' and ev("() => Locals._test.saying()") is not None, 8000)
    until(pg, lambda: ev("() => MapView.camState().z") >= 4, 3000)
    c = ev("() => MapView.camState()")
    ok('Coffee zooms in on the cafe, and its card steps aside', c['z'] / c['dpr'] >= 4 and state()['near'] is True and ev("() => App.selectedId") is None, c)
    said, faces, bobbed, shown = [], {}, set(), False
    for _ in range(60):
        f = ev('''() => { const s = Locals._test.saying(), e = document.querySelector('#loSay'), f = e && e.querySelectorAll('.ld-face'); if (!s || !e || e.hidden || !f.length) return null;
          const a = f[0].getBoundingClientRect(), t = document.querySelector('#loSayText').getBoundingClientRect(), b = e.getBoundingClientRect();
          return { id: s.id, n: f.length, own: f[0].dataset.breath === Leaders.face(getLeader(s.id), 48).dataset.breath, w: a.width, beside: a.right < t.left && a.left > b.left && a.bottom < b.bottom && t.right < b.right, talking: f[0].classList.contains('talking') }; }''')
        if f:
            faces[f['id']] = f
            if f['talking']: bobbed.add(f['id'])
            if f['id'] == 'gus' and not shown: shown = True; pg.wait_for_timeout(700); pg.screenshot(path=str(SHOTS / 'test148_talking.png'))
        x = ev("() => { const s = Locals._test.saying(), e = document.querySelector('#loSay'); return s && e && !e.hidden ? [s.id, document.querySelector('#loSayWho').textContent, document.querySelector('#loSayText').textContent] : null; }")
        if x and (not said or said[-1] != x): said.append(x)
        if state()['phase'] != 'play': break
        pg.wait_for_timeout(150)
    ok('each line shows over its speaker\'s head, with its name, in order', [x[0] for x in said] == ['ld_hana', 'gus', 'proxima'] and said[0][1:] == ['Hana Harrow', 'The beds are on a grid now. I counted them twice.'], said)
    ok('and its face beside the words, the speaker\'s own, bobbing while it talks', list(faces) == ['ld_hana', 'gus', 'proxima'] and all(f['n'] == 1 and f['own'] and f['w'] == 48 and f['beside'] for f in faces.values()) and bobbed == set(faces), (faces, bobbed))
    pg.screenshot(path=str(SHOTS / 'test148_break.png'))
    until(pg, lambda: state()['phase'] == 'idle', 6000)
    s = state()
    ok('then it is heard: the bubble goes, and the next break is a while away', s['heard'] == 1 and bub() == [] and 1500 <= s['wait'] <= 2000 and ev("() => Locals._test.saying()") is None and not has('#loSay'), s)
    ok('what a leader last said goes with it: on its tip and its card', ev("() => Cafe.lastLine('gus')") == 'A grid. Finally something I can sweep around.' and ev("() => Cafe.lastLine('quill')") == '')
    # the next one starts by itself, since you are still close
    until(pg, lambda: state()['phase'] == 'play' and state()['ex'] == 1, 12000)
    ok('still close when the next break kicks in, it plays without a click', state()['ex'] == 1 and state()['phase'] == 'play')
    until(pg, lambda: state()['phase'] == 'idle' and state()['heard'] == 2, 9000)
    ok('with every exchange heard, the place is quiet', state()['heard'] == 2 and bub() == [])
    pg.wait_for_timeout(2600)
    ok('and nothing is said again by itself', state()['phase'] == 'idle' and ev("() => Locals._test.saying()") is None)
    ev("() => MapView.select('cafe')"); pg.wait_for_timeout(500)
    pg.click('#enterBtn'); until(pg, lambda: state()['replaying'] and state()['phase'] == 'play', 8000)
    ok('Coffee plays the day\'s lines again from the start, with no bubble', state()['replaying'] is True and state()['ex'] == 0 and bub() == [])
    until(pg, lambda: not state()['replaying'] and state()['phase'] == 'idle', 20000)
    ok('through to the end, and what was heard stays as it was', state()['heard'] == 2 and state()['phase'] == 'idle', state())

    # ---------- Conversations ----------
    ev("() => Cafe.openPanel()"); pg.wait_for_timeout(400)
    lines = ev("() => [...document.querySelectorAll('.cafe-talk .cafe-line')].map(e => e.textContent.replace(/\\s+/g, ' ').trim())")
    ok('the panel has what they said, each line with its leader\'s name and face', len(lines) == 5 and lines[0] == 'Hana Harrow The beds are on a grid now. I counted them twice.' and ev("() => document.querySelectorAll('.cafe-talk .cafe-line .ld-face').length") == 5 and ev("() => document.querySelector('#cafePick').selectedOptions[0].textContent").startswith('Today, '), lines)
    ok('with one talk there is nowhere to flip', ev("() => document.querySelector('#cafePrev').disabled && document.querySelector('#cafeNext').disabled"))
    pg.screenshot(path=str(SHOTS / 'test148_panel.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ev("(t) => Cafe.take({ exchanges: [t.exchanges[1], t.exchanges[0]] })", TALK); ev("() => Cafe.openPanel()"); pg.wait_for_timeout(400)
    n_lines = lambda: ev("() => [...document.querySelectorAll('.cafe-talk')].map(s => s.querySelectorAll('.cafe-line').length)")
    ends = lambda: ev("() => [document.querySelector('#cafePrev').disabled, document.querySelector('#cafeNext').disabled]")
    spot = lambda: ev("() => { const r = document.querySelector('#cafePrev').getBoundingClientRect(); return [r.left, r.top]; }")
    ok('a new talk is the page it opens on, alone: nothing of it shows before it is heard', n_lines() == [0] and has('.cafe-more') and ends() == [False, True], (n_lines(), ends()))
    s0 = spot(); pg.click('#cafePrev')
    ok('the left arrow goes back to the talk before, whole; it stays where it was', n_lines() == [5] and ends() == [True, False] and spot() == s0, (n_lines(), ends(), s0, spot()))
    ok('at the end the focus goes on to the other arrow', ev("() => document.activeElement.id") == 'cafeNext', ev("() => document.activeElement.id"))
    pg.screenshot(path=str(SHOTS / 'test148_flip.png'))
    pg.keyboard.press('ArrowRight'); on = n_lines(); pg.keyboard.press('ArrowRight'); same = n_lines(); pg.keyboard.press('ArrowLeft')
    ok('the left and right keys flip too, and stop at the ends', (on, same, n_lines()) == ([0], [0], [5]), (on, same, n_lines()))
    pg.focus('#cafePick')
    ok('the day between the arrows lists every talk, and one picked opens', ev("() => document.querySelectorAll('#cafePick option').length") == 2 and (pg.select_option('#cafePick', index=0) and n_lines() == [0]) and (pg.select_option('#cafePick', index=1) and n_lines() == [5]) and ev("() => document.activeElement.id") == 'cafePick')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    until(pg, lambda: state()['phase'] in ('gather', 'play'), 5000)

    # ---------- with no leaders on the map: the street off ----------
    ev("() => { Traffic.setOn(false); MapView.invalidate(); const c = MapView.camState(); MapView.setCam({ x: c.x, y: c.y, z: 2 }); }"); pg.wait_for_timeout(600)
    ev("() => { Cafe._test.reset(); }"); until(pg, lambda: state()['phase'] == 'gather', 6000)
    ok('with the street off nobody is on the map, and the break still comes, with its bubble', ev("() => !Locals.showing() && Cafe.items(MapView.layout(), false).length === 0") and bub() == ['cafe'], bub())
    ev("() => Cafe.coffee()"); pg.wait_for_timeout(500)
    ok('Coffee then opens the panel on the whole talk, and it counts as heard', has('#cafePanel') and ev("() => document.querySelector('.cafe-talk').querySelectorAll('.cafe-line').length") == 5 and state()['heard'] == 2 and bub() == [], state())
    pg.keyboard.press('Escape'); ev("() => Traffic.setOn(true)"); pg.wait_for_timeout(400)

    # ---------- Claude writes it: the watcher is told, asked, and its talk comes through the inbox ----------
    def watch(cafe=True, st=None, **kw):
        d = {'app': 'nullovation-city', 'kind': 't3-watch', 'version': 1, 'at': ev('() => Date.now()'), 'running': True, 't3': '0.1.18', 'threads': [], 'attacking': 1, 'setup': 99, **kw}
        if cafe: d.update(cafe=1, cafeState={'folder': CAFE_DIR, 'state': 'idle', **(st or {})})
        ev("d => { window.__subput('t3/watch.json', d); return T3.readWatch(); }", d); pg.wait_for_timeout(300)
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); pg.wait_for_timeout(500); close_settings(pg)
    watch(cafe=False)
    ev("() => MapView.select('cafe')"); pg.wait_for_timeout(400); quiet(); pg.click('#cafeBreak'); pg.wait_for_timeout(400)
    ok('with a watcher from before the cafe, Break says to run the T3 setup again', bool(toast()) and not files(r'^t3/cafe-ask-'), toast())
    watch(); pg.wait_for_timeout(300)
    told = files(r'^t3/cafe\.json$')
    ok('the city tells the watcher that the cafe stands, the hour and the model', len(told) == 1 and told[0]['kind'] == 't3-cafe' and told[0]['on'] is True and told[0]['hour'] == '08:00' and told[0]['provider'] == 'claudeAgent' and told[0]['model'] == 'claude-sonnet-5-6' and told[0]['effort'] == 'medium', told)
    ev("() => persistNow()"); until(pg, lambda: len(files(r'^city/cafe\.json$')) == 1, 6000)
    cx = (files(r'^city/cafe\.json$') or [{}])[0]
    hana = next((l for l in cx.get('leaders', []) if l['name'] == 'Hana Harrow'), {})
    ok('and writes what Claude reads: the leaders, how each talks, what goes on in their buildings', cx.get('kind') == 'cafe-context' and cx['rules']['lines'] == 16 and cx['rules']['exchange'] == [2, 4] and hana.get('buildings', [{}])[0].get('next') == 'Draw the beds on a grid' and hana.get('howItTalks') == '' and 'theOneWatching' in cx and len(cx['lastTalk']) == 5, cx)
    ok('the regulars are marked, with what Gus knows of the streets', next(l for l in cx['leaders'] if l['name'] == 'Gus Grimsby').get('regular') is True and set(cx['streets']) == {'overdueTasks', 'tasksBetweenTheCityAndCleanStreets', 'clean'}, cx.get('streets'))
    quiet(); pg.click('#cafeBreak'); pg.wait_for_timeout(600)
    asks = files(r'^t3/cafe-ask-')
    ok('Break asks the watcher, naming nothing to say', len(asks) == 1 and asks[0]['kind'] == 't3-cafe-ask' and set(asks[0]) == {'app', 'kind', 'version', 'id', 'at'}, asks)
    ok('Claude\'s spark turns in a mug over the cafe, and its card says Claude is writing', 'brew' in bub(), bub())
    f0 = ev("() => MapView._bubblesOf('cafe').find(b => b.kind === 'brew').frame"); pg.wait_for_timeout(400)
    ok('the spark turns', any(ev("() => MapView._bubblesOf('cafe').find(b => b.kind === 'brew').frame") != f0 or pg.wait_for_timeout(120) for _ in range(6)))
    pg.screenshot(path=str(SHOTS / 'test148_brewing.png'))
    quiet(); pg.click('#cafeBreak'); pg.wait_for_timeout(300)
    ok('a second press asks nothing more', 'already writing' in toast() and len(files(r'^t3/cafe-ask-')) == 1, toast())
    n = ev("() => DB.city.cafeTalks.length")
    ev("(t) => window.__subput('inbox/2026-12-30-0800-cafe.json', t)", TALK); ev("() => ClaudeWork.pollNow()")
    until(pg, lambda: ev("() => DB.city.cafeTalks.length") == n + 1, 6000)
    ok('its talk comes through the inbox: kept as the newest, marked as one you asked for, the file put away', ev("() => DB.city.cafeTalks.length") == n + 1 and ev("() => DB.city.cafeTalks.slice(-1)[0].asked") is True and len(files(r'^inbox/done/2026-12-30-0800-cafe\.json$')) == 1 and not files(r'^inbox/2026'), ev("() => [...window.__sub.keys()].filter(k => k.startsWith('inbox'))"))
    ok('the mug goes, and a new break starts with the same coffee bubble', 'brew' not in bub() and state()['heard'] == 0)
    until(pg, lambda: bub() == ['cafe'] or state()['phase'] == 'play', 6000)
    ok('with its bubble', bub() == ['cafe'] or state()['phase'] == 'play', bub())
    quiet(); ev("() => window.__subput('inbox/2026-12-30-0900-cafe.json', { app: 'nullovation-city', kind: 'cafe-talk', version: 1, exchanges: [{ lines: [{ by: 'Nobody', text: 'x' }] }] })"); ev("() => ClaudeWork.pollNow()")
    until(pg, lambda: len(files(r'^inbox/rejected/')) == 1, 6000)
    ok('a talk the city cannot use is put aside, and said', len(files(r'^inbox/rejected/')) == 1, toast())
    # a run that failed
    quiet(); ev("() => Cafe.askBreak()"); pg.wait_for_timeout(500); at = ev("() => Date.now()")
    watch(st={'last': {'at': at + 50, 'ok': False, 'error': 'T3 is busy'}})
    ok('a run that did not end well is said once, and the mug goes', 'brew' not in bub(), toast())
    watch(st={'state': 'writing'})
    ok('while the watcher says Claude writes, as each morning, the mug shows', 'brew' in bub())
    watch()
    ok('a session of that run is the cafe\'s own, by its first words or its folder', ev(f"() => Cafe.owns({{ ask: '# Cafe talk', cwd: 'D:\\\\x' }}) && Cafe.owns({{ ask: 'hello', cwd: {json.dumps(CAFE_DIR + chr(92))} }}) && !Cafe.owns({{ ask: 'Fix the beds', cwd: 'D:\\\\x' }})"))
    # its part of Claude's week
    w_end = ev("() => Date.now() + 3 * 86400e3")
    watch(using=1, usage={'at': ev('() => Date.now()'), 'session': {'used': 10, 'resets': ev('() => Date.now() + 7200e3')}, 'week': {'used': 20, 'resets': w_end}, 'weeks': [], 'outs': [], 'parts': [{'folder': 'C:\\Users\\me\\garden', 'n': 975}], 'cafe': 25})
    ev("() => Cafe.openSettings()"); pg.wait_for_timeout(400)
    ok('its settings say how much of Claude the cafe took, counted on its own', '2.5%' in text('#cafeUsage') and '0.5%' in text('#cafeUsage'), text('#cafeUsage'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- how the leaders talk: from Claude, approved, and in the editor ----------
    quiet(); ev("() => window.__subput('inbox/2026-12-30-1000-talks.json', { app: 'nullovation-city', kind: 'leader-talks', version: 1, leaders: [{ name: 'hana harrow', talks: 'Slow and warm. Everything is a plant to her.' }, { name: 'Nobody', talks: 'x' }] })"); ev("() => ClaudeWork.pollNow()")
    until(pg, lambda: ev("() => (getLeader('ld_hana').talks || '')") != '', 6000)
    ok('how a leader talks, sent by Claude, lands in its editor, with Undo', ev("() => getLeader('ld_hana').talks") == 'Slow and warm. Everything is a plant to her.' and ev("() => !!document.querySelector('#toast .toast-act')"), toast())
    pg.click('#toast .toast-act'); pg.wait_for_timeout(300)
    ok('Undo takes it back', ev("() => getLeader('ld_hana').talks === undefined"))
    pg.click('#btnOpenLeaders'); pg.wait_for_timeout(400); ev("() => Leaders.edit('ld_hana')"); pg.wait_for_timeout(500)
    ok('the leader editor has How it talks, folded, between Leads and Voice', ev("() => document.querySelector('#ldTalksBody').hidden") and ev("() => { const a = [...document.querySelectorAll('#ldEdit .ld-form > .ld-field')].map(e => e.className); return a.findIndex(c => c.includes('ld-talks')) === a.findIndex(c => c.includes('ld-voice')) - 1; }"))
    pg.click('#ldTalksToggle'); pg.wait_for_timeout(200)
    ok('opened, the focus is in its field', ev("() => document.activeElement.id") == 'ldTalks')
    pg.keyboard.type('Short sentences. Never gushes.'); pg.wait_for_timeout(500)
    ok('what is typed is kept as it is typed, its start on the header', ev("() => getLeader('ld_hana').talks") == 'Short sentences. Never gushes.' and text('#ldTalksSum') == 'Short sentences. Never gushes.')
    pg.screenshot(path=str(SHOTS / 'test148_how_it_talks.png'))
    ev("() => persistNow()"); until(pg, lambda: any(l.get('howItTalks') == 'Short sentences. Never gushes.' for l in (files(r'^city/cafe\.json$') or [{'leaders': []}])[0]['leaders']), 6000)
    ok('and Claude reads it', any(l.get('howItTalks') == 'Short sentences. Never gushes.' for l in files(r'^city/cafe\.json$')[0]['leaders']))
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ev("() => { if (Leaders.isOpen()) Leaders.close(); }"); pg.wait_for_timeout(200)

    # ---------- Settings, T3: the hour and the model ----------
    open_settings(pg, 't3'); pg.wait_for_timeout(300)
    ok('Settings, T3 has the cafe: when Claude writes its talk, and on what', has('#cafeSet') and ev("() => document.querySelector('#cafeHour').value") == '08:00' and bot_words(pg, '#cafeModel') == 'Sonnet 5.6, Medium')
    pg.click('#cafeModel'); pg.wait_for_timeout(100)
    ok('its bot opens the list, with no Low', ev("() => [...document.querySelectorAll('#cafeBot [data-effort]')].map(b => b.dataset.effort)") == ['medium', 'high', 'xhigh', 'max'])
    pg.fill('#cafeHour', '07:30'); pg.dispatch_event('#cafeHour', 'change'); pg.keyboard.press('Escape'); pg.click('#cafeModel'); pg.click('#cafeBot [data-agent="claude-haiku-5-5"]'); pg.wait_for_timeout(150)
    ok('a model picked keeps the list open for its effort, though Settings drew its rows again', ev("() => document.activeElement.dataset.agent") == 'claude-haiku-5-5')
    pg.click('#cafeBot [data-effort="high"]'); pg.wait_for_timeout(500)
    ok('an effort closes it, the focus back on the bot', not has('#cafeBot .oc-agents') and ev("() => document.activeElement.id") == 'cafeModel')
    told = files(r'^t3/cafe\.json$')[0]
    ok('a change is kept with the city and told to the watcher', ev("() => DB.city.cafeHour") == '07:30' and ev("() => DB.city.cafeAgent") == {'model': 'claude-haiku-5-5', 'effort': 'high'} and (told['hour'], told['model'], told['effort']) == ('07:30', 'claude-haiku-5-5', 'high'), told)
    pg.screenshot(path=str(SHOTS / 'test148_settings.png'))
    close_settings(pg)
    ev("() => MapView.select('cafe')"); pg.wait_for_timeout(300)

    # ---------- a reload keeps it; taking it down ----------
    ev("() => persistNow()"); pg.wait_for_timeout(600); heard, n = state()['heard'], ev("() => DB.city.cafeTalks.length")
    pg.reload(); ready(pg, 2400)
    ok('after a reload the cafe stands where it stood, with its talks, the hour, and what was heard', ev("() => DB.city.cafe && DB.city.cafe.plot") == was and ev("() => DB.city.cafeTalks.length") == n and ev("() => DB.city.cafeHour") == '07:30' and state()['heard'] == heard and ev("() => getLeader('ld_hana').talks") == 'Short sentences. Never gushes.', state())
    ev("() => MapView.select('cafe')"); pg.wait_for_timeout(500); pg.click('#cafeGear'); pg.wait_for_timeout(400)
    ok('the gear on its card opens its settings, with what Settings, T3 changed', ev("() => document.querySelector('#cafeOwnHour').value") == '07:30' and bot_words(pg, '#cafeOwnModel') == 'Haiku 5.5, High')
    pg.screenshot(path=str(SHOTS / 'test148_own_settings.png'))
    pg.fill('#cafeOwnHour', '09:15'); pg.dispatch_event('#cafeOwnHour', 'change'); pg.click('#cafeOwnModel'); pg.click('#cafeOwnBot [data-effort="max"]')
    ok('and a change there is kept the same way', ev("() => [DB.city.cafeHour, DB.city.cafeAgent.effort]") == ['09:15', 'max'])
    pg.click('#cafeTakeDown'); pg.wait_for_timeout(500)
    ok('Take it down takes it off the map, its conversations kept, with Undo', ev("() => DB.city.cafe === null") and ev("() => DB.city.cafeTalks.length") == n and not has('#cafeSettings'), toast())
    pg.wait_for_timeout(1200)
    ok('and the leaders are out of the city with it', ev("() => Locals._test.list().length") == 0 and ev("() => Locals.on()") is False)
    pg.click('#toast .toast-act'); pg.wait_for_timeout(500)
    ok('Undo puts it back where it stood', ev("() => DB.city.cafe && DB.city.cafe.plot") == was)
    ev("() => { ArtStyle.setStyle('old'); }"); pg.wait_for_timeout(1200)
    ok('in the old art style no leader is on the map, as no critter is', ev("() => !Locals.on() && Locals._test.list().length === 0 && Traffic.items().every(i => i.kind !== 'leader')"))
    ev("() => { ArtStyle.setStyle('new'); }"); pg.wait_for_timeout(600)

    errs = [e for e in errors if 'favicon' not in e]
    print('no console errors' if not errs else 'CONSOLE ERRORS: ' + ' | '.join(errs[:6]))
    b.close()
