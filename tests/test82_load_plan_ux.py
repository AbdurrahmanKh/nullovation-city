"""Loading a plan or tasks (0.3.11, from the city's UX inspection, journey J14, answered in City UX Inspection, Round 2):
a plan loaded has Undo, which puts the old one back with what its tasks carried (F14.1); its question counts only what
goes, and says the archive stays (F14.2); tasks added have Open and Undo (F14.3); no second milestone of the same name
is offered (F14.7)."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    texts = lambda: ev(f"() => getProject('{gp}').todos.map(t => t.text)")
    words = lambda: ev("() => [...document.querySelector('#toast').childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim()")
    acts = lambda: ev("() => [...document.querySelectorAll('#toast .toast-act')].map(b => b.textContent)")
    # Garden planner: one task done and archived, one with a description written by hand and the pin
    ev(f"""() => {{ const p = getProject('{gp}'), ts = p.todos;
      Object.assign(ts[0], {{ done: true, doneAt: Date.now() - 20 * 86400000, archived: true, archivedAt: Date.now() - 10 * 86400000 }});
      ts[1].description = 'Written by hand.'; p.pin = ts[1].id; changed(p); FullView.open('{gp}'); }}""")
    pg.wait_for_timeout(600)
    before = texts()
    open_load = lambda: (pg.click('#pvMore'), pg.wait_for_timeout(150), pg.click('.pv-menu-item >> text=Load plan or tasks'), pg.wait_for_timeout(300))

    # ---------- F14.2 and F14.1: a plan ----------
    open_load()
    plan = {'app': 'nullovation-city', 'kind': 'plan', 'version': 1, 'project': {'description': 'A new plan.', 'milestones': [{'name': 'Grow', 'tasks': [{'text': 'Plant'}, {'text': 'Water'}]}]}}
    pg.fill('#planText', json.dumps(plan)); pg.click('#planLoad'); pg.wait_for_timeout(300)
    body = ev("() => document.querySelector('#cfBody').textContent")
    open_n = ev(f"() => getProject('{gp}').todos.filter(t => !t.archived).length")
    ok(f'F14.2 the question counts only what goes, and says the archive stays ({body})', ('and ' + str(open_n) + ' tasks are replaced') in body and body.endswith('Its archive (1 task) stays.'))
    pg.click('.confirm-actions .btn-danger'); pg.wait_for_timeout(500)
    ok(f'the plan is loaded, with Undo on its toast ({words()}, {acts()})', 'Plant' in texts() and words().startswith('Plan loaded:') and acts() == ['Undo'])
    pg.click('#toast .toast-act'); pg.wait_for_timeout(500)
    t1 = ev(f"() => {{ const p = getProject('{gp}'), t = p.todos[1]; return [p.todos.map(t => t.text), t.description, p.pin === t.id, p.description]; }}")
    ok(f'F14.1 Undo puts the old plan back, the description written by hand and the pin with it ({words()})', t1[0] == before and t1[1] == 'Written by hand.' and t1[2] and words() == 'The old plan is back.')

    # ---------- F14.7 and F14.3: tasks ----------
    open_load()
    tasks = {'app': 'nullovation-city', 'kind': 'tasks', 'version': 1, 'milestone': 'Launch', 'tasks': [{'text': 'Write the store page'}, {'text': 'Record a short video'}]}
    pg.fill('#planText', json.dumps(tasks)); pg.click('#planLoad'); pg.wait_for_timeout(300)
    opts = ev("() => [...document.querySelectorAll('#planMilestone option')].map(o => [o.textContent, o.selected])")
    ok(f'F14.7 the milestone the file names is picked, and no second one of its name is offered ({opts})', ['Launch', True] in opts and not any(o[0].startswith('A new milestone: Launch') for o in opts))
    pg.click('#planAdd'); pg.wait_for_timeout(400)
    ok(f'F14.3 the toast after adding has Open and Undo ({words()}, {acts()})', words() == '2 tasks added to Launch.' and acts() == ['Open', 'Undo'])
    pg.click('#toast .toast-act >> text=Open'); pg.wait_for_timeout(500)
    ok('Open opens the first of them', ev("() => (document.querySelector('#pvSide #pvTaskName') || {}).textContent") == 'Write the store page')
    ev("() => FullView.close()"); ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
    open_load()
    pg.fill('#planText', json.dumps(tasks)); pg.click('#planLoad'); pg.wait_for_timeout(300)
    pg.click('#planAdd'); pg.wait_for_timeout(400)
    n = len(texts())
    pg.click('#toast .toast-act >> text=Undo'); pg.wait_for_timeout(400)
    ok(f'Undo takes them back ({words()})', len(texts()) == n - 2 and words() == 'Took back the 2 tasks.')
    b.close()
print(errors or 'no console errors')
