/* ---------- the Nullovation Cafe: the leaders' place ----------
   Fun Things, Round 1, and Leaders' Hangout, Rounds 1 and 2. A special building: no project, planted from Special
   buildings (Edit City's bar, and a fold in New project's picker) after a short introduction with Build and Later, then
   moved in Edit City like any building (city.cafe, in 20-model.js). Once it stands, the leaders live in the city
   (46-locals.js) and drop by.
   Every morning Claude writes what they say (the T3 watcher starts it, at the hour in Settings, T3): a musing talk among
   leaders, their work its background, each in its own voice, cut into exchanges of 2 to 4 lines, 16 lines at most. It
   comes through the inbox as a cafe-talk file (take), and is kept with the city (city.cafeTalks, the last 30).
   Breaks, his own model (Round 2, A1a): an exchange is a break. A break kicks in, the leaders in it walk to the cafe,
   and a coffee bubble sits over the place. Go for a coffee (the Coffee button where a building has Enter, a
   double-click, or just zoom in close): the exchange plays once, over their heads and in their voices, and the bubble
   goes until the next break, 20 to 40 minutes of open city later. Once every exchange was heard, Coffee plays the day's
   lines again from the start. Break, in its wheel and on its card, asks Claude for a new talk now: Claude's spark turns
   over the cafe in a mug until it is in. Conversations opens the past ones in a panel, a talk a page.
   With the street off, on Still or in the old art style there are no leaders on the map: Coffee then opens the panel.
   A meeting (Meetings at the Cafe, Round 1; 46-meeting.js) is a talk you call: it plays here too, whole and once, before
   any break, with a bubble of its own.
   Its hour and model, how much of Claude it took this week (the watcher counts its runs apart, by their words), its sign
   and Take it down are in settings of its own, behind the gear on its card. What was heard is kept in this browser (nullovation-city:cafe). */
