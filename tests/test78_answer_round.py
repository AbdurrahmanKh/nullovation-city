"""Answering a round attached to a task (0.3.6, from the city's UX inspection, journey J08, answered in City UX
Inspection, Round 2): Undo's toast has its own Undo, which puts the round back with its answers (F8.1); Show the
questions from the start, with no caret (F8.2, F8.10); the file's name whole (F8.15); a finger's height on a phone
(F8.13). Wizard it's hint naming the folder and staying (F8.16) is checked in test37."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

ROUND = """{ config: { title: 'Block art loop, Round 1' }, questions: [
  { id: 'A1', section: 'Art', title: 'Loop length', question: 'How long is the loop?', options: ['Short', 'Long'] },
  { id: 'A2', section: 'Art', title: 'Loop speed', question: 'How fast does it run?', options: ['Slow', 'Fast'] }] }"""
ANS = """{ meta: { tool: 'decision-wizard', wizard_title: 'Block art loop, Round 1', total: 2, answered: 1, open: 1 },
  answers: [{ id: 'A1', status: 'picked', answer: 'Short' }, { id: 'A2', status: 'open', answer: '' }] }"""

def setup(pg, answered):
    return pg.evaluate(f"""() => {{ const p = DB.projects.find(p => p.name === 'Garden planner'), t = p.todos.find(t => !t.done);
      t.round = makeRound({{ round: {ROUND} }}, '2026-12-06-a-rather-long-file-name-for-the-block-art-loop-round1.json');
      {'t.round.a = ' + ANS + ';' if answered else ''}
      changed(p); FullView.openTask(p.id, t.id); return [p.id, t.id]; }}""")

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1366, 'height': 768}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    pid, tid = setup(pg, False); pg.wait_for_timeout(500)
    fold = ev("() => { const f = document.querySelector('#pvSide .pv-round-fold'); return f && [f.textContent.trim(), !!f.querySelector('svg, [aria-hidden]'), f.getAttribute('aria-haspopup')]; }")
    ok(f'F8.2 a round with no answer yet: Show the questions, a popup (F8.10: no caret) ({fold})', fold == ['Show the questions', False, 'dialog'])
    pg.click('#pvSide .pv-round-fold'); pg.wait_for_timeout(300)
    qs = ev("() => [...document.querySelectorAll('.rd .pv-round-ans li')].map(li => li.textContent)")
    ok(f'it opens the round\'s popup with its questions ({len(qs)})', len(qs) == 2 and 'How long is the loop?' in qs[0])
    ev("() => Panel.close()")
    f = ev("() => { const e = document.querySelector('#pvSide .pv-round-file'); return [e.textContent, e.scrollWidth <= e.clientWidth + 1]; }")
    ok(f'F8.15 the file line shows the whole name, wrapping ({f[0]})', f[1] and f[0].endswith('round1.json'))
    pg.screenshot(path=str(SHOTS / '780-round-card.png'), clip=pg.query_selector('#pvSide').bounding_box())

    # F8.1: Undo after the answers came in, then the toast's own Undo
    setup(pg, True); pg.wait_for_timeout(400)
    ok('with an answer in: Show the answers', ev("() => document.querySelector('#pvSide .pv-round-fold').textContent.trim()") == 'Show the answers')
    ev(f"""() => {{ const p = getProject('{pid}'), t = p.todos.find(t => t.id === '{tid}');
      ClaudeInbox.undo(p, {{ todos: [], notes: [], links: [], updated: [], rounds: [{{ id: t.id, was: {{ round: null, need: false }}, line: null }}], ms: [] }}); }}""")
    pg.wait_for_timeout(300)
    t = ev("() => [document.querySelector('#toast').textContent, [...document.querySelectorAll('#toast .toast-act')].map(b => b.textContent)]")
    ok(f'Undo takes the round off, its toast with an Undo of its own ({t})', t == ['Took back the wizard round, Block art loop, Round 1. Undo', ['Undo']]
       and ev(f"() => !getProject('{pid}').todos.find(t => t.id === '{tid}').round"))
    pg.click('#toast .toast-act'); pg.wait_for_timeout(400)
    back = ev(f"() => {{ const r = getProject('{pid}').todos.find(t => t.id === '{tid}').round; return r && [r.title, r.a && r.a.meta.answered]; }}")
    ok(f'F8.1 the toast\'s Undo puts the round back, with its answers ({back})', back == ['Block art loop, Round 1', 1])
    ok('and says so', ev("() => document.querySelector('#toast').textContent") == 'Put back the wizard round, Block art loop, Round 1.')
    ctx.close()

    # F8.13: a finger's height on a phone
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    setup(pg, True); pg.wait_for_timeout(600)
    hs = pg.evaluate("() => [...document.querySelectorAll('#pvSide .pv-round-btns .btn, #pvSide .pv-round-fold')].filter(b => b.offsetParent).map(b => [b.textContent.trim(), Math.round(b.getBoundingClientRect().height)])")
    ok(f'F8.13 on a phone the round\'s buttons are 30 px tall at least ({hs})', len(hs) >= 3 and all(x[1] >= 30 for x in hs))
    b.close()
print(errors or 'no console errors')
