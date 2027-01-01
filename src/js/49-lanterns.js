/* Lanterns (Fun Things, Round 1, "Build it", as its mock drew them): each task finished goes up over its building as a
   paper lantern on a cord and stays there for the night, past midnight, since a third of his tasks are finished after
   it. A city's day starts at 5 in the morning: the first time he is at the city on a later day, the lanterns of the days
   before let go, one after another, and fly away in front of him; with a panel or a status card over the map, or the tab out of view they
   wait. A building wears 12 at most: one more, and its oldest lets go to make room.
   They come from the finished tasks themselves, so a tick anywhere counts, another synced city's too, a repeat for each
   time it is ticked, and reopening a task takes its lantern down. Resting the mouse on one says its task, a click opens
   it. Only what has flown away is kept, in this browser. Their own switch, in Settings, Look; hidden in Edit City; on
   Still they hang still and are simply gone the next day. */
const Lanterns = (() => {
  const KEY = 'nullovation-city:lanterns', DAY_H = 5, MAX = 12;
  const RISE = 1400, SETTLE = 2500, FLIGHT = 14000;                 // ms: going up, seen before they let go, and until the last is out of sight
  let on = true, freed = null, clock = () => Date.now();
  let lists = new Map(), flying = [], primed = false, lastDraw = 0, calmAt = 0, seenAt = 0;   // lists: a building's id -> its lanterns

  /* ---------- kept in this browser: the switch, and the time up to which they have flown ---------- */
  function read() {
    let v = null;
    try { v = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { /* as new */ }
    on = !(v && v.off); freed = v && Number.isFinite(v.freed) ? v.freed : null;
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify({ ...(on ? {} : { off: true }), ...(freed == null ? {} : { freed }) })); } catch (e) { /* this visit only */ } }
  read();
  /* When the city's day that holds a moment started. */
  function dayStart(ts) { const d = new Date(ts); return new Date(d.getFullYear(), d.getMonth(), d.getDate() - (d.getHours() < DAY_H ? 1 : 0), DAY_H).getTime(); }
  /* What is still up counts from here: until the first ones fly, from the start of yesterday. */
  const since = now => { if (freed != null) return freed; const d = new Date(dayStart(now)); d.setDate(d.getDate() - 1); return d.getTime(); };

  /* ---------- which tasks hang over a building, the oldest first ---------- */
  function finished(p, now = clock()) {
    const from = since(now), out = [];
    for (const t of p.todos) {
      if (t.done) { if (t.doneAt >= from && t.doneAt <= now + 60000) out.push({ key: t.id, tid: t.id, at: t.doneAt }); continue; }
      if (!t.repeat || isSchedule(t)) continue;                      // a repeat moves on when ticked: Activity's Done lines say when
      const got = [], text = String(t.text).slice(0, 290);
      for (const e of [...(p.activity || [])].sort((a, b) => a.at - b.at)) {
        if (e.at < from) continue;
        if (e.text.slice(0, 296) === 'Done: ' + text) got.push(e.at);
        else if (e.text.slice(0, 300) === 'Reopened: ' + text) got.pop();
      }
      for (const at of got) out.push({ key: t.id + '@' + at, tid: t.id, at });
    }
    return out.sort((a, b) => a.at - b.at);
  }
  /* Each lantern keeps its place in the bunch while others come and go. */
  function refresh() {
    const now = clock(), t = performance.now(), next = new Map();
    let moved = false;
    for (const p of DB.projects) {
      const had = lists.get(p.id) || [], all = finished(p, now), want = all.slice(-MAX), kept = new Map(had.map(l => [l.key, l]));
      const mine = want.map(w => kept.get(w.key)).filter(Boolean), taken = new Set(mine.map(l => l.slot));
      for (const l of had) if (!mine.includes(l)) { moved = true; if (all.some(w => w.key === l.key)) fly(p, l, t); }   // pushed out by a newer one
      for (const w of want) {
        if (kept.has(w.key)) continue;
        let slot = 0; while (taken.has(slot)) slot++;
        taken.add(slot); moved = true;
        mine.push({ ...w, slot, born: primed && !Motion.still() ? t : 0 });
      }
      if (mine.length) next.set(p.id, mine);
    }
    if (!moved && next.size === lists.size) return;
    lists = next; MapView.invalidate();
  }

  /* ---------- letting go ---------- */
  function fly(p, l, t, wait = 0) {
    if (!on || Motion.still() || !p.plot) return;
    const q = place(p, p.plot.u, p.plot.v, l.slot, t);
    flying.push({ pid: p.id, x: q.x, y: q.y, ph: q.ph, color: q.color, t0: t + wait });
  }
  function letGo() {
    const now = clock(), t = performance.now(), start = dayStart(now);
    for (const [id, list] of lists) {
      const p = getProject(id);
      if (p) for (const l of list) if (l.at < start) fly(p, l, t, (l.slot * 370 + hashStr(id) % 1300) % 2400);
      lists.set(id, list.filter(l => l.at >= start));
    }
    freed = start; save(); refresh(); MapView.invalidate(); MapView.kick();
  }
  /* Once a second. They let go only in front of him: he opened the city or touched it since the day began, and the map
     has been in view, with nothing over it, long enough to see them up. */
  function tick() {
    if (document.hidden) { calmAt = 0; return; }
    refresh();
    if (Hold.covered()) { calmAt = 0; return; }
    const start = dayStart(clock()), t = performance.now();
    if (!calmAt) calmAt = t;
    if (seenAt < start || t - calmAt < SETTLE) return;
    for (const list of lists.values()) if (list.some(l => l.at < start)) { letGo(); return; }
  }
  function init() {
    seenAt = clock(); refresh(); primed = true;
    for (const ev of ['pointerdown', 'pointermove', 'keydown', 'wheel']) addEventListener(ev, () => { seenAt = clock(); }, { passive: true, capture: true });
    addEventListener('storage', e => { if (e.key === KEY) { read(); refresh(); MapView.invalidate(); } });
    setInterval(tick, 1000);
  }

  /* ---------- the art: a paper globe lit from inside, and its glow after dark, at the buildings' pixel size ---------- */
  const PAPER = [['#FFF7D6', '#FFE38A', '#F2C75C', '#C9A040'], ['#FFE3D4', '#FFB797', '#F29A74', '#C9705A'], ['#FFE4F0', '#F9B4D0', '#EE7FAE', '#B65F86'], ['#E7FAFB', '#9FF4EA', '#57B8B3', '#40858E']];
  const ROWS = ['...kkk...', '..abbbc..', '.abaabcc.', 'abbaabbcc', 'abbbbbbcc', 'abbbbbbcc', 'abbbbbbcc', '.bbbbbcc.', '..bbccc..', '...kkk...', '....t....', '....t....'];
  const sprites = new Map(), halos = new Map();
  function sprite(k) {
    const key = k + '|' + ArtStyle.lightKey();
    if (sprites.has(key)) return sprites.get(key);
    if (sprites.size > 64) sprites.clear();
    const [a, b, c, d] = PAPER[k], H = ROWS.length, [cv, g] = mkCanvas(11, H + 2);
    const at = (x, y) => { const ch = (ROWS[y] || '')[x]; return ch && ch !== '.' ? ch : null; };
    const col = { a, b, c, k: ArtStyle.tone('#9C7C6B'), t: d };       // the paper keeps its colors by night
    for (let y = -1; y <= H; y++) for (let x = -1; x <= 9; x++) {
      const ch = at(x, y);
      if (ch) g.fillStyle = col[ch];
      else {                                                         // the soft outline, none round the tassel
        const by = [at(x + 1, y), at(x - 1, y), at(x, y + 1), at(x, y - 1)].find(q => q && q !== 't');
        if (!by) continue;
        g.fillStyle = mix(by === 'k' ? '#6E5446' : d, ArtStyle.tone('#2B2542'), 0.35);
      }
      g.fillRect(x + 1, y + 1, 1, 1);
    }
    ArtStyle.anchor(cv, 5.5, 7); sprites.set(key, cv);
    return cv;
  }
  function halo(k) {
    if (halos.has(k)) return halos.get(k);
    const N = 18, [cv, g] = mkCanvas(N * 2, N * 2), rgb = hexToRgb(PAPER[k][1]).join(',');
    for (let y = 0; y < N * 2; y++) for (let x = 0; x < N * 2; x++) {
      const d = Math.hypot(x + 0.5 - N, (y + 0.5 - N) * 1.05), al = d < 8.5 ? 0.42 : d < 12.5 ? 0.24 : d < 17.5 ? 0.11 : 0;
      if (al) { g.fillStyle = `rgba(${rgb},${al})`; g.fillRect(x, y, 1, 1); }
    }
    ArtStyle.anchor(cv, N, N); halos.set(k, cv);
    return cv;
  }

  /* ---------- where one hangs: a fan over the roof's left shoulder, five to a row, the bubbles over its middle ---------- */
  function place(p, u, v, slot, t) {
    const [X, Y] = MapView.plotTop(u, v), ox = clamp(-(MapView.roofOf(p).dx || 12), -26, 26), bx = X + ox, by = Y + 32 - MapView.topAt(p, Math.round(ox));
    const ring = [2, 1, 3, 0, 4][slot % 5], lap = Math.floor(slot / 5), ang = (ring - 2) * 0.42 + (lap % 2 ? 0.2 : 0), L = 12 + [7, 1, 5, 0, 8][ring] * 0.8 + lap * 10;
    const s = Motion.still() ? 0 : t, sway = Math.sin(s / 1500 + slot * 1.7 + u) * 1.4 + Math.sin(s / 3900 + u + v) * 1.6;
    return { bx, by, x: bx + Math.sin(ang) * L * 0.95 + sway, y: by - Math.cos(ang * 0.8) * L + Math.sin(s / 1100 + slot) * 0.6, ph: slot * 1.7 + u + v * 2, color: (slot + hashStr(p.id)) % PAPER.length };
  }
  const shown = () => on && !MapView.editing();
  /* Every lantern up, where it is now: { p, l, q }. A search quiets the buildings it leaves out, as it does the ghosts. */
  function up(t) {
    const out = [];
    for (const [key, p] of MapView.layout()) {
      const list = lists.get(p.id); if (!list || !matchesFilter(p)) continue;
      const [u, v] = key.split(',').map(Number);
      for (const l of list) {
        const q = place(p, u, v, l.slot, t), e = l.born ? clamp((t - l.born) / RISE, 0, 1) : 1, s = 1 - Math.pow(1 - e, 3);
        q.x = q.bx + (q.x - q.bx) * s; q.y = q.by + (q.y - q.by) * s;
        out.push({ p, l, q });
      }
    }
    return out;
  }
  function paper(g, q, t, al = 1) {
    const dark = clamp((Light.t - 0.25) / 0.6, 0, 1);
    if (dark > 0) { g.globalAlpha = al * dark * (Motion.still() ? 0.94 : 0.88 + 0.12 * Math.sin(t / 420 + q.ph)); ArtStyle.put(g, halo(q.color), q.x, q.y); }
    g.globalAlpha = al; ArtStyle.put(g, sprite(q.color), q.x, q.y); g.globalAlpha = 1;
  }
  /* A cord: the same half pixels as before 1.2.0, when each was a square of its own, about 40 to a lantern and drawn
     again every frame. Those that stand in one column are now one piece (Traffic Too Heavy, Round 1, B1, "Lantern
     cords in a few strokes"). */
  function cord(g, q) {
    const n = Math.max(2, Math.round((q.by - q.y) * 2));
    let x0 = null, ya = 0, yb = 0;                                    // the piece so far: its column, and from where to where
    for (let s = 0; s <= n; s++) {
      const f = s / n, x = ArtStyle.snap(q.bx + (q.x - q.bx) * (f * f * 0.35 + f * 0.65)), y = ArtStyle.snap(q.by + (q.y + 3.5 - q.by) * f);
      if (x === x0 && y >= ya - 0.5 && y <= yb + 0.5) { if (y < ya) ya = y; if (y > yb) yb = y; continue; }
      if (x0 !== null) g.fillRect(x0, ya, 0.5, yb - ya + 0.5);
      x0 = x; ya = yb = y;
    }
    if (x0 !== null) g.fillRect(x0, ya, 0.5, yb - ya + 0.5);
  }
  function drawAir(g) {
    if (!shown()) return;
    const t = performance.now();
    const ink = Light.t > 0.5 ? '#A79BC9' : '#6A5F88';                 // their cords, each bowed a little
    for (const { q } of up(t)) { g.fillStyle = ink; cord(g, q); paper(g, q, t); }
    for (const f of flying) {
      const s = Math.max(0, (t - f.t0) / 1000), rise = 15 * s + 1.5 * s * s, al = clamp(1.5 - rise / 230, 0, 1);
      if (al > 0) paper(g, { ...f, x: f.x + (Math.sin(s * 0.9 + f.ph) - Math.sin(f.ph)) * (4 + s * 1.5) * Math.min(1, s) + s * 3.4, y: f.y - rise }, t, al);
    }
  }

  /* ---------- the map's beat, the mouse and the click ---------- */
  /* Whether any is in the box in view, so the map rests while none is (0.2.14). */
  function moving(x0, x1, y0, y1) {
    if (Motion.still()) { flying = []; return false; }
    if (flying.length) { const t = performance.now(); flying = flying.filter(f => t - f.t0 < FLIGHT && getProject(f.pid)); }
    if (!shown()) return false;
    if (flying.length) return true;
    for (const [key, p] of MapView.layout()) {
      if (!lists.has(p.id)) continue;
      const [X, Y] = MapView.plotTop(...key.split(',').map(Number));
      if (X + 64 >= x0 && X - 64 <= x1 && Y + 40 >= y0 && Y - 220 <= y1) return true;
    }
    return false;
  }
  function step(t) { if (beatOf(t) === beatOf(lastDraw)) return false; lastDraw = t; return true; }
  /* The lantern under a point of the map: { p, t }, its building and its task. */
  function at(wx, wy) {
    if (!shown() || !lists.size) return null;
    const hit = up(performance.now()).reverse().find(({ q }) => Math.hypot(q.x - wx, q.y - wy) < 4.5);
    const t = hit && hit.p.todos.find(x => x.id === hit.l.tid);
    return t ? { p: hit.p, t } : null;
  }
  function setOn(v) { on = !!v; if (!on) flying = []; save(); MapView.invalidate(); }
  return { init, refresh, drawAir, moving, step, nextIn: toBeat, at, setOn, isOn: () => on,
    _test: { tick, dayStart, MAX, clock: f => { clock = f; }, away: () => { seenAt = 0; }, calm: () => { calmAt = performance.now() - SETTLE; }, up: () => up(performance.now()).map(({ p, l, q }) => ({ pid: p.id, tid: l.tid, slot: l.slot, born: !!l.born, x: q.x, y: q.y })), flying: () => flying.length, freed: () => freed } };
})();
