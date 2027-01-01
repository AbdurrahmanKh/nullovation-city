/* Leaders (0.1.51): the city's characters who run its buildings, designed over two rounds on 5 October 2026 and set up
   in Leaders, 20 October 2026. For now a leader holds a name, a role, a signature color and a portrait (L2); talking
   comes later. One leader per building, and one leader can run several. The leaders live in the side bar's Leaders
   section, are picked from a building's more menu or its project view, and show in the wheel's middle, the leader card
   in the project view and the status card (L1). Claude's copies and the city summary name them (L3). A portrait sits in
   the art store under 'leader:' and the leader's id, and travels inline in backups and the data file. Since 0.1.82 a
   leader may carry a voice, picked in its editor. */
const LEADER_COLORS = ['#F29A74', '#F08BB4', '#D9536B', '#F2C75C', '#E8DCC4', '#7FD6B5', '#6FAE5C', '#3FA79E', '#8FD0F7', '#5A6FA8', '#B9A3E3', '#8E5A9E'];
const LEADER_MAX = { name: 60, role: 60 };
const leaderColor = seed => LEADER_COLORS[hashStr(String(seed)) % LEADER_COLORS.length];
const portraitKey = id => 'leader:' + id;

function blankLeader(o = {}) {
  const id = o.id || uid('ld');
  return Object.assign({ name: '', role: '', color: leaderColor(id), portrait: false, createdAt: Date.now() }, o, { id });
}
/* Makes loaded or imported leaders safe to use, as sanitizeProjects does for projects. A position has one leader: held
   twice, as two merged copies of a city might, the first keeps it (0.2.15). */
/* How it talks: a few lines on a leader, in the leader's editor, which Claude reads when it writes what the leaders say
   at the cafe. Its lines are kept as written. */
const TALKS_MAX = 700;
const readTalksLike = v => (typeof v === 'string' ? v.replace(/\r\n?/g, '\n').replace(/[ \t]+\n/g, '\n').trim().slice(0, TALKS_MAX) : '');
/* The mark in the middle of a leader's stamp, which the one who holds Reviews puts on a review (The Leader of Reviews,
   Round 1, B2), picked in its editor. Each is 11 by 11 pixels, as drawn in the mock. None picked, it is the lens, the
   first; with nobody holding Reviews the stamp has the magnifier, the last. */
