/*
  Claude Code at work: a bubble over a building while Claude Code works in one of its folders, and when it needs you
  or has finished. Hooks in Claude Code's user settings (the setup in Settings, Links) write one small JSON file per
  session into a folder; this reads that folder every few seconds (Chrome and Edge, like the data file). A session
  belongs to the project whose folder link holds its working folder, the deepest one when several do; failing that,
  to the project named on the "Project:" line of a copy from the city that started it.
  Allowed to write there too (0.1.35), the city keeps city/summary.json, the city without its art, for Claude to read,
  and with the cafe built city/archive.json, the archived tasks the summary leaves out.
  A finish leaves a line in its project's Activity, and the tab's title counts what waits for you (0.1.37).
  The folder belongs to this browser; it does not travel with the city.
*/
const ClaudeWork = (() => {
  const supported = typeof window.showDirectoryPicker === 'function';
  const HANDLE = 'claudeDir', SEEN_KEY = 'nullovation-city:claudeSeen', EVERY = 3000;
  /* How long each state shows after its last event. Working goes quiet after 20 minutes without a word, since an
     interrupt (Esc) ends a turn without telling the hooks; finished and failed show until you look, or for 12 hours.
     A reply that ended while a command, a subagent or a workflow it started runs on in the background (the hooks'
     background, 0.1.88) is still work: it shows as working until that reports and Claude finishes, or until the hooks'
     until, when it has run out of time, after which it shows as finished. */
  /* waiting lasts until you answer, however long you were gone (0.1.91, City as My Terminal, Brainstorm 1, i8; 8 hours
     until then): its file goes once the session moves on or ends, or when a new session clears files 3 days old */
  const LASTS = { working: 20 * 60e3, waiting: Infinity, done: 12 * 3600e3, failed: 12 * 3600e3 };
  const RANK = { waiting: 4, working: 3, failed: 2, done: 1 };
  let dir = null, state = supported ? 'off' : 'unsupported', timer = 0, busy = false;
  let canWrite = false, summaryAt = 0, summaryErr = '';   // write access, and when the summary was last written
  const files = new Map();                  // file name -> { stamp, s: the session }
  let byProject = new Map(), unplaced = [], hers = [], lastHeard = 0, marked = true;   // hers: the secretary's own (79-secretary.js); marked: the setup's README is in the folder
  let seen = (() => { try { const v = JSON.parse(localStorage.getItem(SEEN_KEY) || '{}'); return v && typeof v === 'object' ? v : {}; } catch (e) { return {}; } })();

  /* The folder's first word: kept once it was read whole, with Claude's updates, the rounds' answers and the T3 watcher's
     word, or once there is none to read. The leaders' news waits for it (News.start). */
  let heardFirst = null;
  const firstWord = new Promise(r => { heardFirst = r; });
  /* A folder that is there and was not read: not yet, paused until you allow it, or gone from its place. What is missing
     is only not known, so nothing it said before is over. */
  let known = false;
  const blind = () => !!dir && !known;

  async function init() {
    if (!supported) { render(); heardFirst(); return; }
    dir = await Store.getHandle(HANDLE);
    if (!dir) { state = 'off'; render(); heardFirst(); return; }
    try { state = (await dir.queryPermission({ mode: 'read' })) === 'granted' ? 'on' : 'paused'; } catch (e) { state = 'paused'; }
    await checkWrite();
    render();
    if (state !== 'on') heardFirst();
    schedule(0);
  }
  async function checkWrite() {
    try { canWrite = !!dir && (await dir.queryPermission({ mode: 'readwrite' })) === 'granted'; } catch (e) { canWrite = false; }
    return canWrite;
  }
  async function choose() {
    let d;
    try { d = await window.showDirectoryPicker({ id: 'nullovation-city-claude', mode: 'readwrite' }); } catch (e) {
      if (e && e.name === 'AbortError') return;
      toast('That folder could not be used. Pick a different folder.', 'error'); return;
    }
    dir = d; state = 'on'; known = false; files.clear(); summaryAt = 0; primed = false; lastState.clear();
    const stays = await Store.putHandle(d, HANDLE);
    await checkWrite();
    await poll();
    Pictures.again();
    if (state === 'on') toast(stays ? 'Watching ' + d.name + ' for Claude Code.' : 'Watching ' + d.name + ' until you close this tab. Pick it again next time.');
  }
  async function allow() {
    if (!dir) return;
    try { canWrite = (await dir.requestPermission({ mode: 'readwrite' })) === 'granted'; } catch (e) { canWrite = false; }
    try { state = canWrite || (await dir.queryPermission({ mode: 'read' })) === 'granted' ? 'on' : 'paused'; } catch (e) { state = 'paused'; }
    render();
    if (state === 'on') poll().then(Pictures.again);
  }
  /* Writing is asked for apart from reading, so a folder connected before 0.1.35 keeps its bubbles meanwhile. */
  async function allowWrite() {
    if (!dir) return;
    try { canWrite = (await dir.requestPermission({ mode: 'readwrite' })) === 'granted'; } catch (e) { canWrite = false; }
    summaryAt = 0;
    render();
    if (canWrite) { await writeSummary(); toast('The city writes in ' + dir.name + ' now, so Claude can read it.'); }
  }
  async function stop() {
    dir = null; state = 'off'; files.clear(); clearTimeout(timer); canWrite = false; summaryAt = 0;
    await Store.deleteHandle(HANDLE);
    place(); redraw();
    toast('Stopped watching for Claude Code. The setup on this PC stays until you take it out.');
  }

  /* ---------- reading the folder ---------- */
  function schedule(ms = EVERY) { clearTimeout(timer); timer = setTimeout(poll, ms); }
  async function poll() {
    clearTimeout(timer);
    if (state !== 'on' || !dir || busy) { if (state === 'on') schedule(); return; }
    /* Nobody is looking: read again when the tab shows; with sound on, read the sessions anyway, for Claude Code's
       alerts out of view (0.1.78, City Sounds, C4), and leave the rest for when it shows. */
    const away = document.hidden;
    if (away && !(typeof Sound !== 'undefined' && Sound.listening())) { schedule(); return; }
    busy = true;
    let moved = owed;
    owed = false;
    try {
      const present = new Set();
      let mark = false;
      for await (const [name, fh] of dir.entries()) {
        if (fh.kind === 'file' && name === 'README-nullovation-city.txt') mark = true;
        if (fh.kind !== 'file' || !/\.json$/i.test(name)) continue;
        present.add(name);
        let f;
        try { f = await fh.getFile(); } catch (e) { continue; }          // being swapped by a hook: next time
        const stamp = f.lastModified + ':' + f.size, had = files.get(name);
        if (had && had.stamp === stamp) continue;
        let s = null, d = null;
        try { d = JSON.parse(await f.text()); s = sessionOf(d); } catch (e) { s = null; }
        files.set(name, { stamp, s, setup: s || (d && d.kind === 'claude-setup') ? { n: d.setup || 0, at: d.at || 0 } : null });
        moved = true;
      }
      for (const name of [...files.keys()]) if (!present.has(name)) { files.delete(name); moved = true; }
      if (mark !== marked) { marked = mark; moved = true; }
      state = 'on';
    } catch (e) {
      const n = e && e.name;
      state = n === 'NotAllowedError' || n === 'SecurityError' ? 'paused' : 'failed';
      files.clear(); known = false; moved = true;
    }
    busy = false;
    heard();
    if (away) { owed = moved; if (state === 'on') schedule(); else heardFirst(); return; }
    const writer = typeof DataFile === 'undefined' || DataFile.isWriter();
    if (canWrite && !summaryAt) writeSummary();
    let placed = place();                              // the sessions as they are now, so an update finds the session it came from (0.1.68)
    if (canWrite && typeof ClaudeInbox !== 'undefined' && await ClaudeInbox.poll(dir, writer)) moved = true;
    if (state === 'on' && typeof Rounds !== 'undefined') await Rounds.poll(dir, writer);   // a round's answers, as the wizard saves them (0.1.55)
    if (state === 'on' && !known) {
      if (typeof T3 !== 'undefined') await T3.readWatch();   // the watcher's word with the first read, not seconds after it
      known = state === 'on';
    }
    placed = place() || placed;
    if (placed || moved) redraw();
    else if (shown()) render();                        // keeps "last heard" true while Settings shows it
    heardFirst();
    if (state === 'on') schedule();
  }
  /* A read now, after the one under way when there is one, rather than at the next tick: the test passes call it in
     place of waiting up to 3 seconds for the folder to be read. */
  async function pollNow() {
    while (busy) await new Promise(r => setTimeout(r, 20));
    await poll();
  }
  /* Claude Code finishing, waiting for you or stopping on an error: its alert, once per time it gets there, for a
     session a building claims (0.1.78). What the folder holds when the city first reads it is old news. */
  let owed = false, primed = false;
  const lastState = new Map();                                // session -> its state, as last read
  function heard() {
    if (state !== 'on') return;
    const now = Date.now(), index = folderIndex(), keep = new Set();
    expire(now);
    for (const { s } of files.values()) {
      if (!s) continue;
      keep.add(s.session);
      const was = lastState.get(s.session);
      if (was === s.state || quiet(s)) continue;
      lastState.set(s.session, s.state);
      /* a session closed after it finished is no news: it finished already */
      if (!primed || s.ended || !['done', 'waiting', 'failed'].includes(s.state) || now - s.at > 120e3) continue;
      const p = Secretary.owns(s) ? (Secretary.can() ? Secretary.home : null) : owner(s, index);
      if (p && !LeaderVoice.session(p, s)) Sound.claude(s.state, p);      // inside that building its leader calls instead (77-voice.js)
    }
    for (const k of [...lastState.keys()]) if (!keep.has(k)) lastState.delete(k);
    primed = true;
  }
  function sessionOf(d) {
    if (!d || d.app !== 'nullovation-city' || d.kind !== 'claude-session' || !d.session || typeof d.at !== 'number') return null;
    const str = v => (typeof v === 'string' ? v : '');
    /* A session that finished and then closed (its last reply kept, since a new prompt clears it) still shows its
       tick until you look: the finish is news either way. Closed in the middle of work, it shows nothing. */
    const state = str(d.state) === 'ended' && str(d.reply) ? 'done' : str(d.state) === 'background' ? 'working' : str(d.state);
    const bg = str(d.state) === 'background', until = bg && typeof d.until === 'number' ? d.until : d.at + LASTS.working;
    /* A turn Claude Code starts on its own (a background task's notice) arrives as a prompt in a tag; it is no ask. */
    /* nor is the line T3 puts over a message sent through its tools, which hooks from before SETUP 1 kept as the ask */
    const ask = /^\s*(<[a-z][\w-]*[\s>]|\[T3 Code: )/i.test(str(d.ask)) ? '' : str(d.ask);
    return { session: str(d.session), state, ended: str(d.state) === 'ended', at: d.at, since: typeof d.since === 'number' ? d.since : d.at,
      started: typeof d.started === 'number' ? d.started : 0,                // when the session began: an update written since is its (0.1.95)
      cwd: str(d.cwd), project: str(d.project), task: str(d.task), taskId: str(d.taskId).trim().slice(0, 60), ask, reply: str(d.reply), ...(bg ? { bg, until } : {}), entry: str(d.entry),
      thread: threadSlug(d.thread),                                          // the T3 thread it runs in, from the hooks since 0.2.10
      /* what a waiting session waits for (0.1.91): approval, question or form, from the hooks since then */
      ...(state === 'waiting' && /^(approval|question|form)$/.test(str(d.wait)) ? { wait: str(d.wait) } : {}),
      /* Claude's latest thought while it works (0.1.92, City as My Terminal, Round 1, T1), from the hooks since then */
      ...(state === 'working' && str(d.thought).trim() ? { thought: str(d.thought).trim().slice(0, 300), thoughtAt: typeof d.thoughtAt === 'number' ? d.thoughtAt : d.at } : {}) };
  }
  /* A background command that ran out of time without a word: the reply it ended on is Claude's last, so the session
     shows as finished from then on. */
  function expire(now = Date.now()) {
    for (const { s } of files.values()) if (s && s.bg && s.state === 'working' && now > s.until) s.state = 'done';
  }

  /* ---------- which project a session belongs to ---------- */
  /* One spelling for a local path: backslashes, lower case, no trailing slash. WSL's /mnt/c/... and Git Bash's
     /c/... become C:\... so a session started there still finds its project. */
  function pathKey(p) {
    let s = String(p || '').trim();
    if (!s) return '';
    let m;
    if ((m = s.match(/^\/mnt\/([a-z])(\/.*)?$/i)) || (m = s.match(/^\/([a-z])(\/.*)?$/i))) s = m[1] + ':' + (m[2] || '\\');
    s = s.replace(/\//g, '\\').toLowerCase();
    while (s.length > 3 && s.endsWith('\\')) s = s.slice(0, -1);
    return s;
  }
  function folderIndex() {
    const out = [];
    for (const p of DB.projects) {
      const pl = OpenInClaude.places(p);
      const roots = pl.folders.concat(pl.files.map(f => f.slice(0, f.lastIndexOf('\\'))));
      for (const r of roots) { const k = pathKey(r); if (k) out.push({ k, p }); }
    }
    return out;
  }
  function owner(s, index) {
    const c = pathKey(s.cwd);
    let best = null;
    if (c) for (const e of index) if ((c === e.k || c.startsWith(e.k.endsWith('\\') ? e.k : e.k + '\\')) && (!best || e.k.length > best.k.length)) best = e;
    if (best) return best.p;
    /* a session in an attack's copy of a folder (1.0.0), which no folder link holds: its thread's task's building, or
       the building of the attack whose merge thread it is */
    if (s.thread && typeof T3 !== 'undefined') {
      const k = T3.keepers(s.thread)[0] || T3.addedIn(s.thread)[0];
      if (k) return k.p;
      const a = T3.watchedAttacks().find(x => (x.merge && x.merge.thread === s.thread) || x.tasks.some(t => t.review && t.review.thread === s.thread));   // or a review's (1.0.24)
      const p = a && DB.projects.find(x => (x.attacks || []).some(y => attackRun(y, a.id)) || (((x.attackPlan || {}).asked || {}).one || {}).id === a.id);      // or whose leader reads for one of its own
      if (p) return p;
      const l = T3.looksSaid().find(x => x.thread === s.thread), q = l && Reviews.ownerOf(l.attack);       // or a review of it all, or one you asked for
      if (q) return q;
    }
    const name = s.project.trim().toLowerCase();
    return name ? DB.projects.find(p => p.name.trim().toLowerCase() === name) || null : null;
  }
  const live = (s, now) => s.bg && s.state === 'working' ? now <= s.until : LASTS[s.state] != null && now - s.at <= LASTS[s.state];
  /* Claude at work ends once T3 says its thread stopped (0.2.13, Leaders Main Box, Round 2, his note on Claude at work:
     "make sure it doesn't stay if claude is not working"). Stopped with Esc in T3, Claude Code tells the hooks nothing,
     so the session showed as working for up to 20 minutes. Now a session in T3 whose thread the watcher sees ends when
     the thread is neither working nor waiting, changed after Claude's last word, 20 seconds since: time for the hooks'
     own finish to come first. */
  const STOP_GRACE = 20e3;
  function stopped(p, s, now) {
    if (s.state !== 'working' || s.bg || typeof T3 === 'undefined' || !T3.sessionThread) return false;
    const w = p.desk ? T3.watchedThread(s.thread) : T3.sessionThread(p, s), st = w && T3.T3_STATE[w.status];
    if (!st || st === 'working' || st === 'waiting') return false;
    const at = w.updated || 0;
    return at > s.at && now - at > STOP_GRACE;
  }
  /* Groups the sessions by project. Returns whether anything a viewer sees changed. */
  let lastSig = '';
  const quiet = s => typeof Attack !== 'undefined' && Attack.quietTurn(s);    // in an attack, a turn that is nothing to hear of: the fix of what a review found, ended well
  function place() {
    const now = Date.now(), index = folderIndex(), next = new Map(), lost = [], desk = [];
    expire(now);
    lastHeard = 0;
    for (const { s } of files.values()) {
      if (!s) continue;
      lastHeard = Math.max(lastHeard, s.at);
      if (Secretary.owns(s)) { if (live(s, now) && !stopped(Secretary.home, s, now)) desk.push(s); continue; }      // the secretary's: no building's, and only its own panel shows it
      const p = owner(s, index);
      if (!p && typeof Cafe !== 'undefined' && Cafe.owns(s)) continue;       // Claude writing the cafe's talk: no building's, and nothing is said of it
      if (!p) { if (now - s.at <= LASTS.done) lost.push(s); continue; }
      if (!live(s, now) || stopped(p, s, now) || quiet(s)) continue;
      if (!next.has(p.id)) next.set(p.id, []);
      next.get(p.id).push(s);
    }
    byProject = next; unplaced = lost.sort((a, b) => b.at - a.at); hers = desk;
    const sig = [...next, [Secretary.ID, desk]].map(([id, ss]) => id + ':' + ss.map(s => s.session + s.state + s.at + (isSeen(s) ? 's' : '')).join(',')).join(';') + '|' + lost.map(s => s.session + s.at).join(',');
    const moved = sig !== lastSig;
    lastSig = sig;
    return moved;
  }
  const isSeen = s => (s.state === 'done' || s.state === 'failed') && seen[s.session] >= s.at;

  /* What a building shows: the session that matters most, and how many share its state. With all, finished
     sessions you have already seen count too (the status card shows them; the map does not). */
  function statusOf(p, all = false) {
    const ss = (byProject.get(p.id) || []).filter(s => all || !isSeen(s));
    if (!ss.length) return null;
    const top = Math.max(...ss.map(s => RANK[s.state] || 0));
    const same = ss.filter(s => (RANK[s.state] || 0) === top).sort((a, b) => b.at - a.at);
    return { state: same[0].state, count: same.length, session: same[0], sessions: ss };
  }
  /* What the map's bubbles show, a bubble for each (1.0.19): how many sessions work, wait for you, finished and
     stopped, the finished and stopped only until you look. Claude's changes that ask first wait for you like a session
     asking a question. */
  function mapStatus(p) {
    const n = { working: 0, waiting: typeof ClaudeInbox !== 'undefined' ? ClaudeInbox.count(p) : 0, done: 0, failed: 0 };
    for (const s of byProject.get(p.id) || []) if (!isSeen(s)) n[s.state]++;
    return n;
  }
  /* Looking at a building's status card counts as seeing what Claude Code finished there. */
  function markSeen(id) {
    let any = false;
    for (const s of byProject.get(id) || []) if ((s.state === 'done' || s.state === 'failed') && !(seen[s.session] >= s.at)) { seen[s.session] = s.at; any = true; }
    if (!any) return;
    const keep = new Set([...files.values()].filter(f => f.s).map(f => f.s.session));
    for (const k of Object.keys(seen)) if (!keep.has(k)) delete seen[k];
    try { localStorage.setItem(SEEN_KEY, JSON.stringify(seen)); } catch (e) { /* this visit only */ }
    place();
    MapView.invalidate();
    title();
  }

  /* A finish wrote "Claude Code finished: <task>" in Activity from 0.1.37 to 0.1.68. Claude writes nothing there since
     0.1.69 but a wizard round it attaches (Leader Bubbles, Round 2, C2: "I don't want Claude to add to activity anymore
     for now"); the lines already written stay. */

  /* The tab's title: '(2) Nullovation City' while sessions wait for you, finished or stopped unseen, or Claude's
     changes ask first, so it shows from another tab. */
  const TITLE = document.title || 'Nullovation City';
  function waitingCount() {
    let n = 0;
    for (const p of DB.projects) { const ss = (byProject.get(p.id) || []).filter(s => !isSeen(s)); n += ss.filter(s => s.state === 'waiting' || s.state === 'done' || s.state === 'failed').length; }
    return n + (typeof ClaudeInbox !== 'undefined' ? ClaudeInbox.total() : 0) + Secretary.waiting();
  }
  function title() {
    const n = waitingCount(), t = n ? '(' + n + ') ' + TITLE : TITLE;
    if (document.title !== t) document.title = t;
  }

  /* What a line names a session by (0.1.95): the task a city copy started it on, or its latest prompt when that is a
     task's title here; else, since 0.1.97, its T3 thread's title as T3 lists it, once the watcher sees the thread
     (Check T3, Round 1, F3: "show the conversation title"); else the prompt. A title or a prompt is in quotes, cut
     short, since it is not a task ("Claude handed he is the main voice... back to you" read as nonsense). */
  const ASK_MAX = 48;
  const quoted = s => '“' + cutWord(s, ASK_MAX) + '”';     // cut at a word since 1.0.15 (Talk Without a Task, Round 2)
  function what(p, s) {
    if (!s) return 'a task';
    if (s.task) { const own = s.taskId && p ? findTask(p, { id: s.taskId }) : null; return own ? own.text : s.task; }   // as it is named now, when its copy gave its id
    const ask = String(s.ask || '').replace(/\s+/g, ' ').trim();
    const t = ask && p && findTask(p, { name: ask });
    if (t) return t.text;
    /* its thread's title, the thread it was paired with too once the watcher no longer lists it, so its name stays */
    const w = p && typeof T3 !== 'undefined' ? T3.sessionThread(p, s) || T3.pairedOf(s) : null, title = w && w.title ? String(w.title).replace(/\s+/g, ' ').trim() : '';
    /* a talk sent from the leader card is named by its question (Talk Without a Task, 1.0.15) */
    const tk = typeof T3 !== 'undefined' ? T3.talkOf((w && w.id) || s.thread) : null;
    if (tk && tk.ask) return quoted(tk.ask);
    if (title) return quoted(title);
    return ask ? quoted(ask) : 'a task';
  }
  /* The open task a city copy started, in this project: by the id its copy gave, which the hooks keep as taskId, else by
     its title as the copy had it (findTask), so a task renamed while Claude works on it is still its task. */
  function taskOf(p, s) {
    if (!s || !s.task) return null;
    const byId = s.taskId ? p.todos.find(t => t.id === s.taskId) : null;
    if (byId) return isOpenTask(byId) ? byId : null;
    if (s.project && s.project.trim().toLowerCase() !== p.name.trim().toLowerCase()) return null;
    return findTask(p, { name: s.task }, 'open');
  }
  /* The session at work on a task, for its row in All tasks (All Tasks, Round 4, C1, "Claude at work on its row": Now):
     one a city copy started on it (taskOf), or one in a T3 thread the task keeps, named by its hooks or paired by the
     watcher; the most pressing, as the building's bubble picks it: waiting, working, stopped, handed back. A finish
     counts for its 12 hours, seen or not, as the status card shows it. */
  function onTask(p, t) {
    const ss = (byProject.get(p.id) || []).filter(s => RANK[s.state] && isOn(p, s, t));
    ss.sort((a, b) => RANK[b.state] - RANK[a.state] || b.at - a.at);
    return ss[0] || null;
  }
  /* Whether a session is on a task: one a city copy started on it, or one in a T3 thread the task keeps. */
  function isOn(p, s, t) {
    if (!s || !t) return false;
    if (taskOf(p, s) === t) return true;
    const kept = new Set((Array.isArray(t.threads) ? t.threads : []).filter(x => x && x.id && !isOrigin(x)).map(x => x.id));   // never the one that only added it
    if (!kept.size) return false;
    if (s.thread) return kept.has(s.thread);
    const w = typeof T3 !== 'undefined' ? T3.sessionThread(p, s) : null;
    return !!w && kept.has(w.id);
  }
  /* Ticks it off as a tick in the project view does: done now (a repeat on to its next date), work for urgency, a
     line in Activity. Its toast is the building's leader's (0.1.63, Open in Claude Panel, D1), plain with no leader. */
  function tick(p, t) {
    const was = tickTask(p, t), lead = typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null;
    window.changed(p);
    if (t.repeat) repeatToast(p, t, was, lead);
    else { const idea = Reviews.tickSaid(p, t); toast(idea ? idea.text : 'Ticked off: ' + t.text + '.', '', null, { lead: idea ? idea.lead : lead }); }      // one a review suggested, by who suggested it
  }

  /* What its leader says of Claude's sessions on the building, in the status card (Leader UX, B3, 0.1.59), for as long
     as the card showed them before: one page a session, the most pressing first (at most four until 1.0.45, so with more a task at work could be missing). A finish offers Tick it
     for the open task a city copy started from, once per task, with the start of Claude's reply; when an update reports
     on the finish, News says it as one report, with Tick it only if Claude asks to tick the task off (0.1.68, B3). */
  function voice(p) {
    const st = statusOf(p, true);
    if (!st) return [];
    const ticked = new Set(), out = [];
    const ss = [...st.sessions].sort((a, b) => (RANK[b.state] || 0) - (RANK[a.state] || 0) || b.at - a.at);
    for (const s of ss) {
      const task = what(p, s);
      const moment = { working: 'working', waiting: 'waiting', done: 'finished', failed: 'failed' }[s.state];
      if (!moment) continue;
      let t = s.state === 'done' ? taskOf(p, s) : null;
      if (t && ticked.has(t.id)) t = null;
      if (t) ticked.add(t.id);
      /* a stretch of work that began on a message the city sent into the task's T3 thread: Claude took it (L3, card
         only) */
      const tk = s.state === 'working' ? taskOf(p, s) : null, th = tk && typeof T3 !== 'undefined' ? T3.latest(tk) : null;
      const took = !!th && s.since >= th.last - 5e3 && s.since - th.last <= 10 * 60e3;
      const v = { task, ago: relAgo(s.since), ...(s.wait ? { wait: s.wait } : {}), ...(took ? { took: true } : {}) };
      out.push({ s, moment, v, text: leaderSay(moment, v), reply: s.state === 'done' ? s.reply : '', tick: t });
    }
    return out;
  }

  /* ---------- the city for Claude: city/summary.json, the city without its art ---------- */
  /* Everything Claude needs to name projects and tasks exactly and to see what is next: about a tenth of the data
     file, which is mostly building art. Rewritten a moment after every change, by the tab that writes the data file.
     An open task and a repeat that waits carry their id, which Claude sends back as taskId (findTask). */
  function citySummary(now = Date.now()) {
    const iso = ts => (ts ? new Date(ts).toISOString().slice(0, 10) : null);
    /* a note: who wrote it, and for one of Claude's, its kind and when it was last brought up to date (0.1.71) */
    const summaryNote = n => ({ title: n.title || '', text: Pictures.forClaude(n.text), written: iso(n.at), ...(byClaude(n) ? { by: 'Claude', ...(n.kind ? { kind: n.kind } : {}), ...(n.updatedAt ? { updated: iso(n.updatedAt) } : {}) } : {}) });
    return { app: 'nullovation-city', kind: 'city-summary', version: 1, written: new Date(now).toISOString(),
      about: 'Nullovation City, Abdurrahman\'s project tracker, rewrites this file on every change. Each project is a building. '
        + 'To change the city, write a change file into the inbox folder beside this one, as the nullovation-city skill says.',
      leaders: DB.leaders.map(l => ({ name: leaderName(l), role: l.role || '', projects: leaderProjects(l).map(p => p.name), ...(positionsOf(l).length ? { positions: positionsOf(l).map(id => positionOf(id).name) } : {}) })),
      projects: DB.projects.map(p => {
        const u = urgencyOf(p, now), pl = OpenInClaude.places(p), next = nextTask(p);
        const l = leaderOf(p);
        return { name: p.name, description: p.description || '', deadline: p.deadline || null, folders: pl.folders,
          leader: l ? { name: leaderName(l), role: l.role || '' } : null,                                     // who leads it (0.1.51, L3)
          urgency: { system: urgencyName(p), state: u.color || 'calm', reasons: u.reasons, ...(asleep(p, now) ? { asleep: sleepUntil(p) } : {}) },
          next: next ? next.text : null,
          milestones: groupsOf(p).filter(g => !(g.ms && milestoneArchived(p, g.ms))).map(g => ({ name: g.ms ? g.ms.name : 'No milestone',   // the archive stays out (A3)
            open: g.todos.filter(t => isOpenTask(t, now)).map(t => ({ id: t.id, task: t.text, description: Pictures.forClaude(t.description), due: t.due || null, ...(t.repeat ? { repeat: repeatText(t.repeat) } : {}), ...(t.shift ? { shift: shiftName(t.shift) } : {}),
              ...(t.round ? { round: { title: t.round.title, kind: isBrainstorm(t.round) ? 'brainstorm' : 'round', file: ROUNDS_DIR + '/' + t.round.file, state: roundWords(roundState(t)) } } : {}),   // its wizard round (0.1.55)
              ...(needsMock(t) ? { needsMock: true } : {}),                                                            // marked Needs a mock
              ...(needsRound(t) ? { needsRound: true } : {}),                                                          // marked Needs a round (0.3.25)
              ...(t.notes && t.notes.length ? { notes: t.notes.map(summaryNote) } : {}) })),   // its notes, Claude's status, plan and decisions among them (0.1.71)
            ...(g.todos.some(t => isWaiting(t, now)) ? { waiting: g.todos.filter(t => isWaiting(t, now)).map(t => ({ id: t.id, task: t.text, repeat: repeatText(t.repeat), back: t.due, ...(isSchedule(t) ? { copies: true } : {}) })) } : {}),
            done: g.todos.filter(t => t.done && !t.archived).map(t => t.text) })),
          notes: p.notes.map(summaryNote),
          links: p.links.map(l => ({ label: l.label || suggestLabel(l.url), url: l.url })) };
      }) };
  }
  /* The archive for a meeting at the cafe: city/archive.json, every task the summary leaves out (A3), so the leaders do
     not suggest again what was finished weeks ago. By project and milestone, the newest first, each with the start of its
     description, and the copies of a repeating task once. In a file of its own: only a meeting reads it. */
  const GIST = 200;
  function cityArchive() {
    return { app: 'nullovation-city', kind: 'city-archive', version: 1,
      about: 'The tasks finished and put in the archive, which summary.json beside this file leaves out. None of them is to be done.',
      projects: DB.projects.map(p => {
        const had = new Set(), once = t => { const k = t.text.trim().toLowerCase(); return !had.has(k) && !!had.add(k); };
        return { name: p.name, milestones: archiveGroups(p).map(g => ({ name: g.ms ? g.ms.name : 'No milestone',
          done: g.tasks.filter(once).map(t => { const gist = cutWord(Pictures.without(t.description), GIST); return { task: t.text, ...(gist ? { description: gist } : {}), ...(t.doneAt ? { ticked: ymd(t.doneAt) } : {}) }; }) })).filter(m => m.done.length) };
      }).filter(p => p.milestones.length) };
  }
  async function writeFile(path, text) {
    let d = dir;
    const parts = path.split('/');
    for (const part of parts.slice(0, -1)) d = await d.getDirectoryHandle(part, { create: true });
    const w = await (await d.getFileHandle(parts[parts.length - 1], { create: true })).createWritable();
    await w.write(text); await w.close();
  }
  /* A file's text in the folder, or null when it is not there; and taking one out (0.1.87, T3's sends and answers). */
  async function readFile(path) {
    if (!dir) return null;
    let d = dir;
    const parts = path.split('/');
    try {
      for (const part of parts.slice(0, -1)) d = await d.getDirectoryHandle(part);
      return await (await (await d.getFileHandle(parts[parts.length - 1])).getFile()).text();
    } catch (e) { return null; }
  }
  /* A file as it is, or null: a review's picture, in the Attack panel's report (1.0.24). */
  async function fileAt(path) {
    if (!dir) return null;
    const parts = path.split('/');
    try {
      let d = dir;
      for (const part of parts.slice(0, -1)) d = await d.getDirectoryHandle(part);
      return await (await d.getFileHandle(parts[parts.length - 1])).getFile();
    } catch (e) { return null; }
  }
  async function removeFile(path) {
    let d = dir;
    const parts = path.split('/');
    for (const part of parts.slice(0, -1)) d = await d.getDirectoryHandle(part);
    await d.removeEntry(parts[parts.length - 1]);
  }
  async function writeIn(path, text) {
    if (state !== 'on' || !dir || !canWrite) { const e = new Error('The Claude folder is not connected'); e.name = 'NotAllowedError'; throw e; }
    await writeFile(path, text);
  }
  let writing = false;
  async function writeSummary() {
    if (state !== 'on' || !dir || !canWrite || writing) return false;
    if (typeof DataFile !== 'undefined' && !DataFile.isWriter()) return false;      // one tab writes, as for the data file
    writing = true;
    try {
      await writeFile('city/summary.json', JSON.stringify(citySummary(), null, 1));
      if (typeof Cafe !== 'undefined' && Cafe.built()) {
        await writeFile('city/cafe.json', JSON.stringify(Cafe.context(), null, 1));   // what Claude reads before it writes the cafe's talk
        await writeFile('city/archive.json', JSON.stringify(cityArchive(), null, 1));   // and before a meeting
      }
      summaryAt = Date.now(); summaryErr = '';
    } catch (e) {
      const n = e && e.name;
      if (n === 'NotAllowedError' || n === 'SecurityError') canWrite = false;
      summaryErr = n || 'Error';
    }
    writing = false;
    if (shown()) render();
    return !!summaryAt;
  }
  const cityChanged = debounce(() => writeSummary(), 1500);

  /* ---------- Settings, Links ---------- */
  const shown = () => { const b = $('#claudeBox'); return !!(b && b.offsetParent); };
  function redraw() {
    render();
    title();
    if (typeof Setups !== 'undefined') Setups.check();   // an old setup of its hooks, or one just run
    if (typeof News !== 'undefined') News.claude();      // Claude waiting, stopped, finished or asking first: its leader's news
    if (typeof MapView !== 'undefined') MapView.invalidate();
    if (typeof Bubble !== 'undefined') Bubble.refresh();
    if (typeof Leaders !== 'undefined') Leaders.redrawCard();   // the leader card says Claude at work too (0.1.69)
    /* a task's T3 mark and row, which move while Claude works on it, from the hooks when no watcher runs (0.2.9) */
    if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshThreads();
    if (typeof AllTasks !== 'undefined') AllTasks.refresh();
    if (typeof Attack !== 'undefined') Attack.refresh();   // the Attack panel's leader, with Claude's latest thought (1.0.14)
  }
  /* The number of the Claude Code setup that runs on this PC (Setups): the last word in the folder, from a session or
     from the setup itself as it ran; 0 from hooks that say none, null while nothing was heard. */
  function setupHere() {
    const last = [...files.values()].map(f => f.setup).filter(Boolean).sort((a, b) => b.at - a.at)[0];
    return state === 'on' && last ? last.n : null;
  }
  function render() {
    const box = $('#claudeBox');
    if (box) {
      const name = dir ? dir.name : '', kids = [];
      if (state === 'unsupported') kids.push(h('p', { class: 'save-status' }, 'Claude Code bubbles work in Chrome and Edge.'));
      else if (state === 'off') {
        kids.push(h('button', { id: 'btnClaudeConnect', class: 'btn btn-small', type: 'button', onclick: choose }, 'Connect the Claude folder'));
        kids.push(h('p', { class: 'save-status' }, 'Pick the folder you picked when the setup ran. The setup puts its path on your clipboard.'));
      } else if (state === 'on') {
        kids.push(h('p', { class: 'save-status file-on' }, 'Watching this folder:'));
        kids.push(h('p', { class: 'file-path', dir: 'ltr' }, h('span', { class: 'fp-name' }, name)));
        /* A folder the setup never wrote to: the hooks write somewhere else, so nothing would ever show. */
        if (!marked && !files.size) kids.push(h('p', { id: 'claudeUnmarked', class: 'save-status bad' },
          'Claude Code does not write to this folder: the setup never ran for it. Double-click the setup again and pick ', h('b', { dir: 'auto' }, name), '.'));
        const ss = [...files.values()].map(f => f.s).filter(Boolean), now = Date.now();
        const count = st => ss.filter(s => s.state === st && live(s, now)).length;
        const bits = [count('working') && count('working') + ' working', count('waiting') && count('waiting') + ' waiting for you'].filter(Boolean);
        kids.push(h('p', { class: 'save-status' },
          lastHeard ? 'Last heard from Claude Code ' + relAgo(lastHeard) + '.' + (bits.length ? ' Now: ' + bits.join(', ') + '.' : '') + ' '
            : 'Nothing from Claude Code yet. Once the setup has run, send Claude Code a prompt. ',
          h('button', { class: 'linkish', type: 'button', onclick: stop }, 'Stop')));
        if (!canWrite) kids.push(h('p', { id: 'claudeWrite', class: 'save-status' }, 'So Claude can read the city, let the city write in this folder too. ',
          h('button', { class: 'linkish', type: 'button', onclick: allowWrite }, 'Let it write')));
        else kids.push(h('p', { class: 'save-status' }, summaryAt ? 'Claude can read the city: written ' + relAgo(summaryAt) + '.' : summaryErr ? 'The city could not write here (' + summaryErr + ').' : 'Claude can read the city once it is written.'));
        if (unplaced.length) {
          kids.push(h('p', { class: 'save-status' }, 'Not on a building: add the folder as a link in its project.'));
          kids.push(h('ul', { class: 'claude-lost' }, unplaced.slice(0, 3).map(s => h('li', { dir: 'ltr', title: s.cwd }, s.cwd || '(no folder)'))));
        }
      } else if (state === 'paused') {
        kids.push(h('button', { class: 'btn btn-small', type: 'button', onclick: allow }, 'Allow Claude Code bubbles'));
        kids.push(h('p', { class: 'save-status' }, 'Reading ', h('b', { dir: 'auto' }, name), ' is paused until you allow it. ', h('button', { class: 'linkish', type: 'button', onclick: stop }, 'Stop')));
      } else {
        kids.push(h('button', { class: 'btn btn-small', type: 'button', onclick: choose }, 'Pick the Claude folder again'));
        kids.push(h('p', { class: 'save-status bad' }, 'The Claude folder ', h('b', { dir: 'auto' }, name), ' could not be read: it was moved, renamed, or deleted.'));
      }
      box.replaceChildren(...kids);
    }
    /* Paused or failed shows under the logo too, with its fix, like the data file and the backups. */
    const alertEl = $('#claudeAlert');
    if (alertEl) {
      const name = dir ? dir.name : '';
      if (state === 'paused') alertEl.replaceChildren(h('span', null, 'Claude Code bubbles are paused. '), h('button', { class: 'linkish', type: 'button', onclick: allow }, 'Allow them'));
      else if (state === 'failed') alertEl.replaceChildren(h('span', null, 'The Claude folder ', h('b', { dir: 'auto' }, name), ' could not be read. '), h('button', { class: 'linkish', type: 'button', onclick: choose }, 'Pick it again'));
      else if (state === 'on' && !canWrite) alertEl.replaceChildren(h('span', null, 'Claude cannot read the city until it may write in ', h('b', { dir: 'auto' }, name), '. '), h('button', { class: 'linkish', type: 'button', onclick: allowWrite }, 'Let it write'));
      alertEl.hidden = !(state === 'paused' || state === 'failed' || (state === 'on' && !canWrite));
    }
  }
  document.addEventListener('visibilitychange', () => { if (!document.hidden && state === 'on') poll(); });

  /* The sessions placed again, when the T3 watcher says something new (0.2.13): a thread that stopped ends its work. */
  const replace = () => { if (place()) redraw(); };
  return { init, title, hers: () => hers, poll, pollNow, render, redraw, replace, setupHere, folderName: () => (state === 'on' && dir ? dir.name : ''), statusOf, mapStatus, voice, tick, working: () => [...byProject.values()].some(ss => ss.some(s => s.state === 'working')), sessionsOf: p => byProject.get(p.id) || [], isSeen, markSeen, pathKey, folderIndex, folderOwner: (cwd, index = folderIndex()) => owner({ cwd, thread: '', project: '' }, index), taskOf, onTask, isOn, what, cityChanged, citySummary, cityArchive, writeSummary, waitingCount,
    firstWord, blind, canWrite: () => canWrite, folder: () => (state === 'on' && canWrite ? dir : null), state: () => state,
    read: readFile, file: fileAt, write: writeIn, remove: removeFile,
    sessions: () => [...files.values()].map(f => f.s).filter(Boolean), unplaced: () => unplaced, LASTS };
})();
