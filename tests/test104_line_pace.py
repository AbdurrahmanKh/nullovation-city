"""How a line is said (1.0.16, Speaker Pace, Round 1): every line at one pace, a letter every 26 ms at the voice's own
speed, words and voice together; one that would take over 3 seconds lands its words in 3 while the voice keeps its pace
and stops when they are in; and a click on the words while they type shows the rest at once and stops the voice. The
same in Proxima's bubble, a leader's, the Attack panel's line and Hear it in the leader editor."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, until, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--mute-audio'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg, 2000)
    js = pg.evaluate
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    js("() => { Garbage.setOn(false); News._test.forget(); Proxima._test.forget(); }")
    pg.mouse.click(700, 5); pg.wait_for_timeout(200)                          # the first click: the audio may start
    # what each line's voice is given (its letters, seconds a letter), and whether it was stopped
    js("""() => { window.__said = []; const say = Sound.say; Sound.say = (who, chars, step) => { const v = say(who, chars, step), x = { who: String(who), text: chars.join(''), step, stopped: false, real: !!v };
      window.__said.push(x); return { stop: () => { x.stopped = true; if (v) v.stop(); } }; }; }""")
    said = lambda: js("() => window.__said")
    clear = lambda: js("() => { window.__said.length = 0; }")
    # how long a line types: from the letters' first frame to its last, watched a frame at a time in the page
    WATCH = """(sel) => new Promise(res => { let t0 = 0, last = 0; const start = performance.now(); const f = now => { const e = document.querySelector(sel), on = !!e && e.classList.contains('typing');
      if (on && !t0) t0 = now; if (t0 && !on) return res(Math.round(now - t0)); if (now - start > 9000) return res(-1); requestAnimationFrame(f); }; requestAnimationFrame(f); })"""
    state = lambda sel, face: js("([s, f]) => { const e = document.querySelector(s), c = document.querySelector(f); return { typing: e.classList.contains('typing'), on: e.querySelectorAll('.ty.on').length, all: e.querySelectorAll('.ty').length, text: e.textContent, talking: c.classList.contains('talking'), cursor: getComputedStyle(e).cursor, shown: e.getClientRects().length > 0 }; }", [sel, face])

    # ---------- the pace itself ----------
    P = lambda n, speed=1: js("([n, s]) => { const p = linePace(n, s); return [Math.round(p.every * 1000) / 1000, Math.round(p.step * 1000) / 1000, p.said(n), Math.round(n * p.every)]; }", [n, speed])
    ok(f'a short line: a letter every 26 ms, all of it said ({P(60)})', P(60) == [26, 26, 60, 1560])
    ok(f'a line of 87 letters, squeezed into 1.8 seconds until 1.0.15, keeps that pace ({P(87)})', P(87) == [26, 26, 87, 2262])
    ok(f'so does one just under 3 seconds ({P(115)})', P(115) == [26, 26, 115, 2990])
    long = P(183)
    ok(f"Proxima's weekly report, 183 letters: the words land in 3 seconds, the voice still a letter every 26 ms, for 3 seconds ({long})", long[1] == 26 and long[2] == 115 and long[3] == 3000 and long[0] < 26)
    ok(f"a voice's own speed holds: slower at 0.8x, quicker at 1.6x, however long the line ({P(60, 0.8)}, {P(183, 1.6)}, {P(300, 1.6)})",
       P(60, 0.8) == [32.5, 32.5, 60, 1950] and P(183, 1.6) == [16.25, 16.25, 183, 2974] and P(300, 1.6)[1] == 16.25 and P(300, 1.6)[3] == 3000)

    # ---------- a long report of Proxima's, in her bubble ----------
    # last week 25 tasks ticked, the week before 41, 45 added last week: her line is as long as his city's was
    js(f"""() => {{ const g = getProject('{gp}'), D = 86400000, wk = weekStartOf(Date.now());
      for (const p of DB.projects) p.createdAt = wk - 60 * D;
      const put = (n, at, w) => {{ for (let i = 0; i < n; i++) g.activity.push({{ at: at + i * 60000, text: w + i }}); }};
      put(41, wk - 13 * D, 'Done: Old '); put(25, wk - 6 * D, 'Done: Bed '); put(45, wk - 5 * D, 'Added todo: Row ');
      g.activity.sort((a, b) => a.at - b.at); const t = g.todos.filter(x => !x.done); t[0].due = ymd(Date.now() - 3 * D); changed(g); }}""")
    line = js("() => proximaReport('weekly').parts.map(x => typeof x === 'string' ? x : x.t).join('')")
    ok(f'the report is a long one ({len(line)} letters)', len(line) > 140, line)
    js("() => { Hold.setQuiet && Hold.setQuiet(true); Proxima.check(); }"); pg.wait_for_timeout(200)
    def weekly():
        """Her bubble on the weekly report, typing from its start."""
        js("() => { Proxima.hush(); Proxima.open(); }")
        return js("() => document.querySelector('#pxSayText').textContent")
    ok('her bubble opens on it', weekly() == line, js("() => Proxima._test.queue()"))
    js("() => Proxima.hush()"); clear()
    for again in range(3):                           # on a busy PC a frame comes late: the best of three
        ms = js("(w) => { const done = eval(w)('#pxSayText'); Proxima.open(); return done; }", WATCH)
        if ms <= 3300 or again == 2: break
        js("() => Proxima.hush()"); clear()
    ok(f'its words land in 3 seconds ({ms} ms)', 2850 <= ms <= 3300)
    s = said()[-1]
    ok(f"the voice says it at the short lines' pace, so only the start of it ({len(s['text'])} of {len(line)} letters, {s['step'] * 1000:.0f} ms each)", abs(s['step'] - 0.026) < 1e-9 and s['text'] == line[:115] and s['real'])
    ok('it ends by itself with the words, not cut', s['stopped'] is False)
    st = state('#pxSayText', '#pxSayFace')
    ok('then the line is plain words, her face at rest', not st['typing'] and st['all'] == 0 and st['text'] == line and not st['talking'] and st['cursor'] != 'pointer')

    # ---------- a click on the words shows the rest at once (S1) ----------
    clear(); weekly(); pg.wait_for_timeout(500)
    st = state('#pxSayText', '#pxSayFace')
    ok(f'half a second in it still types, and the words show they can be clicked ({st["on"]} of {st["all"]})', st['typing'] and 0 < st['on'] < st['all'] and st['cursor'] == 'pointer')
    pg.screenshot(path=str(SHOTS / '1040-long-line.png'))
    pg.click('#pxSayText'); pg.wait_for_timeout(80)
    st = state('#pxSayText', '#pxSayFace')
    ok('a click on them: the whole line at once, plain, her face at rest', not st['typing'] and st['all'] == 0 and st['text'] == line and not st['talking'])
    ok('and the voice stops', said()[-1]['stopped'] is True)
    ok('her bubble stays open, its report still to hear', st['shown'] and js("() => Proxima._test.queue()").count('weekly') == 1)
    pg.click('#pxSayText'); pg.wait_for_timeout(80)
    ok('a click on a line said already does nothing', state('#pxSayText', '#pxSayFace')['text'] == line and len(said()) == 1)
    js("() => Proxima.hush()")

    # ---------- a leader's line: the ordinary ones too ----------
    js(f"""() => {{ const l = blankLeader({{ name: 'Talal', role: 'Head of Gardens', color: '#8FD0F7' }}); l.voice = {{ ...Sound.voices.make({{ base: 165 }}), from: 'm-bright', pitch: 0, speed: 0.8 }}; DB.leaders.push(l); setLeader(getProject('{gp}'), l.id); window.__l = l.id; persistNow(); }}""")
    js("() => { const g = DB.projects.find(p => p.name === 'Garden planner'); News.add(g, 'one_left', { milestone: 'The very first release of the garden planner', task: 'Add plant icons' }, { ref: { tid: g.todos.find(t => t.text === 'Add plant icons').id } }); }")
    lid = js("() => window.__l"); clear()
    js(f"() => News.openFace('ld:{lid}')"); pg.wait_for_timeout(250)
    st = state('#ldSayText', '#ldSayFace'); s = said()[-1]
    ok(f"a leader's line of {st['all']} letters at its own voice's pace, 0.8x ({s['step'] * 1000:.1f} ms a letter), words and voice alike", st['typing'] and abs(s['step'] - 0.0325) < 1e-9 and s['text'] == st['text'][:round(min(st['all'] * 32.5, 3000) / 32.5)], (st, s))
    pg.click('#ldSayText'); until(pg, lambda: not state('#ldSayText', '#ldSayFace')['typing'], 1000)
    st = state('#ldSayText', '#ldSayFace')
    ok('a click shows it whole there too, the bubble staying open', not st['typing'] and st['all'] == 0 and st['shown'] and said()[-1]['stopped'])
    js("() => News.redraw()"); pg.wait_for_timeout(60)
    ok('drawn again, it stays whole', not state('#ldSayText', '#ldSayFace')['typing'])
    js("() => News.hide()")

    # ---------- the Attack panel's line, and Hear it ----------
    js(f"() => {{ Attack.open(); Attack._test.pick('{gp}', []); }}"); pg.wait_for_timeout(150)
    st = state('#atkLeadLine', '#atkLeadFace')
    ok('the Attack panel: its leader\'s line types, and shows it can be clicked', st['typing'] and st['cursor'] == 'pointer', st)
    pg.click('#atkLeadLine'); until(pg, lambda: not state('#atkLeadLine', '#atkLeadFace')['typing'], 1000)
    ok('a click shows it whole', not state('#atkLeadLine', '#atkLeadFace')['typing'])
    js("() => Attack.close()"); pg.wait_for_timeout(200)
    js(f"() => {{ const g = getProject('{gp}'); g.todos.find(t => t.text === 'Draw the beds on a grid').text = 'Draw the beds on a grid with every path between them marked'; changed(g); }}")
    pg.click('#btnOpenLeaders'); pg.wait_for_timeout(200)
    pg.click(f'#ldList .ld-tile[data-id="{lid}"]'); pg.wait_for_timeout(300)
    pg.click('#ldVoiceToggle'); pg.wait_for_timeout(200)
    whole = js("() => document.querySelector('#ldVoiceLine').textContent"); clear()
    pg.click('#ldHear'); pg.wait_for_timeout(300)
    st = js("() => { const e = document.querySelector('#ldVoiceLine'); return [e.classList.contains('typing'), e.querySelectorAll('.ty.on').length, getComputedStyle(e).cursor]; }"); s = said()[-1]
    n = round(min(len(whole) * 32.5, 3000) / 32.5)
    ok(f'Hear it says the greeting at the same pace ({len(s["text"])} of {len(whole)} letters)', st[0] and 0 < st[1] <= 14 and st[2] == 'pointer' and abs(s['step'] - 0.0325) < 1e-9 and s['text'] == whole[:n], (st, s, whole))
    pg.click('#ldVoiceLine'); pg.wait_for_timeout(80)
    ok('a click on the words ends it: the line whole, the voice stopped', js("() => { const e = document.querySelector('#ldVoiceLine'); return [e.classList.contains('typing'), e.textContent, e.hidden]; }") == [False, whole, False] and said()[-1]['stopped'])
    js("() => Leaders.close(false)")

    # ---------- Still, and nothing kept ----------
    js("() => Motion.set('still')"); clear()
    ok('on Still a line shows whole at once, with no voice, as before', weekly() == line and not state('#pxSayText', '#pxSayFace')['typing'] and said() == [])
    js("() => { Proxima.hush(); Motion.set(null); }")
    ok('no console errors', not errors, errors[:3])
    b.close()
