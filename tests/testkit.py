"""Shared setup for the test passes.

Every path is built from the source folder, one up from here, so the passes run wherever the source is unpacked:
/home/claude/nc in a claude.ai chat, or any folder on Windows, macOS or Linux for Claude Code. The files the passes
upload are drawn here on first use, into tests/data/, so a fresh copy of the source needs nothing else."""
import atexit, json, os, pathlib, shutil, stat, subprocess, sys, tempfile, time

if os.name == 'nt' and not sys.flags.utf8_mode:      # Windows: run again in UTF-8 mode, so Arabic text reads and prints
    sys.exit(subprocess.call([sys.executable, '-X', 'utf8', *sys.argv]))

TESTS = pathlib.Path(__file__).resolve().parent              # this folder, tests/
ROOT = TESTS.parent                                          # the source folder
FILE = (ROOT / 'index.html').as_uri()                        # the page build.py writes
SHOTS = SH = TESTS / 'shots'                        # screenshots, to look at before presenting work
DATA = TESTS / 'data'                               # generated fixtures and files the passes write
SKILLS = ROOT / '.claude' / 'skills'
VERSION = (ROOT / 'src' / 'VERSION').read_text(encoding='utf-8').strip()
SHOTS.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)

# The city every browser pass starts from, written into the browser before the page first loads, so the passes do
# not depend on what a new city starts with: the starter project as it was at 0.1.16, plus a second, made-up
# project to work on. It is written once per tab and never on a reload, so a reload behaves as it does for a user.
# test04 opens one page without it, to check the real start; test14 needs no projects and goes without it.
SAMPLE = 'Garden planner'
_CITY = {'app': 'nullovation-city', 'version': 2, 'world': {'size': 5}, 'projects': [
    {'name': 'Nullovation City', 'plot': {'u': 2, 'v': 2}, 'generic': 'city-hall',
     'description': 'A personal project tracker drawn as a small isometric pixel city. Every project is one building: click it '
                    'for a quick status bubble, or step inside for everything else.\n\nRound 1 locked the foundations: a local HTML '
                    'file, isometric daytime pastels, separate decorated plots, and placeholder blocks until real art arrives. '
                    'Round 2 made block art the focus.',
     'milestones': [{'id': 'm_seed_art', 'name': 'Block art'}, {'id': 'm_seed_use', 'name': 'Move in'}],
     'todos': [{'text': 'Round 3: decide the block art loop', 'milestoneId': 'm_seed_art'},
               {'text': 'Build the block art skill', 'milestoneId': 'm_seed_art'},
               {'text': 'Make block art for each project', 'milestoneId': 'm_seed_art'},
               {'text': 'Try the project view for a week', 'milestoneId': 'm_seed_use'}]},
    {'name': SAMPLE, 'plot': {'u': 2, 'v': 1}, 'generic': 'research-lab',
     'description': 'A small app that plans a vegetable garden: the beds on a grid, what grows where, and when to water.\n\n'
                    'Its first release draws the beds and saves the plan; the launch adds reminders.',
     'milestones': [{'id': 'm_first', 'name': 'First release'}, {'id': 'm_launch', 'name': 'Launch'}],
     'todos': [{'text': 'Draw the beds on a grid', 'milestoneId': 'm_first'},
               {'text': 'Save a plan as a file', 'milestoneId': 'm_first'},
               {'text': 'Add plant icons', 'milestoneId': 'm_first'},
               {'text': 'Tune the watering reminders', 'milestoneId': 'm_first'},
               {'text': 'Publish the app', 'milestoneId': 'm_launch'}],
     'links': [{'label': 'Design chat', 'url': 'https://example.com/chat/design', 'icon': 'chat'},
               {'label': 'Planning chat', 'url': 'https://example.com/chat/planning', 'icon': 'chat'}]},
]}
# Saturday's parade counts as seen, so no pass finds the front avenue closed; test126 takes the mark away.
_NO_PARADE = "try { if (!localStorage.getItem('nullovation-city:parade')) localStorage.setItem('nullovation-city:parade', '9999-12-31'); } catch (e) {} "
# The setups on the PC count as the newest: a session file or watch.json a pass writes with no setup number reads as from
# one, so no pass finds the line under the logo and Proxima's word on an old setup in its way; test139 turns it off with
# window.__oldSetups.
_NEW_SETUPS = """try { if (!window.__blobText) { const text = window.__blobText = Blob.prototype.text; Blob.prototype.text = async function () {
  const t = await text.call(this); return !window.__oldSetups && /"kind":\\s*"(claude-session|t3-watch)"/.test(t) && !/"setup":/.test(t) ? t.replace('{', '{"setup": 99, ') : t; }; } } catch (e) {} """