const STAMP_MARKS = [
  { id: 'lens', name: 'Lens', rows: ['...#####...', '..#######..', '.###...###.', '####...####', '####...####', '#####.#####', '#####.#####', '####...####', '.###...###.', '..#######..', '...#####...'] },
  { id: 'feather', name: 'Feather', rows: ['........###', '.....#####.', '....####.#.', '...###.###.', '..###.####.', '..##.####..', '.##.####...', '.#.####....', '..####.....', '.#.........', '#..........'] },
  { id: 'bell', name: 'Bell', rows: ['.....#.....', '....###....', '...#####...', '..##.####..', '..#.#####..', '..#.#####..', '..#######..', '.#########.', '###########', '....###....', '.....#.....'] },
  { id: 'letter', name: 'Letter', rows: ['...........', '###########', '##.......##', '#.#.....#.#', '#..#...#..#', '#...#.#...#', '#....#....#', '#.........#', '#.........#', '###########', '...........'] },
  { id: 'glass', name: 'Magnifier', rows: ['..####.....', '.#....#....', '#..#...#...', '#.#....#...', '#......#...', '#......#...', '.#....#....', '..####.#...', '......###..', '.......###.', '........##.'] },
];
const markOf = l => STAMP_MARKS.find(m => m.id === (l ? l.mark || 'lens' : 'glass'));
function sanitizeLeaders(raw) {
  const out = [], seen = new Set(), held = new Set();
  const s = (v, n) => (typeof v === 'string' ? v : '').replace(/\s+/g, ' ').trim().slice(0, n);
  for (const r of Array.isArray(raw) ? raw : []) {
    if (!r || typeof r !== 'object') continue;
    let id = typeof r.id === 'string' && r.id ? r.id.slice(0, 60) : uid('ld');
    if (seen.has(id)) id = uid('ld');
    seen.add(id);
    const voice = sanitizeVoice(r.voice);
    const positions = POSITION_IDS.filter(p => Array.isArray(r.positions) && r.positions.includes(p) && !held.has(p));
    positions.forEach(p => held.add(p));
    out.push({ id, name: s(r.name, LEADER_MAX.name) || 'Leader', role: s(r.role, LEADER_MAX.role),
      color: /^#[0-9a-f]{6}$/i.test(r.color || '') ? r.color.toUpperCase() : leaderColor(id), portrait: !!r.portrait,
      createdAt: typeof r.createdAt === 'number' ? r.createdAt : Date.now(), ...(voice ? { voice } : {}),
      ...(positions.length ? { positions } : {}), ...(SHIPS[r.ships] ? { ships: r.ships } : {}),
      ...(readTalksLike(r.talks) ? { talks: readTalksLike(r.talks) } : {}), ...(STAMP_MARKS.some(m => m.id === r.mark) ? { mark: r.mark } : {}) });
  }
  return out;
}
/* A leader's voice (0.1.82, Character voices): the settings it talks with, set in its editor, the pick it started
   from, and the pitch moved from it; none, and it talks in its own voice, from its id. Since 0.2.4 (Leader Voice UX,
   Round 2, O2) a voice with no pick is plain settings: from is one of the male and female picks or null, so a voice that
   started from Its own, Gus, Proxima or Quill keeps its sound exactly, with no pick. Read with care, as every number is
   kept in its slider's range. */
const VOICE_KEYS = ['tone', 'range', 'speed', 'every', 'len', 'wobble', 'robot', 'radio'];   // what a preset sets, with its note
function sanitizeVoice(v) {
  if (!v || typeof v !== 'object') return null;
  const n = (x, lo, hi, d) => (typeof x === 'number' && isFinite(x) ? Math.min(hi, Math.max(lo, x)) : d);
  return { from: typeof v.from === 'string' && /^[mf]-[a-z]{2,12}$/.test(v.from) ? v.from : null, pitch: Math.round(n(v.pitch, -12, 12, 0)),
    base: n(v.base, 40, 1500, 196), tone: n(v.tone, 0, 1, 0.55), range: Math.round(n(v.range, 0, 8, 4)), speed: n(v.speed, 0.6, 1.6, 1),
    every: Math.round(n(v.every, 1, 4, 2)), len: n(v.len, 0.03, 0.1, 0.055), wobble: n(v.wobble, 0, 1, 0), robot: !!v.robot, radio: !!v.radio,
    gain: n(v.gain, 0.2, 5, 1) };
}
const getLeader = id => (id && Array.isArray(DB.leaders) ? DB.leaders.find(l => l.id === id) : null) || null;
const leaderOf = p => (p ? getLeader(p.leader) : null);
const leaderProjects = l => DB.projects.filter(p => p.leader === l.id);
const leaderName = l => (l && l.name.trim()) || 'Leader';
/* A building whose leader is no longer in the city is left without one. */
function tidyLeaders() {
  if (!Array.isArray(DB.leaders)) DB.leaders = [];
  const ids = new Set(DB.leaders.map(l => l.id));
  for (const p of DB.projects) if (p.leader && !ids.has(p.leader)) p.leader = '';
}
/* One line for Claude: who leads the building, and as what (L3). Nothing when it has no leader. */
function leaderLine(p) {
  const l = leaderOf(p);
  return l ? 'Leader: ' + leaderName(l) + (l.role ? ', ' + l.role : '') : null;
}
/* Picking a building's leader is not work, like a pin: Updated stays, and nothing goes in Activity. */
function setLeader(p, id) {
  p.leader = getLeader(id) ? id : '';
}
/* ---------- the leaders' lines (0.1.58) ---------- */
/* One shared set for every leader, and for whoever brings the news of a building with no leader, approved
   word for word in Leader UX, Round 4 (L1 to L3): one line per moment, until each leader gets lines of its own with the
   personality update. A line speaks for its building as "we" and never names it, since the bubble or the card round it
   shows the leader and the building. The moments that open by themselves, that wait with their leader, and that are
   not news are in Leader UX, M1; the greeting and the working line are not news, and show on the cards only. */
