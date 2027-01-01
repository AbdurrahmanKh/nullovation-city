const BUBBLE_TODOS = 3;        // open todos shown in the bubble
const DUE_SOON_DAYS = 3;       // todos due this soon (or overdue) jump to the top of the bubble
const LINK_ICONS = ['doc', 'code', 'github', 'claude', 'chat', 'folder', 'web'];
const MAX_SHORTCUTS = 8;       // a building's shortcut wheel holds at most this many links
/* A link's icon, guessed from its address. */
function guessIcon(url) {
  if (winPathOf(url)) return 'folder';
  const u = String(url || '').toLowerCase().trim();
  if (/^claude:|claude\.ai|claude\.com/.test(u)) return 'claude';
  if (/github\.com|github\.io|^git@github/.test(u)) return 'github';
  if (/notion\.so|docs\.google|confluence|\.pdf|\.docx?\b/.test(u)) return 'doc';
  if (/gitlab|bitbucket|localhost|codepen|replit/.test(u)) return 'code';
  if (/slack|chatgpt|discord|teams\.microsoft|whatsapp|t\.me/.test(u)) return 'chat';
  if (/drive\.google|dropbox|onedrive|^file:/.test(u)) return 'folder';
  return 'web';
}
/* A short name for a link without a label, read from its address alone, since the tool works offline: a GitHub
   repository's name, a folder's or file's own name, Claude, an app's name, or the site's name. Empty when none fits. */
function suggestLabel(url) {
  const s = String(url || '').trim();
  if (!s) return '';
  const win = winPathOf(s);
  if (win) { const parts = win.split('\\').filter(Boolean); return parts.length ? parts[parts.length - 1] : win; }
  if (/^mailto:/i.test(s)) return s.slice(7).split('?')[0];
  if (/^claude:/i.test(s)) return 'Claude';
  let u;
  try { u = new URL(/^[a-z][a-z0-9+.-]*:(?!\d)/i.test(s) ? s : 'https://' + s); } catch (e) { return ''; }      // localhost:3000 is a host
  if (!/^https?:$/.test(u.protocol)) { const app = u.protocol.slice(0, -1); return app.charAt(0).toUpperCase() + app.slice(1); }   // slack:, notion: ...
  const host = u.host.replace(/^www\./, '');
  const path = u.pathname.split('/').filter(Boolean).map(x => { try { return decodeURIComponent(x); } catch (e) { return x; } });
  if (host === 'github.com') return path[1] ? path[1] + (/^(issues|pull)$/.test(path[2]) && path[3] ? ' #' + path[3] : '') : path[0] || 'GitHub';
  if (host.endsWith('.github.io')) return path[0] || host;
  if (host === 'claude.ai' || host === 'claude.com') return path[0] === 'project' ? 'Claude project' : path[0] === 'chat' ? 'Claude chat' : 'Claude';
  return host;
}
/* One key per address, so the same place written two ways counts as one: case and trailing slashes aside for a
   folder, and www, http or https, and a trailing slash aside for a web page. */
function addressKey(url) {
  const s = String(url || '').trim();
  if (!s) return '';
  const win = winPathOf(s);
  if (win) return 'path:' + win.replace(/\\+$/, '').toLowerCase();
  const safe = safeUrl(s);
  if (!safe) return s.toLowerCase();
  try {
    const u = new URL(safe);
    if (/^https?:$/.test(u.protocol)) return 'web:' + u.host.replace(/^www\./, '') + u.pathname.replace(/\/+$/, '') + u.search + u.hash;
  } catch (e) { /* kept as written */ }
  return safe.replace(/\/+$/, '');
}
/* A building's shortcuts: the links marked for its wheel that can be opened, in the links' order. Only the first
   MAX_SHORTCUTS show; more are allowed, with a warning where links are edited. */
const shortcutLinks = p => p.links.filter(l => l.shortcut !== false && safeUrl(l.url));

/* The map: NU by NV plots, each S x S tiles, GAP tiles of bare ground between. NU runs along u (down to the right on
   screen), NV along v (down to the left); each runs from MIN_N to MAX_N. OU and OV place the grid in the whole city:
   plot (u, v) is the city's plot (u + OU, v + OV). Everything dealt by place (parks, street details, props) is dealt
   by the city's plot, so it stays with its buildings when a line or a ring is added or taken off. */
const WORLD = { NU: 5, NV: 5, OU: 0, OV: 0, S: 4, GAP: 2, MARGIN: 2, TW: 32, TH: 16, MIN_N: 5, MAX_N: 11 };
WORLD.PITCH = WORLD.S + WORLD.GAP;
const spanTiles = n => WORLD.MARGIN * 2 + n * WORLD.S + (n - 1) * WORLD.GAP;
function setWorld(w) {
  WORLD.NU = w.nu; WORLD.NV = w.nv; WORLD.OU = w.ou; WORLD.OV = w.ov;
  WORLD.TI = spanTiles(w.nu); WORLD.TJ = spanTiles(w.nv);
}
const worldState = () => ({ nu: WORLD.NU, nv: WORLD.NV, ou: WORLD.OU, ov: WORLD.OV });
setWorld({ nu: 5, nv: 5, ou: 0, ov: 0 });

/* The city's settings: what the city is like, so they travel with it in the data file and every backup. How this
   computer shows the city (the bar's buttons, motion, the postcard, folder links) stays in this browser instead.
   parks holds the kinds picked in Edit City, by the city's plot; it is the city's layout, so no reset touches it. */
const CITY_DEFAULTS = {
  crowd: 'medium', cars: true, buses: true, drones: true, airship: true, cyclists: true, walkers: true, street: 1, walk: 1,
  props: true, busstop: true, vending: true, billboard: true, bin: true, amount: 1, deal: 0,
  night: '19:00', day: '06:30', rest: [], away: '',
};
const AMOUNTS = { min: 0.25, max: 2, step: 0.25 };   // the sliders: a quarter to twice today's counts
/* Take it from here (75-oneclick.js): the most tasks a building's leader takes by itself, six until you change it (The
   One-Click Attack, Round 2, R1, his note: "Allow me to increase that number in settings"), and what an attack starts at most. */
const ONE_MOST = { min: 1, max: 20, def: 6 };
function sanitizeCity(raw, crowdFallback = null) {
  const r = raw && typeof raw === 'object' ? raw : {}, out = {};
  const CROWDS = ['none', 'small', 'medium', 'large'];
  for (const [k, d] of Object.entries(CITY_DEFAULTS)) {           // in the defaults' order, so files read alike
    const v = r[k];
    if (k === 'crowd') out[k] = CROWDS.includes(v) ? v : CROWDS.includes(crowdFallback) ? crowdFallback : d;
    else if (typeof d === 'boolean') out[k] = typeof v === 'boolean' ? v : d;
    else if (k === 'deal') out[k] = Number.isInteger(v) && v >= 0 ? v : d;
    else if (typeof d === 'number') out[k] = typeof v === 'number' && isFinite(v) ? clamp(Math.round(v / AMOUNTS.step) * AMOUNTS.step, AMOUNTS.min, AMOUNTS.max) : d;
    else if (k === 'night' || k === 'day') out[k] = typeof v === 'string' && /^([01]\d|2[0-3]):[0-5]\d$/.test(v) ? v : d;
    else if (k === 'rest') out[k] = Array.isArray(v) ? [...new Set(v.filter(x => Number.isInteger(x) && x >= 0 && x <= 6))].sort() : [];
    else if (k === 'away') out[k] = parseYmd(v) != null ? v : '';
  }
  out.awaySpans = Array.isArray(r.awaySpans) ? r.awaySpans.filter(x => Array.isArray(x) && x.length === 2 && x.every(d => parseYmd(d) != null) && x[0] < x[1]).slice(-12).map(x => [x[0], x[1]]) : [];
  /* the least Claude may pick when it analyzes an attack (Minimum Allowed Model, Round 1); no model: any, down to the lightest */
  const least = r.analyzeMin && typeof r.analyzeMin === 'object' ? r.analyzeMin : {};
  out.analyzeMin = { model: typeof least.model === 'string' && MODEL_ID.test(least.model) ? least.model : '', effort: ['low', 'medium', 'high', 'xhigh', 'max'].includes(least.effort) ? least.effort : 'medium' };
  out.oneMost = Number.isInteger(r.oneMost) ? clamp(r.oneMost, ONE_MOST.min, ONE_MOST.max) : ONE_MOST.def;       // Take it from here: the most tasks its leader takes
  out.council = r.council === true;                         // the city's own three seated in it once (0.2.15)
  out.secretary = r.secretary === true;                     // and the secretary's desk given out once, in a city seated before it
  /* the Nullovation Cafe: where it stands, its talks, and when and on what Claude writes them */
  out.cafe = readCafe(r.cafe);
  out.cafeTalks = readTalks(r.cafeTalks);
  out.cafeHour = typeof r.cafeHour === 'string' && /^([01]\d|2[0-3]):[0-5]\d$/.test(r.cafeHour) ? r.cafeHour : '08:00';
  const ca = r.cafeAgent && typeof r.cafeAgent === 'object' ? r.cafeAgent : {};
  out.cafeAgent = { model: typeof ca.model === 'string' && MODEL_ID.test(ca.model) ? ca.model : '', effort: ['medium', 'high', 'xhigh', 'max'].includes(ca.effort) ? ca.effort : 'medium' };
  out.parks = {};
  if (r.parks && typeof r.parks === 'object') for (const [k, v] of Object.entries(r.parks)) if (/^-?\d+,-?\d+$/.test(k) && typeof v === 'string') out.parks[k] = v.slice(0, 60);
  return out;
}

/* Special buildings: buildings of the city that are no project. The Nullovation Cafe is the first: the leaders' place.
   It stands on a plot as a building does, so the map draws it, moves it in Edit City and gives it a sign, but it has no
   tasks, no leader of its own, no garbage, lamp or lanterns, and Q and E pass it. It is kept with the city's settings
   (city.cafe), shaped enough like a project for the map: an id, a name, a plot, its art (generic: its id), flip, sign. */
const CAFE_NAME = 'Nullovation Cafe';
function readCafe(raw) {
  const pl = raw && typeof raw === 'object' ? raw.plot : null;
  if (!pl || !Number.isInteger(pl.u) || !Number.isInteger(pl.v)) return null;
  const sign = typeof Marquee !== 'undefined' ? Marquee.read(raw.sign) : (raw.sign && typeof raw.sign === 'object' ? raw.sign : null);
  return { id: 'cafe', special: 'cafe', name: (typeof raw.name === 'string' ? raw.name.replace(/\s+/g, ' ').trim().slice(0, 60) : '') || CAFE_NAME,
    plot: { u: pl.u, v: pl.v }, flip: raw.flip === true, generic: 'cafe', art: { has: false, includesPlot: false },
    description: '', todos: [], milestones: [], links: [], notes: [], activity: [], urgency: { system: 'none' },   // empty, for what reads a building
    builtAt: typeof raw.builtAt === 'number' ? raw.builtAt : Date.now(), ...(sign ? { sign } : {}) };
}
/* The cafe's talks, the newest last: what Claude wrote for the leaders, cut into exchanges of a few lines, each said by
   a leader (its id). The last 30 are kept, for Past conversations. */
/* A meeting you called (Meetings at the Cafe, Round 1) is one talk more: all its lines in one exchange, 20 at most (B2),
   with what it was about, who came, the task it came from, and what came of it (A1); heard once it has played. */
