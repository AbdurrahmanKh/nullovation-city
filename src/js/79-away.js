/* ---------- While you were away (The Secretary, Round 1, D1: "One bubble, then the list") ----------
   His words for it in the brainstorm: "what is finished in my back, where to pick things from". Back in the city after two
   hours or more, one bubble from your secretary opens in place of all the others, and Show me opens the list in the side
   panel (79-secretary.js); the leaders' own messages wait in News. With nothing to say there is no bubble and no list.
   - Away is a time with no hand on the city: no key, no click, no move of the mouse in it, in any of its windows. The
     last one is kept in this browser (lastHere), so a closed city counts too.
   - The list, always in this order: where to pick up (what asks you something, the rounds that came, and the last thing
     you asked for that nobody is on), what is finished, a row per building, and what to keep an eye on, due or late.
     "I should be able to click the tasks to view them": every task, round and conversation in it opens.
   - What it holds is what came while you were away, kept as it was found; where each stands now is read as it is drawn, so
     a row you acted on, here or anywhere, says so. What to keep an eye on is read as it is drawn too.
   - It stays among her conversations for the day. Later leaves the count on her button; so do Quiet, and half an hour at
     something with no break in it.
   No mail in it, for now (E2). */
const Away = (() => {
  const KEY = 'nullovation-city:lastHere', GONE = 2 * 3600e3, LOOK = 12e3, GIVE_UP = 30 * 60e3, ASKED = 3 * DAY, BLUE = '#8FD0F7';
  const stored = () => { try { return Number(localStorage.getItem(KEY)) || 0; } catch (e) { return 0; } };
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  let here = stored(), wrote = 0, cur = null, pumpT = 0;     // cur: you are just back: { from, to, stage, id }
  let told = null;                                           // the city has opened, its news with it (90-boot.js): before that nobody knows what came

  /* ---------- here, or away ---------- */
  function mark(now, at_once = false) {
    here = now;
    if (!at_once && now - wrote < 60e3) return;
    wrote = now;
    try { localStorage.setItem(KEY, String(now)); } catch (e) { /* this window only */ }
  }
  /* A hand on the city: the first after two hours with none is you coming back. */
  function beat() {
    const now = Date.now();
    if (cur && cur.stage === 'due') { mark(now); look(); return; }
    if (now - here < 5000 && now >= here) return;
    const last = Math.max(here, stored());                   // another window of the city may have seen you since
    if (!cur && last && now - last >= GONE) { cur = { from: last, to: now, stage: 'due' }; mark(now, true); look(); } else mark(now);
  }
  let sx = null, sy = null;
  const moved = e => { const still = e.screenX === sx && e.screenY === sy, first = sx === null; sx = e.screenX; sy = e.screenY; if (!still && !first) beat(); };      // the page moving under a pointer at rest is no hand
  for (const k of ['pointerdown', 'keydown', 'wheel']) document.addEventListener(k, beat, { capture: true, passive: true });
  document.addEventListener('pointermove', moved, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) beat(); else if (here) mark(here, true); });
  window.addEventListener('pagehide', () => { if (here && here > stored()) mark(here, true); });
  if (here && Date.now() - here >= GONE) cur = { from: here, to: Date.now(), stage: 'due' };      // before anything opens by itself

  /* While she has your coming back to tell, no other bubble opens by itself (55-hold.js). */
  const holds = () => !!cur && Secretary.can() && !Hold.quiet() && Date.now() - cur.to < GIVE_UP;
  function end() { clearTimeout(pumpT); cur = null; Secretary.paint(); News.pump(); }

  /* First what came meanwhile: the news started, as the city opens, then the shared copy, Claude's updates and the
     watcher's word; twelve seconds at most. */
  async function look() {
    const x = cur;
    if (!told || !x || x.stage !== 'due') return;
    x.stage = 'looking';
    if (!Secretary.can()) { end(); return; }
    const by = Date.now() + LOOK, most = p => Promise.race([p, sleep(Math.max(500, by - Date.now()))]);
    try {
      await most(told);
      while (Sync.mayHold(x.to) && Date.now() < by) await sleep(120);
      await most((async () => { await ClaudeWork.pollNow(); await T3.readWatch(); })());
    } catch (e) { /* what the city has is enough */ }
    if (cur !== x) return;
    const got = Secretary.can() ? find(x.from, x.to) : null;
    if (!got) { end(); return; }
    Secretary.putOwn(got);
    x.id = got.id; x.stage = 'ready';
    Chat.refresh();
    pump();
  }

  /* ---------- what came while you were away ---------- */
  const taskOf = r => { const p = getProject(r.pid); return p ? p.todos.find(t => t.id === r.tid) || null : null; };
  /* Finished: merged by an attack, or Claude says it is done. Only what is not ticked yet, since a tick is yours. */
  function finished(p, from) {
    const got = new Map(), put = (t, at, how) => { if (t && !t.archived && !T3.isTicked(t) && at > from && !got.has(t.id)) got.set(t.id, { tid: t.id, at, how }); };
    for (const a of p.attacks || []) if (!a.thrown && !(a.one && !a.kept)) for (const x of a.tasks || []) if (x.merged) put(p.todos.find(t => t.id === x.id), x.merged, 'merged');
    for (const e of ClaudeInbox.pendingFor(p)) for (const i of ClaudeInbox.askIdx(e)) if (e.changes[i].do === 'done') put(ClaudeInbox.taskNamed(p, e.changes[i]), e.written || e.at, 'said');
    return [...got.values()].sort((a, b) => a.at - b.at);
  }
  function find(from, to) {
    const asks = [], rounds = [], done = [], back = [];
    for (const p of DB.projects) {
      const ts = finished(p, from), has = new Set(ts.map(x => x.tid)), came = [];
      if (ts.length) done.push({ pid: p.id, ts });
      for (const t of p.todos) if (t.round && (t.round.at || 0) > from && !t.archived && !T3.isTicked(t) && !News.roundDone(t) && !News.isAside(t) && !roundState(t).done) rounds.push({ k: 'round', pid: p.id, tid: t.id, title: t.round.title, at: t.round.at });
      for (const c of Chat.rows(p.id)) {
        if (c.at <= from || c.news || c.talk0 || c.alone) continue;
        const r = { pid: p.id, key: c.key, th: c.th ? { id: c.th.id, env: c.th.env || '', title: c.th.title || '' } : null, tid: c.task ? c.task.id : '', name: c.name, at: c.at };
        if (Chat.needs(c)) asks.push({ k: 'conv', ...r });
        else if (c.kind === 'news' && c.grp !== 'atk' && !c.halted && (c.task || c.talk) && !(c.task && (has.has(c.task.id) || T3.isTicked(c.task)))) came.push(r);
      }
      if (came.length) back.push({ pid: p.id, cs: came.sort((a, b) => a.at - b.at) });
    }
    if (!asks.length && !rounds.length && !done.length && !back.length) return null;
    const l = lastAsked(), newest = (a, b) => b.at - a.at, last = xs => xs[xs.length - 1].at;
    done.sort((a, b) => b.ts.length - a.ts.length || last(b.ts) - last(a.ts));      // the building with the most first
    const need = [...asks.sort(newest), ...rounds.sort(newest), ...(l ? [{ k: 'asked', pid: l.p.id, tid: l.t.id }] : [])];
    return { id: uid('aw'), k: 'away', at: to, seen: 0, from, to, need, done, back, say: sayOf(from, to, done.reduce((n, x) => n + x.ts.length, 0), back.reduce((n, x) => n + x.cs.length, 0), rounds.length, asks.length) };
  }
  /* The last thing you asked a Claude for that became a task, and nobody is on it: of the last three days, and not one of a
     list Claude wrote in one go. */
  function lastAsked() {
    const all = DB.projects.flatMap(p => openTasks(p).map(t => ({ p, t, th: T3.originOf(t) })).filter(x => x.th && x.th.at)), n = new Map();
    for (const x of all) n.set(x.th.id, (n.get(x.th.id) || 0) + 1);
    return all.filter(({ p, t, th }) => Date.now() - th.at < ASKED && n.get(th.id) < 3 && t.shift !== 'errand' && !T3.latest(t) && !Attack.has(t) && !Commands.sent(t) && !(t.round && !News.roundDone(t))).sort((a, b) => b.th.at - a.th.at)[0] || null;
  }

  /* ---------- its words ---------- */
  const long = ms => { const hr = Math.round(ms / 3600e3), d = Math.round(hr / 24); return hr < 24 ? plural(hr, 'hour', 'hours').replace(/^\d+/, countWord(hr)) : d === 1 ? 'a day' : countWord(d) + ' days'; };
  function sayOf(from, to, done, back, rounds, asks) {
    const some = (n, one, many) => (n ? [countWord(n) + ' ' + (n === 1 ? one : many)] : []);
    const all = [...some(done, 'task is finished', 'tasks are finished'), ...some(back, 'conversation is back with you', 'conversations are back with you'), ...some(rounds, 'round waits for you', 'rounds wait for you'), ...some(asks, 'conversation needs you', 'conversations need you')];
    const last = all.pop(), s = all.length ? all.join(', ') + ', and ' + last : last;
    return 'You were away ' + long(to - from) + '. ' + s.charAt(0).toUpperCase() + s.slice(1) + '.';
  }
  const dayOf = at => { const n = daysBetween(at, Date.now()); return n <= 0 ? '' : (n < 7 ? new Date(at).toLocaleDateString('en-GB', { weekday: 'short' }) : fmtDate(at)) + ' '; };
  /* "5:18 to 6:50 AM", "11:40 PM to 6:50 AM", "Wed 10:05 PM to 12:27 PM"; one time alone, with `one` before it. */
  function hours(a, b, one = '') {
    const A = fmtTime(a), B = fmtTime(b), d = dayOf(a), e = dayOf(b);
    return d === e && A === B ? one + d + A : d + (d === e && A.slice(-2) === B.slice(-2) ? A.slice(0, -3) : A) + ' to ' + (d === e ? '' : e) + B;
  }
  const says = x => { const at = hours(x.from, x.to); return { kind: 'news', grp: '', at: x.at, since: x.at, name: 'While you were away', state: at, line: at, icon: 'tNews', color: BLUE, top: true, dot: !x.seen && !x.told }; };

  /* ---------- the list, in her panel ---------- */
  const open = new Set();                                    // the rows that show what they hold
  const { btn, did, lead, live, openTaskIn, startEl, voiceFor } = new Proxy({}, { get: (o, k) => (...a) => Secretary.kit[k](...a) });      // hers, from the file after this one
  const link = (id, words, tip, go) => h('a', { id, class: 'sp-a', href: '#', dir: 'auto', title: tip, onclick: e => { e.preventDefault(); go(); } }, words);
  const taskA = (id, p, t, words = t.text) => link(id, words, 'Open ' + t.text, () => openTaskIn(p, t));
  const openConv = r => { const p = getProject(r.pid); if (!p) return; if (r.th) Chat.openThread(p, r.th, r.tid ? taskOf(r) : null); else Chat.openPage(p, r.key.replace(/^g:/, '')); };
  function rowEl({ sp, t, s, act = null, names = null }) {
    return h('div', { class: 'sp-row' }, h('span', { class: 'sp-row-f', 'aria-hidden': 'true' }, News.faceOf(sp, 30)), h('div', { class: 'sp-row-t' }, t, s ? h('span', { dir: 'auto' }, ...[].concat(s)) : null), act, names);
  }
  /* A row that holds several: its count opens them, each to click. */
  function manyEl(id, sp, words, s, act, items) {
    const on = open.has(id);
    return rowEl({ sp, s, act, t: h('button', { id, class: 'sp-more', type: 'button', 'aria-expanded': String(on), onclick: () => { if (on) open.delete(id); else open.add(id); Chat.still(() => {}); } }, h('span', { class: 'ch-caret' + (on ? ' on' : ''), 'aria-hidden': 'true', html: iconSvg('caretR', 7) }), h('b', { dir: 'auto' }, words)),
      names: on ? h('ul', { class: 'sp-names' }, items.map(([at, a, off]) => h('li', { class: off ? 'off' : null }, h('time', null, fmtTime(at)), a, off ? h('span', { class: 'sp-off', title: 'Ticked', role: 'img', 'aria-label': 'Ticked', html: iconSvg('tick', 11) }) : null))) : null });
  }
  /* Where each thing to pick up stands now: what you do about it, or what became of it. null: it is gone from the city. */
  function needEl(r, i) {
    const p = getProject(r.pid), t = r.tid ? taskOf(r) : null, id = 'spN' + i;
    if (!p || (r.k !== 'conv' && !t)) return null;
    if (r.k === 'round') {
      const same = t.round && t.round.title === r.title, rs = same ? roundState(t) : null, one = rs && rs.brainstorm ? 'card' : 'question';
      const was = !same || rs.done || News.roundDone(t) ? 'Answered' : T3.isTicked(t) ? 'Ticked' : News.isAside(t) ? 'For later' : '';
      return rowEl({ sp: voiceFor(p), t: taskA(id, p, t, r.title), s: (was || !rs.total ? '' : plural(rs.answered ? rs.open : rs.total, one, one + 's') + (rs.answered ? ' left' : '') + ', ') + p.name,
        act: was ? did(was) : btn(id + '-go', 'Wizard it', '', 'Opens the round in the Decision Wizard', () => { const [q, x] = live(p, t); if (x && x.round) Rounds.wizard(q, x); }, { icon: 'tWizard' }) });
    }
    if (r.k === 'asked') {
      const on = startEl(p, t, 'N' + i, true);
      return rowEl({ sp: News.speakerOf(p), t: taskA(id, p, t), s: on && on.tagName === 'BUTTON' ? 'The last thing you asked for. Nobody is on it yet.' : p.name, act: on });
    }
    const c = Chat.rows(p.id).find(x => x.key === r.key), still = c && c.kind === 'you';
    return rowEl({ sp: News.speakerOf(p), t: t ? taskA(id, p, t) : link(id, r.name, 'Opens the conversation', () => openConv(r)), s: still ? c.state + ', ' + p.name : p.name,
      act: still ? btn(id + '-go', 'Open', '', 'Opens the conversation', () => openConv(r)) : c ? did(c.run || c.bg ? lead(p) + ' is on it' : 'Answered') : null });
  }
  const standsOf = r => {                                    // whether it still waits for you
    const p = getProject(r.pid), t = r.tid ? taskOf(r) : null;
    if (!p || (r.k !== 'conv' && (!t || T3.isTicked(t)))) return false;
    if (r.k === 'round') return !!t.round && t.round.title === r.title && !News.roundDone(t) && !News.isAside(t) && !roundState(t).done;
    return r.k === 'asked' ? !T3.latest(t) && !Attack.has(t) && !Commands.sent(t) : Chat.rows(p.id).some(c => c.key === r.key && c.kind === 'you');
  };
  function doneEl(g, i) {
    const p = getProject(g.pid), all = p ? g.ts.map(x => ({ ...x, t: p.todos.find(t => t.id === x.tid) })).filter(x => x.t) : [], left = all.filter(x => !T3.isTicked(x.t)), sp = p && News.speakerOf(p), id = 'spD' + i, a = all[0], z = all[all.length - 1];
    if (!all.length) return null;
    const tick = words => (left.length ? btn(id + '-go', words, '', left.length === 1 ? 'Ticks it off' : 'Ticks them all off', () => tickAll(p.id, left.map(x => x.tid)), { icon: 'tick' }) : did('Ticked'));
    if (all.length === 1) return rowEl({ sp, t: taskA(id, p, a.t), s: (a.how === 'merged' ? 'Merged by the attack at ' : 'Finished at ') + fmtTime(a.at) + ', ' + p.name, act: tick('Tick it off') });
    return manyEl(id, sp, all.length + ' tasks at ' + p.name, all.every(x => x.how === 'merged') ? 'Merged by the attack, ' + hours(a.at, z.at, 'at ') : 'The last one at ' + fmtTime(z.at),
      tick(left.length === all.length ? 'Tick all ' + left.length : left.length > 1 ? 'Tick the other ' + left.length : 'Tick the last one'), all.map((x, n) => [x.at, taskA(id + '-' + n, p, x.t), T3.isTicked(x.t)]));
  }
  function backEl(g, i) {
    const p = getProject(g.pid), sp = p && News.speakerOf(p), id = 'spB' + i, all = p ? g.cs.filter(c => !c.tid || taskOf(c)) : [], a = all[0];
    if (!all.length) return null;
    const one = (c, k) => { const t = c.tid ? taskOf(c) : null; return t ? taskA(k, p, t) : link(k, c.name, 'Opens the conversation', () => openConv(c)); };
    if (all.length === 1) return rowEl({ sp, t: one(a, id), s: (a.tid ? 'Handed back to you at ' : 'Answered you at ') + fmtTime(a.at) + ', ' + p.name, act: btn(id + '-go', 'Open', '', 'Opens the conversation', () => openConv(a)) });
    return manyEl(id, sp, all.length + ' conversations at ' + p.name, 'Back with you, the last one at ' + fmtTime(all[all.length - 1].at), null, all.map((c, n) => [c.at, one(c, id + '-' + n), false]));
  }
  /* What is due today or late, three buildings at most, today's first: the first task of each, and the rest under it. */
  function eyes() {
    const all = DB.projects.filter(p => !asleep(p)).map(p => ({ p, ts: openTasks(p).map(t => ({ t, d: dueInfo(t) })).filter(x => x.d && x.d.diff <= 0).sort((a, b) => b.d.diff - a.d.diff) })).filter(x => x.ts.length);
    return all.sort((a, b) => b.ts[0].d.diff - a.ts[0].d.diff).slice(0, 3);
  }
  function eyeEl({ p, ts }, i) {
    const [a, ...rest] = ts, id = 'spE' + i, today = a.d.diff === 0, n = -a.d.diff, names = rest.slice(0, 2), more = rest.length - names.length;
    const too = (rest.length === 1 ? ' is ' : ' are ') + (rest.every(x => x.d.diff < 0) ? 'late' : rest.every(x => x.d.diff === 0) ? 'due today' : 'due or late') + ' too', late = plural(n, 'day', 'days') + ' late';
    const list = names.flatMap((x, k) => [k ? (more ? ', ' : ' and ') : '', taskA(id + '-' + k, p, x.t)]);
    return rowEl({ sp: News.speakerOf(p), t: h('span', { class: 'sp-t' }, taskA(id, p, a.t), today ? ', today' : ''), s: rest.length ? [...(today ? [] : [late + '. ']), ...list, (more ? ' and ' + more + ' more' : '') + too] : today ? p.name : late + ', ' + p.name,
      act: btn(id + '-go', 'Open', '', 'Opens it at ' + p.name, () => openTaskIn(p, a.t)) });
  }
  const sec = (name, k, rows) => { const all = rows.filter(Boolean); if (!all.length) return null; const e = h('section', { class: 'sp-sec' }, h('h3', { class: 'sp-h' }, name), ...all); e.style.setProperty('--k', k); return e; };
  function listEl(x) {
    const e = h('div', { class: 'sp-away', role: 'group', 'aria-label': 'While you were away' },
      h('div', { class: 'sp-away-h' }, h('b', null, 'While you were away'), h('span', null, hours(x.from, x.to)), h('button', { id: 'spAwayX', class: 'icon-btn', type: 'button', 'aria-label': 'Close it', title: 'Close it: it stays among the conversations today', html: iconSvg('close', 12), onclick: () => Secretary.fresh() })),
      sec('Pick up here', '#FF4D5E', x.need.map(needEl)), sec('Finished', '#74C997', [...x.done.map(doneEl), ...x.back.map(backEl)]), sec('Keep an eye on', '#FFD27A', eyes().map(eyeEl)));
    return e;
  }
  const rows = x => [{ k: 'zw', is: 'says', el: () => Chat.ui.bubbleEl({ kids: [h('p', { dir: 'auto' }, x.say)], text: x.say, time: x.at, face: Chat.ui.faceEl(News.speakerOf(Secretary.home)) }) }, { k: 'zl', el: () => listEl(x) }];

  /* Every one of them ticked at once, with one Undo. */
  function tickAll(pid, tids) {
    const at = () => getProject(pid), of = tid => taskOf({ pid, tid }), show = () => { changed(at()); if (FullView.shows(pid)) FullView.render(); Chat.refresh(); };
    const was = tids.filter(id => of(id) && !T3.isTicked(of(id))).map(id => [id, tickTask(at(), of(id))]);
    if (!was.length) return;
    show();
    toast('Ticked ' + (was.length === 1 ? of(was[0][0]).text : was.length + ' tasks at ' + at().name) + '.', '', { label: 'Undo', run: () => { for (const [id, w] of was) if (of(id)) untickTask(at(), of(id), w); if (at()) show(); } }, { lead: Leaders.toastLead(at()) });
  }

  /* ---------- her bubble ---------- */
  let box = null, T = null, n = 0;
  const over = () => !!document.querySelector('#ldSay:hover, #gusSay:hover, #pxSay:hover');
  function pump() {
    clearTimeout(pumpT);
    const x = cur, r = x && x.id ? Secretary.own(x.id) : null;
    if (!x || box) return;
    if (!r || r.seen || !Secretary.can() || Hold.quiet() || Date.now() - x.to >= GIVE_UP) { end(); return; }
    if (Secretary.isOpen()) {                                // her panel is open already: the list shows there, unless you are at something in it
      if (Secretary.free()) Secretary.open('o:' + r.id);
      end();
      return;
    }
    if (Hold.doing() || Panel.isOpen() || Confirm.isOpen() || !sayRoom() || News.isHeld() || over()) { pumpT = setTimeout(pump, 500); return; }
    show(r);
  }
  /* In place of what the others had to say by themselves: theirs waits in News. */
  function show(r) {
    const sp = News.speakerOf(Secretary.home), t = NEWS_TYPES.news, acts = h('div', { class: 'ld-acts' },
      h('button', { id: 'spShow', class: 'btn btn-small', type: 'button', title: 'Opens the list beside the map', onclick: () => { hide(false); Secretary.open('o:' + r.id); } }, 'Show me'),
      h('button', { id: 'spLater', class: 'btn btn-small btn-quiet', type: 'button', title: 'It waits on ' + Secretary.kit.nameOf(Secretary.home) + '’s button', onclick: () => hide() }, 'Later'));
    News.yieldTo();
    if (Gus.isSaying()) Gus.hush();
    if (Proxima.isSaying()) Proxima.hush();
    News.rest(); Gus.rest(); Proxima.rest();
    const card = h('div', { class: 'lc typed', 'data-type': 'news' },
      h('div', { class: 'lc-head' }, h('span', { class: 'lc-type' }, h('span', { class: 'lc-ticon', 'aria-hidden': 'true', html: iconSvg(t.icon, 14) }), h('b', { class: 'lc-tname' }, 'While you were away')),
        h('span', { class: 'lc-head-end' }, h('button', { id: 'spSayMin', class: 'icon-btn lc-min', type: 'button', 'aria-label': 'Later', title: 'Later: it waits on her button', html: iconSvg('minus', 12), onclick: () => hide() }))),
      h('div', { class: 'lc-body' }, h('div', { class: 'lc-who' }, h('span', { id: 'spSayFace', class: 'lc-face ld-say-face', 'aria-hidden': 'true' }, News.faceOf(sp, 72)),
        h('div', { class: 'lc-wn' }, h('div', { class: 'lc-nmrow' }, h('b', { class: 'lc-nm ld-name', dir: 'auto' }, sp.name), ' ', sp.role ? h('span', { class: 'lc-role', dir: 'auto' }, sp.role) : null))),
      h('div', { class: 'ld-line lc-msg' }, h('p', { id: 'spSayText', class: 'ld-says gus-say-text' }, r.say), acts)));
    card.style.setProperty('--t', t.color); card.style.setProperty('--ld', sp.color);
    box = h('div', { id: 'spSay', class: 'gus-say lc-say px-say', role: 'status', 'aria-live': 'polite', tabindex: '-1', onkeydown: e => { if (e.key === 'Escape') { e.stopPropagation(); hide(); } } }, card);
    box.style.setProperty('--ld', sp.color);
    const edge = panelEdge();
    if (edge) box.style.left = Math.round(edge + 22) + 'px';
    $('#mapWrap').append(box);
    fitSay(box);
    cur.stage = 'said';
    Secretary.editOwn(r.id, y => { y.told = Date.now(); });
    Secretary.paint();
    Sound.bubble();
    if (!T) T = News.typer('#spSayText', '#spSayFace');
    T.speak('aw:' + ++n, sp.l ? 'ld:' + sp.l.id : '');
    requestAnimationFrame(() => { if (box) box.classList.add('show'); });
  }
  function hide(refocus = true) {
    if (!box) return false;
    const had = box.contains(document.activeElement);
    if (T) T.hush();
    box.remove(); box = null;
    if (had && refocus) { const b = $('#btnSide'); if (b) b.focus({ preventScroll: true }); }
    cur = null;
    Secretary.paint();
    setTimeout(() => News.pump(), 400);
    return true;
  }

  /* ---------- what waits on her button ---------- */
  const row = () => Secretary.owned('away')[0] || null;
  function count() { const x = row(); return !x || x.seen || box ? 0 : Math.max(1, x.need.filter(standsOf).length); }

  function init(opened) {
    told = opened;
    Hold.onQuiet(q => { if (q && box) hide(); });
    if (cur && !document.hidden) look(); else if (!cur && !document.hidden) mark(Date.now());
  }
  return { init, holds, says, rows, count, lastAsked, waits: x => !x.seen, opened: () => { if (box) hide(false); }, yieldTo: () => { hide(false); }, isShowing: () => !!box,
    _test: { find, sayOf, hours, long, cur: () => (cur ? { ...cur } : null), here: () => here, back: (ms, now = Date.now()) => { here = now - ms; wrote = 0; try { localStorage.setItem(KEY, String(here)); } catch (e) { /* this window only */ } }, beat } };
})();
