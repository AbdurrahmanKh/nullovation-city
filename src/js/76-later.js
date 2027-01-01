/* ---------- Send later: a message that waits for its hour (Send Later, Round 1) ----------
   His task "send the prompt after a time" in Nullovation City Hall, Leader Large Panel. What the leader's panel
   (77-chat.js) draws of it is here.
   - The three dots in the box hold it (A1): Queue first while Claude works, then the times (A2): In the morning, at 8:00
     AM; Once the attack here is over, while one runs in the building; and Pick a time, a day and an hour.
   - What waits is one small icon with how many, beside the three dots, which opens a screen of its own in place of the
     conversation (A3, his words: "I need own screen for those. also I don't like it is a full line that is taking space. I
     want one small Icon, when I click it I see all messages."): every message of the building that waits, the soonest
     first, each with Send now, Change time and an x, which puts its words back in the box it came from.
   - The T3 watcher holds them and sends them, so the city can be closed (67-t3.js, laterSaid and askLater). At its hour a
     busy conversation takes it as its next turn, and one that asks you something is waited for. T3 closed then, it goes
     as soon as T3 opens, a small line under it saying what it was for (B1).
   - Ticking the task a message is about takes the message back, and Undo brings it back. */
const SendLater = (() => {
  const COLOR = '#B9A4F2', MORNING = 8;
  const OURS = 60e3, ASKED = 40e3;                           // how long the city's own word stands until the watcher says the same
  const ours = new Map();                                    // put aside from here a moment ago: an id, { ...the message, put, later }
  const asked = new Map();                                   // a message: { do, when, at }, asked of the watcher and not seen yet
  const met = new Set();                                     // new talks that went, known here already
  let form = null;                                           // Pick a time while it is open: { of: 'box' or a message's id, day, time }
  let moving = '';                                           // the message whose time is being changed

  const mark = (id, x) => asked.set(id, { at: Date.now(), ...x });
  const fresh = id => { const a = asked.get(id); if (a && Date.now() - a.at > ASKED) { asked.delete(id); return null; } return a || null; };
  const sameWhen = (a, b) => a.kind === b.kind && (a.kind !== 'at' || a.at === b.at);
  const order = x => (x.when.kind === 'at' ? x.when.at : Infinity);
  /* A building's messages that wait, the soonest first, as the watcher says them and with what was just done to them here. */
  function of(pid) {
    const now = Date.now(), waits = T3.laterSaid().waits;
    for (const [id, x] of ours) if (waits.some(w => w.id === x.later) || (x.later && now - x.put > OURS)) ours.delete(id);
    const out = [...ours.values()].filter(x => x.pid === pid);
    for (const w of waits) {
      const a = fresh(w.id);
      if (w.pid !== pid || (a && (a.do === 'drop' || a.do === 'tick')) || (w.off && !(a && a.do === 'untick'))) continue;
      if (a && a.do === 'time' && sameWhen(a.when, w.when) && !w.why) asked.delete(w.id);
      out.push({ id: w.id, pid, thread: w.thread, tid: w.tid, text: w.ask || w.text, files: w.files, title: w.title, when: a && a.do === 'time' ? a.when : w.when, made: w.made, why: a && a.do !== 'hand' ? '' : w.why, asks: w.asks, now: !!a && a.do === 'now' });
    }
    return out.sort((a, b) => order(a) - order(b) || a.made - b.made);
  }

  /* ---------- in words ---------- */
  const dayTo = at => { const n = daysBetween(Date.now(), at); return n <= 0 ? '' : n === 1 ? 'tomorrow ' : n < 7 ? new Date(at).toLocaleDateString('en-GB', { weekday: 'long' }) + ' ' : fmtDate(at) + ' '; };
  const whenWords = w => (w.kind === 'attack' ? 'once the attack is over' : dayTo(w.at) + 'at ' + fmtTime(w.at));
  function says(x) {
    if (x.why) return 'Not sent';
    if (x.put && !x.later) return 'On its way';
    if (x.now || (x.when.kind === 'at' && x.when.at <= Date.now())) return x.asks ? 'Goes once you answer' : T3.closed() ? 'Goes as soon as T3 opens' : 'Going now';
    return 'Goes ' + whenWords(x.when);
  }
  const inWords = at => { const m = Math.max(1, Math.round((at - Date.now()) / 60e3)), n = Math.round(m / 60); return 'in ' + (m < 60 ? m + ' min' : plural(n, 'hour', 'hours')); };
  function morning() { const d = new Date(); d.setHours(MORNING, 0, 0, 0); if (d.getTime() <= Date.now()) d.setDate(d.getDate() + 1); return d.getTime(); }
  /* Why nothing can be put aside now, or ''. */
  const no = () => (!T3.watching() ? 'The T3 watcher is not running' : !T3.able('sendsLater') ? 'Run the new T3 setup first' : '');

  /* ---------- the times, as rows: in the box's menu, and under a message whose time is changed ---------- */
  const row = (id, name, say, off, go, cls = '') => h('button', { id, type: 'button', role: 'menuitem', class: 'sl-row' + (off ? ' off' : '') + cls, 'aria-disabled': off ? 'true' : null, onclick: e => { e.stopPropagation(); if (!off) go(); } }, h('b', null, name), h('span', null, say));
  function times(p, { id, of: whose, off = false, pick, redraw }) {
    if (form && form.of === whose) return [formEl(id, pick)];
    const am = morning(), a = Attack.holds(p);
    return [row(id + 'Am', 'In the morning', fmtTime(am) + ', ' + inWords(am), off, () => pick({ kind: 'at', at: morning() })),
      a ? row(id + 'Atk', 'Once the attack here is over', 'after its last step', off, () => pick({ kind: 'attack', folder: a.folder, ...(a.hand ? { hand: true } : {}) })) : null,
      row(id + 'Pick', 'Pick a time', 'a day and an hour', off, () => { form = { of: whose, day: ymd(am), time: String(MORNING).padStart(2, '0') + ':00' }; redraw(); const t = document.getElementById(id + 'Time'); if (t) t.focus({ preventScroll: true }); }, ' sl-pick')].filter(Boolean);
  }
  const formAt = () => { const [y, m, d] = form.day.split('-').map(Number), [a, b] = form.time.split(':').map(Number); return new Date(y, m - 1, d, a, b).getTime(); };
  /* The day and the hour. What changes is put right where it is, so the field being typed in is never drawn again. */
  function formEl(id, pick) {
    const days = [[ymd(), 'Today'], [ymd(Date.now() + DAY), 'Tomorrow']];
    const chips = days.map(([d, name]) => h('button', { type: 'button', class: 'sl-chip', 'data-day': d, onclick: e => { e.stopPropagation(); form.day = d; date.value = d; sync(); } }, name));
    const date = h('input', { id: id + 'Day', type: 'date', class: 'field sl-date', 'aria-label': 'The day', value: form.day, min: ymd(), oninput: () => { if (date.value) { form.day = date.value; sync(); } } });
    const time = h('input', { id: id + 'Time', type: 'time', class: 'field sl-time', 'aria-label': 'The hour', value: form.time, oninput: () => { if (time.value) { form.time = time.value; sync(); } }, onkeydown: e => { if (e.key === 'Enter') { e.preventDefault(); e.stopPropagation(); ok.click(); } } });
    const ok = h('button', { id: id + 'Ok', type: 'button', class: 'btn btn-small btn-accent sl-ok', onclick: e => { e.stopPropagation(); if (formAt() <= Date.now()) { sync(); return; } const at = formAt(); form = null; pick({ kind: 'at', at }); } });
    function sync() {
      const at = formAt(), over = !(at > Date.now());
      for (const c of chips) { c.classList.toggle('on', c.dataset.day === form.day); c.setAttribute('aria-pressed', String(c.dataset.day === form.day)); }
      ok.disabled = over; ok.textContent = over ? 'That hour is over' : 'Send ' + dayTo(at) + 'at ' + fmtTime(at);
    }
    sync();
    return h('div', { class: 'sl-form' }, h('div', { class: 'sl-days' }, ...chips, date), h('div', { class: 'sl-days' }, time, ok));
  }
  /* The box's menu, under Queue. words: whether there is something to send. */
  function menu(p, { id, words, pick, redraw }) {
    const why = no(), off = !!why || !words;
    return [h('p', { class: 'sl-h' }, h('span', { 'aria-hidden': 'true', html: iconSvg('mClock', 11) }), 'Send later', off ? h('i', null, why || 'type it first') : null),
      why && T3.watching() ? h('button', { id: id + 'Setup', type: 'button', role: 'menuitem', class: 'sl-row', onclick: () => Setups.get('t3') }, h('b', null, 'Get the setup'), h('span', null, 'for this PC')) : null,
      ...times(p, { id, of: 'box', off, pick, redraw })].filter(Boolean);
  }
  const formOf = () => (form ? form.of : '');
  function shut(all = false) { if (form && (all || form.of === 'box')) form = null; if (all) moving = ''; }

  /* ---------- putting one aside, and what is done to it after ---------- */
  function put(x) { const id = uid('sl'); ours.set(id, { ...x, id, made: Date.now(), put: Date.now(), later: '' }); return id; }
  /* What the helper said: kept, or why not, and then its words go back in the box. */
  function heard(id, a) {
    const x = ours.get(id);
    if (!x) return null;
    if (a.ok && a.later) { x.later = String(a.later); return null; }
    ours.delete(id);
    return a.ok ? null : x;
  }
  async function ask(x, what, more = {}, quiet = false) {
    const had = asked.get(x.id);
    mark(x.id, { do: what, ...more });
    const ok = await T3.askLater({ do: what, message: x.id, ...more }, quiet);
    if (!ok) { if (had) asked.set(x.id, had); else asked.delete(x.id); }
    return !!ok;
  }

  /* ---------- the screen of them all ---------- */
  /* Each message: when it goes, the conversation it goes into, its words, and what can be done. what: { nameOf, open, back,
     redraw }, the panel's. */
  function screen(p, size, what) {
    const list = of(p.id);
    return { sig: JSON.stringify([list, list.map(says), list.map(x => what.nameOf(x)), moving, formOf(), formOf() || !moving ? 0 : [Math.floor(Date.now() / 60e3), !!Attack.holds(p)]]), make: () => list.map(x => oneEl(p, x, size, what)) };
  }
  function oneEl(p, x, size, what) {
    const id = 'sl-' + size + '-' + x.id, name = what.nameOf(x), sent = !(x.put && !x.later), on = moving === x.id;
    const act = (k, cls, label, title, go) => h('button', { id: id + k, class: 'btn btn-small ' + cls, type: 'button', title, onclick: e => { e.stopPropagation(); go(); } }, label);
    const toTime = open => { moving = open ? x.id : ''; form = null; what.redraw(); const f = document.getElementById(open ? id + 'tAm' : id + 'c'); if (f) f.focus({ preventScroll: true }); };
    return h('article', { class: 'sl-one' + (x.why ? ' bad' : ''), 'data-later': x.id },
      h('header', { class: 'sl-top' }, h('span', { class: 'sl-ic', 'aria-hidden': 'true', html: iconSvg(x.why ? 'tCritical' : 'mClock', x.why ? 13 : 12) }), h('b', null, says(x)),
        x.thread ? h('button', { id: id + 'o', class: 'sl-to', type: 'button', dir: 'auto', title: 'Open this conversation', onclick: e => { e.stopPropagation(); what.open(x); } }, name) : h('span', { class: 'sl-to' }, 'A new talk')),
      x.why ? h('p', { class: 'sl-why', dir: 'auto' }, x.why) : null,
      h('div', { class: 'sl-words md', dir: 'auto' }, ...what.words(x)),
      sent ? h('div', { class: 'sl-acts' }, act('n', '', 'Send now', 'Sends it to Claude now', async () => { if (await ask(x, 'now')) what.redraw(); }),
        act('c', 'btn-quiet' + (on ? ' on' : ''), 'Change time', 'Another time for it', () => toTime(!on)),
        h('button', { id: id + 'x', class: 'icon-btn sl-x', type: 'button', title: 'Take it back: its words go to the box again', 'aria-label': 'Take it back', html: iconSvg('close', 11), onclick: async e => { e.stopPropagation(); if (await ask(x, 'drop')) what.back(x); } })) : null,
      on && sent ? h('div', { class: 'sl-times', role: 'menu', 'aria-label': 'Another time' }, ...times(p, { id: id + 't', of: x.id, pick: async when => { moving = ''; form = null; if (await ask(x, 'time', { when })) what.redraw(); const b = document.getElementById(id + 'c'); if (b) b.focus({ preventScroll: true }); }, redraw: what.redraw })) : null);
  }
  /* Esc inside the screen: the times of a message first. Whether there was one to close. */
  function esc(size) {
    if (!moving && !form) return false;
    const was = moving;
    if (form && form.of === was) form = null; else { moving = ''; form = null; }
    return 'sl-' + size + '-' + was + (moving ? 'tPick' : 'c');
  }

  /* ---------- what went ---------- */
  /* The line under a message that went later than it was for: known by T3's id for it, and for a new talk as its first. */
  function lateOf(thread, item, first) {
    const s = thread && T3.laterSaid().sent.find(x => x.late && x.thread === thread && (x.message ? x.message === item.m : x.new && first));
    return s ? 'This was for ' + fmtTime(s.was) + dayFrom(s) + '. It went ' + (s.late === 'asks' ? 'once you answered.' : 'as soon as T3 opened.') : '';
  }
  const dayFrom = s => { const n = daysBetween(s.was, s.at); return n <= 0 ? '' : n === 1 ? ' the day before' : ' on ' + fmtDate(s.was); };
  const wentTo = id => { const s = T3.laterSaid().sent.find(x => x.id === id); return s ? { id: s.thread, env: s.env, title: cutWord(s.ask || '', 60) } : null; };

  /* ---------- as things change ---------- */
  const taskOf = tid => { for (const p of DB.projects) { const t = p.todos.find(x => x.id === tid); if (t) return t; } return null; };
  /* A repeat open again since its next day came, not since its tick was undone: what its tick took back stays so. */
  const nextDay = (t, off) => { const due = t && t.repeat ? parseYmd(t.due) : 0; return due > startOfDay(off) && due <= startOfDay(Date.now()); };
  /* After each look of the watcher, and now and then for a tick that came from the phone: a message whose task is ticked
     off or gone is taken back, and waits again once the task is back, however it came back; one that waits for an attack
     with waves only you start waits for those too; and a new talk that went is a talk with its question, as one sent by
     hand is. */
  function tend() {
    const { waits, sent } = T3.laterSaid();
    for (const x of waits) {
      const p = getProject(x.pid), a0 = fresh(x.id), did = a0 ? a0.do : '';
      if (!p || did === 'drop') continue;
      const t = x.tid ? taskOf(x.tid) : null, gone = !!x.tid && (!t || t.archived || T3.isTicked(t));
      const off = did === 'tick' ? x.off || a0.at : did === 'untick' ? 0 : x.off;             // as last asked, until the watcher says it
      if (gone && !off) ask(x, 'tick', {}, true);
      else if (!gone && off && !nextDay(t, off)) ask(x, 'untick', {}, true);
      if (gone || off || did === 'untick' || did === 'hand' || x.when.kind !== 'attack') continue;
      const a = Attack.holds(p), hand = !!(a && a.hand);
      if (!!x.when.hand !== hand) ask(x, 'hand', { on: hand }, true);
    }
    for (const s of sent) if (s.new && s.thread && !met.has(s.id)) {
      met.add(s.id);
      if (s.pid === Secretary.ID) Secretary.keep({ id: s.thread, env: s.env || '', title: s.ask || '', at: s.at, fresh: true });
      else if (!T3.talkOf(s.thread)) T3.keepTalk(s.thread, { pid: s.pid || '', ask: s.ask || '', env: s.env || '', at: s.at });
    }
  }
  function ticked(t) { for (const x of T3.laterSaid().waits) if (x.tid === t.id && !x.off) ask(x, 'tick', {}, true); }
  function unticked(t) { for (const x of T3.laterSaid().waits) { const a = fresh(x.id); if (x.tid === t.id && (x.off || (a && a.do === 'tick'))) ask(x, 'untick', {}, true); } }
  setInterval(() => { if (!document.hidden && T3.laterSaid().waits.length) tend(); }, 10e3);

  return { COLOR, of, says, menu, formOf, shut, put, heard, screen, esc, lateOf, wentTo, tend, ticked, unticked, _test: { clear: () => { ours.clear(); asked.clear(); met.clear(); form = null; moving = ''; } } };
})();
