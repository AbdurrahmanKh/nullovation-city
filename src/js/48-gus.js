/* Gus Grimsby, the Garbage Man: chief of the city's cleanup crew, grumpy but fair. While the city has garbage his face
   shows in the side bar's News section (0.1.59, Leader UX), with ! or the count of tasks between the city and clean
   streets; a click opens his bubble with his report: his last line, his overdue tasks in one line, the task to start
   with, and every building with garbage, most first, each going to its building. He leaves urgent and needs attention
   to the map's bubbles. He speaks up by himself four times: the first time the city is opened each day with garbage in
   it, when the garbage passes 50 pieces and again 200 (each once as it climbs past, at most once a day), and when the
   last piece goes, just before he steps away. His words show in a speech bubble at the map's top left, with his
   report under them; said by himself, the bubble closes after 14 seconds, and opened from his face it stays until
   closed. He never mentions pieces, only tasks. The Garbage switch sends him away with the garbage. His face is his
   portrait, on his dark coral (0.1.48). Until 0.1.58 he had his own part of the side bar, with a [-] that shrank him to
   his face.
   Since 0.2.15 (Gus and Proxima as Leaders) the garbage is a position in the City Council, and whoever holds it says
   all of this, with its own face, name, role, color and voice ("anyone in the position can say what they say"); Gus
   holds it until it is given to another. With no one in it, the garbage goes unsaid: no word, no face in News. */