const TALK_MAX = { talks: 30, exchanges: 8, lines: 16, text: 280, meeting: 20, who: 6, topic: 400, desc: 2000 };
function readMeeting(raw) {
  if (!raw || typeof raw !== 'object') return null;
  const id = v => (typeof v === 'string' ? v.slice(0, 80) : ''), words = (v, n) => (typeof v === 'string' ? v.replace(/\s+/g, ' ').trim().slice(0, n) : '');
  const list = v => (Array.isArray(v) ? v : []).slice(0, 6), came = raw.came && typeof raw.came === 'object' ? raw.came : {};
  const topic = words(raw.topic, TALK_MAX.topic);
  if (!topic) return null;
  return { topic, who: [...new Set((Array.isArray(raw.who) ? raw.who : []).filter(x => typeof x === 'string' && x).map(id))].slice(0, TALK_MAX.who), project: id(raw.project), task: id(raw.task),
    came: { agree: list(came.agree).map(x => words(x, 300)).filter(Boolean), not: list(came.not).map(x => words(x, 300)).filter(Boolean),
      next: list(came.next).map(x => ({ text: words(x && x.text, 200), ...(x && typeof x.description === 'string' && x.description.trim() ? { description: x.description.trim().slice(0, TALK_MAX.desc) } : {}), ...(words(x && x.milestone, 120) ? { milestone: words(x.milestone, 120) } : {}), ...(x && id(x.task) ? { project: id(x.project), task: id(x.task) } : {}) })).filter(x => x.text) } };
}
function readTalks(raw) {
  const out = [], seen = new Set();
  for (const r of Array.isArray(raw) ? raw : []) {
    if (!r || typeof r !== 'object' || typeof r.id !== 'string' || !/^[\w.:-]{1,80}$/.test(r.id) || seen.has(r.id)) continue;
    const exchanges = [], meeting = readMeeting(r.meeting), most = meeting ? TALK_MAX.meeting : TALK_MAX.lines; let n = 0;
    for (const e of Array.isArray(r.exchanges) ? r.exchanges.slice(0, meeting ? 1 : TALK_MAX.exchanges) : []) {
      const lines = [];
      for (const l of e && Array.isArray(e.lines) ? e.lines : []) {
        if (n >= most) break;
        if (!l || typeof l.by !== 'string' || !l.by || typeof l.text !== 'string' || !l.text.trim()) continue;
        lines.push({ by: l.by.slice(0, 60), text: l.text.replace(/\s+/g, ' ').trim().slice(0, TALK_MAX.text) }); n++;
      }
      if (lines.length) exchanges.push({ lines });
    }
    if (!exchanges.length) continue;
    seen.add(r.id);
    out.push({ id: r.id, at: typeof r.at === 'number' ? r.at : Date.now(), exchanges, ...(r.asked === true ? { asked: true } : {}), ...(meeting ? { meeting, heard: r.heard === true } : {}) });
  }
  return out.sort((a, b) => a.at - b.at).slice(-TALK_MAX.talks);
}

let DB = { app: 'nullovation-city', version: 3, world: worldState(), city: sanitizeCity(null), leaders: [], projects: [] };

const App = {
  selectedId: null,
  filter: { q: '' },
};

function getProject(id) { return DB.projects.find(p => p.id === id) || null; }
/* The city hall: the building on the city hall's generic art, else the one named for it. An attack's drones lift off it
   (1.0.0), and its status card opens the Attack panel (1.0.25). */
const cityHall = () => DB.projects.find(p => p.generic === 'city-hall') || DB.projects.find(p => /city hall/i.test(p.name)) || null;
/* Every building on the map: the projects, and the special buildings, which are no project. */
const specials = () => DB.city.cafe ? [DB.city.cafe] : [];
const buildings = () => DB.city.cafe ? DB.projects.concat(DB.city.cafe) : DB.projects;
const getBuilding = id => getProject(id) || specials().find(b => b.id === id) || null;
function projectAt(u, v, list = buildings()) { return list.find(p => p.plot.u === u && p.plot.v === v) || null; }
/* A special building keeps to the map: one left outside it, or on a plot a project stands on, as two synced cities
   can leave it, moves to the free plot nearest where it stood, and goes when none is free. */
function tidySpecials() {
  const c = DB.city.cafe; if (!c) return;
  const inMap = c.plot.u >= 0 && c.plot.v >= 0 && c.plot.u < WORLD.NU && c.plot.v < WORLD.NV;
  if (inMap && !projectAt(c.plot.u, c.plot.v, DB.projects)) return;
  const free = freePlots().sort((a, b) => Math.hypot(a.u - c.plot.u, a.v - c.plot.v) - Math.hypot(b.u - c.plot.u, b.v - c.plot.v));
  if (free.length) c.plot = { u: free[0].u, v: free[0].v }; else DB.city.cafe = null;
}
function freePlots() {
  const out = [];
  for (let v = 0; v < WORLD.NV; v++) for (let u = 0; u < WORLD.NU; u++) if (!projectAt(u, v)) out.push({ u, v });
  return out;
}

function progressOf(p) {
  const total = countedTasks(p.todos).length;                 // a schedule is not a task to finish; its copies are (0.3.31)
  const done = p.todos.filter(t => t.done).length;
  const auto = total ? Math.round((done / total) * 100) : 0;
  const manual = typeof p.progressOverride === 'number';
  return { pct: manual ? clamp(Math.round(p.progressOverride), 0, 100) : auto, auto, manual, done, total };
}
function openTodos(p, n = BUBBLE_TODOS) { return openTasks(p).slice(0, n); }

function filterActive() { return !!App.filter.q; }
const matchesFilter = p => !filterActive() || Search.finds(p.id);   // a building with a match in it, while a search lasts

/* The particles a building's ticks set off (Celebrations, Round 1, T2): the four Abdurrahman named, gold 0 and 1 for
   keys, and the suggestions he kept. Every building starts on stars until he picks (T3). */
const PARTICLE_KINDS = [['stars', 'Stars'], ['binary', 'Binary 0 and 1'], ['gold-binary', 'Gold 0 and 1'], ['dollars', 'Dollar signs'],
  ['lightning', 'Lightning'], ['sparkles', 'Wizard sparkles'], ['hearts', 'Hearts'], ['leaves', 'Leaves'], ['buttons', 'Game buttons'],
  ['bubbles', 'Speech bubbles'], ['coins', 'Coins'], ['confetti', 'Confetti']];
const PARTICLE_IDS = PARTICLE_KINDS.map(k => k[0]);

/* A task's shift (All tasks, Round 3, and Abdurrahman's names): not what a task is, but how and when it can be done.
   Create needs the screen and the keyboard, maybe Claude working beside it, in work hours (code, art, test); Think can
   be done with pen and paper (design, write, decide); Errand is away from the screen (daily tasks, buying, a call).
   One per task or none (K3), and only these three (K4). */
const SHIFTS = [['create', 'Create'], ['think', 'Think'], ['errand', 'Errand']];
const SHIFT_IDS = SHIFTS.map(s => s[0]);
const SHIFT_HINTS = { create: 'At the screen and the keyboard, in work hours: code, art, testing',
  think: 'Pen and paper will do: design, writing, a decision', errand: 'Away from the screen: daily tasks, buying, a call' };
const shiftOf = x => (SHIFT_IDS.includes(x) ? x : '');
const shiftName = id => (SHIFTS.find(s => s[0] === id) || [, ''])[1];
const SHIFT_ICON = { create: 'shiftCreate', think: 'shiftThink', errand: 'shiftErrand' };
/* A shift's mark (Shifts UX, Rounds 1 and 2): its icon in ink on its color. The full mark adds its name, in What is
   next and All tasks; the small mark is the icon on its color square, everywhere else a task shows it (A3). */
const shiftMark = (id, { full = false, cls = '' } = {}) => (shiftOf(id) ? h('span', { class: 'shift-mark ' + (full ? 'full' : 'small') + ' shift-' + id + (cls ? ' ' + cls : ''),
  title: 'Shift: ' + shiftName(id), ...(full ? {} : { role: 'img', 'aria-label': 'Shift: ' + shiftName(id) }) }, iconEl(SHIFT_ICON[id], 12), full ? shiftName(id) : null) : null);
const shiftTag = (t, cls = '', full = false) => (t && t.shift ? shiftMark(t.shift, { full, cls }) : null);
/* The three-part pick, [Create | Think | Errand] in one bar, each with its icon and name in its color; the one picked
   fills with its color (Round 1, A1). It sets a shift in the task panel and the line over the map, and opens from the
   hollow mark. bcls goes on each button. */
function shiftPick(on, pick, { bcls = '', label = 'Shift', hint = true } = {}) {
  return h('span', { class: 'shift-pick', role: 'group', 'aria-label': label }, ...SHIFTS.map(([id, name]) => h('button', {
    class: 'sp-b shift-' + id + (on === id ? ' on' : '') + (bcls ? ' ' + bcls : ''), type: 'button', 'data-shift': id, 'aria-pressed': String(on === id),
    title: on === id ? name + '. Click to take it off.' : name + (hint ? ': ' + SHIFT_HINTS[id] : ''),
    onmousedown: e => e.preventDefault(), onclick: () => pick(id) }, iconEl(SHIFT_ICON[id], 12), name)));
}
/* Setting a shift sorts the work; like a pin it is not work, so Updated and urgency stay and Activity is left alone. */
function setShift(p, t, id) {
  const s = shiftOf(id);
  if (s) t.shift = s; else delete t.shift;
  changed(p, { touch: false });
}

function blankProject(o = {}) {
  const now = Date.now();
  return Object.assign({
    id: uid('p'), name: 'Untitled project', description: '',
    deadline: '', progressOverride: null, todos: [], links: [], milestones: [], notes: [], pin: '', star: '', leader: '',
    plot: { u: 0, v: 0 }, art: { has: false, includesPlot: false }, generic: null, activity: [], flip: false, particles: 'stars',
    urgency: { system: 'none', days: 1, lastWorked: null, pickedAt: null },
    createdAt: now, updatedAt: now,
  }, o);
}
const todo = (text, milestoneId = null) => ({ id: uid('t'), text, description: '', done: false, doneAt: null, due: '', milestoneId });

/* ---------- milestones and due dates ---------- */
/* Todos without a milestone come first, then each milestone in order. */
function groupsOf(p) {
  const known = new Set(p.milestones.map(m => m.id));
  const out = [{ ms: null, todos: p.todos.filter(t => !t.milestoneId || !known.has(t.milestoneId)) }];
  for (const m of p.milestones) out.push({ ms: m, todos: p.todos.filter(t => t.milestoneId === m.id) });
  return out;
}
/* The current milestone is the first group that still has open todos. A repeat waiting for its next date is not open. */
function currentGroup(p) { return groupsOf(p).find(g => g.ms && g.todos.some(t => isOpenTask(t))) || null; }
/* What is next: the pinned task, else the first open todo in the current milestone, in list order. */
function nextTask(p) { const pin = pinnedTask(p); if (pin) return pin; const g = currentGroup(p); return g ? g.todos.find(t => isOpenTask(t)) || null : null; }

/* ---------- pins and the city's star (Tasks, Round 2, M4 to M6) ----------
   A project can pin one open task: it comes first in What is next and the status card. One open task in the whole
   city can wear the star, a bubble over its building; starring a task also pins it in its project, and the two are
   separate after that. Both clear only when their task is ticked, deleted, or unpinned or unstarred (M5). They live
   on the project as task ids (`pin`, `star`), so editing a task and undoing it with Esc never touches them. */
const openTaskById = (p, id) => (id ? p.todos.find(t => t.id === id && isOpenTask(t)) || null : null);
function pinnedTask(p) { return openTaskById(p, p.pin); }
function starredTask() {
  for (const p of DB.projects) { const t = openTaskById(p, p.star); if (t) return { p, t }; }
  return null;
}
const isPinned = (p, t) => isOpenTask(t) && p.pin === t.id;
const isStarred = (p, t) => isOpenTask(t) && p.star === t.id;
function setPin(p, t, on) {
  p.pin = on && !t.done ? t.id : (p.pin === t.id ? '' : p.pin);
  changed(p, { touch: false });                        // a pin is not work on the project
}
function setStar(p, t, on) {
  const was = starredTask();
  if (on && !t.done) {
    for (const q of DB.projects) q.star = '';
    p.star = t.id; p.pin = t.id;                          // starring pins it too (M6)
    if (was && was.t !== t) toast('The star moved to ' + t.text + '.');
    if ((!was || was.t !== t) && typeof Sound !== 'undefined') Sound.task('star', p);
  } else if (p.star === t.id) p.star = '';
  changed(p, { touch: false });
}
/* A tick, a deletion or a new plan leaves a pin or the star on a task that is no longer open: they clear for good,
   so reopening the task does not bring them back. A ticked repeat counts as ticked here too. A repeat whose day has
   come stops waiting, so a later due date does not hide it again. Runs before every save. */