const Cafe = (() => {
  const KEY = 'nullovation-city:cafe';
  const FIRST_MS = 6000, GAP_MS = [20 * 60e3, 40 * 60e3], BREW_MS = 12 * 60e3;
  const CUP = ['0100100', '0010010', '0000000', '1111110', '1111101', '1111101', '0111100'];
  const MUG = [['0001000', '0101010', '0011100', '1111111', '0011100', '1111101', '0111110'], ['1000001', '0101010', '0011100', '0111110', '0011100', '1111101', '0111110']];
  const built = () => !!(DB.city && DB.city.cafe);
  const scene = () => SPECIALS.find(s => s.id === 'cafe');
  const name = () => (built() ? DB.city.cafe.name : CAFE_NAME);
  const INTRO = 'Your leaders need somewhere to go. Build the cafe and they start living in the city: they stroll, they think, and they drop by for a coffee and a word with each other. Every morning Claude writes what they say, each in its own voice. When a bubble sits over the cafe, they have something new: click it and listen.';

  /* ---------- what this browser heard ---------- */
  let st = (() => { try { const r = JSON.parse(localStorage.getItem(KEY)); return r && typeof r === 'object' ? r : {}; } catch (e) { return {}; } })();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* this visit only */ } };
  const talks = () => (DB.city && DB.city.cafeTalks) || [];
  /* the newest talk of theirs, and the first meeting of yours not heard yet, which goes before any break (M1, 5) */
  const cur = () => talks().filter(t => !t.meeting).pop() || null, meetNow = () => talks().find(t => t.meeting && !t.heard) || null;
  let act = null, turn = 0;                                     // the talk its leaders gather for or play now
  let phase = 'idle', ex = 0, hurry = false, gatherAt = 0, lastTick = 0, lineT = 0, gapMs = GAP_MS.slice(), firstMs = FIRST_MS, holdK = 1;
  const rnd = (a, b) => a + Math.random() * (b - a);
  function sync() {
    const t = cur();
    if (t && st.talk !== t.id) {
      if (!act || !act.meeting) { stopPlay(); phase = 'idle'; act = null; }     // a meeting plays on: the new talk waits for its end
      st = { ...st, talk: t.id, heard: 0, wait: firstMs }; save();
    }
    return t;
  }
  const speakers = (t, k) => [...new Set(((t.exchanges[k] || {}).lines || []).map(l => l.by))].filter(id => getLeader(id));
  const calls = id => { return !!act && (phase === 'gather' || phase === 'play') && speakers(act, ex).includes(id); };
  /* the last thing a leader said at the cafe, of what was heard here */
  function lastLine(id) {
    const all = talks();
    for (let k = all.length - 1; k >= 0; k--) {
      const t = all[k], n = t.meeting ? (t.heard ? 1 : 0) : t.id === st.talk ? st.heard || 0 : t.exchanges.length;
      for (let e = n - 1; e >= 0; e--) for (let i = t.exchanges[e].lines.length - 1; i >= 0; i--) if (t.exchanges[e].lines[i].by === id) return t.exchanges[e].lines[i].text;
    }
    return '';
  }

  /* ---------- a break ---------- */
  /* Nobody to hear it: the tab hidden, or nobody at the PC (Idle). Nothing gathers then; what is being said, or is
     gathering in front of him, goes on to its end, and the map does not rest under it. */
  const live = () => phase === 'play' || (phase === 'gather' && hurry);
  const gone = () => document.hidden || (Idle.resting() && !live());
  /* close enough to read: the cafe in view, three screen pixels a map pixel or more */
  function near() {
    if (!built() || gone()) return false;
    const a = MapView.anchors('cafe'), c = MapView.camState(), wrap = $('#mapWrap');
    return !!a && c.z / c.dpr >= 3 - 1e-6 && a.topX > 20 && a.topX < wrap.clientWidth - 20 && a.baseY > 40 && a.topY < wrap.clientHeight - 20;
  }
  let nearSince = 0, replaying = false, replayTo = 0;
  function tick(now = performance.now()) {
    const t = sync();
    const dt = lastTick ? Math.min(5000, now - lastTick) : 0;
    lastTick = now;
    if (!built()) return;
    const m = meetNow();
    if (phase === 'gather' && act && (act.meeting ? !m || m.id !== act.id : m && !hurry)) { phase = 'idle'; act = null; changedHere(); }   // a break waits for a meeting; one heard on another device is over
    if (phase === 'idle' && m && !gone()) gather(m, 0, now);
    else if (phase === 'idle' && t && (st.heard || 0) < t.exchanges.length && !gone()) {
      st.wait = (st.wait == null ? firstMs : st.wait) - dt;
      if (st.wait <= 0) gather(t, st.heard || 0, now);
      else if (Math.floor(st.wait / 15000) !== Math.floor((st.wait + dt) / 15000)) save();
    }
    if (phase === 'gather') {
      if (!Locals.showing()) return;                            // no leaders on the map: the bubble waits, Coffee opens the panel
      const ids = speakers(act, ex), close = near();
      if (close || hurry) { if (!nearSince) nearSince = now; hurry = true; } else nearSince = 0;
      if (hurry && close && (Locals.seated(ids) || now - nearSince > 4500)) { Locals.summon(ids); play(act); }
    }
  }
  function gather(t, k, now = performance.now(), rush = false) { act = t; phase = 'gather'; ex = k; hurry = rush; gatherAt = now; nearSince = 0; replaying = false; changedHere(); }
  /* the exchange, a line at a time: typed over its speaker's head in its voice, then held long enough to read */
  function play(t) {
    phase = 'play'; changedHere();
    const lines = t.exchanges[ex].lines.filter(l => getLeader(l.by)), mine = ex;
    let k = 0;
    const next = () => {
      if (phase !== 'play' || ex !== mine) return;
      if (t.meeting && k < lines.length && !near()) { lineT = setTimeout(next, 600); return; }     // you went elsewhere: it waits for you
      if (k >= lines.length) { lineT = setTimeout(() => done(t), 700 * holdK); return; }
      const l = lines[k++], typed = Locals.say(l.by, l.text, t.id + ':' + mine + ':' + k + ':' + (++turn));
      if (t.meeting) Meeting.line(k);
      lineT = setTimeout(next, (typed + clamp(900 + l.text.length * 42, 1600, 5200)) * holdK);
    };
    /* the strip under a meeting: another line, or a pause (M1, 6) */
    if (t.meeting) Meeting.playing(t, lines.length, { go: n => { clearTimeout(lineT); k = clamp(n, 0, lines.length); next(); }, hold: () => clearTimeout(lineT) });
    lineT = setTimeout(next, 500 * holdK);
  }
  function done(t) {
    const ids = speakers(t, ex);
    Locals.hush(); Locals.release(ids);
    if (t.meeting) { heardIt(t.id); st.wait = Math.max(st.wait || 0, 30000 * holdK); save(); Meeting.over(t); }
    else if (replaying) {
      if (ex + 1 < replayTo) { ex++; phase = 'gather'; hurry = true; nearSince = 0; changedHere(); return; }
      replaying = false;
    } else { st.heard = Math.max(st.heard || 0, ex + 1); st.wait = rnd(gapMs[0], gapMs[1]); save(); }
    phase = 'idle'; hurry = false; act = null;
    changedHere();
  }
  function heardIt(id) { const t = talks().find(x => x.id === id); if (t && !t.heard) { t.heard = true; persistNow(); } }
  function stopPlay() { clearTimeout(lineT); if (act && act.meeting) Meeting.hide(); if (typeof Locals !== 'undefined') Locals.hush(); }
  function changedHere() { MapView.invalidate(); MapView.kick(); if (Bubble.openId() === 'cafe') Bubble.refresh(); if (panelOpen()) drawPanel(); }
  /* Go for a coffee: the camera comes close, and what is there to hear plays. */
  function coffee() {
    if (!built()) return;
    const t = sync();
    if (Bubble.openId() === 'cafe') MapView.deselect();
    const m = meetNow();
    if (!Locals.showing() && m) { heardIt(m.id); phase = 'idle'; act = null; changedHere(); Meeting.open(m.id); return; }
    if (!Locals.showing()) { if (t) { st.heard = t.exchanges.length; st.wait = 0; phase = 'idle'; save(); } openPanel(); changedHere(); return; }
    MapView.zoomOn('cafe', 4);
    if (phase === 'play') return;
    if (phase === 'gather') { hurry = true; return; }
    if (m) { gather(m, 0, performance.now(), true); return; }
    if (!t) { toast(emptyWords()); return; }
    const heard = st.heard || 0;
    if (!heard) { gather(t, 0, performance.now(), true); return; }   // the day's first, a little early
    act = t; replaying = true; replayTo = heard; ex = 0; phase = 'gather'; hurry = true; nearSince = 0;                       // what was said so far, again
    changedHere();
  }

  /* ---------- Claude writes it ---------- */
  let watch = null, brew = st.brew || null, failSaid = 0;
  const brewing = () => (watch && watch.state === 'writing') || (!!brew && Date.now() - brew.at < BREW_MS);
  function fromWatch(d, at, running) {
    const was = brewing();
    watch = d ? { folder: typeof d.folder === 'string' ? d.folder : '', state: d.state === 'writing' ? 'writing' : 'idle', last: d.last && typeof d.last === 'object' ? d.last : null, running: !!running } : null;
    const last = watch && watch.last;
    if (brew && last && last.at >= brew.at - 2000 && last.ok === false && failSaid !== last.at) {      // the run it asked for did not end well
      failSaid = last.at; brew = null; st.brew = null; save();
      toast('Claude did not write a new break: ' + (typeof last.error === 'string' && last.error ? last.error : 'its turn ended with nothing sent') + '.', 'error');
    }
    if (was !== brewing()) changedHere();
    Meeting.fromWatch();
    tellWatcher();
  }
  /* the hour and the model, for the watcher: t3/cafe.json, written when either changes and once a visit */
  let told = '';
  async function tellWatcher(force = false) {
    if (typeof ClaudeWork === 'undefined' || !ClaudeWork.folder() || (typeof T3 !== 'undefined' && T3.why())) return;
    const a = agent(), doc = { on: built(), hour: DB.city.cafeHour, provider: a.provider || 'claudeAgent', model: a.model, effort: a.effort };
    const sig = JSON.stringify(doc);
    if (sig === told && !force) return;
    told = sig;
    try { await ClaudeWork.write('t3/cafe.json', JSON.stringify({ app: 'nullovation-city', kind: 't3-cafe', version: 1, at: Date.now(), ...doc })); } catch (e) { told = ''; }
  }
  /* The model it is written on: the one picked in Settings, else the newest Sonnet T3 offers. */
  function agent() {
    const c = DB.city.cafeAgent, list = typeof T3 !== 'undefined' ? T3.AGENTS.filter(x => x.model) : [];
    const pick = list.find(x => x.model === c.model) || list.find(x => /sonnet/i.test(x.model)) || list[0];
    return { model: pick ? pick.model : c.model || 'claude-sonnet-5-6', provider: pick ? pick.provider : '', effort: c.effort, label: pick ? pick.short : T3.shortOf(c.model || 'claude-sonnet-5-6') };
  }
  async function askBreak() {
    if (!built()) return false;
    if (brewing()) { toast('Claude is already writing a new break.'); return false; }
    await writeContext();
    await tellWatcher(true);
    const id = await T3.askWatcher('cafe-ask', {}, 'cafe', 'so the cafe can ask Claude for a break', 't3-cafe-ask');
    if (!id) return false;
    brew = { at: Date.now(), id }; st.brew = brew; save();
    toast('Asked Claude for a new break. It takes a minute or two.');
    changedHere();
    return true;
  }
  /* A talk from Claude, through the inbox: its speakers found by name, kept as the newest. */
  function take(data) {
    const byName = new Map(DB.leaders.map(l => [leaderName(l).trim().toLowerCase(), l.id])), ids = new Set(DB.leaders.map(l => l.id));
    const exchanges = [];
    for (const e of Array.isArray(data.exchanges) ? data.exchanges : []) {
      const lines = [];
      for (const l of e && Array.isArray(e.lines) ? e.lines : []) {
        const who = l && typeof l.by === 'string' ? l.by.trim() : '', id = ids.has(who) ? who : byName.get(who.toLowerCase());
        if (id && typeof l.text === 'string' && l.text.trim()) lines.push({ by: id, text: l.text });
      }
      if (lines.length) exchanges.push({ lines });
    }
    const got = readTalks([{ id: 't' + Date.now().toString(36), at: Date.now(), exchanges, ...(brew ? { asked: true } : {}) }]);
    if (!got.length) return false;
    DB.city.cafeTalks = readTalks(talks().concat(got));
    brew = null; st.brew = null;
    persistNow();
    sync(); changedHere();
    return true;
  }
  /* a session of the watcher's run is the cafe's own: no building claims it, and nothing is said of it */
  const owns = s => /^#\s*Cafe (talk|meeting)/i.test((s && s.ask) || '') || (!!watch && !!watch.folder && !!s && ClaudeWork.pathKey(s.cwd) === ClaudeWork.pathKey(watch.folder));

  /* What Claude reads before it writes: the leaders and how each talks, what is going on in their buildings, and life in
     the city, all of it true. city/cafe.json, written with the city's summary. */
  function context(now = Date.now()) {
    const all = talks().filter(t => !t.meeting), since = all.length ? all[all.length - 1].at : now - 36 * 3600e3, day = 24 * 3600e3;
    const fin = milestonesFinished().filter(m => m.at >= since);
    const inLast = new Set(all.slice(-3).flatMap(t => t.exchanges.flatMap(e => e.lines.map(l => l.by))));
    const gus = typeof Gus !== 'undefined' ? Gus.report(now) : { overdue: 0, tasks: 0 };
    const building = p => {
      const done = p.todos.filter(t => t.done && (t.doneAt || 0) >= since), next = nextTask(p);
      const ended = (p.attacks || []).filter(a => a.end && a.end >= since && !a.thrown && a.tasks.some(x => x.merged));
      const lastDone = Math.max(0, ...p.todos.map(t => t.doneAt || 0));
      return { name: p.name, about: cutWord(p.description || '', 200),
        ...(fin.some(m => m.p === p) ? { milestonesFinished: fin.filter(m => m.p === p).map(m => m.m.name) } : {}),
        ...(ended.length ? { attacksEnded: ended.map(a => plural(a.tasks.filter(x => x.merged).length, 'task', 'tasks') + ' built at once and merged') } : {}),
        ...(done.length ? { finished: done.length, some: done.slice(-3).map(t => t.text) } : {}),
        ...(next ? { next: next.text } : { nothingOpen: true }),
        ...(typeof ClaudeWork !== 'undefined' && ClaudeWork.mapStatus(p).working ? { claudeAtWorkNow: true } : {}),
        ...(asleep(p, now) ? { asleep: true } : {}),
        ...(lastDone && now - lastDone > 7 * day ? { quietForDays: Math.floor((now - lastDone) / day) } : {}),
        ...(typeof Ghosts !== 'undefined' && Ghosts.hauntOf(p).length ? { ghostsRoundItsBlock: Ghosts.hauntOf(p).length } : {}),
        ...(done.length >= 2 && now - Math.max(...done.map(t => t.doneAt)) < day ? { lanternsOverIt: Math.min(12, done.filter(t => now - t.doneAt < day).length) } : {}),
      };
    };
    const leaders = DB.leaders.map(l => {
      const ps = leaderProjects(l), b = ps.map(building), busy = b.some(x => x.finished || x.milestonesFinished || x.attacksEnded || x.claudeAtWorkNow);
      return { name: leaderName(l), role: l.role || '', ...(positionsOf(l).length ? { regular: true, holds: positionsOf(l).map(id => positionOf(id).name) } : {}),
        howItTalks: l.talks || '', likely: busy ? 'high' : positionsOf(l).length ? 'some' : 'low', ...(inLast.has(l.id) ? {} : { notAtTheCafeLately: true }), buildings: b };
    });
    const ticks = DB.projects.flatMap(p => p.todos.filter(t => t.done && (t.doneAt || 0) >= since).map(t => new Date(t.doneAt).getHours()));
    const late = ticks.filter(hh => hh >= 22 || hh < 5).length;
    return { app: 'nullovation-city', kind: 'cafe-context', version: 1, written: new Date(now).toISOString(), cafe: name(),
      rules: { lines: TALK_MAX.lines, exchange: [2, 4], speakersFrom: 'leaders, by name, exactly' },
      leaders,
      streets: { overdueTasks: gus.overdue, tasksBetweenTheCityAndCleanStreets: gus.tasks, clean: !gus.tasks },
      city: { streetPartiesSince: fin.filter(m => m.p.todos.filter(t => t.milestoneId === m.m.id).length >= 2).map(m => m.p.name), saturday: new Date(now).getDay() === 6 },
      theOneWatching: { tasksFinishedSince: ticks.length, ...(ticks.length && late / ticks.length >= 0.5 ? { worksLateAtNight: true } : {}), ...(DB.city.away ? { awayUntil: DB.city.away } : {}), ...(ticks.length ? {} : { quietSinceTheLastTalk: true }) },
      lastTalk: all.length ? all[all.length - 1].exchanges.flatMap(e => e.lines.map(l => leaderName(getLeader(l.by) || { name: 'Someone' }) + ': ' + l.text)) : [] };
  }
  async function writeContext() {
    if (!built() || typeof ClaudeWork === 'undefined' || !ClaudeWork.folder()) return false;
    try { await ClaudeWork.write('city/cafe.json', JSON.stringify(context(), null, 1)); return true; } catch (e) { return false; }
  }

  /* ---------- on the map ---------- */
  /* its bubbles: a cup while a break waits for you, Claude's spark in a mug while Claude writes one */
  function marks(t) {
    const out = [];
    if (brewing() || Meeting.writing()) { const frame = Motion.still() ? 0 : Math.floor(t / 320) % 2; out.push({ kind: 'brew', color: 'claude', count: 0, icon: MUG[frame], text: '', frame }); }
    if (phase === 'gather' && !replaying && act) out.push(act.meeting ? { kind: 'meeting', color: 'cafe', count: 1, icon: Meeting.BUBBLE, text: '' } : { kind: 'cafe', color: 'cafe', count: 1, icon: CUP, text: '' });
    return out;
  }
  /* a piece of the cafe as it is lit now, through its shape: a table or a flower box, drawn again over whoever sits behind it */
  const masks = new Map(), cut = new Map();
  function piece(k) {
    const s = scene(), art = Art.get('g:cafe'), flip = DB.city.cafe.flip;
    if (!masks.has(k)) { const im = new Image(); im.src = s.pieces[k].url; masks.set(k, im); }
    const im = masks.get(k);
    if (!art || !art.base || !im.complete || !im.naturalWidth || art.h !== s.h) return null;
    const key = [k, ArtStyle.lightKey(), Light.t, +flip].join('|');
    if (cut.has(key)) return cut.get(key);
    const [c, g] = mkCanvas(s.w, s.h);
    if (flip) { g.translate(s.w, 0); g.scale(-1, 1); }
    g.drawImage(im, 0, 0); g.globalCompositeOperation = 'source-in'; g.drawImage(art.base, 0, 0);
    if (cut.size > 40) cut.clear();
    cut.set(key, c);
    return c;
  }
  function items(lay, moving) {
    if (!built() || !moving || !Locals.on()) return [];
    const guests = Locals.cafeItems();
    if (!guests.length) return guests;
    const s = scene(), c = DB.city.cafe, [X, Y] = MapView.plotTop(c.plot.u, c.plot.v), out = guests, lotA0 = Traffic.walk.lotA0;
    for (const [k, q] of Object.entries(s.pieces)) {
      const gx = c.flip ? s.w - q.ground[0] : q.ground[0], p = (gx - 127.5) / 30.625, r = (q.ground[1] - (s.h - 129.5)) / 15.3125;
      const i = lotA0(c.plot.u) + clamp((p + r) / 2, 0.02, 3.98), j = lotA0(c.plot.v) + clamp((r - p) / 2, 0.02, 3.98);
      const x0 = X - 64 + (c.flip ? s.w - q.x1 : q.x0) / 2, y0 = Y + 64 - s.h / 2 + q.y0 / 2;
      out.push({ kind: 'cafe-piece', i, j, key: i + j, box: { x0, x1: x0 + (q.x1 - q.x0) / 2, y0, y1: y0 + (q.y1 - q.y0) / 2 }, draw: () => { const cv = piece(k); if (cv) MapView.drawHalf(cv, X - 64, Y + 64 - s.h / 2); } });
    }
    return out;
  }

  /* ---------- planting it, and taking it down ---------- */
  function planted(t) {
    DB.city.cafe = readCafe({ plot: t, builtAt: Date.now() });
    persistNow(); MapView.invalidate(); Menu.refresh();
    toast(name() + ' is built. Your leaders start coming by.');
    tellWatcher(true); writeContext();
    return DB.city.cafe;
  }
  function build() {
    Panel.close();
    if (typeof Settings !== 'undefined' && Settings.isOpen && Settings.isOpen()) Settings.close();
    MapView.startSpecial(CAFE_NAME, 'cafe').then(ok => { if (ok) Menu.closeDrawer(); });
  }
  function takeDown() {
    if (!built()) return;
    const was = DB.city.cafe;
    Panel.close(); stopPlay(); phase = 'idle'; act = null;
    if (App.selectedId === 'cafe') MapView.deselect();
    DB.city.cafe = null;
    persistNow(); MapView.invalidate(); tellWatcher(true);
    toast(was.name + ' is taken down. Its conversations are kept.', '', { label: 'Undo', run: () => {
      if (built()) return;
      DB.city.cafe = was; tidySpecials(); persistNow(); MapView.invalidate(); tellWatcher(true);
    } });
  }
  const preview = (zoom = 2) => {
    const sc = MapView.previewScale(), art = MapView.genericPreview('cafe', sc);
    art.style.width = Math.round(art.width * zoom / sc) + 'px'; art.style.height = Math.round(art.height * zoom / sc) + 'px';
    return art;
  };
  /* The introduction (Round 1, E2, his note; its words Round 2, D2): what it does, then Build or Later. */
  function intro() {
    const kids = built()
      ? [h('button', { class: 'btn btn-accent', type: 'button', id: 'cafeShow', onclick: () => { Panel.close(); if (MapView.editing()) MapView.setEditing(false); MapView.select('cafe'); } }, 'Show it'),
        h('button', { class: 'btn btn-quiet', type: 'button', id: 'cafeDown', onclick: takeDown }, 'Take it down')]
      : [h('button', { class: 'btn btn-accent', type: 'button', id: 'cafeBuild', onclick: build }, 'Build'),
        h('button', { class: 'btn btn-quiet', type: 'button', id: 'cafeLater', onclick: () => Panel.close() }, 'Later')];
    Panel.open(CAFE_NAME, [h('div', { class: 'cafe-intro' },
      h('div', { class: 'cafe-intro-art' }, preview(2)),
      h('p', { class: 'cafe-intro-words' }, INTRO),
      built() ? h('p', { class: 'recap-range' }, 'It stands in your city. Move it in Edit City, like any building.') : null,
      h('div', { class: 'cafe-intro-acts' }, ...kids))], 'cr cafe-pop');
    const b = $('#cafeBuild') || $('#cafeShow'); if (b) b.focus();
  }
  /* Special buildings: the list, one for now. In Edit City's bar, and a fold in New project's picker (Round 2, D1). */
  function tile(onPick = intro) {
    return h('button', { class: 'special-card', type: 'button', 'data-id': 'cafe', onclick: () => onPick() },
      h('span', { class: 'pick-art' }, preview(2)), h('span', { class: 'pick-name' }, CAFE_NAME), h('span', { class: 'pick-foot' }, built() ? 'Built' : 'The leaders\u2019 place'));
  }
  function openList() {
    Panel.open('Special buildings', [h('p', { class: 'recap-range' }, 'Buildings that are no project. Each does something of its own in the city.'), h('div', { class: 'pick-grid special-grid' }, tile())], 'cr cafe-pop');
    const c = $('.special-card'); if (c) c.focus();
  }
  /* the fold in New project's picker */
  function pickerFold() {
    const box = h('div', { class: 'special-fold-body', hidden: true }, h('div', { class: 'pick-grid special-grid' }, tile(() => { Panel.close(); intro(); })));
    const btn = h('button', { class: 'btn btn-quiet btn-small special-fold', type: 'button', id: 'specialFold', 'aria-expanded': 'false', onclick: () => { const open = btn.getAttribute('aria-expanded') !== 'true'; btn.setAttribute('aria-expanded', String(open)); box.hidden = !open; } },
      iconEl('caret', 12), 'Special buildings');
    return h('section', { class: 'special-sec' }, btn, box);
  }

  /* ---------- its card, where a building has its status card ---------- */
  const hourWords = hm => { const [hh, m] = hm.split(':').map(Number), h12 = hh % 12 || 12; return h12 + (m ? ':' + String(m).padStart(2, '0') : '') + (hh < 12 ? ' AM' : ' PM'); };
  const emptyWords = () => 'Nobody has said anything yet. Claude writes every morning at ' + hourWords(DB.city.cafeHour) + ', or ask for a break now.';
  /* a first name, or the whole one when it starts with a title (Mr. Clockwork, General Cassius Bell) */
  const shortName = l => { const n = leaderName(l), w = n.split(' ')[0]; return /^(Mr|Mrs|Ms|Dr|General|Uncle|Aunt|Professor|Dame|Sir)\.?$/i.test(w) ? n : w; };
  const namesOf = ids => { const a = ids.filter(id => getLeader(id)).map(id => shortName(getLeader(id))); return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]; };
  function stateWords() {
    const t = cur(), heard = st.heard || 0;
    if (act && act.meeting) return phase === 'play' ? 'Your meeting is on.' : 'Your meeting is ready: ' + namesOf(speakers(act, 0)) + ' are sitting down.';
    if (Meeting.writing()) return Meeting.writingWords();
    if (brewing()) return 'Claude is writing a new break.';
    if (!t) return emptyWords();
    if (phase === 'gather' && !replaying && act) { const ids = speakers(act, ex); return 'A break is on: ' + namesOf(ids) + (ids.length === 1 ? ' has' : ' have') + ' something to say.'; }
    if (phase === 'play' || replaying) return 'They are talking now.';
    if (heard < t.exchanges.length) return 'Quiet for now. The next break comes in a while.';
    return 'You heard today\u2019s talk. Coffee plays it again.';
  }
  const actionBtn = (id, icon, label, title, run) => h('button', { class: 'btn btn-small', type: 'button', id, title, onclick: run }, iconEl(icon, 14), label);
  const SET_TIP = 'Settings: when Claude writes, its sign, and taking it down';
  /* fills the status card for the cafe; the button under it is Coffee, where a building has Enter */
  function card(el) {
    const tail = h('span', { class: 'tail', 'aria-hidden': 'true', html: iconSvg('tail', 24) });
    tail.style.color = 'var(--edge)'; tail.style.setProperty('--ic-o', 'var(--paper)');
    el.replaceChildren(
      h('button', { class: 'icon-btn b-close', type: 'button', 'aria-label': 'Close', html: iconSvg('close', 16), onclick: () => MapView.deselect() }),
      h('button', { class: 'icon-btn b-gear', id: 'cafeGear', type: 'button', 'aria-label': 'Settings', title: SET_TIP, html: iconSvg('gear', 16), onclick: openSettings }),
      h('h2', { class: 'b-title b-cafe-title', dir: 'auto' }, name()),
      h('p', { class: 'b-cafe-say', id: 'cafeState' }, stateWords()),
      h('div', { class: 'b-actions b-cafe-acts' },
        actionBtn('cafeBreak', 'claude', 'Break', 'Ask Claude for a new break now', () => askBreak()),
        actionBtn('cafeMeet', 'leader', 'Meeting', 'Call a meeting: you pick the topic and who comes', () => Meeting.form()),
        actionBtn('cafeTalks', 'chat', 'Conversations', 'What they said, today and before', () => openPanel())),
      tail);
    return tail;
  }
  /* its wheel of special actions (Round 2, A1a): right-click, F, or a long press */
  const actions = () => [
    { icon: 'cup', name: 'Coffee', title: 'Go for a coffee: zoom in and listen', run: coffee },
    { icon: 'claude', name: 'Break', title: 'Ask Claude for a new break now', run: () => askBreak() },
    { icon: 'leader', name: 'Meeting', title: 'Call a meeting: you pick the topic and who comes', run: () => Meeting.form() },
    { icon: 'chat', name: 'Conversations', title: 'What they said, today and before', run: () => openPanel() },
    { icon: 'gear', name: 'Settings', title: SET_TIP, run: openSettings }];

  /* ---------- Conversations: what they said, a talk a page ----------
     His task "Show the history in a better way": "why not make it arrows and you can flip one by one? like reports for
     example?". It opens on the newest; the day between the arrows is a list of every talk. */
  const panelOpen = () => !!$('#cafePanel');
  const dayWords = at => { const d = new Date(at), today = new Date(); const same = d.toDateString() === today.toDateString(); return (same ? 'Today' : d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' }).replace(',', '')) + ', ' + fmtTime(at); };
  function talkEl(t, newest) {
    if (t.meeting) return Meeting.el(t, true);
    const whole = !newest || !Locals.showing(), n = whole ? t.exchanges.length : Math.min(st.heard || 0, t.exchanges.length), left = t.exchanges.length - n;
    const sec = h('section', { class: 'cafe-talk', 'data-id': t.id }, t.asked ? h('p', { class: 'cafe-asked' }, 'A break you asked for') : null);
    t.exchanges.slice(0, n).forEach((e, k) => {
      const box = h('div', { class: 'cafe-ex' });
      for (const l of e.lines) {
        const who = getLeader(l.by);
        box.append(h('p', { class: 'cafe-line' }, who ? Leaders.face(who, 22) : h('span', { class: 'cafe-noface' }), h('span', { class: 'cafe-said', dir: 'auto' }, h('b', { class: 'cafe-who', style: who ? 'color:' + who.color : null }, who ? leaderName(who) : 'Someone who left'), ' ', l.text)));
      }
      sec.append(box);
    });
    if (left > 0) sec.append(h('p', { class: 'cafe-more' }, n ? plural(left, 'more break', 'more breaks') + ' to come.' : plural(left, 'break', 'breaks') + ' to come. Go for a coffee to hear the first.'));
    return sec;
  }
  const pct = v => (v < 0.1 ? 'under 0.1%' : (v < 10 ? Math.round(v * 10) / 10 : Math.round(v)) + '%');
  function usageWords() {
    const v = typeof Usage !== 'undefined' ? Usage.cafePart() : null;
    if (!v) return '';
    return v.share <= 0 ? 'The cafe has used nothing of Claude this week.' : 'The cafe is ' + pct(v.share) + ' of what Claude did this week' + (v.week != null ? ', ' + pct(v.week) + ' of your week' : '') + '.';
  }
  let shown = null;                                              // the talk in view by its id; null the newest, whichever that is
  const newestFirst = () => talks().slice().reverse();
  function flip(id) { const all = newestFirst(); shown = all.length && all[0].id === id ? null : id; drawPanel(true); }
  function nav(all, i) {
    const arrow = (id, words, to) => h('button', { class: 'icon-btn', type: 'button', id, 'aria-label': words, title: words, html: iconSvg('caretR', 10), disabled: !all[to], onclick: () => flip(all[to].id) });
    const back = arrow('cafePrev', 'The talk before', i + 1); back.style.transform = 'scaleX(-1)';
    return h('div', { class: 'px-nav cafe-nav' }, back,
      h('select', { id: 'cafePick', class: 'field px-pick', 'aria-label': 'Every talk', onchange: e => flip(e.target.value) }, all.map(t => h('option', { value: t.id, selected: t === all[i] }, dayWords(t.at) + (t.meeting ? ', meeting' : '')))),
      arrow('cafeNext', 'The talk after', i - 1));
  }
  function panelBody() {
    const all = newestFirst(); if (!all.length) return [h('p', { class: 'recap-range', id: 'cafePanelState' }, stateWords())];
    const i = Math.max(0, all.findIndex(t => t.id === shown));
    return [nav(all, i), h('div', { class: 'cafe-page' }, talkEl(all[i], all[i] === cur()))];
  }
  /* left and right flip too; on the list of days they stay the list's own */
  function flipKey(e) {
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight' || e.altKey || e.ctrlKey || e.metaKey || e.target.id === 'cafePick') return;
    const b = $(e.key === 'ArrowLeft' ? '#cafePrev' : '#cafeNext');
    if (b) { e.preventDefault(); b.click(); }                     // off at the ends, where a click does nothing
  }
  function openPanel() {
    if (Bubble.openId() === 'cafe') MapView.deselect();
    shown = null;
    Panel.open('Conversations', [h('div', { class: 'cafe-panel' + (talks().length ? ' cafe-paged' : ''), id: 'cafePanel' }, ...panelBody())], 'cr cafe-pop');
    $('#cafePanel').closest('.modal').addEventListener('keydown', flipKey);
  }
  /* drawn again: a flip starts at the page's top, news keeps the place; the focus stays on the arrow, or goes to the
     other one at an end */
  function drawPanel(flipped = false) {
    const box = $('#cafePanel'); if (!box) return;
    const page = box.querySelector('.cafe-page'), sc = page && !flipped ? page.scrollTop : 0, had = box.contains(document.activeElement) ? document.activeElement.id : '';
    box.classList.toggle('cafe-paged', talks().length > 0);
    box.replaceChildren(...panelBody());
    if (sc) box.querySelector('.cafe-page').scrollTop = sc;
    const el = had && $('#' + had);
    if (el) (el.disabled ? $(had === 'cafePrev' ? '#cafeNext' : '#cafePrev') : el).focus();
    if (had && !box.contains(document.activeElement)) box.closest('.modal').focus();
  }

  /* ---------- its own settings, behind the gear on its card ("its ok to have its own button") ---------- */
  function openSettings() {
    if (!built()) return;
    if (App.selectedId === 'cafe') MapView.deselect();
    const c = controls('cafeOwn'), use = usageWords();
    const talk = h('div', null, h('div', { class: 'cafe-set-row' }, h('label', { for: 'cafeOwnHour' }, 'Claude writes it at'), c.hour),
      h('div', { class: 'cafe-set-row' }, h('label', { for: 'cafeOwnModel' }, 'On'), c.model),
      Explain.line('cafe', WHEN), use ? h('p', { class: 'cafe-usage', id: 'cafeUsage' }, use) : null);
    const sec = h('section', null, h('div', { class: 'set-hrow' }, h('h3', { class: 'set-h' }, 'Its talk')), talk);
    Explain.mark(talk, 'cafe', 'its talk');
    Panel.open('Cafe settings', [h('div', { class: 'cafe-panel cafe-sets', id: 'cafeSettings' }, sec,
      typeof Marquee !== 'undefined' ? Marquee.panel(DB.city.cafe) : null,
      h('div', { class: 'cafe-down' }, h('button', { class: 'btn btn-quiet btn-small', type: 'button', id: 'cafeTakeDown', onclick: takeDown }, 'Take it down')))], 'cr cafe-pop');
  }

  /* ---------- Settings, T3: when Claude writes, and on what ---------- */
  const WHEN = 'Every morning, by itself, once T3 is open. A run while no Claude session is going starts your 5 hour session.';
  /* the hour, and the model with its effort as its bot, the same in Settings, T3 and in its own settings */
  let reopen = '';
  function controls(pre) {
    const list = T3.AGENTS.filter(x => x.model), efforts = T3.EFFORTS.filter(e => e.id !== 'low');
    const set = put => { put(); persistSoon(); tellWatcher(); if (Settings.isOpen()) Settings.refresh(); };   // the other place follows
    const hour = h('input', { type: 'time', id: pre + 'Hour', class: 'set-time', value: DB.city.cafeHour, 'aria-label': 'When Claude writes the cafe\u2019s talk', onchange: e => { const v = e.target.value; if (/^\d\d:\d\d$/.test(v)) set(() => { DB.city.cafeHour = v; }); } });
    const model = h('span', { class: 'bt-pick', id: pre + 'Bot' });
    arrowKeys(model, '.oc-folder-opt');
    const draw = (open, focus) => {
      const a = agent(), put = (x, stay) => {
        reopen = stay ? pre : '';                              // Settings draws its rows again: the list is open there too
        set(() => { DB.city.cafeAgent = { ...DB.city.cafeAgent, ...x }; });
        reopen = '';
        if (model.isConnected) draw(stay);
        const f = $('#' + pre + 'Bot ' + (stay ? '.oc-folder-opt.on' : '.bt-chip'));
        if (f) f.focus({ preventScroll: true });
      };
      const btn = Bots.button({ model: a.model, effort: a.effort }, { id: pre + 'Model', open, of: 'The model that writes it', words: a.label + (T3.effortName(a.effort) ? ', ' + T3.effortName(a.effort) : ''), name: a.label, onclick: () => draw(!open, open ? '.bt-chip' : '.oc-folder-opt.on') });
      model.replaceChildren(btn, ...(open ? [Bots.float(T3.agentCols({ keys: pre + '-', rows: list.map(x => ({ id: x.model, label: x.short, title: x.label })), on: a.model, efforts, effort: a.effort,
        onModel: m => put({ model: m }, true), onEffort: e => put({ effort: e }, false) }), btn, back => draw(false, back ? '.bt-chip' : ''))] : []));
      const f = focus && model.querySelector(focus);
      if (f) f.focus({ preventScroll: true });
    };
    draw(reopen === pre);
    return { hour, model };
  }
  function settingsRows() {
    if (!built()) return [];
    const c = controls('cafe');
    return [h('section', { class: 'set-group', id: 'cafeSet' }, h('h3', { class: 'set-h' }, name()),
      h('div', { class: 'cafe-set-row' }, h('label', { for: 'cafeHour' }, 'Claude writes its talk at'), c.hour, h('span', null, 'on'), c.model),
      h('p', { class: 'note' }, WHEN))];
  }

  function init() {
    tick();
    setInterval(() => { if (built() && !(typeof Locals !== 'undefined' && Locals.showing())) tick(); }, 1000);   // with no leaders on the map, the breaks still come
    window.addEventListener('storage', e => { if (e.key === KEY && e.newValue) { try { const r = JSON.parse(e.newValue); if (r && r.talk === st.talk && (r.heard || 0) > (st.heard || 0)) { st.heard = r.heard; st.wait = r.wait; } } catch (_) { /* the next one */ } } });
  }

  return {
    init, built, scene, name, calls, heardIt, dayWords, namesOf, folder: () => (watch && watch.running ? watch.folder : ''),
    root: () => { const m = watch && watch.folder.match(/^(.+)[\\/]cafe$/); return m && m[1].split(/[\\/]/).pop() === ClaudeWork.folderName() ? m[1] : ''; },      // the Claude folder's full path, which holds the cafe's; '' while nothing says it
    hurried: () => hurry, lastLine, tick, coffee, askBreak, take, owns, fromWatch, context, writeContext, tellWatcher,
    live, marks, items, planted, intro, openList, pickerFold, card, actions, openPanel, openSettings, settingsRows, brewing, agent,
    state: () => ({ phase, meeting: act && act.meeting ? act.id : null, ex, heard: st.heard || 0, wait: st.wait, talk: st.talk || null, replaying, brewing: brewing(), near: near() }),
    _test: {
      times: (first, gapMin, gapMax, hold = 1) => { firstMs = first; gapMs = [gapMin, gapMax]; holdK = hold; if (st.wait > first) st.wait = first; },
      reset: () => { stopPlay(); st = {}; brew = null; phase = 'idle'; act = null; save(); },
      wait: ms => { st.wait = ms; }, watch: d => { watch = d; },
    },
  };
})();