TEST_CITY = (_NO_PARADE + _NEW_SETUPS + "try { if (!sessionStorage.getItem('nc-test-city')) { sessionStorage.setItem('nc-test-city', '1'); "
             "if (!localStorage.getItem('nullovation-city:v1')) localStorage.setItem('nullovation-city:v1', "
             + json.dumps(json.dumps(_CITY)) + "); } } catch (e) {}")
# The same city with its council seated once and since let go (0.2.15): no Gus, Proxima or Quill among its leaders and
# no one in any position, as a city where the three were deleted. For the passes about leaders as you make them.
TEST_CITY_NO_COUNCIL = (_NO_PARADE + _NEW_SETUPS + "try { if (!sessionStorage.getItem('nc-test-city')) { sessionStorage.setItem('nc-test-city', '1'); "
                        "if (!localStorage.getItem('nullovation-city:v1')) localStorage.setItem('nullovation-city:v1', "
                        + json.dumps(json.dumps({**_CITY, 'city': {'council': True}})) + "); } } catch (e) {}")

# the city's own colors, so the fixtures look like art the tool expects
_PAL = [(0, 0, 0), (43, 37, 66), (127, 214, 206), (244, 163, 195), (255, 235, 160), (90, 160, 150), (190, 230, 225)]


def _block(w, h, top, bottom, window=4):
    """Palette indices for a small isometric block: a 2:1 plot diamond across the full width with a tower on it.
    Rows above `top` and the last `bottom` rows stay empty (index 0, see-through)."""
    from PIL import Image, ImageDraw
    im = Image.new('P', (w, h), 0)
    im.putpalette([c for rgb in _PAL for c in rgb] + [0] * (768 - 3 * len(_PAL)))
    d = ImageDraw.Draw(im)
    base, q = h - bottom - 1, w // 4                # the plot's front corner sits on row `base`
    d.polygon([(0, base - q), (w // 2, base - 2 * q), (w - 1, base - q), (w // 2, base)], fill=5, outline=1)
    d.rectangle([q, top, w - q, base - q], fill=2, outline=1)
    d.rectangle([q + 6, top + 6, q + 18, top + 18], fill=window, outline=1)
    d.rectangle([w - q - 18, top + 6, w - q - 6, top + 18], fill=3, outline=1)
    return im


def _gif(path):
    """8 frames, 170 px wide, 14 empty rows on top and 9 below: a window that blinks."""
    frames = [_block(170, 200, 14, 9, window=4 if i % 2 else 6) for i in range(8)]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=120, loop=0,
                   transparency=0, disposal=2, optimize=False)


def _png(w, h, top, bottom):
    def draw(path):
        im = _block(w, h, top, bottom)
        im.info['transparency'] = 0                 # index 0 stays see-through in the PNG
        im.convert('RGBA').save(path)
    return draw


def _jpg(path):
    from PIL import Image
    Image.new('RGB', (64, 64), _PAL[2]).save(path, 'JPEG')


def _backup_v1(path):
    """A backup in the first data version: no milestones, no notes, no due dates."""
    projects = [{'id': 'p-v1-' + k, 'name': name, 'description': 'From a version 1 backup.', 'plot': {'u': u, 'v': 0},
                 'todos': [{'id': 't-' + k + '1', 'text': 'An open task', 'done': False},
                           {'id': 't-' + k + '2', 'text': 'A finished task', 'done': True, 'doneAt': 1700000000000}],
                 'links': [], 'art': {'has': False}, 'createdAt': 1700000000000, 'updatedAt': 1700000000000}
                for u, (k, name) in enumerate([('a', 'Old project A'), ('b', 'Old project B'), ('c', 'Old project C')])]
    path.write_text(json.dumps({'app': 'nullovation-city', 'version': 1, 'world': {'size': 5}, 'projects': projects}),
                    encoding='utf-8')


_DRAW = {
    'test.jpg': _jpg,                               # refused: not a PNG or GIF
    'test-wide.png': _png(700, 300, 20, 0),         # refused: 700 px wide
    'test-live.gif': _gif,                          # a live building with padded margins
    'test-still.png': _png(170, 160, 12, 0),        # a still building
    'test-block.png': _png(128, 100, 8, 0),         # block art at the old 128 px standard
    'backup-v1.json': _backup_v1,
}


def portrait_sum(who):
    """A portrait in src/portraits (0.1.48), summed: its opaque pixels and their red, green and blue, to check that the
    page decodes it pixel for pixel (PORTRAIT_SUM gives the same sums from the page)."""
    from PIL import Image
    px = [p for p in Image.open(ROOT / 'src' / 'portraits' / (who + '.png')).convert('RGBA').getdata() if p[3]]
    return [len(px), sum(p[0] for p in px), sum(p[1] for p in px), sum(p[2] for p in px)]


# the same sums from the page: the portrait drawn on a canvas at its own size, with half-see-through pixels counted apart
PORTRAIT_SUM = """(url) => new Promise(done => { const i = new Image(); i.onload = () => { const c = document.createElement('canvas');
  c.width = i.naturalWidth; c.height = i.naturalHeight; const g = c.getContext('2d'); g.drawImage(i, 0, 0);
  const d = g.getImageData(0, 0, c.width, c.height).data, s = [0, 0, 0, 0]; let soft = 0;
  for (let k = 0; k < d.length; k += 4) { if (d[k + 3] && d[k + 3] < 255) soft++; if (d[k + 3]) { s[0]++; s[1] += d[k]; s[2] += d[k + 1]; s[3] += d[k + 2]; } }
  done(soft ? null : s); }; i.src = url; })"""

# a face as shown: the portrait's address, how many pictures its frame holds, the picture's own size and its size on
# screen, its frame's, whether it shrinks smooth, and the frame's color
FACE_OF = """(sel) => { const i = document.querySelector(sel + ' img'); if (!i) return null;
  const r = i.getBoundingClientRect(), f = i.parentElement.getBoundingClientRect();
  return { url: i.getAttribute('src'), imgs: i.parentElement.querySelectorAll('img, canvas').length, nat: [i.naturalWidth, i.naturalHeight],
    w: Math.round(r.width), h: Math.round(r.height), fw: Math.round(f.width), fh: Math.round(f.height),
    smooth: getComputedStyle(i).imageRendering === 'auto', bg: getComputedStyle(i.parentElement).backgroundColor }; }"""


def open_settings(pg, tab):
    """Opens Settings on one tab, the way a click on its button and then the tab does."""
    if not pg.is_visible('#settings'):
        pg.click('#btnOpenSettings')
    pg.click(f'#setTabs [data-tab="{tab}"]'); pg.wait_for_timeout(150)


def close_settings(pg):
    """Back to the side bar's lists."""
    if pg.is_visible('#settings'):
        pg.click('#setBack'); pg.wait_for_timeout(150)


def choose(pg, row, value):
    """Picks a choice in one of Settings' rows, a dropdown since 0.3.18 (UX inspection, F11.4): opens it when it is
    closed, then clicks the choice by its value."""
    if pg.is_hidden(f'{row} .set-dd-list'):
        pg.click(f'{row} .set-dd')
    pg.click(f'{row} .set-choice[data-value="{value}"]')


# The task panel since 0.1.86 (General UX, Round 1): no pink Done, its x closes it keeping what was typed; the title and
# the description read as text until clicked; the due date a button with a list, its Pick a date the browser's calendar.
SIDE_CLOSE = '#pvSide .pv-top button[aria-label^="Close"]'
TASK_TITLE = """() => { const e = document.querySelector('#pvSide #pvTaskName, #pvSide textarea#pvTaskTitle, #pvSide h3#pvTaskTitle');
  return e ? (e.tagName === 'TEXTAREA' ? e.value : e.textContent) : null; }"""
TASK_SHOWS = "() => !!document.querySelector('#pvSide #pvTaskDescView, #pvSide #pvTaskDesc, #pvSide #pvTaskName')"


def set_due(pg, value):
    """Sets the open task's due date as a day picked in its list's calendar would; '' takes it off with its small x."""
    if not value:
        if pg.locator('#pvTaskDueClear').count():
            pg.click('#pvTaskDueClear'); pg.wait_for_timeout(150)
        return
    if not pg.locator('#pvDueList').count():
        pg.click('#pvTaskDue')
    pg.evaluate("v => { const i = document.querySelector('#pvTaskDuePick'); i.value = v; i.dispatchEvent(new Event('change', { bubbles: true })); }", value)
    pg.wait_for_timeout(150)


def write_desc(pg, text):
    """Writes the open task's description: a click on its text, all of it picked, then the words typed in its place (its
    editor since 0.3.34, where a mark and a space take their look as typed)."""
    if not pg.locator('#pvSide #pvTaskDesc').count():
        pg.click('#pvTaskDescView')
    pg.focus('#pvTaskDesc')
    pg.keyboard.press('Control+A'); pg.keyboard.press('Delete')
    pg.keyboard.type(text)


def write_note(pg, text):
    """Writes the open note's text, as write_desc writes a description: its editor since notes are Markdown too."""
    if not pg.locator('#pvSide #pvNoteBody').count():
        pg.click('#pvNoteBodyView')
    pg.focus('#pvNoteBody')
    pg.keyboard.press('Control+A'); pg.keyboard.press('Delete')
    pg.keyboard.type(text)


def write_title(pg, text):
    """Writes the open task's title: a click on it, then the words in its place."""
    if not pg.locator('#pvSide textarea#pvTaskTitle').count():
        pg.click('#pvTaskName')
    pg.fill('#pvTaskTitle', text)


def fixture(name):
    """The path of a test file, drawn the first time it is asked for."""
    path = DATA / name
    if not path.exists():
        _DRAW[name](path)
    return str(path)


def _clear(path):
    """Takes a work folder away, the read-only files git writes included, which a plain rmtree leaves on Windows."""
    def again(fn, p, _):
        try:
            os.chmod(p, stat.S_IWRITE)
            fn(p)
        except OSError:
            pass
    shutil.rmtree(path, onexc=again) if sys.version_info >= (3, 12) else shutil.rmtree(path, onerror=again)


def work_dir(prefix='nc-', dir=None):
    """A folder for a pass's own files, in place of tempfile.mkdtemp: in the system's temp folder, or in `dir`. It is
    taken away when the pass ends, however it ends, so no pass leaves folders behind in tests/data or the temp folder."""
    path = tempfile.mkdtemp(prefix=prefix, dir=dir)
    atexit.register(_clear, path)
    return path


def until(pg, cond, timeout=10000, every=100):
    """Waits for what a check looks for rather than for a fixed time: cond (a function of no arguments, or the page's own
    as a string, true once the page is there) is tried every `every` ms, at most `timeout` ms; it returns whether it came
    true, so the check after it still prints FAIL with what it got. A cond that raises counts as not yet."""
    end = time.monotonic() + timeout / 1000
    while True:
        try:
            if pg.evaluate(cond) if isinstance(cond, str) else cond():
                return True
        except Exception:
            pass
        if time.monotonic() > end:
            return False
        pg.wait_for_timeout(every)


def round_news(pg, pid, tid, title, undo=False):
    """A wizard round Claude attached to a task, and its news, as the inbox brings them: the task holds the round, since a
    message whose round is gone goes with it (1.1.9). The news's id."""
    return pg.evaluate("""([pid, tid, title, undo]) => { const p = getProject(pid), t = p.todos.find(x => x.id === tid);
      t.round = makeRound({ round: { config: { title }, questions: ['A1', 'A2'].map(id => ({ id, title: id, question: id + '?', options: ['Yes', 'No'] })) } }, 'a-round.json');
      window.changed(p, { touch: false });
      return News.add(p, 'round', { task: t.text, round: title, size: roundSize(roundState(t)) }, { ref: { tid }, ...(undo ? { undo: { todos: [], ms: [], notes: [], links: [], rounds: [] } } : {}) }).id; }""", [pid, tid, title, undo])


# The leader's panel inside a building as it reads (77-chat.js, The Leader's Terminal): whose it is, its rows, the head of
# the conversation in view, the leader's own bubbles, his, and what waits on him over the box with its buttons.
PANEL = """() => { const c = document.querySelector('#pvLeader .ch'); if (!c) return null;
  const T = e => (e ? [...e.childNodes].map(n => n.nodeType === 3 ? n.textContent : n.classList.contains('sr-only') ? '' : T(n)).join('').replace(/\\s+/g, ' ').trim() : '');
  const all = (s, f) => [...c.querySelectorAll(s)].map(f), words = e => T(e.querySelector('.ch-text'));
  return { name: T(c.querySelector('.ld-name')), role: T(c.querySelector('.ch-who-n > span')), quiet: c.classList.contains('alone'), title: T(c.querySelector('.ch-title')), line: T(c.querySelector('.ch-line')),
    rows: all('.ch-tile', t => ({ k: t.querySelector('[data-k]').dataset.k, name: T(t.querySelector('.ch-tile-t')), state: T(t.querySelector('.ch-tile-s > span:nth-child(2)')), on: t.classList.contains('on'), x: !!t.querySelector('.ch-x') })),
    says: all('.ch-row.theirs:not(.typing):not(:has(.ch-file))', words), mine: all('.ch-row.mine', words), typing: T(c.querySelector('.ch-thought > span')), added: all('.ch-file .pv-tnote-t, .ch-file .lc-att-name', T),
    parts: all('.ch-in > .lc-part', x => ({ t: x.dataset.t, text: T(x.querySelector('.lc-part-text')), acts: [...x.querySelectorAll('button')].map(T) })),
    tasks: all('.ch-text .ld-task, .ch-head a.ch-title', T), did: all('.ch-did, .ch-why, .ch-stopped', T) }; }"""


def panel(pg):
    return pg.evaluate(PANEL)


def panel_row(pg, words):
    """The row of the leader's panel whose name or state has these words, picked; whether there was one."""
    got = pg.evaluate("""w => { const b = [...document.querySelectorAll('#pvLeader .ch-tile-b')].find(x => x.textContent.includes(w)); if (b) b.click(); return !!b; }""", words)
    pg.wait_for_timeout(120)
    return got


def large(pg):
    """What the large view of a leader's panel shows, closed again: t: and its T3 thread's id, new for a new talk, '' with
    nothing picked; None when it is not open."""
    pg.wait_for_timeout(100)
    return pg.evaluate("""() => { if (!Chat.isFull()) return null; const v = Chat._test.view('full'), k = v.c ? v.c.key : Chat._test.model(v.pid).on; Chat.closeFull(); return k; }""")


def draw_fixtures():
    """Every test file drawn now: run_tests.py calls it before passes run side by side, so two never draw one at once."""
    for name in _DRAW:
        fixture(name)