function tidyMarks() {
  let starSeen = false;
  for (const p of DB.projects) {
    if (p.pin && !openTaskById(p, p.pin)) p.pin = '';
    if (p.star && (!openTaskById(p, p.star) || starSeen)) p.star = '';
    if (p.star) starSeen = true;
    for (const t of p.todos) if (t.waiting && !isWaiting(t)) setWaiting(t, false);
  }
}
/* Every todo lives in a milestone. Anything outside one moves into "To do", at the top. */
function ensureMilestones(p) {
  const known = new Set(p.milestones.map(m => m.id));
  const loose = p.todos.filter(t => !t.milestoneId || !known.has(t.milestoneId));
  if (!loose.length) return;
  let home = p.milestones.find(m => m.name === 'To do');
  if (!home) { home = { id: uid('m'), name: 'To do', collapsed: false }; p.milestones.unshift(home); }
  for (const t of loose) t.milestoneId = home.id;
  normalizeOrder(p);
}
/* ---------- notes (0.1.71, Claude's Notes, Rounds 1 and 2) ----------
   A note lives in a project's Notes or, since 0.1.71, inside a task. Each has an icon, picked in its panel and changed
   any time, a note of Claude's too (M1, I1). A note Claude wrote carries `by: 'claude'`, its spark and By Claude, and
   the kind it is: where a piece of work stands (status), a plan, a decision, how something works (how), and since
   0.2.17 a task's mocks (mocks) and its important attachments (attachments). Claude keeps all but how something works
   in the task they are about, how something works with your notes. In a task each kind is one note, brought up to
   date, the important decisions too since 0.2.17 (Claude's Attachments, Round 1); with your notes how something works,
   a status and a plan are one note per title (K1, K2). Since 0.2.17 the skill sends only decisions, mocks,
   attachments, and how something works when you ask; a status and a plan from an older skill still land as before.
   Since 0.3.24 (his task "Don't create bunch of Important decisions notes. its one note, you edit it to have all the
   decisions", with "mocks go as notes on the tasks not as notes outside of the task") a task's own kinds, the
   important decisions, its mocks and its important attachments, live only in their task: one naming no task here is
   left out, never put with your notes, where a decision was a new note each time. */
const NOTE_ICONS = ['sticky', 'bulb', 'book', 'blueprint'];
const NOTE_ICON_NAMES = { sticky: 'Sticky note', bulb: 'Idea bulb', book: 'Book', blueprint: 'Blueprint' };
const NOTE_KINDS = ['status', 'plan', 'decision', 'how', 'mocks', 'attachments'];
const TASK_KINDS = ['decision', 'mocks', 'attachments'];      // a task's own: only ever in their task, one each (0.3.24)
const KIND_ICON = { status: 'sticky', plan: 'blueprint', decision: 'bulb', how: 'book', mocks: 'blueprint', attachments: 'book' };     // the icon Claude gives each kind; changed any time
const KIND_TITLE = { decision: 'Important decisions', mocks: 'Mocks', attachments: 'Important attachments' };   // the title the skill gives each
const isNote = n => !!n && typeof n.text === 'string' && typeof n.at === 'number';
function readNote(n) {
  return { id: typeof n.id === 'string' && n.id ? n.id.slice(0, 60) : uid('n'), title: typeof n.title === 'string' ? n.title.slice(0, 200) : '', text: n.text.slice(0, 8000), at: n.at,
    ...(NOTE_ICONS.includes(n.icon) ? { icon: n.icon } : {}), ...(n.by === 'claude' ? { by: 'claude' } : {}), ...(NOTE_KINDS.includes(n.kind) ? { kind: n.kind } : {}),
    ...(typeof n.updatedAt === 'number' ? { updatedAt: n.updatedAt } : {}) };
}
const noteIcon = n => (n && NOTE_ICONS.includes(n.icon) ? n.icon : 'sticky');
const byClaude = n => !!n && n.by === 'claude';
/* A task keeps one note of Claude's of each kind (0.3.24). Read back, a task holding several comes back with one: its
   decisions until 0.2.17 were a new note each time, and a city that had not loaded 0.2.17 yet went on making them. Of
   copies under one title the one brought up to date last stays, since each was sent whole; notes under different
   titles are joined into it under its kind's title, the oldest first, each under its own title, so nothing in them
   is lost. */
function oneOfEachKind(notes) {
  const last = n => n.updatedAt || n.at, drop = new Set(), byKind = new Map();
  for (const n of notes) if (byClaude(n) && n.kind) byKind.set(n.kind, [...(byKind.get(n.kind) || []), n]);
  for (const [kind, ns] of byKind) {
    if (ns.length < 2) continue;
    const latest = new Map();                                     // each title's copy brought up to date last
    for (const n of ns) { const k = n.title.trim().toLowerCase(), had = latest.get(k); if (!had || last(n) > last(had)) latest.set(k, n); }
    const kept = [...latest.values()].sort((a, b) => a.at - b.at), one = kept.reduce((a, b) => (last(b) > last(a) ? b : a));
    if (kept.length > 1) {
      const title = KIND_TITLE[kind] || one.title, head = n => (n.title.trim() === title ? '' : n.title.trim());
      Object.assign(one, { title, at: kept[0].at, updatedAt: last(one), text: kept.map(n => [head(n), n.text.trim()].filter(Boolean).join('\n')).join('\n\n').slice(0, 8000) });
    }
    for (const n of ns) if (n !== one) drop.add(n);
  }
  return drop.size ? notes.filter(n => !drop.has(n)) : notes;
}
/* Every note of a project: its Notes, and those inside its tasks. */
const allNotes = p => [...p.notes, ...p.todos.flatMap(t => (Array.isArray(t.notes) ? t.notes : []))];
/* The task a note is in, or null for one in the project's Notes. */
const noteTask = (p, id) => p.todos.find(t => Array.isArray(t.notes) && t.notes.some(n => n.id === id)) || null;
/* A note's head and the rest of it: its title, else its first line. Its text is Markdown, so the head, and the preview a
   card or a tile shows, read it with the marks taken off; the rest of it keeps them, for Claude and to be read whole. */
const noteLines = n => Markdown.plain(n.text).split('\n').filter(Boolean);
const noteHead = n => (n.title.trim() || Markdown.bare(noteLines(n)[0] || '') || 'Untitled note').slice(0, 120);
const noteBody = n => (n.title.trim() ? n.text.trim() : n.text.trim().split('\n').slice(1).join('\n').trim());
const notePreview = n => (n.title.trim() ? noteLines(n) : noteLines(n).slice(1)).join('\n');
/* Who wrote it and when, in words: "By Claude, 27 Oct, 10:00 AM. Brought up to date 28 Oct, 9:15 AM." */
const noteWhen = n => (byClaude(n) ? 'By Claude, ' : 'Written ') + fmtStamp(n.at) + '.' + (n.updatedAt ? ' Brought up to date ' + fmtStamp(n.updatedAt) + '.' : '');
/* A task's notes for Claude, newest first: in its copy, so the next session on it starts from them (K1). */
function taskNotesForClaude(t) {
  const ns = [...(t.notes || [])].sort((a, b) => (b.updatedAt || b.at) - (a.updatedAt || a.at));
  if (!ns.length) return [];
  const L = ['', '## Notes on this task'];
  for (const n of ns) {
    L.push('', '### ' + noteHead(n), (byClaude(n) ? 'By Claude' + (n.kind ? ', ' + n.kind : '') + ', ' : 'Yours, ') + fmtStamp(n.updatedAt || n.at));
    const b = noteBody(n); if (b) L.push(b);
  }
  return L;
}
/* The task something names (his task "Find a task by its id, not by its name, when Claude updates the city": "One missing
   full stop, or a task I rename while Claude works on it, and the city can't find it"). Everything Claude gets about a
   task carries its id (TASK_ID_LINE in a copy, `id` in the summary, a line in an attack's messages), Claude sends it back
   as taskId, and this is the one place a task is found by what was sent: its id first, then its name, any case, which
   stays only as a backup, for older updates and for chats that never saw the id. An id this project has is the answer
   by itself: when that task is not in the state asked for, nothing is, and never another task of the same name, as a
   repeat's copies are. ref is { id, name }, or a string that is either. want: 'open', 'live' (any not in the archive),
   or 'any' (one in the archive too, a live one first). Of several tasks by one name, an open one is found first. */
function findTask(p, ref, want = 'live') {
  if (!p || ref == null) return null;
  const r = typeof ref === 'string' ? { id: ref, name: ref } : ref, ok = t => (want === 'open' ? isOpenTask(t) : want === 'any' || !t.archived);
  for (const id of [r.id, r.name]) {                          // an id written where the name goes is still its id
    const t = typeof id === 'string' && id.trim() ? p.todos.find(x => x.id === id.trim()) : null;
    if (t) return ok(t) ? t : null;
  }
  const k = typeof r.name === 'string' ? r.name.trim().toLowerCase() : '';
  if (!k) return null;
  const named = p.todos.filter(t => t.text.trim().toLowerCase() === k);
  return named.find(t => ok(t) && isOpenTask(t)) || named.find(t => ok(t) && !t.archived) || named.find(ok) || null;     // of several by one name, an open one first
}
/* What names a task in something Claude sent: its taskId and its task. */
const taskRef = x => ({ id: x && typeof x.taskId === 'string' ? x.taskId.trim().slice(0, 60) : '', name: x && typeof x.task === 'string' ? x.task.trim().slice(0, 500) : '' });
/* A task's id in a copy for Claude: the line under its title, which the hooks read too. */
const TASK_ID_LINE = 'Task id: ';
/* Every copy for Claude ends with this line, so work started from the city reports back by itself (Even Better Claude
   Connections, Round 1, A2: from the copy). The nullovation-city skill writes the change into the city's inbox. */
const REPORT_LINE = 'When you finish, send Nullovation City an update with the nullovation-city skill.';
/* Where Claude can open no file of this PC: in a chat, and with no Claude folder. */
const noFiles = kind => kind === 'chat' || !(typeof ClaudeWork !== 'undefined' && ClaudeWork.folder());
/* One task as text for a Claude chat: what it is, and where it sits. Its wizard round (0.1.55) follows the description:
   through its file wherever Claude can read it (A2), with the answers written in for a chat (kind 'chat', C1) and when
   no Claude folder is connected. Open in Claude's Think (ask, 0.1.63; Make a wizard round until then) ends with its
   request instead of the update line: a round, or with ask 'brainstorm' a brainstorm (Open in Claude Panel, A3). */
