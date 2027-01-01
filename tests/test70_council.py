"""The City Council (0.2.15, Gus and Proxima as Leaders, Rounds 1 to 3): Gus, Proxima and Quill are leaders like the
others, seated once in every city, each with a position given out in the City Council from the Leaders panel; whoever
holds a position says its lines; an empty one goes unsaid, but for wizard rounds (the building's own leader) and the
buildings with no leader (the Worker). The secretary's desk (1.3.0) is one more: Proxima's, given once to a city seated
before it."""
import json
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, SHOTS, DATA, TEST_CITY, until, round_news, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg); pg.evaluate("() => News._test.whole(true)")
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    holders = lambda: ev("() => POSITION_IDS.map(id => (holderOf(id) || { id: '' }).id)")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; }")

    # ---------- seated once, in a new city (Round 1, P1, A2) ----------
    got = ev("() => DB.leaders.map(l => [l.id, l.name, l.role, l.color, l.ships, l.positions, l.portrait])")
    ok(f'a new city starts with Gus, Proxima and Quill as leaders, each with its position ({got})', got == [
        ['gus', 'Gus Grimsby', 'Garbage Man', '#F29A74', 'gus', ['garbage'], True],
        ['proxima', 'Proxima Pace', 'Productivity Inspector', '#8FD0F7', 'proxima', ['reports', 'noleader', 'secretary'], True],
        ['quill', 'Quill', 'The Pocket Wizard', '#8E5A9E', 'quill', ['rounds'], True]])
    ok('the city remembers it seated them', ev("() => DB.city.council") is True)
    ok('their own portraits are in the art store, as any leader\'s', ev("""async () => [await Store.getArt('leader:gus') === PORTRAITS.gus, await Store.getArt('leader:proxima') === PORTRAITS.proxima,
        await Store.getArt('leader:quill') === PORTRAITS.quill].every(Boolean)"""))
    ok('the six positions, in order, held as seated, and Reviews by nobody yet', holders() == ['gus', 'proxima', 'quill', 'proxima', 'proxima', ''])
    ok('the positions are named as the mock drew them', ev("() => POSITIONS.map(x => x.name)") == ['The garbage', 'The reports', 'Wizard rounds', SOME, SOME, SOME])
    ok('their own voices, now as leaders', ev("() => ['gus', 'proxima', 'quill'].every(k => JSON.stringify(Sound.voices.of('ld:' + k)) === JSON.stringify(Sound.voices.of(k)))"))
    pg.reload(); ready(pg); pg.evaluate("() => News._test.whole(true)")
    ok('a reload seats no one again', ev("() => DB.leaders.length") == 3 and holders() == ['gus', 'proxima', 'quill', 'proxima', 'proxima', ''])

    # ---------- the Leaders panel: one row for the council (Round 3, K1, 1 and 2) and the tooltip (Round 2, K1, 5) ----------
    ev("() => { Leaders.open(); Leaders.renderSection(); }"); pg.wait_for_timeout(300)
    row = ev("""() => { const r = document.querySelector('#ldCouncil'), l = document.querySelector('#ldList');
        return r ? [r.querySelector('b').textContent, r.querySelector('small').textContent, r.querySelectorAll('.cc-faces .ld-face').length,
          !!(r.compareDocumentPosition(l) & Node.DOCUMENT_POSITION_FOLLOWING)] : null; }""")
    ok(f'one row, The City Council, over the grid, with the faces of the leaders who hold positions, each once ({row})', row == [SOME, SOME, 3, True])
    tips = ev("() => ['gus', 'proxima', 'quill'].map(id => document.querySelector(`.ld-tile[data-id='${id}']`).title)")
    ok(f'a face\'s tooltip names the positions it holds ({tips})', tips == [SOME,
        SOME,
        SOME])
    pg.screenshot(path=str(SHOTS / '700-council-row.png'), clip=pg.query_selector('#leadersPanel').bounding_box())

    # ---------- the council: the positions side by side (Round 3, K1, 3) ----------
    pg.click('#ldCouncil'); pg.wait_for_timeout(300)
    seats = ev("() => [...document.querySelectorAll('.cc-seat')].map(s => [s.dataset.pos, s.querySelector('.cc-pos').textContent, s.querySelector('.cc-name').textContent, s.querySelector('.cc-what').textContent])")
    ok(f'a popup, The City Council, with the six positions side by side ({seats})', seats == [
        ['garbage', 'The garbage', 'Gus Grimsby', SOME],
        ['reports', 'The reports', 'Proxima Pace', SOME],
        ['rounds', 'Wizard rounds', 'Quill', SOME],
        ['noleader', SOME, 'Proxima Pace', 'Their news.'],
        ['secretary', SOME, 'Proxima Pace', SOME],
        ['reviews', SOME, SOME, SOME]])
    tops = ev("() => [...document.querySelectorAll('.cc-seat')].map(s => Math.round(s.getBoundingClientRect().top))")
    ok(f'side by side: one line of positions ({tops})', len(set(tops)) == 1)
    ok('the focus is on the first position', ev("() => document.activeElement.dataset.pos") == 'garbage')
    pg.screenshot(path=str(SHOTS / '701-council.png'), clip=pg.query_selector('.modal.panel').bounding_box())

    # ---------- giving a position (Round 3, K1, 4) ----------
    ev(f"""() => {{ const l = blankLeader({{ id: 'ld_lulu', name: 'Lulu', role: 'Happiness Specialist', color: '#F08BB4' }}); DB.leaders.push(l);
        setLeader(getProject('{gp}'), l.id); persistNow(); Leaders.refreshAll(); }}""")
    pg.click('.cc-seat[data-pos="garbage"]'); pg.wait_for_timeout(200)
    grid = ev("() => { const g = document.querySelector('#ccPick'); return g ? [g.querySelector('p').textContent, [...g.querySelectorAll('.ld-tile')].map(t => t.querySelector('.ld-tile-name').textContent), [...g.querySelectorAll('.ld-tile.on')].map(t => t.dataset.id)] : null; }")
    ok(f'a click on a position opens the leaders\' grid under them, No one first, its leader marked ({grid})', grid == ['Who holds the garbage?', ['No one', 'Gus Grimsby', 'Proxima Pace', 'Quill', 'Lulu'], ['gus']]
       and ev("() => document.querySelector('.cc-seat[data-pos=\"garbage\"]').getAttribute('aria-expanded')") == 'true')
    pg.screenshot(path=str(SHOTS / '702-council-giving.png'), clip=pg.query_selector('.modal.panel').bounding_box())
    quiet()
    pg.click('#ccPick .cc-opt[data-id="ld_lulu"]'); pg.wait_for_timeout(300)
    ok('a click picks: Lulu holds the garbage now, taken from Gus, the grid closed and the focus back on the position',
       holders()[0] == 'ld_lulu' and ev("() => getLeader('gus').positions") is None and not pg.is_visible('#ccPick')
       and ev("() => document.activeElement.dataset.pos") == 'garbage')
    ok('the council shows her there, and the row her face in his place', ev("() => document.querySelector('.cc-seat[data-pos=\"garbage\"] .cc-name').textContent") == 'Lulu'
       and ev("() => document.querySelectorAll('#ldCouncil .cc-faces .ld-face').length") == 3)
    ok('it is kept in the city', ev("async () => JSON.parse(await Store._test.text()).leaders.find(l => l.id === 'ld_lulu').positions") == ['garbage'])
    # one leader, several positions (Round 2, H1)
    pg.click('.cc-seat[data-pos="reports"]'); pg.wait_for_timeout(200); pg.click('#ccPick .cc-opt[data-id="ld_lulu"]'); pg.wait_for_timeout(300)
    ok('one leader may hold several positions', holders()[:2] == ['ld_lulu', 'ld_lulu'])

    # ---------- whoever holds a position says its lines (Round 1, D1a) ----------
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ev("() => Leaders.close()"); pg.wait_for_timeout(200)
    ev(f"() => {{ const t = getProject('{gp}').todos.find(x => !x.done); t.due = ymd(Date.now() - 3 * 864e5); changed(getProject('{gp}')); Garbage.refresh(); Gus.render(); }}")
    ev("() => Gus.say('The city is getting dirty! We should do something about it.')")
    until(pg, "() => Gus.isSaying()")
    g = ev("() => [document.querySelector('#gusSayName').textContent, document.querySelector('#gusSayRole').textContent, !!document.querySelector('#gusSayFace .ld-face.breathes'), document.querySelector('#gusSayText').textContent]")
    ok(f'the garbage\'s word comes in the bubble of whoever holds it: her face, breathing, her name and role ({g})', g[:3] == ['Lulu', 'Happiness Specialist', True] and 'getting dirty' in g[3])
    tile = ev("() => [...document.querySelectorAll('#newsList .news-tile')].map(t => [t.dataset.k, t.querySelector('.news-name').textContent])")
    ok(f'one face in News for her, the garbage and her building\'s news together ({tile})', [t for t in tile if t[1] == 'Lulu'] == [['ld:ld_lulu', 'Lulu']] and tile[0][0] == 'ld:ld_lulu')
    pg.screenshot(path=str(SHOTS / '703-garbage-holder.png'))
    ev("() => Gus.heard()")
    ev("() => { Proxima._test.forget(); Proxima.announce(DB.projects[0], { id: 'm_test', name: 'First release' }, 4); Proxima.open(); }"); pg.wait_for_timeout(300)
    px = ev("() => [Proxima.isSaying(), document.querySelector('#pxSayName').textContent, !document.querySelector('#pxSayRead').parentElement.hidden, !document.querySelector('#pxSayWhere').hidden]")
    ok(f'a street party is said by whoever holds the reports, with no Go to it, its building\'s name going there (Round 1, G1) ({px})', px == [True, 'Lulu', False, True])
    ev("() => Proxima.hush()")

    # ---------- an empty position goes unsaid (Round 3, K1, 5) ----------
    ev("() => Leaders.openCouncil()"); pg.wait_for_timeout(200)
    pg.click('.cc-seat[data-pos="garbage"]'); pg.wait_for_timeout(200); pg.click('#ccPick .ld-tile >> nth=0'); pg.wait_for_timeout(300)
    e = ev("() => { const s = document.querySelector('.cc-seat[data-pos=\"garbage\"]'); return [s.querySelector('.cc-name').textContent, s.querySelector('.cc-what').textContent, !!s.querySelector('.ld-none')]; }")
    ok(f'No one: a dashed face, and what goes unsaid ({e})', holders()[0] == '' and e == ['No one', SOME, True])
    pg.screenshot(path=str(SHOTS / '704-council-empty.png'), clip=pg.query_selector('.modal.panel').bounding_box())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ev("() => Gus.say('The city is filthy! This is unacceptable!')"); pg.wait_for_timeout(400)
    ok('with no one holding the garbage, nothing is said and no face shows for it', not ev("() => Gus.isSaying()") and not ev("() => Gus.shows()"))
    ev("() => { setHolder('reports', ''); Leaders.refreshAll(); Proxima._test.forget(); Proxima.check(); Proxima.announce(DB.projects[0], { id: 'm_two', name: 'Launch' }, 1); }")
    ok('with no one holding the reports, none comes to News, a party neither', ev("() => [Proxima.waiting(), Proxima._test.queue().length]") == [0, 0])
    ev("() => Reports.open()"); pg.wait_for_timeout(300)
    ok('Reports still has its card, saying no one holds them, no face on it', not ev("() => !!document.querySelector('#pxCard .ld-face')"))
    ev("() => Reports.close()")

    # ---------- the buildings with no leader: their holder, else the Worker (Round 3, N1) ----------
    ev(f"() => News.add(getProject('{nc}'), 'added', {{ what: '1 link' }})"); pg.wait_for_timeout(200)
    by = lambda: ev(f"() => News._test.say('{nc}').map(x => x.by)")
    ok(f'a building with no leader: its news from whoever holds that position, Proxima ({by()})', by() == ['Proxima Pace'])
    ev("() => { setHolder('noleader', ''); Leaders.refreshAll(); }")
    ok(f'with no one in it, the Worker brings it ({by()})', by() == ['Worker'])
    ev(f"() => MapView.select('{nc}')"); pg.wait_for_timeout(500)
    w = ev("() => { const l = document.querySelector('#bubble .b-leader'); return l ? [l.querySelector('.lc-nm').textContent, l.querySelector('.lc-role').textContent, !!l.querySelector('.ld-face svg')] : null; }")
    ok(f'the card shows as usual, with a leader\'s silhouette, Worker, No leader assigned ({w})', w == ['Worker', SOME, True])
    pg.screenshot(path=str(SHOTS / '705-worker.png'))
    ev("() => MapView.deselect()")

    # ---------- wizard rounds: their holder, else the building's own leader (Round 2, W1) ----------
    plan = ev(f"() => getProject('{gp}').todos[1].id")
    round_news(pg, gp, plan, 'Plans, Round 2'); pg.wait_for_timeout(200)
    rb = lambda: [x['by'] for x in ev(f"() => News._test.say('{gp}')") if x['type'] == 'wizard']
    ok(f'a round is said by whoever holds wizard rounds, Quill ({rb()})', rb() == ['Quill'])
    ev("() => { setHolder('rounds', ''); Leaders.refreshAll(); }")
    ok(f'with no one in it, by the building\'s own leader ({rb()})', rb() == ['Lulu'])
    ev("() => { setHolder('rounds', 'quill'); setHolder('garbage', 'gus'); setHolder('reports', 'proxima'); setHolder('noleader', 'proxima'); persistNow(); Leaders.refreshAll(); }")

    # ---------- Quill whatever his name (Round 1, A2) ----------
    ev("() => { getLeader('quill').name = 'The Wizard'; persistNow(); Leaders.refreshAll(); }")
    ok(f'renamed, Quill keeps the rounds and his own voice ({rb()})', rb() == ['The Wizard'] and ev("() => JSON.stringify(Sound.voices.of('ld:quill')) === JSON.stringify(Sound.voices.of('quill'))"))
    ev("() => { getLeader('quill').name = 'Quill'; persistNow(); }")

    # ---------- the editor: their own portrait back on Remove (Round 1, E1) ----------
    ev("() => { Leaders.open(); Leaders.edit('gus'); }"); pg.wait_for_timeout(300)
    ok('Gus opens in the leader editor like any leader: name, role, color, Leads, Voice and Delete',
       ev("() => [document.querySelector('#ldName').value, document.querySelector('#ldRole').value, !!document.querySelector('.ld-swatches'), !!document.querySelector('#ldLeadsToggle'), !!document.querySelector('#ldVoiceToggle'), !!document.querySelector('#ldDelete')]")
       == ['Gus Grimsby', 'Garbage Man', True, True, True, True])
    ok('with his own portrait there is nothing to remove', ev("() => document.querySelector('#ldFaceRemove').hidden") is True)
    ev("""async () => { await Store.putArt('leader:gus', PORTRAITS.proxima); await Leaders.loadAll(); Leaders.keep('gus', PORTRAITS.proxima, false); }""")
    ev("() => Leaders.edit('gus')"); pg.wait_for_timeout(400)
    ok('a portrait put in his place can be removed', ev("() => document.querySelector('#ldFaceRemove').hidden") is False)
    pg.hover('#ldFaceBtn'); pg.click('#ldFaceRemove'); pg.wait_for_timeout(500)
    ok('Remove brings his own portrait back, not a silhouette', ev("async () => (await Store.getArt('leader:gus')) === PORTRAITS.gus && getLeader('gus').portrait && Leaders.url('gus') === PORTRAITS.gus"))

    # ---------- Delete, as any leader; he does not come back (Round 1, D1, D1a) ----------
    ev("() => Leaders.edit('gus')"); pg.wait_for_timeout(300)
    pg.click('#ldDelete'); pg.wait_for_timeout(300)
    body = pg.text_content('#cfBody')
    pg.click('.backdrop.top .confirm-actions .btn-danger'); pg.wait_for_timeout(500)
    ok('deleted, the garbage has no one', not ev("() => !!getLeader('gus')") and holders()[0] == '')
    pg.reload(); ready(pg); pg.evaluate("() => News._test.whole(true)")
    ok('and a reload does not seat him again', not ev("() => !!getLeader('gus')") and ev("() => DB.leaders.length") == 3 and holders()[0] == '')

    # ---------- for Claude: the summary names each leader's positions ----------
    s = ev("() => ClaudeWork.citySummary().leaders.filter(l => l.positions)")
    ok(f'the city summary lists each leader\'s positions ({s})', s == [{'name': 'Proxima Pace', 'role': 'Productivity Inspector', 'projects': [], 'positions': ['The reports', SOME, SOME]},
        {'name': 'Quill', 'role': 'The Pocket Wizard', 'projects': [], 'positions': ['Wizard rounds']}])

    # ---------- the data: kept and checked ----------
    ok('a position held twice keeps its first leader', ev("() => sanitizeLeaders([{ id: 'a', name: 'A', positions: ['garbage', 'nope'] }, { id: 'b', name: 'B', positions: ['garbage', 'reports'] }]).map(l => l.positions || [])") == [['garbage'], ['reports']])
    ok('ships keeps only the three', ev("() => sanitizeLeaders([{ id: 'a', name: 'A', ships: 'gus' }, { id: 'b', name: 'B', ships: 'bob' }]).map(l => l.ships || '')") == ['gus', ''])
    # an existing city, with a leader named Quill, from before 0.2.15
    old = {'app': 'nullovation-city', 'version': 3, 'world': None, 'city': {}, 'leaders': [{'id': 'ld_q', 'name': 'quill', 'role': 'Wizard', 'color': '#8E5A9E'}, {'id': 'ld_t', 'name': 'Talal', 'role': 'Head', 'color': '#8FD0F7'}],
           'projects': json.loads(ev("() => JSON.stringify(DB.projects.slice(0, 1))"))}
    del old['world']
    (DATA / 'council-old-backup.json').write_text(json.dumps(old), encoding='utf-8')
    pg.set_input_files('#fileImport', str(DATA / 'council-old-backup.json')); pg.wait_for_timeout(400)
    pg.click('.confirm-actions .btn-danger'); pg.wait_for_timeout(1200)
    got = ev("() => DB.leaders.map(l => [l.id, l.ships || '', l.positions || []])")
    ok(f'a backup from before 0.2.15 is seated: its Quill takes his position, Gus and Proxima after its leaders ({got})',
       got == [['ld_q', 'quill', ['rounds']], ['ld_t', '', []], ['gus', 'gus', ['garbage']], ['proxima', 'proxima', ['reports', 'noleader', 'secretary']]] and ev("() => DB.city.council && DB.city.secretary") is True)

    # ---------- a city seated before the secretary's desk: it goes to Proxima once (The Secretary, Brainstorm 1) ----------
    before = lambda leaders: ev("""ls => { const was = [DB.leaders, DB.city.secretary]; DB.leaders = sanitizeLeaders(ls); DB.city.secretary = false;
        const first = Leaders.seat(), got = DB.leaders.map(l => l.positions || []), again = Leaders.seat(), flag = DB.city.secretary; [DB.leaders, DB.city.secretary] = was; return [first, got, again, flag]; }""", leaders)
    PRO = {'id': 'proxima', 'name': 'Whatever', 'ships': 'proxima', 'positions': ['reports']}
    ok('a city seated before it gives the desk to Proxima, whatever her name, and once', before([PRO]) == [True, [['reports', 'secretary']], False, True])
    ok('not where someone holds it, and to no one where she was deleted', before([PRO, {'id': 'a', 'name': 'A', 'positions': ['secretary']}])[1] == [['reports'], ['secretary']] and before([{'id': 'a', 'name': 'A'}])[1] == [[]])
    b.close()
print(errors or 'no console errors')
