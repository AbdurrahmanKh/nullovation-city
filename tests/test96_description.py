"""The description area (0.3.34, Description Area, Rounds 1 to 4): a task's description read as Markdown in a lighter card,
360 px high and scrolling, written in place in ProseMirror with the marks hiding as they are typed, a box ticked where it
is read, and Full view, a big popup with Claude at the top right of its header. The text is kept as Markdown, and a text
read and written again with nothing changed comes back as it was. A note's text is read and written the same way, and its
card, its tile and its head read it with the marks taken off."""
import json
from playwright.sync_api import sync_playwright
from testkit import FILE, SHOTS, TEST_CITY, until, ready

errors = []
def ok(label, cond, extra=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or extra is None else f' [{extra}]'))

# texts that must come back exactly as they were, read and written again
SAME = [
    'The Description area is one of the ugliest places in the task view. I want a major update for this area to include multiple features:\n'
    '1. The description view is not an edit by default and it has a maximum length with a scroll. but you have to click on the text to edit it.\n'
    '2. It shall support MD: so when I write ## it becomes a title.\n'
    '3. there is a big view of description, a full view where I can edit the description and then there is Claude button in the end.\n\n'
    'I need to pick these using a mock.',
    'We already have a round about the attack system, but after I thought about it want something new: \n'
    'The attack is against one building (although that should be possible)\n\n## Here is the way:\n\n1. you start a new attack.\n2. you pick a building.\n'
    '5. there is a clear [Need Wizard] button beside each task you picked',
    '## Here is the way:\n1. you start a new attack.\n2. you pick a building.',
    'Add Spread as a fourth verb: Spread Food puts one cut piece per bowl from the left.\nWhy: Spread passed the test (Round 3).\n'
    'Where: the repo (D:\\Storage\\Work\\_Projects\\Nullovation-City\\nullovation-city); every detail is in docs/nullovation-city-knowledge.md, section 6.\n'
    'Notes:\n- Spread uses the Verb color. If verbs have icons, add a simple placeholder icon.\n- Spread Food: pick a food with cut pieces. Bare: 1 cut piece.',
    'I just need to make sure that:\n  1. you don\'t credit claude.\n  2. You write the commit message.',
    '# Title one\nPlain text, with **bold**, *italics*, ~~struck out~~, `code` and [a link](https://example.com).\n\n'
    '## Title two\n### Title three\n#### Title four\n##### Title five\n###### Title six\n\n---\n\n'
    '- A list\n  - inside it\n  - and again\n- with two points\n\n1. A numbered list\n2. with two steps\n\n- [x] A ticked box\n- [ ] A box to tick\n\n'
    '> A quote, with > at the start of its line.\n> And a second line.\n\n| Shift | What it is |\n| --- | --- |\n| Create | At the keyboard |\n| Think | Pen and paper will do |\n\n'
    '```js\nconst a = 1;\n  indented();\n```\n\n![Gus](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==)\n\n* A star list\n* of two\n\n1) A paren list\n2) of two\n\n- loose\n\n- items',
    '#1 priority: 5 * 3 = 15, snake_case_name and see https://example.com/a_(b). Then [Need Wizard] alone.\n   Three spaces in front, and trailing  \n'
    'عربي في سطر\n***\nAfter a rule.',
    '',
]

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)})"
    desc = lambda text='Draw the beds on a grid': ev(f"() => {T(text)}.description")
    active = lambda: ev("() => document.activeElement && document.activeElement.id")

    # ---------- the text: read, written again, the same ----------
    for k, s in enumerate(SAME):
        back = ev("(s) => Markdown.write(Markdown.read(s))", s)
        ok(f'text {k + 1} comes back exactly as it was, read and written again', back == s, back)
    ok('blank lines run together come back as one, the only change a text sees',
       ev("(s) => Markdown.write(Markdown.read(s))", 'One\n\n\n\nTwo\r\nThree\n\n') == 'One\n\nTwo\nThree')
    kinds = ev("(s) => { const d = Markdown.read(s), out = []; d.forEach(n => out.push(n.type.name + (n.attrs.level ? n.attrs.level : '') + (n.attrs.space ? '+' : ''))); return out; }", SAME[5])
    ok(f'the sheet reads as its blocks ({kinds})', kinds[:8] == ['heading1', 'paragraph', 'heading2+', 'heading3', 'heading4', 'heading5', 'heading6', 'horizontal_rule+']
       and 'table+' in kinds and 'code_block+' in kinds and 'blockquote+' in kinds and kinds.count('bullet_list+') == 4 and kinds.count('ordered_list+') == 2)
    ok('a line is read with its marks: bold, italics, struck out, code, a link',
       ev("(s) => { const p = Markdown.read(s).child(1), m = []; p.forEach(c => c.marks.forEach(x => m.push(x.type.name))); return [...new Set(m)].sort().join(); }", SAME[5]) == 'code,em,link,strike,strong')
    ok('a bare address is a link; "[Need Wizard]", "#1" and "5 * 3" stay text', ev("(s) => { const p = Markdown.read(s).firstChild, links = []; p.forEach(c => c.marks.forEach(m => m.type.name === 'link' && links.push(c.text))); return links; }", SAME[6]) == ['https://example.com/a_(b)']
       and ev("(s) => Markdown.read(s).firstChild.type.name", SAME[6]) == 'paragraph')
    kept = '[a](<D:/My plans/a (1).html>), [b](https://example.com/a_(b)) and [c](https://example.com "The guide"), "https://example.com/d". <https://example.com/e>'
    r = ev("(s) => [Markdown.write(Markdown.read(s)), [...Markdown.dom(s).querySelectorAll('a')].map(a => a.getAttribute('href'))]", kept)
    ok(f'a link written any of these ways opens, and the text comes back as written ({r[1]})', r == [kept, ['file:///D:/My%20plans/a%20(1).html', 'https://example.com/a_(b)', 'https://example.com', 'https://example.com/d', 'https://example.com/e']])
    ok('no script gets in that way', ev("() => [...Markdown.dom('[x](<javascript:alert(1)>)').querySelectorAll('a')].every(a => !a.hasAttribute('href'))"))
    ticked = ev("(s) => Markdown.tick(s, s.split('\\n').indexOf('- [ ] A box to tick'), true)", SAME[5])
    ok('a box ticked where it is read changes its one line, nothing else', ticked == SAME[5].replace('- [ ] A box to tick', '- [x] A box to tick'))

    # ---------- reading it in the panel ----------
    sheet = SAME[5]
    ev(f"(s) => {{ {T('Draw the beds on a grid')}.description = s; }}", sheet)
    ev(f"() => FullView.openTask('{gp}', {T('Draw the beds on a grid')}.id)"); until(pg, "() => !!document.querySelector('#pvTaskDescView')")
    view = "document.querySelector('#pvTaskDescView')"
    r = ev(f"() => {{ const v = {view}, b = v.getBoundingClientRect(); return [Math.round(b.height), v.scrollHeight > v.clientHeight, v.classList.contains('more'), getComputedStyle(v).overflowY, getComputedStyle(v).backgroundColor]; }}")
    ok(f'the box is a lighter card, 360 px high, scrolling with its foot fading ({r})', r[0] == 360 and r[1] and r[2] and r[3] == 'auto' and r[4] == 'rgb(34, 29, 51)')
    tags = ev(f"() => ['h1', 'h2', 'h6', 'hr', 'ul', 'ol', 'blockquote', 'table', 'pre', 'img', 'strong', 'em', 's', 'code', 'a.md-a', 'li.task input.cb'].map(s => !!{view}.querySelector(s))")
    ok(f'it reads the Markdown: titles, a divider, lists, a quote, a table, code, a picture, bold, a link and boxes ({tags})', all(tags))
    ok('no mark shows as it is read', '##' not in ev(f"() => {view}.textContent") and '**' not in ev(f"() => {view}.textContent"))
    sizes = ev(f"() => ['h1', 'h2', 'h3', 'h4', 'h5', 'h6'].map(s => parseFloat(getComputedStyle({view}.querySelector(s)).fontSize))")
    ok(f'six title sizes, ## at 22 px, each smaller than the one before ({sizes})', sizes[1] == 22 and all(a > b for a, b in zip(sizes, sizes[1:])))
    ok('Full view sits by the word Description, with its icon', ev("() => { const b = document.querySelector('#pvDescFull'); return !!b && b.closest('.pv-desc-head').textContent.startsWith('Description') && !!b.querySelector('svg'); }"))
    pg.screenshot(path=str(SHOTS / '961-desc-read.png'), clip={'x': 1040, 'y': 0, 'width': 400, 'height': 1000})
    a = ev(f"() => {{ const a = {view}.querySelector('a.md-a'); return [a.getAttribute('href'), a.target]; }}")
    ok(f'a link opens in a new tab, as the project\'s links do ({a})', a == ['https://example.com/', '_blank'] or a == ['https://example.com', '_blank'])
    ev(f"() => {view}.querySelector('a.md-a').addEventListener('click', e => e.preventDefault())")
    pg.click('#pvTaskDescView a.md-a'); pg.wait_for_timeout(200)
    ok('a click on a link opens it, and does not start writing', not ev("() => !!document.querySelector('#pvTaskDesc')"))

    # a box ticked as you read
    ev(f"() => {{ const v = {view}; v.scrollTop = v.querySelector('li.task').offsetTop - 40; }}"); pg.wait_for_timeout(150)
    before = desc()
    pg.click('#pvTaskDescView li.task:nth-child(2) input.cb'); pg.wait_for_timeout(200)
    ok('a click on a box ticks it and saves it, that line alone', desc() == before.replace('- [ ] A box to tick', '- [x] A box to tick') and not ev("() => !!document.querySelector('#pvTaskDesc')"))
    pg.click('#pvTaskDescView li.task:nth-child(2) input.cb'); pg.wait_for_timeout(200)
    ok('and unticks it again', desc() == before)

    # script in a description stays text
    ev(f"() => {{ {T('Add plant icons')}.description = '<img src=x onerror=\"window.__bad = 1\"> [x](javascript:window.__bad=2) ![p](javascript:1)'; }}")
    ev(f"() => FullView.openTask('{gp}', {T('Add plant icons')}.id)"); pg.wait_for_timeout(400)
    r = ev(f"() => [!!{view}.querySelector('img[onerror]'), ({view}.querySelector('a.md-a') || {{}}).getAttribute ? {view}.querySelector('a.md-a').getAttribute('href') : 'none', ({view}.querySelector('img') || {{ getAttribute: () => null }}).getAttribute('src'), window.__bad || 0]")
    ok(f'what looks like code stays text: no element, no script link, no script picture ({r})', r[0] is False and r[1] is None and r[2] is None and r[3] == 0)

    # ---------- writing it ----------
    ev(f"() => {{ {T('Draw the beds on a grid')}.description = 'Each bed on the grid.'; }}")
    ev(f"() => FullView.openTask('{gp}', {T('Draw the beds on a grid')}.id)"); pg.wait_for_timeout(400)
    pg.click('#pvTaskDescView'); pg.wait_for_timeout(200)
    ok('a click writes in the box, its edge pink', active() == 'pvTaskDesc' and 'writing' in ev(f"() => {view}.className")
       and ev(f"() => getComputedStyle({view}).borderTopColor") == 'rgb(238, 76, 147)')
    pg.keyboard.press('Control+End'); pg.keyboard.press('Enter'); pg.keyboard.type('##')
    ok('## shows as typed until the space', ev(f"() => {view}.querySelectorAll('h2').length") == 0 and desc().endswith('\n##'), desc())
    pg.keyboard.type(' Steps')
    ok('a space makes the line a title, the ## gone from the box, kept in the text', ev(f"() => [...{view}.querySelectorAll('h2')].map(h => h.textContent)") == ['Steps']
       and '#' not in ev(f"() => {view}.textContent") and desc() == 'Each bed on the grid.\n## Steps', desc())
    pg.keyboard.press('Enter'); pg.keyboard.type('- [ ] Mock it')
    ok('- [ ] and a space make a box', ev(f"() => {view}.querySelectorAll('li.task input.cb').length") == 1 and desc().endswith('## Steps\n- [ ] Mock it'), desc())
    pg.keyboard.press('Enter'); pg.keyboard.type('Build it')
    ok('Enter makes the next box', ev(f"() => {view}.querySelectorAll('li.task').length") == 2 and desc().endswith('- [ ] Mock it\n- [ ] Build it'), desc())
    pg.keyboard.press('Enter'); pg.keyboard.press('Enter'); pg.keyboard.type('---')
    ok('Enter on an empty box ends the list; --- makes a divider', ev(f"() => {view}.querySelectorAll('hr').length") == 1 and desc().endswith('- [ ] Build it\n---'), desc())
    pg.keyboard.type('| Shift | What it is |'); pg.keyboard.press('Enter')
    ok('a row between bars and Enter make a table, with a row to fill', ev(f"() => {view}.querySelectorAll('table tr').length") == 2
       and desc().endswith('---\n| Shift | What it is |\n| --- | --- |\n|  |  |'), desc())
    pg.keyboard.type('Create'); pg.keyboard.press('Tab'); pg.keyboard.type('At the keyboard')
    ok('Tab goes to the next cell', desc().endswith('| Create | At the keyboard |'), desc())
    pg.keyboard.press('Control+End'); pg.keyboard.type('Some **bold** and `code`.')
    ok('**bold** and `code` take their look as typed', ev(f"() => [{view}.querySelector('strong') && {view}.querySelector('strong').textContent, {view}.querySelector('p code') && {view}.querySelector('p code').textContent]") == ['bold', 'code']
       and desc().endswith('Some **bold** and `code`.'), desc())
    pg.keyboard.press('Enter'); pg.keyboard.type('### '); pg.keyboard.press('Backspace')
    ok('Backspace right after a line changes takes it back: ### and its space, as typed', ev(f"() => {view}.querySelectorAll('h3').length") == 0
       and ev(f"() => [...{view}.querySelectorAll('p')].pop().textContent") == '### ' and desc().endswith('\n###'), repr(desc()[-12:]))
    pg.keyboard.press('Control+End'); pg.keyboard.type('x'); pg.keyboard.press('Home')
    pg.keyboard.press('Backspace')
    ok('Backspace at the start of a line joins it to the one before, as in any text', desc().endswith('`code`.### x'), repr(desc()[-16:]))
    pg.keyboard.press('Control+a'); pg.keyboard.press('Delete'); pg.keyboard.type('# One\nA line.\n\n- [x] Done\n- [ ] Not yet')
    saved = desc()
    pg.screenshot(path=str(SHOTS / '962-desc-write.png'), clip={'x': 1040, 'y': 0, 'width': 400, 'height': 1000})
    ev("() => FullView.render()"); pg.wait_for_timeout(200)
    ok('the panel drawing again keeps the editor and its focus', active() == 'pvTaskDesc')
    pg.click('#pvSide .pv-task-ms'); pg.wait_for_timeout(300)
    ok(f'clicked away, it reads again, as written ({saved!r})', not ev("() => !!document.querySelector('#pvTaskDesc')") and saved == '# One\nA line.\n\n- [x] Done\n- [ ] Not yet'
       and ev(f"() => {view}.querySelector('h1').textContent") == 'One')
    looks = lambda: ev(f"() => {{ const h = {view}.querySelector('h1'), b = h.getBoundingClientRect(), c = getComputedStyle(h); return [b.left, b.top, b.height, c.fontSize, c.fontFamily, c.color]; }}")
    read = looks()
    y0 = ev(f"() => {view}.querySelector('li.task:nth-child(2)').getBoundingClientRect().top")
    pg.click('#pvTaskDescView h1'); pg.wait_for_timeout(200)
    y1 = ev(f"() => {view}.querySelector('li.task:nth-child(2)').getBoundingClientRect().top")
    ok('reading and writing look the same: the title keeps its place, its size, its type and its color', looks() == read, (read, looks()))
    ok(f'a click to write moves nothing in the box ({y0} and {y1})', abs(y0 - y1) < 1.5)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc closes the panel and keeps the description', not ev("() => !!document.querySelector('#pvSide')") and desc() == saved)

    # ---------- Full view ----------
    ev(f"() => FullView.openTask('{gp}', {T('Draw the beds on a grid')}.id)"); pg.wait_for_timeout(400)
    pg.click('#pvDescFull'); pg.wait_for_timeout(300)
    fv = ev("() => { const m = document.querySelector('.modal.desc-full'); if (!m) return null; const r = m.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), m.querySelector('.fv-title').textContent, m.querySelector('.df-ms').textContent, !!m.querySelector('.fv-head #pvFullClaude'), !!m.querySelector('#pvFullDescView h1')]; }")
    ok(f'Full view opens a big popup: 80% of the window, its title and milestone, Claude in its header, the description read ({fv})',
       fv and fv[0] == 1152 and fv[1] >= 940 and fv[2] == 'Draw the beds on a grid' and fv[3] == 'First release' and fv[4] and fv[5])
    cx = ev("() => { const c = document.querySelector('#pvFullClaude').getBoundingClientRect(), x = document.querySelector('.desc-full .fv-actions .icon-btn').getBoundingClientRect(), m = document.querySelector('.modal.desc-full').getBoundingClientRect(); return [c.right <= x.left, m.right - x.right < 40, c.top - m.top < 40]; }")
    ok(f'Claude is at the top right, beside the x ({cx})', all(cx))
    col = ev("() => Math.round(document.querySelector('.df-col').getBoundingClientRect().width)")
    ok(f'its text keeps a column of about 90 letters ({col} px)', 700 < col < 900)
    pg.screenshot(path=str(SHOTS / '963-desc-full.png'))
    pg.click('#pvFullDescView p'); pg.wait_for_timeout(200)
    ok('a click in it writes, as in the box', active() == 'pvFullDesc' and not ev("() => !!document.querySelector('#pvTaskDesc')"))
    pg.keyboard.press('End'); pg.keyboard.type(' Written in full.')
    ok('what is written there is kept at once', desc() == saved.replace('A line.', 'A line. Written in full.'), desc())
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc closes it, the panel showing what was written, the focus back on Full view',
       not ev("() => !!document.querySelector('.modal.desc-full')") and 'Written in full.' in ev(f"() => {view}.textContent") and active() == 'pvDescFull' and ev("() => !!document.querySelector('#pvSide')"))
    pg.click('#pvDescFull'); pg.wait_for_timeout(300)
    pg.mouse.click(10, 500); pg.wait_for_timeout(300)
    ok('a click outside closes it too', not ev("() => !!document.querySelector('.modal.desc-full')"))

    # the line over the map's Ctrl+Enter opens a new task with its description being written
    ev("() => FullView.close()"); pg.wait_for_timeout(300)
    pg.mouse.move(700, 450); ev("() => document.activeElement.blur()")
    pg.keyboard.press('t'); pg.wait_for_timeout(200); pg.keyboard.type('/garden Fence the beds')
    if ev("() => QuickAdd._list()"): pg.keyboard.press('Escape')
    pg.keyboard.press('Control+Enter'); pg.wait_for_timeout(500)
    ok('Ctrl+Enter on the line over the map: the description being written', active() == 'pvTaskDesc')
    pg.keyboard.type('## Why\nThe rabbits.')
    ok('and written as typed', desc('Fence the beds') == '## Why\nThe rabbits.', desc('Fence the beds'))

    # ---------- notes: the same Markdown, the same box ----------
    note_md = '## Which soil\nThe **raised** beds need [sand](https://example.com).\n\n1. Test it\n- [ ] Buy a kit'
    ev(f"""(s) => {{ const p = getProject('{gp}');
      p.notes.push({{ id: 'n_md', title: 'Soil', text: s, at: Date.now() }}, {{ id: 'n_bare', title: '', text: '## Seed swap\\n- [ ] Ask **Lina**\\n- Bring jars', at: Date.now() - 1000 }});
      changed(p); }}""", note_md)
    N = lambda nid='n_md': ev(f"() => getProject('{gp}').notes.find(n => n.id === '{nid}').text")
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(500)
    card = lambda nid: ev(f"""() => {{ const c = document.querySelector('.pv-note-card[data-id="{nid}"]');
      return [c.querySelector('.pv-note-ht').textContent, (c.querySelector('.pv-note-b') || {{}}).textContent]; }}""")
    ok(f'a card reads the text with its marks taken off ({ascii(card("n_md"))})', card('n_md') == ['Soil', 'Which soil\nThe raised beds need sand.\n1. Test it\n\u2610 Buy a kit'])
    ok(f'and a note with no title is headed by its first line, without them ({ascii(card("n_bare"))})', card('n_bare') == ['Seed swap', '\u2610 Ask Lina\n\u2022 Bring jars'])
    ok('its copy for Claude keeps every mark, its head without them',
       ev(f"() => noteForClaude(getProject('{gp}'), getProject('{gp}').notes.find(n => n.id === 'n_bare'))").startswith('# Note: Seed swap\n')
       and note_md in ev(f"() => noteForClaude(getProject('{gp}'), getProject('{gp}').notes.find(n => n.id === 'n_md'))"))
    nview = "document.querySelector('#pvNoteBodyView')"
    pg.click('.pv-note-card[data-id="n_md"]'); pg.wait_for_timeout(400)
    r = ev(f"() => {{ const v = {nview}; return v && [Math.round(v.getBoundingClientRect().height), getComputedStyle(v).backgroundColor, ['h2', 'strong', 'a.md-a', 'ol', 'li.task input.cb'].every(s => !!v.querySelector(s)), v.textContent.includes('##')]; }}")
    ok(f'an open note reads as Markdown in the description\'s card, the focus on it, not yet written in ({r})',
       r == [360, 'rgb(34, 29, 51)', True, False] and active() == 'pvNoteBodyView' and not ev("() => !!document.querySelector('#pvNoteBody')"))
    pg.screenshot(path=str(SHOTS / '964-note-read.png'), clip={'x': 1040, 'y': 0, 'width': 400, 'height': 1000})
    pg.click('#pvNoteBodyView input.cb'); pg.wait_for_timeout(200)
    ok('a box in it ticks where it is read, that line alone', N() == note_md.replace('- [ ] Buy a kit', '- [x] Buy a kit'), N())
    pg.click('#pvNoteBodyView h2'); pg.wait_for_timeout(200)
    ok('a click writes in it', active() == 'pvNoteBody' and ev("() => document.querySelector('#pvNoteBody').getAttribute('aria-label')") == 'Note text')
    pg.keyboard.press('Control+End'); pg.keyboard.press('Enter'); pg.keyboard.press('Enter'); pg.keyboard.type('### Then'); pg.wait_for_timeout(200)
    ok(f'a mark and a space take their look, kept as Markdown ({N()[-24:]!r})', N().endswith('\n### Then') and ev(f"() => [...{nview}.querySelectorAll('h3')].map(h => h.textContent)") == ['Then'])
    ev("() => FullView.render()"); pg.wait_for_timeout(200)
    ok('the panel drawing again keeps the editor and its focus', active() == 'pvNoteBody')
    kept = N()
    pg.click('#pvNoteFull'); pg.wait_for_timeout(300)
    fv = ev("() => { const m = document.querySelector('.modal.desc-full'); return m && [m.querySelector('.fv-title').textContent, m.querySelector('.df-ms').textContent, !!m.querySelector('.fv-head #pvFullClaude'), !!m.querySelector('#pvFullNoteView h2')]; }")
    ok(f'Full view opens the note in the big popup, Claude in its header ({fv})', fv == ['Soil', 'Note in Garden planner', True, True])
    pg.click('#pvFullNoteView h2'); pg.wait_for_timeout(200); pg.keyboard.press('End'); pg.keyboard.type(' first'); pg.wait_for_timeout(200)
    ok('written there, kept at once', N() == kept.replace('## Which soil', '## Which soil first'), N())
    pg.screenshot(path=str(SHOTS / '965-note-full.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc closes it, the panel showing what was written, the focus back on Full view',
       not ev("() => !!document.querySelector('.modal.desc-full')") and 'Which soil first' in ev(f"() => {nview}.textContent") and active() == 'pvNoteFull')
    pg.click('#pvNoteBodyView h2'); pg.wait_for_timeout(200); pg.keyboard.press('End'); pg.keyboard.type('!')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('Esc while writing closes the note and keeps what was written', not ev("() => !!document.querySelector('#pvSide')") and '## Which soil first!' in N(), N())
    ev(f"() => FullView.open('{gp}')"); pg.wait_for_timeout(400)
    ok('its card reads what was written, once closed', 'Which soil first!' in card('n_md')[1] and card('n_md')[1].endswith('Then'), ascii(card('n_md')))
    pg.click('#pvAddNoteBtn'); pg.wait_for_timeout(300)
    pg.keyboard.type('Frost'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    ok('a new note: Enter on its title writes its text', active() == 'pvNoteBody')
    pg.keyboard.type('- Cover the beds'); pg.wait_for_timeout(200)
    ok('typed as a list', ev(f"() => getProject('{gp}').notes.find(n => n.title === 'Frost').text") == '- Cover the beds')
    pg.click('#pvSide .pv-top button[aria-label^="Close"]'); pg.wait_for_timeout(300)

    # a note into a task takes its name from its first line, the marks taken off
    pg.click('.pv-note-card[data-id="n_bare"]'); pg.wait_for_timeout(300)
    pg.click('#pvNoteToTask'); pg.wait_for_timeout(400)
    ok(f'Turn into a task names it by that line, and the rest describes it', desc('Seed swap') == '- [ ] Ask **Lina**\n- Bring jars', desc('Seed swap'))
    b.close()

    # the big monitor: no wider than on the laptop
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 2560, 'height': 1440}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(FILE); ready(pg)
    ev = pg.evaluate
    gp = ev("() => DB.projects.find(p => p.name === 'Garden planner').id")
    ev(f"() => FullView.openTask('{gp}', getProject('{gp}').todos[0].id)"); pg.wait_for_timeout(400)
    pg.click('#pvDescFull'); pg.wait_for_timeout(300)
    w = ev("() => Math.round(document.querySelector('.modal.desc-full').getBoundingClientRect().width)")
    ok(f'on a 2560 px screen the full view is at most 1,200 px wide ({w})', w == 1200)
    b.close()
print(errors or 'no console errors')