function taskForClaude(p, t, now = Date.now(), { kind = '', ask = false } = {}) {
  const L = [];
  const ms = p.milestones.find(m => m.id === t.milestoneId);
  const g = ms ? groupsOf(p).find(x => x.ms && x.ms.id === ms.id) : null;
  L.push('# Task: ' + t.text);
  L.push('Project: ' + p.name);
  L.push(TASK_ID_LINE + t.id);                                // what Claude sends back as taskId, and the hooks keep (findTask)
  if (leaderLine(p)) L.push(leaderLine(p));
  if (ms) L.push('Milestone: ' + ms.name + ' (' + g.todos.filter(x => x.done).length + '/' + countedTasks(g.todos).length + ' done)');
  const d = dueInfo(t, now);
  L.push('Due: ' + (d ? d.text : 'no date'));
  if (t.repeat) L.push('Repeats: ' + repeatText(t.repeat));
  if (t.shift) L.push('Shift: ' + shiftName(t.shift));
  L.push('State: ' + (t.done ? (t.archived ? 'done, in the archive' : 'done') : isSchedule(t) ? 'a schedule: a new copy of it comes on every date, done or not; the next ' + backWhen(t, now) : isWaiting(t, now) ? 'ticked; it comes back ' + backWhen(t, now) : 'open'));
  const mock = ask !== 'brainstorm';
  if (needWords(t, mock)) L.push(needWords(t, mock));         // Needs a round (0.3.25), Needs a mock
  if (leftWork(t)) L.push(leftForClaude(t));                  // work an attack left on a branch (1.0.21)
  L.push('');
  L.push('## Description');
  const chat = noFiles(kind), words = [(t.description || '').trim() || 'No description yet.', ...taskNotesForClaude(t)].join('\n');
  L.push(Pictures.forClaude(words, { chat }), ...Pictures.line(words, { chat }));      // the pictures in it, and in its notes
  if (t.round) L.push(...roundForClaude(t, { inline: chat }));
  if (mock && needsMock(t)) L.push('', ask ? ROUND_MOCK_LINE : MOCK_LINE);
  L.push('', ask === 'brainstorm' ? BRAINSTORM_LINE : ask ? ROUND_LINE : REPORT_LINE);
  return L.join('\n');
}
/* A note, ready to paste into a Claude chat. */
function noteForClaude(p, n, kind = '') {
  const title = noteHead(n);
  const body = n.title.trim() ? n.text.trim() : n.text.trim().split('\n').slice(1).join('\n').trim();
  const t = noteTask(p, n.id), chat = noFiles(kind);
  const L = ['# Note: ' + title, 'Project: ' + p.name, ...(leaderLine(p) ? [leaderLine(p)] : []), ...(t ? ['Task: ' + t.text, TASK_ID_LINE + t.id] : []),
    'Written: ' + fmtStamp(n.at) + (byClaude(n) ? ', by Claude' : '') + (n.updatedAt ? '; brought up to date ' + fmtStamp(n.updatedAt) : ''), '', '## Note', Pictures.forClaude(body, { chat }) || (n.title.trim() ? 'No text yet.' : title), ...Pictures.line(body, { chat }), '', REPORT_LINE];
  return L.join('\n');
}
async function copyNote(p, n) {
  if (await copyText(noteForClaude(p, n))) toast('Note copied for Claude.');
  else toast('The browser blocked copying. Try again.', 'error');
}
/* A milestone as a work package: its open tasks with their descriptions, then what is done. */
function milestoneForClaude(p, m, now = Date.now(), { kind = '' } = {}) {
  const chat = noFiles(kind);
  const g = groupsOf(p).find(x => x.ms && x.ms.id === m.id) || { todos: [] };
  const open = g.todos.filter(t => isOpenTask(t, now)), done = g.todos.filter(t => t.done), waiting = g.todos.filter(t => isWaiting(t, now));
  const L = ['# Milestone: ' + m.name, 'Project: ' + p.name, ...(leaderLine(p) ? [leaderLine(p)] : []), 'Progress: ' + done.length + '/' + g.todos.length + ' done'];
  L.push('', '## Open tasks');
  if (!open.length) L.push('None: every task here is done.');
  for (const t of open) {
    const d = dueInfo(t, now);
    L.push('', '### ' + t.text, TASK_ID_LINE + t.id);
    if (d) L.push(d.text);
    if (t.repeat) L.push('Repeats: ' + repeatText(t.repeat));
    if (t.shift) L.push('Shift: ' + shiftName(t.shift));
    if (t.round) L.push((isBrainstorm(t.round) ? 'Brainstorm: ' : 'Wizard round: ') + t.round.title + ' (' + roundWords(roundState(t)).replace(/^./, c => c.toLowerCase()) + ')');
    if (needWords(t)) L.push(needWords(t));
    L.push(Pictures.forClaude((t.description || '').trim(), { chat }) || 'No description yet.');
  }
  L.push(...Pictures.line(open.map(t => t.description || '').join('\n'), { chat }));
  if (waiting.length) { L.push('', '## Repeats waiting for their next date'); for (const t of waiting) L.push('- ' + t.text + ' (' + waitWords(t, now) + ')'); }
  const shown = done.filter(t => !t.archived);                        // archived work stays out of the copy (A3)
  if (shown.length) { L.push('', '## Done'); for (const t of shown) L.push('- ' + t.text); }
  L.push('', REPORT_LINE);
  return L.join('\n');
}
async function copyTask(p, t) {
  if (await copyText(taskForClaude(p, t))) toast('Task copied for Claude.');
  else toast('The browser blocked copying. Try again.', 'error');
}
/* Keeps the todo list in group order, so list order always matches what you see. */
function normalizeOrder(p) {
  p.todos = groupsOf(p).flatMap(g => g.todos);
  const known = new Set(p.milestones.map(m => m.id));
  for (const t of p.todos) if (t.milestoneId && !known.has(t.milestoneId)) t.milestoneId = null;
}
function dueInfo(t, now = Date.now()) {
  const due = parseYmd(t.due);
  if (due == null) return null;
  const diff = daysBetween(now, due);
  if (diff === 0) return { text: 'Due today', tone: 'soon', diff };
  if (diff === 1) return { text: 'Due tomorrow', tone: 'soon', diff };
  if (diff > 1) return { text: 'Due ' + fmtDate(due), tone: diff <= DUE_SOON_DAYS ? 'soon' : '', diff };
  return { text: (-diff === 1 ? '1 day' : -diff + ' days') + ' overdue', tone: 'late', diff };
}
/* The bubble: the pinned task first, then todos due soon or overdue (any milestone), then the current milestone in
   list order. A task being ticked off (in keep) holds its place until it slides away. */
function bubbleTodos(p, n = BUBBLE_TODOS, keep = null) {
  const visible = t => isOpenTask(t) || (keep && keep.has(t.id));
  const pin = p.pin ? p.todos.find(t => t.id === p.pin && visible(t)) || null : null;
  const urgent = p.todos.filter(t => t !== pin && visible(t) && t.due && dueInfo(t) && dueInfo(t).diff <= DUE_SOON_DAYS)
    .sort((a, b) => parseYmd(a.due) - parseYmd(b.due));
  const cur = currentGroup(p);
  const rest = cur ? cur.todos.filter(t => t !== pin && visible(t) && !urgent.includes(t)) : [];
  return { list: [...(pin ? [pin] : []), ...urgent, ...rest].slice(0, n), current: cur };
}

/* A new city's one building: Nullovation City on the city hall, empty, as a building planted with New project. Until
   0.2.18 it held the tool's first tasks and About ("Round 3: decide the block art loop"), which taught a
   first-timer nothing (UX inspection, F1.8: "lets just keep the building empty"). */
function seedProjects() {
  return [blankProject({ name: 'Nullovation City', plot: { u: 2, v: 2 }, generic: 'city-hall' })];
}

/* A task's repeat as read from saved data: the repeat when whole, and waiting while its next date is still ahead. */
function readRepeat(t) {
  const repeat = sanitizeRepeat(t.repeat);
  if (!repeat) return {};
  const out = { repeat };
  if (t.waiting === true && !t.done && parseYmd(t.due) > startOfDay(Date.now())) out.waiting = true;
  return out;
}
/* An archived task (Archiving, Round 1) is a done one; `archiveFrom`, the day its 7 days count from after a restore. */
function readArchive(t) {
  if (!t.done) return {};
  const out = {};
  if (t.archived === true) { out.archived = true; out.archivedAt = typeof t.archivedAt === 'number' ? t.archivedAt : typeof t.doneAt === 'number' ? t.doneAt : Date.now(); }
  if (typeof t.archiveFrom === 'string' && parseYmd(t.archiveFrom) != null) out.archiveFrom = t.archiveFrom;
  return out;
}
/* The T3 threads a task's sends started (0.1.90, City as My Terminal, Round 1, A1): each its thread's id and T3's
   environment, which Open needs, the agent it runs on, how it came (Build it, Think or a brainstorm; since 0.2.10
   linked, by hand or because he told Claude to; worked, one that added the task and then worked on it; or added, which
   is no T3 of the task's, below), its title, and when it came and was last sent to. At most THREADS_MAX, the latest
   kept. The city's own sends are THREAD_SENT: a thread the city started for a task. */
const THREADS_MAX = 12, THREAD_SENT = ['build', 'think', 'brainstorm'], THREAD_KINDS = [...THREAD_SENT, 'added', 'linked', 'worked'];
/* The conversation that added a task is only where the task came from: a link to open, nothing more (his task "Open every
   attack task in its own conversation"). The task never goes on in it, shows no work of it, and settles nothing there.
   Nor is it a T3 linked to the task (his task "Proper T3 linking": "these are new tasks and should not have a linked
   T3"): no T3 mark, none under T3 threads and no Check T3, only a line at the panel's foot that says where. */
const isOrigin = th => !!th && th.kind === 'added';
const THREAD_EFFORTS = ['low', 'medium', 'high', 'xhigh', 'max', 'ultrathink'];   // the effort a thread started on, when the city named one (0.2.11)
const threadSlug = v => (typeof v === 'string' && /^[A-Za-z0-9._:-]{1,80}$/.test(v) ? v : '');
function readThreads(t) {
  if (!Array.isArray(t.threads)) return {};
  const seen = new Set(), out = [];
  for (const x of t.threads) {
    const id = x && threadSlug(x.id);
    if (!id || seen.has(id)) continue;
    seen.add(id);
    const at = typeof x.at === 'number' && isFinite(x.at) ? x.at : Date.now();
    out.push({ id, env: threadSlug(x.env), agent: typeof x.agent === 'string' ? x.agent.slice(0, 40) : '', ...(THREAD_EFFORTS.includes(x.effort) ? { effort: x.effort } : {}), ...(x.ultracode === true ? { ultracode: true } : {}), kind: THREAD_KINDS.includes(x.kind) ? x.kind : 'build',
      title: typeof x.title === 'string' ? x.title.slice(0, 120) : '', at, last: typeof x.last === 'number' && isFinite(x.last) ? Math.max(x.last, at) : at,
      ...(typeof x.settled === 'number' && isFinite(x.settled) && x.settled > 0 ? { settled: x.settled } : {}),   // when a tick asked T3 to settle it (0.1.98)
      ...(threadSlug(x.account) ? { account: threadSlug(x.account) } : {}) });   // the Claude account it runs on, where T3 has two (Claude Account, Round 1)
  }
  return out.length ? { threads: out.sort((a, b) => a.last - b.last).slice(-THREADS_MAX) } : {};
}
/* Until then the city sent a task into the conversation that added it, and an attack sent every task of one conversation
   there at once. Such a send moved the thread's `last` on. One task sent there was worked on in it, and goes on in it;
   several at once were only tied to it, and it is their origin again. A task whose wizard round came with it, in the
   same update, goes on in it too: that conversation wrote the round and waits for its answers (T3.workedOn does so as an
   update comes; a minute is far more than one update takes). */
function untieOrigins(projects) {
  const sent = new Map();
  for (const p of projects) for (const t of p.todos) for (const th of t.threads || []) {
    if (!isOrigin(th)) continue;
    if (t.round && Math.abs(t.round.at - th.at) < 60e3) th.kind = 'worked';
    else if (th.last > th.at) sent.set(th.id, [...(sent.get(th.id) || []), th]);
  }
  for (const list of sent.values()) for (const th of list) if (list.length === 1) th.kind = 'worked'; else th.last = th.at;
}
/* The branch an attack left a task's work on (1.0.21, his task "Let go of a task in a running attack, or stop the whole
   attack"; Better Attack System, Round 1, B2: "Its task" says it): when it was let go of, or its attack stopped or ended
   without it. The branch, the one the attack merged into (base), the folder, whose PC it is on (env, T3's environment),
   its thread, whose copy of the folder it is, and how much waits there (work: commits and files not committed). The
   watcher says it again while the city asks (Attack.askChecks), and it goes once the branch is merged or gone. */
const LEFT_BRANCH = /^attack\/[a-z0-9][a-z0-9-]{0,70}$/;
function readLeft(t) {
  const x = t.left;
  if (!x || typeof x !== 'object' || !LEFT_BRANCH.test(x.branch) || typeof x.at !== 'number' || !isFinite(x.at) || typeof x.folder !== 'string' || !x.folder) return {};
  return { left: { branch: x.branch, base: typeof x.base === 'string' ? x.base.slice(0, 120) : '', folder: x.folder.slice(0, 500), env: threadSlug(x.env), thread: threadSlug(x.thread), at: x.at,
    work: typeof x.work === 'number' && x.work > 0 ? Math.min(Math.round(x.work), 99999) : 0 } };
}
/* Work waiting there: on an open task, and not while an attack works on it. */
const leftWork = t => !!(t && !t.done && t.left && t.left.work > 0 && !(typeof Attack !== 'undefined' && Attack.has(t)));
function leftWords(t, now = Date.now()) {
  const n = Math.max(0, daysBetween(t.left.at, now));
  return 'Work waiting on a branch, ' + (n ? plural(n, 'day', 'days') + ' old' : 'from today');
}
const leftTip = t => 'An attack left its work on ' + t.left.branch + ', ' + fmtStamp(t.left.at) + '. Picked in the next attack, it goes on from there';
/* On a task's row: the words, or its icon alone where a row has only marks (the status card). */
const leftMark = (t, { full = true, cls = '' } = {}) => (leftWork(t) ? h('span', { class: 'left-mark' + (cls ? ' ' + cls : ''), title: (full ? '' : leftWords(t) + '. ') + leftTip(t), ...(full ? {} : { role: 'img', 'aria-label': leftWords(t) }) },
  iconEl('branch', 12), full ? leftWords(t) : null) : null);
/* What a copy for Claude says of it, whoever takes the task up. */
const leftForClaude = t => 'Work so far: on the branch ' + t.left.branch + ' of ' + t.left.folder + ', in its own copy of the folder, left there by an attack on ' + fmtDate(t.left.at)
  + '. It is not merged' + (t.left.base ? ' into ' + t.left.base : '') + '.';
/* What a task of an attack was at over its hours, as the T3 watcher kept it, for the attack's tracks (75-tracks.js): when it
   began (at), and its stretches, each a letter and its seconds, "w1860 t780 m1680"; the one it is at now has none. On the
   record once its run is over, and the last step's on the attack, or on its wave. */
