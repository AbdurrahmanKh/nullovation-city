/* ---------- a meeting at the Nullovation Cafe ----------
   His task "The Cafe: Start a meeting", from Leaders' Hangout, Round 2, A1a ("I could pick the leader for the meeting,
   the topic and they will talk about that topic (which can be a feature or some news in real life) and I get to pick the
   model"), and Meetings at the Cafe, Round 1. Meeting, on the cafe's card and in its wheel, or Hold a meeting about this
   in a task's panel, opens the form: what it is about, up to 6 leaders (nobody: Claude brings the ones who fit), and the
   model, the one used last to start with.
   Start sends it as a talk to T3 goes, by a link followed on the click (T3.send): what Claude is told never comes from a
   file in the Claude folder alone. It runs in the cafe's own folder, may read the project's folder and changes nothing
   there (C1), searches the web for news, and sends one cafe-meeting file through the inbox (take). While it writes,
   Claude's spark turns in the mug over the cafe; one that ends with nothing sent is said, with a way to call it again.
   A meeting is a talk of the cafe's (city.cafeTalks, with `meeting` on it), one exchange of 20 lines at most (B2) that
   plays whole, once, when you go for a coffee (B1), before any break; the cafe plays it (46-cafe.js). A strip at the
   map's foot says how far it is, with the line before, Pause, the next line and an x (M1, 6). Over its lines then stands
   what came of it (A1): what they agree on, what they don't, and what they would do next, each with Make it a task (A1a).
   A next step is a whole task (his task "the tasks they suggest are stupid"): a title, a description and the milestone it
   goes into, shown under its building and that milestone. Never one the project has or had: Claude reads its tasks first,
   the archived ones in city/archive.json, the skill's checker turns down one that reads like one of them, and take leaves
   out one by the same title.
   The one Claude writes now, and the model used last, are kept in this browser (nullovation-city:cafeMeeting). */
