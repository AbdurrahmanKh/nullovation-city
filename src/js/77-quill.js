/* ---------- Quill's own screen: every round that waits for you (Quill's Screen, Round 1) ----------
   His task "Give Quill his own screen for the rounds that wait for me" in Nullovation City Hall, Leader Large Panel:
   "Rounds wait in many buildings and I lose track of them. It is about time Quill gets his own screen: every round that
   waits for me in one place, with its building, its task, how many answers are left and since when."
   - Large over the city (B1), as a leader's conversations are. H opens and closes it (A6), and so does Rounds, beside
     Status brief, with how many wait (B2).
   - On the left the list, the oldest first (A1): first the answered ones whose Done Answering is still to press (A4), then
     those that wait, then those left for later, under their own heading and a little grayer (B4, his note: "grayed just a
     bit too").
   - On the right the round picked, read and answered as Read does it (77-read.js), with the buttons its conversation has
     (A2). Later is the way to put one away (A8, his note: "We call it later."); there is no button for a round no longer
     needed (B3: "I don't need this button").
   - Whoever holds Wizard rounds says how many wait and which is the oldest, then a word on each round opened, aloud (A3).
   - Its field looks through every question and answer of every round the tasks keep, done tasks too (A5), which the
     search of the city leaves to it (70-search.js).
   - On a phone (A7) the list is the whole screen and a round opens over it, to read or to open in the wizard: nothing goes
     to Claude from there. */
