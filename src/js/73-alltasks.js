/* All tasks, the eighth of the task ideas (All tasks, Rounds 1 to 3): every open task in the city in one list. It opens
   from a button at the side bar's foot, from L, or from Due this week's "and N more" line (A1).
   Since 0.1.64 (SideBar Cleanup) it is a large panel docked on the left of the map, as the project view is, rather than
   in the side bar, which keeps its lists: the side bar is level 0, All tasks and the project view level 1.
   Reworked after he used it (All Tasks, Round 4, A1: "A place to finish tasks"):
   - One column of buildings, every open task under its building, dated or not: the day groups and No due date went
     (B1), and so did the two columns (his note: "Maybe all tasks shall be a full on[e]"). The red buildings first, then
     the yellow, then the rest, by name; in a building its pinned task, then those due soon, the latest first, then its
     own order, so its first 3 are what its status card shows; 3 each and Show all (B1: kept).
   - A building is picked from a dropdown, in place of the tiles (B1, his note: "You pick a building from a drop
     down."), each with its picture, its name and its count; pointing at one lights it on the map.
   - A task opens beside the list, which stays in view and keeps its place; Enter in its panel steps inside the building
     (C1: Now). Closing it puts the focus back on its row (the UX inspection's F9.4).
   - A task Claude Code works on wears Claude's mark on its row, as the building's bubble shows it: the spark while it
     works, ? while it waits, a cross on an error, and a tick with Tick it once it hands the task back (C1: Now).
   - The words field narrows it by a task's title or description, its project's name or its milestone's (D1).
   - The shift chips show one shift across the city, or the tasks with none, which a click on a shift tags (L1, sort);
     a shift's own mark on a row opens the same pick, to change it (F9.5).
   - The starred task comes first (B2). A row says its milestone (B1); pointing at it lights its building on the map
     (D1); the square ticks it, the text opens it, the arrow keys move between rows, Enter opens one and Space ticks it.
   It opens on everything each time: opening on the last shift picked was left out (L1). */