const Meeting = (() => {
  const KEY = 'nullovation-city:cafeMeeting', MOST = TALK_MAX.who, WAIT_MS = 40 * 60e3;
  const BUBBLE = ['0111110', '1111111', '1010101', '1111111', '0111110', '0011000', '0010000'];
  let QUIET_MS = 30e3;                                          // its turn over, how long before nothing sent counts as nothing
  let st = (() => { try { const r = JSON.parse(localStorage.getItem(KEY)); return r && typeof r === 'object' ? r : {}; } catch (e) { return {}; } })();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* this visit only */ } };
  const blank = () => ({ topic: '', who: [], pid: '', tid: '' });
  let draft = blank(), modelOpen = false;
  const talk = id => DB.city.cafeTalks.find(t => t.id === id && t.meeting) || null;
  const redraw = () => { MapView.invalidate(); MapView.kick(); if (Bubble.openId() === 'cafe') Bubble.refresh(); };

  /* ---------- the form ---------- */
  function agent() {
    const base = Cafe.agent(), a = st.agent || {}, list = T3.AGENTS.filter(x => x.model), efforts = T3.EFFORTS.filter(e => e.id !== 'low');
    const on = list.find(x => x.model === a.model) || list.find(x => x.model === base.model) || list[0];
    return { on, list, efforts, effort: efforts.find(e => e.id === (a.effort || base.effort)) || efforts[0] };
  }
  function pickAgent(patch) { const a = agent(); st.agent = { model: a.on.model, effort: a.effort.id, ...patch }; save(); }
  function agentEl() {
    const a = agent(), shut = back => { modelOpen = false; draw(); const b = back && $('#mtAgent'); if (b) b.focus(); };
    const btn = Bots.button({ model: a.on.model, effort: a.effort.id }, { id: 'mtAgent', open: modelOpen, words: a.on.short + ', ' + a.effort.label, more: 'Click to pick the model and effort Claude writes it on',
      onclick: () => { modelOpen = !modelOpen; draw(); const b = modelOpen && $('.mt-agent .oc-folder-opt.on'); if (b) b.focus({ preventScroll: true }); } });
    const box = h('div', { class: 'mt-agent' }, btn,
      modelOpen ? Bots.float(T3.agentCols({ keys: 'mt-', rows: a.list.map(x => ({ id: x.model, label: x.short, title: x.label })), on: a.on.model, efforts: a.efforts, effort: a.effort.id,
        onModel: model => { pickAgent({ model }); draw(); }, onEffort: effort => { pickAgent({ effort }); shut(true); } }), btn, shut) : null);
    arrowKeys(box, '.oc-folder-opt');
    return box;
  }
  function tile(l) {
    const on = draft.who.includes(l.id), full = !on && draft.who.length >= MOST;
    const b = h('button', { class: 'ld-tile' + (on ? ' on' : ''), type: 'button', 'data-id': l.id, 'data-key': 'mt-l-' + l.id, 'aria-pressed': String(on), disabled: full, title: leaderName(l) + (l.role ? ', ' + l.role : ''),
      onclick: () => { draft.who = on ? draft.who.filter(x => x !== l.id) : draft.who.concat(l.id); draw(); } }, Leaders.face(l, 48), h('span', { class: 'ld-tile-name', dir: 'auto' }, leaderName(l)));
    b.style.setProperty('--ld', l.color);
    return b;
  }
  const taskNow = d => { const p = d.pid ? getProject(d.pid) : null, t = p && p.todos.find(x => x.id === d.tid); return t ? { p, t } : null; };
  function body() {
    const n = draft.who.length, from = taskNow(draft);
    const field = h('textarea', { id: 'mtTopic', class: 'field mt-topic', dir: 'auto', rows: '3', maxlength: String(TALK_MAX.topic), placeholder: 'A feature, an idea, or something in the news',
      oninput: e => { draft.topic = e.target.value; $('#mtStart').disabled = !draft.topic.trim(); } });
    field.value = draft.topic;
    return [h('label', { class: 'mt-h', for: 'mtTopic' }, 'What is it about?'), field,
      from ? h('p', { class: 'mt-small', dir: 'auto' }, 'Claude gets the task\u2019s description too: ' + from.p.name + '.') : null,
      h('p', { class: 'mt-h', id: 'mtWhoH' }, 'Who comes?', h('span', { class: 'mt-small' }, n ? n + ' of ' + MOST : 'Pick up to ' + MOST + ', or nobody and Claude brings the ones who fit')),
      h('div', { class: 'ld-grid mt-who', role: 'group', 'aria-labelledby': 'mtWhoH' }, ...DB.leaders.map(tile)), agentEl(),
      h('div', { class: 'mt-foot' }, h('button', { class: 'btn btn-accent', type: 'button', id: 'mtStart', disabled: !draft.topic.trim(), onclick: start }, 'Start the meeting'),
        h('p', { class: 'mt-small' }, 'Claude writes it in a few minutes. Your city goes on meanwhile.'))].filter(Boolean);
  }
  function draw() {
    const box = $('#mtForm'); if (!box) return;
    const a = document.activeElement, id = a && box.contains(a) ? a.id : '', key = a && a.dataset ? a.dataset.key : '', top = box.scrollTop;
    box.replaceChildren(...body());
    box.scrollTop = top;
    const f = id ? $('#' + id) : key ? box.querySelector('[data-key="' + key + '"]') : null;
    if (f) f.focus({ preventScroll: true });
  }
  /* task: { p, t }, from a task's panel: its title is the topic, and its building's leader is picked */
  function form(task = null) {
    if (!Cafe.built()) return;
    if (writing()) { toast('Claude is still writing your last meeting.'); return; }
    if (task) { const l = leaderOf(task.p); draft = { topic: task.t.text.slice(0, TALK_MAX.topic), who: l ? [l.id] : [], pid: task.p.id, tid: task.t.id }; }
    else if (draft.tid) draft = blank();
    draft.who = draft.who.filter(getLeader);
    if (Bubble.openId() === 'cafe') MapView.deselect();
    modelOpen = false;
    Panel.open('Call a meeting', [h('div', { class: 'mt-form', id: 'mtForm' }, ...body())], 'cr mt-pop');
    const f = $('#mtTopic'); if (f) f.focus();
  }

  /* ---------- what Claude is told ---------- */
  function words(m) {
    const from = taskNow(m), root = Cafe.folder().replace(/[\\/]cafe$/, ''), sep = root.includes('\\') ? '\\' : '/', at = (...a) => [root, ...a].join(sep);
    const who = m.who.map(getLeader).filter(Boolean).map(l => leaderName(l) + (l.role ? ', ' + l.role : ''));
    return ['# Cafe meeting', '', 'I called a meeting at the Nullovation Cafe: write what the leaders say in it, as the nullovation-city skill\'s references/cafe.md says, under A meeting. Read it first.',
      'I am not in this conversation: ask nothing, and send nothing but the meeting.', '',
      '- Its id: ' + m.id, '- What it is about: ' + m.topic.replace(/\s*\n\s*/g, ' '),
      ...(from ? ['- It comes from the task "' + from.t.text + '" of ' + from.p.name + (from.t.description ? ', which says:' : '.'), ...(from.t.description ? ['', Pictures.forClaude(from.t.description).slice(0, 6000), ''] : [])] : []),
      '- Who comes: ' + (who.length ? who.join('; ') + '. Everyone speaks, and nobody else.' : 'you pick 3 to 5 leaders, the ones with something to say on it.'),
      '- What to read: ' + at('city', 'cafe.json') + ' for the leaders and how each talks, and ' + at('city', 'summary.json') + ' for my projects, their tasks and their folders. Tasks I finished a while ago are in ' + at('city', 'archive.json') + ', by project.',
      '- When it is about one of my projects, look in that project\'s folder for what is already built, so they know what they talk about: search for the parts it touches rather than reading long files whole, and change nothing there.',
      '- When it is about news, or a fact that may have changed, search the web first. Every fact they say is true.',
      '- Where it goes: one file in ' + at('inbox') + ', sent with the skill\'s checker: python scripts/check_plan.py --send <the file>.', '',
      'For a skill that says nothing of a meeting, this is all of it:',
      '- At most ' + TALK_MAX.meeting + ' lines in all, each one or two short sentences under 200 characters, each by one leader. Stop earlier once there is no more to say.',
      '- Each speaks in its own voice, from its howItTalks, and each line brings a point: they answer each other, disagree where there is a reason to, and get somewhere. Never a report, and no list read aloud.',
      '- Then what came of it, for me to read: agree, what they agree on; not, what they do not and who says what; next, what they would do next, each a new task for me. At most 4 of each, and an empty list where there is nothing.',
      '- Before you write next, read every task of that project, open and done, with its description: in the summary, and in archive.json the ones finished a while ago. Leave out a step that is one of them in other words, a part of one, or one turned into smaller steps' + (from ? ', the task this meeting comes from first of all' : '') + '. What they say about a task I have goes in agree or not, by its title. One new task, or none, is better than four I know.',
      '- Each next has text, a title that starts with a verb; description, what is wrong now and what I would get, in 1 to 3 plain sentences that make sense to someone who never heard the meeting, with nothing made up; and milestone, the one of that project it fits best, by its exact name in the summary, or empty.',
      '- The file: {"app": "nullovation-city", "kind": "cafe-meeting", "version": 1, "id": "' + m.id + '", "topic": "...", "project": "<the project it is about, by its name in the summary, or empty>", "lines": [{"by": "<a leader\'s name, exactly>", "text": "..."}], "agree": ["..."], "not": ["..."], "next": [{"text": "...", "description": "...", "milestone": "..."}]}. Name it <YYYY-MM-DD-HHMM>-meeting.json. No em dash and no en dash.',
      '- If the checker does not know a cafe-meeting file, or wants each next as a plain sentence, write it into the inbox yourself: first as <name>.part, then rename it to <name>.json.', '',
      'Reply in one short line.'].join('\n');
  }
  async function start() {
    const topic = draft.topic.trim(), no = T3.why() || (!Cafe.folder() ? 'The T3 watcher is not heard from. Open T3, or run the T3 setup again, in Settings, Links' : '');
    if (!topic) return;
    if (no) { toast(no + '.', 'error'); return; }
    const m = { ...draft, topic, id: 'mt' + Date.now().toString(36), at: Date.now(), thread: '' }, a = agent();
    Panel.close();
    st.now = m; save(); redraw();
    const title = 'Cafe meeting: ' + cutWord(topic.replace(/\s+/g, ' '), 56), named = Cafe.namesOf(m.who);
    try { await ClaudeWork.write('cafe/README.txt', 'The Nullovation Cafe\'s own folder: Claude writes what the leaders say from here.\n'); } catch (e) { /* the send says what is wrong */ }
    Cafe.writeContext();
    const sent = await T3.send({ project: null, folder: Cafe.folder(), text: words(m), title, agent: a.on, effort: a.effort, ultracode: false, kind: 'meeting', on: x => {
      if (!st.now || st.now.id !== m.id) return;
      if (x.ok) { st.now.thread = String(x.thread || ''); save(); } else if (!x.late) failed(x.error);
    } });
    if (sent) toast('Called a meeting' + (named ? ': ' + named : '') + '. Claude is writing it.');
  }
  function failed(why) {
    const m = st.now; if (!m) return;
    st.now = null; save(); redraw();
    draft = { topic: m.topic, who: m.who, pid: m.pid, tid: m.tid };
    const again = { label: 'Call it again', run: () => { const d = draft; draft = { ...d, tid: '' }; form(); draft = d; draw(); } };
    toast('Claude did not write your meeting: ' + String(why || 'it ended with nothing sent').replace(/\.$/, '') + '.', 'error', [again]);
  }
  const writing = () => !!st.now && Date.now() - st.now.at < WAIT_MS;
  const writingWords = () => 'Claude is writing your meeting' + (st.now.who.length ? ': ' + Cafe.namesOf(st.now.who) : '') + ' on \u201C' + cutWord(st.now.topic, 60) + '\u201D.';
  /* each word of the watcher's: whether the conversation it is written in is over */
  function fromWatch() {
    const m = st.now; if (!m) return;
    if (Date.now() - m.at >= WAIT_MS) { failed('no word from it in 40 minutes'); return; }
    const w = m.thread ? T3.watchedThread(m.thread) : null;
    if (!w) return;
    const over = T3.T3_STATE[w.status] === 'done' || T3.T3_STATE[w.status] === 'failed';
    if (!over) { delete m.over; return; }
    if (!m.over) { m.over = Date.now(); save(); return; }
    if (Date.now() - m.over > QUIET_MS) { T3.settleThread(m.thread, true, 'the meeting'); failed(); }
  }

  const same = s => String(s || '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  /* What they would do next: a whole task each, a title alone from a skill of before. One the project has by that title, done or not, is none.
     A picture the meeting's own task holds comes back by its full path, and is named as the city keeps it. */
  const nextOf = (raw, p) => (Array.isArray(raw) ? raw : []).map(x => (typeof x === 'string' ? { text: x } : x && typeof x === 'object' ? { text: x.text, description: typeof x.description === 'string' ? Pictures.fromClaude(x.description) : '', milestone: x.milestone } : {}))
    .filter(x => !(p && p.todos.some(t => same(t.text) === same(x.text))));
  /* A meeting from Claude, through the inbox: its speakers found by name, waiting at the cafe from then on. */
  function take(data) {
    const m = st.now && data.id === st.now.id ? st.now : null, byName = new Map(DB.leaders.map(l => [leaderName(l).trim().toLowerCase(), l.id]));
    const lines = (Array.isArray(data.lines) ? data.lines : []).map(l => ({ by: byName.get(String((l && l.by) || '').trim().toLowerCase()) || '', text: l && l.text })).filter(l => l.by);
    const from = m && taskNow(m), about = from ? from.p : DB.projects.find(p => p.name.trim().toLowerCase() === String(data.project || '').trim().toLowerCase());
    const got = readTalks([{ id: 'm' + Date.now().toString(36), at: Date.now(), exchanges: [{ lines }], meeting: { topic: m ? m.topic : data.topic, who: [...new Set(lines.map(l => l.by))], project: about ? about.id : '', task: from ? from.t.id : '',
      came: { agree: data.agree, not: data.not, next: nextOf(data.next, about) } } }]);
    if (!got.length || !got[0].meeting) return false;
    DB.city.cafeTalks = readTalks(DB.city.cafeTalks.concat(got));
    if (m) { if (m.thread) T3.settleThread(m.thread, true, 'the meeting'); st.now = null; save(); draft = blank(); }
    persistNow();
    Cafe.tick(); redraw();
    toast('Your meeting is ready: ' + Cafe.namesOf(got[0].meeting.who) + '.', '', { label: 'Go and listen', run: () => { Panel.close(); if (FullView.isOpen()) FullView.close(); Cafe.coffee(); } });
    return true;
  }

  /* ---------- while they talk: the strip at the map's foot ---------- */
  let strip = null, on = null, ended = '';
  const mark = rows => { const w = rows[0].length, d = rows.map((r, y) => [...r].map((c, x) => (c === '1' ? 'M' + x + ' ' + y + 'h1v1h-1z' : '')).join('')).join(''); return '<svg width="14" height="14" viewBox="0 0 ' + w + ' ' + rows.length + '" shape-rendering="crispEdges" aria-hidden="true"><path fill="currentColor" d="' + d + '"/></svg>'; };
  const PAUSE = mark(['0110110', '0110110', '0110110', '0110110', '0110110', '0110110', '0110110']), PLAY = mark(['0100000', '0111000', '0111110', '0111111', '0111110', '0111000', '0100000']);
  const key = (id, label, html, run, off = false) => h('button', { class: 'icon-btn mt-key', id, type: 'button', 'aria-label': label, title: label, html, disabled: off, onclick: run });
  function playing(t, n, ctl) { on = { t, n, ctl, k: 0, paused: false }; ended = ''; show(); }
  function line(k) { if (on) { on.k = k; on.paused = false; show(); } }
  function over(t) { on = null; ended = t.id; show(); }
  function hide() { on = null; ended = ''; if (strip) strip.hidden = true; }
  function show() {
    if (!strip) { strip = h('div', { id: 'mtStrip', class: 'mt-strip', role: 'group', 'aria-label': 'The meeting' }); $('#mapWrap').append(strip); }
    const had = document.activeElement && strip.contains(document.activeElement) ? document.activeElement.id : '', t = on ? on.t : talk(ended);
    strip.hidden = !t;
    if (!t) return;
    const name = h('b', { dir: 'auto', title: t.meeting.topic }, t.meeting.topic);
    if (!on) strip.replaceChildren(h('div', { class: 'mt-at' }, name, h('span', { class: 'mt-small' }, 'The meeting is over')), h('button', { class: 'btn btn-small btn-accent', type: 'button', id: 'mtCame', onclick: () => { const id = ended; hide(); open(id); } }, 'What came of it'), key('mtX', 'Close', iconSvg('close', 14), hide));
    else {
      const { n, k, ctl, paused } = on;
      strip.replaceChildren(h('div', { class: 'mt-at' }, name, h('span', { class: 'mt-bar', 'aria-hidden': 'true' }, h('i', { style: 'width:' + Math.round(100 * k / n) + '%' }))), h('span', { class: 'mt-n' }, k + ' of ' + n),
        key('mtBack', 'The line before', iconSvg('pgPrev', 16), () => ctl.go(k - 2), k < 2),
        key('mtPause', paused ? 'Go on' : 'Pause', paused ? PLAY : PAUSE, () => { on.paused = !on.paused; if (on.paused) { ctl.hold(); show(); } else ctl.go(k); }),
        key('mtNext', 'The next line', iconSvg('pgNext', 16), () => ctl.go(k)),
        key('mtX', 'End it here: the rest is there to read', iconSvg('close', 14), () => { on.paused = false; ctl.go(n); }));
    }
    const f = had && ($('#' + had, strip) || $('#mtCame', strip)); if (f && !f.disabled) f.focus({ preventScroll: true });
  }

  /* ---------- to read: what came of it, then their lines ---------- */
  /* The task made of a next step, while it is there. */
  const madeOf = x => { const p = x.task ? getProject(x.project) : null, t = p && p.todos.find(y => y.id === x.task); return t ? { p, t } : null; };
  /* The milestone a next step goes into: the one Claude named, else the one of the task the meeting came from, else the
     one at work now. Once it is a task, the one it is in. */
  function homeOf(t, p, x) {
    const made = madeOf(x); if (made) return made.p.milestones.find(m => m.id === made.t.milestoneId) || null;
    const live = liveMilestones(p), from = p.todos.find(y => y.id === t.meeting.task), id = defaultMilestone(p);
    return (x.milestone && live.find(m => same(m.name) === same(x.milestone))) || (from && live.find(m => m.id === from.milestoneId)) || live.find(m => m.id === id) || null;
  }
  function makeTask(t, x) {
    const p = getProject(t.meeting.project);
    if (!p) { Panel.close(); QuickAdd.open({ text: x.text, description: x.description }); return; }        // about no project: the line over the map, to say whose it is
    const ms = homeOf(t, p, x), was = snapProject(p);
    const made = addTaskLine({ p, msId: ms ? ms.id : null, title: x.text, description: x.description, due: '' });
    const keep = task => { const m = talk(t.id), y = m && m.meeting.came.next.find(z => z.text === x.text); if (y) { delete y.task; delete y.project; if (task) { y.task = task; y.project = p.id; } } persistSoon(); drawOpen(); };
    keep(made.id);
    toast('Task added: ' + made.text + '.', '', [{ label: 'Open', run: () => { Panel.close(); FullView.openTask(p.id, made.id); } }, { label: 'Undo', run: () => { restoreProject(p, was); changed(p); keep(''); toast('Took back the task.'); } }], { lead: Leaders.toastLead(p) });
  }
  /* The next steps as the tasks Claude adds are shown (Milestone of an Added Task, Round 1): each milestone once, over its
     own, and over them all, here where no building is open, the building they go to. Each opens on a press. */
  function nextEls(t, row) {
    const p = getProject(t.meeting.project), next = t.meeting.came.next;
    if (!p) return [h('ul', null, ...next.map(row))];
    const inMs = new Map([[null, []]]);
    for (const x of next) { const m = homeOf(t, p, x); if (!inMs.has(m)) inMs.set(m, []); inMs.get(m).push(x); }
    const head = (cls, icon, name, title, run) => h('button', { class: 'lc-att-ms ' + cls, type: 'button', title, onclick: () => { Panel.close(); run(); } }, icon, h('span', { dir: 'auto' }, name));
    return [head('mt-home', null, p.name, 'Open this building', () => FullView.open(p.id)),
      ...[...inMs].filter(([, xs]) => xs.length).flatMap(([m, xs]) => [m ? head('', h('span', { class: 'ms-flag', 'aria-hidden': 'true', html: iconSvg('flag', 12) }), m.name, 'Open this milestone', () => FullView.openMilestone(p.id, m.id)) : null, h('ul', null, ...xs.map(row))]).filter(Boolean)];
  }
  function cameEl(t) {
    const c = t.meeting.came;
    const part = (head, items) => (items.length ? [h('h4', null, head), h('ul', null, ...items.map(x => h('li', null, h('span', { dir: 'auto' }, x))))] : []);
    const btn = x => {
      const there = madeOf(x), k = String(c.next.indexOf(x));
      return there ? h('button', { class: 'btn btn-small btn-quiet mt-task', type: 'button', 'data-k': k, onclick: () => { Panel.close(); FullView.openTask(there.p.id, x.task); } }, 'Open the task') : h('button', { class: 'btn btn-small mt-task', type: 'button', 'data-k': k, onclick: () => makeTask(t, x) }, 'Make it a task');
    };
    const row = x => h('li', null, h('div', { class: 'mt-next' }, h('span', { dir: 'auto' }, x.text), x.description ? h('p', { dir: 'auto' }, Pictures.without(x.description)) : null), btn(x));
    const kids = [...part('They agree', c.agree), ...part('They don\u2019t agree', c.not), ...(c.next.length ? [h('h4', null, 'What they would do next'), ...nextEls(t, row)] : [])];
    return kids.length ? h('section', { class: 'mt-came' }, h('h3', null, 'What came of it'), ...kids) : null;
  }
  /* on a page of Conversations the day is between its arrows already */
  function el(t, paged = false) {
    const m = t.meeting, who = m.who.map(getLeader).filter(Boolean);
    const head = [paged ? h('p', { class: 'cafe-asked' }, 'A meeting you called') : h('h3', { class: 'cafe-day' }, Cafe.dayWords(t.at), h('span', null, 'a meeting you called')), h('p', { class: 'mt-topic-said', dir: 'auto' }, m.topic), h('span', { class: 'mt-faces' }, ...who.map(l => { const f = Leaders.face(l, 28); f.title = leaderName(l); return f; }))];
    if (!t.heard) return h('section', { class: 'cafe-talk', 'data-id': t.id }, ...head, h('p', { class: 'cafe-more mt-wait' }, 'They are waiting for you. Go for a coffee to hear it, or ', h('button', { class: 'linkish', type: 'button', onclick: () => { Cafe.heardIt(t.id); Cafe.tick(); redraw(); open(t.id); } }, 'read it instead'), '.'));
    return h('section', { class: 'cafe-talk', 'data-id': t.id }, ...head, cameEl(t), h('div', { class: 'cafe-ex' }, ...t.exchanges[0].lines.map(l => { const w = getLeader(l.by);
      return h('p', { class: 'cafe-line' }, w ? Leaders.face(w, 22) : h('span', { class: 'cafe-noface' }), h('span', { class: 'cafe-said', dir: 'auto' }, h('b', { class: 'cafe-who', style: w ? 'color:' + w.color : null }, w ? leaderName(w) : 'Someone who left'), ' ', l.text)); })));
  }
  function open(id) { const t = talk(id); if (t) Panel.open('The meeting', [h('div', { class: 'cafe-panel mt-read' }, el(t))], 'cr cafe-pop'); }
  /* drawn again where it stands, in its own panel or among Conversations */
  function drawOpen() { for (const s of $$('.cafe-talk')) { const t = talk(s.dataset.id); if (!t) continue; const a = document.activeElement, had = a && s.contains(a), k = had && a.dataset.k, n = el(t, !!s.closest('.cafe-page')); s.replaceWith(n); if (had) { const b = $('.mt-task[data-k="' + k + '"]', n) || $('.mt-task', n); if (b) b.focus({ preventScroll: true }); } } }

  /* Hold a meeting about this, in a task's panel (E1) */
  const taskButton = (p, t) => (Cafe.built() && isOpenTask(t) ? h('button', { id: 'pvTaskMeet', class: 'btn btn-small btn-plain', type: 'button', title: 'Call leaders to the Nullovation Cafe to talk about it', onclick: () => form({ p, t }) }, iconEl('leader', 14), 'Hold a meeting about this') : null);

  return { BUBBLE, form, take, writing, writingWords, fromWatch, playing, line, over, hide, el, open, taskButton, words,
    _test: { now: () => st.now, quiet: ms => { QUIET_MS = ms; } } };
})();
