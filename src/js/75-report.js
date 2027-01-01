/* ---------- the report of an attack (his task "The one-click-attack"; The One-Click Attack, Rounds 1 and 2) ----------
   His words: "I need something to know what happened, important decisions that were taken care off especially in the rushed
   attack, and the rounds that were answered without me." And on the mock: "is there any reason not to have the final attack
   report like this for normal attacks?" So every attack has one, once it is over, or once its branch came back.
   - In it, in this order: what its leader says; the decisions you may want to change, one hard to undo first; what was
     answered without you, a round with each of its questions; what got done, each task with the last picture its Claude
     looked at, its review under it, folded to a line (Extra Review, Round 2, part 7), and how it was built under that, folded
     to its headline; what waits for you; and what was not
     finished. At its foot, while a branch waits for you, Try it in my
     folder, Keep it and Throw it away.
   - Each task's Claude writes its part with its result (report, readReport in 20-model.js), and the attack's record keeps
     it. The pictures are the ones the T3 watcher keeps for the wall, for three weeks. An attack from before reports has none.
   - It opens from under its leader's line in the Attack panel, from Past attacks, from the line that says an attack is over,
     and from its leader's word when a branch came back. */
const AttackReport = (() => {
  let cur = null;                                            // the one open: { p, a, body, foot, asks, sig }
  const kit = () => Attack.kit;
  const rowsOf = a => kit().rowsOf(a);
  const taskOf = (p, x) => p.todos.find(t => t.id === x.id) || null;
  const came = a => !!a && (!!a.end || OneClick.waits(a));
  const has = a => came(a) && (a.one ? rowsOf(a).length > 0 : rowsOf(a).some(x => x.report || x.led) || Reviews.of(a).length > 0);

  /* ---------- what goes in it ---------- */
  const doneIn = a => rowsOf(a).filter(x => x.merged || x.out);              // one taken out again stays in it, dimmed
  const decisionsOf = a => rowsOf(a).filter(x => x.merged && x.report).flatMap(x => (x.report.decisions || []).map(d => ({ x, d }))).sort((m, n) => (n.d.hard ? 1 : 0) - (m.d.hard ? 1 : 0));
  /* the rounds Claude answered for you, as long as they stand, and what its leader answered while you were away */
  const roundsOf = (p, a) => rowsOf(a).filter(x => x.led).map(x => ({ x, t: taskOf(p, x) })).filter(({ x, t }) => t && t.round && t.round.file === x.led && roundState(t).done);
  const askedOf = a => kit().saidTo(a).filter(e => e.kind !== 'round');
  const waitsOf = a => rowsOf(a).filter(x => x.stays && OneClick.STAYS[x.stays.as] && !x.merged);
  const unfinished = a => (a.one ? rowsOf(a).filter(x => x.let && !x.out && !waitsOf(a).includes(x) && (x.stays || a.stopped)) : []);
  const picsOf = (a, x) => (T3.picturesOf(x.w || a.id)[x.key] || []);

  /* What its leader says: how it went, then what is worth knowing before you read on. */
  function leadLine(p, a) {
    const rounds = roundsOf(p, a).length, waits = waitsOf(a), one = waits[0], name = one && '\u201c' + lineTitle(one.title) + '\u201d';
    const head = OneClick.waits(a) ? (a.stopped ? 'You stopped us. ' : '') + OneClick.branchLine(a) : kit().overLine(a);
    const answered = rounds ? ' I answered ' + (rounds === 1 ? 'one round' : countWord(rounds) + ' rounds') + ' for you.' : '';
    const left = a.end && a.one ? '' : waits.length > 1 ? ' ' + countWord(waits.length).replace(/^./, c => c.toUpperCase()) + ' tasks wait for you.'
      : !one ? '' : ' ' + name + ({ mock: ' stopped at a mock: how it looks is yours to say.', round: ' waits for your answers.', clash: ' clashes with another task, and that is yours to settle.' }[one.stays.as] || ' waits for you.');
    return head + answered + left + (!rounds && !waits.length && decisionsOf(a).length ? ' What we decided on our own comes first.' : '');
  }

  /* ---------- how it is drawn ---------- */
  const sec = (head, ...kids) => h('section', { class: 'cr-sec' }, h('h3', { class: 'cr-h' }, head), ...kids);
  /* a task by its title, which opens it in its building */
  function taskLink(p, x) {
    const t = taskOf(p, x);
    return t ? h('button', { class: 'arep-task', type: 'button', dir: 'auto', 'data-key': 'rp-' + x.key, title: 'Open this task', onclick: () => { Panel.close(); FullView.openTask(p.id, t.id); } }, x.title) : h('span', { class: 'arep-task gone', dir: 'auto' }, x.title);
  }
  function roundEl(p, { x, t }) {
    const kind = hatKind(t);
    return h('div', { class: 'arep-round' }, h('div', { class: 'arep-round-top' }, h('span', { class: 'hat ' + HAT_CLASS[kind], 'aria-hidden': 'true', html: hatSvg(16) }), h('b', { dir: 'auto' }, t.round.title), taskLink(p, x),
      h('button', { class: 'btn btn-small btn-quiet', type: 'button', title: 'Opens the round in your wizard, with these answers in it', onclick: () => Rounds.wizard(p, t) }, 'Open in wizard')),
      h('ul', null, roundGiven(t.round).map(g => h('li', null, h('span', { dir: 'auto' }, g.q), h('b', { dir: 'auto' }, g.a || 'Claude\u2019s own call')))));
  }
  /* a question asked while you were away, with what it got */
  function askedEl(p, a, e) {
    const x = rowsOf(a).find(y => y.key === e.key);
    return h('li', null, h('span', { dir: 'auto' }, e.q || 'What it stopped to ask', x ? taskLink(p, x) : null), h('b', { dir: 'auto' }, e.a || (e.a === '' ? 'Claude\u2019s own call' : 'What Claude recommended')));
  }
  /* its last picture, pressed large with the ones before it, as on the wall */
  function pictureEl(a, x) {
    const pics = picsOf(a, x), last = pics[pics.length - 1];
    if (!last) return null;
    const im = h('img', { alt: 'The last picture its Claude looked at', draggable: 'false' });
    const el = h('button', { class: 'arep-pic', type: 'button', title: 'See it large' + (pics.length > 1 ? ', and the ones before it' : ''), onclick: () => ChatFiles.view(pics.map(y => y.file), pics.length - 1, { title: x.title, say: i => fmtStamp(pics[i].at) }) }, im);
    Promise.resolve(ChatFiles.look(last.file)).then(got => { if (got) im.src = got.url; else if (el.isConnected) { el.closest('li').classList.add('nopic'); el.remove(); } });
    return el;
  }
  function doneEl(p, a, x) {
    const pic = pictureEl(a, x), words = x.out ? 'You took it out. The task is open, and its own branch keeps the work.' : x.report ? x.report.text : '';
    return h('li', { class: [x.out ? 'gone' : '', pic ? '' : 'nopic', x.review ? 'with' : ''].filter(Boolean).join(' ') || null, 'data-rv': x.review ? x.key : null }, pic, h('span', { class: 'arep-did-text' }, taskLink(p, x), words ? h('span', { dir: 'auto' }, words) : null, x.out ? null : Reviews.askHow(p, a, x)), reviewOf(p, a, x), Reviews.builtEl(p, a, x));
  }
  /* its review, folded to a line; its pictures are read once for as long as the report is open */
  const reviewOf = (p, a, x) => Reviews.under(p, a, x, again, cur ? cur.urls : null);
  const again = () => { if (cur) { cur.sig = ''; tend(); } };
  /* the reviews of what is not in What got done: everything together, and a task let go of after its own */
  function restEl(p, a, x) {
    return h('li', { class: 'with nopic', 'data-rv': x.key }, h('span', { class: 'arep-did-text' }, x.whole ? h('b', { class: 'arep-task gone', dir: 'auto' }, x.title) : taskLink(p, x)), reviewOf(p, a, x));
  }
  function waitsEl(p, a, x) {
    const v = kit().viewOf(a), vt = v && v.tasks.find(y => y.key === x.key), t = taskOf(p, x), th = vt && vt.thread && v.env ? { id: vt.thread, env: v.env } : t && T3.latest(t);
    const why = String(x.stays.why || '').replace(/^The mock is ready/i, 'Its mock is ready') || endStop(OneClick.STAYS[x.stays.as][0]);
    return h('li', null, taskLink(p, x), h('span', { dir: 'auto' }, endStop(why)), th && th.env ? kit().talkBtn(p, th.env, th.id, 'Opens its conversation, to answer it') : null);
  }
  function bodyOf(p, a) {
    const decided = decisionsOf(a), rounds = roundsOf(p, a), asked = askedOf(a), did = doneIn(a), waits = waitsOf(a), left = unfinished(a), seen = Reviews.of(a), rest = seen.filter(x => !did.includes(x));
    return [OneClick.leaderEl(p, leadLine(p, a)), seen.length ? Reviews.headEl(p, Reviews.speech(p, a), 48) : null,
      decided.length ? sec('Decisions you may want to change', h('ol', { class: 'rv-list arep-decided' }, decided.map(({ x, d }) => h('li', null, h('b', { dir: 'auto' }, d.what), d.why ? h('span', { dir: 'auto' }, d.why) : null, taskLink(p, x))))) : null,
      rounds.length || asked.length ? sec('Answered without you', ...rounds.map(o => roundEl(p, o)), asked.length ? h('div', { class: 'arep-round' }, h('ul', null, asked.map(e => askedEl(p, a, e)))) : null) : null,
      did.length ? sec('What got done', h('ul', { class: 'arep-did' }, did.map(x => doneEl(p, a, x)))) : null,
      rest.length ? sec(did.length ? 'Reviewed besides' : 'Reviewed', h('ul', { class: 'arep-did' }, rest.map(x => restEl(p, a, x)))) : null,
      waits.length ? sec('Waits for you', h('ul', { class: 'rv-list arep-waits' }, waits.map(x => waitsEl(p, a, x)))) : null,
      left.length ? sec('Not finished', h('ul', { class: 'rv-list arep-left' }, left.map(x => h('li', null, taskLink(p, x), h('span', { dir: 'auto' }, endStop((x.stays && x.stays.why) || 'Its own branch keeps the work')))))) : null].filter(Boolean);
  }
  /* The foot: what is yours to decide on a branch that waits, or what Claude is at with it; else what its reviews left to answer. */
  function footOf(r) {
    const { a } = r, v = kit().viewOf(a);
    if (!v || !OneClick.waits(a)) return Reviews.of(a).length ? Reviews.footEls(r.p, a, again) : [];
    const l = OneClick.lastStep(r, v);
    if (!l.yours) return [h('p', { class: 'arep-foot-say', role: 'status' }, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('claude', 14) }), l.s.word + '.')];
    if (cur.asks) return [h('div', { class: 'atk-sure', role: 'group', 'aria-label': 'Throw it away' }, h('p', null, OneClick.throwWords(a)), h('span', { class: 'atk-acts' },
      h('button', { class: 'btn btn-small atk-sure-yes', type: 'button', 'data-key': 'r-yes', onclick: () => { Panel.close(); OneClick.press(r, 'throw'); } }, 'Throw it away'),
      h('button', { class: 'btn btn-small btn-quiet', type: 'button', 'data-key': 'r-no', onclick: () => { cur.asks = false; paintFoot('r-one-throw'); } }, 'Not yet')))];
    const no = OneClick.dirtyWords(a, v) || (v.one || {}).why;
    return [h('span', { class: 'atk-acts' }, OneClick.buttons(r, v, () => { cur.asks = true; paintFoot('r-yes'); }, { from: 'r-', after: () => Panel.close() })), no ? h('p', { class: 'take-dirty' }, no) : null].filter(Boolean);
  }
  function paintFoot(focus = '') {
    cur.foot.replaceChildren(...footOf(cur));
    const b = focus && $('[data-key="' + focus + '"]', cur.foot);
    if (b) b.focus({ preventScroll: true });
  }

  /* ---------- opening it, and keeping up ---------- */
  /* what it shows, so the watcher's word redraws it only when that changed */
  const sigOf = ({ p, a, open }) => { const v = kit().viewOf(a), f = T3.folderState(a.folder); return JSON.stringify([a, [...open], Reviews.left(p, a).length, OneClick.stage(a, v), v && v.one, (f && f.dirty) || 0, rowsOf(a).map(x => [picsOf(a, x).map(y => y.file), (taskOf(p, x) || {}).text, roundState(taskOf(p, x))])]); };
  /* key: one of its reviews, opened and in view */
  function open(p, a, key = '') {
    if (!has(a)) return;
    Reviews.openIn.clear();
    if (key) { Reviews.openIn.add(a.id + key); const x = Reviews.of(a).find(y => y.key === key); if (x) Reviews.land(a, x); }
    const from = ((document.activeElement && document.activeElement.dataset) || {}).key || '';
    const body = h('div', { class: 'cr-body rv-body arep-body' }), foot = h('div', { class: 'arep-foot' }), end = a.back || a.end || Date.now(), rushed = a.one === 'rushed';
    const kind = a.one ? OneClick.KINDS[a.one].name.toLowerCase() : 'attack';
    Panel.open(OneClick.first(p) + '\u2019s report', h('div', { class: 'arep-wrap' }, body, foot), 'cr rv arep', {
      above: h('p', { class: 'pv-task-ms' }, rushed ? h('span', { class: 'hat hat-led', 'aria-hidden': 'true', html: hatSvg(14) }) : iconEl('attack', 14), p.name + ', ' + kind + ', ' + fmtStamp(a.at) + ' to ' + (end - a.at < 20 * 3600e3 ? fmtTime(end) : fmtStamp(end))),
      onClose: () => { for (const u of cur ? cur.urls.values() : []) URL.revokeObjectURL(u); cur = null; Reviews.closed(from); } });
    cur = { p, a, body, foot, asks: false, sig: '', urls: new Map(), open: Reviews.openIn };
    tend();
    const at = key && $('[data-rv="' + CSS.escape(key) + '"]', body), x = key && Reviews.of(a).find(y => y.key === key);
    if (at) at.scrollIntoView({ block: 'start' });
    if (x) Reviews.read(p, a, [x]);                            // drawn first, so what is new still says so while you look
  }
  /* Drawn again when what it shows changed, the keyboard kept where it was; closed once its attack is gone. */
  function tend() {
    if (!cur) return;
    const p = getProject(cur.p.id), a = p && (p.attacks || []).find(x => x.id === cur.a.id);
    if (!a || !has(a)) { Panel.close(); return; }
    Object.assign(cur, { p, a });
    const sig = sigOf(cur);
    if (sig === cur.sig) return;
    cur.sig = sig;
    inPlace(() => { cur.body.replaceChildren(...bodyOf(p, a)); paintFoot(); }, cur.body.parentElement);
  }
  /* The button that opens it, under its leader's line, or with a past attack's rows. */
  function button(p, a, past = '') {
    if (!has(a)) return null;
    const tip = 'What it decided, what it did' + (a.one === 'rushed' ? ', and what it answered for you' : '') , icon = h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('doc', 13) });
    const b = h('button', { class: 'btn btn-small ' + (past ? 'arep-read' : 'atk-lead-do'), type: 'button', 'data-key': 'report-' + a.id, title: tip, onclick: () => open(p, a) }, icon, 'Read the report');
    return past ? h('p', { class: past }, b) : b;
  }
  return { open, has, button, tend, isOpen: () => !!cur, _test: { leadLine } };
})();