const TRACK_MAX = 6000;
function readTrack(y) {
  const x = y && y.track;
  if (!x || typeof x !== 'object' || typeof x.at !== 'number' || !isFinite(x.at) || typeof x.s !== 'string') return {};
  const s = x.s.length > TRACK_MAX ? x.s.slice(0, x.s.lastIndexOf(' ', TRACK_MAX)) : x.s;
  return /^[a-z-]\d{0,8}(?: [a-z-]\d{0,8})*$/.test(s) ? { track: { at: x.at, s } } : {};
}
/* What a task's Claude says of it for the attack's report (The One-Click Attack, Round 1, D1, and Round 2, part 9, his note:
   "is there any reason not to have the final attack report like this for normal attacks?"): what changed for you, and at most
   two things it decided that you may want to change, each with why, hard on one that is hard to undo. */
function readReport(t) {
  const x = t && t.report, str = (v, n) => (typeof v === 'string' ? v.replace(/\s+/g, ' ').trim().slice(0, n) : '');
  if (!x || typeof x !== 'object') return {};
  const text = str(x.text, 600), decisions = (Array.isArray(x.decisions) ? x.decisions : []).filter(d => d && str(d.what, 300)).slice(0, 2)
    .map(d => ({ what: str(d.what, 300), ...(str(d.why, 400) ? { why: str(d.why, 400) } : {}), ...(d.hard === true ? { hard: true } : {}) }));
  return text || decisions.length ? { report: { text, ...(decisions.length ? { decisions } : {}) } } : {};
}
/* A building's attacks (1.0.0, The New Attack System; docs/attack-plan.md), kept with the city so Past attacks travel
   with it: each its id, when it started and ended, the folder it ran in, whether it was pushed, and its tasks, each with
   its key for the T3 helper, its title and branch, the title of the round it had answered as it joined (ra, '' with
   none: the attack never waits on that round), and once merged, when and its version; since 1.0.21 when it was let go
   of (let), and whether the attack was stopped (stopped, with how many changes a merge it stopped in left in the folder,
   dirty). Since Extra Review, Round 2: which of them are left out of it (look: false on a task), the waves whose work is
   looked at together (look), and the final result (final); the commit each merged as, for a review asked for later; and tab,
   while it is over and its tab stays. An attack in waves keeps them too (his task "Turn the attack's groups into waves I can create and change"): each
   wave's number, name and why it needs the one before it, and once started when, when it ended and whether it was pushed;
   the tasks of a wave to come stay with it until it starts, and a started one's name their wave (w). A wave's id is what
   the T3 watcher calls the run that builds it, the first one's the attack's own (attackRun). auto: each starts by itself.
   One its leader made by itself (Take it from here, 75-oneclick.js) says so: one, normal or rushed, the branch all of it went
   on, when it came back (back), and how it ended, kept or thrown away; its tasks may be out, taken off that branch again, and
   stay, with why, when they came back without a place on it: a mock, a round or a question that waits for you. led: the round
   of a task its leader or its own Claude answered for you, by its file. report: what its Claude says of it (readReport).
   Only what the record needs: what a running attack is doing now comes from the T3 watcher, never kept, so the city syncs a handful of times an
   attack, not every few seconds. At most ATTACKS_MAX, the latest kept. */
const ATTACKS_MAX = 30, ATTACK_ID = /^[A-Za-z0-9_-]{1,40}$/, WAVES_MAX = 20, ONE_KINDS = ['normal', 'rushed'];
/* Whether an attack is the one a run of the T3 watcher builds, as a whole or as one of its waves. */
const attackRun = (a, id) => a.id === id || (a.waves || []).some(w => w.id === id);
/* The review of an attack's task by a second Claude (1.0.24, his task "Add Extra review to an attack"), as the watcher
   read it: what Claude tried, what had to be fixed before the merge (left, with why, for one the builder found is none),
   the rest, each with the task you made of it, and how it was built (readBuilt). Those from before How it was built keep the
   places in the code worth your own eyes (read). Its picture stays in the
   Claude folder, on the PC the attack ran on; picture says there is one. thread and env: its conversation in T3.
   Since Extra Review, Round 2, it also keeps what you did with it: when you read it (seen), and what you said No to (no); a
   problem nobody fixed is answered as the rest is. by: asked for with Review it, or of everything together; going: what it
   found is being fixed now; told: its message was said; fixer: the conversation that fixes what it found before the commit. */
/* How a big feature was built, told in its review (his task "How it was built: explain a finished task the right way", Rounds
   1 and 2): a headline, at most three paragraphs, and the numbers, what to watch for and what it is made with when there are
   any. by: the builder's words as they were (checked), put right by the reviewer (righted), or the reviewer's own (told).
   Words alone, about 1 KB, so they sync, and go with their attack. */
const BUILT_BY = ['checked', 'righted', 'told'];
function readBuilt(x) {
  const str = (v, n) => (typeof v === 'string' ? v.trim().slice(0, n) : ''), arr = v => (Array.isArray(v) ? v : []), b = (x && x.built) || {}, n = b.numbers || {};
  const head = str(b.head, 120), text = arr(b.text).map(v => str(v, 700)).filter(Boolean).slice(0, 3);
  if (!head || !text.length) return {};
  const some = (o, keys) => Object.fromEntries(keys.filter(k => str(o[k], 400)).map(k => [k, str(o[k], 400)]));
  const rows = arr(n.rows).filter(r => r && str(r.name, 40) && str(r.now, 40)).slice(0, 5).map(r => ({ name: str(r.name, 40), before: str(r.before, 40), now: str(r.now, 40) }));
  return { built: { head, text, ...(rows.length ? { numbers: { rows, ...some(n, ['what', 'note']) } } : {}), ...some(b, ['watch', 'made']), by: BUILT_BY.includes(b.by) ? b.by : 'told' } };
}
const REVIEW_MOST = { critical: 6, rest: 8, read: 5 }, REVIEW_BY = ['hand', 'whole'];
function readReview(t) {
  const x = t && t.review;
  if (!x || typeof x !== 'object' || typeof x.at !== 'number' || !isFinite(x.at)) return {};
  const str = (v, n) => (typeof v === 'string' ? v.trim().slice(0, n) : '');
  const rows = (k, a, b, also = []) => (Array.isArray(x[k]) ? x[k] : []).filter(r => r && str(r[a], 200)).slice(0, REVIEW_MOST[k])
    .map(r => ({ [a]: str(r[a], 200), ...(str(r[b], 600) ? { [b]: str(r[b], 600) } : {}), ...Object.fromEntries(also.filter(f => str(r[f], 400)).map(f => [f, str(r[f], 400)])), ...(also.length && r.no === true ? { no: true } : {}) }));
  return { review: { at: x.at, tried: str(x.tried, 800), critical: rows('critical', 'title', 'why', ['left', 'task']), rest: rows('rest', 'title', 'text', ['task']), read: rows('read', 'place', 'why'), ...readBuilt(x),
    ...(x.picture ? { picture: true } : {}), ...(typeof x.fixedAt === 'number' && isFinite(x.fixedAt) ? { fixedAt: x.fixedAt } : {}), ...(typeof x.seen === 'number' && isFinite(x.seen) ? { seen: x.seen } : {}),
    ...(REVIEW_BY.includes(x.by) ? { by: x.by } : {}), ...(x.going === true ? { going: true } : {}), ...(x.told === true ? { told: true } : {}), ...(threadSlug(x.fixer) ? { fixer: threadSlug(x.fixer) } : {}), thread: threadSlug(x.thread), env: threadSlug(x.env) } };
}
/* the review of everything a wave merged, or the whole attack, on the wave or the attack it is of (Extra Review, Round 2, part 12) */
const readWhole = x => { const y = readReview({ review: x && x.whole }); return y.review ? { whole: y.review } : {}; };
/* A building's reviews of work that waited for you to commit it, asked for with Review it beside Commit and push (Extra
   Review, Round 2, part 14): each kept as an attack of one task, so it is read and answered the same way. wait: nothing of
   it is in yet; entry: the update its commit came with. The latest REVIEWS_MAX, as many as the attacks
   kept, so what is told of work outside one stays as long (How It Was Built, Round 2, C2). */
const REVIEWS_MAX = 30;
function readHandReviews(r) {
  if (!Array.isArray(r.reviews)) return {};
  const seen = new Set(), str = (v, n) => (typeof v === 'string' ? v.slice(0, n) : ''), out = [];
  for (const a of r.reviews) {
    const t = a && Array.isArray(a.tasks) ? a.tasks[0] : null;
    if (!a || !ATTACK_ID.test(a.id) || seen.has(a.id) || typeof a.at !== 'number' || !isFinite(a.at) || !t || !ATTACK_ID.test(t.key)) continue;
    seen.add(a.id);
    const rv = readReview(t);
    out.push({ id: a.id, at: a.at, end: a.at, hand: true, folder: str(a.folder, 500), entry: str(a.entry, 200), ...(rv.review ? {} : { wait: true }), tasks: [{ id: str(t.id, 80), key: t.key, title: str(t.title, 200), branch: '', ...rv }] });
  }
  return out.length ? { reviews: out.sort((x, y) => x.at - y.at).slice(-REVIEWS_MAX) } : {};
}
function readAttacks(r) {
  if (!Array.isArray(r.attacks)) return {};
  const out = [], seen = new Set();
  const str = (v, n) => (typeof v === 'string' ? v.slice(0, n) : ''), num = v => typeof v === 'number' && isFinite(v) && v > 0;
  const named = t => ({ id: t.id.slice(0, 80), title: str(t.title, 200), ...(t.mock === true ? { mock: true } : {}), ...(t.look === false ? { look: false } : {}) });
  for (const a of r.attacks) {
    if (!a || !ATTACK_ID.test(a.id) || seen.has(a.id) || typeof a.at !== 'number' || !isFinite(a.at)) continue;
    seen.add(a.id);
    const keys = new Set();
    /* groups that would start by themselves, as an attack kept them before waves, are its waves to come. Every attack is in
       waves (his task "Make the attacks always waves"): one still running from before that is read as its first, so more
       can follow; one a building's leader made by itself has none, and one that is over stays as it was */
    const then = Array.isArray(a.then) && a.then.length ? a.then : null, waves = [], ids = new Set(), over = typeof a.end === 'number' && isFinite(a.end);
    const alone = !Array.isArray(a.waves) && !then && !over && !ONE_KINDS.includes(a.one);
    for (const w of Array.isArray(a.waves) ? a.waves : then ? [{ id: a.id, at: a.at }, ...then] : alone ? [{ id: a.id, at: a.at, track: a.track, whole: a.whole }] : []) {
      if (!w || !ATTACK_ID.test(w.id) || ids.has(w.id) || waves.length >= WAVES_MAX) continue;
      ids.add(w.id);
      const at = !waves.length ? a.at : num(w.at) ? w.at : 0;
      waves.push({ id: w.id, n: num(w.n) ? Math.round(w.n) : waves.length + 1, name: str(w.name, 120), ...(str(w.needs, 400) ? { needs: str(w.needs, 400) } : {}), ...(at ? { at } : {}), ...(at && num(w.end) ? { end: w.end } : {}), ...(at && w.pushed === true ? { pushed: true } : {}), ...(w.look === true ? { look: true } : {}), ...(at ? { ...readTrack(w), ...readWhole(w) } : {}),
        ...(at ? {} : { ...(str(w.why, 300) ? { why: str(w.why, 300) } : {}), tasks: (Array.isArray(w.tasks) ? w.tasks : []).filter(t => t && typeof t.id === 'string' && t.id).slice(0, 40)
          .map(t => ({ ...named(t), ...(ATTACK_ID.test(t.key) ? { key: t.key, branch: str(t.branch, 80), ra: str(t.ra, 200) } : {}) })) }) });
    }
    const tasks = (Array.isArray(a.tasks) ? a.tasks : []).filter(t => t && typeof t.id === 'string' && ATTACK_ID.test(t.key) && !keys.has(t.key) && keys.add(t.key)).slice(0, 200)
      .map(t => ({ ...named(t), key: t.key, branch: str(t.branch, 80), ...(typeof t.ra === 'string' ? { ra: str(t.ra, 200) } : {}), ...(waves.length ? { w: ids.has(t.w) ? t.w : a.id } : {}),
        ...(typeof t.merged === 'number' && isFinite(t.merged) ? { merged: t.merged } : {}), ...(str(t.version, 30) ? { version: str(t.version, 30) } : {}), ...(/^[0-9a-f]{7,40}$/.test(t.commit) ? { commit: t.commit } : {}),
        ...(typeof t.let === 'number' && isFinite(t.let) ? { let: t.let } : {}), ...(t.soon === true ? { soon: true } : {}), ...(t.out === true ? { out: true } : {}), ...(safeRoundFile(t.led) ? { led: safeRoundFile(t.led) } : {}),
        ...(t.stays && typeof t.stays === 'object' && str(t.stays.as, 20) ? { stays: { as: str(t.stays.as, 20), ...(str(t.stays.why, 300) ? { why: str(t.stays.why, 300) } : {}) } } : {}), ...readTrack(t), ...readReview(t), ...readReport(t) }));
    out.push({ id: a.id, at: a.at, ...(typeof a.end === 'number' && isFinite(a.end) ? { end: a.end } : {}), folder: str(a.folder, 500), ...(a.pushed === true ? { pushed: true } : {}), ...(str(a.base, 80) ? { base: str(a.base, 80) } : {}), ...(alone ? {} : { ...readTrack(a), ...readWhole(a) }),
      ...(ONE_KINDS.includes(a.one) ? { one: a.one, ...(str(a.branch, 80) ? { branch: str(a.branch, 80) } : {}), ...(a.kept === true ? { kept: true } : a.thrown === true ? { thrown: true } : {}), ...(a.untested === true ? { untested: true } : {}), ...(num(a.back) ? { back: a.back } : {}) } : {}),
      ...(a.stopped === true ? { stopped: true } : {}), ...(a.review === true ? { review: true } : {}), ...(a.final === true ? { final: true } : {}), ...(a.tab === true ? { tab: true } : {}), ...(a.readFirst === true ? { readFirst: true } : {}), ...(typeof a.dirty === 'number' && a.dirty > 0 ? { dirty: Math.round(a.dirty) } : {}),
      ...(waves.length ? { waves, ...(a.auto === true || (then && !a.waves) ? { auto: true } : {}) } : {}), tasks });
  }
  return out.length ? { attacks: out.sort((x, y) => x.at - y.at).slice(-ATTACKS_MAX) } : {};
}
/* What a building's attacks go by (1.0.23, his task "Analyze an attack's tasks before it starts, and suggest what goes
   together"): its waves, in order, each its tasks to build together and why it needs the one before it (needs, his task
   "Say why each wave needs the one before it, instead of what to test"), saved in the Attack panel and changing nothing
   else in the project (his words in Better Attack System, Brainstorm 1: "a wave is just a suggestion of group of tasks
   that are recommended to be built together"); the model and effort of a task, and of the
   merges, picked by the analysis or by hand (own); whether each wave starts by itself once the one before is done; and the
   analysis asked for, until its waves come. Since his task "Turn the attack's groups into waves I can create and change"
   the waves are his to make and change too: hand says whose they are, made (his from the start) or changed (Claude's,
   changed by him), and was keeps his while Claude's have taken their place, to bring back. A wave with no name of its own
   goes by its number, and one with no task waits for some. Until then they were kept as groups, still read. Since 1.0.24
   also Extra review, ticked or not, as you left it, and what the reviews run on (reviewer); what the tasks you add to its
   running attack run on (adder, to: that attack); what it looks at (looks, by the
   task's id, and final for the result of it all: on or not, what the analysis said of it and why, and own once you changed it; a wave's
   is look on the wave), with a task it says nothing of looked at; and I read the code first
   (readFirst), which has each merge wait in the building's folder, not committed, until you have read it. */
