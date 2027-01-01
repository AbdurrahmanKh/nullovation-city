/* ---------- a rocket for each push (his task "Launch a rocket for each push") ----------
   Fun Things, Round 1, Liftoff, and Push Rocket, Round 1: each time Claude pushes, a rocket takes off from the roof of
   the building that was pushed, with the push's newest version written in smoke where it went up (A2); a push with no
   version is the rocket and its smoke alone (A1). A push you were not looking at waits (B1, "One a building waits"):
   the next time the building is on screen one rocket goes up from it, with the newest version, however many pushes were
   missed. It goes with the liftoff he picked (B2, the 8-bit one; 78-sound.js).

   The city hears of a push from Claude's committed change (69-inbox.js) and from an attack that ended pushed
   (75-attack.js). What waits, and which pushes have had their rocket, stay in this browser. */
const Rocket = (() => {
  const KEY = 'nullovation-city:rockets';
  const SEEN_MAX = 200;
  const SETTLE = 700;                                          // a building is in view this long before it goes, so a glide has landed
  const WORDS_UP = 62;                                         // map px over the roof where the version is written

  const blank = () => ({ wait: {}, seen: [] });
  function load() {
    try {
      const v = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (v && v.wait && typeof v.wait === 'object') return { wait: v.wait, seen: Array.isArray(v.seen) ? v.seen : [] };
    } catch (e) { /* nothing kept, or nothing to read it with */ }
    return blank();
  }
  let state = load();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* kept for this visit only */ } };
  const flights = [];                                          // { pid, version, t0 }
  const near = new Map();                                      // when each waiting building came into view
  window.addEventListener('storage', e => { if (e.key === KEY) { state = load(); MapView.kick(); } });   // another tab heard of one, or sent it up

  /* ---------- versions ---------- */
  /* The version a commit's Summary names: the one in brackets at its end, "Beds on a grid (1.0.4)", else the first
     three-part number anywhere, as "Wizard 1.3.0: ..." has it; '' with none. */
  function versionOf(summary) {
    const s = String(summary || '');
    const m = /\(v?(\d+(?:\.\d+){1,3})\)\s*\.?\s*$/i.exec(s) || /(?:^|[^\d.])v?(\d+\.\d+\.\d+)(?![\d]|\.\d)/i.exec(s);
    return m ? m[1].slice(0, 20) : '';
  }
  const later = (a, b) => {
    const x = a.split('.').map(Number), y = b.split('.').map(Number);
    for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
    return false;
  };
  const newest = list => list.reduce((best, v) => (v && /^\d+(\.\d+)*$/.test(v) && (!best || later(v, best)) ? v : best), '');

  /* One push of a building: id says which push, so it never goes up twice, however many tabs hear of it. */
  function push(p, { id, versions = [] } = {}) {
    if (!p || !id || state.seen.includes(id)) return false;
    const kept = load(); if (kept.seen.length) state = kept;                // what another tab added since
    if (state.seen.includes(id)) return false;
    state.seen = [...state.seen, id].slice(-SEEN_MAX);
    const had = state.wait[p.id];
    state.wait[p.id] = { version: newest([had && had.version, ...versions]) };
    save();
    MapView.kick();
    return true;
  }

  /* ---------- when it may go ---------- */
  const roof = p => { const [x, y] = MapView.plotTop(p.plot.u, p.plot.v); return { x, y: y + 32 - MapView.topAt(p, 0) }; };
  const COVERS = ['#bubble', '#ldSay', '#gusSay', '#pxSay'];  // what floats over the map and would hide it
  /* Whether you would see it go: the city in view, moving, no popup over it, and the roof on the open part of the map,
     right of the panels docked on its left, with nothing floating over it. */
  function inSight(p) {
    if (Motion.still() || document.hidden || Idle.resting() || !p.plot) return false;   // nor with nobody at the PC: it waits for him
    if ((typeof Panel !== 'undefined' && Panel.isOpen()) || (typeof Confirm !== 'undefined' && Confirm.isOpen()) || (MapView.editing && MapView.editing())) return false;
    const wrap = $('#mapWrap'); if (!wrap) return false;
    const box = wrap.getBoundingClientRect(), r = roof(p);
    const [cx, cy] = MapView.worldCss(r.x, r.y), [, wy] = MapView.worldCss(r.x, r.y - WORDS_UP);
    if (cx < panelEdge() + 24 || cx > box.width - 24 || cy < 24 || cy > box.height - 24) return false;
    if (wy < 8 && cy < box.height / 2) return false;          // its words would be written off the top: wait for a better look
    const x = box.left + cx;
    return !COVERS.some(sel => {
      const el = $(sel); if (!el || el.hidden) return false;
      const c = el.getBoundingClientRect();
      return c.width && x >= c.left && x <= c.right && [cy, Math.max(0, wy)].some(y => box.top + y >= c.top && box.top + y <= c.bottom);
    });
  }

  const lasts = f => (f.version ? 11 : 7.5) * 1000;           // with words, until they blow away; else until the smoke has thinned
  /* The map's loop calls this each frame it wakes. True while something is in the air, and once more as the last goes. */
  function step(t) {
    let moved = false;
    for (let i = flights.length - 1; i >= 0; i--) if (t - flights[i].t0 > lasts(flights[i])) { flights.splice(i, 1); moved = true; }
    for (const pid of Object.keys(state.wait)) {
      const p = getProject(pid);
      if (!p || flights.some(f => f.pid === pid) || !inSight(p)) { near.delete(pid); continue; }
      if (!near.has(pid)) near.set(pid, t);
      if (t - near.get(pid) < SETTLE) continue;
      flights.push({ pid, version: state.wait[pid].version || '', t0: t });
      if (typeof Sound !== 'undefined') Sound.liftoff(p);
      delete state.wait[pid];
      near.delete(pid);
      save();
    }
    return moved || flights.length > 0;
  }
  const waiting = () => Object.keys(state.wait).some(pid => getProject(pid));

  /* Whether a building has no rocket still to go, and one in the air has begun to write its version: an attack's street
     party starts then (49-celebrate.js). */
  const WRITES = 3600;
  const written = (pid, t) => !state.wait[pid] && !flights.some(f => f.pid === pid && t - f.t0 < WRITES);

  /* ---------- the art, drawn in code at the buildings' pixel size, as the approved mock drew it ---------- */
  /* 19 by 34 building pixels: a rose nose, a white body with a round window and a pink band, three fins, a nozzle. */
  const W = 19, H = 34;
  const SKIN = { nose: ['#FF9CC6', '#EE4C93', '#A93C74'], body: ['#FFFFFF', '#F1ECF8', '#BDB3D6'], band: ['#FBD3E3', '#F4A3C3', '#D9799F'], fin: ['#FF9CC6', '#EE4C93', '#A93C74'], pipe: ['#B9B0D0', '#7A7394', '#5A5073'] };
  const HULL = (() => {
    const half = y => (y < 10 ? 0.6 + 4.6 * Math.sqrt(y / 10) : y < 24 ? 5.6 - Math.abs(y - 15) * 0.06 : 5.1 - (y - 24) * 0.22), rows = [];
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const dx = x + 0.5 - W / 2, h0 = half(y);
      let kind = null, q = dx / h0;
      if (y < 28 && Math.abs(dx) <= h0) kind = y < 8 ? 'nose' : y >= 20 && y < 23 ? 'band' : 'body';
      else if (y >= 28 && y < 31 && Math.abs(dx) <= 2.6) { kind = 'pipe'; q = dx / 2.6; }
      const fin = 5 + (y - 20) * 0.42;
      if (!kind && y >= 20 && y < 32 && Math.abs(dx) > h0 - 0.5 && Math.abs(dx) <= Math.min(fin, 9.4) && y < 32 - Math.max(0, 7 - Math.abs(dx)) * 0.7) { kind = 'fin'; q = dx < 0 ? -0.7 : 0.8; }
      if (y >= 22 && y < 31 && Math.abs(dx) < 0.9) { kind = 'fin'; q = 0; }
      if (!kind) continue;
      let c = SKIN[kind][q < -0.3 ? 0 : q < 0.38 ? 1 : 2];
      const wd = Math.hypot(dx, y + 0.5 - 14);
      if (wd < 3.4) c = wd > 2.3 ? '#7A7394' : dx + (y - 14) < -1 ? '#E7FAFB' : '#57D3DE';
      rows.push([x, y, c, wd < 2.3]);                        // the glass keeps its light at night
    }
    const on = new Set(rows.map(([x, y]) => x + ',' + y)), edge = [];
    for (let y = -1; y <= H; y++) for (let x = -1; x <= W; x++) {
      if (!on.has(x + ',' + y) && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => on.has((x + a) + ',' + (y + b)))) edge.push([x, y]);
    }
    return { rows, edge };
  })();
  let hulls = new Map();
  function hull() {
    const k = ArtStyle.lightKey();
    if (hulls.has(k)) return hulls.get(k);
    if (hulls.size > 30) hulls = new Map();
    const [c, g] = mkCanvas(W + 2, H + 2);
    g.fillStyle = ArtStyle.tone('#433A5E');
    for (const [x, y] of HULL.edge) g.fillRect(x + 1, y + 1, 1, 1);
    for (const [x, y, col, lit] of HULL.rows) { g.fillStyle = lit ? col : ArtStyle.tone(col); g.fillRect(x + 1, y + 1, 1, 1); }
    ArtStyle.anchor(c, 1 + W / 2, 1 + H - 4);                 // its spot: 2 map px over its foot
    hulls.set(k, c);
    return c;
  }
  const FLAMES = [['.yYYYy.', '.yYYYy.', '.oyYyo.', '..oyo..', '..oyo..', '...o...'], ['.yYYYy.', 'oyYYYyo', '.oyYyo.', '.ooyoo.', '..ooo..', '..ooo..', '...o...', '...o...'], ['.yYYYy.', '.yYYYy.', 'ooyYyoo', '.oyYyo.', '..oyo..', '..ooo..', '..ooo..', '...o...', '...o...']];
  const FIRE = { Y: '#FFF7D6', y: '#FFE38A', o: '#F29A74' };
  const DIGITS = { 0: ['###', '#.#', '#.#', '#.#', '###'], 1: ['.#.', '##.', '.#.', '.#.', '###'], 2: ['###', '..#', '###', '#..', '###'], 3: ['###', '..#', '.##', '..#', '###'], 4: ['#.#', '#.#', '###', '..#', '..#'], 5: ['###', '#..', '###', '..#', '###'], 6: ['###', '#..', '###', '#.#', '###'], 7: ['###', '..#', '..#', '.#.', '.#.'], 8: ['###', '#.#', '###', '#.#', '###'], 9: ['###', '#.#', '###', '..#', '###'], '.': ['.', '.', '.', '.', '#'] };
  const puffs = new Map();
  function puff(r, day) {                                      // a round of smoke, lit from the top left; lavender after dark
    const k = r + '|' + day;
    if (puffs.has(k)) return puffs.get(k);
    const n = r * 2 + 2, [c, g] = mkCanvas(n, n);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const dx = (x + 0.5 - n / 2) / r, dy = (y + 0.5 - n / 2) / r;
      if (dx * dx + dy * dy > 1) continue;
      const q = dx * 0.6 + dy * 0.8;
      g.fillStyle = day ? (q < -0.25 ? '#FFFFFF' : q < 0.45 ? '#F1EBFA' : '#D6CEE8') : (q < -0.25 ? '#C9BFE4' : q < 0.45 ? '#A99DCB' : '#8478AE');
      g.fillRect(x, y, 1, 1);
    }
    ArtStyle.anchor(c, n / 2, n / 2);
    puffs.set(k, c);
    return c;
  }
  /* How far it has climbed s seconds in: it sits and shakes, then goes, faster and faster. */
  const climbed = s => (s < 1.3 ? 0 : 9 * (s - 1.3) * (s - 1.3) + 16 * (s - 1.3));

  function drawOne(g, f, t) {
    const p = getProject(f.pid); if (!p || !p.plot) return;
    const s = (t - f.t0) / 1000, { x: bx, y: by } = roof(p), day = Light.t < 0.5;
    const shake = s > 0.5 && s < 1.4 ? (Math.floor(t / 50) % 2 ? 0.5 : -0.5) : 0;
    /* smoke over the roof, then a trail that thins */
    for (let k = 0; k < 26; k++) {
      const born = 0.55 + k * 0.13; if (s < born) break;
      const a = s - born; if (a > 2.6) continue;
      const side = k % 2 ? 1 : -1, r = Math.round(Math.min(7, 2 + a * 3));
      g.globalAlpha = clamp(1.05 - a / 2.6, 0, 1);
      ArtStyle.put(g, puff(r, day), bx + side * (born < 1.4 ? 4 + a * 11 : 1.5 + a * 3) + Math.sin(k * 5) * 1.5, by - climbed(born) + 3 - (born < 1.4 ? a * 2 : 0));
      g.globalAlpha = 1;
    }
    if (climbed(s) < 420) {
      const at = Math.round((by - climbed(s)) * 2) / 2;
      ArtStyle.put(g, hull(), bx + shake, at);
      if (s > 0.5) FLAMES[Math.floor(t / 70) % 3].forEach((row, j) => [...row].forEach((ch, i) => {
        if (ch !== '.') { g.fillStyle = FIRE[ch]; g.fillRect(bx - 1.75 + i * 0.5 + shake, at + 0.5 + j * 0.5, 0.5, 0.5); }
      }));
    }
    /* the version, written in smoke where it went up, letter by letter, then blown away */
    if (!f.version || s <= 3) return;
    const cells = [];
    let wide = 0;
    for (const ch of f.version) {
      const glyph = DIGITS[ch]; if (!glyph) continue;
      glyph.forEach((row, j) => [...row].forEach((c, i) => { if (c === '#') cells.push([wide + i, j]); }));
      wide += glyph[0].length + 1;
    }
    const U = 3.4, span = (wide - 1) * U, fade = clamp((10.4 - s) / 2.2, 0, 1);
    cells.forEach(([cx, cy], k) => {
      const a = s - 3 - cx * 0.055; if (a < 0) return;
      const drift = Math.max(0, s - 7.6) * (1.2 + (k % 5) * 0.7);
      g.globalAlpha = fade;
      ArtStyle.put(g, puff(a < 0.18 ? 2 : 4, day), bx - span / 2 + cx * U + drift, by - WORDS_UP + cy * U - drift * 0.4);
      g.globalAlpha = 1;
    });
  }
  /* Over the city, under the airship and the bubbles. */
  function drawAir(g) {
    if (!flights.length || Motion.still()) return;
    const t = performance.now();
    for (const f of flights) drawOne(g, f, t);
  }

  return { push, step, waiting, inSight, written, drawAir, versionOf, newest,
    _test: { flights, waits: () => ({ ...state.wait }), seen: () => [...state.seen], inSight, roof, forget: () => { state = blank(); flights.length = 0; near.clear(); save(); } } };
})();
