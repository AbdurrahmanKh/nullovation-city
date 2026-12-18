/* The Attack System (1.0.0): his task "The new attack system" in Nullovation City Hall, Task Improvements, planned in
   The New Attack System, Round 1, and the chat that followed; the plan is docs/attack-plan.md. In his words: "The
   attack is against one building: try to finish as much tasks as possible in one go".
   Attack, at the side bar's top, opens a popup over most of the screen. You pick a building, then several of its open
   tasks, each with a Needs a round button beside it, and press Attack: every task gets its own T3 thread at once, in
   its own copy of the building's folder on its own branch, as Think does for a task that needs a round and as Build it
   does for the rest. The T3 helper starts them and hands the attack to the T3 watcher, which puts each task in line as
   it is done, in the order they finish, and sends one merge at a time into the attack's merge thread; once every task
   is merged, Claude runs the full tests and pushes. Rounds waiting for your answers line up in Unanswered wizard
   rounds, beside the attack, which closes once there are none. A finished attack stays in Past attacks.
   What an attack is doing now comes from the watcher (T3.watchedAttacks()); the city keeps only its record, on its
   building (p.attacks, read by readAttacks in 20-model.js), so it travels with the city. */
const Attack = (() => {
  let back = null, prevFocus = null, clock = 0;
  const st = { pid: '', picked: new Set() };              // the building picked, and the tasks picked in it
  const starting = new Map();                             // attack id -> when the helper was asked, until it answers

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

  /* The watcher moved on: a task merged keeps its version, an attack finished its end; drawn again while open. An
     attack the watcher no longer knows, asked of the helper long ago, ended without a word: it ends here too. */
  function fromWatch() {
    const r = running();
    if (r) {
      const v = viewOf(r.a);
      let moved = false;
      if (v) {
        for (const vt of v.tasks) {
          const x = r.a.tasks.find(y => y.key === vt.key);
          if (x && vt.state === 'merged' && !x.merged) { x.merged = vt.mergedAt || Date.now(); if (vt.version) x.version = String(vt.version).slice(0, 30); moved = true; }
        }
        if (v.state === 'finished') { r.a.end = v.ended || Date.now(); if (v.pushed) r.a.pushed = true; moved = true; }
      } else if (T3.attacking() && !starting.has(r.a.id) && Date.now() - r.a.at > 5 * 60e3) { r.a.end = Date.now(); moved = true; }
      if (moved) changed(r.p, { touch: false });
      if (moved && r.a.end) toast('The attack on ' + r.p.name + ' is over: ' + plural(r.a.tasks.filter(x => x.merged).length, 'task', 'tasks') + ' merged'
        + (r.a.pushed ? ' and pushed.' : '.'), '', [], { lead: typeof Leaders !== 'undefined' ? Leaders.toastLead(r.p) : null });
    }
    if (back) draw(true);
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
     for all attacks"). The watcher checks its folder, which the popup asks it to. */
  function whyNot(p) {
    const f = OpenInClaude.folderFor(p);
    if (!f) return 'It has no folder link: T3 needs one';
    const s = T3.folderState(f);
    if (!s) return T3.watched() ? 'Checking its folder' : '';
    return s.ok ? '' : String(s.why || 'Its folder cannot be attacked').replace(/\.$/, '');
  }
  const pickable = t => isOpenTask(t) && t.shift !== 'errand';      // an errand is away from the screen (Attack System, Round 1)
  function askChecks() {
    const list = [...new Set(DB.projects.map(p => OpenInClaude.folderFor(p)).filter(Boolean))].slice(0, 40);
    if (list.length) T3.checkFolders(list);
  }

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
    const asked = tasks.map(t => {
      const key = keyOf(t, used), think = needsRound(t), th = T3.latest(t);
      return { t, key, kind: think ? 'think' : 'build', branch: branchOf(t, key), thread: th && th.env ? th.id : '',
        message: taskForClaude(p, t, Date.now(), { ask: think }) };
    });
    const doc = { attack: id, project: p.name, folder, ...(agent.provider ? { provider: agent.provider, model: agent.model, effort: effort.id } : {}),
      tasks: asked.map(x => ({ key: x.key, title: x.t.text, kind: x.kind, branch: x.branch, thread: x.thread, message: x.message })) };
    const rec = adding ? r.a : { id, at: Date.now(), folder, tasks: [] };
    rec.tasks.push(...asked.map(x => ({ id: x.t.id, key: x.key, title: x.t.text.slice(0, 200), branch: x.branch })));
    if (!adding) p.attacks = [...recordsOf(p), rec].slice(-ATTACKS_MAX);
    changed(p, { touch: false });                              // asking is not work: Updated and urgency stay
    starting.set(id, Date.now());
    st.picked.clear();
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
      if (back) draw();
      return;
    }
    const failed = [];
    for (const x of asked) {
      const got = (a.tasks || []).find(y => y.key === x.key);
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
    if (back) draw();
  }

  /* ---------- a row's state, in words (the chat, 18 December: every task as a row with what its branch is doing) ---------- */
  const ORD = n => n + (n % 100 >= 11 && n % 100 <= 13 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
  function stateOf(p, x, v) {
    const vt = v && v.tasks.find(y => y.key === x.key), t = taskOf(p, x);
    if (x.merged) return { word: 'Merged' + (x.version ? ', ' + x.version : ''), tone: 'merged' };
    if (!vt) return { word: starting.size ? 'Starting' : 'Waiting for the T3 watcher', tone: 'wait' };
    const m = v.merge || {};
    switch (vt.state) {
      case 'merged': return { word: 'Merged' + (vt.version ? ', ' + vt.version : ''), tone: 'merged' };
      case 'merging':
        if (m.state === 'asks' || m.state === 'stuck') return { word: 'Merging, waiting on you', tone: 'ask', why: m.why };
        if (m.state === 'stopped') return { word: 'Merge stopped', tone: 'fail', why: m.why };
        return { word: 'Merging', tone: 'work' };
      case 'done': { const n = v.line.indexOf(x.key); return { word: n <= 0 ? 'Done, next in line' : 'Done, ' + ORD(n + 1) + ' in line', tone: 'done' }; }
      case 'failed': return { word: 'Did not start', tone: 'fail', why: vt.why };
      case 'stopped': return { word: 'Stopped on an error', tone: 'fail' };
      case 'waiting': return { word: 'Waiting on you', tone: 'ask', why: vt.why };
      case 'round': return { word: 'Waiting for your answers', tone: 'ask' };
      case 'idle': return t && t.round && !News.roundDone(t) ? { word: 'Waiting for your answers', tone: 'ask' } : { word: 'Handed back to you', tone: 'ask', why: vt.why };
      default: return vt.kind === 'think' && !(t && t.round && !roundState(t).done) ? { word: 'Writing its round', tone: 'work' } : { word: 'Working', tone: 'work' };
    }
  }
  const openIn = (env, thread) => (env && thread ? h('button', { class: 'icon-btn atk-open', type: 'button', title: 'Opens its T3 thread', 'aria-label': 'Open its T3 thread',
    onclick: () => T3.follow(T3.threadHref(env, thread)), html: iconSvg('t3', 14) }) : null);
  function took(ms) {
    const m = Math.max(0, Math.round(ms / 60000));
    if (m < 1) return 'under a minute';
    return m < 60 ? plural(m, 'minute', 'minutes') : Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + (m % 60) + ' min' : '');
  }

  /* ---------- the popup ---------- */
  function open() {
    if (touchScreen()) return false;                            // T3 runs on the PC (T3 Connection, D1)
    if (back) { draw(); return true; }
    prevFocus = placeOf();
    const r = running();
    if (r) st.pid = r.p.id;
    else if (!getProject(st.pid)) st.pid = (typeof App !== 'undefined' && App.selectedId) || '';     // the building selected on the map, if any
    const m = h('div', { id: 'attack', class: 'modal panel attack', role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': 'atkTitle', tabindex: '-1' });
    back = h('div', { class: 'backdrop' }, m);
    back.addEventListener('mousedown', e => { if (e.target === back) close(); });
    trapTab(m);
    document.body.append(back);
    askChecks();
    draw();
    m.focus();
    clock = setInterval(() => { askChecks(); if (back) draw(true); }, 20000);
    return true;
  }
  function close() {
    if (!back) return false;
    back.remove(); back = null;
    clearInterval(clock);
    const pl = prevFocus; prevFocus = null;
    if (pl && pl.el && pl.el.isConnected) pl.el.focus();
    focusBack(pl);
    return true;
  }
  /* drawn again in place, the focus kept on what had it (by its id, or its data-key), and each box that scrolls kept
     where it was (by its data-scroll; 1.0.2, his "each time I change the folder from here the scrollable list of
     projects snaps to top"), so the focus put back scrolls nothing; drawn by the watcher or the clock (passive), it
     waits while one of its pickers is open, so the pick is not lost */
  function draw(passive = false) {
    const m = back && $('#attack', back);
    if (!m) return;
    const had = document.activeElement && m.contains(document.activeElement) ? document.activeElement : null;
    if (passive && had && had.tagName === 'SELECT') return;
    const key = had && (had.id ? '#' + had.id : had.dataset.key ? '[data-key="' + had.dataset.key + '"]' : '');
    const tops = new Map($$('[data-scroll]', m).map(e => [e.dataset.scroll, e.scrollTop]));
    const r = running(), v = r ? viewOf(r.a) : null;
    const title = h('h2', { id: 'atkTitle', class: 'fv-title' }, r ? 'Attack on ' + r.p.name : 'Attack');
    const side = r ? roundsPanel(r) : null;
    m.classList.toggle('with-side', !!side);
    m.replaceChildren(
      h('header', { class: 'fv-head' }, title, h('div', { class: 'fv-actions' }, h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'Close', html: iconSvg('close', 18), onclick: close }))),
      h('div', { class: 'atk-body' }, h('div', { class: 'atk-main', 'data-scroll': r ? 'run' : 'pick' }, ...(r ? runView(r, v) : pickView()), pastView()), side));
    for (const e of $$('[data-scroll]', m)) if (tops.has(e.dataset.scroll)) e.scrollTop = tops.get(e.dataset.scroll);
    const again = key && $(key, m);
    if (again) again.focus({ preventScroll: true }); else if (had && !m.contains(document.activeElement)) m.focus({ preventScroll: true });
  }

  /* picking a building and its tasks */
  function pickView() {
    const no = blocked(), p = getProject(st.pid);
    const list = [...DB.projects].sort((a, b) => a.name.localeCompare(b.name));
    const buildings = h('div', { class: 'atk-col atk-buildings' }, h('h3', { class: 'atk-h' }, 'Building'),
      h('div', { class: 'atk-list', role: 'listbox', 'aria-label': 'Buildings', 'data-scroll': 'buildings' }, list.map(b => {
        const why = whyNot(b), on = p === b;
        return h('button', { class: 'atk-bld' + (on ? ' on' : '') + (why && why !== 'Checking its folder' ? ' off' : ''), type: 'button', role: 'option', 'aria-selected': String(on), 'data-key': 'b-' + b.id,
          onclick: () => { if (st.pid !== b.id) { st.pid = b.id; st.picked.clear(); } draw(); } },
          h('span', { class: 'atk-bld-name' }, b.name), why ? h('span', { class: 'atk-bld-why' }, why + '.') : null);
      })));
    return [no ? h('p', { class: 'atk-blocked', role: 'status' }, no + '.') : null,
      h('div', { class: 'atk-pick' }, buildings, p ? tasksCol(p, false) : h('div', { class: 'atk-col atk-tasks' }, h('h3', { class: 'atk-h' }, 'Tasks'), h('p', { class: 'note' }, 'Pick a building to see its unfinished tasks.'))),
      p ? footer(p, false) : null];
  }
  /* a building's open tasks to pick, each with Needs a round once picked; those in the attack already are left out */
  function tasksCol(p, adding) {
    const inIt = new Set(adding ? running().a.tasks.map(x => x.id) : []);
    const tasks = p.todos.filter(t => pickable(t) && !inIt.has(t.id));
    const msName = t => { const ms = p.milestones.find(x => x.id === t.milestoneId); return ms ? ms.name : ''; };
    const rows = tasks.map(t => {
      const on = st.picked.has(t.id), rs = t.round ? roundState(t) : null;
      const need = on && canNeedRound(t) ? h('button', { class: 'btn btn-small atk-need' + (needsRound(t) ? ' on' : ''), type: 'button', 'aria-pressed': String(needsRound(t)), 'data-key': 'n-' + t.id,
        title: needsRound(t) ? 'Claude writes its wizard round first, as Think does. Click to build it instead' : 'Claude builds it. Click so Claude writes its wizard round first, as Think does',
        onclick: () => { setNeedRound(t, !needsRound(t)); changed(p, { touch: false }); draw(); } },
        h('span', { class: 'hat hat-need', 'aria-hidden': 'true', html: hatSvg(12) }), 'Needs a round') : null;
      return h('li', { class: 'atk-task' + (on ? ' on' : '') },
        h('label', { class: 'atk-task-pick' }, h('input', { type: 'checkbox', checked: on, 'data-key': 'c-' + t.id,
          onchange: e => { if (e.target.checked) st.picked.add(t.id); else st.picked.delete(t.id); draw(); } }),
          h('span', { class: 'atk-task-text', dir: 'auto' }, t.text),
          h('span', { class: 'atk-task-ms' }, [msName(t), rs && !rs.done ? 'its round waits for your answers' : ''].filter(Boolean).join(', '))),
        need);
    });
    return h('div', { class: 'atk-col atk-tasks' }, h('h3', { class: 'atk-h' }, adding ? 'Add more of its tasks' : 'Tasks'),
      rows.length ? h('ul', { class: 'atk-task-list', 'data-scroll': 'tasks-' + p.id }, rows) : h('p', { class: 'note' }, adding ? 'Every unfinished task of it is in the attack.' : 'It has no unfinished task to attack, errands aside.'));
  }
  /* the folder, the agent, and Attack */
  function footer(p, adding) {
    const no = blocked() || (adding ? '' : running() ? 'An attack is running already' : whyNot(p)), n = st.picked.size;
    const folders = OpenInClaude.places(p).folders, f = adding ? running().a.folder : OpenInClaude.folderFor(p);
    const agent = T3.agentOf(p), effort = agent.provider ? T3.effortOf(p) : null;
    const folderLine = !adding && folders.length > 1
      ? h('label', { class: 'atk-line' }, h('b', null, 'Folder:'), ' ', h('select', { id: 'atkFolder', class: 'field atk-select', onchange: e => { OpenInClaude.keepFolder(p, e.target.value); askChecks(); draw(); } },
        folders.map(x => h('option', { value: x, selected: x === f }, x))))
      : h('p', { class: 'atk-line' }, h('b', null, 'Folder:'), ' ', h('span', { class: 'atk-path', dir: 'ltr' }, f || 'none'));
    const agentLine = adding ? null : h('div', { class: 'atk-line' }, h('b', null, 'T3 agent:'), ' ',
      h('select', { id: 'atkAgent', class: 'field atk-select', 'aria-label': 'T3 agent', onchange: e => { T3.keepAgent(p, e.target.value); draw(); } },
        T3.AGENTS.map(x => h('option', { value: x.id, selected: x.id === agent.id }, x.label))), ' ',
      h('select', { id: 'atkEffort', class: 'field atk-select', 'aria-label': 'Effort', disabled: !effort, title: effort ? 'The effort its threads start on' : "T3's default keeps the effort T3's settings give it",
        onchange: e => { T3.keepEffort(p, e.target.value); draw(); } },
        T3.EFFORTS.map(x => h('option', { value: x.id, selected: !!effort && x.id === effort.id }, effort ? x.label : "T3's setting"))));
    const why = no ? no + '.' : !n ? 'Pick the tasks to attack.' : '';
    return h('div', { class: 'atk-foot' }, folderLine, agentLine,
      h('div', { class: 'atk-go-row' },
        h('button', { id: 'atkGo', class: 'btn btn-accent atk-go', type: 'button', 'aria-disabled': String(!!why), 'aria-describedby': 'atkWhy',
          onclick: () => { if (!why) go(); } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('attack', 16, '#FFFFFF') }),
          adding ? (n ? 'Add ' + plural(n, 'task', 'tasks') : 'Add to the attack') : n ? 'Attack with ' + plural(n, 'task', 'tasks') : 'Attack'),
        h('p', { id: 'atkWhy', class: 'note atk-why', role: 'status' }, why)));
  }

  /* the running attack: a row per task, its merge thread, and more tasks to add */
  function runView(r, v) {
    const { p, a } = r, m = (v && v.merge) || {}, f = (v && v.finish) || {}, env = v && v.env;
    const rows = a.tasks.map(x => {
      const s = stateOf(p, x, v), vt = v && v.tasks.find(y => y.key === x.key);
      return h('li', { class: 'atk-row t-' + s.tone },
        h('span', { class: 'atk-dot', 'aria-hidden': 'true' }),
        h('span', { class: 'atk-row-text' }, h('span', { class: 'atk-row-title', dir: 'auto' }, x.title), h('span', { class: 'atk-branch', dir: 'ltr' }, x.branch)),
        h('span', { class: 'atk-state' }, s.word, s.why ? h('span', { class: 'atk-state-why' }, String(s.why)) : null),
        openIn(env, vt && vt.thread));
    });
    const since = 'Started ' + fmtStamp(a.at) + ', ' + took(Date.now() - a.at) + ' so far.';
    const into = v && v.base ? ' Merging into ' + v.base + ', one task at a time, in the order they finish.' : '';
    const fin = v && v.state === 'finishing' ? h('p', { class: 'atk-finish', role: 'status' },
      f.state === 'stuck' || f.state === 'asks' ? 'Finishing, waiting on you' + (f.why ? ': ' + f.why : '.') : f.state === 'stopped' ? 'Finishing stopped' + (f.why ? ': ' + f.why : '.')
        : 'Every task is merged: Claude runs the full tests, then pushes.', openIn(env, m.thread)) : null;
    const mergeLine = m.thread ? h('p', { class: 'atk-line atk-merge' }, h('b', null, 'Merge thread:'), ' ',
      m.state === 'merging' ? 'merging' : m.state === 'asks' || m.state === 'stuck' ? 'waiting on you' : m.state === 'stopped' ? 'stopped' : 'waiting for the next task', openIn(env, m.thread)) : null;
    const warn = blocked() ? h('p', { class: 'atk-blocked', role: 'status' }, blocked() + '.') : null;
    return [warn, h('p', { class: 'atk-since' }, since + into), h('ol', { class: 'atk-rows' }, rows), mergeLine, fin,
      v && v.state === 'finishing' ? null : h('div', { class: 'atk-add' }, tasksCol(p, true), footer(p, true))];
  }

  /* Unanswered wizard rounds (his description: "all rounds that needs answering will be on the side panel ... if you
     finish all the wizard rounds the side panel will close") */
  function roundsPanel(r) {
    const { p, a } = r;
    const rows = a.tasks.filter(x => !x.merged).map(x => taskOf(p, x)).filter(t => t && t.round && !t.done && !News.roundDone(t)).map(t => {
      const rs = roundState(t);
      return h('li', { class: 'atk-round' },
        h('span', { class: 'atk-round-head' }, hatEl(t, 14), h('span', { class: 'atk-round-title', dir: 'auto' }, t.round.title)),
        h('span', { class: 'atk-round-task', dir: 'auto' }, t.text),
        h('span', { class: 'atk-round-state' }, roundWords(rs)),
        h('span', { class: 'atk-round-acts' },
          h('button', { class: 'btn btn-small', type: 'button', 'data-key': 'w-' + t.id, title: rs.done ? 'Opens it in your wizard' : 'Answers it in your wizard',
            onclick: () => Rounds.wizard(p, t) }, h('span', { class: 'hat ' + (rs.done ? 'hat-done' : 'hat-open'), 'aria-hidden': 'true', html: hatSvg(12) }), rs.done ? 'Open in wizard' : 'Wizard it'),
          rs.answered ? h('button', { class: 'btn btn-small atk-done', type: 'button', 'data-key': 'd-' + t.id, title: 'Sends “done” to Claude in its T3 thread, so it goes on with your answers',
            onclick: () => { if (News.doneAnswering(p, t)) draw(); } }, 'Done Answering') : null));
    });
    if (!rows.length) return null;
    return h('aside', { class: 'atk-side', 'aria-label': 'Unanswered wizard rounds', 'data-scroll': 'side' }, h('h3', { class: 'atk-h' }, 'Unanswered wizard rounds'), h('ul', { class: 'atk-round-list' }, rows));
  }

  /* Past attacks (C1: in the Attack popup), newest first, every building's */
  function pastView() {
    const past = DB.projects.flatMap(p => recordsOf(p).filter(a => a.end).map(a => ({ p, a }))).sort((x, y) => y.a.at - x.a.at);
    if (!past.length) return null;
    return h('section', { class: 'atk-past', 'aria-label': 'Past attacks' }, h('h3', { class: 'atk-h' }, 'Past attacks'),
      h('ul', { class: 'atk-past-list' }, past.map(({ p, a }) => {
        const done = a.tasks.filter(x => x.merged), left = a.tasks.filter(x => !x.merged);
        return h('li', { class: 'atk-past-item' },
          h('p', { class: 'atk-past-head' }, h('b', null, p.name), ', ' + fmtStamp(a.at) + ', took ' + took(a.end - a.at) + '. '
            + plural(done.length, 'task', 'tasks') + ' finished' + (left.length ? ', ' + left.length + ' not' : '') + (done.length ? (a.pushed ? ', pushed.' : ', not pushed.') : '.')),
          h('ul', { class: 'atk-past-tasks' }, [...done.map(x => h('li', { class: 'atk-past-done', dir: 'auto' }, x.title + (x.version ? ', ' + x.version : ''))),
            ...left.map(x => h('li', { class: 'atk-past-left', dir: 'auto' }, x.title + ': not finished'))]));
      })));
  }

  /* The side bar's button (Attack System, Round 1, C2: at the side bar's top, after + New project and + Task) */
  function init() {
    const b = $('#btnAttack');
    if (!b) return;
    $('#attackIcon').innerHTML = iconSvg('attack', 16);
    b.addEventListener('click', () => open());
  }

  return { init, open, close, isOpen: () => !!back, fromWatch, running, runningOn,
    _test: { starting: () => starting.size, pick: (pid, ids) => { st.pid = pid; st.picked = new Set(ids); if (back) draw(); } } };
})();
