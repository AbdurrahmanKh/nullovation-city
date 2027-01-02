/* ---------- Your secretary's side panel (The Secretary, Brainstorm 1 and Round 1) ----------
   His task "Idea: a secretary for the city" in Nullovation City Hall, Features. "I can click one button on may keyboard
   and the secretary conversation shows. I can tell it there is a problem or to create a task for me. (I can also create a
   task from that panel with our normal way)", "I could even ask something not related to the city". And: "just a side panel
   with its own conversations."
   - Who it is: whoever holds the position Your secretary in Leaders, Proxima until you give it to another ("no need for a
     new character proxima is the seceratry for now"). On no building: its conversations show here alone.
   - The panel (A1) stands at the right edge, 440 px, and the map ends where it begins. The messages and the box are the
     leader's panel's own, a third size of it (77-chat.js): this module is the desk it asks there, the face and the
     conversations over the messages, what she made, whom she names, and your own + Task.
   - Her key (A2) is the one left of 1, and P; your leaders are on Shift and that key. Ctrl+Alt and the key calls her from
     any window of this PC: the T3 watcher holds it and says so in t3/call.json.
   - A problem becomes a task (B1): it shows under her answer, with Start on it, Open Task and Delete, and no news of its
     leader's tells it a second time. What is a project leader's goes there with your press alone (B3): she names the
     building on a last line, Hand to: <building>, which shows as its leader with Send it to. The whole conversation goes,
     hers too: "send it to Talal should send the full conversation ... not resend the same message I just did".
   - + Task turns the box into the city's own line with the same marks (B4, 66-quickadd.js).
   - Done ends the conversation in view, under her last answer, and the icon of her conversations blinks while one is at
     work and wears a red dot once one is handed back (End a conversation easily, its mock, A2 and B1).
   - Her conversations run in a folder of their own on this PC (C1), which the T3 helper keeps and starts them in.
   - What she suggests over the box (E1) the city works out by itself, asking no Claude.
   - While this PC cannot bring in the newest of what she knows of the city, a line over the box says when it last came
     in (his task "Say when what Proxima knows is out of date").
   - While you were away: 79-away.js. Left out by his answers: what you have open going with your words (B2), her dance
     (F1), your mail, for now (E2).
   Kept in this browser, since its conversations are this PC's: each one's thread and title, when you last saw it, and what
   was made, added and sent on from it. */
