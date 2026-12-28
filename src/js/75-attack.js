/* The Attack System (1.0.0): his task "The new attack system" in Nullovation City Hall, Task Improvements, planned in
   The New Attack System, Round 1, and the chat that followed; the plan is docs/attack-plan.md. In his words: "The
   attack is against one building: try to finish as much tasks as possible in one go".
   Attack, at the side bar's top, opens the Attack panel: since his task "Attack system improvements" a level 1 panel
   docked on the map's left, like the project view and All tasks (it was a popup over most of the screen). You pick a
   building, then several of its open tasks, listed by milestone as the project view lists them, each with its round
   in view, and press Attack: every task gets its own T3 thread at once, in its own copy of the building's folder on
   its own branch, as Think does for a task that needs a round and as Build it does for the rest. A task's title
   opens it in the project view, over the panel, which is back once the view closes. The T3 helper starts them and
   hands the attack to the T3 watcher, which puts each task in line as it is done, in the order they finish, and
   sends one merge at a time into the attack's merge thread; once every task is merged, Claude runs the full tests and
   pushes. Rounds waiting for you line up in Unanswered wizard rounds, beside the attack, which goes once there are
   none. A finished attack stays in Past attacks.
   What an attack is doing now comes from the watcher (T3.watchedAttacks()); the city keeps only its record, on its
   building (p.attacks, read by readAttacks in 20-model.js), so it travels with the city.
   Since 1.0.20 (his task "Move a running attack along from inside the city"; Moving an Attack Along, Round 1) a task's
   row says what it needs and moves it along in its place, no section of its own (his note: "The old UI was much
   simpler ... what I want is to show the things needed on the tasks themselves"): where it stands is a tile that opens
   its conversation, with how many questions wait there; Carry on on one that stopped; Merge it now on a merge that got
   stuck, which also goes again by itself once the folder is clean; Go on without my answers beside a round.
   Since 1.0.21 (his task "Let go of a task in a running attack, or stop the whole attack") a task can be let go of on
   its row, so the rest merge and get pushed without it, and Stop the attack ends all of it, both only when he says so;
   each asks first, in its place, saying what comes of it. What is merged stays, what is not keeps its branch; its task
   says so until an attack goes on from there (t.left, leftWork in 20-model.js).
   Since 1.0.22 (his task "Try each finished task early with what is already merged") the watcher has each finished task
   tried in its own copy with what is merged, before it joins the line: its row says so and asks nothing. Only two tasks
   that want opposite things wait on you there, saying what they disagree about and whether Claude can settle it.
   Since 1.0.23 (his task "Analyze an attack's tasks before it starts, and suggest what goes together") Analyze, beside
   Attack, has Claude read the tasks together in T3, by what they are and not by the files they change; it sends back
   groups to build in order, each something to test in one sitting, which show in the panel in the milestones' place and
   change nothing else in the project. Each task runs on a model and effort of its own, and so do the merges, picked by
   that analysis or by hand on the row, before an attack and while it runs. The next group starts by itself only with
   the toggle on, which is off.
   Since 1.0.24 (his task "Add Extra review to an attack") Extra review, a box beside Attack for the whole attack, has a
   second Claude that never saw the work review each finished task and try it out while the others still build. What is
   critical is fixed before the task merges, once; the rest is a report, on the task's row, in its panel and in Past
   attacks, and said once by the building's leader as the attack ends: with a picture, things to turn into tasks, and the
   few places in the code worth reading yourself.
   Since 1.0.25 (his task "Run several attacks at once, each on its own building"; Several Attacks at Once, Round 1)
   several run at once, never two on one building or in one folder, each with its own merges, tests and push. The panel
   shows one at a time (A1): a tile for each across its top, with how many of its tasks need you and a red mark (A2: "How
   many, on each attack"), and New attack, where you pick as before. One that is over keeps its tile, with a tick, until
   you have looked at it. The button adds them together, and an attacked building's status card has a button that opens its attack.
   While Claude reads a building's tasks it is locked in the panel (his task "Analyze Lock state while analysing"; Analyze
   Lock, Round 1): only Cancel can be pressed there, and its list is a case board (75-analyzing.js) until the groups come.
   Since 1.0.14 (his task "Attack : enhance the experience": "the attack button show status, it becomes active when the
   attack is active. the panel will show the leader. make it more alive"; Attack Experience, Rounds 1 and 2) the button
   wears the attack while it runs, the building's leader stands at the panel's top, and the end throws a street party. */
