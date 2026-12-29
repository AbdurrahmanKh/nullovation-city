"""Leaders (0.1.51): the city's characters who run its buildings. A leader holds a name, a role, a signature color and a
portrait; one leader per building, and one leader can run several. The side bar's Leaders section adds and edits them,
the more menu and the leader card pick a building's leader, and the face shows in the status card, the wheel's middle
and the project view. Claude's copies, the status brief and the city summary name them. Backups, the data file and a
project's export carry them, portraits included. Since 0.2.8 (Leaders View, Rounds 1 and 2) the Leaders panel and Pick a
leader are a grid of faces, the editor's face is the button, Leads folds with its buildings and a field to add one, and
Delete leader stands apart from Done."""
import json, pathlib, random
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY_NO_COUNCIL as TEST_CITY, DATA, ROOT, fixture

errors = []
def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)

GUS = str(ROOT / 'src' / 'portraits' / 'gus.png')
PROXIMA = str(ROOT / 'src' / 'portraits' / 'proxima.png')

# files a portrait refuses: not an image, over 1024 px, over 3 MB
DATA.mkdir(parents=True, exist_ok=True)
NOTES = DATA / 'leader-notes.txt'; NOTES.write_text('not a picture', encoding='utf-8')
BIG = DATA / 'leader-big.png'; HEAVY = DATA / 'leader-heavy.png'
from PIL import Image
if not BIG.exists(): Image.new('RGBA', (1100, 40), (90, 160, 150, 255)).save(BIG)
if not HEAVY.exists():
    rnd = random.Random(7)
    Image.frombytes('RGBA', (1000, 1000), bytes(rnd.getrandbits(8) for _ in range(4_000_000))).save(HEAVY)
# a portrait drawn small on a big see-through canvas, as Pro Flash's 128 px ones were (0.1.52): its figure from (19, 17)
# to (101, 111), with 16 px clear under it; and a tall photo with no see-through pixels
SMALL = DATA / 'leader-small.png'; TALL = DATA / 'leader-tall.jpg'
if not SMALL.exists():
    from PIL import ImageDraw
    im = Image.new('RGBA', (128, 128), (0, 0, 0, 0)); ImageDraw.Draw(im).rectangle((19, 17, 101, 111), fill=(120, 80, 160, 255)); im.save(SMALL)
if not TALL.exists(): Image.new('RGB', (100, 160), (200, 120, 90)).save(TALL, quality=95)
import base64
data_url = lambda path, kind: 'data:image/' + kind + ';base64,' + base64.b64encode(pathlib.Path(path).read_bytes()).decode()