const LEADER_LINES = {
  behind: 'We slipped behind our pace. {task} puts us back on track.',          // its bubble turns yellow
  behind_more: "We're falling further behind. {task} pulls us back.",           // red, under One task per N days
  behind_day: 'Nothing finished here for a day. {task} gets us moving.',        // red, under Work until finished
  due: '{task} is due today.',
  due_many: '{n} tasks are due today. First up: {task}.',
  one_left: '{milestone} is one task from done: {task}. Finish it and we throw a street party.',
  added: 'Claude added {what}.',
  round: 'Claude attached a wizard round with {size} to {task}: {round}.',   // {size}: "4 questions", "17 cards" (0.2.16)
  waiting: 'Claude is waiting for you on {task}.',
  answered: 'You answered Claude on {task}.',                                    // answered, until Claude moves on (UX inspection, F16.3)
  /* City as My Terminal (0.1.91), written at the build: an approval (L3, his i6 answer "take you to t3"), a message
     from the city taken (L3, card only), and a send held while T3 is closed (L3, its bubble carrying Open T3) */
  waiting_ok: 'Claude needs your OK on {task}.',
  took: 'Claude took your message on {task}. Started {ago}.',                    // the status card only
  t3closed: 'T3 is closed, so {task} waits to be sent.',
  asks: 'Claude wants your OK first: {change}.',
  failed: 'Claude stopped on an error while working on {task}.',
  finished: 'Claude handed {task} back to you.',                             // whether it is done is yours to say (0.1.69)
  answers: 'Your answers are in for {round}: {n} of {total}.',
  review: '{what}',                                                             // what the leader of reviews read, after each wave (Extra Review, Round 2, part 6)
  /* an attack a building's leader made by itself, Take it from here (The One-Click Attack, Round 2, part 6): its branch came
     back to try, or with nothing on it, or it found nothing it can finish */
  back: "We're back. {what}",
  back_none: "We're back. {what}",
  nothing: 'I read them all, and nothing starts. {why}',
  week: 'Last week we finished {n} tasks. Next up: {task}.',
  week_quiet: 'Quiet week: nothing finished. {task} is a good start.',
  working: 'Claude is working on {task}. Started {ago}.',                       // the status card only
  /* a talk, a question sent from the leader card with no task (Talk Without a Task, Round 2, M1, rows 3 and 4: "Build
     as drawn"): its question whole, in place of the thread's title */
  talk_working: 'Claude is thinking about your question, {ask}. Started {ago}.',
  talk_finished: 'Claude answered your question, {ask}.',
  /* the leader card only: where the building stands, then its next task (General UX, Round 1, P3: "where it stands
     should be said by the leader"); written at 0.1.86 from the approved "We finished one today, 12 to go. Next up:" */
  greet_done: 'We finished {count} today, {togo}. Next up: {task}.',          // a task ticked today
  greet_on: "We're on pace, {togo}. Next up: {task}.",                        // One task per N days, on its pace
  greet_behind: 'We slipped behind our pace, {togo}. Next up: {task}.',       // yellow, under One task per N days
  greet_behind_more: "We're falling further behind, {togo}. Next up: {task}.", // red, under One task per N days
  greet_day: 'Nothing finished here for a day, {togo}. Next up: {task}.',     // red, under Work until finished
  greet: '{togo}. Next up: {task}.',                                          // no system, or away, and nothing ticked today
  greet_empty: 'Nothing open here yet. Add the next task.',
};
/* The card's lines (0.1.96, One Leader Card, Round 1, W1, word for word as approved): with the task on the card's own
   line, the words say "this task" in place of its title. A line with no task to show keeps its title in the words. */