const Attack = (() => {
  let clock = 0;
  /* the building picked, the tasks picked in it, No folder ready opened, listed by milestone while there are groups, the
     groups folded, and the row whose model is being picked (a task's id, merge, or a running row's key) */
  const st = { pid: '', picked: new Set(), grey: false, byMs: false, folds: new Set(), agent: '' };
  const SEEN_KEY = 'nullovation-city:attackSeen';          // the attacks over that you have looked at, on this computer (the button's tick, and a tile's)
  const TITLE = "Attack: work on many of a building's tasks at once, in T3";
  const PICK_MAX = 20;                                     // the most tasks one ask starts (ATTACK_TASKS in the helper)
  const MOVE_MS = 20000;                                   // how long a press of Carry on or Merge it now waits for the watcher
  let waveAt = 0;                                          // when a task last merged with the panel in view: the leader stops to wave
  let looking = '';                                        // the task whose round shows what Claude would take (Go on without my answers)
  let sure = '';                                           // the task's key, or stop, that asks whether you mean it (1.0.21)
  const inOne = (id, key) => id + '/' + key;               // a row's key, in its attack: finish, stop, merge and review are in every one (1.0.25)
  const moving = new Map();                                // inOne(attack, task key, finish or stop) -> { at, sig, let }: pressed, until the watcher moves it
  const starting = new Map();                             // attack id -> when the helper was asked, until it answers
  const tuned = new Map();                                 // inOne(attack, a running row's key) -> { model, effort, at }: the model asked for it, until the watcher says it
  const view = () => $('#attackView');
  const isOpen = () => !!view() && !view().hidden;
  /* Shown: open, and not under the project view or a leader's editor, which open over it as over All tasks. */
  const shown = () => isOpen() && !FullView.isOpen() && !(typeof Leaders !== 'undefined' && Leaders.editorOpen());

  /* ---------- the record ---------- */
  const recordsOf = p => (p && Array.isArray(p.attacks) ? p.attacks : []);
  /* the running attacks, each with its building, the first started first; one building has at most one (1.0.25) */
  const live = () => DB.projects.flatMap(p => recordsOf(p).filter(a => !a.end).map(a => ({ p, a }))).sort((x, y) => x.a.at - y.a.at);
  const runOf = p => (p && live().find(r => r.p.id === p.id)) || null;
  const runningOn = p => !!runOf(p);
  /* what the panel shows: an attack, by its id, or new, where you pick a building and its tasks (A1: "One at a time") */
  let cur = 'new', lastAt = '';                            // and the attack looked at last, for the next opening
  let picking = false;                                     // New attack was pressed, or its building asked for: an attack that comes from elsewhere does not take its place
  const here = () => live().find(r => r.a.id === cur) || null;
  const viewOf = a => (a ? T3.watchedAttacks().find(x => x.id === a.id) || null : null);
  const taskOf = (p, x) => (p && x ? p.todos.find(t => t.id === x.id) || null : null);
  /* A record's tasks as they show: one let go of and taken up again in the same attack is there once, as it is now. */
  const rowsOf = a => a.tasks.filter(x => !(x.let && a.tasks.some(y => y !== x && y.id === x.id && (!y.let || y.let > x.let))));
  const inIt = a => a.tasks.filter(x => !x.let);                                    // those not let go of (1.0.21)
  /* a task a running attack still works on */
  const has = t => !!t && live().some(r => r.a.tasks.some(x => x.id === t.id && !x.merged && !x.let));
  /* A round this attack waits on for the task: not closed with Done Answering, and not one answered before the task
     joined the attack, whose answers went in its copy (his note: "the done answering in the side round panel after an
     attack appeared even though it was already done"). The record keeps the title of the round answered when the task
     joined (ra, '' with none); a record from before it takes a round answered and attached before the attack as that.
     Nor one Claude went on from (1.0.20, his task "You can remove the round from an attack if its answered and the
     thread is working": "sometimes I tell claude I am done in a conversation"): the watcher says when its thread was at
     it again after it handed the round over (went), so it leaves by itself however Claude was told. It is back when
     Claude hands back with questions of it still open: it was at it for something else. */
  function roundCame(a, x, t) {
    if (!t || !t.round) return false;
    if (typeof x.ra === 'string') return x.ra !== t.round.title;
    return !(roundState(t).done && (t.round.at || 0) < a.at);
  }
  function roundPending(a, x, t, v = viewOf(a)) {
    if (!t || !t.round || t.done || News.roundDone(t) || !roundCame(a, x, t)) return false;
    const vt = v && v.tasks.find(y => y.key === x.key);
    if (!vt) return true;
    if (['reviewing', 'fixing', 'trying', 'clash', 'done', 'merging', 'merged'].includes(vt.state)) return false;
    if (!(vt.went && (t.round.at || 0) < vt.went)) return true;
    return (vt.state === 'idle' || vt.state === 'round') && !roundState(t).done;
  }

  /* The watcher moved on: each attack's record with it, and the panel drawn again while open. */
  function fromWatch() {
    const fresh = [];
    let leftNow = fromBranches(), over = false;
    for (const r of live()) {
      const got = keepUp(r);
      if (got.left) leftNow = true;
      if (got.over) over = true;
      for (const x of got.fresh) fresh.push({ r, x });
    }
    if (leftNow) {                                               // the tasks say what waits on their branches, on their rows (1.0.21)
      if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshRounds();
      if (typeof AllTasks !== 'undefined') AllTasks.refresh();
      Bubble.refresh();
    }
    if (shown()) {
      draw(true);
      /* a task merged with its attack in view: its row bursts with the building's particles, and the leader pacing on the
         rows stops to wave (L3, burst and pace) */
      const seen = fresh.filter(o => o.r.a.id === cur);
      if (seen.length) waveAt = performance.now();
      for (const { r, x } of seen) { const row = $('[data-key="r-' + CSS.escape(x.id) + '"]', view()); if (row) Celebrate.burstAt(r.p, row.closest('li').getBoundingClientRect()); }
    }
    paintButton();
    if (over && live().length) fromWatch();                      // the next group started by itself (1.0.23): read at once, since a city opened late finds several
  }
  /* One attack's record, by the watcher's last word on it: a task merged keeps its version, an attack finished its end. An
     attack the watcher no longer knows, asked of the helper long ago, ended without a word: it ends here too. */
  function keepUp(r) {
    const v = viewOf(r.a), fresh = [];
    let moved = false, left = false, next = null;
    if (v) {
      if (r.a.then && v.state === 'running' && !v.then) { delete r.a.then; moved = true; }        // he said not by itself
      saidModels(r, v);
      if (reviewing() && v.state === 'running' && !!v.review !== !!r.a.review && Date.now() - (boxAt.get(r.a.id) || 0) > MOVE_MS) { if (v.review) r.a.review = true; else delete r.a.review; moved = true; }
      if (readsFirst() && v.state === 'running' && !!v.readFirst !== !!r.a.readFirst && Date.now() - (firstAt.get(r.a.id) || 0) > MOVE_MS) { if (v.readFirst) r.a.readFirst = true; else delete r.a.readFirst; moved = true; }
      for (const vt of v.tasks) {
        const x = r.a.tasks.find(y => y.key === vt.key);
        if (x && x.soon && vt.thread && v.env) {                 // one of a group that started by itself keeps its thread, as a send's does
          const t = taskOf(r.p, x), on = vt.on || {};
          if (vt.branch) x.branch = String(vt.branch).slice(0, 80);
          delete x.soon; moved = true;
          if (t) T3.keepThread({ pid: r.p.id, tid: t.id }, { thread: vt.thread, env: v.env }, { agent: T3.agentFor(on.model), effort: on.effort || '', ultracode: !!on.ultracode, repick: !!on.model, kind: vt.kind, title: (vt.kind === 'think' ? 'Think: ' : '') + x.title });
        }
        if (x && vt.review && vt.review.at && (!x.review || x.review.at !== vt.review.at || (vt.review.fixedAt && !x.review.fixedAt))) {     // its review is in, or what it found is fixed
          const had = x.review && x.review.at === vt.review.at ? x.review.rest : [];
          Object.assign(x, readReview({ review: { ...vt.review, env: v.env } }));
          had.forEach((y, i) => { if (y.task && x.review.rest[i]) x.review.rest[i].task = y.task; });
          moved = left = true;
        }
        if (x && vt.state === 'merged' && !x.merged) {
          x.merged = vt.mergedAt || Date.now(); if (vt.version) x.version = String(vt.version).slice(0, 30); moved = true; fresh.push(x);
          const t = taskOf(r.p, x); if (t && t.left) { delete t.left; left = true; }                       // nothing waits on a branch any more
        }
        if (x && vt.state === 'let' && !x.let) { x.let = vt.letAt || Date.now(); keepLeft(r, v, x, vt); moved = left = true; }
      }
      if (v.state === 'finished' && !starting.has(r.a.id)) {     // not while tasks are being added to it: they open it again (1.0.25)
        r.a.end = v.ended || Date.now(); if (v.pushed) r.a.pushed = true;
        if (v.stopped) r.a.stopped = true;
        if (v.dirty > 0) r.a.dirty = v.dirty;
        next = followed(r);
        if (next && next.id && cur === r.a.id) turnTo(next.id);  // in view, the panel goes on to it, before it is drawn again
        moved = true;
      }
    } else if (T3.attacking() && !starting.has(r.a.id) && Date.now() - r.a.at > 5 * 60e3) { r.a.end = Date.now(); moved = true; }
    if (moved) changed(r.p, { touch: false });
    if (moved && r.a.end) {
      /* pushed: its building's rocket, with the newest version its tasks or its last commit name */
      if (r.a.pushed && typeof Rocket !== 'undefined') Rocket.push(r.p, { id: 'attack:' + r.a.id, versions: [...r.a.tasks.filter(x => x.merged).map(x => x.version), v && Rocket.versionOf(v.last)] });
      ended(r, next);
    }
    return { left, fresh, over: !!r.a.end };
  }
  /* An attack that is over: said, its reviews as one report by its building's leader (1.0.24), and its street party, as a
     finished milestone's, the reports' holder saying it (L3, party; Round 2, M1: none with nothing merged); none for one
     he stopped. */
  function ended(r, next) {
    toast(overWords(r.p, r.a) + (next ? ' ' + next.say : ''), '', [], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(r.p) : null });
    const seen = reviewsOf(r.a);
    if (seen.length && typeof News !== 'undefined') News.add(r.p, 'review', { what: reviewWords(seen) }, { ref: { attack: r.a.id }, key: 'review:' + r.a.id });
    if (typeof Celebrate !== 'undefined' && !r.a.stopped) Celebrate.attackParty(r.p, r.a);
    for (const m of [moving, tuned]) for (const k of [...m.keys()]) if (k.startsWith(inOne(r.a.id, ''))) m.delete(k);     // nothing pressed in it carries on to the next
    boxAt.delete(r.a.id); firstAt.delete(r.a.id);
    if (cur === r.a.id) sure = st.agent = '';                   // drawn next, it is looked at
  }

  /* The group after an attack that is over, once the watcher started it by itself (1.0.23): an attack of its own on the
     building, its record made from what the click carried. Returns what the end says of it, and its id once it started. */
  function followed(r) {
    const then = r.a.then || [];
    delete r.a.then;
    if (!then.length) return null;
    const g = then[0], nv = T3.watchedAttacks().find(x => x.id === g.id);
    if (!nv || recordsOf(r.p).some(a => a.id === g.id)) return nv ? null : { say: 'The next group waits for you.' };
    r.p.attacks = [...recordsOf(r.p), { id: g.id, at: nv.started || Date.now(), folder: r.a.folder, tasks: g.tasks.map(x => ({ ...x, soon: true })), ...(r.a.review ? { review: true } : {}), ...(r.a.readFirst ? { readFirst: true } : {}), ...(then.length > 1 ? { then: then.slice(1) } : {}) }].slice(-ATTACKS_MAX);
    return { id: g.id, say: 'The next group started by itself: ' + g.name + '.' };
  }

  /* ---------- the branches an attack leaves behind (1.0.21, B2 of Better Attack System, Round 1: "Its task") ----------
     A task let go of keeps where its work is; the watcher is asked after it as the panel opens or its building does, so
     it stops saying so once the branch is merged or gone, and says so once Claude has gone on there outside an attack. */
  function keepLeft(r, v, x, vt) {
    const t = taskOf(r.p, x);
    if (!t) return;
    const left = readLeft({ left: { branch: vt.branch || x.branch, base: v.base, folder: r.a.folder, env: v.env, thread: vt.thread, at: x.let, work: vt.work } }).left;
    if (left) t.left = left;
  }
  function fromBranches() {
    const w = T3.watched();
    let any = false;
    if (w && w.branches.length) for (const p of DB.projects) {
      let here = false;
      for (const t of p.todos) {
        const l = t.left, b = l && !has(t) && (!l.env || l.env === w.env) && w.branches.find(y => y.branch === l.branch && y.folder === l.folder);   // another PC's branches are not here
        if (!b || (b.there && b.work === l.work)) continue;
        if (b.there) l.work = b.work; else delete t.left;
        here = any = true;
      }
      if (here) changed(p, { touch: false });
    }
    return any;
  }
  const lefts = () => DB.projects.flatMap(p => p.todos.filter(t => t.left && !t.done && t.left.base).map(t => ({ folder: t.left.folder, branch: t.left.branch, base: t.left.base })));
  function askLefts(p) {                                         // a building with one opens: only those, unless the panel asks after folders too
    if (p.todos.some(t => t.left && !t.done)) { if (isOpen()) askChecks(); else T3.checkFolders([], lefts()); }
  }
  /* An attack over, in words: his Stop pushes nothing, so it says where the work is. */
  function overWords(p, a) {
    const rows = rowsOf(a), n = rows.filter(x => x.merged).length, k = rows.filter(x => x.let).length;
    const kept = k ? ' ' + plural(k, 'task keeps its branch.', 'tasks keep their branches.') : '';
    const dirty = a.dirty ? ' Your folder still holds ' + plural(a.dirty, 'change', 'changes') + ' of the merge it stopped in.' : '';
    if (a.stopped) return 'The attack on ' + p.name + ' is stopped: ' + (n ? plural(n, 'task', 'tasks') + ' merged' + (a.pushed ? ' and pushed.' : ', on this PC and not pushed.') : 'nothing was merged.') + kept + dirty;
    return 'The attack on ' + p.name + ' is over: ' + plural(n, 'task', 'tasks') + ' merged' + (a.pushed ? ' and pushed.' : '.') + kept;
  }

  /* ---------- the Attack button while an attack runs (Attack Experience, Round 1, B1 and B2; Round 2, B3 and B6, as drawn) ----------
     On the button: how many tasks are merged (Attack 2/5) and a red dot while the attack waits on you; in its tooltip,
     what it is doing, the building and how long it has run. Coral work stripes slide along it, as a task Claude works on
     in T3 wears them (B3), its bolt flickering now and then; once it ends, a tick until you open the panel. */
  const overs = () => DB.projects.flatMap(p => recordsOf(p).filter(a => a.end).map(a => ({ p, a })));
  /* The ones looked at: { upTo, ids }, every one that ended up to a time and those after it one by one, since several can be
     over with one of them looked at (1.0.25). Until 1.0.24 it was the last one's id alone. Null on a computer with none. */
  function readSeen() {
    let raw = '';
    try { raw = localStorage.getItem(SEEN_KEY) || ''; } catch (e) { return { upTo: Infinity, ids: [] }; }
    if (!raw) return null;
    try { const d = JSON.parse(raw); if (d && typeof d.upTo === 'number') return { upTo: d.upTo, ids: Array.isArray(d.ids) ? d.ids : [] }; } catch (e) { /* an id, from before */ }
    const was = overs().find(x => x.a.id === raw);
    return { upTo: was ? was.a.end : Math.max(0, ...overs().map(x => x.a.end)), ids: [] };
  }
  function keepSeen(d) { try { localStorage.setItem(SEEN_KEY, JSON.stringify(d)); } catch (e) { /* not kept: it stays news */ } }
  function isSeen(a, d = readSeen()) { return !d || a.end <= d.upTo || d.ids.includes(a.id); }
  function markSeen(a) {
    const d = readSeen() || { upTo: 0, ids: [] };
    if (isSeen(a, d)) return;
    const there = new Set(overs().map(x => x.a.id));
    keepSeen({ upTo: d.upTo, ids: [...d.ids.filter(id => there.has(id)), a.id] });
  }
  const unseen = () => { const d = readSeen(); return overs().filter(x => !isSeen(x.a, d)).sort((x, y) => x.a.end - y.a.end); };
  /* The panel's tiles: every running attack, and one that is over until you have looked at it, the one in view staying. */
  function tabs() {
    const d = readSeen();
    return DB.projects.flatMap(p => recordsOf(p).filter(a => !a.end || a.id === cur || !isSeen(a, d)).map(a => ({ p, a }))).sort((x, y) => x.a.at - y.a.at);
  }
  /* What waits on you, in the rows' order: a task that asks (an OK, a question, your answers, handed back), one that
     stopped or a merge that got stuck, which wait for their button, and the last step when it does. */
  function waitsOf(r, v) {
    if (!r) return [];
    if (v && v.state === 'stopping') { const m = v.merge || {}; return m.state === 'asks' && !ownWait(m.thread) ? [{ title: '', s: asksState(m.thread, m.why) }] : []; }
    const { p, a } = r, out = inIt(a).filter(x => !x.merged).map(x => ({ title: x.title, s: stateOf(p, a, x, v) }));
    if (v && v.state === 'finishing') out.push({ title: '', s: finishState(v) });
    return out.filter(o => o.s.tone === 'ask' || o.s.act);
  }
  const asks = (r, v) => waitsOf(r, v).length > 0;
  function doing(r, v) {
    if (v && v.state === 'stopping') return 'stopping';
    if (v && v.state === 'finishing') return 'finishing';
    if (asks(r, v)) return 'waiting on you';
    return v && v.tasks.some(t => t.state === 'merging') ? 'merging' : 'working';
  }
  /* On the button: the attacks added together (Several Attacks at Once, Round 1, M1: "3/15 means 3 merged out of 15 tasks in
     all. The red dot means any of them needs you, and pointing at it lists each attack"). */
  const mergedOf = a => inIt(a).filter(x => x.merged).length;
  const needing = () => live().reduce((n, r) => n + waitsOf(r, viewOf(r.a)).length, 0);
  function paintButton() {
    const b = $('#btnAttack');
    if (!b) return;
    paintCard();
    const all = live(), over = all.length ? [] : unseen(), recs = (all.length ? all : over).map(r => r.a), waits = needing();
    const n = recs.reduce((k, a) => k + inIt(a).length, 0), m = recs.reduce((k, a) => k + mergedOf(a), 0);
    b.classList.toggle('atk-on', all.length > 0);
    b.classList.toggle('atk-ended', over.length > 0);
    const key = [all.length, over.length, m, n, waits].join();
    if (b.dataset.state !== key) {
      b.dataset.state = key;
      b.replaceChildren(...[h('span', { id: 'attackIcon', 'aria-hidden': 'true', html: iconSvg(over.length ? 'tick' : 'attack', 16) }), 'Attack',
        recs.length ? h('span', { class: 'atk-btn-count' }, m + '/' + n) : null, waits ? h('span', { class: 'atk-btn-dot', 'aria-hidden': 'true' }) : null].filter(Boolean));
    }
    const state = r => r.p.name + ': ' + doing(r, viewOf(r.a)) + ', ' + mergedOf(r.a) + ' of ' + inIt(r.a).length + ' merged';
    const one = all[0], e = over[0];
    b.title = all.length > 1 ? all.length + ' attacks running.\n' + all.map(state).join('\n')
      : one ? 'Attack on ' + one.p.name + ': ' + doing(one, viewOf(one.a)) + ', ' + took(Date.now() - one.a.at) + ' so far. ' + m + ' of ' + n + ' merged.'
        : over.length > 1 ? over.length + ' attacks are over. Open it to see.\n' + over.map(x => x.p.name + ': ' + mergedOf(x.a) + ' merged' + (x.a.pushed ? ' and pushed' : '')).join('\n')
          : e ? 'The attack on ' + e.p.name + ' is ' + (e.a.stopped ? 'stopped' : 'over') + ': ' + m + ' merged' + (e.a.pushed ? ' and pushed' : '') + '. Open it to see.' : TITLE;
  }
  /* The status card of a building under attack opens the panel on its attack, any building's alike (his task "The Attack
     under in the preview of Nullovation City is not what I want": "when The Attack is running and it is not a special case
     for the NC building"): what that attack is at, as its tile says it, and how many of its tasks are merged. A building
     with no attack running has none. Until 1.0.25 the city hall's card alone had it, saying "None running" with none. */
  function cardOf(p) {
    const r = touchScreen() ? null : runOf(p);
    if (!r) return null;
    const b = brief(r);
    return { ...b, n: mergedOf(r.a) + '/' + inIt(r.a).length, key: [b.tone, b.words, mergedOf(r.a), inIt(r.a).length].join() };
  }
  function cardButton(p) {
    const c = cardOf(p);
    if (!c) return null;
    return h('button', { id: 'bAttack', class: 'b-atk' + (c.tone === 'ask' ? ' ask' : ''), type: 'button', title: 'Opens its attack in the Attack panel', 'data-state': c.key, onclick: () => open(p) },
      h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('attack', 16) }), h('span', { class: 'b-atk-name' }, 'Attack'),
      h('span', { class: 'b-atk-say' }, c.words), h('span', { class: 'b-atk-n' }, c.n), c.tone === 'ask' ? h('span', { class: 'b-atk-dot', 'aria-hidden': 'true' }) : null);
  }
  /* the open card is drawn again once what its button says is no longer so */
  function paintCard() {
    const id = Bubble.openId(), p = id ? getProject(id) : null;
    if (!p) return;
    const has = $('#bAttack'), c = cardOf(p);
    if ((has ? has.dataset.state : '') !== (c ? c.key : '')) Bubble.refresh();
  }
  const needSay = k => (k === 1 ? '1 task needs you' : k + ' tasks need you');

  /* ---------- the building's leader at the panel's top (Attack Experience, Round 1, L1 to L3; Round 2, L4, as drawn) ----------
     While you pick, the picked building's leader; while it runs, the attacked building's (else whoever speaks for a
     building with no leader). Its face breathes, with a red ! while the attack waits on you; its line says where the
     attack stands, typed out in its voice whenever it changes; under it Claude's latest thought from the attack's
     threads, as the leaders at work show it in News. Its lines were written at the build, in the voice of the leaders'
     lines, for him to change after. */
  const cap1 = x => x.charAt(0).toUpperCase() + x.slice(1);
  function overLine(a) {
    const n = a.tasks.filter(x => x.merged).length;
    if (a.stopped) return n ? 'Stopped: ' + countWord(n) + ' merged' + (a.pushed ? ' and pushed.' : ', on this PC for you to push.') : 'Stopped, with nothing merged.';
    return n ? 'Done: ' + countWord(n) + ' merged' + (a.pushed ? ' and pushed' : '') + '.' + (Date.now() - a.end < 5 * 60e3 ? ' Party\u2019s on!' : '') : 'Done, with nothing merged.';
  }
  const sortedInto = (n, first) => (n === 1 ? 'Claude put these in one group: ' : 'Claude sorted these into ' + countWord(n) + ' groups. We start with ') + first + '.';
  function lineOf(r, p, v) {
    if (!r) {
      const said = lockLine(p, lockOf(p));
      if (said) return said;
      if (greyed(p)) return 'We can\u2019t attack from here yet.';
      const n = st.picked.size, open = p.todos.filter(t => isOpenTask(t)).length;
      if (n) return cap1(countWord(n)) + ' picked. Press Attack and we go.';
      const gs = planGroups(p, isOpenTask), first = gs.find(g => g.todos.some(t => !isBuilt(p, t.id)));
      if (first) return sortedInto(gs.length, first.name);
      return open ? 'Pick what we take on. ' + cap1(countWord(open)) + (open === 1 ? ' task is' : ' tasks are') + ' open here.' : 'Nothing open here to take on.';
    }
    const { a } = r, all = inIt(a), merged = all.filter(x => x.merged).length, left = all.length - merged;
    if (v && v.state === 'stopping' && !waitsOf(r, v).length) return 'Stopping. ' + (merged ? 'What\u2019s merged stays on this PC.' : 'Every branch stays.');
    const title = key => { const x = a.tasks.find(y => y.key === key); return x ? lineTitle(x.title) : 'a task'; };
    const waits = waitsOf(r, v), qs = waits.reduce((n, o) => n + (o.s.questions || 0), 0);
    if (waits.length > 1) return 'We need you on ' + countWord(waits.length) + ' tasks' + (qs ? ', ' + plural(qs, 'question', 'questions') + ' in all.' : '.');
    if (waits.length) return waits[0].title ? 'We need you: ' + lineTitle(waits[0].title) + ' ' + waits[0].s.say : v && v.state === 'stopping' ? 'We need you before we can stop.' : 'Every task is in, and we need you before the push.';
    if (v && v.state === 'finishing' && finishState(v).tone !== 'out') return 'Every task is in. Claude runs the full tests, then pushes.';
    const out = v && [...v.tasks, v.merge || {}, v.finish || {}].filter(x => x.state === 'stopped' && x.back > Date.now()).sort((x, y) => y.back - x.back)[0];
    if (out) return 'We\u2019re out of usage' + (v.resumes ? '. Everyone carries on ' + backAt(out.back) + '.' : ' until ' + backAt(out.back).replace(/^at /, '') + '.');
    const togo = left ? countWord(left) + ' to go' : 'none to go';
    const mg = v && v.tasks.find(t => t.state === 'merging');
    if (mg) return 'Merging ' + title(mg.key) + ' now. ' + (merged ? cap1(countWord(merged)) + ' merged, ' + togo + '.' : 'The first to go in.');
    if (!merged) return cap1(countWord(left)) + ' at work. The first to finish goes in first.';
    const next = v && v.line && v.line[0];
    return cap1(countWord(merged)) + ' merged, ' + togo + '.' + (next ? ' Next in line: ' + title(next) + '.' : '');
  }
  function thoughtOf(p, thread = '') {                           // the newest thought among the threads at work on the building, or one thread's own
    if (typeof ClaudeWork === 'undefined') return '';
    let best = null;
    for (const x of ClaudeWork.sessionsOf(p)) if (x.state === 'working' && x.thought && (!thread || (x.thread || (T3.sessionThread(p, x) || {}).id) === thread) && (!best || (x.thoughtAt || x.at) > (best.thoughtAt || best.at))) best = x;
    return best ? best.thought : '';
  }
  /* Each part's line is typed out when it changes; one read already stays whole as you go from tile to tile. */
  let typer = null, saying = '';
  const said = new Map();
  function sayLine(part, line, who) {
    if (!$('#atkLeadLine')) return;
    if (!typer) typer = News.typer('#atkLeadLine', '#atkLeadFace');
    const id = part + ':' + line;
    if (id !== saying && said.get(part) === line) return;
    saying = id; said.set(part, line);
    typer.speak('atk:' + id, who);
  }
  function hushLine() { if (typer) typer.hush(); saying = ''; }
  function leadBox(r, p, v, over = null) {
    if (!p || typeof News === 'undefined') return null;
    const sp = News.speakerOf(p), l = sp.l || WORKER, line = over ? overLine(over) : lineOf(r, p, v), lock = r || over ? null : lockOf(p);
    const ask = asks(r, v) || !!(lock && lock.asks), thought = r ? thoughtOf(p) : lock && lock.thread && !lock.asks ? thoughtOf(p, lock.thread) : '';
    const el = h('section', { class: 'atk-lead' + (lock ? ' beside' : ''), 'aria-label': sp.name + (sp.role ? ', ' + sp.role : '') },
      h('span', { class: 'atk-lead-face', id: 'atkLeadFace' }, Leaders.face(l, 64),
        ask ? h('span', { class: 'atk-lead-alert', title: lock ? 'Claude asks you something' : 'The attack waits on you', 'aria-label': lock ? 'Claude asks you something' : 'The attack waits on you' }, '!') : null),
      h('div', { class: 'atk-lead-body' },
        h('p', { class: 'atk-lead-who' }, h('b', { dir: 'auto' }, sp.name), sp.role ? h('span', { class: 'atk-lead-role', dir: 'auto' }, sp.role) : null),
        h('p', { class: 'atk-lead-line', id: 'atkLeadLine', dir: 'auto' }, line),
        thought ? h('p', { class: 'news-thought atk-lead-thought', dir: 'auto', title: 'Claude thinks: ' + thought }, h('span', null, thought)) : null));
    el.style.setProperty('--ld', sp.color);
    const part = cur + ':' + p.id;
    queueMicrotask(() => sayLine(part, line, sp.k));
    return el;
  }
  /* the leader's small figure paces on the rows' top line, and stops to wave when a task merges (L3, pace): its spot, for Walkers */
  function pacing() {
    const r = here(), rows = r && shown() ? $('.atk-rows', view()) : null;
    if (!rows) return null;
    const sp = News.speakerOf(r.p);
    return { key: (sp.l || WORKER).id, host: rows.parentElement, rows, color: sp.color };
  }
  /* the attack's crew on the map (D1, D2): at work while it runs, home in a loop for 15 seconds after it ends */
  function crewMood(p) {
    if (runningOn(p)) return 'work';
    let end = 0;
    for (const a of recordsOf(p)) if (a.end > end) end = a.end;
    return end && Date.now() - end < 15000 ? 'done' : null;
  }

  /* ---------- what can be attacked ---------- */
  /* Why nothing can be attacked now, or '': the sends go through the Claude folder, and the watcher runs the attack. */
  function blocked() {
    if (T3.why()) return T3.why();
    const w = T3.watched();
    if (!w) return 'The T3 watcher is not running, so the city cannot run an attack. The T3 setup starts it, in Settings, Links';
    if (!w.running) return 'T3 is closed: open it, then attack';
    if (!T3.attacking()) return 'The T3 watcher on this PC is from before attacks: run the T3 setup again, in Settings, Links';
    return '';
  }
  /* Why one building cannot be attacked, or '' (A1: a folder with no git cannot be; his note: "I'd rather have one logic
     for all attacks"). The watcher checks its folder, which the panel asks it to. */
  const CHECKING = 'Checking its folder';
  const pathKey = f => String(f || '').replace(/\//g, '\\').replace(/\\+$/, '').toLowerCase();
  function whyNot(p) {
    const f = OpenInClaude.folderFor(p);
    if (!f) return 'It has no folder link: T3 needs one';
    const at = live().find(r => r.p.id !== p.id && pathKey(r.a.folder) === pathKey(f));     // two buildings on one folder count as one: both would merge into it (1.0.25)
    if (at) return 'The attack on ' + at.p.name + ' works in its folder';
    const s = T3.folderState(f);
    if (!s) return T3.watched() ? CHECKING : '';
    return s.ok ? '' : String(s.why || 'Its folder cannot be attacked').replace(/\.$/, '');
  }
  const greyed = p => { const w = whyNot(p); return !!w && w !== CHECKING; };
  const errand = t => t.shift === 'errand';                // an errand is away from the screen (Attack System, Round 1)
  const pickable = t => isOpenTask(t) && !errand(t);
  function askChecks() {
    const list = [...new Set(DB.projects.map(p => OpenInClaude.folderFor(p)).filter(Boolean))].slice(0, 40), left = lefts();
    if (list.length || left.length) T3.checkFolders(list, left);
  }
  /* A folder as its link is called, then its path (his note: "folders should show what they are called in links, +
     the path"): the link's label, else the name read from its address, as the link itself shows. */
  const baseOf = f => String(f).split('\\').filter(Boolean).pop() || String(f);
  function folderName(p, f) {
    for (const l of (p && p.links) || []) {
      let w = winPathOf(l.url);
      if (!w) continue;
      if (w.length > 3) w = w.replace(/\\+$/, '');
      if (w === f) return String(l.label || '').trim() || suggestLabel(l.url) || baseOf(f);
    }
    return baseOf(f);
  }
  const folderEl = (p, f) => h('span', { class: 'atk-folder' }, h('span', { class: 'atk-folder-name', dir: 'auto' }, folderName(p, f)), h('span', { class: 'atk-path', dir: 'ltr' }, f));

  /* ---------- what goes together, and what each task runs on (1.0.23, his task "Analyze an attack's tasks before it
     starts, and suggest what goes together"; Better Attack System, Brainstorm 1 and Round 1) ----------
     It is about what the tasks are (his words: "it is not about there will be a clash on one file or not, it is about
     understanding the nature of tasks ... building the game before a multiplayer engine that the game will need").
     Claude reads them in a T3 thread of its own, in the building's folder, on the building's agent, and sends the groups
     through the inbox (attack-groups). They stay on the building (p.attackPlan, readAttackPlan in 20-model.js) and change
     nothing else in the project. */
  const READ_MIN = 2;                                      // what there is to compare
  const planOf = p => (p && p.attackPlan) || {};
  const tuning = () => { const w = T3.watched(); return !!(w && w.tuning); };
  function setPlan(p, edit) {
    const x = JSON.parse(JSON.stringify(planOf(p)));
    edit(x);
    const next = readAttackPlan({ attackPlan: x }).attackPlan;
    if (next) p.attackPlan = next; else delete p.attackPlan;
    changed(p, { touch: false });                              // a pick is not work: Updated and urgency stay
  }
  /* Built since the groups came: ticked off, gone, or merged by an attack and not ticked yet. */
  const isBuilt = (p, id) => { const t = p.todos.find(x => x.id === id); return !t || t.done || recordsOf(p).some(a => a.tasks.some(x => x.id === id && x.merged > (planOf(p).at || 0))); };
  /* The groups as they show: those with a task that fits still in them, each with its number in the order to build. */
  function planGroups(p, fits) {
    return (planOf(p).groups || []).map((g, i) => ({ n: i + 1, name: g.name, test: g.test || '', todos: g.tasks.map(x => p.todos.find(t => t.id === x.id)).filter(t => t && fits(t)) })).filter(g => g.todos.length);
  }
  /* What a task waits for: the tasks in a group before it that are not built yet, and why. */
  function waitsFor(p, id) {
    for (const g of planOf(p).groups || []) for (const x of g.tasks) if (x.id === id) {
      const left = (x.after || []).filter(k => !isBuilt(p, k)).map(k => p.todos.find(t => t.id === k));
      return left.length ? { left, why: x.why || '' } : null;
    }
    return null;
  }
  /* What an attack runs besides its tasks, each on a model of its own: its merges, and its reviews (1.0.24). at: where the
     plan keeps it. */
  const PARTS = {
    merge: { at: 'merge', as: 'As the tasks', tip: 'The merges run on the attack\u2019s agent', runs: 'The merges run as the tasks do. ' },
    review: { at: 'reviewer', as: 'As the tasks', tip: 'The reviews run on the attack\u2019s agent', runs: 'The reviews run as the tasks do. ' },
  };
  /* The model and effort picked for a task, for the merges or the reviews: by you, or by the analysis. A model T3 no longer
     lists is the newest of its kind, as a building's own is. */
  function ownAgent(p, key) {
    const x = PARTS[key] ? planOf(p)[PARTS[key].at] : (planOf(p).agents || {})[key], a = x ? T3.resolve(x.model) : null;
    if (!a || !a.provider) return null;
    return { a, effort: T3.effortsOf(a).find(e => e.id === x.effort) || T3.effortOf(p, a), code: !!x.ultracode && T3.offersCode(a), own: !!x.own };
  }
  const agentDoc = o => (o ? { provider: o.a.provider, model: o.a.model, ...(o.effort ? { effort: o.effort.id } : {}), ...(o.code ? { ultracode: true } : {}) } : {});
  const nameOn = (short, effort, code) => short + (effort ? ', ' + effort : '') + (code ? ', Ultracode' : '');
  /* Ultracode in an attack is picked by hand, on a task, the merges or the reviews (A2c), for this attack alone: once T3
     has it, it is off again (A2b). */
  const codeGate = () => { const w = T3.watched(); return w && !w.ultracode ? 'Run the T3 setup again first, in Settings, Links' : ''; };
  function codeRow(a, on, set) {
    if (!a || !a.provider) return { off: 'Pick a model first' };
    if (!T3.offersCode(a)) return null;
    return codeGate() && !on ? { off: codeGate() } : { on, set };
  }
  function dropCode(p, ids) {
    const plan = planOf(p), has = x => !!(x && x.ultracode);
    if (!(has(plan.merge) || has(plan.reviewer) || ids.some(id => has((plan.agents || {})[id])))) return;
    setPlan(p, x => { for (const o of [x.merge, x.reviewer, ...ids.map(id => (x.agents || {})[id])]) if (o) delete o.ultracode; });
  }
  /* What a row says it runs on, before the attack: the model of its own, else the one its conversation has, else the
     attack's. adding: the running attack's own. */
  function runsAs(p, key, t, adding) {
    const own = ownAgent(p, key);
    if (own) return { label: nameOn(own.a.short, own.effort && own.effort.label, own.code), own: true, model: own.a.id, effort: own.effort ? own.effort.id : '', title: (own.own ? 'You picked it. ' : 'Claude\u2019s analysis picked it. ') + 'Click to change it' };
    const th = t ? goesOnIn(p, t) : null;
    if (th) {
      const w = T3.watchedThread(th.id), m = (w && T3.agentFor(w.model)) || (th.agent && th.agent !== 'default' ? th.agent : '');
      return { label: m ? nameOn(m, th.effort ? T3.effortName(th.effort) : '', th.ultracode) : 'Its own model', title: 'Its conversation goes on with the model it has. Click to pick another: it keeps all it knows' };
    }
    const v = adding ? viewOf(here().a) : null, on = (v && v.on) || {}, b = T3.agentOf(p), f = OpenInClaude.folderFor(p), d = T3.defaultFor(f);
    const label = v ? (on.model ? nameOn(T3.agentFor(on.model), T3.effortName(on.effort), on.ultracode) : 'T3\u2019s default') : b.provider ? nameOn(b.short, (T3.effortOf(p) || {}).label)
      : d ? nameOn(T3.agentFor(d.model), T3.effortName(d.effort)) : 'T3\u2019s default';
    return { label, title: (PARTS[key] ? PARTS[key].runs : 'It runs as the whole attack does. ') + 'Click to pick a model of its own' };
  }
  function agentChip(key, r, name) {
    const on = st.agent === key;
    return h('button', { class: 'atk-agent' + (r.own ? ' own' : '') + (on ? ' open' : ''), type: 'button', 'aria-expanded': String(on), 'data-key': 'ag-' + key, title: r.title, 'aria-label': 'The model of ' + name + ': ' + r.label,
      onclick: () => { st.agent = on ? '' : key; draw(); if (!on) focusIn('.atk-agents .oc-folder-opt.on') || focusIn('.atk-agents .oc-folder-opt'); } },
      h('span', { dir: 'auto' }, r.label), h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(on ? 'caretD' : 'caretR', 8) }));
  }
  const closeAgent = key => { st.agent = ''; draw(); focusIn('[data-key="ag-' + CSS.escape(key) + '"]'); };
  /* The list under its row: the models, then the efforts, as Open in Claude's. A model picked leaves it open for its effort;
     Esc closes it before the panel. */
  function agentList(key, cols) {
    const box = h('div', { class: 'atk-agents', onkeydown: e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); closeAgent(key); } } }, T3.agentCols({ keys: 'al-', ...cols }));
    arrowKeys(box, '.oc-folder-opt');                          // the lists move with the arrows, as Open in Claude's do
    return box;
  }
  function pickList(p, key, t) {
    const own = ownAgent(p, key), rows = T3.AGENTS.filter(a => a.provider), th = t ? goesOnIn(p, t) : null;
    const none = PARTS[key] ? { id: '', label: PARTS[key].as, title: PARTS[key].tip } : th ? { id: '', label: 'As it is', title: 'Its conversation keeps the model it has' } : { id: '', label: 'As the attack', title: 'It runs on the attack\u2019s agent' };
    const put = x => setPlan(p, plan => { if (PARTS[key]) { if (x) plan[PARTS[key].at] = x; else delete plan[PARTS[key].at]; } else { plan.agents = plan.agents || {}; if (x) plan.agents[key] = x; else delete plan.agents[key]; } });
    const code = own && own.code ? { ultracode: true } : {};
    return agentList(key, { rows: [none, ...rows.map(a => ({ id: a.id, label: a.label, title: a.hint }))], on: own ? own.a.id : '', efforts: T3.effortsOf(own ? own.a : null), effort: own && own.effort ? own.effort.id : '',
      off: own ? null : { head: 'Effort', why: 'Pick a model first' },
      code: codeRow(own && own.a, !!(own && own.code), v => { put({ model: own.a.id, effort: own.effort ? own.effort.id : '', own: true, ...(v ? { ultracode: true } : {}) }); draw(); focusIn('.atk-agents [data-ultra]'); }),
      onModel: id => { put(id ? { model: id, effort: own && own.effort ? own.effort.id : (T3.effortOf(p, T3.resolve(id)) || {}).id, own: true, ...code } : null); if (id) draw(); else closeAgent(key); },
      onEffort: id => { put({ model: own.a.id, effort: id, own: true, ...code }); closeAgent(key); } });
  }

  /* A row of the running attack, or its merges: what it runs on, changed there (F1: "The model on the row works for every
     task. The conversation goes on with all it knows, on the model you pick"). The watcher does it in T3. */
  function runningOnModel(key, z) {
    const s = tuned.get(inOne(cur, key)), w = z && z.thread ? T3.watchedThread(z.thread) : null;
    if (s && Date.now() - s.at < MOVE_MS) return { model: s.model, effort: s.effort, ultracode: s.ultracode };
    if (z && z.on && z.on.model) return { model: z.on.model, effort: z.on.effort || '', ultracode: !!z.on.ultracode };
    return { model: (w && w.model) || '', effort: '', ultracode: false };
  }
  function runChip(key, z, name) {
    const on = runningOnModel(key, z);
    return agentChip('run:' + key, { label: on.model ? nameOn(T3.agentFor(on.model), T3.effortName(on.effort), on.ultracode) : 'T3\u2019s default', title: 'What it runs on. Click to change it: its conversation goes on with it from its next turn' }, name);
  }
  function runList(p, r, key, z, name) {
    const id = 'run:' + key;
    if (st.agent !== id) return null;
    const on = runningOnModel(key, z), a = on.model ? T3.resolve(on.model) : null, cur = a && a.provider ? a : null;
    const send = async (m, e, done, code = on.ultracode && T3.offersCode(m)) => {
      if (!await T3.tune(r.a.id, { do: 'agent', key, provider: m.provider, model: m.model, ...(e ? { effort: e } : {}), ...(code ? { ultracode: true } : {}) })) return;
      tuned.set(inOne(r.a.id, key), { model: m.model, effort: e || '', ultracode: !!code, at: Date.now(), name });
      if (done) closeAgent(id); else draw();
    };
    const list = T3.effortsOf(cur), fit = m => { const es = T3.effortsOf(m); return (es.find(e => e.id === on.effort) || es.find(e => e.id === (T3.effortOf(p, m) || {}).id) || es[0] || {}).id || ''; };
    return agentList(id, { rows: T3.AGENTS.filter(x => x.provider).map(x => ({ id: x.id, label: x.label, title: x.hint })), on: cur ? cur.id : '', efforts: list, effort: on.effort,
      off: cur ? null : { head: 'Effort', why: 'Pick a model first' }, code: codeRow(cur, !!on.ultracode, v => send(cur, on.effort, false, v)), onModel: x => { const m = T3.resolve(x); send(m, fit(m), false); }, onEffort: e => send(cur, e, true) });
  }
  /* The watcher's word on a model asked for: on it now, or why T3 would not, said once. */
  function saidModels(r, v) {
    for (const [k, s] of [...tuned]) {
      if (!k.startsWith(inOne(r.a.id, ''))) continue;
      const key = k.slice(r.a.id.length + 1), z = key === 'merge' ? v.merge : key === 'review' ? { on: v.reviewer } : v.tasks.find(t => t.key === key);
      if (!z) continue;
      if (z.agentWhy && z.agentAt >= s.at - 1000) { tuned.delete(k); toast(cap1(s.name) + ' keeps the model it has. ' + z.agentWhy, 'error'); }
      else if (z.on && z.on.model === s.model && (z.on.effort || '') === s.effort && !!z.on.ultracode === !!s.ultracode) tuned.delete(k);
    }
  }

  /* Analyze: the picked tasks, or with none picked every task the building has open ("as much as it takes, but of course
     when I pick fewer tasks, I can analyze less"). */
  function toRead(p) { const can = p.todos.filter(pickable), picked = can.filter(t => st.picked.has(t.id)); return picked.length ? picked : can; }
  function whyNotRead(p) {
    if (blocked()) return blocked();
    if (!OpenInClaude.folderFor(p)) return 'It has no folder link: T3 needs one';
    if (lockOf(p) || (planOf(p).asked && reading(p).busy)) return 'Claude is reading its tasks already';
    return toRead(p).length < READ_MIN ? 'It takes two tasks or more to say what goes together' : '';
  }
  /* Where the analysis stands: at it, asking you something, or its turn over with no groups sent. They can come a moment
     behind the end of its turn, so that is said once it has lasted, or at once when it ended a while ago. away: the
     watcher says nothing now. */
  const AT_IT = ['preparing', 'queued', 'starting', 'running'], LATE_MS = 6000;
  const endSeen = new Map(), workSeen = new Map();         // a reading's thread -> when the city first saw its turn over, and last saw it at work
  function reading(p) {
    const q = planOf(p).asked, w = q ? T3.watchedThread(q.thread) : null, now = Date.now();
    if (!q) return { busy: false };
    if (w && (w.status === 'waiting' || AT_IT.includes(w.status))) { endSeen.delete(q.thread); workSeen.set(q.thread, now); return { busy: true, asks: w.status === 'waiting' }; }
    if (!w && now - q.at < 90e3) return { busy: true };
    if (!w) return T3.watched() ? { busy: false, over: true } : { busy: true, away: true };
    if (!endSeen.has(q.thread)) { endSeen.set(q.thread, now); setTimeout(refresh, LATE_MS + 50); }
    return now - endSeen.get(q.thread) < LATE_MS && now - (w.updated || 0) < 60e3 ? { busy: true } : { busy: false, over: true };
  }
  function analyze() {
    const p = getProject(st.pid);
    if (!p || whyNotRead(p)) return;
    const list = toRead(p);
    ticks.set(p.id, [...st.picked]); switched = Date.now(); st.agent = '';
    sendRead({ project: p, folder: OpenInClaude.folderFor(p), text: analysisText(p, list), title: 'Attack analysis: ' + p.name, kind: 'analysis', tasks: list.map(t => t.id) });
  }
  /* The analysis goes to T3, its building locked from here: pressed, or sent again once T3 is open (Send it, on one held
     while it was closed). */
  function sendRead(args) {
    const pid = args.project.id, ids = args.tasks || [], s = { at: Date.now(), ids };
    if (lockOf(args.project)) return Promise.resolve(false);
    sending.set(pid, s); after.delete(pid);
    if (inView(pid)) { Analyzing.begin(); draw(); } else refresh();
    /* T3 did not take it, which its toast says: the list is back. False when you cancelled it meanwhile: nothing to say. */
    const lost = () => {
      if (s.off) return false;
      if (sending.get(pid) === s) { if (inView(pid)) Analyzing.over('lift'); sending.delete(pid); refresh(); }
      return true;
    };
    return T3.send({ ...args, failed: lost, onThread: x => {
      const p = getProject(pid);
      if (sending.get(pid) === s) sending.delete(pid);
      if (!p) return;
      if (s.off) { stopRead(p, x.thread, 60e3); return; }    // cancelled before T3 had it: it stops as it starts, its first word a moment from now
      setPlan(p, plan => { plan.asked = { at: Date.now(), began: s.at, n: ids.length, tasks: ids, ...x }; delete plan.off; });
      refresh();
    } }).then(sent => { if (!sent) lost(); return sent; });
  }

  /* ---------- locked while Claude reads (his task "Analyze Lock state while analysing": "I need to lock the panel when
     analyzing ... you cannot do anything, but you can cancel the analysis and the T3 thread will stop and settle if you
     do"; Analyze Lock, Round 1) ----------
     From the press on Analyze until the groups are in, and only the building Claude reads (A2: "Only the building it
     reads"): its tasks are the case board, Analyze at the foot is Cancel, and nothing else there can be pressed. Other
     attacks and buildings stay open, and what was ticked is there on coming back. */
  const sending = new Map();                               // building id -> { at, ids }: Analyze pressed, until T3 has its conversation
  const ticks = new Map();                                 // building id -> what was picked as it was pressed
  const after = new Map();                                 // building id -> { text, picks, until }: what its leader says once it is over
  const cut = new Map();                                   // the thread of a reading you cancelled -> when: the work it was at is told nowhere
  const SAID_MS = 9000, AWAY_MS = 15 * 60e3, TWICE_MS = 600;
  let switched = 0;                                        // when Analyze last became Cancel or was itself again
  let showed = '';                                         // the building the panel last showed locked
  const twice = () => Date.now() - switched < TWICE_MS;    // a double click does not cancel what it just started
  const inView = pid => shown() && cur === 'new' && st.pid === pid;
  function lockOf(p) {
    if (!p) return null;
    const s = sending.get(p.id), q = planOf(p).asked;
    if (s) return { at: s.at, ids: s.ids, n: s.ids.length, asks: false };
    const r = q ? reading(p) : null;
    if (!r || !r.busy || (r.away && Date.now() - (workSeen.get(q.thread) || 0) > AWAY_MS)) return null;
    const ids = q.tasks || p.todos.filter(pickable).map(t => t.id);
    return { at: q.began || q.at, ids, n: q.n || ids.length, thread: q.thread, env: q.env, asks: !!r.asks };
  }
  /* What its leader says while it is locked, and for a while after, until you pick something (M1, row 7). */
  function lockLine(p, lock) {
    if (lock) return lock.asks ? 'Claude has a question for us before it can sort these.' : Date.now() - lock.at > 60e3 ? 'Still reading. Good things take a minute.'
      : 'Hands off, everyone. Claude is reading ' + (lock.n === 2 ? 'both.' : 'all ' + countWord(lock.n) + '.');
    const a = after.get(p.id);
    if (a && a.until > Date.now() && a.picks === st.picked.size) return a.text;
    after.delete(p.id);
    return '';
  }
  function sayAfter(p, text) { if (st.pid !== p.id) return; after.set(p.id, { text, picks: st.picked.size, until: Date.now() + SAID_MS }); setTimeout(refresh, SAID_MS + 50); }
  /* Cancel: Claude stops, its conversation settles, and the list is back with its ticks. */
  function cancelRead(p) {
    const lock = lockOf(p), s = sending.get(p.id);
    if (!lock) return;
    sayAfter(p, 'Stopped, and its conversation is settled. Everything is as you left it.');
    Analyzing.over('lift');
    showed = ''; switched = Date.now();
    if (s) { s.off = true; sending.delete(p.id); } else stopRead(p, lock.thread);
    draw(true);                                                  // passive: what it ends with may be playing already
  }
  /* Whatever it was at: groups it had sent already are not taken (off), and its turn's end is not told. */
  function stopRead(p, thread, soon = 0) {
    cut.set(thread, Date.now() + soon);
    setPlan(p, x => { delete x.asked; x.off = thread; });
    T3.stopThread(thread, 'the analysis of ' + p.name);
    if (typeof ClaudeWork !== 'undefined') ClaudeWork.replace();
  }
  const wasCut = s => !!s.thread && (s.since || s.at) <= (cut.get(s.thread) || 0);
  /* The panel is drawn, locked or not: one it showed locked, whose turn ended with no groups, stopped by itself. */
  function lockSeen(p, lock) {
    if (p && showed === p.id && !lock && planOf(p).asked && reading(p).over) { sayAfter(p, 'Claude stopped without an answer. Nothing here changed.'); Analyzing.over('lift'); }
    if (p && !lock && ticks.has(p.id)) ticks.delete(p.id);
    showed = lock ? p.id : '';
  }
  /* The heading while it is locked: what Claude is at, for how long, and its conversation, one clear way to answer while
     it asks (M1, rows 1 and 4). */
  function clockOf(at) {
    const n = Math.max(0, Math.floor((Date.now() - at) / 1000)), two = x => String(x).padStart(2, '0');
    return (n >= 3600 ? Math.floor(n / 3600) + ':' + two(Math.floor(n / 60) % 60) : Math.floor(n / 60)) + ':' + two(n % 60);
  }
  let clockT = 0;
  function lockedCol(p, lock) {
    const time = h('span', { class: 'atk-lock-time', 'aria-hidden': 'true' }, clockOf(lock.at));
    clearInterval(clockT); clockT = setInterval(() => { if (time.isConnected) time.textContent = clockOf(lock.at); else clearInterval(clockT); }, 1000);
    return h('div', { class: 'atk-col atk-tasks' }, h('div', { class: 'atk-h-row' }, h('h3', { class: 'atk-h' }, 'Tasks', h('span', { class: 'atk-h-of', dir: 'auto' }, p.name)),
      h('span', { class: 'atk-lock' + (lock.asks ? ' asks' : '') }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 14) }),
        h('span', { role: 'status' }, lock.asks ? 'Claude asks you something' : 'Claude is reading ' + plural(lock.n, 'task', 'tasks')), time,
        lock.asks ? h('button', { class: 'btn btn-small atk-answer', type: 'button', 'data-key': 'answer', title: 'Opens its conversation in T3', onclick: () => T3.follow(T3.threadHref(lock.env, lock.thread)) }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('t3', 13) }), 'Answer in T3')
          : openIn(lock.env, lock.thread))),
      Analyzing.board(p.id + ':' + lock.at));
  }
  /* Who watches, on the foot's top line, for Walkers: the leader's small figure, and the longer it takes, the more come by
     (M1, row 5). It waves as the groups come. */
  function company() {
    const p = shown() && cur === 'new' ? getProject(st.pid) : null, lock = lockOf(p), foot = p && (lock || Analyzing.busy()) ? $('.atk-foot', view()) : null, side = foot && $('.atk-buildings', view());
    if (!foot || !side) return null;
    return { key: p.id, foot, side: side.getBoundingClientRect().right - foot.getBoundingClientRect().left, color: News.speakerOf(p).color, at: lock ? lock.at : 0, secs: lock ? (Date.now() - lock.at) / 1000 : 0 };
  }
  /* The least Claude may pick for a task or the merges when it analyzes (his task "minimum allowed model.": "I don't want
     to allow low in general"; Minimum Allowed Model, Round 1): the lightest model and the lowest effort, beside Analyze, one
     for the whole city (A2), at Medium with every model allowed until he changes it (A1). Only for Claude: "the minimum is
     only for Claude when analyzing, I can pick whatever I want". */
  const models = () => T3.AGENTS.filter(a => a.provider);
  function least() {
    const x = DB.city.analyzeMin, all = models(), a = x.model ? T3.resolve(x.model) : null;
    return { a: a && a.provider ? a : all[all.length - 1], effort: x.effort };
  }
  const tooLight = a => models().indexOf(a) > models().indexOf(least().a);
  const step = id => T3.EFFORTS.findIndex(e => e.id === id);
  /* the efforts it may use on a model: a model that has none that high is left its highest */
  const effortsFrom = a => { const all = T3.effortsOf(a), ok = all.filter(e => step(e.id) >= step(least().effort)); return ok.length ? ok : all.slice(-1); };
  /* What the analysis picked, raised where it is under the minimum, as an analysis asked for in your own words may be. */
  function atLeast(x) {
    const a = T3.resolve(x.model);
    if (!a.provider) return x;
    const up = tooLight(a), b = up ? least().a : a, ok = effortsFrom(b), e = ok.find(y => y.id === x.effort);
    return e ? { model: up ? b.id : x.model, effort: e.id } : { model: up ? b.id : x.model, ...(ok[0] ? { effort: ok[0].id } : {}) };
  }
  const leastWords = () => nameOn(least().a.short, T3.effortName(least().effort));
  function leastList() {
    const m = least(), put = x => { DB.city.analyzeMin = { ...DB.city.analyzeMin, ...x }; persistSoon(); };
    return agentList('least', { heads: ['Lightest model', 'Lowest effort'], rows: models().map(a => ({ id: a.id, label: a.label, title: 'Claude picks nothing lighter than ' + a.short })), on: m.a.id, efforts: T3.EFFORTS, effort: m.effort,
      onModel: id => { put({ model: id }); draw(); }, onEffort: id => { put({ effort: id }); closeAgent('least'); } });
  }
  /* What Claude is asked: enough by itself for a skill from before this version, whose references/analysis.md says more. */
  function analysisText(p, list) {
    const plan = planOf(p), cap = Math.max(300, Math.floor(90000 / list.length));
    const hand = o => (o && o.own ? o.a.label + (o.effort ? ', ' + o.effort.label : '') + (o.code ? ', Ultracode' : '') + ', picked by hand: leave it out of your answer' : '');
    const L = ['# Attack analysis: ' + p.name, 'Project: ' + p.name, ...(leaderLine(p) ? [leaderLine(p)] : []), '',
      'Read these ' + list.length + ' tasks together, before any of them is built, and say which belong in one attack and which should wait for others. An attack builds several tasks at once, each in its own copy of the folder, so none of them sees what the others build until they are merged. Follow the nullovation-city skill\'s references/analysis.md. Read as much of the project as it takes, change nothing in it, and start none of the tasks.', '',
      'What counts is what the tasks are, not whether two of them change the same file: a task that needs what another one builds waits for it. Put them in groups to build one after another, each group something I can test in one sitting, with at most ' + PICK_MAX + ' tasks. Pick a model and effort for each task by its size, with the strongest for the heavy builds and for the merges.', '',
      '## Models T3 offers, strongest first', ...models().filter(a => !tooLight(a)).map(a => '- ' + a.id + ' (' + a.short + '): ' + effortsFrom(a).map(e => e.id).join(', ')),
      'Pick only from these: the least I allow is ' + leastWords() + '.',
      ...(hand(ownAgent(p, 'merge')) ? ['The merges: ' + hand(ownAgent(p, 'merge')) + '.'] : [])];
    if (plan.groups) L.push('', '## The groups so far', ...plan.groups.map((g, i) => (i + 1) + '. ' + g.name + ': ' + g.tasks.map(x => p.todos.find(t => t.id === x.id)).filter(Boolean).map(t => t.text + (isBuilt(p, t.id) ? ' (built)' : '')).join('; ')));
    L.push('', '## The tasks');
    for (const t of list) {
      const ms = p.milestones.find(m => m.id === t.milestoneId), d = (t.description || '').trim(), own = hand(ownAgent(p, t.id));
      L.push('', '### ' + t.text, ...(ms ? ['Milestone: ' + ms.name] : []), ...(t.round ? ['Its wizard round, ' + t.round.title + ': ' + roundWords(roundState(t)) + (t.round.file ? ', in ' + t.round.file : '')] : []),
        ...(needWords(t) ? [needWords(t)] : []), ...(leftWork(t) ? [leftForClaude(t)] : []), ...(own ? ['Its model: ' + own + '.'] : []),
        d ? (d.length > cap ? d.slice(0, cap) + ' \u2026 (cut short here: the city\'s summary has the whole of it)' : d) : 'No description yet.');
    }
    L.push('', '## When you finish', 'Send Nullovation City an update with the nullovation-city skill, holding one attack-groups change, every title exactly as above:', '',
      '{ "do": "attack-groups", "groups": [ { "name": "<what the group gives, in a few words>", "test": "<what I try once it is built, in one sentence>", "tasks": [ { "task": "<title>", "after": ["<the title of a task in an earlier group it waits for>"], "why": "<why it waits, in a few plain words>", "model": "<an id from the list>", "effort": "<one of its efforts>" } ] } ], "merge": { "model": "<id>", "effort": "<effort>" } }', '',
      'Leave out after and why on a task that waits for nothing. Every task above goes in one group. No other change in the update, and no commit message. Say in your reply, in a few lines, what made you put them this way.');
    return L.join('\n');
  }
  /* The groups Claude sent (the inbox's attack-groups): kept in place of the ones before, their models with them, with what
     they were for Undo. A task it names that is not open here is left out; a model you picked by hand stays yours. Null when
     nothing fits. */
  function takeGroups(p, c, thread = '') {
    if (thread && planOf(p).off === thread) return null;
    const was = p.attackPlan ? JSON.parse(JSON.stringify(p.attackPlan)) : null, find = x => ClaudeInbox.taskNamed(p, x), seen = new Set(), agents = {}, groups = [];
    for (const [id, x] of Object.entries(planOf(p).agents || {})) { const t = p.todos.find(y => y.id === id); if (t && x.own && !t.done) agents[id] = x; }
    const asked = x => (x && typeof x.model === 'string' && x.model ? atLeast({ model: x.model.trim(), effort: x.effort }) : null);
    for (const g of (Array.isArray(c.groups) ? c.groups : []).slice(0, PLAN_GROUPS)) {
      const tasks = [];
      for (const x of g && Array.isArray(g.tasks) ? g.tasks : []) {
        const row = typeof x === 'string' ? { task: x } : x || {}, t = find(row.task);
        if (!t || seen.has(t.id)) continue;
        seen.add(t.id);
        const after = [].concat(row.after || []).map(find).filter(y => y && y !== t).map(y => y.id);
        tasks.push({ id: t.id, ...(after.length ? { after, why: row.why } : {}) });
        if (asked(row) && !(agents[t.id] && agents[t.id].own)) agents[t.id] = asked(row);
      }
      if (tasks.length) groups.push({ name: String(g.name || '').trim() || 'Group ' + (groups.length + 1), test: g.test, tasks });
    }
    if (!groups.length) return null;
    const own = planOf(p).merge, at = Date.now(), lock = lockOf(p);
    after.delete(p.id);                                          // it stopped, its leader said, and here they are
    if (lock) {
      sayAfter(p, sortedInto(groups.length, groups[0].name));
      if (inView(p.id)) { waveAt = performance.now(); Analyzing.over('end', groups.flatMap(g => g.tasks.flatMap(t => (t.after || []).map(id => [t.id, id])))); }
      sending.delete(p.id); showed = '';
    }
    setPlan(p, plan => { Object.assign(plan, { groups, at, agents }); if (!(own && own.own)) plan.merge = asked(c.merge); delete plan.asked; });
    for (const x of [st, ...kept.values()]) if (x.pid === p.id) { x.byMs = false; x.folds.clear(); }
    return { was, at, n: groups.length, tasks: seen.size };
  }
  /* The groups let go of, with what they were, for the toast's Undo and the inbox's: the models picked by hand stay. */
  function dropGroups(p, was = undefined) {
    const had = JSON.parse(JSON.stringify(planOf(p)));
    if (was !== undefined) { if (was) p.attackPlan = was; else delete p.attackPlan; changed(p, { touch: false }); }
    else setPlan(p, x => { delete x.groups; delete x.auto; x.agents = Object.fromEntries(Object.entries(x.agents || {}).filter(([, a]) => a.own)); if (x.merge && !x.merge.own) delete x.merge; });
    refresh();
    return () => { p.attackPlan = had; changed(p, { touch: false }); refresh(); };
  }
  /* The groups that start by themselves after these tasks, with the toggle on: the ones after the last group picked from,
     as far as nothing in them waits for a task that is neither built nor on its way. */
  function following(p, tasks) {
    const plan = planOf(p), ids = new Set(tasks.map(t => t.id)), will = new Set(ids), out = [];
    if (!plan.auto || !plan.groups || !tuning()) return out;
    const last = plan.groups.reduce((n, g, i) => (g.tasks.some(x => ids.has(x.id)) ? i : n), -1);
    if (last < 0) return out;
    for (const g of plan.groups.slice(last + 1)) {
      const rows = g.tasks.filter(x => { const t = p.todos.find(y => y.id === x.id); return t && pickable(t) && !ids.has(t.id) && !isBuilt(p, t.id); }).slice(0, PICK_MAX);
      if (rows.some(x => (x.after || []).some(k => !will.has(k) && !isBuilt(p, k)))) break;
      for (const x of rows) will.add(x.id);
      if (rows.length) out.push({ name: g.name, tasks: rows.map(x => p.todos.find(t => t.id === x.id)) });
    }
    return out;
  }

  /* ---------- Extra review (1.0.24, his task "Add Extra review to an attack"; Better Attack System, Brainstorm 1: "it just
     suggests critical tasks, and we fix these, the rest are a report that I can turn into a task. and it arrives once (we
     don't keep looping) also, this will be called []Extra review", and Round 1, D1: "One for the attack") ----------
     The box beside Attack, one for the whole attack, kept on the building as you left it. In a running attack it is that
     attack's, for the tasks not reviewed yet; one whose review stopped goes on without it once it is off. */
  const boxAt = new Map();                                   // attack id -> when its box was last changed: the watcher's word waits for it
  const reviewing = () => { const w = T3.watched(); return !!(w && w.reviewing); };
  const BOX_TIP = 'As each task is done, a second Claude that never saw the work reviews it and tries it out, while the others still build. What is critical is fixed before it merges, the rest comes to you as a report. '
    + 'It uses more of your usage: one more conversation for each task';
  const boxOn = (p, r) => !!(r ? r.a.review : planOf(p).review);
  function reviewBox(p, r) {
    const on = boxOn(p, r), can = reviewing(), v = r ? viewOf(r.a) : null;
    return h('span', { class: 'atk-extra' }, h('label', { title: can ? BOX_TIP : 'Run the T3 setup again first, in Settings, Links' },
      h('input', { id: 'atkReview', type: 'checkbox', class: 'cb', checked: on, disabled: !can && !on, onchange: async e => {
        const now = e.target.checked;
        if (!r) setPlan(p, x => { if (now) x.review = true; else delete x.review; });
        else if (await T3.tune(r.a.id, { do: 'review', on: now })) { boxAt.set(r.a.id, Date.now()); if (now) r.a.review = true; else delete r.a.review; changed(p, { touch: false }); }
        draw();
      } }), h('span', null, 'Extra review')),
      !on || !can ? null : r ? (v ? runChip('review', { on: v.reviewer }, 'the reviews') : null) : agentChip('review', runsAs(p, 'review', null, false), 'the reviews'));
  }
  const reviewList = (p, r) => (!boxOn(p, r) || !reviewing() ? null : r ? (viewOf(r.a) ? runList(p, r, 'review', { on: viewOf(r.a).reviewer }, 'The next review') : null) : st.agent === 'review' ? pickList(p, 'review', null) : null);

  /* What reviews came to, in a few words: "2 problems fixed and 3 things to look at". */
  const reviewsOf = a => rowsOf(a).filter(x => x.review);
  function reviewWords(rows) {
    const all = k => rows.flatMap(x => x.review[k]), open = rows.filter(x => !x.review.fixedAt).flatMap(x => x.review.critical), done = rows.filter(x => x.review.fixedAt).flatMap(x => x.review.critical);
    const n = done.filter(c => !c.left).length, kept = done.length - n, rest = all('rest').length;
    const bits = [n ? plural(n, 'problem', 'problems') + ' fixed' : '', open.length ? plural(open.length, 'problem', 'problems') + ' to fix' : '', kept ? plural(kept, 'problem', 'problems') + ' left as ' + (kept > 1 ? 'they are' : 'it is') : '',
      rest ? plural(rest, 'thing', 'things') + ' to look at' : ''].filter(Boolean);
    if (!bits.length) return 'nothing to fix';
    return bits.length > 1 ? bits.slice(0, -1).join(', ') + ' and ' + bits[bits.length - 1] : bits[0];
  }
  const readIt = (p, a, key, label = 'Read the review') => h('button', { class: 'btn btn-small btn-quiet atk-read-it', type: 'button', 'data-key': 'rv-' + a.id + '-' + (key || 'all'),
    title: 'What it tried, what it had fixed, and what is left for you, to turn into tasks', onclick: e => { e.stopPropagation(); openReview(p, a, key); } }, label);
  const reviewSaid = rows => h('span', null, iconEl('review', 14), 'Reviewed: ' + reviewWords(rows) + '.');
  /* on the task's own row, from the moment its review is in */
  const reviewLine = (p, a, x) => (x.review ? h('span', { class: 'atk-reviewed' }, reviewSaid([x]), readIt(p, a, x.key)) : null);
  /* and in the task's panel, where you are as you test it: its latest review */
  function reviewOf(p, t) {
    const a = [...recordsOf(p)].reverse().find(y => y.tasks.some(x => x.id === t.id && x.review)), x = a && a.tasks.filter(y => y.id === t.id && y.review).pop();
    return x ? h('p', { class: 'pv-task-reviewed', title: 'By a second Claude, ' + fmtStamp(x.review.at) }, reviewLine(p, a, x)) : null;
  }
  /* The report: one task's, or every task's of an attack. Its picture is read from the Claude folder, so it shows on the PC
     the attack ran on. */
  function openReview(p, a, key = '') {
    const rows = reviewsOf(a).filter(x => !key || x.key === key), urls = [];
    if (!rows.length) return;
    const one = rows.length === 1, body = h('div', { class: 'cr-body rv-body' });
    const paint = () => body.replaceChildren(...rows.map(x => reviewEl(p, a, x, one, () => inPlace(paint, body), urls)));
    paint();
    Panel.open(one ? rows[0].title : 'The attack on ' + p.name + ', reviewed', body, 'cr rv', { above: h('p', { class: 'pv-task-ms' }, iconEl('review', 14), 'Reviewed by a second Claude, ' + fmtStamp(Math.max(...rows.map(x => x.review.at)))),
      onClose: () => {
        for (const u of urls) URL.revokeObjectURL(u);
        setTimeout(() => { if (lostFocus()) focusIn('[data-key="rv-' + CSS.escape(a.id + '-' + (key || 'all')) + '"]'); }, 0);   // the panel was drawn again under it
      } });
  }
  function reviewEl(p, a, x, one, again, urls) {
    const rv = x.review, t = taskOf(p, x), sec = (head, ...kids) => h('section', { class: 'cr-sec' }, h('h3', { class: 'cr-h' }, head), ...kids);
    const fixed = rv.critical.filter(c => !c.left), left = rv.critical.filter(c => c.left), item = (c, more) => h('li', null, h('b', { dir: 'auto' }, c.title), c.why ? h('span', { dir: 'auto' }, c.why) : null, more);
    const open = rv.rest.filter(y => !madeOf(p, y));
    return h('article', { class: 'rv-task', 'data-id': x.key },
      one ? null : h('h3', { class: 'rv-name' }, t ? h('button', { class: 'atk-row-title', type: 'button', dir: 'auto', title: 'Open this task', onclick: () => { Panel.close(); openTask(p, t); } }, x.title) : x.title),
      rv.picture ? pictureEl(a, x, urls) : null,
      rv.tried ? sec('What it tried', h('p', { class: 'cr-text', dir: 'auto' }, rv.tried)) : null,
      fixed.length ? sec(rv.fixedAt ? 'Fixed before the merge' : 'To fix before the merge', h('ul', { class: 'rv-list' }, fixed.map(c => item(c)))) : null,
      left.length ? sec('Left as ' + (left.length > 1 ? 'they are' : 'it is'), h('ul', { class: 'rv-list' }, left.map(c => item(c, h('span', { class: 'rv-left', dir: 'auto' }, 'Claude looked again: ' + c.left))))) : null,
      rv.rest.length ? sec('For you to look at', h('ul', { class: 'rv-list rv-rest' }, rv.rest.map((y, i) => {
        const made = madeOf(p, y);
        return h('li', { 'data-id': x.key + '-' + i }, h('span', { class: 'rv-rest-text' }, h('b', { dir: 'auto' }, y.title), y.text ? h('span', { dir: 'auto' }, y.text) : null),
          made ? h('button', { class: 'btn btn-small btn-quiet rv-made', type: 'button', title: 'Open the task you made of it', onclick: () => { Panel.close(); openTask(p, made); } }, iconEl('tick', 10), made.done ? 'Done' : 'In your tasks')
            : h('button', { class: 'btn btn-small rv-make', type: 'button', 'aria-label': 'Make a task of ' + y.title, onclick: () => makeTasks(p, x, [y], again) }, 'Make it a task'));
      })), open.length > 1 ? h('button', { class: 'btn btn-small btn-quiet rv-all', type: 'button', onclick: () => makeTasks(p, x, open, again) }, 'Make tasks of all ' + countWord(open.length)) : null) : null,
      rv.read.length ? sec('Worth reading yourself', h('ul', { class: 'rv-list' }, rv.read.map(y => h('li', null, placeEl(a, y.place), y.why ? h('span', { dir: 'auto' }, y.why) : null)))) : null,
      !rv.critical.length && !rv.rest.length ? h('p', { class: 'cr-text' }, 'It found nothing to fix.') : null,
      rv.thread && rv.env ? h('p', { class: 'lc-link' }, h('a', { class: 'ld-t3-link', href: '#', title: 'Opens the review\u2019s conversation, in T3', onclick: e => { e.preventDefault(); T3.follow(T3.threadHref(rv.env, rv.thread)); } }, 'Check T3')) : null);
  }
  const madeOf = (p, y) => (y.task && p.todos.find(t => t.id === y.task)) || null;
  function pictureEl(a, x, urls) {
    const box = h('figure', { class: 'rv-pic' }, h('span', { class: 'note' }, 'Getting its picture.'));
    const gone = () => box.replaceChildren(h('span', { class: 'note' }, 'Its picture is on the PC the attack ran on.'));
    ClaudeWork.file('t3/attack-' + a.id + '/review-' + x.key + '.png').then(file => {
      if (!file) return gone();
      const url = URL.createObjectURL(new Blob([file], { type: 'image/png' }));
      urls.push(url);
      box.replaceChildren(h('a', { href: url, target: '_blank', rel: 'noopener', title: 'Open the picture in its full size' }, h('img', { src: url, alt: 'What it built, at work: ' + x.title, onerror: gone })));
    });
    return box;
  }
  /* A place in the code, in the building's folder: a click opens it as a folder link does. Anything that is not a plain path
     in there stays words. */
  function placeEl(a, place) {
    const m = place.match(/^([^:*?"<>|]+?)(?::(\d+(?:-\d+)?))?$/), path = m ? m[1].replace(/\//g, '\\') : '';
    if (!path || !a.folder || /^\\|(^|\\)\.\.(\\|$)/.test(path)) return h('span', { class: 'rv-place', dir: 'ltr' }, place);
    const to = linkTarget({ url: a.folder.replace(/\\+$/, '') + '\\' + path, label: place });
    return h('a', { class: 'rv-place', dir: 'ltr', href: to.href, target: to.blank ? '_blank' : null, rel: 'noopener', title: to.title, onclick: linkClick(to) }, place);
  }
  /* What the review left, as tasks of the building, in the reviewed task's milestone. */
  function makeTasks(p, x, items, again) {
    const was = snapProject(p), from = taskOf(p, x), ms = from && liveMilestones(p).find(m => m.id === from.milestoneId);
    const made = items.map(y => { const t = addTaskLine({ p, msId: ms ? ms.id : defaultMilestone(p), title: y.title, due: '' }); if (y.text) t.description = y.text; y.task = t.id; return t; });
    const redraw = () => { changed(p); if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshRounds(); if (body()) again(); refresh(); };
    const body = () => $('.rv-body');
    redraw();
    toast(made.length > 1 ? plural(made.length, 'task', 'tasks') + ' added to ' + p.name + '.' : 'Task added: ' + made[0].text + '.', '', [
      { label: 'Open', run: () => { if (p.todos.some(t => t.id === made[0].id)) { Panel.close(); openTask(p, p.todos.find(t => t.id === made[0].id)); } } },
      { label: 'Undo', run: () => { restoreProject(p, was); for (const y of items) delete y.task; redraw(); toast('Took back the ' + (made.length > 1 ? plural(made.length, 'task', 'tasks') : 'task') + '.'); } }], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null });
  }

  /* ---------- I read the code first (his task "Attack System for building real apps": "when I am doing a real project,
     I'd like to read the code for the branches I created"; Reading an Attack's Code, Round 1) ----------
     A box beside Extra review, kept on the building as you left it, off until ticked. With it each finished task is merged
     into the building's folder and waits there, not committed (A1: "In the folder, before the commit"): its row says how
     much it changed and has Commit it, with Claude's notes for reading it one press away (C1: its size, a reading order,
     Claude's doubts, how to try it). What you want changed you ask Claude for in the merge conversation (A1a). In a
     running attack the box is that attack's, for the merges still to come. */
  const firstAt = new Map();                                 // attack id -> when its box was last changed: the watcher's word waits for it
  const readsFirst = () => { const w = T3.watched(); return !!(w && w.readFirst); };
  const FIRST_TIP = 'Each finished task is merged into your folder and waits there, not committed, until you have read it and press Commit it. One at a time: the next one waits for it';
  const firstOn = (p, r) => !!(r ? r.a.readFirst : planOf(p).readFirst);
  function readBox(p, r) {
    const on = firstOn(p, r), can = readsFirst();
    return h('span', { class: 'atk-extra' }, h('label', { title: can ? FIRST_TIP : 'Run the T3 setup again first, in Settings, Links' },
      h('input', { id: 'atkFirst', type: 'checkbox', class: 'cb', checked: on, disabled: !can && !on, onchange: async e => {
        const now = e.target.checked;
        if (!r) setPlan(p, x => { if (now) x.readFirst = true; else delete x.readFirst; });
        else if (await T3.tune(r.a.id, { do: 'readFirst', on: now })) { firstAt.set(r.a.id, Date.now()); if (now) r.a.readFirst = true; else delete r.a.readFirst; changed(p, { touch: false }); }
        draw();
      } }), h('span', null, 'I read the code first')));
  }
  /* What waits to be read, as the watcher says it: how much the task changed, and Claude's notes, each a list. */
  function readyOf(m) {
    const rd = (m && m.ready) || {}, z = rd.size || {}, n = k => (typeof z[k] === 'number' && z[k] > 0 ? Math.round(z[k]) : 0), words = k => (Array.isArray(rd[k]) ? rd[k] : []).filter(y => typeof y === 'string' && y);
    return { version: typeof rd.version === 'string' ? rd.version : '', files: n('files'), added: n('added'), removed: n('removed'),
      order: (Array.isArray(rd.order) ? rd.order : []).filter(y => y && typeof y.place === 'string' && y.place), doubts: words('doubts'), tries: words('try') };
  }
  const sizeWords = rd => (rd.files ? plural(rd.files, 'file', 'files') + ' changed, ' + plural(rd.added, 'line', 'lines') + ' added, ' + rd.removed + ' removed' : '');
  const notesKey = (a, x) => 'rf-' + a.id + '-' + x.key;
  const notesBtn = (p, a, x, v) => { const rd = readyOf(v && v.merge); return rd.order.length || rd.doubts.length || rd.tries.length ? h('button', { class: 'btn btn-small btn-quiet atk-read-it', type: 'button', 'data-key': notesKey(a, x),
    title: 'The order to read it in, what Claude is least sure of, and how to try it', onclick: e => { e.stopPropagation(); openNotes(p, a, x, v); } }, 'What to read') : null; };
  function openNotes(p, a, x, v) {
    const m = (v && v.merge) || {}, rd = readyOf(m), sec = (head, ...kids) => h('section', { class: 'cr-sec' }, h('h3', { class: 'cr-h' }, head), ...kids);
    const lines = (list, tag) => h(tag, { class: 'rv-list' + (tag === 'ol' ? ' rf-steps' : '') }, list.map(y => h('li', null, h('span', { dir: 'auto' }, y))));
    const body = h('div', { class: 'cr-body rv-body rf-body' }, h('article', { class: 'rv-task', 'data-id': x.key },
      rd.order.length ? sec('Read it in this order', h('ol', { class: 'rv-list rf-steps' }, rd.order.map(y => h('li', null, placeEl(a, y.place), typeof y.why === 'string' && y.why ? h('span', { dir: 'auto' }, y.why) : null)))) : null,
      rd.doubts.length ? sec('What Claude is least sure of', lines(rd.doubts, 'ul')) : null,
      rd.tries.length ? sec('To try it', lines(rd.tries, 'ol')) : null,
      m.thread && v.env ? h('p', { class: 'lc-link' }, h('a', { class: 'ld-t3-link', href: '#', title: 'Opens the merge conversation, in T3: ask Claude there for what you want changed', onclick: e => { e.preventDefault(); T3.follow(T3.threadHref(v.env, m.thread)); } }, 'Check T3')) : null));
    Panel.open(x.title, body, 'cr rv', { above: h('p', { class: 'pv-task-ms' }, iconEl('book', 14), 'In your folder, not committed' + (rd.version ? ', as ' + rd.version : '') + (sizeWords(rd) ? ': ' + sizeWords(rd) + '.' : '.')),
      onClose: () => setTimeout(() => { if (lostFocus()) focusIn('[data-key="' + CSS.escape(notesKey(a, x)) + '"]'); }, 0) });   // the panel was drawn again under it
  }

  /* ---------- starting it ---------- */
  const keyOf = (t, used) => { let k = (String(t.id).replace(/[^A-Za-z0-9_-]/g, '') || 'task').slice(-40); while (used.has(k)) k = ('x' + k).slice(-40); used.add(k); return k; };
  const slug = s => String(s).toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40).replace(/-+$/, '') || 'task';
  function branchOf(t, key) {
    const d = new Date(), day = d.getFullYear() + String(d.getMonth() + 1).padStart(2, '0') + String(d.getDate()).padStart(2, '0');
    return 'attack/' + day + '-' + slug(t.text) + '-' + (key.toLowerCase().replace(/[^a-z0-9]/g, '').slice(-4) || 'x');
  }
  /* The conversation each task goes on in: its own, or with a branch an attack left, the one whose copy of the folder it
     is (1.0.21). None for a new one of its own: with no conversation that worked on it, and always when another task of
     the attack, or of one running, has the same (his task "Open every attack task in its own conversation": "An attack
     should never send two tasks into the same conversation. If two of them share one, each opens its own."). */
  const leftIn = (t, folder) => (t.left && t.left.folder === folder ? t.left : null);
  function conversations(tasks, folder) {
    const own = t => { const left = leftIn(t, folder), th = left ? T3.threadsOf(t).find(x => x.id === left.thread && !isOrigin(x)) : T3.latest(t); return th && th.env ? th : null; };
    const at = new Map();                                      // thread id -> the ids of the tasks in it
    const put = (id, tid) => { if (id) at.set(id, (at.get(id) || new Set()).add(tid)); };
    for (const t of tasks) put((own(t) || {}).id, t.id);
    for (const r of live()) for (const x of r.a.tasks) {       // as the watcher says, else, just asked, the one the task goes on in
      const v = viewOf(r.a), vt = v && v.tasks.find(y => y.key === x.key), y = taskOf(r.p, x);
      put((vt && vt.thread) || ((y && T3.latest(y)) || {}).id, x.id);
    }
    return t => { const th = own(t); return th && at.get(th.id).size === 1 ? th : null; };
  }
  /* The same for a row before the attack, among the tasks picked. */
  function goesOnIn(p, t) {
    const r = here(), folder = r && r.p === p ? r.a.folder : OpenInClaude.folderFor(p);
    return conversations([t, ...p.todos.filter(x => x !== t && st.picked.has(x.id) && pickable(x))], folder)(t);
  }
  async function go() {
    const p = getProject(st.pid), r = here(), adding = !!r && r.p === p;
    const tasks = p ? p.todos.filter(t => st.picked.has(t.id) && pickable(t)) : [];
    if (!p || !tasks.length || blocked() || (!adding && (oneOnly() || runningOn(p) || whyNot(p)))) return;
    const folder = adding ? r.a.folder : OpenInClaude.folderFor(p), agent = T3.agentOf(p), effort = agent.provider ? T3.effortOf(p) : null;
    const newId = () => 'a' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    const id = adding ? r.a.id : newId();
    /* A task an attack left on a branch goes on from there (1.0.21): in the conversation whose copy of the folder it is,
       on that branch, or with that one gone from the task, in a new one that starts from the branch. */
    const next = adding ? [] : following(p, tasks), talkOf = conversations([...tasks, ...next.flatMap(g => g.tasks)], folder);
    const askFor = (list, used) => list.map(t => {
      const key = keyOf(t, used), think = needsRound(t), left = leftIn(t, folder);
      const th = talkOf(t), on = !!th;
      const fresh = branchOf(t, key) + (left ? '-' + Date.now().toString(36).slice(-4) : '');   // never the branch it starts from; the helper takes it too, should that conversation be gone from T3
      return { t, key, kind: think ? 'think' : 'build', branch: left && on ? left.branch : fresh, fresh, left: left ? left.branch : '', thread: on ? th.id : '', own: ownAgent(p, t.id),
        message: taskForClaude(p, t, Date.now(), { ask: think }) };
    });
    const docOf = x => ({ key: x.key, title: x.t.text, kind: x.kind, branch: x.fresh, ...(x.left ? { left: x.left } : {}), thread: x.thread, ...agentDoc(x.own), message: x.message });
    /* ra: the round already answered as it joins, whose answers go in its copy, so the attack never waits on it */
    const recOf = x => ({ id: x.t.id, key: x.key, title: x.t.text.slice(0, 200), branch: x.branch, ra: x.t.round && roundState(x.t).done ? x.t.round.title.slice(0, 200) : '', ...(needsMock(x.t) ? { mock: true } : {}) });   // mock: asked for one as it joined
    const asked = askFor(tasks, new Set(adding ? r.a.tasks.map(x => x.key) : []));
    /* the groups after it, with the toggle on, go with this click: the watcher starts each once the one before is pushed */
    const then = next.map(g => ({ id: newId(), name: g.name, asked: askFor(g.tasks, new Set()) }));
    const extra = !adding && boxOn(p, null) && reviewing();    // Extra review, for all of it and the groups after it
    const first = !adding && firstOn(p, null) && readsFirst(); // and I read the code first
    const doc = { attack: id, project: p.name, folder, ...(agent.provider ? { provider: agent.provider, model: agent.model, ...(effort ? { effort: effort.id } : {}) } : {}),
      ...(!adding && ownAgent(p, 'merge') ? { merge: agentDoc(ownAgent(p, 'merge')) } : {}),
      ...(!adding && ownAgent(p, 'review') ? { reviewer: agentDoc(ownAgent(p, 'review')) } : {}), ...(extra ? { review: true } : {}), ...(first ? { readFirst: true } : {}), tasks: asked.map(docOf),
      ...(then.length ? { then: then.map(g => ({ attack: g.id, tasks: g.asked.map(docOf) })) } : {}) };
    const rec = adding ? r.a : { id, at: Date.now(), folder, tasks: [], ...(extra ? { review: true } : {}), ...(first ? { readFirst: true } : {}), ...(then.length ? { then: then.map(g => ({ id: g.id, name: g.name.slice(0, 120), tasks: g.asked.map(recOf) })) } : {}) };
    rec.tasks.push(...asked.map(recOf));
    if (!adding) {
      p.attacks = [...recordsOf(p), rec].slice(-ATTACKS_MAX);
      cur = lastAt = id; picking = false; st.folds.clear(); kept.delete('new');      // its own part takes the place of the picking
    }
    changed(p, { touch: false });                              // asking is not work: Updated and urgency stay
    starting.set(id, Date.now());
    st.picked.clear(); st.agent = '';
    paintButton();
    const sent = await T3.attack(doc, a => answered(p.id, id, asked, a, adding, agent, effort));
    if (!sent) { starting.delete(id); undoAsk(p.id, id, asked, adding); }
    else toast((adding ? 'Adding ' + plural(asked.length, 'task', 'tasks') + ' to the attack on ' : 'Starting the attack on ') + p.name
      + (adding ? '.' : ': ' + plural(asked.length, 'task', 'tasks') + ', each in its own copy of the folder.'));
    draw();
  }
  /* the tasks asked come out of the record again; a new attack with none left goes */
  function undoAsk(pid, id, asked, adding) {
    const p = getProject(pid), rec = recordsOf(p).find(a => a.id === id);
    if (!rec) return;
    const keys = new Set(asked.map(x => x.key));
    rec.tasks = rec.tasks.filter(x => !keys.has(x.key));
    if (!adding && !rec.tasks.length) p.attacks = recordsOf(p).filter(a => a !== rec);
    changed(p, { touch: false });
    paintButton();
  }
  /* The helper's answer: each task that started keeps its thread, as a send's does; one that did not comes out of the
     attack, named. With no word at all the watcher may still be running it: it is left to the watcher. */
  function answered(pid, id, asked, a, adding, agent, effort) {
    starting.delete(id);
    const p = getProject(pid);
    if (!p) return;
    if (!a || !a.ok) {
      if (!(a && a.late)) undoAsk(pid, id, asked, adding);
      toast(String((a && a.error) || 'T3 did not start the attack.'), 'error');
      if (shown()) draw();
      return;
    }
    dropCode(p, [...asked.map(x => x.t.id), ...(recordsOf(p).find(y => y.id === id) || { then: [] }).then?.flatMap(g => g.tasks.map(x => x.id)) || []]);
    const failed = [], stays = [];
    for (const x of asked) {
      const got = (a.tasks || []).find(y => y.key === x.key), at = p.attacks && recordsOf(p).find(y => y.id === id), row = at && at.tasks.find(y => y.key === x.key);
      if (got && got.ok && row && typeof got.branch === 'string' && got.branch !== row.branch) { row.branch = got.branch.slice(0, 80); changed(p, { touch: false }); }
      if (got && got.ok && got.thread) {
        const on = x.own || { a: agent, effort };
        T3.keepThread({ pid, tid: x.t.id }, { thread: got.thread, env: a.env }, { agent: on.a.short, effort: on.effort ? on.effort.id : '', ultracode: !!on.code, repick: !!x.own && !got.agentError, kind: x.kind,
          title: (x.kind === 'think' ? 'Think: ' : '') + x.t.text });
        if (got.agentError) stays.push(x.t.text + ' goes on with the model it has. ' + got.agentError);
      } else if (!(got && got.ok)) failed.push({ x, why: (got && got.error) || 'T3 did not start it.' });
    }
    if (failed.length) undoAsk(pid, id, failed.map(f => f.x), true);
    const started = asked.length - failed.length;
    toast((started ? 'Attack on ' + p.name + ': ' + plural(started, 'task', 'tasks') + ' at work in T3.' : '')
      + [...failed.map(f => f.x.t.text + ' did not start: ' + f.why), ...stays].map(x => ' ' + x).join(''), failed.length || stays.length ? 'error' : '', [],
      { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null });
    if (shown()) draw();
  }

  /* ---------- a row's state, in words (the chat, 18 December: every task as a row with what its branch is doing) ---------- */
  /* A thread T3 shows waiting while its turn waits on its own command in the background, such as the tests: at work,
     not waiting on you (his note: "it shows waiting on you while its running test ... I should know that it is running
     tests"). The watcher says so since this version, with what the command is (state background, its why); from a
     watcher before it, a thread waiting with a command of its own pending and no question asked is read the same, as
     T3 reads every watched thread (bgWait, his task "The Yellow T3 when its running test should look like its working
     too"). */
  function ownWait(thread) {
    const w = thread ? T3.watchedThread(thread) : null;
    return !!(w && w.bgWait);
  }
  const ORD = n => n + (n % 100 >= 11 && n % 100 <= 13 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
  const backAt = ms => (ymd(ms) === ymd() ? 'at ' + Usage.clock(ms) : Usage.dayAt(ms));      // at 03:30, or Monday at 18:00
  /* What a row says, on its tile and beside it: word and sub on the tile, its tone and icon, the thread the tile opens
     (its own, or the merge's while it merges), why it stands there, how many questions wait there, the leader's say of
     it, and act, the button that moves it along. */
  const CARRY = { label: 'Carry on', title: 'Claude picks up where it stopped, in the same conversation' };
  const BACK = { label: 'Carry on', title: 'Asks Claude once more to take its merge back out of your folder' };
  const MERGE = { label: 'Merge it now', title: 'Claude goes on with this merge, in the merge conversation' };
  const COMMIT = { label: 'Commit it', title: 'You have read it: Claude commits it as it stands in your folder, with what was changed in its files since, and the next task goes in. Anything else not committed there stays as it is' };
  const SETTLE = { label: 'Settle it that way', title: 'Claude settles it as it says here, in the same conversation, then the task goes on to its merge' };
  /* One that stopped: on an error, in T3's own words, or out of usage (row 7), which asks nothing of you until the usage is
     back; T3 then goes on by itself when its own switch is on (Settings, Threads, Resume after usage limits). */
  function stoppedState(s, v, act, word = 'Stopped') {
    if (s.back != null) {
      const left = s.back - Date.now();
      if (left > 0 || (v.resumes && s.back && left > -10 * 60e3)) return { word: 'Out of usage', tone: 'out', icon: 'clock',
        sub: left <= 0 ? 'Carrying on by itself' : (v.resumes ? 'Carries on by itself ' : 'Back ') + backAt(s.back) };
      return { word, tone: 'fail', icon: 'tCritical', why: s.back ? 'Your usage is back.' : 'Your usage ran out.', act, say: s.back ? 'can carry on, your usage is back.' : 'stopped: your usage ran out.' };
    }
    return { word: s.why ? word : word + ' on an error', tone: 'fail', icon: 'tCritical', why: s.why, act, say: act === MERGE ? 'stopped while merging.' : word === REVIEW_STOP ? 'stopped in its review.' : 'stopped before it was done.' };
  }
  const REVIEW_STOP = 'Review stopped';
  /* What a thread that waits asks: its question, with how many, or your OK, which only T3's own window can give. */
  function asksState(thread, why) {
    const w = T3.watchedThread(thread), req = w && w.asks && w.asks[0], qs = (req && req.questions) || [];
    if (qs.length) return { word: 'Waiting on you', sub: plural(qs.length, 'question', 'questions'), questions: qs.length, tone: 'ask', icon: 'tAnswer', why: qs[0].question, say: 'waits for your answer.' };
    /* its mock made, Claude waits for your yes in its conversation (Needs a Mock, Round 1, C1; the skill's attack file) */
    if (/^The mock is ready\b/i.test(why || '')) return { word: 'Waiting on you', sub: 'Its mock is ready', tone: 'ask', icon: 'tAnswer', why, say: 'has a mock for you.' };
    if (!why && w && w.status === 'waiting') return { word: 'Waiting for your OK', tone: 'ask', icon: 'tApproval', say: 'waits for your OK.' };
    return { word: 'Waiting on you', tone: 'ask', icon: 'tAnswer', why, say: 'waits for your answer.' };         // asked in plain words, its turn over
  }
  const WORK = { tone: 'work', icon: 'claude' };
  /* The merge while it does not move (row 6: "in place with a button to kick it off"). */
  function mergeState(v) {
    const m = v.merge || {};
    if (m.state === 'asks' && !ownWait(m.thread)) return { ...asksState(m.thread, m.why), word: 'Merging, waiting on you' };
    if (m.state === 'stuck') return { word: 'Merge stuck', tone: 'ask', icon: 'tHeadsup', why: [m.why, m.dirty ? 'It goes on by itself once ' + (m.dirty === 1 ? 'that file is' : 'those files are') + ' committed or put back.' : ''].filter(Boolean).join(' '), act: MERGE, say: 'can\u2019t merge yet.' };
    if (m.state === 'stopped') return stoppedState(m, v, MERGE, 'Merge stopped');
    /* merged into your folder and not committed: it waits there for you to read it (Reading an Attack's Code, Round 1, A1) */
    if (m.state === 'ready') {
      const rd = readyOf(m), size = sizeWords(rd);
      return { word: 'Ready to read', sub: rd.files ? plural(rd.files, 'file', 'files') : '', tone: 'ask', icon: 'book', why: ['Its code is in your folder, not committed' + (size ? ': ' + size + '.' : '.'), m.why].filter(Boolean).join(' '),
        then: 'For a change, ask Claude in its conversation. Then commit it.', act: COMMIT, notes: true, say: 'is ready to read.' };
    }
    if (m.ready) return m.committing ? { word: 'Committing', sub: 'You read it', ...WORK } : { word: 'Changing it', sub: 'As you asked in its conversation', ...WORK };
    return { word: 'Merging', ...WORK };
  }
  function finishState(v) {
    const f = v.finish || {}, th = v.merge && v.merge.thread;
    if (movingNow(v.id, 'finish', f)) return { word: 'Going on', ...WORK };
    if (f.state === 'asks' && !ownWait(th)) return asksState(th, f.why);
    if (f.state === 'stuck') return { word: 'Waiting on you', tone: 'ask', icon: 'tHeadsup', why: f.why, act: CARRY };
    if (f.state === 'stopped') return stoppedState(f, v, CARRY);
    return { word: 'Finishing', ...WORK };
  }
  /* Two tasks that want opposite things (1.0.22, his words: "the row says in plain words what the two disagree about and
     whether Claude can settle it"): Claude's own words for both, and a yes to its way of settling it. */
  function clashState(vt) {
    const other = vt.with ? '\u201C' + vt.with + '\u201D' : '';
    return { word: 'Waiting on you', sub: 'Two tasks disagree', tone: 'ask', icon: 'tHeadsup', why: (other ? 'It clashes with ' + other + '. ' : '') + (vt.why || 'The two want opposite things.'),
      then: vt.settle ? 'Claude can settle it: ' + vt.settle : 'Claude can\u2019t settle it by itself: say what you want in its conversation.', act: vt.settle ? SETTLE : null,
      say: 'clashes with ' + (vt.with ? lineTitle(vt.with) : 'what\u2019s merged') + '.' };
  }
  /* A finished task's try that ends, or ended well, is nothing to hear of (his words: "I only hear of it when two tasks
     want opposite things"): that turn's finish shows no tick on the building, chimes nothing and is no news. The task's
     own finish came before doneAt; a try that waits on you or stopped is told as any hand-back. The same for the fix of what
     its review found. */
  const quietTry = s => wasCut(s) || s.state === 'done' && !!s.thread && T3.attacksSaid().some(a => a.tasks.some(t => t.thread === s.thread && t.doneAt && s.at > t.doneAt
    && (t.state === 'trying' || t.state === 'fixing' || s.at <= Math.max(t.triedAt || 0, (t.review && t.review.fixedAt) || 0) + 5000)
    || t.review && t.review.thread === s.thread && !(t.step === 'review' && ['stopped', 'waiting'].includes(t.state))));     // and a review's, which its row says (1.0.24)
  /* Pressed a moment ago: it says so until the watcher moves it, or gives it back after a while. */
  const sigOf = s => [s.state, s.why, s.back].join('|');
  function movingNow(id, key, s) {
    const m = moving.get(inOne(id, key));
    if (m && m.sig === sigOf(s) && Date.now() - m.at < MOVE_MS) return m.let ? 'Letting go' : 'Going on';
    if (m) moving.delete(inOne(id, key));
    return '';
  }
  async function moveOn(key, s) {
    const r = here();
    if (!r || moving.has(inOne(r.a.id, key)) || !(await T3.goOn(r.a.id, key))) return;
    moving.set(inOne(r.a.id, key), { at: Date.now(), sig: sigOf(s) });
    refresh();
  }
  /* Let go, or Stop the attack, meant: asked of the watcher, and said at once until it moves. */
  async function letGo(key, s) {
    const r = here();
    sure = '';
    if (r && !moving.has(inOne(r.a.id, key)) && await T3.letGo(r.a.id, key === 'stop' ? '' : key)) moving.set(inOne(r.a.id, key), { at: Date.now(), sig: sigOf(s), let: true });
    refresh();
    view().focus({ preventScroll: true });
  }
  const stopping = v => !!v && (v.state === 'stopping' || !!movingNow(v.id, 'stop', { state: v.state }));
  function stateOf(p, a, x, v) {
    const vt = v && v.tasks.find(y => y.key === x.key), t = taskOf(p, x), thread = vt ? vt.thread : '', rvThread = (vt && vt.review && vt.review.thread) || '';
    if (x.merged) return { word: 'Merged' + (x.version ? ', ' + x.version : ''), tone: 'merged', icon: 'tick', thread };
    if (x.let) return { word: 'Let go', sub: t && t.left && t.left.branch === x.branch && t.left.work ? 'Its branch keeps the work' : '', tone: 'let', icon: 'branch', thread };
    if (!vt) return { word: starting.has(a.id) ? 'Starting' : 'Waiting for the T3 watcher', tone: 'wait', icon: 'clock' };
    const m = v.merge || {}, src = m.current === x.key ? m : vt, press = movingNow(a.id, x.key, src);
    if (stopping(v) && vt.state !== 'merged') return { word: 'Stopping', ...WORK, thread };
    if (press) return { word: press, ...WORK, thread: src === m ? m.thread : thread };
    switch (vt.state) {
      case 'starting': return { word: 'Starting', tone: 'wait', icon: 'clock' };          // of a group that started by itself, one at a time (1.0.23)
      case 'let': return { word: 'Let go', tone: 'let', icon: 'branch', thread };
      /* being let go of: Claude stops there, and a merge of it is taken back out of the building's folder first */
      case 'letting':
        if (src === m && m.state === 'asks' && !ownWait(m.thread)) return { ...asksState(m.thread, m.why), thread: m.thread };
        if (src === m && m.state === 'stuck') return { word: 'Letting go, waiting on you', tone: 'ask', icon: 'tHeadsup', why: m.why, act: BACK, say: 'can\u2019t be let go of yet.', thread: m.thread };
        if (src === m && m.state === 'stopped') return { ...stoppedState(m, v, BACK), thread: m.thread };
        return { word: 'Letting go', sub: src === m ? 'Claude puts your folder back' : '', ...WORK, thread: src === m ? m.thread : thread };
      case 'merged': return { word: 'Merged' + (vt.version ? ', ' + vt.version : ''), tone: 'merged', icon: 'tick', thread };
      case 'merging': return { ...mergeState(v), thread: m.thread || thread };
      case 'done': { const n = v.line.indexOf(x.key); return { word: n <= 0 ? 'Done, next in line' : 'Done, ' + ORD(n + 1) + ' in line', tone: 'done', icon: 'tick', thread }; }
      case 'failed': return { word: 'Did not start', tone: 'fail', icon: 'tCritical', why: vt.why, thread };
      /* a second Claude's review of the finished task, and the fix of what it found critical (1.0.24, Extra review) */
      case 'reviewing': return { word: 'Being reviewed', sub: vt.why || 'By a second Claude', tone: 'work', icon: 'review', thread: rvThread };
      case 'fixing': return { word: 'Fixing ' + plural(((vt.review || {}).critical || []).length, 'problem', 'problems'), sub: vt.why || 'Found in its review', ...WORK, thread };
      case 'stopped':
        if (vt.step === 'review') { const s = stoppedState(vt, v, CARRY, REVIEW_STOP); return { ...s, skip: s.tone !== 'out', thread: rvThread }; }
        return { ...stoppedState(vt, v, CARRY, vt.step === 'fix' ? 'Fix stopped' : 'Stopped'), thread };
      /* finished, and tried in its own copy with what is merged already, its tests included: nothing for you to do */
      case 'trying': return { word: 'Trying it out', sub: vt.why || 'With what is merged so far', ...WORK, thread };
      case 'clash': return { ...clashState(vt), thread };
      case 'background': return { word: 'Running in the background', sub: vt.why, ...WORK, thread };
      case 'waiting':
        if (vt.step === 'review') return { ...asksState(rvThread, vt.why), skip: true, thread: rvThread };
        return !vt.why && ownWait(vt.thread) ? { word: 'Running in the background', ...WORK, thread } : { ...asksState(vt.thread, vt.why), thread };
      case 'round': case 'idle':
        if (roundPending(a, x, t, v)) {
          const rs = roundState(t), what = rs.brainstorm ? ['card', 'cards'] : ['question', 'questions'], open = rs.done ? 0 : rs.open;
          return { word: 'Waiting for your answers', sub: open ? plural(open, ...what) + (rs.answered ? ' left' : '') : 'All answered', questions: rs.brainstorm ? 0 : open, tone: 'ask', icon: 'tWizard', say: 'waits for your answers.', thread };
        }
        if (vt.state === 'round') return t && t.round && News.roundDone(t) ? { word: 'Going on', ...WORK, thread }       // told so a moment ago
          : { word: 'Waiting for your answers', tone: 'ask', icon: 'tWizard', say: 'waits for your answers.', thread };
        return { word: 'Handed back to you', tone: 'ask', icon: 'chat', why: vt.why, say: 'came back to you.', thread };
      /* a task that needs a round: Claude is building it, until it comes (his note: "it should say building a wizard round") */
      default: {
        const round = vt.kind === 'think' && !roundCame(a, x, t), mock = x.mock && needsMock(t);     // a mock it was asked for, until its Mocks note comes
        return { word: round ? 'Building a wizard round' : mock ? 'Making a mock' : 'Working', ...(round && mock ? { sub: 'With its mock' } : {}), ...WORK, thread };
      }
    }
  }
  const openIn = (env, thread) => (env && thread ? h('button', { class: 'icon-btn atk-open', type: 'button', title: 'Opens its T3 thread', 'aria-label': 'Open its T3 thread',
    onclick: () => T3.follow(T3.threadHref(env, thread)), html: iconSvg('t3', 14) }) : null);
  /* A task's conversation: a tile with its state (rows 1 and 8: "just make the conversation button have status (maybe a
     full tile for it)", "a tile with states"). It opens in T3 until the large panel to talk to a leader is built. */
  function tileOf(x, s, env) {
    const kids = [h('span', { class: 'ic atk-tile-ic', 'aria-hidden': 'true', html: iconSvg(s.icon, 16) }),
      h('span', { class: 'atk-tile-words' }, h('span', { class: 'atk-state' }, s.word), s.sub ? h('span', { class: 'atk-tile-sub', dir: 'auto' }, s.sub) : null)];
    if (!env || !s.thread) return h('span', { class: 'atk-tile' }, kids);
    return h('button', { class: 'atk-tile', type: 'button', 'data-key': 'k-' + x.key, title: 'Opens its conversation, in T3', 'aria-label': s.word + (s.sub ? ', ' + s.sub : '') + '. Open the conversation of ' + x.title + ' in T3',
      onclick: () => T3.follow(T3.threadHref(env, s.thread)) }, kids, h('span', { class: 'ic atk-tile-t3', 'aria-hidden': 'true', html: iconSvg('t3', 12) }));
  }
  /* Let go of a task (his word in the brainstorm: only "when I say so"): beside what moves it along on a row that waits on
     you, and on one at work only while it is pointed at. Not on one going into the folder at that moment, which is in
     within minutes. Pressed, the row asks first, saying what comes of it. */
  function letBtn(x, s, v, vt) {
    const m = (v && v.merge) || {};
    if (!v || v.state !== 'running' || stopping(v) || !vt || x.let || x.merged || vt.state === 'let' || vt.state === 'letting' || moving.has(inOne(v.id, x.key)) || (m.current === x.key && m.state === 'merging') || sure === x.key) return null;
    return h('button', { class: 'btn btn-small btn-quiet atk-let', type: 'button', 'data-key': 'let-' + x.key, 'aria-label': 'Let go of ' + x.title, title: 'Takes this task out of the attack, so the rest go on without it. Its branch keeps the work',
      onclick: () => ask(x.key) }, 'Let go');
  }
  function ask(key) { sure = key; draw(); focusIn('[data-key="sure-' + CSS.escape(key) + '"]'); }
  function sureEl(key, words, label, s) {
    const back = () => { sure = ''; draw(); focusIn('[data-key="' + (key === 'stop' ? 'stop' : 'let-' + CSS.escape(key)) + '"]'); };
    return h('div', { class: 'atk-sure', role: 'group', 'aria-label': label, onkeydown: e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); back(); } } },
      h('p', null, words), h('span', { class: 'atk-round-acts' },
        h('button', { class: 'btn btn-small atk-sure-yes', type: 'button', 'data-key': 'sure-' + key, onclick: () => letGo(key, s) }, label),
        h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'not-' + key, onclick: back }, 'Not yet')));
  }
  function letWords(a, x, s, v) {
    const m = (v && v.merge) || {}, rest = inIt(a).filter(y => y !== x && !y.merged).length;
    return (m.current === x.key ? 'Claude takes its merge back out of your folder, and its branch keeps the work. ' : s.tone === 'work' ? 'Claude stops where it is, and its branch keeps the work. ' : 'Its branch keeps the work. ')
      + (rest ? (rest === 1 ? 'The other task goes on without it.' : 'The other ' + countWord(rest) + ' go on without it.')
        : inIt(a).some(y => y.merged) ? 'Everything else is merged, so Claude runs the full tests and pushes next.' : 'It is the last one here, so the attack ends with nothing to push.');
  }
  function stopWords(a) {
    const n = inIt(a).filter(x => x.merged).length, k = inIt(a).length - n;
    return 'Claude stops everywhere, and nothing is pushed.' + (n ? (n === 1 ? ' The merged task stays as a commit' : ' The ' + countWord(n) + ' merged tasks stay as commits') + ' on this PC, to test and push when you like.' : '')
      + (k ? (k === 1 ? (n ? ' The other one keeps its branch' : ' The task keeps its branch') : (n ? ' The other ' : ' All ') + countWord(k) + ' keep their branches') + ', with the work on ' + (k === 1 ? 'it.' : 'them.') : '');
  }
  const actBtn = (key, s, was) => (s.act ? h('button', { class: 'btn btn-small atk-act', type: 'button', 'data-key': 'go-' + key, title: s.act.title, onclick: () => moveOn(key, was) }, s.act.label) : null);
  /* A review that stopped, or asks you something, left out: the task goes on to its merge without it. */
  const skipBtn = (a, key, s, was) => (s.skip ? h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'skip-' + key, title: 'It goes on to its merge with no review', onclick: async () => {
    if (!moving.has(inOne(a.id, key)) && await T3.tune(a.id, { do: 'skip', key })) { moving.set(inOne(a.id, key), { at: Date.now(), sig: sigOf(was) }); refresh(); }
  } }, 'Go on without it') : null);
  function took(ms) {
    const m = Math.max(0, Math.round(ms / 60000));
    if (m < 1) return 'under a minute';
    return m < 60 ? plural(m, 'minute', 'minutes') : Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + (m % 60) + ' min' : '');
  }

  /* ---------- the panel (his task "Attack system improvements": "I want the attack panel to be a normal, side panel
     like the project view") ---------- */
  /* Going from one part to another: each keeps what was picked and folded in it. An attack that is over is looked at. */
  const kept = new Map();
  function turnTo(id, p = null) {
    if (id !== cur) {
      kept.set(cur, { pid: st.pid, picked: st.picked, byMs: st.byMs, folds: st.folds });
      cur = id;
      Object.assign(st, { pid: '', picked: new Set(), byMs: false, folds: new Set() }, kept.get(id), { agent: '' });
      sure = looking = '';
      hushLine();
    }
    const x = tabs().find(y => y.a.id === id);
    if (x) { lastAt = id; st.pid = x.p.id; if (x.a.end) markSeen(x.a); return; }
    const had = getProject(st.pid);
    let to = p || had;
    if (!to || runningOn(to)) to = getProject((typeof App !== 'undefined' && App.selectedId) || '');                 // the building selected on the map, if any
    if (to && runningOn(to)) to = null;
    if (!to) to = DB.projects.find(x => !runningOn(x) && lockOf(x)) || null;
    if (to !== had) { st.picked.clear(); st.byMs = false; st.folds.clear(); }
    st.pid = to ? to.id : '';
    if (to && greyed(to)) st.grey = true;                       // a building picked among those with no folder ready shows in its group
  }
  function show(id) {
    turnTo(id);
    picking = id === 'new';
    paintButton(); draw();
    view().scrollTop = 0;
    focusIn('[data-key="tile-' + CSS.escape(id) + '"]');
  }
  /* What opening it shows: an attack that needs you, else the one looked at last, else the one that ended last and was not
     looked at yet; with none, the picking. */
  function firstOf() {
    const all = live(), ask = all.filter(x => asks(x, viewOf(x.a))), last = x => x.a.id === lastAt;
    const x = ask.find(last) || ask[0] || all.find(last) || all[0] || unseen().pop();
    return x ? x.a.id : 'new';
  }
  /* Opening it brings it to the front, as All tasks does: the project view, a leader's editor and All tasks close. on: the
     building to show, by its attack while one runs there. */
  function open(on = null) {
    if (touchScreen()) return false;                            // T3 runs on the PC (T3 Connection, D1)
    const v = view();
    if (!v) return false;
    if (typeof Leaders !== 'undefined') Leaders.closeEditor(false);
    if (FullView.isOpen()) FullView.close();
    if (typeof AllTasks !== 'undefined') AllTasks.close(false);
    Menu.closeDrawer();
    const fresh = v.hidden, at = runOf(on);
    if (fresh) st.grey = false;
    if (on || fresh) picking = !!on && !at;
    if (on) turnTo(at ? at.a.id : 'new', at ? null : on); else if (fresh) turnTo(firstOf());
    v.hidden = false;
    $('#btnAttack').setAttribute('aria-expanded', 'true');
    paintButton();                                               // the tick goes once the attack is looked at (B2)
    if (fresh) { askChecks(); clearInterval(clock); clock = setInterval(() => { askChecks(); if (shown()) draw(true); }, 20000); }
    draw();
    if (fresh || on) v.scrollTop = 0;
    v.focus({ preventScroll: true });
    return true;
  }
  const openOn = p => open(p);                                   // from what its leader says Claude sent
  function close(refocus = true) {
    if (!isOpen()) return false;
    view().hidden = true;
    if (cur !== 'new' && !here()) turnTo('new');                 // an attack looked at once it was over goes to Past attacks
    clearInterval(clock); clock = 0;
    $('#btnAttack').setAttribute('aria-expanded', 'false');
    MapView.light(null);
    if (refocus) (narrowScreen() && !$('#menu').classList.contains('open') ? $('#menuToggle') : $('#btnAttack')).focus({ preventScroll: true });
    return true;
  }
  const toggle = () => { if (shown()) close(); else open(); };
  /* Back from the project view a task's title opened over it: drawn again, the focus back on that title. */
  function backFrom(el) {
    if (!isOpen()) return false;
    const key = el && el.dataset && el.dataset.key;
    draw();
    const again = key && $('[data-key="' + CSS.escape(key) + '"]', view());
    (again || view()).focus({ preventScroll: true });
    return true;
  }
  const refresh = () => { if (shown()) draw(true); paintButton(); };
  function openTask(p, t) { MapView.light(null); FullView.openTask(p.id, t.id); }   // the project view over the panel, the task open (his note: "like the normal task view")
  /* drawn again in place, the focus kept on what had it (by its id, or its data-key), and the panel and each box that
     scrolls kept where they were (by its data-scroll; 1.0.2, his "each time I change the folder from here the
     scrollable list of projects snaps to top"), so the focus put back scrolls nothing; drawn by the watcher or the
     clock (passive), it waits while one of its pickers is open, so the pick is not lost */
  function draw(passive = false) {
    const m = view();
    if (!m || m.hidden) return;
    if (Analyzing.busy()) { if (passive) return; Analyzing.drop(); }       // the board ends on this list: what comes meanwhile waits, a press does not
    const had = document.activeElement && m.contains(document.activeElement) ? document.activeElement : null;
    if (passive && had && had.tagName === 'SELECT') return;
    const key = had && (had.id ? '#' + had.id : had.dataset.key ? '[data-key="' + CSS.escape(had.dataset.key) + '"]' : '');
    const tops = new Map($$('[data-scroll]', m).map(e => [e.dataset.scroll, e.scrollTop])), top = m.scrollTop;
    let all = tabs();
    if (cur !== 'new' && !all.some(y => y.a.id === cur)) {     // the attack shown did not start: its building is picked again
      const at = runOf(getProject(st.pid));
      if (at) turnTo(at.a.id); else { cur = 'new'; picking = true; }
    }
    if (cur === 'new' && !picking && !st.picked.size && live().length && !lockOf(getProject(st.pid))) { turnTo(firstOf()); all = tabs(); }     // started from another tab or PC, with nothing being picked or read here
    const x = all.find(y => y.a.id === cur) || null, r = x && !x.a.end ? x : null, v = r ? viewOf(r.a) : null;
    if (x) st.pid = x.p.id; else if (runningOn(getProject(st.pid))) { st.pid = ''; st.picked.clear(); }
    if (x && x.a.end && shown() && !isSeen(x.a)) { markSeen(x.a); paintButton(); }      // it ended under a task's view that covered the panel
    const lp = x ? null : getProject(st.pid), lock = lockOf(lp);
    lockSeen(lp, lock);
    m.replaceChildren(...[
      h('div', { class: 'pv-top' }, h('h2', { id: 'atkTitle', class: 'pv-title' }, 'Attack'),
        h('button', { id: 'atkClose', class: 'icon-btn', type: 'button', 'aria-label': 'Close Attack', title: 'Close (Esc)', html: iconSvg('close', 18), onclick: () => close() })),
      all.length ? tilesEl(all) : null,
      ...(x && x.a.end ? overView(x) : [leadBox(r, getProject(st.pid), v), ...(r ? runView(r, v) : [...pickView(lock), lock ? null : pastView()])])].filter(Boolean));
    m.scrollTop = top;
    for (const e of $$('[data-scroll]', m)) if (tops.has(e.dataset.scroll)) e.scrollTop = tops.get(e.dataset.scroll);
    const again = key && $(key, m);
    if (again) again.focus({ preventScroll: true }); else if (had && !m.contains(document.activeElement)) m.focus({ preventScroll: true });
    Analyzing.drawn(lock && { p: lp, ids: lock.ids, asks: lock.asks });
  }

  /* ---------- the tiles (Several Attacks at Once, Round 1, A1 and A2) ---------- */
  /* What one attack's tile says: how many of its tasks need you, else what it is at. */
  function brief({ p, a }) {
    if (a.end) return { tone: 'over', words: (a.stopped ? 'Stopped, ' : 'Over, ') + mergedOf(a) + ' merged' };
    const v = viewOf(a), waits = waitsOf({ p, a }, v), n = waits.length;
    if (n) return { tone: 'ask', words: n === 1 && !waits[0].title ? 'It needs you' : needSay(n) };
    if (!v) return { tone: 'wait', words: starting.has(a.id) ? 'Starting' : 'Waiting for T3' };
    if (stopping(v)) return { tone: 'work', words: 'Stopping' };
    const tones = inIt(a).filter(x => !x.merged).map(x => stateOf(p, a, x, v)), k = tones.filter(s => s.tone === 'work' && s.word !== 'Merging').length;
    if (v.state === 'finishing') return finishState(v).tone === 'out' ? { tone: 'wait', words: 'Out of usage' } : { tone: 'work', words: 'Testing, then the push' };
    if (v.tasks.some(t => t.state === 'merging')) return { tone: 'work', words: 'Merging' + (k ? ', ' + k + ' at work' : '') };
    if (!k && tones.some(s => s.tone === 'out')) return { tone: 'wait', words: 'Out of usage' };
    return k ? { tone: 'work', words: k + ' at work' } : { tone: 'wait', words: tones.some(s => s.tone === 'done') ? 'Merging next' : 'Starting' };
  }
  /* A tile for each attack, then New attack. Its building fills the tile's end, cut by the tile's own edge alone (his note
     on A1: "I want the building to be zoomed, its like it is masked by the button border (but not maked from a fake
     boarder on the right)"). */
  const PIC_W = 124;
  function tilePic(p) {
    const c = MapView.thumb(p, 2), tall = c.height / c.width * PIC_W;
    c.style.bottom = -Math.round(16 + Math.max(0, tall - 96) * 0.4) + 'px';           // a tall one shows its middle
    return h('span', { class: 'atk-t-pic', 'aria-hidden': 'true' }, c);
  }
  function tilesEl(all) {
    const tile = (id, cls, label, kids) => h('button', { class: 'atk-t ' + cls + (cur === id ? ' on' : ''), type: 'button', role: 'tab', 'aria-selected': String(cur === id), 'data-key': 'tile-' + id, 'aria-label': label, onclick: () => show(id) }, kids);
    const box = h('div', { class: 'atk-tiles', role: 'tablist', 'aria-label': 'Attacks' }, all.map(r => {
      const b = brief(r), n = inIt(r.a).length, m = mergedOf(r.a);
      return tile(r.a.id, 't-' + b.tone, r.p.name + ': ' + b.words + (r.a.end ? '' : ', ' + m + ' of ' + n + ' merged'), [tilePic(r.p),
        h('span', { class: 'atk-t-text' }, h('span', { class: 'atk-t-name', dir: 'auto' }, r.p.name),
          h('span', { class: 'atk-t-sub' }, h('span', { class: 'atk-t-say' }, r.a.end ? iconEl('tick', 10) : null, b.words), r.a.end ? null : h('span', { class: 'atk-t-n' }, m + '/' + n))),
        b.tone === 'ask' ? h('span', { class: 'atk-t-dot', 'aria-hidden': 'true' }) : null]);
    }), tile('new', 't-new', 'New attack', [h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('plus', 14) }), h('span', { class: 'atk-t-name' }, 'New attack')]));
    arrowKeys(box, '.atk-t');
    return box;
  }
  /* An attack that is over, until you go on to another: what its leader says, and what Past attacks keeps of it. */
  const overView = ({ p, a }) => [leadBox(null, p, null, a), h('ul', { class: 'atk-past-list' }, pastItem(p, a))];

  /* picking a building and its tasks */
  /* A watcher from before several attacks runs one at a time. */
  const oneOnly = () => live().length > 0 && !T3.several();
  function pickView(lock) {
    const no = blocked(), p = getProject(st.pid);
    return [no ? h('p', { class: 'atk-blocked', role: 'status' }, no + '.') : null,
      h('div', { class: 'atk-pick' }, buildingsCol(p),
        lock ? lockedCol(p, lock) : p ? Analyzing.under(tasksCol(p, false)) : h('div', { class: 'atk-col atk-tasks' }, h('h3', { class: 'atk-h' }, 'Tasks'), h('p', { class: 'note' }, 'Pick a building to see its unfinished tasks.'))),
      p ? footer(p, false, lock) : null];
  }
  /* The buildings, by name: those an attack can run in, then, folded under No folder ready, those it cannot, greyed
     with no words (his notes: "don't write the have no folder on every project ... it is just grayed, when you click
     on it, you know why", and "All of the grayed out projects are under a collapsable [has no folder]"). Most have no
     folder link; the rest have one with no git, or not ready to merge into, which a click on it says. */
  function buildingsCol(p) {
    const list = [...DB.projects].sort((a, b) => a.name.localeCompare(b.name));
    const ready = list.filter(b => runningOn(b) || !greyed(b)), grey = list.filter(b => !ready.includes(b));
    const item = b => {
      /* one under attack already is marked with how far it is, and a click shows its attack (M1, row 1) */
      const at = runOf(b);
      if (at) return h('button', { class: 'atk-bld atk-bld-on', type: 'button', role: 'option', 'aria-selected': 'false', 'data-key': 'b-' + b.id, title: 'Under attack. Click to see it', 'aria-label': b.name + ', under attack: see it',
        onclick: () => show(at.a.id), onpointerenter: () => MapView.light(b.id), onpointerleave: () => MapView.light(null) },
        h('span', { class: 'atk-bld-pic', 'aria-hidden': 'true' }, MapView.thumb(b)), h('span', { class: 'atk-bld-name', dir: 'auto' }, b.name),
        h('span', { class: 'atk-bld-at' }, iconEl('attack', 12), mergedOf(at.a) + '/' + inIt(at.a).length));
      const why = whyNot(b), off = greyed(b), on = p === b, reads = !!lockOf(b);
      return h('button', { class: 'atk-bld' + (on ? ' on' : '') + (off ? ' off' : ''), type: 'button', role: 'option', 'aria-selected': String(on), 'data-key': 'b-' + b.id,
        title: why ? why + '.' : b.name, 'aria-label': b.name + (reads ? ', Claude is reading its tasks' : off ? ', cannot be attacked' : ''),
        onclick: () => { if (st.pid !== b.id) { st.pid = b.id; st.picked = new Set((ticks.get(b.id) || []).filter(id => b.todos.some(t => t.id === id && pickable(t)))); st.agent = ''; st.byMs = false; st.folds.clear(); } draw(); },
        onpointerenter: () => MapView.light(b.id), onpointerleave: () => MapView.light(null) },
        h('span', { class: 'atk-bld-pic', 'aria-hidden': 'true' }, MapView.thumb(b)), h('span', { class: 'atk-bld-name', dir: 'auto' }, b.name),
        reads ? h('span', { class: 'atk-bld-reads', 'aria-hidden': 'true', html: iconSvg('claude', 14) }) : null);
    };
    const greyHead = grey.length ? h('button', { class: 'atk-grey-head', type: 'button', 'data-key': 'grey', 'aria-expanded': String(st.grey),
      title: 'Buildings with no folder an attack can run in: no folder link, or one that is not a git repository ready to merge into. Click one to see why',
      onclick: () => { st.grey = !st.grey; draw(); } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(st.grey ? 'caretD' : 'caretR', 10) }),
      'No folder ready', h('span', { class: 'n' }, String(grey.length))) : null;
    return h('div', { class: 'atk-col atk-buildings' }, h('h3', { class: 'atk-h' }, 'Building'),
      h('div', { class: 'atk-list', 'data-scroll': 'buildings' },
        h('div', { class: 'atk-opts', role: 'listbox', 'aria-label': 'Buildings' }, ready.map(item)), greyHead,
        st.grey ? h('div', { class: 'atk-opts atk-grey', role: 'listbox', 'aria-label': 'No folder ready' }, grey.map(item)) : null));
  }
  /* A building's open tasks by milestone, as the project view lists them (his note: "the tasks are split into their
     milestones, like the normal list"), each with its round in view; errands greyed; in a running attack those in it
     already are left out. A milestone folds as it does in the list, with the list's own fold. */
  function tasksCol(p, adding) {
    const taken = new Set(adding ? inIt(here().a).map(x => x.id) : []);          // one let go of can be taken up again
    const fits = t => isOpenTask(t) && !taken.has(t.id);
    const groups = groupsOf(p).filter(g => !(g.ms && milestoneArchived(p, g.ms))).map(g => ({ ms: g.ms, todos: g.todos.filter(fits) })).filter(g => g.todos.length);
    const why = !adding && greyed(p) ? whyNot(p) : '';
    const gs = planGroups(p, fits), by = gs.length > 0 && !st.byMs;
    /* the groups Claude suggested in the milestones' place, which are one press away (1.0.23) */
    const way = (ms, label) => h('button', { class: 'atk-by-opt' + (st.byMs === ms ? ' on' : ''), type: 'button', 'aria-pressed': String(st.byMs === ms), 'data-key': 'by-' + (ms ? 'ms' : 'groups'), onclick: () => { st.byMs = ms; draw(); } }, label);
    const head = h('div', { class: 'atk-h-row' }, h('h3', { class: 'atk-h' }, adding ? 'Add more of its tasks' : 'Tasks', adding ? null : h('span', { class: 'atk-h-of', dir: 'auto' }, p.name)),
      gs.length ? h('span', { class: 'atk-by', role: 'group', 'aria-label': 'List the tasks by' }, way(false, 'Groups'), way(true, 'Milestones')) : null);
    const cant = why ? h('p', { class: 'atk-cant', role: 'status' }, iconEl('alert', 14), p.name + ' cannot be attacked: ' + why.charAt(0).toLowerCase() + why.slice(1) + '.') : null;
    if (!groups.length) return h('div', { class: 'atk-col atk-tasks' }, head, cant, h('p', { class: 'note' }, adding ? 'Every unfinished task of it is in the attack.' : 'It has no unfinished task to attack.'));
    const read = adding ? null : readingEl(p);
    if (by) {
      const has = new Set(gs.flatMap(g => g.todos)), rest = groups.flatMap(g => g.todos).filter(t => !has.has(t));
      const groupOf = (g, id) => listGroup(p, { id, name: g.name, n: g.n, test: g.test, todos: g.todos, folded: st.folds.has(id), fold: () => { if (st.folds.has(id)) st.folds.delete(id); else st.folds.add(id); draw(); } }, adding);
      return h('div', { class: 'atk-col atk-tasks' }, head, cant, read, adding ? null : sortedEl(p, gs), h('div', { class: 'atk-groups' }, gs.map(g => groupOf(g, 'g' + g.n)), rest.length ? groupOf({ name: 'Not in a group', todos: rest }, 'grest') : null));
    }
    return h('div', { class: 'atk-col atk-tasks' }, head, cant, read, h('div', { class: 'atk-groups' }, groups.map(g => msGroup(p, g, groups.length, adding))));
  }
  /* The analysis asked for, once its turn is over with no groups, until you put it away; or while the watcher is away and
     cannot say. While Claude reads the building is locked, its heading saying so. */
  function readingEl(p) {
    const q = planOf(p).asked, s = reading(p);
    if (!q) return null;
    const words = s.busy ? 'Claude is reading ' + plural(q.n, 'task', 'tasks') + ' together. Started ' + relAgo(q.at) + '.' : 'Claude stopped reading without sending any groups.';
    return h('div', { class: 'atk-read' + (s.busy ? '' : ' asks'), role: 'status' }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 14) }), h('span', null, words), openIn(q.env, q.thread),
      h('button', { class: 'icon-btn atk-read-x', type: 'button', 'data-key': 'read-x', title: s.busy ? 'Stop waiting for it here. Claude goes on in T3' : 'Put this away', 'aria-label': 'Put the analysis away', html: iconSvg('close', 12),
        onclick: () => { setPlan(p, x => { delete x.asked; }); draw(); } }));
  }
  /* Over the groups: when they came, the toggle he asked for ("I don't want to start waves auto (make toggle for it...)"),
     off until he turns it on, and an x that lets them go. */
  function sortedEl(p, gs) {
    const plan = planOf(p), many = plan.groups.length > 1;
    return h('div', { class: 'atk-sorted' }, h('p', { class: 'note' }, 'Claude\u2019s suggestion, ' + fmtStamp(plan.at) + '. Build a group, test it, then the next.'),
      h('button', { class: 'icon-btn atk-read-x', type: 'button', 'data-key': 'g-x', title: 'Let these groups go', 'aria-label': 'Let these groups go', html: iconSvg('close', 12),
        onclick: () => { const back = dropGroups(p); toast('Let the groups of ' + p.name + ' go.', '', { label: 'Undo', run: back }); } }),
      many ? h('label', { class: 'atk-auto', title: tuning() ? 'Each once the one before is merged whole and pushed. One that stops, or a task you let go of, and the rest wait for you' : 'Run the T3 setup again first, in Settings, Links' },
        h('input', { type: 'checkbox', class: 'cb', checked: !!plan.auto, disabled: !tuning() && !plan.auto, 'data-key': 'g-auto', onchange: e => { setPlan(p, x => { if (e.target.checked) x.auto = true; else delete x.auto; }); draw(); } }),
        h('span', null, 'Start the next group by itself')) : null);
  }
  function msGroup(p, { ms, todos }, n, adding) {
    return listGroup(p, { id: ms ? ms.id : 'none', name: ms ? ms.name : 'No milestone', todos, bare: !ms && n < 2, folded: !!(ms && ms.collapsed),
      fold: ms ? () => { ms.collapsed = !ms.collapsed; changed(p, { touch: false }); draw(); } : null }, adding);     // the list's own fold: not work
  }
  /* A milestone, or one of Claude's groups with its number and what to try once it is built: its box, its name, which folds
     it, and its tasks. */
  function listGroup(p, { id, name, n = 0, test = '', todos, bare = false, folded = false, fold = null }, adding) {
    const picked = todos.filter(t => st.picked.has(t.id)).length, can = todos.filter(pickable);
    /* one click picks every task of the milestone, and you take out the ones you don't want (row 9); errands stay out */
    const all = can.length > 0 && can.every(t => st.picked.has(t.id));
    const whole = h('input', { type: 'checkbox', class: 'cb atk-ms-cb', checked: all, disabled: !can.length, 'data-key': 'a-' + id, 'aria-label': 'Pick all of ' + name,
      title: !can.length ? 'Only errands here: they are done away from the screen' : all ? 'Take them all out' : 'Pick ' + (can.length === 1 ? 'its task' : 'all ' + can.length),
      onchange: e => { for (const t of can) if (e.target.checked) st.picked.add(t.id); else st.picked.delete(t.id); draw(); } });
    whole.indeterminate = !all && picked > 0;
    const mark = n ? h('span', { class: 'atk-g-n', 'aria-hidden': 'true' }, String(n)) : id === 'grest' ? null : h('span', { class: 'ic atk-flag', 'aria-hidden': 'true', html: iconSvg('flag', 12) });
    const head = fold ? h('button', { class: 'atk-ms', type: 'button', 'data-key': 'm-' + id, 'aria-expanded': String(!folded), title: (folded ? 'Expand ' : 'Collapse ') + name, onclick: fold },
      h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(folded ? 'caretR' : 'caretD', 10) }), mark,
      h('span', { class: 'atk-ms-name', dir: 'auto' }, name), h('span', { class: 'n' }, String(todos.length)), picked ? h('span', { class: 'atk-ms-picked' }, picked + ' picked') : null)
      : bare ? null : h('p', { class: 'atk-ms atk-ms-none' }, h('span', { class: 'atk-ms-name' }, name), h('span', { class: 'n' }, String(todos.length)));
    return h('section', { class: 'atk-msg', 'aria-label': n ? 'Group ' + n + ', ' + name : name }, head ? h('div', { class: 'atk-ms-row' }, whole, head) : null,
      test && !folded ? h('p', { class: 'atk-test', dir: 'auto' }, h('b', null, 'To test:'), ' ' + test) : null, folded ? null : h('ul', { class: 'atk-task-list' }, todos.map(t => taskRow(p, t, adding))));
  }
  /* A task: its box, its title, which opens it in the project view (his note: "when you click a task it opens the task
     for you, like the normal task view"), and what it needs first, in view picked or not: a round to press on a task with
     no round (his notes: "I can barely tell when the needs a round is on" and "The round situation foreach task should
     be visible without checking it"), else the round it has, which cannot be marked here ("The ones with unanswered
     or answered round, you cannot do the needs a wizard"). An errand is greyed and cannot be picked ("Errands should
     be grayed out"). */
  function taskRow(p, t, adding = false) {
    const off = errand(t), on = !off && st.picked.has(t.id);
    const box = h('input', { type: 'checkbox', class: 'cb', checked: on, disabled: off, 'data-key': 'c-' + t.id, 'aria-label': 'Attack ' + t.text,
      title: off ? 'An errand is done away from the screen: it cannot be attacked' : 'Pick it for the attack',
      onchange: e => { if (e.target.checked) st.picked.add(t.id); else st.picked.delete(t.id); draw(); } });
    const title = h('button', { class: 'atk-task-text', type: 'button', dir: 'auto', 'data-key': 't-' + t.id, title: 'Open this task', onclick: () => openTask(p, t) }, t.text);
    const meta = off ? h('span', { class: 'atk-task-meta' }, shiftTag(t, '', true), 'Done away from the screen') : leftMark(t);   // work an attack left on a branch: picked, it goes on from there (1.0.21)
    /* what it runs on, on a task picked and on one with a model of its own; its list opens under the row (1.0.23) */
    const chip = !off && (on || ownAgent(p, t.id) || st.agent === t.id) ? agentChip(t.id, runsAs(p, t.id, t, adding), t.text) : null;
    return h('li', { class: 'atk-task' + (on ? ' on' : '') + (off ? ' off' : ''), 'data-id': t.id }, box, h('span', { class: 'atk-task-body' }, title, meta, off ? null : waitEl(p, t, on)), chip, off ? null : roundCell(p, t),
      chip && st.agent === t.id ? pickList(p, t.id, t) : null);
  }
  /* A task the analysis has waiting for another that is not built: which, and why; picked together, that both would be
     built at the same time. */
  function waitEl(p, t, on) {
    const w = waitsFor(p, t.id);
    if (!w) return null;
    const names = w.left.map(x => lineTitle(x.text)), both = on && w.left.some(x => st.picked.has(x.id) || has(x));
    return h('span', { class: 'atk-wait' + (on ? ' warn' : ''), dir: 'auto' }, on ? h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('alert', 12) }) : null,
      h('span', null, 'Waits for ' + (names.length > 1 ? names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1] : names[0]) + (w.why ? ': ' + w.why.replace(/[.\s]+$/, '') : '') + '.' + (both ? ' In one attack they are built at the same time.' : '')));
  }
  /* What it needs first, as the small icons its row in the building wears (Needs a Mock, Round 1, A2, his words: "I need a
     small icons like the ones in the task view. but here I can click them and they will change. no more needs a: the tool
     tip will tell me what these small icons do."): the hat for a round, the page for a mock, each pressed on and off,
     filled while it is on. A task with a round wears its round's own hat, gray or teal, which opens it in the wizard as
     on any row; that one is not marked here. */
  function roundCell(p, t) {
    const press = (key, on, icon, name, title, set) => h('button', { class: 'atk-need' + (on ? ' on' : ''), type: 'button', 'aria-pressed': String(on), 'data-key': key + t.id, 'aria-label': name + ': ' + t.text, title,
      onclick: () => { set(t, !on); changed(p, { touch: false }); draw(); } }, icon);
    const need = needsRound(t), mock = needsMock(t);
    let hat;
    if (!t.round) hat = press('n-', need, h('span', { class: 'hat hat-need', 'aria-hidden': 'true', html: hatSvg(16) }), 'Needs a round',
      need ? 'Needs a round: Claude writes its wizard round first. Click to take it off' : 'Click if it needs a round: Claude then writes its wizard round first', setNeedRound);
    else {
      const rs = roundState(t), kind = need ? 'need' : rs.done ? 'done' : 'open';
      const word = need ? 'Needs its next round' : rs.done ? 'Round answered' : 'Round waits' + (rs.answered ? ', ' + rs.answered + ' of ' + rs.total : '');
      const does = need ? 'Claude writes its next wizard round first.' : rs.done ? 'Claude builds it with your answers.' : 'Claude waits for your answers before building it.';
      hat = h('button', { class: 'atk-rtag ' + kind, type: 'button', 'data-round': kind, 'data-key': 'r-' + t.id, 'aria-label': word + ': ' + t.text,
        title: word + '. ' + t.round.title + ': ' + roundWords(rs) + '. ' + does + ' Click to open it in your wizard', onclick: () => Rounds.wizard(p, t) },
        h('span', { class: 'hat ' + HAT_CLASS[kind], 'aria-hidden': 'true', html: hatSvg(16) }));
    }
    const withRound = need || (t.round && !roundState(t).done);
    return h('span', { class: 'atk-needs' }, hat, press('k-', mock, mockSpan(16), 'Needs a mock',
      mock ? 'Needs a mock: ' + (need ? 'its round comes with a mock' : withRound ? 'Claude makes a mock after your answers, before it builds' : 'Claude makes a mock first, before it builds') + '. Click to take it off'
        : 'Click if it needs a mock: Claude then ' + (need ? 'sends a mock with its round' : 'makes a mock first, before it builds'), setNeedMock));
  }
  /* the folder, the agent, and Attack */
  function footer(p, adding, lock = null) {
    const no = blocked() || (adding ? '' : oneOnly() ? 'Run the T3 setup again, in Settings, Links: until then one attack runs at a time' : greyed(p) ? 'Pick a building with a folder ready' : whyNot(p)), n = st.picked.size;
    const folders = OpenInClaude.places(p).folders, f = adding ? here().a.folder : OpenInClaude.folderFor(p);
    const agent = T3.agentOf(p), effort = agent.provider ? T3.effortOf(p) : null;
    const folderLine = adding ? null : folders.length > 1
      ? h('label', { class: 'atk-line' }, h('b', null, 'Folder:'), ' ', h('select', { id: 'atkFolder', class: 'field atk-select', onchange: e => { OpenInClaude.keepFolder(p, e.target.value); askChecks(); draw(); } },
        folders.map(x => h('option', { value: x, selected: x === f }, folderName(p, x) + '  ·  ' + x))))
      : h('p', { class: 'atk-line' }, h('b', null, 'Folder:'), ' ', f ? folderEl(p, f) : h('span', { class: 'atk-path' }, 'none'));
    const agentLine = adding ? null : h('div', { class: 'atk-line' }, h('b', null, 'T3 agent:'), ' ',
      h('select', { id: 'atkAgent', class: 'field atk-select', 'aria-label': 'T3 agent', onchange: e => { T3.keepAgent(p, e.target.value); draw(); } },
        T3.AGENTS.map(x => h('option', { value: x.id, selected: x.id === agent.id }, T3.agentLabel(x, f)))), ' ',
      h('select', { id: 'atkEffort', class: 'field atk-select', 'aria-label': 'Effort', disabled: !effort, title: effort ? 'The effort its threads start on' : "T3's default keeps the effort T3's settings give it",
        onchange: e => { T3.keepEffort(p, e.target.value); draw(); } },
        T3.effortsOf(agent).map(x => h('option', { value: x.id, selected: !!effort && x.id === effort.id }, effort ? x.label : "T3's setting"))),
      h('span', { class: 'atk-merges' }, h('b', null, 'Merges:'), ' ', agentChip('merge', runsAs(p, 'merge', null, false), 'the merges')));
    const cantRead = adding ? '' : whyNotRead(p), nRead = adding ? 0 : toRead(p).length;
    const then = adding ? [] : following(p, p.todos.filter(t => st.picked.has(t.id) && pickable(t))), noReview = !adding && boxOn(p, null) && !reviewing() && !!T3.watched(), noFirst = !adding && firstOn(p, null) && !readsFirst() && !!T3.watched(), owns = !tuning() && T3.watched() && (ownAgent(p, 'merge') || p.todos.some(t => st.picked.has(t.id) && ownAgent(p, t.id)));
    const why = lock ? '' : no ? no + '.' : !n ? 'Pick the tasks to attack.' : n > PICK_MAX ? 'An attack starts at most ' + PICK_MAX + ' tasks at once: take ' + (n - PICK_MAX) + ' out.' : '';
    /* what is worth knowing with nothing in the way: the groups that follow by themselves, and a watcher from before models */
    const also = why || lock ? '' : noReview ? 'Run the T3 setup again, in Settings, Links: until then nothing is reviewed.' : noFirst ? 'Run the T3 setup again, in Settings, Links: until then each task is committed without waiting for you.' : owns ? 'Run the T3 setup again, in Settings, Links: until then every task runs on the attack\u2019s agent.'
      : then.length ? 'Then ' + (then.length === 1 ? 'the next group starts by itself' : 'the next ' + countWord(then.length) + ' groups start by themselves, one after another') + ', once this is pushed.' : '';
    const read = adding ? null : lock ? h('button', { id: 'atkAnalyze', class: 'btn atk-analyze atk-cancel', type: 'button', 'aria-label': 'Cancel the analysis', title: 'Stops Claude and settles its conversation in T3. Your ticks stay', onclick: () => { if (!twice()) cancelRead(p); } },
      h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('close', 13) }), 'Cancel')
      : h('button', { id: 'atkAnalyze', class: 'btn atk-analyze', type: 'button', 'aria-disabled': String(!!cantRead),
        title: cantRead ? cantRead + '.' : 'Claude reads ' + (n ? 'the ' + nRead + ' picked tasks' : 'all ' + nRead + ' open tasks') + ' together, in T3, and says which should wait for others. It starts nothing and changes nothing',
        onclick: () => { if (twice()) return; const no = whyNotRead(p); if (no) $('#atkWhy', view()).textContent = no + '.'; else analyze(); } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 14) }), 'Analyze');
    const el = h('div', { class: 'atk-foot' + (lock ? ' locked' : '') }, folderLine, agentLine, !adding && st.agent === 'merge' ? pickList(p, 'merge', null) : null, Usage.attackLine(),   // where Claude's session stands (1.0.18, D1)
      h('div', { class: 'atk-go-row' },
        h('button', { id: 'atkGo', class: 'btn btn-accent atk-go', type: 'button', 'aria-disabled': String(!!why), 'aria-describedby': 'atkWhy',
          onclick: () => { if (!why) go(); } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('attack', 16, '#FFFFFF') }),
          adding ? (n ? 'Add ' + plural(n, 'task', 'tasks') : 'Add to the attack') : n ? 'Attack with ' + plural(n, 'task', 'tasks') : 'Attack'),
        reviewBox(p, adding ? here() : null), readBox(p, adding ? here() : null),
        adding ? null : h('span', { class: 'atk-analyzes' }, read,
          h('span', { class: 'atk-least' }, 'at least'), agentChip('least', { label: leastWords(), title: 'The lightest model and lowest effort Claude may pick when it analyzes. What you pick yourself can be anything. Click to change it' }, 'the least Claude may pick')),
        h('p', { id: 'atkWhy', class: 'note atk-why', role: 'status' }, why || also)), reviewList(p, adding ? here() : null), !adding && st.agent === 'least' ? leastList() : null);
    if (lock) for (const e of $$(':scope > *, .atk-go-row > *, .atk-analyzes > *', el)) if (!e.contains(read)) e.inert = true;
    return el;
  }

  /* the running attack: a row per task, its merge thread, the rounds waiting for you beside them, and more tasks to add */
  function runView(r, v) {
    const { p, a } = r, m = (v && v.merge) || {}, f = (v && v.finish) || {}, env = v && v.env;
    /* what a task needs shows on its row: why it stands there and its button under its title, its state on its tile */
    const canTune = (x, vt) => tuning() && !!vt && !x.merged && !x.let && !['merged', 'let', 'letting', 'failed', 'merging'].includes(vt.state) && !stopping(v);
    const rows = rowsOf(a).map(x => {
      const s = stateOf(p, a, x, v), vt = v && v.tasks.find(y => y.key === x.key), t = taskOf(p, x), src = m.current === x.key ? m : vt;
      const acts = [actBtn(x.key, s, src), s.notes ? notesBtn(p, a, x, v) : null, skipBtn(a, x.key, s, src), letBtn(x, s, v, vt)].filter(Boolean);
      return h('li', { class: 'atk-row t-' + s.tone, 'data-row': x.key },
        h('span', { class: 'atk-dot', 'aria-hidden': 'true' }),
        h('span', { class: 'atk-row-text' }, t ? h('button', { class: 'atk-row-title', type: 'button', dir: 'auto', 'data-key': 'r-' + t.id, title: 'Open this task', onclick: () => openTask(p, t) }, x.title)
          : h('span', { class: 'atk-row-title', dir: 'auto' }, x.title),
          h('span', { class: 'atk-row-under' }, h('span', { class: 'atk-branch', dir: 'ltr' }, x.branch), canTune(x, vt) ? runChip(x.key, vt, x.title) : null), canTune(x, vt) ? runList(p, r, x.key, vt, x.title) : null,
          s.why ? h('span', { class: 'atk-state-why', dir: 'auto' }, String(s.why)) : null, s.then ? h('span', { class: 'atk-state-why atk-state-then', dir: 'auto' }, s.then) : null, reviewLine(p, a, x), acts.length ? h('span', { class: 'atk-acts' }, acts) : null,
          sure === x.key && vt && !x.let && !x.merged ? sureEl(x.key, letWords(a, x, s, v), 'Let it go', src) : null),
        tileOf(x, s, env));
    });
    const since = 'Started ' + fmtStamp(a.at) + ', ' + took(Date.now() - a.at) + ' so far.';
    const stops = stopping(v);
    const into = stops ? ' ' + stopLine(v) : v && v.base ? (a.review ? ' A second Claude reviews each finished task, then it is tried with what is merged and merged into ' : ' Each finished task is tried with what is merged, then merged into ') + v.base + ', one at a time.' + (a.readFirst ? ' Each waits in your folder, not committed, until you have read it.' : '') : '';
    /* the last step: the full tests, then the push, with what it needs in its place too */
    const fs = v && v.state === 'finishing' ? finishState(v) : null;
    const fin = fs ? h('div', { class: 'atk-finish t-' + fs.tone, role: 'status' },
      h('p', null, fs.tone === 'work' ? 'Every task is merged: Claude runs the full tests, then pushes.' : fs.tone === 'out' ? 'Every task is merged, and you are out of usage. ' + fs.sub + '.'
        : (fs.tone === 'fail' ? 'Finishing stopped' : 'Finishing, waiting on you') + (fs.why ? ': ' + fs.why : '.')), actBtn('finish', fs, f), openIn(env, m.thread)) : null;
    const mergeLine = m.thread && !fs ? h('div', { class: 'atk-line atk-merge' }, h('b', null, 'Merge thread:'), ' ',
      m.state === 'taking' ? 'putting your folder back' : m.state === 'ready' ? 'waiting for you to read it' : m.state === 'merging' || (m.state === 'asks' && ownWait(m.thread)) ? 'merging' : m.state === 'asks' || m.state === 'stuck' ? 'waiting on you' : m.state === 'stopped' ? (m.back > Date.now() ? 'out of usage' : 'stopped')
        : 'waiting for the next task', openIn(env, m.thread), tuning() && !stopping(v) ? runChip('merge', m, 'the merges') : null, tuning() && !stopping(v) ? runList(p, r, 'merge', m, 'The merge conversation') : null) : null;
    /* the groups that start by themselves after this one (1.0.23), and a press to have them wait for you */
    const next = a.then && a.then.length && !stopping(v) ? h('p', { class: 'atk-line atk-next' }, h('b', null, 'Then by itself:'), ' ', h('span', { dir: 'auto' }, a.then[0].name + ' (' + plural(a.then[0].tasks.length, 'task', 'tasks') + ')'
      + (a.then.length > 1 ? ', and ' + countWord(a.then.length - 1) + ' more after it' : '')),
      h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'alone', title: 'The groups after this one wait for you to start them', onclick: async () => { if (await T3.tune(a.id, { do: 'alone' })) { delete a.then; changed(p, { touch: false }); draw(); } } }, 'Not by itself')) : null;
    const warn = blocked() ? h('p', { class: 'atk-blocked', role: 'status' }, blocked() + '.') : null;
    const side = roundsPanel(r, v);
    const folderLine = a.folder ? h('p', { class: 'atk-line atk-run-folder' }, h('b', null, 'Folder:'), ' ', folderEl(p, a.folder)) : null;
    const stopBtn = v && !stops && sure !== 'stop' && ['running', 'finishing'].includes(v.state) ? h('button', { class: 'btn btn-small btn-quiet atk-stop', type: 'button', 'data-key': 'stop',
      title: 'Ends the whole attack: what is merged stays, not pushed, and the rest keep their branches', onclick: () => ask('stop') }, 'Stop the attack') : null;
    const main = h('div', { class: 'atk-run-main' }, h('div', { class: 'atk-since-row' }, h('p', { class: 'atk-since', role: stops ? 'status' : null }, since + into), stopBtn),
      sure === 'stop' && v && !stops ? sureEl('stop', stopWords(a), 'Stop it', { state: v.state }) : null, folderLine, h('ol', { class: 'atk-rows' }, rows), mergeLine, fin, next);
    const finishing = stops || (v && v.state === 'finishing');
    return [warn, h('div', { class: 'atk-run' + (side ? ' with-side' : '') }, side, main),
      finishing ? null : h('div', { class: 'atk-add' }, tasksCol(p, true)), finishing ? null : footer(p, true)];
  }

  /* An attack stopping, in words: Claude stops, what it had begun in the building's folder is taken back, and it is over. */
  function stopLine(v) {
    const m = v.merge || {};
    if (v.stop && v.stop.why) return 'Stopping: ' + v.stop.why.replace(/\.?$/, '.');
    if (m.state === 'asks' && !ownWait(m.thread)) return 'Stopping, waiting on you: Claude asks something before it puts your folder back.';
    return m.state === 'taking' ? 'Stopping: Claude puts your folder back as it was before the merge.' : 'Stopping: Claude stops where it is.';
  }

  /* Unanswered wizard rounds (his description: "all rounds that needs answering will be on the side panel ... if you
     finish all the wizard rounds the side panel will close"): the rounds this attack waits on (roundPending). Since
     1.0.20 one with no answer yet has Go on without my answers, which first lists what Claude would take (G1); with the
     first answer in it is Done Answering (his note on row 2: "in the old way. as soon as I answer 1 question it becomes
     done answering"), and what is left open goes as Claude recommends. */
  function roundsPanel(r, v) {
    const { p, a } = r;
    if (stopping(v)) return null;
    const rows = inIt(a).filter(x => !x.merged).map(x => ({ x, t: taskOf(p, x) })).filter(({ x, t }) => roundPending(a, x, t, v)).map(({ t }) => {
      const rs = roundState(t), left = News.leftOf(t, rs), look = looking === t.id && !rs.answered;
      return h('li', { class: 'atk-round' },
        h('span', { class: 'atk-round-head' }, hatEl(t, 14), h('span', { class: 'atk-round-title', dir: 'auto' }, t.round.title)),
        h('button', { class: 'atk-round-task', type: 'button', dir: 'auto', 'data-key': 'rt-' + t.id, title: 'Open this task', onclick: () => openTask(p, t) }, t.text),
        h('span', { class: 'atk-round-state' }, roundWords(rs)),
        look ? lookEl(p, t, rs) : h('span', { class: 'atk-round-acts' },
          h('button', { class: 'btn btn-small', type: 'button', 'data-key': 'w-' + t.id, title: rs.done ? 'Opens it in your wizard' : 'Answers it in your wizard',
            onclick: () => Rounds.wizard(p, t) }, h('span', { class: 'hat ' + (rs.done ? 'hat-done' : 'hat-open'), 'aria-hidden': 'true', html: hatSvg(12) }), rs.done ? 'Open in wizard' : 'Wizard it'),
          rs.answered ? h('button', { class: 'btn btn-small atk-done', type: 'button', 'data-key': 'd-' + t.id, title: 'Sends “done” to Claude in its T3 thread, so it goes on with your answers' + (left.open ? '. ' + left.tip : ''),
            onclick: () => { if (News.doneAnswering(p, t)) draw(); } }, 'Done Answering')
            : h('button', { class: 'btn btn-small btn-quiet atk-without', type: 'button', 'data-key': 'g-' + t.id, title: 'Shows what Claude would go with, before anything is sent',
              onclick: () => { looking = t.id; draw(); focusIn('[data-key="y-' + CSS.escape(t.id) + '"]'); } }, 'Go on without my answers')),
        rs.answered && left.open ? h('span', { class: 'atk-round-left' }, left.say) : null);
    });
    if (!rows.length) return null;
    return h('aside', { class: 'atk-side', 'aria-label': 'Unanswered wizard rounds' }, h('h3', { class: 'atk-h' }, 'Unanswered wizard rounds'), h('ul', { class: 'atk-round-list' }, rows));
  }
  /* What Claude would go with, question by question, before it goes on without your answers (G1). */
  function lookEl(p, t, rs) {
    const picks = roundPicks(t);
    const back = () => { looking = ''; draw(); focusIn('[data-key="g-' + CSS.escape(t.id) + '"]'); };
    return h('div', { class: 'atk-look', onkeydown: e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); back(); } } },
      h('p', { class: 'atk-look-h' }, picks.length ? 'Claude would go with:' : 'A brainstorm recommends no answers: Claude would think it through itself.'),
      picks.length ? h('ol', { 'data-scroll': 'look' }, picks.map(x => h('li', null, h('span', { class: 'q', dir: 'auto' }, x.q),
        h('span', { class: 'a' + (x.pick ? '' : ' own'), dir: 'auto' }, x.pick || 'Claude thinks this one through itself')))) : null,
      h('span', { class: 'atk-round-acts' },
        h('button', { class: 'btn btn-small atk-done', type: 'button', 'data-key': 'y-' + t.id, title: 'Tells Claude, in its T3 thread, to go on with these',
          onclick: () => { if (News.withoutAnswers(p, t)) { looking = ''; draw(); } } }, picks.length ? 'Go on with these' : 'Go on'),
        h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'z-' + t.id, title: 'The round keeps waiting for you', onclick: back }, 'Not yet')));
  }
  const focusIn = sel => { const b = $(sel, view()); if (b) b.focus({ preventScroll: true }); return !!b; };

  /* Past attacks (C1), newest first, every building's */
  function pastView() {
    const now = new Set(tabs().map(x => x.a.id)), past = overs().filter(x => !now.has(x.a.id)).sort((x, y) => y.a.at - x.a.at);      // one with a tile is not past yet
    if (!past.length) return null;
    return h('section', { class: 'atk-past', 'aria-label': 'Past attacks' }, h('h3', { class: 'atk-h' }, 'Past attacks'),
      h('ul', { class: 'atk-past-list' }, past.map(({ p, a }) => pastItem(p, a))));
  }
  function pastItem(p, a) {
    const done = rowsOf(a).filter(x => x.merged), left = rowsOf(a).filter(x => !x.merged);
    const work = x => { const t = taskOf(p, x); return !!(t && t.left && t.left.branch === x.branch && leftWork(t)); };
    return h('li', { class: 'atk-past-item' },
      h('p', { class: 'atk-past-head' }, h('b', null, p.name), ', ' + fmtStamp(a.at) + ', took ' + took(a.end - a.at) + '. '
        + plural(done.length, 'task', 'tasks') + ' finished' + (left.length ? ', ' + left.length + ' not' : '') + (a.stopped ? ', stopped' : '') + (done.length ? (a.pushed ? ', pushed.' : ', not pushed.') : '.')
        + (a.dirty ? ' Your folder was left with ' + plural(a.dirty, 'change', 'changes') + ' of the merge it stopped in.' : '')),
      reviewsOf(a).length ? h('p', { class: 'atk-reviewed' }, reviewSaid(reviewsOf(a)), readIt(p, a, '')) : null,
      h('ul', { class: 'atk-past-tasks' }, [...done.map(x => h('li', { class: 'atk-past-done', dir: 'auto' }, x.title + (x.version ? ', ' + x.version : ''))),
        ...left.map(x => h('li', { class: 'atk-past-left', dir: 'auto' }, x.title + (x.let ? ': let go' + (work(x) ? ', its work waits on a branch' : '') : ': not finished')))]));
  }

  /* The side bar's button (Attack System, Round 1, C2: at the side bar's top, after + New project and + Task): it opens
     the panel, brings it to the front, or closes it, as All tasks' does */
  function init() {
    const b = $('#btnAttack');
    if (!b) return;
    $('#attackIcon').innerHTML = iconSvg('attack', 16);
    b.setAttribute('aria-expanded', 'false');
    if (!readSeen()) keepSeen({ upTo: Math.max(0, ...overs().map(x => x.a.end)), ids: [] });      // attacks over before this computer kept any are not news
    paintButton();
    b.addEventListener('click', () => toggle());
    view().addEventListener('keydown', e => { if (/^Arrow/.test(e.key)) e.stopPropagation(); });   // the map's arrow keys would move the map
  }

  return { init, open, openOn, close, toggle, isOpen, shown, refresh, backFrom, askLefts, openReview, reviewOf, fromWatch, live, runningOn, cardButton, has, sendRead, takeGroups, dropGroups, quietTry, crewMood, pacing, company, waveAt: () => waveAt, paintButton,
    _test: { lock: p => lockOf(p), picked: () => [...st.picked], told: p => analysisText(p, toRead(p)), starting: () => starting.size, shows: () => cur, show, pick: (pid, ids) => { const at = runOf(getProject(pid)); turnTo(at ? at.a.id : 'new'); st.pid = pid; st.picked = new Set(ids); if (shown()) draw(); } } };
})();
