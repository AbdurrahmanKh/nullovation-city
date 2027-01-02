/* The leaders' news (Leader UX, piece 3, 0.1.59): each leader brings its own buildings' news, news nobody else gives,
   in the shared lines (LEADER_LINES); Proxima brings the news of a building with no leader, in the same lines. Gus and
   Proxima keep their own jobs. Designed in Leader UX, Rounds 1 to 4:
   - The moments (M1): behind its pace, due today, one task from done, Claude's additions and rounds, Claude waiting,
     asking first or stopped on an error open a bubble by themselves; Claude finishing, a round's answers and the week
     wait with their leader. A street party, Claude working and the greeting are not news.
   - The side bar's News section (N1, N3, G1, D1) replaces Urgent and Gus's part: Gus while the city has garbage, then
     each leader with news waiting, then Proxima for the buildings with none, each a face with ! for one item or a
     count for several. A click opens its bubble; each waiting face has its own dismiss; there is no Dismiss all.
   - The bubble (B1, N3) speaks where Gus and Proxima do, at the map's top left: the face at 100 px, the name in its
     color, the building, lit on the map while it shows, and Go to it. Several at once share one bubble, 1 of N with
     Next, the most pressing first. Gus and Proxima speak first. A bubble that opened by itself closes after 14 seconds
     and leaves what it held waiting; one opened by a click stays until closed.
   - Reading (D1): an item is read once its bubble showed it and was closed, or Next went past it. Opening a
     building's status card reads its news too: the card says it, and keeps saying it while it stays open.
     Since 0.3.32 (Messages Stay, Round 1, his task "Messages stay until addressed") seeing is no longer reading:
     a message stays until you act on it (a button that settles it, its x, Dismiss on the face) or until it is no
     longer true (G1, every row: "It goes by itself"). Only the week's goes once a card shows it (W1). Nothing goes
     on a clock or a reload: what Claude sent stays while its message does, and a send held while T3 is closed and a
     street party survive a reload. No message says when it goes (S1: "No, its line is enough").
   - Claude's reports (0.1.68, Claude's News on the Status Card, Round 1): an update Claude sends is one report, said
     under the finish of the task it reports on (A1): the finish, Claude's summary in its own words (C2), then a short
     line for each part with its own buttons, Read and Undo for what it added, Tick it, Apply and Dismiss for what it
     asks (A2). An update whose session still works waits for its finish; one with no finish to sit under is said on
     its own, as before. Tick it shows when Claude asks to tick the task off, and on a finish with no update (B3).
   Kept in this browser (nullovation-city:news): nothing new in the city. Undo, for Claude's additions, lasts while the
   page stays open, as a toast's does. */
/* One Leader Card (0.1.96, One Leader Card, Rounds 1 and 2): the leader's bubble, the status card and the leader card
   are one card in three places, the same in each; the leader card adds what Claude did whole (S2).
   - Types (T1, M1): every message has one, with its icon and a small change of color: Critical, Need Approval and Your
     Answer red, Decision Wizard green, Heads up yellow, Attachment violet, News grey. News has no buttons.
   - One page per type (M2): a finish with updates is a page for what needs your OK, one for each round, one for what
     Claude added and one for the finish itself, never one mixed message. Pages come in the types' order, "< 1 / 4 >",
     with a red dot on the arrow toward a page not seen yet. The task a page is about has its own line, which stays put
     as you page; the words say "this task" (W1).
   - The x (X1): every page has one. On an ask (what needs your OK, your answer, T3 closed) it takes it off the bubble
     and the status card, and it waits on the leader card until answered; on the rest it takes the page away. Dismiss
     is No (X1a). The bubble has Minimize, which leaves its pages waiting in News, and no longer closes by itself (X2).
   - What opens the bubble by itself (the triggers list he approved): Critical, Need Approval, Your Answer, a round
     attached, and Heads up. What Claude added, a round's answers, and News wait in News. */
/* One page per conversation (0.2.13, Leaders Main Box, Rounds 3 and 4: "fewer messages, more logical flow"): the pages
   above are put together into groups, and each group is one page.
   - Claude's conversation on a task is one page (MG1, C2): its head line (at work, waiting, stopped, handed back), then
     each part with its type's icon and its own buttons, in the types' order: what it asks, T3 closed, its round with
     your answers, what it added; then Claude's last message and the reply box. The label is the most pressing part.
     A new turn takes the page over: what still waits on you stays on it, what the last turn added leaves it (C2a).
   - Your answers are in, and a send held while T3 is closed, join Claude's page on their task (MG2); the building's
     news on one task (behind its pace, due today, one task from done, the week) shares a page of its own (MG3).
   - After you act, a page whose label changed takes its new place at once, and the card shows the page that came
     next (MG1a). A tick ends a turn's page, unless something on it still waits on you (C1).
   - Waits on you: a change to OK, Claude's question or its wait, a send held while T3 is closed, a round whose Done is
     still to press. The x keeps a page with any of them on the leader card (r4); Check T3 and the task's title take
     nothing away (r2, r3). */
/* The Leader's Terminal (Rounds 1 and 2): inside the building and large over the city the pages are conversations, whole,
   in the leader's panel (77-chat.js), which asks here for a building's pages (pagesFor), what waits on each (partsOf)
   and the thread it is in (go). On the map the status card and the bubble keep a page at a time, now a small view of
   the same conversation: Claude's last message, a click opening it, what needs you, and the box to answer in. */
const NEWS_TYPES = {
  critical: { name: 'Critical', color: '#FF4D5E', icon: 'tCritical' },
  approval: { name: 'Need Approval', color: '#FF4D5E', icon: 'tApproval' },
  answer: { name: 'Your Answer', color: '#FF4D5E', icon: 'tAnswer' },
  wizard: { name: 'Decision Wizard', color: '#74C997', icon: 'tWizard' },
  headsup: { name: 'Heads up', color: '#FFE03D', icon: 'tHeadsup' },
  attach: { name: 'Attachment', color: '#B58CFF', icon: 'tAttach' },
  review: { name: 'Review', color: '#6CCBF5', icon: 'review' },                   // what a second Claude read (Extra Review, Round 2, part 6)
  news: { name: 'News', color: '#A39BBD', icon: 'tNews' },
};
const NEWS_TYPE_ORDER = Object.keys(NEWS_TYPES);
/* A moment's type: a wait for a question or a form is your answer, any other wait an approval. */
function newsType(moment, v = {}) {
  if (moment === 'failed' || moment === 't3closed') return 'critical';
  if (moment === 'asks' || moment === 'back') return 'approval';
  if (moment === 'waiting') return v && (v.wait === 'question' || v.wait === 'form' || v.asking) ? 'answer' : 'approval';
  if (moment === 'round' || moment === 'answers') return 'wizard';
  if (/^(behind|due)/.test(moment) || moment === 'back_none' || moment === 'nothing') return 'headsup';
  if (moment === 'review') return 'review';
  if (moment === 'added') return 'attach';
  return 'news';
}
const NEWS_OPENS = new Set(['behind', 'behind_more', 'behind_day', 'due', 'due_many', 'round', 'waiting', 'asks', 'failed', 't3closed', 'back', 'back_none', 'nothing']);
const NEWS_CLAUDE = new Set(['waiting', 'failed', 'finished', 'asks']);
/* What a card showing a message does with it (0.3.32, Messages Stay, Round 1): the week's is read, as before (W1,
   "Once I've seen it"); every other message is only marked seen and shown, so it stays in News until you act on it or
   it is no longer true. */
const NEWS_ON_SIGHT = new Set(['week', 'week_quiet']);
/* How far behind a building is (M1): its pace one period behind (the bubble yellow), two or more (red), or a day
   without a tick under Work until finished (red). Work until finished's yellow is a fresh tick, not behind. */
function behindLevel(p, now = Date.now()) {
  const sys = p.urgency && p.urgency.system, u = urgencyOf(p, now);
  if (sys === 'pace') return u.system === 'red' ? 2 : u.system === 'yellow' ? 1 : 0;
  if (sys === 'finish') return u.system === 'red' ? 3 : 0;
  return 0;
}
const BEHIND_MOMENT = { 1: 'behind', 2: 'behind_more', 3: 'behind_day' };
/* The task a line points to: the next one, else any open task. */
const newsTask = p => nextTask(p) || openTasks(p)[0] || null;