const CARD_LINES = {
  behind: 'We slipped behind our pace. This task puts us back on track.',
  behind_more: "We're falling further behind. This task pulls us back.",
  behind_day: 'Nothing finished here for a day. This task gets us moving.',
  due: 'This task is due today.',
  due_many: '{n} tasks are due today. This one is first up.',
  one_left: '{milestone} is one task from done: this one. Finish it and we throw a street party.',
  round: 'Claude attached a wizard round with {size} to this task: {round}.',
  waiting: 'Claude is waiting for you on this task.',
  answered: 'You answered Claude on this task.',
  waiting_ok: 'Claude needs your OK on this task.',
  took: 'Claude took your message on this task. Started {ago}.',
  t3closed: 'T3 is closed, so your message for this task waits to be sent.',
  failed: 'Claude stopped on an error while working on this task.',
  finished: 'Claude handed this task back to you.',
  working: 'Claude is working on this task. Started {ago}.',
  week: 'Last week we finished {n} tasks. This one is next.',
  week_quiet: 'Quiet week: nothing finished. This task is a good start.',
  greet_done: 'We finished {count} today, {togo}. This one is next.',
  greet_on: "We're on pace, {togo}. This one is next.",
  greet_behind: 'We slipped behind our pace, {togo}. This one is next.',
  greet_behind_more: "We're falling further behind, {togo}. This one is next.",
  greet_day: 'Nothing finished here for a day, {togo}. This one is next.',
  greet: '{togo}. This one is next.',
};
/* How a line of n letters is said (1.0.16, Speaker Pace, Round 1, his note on P1: "it plays as one pace unless it exceeds
   3 seconds, then we make the words go faster(but not the sound)"): a letter every 26 ms at the voice's own speed, words
   and voice together. A line that would take more than 3 seconds lands its words in 3, while the voice keeps its pace and
   stops when they are in, having said only the start. Until 1.0.15 every line had 1.8 seconds, so past 69 letters both
   sped up, Proxima's weekly report 2.6 times. every: ms a letter shown; step: ms a letter said; said(k): how many
   letters the voice says while the last k show. */
const LINE_MS = 26, LINE_MAX_MS = 3000;
function linePace(n, speed = 1, ms = LINE_MS) {
  const step = ms / speed, every = Math.min(step, LINE_MAX_MS / Math.max(1, n));
  return { every, step, said: k => Math.round(k * every / step) };
}
/* ---------- the City Council (0.2.15, Gus and Proxima as Leaders, Rounds 1 to 3) ---------- */
/* His words: "Proxima and Gus are not exceptions, they are just leaders with unique positions." A position is a job that
   is no building's, held by one leader and given out in the City Council, from the Leaders panel (Round 2, K1, his note;
   Round 3, K1). A leader may hold several and lead buildings too (Round 1, A1; Round 2, H1). Whoever holds a position
   says its lines ("anyone in the position can say what they say", Round 1, D1a). Empty, it goes unsaid, but for wizard
   rounds, which each building's leader then says (Round 2, W1), the buildings with no leader, whose news the Worker
   brings (Round 3, N1), and the reviews, which each building's leader then does (Extra Review, Round 2, part 3). Until 0.2.14 Gus and Proxima were the city's own characters, outside the leaders, and Quill was
   found by his name. */