const MODEL_ID = /^[A-Za-z0-9][A-Za-z0-9._:-]{0,79}$/, WAVES_BY_HAND = ['made', 'changed'];
function readAttackPlan(r) {
  const x = r.attackPlan;
  if (!x || typeof x !== 'object' || Array.isArray(x)) return {};
  const str = (v, n) => (typeof v === 'string' ? v.trim().slice(0, n) : ''), num = v => (typeof v === 'number' && isFinite(v) ? v : 0);
  const agent = a => (a && typeof a.model === 'string' && MODEL_ID.test(a.model) ? { model: a.model, ...(THREAD_EFFORTS.includes(a.effort) ? { effort: a.effort } : {}), ...(a.ultracode === true ? { ultracode: true } : {}), ...(a.own === true ? { own: true } : {}) } : null);
  const wavesFrom = list => {
    const seen = new Set();
    return (Array.isArray(list) ? list : []).filter(g => g && typeof g === 'object' && Array.isArray(g.tasks)).slice(0, WAVES_MAX).map(g => ({ name: str(g.name, 120), ...(str(g.needs, 400) ? { needs: str(g.needs, 400) } : {}), ...(g.look === true ? { look: true } : {}),
      tasks: g.tasks.filter(t => t && typeof t.id === 'string' && !seen.has(t.id) && seen.add(t.id)).map(t => ({ id: t.id.slice(0, 80),
        ...(Array.isArray(t.after) && t.after.some(i => typeof i === 'string' && i) ? { after: t.after.filter(i => typeof i === 'string' && i).map(i => i.slice(0, 80)).slice(0, 10) } : {}), ...(str(t.why, 300) ? { why: str(t.why, 300) } : {}) })) }));
  };
  const sorted = y => { const waves = wavesFrom(y.waves || y.groups); return waves.length ? { waves, at: num(y.at) || Date.now(), ...(WAVES_BY_HAND.includes(y.hand) ? { hand: y.hand } : {}) } : null; };
  const now = sorted(x), was = now && x.was && typeof x.was === 'object' ? sorted(x.was) : null;
  const agents = Object.fromEntries(Object.entries(x.agents && typeof x.agents === 'object' ? x.agents : {}).slice(0, 400).map(([k, v]) => [k.slice(0, 80), agent(v)]).filter(([, v]) => v));
  const q = x.asked && typeof x.asked === 'object' && num(x.asked.at) ? { at: x.asked.at, n: Math.round(num(x.asked.n)), thread: threadSlug(x.asked.thread), env: threadSlug(x.asked.env), ...(num(x.asked.began) ? { began: x.asked.began } : {}),
    ...(Array.isArray(x.asked.tasks) && x.asked.tasks.length ? { tasks: x.asked.tasks.filter(i => typeof i === 'string' && i).map(i => i.slice(0, 80)).slice(0, 400) } : {}),
    ...(x.asked.one && ATTACK_ID.test(x.asked.one.id) && ONE_KINDS.includes(x.asked.one.kind) ? { one: { id: x.asked.one.id, kind: x.asked.one.kind } } : {}),       // its leader reads them for an attack of its own
    ...(typeof x.asked.add === 'string' && ATTACK_ID.test(x.asked.add) ? { add: x.asked.add } : {}) } : null;                   // what is added to its running attack, read for that attack's waves to come
  const merge = agent(x.merge), reviewer = agent(x.reviewer), adder = x.adder && typeof x.adder.to === 'string' && ATTACK_ID.test(x.adder.to) ? agent(x.adder) : null;
  const looks = Object.fromEntries(Object.entries(x.looks && typeof x.looks === 'object' ? x.looks : {}).filter(([, v]) => v && typeof v.on === 'boolean').slice(0, 400)
    .map(([k, v]) => [k.slice(0, 80), { on: v.on, ...(str(v.why, 300) ? { why: str(v.why, 300) } : {}), ...(typeof v.said === 'boolean' ? { said: v.said } : {}), ...(v.own === true ? { own: true } : {}) }]));
  /* what an analysis sorted for a running attack, until it is in that attack's waves to come: the tasks, among the waves above */
  const adds = x.adds && typeof x.adds === 'object' && typeof x.adds.attack === 'string' && ATTACK_ID.test(x.adds.attack) && Array.isArray(x.adds.tasks) && now ? { attack: x.adds.attack, at: num(x.adds.at), tasks: x.adds.tasks.filter(i => typeof i === 'string' && i).map(i => i.slice(0, 80)).slice(0, 400) } : null;
  const out = { ...(now || {}), ...(was ? { was } : {}), ...(adds && adds.tasks.length ? { adds } : {}), ...(Object.keys(agents).length ? { agents } : {}), ...(merge ? { merge } : {}), ...(x.auto === true ? { auto: true } : {}), ...(q ? { asked: q } : {}), ...(threadSlug(x.off) ? { off: threadSlug(x.off) } : {}),
    ...(x.review === true ? { review: true } : {}), ...(reviewer ? { reviewer } : {}), ...(adder ? { adder: { ...adder, to: x.adder.to } } : {}), ...(Object.keys(looks).length ? { looks } : {}), ...(x.readFirst === true ? { readFirst: true } : {}) };
  return Object.keys(out).length ? { attackPlan: out } : {};
}
/* A building's own commands, in its leader's Commands list (Your Own Commands, Round 1; 77-commands.js): a name, what
   Claude gets, and the sign picked for it. Only the user writes them: no update of Claude's reaches them. */
const COMMAND_SIGNS = ['chat', 'terminal', 'doc', 'web', 'star', 'flag', 'disk', 'repeat', 'chart', 'book'];
function readCommands(r) {
  const seen = new Set(), out = [];
  for (const c of Array.isArray(r.commands) ? r.commands : []) {
    if (!c || typeof c.name !== 'string' || !c.name.trim() || typeof c.text !== 'string' || !c.text.trim()) continue;
    const id = typeof c.id === 'string' && c.id && !seen.has(c.id) ? c.id : uid('cm');
    seen.add(id);
    out.push({ id, name: c.name.replace(/\s+/g, ' ').trim().slice(0, 60), text: c.text.slice(0, 8000), icon: COMMAND_SIGNS.includes(c.icon) ? c.icon : COMMAND_SIGNS[0] });
  }
  return out.length ? { commands: out } : {};
}
/* Makes any loaded or imported data safe to use: fills gaps, fixes types, resolves plot clashes. */
function sanitizeProjects(raw) {
  const out = [];
  const seen = new Set();
  const taken = new Set();
  const str = (v, max = 20000) => (typeof v === 'string' ? v : '').slice(0, max);
  for (const r of Array.isArray(raw) ? raw : []) {
    if (!r || typeof r !== 'object') continue;
    let id = typeof r.id === 'string' && r.id ? r.id : uid('p');
    if (seen.has(id)) id = uid('p');
    seen.add(id);
    const now = Date.now();
    const p = blankProject({
      id,
      name: str(r.name, 120).trim() || 'Untitled project',
      description: str(r.description),
      deadline: parseYmd(r.deadline) != null ? r.deadline : '',
      progressOverride: typeof r.progressOverride === 'number' && isFinite(r.progressOverride) ? clamp(Math.round(r.progressOverride), 0, 100) : null,
      todos: (Array.isArray(r.todos) ? r.todos : []).filter(t => t && typeof t.text === 'string').map(t => ({
        id: typeof t.id === 'string' && t.id ? t.id : uid('t'), text: t.text.slice(0, 500), description: typeof t.description === 'string' ? t.description.slice(0, 8000) : '',
        done: !!t.done, doneAt: typeof t.doneAt === 'number' ? t.doneAt : null,
        due: parseYmd(t.due) != null ? t.due : '', milestoneId: typeof t.milestoneId === 'string' ? t.milestoneId : null,
        ...readRepeat(t), ...readArchive(t), ...(shiftOf(t.shift) ? { shift: t.shift } : {}), ...readRound(t), ...(t.needRound === true ? { needRound: true } : {}), ...(t.needMock === true ? { needMock: true } : {}), ...readThreads(t), ...readLeft(t),
        ...(Array.isArray(t.notes) && t.notes.some(isNote) ? { notes: oneOfEachKind(t.notes.filter(isNote).map(readNote)) } : {}),      // its notes (0.1.71), Claude's one of each kind (0.3.24)
      })),
      milestones: (Array.isArray(r.milestones) ? r.milestones : []).filter(m => m && typeof m.name === 'string').map(m => ({
        id: typeof m.id === 'string' && m.id ? m.id : uid('m'), name: m.name.slice(0, 120) || 'Untitled milestone', collapsed: !!m.collapsed, ...(m.archiveCollapsed === true ? { archiveCollapsed: true } : {}),
      })),
      notes: (Array.isArray(r.notes) ? r.notes : []).filter(isNote).map(readNote),
      links: (Array.isArray(r.links) ? r.links : []).filter(l => l && typeof l.url === 'string').map(l => ({
        id: typeof l.id === 'string' && l.id ? l.id : uid('l'), label: str(l.label, 120), url: l.url.slice(0, 2000), icon: LINK_ICONS.includes(l.icon) ? l.icon : guessIcon(l.url),
        shortcut: l.shortcut !== false,
      })),
      art: { has: !!(r.art && r.art.has), includesPlot: !!(r.art && r.art.has && r.art.includesPlot === true) },
      generic: typeof GENERIC_IDS !== 'undefined' && GENERIC_IDS.has(r.generic) ? r.generic : null,
      flip: !!r.flip,
      particles: PARTICLE_IDS.includes(r.particles) ? r.particles : 'stars',
      ...(typeof Marquee !== 'undefined' && Marquee.read(r.sign) ? { sign: Marquee.read(r.sign) } : {}),   // its marquee sign, what differs from a new one (0.3.27)
      ...readAttacks(r),                                                       // its attacks (1.0.0)
      ...readHandReviews(r),                                                   // and the reviews of work that waited for its commit
      ...readCommands(r),                                                      // the commands its user wrote for it
      ...readAttackPlan(r),                                                    // and what goes together in them (1.0.23)
      leader: typeof r.leader === 'string' ? r.leader.slice(0, 60) : '',      // a leader's id (0.1.51); tidyLeaders lets go of one not in the city
      urgency: (() => {
        const u = r.urgency && typeof r.urgency === 'object' ? r.urgency : {};
        const num = x => typeof x === 'number' && isFinite(x) ? x : null;
        const done = (Array.isArray(r.todos) ? r.todos : []).map(t => t && typeof t.doneAt === 'number' ? t.doneAt : 0);
        /* asleep (Building Sleep, Round 1): until a day, or '' until you wake it; a day that came is a wake */
        const until = u.sleep && typeof u.sleep === 'object' ? (parseYmd(u.sleep.until) != null ? u.sleep.until : '') : null;
        const came = until ? parseYmd(until) <= startOfDay(now) : false, woke = Math.max(num(u.woke) ?? -Infinity, came ? parseYmd(until) : -Infinity);
        return {
          system: ['none', 'finish', 'pace'].includes(u.system) ? u.system : 'none',
          days: clamp(Math.round(num(u.days) || 1), 1, 30),
          lastWorked: num(u.lastWorked) ?? (done.length && Math.max(...done) > 0 ? Math.max(...done) : null),
          pickedAt: num(u.pickedAt),
          ...(until != null && !came ? { sleep: { until } } : {}),
          ...(isFinite(woke) ? { woke } : {}),
        };
      })(),
      activity: (Array.isArray(r.activity) ? r.activity : []).filter(e => e && typeof e.at === 'number' && typeof e.text === 'string')
        .map(e => (typeof e.ref === 'string' && e.ref ? { at: e.at, text: e.text.slice(0, 300), ref: e.ref.slice(0, 200) } : { at: e.at, text: e.text.slice(0, 300) })).slice(-ACTIVITY_MAX),
      createdAt: typeof r.createdAt === 'number' ? r.createdAt : now,
      updatedAt: typeof r.updatedAt === 'number' ? r.updatedAt : now,
    });
    normalizeOrder(p);
    ensureMilestones(p);
    backfillActivity(p);
    p.pin = typeof r.pin === 'string' && openTaskById(p, r.pin) ? r.pin : '';
    p.star = typeof r.star === 'string' && openTaskById(p, r.star) ? r.star : '';
    const u = r.plot && Number.isInteger(r.plot.u) ? r.plot.u : -1;
    const v = r.plot && Number.isInteger(r.plot.v) ? r.plot.v : -1;
    p.plot = (u >= 0 && v >= 0 && u < WORLD.NU && v < WORLD.NV && !taken.has(u + ',' + v)) ? { u, v } : null;
    if (p.plot) taken.add(u + ',' + v);
    out.push({ p, raw: r });
  }
  /* Anything without a valid plot takes the free plot nearest the middle. */
  const mu = (WORLD.NU - 1) / 2, mv = (WORLD.NV - 1) / 2;
  const spare = [];
  for (let v = 0; v < WORLD.NV; v++) for (let u = 0; u < WORLD.NU; u++) if (!taken.has(u + ',' + v)) spare.push({ u, v });
  spare.sort((a, b) => Math.hypot(a.u - mu, a.v - mv) - Math.hypot(b.u - mu, b.v - mv));
  const kept = [];
  for (const item of out) {
    if (!item.p.plot) {
      const s = spare.shift();
      if (!s) continue; /* the map is full; extra projects are dropped */
      item.p.plot = s;
    }
    kept.push(item);
  }
  untieOrigins(kept.map(x => x.p));
  let starSeen = false;                                   // one star in the whole city: the first one read keeps it
  for (const { p } of kept) { if (p.star && starSeen) p.star = ''; if (p.star) starSeen = true; }
  return kept;
}