const News = (() => {
  const KEY = 'nullovation-city:news', ROOM_KEY = 'nullovation-city:news-room', SAY_MS = 14000, KEEP_RAISED = 21 * 86400e3;
  /* A report no message holds lasts as long as a finish shows on the status card (12 hours); one a message holds, or
     whose change still asks first, stays with it (0.3.32, Messages Stay: nothing goes on a clock). An update finds the
     finish of its task within 10 minutes, and one that names no task the one finish of the last 2 minutes. */
  const REPORT_KEEP = 13 * 3600e3, FIN_NEAR = 10 * 60e3, FIN_JUST = 2 * 60e3;
  /* rdone (0.2.13): the rounds Done was pressed for, by task and round, so the round's part goes everywhere at once */
  /* later (Stuck Rounds, Round 1): the rounds left for later, the same way, apart from Done's, which never come back:
     { at, th } while one is left, and back once it returned, so its thread settled before then leaves it no more */
  const fresh = () => ({ items: [], raised: {}, lvl: {}, dueDay: '', week: '', reports: [], hidden: {}, rdone: {}, later: {} });
  function load() {
    try {
      const v = JSON.parse(localStorage.getItem(KEY));
      if (v && typeof v === 'object' && Array.isArray(v.items)) { const o = Object.assign(fresh(), v); if (!Array.isArray(o.reports)) o.reports = []; for (const k of ['hidden', 'rdone', 'later']) if (!o[k] || typeof o[k] !== 'object') o[k] = {}; return o; }
    } catch (e) { /* a fresh start */ }
    return fresh();
  }
  let st = load(), started = false, sayMs = SAY_MS, flush = false;
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* this visit only */ } };
  /* Another tab with the city open changes the same store: read it again first, so neither undoes the other. */
  const edit = fn => { st = load(); const was = JSON.stringify(st), r = fn(); if (JSON.stringify(st) !== was) save(); return r; };
  const undos = new Map();                                   // an item's id: what its Undo takes back, while the page is open
  const held = new Map();                                    // a building's id: the news its status card or project view read

  /* ---------- who says it ---------- */
  const voiceOf = l => ({ k: 'ld:' + l.id, l, name: leaderName(l), role: l.role, color: l.color });
  /* A building's own leader; with none, whoever holds the buildings with no leader (Proxima until it is given to
     another), else the Worker, a leader's silhouette (0.2.15, Gus and Proxima as Leaders, Round 3, N1). */
  function speakerOf(p) {
    const l = p && leaderOf(p);
    if (l) return voiceOf(l);
    const s = holderOf('noleader');
    return s ? voiceOf(s) : { k: 'ld:' + WORKER.id, l: null, name: WORKER.name, role: WORKER.role, color: WORKER.color };
  }
  /* Who says an item: whoever holds wizard rounds says a round Claude attached on its own and a round's answers, for
     every building (Quill until it is given to another; 0.1.69, Leader Bubbles, Round 2, C1), and with no one in that
     position, the building's own leader (Round 2, W1); whoever holds the reviews says what they came to (Extra Review,
     Round 2, part 3); its building's leader, or its stand-in, the rest. */
  const speakerFor = it => { const r = it && (ROUND_MOMENTS.has(it.moment) ? holderOf('rounds') : it.moment === 'review' && holderOf('reviews')); return r ? voiceOf(r) : speakerOf(getProject(it.pid)); };
  /* A speaker's face; the Worker's is a leader's silhouette, in its grey. */
  const faceOf = (sp, size) => Leaders.face(sp.l || WORKER, size);
  const lineOf = it => leaderSay(it.moment, it.v);
  /* The most pressing first; among the same, a building's own leader before the one standing in for none, as in the
     side bar, then the oldest first. */
  const proximaSays = it => (leaderOf(getProject(it.pid)) ? 0 : 1);
  const sortItems = list => [...list].sort((a, b) => rankOf(a) - rankOf(b) || proximaSays(a) - proximaSays(b) || a.at - b.at);
  const live = () => st.items.filter(it => getProject(it.pid) && !heldGone(it) && !roundOver(it));
  /* A round's messages go with their round: one Done Answering closed, one another round took the place of, one taken
     off its task, and one whose task is gone (deleted, turned into a note, or left out of a new plan). Until 1.1.8 the
     last two stayed in Needs you with nothing to press and no x ("I cannot close this task"). They are only passed
     over while the page is open, so Undo brings them back with the task, and thrown away as the city opens (init). */
  function roundOver(it) {
    if (!ROUND_MOMENTS.has(it.moment)) return false;
    const p = getProject(it.pid), t = p && (it.ref && it.ref.tid ? p.todos.find(x => x.id === it.ref.tid) : taskFor(p, it));
    return !t || !t.round || roundDone(t) || isLater(t) || (!!it.v.round && it.v.round !== t.round.title);
  }

  /* ---------- raising news ---------- */
  function raise(p, moment, v, ref = {}, key = null) {
    if (!p || !LEADER_LINES[moment]) return null;
    /* a round Done Answering closed says nothing more (0.3.33): neither its answers again nor the round sent again */
    if (ROUND_MOMENTS.has(moment)) {
      const t = taskFor(p, { ref, v });
      if (roundDone(t) && !(v && v.round && v.round !== t.round.title)) return null;
      if (isLater(t)) { st.later[rdKey(t)].back = Date.now(); setAside(t, false); }    // word of a round left for later: it is back
    }
    const now = Date.now(), it = { id: uid('nw'), key: key || moment + ':' + p.id + ':' + now, pid: p.id, moment, v, ref, at: now, popped: false };
    /* a round's answers are one message, its count brought up to date in place (One Leader Card, Round 1, T1: "only 7
       out of 14 should be updated"), still unread if it was */
    const was = moment === 'answers' && st.items.find(x => x.key === it.key);
    if (was) { was.v = v; was.ref = ref; st.raised[it.key] = now; return was; }
    st.items = st.items.filter(x => x.key !== it.key);      // the same news again replaces the one waiting
    delete st.hidden[it.key];                                // and shows again where its x took it away
    st.items.push(it);
    st.raised[it.key] = now;
    return it;
  }
  const wasRaised = key => st.raised[key] != null;
  function after() {
    endAllTicked();
    renderSection();
    Bubble.refresh();
    Leaders.redrawCard();
    if (typeof QuillScreen !== 'undefined') QuillScreen.refresh();
    /* news that joins the page on show, as your answers join their round's (0.2.16), draws it again: its line stays
       whole once said */
    if (bub) { prune(); if (bub) { const was = bub.list.length; grow(); if (bub && bub.list.length === was) draw(); } } else pumpSoon();
  }
  /* A page whose news stopped being true (back on pace, nothing due today any more), or was read on its card, leaves the
     open bubble; with none left, it closes. Since 0.1.96 a bubble no longer closes by itself, so it must. */
  function prune() {
    const cur = bub.list[bub.i], keep = bub.list.filter(e => resolve(e));
    if (keep.length === bub.list.length) return;
    if (!keep.length) { hide(); return; }
    bub.list = keep;
    bub.i = Math.max(0, Math.min(keep.indexOf(cur) >= 0 ? keep.indexOf(cur) : bub.i, keep.length - 1));
    draw();
  }
  const pumpSoon = () => { clearTimeout(waitT); waitT = setTimeout(pump, 30); };
  /* a send held while T3 is closed is news only while the page keeps it: gone after a reload, or once sent */
  const heldGone = it => it.moment === 't3closed' && !(typeof T3 !== 'undefined' && T3.held(it.ref && it.ref.held));
  /* What reads an item: its bubble went past it or closed, its card showed it, or its face was dismissed. */
  function readIds(ids) {
    const set = new Set(ids);
    if (!set.size) return;
    edit(() => { st.items = st.items.filter(x => !set.has(x.id)); });
    renderSection();
  }

  /* One add from outside: Claude's additions and rounds (the inbox), and a round's answers. Undo is kept for its item. */
  function add(p, moment, v, { ref = {}, key = null, undo = null } = {}) {
    const it = edit(() => raise(p, moment, v, ref, key));
    if (it && undo) undos.set(it.id, undo);
    if (it) after();
    return it;
  }

  /* Claude's reports kept (0.3.32, Messages Stay): one a message holds, one whose change still asks first, and one
     whose session still works on it stay, however old; the rest go once their finish's 12 hours are over. Until
     0.3.31 every report went after 13 hours, taking "Claude added ..." and Claude's summary with it, read or not. */
  /* What asks first is not known while there is a folder and Claude's changes in it were not read: not yet, or the city is
     not let to. None of it is over then. */
  const asksBlind = () => typeof ClaudeWork !== 'undefined' && typeof ClaudeInbox !== 'undefined' && !['off', 'unsupported'].includes(ClaudeWork.state()) && !ClaudeInbox.known();
  function keepReports(now) {
    const kept = new Set(st.items.flatMap(it => (it.ref ? [it.ref.report, ...(it.ref.reports || [])] : []).filter(Boolean)));
    const asks = new Set(typeof ClaudeInbox !== 'undefined' ? ClaudeInbox.pending().map(e => e.name) : []);
    st.reports = st.reports.filter(r => getProject(r.pid) && (kept.has(r.id) || (r.entry && (asks.has(r.entry) || asksBlind())) || (r.sid && !r.fin && !r.alone) || now - r.at < REPORT_KEEP));
  }
  /* ---------- the moments the city sees for itself: behind, due today, the week, and stale news ---------- */
  function check(now = Date.now()) {
    if (!started) return;
    let moved = false;
    const gone = [];                                         // news no longer true: it leaves the cards that hold it too (0.2.13)
    edit(() => {
      const today = ymd(now), wk = ymd(weekStartOf(now));
      const n0 = st.items.length;
      st.items = st.items.filter(it => getProject(it.pid));
      keepReports(now);                                     // Claude's reports: with their message, else gone with their finish's 12 hours
      for (const p of DB.projects) {
        /* behind its pace: on the change, and not when you picked the system or its days yourself */
        const lv = behindLevel(p, now), u = p.urgency || {}, cfg = [u.system, u.days, u.pickedAt].join(':'), old = st.lvl[p.id];
        if (!old || typeof old !== 'object') st.lvl[p.id] = { l: 0, cfg };            // first seen: behind already is news
        else if (old.cfg !== cfg) st.lvl[p.id] = { l: lv, cfg };                       // your own change is not
        const prev = st.lvl[p.id].l;
        if (lv !== prev) {
          const t = newsTask(p);
          if (lv && t && (prev === 0 || (lv === 2 && prev === 1) || (lv === 3) !== (prev === 3))) { raise(p, BEHIND_MOMENT[lv], { task: t.text }, { level: lv, tid: t.id }, 'behind:' + p.id); moved = true; }
          st.lvl[p.id].l = lv;
        }
        /* news that is no longer true goes, from News and from a card that holds it (UX inspection, F4.1: the tick
           that finishes a milestone takes its one task from done off the open card at once, where it stayed until the
           card closed) */
        const c = { lv, today, wk, due: dueToday(p, today), next: newsTask(p), moved: false };
        st.items = st.items.filter(it => it.pid !== p.id || trueNow(p, it, c) || (gone.push(it), false));
        const hl = held.get(p.id);
        if (hl) { const kept = hl.filter(it => trueNow(p, it, c)); if (kept.length !== hl.length) { held.set(p.id, kept); moved = true; } }
        if (c.moved) moved = true;
      }
      /* due today: the day's first open, one per building */
      if (st.dueDay !== today) {
        st.dueDay = today;
        for (const p of DB.projects) {
          const ts = dueToday(p, today);
          if (!ts.length) continue;
          raise(p, ts.length > 1 ? 'due_many' : 'due', { task: ts[0].text, n: ts.length }, { day: today, tid: ts[0].id }, 'due:' + p.id + ':' + today);
          moved = true;
        }
      }
      /* the week: the first open of a new Saturday-to-Friday week, one per building; the first week the city keeps
         news only starts counting */
      if (st.week !== wk) {
        const first = !st.week;
        st.week = wk;
        if (!first) {
          const ticks = typeof taskTicks === 'function' ? taskTicks(DB.projects, now) : [];
          const byP = typeof ticksByProject === 'function' ? ticksByProject(ticks, addDays(weekStartOf(now), -7), weekStartOf(now)) : [];
          for (const p of DB.projects) {
            const t = newsTask(p);
            if (!t) continue;
            const row = byP.find(r => r.p === p), n = row ? row.n : 0;
            raise(p, n ? 'week' : 'week_quiet', { n, task: t.text }, { week: wk, tid: t.id }, 'week:' + p.id + ':' + wk);
            moved = true;
          }
        }
      }
      for (const [k, at] of Object.entries(st.raised)) if (now - at > KEEP_RAISED) delete st.raised[k];
      for (const [k, at] of Object.entries(st.hidden)) if (now - at > KEEP_RAISED) delete st.hidden[k];
      /* a round's Done is kept while its task holds that round (0.3.33), so its messages never come back */
      const rounds = new Set(DB.projects.flatMap(p => p.todos.filter(t => t.round).map(rdKey)));
      for (const kept of [st.rdone, st.later]) for (const k of Object.keys(kept)) if (!rounds.has(k)) delete kept[k];
      keepReports(now);
      for (const id of Object.keys(st.lvl)) if (!getProject(id)) delete st.lvl[id];
      if (st.items.length !== n0) moved = true;
    });
    for (const it of gone) dropHeld(it.pid, it.id);
    if (moved) after(); else if (bub) prune();               // a task gone takes its round's page off the open bubble
  }
  /* Whether a building's news is still true: back on pace, nothing due today any more, a milestone no longer one task
     from done and last week's news in a new week are not. Since 0.2.13 due today and the week follow their task:
     ticked, the next one due, or the next task (Round 4, r5), takes its place (c.moved says so); the week with no task
     left goes. c holds the building's level, today, the week, what is due and its next task. */
  function trueNow(p, it, c) {
    if (it.moment.startsWith('behind')) return c.lv > 0 && (c.lv === 3) === (it.ref.level === 3);
    if (it.moment === 'due' || it.moment === 'due_many') {
      if (it.ref.day !== c.today || !c.due.length) return false;
      if (it.ref.tid !== c.due[0].id || it.v.n !== c.due.length) {
        it.moment = c.due.length > 1 ? 'due_many' : 'due'; it.v = { ...it.v, task: c.due[0].text, n: c.due.length }; it.ref.tid = c.due[0].id; c.moved = true;
      }
      return true;
    }
    if (it.moment === 'one_left') return oneLeft(p, it.ref.mid) != null;
    if (it.moment === 'review') return !!reviewedAttack(p, it);  // while the attack it is about is kept (1.0.24)
    /* a branch that came back asks until you keep it or throw it away, saying what is on it now; nothing to take, until an
       attack runs there after all (Take it from here, 75-oneclick.js) */
    if (it.moment === 'back') {
      const a = reviewedAttack(p, it), what = a && !a.end ? OneClick.backWords(a) : '';
      if (what && what !== it.v.what) { it.v = { ...it.v, what }; c.moved = true; }
      return !!what;
    }
    if (it.moment === 'nothing') return !Attack.runningOn(p);
    /* waves for an attack that newer ones replaced, or that were let go of, with nothing else on their page (1.0.23) */
    if (it.moment === 'added') { const rs = addRepsOf(it); return !rs.length || !rs.every(r => r.add && r.add.groups && !addLive(p, r.add)); }
    if (it.moment === 'week' || it.moment === 'week_quiet') {
      if (it.ref.week !== c.wk) return false;
      const t = taskFor(p, it);
      if (!t || !isOpenTask(t)) { if (!c.next) return false; it.v = { ...it.v, task: c.next.text }; it.ref.tid = c.next.id; c.moved = true; }
      return true;
    }
    return true;
  }
  const reviewedAttack = (p, it) => Reviews.recordBy(p, it.ref.attack);
  function dueToday(p, today = ymd()) {
    const pin = pinnedTask(p);
    const ts = openTasks(p).filter(t => t.due === today);
    return pin && ts.includes(pin) ? [pin, ...ts.filter(t => t !== pin)] : ts;
  }
  /* A milestone of two tasks or more, with no repeat, one task from done: its last open task. */
  function oneLeft(p, mid) {
    const m = (p.milestones || []).find(x => x.id === mid);
    const ts = p.todos.filter(t => t.milestoneId === mid);
    if (!m || ts.length < 2 || ts.some(t => t.repeat)) return null;
    const open = ts.filter(t => !t.done);
    return open.length === 1 ? { m, t: open[0] } : null;
  }
  /* A tick ends a turn's page (0.2.13, Round 4, C1): what a page that went held is read, so News keeps nothing of it.
     On the tick, and since 0.3.32 (Messages Stay) after a click on a page and whenever the news moves: a ticked task's
     page kept by what still waited on you ends once that is settled, and until 0.3.31 its card had read the rest of it
     already. Only Claude's news on a ticked task is looked at, so it costs nothing while there is none. */
  function endTicked(p) {
    const mine = shownOf(p.id).filter(it => CLAUDE_MOMENTS.has(it.moment) && isTicked(taskFor(p, it)));
    if (!mine.length) return false;
    const kept = new Set(pagesOf(p, shownOf(p.id), 'say').flatMap(pg => pg.items.map(it => it.id)));
    const ids = mine.filter(it => !kept.has(it.id)).map(it => it.id);
    if (ids.length) readIds(ids);
    return ids.length > 0;
  }
  function endAllTicked() {
    for (const pid of new Set(shown().filter(it => CLAUDE_MOMENTS.has(it.moment)).map(it => it.pid))) { const p = getProject(pid); if (p) endTicked(p); }
  }
  /* A tick anywhere (tickTask): a milestone it leaves one task from done, once a day. */
  function ticked(p, t) {
    if (!started || !p || !t) return;
    setTimeout(() => { if (endTicked(p)) after(); }, 0);
    if (!t.milestoneId) return;
    const x = oneLeft(p, t.milestoneId);
    if (!x) return;
    const key = 'one:' + x.m.id + ':' + ymd();
    if (wasRaised(key)) return;
    edit(() => raise(p, 'one_left', { milestone: x.m.name, task: x.t.text }, { mid: x.m.id, tid: x.t.id }, key));
    setTimeout(after, 0);                                    // after the tick has redrawn
  }

  /* ---------- Claude's moments: its sessions, and the changes that ask first ---------- */
  function claude() {
    if (!started || typeof ClaudeWork === 'undefined') return;
    if (ClaudeWork.blind()) { renderSection(); return; }     // the folder was not read: nothing it said is over
    let moved = flush;
    flush = false;
    const had = st.items.map(it => [it.id, it.pid]);
    edit(() => {
      const n0 = st.items.length;
      for (const p of DB.projects) {
        const ss = ClaudeWork.sessionsOf(p);
        /* an update waiting for its session: said with its finish once it finishes, or on its own once the session
           stops without one (A1) */
        for (const rep of st.reports.filter(r => r.pid === p.id && r.sid && !r.alone && !r.fin)) {
          const s = ss.find(x => x.session === rep.sid);
          if (s && s.state === 'done') { attach(p, rep, s); moved = true; }
          else if (!s || (s.state !== 'working' && s.state !== 'waiting')) { alone(p, rep); moved = true; }
        }
        for (const s of ss) {
          const task = ClaudeWork.what(p, s);
          if (s.state === 'waiting') {
            const key = 'waiting:' + s.session + ':' + s.since;
            if (!wasRaised(key)) { raise(p, 'waiting', { task, ...(s.wait ? { wait: s.wait } : {}) }, { session: s.session, ...tidRef(p, task, s) }, key); moved = true; }
          } else if (s.state === 'failed') {                   // seen on its card or not (0.3.32): seeing is not acting
            const key = 'failed:' + s.session + ':' + s.since;
            if (!wasRaised(key)) { raise(p, 'failed', { task }, { session: s.session, ...tidRef(p, task, s) }, key); moved = true; }
          } else if (s.state === 'done') {
            /* every hand-back is news (0.2.13): one said before this turn finished is said again. Until 0.2.12 a
               conversation that handed the same task back twice with no update said only the first. */
            const key = finKey(s);
            if (!wasRaised(key) || st.raised[key] < s.at) { raise(p, 'finished', { task }, { session: s.session, task: s.task, project: s.project, ...tidRef(p, task, s) }, key); moved = true; }
          }
        }
        /* waiting is over once the session moves on; an error once it works again. A new turn takes the page over
           (Round 4, C2): the last hand-back, and what the last turn added (C2a), are no longer news; what it asks stays,
           and so does a round whose Done is still to press. */
        st.items = st.items.filter(it => {
          if (it.pid !== p.id) return true;
          if (it.moment === 'waiting' || it.moment === 'failed') {
            const s = ss.find(x => x.session === it.ref.session);
            return it.moment === 'waiting' ? !!s && s.state === 'waiting' : !s || s.state === 'failed';
          }
          const sid = it.moment === 'finished' ? it.ref.session : finSid(it), s = sid && ss.find(x => x.session === sid);
          if (!s || (s.state !== 'working' && s.state !== 'waiting')) return true;
          if (it.moment === 'finished' || it.moment === 'added') return false;
          if (it.moment === 'round') { const t = p.todos.find(x => x.id === it.ref.tid); return !!t && roundWaits(p, t); }
          return true;
        });
      }
      /* what asks first: one item for each change file waiting in inbox/pending, gone once applied or dismissed; what a
         report holds is said with its report (report marks it raised) */
      if (typeof ClaudeInbox !== 'undefined') {
        const pend = ClaudeInbox.pending(), names = new Set(pend.map(x => x.name));
        for (const e of pend) {
          const p = DB.projects.find(x => x.name.trim().toLowerCase() === e.project.trim().toLowerCase());
          const key = 'asks:' + e.name;
          if (!p || wasRaised(key)) continue;
          raise(p, 'asks', { change: ClaudeInbox.gist(p, e) }, { entry: e.name }, key);
          moved = true;
        }
        if (!asksBlind()) st.items = st.items.filter(it => it.moment !== 'asks' || entriesOf(it).some(n => names.has(n)));
      }
      if (st.items.length !== n0) moved = true;
    });
    /* what is no longer true leaves the cards that hold it too (0.2.13) */
    { const left = new Set(st.items.map(it => it.id)); for (const [id, pid] of had) if (!left.has(id)) dropHeld(pid, id); }
    if (moved) after(); else { renderSection(); freshIdea(); }               // the leaders at work, and their thoughts, follow every change (0.1.92)
    tendLater();
  }

  /* ---------- Claude's reports (0.1.68, Claude's News on the Status Card, A1) ---------- */
  const tkey = s => String(s || '').trim().toLowerCase();
  const finKey = s => 'finished:' + s.session + ':' + tkey(s.task || s.ask || 'a task').slice(0, 160);
  const reportOf = id => (id && st.reports.find(r => r.id === id)) || null;
  const entryOf = name => (name && typeof ClaudeInbox !== 'undefined' ? ClaudeInbox.pending().find(e => e.name === name) : null) || null;
  /* The reports a finish heads: every one its session sent in the turn that finished, known by the turn's reply, the
     oldest first. Two updates in one turn, or two that came in together while the city was closed, are one report
     under one finish (0.1.95); until then a finish carried only the last, and the first was said nowhere. */
  const finishReports = s => st.reports.filter(r => r.sid === s.session && r.fin && r.reply === (s.reply || ''));
  /* The reports a session still working has sent, waiting for its finish. */
  const heldReports = s => st.reports.filter(r => r.sid === s.session && !r.alone && !r.fin);
  /* A finish item's reports: the list since 0.1.95, else the one it carried. */
  const repsOf = it => (it && it.ref ? (Array.isArray(it.ref.reports) ? it.ref.reports : it.ref.report ? [it.ref.report] : []) : []).map(reportOf).filter(Boolean);
  /* The task a finish or a working line names: the session's own, else, for a session that has none (a thread started
     in T3 itself, or a prompt typed in a terminal), the task its update names (0.1.95). */
  const ownTask = (task, s, reps) => { const r = !(s && s.task) && reps.find(x => x.task); return r ? r.task : task; };
  /* The T3 threads a session's updates named, the newest first: each update names the thread it came from (0.2.10's
     `thread`), kept on its report since his task "The check T3 button in the leader card often doesn't link to the
     right conversation"; until then the city let it go, and a conversation with no task of its own had its thread
     guessed from its folder. */
  const namedThreads = sid => (sid ? st.reports.filter(r => r.sid === sid && r.thread).sort((a, b) => b.at - a.at).map(r => r.thread).filter((x, i, a) => a.indexOf(x) === i) : []);
  /* The thread a session runs in, as far as the city knows it for sure: the one its hooks name, else one its updates
     named, else its task's own; '' when it could only be guessed. */
  function sureThread(p, s) {
    if (!s) return '';
    if (s.thread) return s.thread;
    const n = namedThreads(s.session)[0];
    if (n) return n;
    const t = typeof ClaudeWork !== 'undefined' ? ClaudeWork.taskOf(p, s) : null, th = t && typeof T3 !== 'undefined' ? T3.latest(t) : null;
    return th ? th.id : '';
  }
  /* The session an update came from: the one working on the task it names (or that just finished it); else one with no
     task of its own, since the city cannot tell what that one works on (0.1.95: a thread started in T3 sent its
     updates for a task, and each was said on its own); else, when the update names none of its own, any. From those:
     the one session working on the building, or the one that finished there a moment ago, or whose run the update was
     written in, so updates that wait while the city is closed still find their finish. */
  function sessionFor(p, rep, named) {
    if (typeof ClaudeWork === 'undefined') return null;
    let all = ClaudeWork.sessionsOf(p);
    const k = tkey(rep.task), now = Date.now(), rt = repTask(p, rep);
    /* by its name as the copy had it, or by its id; two copies of one title are told apart by their ids */
    const onIt = s => (rt && s.task && s.taskId && p.todos.some(t => t.id === s.taskId) ? s.taskId === rt.id : tkey(s.task || s.ask) === k || (!!rt && ClaudeWork.taskOf(p, s) === rt));
    const busy = s => s.state === 'working' || s.state === 'waiting';
    const best = list => [...list].sort((a, b) => busy(b) - busy(a) || b.at - a.at)[0] || null;
    /* An update that names its thread came from the session in that thread, and never from one known to run in another
       (his task "The check T3 button in the leader card often doesn't link to the right conversation": an update no
       session claimed went under the one busy on the building, another conversation, whose Check T3 opened that). */
    if (rep.thread) {
      const mine = all.filter(s => sureThread(p, s) === rep.thread);
      if (mine.length) return best(mine);
      all = all.filter(s => !sureThread(p, s));
    }
    let ss = all;
    if (k) {
      const m = all.filter(s => onIt(s) && (busy(s) || (s.state === 'done' && now - s.at < FIN_NEAR)));
      if (m.length) return best(m);
      if (named) ss = all.filter(s => !s.task);
    }
    /* no session known to run in the thread it names: said on its own, never put under one that only happened to be
       busy there (Check T3 Links, Round 1, B1), which then took that thread for its own */
    if (rep.thread) return null;
    const b = ss.filter(busy);
    if (b.length) return b.length === 1 ? b[0] : null;
    const w = rep.written || 0;
    const d = ss.filter(s => s.state === 'done' && (now - s.at < FIN_JUST || (w && s.started && w >= s.started - FIN_JUST && w <= s.at + FIN_JUST)));
    return d.length === 1 ? d[0] : null;
  }
  /* An update Claude sent (the inbox, 0.1.68): what it added, with Undo, what it asks first, and its summary, as one
     report. Its session still working, it waits for the finish; finished, it is said under the finish; with no session,
     it is said on its own, as before: what it added, each round, and what it asks. Said once the poll that brought it
     is done (claude), so what it asks is read by then. */
  function report(p, { task = '', tid = '', named = false, thread = '', summary = '', undo = null, entry = '', written = 0, commits = [] } = {}) {
    if (!p) return null;
    /* a rushed attack says nothing while it is left to its leader: what one of its tasks sends, its round too, is only there */
    if (!entry && task && typeof Attack !== 'undefined' && Attack.hushed(p, findTask(p, { id: tid, name: task }, 'any'))) return null;
    const th = threadSlug(thread);
    const upd = undo && Array.isArray(undo.updated) ? undo.updated : [];
    const add = undo && (undo.todos.length || undo.notes.length || undo.links.length || upd.length || undo.groups) ? { todos: [...undo.todos], notes: [...undo.notes], links: [...undo.links], updated: upd.map(w => w.id),
      ...(undo.groups ? { groups: undo.groups.at, tasks: undo.groups.tasks } : {}) } : null;     // what goes together in its attacks (1.0.23), by when it came
    const rounds = (undo && undo.rounds || []).map(r => { const t = p.todos.find(x => x.id === r.id); return { tid: r.id, title: t && t.round ? t.round.title : '' }; });
    if (!add && !rounds.length && !entry && !commits.length) return null;
    const rep = { id: uid('rp'), pid: p.id, task, ...(tid ? { tid } : {}), summary, at: Date.now(), written: written || 0, sid: '', fin: 0, reply: '', alone: false, entry, add, rounds,
      ...(th ? { thread: th } : {}),               // the T3 thread it came from, which its pages' Check T3 opens
      ...(th && typeof T3 !== 'undefined' && T3.mergeChat(th) ? { merge: true } : {}),   // an attack's merge chat: the task's own is opened
      ...(commits.length ? { commits } : {}) };   // what Claude committed when Commit and push asked, said under its finish (R1, r8)
    const none = { todos: [], ms: [], notes: [], links: [], rounds: [], updated: [] };
    if (add) undos.set(rep.id, { ...none, todos: undo.todos, ms: undo.ms, notes: undo.notes, links: undo.links, updated: upd });
    for (const r of undo && undo.rounds || []) undos.set(rep.id + ':' + r.id, { ...none, rounds: [r] });
    const s = sessionFor(p, rep, named);
    edit(() => {
      st.reports.push(rep);
      if (entry) st.raised['asks:' + entry] = rep.at;            // said in this report, never as an item of its own
      if (!s) alone(p, rep);
      else { rep.sid = s.session; if (s.state === 'done') attach(p, rep, s); }
    });
    flush = true;
    if (rounds.length && (!s || s.state === 'done')) LeaderVoice.call('ask', p);      // a round with no finish still to come: a question for you
    return rep;
  }
  /* Whether the turn a session just ended sent a round that waits for your answers. */
  const sentRound = (p, s) => st.reports.some(r => r.pid === p.id && r.sid === s.session && (!r.fin || r.fin === s.at) && (r.rounds || []).some(x => { const t = p.todos.find(y => y.id === x.tid); return !!t && roundWaits(p, t); }));
  /* Whether Claude is still at a task, so its ask to tick it off is too early to show ("While the task is working, the
     Done should be removed. It is not done."): a turn not over on the task, or, for a task with no conversation of its
     own, the turn that sent the ask. A task merged in an attack has its own, so the merge thread at work on the next one
     never holds back its Tick it. */
  function stillAt(p, t, entry = '') {
    if (typeof ClaudeWork === 'undefined' || !t) return false;
    const rep = entry ? st.reports.find(r => r.entry === entry) : null, own = typeof T3 !== 'undefined' && T3.latest(t);
    return ClaudeWork.sessionsOf(p).some(s => (s.state === 'working' || s.state === 'waiting')
      && (ClaudeWork.isOn(p, s, t) || (!s.task && !own && !!rep && rep.sid === s.session)));
  }
  /* The commits Claude said it made on a building since a time, for a commit message that comes after them. */
  const commitsSince = (p, at) => st.reports.filter(r => r.pid === p.id && r.at >= at).flatMap(r => r.commits || []);
  /* A commit you made yourself, which the watcher found in git (Commits You Made Yourself, Round 1, A1): kept with the
     update that asked for it, so its finish says it as it says one of Claude's. */
  function madeByHand(p, entry, c) {
    const rep = st.reports.find(r => r.pid === p.id && r.entry === entry);
    if (!rep || (rep.commits || []).some(x => x.id === c.id)) return;
    edit(() => { const r = st.reports.find(x => x.id === rep.id); if (r) r.commits = [...(r.commits || []), c]; });
  }
  /* Under its finish: the finish's news carries its summary, with any other report of the same turn; what it added,
     each round and what it asks are pages of their own (One Leader Card, Round 2, M2: never one mixed message), so
     what asks opens the bubble by itself and the finish waits in News. A session with no task of its own names the
     task the report names. */
  function attach(p, rep, s) {
    rep.fin = s.at; rep.reply = s.reply || '';
    const key = finKey(s), it = st.items.find(x => x.key === key), task = s.task || rep.task || ClaudeWork.what(p, s);
    if (it) {
      const ids = repsOf(it).filter(r => r.reply === rep.reply).map(r => r.id);
      it.ref.reports = [...ids.filter(id => id !== rep.id), rep.id]; it.ref.report = rep.id;
      if (!s.task && rep.task) { it.v = { ...it.v, task: ownTask(it.v.task, s, repsOf(it)) }; delete it.ref.tid; Object.assign(it.ref, tidRef(p, it.v.task, s, repsOf(it))); }
    } else raise(p, 'finished', { task }, { session: s.session, task: s.task, project: s.project, report: rep.id, reports: [rep.id], ...tidRef(p, task, s, [rep]) }, key);
    parted(p, rep, key, ownTask(task, s, [rep]));
  }
  /* On its own, with no finish to sit under: the same pages. */
  function alone(p, rep) {
    rep.alone = true;
    parted(p, rep, '', rep.task);
  }
  /* What an attack's merge conversation sends about a task, asking to tick it off once it is merged, belongs at the end
     of the task's own conversation, under what Claude says it built (The Leader's Terminal, Round 2, C1, 7), and the
     merges' own conversation keeps the merges alone: the task and its thread, or null when the task has none. */
  function builtAt(p, rep) {
    const t = rep && rep.task && rep.thread && typeof T3 !== 'undefined' && (rep.merge || T3.mergeChat(rep.thread)) ? repTask(p, rep) : null, th = t ? T3.latest(t) : null;
    return th && th.env ? { t, th } : null;
  }
  /* A report's pages, each its own item: what it asks, each round, and what Claude added. Under a finish, every update of
     its turn shares one page per type (M2): one Need Approval page and one Attachment page, joined as updates come. */
  function parted(p, rep, fin, task) {
    if (builtAt(p, rep)) fin = '';                             // on the task's own page, not the merges'
    const join = (moment, key, list, id, v) => {
      const it = st.items.find(x => x.key === key);
      if (it) { if (!it.ref[list].includes(id)) it.ref[list].push(id); it.v = { ...it.v, ...v }; it.popped = false; it.seen = false; return; }
      raise(p, moment, v, { [list]: [id], report: rep.id, fin, sid: rep.sid || '' }, key);
    };
    if (rep.entry) join('asks', fin ? 'asks:' + fin : 'asks:' + rep.entry, 'entries', rep.entry, { change: 'a change', task });
    for (const r of rep.rounds) {
      const t = p.todos.find(x => x.id === r.tid);
      if (t && t.round) raise(p, 'round', { task: t.text, round: t.round.title, size: roundSize(roundState(t)) }, { tid: t.id, report: rep.id, fin, sid: rep.sid || '' }, 'round:' + rep.id + ':' + t.id);
    }
    if (rep.add) join('added', fin ? 'added:' + fin : 'added:' + rep.id, 'reports', rep.id, { what: addedWords(p, rep.add) || 'what it sent', task });
  }
  /* The session of a part said under a finish (its finish's key names it), whose conversation says what is left of it. */
  const finSid = it => (it && it.ref && it.ref.fin ? it.ref.sid || String(it.ref.fin).split(':')[1] || '' : '');
  /* The changes an asks item holds, and the reports an added item holds (one each until 0.1.96). */
  const entriesOf = it => (it.ref.entries || (it.ref.entry ? [it.ref.entry] : []));
  const addRepsOf = it => (it.ref.reports || (it.ref.report ? [it.ref.report] : [])).map(reportOf).filter(Boolean);
  /* What is still there of what Claude added, and whether its Undo is. */
  const addedOf = (p, add) => ({ ts: add.todos.map(id => p.todos.find(t => t.id === id)).filter(Boolean),
    ns: add.notes.map(id => allNotes(p).find(n => n.id === id)).filter(Boolean), ls: add.links.map(id => p.links.find(l => l.id === id)).filter(Boolean),
    gs: add.groups && p.attackPlan && p.attackPlan.at === add.groups && p.attackPlan.waves ? p.attackPlan.waves : [],      // the waves an analysis sent, kept here by the name the change came with
    us: (add.updated || []).map(id => allNotes(p).find(n => n.id === id)).filter(Boolean) });     // notes Claude put in a task, and brought up to date (0.1.71)
  const addLive = (p, add) => { const a = addedOf(p, add); return a.ts.length + a.ns.length + a.ls.length + a.us.length + a.gs.length > 0; };
  /* What Claude added, named, not just counted: one of a kind by its name, more by their count. */
  function addedWords(p, add) {
    const a = addedOf(p, add);
    const kind = (list, one, many, name) => (!list.length ? '' : list.length > 1 ? plural(list.length, one, many) : 'a ' + one + (name(list[0]) ? ', ' + cut(name(list[0]), 40) : ''));
    const bits = [kind(a.ts, 'task', 'tasks', t => t.text), kind(a.ns, 'note', 'notes', n => n.title), kind(a.ls, 'link', 'links', l => l.label || suggestLabel(l.url)),
      a.us.length ? (a.us.length > 1 ? 'new versions of ' + plural(a.us.length, 'note', 'notes') : 'a new version of ' + cut(noteHead(a.us[0]), 40)) : '',
      a.gs.length ? plural(a.gs.length, 'wave', 'waves') + ' of tasks to attack' : ''].filter(Boolean);
    if (bits.length < 2) return bits[0] || '';
    return bits.slice(0, -1).join(', ') + (bits.some(b => b.includes(', ')) ? ', and ' : ' and ') + bits[bits.length - 1];
  }
  /* An item's type, and its place among the pages: the types' order, the leaders before Proxima, then the oldest. */
  /* What needs you, what works, and the rest (Working and Needs Me, Round 1, A1: "Three tabs"): the red types and a round
     need you, a task at work with something of theirs on it too (A1b); a conversation at work, or one you answered that
     goes on, is Working; a task handed back with nothing to decide is News (A1a), as the rest. */
  let whole = false;                                         // the tests of every page's words have them in one line everywhere, as until 1.0.45
  const KIND_NAME = { you: 'Needs you', news: 'News' };      // the bubble's tabs; what works is in the leader's panel alone
  const YOU_TYPES = new Set(['critical', 'approval', 'answer', 'wizard']);
  const isWork = pg => !YOU_TYPES.has(pg.type) && (atWork(pg) || (!!convOf(pg) && convOf(pg).moment === 'waiting'));
  const kindOf = pg => (whole ? 'news' : YOU_TYPES.has(pg.type) ? 'you' : isWork(pg) ? 'work' : 'news');
  const typeOfItem = it => newsType(it.moment, it.v);
  const rankOf = it => NEWS_TYPE_ORDER.indexOf(typeOfItem(it));
  /* What opens a bubble by itself (the triggers he approved, 0.1.96): Critical, what asks, a round attached, Heads up. */
  const opens = it => NEWS_OPENS.has(it.moment);

  /* ---------- the side bar's News section ---------- */
  /* Each face counts its pages with news not read yet (0.2.13): one turn of Claude's is one page, not one per message. */
  function faces() {
    const by = new Map();
    for (const p of DB.projects) for (const pg of sayPages(p)) {
      const sp = pg.sp;
      if (!by.has(sp.k)) by.set(sp.k, { ...sp, items: [] });
      by.get(sp.k).items.push(entryOf2(p, pg));
    }
    const list = [...by.values()].map(f => ({ ...f, items: sortEntries(f.items) }));
    list.sort((a, b) => standIn(a) - standIn(b) || rk(a.items[0].type) - rk(b.items[0].type) || a.name.localeCompare(b.name));
    return list;
  }
  /* A face that only stands in for buildings with no leader comes after the leaders', as Proxima's did. */
  function standIn(f) { return f.items.length && f.items.every(e => e.px) ? 1 : 0;
  }
  /* Under a face, the first word of its name, so a long name fits; the tooltip has it whole. */
  const shortName = name => String(name).trim().split(/\s+/)[0] || name;
  const badge = n => h('span', { class: 'news-badge', 'aria-hidden': 'true' }, n <= 1 ? '!' : String(Math.min(n, 99)));
  function tile({ k, name, face, n, title, open, dismiss, color }) {
    const t = h('div', { class: 'news-tile', 'data-k': k },
      h('button', { class: 'news-face', type: 'button', title, 'aria-label': title, onclick: open }, face, badge(n), h('span', { class: 'news-name', dir: 'auto' }, shortName(name))),
      dismiss ? h('button', { class: 'icon-btn news-dismiss', type: 'button', 'aria-label': 'Dismiss ' + name + '’s news', title: 'Dismiss ' + name + '’s news', html: iconSvg('close', 12), onclick: dismiss }) : null);
    if (color) t.style.setProperty('--ld', color);
    return t;
  }
  /* ---------- the leaders at work (0.1.92, Brainstorm 1, Round 2, i6: "the leaders who are currently working will show
     as working in the side bar", and Round 1, T1, The leader thinks it) ---------- */
  /* Each leader whose building Claude works on, Proxima for one with no leader, heads News: its face with Claude's
     spark, wearing a thought bubble with Claude's latest thought, as the wizard's companions think, moving on as Claude
     thinks; with no thought (hooks from before 0.1.92, or another agent), the working line. A click opens that
     conversation in the leader's panel, large (The Leader's Terminal, Round 1, O1); until then its bubble, and T3. */
  const thoughtSeen = new Map();                             // a speaker: the thought it showed last, so a new one moves in
  function workRows() {
    if (typeof ClaudeWork === 'undefined') return [];
    const by = new Map(), when = s => s.thoughtAt || s.at;
    for (const p of DB.projects) {
      const ss = ClaudeWork.sessionsOf(p).filter(s => s.state === 'working');
      if (!ss.length) continue;
      const sp = speakerOf(p), s = [...ss].sort((a, b) => (!!b.thought - !!a.thought) || when(b) - when(a))[0], cur = by.get(sp.k);
      if (!cur) by.set(sp.k, { sp, p, s, n: ss.length });
      else { cur.n += ss.length; if ((!!s.thought - !!cur.s.thought) > 0 || (!!s.thought === !!cur.s.thought && when(s) > when(cur.s))) Object.assign(cur, { p, s }); }
    }
    return [...by.values()].sort((a, b) => a.sp.name.localeCompare(b.sp.name));
  }
  function renderWork() {
    const box = $('#newsWork');
    if (!box) return 0;
    const rows = workRows();
    const els = rows.map(({ sp, p, s, n }) => {
      const what = ClaudeWork.what(p, s), text = s.thought || leaderSay('working', { task: what, ago: relAgo(s.since) });
      const moved = !!s.thought && thoughtSeen.has(sp.k) && thoughtSeen.get(sp.k) !== s.thought;
      thoughtSeen.set(sp.k, s.thought || '');
      const who = sp.name + (sp.role ? ', ' + sp.role : '');
      return h('div', { class: 'news-work', 'data-k': sp.k, 'data-pid': p.id },
        h('button', { class: 'news-work-face', type: 'button', title: who + ': Claude is working on ' + what + ' in ' + p.name + (n > 1 ? ', and ' + plural(n - 1, 'more', 'more') : '') + '. Open the conversation.',
          'aria-label': sp.name + ' is at work on ' + p.name, onclick: () => { Menu.closeDrawer(); Chat.openPage(p, 'c:' + s.session); } },
          faceOf(sp, 40), h('span', { class: 'news-work-spark', 'aria-hidden': 'true', html: iconSvg('claude', 12) })),
        h('p', { class: 'news-thought' + (s.thought ? '' : ' plain') + (moved ? ' new' : ''), dir: 'auto', title: s.thought ? 'Claude thinks, working on ' + what + ': ' + s.thought : text }, h('span', null, text)));
    });
    for (const k of [...thoughtSeen.keys()]) if (!rows.some(r => r.sp.k === k)) thoughtSeen.delete(k);
    box.replaceChildren(...els);
    box.hidden = !els.length;
    return els.length;
  }
  /* Quiet (0.1.91): the switch in the section's head. */
  function drawQuiet() {
    const q = typeof Hold !== 'undefined' && Hold.quiet(), qb = $('#newsQuiet');
    if (qb) { qb.setAttribute('aria-pressed', String(q)); qb.title = q ? 'Quiet is on: news waits here. Turn it off to hear it' : 'Quiet: every bubble waits here, until you turn it off'; }
    $('#sbNews').classList.toggle('quiet', q);
    return q;
  }
  function renderSection() {
    const sec = $('#sbNews'), box = $('#newsList');
    if (!sec || !started) return;
    const working = renderWork();
    const a = document.activeElement, focus = a && box.contains(a) ? [a.closest('.news-tile') && a.closest('.news-tile').dataset.k, a.classList.contains('news-dismiss')] : null;
    const tiles = [];
    /* The positions' own news shows under the face of whoever holds them (0.2.15), one face a leader: the garbage first,
       while the city has some, as Gus's was, with its count of tasks when it is all the face holds; the reports and street
       parties waiting, as Proxima's own did, first among that leader's (0.1.96, the triggers he approved). */
    const fs = faces();
    const own = l => { let f = fs.find(x => x.k === 'ld:' + l.id); if (!f) { f = { ...voiceOf(l), items: [] }; fs.push(f); } return f; };
    const gl = typeof Gus !== 'undefined' && Gus.shows() ? Gus.holder() : null, rl = typeof Proxima !== 'undefined' ? Proxima.holder() : null;
    const pxOwn = rl && Proxima.waiting ? Proxima.waiting() : 0;
    if (pxOwn) own(rl).reports = pxOwn;
    if (gl) { const f = own(gl); f.garbage = Gus.report().tasks; fs.splice(fs.indexOf(f), 1); fs.unshift(f); }
    for (const f of fs) {
      const reports = f.reports || 0, garbage = f.garbage != null, alone = garbage && !f.items.length && !reports;
      const canDismiss = f.items.length || reports || (garbage && !!Gus.clean());                   // all but garbage still out (1.1.10; a building's news alone until then)
      const n = alone ? f.garbage : f.items.length + reports + (garbage ? 1 : 0);
      const who = f.name + (f.role ? ', ' + f.role : '');
      tiles.push(tile({ k: f.k, name: f.name, face: faceOf(f, 48), n, color: f.color,
        title: alone ? who + (f.garbage ? ': ' + plural(f.garbage, 'task', 'tasks') + ' between the city and clean streets' : '') + '. Open the garbage report.'
          : who + ': ' + plural(n, 'piece of news', 'pieces of news') + '. Hear it.',
        open: () => { Menu.closeDrawer(); if (garbage) Gus.open(); else if (reports) Proxima.open(); else openFace(f.k); }, dismiss: canDismiss ? () => dismiss(f.k) : null }));
    }
    const q = drawQuiet();
    sec.hidden = !tiles.length && !q && !working;            // kept in view while Quiet is on
    if (q && !tiles.length && !working) tiles.push(h('p', { class: 'news-quiet-note' }, 'Quiet: news waits here.'));
    box.replaceChildren(...tiles.filter(Boolean));
    if (focus && focus[0]) {
      const t = $(`.news-tile[data-k="${focus[0]}"]`, box);
      const b = t && (focus[1] ? $('.news-dismiss', t) : $('.news-face', t));
      if (b) b.focus({ preventScroll: true }); else { const any = $('.news-face', box); if (any) any.focus({ preventScroll: true }); }
    }
  }
  /* A face's dismiss: all it holds is read without being heard, a building's news and, since 1.1.10, its position's own,
     the reports and street parties and Clean streets; what sticks for a reason (a bubble on the map, Claude's changes in
     the status card, garbage still out) stays where it shows (N2). */
  function dismiss(k) {
    const es = [];
    for (const p of DB.projects) for (const pg of sayPages(p)) if (pg.sp.k === k) es.push(entryOf2(p, pg));
    const ids = es.flatMap(e => e.ids);
    if (bub && bub.list.some(e => es.some(x => x.id === e.id))) hide();
    readIds(ids);
    const holds = who => { const l = who.holder(); return !!l && k === 'ld:' + l.id; };
    if (holds(Proxima)) Proxima.dismiss();
    if (holds(Gus)) Gus.dismiss();
    const next = $('#newsList .news-face');
    if (next) next.focus(); else { const s = $('#search'); if (s) s.focus({ preventScroll: true }); }
  }

  /* ---------- the bubble ---------- */
  let bub = null, waitT = 0;                                 // { list, i, auto, k, from }
  const box = () => $('#ldSay');
  function blocked() {
    return (typeof Gus !== 'undefined' && Gus.isSaying()) || (typeof Proxima !== 'undefined' && Proxima.isSaying()) || Away.isShowing()
      || Panel.isOpen() || Confirm.isOpen() || !sayRoom();
  }
  /* ---------- the bubble's pages (0.2.13): an entry for each page, found again by its building and group ---------- */
  /* A building's pages as News and the bubble have them, from its news not read yet; news: only those holding some. What
     Claude works on with nothing for you on it is never one (his task "Remove working from the leader mini panel": "the
     leaders on the sides only show updates: Needs you and news"): closing it there closed it in the leader's panel too.
     It comes back as news once Claude hands it back. */
  const shownOf = pid => shown().filter(it => it.pid === pid);
  function sayPages(p, news = true) {
    const pages = pagesOf(p, shownOf(p.id), 'say').filter(pg => !isWork(pg));
    return news ? pages.filter(pg => pg.items.length) : pages;
  }
  const rk = type => NEWS_TYPE_ORDER.indexOf(type);
  const convOf = pg => pg.conv || (pg.isConv ? pg : null), atWork = pg => !!convOf(pg) && convOf(pg).moment === 'working';
  const pageAt = pg => (pg.items && pg.items.length ? Math.min(...pg.items.map(it => it.at)) : pg.s ? pg.s.at : Date.now());
  const entryOf2 = (p, pg) => { const ids = (pg.items || []).map(it => it.id), ns = ids.map(id => st.items.findIndex(x => x.id === id)).filter(n => n >= 0);
    return { id: p.id + '|' + pg.gk, pid: p.id, gk: pg.gk, type: pg.type, late: atWork(pg) ? 1 : 0, px: leaderOf(p) ? 0 : 1, at: pageAt(pg), n: ns.length ? Math.min(...ns) : Infinity, ids }; };
  /* The most pressing first; among the same, what Claude still works on last (1.0.19, Claude at Work, Round 1, C1),
     then a building's own leader before its stand-in, then the oldest, then the first raised. */
  const sortEntries = list => [...list].sort((a, b) => rk(a.type) - rk(b.type) || a.late - b.late || a.px - b.px || a.at - b.at || a.n - b.n);
  /* ---------- a page whose task Claude is at work on ----------
     His task "Show what is working and what needs me on the leader's card": "I should always see if the task is working.
     The idea box with what Claude is thinking, the same one as in the side bar, is good, but I also want a flashing dot,
     or something like the flashing T3". On every page whose conversation is at work, or whose task Claude works on, in
     all three places: Working, flashing, in the head, and Claude's latest thought in the side bar's bubble by the face.
     In the leader's bubble such a page is one that needs you, or news on a task Claude has gone on with elsewhere. */
  function workOn(p, pg) {
    if (!pg || !pg.type || typeof ClaudeWork === 'undefined') return null;
    const top = pg.top || pg, c = convOf(top), s = c && c.moment === 'working' ? c.s : null;
    if (s) return { s, conv: true };
    const t = top.t || pg.t, ss = t ? ClaudeWork.sessionsOf(p).filter(x => x.state === 'working' && ClaudeWork.isOn(p, x, t)).sort((a, b) => b.at - a.at) : [];
    if (ss.length) return { s: ss[0], conv: false };
    return t && typeof T3 !== 'undefined' && T3.isWorking(p, t) ? { s: null, conv: false } : null;
  }
  /* Working, with the T3 mark flashing on the beat of a task's in the lists, or Claude's own mark for a session in a
     terminal. On the status card in News' place on a page that is only news, and by the mark alone beside any other
     type's name; in the bubble beside the type's name. */
  function workMark(w, alone) {
    const t3 = !w.s || !w.s.entry || w.s.entry === 't3-code', since = w.s && w.s.since ? ', started ' + relAgo(w.s.since) : '';
    return h('span', { class: 'lc-type lc-work' + (alone ? ' alone' : ''), title: 'Claude is working on it' + since },
      h('span', { class: 'lc-ticon lc-work-ic', 'aria-hidden': 'true', html: iconSvg(t3 ? 't3' : 'claude', 12) }), h('b', { class: 'lc-tname' }, 'Working'));
  }
  const ideaSeen = new Map();                                // a place and a session: the thought it showed last, so a new one moves in
  function ideaEl(w, where) {
    const s = w && w.s;
    if (!s || !s.thought) return null;
    const k = where + ':' + s.session, moved = ideaSeen.has(k) && ideaSeen.get(k) !== s.thought;
    ideaSeen.set(k, s.thought);
    return h('p', { class: 'news-thought lc-idea' + (moved ? ' new' : ''), dir: 'auto', title: 'Claude’s latest thought: ' + s.thought }, h('span', null, s.thought));
  }
  /* The bubble is not drawn again for each word from the hooks, as the cards are: its thought follows on its own, and
     it is drawn again when Claude starts or stops there. */
  function freshIdea() {
    const b = box(), e = bub && bub.list[bub.i], pg = e && resolve(e);
    if (!b || !e) return;
    if (!pg) { dropCur(b.contains(document.activeElement)); return; }      // Claude went to work on it: it leaves, the focus taken from nowhere else
    const w = workOn(getProject(e.pid), pg), was = $('.lc-idea', b);
    if (!!w !== !!$('.lc-head .lc-work', b) || !!was !== !!(w && w.s && w.s.thought)) { draw(); return; }
    if (was && was.textContent !== w.s.thought) was.replaceWith(ideaEl(w, 'say'));
  }
  /* An entry's page as it is now, or null once it has nothing left. One Claude went to work on stays while you are
     writing to it in the bubble, so your words keep their box. */
  const writing = e => { const a = document.activeElement; return !!bub && bub.list[bub.i] === e && !!a && a.id === 'chText-say' && !!a.value.trim(); };
  function resolve(e) {
    const p = e && getProject(e.pid);
    return p ? (writing(e) ? pagesOf(p, shownOf(p.id), 'say') : sayPages(p, false)).find(pg => pg.gk === e.gk) || null : null;
  }
  /* What opens by itself: a page holding news that opens by itself and has not shown yet, unless its x took it away. */
  function dueEntries(have = new Set()) {
    const out = [];
    for (const p of DB.projects) for (const pg of sayPages(p)) {
      const fresh = pg.items.filter(it => !it.popped && opens(it));
      if (!fresh.length) continue;
      const e = entryOf2(p, pg);
      if (have.has(e.id)) continue;
      e.direct = fresh.some(it => it.ref && it.ref.direct);
      out.push(e);
    }
    return sortEntries(out);
  }
  function pump() {
    clearTimeout(waitT);
    if (!started || bub) return;
    let due = dueEntries();
    if (!due.length) return;
    if (blocked()) { waitT = setTimeout(pump, 500); return; }
    /* held for a break (0.1.91): while you are at something, only what answers your own click opens now, and with
       Quiet on, nothing */
    if (typeof Hold !== 'undefined' && Hold.busy()) {
      const now = Hold.quiet() ? [] : due.filter(e => e.direct);
      if (!now.length) { waitT = setTimeout(pump, 500); return; }
      due = now;
    }
    show(due, { auto: true });
  }
  /* New news while the bubble shows joins it, as one more page, in its type's place after the page it is on; news
     joining a page it holds is that page's. */
  function grow() {
    const more = dueEntries(new Set(bub.list.map(e => e.id)));
    popped(bub.list);
    if (!more.length) return;
    const cur = bub.list[bub.i];
    bub.list = [...bub.list.slice(0, bub.i + 1), ...sortEntries([...bub.list.slice(bub.i + 1), ...more])];
    bub.i = Math.max(0, bub.list.indexOf(cur));
    popped(more);
    draw();
  }
  /* Shown in a bubble: the pages' news no longer opens one by itself. */
  function popped(list) {
    const ids = new Set(list.flatMap(e => { const pg = resolve(e); return pg ? pg.items.map(it => it.id) : e.ids || []; }));
    if (st.items.some(it => ids.has(it.id) && !it.popped)) edit(() => { for (const it of st.items) if (ids.has(it.id)) it.popped = true; });
  }
  /* A page shown: no longer dotted as not seen. It still waits in News until its x, its buttons or its card. */
  function seenPg(pg) {
    const ids = new Set(itemsOf(pg).filter(it => !it.seen).map(it => it.id));
    if (ids.size) edit(() => { for (const x of st.items) if (ids.has(x.id)) x.seen = true; });
  }
  /* A page a card shows (0.3.32, Messages Stay, Round 1): the week's news on it is read (W1, "Once I've seen it"); the
     rest is seen and counts as shown, so it neither dots nor opens the bubble by itself after, and waits in News until
     you act on it or it is no longer true. Until 0.3.31 a card read all of it but a send held while T3 is closed,
     which it leaves alone still. */
  function sawPg(pg) {
    const its = itemsOf(pg).filter(it => it.moment !== 't3closed');
    readIds(its.filter(it => NEWS_ON_SIGHT.has(it.moment)).map(it => it.id));
    const ids = new Set(its.filter(it => !NEWS_ON_SIGHT.has(it.moment) && (!it.seen || !it.popped)).map(it => it.id));
    if (ids.size) edit(() => { for (const x of st.items) if (ids.has(x.id)) { x.seen = true; x.popped = true; } });
  }
  /* A face: every page its leader has that needs you or is news, its conversations with Claude on the buildings it leads
     among them (0.1.94, i5), each once. */
  function openFace(k) {
    const list = [];
    for (const p of DB.projects) for (const pg of sayPages(p, false)) if (pg.sp.k === k) list.push(entryOf2(p, pg));
    if (!list.length) return;
    const sorted = sortEntries(list);
    if (typeof Gus !== 'undefined' && Gus.isSaying()) Gus.hush();
    show(sorted, { auto: false, k });
    const at = firstOf(['you', 'news']); if (at > 0) { bub.i = at; draw(); }      // what needs you, else the news its face waits with
    if (typeof Proxima !== 'undefined') Proxima.yieldToGus();       // her bubble goes, and comes back after this one
    const b = box(), first = b && ($('.ld-acts .btn', b) || $('#ldSayMin'));
    if (first) first.focus({ preventScroll: true });
  }
  function show(list, { auto, k = null }) {
    Away.yieldTo();
    bub = { list, i: 0, auto, k, from: auto ? null : document.activeElement };
    popped(list);
    const b = box();
    b.hidden = false;
    if (auto && typeof Sound !== 'undefined') Sound.bubble();           // opening by itself: its sound, then the voice (0.1.78)
    draw();
    requestAnimationFrame(() => b.classList.add('show'));
  }
  /* The bubble's pages by tab, Needs you and News: its arrows go through the tab it is on. Tabs show once it holds both. */
  const tabOf = pg => (kindOf(pg) === 'you' ? 'you' : 'news');
  const kindAt = e => { const pg = e && resolve(e); return pg ? tabOf(pg) : ''; };
  const firstOf = order => { const ks = bub.list.map(kindAt); return order.map(k => ks.indexOf(k)).find(i => i >= 0) ?? 0; };
  const inTab = () => { const k = kindAt(bub.list[bub.i]); return bub.list.map((e, i) => i).filter(i => kindAt(bub.list[i]) === k); };
  /* Once you act on the bubble it is yours, as one opened from a face. Since 0.1.96 none closes by itself (X2). */
  const hold = () => { if (bub) bub.auto = false; };
  function draw() {
    const b = box();
    if (!bub || !b) return;
    const e = bub.list[bub.i], p = e && getProject(e.pid), pg = e && resolve(e);
    if (!p || !pg) { dropCur(); return; }
    const sp = pg.sp, mine = inTab(), at = mine.indexOf(bub.i), n = mine.length, ks = bub.list.map(kindAt);
    e.type = pg.type; bub.kind = tabOf(pg);
    const on = b.contains(document.activeElement) ? document.activeElement : null, keep = on && keyOf(on), caret = on && typeof on.selectionStart === 'number' ? on.selectionStart : null;
    seenPg(pg);
    b.style.setProperty('--ld', sp.color);
    b.classList.toggle('px-voice', !sp.l);
    b.dataset.k = sp.k; b.dataset.moment = pg.moment; b.dataset.type = pg.type || '';
    const unseen = j => { const x = bub.list[j], q = x && resolve(x); return !!q && unseenPg(q); };
    const dots = [mine.slice(0, at).some(unseen), mine.slice(at + 1).some(unseen)];
    const el = pageEl(p, pg, 'say', { i: at, n, dots, go: d => { hold(); if (d < 0) prev(); else next(); } });
    if (new Set(ks.filter(Boolean)).size > 1) el.prepend(tabsEl('say', k => ks.filter(x => x === k).length, tabOf(pg), k => { hold(); bub.i = firstOf([k]); draw(); }));
    b.replaceChildren(el);
    T.speak(e.id, voiceKey(sp));
    MapView.light(p.id);
    const edge = panelEdge();                                                 // beside the project view or All tasks, as Proxima's
    b.style.left = edge ? Math.round(edge + 22) + 'px' : '';
    fitSay(b);
    const back = keep && $(keep, b);
    if (back) { back.focus({ preventScroll: true }); if (caret != null && back.setSelectionRange) back.setSelectionRange(caret, caret); }   // a reply being typed goes on where it was
  }
  /* A button in the bubble, found again after a redraw: by its id, else its first class. */
  const keyOf = el => (el.id ? '#' + el.id : el.classList && el.classList.length ? '.' + el.classList[el.classList.length - 1] : null);
  /* Draws the bubble again, as it is: its portraits or its building's art loaded after it opened. */
  function redraw() { if (bub) draw(); }
  function prev() {
    const mine = bub ? inTab() : [], at = bub ? mine.indexOf(bub.i) : 0;
    if (at <= 0) return;
    bub.i = mine[at - 1];
    draw();
  }
  function next() {
    const mine = bub ? inTab() : [], at = bub ? mine.indexOf(bub.i) : 0;
    if (!bub || at >= mine.length - 1) return;
    bub.i = mine[at + 1];
    draw();
  }
  /* The page it shows is done with (its x, or acted on): it goes, and the next one shows; with none left, the bubble
     closes. focus: whether the next one's button takes it, which a field you type in elsewhere keeps. */
  function dropCur(focus = !document.activeElement || document.activeElement === document.body || box().contains(document.activeElement)) {
    if (!bub) return;
    const kind = bub.kind;
    bub.list.splice(bub.i, 1);
    if (!bub.list.length) { hide(); return; }
    /* the next page of its tab, else the one before; the tab empty, the first of what needs you, or news */
    const ks = bub.list.map(kindAt), after = ks.findIndex((k, i) => i >= bub.i && k === kind), before = ks.lastIndexOf(kind);
    bub.i = after >= 0 ? after : before >= 0 ? before : firstOf(['you', 'news']);
    draw();
    const nb = $('.ld-acts .btn', box()) || $('#ldSayMin');
    if (focus && bub && nb && !bub.auto) nb.focus({ preventScroll: true });
  }
  /* Minimize, or given way to Gus or Proxima: the bubble goes, and what it held waits in News (X2). */
  function hide() {
    const b = box();
    if (!bub) return false;
    const was = bub, had = !!b && b.contains(document.activeElement);      // read before the card goes with the focus in it
    bub = null;
    hush();
    if (b) { b.classList.remove('show'); b.hidden = true; b.replaceChildren(); }
    if (MapView._lit() === (was.list[was.i] || {}).pid) MapView.light(null);
    renderSection();
    if (had && was.from && document.contains(was.from)) was.from.focus({ preventScroll: true });
    else if (had) { const f = $('#newsList .news-face'); if (f) f.focus({ preventScroll: true }); }
    waitT = setTimeout(pump, 400);
    return true;
  }
  const minimize = () => hide();
  /* Gus or Proxima speaks: the bubble gives way, and what it had not shown comes back after them. */
  function yieldTo() {
    if (!bub) return;
    const left = bub.list.slice(bub.i).flatMap(e => { const pg = resolve(e); return pg ? pg.items.map(it => it.id) : []; }), auto = bub.auto;
    hide();
    if (auto) edit(() => { for (const it of st.items) if (left.includes(it.id)) it.popped = false; });
  }
  function goTo(pid) {
    if (!getProject(pid)) return;
    MapView.glideBeside(pid, panelEdge());
  }

  /* ---------- talking (0.1.62, Leader UX E1): the line types out and the face bobs with it, then settles ---------- */
  /* Every letter is in the line from the start, see-through until its turn, so the bubble keeps its size and a screen
     reader hears the whole line once. A redraw of the same line carries on where it was; a line said already stays
     whole; Next types the next one. Motion on Still shows it whole, with the face still. Since 0.1.78 (City Sounds) Gus's
     and Proxima's bubbles type theirs too, and each line carries its speaker's voice, a blip per letter. Since 1.0.16
     (Speaker Pace, Round 1) every line goes at one pace (linePace), and a click on the words shows the rest at once. */
  let typeMs = LINE_MS;
  const graphemes = str => (typeof Intl !== 'undefined' && Intl.Segmenter
    ? [...new Intl.Segmenter(undefined, { granularity: 'grapheme' }).segment(str)].map(x => x.segment) : Array.from(str));
  /* Each { e, gs, at }: a span, its letters, and how many come before it. A long message is a word a span, so a page of
     it stays light. */
  const BY_WORDS = 700;
  function letters(root) {
    const out = [], cut = root.textContent.length > BY_WORDS ? str => str.match(/\s+|\S+/g) || [] : graphemes;
    let at = 0;
    const walk = node => {
      for (const c of [...node.childNodes]) {
        if (c.nodeType === 3) {
          const parts = cut(c.data).map(x => { const e = document.createElement('span'), gs = graphemes(x); e.className = 'ty'; e.textContent = x; out.push({ e, gs, at }); at += gs.length; return e; });
          c.replaceWith(...parts);
        } else if (c.nodeType === 1) walk(c);
      }
    };
    walk(root);
    return out;
  }
  /* A bubble's line and face: speak(id, who) types the line, paced by the clock a frame at a time, so a busy map makes
     no letter wait; who is the voice it carries (Sound.say), a speaker or a voice itself, and its speed paces the
     letters too (0.1.82), so a quick voice types its line quicker. The voice never goes faster for a longer line: past
     3 seconds only the words do, and it stops when they are in (1.0.16). textSel and faceSel are selectors, or functions
     that give the line's element and the faces that talk; after: milliseconds until it starts (77-voice.js). */
  function typer(textSel, faceSel) {
    let talk = { id: null, n: 0, done: false, raf: 0, voice: null };
    const line = () => (typeof textSel === 'function' ? textSel() : $(textSel)), faces = () => (typeof faceSel === 'function' ? faceSel() : [$(faceSel)]).filter(Boolean);
    const quiet = () => { if (talk.voice) talk.voice.stop(); talk.voice = null; };
    /* A click on the words while they type (1.0.16, S1): the rest shows with the next frame and the voice stops. A link
       in the line keeps its own click. */
    const skip = e => { if (!e.target.closest('a, button')) { quiet(); talk.done = true; } };
    function speak(id, who = null, after = 0) {
      const el = line();
      cancelAnimationFrame(talk.raf);
      if (talk.id !== id) { quiet(); talk = { id, n: 0, done: false, raf: 0, voice: null, from: performance.now() + after, until: 0 }; }
      if (talk.done || Motion.still() || typeMs <= 0) { settle(); return; }
      const ls = letters(el);
      if (!ls.length) { settle(); return; }
      const speed = who && typeof Sound !== 'undefined' && Sound.voices ? Sound.voices.speed(who) : 1;
      const gs = ls.flatMap(x => x.gs), { every, step, said } = linePace(gs.length, speed, typeMs);
      let i = 0;
      const show = () => { while (i < ls.length && ls[i].at < talk.n) ls[i++].e.classList.add('on'); };
      talk.n = Math.min(talk.n, gs.length);
      show();
      el.classList.add('typing');
      el.onclick = skip;
      let still = true;
      const bob = () => { still = false; for (const f of faces()) f.classList.add('talking'); };
      const start = performance.now(), t0 = Math.max(start - talk.n * every, talk.from);
      if (!talk.voice && who && typeof Sound !== 'undefined') talk.voice = Sound.say(who, gs.slice(talk.n, talk.n + said(gs.length - talk.n)), step / 1000, Math.max(0, talk.from - start) / 1000);
      talk.until = t0 + gs.length * every;
      const frame = now => {
        if (!document.contains(ls[0].e)) return;                    // drawn again: that draw carries on
        if (still && now >= t0) bob();
        talk.n = Math.max(talk.n, Math.min(gs.length, Math.floor((now - t0) / every) + 1));
        show();
        if (talk.done || talk.n >= gs.length) settle(); else talk.raf = requestAnimationFrame(frame);
      };
      if (start >= t0) bob();
      talk.raf = requestAnimationFrame(frame);
    }
    /* The line whole: its letters back to plain words, the face at rest. */
    function settle() {
      cancelAnimationFrame(talk.raf);
      if (talk.id) talk.done = true;
      const el = line();
      for (const f of faces()) f.classList.remove('talking');
      if (!el) return;
      el.classList.remove('typing');
      el.onclick = null;
      const ty = $$('.ty', el);
      if (!ty.length) return;
      for (const x of ty) x.replaceWith(x.firstChild || '');
      el.normalize();
    }
    /* Closed: the line stops, voice and all. */
    function hush() { settle(); quiet(); talk = { id: null, n: 0, done: false, raf: 0, voice: null }; }
    /* left: the milliseconds its words still take. */
    return { speak, settle, hush, left: () => (talk.id && !talk.done && talk.until ? Math.max(0, talk.until - performance.now()) : 0), state: () => ({ id: talk.id, n: talk.n, done: talk.done }) };
  }
  const T = typer('#ldSayText', '#ldSayFace');
  const hush = () => T.hush();
  /* The voice a speaker talks in: the voice picked for a leader (0.1.82), else its own (Gus's, Proxima's and Quill's
     their own, 0.2.15), or from its id, the Worker's too. */
  const voiceKey = sp => 'ld:' + (sp.l ? sp.l.id : WORKER.id);

  /* ---------- the line: its task a link that opens it (0.1.60) ---------- */
  /* The task an item speaks of: the one it names by id, else the one its reports do, else by its title in the building. */
  function taskFor(p, it) {
    const byId = it.ref && it.ref.tid ? p.todos.find(t => t.id === it.ref.tid) : null;
    if (byId) return byId;
    const name = it.ref && it.ref.task || it.v && it.v.task;
    return turnTask(p, name, null, repsOf(it));
  }
  /* A task by the name a line, a finish or an update has for it. That name is as Claude or the copy had it, so the id
     that came with it goes first (findTask): an update that named the task by its id says which task its words mean,
     and so does a session whose copy gave it, though the task was renamed since, or Claude wrote it a letter off. An id
     whose task is ticked off or gone says nothing while another task of that very title is open, a repeat's new copy:
     the last copy's report took the new one's finish for its own, and that finish never showed. */
  function idNamed(p, name) {
    const k = tkey(name);
    if (!k) return '';
    const open = findTask(p, { name: String(name) }, 'open');
    const past = id => { const t = p.todos.find(x => x.id === id); return !!open && open.id !== id && (!t || t.archived || isTicked(t)); };
    for (let i = st.reports.length - 1; i >= 0; i--) { const r = st.reports[i]; if (r.tid && r.pid === p.id && tkey(r.task) === k && !past(r.tid)) return r.tid; }
    const s = typeof ClaudeWork !== 'undefined' ? ClaudeWork.sessionsOf(p).find(x => x.taskId && tkey(x.task) === k && !past(x.taskId)) : null;
    return s ? s.taskId : '';
  }
  const taskNamed = (p, name) => findTask(p, { id: idNamed(p, name), name: String(name) }, 'any');
  /* The task a turn of Claude's is about, called name: by the id its session's copy gave, else the id its own updates
     gave with that name, and only then by the name, which a repeat's copies share. */
  function turnTask(p, name, s = null, reps = []) {
    const own = s && s.task && s.taskId ? p.todos.find(t => t.id === s.taskId) : null;
    if (own) return own;
    if (!name) return null;
    const r = reps.find(x => x.tid && tkey(x.task) === tkey(name));
    return r ? findTask(p, { id: r.tid, name: String(name) }, 'any') : taskNamed(p, name);
  }
  /* That task's id, for a piece of news to keep: a copy made later never takes it. */
  const tidRef = (p, name, s, reps = []) => { const t = turnTask(p, name, s, reps); return t ? { tid: t.id } : {}; };
  /* The task an update reports on: by the id it named, kept on its report. */
  const repTask = (p, rep) => (rep && (rep.tid || rep.task) ? findTask(p, { id: rep.tid || idNamed(p, rep.task), name: rep.task }, 'any') : null);
  /* A line as nodes: the words, and the task in its own color, a click opening it in its project. From the bubble,
     going to the task is acting on the news: it is read and the bubble closes, as Open does; what else it held waits. */
  function sayNodes(p, moment, v, t, where, it = null) {
    return leaderParts(moment, v, !!t).map(x => {              // with the task on the card's own line, "this task" (W1)
      if (x.blank === 'ask') return h('b', { class: 'ld-ask-q', dir: 'auto', title: v.askFull || x.full }, x.text);   // a talk's question (Talk Without a Task)
      if (x.blank !== 'task' || !t) return x.text;
      return taskA(p, t, x.text, 'Open ' + x.full, where, it);
    });
  }
  /* A task named in a line: a link in its own color, a click opening it. A link and not a button since 0.1.95: Chrome
     lays a button out as a box of its own, so a title that wrapped broke the line around it, and the line's end fell
     out of sight ("Wants Get Claude to understand the game and its art" with no "ticked off"). It opens the task and
     takes nothing away (0.2.13, Leaders Main Box, Round 4, r3): from 0.2.0 to 0.2.12, on a round's answers, it read
     them and took their page away, as Open did. From the bubble the bubble goes, its pages waiting in News. */
  function taskA(p, t, text, title, where) {
    return h('a', { class: 'ld-task', href: '#', dir: 'auto', title, 'data-task': t.id, onclick: e => {
      e.preventDefault(); e.stopPropagation();
      if (where === 'say') hide();                          // the leader card shows it there
      const big = e.currentTarget.closest('.ch-modal');     // in the large view, beside its conversation (Notes from the Panel, N3)
      if (big) FullView.openDocked(big, p.id, { tid: t.id }); else FullView.openTask(p.id, t.id);
    } }, text);
  }

  /* ---------- how an item reads (0.1.68): its line with its one time, Claude's own words, and a short line for
     each part of a report with its own buttons, none longer than two lines (A2) ---------- */
  const cut = (s, n) => { s = String(s || '').replace(/\s+/g, ' ').trim(); return s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s; };
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const whenEl = (at, lead = '') => h('span', { class: 'b-claude-when' }, (lead ? lead + relAgo(at) : cap(relAgo(at))) + '.');
  /* The start of Claude's last reply, written for the chat: its markdown comes off. */
  function plainReply(s) {
    return String(s || '').replace(/```[\s\S]*?(?:```|$)/g, ' ').replace(/`([^`]*)`/g, '$1').replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1')
      .replace(/(\*\*|__)(.+?)\1/g, '$2').replace(/(^|[\s(])\*(\S(?:[^*]*\S)?)\*(?=[\s).,;:!?]|$)/g, '$1$2')
      .replace(/(^|\s)#{1,6}\s+/g, '$1').replace(/^\s*(?:>|[-*+]|\d+\.)\s+/, '').replace(/\s\*\s/g, ' ').replace(/\s+/g, ' ').trim();
  }
  /* Claude's own words, on a line of their own, marked as its (C2): one line, cut short, whole in its tooltip. */
  function wordsEl(text, whole = false) {
    const t = whole ? String(text || '').trim() : cut(text, 200);
    return t ? h('p', { class: 'b-claude-said' + (whole ? ' whole' : ''), dir: 'auto', title: whole ? null : 'In Claude’s words: ' + String(text).trim() }, iconEl('claude', 12), h('span', null, t)) : null;
  }
  /* A task named in a part's line: in its own color, a click opening it, as in a leader's line. */
  const taskLink = (p, t, where, it) => taskA(p, t, lineTitle(t.text), 'Open ' + t.text, where, it);
  /* A commit message as the card shows it (Commit and Push Button, Round 1): each commit's Summary, its Description as
     written, and its files, read only (A2: a change goes through the reply box, and Claude's new message replaces it). */
  const commitsEl = list => h('div', { class: 'lc-commits' }, ...list.map((c, k) => h('div', { class: 'lc-commit' },
    list.length > 1 ? h('p', { class: 'lc-commit-n' }, 'Commit ' + (k + 1) + ' of ' + list.length) : null,
    h('p', { class: 'lc-commit-sum', dir: 'auto' }, c.summary),
    h('p', { class: 'lc-commit-desc', dir: 'auto' }, c.description),
    c.files.length ? h('p', { class: 'lc-commit-files', title: c.files.join('\n') }, plural(c.files.length, 'file', 'files') + ': ' + c.files.join(', ')) : null)));
  /* What Claude committed when the button asked, under its finish (R1, r8): the Summary, the commit's id, and where it
     went; and what you committed yourself, by its own name, said once when Claude said it too. */
  const commitsOf = reps => {
    const all = reps.flatMap(r => (r && Array.isArray(r.commits) ? r.commits : [])), claudes = new Set(all.filter(c => !c.hand).map(c => c.id));
    return all.filter(c => !c.hand || !claudes.has(c.id));
  };
  const committedEls = reps => commitsOf(reps).map(c => h('p', { class: 'lc-committed', dir: 'auto', title: 'Commit ' + c.id },
    iconEl('tick', 12), h('span', null, (c.hand ? 'Committed: ' : c.pushed ? 'Committed and pushed: ' : 'Committed, not pushed: ') + (c.summary || 'its commit') + ', ' + String(c.id).slice(0, 7)
      + (c.branch ? (c.pushed ? ' to ' : ' on ') + c.branch : '') + (!c.pushed && c.why ? ' (' + c.why.replace(/[.\s]+$/, '') + ')' : '') + '.')));
  /* A button. It acts, then the item is read and the bubble goes on to the next one; a part's button (stay) keeps the
     item while it has something left to act on, drawn again without what was done. */
  function act(p, pg, where, label, cls, title, run, stay = false) {
    return h('button', { class: 'btn btn-small ' + cls, type: 'button', title, onclick: () => {
      hold();
      const snap = snapOf(p, (pg && pg.top) || pg, where);           // the page as it was at the click, for where it goes after
      Promise.resolve(run()).then(() => acted(p, pg, where, stay, snap));
    } }, label);
  }
  /* ---------- where a page's conversation is (0.1.97, Check T3, Round 1) ---------- */
  /* A page's T3 conversation (th), which the leader's panel shows and its T3 mark opens (until The Leader's Terminal,
     Check T3 on every page of Claude's): the task's own thread (0.1.90), else the thread the watcher sees for its session
     (0.1.93, W2c), a thread started in T3 itself included; with neither, there is none (Check T3 Links, Round 1, B2:
     until then Check T3 opened T3 on a new, empty chat). A session the hooks say runs outside T3, in a terminal or the
     Claude app, has no conversation there, so it has none. */
  /* ids: threads the page's updates named; also: the task its card names, for a conversation that names none itself.
     The thread the conversation is in for sure comes first: the one its hooks name (0.2.10), else one its updates named
     (his task "The check T3 button in the leader card often doesn't link to the right conversation": a conversation
     with no task of its own had its thread guessed by its folder, and with several conversations there, Check T3
     opened T3 Code itself); then the task's own thread, the watcher's pairing, the pairing kept, and the card's task.
     Never the conversation that only added the task, which is no T3 of the task's (his task "Proper T3 linking"). */
  function t3Go(p, t, s, w, ids = [], also = null) {
    if (typeof T3 === 'undefined' || (s && s.entry && s.entry !== 't3-code')) return null;
    for (const id of [s && s.thread, ...(s ? namedThreads(s.session) : []), ...ids].filter((x, i, a) => x && a.indexOf(x) === i)) {
      const got = T3.threadById(id);
      if (got) return threadGo(t, got);
    }
    const th = t ? T3.latest(t) : null;
    if (th && th.env) return threadGo(t, th);
    if (w && w.env) return { th: w };
    /* the thread it was paired with, or the one its hooks name that a task keeps, once the watcher no longer lists it
       (his task "Check T3 from building quick view doesn't work": a message stays until you act on it) */
    const was = s ? T3.pairedOf(s) : null;
    if (was) return { th: was };
    const ta = also && also !== t ? T3.latest(also) : null;
    return ta && ta.env ? threadGo(also, ta) : null;
  }
  /* After an attack, what its merge chat sends about a task, asking to tick it off, opens the chat the task was built in
     (Check T3 Links, Round 1, A1: "The task's own chat"); the merge chat is the Attack panel's. */
  function builtIn(t, reps) {
    const th = t && reps.some(r => r && r.thread && (r.merge || T3.mergeChat(r.thread))) ? T3.latest(t) : null;
    return th && th.env ? threadGo(t, th) : null;
  }
  /* A thread, as the watcher sees it when it does, else as the city knows it, named by its task. */
  const threadGo = (t, th) => ({ th: T3.watchedThread(th.id) || { id: th.id, env: th.env, title: th.title || (t ? t.text : '') } });
  /* The session a page of Claude's came from: an update's, else the latest on its task. */
  function sessOfPage(p, t, reps = []) {
    if (typeof ClaudeWork === 'undefined') return null;
    for (const r of reps) { const s = r && r.sid ? sessOf(p, r.sid) : null; if (s) return s; }
    return t ? ClaudeWork.sessionsOf(p).filter(s => ClaudeWork.taskOf(p, s) === t).sort((a, b) => b.at - a.at)[0] || null : null;
  }
  const t3GoFor = (p, t, reps = [], also = null) => { const s = sessOfPage(p, t, reps); return builtIn(t || also, reps) || t3Go(p, t, s, watchedOf(p, s), repThreads(reps), also); };
  const repThreads = reps => reps.map(r => r && r.thread).filter(Boolean);
  /* The task a joined page's card names, for a part whose own page names none (joinPages: base.t || g.t). */
  const cardTask = pg => (pg && pg.top && pg.top.t) || null;
  const watchedOf = (p, s) => (s && typeof T3 !== 'undefined' ? T3.sessionThread(p, s) : null);
  /* Done, on a round's pages (0.2.2, his task "With a new wizard round recieve: I should be able to send Answered to T3
     directly": "a button that says: done, and it will simply send "done" to t3 so it will continue the work"). It sends
     "done" into the thread Check T3 opens, as a reply does, and Claude reads the round's answers and goes on. Only with
     a thread to name, never T3 Code itself, and only while the sends can go through the Claude folder; not on a task
     ticked off or archived, whose work is over. The round's other pages go with it: one Done is enough. Since 0.2.13
     the round is kept as done (rdone), so its part leaves every card at once; until 0.2.12 the status card and the
     leader card kept its page, Done and all, until Claude worked again.
     Done Answering since 0.2.16 (Received Round, Round 1, A2 and his note: "Lets call it "Done Answering""): it shows
     once the first answer is in, never on a round just received, and a click with questions still open counts them
     as skipped, as Mark answered does (A2a), so the hat turns teal. On a task in a running attack, Claude takes what it
     recommended for them (since 1.0.20; Moving an Attack Along, Round 1, row 2), wherever it is pressed. */
  const rdKey = t => t.id + '\n' + (t.round ? t.round.title : '');
  /* Done Answering closes its round's messages for good (0.3.33, his note: "I want the done answering to remove it.
     like I closed it, if I answer another round it should appear again, but for that round specifically if I clicked
     done answering it should go away"): answers saved into the same round again bring nothing back, and only another
     round on the task speaks. From 0.2.16 to 0.3.32 answers coming in after Done brought it back, Done Answering and all. */
  const roundDone = t => !!(t && t.round && st.rdone[rdKey(t)]);
  function doneBtn(p, pg, where, t, go) {
    if (!go || !go.th || !t || !t.round || t.archived || T3.isTicked(t) || T3.why() || roundDone(t)) return null;
    const rs = roundState(t);
    if (!rs || rs.answered < 1) return null;                                 // nothing answered yet: Wizard it, not Done Answering (A2)
    if (workOn(p, pg)) return null;                                          // Claude is at work there: its turn is not over
    const th = go.th, left = leftOf(t, rs);
    return act(p, pg, where, 'Done Answering', 'b-claude-tick ld-done', 'Sends “done” to Claude in its T3 thread' + (th.title ? ', ' + th.title : '') + ', so it goes on with your answers'
      + (left.open ? '. ' + left.tip : ''), () => answerDone(p, t, failed => T3.done(getProject(p.id), th, { also: left.say, message: left.text, failed }), left.open));
  }
  /* What becomes of the questions left open at Done Answering: skipped, or in an attack taken as Claude recommended. */
  function leftOf(t, rs) {
    const open = rs.done ? 0 : rs.open, what = rs.brainstorm ? ['card', 'cards'] : ['question', 'questions'];
    if (!open) return { open: 0, say: '', tip: '', text: 'done' };
    if (typeof Attack !== 'undefined' && Attack.has(t)) {
      const say = 'For the ' + (open === 1 ? 'one' : open) + ' left it goes with what it recommends';
      return { open, say: say + '.', tip: say, text: T3.leftText(t.round.title, open, open === 1 ? what[0] : what[1]) };
    }
    const count = open === 1 ? ' counts' : ' count';
    return { open, say: plural(open, ...what) + count + ' as skipped.', tip: 'The ' + plural(open, 'open ' + what[0], 'open ' + what[1]) + count + ' as skipped', text: 'done' };
  }
  /* What Done Answering does, wherever it is pressed: here, and on a round's tile in the Attack panel;
     Go on without my answers does the same with no answer in (went). send writes it to the round's thread. With T3
     closed, or a send it did not take, nothing reached Claude: the round waits on you again, with its buttons and its
     messages (1.0.20; until then it stayed closed, and only T3 could move it). */
  function answerDone(p, t, send, open, went = false) {
    const key = rdKey(t), r = t.round, also = st.items.filter(x => x.pid === p.id && ROUND_MOMENTS.has(x.moment) && x.ref && x.ref.tid === t.id);
    const failed = () => {
      edit(() => { delete st.rdone[key]; for (const x of also) if (!st.items.some(y => y.id === x.id)) st.items.push(x); });
      if (open) Rounds.unmark(getProject(p.id), r);
      after();
      if (typeof Attack !== 'undefined') Attack.refresh();
    };
    /* the rest skipped on purpose (A2a), once the send is written */
    Promise.resolve(send(failed)).then(sent => { if (!sent) failed(); else if (open && t.round) Rounds.mark(getProject(p.id), t, true, went); });
    if (typeof Attack !== 'undefined') Attack.holdRound(p, t);        // told here: the watcher does not say it again in a moment
    closeRound(p, t, also);
  }
  /* A round's messages closed for good, wherever its "done" was sent from: here, or by the T3 watcher, a minute after its
     last question was answered in an attack (Attack UX: Intention, Round 1, A1). */
  function closeRound(p, t, also = st.items.filter(x => x.pid === p.id && ROUND_MOMENTS.has(x.moment) && x.ref && x.ref.tid === t.id)) {
    edit(() => { st.rdone[rdKey(t)] = Date.now(); });
    readIds(also.map(x => x.id));
    for (const x of also) dropHeld(p.id, x.id);
  }
  /* Closed with no click of yours, as a running attack does with a round it has no more use for: every place that shows it
     is drawn again. */
  function settleRound(p, t) { closeRound(p, t); after(); }
  /* A round open again, its answers cleared with the attack that gave them (Throw it away, 75-oneclick.js): it waits in News,
     and opens no bubble for a press of yours. */
  function reopenRound(p, t) {
    edit(() => {
      delete st.rdone[rdKey(t)];
      const it = raise(p, 'round', { task: t.text, round: t.round.title, size: roundSize(roundState(t)) }, { tid: t.id }, 'round:back:' + t.id);
      if (it) it.seen = it.popped = true;
    });
    after();
  }
  /* The thread a round's word goes to from outside News (1.0.0): the task's own, the latest it keeps, else the one News
     would find. */
  function roundThread(p, t) {
    const go = t3GoFor(p, t), th = (go && go.th) || T3.latest(t);
    return th && th.id ? th : null;
  }
  function doneAnswering(p, t, to = null) {
    if (!t || !t.round || roundDone(t) || T3.why()) return false;
    const rs = roundState(t), th = rs && rs.answered > 0 ? to || roundThread(p, t) : null;
    if (!th) return false;
    const left = leftOf(t, rs);
    answerDone(p, t, failed => T3.done(getProject(p.id), th, { also: left.say, message: left.text, failed }), left.open);
    return true;
  }
  /* Done in the Attack panel with no question answered, once its leader asked (Go on without my answers, 1.0.20): the round goes on with none, so it waits no more, and its
     messages close as Done Answering closes them. */
  function withoutAnswers(p, t) {
    if (!t || !t.round || roundDone(t) || T3.why()) return false;
    const rs = roundState(t), th = roundThread(p, t);
    if (!th) return false;
    answerDone(p, t, failed => T3.without(getProject(p.id), th, t.round.title, { brainstorm: !!rs.brainstorm, failed }), rs.total, true);
    return true;
  }
  /* Wizard it, on a round's page (0.2.16, Received Round, Round 1, B1: the name the task panel uses): opens the round in
     your wizard to answer it; Open in wizard once it counts as answered, as on the task panel's card. It takes nothing
     away: the round still waits on you until Done Answering. */
  function wizardBtn(p, t) {
    const rs = t && t.round ? roundState(t) : null;
    if (!rs) return null;
    return h('button', { class: 'btn btn-small ld-wizard', type: 'button', title: rs.done ? 'Opens it in your wizard' : 'Answers it in your wizard',
      onclick: e => { e.stopPropagation(); hold(); Rounds.wizard(getProject(p.id), t); } },
      h('span', { class: 'hat ' + HAT_CLASS[hatKind(t)], 'aria-hidden': 'true', html: hatSvg(12) }), rs.done ? 'Open in wizard' : 'Wizard it');
  }
  /* A round waits on you while its Done is still to press (Leaders Main Box, Round 4): attached, not Done yet, on a task
     still open, with a T3 thread for Done to go to. Since 0.2.16 from the moment it arrives, before Done Answering
     shows, as it did: it waits to be answered, then for Done Answering. */
  function roundWaits(p, t) {
    if (!t || !t.round || roundDone(t) || isLater(t) || t.archived || typeof T3 === 'undefined' || T3.isTicked(t) || T3.why()) return false;
    const go = t3GoFor(p, t);
    return !!(go && go.th);
  }

  /* ---------- Later (his task "Wizard rounds can get stuck": "I want the tasks not to get stuck forever if I decide to
     delay it, so for rounds with Done Answering, I want a Later button, which will close the conversation for now";
     Stuck Rounds, Round 1) ---------- */
  /* Later closes a round's conversation for now, from the leader's panel: nothing of it is left there or in News, its task
     keeps it, with its gray hat and its T3 mark (A1), and is a plain row again (M1, 3), and its T3 thread settles once
     Claude's turn ends (M1, 4). It comes back only when he goes back to it: a question of it answered, or a word written
     in its conversation, here or in T3 (A2). What else waits on the conversation, a tick or a commit, stays. Not in a
     running attack, where Let go is the way out (A3). */
  const isLater = t => { const e = t && t.round ? st.later[rdKey(t)] : null; return !!e && !e.back; };
  /* The round says it too (Quill's Screen, Round 1), so a phone, which shares the city and not this browser's news, lists it
     under Left for later as the PC does. Only the city that leaves it or takes it back writes it. */
  function setAside(t, on) {
    if (!t || !t.round || !!t.round.later === on) return;
    if (on) t.round.later = true; else delete t.round.later;
    persistSoon();
  }
  const isAside = t => isLater(t) || !!(t && t.round && t.round.later);
  const leftByHand = t => { const e = isLater(t) ? st.later[rdKey(t)] : null; return !!e && !!e.asked; };      // you pressed Later, not T3's word that it settled
  const inAttack = t => typeof Attack !== 'undefined' && Attack.has(t);
  const canLeave = t => !!(t && t.round && !roundDone(t) && !isLater(t) && !t.archived && !T3.isTicked(t) && !inAttack(t));
  const holdsRound = (pg, t) => (pg.ord || [pg]).some(x => x.moment === 'round' && x.t === t);
  /* asked: he pressed it, so its thread settles and it says so with Undo; else T3 says he settled it there (tendLater). */
  function leaveRound(p, t, { th = null, asked = true } = {}) {
    if (!canLeave(t)) return false;
    const key = rdKey(t), title = t.round.title, on = cardList(p, 'view').filter(pg => holdsRound(pg, t)).map(pg => pg.gk);
    if (!th) th = roundThread(p, t);
    const was = { items: st.items.filter(x => x.pid === p.id), later: st.later[key] || null, hid: [] };
    const mine = was.items.filter(x => ROUND_MOMENTS.has(x.moment) && x.ref && x.ref.tid === t.id);
    edit(() => { st.later[key] = { at: Date.now(), th: th ? th.id : '', told: true, ...(asked ? { asked: true } : {}) }; });
    setAside(t, true);
    readIds(mine.map(x => x.id));
    for (const x of mine) dropHeld(p.id, x.id);
    /* what is left of the conversation goes with it, unless something else on it waits, or Claude is at work there */
    for (const pg of cardList(p, 'view')) if (on.includes(pg.gk) && isClaudes(pg) && !pg.ask && !atWork(pg)) {
      const now = Date.now(), ks = pg.keys.filter(k => !isHidden(k));
      edit(() => { for (const k of ks) st.hidden[k] = now; });
      was.hid.push(...ks);
      letGo(p, pg);
    }
    const settles = asked && !!th && !T3.keepers(th.id, t).some(k => !k.t.archived && !T3.isTicked(k.t)) && T3.settleThread(th.id, true, t.text);
    laterMoved(p);
    if (!asked) return true;
    toast('For later: ' + t.text + '. Its hat stays on the task.', '', { label: 'Undo', run: () => {
      edit(() => {
        if (was.later) st.later[key] = was.later; else st.later[key] = { at: 0, th: th ? th.id : '', back: Date.now() };
        for (const k of was.hid) delete st.hidden[k];
        for (const x of was.items) if (!st.items.some(y => y.id === x.id || y.key === x.key) && t.round && t.round.title === title) st.items.push(x);
      });
      if (settles) T3.settleThread(th.id, false, t.text);
      if (t.round && t.round.title === title) setAside(t, isLater(t));
      laterMoved(p);
    } }, { lead: Leaders.toastLead(p) });
    return true;
  }
  /* Back from Later. say: its message is put back too, seen, for one he went back to himself; his answers from the wizard
     bring one of their own. */
  function backRound(p, t, say = true) {
    setAside(t, false);
    if (!isLater(t)) return false;
    edit(() => {
      st.later[rdKey(t)].back = Date.now();
      if (!say) return;
      const it = raise(p, 'round', { task: t.text, round: t.round.title, size: roundSize(roundState(t)) }, { tid: t.id }, 'round:back:' + t.id);
      if (it) it.seen = it.popped = true;
    });
    laterMoved(p);
    return true;
  }
  function laterMoved(p) {
    after();
    if (typeof FullView !== 'undefined' && FullView.live() && FullView.currentId() === p.id) FullView.refreshRounds();
    if (typeof AllTasks !== 'undefined') AllTasks.refresh();
  }
  /* As the hooks and the T3 watcher speak: a round whose thread he settled in T3 is left for later as if he had pressed it
     (M1, 5), and one whose conversation goes on since, or whose task joined an attack, is back. T3's settle counts when
     it came after the round, and after the round last came back; one the watcher no longer lists, while its city never
     brought it back. */
  const JUST = 15e3;                                         // T3 may still be settling what Undo took back
  function tendLater() {
    if (!started || typeof T3 === 'undefined') return;
    for (const p of DB.projects) for (const t of p.todos) {
      if (!t.round || t.done || t.archived) continue;
      const e = st.later[rdKey(t)];
      if (isLater(t)) {
        if (e.told && !t.round.later) { backRound(p, t, false); continue; }      // his other city took it back
        if (!e.told) { edit(() => { e.told = true; }); setAside(t, true); }      // one left before the round said so itself
        const on = s => (e.th && sureThread(p, s) === e.th) || ClaudeWork.taskOf(p, s) === t;
        if (inAttack(t) || ClaudeWork.sessionsOf(p).some(s => s.state === 'working' && s.since > e.at && on(s))) backRound(p, t);
      } else if (!inAttack(t) && roundWaits(p, t)) {
        const th = roundThread(p, t), w = th && T3.watchedThread(th.id), since = !th || !T3.isSettled(th.id) ? 0 : w ? (w.settled ? w.updated || 0 : 0) : e ? 0 : T3.settledSince(th.id);
        if (since > Math.max(t.round.at || 0, e && e.back ? e.back + JUST : 0)) leaveRound(p, t, { th, asked: false });
      }
    }
  }
  /* The button, last on the round's part in the leader's panel (M1, 1). */
  const laterBtn = (p, t, go, then = () => {}) => (canLeave(t) ? h('button', { class: 'btn btn-small btn-quiet ld-later', type: 'button', title: 'Closes it for now, and its T3 conversation settles. Its task keeps the hat',
    onclick: e => { e.stopPropagation(); Chat.ended(p); leaveRound(p, t, { th: (go && go.th) || null }); then(); } }, 'Later') : null);
  /* A round's buttons on Quill's screen (77-quill.js), the ones its conversation has: to answer it, Claude's picks, Done
     Answering, and Later. then: once it is dealt with. A task ticked or archived has only the wizard. */
  const busyOn = (p, t) => (typeof ClaudeWork !== 'undefined' && ClaudeWork.sessionsOf(p).some(s => s.state === 'working' && ClaudeWork.isOn(p, s, t))) || T3.isWorking(p, t);
  function roundActs(p, t, then) {
    const wiz = wizardBtn(p, t);
    if (!wiz || t.archived || T3.isTicked(t)) return [wiz].filter(Boolean);
    const th = roundDone(t) || T3.why() || busyOn(p, t) ? null : roundThread(p, t), rs = roundState(t), left = leftOf(t, rs);
    const done = th && rs.answered > 0 ? h('button', { id: 'qsDone', class: 'btn btn-small b-claude-tick ld-done', type: 'button', title: 'Sends “done” to Claude in its T3 thread' + (th.title ? ', ' + th.title : '') + ', so it goes on with your answers' + (left.open ? '. ' + left.tip : ''),
      onclick: e => { e.stopPropagation(); Chat.ended(p); if (doneAnswering(getProject(p.id), t, th)) then(); } }, 'Done Answering') : null;
    return [wiz, roundDone(t) ? null : picksEl(p, t, th, 'qsPicks', then), done, T3.why() || isAside(t) ? null : laterBtn(p, t, { th }, then)].filter(Boolean);
  }

  const sessOf = (p, id) => (id && typeof ClaudeWork !== 'undefined' ? ClaudeWork.sessionsOf(p).find(x => x.session === id) || null : null);
  function redrawTalk() { if (bub) draw(); Bubble.refresh(); Leaders.redrawCard(); }
  /* A button acted. Its part is done with once nothing is left of it: its news is read, and let go of where a card holds
     it. Then the page as it is now (0.2.13, Leaders Main Box, Round 3, MG1a, "Moves at once"): with the same label it
     stays in view, drawn again without what was done; with a new label it takes its new place at once and the card
     shows the page that came next; gone, the page that came next shows. Until 0.2.12 a part's button read the whole
     page, and the bubble, drawn again in between, could skip the page after it. */
  function acted(p, pg, where, stay, snap) {
    const left = !!pg && stay && !!pg.left && pg.left();
    if (pg && !left) letGo(p, pg);
    endTicked(p);                                            // a ticked task's page that nothing keeps any more ends (C1)
    if (where === 'say') { if (bub) movedOn(snap); Leaders.redrawCard(); return; }
    if (where === 'card') flipOn(p, where, snap);
    Bubble.refresh(); Leaders.redrawCard();
  }
  function snapOf(p, top, where) {
    if (!top || where === 'view') return null;              // the panel moves on by itself, to the conversation that came next
    if (where === 'say') {
      if (!bub) return null;
      const i = bub.list.findIndex(e => e.pid === p.id && e.gk === top.gk);
      if (i < 0) return null;
      const k = tabOf(top), nx = bub.list.slice(i + 1), own = nx.filter(e => kindAt(e) === k);     // the pages of its tab first
      return { id: bub.list[i].id, next: [...own, ...nx.filter(e => !own.includes(e))].map(e => e.id), type: top.type };
    }
    const key = where + ':' + p.id, order = drawn.get(key) || [], i = order.findIndex(x => x.gk === top.gk);
    return { key, gk: top.gk, type: top.type, at: Math.max(0, i), next: i >= 0 ? order.slice(i + 1).map(x => x.gk) : [] };
  }
  /* In the bubble: its arrows stop at the ends, so a page that moved goes after the pages it now comes after. */
  function movedOn(snap) {
    const list = bub.list.filter(e => { const pg = resolve(e); if (pg) e.type = pg.type; return !!pg; });
    if (!list.length) { hide(); return; }
    const me = snap ? list.find(e => e.id === snap.id) : null, nx = snap ? snap.next.map(id => list.find(e => e.id === id)).find(Boolean) || null : null;
    let out = list, target = me || list[Math.min(bub.i, list.length - 1)];
    if (!me || me.type !== snap.type) {
      if (me) {
        out = list.filter(e => e !== me);
        let j = nx ? out.indexOf(nx) : out.length;
        while (j < out.length && rk(out[j].type) <= rk(me.type)) j++;
        out.splice(j, 0, me);
      }
      target = nx || me || out[Math.min(bub.i, out.length - 1)];
    }
    bub.list = out; bub.i = Math.max(0, out.indexOf(target));
    draw();
    const nb = $('.ld-acts .btn', box()) || $('#ldSayMin');
    if (nb && !bub.auto) nb.focus({ preventScroll: true });
  }
  /* On a card: its arrows go round, so the page it shows next is the one that came after in its tab, by its group; with
     none after it, the one before, and with its tab empty the first tab that holds something. */
  function flipOn(p, where, snap) {
    if (!snap || !snap.key) return;
    const now = cardList(p, where), mine = now.find(pg => pg.gk === snap.gk);
    if (mine && mine.type === snap.type) { flipAt.set(snap.key, { k: mine.gk, i: now.indexOf(mine) }); return; }
    const nx = snap.next.map(gk => now.find(pg => pg.gk === gk)).find(Boolean) || mine || null;
    if (nx) flipAt.set(snap.key, { k: nx.gk, i: snap.at });
  }
  /* Read: a small panel with the whole of it (A2's note). */
  const readBtn = (title, body) => h('button', { class: 'btn btn-small btn-quiet ld-read', type: 'button', title: 'Read it whole', onclick: () => {
    hold();
    Panel.open(title, h('div', { class: 'cr-body' }, body()), 'cr');
  } }, 'Read');
  const crSec = (head, ...kids) => h('section', { class: 'cr-sec' }, h('h3', { class: 'cr-h', dir: 'auto' }, head), ...kids);
  const crText = (text, cls = '') => h('p', { class: 'cr-text' + (cls ? ' ' + cls : ''), dir: 'auto' }, text);
  const readDescription = (t, c) => [crSec('The new description', crText(String(c.description || '').trim())),
    crSec('Its description now', (t.description || '').trim() ? crText(t.description.trim(), 'was') : crText('No description yet.', 'was'))];
  /* A wizard round's Read (Stuck Rounds, Round 1, B1: "when I click read it opens, with the wizard leader shown on the
     card"): it opens the round in its place in the conversation, and puts it away again (77-read.js); from the map it
     opens the conversation large, on the round. Where conversations do not show, on a phone, it is the small popup Show
     the answers opens in the task panel, which it was everywhere from 0.1.69. */
  const roundRead = (p, t, pg, where) => {
    const on = where === 'view' && RoundRead.isOpen(t);
    return h('button', { class: 'btn btn-small btn-quiet ld-read ld-round-read', type: 'button', 'aria-expanded': where === 'view' ? String(on) : null, title: on ? 'Puts the questions away' : 'Read what it asks, with what Claude would pick', onclick: e => {
      e.stopPropagation();
      hold();
      if (where === 'view') { RoundRead.flip(t); return; }
      if (!Chat.can()) { Rounds.view(p, t); return; }
      if (where === 'say') hide();
      RoundRead.open(t);
      Chat.openPage(p, ((pg.top || pg).gk) || '');
    } }, on ? 'Show less' : 'Read');
  };
  const readPlanBody = plan => [plan.description ? crSec('The About', crText(plan.description)) : null,
    ...plan.milestones.map(m => crSec(m.name, h('ul', { class: 'cr-list' }, m.tasks.map(t => h('li', { dir: 'auto' }, t.text)))))].filter(Boolean);

  /* ---------- pages (0.1.96, One Leader Card): one message each, its type, the task it is about, who says it ---------- */
  /* A page is known by keys: its item's, and for Claude's conversation its session's, so its x, its dot and reading
     hold wherever it shows. What asks (what needs your OK, your answer, T3 closed) keeps waiting on the leader card. */
  const ASK_MOMENTS = new Set(['asks', 'waiting', 't3closed', 'back']);
  const isHidden = key => !!key && st.hidden[key] != null;
  /* Hidden once its x took every key it had (0.2.13): a part that joins the page since brings it back. */
  const hiddenPg = pg => pg.keys.length > 0 && pg.keys.every(isHidden);
  const itemsOf = pg => st.items.filter(x => pg.keys.includes(x.key));
  const unseenPg = pg => itemsOf(pg).some(it => !it.seen);
  /* What waits in News and the bubble: the news its x did not take away. */
  const shown = () => live().filter(it => !isHidden(it.key));
  const sessKey = s => 'conv:' + s.session + ':' + s.state + ':' + (s.state === 'done' ? s.at : s.since);
  function mkPage(p, o) {
    const pg = Object.assign({ keys: [], it: null, t: null, sp: speakerOf(p), moment: '', type: 'news', left: null, view: null, part: null, go: () => null, gk: '', top: null, reps: [] }, o);
    pg.keys = pg.keys.filter(Boolean);
    pg.ask = ASK_MOMENTS.has(pg.moment);
    return pg;
  }
  /* What a page or a part is done with: its news read, and let go of where a card holds it. */
  function letGo(p, pg) {
    const ks = new Set(pg.keys);
    readIds(st.items.filter(x => ks.has(x.key)).map(x => x.id));
    const l = held.get(p.id);
    if (l) held.set(p.id, l.filter(x => !ks.has(x.key)));
  }
  /* Its x (X1): an ask comes off the bubble and the status card and waits on the leader card; the rest goes. Since
     0.2.13 a page with anything on it that waits on you is an ask (Round 4, r4). In the leader's panel it is the x on a
     conversation's row, which what waits on you has none of (The Leader's Terminal, Round 2, C1, 9 and 11). */
  function xOut(p, pg, where) {
    if (where === 'say' && isWork(pg)) { dropCur(); return; }      // gone back to work while you wrote to it: it leaves the bubble, and stays in the panel
    const closed = closeConv(p, pg);
    edit(() => { const now = Date.now(); for (const k of pg.keys) st.hidden[k] = now; });
    if (closed) setTimeout(() => closedToast(p, pg, closed), 0);
    if (!pg.ask) letGo(p, pg);
    if (where === 'say') { dropCur(); return; }
    renderSection();
    if (where === 'card') Bubble.keepTop();                  // the next page's x where this one was (1.0.37)
    Bubble.refresh(); Leaders.redrawCard();
    const again = where === 'card' && ($('#ldFlipNext-' + where) || $('#ldX-' + where));
    if (again) again.focus({ preventScroll: true });
  }

  /* Closing a conversation with no task (Talk Without a Task, Round 1, C1, "The x settles it"; Round 2, M1, row 8): a
     talk, or a thread started in T3 itself, goes for good and its thread settles in T3, as a tick settles a task's
     threads; Undo brings it back and makes the thread active again. Not while it waits on you, and not a thread an open
     task keeps, which is that task's conversation. */
  function closeConv(p, pg) {
    if (!pg || !pg.closes || pg.ask || typeof T3 === 'undefined') return null;
    const id = pg.closes;
    if (T3.keepers(id).some(k => !k.t.archived && !T3.isTicked(k.t))) return null;
    const w = pg.w || T3.watchedThread(id), name = pg.talk ? 'the talk “' + cutWord(pg.talk.ask, 60) + '”' : w && w.title ? '“' + cutWord(w.title, 60) + '”' : 'this conversation';
    return T3.settleThread(id, true, name) ? { id, name } : null;
  }
  function closedToast(p, pg, c) {
    const lead = typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null;
    toast('Closed ' + c.name + '. Its T3 thread settles once Claude’s turn ends.', '', { label: 'Undo', run: () => {
      edit(() => { for (const k of pg.keys) delete st.hidden[k]; });
      T3.settleThread(c.id, false, c.name);
      renderSection(); Bubble.refresh(); Leaders.redrawCard();
    } }, { lead });
  }
  /* Claude's conversation on a building: at work (or took your message), waiting for your OK or your answer, stopped
     on an error, or handed back with its updates' summaries. */
  function convPage(p, { moment, v, s, it = null, reps = [] }) {
    /* a session with no task is named as it is now (F3): its thread's title once the watcher sees it */
    const named = s && !s.task && typeof ClaudeWork !== 'undefined' ? ClaudeWork.what(p, s) : v.task;
    const task = ownTask(named, s, reps), t = (it && taskFor(p, it)) || turnTask(p, task, s, reps) || (s && (s.task || s.ask) ? taskNamed(p, s.task || s.ask) : null);
    const w = watchedOf(p, s), asking = !!(w && w.asks && w.asks[0] && w.asks[0].questions && w.asks[0].questions.length);
    /* once you answered, the page says so and is News, not Your Answer, until the watcher or the hooks say Claude
       moved on (UX inspection, F16.3): it said Claude waits for you over "Answered: ... Waiting for Claude." */
    const said = moment === 'waiting' && asking && Chat.answered(w.asks[0].request) ? 'answered' : moment;
    /* a talk, a question sent from the leader card with no task (Talk Without a Task, Rounds 1 and 2): its thread kept
       with its question once T3 answered the send, so its lines say "your question" and give it whole */
    const thId = (w && w.id) || (s && s.thread) || '';
    const talk = !t && thId && typeof T3 !== 'undefined' ? T3.talkOf(thId) : null, tk = talk && talk.ask ? talk : null;      // one with no words, a picture alone, goes by the name T3 gave it
    const vv = { ...v, task, ...(asking ? { asking: true } : {}), ...(tk ? { talk: true, ask: '“' + cutWord(tk.ask, 140) + '”', askFull: tk.ask } : {}) };
    const keys = [s ? sessKey(s) : '', it ? it.key : '', s && moment === 'finished' ? finKey(s) : '', s && moment === 'waiting' ? 'waiting:' + s.session + ':' + s.since : '',
      s && moment === 'failed' ? 'failed:' + s.session + ':' + s.since : ''];
    const pg = mkPage(p, { keys, it, moment, type: newsType(said, vv), t });
    pg.s = s; pg.isConv = true; pg.reps = reps;
    /* with no task and a T3 thread, its x closes it and settles the thread (Talk Without a Task, Round 1, C1) */
    if (!t && thId) { pg.closes = thId; pg.talk = tk; pg.w = w; }
    /* its conversation; a finish whose session the city no longer sees is still that session's: the threads its updates
       named, and the pairing kept for it */
    pg.go = () => t3Go(p, t, s || (it && it.ref && it.ref.session ? { session: it.ref.session } : null), w, repThreads(reps), cardTask(pg));
    /* the leader's words for it, which the bubble says aloud; Claude's own are the conversation's */
    pg.view = where => { const at = s ? (moment === 'finished' ? s.at : s.since) : it ? it.at : Date.now();
      return { nodes: [...sayNodes(p, said, { ...vv, ago: relAgo(at) }, t, where, it), ...(moment === 'working' ? [] : [' ', whenEl(at)])], more: committedEls(reps), acts: [] }; };
    return pg;
  }
  /* One change Claude asks about: its words, what goes under them, and its buttons: Tick it and No for a tick (B3), Read,
     Apply and No for a description or a plan (X1a: Dismiss is No). */
  function askOf(p, e, i, own, pg, where, go = null) {
    const c = e.changes[i], r = ClaudeInbox.readable(p, c), its = findTask(p, taskRef(c), 'any'), mine = !!own && (its ? its === own : tkey(c.task) === tkey(own.text));
    const name = t => (t ? taskLink(p, t, where, pg) : h('bdi', null, ClaudeInbox.titleOf(p, c)));
    const no = title => act(p, pg, where, 'No', 'btn-quiet b-claude-dismiss', title, () => ClaudeInbox.dismiss(e, i), true);
    const ok = (label, cls, title) => act(p, pg, where, label, cls, title, () => ClaudeInbox.apply(e, i), true);
    if (c.do === 'done') {
      const on = r.ok && r.t.repeat ? ', on to its next date' : '';
      const text = mine ? ['Tick this task off' + on] : ['Tick ', name(r.ok ? r.t : null), ' off' + on];
      if (!r.ok) {
        const was = !!its && its.done;
        return { text: [...text, was ? '. It is ticked off already.' : '. It is not open here.'], acts: [no('Put it away: nothing changes')] };
      }
      return { text: [...text, '.'], acts: [ok('Tick it', 'b-claude-tick', 'Tick off ' + r.t.text + (on ? ': it moves on to its next date' : '')), no('Leave ' + r.t.text + ' open')] };
    }
    /* Commit and push (Commit and Push Button, Round 1): the message read only, with the button while it can go to a T3
       thread, as Done Answering's; its part comes first on the page (A3, his note: "Ticking it remove its panel. so make
       it that commit is before ticking"), and while it waits a tick leaves the page in place. */
    if (c.do === 'commit') {
      if (!r.ok) return { text: ['A commit with no message the city can read.'], acts: [no('Put it away: nothing changes')] };
      const list = r.commits, one = list.length === 1 ? list[0] : null;
      const th = go && go.th && typeof T3 !== 'undefined' && !T3.why() ? go.th : null;
      const why = th ? null : h('p', { class: 'lc-commit-why' }, typeof T3 !== 'undefined' && T3.why() ? T3.why() + '. Commit it by hand.' : 'This conversation is not in a T3 thread the city can send to. Commit it by hand.');
      /* the watcher on this PC cannot see your own commits yet, so this would stay after one */
      const missed = typeof T3 !== 'undefined' && T3.missesCommits() && OpenInClaude.places(p).folders.length ? h('p', { class: 'lc-commit-why lc-commit-old' }, 'Committed it yourself? Run the T3 setup again, in Settings, Links, and it leaves by itself.') : null;
      const btn = th ? act(p, pg, where, 'Commit and push', 'b-claude-apply ld-commit', 'Sends it to Claude in its T3 thread' + (th.title ? ', ' + th.title : '') + ', to commit and push with '
        + (one ? 'this message' : 'these ' + list.length + ' commits'), () => ClaudeInbox.commit(e, i, getProject(p.id), th), true) : null;
      const rv = Reviews.commitPart(p, e, th, own || its || null, list);      // Review it, and how it goes: you can commit all the while (Extra Review, Round 2, part 14)
      return { text: [one ? 'Commit and push this:' : 'Commit and push these ' + list.length + ' commits:'], extra: [commitsEl(list), rv.line, why, missed], acts: [btn, rv.btn, no('Leave it uncommitted')] };
    }
    if (c.do === 'edit-description') {
      if (!r.ok) return { text: ['A new description for ', name(null), '. It is not in this project.'], acts: [no('Put it away: nothing changes')] };
      return { text: mine ? ['A new description for this task.'] : ['A new description for ', name(r.t), '.'],
        acts: [readBtn('A new description for ' + r.t.text, () => readDescription(r.t, c)), ok('Apply', 'b-claude-apply', 'Give ' + r.t.text + ' the new description'), no('Keep the description ' + r.t.text + ' has')] };
    }
    if (c.do === 'replace-plan') {
      if (!r.ok) return { text: ['A new plan the city cannot read.'], acts: [no('Put it away: nothing changes')] };
      const size = ClaudeInbox.planSize(r.plan);
      return { text: ['A new plan with ' + size + '.'],
        acts: [readBtn('A new plan for ' + p.name, () => readPlanBody(r.plan)), ok('Apply', 'b-claude-apply', 'Replace the About, milestones and tasks with the new plan'), no('Keep the plan ' + p.name + ' has')] };
    }
    return { text: ['A change the city does not know.'], acts: [no('Put it away')] };
  }
  /* Need Approval: what Claude asks first, every change of a finish on one page (M2), each in a box of its own with its
     buttons. */
  function asksPage(p, names, reps, own, key, it = null, ownT = null) {
    const opens = () => { const all = names.map(entryOf).filter(Boolean).flatMap(e => ClaudeInbox.askIdx(e).map(i => ({ e, i }))), isC = x => x.e.changes[x.i].do === 'commit';
      return [...all.filter(isC), ...all.filter(x => !isC(x))]; };      // a commit before a tick (A3)
    const o0 = opens(), one = o0.length === 1 ? o0[0].e.changes[o0[0].i] : null;
    const t = own ? ownT : one ? findTask(p, taskRef(one), 'any') : null;
    /* its news, wherever it was said: under this turn's finish, an earlier one's (0.2.13, C2: it still waits), or alone */
    const said = st.items.filter(x => x.pid === p.id && x.moment === 'asks' && entriesOf(x).some(n => names.includes(n))).map(x => x.key);
    const pg = mkPage(p, { keys: [key, ...names.map(n => 'asks:' + n), ...said, it ? it.key : ''], it, moment: 'asks', type: 'approval', t, reps });
    pg.left = () => opens().length > 0;
    if (!reps.length) pg.words = () => opens().slice(0, 1).map(({ e }) => ({ id: e.name, at: e.at || Date.now(), text: e.summary }));
    pg.asks = () => opens().map(({ e, i }) => e.changes[i].do);     // which changes, for the conversation's row to say
    pg.go = () => t3GoFor(p, t, reps, cardTask(pg));
    pg.view = where => {
      const list = opens(), first = list[0] && list[0].e;
      if (!first) return { nodes: sayNodes(p, 'asks', { change: 'a change' }, null, where, it), more: [], acts: [] };
      return { nodes: [list.length === 1 ? 'Claude wants your OK first. ' : 'Claude wants your OK on ' + plural(list.length, 'change', 'changes') + '. ', whenEl(first.at || (reps[0] ? reps[0].at : Date.now()), 'Sent ')],
        more: (reps.length ? reps.filter(r => r.alone) : [null]).map(r => wordsEl(r ? r.summary : first.summary, true)).filter(Boolean), acts: [] };
    };
    /* a part of a joined page (0.2.13): each change on a line of its own, with its buttons */
    pg.part = where => { const mine = (pg.top && pg.top.t) || t, go = t3GoFor(p, mine, reps); return opens().map(({ e, i }) => { const a = askOf(p, e, i, mine || null, pg, where, go); return partBox('approval', a.text, a.acts, a.extra || []); }); };
    return pg;
  }
  /* A part of a joined page: its type's icon, its words, what goes under them and its buttons (0.2.13, Leaders Main
     Box, Round 3, MG1b). */
  function partBox(type, text, acts = [], extra = []) {
    const ty = NEWS_TYPES[type], a = acts.filter(Boolean);
    const el = h('div', { class: 'lc-part', 'data-t': type },
      h('span', { class: 'lc-part-ic', title: ty.name, html: iconSvg(ty.icon, 12) }),
      h('div', { class: 'lc-part-body' }, h('p', { class: 'lc-part-text', dir: 'auto' }, h('span', { class: 'sr-only' }, ty.name + ': '), ...text),
        ...extra.filter(Boolean), a.length ? h('div', { class: 'ld-acts lc-part-acts' }, ...a) : null));
    el.style.setProperty('--m', ty.color);
    const p = el.querySelector('.lc-part-text');
    p.title = [...p.childNodes].filter(n => !(n.classList && n.classList.contains('sr-only'))).map(n => n.textContent).join('');
    return el;
  }
  /* Attachment: what Claude added, each whole (One Leader Card, Round 1, C1: "the full clickable note, then [Delete]"):
     a note as it shows under a task's description, a task and a link by name, each with Delete; every update of a
     finish on one page (M2). */
  function addedPage(p, reps, t, key, it = null) {
    const merged = () => { const live = reps.filter(r => r.add && addLive(p, r.add));
      if (!live.length) return null;
      const uniq = list => list.filter((id, i) => list.indexOf(id) === i), notes = uniq(live.flatMap(r => r.add.notes));
      /* a note added and brought up to date in the same turn is one note added */
      return { todos: uniq(live.flatMap(r => r.add.todos)), ms: [], notes, links: uniq(live.flatMap(r => r.add.links)), updated: uniq(live.flatMap(r => r.add.updated || [])).filter(id => !notes.includes(id)),
        groups: Math.max(0, ...live.map(r => r.add.groups || 0)) }; };
    const pg = mkPage(p, { keys: [key, ...reps.map(r => 'added:' + r.id), it ? it.key : ''], it, moment: 'added', type: 'attach', t, reps });
    pg.left = () => !!merged();
    pg.view = where => {
      const add = merged(), at = reps.length ? reps[reps.length - 1].at : it ? it.at : Date.now();
      const nodes = [...sayNodes(p, 'added', { what: add ? addedWords(p, add) : it ? it.v.what : 'what it sent' }, null, where, it), ' ', whenEl(at, reps.length ? 'Sent ' : '')];
      const sums = reps.filter(r => r.alone && !r.entry && !r.rounds.length).map(r => wordsEl(r.summary, true));
      return { nodes, more: [...sums, add ? addedTiles(p, add, pg, where) : null].filter(Boolean), acts: [] };
    };
    pg.go = () => t3GoFor(p, t, reps, cardTask(pg));
    pg.part = where => { const add = merged(); return add ? [partBox('attach', ['Added ' + addedWords(p, add) + '.'], [], [addedTiles(p, add, pg, where)])] : []; };
    return pg;
  }
  const noteTile = (p, n) => h('button', { class: 'pv-tnote lc-note' + (byClaude(n) ? ' by-claude' : ''), type: 'button', 'data-id': n.id, title: 'Open ' + noteHead(n),
    onclick: e => { e.stopPropagation(); hold(); if (bub) hide();
      const big = e.currentTarget.closest('.ch-modal');    // in the large view, a side bar that comes out of it (N1)
      if (big) FullView.openDocked(big, p.id, { nid: n.id }); else FullView.openNote(p.id, n.id); } },
    h('span', { class: 'pv-tnote-h', dir: 'auto' }, h('span', { class: 'note-ic', 'aria-hidden': 'true', html: iconSvg(noteIcon(n), 16) }), h('span', { class: 'pv-tnote-t' }, noteHead(n))),
    notePreview(n) ? h('span', { class: 'pv-tnote-b', dir: 'auto' }, notePreview(n).slice(0, 400)) : null,
    h('span', { class: 'pv-note-at' }, ...[byClaude(n) ? iconEl('claude', 12) : null, fmtStamp(n.updatedAt || n.at) + (byClaude(n) ? ' · By Claude' : '')].filter(Boolean)));
  /* The milestone tasks went into, over them, said once however many (Milestone of an Added Task, Round 1: A1, B2). */
  const msHead = (p, m, where) => h('button', { class: 'lc-att-ms', type: 'button', 'data-ms': m.id, title: 'Open this milestone', onclick: e => {
    e.stopPropagation(); hold();
    if (where === 'say') hide();
    const big = e.currentTarget.closest('.ch-modal');        // in the large view, in its side bar, as a note and a task
    if (big && !milestoneArchived(p, m)) return FullView.openDocked(big, p.id, { mid: m.id });
    if (big) Chat.closeFull(false);                          // one in the archive opens in the building's
    FullView.openMilestone(p.id, m.id);
  } }, h('span', { class: 'ms-flag', 'aria-hidden': 'true', html: iconSvg('flag', 12) }), h('span', { dir: 'auto' }, m.name));
  function addedTiles(p, add, pg, where, next = null) {      // next: what comes with a task on its own row, for the secretary's (79-secretary.js)
    const a = addedOf(p, add);
    const del = (kind, id, name) => act(p, pg, where, 'Delete', 'btn-quiet ld-del', 'Delete ' + name, () => deleteAdded(p, kind, id), true);
    /* each milestone's tasks together, where each is now, in the order Claude added them; one in none stays on top */
    const inMs = new Map([[null, []]]);
    for (const t of a.ts) { const m = p.milestones.find(x => x.id === t.milestoneId) || null; if (!inMs.has(m)) inMs.set(m, []); inMs.get(m).push(t); }
    const task = t => h('div', { class: 'lc-att' }, h('span', { class: 'lc-att-name' }, iconEl('task', 12), taskLink(p, t, where, pg)), next ? next(t) : null, del('task', t.id, t.text));
    const tasks = [...inMs].flatMap(([m, ts]) => [...(m ? [msHead(p, m, where)] : []), ...ts.map(task)]);
    const rest = [
      ...[...a.ns, ...a.us].map(n => h('div', { class: 'lc-att lc-att-note' }, noteTile(p, n), del('note', n.id, noteHead(n)))),
      ...a.ls.map(l => { const lt = linkTarget(l); return h('div', { class: 'lc-att' }, h('span', { class: 'lc-att-name' },
        lt.href ? h('a', { class: 'lc-att-link', href: lt.href, target: lt.blank ? '_blank' : null, rel: 'noopener', dir: 'auto', title: lt.title }, lt.name) : h('b', { dir: 'auto' }, lt.name)), del('link', l.id, lt.name)); }),
      ...(a.gs.length ? [h('div', { class: 'lc-att' }, h('span', { class: 'lc-att-name' }, iconEl('attack', 12), h('a', { class: 'lc-att-link', href: '#', title: a.gs.map((g, i) => (i + 1) + '. ' + (g.name || 'Wave ' + (i + 1))).join('\n'),
        onclick: e => { e.preventDefault(); e.stopPropagation(); Chat.closeFull(); Attack.openOn(p); } }, 'Open them in Attack')), del('waves', '', 'the waves'))] : []),
    ];
    if (rest.length && inMs.size > 1) rest[0].classList.add('lc-att-after');      // not one of the last milestone's
    return h('div', { class: 'lc-atts' }, ...tasks, ...rest);
  }
  /* Delete, on what Claude added: it goes from the city, with Undo in a toast. */
  function deleteAdded(p, kind, id) {
    if (kind === 'waves') {
      const { say, undo } = Attack.undoWaves(p);
      redrawTalk();
      toast(say, '', { label: 'Undo', run: () => { undo(); redrawTalk(); } });
      return;
    }
    let back = null, name = '';
    if (kind === 'task') { const i = p.todos.findIndex(t => t.id === id); if (i < 0) return; const t = p.todos[i]; name = t.text; p.todos.splice(i, 1); back = () => p.todos.splice(Math.min(i, p.todos.length), 0, t); }
    else if (kind === 'link') { const i = p.links.findIndex(l => l.id === id); if (i < 0) return; const l = p.links[i]; name = linkTarget(l).name; p.links.splice(i, 1); back = () => p.links.splice(Math.min(i, p.links.length), 0, l); }
    else {
      const t = noteTask(p, id), list = t ? t.notes : p.notes, i = list ? list.findIndex(n => n.id === id) : -1;
      if (i < 0) return;
      const n = list[i]; name = noteHead(n); list.splice(i, 1);
      if (t && !t.notes.length) delete t.notes;
      const mocked = ClaudeInbox.unmock(p, id);                  // the Mocks note that took Needs a mock off
      back = () => { mocked(); const l = t ? (t.notes = t.notes || []) : p.notes; l.splice(Math.min(i, l.length), 0, n); };
    }
    const redo = () => { window.changed(p); if (typeof FullView !== 'undefined' && FullView.live()) FullView.render(); redrawTalk(); };
    redo();
    toast('Deleted ' + name + '.', '', { label: 'Undo', run: () => { back(); redo(); } });
  }
  /* Decision Wizard: a round Claude attached, said by whoever holds wizard rounds (Quill, C1), else the building's own
     leader (0.2.15, Round 2, W1), with Read and Undo, and since 0.2.2 Done.
     One message that grows (0.2.16, Received Round, Round 1, A1, B1, B2, and his task "Just recieved decision wizard
     round is weird": "it should tell me how many questions it has and then I can answer it. the done comes later when I
     answer it. and this should apply to all panels"): the line says how many questions it has ("with 4 questions"),
     then counts your answers in place ("Your answers are in: 3 of 4."); Wizard it first, then Read, Undo, and Done
     Answering once the first answer is in. ans: the answers' news, when it brought the page back, so
     your answers coming in never make a page of their own while the task has the round. */
  function roundPage(p, rep, t, it = null, ans = null) {
    const uk = rep ? rep.id + ':' + t.id : it ? it.id : '';
    const rh = holderOf('rounds');
    const pg = mkPage(p, { keys: [rep ? 'round:' + rep.id + ':' + t.id : '', it ? it.key : '', ans ? ans.key : ''], it: it || ans, moment: 'round', type: 'wizard', t, sp: rh ? voiceOf(rh) : speakerOf(p), reps: rep ? [rep] : [] });
    pg.ans = ans; pg.fromAns = !rep && !it;
    pg.left = () => undos.has(uk);
    pg.ask = roundWaits(p, t);                               // to answer, then its Done Answering to press: it waits on you (Round 4)
    const title = () => (t.round ? t.round.title : it ? it.v.round : '');
    const size = () => (t.round ? roundSize(roundState(t)) : it && it.v.size ? it.v.size : null);
    /* your answers so far, as the round has them now: "7 of 8", said with it */
    const got = () => { const rs = t.round ? roundState(t) : null; return rs && rs.answered > 0 ? { n: rs.answered, total: rs.total } : null; };
    const said = a => (a ? ' Your answers are in: ' + a.n + ' of ' + a.total + '.' : '');
    const acts = (where, go) => [t.round ? wizardBtn(p, t) : null, t.round && where === 'view' ? picksBtn(p, pg, t, go) : null, t.round ? roundRead(p, t, pg, where) : null,
      undos.has(uk) ? act(p, pg, where, 'Undo', 'ld-undo', 'Take back the wizard round', () => { ClaudeInbox.undo(p, undos.get(uk)); undos.delete(uk); }) : null,
      t.round ? doneBtn(p, pg, where, t, go) : null, where === 'view' ? laterBtn(p, t, go) : null];
    pg.go = () => t3GoFor(p, t, rep ? [rep] : []);
    pg.view = where => {
      const a = got();
      return {
        nodes: [...sayNodes(p, 'round', { task: t.text, round: title(), size: size() }, t, where, it), ...(rep ? [' ', whenEl(rep.at, 'Sent ')] : []), ...(a ? [said(a)] : [])],
        more: [rep && rep.alone && !rep.entry ? wordsEl(rep.summary, true) : null].filter(Boolean), acts: acts(where, pg.go()).filter(Boolean) };
    };
    pg.part = (where, view = '') => { const n = size();
      return [partBox('wizard', ['Attached a wizard round' + (n ? ' with ' + n : '') + ', ' + title() + '.' + said(got())], acts(where, pg.go()),
        [where === 'view' && t.round && RoundRead.isOpen(t) ? RoundRead.el(p, t, pg.sp, view) : null])]; };
    return pg;
  }
  /* The round of a conversation opened again after Later, from its task's T3 mark: its part, with everything but Later, so
     it can be read and answered where it is. */
  const laterPart = (p, t, view) => roundPage(p, null, t).part('view', view);
  /* Claude's picks in one press (B1: "you can take Claude picks in one press or answer them. if claude doesn't recommend
     all, it will take answers with only Claude recommendations in. the rest are left open"), on a round being read.
     With a pick for all that is open the round ends there, as Done Answering ends it; else the rest stays open, for the
     wizard, and so it does while Claude is still at work there. */
  function picksBtn(p, pg, t, go) {
    return RoundRead.isOpen(t) ? picksEl(p, t, go && go.th && !workOn(p, pg) ? go.th : null, 'rrPicks') : null;
  }
  /* th: the thread its "done" can go to now, or none; then: once the round ended with the press. */
  function picksEl(p, t, th, id, then = () => {}) {
    if (!RoundRead.canAnswer(t)) return null;
    const edits = pickEdits(t.round);
    if (!edits.length) return null;
    const left = roundState({ round: { ...t.round, a: answerRound(t.round, edits) } }).open;
    const ends = !left && !!th && !T3.why() && !roundDone(t);
    return h('button', { id, class: 'btn btn-small b-claude-tick ld-picks', type: 'button', title: ends ? 'Answers what is open with what Claude recommends, and tells Claude to go on' : 'Answers what is open with what Claude recommends' + (left ? '. ' + plural(left, 'question stays', 'questions stay') + ' open' : ''), onclick: e => {
      e.stopPropagation();
      if (ends) Chat.ended(p);
      Rounds.answer(getProject(p.id), t, pickEdits(t.round)).then(ok => { if (ok && ends && !roundState(t).open) { doneAnswering(getProject(p.id), t, th); laterMoved(p); then(); } });
    } }, ends ? 'Go with Claude’s picks' : 'Take Claude’s picks');
  }
  /* The pages of a turn's updates (or one update on its own), one per type (M2): what asks, each round, what it added.
     key names the turn: its finish, or its session while it works, or the update. old are the conversation's earlier
     turns (0.2.13, Round 4, C2 and C2a): what they ask still waits, and so does a round whose Done is still to press;
     what they added has left. A round Done was pressed for has gone. own is the name the turn has for its task, t the
     task itself. */
  function repPages(p, reps, own, t, key, old = []) {
    const out = [], all = [...reps, ...old];
    const names = all.map(r => r.entry).filter((n, i, a) => n && a.indexOf(n) === i).filter(n => { const e = entryOf(n); return !!e && ClaudeInbox.askIdx(e).length > 0; });
    if (names.length) out.push(asksPage(p, names, all.filter(r => names.includes(r.entry)), own, 'asks:' + key, null, t));
    const rounds = (list, still) => { for (const rep of list) for (const r of rep.rounds) {
      const t = p.todos.find(x => x.id === r.tid);
      if (!t || !t.round || t.round.title !== r.title || roundDone(t) || isLater(t) || out.some(x => x.moment === 'round' && x.t === t)) continue;   // taken off, another round since, Done or Later
      if (!still || roundWaits(p, t)) out.push(roundPage(p, rep, t));
    } };
    rounds(reps, false); rounds(old, true);
    const adds = reps.filter(r => r.add && addLive(p, r.add));
    if (adds.length) out.push(addedPage(p, adds, t, 'added:' + key));
    return out;
  }
  /* Any other piece of news: its line, and its buttons. No Check T3 on them since The Leader's Terminal (Round 2, M3, 16
     and 18: "no check T3, you can open then go to t3 from big view"). line: the same with the task's title in it, a
     link, for the leader's panel, which has no line of its own for the task. */
  function itemPage(p, it) {
    const t = taskFor(p, it);
    const pg = mkPage(p, { keys: [it.key], it, moment: it.moment, type: newsType(it.moment, it.v), t, sp: speakerFor(it) });
    const seen = () => (it.moment === 'review' ? reviewedAttack(p, it) : null);      // three numbers under what was reviewed (Extra Review, Round 2, part 6)
    pg.view = where => ({ nodes: sayNodes(p, it.moment, it.v, t, where, it), more: seen() ? [Reviews.numbers(p, seen(), it.v)] : [], acts: actsOf(p, it, pg, where) });
    pg.line = () => ({ k: it.key, at: it.at, nodes: lineNodes(p, leaderParts(it.moment, it.v), t), acts: actsOf(p, it, pg, 'view') });
    if (it.moment === 't3closed') pg.go = () => t3GoTask(p, t);
    /* a send held while T3 was closed is left while it is held: Open T3 keeps the page, so Send it is there once T3
       has started; Send it, a new send for the task or its x take it away (UX inspection, F6.1) */
    if (it.moment === 't3closed') pg.left = () => typeof T3 !== 'undefined' && !!T3.held(it.ref.held);
    /* a part of a joined page: its line, and its buttons */
    pg.part = where => [partBox(pg.type, sayNodes(p, it.moment, it.v, t, where, it), actsOf(p, it, pg, where))];
    return pg;
  }
  /* A leader's line with the task's title in it, a link that opens it. */
  const lineNodes = (p, parts, t) => parts.map(x => (x.blank === 'task' && t ? taskA(p, t, x.full, 'Open ' + x.full, 'view') : x.full || x.text));
  /* A page about a task, not about a session of Claude's: the thread its latest session had, else any T3 thread the
     task keeps; a session in a terminal does not keep it out of T3, as it does on Claude's pages. */
  const t3GoTask = (p, t) => t3GoFor(p, t) || t3Go(p, t, null, null);
  /* A piece of news, or a conversation, as its page. */
  function pageOfItem(p, it) {
    if (it.ref && it.ref.session && ['working', 'waiting', 'failed', 'finished'].includes(it.moment)) {
      const s = sessOf(p, it.ref.session);
      return convPage(p, { moment: it.moment, v: it.v, s, it, reps: it.moment === 'finished' ? repsOf(it).filter(r => !builtAt(p, r)) : [] });
    }
    if (it.moment === 'asks' && entriesOf(it).length) return asksPage(p, entriesOf(it), entriesOf(it).map(n => [...st.reports].reverse().find(r => r.entry === n)).filter(Boolean), it.v.task || '', it.key, it, taskFor(p, it));
    if (it.moment === 'added') return addedPage(p, addRepsOf(it), taskFor(p, it), it.key, it);
    if (it.moment === 'round') return roundPage(p, reportOf(it.ref.report), taskFor(p, it), it);
    /* your answers bring the round's own page back, unread, with them counted in it (0.2.16, A1: one message that grows) */
    if (it.moment === 'answers') return roundPage(p, null, taskFor(p, it), null, it);
    return itemPage(p, it);
  }
  function actsOf(p, it, pg, where) {
    const out = [];
    /* a send held while T3 was closed (0.1.91, L3): Open T3, then Send it */
    if (it.moment === 't3closed' && typeof T3 !== 'undefined' && T3.held(it.ref.held)) {
      out.push(act(p, pg, where, 'Open T3', 'ld-t3', 'Opens T3 Code, so the send can go', () => T3.openApp(it.ref.held), true));
      out.push(act(p, pg, where, 'Send it', 'ld-open', 'Sends it to T3 again, now T3 is open', () => { readIds([it.id]); T3.retry(it.ref.held); }));
    }
    /* the reviews of a wave, or the one you asked for (1.0.24), which reading settles */
    if (it.moment === 'review' && reviewedAttack(p, it)) {
      const a = reviewedAttack(p, it), one = !!it.v.key;
      out.push(act(p, pg, where, one ? 'Read the review' : 'Read the reviews', 'ld-read', one ? 'What it tried, and what is left for you' : 'Opens them at the first you have not read', () => Reviews.open(p, a, it.v.key || '')));
    }
    /* an attack its leader made by itself came back (The One-Click Attack, Round 2, part 6): its report, and the attack. The
       bubble makes way, and the message stays until its branch is decided on. */
    if ((it.moment === 'back' || it.moment === 'back_none') && reviewedAttack(p, it)) {
      const to = (label, cls, title, go) => h('button', { class: 'btn btn-small ' + cls, type: 'button', title, onclick: e => { e.stopPropagation(); hold(); if (where === 'say') hide(); go(); } }, label);
      out.push(to('Read the report', 'btn-quiet ld-read', 'What it decided, what it did, and what waits for you', () => AttackReport.open(p, reviewedAttack(p, it))));
      if (it.moment === 'back') out.push(to('Open the attack', 'btn-quiet ld-attack', 'Opens the Attack panel, to try its branch, keep it or throw it away', () => Attack.openOn(p)));
    }
    return out.filter(Boolean);
  }

  /* ---------- the status card and the project view: a building's pages, read as they show them ---------- */
  /* Its waiting news, held while its status card or project view shows it; each is read as its page shows. A newer item
     under the same key replaces the one held (0.2.13, his task "Fix the leader card's right arrow getting stuck on one
     page"): a finish said again was held twice, as two pages that started with the same key. */
  function take(pid) {
    const mine = live().filter(it => it.pid === pid);
    const have = (held.get(pid) || []).filter(x => !mine.some(it => it.key === x.key && it.id !== x.id));
    held.set(pid, [...have, ...mine.filter(it => !have.some(x => x.id === it.id))]);
    return sortItems(held.get(pid) || []);
  }
  const dropHeld = (pid, id) => { const l = held.get(pid); if (l) held.set(pid, l.filter(x => x.id !== id)); };
  /* Let go of what a building held once neither its status card nor its project view shows it. */
  function release(pid) {
    if (!pid) return;
    if (Bubble.openId() === pid || (typeof FullView !== 'undefined' && FullView.shows(pid))) return;
    held.delete(pid);
    unfolded.delete(pid);                                    // its card closed: a long page folds again
    if (typeof Chat !== 'undefined') Chat.release(pid);      // and its panel opens on what needs you
  }

  /* ---------- a building's pages, put together (0.2.13, Leaders Main Box, Rounds 3 and 4) ---------- */
  /* Every page above goes into a group, and each group is one page: Claude's conversation with everything its turn sent
     and what an earlier turn still asks ('c:' and its session); what Claude sent with no conversation, by its task
     ('u:'), where your answers to a round on that task join it too; the building's news on one task ('n:'); the rest on
     their own. Your answers and a send held while T3 is closed join Claude's conversation on their task (MG2). items
     is the building's news as the place has it: what a card read and holds, or what waits in News. The same on the
     status card, the leader card and in the bubble. */
  const CLAUDE_MOMENTS = new Set(['asks', 'round', 'added', 'answers', 't3closed', 'finished', 'failed', 'waiting', 'working']);
  const isTicked = t => !!t && (typeof T3 !== 'undefined' ? T3.isTicked(t) : !!t.done);
  function pagesOf(p, items, where) {
    const groups = new Map(), said = new Set(), convs = [];
    const put = (gk, pg) => {
      if (!pg) return null;
      let g = groups.get(gk);
      if (!g) groups.set(gk, g = { gk, subs: [], conv: null, t: null });
      if (pg.keys.length && g.subs.some(x => x.keys[0] === pg.keys[0])) return g;          // one page per key: a copy held twice is one
      g.subs.push(pg);
      if (!g.t && pg.t) g.t = pg.t;
      return g;
    };
    const conv = (gk, pg) => { const g = put(gk, pg); if (g && !g.conv && g.subs.includes(pg)) { g.conv = pg; if (pg.t) g.t = pg.t; convs.push(g); } return g; };
    const sayReps = reps => { for (const rep of reps) { said.add(rep.id); if (rep.entry) said.add('e:' + rep.entry); } };
    const voice = typeof ClaudeWork !== 'undefined' ? ClaudeWork.voice(p) : [];
    const inVoice = sid => !!sid && voice.some(x => x.s.session === sid);
    /* Claude's conversations: this turn's head and what it sent, and what an earlier turn asks that still waits (C2) */
    const itsOwn = r => !builtAt(p, r);                        // not a merged task's, which is on that task's page
    for (const x of voice) {
      const cur = (x.moment === 'finished' ? finishReports(x.s) : heldReports(x.s)).filter(itsOwn);
      const old = st.reports.filter(r => r.sid === x.s.session && !r.alone && !cur.includes(r) && itsOwn(r));
      const own = ownTask(x.v.task, x.s, cur), key = x.moment === 'finished' ? finKey(x.s) : 'held:' + x.s.session;
      const g = conv('c:' + x.s.session, convPage(p, { moment: x.moment, v: x.v, s: x.s, reps: cur }));
      for (const pg of repPages(p, cur, own, turnTask(p, own, x.s, cur), key, old)) put(g.gk, pg);
      sayReps(cur); sayReps(old);
    }
    /* a finish whose session the city no longer sees: its updates' pages from it */
    for (const it of items) {
      if (it.moment !== 'finished' || inVoice(it.ref.session)) continue;
      const g = conv('c:' + it.ref.session, pageOfItem(p, it)), reps = repsOf(it).filter(itsOwn);
      if (reps.length && !reps.some(r => said.has(r.id))) { for (const pg of repPages(p, reps, it.v.task, taskFor(p, it), it.key)) put(g.gk, pg); sayReps(reps); }
    }
    const byTask = t => (t && convs.find(g => g.t === t)) || null;
    /* what the merges sent about a task, on the page of the conversation that built it */
    for (const rep of st.reports) {
      const own = rep.pid === p.id && !said.has(rep.id) ? builtAt(p, rep) : null;
      if (!own) continue;
      const g = convs.find(x => sureThread(p, x.conv.s) === own.th.id) || byTask(own.t);
      for (const pg of repPages(p, [rep], own.t.text, own.t, 'm:' + rep.id)) put(g ? g.gk : 'u:' + own.t.id, pg);
      sayReps([rep]);
    }
    for (const it of items) {
      if (it.moment === 'finished' || it.moment === 'asks' || it.moment === 'waiting') continue;   // above; from inbox/pending below; Claude's own page while it waits
      if (it.ref && [it.ref.report, ...(it.ref.reports || [])].some(r => r && said.has(r))) continue;
      if (NEWS_CLAUDE.has(it.moment) && inVoice(it.ref.session)) continue;
      if (inVoice(finSid(it))) continue;                     // an earlier turn's part: its conversation says what of it still waits (C2a)
      if (roundOver(it)) continue;                           // held on a card since before its round went
      const pg = pageOfItem(p, it);
      if (!pg) continue;
      const t = pg.t, sid = (it.ref && it.ref.sid) || '';
      if (it.moment === 'failed') { conv('c:' + it.ref.session, pg); continue; }
      let gk = 'i:' + it.key;
      if (finSid(it)) gk = 'c:' + finSid(it);
      else if (['round', 'added', 'answers', 't3closed'].includes(it.moment)) {
        const g = (sid && groups.get('c:' + sid)) || byTask(t);
        if (g) gk = g.gk;
        else if (it.moment !== 't3closed') gk = 'u:' + (t ? t.id : tkey(it.v.task) || it.key);
      } else if (/^(behind|due|one_left|week)/.test(it.moment)) gk = 'n:' + (t ? t.id : it.key);
      put(gk, pg);
    }
    /* what Claude asks first, for as long as it waits in inbox/pending */
    for (const e of (typeof ClaudeInbox !== 'undefined' ? ClaudeInbox.pending().filter(x => tkey(x.project) === tkey(p.name)) : [])) {
      if (said.has('e:' + e.name) || !ClaudeInbox.askIdx(e).length) continue;
      const rep = [...st.reports].reverse().find(r => r.entry === e.name) || null;
      const pg = asksPage(p, [e.name], rep ? [rep] : [], rep ? rep.task : '', 'asks:' + e.name, null, repTask(p, rep));
      const g = (rep && rep.sid && groups.get('c:' + rep.sid)) || byTask(pg.t);
      put(g ? g.gk : 'u:' + (pg.t ? pg.t.id : 'e:' + e.name), pg);
    }
    const pages = [];
    for (const g of groups.values()) {
      const pg = joinPages(p, g);
      if (!pg) continue;
      /* a tick ends a turn's page, unless something on it still waits on you, or Claude is still at it (Round 4, C1) */
      const busy = g.conv && (g.conv.moment === 'working' || g.conv.moment === 'waiting');
      if (isTicked(pg.t) && !pg.ask && !busy && g.subs.some(x => CLAUDE_MOMENTS.has(x.moment))) continue;
      pg.items = items.filter(it => pg.keys.includes(it.key));
      pages.push(pg);
    }
    const keep = pages.filter(pg => (where === 'view' && pg.ask) || !hiddenPg(pg));
    /* among the same type, Claude's conversations before the building's news, one handed back before those still at
       work (1.0.19, Claude at Work, Round 1, C1): with two at work it was page 4 of 4, behind both */
    const turn = pg => (!convOf(pg) ? 2 : atWork(pg) ? 1 : 0);
    return keep.map((pg, i) => ({ pg, i })).sort((a, b) => rk(a.pg.type) - rk(b.pg.type) || turn(a.pg) - turn(b.pg) || a.i - b.i).map(x => x.pg);
  }
  /* What a page holds besides its own words, each in its box, in the types' order; the panel leaves out what Claude added,
     which it shows in the conversation, where it came. */
  const partsOf = (pg, where, all = false, view = '') => (pg.ord || [pg]).filter(x => x.part && x !== pg.conv && (all ? x.moment !== 'added' : x !== pg.base || x.moment === 'asks')).flatMap(x => x.part(where, view));
  /* On the status card a page with many parts shows its first 2, the rest folded behind Show 4 more, which opens them
     in place until the card closes (1.0.1, Enter Never on the Side, Round 1, L1: "it should not be this long anyway").
     The parts that ask your OK come first, so the first 2 are most often what waits on you. The leader's bubble shows
     every part. */
  const CARD_PARTS = 2;
  const unfolded = new Map();                                // a building's pages opened on its card, by group, while the card stays open
  function foldParts(p, pg, where, parts) {
    if (where !== 'card' || parts.length <= CARD_PARTS) return parts;
    const open = !!unfolded.get(p.id)?.has(pg.gk);
    const flip = e => {
      e.stopPropagation();
      const set = unfolded.get(p.id) || new Set();
      if (open) set.delete(pg.gk); else set.add(pg.gk);
      unfolded.set(p.id, set);
      Bubble.refresh();                                      // drawn again, the focus stays on it by its id
    };
    const fold = h('button', { id: 'lcFold-card', class: 'lc-fold', type: 'button', 'aria-expanded': String(open), onclick: flip },
      h('span', { class: 'lc-fold-ic', 'aria-hidden': 'true', html: iconSvg('caretR', 8) }), open ? 'Show fewer' : 'Show ' + (parts.length - CARD_PARTS) + ' more');
    return [...(open ? parts : parts.slice(0, CARD_PARTS)), fold];
  }
  /* A group as one page. One page alone is as it was. Several are Claude's page, or the most pressing one's, with the
     rest as parts under its words, each with its type's icon and its buttons, in the types' order (MG1b, partsOf): its
     label is the most pressing part's; it waits on you when any part does; a round and your answers to it are one part. */
  function joinPages(p, g) {
    if (!g.subs.length) return null;
    const subs = g.subs.slice();
    /* the page your answers brought back joins the round's own, when it is up too (0.2.16) */
    for (const a of subs.filter(x => x.moment === 'round' && x.fromAns)) {
      const r = subs.find(x => x !== a && x.moment === 'round' && !x.fromAns && x.t && x.t === a.t);
      if (r) { r.ans = a.ans; r.keys = [...new Set([...r.keys, ...a.keys])]; r.ask = r.ask || a.ask; subs.splice(subs.indexOf(a), 1); }
    }
    const ord = subs.map((pg, i) => ({ pg, i })).sort((a, b) => rk(a.pg.type) - rk(b.pg.type) || a.i - b.i).map(x => x.pg);
    const base = g.conv || ord[0];
    if (subs.length === 1) { Object.assign(base, { gk: g.gk, subs, ord, base, conv: g.conv }); return base; }
    const rest = ord.filter(x => x !== base), rh = holderOf('rounds'), quill = rh ? 'ld:' + rh.id : null;
    const pg = mkPage(p, { keys: [...new Set(subs.flatMap(x => x.keys))], it: base.it, moment: base.moment, type: ord[0].type, t: base.t || g.t,
      sp: subs.every(x => x.sp.k === quill) ? base.sp : speakerOf(p) });
    Object.assign(pg, { gk: g.gk, subs, ord, base, conv: g.conv, s: base.s || null });
    for (const k of ['closes', 'talk', 'w', 'reps']) if (base[k]) pg[k] = base[k];
    pg.ask = subs.some(x => x.ask);
    pg.left = () => subs.some(x => (x.left && x.left()) || x.isConv);
    pg.view = where => base.view(where);
    pg.go = () => { for (const x of [base, ...ord]) { const go = x.go(); if (go) return go; } return null; };
    for (const x of subs) x.top = pg;
    return pg;
  }
  /* A building's pages: the leader's panel ('view') and the status card ('card') read and hold its news; under the
     project view the status card is hidden, so what it would say waits for the panel, or News. The status card leaves
     out what its x took away; the panel keeps what waits on you until it is answered (X1). */
  function cardList(p, where) {
    const items = where === 'card' && typeof FullView !== 'undefined' && FullView.shows(p.id) ? sortItems(held.get(p.id) || []) : take(p.id);
    return pagesOf(p, items, where);
  }
  const cardPages = (p, where = 'card') => cardList(p, where);
  /* The status card (S1): its pages one at a time with "< 1 / 3 >" (the 0.1.94 topics' arrows, going round at the
     ends), its page kept per building while the page stays open, by its group since 0.2.13, so the arrows always move;
     with nothing to say, the leader's greeting. A page shown on a card is seen. */
  const flipAt = new Map(), drawn = new Map();               // drawn: each card's pages as it last showed them, for where a page goes after a click
  /* Needs you and News, each with its count. */
  function tabsEl(where, count, on, pick) {
    const pickAt = k => { pick(k); const b = $('#ldTab-' + where + '-' + k); if (b) b.focus({ preventScroll: true }); };
    return h('div', { class: 'lc-tabs', role: 'tablist', 'aria-label': 'What the leader has', onkeydown: e => {
      const d = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0, ks = Object.keys(KIND_NAME).filter(count);
      if (!d) return;
      e.preventDefault(); e.stopPropagation();
      pickAt(ks[(ks.indexOf(on) + d + ks.length) % ks.length]);
    } }, ...Object.keys(KIND_NAME).map(k => { const n = count(k);
      return h('button', { id: 'ldTab-' + where + '-' + k, class: 'lc-tab', type: 'button', role: 'tab', 'data-k': k, 'aria-selected': String(k === on), tabindex: k === on ? '0' : '-1', disabled: !n,
        onclick: e => { e.stopPropagation(); pickAt(k); } }, KIND_NAME[k], h('b', null, String(n))); }));
  }
  /* On the map only what needs you shows (his note on A1: "In the city, only what needs me appear ... and a number to
     suggest how many more inside"): the rest is counted in a line at the card's foot, flashing while any of it works,
     with Open, which opens the building's conversations large (The Leader's Terminal, Round 2, M3, 16). */
  function insideEl(p, rest, open) {
    const n = k => rest.filter(pg => kindOf(pg) === k).length, you = n('you'), work = n('work'), news = n('news');
    const bits = [you ? you + (you === 1 ? ' needs you' : ' need you') : '', work ? work + ' working' : '', news ? news + ' news' : ''].filter(Boolean);
    const btn = open && Chat.can() ? h('button', { id: 'lcOpen', class: 'btn btn-small btn-quiet lc-open', type: 'button', title: 'Open the conversations large (Shift and the key left of 1)', onclick: e => { e.stopPropagation(); open(); } }, iconEl('expand', 12), 'Open') : null;
    if (!bits.length && !btn) return null;
    return h('div', { class: 'lc-inside' + (work ? ' lc-work' : '') }, work ? h('span', { class: 'lc-ticon', 'aria-hidden': 'true', html: iconSvg('t3', 12) }) : null, h('span', null, bits.length ? bits.join(', ') + ' inside' : ''), btn);
  }
  let flat = false;                                          // the tests that check every page of a card at once lay them out flat
  function card(p, where = 'card') {
    const all = cardList(p, where), key = where + ':' + p.id, few = !flat && !whole;
    const pages = few ? all.filter(pg => kindOf(pg) === 'you') : all;
    const rest = few ? pagesOf(p, sortItems(held.get(p.id) || []), 'view').filter(pg => !pages.some(x => x.gk === pg.gk)) : [];
    const inside = pg => (few ? insideEl(p, rest, pg || rest.some(isClaudes) ? () => Chat.openPage(p, pg ? pg.gk : '') : null) : null);
    if (!pages.length) {
      flipAt.delete(key); drawn.delete(key);
      const g = greetEl(p, where), more = inside(null);
      if (!more) return g;
      if (g) { g.append(more); return g; }
      return h('div', { class: 'lc plain' }, more);
    }
    drawn.set(key, pages.map(pg => ({ gk: pg.gk, type: pg.type })));
    const readPg = pg => { if (FullView.shows(p.id)) return; sawPg(pg); };
    if (flat) { pages.forEach(readPg); return h('div', { class: 'lc-flat' }, ...pages.map(pg => pageEl(p, pg, where))); }
    const at = flipAt.get(key) || { k: '', i: 0 };
    let i = pages.findIndex(pg => pg.gk === at.k);
    if (i < 0) i = Math.min(at.i, pages.length - 1);
    const dots = [pages.slice(0, i).some(unseenPg), pages.slice(i + 1).some(unseenPg)];
    flipAt.set(key, { k: pages[i].gk, i });
    const go = d => {
      const j = (i + d + pages.length) % pages.length;
      flipAt.set(key, { k: pages[j].gk, i: j });
      Bubble.keepTop();
      Bubble.refresh();
      const b = $('#ldFlip' + (d < 0 ? 'Prev' : 'Next') + '-' + where); if (b) b.focus({ preventScroll: true });
    };
    const el = pageEl(p, pages[i], where, { i, n: pages.length, dots, go }), foot = inside(pages[i]);
    if (foot) el.append(foot);
    readPg(pages[i]);
    return el;
  }
  /* The greeting on the status card: where the building stands, and its next task in the task's line. */
  function greetEl(p, where) {
    const l = leaderOf(p);
    if (!l) return null;
    const pg = mkPage(p, { keys: [], moment: 'greet', type: null, t: nextTask(p) });
    pg.view = () => ({ nodes: [leaderGreeting(p, Date.now(), true)], more: [], acts: [] });
    return pageEl(p, pg, where);
  }
  /* What the leader's panel shows of a building besides its conversations (77-chat.js): its own news, a line each with
     its buttons, and with none of it where the building stands. */
  const linesOf = pg => (pg.ord || [pg]).filter(x => x.line).map(x => x.line());
  function greeting(p) {
    const g = leaderGreetingOf(p);
    return lineNodes(p, leaderParts(g.moment, g.v), nextTask(p));
  }

  /* ---------- the card: one page, the same in the bubble and on the status card ---------- */
  /* The arrows stay where they are as you flip (1.0.37, "The arrows of the leader should not move"): a page with no x,
     closed with Noted, keeps the x's place, so the x never comes up under the pointer; the count is as wide on every
     page; the status card keeps its top (Bubble.keepTop), and a card that scrolls keeps its head out of it. */
  /* The head: the type's icon and name in its color, the pages, and the x (Minimize too in the bubble). Then the face
     (100 px in the bubble, 48 on the status card, C2), the name and role, and the task's line, which stays put as you
     page (in the bubble the building before it). A page of Claude's is then a small view of its conversation (The
     Leader's Terminal, Round 2, M3, 16): Claude's last message, a click opening the conversation large, what needs you,
     and the box to answer in; the bubble says the leader's own line first, in its voice. Any other page has the leader's
     words and their buttons. */
  const isClaudes = pg => !!pg.conv || (pg.ord || [pg]).some(x => x.isConv || ['asks', 'round', 'added'].includes(x.moment));
  function pageEl(p, pg, where, { i = 0, n = 1, dots = [false, false], go = null } = {}) {
    const ty = pg.type ? NEWS_TYPES[pg.type] : null, sp = pg.sp, say = where === 'say', v = pg.view(where);
    const talk = isClaudes(pg) && typeof Chat !== 'undefined' ? Chat.ofPage(p, pg) : null, said = talk ? Chat.lastEl(talk, where) : null;
    /* the leader's own words: aloud in the bubble; on the card where they say what nothing else there does */
    const spoken = say || !said || (!pg.conv && pg.moment !== 'asks');
    const size = say ? sayFace() : 48;
    const pgBtn = (d, dot) => h('button', { id: say ? (d < 0 ? 'ldSayPrev' : 'ldSayNext') : 'ldFlip' + (d < 0 ? 'Prev' : 'Next') + '-' + where, class: 'icon-btn ld-flip-btn lc-pg' + (d > 0 ? ' next' : ''), type: 'button',
      disabled: say && (d < 0 ? i === 0 : i >= n - 1), 'aria-label': (d < 0 ? 'The page before' : 'The next page') + (dot ? ', one not seen yet' : ''), title: (d < 0 ? 'The page before' : 'The next page') + (dot ? ': one not seen yet' : ''),
      onclick: e => { e.stopPropagation(); go(d); } }, h('span', { class: 'lc-pg-ic', 'aria-hidden': 'true', html: iconSvg(d < 0 ? 'pgPrev' : 'pgNext', 5) }), dot ? h('i', { class: 'lc-dot', 'aria-hidden': 'true' }) : null);
    /* Left and Right on either arrow flip the pages too, as the arrows are drawn (UX inspection, F16.6) */
    const flipKey = e => {
      const d = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0;
      if (!d || !e.target.closest('.lc-pg')) return;
      e.preventDefault(); e.stopPropagation();
      const b = e.currentTarget.querySelector(d < 0 ? '.lc-pg:not(.next)' : '.lc-pg.next');
      if (b && !b.disabled) b.click();
    };
    const pager = n > 1 && go ? h('span', { class: 'ld-flip lc-pager', role: 'group', 'aria-label': 'Pages', onkeydown: flipKey }, pgBtn(-1, dots[0]), h('span', { id: say ? 'ldSayCount' : null, class: 'ld-flip-n lc-pgn', style: n > 9 ? 'min-width: ' + (16 + 16 * String(n).length) + 'px' : null }, (i + 1) + ' / ' + n), pgBtn(1, dots[1])) : null;
    /* Noted, in the x's place on a page with nothing for you to decide ("Some news has no actions. I want to close it with
       a [Noted] button instead of the [x], it feels better this way"): News, Heads up, what Claude added, an error. The x
       stays on what waits on you and on a conversation still at work, which Noted would call over, and on a round. It
       does what the x did, a finished talk's thread settling with it, under the x's id. */
    const work = workOn(p, pg), noted = !!ty && !pg.ask && pg.type !== 'wizard' && !(work && work.conv);
    const x = !ty || noted ? null : h('button', { id: say ? 'ldSayClose' : 'ldX-' + where, class: 'icon-btn lc-x', type: 'button',
      'aria-label': pg.ask ? 'Take it off here' : pg.closes ? 'Close it' : 'Take it away',
      title: pg.ask ? 'Take it off here: it waits inside the building until you answer it' : pg.closes ? 'Close it: it goes, and its T3 thread settles' : 'Take it away',
      html: iconSvg('close', 12), onclick: e => { e.stopPropagation(); xOut(p, pg, where); } });
    const mini = say ? h('button', { id: 'ldSayMin', class: 'icon-btn lc-min', type: 'button', 'aria-label': 'Minimize', title: 'Minimize: it waits in News', html: iconSvg('minus', 12), onclick: e => { e.stopPropagation(); minimize(); } }) : null;
    const wide = say && talk && Chat.can() ? h('button', { id: 'ldSayWide', class: 'icon-btn lc-wide', type: 'button', 'aria-label': 'Open the conversation large', title: 'Open the conversation large (Shift and the key left of 1)', html: iconSvg('expand', 12),
      onclick: e => { e.stopPropagation(); hide(); Chat.openPage(p, pg.gk); } }) : null;
    const gap = () => (pager ? h('span', { class: 'lc-xgap', 'aria-hidden': 'true' }) : null);      // a button's place on a page without it, so the arrows never move
    const news = work && !say && pg.type === 'news';         // at work and nothing else to say: Working, not News; the bubble's are News, with the mark beside
    const head = ty || say ? h('div', { class: 'lc-head' }, ty && !news ? h('span', { class: 'lc-type' }, h('span', { class: 'lc-ticon', 'aria-hidden': 'true', html: iconSvg(ty.icon, 14) }), h('b', { class: 'lc-tname' }, ty.name)) : null, work ? workMark(work, news) : null,
      h('span', { class: 'lc-head-end' }, pager, wide || (say && Chat.can() ? gap() : null), mini, x || gap())) : null;
    const bits = [];
    if (say) bits.push(h('button', { class: 'ld-say-bld', type: 'button', title: 'Show ' + p.name + ' on the map', onclick: () => { hold(); goTo(p.id); } }, h('bdi', null, p.name)));
    if (pg.t) { if (bits.length) bits.push(h('span', { class: 'lc-sep', 'aria-hidden': 'true' }, '·')); bits.push(taskA(p, pg.t, pg.t.text, 'Open ' + pg.t.text, where, pg)); } else if (!spoken) bits.push(h('b', { class: 'lc-conv', dir: 'auto' }, talk.name));   // with no task, its own name
    const who = h('div', { class: 'lc-who' }, h('span', { id: say ? 'ldSayFace' : null, class: 'lc-face ld-say-face' }, faceOf(sp, size)),
      h('div', { class: 'lc-wn' }, h('div', { class: 'lc-nmrow' }, h('b', { id: say ? 'ldSayName' : null, class: 'lc-nm ld-name', dir: 'auto' }, sp.name), ' ',
        sp.role ? h('span', { id: say ? 'ldSayRole' : null, class: 'lc-role', dir: 'auto' }, sp.role) : null),
        bits.length ? h('div', { id: say ? 'ldSayWhere' : null, class: 'lc-tline' }, ...bits) : null, ideaEl(work, where)), pg.moment === 'review' ? Reviews.stamp(p, 'mid') : null);
    const acts = noted ? [...v.acts, h('button', { id: say ? 'ldSayClose' : 'ldX-' + where, class: 'btn btn-small ld-noted', type: 'button',
      title: pg.closes ? 'Noted: it goes, and its T3 thread settles' : 'Noted: it goes from here and from News', onclick: e => { e.stopPropagation(); hold(); xOut(p, pg, where); } }, 'Noted')] : v.acts;
    const line = spoken ? h('p', { id: say ? 'ldSayText' : null, class: 'ld-says', dir: 'auto' }, ...v.nodes) : null;
    const boxes = foldParts(p, pg, where, [talk ? Chat.askEl(talk, where) : null, ...partsOf(pg, where)].filter(Boolean)), more = said ? v.more.filter(e => !e.classList.contains('b-claude-said')) : v.more;
    const msg = h('div', { class: 'ld-line lc-msg', 'data-moment': pg.moment, 'data-type': pg.type || '' }, line, said,
      more.length || boxes.length ? h('div', { id: say ? 'ldSayMore' : null, class: 'ld-say-more lc-more' }, ...more, boxes.length ? h('div', { class: 'lc-parts' }, ...boxes) : null) : null,
      acts.length ? h('div', { id: say ? 'ldSayActs' : null, class: 'ld-acts' }, ...acts) : null, talk ? Chat.boxEl(talk, where) : null);
    const el = h('div', { class: 'lc ' + (ty ? 'typed' : 'plain') + (sp.l ? '' : ' px-voice') + (talk ? ' lc-talk' : ''), 'data-type': pg.type || '', 'data-key': pg.keys[0] || '', 'data-where': where }, head, h('div', { class: 'lc-body' }, who, msg));
    el.style.setProperty('--t', news ? '#FF8B6B' : ty ? ty.color : '#6B6388');
    el.style.setProperty('--ld', sp.color);
    return el;
  }

  /* ---------- Reports: the leader's face beside a building's row ---------- */
  function reportFace(p, size = 24) {
    const l = leaderOf(p);
    if (!l) return null;
    const f = Leaders.face(l, size);
    f.classList.add('rp-leader');
    f.title = leaderName(l) + (l.role ? ', ' + l.role : '');
    f.removeAttribute('aria-hidden');
    f.setAttribute('role', 'img');
    f.setAttribute('aria-label', 'Led by ' + leaderName(l));
    return f;
  }

  /* What listens, as the city opens; the news itself starts once what it goes by was read (start). Until then its section
     keeps the room it had when the page was last left, so nothing under it moves. */
  function init() {
    const b = box();
    b.addEventListener('keydown', e => { if (e.key === 'Escape' && bub) { e.stopPropagation(); e.preventDefault(); minimize(); } });   // Esc minimizes (X2)
    b.addEventListener('pointerdown', () => hold());
    window.addEventListener('storage', e => { if (e.key === KEY) { st = load(); renderSection(); } });
    Art.onLoad(id => { if (bub && bub.list[bub.i] && bub.list[bub.i].pid === id) draw(); });   // its building's own art, loaded after it opened
    /* Quiet (0.1.91): its switch in the section's head; turning it off is a break, so what waited opens */
    $('#newsQuiet').addEventListener('click', () => { Hold.setQuiet(!Hold.quiet()); $('#newsQuiet').focus(); });
    Hold.onQuiet(q => {
      renderSection();
      if (typeof Settings !== 'undefined') Settings.refresh();
      toast(q ? 'Quiet: bubbles wait in News until you turn it off.' : 'Quiet is off: bubbles open again.');
      if (!q) pumpSoon();
    });
    const sec = $('#sbNews');
    let room = 0;
    try { room = +localStorage.getItem(ROOM_KEY) || 0; } catch (e) { /* none known */ }
    sec.hidden = !drawQuiet() && !room;
    sec.style.minHeight = room ? room + 'px' : '';
    window.addEventListener('pagehide', () => {
      const tall = sec.hidden ? 0 : Math.round(sec.getBoundingClientRect().height);
      if (started && (tall || sec.hidden)) try { localStorage.setItem(ROOM_KEY, tall); } catch (e) { /* no room next time */ }      // none while another panel covers it
    });
  }
  function start() {
    if (started) return;
    started = true;
    $('#sbNews').style.minHeight = '';
    edit(() => { st.items = st.items.filter(it => !roundOver(it)); });   // no Undo is left for them
    check();
    claude();
    renderSection();
    pump();
    setInterval(check, 60000);                               // a new day, a new week, and pace slipping while the city stays open
  }
  /* What a conversation's updates left in it, for the leader's panel to show where it came (77-chat.js): what Claude added,
     still there, and what it committed, of the thread's own and of the session's, the oldest first. pages: those of an
     update whose conversation the city does not know, which say their own summaries too, Claude's only words there. */
  function leftIn(p, { thread = '', session = '', pages = null } = {}) {
    const all = pages ? pages.flatMap(pg => pg.ord || [pg]) : [], own = new Set(all.flatMap(pg => pg.reps.map(r => r.id)));
    const mine = st.reports.filter(r => r.pid === p.id && (pages ? own.has(r.id) : ((thread && r.thread === thread) || (session && r.sid === session)) && !builtAt(p, r))).sort((a, b) => a.at - b.at);
    const said = pages ? [...mine.map(r => ({ id: r.id, at: r.at, text: r.summary })), ...all.flatMap(pg => (pg.words ? pg.words() : []))].filter(x => x.text) : [];
    /* a note brought up to date since shows once, where its newest version came */
    const newer = new Set(), once = r => { const not = l => (l || []).filter(id => !newer.has(id)), add = { ...r.add, notes: not(r.add.notes), updated: not(r.add.updated) };
      [...add.notes, ...add.updated].forEach(id => newer.add(id)); return { id: r.id, at: r.at, add }; };
    return { said, added: mine.filter(r => r.add).reverse().map(once).reverse().filter(x => addLive(p, x.add)), committed: mine.filter(r => r.commits && r.commits.length).map(r => ({ id: r.id, at: r.at, els: () => committedEls([r]) })) };
  }
  return { init, start, check, claude, ticked, add, report, sentRound, madeByHand, stillAt, commitsSince, renderSection, take, release, card, cardPages, openFace, reportFace, yieldTo, hide, pump, rest: () => popped(dueEntries()), redraw, plainReply, typer, speakerOf, speakerFor, faceOf,
    /* for the leader's panel: a building's pages, what waits on each, its own news, and a page's x */
    pagesFor: p => cardList(p, 'view'), kindOf, isClaudes, partsOf, linesOf, greeting, leftIn, addedTiles: (p, add, next) => addedTiles(p, add, null, 'view', next), unseenPg, sawPg, workOn, sureThread, sessOf,
    close: (p, pg) => xOut(p, pg, 'view'),
    roundWaits, busyOn, roundActs, isAside, leftByHand,                    // on Quill's screen
    isLater, leaveRound, backRound, canLeave, tendLater, laterPart,        // a round left for later (Stuck Rounds)
    roundDone, doneAnswering, withoutAnswers, leftOf, closeRound, settleRound, reopenRound,          // a round on its task's row in the Attack panel
    isShowing: () => !!bub, isHeld: () => !!bub && !bub.auto, items: () => sortItems(shown()), lineOf, typeOf: typeOfItem,
    showing: id => !!bub && bub.list.some(e => { const pg = resolve(e); return !!pg && pg.items.some(it => it.id === id); }),
    _test: { flat: v => { flat = !!v; }, whole: v => { whole = !!v; }, sayMs: ms => { sayMs = ms; }, typeMs: ms => { typeMs = ms; }, talk: () => T.state(), state: () => JSON.parse(JSON.stringify(st)), bubble: () => bub && { ids: bub.list.map(e => e.ids[0] || e.id), gks: bub.list.map(e => e.gk), i: bub.i, auto: bub.auto },
      forget: () => { st = fresh(); save(); held.clear(); undos.clear(); flipAt.clear(); }, held: pid => (held.get(pid) || []).map(x => x.id), reports: () => JSON.parse(JSON.stringify(st.reports)),
      pages: (pid, where = 'card') => { const p = getProject(pid); return p ? cardPages(p, where).map(pg => ({ type: pg.type, moment: pg.moment, keys: pg.keys, task: pg.t ? pg.t.text : '', ask: pg.ask, by: pg.sp.name,
        gk: pg.gk, parts: pg.base ? pg.subs.filter(x => x !== pg.base).map(x => x.moment) : [] })) : []; },
      say: pid => { const p = getProject(pid); return p ? sayPages(p, false).map(pg => ({ type: pg.type, moment: pg.moment, gk: pg.gk, items: pg.items.map(it => it.moment), by: pg.sp.name })) : []; } } };
})();
