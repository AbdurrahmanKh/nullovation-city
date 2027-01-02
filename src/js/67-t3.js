/* T3 Code (0.1.87, T3 Connection, Round 1): Open in Claude's T3 tile starts a T3 Code thread in the building's folder
   with the task already sent (A1, Sent for you), through a link per send (A1a). A web page cannot run a program, so a
   one-time setup on the PC (Settings, Links, T3 Code) adds the link type nullovation-t3: and the helper it runs. The
   city writes the send into the Claude folder as t3/send-<id>.json and follows a link that names only that file; the
   helper runs T3's own t3 thread start and writes what T3 said back as t3/<id>.done.json, which the city reads within
   a second: the building's leader says it was sent, with Open, which shows the thread in T3 (C2, now). So the Claude
   folder must be connected, with the city let to write there. The agent and model come from a pick kept per building,
   as its folder is (A2), and since 0.2.11 the effort, picked beside them. Which tiles the panel shows is a setting, T3 and Claude, T3 only or Claude only (A3, his
   note: "when you disable claude, only Copy stay"). A building with no folder link gets the tile greyed out, saying
   why (B1). The phone keeps Copy (D1). */
const T3 = (() => {
  const AGENT_KEY = 'nullovation-city:t3Agent';      // the agent and model picked in each building, in this browser
  const TILES_KEY = 'nullovation-city:openTiles';    // which tiles Open in Claude shows: both, t3 or claude
  const SETTLE_KEY = 'nullovation-city:t3Settle';    // '0' when ticking a task leaves its T3 threads as they are (0.1.98)
  const SUB = 't3', EVERY = 1000;
  let TAKE_MS = 15000, RUN_MS = 180000, BRING_MS = 12000;              // nobody took the send; no answer from T3 after it was taken
  /* What a send can name: T3's default first, the agent and model T3 starts a new thread with (T3's own setting, under
     Settings, Threads, or the project's own), then Claude's models. Since 1.0.13 (his task "The T3 option doesn't have
     the newest Claude Models 5.6", T3 New Models, Round 1) the models come from T3 itself: the watcher reads T3's list each
     minute and writes it into watch.json, so a new model needs no new city. One of each kind, the newest (A1), the
     strongest kind first: Fable, Opus, Sonnet, Haiku, a kind the city does not know yet last, in T3's order (A2, keeping
     Fable first as he put it on 5 December: "no new tag please. just list it here"). Claude only, since the city follows
     only Claude's threads (C1). Each model's efforts are the ones T3 offers for it. With no watcher, the last list seen in
     this browser, else the city's own (KNOWN). */
  const MODELS_KEY = 'nullovation-city:t3Models';    // the last list and defaults the watcher gave, in this browser
  const KIND_ORDER = ['fable', 'opus', 'sonnet', 'haiku'];
  const FIVE = ['low', 'medium', 'high', 'xhigh', 'max'];   // T3 lists Ultrathink as a sixth, but it is a word added to the message, not an effort
  const KNOWN = [                                     // as T3 v0.1.17 listed them on 24 December 2026, the newest of each
    { provider: 'claudeAgent', id: 'claude-fable-5-2', label: 'Claude Fable 5.2', efforts: FIVE, effort: 'medium' },
    { provider: 'claudeAgent', id: 'claude-opus-5-6', label: 'Claude Opus 5.6', efforts: FIVE, effort: 'medium' },
    { provider: 'claudeAgent', id: 'claude-sonnet-5-6', label: 'Claude Sonnet 5.6', efforts: FIVE, effort: 'medium' },
    { provider: 'claudeAgent', id: 'claude-haiku-5-5', label: 'Claude Haiku 5.5', efforts: FIVE, effort: 'medium' },
  ];
  const AGENTS = [
    { id: 'default', label: "T3's default", short: 'default', hint: "The agent and model T3 starts a new thread with, and its effort, as T3's settings say" },
  ];
  /* A model's kind and version, from its id: claude-opus-5-6 is Opus, 5.6. An id of another shape is a kind of its own. */
  function kindOf(id) {
    const m = /^claude-([a-z]+)((?:-\d+)*)/.exec(String(id || ''));
    return m ? { kind: m[1], version: m[2].split('-').filter(Boolean).map(Number) } : { kind: String(id || ''), version: [] };
  }
  const newer = (a, b) => { for (let i = 0; i < Math.max(a.length, b.length); i++) { const d = (a[i] || 0) - (b[i] || 0); if (d) return d > 0; } return false; };
  /* A model's short name, for a thread's line and the tile: "Opus 5.5", whether or not T3 still lists it. */
  function shortOf(model) {
    const k = kindOf(model);
    return k.version.length ? k.kind[0].toUpperCase() + k.kind.slice(1) + ' ' + k.version.join('.') : String(model || '');
  }
  const SLUG_RE = /^[A-Za-z0-9][A-Za-z0-9._:-]{0,79}$/;
  function readModels(list) {
    return (Array.isArray(list) ? list : []).filter(m => m && SLUG_RE.test(String(m.id)) && SLUG_RE.test(String(m.provider))).slice(0, 60).map(m => ({
      provider: String(m.provider), id: String(m.id), label: typeof m.label === 'string' && m.label.trim() ? m.label.trim().slice(0, 60) : 'Claude ' + shortOf(m.id),
      efforts: Array.isArray(m.efforts) ? m.efforts.filter(e => FIVE.includes(e)) : FIVE, effort: FIVE.includes(m.effort) ? m.effort : '',
      ultracode: m.ultracode !== false }));          // a watcher from before says nothing: offered, and the helper's answer tells
  }
  function pickModels(list) {
    const best = new Map();
    list.forEach((m, i) => { const k = kindOf(m.id), had = best.get(k.kind); if (!had || newer(k.version, had.v)) best.set(k.kind, { m, v: k.version, i }); });
    const rank = x => { const r = KIND_ORDER.indexOf(kindOf(x.m.id).kind); return r < 0 ? KIND_ORDER.length : r; };
    return [...best.values()].sort((a, b) => rank(a) - rank(b) || a.i - b.i).map(x => x.m);
  }
  let defaults = { global: null, projects: [] };    // T3's default model, for the PC and per project, as the watcher read them
  /* ---------- the Claude account (Claude Account, Round 1) ----------
     His task "Let me pick which Claude account the city uses": T3 can hold more than one Claude, each signed in to its
     own account, and he uses two, his own and his work one. One choice, by the names T3 gives them, in the Claude menu
     (71-usage.js; his word on the round: "The settings is too far away, I need somewhere to change it within reach").
     Everything the city starts follows it, since the helper reads the pick from t3/account.json when it starts a thread
     (on_account), and the model list is one of each kind from that account only. Until he picks, T3's first Claude, as
     before; a pick T3 no longer lists waits, the city on T3's first, and holds again once T3 lists it (p4). A thread that
     runs stays on its own account (p3). The city never moves the pick by itself. With one Claude there is no choice:
     account() is null and nothing here shows. The file is what a start really follows, so the watcher says it back in
     watch.json and the city shows that: a pick made in another window comes here too. */
  const ACCOUNT_KEY = 'nullovation-city:t3Account';   // the Claude account the city is on, as last picked or heard, in this browser
  let accounts = [], allModels = [], wroteAt = 0;     // T3's Claudes, every Claude's models, and when this window last wrote the pick
  const readAccounts = list => (Array.isArray(list) ? list : []).filter(a => a && SLUG_RE.test(String(a.id))).slice(0, 12)
    .map(a => ({ id: String(a.id), name: typeof a.name === 'string' && a.name.trim() ? a.name.trim().slice(0, 40) : String(a.id) }));
  const pickedAccount = () => { try { return localStorage.getItem(ACCOUNT_KEY) || ''; } catch (e) { return ''; } };
  const account = () => (accounts.length > 1 ? accounts.find(a => a.id === pickedAccount()) || accounts[0] : null);
  const accountName = id => (accounts.length > 1 && id ? (accounts.find(a => a.id === id) || {}).name || '' : '');
  /* ", on Work" after what a thread runs on, while T3 has two Claudes and the thread's own is known. */
  const onAccount = id => (accountName(id) ? ', on ' + accountName(id) : '');
  function fillAgents() {
    const a = account(), ms = pickModels(a ? allModels.filter(m => m.provider === a.id) : allModels);
    AGENTS.splice(1, AGENTS.length, ...ms.map(m => {
      const short = m.label.replace(/^Claude /, '');
      return { id: m.id, provider: m.provider, model: m.id, label: m.label, short, hint: 'Claude, in T3, on ' + short, efforts: m.efforts, effort: m.effort, ultracode: m.ultracode };
    }));
  }
  function setModels(list, defs, accts) {
    const all = readModels(list);
    if (!all.length) return false;
    allModels = all;
    accounts = readAccounts(accts).filter(a => all.some(m => m.provider === a.id));
    fillAgents();
    if (defs) defaults = readDefaults(defs);
    return true;
  }
  /* One account's models, one of each kind, as the list's rows: what a conversation that runs there can go on with. */
  const modelsOn = id => (accountName(id) ? pickModels(allModels.filter(m => m.provider === id)).map(m => ({ id: m.id, provider: m.provider, model: m.id, label: m.label, short: m.label.replace(/^Claude /, ''),
    hint: 'Claude, in T3, on ' + m.label.replace(/^Claude /, ''), efforts: m.efforts, effort: m.effort, ultracode: m.ultracode })) : AGENTS.filter(a => a.provider));
  function keepAccount(id) { try { if (id) localStorage.setItem(ACCOUNT_KEY, id); else localStorage.removeItem(ACCOUNT_KEY); } catch (e) { /* this visit only */ } }
  function accountMoved() {
    fillAgents();
    if (typeof Usage !== 'undefined') Usage.accountMoved();
    watchMoved();
    if (typeof Chat !== 'undefined') Chat.refresh();                    // a leader's box offers that account's models
  }
  /* His pick, at his click: kept here, and written for the helper. When the folder does not take it, the city stays on
     the one before, and says so. */
  async function setAccount(id) {
    const was = pickedAccount(), on = account();
    if (!accounts.some(a => a.id === id) || (on && on.id === id) || why()) return false;
    const at = wroteAt = Date.now();
    keepAccount(id); accountMoved();
    try { await ClaudeWork.write(SUB + '/account.json', JSON.stringify({ app: 'nullovation-city', kind: 't3-account', version: 1, at, account: id })); }
    catch (e) {
      if (wroteAt === at) { wroteAt = 0; keepAccount(was); accountMoved(); }
      toast('The Claude folder did not take it, so the city is still on ' + ((account() || {}).name || 'the account before') + '.', 'error');
      return false;
    }
    return true;
  }
  /* The watcher's word on the pick the helper reads. One written before this window's own pick is old. */
  function heardAccount(id, at) {
    if (at < wroteAt || id === pickedAccount() || (id && !SLUG_RE.test(id))) return;
    keepAccount(id); accountMoved();
  }
  /* A model with no effort named runs at its own, as T3 lists it. */
  const readSel = x => (x && SLUG_RE.test(String(x.model)) ? { provider: SLUG_RE.test(String(x.provider)) ? String(x.provider) : '', model: String(x.model),
    effort: FIVE.includes(x.effort) ? x.effort : (allModels.find(m => m.id === x.model) || {}).effort || '' } : null);
  function readDefaults(d) {
    return { global: readSel(d && d.global), projects: (d && Array.isArray(d.projects) ? d.projects : []).slice(0, 200)
      .map(x => x && typeof x.folder === 'string' && readSel(x) ? { folder: x.folder, ...readSel(x) } : null).filter(Boolean) };
  }
  (() => {                                            // the list last seen, else the city's own
    let kept = null;
    try { kept = JSON.parse(localStorage.getItem(MODELS_KEY) || 'null'); } catch (e) { kept = null; }
    if (!(kept && setModels(kept.models, kept.defaults, kept.accounts))) setModels(KNOWN);
  })();
  /* T3's default for a folder: the default of the T3 project that holds it, the deepest, else the PC's (T3's settings,
     Threads, Default model). Null when the watcher has not said, or T3 picks one by itself. */
  function defaultFor(folder) {
    const k = typeof ClaudeWork !== 'undefined' && folder ? ClaudeWork.pathKey(folder) : '';
    let best = null, len = -1;
    if (k) for (const x of defaults.projects) {
      const r = ClaudeWork.pathKey(x.folder);
      if (r && r.length > len && (k === r || k.startsWith(r.endsWith('\\') ? r : r + '\\'))) { best = x; len = r.length; }
    }
    return best || defaults.global;
  }
  const selName = s => (s ? (s.provider && !/^claude/i.test(s.provider) ? s.model : shortOf(s.model)) : '');
  /* An agent's name in the list and on its line; T3's default names its model between brackets, his word on 24
     December: "let the model show between () after the default". */
  function agentLabel(a, folder) {
    if (!a || a.provider) return a ? a.label : '';
    const d = defaultFor(folder);
    return a.label + (d ? ' (' + selName(d) + ')' : '');
  }
  function agentHint(a, folder) {
    if (!a || a.provider) return a ? a.hint : '';
    const d = defaultFor(folder), e = d && EFFORTS.find(x => x.id === d.effort);
    return a.hint + (d ? ': now ' + (d.provider && !/^claude/i.test(d.provider) ? d.model : 'Claude ' + shortOf(d.model)) + (e ? ' at ' + e.label : '') : '');
  }
  const TILES = [
    { value: 'both', label: 'T3 and Claude', hint: "The T3 tile first, then the Claude app's Chat, Cowork, Code and Terminal, and Copy" },
    { value: 't3', label: 'T3 only', hint: 'The T3 tile and Copy' },
    { value: 'claude', label: 'Claude only', hint: "The Claude app's Chat, Cowork, Code and Terminal, and Copy, with no T3 tile" },
  ];
  const TILE_NOTES = { both: "Open in Claude shows the T3 tile first, then the Claude app's tiles and Copy.",
    t3: "Open in Claude shows the T3 tile and Copy; the Claude app's tiles are off.", claude: "Open in Claude shows the Claude app's tiles and Copy, with no T3 tile." };

  /* ---------- the settings ---------- */
  function tiles() { try { const v = localStorage.getItem(TILES_KEY); return v === 't3' || v === 'claude' ? v : 'both'; } catch (e) { return 'both'; } }
  function setTiles(v) { try { if (v === 't3' || v === 'claude') localStorage.setItem(TILES_KEY, v); else localStorage.removeItem(TILES_KEY); } catch (e) { /* this visit only */ } }
  function settles() { try { return localStorage.getItem(SETTLE_KEY) !== '0'; } catch (e) { return true; } }
  function setSettles(v) { try { if (v) localStorage.removeItem(SETTLE_KEY); else localStorage.setItem(SETTLE_KEY, '0'); } catch (e) { /* this visit only */ } }
  /* ---------- T3 at work (0.2.9, his task "Animate T3 when its working", T3 at Work, Round 1, answered in the chat) ----------
     While Claude works on a task in T3, its row moves, in the project view and in All tasks: the T3 mark in one of six
     ways (Blink by default), the whole task in one of three (Work stripes by default), with Claude's drones round the
     mark (on by default), and a Working now group at the top of the building's tasks (off by default). Picked in
     Settings, T3, and kept in this browser. Nothing moves while Motion is Still (m-still, in style.css). */
  const LOOK_KEY = 'nullovation-city:t3Look';
  const MARKS = [
    { value: 'blink', label: 'Blink', hint: 'The mark dims and lights again, as the Claude dot on the status card does' },
    { value: 'orbit', label: 'Orbit', hint: "One pixel runs round the mark's square" },
    { value: 'ping', label: 'Ping', hint: 'A square ring pulses out of the mark and fades' },
    { value: 'shine', label: 'Shine', hint: 'A gold shine runs across the mark, then rests' },
    { value: 'dots', label: 'Typing dots', hint: 'Three dots under the mark light in turn' },
    { value: 'swap', label: 'Swap', hint: 'The T and the 3 trade their coral and pink' },
  ];
  const TASK_LOOKS = [
    { value: 'runner', label: 'Runner', hint: "A short coral light runs round the task's edge" },
    { value: 'stripes', label: 'Work stripes', hint: 'Faint stripes slide along the task, a work in progress sign' },
    { value: 'pulse', label: 'Pulse line', hint: "A coral heartbeat runs along the task's foot" },
  ];
  const LOOK_DEF = { mark: 'blink', task: 'stripes', drones: true, now: false };
  function look() {
    let v = {};
    try { v = JSON.parse(localStorage.getItem(LOOK_KEY) || '{}') || {}; } catch (e) { v = {}; }
    return { mark: MARKS.some(m => m.value === v.mark) ? v.mark : LOOK_DEF.mark, task: TASK_LOOKS.some(m => m.value === v.task) ? v.task : LOOK_DEF.task,
      drones: typeof v.drones === 'boolean' ? v.drones : LOOK_DEF.drones, now: typeof v.now === 'boolean' ? v.now : LOOK_DEF.now };
  }
  /* Kept as what differs from the defaults, so a default changed later reaches a browser that never picked. */
  function setLook(k, val) {
    const v = look(); v[k] = val;
    const keep = {};
    for (const x of Object.keys(LOOK_DEF)) if (v[x] !== LOOK_DEF[x]) keep[x] = v[x];
    try { if (Object.keys(keep).length) localStorage.setItem(LOOK_KEY, JSON.stringify(keep)); else localStorage.removeItem(LOOK_KEY); } catch (e) { /* this visit only */ }
    if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshThreads();
    if (typeof AllTasks !== 'undefined') AllTasks.refresh();
  }
  /* Claude's drone as the map draws it (drone() in 45-traffic.js), two rotor frames, at twice its size. */
  const DRONE = [['.r...r.', '.#####.', '#+++++#', '.##l##.', '...l...'], ['r.....r', '.#####.', '#+++++#', '.##l##.', '...l...']];
  const DRONE_FILL = { '#': '#A8584A', '+': '#F29A74', r: '#FFFFFF', l: '#FFE38A' };
  function pixSvg(rows, fill, scale) {
    let out = '';
    rows.forEach((r, y) => { for (let x = 0; x < r.length;) { const c = r[x]; if (!fill[c]) { x++; continue; } let x2 = x; while (x2 < r.length && r[x2] === c) x2++; out += `<rect x="${x}" y="${y}" width="${x2 - x}" height="1" fill="${fill[c]}"/>`; x = x2; } });
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${rows[0].length} ${rows.length}" width="${rows[0].length * scale}" height="${rows.length * scale}" shape-rendering="crispEdges" aria-hidden="true" focusable="false">${out}</svg>`;
  }
  /* with the new art (0.3.28), Claude's crew as the map draws them, the Visor: rotors over four frames, its eyes looking the way it flies */
  const droneHtml = k => ArtMore.more() ? (ArtMore.visorCss(), `<span class="t3-drone vis ${k}" data-lean="0"></span>`) : `<span class="t3-drone ${k}"><span class="f1">${pixSvg(DRONE[0], DRONE_FILL, 2)}</span><span class="f2">${pixSvg(DRONE[1], DRONE_FILL, 2)}</span></span>`;
  /* The mark while Claude works: the icon, its 3 in a color Swap can trade, what the picked way moves, the drones. */
  const workingMark = L => '<span class="t3-ic">' + iconSvg('t3', 12, 'var(--t3-three, var(--accent))') + '</span><span class="t3-fx"></span>'
    + (L.mark === 'dots' ? '<span class="t3-dots"><i></i><i></i><i></i></span>' : '')
    + (L.drones ? '<span class="t3-drones">' + droneHtml('d1') + droneHtml('d2') + '</span>' : '');
  /* The mark while the task waits on you: the drones parked by it in the city's waiting eyes, each with a ? over it, to
     hover there; with Drones off, one ? alone. */
  const ASK = ['.oooooo.', 'oo####oo', 'o##oo##o', 'ooooo##o', '..o###oo', '..o##oo.', '..oooo..', '..o##o..', '..oooo..'];
  const askSvg = () => pixSvg(ASK, { '#': '#EFB302', o: '#1A1628' }, 1).replace('<svg ', '<svg class="t3-q" ');
  const parkedMark = L => '<span class="t3-crew">' + (L.drones ? [1, 2].map(() => '<span class="t3-park">' + askSvg() + droneHtml('parked') + '</span>').join('') : askSvg()) + '</span>'
    + '<span class="t3-ic">' + iconSvg('t3', 12) + '</span>';
  /* Whether Claude works on the task in T3 now: its mark says working, and it is not ticked. */
  function isWorking(p, t) { const th = latest(t); return !!(p && t && th && th.env && !t.archived && !isTicked(t) && stateOf(p, t) === 'working'); }
  /* Whether it waits on you (his task "Stop the working animation on a task that waits for me", built from its mocks,
     yellow 3): Claude asks in its thread or needs your OK there, its wizard round has questions open, or a running
     attack says it needs you, a hand-back with nothing asked aside. Its look then stops and turns yellow, and goes while
     the mouse is on the row (style.css). */
  function waitsOnYou(p, t) {
    const th = latest(t);
    if (!p || !t || !th || !th.env || t.archived || isTicked(t)) return false;
    const st = stateOf(p, t);
    if (st === 'working') return false;
    if (st === 'waiting' || st === 'approval') return true;
    const attack = typeof Attack !== 'undefined' ? Attack.waitsOn(p, t) : null;
    if (attack !== null) return attack;
    return st !== 'failed' && !!t.round && !(typeof News !== 'undefined' && (News.roundDone(t) || News.isLater(t))) && !roundState(t).done;
  }
  /* A row of the task, in the project view or All tasks, wears how the whole task moves while Claude works on it, or
     the same look still and yellow while it waits on you. */
  const ROW_CLASSES = ['t3-working', 't3-waits', ...TASK_LOOKS.map(x => 't3t-' + x.value)];
  function dressRow(li, p, t) {
    const on = isWorking(p, t), waits = !on && waitsOnYou(p, t);
    li.classList.remove(...ROW_CLASSES);
    if (on || waits) { li.classList.add(on ? 't3-working' : 't3-waits', 't3t-' + look().task); inStep(); }
    return on;
  }
  /* ---------- in step, and Claude's drones at random (0.2.18, his task "Drones in task list are cut") ----------
     While Claude works, the city draws a task's mark again each time Claude's hooks or T3 report, every 1 to 3 seconds,
     and All tasks draws every row again. Until 0.2.17 each drawing started what moves over, so both drones jumped back
     to the start of their loops at the same moment. Now what moves in CSS keeps the page's clock (each animation starts
     at its origin), so a row or a mark drawn again carries on where the last one was. The drones fly at random, as
     Claude's crew do round a building on the map: each to a spot round the mark, a hover with a bob of a pixel, then on
     (picked from a mock, "B"). The browser flies each leg itself; the page wakes once a leg, about once a second a
     drone. A drone is kept by where it shows (a building's tasks, Working now, All tasks, the sample) and its task, so
     one drawn again picks up where it was. Out of view, on Still or with the system's reduced motion, a drone stops at
     the end of its leg, and flies on once it shows again. */
  const IN_STEP = /^(t3-|claude-pulse$)/;
  let stepAsk = 0;
  function inStep() {
    if (stepAsk) return;
    stepAsk = requestAnimationFrame(() => {               // before the frame is drawn, so a mark drawn again shows in place
      stepAsk = 0;
      for (const a of document.getAnimations()) {
        if (typeof CSSAnimation === 'undefined' || !(a instanceof CSSAnimation) || a.startTime === 0 || !IN_STEP.test(a.animationName)) continue;
        const el = a.effect && a.effect.target;
        if (el && el.closest && el.closest('.t3-open.working, .t3-working, .t3-open.parked, .lc-work')) a.startTime = 0;
      }
      for (const box of document.querySelectorAll('.t3-open.working .t3-drones, .t3-open.parked .t3-crew')) launch(box);
      prune();
    });
  }
  /* What starts later, as a tab of Settings shown, or Still turned off, falls in step, and its drones fly on. */
  document.addEventListener('animationstart', e => { if (IN_STEP.test(e.animationName)) inStep(); }, true);
  const AREA = { x0: -58, x1: 18, y0: -13, y1: 2 };       // round the mark, in px from its middle: where its loops flew until 0.2.17
  const crew = new Map();                                 // a drone by where it shows, its task and which: { x, y, leg, el, anim, at }
  let legs = 0;                                           // the legs begun, for the tests
  const rnd = (a, b) => a + Math.random() * (b - a);
  const tr = (x, y) => `translate(${x}px, ${y}px)`;
  const flies = el => !!(el && el.isConnected && !reducedMotion() && !el.closest('.m-still') && (el.checkVisibility ? el.checkVisibility() : el.offsetParent !== null));
  const placeOf = box => box.closest('#allTasks') ? 'at' : box.closest('.pv-now') ? 'now' : box.closest('.t3-sample') ? 'sample' : 'pv';
  /* A drone parked by a waiting task's mark (with its ?) hovers in its place, drifting a couple of pixels. */
  const HOVER = { x0: -2, x1: 2, y0: -2, y1: 1 };
  function launch(box) {
    const park = box.classList.contains('t3-crew');
    const btn = box.closest('.t3-open'), where = (park ? 'parked:' : '') + placeOf(box) + ':' + ((btn && btn.dataset.task) || '');
    box.querySelectorAll(park ? '.t3-park' : '.t3-drone').forEach((el, i) => {
      let d = crew.get(where + ':' + i);
      if (d && d.el === el && d.anim) return;             // flying already
      if (!d) { d = { park, x: park ? 0 : Math.round(rnd(AREA.x0, AREA.x1)), y: park ? 0 : Math.round(rnd(AREA.y0, AREA.y1)), leg: null, el: null, anim: null, at: 0 }; crew.set(where + ':' + i, d); }
      if (d.anim && d.el !== el) { d.anim.onfinish = null; d.anim.cancel(); d.anim = null; }   // the last drawing's flight
      d.el = el; d.at = performance.now();
      if (!flies(el)) { el.style.transform = tr(...posOf(d)); return; }
      if (d.leg) fly(d); else nextLeg(d, true);
    });
  }
  function posOf(d) {                                     // where it is now on its leg
    const L = d.leg;
    if (!L || L.kind !== 'fly') return [d.x, d.y];
    const k = Math.min(1, Math.floor(Math.max(0, performance.now() - L.t0) / L.dur * L.steps) / L.steps);
    return [Math.round(L.fx + (L.tx - L.fx) * k), Math.round(L.fy + (L.ty - L.fy) * k)];
  }
  function spot(d) {                                      // a spot round the mark, 14 px away at least; parked, by where it is
    if (d.park) return [Math.round(rnd(HOVER.x0, HOVER.x1)), Math.round(rnd(HOVER.y0, HOVER.y1))];
    for (let n = 0; n < 20; n++) {
      const x = Math.round(rnd(AREA.x0, AREA.x1)), y = Math.round(rnd(AREA.y0, AREA.y1));
      if (Math.hypot(x - d.x, y - d.y) >= 14) return [x, y];
    }
    return [AREA.x0 + AREA.x1 - d.x, d.y];
  }
  function nextLeg(d, first = false) {
    const L = d.leg;
    if (L) { d.x = L.tx; d.y = L.ty; }
    d.anim = null;
    if (!flies(d.el)) { if (d.el) d.el.style.transform = tr(d.x, d.y); return; }   // waits where it is, until it shows
    if (!d.park) legs++;
    const now = performance.now();
    if (first || !L || L.kind === 'fly') d.leg = { kind: 'hold', fx: d.x, fy: d.y, tx: d.x, ty: d.y, t0: now, dur: first ? rnd(0, 1500) : rnd(400, 1500) };
    else {
      const [tx, ty] = spot(d), dist = Math.hypot(tx - d.x, ty - d.y);
      const steps = Math.max(1, Math.round(dist));
      d.leg = { kind: 'fly', fx: d.x, fy: d.y, tx, ty, t0: now, dur: d.park ? steps * rnd(140, 220) : dist / rnd(20, 30) * 1000, steps };   // 20 to 30 px a second, a pixel a step; parked, 5 to 7
    }
    fly(d);
  }
  function fly(d) {
    const L = d.leg;
    if (d.anim) { d.anim.onfinish = null; d.anim.cancel(); }
    /* a parked one steps from whole pixel to whole pixel, so it stays sharp as it drifts */
    const at = i => tr(Math.round(L.fx + (L.tx - L.fx) * i / L.steps), Math.round(L.fy + (L.ty - L.fy) * i / L.steps));
    const drift = L.kind === 'fly' && d.park;
    const kf = drift ? Array.from({ length: L.steps + 1 }, (_, i) => ({ transform: at(i), easing: 'steps(1, end)' }))
      : L.kind === 'fly' ? [{ transform: tr(L.fx, L.fy) }, { transform: tr(L.tx, L.ty) }]
      : [{ transform: tr(L.fx, L.fy), easing: 'steps(1, end)' }, { transform: tr(L.fx, L.fy - 1), offset: 0.3, easing: 'steps(1, end)' }, { transform: tr(L.fx, L.fy), offset: 0.65 }, { transform: tr(L.fx, L.fy) }];
    if (d.el.classList.contains('vis')) d.el.dataset.lean = L.kind === 'fly' ? String(Math.sign(L.tx - L.fx)) : '0';
    const a = d.el.animate(kf, { duration: L.dur, easing: L.kind === 'fly' && !drift ? `steps(${L.steps}, end)` : 'linear', fill: 'forwards' });
    a.currentTime = Math.min(L.dur, performance.now() - L.t0);   // a drone drawn again picks up where its leg is
    a.onfinish = () => { if (d.anim === a) nextLeg(d); };
    d.anim = a;
  }
  function prune() {                                      // drones whose row has been gone a minute
    const t = performance.now();
    for (const [k, d] of crew) if (!(d.el && d.el.isConnected) && t - d.at > 60e3) { if (d.anim) { d.anim.onfinish = null; d.anim.cancel(); } crew.delete(k); }
  }
  const crewNow = () => [...crew].map(([k, d]) => ({ key: k, x: d.x, y: d.y, kind: d.leg && d.leg.kind, ends: d.leg ? d.leg.t0 + d.leg.dur : 0, flying: !!d.anim, shown: !!(d.el && d.el.isConnected) }));
  /* Settings, T3: a task row as the picks make it, which moves as the real ones do. */
  function sample() {
    const L = look();
    inStep();
    return h('ul', { class: 'tasks t3-sample', 'aria-hidden': 'true' },
      h('li', { class: 'task t3-working t3t-' + L.task },
        h('input', { type: 'checkbox', class: 'cb', tabindex: '-1', disabled: true }),
        h('span', { class: 'task-title' }, 'A task Claude works on'),
        h('span', { class: 'icon-btn t3-open working t3m-' + L.mark, html: workingMark(L) })));
  }

  function saved() { try { const v = JSON.parse(localStorage.getItem(AGENT_KEY) || '{}'); return v && typeof v === 'object' ? v : {}; } catch (e) { return {}; } }
  /* A pick that T3 no longer lists takes the newest of its kind (B2), so a building on Opus 5.5 is on Opus 5.6 once
     Opus 5.6 comes (B1: "Moves to Opus 5.6 by itself"); a kind T3 no longer has at all falls back to T3's default. */
  function resolve(id) {
    if (!id || id === AGENTS[0].id) return AGENTS[0];
    const k = kindOf(id).kind;
    return AGENTS.find(a => a.id === id) || AGENTS.find(a => a.provider && kindOf(a.id).kind === k) || AGENTS[0];
  }
  /* A building starts on T3's default; who starts on something of its own says so (starts: { agent, effort }), as the
     secretary does, and there a pick of T3's default is kept like any other. */
  const agentOf = p => resolve(p ? saved()[p.id] || (p.starts && p.starts.agent) || '' : '');
  function keepAgent(p, id) {
    if (!p) return;
    const v = saved();
    if (id && (id !== AGENTS[0].id || p.starts) && AGENTS.some(a => a.id === id)) v[p.id] = id; else delete v[p.id];
    try { localStorage.setItem(AGENT_KEY, JSON.stringify(v)); } catch (e) { /* this visit only */ }
  }
  /* How hard Claude thinks on a new thread (0.2.11, T3 Models and Effort, Round 1): T3's levels, picked beside the model in
     the agent list (E1), kept per building as the model is, Extra high until another is picked (E2). T3 takes an effort
     only with a model named, so on T3's default T3 keeps the one its settings give, and the pick waits greyed (E3). A
     thread gone on in keeps its own. T3 also lists Ultrathink, but it is no level, only a word at a message's start, so
     the city leaves it out (Ultra Think is not a thing, Round 1, A1). */
  const EFFORT_KEY = 'nullovation-city:t3Effort';     // the effort picked in each building, in this browser
  const EFFORTS = [                                   // T3's own, in its order; a thread keeps one of THREAD_EFFORTS (20-model.js)
    { id: 'low', label: 'Low', hint: 'Thinks least, answers quickest' },
    { id: 'medium', label: 'Medium', hint: 'Thinks a little more' },
    { id: 'high', label: 'High', hint: 'Thinks it through' },
    { id: 'xhigh', label: 'Extra high', hint: 'Thinks harder: where a building starts' },
    { id: 'max', label: 'Max', hint: 'Thinks as long as it needs' },
  ];
  const EFFORT_DEF = 'xhigh', effortStart = p => (p && p.starts && p.starts.effort) || EFFORT_DEF;
  function savedEfforts() { try { const v = JSON.parse(localStorage.getItem(EFFORT_KEY) || '{}'); return v && typeof v === 'object' ? v : {}; } catch (e) { return {}; } }
  /* The efforts a model takes are the ones T3 offers for it (1.0.13); the building keeps its pick where the model offers
     it, else Extra high, else the model's own default. A model T3 gives no effort for takes none. */
  const effortsOf = a => (a && a.provider && Array.isArray(a.efforts) ? EFFORTS.filter(x => a.efforts.includes(x.id)) : EFFORTS);
  function effortOf(p, a) {
    a = a || agentOf(p);
    const list = effortsOf(a), want = p ? savedEfforts()[p.id] : '';
    return list.find(x => x.id === want) || list.find(x => x.id === effortStart(p)) || list.find(x => x.id === EFFORT_DEF) || list.find(x => x.id === a.effort) || list[0] || null;
  }
  function keepEffort(p, id) {
    if (!p) return;
    const v = savedEfforts();
    if (id && id !== effortStart(p) && EFFORTS.some(x => x.id === id)) v[p.id] = id; else delete v[p.id];
    try { localStorage.setItem(EFFORT_KEY, JSON.stringify(v)); } catch (e) { /* this visit only */ }
  }
  /* A thread started on Ultrathink before the city left it out still says so. */
  const effortName = id => (id === 'ultrathink' ? 'Ultrathink' : (EFFORTS.find(x => x.id === id) || {}).label || '');
  /* Ultracode (A2): T3's switch beside the effort, at any level, which has Claude plan many agents for the work. Ticked
     for a building, it lasts for one send (A2b: "Off again after the send"), and is kept nowhere. */
  const codeOn = new Set();
  const offersCode = a => !!(a && a.provider && a.ultracode !== false);
  const ultracodeOf = (p, a) => !!p && codeOn.has(p.id) && offersCode(a || agentOf(p));
  /* Why a send cannot go now, or '' when it can: it goes through the Claude folder, which the city must be let to
     write in. */
  function why() {
    if (typeof ClaudeWork === 'undefined') return 'T3 sends go through the Claude folder';
    if (ClaudeWork.folder()) return '';
    if (ClaudeWork.state() === 'unsupported') return 'T3 sends go through the Claude folder, which works in Chrome and Edge';
    return 'T3 sends go through the Claude folder: connect it in Settings, Links, and let the city write there';
  }

  /* ---------- a send ---------- */
  /* A link T3 does not know starts it, or brings its window to the front as it was left (read in T3 v0.1.18's code);
     t3code://new, which Open T3 followed until then, starts an empty chat every time. */
  const T3_WINDOW = 't3code://open';
  const threadHref = (env, thread) => 't3code://threads/' + encodeURIComponent(env) + '/' + encodeURIComponent(thread);
  function follow(href) { const a = h('a', { href, hidden: true }); document.body.append(a); a.click(); a.remove(); }
  const newId = () => Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10);
  const pending = new Map();                          // id -> { p, title, at, test, taken }
  let timer = 0;

  /* ---------- a task's threads (0.1.90, City as My Terminal, Round 1, A1) ---------- */
  /* Every task keeps the threads its sends started (t.threads, read by readThreads in 20-model.js), so Build it goes on
     in the task's thread, Think's included, and Open on the task, its row and its leader's news reaches it. A thread
     started in T3 itself belongs to no task (A2) until it is linked: by hand, with Link a thread in the task panel, or
     by Claude when he asks for it (Linking threads, below). The one that added a task is only its origin (isOrigin):
     never its T3, so latest, where the task goes on and whose work it shows, leaves it out; only originEl says it. */
  const threadsOf = t => (t && Array.isArray(t.threads) ? [...t.threads].sort((a, b) => b.last - a.last) : []);
  const latest = t => threadsOf(t).find(th => !isOrigin(th)) || null;
  const originOf = t => threadsOf(t).find(isOrigin) || null;
  /* ---------- what the watcher sees (0.1.93, T3 Connection Research, Round 2, W2) ---------- */
  /* The watcher, a small program the T3 setup starts at sign-in (W2a), writes Claude's T3 threads into the Claude
     folder as t3/watch.json every few seconds while T3 is open: each thread's state, its folder, its latest message,
     and what it asks while it waits. The city reads it every 3 seconds, as it reads Claude's hooks. It is live while
     written in the last 90 seconds (the watcher writes at least every 30). */
  const WATCH_EVERY = 3000, WATCH_STALE = 90e3;
  let watched = null, watchT = 0, watchRead = null;
  /* The watcher stopped: its file has gone unwritten for WATCH_STALE, and the city has seen it so for STOPPED_MS, so a
     long look of its own, or a PC just awake, is not taken for one. */
  const STOPPED_MS = 60e3;
  let staleAt = 0, heardAs = '';
  const stopped = () => !!watched && !watchLive() && !!staleAt && Date.now() - staleAt > STOPPED_MS;
  /* One read at a time: whoever asks while one is under way waits for that one. */
  const readWatch = () => watchRead || (watchRead = watchOnce().finally(() => { watchRead = null; }));
  async function watchOnce() {
    clearTimeout(watchT);
    if (typeof ClaudeWork !== 'undefined' && ClaudeWork.folder() && !document.hidden) {
      let d = null, moved = false;
      try { d = JSON.parse(await ClaudeWork.read(SUB + '/watch.json')); } catch (e) { d = null; }
      if (d && d.app === 'nullovation-city' && d.kind === 't3-watch' && typeof d.at === 'number') {
        const threads = Array.isArray(d.threads) ? d.threads.filter(x => x && typeof x.id === 'string').map(bgWaits) : [];
        /* an attack's state and the folder checks for its popup (1.0.0), from a watcher that runs attacks */
        const attacks = Array.isArray(d.attacks) ? d.attacks.filter(x => x && typeof x.id === 'string' && Array.isArray(x.tasks)) : [];
        const folders = d.folders && typeof d.folders === 'object' ? d.folders : null;
        const looks = Array.isArray(d.looks) ? d.looks.filter(x => x && typeof x.id === 'string' && typeof x.attack === 'string' && typeof x.key === 'string') : [];      // the reviews of everything together, and those asked for by hand
        const branches = Array.isArray(d.branches) ? d.branches.filter(x => x && typeof x.branch === 'string' && typeof x.folder === 'string') : [];   // what waits on the branches attacks left (1.0.21)
        /* T3's models and its default, from a watcher since 1.0.13: the list follows T3, and is kept for when it is away */
        const models = Array.isArray(d.models) ? d.models : null, defs = d.defaults && typeof d.defaults === 'object' ? d.defaults : null;
        const accts = Array.isArray(d.accounts) ? d.accounts : null;          // T3's Claudes, from a watcher that knows them (Claude Account, Round 1)
        const msig = JSON.stringify([models, defs, accts]);
        const was = JSON.stringify([accounts, account()]);
        if (models && (!watched || watched.msig !== msig) && setModels(models, defs || {}, accts)) {
          try { localStorage.setItem(MODELS_KEY, JSON.stringify({ at: d.at, models, defaults: defs || {}, ...(accts ? { accounts: accts } : {}) })); } catch (e) { /* this visit only */ }
        }
        const claudes = JSON.stringify([accounts, account()]) !== was;       // T3 lists another Claude, or one fewer: the usage shown is the right one's
        const heard = accts && typeof d.account === 'string' ? [d.account, typeof d.accountAt === 'number' ? d.accountAt : 0] : null;
        const sig = JSON.stringify([d.running, d.error || '', d.organizeError || '', threads, attacks, looks, folders, branches, msig, [d.looking, d.going, d.letting, d.tuning, d.reviewing, d.several, d.ultracode, d.committing, d.readFirst, d.waving, d.stopping, d.answering, d.chats, d.files, d.docs, d.pictures, d.tracks, d.leaving, d.oneClick, d.setup, d.updating, d.updated, d.updateFailed, d.skill, d.sendsLater, d.later, d.laterSent, d.secretary]]);
        moved = !watched || watched.sig !== sig;
        watched = { at: d.at, setup: d.setup, running: !!d.running, error: typeof d.error === 'string' ? d.error : '', t3: typeof d.t3 === 'string' ? d.t3 : '', threads, sig,
          byId: new Map(threads.map(x => [x.id, x])), organizes: d.organizes === 1, organizeError: typeof d.organizeError === 'string' ? d.organizeError : '',
          attacking: d.attacking === 1, going: d.going === 1, letting: d.letting === 1, tuning: d.tuning === 1, using: d.using === 1, reviewing: d.reviewing === 1, looking: d.looking === 1, several: d.several === 1, ultracode: d.ultracode === 1, committing: d.committing === 1, readFirst: d.readFirst === 1, waving: d.waving === 1, pulling: d.pulling === 1, leaving: d.leaving === 1, stopping: d.stopping === 1, answering: d.answering === 1, chats: d.chats === 1, files: d.files === 1, pictures: d.pictures === 1, docs: d.docs === 1, tracks: d.tracks === 1, oneClick: d.oneClick === 1, attacks, looks, folders, branches, env: threadSlug(d.env), msig };
        organized(Array.isArray(d.organized) ? d.organized : []);
        if (typeof ClaudeInbox !== 'undefined' && Array.isArray(d.commits)) ClaudeInbox.madeByHand(d.commits);   // a commit you made yourself leaves the card
        /* setups that update themselves: whether this watcher takes a newer one, which it took this week, and what stopped a try */
        const ups = k => (Array.isArray(d[k]) ? d[k].filter(x => x && typeof x.id === 'string' && typeof x.at === 'number') : []);
        watched.updates = d.updating === 1 ? { done: ups('updated').filter(x => typeof x.to === 'number'), failed: ups('updateFailed').filter(x => typeof x.setup === 'number' && typeof x.why === 'string') } : null;
        watched.skill = d.skill && typeof d.skill.version === 'string' && typeof d.skill.at === 'number' ? d.skill : null;   // the city's skill on claude.ai
        watched.sendsLater = d.sendsLater === 1;                             // it holds a message for its hour (76-later.js)
        watched.later = { waits: laterRows(d.later), sent: (Array.isArray(d.laterSent) ? d.laterSent : []).filter(x => x && typeof x.id === 'string' && typeof x.thread === 'string' && typeof x.at === 'number') };
        watched.cafe = d.cafe === 1;                                         // it writes the cafe's talks
        watched.secretary = d.secretary && typeof d.secretary.folder === 'string' ? { folder: d.secretary.folder.slice(0, 400), key: str(d.secretary.key, 20), knows: d.secretary.knows && typeof d.secretary.knows.at === 'number' ? d.secretary.knows : null } : null;      // it knows the secretary: her folder, the key that calls her from any window, and when what she knows of the city last came in
        if (typeof Cafe !== 'undefined') Cafe.fromWatch(d.cafe === 1 ? d.cafeState || {} : null, d.at, !!d.running);
        if (typeof Usage !== 'undefined') { Usage.fromWatch(d.usage); if (claudes) Usage.accountMoved(); }     // how much of Claude is used (1.0.18)
        if (heard) heardAccount(...heard);
        if (moved) { fillKept(); keepSettled(threads); }
      }
      staleAt = watchLive() ? 0 : staleAt || Date.now();
      const as = watchLive() ? 'live' : stopped() ? 'stopped' : 'stale';     // gone quiet, or heard again with nothing new: what it says shows otherwise
      if (moved || (watched && as !== heardAs)) { heardAs = as; watchMoved(); }
      if (typeof Secretary !== 'undefined') Secretary.called();           // her key, pressed in another window
    }
    watchT = setTimeout(readWatch, WATCH_EVERY);
  }
  setTimeout(readWatch, 1500);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { readWatch(); readChats(); } });
  const watchLive = () => !!watched && Date.now() - watched.at < WATCH_STALE;
  /* The number of the T3 setup that runs on this PC (Setups), as its watcher says it: 0 from one that says none, null
     while no watcher is heard from. */
  const setupHere = () => (watchLive() ? watched.setup || 0 : null);
  /* What the watcher says of setups that update themselves (Setups): null from one that takes none, or none heard from. */
  const updates = () => (watchLive() ? watched.updates : null);
  /* The city's skill as claude.ai has it, as this PC last saw it: { version, at, github }, null with no word of it. */
  const skillHere = () => (watchLive() ? watched.skill || null : null);
  /* Whether a thread is an attack's merge chat, as the watcher knows its attacks. */
  const mergeChat = id => !!id && !!watched && watched.attacks.some(a => a.merge && a.merge.thread === id);
  /* Claude waiting on a command it started, the tests, is at work (his task "The Yellow T3 when its running test should
     look like its working too": "its working and not to be interrupted"). T3 lists such a thread as waiting, as it
     lists one waiting on you, and its own window says Working; the watcher tells them apart by T3's count of what
     waits for you, and writes the first as running with bgWait. A watcher from before wrote no count (pending) and took
     every waiting thread with no question for an approval: one with a command still pending is read as at work here
     too, so the task's row, its thread's words and the Attack panel say so with it. */
  function bgWaits(x) {
    if (x.status !== 'waiting' || x.pending != null || !(x.background > 0) || (Array.isArray(x.asks) && x.asks.length)) return x;
    return { ...x, status: 'running', approval: false, bgWait: true };
  }
  /* Which conversations are settled in T3, by T3's own word alone (The Big T3, Round 1, A1), never by what the city asked.
     The watcher lists the last day's threads and none while T3 is closed, so its last word on each is kept in this
     browser, 21 days: one gone on with is listed again, and says so itself. */
  const SETTLED_KEY = 'nullovation-city:t3Settled', SETTLED_KEEP = 21 * 864e5;
  let settledAt = null;                                // a thread's id: when T3 last said it is settled
  function settledAll() {
    if (settledAt) return settledAt;
    settledAt = new Map();
    try { for (const [id, at] of Object.entries(JSON.parse(localStorage.getItem(SETTLED_KEY) || '{}') || {})) if (typeof at === 'number') settledAt.set(id, at); } catch (e) { /* none kept */ }
    return settledAt;
  }
  function keepSettled(threads) {
    const all = settledAll(), now = Date.now(), ids = () => [...all.keys()].join(), was = ids();
    for (const x of threads) if (x.settled === true) all.set(x.id, now); else all.delete(x.id);
    for (const [id, at] of all) if (now - at > SETTLED_KEEP) all.delete(id);
    if (ids() !== was) try { localStorage.setItem(SETTLED_KEY, JSON.stringify(Object.fromEntries(all))); } catch (e) { /* kept while the page stays open */ }
  }
  /* The messages that wait for their hour, and those that went lately, in the watcher's last word (76-later.js). */
  const laterRows = v => (Array.isArray(v) ? v : []).filter(x => x && typeof x.id === 'string' && typeof x.pid === 'string' && x.when && (x.when.kind === 'attack' || (x.when.kind === 'at' && typeof x.when.at === 'number')))
    .map(x => ({ id: x.id, pid: x.pid, thread: threadSlug(x.thread), tid: str(x.tid, 80), ask: str(x.ask, 20000), text: str(x.text, 120000), title: str(x.title, 120), files: ChatFiles.readList(x.files), when: x.when, made: +x.made || 0, off: +x.off || 0, why: str(x.why, 300), asks: x.asks === true }));
  const laterSaid = () => (watched && watched.later) || { waits: [], sent: [] };
  const isSettled = id => settledAll().has(id), settledSince = id => settledAll().get(id) || 0;
  const watchedThread = id => (id && watchLive() && watched.running ? fresher(watched.byId.get(id) || null) : null);
  function watchMoved() {
    if (typeof ClaudeWork !== 'undefined' && ClaudeWork.replace) ClaudeWork.replace();   // a thread that stopped ends Claude at work (0.2.13)
    if (typeof SendLater !== 'undefined') SendLater.tend();             // the messages that wait for their hour
    if (typeof Secretary !== 'undefined') Secretary.tend();             // her conversations, and her folder
    if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshThreads();
    if (typeof AllTasks !== 'undefined') AllTasks.refresh();
    if (typeof Bubble !== 'undefined') Bubble.refresh();
    if (typeof Leaders !== 'undefined') Leaders.redrawCard();
    if (typeof News !== 'undefined') News.tendLater();                 // a round whose conversation you settled in T3 is left for later
    if (typeof News !== 'undefined') News.renderSection();             // a leader at work names its thread by its title (0.1.97)
    if (typeof Settings !== 'undefined' && Settings.isOpen()) Settings.refresh();
    if (typeof Setups !== 'undefined') Setups.check();                 // an old T3 setup, or one just run
    if (typeof Attack !== 'undefined') Attack.fromWatch();              // an attack's record, and its popup (1.0.0)
    if (typeof Wheel !== 'undefined') Wheel.tend();                     // Take it from here on an open wheel, once its folder is checked
  }
  /* ---------- what an attack's tasks look like (Attack UX: Creative, Round 1, A3) ---------- */
  /* The watcher copies the last pictures each task's Claude looked at while checking its own work into t3/files, and lists
     them in t3/attack-<run>/pictures.json, a task's oldest first; its word on the attack says when they last changed. Read
     when the panel's wall is drawn with newer ones to be had, which is then drawn again. */
  const looked = new Map();                          // a run: { at, tasks: { key: [{ file, at }] }, busy }
  function picturesOf(run) {
    const a = ((watched && watched.attacks) || []).find(x => x.id === run), at = (a && a.pictured) || 0;
    if (!looked.has(run)) looked.set(run, { at: 0, tasks: {}, busy: false });
    const had = looked.get(run);
    if (at && at !== had.at && !had.busy) { had.busy = true; readPictures(run, had, at).then(got => { had.busy = false; if (got) Attack.refresh(); }); }
    return had.tasks;
  }
  async function readPictures(run, had, at) {
    let d = null;
    try { d = JSON.parse(await ClaudeWork.read(SUB + '/attack-' + run + '/pictures.json')); } catch (e) { return false; }      // being swapped: at the next drawing
    if (!d || d.app !== 'nullovation-city' || d.kind !== 't3-attack-pictures' || !d.tasks || typeof d.tasks !== 'object') return false;
    had.tasks = Object.fromEntries(Object.entries(d.tasks).map(([k, v]) => [k, (Array.isArray(v) ? v : []).filter(x => x && typeof x.file === 'string' && /^w-[a-z0-9]{8,64}\.(png|jpg|webp|gif)$/.test(x.file) && typeof x.at === 'number').map(x => ({ file: x.file, at: x.at }))]));
    had.at = at;
    return true;
  }
  /* ---------- whole conversations (The Leader's Terminal, Rounds 1 and 2) ---------- */
  /* The watcher keeps each conversation whole in the Claude folder, t3/chats/<thread>.json: your messages and Claude's
     words from the first on, where it stands, what it asks and the model it runs on. What Claude did in between, its
     commands and file changes, stays in T3. The leader's panel (77-chat.js) says which ones are in view: the city reads
     those files every CHAT_EVERY, and names them in t3/chat-open.json, written again every CHAT_ASK while they stay in
     view, so the watcher follows them closely between two of its looks. */
  const CHAT_EVERY = 600, CHAT_ASK = 20e3;
  const chats = new Map(), chatSubs = new Set();      // a thread: { stamp, d }; who hears that one moved
  let viewing = [], askedAt = 0, askedFor = '', chatT = 0, chatBusy = false;
  const chatFile = id => SUB + '/chats/' + String(id).replace(/[^A-Za-z0-9._-]/g, '_') + '.json';
  const chatOf = id => (chats.get(id) || {}).d || null;
  const keepsChats = () => !!(watchLive() && watched.chats);
  /* A conversation's own file says where it stands before the watcher's next look does. */
  function fresher(w) {
    const d = w && chatOf(w.id);
    if (!d || !(d.at > watched.at)) return w;
    return { ...w, title: d.title || w.title, status: d.status, updated: d.updated || w.updated, asks: d.asks, approval: d.approval, bgWait: d.bgWait, waits: d.waits };
  }
  const str = (v, n) => (typeof v === 'string' ? v.slice(0, n) : '');
  function readChatDoc(d, id) {
    if (!d || d.app !== 'nullovation-city' || d.kind !== 't3-chat' || d.version !== 1 || d.id !== id || !Array.isArray(d.items)) return null;
    const items = d.items.filter(i => i && typeof i.n === 'number' && typeof i.text === 'string' && ['you', 'sent', 'claude'].includes(i.by)).map(i => ({
      n: i.n, by: i.by, at: typeof i.at === 'number' ? i.at : 0, run: typeof i.run === 'number' ? i.run : 0, text: i.text, m: str(i.m, 200), read: i.read === true, from: str(i.from, 200), say: i.say === true, more: i.more === true,
      files: ChatFiles.readList(i.files), pics: i.pics ? ChatFiles.readPics(i.pics) : null }));      // what a message of yours holds, and the pictures in Claude's (76-chatfiles.js)
    const st = d.stopped && typeof d.stopped === 'object' ? d.stopped : null;
    return { id, at: d.at || 0, env: str(d.env, 200), title: str(d.title, 200), folder: str(d.folder, 500), status: str(d.status, 40), updated: d.updated || 0, turn: typeof d.turn === 'number' ? d.turn : 0, items,
      bgWait: d.bgWait === true, waits: Array.isArray(d.waits) ? d.waits.filter(x => typeof x === 'string') : [], asks: Array.isArray(d.asks) ? d.asks : [], approval: d.approval === true,
      helpers: (Array.isArray(d.helpers) ? d.helpers : []).filter(x => x && typeof x.what === 'string').map(x => ({ what: str(x.what, 200), at: typeof x.at === 'number' ? x.at : 0, of: str(x.of, 200) })),      // the other Claudes at work for it
      stopped: st ? { why: str(st.why, 400), back: typeof st.back === 'number' ? st.back : null } : null,
      queued: (Array.isArray(d.queued) ? d.queued : []).filter(q => q && typeof q.text === 'string').map(q => ({ run: str(q.run, 200), text: q.text, files: ChatFiles.readList(q.files) })),
      agent: readSel(d.agent) ? { ...readSel(d.agent), ultracode: d.agent.ultracode === true } : null, asked: d.asked && typeof d.asked === 'object' ? d.asked : null };
  }
  async function readChat(id) {
    const f = await ClaudeWork.file(chatFile(id)), had = chats.get(id);
    if (!f) return false;
    const stamp = f.lastModified + ':' + f.size;
    if (had && had.stamp === stamp) return false;
    let d = null;
    try { d = readChatDoc(JSON.parse(await f.text()), id); } catch (e) { return false; }      // being swapped: next time
    if (!d) return false;
    chats.set(id, { stamp, d });
    return true;
  }
  async function readChats() {
    clearTimeout(chatT);
    if (!viewing.length) return;
    if (!chatBusy && !document.hidden && typeof ClaudeWork !== 'undefined' && ClaudeWork.folder()) {
      chatBusy = true;
      const now = Date.now(), sig = viewing.join(' '), moved = [];
      if (keepsChats() && (sig !== askedFor || now - askedAt > CHAT_ASK)) {
        askedFor = sig; askedAt = now;
        try { await ClaudeWork.write(SUB + '/chat-open.json', JSON.stringify({ app: 'nullovation-city', kind: 't3-chat-open', version: 1, at: now, threads: viewing })); } catch (e) { askedFor = ''; }
      }
      for (const id of [...viewing]) if (await readChat(id)) moved.push(id);
      chatBusy = false;
      if (moved.length) for (const fn of chatSubs) { try { fn(moved); } catch (e) { console.error(e); } }      // one that cannot be drawn never ends the reading
    }
    clearTimeout(chatT);
    chatT = setTimeout(readChats, CHAT_EVERY);
  }
  /* The conversations in view, three at most (the large panel's, the one inside the building, the secretary's); none, and
     the reading rests. */
  function viewChats(ids) {
    const next = ids.filter((x, i, a) => threadSlug(x) && a.indexOf(x) === i).slice(0, 3);
    if (next.join(' ') === viewing.join(' ')) return;
    viewing = next;
    readChats();
  }
  /* The watcher in Settings, Links: what it sees now, or what is missing. */
  function watchWords() {
    if (!watched) return 'Watcher: not heard from on this PC. Run the T3 setup again to start it, then keep T3 open.';
    if (!watchLive()) return 'Watcher: last heard from ' + relAgo(watched.at) + '. It starts when you sign in; the T3 setup starts it again.';
    const taken = watched.secretary && watched.secretary.key === 'taken' && Secretary.can() ? ' Another program has Ctrl+Alt and the key left of 1, so it does not call your secretary.' : '';
    if (!watched.running) return 'Watcher: T3 is closed, so it rests.' + taken;
    if (watched.error) return 'Watcher: T3 is open, but its last look failed: ' + watched.error;
    const n = watched.threads.length;
    return 'Watcher: sees ' + plural(n, 'Claude thread', 'Claude threads') + (watched.t3 ? ' in T3 v' + watched.t3 : ' in T3') + ', looking every few seconds.'
      + (watched.organizeError ? ' Settling threads failed: ' + watched.organizeError : '') + taken
      + (!watched.using ? " Run the T3 setup again, and it reads Claude's usage too." : !watched.tuning ? ' Run the T3 setup again, and in an attack each task runs on a model of its own.'
        : !watched.reviewing ? ' Run the T3 setup again, and in an attack a second Claude can review each finished task.' : !watched.several ? ' Run the T3 setup again, and several attacks can run at once.' : !watched.ultracode ? ' Run the T3 setup again, and Ultracode reaches T3.' : !watched.committing ? ' Run the T3 setup again, and a commit you make yourself leaves the leader’s card.'
        : !watched.readFirst ? ' Run the T3 setup again, and in an attack you can read each task\u2019s code before it is committed.' : !watched.stopping ? ' Run the T3 setup again, and Cancel stops an analysis in T3.' : watched.waving ? (!watched.answering ? ' Run the T3 setup again, and in an attack a round you answered goes on by itself.' : !watched.chats ? ' Run the T3 setup again, and a leader\u2019s panel shows its conversations whole.' : !watched.looking ? ' Run the T3 setup again, and you pick what a second Claude reviews.' : Setups.isOld('t3') ? ' It is from an older setup: run the T3 setup again.' : '') : ' Run the T3 setup again, and the waves of an attack that start by themselves can be changed until they do.');
  }

  /* ---------- settling a task's threads (0.1.98, "Ticking the task also closes the T3") ---------- */
  /* Ticking a task off settles its T3 threads, and reopening it makes them active again (tickTask and untickTask in
     22-repeat.js, wherever a task is ticked). The city writes what it asks into the Claude folder as
     t3/organize-<id>.json, all of one moment's ticks in one; the watcher takes it and asks T3, settling a thread once
     Claude's turn there has ended. Each thread keeps when it was asked to settle (th.settled), so reopening the task
     unsettles only the threads its tick settled. Not on a phone, which has no Claude folder. */
  const organizing = new Map();                       // thread id -> 'settle' or 'unsettle', until written
  let orgT = 0, orgWarned = false;
  const isTicked = t => !!(t && (t.done || (typeof isWaiting === 'function' && isWaiting(t) && !isSchedule(t))));   // a schedule is never ticked (0.3.31)
  function organizeTask(p, t, settle) {
    if (!settles() || !t || !Array.isArray(t.threads) || !t.threads.length || typeof ClaudeWork === 'undefined' || !ClaudeWork.folder()) return;
    const now = Date.now();
    for (const th of t.threads) {
      if (!th || !th.id || !!th.settled === settle || (settle && isOrigin(th))) continue;   // where it was added is not this task's to settle
      /* a thread another open task goes on in waits for that one's tick (0.2.10: a thread linked to two tasks) */
      if (settle && keepers(th.id, t).some(k => !k.t.archived && !isTicked(k.t))) continue;
      if (settle) th.settled = now; else delete th.settled;
      organizing.set(th.id, settle ? 'settle' : 'unsettle');
    }
    if (organizing.size) { clearTimeout(orgT); orgT = setTimeout(writeOrganize, 0); }
  }
  const ticked = (p, t) => { organizeTask(p, t, true); SendLater.ticked(t); };
  /* A commit on a task ticked first wakes its settled thread (Commit and Push Button, Round 1, A3): once Claude says it
     committed, mid-turn, the city asks again, and the watcher settles it when that turn ends. */
  function resettle(p, t, id) {
    if (!settles() || !isTicked(t) || !Array.isArray(t.threads) || typeof ClaudeWork === 'undefined' || !ClaudeWork.folder()) return;
    const th = t.threads.find(x => x && x.id === id);
    if (!th || isOrigin(th)) return;
    th.settled = Date.now();
    organizing.set(th.id, 'settle');
    clearTimeout(orgT); orgT = setTimeout(writeOrganize, 0);
  }
  const unticked = (p, t) => { organizeTask(p, t, false); SendLater.unticked(t); };
  /* Closing a conversation with no task (Talk Without a Task, Round 1, C1, "The x settles it"): its thread settles, as a
     tick settles a task's threads, and Undo makes it active again. closing keeps each one's name for the watcher's
     answer, said if T3 would not do it. */
  const closing = new Map();                          // thread id -> its name, while asked
  function settleThread(id, settle, name = '') {
    if (!id || typeof ClaudeWork === 'undefined' || !ClaudeWork.folder()) return false;
    closing.set(id, name || 'its conversation');
    organizing.set(id, settle ? 'settle' : 'unsettle');
    clearTimeout(orgT); orgT = setTimeout(writeOrganize, 0);
    return true;
  }
  /* Cancel on an analysis (his task "Analyze Lock state while analysing": "the T3 thread will stop and settle if you do"):
     the watcher stops Claude's turn there, and settles it once that has ended. One from before only settles it, when
     Claude is done by itself: said, with a way there to stop it. */
  function stopThread(id, name = '') {
    if (!settleThread(id, true, name)) return false;
    organizing.set(id, 'stop');
    if (watchLive() && !watched.stopping) toast('Claude reads on in T3. Run the T3 setup again, in Settings, Links, so Cancel stops it.', 'error', checkAct(watchedThread(id)));
    return true;
  }
  async function writeOrganize() {
    const settle = [], unsettle = [], stop = [];
    for (const [id, d] of organizing) { (d === 'unsettle' ? unsettle : settle).push(id); if (d === 'stop') stop.push(id); }
    organizing.clear();
    if (!settle.length && !unsettle.length) return;
    if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshThreads();   // its rows say it now
    if (typeof AllTasks !== 'undefined') AllTasks.refresh();
    const id = newId();
    try {
      await ClaudeWork.write(SUB + '/organize-' + id + '.json', JSON.stringify({ app: 'nullovation-city', kind: 't3-organize', version: 1, id, at: Date.now(), settle, unsettle, ...(stop.length ? { stop } : {}) }));
    } catch (e) {
      const th = [...settle, ...unsettle].map(keptThread).find(x => x && x.env) || null;
      toast('The city could not reach T3 through the Claude folder' + (e && e.name ? ' (' + e.name + ')' : '') + ', so its T3 thread stays as it is.', 'error', checkAct(th));
      return;
    }
    /* said once a visit, and only when T3 will not take it soon: the tick's own toast, with its Undo, comes first */
    if (orgWarned) return;
    const w = watchLive() ? watched : null;
    const say = !w ? 'The T3 watcher is not running, so the task\'s T3 thread settles once it runs. The T3 setup starts it, in Settings, Links.'
      : !w.organizes ? 'Run the T3 setup again, in Settings, Links, so ticking a task settles its T3 thread.' : '';
    if (say) { orgWarned = true; setTimeout(() => toast(say, 'error'), 1500); }
  }
  /* What the watcher did, from watch.json: a thread T3 would not settle or unsettle loses its mark, and is said once. */
  const orgSeen = new Set(), orgFrom = Date.now() - 60e3, orgDone = new Map();   // thread id -> when T3 last settled it for a tick
  function organized(list) {
    for (const r of list) {
      if (!r || typeof r.thread !== 'string' || typeof r.at !== 'number') continue;
      if (r.ok === true) { if (r.do === 'settle') orgDone.set(r.thread, Math.max(r.at, orgDone.get(r.thread) || 0)); continue; }
      if (r.ok !== false) continue;
      const key = r.thread + ':' + r.at;
      if (orgSeen.has(key)) continue;
      orgSeen.add(key);
      for (const p of typeof DB !== 'undefined' ? DB.projects : []) for (const t of p.todos) for (const th of Array.isArray(t.threads) ? t.threads : []) {
        if (th.id !== r.thread) continue;
        if (r.do === 'settle' && th.settled && th.settled <= r.at) { delete th.settled; changed(p, { touch: false }); }
        if (r.at >= orgFrom) toast('T3 did not ' + (r.do === 'unsettle' ? 'make the T3 thread of ' + t.text + ' active again' : 'settle the T3 thread of ' + t.text) + (r.error ? ': ' + r.error : '.'), 'error', checkAct(th));
      }
      /* a conversation with no task, closed with its x (Talk Without a Task, C1) */
      if (closing.has(r.thread) && r.at >= orgFrom) {
        const w = watchedThread(r.thread) || threadById(r.thread);
        toast('T3 did not ' + (r.do === 'unsettle' ? 'make the T3 thread of ' + closing.get(r.thread) + ' active again' : 'settle the T3 thread of ' + closing.get(r.thread)) + (r.error ? ': ' + r.error : '.'), 'error', checkAct(w));
      }
    }
  }
  /* A T3 thread's state in the city's words: working, waiting, failed or done. */
  const T3_STATE = { preparing: 'working', queued: 'working', starting: 'working', running: 'working', waiting: 'waiting', completed: 'done', idle: 'done',
    failed: 'failed', interrupted: 'failed', cancelled: 'failed', rolled_back: 'failed' };
  /* The thread a session of Claude Code's runs in, as far as the city knows it for sure (News.sureThread): the one its
     hooks name (0.2.10), else one its updates named, else the thread of the task a city copy started it on. Never a
     guess (Check T3 Links, Round 1, B1: "Never guess"): from 0.1.93 on, one with none of these was paired by its folder
     and the time, which opened a helper's chat or another task's, and a reply typed there went to it. Each pairing is
     remembered (keepPaired). */
  function sessionThread(p, s) {
    const id = s && watchLive() && watched.running && typeof News !== 'undefined' ? News.sureThread(p, s) : '', w = id ? watched.byId.get(id) || null : null;
    if (w) keepPaired(s, w);
    return fresher(w);
  }
  /* A session's thread once paired, kept in this browser (nullovation-city:t3Sure), so Check T3 still reaches
     it once the watcher no longer lists it: the watcher lists the last day's threads, and a message stays until you act
     on it (0.3.32). Kept 21 days, by the session. pairedOf also takes the thread the hooks name (0.2.10) when a task
     keeps it, as the watcher no longer lists it either. The pairings kept until then (t3Paired) held guesses, so they
     are forgotten. */
  const PAIRED_KEY = 'nullovation-city:t3Sure', PAIRED_KEEP = 21 * 864e5;
  try { localStorage.removeItem('nullovation-city:t3Paired'); } catch (e) { /* none kept */ }
  let paired = null;
  function pairedAll() {
    if (paired) return paired;
    paired = {};
    try {
      const d = JSON.parse(localStorage.getItem(PAIRED_KEY) || '{}');
      for (const [sid, v] of Object.entries(d && typeof d === 'object' ? d : {})) {
        if (v && threadSlug(v.id) && threadSlug(v.env) && typeof v.at === 'number') paired[sid] = { id: v.id, env: v.env, title: typeof v.title === 'string' ? v.title.slice(0, 120) : '', at: v.at };
      }
    } catch (e) { /* none kept */ }
    return paired;
  }
  function keepPaired(s, w) {
    if (!s.session || !threadSlug(w.id) || !threadSlug(w.env)) return;
    const all = pairedAll(), had = all[s.session], title = String(w.title || '').replace(/\s+/g, ' ').trim().slice(0, 120);
    if (had && had.id === w.id && had.env === w.env && had.title === title) return;
    const now = Date.now();
    all[s.session] = { id: w.id, env: w.env, title, at: now };
    for (const [sid, v] of Object.entries(all)) if (now - v.at > PAIRED_KEEP) delete all[sid];
    try { localStorage.setItem(PAIRED_KEY, JSON.stringify(all)); } catch (e) { /* kept while the page stays open */ }
  }
  function pairedOf(s) {
    if (!s) return null;
    const kept = s.thread ? keptThread(s.thread) : null;
    if (kept && kept.env) return kept;
    const m = s.session ? pairedAll()[s.session] : null;
    return m || null;
  }
  /* The latest message a watched thread holds, its text plain. */
  const lastOf = w => (w && w.last && typeof w.last.text === 'string' ? w.last.text : '');

  /* Where Open lands, said before the click (Brainstorm 1, Round 2, i1): the agent, and the thread's state. Since 0.1.93
     each thread's own state comes from the watcher while it runs; without it, the latest thread's is the task's Claude
     session, from Claude's hooks: the one working, waiting or done on it; with neither, when it was last sent. */
  const STATE_RANK = { waiting: 0, working: 1, failed: 2, done: 3 };
  const STATE_WORDS = { waiting: 'waiting on you', approval: 'waiting for your OK', working: 'working', failed: 'stopped on an error', done: 'handed back to you' };
  function hookState(p, t) {
    if (!p || !t || typeof ClaudeWork === 'undefined') return '';
    const mine = ClaudeWork.sessionsOf(p).filter(s => STATE_RANK[s.state] != null && ClaudeWork.taskOf(p, s) === t);
    mine.sort((a, b) => STATE_RANK[a.state] - STATE_RANK[b.state] || b.at - a.at);
    return mine.length ? mine[0].state : '';
  }
  function threadState(p, t, th) {
    const w = th && watchedThread(th.id);
    if (w) return w.status === 'waiting' && w.approval ? 'approval' : T3_STATE[w.status] || '';
    return th && th === latest(t) ? hookState(p, t) : '';
  }
  const stateOf = (p, t) => threadState(p, t, latest(t));
  /* The Claude a thread runs on, by what is sure: the watcher's row, else what the task kept of it; '' when neither says. */
  const threadAccount = th => { const w = th && watched && watched.byId.get(th.id); return (w && threadSlug(w.account)) || (th && th.account) || ''; };
  function whereOf(p, t, th = latest(t)) {
    if (!th) return '';
    const st = threadState(p, t, th), w = watchedThread(th.id);
    let words = st ? STATE_WORDS[st] : 'sent ' + relAgo(th.last);
    /* a round's open questions, or what an attack asks, wait on you though the thread says it handed back */
    if (th === latest(t) && !['working', 'waiting', 'approval'].includes(st) && waitsOnYou(p, t)) words = STATE_WORDS.waiting;
    /* settled (0.1.98): as T3 says while the watcher sees it, else as the tick asked; asked while Claude is at it, it
       settles when the turn ends */
    if (w && w.settled) words = 'settled';
    /* (settled for the tick and busy again since, in T3 itself: as it is) */
    else if (th.settled && !(w && (orgDone.get(th.id) || 0) >= th.settled)) words = st === 'working' || st === 'waiting' || st === 'approval' ? words + ', settles when its turn ends' : w ? 'settling' : 'settled';
    /* the effort it runs on, which the building's pick may no longer say (0.2.11, N1): "Fable 5.2 at High" */
    const on = runsNow(th), at = effortName(on.effort);
    const who = !th.agent ? '' : th.agent === 'default' ? "T3's default agent" : agentFor(on.model) + (at ? ' at ' + at : '') + (on.ultracode ? ', Ultracode' : '');
    return (who ? who + onAccount(threadAccount(th)) + ', ' : '') + words;      // and the account it runs on, while T3 has two (Claude Account, Round 1, p3)
  }
  function openThread(th) { if (th && th.id && th.env) follow(threadHref(th.env, th.id)); }
  /* Check T3 on a toast that names a T3 conversation (0.2.1, his task "when I recieve anything, if it has T3 I should be
     able to click it"): its thread; with none known there is no Check T3 (Check T3 Links, Round 1, B2). */
  const checkAct = th => (th && th.id && th.env ? [{ label: 'Check T3', run: () => openThread(th) }] : []);
  /* A thread a task keeps, found by its id anywhere in the city. */
  function keptThread(id) {
    for (const p of typeof DB !== 'undefined' ? DB.projects : []) for (const t of p.todos) for (const th of Array.isArray(t.threads) ? t.threads : []) if (th && th.id === id) return th;
    return null;
  }
  /* A thread known by its id alone, as an update names it, ready to open: as the watcher sees it, else as a task keeps
     it, else as a session was paired with it; else with the one T3 environment every thread the city knows runs in, as
     T3 runs one on a PC. Null when its environment, which Open needs, cannot be told. */
  function threadById(id) {
    const slug = threadSlug(id);
    if (!slug) return null;
    const w = watchedThread(slug), k = keptThread(slug), m = Object.values(pairedAll()).find(v => v.id === slug);
    if (w && w.env) return w;
    if (k && k.env) return k;
    if (m) return m;
    const envs = new Set(Object.values(pairedAll()).map(v => v.env));
    if (watched) for (const x of watched.threads) if (threadSlug(x.env)) envs.add(x.env);
    for (const p of typeof DB !== 'undefined' ? DB.projects : []) for (const t of p.todos) for (const th of Array.isArray(t.threads) ? t.threads : []) if (th && th.env) envs.add(th.env);
    return envs.size === 1 ? { id: slug, env: [...envs][0], title: (k && k.title) || '' } : null;
  }
  const openTitle = (p, t, th = latest(t)) => !th ? '' : 'Opens its T3 thread' + (th.title ? ', ' + th.title : '') + ': ' + whereOf(p, t, th) + '.';
  /* A conversation opened from anywhere in the city opens in the leader's panel, large (The Leader's Terminal, Round 1,
     O1), which has T3's own mark for the rest; without the Claude folder to read it from, in T3 as before. */
  const here = () => typeof Chat !== 'undefined' && Chat.can();
  function openHere(p, th, t = null) { if (here()) Chat.openThread(p, th, t); else openThread(th); }
  const hereTitle = (p, t, th = latest(t)) => !here() ? openTitle(p, t, th) : !th ? '' : 'Opens its conversation' + (th.title && th.title !== t.text ? ', ' + th.title : '') + ': ' + whereOf(p, t, th) + '.';
  /* The T3 mark on a task's row, as the hat is for a round: a click opens its latest thread, its tooltip saying where.
     A task Claude added has none until it has a conversation of its own (his task "Proper T3 linking"). Since The Leader's
     Terminal the conversation opens in the city, in its leader's panel. */
  function rowButton(p, t, cls = '', still = false) {      // still: its color alone, as in Gus's word
    const th = latest(t);
    if (!th || !th.env) return null;
    const st = stateOf(p, t), L = !still && isWorking(p, t) ? look() : null;   // moving while Claude works on it (0.2.9)
    const W = !still && !L && waitsOnYou(p, t) ? look() : null;                // its drones parked while it waits on you
    if (L || W) inStep();                                            // in step with the mark it replaces (0.2.18)
    const mark = W ? 'waiting parked' : st === 'approval' ? 'waiting' : st;
    return h('button', { class: 'icon-btn t3-open' + (mark ? ' ' + mark : '') + (L ? ' t3m-' + L.mark : '') + (cls ? ' ' + cls : ''), type: 'button', 'data-task': t.id, 'aria-label': (here() ? 'Open the conversation: ' : 'Open in T3: ') + t.text,
      title: hereTitle(p, t, th), html: L ? workingMark(L) : W ? parkedMark(W) : iconSvg('t3', 12),
      onclick: e => { e.stopPropagation(); openHere(p, th, t); } });
  }
  /* What a thread runs on, { model, effort, ultracode }, for its bot and its words, so no bot has empty bars while somebody
     knows its effort (his word on an attack on T3's default: "what is an empty opus, I bet that is the default? this is
     wrong"). As the watcher has it from T3 (on); until it has read it, as its start was kept (th), and for one started on
     T3's default what the default is now, while the thread is on that model. No model when nobody knows. */
  function runsNow(th) {
    const w = watchedThread(th.id), on = w && readSel(w.on);
    if (on) return { model: on.model, effort: on.effort, ultracode: w.on.ultracode === true };
    const def = th.agent === 'default', d = def && w ? defaultFor(w.folder) : null, model = (w && w.model) || (def ? '' : th.agent || '');
    return { model, effort: th.effort || (d && d.model === model ? d.effort : ''), ultracode: !!th.ultracode };
  }
  /* The bot of what a thread runs on, before its words; none for one on a model the city does not know. */
  function threadBot(th) {
    const { model, effort, ultracode } = runsNow(th);
    return Bots.kindOf(model) ? Bots.bot({ model, effort, code: ultracode }, true) : null;
  }
  /* A task's threads in its panel, newest first: each says where it lands and opens it. Since 0.2.10 the head has Link
     a thread, which finds one of Claude's threads the watcher sees and links it, and each row an x that unlinks it; an
     archived task's are to read. The section shows with no thread while a thread can be linked: T3 in use and the
     Claude folder connected, which the watcher's list comes through (so never on a phone). */
  function taskList(p, t) {
    const all = threadsOf(t).filter(th => th.env && !isOrigin(th));
    const canLink = !t.archived && tiles() !== 'claude' && !why();
    if (!all.length && !canLink) return null;
    const open = canLink && !!pick && pick.tid === t.id;
    const row = th => h('div', { class: 't3-thread-row' }, h('button', { class: 't3-thread', type: 'button', 'data-thread': th.id, title: hereTitle(p, t, th), onclick: () => openHere(p, th, t) },
      h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('t3', 14) }),
      h('span', { class: 't3-thread-text' }, h('span', { class: 't3-thread-title', dir: 'auto' }, th.title || t.text), h('span', { class: 't3-thread-where' }, threadBot(th), whereOf(p, t, th)),
        /* its latest message, while the watcher sees it (W2c) */
        lastOf(watchedThread(th.id)) ? h('span', { class: 't3-thread-last', dir: 'auto' }, (typeof News !== 'undefined' ? News.plainReply(lastOf(watchedThread(th.id))) : lastOf(watchedThread(th.id)))) : null)),
      t.archived ? null : h('button', { class: 'icon-btn t3-unlink', type: 'button', 'data-thread': th.id, 'aria-label': 'Unlink ' + (th.title || 'this T3 thread') + ' from this task',
        title: 'Unlink this T3 thread from the task. It stays as it is in T3.', onclick: () => unlinkByHand(p, t, th) }, iconEl('close', 12)));
    const head = h('div', { class: 'pv-t3-head' }, h('span', { class: 'lbl' }, all.length === 1 ? 'T3 thread' : 'T3 threads'),
      canLink ? h('button', { id: 'pvT3Link', class: 'btn btn-quiet btn-small', type: 'button', 'aria-expanded': String(open), 'aria-controls': 'pvT3Find',
        title: "Link a T3 conversation to this task: one of Claude's threads from the last day, as the T3 watcher sees them",
        onclick: () => { pick = open ? null : { tid: t.id }; redrawList(); const f = document.getElementById(open ? 'pvT3Link' : 'pvT3Find'); if (f) f.focus({ preventScroll: true }); } },
        iconEl('plus', 12), 'Link a thread') : null);
    const box = h('div', { class: 'pv-t3-sec' }, head);
    if (open) box.append(linkField(p, t));
    const SHOW = 3;
    box.append(...all.slice(0, SHOW).map(row));
    if (all.length > SHOW) {
      const more = h('button', { class: 'btn btn-small btn-plain t3-more', type: 'button', onclick: () => { more.replaceWith(...all.slice(SHOW).map(row)); } }, 'Show all ' + all.length);
      box.append(more);
    }
    return box;
  }
  /* Where a task Claude added came from, at the foot of its panel: a line of its own, apart from its T3 threads, since
     that conversation is none of them. Its name opens it, "a link I can open, nothing more" (his task "Open every attack
     task in its own conversation"). One the watcher never saw is kept by its id alone, and opens as Check T3 opens one
     (threadById). */
  function originEl(p, t) {
    const from = originOf(t), th = from && (from.env ? from : threadById(from.id));
    if (!th) return null;
    const name = cutWord(from.title || th.title || '', 60);
    return h('p', { class: 'note pv-from' }, 'Claude added this task in ' + (name ? '“' : ''), h('a', { class: 'pv-from-link', href: '#', dir: 'auto', title: here() ? 'Opens that conversation' : 'Opens that conversation in T3',
      onclick: e => { e.preventDefault(); openHere(p, th); } }, name || 'a T3 conversation'), name ? '”.' : '.');
  }

  /* ---------- linking threads (0.2.10, his task "Link T3 Back to the city") ---------- */
  /* "many times I tell Claude in T3 to create a task in NC from a new conversation, when the task is created it is not
     linked to the thread. is there a way that it will be linked to a thread? in addition is there a way to link a task
     to a thread manually?" T3 starts every agent with its thread's id (T3CODE_THREAD_ID, in T3's server code, 5 December
     2026), so Claude's hooks name the thread a session runs in, and Claude puts it in an update as `thread`.
     The tasks an update adds are new, and get no T3 from it (his task "Proper T3 linking": "When I tell you to create
     tasks, you always link their thread to the task I told that created the tasks, these are new tasks and should not
     have a linked T3"): the thread is only their origin (isOrigin). It is linked to a task when he asks Claude for it
     ("link it to this conversation": `thread: true` on that task), or once it really works on the task: an update from it
     that gives the task its wizard round, ticks it off, or commits for it (workedOn). By hand, Link a thread in the task
     panel. Linking is not work, as for a pin. */
  const agentFor = model => (model ? (AGENTS.find(a => a.model && a.model === model) || {}).short || shortOf(model) : '');
  /* Every task that goes on in the thread, but the one given, as { p, t }; those it only added are addedIn's. */
  const keepers = (id, but = null) => tasksWith(id, but, x => !isOrigin(x));
  const addedIn = id => tasksWith(id, null, isOrigin);
  function tasksWith(id, but, fits) {
    const out = [];
    for (const p of typeof DB !== 'undefined' ? DB.projects : []) for (const t of p.todos) if (t !== but && Array.isArray(t.threads) && t.threads.some(x => x && x.id === id && fits(x))) out.push({ p, t });
    return out;
  }
  const sentFor = id => keepers(id).some(k => k.t.threads.some(x => x.id === id && THREAD_SENT.includes(x.kind)));
  function redrawList() {
    if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshThreads();
    if (typeof AllTasks !== 'undefined') AllTasks.refresh();
  }
  /* Keeps a thread on a task, from what the watcher says of it (or its id alone): the record, or null when the task keeps
     it already. It becomes the latest, so Build it goes on in it, unless it is only the task's origin (added). The origin
     linked by hand is a thread like any other from then on. */
  function link(p, t, w, kind = 'linked') {
    const id = w && threadSlug(w.id);
    if (!p || !t || !id) return null;
    const list = Array.isArray(t.threads) ? t.threads : [], had = list.find(x => x.id === id);
    if (had && !(isOrigin(had) && kind === 'linked')) return null;
    const now = Date.now(), on = runsNow({ id });
    t.threads = readThreads({ threads: [...list.filter(x => x !== had), { id, env: threadSlug(w.env), agent: agentFor(w.model), ...(on.effort ? { effort: on.effort } : {}), ...(on.ultracode ? { ultracode: true } : {}), kind,
      title: String(w.title || '').replace(/\s+/g, ' ').trim().slice(0, 120), at: now, last: now }] }).threads || [];
    changed(p, { touch: false });
    redrawList();
    return t.threads.find(x => x.id === id) || null;
  }
  function unlink(p, t, id) {
    const list = Array.isArray(t.threads) ? t.threads : [], th = list.find(x => x.id === id);
    if (!th) return null;
    if (list.length > 1) t.threads = list.filter(x => x !== th); else delete t.threads;
    changed(p, { touch: false });
    redrawList();
    return th;
  }
  function relink(p, t, th) {
    if (!p.todos.includes(t) || (Array.isArray(t.threads) && t.threads.some(x => x.id === th.id))) return;
    t.threads = readThreads({ threads: [...(Array.isArray(t.threads) ? t.threads : []), th] }).threads || [];
    changed(p, { touch: false });
    redrawList();
  }
  const nameOf = th => (th.title ? lineTitle(th.title) : 'its T3 thread');
  function linkByHand(p, t, w) {
    pick = null;
    const was = threadsOf(t).find(x => x.id === w.id);                    // the conversation that added it, a link again with Undo
    const th = link(p, t, w, 'linked');
    if (!th) { redrawList(); return; }
    const b = document.getElementById('pvT3Link'); if (b) b.focus({ preventScroll: true });
    toast('Linked ' + nameOf(th) + ' to ' + lineTitle(t.text) + '.', '', [{ label: 'Undo', run: () => { unlink(p, t, th.id); if (was) relink(p, t, was); } }]);
  }
  function unlinkByHand(p, t, th) {
    const xs = [...document.querySelectorAll('.pv-t3-sec .t3-unlink')], at = xs.findIndex(x => x.dataset.thread === th.id);
    const gone = unlink(p, t, th.id);
    if (!gone) return;
    const left = [...document.querySelectorAll('.pv-t3-sec .t3-unlink')];
    const next = left[Math.min(Math.max(at, 0), left.length - 1)] || document.getElementById('pvT3Link');
    if (next) next.focus({ preventScroll: true });
    toast('Unlinked ' + nameOf(gone) + ' from ' + lineTitle(t.text) + '.', '', [{ label: 'Undo', run: () => relink(p, t, gone) }]);
  }
  /* The thread an update came from: the one it names (`thread`, from the nullovation-city skill), else its session's,
     which the hooks name, else the one the watcher pairs with it. */
  function updateThread(p, thread, session) {
    const id = threadSlug(thread), s = !id && session && typeof ClaudeWork !== 'undefined' ? ClaudeWork.sessionsOf(p).find(x => x.session === session) : null;
    return id || (s ? s.thread || (sessionThread(p, s) || {}).id || '' : '');
  }
  /* The tasks an update added, and the thread it came from: linked to the ones he asked that of (own, their ids), and
     only the origin of the rest, unless the city started it for a task. */
  function fromUpdate(p, ids, { thread = '', session = '', own = [] } = {}) {
    const id = p && ids.length ? updateThread(p, thread, session) : '';
    if (!id) return;
    const w = (watched && watched.byId.get(id)) || { id }, sent = sentFor(id);
    for (const tid of ids) {
      const t = p.todos.find(x => x.id === tid), asked = own.includes(tid);
      if (t && (asked || !sent)) link(p, t, w, asked ? 'linked' : 'added');
    }
  }
  /* A conversation that added a task and works on it, as its update says: the task goes on in it from now on. Returns the
     thread's id when it was only where one of them came from until now, for an Undo (onlyAdded). */
  function workedOn(p, tasks, { thread = '', session = '' } = {}) {
    const id = p && tasks.length ? updateThread(p, thread, session) : '';
    let n = 0;
    if (id) for (const t of tasks) { const th = (Array.isArray(t.threads) ? t.threads : []).find(x => x.id === id && isOrigin(x)); if (th) { th.kind = 'worked'; n++; } }
    if (n) { changed(p, { touch: false }); redrawList(); }
    return n ? id : '';
  }
  /* The round that conversation gave the task is taken back, with Undo, and nothing was sent there for it since: it only
     added the task again. */
  function onlyAdded(t, id) {
    const th = (Array.isArray(t.threads) ? t.threads : []).find(x => x.id === id && x.kind === 'worked' && x.last === x.at);
    if (th) th.kind = 'added';
  }
  /* A thread kept before the watcher saw it, from an update or the hooks with the watcher away: its environment, which
     Open needs, its title, its agent and its effort, once the watcher sees it. */
  function fillKept() {
    if (!watchLive() || !watched.running || typeof DB === 'undefined') return;
    for (const p of DB.projects) {
      let any = false;
      for (const t of p.todos) for (const th of Array.isArray(t.threads) ? t.threads : []) {
        const w = th && (!th.env || !th.title || !th.effort || (!th.account && accounts.length > 1)) ? watched.byId.get(th.id) : null;
        if (!w) continue;
        if (!th.account && accountName(w.account)) { th.account = w.account; any = true; }      // the Claude it runs on: it stays there (Claude Account, Round 1, p3)
        if (!th.env && threadSlug(w.env)) { th.env = w.env; any = true; }
        if (!th.title && w.title) { th.title = String(w.title).replace(/\s+/g, ' ').trim().slice(0, 120); any = true; }
        if (!th.agent && agentFor(w.model)) { th.agent = agentFor(w.model); any = true; }
        const on = w.on ? runsNow(th) : null;                  // its effort, beside the model it is kept with, for when T3 no longer lists it
        if (on && !th.effort && on.effort && agentFor(on.model) === th.agent) { th.effort = on.effort; if (on.ultracode) th.ultracode = true; any = true; }
      }
      if (any) changed(p, { touch: false });
    }
  }
  /* Link a thread: a field whose list is the threads the watcher sees, the building's folder first, then the newest,
     those the task goes on in left out; typing narrows it, as the quick add's lists do. Up and Down move, Enter or a click
     links, Esc closes it, the focus back on Link a thread. */
  let pick = null;                                    // { tid }: the task whose Link a thread field is open
  function folderOwner(folder) {
    const k = typeof ClaudeWork !== 'undefined' ? ClaudeWork.pathKey(folder) : '';
    let best = null, len = 0;
    if (k && typeof DB !== 'undefined') for (const p of DB.projects) for (const f of OpenInClaude.places(p).folders) {
      const r = ClaudeWork.pathKey(f);
      if (r && r.length > len && (k === r || k.startsWith(r + '\\'))) { best = p; len = r.length; }
    }
    return best;
  }
  function candidates(p, t, q) {
    if (!watched || !watchLive()) return { items: [], why: "The T3 watcher is not running, so the city cannot list T3's threads. The T3 setup starts it, in Settings, Links." };
    if (!watched.running) return { items: [], why: 'T3 is closed, so the city cannot list its threads. Open T3, then look again.' };
    const own = new Set(threadsOf(t).filter(x => !isOrigin(x)).map(x => x.id));
    let all = watched.threads.filter(w => w.env && !own.has(w.id)).map(w => ({ w, here: folderOwner(w.folder) === p }));
    const order = (a, b) => b.here - a.here || (b.w.updated || 0) - (a.w.updated || 0);
    all.sort(order);
    if (q) all = all.map(o => ({ ...o, r: QuickAdd.rankOf(String(o.w.title || ''), q) })).filter(o => o.r >= 0).sort((a, b) => a.r - b.r || order(a, b));
    return { items: all, why: all.length ? '' : q ? 'No T3 thread by that name.' : own.size && watched.threads.length ? 'This task keeps every thread the watcher sees.' : 'The watcher sees no Claude thread from the last day.' };
  }
  function optNote(p, o) {
    const bits = [];
    if (!o.here) { const b = folderOwner(o.w.folder); bits.push(b ? b.name : String(o.w.folder || '').split(/[\\/]/).filter(Boolean).pop() || 'another folder'); }
    const k = keepers(o.w.id)[0];
    if (k) bits.push('kept by ' + lineTitle(k.t.text));
    const st = T3_STATE[o.w.status];
    bits.push(st === 'working' ? 'working' : st === 'waiting' ? 'waiting on you' : o.w.updated ? relAgo(o.w.updated) : 'in T3');
    return bits.join(' · ');
  }
  function linkField(p, t) {
    const inp = h('input', { id: 'pvT3Find', class: 'field t3-find', type: 'text', dir: 'auto', placeholder: 'Find a T3 thread', autocomplete: 'off', spellcheck: 'false',
      role: 'combobox', 'aria-label': 'Find a T3 thread to link', 'aria-autocomplete': 'list', 'aria-controls': 'pvT3List', 'aria-expanded': 'true' });
    const list = h('ul', { id: 'pvT3List', class: 'qa-list t3-find-list', role: 'listbox', 'aria-label': 'T3 threads' });
    let got = { items: [] }, index = -1;
    function draw() {
      list.replaceChildren(...(got.items.length ? got.items.map((o, i) => h('li', { id: 'pvT3Opt' + i, class: 'qa-opt t3-find-opt' + (i === index ? ' on' : ''), role: 'option',
        'aria-selected': String(i === index), 'data-thread': o.w.id, onmousedown: e => e.preventDefault(), onclick: () => linkByHand(p, t, o.w) },
        h('span', { class: 'qa-thumb t3-find-ic', 'aria-hidden': 'true', html: iconSvg('t3', 14) }),
        h('span', { class: 't3-find-text' }, h('span', { class: 'qa-label', dir: 'auto' }, String(o.w.title || 'A T3 thread')), h('span', { class: 'qa-note', dir: 'auto' }, optNote(p, o))))) : [h('li', { class: 'qa-opt info', role: 'presentation' }, got.why)]));
      const on = index >= 0 && list.querySelector('#pvT3Opt' + index);
      if (on) { inp.setAttribute('aria-activedescendant', on.id); on.scrollIntoView({ block: 'nearest' }); } else inp.removeAttribute('aria-activedescendant');
    }
    function suggest() {
      const q = inp.value.trim();
      got = candidates(p, t, q);
      index = q && got.items.length ? 0 : -1;                // typed, the best fit is ready for Enter, as in the quick add
      draw();
    }
    function close(focus) {
      pick = null; redrawList();
      if (focus) { const b = document.getElementById('pvT3Link'); if (b) b.focus({ preventScroll: true }); }
    }
    inp.addEventListener('input', suggest);
    inp.addEventListener('keydown', e => {
      const n = got.items.length;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!n) return;
        const down = e.key === 'ArrowDown';
        index = index < 0 ? (down ? 0 : n - 1) : (index + (down ? 1 : n - 1)) % n;
        draw();
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (index >= 0 && got.items[index]) linkByHand(p, t, got.items[index].w);
      } else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(true); }   // the field first, then the panel
    });
    inp.addEventListener('blur', () => setTimeout(() => { if (pick && pick.tid === t.id && document.activeElement !== inp && inp.isConnected) close(false); }, 0));
    suggest();
    return h('div', { class: 't3-find-box' }, inp, list);
  }
  /* The task a send was for, found again once T3 answers: by its id, in its project. */
  function taskById(ref) {
    if (!ref || typeof DB === 'undefined') return {};
    const p = DB.projects.find(x => x.id === ref.pid), t = p && p.todos.find(x => x.id === ref.tid);
    return t ? { p, t } : {};
  }
  /* Keeps the thread on its task: a new one added, one sent to again brought up to date. Not work: Updated, urgency and
     Activity stay, as for a pin. */
  function keepThread(ref, a, s) {
    const { p, t } = taskById(ref);
    if (!p || !a.thread) return;
    const now = Date.now(), list = Array.isArray(t.threads) ? t.threads : [];
    const had = list.find(x => x.id === a.thread);
    if (had) {
      if (isOrigin(had)) had.kind = 'worked';
      had.last = now; if (a.env) had.env = a.env; delete had.settled;             // sent to again: active, and a new tick settles it
      if (s.repick) { had.agent = s.agent || ''; if (s.effort) had.effort = s.effort; else delete had.effort; if (s.ultracode) had.ultracode = true; else delete had.ultracode; }   // on a model of its own from here (1.0.23)
    }
    else list.push({ id: String(a.thread), env: String(a.env || ''), agent: s.agent || '', ...(s.effort ? { effort: s.effort } : {}), ...(s.ultracode ? { ultracode: true } : {}), kind: s.kind || 'build', title: s.title.slice(0, 120), at: now, last: now });
    t.threads = readThreads({ threads: list }).threads || [];
    changed(p, { touch: false });
    if (typeof FullView !== 'undefined' && FullView.live()) FullView.refreshThreads();
    if (typeof AllTasks !== 'undefined') AllTasks.refresh();
  }

  /* ---------- talking to a leader with no task (Talk Without a Task, Rounds 1 and 2) ---------- */
  /* A talk is a question to a building's leader from its panel (77-chat.js), sent as a new T3 thread in the
     building's folder with no task in the city. Once T3 answers, its thread is kept here with the question, so its
     conversation says "your question" and is named by it. Kept 21 days in this browser, as pairings are. */
  const TALKS_KEY = 'nullovation-city:t3Talks', TALK_KEEP = 21 * 864e5;
  const talks = (() => {
    try {
      const v = JSON.parse(localStorage.getItem(TALKS_KEY) || '{}'), now = Date.now();
      return new Map(Object.entries(v && typeof v === 'object' ? v : {}).filter(([, x]) => x && typeof x.ask === 'string' && now - (x.at || 0) < TALK_KEEP));
    } catch (e) { return new Map(); }
  })();
  function keepTalk(id, x) {
    talks.set(String(id), x);
    try { localStorage.setItem(TALKS_KEY, JSON.stringify(Object.fromEntries(talks))); } catch (e) { /* kept while the page stays open */ }
  }
  const talkOf = id => (id && talks.get(String(id))) || null;

  /* What a pick runs on, whole: the model and effort picked, or on T3's default the model and effort it has now (by), where
     T3 has said them. label: all of it in words. */
  function pickOf(p, folder) {
    const agent = agentOf(p), d = agent.provider ? null : defaultFor(folder), by = d ? AGENTS.find(a => a.provider && a.model === d.model) || null : null;
    const effort = agent.provider ? effortOf(p) : d ? EFFORTS.find(x => x.id === d.effort) || null : null, code = ultracodeOf(p, agent), on = agent.provider ? agent : by;
    const name = agentLabel(agent, folder) + (effort ? ', ' + effort.label : '') + (code ? ', Ultracode' : '');
    return { agent, by, a: on, effort, code, label: name, short: name.replace(/^Claude /, ''), x: { model: on ? on.model : d ? d.model : '', effort: effort ? effort.id : '', code } };
  }
  /* The bot that says it, and while open its list, which floats at it: the models on the left and the efforts on the right.
     Open in Claude's panel, a leader's and an attack share it; each says what a pick does next (onModel, onEffort). */
  function agentEls(p, folder, { id, open, toggle, shut, ...on }) {
    const at = pickOf(p, folder), btn = Bots.button(at.x, { id, open, words: at.label, more: 'Click to pick the model and effort T3 runs it on', name: at.agent.short, onclick: toggle });
    return [h('div', { class: 'bt-line' }, btn), open ? Bots.float(pickCols(p, folder, on), btn, shut) : null].filter(Boolean);
  }
  /* The list of a pick. On T3's default the efforts stand as T3 has them, and one pressed takes the default's model with it
     ("let me change the effort if I do, the Opus will be picked downthere (and no longer be the default)"); greyed only
     while T3 has not said its default. */
  function pickCols(p, folder, { keys = '', onModel, onEffort, onCode = null }) {      // with no onCode, no Ultracode
    const { agent, by, a, effort, code } = pickOf(p, folder), own = () => { if (by) { keepAgent(p, by.id); keepEffort(p, effort ? effort.id : EFFORT_DEF); } };
    return agentCols({ keys, rows: AGENTS.map(x => ({ id: x.id, label: agentLabel(x, folder), title: agentHint(x, folder), bot: x.provider ? x.model : (defaultFor(folder) || {}).model || '' })), on: agent.id, efforts: effortsOf(a), effort: effort ? effort.id : '',
      off: a ? null : { head: "Effort: T3's setting", why: "T3's default keeps the effort T3's settings give it: pick a model to pick one" },
      code: !onCode ? null : !a ? { off: 'Pick a model to use it' } : offersCode(a) ? { on: code, set: v => { own(); if (v) codeOn.add(p.id); else codeOn.delete(p.id); onCode(); } } : null,
      onModel: x => { keepAgent(p, x); onModel(x); }, onEffort: x => { own(); keepEffort(p, x); onEffort(x); } });
  }
  /* What an attack's tasks and its analysis run on, each a pick of its own (his note: "The Analayze model should be its own,
     and then the review model should be its own, and the attack default should be its own each associate with its
     action"), kept in this browser beside the building's. They start as the building's stood when they came (once). */
  const ownPick = (p, what) => ({ id: p.id + ':' + what, name: p.name });
  (() => {
    const FLAG = 'nullovation-city:t3OwnPicks';
    try {
      if (localStorage.getItem(FLAG)) return;
      for (const [key, v] of [[AGENT_KEY, saved()], [EFFORT_KEY, savedEfforts()]]) {
        for (const [id, x] of Object.entries(v)) if (!id.includes(':') && id !== 'secretary') for (const what of ['attack', 'analyze']) v[id + ':' + what] = x;
        if (Object.keys(v).length) localStorage.setItem(key, JSON.stringify(v));
      }
      localStorage.setItem(FLAG, '1');
    } catch (e) { /* they start on T3's default */ }
  })();
  /* The list itself: the models on the left, each with its bot, the efforts on the right, each with its bars, greyed with why
     while there is none to pick. An attack's rows open the same list for one task (1.0.23), each button with a name of its own
     there (keys). bot: the model whose bot a row wears, when it is no model itself. heads: the columns' names, for the least
     an analysis may pick. */
  function agentCols({ rows, on, efforts, effort, heads = ['Model', 'Effort'], off = null, code = null, keys = '', onModel, onEffort }) {
    return h('div', { class: 'oc-folders oc-agents oc-two' },
      h('div', { class: 'oc-col', role: 'listbox', 'aria-label': heads[0] === 'Model' ? 'T3 agents' : heads[0] }, h('span', { class: 'oc-col-head', 'aria-hidden': 'true' }, heads[0]), rows.map(x =>
        h('button', { class: 'oc-folder-opt' + (x.id === on ? ' on' : ''), type: 'button', role: 'option', 'aria-selected': String(x.id === on), 'data-agent': x.id, 'data-key': keys ? keys + 'm-' + x.id : null, title: x.title,
          onclick: () => onModel(x.id) }, Bots.icon(x.bot === undefined ? x.id : x.bot), h('span', { class: 'oc-folder-name' }, x.label)))),
      h('div', { class: 'oc-col oc-efforts' + (off ? ' off' : ''), role: 'listbox', 'aria-label': off ? off.head : heads[1], 'aria-disabled': off ? 'true' : null },
        h('span', { class: 'oc-col-head', 'aria-hidden': 'true' }, off ? off.head : heads[1]), efforts.map(x =>
          h('button', { class: 'oc-folder-opt' + (!off && x.id === effort ? ' on' : ''), type: 'button', role: 'option', 'aria-selected': String(!off && x.id === effort),
            'aria-disabled': off ? 'true' : null, 'data-effort': x.id, 'data-key': keys ? keys + 'e-' + x.id : null, title: off ? off.why : x.label + ': ' + x.hint,
            onclick: () => { if (!off) onEffort(x.id); } }, Bots.bars(off ? '' : x.id), h('span', { class: 'oc-folder-name' }, x.label)))),
      /* Ultracode, a row across both columns (A2a, B): apart from the efforts, saying what it costs */
      code ? h('div', { class: 'oc-ultra' + (code.off ? ' off' : '') },
        h('label', { title: code.off || 'T3\u2019s Ultracode: Claude plans workflows of many agents for bigger work, at the effort picked' },
          h('input', { type: 'checkbox', class: 'cb', 'data-ultra': '1', 'data-key': keys ? keys + 'u' : null, checked: !!code.on, disabled: !!code.off,
            onchange: e => code.set(e.target.checked) }), h('span', null, 'Ultracode')),
        h('p', null, code.off ? code.off + '.' : 'Claude plans many agents for it. Uses your limit faster.')) : null);
  }

  /* Writes the send, then follows its link while the click still counts as the user's, as a browser asks before it
     opens a link type of the PC's. With a thread, the helper sends it into that thread (t3 thread send) rather than
     starting one; a task's send names the task, so the thread it lands in is kept on it. A talk (kind 'talk') names
     its question (ask), which its thread is kept with. later: when it goes, for the watcher to send it then. A talk
     with the secretary (secretary) names no folder: the helper keeps hers, and starts it there. */
  async function send({ project: p, folder, text, title, agent, effort, ultracode, task = null, thread = null, kind = 'build', ask = '', files = null, tasks = null, onThread = null, failed = null, on = null, later = null, secretary = false, as = null }) {
    const no = why();
    if (no) { if (on) on({ ok: false, error: no + '.' }); else toast(no + '.', 'error'); return false; }
    if (!folder && !thread && !secretary) {
      const words = "T3 starts a thread in the building's folder: add a link to a folder on this computer.";
      if (on) on({ ok: false, error: words }); else toast(words, 'error');
      return false;
    }
    const w = as || p, a = agent || agentOf(w), e = !thread && a.provider ? effort || effortOf(w) : null, id = newId(), name = String(title || '').trim() || 'the task';
    const u = !thread && offersCode(a) && (ultracode === undefined ? ultracodeOf(w, a) : ultracode);
    const doc = { app: 'nullovation-city', kind: 't3-send', version: 1, id, at: Date.now(), project: p && !secretary ? p.name : '', folder: secretary ? '' : folder, title: name.slice(0, 80), message: text, ...(secretary ? { secretary: true } : {}), ...(files && files.length ? { files: ChatFiles.wire(files), ...(kind === 'talk' && !ask ? { untitled: true } : {}) } : {}),      // a talk with no words: T3 names it
      ...(thread ? { thread: thread.id } : a.provider ? { provider: a.provider, model: a.model, effort: e.id, ...(u ? { ultracode: true } : {}) } : {}), ...(later ? { later } : {}) };
    try { await ClaudeWork.write(SUB + '/send-' + id + '.json', JSON.stringify(doc)); } catch (e) {
      const words = 'The city could not write the send into the Claude folder' + (e && e.name ? ' (' + e.name + ')' : '') + '.';
      if (on) on({ ok: false, error: words }); else toast(words, 'error');
      return false;
    }
    follow('nullovation-t3:send/' + id);
    if (u && ultracode === undefined) codeOn.delete(w.id);          // off again after the send (A2b)
    const tname = task ? task.text : name;
    pending.set(id, { p, title: name, at: Date.now(), test: false, taken: false, name: tname, kind, ask, onThread, failed, on, secretary, thread: thread ? thread.id : '',
      agent: thread ? thread.agent : a.short, effort: thread ? thread.effort || '' : e ? e.id : '', ultracode: thread ? !!thread.ultracode : u,
      ref: task && p ? { pid: p.id, tid: task.id } : null, args: { project: p, folder, text, title, agent: a, effort: e, ultracode: u, task, thread, kind, ask, tasks } });
    const runs = !thread && a.provider && e ? ', on ' + a.label + ' at ' + e.label + ' effort' + (u ? ' with Ultracode' : '') : '';
    if (kind !== 'analysis' && !on) toast(thread ? 'Sending ' + tname + ' to its T3 thread.' : kind === 'talk' ? 'Sending your question to T3' + runs + '.' : 'Sending ' + name + ' to T3' + runs + '.');
    watch(0);
    return true;
  }
  /* ---------- talking back (0.1.94, City as My Terminal, Round 1, R1 to R3) ---------- */
  /* A reply or an answer goes as a send does: written into the Claude folder, its link followed on the click, the
     helper doing it in T3. A reply names its mode: steer (a running turn, R2), auto (an idle thread starts on it) or
     queue (the next turn, R2); an answer names the request and each question's answer (R3, i6). From a leader's panel
     (The Leader's Terminal, M2, 12) no toast says how it went: extra.on hears it, { ok, message, run, delivery } once T3
     has it, else why not, and the message there wears it as its mark. */
  async function talk(p, w, doc, say, extra = {}) {
    const no = why(), out = words => { if (extra.on) extra.on({ ok: false, error: words }); else toast(words, 'error'); return false; };
    if (no) return out(no + '.');
    if (!w || !w.id) return false;
    const id = newId(), name = String(w.title || '').trim() || 'its thread';
    const full = { app: 'nullovation-city', kind: 't3-send', version: 1, id, at: Date.now(), project: p ? p.name : '', folder: w.folder || '', title: name.slice(0, 80), thread: w.id, ...doc };
    try { await ClaudeWork.write(SUB + '/send-' + id + '.json', JSON.stringify(full)); } catch (e) {
      return out('The city could not write it into the Claude folder' + (e && e.name ? ' (' + e.name + ')' : '') + '.');
    }
    follow('nullovation-t3:send/' + id);
    pending.set(id, { p, title: name, name, at: Date.now(), test: false, taken: false, talk: true, action: doc.action, mode: doc.mode || '', request: doc.request || '', env: w.env, thread: w.id, ...extra });
    if (!extra.on) toast(say);
    watch(0);
    return true;
  }
  /* agent: the model and effort picked for the conversation a moment ago, which T3 changes it to first (M2, 15's note:
     "make me able to switch model like in T3"). */
  const withFiles = files => (files && files.length ? { files: ChatFiles.wire(files) } : {});      // pictures and files, saved in the Claude folder already
  const reply = (p, w, text, mode, on, agent = null, files = null, later = null) => talk(p, w, { action: 'reply', mode, message: text, ...withFiles(files), ...(later ? { later } : {}), ...(agent && mode !== 'steer' ? { provider: agent.provider, model: agent.model, effort: agent.effort, ...(agent.ultracode ? { ultracode: true } : {}) } : {}) }, '', { on });
  const answer = (p, w, request, answers, on, files = null) => talk(p, w, { action: 'answer', request, answers, ...withFiles(files) }, '', { on });
  /* Done Answering on a round's page (0.2.2, Done until 0.2.15): the word "done", as a reply, so Claude reads the
     round's answers and goes on. An idle thread starts on it; a busy one takes it as its next turn, interrupting
     nothing. A thread the task keeps needs no watcher: t3 thread send names it alone. also: what else the click did,
     said after it ("2 questions count as skipped."). failed: what to put back when T3 did not take it (1.0.20). */
  const done = (p, w, { also = '', message = 'done', failed = null } = {}) => talk(p, w, { action: 'reply', mode: 'auto', message }, 'Telling Claude you are done.' + (also ? ' ' + also : ''), { done: true, failed });
  /* In an attack, a round moves on with what you leave open (Moving an Attack Along, Round 1, row 2): Go on without my
     answers, or Done Answering on one you answered in part. Claude takes what it recommended, and thinks through
     itself what it recommended nothing for. */
  const TAKE = 'For each of them go with what you recommended, and where you recommended nothing think it through yourself and decide. Do not ask me about them again.';
  const leftText = (title, left, what) => 'done. I left ' + left + ' ' + what + ' of ' + title + ' open on purpose. ' + TAKE;
  const without = (p, w, title, { brainstorm = false, failed = null } = {}) => talk(p, w, { action: 'reply', mode: 'auto', message: 'Go on without my answers to ' + title + '. '
    + (brainstorm ? 'Take what is in it so far and think the rest through yourself.' : TAKE.replace('For each of them', 'For each question')) + ' Then go on with the task.' },
    'Telling Claude to go on without your answers.', { without: true, failed });
  /* Commit and push (his task "Allow Committing by adding commit and Push button", Commit and Push Button, Round 1): the
     commit message Claude sent, as it showed on the card (R1, r8), sent into the thread as a reply, as Done Answering
     sends "done"; Claude commits and pushes by the skill's commit rules and says so with a committed change. Its first
     line names the skill's rules, which say this message is the user pressing the button (R2). */
  function commitText(commits) {
    const one = commits.length === 1;
    const lines = ['Commit and push, as the nullovation-city skill\'s commit rules say (references/commit.md), with exactly ' + (one ? 'this message.' : 'these ' + commits.length + ' commits, in order.')];
    commits.forEach((c, i) => {
      lines.push('', ...(one ? [] : ['Commit ' + (i + 1) + ' of ' + commits.length]), 'Summary: ' + c.summary, 'Description:', c.description);
      if (c.files && c.files.length) lines.push('Files: ' + c.files.join(', '));
    });
    lines.push('', 'Once it is pushed, send Nullovation City an update with a committed change.');
    return lines.join('\n');
  }
  const commit = (p, w, commits) => talk(p, w, { action: 'reply', mode: 'auto', message: commitText(commits) }, 'Telling Claude to commit and push.', { commit: true });
  function saidTalk(s, a) {
    if (s.on) { s.on(a); readWatch(); return; }
    const lead = s.p && typeof Leaders !== 'undefined' ? Leaders.toastLead(s.p) : null;
    const open = s.env && s.thread ? [{ label: 'Check T3', run: () => follow(threadHref(s.env, s.thread)) }] : [];        // Check T3, Round 1, M2: the name everywhere
    if (!a.ok) {
      if (s.failed) s.failed();
      toast(String(a.error || 'T3 did not take it.'), 'error', a.down ? [{ label: 'Open T3', run: () => follow(s.env && s.thread ? threadHref(s.env, s.thread) : T3_WINDOW) }] : open);
      return;
    }
    const words = s.done ? 'Told Claude you are done on ' + s.name + '.' : s.without ? 'Told Claude to go on without your answers on ' + s.name + '.'
      : s.commit ? 'Told Claude to commit and push on ' + s.name + '.' : 'Sent to Claude on ' + s.name + '.';
    toast(words, '', open, { lead });
    readWatch();
  }
  /* ---------- an attack (1.0.0, The New Attack System; docs/attack-plan.md) ---------- */
  /* An attack goes as a send does: written into the Claude folder as t3/attack-<id>.json, its link followed on the
     click, nullovation-t3:attack/<id>. The helper starts every task's thread in its own copy of the folder and hands the
     attack to the watcher; its answer goes to the Attack popup (onAnswer), which keeps the threads on their tasks. With
     do: 'waves' it starts nothing: it gives the watcher the waves to come of a running attack as they are now, their
     tasks' copies with them, so what Claude is told never comes from the folder alone. */
  async function attack(doc, onAnswer, kind = 't3-attack', what = 'the attack') {
    const no = why();
    if (no) { toast(no + '.', 'error'); return false; }
    const id = newId(), file = 'attack-' + id + '.json';
    try { await ClaudeWork.write(SUB + '/' + file, JSON.stringify({ app: 'nullovation-city', kind, version: 1, id, at: Date.now(), ...doc })); } catch (e) {
      toast('The city could not write ' + what + ' into the Claude folder' + (e && e.name ? ' (' + e.name + ')' : '') + '.', 'error');
      return false;
    }
    follow('nullovation-t3:attack/' + id);
    pending.set(id, { p: null, title: what, name: what, at: Date.now(), test: false, taken: false, attack: true, file, onAnswer });
    watch(0);
    return true;
  }
  /* Review it (Extra Review, Round 2, part 14): one review asked for by hand, of a merged task or of work that waits for its
     commit, written and followed the same way, since it carries what the task asked. */
  const lookAt = (doc, onAnswer) => (!watchLive() || !watched.looking ? (toast((why() || (!watchLive() ? 'The T3 watcher is not running. The T3 setup starts it, in Settings, Links' : LOOKS_OLD)) + '.', 'error'), Promise.resolve(false)) : attack(doc, onAnswer, 't3-look', 'the review'));
  const LOOKS_OLD = 'Run the T3 setup again, in Settings, Links, so a second Claude can review what you pick';
  /* Carry on and Merge it now, in a running attack (Moving an Attack Along, Round 1, rows 5 and 6): the city asks the
     watcher with t3/go-<id>.json, which names the attack and the task (or finish, its last step) and nothing to say; the
     watcher takes it at its next look and sends its own words into the conversation that stopped. */
  const goOn = (attack, key) => askWatcher('go', { attack, key }, 'going', 'so a task can carry on from here');
  /* Letting go of a task in a running attack, or with no key stopping the whole attack (1.0.21), asked the same way with
     t3/let-<id>.json: a name of its own, so a watcher from before never takes it for an ask to carry on. */
  const letGo = (attack, key = '') => askWatcher('let', key ? { do: 'let', attack, key } : { do: 'stop', attack }, 'letting', 'so the city can let go of a task and stop an attack');
  /* The model and effort of a task in a running attack, or of its merges, changed from its row, and the waves that would
     start by themselves let be (1.0.23), asked the same way with t3/tune-<id>.json; since 1.0.24 Extra review too, on or
     off, and one task on without its review; I read the code first, on or off for the merges still to come; and Wait, on a task
     that would go on a minute after its round was answered (do hold); which tasks are reviewed, and everything together (do look); and I'm leaving and I'm back, told to an attack's
     leader (do leave, do back). */
  const tune = (attack, doc) => (doc.do === 'look' ? askWatcher('tune', { attack, ...doc }, 'looking', 'so a second Claude can review what you pick') : doc.do === 'review' || doc.do === 'skip' ? askWatcher('tune', { attack, ...doc }, 'reviewing', 'so a second Claude can review its tasks')
    : doc.do === 'readFirst' ? askWatcher('tune', { attack, ...doc }, 'readFirst', 'so each task\u2019s code can wait for you to read it')
    : doc.do === 'hold' ? askWatcher('tune', { attack, ...doc }, 'answering', 'so an answered round can wait for you')
    : doc.do === 'leave' || doc.do === 'back' ? askWatcher('tune', { attack, ...doc }, 'leaving', 'so an attack can go on without you')
    : askWatcher('tune', { attack, ...doc }, 'tuning', 'so a running attack can change a task\u2019s model'));
  /* What you decide on an attack whose branch came back (Take it from here, 75-oneclick.js), asked the same way with
     t3/one-<id>.json: do try or home, your folder on its branch or off it again; out, with a task's key; keep; or throw. */
  const askOne = (attack, doc) => askWatcher('one', { attack, ...doc }, 'oneClick', 'so an attack\u2019s branch can be tried, kept or thrown away');
  async function askWatcher(name, doc, knows, so, kind = 't3-attack-' + name) {
    const no = why() || (!watchLive() ? 'The T3 watcher is not running. The T3 setup starts it, in Settings, Links' : !watched.running ? 'T3 is closed: open it, then try again'
      : !watched[knows] ? 'Run the T3 setup again, in Settings, Links, ' + so : '');
    if (no) { toast(no + '.', 'error'); return false; }
    const id = newId();
    try { await ClaudeWork.write(SUB + '/' + name + '-' + id + '.json', JSON.stringify({ app: 'nullovation-city', kind, version: 1, id, at: Date.now(), ...doc })); } catch (e) {
      toast('The city could not write it into the Claude folder' + (e && e.name ? ' (' + e.name + ')' : '') + '.', 'error');
      return false;
    }
    return id;
  }
  /* A message that waits for its hour: another time, now, or back (76-later.js), asked with t3/later-<id>.json, which names it.
     T3 can be closed for it, but to send it now. quiet: an ask of the city's own, with no word when it cannot be made. */
  async function askLater(doc, quiet = false) {
    const no = why() || (!watchLive() ? 'The T3 watcher is not running. The T3 setup starts it, in Settings, Links' : doc.do === 'now' && !watched.running ? 'T3 is closed: open it, then try again' : '');
    if (no) { if (!quiet) toast(no + '.', 'error'); return false; }
    const id = newId();
    try { await ClaudeWork.write(SUB + '/later-' + id + '.json', JSON.stringify({ app: 'nullovation-city', kind: 't3-later-ask', version: 1, id, at: Date.now(), ...doc })); } catch (e) {
      if (!quiet) toast('The city could not write it into the Claude folder' + (e && e.name ? ' (' + e.name + ')' : '') + '.', 'error');
      return false;
    }
    return id;
  }
  /* Stop, and another model, on one conversation (The Leader's Terminal, M2, 14 and 15), asked the same way with
     t3/chat-ask-<id>.json; how it went is said in the conversation's own file, by the id these return. */
  const stopTurn = thread => askWatcher('chat-ask', { do: 'stop', thread }, 'chats', 'so Stop works from here', 't3-chat-ask');
  const changeAgent = (thread, a) => askWatcher('chat-ask', { do: 'agent', thread, provider: a.provider, model: a.model, effort: a.effort, ...(a.ultracode ? { ultracode: true } : {}) }, 'chats', 'so a conversation can change its model from here', 't3-chat-ask');
  /* A file of this PC that a conversation names, brought as it is now (76-chatlinks.js): asked with t3/chat-ask-<id>.json,
     naming the conversation and the path, and answered as t3/<id>.done.json: { text } for a document, { file } for a
     picture's copy in t3/files, or { why }. null when nothing came in time. */
  const bringsFiles = () => !why() && watchLive() && watched.running && watched.docs;
  async function bringFile(thread, path) {
    const id = await askWatcher('chat-ask', { do: 'file', thread, path }, 'docs', 'so a document opens here', 't3-chat-ask'), until = Date.now() + BRING_MS, name = SUB + '/' + id + '.done.json';
    while (id && Date.now() < until) {
      await new Promise(ok => setTimeout(ok, 150));
      let d = null;
      try { d = JSON.parse(await ClaudeWork.read(name)); } catch (e) { continue; }      // not there yet, or being swapped
      if (!d || d.app !== 'nullovation-city' || d.id !== id) continue;
      try { await ClaudeWork.remove(name); } catch (e) { /* the helper clears it after a day */ }
      return d.ok ? { text: typeof d.text === 'string' ? d.text : null, file: (ChatFiles.readList([{ name: 'a picture', file: d.file }])[0] || {}).file || '' } : { why: str(d.why, 300) };
    }
    return null;
  }
  /* The Attack popup asks the watcher whether each building's folder can be attacked: t3/attack-check.json, written
     again while the popup is open, and the watcher answers in watch.json for as long as the ask is fresh. Since 1.0.21
     the same ask names the branches attacks left behind, for what still waits on each. */
  let checkedAt = 0, checkedSig = '';
  async function checkFolders(list, branches = []) {
    const sig = JSON.stringify([list, branches]);
    if (why() || (sig === checkedSig && Date.now() - checkedAt < 30e3)) return;
    checkedAt = Date.now(); checkedSig = sig;
    try { await ClaudeWork.write(SUB + '/attack-check.json', JSON.stringify({ app: 'nullovation-city', kind: 't3-attack-check', version: 1, at: Date.now(), folders: list, branches })); } catch (e) { checkedSig = ''; }
  }
  /* The commit messages waiting on the cards, for the watcher to look for in git (Commits You Made Yourself, Round 1):
     t3/commit-check.json, written again while any waits, and answered in watch.json's commits. */
  let commitsAt = 0, commitsSig = '[]';
  async function checkCommits(list) {
    const sig = JSON.stringify(list);
    if (why() || !watchLive() || !watched.committing || (sig === commitsSig && (!list.length || Date.now() - commitsAt < 30e3))) return;
    commitsAt = Date.now(); commitsSig = sig;
    try { await ClaudeWork.write(SUB + '/commit-check.json', JSON.stringify({ app: 'nullovation-city', kind: 't3-commit-check', version: 1, at: Date.now(), commits: list })); } catch (e) { commitsSig = ''; }
  }
  /* A watcher from before it looked for them: a commit you make yourself stays on the card until the setup runs again. */
  const missesCommits = () => watchLive() && !watched.committing;
  const folderState = f => (watchLive() && watched.folders && f && watched.folders[f] && typeof watched.folders[f] === 'object' ? watched.folders[f] : null);
  /* Settings' Test T3 link: the helper answers, saying whether T3's command is there and T3 is running. */
  async function test() {
    if (why()) { toast('Connect the Claude folder first, in Claude Code at work above, and let the city write there: T3 sends go through it.', 'error'); return false; }
    const id = newId();
    follow('nullovation-t3:test/' + id);
    pending.set(id, { p: null, title: '', at: Date.now(), test: true, taken: true });
    toast('Asking the T3 helper to answer.');
    watch(0);
    return true;
  }
  function watch(ms = EVERY) { clearTimeout(timer); if (pending.size) timer = setTimeout(poll, ms); }
  let busy = false;
  async function poll() {
    if (busy) return watch();
    busy = true;
    const now = Date.now();
    for (const [id, s] of [...pending]) {
      let answer = null;
      try { answer = JSON.parse(await ClaudeWork.read(SUB + '/' + id + '.done.json')); } catch (e) { answer = null; }
      if (answer && answer.app === 'nullovation-city' && answer.id === id) {
        pending.delete(id);
        try { await ClaudeWork.remove(SUB + '/' + id + '.done.json'); } catch (e) { /* the helper clears it after a day */ }
        said(s, answer);
        continue;
      }
      if (!s.taken && now - s.at > TAKE_MS) {
        let left = false;
        const file = s.file || 'send-' + id + '.json';                  // an attack's ask has its own name (1.0.0)
        try { left = (await ClaudeWork.read(SUB + '/' + file)) != null; } catch (e) { left = false; }
        if (left) {
          pending.delete(id);
          try { await ClaudeWork.remove(SUB + '/' + file); } catch (e) { /* the helper clears it after a day */ }
          const words = 'T3 did not pick up ' + s.title + '. Has the T3 setup run on this PC? It is in Settings, Links.';
          if (s.failed && s.failed() === false) continue;             // cancelled meanwhile: nothing to say
          if (s.attack) s.onAnswer({ ok: false, error: words }); else if (s.on) s.on({ ok: false, error: words }); else toast(words, 'error');
          continue;
        }
        s.taken = true;                               // the helper took it and T3 is starting the thread
      }
      if (s.test && now - s.at > TAKE_MS) { pending.delete(id); toast('No answer from the T3 helper: the T3 setup has not run on this PC, or the browser did not open the link.', 'error'); continue; }
      if (now - s.at > RUN_MS) {
        pending.delete(id);
        if (s.attack) { s.onAnswer({ ok: false, late: true, error: 'No word from T3 on the attack yet. Look in T3 Code.' }); continue; }
        const th = s.talk ? { id: s.thread, env: s.env } : s.args && s.args.thread;       // the thread it went into, else T3 Code itself
        if (s.failed && s.failed() === false) continue;
        if (s.on) { s.on({ ok: false, late: true, error: 'No word from T3 yet. Look in T3 before you send it again.' }); continue; }
        toast('No word from T3 on ' + s.title + ' yet. Look in T3 Code.', 'error', checkAct(th));
      }
    }
    busy = false;
    watch();
  }
  /* ---------- a send held while T3 is closed (0.1.91, City as My Terminal, Round 1, L3) ---------- */
  /* T3 runs only while its app is open. A send it could not take waits, and its building's leader says so in a bubble
     by itself, with Open T3 and Send it; it answers your own click, so it opens at once where there is room, and a
     toast says it where there is not. Sent again, it goes as it would have. Since 0.3.32 (Messages Stay, Round 1:
     nothing goes on a reload) it is kept in this browser, by its building's and task's ids, so a reload keeps it and
     its news; until 0.3.31 a reload lost the send and its news with it. */
  const HELD_KEY = 'nullovation-city:t3Held';
  const heldSends = (() => {                          // id -> the send, as it can be kept: { pid, tid, folder, text, title, agent, effort, thread, kind, ask, tasks, name, key }
    try { const v = JSON.parse(localStorage.getItem(HELD_KEY) || '{}'); return new Map(Object.entries(v && typeof v === 'object' ? v : {})); } catch (e) { return new Map(); }
  })();
  function keepHeld() {
    try { if (heldSends.size) localStorage.setItem(HELD_KEY, JSON.stringify(Object.fromEntries(heldSends))); else localStorage.removeItem(HELD_KEY); } catch (e) { /* this visit only */ }
  }
  /* A kept send's arguments again, its building and task found by id, its agent and effort by theirs; none once its
     building is gone. */
  function argsOf(x) {
    const p = x && getProject(x.pid);
    if (!p) return null;
    const task = x.tid ? p.todos.find(t => t.id === x.tid) || null : null;
    const was = x.thread && task ? threadsOf(task).find(w => w.id === x.thread.id) || x.thread : x.thread || null, thread = isOrigin(was) ? null : was;
    return { project: p, folder: x.folder, text: x.text, title: x.title, agent: x.agent ? resolve(x.agent) : agentOf(p),
      effort: x.effort ? EFFORTS.find(e => e.id === x.effort) || null : null, ultracode: !!x.ultracode, task, thread, kind: x.kind, ask: x.ask || '', tasks: Array.isArray(x.tasks) ? x.tasks : null };
  }
  function holdSend(s) {
    const hid = newId(), a = s.args, t = a.task, p = s.p;
    const key = 't3closed:' + p.id + ':' + (t ? t.id : s.name);
    for (const [k, v] of heldSends) if (v.key === key) heldSends.delete(k);   // the same send again replaces the one waiting
    heldSends.set(hid, { pid: p.id, tid: t ? t.id : '', folder: a.folder, text: a.text, title: a.title, agent: a.agent ? a.agent.id : '', effort: a.effort ? a.effort.id : '', ...(a.ultracode ? { ultracode: true } : {}),
      thread: a.thread || null, kind: a.kind, ...(a.ask ? { ask: a.ask } : {}), ...(a.tasks ? { tasks: a.tasks } : {}), name: s.name, key });
    keepHeld();
    const it = typeof News !== 'undefined' ? News.add(p, 't3closed', { task: s.name }, { ref: { held: hid, tid: t ? t.id : '', direct: true }, key }) : null;
    setTimeout(() => {
      if (it && News.showing(it.id)) return;
      toast('T3 Code is not running, so ' + s.name + ' waits in News.', 'error', [{ label: 'Open T3', run: () => openApp(hid) }]);
    }, 150);
  }
  /* A send waiting, while its building is there, and its task when it is about one: deleted, there is nothing to send,
     and its message goes with it (Undo brings both back). */
  const held = id => { const x = id ? heldSends.get(id) : null, p = x && getProject(x.pid); return p && (!x.tid || p.todos.some(t => t.id === x.tid)) ? x : null; };
  /* T3's window: the task's thread when it has one, else T3 as it was left. Windows starts T3 for it. */
  function openApp(id) {
    const a = argsOf(held(id)), th = a && a.task ? latest(a.task) : null;
    follow(th && th.env ? threadHref(th.env, th.id) : T3_WINDOW);
  }
  function retry(id) {
    const a = argsOf(held(id));
    heldSends.delete(id);
    keepHeld();
    return !a ? false : a.kind === 'analysis' && typeof Attack !== 'undefined' ? Attack.sendRead(a) : send(a);     // an analysis locks its building as Analyze does
  }
  function said(s, a) {
    if (s.attack) { s.onAnswer(a); return; }
    if (s.talk) { saidTalk(s, a); return; }
    if (s.test) {
      toast(a.running ? 'T3 links work, and T3 Code is running.' : a.t3 ? 'T3 links work, but T3 Code is not running: open it before you send.'
        : "T3 links work, but T3 Code's t3 command was not found on this PC: open T3 Code once.", a.running ? '' : 'error');
      return;
    }
    if (!a.ok && s.failed && s.failed() === false) return;
    if (a.later) { s.on(a); readWatch(); return; }                       // put aside for its hour
    if (!a.ok && s.on) { s.on(a); return; }                              // a talk from a leader's panel, which says it there
    if (!a.ok && s.p && (a.down || /^T3 Code is not running/.test(String(a.error || '')))) { holdSend(s); return; }
    if (!a.ok) { toast(String(a.error || 'T3 could not start the thread.'), 'error', checkAct(s.args && s.args.thread)); return; }   // sent into a thread: Check T3 on it
    /* A helper from before 0.2.11 knows no effort, and T3 starts the thread on its own: said, so the setup runs again,
       and the thread keeps no effort it does not run on. */
    const noEffort = !s.thread && !!s.effort && a.effort !== s.effort;
    if (noEffort) s.effort = '';
    const noCode = !s.thread && !!s.ultracode && a.ultracode !== true;   // the same for Ultracode
    if (noCode) s.ultracode = false;
    const oldHelper = (noEffort ? ' T3 started it at its own effort: run the T3 setup again, in Settings, Links, so the effort picked reaches T3.' : '')
      + (noCode ? ' T3 started it without Ultracode: run the T3 setup again, in Settings, Links, so the switch reaches T3.' : '');
    if (s.ref) keepThread(s.ref, a, s);
    if (s.onThread && a.thread) s.onThread({ thread: String(a.thread), env: String(a.env || '') });   // whose waves the Attack panel waits for (1.0.23)
    if (s.kind === 'talk' && a.thread && !s.secretary) keepTalk(a.thread, { pid: s.p ? s.p.id : '', ask: s.ask, env: String(a.env || ''), at: Date.now() });
    if (s.on) { s.on(a); if (oldHelper) toast(oldHelper.trim(), 'error'); readWatch(); return; }
    /* a send that went makes any held for the same task, or the same title, needless: they go, and their news with them */
    let gone = false;
    for (const [k, v] of heldSends) if (v.tid && s.args.task ? v.tid === s.args.task.id : v.name === s.name) { heldSends.delete(k); gone = true; }
    if (gone) keepHeld();
    if (typeof News !== 'undefined') News.renderSection();
    const lead = s.p && typeof Leaders !== 'undefined' ? Leaders.toastLead(s.p) : null;
    const open = a.env && a.thread ? [{ label: 'Check T3', run: () => follow(threadHref(a.env, a.thread)) }] : [];        // Check T3, Round 1, M2: the name everywhere
    /* A helper from before 0.1.90 knows no thread to send into, and starts a new one: said, so the setup runs again. */
    const old = s.thread && a.thread !== s.thread;
    if (s.thread && !old) { toast('Sent to its T3 thread: ' + s.name + '.', '', open, { lead }); return; }
    if (s.kind === 'talk') {                         // a talk: its answer comes to the leader's card, waiting in News
      toast('Sent your question to Claude: “' + cutWord(s.ask || s.title, 80) + '”.' + (a.added ? ' T3 has its folder as a project now.' : '') + oldHelper, '', open, { lead });
      readWatch();
      return;
    }
    if (s.kind === 'analysis' && !a.added && !oldHelper) return;          // the Attack panel says it, locked until its waves are in
    toast('Sent to T3: ' + s.title + '.' + (a.added ? ' T3 has its folder as a project now.' : '')
      + (old ? ' It started a new thread: run the T3 setup again, in Settings, Links, so the city can send into a task\'s thread.' : '')
      + oldHelper, '', open, { lead });
  }

  return { AGENTS, TILES, TILE_NOTES, tiles, setTiles, agentOf, keepAgent, EFFORTS, effortOf, keepEffort, effortName, why, send, test, threadHref, pending: () => pending.size,
    account, accounts: () => accounts, setAccount, accountName, onAccount, threadAccount, modelsOn, accountWhy: why,      // the Claude account the city is on (Claude Account, Round 1)
    effortsOf, offersCode, ultracodeOf, agentLabel, agentHint, defaultFor, shortOf, KNOWN,                // T3's models from T3 itself (1.0.13)
    threadsOf, latest, originOf, originEl, stateOf, whereOf, openThread, here, openHere, openTitle, rowButton, taskList, held, retry, openApp, reply, answer, done, without, leftText, commit, commitText, checkCommits, missesCommits,
    watched: () => (watchLive() ? watched : null), watchedThread, isSettled, settledSince, watchWords, sessionThread, pairedOf, threadById, lastOf, T3_STATE,
    openWatched: w => { if (w && w.env && w.id) follow(threadHref(w.env, w.id)); }, readWatch,
    mergeChat, setupHere, updates, skillHere,
    laterSaid, askLater, keepTalk, secretary: () => (watched && watched.secretary) || null,      // her folder, her key and how new what she knows is, in its last word
    settles, setSettles, ticked, unticked, isTicked, resettle,  // ticking a task settles its T3 threads (0.1.98)
    viewChats, chatOf, keepsChats, onChat: fn => chatSubs.add(fn), stopTurn, changeAgent, bringsFiles, bringFile, T3_WINDOW,          // whole conversations, in a leader's panel
    closed: () => !!(watchLive() && !watched.running), stopped, watching: () => watchLive(), heardAt: () => (watched ? watched.at : 0),
    fromUpdate, workedOn, onlyAdded, link, unlink, keepers, addedIn, picking: tid => !!pick && pick.tid === tid,   // linking threads (0.2.10)
    attack, lookAt, looksSaid: () => (watched && watched.looks) || [], checkFolders, folderState, keepThread, follow, goOn, letGo, tune, askOne, resolve, agentCols, agentFor, runsNow, keptThread, askWatcher,      // an attack (1.0.0), what moves it along (1.0.20), and what is let go of (1.0.21)
    talkOf, settleThread, stopThread, agentEls, pickOf, pickCols, ownPick, threadBot,                                          // talking to a leader with no task (1.0.15)
    attacking: () => !!(watchLive() && watched.attacking), several: () => !!(watchLive() && watched.several),      // it runs several attacks at once (1.0.25)
    watchedAttacks: () => (watchLive() && watched.attacks) || [], attacksSaid: () => (watched && watched.attacks) || [], picturesOf, able: what => !!(watched && watched[what]),   // its last word on them, and what it can do, the watcher away or not
    MARKS, TASK_LOOKS, LOOK_DEF, look, setLook, isWorking, waitsOnYou, dressRow, sample,   // T3 at work (0.2.9)
    _crew: () => ({ legs, drones: crewNow() }),                              // Claude's drones round the mark, for the tests (0.2.18)
    _test: { times: (take, run, bring = 12000) => { TAKE_MS = take; RUN_MS = run; BRING_MS = bring; }, warned: v => { orgWarned = !!v; }, readChats } };
})();
