"""Building sleep (0.3.21, from Building Sleep, Round 1): a building is put to sleep in its Urgency and nowhere else
(S2), until a day or, with none, until you wake it (S1), and wears a small Zzz on the map (S3). While it sleeps its
urgency system makes no yellow or red, no Behind its pace and no garbage, and its due dates still count. From its wake,
the day its date came or the moment you woke it, its system counts afresh: a whole period under One task per N days."""
import datetime
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, until

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))
day = lambda n: (datetime.date.today() + datetime.timedelta(days=n)).isoformat()
D = 86400000

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    ctx.add_init_script("try { localStorage.setItem('nullovation-city:light', 'day'); } catch (e) {}")
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2200)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    P = f"DB.projects.find(p => p.id === '{gp}')"
    def setp(code): ev(f"() => {{ const p = {P}; {code}; changed(p); MapView.invalidate(); Menu.refresh(); News.check(); }}")
    kinds = lambda: ev(f"() => MapView._bubblesOf('{gp}').map(b => b.kind + ':' + b.color)")
    urg = lambda at='Date.now()': ev(f"() => {{ const u = urgencyOf({P}, {at}); return [u.color, u.system]; }}")
    behind = lambda: ev(f"() => News.items().filter(it => it.pid === '{gp}' && it.moment.startsWith('behind')).map(it => it.moment)")
    sleep = lambda: ev(f"() => {P}.urgency.sleep || null")
    acts = lambda: ev(f"() => {P}.activity.map(e => e.text)")

    # ---------- a weekly building behind its pace ----------
    setp(f"p.urgency.system = 'pace'; p.urgency.days = 7; p.urgency.pickedAt = Date.now() - 30 * {D}; p.urgency.lastWorked = Date.now() - 3600000")
    setp(f"p.urgency.lastWorked = Date.now() - 9 * {D}")
    ok('a weekly building 9 days without a tick is yellow', urg() == ['yellow', 'yellow'], urg())
    ok('and its leader says Behind its pace', behind() == ['behind'], behind())
    ok('and it makes garbage', ev(f"() => Garbage.breakdown({P}).sys") == 5)

    # ---------- the Urgency panel: Sleep there and nowhere else (S2) ----------
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    pg.click('#pvUrgencyBtn'); pg.wait_for_timeout(300)
    ok('the Urgency panel has Sleep, a day field and its button', pg.is_visible('#pvSide .urg-sleep') and pg.is_visible('#pvSleepDate') and pg.is_visible('#pvSleep'))
    note = pg.text_content('#pvSide .urg-sleep .note')
    ok(f'its note says what sleep does ({note})', note == 'No yellow or red from One task per 7 days while it sleeps; due dates still count. With no day, it sleeps until you wake it.')
    sleeps = ev("() => [...document.querySelectorAll('button')].filter(b => /^(Sleep|Wake up)$/.test(b.textContent.trim())).map(b => b.id)")
    ok(f'Sleep is in the Urgency panel only, not on the Behind its pace page ({sleeps})', sleeps == ['pvSleep'])
    pages = ev(f"() => News._test.pages('{gp}').map(x => x.moment)")
    ok(f'the Behind its pace page is still there while it is awake ({pages})', 'behind' in pages)
    pg.fill('#pvSleepDate', day(0)); pg.click('#pvSleep'); pg.wait_for_timeout(200)
    ok('today is refused: a day after today, or none', sleep() is None and 'Pick a day after today, or none.' in (pg.text_content('#toast') or ''))
    pg.fill('#pvSleepDate', day(3)); pg.click('#pvSleep'); pg.wait_for_timeout(300)
    wd = ev(f"() => weekdayOf('{day(3)}') + ' ' + fmtDate(parseYmd('{day(3)}'))")
    ok(f'Sleep puts it to sleep until that day ({sleep()})', sleep() == {'until': day(3)})
    ok('the focus goes on to Wake up', ev("() => document.activeElement.id") == 'pvWake')
    ok('the day field now reads Asleep until', pg.get_attribute('#pvSleepDate', 'aria-label') == 'Asleep until' and pg.input_value('#pvSleepDate') == day(3))
    why = pg.text_content('#pvSide .urg-why')
    ok(f'the panel says it is asleep and until when ({why})', why == f'Asleep until {wd}: no yellow or red from One task per 7 days until it wakes. Due dates still count.')
    ok(f'the Urgency button under the picture says so ({pg.text_content("#pvUrgencyBtn")})', pg.text_content('#pvUrgencyBtn') == f'One task per 7 daysAsleep until {wd}')
    ok('the panel holds no stray text ("null" stood for a part left out)', 'null' not in pg.text_content('#pvSide'))
    ok('no I worked! while it sleeps, beside the button or in the panel', pg.locator('#pvWorked').count() == 0 and pg.locator('#pvSide .urg-worked').count() == 0)
    ok('Activity records it', f'Asleep until {wd}' in acts())
    pg.screenshot(path=str(SHOTS / 'test89_urgency_asleep.png'))

    # ---------- asleep: quiet, but due dates count ----------
    ok(f'asleep it is neither yellow nor red ({urg()})', urg() == [None, None])
    until(pg, lambda: behind() == [])
    ok('Behind its pace goes', behind() == [])
    ok('its garbage goes', ev(f"() => Garbage.breakdown({P}).sys") == 0)
    ok(f'the map shows the Zzz in its place ({kinds()})', kinds() == ['sleep:sleep'])
    greet = ev(f"() => leaderGreeting({P}).text || String(leaderGreeting({P}))")
    ok(f'the leader no longer greets with behind ({greet[:60]})', 'behind' not in greet.lower())
    summ = ev(f"() => ClaudeWork.citySummary().projects.find(x => x.name === 'Garden planner').urgency")
    ok(f'the summary for Claude says it sleeps ({summ})', summ.get('asleep') == f'until {wd}' and summ['state'] == 'calm')
    setp(f"p.todos[0].due = '{day(1)}'")
    ok(f'a task due tomorrow still raises its red bubble, beside the Zzz ({kinds()})', kinds() == ['urgency:red', 'sleep:sleep'])
    setp("p.todos[0].due = ''")

    # ---------- the Zzz moves, and stands still on Still ----------
    frames = set()
    for _ in range(14):
        frames.add(ev(f"() => MapView._bubblesOf('{gp}').find(b => b.kind === 'sleep').frame")); pg.wait_for_timeout(150)
    ok(f'the Zzz turns between its two frames ({frames})', frames == {0, 1})
    ev("() => { Motion.set('still'); MapView.invalidate(); }")
    ok('on Still it shows both Zs', ev(f"() => MapView._bubblesOf('{gp}').find(b => b.kind === 'sleep').frame") == 1)
    ev("() => { Motion.set('full'); MapView.invalidate(); }")
    ev("() => MapView.setBubbleMode('none')")
    ok('No bubbles hides it', kinds() == [])
    ev("() => MapView.setBubbleMode('all')")

    # ---------- changing the day, and until you wake it ----------
    pg.fill('#pvSleepDate', day(5)); pg.dispatch_event('#pvSleepDate', 'change'); pg.wait_for_timeout(200)
    ok(f'a new day moves its wake ({sleep()})', sleep() == {'until': day(5)})
    pg.fill('#pvSleepDate', ''); pg.dispatch_event('#pvSleepDate', 'change'); pg.wait_for_timeout(200)
    ok(f'a cleared day sleeps until you wake it ({sleep()})', sleep() == {'until': ''} and 'Asleep until you wake it' in pg.text_content('#pvUrgencyBtn'))
    ok('it sleeps on a year from now', ev(f"() => asleep({P}, Date.now() + 400 * {D})"))

    # ---------- Wake up: a whole period afresh ----------
    pg.click('#pvWake'); pg.wait_for_timeout(300)
    ok('Wake up ends it, and the focus goes back to Sleep', sleep() is None and ev("() => document.activeElement.id") == 'pvSleep')
    ok('Activity records it', acts()[-1] == 'Woke up')
    ok(f'woken, it is not behind though 9 days passed without a tick ({urg()})', urg() == [None, None] and kinds() == [])
    ok('a week after waking it is yellow, two weeks red', urg(f'Date.now() + 7 * {D} + 60000') == ['yellow', 'yellow'] and urg(f'Date.now() + 14 * {D} + 60000') == ['red', 'red'])
    ok('waking is not news', behind() == [])
    ok('I worked! is back', pg.locator('#pvWorked').count() == 1)

    # ---------- a day that comes wakes it ----------
    setp(f"p.urgency.sleep = {{ until: '{day(2)}' }}")
    at2 = f"parseYmd('{day(2)}') + 3600000"
    ok('asleep until the day comes, awake from it', ev(f"() => asleep({P})") and not ev(f"() => asleep({P}, {at2})"))
    ok(f'on that day it counts afresh: no yellow ({urg(at2)})', urg(at2) == [None, None])
    ok('a week after that day it is yellow', urg(f"parseYmd('{day(2)}') + 7 * {D} + 60000") == ['yellow', 'yellow'])
    setp(f"p.urgency.lastWorked = null; p.urgency.pickedAt = Date.now() - 30 * {D}; delete p.urgency.woke; delete p.urgency.sleep")
    ok(f'awake, a pace never ticked since it was picked owes its periods ({urg()})', urg() == ['red', 'red'])
    setp(f"p.urgency.sleep = {{ until: '{day(2)}' }}")
    ok('after a sleep it starts a whole period from its wake', urg(at2) == [None, None] and urg(f"parseYmd('{day(2)}') + 7 * {D} + 60000") == ['yellow', 'yellow'])

    # ---------- Work until finished sleeps too ----------
    setp(f"p.urgency.system = 'finish'; p.urgency.lastWorked = Date.now() - 3 * {D}; p.urgency.sleep = {{ until: '' }}")
    ok(f'asleep, Work until finished is quiet too ({urg()})', urg() == [None, None] and kinds() == ['sleep:sleep'])
    setp("wakeBuilding(p)")
    ok(f'woken, it has a day afresh: yellow, not red ({urg()})', urg() == ['yellow', 'yellow'])
    ok('a day after waking it is red', urg(f'Date.now() + {D} + 60000') == ['red', 'red'])

    # ---------- None: nothing to put to sleep ----------
    pg.click('#pvSide .urg-opt >> nth=0'); pg.wait_for_timeout(250)
    ok('with no system there is no Sleep, and no stray text', pg.locator('#pvSide .urg-sleep').count() == 0 and 'null' not in pg.text_content('#pvSide'))
    setp(f"p.urgency.sleep = {{ until: '{day(3)}' }}")
    ok('and a sleep kept under None shows no Zzz', kinds() == [] and not ev(f"() => asleep({P})"))
    setp("delete p.urgency.sleep")

    # ---------- reading a city: a day that came is a wake ----------
    read = lambda u: ev(f"() => sanitizeProjects([{{ name: 'Read', urgency: {u} }}])[0].p.urgency")
    r = read(f"{{ system: 'pace', days: 7, sleep: {{ until: '{day(-2)}' }} }}")
    ok(f'a sleep whose day came is read as its wake ({r})', 'sleep' not in r and r.get('woke') == ev(f"() => parseYmd('{day(-2)}')"))
    r = read(f"{{ system: 'pace', days: 7, sleep: {{ until: '{day(4)}' }}, woke: 5 }}")
    ok(f'a sleep still to come is kept, with the last wake ({r})', r.get('sleep') == {'until': day(4)} and r.get('woke') == 5)
    r = read("{ system: 'pace', days: 7, sleep: { until: 'soon' } }")
    ok(f'a day that is no day reads as until you wake it ({r})', r.get('sleep') == {'until': ''})
    r = read("{ system: 'pace', days: 7 }")
    ok(f'a building that never slept reads as before ({r})', 'sleep' not in r and 'woke' not in r)

    # ---------- the Zzz, to look at ----------
    ev(f"() => {{ FullView.close(); MapView.deselect(); const p = {P}; p.urgency.system = 'pace'; p.urgency.sleep = {{ until: '' }}; changed(p); MapView.invalidate(); }}")
    ev("() => { Motion.set('still'); MapView.invalidate(); }")
    pg.wait_for_timeout(300)
    ev(f"() => MapView.setCam({{ x: 0, y: 150, z: 4 }})"); pg.wait_for_timeout(300)
    ok('no status card over the building', ev("() => !App.selectedId"))
    a = ev(f"() => MapView.anchors('{gp}')")
    left = ev("() => document.querySelector('#mapWrap').getBoundingClientRect().left")
    x, y = left + a['topX'], a['topY']
    pg.screenshot(path=str(SHOTS / 'test89_zzz_day.png'), clip={'x': max(0, x - 220), 'y': max(0, y - 120), 'width': 440, 'height': 340})
    ev("() => { Light.setMode('night'); MapView.invalidate(); }")
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(SHOTS / 'test89_zzz_night.png'), clip={'x': max(0, x - 220), 'y': max(0, y - 120), 'width': 440, 'height': 340})
    ev("() => { Motion.set('full'); }")

    ok('no console errors', not errors, errors[:3])
    b.close()