/* ---------- saving ---------- */
const persistSoon = debounce(persistNow, 300);
function persistNow() {
  tidyMarks(); tidyLeaders(); tidySpecials();
  saveCity();
  if (typeof DataFile !== 'undefined') DataFile.writeSoon();
  if (typeof ClaudeWork !== 'undefined') ClaudeWork.cityChanged();     // the summary Claude reads
  if (typeof Sync !== 'undefined') Sync.changed();                      // sent to the shared copy 3 seconds after the last change (0.1.73)
}
/* The city into this browser. A save that fails is tried again every 15 seconds, not only at the next change (1.0.17). */
let saveAgain = null;
function saveCity() {
  clearTimeout(saveAgain);
  return Store.save(DB).then(ok => {
    if (typeof Menu !== 'undefined') Menu.setSaveStatus(ok);
    if (!ok) saveAgain = setTimeout(saveCity, 15000);
    return ok;
  });
}
/* The complete backup: the map, the city's settings, the leaders with their portraits inlined (0.1.51), and every
   project with block art inlined. Used by export, the data file and the daily backups. */
async function buildBackup() {
  const out = { app: 'nullovation-city', version: 3, exportedAt: new Date().toISOString(), world: worldState(), city: JSON.parse(JSON.stringify(DB.city)), leaders: [], projects: [] };
  for (const l of DB.leaders) {
    const q = Object.assign({}, l);
    if (l.portrait) { const url = await Store.getArt(portraitKey(l.id)) || (typeof Leaders !== 'undefined' ? Leaders.url(l.id) : null); if (url) q.portraitUrl = url; }
    out.leaders.push(q);
  }
  for (const p of DB.projects) {
    const q = JSON.parse(JSON.stringify(p));
    if (p.art.has) { const url = await Store.getArt(p.id) || (Art.get(p.id) || {}).url; if (url) q.art.dataUrl = url; }
    out.projects.push(q);
  }
  return out;
}
/* The map a database or backup holds. Before version 3 a map was square, N by N, placed at the city's origin. */
function worldFrom(data) {
  const w = data && data.world && typeof data.world === 'object' ? data.world : {};
  const side = n => clamp(n, WORLD.MIN_N, WORLD.MAX_N), int = x => Number.isInteger(x) ? x : 0;
  if (Number.isInteger(w.nu) && Number.isInteger(w.nv)) return { nu: side(w.nu), nv: side(w.nv), ou: int(w.ou), ov: int(w.ov) };
  const n = Number.isInteger(w.size) ? w.size : 5, sq = side(n % 2 ? n : n + 1);
  return { nu: sq, nv: sq, ou: 0, ov: 0 };
}
/* Call after any change. touch updates the project's last-updated time. */
function changed(p, { touch = true, redraw = true } = {}) {
  if (p && touch) p.updatedAt = Date.now();
  persistSoon();
  if (redraw) MapView.invalidate();
  Bubble.refresh();
  Menu.refresh();
}

function createProject(name, plot, id, generic = null) {
  const p = blankProject({ id: id || uid('p'), name: name.trim().slice(0, 120) || 'Untitled project', plot: { u: plot.u, v: plot.v }, generic });
  logActivity(p, 'Planted' + (generic && typeof GENERICS !== 'undefined' ? ' as a ' + (GENERICS.find(g => g.id === generic) || { name: 'building' }).name.toLowerCase() : ''));
  DB.projects.push(p);
  persistNow();
  return p;
}
async function deleteProject(id) {
  const gone = getProject(id);
  if (gone) Reviews.dropPictures([...(gone.attacks || []), ...(gone.reviews || [])]);      // its reviews' pictures go with them
  DB.projects = DB.projects.filter(p => p.id !== id);
  if (App.selectedId === id) { App.selectedId = null; Bubble.close(); }
  await Store.deleteArt(id);
  Art.drop(id);
  MapView.dropCache(id);
  persistNow();
  MapView.invalidate();
  Menu.refresh();
}

/* Activity: a short log of what happened to a project, oldest first, capped. */
const ACTIVITY_MAX = 400;
function logActivity(p, text) {
  if (!p) return;
  if (!Array.isArray(p.activity)) p.activity = [];
  const last = p.activity[p.activity.length - 1];
  const now = Date.now();
  if (last && last.text === text && now - last.at < 60000) { last.at = now; return; }   // the same thing twice in a minute counts once
  p.activity.push({ at: now, text: String(text).slice(0, 300) });
  if (p.activity.length > ACTIVITY_MAX) p.activity.splice(0, p.activity.length - ACTIVITY_MAX);
}
/* A task going overdue (0.1.69, Leader Bubbles, Round 2, N2): a line in its project's Activity, "Overdue: <task>",
   dated the day after its due date, in time order, once per task and due date (its ref). Nobody says it (N1). It is
   not something done in the building, so it draws no crowd (busyness leaves it out). A line older than the 400 the log
   keeps is not written. Runs on start-up and once a minute; returns whether it wrote any. */
const OVERDUE_LINE = 'Overdue: ';
const isOverdueLine = e => !!e && typeof e.ref === 'string' && e.ref.startsWith('overdue:');
function logOverdue(now = Date.now()) {
  const today = ymd(now);
  let any = false;
  for (const p of DB.projects) {
    if (!Array.isArray(p.activity)) p.activity = [];
    let added = false;
    for (const t of p.todos) {
      if (!t.due || t.due >= today || !isOpenTask(t, now)) continue;
      const ref = 'overdue:' + t.id + ':' + t.due;
      if (p.activity.some(e => e.ref === ref)) continue;
      const ts = parseYmd(t.due); if (ts == null) continue;
      const d = new Date(ts), at = new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1).getTime();
      if (p.activity.length >= ACTIVITY_MAX && at < p.activity[0].at) continue;
      const e = { at, text: (OVERDUE_LINE + t.text).slice(0, 300), ref };
      const k = p.activity.findIndex(x => x.at > at);
      if (k < 0) p.activity.push(e); else p.activity.splice(k, 0, e);
      if (p.activity.length > ACTIVITY_MAX) p.activity.splice(0, p.activity.length - ACTIVITY_MAX);
      added = true;
    }
    if (added) any = true;
  }
  return any;
}
/* Projects saved before the log existed get their history back from what they already record. */
function backfillActivity(p) {
  if (Array.isArray(p.activity) && p.activity.length) return;
  const ev = [{ at: p.createdAt, text: 'Planted' }];
  for (const t of p.todos) if (t.done && t.doneAt) ev.push({ at: t.doneAt, text: 'Done: ' + t.text });
  for (const n of allNotes(p)) ev.push({ at: n.at, text: 'Wrote a note' });
  p.activity = ev.filter(e => typeof e.at === 'number').sort((a, b) => a.at - b.at).slice(-ACTIVITY_MAX);
}

/* ---------- urgency: the red and yellow bubbles over buildings ---------- */
const HOUR = 3600000;
function urgencyName(p) {
  const u = p.urgency;
  if (u.system === 'finish') return 'Work until finished';
  if (u.system === 'pace') return u.days === 1 ? 'One task per day' : 'One task per ' + u.days + ' days';
  return 'No urgency system';
}
/* Work, for urgency, is ticking a task done or pressing I worked!. */
function markWorked(p, now = Date.now()) { p.urgency.lastWorked = now; }
function iWorked(p) { markWorked(p); logActivity(p, 'I worked!'); }
/* A building asleep (Building Sleep, Round 1): its urgency system waits, as every system waits while you are away,
   until the day picked, or until you wake it when no day was; due dates still count. From its wake its system counts
   afresh: a whole period, or a day under Work until finished. u.sleep is { until } while it sleeps ('' until you wake
   it), and u.woke the last wake, the day its date came or the moment you woke it. */
const sleepDay = p => { const s = p.urgency && p.urgency.sleep; return s ? parseYmd(s.until) ?? Infinity : null; };   // Infinity: until you wake it
const asleep = (p, now = Date.now()) => { const d = sleepDay(p); return d != null && startOfDay(now) < d && p.urgency.system !== 'none'; };
function wokeAt(p, now = Date.now()) {
  const d = sleepDay(p), came = d != null && isFinite(d) && startOfDay(now) >= d ? d : -Infinity;
  const w = Math.max(p.urgency.woke ?? -Infinity, came);
  return isFinite(w) ? w : null;
}
/* "until Fri 18 Dec", or "until you wake it" */
const sleepUntil = p => p.urgency.sleep.until ? 'until ' + weekdayOf(p.urgency.sleep.until) + ' ' + fmtDate(parseYmd(p.urgency.sleep.until)) : 'until you wake it';
function sleepBuilding(p, until) {
  p.urgency.sleep = { until: parseYmd(until) != null ? until : '' };
  logActivity(p, 'Asleep ' + sleepUntil(p));
}
function wakeBuilding(p, now = Date.now()) {
  delete p.urgency.sleep; p.urgency.woke = now;
  logActivity(p, 'Woke up');
}
/* What keeps a building's urgency system quiet: you away, or it asleep. */
const systemQuiet = (p, now = Date.now()) => awayNow(now) || asleep(p, now);
/* The time an urgency system counts between two moments: rest days (the city's setting) do not count, nor does any
   time before the day you come back from being away, or before the building last woke. Due dates are not counted
   here: they count every day. */
