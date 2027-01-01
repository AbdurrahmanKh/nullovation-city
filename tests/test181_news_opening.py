"""The news as the city opens (1.2.23): his word, "when I refresh or as soon as I open the page, I see quill for a short
while here, then he goes away". News starts once, with the Claude folder read whole (the conversations, the changes that
ask first, the rounds' answers and the T3 watcher's word) and the leaders' portraits in. So the first faces it draws are
the ones that stay, each with its picture; its section keeps its room meanwhile; and nothing Claude said is thrown away
because the folder was not read yet, is paused, or is gone from its place."""
import json, pathlib
from playwright.sync_api import sync_playwright
from testkit import FILE, TEST_CITY, until, ready

FAKE = (pathlib.Path(__file__).with_name('test24_claude_work.py')).read_text(encoding='utf-8').split('FAKE = """', 1)[1].split('"""', 1)[0]
# The fake folder kept over a reload, its first read half a second late, and every set of faces News draws from the page's
# first moment: [the faces, each with whether its picture is in; the section's height; whether the watcher was heard].
KEEP = """
window.__set = k => { window.__cf = new Map(k.cf); window.__sub = new Map(k.sub); window.__cperm = k.perm; window.__cwperm = k.perm; window.__cmark = true; window.__ct = 1e6; window.__kept = true; };
try { const k = JSON.parse(sessionStorage.getItem('fake-folder') || 'null'); if (k) { window.__set(k); window.__late = 500; } } catch (e) { /* none kept */ }
const get = IDBObjectStore.prototype.get;
IDBObjectStore.prototype.get = function (k) {
  const r = get.call(this, k);
  if (this.name === 'handles' && k === 'claudeDir' && window.__kept) Object.defineProperty(r, 'result', { get: () => window.__cdir });
  return r; };
const entries = window.__cdir.entries;
window.__cdir.entries = async function* () { const ms = window.__late || 0; window.__late = 0; if (ms) await new Promise(r => setTimeout(r, ms)); yield* entries.call(this); };
window.__seen = [];
document.addEventListener('DOMContentLoaded', () => {
  const look = () => { const s = document.querySelector('#sbNews');
    const f = s.hidden ? null : [...s.querySelectorAll('#newsList .news-tile')].map(t => [t.dataset.k, !!t.querySelector('.face-pic')]);
    const l = window.__seen[window.__seen.length - 1];
    if (!l || JSON.stringify(l[0]) !== JSON.stringify(f)) window.__seen.push([f, Math.round(s.getBoundingClientRect().height), typeof T3 !== 'undefined' && !!T3.watchedThread('th-s1')]); };
  new MutationObserver(look).observe(document.querySelector('#sbNews'), { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden'] }); look(); });
"""
GARDEN, CITY = 'C:\\Work\\Garden planner', 'C:\\Work\\Nullovation City'