const AllTasks = (() => {
  const FIRST = 3;                                              // tasks a building shows before Show all (C3)
  let shift = '';                                               // '' every shift, 'none' the untagged, else a shift
  let building = '';                                            // a project's id, or '' for every building
  let words = '';
  let picking = false;                                          // the building dropdown open
  const unfolded = new Set();                                   // buildings showing all their tasks
  const ticking = new Map();                                    // a ticked row stays a moment, struck through
  const was = new Map();                                        // a ticked repeat's state, for unticking it
  const heldDue = new Map();                                    // a ticked row keeps its old date while it stays, so it stays put
  const heldMark = new Map();                                   // and its star and pin, which the tick clears

  const isOpen = () => !!$('#allTasks') && !$('#allTasks').hidden;
  const narrow = narrowScreen;
  /* Opening it brings it to the front: the project view and a leader's editor over it close. On a narrow window the
     drawer closes, as the panel covers the map. */
  function open() {
    shift = ''; building = ''; words = ''; picking = false; unfolded.clear();
    if (typeof Leaders !== 'undefined') Leaders.closeEditor(false);
    if (FullView.isOpen()) FullView.close();
    FullView.closeBeside();
    if (typeof Attack !== 'undefined') Attack.close(false);    // the Attack panel shares level 1
    Menu.closeDrawer();
    $('#allTasks').hidden = false;
    $('#btnOpenAllTasks').setAttribute('aria-expanded', 'true');
    $('#allTasks').scrollTop = 0;
    $('#atFind').value = '';
    render();
    $('#allTasks').focus({ preventScroll: true });            // not the field, so L closes it again; the down arrow goes to the rows
  }
  function close(refocus = true) {
    if (!isOpen()) return false;
    FullView.closeBeside();                                     // a task's panel beside it closes first, keeping what was typed
    $('#allTasks').hidden = true;
    $('#btnOpenAllTasks').setAttribute('aria-expanded', 'false');
    picking = false;
    MapView.light(null);
    if (refocus) (narrow() && !$('#menu').classList.contains('open') ? $('#menuToggle') : $('#btnOpenAllTasks')).focus({ preventScroll: true });
    return true;
  }
  /* Shown: open, and not under the project view or a leader's editor. A task stepped inside covers it with the project
     view; L then brings it back to the front rather than closing it unseen. */
  const shown = () => isOpen() && !FullView.isOpen() && !(typeof Leaders !== 'undefined' && Leaders.editorOpen());
  const toggle = () => { if (shown()) close(); else open(); };

  /* ---------- what the list holds ---------- */
  const msOf = (p, t) => p.milestones.find(m => m.id === t.milestoneId) || null;
  const fitsShift = (t, s = shift) => !s || (s === 'none' ? !t.shift : t.shift === s);
  const fitsWords = (p, t, key) => !key || norm([t.text, t.description || '', p.name, (msOf(p, t) || {}).name || ''].join(' \n ')).includes(key);
  /* Every open task that fits the words, with a ticked one held for its moment. */
  function pool(now) {
    const key = norm(words.trim()), out = [];
    for (const p of DB.projects) for (const t of p.todos)
      if ((isOpenTask(t, now) || ticking.has(t.id)) && fitsWords(p, t, key)) {
        const m = heldMark.get(t.id);
        out.push({ p, t, due: heldDue.has(t.id) ? heldDue.get(t.id) : t.due, star: m ? m.star : p.star === t.id, pin: m ? m.pin : p.pin === t.id });
      }
    return out;
  }
  /* The buildings, the red first, then the yellow, then the rest, by name (Round 4: the city's own order for what needs
     work, as the status brief has it); in each its pinned task, then those due soon or late, the latest first, then its
     own order: what its status card puts first comes first here. */
  const COLOR_RANK = { red: 0, yellow: 1 };
  function groupsFor(list, now) {
    const star = list.find(x => x.star) || null;               // a ticked star stays in its card for its moment too
    const rest = list.filter(x => x !== star);
    const projects = [...new Set(rest.map(x => x.p))];
    const rank = new Map(projects.map(p => [p.id, COLOR_RANK[urgencyOf(p, now).color] ?? 2]));
    projects.sort((a, b) => rank.get(a.id) - rank.get(b.id) || a.name.localeCompare(b.name));
    const buildings = projects.map(p => {
      const seq = new Map(groupsOf(p).flatMap(g => g.todos).map((t, i) => [t.id, i]));
      const key = x => {
        if (x.pin) return [0, 0];
        const d = dueInfo({ due: x.due }, now);
        return d && d.diff <= DUE_SOON_DAYS ? [1, d.diff] : [2, 0];
      };
      const rows = rest.filter(x => x.p === p).map(x => ({ x, k: key(x), i: seq.get(x.t.id) ?? 0 }))
        .sort((a, b) => a.k[0] - b.k[0] || a.k[1] - b.k[1] || a.i - b.i).map(r => r.x);
      return { p, rows };
    });
    return { star, buildings };
  }

  /* ---------- drawing ---------- */
  /* Redraws the list, keeping the focus on the control that had it, or the one now in its place. */
  let lastSig = '';
  function render(force = true) {
    if (!isOpen()) return;
    const now = Date.now();
    const all = pool(now);
    if (building && !getProject(building)) building = '';
    /* A change elsewhere in the city redraws it only when something it shows changed, so a row under the pointer
       stays put, and its buttons with it. */
    const cw = x => { const s = typeof ClaudeWork !== 'undefined' ? ClaudeWork.onTask(x.p, x.t) : null; return s ? s.state + (s.wait || '') + s.since : ''; };
    const sig = JSON.stringify([ymd(now), shift, building, words, picking, [...unfolded], FullView.besideTask(), all.map(x => [x.t.id, x.t.text, x.due, x.t.shift || '',
      !!x.t.repeat, ticking.has(x.t.id), x.pin, x.star, (msOf(x.p, x.t) || {}).name || '', x.t.round ? roundStateText(roundState(x.t)) : '', needsRound(x.t), needsMock(x.t),
      x.t.threads ? T3.openTitle(x.p, x.t) : '', cw(x), leftWork(x.t) ? leftWords(x.t) : '']),                            // its T3 thread (0.1.90), and Claude at work on it (Round 4)
      DB.projects.map(p => [p.id, p.name, p.generic, p.art.has, p.flip, urgencyOf(p, now).color || '']), T3.look()]);   // and how a task Claude works on moves (0.2.9)
    if (!force && sig === lastSig) return;
    lastSig = sig;
    const a = document.activeElement, key = a && $('#allTasks').contains(a) && a.id !== 'atFind' ? a.dataset.k : null;
    const place = key ? $$('#allTasks [data-k]').indexOf(a) : -1, top = $('#allTasks').scrollTop;
    const list = all.filter(x => fitsShift(x.t) && (!building || x.p.id === building));
    summary(list, now);
    chips(all.filter(x => !building || x.p.id === building));
    buildingPick(all.filter(x => fitsShift(x.t)));
    $('#atList').replaceChildren(...body(list, now));
    $('#allTasks').scrollTop = top;
    if (key) {
      const els = $$('#allTasks [data-k]'), b = $(`#allTasks [data-k="${CSS.escape(key)}"]`) || els[Math.min(place, els.length - 1)];
      if (b) b.focus({ preventScroll: true });
    }
  }
  function refresh() { if (isOpen()) render(false); }
  /* "34 open, 2 overdue, 5 due this week", for what the list shows (D1). */
  function summary(list, now) {
    const ws = weekStartOf(now), end = addDays(ws, 7);
    const open = list.filter(x => !ticking.has(x.t.id)), dated = open.filter(x => x.due && parseYmd(x.due) != null);
    const late = dated.filter(x => daysBetween(now, parseYmd(x.due)) < 0).length;
    const week = dated.filter(x => daysBetween(now, parseYmd(x.due)) >= 0 && parseYmd(x.due) < end).length;
    $('#atSum').replaceChildren(h('b', null, String(open.length)), ' open, ', h('b', { class: late ? 'late' : null }, String(late)), ' overdue, ',
      h('b', null, String(week)), ' due this week');
  }
  function chips(list) {
    const n = s => list.filter(x => !ticking.has(x.t.id) && fitsShift(x.t, s)).length, none = n('none');
    const chip = (s, label, count) => h('button', { class: 'at-chip' + (s === 'none' ? '' : ' shift-' + s), type: 'button', 'data-k': 'shift-' + s, 'data-shift': s,
      'aria-pressed': String(shift === s), title: shift === s ? 'Showing ' + label.toLowerCase() + '. Click to show every shift' : s === 'none' ? 'The tasks with no shift yet, to sort' : SHIFT_HINTS[s],
      onclick: () => { shift = shift === s ? '' : s; render(); } }, iconEl(s === 'none' ? 'shiftNone' : SHIFT_ICON[s], 12), label, h('span', { class: 'n' }, String(count)));
    $('#atShifts').replaceChildren(...SHIFTS.map(([s, name]) => chip(s, name, n(s))), ...(none || shift === 'none' ? [chip('none', 'No shift', none)] : []));
  }
  /* The building, picked from a dropdown in place of the tiles (Round 4, B1: "You pick a building from a drop down."):
     a button saying the building picked, or All buildings, with its count; opened, All buildings, then each building
     with open tasks, by name, with its picture and count, counting the shift picked. The arrow keys move in it, Enter or
     a click picks, Esc or a click elsewhere closes it. Pointing at a building lights it on the map (D1). The names say
     what the tiles' pictures did not (the UX inspection's F9.3: "many look alike"). */
  function buildingPick(list) {
    const count = new Map();
    for (const x of list) if (!ticking.has(x.t.id)) count.set(x.p.id, (count.get(x.p.id) || 0) + 1);
    const total = [...count.values()].reduce((a, b) => a + b, 0);
    const projects = DB.projects.filter(p => count.get(p.id) || p.id === building).sort((a, b) => a.name.localeCompare(b.name));
    const cur = building ? getProject(building) : null;
    const pic = p => p ? h('span', { class: 'at-pic', 'aria-hidden': 'true' }, MapView.thumb(p)) : h('span', { class: 'at-pic all', 'aria-hidden': 'true', html: iconSvg('task', 14) });
    const lit = p => (p ? { onpointerenter: () => MapView.light(p.id), onpointerleave: () => MapView.light(null), onfocus: () => MapView.light(p.id), onblur: () => MapView.light(null) } : {});
    const btn = h('button', { id: 'atBldBtn', class: 'btn set-dd at-dd', type: 'button', 'data-k': 'bld', 'aria-haspopup': 'listbox', 'aria-expanded': String(picking), 'aria-controls': 'atBldList',
      'aria-label': 'Building: ' + (cur ? cur.name : 'all buildings') + ', ' + plural(cur ? count.get(cur.id) || 0 : total, 'task', 'tasks'),
      title: cur ? 'Showing ' + cur.name + '. Pick another building, or All buildings' : 'Show one building’s tasks', onclick: () => setPicking(!picking) },
      pic(cur), h('span', { class: 'set-dd-label', dir: 'auto' }, cur ? cur.name : 'All buildings'),
      h('span', { class: 'n' }, String(cur ? count.get(cur.id) || 0 : total)), h('span', { class: 'set-dd-caret', 'aria-hidden': 'true' }, '▾'));
    const opt = (p, n) => {
      const on = building === (p ? p.id : '');
      return h('button', { class: 'btn set-choice at-opt', type: 'button', role: 'option', 'data-k': 'bld-' + (p ? p.id : 'all'), 'data-p': p ? p.id : '',
        'aria-selected': String(on), 'aria-pressed': String(on), 'aria-label': (p ? p.name : 'All buildings') + ', ' + plural(n, 'task', 'tasks'),
        onclick: () => { building = p ? p.id : ''; picking = false; MapView.light(null); render(); const b = $('#atBldBtn'); if (b) b.focus({ preventScroll: true }); }, ...lit(p) },
        pic(p), h('span', { class: 'at-opt-nm', dir: 'auto' }, p ? p.name : 'All buildings'), h('span', { class: 'n' }, String(n)));
    };
    const box = h('div', { id: 'atBldList', class: 'set-dd-list at-dd-list', role: 'listbox', 'aria-label': 'Buildings', hidden: !picking },
      opt(null, total), ...projects.map(p => opt(p, count.get(p.id) || 0)));
    box.addEventListener('keydown', e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setPicking(false, true); } });
    arrowKeys(box, '.at-opt');
    $('#atBld').replaceChildren(btn, box);
  }
  function setPicking(on, refocus = true) {
    picking = on;
    const b = $('#atBldBtn'), box = $('#atBldList');
    if (!b || !box) return;
    box.hidden = !on; b.setAttribute('aria-expanded', String(on));
    if (on) { const c = $('.at-opt[aria-selected="true"]', box) || $('.at-opt', box); if (c) { c.focus({ preventScroll: true }); c.scrollIntoView({ block: 'nearest' }); } }
    else { MapView.light(null); if (refocus) b.focus({ preventScroll: true }); }
  }
  function body(list, now) {
    if (!list.length) {
      const any = DB.projects.some(p => p.todos.some(t => isOpenTask(t, now)));
      return [h('p', { class: 'fv-empty at-empty' }, any ? 'No task fits.' : 'No open tasks in the city.'),
        any ? h('button', { class: 'btn btn-quiet btn-small', type: 'button', 'data-k': 'clear', onclick: () => { shift = ''; building = ''; words = ''; $('#atFind').value = ''; render(); } }, 'Show every task') : null].filter(Boolean);
    }
    /* One column (Round 4): the starred task, then every building with its tasks. */
    const G = groupsFor(list, now), out = [];
    if (G.star) out.push(h('section', { class: 'at-star', 'aria-label': 'Starred' }, h('h3', { class: 'at-gh' }, iconEl('star', 12), 'Starred'),
      h('ul', { class: 'at-rows' }, row(G.star, { proj: true }, now))));
    const whole = !!building || !!words.trim();                   // one building picked, or words typed: everything shows
    for (const { p, rows } of G.buildings) {
      const all = whole || unfolded.has(p.id), shown = all ? rows : rows.slice(0, FIRST);
      out.push(h('section', { class: 'at-group at-bld', 'data-p': p.id },
        h('h3', { class: 'at-gh' }, h('span', { class: 'at-gt', 'aria-hidden': 'true' }, MapView.thumb(p)), h('span', { class: 'at-nm', dir: 'auto' }, p.name), h('span', { class: 'n' }, String(rows.length))),
        h('ul', { class: 'at-rows' }, shown.map(x => row(x, { proj: false }, now))),
        rows.length > shown.length ? h('button', { class: 'at-more', type: 'button', 'data-k': 'more-' + p.id, onclick: () => showAll(p, rows[shown.length]) }, 'Show all ' + rows.length) : null));
    }
    return out;
  }
  /* Show all opens the rest in place, the focus on the first of them, where the button was. */
  function showAll(p, next) {
    unfolded.add(p.id); render();
    const b = next && $(`#atList [data-k="${CSS.escape('task-' + next.t.id)}"]`); if (b) b.focus({ preventScroll: true });
  }
  /* A row: the square, the task (with its repeat sign), then Claude at work on it, its round's hat and its T3 mark, its
     shift's full mark, or the hollow mark that gives it one (Shifts UX), its date and its milestone; the pin and Open in
     Claude, the Claude icon (0.1.64; Copy task until then), while it is pointed at. */
  function row({ p, t, due: on }, { proj }, now) {
    const held = ticking.has(t.id), ms = msOf(p, t), d = dueInfo({ due: on }, now);
    const day = d && (proj ? dueWords(on, now) : d.diff === 0 ? 'Today' : d.diff === 1 ? 'Tomorrow' : weekdayOf(on) + ' ' + fmtDate(parseYmd(on)));
    const due = !d ? null : d.tone === 'late' ? h('span', { class: 'due late' }, '! ' + d.text) : h('span', { class: 'due ' + (d.tone || '') }, day);
    const where = proj ? p.name + (ms ? ' · ' + ms.name : '') : ms ? ms.name : '';
    const mark = shift && shift !== 'none' ? null : held ? shiftTag(t, '', true) : shiftButton(p, t);
    const meta = h('span', { class: 'at-meta' }, held ? null : claudeMark(p, t), held ? null : Rounds.hatButton(p, t, 'at-round'), held ? null : mockMark(t), held ? null : T3.rowButton(p, t, 'at-t3'),
      mark, due, held ? null : leftMark(t), where ? h('span', { class: 'at-where', dir: 'auto' }, where) : null);
    const open = FullView.besideTask() === t.id;
    const li = h('li', { class: 'at-row' + (held ? ' ticked' : '') + (open ? ' on' : ''), 'data-id': t.id, 'data-p': p.id,
      onpointerenter: () => MapView.light(p.id), onpointerleave: () => MapView.light(null) });
    li.addEventListener('focusin', () => MapView.light(p.id));
    li.addEventListener('focusout', e => { if (!li.contains(e.relatedTarget)) MapView.light(null); });
    const kids = [
      h('input', { type: 'checkbox', class: 'cb', checked: held, 'data-k': 'cb-' + t.id, 'aria-label': 'Done: ' + t.text, onchange: e => tick(p, t, e.target.checked) }),
      h('span', { class: 'at-body' },
        h('button', { class: 'at-task', type: 'button', dir: 'auto', 'data-k': 'task-' + t.id, title: open ? 'Open beside the list' : 'Open this task beside the list',
          ...(open ? { 'aria-current': 'true' } : {}), onclick: () => openTask(p, t) },
          t.text, t.repeat ? h('span', { class: 'repeat-mark', title: 'Repeats: ' + repeatText(t.repeat), 'aria-label': 'Repeats: ' + repeatText(t.repeat), html: iconSvg('repeat', 12) }) : null),
        meta)];
    if (!held) {
      const oc = OpenInClaude.button({ icon: true, cls: 'at-claude', ...OpenInClaude.forTask(p, t) });
      oc.dataset.k = 'oc-' + t.id;
      kids.push(...markButtons(p, t, 'at-mark'), oc);
    }
    li.append(...kids);
    if (!held) T3.dressRow(li, p, t);                 // moving while Claude works on it in T3 (0.2.9)
    return li;
  }
  /* A row's shift: its full mark, which opens the three-part pick on it to change it, the one it has filled (the UX
     inspection's F9.5: "A shift given by mistake cannot be changed from the list"); or the hollow mark, to give one. */
  function shiftButton(p, t) {
    if (!t.shift) {
      const b = shiftHollow(p, t, s => tag(p, t, s));
      if (b) b.dataset.k = 'hollow-' + t.id;
      return b;
    }
    const name = shiftName(t.shift);
    return h('button', { class: 'shift-mark full shift-' + t.shift, type: 'button', 'data-k': 'mark-' + t.id, 'data-task': t.id, 'aria-haspopup': 'dialog', 'aria-expanded': 'false',
      'aria-label': 'Shift: ' + name + '. Change it: ' + t.text, title: 'Shift: ' + name + '. Click to change it',
      onclick: e => { e.stopPropagation(); ShiftPick.toggle(e.currentTarget, s => retag(p, t, s), t.shift); } }, iconEl(SHIFT_ICON[t.shift], 12), name);
  }
  /* Claude at work on a task (Round 4, C1, "Claude at work on its row": Now), as the building's bubble shows it: the
     spark while it works, ? while it waits for you, a cross once it stopped on an error, and a tick with Tick it once it
     handed the task back. */
  const CW = { working: ['claude', 'Claude is working on it'], waiting: ['help', 'Claude is waiting for you on it'],
    failed: ['close', 'Claude stopped on an error while working on it'], done: ['tick', 'Claude handed it back to you'] };
  function claudeMark(p, t) {
    const s = typeof ClaudeWork !== 'undefined' ? ClaudeWork.onTask(p, t) : null;
    if (!s || !CW[s.state]) return null;
    const said = s.state === 'waiting' && s.wait === 'approval' ? 'Claude needs your OK on it' : CW[s.state][1];
    const words = said + '. ' + (s.state === 'working' ? 'Started ' + relAgo(s.since) : s.state === 'waiting' ? 'Since ' + relAgo(s.at) : relAgo(s.at)[0].toUpperCase() + relAgo(s.at).slice(1)) + '.';
    const mark = h('span', { class: 'at-cw ' + s.state, role: 'img', 'aria-label': words, title: words, html: iconSvg(CW[s.state][0], 12, 'currentColor') });
    if (s.state !== 'done') return mark;
    return h('span', { class: 'at-cw-done' }, mark, h('button', { class: 'btn btn-small at-tickit', type: 'button', 'data-k': 'tickit-' + t.id, title: 'Tick off ' + t.text,
      onclick: () => tickIt(p, t) }, 'Tick it'));
  }
  /* A task opens beside the list, the list staying in view (Round 4, C1); Enter in its panel steps inside. */
  function openTask(p, t) { Menu.closeDrawer(); FullView.openBeside(p.id, t.id); }
  /* A tick plays as in the status card: the line stays struck through for a moment, then goes; a repeat moves on,
     with its toast. Its particles burst through tickTask, as for a tick anywhere. A task whose panel is open beside the
     list closes it first, keeping what was typed, so its tick is written once. */
  function tick(p, t, checked) {
    if (checked && FullView.besideTask() === t.id) FullView.closeBeside();
    clearTimeout(ticking.get(t.id)); ticking.delete(t.id);
    if (checked) {
      heldDue.set(t.id, t.due); heldMark.set(t.id, { star: p.star === t.id, pin: p.pin === t.id });
      const w = tickTask(p, t); if (t.repeat) { was.set(t.id, w); repeatToast(p, t, w); }
      ticking.set(t.id, setTimeout(() => { ticking.delete(t.id); heldDue.delete(t.id); heldMark.delete(t.id); was.delete(t.id); render(); }, reducedMotion() ? 0 : 750));
    } else { untickTask(p, t, was.get(t.id)); was.delete(t.id); heldDue.delete(t.id); heldMark.delete(t.id); }
    changed(p);
    if (FullView.live()) FullView.render();
    if (lostFocus($('#allTasks'))) { const b = $(`#atList [data-k="${CSS.escape('cb-' + t.id)}"]`); if (b) b.focus({ preventScroll: true }); }
  }
  /* Tick it, on a task Claude handed back: the row's tick, said by its building's leader, as the status card's was. */
  function tickIt(p, t) {
    tick(p, t, true);
    const idea = Reviews.tickSaid(p, t);                       // one a review suggested is ticked off by who suggested it
    if (!t.repeat) toast(idea ? idea.text : 'Ticked off: ' + t.text + '.', '', null, { lead: idea ? idea.lead : typeof Leaders !== 'undefined' ? Leaders.toastLead(p) : null });
    const b = $(`#atList [data-k="${CSS.escape('cb-' + t.id)}"]`); if (b) b.focus({ preventScroll: true });
  }
  /* Sorting: a shift picked from a row's hollow mark tags the task, and the focus goes on to the next row still to sort. */
  function tag(p, t, s) {
    const rows = $$('#atList .at-row'), i = rows.findIndex(r => r.dataset.id === t.id);
    const next = rows.slice(i + 1).find(r => $('.shift-mark.none', r));
    setShift(p, t, s);                                           // redraws the list through the side bar's refresh
    if (FullView.live()) FullView.render();
    const b = (next && $(`[data-k="${CSS.escape('task-' + next.dataset.id)}"]`, $('#atList'))) || $(`[data-k="${CSS.escape('task-' + t.id)}"]`, $('#atList'));
    if (b) b.focus({ preventScroll: true });
  }
  /* A shift changed from its full mark (F9.5): the one it had takes it off, as in the task panel; the focus stays on
     the row's mark, or the hollow mark in its place. */
  function retag(p, t, s) {
    setShift(p, t, s === t.shift ? '' : s);
    render();
    if (FullView.live()) FullView.render();
    const b = $(`#atList [data-k="${CSS.escape('mark-' + t.id)}"]`) || $(`#atList [data-k="${CSS.escape('hollow-' + t.id)}"]`) || $(`#atList [data-k="${CSS.escape('task-' + t.id)}"]`);
    if (b) b.focus({ preventScroll: true });
  }

  /* ---------- keys: the arrows move between rows, Enter opens one (a button's own), Space ticks it ---------- */
  function onKey(e) {
    if (e.key === 'Escape' && picking) { e.preventDefault(); e.stopPropagation(); setPicking(false, true); return; }
    if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && e.target.id === 'atBldBtn') { e.preventDefault(); e.stopPropagation(); if (!picking) setPicking(true); return; }
    const tasks = $$('#atList .at-task'), at = e.target.closest && e.target.closest('.at-task');
    if (e.key === 'ArrowDown' && (e.target.id === 'atFind' || e.target.id === 'allTasks') && tasks.length) { e.preventDefault(); e.stopPropagation(); tasks[0].focus(); return; }
    if (!at) return;
    const i = tasks.indexOf(at);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); e.stopPropagation();       // the map's arrow keys would move it too
      const j = i + (e.key === 'ArrowDown' ? 1 : -1);
      if (j >= 0 && j < tasks.length) tasks[j].focus();
      else if (j < 0) $('#atFind').focus();
    } else if (e.key === ' ') {
      e.preventDefault(); e.stopPropagation();
      const li = at.closest('.at-row'), cb = li && $('.cb', li);
      if (cb && !cb.checked) { cb.checked = true; cb.dispatchEvent(new Event('change')); }
    }
  }

  function init() {
    $('#atClose').innerHTML = iconSvg('close', 18);
    $('#sbTaskIcon').innerHTML = iconSvg('task', 16);
    $('#sbTaskIcon').style.display = 'inline-flex';
    $('#atClose').addEventListener('click', () => close());
    $('#btnOpenAllTasks').setAttribute('aria-expanded', 'false');
    $('#btnOpenAllTasks').addEventListener('click', () => toggle());     // it opens All tasks, brings it to the front, or closes it
    const typed = debounce(() => render(), 120);
    $('#atFind').addEventListener('input', e => { words = e.target.value; typed(); });
    $('#allTasks').addEventListener('keydown', onKey);
    /* a click elsewhere closes the building dropdown */
    document.addEventListener('pointerdown', e => { if (picking && !(e.target.closest && e.target.closest('#atBld'))) setPicking(false, false); }, true);
    /* L opens and closes the list, unless you are typing or a dialog is open, as R does Reports. */
    window.addEventListener('keydown', e => {
      if (e.code !== 'KeyL' || e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
      const t = e.target;
      if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
      if (Confirm.isOpen() || Panel.isOpen()) return;
      e.preventDefault();
      toggle();
    });
  }
  return { init, open, close, toggle, isOpen, shown, refresh, render, _state: () => ({ shift, building, words, picking }), _groupsFor: groupsFor };   // the last two for the tests
})();
