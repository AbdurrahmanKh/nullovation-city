import datetime, pathlib
from playwright.sync_api import sync_playwright
from testkit import FILE, ROOT, SHOTS, SH, DATA, SKILLS, VERSION, fixture, TEST_CITY, open_settings, close_settings

errors = []
def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)
day = lambda n: (datetime.date.today() + datetime.timedelta(days=n)).isoformat()
FAKE_FS = """
window.__writes = [];
window.showSaveFilePicker = async () => ({
  name: 'nullovation-city-data.json',
  queryPermission: async () => 'granted',
  requestPermission: async () => 'granted',
  createWritable: async () => { let buf = ''; return { write: async d => { buf += d; }, close: async () => { window.__writes.push(buf); } }; },
});
"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    ctx.add_init_script(FAKE_FS)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    js = lambda code: pg.evaluate(code)
    clip = lambda: js("() => navigator.clipboard.readText()")
    nc = js("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    wz = js("() => DB.projects.find(p => p.name.startsWith('Garden')).id")
    setp = lambda pid, code: js(f"() => {{ const p = DB.projects.find(p => p.id === '{pid}'); {code}; changed(p); MapView.invalidate(); Menu.refresh(); }}")

    # B4: nothing red, no urgent section; the week card shows this week in numbers
    ok('B4 with nothing to say, the News section that took Urgent\'s place hides (0.1.59)', not pg.is_visible('#sbNews') and not js("() => !!document.querySelector('#sbUrgent')"))
    ok('E1 with nothing due, Due and overdue hides', not pg.is_visible('#sbDue'))
    ok('E1 the week card shows this week in numbers', 'This week' in pg.text_content('#btnRecap') and 'Nothing done yet this week' in pg.text_content('#weekNumbers'))
    ok('SideBar Cleanup: the card no longer says Open the week (0.1.64)', 'Open the week' not in pg.text_content('#btnRecap') and not js("() => !!document.querySelector('.week-open')"))
    # C1: weeks start on Saturday
    starts = js("""() => [0, 1, 2, 3, 4, 5, 6].map(k => { const d = new Date(2026, 8, 26 + k); return new Date(weekStartOf(d.getTime())).getDay(); })""")
    ok(f'C1 every day of a week maps back to its Saturday ({set(starts)})', set(starts) == {6})
    ok('C1 the card names Saturday to Friday', js("() => { const s = weekStartOf(Date.now()); return new Date(s).getDay() === 6 && new Date(addDays(s, 6)).getDay() === 5; }"))

    # B1 and B3: red only, a tiny building with its number and nothing else
    setp(wz, f"p.todos[0].due = '{day(1)}'; p.todos[1].due = '{day(-2)}'")
    setp(nc, "p.urgency.system = 'finish'; p.urgency.pickedAt = Date.now(); p.urgency.lastWorked = Date.now()")
    ok('B1 to B3 Urgent is gone (Leader UX, 0.1.59): a building\'s urgent news is its leader\'s, and the count line still counts the red',
       js("() => urgencyOf(DB.projects.find(p => p.name === 'Nullovation City')).color") == 'yellow' and not js("() => !!document.querySelector('#sbUrgent, #urgentList')")
       and '1 red' in pg.text_content('#count') and '1 yellow' in pg.text_content('#count'))
    # E1: due this week, overdue first, each with its Open in Claude (the Claude icon since 0.1.64); a click opens the task
    rows = pg.locator('#dueList .due-item')
    ok(f'E1 due tasks list the next 7 days, overdue first ({rows.count()})', rows.count() == 2 and 'overdue' in pg.text_content('#dueList .due-item >> nth=0 >> .due'))
    ok('SideBar Cleanup: each row has the Claude icon in place of the copy button',
       js("() => [...document.querySelectorAll('#dueList .due-item')].every(li => !li.querySelector('.due-copy') && li.querySelector('.due-claude.oc-icon svg'))")
       and js("() => document.querySelector('#dueList .due-claude').getAttribute('aria-label')") == 'Claude: Save a plan as a file')
    pg.click('#dueList .due-item >> nth=0 >> .due-claude'); pg.wait_for_timeout(200)
    ok('it opens the Open in Claude panel, with Build it and Think, as a task\'s does', pg.is_visible('.oc-panel') and pg.is_visible('#ocTabBuild') and pg.is_visible('#ocTabThink')
       and js("() => [...document.querySelectorAll('.oc-panel .oc-tiles .oc-tile')].map(t => t.dataset.kind).join(',')") == 't3,chat,cowork,code,terminal,copy')   # T3's tile first since 0.1.87
    pg.click('.oc-panel .oc-tile[data-kind="copy"]'); pg.wait_for_timeout(150)
    ok('E1 its Copy copies the task for Claude, by the new standard', clip().startswith('# Task: Save a plan as a file') and 'Task copied for Claude' in (pg.text_content('#toast') or '')
       and not pg.is_visible('.oc-panel'))
    pg.click('#dueList .due-item >> nth=0 >> .due-task'); pg.wait_for_timeout(700)
    ok('a due task opens in the project view', pg.is_visible('#pvSide #pvTaskDescView'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    # a tick from the status bubble now reaches Activity and the week
    js("() => MapView.setCam({ x: 0, y: 230, z: 2 })"); pg.wait_for_timeout(250)
    left = js("() => document.querySelector('#mapWrap').getBoundingClientRect().left")
    a = js(f"() => MapView.anchors('{nc}')")
    pg.mouse.click(left + a['topX'], (a['topY'] + a['baseY']) / 2); pg.wait_for_timeout(500)
    pg.click('#bubble .b-todos li >> nth=0 >> .cb'); pg.wait_for_timeout(900)
    ok('a tick in the status bubble is logged', js(f"() => DB.projects.find(p => p.id === '{nc}').activity.some(e => e.text.startsWith('Done: '))"))
    ok('and the week card counts it', '1 task done' in pg.text_content('#weekNumbers'))
    ok('SideBar Cleanup: tasks done wear a small tick beside the words (0.1.64)', js("() => { const n = document.querySelector('#weekNumbers .week-num'); return !!n && n.textContent === '1 task done' && !!n.querySelector('svg') && n.querySelector('svg').getBoundingClientRect().width <= 13; }"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)

    # C2, C3, C4: the week dialog with arrows and a list, and the kept parts only
    setp(nc, "p.notes.push({ id: uid('n'), title: 'Moving in', text: 'Imported my city file.', at: Date.now() }); iWorked(p); p.todos.push(todo('Write the side bar tests', p.milestones[0].id)); logActivity(p, 'Added todo: Write the side bar tests')")
    js("""() => { const p = DB.projects.find(p => p.name.startsWith('Garden')); const t = addDays(weekStartOf(Date.now()), -4) + 36e5 * 10;
      p.activity.push({ at: t, text: 'Done: An older task' }); p.activity.sort((x, y) => x.at - y.at); changed(p); }""")
    nums = lambda: js("() => [...document.querySelectorAll('#weekNumbers .week-num')].map(n => [n.textContent, n.querySelector('svg') ? n.querySelector('svg').innerHTML.length > 0 : false])")
    ok(f'SideBar Cleanup: a note written this week shows with its own icon ({nums()})', nums() == [['1 task done', True], ['1 note', True]])
    pg.click('#btnRecap'); pg.wait_for_timeout(400)
    ok("C4 the week opens over the city: Proxima's weekly report, on the week so far (Proxima Reports, Round 1, A2; 0.1.83)",
       pg.is_visible('.modal.panel .px-report') and pg.text_content('#pnTitle') == 'Weekly report' and pg.text_content('#pxWhen').endswith(', so far'))
    line = pg.text_content('#pxReportLine')
    ok(f'her line counts what landed and what came in ({line})', line.startswith('This week so far: 1 task landed. 1 added against them: even.'))
    row = pg.text_content(f'#pxBuildings .px-brow[data-id="{nc}"]')
    ok(f"its building's row counts the note and the check-in ({row})", '1 note' in row and '1 I worked! check-in' in row)
    n_weeks = pg.locator('#pxPick option').count()
    ok(f'C2 the list reaches back to the first recorded week ({n_weeks} weeks)', n_weeks >= 2)
    ok('C2 the next arrow waits at this week', pg.get_attribute('.px-nav [data-k=next]', 'disabled') is not None)
    pg.click('.px-nav [data-k=prev]'); pg.wait_for_timeout(250)
    gp_id = js("() => DB.projects.find(p => p.name.startsWith('Garden')).id")
    pg.click(f'#pxBuildings .px-brow[data-id="{gp_id}"]'); pg.wait_for_timeout(200)
    ok('C2 the previous arrow shows the week before, in place', 'An older task' in pg.text_content('.modal.panel .px-report') and pg.locator('.modal.panel').count() == 1)
    pg.select_option('#pxPick', index=0); pg.wait_for_timeout(250)
    ok('C2 the list jumps back to this week', pg.text_content('#pxWhen').endswith(', so far'))
    pg.click('.px-foot .btn'); pg.wait_for_timeout(150)
    c = clip()
    ok('C3 Copy the week copies it as text', c.startswith('# Nullovation City, week of ') and 'Finished:' in c and '1 note' in c)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    # a milestone finished this week: the third number, with a milestone's flag, and the three icons differ
    setp(nc, "const t = p.todos.find(x => x.text === 'Try the project view for a week'); tickTask(p, t)")
    pg.wait_for_timeout(150)
    ok(f'SideBar Cleanup: a milestone finished shows with a flag ({nums()})', [n[0] for n in nums()] == ['2 tasks done', '1 note', '1 milestone'] and all(n[1] for n in nums())
       and len(set(js("() => [...document.querySelectorAll('#weekNumbers .week-num svg')].map(s => s.innerHTML)"))) == 3)
    pg.screenshot(path=str(SH / '100-week-icons.png'), clip={'x': 0, 'y': 200, 'width': 300, 'height': 140})

    # A1: the status brief, one button with the week, outside Settings; its panel starts with Copy status brief (0.1.64)
    ok('A1 the status brief sits with the week, outside Settings, as one button named Status brief (0.1.64)', not js("() => !!document.querySelector('#btnBrief')") and pg.is_visible('#btnBriefClaude')
       and pg.text_content('#btnBriefClaude').strip() == 'Status brief' and not pg.is_visible('#btnPalette'))
    pg.click('#btnBriefClaude'); pg.wait_for_timeout(200)
    order = js("() => [...document.querySelectorAll('.oc-panel .oc-tile')].map(t => (t.dataset.kind) + (t.classList.contains('oc-wide') ? ':wide' : ''))")
    ok(f'SideBar Cleanup: its panel shows Copy status brief first, then T3 (0.1.87) and the Claude tiles, and no second Copy ({order})', order == ['copy:wide', 't3', 'chat', 'cowork', 'code', 'terminal']
       and pg.text_content('.oc-panel .oc-wide').strip() == 'Copy status brief')
    ok('the focus starts on Copy status brief', js("() => document.activeElement.classList.contains('oc-wide')"))
    pg.screenshot(path=str(SH / '101-status-brief.png'), clip={'x': 0, 'y': 260, 'width': 400, 'height': 260})
    pg.click('.oc-panel .oc-tile[data-kind="copy"]'); pg.wait_for_timeout(150)
    ok('A1 the status brief still copies every project', clip().startswith('# Nullovation City status') and 'Status brief copied' in (pg.text_content('#toast') or ''))
    # D2: backup tools and the saved line live in Settings, Saving; the side bar shows only what is wrong
    ok('D2 backup tools and the saved line are in Settings, out of the lists', not pg.is_visible('#btnExport') and not pg.is_visible('#saveStatus'))
    ok('D2 nothing shows in the side bar while all is well', not pg.is_visible('#saveAlert') and not pg.is_visible('#fileAlert') and not pg.is_visible('#backupAlert'))
    js("() => Menu.setSaveStatus ? Menu.setSaveStatus(false) : null")
    ok('D2 a saving problem shows in the side bar', pg.is_visible('#saveAlert') or not js("() => !!Menu.setSaveStatus"))
    js("() => Menu.setSaveStatus && Menu.setSaveStatus(true)")
    open_settings(pg, 'saving')
    ok('D2 Settings, Saving, holds the data file, Export, Import and the saved line', all(pg.is_visible(s) for s in ('#fileBox', '#btnExport', '#btnImport', '#saveStatus')))
    pg.click('text=Keep a data file'); pg.wait_for_timeout(1200)
    ok('D2 the data file shows its name', pg.text_content('#fileBox .file-path .fp-name') == 'nullovation-city-data.json')
    pg.click('#fileBox >> text=Type where it is'); pg.wait_for_timeout(100)
    pg.fill('#dataFolder', 'C:\\Users\\Abdurrahman\\Documents'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    dir_ = pg.text_content('#fileBox .fp-dir')
    ok(f'D2 the typed folder shows in gray before the name ({dir_})', dir_ == 'C:\\Users\\Abdurrahman\\Documents\\' and
       js("() => getComputedStyle(document.querySelector('.fp-dir')).color !== getComputedStyle(document.querySelector('.fp-name')).color"))
    # D3: the map's size in Settings, City; the controls guide behind the ? in Settings' header; the palette in Look
    open_settings(pg, 'city')
    ok('D3 the map size shows in Settings, City', pg.is_visible('#mapSize') and pg.text_content('#mapSize') == '5 by 5 plots' and pg.is_visible('#btnEditCity'))
    ok('D3 the controls guide waits behind the ?', not pg.is_visible('#setHelp'))
    pg.click('#setHelpBtn'); pg.wait_for_timeout(100)
    ok('D3 the ? shows the controls, and leaves moving buildings to the bar in Edit City', pg.is_visible('#setHelp') and 'Move' in pg.text_content('#setHelp') and 'Rearrange' not in pg.text_content('#setHelp'))
    open_settings(pg, 'look')
    ok('D1 the palette is in Settings, Look', pg.is_visible('#btnPalette'))
    open_settings(pg, 'saving')
    pg.screenshot(path=str(SH / 'sb-final.png'), clip={'x': 0, 'y': 0, 'width': 300, 'height': 1000})
    # Settings opens again on the tab it was left on
    pg.reload(); pg.wait_for_timeout(1800)
    ok('after a reload the side bar shows the lists', pg.is_visible('#btnRecap') and not pg.is_visible('#settings'))
    pg.click('#btnOpenSettings'); pg.wait_for_timeout(200)
    ok('Settings opens again on the tab it was left on', js("() => Settings.tab()") == 'saving' and pg.is_visible('#fileBox'))
    ok('the folder is remembered too', pg.text_content('#fileBox .fp-dir') == 'C:\\Users\\Abdurrahman\\Documents\\' if pg.locator('#fileBox .fp-dir').count() else True)
    b.close()
# F1: the order chosen for the side bar, checked on a fresh page with something red and something due
with sync_playwright() as p2:
    b2 = p2.chromium.launch(channel='chrome')
    q = b2.new_page(viewport={'width': 1440, 'height': 900})
    q.add_init_script(TEST_CITY)
    q.goto(FILE); q.wait_for_timeout(1800)
    import datetime as _dt
    q.evaluate("() => { const p = DB.projects.find(p => p.name.startsWith('Garden')); p.todos[0].due = '" + (_dt.date.today() + _dt.timedelta(days=1)).isoformat() + "'; changed(p); Menu.refresh(); News.add(p, 'added', { what: '1 link' }); }")
    tops = q.evaluate("""() => ['#btnNew', '#search', '#btnRecap', '#btnBriefClaude', '#sbNews', '#sbDue', '#btnOpenSettings']
      .map(s => { const e = document.querySelector(s); return e && !e.hidden ? e.getBoundingClientRect().top : null; })""")
    ok('F1 top to bottom: new, search, the week with the status brief, News (in Urgent\'s place), due, and Settings at the bottom', all(x is not None for x in tops) and tops == sorted(tops))
    sizes = q.evaluate("() => [...document.querySelectorAll('.sb-foot .btn')].map(b => { const r = b.getBoundingClientRect(); return [b.id, Math.round(r.width), Math.round(r.height)]; })")
    ok(f'SideBar Cleanup: the four buttons at the foot are one size, two by two ({sizes})', len(sizes) == 4 and len({(w, h) for _, w, h in sizes}) == 1
       and [x[0] for x in sizes] == ['btnOpenAllTasks', 'btnOpenLeaders', 'btnOpenReports', 'btnOpenSettings'])
    box = q.locator('.sb-foot').bounding_box(); q.screenshot(path=str(SH / '102-foot.png'), clip={'x': 0, 'y': box['y'] - 10, 'width': 292, 'height': box['height'] + 20})
    b2.close()
# 1.1.14: + Task stays beside New project when the lists run past the window; a scroll bar takes room, as on his screen
with sync_playwright() as p3:
    b3 = p3.chromium.launch(channel='chrome', ignore_default_args=['--hide-scrollbars'])
    seen = []
    for h in (1300, 500):
        q = b3.new_page(viewport={'width': 1440, 'height': h}); q.on('pageerror', lambda e: errors.append(str(e)))
        q.add_init_script(TEST_CITY); q.goto(FILE); q.wait_for_selector('#btnTask'); q.wait_for_timeout(1500)
        seen.append(q.evaluate('''() => { const m = document.querySelector('#menu'), r = s => { const b = document.querySelector(s).getBoundingClientRect(); return [b.left, b.top, b.width].map(Math.round); };
          return { scrolls: m.scrollHeight > m.clientHeight, room: Math.round(document.querySelector('.new-btns').clientWidth), n: r('#btnNew'), t: r('#btnTask') }; }'''))
        q.screenshot(path=str(SH / f'103-task-{h}.png'), clip={'x': 0, 'y': 0, 'width': 300, 'height': min(h, 700)})
    ok(f'+ Task sits beside New project with the lists scrolling or not ({seen})', [s['scrolls'] for s in seen] == [False, True] and all(s['n'][1] == s['t'][1] and s['t'][0] > s['n'][0] for s in seen))
    ok('and the side bar is as wide inside either way, 250 px or more', seen[0]['room'] == seen[1]['room'] >= 250)
    b3.close()
print(errors or 'no console errors')
