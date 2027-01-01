"""Pass 183: a picture in a task's description (his task "Paste a picture into a task's description"). Pasted or dropped, it
is saved in the Claude folder on this PC and the text holds only its name, so nothing of it goes to the shared copy, the data
file or a backup. It stands where the caret was, opens large, stays through a reload, and Claude gets its full path in every
copy; a chat, a phone and a PC without it get a line in its place. A note's text takes one the same way. The Claude folder is
held in memory here."""
import json
from playwright.sync_api import sync_playwright
from testkit import SOME, FILE, ROOT, SH, TEST_CITY, open_settings, close_settings, until, ready

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got)[:900] + ')'))
FAKE = (ROOT / 'tests' / 'test24_claude_work.py').read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
FAKE = FAKE.replace("let buf = '';", "let buf = ''; if (window.__cfull) fail('QuotaExceededError');").replace("buf += d;", "if (d instanceof Blob) buf = d; else buf += d;")      # a picture is kept as it is
GIVE = """/* a screenshot, drawn: w by h, its words over a colored ground */
window.shotOf = (w, h, words, color = '#3E6B4F', type = 'image/png', name = 'image.png') => new Promise(done => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = w; c.height = h;
  g.fillStyle = color; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,.14)'; for (let x = 0; x < w; x += 40) for (let y = 0; y < h; y += 40) if ((x + y) / 40 % 2) g.fillRect(x, y, 40, 40);
  g.fillStyle = '#FFF3DC'; g.font = Math.max(14, w / 12) + 'px sans-serif'; g.fillText(words, w / 12, h / 2); c.toBlob(b => done(new File([b], name, { type: b.type })), type); });
window.give = (kind, el, files, text = '', at = {}) => { const dt = new DataTransfer(); for (const f of files) dt.items.add(f); if (text) dt.setData('text/plain', text);
  const e = kind === 'paste' ? new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true }) : new DragEvent(kind, { dataTransfer: dt, bubbles: true, cancelable: true, ...at }); el.dispatchEvent(e); return e.defaultPrevented; };"""
