/* ---------- A round read in its conversation (Stuck Rounds, Round 1, B1) ----------
   His task "Wizard rounds can get stuck" in Nullovation City Hall, Leader Large Panel: "the [Read] button, I want ways to
   make reading the round quick and useful". His answer: "Only when You expand it. it doesn't come expanded, I love the
   elegancy of when it is small. when I click read it opens, with the wizard leader shown on the card, he talks too with
   sound, and you can take Claude picks in one press or answer them. if claude doesn't recommend all, it will take answers
   with only Claude recommendations in. the rest are left open, but I have to click wizard it to open the round."
   The round's part in the leader's panel, small until Read is pressed: then whoever holds wizard rounds (Quill) says what
   is asked, aloud, over the questions, a line each with your answer, else Claude's pick. A line opens on the question, why
   Claude picks it and the choices, and a click on one answers it there (Rounds.answer writes it where the wizard does). A
   number, an order or a bracket takes Claude's pick here, and anything else in the wizard, as your own words and notes do.
   The buttons are the part's (77-news.js, roundPage). What is open lasts while the page does. */
const RoundRead = (() => {
  const open = new Set(), line = new Map(), all = new Set();   // rounds being read; the question opened in each; those whose every line shows
  const MOST = { mid: 6, full: 12, quill: 12 };                // lines before the fold, inside a building, large, and on Quill's screen
  /* drawn again where it is: on Quill's screen (77-quill.js) while that is open, else in the conversation */
  const still = (fn, show = '') => (QuillScreen.isOpen() ? QuillScreen.still(fn, show) : Chat.still(fn, show));
  const key = t => t.id + '\n' + (t.round ? t.round.title : '');
  const isOpen = t => !!t && !!t.round && open.has(key(t));
  const canAnswer = t => !!(t && t.round && !isBrainstorm(t.round) && !t.done && !t.archived && typeof ClaudeWork !== 'undefined' && ClaudeWork.folder());
  let talk = '', typed = {};                                   // the round being said aloud, and each view's typed line

  function openIt(t) {
    if (isOpen(t)) return;
    open.add(key(t)); talk = key(t);
    for (const T of Object.values(typed)) T.hush();
  }
  function flip(t) {
    if (isOpen(t)) { open.delete(key(t)); line.delete(key(t)); all.delete(key(t)); if (talk === key(t)) { talk = ''; for (const T of Object.values(typed)) T.hush(); } Chat.still(() => {}); return; }
    openIt(t);
    Chat.still(() => {}, '.rr');
  }

  /* One of its questions opened in it, as a search on Quill's screen finds it: q, or q/f for a follow-up. */
  function at(t, lk) { line.set(key(t), lk); all.add(key(t)); }

  /* what the wizard leader says of it */
  function words(r) {
    const st = roundState({ round: r }), n = x => countWord(x), up = s => s.charAt(0).toUpperCase() + s.slice(1), qs = x => n(x) + (x === 1 ? ' question' : ' questions');
    if (st.brainstorm) return 'A brainstorm is all yours: Claude has no picks in it. Open it in the wizard.';
    if (st.done) return st.skipped ? up(n(st.answered)) + ' of ' + n(st.total) + ' answered, the rest skipped.' : 'Every question is answered. Press Done Answering, and Claude goes on.';
    const left = roundState({ round: { ...r, a: answerRound(r, pickEdits(r)) } }).open, has = st.open - left;
    const what = !has ? 'Claude has no pick for ' + (st.open === 1 ? 'it' : 'any of them') + ', so ' + (st.open === 1 ? 'it is' : 'they are') + ' yours.'
      : left ? 'Claude has a pick for ' + n(has) + '. The other ' + (left === 1 ? 'one is' : n(left) + ' are') + ' yours.'
        : st.open === 1 ? 'Claude has a pick for it. One press takes it.' : 'Claude has a pick for each. One press takes them, or change any you like.';
    return (st.answered ? up(n(st.answered)) + ' of ' + n(st.total) + ' answered, ' + n(st.open) + ' to go. ' : up(qs(st.open)) + ' for you. ') + what;
  }

  /* the questions as lines: each with its answer so far and Claude's pick, a follow-up under the one that opens it */
  function lines(r) {
    const out = [];
    for (const q of r.q.questions) {
      const a = answerOf(r, q.id), pick = pickWords(q, a);
      const rows = kindOfQ(q) === 'batch' && a ? (a.items || []).filter(x => x.answer).length : 0;
      out.push({ q, a, pick, got: rows ? rowWords(a) + (rows < q.items.length ? ', ' + (q.items.length - rows) + ' to go' : '') : kindOfQ(q) !== 'batch' && isAnswered(a) ? answerWords(a, false) : '' });
      for (const f of followsOf(q)) {
        const fa = ((a && a.followups) || []).find(x => x && x.id === f.id) || null;
        if (isAnswered(a) ? followOpens(f, a) : q.recommend != null && (!Array.isArray(f.when) || !f.when.length || f.when.includes(q.recommend)))
          out.push({ q: f, of: q, wait: !isAnswered(a), a: fa, pick: pickWords(f, fa), got: isAnswered(fa) ? answerWords(fa, false) : '' });
      }
    }
    return out;
  }
  /* A table's answers in short: "Build it (5), Leave it (1)". */
  function rowWords(a) {
    const by = new Map();
    for (const x of a.items || []) if (x.answer) by.set(x.answer, (by.get(x.answer) || 0) + 1);
    return [...by].map(([k, n]) => (by.size === 1 ? k + (n > 1 ? ' (all ' + n + ')' : '') : k + ' (' + n + ')')).join(', ');
  }
  const hat = (n, on = true) => h('span', { class: 'hat rr-hat' + (on ? '' : ' no'), 'aria-hidden': 'true', html: hatSvg(n) });

  function el(p, t, sp, view) {
    const r = t.round, k = key(t), id = s => 'rr' + s + '-' + view;
    const who = view === 'quill' ? null : h('div', { class: 'rr-who' }, h('span', { id: id('Face'), class: 'ld-say-face rr-face' }, News.faceOf(sp, view === 'full' ? 72 : 60)),
      h('div', { class: 'rr-w' }, h('b', { class: 'ld-name', dir: 'auto' }, sp.name), sp.role ? h('span', { class: 'rr-role', dir: 'auto' }, sp.role) : null, h('p', { id: id('Say'), class: 'ld-says', dir: 'auto' }, words(r))));
    const box = h('div', { class: 'rr' }, who, isBrainstorm(r) ? Rounds.answersList(r, roundState(t)) : list(p, t, k, view));
    box.style.setProperty('--ld', sp.color);
    return box;
  }
  function list(p, t, k, view) {
    const ls = lines(t.round), most = all.has(k) || ls.length <= MOST[view] + 1 ? ls.length : MOST[view], can = canAnswer(t), on = line.get(k);
    const show = ls.slice(0, most), rest = ls.length - most;
    return h('ul', { class: 'rr-qs' }, ...show.map((x, i) => {
      const lk = (x.of ? x.of.id + '/' : '') + x.q.id, isOn = on === lk, note = x.a && String(x.a.comment || '').trim();
      const set = v => Rounds.answer(getProject(p.id), t, [x.of ? { q: x.of.id, f: x.q.id, v } : { q: x.q.id, v }]);
      return h('li', { class: (x.of ? 'sub' : '') + (isOn ? ' on' : '') },
        h('button', { id: 'rrQ-' + view + '-' + i, class: 'rr-q', type: 'button', 'aria-expanded': String(isOn), onclick: e => { e.stopPropagation(); still(() => { if (isOn) line.delete(k); else line.set(k, lk); }, isOn ? '' : '.rr-qs > li.on'); } },
          h('span', { class: 'rr-t', dir: 'auto' }, String(x.q.title || x.q.question || x.q.id)),
          x.got ? h('span', { class: 'rr-a own', dir: 'auto' }, x.got) : h('span', { class: 'rr-a' + (x.pick ? '' : ' none') }, x.pick ? hat(11) : null, h('span', { dir: 'auto' }, x.pick ? h('span', { class: 'sr-only' }, 'Claude picks ') : null, x.pick || 'only you know'))),
        isOn ? h('div', { class: 'rr-more' }, x.q.question ? h('p', { class: 'rr-ask', dir: 'auto' }, ...Markdown.links(x.q.question)) : null, x.q.because ? h('p', { class: 'rr-why', dir: 'auto' }, h('b', null, 'Claude: '), ...Markdown.links(x.q.because)) : null,
          note ? h('p', { class: 'rr-why', dir: 'auto' }, h('b', null, 'Your note: '), note) : null, kindOfQ(x.q) === 'batch' ? rows(p, t, x, view + '-' + i, can) : choices(x, set, view + '-' + i, can)) : null);
    }), rest > 0 ? h('li', { class: 'rest' }, h('button', { id: 'rrAll-' + view, class: 'rr-all', type: 'button', onclick: e => { e.stopPropagation(); still(() => all.add(k)); } }, rest + ' more')) : null);
  }
  /* A question's choices, the one you picked lit, Claude's under its hat; a click on yours takes it off again. */
  function choices(x, set, id, can) {
    const q = x.q, kind = kindOfQ(q), mine = isAnswered(x.a) ? x.a.answer : null;
    if (x.wait) return h('p', { class: 'rr-why' }, 'It opens with the answer over it.');
    const same = v => JSON.stringify(v) === JSON.stringify(mine);
    const opt = (v, name, text, i) => h('button', { id: 'rrO-' + id + '-' + i, class: 'rr-opt' + (same(v) ? ' on' : ''), type: 'button', role: 'radio', 'aria-checked': String(same(v)), disabled: !can,
      onclick: e => { e.stopPropagation(); still(() => { set(same(v) ? null : v); }); } }, hat(12, JSON.stringify(v) === JSON.stringify(q.recommend)), h('span', null, h('b', { dir: 'auto' }, name), text ? h('span', { dir: 'auto' }, text) : null));
    const list = kind === 'one' ? (q.options || []).map((o, i) => opt(optLabel(o), optLabel(o), optText(o), i)) : q.recommend != null ? [opt(q.recommend, x.pick || answerWords(entryWith(q, null, q.recommend), false), '', 0)] : [];
    /* an answer of another kind: your own words, or a number or an order set in the wizard */
    const other = mine != null && !list.some(b => b.getAttribute('aria-checked') === 'true') ? h('p', { class: 'rr-why', dir: 'auto' }, h('b', null, 'Your answer: '), x.got) : null;
    return h('div', { class: 'rr-opts', role: 'radiogroup', 'aria-label': String(q.title || q.id) }, other, ...list, kind === 'one' ? null : h('p', { class: 'rr-why' }, 'For another ' + (kind === 'number' ? 'number' : kind === 'rank' ? 'order' : 'answer') + ', answer it in your wizard.'));
  }
  /* A table: each of its rows with the same choices, side by side. */
  function rows(p, t, x, id, can) {
    const had = new Map(((x.a && x.a.items) || []).map(y => [y.id, y])), q = x.q;
    return h('div', { class: 'rr-rows' }, ...q.items.map((it, i) => {
      const was = had.get(it.id) || {}, mine = String(was.answer || ''), labels = (q.options || []).map(optLabel);
      return h('div', { class: 'rr-row' }, h('div', { class: 'rr-row-t' }, h('b', { dir: 'auto' }, String(it.label || it.id)), typeof it.note === 'string' && it.note ? h('span', { dir: 'auto' }, it.note) : null,
        mine && !labels.includes(mine) ? h('span', { dir: 'auto' }, 'Your answer: ' + mine) : null, was.comment ? h('span', { dir: 'auto' }, 'Your note: ' + was.comment) : null),
        h('div', { class: 'rr-row-o', role: 'radiogroup', 'aria-label': String(it.label || it.id) }, ...labels.map((l, j) => h('button', { id: 'rrR-' + id + '-' + i + '-' + j, class: 'rr-pill' + (l === mine ? ' on' : ''), type: 'button', role: 'radio', 'aria-checked': String(l === mine), disabled: !can,
          title: l === it.recommend ? 'Claude picks it' + (it.because ? ': ' + it.because : '') : null, onclick: e => { e.stopPropagation(); still(() => { Rounds.answer(getProject(p.id), t, [{ q: q.id, row: it.id, v: l === mine ? null : l }]); }); } }, l === it.recommend ? hat(11) : null, l))));
    }));
  }

  /* After a view of the panel is drawn: the leader's line types out, aloud, once each time a round is opened. */
  function drawn(root, view, sp, large) {
    const say = root.querySelector('#rrSay-' + view);
    if (!say || !talk || say.classList.contains('typing') || (view === 'mid' && large)) return;      // said once, in the large view over the building's
    const T = typed[view] || (typed[view] = News.typer('#rrSay-' + view, '#rrFace-' + view)), l = holderOf('rounds');
    if (T.state().id !== 'rd:' + talk) LeaderVoice.hush();           // one at a time
    T.speak('rd:' + talk, l ? 'ld:' + l.id : sp.k);
  }
  return { isOpen, open: openIt, flip, at, canAnswer, el, drawn, words, rowWords };
})();
