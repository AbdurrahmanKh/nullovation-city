/*
  Claude updates the city (0.1.36): Claude drops a change file into inbox/ in the Claude folder, and the city picks it
  up within a few seconds, with no Load plan or tasks. Each kind of change follows its own rule, as decided in Even
  Better Claude Connections, Round 1 (A1):
    applies at once, with a toast and Undo:   add-tasks, add-note, add-link, add-round (0.1.55), attack-groups
                                              (what goes together in the building's attacks, 1.0.23: it shows in the
                                              Attack panel and changes nothing in the project)
    asks first, with Apply and Dismiss:       done (tick tasks), edit-description, replace-plan, commit (a commit
                                              message, with Commit and push, Commit and Push Button, Round 1)
    said by its leader, once Claude did it:   committed (a commit Claude made and pushed when the button asked)
    gone by itself, once it is in git:        commit, made by you or in the chat (Commits You Made Yourself, Round 1)
  A change file is { app: 'nullovation-city', kind: 'change', version: 1, project, summary, changes: [{ do, ... }] },
  with task (the task it reports on) and, since 0.2.10, thread (the T3 thread it came from, which its pages open; a task it
  adds is linked to it only with thread: true, when he asked for that).
  What applies at once is applied, what asks first waits in inbox/pending/, and the file itself moves to inbox/done/
  (or inbox/rejected/, when the city cannot read it or has no project by that name), so nothing applies twice.
  One tab takes new files: the one that writes the data file.
  Since 0.1.68 (Claude's News on the Status Card, Round 1) an update is one report, said by its building's leader
  under the finish of the task it reports on (News.report), and each change that asks first has its own line, applied
  or dismissed on its own.
*/
const ClaudeInbox = (() => {
  const AT_ONCE = new Set(['add-tasks', 'add-note', 'add-link', 'add-round', 'attack-groups']);
  const ASK = new Set(['done', 'edit-description', 'replace-plan', 'commit']);
  const KEEP_DAYS = 14;                       // done and rejected files are cleared after two weeks
  let pending = [], known = false, pendingSig = '', busy = false, prunedDay = '';   // known: what asks first was read
  let gen = 0;                                // a change applied or dismissed since a read began: that read is stale (0.1.95)
  const str = (x, n) => (typeof x === 'string' ? x.trim().slice(0, n) : '');
  const keyOf = s => String(s || '').trim().toLowerCase();
  const projectNamed = name => DB.projects.find(p => keyOf(p.name) === keyOf(name)) || null;
  /* A commit message Claude sends (Commit and Push Button, Round 1, A1: "whenever Claude sends one"): one commit or
     several, each its Summary, its Description and the files it holds (R1, r3), as the skill's commit rules write them.
     One you made yourself is left out (Commits You Made Yourself, Round 1, A3: "Only the ones left"). */
  const readCommits = c => (Array.isArray(c && c.commits) ? c.commits : []).slice(0, 10).filter(x => x && !x._made).map(x => ({ summary: str(x.summary, 200), description: str(x.description, 4000),
    files: Array.isArray(x.files) ? x.files.filter(f => typeof f === 'string' && f.trim()).map(f => f.trim().slice(0, 300)).slice(0, 60) : [] })).filter(x => x.summary && x.description);
  /* What Claude committed when the button asked: each commit's id and Summary, the branch, and whether it pushed. */
  const readCommitted = c => ({ commits: (Array.isArray(c && c.commits) ? c.commits : []).slice(0, 10).map(x => ({ id: str(x && x.id, 40), summary: str(x && x.summary, 200) }))
    .filter(x => /^[0-9a-f]{7,40}$/i.test(x.id)), branch: str(c && c.branch, 200), pushed: !!(c && c.pushed === true), why: str(c && c.why, 300) });
  /* The task a change, or the update itself, names: by its taskId, else by its name (findTask, the one place), never one in
     the archive. x is the change, or a name alone. */
  const taskNamed = (p, x, open = true) => findTask(p, typeof x === 'string' ? { name: x } : taskRef(x), open ? 'open' : 'live');
  const sameRef = (p, x, t) => !!t && taskNamed(p, x, false) === t;
  /* The id of the task each part of an update names, written into it as it comes in: found once, by whatever Claude
     sent, and by its id from then on, so a task renamed while its change waits is still the one it asks about. */
  function stamp(p, x) {
    if (!x || typeof x !== 'object') return;
    const t = findTask(p, taskRef(x), 'any');
    if (t) x.taskId = t.id;
  }

  async function sub(dir, path) {
    let d = dir;
    for (const part of path.split('/')) d = await d.getDirectoryHandle(part, { create: true });
    return d;
  }
  async function put(d, name, text) {
    const w = await (await d.getFileHandle(name, { create: true })).createWritable();
    await w.write(text); await w.close();
  }
  /* Moves a file by writing its copy and removing it, which works in any Chrome that can write the folder. */
  async function move(from, name, to, text) {
    await put(to, name, text);
    await from.removeEntry(name);
  }

  /* ---------- reading the inbox ---------- */
  async function poll(dir, take) {
    if (busy || !dir) return false;
    busy = true;
    let moved = false;
    const g = gen;
    try {
      const inbox = await sub(dir, 'inbox');
      if (take) {
        const names = [];
        for await (const [name, fh] of inbox.entries()) if (fh.kind === 'file' && /\.json$/i.test(name)) names.push([name, fh]);
        for (const [name, fh] of names.sort((a, b) => a[0].localeCompare(b[0]))) if (await arrive(dir, inbox, name, fh) !== false) moved = true;
        if (prunedDay !== ymd()) { prunedDay = ymd(); await prune(inbox); }
      }
      const next = [], pend = await sub(dir, 'inbox/pending');
      for await (const [name, fh] of pend.entries()) {
        if (fh.kind !== 'file' || !/\.json$/i.test(name)) continue;
        try { const d = JSON.parse(await (await fh.getFile()).text()); if (d && Array.isArray(d.changes)) next.push({ name, project: str(d.project, 120), summary: str(d.summary, 300), changes: d.changes, at: d.received || 0, written: d.written || d.received || 0, logged: !!d.logged }); } catch (e) { /* half written: next time */ }
      }
      next.sort((a, b) => a.at - b.at || a.name.localeCompare(b.name));   // the order they came in: two in one read by name, which starts with when it was written
      let left = next;
      if (take && g === gen && await replaceOlder(pend, await sub(dir, 'inbox/done'), next)) { left = next.filter(e => openIdx(e).length); moved = true; }
      if (take && g === gen && await settleMade(pend, await sub(dir, 'inbox/done'), left)) { left = left.filter(e => openIdx(e).length); moved = true; }
      if (take && g === gen && await settleTicked(pend, await sub(dir, 'inbox/done'), left)) { left = left.filter(e => openIdx(e).length); moved = true; }
      /* a Tick it, Apply or Dismiss while this read ran has marked what is in memory already; the read, begun before
         it, would bring the change back for a poll (a part saying "It is ticked off already."), so the next one reads */
      if (g !== gen) { pendingSig = ''; moved = true; }
      else {
        const sig = left.map(x => x.name).join('|');
        if (sig !== pendingSig) { pendingSig = sig; moved = true; }
        pending = left;
        known = true;
      }
      if (take && typeof T3 !== 'undefined') await T3.checkCommits(waiting());
    } catch (e) { /* no write access, or the folder went: the Claude folder's own state says so */ }
    busy = false;
    return moved;
  }
  async function arrive(dir, inbox, name, fh) {
    let text = '', data = null, written = 0;
    try { const file = await fh.getFile(); written = file.lastModified || 0; text = await file.text(); data = JSON.parse(text); } catch (e) { data = null; }
    if (data && data.app === 'nullovation-city' && data.kind === 'cafe-talk') {      // what the leaders say at the cafe: no project's
      const ok = typeof Cafe !== 'undefined' && Cafe.built() && Cafe.take(data);
      await move(inbox, name, await sub(dir, ok ? 'inbox/done' : 'inbox/rejected'), text);
      if (!ok) toast(typeof Cafe !== 'undefined' && !Cafe.built() ? 'Claude wrote a talk for the cafe, but the cafe is not built.' : 'Claude wrote a talk for the cafe the city could not read: ' + name + '.', 'error');
      return;
    }
    if (data && data.app === 'nullovation-city' && data.kind === 'cafe-meeting') {   // a meeting you called (Meetings at the Cafe, Round 1)
      const ok = typeof Meeting !== 'undefined' && Cafe.built() && Meeting.take(data);
      await move(inbox, name, await sub(dir, ok ? 'inbox/done' : 'inbox/rejected'), text);
      if (!ok) toast(typeof Cafe !== 'undefined' && !Cafe.built() ? 'Claude wrote your meeting, but the cafe is not built.' : 'Claude wrote a meeting the city could not read: ' + name + '.', 'error');
      return;
    }
    if (data && data.app === 'nullovation-city' && data.kind === 'leader-talks') {   // how each leader talks, drafted by Claude and approved: into their editors
      const got = (Array.isArray(data.leaders) ? data.leaders : []).map(x => ({ l: DB.leaders.find(l => leaderName(l).trim().toLowerCase() === str(x && x.name, 80).trim().toLowerCase()), talks: readTalksLike(x && x.talks) })).filter(x => x.l && x.talks);
      await move(inbox, name, await sub(dir, got.length ? 'inbox/done' : 'inbox/rejected'), text);
      if (!got.length) { toast('Claude sent how the leaders talk, but none of them is in the city: ' + name + '.', 'error'); return; }
      const was = got.map(x => [x.l, x.l.talks]);
      for (const x of got) x.l.talks = x.talks;
      persistNow(); if (typeof Leaders !== 'undefined') Leaders.refreshAll();
      toast('Claude wrote how ' + (got.length === 1 ? leaderName(got[0].l) + ' talks' : got.length + ' leaders talk') + '. It is in each one\u2019s editor, under How it talks.', '', { label: 'Undo', run: () => { for (const [l, t] of was) { if (t) l.talks = t; else delete l.talks; } persistNow(); } });
      return;
    }
    const p = data && data.app === 'nullovation-city' && data.kind === 'change' && Array.isArray(data.changes) ? projectNamed(data.project) : null;
    if (!p) {
      await move(inbox, name, await sub(dir, 'inbox/rejected'), text);
      toast(data && data.kind === 'change' ? 'Claude sent changes for ' + (str(data.project, 80) || 'a project with no name') + ', which is not in the city.' : 'Claude sent a file the city could not read: ' + name + '.', 'error');
      return;
    }
    /* A task it does not have by its id may have been added on the phone: the checker lets such an id through while the
       summary is old. The update waits here until Sync has taken in the shared copy since it was written, or what applies
       at once, a round or a task's note, would be left out. */
    const here = x => { const id = taskRef(x).id; return !id || p.todos.some(t => t.id === id); };
    if (![data, ...data.changes].every(here) && typeof Sync !== 'undefined' && Sync.mayHold(written)) return false;
    const now = data.changes.filter(c => c && AT_ONCE.has(c.do)), later = data.changes.filter(c => c && ASK.has(c.do));
    for (const c of later) if (c.do === 'commit' && !str(c.task, 500) && !str(c.taskId, 60)) { c.task = str(data.task, 500); if (str(data.taskId, 60)) c.taskId = str(data.taskId, 60); }   // a commit is the update's task's, for the newer to replace the older (A2)
    stamp(p, data);
    for (const c of data.changes) if (c && (c.do !== 'add-note' || str(c.task, 500) || str(c.taskId, 60))) stamp(p, c);   // a note that names no task is the update's
    const made = data.changes.filter(c => c && c.do === 'committed').map(readCommitted).filter(m => m.commits.length);
    let undo = null;
    for (const c of now) if (c.do === 'add-round') c._got = await Rounds.fromChange(dir, c);   // its round, read from wizard-rounds
    if (now.length) undo = applyNow(p, now, str(data.summary, 300), data, str(data.thread, 80));
    if (now.some(c => c.do === 'add-tasks')) { stamp(p, data); for (const c of data.changes) if (c && c.do !== 'add-note') stamp(p, c); }   // one it added and names at once
    if (later.length) await put(await sub(dir, 'inbox/pending'), name, JSON.stringify({ app: 'nullovation-city', kind: 'change', version: 1, project: p.name, summary: str(data.summary, 300), changes: later, received: Date.now(), written: written || Date.now() }, null, 1));
    await move(inbox, name, await sub(dir, 'inbox/done'), text);
    if (typeof Traffic !== 'undefined') Traffic.mail(p);              // a Copter brings it, with the new art (0.3.22)
    /* Its leader says it, in place of the toast (Leader UX, T1): one report, under the finish of the task it reports on
       (A1, 0.1.68). The task is the one the update names, else the one a tick, a description or a round is for. */
    const named = c => (c && (c.do === 'done' || c.do === 'edit-description' || c.do === 'add-round') && (str(c.task, 500) || str(c.taskId, 60)) ? c : null);
    const about = str(data.task, 500) || str(data.taskId, 60) ? data : data.changes.map(named).find(Boolean) || null, aboutT = about ? findTask(p, taskRef(about), 'any') : null;
    /* and the T3 thread it came from, which the skill names (0.2.10): the conversation its pages' Check T3 opens */
    /* What the secretary added shows under its own answer (The Secretary, Round 1, B1), so the building's leader does not
       tell it a second time; what it sent past that, a round or something to OK, is the leader's as from any other. */
    const hers = Secretary.has(threadSlug(data.thread)), none = { todos: [], ms: [], notes: [], links: [], updated: [] };
    if (hers && undo) Secretary.took(threadSlug(data.thread), p, { ...undo, updated: undo.updated.map(w => w.id) }, written || Date.now());
    const rep = News.report(p, { task: (about && str(about.task, 500)) || (aboutT ? aboutT.text : ''), tid: aboutT ? aboutT.id : '', named: about === data, thread: str(data.thread, 80),
      summary: str(data.summary, 300), undo: !undo || !undo.what ? null : hers ? { ...undo, ...none } : undo, entry: later.length ? name : '', written,
      commits: made.flatMap(m => m.commits.map(x => ({ ...x, branch: m.branch, pushed: m.pushed, why: m.why }))) });
    /* The tasks it added are new, with no T3 linked but on one he asked to link to this conversation (his task "Proper T3
       linking"); the thread it came from, the one it names, else its session's, is only where they came from. Then one that
       gives a task its wizard round, ticks it off, or commits for its own task works on it, not only added it: after they
       are in, since one update can add a task and do that at once ("create a task for this in NC, and attach the wizard
       round for it"). */
    if (typeof T3 !== 'undefined') {
      const from = { thread: str(data.thread, 80), session: rep && rep.sid ? rep.sid : '' };
      if (undo && undo.todos.length) T3.fromUpdate(p, undo.todos, { ...from, own: undo.own });
      const names = [...data.changes.filter(c => c && c.do === 'done'), data.changes.some(c => c && (c.do === 'commit' || c.do === 'committed')) ? data : null];
      T3.workedOn(p, names.filter(Boolean).map(n => taskNamed(p, n, false)).filter((t, i, a) => t && a.indexOf(t) === i), from);
      for (const r of undo ? undo.rounds : []) r.tied = T3.workedOn(p, p.todos.filter(t => t.id === r.id), from);   // which its Undo takes back too
    }
    if (made.length) committed(p, made, str(data.thread, 80), data);
    for (const m of made) sameCommits(p, m);
    /* a push sends a rocket up from the building, the newest version its Summaries name in its smoke */
    const pushed = made.filter(m => m.pushed).flatMap(m => m.commits);
    if (pushed.length && typeof Rocket !== 'undefined') Rocket.push(p, { id: 'commits:' + pushed.map(x => x.id).join(','), versions: pushed.map(x => Rocket.versionOf(x.summary)) });
  }
  /* Claude committed what the button asked (R1, r8): its leader says it, with the commit's id, and a task ticked
     before the commit has its thread settled again once that turn ends (A3). */
  function committed(p, made, thread, task) {
    const all = made.flatMap(m => m.commits), m = made[made.length - 1], one = all.length === 1 ? all[0] : null;
    const what = one ? (one.summary || 'the commit') + ', ' + one.id.slice(0, 7) : plural(all.length, 'commit', 'commits');
    const words = m.pushed ? 'Committed and pushed ' + what + (m.branch ? ' to ' + m.branch : '') + '.'
      : 'Committed ' + what + (m.branch ? ' on ' + m.branch : '') + ', not pushed' + (m.why ? ': ' + m.why.replace(/[.\s]+$/, '') : '') + '.';
    const w = thread && typeof T3 !== 'undefined' ? T3.watchedThread(thread) : null;
    const lead = typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null;
    toast(words, '', w && w.env ? [{ label: 'Check T3', run: () => T3.openWatched(w) }] : [], { lead });
    const t = taskNamed(p, task, false);
    if (t && thread && typeof T3 !== 'undefined') T3.resettle(p, t, thread);
  }
  /* A newer ask replaces the one still waiting for the same thing (0.2.7): a description for the same task, a tick of the
     same task, a plan for the same building. Applying both leaves only the last one applied, so only the newest asks; two
     rows saying "A new description for this task." could not say which came first. The older is marked replaced in its
     pending file, which moves to inbox/done once nothing in it waits. Only the tab that takes new files does it. */
  const askKey = (project, c) => {
    if (!c || c._settled || !ASK.has(c.do)) return '';
    const p = c.do === 'replace-plan' ? null : projectNamed(project), t = p ? taskNamed(p, c, false) : null;      // the same task, however each names it
    return keyOf(project) + '\n' + c.do + '\n' + (c.do === 'replace-plan' ? '' : t ? 'id:' + t.id : keyOf(c.task));
  };
  async function replaceOlder(pend, done, list) {
    const last = new Map(), hit = new Set();
    list.forEach((e, n) => e.changes.forEach((c, i) => { const k = askKey(e.project, c); if (k) last.set(k, n + ':' + i); }));
    list.forEach((e, n) => e.changes.forEach((c, i) => { const k = askKey(e.project, c); if (k && last.get(k) !== n + ':' + i) { c._settled = 'replaced'; hit.add(e); } }));
    for (const e of hit) {
      try {
        if (openIdx(e).length) await put(pend, e.name, entryFile(e));
        else await move(pend, e.name, done, entryFile(e, { settled: Date.now() }));
      } catch (err) { /* settled by another tab */ }
    }
    return hit.size > 0;
  }
  /* Claude's ask to tick a task off goes once the task is ticked (0.2.13, his task "Clear Claude's tick request once the
     task is ticked": "if the task is ticked it should not show in the first place"): marked ticked in its pending file,
     which moves to inbox/done once nothing in it waits. Ticked anywhere, it goes at once (ticked, from tickTask); one that
     comes for a task already done never shows (in the read), one in the archive too, as an old copy of a repeating task
     is. Until 0.2.12 it stayed, saying "tick this task off" with No alone, and the building showed Claude waiting. Only
     the tab that takes new files writes the files. */
  const doneHere = (p, c) => { const t = c && !c._settled && c.do === 'done' && !taskNamed(p, c) ? findTask(p, taskRef(c), 'any') : null; return !!t && (t.done || (typeof isWaiting === 'function' && isWaiting(t))); };
  async function settleTicked(pend, done, list) {
    const hit = new Set();
    for (const e of list) { const p = projectNamed(e.project); if (p) e.changes.forEach(c => { if (doneHere(p, c)) { c._settled = 'ticked'; hit.add(e); } }); }
    return putAll(pend, done, hit);
  }
  async function putAll(pend, done, hit) {
    for (const e of hit) {
      try {
        if (openIdx(e).length) await put(pend, e.name, entryFile(e));
        else await move(pend, e.name, done, entryFile(e, { settled: Date.now() }));
      } catch (err) { /* settled by another tab */ }
    }
    return hit.size > 0;
  }
  function ticked(p, t) {
    const its = c => c && !c._settled && c.do === 'done' && sameRef(p, c, t);
    const hit = pending.filter(e => keyOf(e.project) === keyOf(p.name) && e.changes.some(its));
    if (!hit.length) return;
    for (const e of hit) e.changes.forEach(c => { if (its(c)) c._settled = 'ticked'; });
    const dir = typeof ClaudeWork !== 'undefined' ? ClaudeWork.folder() : null, writer = typeof DataFile === 'undefined' || DataFile.isWriter();
    if (!dir || !writer) { gen++; pendingSig = ''; return; }
    for (const e of hit) keep(dir, e);
  }
  /* ---------- a commit you made yourself (Commits You Made Yourself, Round 1) ---------- */
  /* The commits still waiting on the cards, for the T3 watcher to look for in git: each by its file, its change and its
     place in it, with the folders its building links and when Claude wrote it, since only a commit after that counts. */
  const waiting = () => pending.flatMap(e => {
    const p = projectNamed(e.project), folders = p ? OpenInClaude.places(p).folders : [];
    return folders.length ? openIdx(e).filter(i => e.changes[i].do === 'commit').flatMap(i => (Array.isArray(e.changes[i].commits) ? e.changes[i].commits : []).slice(0, 10)
      .map((x, n) => (x && !x._made ? { key: e.name + ':' + i, n, summary: str(x.summary, 200), files: readCommits({ commits: [x] }).flatMap(y => y.files), folders, since: e.written } : null)).filter(Boolean)) : [];
  });
  /* What the watcher found in git: that commit leaves the card, the rest stay with their button (A3), and with none left
     the part goes, pushed or not (A2). Claude's finish keeps a line with the commit's own name and id (A1). Only the tab
     that takes new files writes; the others read it from the folder. */
  function madeByHand(list) {
    const dir = typeof ClaudeWork !== 'undefined' ? ClaudeWork.folder() : null;
    if (!dir || (typeof DataFile !== 'undefined' && !DataFile.isWriter())) return;
    const hit = new Set();
    for (const m of list) {
      const id = str(m && m.id, 40), at = str(m && m.key, 300).match(/^(.+):(\d+)$/), e = at && pending.find(x => x.name === at[1]), c = e && e.changes[+at[2]];
      if (!/^[0-9a-f]{7,40}$/i.test(id) || !c || c._settled || c.do !== 'commit') continue;
      const x = Array.isArray(c.commits) ? c.commits[m.n] : null, p = projectNamed(e.project);
      if (!x || x._made || !p) continue;
      x._made = id;
      if (!readCommits(c).length) c._settled = 'committed';
      News.madeByHand(p, e.name, { id, summary: str(m.summary, 200) || str(x.summary, 200), branch: str(m.branch, 200), hand: true });
      hit.add(e);
    }
    for (const e of hit) keep(dir, e);
  }
  /* Claude saying it committed, asked in the chat rather than with the button: the same commits leave the card, by their
     Summary, with no watcher needed; its own line says them. The version a commit raised may be only on one of the two. */
  const VERSION_END = /\s*\(v?\d+(?:\.\d+)+\)$/;
  function sameSummary(a, b) {
    a = keyOf(a); b = keyOf(b);
    return !!a && (a === b || (VERSION_END.test(a) !== VERSION_END.test(b) && a.replace(VERSION_END, '') === b.replace(VERSION_END, '')));
  }
  function markMade(e, commits, same = sameSummary) {
    let hit = false;
    for (const i of openIdx(e)) {
      const c = e.changes[i];
      if (c.do !== 'commit' || !Array.isArray(c.commits)) continue;
      for (const x of c.commits) { const m = x && !x._made && commits.find(y => same(y.summary, x.summary)); if (m) { x._made = m.id; hit = true; } }
      if (hit && !readCommits(c).length) c._settled = 'committed';
    }
    return hit;
  }
  function sameCommits(p, made) {
    const dir = ClaudeWork.folder();
    for (const e of forProject(p)) if (markMade(e, made.commits) && dir) keep(dir, e);
  }
  /* The other way round: a message for what Claude said it committed already never asks. The two came together while the
     city was closed, or the message came after, up to an hour later. Word for word here: the same words with a later
     version are the next commit. */
  const MADE_BEFORE = 3600e3;
  async function settleMade(pend, done, list) {
    const hit = new Set();
    for (const e of list) { const p = projectNamed(e.project); if (p && markMade(e, News.commitsSince(p, e.written - MADE_BEFORE), (a, b) => keyOf(a) === keyOf(b))) hit.add(e); }
    return putAll(pend, done, hit);
  }
  async function prune(inbox) {
    const cutoff = Date.now() - KEEP_DAYS * 86400e3;
    for (const folder of ['done', 'rejected']) {
      try {
        const d = await inbox.getDirectoryHandle(folder, { create: true }), old = [];
        for await (const [name, fh] of d.entries()) { if (fh.kind !== 'file') continue; try { if ((await fh.getFile()).lastModified < cutoff) old.push(name); } catch (e) { /* skip */ } }
        for (const name of old) await d.removeEntry(name);
      } catch (e) { /* next day */ }
    }
  }

  /* ---------- what applies at once: adding, never removing ---------- */
  function applyNow(p, changes, summary, task = null, thread = '') {
    const before = { todos: new Set(p.todos.map(t => t.id)), ms: new Set(p.milestones.map(m => m.id)) };
    const added = { notes: [], links: [], rounds: [], updated: [], own: [] };   // own: the tasks he asked to link to the conversation
    let tasks = 0;
    for (const c of changes) {
      if (c.do === 'add-tasks') {
        let list;
        try { list = readTasks({ tasks: c.tasks }).tasks.map(x => ({ ...x, description: Pictures.fromClaude(x.description) })); } catch (e) { continue; }
        const name = str(c.milestone, 120), have = name && p.milestones.find(m => keyOf(m.name) === keyOf(name));
        const cur = currentGroup(p), live = liveMilestones(p);    // a milestone named in the archive comes back with them
        const target = have ? { id: have.id } : name ? { name } : cur && cur.ms ? { id: cur.ms.id } : live.length ? { id: live[live.length - 1].id } : { name: 'To do' };
        const had = new Set(p.todos.map(t => t.id));
        addTasks(p, list, target, { log: false });              // Claude writes nothing in Activity but its rounds (0.1.69, C2)
        added.own.push(...p.todos.filter(t => !had.has(t.id)).filter((t, i) => list[i] && list[i].thread).map(t => t.id));   // in the order they were given
        tasks += list.length;
      } else if (c.do === 'add-note') {
        const title = str(c.title, 200), text = str(Pictures.fromClaude(c.text), 8000);
        if (!title && !text) continue;
        /* Claude's Notes (0.1.71): a note of any kind but how something works goes in the task it is about, the note's
           own task or the update's (K1, T1); how something works, and a note of no kind, go with your notes. In a task,
           each kind is one note, brought up to date, the important decisions too since 0.2.17 (Claude's Attachments,
           Round 1: "I'll allow one note of very important decisions"). A task's own kinds (TASK_KINDS) naming no task
           here are left out, as a round is (0.3.24: "mocks go as notes on the tasks not as notes outside of the task");
           a status or a plan naming none goes with your notes, one per kind and title. Claude only ever changes a note
           of its own. Its icon is the one it sends, else its kind's. */
        const kind = NOTE_KINDS.includes(c.kind) ? c.kind : '';
        const named = str(c.task, 500) || str(c.taskId, 60) ? c : task;
        const t = kind && kind !== 'how' && named ? taskNamed(p, named) || taskNamed(p, named, false) : null;
        if (!t && TASK_KINDS.includes(kind)) continue;
        /* its mock came, so Needs a mock comes off by itself (Needs a Mock, Round 1, B1); taking that note back out, with
           Undo or Delete, brings the mark back */
        const mocked = !!t && kind === 'mocks' && t.needMock === true;
        if (mocked) setNeedMock(t, false);
        const list = t ? (t.notes || (t.notes = [])) : p.notes;
        const same = kind ? list.find(n => byClaude(n) && n.kind === kind && (t || keyOf(n.title) === keyOf(title))) : null;
        if (same) {
          added.updated.push({ id: same.id, was: JSON.parse(JSON.stringify(same)) });
          if (mocked) mockedBy.set(same.id, t.id);
          Object.assign(same, { title, text, updatedAt: Date.now() });
          continue;
        }
        const n = { id: uid('n'), title, text, at: Date.now(), icon: NOTE_ICONS.includes(c.icon) ? c.icon : KIND_ICON[kind] || 'sticky', by: 'claude', ...(kind ? { kind } : {}) };
        list.push(n); added.notes.push(n.id);
        if (mocked) mockedBy.set(n.id, t.id);
      } else if (c.do === 'add-link') {
        const url = str(c.url, 2000);
        if (!url || p.links.some(l => addressKey(l.url) === addressKey(url))) continue;
        const l = { id: uid('l'), label: str(c.label, 120), url, icon: LINK_ICONS.includes(c.icon) ? c.icon : guessIcon(url), shortcut: true };
        p.links.push(l); added.links.push(l.id);
      } else if (c.do === 'add-round') {
        /* a wizard round for a task (0.1.55, W1): it replaces any round the task had (W6) */
        const t = taskNamed(p, c) || taskNamed(p, c, false), got = c._got;
        if (!t || !got) continue;
        const was = giveRound(t, makeRound(got.w, got.file));    // and answers Needs a round (0.3.25)
        if (was.round) was.round = JSON.parse(JSON.stringify(was.round));
        /* wizard rounds appear in Activity (Leader Bubbles, Round 2, C2), the one line Claude still writes there; Undo
           takes it back out */
        logActivity(p, 'Claude attached a wizard round to ' + t.text + ': ' + t.round.title);
        added.rounds.push({ id: t.id, was, line: p.activity[p.activity.length - 1] });
      } else if (c.do === 'attack-groups' && typeof Attack !== 'undefined') {
        const g = Attack.takeWaves(p, c, thread);                // the analysis's waves, in place of the ones before (1.0.23)
        if (g) { added.groups = g; Attack.refresh(); }
      }
    }
    const bits = [tasks && 'added ' + plural(tasks, 'task', 'tasks'), added.notes.length && (tasks ? 'a note' : 'wrote a note'), added.updated.length && 'brought a note up to date', added.links.length && (tasks || added.notes.length ? plural(added.links.length, 'link', 'links') : 'added ' + plural(added.links.length, 'link', 'links')),
      added.rounds.length && (added.rounds.length === 1 ? 'attached a wizard round' : 'attached ' + added.rounds.length + ' wizard rounds'), added.groups && 'sorted ' + plural(added.groups.tasks, 'task', 'tasks') + ' into ' + plural(added.groups.n, 'wave', 'waves') + ' to attack'].filter(Boolean);
    const what = bits.length > 1 ? bits.slice(0, -1).join(', ') + ' and ' + bits[bits.length - 1] : bits[0] || '';
    /* a round, a note in a task (0.1.71), and since 0.2.10 a task or a link: the open building shows it, in place while
       a field there is typed in */
    if (what && (tasks || added.notes.length || added.updated.length || added.links.length || added.rounds.length)) { window.changed(p); if ((tasks || added.links.length || added.rounds.length || added.notes.length || added.updated.length) && typeof FullView !== 'undefined' && FullView.live()) FullView.refreshRounds(); }
    return { what, todos: p.todos.filter(t => !before.todos.has(t.id)).map(t => t.id), ms: p.milestones.filter(m => !before.ms.has(m.id)).map(m => m.id), ...added };
  }
  /* Which note took Needs a mock off which task, while the page stays open, as an Undo lasts; the mark comes back with it. */
  const mockedBy = new Map();
  function unmock(p, noteId) {
    const t = p.todos.find(x => x.id === mockedBy.get(noteId));
    if (t && !t.done) setNeedMock(t, true);
    return t && !t.done ? () => setNeedMock(t, false) : () => {};
  }
  function undoNow(p, u) {
    const said = tookBack(p, u);
    /* the toast has its own Undo, which puts it all back as it was, a round with its answers (UX inspection, F8.1):
       taken back after its answers came in, the answers lived only in the file */
    const was = snapProject(p);
    const drop = new Set(u.todos), notes = new Set(u.notes), links = new Set(u.links);
    for (const id of [...u.notes, ...(u.updated || []).map(w => w.id)]) unmock(p, id);
    p.todos = p.todos.filter(t => !drop.has(t.id));
    p.notes = p.notes.filter(n => !notes.has(n.id));
    for (const t of p.todos) if (Array.isArray(t.notes)) { t.notes = t.notes.filter(n => !notes.has(n.id)); if (!t.notes.length) delete t.notes; }   // a note Claude put in a task (0.1.71)
    for (const w of u.updated || []) {                         // a note Claude brought up to date goes back to how it was
      const n = allNotes(p).find(x => x.id === w.id); if (!n) continue;
      for (const k of Object.keys(n)) delete n[k];
      Object.assign(n, JSON.parse(JSON.stringify(w.was)));
    }
    p.links = p.links.filter(l => !links.has(l.id));
    for (const r of u.rounds || []) {
      const k = r.line && Array.isArray(p.activity) ? p.activity.indexOf(r.line) : -1;
      if (k >= 0) p.activity.splice(k, 1);                      // its line goes with it
      const t = p.todos.find(x => x.id === r.id); if (!t) continue; takeBack(t, r.was);
      if (r.tied) T3.onlyAdded(t, r.tied);
    }
    p.milestones = p.milestones.filter(m => !u.ms.includes(m.id) || p.todos.some(t => t.milestoneId === m.id));
    window.changed(p);
    if (typeof FullView !== 'undefined' && FullView.live()) FullView.render();
    toast(said, '', { label: 'Undo', run: () => {
      restoreProject(p, was);
      window.changed(p);
      if (typeof FullView !== 'undefined' && FullView.live()) FullView.render();
      toast(said.replace(/^Took back/, 'Put back'));
    } });
  }
  /* What an Undo took back, named (UX inspection, F7.7): one thing by its name ("Took back the wizard round, Stack,
     Round 1."), more by their count; read before it goes. The round's own Undo takes the round alone, where the toast
     said "what Claude added", and the note it added stayed. */
  function tookBack(p, u) {
    const tasks = (u.todos || []).map(id => p.todos.find(t => t.id === id)).filter(Boolean), notes = (u.notes || []).map(id => allNotes(p).find(n => n.id === id)).filter(Boolean);
    const links = (u.links || []).map(id => p.links.find(l => l.id === id)).filter(Boolean), rounds = (u.rounds || []).map(r => p.todos.find(t => t.id === r.id)).filter(t => t && t.round);
    const kinds = [[tasks, 'task', 'tasks', t => t.text], [notes, 'note', 'notes', n => n.title || 'its note'], [(u.updated || []), 'note brought up to date', 'notes brought up to date', w => (w.was && w.was.title) || 'a note'],
      [links, 'link', 'links', l => l.label || l.url], [rounds, 'wizard round', 'wizard rounds', t => t.round.title]].filter(k => k[0].length);
    if (kinds.length === 1 && kinds[0][0].length === 1) return 'Took back the ' + kinds[0][1] + ', ' + kinds[0][3](kinds[0][0][0]) + '.';
    if (!kinds.length) return 'Took back what Claude added to ' + p.name + '.';
    const parts = kinds.map(k => plural(k[0].length, k[1], k[2]));
    return 'Took back ' + (parts.length > 1 ? parts.slice(0, -1).join(', ') + ' and ' + parts[parts.length - 1] : parts[0]) + ' from ' + p.name + '.';
  }

  /* ---------- what asks first ---------- */
  /* What a change would do: ok when it can, with the task it names (an edit may name a done task, never one in the
     archive) or the plan read. */
  function readable(p, c) {
    if (c.do === 'done') { const t = taskNamed(p, c); return { ok: !!t, t, why: t ? '' : 'not open in this project' }; }
    if (c.do === 'edit-description') { const t = taskNamed(p, c, false); return { ok: !!t, t, why: t ? '' : 'no task by that name' }; }
    if (c.do === 'commit') { const commits = readCommits(c); return { ok: commits.length > 0, commits, why: commits.length ? '' : 'no commit message' }; }
    if (c.do === 'replace-plan') {
      try { return { ok: true, plan: readPlan(c.plan) }; }
      catch (e) { return { ok: false, why: e.message }; }
    }
    return { ok: false, why: 'unknown' };
  }
  /* The changes still waiting in an entry. Since 0.1.68 each has its own line, applied or dismissed on its own, and
     marked so in its pending file until the last one goes; then the file moves to inbox/done. */
  const openIdx = entry => entry.changes.map((c, i) => (c && !c._settled ? i : -1)).filter(i => i >= 0);
  /* Those that ask you now: Claude's ask to tick a task off waits while Claude is still at that task ("While the task is
     working, the Done should be removed. It is not done."), and asks again once the turn is over. */
  const askIdx = entry => { const p = projectNamed(entry.project); return openIdx(entry).filter(i => !(p && entry.changes[i].do === 'done' && News.stillAt(p, taskNamed(p, entry.changes[i]), entry.name))); };
  /* The entry as the city holds it now: each read of the pending folder makes new ones, so a button drawn before the
     last read would mark one the city no longer holds, and the change would stay on its card until the next (0.1.95). */
  const current = entry => pending.find(x => x.name === entry.name) || entry;
  /* Applies one change (i), or every one still waiting. A tick from its own line is its leader's toast, as Tick it's. */
  async function apply(entry, i = null) {
    entry = current(entry);
    const p = projectNamed(entry.project), dir = ClaudeWork.folder();
    if (!p || !dir) return;
    const which = openIdx(entry).filter(k => (i == null || k === i) && entry.changes[k].do !== 'commit');   // a commit goes by its own button, never with Apply
    let n = 0, one = null;
    for (const k of which) {
      const c = entry.changes[k], r = readable(p, c);
      c._settled = r.ok ? 'applied' : 'skipped';
      if (!r.ok) continue;
      if (c.do === 'done') { if (i == null) tickTask(p, r.t); else ClaudeWork.tick(p, r.t); }   // a repeat moves on to its next date
      else if (c.do === 'edit-description') r.t.description = str(Pictures.fromClaude(c.description), 8000);
      else if (c.do === 'replace-plan') applyPlan(p, r.plan);
      n++; one = { c, r };
    }
    if (n) {
      window.changed(p);
      if (typeof FullView !== 'undefined' && FullView.live()) FullView.render();
    }
    await keep(dir, entry);
    if (i == null) toast(n ? 'Applied what Claude asked in ' + p.name + '.' : 'Nothing in it could be applied, so it was put away.');
    else if (one && one.c.do === 'edit-description') toast('Gave ' + one.r.t.text + ' its new description.');
    else if (one && one.c.do === 'replace-plan') toast('Replaced the plan of ' + p.name + '.');
  }
  /* Commit and push (Commit and Push Button, Round 1): the commit message sent into the thread, then the change marked
     sent, so its part leaves the page as Tick it's does; Claude's committed change says the rest. */
  async function commit(entry, i, p, th) {
    entry = current(entry);
    const c = entry.changes[i], dir = ClaudeWork.folder();
    if (!c || c._settled || c.do !== 'commit' || !dir || !p || typeof T3 === 'undefined') return;
    const r = readable(p, c);
    if (!r.ok || !await T3.commit(p, th, r.commits)) return;
    c._settled = 'sent';
    await keep(dir, entry);
  }
  async function dismiss(entry, i = null) {
    entry = current(entry);
    const dir = ClaudeWork.folder();
    if (!dir) return;
    const which = openIdx(entry).filter(k => i == null || k === i);
    for (const k of which) entry.changes[k]._settled = 'dismissed';
    await keep(dir, entry);
    const c = i != null && which.length ? entry.changes[which[0]] : null, task = c ? titleOf(projectNamed(entry.project), c) : '';
    toast(!c ? 'Dismissed what Claude asked.' : c.do === 'done' ? 'Left ' + task + ' open.' : c.do === 'edit-description' ? 'Kept the description of ' + task + '.'
      : c.do === 'commit' ? 'Left it uncommitted.'
      : c.do === 'replace-plan' ? 'Kept the plan of ' + entry.project + '.' : 'Dismissed what Claude asked.');
  }
  const entryFile = (entry, extra = {}) => JSON.stringify({ app: 'nullovation-city', kind: 'change', version: 1, project: entry.project, summary: entry.summary,
    changes: entry.changes, received: entry.at, written: entry.written, logged: !!entry.logged, ...extra }, null, 1);
  /* What is left waits in its pending file, marked; with nothing left the file moves to inbox/done. */
  async function keep(dir, entry) {
    gen++;
    if (!openIdx(entry).length) { await settle(dir, entry, 'settled'); return; }
    try { await put(await sub(dir, 'inbox/pending'), entry.name, entryFile(entry)); } catch (e) { /* settled by another tab */ }
    pendingSig = '';
    ClaudeWork.redraw();
  }
  async function settle(dir, entry, how) {
    gen++;
    try {
      const pend = await sub(dir, 'inbox/pending');
      await move(pend, entry.name, await sub(dir, 'inbox/done'), entryFile(entry, { [how]: Date.now() }));
    } catch (e) { /* already settled by another tab */ }
    pending = pending.filter(x => x.name !== entry.name);
    pendingSig = pending.map(x => x.name).join('|');
    ClaudeWork.redraw();
  }

  /* What waits for this building: its leader says it in its status card and its bubble (Leader UX, 0.1.59). */
  const forProject = p => pending.filter(x => keyOf(x.project) === keyOf(p.name));
  /* The title of the task a change names, as it is now, cut short as a leader's line cuts it; as Claude wrote it when
     the city has no such task. */
  const titleOf = (p, c) => { const t = p ? taskNamed(p, c, false) : null; return lineTitle(t ? t.text : str(c.task, 200) || 'a task'); };
  /* A change in a few words. */
  const changeWords = (p, c) => (c.do === 'done' ? 'tick off ' + titleOf(p, c) : c.do === 'edit-description' ? 'a new description for ' + titleOf(p, c)
    : c.do === 'replace-plan' ? 'a new plan' : c.do === 'commit' ? 'a commit and push' : 'a change');
  /* The change Claude asks about, for the leader's line (0.1.68): the change itself, or how many wait. Claude's summary
     is its own words, said on a line of its own (C2), never as the change. */
  function gist(p, entry) {
    const open = askIdx(entry), c = open.length === 1 ? entry.changes[open[0]] : null;
    if (!c) return plural(open.length || entry.changes.length, 'change', 'changes');
    const t = c.do === 'done' ? taskNamed(p, c) : null;
    return changeWords(p, c) + (t && t.repeat ? ', on to its next date' : '');
  }
  return { poll, gist, readable, openIdx, askIdx, taskNamed, titleOf, planSize: plan => plural(plan.milestones.length, 'milestone', 'milestones') + ' and ' + plural(plan.milestones.reduce((n, m) => n + m.tasks.length, 0), 'task', 'tasks'),
    apply, dismiss, commit, madeByHand, ticked, readCommits, undo: undoNow, unmock, pendingFor: forProject, count: p => forProject(p).filter(e => askIdx(e).length).length, total: () => pending.filter(e => askIdx(e).length).length, pending: () => pending, known: () => known, AT_ONCE, ASK };
})();
