/* ---------- how much of Claude is used (1.0.18) ----------
   His task "Show Claude Usage in the City" (Claude Usage, Round 1). Claude counts two windows on a plan, a session of 5
   hours and a week, and says where both stand with each reply; the T3 watcher reads that on this PC, with each folder's
   part of the week, and writes it into t3/watch.json, which T3 hands on here. Built, as he picked them (A1): the airship
   (46-airship.js), the gauge on the map's bar with its panel, the Claude view in Bubbles (40-map.js) and the Claude tab in
   Reports (74-reports.js); Proxima says when it runs low, runs out and is back (D1, 76-proxima.js), and the Attack panel
   where the session stands. Everywhere the number is what is used (N1), and a building's is its part of the week (P1): of
   all that Claude did in folders the buildings link. Calm, then gold from 75% and red from 90%.
   A window whose time has come needs no word from Claude: the week starts again at 0, and a session has none until
   Claude's next message. Nothing here travels with the city; this browser keeps the last word for the next opening.
   Where T3 has two Claudes (Claude Account, Round 1), each has a session and a week of its own, and the watcher keeps
   them apart. Everything here is the account the city is on (A2, "The picked one, and the other as one line"): the
   panel names it, and its name is the switch, one press for T3's next Claude, his word on the round: "in the Claude Menu
   (when you click on the airship, or the button below) I can cycle through". The other account is one small line. */
