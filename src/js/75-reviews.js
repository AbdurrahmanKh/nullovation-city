/* ---------- Extra review (1.0.24, his task "Add Extra review to an attack"; made his task "Make Extra report a glorious
   feature": "I tried it, it is really good, I want to make it better. emphasize it so users will use it more"; Extra Review,
   Rounds 1 and 2) ----------
   A second Claude that never saw the work reads it and uses it. A real problem is fixed first; the rest comes to you. What
   is on the page of it is here; the watcher does it (nullovation-t3-links.py), and 75-attack.js keeps the records.
   - Who does it: whoever holds Reviews in the City Council, else each building's own leader (part 3).
   - The button beside Attack has that leader rising out of it, asleep until pressed (part 1). Awake, a magnifier is on each
     task, each wave and the final result: what is lit is looked at. Claude's analysis lights the ones worth it, with why
     behind the ?; with no analysis every task is (part 2).
   - What came of it: one line at the top of the attack (part 4), one page with a line a review, New until you opened it (part
     5), a message after each wave (6), and under each task in the report once the attack is over (7).
   - Each thing it found is answered where you read it: into the next wave, a task for later, or No (part 9); once the attack
     is over, into a new attack (10). A task made of one says who suggested it (11), found by the review that names it, so
     nothing new is kept.
   - Everything a wave merged, or the whole attack, looked at together while the full tests run: the push waits for both (12).
   - How it was built: a big feature's short story, folded to its headline under its review, with Ask how it works at its end;
     a finished task with no story has the button alone.
   - Review it, by hand: on a task that is merged, and beside Commit and push (14). The second is kept on the building
     (reviews), shaped as an attack of one task, so it is read and answered the same way.
   On a phone it is read, and answered with Make it a task and No: nothing is sent from there. */
