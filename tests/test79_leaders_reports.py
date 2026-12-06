"""Meeting a building's leader, the weekly report and the status brief (0.3.7, from the city's UX inspection, journey
J10, answered in City UX Inspection, Round 2): on a phone the editor closes back to the Leaders list (F10.2) and opens
with no keyboard over it (F10.19); Edit from Pick a leader closes the picker and comes back to the lists (F10.3); the
quiet week's totals keep their column names (F10.7); a past week's report speaks of that week, and the streak is
today's (F10.8); the brief's progress and Updated (F10.12). Her usual, whole (F10.9), is checked in test30."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))
def page(b, **kw):
    ctx = b.new_context(**kw); ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    return ctx, pg

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')

    # ---------- the laptop: the picker, the report, the brief ----------
    ctx, pg = page(b, viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    ev(f"() => {{ setLeader(getProject('{gp}'), 'gus'); changed(getProject('{gp}')); FullView.open('{gp}'); }}"); pg.wait_for_timeout(600)
    pg.click('#pvLeaderFace'); pg.wait_for_timeout(400)
    ok('Pick a leader is open beside the project view', ev("() => !!document.querySelector('#pvSide .ld-pick')"))
    pg.click('#ldPickEdit'); pg.wait_for_timeout(500)
    st = ev("() => [!document.querySelector('#ldView').hidden, !!document.querySelector('#pvSide .ld-pick')]")
    ok(f'F10.3 Edit opens the editor and closes the picker, so the faces do not show twice ({st})', st == [True, False])
    pg.screenshot(path=str(SHOTS / '790-edit-from-picker.png'))
    pg.click('#ldDone'); pg.wait_for_timeout(500)
    st = ev("() => [document.querySelector('#ldView').hidden, document.querySelector('#leadersPanel').hidden, !document.querySelector('#sbLists').hidden]")
    ok(f'closing the editor brings the side bar back to the lists, as it was ({st})', st == [True, True, True])

    # the weekly report: a past week, every building quiet
    ev("() => Proxima.openReport('weekly', weekStartOf(Date.now()) - 14 * 86400000)"); pg.wait_for_timeout(600)
    head = ev("() => [...document.querySelectorAll('.px-bhead span')].map(s => s.textContent)")
    ok(f'F10.7 with every building quiet, the column names stay over the totals ({head})', head[:3] == ['Building', 'Finished', 'Added'])
    ok('and the totals read in words', ev("() => document.querySelector('.px-bfoot').getAttribute('aria-label')").startswith('All buildings: 0 finished, 0 added'))
    q = ev("() => { const e = document.querySelector('.px-qrow .px-bsub'); return e ? e.textContent : ''; }")
    ok(f'F10.8 a past week speaks of that week ({q})', q.startswith('Nothing finished or added that week'))
    ok(f'and the streak is today\'s ({ev("() => document.querySelector(\'#pxStreak\').textContent")})', ev("() => document.querySelector('#pxStreak').textContent").strip().startswith('Today: no streak.'))
    pg.screenshot(path=str(SHOTS / '791-past-week.png'))
    ev("() => Panel.close()")
    ev("() => Proxima.openReport('weekly', weekStartOf(Date.now()))"); pg.wait_for_timeout(500)
    q = ev("() => document.querySelector('#pxBuildings').textContent")
    ok('the week so far still says this week', 'Planted this week' in q and 'that week' not in q)
    ev("() => Panel.close()")

    # the status brief
    st = ev(f"""() => {{ const p = getProject('{gp}'), q = DB.projects.find(p => p.name === 'Nullovation City');
      const one = blankProject({{ name: 'One task' }}); one.todos = [todo('Just this')]; const none = blankProject({{ name: 'Empty' }});
      const old = getProject('{gp}'); old.updatedAt = Date.now() - 60 * 86400000;
      return [projectStatus(one).split('\\n').find(l => l.startsWith('Progress')), projectStatus(none).split('\\n').find(l => l.startsWith('Progress')),
        projectStatus(old).split('\\n').find(l => l.startsWith('Updated'))]; }}""")
    ok(f'F10.12 the brief: one task in the singular, an empty project says so, and Updated in days ({st})',
       st == ['Progress: 0% (0 of 1 task done).', 'Progress: 0% (no tasks yet).', 'Updated 60 days ago.'])
    ctx.close()

    # ---------- a phone: the editor ----------
    ctx, pg = page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ev = pg.evaluate
    pg.tap('#menuToggle'); pg.wait_for_timeout(400)
    pg.tap('#btnOpenLeaders'); pg.wait_for_timeout(400)
    pg.tap('.ld-tile[data-id="gus"]'); pg.wait_for_timeout(500)
    st = ev("() => [!document.querySelector('#ldView').hidden, document.querySelector('#menu').classList.contains('open'), document.activeElement.id, document.activeElement.tagName]")
    ok(f'F10.19 a face tapped on a phone opens the editor over the map, the focus on the editor, not in Name ({st})', st[0] and not st[1] and st[2] == 'ldView' and st[3] != 'INPUT')
    pg.tap('#ldDone'); pg.wait_for_timeout(600)
    st = ev("() => [document.querySelector('#ldView').hidden, document.querySelector('#menu').classList.contains('open'), !document.querySelector('#leadersPanel').hidden, document.activeElement.dataset.id || '']")
    ok(f'F10.2 Done on a phone brings the drawer back on the Leaders list, the focus on the face just edited ({st})', st == [True, True, True, 'gus'])
    pg.screenshot(path=str(SHOTS / '792-phone-back-to-list.png'))
    pg.tap('#btnNewLeader') if ev("() => !!document.querySelector('#btnNewLeader')") else ev("() => Leaders.create()")
    pg.wait_for_timeout(500)
    ok('a new leader still opens with the focus in Name', ev("() => document.activeElement.id") == 'ldName')
    b.close()
print(errors or 'no console errors')
