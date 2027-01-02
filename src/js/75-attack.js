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
   pushes. A round waiting for you is on its task's own row. A finished attack stays in Past attacks.
   What an attack is doing now comes from the watcher (T3.watchedAttacks()); the city keeps only its record, on its
   building (p.attacks, read by readAttacks in 20-model.js), so it travels with the city.
   Since 1.0.20 (his task "Move a running attack along from inside the city"; Moving an Attack Along, Round 1) a task's
   row says what it needs and moves it along in its place, no section of its own (his note: "The old UI was much
   simpler ... what I want is to show the things needed on the tasks themselves"): where it stands is a tile that opens
   its conversation, with how many questions wait there; Carry on on one that stopped; Merge it now on a merge that got
   stuck, which also goes again by itself once the folder is clean.
   Attack UX: Intention, Round 1: a round is on its task's tile, its count beside its name, with the wizard's hat and Done;
   answered whole it goes on by itself a minute after the last change, unless Wait is pressed. What needs you comes first,
   and the full tests and the push are the last row from the start.
   Since 1.0.21 (his task "Let go of a task in a running attack, or stop the whole attack") a task can be let go of on
   its row, so the rest merge and get pushed without it, and Stop the attack ends all of it, both only when he says so;
   each asks first, in its place, saying what comes of it. What is merged stays, what is not keeps its branch; its task
   says so until an attack goes on from there (t.left, leftWork in 20-model.js). One ticked off while it waits is let go of
   by the watcher when its branch is empty; with work there its row says so, with Let go in view (offState).
   A finished task goes in line as it is, and its merge joins it with what is merged (his task "Analyze whether an attack
   should try tasks before they merge"; Trying Before the Merge, Round 1, A1: "At its merge", A1a: "Never"). Only two tasks
   that want opposite things wait on you: the merge found them, the task stepped aside and the next one merges, and its row
   says what they disagree about and whether Claude can settle it. From 1.0.22 to 1.2.16 each finished task was tried first,
   in its own copy (his task "Try each finished task early with what is already merged").
   Since 1.0.23 (his task "Analyze an attack's tasks before it starts, and suggest what goes together") Analyze, beside
   Attack, has Claude read the tasks together in T3, by what they are and not by the files they change; it sends back
   waves to build in order, each saying why it needs the one before it, which show in the panel in the milestones' place and
   change nothing else in the project. Each task runs on a model and effort of its own, and so do the merges, picked by
   that analysis or by hand on the row, before an attack and while it runs.
   Since his task "Turn the attack's groups into waves I can create and change" (Attack Waves, Round 1) the waves are his
   too: a task is dragged from one to another, or to New wave, with no analysis first. The button says how many waves it
   runs, and never starts them all at once: one attack goes through them in order, each merged, tested and pushed as an
   attack is, and after each it waits for Start wave 2 (A1), unless Auto start waves is ticked (C1). It shows all its waves
   (A2), and one can be changed until it starts (A3).
   Since his task "I want to be able to add to working wave" the wave at work takes a task too: one dragged onto it, from a
   wave to come or from Add more, asks first and then starts in it.
   Since his task "Make the attacks always waves" every attack is one of waves: tasks ticked with no wave start at once, as
   wave 1, so a wave is added after it whenever he likes, and one ticked in no wave starts with the first. In Add more of
   its tasks, Analyze has Claude read what is added with what the attack builds: only those rows are locked, under the
   blue scan of 75-scanning.js, and what it sends goes into the waves to come. A leader's own attack on its branch has none.
   Since 1.0.24 (his task "Add Extra review to an attack") Extra review, beside Attack, has a second Claude that never saw the
   work review the finished tasks and try them out while the others still build. What is critical is fixed before the task
   merges, once; the rest comes to you to answer. All of it that you see is in 75-reviews.js; here are its records and what the
   watcher is told.
   Since 1.0.25 (his task "Run several attacks at once, each on its own building"; Several Attacks at Once, Round 1)
   several run at once, never two on one building or in one folder, each with its own merges, tests and push. The panel
   shows one at a time (A1): a tile for each across its top, with how many of its tasks need you and a red mark (A2: "How
   many, on each attack"), and New attack, where you pick as before. One that is over keeps its tile, with a tick, until
   you press its x (Extra Review, Round 2, part 8). The button adds them together, and an attacked building's status card has a button that opens its attack.
   While Claude reads a building's tasks it is locked in the panel (his task "Analyze Lock state while analysing"; Analyze
   Lock, Round 1): only Cancel can be pressed there, and its list is a case board (75-analyzing.js) until the waves come.
   Since 1.0.14 (his task "Attack : enhance the experience": "the attack button show status, it becomes active when the
   attack is active. the panel will show the leader. make it more alive"; Attack Experience, Rounds 1 and 2) the button
   wears the attack while it runs, the building's leader stands at the panel's top, and the end throws a street party.
   Attack UX: Methodical, Round 1, the second of three passes over all of it: the leader's box holds how long the attack
   has run, Auto start waves and Stop; every tile says for how long its task has stood so, Claude's latest words one
   pointing away; the wave at work says how many of its tasks are merged; with T3 closed the leader says nothing moves, and
   the rows what they wait for. One that is over keeps its rows, and a past one is a line that opens to them. A folder with
   files not committed can be attacked: they stay as they are.
   Attack UX: Creative, Round 1, A3 (his task "Show an attack as a wall of pictures, one for each task"): while it runs the
   attack shows as its list or as a wall of cards, three in a row, a switch in the leader's box going between them. A card
   has the last picture its task's Claude looked at while checking its own work, so one that goes the wrong way is seen
   while there is time to say so; pressed it is large, with the ones before it. With none yet, its round, or what Claude
   said last.
   The One-Click Attack, Rounds 1 and 2 (his task "The one-click-attack"): an attack a building's leader makes by itself, on a
   branch of its own that comes back to you. What is its own, and what its rows and its leader say, is in 75-oneclick.js; here
   it is sent and kept as the others are (one on its record: normal or rushed). Every attack that is over has a report
   (75-report.js). */
const Attack = (() => {
  let clock = 0;
  /* the building picked, the tasks picked in it, No folder ready opened, listed by milestone (true), by waves (false) or
     by waves once there are any (null), the waves folded, and the row whose model is being picked (a task's id, merge, or
     a running row's key) */
  const st = { pid: '', picked: new Set(), grey: false, byMs: null, folds: new Set(), agent: '' };
  const SEEN_KEY = 'nullovation-city:attackSeen';          // the attacks over that you have looked at, on this computer (the button's tick, and a tile's)
  const TITLE = "Attack: work on many of a building's tasks at once, in T3";
  const PICK_MAX = 20;                                     // the most tasks one ask starts, so the most in a wave (ATTACK_TASKS in the helper)
  const MOVE_MS = 20000;                                   // how long a press of Carry on or Merge it now waits for the watcher
  let waveAt = 0;                                          // when a task last merged with the panel in view: the leader stops to wave
  let looking = '';                                        // the task whose Done was pressed with questions open: its leader asks whether that is ok
  const opened = new Set();                                // what is open in the panel: about (its ?), extra (the ? on Extra review), add (more of its tasks), loose (In no wave), past:<id> (a past attack)
  let sure = '';                                           // the task's key, or stop, that asks whether you mean it (1.0.21)
  const inOne = (id, key) => id + '/' + key;               // a row's key, in its run: finish, stop, merge and review are in every one (1.0.25)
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
  /* An attack in waves goes through them one at a time: to the T3 watcher each is an attack of its own, a run, with its own
     merges, tests and push. So what the watcher says, and what is asked of it, goes by the run at work. */
  const waveNow = a => (a.waves || []).filter(w => w.at).pop() || null;             // the one started last
  const laterOf = a => (a.waves || []).filter(w => !w.at);                          // those not started
  const between = a => !!a && !a.end && !!(waveNow(a) || {}).end;                   // one is done, and the next waits for you
  const runId = a => (waveNow(a) || a).id;
  const watchedRun = id => T3.attacksSaid().find(x => x.id === id) || null;         // its last word, the watcher away or not: stalled() says when nothing moves
  const viewOf = a => (a && !between(a) ? watchedRun(runId(a)) : null);
  const taskOf = (p, x) => (p && x ? p.todos.find(t => t.id === x.id) || null : null);
  /* ---------- I'm leaving, told to one attack's own leader (his task "Tell an attack's leader I'm leaving, so it goes on
     without me"; Attack UX: Creative, Round 1, as redrawn: "I am leaving is something you tell the leader, so you can leave
     one attack and leave the other") ----------
     The T3 watcher keeps it on the run at work and carries it to the waves that start by themselves (away: { at, back, said,
     waits }), so it works with the city closed: while you are away it answers what Claude asks there with what Claude
     recommends, a minute after you left and a minute after it came (leaderAt on what it will answer), and what it answered
     holds the push until Push it. Pressed here, it is said at once until the watcher's next word. */
  const leftAt = new Map();                                  // run id -> { on, at }: told here a moment ago
  const awayOf = a => { const v = a && !a.end ? watchedRun(runId(a)) : null; return (v && v.away) || null; };
  function toldTo(a) {
    if (!a || a.end || between(a) || OneClick.waits(a)) return false;
    const mine = leftAt.get(runId(a)), w = awayOf(a);
    if (mine && Date.now() - mine.at < MOVE_MS) return mine.on;
    return !!w && w.at > (w.back || 0);
  }
  /* what was answered for you in an attack, its waves that are done too, the oldest first */
  const saidTo = a => (a.waves ? a.waves.filter(w => w.at).map(w => w.id) : [a.id]).flatMap(id => ((watchedRun(id) || {}).away || {}).said || []).filter(e => e && typeof e.at === 'number').sort((x, y) => x.at - y.at);
  /* A leader in a sentence: its first name, or its title with its last (Ahmed, General Bell). */
  const leadName = sp => { const w = String(sp.name).split(' '); return w.length > 1 && /^(General|Chef|Professor|Dame|Sir|Captain|Doctor|Ambassador)$/.test(w[0]) ? w[0] + ' ' + w[w.length - 1] : w[0]; };
  const canTell = (r, v) => !!r && !r.a.end && !between(r.a) && !stalled(r.a) && !!v && ['running', 'finishing'].includes(v.state) && !stopping(v);
  async function tell(r, on) {
    const id = runId(r.a), sp = News.speakerOf(r.p);
    if (!r || !(await T3.tune(id, { do: on ? 'leave' : 'back' }))) return;
    leftAt.set(id, { on, at: Date.now() });
    refresh();
    if (shown() && cur === r.a.id) focusIn('[data-key="tell"]');
    else toast(on ? leadName(sp) + ' has the attack on ' + r.p.name + ' from here: what Claude asks there gets what it recommends, until you\u2019re back.' : 'The attack on ' + r.p.name + ' waits for you again.', '', [],
      { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(r.p) : null });
  }
  /* What its leader answers for you in a moment, by the watcher's word: it asks nothing of you, and says when it goes on. */
  function ledBy(r, s, src) {
    if (!src || !src.leaderAt || s.tone !== 'ask' || !toldTo(r.a)) return s;
    return { word: leadName(News.speakerOf(r.p)) + ' answers it', goesAt: src.leaderAt, tone: 'work', icon: s.icon, why: s.why, thread: s.thread };
  }
  /* Why nothing of a running attack moves, or '' (Attack UX: Methodical, Round 1, 7): T3 is closed, or the T3 watcher on
     this PC stopped. Only for an attack this PC runs: one that runs on another is no matter of its T3. */
  function stalled(a) {
    if (!a || a.end || between(a) || T3.why() || !T3.attacksSaid().some(x => x.id === runId(a))) return '';
    return restsNow();
  }
  const restsNow = () => (T3.closed() ? 'closed' : T3.stopped() ? 'stopped' : '');
  /* A record's tasks as they show: one let go of and taken up again in the same attack is there once, as it is now. */
  const rowsOf = a => a.tasks.filter(x => !(x.let && a.tasks.some(y => y !== x && y.id === x.id && (!y.let || y.let > x.let))));
  const inIt = a => a.tasks.filter(x => !x.let);                                    // those not let go of (1.0.21)
  const nowIn = a => inIt(a).filter(x => !a.waves || x.w === runId(a));             // of the wave at work, or all of them with no waves
  /* the tasks of a wave to come that are still open, and how many tasks the attack has, those to come too (A2: 2/11) */
  const waveTasks = (p, w) => w.tasks.map(x => taskOf(p, x)).filter(t => t && isOpenTask(t));
  const sizeOf = ({ p, a }) => (a.one ? OneClick.count(a) : inIt(a).length) + laterOf(a).reduce((n, w) => n + waveTasks(p, w).length, 0);
  /* the attack a message waits for (76-later.js): its folder, and whether waves are left that only you start */
  const holds = p => { const r = runOf(p); return r ? { folder: r.a.folder, hand: !r.a.auto && laterOf(r.a).some(w => waveTasks(r.p, w).length) } : null; };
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
    if (['reviewing', 'fixing', 'clash', 'done', 'merging', 'merged'].includes(vt.state)) return false;
    if (!(vt.went && (t.round.at || 0) < vt.went)) return true;
    return (vt.state === 'idle' || vt.state === 'round') && !roundState(t).done;
  }

  /* The watcher moved on: each attack's record with it, and the panel drawn again while open. */
  function fromWatch() {
    const fresh = [];
    let leftNow = fromBranches(), over = false;
    takeRuns();
    Reviews.fromWatch();                                         // first, so a wave that is done has its last review as it is told
    for (const r of live()) {
      const got = keepUp(r);
      putHeld(r);                                                // turned off in another tab, or the next wave waits for him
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
    AttackReport.tend();
    if (over && live().length) fromWatch();                      // the next wave started by itself: read at once, since a city opened late finds several
  }
  /* The attacks a building's leader made by itself (Take it from here, 75-oneclick.js). While it reads, the building is locked
     as for an analysis and the attack is on no record; once the watcher starts the tasks it took, it is one like the others.
     With nothing to take, or cancelled, nothing is left of it but why. One whose building lost track of it, as after a backup
     brought back, is found by its folder. */
  const buildingOf = id => DB.projects.find(p => recordsOf(p).some(a => attackRun(a, id)) || ((planOf(p).asked || {}).one || {}).id === id) || null;
  function takeRuns() {
    for (const v of T3.attacksSaid()) {
      if (!v.one || !ONE_KINDS.includes(v.one.kind) || DB.projects.some(p => recordsOf(p).some(a => a.id === v.id))) continue;
      const p = buildingOf(v.id) || (v.state === 'finished' ? null : DB.projects.find(y => y.name === v.project && !runningOn(y) && pathKey(OpenInClaude.folderFor(y)) === pathKey(v.folder))), at = v.started || Date.now();
      if (!p) continue;
      const q = planOf(p).asked, mine = !!q && !!q.one && q.one.id === v.id, seen = inView(p.id);
      if (v.state === 'reading') {
        if (!mine && !sending.has(p.id) && planOf(p).off !== v.id) setPlan(p, x => { const ids = OneClick.reads(p, v.one.kind); x.asked = { at, began: at, n: ids.length, tasks: ids, thread: (v.merge || {}).thread || '', env: v.env || '', one: { id: v.id, kind: v.one.kind } }; });
        continue;
      }
      if (mine) setPlan(p, x => { delete x.asked; });
      if (seen) { if (v.tasks.length) Analyzing.drop(); else Analyzing.over('lift'); showed = ''; }
      if (!v.tasks.length) {
        if (v.none) { News.add(p, 'nothing', { why: endStop(v.none) }, { ref: { attack: v.id }, key: 'nothing:' + v.id }); sayAfter(p, 'Nothing starts. ' + endStop(v.none)); }
        continue;
      }
      const byKey = new Map(p.todos.map(t => [keyOf(t, new Set()), t]));
      const tasks = v.tasks.map(y => { const t = byKey.get(y.key); return { id: t ? t.id : y.key, key: y.key, title: (t ? t.text : String(y.title || 'A task')).slice(0, 200), branch: String(y.branch || '').slice(0, 80), ...(t ? joinedAs(t, at) : {}), soon: true }; });
      p.attacks = [...recordsOf(p), { id: v.id, at, folder: v.folder, base: String(v.base || 'main').slice(0, 80), one: v.one.kind, branch: String(v.one.branch || '').slice(0, 80), tasks }];
      keepLast(p);
      if (seen) { cur = lastAt = v.id; picking = false; st.folds.clear(); st.picked.clear(); st.agent = ''; kept.delete('new'); }
      else if (v.state === 'running') toast('I took ' + (tasks.length === 1 ? 'one task. It\u2019s' : countWord(tasks.length) + ' tasks. They\u2019re') + ' at work now.', '', [{ label: 'Open the attack', run: () => open(p) }], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null });
      changed(p, { touch: false });
    }
    for (const p of DB.projects) if ((planOf(p).asked || {}).one && reading(p).over) {       // the watcher has no such attack: nothing came of it
      if (inView(p.id)) { sayAfter(p, 'Claude stopped without an answer. Nothing here changed.'); Analyzing.over('lift'); showed = ''; }
      setPlan(p, x => { delete x.asked; });
    }
  }
  /* The latest ones stay; the pictures of the reviews of one that goes, go with it (his yes, Extra Review, Round 2, part 11). */
  function keepLast(p) { Reviews.dropPictures(p.attacks.slice(0, -ATTACKS_MAX)); p.attacks = p.attacks.slice(-ATTACKS_MAX); }
  /* A task that landed in the building's own branch: nothing of it waits on a branch, and no wave to come has it. */
  function landed(p, x) {
    const t = taskOf(p, x), had = !!(t && t.left);
    if (had) delete t.left;
    unplan(p, x.id);
    return had;
  }
  /* One attack's record, by the watcher's last word on it: a task merged keeps its version, an attack finished its end. An
     attack the watcher no longer knows, asked of the helper long ago, ended without a word: it ends here too. */
  function keepUp(r) {
    const v = viewOf(r.a), fresh = [];
    let moved = false, left = false, next = '', came = false;
    if (v) {
      if (v.state === 'running' && !!v.then !== !!r.a.auto && laterOf(r.a).some(w => waveTasks(r.p, w).length) && Date.now() - Math.max(autoAt.get(v.id) || 0, waveNow(r.a).at) > MOVE_MS) { if (v.then) r.a.auto = true; else delete r.a.auto; moved = true; }        // turned on or off in another tab
      saidModels(r, v);
      if (reviewing() && v.state === 'running' && !!v.review !== !!r.a.review && Date.now() - (boxAt.get(v.id) || 0) > MOVE_MS) { if (v.review) r.a.review = true; else delete r.a.review; moved = true; }
      if (readsFirst() && v.state === 'running' && !!v.readFirst !== !!r.a.readFirst && Date.now() - (firstAt.get(v.id) || 0) > MOVE_MS) { if (v.readFirst) r.a.readFirst = true; else delete r.a.readFirst; moved = true; }
      for (const vt of v.tasks) {
        const x = r.a.tasks.find(y => y.key === vt.key);
        if (x && x.soon && vt.thread && v.env) {                 // one of a wave that started by itself keeps its thread, as a send's does
          const t = taskOf(r.p, x), on = vt.on || {};
          if (vt.branch) x.branch = String(vt.branch).slice(0, 80);
          delete x.soon; moved = true;
          if (t) T3.keepThread({ pid: r.p.id, tid: t.id }, { thread: vt.thread, env: v.env }, { agent: T3.agentFor(on.model) || 'default', effort: on.effort || '', ultracode: !!on.ultracode, repick: !!on.model, kind: vt.kind, title: (vt.kind === 'think' ? 'Think: ' : '') + x.title });
        }
        if (x && Reviews.newer(x.review, vt.review)) { x.review = Reviews.taken(x.review, vt.review, v.env); moved = left = true; }       // its review is in, or what it found is fixed
        if (x && vt.commit && x.commit !== vt.commit) { x.commit = vt.commit; moved = true; }       // what it merged as, for a review asked for later
        if (x && vt.report && JSON.stringify(readReport(vt).report) !== JSON.stringify(x.report)) { Object.assign(x, readReport(vt)); moved = true; }       // what its Claude says of it, for the report
        const led = x && v.away && (v.away.said || []).find(e => e.kind === 'round' && e.key === vt.key), lt = led && taskOf(r.p, x);       // its leader answered its round for him: its own hat, and it closes
        if (led && safeRoundFile(led.round) && x.led !== led.round) { x.led = led.round; moved = true; }
        if (lt && lt.round && lt.round.file === led.round && !lt.round.led && (lt.round.at || 0) < led.at && !roundState(lt).answered && vt.state !== 'round') { Rounds.mark(r.p, lt, true, true, true); News.closeRound(r.p, lt); moved = true; }
        const mine = x && !led && vt.state === 'round' && taskOf(r.p, x);        // Claude said it is his after all: it waits for him again
        if (mine && mine.round && mine.round.led && mine.round.file === vt.round) { Rounds.unmark(r.p, mine.round); moved = true; }
        const rt = x && vt.told && taskOf(r.p, x);               // a minute after his last answer the watcher told Claude: the round closes here too (A1)
        if (rt && rt.round && rt.round.file === vt.round && (rt.round.at || 0) < vt.told && !News.roundDone(rt)) {
          News.closeRound(r.p, rt);
          if (Date.now() - vt.told < 2 * 60e3) toast('Claude goes on with your answers to ' + rt.round.title + '.', '', [], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(r.p) : null });
        }
        if (x && vt.state === 'merged' && !x.merged) {
          x.merged = vt.mergedAt || Date.now(); if (vt.version) x.version = String(vt.version).slice(0, 30); moved = true; fresh.push(x);
          if (!r.a.one && landed(r.p, x)) left = true;
        }
        if (x && vt.state === 'let' && !x.let) {
          x.let = vt.letAt || Date.now();
          if (vt.out) { x.out = true; delete x.merged; }          // taken off the branch of an attack that came back
          else if (vt.stays) x.stays = { as: String(vt.stays).slice(0, 20), ...(vt.why ? { why: String(vt.why).slice(0, 300) } : {}) };
          keepLeft(r, v, x, vt); moved = left = true;
        }
        /* An answered round the attack has no more use for closes in its conversation too, as on its tile (his task "Fix an
           answered wizard round that can't be dismissed in the leader's conversation"): there Done Answering hides while
           Claude works and Later is not offered in an attack, so it had no way out. Its answers went in the task's copy,
           or Claude has been at it since; one that rests keeps Done Answering. */
        const ans = x && !x.let && taskOf(r.p, x);
        if (ans && ans.round && !News.roundDone(ans) && roundState(ans).done && !roundPending(r.a, x, ans, v)
          && (!roundCame(r.a, x, ans) || !['round', 'waiting', 'idle', 'stopped'].includes(vt.state))) News.settleRound(r.p, ans);
      }
      if (!r.a.one && Reviews.keepUp(r, v)) moved = true;
      if (r.a.one && v.state === 'back') {
        const one = v.one || {};
        if (!r.a.back) { r.a.back = one.backAt || Date.now(); if (v.stopped) r.a.stopped = true; moved = came = true; }
        if (!!one.untested !== !!r.a.untested) { if (one.untested) r.a.untested = true; else delete r.a.untested; moved = true; }
      }
      if (v.state === 'finished' && !starting.has(v.id)) {       // not while tasks are being added to it: they open it again (1.0.25)
        const w = waveNow(r.a);
        if (w) { w.end = v.ended || Date.now(); if (v.pushed) for (const y of r.a.waves) if (y === w || y.end) y.pushed = true; }       // a push takes the waves before it along: one whose push waited for him
        keepTracks(r.a, v);
        if (v.dirty > 0) r.a.dirty = v.dirty;
        next = v.stopped ? null : nextWave(r, v);
        if (!next) endIt(r, v.ended || Date.now(), v);
        if (r.a.one) { if (r.a.kept) for (const x of OneClick.inOf(r.a)) if (landed(r.p, x)) left = true; OneClick.settle(r.p, r.a, v); }
        moved = true;
      }
    } else if (!between(r.a) && T3.attacking() && !starting.has(runId(r.a)) && Date.now() - (waveNow(r.a) || r.a).at > 5 * 60e3) { endIt(r, Date.now()); moved = true; }
    if (moved) changed(r.p, { touch: false });
    if (came) { News.add(r.p, 'back', { what: OneClick.backWords(r.a) }, { ref: { attack: r.a.id }, key: 'back:' + r.a.id }); LeaderVoice.call('done', r.p); }
    if (r.a.one && v && v.state === 'back') OneClick.tend(r, v);
    if (next || (moved && r.a.end)) {
      /* pushed: its building's rocket, with the newest version its tasks or its last commit name */
      const id = v ? v.id : r.a.id, w = (r.a.waves || []).find(y => y.id === id);
      if ((w || r.a).pushed && typeof Rocket !== 'undefined') Rocket.push(r.p, { id: 'attack:' + id, versions: [...r.a.tasks.filter(x => x.merged && (!w || x.w === id)).map(x => x.version), v && Rocket.versionOf(v.last)] });
      for (const m of [moving, tuned]) for (const k of [...m.keys()]) if (k.startsWith(inOne(id, ''))) m.delete(k);     // nothing pressed in it carries on to the next
      for (const m of [boxAt, firstAt, autoAt]) m.delete(id);
      if (cur === r.a.id) sure = st.agent = '';                 // drawn next, it is looked at
      if (v) Reviews.tellWave(r.p, r.a, v.id);
      if (next) toast(next, '', between(r.a) && !shown() ? { label: 'Open it', run: () => open(r.p) } : [], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(r.p) : null });
      else ended(r);
    }
    return { left, fresh, over: !!r.a.end || !!next };
  }
  /* What its tasks were at over its hours stays on the record, for Past attacks: the watcher forgets it after two weeks. */
  function keepTracks(a, v) {
    for (const vt of v.tasks) { const x = a.tasks.find(y => y.key === vt.key); if (x) Object.assign(x, readTrack(vt)); }
    Object.assign(waveNow(a) || a, readTrack(v.finish));
    if (v.base && a.tasks.some(x => x.track)) a.base = String(v.base).slice(0, 80);
  }
  /* The attack over, on its record: pushed when all it merged is; and the waves that never started are back among the
     building's. v: the watcher's word on its last run. */
  function endIt({ p, a }, at, v = null) {
    a.end = at; a.tab = true;                                  // its tile stays until you put it away (Extra Review, Round 2, part 8)
    if (v && v.stopped) a.stopped = true;
    if (a.one && v) { if (v.kept) a.kept = true; else if (v.thrown) a.thrown = true; }
    if (a.waves ? a.tasks.some(x => x.merged) && !unpushed(a).length : v && v.pushed) a.pushed = true;
    loosen(p, a);
    if (laterOf(a).length) { backToPlan(p, laterOf(a)); a.waves = a.waves.filter(w => w.at); }
    delete a.auto;
  }
  /* What is left of a wave that was attacked, only tasks you let go of, is no wave any more: they go to In no wave (Attack
     UX: Methodical, Round 1, 18). An attack you stopped lets go of the wave at work as a whole: that one stays, to attack
     again. named: an attack over before this was so, whose wave the building still has by the same name. */
  function loosen(p, a, named = false) {
    const last = a.stopped ? runId(a) : '', gone = new Map(rowsOf(a).filter(x => x.let && (!last || (x.w && x.w !== last))).map(x => [x.id, x]));
    const left = w => w.tasks.length > 0 && w.tasks.every(y => gone.has(y.id) && (!named || (w.name && ((a.waves || []).find(z => z.id === gone.get(y.id).w) || {}).name === w.name)));
    if (gone.size && (planOf(p).waves || []).some(left)) setPlan(p, x => { x.waves = x.waves.filter(w => !left(w)); });
  }
  const unpushed = a => a.tasks.filter(x => x.merged && !(a.waves ? (a.waves.find(w => w.id === x.w) || {}).pushed : a.pushed));
  /* An attack that is over: said, and its street party, as a finished milestone's, the reports' holder saying it (L3, party;
     Round 2, M1: none with nothing merged); none for one he stopped. Its reviews are told after each wave (Reviews.tellWave). */
  function ended(r) {
    toast(overWords(r.p, r.a), '', AttackReport.has(r.a) ? { label: 'Read the report', run: () => AttackReport.open(r.p, r.a) } : [], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(r.p) : null });
    if (r.a.one && !r.a.kept && !r.a.thrown) News.add(r.p, 'back_none', { what: OneClick.noneSaid(r.a) }, { ref: { attack: r.a.id }, key: 'back:' + r.a.id });
    if (typeof Celebrate !== 'undefined' && (r.a.one ? r.a.kept : !r.a.stopped)) Celebrate.attackParty(r.p, r.a);
  }

  /* A wave is done, merged, tested and pushed as an attack is, and there is another: with Auto start waves the watcher
     started it already, or says why it did not; else it waits for Start wave 2 (A1). Returns what to say of it, '' with
     none left. */
  function nextWave({ p, a }, v) {
    const left = laterOf(a).filter(w => waveTasks(p, w).length || watchedRun(w.id)), w = waveNow(a), nx = left[0];     // one whose tasks were ticked off since goes, unless the watcher started it
    if (!nx) return '';
    a.waves = [...a.waves.filter(y => y.at), ...left];
    const n = nowIn(a).filter(x => x.merged).length, nv = watchedRun(nx.id);
    const said = 'Wave ' + w.n + ' of the attack on ' + p.name + ' is done: ' + plural(n, 'task', 'tasks') + ' merged' + (w.pushed ? ' and pushed. ' : '. ');
    if (!nv) { if (a.auto && v.held) nx.why = String(v.held).slice(0, 300); return said + 'Start wave ' + nx.n + (nx.name ? ', ' + waveSaid(nx.name) : '') + ', when you are ready.'; }
    nx.at = nv.started || Date.now();
    /* its tasks as the watcher started them, a change that came too late for it left out */
    for (const t of nv.tasks) {
      const had = nx.tasks.find(y => y.key === t.key), it = had ? taskOf(p, had) : p.todos.find(y => keyOf(y, new Set()) === t.key);
      const x = had || (it && { id: it.id, key: t.key, title: it.text.slice(0, 200), branch: String(t.branch || '').slice(0, 80) });
      if (x) { takeOut(left, x.id); a.tasks.push({ ...x, ...(it ? joinedAs(it, nx.at) : {}), w: nx.id, soon: true }); }
    }
    delete nx.tasks; delete nx.why;
    return said + 'Wave ' + nx.n + ' started by itself' + (nx.name ? ': ' + waveSaid(nx.name) : '') + '.';
  }
  /* How a task stood as it joined, on its record. ra: the round already answered, whose answers go with it, so the attack
     never waits on it; mock: asked for one. at: when its wave started, for one that started by itself: the waves had it as
     it was when they were last told (Attack UX: Methodical, Round 1, 11). */
  function joinedAs(t, at = Infinity) {
    const r = t.round, had = r && roundState(t).done && (r.at || 0) < at;
    return { ra: had ? r.title.slice(0, 200) : '', mock: needsMock(t) || undefined };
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
    if (a.one) return OneClick.overWords(p, a);
    const rows = rowsOf(a), n = rows.filter(x => x.merged).length, k = rows.filter(x => x.let).length, here = unpushed(a).length, many = (a.waves || []).length;
    const kept = k ? ' ' + plural(k, 'task keeps its branch.', 'tasks keep their branches.') : '';
    const dirty = a.dirty ? ' Your folder still holds ' + plural(a.dirty, 'change', 'changes') + ' of the merge it stopped in.' : '';
    if (a.stopped) return 'The attack on ' + p.name + ' is stopped: ' + (n ? plural(n, 'task', 'tasks') + ' merged' + (!here ? ' and pushed.' : here < n ? ', ' + here + ' of them on this PC and not pushed.' : ', on this PC and not pushed.') : 'nothing was merged.') + kept + dirty;
    return 'The attack on ' + p.name + ' is over: ' + plural(n, 'task', 'tasks') + ' merged' + (many > 1 ? ' in ' + many + ' waves' : '') + (a.pushed ? ' and pushed.' : '.') + kept;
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
  /* The panel's tiles: every running attack, and one that is over until you put it away with its x (his words: "I can dismiss a
     done attack from the bar of tabs"). One over before that was so goes once you have looked at it. */
  function tabs() {
    const d = readSeen();
    return DB.projects.flatMap(p => recordsOf(p).filter(a => !a.end || a.id === cur || a.tab || !isSeen(a, d)).map(a => ({ p, a }))).sort((x, y) => x.a.at - y.a.at);
  }
  function putAway(p, a) {
    const at = tabs().findIndex(y => y.a.id === a.id);
    markSeen(a); delete a.tab; changed(p, { touch: false });
    const rest = tabs().filter(y => y.a.id !== a.id);
    if (cur === a.id) { show(rest.length ? rest[Math.min(at, rest.length - 1)].a.id : 'new'); return; }
    paintButton(); draw(); focusIn('[data-key="tile-' + CSS.escape(cur) + '"]');
  }
  /* What waits on you, in the rows' order: a task that asks (an OK, a question, your answers, handed back), one that
     stopped or a merge that got stuck, which wait for their button, and the last step when it does. With T3 closed, none:
     nothing you answer reaches Claude until it is open, which the tile and the leader say (Attack UX: Methodical, Round 1, 7,
     as drawn). With the T3 watcher stopped, that alone: nothing else would tell you. */
  function waitsOf(r, v) {
    if (!r) return [];
    if (between(r.a)) return [{ title: '', s: { tone: 'ask' } }];                 // the next wave waits for you to start it
    if (v && OneClick.waits(r.a)) { const s = OneClick.lastStep(r, v).s; return ['ask', 'fail'].includes(s.tone) ? [{ title: '', s }] : []; }       // its branch came back
    const still = stalled(r.a);
    if (still) return still === 'closed' ? [] : [{ title: '', s: { tone: 'ask' } }];
    if (v && v.state === 'stopping') { const m = v.merge || {}; return m.state === 'asks' && !ownWait(m.thread) ? [{ title: '', s: asksState(m.thread, m.why) }] : []; }
    const { p, a } = r, out = inIt(a).filter(x => !x.merged).map(x => ({ key: x.key, title: x.title, s: stateOf(p, a, x, v) }));
    if (v && v.state === 'finishing') out.push({ title: '', s: finishState(v) });
    const need = out.filter(o => o.s.tone === 'ask' || o.s.act), had = new Set(need.map(o => o.key));
    /* a review that stands still: of everything together, on the last step's row, or one asked for by hand */
    for (const l of v ? Reviews.stuckIn(v.id) : []) { const one = l.kind === 'task'; if (one ? !had.has(l.key) : need.every(o => o.title)) need.push({ ...(one ? { key: l.key, title: l.title } : { title: '' }), s: { tone: 'ask', say: l.state === 'waiting' ? 'has a review that waits for you.' : 'has a review that stopped.' } }); }
    return need;
  }
  const asks = (r, v) => waitsOf(r, v).length > 0;
  function doing(r, v) {
    if (v && OneClick.waits(r.a)) return { back: 'its branch is ready to try', try: 'you are trying its branch', out: 'taking a task out', keep: 'bringing its work in' }[OneClick.stage(r.a, v)];
    const still = stalled(r.a);
    if (still) return still === 'closed' ? 'T3 is closed' : 'the T3 watcher stopped';
    if (v && v.state === 'stopping') return 'stopping';
    if (v && v.state === 'finishing') return 'finishing';
    if (asks(r, v)) return 'waiting on you';
    return v && v.tasks.some(t => t.state === 'merging') ? 'merging' : 'working';
  }
  /* On the button: the attacks added together (Several Attacks at Once, Round 1, M1: "3/15 means 3 merged out of 15 tasks in
     all. The red dot means any of them needs you, and pointing at it lists each attack"). */
  const mergedOf = a => (a.thrown ? 0 : inIt(a).filter(x => x.merged).length);
  /* how far a building's attack is, as its tile says it, or null with none, for the leader's commands */
  const tally = p => { const r = runOf(p); return r ? { merged: mergedOf(r.a), of: sizeOf(r), words: farWords(r) } : null; };
  const farWords = r => mergedOf(r.a) + ' of ' + sizeOf(r) + (r.a.one ? ' on its branch' : ' merged');
  const overSaid = a => (a.one ? OneClick.cameTo(a) : mergedOf(a) + ' merged' + (a.pushed ? ' and pushed' : ''));
  const needing = () => live().reduce((n, r) => n + waitsOf(r, viewOf(r.a)).length, 0);
  function paintButton() {
    const b = $('#btnAttack');
    if (!b) return;
    paintCard();
    const all = live(), over = all.length ? [] : unseen(), recs = (all.length ? all : over).map(r => r.a), waits = needing();
    const n = (all.length ? all : over).reduce((k, r) => k + sizeOf(r), 0), m = recs.reduce((k, a) => k + mergedOf(a), 0);
    b.classList.toggle('atk-on', all.length > 0);
    b.classList.toggle('atk-ended', over.length > 0);
    const key = [all.length, over.length, m, n, waits].join();
    if (b.dataset.state !== key) {
      b.dataset.state = key;
      b.replaceChildren(...[h('span', { id: 'attackIcon', 'aria-hidden': 'true', html: iconSvg(over.length ? 'tick' : 'attack', 16) }), 'Attack',
        recs.length ? h('span', { class: 'atk-btn-count' }, m + '/' + n) : null, waits ? h('span', { class: 'atk-btn-dot', 'aria-hidden': 'true' }) : null].filter(Boolean));
    }
    const state = r => r.p.name + ': ' + doing(r, viewOf(r.a)) + ', ' + farWords(r);
    const one = all[0], e = over[0];
    b.title = all.length > 1 ? all.length + ' attacks running.\n' + all.map(state).join('\n')
      : one ? 'Attack on ' + one.p.name + ': ' + doing(one, viewOf(one.a)) + ', ' + took((one.a.back || Date.now()) - one.a.at) + (one.a.back ? '. ' : ' so far. ') + farWords(one) + '.'
        : over.length > 1 ? over.length + ' attacks are over. Open it to see.\n' + over.map(x => x.p.name + ': ' + overSaid(x.a)).join('\n')
          : e ? 'The attack on ' + e.p.name + ' is ' + (e.a.stopped && !e.a.one ? 'stopped' : 'over') + ': ' + overSaid(e.a) + '. Open it to see.' : TITLE;
  }
  /* The status card of a building under attack opens the panel on its attack, any building's alike (his task "The Attack
     under in the preview of Nullovation City is not what I want": "when The Attack is running and it is not a special case
     for the NC building"): what that attack is at, as its tile says it, and how many of its tasks are merged. A building
     with no attack running has none. Until 1.0.25 the city hall's card alone had it, saying "None running" with none. */
  function cardOf(p) {
    const r = touchScreen() ? null : runOf(p);
    if (!r) return null;
    const b = brief(r);
    return { ...b, n: mergedOf(r.a) + '/' + sizeOf(r), key: [b.tone, b.words, mergedOf(r.a), sizeOf(r)].join() };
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
    if (a.one) return OneClick.overLine(a);
    const n = a.tasks.filter(x => x.merged).length;
    const here = unpushed(a).length;
    if (a.stopped) return n ? 'Stopped: ' + countWord(n) + ' merged' + (!here ? ' and pushed.' : here < n ? ', ' + countWord(here) + ' of them on this PC for you to push.' : ', on this PC for you to push.') : 'Stopped, with nothing merged.';
    return n ? 'Done: ' + countWord(n) + ' merged' + (a.pushed ? ' and pushed' : '') + '.' + (Date.now() - a.end < 5 * 60e3 ? ' Party\u2019s on!' : '') : 'Done, with nothing merged.';
  }
  /* A task the line names is a link to its row (Attack UX: Intention, Round 1, M2, 10): the name goes in the line between
     marks no title has, with its key, and comes out of them as the link. */
  const named = (key, title) => '\u0002' + key + '\u0003' + lineTitle(title) + '\u0002';
  const lineEls = line => line.split('\u0002').map((bit, i) => {
    if (i % 2 === 0) return bit;
    const [key, name] = bit.split('\u0003');
    return h('a', { class: 'ld-task', href: '#', dir: 'auto', title: 'Shows its row', 'data-key': 'l-' + key, onclick: e => { e.preventDefault(); toRow(key); } }, name);
  });
  /* its row in view, lit for a moment, the keyboard on its title; a wave folded over it opens */
  function toRow(key) {
    const r = here(), x = r && r.a.tasks.find(y => y.key === key), find = () => $('[data-row="' + CSS.escape(key) + '"]', view());
    if (!find() && x && x.w) { const id = 'rw' + x.w; if (st.folds.has(id)) st.folds.delete(id); else st.folds.add(id); draw(); }
    const row = find(), b = row && $('.atk-row-title, .tk-name', row);
    if (!row) return;
    row.scrollIntoView({ block: 'center', behavior: Motion.still() ? 'auto' : 'smooth' });
    row.classList.add('found'); setTimeout(() => row.classList.remove('found'), 1600);
    if (b && b.matches('button')) b.focus({ preventScroll: true });
  }
  /* A wave in a sentence: its name in quotes, so it does not run into the words round it, or its number with no name of its
     own (Attack UX: Methodical, Round 1, 15). */
  const waveSaid = (name, n = 1) => (name ? '\u201C' + name + '\u201D' : 'wave ' + n);
  const sortedInto = (n, name) => (n === 1 ? 'Claude put these in one wave' + (name ? ': ' + waveSaid(name) : '') : 'Claude sorted these into ' + countWord(n) + ' waves. We start with ' + waveSaid(name)) + '.';
  function lineOf(r, p, v) {
    if (!r) {
      const said = lockLine(p, lockOf(p));
      if (said) return said;
      if (greyed(p)) return 'We can\u2019t attack from here yet.';
      const n = st.picked.size, open = p.todos.filter(t => isOpenTask(t)).length;
      const go = picks(p), all = wavesOf(p).filter(w => w.todos.length), hand = planOf(p).hand;
      if (go.length > 1) return cap1(countWord(go.length)) + ' waves, one after another. We start with ' + waveSaid(go[0].own, go[0].n) + '.';
      if (n) return cap1(countWord(n)) + ' picked. Press Attack and we go.';
      if (all.length && !hand) return sortedInto(all.length, all[0].own);
      if (all.length) return (all.length === 1 ? 'One wave to build' + (all[0].own ? ': ' + waveSaid(all[0].own) : '') : 'We go in ' + countWord(all.length) + ' waves. We start with ' + waveSaid(all[0].own, all[0].n)) + '.';
      return open ? 'Pick what we take on. ' + cap1(countWord(open)) + (open === 1 ? ' task is' : ' tasks are') + ' open here.' : 'Nothing open here to take on.';
    }
    const { a } = r, all = nowIn(a), merged = all.filter(x => x.merged).length, left = all.length - merged, w = waveNow(a), nx = laterOf(a)[0], still = stalled(a);
    if (v && OneClick.waits(a)) return OneClick.line(r, v);
    if (still) return still === 'closed' ? 'T3 is closed, so nothing moves until it is open.' : 'The T3 watcher on this PC has stopped, so nothing moves. The T3 setup starts it again.';
    if (between(a)) return 'Wave ' + w.n + ' is in' + (w.pushed ? ' and pushed' : '') + '. Start wave ' + nx.n + ' when you are ready.';
    const every = 'Every task ' + (several(a) ? 'of wave ' + w.n + ' ' : '') + (a.one ? 'is on the branch' : 'is in');
    if (v && v.state === 'stopping' && !waitsOf(r, v).length) return 'Stopping. ' + (merged && !a.one ? 'What\u2019s merged stays on this PC.' : 'Every branch stays.');
    if (a.one && v && v.stopped && v.state === 'running' && !waitsOf(r, v).length) return 'Stopping. What\u2019s on the branch gets its full tests, then it comes back to you.';
    const title = key => { const x = a.tasks.find(y => y.key === key); return x ? named(key, x.title) : 'a task'; };
    const waits = waitsOf(r, v), qs = waits.reduce((n, o) => n + (o.s.questions || 0), 0);
    const led = awayLine(r, v, waits);
    if (led) return led;
    if (waits.length > 1) return 'We need you on ' + countWord(waits.length) + ' tasks' + (qs ? ', ' + plural(qs, 'question', 'questions') + ' in all.' : '.');
    if (waits.length) return waits[0].title ? 'We need you: ' + named(waits[0].key, waits[0].title) + ' ' + waits[0].s.say : v && v.state === 'stopping' ? 'We need you before we can stop.' : every + ', and we need you before ' + (a.one ? 'it comes back.' : 'the push.');
    if (v && v.state === 'finishing' && finishState(v).tone !== 'out') return every + '. Claude runs the full tests' + (Reviews.goingIn(v.id).some(l => l.kind === 'whole') ? (holderOf('reviews') ? ' while ' + Reviews.first(p) + ' looks' : ' while I look') + ' at all of it' : '') + ', then ' + (a.one ? 'it comes back to you.' : 'pushes.');
    const out = v && [...v.tasks, v.merge || {}, v.finish || {}].filter(x => x.state === 'stopped' && x.back > Date.now()).sort((x, y) => y.back - x.back)[0];
    if (out) return 'We\u2019re out of usage' + (v.resumes ? '. Everyone carries on ' + Usage.dayAt(out.back) + '.' : ' until ' + Usage.dayAt(out.back).replace(/^at /, '') + '.');
    const togo = cap1(countWord(merged)) + (a.one ? (merged === 1 ? ' is' : ' are') + ' on the branch, ' : ' merged, ') + (left ? countWord(left) + ' to go.' : 'none to go.');
    const mg = v && v.tasks.find(t => t.state === 'merging');
    if (mg) return 'Merging ' + title(mg.key) + ' now. ' + (merged ? togo : a.one ? 'The first to go on the branch.' : 'The first to go in.');
    if (left && all.every(x => x.merged || stateOf(p, a, x, v).word === 'Starting')) return cap1(countWord(left)) + (left === 1 ? ' is starting, in its own copy.' : ' are starting, each in its own copy.');
    if (!merged) return a.one ? 'I took ' + (left === 1 ? 'one task. It goes on the branch once it is done.' : countWord(left) + ' tasks. The first to finish goes on the branch first.')
      : left === 1 ? 'One at work. It goes in once it is done.' : cap1(countWord(left)) + ' at work. The first to finish goes in first.';
    const next = v && v.line && v.line[0];
    return togo + (next ? ' Next in line: ' + title(next) + '.' : '');
  }
  /* What its leader says of an attack left to it (the lines of the mock, written in the leaders' voice for him to change
     after): that it has it, what is yours to decide all the same, and once you are back what Claude asked. '' where the
     usual line says it. */
  const GO = 'Go, I\u2019ve got this one. When Claude asks something, I go with what it recommends. How something looks, and what only you know, still wait for you.';
  function awayLine(r, v, waits) {
    const { p, a } = r, w = awayOf(a), told = toldTo(a), n = saidTo(a).length, held = !!v && (v.finish || {}).state === 'held';
    if (!told && !w) return '';
    const went = n ? 'Claude asked ' + (n === 1 ? 'one thing' : countWord(n) + ' things') + (told && !held ? ' so far' : '') + ', and I went with what it recommends' + (n === 1 ? '.' : ' each time.') : '';
    const pushes = ' Everything is in, and the push waits for you.';
    if (!told) {
      if (held) return 'Welcome back. ' + went + pushes;
      if (waits.length || !w.back) return '';
      if (n && w.waits && !a.one) return 'Welcome back. ' + went + ' Nothing is pushed until you say so, once everything is in.';
      return !n && Date.now() - w.back < 5 * 60e3 ? 'Welcome back. Nothing came up while you were gone.' : '';
    }
    if (held) return went + pushes;
    const mine = waits.filter(o => o.title), one = mine[0], name = one && named(one.key, one.title);
    if (!mine.length) return waits.length ? '' : n ? 'I\u2019ve got this one. ' + went : GO;
    const rest = mine.length > 1 ? cap1(countWord(mine.length)) + ' tasks still wait for you.' : name + ' still waits for you.';
    if (nowIn(a).some(x => !x.merged && stateOf(p, a, x, v).tone === 'work')) return (n ? 'I\u2019ve got this one. ' + went : 'Go, I\u2019ve got this one.') + ' ' + rest;       // the rest goes on
    if (mine.length > 1) return 'Go. But what\u2019s left here is yours to decide: ' + rest.charAt(0).toLowerCase() + rest.slice(1);
    const s = one.s;                                             // all that is left is his: it says so (the mock: "Leaving it then changes nothing")
    return 'Go. But ' + (/mock/i.test(s.sub || '') ? 'what\u2019s left here is a mock, and how it looks is yours to say: ' : /^Ready to read/.test(s.word) ? 'you read the code here first, so '
      : s.round ? 'you began its round, so ' : 'what\u2019s left here is yours to decide: ') + rest;
  }
  /* What you can tell its leader, as your own bubble beside its line, from the leader's chat. */
  function tellEl(r, sp, v) {
    if (!canTell(r, v)) return null;
    const on = toldTo(r.a), n = leadName(sp);
    return h('span', { class: 'atk-tell' }, h('span', { class: 'atk-tell-to' }, 'Tell ' + n), h('button', { class: 'atk-say', type: 'button', 'data-key': 'tell',
      title: on ? 'What comes up in this attack waits for you again' : 'Until you tell ' + n + ' you\u2019re back, what Claude asks in this attack gets what it recommends, from a minute on. How something looks, what only you know, anything outside the project\u2019s folder, a round you began and code you read first still wait for you. Your other attacks wait for you as always',
      onclick: () => tell(r, !on) }, on ? 'I\u2019m back' : 'I\u2019m leaving'));
  }
  /* What was asked and what was answered while you were away, by task, under its leader's line (his words: "When I am back,
     the leader shows what was asked and what was answered"). A round shows each question with what Claude went with. */
  function saidEl(r) {
    const { p, a } = r, said = saidTo(a), groups = new Map();
    if (!said.length) return null;
    for (const e of said) groups.set(e.key || '', [...(groups.get(e.key || '') || []), e]);
    const rows = (e, t) => {
      if (e.kind !== 'round') return [{ at: e.at, q: e.q || 'What it stopped to ask', a: e.a || (e.a === '' ? 'Claude\u2019s own call' : 'What Claude recommended'), own: !e.a }];
      const picks = t && t.round && t.round.file === e.round ? roundPicks({ round: { ...t.round, a: null } }) : [];
      return picks.length ? picks.map(y => ({ at: e.at, q: y.q, a: y.pick || 'Claude\u2019s own call', own: !y.pick })) : [{ at: e.at, q: 'Its wizard round', a: 'What Claude recommended', own: true }];
    };
    return h('div', { class: 'atk-said', role: 'group', 'aria-label': 'What was answered for you', 'data-scroll': 'said' }, [...groups].map(([key, list]) => {
      const x = a.tasks.find(y => y.key === key), t = x && taskOf(p, x), name = x ? x.title : key === 'finish' ? 'The full tests, then the push' : list[0].title || 'A task';
      return h('section', null, h('p', { class: 'atk-said-task' }, t ? h('button', { class: 'atk-row-title', type: 'button', dir: 'auto', 'data-key': 's-' + key, title: 'Open this task', onclick: () => openTask(p, t) }, name) : h('b', { dir: 'auto' }, name)),
        h('ul', null, list.flatMap(e => rows(e, t)).map(o => h('li', null, h('span', { class: 'atk-said-when' }, fmtTime(o.at)), h('span', { class: 'atk-said-q', dir: 'auto' }, o.q), h('b', { class: 'atk-said-a' + (o.own ? ' own' : ''), dir: 'auto' }, o.a)))));
    }));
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
    const ask = asks(r, v) || !!(lock && (lock.asks || (lock.halt && lock.halt.act))), thought = r ? thoughtOf(p) : lock && lock.thread && !lock.asks ? thoughtOf(p, lock.thread) : '', still = r ? stalled(r.a) : lock && lock.one ? restsNow() : '';
    const who = h('p', { class: 'atk-lead-who' }, h('b', { dir: 'auto' }, sp.name), sp.role ? h('span', { class: 'atk-lead-role', dir: 'auto' }, sp.role) : null);
    const el = h('section', { class: 'atk-lead' + (lock ? ' beside' : '') + (r && toldTo(r.a) ? ' led' : ''), 'aria-label': sp.name + (sp.role ? ', ' + sp.role : '') },
      h('span', { class: 'atk-lead-face', id: 'atkLeadFace' }, Leaders.face(l, 64),
        ask ? h('span', { class: 'atk-lead-alert', title: lock ? 'Claude asks you something' : 'The attack waits on you', 'aria-label': lock ? 'Claude asks you something' : 'The attack waits on you' }, '!') : null),
      h('div', { class: 'atk-lead-body' },
        r ? h('div', { class: 'atk-lead-top' }, who, leadSide(r, v)) : who,
        h('div', { class: 'atk-lead-said' }, h('p', { class: 'atk-lead-line', id: 'atkLeadLine', dir: 'auto' }, lineEls(line)), r ? tellEl(r, sp, v) : null, over ? mergeTalkEl(p, over) : null, r || over ? seeEl(r ? r.a : over) : null),
        r && r.a.one !== 'rushed' ? saidEl(r) : null,          // a rushed one tells it in its report (The One-Click Attack, Round 2, part 10)
        r || over ? AttackReport.button(p, r ? r.a : over) : null,
        still ? h('button', { class: 'btn btn-small atk-lead-do', type: 'button', 'data-key': 'still', title: still === 'closed' ? 'Opens T3 on this PC. The attack goes on from where it is' : 'Saves the setup. Run it on this PC once, and the attack goes on from where it is',
          onclick: () => (still === 'closed' ? T3.follow(T3.T3_WINDOW) : Setups.get('t3')) }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('t3', 13) }), still === 'closed' ? 'Open T3' : 'Get the setup') : null,
        thought ? h('p', { class: 'news-thought atk-lead-thought', dir: 'auto', title: 'Claude thinks: ' + thought }, h('span', null, thought)) : null));
    el.style.setProperty('--ld', sp.color);
    const part = cur + ':' + p.id;
    queueMicrotask(() => sayLine(part, line, sp.k));
    return el;
  }
  /* At the right of its name while the attack runs (Attack UX: Methodical, Round 1, 4: "all three sit in the leader's box,
     where there is room"): how long it has run, with how it goes behind the ?, Auto start waves, and Stop. */
  function leadSide(r, v) {
    const { p, a } = r, stops = stopping(v), rest = between(a), ends = rest || (v && !stops && !(a.one && v.stopped) && ['running', 'finishing'].includes(v.state));
    if (a.back) return h('div', { class: 'atk-lead-side' }, h('span', { class: 'atk-lead-time' }, h('span', { class: 'atk-since', title: 'From ' + fmtStamp(a.at) + ' to ' + fmtStamp(a.back) }, 'It took ' + howLong(a.back - a.at)), moreBtn('about', '?', 'How this attack goes, and its folder')), mergeTalkEl(p, a));
    return h('div', { class: 'atk-lead-side' },
      h('span', { class: 'atk-lead-time' }, h('span', { class: 'atk-since', title: 'Started ' + fmtStamp(a.at) }, howLong(Date.now() - a.at) + ' so far'), moreBtn('about', '?', 'How this attack goes, and its folder')),
      laterOf(a).length && !stops ? autoEl('r-auto', !!a.auto, (rest || a.auto ? tuning() : waving()) ? '' : OLD_T3, on => setAuto(r, on)) : null,
      mergeTalkEl(p, a),
      ends && sure !== 'stop' ? h('button', { class: 'btn btn-small btn-quiet atk-stop', type: 'button', 'data-key': 'stop',
        title: rest ? 'Ends the attack here: what is pushed stays, and the waves not started go back to its waves' : a.one ? 'Ends it here: what is on its branch comes back to you, and the rest keep branches of their own' : 'Ends the whole attack: what is merged stays, not pushed, and the rest keep their branches', onclick: () => ask('stop') }, rest ? 'End the attack' : 'Stop the attack') : null);
  }
  /* the leader's small figure paces on the rows' top line, and stops to wave when a task merges (L3, pace): its spot, for Walkers */
  function pacing() {
    const r = here(), rows = r && shown() ? $('.s-work .atk-rows, .s-work .atk-card, .s-work .tk', view()) || $('.atk-rows, .atk-card, .tk', view()) : null;      // on the wall, on its first card
    if (!rows) return null;
    const sp = News.speakerOf(r.p);
    return { key: (sp.l || WORKER).id, host: rows.closest('.atk-rwave, .atk-run-main'), rows, color: sp.color };
  }
  /* the attack's crew on the map (D1, D2): at work while it runs, asking between two waves, which wait for you, and home in
     a loop for 15 seconds after it ends */
  function crewMood(p) {
    const r = runOf(p);
    if (r) return between(r.a) || ['back', 'try'].includes(OneClick.stage(r.a)) ? 'ask' : 'work';
    let end = 0;
    for (const a of recordsOf(p)) if (a.end > end) end = a.end;
    return end && Date.now() - end < 15000 ? 'done' : null;
  }

  /* ---------- what can be attacked ---------- */
  /* Why nothing can be attacked now, or '': the sends go through the Claude folder, and the watcher runs the attack. */
  function blocked(then = 'attack') {
    if (T3.why()) return T3.why();
    const w = T3.watched();
    if (!w) return 'The T3 watcher is not running, so the city cannot run an attack. The T3 setup starts it, in Settings, Links';
    if (!w.running) return 'T3 is closed: open it, then ' + then;
    if (!T3.attacking()) return 'The T3 watcher on this PC is from before attacks: run the T3 setup again, in Settings, Links';
    return '';
  }
  /* Why one building cannot be attacked, or '' (A1: a folder with no git cannot be; his note: "I'd rather have one logic
     for all attacks"). The watcher checks its folder, which the panel asks it to. */
  const CHECKING = 'Checking its folder';
  /* Files not committed in a folder an attack can run in stay as they are, and go in no commit (Attack UX: Methodical, Round
     1, A1: "Start anyway"): the panel says how many there are. A watcher from before refuses such a folder. */
  const folderWhy = s => { const why = String(s.why || 'Its folder cannot be attacked').replace(/\.$/, ''); return why + (/\bnot committed\b/.test(why) ? '. Or run the T3 setup again, in Settings, Links: then they can stay as they are' : ''); };
  function leftThere(f) {
    const s = f ? T3.folderState(f) : null;
    return s && s.ok && s.dirty ? plural(s.dirty, 'file', 'files') + ' changed there ' + (s.dirty === 1 ? 'stays as it is' : 'stay as they are') + '. Each task starts from your last commit.' : '';
  }
  const pathKey = f => String(f || '').replace(/\//g, '\\').replace(/\\+$/, '').toLowerCase();
  function whyNot(p) {
    const f = OpenInClaude.folderFor(p);
    if (!f) return 'It has no folder link: T3 needs one';
    const at = live().find(r => r.p.id !== p.id && pathKey(r.a.folder) === pathKey(f));     // two buildings on one folder count as one: both would merge into it (1.0.25)
    if (at) return 'The attack on ' + at.p.name + ' works in its folder';
    const s = T3.folderState(f);
    if (!s) return T3.watched() ? CHECKING : '';
    return s.ok ? '' : folderWhy(s);
  }
  const greyed = p => { const w = whyNot(p); return !!w && w !== CHECKING; };
  const errand = t => t.shift === 'errand';                // an errand is away from the screen (Attack System, Round 1)
  const pickable = t => isOpenTask(t) && !errand(t);
  function askChecks() {
    const list = [...new Set(DB.projects.map(p => OpenInClaude.folderFor(p)).filter(Boolean))].slice(0, 40), left = [...offs(), ...lefts()];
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
     Claude reads them in a T3 thread of its own, in the building's folder, on the building's agent, and sends its waves
     through the inbox (attack-groups, the name the change came with). They stay on the building (p.attackPlan,
     readAttackPlan in 20-model.js) and change nothing else in the project. */
  const READ_MIN = 2;                                      // what there is to compare
  const planOf = p => (p && p.attackPlan) || {};
  const tuning = () => T3.able('tuning');
  function setPlan(p, edit) {
    const x = JSON.parse(JSON.stringify(planOf(p)));
    edit(x);
    if (x.waves) {                                             // a wave whose tasks are all done or gone goes; one emptied by hand stays, to drop tasks in
      x.waves = x.waves.filter(w => { const had = w.tasks.length; w.tasks = w.tasks.filter(y => { const t = p.todos.find(z => z.id === y.id); return t && isOpenTask(t); }); return w.tasks.length || !had; });
      if (!x.waves.length) for (const k of ['waves', 'at', 'hand', 'was']) delete x[k];
    }
    if (x.adds && !recordsOf(p).some(a => a.id === x.adds.attack && !a.end)) delete x.adds;      // sorted for an attack that is over: they are the building's waves
    if (x.looks) for (const k of Object.keys(x.looks)) { const t = k === 'final' || p.todos.find(z => z.id === k); if (!t || (t !== true && !isOpenTask(t))) delete x.looks[k]; }      // what Extra review looks at, of the tasks that are left
    const next = readAttackPlan({ attackPlan: x }).attackPlan;
    if (next) p.attackPlan = next; else delete p.attackPlan;
    changed(p, { touch: false });                              // a pick is not work: Updated and urgency stay
  }
  /* Built since the waves came: ticked off, gone, or merged by an attack and not ticked yet. */
  const isBuilt = (p, id) => { const t = p.todos.find(x => x.id === id); return !t || t.done || recordsOf(p).some(a => !(a.one && !a.kept) && a.tasks.some(x => x.id === id && x.merged > (planOf(p).at || 0))); };
  /* The building's waves as they show, in the order to build: those with a task still open, and an empty one, which waits
     for some. i: its place in the plan; n: its number here, which it goes by with no name of its own. */
  const waveName = (w, n = w.n) => w.name || 'Wave ' + n;
  function wavesOf(p) {
    const out = [];
    (planOf(p).waves || []).forEach((w, i) => {
      const todos = waveTasks(p, w);
      if (todos.length || !w.tasks.length) out.push({ i, n: out.length + 1, own: w.name, name: waveName(w, out.length + 1), needs: w.needs || '', look: !!w.look, todos });
    });
    return out;
  }
  /* The waves with something ticked, each with its ticked tasks: what Attack goes through. Every task of an attack is in a
     wave (his note on the mock: "in waves, all tasks in an attack belong to a wave, you can drag and drop to add more
     though"), and nothing has to be sorted first (his task "Make the attacks always waves": "the ability to just pick bunch
     of tasks. and go attack. nothing should stop me. but they will be in wave one"): the tasks ticked in no wave start with
     the first one, and with no wave ticked they are it (plain). Until then one in no wave could not be ticked. */
  const ticked = todos => todos.filter(t => st.picked.has(t.id) && pickable(t));
  function picks(p) {
    const ws = wavesOf(p), has = new Set(ws.flatMap(w => w.todos)), loose = ticked(p.todos.filter(t => !has.has(t)));
    const sets = ws.map(w => ({ ...w, todos: ticked(w.todos) })).filter(w => w.todos.length);
    if (!loose.length) return sets;
    return sets.length ? [{ ...sets[0], todos: [...sets[0].todos, ...loose] }, ...sets.slice(1)] : [{ i: -1, n: 1, own: '', name: 'Wave 1', needs: '', look: false, plain: true, todos: loose }];
  }
  /* an attack that has, or had, more than one wave: only then is a wave named by its number in what is said of it */
  const several = a => (a.waves || []).length > 1;
  /* Each task's place among the waves: the running attack's, those to come too, else the building's. */
  function placesOf(p) {
    const r = runOf(p), out = new Map();
    if (!r) wavesOf(p).forEach((w, i) => { for (const t of w.todos) out.set(t.id, i); });
    else {
      const ws = r.a.waves || [];
      for (const x of inIt(r.a)) out.set(x.id, Math.max(0, ws.findIndex(w => w.id === x.w)));
      ws.forEach((w, i) => { for (const x of w.tasks || []) out.set(x.id, i); });
    }
    return out;
  }
  /* What a task waits for: the tasks it needs that are not built yet, and why, as the analysis says. */
  function waitsFor(p, id) {
    for (const w of planOf(p).waves || []) for (const x of w.tasks) if (x.id === id) {
      const left = (x.after || []).filter(k => !isBuilt(p, k)).map(k => p.todos.find(t => t.id === k));
      return left.length ? { left, why: x.why || '' } : null;
    }
    return null;
  }
  /* Why a wave comes after the one before it, as the analysis says (his task "Say why each wave needs the one before it,
     instead of what to test": "so I can follow the order"): its sentence, with the number of the wave it needs, the last
     one with a task that one of its own waits for. Null on the first wave, on an empty one, and once the tasks were moved
     so that nothing in it needs an earlier one: a reason that no longer holds is not said. i: its place in placesOf; nOf:
     a place's number. */
  function needOf(p, i, needs, ids, at, nOf) {
    if (!i || !needs || !ids.length) return null;
    const rows = new Map((planOf(p).waves || []).flatMap(w => w.tasks.map(x => [x.id, x]))), after = ids.flatMap(id => (rows.get(id) || {}).after || []);
    const before = after.map(k => at.get(k)).filter(k => k < i);
    return after.length && !before.length ? null : { n: nOf(before.length ? Math.max(...before) : i - 1), why: needs };
  }
  const needEl = w => (w ? h('p', { class: 'atk-wave-say atk-needs', dir: 'auto' }, h('b', null, 'Why after wave ' + w.n + ':'), ' ' + w.why) : null);
  const takeOut = (list, id) => { for (const w of list) { const k = (w.tasks || []).findIndex(y => y.id === id); if (k >= 0) return w.tasks.splice(k, 1)[0]; } return null; };
  function unplan(p, id) { if ((planOf(p).waves || []).some(w => w.tasks.some(x => x.id === id))) setPlan(p, x => { x.waves = x.waves.filter(w => !w.tasks.some(y => y.id === id) || (takeOut([w], id), w.tasks.length)); }); }
  /* Waves an attack never started, back where they were among the building's, as they are now. */
  function backToPlan(p, waves) {
    const back = waves.map(w => ({ name: w.name, needs: w.needs, ...(w.look ? { look: true } : {}), tasks: waveTasks(p, w).map(t => ({ id: t.id })) })).filter(w => w.tasks.length), ids = new Set(back.flatMap(w => w.tasks.map(x => x.id)));
    if (!ids.size) return;
    const looks = waves.flatMap(w => w.tasks).filter(y => ids.has(y.id) && Reviews.planned(p, y.id) !== (y.look !== false));      // picked or left out while it ran
    setPlan(p, x => {
      for (const y of looks) x.looks = { ...x.looks, [y.id]: { ...(x.looks || {})[y.id], on: y.look !== false, own: true } };
      const list = x.waves || [], first = list.findIndex(w => w.tasks.some(y => ids.has(y.id)));
      for (const w of back) w.tasks = w.tasks.map(y => list.flatMap(z => z.tasks).find(z => z.id === y.id) || y);     // with what each waits for
      const cut = list.map(w => ({ ...w, tasks: w.tasks.filter(y => !ids.has(y.id)), had: w.tasks.length })), keep = w => w.tasks.length || !w.had;
      const at = first < 0 ? cut.length : first;
      x.waves = [...cut.slice(0, at).filter(keep), ...back, ...cut.slice(at).filter(keep)];
      x.at = x.at || Date.now();
    });
  }

  /* ---------- waves by hand (his task "Turn the attack's groups into waves I can create and change"; Attack Waves, Round 1,
     M1, "Moving a task" and "A wave's head" as drawn) ----------
     A task is dragged by its row to another wave, or with Alt and an arrow; while one is dragged the waves stand at the
     panel's top as boxes to drop on, with New wave last, which is how one is made: the button for it was left out. In a
     running attack in waves the same goes for those not started (A3: "Until it starts"), which live in its record. */
  let drag = null;                                           // what is being dragged: { ids }, tasks, or { wave }, a wave's place in the plan
  let undrawn = false;                                       // a drawing that came meanwhile, for after it
  /* the waves tasks can be put in now, each with its place in the list that edit() is given */
  function board(p) {
    const r = runOf(p);
    if (!r) return { waves: wavesOf(p), edit: fn => setPlan(p, x => { const had = !!x.waves; x.waves = x.waves || []; fn(x.waves); x.at = x.at || Date.now(); x.hand = had && x.hand !== 'made' ? 'changed' : 'made'; }) };
    const { a } = r;
    return { run: r, waves: a.waves.map((w, i) => ({ i, n: w.n, name: waveName(w), todos: w.at ? [] : waveTasks(p, w), at: w.at })).filter(w => !w.at), edit: fn => { fn(a.waves); changed(p, { touch: false }); } };
  }
  /* A running attack's waves to come can be changed, but for those that start by themselves with a watcher from before,
     which has them as they were. */
  const canSort = a => !!a && !!a.waves && (!a.auto || between(a) || waving());
  const waving = () => T3.able('waving');
  /* The wave at work takes a task too (his task "I want to be able to add to working wave"): dragged onto it from a wave
     to come or from Add more. It starts Claude there and then, so it asks first, in that wave. One of a wave that would
     start by itself needs a watcher that leaves it out there (pulling), or it would be built twice. */
  const joinable = r => { if (!r || !r.a.waves || between(r.a)) return false; const v = viewOf(r.a); return !v || v.state === 'running'; };
  const laterWith = (a, id) => laterOf(a).find(w => w.tasks.some(y => y.id === id));
  const whyNotJoin = (a, id) => blocked('start it') || (a.auto && laterWith(a, id) && !T3.able('pulling') ? OLD_T3 : '');
  /* it leaves the wave it waited in; where it was, for one T3 did not start */
  function pull(a, id) {
    const w = laterWith(a, id);
    if (!w) return null;
    const i = w.tasks.findIndex(y => y.id === id);
    return { w: w.id, i, row: w.tasks.splice(i, 1)[0] };
  }
  function joinEl(r, id) {
    const { p, a } = r, t = p.todos.find(x => x.id === id);
    if (!joinable(r) || !t || !pickable(t) || inIt(a).some(x => x.id === id)) { sure = ''; return null; }
    const from = laterWith(a, id), wait = waitsFor(p, id), no = whyNotJoin(a, id);
    const words = 'Start \u201c' + lineTitle(t.text) + '\u201d now, in wave ' + waveNow(a).n + '?' + (from ? ' It leaves wave ' + from.n + '.' : '')
      + (wait ? ' It waits for ' + wait.left.map(x => '\u201c' + lineTitle(x.text) + '\u201d').join(' and ') + ', not built yet.' : '') + (no ? ' ' + no + '.' : '');
    return sureEl('join:' + id, words, 'Start it', () => join(id), '[data-key="t-' + CSS.escape(id) + '"]', no);
  }
  function join(id) {
    const r = here(), t = r && r.p.todos.find(x => x.id === id);
    if (!joinable(r) || !t || !pickable(t) || inIt(r.a).some(x => x.id === id) || whyNotJoin(r.a, id)) return;
    sure = st.agent = ''; st.picked.delete(id);
    start(r.p, r.a, [t], true);
  }
  const waveState = a => ({ waves: JSON.parse(JSON.stringify(laterOf(a))), auto: !!a.auto });
  /* a task left out of Extra review, as you or the analysis picked it, for its row in an attack */
  const outOf = (p, id) => (Reviews.looking() && !Reviews.planned(p, id) ? { look: false } : {});
  /* ---------- what a review found, built (Extra Review, Round 2, parts 9 and 10; the buttons are in 75-reviews.js) ----------
     Tasks for a running attack's wave to come: the one given, else a new one by this name. One that starts by itself is told
     to the watcher with them. */
  function intoWave(r, ids, w, name) {
    const { p, a } = r, was = waveState(a), rows = ids.map(id => taskOf(p, { id })).filter(Boolean).map(t => ({ id: t.id, title: t.text.slice(0, 200) }));
    if (w) w.tasks.push(...rows); else a.waves.push({ id: newRun(), n: Math.max(...a.waves.map(y => y.n)) + 1, name, tasks: rows });
    if (a.auto && !between(a)) tellWaves(r, was);
    Reviews.tellWhole(r);
  }
  /* and out again. The wave made for them goes with its last one; between two waves it stays, to drop tasks in. */
  function outOfWaves(p, id, name) {
    const r = runOf(p), w = r && laterWith(r.a, id);
    if (!w) { unplan(p, id); return; }
    const { a } = r, was = waveState(a);
    takeOut([w], id);
    if (!w.tasks.length && w.name === name && !between(a)) a.waves = a.waves.filter(y => y !== w);
    if (a.auto && !between(a)) tellWaves(r, was);
    if (!laterOf(a).length) delete a.auto;
    Reviews.tellWhole(r);
  }
  /* A task of a wave to come was written again: what the watcher starts by itself goes with its words as they are now. */
  function retell(p, id) {
    const r = runOf(p), w = r && laterWith(r.a, id), t = w && taskOf(p, { id });
    if (!t) return;
    w.tasks.find(y => y.id === id).title = t.text.slice(0, 200);
    if (r.a.auto && !between(r.a)) tellWaves(r, waveState(r.a));
  }
  /* New attack on a building with these picked: he presses Attack. With waves, they are one more of them. */
  function pickNew(p, ids, name) {
    if ((planOf(p).waves || []).length) setPlan(p, x => {
      const rows = ids.map(id => ({ id }));
      if (x.waves.length < WAVES_MAX) x.waves.push({ name, tasks: rows }); else x.waves[x.waves.length - 1].tasks.push(...rows);
      if (x.hand !== 'made') x.hand = 'changed';
    });
    if (!open(p)) return;
    st.picked = new Set(ids); st.byMs = null;
    draw();
    const row = $('[data-key="t-' + CSS.escape(ids[0]) + '"]', view());
    if (row) { reveal(row.closest('li')); row.focus({ preventScroll: true }); }
  }
  /* to: a wave's place, new, or none. A task put in a wave that is ticked, or empty, is ticked with it: it joins the attack. */
  function toWave(p, ids, to) {
    const { run, waves, edit } = board(p), into = waves.find(w => w.i === to), tasks = ids.map(id => p.todos.find(t => t.id === id)).filter(t => t && pickable(t));
    if (!tasks.length || (typeof to === 'number' && !into) || (into && tasks.every(t => into.todos.includes(t)))) return false;
    if (into && into.todos.length + tasks.filter(t => !into.todos.includes(t)).length > PICK_MAX) { toast('A wave holds at most ' + PICK_MAX + ' tasks.', 'error'); return false; }
    if (to === 'new' && waves.length >= WAVES_MAX) { toast('There are ' + WAVES_MAX + ' waves already.', 'error'); return false; }
    const joins = !!into && (() => { const can = into.todos.filter(pickable); return can.every(t => st.picked.has(t.id)); })();
    const was = run && waveState(run.a);
    edit(list => {
      const rows = tasks.map(t => takeOut(list, t.id) || (run ? { id: t.id, title: t.text.slice(0, 200), ...outOf(p, t.id) } : { id: t.id }));
      if (to === 'new') list.push(run ? { id: newRun(), n: Math.max(...list.map(w => w.n)) + 1, name: '', tasks: rows } : { name: '', tasks: rows });
      else if (into) list[to].tasks.push(...rows);
      /* one left empty goes, but for one with a name; in a running attack it stays, to drop tasks in */
      if (!run) for (let i = list.length - 1; i >= 0; i--) if (!list[i].tasks.length && !list[i].name) list.splice(i, 1);
    });
    if (run) { for (const t of tasks) { st.picked.delete(t.id); if (to === 'none') unplan(p, t.id); } if (run.a.auto && !between(run.a)) tellWaves(run, was); Reviews.tellWhole(run); }
    else for (const t of tasks) if (to === 'none') st.picked.delete(t.id); else if (joins || to === 'new') st.picked.add(t.id);
    if (!run && !waves.length) { st.byMs = null; opened.add('loose'); }     // the first one: the list goes on to the waves, the rest still in view to sort
    return true;
  }
  /* Alt and an arrow: up or down the waves, the ones in no wave under the last, and between the two a wave of its own. */
  function stepWave(p, t, down) {
    const { waves } = board(p), at = waves.findIndex(w => w.todos.includes(t)), last = waves.length - 1;
    if (at === 0 && !down && joinable(runOf(p))) { ask('join:' + t.id); return; }
    const to = at < 0 ? (down && last >= 0 ? null : last < 0 ? 'new' : waves[last].i) : !down ? (at ? waves[at - 1].i : null) : at < last ? waves[at + 1].i : waves[at].todos.length > 1 ? 'new' : 'none';
    if (to == null || !toWave(p, [t.id], to)) return;
    if (to === 'none') opened.add(runOf(p) ? 'add' : 'loose');   // where it went, the keyboard still on it, or on the milestone folded over it
    draw();
    focusIn('[data-key="t-' + CSS.escape(t.id) + '"]') || focusIn('[data-key="m-' + CSS.escape(t.milestoneId || 'none') + '"]') || focusIn('[data-key="loose"]');
    const now = board(p).waves.find(w => w.todos.includes(t)), say = $('#atkMoved', view());
    if (say) say.textContent = t.text + (now ? ' is in wave ' + now.n + '.' : ' is in no wave.');
  }
  function dragOf(el, what, text) {
    el.draggable = true;
    el.addEventListener('dragstart', e => {
      e.stopPropagation();
      drag = what; e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', text);
      setTimeout(() => { if (drag !== what) return; el.classList.add('drag'); view().classList.add('dragging'); view().classList.toggle('dragging-wave', what.wave != null); }, 0);     // once its picture is taken
    });
    el.addEventListener('dragend', () => { drag = null; el.classList.remove('drag'); if (view()) view().classList.remove('dragging', 'dragging-wave'); if (undrawn) { undrawn = false; draw(true); } });
    return el;
  }
  /* to: as toWave's. A wave dropped on another takes its place, the rest moving along. */
  function dropZone(el, p, to) {
    const takes = () => drag && (drag.wave == null || (typeof to === 'number' && to !== drag.wave));
    el.addEventListener('dragover', e => { if (!takes()) return; e.preventDefault(); e.stopPropagation(); e.dataTransfer.dropEffect = 'move'; el.classList.add('over'); });
    el.addEventListener('dragleave', e => { if (!el.contains(e.relatedTarget)) el.classList.remove('over'); });
    el.addEventListener('drop', e => {
      if (!takes()) return;
      e.preventDefault(); e.stopPropagation();
      const d = drag;
      drag = null; undrawn = false; view().classList.remove('dragging', 'dragging-wave');
      if (to === 'now') { ask('join:' + d.ids[0]); return; }
      if (d.wave != null) moveWave(p, d.wave, to); else toWave(p, d.ids, to);
      draw();
    });
    return el;
  }
  function moveWave(p, from, to) { board(p).edit(list => { const [w] = list.splice(from, 1); list.splice(to, 0, w); }); st.folds.clear(); }
  /* A task's row, to drag: by its grip or anywhere on it. An errand is never in an attack. */
  function sortRow(p, li, t) {
    li.prepend(h('span', { class: 'atk-grip' + (errand(t) ? ' none' : ''), 'aria-hidden': 'true' }));
    if (errand(t)) return li;
    li.addEventListener('keydown', e => { if (e.altKey && /^Arrow(Up|Down)$/.test(e.key)) { e.preventDefault(); e.stopPropagation(); stepWave(p, t, e.key === 'ArrowDown'); } });
    const name = $('.atk-task-text', li) || $('.atk-row-title', li);
    if (name) { name.title = 'Open this task. Drag it to a wave, or press Alt and an arrow'; name.setAttribute('aria-keyshortcuts', 'Alt+ArrowUp Alt+ArrowDown'); }
    return dragOf(li, { ids: [t.id] }, t.text);
  }
  /* The boxes at the panel's top while something is dragged, so a drop is never far. They lie over the list, which stays
     where it was under the pointer. */
  function stripEl(p) {
    const r = runOf(p), now = joinable(r) ? waveNow(r.a) : null;
    const box = (n, name, to, cls = '') => dropZone(h('span', { class: 'atk-strip-box' + cls }, h('span', { class: 'atk-g-n' }, String(n)), h('span', { class: 'atk-strip-name', dir: 'auto' }, name)), p, to);
    return h('div', { class: 'atk-strip', 'aria-hidden': 'true' }, h('div', { class: 'atk-strip-in' }, now ? box(now.n, waveName(now) + ', now', 'now', ' now') : null,
      board(p).waves.map(w => box(w.n, w.name, w.i)), dropZone(h('span', { class: 'atk-strip-box new' }, '+ New wave'), p, 'new')));
  }

  /* What an attack runs besides its tasks, each on a model of its own: its merges, and its reviews (1.0.24). at: where the
     plan keeps it. */
  const PARTS = {
    merge: { at: 'merge', as: 'As the tasks', tip: 'The merges run on the attack\u2019s agent', runs: 'The merges run as the tasks do. ' },
    review: { at: 'reviewer', as: 'As the tasks', tip: 'The reviews run on the attack\u2019s agent', runs: 'The reviews run as the tasks do. ' },
    add: { at: 'adder', as: 'As the attack', tip: 'What you add runs on the attack\u2019s agent', runs: 'What you add runs as the whole attack does. ' },      // only for the attack it was picked in
  };
  /* The model and effort picked for a task, for the merges or the reviews: by you, or by the analysis. A model T3 no longer
     lists is the newest of its kind, as a building's own is. */
  function ownAgent(p, key) {
    const x = PARTS[key] ? planOf(p)[PARTS[key].at] : (planOf(p).agents || {})[key], a = x ? T3.resolve(x.model) : null;
    if (!a || !a.provider || (key === 'add' && !(here() && here().a.id === x.to))) return null;
    return { a, effort: T3.effortsOf(a).find(e => e.id === x.effort) || T3.effortOf(forTasks(p), a), code: !!x.ultracode && T3.offersCode(a), own: !!x.own };
  }
  const agentDoc = o => (o ? { provider: o.a.provider, model: o.a.model, ...(o.effort ? { effort: o.effort.id } : {}), ...(o.code ? { ultracode: true } : {}) } : {});
  /* What every task of an attack runs on but those with a model of their own, and what an analysis runs on: each a pick of its
     own, which changes neither the other nor Claude's panel (Pick the Model, Round 2, D1). */
  const forTasks = p => T3.ownPick(p, 'attack'), forRead = p => T3.ownPick(p, 'analyze'), PICKS = { all: forTasks, read: forRead };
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
    if (!(has(plan.merge) || has(plan.reviewer) || has(plan.adder) || ids.some(id => has((plan.agents || {})[id])))) return;
    setPlan(p, x => { for (const o of [x.merge, x.reviewer, x.adder, ...ids.map(id => (x.agents || {})[id])]) if (o) delete o.ultracode; });
  }
  /* What a row says it runs on, before the attack: the model of its own, else (restOn) the one its conversation has, else the
     attack's. adding: the running attack's own, or what is picked for all you add. x: what its bot shows. */
  function runsAs(p, key, t, adding) {
    const own = ownAgent(p, key);
    return own ? { label: nameOn(own.a.short, own.effort && own.effort.label, own.code), own: true, x: { model: own.a.model, effort: own.effort ? own.effort.id : '', code: own.code }, title: own.own ? 'You picked it. Click to change it' : 'Claude\u2019s analysis picked it. Click to change it' } : restOn(p, key, t, adding);
  }
  function restOn(p, key, t, adding) {
    const th = t ? goesOnIn(p, t) : null;
    if (th) {
      const on = T3.runsNow(th);
      return { label: on.model ? nameOn(T3.agentFor(on.model), T3.effortName(on.effort), on.ultracode) : 'Its own model', x: { model: on.model, effort: on.effort, code: on.ultracode }, title: 'Its conversation goes on with the model it has. Click to pick another: it keeps all it knows' };
    }
    const title = (PARTS[key] ? PARTS[key].runs : 'It runs as the whole attack does. ') + 'Click to pick a model of its own';
    if (adding && key !== 'add' && ownAgent(p, 'add')) return { ...runsAs(p, 'add', null, true), own: false, title };
    const v = adding ? viewOf(here().a) : null, on = (v && v.on) || {};
    if (v) return { label: on.model ? nameOn(T3.agentFor(on.model), T3.effortName(on.effort), on.ultracode) : 'T3\u2019s default', x: on.model ? { model: on.model, effort: on.effort || '', code: !!on.ultracode } : { ...T3.pickOf(null, here().a.folder).x }, title };
    const at = T3.pickOf(forTasks(p), OpenInClaude.folderFor(p));
    return { label: at.short, x: at.x, title };
  }
  /* A model on a row or in the foot: its bot, and while open its list, floating at it. */
  const chipOf = (key, r, name) => { const on = st.agent === key; return Bots.button(r.x || {}, { open: on, 'data-key': 'ag-' + key, cls: 'atk-agent' + (r.own ? ' own' : ''), of: 'The model of ' + name, words: r.label, name: r.label, more: r.title,
    onclick: () => { st.agent = on ? '' : key; draw(); if (!on) focusIn('.atk-agents .oc-folder-opt.on') || focusIn('.atk-agents .oc-folder-opt'); } }); };
  function agentChip(key, r, name, list = null) {
    const btn = chipOf(key, r, name), box = st.agent === key && list ? list() : null;
    return [btn, box ? Bots.float(box, btn, back => { if (back) closeAgent(key); else { st.agent = ''; draw(); } }) : null];
  }
  const closeAgent = key => { st.agent = ''; draw(); focusIn('[data-key="ag-' + CSS.escape(key) + '"]'); };
  /* The list: the models, then the efforts, as Open in Claude's. A model picked leaves it open for its effort. */
  function agentList(cols) {
    const box = h('div', { class: 'atk-agents' }, cols.nodeType ? cols : T3.agentCols({ keys: 'al-', ...cols }));
    arrowKeys(box, '.oc-folder-opt');                          // the lists move with the arrows, as Open in Claude's do
    return box;
  }
  /* What every task runs on (all), and what Claude reads on (read): a pick as Open in Claude's, kept for the attack alone. */
  function pickChip(p, key, name) {
    const q = PICKS[key](p), f = OpenInClaude.folderFor(p), at = T3.pickOf(q, f);
    return agentChip(key, { label: at.short, x: at.x, title: (key === 'all' ? 'What every task runs on, but those with a model of their own. ' : 'What Claude reads them on. ') + 'Click to change it' }, name, () => agentList(T3.pickCols(q, f, { keys: 'al-',
      onModel: () => { if (T3.agentOf(q).provider) draw(); else closeAgent(key); }, onEffort: () => closeAgent(key) })));
  }
  /* A bot in the foot, between the words that say what it is for. */
  const pairOf = (word, chip, after = '') => h('span', { class: 'bt-pick' }, h('span', { class: 'bt-w' }, word), chip, after ? h('span', { class: 'bt-w' }, after) : null);
  /* A task's own, or the merges', the reviews' or what you add: as the rest first, then the models. An effort pressed first
     takes the model it runs on now with it. */
  function pickList(p, key, t, adding = false) {
    const own = ownAgent(p, key), rest = restOn(p, key, t, adding), now = own ? own.a : T3.resolve((rest.x || {}).model || ''), a = now.provider ? now : null, at = own ? (own.effort ? own.effort.id : '') : (rest.x || {}).effort || '';
    const label = PARTS[key] ? PARTS[key].as : t && goesOnIn(p, t) ? 'As it is' : 'As the attack', tip = PARTS[key] ? PARTS[key].tip : label === 'As it is' ? 'Its conversation keeps the model it has' : 'It runs on the attack\u2019s agent';
    const put = x => setPlan(p, plan => { if (x && key === 'add') x.to = here().a.id; if (PARTS[key]) { if (x) plan[PARTS[key].at] = x; else delete plan[PARTS[key].at]; } else { plan.agents = plan.agents || {}; if (x) plan.agents[key] = x; else delete plan.agents[key]; } });
    const code = own && own.code ? { ultracode: true } : {}, fit = m => (T3.effortsOf(m).some(e => e.id === at) ? at : (T3.effortOf(forTasks(p), m) || {}).id);
    return agentList({ rows: [{ id: '', label, title: tip, bot: (rest.x || {}).model || '' }, ...T3.AGENTS.filter(y => y.provider).map(y => ({ id: y.id, label: y.label, title: y.hint }))], on: own ? own.a.id : '', efforts: T3.effortsOf(a), effort: at,
      off: a ? null : { head: 'Effort', why: 'Pick a model first' },
      code: codeRow(a, !!(own && own.code), v => { put({ model: a.id, ...(at ? { effort: at } : {}), own: true, ...(v ? { ultracode: true } : {}) }); draw(); focusIn('.atk-agents [data-ultra]'); }),
      onModel: id => { put(id ? { model: id, effort: fit(T3.resolve(id)), own: true, ...code } : null); if (id) draw(); else closeAgent(key); },
      onEffort: id => { put({ model: a.id, effort: id, own: true, ...code }); closeAgent(key); } });
  }

  /* A row of the running attack, or its merges: what it runs on, changed there (F1: "The model on the row works for every
     task. The conversation goes on with all it knows, on the model you pick"). The watcher does it in T3. */
  function runningOnModel(key, z) {
    const s = tuned.get(inOne(runId(here().a), key)), id = (z && z.thread) || '';
    if (s && Date.now() - s.at < MOVE_MS) return { model: s.model, effort: s.effort, ultracode: s.ultracode };
    if (z && z.on && z.on.model) return { model: z.on.model, effort: z.on.effort || '', ultracode: !!z.on.ultracode };
    /* none picked for it nor for the attack: what its conversation runs on, begun on T3's default unless its task says other */
    return T3.runsNow(T3.keptThread(id) || { id, agent: 'default' });
  }
  function runChip(p, r, key, z, name, told) {
    const on = runningOnModel(key, z);
    return agentChip('run:' + key, { label: on.model ? nameOn(T3.agentFor(on.model), T3.effortName(on.effort), on.ultracode) : 'T3\u2019s default', x: on.model ? { model: on.model, effort: on.effort, code: on.ultracode } : T3.pickOf(null, r.a.folder).x,
      title: 'What it runs on. Click to change it: its conversation goes on with it from its next turn' }, name, () => runList(p, r, key, z, told));
  }
  function runList(p, r, key, z, name) {
    const id = 'run:' + key, on = runningOnModel(key, z), a = on.model ? T3.resolve(on.model) : null, cur = a && a.provider ? a : null;
    const send = async (m, e, done, code = on.ultracode && T3.offersCode(m)) => {
      if (!await T3.tune(runId(r.a), { do: 'agent', key, provider: m.provider, model: m.model, ...(e ? { effort: e } : {}), ...(code ? { ultracode: true } : {}) })) return;
      tuned.set(inOne(runId(r.a), key), { model: m.model, effort: e || '', ultracode: !!code, at: Date.now(), name });
      if (done) closeAgent(id); else draw();
    };
    const list = T3.effortsOf(cur), fit = m => { const es = T3.effortsOf(m); return (es.find(e => e.id === on.effort) || es.find(e => e.id === (T3.effortOf(forTasks(p), m) || {}).id) || es[0] || {}).id || ''; };
    return agentList({ rows: T3.AGENTS.filter(x => x.provider).map(x => ({ id: x.id, label: x.label, title: x.hint })), on: cur ? cur.id : '', efforts: list, effort: on.effort,
      off: cur ? null : { head: 'Effort', why: 'Pick a model first' }, code: codeRow(cur, !!on.ultracode, v => send(cur, on.effort, false, v)), onModel: x => { const m = T3.resolve(x); send(m, fit(m), false); }, onEffort: e => send(cur, e, true) });
  }
  /* The watcher's word on a model asked for: on it now, or why T3 would not, said once. */
  function saidModels(r, v) {
    for (const [k, s] of [...tuned]) {
      if (!k.startsWith(inOne(v.id, ''))) continue;
      const key = k.slice(v.id.length + 1), z = key === 'merge' ? v.merge : key === 'review' ? { on: v.reviewer } : v.tasks.find(t => t.key === key);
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
  /* Where the analysis stands: at it, asking you something, or its turn over with no waves sent. They can come a moment
     behind the end of its turn, so that is said once it has lasted, or at once when it ended a while ago. away: the
     watcher says nothing now. */
  const AT_IT = ['preparing', 'queued', 'starting', 'running'], LATE_MS = 6000;
  const endSeen = new Map(), workSeen = new Map();         // a reading's thread -> when the city first saw its turn over, and last saw it at work
  function reading(p) {
    const q = planOf(p).asked, w = q ? T3.watchedThread(q.thread) : null, now = Date.now();
    if (!q) return { busy: false };
    if (q.one) return readingOne(q);
    if (w && (w.status === 'waiting' || AT_IT.includes(w.status))) { endSeen.delete(q.thread); workSeen.set(q.thread, now); return { busy: true, asks: w.status === 'waiting' }; }
    if (!w && now - q.at < 90e3) return { busy: true };
    if (!w) return T3.watched() ? { busy: false, over: true } : { busy: true, away: true };
    if (!endSeen.has(q.thread)) { endSeen.set(q.thread, now); setTimeout(refresh, LATE_MS + 50); }
    return now - endSeen.get(q.thread) < LATE_MS && now - (w.updated || 0) < 60e3 ? { busy: true } : { busy: false, over: true };
  }
  /* A building's leader reading for an attack of its own (Take it from here), as the watcher says it: at it, asking you
     something, or its turn over before it said what it takes, with a button to carry on (halt). Over once the watcher has
     no such attack; one that started, or came to nothing, is taken in by takeRuns. */
  function readingOne(q) {
    const v = watchedRun(q.one.id), k = (v && v.one && v.one.pick) || {};
    if (!v) return Date.now() - q.at < 90e3 ? { busy: true } : T3.watched() ? { busy: false, over: true } : { busy: true, away: true };
    const on = movingNow(v.id, 'pick', k);
    return { busy: true, asks: k.state === 'asks', src: k, halt: on ? null : k.state === 'stuck' ? { word: 'Waiting on you', tone: 'ask', why: k.why, act: CARRY } : k.state === 'stopped' ? stoppedState(k, v, CARRY) : null };
  }
  function analyze() {
    const p = getProject(st.pid);
    if (!p || whyNotRead(p)) return;
    const list = toRead(p);
    ticks.set(p.id, { ids: [...st.picked] }); switched = Date.now(); st.agent = '';
    sendRead({ project: p, folder: OpenInClaude.folderFor(p), text: analysisText(p, list), title: 'Attack analysis: ' + p.name, kind: 'analysis', tasks: list.map(t => t.id), as: forRead(p) });
  }
  /* The analysis goes to T3, its building locked from here: pressed, or sent again once T3 is open (Send it, on one held
     while it was closed). */
  function sendRead(args) {
    const pid = args.project.id, ids = args.tasks || [], s = { at: Date.now(), ids, ...(args.add ? { add: args.add } : {}) };      // add: the running attack they are read for
    if (lockOf(args.project)) return Promise.resolve(false);
    sending.set(pid, s); after.delete(pid);
    if (s.add) draw(); else if (inView(pid)) { Analyzing.begin(); draw(); } else refresh();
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
      setPlan(p, plan => { plan.asked = { at: Date.now(), began: s.at, n: ids.length, tasks: ids, ...x, ...(s.add ? { add: s.add } : {}) }; delete plan.off; delete plan.adds; });
      refresh();
    } }).then(sent => { if (!sent) lost(); return sent; });
  }

  /* Take it from here, sent (75-oneclick.js): the click carries what the leader reads and a copy of every task it may take,
     so nothing in the Claude folder can start one by itself. The building is locked from here, its tasks on the case board,
     until the watcher says which of them it took (takeRuns). Its own branches end with the attack's name, so a second one on
     the same day never meets those of the first. */
  async function sendTake(p, { kind, tasks, read }) {
    const pid = p.id, folder = OpenInClaude.folderFor(p), id = newRun(), tail = '-' + id.slice(-4), agent = T3.agentOf(forTasks(p)), effort = agent.provider ? T3.effortOf(forTasks(p)) : null;
    if (!tasks.length || lockOf(p) || runningOn(p)) return false;
    const s = { at: Date.now(), ids: tasks.map(t => t.id), one: { id, kind } }, merge = ownAgent(p, 'merge');
    const doc = { attack: id, project: p.name, folder, ...(agent.provider ? { provider: agent.provider, model: agent.model, ...(effort ? { effort: effort.id } : {}) } : {}), ...(merge ? { merge: agentDoc(merge) } : {}),
      tasks: asker(p, folder, tasks, new Set())(tasks).map(x => ({ ...docOf(x), branch: x.fresh + tail })),
      one: { kind, branch: 'attack/' + dayOf() + '-' + slug(p.name) + tail, read, most: DB.city.oneMost, models: models().filter(a => !tooLight(a)).map(a => ({ provider: a.provider, model: a.id, efforts: effortsFrom(a).map(e => e.id) })) } };
    if (st.pid === pid) { ticks.set(pid, { ids: [...st.picked] }); st.agent = ''; }
    sending.set(pid, s); after.delete(pid); switched = Date.now();
    if (inView(pid)) { Analyzing.begin(); draw(); } else refresh();
    /* the list is back, as it was; what was wrong is said by whoever knows it */
    const lost = () => { if (sending.get(pid) !== s) return; if (inView(pid)) Analyzing.over('lift'); sending.delete(pid); refresh(); };
    const answer = got => {
      const q = getProject(pid), late = !!(got && got.late);
      if (s.off) { if (q && ((got && got.ok) || late)) T3.letGo(id); return; }          // cancelled before T3 had it: it ends as it starts
      if (!q || !((got && got.ok) || late)) { lost(); toast(String((got && got.error) || 'T3 did not start it.'), 'error'); return; }
      if (sending.get(pid) === s) sending.delete(pid);
      if (!recordsOf(q).some(a => a.id === id)) setPlan(q, x => { x.asked = { at: Date.now(), began: s.at, n: s.ids.length, tasks: s.ids, thread: String(got.thread || ''), env: String(got.env || ''), one: s.one }; delete x.off; });
      if (late) toast(String(got.error || 'No word from T3 yet.'), 'error');
      refresh();
    };
    if (!await T3.attack(doc, answer)) { lost(); return false; }
    if (!inView(pid)) toast('I\u2019m reading the open tasks. Then I start.', '', [{ label: 'Open the attack', run: () => open(getProject(pid)) }], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null });
    return true;
  }

  /* ---------- locked while Claude reads (his task "Analyze Lock state while analysing": "I need to lock the panel when
     analyzing ... you cannot do anything, but you can cancel the analysis and the T3 thread will stop and settle if you
     do"; Analyze Lock, Round 1) ----------
     From the press on Analyze until the waves are in, and only the building Claude reads (A2: "Only the building it
     reads"): its tasks are the case board, Analyze at the foot is Cancel, and nothing else there can be pressed. Other
     attacks and buildings stay open, and what was ticked is there on coming back. */
  const sending = new Map();                               // building id -> { at, ids }: Analyze pressed, until T3 has its conversation
  const ticks = new Map();                                 // building id -> { ids, add }: what was picked as it was pressed; add, the running attack those rows are to join
  const after = new Map();                                 // building id -> { text, picks, until }: what its leader says once it is over
  const cut = new Map();                                   // the thread of a reading you cancelled -> when: the work it was at is told nowhere
  const SAID_MS = 9000, AWAY_MS = 15 * 60e3, TWICE_MS = 600;
  let switched = 0;                                        // when Analyze last became Cancel or was itself again
  let showed = '';                                         // the building the panel last showed locked
  const twice = () => Date.now() - switched < TWICE_MS;    // a double click does not cancel what it just started
  const inView = pid => shown() && cur === 'new' && st.pid === pid;
  /* A building come back to, with what was ticked in it as Analyze was pressed. */
  const pickedIn = p => new Set(((ticks.get(p.id) || {}).ids || []).filter(id => p.todos.some(t => t.id === id && pickable(t))));
  function lockOf(p) {
    if (!p) return null;
    const s = sending.get(p.id), q = planOf(p).asked;
    if (s) return { at: s.at, ids: s.ids, n: s.ids.length, asks: false, one: !!s.one };
    const r = q ? reading(p) : null;
    if (!r || !r.busy || (r.away && Date.now() - (workSeen.get(q.thread) || 0) > AWAY_MS)) return null;
    const ids = q.tasks || p.todos.filter(pickable).map(t => t.id);
    return { at: q.began || q.at, ids, n: q.n || ids.length, thread: q.thread, env: q.env, asks: !!r.asks, one: !!q.one, halt: r.halt || null, src: r.src };
  }
  /* The same while its leader reads for an attack of its own: what it does next is start (The One-Click Attack, Round 2,
     part 3), and one that stopped says so beside its button. */
  function takeLine(lock) {
    const still = restsNow(), { halt } = lock;
    if (still) return still === 'closed' ? 'T3 is closed, so nothing moves until it is open.' : 'The T3 watcher on this PC has stopped, so nothing moves. The T3 setup starts it again.';
    if (lock.asks) return 'Claude has a question for us before it can pick.';
    if (halt) return halt.tone === 'out' ? 'We\u2019re out of usage. ' + endStop(halt.sub) : 'Claude stopped before it picked anything.';
    return 'Claude is reading ' + (lock.n === 1 ? 'the one open task' : lock.n === 2 ? 'both' : 'all ' + countWord(lock.n)) + '. Then we start.';
  }
  /* What its leader says while it is locked, and for a while after, until you pick something (M1, row 7). */
  function lockLine(p, lock) {
    if (lock && lock.one) return takeLine(lock);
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
    if (lock.one) { cancelTake(p, s); return; }
    sayAfter(p, 'Stopped, and its conversation is settled. Everything is as you left it.');
    Analyzing.over('lift');
    showed = ''; switched = Date.now();
    if (s) { s.off = true; sending.delete(p.id); } else stopRead(p, lock.thread);
    draw(true);                                                  // passive: what it ends with may be playing already
  }
  /* One whose leader reads for an attack of its own is ended by the watcher, and nothing of it is left: locked until it is
     asked, which T3 closed does not allow. */
  async function cancelTake(p, s) {
    const q = planOf(p).asked;
    if (s) { s.off = true; sending.delete(p.id); } else {
      if (!await T3.letGo(q.one.id)) return;
      cut.set(q.thread, Date.now() + 60e3);
      setPlan(p, x => { delete x.asked; x.off = q.one.id; });
    }
    sayAfter(p, 'Stopped, and its conversation is settled. Everything is as you left it.');
    if (inView(p.id)) Analyzing.over('lift');
    showed = ''; switched = Date.now();
    if (typeof ClaudeWork !== 'undefined') ClaudeWork.replace();
    draw(true);
  }
  /* Carry on, on a reading that stopped: asked of the watcher, and said at once until it moves. */
  async function readOn(p, lock) {
    const q = planOf(p).asked, id = q && q.one && q.one.id;
    if (!id || moving.has(inOne(id, 'pick')) || !await T3.goOn(id, 'pick')) return;
    moving.set(inOne(id, 'pick'), { at: Date.now(), sig: sigOf(lock.src || {}) });
    refresh();
  }
  /* Whatever it was at: waves it had sent already are not taken (off), and its turn's end is not told. */
  function stopRead(p, thread, soon = 0) {
    cut.set(thread, Date.now() + soon);
    setPlan(p, x => { delete x.asked; x.off = thread; });
    T3.stopThread(thread, 'the analysis of ' + p.name);
    if (typeof ClaudeWork !== 'undefined') ClaudeWork.replace();
  }
  const wasCut = s => !!s.thread && (s.since || s.at) <= (cut.get(s.thread) || 0);
  /* The panel is drawn, locked or not: one it showed locked, whose turn ended with no waves, stopped by itself. */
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
    const time = h('span', { class: 'atk-lock-time', 'aria-hidden': 'true' }, clockOf(lock.at)), halt = lock.asks ? null : lock.halt;
    clearInterval(clockT); clockT = setInterval(() => { if (time.isConnected) time.textContent = clockOf(lock.at); else clearInterval(clockT); }, 1000);
    return h('div', { class: 'atk-col atk-tasks' }, h('div', { class: 'atk-h-row' }, h('h3', { class: 'atk-h' }, 'Tasks', h('span', { class: 'atk-h-of', dir: 'auto' }, p.name)),
      h('span', { class: 'atk-lock' + (lock.asks || halt ? ' asks' : '') }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 14) }),
        h('span', { role: 'status', title: halt && halt.why ? halt.why : null }, lock.asks ? 'Claude asks you something' : halt ? halt.word : 'Claude is reading ' + plural(lock.n, 'task', 'tasks')), time,
        halt && halt.act ? h('button', { class: 'btn btn-small atk-act', type: 'button', 'data-key': 'read-on', title: 'Claude goes on reading, in the same conversation', onclick: () => readOn(p, lock) }, halt.act.label) : null,
        lock.asks ? h('button', { class: 'btn btn-small atk-answer', type: 'button', 'data-key': 'answer', title: 'Opens its conversation, to answer it', onclick: () => talk(p, lock.env, lock.thread) }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('t3', 13) }), 'Answer it')
          : openIn(p, lock.env, lock.thread))),
      halt && halt.why ? h('p', { class: 'atk-state-why atk-lock-why', dir: 'auto' }, halt.why) : null,
      Analyzing.board(p.id + ':' + lock.at));
  }
  /* Who watches, on the foot's top line, for Walkers: the leader's small figure, and the longer it takes, the more come by
     (M1, row 5). It waves its hand as the waves come. */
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
  /* Its list: what Claude may not suggest is gray and struck through, as the pointer or the focus moves and as it is picked,
     with the same in words under it (his note: "so when I hover on the model, everything else that won't be suggested must
     be strike through and gray"). */
  function leastList() {
    const m = least(), put = x => { DB.city.analyzeMin = { ...DB.city.analyzeMin, ...x }; persistSoon(); }, all = models(), and = (l, w) => (l.length > 1 ? l.slice(0, -1).join(', ') + ' ' + w + ' ' + l[l.length - 1] : l[0]);
    const box = agentList({ heads: ['Lightest model', 'Lowest effort'], rows: all.map(a => ({ id: a.id, label: a.label, title: 'Claude picks nothing lighter than ' + a.short })), on: m.a.id, efforts: T3.EFFORTS, effort: m.effort,
      onModel: id => { put({ model: id }); draw(); }, onEffort: id => { put({ effort: id }); closeAgent('least'); } });
    const says = h('p', { class: 'atk-least-says' }), name = a => a.short.replace(/ [\d.]+$/, '');
    const show = at => {
      const a = (at && at.dataset.agent && all.find(x => x.id === at.dataset.agent)) || m.a, e = (at && at.dataset.effort) || m.effort, i = all.indexOf(a), k = step(e), last = T3.EFFORTS.length - 1, never = all.slice(i + 1);
      for (const b of $$('.oc-folder-opt', box)) b.classList.toggle('out', b.dataset.agent ? all.findIndex(x => x.id === b.dataset.agent) > i : step(b.dataset.effort) < k);
      says.textContent = 'Claude may suggest ' + and(all.slice(0, i + 1).map(name), 'or') + ', at ' + (k === last ? 'Max only' : k ? T3.effortName(e) + ' or higher' : 'any effort') + '.' + (never.length ? ' Never ' + and(never.map(name), 'or') + ', at any effort.' : '');
    };
    const on = e => show(e.target.closest('.oc-folder-opt'));
    box.append(says); box.addEventListener('mouseover', on); box.addEventListener('focusin', on); box.addEventListener('mouseleave', () => show(null));
    show(null);
    return box;
  }
  /* What Claude is asked: enough by itself for a skill from before this version, whose references/analysis.md says more.
     r: the running attack these are added to (his task "Make the attacks always waves": "I would love to be able to analyze
     "adding tasks""). It reads them with what the attack builds, and sends waves of them alone, in the change it always
     sends: each names what it waits for, a task of the attack too, and the city places it in the waves to come. */
  function analysisText(p, list, r = null) {
    const plan = planOf(p), cap = Math.max(300, Math.floor(90000 / list.length)), n = list.length;
    const hand = o => (o && o.own ? o.a.label + (o.effort ? ', ' + o.effort.label : '') + (o.code ? ', Ultracode' : '') + ', picked by hand: leave it out of your answer' : '');
    const L = ['# Attack analysis: ' + p.name, 'Project: ' + p.name, ...(leaderLine(p) ? [leaderLine(p)] : []), '',
      (r ? 'An attack on this building is running, in waves built one after another, and I want to add ' + (n === 1 ? 'this task' : 'these ' + n + ' tasks') + ' to it. Read ' + (n === 1 ? 'it' : 'them together') + ' with what the attack builds, listed below, and say what ' + (n === 1 ? 'it' : 'each') + ' should wait for: a task of the attack, or another one I add.'
        : 'Read these ' + n + ' tasks together, before any of them is built, and say which belong in one attack and which should wait for others.')
        + ' An attack builds several tasks at once, each in its own copy of the folder, so none of them sees what the others build until they are merged. Follow the nullovation-city skill\'s references/analysis.md. Read as much of the project as it takes, change nothing in it, and start none of the tasks.', '',
      'What counts is what the tasks are, not whether two of them change the same file: a task waits for another only when it cannot be built without what that one makes, when that one decides how it looks or works, or when both settle the same question. Being tested in the same place, being easier or safer later, or a round that still waits for my answers is no reason to wait.', '',
      (r ? 'Put the tasks I add in waves among themselves, none of the attack\'s own with them: the first holds what waits for nothing, or only for tasks of the attack, and every other task goes in the wave right after the last one of mine it waits for, with at most ' + PICK_MAX + ' tasks in a wave. A task says what it waits for under after, by its id: another task I add, or a task of the attack. The city then puts each in the attack\'s waves to come, after every wave that holds a task it waits for, and never in the wave at work. Each later wave says why it needs the one before it, so I can follow the order. Pick a model and effort for each task by its size, with the strongest for the heavy builds.'
        : 'Put them in waves to build one after another: what waits for nothing goes in the first wave, and every other task in the wave right after the last one it waits for, with at most ' + PICK_MAX + ' tasks in a wave. Each later wave says why it needs the one before it, so I can follow the order. Pick a model and effort for each task by its size, with the strongest for the heavy builds and for the merges.'), '',
      'Say of each task whether a second Claude should review it once it is done, and why in a few plain words: yes for a new feature, a big change, or one that could break what already works; no for a small fix, words or looks that one glance settles.' + (r ? '' : ' And whether the final result, everything together, is worth one more look just before the push.'), '',
      '## Models T3 offers, strongest first', ...models().filter(a => !tooLight(a)).map(a => '- ' + a.id + ' (' + a.short + '): ' + effortsFrom(a).map(e => e.id).join(', ')),
      'Pick only from these: the least I allow is ' + leastWords() + '.',
      ...(!r && hand(ownAgent(p, 'merge')) ? ['The merges: ' + hand(ownAgent(p, 'merge')) + '.'] : [])];
    const far = r ? [] : wavesOf(p).filter(w => w.todos.length);
    if (far.length) L.push('', '## The waves so far' + (plan.hand ? ', ' + (plan.hand === 'made' ? 'made' : 'changed') + ' by me' : ''), ...far.map(w => w.n + '. ' + w.name + ': ' + w.todos.map(t => t.text).join('; ')));
    if (r) {
      const { a } = r, row = (t, more = '') => '- ' + t.text + more + ', ' + TASK_ID_LINE + t.id;
      L.push('', '## The attack so far');
      for (const w of a.waves.filter(y => !y.end)) {
        const rows = w.at ? inIt(a).filter(x => x.w === w.id).map(x => ({ t: taskOf(p, x), x })).filter(o => o.t).map(o => row(o.t, o.x.merged ? ' (merged already)' : '')) : waveTasks(p, w).map(t => row(t));
        if (rows.length) L.push('', 'Wave ' + w.n + (w.name ? ', ' + w.name : '') + (w.at ? ', at work now:' : ', to come:'), ...rows);
      }
    }
    L.push('', r ? '## The tasks I add' : '## The tasks');
    for (const t of list) {
      const ms = p.milestones.find(m => m.id === t.milestoneId), d = Pictures.forClaude((t.description || '').trim()), own = hand(ownAgent(p, t.id));
      L.push('', '### ' + t.text, TASK_ID_LINE + t.id, ...(ms ? ['Milestone: ' + ms.name] : []), ...(t.round ? ['Its wizard round, ' + t.round.title + ': ' + roundWords(roundState(t)) + (t.round.file ? ', in ' + t.round.file : '')] : []),
        ...(needWords(t) ? [needWords(t)] : []), ...(leftWork(t) ? [leftForClaude(t)] : []), ...(own ? ['Its model: ' + own + '.'] : []),
        d ? (d.length > cap ? d.slice(0, cap) + ' \u2026 (cut short here: the city\'s summary has the whole of it)' : d) : 'No description yet.');
    }
    L.push('', '## When you finish', 'Send Nullovation City an update with the nullovation-city skill, holding one attack-groups change, which carries ' + (r ? 'the waves of the tasks I add' : 'the waves') + ', every task by its id as above, with its title:', '',
      '{ "do": "attack-groups", "groups": [ { "name": "<what the wave gives, in a few words>", "needs": "<why it needs the wave before it, in one plain sentence>", "tasks": [ { "task": "<title>", "taskId": "<its id>", "after": ["<the id of a task ' + (r ? 'it waits for' : 'in an earlier wave it waits for') + '>"], "why": "<why it waits, in a few plain words>", "model": "<an id from the list>", "effort": "<one of its efforts>", "review": { "on": true, "why": "<why it is worth a review, or why not>" } } ] } ]' + (r ? '' : ', "merge": { "model": "<id>", "effort": "<effort>" }, "final": { "on": true, "why": "<the same, for everything together>" }') + ' }', '',
      'Leave out needs on the first wave, and after and why on a task that waits for nothing. ' + (r ? 'Every task I add goes in one wave, and no task of the attack is in any.' : 'Every task above goes in one wave.') + ' No other change in the update, and no commit message. Say in your reply, in a few lines, what made you put them this way.');
    return L.join('\n');
  }
  /* What a change with waves holds, of the building's open tasks: the waves, each task once, by its id, else its title, with
     what it waits for, which names either; the model of each, raised to the least Claude may pick, one you picked by hand
     staying yours; and what it says is worth a review, one you picked or left out by hand staying as you left it, with what
     it says behind the ?. fits: the tasks it may name. */
  function sortedBy(p, c, fits = () => true) {
    const find = x => ClaudeInbox.taskNamed(p, x), seen = new Set(), agents = {}, waves = [];
    for (const [id, x] of Object.entries(planOf(p).agents || {})) { const t = p.todos.find(y => y.id === id); if (t && x.own && !t.done) agents[id] = x; }
    const asked = x => (x && typeof x.model === 'string' && x.model ? atLeast({ model: x.model.trim(), effort: x.effort }) : null);
    const looks = Object.fromEntries(Object.entries(planOf(p).looks || {}).filter(([, x]) => x.own).map(([k, x]) => [k, { on: x.on, own: true }]));
    const look = (id, x) => { if (x && typeof x === 'object' && typeof x.on === 'boolean') looks[id] = { on: x.on, said: x.on, why: x.why, ...(looks[id] || {}) }; };
    for (const g of (Array.isArray(c.groups) ? c.groups : []).slice(0, WAVES_MAX)) {
      const tasks = [];
      for (const x of g && Array.isArray(g.tasks) ? g.tasks : []) {
        const row = typeof x === 'string' ? { task: x } : x || {}, t = find(row);
        if (!t || seen.has(t.id) || !fits(t)) continue;
        seen.add(t.id);
        const after = [].concat(row.after || []).map(find).filter(y => y && y !== t).map(y => y.id);
        tasks.push({ id: t.id, ...(after.length ? { after, why: row.why } : {}) });
        if (asked(row) && !(agents[t.id] && agents[t.id].own)) agents[t.id] = asked(row);
        look(t.id, row.review);
      }
      if (tasks.length) waves.push({ name: String(g.name || '').trim(), needs: g.needs, tasks });
    }
    return { waves, agents, looks, seen, asked, look };
  }
  /* The waves Claude sent (the inbox's attack-groups): kept in place of the ones before, their models with them; his own,
     made or changed by hand, are kept beside them to bring back (B2). A task it names that is not open here is left out; a
     model you picked by hand stays yours. Null when nothing fits, or when a reading you cancelled sent them. */
  function takeWaves(p, c, thread = '') {
    if (thread && planOf(p).off === thread) return null;
    const q = planOf(p).asked, more = q && q.add && (!thread || thread === q.thread) ? moreRun(p) : null;
    if (more) return takeMore(more, c);                          // read for its running attack: they go in its waves to come
    const { waves, agents, looks, seen, asked, look } = sortedBy(p, c);
    if (!waves.length) return null;
    look('final', c.final);
    const own = planOf(p).merge, at = Date.now(), lock = lockOf(p);
    /* the city is done with the analysis's conversation: it settles once Claude's turn there ends. Waves sent from a
       conversation of your own leave it alone */
    const read = planOf(p).asked && planOf(p).asked.thread;
    if (read && (!thread || thread === read)) T3.settleThread(read, true, 'the analysis of ' + p.name);
    for (const x of [st, ...kept.values()]) if (x.pid === p.id) { x.byMs = null; x.folds.clear(); }
    after.delete(p.id);                                          // it stopped, its leader said, and here they are
    if (lock) {
      sayAfter(p, sortedInto(waves.length, waves[0].name || 'Wave 1'));
      if (inView(p.id)) { waveAt = performance.now(); Analyzing.over('end', waves.flatMap(w => w.tasks.flatMap(t => (t.after || []).map(id => [t.id, id])))); }
      sending.delete(p.id); showed = '';
    }
    setPlan(p, plan => {
      if (plan.hand && plan.waves) plan.was = { waves: plan.waves, at: plan.at, hand: plan.hand };
      Object.assign(plan, { waves, at, agents, looks }); delete plan.hand; delete plan.asked;
      if (!(own && own.own)) plan.merge = asked(c.merge);
    });
    if (after.has(p.id)) after.get(p.id).picks = st.picked.size;  // a tick that went with its task's place is not one you pressed
    return { at, n: waves.length, tasks: seen.size };
  }

  /* ---------- Analyze, for what is added to a running attack (his task "Make the attacks always waves": "Also I would love
     to be able to analyze "adding tasks" for that analysis though, the block will not block the entire screen, it will use
     the one with blue scanning of tasks in the mock") ----------
     In Add more of its tasks, beside its button: Claude reads the tasks ticked there, or all of them with none ticked, with
     what the attack builds, and says what each waits for. Only those rows are locked while it reads, blue under a beam of
     light (75-scanning.js); the attack and the rest of the panel go on as they are. Its waves go in the attack's waves to
     come, never in the one at work, which starts Claude: that takes his own press. */
  const moreRun = p => { const q = planOf(p).asked, r = q && q.add ? runOf(p) : null; return r && r.a.id === q.add ? r : null; };
  /* the building's other open tasks, by milestone: those no wave of the attack has, one let go of too, to take up again */
  function moreOf({ p, a }) {
    const taken = new Set([...inIt(a), ...laterOf(a).flatMap(w => w.tasks)].map(x => x.id));
    return byMilestone(p, t => isOpenTask(t) && !taken.has(t.id));
  }
  function readMore(r) { const can = moreOf(r).flatMap(g => g.todos).filter(pickable), picked = can.filter(t => st.picked.has(t.id)); return picked.length ? picked : can; }
  function moreLock(r) {
    const s = sending.get(r.p.id), q = planOf(r.p).asked;
    return (s ? s.add === r.a.id : !!q && q.add === r.a.id) ? lockOf(r.p) : null;
  }
  function whyNotMore(r) {
    if (blocked()) return blocked();
    if (lockOf(r.p) || (planOf(r.p).asked && reading(r.p).busy)) return 'Claude is reading its tasks already';
    if (!canSort(r.a)) return OLD_T3;
    return readMore(r).length ? '' : 'Every unfinished task of it is in the attack';
  }
  function analyzeMore() {
    const r = here();
    if (!r || r.a.one || whyNotMore(r)) return;
    const { p, a } = r, list = readMore(r);
    switched = Date.now(); st.agent = '';
    sendRead({ project: p, folder: a.folder, text: analysisText(p, list, r), title: 'Attack analysis: ' + p.name, kind: 'analysis', tasks: list.map(t => t.id), add: a.id, as: forRead(p) });
  }
  /* The panel is drawn: a row Claude reads is not ticked, so no press adds it meanwhile, and once the rows are free its tick
     is back, however the reading ended: cancelled, not taken by T3, or its turn over with no waves (his task "Give the
     ticks back when Claude stops reading without an answer": "the rows are free again but the ticks are gone, so you tick
     them all again to retry"). One that reads on after that, told to in T3, has them again. */
  function moreSeen(r) {
    const { p, a } = r, lock = moreLock(r), had = ticks.get(p.id), held = had && had.add === a.id ? had.ids : [];
    if (lock) {
      const on = lock.ids.filter(id => st.picked.has(id));
      if (on.length) ticks.set(p.id, { ids: [...new Set([...held, ...on])], add: a.id });
      for (const id of on) st.picked.delete(id);
    } else if (held.length) {
      for (const t of moreOf(r).flatMap(g => g.todos)) if (held.includes(t.id) && pickable(t)) st.picked.add(t.id);
      ticks.delete(p.id);
    }
  }
  /* Cancel: Claude stops, its conversation settles, and the rows are as they were, ticks and all (moreSeen). */
  function cancelMore(r) {
    const { p } = r, lock = moreLock(r), s = sending.get(p.id);
    if (!lock) return;
    switched = Date.now();
    if (s) { s.off = true; sending.delete(p.id); } else stopRead(p, lock.thread);
    draw(); focusIn('[data-key="more-read"]');
  }
  /* What it sent: only tasks it was asked about, which no wave of the attack has by now. They are kept with the building's
     waves, which say what each waits for and go on holding them should the attack end first, and are then put in the
     attack's waves to come (putMore). In an attack that starts its waves by itself they would start with no press of his,
     on what a file in the Claude folder says: those wait in Add more for Add them, until its waves no longer do (putHeld).
     Nothing for the leader's news: the panel says it, and a toast elsewhere. */
  function takeMore(r, c) {
    const { p, a } = r, q = planOf(p).asked, ok = new Set(q.tasks || []), has = new Set([...inIt(a), ...laterOf(a).flatMap(w => w.tasks)].map(x => x.id));
    const { waves, agents, looks, seen } = sortedBy(p, c, t => pickable(t) && ok.has(t.id) && !has.has(t.id));
    if (!waves.length) return null;
    if (q.thread) T3.settleThread(q.thread, true, 'the analysis of ' + p.name);
    sending.delete(p.id); ticks.delete(p.id);
    for (const id of seen) untick(p, id);                        // ticked again since it stopped
    const holds = startsAlone(a);
    setPlan(p, x => {
      const had = (x.waves || []).map(w => ({ ...w, tasks: w.tasks.filter(y => !seen.has(y.id)), full: w.tasks.length })).filter(w => w.tasks.length || !w.full).map(({ full, ...w }) => w);
      x.waves = [...had, ...waves].slice(-WAVES_MAX); x.at = x.at || a.at;      // what the attack merged counts as built for them
      for (const id of seen) { if (agents[id]) x.agents = { ...x.agents, [id]: agents[id] }; if (looks[id]) x.looks = { ...x.looks, [id]: looks[id] }; }
      x.adds = { attack: a.id, at: Date.now(), tasks: [...seen] };
      delete x.asked;
    });
    const n = seen.size, said = 'Claude sorted ' + plural(n, 'task', 'tasks') + ' for the attack on ' + p.name + '. ';
    if (seesRun(a)) Scanning.over();
    if (holds) { if (!seesRun(a)) toast(said + 'They wait for you to add them.', '', [{ label: 'Open the attack', run: () => open(p) }], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null }); }
    else {
      const to = putMore(r);
      if (!seesRun(a) && to.length) toast(said + (to.length === 1 ? 'In wave ' + to[0] + ', to come.' : 'In waves ' + to.slice(0, -1).join(', ') + ' and ' + to[to.length - 1] + ', to come.'), '', [{ label: 'Open the attack', run: () => open(p) }], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null });
    }
    refresh(true);
    return null;
  }
  const seesRun = a => shown() && cur === a.id;               // the panel shows this attack
  const startsAlone = a => !!a.auto && !between(a);           // its waves to come start with no press of his
  const untick = (p, id) => { for (const x of [st, ...kept.values()]) if (x.pid === p.id) x.picked.delete(id); };   // in a wave to come now, which no press of Add starts, looked at or not
  /* What was sorted waits for Add them only while the waves would start by themselves (his task "Put the sorted tasks in
     when Auto start waves is turned off"). Turned off, here or in another tab, or with the next wave waiting for him,
     nothing starts without his press: they go in the waves to come, as they do in any other attack. */
  const putHeld = r => { if (!r.a.end && !startsAlone(r.a) && addsOf(r).length) putMore(r); };
  /* the waves an analysis sorted for a running attack, not put in it yet: each with its tasks still open and outside it */
  function addsOf({ p, a }) {
    const x = planOf(p).adds;
    if (!x || x.attack !== a.id) return [];
    const ids = new Set(x.tasks), has = new Set([...inIt(a), ...laterOf(a).flatMap(w => w.tasks)].map(y => y.id));
    return (planOf(p).waves || []).map(w => ({ ...w, tasks: w.tasks.filter(y => { const t = p.todos.find(z => z.id === y.id); return ids.has(y.id) && !has.has(y.id) && !!t && pickable(t); }) })).filter(w => w.tasks.length);
  }
  /* Into the attack's waves to come, from what each waits for: the first of them, or later by as many waves as Claude put
     before it among those it sorted, and always after a wave that holds a task it waits for. A wave that is full passes it
     on, and past the last one it gets a wave of its own, by the name and the reason Claude gave. Returns the numbers of the
     waves that took some. */
  function putMore(r) {
    const { p, a } = r, sets = addsOf(r), was = waveState(a), at = new Map(), to = new Set();
    setPlan(p, x => { delete x.adds; });
    a.waves.forEach((w, i) => { for (const y of w.tasks || []) at.set(y.id, i); });
    const next = a.waves.findIndex(w => !w.at), first = next < 0 ? a.waves.length : next;
    sets.forEach((g, k) => {
      for (const y of g.tasks) {
        const t = p.todos.find(z => z.id === y.id);
        let i = Math.max(first + k, ...(y.after || []).filter(id => at.has(id)).map(id => at.get(id) + 1));
        while (a.waves[i] && waveTasks(p, a.waves[i]).length >= PICK_MAX) i++;
        if (i >= a.waves.length) {
          i = a.waves.length;
          if (i >= WAVES_MAX) i--;                              // no room for one more: the last one has it
          else a.waves.push({ id: newRun(), n: Math.max(...a.waves.map(w => w.n)) + 1, name: g.name || '', ...(k && g.needs ? { needs: g.needs } : {}), tasks: [] });
        }
        a.waves[i].tasks.push({ id: t.id, title: t.text.slice(0, 200), ...outOf(p, t.id) });
        at.set(t.id, i); to.add(a.waves[i].n); untick(p, t.id);
      }
    });
    if (!to.size) return [];
    changed(p, { touch: false });
    if (a.auto && !between(a)) tellWaves(r, was);
    Reviews.tellWhole(r);
    return [...to].sort((x, y) => x - y);
  }
  /* His waves back in the place of Claude's, and the waves let go of, each with what it was, for the toast's Undo: the
     models picked by hand stay. */
  function changePlan(p, edit) {
    const had = JSON.parse(JSON.stringify(planOf(p))), inOne = x => new Set((x.waves || []).flatMap(w => w.tasks.map(t => t.id)));
    setPlan(p, edit);
    /* a task that leaves its wave, with more waves left, leaves the attack: only one you tick in no wave goes with the first */
    if (st.pid === p.id && (planOf(p).waves || []).length) { const now = inOne(planOf(p)); for (const id of inOne(had)) if (!now.has(id)) st.picked.delete(id); }
    st.folds.clear();
    if (Analyzing.busy()) Analyzing.drop();                      // a press: the board that ends makes way
    refresh();
    /* Claude may have been asked to read them since: that goes on */
    return () => { const { asked, off } = planOf(p); p.attackPlan = { ...had, asked, off }; if (!asked) delete p.attackPlan.asked; if (!off) delete p.attackPlan.off; changed(p, { touch: false }); if (Analyzing.busy()) Analyzing.drop(); refresh(); };
  }
  const bringBack = p => changePlan(p, x => { const { was } = x; delete x.was; delete x.hand; Object.assign(x, was); });
  const dropWaves = p => changePlan(p, x => { for (const k of ['waves', 'at', 'hand', 'was', 'auto']) delete x[k]; for (const k of ['agents', 'looks']) x[k] = Object.fromEntries(Object.entries(x[k] || {}).filter(([, a]) => a.own)); if (x.merge && !x.merge.own) delete x.merge; });
  /* Delete on what its leader says Claude sent: his own waves are back, if they took their place. Returns what to say, and
     its Undo. */
  function undoWaves(p) {
    const his = !!planOf(p).was, undo = (his ? bringBack : dropWaves)(p);
    return { say: his ? 'Your own waves of ' + p.name + ' are back.' : 'Let the waves of ' + p.name + ' go.', undo };
  }

  /* ---------- Extra review (1.0.24, his task "Add Extra review to an attack"; Better Attack System, Brainstorm 1: "it just
     suggests critical tasks, and we fix these, the rest are a report that I can turn into a task. and it arrives once (we
     don't keep looping) also, this will be called []Extra review"; Extra Review, Rounds 1 and 2) ----------
     Its button beside Attack (75-reviews.js), one for the whole attack, kept on the building as you left it. In a running
     attack it is that attack's, for the tasks not reviewed yet; one whose review stopped goes on without it once it is off. */
  const boxAt = new Map();                                   // run id -> when its box was last changed: the watcher's word waits for it
  const reviewing = () => T3.able('reviewing');
  const boxOn = (p, r) => !!(r ? r.a.review : planOf(p).review);
  function reviewBox(p, r) {
    const v = r ? viewOf(r.a) : null;
    return h('span', { class: 'atk-extra' }, Reviews.button(p, r, boxAt), moreBtn('extra', '?', 'What Extra review is'), boxOn(p, r) && reviewing() && v ? runChip(p, r, 'review', { on: v.reviewer }, 'the reviews', 'The next review') : null);
  }
  /* a small round button that opens what it explains, in place */
  const moreBtn = (what, sign, name) => h('button', { class: 'set-more', type: 'button', 'data-key': 'more-' + what, 'aria-expanded': String(opened.has(what)), 'aria-label': name, title: name, onclick: () => flip(what) }, sign);
  const flip = what => { if (!opened.delete(what)) opened.add(what); draw(); return opened.has(what); };

  /* A place in the code, in the building's folder: a click opens it as a folder link does. Anything that is not a plain path
     in there stays words. */
  function placeEl(a, place) {
    const m = place.match(/^([^:*?"<>|]+?)(?::(\d+(?:-\d+)?))?$/), path = m ? m[1].replace(/\//g, '\\') : '';
    if (!path || !a.folder || /^\\|(^|\\)\.\.(\\|$)/.test(path)) return h('span', { class: 'rv-place', dir: 'ltr' }, place);
    const to = linkTarget({ url: a.folder.replace(/\\+$/, '') + '\\' + path, label: place });
    return h('a', { class: 'rv-place', dir: 'ltr', href: to.href, target: to.blank ? '_blank' : null, rel: 'noopener', title: to.title, onclick: linkClick(to) }, place);
  }

  /* ---------- I read the code first (his task "Attack System for building real apps": "when I am doing a real project,
     I'd like to read the code for the branches I created"; Reading an Attack's Code, Round 1) ----------
     A box beside Extra review, kept on the building as you left it, off until ticked. With it each finished task is merged
     into the building's folder and waits there, not committed (A1: "In the folder, before the commit"): its row says how
     much it changed and has Commit it, with Claude's notes for reading it one press away (C1: its size, a reading order,
     Claude's doubts, how to try it). What you want changed you ask Claude for in the merge conversation (A1a). In a
     running attack the box is that attack's, for the merges still to come. */
  const firstAt = new Map();                                 // run id -> when its box was last changed: the watcher's word waits for it
  const readsFirst = () => T3.able('readFirst');
  const FIRST_TIP = 'Each finished task is merged into your folder and waits there, not committed, until you have read it and press Commit it. One at a time: the next one waits for it';
  const firstOn = (p, r) => !!(r ? r.a.readFirst : planOf(p).readFirst);
  function readBox(p, r) {
    const on = firstOn(p, r), can = readsFirst();
    return h('span', { class: 'atk-extra' }, h('label', { title: can ? FIRST_TIP : 'Run the T3 setup again first, in Settings, Links' },
      h('input', { id: 'atkFirst', type: 'checkbox', class: 'cb', checked: on, disabled: !can && !on, onchange: async e => {
        const now = e.target.checked;
        if (!r) setPlan(p, x => { if (now) x.readFirst = true; else delete x.readFirst; });
        else if (await T3.tune(runId(r.a), { do: 'readFirst', on: now })) { firstAt.set(runId(r.a), Date.now()); if (now) r.a.readFirst = true; else delete r.a.readFirst; changed(p, { touch: false }); }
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
      m.thread && v.env ? h('p', { class: 'rv-talk' }, talkBtn(p, v.env, m.thread, 'Opens the merge conversation: ask Claude there for what you want changed')) : null));
    Panel.open(x.title, body, 'cr rv', { above: h('p', { class: 'pv-task-ms' }, iconEl('book', 14), 'In your folder, not committed' + (rd.version ? ', as ' + rd.version : '') + (sizeWords(rd) ? ': ' + sizeWords(rd) + '.' : '.')),
      onClose: () => setTimeout(() => { if (lostFocus()) focusIn('[data-key="' + CSS.escape(notesKey(a, x)) + '"]'); }, 0) });   // the panel was drawn again under it
  }

  /* ---------- starting it ---------- */
  const helperName = id => String(id).replace(/[^A-Za-z0-9_-]/g, '').slice(-40) || 'task';     // as the T3 helper takes a name
  const keyOf = (t, used) => { let k = helperName(t.id); while (used.has(k)) k = ('x' + k).slice(-40); used.add(k); return k; };
  const slug = s => String(s).toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40).replace(/-+$/, '') || 'task';
  const dayOf = (d = new Date()) => d.getFullYear() + String(d.getMonth() + 1).padStart(2, '0') + String(d.getDate()).padStart(2, '0');
  function branchOf(t, key) {
    return 'attack/' + dayOf() + '-' + slug(t.text) + '-' + (key.toLowerCase().replace(/[^a-z0-9]/g, '').slice(-4) || 'x');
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
  const newRun = () => 'a' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  async function go() {
    const p = getProject(st.pid), r = here(), adding = !!r && r.p === p, all = p ? ticked(p.todos) : [], sets = p && !adding ? picks(p) : [];
    const tasks = sets.length ? sets[0].todos : all;           // the first wave ticked, with what is ticked in none; the rest go one after another (never "all of them at once")
    if (!p || !tasks.length || blocked() || (adding ? between(r.a) : oneOnly() || runningOn(p) || whyNot(p))) return;
    if (adding) { st.picked.clear(); st.agent = ''; opened.delete('add'); return start(p, r.a, tasks, true); }
    const id = newRun(), now = Date.now();
    const rec = { id, at: now, folder: OpenInClaude.folderFor(p), tasks: [], ...(boxOn(p, null) && reviewing() ? { review: true } : {}), ...(Reviews.looking() && Reviews.planned(p, 'final') ? { final: true } : {}), ...(firstOn(p, null) && readsFirst() ? { readFirst: true } : {}),       // Extra review, and I read the code first, for all of it
      /* always in waves, what starts now the first of them, so more can follow while it runs */
      waves: sets.map((w, i) => ({ id: i ? newRun() : id, n: w.n, name: w.own, ...(i && w.needs ? { needs: w.needs } : {}), ...(w.look ? { look: true } : {}), ...(i ? { tasks: w.todos.map(t => ({ id: t.id, title: t.text.slice(0, 200), ...outOf(p, t.id) })) } : { at: now }) })),
      ...(sets.length > 1 && planOf(p).auto && tuning() ? { auto: true } : {}) };
    const own = sets.length === 1 && sets[0].look;             // one wave alone is the attack: looked at together, it is its final result
    if (own && Reviews.looking()) rec.final = true;
    p.attacks = [...recordsOf(p), rec];
    keepLast(p);
    if (planOf(p).looks && planOf(p).looks.final && !planOf(p).looks.final.own) setPlan(p, x => { delete x.looks.final; });      // it was said of these
    cur = lastAt = id; picking = false; st.folds.clear(); kept.delete('new');      // its own part takes the place of the picking
    st.picked.clear(); st.agent = '';
    return start(p, rec, tasks);
  }
  /* The next wave of an attack that waits for you, on Start wave 2 (A1), with its tasks as they are now. */
  function startNext() {
    const r = here(), w = r && between(r.a) ? laterOf(r.a)[0] : null;
    if (!w || whyNotNext(r)) return;
    const tasks = waveTasks(r.p, w).filter(pickable), had = w.tasks;
    Object.assign(w, { id: newRun(), at: Date.now() });        // never the id the watcher may have tried
    delete w.tasks; delete w.why;
    st.folds.clear(); sure = '';
    start(r.p, r.a, tasks, false, had);
  }
  function whyNotNext({ p, a }) {
    const f = T3.folderState(a.folder), n = waveTasks(p, laterOf(a)[0]).filter(pickable).length;
    return blocked('start it') || (!n ? 'Drag a task into it first' : n > PICK_MAX ? 'A wave starts at most ' + PICK_MAX + ' tasks at once: take ' + (n - PICK_MAX) + ' out' : f && !f.ok ? folderWhy(f) : '');
  }
  /* What the T3 helper needs of each task, and what the record keeps of it, for tasks that start now or by themselves
     later. everyone: all of them, since no two may go on in one conversation; used: the keys the attack has; rows: as they
     stood in the waves they waited in, which say what is left out of Extra review. */
  function asker(p, folder, everyone, used, rows = []) {
    const talkOf = conversations(everyone, folder), had = new Map(rows.map(x => [x.id, x]));
    /* A task an attack left on a branch goes on from there (1.0.21): in the conversation whose copy of the folder it is,
       on that branch, or with that one gone from the task, in a new one that starts from the branch. */
    return list => list.map(t => {
      const key = keyOf(t, used), think = needsRound(t), left = leftIn(t, folder);
      const th = talkOf(t), on = !!th;
      const fresh = branchOf(t, key) + (left ? '-' + Date.now().toString(36).slice(-4) : '');   // never the branch it starts from; the helper takes it too, should that conversation be gone from T3
      const waits = waitsFor(p, t.id);        // so a wave never starts by itself past a task you let go of that it needs
      return { t, key, kind: think ? 'think' : 'build', branch: left && on ? left.branch : fresh, fresh, left: left ? left.branch : '', thread: on ? th.id : '', own: ownAgent(p, t.id), after: waits ? waits.left.map(y => helperName(y.id)) : [],
        ...(had.has(t.id) ? (had.get(t.id).look === false ? { look: false } : {}) : outOf(p, t.id)),
        message: taskForClaude(p, t, Date.now(), { ask: think }) };
    });
  }
  const docOf = x => ({ key: x.key, id: helperName(x.t.id), ...(x.after.length ? { after: x.after } : {}), title: x.t.text, kind: x.kind, branch: x.fresh, ...(x.left ? { left: x.left } : {}), thread: x.thread, ...(x.look === false ? { look: false } : {}), ...agentDoc(x.own), message: x.message });
  const recOf = x => ({ id: x.t.id, key: x.key, title: x.t.text.slice(0, 200), branch: x.branch, ...(x.look === false ? { look: false } : {}), ...joinedAs(x.t) });
  /* The waves that start by themselves go with a click, each with its tasks' copies: the watcher starts each once the one
     before is pushed, the city open or closed, so nothing in the Claude folder can start Claude by itself. */
  const carried = (p, a, waves, ask) => waves.map((w, i) => { const asked = ask(waveTasks(p, w).filter(pickable)), whole = !Reviews.looking() ? '' : a.final && i === waves.length - 1 ? 'final' : w.look ? 'wave' : ''; w.tasks = asked.map(recOf); return { attack: w.id, tasks: asked.map(docOf), ...(whole ? { whole } : {}) }; });
  /* A run starts: an attack's first wave or a later one, or, adding, more tasks for the one at work. had: its tasks' rows in the
     wave they waited in. */
  async function start(p, a, tasks, adding = false, had = []) {
    const id = runId(a), folder = a.folder, agent = T3.agentOf(forTasks(p)), effort = agent.provider ? T3.effortOf(forTasks(p)) : null;
    const next = !adding && a.auto && tuning() ? laterOf(a).filter(w => waveTasks(p, w).some(pickable)) : [];
    const ask = asker(p, folder, [...tasks, ...next.flatMap(w => waveTasks(p, w))], new Set(a.tasks.map(x => x.key)), [...laterOf(a).flatMap(w => w.tasks), ...had]);
    const asked = ask(tasks), all = adding ? ownAgent(p, 'add') : null, then = carried(p, a, next, ask), whole = !adding && Reviews.looking() ? Reviews.wholeOf(p, a) : '';
    if (adding && a.waves) for (const x of asked) x.from = pull(a, x.t.id);     // one dragged in from a wave to come leaves it
    if (all) for (const x of asked) if (!x.own && !x.thread) x.own = all;       // what you add, on the model picked for it; one with a conversation goes on with its own
    const doc = { attack: id, project: p.name, folder, ...(agent.provider ? { provider: agent.provider, model: agent.model, ...(effort ? { effort: effort.id } : {}) } : {}),
      ...(!adding && ownAgent(p, 'merge') ? { merge: agentDoc(ownAgent(p, 'merge')) } : {}),
      ...(!adding && ownAgent(p, 'review') ? { reviewer: agentDoc(ownAgent(p, 'review')) } : {}), ...(!adding && a.review ? { review: true } : {}), ...(whole ? { whole } : {}), ...(!adding && id !== a.id ? { since: a.id } : {}), ...(!adding && a.readFirst ? { readFirst: true } : {}), tasks: asked.map(docOf),
      ...(then.length ? { then } : {}) };
    a.tasks.push(...asked.map(x => ({ ...recOf(x), ...(a.waves ? { w: id } : {}) })));
    changed(p, { touch: false });                              // asking is not work: Updated and urgency stay
    starting.set(id, Date.now());
    paintButton();
    const sent = await T3.attack(doc, got => answered(p.id, a.id, id, asked, got, adding, agent, effort)), w = a.waves && waveNow(a);
    if (!sent) { starting.delete(id); undoAsk(p.id, a.id, id, asked, adding); }
    else toast((adding ? 'Adding ' + plural(asked.length, 'task', 'tasks') + ' to the attack on ' : 'Starting ' + (w && several(a) ? 'wave ' + w.n + ' of ' : '') + 'the attack on ') + p.name
      + (adding ? '.' : ': ' + plural(asked.length, 'task', 'tasks') + ', each in its own copy of the folder.'));
    draw();
  }
  /* The waves to come that start by themselves, as they are now, told to the watcher (A3): the city changed them, or had
     them start by themselves only now. */
  const autoAt = new Map();                                  // run id -> when the waves after it were last told
  async function tellWaves({ p, a }, was) {                   // was: how they were, for one T3 did not take
    const id = runId(a), waves = laterOf(a).filter(w => waveTasks(p, w).some(pickable));
    autoAt.set(id, Date.now());
    const then = carried(p, a, waves, asker(p, a.folder, waves.flatMap(w => waveTasks(p, w)), new Set(a.tasks.map(x => x.key)), waves.flatMap(w => w.tasks)));
    changed(p, { touch: false });
    const no = () => {
      const q = getProject(p.id), x = recordsOf(q).find(y => y.id === a.id);
      if (x && !x.end && runId(x) === id) { x.waves = [...x.waves.filter(w => w.at), ...was.waves]; if (was.auto) x.auto = true; else delete x.auto; changed(q, { touch: false }); putHeld({ p: q, a: x }); }
      autoAt.delete(id); refresh();
    };
    if (!await T3.attack({ attack: id, project: p.name, folder: a.folder, do: 'waves', then }, got => { if (!got || !got.ok) { no(); toast(String((got && got.error) || 'T3 did not take the change.') + ' The waves to come are as they were.', 'error'); } })) no();
  }
  /* the tasks asked come out of the record again; a new attack with none left goes, and a later wave waits for you again */
  function undoAsk(pid, aid, id, asked, adding) {
    const p = getProject(pid), rec = recordsOf(p).find(a => a.id === aid);
    if (!rec) return;
    const keys = new Set(asked.map(x => x.key)), w = (rec.waves || []).find(y => y.id === id);
    rec.tasks = rec.tasks.filter(x => !keys.has(x.key));
    if (!adding && w && id !== aid) { delete w.at; w.tasks = asked.map(x => ({ id: x.t.id, title: x.t.text.slice(0, 200), ...(x.look === false ? { look: false } : {}) })); }
    else if (!adding && !rec.tasks.length) p.attacks = recordsOf(p).filter(a => a !== rec);
    for (const x of asked) if (x.from) { const back = laterOf(rec).find(y => y.id === x.from.w); if (back && !back.tasks.some(y => y.id === x.from.row.id)) back.tasks.splice(x.from.i, 0, x.from.row); }
    changed(p, { touch: false });
    paintButton();
  }
  /* The helper's answer: each task that started keeps its thread, as a send's does; one that did not comes out of the
     attack, named. With no word at all the watcher may still be running it: it is left to the watcher. */
  function answered(pid, aid, id, asked, a, adding, agent, effort) {
    starting.delete(id);
    const p = getProject(pid);
    if (!p) return;
    if (!a || !a.ok) {
      if (!(a && a.late)) undoAsk(pid, aid, id, asked, adding);
      toast(String((a && a.error) || 'T3 did not start the attack.'), 'error');
      if (shown()) draw();
      return;
    }
    const rec = recordsOf(p).find(y => y.id === aid), failed = [], stays = [];
    dropCode(p, [...asked.map(x => x.t.id), ...(rec && rec.auto ? laterOf(rec).flatMap(w => w.tasks.map(x => x.id)) : [])]);
    for (const x of asked) {
      const got = (a.tasks || []).find(y => y.key === x.key), row = rec && rec.tasks.find(y => y.key === x.key);
      if (got && got.ok && row && typeof got.branch === 'string' && got.branch !== row.branch) { row.branch = got.branch.slice(0, 80); changed(p, { touch: false }); }
      if (got && got.ok && got.thread) {
        const on = x.own || { a: agent, effort };
        T3.keepThread({ pid, tid: x.t.id }, { thread: got.thread, env: a.env }, { agent: on.a.short, effort: on.effort ? on.effort.id : '', ultracode: !!on.code, repick: !!x.own && !got.agentError, kind: x.kind,
          title: (x.kind === 'think' ? 'Think: ' : '') + x.t.text });
        if (got.agentError) stays.push(x.t.text + ' goes on with the model it has. ' + got.agentError);
      } else if (!(got && got.ok)) failed.push({ x, why: (got && got.error) || 'T3 did not start it.' });
    }
    if (failed.length) undoAsk(pid, aid, id, failed.map(f => f.x), true);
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
  /* A command it runs in the background says only whether it is the tests; the words of the command are on the tile's
     tooltip (his note on the rows: "when tests are happening, it shows, working in background with long commands, this is
     not needed too"). */
  const TESTS = /\b(tests?|testing|passes)\b/i, TESTING = 'Running its tests';
  /* For how long, where there is little room: 38 min, 1 h 19 min, 20 h, 3 days. */
  function howLong(ms) {
    const m = Math.max(1, Math.floor(ms / 60000)), hours = Math.floor(m / 60);
    return m < 60 ? m + ' min' : m < 600 ? hours + ' h' + (m % 60 ? ' ' + (m % 60) + ' min' : '') : hours < 48 ? hours + ' h' : Math.floor(hours / 24) + ' days';
  }
  const nowAt = thread => { const w = thread ? T3.watchedThread(thread) : null; return (w && w.bgWait && Array.isArray(w.waits) && w.waits[0]) || ''; };      // what a merge or the last step runs now, in Claude's words
  const secsTo = at => Math.max(0, Math.ceil((at - Date.now()) / 1000));
  const goesIn = at => (secsTo(at) ? 'Goes on in ' + secsTo(at) + ' s' : 'Going on');
  const ORD = n => n + (n % 100 >= 11 && n % 100 <= 13 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
  /* What a row says, on its tile and beside it: word and sub on the tile, since when it is so (at), its tone and icon, the
     thread the tile opens (its own, or the merge's while it merges), why it stands there, how many questions wait there, the
     leader's say of it, and act, the button that moves it along. */
  const CARRY = { label: 'Carry on', title: 'Claude picks up where it stopped, in the same conversation' };
  const BACK = { label: 'Carry on', title: 'Asks Claude once more to take its merge back out of your folder' };
  const MERGE = { label: 'Merge it now', title: 'Claude goes on with this merge, in the merge conversation' };
  const COMMIT = { label: 'Commit it', title: 'You have read it: Claude commits it as it stands in your folder, with what was changed in its files since, and the next task goes in. Anything else not committed there stays as it is' };
  const SETTLE = { label: 'Settle it that way', title: 'It goes back in line, and its merge settles it as Claude says here' };
  /* One that stopped: on an error, in T3's own words, or out of usage (row 7), which asks nothing of you until the usage is
     back; T3 then goes on by itself when its own switch is on (Settings, Threads, Resume after usage limits). */
  function stoppedState(s, v, act, word = 'Stopped') {
    if (s.back != null) {
      const left = s.back - Date.now();
      if (left > 0 || (v.resumes && s.back && left > -10 * 60e3)) return { word: 'Out of usage', tone: 'out', icon: 'clock',
        sub: left <= 0 ? 'Carrying on by itself' : (v.resumes ? 'Carries on by itself ' : 'Back ') + Usage.dayAt(s.back) };
      return { word, tone: 'fail', icon: 'tCritical', why: s.back ? 'Your usage is back.' : 'Your usage ran out.', act, say: s.back ? 'can carry on, your usage is back.' : 'stopped: your usage ran out.' };
    }
    return { word: s.why ? word : word + ' on an error', tone: 'fail', icon: 'tCritical', why: s.why, act, say: act === MERGE ? 'stopped while merging.' : word === REVIEW_STOP ? 'stopped in its review.' : 'stopped before it was done.' };
  }
  const REVIEW_STOP = 'Review stopped';
  const HANDED_BACK = 'Handed back to you';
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
    return { word: 'Merging', at: m.at, now: nowAt(m.thread), ...WORK };      // for how long, and what it runs (M1, 7)
  }
  const PUSH = { label: 'Push it', title: 'Claude pushes what is merged, in the merge conversation' };
  const finishState = v => { const r = live().find(x => runId(x.a) === v.id), s = finishStand(v, r); return r ? ledBy(r, s, v.finish) : s; };
  function finishStand(v, r) {
    const f = v.finish || {}, th = v.merge && v.merge.thread;
    if (movingNow(v.id, 'finish', f)) return { word: 'Going on', ...WORK };
    /* merged and tested, and something was answered for him while he was away: the push is his (his words: "nothing is pushed until I press Push it") */
    if (f.state === 'held') return sinceWhen({ word: 'The push waits', sub: 'for you', tone: 'ask', icon: 'tHeadsup', why: 'Merged and tested. ' + (r ? leadName(News.speakerOf(r.p)) : 'Its leader') + ' answered for you here, so the push is yours.', act: PUSH, push: true }, f);
    if (f.state === 'asks' && !ownWait(th)) return sinceWhen(asksState(th, f.why), f);
    if (f.state === 'stuck') return sinceWhen({ word: 'Waiting on you', tone: 'ask', icon: 'tHeadsup', why: f.why, act: CARRY }, f);
    if (f.state === 'stopped') return sinceWhen(stoppedState(f, v, CARRY), f);
    /* tested, and the review of it all is what the push waits for, or the fix of what it found; what moves one that stands
       still is on the review's own line (Extra Review, Round 2, part 12) */
    if (f.state === 'review') { const l = Reviews.stuckIn(v.id)[0]; return sinceWhen(l ? { word: l.state === 'waiting' ? 'The review waits for you' : 'The review stopped', tone: 'ask', icon: 'review' } : { word: 'Being reviewed', tone: 'work', icon: 'review' }, f); }
    if (f.state === 'fixing') return sinceWhen({ word: 'Fixing what it found', ...WORK }, f);
    return { word: 'Testing', at: f.at, now: nowAt(th), ...WORK };
  }
  /* Since when a row stands as it does, for its tile (Attack UX: Methodical, Round 1, 5: "every tile says how long"): as the
     watcher says it of the task, the merge or the last step, whichever the row speaks of. Its tests since they began. Not on
     a round's tile, which says how many are answered, nor where nothing is timed: in line, merged, let go of, out of usage. */
  const UNTIMED = /^(Going on|Letting go$|Stopping|Did not start|Taking it out)/;
  function sinceWhen(s, src) {
    const at = s.at || (!s.off && src && (s.word === TESTING && src.runsAt ? src.runsAt : src.stateAt));
    return at && !s.round && ['work', 'ask', 'fail'].includes(s.tone) && !UNTIMED.test(s.word) ? { ...s, at } : s;
  }
  /* Two tasks that want opposite things (1.0.22, his words: "the row says in plain words what the two disagree about and
     whether Claude can settle it"): Claude's own words for both, and a yes to its way of settling it. The merge finds
     them, and the task waits aside while the next one merges; before 1.2.17 its own try found them. */
  function clashState(vt) {
    const other = vt.with ? '\u201C' + vt.with + '\u201D' : '';
    return { word: 'Waiting on you', sub: 'Two tasks disagree', tone: 'ask', icon: 'tHeadsup', why: (other ? 'It clashes with ' + other + '. ' : '') + (vt.why || 'The two want opposite things.'),
      then: vt.settle ? 'Claude can settle it: ' + vt.settle : 'Claude can\u2019t settle it by itself: say what you want in its conversation.', act: vt.settle ? SETTLE : null,
      say: 'clashes with ' + (vt.with ? lineTitle(vt.with) : 'what\u2019s merged') + '.' };
  }
  /* A finished task's fix of what its review found, a turn that ends or ended well, is nothing to hear of: that turn's
     finish shows no tick on the building, chimes nothing and is no news. The task's own finish came before doneAt; a fix
     that waits on you or stopped is told as any hand-back. */
  const quietTurn = s => wasCut(s) || quietOne(s) || s.state === 'done' && !!s.thread && T3.attacksSaid().some(a => a.tasks.some(t => t.thread === s.thread && t.doneAt && s.at > t.doneAt
    && (t.state === 'fixing' || s.at <= ((t.review && t.review.fixedAt) || 0) + 5000)
    || t.review && t.review.thread === s.thread && !(t.step === 'review' && ['stopped', 'waiting'].includes(t.state))))     // and a review's, which its row says (1.0.24)
    || s.state === 'done' && !!s.thread && T3.looksSaid().some(l => l.thread === s.thread && !['stopped', 'waiting'].includes(l.state));       // and one of everything together, or asked for by hand
  /* The same for an attack its leader made by itself: its own conversation, the reading and the merges, is told by the leader
     once the branch is back. A rushed one says nothing at all while it is left to its leader (The One-Click Attack, Round 1,
     G1: "Tell the user nothing while a rushed attack runs"), but an OK, which only T3's own window gives. */
  const ledRun = v => v.one && v.one.kind === 'rushed' && !!v.away && v.away.at > (v.away.back || 0);
  function quietOne(s) {
    const v = s.thread && ['done', 'failed', 'waiting'].includes(s.state) ? T3.attacksSaid().find(a => a.one && ((a.merge || {}).thread === s.thread || a.tasks.some(t => t.thread === s.thread))) : null;
    return !!v && ((s.state === 'done' && (v.merge || {}).thread === s.thread) || (ledRun(v) && s.wait !== 'approval' && s.at <= (v.one.backAt || v.ended || Infinity) + 5000));
  }
  /* and what one of its tasks sends the city meanwhile, such as its round, is there with nothing said of it. */
  function hushed(p, t) {
    const r = runOf(p), v = r && r.a.one === 'rushed' && !r.a.back ? viewOf(r.a) : null;
    return !!v && ledRun(v) && !!t && inIt(r.a).some(x => x.id === t.id);
  }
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
    if (!r || moving.has(inOne(runId(r.a), key)) || !(await T3.goOn(runId(r.a), key))) return;
    moving.set(inOne(runId(r.a), key), { at: Date.now(), sig: sigOf(s) });
    refresh();
  }
  /* Let go, or Stop the attack, meant: asked of the watcher, and said at once until it moves. */
  async function letGo(key, s) {
    const r = here();
    sure = '';
    if (r && !moving.has(inOne(runId(r.a), key)) && await T3.letGo(runId(r.a), key === 'stop' ? '' : key)) moving.set(inOne(runId(r.a), key), { at: Date.now(), sig: sigOf(s), let: true });
    refresh();
    view().focus({ preventScroll: true });
  }
  const stopping = v => !!v && (v.state === 'stopping' || !!movingNow(v.id, 'stop', { state: v.state }));
  /* A round this task waits on: how far it is, on the tile itself (his rework of M1, 5: "we merge the wizard round into the
     tile but more compact"). With every question answered it goes on by itself in a moment (A1), unless Wait was pressed. */
  function roundWaits(t, vt, thread, stopped) {
    const rs = roundState(t), open = rs.done ? 0 : rs.open;
    if (rs.done && vt.goesAt && vt.goesAt !== stopped) return { word: goesIn(vt.goesAt), goesAt: vt.goesAt, tone: 'done', icon: 'tWizard', round: true, thread };
    return { word: 'Waiting for your answers', sub: rs.done ? (vt.held || vt.goesAt ? 'It waits until you press Done' : 'All answered') : '', questions: rs.brainstorm ? 0 : open, tone: 'ask', icon: 'tWizard', say: rs.done ? 'has your answers. Press Done and it goes on.' : 'waits for your answers.', round: true, thread };
  }
  /* A task you ticked off while it waits on you (his task "Say on a ticked task's row that its branch still has work"). The
     watcher lets go of it by itself when its branch has nothing on it; with work there it waits for Let go. So its row says
     that in place of what Claude asked, which the tick has answered, and has Let go in view as all that is left to press.
     What is on the branch is asked with the branches left behind (askChecks), and the last answer is kept, so the panel
     opened again says it at once. One that is not in its building any more stands the same, as it does for the watcher. */
  const HANDS = ['round', 'waiting', 'idle', 'stopped', 'clash'];      // a task whose turn is over, as the T3 helper has them (HANDED)
  const isOff = (vt, t) => HANDS.includes(vt.state) && (!t || T3.isTicked(t)) && !(vt.state === 'waiting' && !vt.why && ownWait(vt.thread));
  const offAt = (v, x, vt) => ({ folder: v.folder, branch: vt.branch || x.branch, base: (v.one && v.one.branch) || v.base });     // one its leader made merges into a branch of its own
  const offs = () => live().flatMap(r => {
    const v = viewOf(r.a), at = x => v.tasks.find(y => y.key === x.key);
    return v && v.state === 'running' ? nowIn(r.a).filter(x => at(x) && isOff(at(x), taskOf(r.p, x))).map(x => offAt(v, x, at(x))) : [];
  });
  const offSaid = new Map();                                 // folder|branch -> how much waits there, by the watcher's last answer
  function offWork({ folder, branch }) {
    const key = folder + '|' + branch, b = ((T3.watched() || {}).branches || []).find(y => y.branch === branch && y.folder === folder);
    if (b) offSaid.set(key, b.there ? b.work : 0);
    return offSaid.get(key);                                   // undefined: not answered yet
  }
  function offState(v, x, vt, t, thread) {
    const work = offWork(offAt(v, x, vt)) > 0, tick = t ? 'Your tick is in' : 'This task is not in the building any more';
    return { word: t ? 'Ticked off' : 'Not here any more', sub: work ? 'Its branch has work' : '', at: (t && t.doneAt) || 0, off: true, tone: 'ask', icon: t ? 'tick' : 'branch', skip: vt.step === 'review', thread,
      why: work ? tick + ', but its branch still has work that is not merged. Let go takes it out of the attack, and the branch keeps the work.'
        : tick + '. With nothing on its branch, it leaves the attack by itself in a moment. If it stays, press Let go.',
      say: (t ? 'is ticked off' : 'is not here any more') + (work ? ', but its branch still has work.' : '. Let go of it if it stays.') };
  }
  /* Where a row stands, and since when; with T3 closed, or its watcher stopped, what was at work says what it waits for, and
     a round that counted its minute goes on after (Attack UX: Methodical, Round 1, 5 and 7). */
  function stateOf(p, a, x, v) {
    const m = (v && v.merge) || {}, vt = v && v.tasks.find(y => y.key === x.key), src = m.current === x.key ? m : vt;
    return atRest(a, ledBy({ p, a }, sinceWhen(standing(p, a, x, v), src), src));
  }
  function atRest(a, s) {
    const still = stalled(a), t3 = still === 'closed';
    if (!still) return s;
    if (s.goesAt) return { ...s, goesAt: 0, sub: t3 ? 'Goes on once T3 is open' : 'Goes on once the watcher runs' };
    return s.tone === 'work' || s.word === 'Starting' ? { word: t3 ? 'Waits for T3' : 'Waits for the watcher', tone: 'wait', icon: 'clock', thread: s.thread } : s;
  }
  function standing(p, a, x, v) {
    const vt = v && v.tasks.find(y => y.key === x.key), t = taskOf(p, x), thread = vt ? vt.thread : '', rvThread = (vt && vt.review && vt.review.thread) || '', own = OneClick.standing(a, x, v, thread);
    if (own) return own;
    if (x.merged) return { word: 'Merged' + (x.version ? ', ' + x.version : ''), tone: 'merged', icon: 'tick', thread };
    if (x.let) return { word: 'Let go', sub: t && t.left && t.left.branch === x.branch && t.left.work ? 'Its branch keeps the work' : '', tone: 'let', icon: 'branch', thread };
    if (!vt) return { word: starting.has(runId(a)) ? 'Starting' : 'Waiting for the T3 watcher', tone: 'wait', icon: 'clock' };
    const m = v.merge || {}, src = m.current === x.key ? m : vt, press = movingNow(v.id, x.key, src);
    if (stopping(v) && vt.state !== 'merged') return { word: 'Stopping', ...WORK, thread };
    if (press) return { word: press, ...WORK, thread: src === m ? m.thread : thread };
    if (isOff(vt, t)) return offState(v, x, vt, t, vt.step === 'review' ? rvThread : thread);
    switch (vt.state) {
      case 'starting': return { word: 'Starting', tone: 'wait', icon: 'clock' };          // of a wave that started by itself, one at a time (1.0.23)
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
      case 'reviewing': return { word: 'Being reviewed', tip: vt.why || 'A second Claude reads it and uses it', tone: 'work', icon: 'review', thread: rvThread };
      case 'fixing': return { word: 'Fixing ' + plural(((vt.review || {}).critical || []).length, 'problem', 'problems'), tip: vt.why || 'Found in its review', ...WORK, thread };
      case 'stopped':
        if (vt.step === 'review') { const s = stoppedState(vt, v, CARRY, REVIEW_STOP); return { ...s, skip: s.tone !== 'out', thread: rvThread }; }
        return { ...stoppedState(vt, v, CARRY, vt.step === 'fix' ? 'Fix stopped' : 'Stopped'), thread };
      /* its merge found that it and a merged task want opposite things: it waits aside for your word */
      case 'clash': return { ...clashState(vt), thread };
      case 'waiting':
        if (vt.step === 'review') return { ...asksState(rvThread, vt.why), skip: true, thread: rvThread };
        if (vt.why || !ownWait(vt.thread)) return { ...asksState(vt.thread, vt.why), thread };
        break;
      case 'round': case 'idle':
        if (roundPending(a, x, t, v)) return roundWaits(t, vt, thread, waited.get(inOne(v.id, x.key)));
        if (vt.state === 'round') return t && t.round && News.roundDone(t) ? { word: 'Going on', ...WORK, thread }       // told so a moment ago
          : { word: 'Waiting for your answers', tone: 'ask', icon: 'tWizard', say: 'waits for your answers.', thread };
        return { word: HANDED_BACK, tone: 'ask', icon: 'chat', why: vt.why, say: 'came back to you.', thread };
    }
    /* at work. A round it has attached already can be answered while its turn ends. Else what it is at: a task that needs a
       round says it builds one, until it comes (his note: "it should say building a wizard round"), and its tests say so. */
    if (thread && roundPending(a, x, t, v) && !roundState(t).done) return roundWaits(t, vt, thread);
    const round = vt.kind === 'think' && !roundCame(a, x, t), mock = x.mock && needsMock(t);     // a mock it was asked for, until its Mocks note comes
    return { word: TESTS.test(vt.why || nowAt(vt.thread)) ? TESTING : round ? 'Building a wizard round' : mock ? 'Making a mock' : 'Working', ...(round && mock ? { sub: 'With its mock' } : {}), tip: vt.why || nowAt(vt.thread), ...WORK, thread };
  }
  /* Whether a running attack has this task waiting on you, for its row's look (67-t3.js): what its tile says needs you,
     a hand-back with nothing asked aside. Null when no running attack says anything of it. */
  function waitsOn(p, t) {
    const r = runOf(p), v = r && viewOf(r.a); if (!v || !t) return null;
    const x = nowIn(r.a).find(y => y.id === t.id && !y.merged); if (!x || !v.tasks.some(y => y.key === x.key)) return null;
    const s = stateOf(p, r.a, x, v);
    return s.tone === 'ask' && s.word !== HANDED_BACK;
  }
  /* An attack's conversations, its merges, reviews and analysis too, open in the leader's panel, large, over this one
     (The Leader's Terminal, Round 1, O1); until then in T3. */
  const talk = (p, env, thread, t = null) => T3.openHere(p, { id: thread, env, title: '' }, t);
  const openIn = (p, env, thread) => (env && thread ? h('button', { class: 'icon-btn atk-open', type: 'button', title: 'Opens its conversation', 'aria-label': 'Open its conversation',
    onclick: () => talk(p, env, thread), html: iconSvg('t3', 14) }) : null);
  const talkBtn = (p, env, thread, title) => h('button', { class: 'btn btn-small btn-quiet', type: 'button', title, onclick: () => { Panel.close(); talk(p, env, thread); } }, iconEl('t3', 12), 'Open its conversation');
  /* The conversation its merges go on in, from the leader's box (his task "go to the attack merge conversation from the
     attack panel"; his words: "conversation icon then : \"Talk about the merge\""): the wave at work's, and between two
     waves or once it is over the last one that had any. Disabled until the first merge starts one (his: "I want to see the
     button disabled"), and kept once it is over ("I sometimes want to ask quesitons"). */
  function mergeTalk(a) {
    const runs = !a.waves ? [a] : a.end || between(a) ? a.waves.filter(w => w.at).reverse() : [waveNow(a)].filter(Boolean);
    for (const w of runs) { const v = watchedRun(w.id); if (v && v.env && (v.merge || {}).thread) return { env: v.env, thread: v.merge.thread }; }
    return null;
  }
  function mergeTalkEl(p, a) {
    const m = mergeTalk(a);
    return h('button', { class: 'btn btn-small btn-quiet atk-merge-talk', type: 'button', 'data-key': 'mtalk', 'aria-disabled': String(!m),
      title: m ? 'Opens the merge conversation, to ask Claude about the attack or tell it something' : a.end ? 'It has no merge conversation to open' : 'Opens once the first merge starts',
      onclick: () => { if (m) talk(p, m.env, m.thread); } }, iconEl('chat', 12), 'Talk about the merge');
  }
  /* A task's conversation: a tile with its state (rows 1 and 8: "just make the conversation button have status (maybe a
     full tile for it)", "a tile with states"), for how long it has been so, and pointed at, Claude's latest words there. */
  function tileOf(p, x, s, env, t = null) {
    const long = s.at ? howLong(Date.now() - s.at) : '', word = s.word + (long ? ', ' + long : ''), last = s.thread ? lastWords(s.thread) : '';
    const kids = [h('span', { class: 'ic atk-tile-ic', 'aria-hidden': 'true', html: iconSvg(s.icon, 16) }),
      h('span', { class: 'atk-tile-words' }, h('span', { class: 'atk-state' }, s.word, long ? [', ', h('span', { class: 'atk-for' }, long)] : null),
        s.goesAt ? h('span', { class: 'atk-tile-sub', 'data-goes': String(s.goesAt) }, goesIn(s.goesAt)) : s.sub ? h('span', { class: 'atk-tile-sub', dir: 'auto' }, s.sub) : null)];
    if (!env || !s.thread) return h('span', { class: 'atk-tile', title: s.tip || null }, kids);
    return h('button', { class: 'atk-tile', type: 'button', 'data-key': 'k-' + x.key, title: (last ? '\u201C' + last + '\u201D. ' : '') + (s.tip ? endStop(s.tip) + ' ' : '') + 'Opens its conversation', 'aria-label': word + (s.sub ? ', ' + s.sub : '') + '. Open the conversation of ' + x.title,
      onclick: () => talk(p, env, s.thread, t) }, kids, h('span', { class: 'ic atk-tile-t3', 'aria-hidden': 'true', html: iconSvg('t3', 12) }));
  }
  /* The start of Claude's latest message in a conversation, plain and on one line. */
  const lastWords = thread => cutWord(Markdown.plain(T3.lastOf(T3.watchedThread(thread)).slice(0, 1200)), 240).replace(/\.$/, '');
  /* The tile of a task that waits on a round (his rework of M1, 5): the round's name and how many are answered, which open
     the conversation as any tile does, then the hat, which opens the round in the wizard, and Done. While it goes on by
     itself the seconds count down beside Wait. There is no list of rounds beside the attack any more. */
  function roundTile(p, x, t, s, env) {
    const rs = roundState(t), n = rs.answered + '/' + rs.total, link = env && s.thread;
    const name = [h('span', { class: 'atk-rt-name', dir: 'auto' }, t.round.title), h('span', { class: 'atk-rt-n' }, n)];
    const done = () => {
      if (News.leftOf(t, rs).open) { looking = t.id; draw(); focusIn('[data-key="y-' + CSS.escape(t.id) + '"]'); reveal('.atk-warn'); }
      else if (News.doneAnswering(p, t)) draw();
    };
    return h('div', { class: 'atk-tile atk-rt', 'data-round': t.id },
      link ? h('button', { class: 'atk-rt-head', type: 'button', 'data-key': 'k-' + x.key, title: t.round.title + ': ' + roundWords(rs) + '. Opens its conversation', 'aria-label': s.word + ', ' + t.round.title + ', ' + roundWords(rs) + '. Open the conversation of ' + x.title,
        onclick: () => talk(p, env, s.thread, t) }, name) : h('span', { class: 'atk-rt-head' }, name),
      s.goesAt ? h('span', { class: 'atk-rt-say', 'data-goes': String(s.goesAt) }, s.word) : s.sub ? h('span', { class: 'atk-rt-say' }, s.sub) : null,
      h('span', { class: 'atk-rt-acts' },
        h('button', { class: 'btn btn-small atk-rt-hat', type: 'button', 'data-key': 'w-' + t.id, title: rs.done ? 'Opens the round in your wizard' : 'Answers the round in your wizard', 'aria-label': (rs.done ? 'Open in wizard: ' : 'Wizard it: ') + t.round.title,
          onclick: () => Rounds.wizard(p, t) }, h('span', { class: 'hat ' + HAT_CLASS[hatKind(t)], 'aria-hidden': 'true', html: hatSvg(14) })),
        link ? h('button', { class: 'btn btn-small atk-done', type: 'button', 'data-key': 'd-' + t.id, 'aria-label': 'Done answering ' + t.round.title, title: 'Tells Claude to go on with your answers' + (rs.done ? ', now' : ''), onclick: done }, 'Done') : null,
        s.goesAt ? h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'h-' + t.id, title: 'It waits until you press Done. A changed answer or note starts the minute again', onclick: () => hold(x.key, t) }, 'Wait') : null));
  }
  /* Wait: said at once, until the watcher's next word. */
  const waited = new Map();                                  // inOne(run, key) -> the time it was to go on, stopped here
  async function hold(key, t) {
    const r = here(), vt = r && (viewOf(r.a) || { tasks: [] }).tasks.find(y => y.key === key);
    if (!vt || !vt.goesAt || !await T3.tune(runId(r.a), { do: 'hold', key })) return;
    waited.set(inOne(runId(r.a), key), vt.goesAt);
    refresh();
    focusIn('[data-key="d-' + CSS.escape(t.id) + '"]');
  }
  /* Done Answering pressed anywhere while it counts down: the watcher lets it be, so Claude is told once. */
  function holdRound(p, t) {
    const r = runOf(p), x = r && inIt(r.a).find(y => y.id === t.id), vt = x && (viewOf(r.a) || { tasks: [] }).tasks.find(y => y.key === x.key);
    if (vt && vt.goesAt) T3.tune(runId(r.a), { do: 'hold', key: x.key });
  }
  /* the seconds, while a round that counts them is in view */
  let ticking = 0;
  function countDown() {
    clearInterval(ticking);
    if (!$('[data-goes]', view())) return;
    ticking = setInterval(() => {
      const all = shown() ? $$('[data-goes]', view()) : [];
      if (!all.length) clearInterval(ticking);
      for (const e of all) e.textContent = goesIn(+e.dataset.goes);
    }, 1000);
  }
  /* Done with questions still open: the building's leader asks first (his words: "done shows a warning by the leader: you
     haven't answered all questions, is that ok?"), over what Claude would go with for them. */
  function warnEl(p, t) {
    const rs = roundState(t), sp = News.speakerOf(p), picks = roundPicks(t), card = !!rs.brainstorm;
    const back = () => { looking = ''; draw(); focusIn('[data-key="d-' + CSS.escape(t.id) + '"]'); };
    const say = card ? (rs.answered ? 'We haven\u2019t seen all its cards: ' + rs.open + ' of ' + rs.total + ' are left.' : 'We haven\u2019t seen any of its cards.')
      : rs.answered ? 'You haven\u2019t answered all the questions: ' + rs.open + ' of ' + rs.total + (rs.open === 1 ? ' is' : ' are') + ' open.' : 'You haven\u2019t answered any of the ' + plural(rs.total, 'question', 'questions') + '.';
    const el = h('div', { class: 'atk-warn', role: 'group', 'aria-label': 'Go on with questions open', onkeydown: e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); back(); } } },
      h('span', { class: 'atk-warn-face', 'aria-hidden': 'true' }, Leaders.face(sp.l || WORKER, 40)),
      h('div', { class: 'atk-warn-body' }, h('p', { class: 'atk-warn-say' }, h('b', { dir: 'auto' }, sp.name + ':'), ' ' + say + ' Is that ok?'),
        h('p', { class: 'atk-look-h' }, picks.length ? 'Claude would go with:' : 'Claude would think ' + (card ? 'the rest' : 'them') + ' through itself.'),
        picks.length ? h('ol', { class: 'atk-look', 'data-scroll': 'look' }, picks.map(y => h('li', null, h('span', { class: 'q', dir: 'auto' }, y.q), h('span', { class: 'a' + (y.pick ? '' : ' own'), dir: 'auto' }, y.pick || 'Claude thinks this one through itself')))) : null,
        h('span', { class: 'atk-acts' }, h('button', { class: 'btn btn-small atk-done', type: 'button', 'data-key': 'y-' + t.id, title: 'Tells Claude, in its T3 thread, to go on', onclick: () => { if (rs.answered ? News.doneAnswering(p, t) : News.withoutAnswers(p, t)) { looking = ''; draw(); } } }, 'Yes, go on'),
          h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'z-' + t.id, title: 'The round keeps waiting for you', onclick: back }, 'Not yet'))));
    el.style.setProperty('--ld', sp.color);
    return el;
  }

  /* Let go of a task (his word in the brainstorm: only "when I say so"): beside the model, on the row pointed at
     or with the keyboard on it, and under its words, always in view, on one you ticked off (s.off). Not on one going into the folder at that moment, which is in
     within minutes. Pressed, the row asks first, saying what comes of it. */
  function letBtn(a, x, s, v, vt) {
    const m = (v && v.merge) || {}, out = OneClick.outButton(a, x, v, sure);       // on one that is on the branch of an attack that came back: Take it out
    if (out !== undefined) return out;
    if (!v || v.state !== 'running' || stopping(v) || !vt || x.let || x.merged || vt.state === 'let' || vt.state === 'letting' || moving.has(inOne(v.id, x.key)) || (m.current === x.key && m.state === 'merging') || sure === x.key) return null;
    return h('button', { class: 'btn btn-small ' + (s.off ? 'atk-act' : 'btn-quiet') + ' atk-let', type: 'button', 'data-key': 'let-' + x.key, 'aria-label': 'Let go of ' + x.title, title: 'Takes this task out of the attack, so the rest go on without it. Its branch keeps the work',
      onclick: () => ask(x.key) }, 'Let go');
  }
  function ask(key) { sure = key; draw(); focusIn('[data-key="sure-' + CSS.escape(key) + '"]'); reveal('.atk-sure'); }
  function sureEl(key, words, label, yes, from, off = '') {    // from: the button that asked, where the focus goes back
    const back = () => { sure = ''; draw(); focusIn(from); };
    return h('div', { class: 'atk-sure', role: 'group', 'aria-label': label, onkeydown: e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); back(); } } },
      h('p', null, words), h('span', { class: 'atk-acts' },
        h('button', { class: 'btn btn-small atk-sure-yes', type: 'button', 'data-key': 'sure-' + key, 'aria-disabled': off ? 'true' : null, title: off ? off + '.' : null, onclick: () => { if (!off) yes(); } }, label),
        h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'not-' + key, onclick: back }, 'Not yet')));
  }
  const letSure = (a, x, s, v, src) => sureEl(x.key, letWords(a, x, s, v), 'Let it go', () => letGo(x.key, src), '[data-key="let-' + CSS.escape(x.key) + '"]');
  function letWords(a, x, s, v) {
    const m = (v && v.merge) || {}, rest = nowIn(a).filter(y => y !== x && !y.merged).length;
    return (m.current === x.key ? (a.one ? 'Claude takes its merge off the attack\u2019s branch again, and its own branch keeps the work. ' : 'Claude takes its merge back out of your folder, and its branch keeps the work. ') : s.tone === 'work' ? 'Claude stops where it is, and its branch keeps the work. ' : 'Its branch keeps the work. ')
      + (rest ? (rest === 1 ? 'The other task goes on without it.' : 'The other ' + countWord(rest) + ' go on without it.')
        : nowIn(a).some(y => y.merged) ? (a.one ? 'Everything else is on the branch, so Claude runs the full tests and it comes back to you next.' : 'Everything else is merged, so Claude runs the full tests and pushes next.')
          : 'It is the last one here, so the ' + (laterOf(a).length ? 'wave' : 'attack') + ' ends with nothing ' + (a.one ? 'on its branch.' : 'to push.'));
  }
  function stopWords(a) {
    if (a.one) return OneClick.stopWords(a);
    const n = nowIn(a).filter(x => x.merged).length, k = nowIn(a).length - n, more = laterOf(a).length;
    return 'Claude stops everywhere, and nothing is pushed.' + (n ? (n === 1 ? ' The merged task stays as a commit' : ' The ' + countWord(n) + ' merged tasks stay as commits') + ' on this PC, to test and push when you like.' : '')
      + (k ? (k === 1 ? (n ? ' The other one keeps its branch' : ' The task keeps its branch') : (n ? ' The other ' : ' All ') + countWord(k) + ' keep their branches') + ', with the work on ' + (k === 1 ? 'it.' : 'them.') : '') + (more ? ' ' + backWords(more) : '');
  }
  const backWords = k => (k === 1 ? 'The wave not started goes' : 'The ' + countWord(k) + ' waves not started go') + ' back to its waves, as ' + (k === 1 ? 'it is.' : 'they are.');
  /* Between two waves nothing runs: the attack ends here and now. */
  function endNow(r) {
    sure = '';
    endIt(r, Date.now());
    changed(r.p, { touch: false });
    ended(r); refresh();
    view().focus({ preventScroll: true });
  }
  const actBtn = (key, s, was) => (s.act ? h('button', { class: 'btn btn-small atk-act', type: 'button', 'data-key': 'go-' + key, title: s.act.title, onclick: () => moveOn(key, was) }, s.act.label) : null);
  /* A review that stopped, or asks you something, left out: the task goes on to its merge without it. */
  const skipBtn = (a, key, s, was) => (s.skip ? h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'skip-' + key, title: 'It goes on to its merge with no review', onclick: async () => {
    if (!moving.has(inOne(runId(a), key)) && await T3.tune(runId(a), { do: 'skip', key })) { moving.set(inOne(runId(a), key), { at: Date.now(), sig: sigOf(was) }); refresh(); }
  } }, 'Go on without it') : null);
  function took(ms) {                                            // under a minute, 38 minutes, 21 h 41 min, 5 days
    const m = Math.max(0, Math.round(ms / 60000));
    if (m < 1) return 'under a minute';
    return m < 60 ? plural(m, 'minute', 'minutes') : m < 2880 ? Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + (m % 60) + ' min' : '') : howLong(ms);
  }

  /* ---------- the panel (his task "Attack system improvements": "I want the attack panel to be a normal, side panel
     like the project view") ---------- */
  /* Going from one part to another: each keeps what was picked and folded in it. An attack that is over is looked at. */
  const kept = new Map();
  function turnTo(id, p = null) {
    if (id !== cur) {
      kept.set(cur, { pid: st.pid, picked: st.picked, byMs: st.byMs, folds: st.folds });
      cur = id;
      Object.assign(st, { pid: '', picked: new Set(), byMs: null, folds: new Set() }, kept.get(id), { agent: '' });
      sure = looking = '';
      opened.delete('add');
      hushLine();
    }
    const x = tabs().find(y => y.a.id === id);
    if (x) { lastAt = id; st.pid = x.p.id; if (x.a.end) markSeen(x.a); return; }
    const had = getProject(st.pid);
    let to = p || had;
    if (!to || runningOn(to)) to = getProject((typeof App !== 'undefined' && App.selectedId) || '');                 // the building selected on the map, if any
    if (to && runningOn(to)) to = null;
    if (!to) to = DB.projects.find(x => !runningOn(x) && lockOf(x)) || null;
    if (to !== had) { st.picked = to ? pickedIn(to) : new Set(); st.byMs = null; st.folds.clear(); opened.delete('loose'); }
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
     looked at yet, or whose reviews you have not read; with none, the picking. */
  function firstOf() {
    const all = live(), ask = all.filter(x => asks(x, viewOf(x.a))), last = x => x.a.id === lastAt;
    const x = ask.find(last) || ask[0] || all.find(last) || all[0] || unseen().pop() || tabs().filter(y => y.a.end && Reviews.of(y.a).some(z => Reviews.unread(y.a, z))).pop();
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
    if (fresh) { st.grey = false; for (const q of DB.projects) if (planOf(q).waves) for (const a of recordsOf(q)) if (a.end) loosen(q, a, true); }     // what attacks over before 18 left of their waves
    if (on || fresh) picking = !!on && !at;
    if (on) turnTo(at ? at.a.id : 'new', at ? null : on); else if (fresh) turnTo(firstOf());
    v.hidden = false;
    $('#btnAttack').setAttribute('aria-expanded', 'true');
    paintButton();                                               // the tick goes once the attack is looked at (B2)
    if (fresh) { askChecks(); clearInterval(clock); clock = setInterval(() => { askChecks(); if (shown()) draw(true); }, 20000); }
    draw();
    if (fresh || on) v.scrollTop = 0;
    if (fresh) missing.clear();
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
  /* Pressed inside a building under attack it opens that attack, else the one open() picks (Attack UX: Methodical, Round 1, 14). */
  const toggle = () => { const p = FullView.isOpen() ? getProject(FullView.currentId()) : null; if (shown()) close(); else open(runningOn(p) ? p : null); };
  /* Back from the project view a task's title opened over it: drawn again, the focus back on that title. */
  function backFrom(el) {
    if (!isOpen()) return false;
    const key = el && el.dataset && el.dataset.key;
    draw();
    const again = key && $('[data-key="' + CSS.escape(key) + '"]', view());
    (again || view()).focus({ preventScroll: true });
    return true;
  }
  const refresh = (pressed = false) => {
    if (shown()) { if (offs().some(o => offWork(o) === undefined)) askChecks(); draw(!pressed); }       // one just ticked off: what is on its branch is asked at once
    paintButton(); AttackReport.tend();
  };
  function openTask(p, t) { MapView.light(null); FullView.openTask(p.id, t.id); }   // the project view over the panel, the task open (his note: "like the normal task view")
  /* drawn again in place, the focus kept on what had it (by its id, or its data-key), and the panel and each box that
     scrolls kept where they were (by its data-scroll; 1.0.2, his "each time I change the folder from here the
     scrollable list of projects snaps to top"), so the focus put back scrolls nothing; drawn by the watcher or the
     clock (passive), it waits while one of its pickers is open, a wave is renamed or a task is dragged, so none is lost */
  let drawing = false;
  function draw(passive = false) {
    const m = view();
    if (!m || m.hidden) return;
    if (Analyzing.busy()) { if (passive) return; Analyzing.drop(); }       // the board ends on this list: what comes meanwhile waits, a press does not
    const had = document.activeElement && m.contains(document.activeElement) ? document.activeElement : null;
    if (passive && (drag || (had && had.tagName === 'SELECT') || (had && had.matches('.atk-wave-name')))) { undrawn = !!drag; return; }     // nor while a task is dragged, or a wave is renamed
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
    if (r && !r.a.one) moreSeen(r);
    m.replaceChildren(...[
      h('div', { class: 'pv-top' }, h('h2', { id: 'atkTitle', class: 'pv-title' }, 'Attack'),
        h('button', { id: 'atkClose', class: 'icon-btn', type: 'button', 'aria-label': 'Close Attack', title: 'Close (Esc)', html: iconSvg('close', 18), onclick: () => close() })),
      all.length ? tilesEl(all) : null,
      ...(x && x.a.end ? overView(x) : [leadBox(r, getProject(st.pid), v), ...(r ? runView(r, v) : [...pickView(lock), lock ? null : pastView()])])].filter(Boolean));
    m.scrollTop = top;
    for (const e of $$('[data-scroll]', m)) if (tops.has(e.dataset.scroll)) e.scrollTop = tops.get(e.dataset.scroll);
    const again = key && $(key, m);
    drawing = true;                                              // the focus put back scrolls nothing
    if (again) again.focus({ preventScroll: true }); else if (had && !m.contains(document.activeElement)) m.focus({ preventScroll: true });
    drawing = false;
    for (const [f, im] of shots) if (!im.isConnected) shots.delete(f);        // only what is on the wall is kept
    countDown();
    Analyzing.drawn(lock && { p: lp, ids: lock.ids, asks: lock.asks || !!lock.halt });      // the drones wait too while its reading does
    const more = r && !r.a.one && $('.atk-task.scan', m) ? moreLock(r) : null;
    Scanning.drawn(more && { key: r.a.id + ':' + more.at, asks: more.asks });
  }

  /* ---------- the tiles (Several Attacks at Once, Round 1, A1 and A2) ---------- */
  /* What one attack's tile says: how many of its tasks need you, else what it is at. */
  function brief(r) {
    const b = briefOf(r), told = toldTo(r.a);
    return told && (b.tone === 'work' || (b.tone === 'wait' && !stalled(r.a))) ? { ...b, words: leadName(News.speakerOf(r.p)) + ' has it', led: true } : told ? { ...b, led: true } : b;      // left to its leader: its tile says so, unless it needs you all the same
  }
  function briefOf({ p, a }) {
    const own = a.one ? OneClick.brief({ p, a }, viewOf(a)) : null;
    if (own) return own;
    if (a.end) return { tone: 'over', words: (a.stopped ? 'Stopped, ' : 'Over, ') + mergedOf(a) + ' merged' };
    if (between(a)) return { tone: 'ask', words: 'Start wave ' + laterOf(a)[0].n };
    const v = viewOf(a), waits = waitsOf({ p, a }, v), n = waits.length, still = stalled(a);
    if (still) return still === 'closed' ? { tone: 'wait', words: 'T3 is closed' } : { tone: 'ask', words: 'T3 watcher stopped' };
    if (n) return { tone: 'ask', words: n === 1 && waits[0].s.push ? 'The push waits' : n === 1 && !waits[0].title ? 'It needs you' : needSay(n) };
    if (!v) return { tone: 'wait', words: starting.has(runId(a)) ? 'Starting' : 'Waiting for T3' };
    if (stopping(v)) return { tone: 'work', words: 'Stopping' };
    const tones = nowIn(a).filter(x => !x.merged).map(x => stateOf(p, a, x, v)), k = tones.filter(s => s.tone === 'work' && !/^Merging/.test(s.word)).length;
    const of = several(a) ? 'Wave ' + waveNow(a).n + ' of ' + Math.max(...a.waves.map(w => w.n)) + ', ' : '';
    if (v.state === 'finishing') { const at = { review: 'in review', fixing: 'fixing' }[(v.finish || {}).state] || 'testing'; return finishState(v).tone === 'out' ? { tone: 'wait', words: 'Out of usage' } : { tone: 'work', words: of ? of + at : cap1(at) + ', then the push' }; }
    if (of && (k || v.tasks.some(t => t.state === 'merging'))) return { tone: 'work', words: of + (k ? 'at work' : 'merging') };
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
      const b = brief(r), n = sizeOf(r), m = mergedOf(r.a), sp = b.led ? News.speakerOf(r.p) : null;
      const el = tile(r.a.id, 't-' + b.tone + (sp ? ' t-led' : ''), r.p.name + ': ' + b.words + (r.a.end ? '' : ', ' + farWords(r)) + (sp ? '. Left to ' + leadName(sp) : ''), [tilePic(r.p),
        h('span', { class: 'atk-t-text' }, h('span', { class: 'atk-t-name', dir: 'auto' }, r.p.name),
          h('span', { class: 'atk-t-sub' }, h('span', { class: 'atk-t-say' }, r.a.end ? iconEl('tick', 10) : null, b.words), r.a.end ? null : h('span', { class: 'atk-t-n' }, m + '/' + n))),
        sp ? h('span', { class: 'atk-t-face', 'aria-hidden': 'true' }, Leaders.face(sp.l || WORKER, 30)) : null,          // its leader sits on the tile of an attack left to it
        b.tone === 'ask' ? h('span', { class: 'atk-t-dot', 'aria-hidden': 'true' }) : null]);
      if (sp) el.style.setProperty('--ld', sp.color);
      return r.a.end ? h('span', { class: 'atk-tw', role: 'presentation' }, el, h('button', { class: 'icon-btn atk-t-x', type: 'button', 'data-key': 'tx-' + r.a.id, title: 'Put it away. It stays in Past attacks', 'aria-label': 'Put the attack on ' + r.p.name + ' away', html: iconSvg('close', 11), onclick: () => putAway(r.p, r.a) })) : el;
    }), tile('new', 't-new', 'New attack', [h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('plus', 14) }), h('span', { class: 'atk-t-name' }, 'New attack')]));
    arrowKeys(box, '.atk-t');
    return box;
  }
  /* An attack that is over, until you go on to another: what its leader says, what it came to, and its rows, as they were
     while it ran (Attack UX: Methodical, Round 1, 8). */
  const overView = ({ p, a }) => [leadBox(null, p, null, a), h('div', { class: 'atk-over' }, h('p', { class: 'atk-since' }, 'Started ' + fmtStamp(a.at) + ', took ' + took((a.back || a.end) - a.at) + '. ' + cameTo(a) + '.'), overParts(p, a))];
  /* What it came to: 7 merged and pushed, or 6 of 7 merged, not pushed. */
  function cameTo(a) {
    if (a.one) return cap1(OneClick.cameTo(a));
    const all = rowsOf(a).length, n = rowsOf(a).filter(x => x.merged).length, here = unpushed(a).length;
    const words = !n ? 'nothing merged' : (n < all ? n + ' of ' + all : n) + ' merged' + (!here ? ' and pushed' : here < n ? ', ' + here + ' not pushed' : ', not pushed');
    return cap1(a.stopped ? 'stopped, ' + words : words);
  }
  /* Its rows, what you have not ticked first, under what else it left to say. A tile still opens its conversation: as the
     watcher knows it, for as long as it keeps the attack, else the one the task goes on in. */
  function overParts(p, a) {
    const ids = a.waves ? a.waves.map(w => w.id) : [a.id], tracks = ids.some(id => asTracks(a, id));
    const rows = tracks ? [] : rowsOf(a).map(x => {
      const run = T3.attacksSaid().find(y => y.id === (x.w || a.id)), vt = run && run.tasks.find(y => y.key === x.key), t = taskOf(p, x), th = vt && vt.thread ? { id: vt.thread, env: run.env } : (t && T3.latest(t)) || {};
      return { x, t, env: th.env, s: { ...(x.merged || x.let ? standing(p, a, x, null) : { word: 'Not finished', tone: 'wait', icon: 'clock' }), thread: th.id } };
    });
    return [a.dirty ? h('p', { class: 'note' }, 'Your folder was left with ' + plural(a.dirty, 'change', 'changes') + ' of the merge it stopped in.') : null,
      Reviews.topLine(p, a),
      tracks ? tracksEl({ p, a }, ids) : h('ol', { class: 'atk-rows' }, inOrder('over:' + a.id, rows).map(o => rowEl({ p, a }, o, null, o.env)))];
  }

  /* picking a building and its tasks */
  /* A watcher from before several attacks runs one at a time. */
  const oneOnly = () => live().length > 0 && !T3.several();
  function pickView(lock) {
    const no = blocked(), p = getProject(st.pid);
    return [no ? h('p', { class: 'atk-blocked', role: 'status' }, no + '.') : null,
      h('div', { class: 'atk-pick' }, buildingsCol(p),
        lock ? lockedCol(p, lock) : p ? withFinal(Analyzing.under(tasksCol(p)), p) : h('div', { class: 'atk-col atk-tasks' }, h('h3', { class: 'atk-h' }, 'Tasks'), h('p', { class: 'note' }, 'Pick a building to see its unfinished tasks.'))),
      p ? footer(p, false, lock) : null];
  }
  const withFinal = (col, p) => { const f = Reviews.planFinal(p); if (f) col.append(f); return col; };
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
        h('span', { class: 'atk-bld-at' }, iconEl('attack', 12), mergedOf(at.a) + '/' + sizeOf(at)));
      const why = whyNot(b), off = greyed(b), on = p === b, reads = !!lockOf(b);
      return h('button', { class: 'atk-bld' + (on ? ' on' : '') + (off ? ' off' : ''), type: 'button', role: 'option', 'aria-selected': String(on), 'data-key': 'b-' + b.id,
        title: why ? why + '.' : b.name, 'aria-label': b.name + (reads ? ', Claude is reading its tasks' : off ? ', cannot be attacked' : ''),
        onclick: () => { if (st.pid !== b.id) { st.pid = b.id; st.picked = pickedIn(b); st.agent = ''; st.byMs = null; st.folds.clear(); opened.delete('loose'); sure = ''; } draw(); },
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
     already are left out. A milestone folds as it does in the list, with the list's own fold. Its waves take their place
     once it has any, the milestones one press away. */
  function byMilestone(p, fits) {
    return groupsOf(p).filter(g => !(g.ms && milestoneArchived(p, g.ms))).map(g => ({ ms: g.ms, todos: g.todos.filter(fits) })).filter(g => g.todos.length);
  }
  function tasksCol(p) {
    const ws = wavesOf(p), groups = byMilestone(p, isOpenTask), why = greyed(p) ? whyNot(p) : '', byMs = st.byMs == null ? !ws.length : st.byMs;
    const way = (ms, label) => h('button', { class: 'atk-by-opt' + (byMs === ms ? ' on' : ''), type: 'button', 'aria-pressed': String(byMs === ms), 'data-key': 'by-' + (ms ? 'ms' : 'waves'), onclick: () => { st.byMs = ms; draw(); } }, label);
    const head = h('div', { class: 'atk-h-row' }, h('h3', { class: 'atk-h' }, 'Tasks', h('span', { class: 'atk-h-of', dir: 'auto' }, p.name)),
      groups.length ? h('span', { class: 'atk-by', role: 'group', 'aria-label': 'List the tasks by' }, way(false, 'Waves'), way(true, 'Milestones')) : null);
    const cant = why ? h('p', { class: 'atk-cant', role: 'status' }, iconEl('alert', 14), p.name + ' cannot be attacked: ' + why.charAt(0).toLowerCase() + why.slice(1) + '.') : null;
    if (!groups.length) return h('div', { class: 'atk-col atk-tasks' }, head, cant, h('p', { class: 'note' }, 'It has no unfinished task to attack.'));
    const said = h('p', { id: 'atkMoved', class: 'sr-only', role: 'status' });
    if (byMs) return h('div', { class: 'atk-col atk-tasks' }, stripEl(p), head, cant, readingEl(p), h('div', { class: 'atk-groups' }, groups.map(g => msGroup(p, g, groups.length, ws))), said);
    const at = placesOf(p), has = new Set(ws.flatMap(w => w.todos)), rest = byMilestone(p, t => isOpenTask(t) && !has.has(t));
    return h('div', { class: 'atk-col atk-tasks' }, stripEl(p), head, cant, readingEl(p), ws.length ? sortedEl(p, ws) : h('p', { class: 'note atk-first' }, 'No waves yet. Drag a task, and drop it on New wave at the top. Or press Analyze, and Claude suggests some.'),
      h('div', { class: 'atk-groups' }, ws.map(w => waveEl(p, w, at))), noneEl(p, rest, ws.length > 0), said);
  }
  /* The tasks in no wave, under them (B1), by milestone. With waves they fold away behind one line, closed at first, their
     milestones folding as they do in the other list (Attack UX: Methodical, Round 1, 2). One ticked here starts with the
     first wave; dragged into a wave, it waits with that one. */
  function noneEl(p, groups, waves) {
    const n = groups.reduce((k, g) => k + g.todos.length, 0), on = opened.has('loose'), k = groups.reduce((k, g) => k + ticked(g.todos).length, 0);
    if (!waves) return dropZone(h('section', { class: 'atk-none alone', 'aria-label': 'In no wave' }, groups.map(g => h('div', { class: 'atk-none-ms' },
      h('p', { class: 'atk-none-name', dir: 'auto' }, h('span', { class: 'ic atk-flag', 'aria-hidden': 'true', html: iconSvg('flag', 11) }), g.ms ? g.ms.name : 'No milestone'),
      h('ul', { class: 'atk-task-list' }, g.todos.map(t => sortRow(p, taskRow(p, t), t)))))), p, 'none');
    return dropZone(h('section', { class: 'atk-none', 'aria-label': 'In no wave' },
      h('div', { class: 'atk-none-row' }, n ? h('button', { class: 'atk-ms atk-none-h', type: 'button', 'data-key': 'loose', 'aria-expanded': String(on), title: on ? 'Fold them away' : 'Show the tasks in no wave', onclick: () => { if (flip('loose')) revealPart('loose'); } },
        h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(on ? 'caretD' : 'caretR', 10) }), h('span', { class: 'atk-ms-name' }, 'In no wave'), h('span', { class: 'n' }, String(n)), k ? h('span', { class: 'atk-ms-picked' }, k + ' picked') : null) : h('h4', { class: 'atk-none-h' }, 'In no wave'),
        n && !on ? null : h('p', { class: 'note' }, n ? 'Ticked, they start with the first wave. Or drag one into a wave' : 'Every open task is in a wave.')),
      n && on ? h('div', { class: 'atk-groups' }, groups.map(g => msGroup(p, g, groups.length, []))) : null), p, 'none');
  }
  /* One button until it is pressed (M2, 12), which folds them again. Folded, it wears Claude's spark while Claude reads
     some of them. */
  const addBtn = (r = null) => { const reads = !!r && !opened.has('add') && !!moreLock(r); return h('button', { class: 'btn btn-small atk-add-btn' + (reads ? ' reads' : ''), type: 'button', 'data-key': 'add', 'aria-expanded': String(opened.has('add')), title: opened.has('add') ? 'Folds them, and takes out what you ticked' : reads ? 'Claude is reading some of them. Shows the building\u2019s other open tasks' : 'Shows the building\u2019s other open tasks, to add to this attack',
    onclick: () => { if (opened.has('add')) st.picked.clear(); if (flip('add')) { const e = $('.atk-add', view()); if (e) e.scrollIntoView({ block: 'start', behavior: Motion.still() ? 'auto' : 'smooth' }); } } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: reads ? iconSvg('claude', 13) : iconSvg(opened.has('add') ? 'caretD' : 'plus', 11) }), 'Add more of its tasks'); };
  /* The building's other open tasks, for its running attack: ticked, they join it, or the wave at work; dragged to a wave
     not started, they wait with it (A3). Analyze beside its button reads them for the waves to come, and the rows Claude
     reads are blue and cannot be ticked or dragged until it is done (held). Between two waves a tick says only what
     Analyze reads: nothing is at work to join, so there is no button that adds them. */
  function moreCol(r) {
    const { p, a } = r, sorts = canSort(a), groups = moreOf(r), rest = between(a), lock = a.one ? null : moreLock(r), held = new Set(lock ? lock.ids : []);
    const col = h('div', { class: 'atk-col atk-tasks' }, h('div', { class: 'atk-h-row' }, addBtn(r), a.one ? null : moreRead(r, lock)),
      a.one ? null : addsEl(r), lock || !planOf(p).asked || planOf(p).asked.add !== a.id ? null : readingEl(p),
      a.waves && sorts && groups.length ? h('p', { class: 'note atk-more-say' }, (rest ? 'Tick some, and Analyze reads only those. Or drag them to a wave that has not started.' : several(a) ? 'Ticked, they join wave ' + waveNow(a).n + ' now. Or drag them onto a wave.' : 'Ticked, they join the attack now. Or drag them to a new wave, which waits for this one.')) : null,
      groups.length ? h('div', { class: 'atk-groups' }, groups.map(g => msGroup(p, g, groups.length, [], { sorts: !!a.waves && sorts, held }))) : h('p', { class: 'note' }, 'Every unfinished task of it is in the attack.'));
    return a.waves && sorts ? dropZone(col, p, 'none') : col;
  }
  /* Beside the button: Analyze, or while Claude reads, what it is at, for how long, its conversation, one clear way to
     answer while it asks, and Cancel. */
  function moreRead(r, lock) {
    const { p } = r;
    if (lock) {
      const time = h('span', { class: 'atk-lock-time', 'aria-hidden': 'true' }, clockOf(lock.at));
      clearInterval(clockT); clockT = setInterval(() => { if (time.isConnected) time.textContent = clockOf(lock.at); else clearInterval(clockT); }, 1000);
      return h('span', { class: 'atk-lock atk-more-lock' + (lock.asks ? ' asks' : '') }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 14) }),
        h('span', { role: 'status' }, lock.asks ? 'Claude asks you something' : 'Claude is reading ' + plural(lock.n, 'task', 'tasks')), time,
        lock.asks ? h('button', { class: 'btn btn-small atk-answer', type: 'button', 'data-key': 'answer', title: 'Opens its conversation, to answer it', onclick: () => talk(p, lock.env, lock.thread) }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('t3', 13) }), 'Answer it') : openIn(p, lock.env, lock.thread),
        h('button', { class: 'btn btn-small atk-analyze atk-cancel', type: 'button', 'data-key': 'more-read', 'aria-label': 'Cancel the analysis', title: 'Stops Claude and settles its conversation in T3. The rows are as they were', onclick: () => { if (!twice()) cancelMore(r); } },
          h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('close', 12) }), 'Cancel'));
    }
    const no = whyNotMore(r), list = no ? [] : readMore(r), some = list.some(t => st.picked.has(t.id));
    return h('span', { class: 'bt-pick atk-more-an' }, h('button', { class: 'btn btn-small atk-analyze', type: 'button', 'data-key': 'more-read', 'aria-disabled': String(!!no),
      title: no ? no + '.' : 'Claude reads ' + (list.length === 1 ? (some ? 'the ticked task' : 'this task') : (some ? 'the ' + list.length + ' ticked tasks' : 'these ' + list.length + ' tasks')) + ' with what the attack builds, in T3, and sorts ' + (list.length === 1 ? 'it' : 'them') + ' into its waves to come. It starts nothing',
      onclick: () => { if (twice()) return; const why = whyNotMore(r); if (why) toast(why + '.', 'error'); else analyzeMore(); } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 13) }), 'Analyze'),
      h('span', { class: 'bt-w' }, 'runs on'), pickChip(p, 'read', 'the analysis'));
  }
  /* What Claude sorted for an attack that starts its waves by itself, until he adds it: one press puts them in the waves to
     come and tells the watcher, which a file in the Claude folder alone never does. */
  function addsEl(r) {
    const sets = addsOf(r), n = sets.reduce((k, w) => k + w.tasks.length, 0);
    if (!n) return null;
    return h('div', { class: 'atk-read atk-adds', role: 'status' }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 14) }),
      h('span', null, 'Claude sorted ' + plural(n, 'task', 'tasks') + ' into ' + plural(sets.length, 'wave', 'waves') + '. Its waves start by themselves, so ' + (n === 1 ? 'it waits' : 'they wait') + ' for you.'),
      h('button', { class: 'btn btn-small atk-act', type: 'button', 'data-key': 'adds-go', title: 'Puts ' + (n === 1 ? 'it' : 'them') + ' in the waves to come, which start by themselves', onclick: () => { if (blocked()) { toast(blocked() + '.', 'error'); return; } putMore(r); draw(); focusIn('[data-key="add"]'); } }, n === 1 ? 'Add it' : 'Add them'),
      h('button', { class: 'icon-btn atk-read-x', type: 'button', 'data-key': 'adds-x', title: 'Leave them out of the attack', 'aria-label': 'Leave them out of the attack', html: iconSvg('close', 12), onclick: () => { setPlan(r.p, x => { delete x.adds; }); draw(); focusIn('[data-key="add"]'); } }));
  }
  /* The analysis asked for, once its turn is over with no waves, until you put it away; or while the watcher is away and
     cannot say. While Claude reads the building is locked, its heading saying so. */
  function readingEl(p) {
    const q = planOf(p).asked, s = reading(p);
    if (!q) return null;
    const words = s.busy ? 'Claude is reading ' + plural(q.n, 'task', 'tasks') + ' together. Started ' + relAgo(q.at) + '.' : 'Claude stopped reading without sending any waves.';
    return h('div', { class: 'atk-read' + (s.busy ? '' : ' asks'), role: 'status' }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 14) }), h('span', null, words), openIn(p, q.env, q.thread),
      h('button', { class: 'icon-btn atk-read-x', type: 'button', 'data-key': 'read-x', title: s.busy ? 'Stop waiting for it here. Claude goes on in T3' : 'Put this away', 'aria-label': 'Put the analysis away', html: iconSvg('close', 12),
        onclick: () => { setPlan(p, x => { delete x.asked; }); draw(); } }));
  }
  /* Over the waves: whose they are, the tick (C1, his words: "auto start waves"), off until he turns it on, a way back to
     his own after Claude's took their place (B2), and an x that lets them go. */
  const AUTO_TIP = 'Each wave starts by itself once the one before is merged, tested and pushed, without what you let go of. It waits for you when a task did not start, or when something in it waits for a task you let go of. Off, every wave waits for you to start it';
  const autoEl = (key, on, off, set) => h('label', { class: 'atk-auto', title: off || AUTO_TIP }, h('input', { type: 'checkbox', class: 'cb', checked: on, disabled: !!off && !on, 'data-key': key, onchange: e => set(e.target.checked) }), h('span', null, 'Auto start waves'));
  const OLD_T3 = 'Run the T3 setup again first, in Settings, Links';
  function sortedEl(p, ws) {
    const plan = planOf(p), whose = plan.hand === 'made' ? 'Your waves, built one after another.' : 'Claude\u2019s suggestion, ' + fmtStamp(plan.at) + (plan.hand ? ', changed by you.' : '. Change it as you like.');
    return h('div', { class: 'atk-sorted' }, h('p', { class: 'note' }, whose, plan.was ? h('button', { class: 'btn btn-small btn-quiet atk-was', type: 'button', 'data-key': 'g-was', title: 'Your own waves, as they were before Claude\u2019s took their place',
      onclick: () => { const back = bringBack(p); toast('Your own waves of ' + p.name + ' are back.', '', { label: 'Undo', run: back }); } }, 'Bring mine back') : null),
      h('button', { class: 'icon-btn atk-read-x', type: 'button', 'data-key': 'g-x', title: 'Let these waves go', 'aria-label': 'Let these waves go', html: iconSvg('close', 12),
        onclick: () => { const back = dropWaves(p); toast('Let the waves of ' + p.name + ' go.', '', { label: 'Undo', run: back }); } }),
      ws.length > 1 ? autoEl('g-auto', !!plan.auto, tuning() ? '' : OLD_T3, on => { setPlan(p, x => { if (on) x.auto = true; else delete x.auto; }); draw(); }) : null);
  }
  /* A wave (the mock's "A wave's head", as drawn): its box ticks all of it, its name is renamed with a click, its head is
     dragged to another place, and its x takes it apart. */
  const wholeBox = (can, key, name, title, off = '') => {
    const picked = ticked(can).length, all = can.length > 0 && picked === can.length;
    const box = h('input', { type: 'checkbox', class: 'cb atk-ms-cb', checked: all, disabled: !can.length, 'data-key': key, 'aria-label': name, title: !can.length ? off : all ? 'Take them all out' : title,
      onchange: e => { for (const t of can) if (e.target.checked) st.picked.add(t.id); else st.picked.delete(t.id); draw(); } });
    box.indeterminate = !all && picked > 0;
    return box;
  };
  function waveEl(p, w, at) {
    const id = 'g' + w.n, folded = st.folds.has(id), can = w.todos.filter(pickable), k = ticked(can).length;
    const name = h('button', { class: 'atk-wave-title', type: 'button', dir: 'auto', 'data-key': 'name-' + id, title: 'Rename this wave', onclick: e => rename(p, w, e.currentTarget) }, nums(w.name));
    const head = h('div', { class: 'atk-ms-row atk-wave-head', title: 'Drag it, or press Alt and an arrow, to move the whole wave', onkeydown: e => {
        const to = e.altKey && /^Arrow(Up|Down)$/.test(e.key) ? wavesOf(p)[w.n - 1 + (e.key === 'ArrowDown' ? 1 : -1)] : undefined;
        if (!e.altKey || !/^Arrow(Up|Down)$/.test(e.key)) return;
        e.preventDefault(); e.stopPropagation();
        if (to) { moveWave(p, w.i, to.i); draw(); focusIn('[data-key="name-g' + to.n + '"]'); }
      } },
      wholeBox(can, 'a-' + id, 'Attack wave ' + w.n + ', ' + w.name, 'Attack this wave', w.todos.length ? 'Only errands here: they are done away from the screen' : 'It has no task yet'),
      h('button', { class: 'icon-btn atk-wave-fold', type: 'button', 'data-key': 'm-' + id, 'aria-expanded': String(!folded), 'aria-label': (folded ? 'Expand ' : 'Collapse ') + w.name, title: folded ? 'Expand' : 'Collapse', html: iconSvg(folded ? 'caretR' : 'caretD', 10), onclick: () => { if (folded) st.folds.delete(id); else st.folds.add(id); draw(); if (folded) revealPart('m-' + id); } }),
      h('span', { class: 'atk-g-n', 'aria-hidden': 'true' }, String(w.n)), name, h('span', { class: 'n' }, String(w.todos.length)), k && k < can.length ? h('span', { class: 'atk-ms-picked' }, k + ' picked') : null, Reviews.planWaveMag(p, w),
      h('button', { class: 'icon-btn atk-wave-x', type: 'button', 'data-key': 'x-' + id, title: 'Take this wave apart: its tasks stay, in no wave', 'aria-label': 'Take wave ' + w.n + ' apart', html: iconSvg('close', 11), onclick: () => {
        const back = changePlan(p, x => { x.waves.splice(w.i, 1); if (x.waves.length && x.hand !== 'made') x.hand = 'changed'; });
        toast('Took ' + waveSaid(w.own, w.n) + ' apart.', '', { label: 'Undo', run: back });
      } }));
    dragOf(head, { wave: w.i }, w.name);
    return dropZone(h('section', { class: 'atk-msg atk-wave', 'aria-label': 'Wave ' + w.n + (w.own ? ', ' + w.own : '') }, head, folded ? null : needEl(needOf(p, w.n - 1, w.needs, w.todos.map(t => t.id), at, k => k + 1)),
      folded ? null : w.todos.length ? h('ul', { class: 'atk-task-list' }, w.todos.map(t => sortRow(p, taskRow(p, t), t))) : h('p', { class: 'atk-wave-empty' }, 'Drop tasks here')), p, w.i);
  }
  /* The numbers in a button or a name of the pixel font, in the body font, as the rest of the city's are: a 5 there looks like
     an S, a 2 like an 8 (Attack UX: Methodical, Round 1, 3). */
  const nums = text => h('span', null, String(text).split(/(\d+)/).map((bit, i) => (i % 2 ? h('span', { class: 'atk-num' }, bit) : bit)));
  /* Renamed in its place: Enter or leaving it keeps the name, none gives it back its number, Esc leaves it as it was. */
  function rename(p, w, at) {
    const field = h('input', { class: 'field atk-wave-name', value: w.own, placeholder: 'Wave ' + w.n, 'aria-label': 'The name of wave ' + w.n, maxlength: 120, dir: 'auto' });
    let left = false;
    const done = keep => {
      if (left) return;
      left = true;
      const v = field.value.trim();
      if (keep && v !== w.own) board(p).edit(list => { list[w.i].name = v; });
      draw(); focusIn('[data-key="name-g' + w.n + '"]');
    };
    field.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Enter' || e.key === 'Escape') { e.preventDefault(); done(e.key === 'Enter'); } });
    field.addEventListener('blur', () => done(true));
    at.closest('.atk-wave-head').draggable = false;            // so the words in it can be picked with the mouse
    at.replaceWith(field); field.focus(); field.select();
  }
  /* A milestone with its box, its name, which folds it, and its tasks. waves: the building's, each of their tasks wearing
     its wave's number; in a running attack, sorts: its tasks can be dragged to a wave not started, and held: those Claude
     reads now. */
  function msGroup(p, { ms, todos }, n, waves, { sorts = true, held = null } = {}) {
    const id = ms ? ms.id : 'none', name = ms ? ms.name : 'No milestone', folded = !!(ms && ms.collapsed), fold = ms ? () => { ms.collapsed = !ms.collapsed; changed(p, { touch: false }); draw(); if (!ms.collapsed) revealPart('m-' + ms.id); } : null;     // the list's own fold: not work
    const inWave = new Map(waves.flatMap(w => w.todos.map(t => [t, w]))), reads = t => !!held && held.has(t.id), can = todos.filter(t => pickable(t) && !reads(t)), picked = ticked(can).length;
    /* one click picks every task of the milestone, and you take out the ones you don't want (row 9); errands stay out */
    const whole = wholeBox(can, 'a-' + id, 'Pick all of ' + name, 'Pick ' + (can.length === 1 ? 'its task' : 'all ' + can.length), 'Only errands here: they are done away from the screen');
    const head = fold ? h('button', { class: 'atk-ms', type: 'button', 'data-key': 'm-' + id, 'aria-expanded': String(!folded), title: (folded ? 'Expand ' : 'Collapse ') + name, onclick: fold },
      h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(folded ? 'caretR' : 'caretD', 10) }), h('span', { class: 'ic atk-flag', 'aria-hidden': 'true', html: iconSvg('flag', 12) }),
      h('span', { class: 'atk-ms-name', dir: 'auto' }, nums(name)), h('span', { class: 'n' }, String(todos.length)), picked ? h('span', { class: 'atk-ms-picked' }, picked + ' picked') : null)
      : n < 2 ? null : h('p', { class: 'atk-ms atk-ms-none' }, h('span', { class: 'atk-ms-name' }, nums(name)), h('span', { class: 'n' }, String(todos.length)));
    const row = t => {
      const w = inWave.get(t), li = taskRow(p, t, { wave: w, loose: reads(t) });
      if (!reads(t)) return sorts ? sortRow(p, li, t) : li;
      li.classList.add('scan');                                  // Claude reads it: only its title opens
      for (const e of li.children) if (!e.matches('.atk-task-body')) e.inert = true;
      return li;
    };
    return h('section', { class: 'atk-msg', 'aria-label': name }, head ? h('div', { class: 'atk-ms-row' + (sorts ? ' grips' : '') }, whole, head) : null, folded ? null : h('ul', { class: 'atk-task-list' }, todos.map(row)));
  }
  /* A task: its box, its title, which opens it in the project view (his note: "when you click a task it opens the task
     for you, like the normal task view"), and what it needs first, in view picked or not: a round to press on a task with
     no round (his notes: "I can barely tell when the needs a round is on" and "The round situation foreach task should
     be visible without checking it"), else the round it has, which cannot be marked here ("The ones with unanswered
     or answered round, you cannot do the needs a wizard"). An errand is greyed and cannot be picked ("Errands should
     be grayed out"). In the milestones' list one in a wave wears its wave's number. loose: no box, on one Claude
     reads now. Between two waves a tick is for Analyze alone, so the row says what it would run on in a wave to come. */
  function taskRow(p, t, { loose = false, wave = null } = {}) {
    const off = errand(t), on = !off && st.picked.has(t.id), r = here(), rest = !!r && between(r.a), adding = !!r && !rest;
    const box = loose ? null : h('input', { type: 'checkbox', class: 'cb', checked: on, disabled: off, 'data-key': 'c-' + t.id, 'aria-label': (rest ? 'Have Claude read ' : 'Attack ') + t.text,
      title: off ? 'An errand is done away from the screen: it cannot be attacked' : rest ? 'Pick it for Analyze' : 'Pick it for the attack',
      onchange: e => { if (e.target.checked) st.picked.add(t.id); else st.picked.delete(t.id); draw(); } });
    const title = h('button', { class: 'atk-task-text', type: 'button', dir: 'auto', 'data-key': 't-' + t.id, title: 'Open this task', onclick: () => openTask(p, t) }, t.text);
    const meta = off ? h('span', { class: 'atk-task-meta' }, shiftTag(t, '', true), 'Done away from the screen') : leftMark(t);   // work an attack left on a branch: picked, it goes on from there (1.0.21)
    /* what it runs on, on a task picked and on one with a model of its own; its list opens under the row (1.0.23) */
    const chip = !off && (on || ownAgent(p, t.id) || st.agent === t.id) ? agentChip(t.id, runsAs(p, t.id, t, adding), t.text, () => pickList(p, t.id, t, adding)) : null, who = Reviews.by(p, t, 20);
    return h('li', { class: 'atk-task' + (on ? ' on' : '') + (off ? ' off' : ''), 'data-id': t.id }, box, wave ? h('span', { class: 'atk-g-n', title: 'In wave ' + wave.n + (wave.own ? ', ' + wave.own : ''), role: 'img', 'aria-label': 'In wave ' + wave.n }, String(wave.n)) : null,
      h('span', { class: 'atk-task-body' }, who ? h('span', { class: 'rv-t' }, who, title) : title, meta, off ? null : waitEl(p, t, on && !rest)), chip, off ? null : roundCell(p, t));
  }
  /* A task the analysis has waiting for another that is not built: which, and why. In gold once the order is against it, and
     nothing stops you: the other is in the same wave or a later one, or is not coming at all. */
  function waitEl(p, t, on) {
    const w = waitsFor(p, t.id);
    if (!w) return null;
    const r = runOf(p), at = placesOf(p), mine = at.has(t.id) ? at.get(t.id) : on && r ? (r.a.waves || []).findIndex(x => x.id === runId(r.a)) + (r.a.waves ? 0 : 1) : -1;
    const names = w.left.map(x => lineTitle(x.text)), same = mine >= 0 && w.left.some(x => at.get(x.id) === mine), late = mine >= 0 && w.left.some(x => at.get(x.id) > mine);
    const warn = same || late || (on && w.left.some(x => !(r ? at.has(x.id) : st.picked.has(x.id))));
    return h('span', { class: 'atk-wait' + (warn ? ' warn' : ''), dir: 'auto' }, warn ? h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('alert', 12) }) : null,
      h('span', null, 'Waits for ' + (names.length > 1 ? names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1] : names[0]) + (w.why ? ': ' + w.why.replace(/[.\s]+$/, '') : '') + '.'
        + (same ? ' In one ' + (r && !r.a.waves ? 'attack' : 'wave') + ' they are built at the same time.' : late ? ' That comes in a later wave.' : '')));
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
    return h('span', { class: 'atk-needs' }, Reviews.pickMag(p, t), hat, press('k-', mock, mockSpan(16), 'Needs a mock',
      mock ? 'Needs a mock: ' + (need ? 'its round comes with a mock' : withRound ? 'Claude makes a mock after your answers, before it builds' : 'Claude makes a mock first, before it builds') + '. Click to take it off'
        : 'Click if it needs a mock: Claude then ' + (need ? 'sends a mock with its round' : 'makes a mock first, before it builds'), setNeedMock));
  }
  /* the folder, the agent, and Attack */
  function footer(p, adding, lock = null) {
    const no = blocked() || (adding ? '' : oneOnly() ? 'Run the T3 setup again, in Settings, Links: until then one attack runs at a time' : greyed(p) ? 'Pick a building with a folder ready' : whyNot(p)), n = st.picked.size, sets = adding ? [] : picks(p), big = sets.find(w => w.todos.length > PICK_MAX);
    const folders = OpenInClaude.places(p).folders, f = adding ? here().a.folder : OpenInClaude.folderFor(p);
    const folderLine = adding ? null : folders.length > 1
      ? h('label', { class: 'atk-line' }, h('b', null, 'Folder:'), ' ', h('select', { id: 'atkFolder', class: 'field atk-select', onchange: e => { OpenInClaude.keepFolder(p, e.target.value); askChecks(); draw(); } },
        folders.map(x => h('option', { value: x, selected: x === f }, folderName(p, x) + '  ·  ' + x))))
      : h('p', { class: 'atk-line' }, h('b', null, 'Folder:'), ' ', f ? folderEl(p, f) : h('span', { class: 'atk-path' }, 'none'));
    const cantRead = adding ? '' : whyNotRead(p), nRead = adding ? 0 : toRead(p).length, stays = adding ? '' : leftThere(f);
    const noReview = !adding && boxOn(p, null) && !reviewing() && !!T3.watched(), noFirst = !adding && firstOn(p, null) && !readsFirst() && !!T3.watched(), owns = !tuning() && T3.watched() && (ownAgent(p, 'merge') || p.todos.some(t => st.picked.has(t.id) && ownAgent(p, t.id)));
    const why = lock ? '' : no ? no + '.' : !n ? (!adding && wavesOf(p).length ? 'Tick the waves or the tasks to attack.' : 'Pick the tasks to attack.') : big ? 'A wave starts at most ' + PICK_MAX + ' tasks at once: take ' + (big.todos.length - PICK_MAX) + ' out of wave ' + big.n + '.' : !sets.length && n > PICK_MAX ? 'An attack starts at most ' + PICK_MAX + ' tasks at once: take ' + (n - PICK_MAX) + ' out.' : '';
    /* what is worth knowing with nothing in the way: when each wave starts, and what a watcher from before leaves out */
    const also = why || lock ? '' : noReview ? 'Run the T3 setup again, in Settings, Links: until then nothing is reviewed.' : noFirst ? 'Run the T3 setup again, in Settings, Links: until then each task is committed without waiting for you.' : owns ? 'Run the T3 setup again, in Settings, Links: until then every task runs on the attack\u2019s agent.' : '';
    const order = why || lock || sets.length < 2 ? '' : 'Wave ' + sets[0].n + ' starts now, with ' + plural(sets[0].todos.length, 'task', 'tasks') + '. ' + (planOf(p).auto && tuning() ? 'Wave ' + sets[1].n + ' starts by itself once it is done.' : 'Wave ' + sets[1].n + ' waits for you to start it.');
    const read = adding ? null : lock ? h('button', { id: 'atkAnalyze', class: 'btn atk-analyze atk-cancel', type: 'button', 'aria-label': lock.one ? 'Cancel it' : 'Cancel the analysis', title: lock.one ? 'Stops Claude, and nothing starts. Your ticks stay' : 'Stops Claude and settles its conversation in T3. Your ticks stay', onclick: () => { if (!twice()) cancelRead(p); } },
      h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('close', 13) }), 'Cancel')
      : h('button', { id: 'atkAnalyze', class: 'btn atk-analyze', type: 'button', 'aria-disabled': String(!!cantRead),
        title: cantRead ? cantRead + '.' : 'Claude reads ' + (n ? 'the ' + nRead + ' picked tasks' : 'all ' + nRead + ' open tasks') + ' together, in T3, and says which should wait for others. It starts nothing and changes nothing',
        onclick: () => { if (twice()) return; const no = whyNotRead(p); if (no) $('#atkWhy', view()).textContent = no + '.'; else if (planOf(p).hand && wavesOf(p).length) ask('read'); else analyze(); } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 14) }), 'Analyze');
    /* A box for each thing to press, with the models it runs on in it (Pick the Model, Round 2, B1): Analyze, Extra review and
       Attack, or for a running attack Extra review and Add. */
    const goBtn = h('button', { id: 'atkGo', class: 'btn btn-accent atk-go', type: 'button', 'aria-disabled': String(!!why), 'aria-describedby': 'atkWhy',
      onclick: () => { if (!why) go(); } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('attack', 16, '#FFFFFF') }),
      nums(adding ? (n ? 'Add ' + plural(n, 'task', 'tasks') : 'Add') + (several(here().a) ? ' to wave ' + waveNow(here().a).n : n ? '' : ' to the attack')
        : sets.length > 1 ? 'Attack in ' + sets.length + ' waves' : sets.length && !sets[0].plain ? 'Attack wave ' + sets[0].n : sets.length ? 'Attack with ' + plural(sets[0].todos.length, 'task', 'tasks') : 'Attack'));
    const r = adding ? here() : null, one = !!r && !!r.a.one, v = r ? viewOf(r.a) : null, box = (head, on, ...rest) => h('div', { class: 'atk-box' }, h('div', { class: 'atk-box-b' }, head), on ? h('div', { class: 'atk-box-on' }, on) : null, rest);
    const part = (key, name) => agentChip(key, runsAs(p, key, null, adding), name, () => pickList(p, key, null, adding));
    const el = h('div', { class: 'atk-foot' + (lock ? ' locked' : '') }, folderLine, stays ? h('p', { class: 'atk-line atk-stays' }, stays) : null, Usage.attackLine(),   // where Claude's session stands (1.0.18, D1)
      h('div', { class: 'atk-boxes' + (adding ? ' two' : '') },
        adding ? null : box(read, [pairOf('runs on', pickChip(p, 'read', 'the analysis')),
          pairOf('may suggest', agentChip('least', { label: leastWords() + ' and up', x: { model: least().a.model, effort: least().effort }, title: 'The lightest model and lowest effort Claude may suggest when it analyzes. What you pick yourself can be anything. Click to change it' }, 'the least Claude may suggest', leastList), 'and up')]),
        one ? null : box([Reviews.button(p, r, boxAt), moreBtn('extra', '?', 'What Extra review is')],
          !boxOn(p, r) || !reviewing() ? null : !r ? pairOf('runs on', part('review', 'the reviews')) : v ? pairOf('runs on', runChip(p, r, 'review', { on: v.reviewer }, 'the reviews', 'The next review')) : null),
        box(goBtn, adding ? pairOf('runs on', part('add', 'what you add')) : [pairOf('tasks', pickChip(p, 'all', 'the tasks')), pairOf('merges', part('merge', 'the merges'))], one ? null : readBox(p, r))),
      h('p', { id: 'atkWhy', class: 'note atk-why', role: 'status' }, why || [order, also].filter(Boolean).join(' ')), one ? null : Reviews.says(p, r, opened.has('extra')),
      /* waves of his own: a warning first (B2, his note) */
      !adding && sure === 'read' && !cantRead ? sureEl('read', 'Claude sorts them all again, and its waves take the place of yours. You can bring yours back.', 'Analyze', () => { sure = ''; analyze(); draw(); focusIn('#atkAnalyze'); }, '#atkAnalyze') : null);
    if (lock) for (const e of $$(':scope > *, .atk-box, .atk-box > *', el)) if (!e.contains(read) && !e.parentNode.closest('[inert]')) e.inert = true;
    return el;
  }

  /* The rows in the order of what needs you (Attack UX: Intention, Round 1, A2: "The tasks that wait for you, then the
     merged ones you have not ticked, then the rest"), each wave its own; one merged and ticked is last. A round answered whole
     keeps its place while it counts its minute, Wait beside it (Attack UX: Methodical, Round 1, 13). No row moves while the
     pointer is on the list: the new order waits until it leaves. */
  const orders = new Map();                                  // run id -> its rows' keys, as they show
  let onRows = false, unsorted = false;
  function inOrder(id, rows) {
    const rank = o => (o.s.tone === 'ask' || o.s.act || o.s.round ? 0 : o.s.tone !== 'merged' ? 2 : o.t && !o.t.done ? 1 : 3);
    return held(id, rows.map((o, i) => ({ o, i })).sort((x, y) => rank(x.o) - rank(y.o) || x.i - y.i).map(x => x.o));
  }
  function held(id, want) {
    const had = orders.get(id);
    if (onRows && had) {
      const at = o => { const i = had.indexOf(o.x.key); return i < 0 ? had.length : i; }, stay = [...want].sort((x, y) => at(x) - at(y));
      if (stay.some((o, i) => o !== want[i])) unsorted = true;
      return stay;
    }
    orders.set(id, want.map(o => o.x.key));
    return want;
  }
  function overRows(on) { if (onRows === on) return; onRows = on; if (!on && unsorted) { unsorted = false; if (shown()) draw(true); } }

  /* A task's row in an attack, one line high until it has something to say: why it stands there and its button under its
     title, its state on its tile. The same while the attack runs and once it is over, its title opening the task and its tile
     the conversation; one merged and ticked off wears its tick, dimmed (Attack UX: Methodical, Round 1, 8).
     v: the watcher's word on its run, none once the attack is over: nothing is left to press then. */
  const nowEl = s => (s.now ? h('span', { class: 'atk-state-why atk-now', dir: 'auto' }, h('b', null, 'Now:'), ' ' + s.now) : null);
  function rowEl(r, { x, s, t }, v, env = v && v.env) {
    const { p, a } = r, vt = v && v.tasks.find(y => y.key === x.key), src = v && (v.merge || {}).current === x.key ? v.merge : vt;
    const canTune = tuning() && !!vt && !x.merged && !x.let && !['merged', 'let', 'letting', 'failed', 'merging'].includes(vt.state) && !stopping(v);
    const goes = letBtn(a, x, s, v, vt), lets = s.off ? null : goes, acts = [s.off ? goes : null, actBtn(x.key, s, src), s.notes ? notesBtn(p, a, x, v) : null, skipBtn(a, x.key, s, src)].filter(Boolean), chip = canTune ? runChip(p, r, x.key, vt, x.title, x.title) : null, mag = Reviews.rowMag(r, x, vt), it = Reviews.askBtn(p, a, x);
    const waits = s.round && t && t.round, ticked = s.tone === 'merged' && !!t && t.done;
    if (looking && t && looking === t.id && !waits) looking = '';
    return h('li', { class: 'atk-row t-' + s.tone + (ticked ? ' ticked' : ''), 'data-row': x.key },
      h('span', { class: 'atk-dot', 'aria-hidden': 'true', html: ticked ? iconSvg('tick', 12) : '' }),
      h('span', { class: 'atk-row-text' },
        h('span', { class: 'atk-row-top' }, t ? h('button', { class: 'atk-row-title', type: 'button', dir: 'auto', 'data-key': 'r-' + t.id, title: (ticked ? 'Ticked off. ' : '') + 'Open this task. Its branch: ' + x.branch, onclick: () => openTask(p, t) }, x.title)
          : h('span', { class: 'atk-row-title', dir: 'auto', title: 'Its branch: ' + x.branch }, x.title), lets || chip || mag || it ? h('span', { class: 'atk-row-side' }, lets, chip, mag, it) : null),
        nowEl(s),
        s.why ? h('span', { class: 'atk-state-why', dir: 'auto' }, String(s.why)) : null, s.then ? h('span', { class: 'atk-state-why atk-state-then', dir: 'auto' }, s.then) : null, Reviews.rowLine(p, a, x), acts.length ? h('span', { class: 'atk-acts' }, acts) : null,
        sure === x.key && vt && !x.let && !x.merged ? letSure(a, x, s, v, src)
          : sure === x.key && v && a.one && x.merged && !x.out ? sureEl(x.key, OneClick.outWords(a), 'Take it out', () => { sure = ''; OneClick.press(r, 'out', x.key); draw(); view().focus({ preventScroll: true }); }, '[data-key="let-' + CSS.escape(x.key) + '"]') : null),
      waits ? roundTile(p, x, t, s, env) : tileOf(p, x, s, env, t), waits && looking === t.id && !roundState(t).done ? warnEl(p, t) : null);
  }
  /* ---------- the same attack as tracks (his task "Show an attack as tracks, to see where its hours went"; Attack UX:
     Creative, Round 1, A1 and A1a: "While it runs, and after"): a line for each task over the hours, drawn by 75-tracks.js
     from what the T3 watcher kept. One switch, at the right of the leader's line, for every attack:
     List or Tracks, kept on this computer, and while it runs Pictures too, the wall, for this visit. ---------- */
  const SEE_KEY = 'nullovation-city:attackView', SEES = [['list', 'List', 'A row for each task: what it is at now'], ['tracks', 'Tracks', 'A line for each task over the hours: where the time went'], ['pictures', 'Pictures', 'A card for each task: what it looks like so far']];
  let sees = 'list';
  try { if (localStorage.getItem(SEE_KEY) === 'tracks') sees = 'tracks'; } catch (e) { /* the list */ }
  const trackOf = (x, id) => x.track || readTrack(((watchedRun(id) || { tasks: [] }).tasks || []).find(t => t.key === x.key)).track || null;
  const runRows = (a, id) => rowsOf(a).filter(x => !a.waves || x.w === id);
  /* Whether a run has any: one built by a watcher from before tracks has none, and shows its list. */
  const tracked = (a, id) => runRows(a, id).some(x => trackOf(x, id));
  const asTracks = (a, id) => sees === 'tracks' && tracked(a, id);
  function seeEl(a) {
    const has = (a.waves || [a]).some(w => tracked(a, w.id));
    if (a.end && !has) return null;
    const old = !has && !T3.able('tracks'), as = (sees === 'tracks' && old) || (sees === 'pictures' && a.end) ? 'list' : sees;      // an attack that is over has no wall
    return h('div', { class: 'atk-by atk-see', role: 'group', 'aria-label': 'Show the attack as' }, SEES.filter(([k]) => k !== 'pictures' || !a.end).map(([k, label, tip]) => {
      const off = k === 'tracks' && old, on = k === as;
      return h('button', { class: 'atk-by-opt' + (on ? ' on' : ''), type: 'button', 'aria-pressed': String(on), 'aria-disabled': String(off), 'data-key': 'see-' + k + '-' + a.id, title: off ? OLD_T3 : tip, onclick: () => {
        if (off || on) return;
        sees = k; sure = looking = '';
        try { if (k !== 'pictures') localStorage.setItem(SEE_KEY, k); } catch (e) { /* this visit only */ }
        draw();
      } }, label);
    }));
  }
  /* The tracks of an attack's runs: what waits for you first, then what is at work, then what is in, the latest first. v: the
     watcher's word while it runs, for what each row's end says and opens. */
  function tracksEl({ p, a }, ids, v = null) {
    const over = !v, runs = ids.map(id => ({ id, w: (a.waves || []).find(y => y.id === id), said: watchedRun(id) }));
    const endOf = o => a.back || (o.w || a).end || a.end || 0, now = over || a.back ? Math.max(...runs.map(endOf)) || Date.now() : stalled(a) === 'stopped' ? T3.heardAt() : Date.now();
    const rows = runs.flatMap(o => runRows(a, o.id).map(x => {
      const out = x.merged || x.let || (over ? endOf(o) : 0) || now, s = v ? stateOf(p, a, x, v) : null;
      return { x, t: taskOf(p, x), key: x.key, title: x.title, version: x.version || '', in: x.merged || 0, out: x.merged ? 0 : x.let || 0, segs: Tracks.stretches(trackOf(x, o.id), Math.min(out, now)), end: s && trackEnd(p, x, s, v.env) };
    }));
    const fin = v && v.state === 'finishing' && !stopping(v) ? atRest(a, finishState(v)) : null;
    const at = r => r.in || r.out, last = r => (r.segs[r.segs.length - 1] || [])[0], rank = r => (at(r) ? 2 : last(r) === 'h' ? 0 : 1);
    const order = held('tracks:' + ids[0] + (over ? ':over' : ''), rows.map((r, i) => ({ r, i })).sort((x, y) => rank(x.r) - rank(y.r) || at(y.r) - at(x.r) || x.i - y.i).map(y => y.r));
    return Tracks.el({ rows: order, now, over: over || !!a.back, from: Math.min(...runs.map(o => (o.w || a).at || a.at)), base: a.one ? 'Its branch' : a.base || (runs[0].said || {}).base || 'main',       // one its leader made goes on a branch of its own, and its hours end as it comes back
      finish: runs.flatMap(o => Tracks.stretches(readTrack(o.w || a).track || readTrack((o.said || {}).finish).track, endOf(o) || now)),
      pushed: a.one ? [] : runs.filter(o => (o.w ? o.w.pushed : a.pushed) && endOf(o)).map(endOf),
      mainEnd: fin && ['ask', 'fail'].includes(fin.tone) ? trackEnd(p, { key: 'finish' }, { ...fin, thread: (v.merge || {}).thread }, v.env) : null, open: r => openTask(p, r.t) });
  }
  /* What a row's end says while it runs: its tile's state in a word, opening the same, or its round's hat and count, which
     opens the round in the wizard. The buttons that move it along are in the list. */
  const SHORT = [[/^Done, /, 'In line'], [/^Running its tests/, 'Tests'], [/^Building a wizard/, 'Its round'], [/^Making a mock/, 'Its mock'], [/^Being reviewed/, 'In review'], [/^Fixing/, 'Fixing'], [/^Waits/, 'Waits'], [/^Waiting for the/, 'Starting'], [/^Out of/, 'No usage'], [/stopped|on an error/i, 'Stopped']];
  function trackEnd(p, x, s, env) {
    if (['merged', 'let'].includes(s.tone)) return null;
    const t = taskOf(p, x), rs = s.round && t && t.round ? roundState(t) : null;
    if (rs) return h('button', { class: 'tk-tile t-' + s.tone, type: 'button', 'data-key': 'tw-' + x.key, title: (rs.done ? 'Opens ' : 'Answers ') + t.round.title + ' in your wizard', onclick: () => Rounds.wizard(p, t) },
      h('span', { class: 'hat ' + HAT_CLASS[hatKind(t)], 'aria-hidden': 'true', html: hatSvg(14) }), rs.answered + '/' + rs.total);
    const word = s.tone === 'ask' ? 'Needs you' : (SHORT.find(([re]) => re.test(s.word)) || [0, s.word])[1], cls = 'tk-tile t-' + (/^(Merging|Committing)/.test(s.word) ? 'done' : s.tone), tip = s.word + (s.sub ? ', ' + s.sub : '') + '.';
    return env && s.thread ? h('button', { class: cls, type: 'button', 'data-key': 'tk-' + x.key, title: tip + ' Opens its conversation', onclick: () => talk(p, env, s.thread, t) }, word) : h('span', { class: cls, title: tip }, word);
  }
  /* ---------- the wall of pictures (Attack UX: Creative, Round 1, A3: "A wall of cards", three in a row) ---------- */
  /* A picture's element is kept while it is on the wall, so a wall drawn again, as it is at each word of the watcher's, never
     blinks. One smaller than a card shows at its own size. */
  const shots = new Map(), missing = new Set();                  // a picture's file -> its element; those no longer kept
  function shotEl(file) {
    if (!shots.has(file)) {
      const im = h('img', { alt: '', draggable: 'false', class: 'off' });
      shots.set(file, im);
      Promise.resolve(ChatFiles.look(file)).then(x => {
        if (x) { im.src = x.url; im.classList.toggle('small', x.w < 280); im.classList.remove('off'); } else { shots.delete(file); missing.add(file); refresh(); }
      });
    }
    return shots.get(file);
  }
  const fmtAt = at => (new Date(at).toDateString() === new Date().toDateString() ? fmtTime(at) : fmtStamp(at));
  function wallEl(r, v, list, id) {
    const pics = v ? T3.picturesOf(v.id) : {};
    return h('ul', { class: 'atk-wall' }, inOrder(id, list.map(x => ({ x, s: stateOf(r.p, r.a, x, v), t: taskOf(r.p, x) }))).map(o => cardEl(r, o, v, (pics[o.x.key] || []).filter(y => !missing.has(y.file)))));
  }
  /* A task's card: its last picture, its title, and its tile, a round's with its hat and Done, as in the list. What waits for
     a press keeps its reason and its button here too. */
  function cardEl(r, { x, s, t }, v, pics) {
    const { p, a } = r, vt = v && v.tasks.find(y => y.key === x.key), src = v && (v.merge || {}).current === x.key ? v.merge : vt, waits = s.round && t && t.round, last = pics[pics.length - 1], env = v && v.env;
    const acts = [s.off ? letBtn(a, x, s, v, vt) : null, actBtn(x.key, s, src), s.notes ? notesBtn(p, a, x, v) : null, skipBtn(a, x.key, s, src)].filter(Boolean), asked = s.off && sure === x.key, said = last || waits || !s.thread ? '' : lastWords(s.thread);
    const large = () => ChatFiles.view(pics.map(y => y.file), pics.length - 1, { title: x.title, say: i => fmtAt(pics[i].at) });
    return h('li', { class: 'atk-card t-' + s.tone + (s.tone === 'merged' && t && t.done ? ' ticked' : ''), 'data-row': x.key },
      last ? h('button', { class: 'atk-pic', type: 'button', 'data-key': 'pic-' + x.key, title: fmtAt(last.at) + '. See it large' + (pics.length > 1 ? ', and the ones before it' : ''),
        'aria-label': 'What ' + x.title + ' looked like at ' + fmtAt(last.at) + ', see it large' + (pics.length > 1 ? ', with ' + (pics.length - 1) + ' before it' : ''), onclick: large }, shotEl(last.file),
        pics.length > 1 ? h('span', { class: 'atk-pic-dots', 'aria-hidden': 'true' }, pics.map(y => h('i', { class: y === last ? 'on' : null }))) : null)
        : h('div', { class: 'atk-pic none' }, waits ? h('span', { class: 'hat ' + HAT_CLASS[hatKind(t)], 'aria-hidden': 'true', html: hatSvg(46) }) : null,
          h('span', { class: 'atk-pic-said', dir: 'auto' }, waits ? 'It asks before it builds: ' + t.round.title : said ? '\u201C' + said + '\u201D' : ['merged', 'let'].includes(s.tone) ? 'No picture' : 'No picture yet')),
      h('div', { class: 'atk-card-text' }, t ? h('button', { class: 'atk-row-title', type: 'button', dir: 'auto', 'data-key': 'r-' + t.id, title: 'Open this task. Its branch: ' + x.branch, onclick: () => openTask(p, t) }, x.title)
        : h('span', { class: 'atk-row-title', dir: 'auto', title: 'Its branch: ' + x.branch }, x.title),
        (acts.length || asked) && s.why ? h('span', { class: 'atk-state-why', dir: 'auto' }, String(s.why)) : null, acts.length ? h('span', { class: 'atk-acts' }, acts) : null, asked ? letSure(a, x, s, v, src) : null),
      waits ? roundTile(p, x, t, s, env) : tileOf(p, x, s, env, t), waits && looking === t.id && !roundState(t).done ? warnEl(p, t) : null);
  }
  const PLAIN_LAST = 'The full tests, then the push';
  /* the running attack: a row per task, then the last step. In waves, a part for each of them (A2 of Attack Waves) */
  function runView(r, v) {
    const { p, a } = r, m = (v && v.merge) || {}, f = (v && v.finish) || {}, env = v && v.env;
    const rowsIn = (list, v, id) => inOrder(id, list.map(x => ({ x, s: stateOf(p, a, x, v), t: taskOf(p, x) }))).map(o => rowEl(r, o, v));     // v: the watcher's word on its wave, one that is done too
    const stops = stopping(v), rest = between(a), many = several(a), still = stalled(a);
    const into = a.one ? OneClick.about(v) : (v && v.base ? (a.review ? 'A second Claude reviews the finished tasks you picked, and each is merged into ' : 'Each finished task is merged into ') + v.base + ', one at a time.' + (a.readFirst ? ' Each waits in your folder, not committed, until you have read it.' : '') + ' ' : '')
      + 'Once every task ' + (many ? 'of a wave ' : '') + 'is merged, Claude runs the full tests, then pushes.';
    /* The last step, the list's last row from the start (M1, 4): the full tests and the push, how many commits wait for it,
       and once it is at it what it runs and what it needs, in its place. The merge conversation opens from its tile. */
    const lastEl = () => {
      if (!v || stops) return null;
      if (a.one) return OneClick.lastRow(r, v, sure, () => { sure = ''; });
      const fs = v.state === 'finishing' ? finishState(v) : null, n = unpushed(a).length, tune = tuning(), title = Reviews.lastTitle(p, a), mag = !fs && Reviews.lastRun(p, a) ? Reviews.finalMag(r) : null;
      const s = { ...atRest(a, fs || { word: many ? 'After its last task' : 'After the last task', tone: 'wait', icon: 'clock' }), thread: m.thread };
      return h('li', { class: 'atk-row atk-last t-' + s.tone, 'data-row': 'finish' }, h('span', { class: 'atk-dot', 'aria-hidden': 'true' }),
        h('span', { class: 'atk-row-text' }, h('span', { class: 'atk-row-top' }, h('span', { class: 'atk-row-title' }, nums(title)), tune || mag ? h('span', { class: 'atk-row-side' }, tune ? runChip(p, r, 'merge', m, 'the merges', 'The merge conversation') : null, mag) : null),
          h('span', { class: 'atk-state-why' }, n ? 'Nothing is pushed yet: ' + (n === 1 ? '1 commit waits' : n + ' commits wait') + ' on this PC' + (title === PLAIN_LAST ? '.' : ', for the tests and the review.') : 'Nothing is pushed before that.'),
          nowEl(s), Reviews.lastLine(p, a), s.why ? h('span', { class: 'atk-state-why', dir: 'auto' }, s.why) : null, s.act ? h('span', { class: 'atk-acts' }, actBtn('finish', s, f)) : null),
        tileOf(p, { key: 'finish', title: 'the merges' }, s, env));
    };
    /* a part's tasks as the switch says, the last step under them where it belongs */
    const onWall = sees === 'pictures';
    const tasksIn = (list, v, id, ends) => {
      const end = ends ? lastEl() : null;
      if (asTracks(a, id)) return [tracksEl(r, [id], ends ? v : null), end && OneClick.waits(a) ? h('ol', { class: 'atk-rows' }, end) : null];      // a branch that came back is yours to decide on, however it shows
      return onWall ? [wallEl(r, v, list, id), end ? h('ol', { class: 'atk-rows' }, end) : null] : [h('ol', { class: 'atk-rows' }, rowsIn(list, v, id), end)];
    };
    const warn = blocked() && !still && !rest ? h('p', { class: 'atk-blocked', role: 'status' }, blocked() + '.') : null;      // the leader says it, or the wave that waits to start
    const folderLine = a.folder ? h('p', { class: 'atk-line atk-run-folder' }, h('b', null, 'Folder:'), ' ', folderEl(p, a.folder)) : null;
    const main = h('div', { class: 'atk-run-main' }, opened.has('about') ? h('div', { class: 'atk-says' }, h('p', null, into), folderLine) : null,       // behind the ? in the leader's box (M2, 11)
      stops ? h('p', { class: 'atk-stopping', role: 'status' }, stopLine(v), m.thread ? openIn(p, env, m.thread) : null) : null,
      a.auto && laterOf(a).length && !stops && !canSort(a) ? h('p', { class: 'note atk-old' }, 'To change waves that start by themselves, run the T3 setup again, in Settings, Links.') : null,
      sure === 'stop' && rest ? sureEl('stop', 'What is merged stays. ' + backWords(laterOf(a).length), 'End it', () => endNow(r), '[data-key="stop"]')
        : sure === 'stop' && v && !stops ? sureEl('stop', stopWords(a), 'Stop it', () => letGo('stop', { state: v.state }), '[data-key="stop"]') : null,
      onWall && !T3.able('pictures') && T3.watched() ? h('p', { class: 'note atk-old' }, 'To see what each task looks like, run the T3 setup again, in Settings, Links.') : null,
      ...(a.waves ? wavesRun(r, tasksIn, stops) : tasksIn(rowsOf(a), v, a.id, true)));
    const finishing = stops || (v && v.state === 'finishing') || (a.one && ((v && v.stopped) || OneClick.waits(a))), adds = !finishing && opened.has('add');
    return [a.waves && !stops ? stripEl(p) : null, Reviews.topLine(p, a), warn, h('div', { class: 'atk-run' }, main), h('p', { id: 'atkMoved', class: 'sr-only', role: 'status' }),
      ...(finishing ? [] : adds ? [h('div', { class: 'atk-add' }, moreCol(r)), rest ? null : footer(p, true)] : [runFoot(r, rest)])];
  }
  /* its foot while nothing is being added: where Claude's session stands, the button for more, and the attack's two boxes. A
     task of a wave to come dropped here leaves the attack. */
  function runFoot(r, rest) {
    const { p, a } = r, foot = h('div', { class: 'atk-foot' }, a.one ? null : addsEl(r), Usage.attackLine(), h('div', { class: 'atk-go-row' }, addBtn(r), ...(rest || a.one ? [] : [reviewBox(p, r), readBox(p, r)])), ...(rest || a.one ? [] : [Reviews.says(p, r, opened.has('extra'))]));       // both stay off for one its leader made: its branch waits for you anyway
    return a.waves && canSort(a) ? dropZone(foot, p, 'none') : foot;
  }
  /* All its waves, in order (A2): one that is done folded, with a tick; the one at work with how many of its tasks are merged
     (Attack UX: Methodical, Round 1, 6), its rows, cards or tracks, and its last step (tasksIn); and those to come, dimmed, the next with its
     button once the one before is done (A1), each saying why it comes after the one before it. Those can be changed until they start (A3). */
  function wavesRun(r, tasksIn, stops) {
    const { p, a } = r, now = waveNow(a), rest = between(a), later = laterOf(a), sorts = canSort(a) && !stops, still = stalled(a), joins = !stops && joinable(r), places = placesOf(p);
    const said = w => { const n = inIt(a).filter(x => x.w === w.id && x.merged).length; return n ? n + ' merged' + (w.pushed ? ' and pushed' : '') : 'nothing merged'; };
    const all = nowIn(a), far = stops ? 'Stopping' : still === 'closed' ? 'Waits for T3' : still ? 'Waits for the watcher' : all.length ? all.filter(x => x.merged).length + ' of ' + all.length + ' merged' : 'At work';
    return [...a.waves.map((w, i) => {
      const at = w === now && !rest ? 'work' : w.at ? 'done' : rest && w === later[0] ? 'ready' : 'later', id = 'rw' + w.id, folded = st.folds.has(id) !== (at === 'done'), was = a.waves[i - 1];
      const words = { work: far, done: 'Done, ' + (w.at ? said(w) : ''), ready: 'Ready to start', later: a.auto ? 'Starts by itself after wave ' + (was || {}).n : 'Waits for wave ' + (was || {}).n }[at];
      const no = at === 'ready' ? whyNotNext(r) : '', todos = w.at ? [] : waveTasks(p, w);
      const rows = folded ? null : w.at ? tasksIn(rowsOf(a).filter(x => x.w === w.id), w === now && !rest ? viewOf(a) : watchedRun(w.id), w.id, at === 'work')
        : todos.length ? h('ol', { class: 'atk-rows' }, todos.map(t => laterRow(p, t, sorts))) : h('p', { class: 'atk-wave-empty' }, 'Drop tasks here');
      const el = h('section', { class: 'atk-rwave s-' + at, 'aria-label': 'Wave ' + w.n + (w.name ? ', ' + w.name : '') + ': ' + words },
        h('div', { class: 'atk-rwave-head' }, h('button', { class: 'atk-ms', type: 'button', 'data-key': id, 'aria-expanded': String(!folded), title: (folded ? 'Expand ' : 'Collapse ') + waveName(w), onclick: () => { if (st.folds.has(id)) st.folds.delete(id); else st.folds.add(id); draw(); if (folded) revealPart(id); } },
          h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(folded ? 'caretR' : 'caretD', 10) }), at === 'done' ? h('span', { class: 'atk-g-n', role: 'img', 'aria-label': 'Wave ' + w.n + ', done', html: iconSvg('tick', 11, '#2B2542') }) : h('span', { class: 'atk-g-n' }, String(w.n)), h('span', { class: 'atk-ms-name', dir: 'auto' }, nums(waveName(w))), w.at ? null : h('span', { class: 'n' }, String(todos.length))),
          h('span', { class: 'atk-rwave-say' }, words), stops ? null : Reviews.waveMag(r, w, at),
          at === 'ready' ? h('button', { class: 'btn btn-small atk-act atk-start', type: 'button', 'data-key': 'start', 'aria-disabled': String(!!no), title: no ? no + '.' : 'Its tasks start in T3, each in its own copy of the folder', onclick: () => { if (!no) startNext(); } }, nums('Start wave ' + w.n)) : null),
        at === 'ready' && (no || w.why) ? h('p', { class: 'atk-wave-say atk-held', dir: 'auto' }, no ? no + '.' : 'It did not start by itself: ' + w.why.charAt(0).toLowerCase() + w.why.slice(1).replace(/\.?$/, '.')) : null,
        at === 'ready' && !no && leftThere(a.folder) ? h('p', { class: 'atk-wave-say' }, leftThere(a.folder)) : null,
        at === 'done' || folded ? null : needEl(needOf(p, i, w.needs, w.at ? rowsOf(a).filter(x => x.w === w.id).map(x => x.id) : todos.map(t => t.id), places, k => a.waves[k].n)),
        at === 'work' && sure.startsWith('join:') ? joinEl(r, sure.slice(5)) : null,
        folded ? null : rows);
      if (at === 'work' && joins) return dropZone(el, p, 'now');
      return w.at || !sorts ? el : dropZone(el, p, i);
    }), stops ? null : Reviews.runFinal(r)];
  }
  /* A task of a wave to come: its title and what it waits for, to drag by its grip while the wave can be changed. */
  function laterRow(p, t, sorts) {
    const side = [Reviews.by(p, t, 22), sorts ? Reviews.laterMag(p, t) : null].filter(Boolean);
    const li = h('li', { class: 'atk-row atk-later', 'data-id': t.id }, sorts && !errand(t) ? null : h('span', { class: 'atk-dot', 'aria-hidden': 'true' }),
      h('span', { class: 'atk-row-text' }, h('button', { class: 'atk-row-title', type: 'button', dir: 'auto', 'data-key': 't-' + t.id, title: 'Open this task', onclick: () => openTask(p, t) }, t.text), waitEl(p, t, true)), side.length ? h('span', { class: 'rv-later' }, side) : null);
    return sorts ? sortRow(p, li, t) : li;
  }
  /* Auto start waves, ticked or not while it runs: the watcher is given the waves to come, or let them be. Between two
     waves nothing runs, and the next one's button takes the rest with it. */
  async function setAuto(r, on) {
    const { p, a } = r, was = waveState(a);
    if (between(a) || on) { if (on) a.auto = true; else delete a.auto; changed(p, { touch: false }); draw(); if (!between(a)) tellWaves(r, was); return; }
    if (await T3.tune(runId(a), { do: 'alone' })) {
      const now = live().find(x => x.a.id === a.id);             // as it is by now: another city may have been taken in meanwhile
      if (now) { autoAt.set(runId(now.a), Date.now()); delete now.a.auto; changed(now.p, { touch: false }); putHeld(now); }
    }
    draw();
  }

  /* An attack stopping, in words: Claude stops, what it had begun in the building's folder is taken back, and it is over. */
  function stopLine(v) {
    const m = v.merge || {};
    if (v.stop && v.stop.why) return 'Stopping: ' + v.stop.why.replace(/\.?$/, '.');
    if (m.state === 'asks' && !ownWait(m.thread)) return 'Stopping, waiting on you: Claude asks something before it puts your folder back.';
    return m.state === 'taking' ? 'Stopping: Claude puts your folder back as it was before the merge.' : 'Stopping: Claude stops where it is.';
  }

  const focusIn = sel => { const b = $(sel, view()); if (b) b.focus({ preventScroll: true }); return !!b; };
  /* What was opened comes into view, clear of the foot that stays at the panel's end (Attack UX: Methodical, Round 1, 12:
     "the panel scrolls to what you opened"): the least that shows it, or its first pixels, as many as most says, for a list
     that can be long; a part whose top is over the view, from its top. What the keyboard goes to is kept clear of the foot
     the same way (init). */
  const LIST_PX = 220;
  function reveal(sel, most = Infinity) {
    const m = view(), el = typeof sel === 'string' ? $(sel, m) : sel;
    if (!el) return;
    const foot = $(':scope > .atk-foot', m), box = m.getBoundingClientRect(), r = el.getBoundingClientRect(), under = foot && !foot.contains(el) ? foot.offsetHeight : 0;
    const up = r.top - box.top - 10, down = Math.min(r.bottom, r.top + most) - (box.bottom - under) + 10, by = Math.round(up < 0 ? up : Math.min(up, Math.max(0, down)));
    if (by) m.scrollBy({ top: by, behavior: Motion.still() ? 'auto' : 'smooth' });
  }
  const revealPart = key => { const b = $('[data-key="' + CSS.escape(key) + '"]', view()); if (b) reveal(b.closest('section, li'), LIST_PX); };

  /* Past attacks (C1), newest first, every building's: a line each, which opens to its tasks as the rows they were while it
     ran (Attack UX: Methodical, Round 1, 9). Until then every task of each was listed, with nothing to press. */
  function pastView() {
    const now = new Set(tabs().map(x => x.a.id)), past = overs().filter(x => !now.has(x.a.id)).sort((x, y) => y.a.at - x.a.at);      // one with a tile is not past yet
    if (!past.length) return null;
    return h('section', { class: 'atk-past', 'aria-label': 'Past attacks' }, h('h3', { class: 'atk-h' }, 'Past attacks'),
      h('ul', { class: 'atk-past-list' }, past.map(({ p, a }) => pastItem(p, a))));
  }
  function pastItem(p, a) {
    const key = 'past:' + a.id, on = opened.has(key);
    return h('li', { class: 'atk-past-item' }, h('button', { class: 'atk-past-head', type: 'button', 'data-key': key, 'aria-expanded': String(on), title: on ? 'Fold it' : 'Show its tasks', onclick: () => { if (flip(key)) revealPart(key); } },
      h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(on ? 'caretD' : 'caretR', 10) }), h('span', { class: 'atk-bld-pic', 'aria-hidden': 'true' }, MapView.thumb(p)), h('b', { dir: 'auto' }, p.name),
      h('span', { class: 'atk-past-when' }, fmtStamp(a.at) + ', ' + took((a.back || a.end) - a.at).replace(/ minutes?$/, ' min')), h('span', { class: 'atk-past-say' }, cameTo(a)), Reviews.count(p, a)),
      on ? [AttackReport.button(p, a, 'arep-past'), seeEl(a), overParts(p, a)] : null);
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
    view().addEventListener('pointerover', e => overRows(!!e.target.closest('.atk-rows, .atk-wall, .tk')));
    view().addEventListener('pointerleave', () => overRows(false));
    view().addEventListener('focusin', e => { if (!drawing && e.target !== view() && e.target.matches(':focus-visible') && !e.target.closest('.atk-foot, .bt-list')) reveal(e.target); });     // Tab never ends under the foot (Attack UX: Methodical, Round 1, 12)
    view().addEventListener('keydown', e => { if (/^Arrow/.test(e.key)) e.stopPropagation(); });   // the map's arrow keys would move the map
  }

  return { init, open, openOn, close, toggle, isOpen, building: () => { const r = here(); return r ? r.p.id : st.pid; }, shown, refresh, holds, backFrom, askLefts, fromWatch, pickNew, live, runningOn, tally, cardButton,
    /* I'm leaving and I'm back, for the leader's commands inside a building: whether it can be told there, whether it was, and telling it */
    leaving: p => { const r = runOf(p); return r && canTell(r, viewOf(r.a)) ? { on: toldTo(r.a), name: leadName(News.speakerOf(p)) } : null; }, tell: (p, on) => { const r = runOf(p); return r ? tell(r, on) : null; }, has, waitsOn, holdRound, sendRead, takeWaves, undoWaves, quietTurn, hushed, leadName, crewMood, pacing, company, waveAt: () => waveAt, paintButton,
    /* what an attack a leader made by itself shares with the rest of the panel (75-oneclick.js) */
    kit: { runOf, lockOf, blocked, folderNo: p => { const no = whyNot(p); return no === CHECKING ? '' : no; }, askChecks, sendTake, ownAgent, viewOf, rowsOf, refresh, ask, movingNow, asksState, stoppedState, finishState, atRest, nowEl, sureEl, actBtn, tileOf,
      talkBtn, overLine, saidTo, inView: seesRun,
      /* and with the reviews (75-reviews.js) */
      nowIn, inIt, picked: () => st.picked, planOf, setPlan, runId, here, laterOf, waveNow, waveTasks, waveState, tellWaves, between, canSort, canSortOrOne: a => !a.waves || canSort(a), focusIn, nums, placeEl, howLong, agentDoc, newRun, helperName, PICK_MAX, intoWave, outOfWaves, retell },
    _test: { lock: p => lockOf(p), picked: () => [...st.picked], told: p => analysisText(p, toRead(p)), toldMore: () => { const r = here(); return r ? analysisText(r.p, readMore(r), r) : ''; }, sets: () => { const p = getProject(st.pid); return p ? picks(p).map(w => w.todos.map(t => ({ id: t.id, title: t.text }))) : []; }, starting: () => starting.size, shows: () => cur, show, pick: (pid, ids) => { const at = runOf(getProject(pid)); turnTo(at ? at.a.id : 'new'); st.pid = pid; st.picked = new Set(ids); if (shown()) draw(); } } };
})();