function countedMs(from, to, p = null) {
  const c = DB.city || {}, back = parseYmd(c.away), rest = new Set(c.rest || []), woke = p ? wokeAt(p, to) : null;
  const a = Math.max(from, back != null ? back : -Infinity, woke != null ? woke : -Infinity);
  if (!(to > a)) return 0;
  if (!isFinite(a)) return Infinity;
  if (!rest.size) return to - a;
  let n = 0;
  for (let d = startOfDay(a); d < to;) {
    const next = new Date(d); next.setDate(next.getDate() + 1);
    const s = Math.max(d, a), e = Math.min(next.getTime(), to);
    if (e > s && !rest.has(new Date(d).getDay())) n += e - s;
    d = next.getTime();
  }
  return n;
}
/* The days you were away, as [from, back) spans, the last 12: a late task's garbage does not grow on them. Setting away
   opens a span from today, changing the date moves its end, and Clear ends it today. */
function noteAway(next, now = Date.now()) {
  const c = DB.city, spans = c.awaySpans || (c.awaySpans = []), today = ymd(now), last = spans[spans.length - 1];
  const open = !!last && last[0] <= today && today < last[1];
  if (next && next > today) { if (open) last[1] = next; else spans.push([today, next]); }
  else if (open) { if (last[0] === today) spans.pop(); else last[1] = today; }
  while (spans.length > 12) spans.shift();
}
/* Away: until that day no urgency system turns a building yellow or red. */
const awayNow = (now = Date.now()) => { const back = DB.city ? parseYmd(DB.city.away) : null; return back != null && startOfDay(now) < back; };
/* How long a pace building has gone without work, in counted time: from its last finished task, else from when its
   pace was picked, with a period already owed; once it woke after either, from its wake, a whole period afresh. */
function paceGone(p, now = Date.now()) {
  const u = p.urgency, N = Math.max(1, u.days || 1) * DAY, start = u.pickedAt || now, woke = wokeAt(p, now);
  const worked = !!u.lastWorked && u.lastWorked >= start, fresh = worked || (woke != null && woke > start);
  return { N, fresh, gone: fresh ? countedMs(worked ? u.lastWorked : start, now, p) : countedMs(start, now, p) + N };
}
/* What floats over a building: red or yellow, how many distinct things need you, and why.
   Red: open tasks with less than 2 days left or overdue, or a system gone red. Yellow: a system waiting. */
function urgencyOf(p, now = Date.now()) {
  const open = openTasks(p, now);
  const due = open.filter(t => { const d = dueInfo(t, now); return d && d.diff <= 1; });
  const u = p.urgency || { system: 'none' };
  let sys = null, why = '';
  const span = d => d === 1 ? '24 hours' : d + ' days';
  const rested = DB.city && DB.city.rest && DB.city.rest.length ? ', not counting rest days' : '';
  if (systemQuiet(p, now)) { /* systems wait until the day you come back, or the building wakes; due dates still count */ }
  else if (u.system === 'finish' && open.length) {
    const fresh = countedMs(u.lastWorked || -Infinity, now, p) < 24 * HOUR;
    sys = fresh ? 'yellow' : 'red';
    why = (fresh ? 'A task was finished in the last 24 hours' : 'No task finished in the last 24 hours') + rested + '; ' + plural(open.length, 'task', 'tasks') + ' left to finish';
  } else if (u.system === 'pace') {
    const { N, fresh, gone } = paceGone(p, now);
    if (gone >= N) {
      sys = gone >= 2 * N ? 'red' : 'yellow';
      why = fresh ? 'No task finished in the last ' + span(gone >= 2 * N ? 2 * u.days : u.days) : 'No task finished since ' + urgencyName(p).toLowerCase() + ' was set';
      if (!fresh && sys === 'red') why += ', ' + span(u.days) + ' ago';
      why += rested;
    }
  }
  const ids = new Set(due.map(t => t.id));
  if (u.system === 'finish' && sys) for (const t of open) ids.add(t.id);
  const count = ids.size + (u.system === 'pace' && sys ? 1 : 0);
  const color = due.length || sys === 'red' ? 'red' : sys === 'yellow' ? 'yellow' : null;
  const reasons = [];
  if (due.length) reasons.push(plural(due.length, 'task is', 'tasks are') + ' due within 2 days or overdue');
  if (why) reasons.push(why);
  return { color, count, due: due.length, system: sys, reasons };
}

/* ---------- plans: a project's whole to-do structure, written elsewhere (by the nullovation-city skill) and loaded in ---------- */
const PLAN_ICONS = LINK_ICONS;
function validDue(x) { return typeof x === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(x) && parseYmd(x) != null ? x : ''; }
/* Reads a plan file, or one of the tool's own project exports, into one plain shape. Throws with a readable reason. */
function readPlan(data) {
  if (!data || typeof data !== 'object' || Array.isArray(data)) throw new Error('That is not a plan: it holds no JSON object.');
  const src = data.project && typeof data.project === 'object' ? data.project : data;
  const str = (x, n) => typeof x === 'string' ? x.trim().slice(0, n) : '';
  const out = { name: str(src.name, 120), description: str(src.description, 8000), milestones: [], ideas: [], links: [] };
  const task = t => ({ text: str(t.text, 500), description: str(t.description, 8000), due: validDue(t.due), done: !!t.done, repeat: sanitizeRepeat(t.repeat), shift: shiftOf(t.shift) });
  if (Array.isArray(src.todos) && Array.isArray(src.milestones) && src.milestones.every(m => m && typeof m.id === 'string')) {
    for (const m of src.milestones) {                     // a project export: its archive stays with its own project
      const all = src.todos.filter(t => t && t.milestoneId === m.id && typeof t.text === 'string' && t.text.trim());
      const live = all.filter(t => !(t.done && t.archived === true));
      if (all.length && !live.length) continue;
      out.milestones.push({ name: str(m.name, 120) || 'Untitled milestone', tasks: live.map(task) });
    }
  } else {
    if (!Array.isArray(src.milestones)) throw new Error('A plan needs a milestones list.');
    for (const m of src.milestones) {
      if (!m || typeof m !== 'object') continue;
      out.milestones.push({ name: str(m.name, 120) || 'Untitled milestone',
        tasks: (Array.isArray(m.tasks) ? m.tasks : []).filter(t => t && typeof t.text === 'string' && t.text.trim()).map(task) });
    }
  }
  for (const i of (Array.isArray(src.ideas) ? src.ideas : Array.isArray(src.notes) ? src.notes : []))
    if (i && typeof i === 'object' && (str(i.title, 200) || str(i.text, 8000))) out.ideas.push({ title: str(i.title, 200), text: str(i.text, 8000) });
  for (const l of (Array.isArray(src.links) ? src.links : []))
    if (l && typeof l.url === 'string' && l.url.trim()) out.links.push({ label: str(l.label, 120), url: l.url.trim().slice(0, 2000), icon: PLAN_ICONS.includes(l.icon) ? l.icon : guessIcon(l.url) });
  if (!out.milestones.length) throw new Error('The plan has no milestones, so there is nothing to load.');
  return out;
}
/* A tasks file: one or a few tasks to add to a project, with an optional milestone name as a suggestion. */
function readTasks(data) {
  if (!data || typeof data !== 'object' || Array.isArray(data)) throw new Error('That is not a tasks file: it holds no JSON object.');
  const str = (x, n) => typeof x === 'string' ? x.trim().slice(0, n) : '';
  const tasks = (Array.isArray(data.tasks) ? data.tasks : []).filter(t => t && typeof t.text === 'string' && t.text.trim())
    .map(t => ({ text: str(t.text, 500), description: str(t.description, 8000), due: validDue(t.due), repeat: sanitizeRepeat(t.repeat), shift: shiftOf(t.shift),
      ...(t.thread === true ? { thread: true } : {}) }));   // in Claude's update: he asked to link it to that conversation
  if (!tasks.length) throw new Error('The file has no tasks, so there is nothing to add.');
  return { milestone: str(data.milestone, 120), tasks };
}
const isTasksFile = data => !!data && typeof data === 'object' && (data.kind === 'tasks' || (Array.isArray(data.tasks) && !data.project && !Array.isArray(data.milestones)));
/* Adds tasks at the end of one milestone: an existing one by id, or a new one by name. Each writes its line in
   Activity, unless log is off: Claude's add-tasks writes none since 0.1.69 (Leader Bubbles, Round 2, C2). */
function addTasks(p, tasks, target, { log = true } = {}) {
  let ms = target.id ? p.milestones.find(m => m.id === target.id) : null;
  if (!ms) { ms = { id: uid('m'), name: (target.name || '').trim().slice(0, 120) || 'To do', collapsed: false }; p.milestones.push(ms); if (log) logActivity(p, 'New milestone: ' + ms.name); }
  ms.collapsed = false;
  for (const t of tasks) {
    const x = Object.assign(todo(t.text, ms.id), { description: t.description, due: t.due });
    if (t.repeat) { x.repeat = t.repeat; if (!x.due) x.due = firstRepeatDue(t.repeat); }
    if (t.shift) x.shift = t.shift;
    p.todos.push(x);
    if (log) logActivity(p, 'Added todo: ' + t.text);
  }
  normalizeOrder(p);
  return ms;
}
/* Replaces the description, milestones, and tasks; adds ideas as notes and new links; keeps everything else. */
/* A copy of a project's parts, to put back with Undo (UX inspection, F8.1, F14.1 and F14.3): what Claude added, a plan
   loaded and tasks added each take it before they change the project. */
const PROJECT_PARTS = ['name', 'description', 'todos', 'notes', 'links', 'milestones', 'activity', 'pin', 'star'];
const snapProject = p => JSON.parse(JSON.stringify(Object.fromEntries(PROJECT_PARTS.map(k => [k, p[k]]))));
const restoreProject = (p, snap) => Object.assign(p, JSON.parse(JSON.stringify(snap)));

function applyPlan(p, plan, now = Date.now()) {
  if (plan.name) p.name = plan.name;
  p.description = plan.description;
  /* the archive stays: its tasks keep their milestones, which stay in the archive with them */
  const kept = archivedTodos(p), keptMs = p.milestones.filter(m => kept.some(t => t.milestoneId === m.id));
  p.milestones = []; p.todos = [];
  let tasks = 0;
  for (const m of plan.milestones) {
    const ms = { id: uid('m'), name: m.name, collapsed: false };
    p.milestones.push(ms);
    for (const t of m.tasks) {
      const x = Object.assign(todo(t.text, ms.id), { description: t.description, due: t.due, done: t.done, doneAt: t.done ? now : null });
      if (t.repeat && !t.done) { x.repeat = t.repeat; if (!x.due) x.due = firstRepeatDue(t.repeat, now); }
      if (t.shift) x.shift = t.shift;
      p.todos.push(x);
      tasks++;
    }
  }
  p.milestones.push(...keptMs); p.todos.push(...kept);
  normalizeOrder(p);
  p.progressOverride = null;
  const seen = new Set(p.notes.map(n => (n.title || '') + '\n' + n.text));
  let ideas = 0;
  plan.ideas.forEach((i, k) => {
    const key = i.title + '\n' + i.text;
    if (seen.has(key)) return;
    seen.add(key); ideas++;
    p.notes.push({ id: uid('n'), title: i.title, text: i.text, at: now + k });
  });
  const urls = new Set(p.links.map(l => l.url));
  let links = 0;
  for (const l of plan.links) if (!urls.has(l.url)) { urls.add(l.url); links++; p.links.push({ id: uid('l'), label: l.label, url: l.url, icon: l.icon, shortcut: true }); }
  logActivity(p, 'Loaded a plan: ' + plural(plan.milestones.length, 'milestone', 'milestones') + ', ' + plural(tasks, 'task', 'tasks') + (ideas ? ', ' + plural(ideas, 'idea', 'ideas') : ''));
  return { milestones: plan.milestones.length, tasks, ideas, links };
}