def watch(pg):
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page(); watch(pg)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    toasted = lambda: ev("() => document.querySelector('#toast').classList.contains('show') ? document.querySelector('#toast').textContent : ''")
    quiet = lambda: ev("() => { const t = document.querySelector('#toast'); t.className = 'toast'; t.textContent = ''; }")
    lead = lambda pid: ev(f"() => getProject('{pid}').leader")
    def panel():
        """The Leaders panel, open on its list (0.1.61)."""
        ev("() => { if (!Leaders.isOpen()) document.querySelector('#btnOpenLeaders').click(); else if (Leaders.editing()) document.querySelector('#ldClose').click(); }"); pg.wait_for_timeout(200)
    def row(lid):
        panel(); pg.click(f'#ldList .ld-tile[data-id="{lid}"]'); pg.wait_for_timeout(250)
    leaders = lambda: ev("() => DB.leaders.map(l => [l.name, l.role, l.color, l.portrait, leaderProjects(l).map(p => p.name).sort()])")

    # ---------- the model ----------
    ok('twelve signature colors, each a #RRGGBB', ev("() => LEADER_COLORS.length === 12 && LEADER_COLORS.every(c => /^#[0-9A-F]{6}$/.test(c))"))
    bl = ev("() => { const l = blankLeader(); return [l.id.slice(0, 2), LEADER_COLORS.includes(l.color), l.portrait, l.name, l.role]; }")
    ok(f'a blank leader: an id, a color dealt from its id, no portrait, no name or role ({bl})', bl == ['ld', True, False, '', ''])
    ok('the same id always deals the same color', ev("() => blankLeader({ id: 'ld-x' }).color === blankLeader({ id: 'ld-x' }).color"))
    sl = ev("""() => sanitizeLeaders([{ id: 'a', name: '  Gus   Grimsby ', role: ' Garbage  Man ', color: '#f29a74', portrait: 1 },
        { id: 'a', name: '', role: 'r'.repeat(80), color: 'red' }, 'junk', null, { name: 'n'.repeat(80) }])""")
    ok('loading trims names and roles and keeps a good color, uppercased',
       sl[0]['name'] == 'Gus Grimsby' and sl[0]['role'] == 'Garbage Man' and sl[0]['color'] == '#F29A74' and sl[0]['portrait'] is True and sl[0]['id'] == 'a')
    ok('a second leader with the same id gets its own; no name reads as Leader; a bad color is dealt again; a role stops at 60',
       sl[1]['id'] != 'a' and sl[1]['name'] == 'Leader' and sl[1]['color'] in ev("() => LEADER_COLORS") and len(sl[1]['role']) == 60 and sl[1]['portrait'] is False)
    ok('what is not a leader is skipped, and a name stops at 60', len(sl) == 3 and len(sl[2]['name']) == 60)
    td = ev("""() => { const keepL = DB.leaders, keepP = DB.projects;
        DB.leaders = [{ id: 'k', name: 'Kept', role: '', color: '#F29A74', portrait: false }];
        DB.projects = [blankProject({ leader: 'k' }), blankProject({ leader: 'gone' })];
        tidyLeaders(); const out = DB.projects.map(p => p.leader);
        const line = [leaderLine(DB.projects[0]), leaderLine(DB.projects[1])];
        DB.leaders[0].role = 'Mayor'; line.push(leaderLine(DB.projects[0]));
        setLeader(DB.projects[1], 'nobody'); out.push(DB.projects[1].leader);
        DB.leaders = keepL; DB.projects = keepP; return [out, line]; }""")
    ok(f'a building whose leader is gone is left without one ({td[0]})', td[0] == ['k', '', ''])
    ok(f'Claude\'s line: the name, and the role when there is one; nothing without a leader ({td[1]})',
       td[1] == ['Leader: Kept', None, 'Leader: Kept, Mayor'])
    ok('a darker and a lighter shade of a signature color', ev("() => [shadeHex('#808080', -0.5), shadeHex('#808080', 0.5), shadeHex('#F29A74', 0)]") == ['#404040', '#C0C0C0', '#F29A74'])
    ok('the test city starts with no leaders and no building led', ev("() => DB.leaders.length === 0 && DB.projects.every(p => p.leader === '')"))

    # ---------- the Leaders panel (0.1.61): a button at the side bar's foot, beside All tasks ----------
    ok('the side bar has no Leaders section any more', ev("() => !document.querySelector('#sbLeaders, #leaderGrid, .ld-tile')"))
    foot = ev("""() => { const a = document.querySelector('#btnOpenAllTasks').getBoundingClientRect(), l = document.querySelector('#btnOpenLeaders').getBoundingClientRect(),
        r = document.querySelector('#btnOpenReports').getBoundingClientRect(); return { text: document.querySelector('#btnOpenLeaders').textContent.trim(), row: Math.round(a.top) === Math.round(l.top),
        beside: l.left > a.right, under: r.top > l.bottom - 1, icon: !!document.querySelector('#btnOpenLeaders svg') }; }""")
    ok(f'a Leaders button at the foot, beside All tasks, over Reports and Settings ({foot})', foot == {'text': 'Leaders', 'row': True, 'beside': True, 'under': True, 'icon': True})
    pg.click('#btnOpenLeaders'); pg.wait_for_timeout(250)
    sec = ev("""() => ({ shown: !document.querySelector('#leadersPanel').hidden, lists: !document.querySelector('#sbLists').hidden, title: document.querySelector('#ldTitle').textContent,
        btn: document.querySelector('#btnNewLeader').textContent.trim(), empty: (document.querySelector('#ldList .ld-empty') || {}).textContent, focus: document.activeElement.id })""")
    ok(f'it turns the side bar into the Leaders panel, as Reports does, with New leader at its top ({sec})', sec['shown'] and not sec['lists'] and sec['title'] == 'Leaders'
       and sec['btn'] == 'New leader' and sec['focus'] == 'leadersPanel')
    ok('with none, it says how to start', sec['empty'] == 'No leaders yet. Add one with a portrait, then give it a building.')
    pg.screenshot(path=str(SHOTS / '340-leaders-empty.png'), clip={'x': 0, 'y': 0, 'width': 300, 'height': 200})
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes it, the focus back on its button', ev("() => !Leaders.isOpen() && !document.querySelector('#sbLists').hidden && document.activeElement.id === 'btnOpenLeaders'"))
    ev("() => { Reports.open(); Leaders.open(); }"); pg.wait_for_timeout(200)
    ok('it shares the side bar with Reports and Settings: opening one closes the other', ev("() => Leaders.isOpen() && document.querySelector('#reports').hidden")
       and (ev("() => Settings.open()"), pg.wait_for_timeout(150), ev("() => !Leaders.isOpen() && !document.querySelector('#settings').hidden"))[2])
    ev("() => Settings.close()"); pg.wait_for_timeout(100)
    ev("() => AllTasks.open()"); pg.wait_for_timeout(150); panel()
    ok('SideBar Cleanup: All tasks, on the map since 0.1.64, stays open beside it', ev("() => Leaders.isOpen() && AllTasks.isOpen()"))
    ev("() => AllTasks.close()"); pg.wait_for_timeout(100)
    panel()

    # ---------- a new leader ----------
    g0 = ev(f"() => [getProject('{gp}').updatedAt, getProject('{gp}').activity.length]")
    pg.click('#btnNewLeader'); pg.wait_for_timeout(250)
    geo = ev("() => { const v = document.querySelector('#ldView').getBoundingClientRect(), w = document.querySelector('#mapWrap').getBoundingClientRect(); return [Math.round(v.left - w.left), Math.round(v.width), Math.round(v.height - w.height), document.querySelector('#mapWrap').contains(document.querySelector('#ldEdit'))]; }")
    ok(f'SideBar Cleanup: New leader opens the editor at level 1, a panel docked on the map\'s left like the project view ({geo})', pg.is_visible('.ld-panel') and pg.is_visible('#ldView')
       and geo == [0, 880, 0, True] and pg.text_content('#ldEditTitle') == 'New leader' and not ev("() => Panel.isOpen()"))
    ok('the list stays in the side bar beside it (level 0), with New leader', pg.is_visible('#ldList') and pg.is_visible('#btnNewLeader') and pg.text_content('#ldTitle') == 'Leaders')
    ok('the name has the focus', ev("() => document.activeElement.id") == 'ldName')
    sil = ev("() => { const f = document.querySelector('.ld-big .ld-face'); return { svg: !!f.querySelector('svg'), img: !!f.querySelector('img'), w: Math.round(f.getBoundingClientRect().width) }; }")
    ok(f'with no portrait, a silhouette on its signature color, 128 px ({sil})', sil['svg'] and not sil['img'] and sil['w'] == 128)
    FILE_TIP = 'A PNG, GIF, JPEG or WebP, up to 1024 px. 256 by 256 pixel art on a see-through background fits best.'
    fb = ev("() => { const b = document.querySelector('#ldFaceBtn'); return [b.getAttribute('aria-label'), b.title, !!b.querySelector('.ld-big .ld-face'), document.querySelector('#ldFaceRemove').hidden, document.querySelector('.ld-face-pen .ic').innerHTML === iconEl('plus', 14).innerHTML]; }")
    ok(f'the face is the button (Leaders View, P1): Upload portrait, a plus on its corner, no Remove yet, and what a portrait can be in its tooltip (N1) ({fb[0]}, {fb[3]})',
       fb == ['Upload portrait', 'Upload portrait. ' + FILE_TIP, True, True, True])
    ok('no portrait buttons or line under the face any more', ev("() => !document.querySelector('.ld-portrait-btns') && !document.querySelector('#ldEdit').textContent.includes('256 by 256')"))
    pg.click('#ldAdd'); pg.wait_for_timeout(150)
    ok('Add with no name asks for one and adds nothing', pg.is_visible('.ld-err') and pg.text_content('.ld-err') == 'Give the leader a name.' and ev("() => DB.leaders.length") == 0
       and ev("() => document.activeElement.id") == 'ldName')
    for f, want in ((NOTES, 'A portrait takes a PNG, GIF, JPEG or WebP.'),
                    (BIG, 'This image is 1100 by 40 px. A portrait is at most 1024 px; 256 by 256 is plenty.'),
                    (HEAVY, 'This image is over 3 MB. A portrait needs far less: 256 by 256 px is plenty.')):
        pg.set_input_files('.ld-panel input[type=file]', str(f)); pg.wait_for_timeout(300)
        ok(f'a portrait refuses {f.name}: "{pg.text_content(".ld-err")}"', pg.is_visible('.ld-err') and pg.text_content('.ld-err') == want
           and ev("() => !document.querySelector('.ld-big img')"))
    with pg.expect_file_chooser() as fc:
        pg.click('#ldFaceBtn')
    fc.value.set_files(GUS); pg.wait_for_timeout(400)
    up = ev("() => { const i = document.querySelector('.ld-big img'); return i ? { nat: i.naturalWidth, data: i.src.startsWith('data:image/png'), smooth: getComputedStyle(i).imageRendering } : null; }")
    ok(f'a click on the face picks the file; a PNG portrait shows in the panel, shrunk smooth ({up})', up and up['nat'] == 256 and up['data'] and up['smooth'] == 'auto')
    ok('the error goes; the face says Replace portrait, with a pencil on its corner, and Remove is there', not pg.is_visible('.ld-err')
       and ev("() => [document.querySelector('#ldFaceBtn').getAttribute('aria-label'), document.querySelector('#ldFaceRemove').hidden, document.querySelector('.ld-face-pen .ic').innerHTML === iconEl('pencil', 14).innerHTML]") == ['Replace portrait', False, True])
    pg.focus('#ldName'); pg.mouse.move(1430, 890); pg.wait_for_timeout(100)
    rest = ev("() => getComputedStyle(document.querySelector('#ldFaceRemove')).opacity")
    pg.hover('#ldFaceBtn'); pg.wait_for_timeout(100)
    hov = ev("() => getComputedStyle(document.querySelector('#ldFaceRemove')).opacity")
    rb, fbr = ev("() => [document.querySelector('#ldFaceRemove'), document.querySelector('#ldFaceBtn')].map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.right), Math.round(r.top), Math.round(r.bottom)]; })")
    ok(f'Remove, an x on the face\'s top corner, shows only while the face is pointed at ({rest}, {hov})', rest == '0' and hov == '1' and fbr[0] - 12 <= rb[0] <= fbr[0] and rb[1] - fbr[1] < 12)
    ok('nothing is added before Add', ev("() => DB.leaders.length") == 0)
    pg.fill('#ldName', 'Gus Grimsby'); pg.fill('#ldRole', 'Garbage Man')
    pg.click('.ld-swatch[title="#F29A74"]'); pg.wait_for_timeout(100)
    ok('a swatch picks the signature color, pressed', ev("() => document.querySelector('.ld-swatch[title=\"#F29A74\"]').getAttribute('aria-pressed')") == 'true'
       and ev("() => document.querySelectorAll('.ld-swatch[aria-pressed=\"true\"]').length") == 1)
    lh = ev("() => [document.querySelector('#ldLeadsToggle').getAttribute('aria-expanded'), document.querySelector('#ldLeadsBody').hidden, document.querySelector('#ldLeadsSum').textContent]")
    ok(f'Leads folds as Voice does, closed at first, its header saying what it leads (Leaders View, E1) ({lh})', lh == ['false', True, 'No building yet'])
    pg.click('#ldLeadsToggle'); pg.wait_for_timeout(100)
    sugs = lambda: ev("() => [...document.querySelectorAll('#ldAddList .ld-add-opt')].map(o => [o.querySelector('.qa-label').textContent, o.querySelector('.qa-note').textContent, o.classList.contains('on')])")
    ok('open: no building yet, and the field to add one, its list closed', ev("() => !document.querySelector('#ldLeadsChips .ld-chip') && document.querySelector('#ldAddList').hidden && document.querySelector('#ldAddBld').placeholder === 'Add a building'"))
    pg.click('#ldAddBld'); pg.wait_for_timeout(150)
    sg = sugs()
    ok(f'a click into it opens every building with who leads it, nothing highlighted, as the quick add\'s list (L1, L2) ({sg})', sg == [['Garden planner', 'No leader', False], ['Nullovation City', 'No leader', False]]
       and ev("() => document.querySelector('#ldAddList').classList.contains('qa-list') && document.querySelector('#ldAddBld').getAttribute('aria-expanded') === 'true'"))
    pg.keyboard.type('gard'); pg.wait_for_timeout(100)
    sg = sugs()
    ok(f'typing narrows it, the best fit ready for Enter ({sg})', sg == [['Garden planner', 'No leader', True]])
    pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    ad = ev("() => [[...document.querySelectorAll('#ldLeadsChips .ld-chip-name')].map(e => e.textContent), document.activeElement.id, document.querySelector('#ldAddBld').value, document.querySelector('#ldLeadsSum').textContent, [...document.querySelectorAll('#ldAddList .qa-label')].map(e => e.textContent)]")
    ok(f'Enter adds it, with its x; the field empties and keeps the focus, the list on the rest, the header naming it ({ad})', ad == [['Garden planner'], 'ldAddBld', '', 'Garden planner', ['Nullovation City']]
       and ev("() => !!document.querySelector('#ldLeadsChips .ld-chip .ld-chip-x[aria-label=\"Stop leading Garden planner\"]')"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('Esc closes the list first, the editor staying', ev("() => document.querySelector('#ldAddList').hidden") and pg.is_visible('.ld-panel'))
    pg.screenshot(path=str(SHOTS / '341-new-leader.png'))
    quiet(); pg.click('#ldAdd'); pg.wait_for_timeout(500)
    ok(f'Add adds it and goes back to the list, with a toast ({toasted()})', toasted() == 'Added Gus Grimsby, who leads Garden planner.' and not pg.is_visible('.ld-panel')
       and pg.is_visible('#ldList') and pg.text_content('#ldTitle') == 'Leaders')
    ok(f'the leader holds its name, role, color and portrait, and leads its building ({leaders()})',
       leaders() == [['Gus Grimsby', 'Garbage Man', '#F29A74', True, ['Garden planner']]])
    gid = ev("() => DB.leaders[0].id")
    ok('the portrait sits in the art store under leader: and its id', ev(f"async () => (await Store.getArt('leader:{gid}')) === Leaders.url('{gid}') && Leaders.url('{gid}').startsWith('data:image/png')"))
    ok('picking a leader is not work: Updated stays and nothing goes in Activity', ev(f"() => [getProject('{gp}').updatedAt, getProject('{gp}').activity.length]") == g0)
    tile = ev("""() => [...document.querySelectorAll('#ldList .ld-tile')].map(t => ({ name: t.querySelector('.ld-tile-name').textContent, img: !!t.querySelector('img'),
        w: Math.round(t.querySelector('.ld-face').getBoundingClientRect().width), under: t.querySelector('.ld-tile-name').getBoundingClientRect().top >= t.querySelector('.ld-face').getBoundingClientRect().bottom,
        title: t.title, focus: document.activeElement === t }))""")
    ok(f'the list is a grid of faces (Leaders View, S1): its face, 64 px, its name under it, its role and buildings in its tooltip, the focus on it ({tile})', len(tile) == 1 and tile[0]['name'] == 'Gus Grimsby'
       and tile[0]['img'] and tile[0]['w'] == 64 and tile[0]['under'] and tile[0]['title'] == 'Gus Grimsby, Garbage Man. Leads Garden planner.' and tile[0]['focus'])
    cols = ev("""() => { const ex = [0, 1, 2, 3].map(i => blankLeader({ name: 'Extra ' + i })); DB.leaders.push(...ex); Leaders.renderSection();
        const xs = [...document.querySelectorAll('#ldList .ld-tile')].map(t => Math.round(t.getBoundingClientRect().left));
        DB.leaders = DB.leaders.filter(l => !ex.includes(l)); Leaders.renderSection(); return xs; }""")
    ok(f'three across, the fourth starting the next line ({cols})', len(cols) == 5 and len(set(cols[:3])) == 3 and cols[3] == cols[0])
    ok('and the empty line goes', ev("() => !document.querySelector('#ldList .ld-empty')"))
    saved = ev("async () => { const d = JSON.parse(await Store._test.text()); return [d.version, (d.leaders || []).map(l => l.name), d.projects.find(p => p.name === 'Garden planner').leader === DB.leaders[0].id, 'portraitUrl' in (d.leaders[0] || {})]; }")
    ok(f'the city saves its leaders and each building\'s leader, the portrait apart ({saved})', saved == [3, ['Gus Grimsby'], True, False])
    pg.screenshot(path=str(SHOTS / '342-leaders-side.png'), clip={'x': 0, 'y': 0, 'width': 300, 'height': 260})

    # ---------- the status card ----------
    ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(700)
    sc = ev("""() => { const l = document.querySelector('#bubble .b-leader'); if (!l) return null;
        const t = document.querySelector('#bubble .b-title');
        return { name: l.querySelector('.lc-nm').textContent, role: l.querySelector('.lc-role').textContent, img: !!l.querySelector('.lc-face img'),
          w: Math.round(l.querySelector('.lc-face .ld-face').getBoundingClientRect().width), afterTitle: t.nextElementSibling === l }; }""")
    ok(f'the status card names the leader under the building\'s name, on the leader\'s card, with a 48 px face (0.1.57; 32 before) ({sc})', sc and sc['name'] == 'Gus Grimsby' and sc['role'] == 'Garbage Man'
       and sc['img'] and sc['w'] == 48 and sc['afterTitle'])
    pg.screenshot(path=str(SHOTS / '343-leader-status.png'))
    ev(f"() => MapView.select('{nc}')"); pg.wait_for_timeout(500)
    ok('a building with no leader shows no line', ev("() => !document.querySelector('#bubble .b-leader')"))
    ev("() => MapView.deselect()"); pg.wait_for_timeout(200)

    # ---------- the wheel's middle ----------
    left = ev("() => document.querySelector('#mapWrap').getBoundingClientRect().left")
    def right_click(pid):
        a = ev(f"() => MapView.anchors('{pid}')")
        pg.mouse.click(left + a['baseX'], a['baseY'] - 30, button='right'); pg.wait_for_timeout(350)
    ev("() => MapView.setCam({ x: 0, y: 260, z: 2 })"); pg.wait_for_timeout(300)
    right_click(gp)
    hub = ev("""() => { const h = document.querySelector('.wheel-hub'); if (!h) return null; const f = h.querySelector('.ld-face'), i = h.querySelector('img');
        return { has: h.classList.contains('has-leader'), img: !!i, round: f && getComputedStyle(f).borderRadius === '50%', w: f && Math.round(f.getBoundingClientRect().width),
          src: i && i.getAttribute('src'), label: document.querySelector('.wheel').getAttribute('aria-label'), pe: getComputedStyle(h).pointerEvents }; }""")
    ok(f'the wheel\'s middle shows the leader\'s face, round, 64 px ({ {k: v for k, v in (hub or {}).items() if k != "src"} })', hub and hub['has'] and hub['img'] and hub['round'] and hub['w'] == 64)
    ok('it is the leader\'s portrait', hub and hub['src'] == ev(f"() => Leaders.url('{gid}')"))
    ok('the wheel says who leads it, and a click in the middle still reaches the building', hub and hub['label'] == 'Shortcuts of Garden planner, led by Gus Grimsby' and hub['pe'] == 'none')
    pg.screenshot(path=str(SHOTS / '344-leader-wheel.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    right_click(nc)
    ok('a building with no leader keeps the middle empty', ev("() => { const h = document.querySelector('.wheel-hub'); return !!h && !h.classList.contains('has-leader') && h.children.length === 0; }"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- the leader's panel in the project view: its leader ----------
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(700)
    card = ev("""() => { const c = document.querySelector('#pvLeader'); if (!c) return null;
        return { name: c.querySelector('.ld-name').textContent, role: c.querySelector('.ch-who-n > span').textContent, img: !!c.querySelector('.ch-who-f img'),
          w: Math.round(c.querySelector('.ch-who-f .ld-face').getBoundingClientRect().width), change: !!c.querySelector('.ld-change'),
          face: (c.querySelector('#pvLeaderFace') || {}).title || '', pen: !!c.querySelector('#pvLeaderFace .lc-face-pen'),
          under: !!document.querySelector('.pv-scene') && (document.querySelector('.pv-scene').compareDocumentPosition(c) & Node.DOCUMENT_POSITION_FOLLOWING) > 0 }; }""")
    ok(f'the project view has its leader\'s panel under the building: the face, the name and the role; the face is the button, a pencil on its corner, and no Change (0.2.13, P10) ({card})', card and card['name'] == 'Gus Grimsby'
       and card['role'] == 'Garbage Man' and card['img'] and card['w'] == 84 and not card['change'] and card['face'] == 'Pick another leader, or edit Gus Grimsby' and card['pen'] and card['under'])
    pg.screenshot(path=str(SHOTS / '345-leader-card.png'))
    pg.click('#pvLeaderFace'); pg.wait_for_timeout(300)
    opts = ev("() => [...document.querySelectorAll('#pvSide .ld-opt')].map(o => [o.querySelector('.ld-tile-name').textContent, o.getAttribute('aria-pressed'), Math.round(o.querySelector('.ld-face').getBoundingClientRect().width), o.title])")
    ok(f'a click on the face opens the picker beside the view, the same grid of faces (Leaders View, X1): No leader and each leader, 64 px, the one in charge pressed ({opts})', pg.is_visible('#pvSide')
       and opts == [['No leader', 'false', 64, 'No leader: the building runs on its own.'], ['Gus Grimsby', 'true', 64, 'Gus Grimsby, Garbage Man.']]
       and ev("() => document.querySelector('#pvSide .ld-opts').classList.contains('ld-grid') && [...document.querySelectorAll('#pvSide .ld-opt')].every(o => o.classList.contains('ld-tile'))"))
    ok('with New leader and Edit beside them', ev("() => [...document.querySelectorAll('#pvSide .ld-pick-btns button')].map(b => b.textContent.trim())") == ['New leader', 'Edit Gus Grimsby'])
    pg.screenshot(path=str(SHOTS / '346-leader-picker.png'))

    # a second leader, made from the picker, with no portrait: it takes this building
    pg.click('#ldPickNew'); pg.wait_for_timeout(250)
    top = ev("() => { const r = document.querySelector('#pv').getBoundingClientRect(); return !!document.elementFromPoint(r.left + 200, r.top + 200).closest('#ldView'); }")
    ok('New leader from the picker opens the editor over the project view, the list in the side bar, with this building in Leads', pg.is_visible('.ld-panel') and ev("() => FullView.isOpen()") and top
       and ev("() => Leaders.isOpen()") and ev(f"() => !!document.querySelector('#ldLeadsChips .ld-chip[data-id=\"{gp}\"]') && document.querySelector('#ldLeadsSum').textContent === 'Garden planner'"))
    ok('Leads is open, as it was left (E1)', ev("() => document.querySelector('#ldLeadsToggle').getAttribute('aria-expanded')") == 'true')
    pg.click(f'#ldLeadsChips .ld-chip[data-id="{gp}"] .ld-chip-x'); pg.wait_for_timeout(150)
    sg = sugs()
    ok(f'its x takes it out; the focus goes to the field, whose list says Gus Grimsby leads it ({sg})', ev("() => document.activeElement.id") == 'ldAddBld'
       and sg == [['Garden planner', 'led by Gus Grimsby', False], ['Nullovation City', 'No leader', False]] and ev("() => document.querySelector('#ldLeadsSum').textContent") == 'No building yet')
    pg.click(f'#ldAddList .ld-add-opt[data-id="{gp}"]'); pg.wait_for_timeout(150)
    ok('a click on it adds it again', ev("() => [...document.querySelectorAll('#ldLeadsChips .ld-chip-name')].map(e => e.textContent)") == ['Garden planner'] and lead(gp) == gid)
    pg.fill('#ldName', 'Proxima Pace'); pg.fill('#ldRole', 'Productivity Inspector'); pg.click('.ld-swatch[title="#8FD0F7"]')
    quiet(); pg.press('#ldRole', 'Enter'); pg.wait_for_timeout(500)
    ok(f'Enter in the name or the role adds it too ({toasted()})', toasted() == 'Added Proxima Pace, who leads Garden planner.' and not pg.is_visible('.ld-panel'))
    pid = ev("() => DB.leaders.find(l => l.name === 'Proxima Pace').id")
    ok('it now leads the building; the picker closed for the editor (0.3.7, UX inspection, F10.3), and the side bar is back to its lists', lead(gp) == pid
       and not ev("() => !!document.querySelector('#pvSide .ld-pick')") and ev("() => !document.querySelector('#sbLists').hidden"))
    pg.click('#pvLeaderFace'); pg.wait_for_timeout(300)
    ok('opened again, the picker shows it pressed', ev("() => [...document.querySelectorAll('#pvSide .ld-opt')].map(o => o.getAttribute('aria-pressed'))") == ['false', 'false', 'true'])
    silc = ev("""() => { const f = document.querySelector('#pvLeader .ld-face'); return { svg: !!f.querySelector('svg'), img: !!f.querySelector('img'),
        bg: getComputedStyle(f).backgroundColor, fill: f.querySelector('svg').getAttribute('fill') }; }""")
    ok(f'with no portrait, the panel shows a silhouette on its signature color ({silc})', silc['svg'] and not silc['img'] and silc['bg'] == 'rgb(143, 208, 247)'
       and silc['fill'] == ev("() => shadeHex('#8FD0F7', -0.42)"))
    pg.screenshot(path=str(SHOTS / '347-leader-silhouette.png'), clip={'x': 300, 'y': 340, 'width': 480, 'height': 220})

    # picking: one leader for several buildings, from the more menu too
    quiet(); pg.click(f'#pvSide .ld-opt[data-id="{gid}"]'); pg.wait_for_timeout(300)
    ok(f'a click on a leader picks it, with a toast ({toasted()})', lead(gp) == gid and toasted() == 'Gus Grimsby leads Garden planner now.')
    ev(f"() => FullView.open('{nc}')"); pg.wait_for_timeout(600)
    pg.click('#pvMore'); pg.wait_for_timeout(150)
    ok('the more menu says Pick a leader for a building with none', 'Pick a leader' in ev("() => [...document.querySelectorAll('.pv-menu-item')].map(e => e.textContent)"))
    pg.click('.pv-menu-item >> text=Pick a leader'); pg.wait_for_timeout(300)
    gus_opt = ev(f"() => document.querySelector('#pvSide .ld-opt[data-id=\"{gid}\"]').title")
    ok(f'the picker says where a leader already leads, in its tooltip ({gus_opt})', gus_opt == 'Gus Grimsby, Garbage Man. Also leads 1 building.')
    quiet(); pg.click(f'#pvSide .ld-opt[data-id="{gid}"]'); pg.wait_for_timeout(300)
    ok('one leader can lead several buildings', lead(nc) == gid and leaders()[0][4] == ['Garden planner', 'Nullovation City'])
    pg.click('#pvMore'); pg.wait_for_timeout(150)
    ok('the more menu then names the leader', ev("() => [...document.querySelectorAll('.pv-menu-item')].map(e => e.textContent)")[1] == 'Leader: Gus Grimsby')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    ok('its face in the Leaders panel names the buildings it leads, in its tooltip', ev(f"() => document.querySelector('#ldList .ld-tile[data-id=\"{gid}\"]').title") == 'Gus Grimsby, Garbage Man. Leads Garden planner, Nullovation City.')
    quiet(); pg.click('#pvSide .ld-opt[data-id=""]'); pg.wait_for_timeout(300)
    ok(f'No leader leaves the building without one ({toasted()})', lead(nc) == '' and toasted() == 'Nullovation City has no leader now.')
    emp = ev("() => { const c = document.querySelector('#pvLeader'); return [c.querySelector('.ld-name').textContent, !!c.querySelector('#pvLeaderFace'), c.querySelector('#chPick').textContent]; }")
    ok(f'and its panel offers to pick one, under whoever speaks for it ({emp})', emp == ['Worker', False, 'Pick a leader'])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    pg.click('#chPick'); pg.wait_for_timeout(300)
    ok('a click on it opens the picker', pg.is_visible('#pvSide') and ev("() => document.querySelectorAll('#pvSide .ld-opt').length") == 3)
    ok('none of this is work', ev(f"() => getProject('{nc}').activity.some(e => /leader/i.test(e.text))") is False)
    pg.keyboard.press('Escape'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)

    # ---------- editing: every change applies at once ----------
    row(gid)
    ok('a click on a leader opens it to edit, at level 1', pg.is_visible('.ld-panel') and pg.text_content('#ldEditTitle') == 'Leader: Gus Grimsby' and pg.is_visible('#ldDelete') and pg.is_visible('#ldDone'))
    ok('SideBar Cleanup: its face in the list is marked while it is edited', ev(f"() => document.querySelector('#ldList .ld-tile[data-id=\"{gid}\"]').getAttribute('aria-current')") == 'true'
       and ev("() => document.querySelectorAll('#ldList .ld-tile[aria-current]').length") == 1)
    lay = ev("() => { const f = document.querySelector('.ld-big').getBoundingClientRect(), n = document.querySelector('#ldName').getBoundingClientRect(), l = document.querySelector('.ld-leads').getBoundingClientRect(); return [n.left > f.right, Math.abs(n.top - f.top) < 40, l.top > f.bottom]; }")
    ok(f'with the room, the name, role and color sit beside the face, and the buildings it leads under them ({lay})', lay == [True, True, True])
    wd = ev("() => ['#ldName', '#ldRole'].map(s => Math.round(document.querySelector(s).getBoundingClientRect().width))")
    ok(f'Name and Role are at most 460 px wide (Leaders View, E1) ({wd})', wd == [460, 460])
    ok('its building in Leads', ev("() => [...document.querySelectorAll('#ldLeadsChips .ld-chip-name')].map(e => e.textContent)") == ['Garden planner'])
    ft = ev("() => { const d = document.querySelector('#ldDelete').getBoundingClientRect(), o = document.querySelector('#ldDone').getBoundingClientRect(), e = document.querySelector('#ldEdit').getBoundingClientRect(); return [Math.round(d.left - e.left), Math.round(e.right - o.right), Math.round(o.left - d.right) > 300]; }")
    ok(f'Delete leader at the foot\'s left, Done at its right, apart (D1) ({ft})', ft[0] < 10 and ft[1] < 10 and ft[2])
    tx = ev("() => document.querySelector('#ldEdit').textContent")
    ok('the lines on one leader per building and on saving are gone (Round 2, N1)', 'One leader per building' not in tx and 'Changes save as you make them' not in tx and not ev("() => !!document.querySelector('.ld-saves')"))
    pg.fill('#ldName', 'Gus'); pg.fill('#ldRole', 'Chief of the cleanup crew'); pg.wait_for_timeout(300)
    ok('the name and role change as they are typed', leaders()[0][:2] == ['Gus', 'Chief of the cleanup crew'])
    pg.click('.ld-swatch[title="#F2C75C"]'); pg.wait_for_timeout(250)
    ok('so does the color', leaders()[0][2] == '#F2C75C')
    pg.fill('#ldName', ''); pg.press('#ldName', 'Tab'); pg.wait_for_timeout(200)
    ok('an emptied name reads as Leader', leaders()[0][0] == 'Leader')
    pg.fill('#ldName', 'Gus Grimsby'); pg.wait_for_timeout(200)
    pg.click('#ldAddBld'); pg.keyboard.type('null'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok('adding a building gives it the leader at once', lead(nc) == gid)
    pg.click(f'#ldLeadsChips .ld-chip[data-id="{nc}"] .ld-chip-x'); pg.wait_for_timeout(200)
    ok('and its x takes it away, the focus on the next one\'s x', lead(nc) == '' and ev(f"() => document.activeElement === document.querySelector('#ldLeadsChips .ld-chip[data-id=\"{gp}\"] .ld-chip-x')"))
    pg.hover('#ldFaceBtn'); pg.click('#ldFaceRemove'); pg.wait_for_timeout(300)
    ok('Remove takes the portrait out of the art store, back to the silhouette', ev(f"async () => !(await Store.getArt('leader:{gid}')) && !DB.leaders[0].portrait && !Leaders.url('{gid}')")
       and ev("() => !!document.querySelector('.ld-big svg')") and ev("() => document.activeElement.id === 'ldFaceBtn' && document.querySelector('#ldFaceRemove').hidden"))
    pg.set_input_files('.ld-panel input[type=file]', GUS); pg.wait_for_timeout(500)
    ok('a portrait uploaded while editing is kept at once', ev(f"async () => DB.leaders[0].portrait && (await Store.getArt('leader:{gid}')) === Leaders.url('{gid}')"))
    pg.click('#ldDone'); pg.wait_for_timeout(300)
    ok('Done goes back to the list, which already shows the changes, the focus on the leader', not pg.is_visible('.ld-panel')
       and ev(f"() => document.querySelector('#ldList .ld-tile[data-id=\"{gid}\"] .ld-tile-name').textContent") == 'Gus Grimsby'
       and ev(f"() => document.activeElement === document.querySelector('#ldList .ld-tile[data-id=\"{gid}\"]')"))
    row(gid)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc in the editor goes back to the list, and again closes the panel', ev("() => Leaders.isOpen() && !Leaders.editing()")
       and (pg.keyboard.press('Escape'), pg.wait_for_timeout(200), ev("() => !Leaders.isOpen()"))[2])

    # ---------- framing (0.1.52): every portrait fills its frame by its figure ----------
    urls = {'small': data_url(SMALL, 'png'), 'gus': data_url(GUS, 'png'), 'tall': data_url(TALL, 'jpeg'), 'gif': data_url(fixture('test-live.gif'), 'gif')}
    fr = ev("""async (u) => { const out = {}; for (const [k, v] of Object.entries(u)) out[k] = await Leaders.measure(v); return out; }""", urls)
    sm = fr['small']
    ok(f'a portrait drawn small is framed by its figure: a square round it, its foot on the frame\'s foot ({ {k: round(v, 2) for k, v in sm.items()} })',
       abs(sm['s'] - 95 / 0.97) < 0.01 and abs(sm['y'] + sm['s'] - 112) < 0.01 and abs(sm['x'] + sm['s'] / 2 - (19 + 83 / 2)) < 0.01 and sm['w'] == 128)
    ok(f'Gus, who fills his canvas, keeps his framing within 1% ({round(fr["gus"]["s"], 1)} of 256)', 253 <= fr['gus']['s'] <= 259)
    ok(f'a picture with no see-through pixels is cropped square, from the top when tall ({fr["tall"]})', fr['tall'] == {'x': 0, 'y': 0, 's': 100, 'w': 100, 'h': 160})
    shown = ev("""(u) => { const l = blankLeader({ color: '#B9A3E3' }), box = document.createElement('div');
        box.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;display:flex;gap:8px';
        const faces = [Leaders.face(l, 64, { url: u.small }), Leaders.face(l, 128, { url: u.small }), Leaders.face(l, 64, { url: u.gus }), Leaders.face(l, 64, { url: u.gif })];
        box.append(...faces); document.body.append(box);
        const fig = (f, x0, y0, x1, y1) => { const i = f.querySelector('img'), r = i.getBoundingClientRect(), F = f.getBoundingClientRect(), k = r.width / i.naturalWidth;
          const by = new DOMMatrix(getComputedStyle(i).transform).m42;     // the breath (0.1.62): measured in its place, a pixel up from rest
          return { top: r.top - by + y0 * k - F.top, bottom: r.top - by + y1 * k - F.top, left: r.left + x0 * k - F.left, right: r.left + x1 * k - F.left, size: F.width,
            render: getComputedStyle(i).imageRendering, src: i.getAttribute('src').slice(0, 15), by, breathes: f.classList.contains('breathes') }; };
        const out = [fig(faces[0], 19, 17, 102, 112), fig(faces[1], 19, 17, 102, 112), fig(faces[2], 6, 8, 250, 256), fig(faces[3], 0, 0, 1, 1)];
        box.remove(); return out; }""", urls)
    a, big, g, gif = shown
    ok(f'on screen it fills the face: the figure 97% of its height, its foot on the face\'s foot, centred ({round(a["top"], 1)} to {round(a["bottom"], 1)} of 64)',
       abs((a['bottom'] - a['top']) - 0.97 * 64) < 0.5 and abs(a['bottom'] - 64) < 0.5 and abs((a['left'] + a['right']) / 2 - 32) < 0.5)
    ok(f'grown past its own size it stays in whole pixels; shrunk it is smooth ({big["render"]}, {g["render"]})', big['render'] == 'pixelated' and g['render'] == 'auto'
       and abs(big['bottom'] - 128) < 0.5)
    ok('Gus\'s figure still fills his face, foot on the foot', abs(g['bottom'] - 64) < 0.5 and g['top'] < 4)
    ok('an animated GIF stays the GIF itself, framed by its first frame', gif['src'] == 'data:image/gif;')
    ok(f'and every face breathes (0.1.62): the figure a pixel low at rest, in its place as it breathes in ({[x["by"] for x in shown]})', all(x['breathes'] and x['by'] in (0, 1) for x in shown))
    sizes = ev("""(u) => { const l = blankLeader({ color: '#B9A3E3' }), box = document.createElement('div');
        box.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;display:flex;gap:8px';
        const faces = [Leaders.face(l, 96, { url: u.small }), Leaders.face(l, 48, { url: u.small }), Leaders.face(l, 96, { url: u.gus }), Leaders.face(l, 48, { url: u.gus })];
        box.append(...faces); document.body.append(box);
        const fig = (f, y0, y1) => { const i = f.querySelector('img'), r = i.getBoundingClientRect(), F = f.getBoundingClientRect(), k = r.width / i.naturalWidth;
          const by = new DOMMatrix(getComputedStyle(i).transform).m42;
          return { size: Math.round(F.width), top: r.top - by + y0 * k - F.top, bottom: r.top - by + y1 * k - F.top, render: getComputedStyle(i).imageRendering }; };
        const out = [fig(faces[0], 17, 112), fig(faces[1], 17, 112), fig(faces[2], 8, 256), fig(faces[3], 8, 256)];
        box.remove(); return out; }""", urls)
    ok(f'at the leader card\'s 96 px and the status card\'s 48 px (0.1.57) the figure still fills the face, foot on the foot, shrunk smooth ({[(s["size"], round(s["top"], 1), round(s["bottom"], 1)) for s in sizes]})',
       [s['size'] for s in sizes] == [96, 48, 96, 48] and all(abs(s['bottom'] - s['size']) < 0.5 for s in sizes)
       and abs((sizes[0]['bottom'] - sizes[0]['top']) - 0.97 * 96) < 0.5 and abs((sizes[1]['bottom'] - sizes[1]['top']) - 0.97 * 48) < 0.5
       and all(s['render'] == 'auto' for s in sizes))
    row(pid)
    pg.set_input_files('.ld-panel input[type=file]', str(SMALL)); pg.wait_for_timeout(500)
    up = ev(f"""async () => {{ const u = Leaders.url('{pid}'), i = document.querySelector('.ld-big img');
        return {{ same: (await Store.getArt('leader:{pid}')) === u, framed: !!i && i.classList.contains('framed'), w: i && Math.round(parseFloat(i.style.width)),
          card: !!document.querySelector('#pvLeader') }}; }}""")
    ok(f'uploaded, the small portrait fills the panel\'s face, and the file is kept as it came ({up})', up['same'] and up['framed'] and up['w'] == round(128 * 128 / (95 / 0.97)))
    pg.screenshot(path=str(SHOTS / '348-leader-framed.png'), clip={'x': 0, 'y': 0, 'width': 300, 'height': 330})
    pg.hover('#ldFaceBtn'); pg.click('#ldFaceRemove'); pg.wait_for_timeout(300)
    pg.click('#ldDone'); pg.wait_for_timeout(300)
    ok('and removed again, as it was', ev(f"() => !getLeader('{pid}').portrait"))

    # ---------- Claude knows the leader ----------
    cl = ev(f"""() => {{ const p = getProject('{gp}'), t = p.todos.find(t => !t.done), m = p.milestones[0];
        const n = {{ id: 'n1', title: 'Idea', text: 'Some text', at: Date.now() }};
        return {{ task: taskForClaude(p, t).split('\\n').slice(0, 3), note: noteForClaude(p, n).split('\\n').slice(0, 3), ms: milestoneForClaude(p, m).split('\\n').slice(0, 3),
          status: projectStatus(p).split('\\n').slice(0, 2), brief: statusBrief().includes('## Garden planner\\nLeader: Gus Grimsby, Chief of the cleanup crew.'),
          other: [taskForClaude(getProject('{nc}'), getProject('{nc}').todos[0]), projectStatus(getProject('{nc}'))].some(s => s.includes('Leader:')) }}; }}""")
    LINE = 'Leader: Gus Grimsby, Chief of the cleanup crew'
    ok(f'Copy task names the leader after the project ({cl["task"][1:]})', cl['task'][2] == LINE and cl['task'][1] == 'Project: Garden planner')
    ok('so do a note\'s and a milestone\'s copies', cl['note'][2] == LINE and cl['ms'][2] == LINE)
    ok(f'the project\'s status, and so the status brief ({cl["status"]})', cl['status'] == ['## Garden planner', LINE + '.'] and cl['brief'])
    ok('a building with no leader has no Leader line', cl['other'] is False)
    sm = ev("() => { const s = ClaudeWork.citySummary(); return { leaders: s.leaders, gp: s.projects.find(p => p.name === 'Garden planner').leader, nc: s.projects.find(p => p.name === 'Nullovation City').leader }; }")
    ok(f'the city summary lists the leaders with what they lead ({sm["leaders"]})', sm['leaders'] == [{'name': 'Gus Grimsby', 'role': 'Chief of the cleanup crew', 'projects': ['Garden planner']},
       {'name': 'Proxima Pace', 'role': 'Productivity Inspector', 'projects': []}])
    ok('and each project its leader, or null', sm['gp'] == {'name': 'Gus Grimsby', 'role': 'Chief of the cleanup crew'} and sm['nc'] is None)
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    pg.click('#pvNextClaude'); pg.click('.oc-panel .oc-tile[data-kind="copy"]')   # Copy, in Open in Claude's panel (0.1.63)
    pg.wait_for_timeout(300)
    clip = ev("() => navigator.clipboard.readText()").replace('\r\n', '\n')
    ok('Copy task under What is next carries it', LINE in clip.split('\n')[:4])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # ---------- a reload ----------
    pg.reload(); pg.wait_for_timeout(2200)
    ok('after a reload: the leaders, their buildings and colors', leaders() == [['Gus Grimsby', 'Chief of the cleanup crew', '#F2C75C', True, ['Garden planner']],
       ['Proxima Pace', 'Productivity Inspector', '#8FD0F7', False, []]])
    panel()
    ok('the portrait comes back from the art store, in the Leaders panel', ev("() => { const t = document.querySelector('#ldList .ld-tile img'); return !!t && t.src.startsWith('data:image/png'); }"))
    ev("() => Leaders.close(false)")
    ev(f"() => MapView.select('{gp}')"); pg.wait_for_timeout(600)
    ok('and in the status card', ev("() => !!document.querySelector('#bubble .b-leader img')"))
    ev("() => MapView.deselect()")

    # ---------- a backup carries the leaders, portraits inline ----------
    pg.click('#btnOpenSettings'); pg.click('#setTabs [data-tab="saving"]'); pg.wait_for_timeout(150)
    with pg.expect_download() as dl:
        pg.click('#btnExport')
    bk = json.loads(pathlib.Path(dl.value.path()).read_text(encoding='utf-8'))
    (DATA / 'backup-leaders.json').write_text(json.dumps(bk), encoding='utf-8')
    bl = [(l['name'], l['role'], l['color'], l['portrait'], l.get('portraitUrl', '')[:22]) for l in bk.get('leaders', [])]
    ok(f'a backup carries every leader, the portrait inline ({bl})', bl == [('Gus Grimsby', 'Chief of the cleanup crew', '#F2C75C', True, 'data:image/png;base64,'), ('Proxima Pace', 'Productivity Inspector', '#8FD0F7', False, '')])
    ok('and each building\'s leader', {pp['name']: pp.get('leader') for pp in bk['projects']} == {'Garden planner': gid, 'Nullovation City': ''})
    pg.click('#setBack'); pg.wait_for_timeout(150)

    # ---------- a project's export carries its leader ----------
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    pg.click('#pvMore')
    with pg.expect_download() as dl:
        pg.click('.pv-menu-item >> text=Export this project')
    one = json.loads(pathlib.Path(dl.value.path()).read_text(encoding='utf-8'))
    (DATA / 'one-project-leader.json').write_text(json.dumps(one), encoding='utf-8')
    ld = one.get('leader') or {}
    ok(f'Export this project carries its leader: name, role, color, voice (0.2.4: a new leader starts on one) and portrait ({ {k: (v[:22] if isinstance(v, str) else v.get("from")) for k, v in ld.items()} })', ld.get('name') == 'Gus Grimsby' and ld.get('role') == 'Chief of the cleanup crew'
       and ld.get('color') == '#F2C75C' and ld.get('portraitUrl', '').startswith('data:image/png') and isinstance(ld.get('voice'), dict) and bool(ld['voice'].get('from')))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    n0 = ev("() => DB.leaders.length")
    pg.set_input_files('#fileImport', str(DATA / 'one-project-leader.json')); pg.wait_for_timeout(800)
    cp = ev("() => DB.projects.filter(p => p.name === 'Garden planner').map(p => p.leader)")
    ok('imported into the same city, it keeps the leader of the same name, adding none', ev("() => DB.leaders.length") == n0 and cp == [gid, gid])

    # ---------- deleting a leader ----------
    row(gid)
    pg.click('#ldDelete'); pg.wait_for_timeout(250)
    body = pg.text_content('#cfBody')
    ok(f'Delete leader asks first, naming what happens ({body})', pg.text_content('#cfTitle') == 'Delete Gus Grimsby?'
       and body == 'Their 2 buildings keep running, with no leader. The portrait is removed from this browser.')
    pg.click('.backdrop.top .confirm-actions .btn:not(.btn-danger)'); pg.wait_for_timeout(200)
    ok('Cancel keeps it', ev("() => DB.leaders.length") == n0 and pg.is_visible('.ld-panel'))
    pg.click('#ldDelete'); pg.wait_for_timeout(250)
    quiet(); pg.click('.backdrop.top .btn-danger'); pg.wait_for_timeout(400)
    ok(f'confirmed, it goes, with a toast, back to the list ({toasted()})', toasted() == 'Deleted Gus Grimsby.' and not pg.is_visible('.ld-panel') and leaders() == [['Proxima Pace', 'Productivity Inspector', '#8FD0F7', False, []]]
       and pg.is_visible('#ldList') and not ev(f"() => !!document.querySelector('#ldList .ld-tile[data-id=\"{gid}\"]')"))
    ok('its buildings keep running with no leader, and its portrait leaves the art store',
       ev("() => DB.projects.every(p => p.leader === '')") and ev(f"async () => !(await Store.getArt('leader:{gid}'))"))
    row(pid); pg.click('#ldDelete'); pg.wait_for_timeout(250)
    ok('a leader with no building and no portrait: "Nothing else changes."', pg.text_content('#cfBody') == 'Nothing else changes.')
    pg.click('.backdrop.top .btn-danger'); pg.wait_for_timeout(400)
    ok('with the last one gone, the panel says how to start again', ev("() => DB.leaders.length === 0 && !!document.querySelector('#ldList .ld-empty')"))

    # ---------- a saved building whose leader is missing ----------
    ev("async () => { const d = JSON.parse(await Store._test.text()); d.projects[0].leader = 'ld-missing'; await Store._test.put(JSON.stringify(d)); }")
    pg.reload(); pg.wait_for_timeout(2000)
    ok('a saved building whose leader is not in the city loads with none', ev("() => DB.projects.every(p => p.leader === '')"))
    # on a narrow window the Leaders panel opens in the drawer, as All tasks does (0.1.61)
    pg.set_viewport_size({'width': 700, 'height': 800}); pg.wait_for_timeout(300)
    pg.click('#menuToggle'); pg.wait_for_timeout(300)
    pg.click('#btnOpenLeaders'); pg.wait_for_timeout(300)
    nar = ev("() => { const p = document.querySelector('#leadersPanel').getBoundingClientRect(); return [document.querySelector('#menu').classList.contains('open'), Leaders.isOpen(), Math.round(p.right) <= 700, document.documentElement.scrollWidth <= 700]; }")
    ok(f'on a narrow window it opens in the drawer, with nothing past its edge ({nar})', nar == [True, True, True, True])
    pg.click('#btnNewLeader'); pg.wait_for_timeout(250)
    ok('and the editor covers the map, the drawer closing, with nothing past its edge', ev("() => { const e = document.querySelector('#ldView').getBoundingClientRect(); return !document.querySelector('#ldView').hidden && Math.round(e.right) <= 700 && e.width > 600 && !document.querySelector('#menu').classList.contains('open') && document.querySelector('#ldView').scrollWidth <= document.querySelector('#ldView').clientWidth + 1; }"))
    pg.screenshot(path=str(SHOTS / '349-leaders-narrow.png'))
    b.close()

# ---------- a fresh browser: the backup and the project file bring their leaders ----------
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900})
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page(); watch(pg)
    pg.goto(FILE); pg.wait_for_timeout(1800)
    ev = pg.evaluate
    pg.set_input_files('#fileImport', str(DATA / 'one-project-leader.json')); pg.wait_for_timeout(800)
    nl = ev("() => DB.leaders.map(l => [l.name, l.role, l.color, l.portrait])")
    ok(f'a project file into a city without its leader brings the leader, portrait and all ({nl})', nl == [['Gus Grimsby', 'Chief of the cleanup crew', '#F2C75C', True]]
       and ev("async () => { const l = DB.leaders[0]; return (await Store.getArt('leader:' + l.id)) === Leaders.url(l.id) && DB.projects.filter(p => p.leader === l.id).length === 1; }"))
    pg.set_input_files('#fileImport', str(DATA / 'backup-leaders.json')); pg.wait_for_timeout(300)
    pg.click('.confirm-actions .btn-danger'); pg.wait_for_timeout(1000)
    rl = ev("() => DB.leaders.map(l => [l.name, l.color, l.portrait, leaderProjects(l).map(p => p.name)])")
    ok(f'importing a backup replaces the leaders with its own ({rl})', rl == [['Gus Grimsby', '#F2C75C', True, ['Garden planner']], ['Proxima Pace', '#8FD0F7', False, []]])
    ok('their portraits go into the art store, and show', ev("async () => { const l = DB.leaders[0]; Leaders.open(); Leaders.renderSection(); return (await Store.getArt('leader:' + l.id)) === Leaders.url(l.id) && !!document.querySelector('#ldList .ld-tile img'); }"))
    old = ev("() => DB.leaders[0].id")
    pg.set_input_files('#fileImport', fixture('backup-v1.json')); pg.wait_for_timeout(300)
    pg.click('.confirm-actions .btn-danger'); pg.wait_for_timeout(1000)
    ok('a backup from before leaders brings only the city\'s own three, seated (0.2.15), and clears the old portraits', ev("() => DB.leaders.map(l => l.id).join() === 'gus,proxima,quill' && DB.projects.every(p => p.leader === '')")
       and ev(f"async () => !(await Store.getArt('leader:{old}'))"))
    b.close()

# ---------- a phone (Leaders View): Remove always on the face, Leads and its list on the screen, the grid three across ----------
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page(); watch(pg)
    pg.goto(FILE); pg.wait_for_timeout(1800)
    ev = pg.evaluate
    lid = ev("""async (u) => { const ids = []; for (const [n, c] of [['Talal', '#B9A3E3'], ['Lulu', '#F08BB4'], ['General Cassius Bell', '#5A6FA8'], ['Rocco', '#6FAE5C']]) { const l = blankLeader({ name: n, role: 'R', color: c }); DB.leaders.push(l); ids.push(l.id); }
        DB.projects[0].leader = ids[0]; await Leaders.keep(ids[0], u); getLeader(ids[0]).portrait = true; persistNow(); Leaders.open(); Leaders.renderSection(); return ids[0]; }""", data_url(GUS, 'png'))
    pg.wait_for_timeout(300)
    gx = ev("() => [...document.querySelectorAll('#ldList .ld-tile')].map(t => Math.round(t.getBoundingClientRect().left))")
    ok(f'on a phone, the Leaders panel is three faces across too ({gx})', len(gx) == 4 and len(set(gx[:3])) == 3 and gx[3] == gx[0])
    ev(f"() => Leaders.edit('{lid}')"); pg.wait_for_timeout(400)
    ev("() => { if (document.querySelector('#ldLeadsToggle').getAttribute('aria-expanded') !== 'true') document.querySelector('#ldLeadsToggle').click(); }")
    pg.tap('#ldAddBld'); pg.wait_for_timeout(250)
    fit = ev("""() => { const v = document.querySelector('#ldView'), rm = document.querySelector('#ldFaceRemove');
        const out = [...document.querySelectorAll('#ldEdit *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > innerWidth + 1; }).length;
        return { rm: getComputedStyle(rm).opacity, hidden: rm.hidden, over: v.scrollWidth - v.clientWidth, out, list: !document.querySelector('#ldAddList').hidden }; }""")
    ok(f'on a phone, Remove shows on the face all the time, and the editor with Add a building\'s list open runs off no edge ({fit})', fit == {'rm': '1', 'hidden': False, 'over': 0, 'out': 0, 'list': True})
    pg.screenshot(path=str(SHOTS / '350-leaders-phone.png'))
    b.close()

print(errors or 'no console errors')
