"""Messages stay until addressed (0.3.32): his task "Messages stay until addressed", designed in Messages Stay, Round 1.
Seeing a message on a building's card no longer takes it out of News: it is marked seen and shown, and stays until you
act on it or it is no longer true (G1: due today, behind its pace, one task from done, an error and Proxima's reports
still go by themselves). Only the week's goes once a card shows it (W1). Nothing goes on a clock or a reload: Claude's
reports stay with their message past 13 hours, and a street party waits again after a reload. A send held while T3 is
closed is kept across a reload too, checked in test56 where the fake T3 holds one."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, TEST_CITY

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { if (!sessionStorage.getItem('nc-t95')) { sessionStorage.setItem('nc-t95', '1'); localStorage.setItem('nullovation-city:light', 'day'); } } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2000); pg.evaluate("() => News._test.whole(true)")
    ev = pg.evaluate
    settle = lambda ms=400: pg.wait_for_timeout(ms)
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    nc = ev("() => DB.projects.find(p => p.name === 'Nullovation City').id")
    unread = lambda: ev("() => News.items().map(it => it.moment + ':' + (getProject(it.pid) || {}).name)")
    item = lambda moment: ev(f"() => {{ const it = News._test.state().items.find(it => it.moment === {json.dumps(moment)}); return it ? {{ seen: !!it.seen, popped: !!it.popped }} : null; }}")
    say_open = lambda: not ev("() => document.querySelector('#ldSay').hidden")
    mini = lambda: (ev("() => { const m = document.querySelector('#ldSayMin'); if (m && !document.querySelector('#ldSay').hidden) m.click(); }"), settle(300))
    badge = lambda k: ev(f"() => {{ const t = document.querySelector('#newsList .news-tile[data-k=\"{k}\"]'); return t ? t.querySelector('.news-badge').textContent : null; }}")
    card = lambda pid: (ev(f"() => MapView.select('{pid}')"), settle(500))
    uncard = lambda: (ev("() => Bubble.close()"), settle(400))
    ev("() => { News._test.typeMs(0); Garbage.setOn(false); }")

    # Garden planner gets a leader; its first open task names the news
    ev(f"""() => {{ const l = blankLeader({{ name: 'Talal', role: 'Head of Nullovations', color: '#8FD0F7' }}); DB.leaders.push(l);
        setLeader(getProject('{gp}'), l.id); persistNow(); Leaders.refreshAll(); News._test.forget(); News.renderSection(); }}""")
    t1 = ev(f"() => getProject('{gp}').todos.filter(t => !t.done && !t.repeat)[0].text")
    tid1 = ev(f"() => getProject('{gp}').todos.filter(t => !t.done && !t.repeat)[0].id")

    # ---------- a card shows it: it stays in News, seen and shown ----------
    ev(f"() => News.add(getProject('{gp}'), 'round', {{ task: {json.dumps(t1)}, round: 'Plans, Round 2' }}, {{ ref: {{ tid: '{tid1}' }} }})"); settle()
    ok('a round attached opens the bubble by itself, as before', say_open())
    mini()
    ok('minimized, it waits in News', unread() == ['round:Garden planner'], unread())
    card(gp)
    ok('the status card shows it', ev(f"() => News._test.held('{gp}').length") == 1)
    uncard()
    ok(f'the card closed, it still waits in News: seeing is not acting ({unread()})', unread() == ['round:Garden planner'])
    ok(f'marked seen and shown ({item("round")})', item('round') == {'seen': True, 'popped': True})
    qk = ev("() => 'ld:' + holderOf('rounds').id")       # Quill says a round, for every building
    ok(f"its speaker's face in News still counts it ({badge(qk)})", badge(qk) == '!')
    settle(1200)
    ok('shown on a card, it opens no bubble by itself after', not say_open())

    # inside the building, the leader card shows it, and it stays
    ev(f"() => FullView.open('{gp}')"); settle(500)
    ok('the leader card inside shows it', ev(f"() => News._test.held('{gp}').length") == 1)
    ev("() => FullView.close()"); settle(500)
    ok(f'stepping out, it still waits in News ({unread()})', unread() == ['round:Garden planner'])
    ok('and no bubble opens for it', not say_open())

    # news that comes while you look at the building shows on its card, and opens no bubble after
    t2 = ev(f"() => getProject('{gp}').todos.filter(t => !t.done && !t.repeat)[1].text")
    tid2 = ev(f"() => getProject('{gp}').todos.filter(t => !t.done && !t.repeat)[1].id")
    ev("() => News._test.flat(true)")                   # every page of the card at once, so each is shown
    card(gp)
    ev(f"() => News.add(getProject('{gp}'), 'round', {{ task: {json.dumps(t2)}, round: 'Icons, Round 1' }}, {{ ref: {{ tid: '{tid2}' }} }})"); settle()
    ok('a round that comes while the card is open shows on it', item('round') is not None and len(ev(f"() => News._test.held('{gp}')")) == 2)
    uncard(); ev("() => News._test.flat(false)"); settle(1200)
    ok('shown on the card as it came, it opens no bubble after the card closes, and both wait in News',
       not say_open() and unread() == ['round:Garden planner', 'round:Garden planner'], unread())

    # ---------- the week's message goes once a card shows it (W1) ----------
    ev(f"() => News._test.forget()"); settle()
    wk = ev("() => ymd(weekStartOf(Date.now()))")
    ev(f"() => News.add(getProject('{gp}'), 'week', {{ n: 3, task: {json.dumps(t1)} }}, {{ ref: {{ week: '{wk}', tid: '{tid1}' }} }})"); settle()
    ok('the week waits in News with no bubble', unread() == ['week:Garden planner'] and not say_open(), unread())
    card(gp); uncard()
    ok(f'a card showed it: the week\'s message is gone, as before ({unread()})', unread() == [])

    # ---------- due today stays when seen, and still goes by itself once nothing is due today (G1) ----------
    ev(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === '{tid1}'); t.due = ymd(); changed(p); }}"); settle()
    ev(f"() => News.add(getProject('{gp}'), 'due', {{ task: {json.dumps(t1)}, n: 1 }}, {{ ref: {{ day: ymd(), tid: '{tid1}' }}, key: 'due:{gp}:' + ymd() }})"); settle()
    mini(); card(gp); uncard()
    ev("() => News.check()"); settle()
    ok(f'due today, seen on the card, stays while it is true ({unread()})', unread() == ['due:Garden planner'])
    ev(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === '{tid1}'); tickTask(p, t); changed(p); }}"); settle()
    ev("() => News.check()"); settle()
    ok(f'ticked, nothing is due today: it goes by itself ({unread()})', 'due:Garden planner' not in unread())
    ev(f"() => {{ const p = getProject('{gp}'), t = p.todos.find(t => t.id === '{tid1}'); untickTask(p, t, null, {{ log: false }}); t.due = ''; changed(p); }}"); settle()

    # ---------- Claude's reports stay with their message, past 13 hours ----------
    ev("() => News._test.forget()"); settle()
    nt = ev(f"() => getProject('{nc}').todos.find(t => !t.done).id")
    rid = ev(f"""() => {{ const rep = News.report(getProject('{nc}'), {{ summary: 'Added a task.', undo: {{ todos: ['{nt}'], ms: [], notes: [], links: [], rounds: [], updated: [] }} }});
        News.claude(); return rep && rep.id; }}""")
    settle(600); mini()
    ok(f'what Claude added waits in News ({unread()})', 'added:Nullovation City' in unread())
    ev("() => News.check(Date.now() + 14 * 3600e3)"); settle()
    reps = ev("() => News._test.reports().map(r => r.id)")
    ok(f'14 hours on, its report stays with its message, and the message with it ({unread()})', rid in reps and 'added:Nullovation City' in unread())
    pk = ev("() => 'ld:' + holderOf('noleader').id")
    ev(f"() => document.querySelector('#newsList .news-tile[data-k=\"{pk}\"] .news-dismiss').click()"); settle()
    ok(f'dismissed on its face, it is read ({unread()})', 'added:Nullovation City' not in unread())
    ev("() => News.check(Date.now() + 14 * 3600e3)"); settle()
    ok('a report no message holds still goes once its 13 hours are over', rid not in ev("() => News._test.reports().map(r => r.id)"))

    # ---------- a street party waits again after a reload ----------
    mid = ev(f"() => getProject('{gp}').milestones[0].id")
    ev(f"() => Proxima.announce(getProject('{gp}'), getProject('{gp}').milestones[0], 3)"); settle()
    parties = lambda: ev("() => Proxima._test.queue().filter(x => typeof x !== 'string').map(x => x.key)")
    ok('the party waits in News', parties() == [mid], parties())
    pg.reload(); pg.wait_for_timeout(2000); pg.evaluate("() => News._test.whole(true)")
    ok(f'after a reload the party still waits ({parties()})', parties() == [mid] and ev("() => Proxima.waiting()") >= 1)
    heard = ev("""() => { Proxima.open(); for (let i = 0; i < 6; i++) { if (Proxima.saying() === 'milestone') { document.querySelector('#pxSayClose').click(); return true; }
        const n = document.querySelector('#pxSayNext'); if (!n || n.disabled) return false; n.click(); } return false; }""")
    settle()
    ok('its x hears it', heard and parties() == [] and ev("() => Proxima._test.state().parties.length") == 0)
    pg.reload(); pg.wait_for_timeout(2000); pg.evaluate("() => News._test.whole(true)")
    ok('heard, it does not come back after a reload', parties() == [])
    b.close()

real = [e for e in errors if 'Failed to load resource' not in e]
ok('no console errors', not real)
for e in real[:10]: print('  ', e)
