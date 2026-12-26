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
   Since 1.0.14 (his task "Attack : enhance the experience": "the attack button show status, it becomes active when the
   attack is active. the panel will show the leader. make it more alive"; Attack Experience, Rounds 1 and 2) the button
   wears the attack while it runs, the building's leader stands at the panel's top, and the end throws a street party. */
const Attack = (() => {
  let clock = 0;
  const st = { pid: '', picked: new Set(), grey: false };  // the building picked, the tasks picked in it, and No folder ready opened
  const SEEN_KEY = 'nullovation-city:attackSeen';          // the last attack over that the panel was opened after, on this computer (the button's tick)
  const TITLE = "Attack: work on many of a building's tasks at once, in T3";
  const PICK_MAX = 20;                                     // the most tasks one ask starts (ATTACK_TASKS in the helper)
  const MOVE_MS = 20000;                                   // how long a press of Carry on or Merge it now waits for the watcher
  let waveAt = 0;                                          // when a task last merged with the panel in view: the leader stops to wave
  let looking = '';                                        // the task whose round shows what Claude would take (Go on without my answers)
  let sure = '';                                           // the task's key, or stop, that asks whether you mean it (1.0.21)
  const moving = new Map();                                // task key, finish or stop -> { at, sig, let }: pressed, until the watcher moves it
  const starting = new Map();                             // attack id -> when the helper was asked, until it answers
  const view = () => $('#attackView');
  const isOpen = () => !!view() && !view().hidden;
  /* Shown: open, and not under the project view or a leader's editor, which open over it as over All tasks. */
  const shown = () => isOpen() && !FullView.isOpen() && !(typeof Leaders !== 'undefined' && Leaders.editorOpen());

  /* ---------- the record ---------- */
  const recordsOf = p => (p && Array.isArray(p.attacks) ? p.attacks : []);
  /* the one running attack in the city, and its building */
  function running() {
    for (const p of DB.projects) for (const a of recordsOf(p)) if (!a.end) return { p, a };
    return null;
  }
  const runningOn = p => { const r = running(); return !!(r && p && r.p.id === p.id); };
  const viewOf = a => (a ? T3.watchedAttacks().find(x => x.id === a.id) || null : null);
  const taskOf = (p, x) => (p && x ? p.todos.find(t => t.id === x.id) || null : null);
  /* A record's tasks as they show: one let go of and taken up again in the same attack is there once, as it is now. */
  const rowsOf = a => a.tasks.filter(x => !(x.let && a.tasks.some(y => y !== x && y.id === x.id && (!y.let || y.let > x.let))));
  const inIt = a => a.tasks.filter(x => !x.let);                                    // those not let go of (1.0.21)
  /* a task the running attack still works on */
  const has = t => { const r = t && running(); return !!r && r.a.tasks.some(x => x.id === t.id && !x.merged && !x.let); };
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
    if (['trying', 'clash', 'done', 'merging', 'merged'].includes(vt.state)) return false;
    if (!(vt.went && (t.round.at || 0) < vt.went)) return true;
    return (vt.state === 'idle' || vt.state === 'round') && !roundState(t).done;
  }

  /* The watcher moved on: a task merged keeps its version, an attack finished its end; drawn again while open. An
     attack the watcher no longer knows, asked of the helper long ago, ended without a word: it ends here too. */
  function fromWatch() {
    const r = running(), fresh = [];
    let leftNow = fromBranches();
    if (r) {
      const v = viewOf(r.a);
      let moved = false;
      if (v) {
        for (const vt of v.tasks) {
          const x = r.a.tasks.find(y => y.key === vt.key);
          if (x && vt.state === 'merged' && !x.merged) {
            x.merged = vt.mergedAt || Date.now(); if (vt.version) x.version = String(vt.version).slice(0, 30); moved = true; fresh.push(x);
            const t = taskOf(r.p, x); if (t && t.left) { delete t.left; leftNow = true; }                     // nothing waits on a branch any more
          }
          if (x && vt.state === 'let' && !x.let) { x.let = vt.letAt || Date.now(); keepLeft(r, v, x, vt); moved = leftNow = true; }
        }
        if (v.state === 'finished') {
          r.a.end = v.ended || Date.now(); if (v.pushed) r.a.pushed = true;
          if (v.stopped) r.a.stopped = true;
          if (v.dirty > 0) r.a.dirty = v.dirty;
          moved = true;
        }
      } else if (T3.attacking() && !starting.has(r.a.id) && Date.now() - r.a.at > 5 * 60e3) { r.a.end = Date.now(); moved = true; }
      if (moved) changed(r.p, { touch: false });
      if (moved && r.a.end) {
        toast(overWords(r.p, r.a), '', [], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(r.p) : null });
        /* its street party, as a finished milestone's, the reports' holder saying it (L3, party; Round 2, M1: none with
           nothing merged); none for one he stopped */
        if (typeof Celebrate !== 'undefined' && !r.a.stopped) Celebrate.attackParty(r.p, r.a);
        sure = ''; moving.clear();                                // nothing pressed in it carries on to the next
        if (shown()) markSeen();
      }
    }
    if (leftNow) {                                               // the tasks say what waits on their branches, on their rows (1.0.21)
      if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshRounds();
      if (typeof AllTasks !== 'undefined') AllTasks.refresh();
      Bubble.refresh();
    }
    if (shown()) {
      draw(true);
      /* a task merged with the panel in view: its row bursts with the building's particles, and the leader pacing on the
         rows stops to wave (L3, burst and pace) */
      if (fresh.length && r) {
        waveAt = performance.now();
        for (const x of fresh) { const row = $('[data-key="r-' + CSS.escape(x.id) + '"]', view()); if (row) Celebrate.burstAt(r.p, row.closest('li').getBoundingClientRect()); }
      }
    }
    paintButton();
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
  const seenId = () => { try { return localStorage.getItem(SEEN_KEY) || ''; } catch (e) { return ''; } };
  function lastEnded() {
    let best = null;
    for (const p of DB.projects) for (const a of recordsOf(p)) if (a.end && (!best || a.end > best.a.end)) best = { p, a };
    return best;
  }
  function markSeen() { const e = lastEnded(); if (e && e.a.id !== seenId()) try { localStorage.setItem(SEEN_KEY, e.a.id); } catch (err) { /* this visit only */ } }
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
  function paintButton() {
    const b = $('#btnAttack');
    if (!b) return;
    const r = running(), v = r ? viewOf(r.a) : null, e = r ? null : lastEnded(), ended = !!e && e.a.id !== seenId();
    const rec = r ? r.a : ended ? e.a : null, n = rec ? inIt(rec).length : 0, m = rec ? inIt(rec).filter(x => x.merged).length : 0, ask = asks(r, v);
    b.classList.toggle('atk-on', !!r);
    b.classList.toggle('atk-ended', ended);
    const key = [!!r, ended, m, n, ask].join();
    if (b.dataset.state !== key) {
      b.dataset.state = key;
      b.replaceChildren(...[h('span', { id: 'attackIcon', 'aria-hidden': 'true', html: iconSvg(ended ? 'tick' : 'attack', 16) }), 'Attack',
        rec ? h('span', { class: 'atk-btn-count' }, m + '/' + n) : null, ask ? h('span', { class: 'atk-btn-dot', 'aria-hidden': 'true' }) : null].filter(Boolean));
    }
    b.title = r ? 'Attack on ' + r.p.name + ': ' + doing(r, v) + ', ' + took(Date.now() - r.a.at) + ' so far. ' + m + ' of ' + n + ' merged.'
      : ended ? 'The attack on ' + e.p.name + ' is ' + (e.a.stopped ? 'stopped' : 'over') + ': ' + m + ' merged' + (e.a.pushed ? ' and pushed' : '') + '. Open it to see.' : TITLE;
  }

  /* ---------- the building's leader at the panel's top (Attack Experience, Round 1, L1 to L3; Round 2, L4, as drawn) ----------
     While you pick, the picked building's leader; while it runs, the attacked building's (else whoever speaks for a
     building with no leader). Its face breathes, with a red ! while the attack waits on you; its line says where the
     attack stands, typed out in its voice whenever it changes; under it Claude's latest thought from the attack's
     threads, as the leaders at work show it in News. Its lines were written at the build, in the voice of the leaders'
     lines, for him to change after. */
  const cap1 = x => x.charAt(0).toUpperCase() + x.slice(1);
  function lineOf(r, p, v) {
    if (!r) {
      const last = recordsOf(p).filter(a => a.end).sort((a, b) => b.end - a.end)[0];
      if (last && Date.now() - last.end < 5 * 60e3) {
        const n = last.tasks.filter(x => x.merged).length;
        if (last.stopped) return n ? 'Stopped: ' + countWord(n) + ' merged' + (last.pushed ? ' and pushed.' : ', on this PC for you to push.') : 'Stopped, with nothing merged.';
        return n ? 'Done: ' + countWord(n) + ' merged' + (last.pushed ? ' and pushed' : '') + '. Party\u2019s on!' : 'Done, with nothing merged.';
      }
      if (greyed(p)) return 'We can\u2019t attack from here yet.';
      const n = st.picked.size, open = p.todos.filter(t => isOpenTask(t)).length;
      if (n) return cap1(countWord(n)) + ' picked. Press Attack and we go.';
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
  function thoughtOf(p) {                                        // the newest thought among the threads at work on the building
    if (typeof ClaudeWork === 'undefined') return '';
    let best = null;
    for (const x of ClaudeWork.sessionsOf(p)) if (x.state === 'working' && x.thought && (!best || (x.thoughtAt || x.at) > (best.thoughtAt || best.at))) best = x;
    return best ? best.thought : '';
  }
  let typer = null;
  function leadBox(r, p, v) {
    if (!p || typeof News === 'undefined') return null;
    const sp = News.speakerOf(p), l = sp.l || WORKER, line = lineOf(r, p, v), ask = asks(r, v), thought = r ? thoughtOf(p) : '';
    const el = h('section', { class: 'atk-lead', 'aria-label': sp.name + (sp.role ? ', ' + sp.role : '') },
      h('span', { class: 'atk-lead-face', id: 'atkLeadFace' }, Leaders.face(l, 64),
        ask ? h('span', { class: 'atk-lead-alert', title: 'The attack waits on you', 'aria-label': 'The attack waits on you' }, '!') : null),
      h('div', { class: 'atk-lead-body' },
        h('p', { class: 'atk-lead-who' }, h('b', { dir: 'auto' }, sp.name), sp.role ? h('span', { class: 'atk-lead-role', dir: 'auto' }, sp.role) : null),
        h('p', { class: 'atk-lead-line', id: 'atkLeadLine', dir: 'auto' }, line),
        thought ? h('p', { class: 'news-thought atk-lead-thought', dir: 'auto', title: 'Claude thinks: ' + thought }, h('span', null, thought)) : null));
    el.style.setProperty('--ld', sp.color);
    queueMicrotask(() => { if (!typer) typer = News.typer('#atkLeadLine', '#atkLeadFace'); typer.speak('atk:' + p.id + ':' + line, sp.k); });
    return el;
  }
  /* the leader's small figure paces on the rows' top line, and stops to wave when a task merges (L3, pace): its spot, for Walkers */
  function pacing() {
    const r = running(), rows = r && shown() ? $('.atk-rows', view()) : null;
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
  function whyNot(p) {
    const f = OpenInClaude.folderFor(p);
    if (!f) return 'It has no folder link: T3 needs one';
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

  /* ---------- starting it ---------- */
  const keyOf = (t, used) => { let k = (String(t.id).replace(/[^A-Za-z0-9_-]/g, '') || 'task').slice(-40); while (used.has(k)) k = ('x' + k).slice(-40); used.add(k); return k; };
  const slug = s => String(s).toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40).replace(/-+$/, '') || 'task';
  function branchOf(t, key) {
    const d = new Date(), day = d.getFullYear() + String(d.getMonth() + 1).padStart(2, '0') + String(d.getDate()).padStart(2, '0');
    return 'attack/' + day + '-' + slug(t.text) + '-' + (key.toLowerCase().replace(/[^a-z0-9]/g, '').slice(-4) || 'x');
  }
  async function go() {
    const p = getProject(st.pid), r = running(), adding = !!r && r.p === p;
    const tasks = p ? p.todos.filter(t => st.picked.has(t.id) && pickable(t)) : [];
    if (!p || !tasks.length || blocked() || (!adding && (r || whyNot(p)))) return;
    const folder = adding ? r.a.folder : OpenInClaude.folderFor(p), agent = T3.agentOf(p), effort = agent.provider ? T3.effortOf(p) : null;
    const id = adding ? r.a.id : 'a' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    const used = new Set(adding ? r.a.tasks.map(x => x.key) : []);
    /* A task an attack left on a branch goes on from there (1.0.21): in the conversation whose copy of the folder it is,
       on that branch, or with that one gone from the task, in a new one that starts from the branch. */
    const asked = tasks.map(t => {
      const key = keyOf(t, used), think = needsRound(t), left = t.left && t.left.folder === folder ? t.left : null;
      const th = left ? T3.threadsOf(t).find(x => x.id === left.thread) : T3.latest(t), on = !!(th && th.env);
      const fresh = branchOf(t, key) + (left ? '-' + Date.now().toString(36).slice(-4) : '');   // never the branch it starts from; the helper takes it too, should that conversation be gone from T3
      return { t, key, kind: think ? 'think' : 'build', branch: left && on ? left.branch : fresh, fresh, left: left ? left.branch : '', thread: on ? th.id : '',
        message: taskForClaude(p, t, Date.now(), { ask: think }) };
    });
    const doc = { attack: id, project: p.name, folder, ...(agent.provider ? { provider: agent.provider, model: agent.model, ...(effort ? { effort: effort.id } : {}) } : {}),
      tasks: asked.map(x => ({ key: x.key, title: x.t.text, kind: x.kind, branch: x.fresh, ...(x.left ? { left: x.left } : {}), thread: x.thread, message: x.message })) };
    const rec = adding ? r.a : { id, at: Date.now(), folder, tasks: [] };
    /* ra: the round already answered as it joins, whose answers go in its copy, so the attack never waits on it */
    rec.tasks.push(...asked.map(x => ({ id: x.t.id, key: x.key, title: x.t.text.slice(0, 200), branch: x.branch,
      ra: x.t.round && roundState(x.t).done ? x.t.round.title.slice(0, 200) : '' })));
    if (!adding) p.attacks = [...recordsOf(p), rec].slice(-ATTACKS_MAX);
    changed(p, { touch: false });                              // asking is not work: Updated and urgency stay
    starting.set(id, Date.now());
    st.picked.clear();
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
    const failed = [];
    for (const x of asked) {
      const got = (a.tasks || []).find(y => y.key === x.key), at = p.attacks && recordsOf(p).find(y => y.id === id), row = at && at.tasks.find(y => y.key === x.key);
      if (got && got.ok && row && typeof got.branch === 'string' && got.branch !== row.branch) { row.branch = got.branch.slice(0, 80); changed(p, { touch: false }); }
      if (got && got.ok && got.thread) {
        T3.keepThread({ pid, tid: x.t.id }, { thread: got.thread, env: a.env }, { agent: agent.short, effort: effort ? effort.id : '', kind: x.kind,
          title: (x.kind === 'think' ? 'Think: ' : '') + x.t.text });
      } else if (!(got && got.ok)) failed.push({ x, why: (got && got.error) || 'T3 did not start it.' });
    }
    if (failed.length) undoAsk(pid, id, failed.map(f => f.x), true);
    const started = asked.length - failed.length;
    toast((started ? 'Attack on ' + p.name + ': ' + plural(started, 'task', 'tasks') + ' at work in T3.' : '')
      + (failed.length ? ' ' + failed.map(f => f.x.t.text + ' did not start: ' + f.why).join(' ') : ''), failed.length ? 'error' : '', [],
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
    return { word: s.why ? word : word + ' on an error', tone: 'fail', icon: 'tCritical', why: s.why, act, say: act === MERGE ? 'stopped while merging.' : 'stopped before it was done.' };
  }
  /* What a thread that waits asks: its question, with how many, or your OK, which only T3's own window can give. */
  function asksState(thread, why) {
    const w = T3.watchedThread(thread), req = w && w.asks && w.asks[0], qs = (req && req.questions) || [];
    if (qs.length) return { word: 'Waiting on you', sub: plural(qs.length, 'question', 'questions'), questions: qs.length, tone: 'ask', icon: 'tAnswer', why: qs[0].question, say: 'waits for your answer.' };
    if (!why && w && w.status === 'waiting') return { word: 'Waiting for your OK', tone: 'ask', icon: 'tApproval', say: 'waits for your OK.' };
    return { word: 'Waiting on you', tone: 'ask', icon: 'tAnswer', why, say: 'waits for your answer.' };         // asked in plain words, its turn over
  }
  const WORK = { tone: 'work', icon: 'claude' };
  /* The merge while it does not move (row 6: "in place with a button to kick it off"). */
  function mergeState(v) {
    const m = v.merge || {};
    if (m.state === 'asks' && !ownWait(m.thread)) return { ...asksState(m.thread, m.why), word: 'Merging, waiting on you' };
    if (m.state === 'stuck') return { word: 'Merge stuck', tone: 'ask', icon: 'tHeadsup', why: [m.why, m.dirty ? 'It goes on by itself once your folder is clean.' : ''].filter(Boolean).join(' '), act: MERGE, say: 'can\u2019t merge yet.' };
    if (m.state === 'stopped') return stoppedState(m, v, MERGE, 'Merge stopped');
    return { word: 'Merging', ...WORK };
  }
  function finishState(v) {
    const f = v.finish || {}, th = v.merge && v.merge.thread;
    if (movingNow('finish', f)) return { word: 'Going on', ...WORK };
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
     own finish came before doneAt; a try that waits on you or stopped is told as any hand-back. */
  const quietTry = s => s.state === 'done' && !!s.thread && T3.attacksSaid().some(a => a.tasks.some(t => t.thread === s.thread && t.doneAt && s.at > t.doneAt
    && (t.state === 'trying' || s.at <= (t.triedAt || 0) + 5000)));
  /* Pressed a moment ago: it says so until the watcher moves it, or gives it back after a while. */
  const sigOf = s => [s.state, s.why, s.back].join('|');
  function movingNow(key, s) {
    const m = moving.get(key);
    if (m && m.sig === sigOf(s) && Date.now() - m.at < MOVE_MS) return m.let ? 'Letting go' : 'Going on';
    if (m) moving.delete(key);
    return '';
  }
  async function moveOn(key, s) {
    const r = running();
    if (!r || moving.has(key) || !(await T3.goOn(r.a.id, key))) return;
    moving.set(key, { at: Date.now(), sig: sigOf(s) });
    refresh();
  }
  /* Let go, or Stop the attack, meant: asked of the watcher, and said at once until it moves. */
  async function letGo(key, s) {
    const r = running();
    sure = '';
    if (r && !moving.has(key) && await T3.letGo(r.a.id, key === 'stop' ? '' : key)) moving.set(key, { at: Date.now(), sig: sigOf(s), let: true });
    refresh();
    view().focus({ preventScroll: true });
  }
  const stopping = v => !!v && (v.state === 'stopping' || !!movingNow('stop', { state: v.state }));
  function stateOf(p, a, x, v) {
    const vt = v && v.tasks.find(y => y.key === x.key), t = taskOf(p, x), thread = vt ? vt.thread : '';
    if (x.merged) return { word: 'Merged' + (x.version ? ', ' + x.version : ''), tone: 'merged', icon: 'tick', thread };
    if (x.let) return { word: 'Let go', sub: t && t.left && t.left.branch === x.branch && t.left.work ? 'Its branch keeps the work' : '', tone: 'let', icon: 'branch', thread };
    if (!vt) return { word: starting.size ? 'Starting' : 'Waiting for the T3 watcher', tone: 'wait', icon: 'clock' };
    const m = v.merge || {}, src = m.current === x.key ? m : vt, press = movingNow(x.key, src);
    if (stopping(v) && vt.state !== 'merged') return { word: 'Stopping', ...WORK, thread };
    if (press) return { word: press, ...WORK, thread: src === m ? m.thread : thread };
    switch (vt.state) {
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
      case 'stopped': return { ...stoppedState(vt, v, CARRY), thread };
      /* finished, and tried in its own copy with what is merged already, its tests included: nothing for you to do */
      case 'trying': return { word: 'Trying it out', sub: vt.why || 'With what is merged so far', ...WORK, thread };
      case 'clash': return { ...clashState(vt), thread };
      case 'background': return { word: 'Running in the background', sub: vt.why, ...WORK, thread };
      case 'waiting': return !vt.why && ownWait(vt.thread) ? { word: 'Running in the background', ...WORK, thread } : { ...asksState(vt.thread, vt.why), thread };
      case 'round': case 'idle':
        if (roundPending(a, x, t, v)) {
          const rs = roundState(t), what = rs.brainstorm ? ['card', 'cards'] : ['question', 'questions'], open = rs.done ? 0 : rs.open;
          return { word: 'Waiting for your answers', sub: open ? plural(open, ...what) + (rs.answered ? ' left' : '') : 'All answered', questions: rs.brainstorm ? 0 : open, tone: 'ask', icon: 'tWizard', say: 'waits for your answers.', thread };
        }
        if (vt.state === 'round') return t && t.round && News.roundDone(t) ? { word: 'Going on', ...WORK, thread }       // told so a moment ago
          : { word: 'Waiting for your answers', tone: 'ask', icon: 'tWizard', say: 'waits for your answers.', thread };
        return { word: 'Handed back to you', tone: 'ask', icon: 'chat', why: vt.why, say: 'came back to you.', thread };
      /* a task that needs a round: Claude is building it, until it comes (his note: "it should say building a wizard round") */
      default: return { word: vt.kind === 'think' && !roundCame(a, x, t) ? 'Building a wizard round' : 'Working', ...WORK, thread };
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
    if (!v || v.state !== 'running' || stopping(v) || !vt || x.let || x.merged || vt.state === 'let' || vt.state === 'letting' || moving.has(x.key) || (m.current === x.key && m.state === 'merging') || sure === x.key) return null;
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
  function took(ms) {
    const m = Math.max(0, Math.round(ms / 60000));
    if (m < 1) return 'under a minute';
    return m < 60 ? plural(m, 'minute', 'minutes') : Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + (m % 60) + ' min' : '');
  }

  /* ---------- the panel (his task "Attack system improvements": "I want the attack panel to be a normal, side panel
     like the project view") ---------- */
  /* Opening it brings it to the front, as All tasks does: the project view, a leader's editor and All tasks close. */
  function open() {
    if (touchScreen()) return false;                            // T3 runs on the PC (T3 Connection, D1)
    const v = view();
    if (!v) return false;
    if (typeof Leaders !== 'undefined') Leaders.closeEditor(false);
    if (FullView.isOpen()) FullView.close();
    if (typeof AllTasks !== 'undefined') AllTasks.close(false);
    Menu.closeDrawer();
    const r = running();
    if (r) st.pid = r.p.id;
    else if (!getProject(st.pid)) st.pid = (typeof App !== 'undefined' && App.selectedId) || '';     // the building selected on the map, if any
    const fresh = v.hidden;
    if (fresh) { const p = getProject(st.pid); st.grey = !!(p && !r && greyed(p)); }   // a building picked among those with no folder ready shows in its group
    v.hidden = false;
    $('#btnAttack').setAttribute('aria-expanded', 'true');
    markSeen(); paintButton();                                   // the tick goes once the panel is opened (B2)
    if (fresh) { askChecks(); clearInterval(clock); clock = setInterval(() => { askChecks(); if (shown()) draw(true); }, 20000); }
    draw();
    if (fresh) v.scrollTop = 0;
    v.focus({ preventScroll: true });
    return true;
  }
  function close(refocus = true) {
    if (!isOpen()) return false;
    view().hidden = true;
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
    const had = document.activeElement && m.contains(document.activeElement) ? document.activeElement : null;
    if (passive && had && had.tagName === 'SELECT') return;
    const key = had && (had.id ? '#' + had.id : had.dataset.key ? '[data-key="' + CSS.escape(had.dataset.key) + '"]' : '');
    const tops = new Map($$('[data-scroll]', m).map(e => [e.dataset.scroll, e.scrollTop])), top = m.scrollTop;
    const r = running(), v = r ? viewOf(r.a) : null;
    m.replaceChildren(...[
      h('div', { class: 'pv-top' }, h('h2', { id: 'atkTitle', class: 'pv-title' }, r ? 'Attack on ' + r.p.name : 'Attack'),
        h('button', { id: 'atkClose', class: 'icon-btn', type: 'button', 'aria-label': 'Close Attack', title: 'Close (Esc)', html: iconSvg('close', 18), onclick: () => close() })),
      leadBox(r, getProject(st.pid), v), ...(r ? runView(r, v) : pickView()), pastView()].filter(Boolean));
    m.scrollTop = top;
    for (const e of $$('[data-scroll]', m)) if (tops.has(e.dataset.scroll)) e.scrollTop = tops.get(e.dataset.scroll);
    const again = key && $(key, m);
    if (again) again.focus({ preventScroll: true }); else if (had && !m.contains(document.activeElement)) m.focus({ preventScroll: true });
  }

  /* picking a building and its tasks */
  function pickView() {
    const no = blocked(), p = getProject(st.pid);
    return [no ? h('p', { class: 'atk-blocked', role: 'status' }, no + '.') : null,
      h('div', { class: 'atk-pick' }, buildingsCol(p),
        p ? tasksCol(p, false) : h('div', { class: 'atk-col atk-tasks' }, h('h3', { class: 'atk-h' }, 'Tasks'), h('p', { class: 'note' }, 'Pick a building to see its unfinished tasks.'))),
      p ? footer(p, false) : null];
  }
  /* The buildings, by name: those an attack can run in, then, folded under No folder ready, those it cannot, greyed
     with no words (his notes: "don't write the have no folder on every project ... it is just grayed, when you click
     on it, you know why", and "All of the grayed out projects are under a collapsable [has no folder]"). Most have no
     folder link; the rest have one with no git, or not ready to merge into, which a click on it says. */
  function buildingsCol(p) {
    const list = [...DB.projects].sort((a, b) => a.name.localeCompare(b.name));
    const ready = list.filter(b => !greyed(b)), grey = list.filter(greyed);
    const item = b => {
      const why = whyNot(b), off = greyed(b), on = p === b;
      return h('button', { class: 'atk-bld' + (on ? ' on' : '') + (off ? ' off' : ''), type: 'button', role: 'option', 'aria-selected': String(on), 'data-key': 'b-' + b.id,
        title: why ? why + '.' : b.name, 'aria-label': b.name + (off ? ', cannot be attacked' : ''),
        onclick: () => { if (st.pid !== b.id) { st.pid = b.id; st.picked.clear(); } draw(); },
        onpointerenter: () => MapView.light(b.id), onpointerleave: () => MapView.light(null) },
        h('span', { class: 'atk-bld-pic', 'aria-hidden': 'true' }, MapView.thumb(b)), h('span', { class: 'atk-bld-name', dir: 'auto' }, b.name));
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
    const here = new Set(adding ? inIt(running().a).map(x => x.id) : []);          // one let go of can be taken up again
    const fits = t => isOpenTask(t) && !here.has(t.id);
    const groups = groupsOf(p).filter(g => !(g.ms && milestoneArchived(p, g.ms))).map(g => ({ ms: g.ms, todos: g.todos.filter(fits) })).filter(g => g.todos.length);
    const why = !adding && greyed(p) ? whyNot(p) : '';
    const head = h('h3', { class: 'atk-h' }, adding ? 'Add more of its tasks' : 'Tasks', adding ? null : h('span', { class: 'atk-h-of', dir: 'auto' }, p.name));
    const cant = why ? h('p', { class: 'atk-cant', role: 'status' }, iconEl('alert', 14), p.name + ' cannot be attacked: ' + why.charAt(0).toLowerCase() + why.slice(1) + '.') : null;
    if (!groups.length) return h('div', { class: 'atk-col atk-tasks' }, head, cant, h('p', { class: 'note' }, adding ? 'Every unfinished task of it is in the attack.' : 'It has no unfinished task to attack.'));
    return h('div', { class: 'atk-col atk-tasks' }, head, cant, h('div', { class: 'atk-groups' }, groups.map(g => msGroup(p, g, groups.length))));
  }
  function msGroup(p, { ms, todos }, n) {
    const folded = !!(ms && ms.collapsed), picked = todos.filter(t => st.picked.has(t.id)).length, can = todos.filter(pickable);
    const name = ms ? ms.name : 'No milestone';
    /* one click picks every task of the milestone, and you take out the ones you don't want (row 9); errands stay out */
    const all = can.length > 0 && can.every(t => st.picked.has(t.id));
    const whole = h('input', { type: 'checkbox', class: 'cb atk-ms-cb', checked: all, disabled: !can.length, 'data-key': 'a-' + (ms ? ms.id : 'none'), 'aria-label': 'Pick all of ' + name,
      title: !can.length ? 'Only errands here: they are done away from the screen' : all ? 'Take them all out' : 'Pick ' + (can.length === 1 ? 'its task' : 'all ' + can.length),
      onchange: e => { for (const t of can) if (e.target.checked) st.picked.add(t.id); else st.picked.delete(t.id); draw(); } });
    whole.indeterminate = !all && picked > 0;
    const head = ms ? h('button', { class: 'atk-ms', type: 'button', 'data-key': 'm-' + ms.id, 'aria-expanded': String(!folded), title: (folded ? 'Expand ' : 'Collapse ') + name,
      onclick: () => { ms.collapsed = !ms.collapsed; changed(p, { touch: false }); draw(); } },     // the list's own fold: not work
      h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(folded ? 'caretR' : 'caretD', 10) }), h('span', { class: 'ic atk-flag', 'aria-hidden': 'true', html: iconSvg('flag', 12) }),
      h('span', { class: 'atk-ms-name', dir: 'auto' }, name), h('span', { class: 'n' }, String(todos.length)), picked ? h('span', { class: 'atk-ms-picked' }, picked + ' picked') : null)
      : n > 1 ? h('p', { class: 'atk-ms atk-ms-none' }, h('span', { class: 'atk-ms-name' }, name), h('span', { class: 'n' }, String(todos.length))) : null;
    return h('section', { class: 'atk-msg', 'aria-label': name }, head ? h('div', { class: 'atk-ms-row' }, whole, head) : null, folded ? null : h('ul', { class: 'atk-task-list' }, todos.map(t => taskRow(p, t))));
  }
  /* A task: its box, its title, which opens it in the project view (his note: "when you click a task it opens the task
     for you, like the normal task view"), and its round, in view picked or not: Needs a round to press on a task with
     no round (his notes: "I can barely tell when the needs a round is on" and "The round situation foreach task should
     be visible without checking it"), else the round it has, which cannot be marked here ("The ones with unanswered
     or answered round, you cannot do the needs a wizard"). An errand is greyed and cannot be picked ("Errands should
     be grayed out"). */
  function taskRow(p, t) {
    const off = errand(t), on = !off && st.picked.has(t.id);
    const box = h('input', { type: 'checkbox', class: 'cb', checked: on, disabled: off, 'data-key': 'c-' + t.id, 'aria-label': 'Attack ' + t.text,
      title: off ? 'An errand is done away from the screen: it cannot be attacked' : 'Pick it for the attack',
      onchange: e => { if (e.target.checked) st.picked.add(t.id); else st.picked.delete(t.id); draw(); } });
    const title = h('button', { class: 'atk-task-text', type: 'button', dir: 'auto', 'data-key': 't-' + t.id, title: 'Open this task', onclick: () => openTask(p, t) }, t.text);
    const meta = off ? h('span', { class: 'atk-task-meta' }, shiftTag(t, '', true), 'Done away from the screen') : leftMark(t);   // work an attack left on a branch: picked, it goes on from there (1.0.21)
    return h('li', { class: 'atk-task' + (on ? ' on' : '') + (off ? ' off' : ''), 'data-id': t.id }, box, h('span', { class: 'atk-task-body' }, title, meta), off ? null : roundCell(p, t));
  }
  function roundCell(p, t) {
    if (!t.round) {
      const need = needsRound(t);
      return h('button', { class: 'atk-need' + (need ? ' on' : ''), type: 'button', 'aria-pressed': String(need), 'data-key': 'n-' + t.id,
        title: need ? 'Claude writes its wizard round first, as Think does. Click to have Claude build it instead' : 'Claude builds it. Click so Claude writes its wizard round first, as Think does',
        onclick: () => { setNeedRound(t, !needsRound(t)); changed(p, { touch: false }); draw(); } },
        h('span', { class: 'hat hat-need', 'aria-hidden': 'true', html: hatSvg(12) }), 'Needs a round', h('span', { class: 'ic atk-need-tick', 'aria-hidden': 'true', html: iconSvg('tick', 12) }));
    }
    const rs = roundState(t), next = needsRound(t);
    const kind = next ? 'need' : rs.done ? 'done' : 'open';
    const word = next ? 'Needs its next round' : rs.done ? 'Round answered' : 'Round waits' + (rs.answered ? ', ' + rs.answered + ' of ' + rs.total : '');
    const does = next ? 'Claude writes its next wizard round first.' : rs.done ? 'Claude builds it with your answers.' : 'Claude waits for your answers before building it.';
    return h('span', { class: 'atk-rtag ' + kind, 'data-round': kind, title: 'Its wizard round, ' + t.round.title + ': ' + roundWords(rs) + '. ' + does },
      h('span', { class: 'hat ' + HAT_CLASS[kind], 'aria-hidden': 'true', html: hatSvg(12) }), word);
  }
  /* the folder, the agent, and Attack */
  function footer(p, adding) {
    const no = blocked() || (adding ? '' : running() ? 'An attack is running already' : greyed(p) ? 'Pick a building with a folder ready' : whyNot(p)), n = st.picked.size;
    const folders = OpenInClaude.places(p).folders, f = adding ? running().a.folder : OpenInClaude.folderFor(p);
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
        T3.effortsOf(agent).map(x => h('option', { value: x.id, selected: !!effort && x.id === effort.id }, effort ? x.label : "T3's setting"))));
    const why = no ? no + '.' : !n ? 'Pick the tasks to attack.' : n > PICK_MAX ? 'An attack starts at most ' + PICK_MAX + ' tasks at once: take ' + (n - PICK_MAX) + ' out.' : '';
    return h('div', { class: 'atk-foot' }, folderLine, agentLine, Usage.attackLine(),   // where Claude's session stands (1.0.18, D1)
      h('div', { class: 'atk-go-row' },
        h('button', { id: 'atkGo', class: 'btn btn-accent atk-go', type: 'button', 'aria-disabled': String(!!why), 'aria-describedby': 'atkWhy',
          onclick: () => { if (!why) go(); } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('attack', 16, '#FFFFFF') }),
          adding ? (n ? 'Add ' + plural(n, 'task', 'tasks') : 'Add to the attack') : n ? 'Attack with ' + plural(n, 'task', 'tasks') : 'Attack'),
        h('p', { id: 'atkWhy', class: 'note atk-why', role: 'status' }, why)));
  }

  /* the running attack: a row per task, its merge thread, the rounds waiting for you beside them, and more tasks to add */
  function runView(r, v) {
    const { p, a } = r, m = (v && v.merge) || {}, f = (v && v.finish) || {}, env = v && v.env;
    /* what a task needs shows on its row: why it stands there and its button under its title, its state on its tile */
    const rows = rowsOf(a).map(x => {
      const s = stateOf(p, a, x, v), vt = v && v.tasks.find(y => y.key === x.key), t = taskOf(p, x), src = m.current === x.key ? m : vt;
      const acts = [actBtn(x.key, s, src), letBtn(x, s, v, vt)].filter(Boolean);
      return h('li', { class: 'atk-row t-' + s.tone, 'data-row': x.key },
        h('span', { class: 'atk-dot', 'aria-hidden': 'true' }),
        h('span', { class: 'atk-row-text' }, t ? h('button', { class: 'atk-row-title', type: 'button', dir: 'auto', 'data-key': 'r-' + t.id, title: 'Open this task', onclick: () => openTask(p, t) }, x.title)
          : h('span', { class: 'atk-row-title', dir: 'auto' }, x.title), h('span', { class: 'atk-branch', dir: 'ltr' }, x.branch),
          s.why ? h('span', { class: 'atk-state-why', dir: 'auto' }, String(s.why)) : null, s.then ? h('span', { class: 'atk-state-why atk-state-then', dir: 'auto' }, s.then) : null, acts.length ? h('span', { class: 'atk-acts' }, acts) : null,
          sure === x.key && vt && !x.let && !x.merged ? sureEl(x.key, letWords(a, x, s, v), 'Let it go', src) : null),
        tileOf(x, s, env));
    });
    const since = 'Started ' + fmtStamp(a.at) + ', ' + took(Date.now() - a.at) + ' so far.';
    const stops = stopping(v);
    const into = stops ? ' ' + stopLine(v) : v && v.base ? ' Each finished task is tried with what is merged, then merged into ' + v.base + ', one at a time.' : '';
    /* the last step: the full tests, then the push, with what it needs in its place too */
    const fs = v && v.state === 'finishing' ? finishState(v) : null;
    const fin = fs ? h('div', { class: 'atk-finish t-' + fs.tone, role: 'status' },
      h('p', null, fs.tone === 'work' ? 'Every task is merged: Claude runs the full tests, then pushes.' : fs.tone === 'out' ? 'Every task is merged, and you are out of usage. ' + fs.sub + '.'
        : (fs.tone === 'fail' ? 'Finishing stopped' : 'Finishing, waiting on you') + (fs.why ? ': ' + fs.why : '.')), actBtn('finish', fs, f), openIn(env, m.thread)) : null;
    const mergeLine = m.thread && !fs ? h('p', { class: 'atk-line atk-merge' }, h('b', null, 'Merge thread:'), ' ',
      m.state === 'taking' ? 'putting your folder back' : m.state === 'merging' || (m.state === 'asks' && ownWait(m.thread)) ? 'merging' : m.state === 'asks' || m.state === 'stuck' ? 'waiting on you' : m.state === 'stopped' ? (m.back > Date.now() ? 'out of usage' : 'stopped')
        : 'waiting for the next task', openIn(env, m.thread)) : null;
    const warn = blocked() ? h('p', { class: 'atk-blocked', role: 'status' }, blocked() + '.') : null;
    const side = roundsPanel(r, v);
    const folderLine = a.folder ? h('p', { class: 'atk-line atk-run-folder' }, h('b', null, 'Folder:'), ' ', folderEl(p, a.folder)) : null;
    const stopBtn = v && !stops && sure !== 'stop' && ['running', 'finishing'].includes(v.state) ? h('button', { class: 'btn btn-small btn-quiet atk-stop', type: 'button', 'data-key': 'stop',
      title: 'Ends the whole attack: what is merged stays, not pushed, and the rest keep their branches', onclick: () => ask('stop') }, 'Stop the attack') : null;
    const main = h('div', { class: 'atk-run-main' }, h('div', { class: 'atk-since-row' }, h('p', { class: 'atk-since', role: stops ? 'status' : null }, since + into), stopBtn),
      sure === 'stop' && v && !stops ? sureEl('stop', stopWords(a), 'Stop it', { state: v.state }) : null, folderLine, h('ol', { class: 'atk-rows' }, rows), mergeLine, fin);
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
  const focusIn = sel => { const b = $(sel, view()); if (b) b.focus({ preventScroll: true }); };

  /* Past attacks (C1), newest first, every building's */
  function pastView() {
    const past = DB.projects.flatMap(p => recordsOf(p).filter(a => a.end).map(a => ({ p, a }))).sort((x, y) => y.a.at - x.a.at);
    if (!past.length) return null;
    return h('section', { class: 'atk-past', 'aria-label': 'Past attacks' }, h('h3', { class: 'atk-h' }, 'Past attacks'),
      h('ul', { class: 'atk-past-list' }, past.map(({ p, a }) => {
        const done = rowsOf(a).filter(x => x.merged), left = rowsOf(a).filter(x => !x.merged);
        const work = x => { const t = taskOf(p, x); return !!(t && t.left && t.left.branch === x.branch && leftWork(t)); };
        return h('li', { class: 'atk-past-item' },
          h('p', { class: 'atk-past-head' }, h('b', null, p.name), ', ' + fmtStamp(a.at) + ', took ' + took(a.end - a.at) + '. '
            + plural(done.length, 'task', 'tasks') + ' finished' + (left.length ? ', ' + left.length + ' not' : '') + (a.stopped ? ', stopped' : '') + (done.length ? (a.pushed ? ', pushed.' : ', not pushed.') : '.')
            + (a.dirty ? ' Your folder was left with ' + plural(a.dirty, 'change', 'changes') + ' of the merge it stopped in.' : '')),
          h('ul', { class: 'atk-past-tasks' }, [...done.map(x => h('li', { class: 'atk-past-done', dir: 'auto' }, x.title + (x.version ? ', ' + x.version : ''))),
            ...left.map(x => h('li', { class: 'atk-past-left', dir: 'auto' }, x.title + (x.let ? ': let go' + (work(x) ? ', its work waits on a branch' : '') : ': not finished')))]));
      })));
  }

  /* The side bar's button (Attack System, Round 1, C2: at the side bar's top, after + New project and + Task): it opens
     the panel, brings it to the front, or closes it, as All tasks' does */
  function init() {
    const b = $('#btnAttack');
    if (!b) return;
    $('#attackIcon').innerHTML = iconSvg('attack', 16);
    b.setAttribute('aria-expanded', 'false');
    if (!seenId()) markSeen();                                   // attacks over before this computer kept one are not news
    paintButton();
    b.addEventListener('click', () => toggle());
    view().addEventListener('keydown', e => { if (/^Arrow/.test(e.key)) e.stopPropagation(); });   // the map's arrow keys would move the map
  }

  return { init, open, close, toggle, isOpen, shown, refresh, backFrom, askLefts, fromWatch, running, runningOn, has, quietTry, crewMood, pacing, waveAt: () => waveAt, paintButton,
    _test: { starting: () => starting.size, pick: (pid, ids) => { st.pid = pid; st.picked = new Set(ids); if (shown()) draw(); } } };
})();