const POSITIONS = [
  { id: 'garbage', name: 'The garbage', what: 'The word on the garbage, for every building.', empty: 'No one holds it: the garbage goes unsaid.',
    gone: 'The garbage goes unsaid.' },
  { id: 'reports', name: 'The reports', what: 'The daily, weekly and monthly reports, and the street parties.', empty: 'No one holds it: the reports go unsaid.',
    gone: 'The reports go unsaid.' },
  { id: 'rounds', name: 'Wizard rounds', what: 'A round Claude attached, and your answers coming in.', empty: 'No one holds it: each building\'s leader says its rounds.',
    gone: 'Each building\'s leader says its wizard rounds.' },
  { id: 'noleader', name: 'Buildings with no leader', what: 'Their news.', empty: 'No one holds it: the Worker says their news.',
    gone: 'The Worker brings the news of the buildings with no leader.' },
  { id: 'secretary', name: 'Your secretary', words: "the secretary's desk", what: 'Your side panel: what you tell it, and what you missed.', empty: 'No one holds it: the side panel stays closed.',
    gone: 'The side panel stays closed.' },
  { id: 'reviews', name: 'Reviews', what: 'Extra review: reads and tries what Claude finished.', empty: 'No one holds it: each building\'s leader does its reviews.',
    gone: 'Each building\'s leader does its reviews.' },
];
const POSITION_IDS = POSITIONS.map(x => x.id);
const positionOf = id => POSITIONS.find(x => x.id === id) || null;
const holderOf = pos => (Array.isArray(DB.leaders) ? DB.leaders.find(l => Array.isArray(l.positions) && l.positions.includes(pos)) : null) || null;
const positionsOf = l => (l && Array.isArray(l.positions) ? POSITION_IDS.filter(id => l.positions.includes(id)) : []);
/* Gives a position to a leader, taking it from the one who held it, as Leads moves a building; no leader empties it. */
function setHolder(pos, id) {
  for (const l of DB.leaders) if (Array.isArray(l.positions) && l.positions.includes(pos)) { l.positions = l.positions.filter(x => x !== pos); if (!l.positions.length) delete l.positions; }
  const l = getLeader(id);
  if (l) l.positions = POSITION_IDS.filter(x => x === pos || (l.positions || []).includes(x));
}
/* A position's name inside a sentence: "the garbage", "wizard rounds", "the secretary's desk". */
const positionWords = id => { const { name: n, words } = positionOf(id); return words || n.charAt(0).toLowerCase() + n.slice(1); };
/* What a leader holds, for its tooltip (Round 2, K1, 5): "Holds the garbage." or "Holds the reports and buildings with no
   leader."; nothing when it holds none. */
function holdsLine(l) {
  const ws = positionsOf(l).map(positionWords);
  if (!ws.length) return '';
  return 'Holds ' + (ws.length > 1 ? ws.slice(0, -1).join(', ') + ' and ' + ws[ws.length - 1] : ws[0]) + '.';
}
/* The three that ship with the city, each a leader like the others, with its position, its own portrait and its own
   voice, all changeable (Round 1, E1). Seated once in every city (city.council), after the leaders already there (Round
   1, P1); a leader named Quill is him, and takes his position (A2). One deleted does not come back (D1a). */
const SHIPS = {
  gus: { name: 'Gus Grimsby', role: 'Garbage Man', color: '#F29A74', positions: ['garbage'] },
  proxima: { name: 'Proxima Pace', role: 'Productivity Inspector', color: '#8FD0F7', positions: ['reports', 'noleader', 'secretary'] },
  quill: { name: 'Quill', role: 'The Pocket Wizard', color: '#8E5A9E', positions: ['rounds'] },
};
/* The Worker (Round 3, N1, his words: "The card shows normally with a sellouite of a leader. it says worker. the leader
   is just a face, but the cards and the reports will work normally"): brings the news of the buildings with no leader
   while no one holds that position. A face, not a leader: no editor, and not in the Leaders panel. */