const Gus = (() => {
  const KEY = 'nullovation-city:gus';                          // the days he last spoke, on this computer
  const MIN_KEY = 'nullovation-city:gusMin';                   // his [-] until 0.1.58: tidied away
  const MARKS = [[200, 'filthy'], [50, 'dirty']];              // the worst first
  const SAY_MS = 14000;                                         // a speech bubble stays this long unless closed first
  const LINES = {
    open: ["You're back. {tasks} between this city and clean streets. Start with {task}.",
      'Took you long enough. {tasks} waiting. {task} first.',
      "I cannot clean what you don't fix. {tasks}. Start with {task}."],
    dirty: ['The city is getting dirty! We should do something about it.'],
    filthy: ['The city is filthy! This is unacceptable!'],
    clean: ["Clean streets. Don't get used to it.", "Not a wrapper in sight. I'll be off, then.", "Fine. Good work. Don't make me come back."],
  };
  let days = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } })();
  const saveDays = () => { try { localStorage.setItem(KEY, JSON.stringify(days)); } catch (e) { /* this visit only */ } };
  let line = '', sayTimer = 0, saying = false, lastTotal = null, lastOnMap = null, started = false, sayMs = SAY_MS;
  /* Since 0.1.96 (One Leader Card) his bubble is the leaders' card: his word on the garbage is Heads up and opens by
     itself; Clean streets is News, and waits in News with his face until heard (the triggers he approved). */
  let clean = '';
  const armed = {};

  /* ---------- the report ---------- */
  function report(now = Date.now()) {
    const rows = [];
    for (const p of DB.projects) { const b = Garbage.breakdown(p, now); if (b.n > 0) rows.push({ p, b }); }
    rows.sort((a, b) => b.b.n - a.b.n || a.p.name.localeCompare(b.p.name));
    const overdue = rows.reduce((s, r) => s + r.b.late.length, 0);
    /* The tasks between the city and clean streets: every late task, and one in each project behind its pace with no late
       task of its own (finishing any of its tasks puts it back on pace, a late one included). */
    const tasks = overdue + rows.filter(r => r.b.level && !r.b.late.length).length;
    /* The task to start with: the one that clears the most. A late task also puts its project back on pace. */
    let fix = null;
    for (const { p, b } of rows) {
      for (const l of b.late) if (!fix || l.pts + b.sys > fix.v) fix = { v: l.pts + b.sys, p, t: l.t };
      if (b.sys && !b.late.length && (!fix || b.sys > fix.v)) fix = { v: b.sys, p, t: null };
    }
    return { rows, overdue, tasks, fix };
  }
  /* The overdue tasks only: which projects are urgent or need attention, the map's bubbles already show. */
  const reportLine = r => (r.overdue ? 'You have ' + plural(r.overdue, 'overdue task', 'overdue tasks') + '. ' + (r.overdue > 1 ? "Let's clean them up." : "Let's clean it up.") : '');
  const short = (s, n = 60) => (s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s);
  const taskName = fix => (fix.t ? short(fix.t.text) : 'any task in ' + fix.p.name);
  const fixLine = r => (r.fix ? 'Start with ' + (r.fix.t ? short(r.fix.t.text) + ', in ' + r.fix.p.name : 'any task in ' + r.fix.p.name) + '.' : '');
  /* A building behind its pace with no late task: finishing any of its tasks clears it. */
  const rowText = ({ b }) => (b.late.length ? plural(b.late.length, 'overdue task', 'overdue tasks') : 'finish any task');
  /* A line with its blanks filled; a task that starts a sentence starts with a capital. */
  function fill(text, r) {
    const task = r.fix ? taskName(r.fix) : '';
    return text.replace('{tasks}', plural(r.tasks, 'task', 'tasks'))
      .replace(/(^|[.!?] )\{task\}/, (m, pre) => pre + task.charAt(0).toUpperCase() + task.slice(1)).replace('{task}', () => task);
  }
  const pick = list => list[Math.floor(Math.random() * list.length)];

  /* ---------- who says it: the leader holding the garbage (0.2.15) ---------- */
  const holder = () => holderOf('garbage');
  /* The bubble wears its face (100 px, 64 on a small screen), name, role and color, drawn again when it changes. */
  function who(l) {
    const box = $('#gusSay'), f = $('#gusSayFace'), key = l.id + '|' + (l.portrait ? Leaders.url(l.id) || '' : '') + '|' + l.color + '|' + sayFace();
    box.style.setProperty('--ld', l.color);
    if (f.dataset.who !== key) { f.dataset.who = key; f.replaceChildren(Leaders.face(l, sayFace())); }
    $('#gusSayName').textContent = leaderName(l);
    $('#gusSayRole').textContent = l.role || ''; $('#gusSayRole').hidden = !l.role;
  }
  /* While the city has garbage, on its map or owed by the rules, and while it is said; and someone holds the garbage. */
  const shows = () => Garbage.isOn() && !!holder() && (report().rows.length > 0 || Garbage.onMap() > 0 || saying || !!clean);
  /* His card's type: Heads up for the garbage, News for clean streets. */
  function typed(type) {
    const ty = NEWS_TYPES[type], c = $('#gusCard');
    if (!c || c.dataset.type === type && $('#gusTypeIc').firstChild) return;
    c.dataset.type = type; c.style.setProperty('--t', ty.color);
    $('#gusTypeIc').innerHTML = iconSvg(ty.icon, 14); $('#gusTypeName').textContent = ty.name;
  }

  /* ---------- his bubble: his line, then his report ---------- */
  function render() {
    const l = holder();
    if (saying && !l) { hush(); return; }                       // the garbage given to no one while it was said
    if (saying) who(l);
    if (typeof News !== 'undefined') News.renderSection();
    const r = report();
    const gt = $('#gusSayText');                                // the same line is left alone, so it types on (0.1.78)
    gt.hidden = !line; if (gt.dataset.line !== line) { gt.dataset.line = line; gt.textContent = line; }
    const rl = reportLine(r);
    $('#gusReport').hidden = !rl; $('#gusReport').textContent = rl;
    const fl = fixLine(r), gf = $('#gusFix'), had = gf.contains(document.activeElement);
    /* the task to start with, while it has a T3 conversation: the T3 mark its row wears, after his line, opening it here
       (0.2.1, "when I recieve anything, if it has T3 I should be able to click it"; a Check T3 link until The Leader's
       Terminal, Round 2, C1, 9: "no more check t3 with a hyper link look") */
    const t3 = r.fix && r.fix.t && typeof T3 !== 'undefined' ? T3.rowButton(r.fix.p, r.fix.t, 'gus-t3', true) : null;
    gf.hidden = !fl; gf.replaceChildren(...[fl, t3].filter(Boolean));
    if (had && t3) t3.focus({ preventScroll: true });
    const a = document.activeElement, keep = a && a.classList.contains('gus-row') ? a.dataset.id : null;
    $('#gusRows').replaceChildren(...r.rows.map(row => h('li', null, h('button', { class: 'gus-row', type: 'button', 'data-id': row.p.id, title: 'Go to ' + row.p.name,
      onclick: () => { Menu.closeDrawer(); MapView.select(row.p.id); } },
      h('span', { class: 'gus-proj', dir: 'auto' }, row.p.name), ': ' + rowText(row)))));
    if (keep) { const b = $(`.gus-row[data-id="${keep}"]`); if (b) b.focus({ preventScroll: true }); }
  }

  /* ---------- speaking ---------- */
  /* Since 0.1.96 it stays until closed, opened by himself too (One Leader Card, X2). */
  let T = null, shown = 0;                                       // his line types out in his voice (0.1.78, City Sounds)
  function show(stay) {
    const l = holder();
    if (!l) return;
    typed(clean && line === clean ? 'news' : 'headsup');
    saying = true;
    if (typeof Proxima !== 'undefined') Proxima.yieldToGus();   // never both at once: she says hers after him
    if (typeof News !== 'undefined') News.yieldTo();            // nor a leader: its news waits for him
    Away.yieldTo();
    const box = $('#gusSay');
    who(l);
    box.hidden = false;
    render();
    fitSay(box);
    if (!T) T = News.typer('#gusSayText', '#gusSayFace');
    T.speak('gus:' + ++shown, 'ld:' + l.id);                    // in the voice of whoever holds the garbage (0.2.15)
    requestAnimationFrame(() => box.classList.add('show'));
    clearTimeout(sayTimer);
  }
  /* By himself: a bubble's sound as it opens, or his alarm's horn at 50 and 200 (0.1.78). Since 0.1.91 it waits while
     you are at something, or Quiet is on, and he says it at the next break; a later word replaces one still waiting. */
  let waiting = null, waitT = 0;
  function say(text, alarm = false) {
    clearTimeout(waitT);
    if (!holder()) { waiting = null; return; }                  // no one holds the garbage: it goes unsaid (0.2.15)
    if (typeof Hold !== 'undefined' && Hold.busy()) {
      waiting = { text, alarm: alarm || !!(waiting && waiting.alarm) };
      line = text; render();
      waitT = setTimeout(() => { const w = waiting; waiting = null; if (w) say(w.text, w.alarm); }, 500);
      return;
    }
    waiting = null;
    if (typeof Sound !== 'undefined') { if (alarm) Sound.gusAlarm(); else Sound.bubble(); }
    line = text; show(false);
  }
  function open() {
    if (!holder()) return;
    if (clean) line = clean;
    show(true);
    const b = $('.gus-row', $('#gusSay')) || $('#gusSayClose');
    if (b) b.focus({ preventScroll: true });
  }
  /* Noted, his x until 1.0.45: what he said is heard, clean streets too, and he steps away once the streets are clean. Minimize: it waits. */
  function heard() {
    if (clean && line === clean) clean = '';
    hush();
  }
  /* His face's x in News, on Clean streets alone (1.1.10): garbage still out has none, since it says itself. */
  function dismiss() {
    if (!clean) return;
    clean = '';
    hush();
  }
  function hush() {
    clearTimeout(sayTimer);
    if (T) T.hush();
    const box = $('#gusSay'), had = box && box.contains(document.activeElement);
    if (box) { box.classList.remove('show'); box.hidden = true; }
    saying = false;
    render();
    if (had) { const f = $('#newsList .news-face'); if (f) f.focus({ preventScroll: true }); }
    if (typeof News !== 'undefined') setTimeout(() => News.pump(), 400);
  }
  /* The secretary told what you missed in place of everyone (79-away.js): what he held for a break stays with his face. */
  function rest() { clearTimeout(waitT); if (waiting) { waiting = null; render(); } }
  const today = () => ymd(Date.now());
  /* On every change to the garbage: the alarms as the total climbs, and the clean city when the last piece goes. */
  function changed() {
    if (!started) return;
    if (!Garbage.isOn()) { lastTotal = null; lastOnMap = null; hush(); line = ''; render(); return; }
    const total = Garbage.totals().total, onMap = Garbage.onMap(), d = today();
    if (lastTotal == null) { for (const [m] of MARKS) armed[m] = total < m; }
    else {
      /* Only the worst mark the total climbed past may speak, and only if it has not spoken today; the milder marks it
         passed on the way stay quiet until the total drops below them again. */
      const passed = MARKS.find(([m]) => total >= m && armed[m] && lastTotal < m);
      for (const [m] of MARKS) armed[m] = total < m ? true : armed[m] && lastTotal >= m ? armed[m] : false;
      if (passed && days[passed[1]] !== d) { days[passed[1]] = d; saveDays(); say(pick(LINES[passed[1]]), true); }
    }
    if (lastOnMap > 0 && onMap === 0 && total === 0) { clean = pick(LINES.clean); line = clean; }   // waits in News (0.1.96)
    else if (total > 0 && clean) clean = '';
    lastTotal = total; lastOnMap = onMap;
    render();
  }

  /* A city loaded in place, a backup imported (UX inspection, F1.2): its garbage came with it and did not climb, so the
     marks are set from its total, as on opening, and no alarm speaks for it. Called once the new projects are in, before
     anything waits, so no change to the garbage in between can compare the new total with the old city's. */
  function loaded() {
    if (!started) return;
    lastTotal = null; lastOnMap = null;
    Garbage.refresh();                                       // its listeners run changed() at once, on the new total
  }

  function init() {
    $('#gusSayClose').addEventListener('click', heard);
    $('#gusSayMin').innerHTML = iconSvg('minus', 12);
    $('#gusSayMin').addEventListener('click', hush);
    $('#gusSay').addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); hush(); } });   // Esc minimizes
    typed('headsup');
    try { localStorage.removeItem(MIN_KEY); } catch (e) { /* nothing to tidy */ }
    Garbage.onChange(changed);
    started = true;
    lastTotal = null; lastOnMap = null;
    changed();
    /* the first open of the day, with garbage in it */
    const d = today();
    if (days.open !== d) {
      days.open = d; saveDays();
      const r = report();
      if (Garbage.isOn() && r.rows.length && holder()) say(fill(pick(LINES.open), r));
    }
    setInterval(render, 60000);                                // a new day or a late task's new day, quietly
  }
  return { init, loaded, render, report, reportLine, fixLine, fill, LINES, say, hush, rest, heard, open, dismiss, shows, holder, isSaying: () => saying, line: () => line, waiting: () => !!waiting, clean: () => clean,
    _test: { sayMs: ms => { sayMs = ms; }, days: () => ({ ...days }), forget: () => { days = {}; saveDays(); } } };
})();
