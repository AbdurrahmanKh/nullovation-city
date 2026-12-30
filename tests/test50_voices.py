"""Character voices (0.1.82), and the voice section redone (0.2.4, Leader Voice UX, Rounds 1 to 4).

His rules: "a preset just change the settings below it", and "I don't want special voices". Every voice is one
instrument, a blip per letter; a voice is only its settings, and a pick only sets them. The picks are five male and five
female; Gus's, Proxima's and Quill's are their own (C1), and Its own is gone. A leader that never picked keeps its sound
exactly, shown since 0.2.5 as the pick it is closest to, tuned ("not picked yet should be impossible. because it
already is using what we have"); a new leader starts on a pick from its id (O1). The section folds under one header, its
voice's name and Hear it on it, closed at first and then as left (F3); open, the line, one dropdown with Male and Female
(P1), Start from a leader's voice (a grid of leaders, naming nobody once picked), and every setting in two groups, How it
sounds and How it talks. Nothing saves until Save; closing the section (F1) or leaving the editor with a change not saved
asks Save it or Drop it. Hear it with the section closed types the line under the header while it plays (F2). A test has
no ears: sounds are rendered offline."""
from playwright.sync_api import sync_playwright
from testkit import FILE, SH, TEST_CITY, round_news

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

def fnv(s):
    x = 2166136261
    for c in s: x = ((x ^ ord(c)) * 16777619) & 0xFFFFFFFF
    return x