const QuillScreen = (() => {
  const GROUPS = [['done', 'Answered: press Done Answering'], ['wait', 'Waiting for you'], ['later', 'Left for later']];
  const MOST = 40;                                             // matches shown of a search
  let pop = null, back = null, timer = 0, opens = 0;
  let cur = '', hit = '', words = '', said = '', reading = false;   // the round in view, the match picked, what is searched, the line's id, a phone's round over its list
  let drawn = '', counted = '';
  const el = s => pop && pop.querySelector(s);
  const speaker = () => News.speakerFor({ moment: 'round' });

  /* ---------- what waits ---------- */
  /* Every round that wants something of you, in its group, the oldest first. An answered one only while its Done Answering
     is still to press, as its conversation says it, or while you left it for later with that still to do. */
  function all() {
    const out = [];
    for (const p of DB.projects) for (const t of p.todos) {
      if (!t.round || !isOpenTask(t) || News.roundDone(t)) continue;
      const st = roundState(t), aside = News.isAside(t);
      const g = !st.done ? (aside ? 'later' : 'wait') : st.led ? '' : aside ? (News.leftByHand(t) ? 'later' : '') : News.roundWaits(p, t) && !News.busyOn(p, t) ? 'done' : '';
      if (g) out.push({ p, t, st, g, at: t.round.at });
    }
    return out.sort((a, b) => a.at - b.at);
  }
  const grouped = list => GROUPS.flatMap(([g]) => list.filter(x => x.g === g));
  const open4 = list => list.filter(x => !x.st.done);          // those with questions still to answer: the number on the button
  function find(id) { for (const p of DB.projects) { const t = p.todos.find(x => x.id === id); if (t) return t.round ? { p, t } : null; } return null; }

  /* ---------- what Quill says ---------- */
  const up = s => s.charAt(0).toUpperCase() + s.slice(1);
  function hello(list) {
    const w = open4(list).sort((a, b) => a.at - b.at), old = w[0], b = new Set(w.map(x => x.p.id)).size;
    if (!old) return list.length ? 'You answered every round. Press Done Answering, and Claude goes on.' : 'No round waits for you. My hat is off to you.';
    return up(countWord(w.length)) + (w.length === 1 ? ' round waits' : ' rounds wait') + ' for you' + (b > 1 ? ', in ' + countWord(b) + ' buildings' : '') + '. '
      + (w.length === 1 ? 'It is ' : 'The oldest is ') + old.t.round.title + ', from ' + fmtDate(old.at) + '.';
  }
  function line(list) {
    const f = said.startsWith('rd:') ? find(said.slice(3)) : null;
    if (!f) return hello(list);
    return !roundState(f.t).done || list.some(x => x.t === f.t) ? RoundRead.words(f.t.round) : 'You answered this one. Nothing of it waits.';
  }

  /* ---------- search in every round (A5) ---------- */
  /* Each question whose title, words or answer hold every word typed: those found in the title first, then in what you
     answered, then in what was asked, the newest round first. A brainstorm is searched by its lines. */
  function search(typed) {
    const ws = norm(typed).split(/\s+/).filter(Boolean), out = [], has = s => { const n = norm(s); return ws.every(w => n.includes(w)); };
    if (!ws.length) return out;
    for (const p of DB.projects) for (const t of p.todos) {
      const r = t.round; if (!r) continue;
      const add = (k, title, asked, answers) => {
        const own = answers.find(has), rank = has(title) ? 0 : own ? 1 : has([title, asked, ...answers].join('\n')) ? 2 : -1;
        if (rank >= 0) out.push({ p, t, k, title, a: own || answers[0] || '', ws, rank, at: r.at });
      };
      if (isBrainstorm(r)) { brainstormAnswerLines(r).forEach((s, i) => { const x = s.replace(/^\s*(- )?/, ''); if (x) add('#' + i, x, '', []); }); continue; }
      for (const q of r.q.questions) {
        const a = answerOf(r, q.id), note = x => (x && String(x.comment || '').trim() ? '. ' + String(x.comment).trim() : '');
        const rows = ((a && a.items) || []).filter(x => x.answer || x.comment).map(x => (x.label || x.id) + ': ' + (x.answer || '') + note(x));
        const own = a && a.status !== 'batch' && (isAnswered(a) || note(a)) ? [(isAnswered(a) ? answerWords(a, false) : 'Not answered') + note(a)] : note(a) ? [note(a).slice(2)] : [];
        add(q.id, String(q.title || q.question || q.id), String(q.question || ''), [...own, ...(rows.length > 1 && !own.length ? [RoundRead.rowWords(a)] : []), ...rows]);
        for (const f of followsOf(q)) {
          const fa = ((a && a.followups) || []).find(x => x && x.id === f.id);
          add(q.id + '/' + f.id, String(f.title || f.question || f.id), String(f.question || ''), isAnswered(fa) || note(fa) ? [(isAnswered(fa) ? answerWords(fa, false) : 'Not answered') + note(fa)] : []);
        }
      }
    }
    return out.sort((a, b) => a.rank - b.rank || b.at - a.at);
  }
  /* A long answer from just before the words found in it. */
  function near(s, ws) {
    const n = norm(s), i = Math.min(...ws.map(w => n.indexOf(w)).filter(k => k >= 0), Infinity);
    if (i === Infinity || i < 110) return s;                   // the words are in the question, or near its start
    const from = s.lastIndexOf(' ', i - 40);
    return from > 0 ? '…' + s.slice(from) : s;
  }

  /* ---------- the list ---------- */
  const ago = at => { const d = Math.max(0, daysBetween(at, Date.now())); return d === 0 ? 'Today' : d === 1 ? 'Yesterday' : d + ' days'; };
  const leftOf = st => (st.done ? (st.total > 1 ? 'all ' + st.total + ' ' : '') + 'answered' : (st.answered ? st.open + ' of ' + st.total : st.open) + ' left');
  const head = (name, n) => h('h3', { class: 'qs-gh' }, name, h('span', null, String(n)));
  function rowEl(x) {
    const on = x.t.id === cur;
    return h('li', null, h('button', { id: 'qsR-' + x.t.id, class: 'qs-row' + (on ? ' on' : '') + (x.g === 'later' ? ' aside' : ''), type: 'button', 'data-round': x.t.id, 'aria-current': on ? 'true' : null,
      title: x.t.round.title + ', since ' + fmtDate(x.at), onclick: () => pick(x.t.id) },
      h('span', { class: 'qs-th', 'aria-hidden': 'true' }, MapView.thumb(x.p)),
      h('span', { class: 'qs-tx' }, h('b', { dir: 'auto' }, x.t.text), h('span', { dir: 'auto' }, x.p.name)),
      h('span', { class: 'qs-n' }, h('b', { class: x.st.done ? 'all' : null }, leftOf(x.st)), h('span', null, ago(x.at)))));
  }
  function hitEl(x, i) {
    const key = x.t.id + '\n' + x.k;
    return h('li', null, h('button', { id: 'qsH-' + i, class: 'qs-row qs-hit' + (hit === key ? ' on' : ''), type: 'button', 'aria-current': hit === key ? 'true' : null, onclick: () => pick(x.t.id, x.k) },
      h('span', { class: 'qs-hq', dir: 'auto' }, ...Search.marked(x.title, x.ws)), x.a ? h('b', { dir: 'auto' }, ...Search.marked(near(x.a, x.ws), x.ws)) : x.k[0] === '#' ? null : h('i', null, 'Not answered'),
      h('span', { class: 'qs-hw', dir: 'auto' }, x.t.round.title + ', ' + fmtDate(x.at))));
  }
  function listEls(list) {
    if (words.trim()) {
      const H = search(words);
      return H.length ? [head('In your rounds', H.length), h('ul', { class: 'qs-list' }, ...H.slice(0, MOST).map(hitEl)), H.length > MOST ? h('p', { class: 'qs-none' }, 'The first ' + MOST + '. Another word finds fewer.') : null]
        : [h('p', { class: 'qs-none' }, 'No round has that.')];
    }
    if (!list.length) return [h('p', { class: 'qs-none' }, 'No round waits for you.')];
    return GROUPS.flatMap(([g, name]) => { const l = list.filter(x => x.g === g); return l.length ? [head(name, l.length), h('ul', { class: 'qs-list' }, ...l.map(rowEl))] : []; });
  }

  /* ---------- the round ---------- */
  function roundEls() {
    const f = cur && find(cur);
    if (!f) return [h('div', { class: 'qs-empty' }, h('span', { class: 'hat', 'aria-hidden': 'true', html: hatSvg(56) }), h('p', null, 'Pick a round to read it here.')), closer('qs-x alone')];
    const { p, t } = f, r = t.round, st = roundState(t), d = daysBetween(r.at, Date.now());
    return [h('header', { class: 'qs-top' }, h('button', { id: 'qsBack', class: 'icon-btn qs-back', type: 'button', 'aria-label': 'Back to the rounds', html: '&#8592;', onclick: toList }),
      h('span', { class: 'qs-th big', 'aria-hidden': 'true' }, MapView.thumb(p)),
      h('div', { class: 'qs-tt' }, h('h2', { dir: 'auto' }, r.title), h('p', null, h('button', { id: 'qsTask', class: 'qs-task', type: 'button', dir: 'auto', title: 'Open the task', onclick: () => { close(false); FullView.openTask(p.id, t.id); } }, t.text),
        h('span', { dir: 'auto' }, ' · ' + p.name + ' · since ' + fmtDate(r.at) + (d > 1 ? ', ' + d + ' days' : '') + (st.answered ? ' · ' + roundWords(st).replace(/^./, c => c.toLowerCase()) : '')))), closer('qs-x')),
    h('div', { class: 'qs-read', tabindex: '-1' }, RoundRead.el(p, t, speaker(), 'quill')),
    h('footer', { class: 'qs-foot' }, ...News.roundActs(p, t, () => moveOn(t.id)))];
  }
  const closer = cls => h('button', { id: cls.includes('side') ? 'qsCloseList' : 'qsClose', class: 'icon-btn ' + cls, type: 'button', 'aria-label': 'Close', title: 'Close (H)', html: iconSvg('close', 16), onclick: () => close() });

  /* ---------- drawing ---------- */
  /* Each part is drawn again in its place; the field is never touched, so what is typed keeps its caret. The focus goes
     back to the button that had it, and where that is gone, to the round in view. */
  function draw() {
    if (!pop) return;
    const list = grouped(all()), sp = speaker(), a = document.activeElement, had = a && pop.contains(a) && a.id !== 'qsFind' ? a.id || '-' : '';
    if (!words.trim() && !(cur && find(cur))) cur = list.length ? list[0].t.id : '';
    const top = el('.qs-lists').scrollTop, read = el('.qs-read'), at = read ? [read.dataset.of, read.scrollTop] : null;
    const box = el('.qs');
    box.style.setProperty('--ld', sp.color);
    box.classList.toggle('reading', reading);
    el('.qs-who').replaceChildren(h('span', { id: 'qsFace', class: 'ld-say-face qs-face' }, News.faceOf(sp, 92)), h('div', null, h('b', { class: 'ld-name', dir: 'auto' }, sp.name), sp.role ? h('span', { class: 'qs-role', dir: 'auto' }, sp.role) : null,
      h('p', { id: 'qsSay', class: 'ld-says', dir: 'auto' }, line(list))), closer('qs-x side'));
    el('.qs-lists').replaceChildren(...listEls(list).filter(Boolean));
    el('.qs-main').replaceChildren(...roundEls());
    el('.qs-lists').scrollTop = top;
    const now = el('.qs-read');
    if (now) { now.dataset.of = cur; if (at && at[0] === cur) now.scrollTop = at[1]; }
    drawn = sig(list);
    if (had && !pop.contains(document.activeElement)) (had !== '-' && document.getElementById(had) || el('.qs-row.on') || pop.firstChild).focus({ preventScroll: true });
    talk.speak(opens + said, sp.k);
  }
  /* What the screen shows, in short: drawn again only when that changed, so nothing moves under the pointer. */
  function sig(list) {
    const f = cur && find(cur), r = f && f.t.round;
    return JSON.stringify([ymd(), list.map(x => [x.t.id, x.t.text, x.p.name, x.t.round.title, x.st.answered, x.st.total, x.g]), speaker().k, r ? [r.title, r.marked, r.a && r.a.answers, f.t.done, f.t.archived, News.roundDone(f.t), News.isAside(f.t), News.busyOn(f.p, f.t), T3.why(), RoundRead.canAnswer(f.t)] : 0]);
  }
  const talk = News.typer('#qsSay', '#qsFace');
  function say(id) { if (said !== id) { LeaderVoice.hush(); talk.hush(); } said = id; }

  function pick(id, k = '') {
    const f = find(id); if (!f) return;
    cur = id; hit = k ? id + '\n' + k : ''; reading = true;
    if (k && k[0] !== '#') RoundRead.at(f.t, k);
    say('rd:' + id);
    draw();
    const r = el('.qs-read');
    if (!r) return;
    const on = k && r.querySelector('.rr-qs > li.on');
    if (on) show(r, on); else r.scrollTop = 0;
    if (narrowScreen()) $('#qsBack').focus({ preventScroll: true });
  }
  function show(r, e) {
    const a = e.getBoundingClientRect(), b = r.getBoundingClientRect();
    if (a.top < b.top || a.height + 16 > b.height) r.scrollTop += a.top - b.top - 8; else if (a.bottom + 8 > b.bottom) r.scrollTop += a.bottom - b.bottom + 8;
  }
  function toList() { reading = false; draw(); const b = el('.qs-row.on') || el('.qs-row'); if (b) b.focus({ preventScroll: true }); }
  /* A round dealt with, by Done Answering or Later: on to the one after it that still waits, else the one before. */
  function moveOn(id) {
    if (!pop) return;
    if (!words.trim()) {
      const ids = was, i = ids.indexOf(id), now = grouped(all()).filter(x => x.g !== 'later').map(x => x.t.id), still = k => k !== id && now.includes(k);
      cur = ids.slice(i + 1).find(still) || ids.slice(0, Math.max(i, 0)).reverse().find(still) || (find(id) && grouped(all()).some(x => x.t.id === id) ? id : '');
      reading = false;
      say('hi');
    }
    draw();
    const b = el('.qs-row.on'); if (b) { b.focus({ preventScroll: true }); b.scrollIntoView({ block: 'nearest' }); }
  }
  let was = [];                                                // the list as it stood when a button of the round was pressed
  /* Something in the round opened, folded or answered (77-read.js): drawn again where it is. */
  function still(fn, what = '') {
    fn(); draw();
    const r = el('.qs-read'), e = r && what && r.querySelector(what);
    if (e) show(r, e);
  }

  /* ---------- opening and closing ---------- */
  function open() {
    if (pop) return;
    Menu.closeDrawer();
    if (Chat.isFull()) Chat.closeFull(false);
    back = placeOf(); opens++;
    words = ''; hit = ''; said = 'hi'; reading = false;
    const list = grouped(all());
    cur = list.length ? list[0].t.id : '';
    const inp = h('input', { id: 'qsFind', class: 'field', type: 'search', dir: 'auto', placeholder: 'Search every round', 'aria-label': 'Search every round', autocomplete: 'off', oninput: e => { words = e.target.value; hit = ''; if (!words.trim() && !grouped(all()).some(x => x.t.id === cur)) cur = ''; draw(); el('.qs-lists').scrollTop = 0; } });
    const m = h('div', { class: 'modal panel qs', role: 'dialog', 'aria-modal': 'true', 'aria-label': 'The rounds that wait for you', tabindex: '-1' },
      h('aside', { class: 'qs-side' }, h('div', { class: 'qs-who' }), h('div', { class: 'qs-find' }, inp), h('div', { class: 'qs-lists' })), h('section', { class: 'qs-main' }));
    trapTab(m);
    m.addEventListener('keydown', onKey);
    m.addEventListener('click', e => { if (e.target.closest('.qs-foot button')) was = grouped(all()).map(x => x.t.id); }, true);
    pop = h('div', { class: 'backdrop qs-pop', onmousedown: e => { if (e.target === pop) close(); } }, m);
    document.body.append(pop);
    $('#btnRounds').setAttribute('aria-expanded', 'true');
    draw();
    m.focus({ preventScroll: true });
    timer = setInterval(() => { if (!document.hidden) refresh(); }, 5000);
  }
  function close(refocus = true) {
    if (!pop) return false;
    clearInterval(timer);
    talk.hush();
    pop.remove(); pop = null;
    $('#btnRounds').setAttribute('aria-expanded', 'false');
    const pl = back; back = null;
    if (refocus) { if (pl && pl.el.isConnected) pl.el.focus({ preventScroll: true }); focusBack(pl); }
    return true;
  }
  /* A phone's back: from a round to the list first. */
  function goBack() { if (pop && reading && narrowScreen()) { toList(); return true; } return close(); }
  function typing(t) { return !!t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)); }
  /* Inside it: H closes, / goes to the field, the arrows move in the list, Esc empties the field and then closes. No other
     key of the city's acts behind it, but the secretary's. */
  function onKey(e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const inField = e.target.id === 'qsFind', rows = [...pop.querySelectorAll('.qs-lists .qs-row')], i = rows.indexOf(e.target.closest('.qs-row'));
    const go = b => { if (b) { b.focus({ preventScroll: true }); b.scrollIntoView({ block: 'nearest' }); } };
    if (e.key === 'Escape') {
      e.preventDefault(); e.stopPropagation();
      if (words) { words = ''; hit = ''; $('#qsFind').value = ''; if (!grouped(all()).some(x => x.t.id === cur)) cur = ''; draw(); $('#qsFind').focus(); } else close();
    } else if (e.key === 'ArrowDown' && (inField || i >= 0 || e.target === pop.firstChild)) { e.preventDefault(); e.stopPropagation(); go(i < 0 ? el('.qs-row.on') && !inField ? el('.qs-row.on') : rows[0] : rows[i + 1]); }
    else if (e.key === 'ArrowUp' && i >= 0) { e.preventDefault(); e.stopPropagation(); if (i) go(rows[i - 1]); else $('#qsFind').focus(); }
    else if (inField) return;
    else if (e.code === 'KeyH' && !e.repeat) { e.preventDefault(); e.stopPropagation(); close(); }
    else if (e.key === '/') { e.preventDefault(); e.stopPropagation(); $('#qsFind').focus(); }
    else if (e.code === 'Backquote' && !e.shiftKey) return;    // the secretary's key: her panel takes its place (79-secretary.js)
    else if (e.key.length === 1 && e.key !== ' ' || e.key.startsWith('Arrow')) e.stopPropagation();
  }

  /* ---------- the button (B2) ---------- */
  function button(list) {
    const b = $('#btnRounds'); if (!b) return;
    const n = open4(list).length;
    if (counted === String(n)) return;
    counted = String(n);
    b.querySelector('.qs-c').textContent = n ? String(n) : '';
    const says = n ? plural(n, 'round waits', 'rounds wait') + ' for you' : 'Every round you were asked';
    b.title = touchScreen() ? says : says + ' (H)';
    b.setAttribute('aria-label', n ? 'Rounds: ' + says : 'Rounds');
  }
  function refresh() {
    const list = grouped(all());
    button(list);
    if (pop && sig(list) !== drawn) draw();
  }
  function init() {
    $('#briefRow').append(h('button', { id: 'btnRounds', class: 'btn btn-small', type: 'button', 'aria-haspopup': 'dialog', 'aria-expanded': 'false', onclick: () => open() }, h('span', { class: 'hat', 'aria-hidden': 'true', html: hatSvg(14) }), 'Rounds', h('span', { class: 'qs-c' })));
    window.addEventListener('keydown', e => {
      if (e.code !== 'KeyH' || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.repeat || typing(e.target)) return;
      if (Confirm.isOpen() || Panel.isOpen() || QuickAdd.isOpen()) return;
      e.preventDefault();
      if (pop) close(); else open();
    });
    refresh();
  }
  return { init, open, close, back: goBack, refresh, still, isOpen: () => !!pop, _test: { all: () => grouped(all()).map(x => ({ tid: x.t.id, title: x.t.round.title, g: x.g, left: x.st.open })), search, cur: () => cur } };
})();
