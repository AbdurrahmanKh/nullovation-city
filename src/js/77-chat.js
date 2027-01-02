/* ---------- The leader's panel: a building's conversations, whole (The Leader's Terminal, Rounds 1 and 2) ----------
   His task "Build a large panel to talk to a building's leader, like a terminal" in Nullovation City Hall, UX
   improvements: "A large panel to talk to the leader, like a terminal of my own for that project. It shows a whole
   conversation, my messages and Claude's from the start with the newest at the bottom, and a box to answer in. What
   Claude did in between, its commands and file changes, stays in T3." And: "writing to the leader should feel like a
   telegram or whats app message."
   - One panel in two sizes, the same in each: inside a building, across its whole width and always the same height
     (Round 2, M1, 1), and large over the city, 80% of the window and at most 1,200 px (2). Read, a leader at work at the
     head of News, the T3 mark on a task's row, a thread in a task's panel and an attack's conversations open it large
     (Round 1, O1); so does Shift and the key left of 1, which closes it too (X1; the key alone is the secretary's since
     The Secretary, Round 1, A2). Esc, its x or a click outside closes it, what is typed kept.
   - The secretary's side panel (79-secretary.js) is the same messages and box, a third size: she stands for a building
     here (homeOf), and what is hers is in her desk, p.desk: her conversations, what she made, whom she names, her words.
   - Down its side a row for each conversation the building has going (P1, Round 2, A1), under Needs you, Working and
     News, the building's own news a row each with its leader's words in it; an x on a row closes it (C1, 9 and 11), none
     on what waits on you. New talk starts one with no task.
   - The messages (M1, 3): yours at the right with their marks (M2, 12: T3 and the city say them, nothing is asked of
     Claude for it), Claude's at the left; the first words after a message of yours show, the rest of its notes fold to a
     line (Round 1, C1, Round 2, A2), and so do a task's copy and what the city sent for you. What Claude added shows where
     it came, as a file does in a chat, with Delete (M1, 5). Claude's thought is the last message, as if it types (13).
   - What waits on you is the last thing over the box, with its buttons (4): a question and its choices, an OK, Tick it,
     Commit and push, a round. An OK can only be given in T3's own window.
   - The box: Enter sends, Shift+Enter a new line. Sent while Claude works it steers it; Queue, behind the three dots,
     waits for its turn to end, and so do the hours it can go at (Send Later, 76-later.js); with nothing typed Send is Stop (14). Under it the model and effort, for a going
     conversation too (15). T3 closed: still to read, and what you write waits with a red mark and Send it (20).
   - On the map the status card and the leader's bubble are a small view of the same (16): Claude's last message, a click
     opening it large, what needs you, and the box.
   The whole conversations come from the T3 watcher (67-t3.js, chatOf); the pages, what each waits for and the
   building's news from the leaders' news (77-news.js). Kept in this browser: what you wrote until T3 has it, your
   answers to Claude's questions, which T3 shows nowhere among the messages, and the building last talked to. */