BEDS, ICONS = 'Draw the beds on a grid', 'Add plant icons'
ROOT_DIR = 'C:\\me\\Claude'
M = 60_000

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
    ctx.add_init_script(TEST_CITY); ctx.add_init_script(FAKE); ctx.add_init_script(GIVE)
    def listen(pg):
        pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg = ctx.new_page(); listen(pg)
    pg.goto(FILE); ready(pg)
    js = pg.evaluate
    gp = js("() => DB.projects.find(p => p.name === 'Garden planner').id")
    T = lambda text: f"getProject('{gp}').todos.find(t => t.text === {json.dumps(text)})"
    desc = lambda text=BEDS: js(f"() => {T(text)}.description")
    def write(text, name=BEDS): js(f"s => {{ {T(name)}.description = s; }}", text)
    def show(name=BEDS): js(f"() => FullView.openTask('{gp}', {T(name)}.id)"); until(pg, "() => !!document.querySelector('#pvTaskDescView')")
    files = lambda: js("() => [...window.__sub.keys()].filter(k => k.startsWith('pictures/')).sort()")
    shown = lambda sel='#pvTaskDescView': js("s => [...document.querySelectorAll(s + ' .md-pic')].map(x => [x.dataset.pic, !!x.querySelector('img') && x.querySelector('img').naturalWidth])", sel)
    toasts = lambda: js("() => [...document.querySelectorAll('.toast')].map(t => t.textContent)")
    def paste(*shots, text='', on='document.activeElement', wait=True):
        n = len(files())
        js("async ([shots, text]) => { const fs = []; for (const a of shots) fs.push(await shotOf(...a)); give('paste', " + on + ", fs, text); }", [[list(s) for s in shots], text])
        if wait: until(pg, f"() => [...window.__sub.keys()].filter(k => k.startsWith('pictures/')).length === {n + len(shots)}"); pg.wait_for_timeout(120)

    # ---------- with no Claude folder ----------
    write('The path is too narrow.'); show()
    pg.click('#pvTaskDescView'); pg.keyboard.press('Control+End')
    paste((640, 360, 'The path'), wait=False); pg.wait_for_timeout(200)
    ok('with no Claude folder nothing goes in, and the city says so', desc() == 'The path is too narrow.' and len(toasts()) == 1, (desc(), toasts()))
    js("() => FullView.close()")
    open_settings(pg, 'links'); pg.click('#btnClaudeConnect'); until(pg, "() => !!ClaudeWork.folder()"); close_settings(pg)
    js("() => { window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', version: 1, at: Date.now(), running: true, t3: '0.1.18', env: 'env-1234', threads: [], models: [], defaults: {}, cafe: 1, cafeState: { folder: 'C:\\\\me\\\\Claude\\\\cafe', state: 'idle' } }), t: Date.now() }); return T3.readWatch(); }")
    ok('the city knows the full path of its folder from the watcher', js("() => Cafe.root()") == ROOT_DIR, js("() => Cafe.root()"))

    # ---------- pasted where it is written ----------
    show(); pg.click('#pvTaskDescView'); pg.keyboard.press('Control+End')
    paste((900, 500, 'The path is 12 px'))
    f = files(); one = f[0] if f else ''
    ok('pasted, it is a file in the Claude folder, its bytes as they came', len(f) == 1 and js("k => window.__sub.get(k).text instanceof Blob && window.__sub.get(k).text.type", one) == 'image/png', f)
    ok('the text holds its name alone, on a line of its own under the one it was pasted at', desc() == f'The path is too narrow.\n![picture]({one})', desc())
    ok('it is drawn there, and the caret goes on under it', shown() == [[one, 900]], shown())
    pg.keyboard.type('It should be 24.')
    ok('so what is typed next is the line below it', desc() == f'The path is too narrow.\n![picture]({one})\nIt should be 24.', desc())
    pg.screenshot(path=str(SH / '1830-written.png'), clip={'x': 1040, 'y': 0, 'width': 400, 'height': 1000})
    pg.keyboard.press('ArrowUp'); pg.keyboard.press('Control+z'); pg.keyboard.press('Control+z')
    ok('Ctrl+Z takes it back out', '![' not in desc(), desc())
    pg.keyboard.press('Control+y'); pg.keyboard.press('Control+y')
    ok('and Ctrl+Y puts it in again, its file still there', desc() == f'The path is too narrow.\n![picture]({one})\nIt should be 24.' and files() == [one], desc())

    # where the caret can be
    SPOTS = [('', 0, 'PIC', '', 'in an empty text'), ('One two', 4, 'One\nPIC\nx two', 'x', 'in the middle of a line'), ('One\ntwo', 3, 'One\nPIC\nxtwo', 'x', 'at the start of a line'),
             ('One\n\ntwo', 3, 'One\n\nPIC\nxtwo', 'x', 'at the start of a line under a blank one'), ('- One\n- two', 4, '- One\n  PIC\n- two', '', 'at the end of a list\'s line'),
             ('- [ ] One', 0, '- [ ] One\n  PIC', '', 'at the end of a box\'s line'), ('## Steps', 0, '## Steps\nPIC\nx', 'x', 'at the end of a title')]
    for text, left, want, then, where in SPOTS:                 # left: how many letters the caret stands before the end
        write(text); show(); pg.click('#pvTaskDescView'); pg.keyboard.press('Control+End')
        for _ in range(left): pg.keyboard.press('ArrowLeft')
        was = set(files()); paste((300, 200, where))
        if then: pg.keyboard.type(then)
        new = [x for x in files() if x not in was][0]; got = desc().replace(f'![picture]({new})', 'PIC')
        same = js("s => Markdown.write(Markdown.read(s)) === s", desc())
        ok(f'pasted {where}, it takes a line of its own, and the text comes back as it was written', got == want and same, (got, want, same))
    write('| Bed | Look |\n| --- | --- |\n| One | here |'); show(); pg.click('#pvTaskDescView td:nth-child(2)'); pg.keyboard.press('End')
    was = set(files()); paste((200, 120, 'A bed')); new = [x for x in files() if x not in was][0]
    ok('in a table it stands in its cell', desc().split('\n')[2] == f'| One | here![picture]({new}) |', desc())
    write('Keep this'); show(); pg.click('#pvTaskDescView'); pg.keyboard.press('Control+End'); n = len(files())
    paste((300, 200, 'no'), text=' and these words', wait=False); pg.wait_for_timeout(200)
    ok('words win when a paste has both', desc() == 'Keep this and these words' and len(files()) == n, desc())

    # ---------- while it is read, and from the title ----------
    write('The path is too narrow.'); show()
    js("() => document.activeElement.blur()"); was = set(files()); paste((500, 900, 'A phone'), on='document.body')
    new = [x for x in files() if x not in was][0]
    ok('pasted while the description is read, it goes at its end, and nothing starts writing', desc() == f'The path is too narrow.\n![picture]({new})' and not js("() => !!document.querySelector('#pvTaskDesc')"), desc())
    ok('it is drawn and in view', shown() == [[new, 500]] and js("() => { const v = document.querySelector('#pvTaskDescView'), r = v.querySelector('.md-pic').getBoundingClientRect(), b = v.getBoundingClientRect(); return r.bottom > b.top && r.top < b.bottom; }"), shown())
    size = js("() => { const r = document.querySelector('#pvTaskDescView .md-pic img').getBoundingClientRect(), b = document.querySelector('#pvTaskDescView').getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), Math.abs(r.width / r.height - 500 / 900) < .02, r.right <= b.right]; }")
    ok('it keeps its shape, and the box its words', size[1] <= 230 and size[2] and size[3], size)
    pg.screenshot(path=str(SH / '1831-read.png'), clip={'x': 1040, 'y': 0, 'width': 400, 'height': 1000})
    write(desc() + '\nIt should be 24.'); js("() => FullView.render()"); pg.wait_for_timeout(150)
    WHERE = "() => { const v = document.querySelector('#pvTaskDescView'), y = e => Math.round(e.getBoundingClientRect().top - v.getBoundingClientRect().top + v.scrollTop); return [...v.querySelectorAll('p')].map(y).concat(y(v.querySelector('.md-pic'))); }"
    read = js(WHERE); pg.click('#pvTaskDescView p', position={'x': 5, 'y': 5}); pg.wait_for_timeout(150); wrote = js(WHERE)
    ok('a click to write moves nothing, the picture and the line under it included', read == wrote and len(read) == 4, (read, wrote))
    js("() => document.activeElement.blur()"); pg.wait_for_timeout(150)
    pg.click('#pvTaskDescView .cf-shot'); until(pg, "() => ChatFiles.isOpen()"); pg.wait_for_timeout(150)
    ok('a click opens it large, and does not start writing', js("() => document.querySelector('.cf-view img').naturalWidth") == 500 and not js("() => !!document.querySelector('#pvTaskDesc')"))
    pg.screenshot(path=str(SH / '1832-large.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok('Esc closes it alone', not js("() => ChatFiles.isOpen()") and js("() => !!document.querySelector('#pvTaskDescView')"))

    # ---------- dropped ----------
    write('One.\nTwo.\nThree.'); show(); was = set(files())
    d = js("""async () => { const f = await shotOf(420, 260, 'The beds', '#6B4F3E', 'image/jpeg', 'beds (new) [1].jpg'), v = document.querySelector('#pvTaskDescView'), r = [...v.querySelectorAll('p')][1].getBoundingClientRect(), at = { clientX: r.left + 200, clientY: r.top + 8 };
      const took = give('dragover', v, [f], '', at), lit = v.classList.contains('over'), line = !!document.querySelector('.pv-round-drop'); give('drop', v.querySelector('p') || v, [f], '', at); return [took, lit, line, v.classList.contains('over')]; }""")
    until(pg, f"() => [...window.__sub.keys()].filter(k => k.startsWith('pictures/')).length === {len(was) + 1}"); pg.wait_for_timeout(120)
    new = [x for x in files() if x not in was][0]
    ok('a picture held over the box lights it, and not the line for a round\'s file', d == [True, True, False, False], d)
    ok('let go, it stands under the line it was let go on, by its own name', desc() == f'One.\nTwo.\n![beds new 1]({new})\nThree.' and new.endswith('.jpg'), desc())
    was = set(files())
    js("async () => { const f = await shotOf(300, 200, 'Aside'), t = document.querySelector('#pvSide .pv-task-head'); give('dragover', t, [f]); window.__lit = [document.querySelector('#pvTaskDescView').classList.contains('over'), !!document.querySelector('.pv-round-drop')]; document.activeElement.blur(); await new Promise(r => setTimeout(r, 60)); give('drop', t, [f]); }")
    until(pg, f"() => [...window.__sub.keys()].filter(k => k.startsWith('pictures/')).length === {len(was) + 1}"); pg.wait_for_timeout(120)
    new = [x for x in files() if x not in was][0]
    ok('let go elsewhere on the task, it goes at the end of the description', js("() => window.__lit") == [True, False] and desc().endswith(f'Three.\n![picture]({new})'), desc())
    was = desc(); n = len(files())
    js("() => { const t = document.querySelector('#pvTaskDescView'); give('paste', document.body, [new File(['a,b'], 'beds.csv', { type: 'text/csv' })]); }"); pg.wait_for_timeout(200)
    ok('a file that is no picture stays out, and the city says so', desc() == was and len(files()) == n and any('beds.csv' in x for x in toasts()), toasts())
    js("() => { window.__cfull = true; }"); paste((300, 200, 'No room'), on='document.body', wait=False); pg.wait_for_timeout(250); js("() => { window.__cfull = false; }")
    ok('one that could not be saved leaves no name behind', desc() == was and len(files()) == n, desc())
    write('x' * 7990); show(); paste((300, 200, 'Full'), on='document.body', wait=False); pg.wait_for_timeout(250)
    ok('a text with no room left is not cut for it', desc() == 'x' * 7990)

    # ---------- nothing of it leaves this PC ----------
    write(f'The path is too narrow.\n![picture]({one})\nIt should be 24.'); js("() => { changed(DB.projects.find(p => p.name === 'Garden planner')); persistNow(); }"); until(pg, "() => Store._test.text().then(t => t.includes('pictures/p-'))")
    kept = js("() => Store._test.text()")
    ok('the city keeps its name and nothing of its bytes', one in kept and 'data:image/png' not in kept.split(one)[1][:200] and len(f'![picture]({one})') < 60, len(kept))
    form = js("() => Sync._test && Sync._test.form ? null : JSON.stringify(DB.projects.find(p => p.name === 'Garden planner').todos)")
    ok('nor does a task, which is what the shared copy is written from', form is None or (one in form and 'base64' not in form))

    # ---------- what Claude gets ----------
    full = ROOT_DIR + '\\' + one.replace('/', '\\')
    copy = lambda kind='': js(f"k => taskForClaude(getProject('{gp}'), {T(BEDS)}, Date.now(), {{ kind: k }})", kind)
    c = copy()
    ok('its copy names it by its full path, where it stands, and asks Claude to open it', f'The path is too narrow.\n![picture](<{full}>)\nIt should be 24.' in c and c.count(full) == 1 and js("([a, b]) => Pictures.line(a).length > 0 && b.includes(Pictures.line(a)[1])", [desc(), c]), c)
    ok('a chat gets a line in its place, and no path', full not in copy('chat') and one not in copy('chat') and 'It should be 24.' in copy('chat'), copy('chat'))
    js(f"() => {{ {T(ICONS)}.description = 'No picture here.'; }}")
    ok('a task with none says nothing of pictures', js(f"() => Pictures.line({T(ICONS)}.description).length") == 0)
    ok('Cowork gets the file beside the words', js(f"() => OpenInClaude.forTask(getProject('{gp}'), {T(BEDS)}).files()") == [full])
    s = js(f"() => ClaudeWork.citySummary().projects.find(p => p.name === 'Garden planner').milestones.flatMap(m => m.open).find(t => t.id === {T(BEDS)}.id).description")
    ok('the city\'s summary, which an attack reads too, has its full path', full in s, s)
    m = js(f"() => {{ const p = getProject('{gp}'); return milestoneForClaude(p, p.milestones.find(m => m.id === {T(BEDS)}.milestoneId)); }}")
    ok('so does its milestone\'s copy', full in m)
    ok('a description Claude sends back is kept with its name alone again', js("s => Pictures.fromClaude(s)", s) == desc() and js("() => Pictures.fromClaude('![x](C:\\\\other\\\\shot.png) [a](b)')") == '![x](C:\\other\\shot.png) [a](b)')
    js("() => { const d = JSON.parse(window.__sub.get('t3/watch.json').text); delete d.cafe; d.at = Date.now(); window.__sub.set('t3/watch.json', { text: JSON.stringify(d), t: Date.now() + 5 }); return T3.readWatch(); }")
    ok('with no watcher to say the path, the copy names it in the Claude folder', js("() => Cafe.root()") == '' and f'![picture]({one})' in copy() and '.claude/nullovation-city.json' in copy(), copy())

    # ---------- the full view, and a note ----------
    show(); pg.click('#pvDescFull'); until(pg, "() => !!document.querySelector('#pvFullDescView .md-pic img')"); pg.wait_for_timeout(250)
    was = set(files()); paste((1600, 900, 'The whole garden', '#4F3E6B'), on='document.body'); new = [x for x in files() if x not in was][0]
    ok('the full view takes one too, and draws it larger', desc().endswith(f'![picture]({new})') and js("() => { const r = [...document.querySelectorAll('#pvFullDescView .md-pic img')].pop().getBoundingClientRect(); return r.width > 600; }"), desc())
    pg.screenshot(path=str(SH / '1833-full.png'))
    js("() => document.querySelector('#pvFullDescView .cf-shot').click()"); until(pg, "() => ChatFiles.isOpen()"); pg.wait_for_timeout(100)
    ok('large, the arrows go through the text\'s pictures', js("() => document.querySelectorAll('.cf-v-go').length") == 2)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100); pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
    js(f"() => {{ const p = getProject('{gp}'); p.notes.unshift({{ id: 'n-pic', title: 'The look', text: 'As in the photo:', at: Date.now() }}); FullView.close(); FullView.open('{gp}'); }}"); pg.wait_for_timeout(300)
    pg.click('.pv-note-card[data-id="n-pic"]'); until(pg, "() => !!document.querySelector('#pvNoteBodyView')")
    js("() => document.activeElement.blur()"); was = set(files()); paste((400, 300, 'A photo'), on='document.body'); new = [x for x in files() if x not in was][0]
    note = js(f"() => getProject('{gp}').notes.find(n => n.id === 'n-pic').text")
    ok('a note\'s text takes one the same way', note == f'As in the photo:\n![picture]({new})' and shown('#pvNoteBodyView') == [[new, 400]], note)
    js("() => FullView.close()")

    show(); js("() => { document.activeElement.blur(); const x = document.createElement('div'); x.className = 'ch-pop'; document.body.append(x); }"); was, n = desc(), len(files())
    paste((300, 200, 'For Talal'), on='document.body', wait=False); pg.wait_for_timeout(200); js("() => document.querySelector('.ch-pop').remove()")
    ok('with the large conversation over it, a paste is not the description\'s', desc() == was and len(files()) == n, desc())
    js("() => FullView.close()")

    # ---------- opened again, on another PC, on the phone ----------
    js("() => persistNow()"); pg.wait_for_timeout(300)
    store = js("async () => { const out = {}; for (const [k, v] of window.__sub) if (k.startsWith('pictures/')) out[k] = await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(v.text); }); return out; }")
    pg.reload(); ready(pg); show(); pg.wait_for_timeout(300)
    ok('where its file is not, a line stands in its place, and the text keeps its name', js("() => [...document.querySelectorAll('#pvTaskDescView .md-pic-off')].map(x => !!x.textContent)")[:1] == [True] and one in desc(), shown())
    pg.screenshot(path=str(SH / '1834-away.png'), clip={'x': 1040, 'y': 0, 'width': 400, 'height': 1000})
    pg.click('#pvTaskDescView p'); pg.wait_for_timeout(150); pg.keyboard.press('Control+End'); pg.keyboard.type(' More.')
    ok('and written there it stays', one in desc() and desc().endswith('More.'), desc())
    js("async store => { for (const [k, v] of Object.entries(store)) window.__sub.set(k, { text: await (await fetch(v)).blob(), t: Date.now() }); window.__cdir.queryPermission = async () => 'granted'; }", store)
    js("() => document.activeElement.blur()"); pg.wait_for_timeout(100)
    js("() => FullView.close()"); open_settings(pg, 'links')
    js("() => { const b = document.querySelector('#btnClaudeConnect'); if (b) b.click(); }"); until(pg, "() => !!ClaudeWork.folder()"); close_settings(pg); show(); pg.wait_for_timeout(300)
    ok('with the folder there, it is drawn again', shown()[0] == [one, 900], shown())

    ph = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    ph.add_init_script(TEST_CITY); ph.add_init_script("delete window.showDirectoryPicker;"); ph.add_init_script(GIVE)
    pp = ph.new_page(); listen(pp); pp.goto(FILE); ready(pp)
    pp.evaluate(f"s => {{ const p = DB.projects.find(p => p.name === 'Garden planner'), t = p.todos.find(t => t.text === {json.dumps(BEDS)}); t.description = s; FullView.openTask(p.id, t.id); }}", f'The path is too narrow.\n![picture]({one})\nIt should be 24.')
    pp.wait_for_timeout(600)
    r = pp.evaluate("() => { const x = document.querySelector('#pvTaskDescView .md-pic-off'); return [!!x && x.textContent.length > 0, document.documentElement.scrollWidth <= innerWidth]; }")
    ok('on the phone a line says where it is kept', r == [True, True], r)
    pp.screenshot(path=str(SH / '1835-phone.png'))
    c = pp.evaluate(f"() => {{ const p = DB.projects.find(p => p.name === 'Garden planner'); return taskForClaude(p, p.todos.find(t => t.text === {json.dumps(BEDS)})); }}")
    ok('and a copy made there names no file', one not in c and 'It should be 24.' in c, c)

    b.close()
print('no console errors' if not errors else 'CONSOLE ERRORS ' + ' | '.join(errors[:8]))