errors = []
def ok(label, cond, got=None): print(('PASS ' if cond else 'FAIL ') + label + ('' if cond or got is None else '  (got ' + repr(got) + ')'))

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    ctx = b.new_context(viewport={'width': 1440, 'height': 900})
    for s in (TEST_CITY, "try { if (!sessionStorage.getItem('nc-t181')) { sessionStorage.setItem('nc-t181', '1'); for (const [k, v] of [['light', 'day'], ['traffic', '0'], ['garbage', '0'], ['quiet', '1']]) localStorage.setItem('nullovation-city:' + k, v); } } catch (e) {}", FAKE, KEEP):
        ctx.add_init_script(s)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e))); pg.on('console', lambda m: errors.append(m.text) if m.type in ('error', 'warning') else None)
    pg.goto(FILE); ready(pg)
    js = pg.evaluate
    gp, nc = (js("n => DB.projects.find(p => p.name === n).id", n) for n in ('Garden planner', 'Nullovation City'))
    # Garden planner has a leader and a folder; the city's own building a folder and the leader it starts with
    js("""async ([gp, nc, g, c]) => { News._test.forget(); const l = blankLeader({ name: 'Talal', role: 'Head', color: '#B9A4F2' }); DB.leaders.push(l); setLeader(getProject(gp), l.id);
      for (const [id, url] of [[gp, g], [nc, c]]) getProject(id).links.push({ id: uid('l'), label: '', url, icon: 'folder', shortcut: true });
      persistNow(); window.__set({ cf: [], sub: [], perm: 'granted' }); await ClaudeWork.init(); await ClaudeWork.pollNow(); }""", [gp, nc, GARDEN, CITY])
    talal, quill = js("id => 'ld:' + getProject(id).leader", gp), js("() => 'ld:' + holderOf('rounds').id")
    tasks = {pid: js("id => getProject(id).todos.filter(t => !t.done && !t.repeat).map(t => ({ id: t.id, text: t.text }))", pid) for pid in (gp, nc)}
    name = {gp: 'Garden planner', nc: 'Nullovation City'}

    def session(sid, pid, i, state, ago=1, **o):
        js("""([n, d, ago]) => { const at = Date.now() - ago * 60000; window.__put(n, Object.assign(d, { at, since: at - 60000, started: at - 600000 })); }""",
           [sid + '.json', dict(v=1, app='nullovation-city', kind='claude-session', session=sid, state=state, cwd=GARDEN if pid == gp else CITY, task=tasks[pid][i]['text'], project=name[pid], thread='th-' + sid, entry='t3-code', **o), ago])
    def change(f, pid, i, **c):
        d = {'app': 'nullovation-city', 'kind': 'change', 'version': 1, 'project': name[pid], 'task': tasks[pid][i]['text'], 'summary': 'Word of it', **c}
        js("([n, d]) => window.__sub.set('inbox/' + n, { text: JSON.stringify(d), t: Date.now() })", [f, d])
    poll = lambda: js("() => ClaudeWork.pollNow()")
    moments = lambda: sorted(js("() => News._test.state().items.map(it => it.moment)"))
    faces = lambda: js("() => [...document.querySelectorAll('#newsList .news-tile')].map(t => t.dataset.k)")
    started = lambda: until(pg, "() => typeof News !== 'undefined' && ClaudeWork.firstWord && !document.querySelector('#sbNews').style.minHeight && ['on', 'paused', 'off', 'failed'].includes(ClaudeWork.state())")
    def reopen(perm='granted', folder=True):
        """The city left and opened again, the folder as it is now; every set of faces News drew, from the first on."""
        js("async ([perm, folder]) => { sessionStorage.setItem('fake-folder', folder ? JSON.stringify({ cf: [...window.__cf], sub: [...window.__sub], perm }) : 'null'); persistNow(); await Store.settled(); }", [perm, folder])
        pg.reload(); ready(pg); started(); pg.wait_for_timeout(700)      # time for a face that would still come or go
        return js("() => window.__seen")
    drawn = lambda seen: [x for x in seen if x[0]]

    # ---------- a round answered, and its conversation at work again: its leader's news, never Quill's for a moment ----------
    session('s1', gp, 0, 'working'); poll()
    change('round.json', gp, 0, thread='th-s1', changes=[{'do': 'add-round', 'task': tasks[gp][0]['text'], 'file': 'Beds.json', 'round': {
        'config': {'title': 'Beds', 'project': 'Garden planner'}, 'questions': [{'id': i, 'section': 'M', 'title': i, 'question': i + '?', 'options': ['a', 'b']} for i in ('A1', 'A2')]}}]); poll()
    session('s1', gp, 0, 'done', ago=0, reply='Here it is.'); poll()
    js("""([id, tid]) => { const p = getProject(id), t = p.todos.find(x => x.id === tid); News.add(p, 'answers', { round: t.round.title, n: 1, total: 2 }, { ref: { tid }, key: 'answers:' + tid }); }""", [gp, tasks[gp][0]['id']])
    session('s1', gp, 0, 'working', ago=0); poll()
    # and on the other building, Claude waits for an answer, and a tick asks first with no conversation known
    session('s2', nc, 0, 'waiting', wait='question')
    change('ask.json', nc, 1, changes=[{'do': 'done', 'task': tasks[nc][1]['text']}]); poll()
    until(pg, lambda: {'answers', 'waiting', 'asks'} <= set(moments()))
    before, was = faces(), moments()
    ok(f'the answers, a question and a change that asks first are in News ({was})', {'answers', 'waiting', 'asks'} <= set(was) and talal in before)
    js("() => window.__sub.set('t3/watch.json', { text: JSON.stringify({ app: 'nullovation-city', kind: 't3-watch', version: 1, at: Date.now() + 60000, running: true, t3: '0.1.17', threads: [{ id: 'th-s1', env: 'e', title: 'Beds', status: 'running' }] }), t: Date.now() })")
    tall = js("() => Math.round(document.querySelector('#sbNews').getBoundingClientRect().height)")

    seen = reopen()
    ok(f'opened again, News draws its faces once ({len(drawn(seen))})', len(drawn(seen)) == 1, seen)
    ok('the same faces as before, and no other first', [k for k, _ in drawn(seen)[0][0]] == before, [seen, before])
    ok('Quill is not among them', all(k != quill for x in drawn(seen) for k, _ in x[0]) or quill in before, seen)
    rooms = [x[1] for x in seen if x[0] is not None]         # from the city's start: before it the whole side bar is empty
    ok(f'the section has its room from the start ({rooms} of {tall})', len(rooms) > 1 and all(abs(r - tall) <= 1 for r in rooms), seen)
    ok("the T3 watcher's word is in by then", drawn(seen)[0][2])
    ok(f'nothing Claude said was thrown away ({moments()})', moments() == was, was)

    # ---------- over while the city was closed: gone without ever showing ----------
    session('s2', nc, 0, 'working', ago=0); seen = reopen()
    ok('a question answered meanwhile is no news, and was never drawn as one', 'waiting' not in moments() and len(drawn(seen)) == 1, [moments(), seen])
    session('s2', nc, 0, 'waiting', ago=0, wait='question'); poll()
    ok('asked again, it is news again', until(pg, lambda: 'waiting' in moments()), moments())

    # ---------- a folder that cannot be read says nothing is over ----------
    was = moments()
    reopen(perm='prompt')
    ok('paused until you allow it, the folder takes no news away', js("() => ClaudeWork.state()") == 'paused' and moments() == was, [moments(), was])
    js("async () => { window.__cperm = window.__cwperm = 'granted'; await ClaudeWork.init(); await ClaudeWork.pollNow(); }")
    ok('allowed, every message is there, with its faces', moments() == was and set(faces()) == set(before), [moments(), faces()])
    js("async () => { window.__cgone = true; await ClaudeWork.pollNow(); }")
    ok('gone from its place, it takes none away either', js("() => ClaudeWork.state()") == 'failed' and moments() == was, [moments(), was])
    js("async () => { window.__cgone = false; window.__cwperm = 'prompt'; await ClaudeWork.init(); await ClaudeWork.pollNow(); }")
    ok('back, and not let to write: what asks first stays', js("() => ClaudeWork.state()") == 'on' and 'asks' in moments(), moments())
    js("async () => { window.__cwperm = 'granted'; await ClaudeWork.init(); window.__cf.delete('s2.json'); window.__sub.forEach((v, k) => { if (k.startsWith('inbox/pending/')) window.__sub.delete(k); }); await ClaudeWork.pollNow(); }")
    ok('read again with neither in it, both are over', not {'waiting', 'asks'} & set(moments()), moments())

    # ---------- no Claude folder: the news waits for the portraits alone ----------
    js("([id, tid]) => { const p = getProject(id); News._test.forget(); const t = p.todos.find(x => x.id === tid); News.add(p, 'round', { task: t.text, round: t.round.title, size: '2 questions' }, { ref: { tid } }); }", [gp, tasks[gp][0]['id']])
    seen = reopen(folder=False)
    ok('with no folder, Quill says the round', js("() => ClaudeWork.state()") == 'off' and [k for k, _ in drawn(seen)[-1][0]] == [quill], seen)
    ok('his picture is in from the first', len(drawn(seen)) == 1 and drawn(seen)[0][0][0][1] is True, seen)

    # ---------- nothing waits: no room kept ----------
    js("() => { News._test.forget(); News.renderSection(); }")
    js("() => { const q = document.querySelector('#newsQuiet'); if (q.getAttribute('aria-pressed') === 'true') q.click(); }")
    ok('with nothing waiting, News is hidden', until(pg, "() => document.querySelector('#sbNews').hidden"))
    seen = reopen(folder=False)
    ok('and keeps no room as the city opens', all(x[0] is None for x in seen), seen)

    print('errors:', errors) if errors else print('no console errors')
    b.close()