BASES, DUTY_TONE = [131, 147, 165, 175, 196, 220, 247], [0.85, 0.55, 0.25]   # duties 0.125, 0.25, 0.5, as tones
PICKS = ['m-deep', 'm-gruff', 'm-warm', 'm-steady', 'm-bright', 'f-low', 'f-soft', 'f-warm', 'f-steady', 'f-bright']

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); pg.wait_for_timeout(2000)
    js = pg.evaluate
    pg.mouse.click(150, 560); pg.wait_for_timeout(300)                  # the first click, on the side bar's empty part, lets the audio start
    ids = js("() => Object.fromEntries(DB.projects.map(p => [p.name, p.id]))")
    gp = ids['Garden planner']
    said = lambda: [x['id'] for x in js("() => Sound._test.log()") if x['group'] == 'voices']
    clear = lambda: js("() => Sound._test.clear()")

    # ---------- the voices: one instrument, ten picks that only set its settings ----------
    pr = js("() => Sound.voices.presets.map(p => ({ id: p.id, group: p.group, name: p.name, keys: Object.keys(p.v).sort() }))")
    groups = {g: [x['name'] for x in pr if x['group'] == g] for g in ('male', 'female', 'city')}
    ok(f"ten picks: five male and five female, and none of the city's three (C1) ({groups})", groups == {'male': ['Deep', 'Gruff', 'Warm', 'Steady', 'Bright'], 'female': ['Low', 'Soft', 'Warm', 'Steady', 'Bright'], 'city': []} and len(pr) == 10)
    keys = sorted(['base', 'tone', 'range', 'speed', 'every', 'len', 'wobble', 'robot', 'radio', 'gain'])
    ok('every pick is the same settings, nothing more: no kid, no sparkle', all(x['keys'] == keys for x in pr))
    own = js("() => ['ld_a1', 'ld_b2', 'ld_c3', 'ld_x9q', 'x1'].map(id => { const v = Sound.voices.of('ld:' + id); return [id, v.base, v.tone, v.range, v.len, v.every, v.speed, v.gain, v.robot, v.radio]; })")
    want = [[i, BASES[fnv('ld:' + i) % 7], DUTY_TONE[(fnv('ld:' + i) >> 8) % 3], 4, 0.055, 2, 1, 1, False, False] for i in ['ld_a1', 'ld_b2', 'ld_c3', 'ld_x9q', 'x1']]
    ok("a leader that never picked keeps its sound exactly, from its id, as since 0.1.78 (O2)", own == want, own)
    gus = js("() => [Sound.voices.of('gus'), Sound.voices.of('proxima'), Sound.voices.of('quill')]")
    ok("Gus, Proxima and Quill keep their own voices: Gus low with a blip every third letter, Proxima through her radio", gus[0]['base'] == 98 and gus[0]['every'] == 3 and gus[0]['tone'] == 0.25 and gus[1]['radio'] and gus[1]['base'] == 330 and gus[2]['base'] == 523)
    r = js("async () => [await Sound._test.render('voice:gus', 5), await Sound._test.render('voice:quill', 5), await Sound._test.render('voice:ld:x1', 5)]")
    ok(f"Gus and a leader sound as at 0.1.81 (peak, loudness, length: {[(x['peak'], x['rmsDb'], x['seconds']) for x in r]})", (r[0]['peak'], r[0]['rmsDb'], r[0]['seconds']) == (0.065, -28.3, 1.79) and (r[2]['peak'], r[2]['rmsDb'], r[2]['seconds']) == (0.072, -32.7, 1.79))
    ok(f"Quill's sparkle is gone: his line ends with its last letter ({r[1]['seconds']} s, 2.29 with the sparkle)", r[1]['seconds'] < 1.85 and not r[1]['bad'])
    st = js("() => ['ld_a1', 'ld_b2', 'ld_c3', 'ld_d4', 'ld_e5', 'ld_f6', 'ld_g7', 'ld_h8', 'ld_i9', 'ld_j0', 'ld_k1', 'ld_l2'].map(id => { const v = Sound.voices.start({ id }); return [v.from, v.pitch, v.base]; })")
    again = js("() => Sound.voices.start({ id: 'ld_a1' }).from")
    ok(f"a new leader's first voice is one of the ten picks, from its id, so two seldom start alike (O1) ({sorted(set(x[0] for x in st))})",
       all(x[0] in PICKS and x[1] == 0 for x in st) and len(set(x[0] for x in st)) >= 5 and again == st[0][0])

    # ---------- as loud as a leader's ----------
    g = js("async () => { const out = {}; for (const p of Sound.voices.presets) out[p.id] = await Sound.voices.loudness(p.v); out.leader = await Sound.voices.loudness(Sound.voices.make({ base: 196 })); return out; }")
    ok(f"the leaders' sound at 196 Hz is the measure, so its gain is 1 ({g['leader']})", g['leader'] == 1)
    ok(f"every pick gets a gain to play as loud as it, between a fifth and five times ({g})", all(0.2 <= v <= 5 for v in g.values()) and len(set(g.values())) > 5)
    ok('the soft triangle is turned down, as the voice board heard it', g['f-soft'] < 0.8)

    # ---------- a voice from before: plain settings, its sound kept (O2) ----------
    old = js("() => sanitizeLeaders([{ id: 'o1', name: 'A', voice: { from: 'own', pitch: 2, base: 196.4, tone: 0.25 } }, { id: 'o2', name: 'B', voice: { from: 'gus', pitch: 0, base: 98, every: 3 } }, { id: 'o3', name: 'C', voice: { from: 'm-deep', pitch: -1, base: 98.16 } }]).map(l => [l.voice.from, l.voice.pitch, l.voice.base])")
    ok(f"a voice from Its own, Gus, Proxima or Quill reads as plain settings with no pick, its note kept; a pick stays ({old})", old == [[None, 2, 196.4], [None, 0, 98], ['m-deep', -1, 98.16]])
    nr = js("""() => { const V = Sound.voices, out = {}; for (const k of ['gus', 'proxima', 'quill']) out[k] = [V.nearest(V.of(k)).from, V.nearest(V.of(k)).pitch];
      out.own = []; for (const b of [131, 147, 165, 175, 196, 220, 247]) for (const t of [0.25, 0.55, 0.85]) { const n = V.nearest(V.make({ base: b, tone: t })); out.own.push([b, t, n.from, n.pitch, Math.abs(12 * Math.log2(b / V.presets.find(p => p.id === n.from).v.base) - n.pitch) < 0.5]); }
      out.steady = [V.nearest(V.make({ base: 147 })), V.nearest(V.make({ base: 247 }))].map(n => [n.from, n.pitch]); return out; }""")
    ok(f"every voice is a pick, tuned (0.2.5): Gus the Deep a step down, Proxima Bright, Quill Bright 8 up, the leaders' sound Steady ({nr['gus']}, {nr['proxima']}, {nr['quill']}, {nr['steady']})",
       nr['gus'] == ['m-deep', -1] and nr['proxima'] == ['f-bright', 0] and nr['quill'] == ['f-bright', 8] and nr['steady'] == [['m-steady', 0], ['f-steady', 0]])
    ok("every leader's own voice, 7 notes by 3 pulses, is close to a pick within the pitch slider, its pitch the nearest semitone", all(x[2] in PICKS and abs(x[3]) <= 12 and x[4] for x in nr['own']), [x for x in nr['own'] if not x[4]])

    # ---------- the section, closed ----------
    lid = js(f"""() => {{ const l = blankLeader({{ name: 'Talal', role: 'Head of Gardens', color: '#B9A3E3' }}); DB.leaders.push(l); getProject('{gp}').leader = l.id;
      const lu = blankLeader({{ name: 'Lulu', role: 'Happiness', color: '#F08BB4' }}); lu.voice = sanitizeVoice({{ ...Sound.voices.presets[0].v, from: 'm-deep', pitch: -1, base: 98.16, wobble: 0.15 }}); DB.leaders.push(lu);
      persistNow(); Leaders.refreshAll(); return l.id; }}""")
    luid, qid = js("() => [DB.leaders.find(l => l.name === 'Lulu').id, 'quill']")   # Quill, a leader since 0.2.15
    own_hz = BASES[fnv('ld:' + lid) % 7]
    exp = js(f"""() => {{ const v = Sound.voices.own(getLeader('{lid}')), n = Sound.voices.nearest(v), p = Sound.voices.presets.find(x => x.id === n.from);
      const tuned = n.pitch !== 0 || VOICE_KEYS.some(k => v[k] !== p.v[k]);
      return {{ from: n.from, pitch: n.pitch, name: p.name + ', ' + p.group + (tuned ? ', tuned' : ''), pick: p.name + ', ' + p.group + Math.round(p.v.base) + ' Hz', pname: p.name }}; }}""")
    exp_pitch = f"{own_hz} Hz" + (f", {'+' if exp['pitch'] > 0 else ''}{exp['pitch']} from {exp['pname']}" if exp['pitch'] else '')
    before = js(f"() => {{ const p = getProject('{gp}'); return [p.updatedAt, p.activity.length]; }}")
    pg.click('#btnOpenLeaders'); pg.wait_for_timeout(200)
    pg.click(f'#ldList .ld-tile[data-id="{lid}"]'); pg.wait_for_timeout(300)
    lay = js("""() => { const f = [...document.querySelectorAll('#ldEdit .ld-form > *')].map(e => e.className.split(' ').filter(c => c.startsWith('ld-')).pop() || e.className);
      const v = document.querySelector('.ld-voice'), r = v.getBoundingClientRect(), form = document.querySelector('#ldEdit .ld-form').getBoundingClientRect();
      return { order: f, full: Math.round(r.width) >= Math.round(form.width) - 4, head: [...v.querySelector('.ld-vhead').children].map(e => e.id),
        label: document.querySelector('#ldVoiceH').textContent, name: document.querySelector('#ldVoiceName').textContent, exp: document.querySelector('#ldVoiceToggle').getAttribute('aria-expanded'),
        body: document.querySelector('#ldVoiceBody').hidden, line: document.querySelector('#ldVoiceLine').hidden, h: Math.round(r.height),
        old: /its own|fine-tune|kid/i.test(v.textContent) || !!v.querySelector('.ld-vchip') }; }""")
    ok(f"the Voice section sits under Leads and How it talks, across the editor ({lay['order']})", lay['order'][lay['order'].index('ld-leads'):][:3] == ['ld-leads', 'ld-talks', 'ld-voice'] and lay['full'])
    ok(f"closed, it is one header: Voice, its voice's name and Hear it (Round 3) ({lay['head']}, {lay['name']}, {lay['h']} px)", lay['head'] == ['ldVoiceToggle', 'ldHear'] and lay['label'] == 'Voice' and lay['exp'] == 'false' and lay['body'] and lay['line'] and lay['h'] < 60)
    ok(f"a leader that never picked shows the pick its voice is closest to, never Not picked yet (0.2.5) ({lay['name']}), and nothing of Its own, Fine-tune or a Kid is left", lay['name'] == exp['name'] and not lay['old'])
    pg.screenshot(path=str(SH / '500-voice-closed.png'))

    clear()
    pg.click('#ldHear'); pg.wait_for_timeout(250)
    st = js("() => [!document.querySelector('#ldVoiceLine').hidden, document.querySelector('#ldVoiceLine').classList.contains('typing'), document.querySelector('#ldEdit .ld-big').classList.contains('talking'), document.querySelectorAll('#ldVoiceLine .ty').length, document.querySelector('#ldVoiceBody').hidden]")
    ok(f"Hear it plays it without opening: the line types out under the header while it plays, the face talks (F2) ({said()})", st[0] and st[1] and st[2] and st[3] > 20 and st[4] and said() == ['voice:preview'])
    pg.wait_for_timeout(2200)
    ok('then the line folds away and the face rests', js("() => [document.querySelector('#ldVoiceLine').hidden, document.querySelector('#ldEdit .ld-big').classList.contains('talking')]") == [True, False])
    ok('nothing kept for hearing it', js(f"() => 'voice' in getLeader('{lid}')") is False)

    # ---------- open: the line, the dropdown, Start from, the two groups, Save and Cancel ----------
    pg.click('#ldVoiceToggle'); pg.wait_for_timeout(200)
    op = js("""() => { const v = document.querySelector('.ld-voice'), gs = [...v.querySelectorAll('.ld-vgroup')];
      return { exp: document.querySelector('#ldVoiceToggle').getAttribute('aria-expanded'), line: !document.querySelector('#ldVoiceLine').hidden && document.querySelector('#ldVoiceLine').textContent,
        pick: document.querySelector('#ldVoicePick').textContent, from: document.querySelector('#ldVoiceFrom').textContent,
        groups: gs.map(g => [g.querySelector('.ld-vgroup-head .lbl').textContent, g.querySelector('.ld-vgroup-head .note').textContent, [...g.querySelectorAll('.ld-vslider .lbl')].map(l => l.textContent), [...g.querySelectorAll('.ld-vswitch b')].map(b => b.textContent)]),
        side: gs.length === 2 && Math.abs(gs[0].getBoundingClientRect().top - gs[1].getBoundingClientRect().top) < 2,
        pitch: [document.querySelector('#ldV-pitch').min, document.querySelector('#ldV-pitch').max, document.querySelector('#ldV-pitch').value, document.querySelector('.ld-vpitch output').textContent],
        outs: [...v.querySelectorAll('.ld-vslider output')].map(o => o.textContent).slice(1),
        save: [document.querySelector('#ldVoiceSave').disabled, document.querySelector('#ldVoiceCancel').disabled, document.querySelector('.ld-vfoot .note').textContent] }; }""")
    ok(f"open: the line under the header, then the dropdown on that pick and Start from a leader's voice ({op['pick']}, {op['from']})", op['exp'] == 'true' and ' Next up: ' in (op['line'] or '') and op['pick'] == exp['pick'] and op['from'] == "Start from a leader's voice")
    ok(f"the two groups side by side: How it sounds, How it talks (T1) ({op['groups']})", op['side'] and op['groups'] == [['How it sounds', 'its note and its color', ['Pitch', 'Tone', 'Range', 'Wobble'], ['Robot', 'Radio']], ['How it talks', 'how its line types out', ['Speed', 'Chatter', 'Length'], []]])
    ok(f"the pitch slider, 12 semitones down to 12 up, its own note as far from the pick as it is ({op['pitch']})", op['pitch'] == ['-12', '12', str(exp['pitch']), exp_pitch])
    ok(f"each setting says where it is in words, as now (T2) ({op['outs']})", op['outs'] == ['Thin', 'Lively', 'None', '1.00x', 'Every 2nd letter', '55 ms'] or (len(op['outs']) == 6 and op['outs'][4] == 'Every 2nd letter'))
    ok(f"Save and Cancel greyed out until something changes ({op['save']})", op['save'] == [True, True, 'Nothing in Voice saves until Save.'])
    al = js("() => { const c = [...document.querySelectorAll('.ld-vgroup')][0], tr = [...c.querySelectorAll('.ld-vtrack')].map(t => [Math.round(t.getBoundingClientRect().left), Math.round(t.getBoundingClientRect().width)]); return tr; }")
    ok(f"a group's sliders share their columns, Pitch's longer readout included ({al})", len({tuple(x) for x in al}) == 1)
    pg.screenshot(path=str(SH / '501-voice-open.png'))

    # ---------- the dropdown (P1) ----------
    pg.focus('#ldVoicePick'); pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(150)
    dd = js("""() => ({ exp: document.querySelector('#ldVoicePick').getAttribute('aria-expanded'), focus: document.activeElement.dataset.voice || document.activeElement.className,
      rows: [...document.querySelectorAll('#ldVoiceList > li')].map(li => li.classList.contains('ld-vsep') ? '|' + li.textContent : li.querySelector('.ld-vopt-name').textContent + ' ' + li.querySelector('.ld-vopt-hz').textContent),
      notes: [...document.querySelectorAll('#ldVoiceList .qa-note')].every(n => n.textContent.length > 8), sel: document.querySelectorAll('#ldVoiceList [aria-selected="true"]').length })""")
    ok(f"one dropdown, Male and Female as separators, each pick low to high with its pitch and its sound ({dd['rows']})", dd['exp'] == 'true' and dd['rows'] == ['|Male', 'Gruff 92 Hz', 'Deep 104 Hz', 'Warm 123 Hz', 'Steady 147 Hz', 'Bright 175 Hz', '|Female', 'Low 185 Hz', 'Warm 220 Hz', 'Steady 247 Hz', 'Soft 262 Hz', 'Bright 330 Hz'] and dd['notes'] and dd['sel'] == 1)
    ok('the down arrow opens it on its pick', dd['focus'] == exp['from'])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc closes the list alone, back on the dropdown, the editor still open', js("() => [!!document.querySelector('#ldVoiceList'), document.activeElement.id, Leaders.editorOpen()]") == [False, 'ldVoicePick', True])
    clear()
    pg.click('#ldVoicePick'); pg.wait_for_timeout(150)
    pg.click('#ldVoiceList [data-voice="f-soft"]'); pg.wait_for_timeout(300)
    sv = js(f"""() => ({{ pick: document.querySelector('#ldVoicePick').textContent, name: document.querySelector('#ldVoiceName').textContent, kept: 'voice' in getLeader('{lid}'),
      save: document.querySelector('#ldVoiceSave').disabled, outs: [...document.querySelectorAll('.ld-vslider output')].map(o => o.textContent) }})""")
    ok(f"a pick sets every setting and says the line in it, its name on the header ({sv['pick']}, {sv['name']}, {said()})", sv['pick'] == 'Soft, female262 Hz' and sv['name'] == 'Soft, female' and said() == ['voice:preview'] and sv['outs'][1] == 'Soft' and sv['outs'][4] == '0.95x')
    ok('nothing saves until Save: the leader keeps no voice yet, and Save lights up', sv['kept'] is False and sv['save'] is False)
    ok("the pick shows in the leader's color in the list", js("() => { document.querySelector('#ldVoicePick').click(); const o = document.querySelector('#ldVoiceList [aria-selected=\"true\"]'); const c = getComputedStyle(o).backgroundColor; document.querySelector('#ldVoicePick').click(); return [o.dataset.voice, c]; }") == ['f-soft', 'rgb(185, 163, 227)'])
    pg.focus('#ldV-pitch')
    for _ in range(3): pg.keyboard.press('ArrowRight')
    pg.wait_for_timeout(400)
    pt = js("() => [document.querySelector('.ld-vpitch output').textContent, document.querySelector('#ldVoiceName').textContent]")
    ok(f"Pitch moves the note in semitones, saying how far and from which pick, and the header says tuned ({pt})", pt == ['312 Hz, +3 from Soft', 'Soft, female, tuned'])
    ok('a slider let go says the line again', said().count('voice:preview') >= 2)
    clear()
    pg.click('#ldVoiceCancel'); pg.wait_for_timeout(300)
    ok(f"Cancel goes back to what was saved, and says it ({said()})", js("() => [document.querySelector('#ldVoiceName').textContent, document.querySelector('#ldVoicePick').textContent, document.querySelector('#ldV-pitch').value, document.querySelector('#ldVoiceSave').disabled]") == [exp['name'], exp['pick'], str(exp['pitch']), True] and said() == ['voice:preview'])

    pg.click('#ldVoicePick'); pg.wait_for_timeout(150)
    pg.click('#ldVoiceList [data-voice="f-soft"]'); pg.wait_for_timeout(300)
    pg.focus('#ldV-pitch')
    for _ in range(3): pg.keyboard.press('ArrowRight')
    pg.click('#ldVoiceSave'); pg.wait_for_timeout(600)
    v = js(f"() => getLeader('{lid}').voice")
    ok(f"Save keeps it: the pick, the pitch moved from it, every setting ({v['from']}, {v['pitch']}, {v['base']})", v['from'] == 'f-soft' and v['pitch'] == 3 and abs(v['base'] - 311.57) < 0.01 and v['tone'] == 0.05)
    ok(f"measured as it is saved, to play as loud as a leader's ({v['gain']})", abs(v['gain'] - js("async () => Sound.voices.loudness(getLeader(Leaders.editing().id).voice)")) < 0.002 and v['gain'] != 1)
    ok('Save and Cancel grey again', js("() => [document.querySelector('#ldVoiceSave').disabled, document.querySelector('#ldVoiceCancel').disabled]") == [True, True])
    js("() => { const r = document.querySelector('#ldV-tone'); r.value = '85'; r.dispatchEvent(new Event('input')); r.dispatchEvent(new Event('change')); }")
    pg.click('#ldV-robot'); pg.click('#ldVoiceSave'); pg.wait_for_timeout(600)
    v2 = js(f"() => getLeader('{lid}').voice")
    ok(f"a setting and a switch change only themselves, the pick still its start ({v2['tone']}, {v2['robot']}, {v2['from']})", v2['tone'] == 0.85 and v2['robot'] is True and v2['from'] == 'f-soft' and v2['pitch'] == 3)
    r = js(f"async () => [await Sound._test.render('voice:ld:{lid}', 5)]")
    ok(f"a thin robot is measured again, and renders clean ({v2['gain']}, {r[0]['peak']})", v2['gain'] != v['gain'] and not r[0]['bad'] and 0.01 < r[0]['peak'] < 0.9)
    ok(f"not work: Updated and Activity stay ({before})", js(f"() => {{ const p = getProject('{gp}'); return [p.updatedAt, p.activity.length]; }}") == before)

    # ---------- closing the section before Save asks, as Done does (F1) ----------
    pg.focus('#ldV-pitch'); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(200)
    pg.click('#ldVoiceToggle'); pg.wait_for_timeout(200)
    ak = js("() => { const a = document.querySelector('#ldVoiceAsk'); return [!a.hidden, a.textContent, a.previousElementSibling && a.previousElementSibling.className, document.activeElement.id, !document.querySelector('#ldVoiceBody').hidden]; }")
    ok(f"closing the section with a change not saved asks under the header ({ak[1]})", ak[0] and ak[1] == "Talal's voice changed. Save it before closing?Save itDrop it" and ak[2] == 'ld-vhead' and ak[3] == 'ldVoiceAskSave' and ak[4])
    pg.click('#ldVoiceAskDrop'); pg.wait_for_timeout(300)
    ok('Drop it puts the voice back and the section closes', js(f"() => [document.querySelector('#ldVoiceBody').hidden, document.querySelector('#ldVoiceAsk').hidden, getLeader('{lid}').voice.pitch, document.querySelector('#ldVoiceName').textContent]") == [True, True, 3, 'Soft, female, tuned'])

    # ---------- as left, for every leader, until a reload (F3) ----------
    pg.click('#ldVoiceToggle'); pg.wait_for_timeout(150)
    pg.click(f'#ldList .ld-tile[data-id="{luid}"]'); pg.wait_for_timeout(300)
    ok("another leader's editor opens with the section as it was left", js("() => [document.querySelector('#ldVoiceToggle').getAttribute('aria-expanded'), document.querySelector('#ldVoiceName').textContent]") == ['true', 'Deep, male, tuned'])

    # ---------- Start from a leader's voice: a grid of the others, naming nobody once picked ----------
    pg.click(f'#ldList .ld-tile[data-id="{lid}"]'); pg.wait_for_timeout(300)
    pg.click('#ldVoiceFrom'); pg.wait_for_timeout(250)
    fr = js(f"""() => ({{ title: document.querySelector('#pnTitle').textContent, tiles: [...document.querySelectorAll('#ldFromGrid .ld-from-opt')].map(t => [t.dataset.id, t.querySelector('.ld-from-name').textContent, !!t.querySelector('.ld-face')]),
      focus: document.activeElement.dataset.id }})""")
    ok(f"it opens every other leader, a face and a name each, in a small panel ({fr['tiles']})", fr['title'] == "Start from a leader's voice" and [t[1] for t in fr['tiles']] == ['Gus Grimsby', 'Proxima Pace', 'Quill', 'Lulu'] and all(t[2] for t in fr['tiles']) and lid not in [t[0] for t in fr['tiles']] and fr['focus'] == 'gus')
    pg.screenshot(path=str(SH / '502-voice-leaders.png'))
    clear()
    pg.click(f'#ldFromGrid [data-id="{luid}"]'); pg.wait_for_timeout(300)
    lu = js("""() => ({ panel: Panel.isOpen(), focus: document.activeElement.id, pick: document.querySelector('#ldVoicePick').textContent, name: document.querySelector('#ldVoiceName').textContent,
      pitch: document.querySelector('.ld-vpitch output').textContent, wob: document.querySelector('#ldV-wobble').value, said: /lulu/i.test(document.querySelector('.ld-voice').textContent), save: document.querySelector('#ldVoiceSave').disabled })""")
    ok(f"a click brings its voice in: its pick in the dropdown, the sliders moved, and Lulu named nowhere ({lu}, {said()})", not lu['panel'] and lu['focus'] == 'ldVoiceFrom' and lu['pick'] == 'Deep, male104 Hz' and lu['name'] == 'Deep, male, tuned' and lu['pitch'] == '98 Hz, -1 from Deep' and lu['wob'] == '15' and not lu['said'] and lu['save'] is False and said() == ['voice:preview'])
    pg.click('#ldVoiceFrom'); pg.wait_for_timeout(200)
    pg.click(f'#ldFromGrid [data-id="{qid}"]'); pg.wait_for_timeout(300)
    ok("a leader that never picked brings its sound as the pick it is closest to: Quill's, Bright 8 up, 523 Hz", js("() => [document.querySelector('#ldVoicePick').textContent, document.querySelector('#ldVoiceName').textContent, document.querySelector('.ld-vpitch output').textContent]") == ['Bright, female330 Hz', 'Bright, female, tuned', '523 Hz, +8 from Bright'])
    pg.click('#ldVoiceFrom'); pg.wait_for_timeout(200)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    ok('Esc closes the panel with nothing changed, the editor still open', js("() => [Panel.isOpen(), Leaders.editorOpen(), document.querySelector('.ld-vpitch output').textContent]") == [False, True, '523 Hz, +8 from Bright'])

    # ---------- leaving with a change not saved asks first (Round 3, part 7) ----------
    pg.click('#ldDone'); pg.wait_for_timeout(250)
    ak = js("() => { const a = document.querySelector('#ldVoiceAsk'); return [!a.hidden, a.textContent, a.nextElementSibling && a.nextElementSibling.className, Leaders.editorOpen()]; }")
    ok(f"Done asks first, over Done ({ak[1]})", ak[0] and ak[1] == "Talal's voice changed. Save it before closing?Save itDrop it" and 'ld-actions' in (ak[2] or '') and ak[3])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc on the ask keeps the editor as it was, the change still there', js("() => [document.querySelector('#ldVoiceAsk').hidden, Leaders.editorOpen(), document.querySelector('#ldVoiceSave').disabled]") == [True, True, False])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc in the editor asks too', js("() => [!document.querySelector('#ldVoiceAsk').hidden, Leaders.editorOpen()]") == [True, True])
    pg.click('#ldVoiceAskSave'); pg.wait_for_timeout(700)
    ok('Save it keeps the voice and closes the editor', js(f"() => [getLeader('{lid}').voice.base, getLeader('{lid}').voice.from, Leaders.editorOpen()]") == [523, 'f-bright', False])
    pg.click(f'#ldList .ld-tile[data-id="{lid}"]'); pg.wait_for_timeout(300)
    pg.click('#ldVoicePick'); pg.click('#ldVoiceList [data-voice="m-warm"]'); pg.wait_for_timeout(200)
    pg.click(f'#ldList .ld-tile[data-id="{luid}"]'); pg.wait_for_timeout(200)
    ok('another leader asks first too; Drop it opens it with the voice as it was', js("() => !document.querySelector('#ldVoiceAsk').hidden") is True)
    pg.click('#ldVoiceAskDrop'); pg.wait_for_timeout(300)
    ok('... and it is open', js(f"() => [Leaders.editing().id, getLeader('{lid}').voice.base]") == [luid, 523])
    # closed from outside, the change is offered in a toast
    pg.click('#ldVoicePick'); pg.click('#ldVoiceList [data-voice="f-low"]'); pg.wait_for_timeout(200)
    js(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(300)
    tt = js("() => [document.querySelector('#toast').textContent, Leaders.editorOpen()]")
    ok(f"closed from outside, the change is not lost: a toast offers to save it ({tt})", tt == ["Lulu's voice was not saved. Save it", False])
    pg.click('#toast .toast-act'); pg.wait_for_timeout(600)
    ok('Save it there keeps it', js(f"() => getLeader('{luid}').voice.from") == 'f-low')
    js("() => { FullView.close(); MapView.deselect(); }"); pg.wait_for_timeout(200)   # its status card would read the news below
    js(f"() => {{ getLeader('{lid}').voice = sanitizeVoice({{ ...Sound.voices.presets.find(p => p.id === 'm-deep').v, from: 'm-deep', pitch: -1, base: 98.16 }}); persistNow(); }}")

    # ---------- the leader talks in it ----------
    # what Claude added waits in News (0.1.96), and a click on the leader's face opens it; the editor is closed first, as
    # an open editor holds a bubble that would open by itself for a break (0.1.91, City as My Terminal, L2)
    js("() => { Leaders.closeEditor(); Leaders.close(); }"); pg.wait_for_timeout(200)
    js("() => News._test.typeMs(26)")
    face = lambda: js(f"() => document.querySelector('#newsList .news-tile[data-k=\"ld:{lid}\"] .news-face').click()")
    heard = lambda: js("() => document.querySelector('#ldSayClose').click()")          # its x: read, and the bubble closes
    clear()
    js(f"() => News.add(getProject('{gp}'), 'added', {{ what: 'a note' }})"); pg.wait_for_timeout(200)
    face(); pg.wait_for_timeout(400)
    ok(f"its news in its bubble, opened from its face, in the voice saved ({said()})", said() == ['voice:ld:' + lid] and js(f"() => JSON.stringify(Sound.voices.of('ld:{lid}')) === JSON.stringify(getLeader('{lid}').voice)"))
    heard(); pg.wait_for_timeout(100)

    # a quick voice types its line quicker: the same line, at 1.6x and at 0.6x; the card's line ends with its time
    # ("Just now."), so the words are short, for a line a 1.6x voice says whole in 0.75 s (35 letters)
    def typed_after(speed, ms):
        js(f"() => {{ const l = getLeader('{lid}'); l.voice = sanitizeVoice({{ ...l.voice, speed: {speed} }}); }}")
        js(f"() => News.add(getProject('{gp}'), 'added', {{ what: 'a note, ' + {speed} }})"); face(); pg.wait_for_timeout(ms)
        st = js("() => [document.querySelector('#ldSayText').classList.contains('typing'), document.querySelectorAll('#ldSayText .ty.on').length, document.querySelectorAll('#ldSayText .ty').length]")
        heard(); pg.wait_for_timeout(150)
        return st
    fast, slow = typed_after(1.6, 750), typed_after(0.6, 750)
    ok(f"its speed paces the typing too: after 0.75 s a 1.6x voice has said its line whole, a 0.6x one is still at it ({slow[1]} of {slow[2]} letters)", fast[0] is False and slow[0] is True and 0 < slow[1] < slow[2] * 0.75)

    # ---------- kept: saved, after a reload, in a backup and a project file ----------
    kept = js(f"() => {{ const l = getLeader('{lid}'); l.voice = sanitizeVoice({{ ...l.voice, speed: 0.9 }}); persistNow(); return l.voice; }}")
    pg.reload(); pg.wait_for_timeout(2000)
    ok(f"kept after a reload ({kept['from']}, {kept['pitch']})", js(f"() => getLeader('{lid}').voice") == kept and kept['from'] == 'm-deep' and kept['pitch'] == -1)
    bk = js(f"async () => {{ const b = await buildBackup(); return b.leaders.find(l => l.id === '{lid}').voice; }}")
    ok('a backup carries it', bk == kept)
    pf = js(f"async () => (await Leaders.carry(getLeader('{lid}'))).voice")
    ok('a project file carries it with its leader', pf == kept)
    bad = js("() => sanitizeLeaders([{ id: 'a', name: 'A', voice: { from: '<b>', pitch: 40, base: 9, tone: 7, range: 2.6, speed: 'x', every: 9, len: 1, wobble: -1, robot: 1, gain: 99 } }, { id: 'b', name: 'B', voice: 'loud' }, { id: 'c', name: 'C' }])")
    ok(f"a voice read with care: every number in its slider's range, a bad one dropped ({bad[0]['voice']})", bad[0]['voice'] == {'from': None, 'pitch': 12, 'base': 40, 'tone': 1, 'range': 3, 'speed': 1, 'every': 4, 'len': 0.1, 'wobble': 0, 'robot': True, 'radio': False, 'gain': 5} and 'voice' not in bad[1] and 'voice' not in bad[2])
    pg.mouse.click(150, 560); pg.wait_for_timeout(300)
    ok('after a reload the section starts closed again (F3)', js(f"() => {{ Leaders.open(); Leaders.edit('{lid}'); return document.querySelector('#ldVoiceToggle').getAttribute('aria-expanded'); }}") == 'false')

    # ---------- Quill: his own voice, whatever his name (0.2.15), or the one saved for him ----------
    js("() => { if (Leaders.editorOpen()) Leaders.closeEditor(); if (Leaders.isOpen()) Leaders.close(); }"); pg.wait_for_timeout(200)
    js("() => News._test.typeMs(26)")
    clear()
    round_news(pg, gp, js(f"() => getProject('{gp}').todos.find(t => !t.done).id"), 'Beds, Round 1'); pg.wait_for_timeout(400)
    ok(f"Quill says a round in his own voice ({said()})", said() == ['voice:ld:quill'] and js("() => Sound.voices.of('ld:quill').base") == 523)
    js("() => News.hide({ read: true })"); clear()
    js("() => { getLeader('quill').name = 'The Wizard'; }")
    other = js("() => { const l = blankLeader({ name: 'Quill', role: 'Someone else', color: '#8E5A9E' }); DB.leaders.push(l); return l.id; }")
    ok("his voice goes with him, renamed, and not with another leader named Quill (0.2.15)", js("() => Sound.voices.of('ld:quill').base") == 523 and js(f"() => Sound.voices.of('ld:{other}').base") != 523)
    js(f"() => {{ getLeader('quill').name = 'Quill'; DB.leaders = DB.leaders.filter(l => l.id !== '{other}'); }}")
    js(f"() => {{ getLeader('{qid}').voice = sanitizeVoice({{ ...Sound.voices.presets[0].v, from: 'm-deep', pitch: 0 }}); }}")
    round_news(pg, gp, js(f"() => getProject('{gp}').todos.find(t => !t.done).id"), 'Beds, Round 2'); pg.wait_for_timeout(400)
    ok(f"with a voice saved, that leader says his rounds in it ({said()})", said() == ['voice:ld:' + qid])
    js("() => News.hide({ read: true })"); clear()

    # ---------- sound off, Still, and a new leader ----------
    js("() => Sound.setMode('off')")
    pg.click('#btnOpenLeaders') if not js("() => Leaders.isOpen()") else None
    pg.click(f'#ldList .ld-tile[data-id="{lid}"]'); pg.wait_for_timeout(300)
    pg.click('#ldHear'); pg.wait_for_timeout(250)
    ok("with no sound, Hear it says why it is quiet, and plays nothing", js("() => [document.querySelector('.ld-voice-quiet').hidden, document.querySelector('.ld-voice-quiet').textContent]") == [False, "Sound is off, so the city says nothing. Turn it on with the speaker on the map's bar."] and said() == [])
    js("() => { Sound.setMode('all'); Motion.set('still'); }"); pg.wait_for_timeout(150); clear()
    pg.click('#ldHear'); pg.wait_for_timeout(250)
    ok(f"on Still the line shows whole under the header, and Hear it still says it ({said()})", said() == ['voice:preview'] and js("() => [document.querySelector('#ldVoiceLine').classList.contains('typing'), document.querySelector('#ldVoiceLine').hidden, document.querySelector('.ld-voice-quiet').hidden]") == [False, False, True])
    pg.wait_for_timeout(2600)
    ok('... and folds away once said', js("() => document.querySelector('#ldVoiceLine').hidden") is True)
    js("() => Motion.set(null)")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.click('#btnNewLeader'); pg.wait_for_timeout(300)
    nw = js("() => { const id = Leaders.editing().id, s = Sound.voices.start({ id }), p = Sound.voices.presets.find(x => x.id === s.from); return [document.querySelector('#ldVoiceName').textContent, p.name + ', ' + p.group]; }")
    ok(f"a new leader starts on a pick from its id (O1) ({nw[0]})", nw[0] == nw[1])
    pg.fill('#ldName', 'Canto')
    pg.click('#ldAdd'); pg.wait_for_timeout(700)
    cv = js("() => { const l = DB.leaders.find(x => x.name === 'Canto'); return l && l.voice && [l.voice.from, l.voice.pitch, l.voice.gain === 1, Sound.voices.start({ id: l.id }).from]; }")
    ok(f"added untouched, it keeps that pick, measured ({cv})", cv and cv[0] == cv[3] and cv[1] == 0)
    pg.click('#btnNewLeader'); pg.wait_for_timeout(300)
    pg.fill('#ldName', 'Bria')
    if not js("() => document.querySelector('#ldVoiceToggle').getAttribute('aria-expanded') === 'true'"): pg.click('#ldVoiceToggle')
    other = js("() => Sound.voices.start({ id: Leaders.editing().id }).from === 'f-bright' ? 'f-low' : 'f-bright'")   # not the pick it starts on
    pg.click('#ldVoicePick'); pg.click(f'#ldVoiceList [data-voice="{other}"]'); pg.wait_for_timeout(200)
    pg.click('#ldAdd'); pg.wait_for_timeout(250)
    ok("Add with a voice not saved asks first", js("() => [!document.querySelector('#ldVoiceAsk').hidden, document.querySelector('#ldVoiceAskText').textContent, !DB.leaders.find(x => x.name === 'Bria')]") == [True, "Bria's voice changed. Save it before adding?", True])
    pg.click('#ldVoiceAskSave'); pg.wait_for_timeout(800)
    ok("Save it keeps it, and the leader is added", js("() => { const l = DB.leaders.find(x => x.name === 'Bria'); return l && l.voice && l.voice.from; }") == other)
    ctx.close()

    # ---------- a phone: one column, nothing off the screen ----------
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(FILE); pg.wait_for_timeout(1800)
    lid = pg.evaluate(f"""() => {{ const l = blankLeader({{ name: 'Talal', role: 'Head of Gardens', color: '#B9A3E3' }}); l.voice = sanitizeVoice({{ ...Sound.voices.presets.find(p => p.id === 'f-soft').v, from: 'f-soft', pitch: 1, base: 277.58 }}); DB.leaders.push(l);
      for (const [n, c] of [['Lulu', '#F08BB4'], ['General Cassius Bell', '#5A6FA8'], ['Rocco', '#6FAE5C'], ['Quill', '#8E5A9E']]) DB.leaders.push(blankLeader({{ name: n, role: 'R', color: c }})); persistNow(); Leaders.open(); Leaders.edit(l.id); return l.id; }}""")
    pg.wait_for_timeout(400)
    pg.evaluate("() => document.querySelector('#ldVoiceToggle').click()"); pg.wait_for_timeout(200)
    fit = pg.evaluate("""() => { const v = document.querySelector('#ldView'), gs = [...document.querySelectorAll('.ld-vgroup')].map(g => g.getBoundingClientRect());
      const out = [...document.querySelectorAll('.ld-voice *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > innerWidth + 1; }).length;
      const dd = document.querySelector('#ldVoicePick').getBoundingClientRect(), fr = document.querySelector('#ldVoiceFrom').getBoundingClientRect();
      return { over: v.scrollWidth - v.clientWidth, out, stacked: gs[1].top > gs[0].bottom - 1, under: fr.top >= dd.bottom - 1 && Math.abs(fr.width - dd.width) < 6 }; }""")
    ok(f"on a phone: one column, Start from under the dropdown across the width, nothing off the screen ({fit})", fit['over'] <= 1 and fit['out'] == 0 and fit['stacked'] and fit['under'])
    pg.evaluate("() => document.querySelector('.ld-voice').scrollIntoView()"); pg.wait_for_timeout(200)
    pg.screenshot(path=str(SH / '503-voice-phone.png'))
    pg.evaluate("() => document.querySelector('#ldVoiceFrom').click()"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(SH / '504-voice-phone-leaders.png'))
    ctx.close()
    b.close()

bad = [e for e in errors if 'favicon' not in e]
ok('no console errors' + (': ' + ' | '.join(bad[:3]) if bad else ''), not bad)