const Secretary = (() => {
  const ID = 'secretary', KEY = 'nullovation-city:secretary', MOST = 40, GONE = 80, OWN = 16 * 3600e3, BACK = 30 * 60e3;
  const holder = () => holderOf('secretary');
  const can = () => !!holder() && !touchScreen();            // a PC's: nothing is sent to Claude or T3 from a phone
  const nameOf = p => Attack.leadName(News.speakerOf(p));
  const lead = p => (leaderOf(p) ? nameOf(p) : 'Claude');    // who takes a building's work
  const openTaskIn = (p, t) => FullView.openTask(p.id, t.id);
  /* A building and its task as they are at the press: a row drawn a while ago may hold one put back since, by Esc in the
     task's panel or by the shared copy. */
  const live = (p, t = null) => { const q = getProject(p.id); return [q, (q && t && q.todos.find(x => x.id === t.id)) || null]; };

  /* ---------- what is kept ---------- */
  const str = (v, n) => (typeof v === 'string' ? v.slice(0, n) : ''), num = v => (Number.isFinite(v) ? v : 0), arr = (v, ok = Boolean) => (Array.isArray(v) ? v.filter(ok) : []), obj = v => (v && typeof v === 'object' && !Array.isArray(v) ? v : {});
  let st = null, saved = true;
  function load() {
    let v = {};
    try { v = obj(JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { if (st) return st; }
    const now = Date.now();
    return { folder: str(v.folder, 400), gone: arr(v.gone, x => typeof x === 'string').slice(-GONE),
      own: arr(v.own, x => x && typeof x.id === 'string' && now - num(x.at) < OWN),
      talks: arr(v.talks, x => x && typeof x.id === 'string' && num(x.at)).map(x => ({ ...x, env: str(x.env, 200), title: str(x.title, 200), seen: num(x.seen), did: arr(x.did), mine: arr(x.mine), hand: obj(x.hand), how: x.how && typeof x.how === 'object' ? x.how : null })) };
  }
  st = load();
  function edit(fn) {
    if (saved) st = load();
    fn();
    st.talks = st.talks.sort((a, b) => b.at - a.at).slice(0, MOST);
    try { localStorage.setItem(KEY, JSON.stringify(st)); saved = true; } catch (e) { saved = false; }      // kept while the page stays open
  }
  window.addEventListener('storage', e => { if (e.key === KEY) { st = load(); Chat.refresh(); } });
  const talk = id => st.talks.find(x => x.id === id) || null;
  const own = id => st.own.find(x => x.id === id) || null;
  const known = id => !!id && (!!talk(id) || st.gone.includes(id));
  /* A session of Claude's that is one of her conversations: by its thread, else by her folder. */
  const inFolder = path => { const f = ClaudeWork.pathKey(st.folder), c = f && ClaudeWork.pathKey(path); return !!c && (c === f || c.startsWith(f + '\\')); };
  const owns = s => !!s && (known(s.thread) || inFolder(s.cwd));

  const dropped = new Map();                                 // a conversation you closed, as it was: Undo brings it back
  /* A conversation of hers, from its first message on, or back with Undo or from where its task was added. */
  function keep(th) {
    const had = talk(th.id);
    if (had && (had.env || !th.env)) return;
    edit(() => {
      const x = talk(th.id), now = Date.now();
      if (x) { x.env = th.env; return; }
      st.talks.push(dropped.get(th.id) || { id: th.id, env: th.env || '', title: cutWord(String(th.title || ''), 140), at: th.at || now, seen: th.fresh ? 0 : now, did: [], mine: [], hand: {}, how: null });
      st.gone = st.gone.filter(y => y !== th.id);
    });
    dropped.delete(th.id);
  }
  /* A new talk, hers or a building's, has its thread: her own takes what was added to it by then, and words she or you sent
     on to a building's leader know where they went. */
  function started(sent, th) {
    edit(() => {
      const k = th.pid === ID ? talk(th.id) : null, e = k && Chat.entry(sent);
      if (k) { k.title = e && e.text ? cutWord(e.text, 140) : k.title; k.mine.push(...adds.filter(a => a.on === sent).map(({ on, ...a }) => a)); }
      for (const x of [...st.talks.flatMap(t => Object.values(t.hand)), ...st.own]) if (x.sent === sent) Object.assign(x, { thread: th.id, env: th.env });
    });
    if (th.pid === ID) adds = adds.filter(a => a.on !== sent);
  }
  /* After the watcher's every word: her folder, where each conversation stands, and one begun there some other way. */
  function tend() {
    const w = T3.secretary(), rows = (T3.watched() || {}).threads || [], has = known;
    const late = rows.filter(x => { const k = talk(x.id), at = lastAt(x); return k && (at > k.at + 1000 || (x.env && !k.env)); });
    const fresh = w && w.folder ? rows.filter(x => !has(x.id) && ClaudeWork.pathKey(x.folder) === ClaudeWork.pathKey(w.folder)) : [];
    listen();
    if (!(w && w.folder !== st.folder) && !late.length && !fresh.length) return;
    edit(() => {
      if (w) st.folder = w.folder;
      for (const x of late) { const k = talk(x.id); if (k) { k.at = Math.max(k.at, lastAt(x)); k.env = k.env || x.env || ''; } }
    });
    for (const x of fresh) keep({ id: x.id, env: x.env || '', title: x.title, at: lastAt(x), fresh: true });
  }
  const lastAt = x => num(x.last && x.last.at) || num(x.updated);

  /* ---------- what she did ---------- */
  /* An update of hers arrived (69-inbox.js): what it put in the city, for under her answer. */
  function took(id, p, got, at) {
    if (!talk(id)) return;
    edit(() => { const k = talk(id); if (k) k.did.push({ id: uid('sd'), at, pid: p.id, todos: got.todos || [], notes: got.notes || [], links: got.links || [], updated: got.updated || [] }); });
    Chat.refresh();
  }
  const tasksOf = (p, ids) => ids.map(id => p.todos.find(t => t.id === id)).filter(Boolean);
  const notesIn = (p, ids) => ids.filter(id => p.notes.some(n => n.id === id) || p.todos.some(t => (t.notes || []).some(n => n.id === id)));
  /* What of it is still in the city, or null. */
  function still(x) {
    const p = getProject(x.pid), ts = p ? tasksOf(p, arr(x.todos)) : [], ns = p ? notesIn(p, [...arr(x.notes), ...arr(x.updated)]) : [], ls = p ? arr(x.links).filter(id => p.links.some(l => l.id === id)) : [];
    return ts.length || ns.length || ls.length ? { p, ts, n: ts.length + ns.length + ls.length } : null;
  }

  /* Her last line when what you said is a building's leader's: Hand to: <building>, with a building the city has. */
  const HAND = /(?:^|\n)[\s>*_`]*Hand to:[\s*_`]*([^\n]+?)[\s*_`.]*$/i;
  const named = name => { const k = String(name).trim().toLowerCase(); return DB.projects.find(p => p.name.trim().toLowerCase() === k) || null; };
  function handOf(text) {
    const s = String(text || '').trimEnd(), m = HAND.exec(s), p = m && named(m[1]);
    return p ? { p, text: s.slice(0, m.index).trimEnd() } : null;
  }

  /* ---------- what became of a conversation, in its row's few words ---------- */
  const FATE = {
    task: x => ({ state: x.n > 1 ? 'Added ' + x.n + ' tasks' : 'Added a task', icon: 'task', color: '#B58CFF' }),
    said: () => ({ state: 'Answered you', icon: 'tAnswer', color: '#8FD0F7' }),
    hand: () => ({ state: 'Waits for you to send it', icon: 'tAnswer', color: '#FFD27A' }),
    sent: x => { const p = getProject(x.to); return { state: 'Sent to ' + (p ? lead(p) : 'its leader'), icon: 'mTwo', color: '#A39BBD' }; },
  };
  const mineAt = c => { const i = [...c.doc.items].reverse().find(y => y.by !== 'claude' && !Chat.held(y).fold); return i ? i.at : 0; };
  /* By its last turn: what she added since your words, whom she named and whether you sent it, else her answer. Its file
     says it while the conversation is in view; kept then (how), since one out of view has no file. */
  function fateOf(c) {
    const k = c.kept || {}, how = k.how || null, doc = c.behind ? null : c.doc;
    if (!doc && how && !(c.at > how.at + 1500)) return how;
    const since = doc ? mineAt(c) : how ? how.at : 0, said = doc ? [...doc.items].reverse().find(i => i.by === 'claude' && !i.say) : null, h = handOf(said ? said.text : T3.lastOf(c.w));
    if (h) return said && (k.hand[said.n] || {}).sent ? { at: c.at, k: 'sent', to: h.p.id } : { at: c.at, k: 'hand', to: h.p.id };
    const n = arr(k.did, x => x.at >= since).reduce((a, x) => a + arr(x.todos).length, 0);
    return n ? { at: c.at, k: 'task', n } : { at: c.at, k: 'said' };
  }

  /* ---------- the desk: what the leader's panel asks of her (77-chat.js) ---------- */
  const desk = {
    folder: () => st.folder || (T3.secretary() || {}).folder || '',
    talks: () => [...st.talks.map(k => ({ ...k, th: { id: k.id, env: k.env, title: k.title } })), ...st.own.filter(x => Date.now() - x.at < OWN).map(x => ({ ...x, own: true }))],
    session: id => ClaudeWork.hers().find(s => s.thread === id) || null,
    /* A row with no conversation behind it: words that went straight to a building's leader, or what you missed. */
    says: c => {
      const x = c.kept;
      if (x.k === 'away') return Away.says(x);
      const e = Chat.entry(x.sent), bad = !!e && e.st === 'bad', f = bad ? { state: 'Not sent', icon: 'tCritical', color: '#FF4D5E' } : FATE.sent({ to: x.pid });
      return { kind: bad ? 'you' : 'news', grp: '', at: x.at, since: x.at, name: x.text || ChatFiles.say(arr(x.files)), line: f.state, ...f };
    },
    isNew: c => !!c.kept && !isOwn(c) && !c.run && !c.bg && c.at > c.kept.seen + 500,
    became: c => { const how = fateOf(c); return (FATE[how.k] || FATE.said)(how); },
    saw: c => {
      const k = c.kept;
      if (!k || document.hidden || !isOn) return;
      if (isOwn(c)) { if (!k.seen) edit(() => { const x = own(k.id); if (x) x.seen = Date.now(); }); return; }
      const how = c.doc && !c.behind && !c.run && !c.bg ? fateOf(c) : null, was = k.how || {}, moved = how && (how.k !== was.k || how.at !== was.at || how.n !== was.n || how.to !== was.to);
      if (c.at > k.seen || moved) edit(() => { const x = talk(k.id); if (x) { x.seen = Math.max(x.seen, Date.now(), c.at); if (moved) x.how = how; } });
    },
    /* What shows first as you call her: what you missed, an answer not read yet, the one you left a moment ago, one that
       works or waits for you; else a new talk. */
    first: cs => cs.find(c => isOwn(c) && c.kept.k === 'away' && Away.waits(c.kept)) || cs.find(c => c.dot && !isOwn(c))
      || (left.key && Date.now() - left.at < BACK ? cs.find(c => c.key === left.key) || (left.key === 'new' ? null : undefined) : undefined) || (left.key === 'new' && Date.now() - left.at < BACK ? null : cs.find(c => c.waits || c.run || c.bg || c.talk0)) || null,
    words: i => { const h = i.say ? null : handOf(i.text); return h ? { ...i, text: h.text } : i; },
    cannot: () => (T3.tiles() === 'claude' ? 'T3 is off in Settings, Links, and ' + nameOf(home) + ' answers through it' : T3.watching() && !T3.secretary() ? 'Run the T3 setup again, in Settings, Links: the one on this PC is from before ' + nameOf(home) + ' had a desk' : ''),
    end: c => (ends(c) && !joined(c) ? h('div', { class: 'ch-acts sp-end' }, doneEl(c)) : null),
    left: c => (isOwn(c) ? (c.kept.k === 'away' ? Away.rows(c.kept) : straightEls(c.kept)) : madeIn(c)),
    blank: () => adds.filter(a => !a.on && still(taskIn(a))).map(a => ({ k: 'zo' + a.id, el: () => ownEl(a) })),
    draw: (v, m, waits) => draw(v, m, waits),
    picked: () => { listOn = false; },
    drop: c => {
      const k = c.kept;
      if (!k) return;
      if (!isOwn(c)) dropped.set(k.id, talk(k.id));
      edit(() => { if (isOwn(c)) st.own = st.own.filter(x => x.id !== k.id); else { st.talks = st.talks.filter(x => x.id !== k.id); st.gone = [...st.gone.filter(x => x !== k.id), k.id].slice(-GONE); } });
    },
    back: c => edit(() => { const { th, own: o, ...x } = c.kept; st.own = [...st.own.filter(y => y.id !== x.id), x]; }),      // a row with no conversation behind it, closed and back
  };
  const isOwn = c => !!(c && c.kept && c.kept.own);
  /* She stands for a building in the leader's panel: with no plot, no tasks and no news of her own. New talks start on
     Sonnet at Medium, as he had it on the page; the line under the box changes it. */
  const home = { id: ID, name: 'Your secretary', get leader() { const l = holder(); return l ? l.id : ''; }, todos: [], notes: [], links: [], milestones: [], activity: [], attacks: [], starts: { agent: 'claude-sonnet-5-6', effort: 'medium' }, desk };

  /* ---------- among the messages: what she made, what you added, whom she names ---------- */
  const taskIn = a => ({ pid: a.pid, todos: [a.tid] });
  function madeIn(c) {
    const out = [], k = c.kept, items = c.doc ? c.doc.items : [], turn = c.run && c.doc ? c.doc.turn : 0, answer = i => i.by === 'claude' && !i.say && !(turn && i.run === turn);
    for (const a of c.talk0 ? adds.filter(x => x.on === c.talk0.id) : k ? k.mine : []) if (still(taskIn(a))) out.push({ k: 'zo' + a.id, at: a.at, el: () => ownEl(a) });
    if (!k) return out;
    const end = ends(c) ? joined(c) : null;
    for (const x of k.did) if (still(x)) { const i = items.find(y => answer(y) && y.at >= x.at - 1000); out.push({ k: 'zd' + x.id, at: i ? i.at + 1 : x.at, el: () => madeEl(x, x === end ? doneEl(c) : null) }); }      // under the answer of its turn
    for (const i of items) { const h = answer(i) ? handOf(i.text) : null; if (h) out.push({ k: 'zh' + i.n, at: i.at + 2, el: () => handEl(h.p, k.hand[i.n] || {}, () => sendOn(c, i, h.p), 'This whole conversation goes') }); }
    return out;
  }
  /* Done, under all that is in a conversation once she is through with it, and no word of yours is still on its way to her:
     it ends as by the x on its row. What you missed has an x of its own. On the line of what you do next with a task she
     made, where that comes last. */
  const ends = c => !!c.kept && c.kept.k !== 'away' && !c.run && !c.bg && !c.talk0 && !Chat.unheard(c) && Chat.closes(c);
  const doneEl = c => btn('spDone', 'Done', 'sp-done', Chat.closeTip(c), () => { Chat.drop(ID, c.key); Chat.focusSide(); }, { icon: 'tick' });
  const oneTask = x => { const s = still(x); return !!s && s.n === 1 && s.ts.length === 1; };
  function joined(c) {
    const k = c.kept, x = isOwn(c) ? null : [...arr(k.did)].reverse().find(still), items = c.doc ? c.doc.items : [], i = items[items.length - 1];
    if (!x || !oneTask(x) || !i || handOf(i.text) || k.mine.some(a => a.at > i.at && still(taskIn(a)))) return null;
    const under = items.find(y => y.by === 'claude' && !y.say && y.at >= x.at - 1000);      // the answer it shows under, as madeIn has it
    return (under ? under === i : x.at > i.at) ? x : null;
  }
  const face = () => Chat.ui.faceEl(News.speakerOf(home), false);
  const btn = (id, name, cls, title, go, { icon = '', off = '' } = {}) => h('button', { id, class: 'btn btn-small ' + cls, type: 'button', title: off || title, disabled: !!off, onclick: go }, icon ? iconEl(icon, 12) : null, h('span', null, ...inNums(name)));
  const inNums = s => String(s).split(/(\d+)/).filter(Boolean).map(x => (/^\d+$/.test(x) ? h('span', { class: 'sp-num' }, x) : x));      // numbers are in the body font
  const did = words => h('p', { class: 'sp-did' }, iconEl('tick', 12), words);
  const thumb = p => h('span', { class: 'sp-thumb', 'aria-hidden': 'true' }, MapView.thumb(p));
  /* The task's own tile, as Claude's in a leader's panel, its milestone over it, with its building first, since hers go
     to any of them, and what you most likely do next under it. Several at once have Start on it each, on its own row, and
     one model over them all: they are one building's, as the pick is, and each goes on what the bot shows as you press. */
  function madeEl(x, done = null) {
    const { p, ts, n } = still(x), t = n === 1 && ts.length === 1 ? ts[0] : null, goes = ts.some(y => canStart(p, y));
    return h('div', { class: 'sp-made' }, h('div', { class: 'ch-row theirs ch-tail' }, face(), h('div', { class: 'ch-b ch-file' + (n === 1 ? ' one' : '') },
      h('div', { class: 'sp-in' }, thumb(p), h('b', { dir: 'auto', title: p.name }, p.name), ...(goes ? modelEls(p, x.id) : [])),
      News.addedTiles(p, { todos: arr(x.todos), notes: arr(x.notes), links: arr(x.links), updated: arr(x.updated) }, t ? null : y => rowStart(p, y, x.id)), h('span', { class: 'ch-meta' }, h('time', null, fmtTime(x.at))))),
    t ? h('div', { class: 'ch-acts' }, ...nextEls(p, t, x.id), done) : null);
  }
  /* Started, a row shows the bot of what it runs on, since the one over them all may have moved on for the next. */
  function rowStart(p, t, id) {
    const e = startEl(p, t, id + '-' + t.id, true), th = T3.latest(t);
    return e && h('span', { class: 'sp-go' }, e.tagName === 'BUTTON' || !th ? null : T3.threadBot(th), e);
  }
  /* The model Start on it uses (Let me pick the model before I send a task from Proxima's answer): the building's own pick,
     the same one as in Claude's panel and its leader's box, as the bot, with the same list. */
  let picking = '';                                          // what she made whose list of models is open
  function modelEls(p, id) {
    const at = 'spAgent-' + id, show = on => { picking = on ? id : ''; Chat.still(() => {}); }, focus = sel => { const b = document.getElementById(at), e = b && (sel ? b.closest('.sp-in').querySelector(sel) : b); if (e) e.focus({ preventScroll: true }); };
    return T3.agentEls(p, OpenInClaude.folderFor(p), { id: at, open: picking === id,
      toggle: () => { const on = picking !== id; show(on); focus(on ? '.oc-folder-opt.on, .oc-folder-opt' : ''); },
      shut: back => { show(false); if (back) focus(''); },
      onModel: m => { show(true); focus('[data-agent="' + m + '"]'); }, onEffort: () => { show(false); focus(''); }, onCode: () => { show(true); focus('[data-ultra]'); } });
  }
  /* Who has a task already, or what became of it; '' while nobody is on it. */
  const standing = (p, t, short) => {
    const at = short ? '' : ', at ' + p.name + '.', who = lead(p);
    return T3.isTicked(t) ? 'Ticked' + (short ? '' : ' off.') : Attack.has(t) ? (short ? 'In the attack' : 'It is in the attack at ' + p.name + '.') : T3.latest(t) ? who + (T3.isWorking(p, t) ? ' is on it' : ' has it') + at : Commands.sent(t) ? (short ? 'On its way' : 'On its way to ' + who + at) : '';
  };
  const canStart = (p, t) => t.shift !== 'errand' && !standing(p, t) && !Commands.cannot(p);
  /* One of several went: the focus goes on to the next of them. */
  function onward(id) {
    const b = document.activeElement === document.body && document.querySelector('#sidePanel .sp-go [id^="spStart-' + id.split('-')[0] + '-"]:not(:disabled)');
    if (b) b.focus({ preventScroll: true });
  }
  /* Start on it sends the task as Build it does, or for its round first when it needs one, on the model its building is on;
     once sent it says who has it, in few words on a row (short), which names the building itself. An errand is yours: none.
     Drawn again once the send is written, as Ultracode goes off with it. */
  function startEl(p, t, id, short = false) {
    const is = standing(p, t, short), who = lead(p), no = Commands.cannot(p);
    return is ? did(is) : t.shift === 'errand' ? null : btn('spStart-' + id, 'Start on it', 'sp-claude', 'Sends the task to ' + who + ' at ' + p.name + ', as ' + (Commands.thinks(t) ? 'Wizard it' : 'Build it') + ' does' + (no ? '' : ', on ' + T3.pickOf(p, OpenInClaude.folderFor(p)).short), () => { const [q, x] = live(p, t); if (x) Commands.startNext(q, x, () => Chat.refresh()).then(() => Chat.refresh()); Chat.refresh(); onward(id); }, { icon: 'claude', off: no });
  }
  const nextEls = (p, t, id) => [startEl(p, t, id), btn('spOpen-' + id, 'Open Task', '', 'Opens it at ' + p.name, () => openTaskIn(p, t))].filter(Boolean);
  /* A task you added yourself in her panel, with Undo while nothing changed it. */
  function ownEl(a) {
    const p = getProject(a.pid), t = p.todos.find(x => x.id === a.tid), due = dueInfo(t), u = undos.get(a.id);
    return h('div', { class: 'sp-own' }, iconEl('task', 13), h('span', { dir: 'auto' }, 'You added ', h('a', { class: 'ld-task', href: '#', title: 'Open ' + t.text, onclick: e => { e.preventDefault(); openTaskIn(p, t); } }, t.text), ' to ' + p.name + (due ? ', ' + due.text.charAt(0).toLowerCase() + due.text.slice(1) : '') + '.'),
      u && u.was === asIs(t) ? h('button', { id: 'spUndo-' + a.id, class: 'sp-undo', type: 'button', title: 'Takes it back out, with what you typed in the line again', onclick: () => takeBack(a) }, 'Undo') : null);
  }
  const asIs = t => JSON.stringify([t.text, t.due, t.done, t.milestoneId, t.shift, t.description, (t.threads || []).length, !!t.round]);

  /* ---------- to the leader it belongs to ---------- */
  /* x: { sent, thread, env, at }, once it went; what: what the press sends. */
  function handEl(p, x, send, what = 'Your words go') {
    const sp = News.speakerOf(p), who = lead(p), e = x.sent ? Chat.entry(x.sent) : null, bad = !!e && e.st === 'bad', no = OpenInClaude.folderFor(p) ? T3.why() : 'T3 needs a folder link at ' + p.name;
    const to = h('div', { class: 'sp-hand' }, h('span', { class: 'sp-hand-f' }, News.faceOf(sp, 44)), h('div', { class: 'sp-hand-t' }, h('b', { class: 'ld-name', dir: 'auto' }, leaderOf(p) ? sp.name : p.name), h('span', { dir: 'auto' }, leaderOf(p) ? p.name : 'No leader yet')),
      x.sent && !bad ? h('div', { class: 'sp-hand-did' }, h('p', null, iconEl(e && e.st === 'clock' ? 'clock' : 'tick', 12), e && e.st === 'clock' ? 'On its way' : 'Sent, ' + Chat.ui.when(x.at)), h('a', { href: '#', class: 'ld-task', title: 'Opens it at ' + p.name, onclick: ev => { ev.preventDefault(); follow(p, x); } }, 'Follow it there'))
        : btn(null, 'Send it to ' + (leaderOf(p) ? who : p.name), 'sp-claude', what + ' to ' + who + ' as a new talk at ' + p.name, send, { icon: 'claude', off: no }));
    to.style.setProperty('--ld', sp.color);
    return h('div', { class: 'ch-row theirs sp-wide' }, face(), h('div', null, to, bad ? h('p', { class: 'sp-bad' }, 'Not sent: ' + (e.why || 'T3 did not take it.')) : null));
  }
  function follow(p0, x) { const [p] = live(p0); if (!p) return; if (x.thread) Chat.openThread(p, { id: x.thread, env: x.env || '', title: '' }); else Chat.openFull(p); }
  /* What the new talk there goes by: your own words that led to her answer, your last ones, and the ones before while she
     only asked you something in between. */
  function askOf(c, answer) {
    const items = c.doc.items, got = [];
    for (let j = items.findIndex(i => i.n === answer.n) - 1; j >= 0; j--) {
      const i = items[j];
      if (i.by === 'claude') { if (!i.say && got.length && !/\?[\s*_]*$/.test(i.text)) break; continue; }
      const x = Chat.held(i);
      if (!x.fold) got.unshift(x.text);
    }
    return got.filter(Boolean).join('\n\n');
  }
  /* The conversation from its first word to the answer that names the leader, for that leader to go on from: who said each,
     and when, what you picked where she asked, and the tasks that came of it. Your pictures go with it, numbered on through
     all of it, the newest 8, T3's most. Past WHOLE characters its beginning stays out, and T3's thread of it is named. */
  const WHOLE = 60000;
  function wholeTo(c, answer, p) {
    const items = c.doc.items.slice(0, c.doc.items.findIndex(i => i.n === answer.n) + 1), who = News.speakerOf(home).name, k = c.kept, parts = [];
    const own = new Map(items.filter(i => i.by !== 'claude').map(i => [i, arr(Chat.held(i).files, f => f.file)])), all = [...own.values()].flat(), out = Math.max(0, all.length - 8), files = [];
    let seen = 0;
    for (const i of items) {
      if (i.by === 'claude') { const h = handOf(i.text); parts.push({ at: i.at, by: who, text: h && h.p.id === p.id ? h.text : i.text }); continue; }
      const x = Chat.held(i), mine = own.get(i), first = seen, no = d => first + d - out, say = d => (no(d) > 0 ? '[' + no(d) + ']' : '[an older file, not sent along]');
      if (x.fold === 'skip') continue;
      seen += mine.length;
      mine.forEach((f, j) => { if (no(j + 1) > 0) files.push({ ...f, name: renamed(f.name, no(j + 1), mine.length > 1, all.length - out > 1) }); });
      parts.push({ at: i.at, by: i.from ? 'Another conversation of Claude\u2019s' : 'Me', text: x.text ? x.text.replace(/\[(\d)\]/g, (w, d) => (+d >= 1 && +d <= mine.length ? say(+d) : w)) : mine.map((f, j) => say(j + 1)).join(' ') });
    }
    const added = (x, by) => { const s = x.at <= answer.at + 1000 ? still(x) : null; if (s && s.ts.length) parts.push({ at: x.at, text: '(' + by + ' added to ' + s.p.name + ': ' + s.ts.map(t => '\u201c' + t.text + '\u201d').join(', ') + ')' }); };
    for (const x of arr(k.did)) added(x, who);
    for (const a of arr(k.mine)) added({ ...taskIn(a), at: a.at }, 'I');
    for (const e of Chat.answersIn(c.doc.id)) if (e.at <= answer.at) parts.push({ at: e.at, by: who + ' asked, and I answered', text: e.qs.map(q => q.q + '\n\n' + q.a).join('\n\n') });
    const lines = parts.map((x, n) => ({ ...x, n })).sort((a, b) => a.at - b.at || a.n - b.n).filter(x => x.text.trim()).map(x => (x.by ? '**' + x.by + ', ' + (ymd(x.at) === ymd(Date.now()) ? fmtTime(x.at) : fmtStamp(x.at)) + '**\n\n' : '') + x.text.trim());
    let from = lines.length, room = WHOLE;
    while (from > 0 && (from === lines.length || room >= lines[from - 1].length)) room -= lines[--from].length;
    const less = from > 0 || items.some(i => i.more);
    return { files, body: ['# My conversation with ' + who, who + ' is my secretary in the city. We talked this over and it belongs with you, so our whole conversation is below, up to where it was handed to you. Read it first and go on from there: take up what is still open in it, do not start over, and say so where something in it is wrong.',
      ...(less ? ['It was too long to stand here whole' + (from ? ': its beginning is left out' : '') + '. All of it is in T3, in the thread ' + c.doc.id + '.'] : []), ...lines.slice(from)].join('\n\n') };
  }
  /* A file's name with its new number: a pasted picture's own, and the one before a file's that came with others. */
  const renamed = (name, n, several, many) => (/^picture \d+(?=\.)/.test(name) ? name.replace(/^picture \d+/, 'picture ' + n) : (many ? n + ' ' : '') + (several ? name.replace(/^\d /, '') : name));
  function sendOn(c, answer, p0) {
    const k = c.kept, was = (k.hand[answer.n] || {}).sent, [p] = live(p0);
    if (!p) return;
    const { body, files } = wholeTo(c, answer, p);
    if (was) Chat.drop0(was);
    const sent = Chat.write(p, null, askOf(c, answer), '', files, body);
    if (!sent) return;
    edit(() => { const x = talk(k.id); if (x) { x.hand[answer.n] = { pid: p.id, sent, at: Date.now() }; x.how = { at: c.at, k: 'sent', to: p.id }; } });
    Chat.refresh();
  }
  /* What you typed names a building, and goes straight to its leader: a row of its own here, to follow it from. */
  function straight(p0, text, files, was = null) {
    const [p] = live(p0);
    if (!p) return false;
    if (was) Chat.drop0(was.sent);
    const sent = Chat.write(p, null, text, '', files), id = was ? was.id : uid('so');
    if (!sent) return false;
    edit(() => { st.own = [...st.own.filter(x => x.id !== id), { id, k: 'straight', at: Date.now(), seen: Date.now(), pid: p.id, sent, text: cutWord(text, 1200), files }]; });
    Chat.select(ID, 'o:' + id);
    return true;
  }
  function straightEls(x) {
    const p = getProject(x.pid), files = arr(x.files);
    return [{ k: 'zs', el: () => Chat.ui.bubbleEl({ mine: true, kids: Chat.ui.wordsOf(x.text, files), text: x.text, time: x.at }) }, ...(p ? [{ k: 'zh', el: () => handEl(p, x, () => straight(p, x.text, files, x)) }] : [])];
  }

  /* ---------- a task the usual way: the city's own line, in her box (B4) ---------- */
  let adds = [], adding = false;                             // added in a new talk that has no thread yet; on: the message it waits for
  const undos = new Map();                                   // what Undo needs, while the page stays open
  const host = { el: null,
    added: (p, t, info) => {
      const c = view && view.c, a = { id: uid('sa'), at: Date.now(), pid: p.id, tid: t.id }, k = c && !isOwn(c) && c.kept ? talk(c.kept.id) : null;
      undos.set(a.id, { info, t, was: asIs(t) });
      if (k) edit(() => { const x = talk(k.id); if (x) x.mine.push(a); });
      else { adds.push({ ...a, on: c && c.talk0 ? c.talk0.id : '' }); if (isOwn(c)) Chat.select(ID, 'new'); }
      view.stick = true;
      Chat.refresh();
    },
    closed: () => {
      adding = false;
      if (!isOn) return;
      Chat.drawSide();
      const a = document.activeElement;
      if (!a || a === document.body || view.root.contains(a)) Chat.focusSide();
    } };
  function add(on) {
    if (on === adding || !isOn) return;
    if (!on) { QuickAdd.close(false); return; }
    adding = true; listOn = false; view.menu = view.agents = false;
    Chat.drawSide();
    QuickAdd.open({ host });
  }
  function takeBack(a) {
    const u = undos.get(a.id), p = getProject(a.pid), t = p && p.todos.find(x => x.id === a.tid);
    if (!u || !t) return;
    undos.delete(a.id);
    adds = adds.filter(x => x.id !== a.id);
    edit(() => { for (const k of st.talks) k.mine = k.mine.filter(x => x.id !== a.id); });
    adding = true;
    Chat.drawSide();
    QuickAdd.undo(p, t, u.info, host);
  }

  /* ---------- what she suggests over the box (E1): worked out here, with no Claude asked ---------- */
  const STOP = /^(the|and|for|this|that|with|from|have|has|was|are|you|your|its|not|but|can|there|even|though|make|task|add|create|please|kind|when|what|why|how|too|all|any|now|one|get|got|did|does|still|way|became|like)$/;
  const plain = s => norm(s).replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  /* An open task whose title holds three or more of your words in a row: the longest run, then the title it fills most. */
  function already(text) {
    const ws = plain(text).split(' ').filter(w => w.length > 2 && !STOP.test(w)).slice(0, 80);
    if (ws.length < 3) return null;
    let best = null;
    for (const p of DB.projects) for (const t of openTasks(p)) {
      const title = ' ' + plain(t.text) + ' ';
      let run = 0, most = 0;
      for (const w of ws) { run = title.includes(' ' + w) ? run + 1 : 0; most = Math.max(most, run); }
      const fills = most / title.trim().split(' ').length;
      if (most >= 3 && (!best || most > best.most || (most === best.most && fills > best.fills))) best = { p, t, most, fills };
    }
    return best;
  }
  const buildingIn = text => { const s = ' ' + plain(text) + ' '; return DB.projects.filter(p => s.includes(' ' + plain(p.name) + ' ') && OpenInClaude.folderFor(p)).sort((a, b) => b.name.length - a.name.length)[0] || null; };
  function chips() {
    const box = Chat.sideBox, text = box.text().trim(), files = box.files(), c = view.c, fresh = !c || isOwn(c);
    if (adding || listOn || view.ta.disabled) return [];
    if (files && !text) return [{ icon: 'task', b: 'Make a task of it', title: 'Sends it with those words', go: () => { box.put('Make a task of it. [1]'); box.send(); } }, { icon: 'help', b: 'What is this?', title: 'Puts those words in the box', go: () => { box.put('What is this? [1]'); Chat.focusSide(); } }];
    if (text.length > 7) {
      const hit = already(text), p = fresh && !T3.why() && !desk.cannot() ? buildingIn(text) : null, out = [];
      if (hit) out.push({ icon: 'task', b: 'Already a task', s: hit.t.text, title: 'Opens it at ' + hit.p.name, go: () => openTaskIn(hit.p, hit.t) });
      if (p) out.push({ p, b: 'Straight to ' + lead(p), s: p.name, title: 'Your words go to ' + lead(p) + ' as a new talk at ' + p.name, go: () => box.give((words, pics) => straight(p, words.trim(), pics)) });
      return out;
    }
    return text || files || c || desk.blank().length ? [] : nothingTyped();
  }
  /* With nothing typed in a new talk: a round to finish, what is due today, and the last thing you asked for. */
  function nothingTyped() {
    const rounds = DB.projects.flatMap(p => p.todos.filter(t => t.round && !t.archived && !T3.isTicked(t) && !News.roundDone(t) && !News.isAside(t) && !roundState(t).done).map(t => ({ p, t, begun: roundState(t).answered > 0 }))).sort((a, b) => b.begun - a.begun || b.t.round.at - a.t.round.at);
    const due = DB.projects.flatMap(p => openTasks(p).map(t => ({ p, t, d: dueInfo(t) }))).filter(x => x.d && x.d.diff === 0), r = rounds[0], d = due[0], l = Away.lastAsked(), sp = r && voiceFor(r.p);
    return [r ? { sp, b: 'Finish', s: r.t.round.title, title: 'Opens the round in the Decision Wizard', go: () => Rounds.wizard(r.p, r.t) } : null,
      d ? { icon: 'clock', b: 'Due today', s: d.t.text + (due.length > 1 ? ', and ' + (due.length - 1) + ' more' : ''), title: 'Opens it at ' + d.p.name, go: () => openTaskIn(d.p, d.t) } : null,
      l ? { icon: 'claude', b: 'Start on', s: l.t.text, title: 'Opens it at ' + l.p.name + ', to start on it from there', go: () => openTaskIn(l.p, l.t) } : null].filter(Boolean);
  }
  const voiceFor = p => { const l = holderOf('rounds'); return l ? { l, color: l.color } : News.speakerOf(p); };      // whoever holds wizard rounds says them
  function drawChips(v) {
    const cs = chips(), sig = JSON.stringify(cs.map(c => [c.b, c.s || '', c.p ? c.p.id : '', c.sp ? c.sp.l ? c.sp.l.id : '-' : '']));
    if (v.sig.chips === sig) { chipGo = cs; return; }
    v.sig.chips = sig; chipGo = cs;
    v.chips.hidden = !cs.length;
    v.chips.replaceChildren(...cs.map((c, i) => {
      const sp = c.p ? News.speakerOf(c.p) : c.sp, b = h('button', { id: 'spChip' + i, class: 'sp-chip', type: 'button', title: c.title, onclick: () => chipGo[i] && chipGo[i].go() }, sp ? h('span', { class: 'sp-chip-f' }, News.faceOf(sp, 22)) : h('span', { class: 'sp-chip-i', 'aria-hidden': 'true', html: iconSvg(c.icon, 13) }),
        h('span', { class: 'sp-chip-t' }, h('b', null, c.b), c.s ? h('span', { dir: 'auto' }, c.s) : null));
      if (sp) b.style.setProperty('--ld', sp.color);
      return b;
    }));
  }
  let chipGo = [];                                           // what each does now, over the words as they are

  /* ---------- how new what she knows of the city is ---------- */
  /* The watcher brings it from GitHub. One look that failed is tried again within minutes and says nothing; the line comes
     with the third in a row, or at once while she has none of it. */
  const LATE = 3;
  function behind() {
    const k = T3.watching() && (T3.secretary() || {}).knows, who = nameOf(home);
    if (!k || !(k.failed >= (k.at ? LATE : 1))) return '';
    return (k.at ? who + ' last caught up on how the city works ' + relAgo(k.at) : who + ' does not know yet how the city works') + ': ' + (k.off ? 'this PC cannot reach GitHub.' : 'getting the newest from GitHub fails.');
  }

  /* ---------- the panel ---------- */
  let view = null, isOn = false, listOn = false, back = null, left = { key: '', at: 0 };
  /* Once: what is hers put into the leader's panel's parts. */
  function dress(v) {
    v.root.setAttribute('role', 'region');
    v.list.classList.add('sp-list');
    v.root.append(v.list);
    v.chips = h('div', { class: 'sp-chips', hidden: true });
    arrowKeys(v.flow, '.oc-folders .oc-folder-opt');        // the list of models at a task she made
    v.late = h('p', { class: 'sp-late', title: 'It is tried again by itself every 5 minutes', hidden: true });
    v.over.after(v.late, v.chips);
    host.el = h('div', { class: 'sp-qa' });
    v.task = h('button', { id: 'spTask', class: 'sp-task', type: 'button', onmousedown: e => e.preventDefault(), onclick: () => add(!adding) });
    const under = h('div', { class: 'sp-under' }, v.task);
    v.under.before(host.el, under);
    under.append(v.under);
    v.dressed = true;
  }
  function draw(v, m, waits) {
    if (!v.dressed) dress(v);
    const sp = News.speakerOf(home), who = nameOf(home), c = m.c, n = m.cs.length, later = waits ? SendLater.of(ID).length : 0;
    if (!n) listOn = false;
    v.root.setAttribute('aria-label', who + ', your secretary');
    v.root.classList.toggle('listing', listOn); v.root.classList.toggle('adding', adding);
    const title = listOn ? 'Conversations' : waits ? 'Messages for later' : sp.name, sub = listOn ? 'With ' + who : waits ? plural(later, 'message waits', 'messages wait') + ' to go' : c ? c.name : 'Your secretary';
    const busy = m.cs.filter(x => x.run || x.bg || (x.talk0 && x.kind === 'work')).length, back = m.cs.filter(x => x !== c && (x.dot || x.waits)).length, goes = [busy && busy + ' at work', back && back + ' handed back'].filter(Boolean).join(', ');
    const empty = !c && !waits && !desk.blank().length, sig = JSON.stringify([sp.k, sp.name, sp.color, sp.l ? Leaders.url(sp.l.id) || '' : '', title, sub, n, busy, back, listOn, waits && v.later, empty]);
    if (v.sig.desk !== sig) {
      const on = v.head.contains(document.activeElement) ? document.activeElement.id : '';
      v.sig.desk = sig;
      v.head.replaceChildren(h('span', { class: 'sp-face' }, News.faceOf(sp, 54)), h('div', { class: 'sp-who' }, h('b', { class: 'ld-name', dir: 'auto' }, title), h('span', { dir: 'auto', title: c && !listOn && !waits ? sub : null }, sub)),
        h('div', { class: 'sp-tools' },
          waits && v.later ? h('button', { id: 'slBack-side', class: 'icon-btn sl-back', type: 'button', 'aria-label': 'Back to the conversation', title: 'Back to the conversation', html: iconSvg('caretR', 11), onclick: () => Chat.sideBox.waits(false) }) : null,
          n ? h('button', { id: 'spList', class: 'sp-tool' + (listOn ? ' on' : '') + (busy ? ' work' : '') + (back ? ' back' : ''), type: 'button', 'aria-expanded': String(listOn), 'aria-label': 'Your conversations with ' + who + ', ' + n + (goes ? ': ' + goes : ''), title: 'Your conversations with ' + who + (goes ? ': ' + goes : ''), onclick: () => showList(!listOn) }, h('span', { class: 'sp-ic', 'aria-hidden': 'true', html: busy ? iconSvg('chat', 15, '#7A2E20') : iconSvg('chat', 15) }), h('b', null, String(n))) : null,
          h('button', { id: 'spNew', class: 'icon-btn', type: 'button', 'aria-label': 'New talk', title: 'New talk', disabled: empty && !listOn, html: iconSvg('plus', 14), onclick: fresh }),
          h('button', { id: 'spClose', class: 'icon-btn', type: 'button', 'aria-label': 'Close', title: 'Close (Esc)', html: iconSvg('close', 15), onclick: () => close() })));
      const b = on && document.getElementById(on);           // drawn again under the keyboard's focus: it stays there
      if (b && !v.head.contains(document.activeElement)) b.focus({ preventScroll: true });
    }
    if (v.sig.task !== adding) {
      v.sig.task = adding;
      v.task.classList.toggle('on', adding);
      v.task.title = adding ? 'Back to talking to ' + who : 'Add a task yourself, the usual way';
      v.task.replaceChildren(iconEl(adding ? 'chat' : 'plus', adding ? 12 : 11), adding ? 'Talk' : 'Task');
    }
    const late = behind();
    if (v.late.textContent !== late) { v.late.textContent = late; v.late.hidden = !late; }
    if (c && c.talk0) for (const a of adds) if (!a.on) a.on = c.talk0.id;      // what you added before its first words is part of it
    requestAnimationFrame(() => { if (isOn && view === v) drawChips(v); });      // over the box, once it is drawn
  }
  function fresh() {
    listOn = false;
    adds = adds.filter(a => a.on);
    Chat.select(ID, 'new');
    if (adding) add(false); else Chat.focusSide();
  }
  function showList(on) {
    if (adding) add(false);
    listOn = on;
    Chat.drawSide();
    const b = on ? view.list.querySelector('.ch-tile-b[tabindex="0"]') : null;
    if (b) b.focus(); else if (!on) Chat.focusSide();
  }
  /* The map ends where her panel begins, as in a smaller window. */
  const room = () => window.dispatchEvent(new Event('resize'));
  /* Opens her panel, the cursor in its box: on a conversation by its row, a new talk, or what she would show first. */
  function open(on = '', th = null) {
    if (!can()) return false;
    if (th && on === 't:' + th.id) keep(th);
    const was = isOn;
    if (!was) { back = placeOf(); left = { key: Chat.at(ID), at: left.at }; if (Date.now() - left.at > BACK) adds = adds.filter(a => a.on); }
    isOn = true; if (on) listOn = false;
    view = Chat.openSide(on);
    if (view.root.parentNode !== document.body) document.body.append(view.root);
    if (!was) { document.body.classList.add('sp-open'); room(); }
    Chat.drawSide(!was);
    if (Motion.still()) view.root.classList.add('in'); else requestAnimationFrame(() => { if (isOn) view.root.classList.add('in'); });
    Chat.focusSide();
    paint();
    Away.opened();
    return true;
  }
  function close(refocus = true) {
    if (!isOn) return false;
    const had = view.root.contains(document.activeElement), root = view.root;
    isOn = listOn = false; left.at = Date.now(); picking = '';
    if (adding) { adding = false; QuickAdd.close(false); }
    Chat.closeSide();
    root.classList.remove('in');
    document.body.classList.remove('sp-open');
    room(); paint();
    if (had && refocus) { const pl = back; if (pl && pl.el.isConnected) pl.el.focus({ preventScroll: true }); focusBack(pl); }
    back = null;
    setTimeout(() => { if (!isOn) root.remove(); }, Motion.still() ? 0 : 220);
    return true;
  }
  /* Esc: the list first, then her panel. The line of + Task closes by itself (66-quickadd.js). */
  function esc() { if (listOn) showList(false); else if (adding) add(false); else close(); }

  /* ---------- her button, under the side bar's Attack ---------- */
  /* What waits for you with her: her conversations with an answer you have not seen or a question, and what you missed
     while you put it off. */
  const waiting = () => (can() ? Chat.rows(ID).filter(c => (c.dot || c.waits) && !isOwn(c)).length : 0);
  let told = -1;                                             // her part of the number on the tab's icon, as last said
  function paint() {
    const b = $('#btnSide');
    if (!b) return;
    const k = $('#khSide');                                  // her key, in the map's line of keys
    b.hidden = !can();
    if (k) k.parentNode.hidden = b.hidden;
    if (b.hidden) { if (isOn) close(false); return; }
    const sp = News.speakerOf(home), who = nameOf(home), w = waiting(), n = isOn ? 0 : w + Away.count(), far = T3.watching() && (T3.secretary() || {}).key === 'held', sig = JSON.stringify([sp.k, who, sp.color, sp.l ? Leaders.url(sp.l.id) || '' : '', n, far]);
    if (b.dataset.sig !== sig) {
      b.dataset.sig = sig;
      b.style.setProperty('--ld', sp.color);
      b.title = who + ', your secretary: tell it anything (the key left of 1, or P' + (far ? '; Ctrl+Alt and that key from any window' : '') + ')';
      b.setAttribute('aria-label', who + ', your secretary' + (n ? ', ' + n + ' for you' : ''));
      b.replaceChildren(h('span', { class: 'sp-b-f', 'aria-hidden': 'true' }, News.faceOf(sp, 22)), h('span', { class: 'sp-b-n', dir: 'auto' }, who), ...(n ? [h('span', { class: 'sp-bn', 'aria-hidden': 'true' }, String(n))] : []));
    }
    b.classList.toggle('on', isOn); b.setAttribute('aria-expanded', String(isOn));
    fit();
    if (k && k.textContent !== who) k.textContent = who;
    if (w !== told) { told = w; ClaudeWork.title(); }
  }

  /* Beside Attack, with its name; where there is no room for both, as with Attack's count while one runs, its face alone. */
  function fit() {
    const b = $('#btnSide'), a = $('#btnAttack');
    b.classList.remove('small');
    b.classList.toggle('small', !!b.offsetParent && !!a.offsetParent && b.offsetTop > a.offsetTop + 4);
  }

  /* ---------- the keys (A2) ---------- */
  function press(toggle) {
    if (!holder()) { toast('No one is your secretary: pick a leader for it in Leaders, Positions.'); return; }
    if (isOn && toggle) { close(); return; }
    if (isOn) { listOn = false; Chat.drawSide(); Chat.focusSide(); return; }
    if (Chat.isFull()) Chat.closeFull(false);                // a leader's conversations, large over the city, give way to her, and so does Quill's screen
    QuillScreen.close(false);
    open();
  }
  document.addEventListener('keydown', e => {
    if (e.repeat || e.metaKey || touchScreen()) return;
    const call = e.code === 'Backquote' && e.ctrlKey && e.altKey && !e.shiftKey, key = e.code === 'Backquote' && !e.ctrlKey && !e.altKey && !e.shiftKey, p = e.code === 'KeyP' && !e.ctrlKey && !e.altKey && !e.shiftKey, a = e.target;
    if (!(call || key || p) || (key && Chat.writes()) || (p && a && (a.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)))) return;
    if (Panel.isOpen() || Confirm.isOpen() || QuickAdd.isOpen()) return;
    e.preventDefault();
    press(!p);
  });
  /* From any window of this PC: the watcher, which holds the key there, wrote t3/call.json and brought the city to the
     front, or found it there already (front: then the key closes her too). Taken once; an old one is nobody's any more. */
  const CALL = 't3/call.json', CALL_OLD = 60e3;
  let callAt = 0, callT = 0, seer = null, seen = null;
  async function called() {
    clearTimeout(callT);
    if (!can() || !ClaudeWork.folder()) return;
    let d = null;
    try { d = JSON.parse(await ClaudeWork.read(CALL)); } catch (e) { return; }
    if (!d || d.app !== 'nullovation-city' || d.kind !== 't3-call' || !num(d.at) || d.at <= callAt) return;
    if (Date.now() - d.at < CALL_OLD) {
      if (document.hidden) return;
      if (!document.hasFocus() && Date.now() - d.at < 1500) { callT = setTimeout(called, 1600); return; }      // another window of the city may be the one in front
    }
    callAt = d.at;
    try { await ClaudeWork.remove(CALL); } catch (e) { return; }      // another window took it
    if (Date.now() - d.at < CALL_OLD && !Panel.isOpen() && !Confirm.isOpen()) press(d.front === true);
  }
  /* Seen the moment it is written, where the browser can watch a folder; else as the window comes to the front, or with the
     watcher's next word. */
  async function listen() {
    const dir = ClaudeWork.folder();
    if (!dir || seen === dir || typeof FileSystemObserver !== 'function') return;
    seen = dir;
    try {
      if (seer) seer.disconnect();
      seer = new FileSystemObserver(list => { if (list.some(x => x.type === 'errored')) seen = null; if (list.some(x => (x.relativePathComponents || []).includes('call.json') || (x.relativePathMovedFrom || []).includes('call.json'))) called(); });
      await seer.observe(await dir.getDirectoryHandle('t3'));
    } catch (e) { seer = null; }                             // the slower ways go on
  }
  window.addEventListener('focus', () => called());
  document.addEventListener('visibilitychange', () => { if (!document.hidden) called(); });

  function init() {
    const b = $('#btnSide');
    if (!b) return;
    b.addEventListener('click', () => (isOn ? close() : press(false)));
    new ResizeObserver(fit).observe($('#btnAttack'));
    paint();
  }

  return { ID, home, init, can, isOpen: () => isOn, open, close, esc, show: open, fresh, keep, started, tend, took, owns, has: id => can() && known(id), paint, waiting, called, typed: () => { if (isOn && view) drawChips(view); },
    free: () => isOn && !adding && !listOn && (!view.c || isOwn(view.c)) && !Chat.sideBox.text().trim() && !Chat.sideBox.files(),      // open, with nothing going on in it
    /* for 79-away.js: a row of its own in her list, and the pieces it is drawn with */
    own, putOwn: x => edit(() => { st.own = [...st.own.filter(y => y.id !== x.id && y.k !== x.k), x]; }), editOwn: (id, fn) => edit(() => { const x = own(id); if (x) fn(x); }), owned: k => st.own.filter(x => x.k === k), kit: { btn, did, lead, live, nameOf, openTaskIn, startEl, voiceFor },
    _test: { store: () => JSON.parse(JSON.stringify(st)), handOf, whole: (c, n, pid) => wholeTo(c, c.doc.items.find(i => i.n === n), getProject(pid)), already: t => { const x = already(t); return x ? x.t.text : ''; }, called, chips: () => chips().map(c => [c.b, c.s || '']), adding: () => adding, listing: () => listOn, forget: () => { edit(() => { st = { folder: '', gone: [], own: [], talks: [] }; }); adds = []; undos.clear(); dropped.clear(); left = { key: '', at: 0 }; } } };
})();