const Reviews = (() => {
  const WHOLE = 'whole', FINAL = 'final', WAVE_NAME = 'What the reviews found', PRESS_MS = 20000, LOST_MS = 5 * 60e3;
  const kit = () => Attack.kit;
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const phone = () => touchScreen();

  /* ---------- who does it ---------- */
  function lead(p) {
    const l = holderOf('reviews');
    return l ? { k: 'ld:' + l.id, l, name: leaderName(l), role: l.role, color: l.color } : News.speakerOf(p);
  }
  const first = p => Attack.leadName(lead(p));
  const tint = (el, p) => { el.style.setProperty('--ld', lead(p).color); return el; };
  function face(p, size) {
    const s = lead(p);
    return tint(h('span', { class: 'rv-face', 'aria-hidden': 'true' }, Leaders.face(s.l || WORKER, size)), p);
  }

  /* ---------- the stamp (The Leader of Reviews, Round 1) ---------- */
  /* A round seal, two rings of ink and a mark in the middle, in the color of whoever does the reviews: large on a review
     you opened, smaller on the message after a wave, and one ring on a row. Drawn once as a mask, a pixel at a time, so the
     color stays in the style. mark: one of STAMP_MARKS; size: big, mid or small. */
  const masks = new Map();                                   // a mark and whether it is the small one -> its picture's address
  function maskOf(m, small) {
    const k = m.id + small;
    if (masks.has(k)) return masks.get(k);
    const n = small ? 22 : 44, mid = n / 2, x2 = small ? 1 : 2, off = small ? 5 : 11, c = document.createElement('canvas'), g = c.getContext('2d');
    c.width = c.height = n;
    const ring = (r, dashes = 0) => { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const dx = x + 0.5 - mid, dy = y + 0.5 - mid, d = Math.hypot(dx, dy);
      if (d >= r - 1 && d < r && (!dashes || Math.floor((Math.atan2(dy, dx) + Math.PI) / (2 * Math.PI) * dashes) % 2 === 0)) g.fillRect(x, y, 1, 1);
    } };
    ring(mid);
    if (!small) { ring(21); ring(18, 40); }
    m.rows.forEach((row, y) => [...row].forEach((ch, x) => { if (ch === '#') g.fillRect(off + x * x2, off + y * x2, x2, x2); }));
    if (!small) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if ((x * 37 + y * 91 + (x * y) % 13 * 17) % 29 === 0) g.clearRect(x, y, 1, 1);        // where the ink did not take
    masks.set(k, 'url(' + c.toDataURL() + ')');
    return masks.get(k);
  }
  function stamp(p, size, mark = markOf(holderOf('reviews'))) {
    const e = h('span', { class: 'rv-stamp ' + size, 'data-mark': mark.id, 'aria-hidden': 'true' });
    e.style.setProperty('--mask', maskOf(mark, size === 'small'));
    return p ? tint(e, p) : e;
  }
  /* It lands once, the first time you open a review: a moment later a page drawn again has it where it is. */
  const LAND_MS = 400, landing = new Map();                  // a review -> when it was first opened
  const land = (a, x) => { if (unread(a, x)) landing.set(a.id + x.key, Date.now()); };
  const lands = (a, x) => Date.now() - (landing.get(a.id + x.key) || 0) < LAND_MS;

  /* ---------- the reviews of an attack, and what is left to answer ---------- */
  const recordsOf = p => [...(p.attacks || []), ...(p.reviews || [])];
  const taskOf = (p, x) => (x && x.id && p.todos.find(t => t.id === x.id)) || null;
  /* A look at everything together reads as one more task of it. key: its name on the page; file: what its files go by. */
  function wholeRow(a, w = null) {
    const at = w || a, all = !w || (a.final && !a.waves.slice(a.waves.indexOf(w) + 1).length);
    return at.whole ? { key: WHOLE + '-' + at.id, file: WHOLE, whole: true, id: '', w: at.id, title: all ? 'The final result' : 'All of wave ' + w.n + ', together', review: at.whole } : null;
  }
  function of(a) {
    const rows = kit().rowsOf(a).filter(x => x.review);
    if (!a.waves) return [...rows, wholeRow(a)].filter(Boolean);
    const at = a.waves.filter(w => w.at), ids = new Set(at.map(w => w.id));
    return [...at.flatMap(w => [...rows.filter(x => x.w === w.id), wholeRow(a, w)]), ...rows.filter(x => !ids.has(x.w))].filter(Boolean);
  }
  /* New until you opened it; those of an attack you put away count as read, but for one asked for by hand since. */
  const unread = (a, x) => !x.review.seen && (!a.end || !!a.tab || x.review.by === 'hand');
  /* A problem nobody fixed, and nobody is fixing, is yours to answer as the rest is: the attack was over, or went on without. */
  const unfixed = (a, x) => !x.review.fixedAt && !x.review.going && (!!x.merged || !!x.whole || !!a.hand);
  const madeOf = (p, y) => (y.task && p.todos.find(t => t.id === y.task)) || null;
  function found(p, a, x) {
    const row = (y, k, must) => { const made = madeOf(p, y); return { p, a, x, y, k: a.id + '-' + x.key + '-' + k, must, made, no: !made && (!!y.no || !!y.task) }; };      // a task you deleted again was a No
    return [...(unfixed(a, x) ? x.review.critical.map((y, i) => row(y, 'c' + i, true)).filter(f => !f.y.left) : []), ...x.review.rest.map((y, i) => row(y, 'r' + i, false))];
  }
  const leftIn = (p, a, x) => found(p, a, x).filter(f => !f.made && !f.no);
  const left = (p, a) => of(a).flatMap(x => leftIn(p, a, x));
  const fixedIn = x => (x.review.fixedAt ? x.review.critical.filter(c => !c.left).length : 0);
  function read(p, a, xs) {
    let any = false;
    for (const x of xs) if (!x.review.seen) { x.review.seen = Date.now(); any = true; }
    if (any) { changed(p, { touch: false }); refreshAll(); }
  }
  function refreshAll() {
    Attack.refresh();
    if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshRounds();
    if (typeof News !== 'undefined') News.redraw();
    if (typeof Chat !== 'undefined') Chat.refresh();
  }

  /* ---------- 1. the button, its leader out of it ---------- */
  const SAYS = ['When Claude says a task is done, a second Claude that never saw the work reads it and uses it, while the other tasks go on.',
    'A real problem is fixed before the task merges. Anything smaller comes to you as a report, and you can make tasks of it.', 'It costs one more conversation for each thing it looks at, so your usage goes faster.'];
  const reviewing = () => T3.able('reviewing'), looking = () => T3.able('looking');
  const awake = (p, r) => !!(r ? r.a.review : kit().planOf(p).review);
  const ZED = '<svg viewBox="0 0 26 24" width="26" height="24" shape-rendering="crispEdges" fill="currentColor"><path class="z1" d="M1 17h5v1H5v1H4v1H3v1h3v1H1v-1h1v-1h1v-1h1v-1H1z"/><path class="z2" d="M8 9h6v1h-1v1h-1v1h-1v1h-1v1h4v1H8v-1h1v-1h1v-1h1v-1h1v-1H8z"/><path class="z3" d="M17 0h8v2h-2v1h-1v1h-1v1h-1v1h-1v1h6v2h-8V7h1V6h1V5h1V4h1V3h1V2h-5z"/></svg>';
  function lineOf(p, r, on) {
    if (r) {
      const all = kit().nowIn(r.a), n = all.filter(x => x.review).length, to = all.filter(x => !x.review && !x.merged && x.look !== false).length;
      return !on ? 'Asleep' : to ? (n ? n + ' done, ' : '') + to + ' to go' : n ? 'All ' + n + ' done' : wholeOf(p, r.a) ? 'Ready when you are' : 'Nothing picked';
    }
    const ids = p.todos.filter(t => kit().picked().has(t.id)).map(t => t.id), n = ids.length, m = ids.filter(k => planned(p, k)).length, said = ids.some(k => (saysOf(p, k) || {}).why);
    if (!on) return said && m && m < n ? m + ' of the ' + n + ' are worth a look' : 'Asleep';
    return !n ? 'Ready when you are' : !m ? (planned(p, FINAL) ? 'I\u2019ll look at the result' : 'Nothing picked') : 'I\u2019ll look at ' + (m === n ? (n === 1 ? 'it' : 'all ' + n) : m + ' of the ' + n);
  }
  /* boxAt: when a running attack's was last pressed, for the watcher's word to wait for it */
  function button(p, r, boxAt) {
    const on = awake(p, r), can = reviewing(), s = lead(p), name = first(p), line = lineOf(p, r, on);
    return tint(h('button', { id: 'atkReview', class: 'rvb' + (on ? ' on' : ''), type: 'button', 'aria-pressed': String(on), 'aria-label': 'Extra review: ' + line, disabled: !can && !on,
      title: !can ? 'Run the T3 setup again first, in Settings, Links' : on ? 'Back to sleep: ' + name + ' reviews nothing more' : 'Wakes ' + name + ', who reads and tries the finished tasks',
      onclick: async () => {
        const now = !on;
        if (!r) kit().setPlan(p, x => { if (now) x.review = true; else delete x.review; });
        else if (await T3.tune(kit().runId(r.a), { do: 'review', on: now })) { boxAt.set(kit().runId(r.a), Date.now()); if (now) r.a.review = true; else delete r.a.review; changed(p, { touch: false }); tellWhole(r); }
        Attack.refresh(true); kit().focusIn('#atkReview');
      } },
      h('span', { class: 'rvb-pic', 'aria-hidden': 'true' }, Leaders.face(s.l || WORKER, 68)), on ? null : h('span', { class: 'rvb-z', 'aria-hidden': 'true', html: ZED }),
      h('span', { class: 'rvb-t' }, h('b', null, 'Extra review'), h('span', { class: 'rvb-s' }, line))), p);
  }

  /* ---------- 2. the magnifiers: what is looked at ---------- */
  const saysOf = (p, k) => (kit().planOf(p).looks || {})[k] || null;
  /* before the attack: as you left it, else as Claude's analysis says, else every task and nothing together */
  const planned = (p, k) => { const s = saysOf(p, k); return s ? s.on : k !== FINAL; };
  const putPlan = (p, k, on) => kit().setPlan(p, x => { x.looks = { ...x.looks, [k]: { ...(x.looks || {})[k], on, own: true } }; });
  /* What the run at work is looked at together for, once its tasks are in: the attack from its start when this is its last
     wave, or this wave. */
  const lastRun = (p, a) => !kit().laterOf(a).some(w => kit().waveTasks(p, w).length);
  const wholeOf = (p, a) => (a.final && lastRun(p, a) ? FINAL : (kit().waveNow(a) || {}).look ? 'wave' : '');
  /* The watcher is told when that changed: pressed here, or the waves to come did. Asked once, then again only after a while. */
  const asked = new Map();                                   // run id -> { want, at }
  function tellWhole(r) {
    const id = kit().runId(r.a), v = kit().viewOf(r.a), want = wholeOf(r.p, r.a), was = asked.get(id), w = T3.watched();
    if (!v || v.state !== 'running' || !looking() || !w || !w.running || (v.whole || '') === want) { if (v && (v.whole || '') === want) asked.delete(id); return; }
    if (was && was.want === want && Date.now() - was.at < PRESS_MS) return;
    asked.set(id, { want, at: Date.now() });
    T3.tune(id, { do: 'look', key: WHOLE, on: !!want, ...(want ? { of: want } : {}) });
  }
  function mag(p, { key, on, what, why = '', press }) {
    const name = first(p);
    return tint(h('button', { class: 'atk-need rv-mag' + (on ? ' on' : ''), type: 'button', 'aria-pressed': String(on), 'data-key': 'rvm-' + key, 'aria-label': 'Review ' + what,
      title: (on ? name + ' looks at ' + what : 'Not reviewed') + (why ? '. Claude says: ' + endStop(why) : '.') + (on ? ' Click to leave it out' : ' Click to add it'),
      onclick: e => { e.stopPropagation(); press(!on); } }, iconEl('review', 14)), p);
  }
  const redraw = () => Attack.refresh(true);
  /* on a task's row before the attack, and on one to add to it */
  function pickMag(p, t) {
    if (!awake(p, kit().here()) || !looking() || (kit().here() || {}).a && kit().here().a.one || !kit().picked().has(t.id)) return null;
    return mag(p, { key: t.id, on: planned(p, t.id), what: 'this task', why: (saysOf(p, t.id) || {}).why, press: on => { putPlan(p, t.id, on); redraw(); } });
  }
  const waveWords = n => 'wave ' + n + ', all of it together, before its push';
  const planWaveMag = (p, w) => (awake(p, null) && looking() ? mag(p, { key: 'wave' + w.n, on: !!(kit().planOf(p).waves[w.i] || {}).look, what: waveWords(w.n), press: on => { kit().setPlan(p, x => { if (on) x.waves[w.i].look = true; else delete x.waves[w.i].look; }); redraw(); } }) : null);
  const finalEl = m => h('div', { class: 'rv-final' }, h('span', { class: 'rv-final-t' }, h('b', null, 'The final result'), ' ', 'everything together, just before the push'), m);
  /* the picking's last line */
  const planFinal = p => (awake(p, null) && looking() && kit().picked().size ? finalEl(mag(p, { key: FINAL, on: planned(p, FINAL), what: 'the final result', why: (saysOf(p, FINAL) || {}).why, press: on => { putPlan(p, FINAL, on); redraw(); } })) : null);
  /* in a running attack: a task at work, until its review or its merge; one of a wave to come; a wave; and the final result */
  const ON_IT = ['starting', 'working', 'waiting', 'round', 'idle', 'stopped'];
  function rowMag(r, x, vt) {
    if (!vt || !awake(r.p, r) || r.a.one || !looking() || x.review || x.merged || x.let || !ON_IT.includes(vt.state) || vt.step === 'review' || vt.step === 'fix') return null;
    return mag(r.p, { key: x.key, on: x.look !== false, what: 'this task', press: async on => {
      if (!await T3.tune(kit().runId(r.a), { do: 'look', key: x.key, on })) return;
      pressedAt.set(x.key, Date.now()); if (on) delete x.look; else x.look = false; changed(r.p, { touch: false }); redraw();
    } });
  }
  const pressedAt = new Map();                               // a task's key -> when its magnifier was last pressed: the watcher's word waits for it
  /* edits a wave to come, and tells the watcher when it starts by itself */
  function editLater(r, fn) { const was = kit().waveState(r.a); fn(); changed(r.p, { touch: false }); if (r.a.auto && !kit().between(r.a)) kit().tellWaves(r, was); tellWhole(r); redraw(); }
  function laterMag(p, t) {
    const r = kit().runOf(p), row = r && kit().laterOf(r.a).flatMap(w => w.tasks).find(y => y.id === t.id);
    if (!row || !awake(p, r) || !looking() || !kit().canSort(r.a)) return null;
    return mag(p, { key: t.id, on: row.look !== false, what: 'this task', press: on => editLater(r, () => { if (on) delete row.look; else row.look = false; }) });
  }
  function waveMag(r, w, at) {
    if (!awake(r.p, r) || !looking() || at === 'done' || (at === 'work' && (kit().viewOf(r.a) || {}).state !== 'running') || (at !== 'work' && !kit().canSort(r.a))) return null;
    return mag(r.p, { key: 'wave' + w.n, on: !!w.look, what: waveWords(w.n), press: on => editLater(r, () => { if (on) w.look = true; else delete w.look; }) });
  }
  function finalMag(r) {
    if (!awake(r.p, r) || !looking() || r.a.one || ((kit().viewOf(r.a) || {}).state !== 'running' && !kit().between(r.a)) || !kit().canSortOrOne(r.a)) return null;
    return mag(r.p, { key: FINAL, on: !!r.a.final, what: 'the final result', press: on => editLater(r, () => { if (on) r.a.final = true; else delete r.a.final; }) });
  }
  /* under the waves to come; with none, it is on the last step's own row */
  const runFinal = r => { const m = lastRun(r.p, r.a) ? null : finalMag(r); return m ? finalEl(m) : null; };
  /* Behind its ?: what it is, and what Claude's analysis says of the ones picked. */
  function says(p, r, open) {
    if (!open) return null;
    const list = r || !looking() ? [] : [...kit().picked()].map(id => p.todos.find(t => t.id === id)).filter(t => t && (saysOf(p, t.id) || {}).why).map(t => ({ text: t.text, ...saysOf(p, t.id) })), f = !r && looking() && saysOf(p, FINAL);
    if (f && f.why && list.length) list.push({ text: 'The final result', ...f });
    const worth = x => (typeof x.said === 'boolean' ? x.said : x.on);
    const grp = (head, rows) => (rows.length ? [h('p', { class: 'rv-why-h' }, head), h('ul', { class: 'rv-why' }, rows.map(x => h('li', null, h('b', { dir: 'auto' }, x.text), h('span', { dir: 'auto' }, endStop(x.why)))))] : []);
    return tint(h('div', { class: 'atk-says rv-says' }, SAYS.map(x => h('p', null, x)), ...grp('Claude says these are worth it', list.filter(worth)), ...grp('And these are not', list.filter(x => !worth(x)))), p);
  }

  /* ---------- 4. one line at the top of the attack ---------- */
  function topLine(p, a) {
    const rows = of(a), n = rows.length, un = rows.filter(x => unread(a, x)).length, k = n ? left(p, a).length : 0;
    if (!n) return null;
    return tint(h('div', { class: 'rvl' + (un ? ' new' : '') }, face(p, 30), h('p', null, h('b', null, plural(n, 'review', 'reviews')), un ? [', ', h('b', { class: 'rvl-new' }, un + ' not read')] : ', all read', k ? h('span', null, k + ' to answer') : null),
      h('button', { class: 'btn btn-small ' + (un ? 'rvl-go' : 'btn-quiet'), type: 'button', 'data-key': 'rv-top-' + a.id, title: 'What it tried, what it had fixed, and what is left for you', onclick: () => open(p, a) }, (un ? 'Read ' : 'Open ') + (n === 1 ? 'it' : 'them'))), p);
  }
  const count = (p, a) => { const n = left(p, a).length; return n ? h('span', { class: 'rv-count' }, n + ' not answered') : null; };

  /* ---------- 5, 9 and 10. reading them, and answering what they found ---------- */
  /* Where what it found can be built: the running attack's next wave with room, or a new one; with none running, a new attack. */
  function roomIn(p, a, n = 1) {
    if (phone()) return null;
    const r = kit().runOf(p), x = r && (r.a === a || a.end) ? r.a : null;
    if (!x) return a.end && !r ? { new: true } : null;
    const v = kit().viewOf(x);
    if (x.one || (v && v.state === 'stopping') || (x.waves && !kit().canSort(x)) || (v && v.then && !T3.able('waving'))) return null;
    const w = kit().laterOf(x).find(y => kit().waveTasks(p, y).length + n <= kit().PICK_MAX);
    return w ? { r, w } : (x.waves || []).length < WAVES_MAX ? { r } : null;
  }
  const roomWords = at => (at.new ? ['Add to a new attack', n => 'Add all ' + n + ' to a new attack'] : at.w ? ['Add to wave ' + at.w.n, n => 'Add all ' + n + ' to wave ' + at.w.n] : ['Add to a new wave', n => 'Add all ' + n + ' to a new wave']);
  const fresh = new Set();                                   // the tasks made on the page that is open, each with its title and description to change there
  function makeTask(f) {
    const { p, x, y } = f, from = taskOf(p, x), ms = from && liveMilestones(p).find(m => m.id === from.milestoneId), t = addTaskLine({ p, msId: ms ? ms.id : defaultMilestone(p), title: y.title, due: '' }), text = y.text || y.why;
    if (text) t.description = text;
    y.task = t.id; delete y.no; fresh.add(t.id);
    return t;
  }
  function addAll(fs, a, again) {
    const p = fs[0].p, at = roomIn(p, a, fs.length);
    if (!at) return;
    const ids = fs.map(f => makeTask(f).id);
    if (at.new) { changed(p); Panel.close(); Attack.pickNew(p, ids, WAVE_NAME); return; }
    kit().intoWave(at.r, ids, at.w || null, WAVE_NAME);
    changed(p); again(); refreshAll();
  }
  /* where a task made of one is now */
  function whereIs(p, t) {
    if (t.done) return 'Done';
    const r = kit().runOf(p), w = r && kit().laterOf(r.a).find(y => y.tasks.some(x => x.id === t.id)), x = r && kit().inIt(r.a).find(y => y.id === t.id);
    return w ? 'In wave ' + w.n : x ? 'In the attack' : 'In your tasks';
  }
  const goTo = (p, t) => { Panel.close(); MapView.light(null); FullView.openTask(p.id, t.id); };
  /* one thing it found: to answer, said No to, or added, to read and change in its place */
  function foundEl(f, again) {
    const { p, a, y, k, made, no } = f, text = y.text || y.why || '';
    const B = (label, cls, title, go, key) => h('button', { class: 'btn btn-small ' + cls, type: 'button', title, 'aria-label': label + ': ' + y.title, 'data-key': key + k, onclick: go }, label), put = fn => { fn(); changed(p, { touch: false }); again(); refreshAll(); };
    if (no) return h('li', { class: 'rvf no', 'data-id': k }, h('b', { dir: 'auto' }, y.title), h('span', { class: 'rvf-end' }, 'No', B('Undo', 'btn-quiet', 'Ask again', () => put(() => { delete y.no; delete y.task; }), 'u-')));
    if (made && !fresh.has(made.id)) return h('li', { class: 'rvf was', 'data-id': k }, h('b', { dir: 'auto' }, y.title), h('span', { class: 'rvf-end' }, h('button', { class: 'btn btn-small btn-quiet rv-made', type: 'button', title: 'Open the task you made of it', onclick: () => goTo(p, made) }, iconEl('tick', 10), nums(whereIs(p, made)))));
    if (made) {
      const keep = () => { changed(p); kit().retell(p, made.id); refreshAll(); };
      const ta = h('textarea', { class: 'field rvf-desc', dir: 'auto', rows: '3', 'aria-label': 'Its description', oninput: e => { made.description = e.target.value.slice(0, 8000); persistSoon(); }, onchange: keep }, made.description || '');
      ta.value = made.description || '';
      return h('li', { class: 'rvf added', 'data-id': k }, h('p', { class: 'rvf-in' }, iconEl('tick', 11), h('b', null, whereIs(p, made)), h('span', { dir: 'auto' }, (liveMilestones(p).find(m => m.id === made.milestoneId) || { name: '' }).name)),
        h('input', { class: 'field rvf-title', type: 'text', dir: 'auto', maxlength: '500', value: made.text, 'aria-label': 'Its title', oninput: e => { if (e.target.value.trim()) { made.text = e.target.value.trim(); persistSoon(); } }, onchange: e => { e.target.value = made.text; keep(); } }), ta,
        h('div', { class: 'rvf-acts' }, B('Open the task', 'btn-quiet', 'Opens it in its building', () => goTo(p, made), 'o-'),
          B('Take it back', 'btn-quiet', 'The task goes, and it asks again', () => { kit().outOfWaves(p, made.id, WAVE_NAME); p.todos = p.todos.filter(t => t !== made); fresh.delete(made.id); delete y.task; changed(p); again(); refreshAll(); }, 'b-')));
    }
    const at = roomIn(p, a);
    return h('li', { class: 'rvf', 'data-id': k }, h('b', { dir: 'auto' }, y.title), text ? h('span', { class: 'rvf-text', dir: 'auto' }, text) : null,
      h('div', { class: 'rvf-acts' }, at ? B(roomWords(at)[0], 'rvf-go', at.new ? 'Opens New attack on this building with it picked' : 'Claude builds it there', () => addAll([f], a, again), 'w-') : null,
        B('Make it a task', '', 'It waits in the building', () => { makeTask(f); changed(p); again(); refreshAll(); }, 't-'), B('No', 'btn-quiet', 'Leave it', () => put(() => { y.no = true; }), 'n-')));
  }
  const sec = (head, ...kids) => h('section', { class: 'cr-sec' }, h('h3', { class: 'cr-h' }, head), ...kids);
  function bodyOf(p, a, x, again, urls) {
    const rv = x.review, all = found(p, a, x), mine = all.filter(f => f.must), open = all.filter(f => !f.must), crit = mine.length ? rv.critical.filter(c => c.left) : rv.critical;
    const state = rv.fixedAt ? (x.whole || rv.by === 'hand' ? (a.hand ? 'fixed before the commit' : 'fixed before the push') : 'fixed before the merge') : mine.length || a.end ? 'not fixed' : 'Claude fixes it now';
    const signed = stamp(p, 'big'); if (lands(a, x)) signed.classList.add('lands');
    return h('div', { class: 'rvi-body' }, rv.picture && urls ? pictureEl(a, x, urls) : null, h('div', { class: 'rv-signed' }, rv.tried ? sec('What it tried', h('p', { class: 'cr-text', dir: 'auto' }, rv.tried)) : h('span'), signed),
      rv.critical.length ? sec(['Must fix', h('span', { class: 'rv-lv' + (rv.fixedAt ? '' : ' open') }, state)], h('ul', { class: 'rv-list rv-must' + (rv.fixedAt ? '' : ' open') }, crit.map(c => h('li', { class: c.left ? 'left' : null }, h('b', { dir: 'auto' }, c.title), c.why ? h('span', { dir: 'auto' }, c.why) : null, c.left ? h('span', { class: 'rv-left', dir: 'auto' }, 'Claude looked again: ' + c.left) : null)),
        mine.map(f => foundEl(f, again)))) : null,
      open.length ? sec('To look at', h('ul', { class: 'rv-list rvf-list' }, open.map(f => foundEl(f, again)))) : null,
      !rv.critical.length && !open.length ? h('p', { class: 'rv-clean' }, iconEl('tick', 12), 'Nothing to fix.') : null,
      rv.read.length ? sec('Worth reading yourself', h('ul', { class: 'rv-list' }, rv.read.map(y => h('li', null, kit().placeEl(a, y.place), y.why ? h('span', { dir: 'auto' }, y.why) : null)))) : null,
      rv.thread && rv.env && !phone() ? h('p', { class: 'rv-talk' }, kit().talkBtn(p, rv.env, rv.thread, 'Opens the review\u2019s conversation')) : null);
  }
  /* What it came to, on its line: what was fixed, what is to look at, and how much of it you have not answered. */
  function wordsOf(p, a, x) {
    const all = found(p, a, x), c = x.review.critical.length, n = fixedIn(x), open = !x.review.fixedAt ? x.review.critical.length : 0, rest = x.review.rest.length, k = all.filter(f => !f.made && !f.no).length, W = (cls, t) => h('span', { class: 'rvi-n ' + cls }, t);
    return [n ? W('fix', n + ' fixed') : null, open ? W('must', open + ' to fix') : null, rest ? W('', rest + ' to look at') : null, k ? W('left', k === all.length && k > 1 ? 'none answered' : k + ' to answer') : all.length ? W('ok', 'answered') : null, !c && !rest ? W('ok', 'nothing to fix') : null].filter(Boolean);
  }
  const dot = (a, x) => (unread(a, x) ? h('span', { class: 'rvi-new', title: 'Not read yet' }, 'New') : h('span', { class: 'rvi-tick', title: 'Read', html: iconSvg('tick', 11) }));
  function itemEl(p, a, x, on, flip, again, urls) {
    return tint(h('article', { class: 'rvi' + (on ? ' on' : '') + (unread(a, x) ? ' unread' : ''), 'data-id': x.key },
      h('button', { class: 'rvi-head', type: 'button', 'aria-expanded': String(on), 'data-key': 'ri-' + x.key, onclick: flip }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(on ? 'caretD' : 'caretR', 10) }), h('b', { dir: 'auto' }, x.title), h('span', { class: 'rvi-words' }, ...wordsOf(p, a, x), dot(a, x))),
      on ? bodyOf(p, a, x, again, urls) : null, on ? builtEl(p, a, x) : null), p);
  }
  const headEl = (p, words, size = 64) => { const s = lead(p); return tint(h('div', { class: 'take-lead rv-lead' }, h('span', { class: 'take-lead-face' }, Leaders.face(s.l || WORKER, size)),
    h('div', { class: 'take-lead-body' }, h('p', { class: 'atk-lead-who' }, h('b', { dir: 'auto' }, s.name), s.role ? h('span', { class: 'atk-lead-role', dir: 'auto' }, s.role) : null), h('p', { class: 'atk-lead-line', dir: 'auto' }, words))), p); };
  function speech(p, a) {
    const rows = of(a), un = rows.filter(x => unread(a, x)).length, k = left(p, a).length, n = rows.length;
    return 'I read ' + (n === 1 ? 'one' : countWord(n)) + '. ' + (un ? cap(countWord(un)) + (un === 1 ? ' is' : ' are') + ' new to you. ' : '') + (k ? cap(countWord(k)) + (k === 1 ? ' thing waits' : ' things wait') + ' for your answer.' : 'You have answered everything.');
  }
  function footEls(p, a, again) {
    const fs = left(p, a), n = fs.length, at = n ? roomIn(p, a, n) : null;
    if (!n) return [h('p', { class: 'arep-foot-say' }, iconEl('tick', 13), 'Everything is answered.')];
    if (!at) return [];
    return [h('span', { class: 'atk-acts' }, h('button', { class: 'btn btn-accent', type: 'button', 'data-key': 'rv-all', title: 'All but those you said No to', onclick: () => addAll(left(p, a), a, again) }, nums(n === 1 ? roomWords(at)[0] : roomWords(at)[1](n))), h('span', { class: 'rv-foot-say' }, n === 1 ? 'The one you have not answered' : 'All you have not answered'))];
  }
  const nums = t => kit().nums(t);
  const firstNew = (p, a) => { const rows = of(a); return rows.find(x => unread(a, x)) || rows.find(x => leftIn(p, a, x).length) || rows[0]; };
  /* Opens them at one, or at the first you have not read: the page of them, or, once the attack is over, its report. */
  function open(p, a, key = '') {
    const rows = of(a), at = rows.find(x => x.key === key) || firstNew(p, a);
    if (!rows.length) return;
    fresh.clear(); openIn.clear();
    if (a.end && !a.hand && AttackReport.has(a)) { AttackReport.open(p, a, at.key); return; }
    const urls = new Map(), on = new Set([at.key]), from = ((document.activeElement && document.activeElement.dataset) || {}).key || '';
    const body = h('div', { class: 'cr-body rv-body rv-page' }), foot = h('div', { class: 'arep-foot' }), wrap = h('div', { class: 'arep-wrap' }, body, foot);
    const flip = x => { if (on.has(x.key)) on.delete(x.key); else { on.add(x.key); land(a, x); } read(p, a, [x]); again(); };
    const again = () => inPlace(() => {
      const now = of(a);
      body.replaceChildren(headEl(p, speech(p, a)), h('div', { class: 'rvi-list' }, now.map(x => itemEl(p, a, x, on.has(x.key), () => flip(x), again, urls)))); foot.replaceChildren(...footEls(p, a, again));
    }, wrap);
    land(a, at); again();
    Panel.open(a.hand ? 'The review' : a.end ? 'The reviews' : 'The reviews so far', wrap, 'cr rv arep', { above: h('p', { class: 'pv-task-ms' }, iconEl('review', 14), p.name + (a.hand ? ', ' : ', attack of ') + fmtStamp(a.at)),
      onClose: () => { for (const u of urls.values()) URL.revokeObjectURL(u); closed(from); } });
    read(p, a, [at]);                                        // drawn first, so what is new still says so while you look
  }
  /* The page closed, or the report: what you left of the tasks made there stays in them, and the focus goes back to what opened it. */
  function closed(from) {
    fresh.clear(); refreshAll();
    setTimeout(() => { const e = from && lostFocus() && $('[data-key="' + CSS.escape(from) + '"]'); if (e) e.focus({ preventScroll: true }); }, 0);
  }
  /* Its picture, read from the Claude folder, so it shows on the PC the attack ran on; once for as long as the page is open. */
  const fileOf = (a, x) => 't3/attack-' + (x.w || a.id) + '/review-' + (x.file || x.key) + '.png';
  function pictureEl(a, x, urls) {
    const name = fileOf(a, x), box = h('figure', { class: 'rv-pic' }, h('span', { class: 'note' }, 'Getting its picture.'));
    const gone = () => box.replaceChildren(h('span', { class: 'note' }, 'Its picture is on the PC the attack ran on.')), show = url => box.replaceChildren(h('a', { href: url, target: '_blank', rel: 'noopener', title: 'Open the picture in its full size' }, h('img', { src: url, alt: 'What it built, at work: ' + x.title, onerror: gone })));
    if (urls.has(name)) { show(urls.get(name)); return box; }
    ClaudeWork.file(name).then(file => {
      if (!file) return gone();
      const url = URL.createObjectURL(new Blob([file], { type: 'image/png' }));
      urls.set(name, url); show(url);
    });
    return box;
  }

  /* ---------- 7. in the report ---------- */
  const openIn = new Set();                                  // the ones open there, each its attack's id and its key
  function under(p, a, x, again, urls) {
    if (!x.review) return null;
    const k = a.id + x.key, on = openIn.has(k);
    return h('div', { class: 'rvu' }, tint(h('button', { class: 'rvu-head', type: 'button', 'aria-expanded': String(on), 'data-key': 'ru-' + x.key, title: on ? 'Fold its review' : 'What its review found',
      onclick: () => { if (on) openIn.delete(k); else { openIn.add(k); land(a, x); read(p, a, [x]); } again(); } }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(on ? 'caretD' : 'caretR', 10) }), face(p, 20), h('span', { class: 'rvi-words' }, ...wordsOf(p, a, x), dot(a, x))), p),
      on ? bodyOf(p, a, x, again, urls) : null);
  }

  /* ---------- how it was built ----------
     His task "How it was built: explain a finished task the right way", Rounds 1 and 2: a short story of a big feature, one
     developer to another, told by the Claude that built it and held against the code in its review ("for now it is included
     in the review. but if you don't review you could ask how it works."). Words alone, kept with the review. */
  const HOW = '|how';
  /* the conversation of the Claude that built it */
  function builderOf(p, a, x) {
    const t = taskOf(p, x), v = T3.attacksSaid().find(y => y.id === (x.w || a.id)), vt = v && v.tasks.find(y => y.key === x.key), rv = x.review;
    return a.hand && rv && rv.fixer ? { id: rv.fixer, env: rv.env } : vt && vt.thread && v.env ? { id: vt.thread, env: v.env } : t && T3.latest(t);
  }
  /* Opens that conversation with the question begun in its box: you finish it and send it. */
  function askBuilder(p, th, t, name, key, quiet = '') {
    if (phone() || !th || !th.env) return null;
    return h('button', { class: 'btn btn-small hb-ask' + quiet, type: 'button', 'data-key': 'how-' + key, 'aria-label': 'Ask how it works: ' + name, title: 'Opens the conversation of the Claude that built it, with your question begun',
      onclick: () => { Panel.close(); if (T3.here()) Chat.askThread(p, th, t, 'How it works, \u201c' + name + '\u201d: '); else T3.openThread(th); } }, iconEl('claude', 14), 'Ask how it works');
  }
  const askHow = (p, a, x) => ((x.review || {}).built || !x.merged ? null : askBuilder(p, builderOf(p, a, x), taskOf(p, x), lineTitle(x.title), x.key, ' btn-quiet'));
  /* a name in the code stands out from the words round it */
  const codeEls = s => s.split(/`([^`]+)`/).map((y, i) => (i % 2 ? h('code', { dir: 'ltr' }, y) : y));
  /* before and now, as bars while both are plain numbers of one kind */
  function numbersEl(n) {
    const of = s => { const m = /^([\d.,]+)\s*(.*)$/.exec(s); return m ? { v: +m[1].replace(/,/g, ''), unit: m[2] } : null; }, got = n.rows.map(r => [of(r.before), of(r.now)]), all = got.flat();
    const unit = all.find(Boolean), bars = all.every(y => y && isFinite(y.v) && y.unit === unit.unit), most = bars ? Math.max(...all.map(y => y.v)) : 0;
    const bar = (y, cls) => (most ? h('i', { 'aria-hidden': 'true' }, h('u', { class: cls, style: 'width:' + Math.round(y.v / most * 100) + '%' })) : null);
    return h('div', { class: 'hb-nums' + (most ? '' : ' bare') }, n.what ? h('p', { dir: 'auto' }, n.what) : null, n.rows.map((r, i) => h('div', null, h('span', { dir: 'auto' }, r.name), r.before ? [bar(got[i][0], ''), h('b', null, h('span', { class: 'sr-only' }, 'Before '), r.before)] : null, bar(got[i][1], 'now'), h('b', { class: 'now' }, h('span', { class: 'sr-only' }, 'Now '), r.now))),
      n.rows.some(r => r.before) ? h('p', { class: 'hb-key', 'aria-hidden': 'true' }, h('em'), 'Before', h('em', { class: 'now' }), 'Now') : null, n.note ? h('p', { class: 'hb-note', dir: 'auto' }, codeEls(n.note)) : null);
  }
  const BUILT_SAYS = { checked: 'Checked by ', righted: 'Checked and put right by ', told: 'Told by ' };
  function builtEl(p, a, x) {
    const b = (x.review || {}).built, k = a.id + x.key + HOW;
    if (!b) return null;
    const bit = (head, el) => h('div', { class: 'hb-bit' }, h('h4', null, head), el), para = s => h('p', { dir: 'auto' }, codeEls(s));
    const body = () => h('div', { class: 'hb-body' }, b.text.map(para), b.numbers ? bit('The numbers', numbersEl(b.numbers)) : null, b.watch ? bit('What to watch for', para(b.watch)) : null, b.made ? bit('What it is made with', para(b.made)) : null,
      h('div', { class: 'hb-foot' }, askBuilder(p, builderOf(p, a, x), taskOf(p, x), b.head.replace(/`/g, ''), x.key), h('span', { class: 'hb-by' }, face(p, 20), BUILT_SAYS[b.by] + first(p))));
    const caret = h('span', { class: 'ic', 'aria-hidden': 'true' }), head = h('button', { class: 'hb-head', type: 'button', 'data-key': 'hb-' + x.key, onclick: () => { if (!openIn.delete(k)) openIn.add(k); put(); } },
      caret, iconEl('book', 14), h('span', null, h('b', { dir: 'auto' }, codeEls(b.head)), 'How it was built')), el = h('div', { class: 'hb' }, head);
    function put() {
      const on = openIn.has(k), had = $('.hb-body', el);
      head.setAttribute('aria-expanded', String(on)); caret.innerHTML = iconSvg(on ? 'caretD' : 'caretR', 10);
      if (on && !had) el.append(body()); else if (!on && had) had.remove();
    }
    put();
    return el;
  }
  /* in a finished task's panel, where you are without its attack: its story, or the button alone */
  function builtIn(p, t) {
    for (const a of [...recordsOf(p)].sort((m, n) => n.at - m.at)) { const x = a.tasks.filter(y => y.id === t.id && y.review && y.review.built).pop(); if (x) return builtEl(p, a, x); }
    return t.done ? askBuilder(p, T3.latest(t), t, lineTitle(t.text), t.id, ' btn-quiet') : null;
  }

  /* ---------- 11. who suggested a task ---------- */
  let index = null;                                          // a task's id -> the review that named it, for as long as one drawing takes
  function fromOf(p, t) {
    if (!index) { index = new Map(); queueMicrotask(() => { index = null; }); }
    if (!index.has(p.id)) {
      const m = new Map();
      for (const a of recordsOf(p)) for (const x of of(a)) for (const y of [...x.review.critical, ...x.review.rest]) if (y.task) m.set(y.task, { a, x, y });
      index.set(p.id, m);
    }
    return index.get(p.id).get(t.id) || null;
  }
  function by(p, t, size = 18) {
    const f = fromOf(p, t);
    if (!f) return null;
    const e = face(p, size), words = first(p) + ' suggested it, from the review of ' + f.x.title;
    e.classList.add('rv-by'); e.title = words; e.removeAttribute('aria-hidden'); e.setAttribute('role', 'img'); e.setAttribute('aria-label', words);
    return e;
  }
  const cards = new Map();                                   // a picture's file -> its address, kept for the visit: the task's panel is drawn again and again
  function card(p, t) {
    const f = fromOf(p, t);
    if (!f) return null;
    const name = fileOf(f.a, f.x), pic = f.x.review.picture ? h('button', { class: 'rvk-pic', type: 'button', title: 'Open its review', 'aria-label': 'Open its review', onclick: () => open(p, f.a, f.x.key) }) : null;
    const show = url => { if (url) pic.replaceChildren(h('img', { alt: '', src: url })); else pic.remove(); };
    if (pic && cards.has(name)) show(cards.get(name));
    else if (pic) ClaudeWork.file(name).then(file => { cards.set(name, file ? URL.createObjectURL(new Blob([file], { type: 'image/png' })) : ''); show(cards.get(name)); });
    return tint(h('div', { class: 'rvk' }, face(p, 44), h('div', { class: 'rvk-t' }, h('b', null, first(p) + ' suggested this'), h('span', null, 'From the review of ', h('span', { class: 'rvk-from', dir: 'auto' }, f.x.title)),
      h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'rk-' + t.id, onclick: () => open(p, f.a, f.x.key) }, 'Open its review')), pic), p);
  }
  /* ticked off: its leader says so, since it was its idea. Null for any other task. */
  function tickSaid(p, t) {
    if (!fromOf(p, t)) return null;
    const s = lead(p), el = h('span', { class: 'toast-lead' }, Leaders.face(s.l || WORKER, 40), h('span', { class: 'toast-who' }, h('b', { class: 'ld-name', dir: 'auto' }, s.name), h('span', { dir: 'auto' }, p.name)));
    return { text: 'My idea, and now it is real. Ticked off: ' + t.text + '.', lead: tint(el, p) };
  }

  /* ---------- 12. everything together, while the full tests run ---------- */
  const lookOf = (attack, key) => T3.looksSaid().find(l => l.attack === attack && l.key === key && !['done', 'let'].includes(l.state)) || null;
  const pressed = new Map();                                 // a review's id -> { at, sig }: Carry on or Go on without it, until the watcher moves it
  const sigOf = l => [l.state, l.why, l.back].join('|');
  const moving = l => { const m = pressed.get(l.id); if (m && m.sig === sigOf(l) && Date.now() - m.at < PRESS_MS) return true; pressed.delete(l.id); return false; };
  const stands = l => ['stopped', 'waiting'].includes(l.state) && !moving(l);
  /* where one stands, in a line, with what moves it along when it stands still. what: "all of wave 1 together", or "it" */
  function lookLine(p, l, what) {
    const name = first(p), n = ((l.review || {}).critical || []).length, probs = plural(n, 'real problem', 'real problems'), since = l.stateAt || l.started;
    const long = since ? ', ' + kit().howLong(Date.now() - since) : '', fix = l.step === 'fix', still = stands(l);
    const words = moving(l) ? 'Going on.' : l.state === 'starting' ? name + ' is about to look at ' + what : l.state === 'reviewing' ? name + ' is trying ' + what + long
      : l.state === 'fix' ? 'Found ' + probs + ': Claude fixes ' + (n === 1 ? 'it' : 'them') + ' next' : l.state === 'fixing' ? 'Found ' + probs + ': Claude fixes ' + (n === 1 ? 'it' : 'them') + ', as one more commit'
        : (fix ? 'The fix of what it found ' : 'The review ') + (l.state === 'waiting' ? 'waits for you' : 'stopped') + (l.why ? ': ' + endStop(l.why) : '.') + (l.back > Date.now() ? ' Your usage is back ' + Usage.dayAt(l.back) + '.' : '');
    const press = async (fn) => { if (await fn()) { pressed.set(l.id, { at: Date.now(), sig: sigOf(l) }); refreshAll(); } };
    return tint(h('span', { class: 'atk-reviewed rv-at' + (still ? ' still' : '') }, face(p, 22), h('span', { dir: 'auto' }, words), still ? h('span', { class: 'atk-acts' },
      l.env && (fix ? '' : l.thread) ? kit().talkBtn(p, l.env, l.thread, 'Opens the review\u2019s conversation') : null,
      h('button', { class: 'btn btn-small atk-act', type: 'button', 'data-key': 'rl-on-' + l.id, title: 'Claude picks up where it stopped, in the same conversation', onclick: () => press(() => T3.goOn(l.attack, l.key)) }, 'Carry on'),
      h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'rl-no-' + l.id, title: fix ? 'What it found comes to you, not fixed' : 'Nothing waits for this review any more', onclick: () => press(() => T3.tune(l.attack, { do: 'skip', key: l.key })) }, 'Go on without it')) : null), p);
  }
  /* on the last step's row: its title, and how the look at it all goes */
  const lastTitle = (p, a) => { const w = wholeOf(p, a); return awake(p, { a }) && w && looking() ? 'The full tests and the ' + (w === FINAL ? 'final review' : 'review of wave ' + kit().waveNow(a).n) + ', then the push' : 'The full tests, then the push'; };
  function lastLine(p, a) {
    const id = kit().runId(a), at = kit().waveNow(a) || a, l = lookOf(id, WHOLE);
    if (l) return lookLine(p, l, l.of === FINAL ? 'the whole result together' : 'all of wave ' + (at.n || 1) + ' together');
    const x = at.whole ? wholeRow(a, kit().waveNow(a)) : null;
    return x ? tint(h('span', { class: 'atk-reviewed rv-at' }, face(p, 22), h('span', null, 'Reviewed: ' + wordsIn([x]) + '.'), readBtn(p, a, x)), p) : null;
  }
  /* A review of a run that stands still: what the attack waits for, with the task it is of. */
  const stuckIn = id => T3.looksSaid().filter(l => l.attack === id && stands(l) && !(l.back > Date.now()));        // one out of usage asks nothing of you until it is back
  const goingIn = id => T3.looksSaid().filter(l => l.attack === id && !['done', 'let'].includes(l.state));

  /* ---------- what reviews came to, in words, and the button that opens one ---------- */
  function wordsIn(rows) {
    const n = rows.reduce((k, x) => k + fixedIn(x), 0), open = rows.filter(x => !x.review.fixedAt).flatMap(x => x.review.critical).length, kept = rows.filter(x => x.review.fixedAt).flatMap(x => x.review.critical).length - n, rest = rows.flatMap(x => x.review.rest).length;
    const bits = [n ? plural(n, 'problem', 'problems') + ' fixed' : '', open ? plural(open, 'problem', 'problems') + ' to fix' : '', kept ? plural(kept, 'problem', 'problems') + ' left as ' + (kept > 1 ? 'they are' : 'it is') : '', rest ? plural(rest, 'thing', 'things') + ' to look at' : ''].filter(Boolean);
    return !bits.length ? 'nothing to fix' : bits.length > 1 ? bits.slice(0, -1).join(', ') + ' and ' + bits[bits.length - 1] : bits[0];
  }
  const readBtn = (p, a, x) => h('button', { class: 'btn btn-small btn-quiet atk-read-it' + (unread(a, x) ? ' unread' : ''), type: 'button', 'data-key': 'rv-' + a.id + '-' + x.key,
    title: (unread(a, x) ? 'Not read yet. ' : '') + 'What it tried, what it had fixed, and what is left for you, to answer there', onclick: e => { e.stopPropagation(); open(p, a, x.key); } }, 'Read the review');
  const lineFor = (p, a, x) => h('span', { class: 'atk-reviewed' }, h('span', { class: 'rv-signs' }, stamp(p, 'small'), 'Reviewed: ' + wordsIn([x]) + '.'), readBtn(p, a, x));
  /* on a task's own row: its review, or the one asked for by hand while it goes */
  function rowLine(p, a, x) {
    if (x.review && !(x.review.by === 'hand' && x.review.going)) return lineFor(p, a, x);
    const l = lookOf(x.w || a.id, x.key), s = asking.get((x.w || a.id) + x.key);
    return l ? lookLine(p, l, 'it') : s ? tint(h('span', { class: 'atk-reviewed rv-at' }, face(p, 22), h('span', null, first(p) + ' is about to look at it')), p) : x.review ? lineFor(p, a, x) : null;
  }
  /* and in the task's panel, where you are as you test it: its latest review */
  function inTask(p, t) {
    for (const a of [...recordsOf(p)].sort((m, n) => n.at - m.at)) {
      const x = a.tasks.filter(y => y.id === t.id && y.review).pop();
      if (x) return h('p', { class: 'pv-task-reviewed', title: 'By a second Claude, ' + fmtStamp(x.review.at) }, lineFor(p, a, x));
    }
    return null;
  }

  /* ---------- 14. Review it, by hand ---------- */
  const asking = new Map();                                  // a run and a key -> when it was asked, until the watcher says it has it
  const agentOf = p => { const own = kit().ownAgent(p, 'review'), q = T3.ownPick(p, 'attack'), b = T3.agentOf(q), e = b.provider ? T3.effortOf(q) : null; return own ? kit().agentDoc(own) : b.provider ? { provider: b.provider, model: b.model, ...(e ? { effort: e.id } : {}) } : {}; };
  const canAsk = () => !phone() && looking() && !T3.why();
  function send(p, doc, id, fail = () => {}) {
    asking.set(id, Date.now()); setTimeout(() => { if (asking.delete(id)) refreshAll(); }, 60e3);
    const no = () => { asking.delete(id); fail(); refreshAll(); };
    return T3.lookAt({ project: p.name, ...doc, ...agentOf(p) }, got => { if (got && (got.ok || got.late)) return; no(); toast(String((got && got.error) || 'T3 did not start the review.'), 'error'); }).then(sent => { if (!sent) no(); refreshAll(); });
  }
  /* at the row's end, on a task that is in and was not reviewed; the commit it merged as is what it looks at */
  function askBtn(p, a, x) {
    const id = (x.w || a.id) + x.key, said = (T3.attacksSaid().find(v => v.id === (x.w || a.id)) || { tasks: [] }).tasks.find(t => t.key === x.key);
    if (!canAsk() || !x.merged || x.review || (a.one && !a.kept) || asking.has(id) || lookOf(x.w || a.id, x.key) || !(x.commit || (said && said.commit))) return null;
    return h('button', { class: 'btn btn-small btn-quiet rv-it row', type: 'button', 'data-key': 'it-' + x.key, 'aria-label': 'Review ' + x.title, title: first(p) + ' reads it and tries it. A real problem is fixed first while the attack runs; else it comes to you', onclick: () => {
      const t = taskOf(p, x);
      send(p, { look: kit().newRun(), of: 'task', attack: x.w || a.id, key: x.key, title: x.title, folder: a.folder, ask: t ? taskForClaude(p, t, Date.now(), {}) : x.title, commit: x.commit || said.commit }, id);
    } }, iconEl('review', 13), 'Review it');
  }
  /* Beside Commit and push. The review a commit's card shows is the one asked for from it; once what it found is fixed,
     Claude sends the message again, and that card shows it too. */
  const handOf = (p, e, th, t) => [...(p.reviews || [])].reverse().find(a => {
    const x = a.tasks[0], rv = x.review;
    return a.entry === e.name || (rv && (rv.going || rv.fixedAt) && (th ? rv.fixer === th.id : !!t && x.id === t.id) && e.at >= rv.at && e.at <= (rv.fixedAt || Infinity) + 10 * 60e3);
  }) || null;
  function commitPart(p, e, th, t, commits) {
    const a = handOf(p, e, th, t), x = a && a.tasks[0], files = [...new Set(commits.flatMap(c => c.files || []))];
    if (a) {
      const l = lookOf(a.id, x.key);
      if (x.review && !x.review.going) return { line: tint(h('p', { class: 'rv-at lc-commit-why' }, face(p, 20), h('span', null, 'Reviewed: ' + wordsIn([x]) + '.'), readBtn(p, a, x)), p) };
      return { line: l && stands(l) ? lookLine(p, l, 'it') : tint(h('p', { class: 'rv-at lc-commit-why' }, face(p, 20), h('span', null, l && l.step === 'fix' ? 'Found ' + plural(l.review.critical.length, 'real problem', 'real problems') + '. Claude fixes it first, then sends this again.'
        : first(p) + ' is reviewing it' + (l && l.started ? ', ' + kit().howLong(Date.now() - l.started) : '') + '. You can commit before it is done.')), p) };
    }
    if (!canAsk() || !th || !files.length) return {};
    const w = T3.watchedThread(th.id), folder = (w && w.folder) || OpenInClaude.folderFor(p);
    if (!folder) return {};
    return { btn: tint(h('button', { class: 'btn btn-small rv-it', type: 'button', 'data-key': 'rc-' + e.name, title: first(p) + ' reads it and tries it before you commit. A real problem is fixed first', onclick: ev => {
      ev.stopPropagation();
      const id = kit().newRun(), key = t ? kit().helperName(t.id) : 'work', title = t ? t.text : commits[0].summary, was = (p.reviews || []).slice(0, -(REVIEWS_MAX - 1));
      const words = commits.map(c => 'Summary: ' + c.summary + '\nDescription:\n' + c.description).join('\n\n');
      for (const old of (p.reviews || []).length >= REVIEWS_MAX ? was : []) dropPictures([old]);
      p.reviews = [...(p.reviews || []), { id, at: Date.now(), end: Date.now(), hand: true, wait: true, folder, entry: e.name, tasks: [{ id: t ? t.id : '', key, title: title.slice(0, 200), branch: '' }] }].slice(-REVIEWS_MAX);
      changed(p, { touch: false });
      send(p, { look: id, of: 'commit', attack: id, key, title, folder, files, fixer: th.id, ask: 'The commit message it comes with:\n' + words + (t ? '\n\n' + taskForClaude(p, t, Date.now(), {}) : '') }, id + key,
        () => { p.reviews = p.reviews.filter(y => y.id !== id); if (!p.reviews.length) delete p.reviews; changed(p, { touch: false }); });
    } }, face(p, 18), 'Review it'), p) };
  }

  /* ---------- 6. its message: one after each wave, and one for a review asked for by hand ---------- */
  const rowsIn = (a, { wave = '', key = '' } = {}) => of(a).filter(x => (!wave || (x.w || a.id) === wave) && (!key || x.key === key));
  function numbers(p, a, v) {
    const rows = rowsIn(a, v), n = rows.reduce((k, x) => k + fixedIn(x), 0), k = rows.flatMap(x => leftIn(p, a, x)).length, tile = (m, w, cls) => h('span', { class: 'rvn ' + cls }, h('b', null, String(m)), h('i', null, w));
    return h('div', { class: 'rvn-row' }, tile(rows.length, 'reviewed', ''), tile(n, (n === 1 ? 'real problem' : 'real problems') + ', fixed', 'fix'), tile(k, 'to answer', 'look'));
  }
  function tellWave(p, a, run) {
    const w = (a.waves || []).find(y => y.id === run), rows = rowsIn(a, { wave: run });
    if (!rows.length || typeof News === 'undefined') return;
    const n = rows.reduce((k, x) => k + fixedIn(x), 0), k = rows.flatMap(x => leftIn(p, a, x)).length, tasks = rows.filter(x => !x.whole).length;
    const what = 'I read ' + (w && a.waves.length > 1 ? 'wave ' + w.n : 'the attack') + (tasks ? ', ' + (tasks === 1 ? 'one task' : countWord(tasks) + ' tasks') : '') + (rows.some(x => x.whole) ? (tasks ? ' and all of it together' : ', all of it together') : '') + '. '
      + (n ? (n === 1 ? 'One real problem, and it is fixed already. ' : cap(countWord(n)) + ' real problems, and they are fixed already. ') : 'No real problem. ') + (k ? (k === 1 ? 'One thing is' : 'The rest is') + ' yours to answer.' : 'Nothing is left for you.');
    News.add(p, 'review', { what, wave: run }, { ref: { attack: a.id }, key: 'review:' + run });
  }
  function tellHand(p, a, x) {
    const held = a.hand && ClaudeInbox.pending().some(e => e.name === a.entry && ClaudeInbox.askIdx(e).some(i => e.changes[i].do === 'commit'));     // its commit still waits, and its card says it
    if (!held) News.add(p, 'review', { what: 'I read \u201c' + lineTitle(x.title) + '\u201d: ' + wordsIn([x]) + '.', key: x.key }, { ref: { attack: a.id }, key: 'review:' + a.id + ':' + x.key });
  }
  const recordBy = (p, id) => recordsOf(p).find(a => a.id === id) || null;
  const ownerOf = id => DB.projects.find(p => recordsOf(p).some(a => attackRun(a, id))) || null;

  /* ---------- what the watcher says ---------- */
  /* A review as it came, over what you did with the one before: its answers and that you read it stay. */
  function taken(had, got, env, by = '') {
    const rv = readReview({ review: { ...got, env, ...(by ? { by } : {}) } }).review;
    if (rv && had && had.at === rv.at) {
      if (had.seen) rv.seen = had.seen;
      if (had.told) rv.told = true;
      for (const k of ['critical', 'rest']) had[k].forEach((y, i) => { const z = rv[k][i]; if (z && z.title === y.title) { if (y.task) z.task = y.task; if (y.no) z.no = true; } });
    }
    return rv;
  }
  const newer = (had, got) => !!(got && got.at) && (!had || had.at !== got.at || (!!got.fixedAt && !had.fixedAt));
  /* The ones of everything together, and those asked for by hand, into the records they are of. Whether any moved. */
  function fromWatch() {
    let any = false;
    const all = T3.looksSaid(), over = l => ['done', 'let'].includes(l.state);
    for (const l of all) {
      asking.delete(l.attack + l.key);
      const p = ownerOf(l.attack), a = p && recordsOf(p).find(y => attackRun(y, l.attack));
      if (!a) continue;
      const at = l.kind === 'whole' ? (a.waves || []).find(w => w.id === l.attack) || a : a.tasks.find(x => x.key === l.key), f = l.kind === 'whole' ? 'whole' : 'review', going = l.step === 'fix' && !over(l);
      if (!at) continue;
      let moved = false;
      if (newer(at[f], l.review)) {
        at[f] = taken(at[f], l.review, l.env, l.kind === 'whole' ? 'whole' : 'hand'); delete a.wait; moved = true;
        if (l.kind === 'commit' && at[f]) at[f].fixer = l.fixer || '';
      }
      if (at[f] && !!at[f].going !== going) { if (going) at[f].going = true; else delete at[f].going; moved = true; }
      if (l.kind !== 'whole' && at[f] && over(l) && !at[f].told) { at[f].told = moved = true; if (Date.now() - (l.ended || 0) < 6 * 3600e3) tellHand(p, a, at); }
      if (l.kind === 'commit' && over(l) && !at.review) { p.reviews = p.reviews.filter(y => y !== a); if (!p.reviews.length) delete p.reviews; moved = true; }        // let go of before it found anything
      if (moved) { changed(p, { touch: false }); any = true; }
    }
    /* one the watcher knows nothing of came to nothing */
    if (looking() && T3.watching()) for (const p of DB.projects) for (const a of p.reviews || []) if (a.wait && Date.now() - a.at > LOST_MS && !all.some(l => l.attack === a.id)) {
      p.reviews = p.reviews.filter(y => y !== a); if (!p.reviews.length) delete p.reviews; changed(p, { touch: false }); any = true;
    }
    if (any) refreshAll();
    return any;
  }
  /* A running attack's own word on them: a task's pick changed in another tab, and its reviews. */
  function keepUp(r, v) {
    let moved = false;
    if (looking() && v.state === 'running') for (const x of kit().nowIn(r.a)) {
      const out = (v.unpicked || []).includes(x.key);
      if (v.tasks.some(t => t.key === x.key) && out !== (x.look === false) && Date.now() - (pressedAt.get(x.key) || 0) > PRESS_MS) { if (out) x.look = false; else delete x.look; moved = true; }
    }
    tellWhole(r);
    return moved;
  }

  /* ---------- pictures, gone with their attack ---------- */
  /* His yes: a review's picture leaves the PC when its attack leaves the city. Only the pictures of records the city itself
     lets go of, by their own names: the folder is never looked through for others. */
  function dropPictures(records) {
    if (typeof ClaudeWork === 'undefined' || !ClaudeWork.folder()) return;
    for (const a of records) for (const x of of(a)) if (x.review.picture) Promise.resolve(ClaudeWork.remove(fileOf(a, x))).catch(() => { /* on another PC, or gone */ });
  }

  return { lead, first, face, stamp, land, of, unread, left, button, says, topLine, count, open, under, builtEl, builtIn, askHow, headEl, speech, footEls, by, card, tickSaid, pickMag, planWaveMag, planFinal, rowMag, laterMag, waveMag, runFinal, finalMag, lastRun, wholeOf, planned,
    lastTitle, lastLine, stuckIn, goingIn, rowLine, inTask, closed, askBtn, commitPart, numbers, tellWave, recordBy, ownerOf, taken, newer, fromWatch, keepUp, tellWhole, dropPictures, openIn, read, wordsIn, looking, fileOf,
    _test: { asking, lineOf } };
})();