const Chat = (() => {
  const MIN = 60e3, BY_THE_END = 40;
  const K = { atk: '#FFC94D', you: '#FF4D5E', work: '#FF8B6B', news: '#A39BBD', wizard: '#74C997' };
  const GROUPS = [['atk', 'Attack'], ['you', 'Needs you'], ['work', 'Working'], ['news', 'News']];
  const REC = /\s*\(recommended\)\s*$/i;                    // how Claude's questions mark the choice they recommend
  const FOLD_KEY = 'nullovation-city:attackFold';
  let folded = (() => { try { return localStorage.getItem(FOLD_KEY) === '1'; } catch (e) { return false; } })();      // the Attack section, as you left it
  const born = Date.now();
  const when = at => { const n = daysBetween(at, Date.now()); return n <= 0 ? fmtTime(at) : n < 7 ? new Date(at).toLocaleDateString('en-GB', { weekday: 'short' }) : fmtDate(at); };
  const dayName = at => { const n = daysBetween(at, Date.now()); return n <= 0 ? 'Today' : n === 1 ? 'Yesterday' : new Date(at).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }); };
  const forMin = at => { const m = Math.max(0, Math.floor((Date.now() - at) / MIN)); return m < 1 ? 'just now' : m < 60 ? m + ' min' : Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + m % 60 + ' min' : ''); };
  const norm = s => String(s || '').replace(/\s+/g, ' ').trim();
  /* A building, or the secretary, who stands for one here (79-secretary.js). */
  const homeOf = id => getProject(id) || (id === Secretary.ID ? Secretary.home : null);
  const folderOf = p => (p.desk ? p.desk.folder() : OpenInClaude.folderFor(p));
  const firstName = p => String(News.speakerOf(p).name || '').trim().split(/\s+/)[0] || 'the leader';
  const rtl = s => /^[^A-Za-z]*[\u0591-\u08FF]/.test(String(s || ''));
  /* Whether conversations show here: T3 in use, and the Claude folder to read them from and send through, so never on a
     phone. */
  const can = () => typeof T3 !== 'undefined' && T3.tiles() !== 'claude' && !T3.why();

  /* ---------- what you wrote, until T3 has it, and your answers ---------- */
  /* Each is { id, pid, thread, kind: say, talk or answer, text, files, at, st }: st is its mark, clock on its way, one T3 has it,
     bad not sent, with why. T3's own copy takes its place once the conversation holds it. An answer keeps its question,
     and stays, since T3 shows it nowhere among the messages. */
  const SENT_KEY = 'nullovation-city:chatSent', SENT_KEEP = 21 * 864e5, SAID_KEEP = 864e5, SENT_MAX = 200;
  let sent = [];
  function readSent() {
    try {
      const v = JSON.parse(localStorage.getItem(SENT_KEY) || '[]'), now = Date.now();
      return (Array.isArray(v) ? v : []).filter(e => e && typeof e.id === 'string' && typeof e.at === 'number' && ['say', 'talk', 'answer'].includes(e.kind) && now - e.at < (e.kind === 'answer' || e.st === 'bad' ? SENT_KEEP : SAID_KEEP));
    } catch (e) { return sent; }
  }
  function editSent(fn) {
    sent = readSent();
    fn();
    try { if (sent.length) localStorage.setItem(SENT_KEY, JSON.stringify(sent.slice(-SENT_MAX))); else localStorage.removeItem(SENT_KEY); } catch (e) { /* kept while the page stays open */ }
  }
  /* A message on its way as the page went: nobody heard what became of it. */
  editSent(() => { sent = sent.map(e => (e.st === 'clock' ? { ...e, st: 'bad', why: 'The city was closed before T3 answered. Look in T3 before you send it again.' } : e)); });
  window.addEventListener('storage', e => { if (e.key === SENT_KEY) { sent = readSent(); refresh(); } });
  const answered = request => !!request && sent.some(e => e.kind === 'answer' && e.request === request && e.st !== 'bad');
  const entry = id => sent.find(e => e.id === id) || null;

  /* ---------- a building's conversations ---------- */
  const at = new Map();                                      // a building: the conversation in view there, 'new' for a new talk
  const kept = new Map();                                    // a building: conversations opened here by their thread, or stopped here, which no page of news holds
  const last = new Map();                                    // a building: its rows as last drawn, for which comes next once one goes
  const picks = new Map();                                   // a question of Claude's: what is picked so far, before it is sent
  const pickFiles = new Map();                               // and the files that go with those answers, each with its question
  const drafts = new Map();                                  // a conversation: what is typed in its box, while the page stays open
  const picked = new Map();                                  // a thread: the model and effort asked for it, until T3 has them
  const stopping = new Map();                                // a thread: when Stop was pressed, until its turn is over
  const opened = new Set();                                  // the folded lines and long messages opened
  let actedAt = 0;                                           // when a button that can end a conversation was last pressed
  const ACTED = 4000;

  function keepHere(pid, th, t = null, began = 0) {
    if (pid === Secretary.ID) { Secretary.keep(th); return; }
    const l = (kept.get(pid) || []).filter(x => x.th.id !== th.id);
    kept.set(pid, [...l, { th: { id: th.id, env: th.env || '', title: th.title || '' }, tid: t ? t.id : '', began }]);
  }
  /* Each page of Claude's news is a conversation, those in one thread one row; the building's own news is a row each. */
  function convs(p) {
    const out = [], by = new Map();
    const add = (key, th) => {
      let c = by.get(key);
      if (!c) { c = { key, pid: p.id, th, pages: [], kept: null, talk0: null, news: null }; by.set(key, c); out.push(c); } else if (!c.th && th) c.th = th;
      return c;
    };
    for (const pg of p.desk ? [] : News.pagesFor(p)) {
      if (!News.isClaudes(pg)) { const c = add('n:' + pg.gk, null); c.news = pg; c.pages.push(pg); continue; }
      const go = pg.go(), th = go && go.th && go.th.id ? go.th : null;
      add(th ? 't:' + th.id : 'g:' + pg.gk, th).pages.push(pg);
    }
    for (const e of sent) if (e.kind === 'talk' && !e.thread && e.pid === p.id) add('x:' + e.id, null).talk0 = e;   // a new talk T3 has not started yet
    for (const x of p.desk ? p.desk.talks() : kept.get(p.id) || []) add(x.own ? 'o:' + x.id : 't:' + x.th.id, x.own ? null : x.th).kept = x;
    for (const x of SendLater.of(p.id)) {                    // a message that waits for its hour: on its conversation's row, or a row of its own for a new talk
      const c = x.thread ? add('t:' + x.thread, T3.threadById(x.thread) || { id: x.thread, env: '', title: x.title }) : add('l:' + x.id, null);
      if (x.thread) (c.later = c.later || []).push(x); else c.alone = x;
    }
    return out.map(c => tell(p, c));
  }
  /* Where a conversation stands: as T3 says it, its own file before the watcher's next look, else as Claude's hooks do. */
  function tell(p, c) {
    if (c.alone) return waiting(p, c, c.alone);
    if (isOwn(c)) return Object.assign(c, nothing(), p.desk.says(c));
    const id = c.th ? c.th.id : '', conv = c.pages.map(pg => pg.conv).find(Boolean) || null;
    c.doc = id ? T3.chatOf(id) : null;
    c.w = id ? T3.watchedThread(id) : null;
    c.conv = conv; c.s = conv ? conv.s || null : p.desk && id ? p.desk.session(id) : null;
    c.lone = !id && !c.s && !c.talk0 && !c.news;             // an update whose conversation the city does not know, as from a chat elsewhere
    c.task = c.pages.map(pg => pg.t).find(Boolean) || (c.kept && c.kept.tid ? p.todos.find(t => t.id === c.kept.tid) : null) || (c.later ? p.todos.find(t => c.later.some(x => x.tid === t.id)) : null) || null;
    c.talk = id && !c.task ? T3.talkOf(id) : null;
    const st = c.w ? T3.T3_STATE[c.w.status] || '' : '', hook = c.s ? c.s.state : '';
    const req = c.w && c.w.status === 'waiting' && c.w.asks && c.w.asks[0] && Array.isArray(c.w.asks[0].questions) && c.w.asks[0].questions.length ? c.w.asks[0] : null;
    c.ask = req && !answered(req.request) ? req : null;
    c.approval = !!c.w && c.w.status === 'waiting' && !!c.w.approval;
    c.helpers = c.w && c.doc ? c.doc.helpers : [];           // none while T3 is closed: its file only says who was at work then
    c.bg = c.w ? st === 'working' && !!c.w.bgWait : hook === 'working' && !!c.s.bg;
    const busy = c.w ? st === 'working' || !!req || (hook === 'working' && c.s.since > (c.w.updated || 0)) : hook === 'working';
    /* what T3 took from you a moment ago, with no word from it since: Claude starts on it before the watcher's next look */
    const word = Math.max(c.w ? c.w.updated || 0 : 0, c.doc ? c.doc.updated || 0 : 0), took = id && !busy ? sent.find(e => e.thread === id && e.st === 'one' && !e.queued && e.at > word && Date.now() - e.at < 2 * MIN) || (c.kept && c.kept.began > word && Date.now() - c.kept.began < 2 * MIN ? { at: c.kept.began } : null) : null;      // or a task just sent from here
    c.run = !c.bg && !c.ask && !c.approval && (busy || !!took);
    c.hookAsks = !c.ask && !c.approval && !c.run && !c.bg && !req && !!conv && conv.moment === 'waiting' && conv.type !== 'news' && (!c.w || c.w.status === 'waiting');
    c.failed = !c.run && !c.bg && (st === 'failed' || (!c.w && !!conv && conv.moment === 'failed'));
    c.end = !c.run && !c.bg && c.doc && c.doc.stopped ? c.doc.stopped : null;       // why T3 says its turn stopped
    c.cut = !!c.w && (c.w.status === 'interrupted' || c.w.status === 'cancelled');
    c.halted = c.failed && (c.end ? /^You stopped it/.test(c.end.why) : c.cut && stopping.has(id));      // by you, here or in T3
    const kinds = c.pages.map(News.kindOf), unsent = c.talk0 && c.talk0.st === 'bad';
    /* it has something to answer, to OK or to send, with the button for it: only then its row has no x. One that merely
       says it needs you (it stopped on an error, a round with no T3 conversation to go back to) can be closed */
    c.waits = !!(c.ask || c.approval || c.hookAsks || unsent || c.pages.some(pg => pg.ask));
    /* only rounds wait on it: its x leaves them for later, as Later does (Stuck Rounds, Round 1, M1, 2) */
    const asks = c.waits && !c.ask && !c.approval && !c.hookAsks && !unsent ? subs(c).filter(x => x.ask) : [];
    c.rounds = asks.length && asks.every(x => x.moment === 'round' && News.canLeave(x.t)) ? asks.map(x => x.t) : [];
    c.kind = c.ask || c.approval || c.hookAsks || unsent || (kinds.includes('you') && !c.halted) ? 'you' : c.run || c.bg || c.talk0 || (!c.w && kinds.includes('work')) ? 'work' : 'news';
    const items = c.doc ? c.doc.items : [], li = items[items.length - 1], pg = c.pages[0], sentAt = c.lone ? Math.max(0, ...subs(c).flatMap(x => x.reps.map(r => r.at))) : 0;
    c.at = c.talk0 ? c.talk0.at : li ? li.at : c.w ? (c.w.last && c.w.last.at) || c.w.updated || Date.now() : c.s ? c.s.at : p.desk && c.kept ? c.kept.at : sentAt || (pg && pg.it ? pg.it.at : Date.now());
    /* read while it was in view, and answered since: the secretary's icon and her rows go by the watcher's word then */
    c.behind = !!(p.desk && li && c.w && c.w.last && c.w.last.at > li.at + 1500);
    if (c.behind) c.at = c.w.last.at;
    if (took) c.at = Math.max(c.at, took.at);
    const heard = [...items].reverse().find(i => i.by !== 'claude');
    c.since = took ? took.at : c.run ? (hook === 'working' && c.s.since) || (heard ? heard.at : c.at) : c.at;
    c.dot = p.desk ? p.desk.isNew(c) : c.pages.some(News.unseenPg);
    c.name = nameOf(p, c);
    /* a message waits for its hour there, or could not go at it: said on the row where nothing else is going on */
    const late = !c.later || c.waits ? null : c.later.find(x => x.why) || (c.kind === 'news' ? c.later[0] : null);
    if (late) c.kind = late.why ? 'you' : 'work';
    c.grp = ofAttack(p, c) ? 'atk' : c.kind;
    Object.assign(c, saysOf(p, c), late ? laterSays(late, c.later.length) : null);
    return c;
  }
  const laterSays = (x, n) => ({ state: SendLater.says(x) + (n > 1 ? ', +' + (n - 1) : ''), line: SendLater.says(x), icon: x.why ? 'tCritical' : 'mClock', color: x.why ? K.you : SendLater.COLOR });
  /* A row with no conversation in T3 behind it. */
  const nothing = () => ({ doc: null, w: null, conv: null, s: null, lone: false, task: null, talk: null, ask: null, approval: false, helpers: [], bg: false, run: false, hookAsks: false, failed: false, end: null, cut: false, halted: false, waits: false, rounds: [], dot: false });
  const isOwn = c => !!(c && c.kept && c.kept.own);          // the secretary's own, as the list of what you missed
  const idle = c => !c || !!c.news || isOwn(c);              // what you type there starts a new talk
  /* A new talk that waits: no conversation yet, so its row opens the screen of all that waits. */
  function waiting(p, c, x) {
    const kind = x.why ? 'you' : 'work';
    return Object.assign(c, nothing(), { kind, grp: kind, at: x.made, since: x.made, name: askName(p, x.text, x.files) }, laterSays(x, 1));
  }
  const askName = (p, text, files) => (!text ? ChatFiles.say(files || []) : p.desk ? cutWord(text, 140) : '“' + cutWord(text, 140) + '”');      // all of hers are your words
  function nameOf(p, c) {
    if (c.news) return '';                                   // a row of news is its leader's words
    if (c.talk0) return askName(p, c.talk0.text, c.talk0.files);
    if (c.task) return c.task.text;
    const id = c.th ? c.th.id : '', title = norm((c.doc && c.doc.title) || (c.w && c.w.title) || (c.th && c.th.title));
    if (p.desk) return (c.kept && c.kept.title) || title || 'A talk';
    const [part, of] = attackChat(c, title);
    if (part) return part === 'merge' ? 'The merges of the attack' : part === 'pick' ? 'The reading and the merges of the attack' : part === 'analysis' ? 'The analysis of the attack’s tasks' : 'The review of ' + (of === 'Everything together' ? 'everything together' : of);
    const hand = /^(?:# )?Review: (.*)/.exec(title);           // one you asked for, of work that waits for its commit
    if (hand) return 'The review of ' + hand[1];
    if (c.talk) return c.talk.ask ? '“' + cutWord(c.talk.ask, 140) + '”' : title || 'A talk';
    const what = c.s ? ClaudeWork.what(p, c.s) : 'a task';
    return what !== 'a task' ? what : title ? '“' + title + '”' : 'A conversation with Claude';
  }
  /* Which of an attack's own conversations it is, merge, analysis or review, or, of one its leader made by itself, the one
     it reads and merges in (pick), by its T3 title, or by what Claude was sent once the watcher lists it no more. */
  function attackChat(c, title = norm((c.doc && c.doc.title) || (c.w && c.w.title) || (c.th && c.th.title))) {
    const ask = norm(c.s && c.s.ask), m = /^Attack (merge|analysis|review): (.*)/.exec(title) || /^# Attack (merge|analysis|review): (.*)/.exec(ask), own = /^(?:# )?Take it from here: (.*)/.exec(title) || /^# Take it from here: (.*)/.exec(ask);
    return m ? [m[1], m[2]] : own ? ['pick', own[1]] : c.th && T3.mergeChat(c.th.id) ? ['merge', ''] : ['', ''];
  }
  /* Whether a row belongs to the Attack section (A, all of the attack: its questions, its tasks at work, what it merged,
     its merges, reviews and analysis): by the last attack its task was in. Let go of, or gone on with once the attack
     was over, a task's conversation is among your own again. */
  function ofAttack(p, c) {
    if (c.news) return subs(c).some(x => ['review', 'back', 'back_none'].includes(x.moment));
    if (c.talk0) return false;
    if (attackChat(c)[0]) return true;
    if (!c.task) return false;
    for (const a of [...(p.attacks || [])].reverse()) { const x = a.tasks.find(y => y.id === c.task.id); if (x) return a.end ? c.at <= a.end : !x.let; }
    return false;
  }
  const asksOf = c => subs(c).flatMap(x => (x.asks ? x.asks() : []));
  /* The section's order: what asks you, what is to tick off, what is at work, the rest. */
  const onlyTick = c => { const l = asksOf(c); return c.kind === 'you' && !c.ask && !c.approval && !c.hookAsks && !c.failed && l.length > 0 && l.every(d => d === 'done'); };
  const rankOf = c => (c.kind === 'you' ? (onlyTick(c) ? 1 : 0) : c.kind === 'work' ? 2 : 3);
  /* When an attack merged a task last, and as which version; on the attack's own branch alone (branch) until you keep one its
     leader made by itself, and nowhere once you threw it away. */
  function mergedOf(p, t) {
    if (t) for (const a of [...(p.attacks || [])].reverse()) { const x = !a.thrown && a.tasks.find(y => y.id === t.id && y.merged); if (x) return a.one && !a.kept ? { merged: x.merged, branch: true } : x; }
    return null;
  }
  /* Claude's helpers at work: how many, then a line for each, the agents of a workflow under its words; past HELPERS, how many more. */
  const HELPERS = 8;
  function helpersEl(all) {
    const list = [];
    let of = '';
    for (const x of all.slice(0, HELPERS)) {
      if (x.of !== of && x.of) list.push(h('li', { class: 'ch-help-of', dir: 'auto' }, x.of));
      of = x.of;
      list.push(h('li', { class: 'ch-help-one', title: x.what }, h('span', { class: 'ch-help-ic', 'aria-hidden': 'true', html: iconSvg('claude', 12) }), h('span', { dir: 'auto' }, x.what || 'Something small'), x.at ? h('time', null, forMin(x.at)) : null));
    }
    if (all.length > HELPERS) list.push(h('li', { class: 'ch-help-more' }, 'and ' + (all.length - HELPERS) + ' more'));
    return h('div', { class: 'ch-help' }, h('p', null, plural(all.length, 'helper', 'helpers') + ' at work'), h('ul', null, ...list));
  }
  const subs = c => c.pages.flatMap(pg => pg.ord || [pg]);
  const atTests = c => !!(c.w && Array.isArray(c.w.waits) && c.w.waits.some(x => /\b(tests?|passes|test run|suite)\b/i.test(x)));
  /* A row's few words, the line under the name, its icon and color. */
  function saysOf(p, c) {
    const S = (state, line, icon, color) => ({ state, line, icon, color }), ago = relAgo(c.at);
    if (c.news) { const ty = NEWS_TYPES[c.news.type]; return S(ty.name, cap(ago), ty.icon, ty.color); }
    if (c.talk0) return c.talk0.st === 'bad' ? S('Not sent', 'Not sent', 'tCritical', K.you) : S('On its way', 'On its way to T3', 't3', K.work);
    const m = mergedOf(p, c.task), t3 = !p.desk && (!c.s || !c.s.entry || c.s.entry === 't3-code');
    const work = c.run ? 'Working, started ' + relAgo(c.since) : c.bg ? (atTests(c) ? 'Running its tests' : c.helpers.length ? 'Waiting for its helpers' : 'Waiting for a command it runs') + ', started ' + relAgo(c.since) : '';
    const back = work || (c.lone ? (subs(c).some(x => x.reps.length) ? 'Sent ' + ago : cap(ago)) : m ? (m.branch ? 'On the attack’s branch' : 'Merged' + (m.version ? ' as ' + m.version : '')) + ', ' + relAgo(m.merged) : (c.talk ? 'Answered you, ' : 'Handed back to you, ') + ago);
    if (c.ask || (c.hookAsks && c.conv.type === 'answer')) return S('Asks you something', 'Asks you something, ' + ago, 'tAnswer', K.you);
    if (c.approval || c.hookAsks) { const words = 'Needs your OK' + (t3 || p.desk ? ' in T3' : ''); return S(words, words + ', ' + ago, 'tApproval', K.you); }
    if (c.halted) return S('You stopped it', 'You stopped it, ' + ago, 'tNews', K.news);
    if (c.failed) { const why = c.end && c.end.back != null ? 'Out of usage' : c.cut ? 'Stopped' : 'Stopped on an error'; return S(why, why + ', ' + ago, 'tCritical', K.you); }
    if (c.kind === 'you') {
      const does = asksOf(c), round = subs(c).find(x => x.moment === 'round' && x.t && x.t.round);
      if (does.length) {
        const one = does.length === 1 ? does[0] : '';
        return S(does.includes('commit') ? 'A commit to OK' : does.every(d => d === 'done') ? (m && !m.branch ? 'Merged: tick it off?' : 'Tick it off?') : one === 'edit-description' ? 'A new description to OK' : one === 'replace-plan' ? 'A new plan to OK' : does.length + ' changes to OK', back, 'tApproval', K.you);
      }
      if (round) {
        const rs = roundState(round.t), left = rs.done ? 0 : rs.open, one = rs.brainstorm ? 'card' : 'question';
        return S(!left ? 'Your answers are in' : plural(left, one, one + 's') + (rs.answered ? ' left' : ' for you'), back, 'tWizard', K.wizard);
      }
      return S(c.pages[0] ? NEWS_TYPES[c.pages[0].type].name : 'Needs you', back, c.pages[0] ? NEWS_TYPES[c.pages[0].type].icon : 'tCritical', K.you);
    }
    if (work) return S((c.bg && atTests(c) ? 'At its tests, ' : 'Working, ') + forMin(c.since), work, t3 ? 't3' : 'claude', K.work);
    if (c.kind === 'work') return S('Working', 'Working', t3 ? 't3' : 'claude', K.work);
    if (c.lone) { const ty = NEWS_TYPES[c.pages[0].type]; return S(ty.name, back, ty.icon, ty.color); }
    if (p.desk) { const x = p.desk.became(c); return S(x.state, x.state + ', ' + ago, x.icon, x.color); }
    return S(c.task && T3.isTicked(c.task) ? 'Ticked off' : c.talk ? 'Answered you' : m ? (m.branch ? 'On the branch' : 'Merged') : 'Handed back', back, 'tNews', K.news);
  }
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  /* A building's rows by group, and the conversation in view: the one picked, which stays until the building closes; at
     first what needs you, else what works, else the news. One you ended yourself gives its place to the row after it;
     one that left by itself stays while you look at it. The secretary's are newest first, and she says which shows first. */
  function model(p) {
    const list = () => { const cs = convs(p); return p.desk ? cs.sort((a, b) => b.at - a.at) : GROUPS.flatMap(([g]) => { const l = cs.filter(c => c.grp === g); return g === 'atk' ? l.sort((a, b) => rankOf(a) - rankOf(b)) : l; }); };
    let cs = list(), k = at.get(p.id) || '', c = cs.find(x => x.key === k) || null;
    const was = last.get(p.id);
    if (k && k !== 'new' && !c && was && was.c && was.c.key === k) {
      const went = was.c.alone ? SendLater.wentTo(was.c.alone.id) : null;
      if (went) { keepHere(p.id, went); cs = list(); c = cs.find(x => x.key === 't:' + went.id) || null; }
      else if (was.c.talk0 && entry(was.c.talk0.id) && entry(was.c.talk0.id).thread) c = cs.find(x => x.key === 't:' + entry(was.c.talk0.id).thread) || null;
      else if (!p.desk && was.c.th && !was.c.news && !was.c.later && Date.now() - actedAt > ACTED) { keepHere(p.id, was.c.th, was.c.task); cs = list(); c = cs.find(x => x.key === k) || null; }
      if (!c && !p.desk) { const nx = [...was.keys.slice(was.keys.indexOf(k) + 1), ...was.keys.slice(0, Math.max(0, was.keys.indexOf(k))).reverse()]; c = nx.map(y => cs.find(x => x.key === y)).find(Boolean) || null; }
    }
    if (p.desk) { c = c || (k ? null : p.desk.first(cs)); k = 'new'; }
    else if (!c && k !== 'new') { const all = cs.filter(x => !x.alone), l = folded && all.some(x => x.grp !== 'atk') ? all.filter(x => x.grp !== 'atk') : all; c = l.find(x => x.kind === 'you') || l.find(x => x.kind === 'work') || l[0] || null; }
    k = c ? c.key : k === 'new' ? 'new' : '';
    if (k) at.set(p.id, k); else at.delete(p.id);
    last.set(p.id, { c, keys: cs.map(x => x.key) });
    return { cs, c, quiet: !cs.some(x => !x.news) };
  }

  /* ---------- what a message is ---------- */
  /* What the city, its helper and its watcher sent for you folds to a line that says what it was, known by how it starts
     (67-t3.js, 75-attack.js and src/setup/nullovation-t3-links.py write them; test141 runs each through here). null: your
     own words, or none to show at all ('skip'). */
  function foldOf(i) {
    const x = i.text.trim(), m = re => x.match(re), F = (words, body = true) => ({ words, body }), name = re => (m(re) || [])[1] || '', task = name(/^- Its task: (.+)$/m) || 'a task';
    const named = re => (name(re) ? ': ' + name(re) : '');
    if (m(/^\/[a-z-]+$/)) return 'skip';                     // a command of the terminal's, such as /compact
    if (i.from) return F('Another conversation of Claude’s wrote here');
    if (m(/^\[User attached /) && !ChatFiles.held(i).length) return F('You attached a file, in T3', false);
    if (m(/^# Attack merge:/)) {
      if (m(/^A second Claude that never saw the work reviewed everything/m)) return F('The attack sent what the review of it all found');
      if (m(/^A second Claude that never saw the work reviewed/m)) return F('You asked for a review: this is what it found');
      if (m(/^Go on fixing what the review found/m)) return F('The attack asked Claude to go on with what the review found');
      if (m(/^Go on with this merge/m)) return F('The attack asked Claude to go on with the merge of ' + task);
      if (m(/^The user has read this task's code: commit it now/m)) return F('You read the code of ' + task + ': commit it');
      if (m(/^The user stopped the attack: take back/m)) return F('You stopped the attack: take back what was begun');
      if (m(/^The user took this task out of the attack: take back/m)) return F('You let go of ' + task + ': take back what was begun');
      if (m(/^Go on with finishing the attack/m)) return F('The attack asked Claude to go on with its last step');
      if (m(/^The user is back and asks for the push that waited/m)) return F('You pressed Push it');
      if (m(/^The review the push waited for is done/m)) return F('The review of it all is done: the push');
      if (m(/^The user tried this branch and takes one task out of it\./m)) return F('You took a task off the branch' + named(/^- The task to take out: (.+)$/m));
      if (m(/^The user keeps the work of this branch\./m)) return F('You kept the work: Claude brings it in');
      if (m(/ is on attack\/\S+\. Finish it, /)) return F('Every task is on the branch: the full tests');
      if (m(/Finish the attack, /)) return F(m(/Push nothing: /) ? 'Every task is merged: the full tests. The push waits for you' : m(/Push nothing yet: /) ? 'Every task is merged: the full tests, while all of it is reviewed' : 'Every task is merged: the full tests, then the push');
      return F(m(/^- Merge this branch now:/m) ? 'The attack sent a branch to merge: ' + task : 'The attack wrote to Claude');
    }
    if (m(/^(?:Project: .*\n(?:Leader: .*\n)?\n)?# Command: /)) return { ...F('You pressed ' + (name(/^# Command: (.+)$/m) || 'a command')), cmd: true };
    if (m(/^(?:Project: .*\n(?:Leader: .*\n)?\n)?# My conversation with /)) return { ...F('You sent your conversation with ' + name(/^# My conversation with (.+)$/m)), cmd: true };
    if (m(/^# Attack analysis:/)) return F('You asked Claude to read the tasks together');
    if (m(/^# Take it from here:/)) return { ...F('You pressed Take it from here'), cmd: true };
    if (m(/^# Cafe talk/)) return F('The cafe asked Claude for a new talk');
    if (m(/^# Review: /)) return F((m(/^Go on with this review/m) ? 'You asked Claude to go on with the review of ' : 'You asked for a review of ') + (name(/^# Review: (.+)$/m) || 'this work'));
    if (m(/^Project: .*\n\n(?:A second Claude that never saw the work reviewed|Go on fixing what the review found)/)) return F('The review found something to fix before you commit');
    if (m(/^# Attack review: /)) return F((m(/^Go on with this review/m) ? 'The attack asked Claude to go on with the review of ' : 'The attack asked for a review of ') + (name(/^# Attack review: (.+)$/m).replace(/^Everything together$/, 'everything together') || 'a task'));
    if (m(/^This task goes on in this thread/)) return F('The attack goes on with this task');
    if (m(/^# Task: /)) return F(m(/^## Attack$/m) ? 'The attack sent Claude this task' : m(/^Plan this task further with a decision wizard round/m) ? 'You asked Claude for a wizard round on this task'
      : m(/^Explore this task with a brainstorm/m) ? 'You asked Claude for a brainstorm on this task' : 'You sent Claude this task');
    if (m(/^This task is finished\. Before its turn to merge comes, try it/) || m(/^Go on trying this task/)) return F('The attack asked Claude to try it with what is merged');
    if (m(/^The user agrees: settle the clash/)) return F('You said yes: Claude settles the clash its way');
    if (m(/^A second Claude that never saw this task's work reviewed it/) || m(/^Go on fixing what the review/)) return F('The attack sent what the review found');
    if (m(/^Carry on from where you stopped: your last turn ended before you said which tasks/)) return F('The attack asked Claude which tasks it takes');
    if (m(/^Carry on (with this task )?from where you stopped/)) return F('You pressed Carry on');
    if (m(/^The open questions of your wizard round are answered in its own file now/)) return F('Its round is answered, with what Claude recommends');
    if (m(/^The user is away, and left this attack to its leader/)) return F('You were away: its leader told Claude to go with what it recommends');
    if (m(/^Project: .*\n\nThe commit \S+ credits Claude/)) return F('The attack sent a commit back: it credits Claude');
    if (m(/^# Note: /)) return F('You sent Claude a note' + named(/^# Note: (.+)$/m));
    if (m(/^# Milestone: /)) return F('You sent Claude a milestone' + named(/^# Milestone: (.+)$/m));
    if (m(/^# Nullovation City status/)) return F('You sent Claude the status brief');
    if (m(/^# Nullovation City builder card/)) return F('You sent Claude the builder card');
    if (m(/^## .+\n(Leader: .+\n)?Progress: /)) return F('You sent Claude the project’s status');
    if (m(/^\{\s*"meta":\s*\{[^{}]*"tool":\s*"decision-wizard"/)) return F('You pasted your answers' + (m(/"wizard_title":\s*"([^"]+)"/) ? ' to ' + m(/"wizard_title":\s*"([^"]+)"/)[1] : ''));
    if (i.by === 'sent') {                                   // pressed in the city, or said for you by its watcher
      if (x === 'done') return F('Your answers went to Claude', false);
      if (m(/^done\. I left (\d+) /)) return F('Your answers went to Claude, ' + m(/^done\. I left (\d+) /)[1] + ' left to it');
      if (m(/^Go on without my answers to /)) return F('You told Claude to go on without your answers');
      if (m(/^Commit and push, as the nullovation-city skill's commit rules say/)) return F('You pressed Commit and push');
    }
    return null;
  }
  /* Your words alone: what Claude gets in a new talk names the building and its leader, or the secretary, first (message). */
  const ownWords = i => { const x = (i.by === 'sent' ? i.text.replace(/^(?:Project: .*(?:\nLeader: .*)?|Secretary: .*)(?:\n\n|$)/, '') : i.text).trim(); return /^\[User attached /.test(x) && ChatFiles.held(i).length ? '' : x; };
  /* A picture on this PC that the T3 watcher could not copy cannot show in a page: it is a link, as T3 has it. */
  const mdLinks = text => Markdown.dom(String(text).replace(/!\[([^\]]*)\]\(([^)]*)\)/g, (w, alt, u) => (/^(https?:|data:image)/i.test(u) ? w : '[' + (alt || 'a picture') + '](' + u + ')')), { readOnly: true });
  const md = (text, pics) => (pics ? ChatFiles.claudes(text, pics, mdLinks) : mdLinks(text));       // and one it did shows where Claude put it (76-chatfiles.js)

  /* ---------- a message as it shows ---------- */
  const MARK = { clock: ['mClock', 11, 'On its way'], one: ['mOne', 11, 'T3 has it'], two: ['mTwo', 15, 'Claude read it'], bad: ['mBad', 11, 'Not sent'] };
  const markEl = k => h('span', { class: 'ch-mark ' + k, title: MARK[k][2], role: 'img', 'aria-label': MARK[k][2], html: iconSvg(MARK[k][0], MARK[k][1]) });
  function bubbleEl({ mine = false, kids, text = '', time = 0, mark = '', tail = true, face = null, queued = false, cls = '', long = null, foot = null, copy = false }) {
    const body = h('div', { class: 'md ch-text', dir: 'auto' }, ...kids), end = body.lastElementChild;
    const meta = time || queued ? h('span', { class: 'ch-meta' }, queued ? h('span', { class: 'ch-q' }, 'goes next') : null, time ? h('time', { title: fmtStamp(time) }, fmtTime(time)) : null, mark ? markEl(mark) : null) : null;
    /* room for the time at the last line's end, or under it: after a list or code, and for words read from the right */
    if (meta) { if (end && end.tagName === 'P' && !rtl(end.textContent || text)) end.append(h('i', { class: 'ch-gap' + (mine ? ' wide' : '') + (queued ? ' next' : '') })); else body.append(h('p', { class: 'ch-gapline' })); }
    return h('div', { class: 'ch-row ' + (mine ? 'mine' : 'theirs') + (tail ? ' ch-tail' : '') + (cls ? ' ' + cls : '') }, face, h('div', { class: 'ch-b' + (long === false ? ' ch-long' : '') }, body,
      long === null ? null : h('button', { class: 'ch-all', type: 'button', 'aria-expanded': String(long) }, long ? 'Show less' : 'Show it all'), meta, copy && text.trim() ? copyBtn('ch-copy', 'Copy this message', () => text) : null), foot);
  }
  /* A command you pressed, yours or the city's (Your Own Commands, Round 1, A1, and his pick of six looks: the fourth): a
     bubble of its own color, its sign in a square at its front. A click opens it to what Claude got; with no key, on the
     map, it does not open. */
  function commandEl(cm, { time = 0, mark = '', on = false, key = '', foot = null, cls = '' }) {
    const head = [h('span', { class: 'ch-ran-ic', 'aria-hidden': 'true', html: iconSvg(cm.icon, 20) }), h('b', { dir: 'auto' }, cm.name), h('span', { class: 'ch-meta' }, time ? h('time', { title: fmtStamp(time) }, fmtTime(time)) : null, mark ? markEl(mark) : null)];
    return h('div', { class: 'ch-row mine ch-tail ch-ran' + (on ? ' on' : '') + (cls ? ' ' + cls : '') }, h('div', { class: 'ch-ran-b' },
      key ? h('button', { class: 'ch-ran-h', type: 'button', 'aria-expanded': String(on), 'data-fold': key, title: on ? null : 'See what Claude got' }, ...head) : h('div', { class: 'ch-ran-h' }, ...head),
      on ? h('div', { class: 'ch-ran-body' + (cm.plain ? ' plain' : ''), dir: 'auto' }, ChatFiles.shots(cm.files || [], cm.words), ...(cm.plain ? wordsOf(cm.words) : [h('div', { class: 'md', dir: 'auto' }, md(cm.words))])) : null), foot);
  }
  const wordsOf = (text, files = []) => [ChatFiles.shots(files, text), ...(String(text).trim() || !files.length ? String(text).split('\n').map(x => h('p', { dir: 'auto' }, ...ChatFiles.line(x, files))) : [])].filter(Boolean);
  const isLong = text => text.length > 1400 || text.split('\n').length > 18;
  const faceEl = (sp, on = true) => h('span', { class: 'ch-face' }, on ? News.faceOf(sp, 34) : null);

  /* ---------- the messages of a conversation, in blocks: each kept as it is until its own words change ---------- */
  function blocks(p, c, size) {
    const out = [], sp = News.speakerOf(p), fs = sp.k + (sp.l && Leaders.url(sp.l.id) ? '1' : '0'), d = c.doc, id = c.th ? c.th.id : '';
    const put = (k, sig, make, upd = null, is = '') => out.push({ k, sig: fs + '|' + sig, make, upd, is });        // is: says, its leader's words; mine or read, yours (newWords)
    const el = (k, e, is) => put(k, e.outerHTML.replace(/--breath-at: ?-?\d+ms/g, ''), () => e, null, is);       // a face breathes on: that alone is no change
    const isOpen = k => opened.has(c.key + k);
    const says = (k, o) => el(k, bubbleEl({ face: faceEl(sp), ...o }), 'says');
    if (c.news) { for (const l of News.linesOf(c.news)) newsBlock(l, says, el); return out; }
    const end = () => { const e = p.desk && p.desk.end(c); if (e) el('end', e); };      // what stands under everything in it
    if (isOwn(c)) { for (const x of p.desk.left(c)) el(x.k, x.el(), x.is); end(); return out; }
    /* what T3 holds, in its order */
    const rows = [], answers = new Map(), more = [], turn = c.run && d ? d.turn : 0;       // a turn's last words are its answer once it is over
    for (const i of d ? d.items : []) if (i.by === 'claude' && !i.say && !(turn && i.run === turn)) answers.set(i.run, i.n);
    for (const i of d ? d.items : []) {
      const k = 'm' + i.n;
      if (i.by === 'claude') { const x = p.desk ? p.desk.words(i) : i; if (x.text) rows.push({ k, at: i.at, t: answers.get(i.run) === i.n ? 'answer' : 'note', i: x }); continue; }
      const f = foldOf(i);
      if (f !== 'skip') rows.push(f ? { k, at: i.at, t: f.cmd ? 'cmd' : 'fold', i, f } : { k, at: i.at, t: 'mine', text: ownWords(i), files: ChatFiles.held(i), mark: i.read ? 'two' : 'one', late: SendLater.lateOf(id, i, !rows.some(x => x.t === 'mine')) });
    }
    /* what the city knows happened there: what Claude added and committed, your answers, and what you just wrote */
    const left = p.desk ? { said: [], added: [], committed: [] } : News.leftIn(p, c.lone ? { pages: c.pages } : { thread: id, session: c.s ? c.s.session : '' });
    for (const x of p.desk ? p.desk.left(c) : []) more.push({ k: x.k, at: x.at, t: 'own', el: x.el });
    for (const x of left.said) more.push({ k: 'u' + x.id, at: x.at, t: 'answer', i: { text: x.text } });
    for (const x of left.added) more.push({ k: 'a' + x.id, at: x.at, t: 'added', add: x.add });
    for (const x of left.committed) more.push({ k: 'c' + x.id, at: x.at, t: 'commit', els: x.els });
    if (c.task && d && d.items.length) {
      const said = new Set(left.added.flatMap(x => [...x.add.notes, ...(x.add.updated || [])]));
      for (const n of c.task.notes || []) if (byClaude(n) && !said.has(n.id) && (n.updatedAt || n.at) >= d.items[0].at) more.push({ k: 'n' + n.id, at: n.updatedAt || n.at, t: 'added', add: { todos: [], notes: [n.id], links: [], updated: [] } });
    }
    for (const e of mineIn(c)) more.push({ k: 's' + e.id, at: e.at, t: e.kind === 'answer' ? 'reply' : 'sent', e });
    if (d) d.queued.filter(q => !sent.some(e => e.thread === id && e.kind === 'say' && norm(e.text) === norm(q.text))).forEach(q => more.push({ k: 'q' + q.run, at: Date.now(), t: 'mine', text: q.text, files: q.files, mark: 'one', queued: true, untimed: true }));   // T3 does not say when
    more.sort((a, b) => a.at - b.at);
    const all = [];
    let j = 0;
    for (const r of rows) { while (j < more.length && more[j].at < r.at) all.push(more[j++]); all.push(r); }
    all.push(...more.slice(j));
    if (!d && !c.talk0 && !c.lone) {
      const why = missing(c), said = c.w ? T3.lastOf(c.w) : c.s && c.s.reply ? c.s.reply : '', words = p.desk ? p.desk.words({ text: said }).text : said;
      if (why) put('why', why, () => h('p', { class: 'ch-why' }, why));
      if (words) { all.push({ k: 'last', at: c.w ? (c.w.last && c.w.last.at) || c.at : c.at, t: 'answer', i: { text: words, more: !!(c.w && c.w.last && c.w.last.more) } }); all.sort((a, b) => a.at - b.at); }
    }
    let day = '', i = 0;
    while (i < all.length) {
      const r = all[i], dk = ymd(r.at), nx = all[i + 1], same = nx && nx.t === r.t && ymd(nx.at) === dk;
      if (dk !== day) { day = dk; const name = dayName(r.at); put('d' + dk, name, () => h('div', { class: 'ch-day' }, h('span', null, name))); }
      i++;
      if (r.t === 'cmd') { commandBlock(r.k, { ...Commands.readBack(p, r.i.text), files: ChatFiles.held(r.i) }, r.at, r.i.read ? 'two' : 'one'); continue; }
      if (r.t === 'fold') { foldLine(r.k, r.f.words, fmtTime(r.at), r.f.body ? () => [h('div', { class: 'md', dir: 'auto' }, md(r.i.text))] : null, 'mid'); continue; }
      /* what Claude says first after your words is its reply to them, so it shows as one; the rest of its notes fold */
      const first = r.t === 'note' && i > 1 && ['mine', 'cmd', 'sent', 'reply'].includes(all[i - 2].t);
      if (r.t === 'note' && !first) {
        const run = [r];
        while (i < all.length && all[i].t === 'note' && ymd(all[i].at) === dk) run.push(all[i++]);
        if (i < all.length && all[i].t === 'reply') { run.pop(); i--; all[i].t = 'answer'; if (!run.length) continue; }       // what it said before it asked stays, once you answered
        const live = i >= all.length && (c.run || c.bg), a = fmtTime(run[0].at), z = fmtTime(run[run.length - 1].at);
        foldLine(r.k, plural(run.length, 'note', 'notes') + (live ? ' so far' : ' while it worked'), a === z ? a : a + ' to ' + z,
          () => run.map(x => h('div', { class: 'ch-note' }, h('time', null, fmtTime(x.at)), h('div', { class: 'md', dir: 'auto' }, md(x.i.text, x.i.pics)))), 'left', run.length + ':' + run[run.length - 1].i.text.length);
        continue;
      }
      if (r.t === 'answer' || r.t === 'note') {
        const last1 = !(nx && nx.t === 'answer' && same);
        put(r.k, [r.i.text.length, Object.keys(r.i.pics || {}).length, r.at, last1, r.i.more].join(), () => bubbleEl({ kids: [md(r.i.text, r.i.pics), r.i.more ? h('p', { class: 'ch-cutoff' }, 'T3 has more of it.') : null], text: r.i.text, copy: true, time: r.at, tail: last1, face: faceEl(sp, last1) }), null, 'says');
      } else if (r.t === 'own') el(r.k, r.el());
      else if (r.t === 'added') el(r.k, addedEl(p, sp, r));
      else if (r.t === 'commit') el(r.k, h('div', { class: 'ch-did' }, ...r.els()));
      else if (r.t === 'reply') {
        const e = r.e;
        el(r.k + 'q', bubbleEl({ kids: e.qs.flatMap(q => [q.head ? h('p', { class: 'ch-qh' }, q.head) : null, h('p', { dir: 'auto' }, ...Markdown.links(q.q))]).filter(Boolean), time: e.at, face: faceEl(sp) }));
        mineBlock(r.k, { text: e.qs.map(q => q.a).join('\n'), files: e.files, at: r.at, mark: e.st === 'one' ? 'two' : e.st, e }, true);
      } else mineBlock(r.k, r.t === 'sent' ? { text: r.e.text, files: r.e.files, at: r.at, mark: r.e.st, queued: r.e.queued && r.e.st === 'one', e: r.e } : r, !(same && r.t === 'mine'));
    }
    function badFoot(e, mark) { return mark === 'bad' ? h('div', { class: 'ch-bad' }, h('span', null, /^(No word|The city was)/.test(e.why || '') ? e.why : 'Not sent: ' + (e.why || 'T3 did not take it.')),
      h('button', { class: 'btn btn-small ch-again', type: 'button', 'data-sent': e.id }, 'Send it'),
      h('button', { class: 'icon-btn ch-forget', type: 'button', 'data-sent': e.id, 'aria-label': 'Take it back', title: 'Take it back: it is not sent', html: iconSvg('close', 10) })) : null; }
    function commandBlock(k, cm, time, mark, e = null) {
      const on = isOpen(k);
      put(k, [cm.name, cm.icon, time, mark, on, cm.files.length, e ? e.why : ''].join('|'), () => commandEl(cm, { time, mark, on, key: c.key + k, cls: e ? 'pending' : '', foot: badFoot(e, mark) }), null, mark === 'two' ? 'read' : 'mine');
    }
    function mineBlock(k, r, tail) {
      const cm = r.e && r.e.body ? Commands.readBack(p, r.e.body) : null;
      if (cm) { commandBlock(k, { ...cm, files: r.files || [] }, r.at, r.mark, r.e); return; }
      const long = isLong(r.text) ? isOpen(k) : null, e = r.e || null, time = r.untimed ? 0 : r.at, files = r.files || [];
      put(k, [r.text.length, files.map(f => f.file + f.name).join(), time, r.mark, tail, long, r.queued, e ? e.why : '', r.late].join(), () => bubbleEl({ mine: true, kids: wordsOf(r.text, files), text: r.text, copy: true, time, mark: r.mark, tail, queued: r.queued, long, cls: e ? 'pending' : '',
        foot: r.mark === 'bad' ? badFoot(e, r.mark) : r.late ? h('p', { class: 'sl-late' }, r.late) : null }), null, r.mark === 'two' ? 'read' : 'mine');
    }
    function foldLine(k, words, time, body, cls, sig = '') {
      const on = !!body && isOpen(k);
      put(k, [words, time, on, sig].join(), () => h('div', { class: 'ch-fold ' + cls + (on ? ' on' : '') },
        body ? h('button', { class: 'ch-fold-b', type: 'button', 'aria-expanded': String(on), 'data-fold': c.key + k }, h('span', { class: 'ch-caret', 'aria-hidden': 'true', html: iconSvg('caretR', 7) }), h('span', { dir: 'auto' }, words), h('time', null, time))
          : h('p', { class: 'ch-fold-b' }, h('span', { dir: 'auto' }, words), h('time', null, time)),
        on ? h('div', { class: 'ch-fold-body' }, ...body()) : null));
    }
    /* the other Claudes it has at work: how many, and what each is on (his task "Show Claude's helpers while they work") */
    if (c.helpers.length) el('helpers', helpersEl(c.helpers));
    /* at work: its latest thought, with the three dots of someone who writes; at its tests, what it runs */
    if (c.run || c.bg) {
      const heard = all.length && ['mine', 'cmd', 'sent', 'reply'].includes(all[all.length - 1].t);
      const t = c.bg ? (c.w && c.w.waits && c.w.waits.length ? 'Now: ' + c.w.waits.join(', ') : c.helpers.length ? 'Waiting for its helpers.' : 'Waiting for a command it runs.') : heard ? 'Reading what you wrote.' : (c.s && c.s.thought) || 'Working on it.';
      put('typing', t, () => h('div', { class: 'ch-row theirs typing' }, faceEl(sp), h('p', { class: 'news-thought ch-thought', dir: 'auto', title: t }, h('span', null, t), h('i', { class: 'ch-dots', 'aria-hidden': 'true' }, h('i'), h('i'), h('i')))),
        had => { const q = had.querySelector('.ch-thought'); q.title = t; q.firstChild.textContent = t; });
    }
    /* stopped: why, as T3 says it */
    if (c.failed) {
      const e = c.end, words = c.halted ? 'You stopped it here.' : e && e.back != null ? 'Your usage ran out here' + (e.back ? ': it is back at ' + fmtTime(e.back) : '') + '.' : 'It stopped here' + (e && e.why ? ': ' + e.why.replace(/[.\s]+$/, '') : c.cut ? '' : ' on an error') + '.';
      put('stopped', words, () => h('p', { class: 'ch-stopped' + (c.halted ? ' mine' : '') }, words));
    }
    /* what waits on you, last, over the box */
    const ask = askEl(c, size);
    if (ask) el('ask', ask);
    c.pages.forEach((pg, n) => News.partsOf(pg, 'view', true, size).forEach((x, m) => el('p' + n + '.' + m, x)));
    /* opened again after Later: its round is still there to read and answer, with nothing waiting (A1) */
    if (c.task && c.th && !c.waits && News.isLater(c.task) && (T3.latest(c.task) || c.th).id === c.th.id) News.laterPart(p, c.task, size).forEach((x, m) => el('later' + m, x));
    end();
    return out;
  }
  /* A piece of the building's own news: its leader's words, and its buttons under them. */
  function newsBlock(l, says, el) {
    says('l' + l.k, { kids: [h('p', { dir: 'auto' }, ...l.nodes)], time: l.at });
    if (l.acts.length) el('b' + l.k, h('div', { class: 'ch-acts' }, ...l.acts));
  }
  /* What Claude added, where it came, held in a bubble as a file is in a chat (Round 2, M1, 5). */
  function addedEl(p, sp, r) {
    const a = r.add, own = !a.todos.length && !a.links.length && [...a.notes, ...(a.updated || [])].every(id => noteTask(p, id));
    const tiles = News.addedTiles(p, a);
    const named = !!tiles.querySelector('.lc-att-ms');      // a milestone over the tasks: the building goes without saying (A1b)
    return h('div', { class: 'ch-row theirs ch-tail' }, faceEl(sp), h('div', { class: 'ch-b ch-file' + (tiles.querySelectorAll('.lc-att').length === 1 ? ' one' : '') }, tiles, h('span', { class: 'ch-meta' }, h('span', null, own ? 'Added to the task' : named ? 'Added' : 'Added to ' + p.name), h('time', null, fmtTime(r.at)))));
  }
  /* Why the whole conversation is not here. */
  function missing(c) {
    if (!c.th) return c.s && c.s.entry && c.s.entry !== 't3-code' ? 'This one runs outside T3, so the city has only its last words.' : 'The city cannot tell which T3 conversation this is, so it has only its last words.';
    if (Date.now() - born < 6000 && !T3.watching()) return 'Reading the conversation from T3.';
    if (!T3.watching()) return 'The T3 watcher is not running, so the city has only the last words. The T3 setup starts it, in Settings, Links.';
    if (T3.closed()) return 'T3 is closed: open it, and the whole conversation shows here.';
    return T3.keepsChats() ? 'Reading the conversation from T3.' : 'Run the T3 setup again, in Settings, Links, and the whole conversation shows here.';
  }
  const mineIn = c => (c.talk0 ? [entry(c.talk0.id)].filter(Boolean) : c.th ? sent.filter(e => e.thread === c.th.id) : []);
  /* Words of yours Claude has yet to begin on: on their way to T3, taken a moment ago and not in the conversation yet, or
     waiting there for its turn to end. */
  const unheard = c => mineIn(c).some(e => e.kind !== 'answer' && (e.st === 'clock' || (e.st === 'one' && (e.queued || Date.now() - e.at < 2 * MIN)))) || !!(c.doc && c.doc.queued.length);
  /* T3 has a message in the conversation: the city's own copy of it goes. */
  function settleSent(c) {
    if (!c || !c.doc) return;
    const used = new Set(), gone = [];
    for (const e of sent.filter(x => x.kind !== 'answer' && x.thread === c.doc.id)) {
      const i = c.doc.items.find(y => y.by !== 'claude' && !used.has(y.n) && ((e.m && y.m === e.m) || (norm(ownWords(y)) === norm(e.body || e.text) && (e.text || !e.m || e.queued) && (e.kind === 'talk' || y.at >= e.at - MIN))));
      if (i) { used.add(i.n); gone.push(e.id); ChatFiles.keep(i.m, e.files); }
    }
    if (gone.length) editSent(() => { sent = sent.filter(e => !gone.includes(e.id)); });
  }

  /* ---------- what waits on you in T3 itself: a question with its choices, or an OK ---------- */
  const outside = c => !!(c.s && c.s.entry && c.s.entry !== 't3-code');          // a session in a terminal or the Claude app
  const onlyT3 = c => (c.approval || c.hookAsks) && !!c.th && !!c.th.env && !outside(c);    // only T3's own window can take what it waits for
  function askEl(c, where) {
    if (c.ask) return questionEl(c, where);
    if (!c.approval && !c.hookAsks) return null;
    const asks = c.hookAsks && c.conv.type === 'answer', th = c.th && c.th.env ? c.th : null, out = outside(c);
    return box(asks ? 'answer' : 'approval', [h('p', { class: 'lc-part-text' }, (asks ? 'Asks you something.' : 'Needs your OK before it goes on.') + (out ? '' : ' T3 takes it only in its own window.'))],
      onlyT3(c) ? [h('button', { id: 'chOpenT3-' + where, class: 'btn btn-small ld-t3', type: 'button', title: 'Opens this conversation in T3, to ' + (asks ? 'answer it' : 'give your OK'), onclick: e => { e.stopPropagation(); T3.openThread(th); } }, iconEl('t3', 12), 'Open in T3')] : []);
  }
  /* The look of a part of the leaders' news (News' partBox), for what T3 asks. */
  function box(type, body, acts) {
    const ty = NEWS_TYPES[type], e = h('div', { class: 'lc-part', 'data-t': type }, h('span', { class: 'lc-part-ic', title: ty.name, html: iconSvg(ty.icon, 12) }), h('div', { class: 'lc-part-body' }, ...body, acts.length ? h('div', { class: 'ld-acts lc-part-acts' }, ...acts) : null));
    e.style.setProperty('--m', ty.color);
    return e;
  }
  /* Claude's question with its choices as buttons, the one it recommends marked (City as My Terminal, L4 and i6): one
     question with one answer goes with a click; several, or one that takes several choices, once each is answered. */
  function questionEl(c, where) {
    const req = c.ask, got = picks.get(req.request) || {}, one = req.questions.length === 1 && !req.questions[0].multi;
    const body = req.questions.map((q, qi) => {
      const sel = got[q.id], has = l => (q.multi ? Array.isArray(sel) && sel.includes(l) : sel === l);
      return h('div', { class: 'ch-ask-q' }, q.header ? h('p', { class: 'ch-qh', dir: 'auto' }, q.header) : null, h('p', { class: 'lc-part-text', dir: 'auto' }, ...Markdown.links(q.question)),
        h('div', { class: 'ld-acts lc-part-acts', role: q.multi ? 'group' : 'radiogroup', 'aria-label': q.header || q.question }, ...(q.options || []).map((o, oi) => {
          const rec = REC.test(o.label), label = o.label.replace(REC, '');
          return h('button', { id: 'chQ-' + where + '-' + qi + '-' + oi, class: 'btn btn-small ld-q-opt' + (rec ? ' rec' : '') + (has(o.label) ? ' on' : ''), type: 'button', 'aria-pressed': String(has(o.label)),
            title: (o.description ? o.description.replace(/[.\s]+$/, '') + '. ' : '') + (rec ? 'Claude recommends it. ' : '') + (one ? 'One click answers.' : q.multi ? 'Pick as many as fit.' : 'Pick one.'),
            onclick: e => { e.stopPropagation(); choose(c, q, o.label, one); } }, rec ? h('span', { class: 'ld-q-rec', 'aria-hidden': 'true', html: hatSvg(13) }) : null, label);
        })));
    });
    const ready = req.questions.every(q => got[q.id] != null && (!Array.isArray(got[q.id]) || got[q.id].length));
    return box('answer', body, one ? [] : [h('button', { id: 'chQSend-' + where, class: 'btn btn-small btn-accent', type: 'button', disabled: !ready, title: ready ? 'Sends your answers to Claude' : 'Answer each question first', onclick: e => { e.stopPropagation(); sendAnswers(c); } }, 'Send answers')]);
  }
  function choose(c, q, label, one) {
    const cur = { ...(picks.get(c.ask.request) || {}) };
    if (q.multi) { const s = new Set(Array.isArray(cur[q.id]) ? cur[q.id] : []); if (s.has(label)) s.delete(label); else s.add(label); cur[q.id] = [...s]; } else cur[q.id] = label;
    picks.set(c.ask.request, cur);
    if (!(one && sendAnswers(c))) moved();
  }
  function sendAnswers(c) {
    const req = c.ask, got = picks.get(req.request) || {}, answers = {}, qs = [], files = pickFiles.get(req.request) || [];
    for (const q of req.questions) {
      const v = got[q.id];
      if (v == null || (Array.isArray(v) && !v.length)) return false;
      answers[q.id] = v; qs.push({ head: q.header || '', q: q.question || '', a: [].concat(v).map(x => x.replace(REC, '')).join(', ') });
    }
    const e = { id: uid('cs'), pid: c.pid, thread: c.th.id, kind: 'answer', request: req.request, qs, answers, text: '', ...(files.length ? { files } : {}), at: Date.now(), st: 'clock' };
    pickFiles.delete(req.request);
    editSent(() => { sent = sent.filter(x => !(x.kind === 'answer' && x.request === req.request)); sent.push(e); });
    post(c, e);
    return true;
  }

  /* ---------- sending ---------- */
  const LAST_KEY = 'nullovation-city:chatLast';
  const lastTalked = () => { try { return getProject(localStorage.getItem(LAST_KEY) || ''); } catch (e) { return null; } };
  function talkedTo(pid) { try { localStorage.setItem(LAST_KEY, pid); } catch (e) { /* this visit only */ } }
  /* Why a new talk cannot start from this building, or ''. */
  const cannot = p => T3.why() || (p.desk ? p.desk.cannot() : !OpenInClaude.folderFor(p) ? 'T3 starts a talk in the building’s folder: add a link to a folder on this computer' : '');
  /* What Claude gets in a new talk (Talk Without a Task, Round 1, M1): who it speaks for, then your words, and no line
     asking for an update, since a talk is not a task. */
  function message(p, text) {
    const l = leaderOf(p);
    if (p.desk) return ['Secretary: ' + leaderName(l) + (l.role ? ', ' + l.role : ''), '', text].join('\n');
    return ['Project: ' + p.name, l ? 'Leader: ' + leaderName(l) + (l.role ? ', ' + l.role : '') : null, '', text].filter(x => x != null).join('\n');
  }
  /* What you typed, sent: into the conversation c, as the answer to what it asks, or as a new talk with none. Returns what
     it is kept as here (entry), or true. body: all Claude gets in a new talk, which goes by text alone then. */
  function write(p, c, text, how = '', files = [], body = '') {
    text = String(text || '').trim();
    if (!text && !files.length && !body) return false;
    if (!p.desk) talkedTo(p.id);
    if (c && c.task) News.backRound(p, c.task);              // a word in its conversation brings a round left for later back (Stuck Rounds, Round 1, A2)
    if (c && c.ask) {                                        // Ctrl+Enter and Queue answer too: the turn cannot end before it
      const q = c.ask.questions.find(x => !(picks.get(c.ask.request) || {})[x.id]) || c.ask.questions[0];
      picks.set(c.ask.request, { ...(picks.get(c.ask.request) || {}), [q.id]: q.multi ? [text] : text });
      if (files.length) pickFiles.set(c.ask.request, [...(pickFiles.get(c.ask.request) || []).filter(f => f.question !== q.id), ...files.map(f => ({ ...f, question: q.id }))]);
      if (!sendAnswers(c)) moved();
      return true;
    }
    const talk = idle(c);
    if (!talk && !c.th) return false;
    const e = { id: uid('cs'), pid: p.id, thread: talk ? '' : c.th.id, kind: talk ? 'talk' : 'say', text, ...(talk && body ? { body } : {}), ...(files.length ? { files } : {}), at: Date.now(), st: 'clock', ...(how ? { how } : {}) };
    editSent(() => { sent.push(e); });
    if (talk) at.set(p.id, 'x:' + e.id);
    post(talk ? null : c, e);
    return e.id;
  }
  /* A command of the leader's that is a talk of its own (77-commands.js): it goes by its name, and body is all Claude gets. */
  function command(p, text, body) {
    const e = { id: uid('cs'), pid: p.id, thread: '', kind: 'talk', text, body, at: Date.now(), st: 'clock' };
    talkedTo(p.id);
    editSent(() => { sent.push(e); });
    at.set(p.id, 'x:' + e.id);
    post(null, e);
  }
  const titleOf = e => (e.text ? cutWord(e.text, 60) : ChatFiles.say(e.files || []));       // a talk with no words goes by what it holds, until T3 names it
  /* The way it goes: a running turn is steered, or it waits for the turn to end (Queue, and while T3 waits for an OK);
     an idle conversation starts on it. */
  function post(c, e) {
    const p = homeOf(e.pid), heard = a => told(e.id, a);
    if (!p) return;
    if (e.kind === 'talk') T3.send({ project: p, folder: folderOf(p), text: message(p, e.body || e.text), title: titleOf(e), kind: 'talk', ask: e.text, files: e.files, on: heard, secretary: !!p.desk });
    else {
      const th = (c && c.th) || T3.threadById(e.thread) || { id: e.thread, env: '' }, w = { id: th.id, env: th.env, title: c ? c.name : th.title };
      if (e.kind === 'answer') T3.answer(p, w, e.request, e.answers, heard, e.files);
      else T3.reply(p, w, e.text, e.how === 'queue' || (c && c.approval) ? 'queue' : c && (c.run || c.bg) ? 'steer' : 'auto', heard, picked.get(th.id) || null, e.files);
    }
    moved();
  }
  function told(id, a) {
    let th = null;
    editSent(() => {
      const e = entry(id);
      if (!e) return;
      if (a.ok) {
        Object.assign(e, { st: 'one', ...(a.message ? { m: String(a.message) } : {}), ...(a.queued ? { queued: true } : {}) });
        delete e.why;
        if (e.kind === 'talk' && a.thread) { e.thread = String(a.thread); th = { pid: e.pid, id: e.thread, env: String(a.env || ''), title: titleOf(e) }; }
      } else Object.assign(e, { st: 'bad', why: a.down ? 'T3 was closed.' : String(a.error || 'T3 did not take it.') });
    });
    if (th) {                                                // the talk has its thread: its row, and what is typed since, go on as that conversation's
      const was = th.pid + '|x:' + id;
      keepHere(th.pid, th);
      Secretary.started(id, th);                             // words she named a leader for, now a talk of theirs
      if (drafts.has(was)) { drafts.set(th.pid + '|t:' + th.id, drafts.get(was)); drafts.delete(was); }
      ChatFiles.move(was, th.pid + '|t:' + th.id);
      if (at.get(th.pid) === 'x:' + id) at.set(th.pid, 't:' + th.id);
    }
    if (a.agentWhy) toast('T3 kept the model it runs on: ' + String(a.agentWhy), 'error');
    moved();
  }
  function again(id) {
    const e = entry(id);
    if (!e) return;
    editSent(() => { const x = entry(id); Object.assign(x, { st: 'clock', at: Date.now() }); delete x.why; });
    const p = homeOf(e.pid), c = e.thread && p ? convs(p).find(x => x.key === 't:' + e.thread) || null : null;
    post(c, entry(id));
  }
  function forget(id) { actedAt = Date.now(); editSent(() => { sent = sent.filter(e => e.id !== id); }); moved(); }

  /* ---------- Stop, and the model of a going conversation ---------- */
  async function halt(c) {
    if (!c || !c.th || stopping.has(c.th.id)) return;
    const x = { at: Date.now(), id: '' };
    stopping.set(c.th.id, x);
    keepHere(c.pid, c.th, c.task);                           // it stays in view, as one you stopped
    refresh();
    x.id = (await T3.stopTurn(c.th.id)) || '';
    if (!x.id) { stopping.delete(c.th.id); refresh(); }
  }
  /* What T3 did about Stop, or another model, asked of a conversation: said in its own file. */
  function heardOf(id) {
    const d = T3.chatOf(id), a = d && d.asked, s = stopping.get(id), g = picked.get(id);
    if (s && ((a && s.id && a.id === s.id) || (!d || !d.turn) || Date.now() - s.at > 20e3)) {
      stopping.delete(id);
      if (a && a.id === s.id && !a.ok) toast('T3 did not stop it: ' + String(a.why || 'no word why') + '.', 'error');
    }
    if (g && a && g.id && a.id === g.id) { picked.delete(id); if (!a.ok) toast('T3 kept the model it runs on: ' + String(a.why || 'no word why'), 'error'); }
    else if (g && g.id && Date.now() - g.at > 20e3) picked.delete(id);
  }
  /* The model, effort and Ultracode a conversation runs on: what was just picked, else as T3 holds it. */
  const runsOn = c => (c && c.th ? picked.get(c.th.id) || (c.doc && c.doc.agent) || null : null);
  /* The Claude account a conversation runs on, where T3 has two: it stays there whatever he picked later, so its list
     is that account's models and a model picked for it names that account (Claude Account, Round 1, p3). '' with one
     Claude, or while nobody said which. */
  function accountOf(c) {
    const a = c && c.th ? T3.threadAccount(c.th) || (c.doc && c.doc.agent && c.doc.agent.provider) || '' : '';
    return T3.accountName(a) ? a : '';
  }
  const pickTimers = new Map();
  function pickAgent(c, patch) {
    const own = accountOf(c), a = { ...runsOn(c), ...patch }, row = T3.modelsOn(own).find(x => x.model === a.model), list = row ? T3.effortsOf(row) : T3.EFFORTS;
    if (!list.some(x => x.id === a.effort)) a.effort = (list.find(x => x.id === 'xhigh') || list.find(x => row && x.id === row.effort) || list[0] || {}).id || '';
    const id = c.th.id, g = { provider: own || (row ? row.provider : a.provider), model: a.model, effort: a.effort, ultracode: !!a.ultracode && (!row || T3.offersCode(row)), at: Date.now(), id: '' };
    picked.set(id, g);
    clearTimeout(pickTimers.get(id));
    pickTimers.set(id, setTimeout(async () => { const ask = await T3.changeAgent(id, g); if (ask) g.id = ask; else if (picked.get(id) === g) { picked.delete(id); refresh(); } }, 500));   // a model, then its effort: one ask
    refresh();
  }
  const agentWords = a => (/^claude/i.test(a.model) ? 'Claude ' : '') + (T3.agentFor(a.model) || a.model) + (T3.effortName(a.effort) ? ', ' + T3.effortName(a.effort) : '') + (a.ultracode ? ', Ultracode' : '');

  /* ---------- the panel, drawn once and kept: each part again only when what it shows changed ---------- */
  function makeView(size) {
    const v = { size, pid: '', key: null, sig: {}, blocks: new Map(), stick: true, top: 0, listTop: 0, listLeft: 0, menu: false, agents: false, cmds: false, form: null, later: false, c: null, first: false, onPick: null };
    const id = s => s + '-' + size;
    v.who = h('div', { class: 'ch-who' });
    v.bar = h('div', { class: 'ch-bar' });
    v.cmd = h('div', { class: 'ch-cmds' });
    v.list = h('div', { class: 'ch-list', role: 'tablist', 'aria-label': 'Conversations', onscroll: () => { v.listTop = v.list.scrollTop; v.listLeft = v.list.scrollLeft; }, onkeydown: e => listKey(v, e) });
    v.head = h('header', { class: 'ch-head' });
    v.inn = h('div', { class: 'ch-in' });
    v.flow = h('div', { class: 'ch-flow', tabindex: '-1', role: 'log', 'aria-label': 'The conversation', onscroll: () => spot(v) }, v.inn);
    v.end = h('button', { id: id('chEnd'), class: 'ch-toend', type: 'button', hidden: true, 'aria-label': 'To the newest', title: 'To the newest', html: iconSvg('toEnd', 14), onclick: () => { v.flow.scrollTo({ top: v.flow.scrollHeight, behavior: Motion.still() ? 'auto' : 'smooth' }); v.ta.focus({ preventScroll: true }); } });
    v.over = h('div', { class: 'ch-over' });
    v.files = h('div', { class: 'cf-strip', hidden: true });
    v.paint = h('div', { class: 'cf-paint', dir: 'auto', 'aria-hidden': 'true' });
    v.ta = h('textarea', { id: id('chText'), class: 'field ch-in-box', rows: '1', dir: 'auto', maxlength: '20000', oninput: () => { drafts.set(draftKey(v), v.ta.value); grow(v); swap(v); if (size === 'side') Secretary.typed(); }, onscroll: () => { v.paint.scrollTop = v.ta.scrollTop; }, onkeydown: e => boxKey(v, e) });
    v.ink = h('div', { class: 'cf-ink-box' }, v.ta, v.paint);
    v.more = h('div', { class: 'ch-more' });
    v.go = h('button', { id: id('chSend'), class: 'ch-send', type: 'button', onclick: () => (v.go.dataset.s === 'stop' ? halt(v.c) : press(v)) });
    v.wide = h('span', { class: 'ch-wide' });
    v.under = h('div', { class: 'ch-agent' });
    v.box = h('div', { class: 'ch-box' }, v.over, v.files, h('div', { class: 'ch-box-row' }, v.ink, v.more, v.go, v.wide), v.under);
    v.wait = h('div', { class: 'sl-all', tabindex: '-1', hidden: true });
    v.side = h('aside', { class: 'ch-side' }, v.who, v.bar, v.list);
    v.body = h('div', { class: 'ch-body' }, v.flow, v.end);
    v.root = size === 'side' ? h('aside', { id: 'sidePanel', class: 'sp ch' }, v.head, v.body, v.wait, v.box)        // what is hers goes into these (79-secretary.js)
      : h('div', { class: 'ch ch-' + size }, v.side, h('section', { class: 'ch-main' }, v.head, v.body, v.wait, v.box));
    v.root.addEventListener('paste', e => pasteIn(v, e));
    ChatFiles.dropOn(v.root, () => takes(v), () => firstName(homeOf(v.pid)), v.body);
    new ResizeObserver(() => { if (v.stick && inView(v)) { v.flow.scrollTop = v.flow.scrollHeight; spot(v); } }).observe(v.inn);      // a picture read a moment later grows its message
    v.root.addEventListener('click', e => clicked(v, e));
    v.root.addEventListener('pointerover', e => ChatLinks.pointed(e, threadIn(v)));
    v.root.addEventListener('pointerdown', e => { if (e.target.closest('.lc-part button, .ch-acts button, .ch-x')) actedAt = Date.now(); }, true);
    v.root.addEventListener('keydown', e => viewKey(v, e));
    v.root.addEventListener('animationend', e => { const r = e.target.closest('.fresh'); if (r) r.classList.remove('fresh'); });
    arrowKeys(v.under, '.oc-folders .oc-folder-opt');
    arrowKeys(v.cmd, '.ch-cmd-row, .ch-own-pen');
    arrowKeys(v.more, '.ch-menu button');
    v.cmd.addEventListener('focusout', e => { if (v.cmds && e.relatedTarget && !v.cmd.contains(e.relatedTarget)) { v.cmds = false; drawCmds(v, homeOf(v.pid)); } });
    return v;
  }
  /* One part, filled again when its signature changed; none, and it goes. */
  function fill(v, name, sig, make) {
    if (v.sig[name] === sig) return false;
    v.sig[name] = sig;
    const kids = sig === '' ? null : make();
    v[name].replaceChildren(...(kids || []).filter(Boolean));
    v[name].hidden = !kids;
    return true;
  }
  const inView = v => !!v && v.root.isConnected && !!v.pid;
  const views = () => [mid, full, side].filter(Boolean);
  function draw(v) {
    const p = homeOf(v.pid);
    if (!p) return;
    if (!document.documentElement.style.getPropertyValue('--ch-bg')) wallpaper();
    const held = v.root.contains(document.activeElement) ? placeOf() : null, pick = held && ['agent', 'effort', 'ultra'].filter(k => held.el.dataset[k]).map(k => `[data-${k}="${CSS.escape(held.el.dataset[k])}"]`)[0];      // its place in the model's list
    let m = model(p);
    if (m.c && m.c.doc) { const n = sent.length; settleSent(m.c); if (sent.length !== n) m = model(p); }
    const c = m.c, sp = News.speakerOf(p), quiet = m.quiet && v.size === 'mid';
    v.c = c;
    if (v.later && !SendLater.of(p.id).length) v.later = false;            // the last one went, or was taken back
    const waits = v.later || !!(c && c.alone);
    v.root.style.setProperty('--ld', sp.color);
    v.root.classList.toggle('alone', quiet);
    if (p.desk) p.desk.draw(v, m, waits);
    else { drawWho(v, p, sp, quiet); drawHead(v, p, c, quiet); }
    drawList(v, p, m, quiet);
    const had = !v.wait.hidden;
    v.body.hidden = waits; v.wait.hidden = !waits;
    if (waits) drawWaits(v, p); else { fill(v, 'wait', ''); if (had && !v.stick) v.flow.scrollTop = v.top; drawFlow(v, p, m, quiet); }
    drawBox(v, p, c, quiet);
    if (waits) v.box.hidden = true; else if (v.stick) { v.flow.scrollTop = v.flow.scrollHeight; spot(v); }       // the box may have grown under them
    if (held && !v.root.contains(document.activeElement)) {
      const same = pick && v.under.querySelector(pick);
      if (same) same.focus({ preventScroll: true }); else backTo(held, v.root);
    }
    /* what a card shows is seen, as on the status card (Messages Stay, Round 1) */
    for (const x of quiet ? m.cs : c ? [c] : []) for (const pg of x.pages) News.sawPg(pg);
    if (p.desk && c) p.desk.saw(c);
    if (v.root.isConnected) speakUp(v);                      // inside the building once it stands in the page again (settle)
    RoundRead.drawn(v.root, v.size, sp, !!pop);
  }

  /* ---------- what its leader says of it (Leader Voices, Round 1; 77-voice.js says it) ---------- */
  /* Which words are new since the last drawing. In a conversation that just came into view: its last ones, when it had
     something new (dot), or the first of a building with nothing going on as you step in. After that, a bubble of
     Claude's that was not there, while you are at the end. What a conversation holds as it is first read is not new. */
  function newWords(v, m, bs, came, goes, dot, quiet) {
    const c = quiet ? null : m.c, says = bs.filter(b => b.is === 'says'), read = bs.filter(b => b.is === 'read').length;
    const talk = c && !c.news, base = talk && c.doc ? 'whole' : 'part', w = v.words;
    if (goes) { v.words = { base: 'whole', heard: new Set(), read: 0, due: false }; return; }      // a new talk of yours has its thread: all of it is new
    if (came || !w || v.stepped === 'draw') v.words = { base: '', heard: new Set(), read, due: quiet ? !!v.stepped : dot };
    if (v.stepped === 'draw') v.stepped = 'say';
    if (talk && c.th && !c.doc && comes()) return;           // its messages are read in a moment
    if (talk && c.doc && c.doc.turn && !(c.run || c.bg || c.ask || c.approval || c.hookAsks || c.failed)) return;       // its turn is over, and its last words still to be read
    const n = v.words, first = !n.base || (n.base === 'part' && base === 'whole');
    if (!first && n.base === 'whole' && base === 'part') return;
    if (first) {
      const x = talk ? says[says.length - 1] : says[0];
      if (n.due && x && !(talk && bs.slice(bs.indexOf(x)).some(b => b.is === 'mine' || b.is === 'read'))) v.say = { k: x.k };
      n.base = base; n.due = false;
    } else {
      const x = talk ? says[says.length - 1] : says.find(b => !n.heard.has(b.k) && b.k !== 'greet');
      if (x && !n.heard.has(x.k) && v.stick) v.say = { k: x.k }; else if (read > n.read) v.say = { read: true };
    }
    n.heard = new Set([...n.heard, ...says.map(b => b.k)]); n.read = read;
  }
  const comes = () => T3.watching() && !T3.closed() && T3.keepsChats();
  function speakUp(v) {
    const s = v.say, p = homeOf(v.pid), key = v.key, away = v.size !== 'full' && !!pop;        // the large one talks, not the one behind it
    v.say = null;
    if (v.stepped) { v.stepped = ''; if (!away) LeaderVoice.hello(p); }
    if (s && s.read && !away) LeaderVoice.read(p);
    const row = () => { const x = inView(v) && v.key === key && v.blocks.get(s.k); return x && x.el.isConnected ? x.el : null; }, e = s && s.k && !away && !document.hidden ? row() : null;
    if (!e) { LeaderVoice.check(); return; }
    if (e.offsetHeight > v.flow.clientHeight - 16) {         // taller than the panel: from its first line
      v.stick = false;
      v.flow.scrollTop += e.getBoundingClientRect().top - v.flow.getBoundingClientRect().top - 12;
      spot(v);
    }
    LeaderVoice.say([v.size, p.id, key, s.k].join('|'), News.speakerOf(p), () => { const r = row(); return r && r.querySelector('.ch-text'); }, () => { const r = row(); return r && r.querySelector('.ch-face .ld-face'); });
  }
  /* Something in the messages opened, folded or answered: drawn again where they are, or with what it opened in view, its
     top first where it is taller than the panel. */
  function still(fn, show = '') {
    const vs = views().filter(inView), tops = vs.map(v => v.flow.scrollTop);
    fn();
    for (const v of vs) v.stick = false;
    refresh();
    vs.forEach((v, i) => {
      v.flow.scrollTop = tops[i];
      reveal(v, show);
      spot(v);
      if (mid === v && mid.place) mid.place = [v.stick, v.top, v.listTop, v.listLeft];
    });
  }
  function reveal(v, show) {
    const e = show && v.flow.querySelector(show), b = e && (show === '.rr' ? e.closest('.lc-part') : e);
    if (!b) return;
    const a = b.getBoundingClientRect(), f = v.flow.getBoundingClientRect();
    if (a.height + 16 > f.height) v.flow.scrollTop += a.top - f.top - 8; else if (a.bottom + 8 > f.bottom) v.flow.scrollTop += a.bottom - f.bottom + 8;
  }

  /* the leader, over the rows: its face, a click on which picks another inside the building, and its name; under them New
     talk and Commands side by side (Leader Commands, Round 1, A1), or Commands alone by its name where the panel is short */
  function drawWho(v, p, sp, quiet) {
    const l = leaderOf(p), full = v.size === 'full', talk = !quiet && can(), on = at.get(p.id) === 'new';
    fill(v, 'who', JSON.stringify([sp.k, sp.name, sp.role, sp.color, sp.l ? Leaders.url(sp.l.id) || '' : '', full ? p.name : '', !!l, talk]), () => {
      const face = News.faceOf(sp, full ? 104 : 84), what = l ? 'Pick another leader, or edit ' + leaderName(l) : '';
      return [l && !full ? h('button', { id: 'pvLeaderFace', class: 'ch-who-f lc-face-btn', type: 'button', 'aria-label': what, title: what, onclick: () => v.onPick && v.onPick() }, face, h('span', { class: 'ld-face-pen lc-face-pen', 'aria-hidden': 'true' }, iconEl('pencil', 14))) : h('span', { class: 'ch-who-f' }, face),
        h('div', { class: 'ch-who-n' }, h('b', { class: 'ld-name', dir: 'auto' }, sp.name), sp.role ? h('span', { dir: 'auto' }, sp.role) : null, full ? h('span', { class: 'ch-who-b', dir: 'auto' }, p.name) : null,
          !l && !full ? h('button', { id: 'chPick', class: 'btn btn-quiet btn-small ld-change', type: 'button', title: 'Pick a leader for this building', onclick: () => v.onPick && v.onPick() }, 'Pick a leader') : null,
          talk ? null : v.cmd)];
    });
    fill(v, 'bar', talk ? JSON.stringify([sp.name, on]) : '', () => [h('button', { id: 'chNew-' + v.size, class: 'ch-new' + (on ? ' on' : ''), type: 'button', 'aria-pressed': String(on), title: 'Ask ' + sp.name + ' something new: a conversation with no task', onclick: () => { select(p, 'new'); focusBox(v); } }, iconEl('plus', 12), 'New talk'), v.cmd]);
    drawCmds(v, p);
  }
  /* Commands, and its list while it is open: what each would do in this building now (77-commands.js). */
  function drawCmds(v, p) {
    if (!p) return;
    const writes = v.cmds && v.form != null, ls = v.cmds && !writes ? Commands.lines(p) : null, id = 'chCmd-' + v.size;
    fill(v, 'cmd', JSON.stringify([p.id, writes ? v.form : null, ls && ls.map(l => [l.id, l.icon, l.name, l.say, l.off, l.tip])]), () => [
      h('button', { id, class: 'ch-new ch-cmd' + (v.cmds ? ' on' : ''), type: 'button', 'aria-haspopup': 'menu', 'aria-expanded': String(v.cmds), title: 'What ' + News.speakerOf(p).name + ' can do for this building', onclick: () => showCmds(v, !v.cmds) }, 'Commands', h('span', { class: 'ch-cmd-car', 'aria-hidden': 'true', html: iconSvg('caretD', 10) })),
      writes ? Commands.form(p, v.form, id, to => { v.form = null; draw(v); toCmd(v, document.getElementById(id + '-' + to)); }) : ls ? h('div', { class: 'ch-menu ch-cmd-list', role: 'menu', 'aria-labelledby': id }, ls.flatMap(l => [l.rule ? h('div', { class: 'ch-cmd-rule', role: 'separator' }) : null,
        withPen(v, p, l, h('button', { id: id + '-' + l.id, class: 'ch-cmd-row' + (l.off ? ' off' : ''), type: 'button', role: 'menuitem', 'aria-disabled': l.off ? 'true' : null, title: l.tip || null, onclick: () => { if (l.form != null) writeCmd(v, l.form); else if (!l.off) runCmd(v, p, l); } },
          h('span', { class: 'ch-cmd-ic', 'aria-hidden': 'true', html: iconSvg(l.icon, 16) }), h('span', { class: 'ch-cmd-w' }, h('b', { dir: 'auto' }, l.name), h('span', { dir: 'auto' }, l.say))))])) : null]);
  }
  /* One of your own has a pencil at its end, which opens its form. */
  const withPen = (v, p, l, row) => (!l.own ? row : h('div', { class: 'ch-own-row', role: 'none' }, row,
    h('button', { id: 'chCmd-' + v.size + '-pen-' + l.own, class: 'icon-btn ch-own-pen', type: 'button', role: 'menuitem', 'aria-label': 'Change ' + l.name, title: 'Change or delete it', html: iconSvg('pencil', 14), onclick: () => writeCmd(v, l.own) })));
  function writeCmd(v, id) { v.form = id; draw(v); toCmd(v, v.cmd.querySelector('.ch-own .field')); }
  function toCmd(v, el) {
    const list = v.cmd.querySelector('.ch-cmd-list');
    if (list) list.scrollIntoView({ block: 'nearest' });
    if (el) { el.focus({ preventScroll: true }); if (el.classList.contains('ch-cmd-row')) el.scrollIntoView({ block: 'nearest' }); }
  }
  function showCmds(v, on) {
    v.cmds = on;
    if (on) v.menu = v.agents = false;
    if (v.form != null && !Commands.touched(getProject(v.pid), v.form)) v.form = null;       // half written it is still there, until Save or Cancel
    draw(v);
    const list = v.cmd.querySelector('.ch-cmd-list'), to = list && v.form != null ? list.querySelector('.field') : list ? list.querySelector('.ch-cmd-row:not(.off)') || list.querySelector('.ch-cmd-row') : v.cmd.querySelector('.ch-cmd');
    if (list) list.scrollIntoView({ block: 'nearest' });
    if (to) to.focus({ preventScroll: true });
  }
  /* The list closes first. A command that starts Claude opens its conversation here. */
  function runCmd(v, p, l) {
    showCmds(v, false);
    l.run({
      talk: (name, text) => { command(p, name, text); focusBox(v); },
      open: (th, t) => { keepHere(p.id, th, t, Date.now()); at.set(p.id, 't:' + th.id); moved(); },
      leave: () => { if (pop) closeFull(false); },
    });
  }

  /* the rows, by group */
  function drawList(v, p, m, quiet) {
    const row = c => [c.grp, c.key, c.news ? lineText(c) : c.name, c.state, when(c.at), c.icon, c.color, c.run || c.bg || (!!c.talk0 && c.kind === 'work') ? 1 : 0, c.dot && c !== m.c ? 1 : 0, c === m.c ? 1 : 0, closes(c) ? closeTip(c) : ''];
    const rows = quiet ? [] : m.cs.map(row), n = k => m.cs.filter(c => c.grp === 'atk' && rankOf(c) === k).length, say = [[n(0), n(0) === 1 ? 'asks' : 'ask'], [n(1), 'to tick'], [n(2), 'at work']].filter(x => x[0]).slice(0, 2).map(x => x.join(' ')).join(', ');
    const sig = rows.length ? JSON.stringify([folded, say, rows]) : '';
    if (!fill(v, 'list', sig, () => (p.desk ? rows.map(r => tileEl(v, p, r)) : GROUPS.flatMap(([g, name]) => {
      const mine = rows.filter(r => r[0] === g);
      if (!mine.length) return [];
      const atk = g === 'atk', hd = h('div', { class: 'ch-g' + (atk ? ' ch-g-atk' : ''), role: 'presentation' }, ...(atk
        ? [h('button', { class: 'ch-g-b', type: 'button', 'aria-expanded': String(!folded), title: folded ? 'Show what the attack holds' : 'Fold the attack', onclick: () => fold(v) },
          h('span', { class: 'ch-g-ic', 'aria-hidden': 'true', html: iconSvg('attack', 13) }), name, h('b', null, String(mine.length)), folded ? h('span', { class: 'ch-g-say' }, say) : null, h('span', { class: 'ch-g-car', 'aria-hidden': 'true', html: iconSvg(folded ? 'caretR' : 'caretD', 9) }))]
        : [name, h('b', null, String(mine.length))]));
      hd.style.setProperty('--k', K[g]);
      return [hd, ...(atk && folded ? [] : mine).map(r => tileEl(v, p, r))];
    })))) return;
    const tabs = [...v.list.querySelectorAll('.ch-tile-b')];
    if (tabs.length && !tabs.some(b => b.tabIndex === 0)) tabs[0].tabIndex = 0;      // the one in view is folded away
    v.list.scrollTop = v.listTop; v.list.scrollLeft = v.listLeft;
    if (v.sig.on !== (m.c && m.c.key)) { v.sig.on = m.c && m.c.key; showTile(v); }
  }
  function fold(v) {
    folded = !folded;
    try { localStorage.setItem(FOLD_KEY, folded ? '1' : ''); } catch (e) { /* this visit only */ }
    refresh();
    const b = v.list.querySelector('.ch-g-b'); if (b) b.focus({ preventScroll: true });
  }
  const lineText = c => { const l = News.linesOf(c.news)[0]; return l ? norm(l.nodes.map(n => (n.nodeType ? n.textContent : n)).join('')) : NEWS_TYPES[c.news.type].name; };
  function tileEl(v, p, [, key, name, state, time, icon, color, work, dot, on, x]) {
    const e = h('div', { class: 'ch-tile' + (on ? ' on' : '') + (work ? ' work' : ''), role: 'presentation' },
      h('button', { class: 'ch-tile-b', type: 'button', role: 'tab', 'aria-selected': String(!!on), tabindex: on ? '0' : '-1', 'data-k': key, title: name, onclick: () => { if (p.desk) p.desk.picked(); select(p, key); if (v.wait.hidden) focusBox(v); } },
        h('span', { class: 'ch-tile-t', dir: 'auto' }, name), h('span', { class: 'ch-tile-s' }, h('span', { class: 'ch-tile-ic', 'aria-hidden': 'true', html: iconSvg(icon, 12) }), h('span', null, state), h('time', null, time)), dot ? h('i', { class: 'ch-dot', title: 'New' }) : null),
      x ? h('button', { class: 'icon-btn ch-x', type: 'button', 'data-x': key, 'aria-label': 'Close ' + name, title: x, html: iconSvg('close', 11), onclick: () => drop(p, key) }) : null);
    e.style.setProperty('--k', color);
    return e;
  }
  /* What an x does: a conversation with no task settles in T3 too, unless an open task goes on in it. */
  const loose = c => !!c.th && !c.task && !c.news && !T3.keepers(c.th.id).some(k => !k.t.archived && !T3.isTicked(k.t));
  const closes = c => !((c.kind === 'you' && c.waits && !c.rounds.length) || c.alone || c.later);      // not one that asks you something, or holds a message for later
  const closeTip = c => (c.rounds.length ? 'Later: closes it for now. Its task keeps the hat' : loose(c) ? 'Close it: it goes, and its T3 conversation settles' + (c.kind === 'work' ? ' once Claude is done' : '') : c.kind === 'work' && !c.talk0 ? 'Take it away, until something new happens in it' : 'Take it away');
  function showTile(v) {
    const on = v.list.querySelector('.ch-tile.on');
    if (!on || !on.offsetParent) return;
    const a = on.getBoundingClientRect(), b = v.list.getBoundingClientRect();
    if (a.bottom > b.bottom) v.list.scrollTop += a.bottom - b.bottom + 6; else if (a.top < b.top + 26) v.list.scrollTop -= b.top + 26 - a.top;
    if (a.right > b.right) v.list.scrollLeft += a.right - b.right + 24; else if (a.left < b.left) v.list.scrollLeft -= b.left - a.left + 24;
    v.listTop = v.list.scrollTop; v.listLeft = v.list.scrollLeft;
  }
  function listKey(v, e) {
    const tabs = [...v.list.querySelectorAll('.ch-tile-b')], i = tabs.indexOf(document.activeElement), d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
    const j = d ? (i + d + tabs.length) % tabs.length : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : -1;
    if (i < 0 || j < 0) return;
    e.preventDefault(); e.stopPropagation();
    if (v.size === 'side') { tabs.forEach((b, n) => { b.tabIndex = n === j ? 0 : -1; }); tabs[j].focus(); return; }      // her list lies over the conversation: Enter opens one
    const key = tabs[j].dataset.k;
    select(homeOf(v.pid), key);
    const b = v.list.querySelector('[data-k="' + CSS.escape(key) + '"]'); if (b) b.focus({ preventScroll: true });
  }
  function select(p, key) {
    at.set(p.id, key);
    for (const v of views()) if (v.pid === p.id) { v.menu = v.agents = v.cmds = v.later = false; SendLater.shut(true); }
    refresh();
  }
  /* A conversation he ends himself: the row after it takes its place in view, and nothing holds it open. */
  function ended(p, key = at.get(p.id) || '') {
    actedAt = Date.now();
    if (key.startsWith('t:')) kept.set(p.id, (kept.get(p.id) || []).filter(x => 't:' + x.th.id !== key));
  }
  /* The x on a row (Round 2, C1, 9 and 11): the conversation goes from here and from News, as Noted and the x did; a talk's
     T3 thread settles with it, with Undo. */
  function drop(p, key) {
    const c = convs(p).find(x => x.key === key), l = last.get(p.id), seen = at.get(p.id) === key;
    if (!c) return;
    ended(p, key);
    if (c.rounds.length) { for (const t of c.rounds) News.leaveRound(p, t, { th: c.th }); moved(); return; }
    if (at.get(p.id) === key && l) { const i = l.keys.indexOf(key), nx = p.desk ? 'new' : l.keys[i + 1] || l.keys[i - 1] || ''; if (nx) at.set(p.id, nx); else at.delete(p.id); }
    if (p.desk) p.desk.drop(c);
    kept.set(p.id, (kept.get(p.id) || []).filter(x => !c.th || x.th.id !== c.th.id));
    if (c.talk0) editSent(() => { sent = sent.filter(e => e.id !== c.talk0.id); });
    for (const pg of c.pages) News.close(p, pg);
    const settles = !c.pages.length && loose(c) && T3.settleThread(c.th.id, true, c.name);
    if (settles || (p.desk && c.kept))
      toast('Closed ' + (p.desk ? cutWord(c.name, 60) : c.name) + '.' + (settles ? ' Its T3 conversation settles once Claude’s turn ends.' : ''), '', { label: 'Undo', run: () => { if (settles) T3.settleThread(c.th.id, false, c.name); if (c.th) keepHere(p.id, c.th); else p.desk.back(c); if (p.desk && seen && at.get(p.id) === 'new') at.set(p.id, key); refresh(); } }, { lead: Leaders.toastLead(p) });
    moved();
  }

  /* The big T3, which opens the conversation there (The Big T3, Round 1): greyed under a tick once T3 says it is settled
     (A1, D), and with a red ! and a small nod now and then while only T3's own window can help (B1, 7). */
  const T3_TICK = ['.......#', '......##', '#....##.', '##..##..', '.####...', '..##....'], T3_BANG = ['##', '##', '##', '##', '..', '##'];
  const px = (rows, n) => `<svg width="${rows[0].length * n}" height="${rows.length * n}" viewBox="0 0 ${rows[0].length} ${rows.length}" shape-rendering="crispEdges" fill="currentColor" aria-hidden="true">${rows.map((r, y) => [...r].map((c, x) => (c === '#' ? `<rect x="${x}" y="${y}" width="1" height="1"/>` : '')).join('')).join('')}</svg>`;
  const t3Sign = c => (!c || !c.th ? '' : onlyT3(c) ? 'call' : T3.isSettled(c.th.id) && !(c.run || c.bg || c.ask || c.approval || c.hookAsks) ? 'settled' : '');
  function t3Btn(v, th, sign) {
    return h('button', { id: 'chT3-' + v.size, class: 'icon-btn t3-open ch-t3' + (sign ? ' ' + sign : ''), type: 'button', 'aria-label': 'Open it in T3' + (sign === 'settled' ? ', where it is settled' : sign ? ', where it waits for you' : ''), title: 'Opens this conversation in T3',
      html: '<span class="ch-t3-ic">' + iconSvg('t3', 16) + '</span>' + (sign ? '<span class="ch-t3-' + sign + '">' + (sign === 'settled' ? px(T3_TICK, 2) : px(T3_BANG, 1.4)) + '</span>' : ''), onclick: () => T3.openThread(th) });
  }
  /* the head: the whole name, a link to its task, where it stands, T3's mark, Open Task, and the size */
  function drawHead(v, p, c, quiet) {
    if (v.later || (c && c.alone)) {                         // over the screen of what waits: how many, and back to the conversation
      const n = SendLater.of(p.id).length, back = v.later && !(c && c.alone);
      fill(v, 'head', JSON.stringify(['later', n, back]), () => {
        v.head.style.setProperty('--k', SendLater.COLOR);
        return [back ? h('button', { id: 'slBack-' + v.size, class: 'icon-btn sl-back', type: 'button', 'aria-label': 'Back to the conversation', title: 'Back to the conversation', html: iconSvg('caretR', 11), onclick: () => showWaits(v, false) }) : null,
          h('div', { class: 'ch-head-t' }, h('b', { class: 'ch-title' }, 'Messages for later'), h('span', { class: 'ch-line' }, h('span', { class: 'ch-tile-ic', 'aria-hidden': 'true', html: iconSvg('mClock', 12) }), plural(n, 'message waits', 'messages wait') + ' to go')), h('div', { class: 'ch-head-r' }, sizeBtn(v))];
      });
      return;
    }
    const talk = !c, th = c && c.th && c.th.env ? c.th : null, t = c ? c.task : null, sign = th ? t3Sign(c) : '', name = c ? (c.news ? NEWS_TYPES[c.news.type].name : c.name) : 'New talk';
    fill(v, 'head', quiet ? '' : JSON.stringify([name, c ? c.line : '', c ? c.icon : '', c ? c.color : '', th ? th.id : '', t ? t.id : '', !!c && !!(c.run || c.bg), sign]), () => {
      v.head.style.setProperty('--k', c ? c.color : News.speakerOf(p).color);
      const open = e => { e.preventDefault(); openTask(p, t); };
      return [h('div', { class: 'ch-head-t' }, t && !c.news ? h('a', { class: 'ld-task ch-title', href: '#', dir: 'auto', title: 'Open ' + t.text, 'data-task': t.id, onclick: open }, name) : h('b', { class: 'ch-title', dir: 'auto' }, name),
        h('span', { class: 'ch-line' + (c && (c.run || c.bg) ? ' work' : '') }, talk ? null : h('span', { class: 'ch-tile-ic', 'aria-hidden': 'true', html: iconSvg(c.icon, 12) }), talk ? 'A conversation of its own in T3, with no task' : c.line)),
      h('div', { class: 'ch-head-r' }, th ? t3Btn(v, th, sign) : null,
        t ? h('button', { id: 'chTask-' + v.size, class: 'btn btn-small btn-quiet ch-task', type: 'button', title: 'Open ' + t.text, onclick: open }, 'Open Task') : null, sizeBtn(v))];
    });
  }
  const sizeBtn = v => (v.size === 'full' ? h('button', { id: 'chClose', class: 'icon-btn ch-big', type: 'button', 'aria-label': 'Close the large view', title: 'Close the large view (Shift and the key left of 1)', html: iconSvg('close', 16), onclick: () => closeFull() })
    : h('button', { id: 'chOpen', class: 'icon-btn ch-big', type: 'button', 'aria-label': 'Open it large', title: 'Open it large (Shift and the key left of 1)', html: iconSvg('expand', 15), onclick: () => openFull(getProject(v.pid)) }));
  function openTask(p, t) { if (pop) closeFull(false); FullView.openTask(p.id, t.id); }

  /* the messages: kept where they are read, the newest in view while you are at the end */
  function spot(v) {
    if (v.body.hidden) return;                               // behind the screen of what waits: kept as it was
    const f = v.flow, off = f.scrollHeight - f.scrollTop - f.clientHeight;
    v.top = f.scrollTop; v.stick = off < BY_THE_END;
    v.end.hidden = off < 80;
  }
  function drawFlow(v, p, m, quiet) {
    const c = m.c, key = quiet ? 'quiet' : c ? c.key : 'new';
    let whole = v.first;                                      // drawn from nothing: no word of it is new
    const came = v.key !== key, goes = came && !!v.key && v.key.startsWith('x:') && key.startsWith('t:');
    if (came) { v.key = key; if (!goes) { v.blocks.clear(); v.inn.replaceChildren(); whole = true; v.stick = !(c && c.top); if (c && c.top) v.flow.scrollTop = 0; } }      // top: read from its first line, as the list of what you missed
    const bs = p.desk && !c ? blank(p) : quiet || !c ? quietBlocks(p, quiet ? m.cs : [], !quiet) : blocks(p, c, v.size), keep = new Set(bs.map(b => b.k));
    newWords(v, m, bs, came, goes, !!c && c.dot, quiet);
    for (const [k, x] of v.blocks) if (!keep.has(k)) { x.el.remove(); v.blocks.delete(k); }
    let prev = null;
    for (const b of bs) {
      let had = v.blocks.get(b.k);
      if (!had || had.sig !== b.sig) {
        if (had && b.upd) { b.upd(had.el); had.sig = b.sig; } else {
          const e = b.make(), was = had && had.el.querySelector('.ch-fold-body, .ch-ran-body'), now = e.querySelector('.ch-fold-body, .ch-ran-body');
          if (!had && !whole && e.classList.contains('pending')) e.classList.add('fresh');       // your words come in from the box
          if (had) had.el.replaceWith(e);
          if (was && now) now.scrollTop = was.scrollTop;
          v.blocks.set(b.k, had = { el: e, sig: b.sig });
        }
      }
      const want = prev ? prev.nextSibling : v.inn.firstChild;
      if (had.el !== want) v.inn.insertBefore(had.el, want);
      prev = had.el;
    }
    if (v.stick) v.flow.scrollTop = v.flow.scrollHeight;
    spot(v);
  }
  /* A building with nothing going on (Round 2, M3, 18), or a new talk: its leader's words, its news a bubble each with
     an x, else where the building stands. */
  function quietBlocks(p, cs, withFace) {
    const out = [], news = cs.filter(c => c.news), sp = News.speakerOf(p), put = (k, e, is = '') => out.push({ k, sig: e.outerHTML, make: () => e, is });
    for (const c of news) for (const l of News.linesOf(c.news)) {
      put('l' + l.k, bubbleEl({ kids: [h('p', { dir: 'auto' }, ...l.nodes)], time: l.at, cls: 'noface', foot: h('button', { class: 'icon-btn ch-x', type: 'button', 'data-x': c.key, 'aria-label': 'Take it away', title: 'Take it away', html: iconSvg('close', 11), onclick: () => drop(p, c.key) }) }), 'says');
      if (l.acts.length) put('b' + l.k, h('div', { class: 'ch-acts' }, ...l.acts));
    }
    if (!news.length) put('greet', bubbleEl({ kids: [h('p', { dir: 'auto' }, ...News.greeting(p))], face: withFace ? faceEl(sp) : null, cls: withFace ? '' : 'noface' }), 'says');
    return out;
  }

  /* A new talk with the secretary: nothing yet, but the tasks you just added there yourself. */
  const blank = p => p.desk.blank().map(x => { const e = x.el(); return { k: x.k, sig: e.outerHTML, make: () => e, is: '' }; });

  /* The messages that wait for their hour, all of the building's, in place of the conversation (Send Later, Round 1, A3;
     76-later.js draws each). */
  function drawWaits(v, p) {
    const s = SendLater.screen(p, v.size, { words: x => wordsOf(x.text, x.files), redraw: refresh, back: x => takeBack(p, x),
      nameOf: x => { const c = x.thread && convs(p).find(y => y.key === 't:' + x.thread); return c ? c.name : x.title || 'A conversation'; },
      open: x => { select(p, 't:' + x.thread); focusBox(v); } });
    const top = v.wait.scrollTop;
    if (fill(v, 'wait', s.sig, s.make)) { v.wait.hidden = false; v.wait.scrollTop = top; }
  }
  function showWaits(v, on) {
    v.later = on; v.menu = v.agents = v.cmds = false; SendLater.shut(true);
    draw(v);
    const b = on ? document.getElementById('slBack-' + v.size) : document.getElementById('chLater-' + v.size);
    if (b) b.focus({ preventScroll: true }); else if (!on) focusBox(v);
  }
  /* Its words, and its files, in the box of its conversation again, over what is typed there. */
  function giveWords(pid, thread, text, files) {
    const dk = pid + '|' + (thread ? 't:' + thread : 'new'), had = drafts.get(dk) || '';
    if (text || had) drafts.set(dk, [text, had].filter(x => x.trim()).join('\n'));
    if (files.length) ChatFiles.giveBack(dk, [...files, ...(ChatFiles.count(dk) ? ChatFiles.claim(dk) : [])]);
    for (const v of views()) v.sig.draft = null;
  }
  function takeBack(p, x) {
    actedAt = Date.now();
    giveWords(p.id, x.thread, x.text, x.files);
    at.set(p.id, x.thread ? 't:' + x.thread : 'new');
    for (const v of views()) if (v.pid === p.id) v.later = false;
    moved();
    focusBox(p.desk ? side : pop ? full : mid);
  }
  /* What you typed, put aside for its hour (76-later.js): the send goes now, and says when. */
  function putAside(p, c, text, files, when) {
    const talk = idle(c), t = !talk && c.task, thread = talk ? '' : c.th.id;
    text = text.trim();
    if (!p.desk) talkedTo(p.id);
    const id = SendLater.put({ pid: p.id, thread, tid: t ? t.id : '', text, files, when, title: talk ? titleOf({ text, files }) : c.name });
    const later = { ...when, pid: p.id, ...(t ? { tid: t.id } : {}), ...(talk && text ? { ask: text } : {}) };
    const on = a => {
      const x = SendLater.heard(id, a);
      if (x) { giveWords(p.id, thread, x.text, x.files); toast('Not put aside: ' + String(a.error || 'the T3 helper did not take it.'), 'error'); }
      moved();
    };
    if (talk) T3.send({ project: p, folder: folderOf(p), text: message(p, text), title: titleOf({ text, files }), kind: 'talk', ask: text, files, on, later, secretary: !!p.desk });
    else T3.reply(p, { id: thread, env: c.th.env, title: c.name }, text, 'auto', on, picked.get(thread) || null, files, later);
    moved();
  }

  /* ---------- the box ---------- */
  const draftKey = v => v.pid + '|' + (idle(v.c) ? 'new' : v.c.key);
  function drawBox(v, p, c, quiet) {
    const talk = idle(c), off = !p.desk && (T3.tiles() === 'claude' || (touchScreen() && !!T3.why()) || (!talk && !c.th && !c.talk0));
    v.box.hidden = off;
    if (off) { v.menu = v.agents = false; return; }
    const no = talk ? cannot(p) : c.talk0 ? 'x' : T3.why(), shut = !no && T3.closed(), busy = !talk && !!(c.run || c.bg) && !c.ask;
    const less = !!no || (c && !!c.ask), n = less && no !== 'x' ? 0 : SendLater.of(p.id).length;
    if (less) v.menu = false;
    if (!v.menu) SendLater.shut();
    if (no) v.agents = false;
    fill(v, 'over', JSON.stringify([shut, quiet]), () => (!shut && !quiet ? null : [
      shut ? h('p', { class: 'ch-shut' }, h('span', { class: 'ch-shut-ic', 'aria-hidden': 'true', html: iconSvg('tCritical', 16) }), h('span', null, 'T3 is closed. What you write waits here.'), h('button', { id: 'chOpenApp-' + v.size, class: 'btn btn-small', type: 'button', title: 'Opens T3', onclick: () => T3.follow(T3.T3_WINDOW) }, 'Open T3')) : null,
      quiet ? h('p', { class: 'ch-newhead' }, h('b', null, 'New talk'), h('span', null, 'a conversation of its own, with no task')) : null]));
    const say = c && c.ask ? 'Answer, or pick one above' : p.desk ? 'Tell ' + firstName(p) + ' anything' : talk ? 'Ask ' + firstName(p) + ' something new' : 'Message ' + firstName(p);
    const dk = draftKey(v), text = drafts.get(dk) || '', waits = ChatFiles.strip(dk);
    fill(v, 'files', waits.sig, waits.make);
    v.ta.placeholder = waits.sig ? ChatFiles.hint(dk) : say; v.ta.setAttribute('aria-label', say); v.ta.disabled = !!no && no !== 'x';       // while T3 starts a new talk you can write on, and send once it has it
    if (v.sig.draft !== dk || (v.ta !== document.activeElement && v.ta.value !== text)) { v.sig.draft = dk; v.ta.value = text; }
    /* the three dots: Queue while Claude works, and the hours it can go at; beside them how many wait for theirs */
    const typed = !!(v.ta.value.trim() || ChatFiles.count(dk)), id = s => s + '-' + v.size, a = Attack.holds(p);
    fill(v, 'more', less && !n ? '' : JSON.stringify([p.id, less, busy, n, v.menu, ...(v.menu ? [typed, SendLater.formOf(), a, T3.able('sendsLater'), T3.watching(), SendLater.formOf() ? 0 : Math.floor(Date.now() / MIN)] : [])]), () => [
      n ? h('button', { id: id('chLater'), class: 'icon-btn sl-count', type: 'button', 'aria-label': plural(n, 'message waits', 'messages wait') + ' for later. See them', title: plural(n, 'message waits', 'messages wait') + ' for later', onclick: () => showWaits(v, true) }, h('span', { 'aria-hidden': 'true', html: iconSvg('mClock', 15) }), h('b', null, String(n))) : null,
      less ? null : h('button', { id: id('chMore'), class: 'icon-btn', type: 'button', 'aria-haspopup': 'menu', 'aria-expanded': String(v.menu), 'aria-label': 'More ways to send', title: busy ? 'Queue, or send later' : 'Send later', html: iconSvg('more', 15), onclick: () => { v.menu = !v.menu; v.agents = false; SendLater.shut(); draw(v); const q = v.menu && v.more.querySelector('[role="menuitem"]'); if (q) q.focus(); } }),
      v.menu ? h('div', { class: 'ch-menu sl-menu', role: 'menu' }, busy && !SendLater.formOf() ? h('button', { id: id('chQueue'), type: 'button', role: 'menuitem', onclick: () => { v.menu = false; press(v, 'queue'); } }, h('b', null, 'Queue'), h('span', null, 'Send it as the next turn, interrupting nothing')) : null, busy && !SendLater.formOf() ? h('div', { class: 'ch-cmd-rule', role: 'separator' }) : null,
        ...SendLater.menu(p, { id: id('slBox'), words: typed, redraw: () => draw(v), pick: when => { v.menu = false; press(v, '', when); } })) : null]);
    fill(v, 'wide', quiet && can() ? '1' : '', () => [sizeBtn(v)]);
    drawAgent(v, p, talk ? null : c, no);
    swap(v);
    grow(v);
  }
  /* The model and effort, under the box, as a bot: the building's own pick for a new talk, T3's own for a going conversation
     (Round 2, M2, 15, his note: "make me able to switch model like in T3"), its list opening at it. */
  function drawAgent(v, p, c, no) {
    const toggle = () => { v.agents = !v.agents; v.menu = false; draw(v); const f = v.agents ? v.under.querySelector('.oc-folder-opt.on, .oc-folder-opt') : v.under.querySelector('.bt-chip'); if (f) f.focus({ preventScroll: true }); };
    const models = T3.AGENTS.map(a => [a.id, a.label]), shut = back => { v.agents = false; draw(v); const b = back && v.under.querySelector('.bt-chip'); if (b) b.focus({ preventScroll: true }); };
    if (no && no !== 'x') { v.agents = false; fill(v, 'under', no, () => [h('p', { class: 'note ch-why-not' }, no + '.')]); return; }        // why nothing can be sent from here
    if (!c) {
      const f = folderOf(p);
      fill(v, 'under', no ? '' : JSON.stringify(['new', v.agents, f, T3.agentOf(p).id, T3.pickOf(p, f).label, v.agents ? models : 0]), () => T3.agentEls(p, f, { id: 'chAgent-' + v.size, open: v.agents, toggle, shut,
        onModel: () => draw(v), onEffort: () => shut(true), onCode: () => draw(v) }));
      return;
    }
    const a = no ? null : runsOn(c);
    if (!a) v.agents = false;
    const own = a ? accountOf(c) : '', pool = a ? T3.modelsOn(own) : [];      // its own account's models, whatever the city is on now
    fill(v, 'under', !a ? '' : JSON.stringify([c.key, v.agents, a, own, T3.accountName(own), v.agents ? pool.map(x => [x.id, x.label]) : 0]), () => {
      const row = pool.find(x => x.model === a.model), rows = pool.map(x => ({ id: x.id, label: x.label, title: x.hint }));
      if (!row) rows.unshift({ id: a.model, label: 'Claude ' + T3.shortOf(a.model), title: 'What it runs on now' });
      const btn = Bots.button({ model: a.model, effort: a.effort, code: a.ultracode }, { id: 'chAgent-' + v.size, open: v.agents, words: agentWords(a) + T3.onAccount(own), name: T3.agentFor(a.model), more: 'Click to pick what this conversation goes on with, from Claude’s next turn', onclick: toggle });
      return [h('div', { class: 'bt-line' }, btn), v.agents ? Bots.float(T3.agentCols({ rows, heads: ['Model' + T3.onAccount(own), 'Effort'], on: row ? row.id : a.model, efforts: row ? T3.effortsOf(row) : T3.EFFORTS, effort: a.effort, code: !row || T3.offersCode(row) ? { on: a.ultracode, set: x => pickAgent(c, { ultracode: x }) } : null,
        onModel: x => { const r = pool.find(y => y.id === x); if (r) pickAgent(c, { model: r.model, provider: r.provider }); }, onEffort: x => { v.agents = false; pickAgent(c, { effort: x }); const b = v.under.querySelector('.bt-chip'); if (b) b.focus({ preventScroll: true }); } }), btn, shut) : null];
    });
  }
  /* Send, or Stop while Claude works and nothing is typed (Round 2, M2, 14). */
  function swapBtn(go, c, text, off, files = 0) {
    const stop = !!(c && c.run && !c.ask && !text.trim() && !files), going = stop && c.th && stopping.has(c.th.id), s = stop ? 'stop' : 'send';
    if (go.dataset.s !== s) { go.dataset.s = s; go.innerHTML = iconSvg(stop ? 'stopSq' : 'plane', stop ? 14 : 18); go.classList.toggle('stop', stop); }
    go.disabled = !!off || !!going;
    const say = going ? 'Stopping' : stop ? 'Stop: ends Claude’s turn here' : c && c.ask ? 'Answer Claude' : c && (c.run || c.bg) ? 'Send: Claude reads it while it works' : 'Send';
    go.title = say; go.setAttribute('aria-label', stop ? (going ? 'Stopping' : 'Stop Claude') : say);
  }
  const swap = v => swapBtn(v.go, idle(v.c) ? null : v.c, v.ta.value, v.ta.disabled || !!(v.c && v.c.talk0), ChatFiles.count(draftKey(v)));
  /* The box grows with what is typed, the newest message kept in view over it. */
  function fit(t, max) { t.style.height = '0'; t.style.height = Math.min(t.scrollHeight + 4, max) + 'px'; }
  function grow(v) {
    if (!v.ta.offsetParent) return;
    const was = v.ta.style.height, stick = v.stick;
    fit(v.ta, v.size === 'full' ? 220 : 150);
    paint(v);
    if (was !== v.ta.style.height && stick) { v.flow.scrollTop = v.flow.scrollHeight; spot(v); }
  }
  /* The numbers of the pictures among your words show as squares: the words again, laid exactly over the field, whose own are
     see-through then (76-chatfiles.js). */
  function paint(v) {
    const text = v.ta.value, n = ChatFiles.count(draftKey(v)), on = !!n && ChatFiles.refs(text, n).length > 0;
    v.ink.classList.toggle('on', on);
    v.paint.replaceChildren(...(on ? [...ChatFiles.inked(text, n), '\u200B'] : []));
    if (on) { v.paint.style.width = v.ta.clientWidth + 'px'; v.paint.scrollTop = v.ta.scrollTop; }
  }
  function press(v, how = '', when = null) {
    const p = homeOf(v.pid);
    if (!p || v.ta.disabled) return;
    if (!v.ta.value.trim() && !ChatFiles.count(draftKey(v))) { v.ta.focus(); return; }
    give(v, (text, files) => { if (!when) return write(p, v.c, text, how, files); putAside(p, v.c, text, files, when); return true; });
  }
  /* What is in the box, words and files, to what takes it (to), which says whether it did; if not, it is all back. */
  function give(v, to) {
    const dk = draftKey(v), text = v.ta.value, wait = ChatFiles.saving(dk);      // one is still being read: it goes the moment that is done
    if (wait) { wait.then(() => { if (inView(v) && draftKey(v) === dk && !ChatFiles.saving(dk)) give(v, to); }); return; }
    const files = ChatFiles.claim(dk);
    drafts.delete(dk); v.ta.value = ''; v.menu = v.agents = false; v.stick = true;
    if (!to(text, files)) { drafts.set(dk, text); v.ta.value = text; ChatFiles.giveBack(dk, files); }
    focusBox(v);
  }
  /* The box of the secretary's panel, for what stands over it there (79-secretary.js). */
  const sideBox = {
    text: () => (side ? side.ta.value : ''),
    files: () => (side ? ChatFiles.count(draftKey(side)) : 0),
    put: text => { drafts.set(draftKey(side), text); side.ta.value = text; refresh(); focusBox(side); side.ta.setSelectionRange(text.length, text.length); },
    send: () => press(side),
    give: to => give(side, to),
    waits: on => showWaits(side, on),
  };
  /* The box a picture pasted or dropped now goes to: this one's, while it takes what you write. */
  const takes = v => (inView(v) && !v.box.hidden && !v.ta.disabled ? draftKey(v) : '');
  function pasteIn(v, e) {
    if (v.cmd.contains(e.target)) return;                    // a command's form takes words alone
    const files = ChatFiles.pasted(e), key = files.length ? takes(v) : '';
    if (!key) return;
    e.preventDefault(); e.stopPropagation();
    ChatFiles.add(key, files);
    focusBox(v);
  }
  /* With the large panel open, a picture pasted anywhere goes to its box. */
  document.addEventListener('paste', e => { if (pop && !e.defaultPrevented && !Panel.isOpen() && !Confirm.isOpen() && !(e.target.closest && e.target.closest('input, textarea, [contenteditable]'))) pasteIn(full, e); });
  /* The words of a box, for the numbers in them: changed where they are typed, so Ctrl+Z still goes back over a number put in. */
  ChatFiles.over({
    get: key => drafts.get(key) || '',
    set: (key, text) => { if (text) drafts.set(key, text); else drafts.delete(key); for (const v of views()) if (inView(v) && draftKey(v) === key) { v.ta.value = text; grow(v); } },
    insert: (key, w) => {
      const v = [full, mid, side].find(x => (x !== full || pop) && inView(x) && draftKey(x) === key);
      if (!v) return;
      const t = v.ta, a = t.selectionStart, z = t.selectionEnd, x = (a && /[^\s(]/.test(t.value[a - 1]) ? ' ' : '') + w + (/[\s.,;:!?)]/.test(t.value[z] || '') ? '' : ' ');
      t.focus({ preventScroll: true });
      if (!document.execCommand('insertText', false, x)) { t.setRangeText(x, a, z, 'end'); t.dispatchEvent(new Event('input')); }
    },
    moved: () => refresh(),
  });
  function boxKey(v, e) {
    const t = v.ta, back = e.key === 'Backspace', n = back || e.key === 'Delete' ? ChatFiles.count(draftKey(v)) : 0;
    if (n && t.selectionStart === t.selectionEnd && !e.ctrlKey && !e.altKey && !e.metaKey) { const r = ChatFiles.refAt(t.value, t.selectionStart, back, n); if (r) t.setSelectionRange(r[0], r[1]); }      // a number goes whole
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); e.stopPropagation(); press(v, e.ctrlKey || e.metaKey ? 'queue' : ''); }
  }
  /* Esc: a list open under the box first; then the large view closes, and inside the building it only leaves the box. */
  function viewKey(v, e) {
    if (e.key !== 'Escape') return;
    if (v.cmds) { showCmds(v, false); e.preventDefault(); e.stopPropagation(); return; }
    if (!v.wait.hidden) {                                    // the screen of what waits: a message's times first, then back to the conversation
      const to = SendLater.esc(v.size);
      if (to) { draw(v); const b = document.getElementById(to); if (b) b.focus({ preventScroll: true }); }
      else if (v.later) showWaits(v, false);
      else if (v.size === 'full') closeFull();
      else if (v.size === 'side') Secretary.esc();
      else return;
      e.preventDefault(); e.stopPropagation(); return;
    }
    if (v.menu && SendLater.formOf()) { SendLater.shut(); draw(v); const b = document.getElementById('slBox-' + v.size + 'Pick'); if (b) b.focus({ preventScroll: true }); e.preventDefault(); e.stopPropagation(); return; }
    const shut = v.agents || v.menu;
    if (shut) { const id = v.agents ? 'chAgent-' : 'chMore-'; v.menu = v.agents = false; draw(v); const b = document.getElementById(id + v.size); if (b) b.focus({ preventScroll: true }); }
    else if (v.size === 'full') { if (FullView.docked()) FullView.escape(); else closeFull(); }   // the side bar is a layer of its own
    else if (v.size === 'side') Secretary.esc();
    else if (e.target === v.ta) { const r = v.root.closest('#pv'); if (r) r.focus({ preventScroll: true }); else v.ta.blur(); }
    else return;
    e.preventDefault(); e.stopPropagation();
  }
  const threadIn = v => (v.c && v.c.th ? v.c.th.id : '');
  function clicked(v, e) {
    if (ChatFiles.clicked(e) || ChatLinks.clicked(e, homeOf(v.pid), threadIn(v))) return;
    const b = e.target.closest('button');
    if (!b) return;
    const d = b.dataset;
    if (d.fold) flip(v, d.fold);
    else if (b.classList.contains('ch-all')) { const row = b.closest('.ch-row'), k = [...v.blocks].find(([, x]) => x.el === row); if (k) flip(v, v.c.key + k[0]); }
    else if (b.classList.contains('ch-again')) again(d.sent);
    else if (b.classList.contains('ch-forget')) forget(d.sent);
  }
  /* A fold opened or closed leaves the messages where they are. */
  function flip(v, k) {
    if (opened.has(k)) opened.delete(k); else opened.add(k);
    const top = v.flow.scrollTop;
    v.stick = false;
    draw(v);
    v.flow.scrollTop = top;
    spot(v);
  }
  const focusBox = v => { if (inView(v) && v.wait.hidden && !v.ta.disabled && !v.box.hidden) v.ta.focus({ preventScroll: true }); };
  document.addEventListener('pointerdown', e => {
    for (const v of views()) if (inView(v) && ((v.menu && !v.more.contains(e.target)) || (v.agents && !v.under.contains(e.target)) || (v.cmds && !v.cmd.contains(e.target)))) { v.menu = v.agents = v.cmds = false; draw(v); }
  }, true);

  /* ---------- where it shows ---------- */
  let mid = null, full = null, side = null, pop = null, back = null;
  /* Inside the building, across its whole width (Round 2, M1, 1). The view is drawn whole again on every change there, so
     the panel is the same one each time, put back where it was once it stands in the page again (settle). */
  function card(p, onPick) {
    if (!mid) mid = makeView('mid');
    const a = document.activeElement;
    mid.had = mid.root.contains(a) ? { el: a, sel: a.matches('textarea, input[type=text]') ? [a.selectionStart, a.selectionEnd] : null } : null;
    if (mid.pid !== p.id) { mid.pid = p.id; mid.key = null; mid.sig = {}; mid.menu = mid.agents = mid.cmds = mid.later = false; mid.form = null; mid.stick = true; mid.top = mid.listTop = mid.listLeft = 0; }
    mid.onPick = onPick;
    mid.first = !mid.root.isConnected; draw(mid); mid.first = false;
    mid.place = [mid.stick, mid.top, mid.listTop, mid.listLeft];                // its scrolling, which the page takes away with it
    return h('div', { id: 'pvLeader', class: 'ch-card' }, mid.root);
  }
  /* Stepping into a building: its leader says hello, and what is new there. */
  function stepIn() { if (!mid) mid = makeView('mid'); mid.stepped = 'draw'; }
  function settle() {
    if (!inView(mid)) return;
    const [stick, top, lt, ll] = mid.place || [true, 0, 0, 0], g = mid.had;
    grow(mid);
    mid.flow.scrollTop = stick ? mid.flow.scrollHeight : top;
    mid.list.scrollTop = lt; mid.list.scrollLeft = ll; mid.listTop = lt; mid.listLeft = ll;
    spot(mid);
    showTile(mid);
    mid.had = null;
    speakUp(mid);
    if (g && g.el.isConnected && !mid.root.contains(document.activeElement)) { g.el.focus({ preventScroll: true }); if (g.sel) try { g.el.setSelectionRange(...g.sel); } catch (e) { /* its words changed */ } }
    seeing();
  }
  /* The secretary's side panel: hers to open, close and fill (79-secretary.js), with its view drawn here. on: a row's key,
     'new', or '' for what she would show first. */
  function openSide(on = '') {
    if (!side) side = makeView('side');
    const fresh = side.pid !== Secretary.ID;
    side.pid = Secretary.ID;
    if (fresh) { side.key = null; side.sig = {}; side.menu = side.agents = side.later = false; side.stick = true; }
    if (on) at.set(Secretary.ID, on); else if (fresh) at.delete(Secretary.ID);
    return side;
  }
  function drawSide(first = false) { if (!inView(side)) return; side.first = first; draw(side); side.first = false; if (first) seeing(); }
  function closeSide() { if (!side) return; side.pid = ''; LeaderVoice.check(); seeing(); }

  /* Large, over the city (2): Esc, its x, a click outside or Shift and the key left of 1 closes it, what is typed kept. */
  function openFull(p) {
    if (!p) return;
    talkedTo(p.id);
    if (!full) full = makeView('full');
    if (pop && full.pid !== p.id) FullView.undock();          // another building's note or task does not stay beside it
    if (full.pid !== p.id || !pop) { full.pid = p.id; full.key = null; full.sig = {}; full.menu = full.agents = full.cmds = full.later = false; full.form = null; full.stick = true; full.listTop = full.listLeft = 0; }
    if (!pop) {
      back = placeOf();
      const m = h('div', { class: 'modal panel ch-modal', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'The conversations of ' + p.name }, h('div', { class: 'ch-col' }, full.root));
      trapTab(m);
      pop = h('div', { class: 'backdrop ch-pop', onmousedown: e => { if (e.target === pop) closeFull(); } }, m);
      document.body.append(pop);
    }
    pop.firstChild.setAttribute('aria-label', 'The conversations of ' + p.name);
    full.first = true; draw(full); full.first = false;
    if (full.flow.querySelector('.rr')) { reveal(full, '.rr'); spot(full); }
    showTile(full); focusBox(full); seeing();
  }
  function closeFull(refocus = true) {
    if (ChatFiles.close()) return true;                      // a picture open over it goes first
    if (!pop) return false;
    FullView.undock();                                       // a note or a task beside it is kept first
    const pid = full.pid;
    pop.remove(); pop = null; full.pid = '';
    if (!FullView.shows(pid) && Bubble.openId() !== pid) release(pid);
    refresh();
    LeaderVoice.check();
    if (refocus) { const pl = back; if (pl && pl.el.isConnected) pl.el.focus({ preventScroll: true }); focusBack(pl); }
    back = null;
    seeing();
    return true;
  }
  /* A conversation by its T3 thread, from wherever its button is: a task's row, its panel, an attack. */
  function openThread(p, th, t = null) {
    if (!p || !th || !th.id) return;
    if (Secretary.has(th.id)) { Secretary.show('t:' + th.id, th); return; }        // one of hers, as where a task was added
    const key = 't:' + th.id;
    if (!convs(p).some(c => c.key === key)) keepHere(p.id, th, t);
    at.set(p.id, key);
    openFull(p);
  }
  /* The same, with words put in its box for you to finish: nothing goes by itself, and what is typed there already stays. */
  function askThread(p, th, t, words) {
    const dk = p.id + '|t:' + th.id, had = drafts.get(dk) || '';
    if (!had.includes(words.trim())) drafts.set(dk, (had.trim() ? had.replace(/\s*$/, '\n') : '') + words);
    for (const v of views()) v.sig.draft = null;
    openThread(p, th, t);
    focusBox(full);
    if (document.activeElement === full.ta) full.ta.setSelectionRange(full.ta.value.length, full.ta.value.length);
  }
  /* A page of the leader's news, by its group; none, and the building opens on what needs you. */
  function openPage(p, gk = '') {
    const c = gk ? convs(p).find(x => x.pages.some(pg => pg.gk === gk)) : null;
    if (c) at.set(p.id, c.key);
    openFull(p);
  }
  function refresh() {
    for (const v of views()) if (inView(v)) draw(v);
    if (inView(mid) || inView(side) || pop) seeing();
    Secretary.paint();                                       // how many of hers wait, on her button
  }
  /* Something you did: every place that shows it. */
  function moved() {
    refresh();
    if (Bubble.isOpen()) Bubble.refresh();
    if (News.isShowing()) News.redraw();
  }
  /* A building closed: it opens on what needs you next time. */
  function release(pid) {
    if (pop && full.pid === pid) return;
    at.delete(pid); kept.delete(pid); last.delete(pid);
    if (mid && mid.pid === pid && !mid.root.isConnected) mid.pid = '';
    seeing();
  }
  /* Which conversations are in view, for the watcher to follow closely: the large one, the one inside the building, the
     secretary's, then the map's. */
  const small = new Map();
  function seeing() {
    const ids = [pop ? full : null, inView(mid) ? mid : null, inView(side) ? side : null].map(v => (v && v.c && v.c.th ? v.c.th.id : ''));
    if (Bubble.isOpen() && !FullView.isOpen()) ids.push(small.get('card') || '');
    if (News.isShowing()) ids.push(small.get('say') || '');
    T3.viewChats(ids.filter(Boolean));
  }
  T3.onChat(ids => {
    for (const id of ids) heardOf(id);
    refresh();
    if (Bubble.isOpen() && ids.includes(small.get('card'))) Bubble.refresh();
    if (News.isShowing() && ids.includes(small.get('say'))) News.redraw();
  });
  setInterval(() => {                                        // the words that count minutes, and what waits for an answer
    for (const id of [...stopping.keys(), ...picked.keys()]) heardOf(id);
    if (!document.hidden) { refresh(); seeing(); }
  }, 10e3);

  /* ---------- Shift and the key left of 1 (Round 1, X1): opens the large view and closes it ---------- */
  /* The building it opens: the one you are inside, the one picked on the map, the Attack panel's, else the one last talked
     to. In a field with words it types its own character. */
  function target() {
    const inn = FullView.live() ? getProject(FullView.currentId()) : null, on = getProject(App.selectedId), atk = Attack.isOpen() ? getProject(Attack.building()) : null;
    return inn || atk || on || lastTalked() || DB.projects.find(p => ClaudeWork.sessionsOf(p).length) || null;
  }
  /* A field that takes the key as a letter: any with words in it, and any but the box of a conversation with none. */
  function writes() {
    const a = document.activeElement, field = a && (a.isContentEditable || a.tagName === 'TEXTAREA' || a.tagName === 'SELECT' || (a.tagName === 'INPUT' && !/^(checkbox|radio|button|range)$/.test(a.type)));
    return !!field && !(a.classList.contains('ch-in-box') && !a.value.trim());
  }
  document.addEventListener('keydown', e => {
    if (e.code !== 'Backquote' || !e.shiftKey || e.ctrlKey || e.altKey || e.metaKey || e.repeat || !can() || writes()) return;
    if (Panel.isOpen() || Confirm.isOpen() || QuickAdd.isOpen()) return;
    e.preventDefault();
    if (pop) { closeFull(); return; }
    const p = target();
    if (p) openFull(p); else toast('Pick a building first: its leader answers there.');
  });

  /* ---------- small, on the map: the status card and the leader's bubble (Round 2, M3, 16) ---------- */
  function ofPage(p, pg) {
    const go = pg.go ? pg.go() : null, th = go && go.th && go.th.id ? go.th : null;
    return tell(p, { key: th ? 't:' + th.id : 'g:' + pg.gk, pid: p.id, th, pages: [pg], kept: null, talk0: null, news: null });
  }
  /* Claude's last message, cut, a click opening the conversation large, and what you wrote since under it. */
  function lastEl(c, where) {
    small.set(where, c.th ? c.th.id : '');
    setTimeout(seeing, 0);
    settleSent(c);
    const p = getProject(c.pid), items = c.doc ? c.doc.items : [], said = [...items].reverse().find(i => i.by === 'claude');
    const seen = c.w && T3.lastOf(c.w) ? { text: T3.lastOf(c.w), at: (c.w.last && c.w.last.at) || 0 } : null;
    const got = said && (!seen || said.at >= seen.at) ? said : seen || (c.s && c.s.reply ? { text: c.s.reply, at: c.s.at } : null);
    const own = [...items.filter(i => i.by !== 'claude' && (foldOf(i) === null || foldOf(i).cmd)).map(i => ({ cm: Commands.readBack(p, i.text), text: ownWords(i) || ChatFiles.say(ChatFiles.held(i)), at: i.at, mark: i.read ? 'two' : 'one' })),
      ...mineIn(c).map(e => ({ cm: e.body ? Commands.readBack(p, e.body) : null, text: (e.kind === 'answer' ? e.qs.map(q => q.a).join(', ') : e.text) || ChatFiles.say(e.files || []), at: e.at, mark: e.kind === 'answer' && e.st === 'one' ? 'two' : e.st, id: e.id }))].sort((a, b) => a.at - b.at).pop();
    const mine = own && (!got || own.at > got.at) ? own : null;
    if (!got && !mine) return null;
    const open = e => { if (e.target.closest('a, button') || (e.type === 'keydown' && e.key !== 'Enter')) return; e.preventDefault(); e.stopPropagation(); if (where === 'say') News.hide(); openPage(p, c.pages[0].gk); };
    const cut = b => { const x = b.querySelector('.ch-b'), t = b.querySelector('.ch-text'); x.classList.add('ch-cut'); requestAnimationFrame(() => x.classList.toggle('more', t.scrollHeight > t.clientHeight + 3)); if (can()) { x.setAttribute('role', 'button'); x.tabIndex = 0; x.title = 'Open the conversation'; x.addEventListener('click', open); x.addEventListener('keydown', open); } return b; };
    const notSent = mine => (mine.mark === 'bad' ? h('div', { class: 'ch-bad' }, h('span', null, 'Not sent.'), h('button', { class: 'btn btn-small', type: 'button', onclick: e => { e.stopPropagation(); again(mine.id); } }, 'Send it')) : null);
    const id = c.th ? c.th.id : '';
    return h('div', { class: 'ch-small', onclick: e => ChatLinks.clicked(e, p, id), onpointerover: e => ChatLinks.pointed(e, id) }, got ? cut(bubbleEl({ kids: [md(got.text)], text: got.text, time: got.at, cls: 'noface' })) : null,
      mine ? (mine.cm ? commandEl(mine.cm, { time: mine.at, mark: mine.mark, cls: 'noface', foot: notSent(mine) })
        : bubbleEl({ mine: true, kids: wordsOf(cutWord(mine.text, 240)), text: mine.text, time: mine.at, mark: mine.mark, cls: 'noface', foot: notSent(mine) })) : null);
  }
  function boxEl(c, where) {
    if (!c.th || !c.th.env || c.approval || c.hookAsks || touchScreen() || !can()) return null;
    const p = getProject(c.pid), dk = c.pid + '|' + c.key, say = c.ask ? 'Answer, or pick one above' : 'Message ' + firstName(p);
    const go = h('button', { id: 'chSend-' + where, class: 'ch-send', type: 'button', onclick: e => { e.stopPropagation(); if (go.dataset.s === 'stop') halt(c).then(moved); else press2(); } });
    const ta = h('textarea', { id: 'chText-' + where, class: 'field ch-in-box', rows: '1', dir: 'auto', maxlength: '20000', placeholder: say, 'aria-label': say,
      oninput: () => { drafts.set(dk, ta.value); fit(ta, 110); swapBtn(go, c, ta.value, false); }, onkeydown: e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); e.stopPropagation(); press2(e.ctrlKey || e.metaKey ? 'queue' : ''); } } });
    const press2 = (how = '') => { const text = ta.value; if (!text.trim()) { ta.focus(); return; } drafts.delete(dk); ta.value = ''; if (!write(p, c, text, how)) drafts.set(dk, text); const t = document.getElementById('chText-' + where); if (t) t.focus({ preventScroll: true }); };
    ta.value = drafts.get(dk) || '';
    swapBtn(go, c, ta.value, false);
    if (ta.value) requestAnimationFrame(() => fit(ta, 110));
    return h('div', { class: 'ch-box ch-box-small' }, h('div', { class: 'ch-box-row' }, ta, go));
  }

  /* The faint pattern behind the messages: the city's own icons, as a chat's wallpaper. */
  function wallpaper() {
    const names = ['attack', 'flag', 'star', 'moon', 'car', 'tick', 'bulb', 'door', 'shiftCreate', 'chat', 'flame', 'trophy', 'camera', 'pin', 'repeat', 'leader'].filter(n => ICONS[n]), W = 264, cv = document.createElement('canvas'), g = cv.getContext('2d');
    cv.width = cv.height = W; g.fillStyle = 'rgba(200, 186, 235, .05)';
    names.forEach((n, i) => { const x0 = (i % 4) * 66 + 14 + ((i >> 2) % 2 ? 26 : 0), y0 = (i >> 2) * 66 + 18 + (i % 2 ? 14 : 0); ICONS[n].forEach((row, y) => [...row].forEach((ch, x) => { if (ch === '#') g.fillRect((x0 + x * 2) % W, y0 + y * 2, 2, 2); })); });
    document.documentElement.style.setProperty('--ch-bg', 'url(' + cv.toDataURL() + ')');
  }

  return { can, card, stepIn, settle, still, ended: p => ended(p), refresh, release, openFull, closeFull, openThread, askThread, openPage, answered, ofPage, lastEl, askEl, boxEl, isFull: () => !!pop, isIn: pid => (!!pop && full.pid === pid) || (inView(side) && side.pid === pid),
    openSide, drawSide, closeSide, writes, entry, write, held: i => ({ text: ownWords(i), files: ChatFiles.held(i), fold: foldOf(i) }), answersIn: id => sent.filter(e => e.kind === 'answer' && e.thread === id && e.st !== 'bad'), focusSide: () => focusBox(side), sideBox, closes, closeTip, unheard, drop: (pid, key) => drop(homeOf(pid), key), rows: pid => convs(homeOf(pid)),      // the secretary's side panel
    needs: c => c.kind === 'you' && !onlyTick(c) && !subs(c).some(x => x.moment === 'round'),      // it asks you something, past a tick or a round (79-away.js)
    at: pid => at.get(pid) || '', select: (pid, key) => select(homeOf(pid), key), drop0: id => forget(id), ui: { bubbleEl, wordsOf, faceEl, markEl, when },
    _test: { foldOf, ownWords, message, model: pid => { const m = model(homeOf(pid)); return { quiet: m.quiet, on: m.c ? m.c.key : at.get(pid) || '', rows: m.cs.map(c => ({ key: c.key, kind: c.kind, grp: c.grp, name: c.news ? lineText(c) : c.name, state: c.state, line: c.line, run: !!c.run, bg: !!c.bg, dot: !!c.dot })) }; },
      sent: () => JSON.parse(JSON.stringify(sent)), acted: () => { actedAt = Date.now(); }, view: s => (s === 'full' ? full : s === 'side' ? side : mid), forget: () => { editSent(() => { sent = []; }); at.clear(); kept.clear(); drafts.clear(); picks.clear(); pickFiles.clear(); opened.clear(); ChatFiles._test.clear(); SendLater._test.clear(); for (const v of [mid, full, side]) if (v) v.later = false; } } };
})();