const Usage = (() => {
  const KEY = 'nullovation-city:usage', DAY_MS = 86400e3, OLD = 8 * DAY_MS, KEEP_FOLDERS = 30;
  const HOUR5 = 5 * 3600e3, WEEK = 7 * DAY_MS, TOP = 5, LOW = 80;
  let raw = null, sig = '', all = [];                // the account the city is on, and every Claude's, T3's first first

  /* ---------- what the watcher says, read with care ---------- */
  function read(d) {
    if (!d || typeof d !== 'object' || typeof d.at !== 'number') return null;
    const num = v => typeof v === 'number' && isFinite(v);
    const win = w => (w && num(w.used) && num(w.resets) ? { used: clamp(Math.round(w.used), 0, 100), resets: w.resets } : null);
    const list = (v, ok) => (Array.isArray(v) ? v.filter(x => x && typeof x === 'object' && ok(x)) : []);
    const out = { at: d.at, session: win(d.session), week: win(d.week),
      weeks: list(d.weeks, w => num(w.used) && num(w.resets)).map(w => ({ resets: w.resets, used: clamp(Math.round(w.used), 0, 100) })).sort((a, b) => a.resets - b.resets),
      outs: list(d.outs, o => num(o.at) && num(o.resets)).map(o => ({ at: o.at, resets: o.resets, week: o.week === true })),
      parts: Array.isArray(d.parts) ? list(d.parts, x => typeof x.folder === 'string' && num(x.n) && x.n > 0).map(x => ({ folder: x.folder, n: x.n })) : null,
      cafe: num(d.cafe) && d.cafe >= 0 ? d.cafe : null };
    return out.session || out.week ? out : null;
  }
  const slug = v => (typeof v === 'string' && /^[A-Za-z0-9][A-Za-z0-9._:-]{0,79}$/.test(v) ? v : '');
  function take(d) {
    const top = read(d); if (!top) return false;
    const next = [{ account: slug(d.account), ...top }];
    if (d.by && typeof d.by === 'object') for (const k of Object.keys(d.by).slice(0, 11)) { const o = slug(k) && read(d.by[k]); if (o) next.push({ account: k, ...o }); }
    for (const n of next) {                                                // a watcher just started still works the parts out
      const had = all.find(x => x.account === n.account);
      if (!n.parts && had && had.parts) { n.parts = had.parts; n.cafe = had.cafe ?? null; }
    }
    const s = JSON.stringify(next); if (s === sig) return false;
    all = next; sig = s; pick();
    const kept = x => ({ ...x, parts: x.parts && x.parts.slice(0, KEEP_FOLDERS) });
    try { localStorage.setItem(KEY, JSON.stringify({ ...kept(next[0]), ...(next.length > 1 ? { by: Object.fromEntries(next.slice(1).map(x => [x.account, kept(x)])) } : {}) })); } catch (e) { /* this visit only */ }
    return true;
  }
  /* The account the city is on, among them. One whose usage nobody said yet shows none: never another's. */
  const of = id => all.find(x => x.account === id) || null;
  function pick() {
    const a = typeof T3 !== 'undefined' ? T3.account() : null;
    raw = !all.length ? null : !a ? all[0] : of(a.id) || (all.some(x => !x.account) ? all[0]                    // a watcher from before there were two
      : { account: a.id, at: Math.max(...all.map(x => x.at)), session: null, week: null, weeks: [], outs: [], parts: null, cafe: null });
    owned.at = 0;
  }
  function accountMoved() { pick(); last = ''; moved(); }
  /* T3's watcher read: `d` its usage, or nothing from one before 1.0.18. */
  function fromWatch(d) { if (take(d)) moved(); }
  const has = () => !!raw && Date.now() - raw.at < OLD;

  /* ---------- where the two stand now ---------- */
  /* A window: used, when it starts over, out once it is all used, and idle once its time has come with no word since. */
  function now(t = Date.now()) {
    const w = (x, len) => {
      if (!x) return null;
      if (x.resets <= t) return { used: 0, resets: len === WEEK ? x.resets + WEEK : null, out: false, idle: true };
      return { used: x.used, resets: x.resets, out: x.used >= 100, idle: false };
    };
    return raw ? { at: raw.at, session: w(raw.session, HOUR5), week: w(raw.week, WEEK) } : { at: 0, session: null, week: null };
  }
  const level = v => (v >= 90 ? 'red' : v >= 75 ? 'gold' : 'calm');
  /* When a time comes: the hour alone, and its day too only when it is over 12 hours away (Attack UX: Methodical, Round 1,
     17: at 11:20 PM it said Tuesday at 1:00 AM for a time 100 minutes away). */
  const dayAt = ms => (ms - Date.now() <= 12 * 3600e3 ? '' : (ymd(ms) === ymd() ? 'today' : new Date(ms).toLocaleDateString('en-GB', { weekday: 'long' })) + ' ') + 'at ' + fmtTime(ms);   // at 3:30 AM, or Monday at 6:00 PM
  function left(ms) {
    const m = Math.max(1, Math.round((ms - Date.now()) / 60000)), hr = Math.floor(m / 60);
    return hr ? hr + ' h' + (m % 60 ? ' ' + (m % 60) + ' min' : '') : m + ' min';
  }
  const weekFrom = u => (u.week && u.week.resets ? u.week.resets - WEEK : Date.now() - WEEK);
  /* How far the week itself has gone, in percent: where an even week would be by now. */
  const pace = u => (u.week && u.week.resets ? clamp((Date.now() - weekFrom(u)) / WEEK * 100, 0, 100) : null);

  /* ---------- each building's part of the week ---------- */
  let owned = { at: 0, map: new Map() };
  /* Building -> its part in percent, of all the buildings' work, the most first; null while the watcher works it out. A
     copy of a folder T3 made for an attack counts for the folder it copies, by its name. Worked out again every 2 seconds
     at most, since the map asks with every drawing. */
  function parts() {
    if (!raw || !raw.parts) return null;
    if (raw.week && raw.week.resets <= Date.now()) return new Map();       // a new week: nothing yet
    const t = Date.now();
    if (t - owned.at < 2000) return owned.map;
    const index = ClaudeWork.folderIndex(), sum = new Map();
    for (const { folder, n } of raw.parts) {
      const p = ownerOf(folder, index);
      if (p) sum.set(p.id, (sum.get(p.id) || 0) + n);
    }
    const all = [...sum.values()].reduce((a, b) => a + b, 0);
    owned = { at: t, map: new Map([...sum].sort((a, b) => b[1] - a[1]).map(([id, n]) => [id, n / all * 100])) };
    return owned.map;
  }
  function ownerOf(folder, index) {
    const p = ClaudeWork.folderOwner(folder, index);
    if (p) return p;
    const k = ClaudeWork.pathKey(folder) || '', copy = /\\worktrees\\([^\\]+)/.exec(k);
    if (!copy) {                                                           // work above a linked folder, its only building's
      const under = new Set(index.filter(e => k && e.k.startsWith(k + '\\')).map(e => e.p));
      return under.size === 1 ? [...under][0] : null;
    }
    const hits = index.filter(e => e.k.slice(e.k.lastIndexOf('\\') + 1) === copy[1]).sort((a, b) => b.k.length - a.k.length);
    return hits.length ? hits[0].p : null;
  }
  /* One folder's own part, for the cafe, which no building links: its share of all Claude did this week, in percent, and
     with the week's own number, how much of the week that is. The watcher counts each folder in thousandths of the work. */
  function cafePart() {
    if (!raw || raw.cafe == null) return null;
    if (raw.week && raw.week.resets <= Date.now()) return { share: 0, week: 0 };
    const share = raw.cafe / 10;
    return { share, week: raw.week && typeof raw.week.used === 'number' ? share * raw.week.used / 100 : null };
  }
  const rows = () => { const m = parts(); return m ? [...m].map(([id, v]) => ({ p: getProject(id), v })).filter(r => r.p) : null; };
  const partWords = v => (v < 1 ? '<1%' : Math.round(v) + '%');
  /* The map's Claude view: a building's part, or null for one Claude did not work for this week. */
  const bubble = p => { const m = parts(), v = m && m.get(p.id); return v ? partWords(v) : null; };

  /* ---------- words ---------- */
  /* The account all of this is, null with one Claude in T3. Where there are two, what runs low or runs out names it: then
     you know whether the other one helps (his task "Name the account that ran out"). */
  const acct = () => (typeof T3 !== 'undefined' ? T3.account() : null);
  const sessionWords = s => (s.idle ? "No session is running. A new one starts with Claude's next message." : (s.out ? 'Used up. ' : '') + 'Starts over at ' + fmtTime(s.resets) + ', in ' + left(s.resets) + '.');
  const weekWords = w => (w.out ? 'Used up. ' : '') + 'Starts over ' + fmtDay(w.resets) + ', ' + fmtTime(w.resets) + '. The mark is an even week.';
  const fmtDay = ms => new Date(ms).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' }).replace(',', '');
  function title(u = now()) {
    const bits = [u.session && (u.session.idle ? 'no session running' : u.session.out ? 'this session is used up, back at ' + fmtTime(u.session.resets) : u.session.used + '% of this session'),
      u.week && (u.week.out ? 'this week is used up, back ' + dayAt(u.week.resets) : u.week.used + '% of this week')].filter(Boolean);
    const a = acct();
    return 'Claude' + (a ? ', on ' + a.name : '') + ': ' + (bits.join(', ') || 'no word of its usage yet');
  }
  /* The Attack panel's line, over Attack (D1): it only says it. With two accounts it begins with the one the city is on. */
  function attackLine() {
    if (!has()) return null;
    const u = now(), s = u.session, w = u.week, a = acct();
    const n = x => h('b', { class: 'cu-t-' + level(x.used) }, x.used + '%');
    const line = (first, ...rest) => h('p', { id: 'atkUsage', class: 'atk-line atk-usage' },
      h('span', null, a ? ['On ', h('bdi', null, a.name), ', ' + first[0].toLowerCase() + first.slice(1)] : first, rest));   // one run of words: the line's own parts sit apart
    if (!s && !w) return line('No word of its usage yet.');                // only with two: one account's alone is known or nothing is
    if (w && w.out) return line('This week is used up. ' + (a ? 'A new one starts ' : 'Claude is back ') + dayAt(w.resets) + '.');
    const week = w && level(w.used) !== 'calm' ? [' This week is at ', n(w), '.'] : null;
    if (!s || s.idle) return line('No session is running. A new one starts with the first message.', week);
    const next = ' A new one starts at ' + fmtTime(s.resets) + '.';
    return s.out ? line('This session is used up.' + next, week) : line('This session is at ', n(s), '.' + next, week);
  }

  /* ---------- what Proxima says (D1) ---------- */
  /* What is true now and worth a word, the week's before the session's: out (Claude says no more until it starts over),
     low from 80% (once for each session and week), and back, only after it ran out. Each has a key of its own, so each is
     said once; one that is no longer true goes by itself. The lines are word for word as in the round; with two accounts
     they name the one they mean. Each account's are its own, since two can start over in the same minute: T3's first keeps
     the keys it always had, so nothing heard is said again. */
  function notices(t = Date.now()) {
    if (!has()) return [];
    const u = now(t), out = [], a = acct(), on = a ? ' on ' + a.name : '', own = a && a.id !== T3.accounts()[0].id ? ':' + a.id : '';
    for (const k of ['week', 'session']) {
      const w = u[k]; if (!w || w.idle) continue;
      const when = k === 'week' ? dayAt(w.resets) : 'at ' + fmtTime(w.resets);
      if (w.out) out.push({ key: 'out:' + k + ':' + w.resets + own, line: "We're out for this " + k + on + (a ? '. A new one starts ' : '. Claude is back ') + when + '.' });
      else if (w.used >= LOW) out.push({ key: 'low:' + k + ':' + w.resets + own, line: 'Fuel check: this ' + k + on + ' is at ' + w.used + '%. A new one starts ' + when + '.' });
    }
    if (!out.some(x => x.key.startsWith('out:'))) {
      const o = raw.outs.filter(x => x.resets <= t && t - x.resets < (x.week ? DAY_MS : HOUR5)).pop();
      if (o) out.unshift({ key: 'back:' + (o.week ? 'week' : 'session') + ':' + o.resets + own, back: true, line: 'Fresh ' + (o.week ? 'week' : 'session') + ' on deck' + (a ? ' for ' + a.name + '.' : '. Claude is back.') });
    }
    return out;
  }

  /* ---------- the gauge on the map's bar, and its panel ---------- */
  const COL = { calm: '#FF9A78', gold: '#FFD23F', red: '#FF4D7A' };
  const spark = n => h('span', { class: 'cu-spark', 'aria-hidden': 'true', html: iconSvg('claude', n, '#FF8B6B') });
  const bar = (v, mark = null) => h('div', { class: 'cu-bar', 'aria-hidden': 'true' }, h('i', { style: `width:${v}%;--c:${COL[level(v)]}` }), mark == null ? null : h('u', { style: `left:${mark}%` }));
  function gauge() {
    const b = $('#btnUsage'); if (!b) return;
    const on = has(), host = b.parentElement;
    b.hidden = !on; host.closest('main').classList.toggle('has-usage', on);
    if (!on) { close(false); return; }
    const u = now(), a = u.session ? u.session.used : 0, w = u.week ? u.week.used : 0, top = Math.max(a, w);
    $('#usageIcon').innerHTML = iconSvg('claude', 15, '#FF8B6B');
    const mini = $('#usageMini').children;
    for (const [el, v] of [[mini[0], a], [mini[1], w]]) { el.style.setProperty('--v', v ? Math.max(4, v) + '%' : '0%'); el.style.setProperty('--c', COL[level(v)]); }
    $('#usageNum').textContent = top + '%'; $('#usageNum').dataset.level = level(top);
    b.title = title(u) + '. Click for more.';
    b.setAttribute('aria-label', title(u));
  }
  /* The two meters, in the panel and at the top of Reports' Claude tab. */
  function meters(u = now()) {
    const one = (name, w, words, mark) => (w ? h('div', { class: 'cu-m' }, h('div', { class: 'cu-mt' }, name, h('b', null, w.used + '% used')), bar(w.used, mark), h('p', { class: 'cu-s' }, words(w))) : null);
    return [one('This session', u.session, sessionWords, null), one('This week', u.week, weekWords, pace(u))];
  }
  const ago = at => { const s = relAgo(at); return 'as of ' + (s === 'just now' ? 'now' : s); };
  let box = null, last = '';
  /* The account's name, which is the switch: one press moves the city to T3's next Claude, at once. Only with two. */
  function switchEl() {
    const a = T3.account(); if (!a) return null;
    const list = T3.accounts(), next = list[(list.findIndex(x => x.id === a.id) + 1) % list.length], no = T3.accountWhy();
    return h('button', { id: 'cuAccount', class: 'cu-acct', type: 'button', 'data-account': a.id, disabled: no ? true : null,
      title: no ? no + '.' : 'The Claude account the city is on: everything it starts from now goes there. What already runs stays where it is. Press for ' + next.name + '.',
      'aria-label': 'Claude account: ' + a.name + '. Press for ' + next.name,
      onclick: async () => { await T3.setAccount(next.id); const b = $('#cuAccount'); if (b) b.focus({ preventScroll: true }); } },
      h('span', { dir: 'auto' }, a.name), h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('repeat', 12) }));
  }
  /* Every other Claude of T3's, one small line each: where its session and its week stand. */
  function others() {
    const a = T3.account(); if (!a) return null;
    const t = Date.now(), n = w => (!w ? null : w.resets <= t ? 0 : w.used);
    const rows = T3.accounts().filter(x => x.id !== a.id).map(x => {
      const o = of(x.id), s = o && n(o.session), w = o && n(o.week);
      const bits = [s == null ? null : ['session ', h('b', { class: 'cu-t-' + level(s) }, s + '%')], w == null ? null : ['week ', h('b', { class: 'cu-t-' + level(w) }, w + '%')]].filter(Boolean);
      return bits.length ? h('p', { class: 'cu-other', 'data-account': x.id }, h('span', { dir: 'auto' }, x.name), ': ', bits[0], bits[1] ? [', ', bits[1]] : null) : null;
    }).filter(Boolean);
    return rows.length ? h('div', { class: 'cu-others' }, rows) : null;
  }
  function body() {
    const u = now(), rs = rows(), top = rs && rs.length ? rs[0].v : 1, many = !!T3.account();
    return [h('h2', { class: 'cu-h' }, spark(18), 'Claude', switchEl(), h('small', null, ago(u.at))), ...meters(u),
      many && !u.session && !u.week ? h('p', { class: 'cu-s cu-none' }, 'No word of this account\u2019s usage yet.') : null, others(),
      h('div', { class: 'cu-by' }, h('h3', null, 'This week, by building'),
        !rs ? h('p', { class: 'cu-s' }, 'Working out which building used it.') : !rs.length ? h('p', { class: 'cu-s' }, 'Nothing yet this week.')
          : rs.slice(0, TOP).map(r => h('button', { id: 'cu-' + r.p.id, class: 'cu-row', type: 'button', title: 'Show ' + r.p.name + ' on the map', onclick: () => { close(false); MapView.select(r.p.id); } },
            MapView.thumb(r.p), h('span', { class: 'n', dir: 'auto' }, r.p.name), h('b', null, partWords(r.v)), h('span', { class: 'rp-meter', 'aria-hidden': 'true' }, h('i', { style: `width:${Math.max(3, Math.round(r.v / top * 100))}%` })))),
        rs && rs.length > TOP ? h('button', { id: 'cuAll', class: 'linkish cu-all', type: 'button', onclick: () => { close(false); Reports.open('claude'); } }, 'All ' + rs.length + ' in Reports') : null)];
  }
  function draw() {
    if (!box) return;
    const u = now(), key = JSON.stringify([ago(u.at), u, Math.round(pace(u) || 0), u.session && u.session.resets && left(u.session.resets), (rows() || []).map(r => [r.p.id, r.p.name, partWords(r.v)]),
      T3.account(), T3.accounts(), T3.accountWhy(), all.map(x => [x.account, x.session, x.week])]);
    if (key === last) return;
    last = key;
    inPlace(() => box.replaceChildren(...body().filter(Boolean)));
  }
  const isOpen = () => !!box;
  const onDown = e => { if (box && !box.contains(e.target) && !$('#btnUsage').contains(e.target)) close(false); };
  function open() {
    if (box || !has()) return;
    MapView.closeDrop();
    const b = $('#btnUsage');
    box = h('div', { id: 'usagePanel', class: 'cu-panel', role: 'dialog', 'aria-label': "Claude's usage", tabindex: '-1' });
    last = ''; draw();
    box.addEventListener('keydown', e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); } });
    b.parentElement.append(box);
    box.style.left = Math.min(b.offsetLeft, b.parentElement.clientWidth - box.offsetWidth) + 'px';
    b.setAttribute('aria-expanded', 'true');
    box.focus({ preventScroll: true });
    document.addEventListener('pointerdown', onDown, true);               // the press that opened it is over
  }
  function close(refocus = true) {
    if (!box) return false;
    document.removeEventListener('pointerdown', onDown, true);
    box.remove(); box = null;
    const b = $('#btnUsage');
    b.setAttribute('aria-expanded', 'false');
    if (refocus) b.focus({ preventScroll: true });
    return true;
  }

  /* ---------- kept up ---------- */
  let soon = 0;
  function moved() {
    gauge(); draw();
    MapView.invalidate(); MapView.syncBar();
    if (typeof Reports !== 'undefined') Reports.usageMoved();
    if (typeof Attack !== 'undefined' && Attack.shown()) Attack.refresh();
    if (typeof Settings !== 'undefined') Settings.refresh();
    if (typeof Proxima !== 'undefined') Proxima.usage();
    /* the moment a window starts over, the city says so, with no word from Claude */
    clearTimeout(soon);
    const u = now(), next = Math.min(...[u.session, u.week].filter(w => w && !w.idle && w.resets).map(w => w.resets));
    if (isFinite(next)) soon = setTimeout(moved, clamp(next - Date.now() + 500, 500, 2 ** 31 - 1));
  }
  function init() {
    try { take(JSON.parse(localStorage.getItem(KEY) || 'null')); } catch (e) { /* none kept */ }
    $('#btnUsage').addEventListener('click', () => { if (box) close(); else open(); });
    moved();
    setInterval(() => { gauge(); draw(); }, 20000);                       // "as of", and the time left
    window.addEventListener('storage', e => { if (e.key === KEY && e.newValue) { try { fromWatch(JSON.parse(e.newValue)); } catch (_) { /* the next one */ } } });
  }
  return { init, fromWatch, accountMoved, has, now, level, dayAt, title, attackLine, notices, rows, parts, partWords, bubble, cafePart, meters, weekFrom, weeks: () => (raw ? raw.weeks : []), outs: () => (raw ? raw.outs : []),
    open, close, isOpen, COL, _test: { raw: () => raw, all: () => all, moved, forget: () => { raw = null; sig = ''; all = []; owned.at = 0; try { localStorage.removeItem(KEY); } catch (e) { /* none */ } moved(); } } };
})();