const WORKER = { id: 'worker', name: 'Worker', role: 'No leader assigned', color: '#A39BBD', portrait: false };
/* Wizard rounds' moments: said by whoever holds the position, else by the building's own leader (W1). */
const ROUND_MOMENTS = new Set(['round', 'answers']);
const LEADER_TITLE_MAX = 60;                                 // a task's title in a line is cut short past this, as Gus cuts his
const lineTitle = s => (s.length > LEADER_TITLE_MAX ? s.slice(0, LEADER_TITLE_MAX - 1).trimEnd() + '\u2026' : s);
/* A moment's line with its blanks filled: {task} cut short past 60 characters, "{n} tasks" in the singular for one,
   a blank with nothing for it left as it is, and the line's first letter a capital, since a task's title may start it. */
function leaderSay(moment, v = {}, card = false) {
  return leaderParts(moment, v, card).map(x => x.text).join('');
}
/* The same line in parts (0.1.60): plain words, and each blank filled, with its name and its whole value, so a task in
   it can be shown as a link. */
function leaderParts(moment, v = {}, card = false) {
  /* an approval says so (0.1.91); a working line from the city's own message says it was taken; on the card, with the
     task on its own line, "this task" (0.1.96) */
  const key = moment === 'waiting' && v.wait === 'approval' && !v.asking ? 'waiting_ok' : moment === 'working' && v.took ? 'took'
    : v.talk && (moment === 'working' || moment === 'finished') ? 'talk_' + moment : moment;
  let text = (card && CARD_LINES[key]) || LEADER_LINES[key];
  if (!text) return [];
  /* a round whose questions the city no longer has says no count rather than its blank (0.2.16) */
  if (key === 'round' && v.size == null) text = text.replace(' with {size}', '');
  const out = [], re = /\{n\} tasks|\{(\w+)\}/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push({ text: text.slice(last, m.index) });
    if (!m[1]) out.push(v.n == null ? { text: m[0] } : { text: plural(v.n, 'task', 'tasks'), blank: 'n' });
    else if (v[m[1]] == null) out.push({ text: m[0] });
    else { const full = String(v[m[1]]); out.push({ text: m[1] === 'task' ? lineTitle(full) : full, blank: m[1], full }); }
    last = re.lastIndex;
  }
  if (last < text.length) out.push({ text: text.slice(last) });
  out[0] = { ...out[0], text: out[0].text.charAt(0).toUpperCase() + out[0].text.slice(1) };
  return out;
}
/* The greeting on the leader card, when its building has no news waiting: the next task, pinned or the current
   milestone's first open one, else that nothing is open. */
function leaderGreeting(p, now = Date.now(), card = false) {
  const g = leaderGreetingOf(p, now);
  return leaderSay(g.moment, g.v, card);
}
function leaderGreetingOf(p, now = Date.now()) {
  const t = nextTask(p);
  if (!t) return { moment: 'greet_empty', v: {} };
  const open = openTasks(p, now), today = ymd(now);
  const late = open.filter(x => { const d = dueInfo(x, now); return d && d.diff < 0; }).length;
  const togo = open.length + ' to go' + (late ? ', ' + late + ' of them overdue' : '');
  const count = typeof taskTicks === 'function' ? taskTicks([p], now).filter(e => e.day === today).length : 0;
  const u = urgencyOf(p, now), sys = (p.urgency || {}).system;
  const moment = count ? 'greet_done'
    : sys === 'pace' && !systemQuiet(p, now) ? (u.system === 'red' ? 'greet_behind_more' : u.system === 'yellow' ? 'greet_behind' : 'greet_on')
    : sys === 'finish' && u.system === 'red' ? 'greet_day' : 'greet';
  return { moment, v: { task: t.text, togo, count: countWord(count) } };
}
/* A small count in words, as the leader says it: one to nine, then the number. */
const countWord = n => ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'][n] || String(n);

/* A signature color, darker or lighter: f below 0 mixes in black, above 0 white. */
function shadeHex(hex, f) {
  const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255];
  const m = c.map(x => Math.round(f < 0 ? x * (1 + f) : x + (255 - x) * f));
  return '#' + m.map(x => x.toString(16).padStart(2, '0')).join('').toUpperCase();
}
