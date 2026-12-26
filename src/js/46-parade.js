/* ---------- Saturday's parade ----------
   Fun Things, Round 1, the task "Add Saturday's parade" in Nullovation City Hall: once a week the buildings that
   finished tasks last week, Saturday to Friday, roll down the avenue in front of the city, the busiest last: a float
   each, the building in small on it, its leader waving, its count on a lit board. Whoever holds the reports leads,
   three of the garbage crew sweep up behind, and people dance along the sidewalks. It tells the week with no report
   opened; a click on a float opens the weekly report. As drawn in the round's mock.
   - When: on Saturday, once the city is in view with nothing open over it; a week whose Saturday the city stayed closed
     gets it the next day it opens. Once a week in each browser; closed halfway, it comes again.
   - The avenue: its cars and buses turn off it and none turn in, then the first float sets off (Traffic.avenueClear);
     a garbage truck bound for it waits (Garbage).
   - With the traffic, as all that walks: none with Traffic off, on Still, or in the old art style, as the drones' jobs.
   Counts are of ticks, as Reports and the weekly report count them. Drawn at the buildings' pixel size. */
const Parade = (() => {
  const KEY = 'nullovation-city:parade';                         // the week, by its Saturday, whose parade was seen here
  const PACE = 0.62, GAP = 2.55;                                 // tiles a second, and from one float to the next
  const WAIT = 4, CLEAR_MAX = 40;                                // seconds: the city settling after it opens, and the longest wait for the avenue
  let phase = '', list = [], crowd = [], clock = 0, rolled = 0, week = 0, open = 0, looked = 0, over = '';   // over: seen this visit, where storage fails
  const J = () => WORLD.TJ - 1;                                  // the front avenue's middle
  const seen = () => { try { return localStorage.getItem(KEY) || over; } catch (e) { return over; } };

  /* Last week's buildings with a tick, the busiest last. */
  function weekList(now = Date.now()) {
    const to = weekStartOf(now);
    return ticksByProject(taskTicks(DB.projects, now), addDays(to, -7), to).reverse();
  }
  const on = () => !!phase;
  /* where float k is along the avenue, in tiles; the leader of it all goes before the first, the crew after the last */
  const at = k => 1 + rolled * PACE - k * GAP;
  const head = () => at(0) + 2.1, tail = () => at(list.length) + 0.9;

  function start(now = Date.now()) {
    list = weekList(now); if (!list.length) return false;
    week = weekStartOf(now); phase = 'clear'; clock = rolled = 0; floats.clear();
    for (const l of [holderOf('reports'), holderOf('garbage'), ...list.map(q => leaderOf(q.p))]) if (l) WalkArt.lookOf(l);   // read before they set off
    crowd = [];
    if (DB.city.walkers) for (let k = 0, n = 11 * WORLD.NU; k < n; k++) {
      const far = Math.random() < 0.62;                          // the city's sidewalk, or the one at its edge
      crowd.push({ i: 2.5 + Math.random() * (WORLD.TI - 5), j: far ? J() - 0.9 + Math.random() * 0.14 : J() + 0.8 + Math.random() * 0.12, far, look: Traffic._look(), ph: Math.random(), flip: Math.random() < 0.5, from: Math.random() * 6 });
    }
    return true;
  }
  function roll() {
    phase = 'roll';
    const n = list.reduce((s, q) => s + q.n, 0), l = holderOf('reports');
    let lead = null;
    if (l) {
      lead = h('span', { class: 'toast-lead' }, Leaders.face(l, 40), h('span', { class: 'toast-who' }, h('b', { class: 'ld-name', dir: 'auto' }, leaderName(l)), l.role ? h('span', { dir: 'auto' }, l.role) : null));
      lead.style.setProperty('--ld', l.color);
    }
    toast('Saturday’s parade is on the front avenue: ' + plural(n, 'task', 'tasks') + ' from ' + plural(list.length, 'building', 'buildings') + ' last week.', '',
      { label: 'Watch it', run: () => MapView.glideToTile(clamp(at(0) + 4, 4, WORLD.TI / 2), J()) }, { lead });
  }
  function end() { phase = ''; list = []; crowd = []; floats.clear(); }
  function finish() {
    over = ymd(week);
    try { localStorage.setItem(KEY, over); } catch (e) { /* this visit only */ }
    end();
  }
  /* With the street's own steps, so it waits while the tab is hidden or the traffic is off. */
  function step(dt) {
    if (!ArtStyle.isNew()) { if (phase) end(); return; }
    if (!phase) {
      open += dt; looked += dt;
      if (open < WAIT || looked < 2) return;
      looked = 0;
      if (Hold.doing() || seen() >= ymd(weekStartOf(Date.now()))) return;   // something open over the map, or seen this week
      start();
      return;
    }
    clock += dt;
    if (phase === 'clear') { if (clock > 1.5 && Traffic.avenueClear(clock > CLEAR_MAX)) roll(); return; }
    rolled += dt;
    if (tail() - 1.1 > WORLD.TI) finish();
  }

  /* ---------- a float: a deck with a skirt in its leader's color and bulbs round it, the building in small, and its
     count on a board. Drawn once per light, per step of the bulbs. ---------- */
  const DIGITS = { 0: '.##.#..##..##..##..##..#.##.', 1: '..#..##...#...#...#...#..###', 2: '.##.#..#...#..#..#..#...####', 3: '###....#...#.##....#...####.', 4: '#..##..##..#####...#...#...#', 5: '#####...###....#...##..#.##.', 6: '.##.#...#...###.#..##..#.##.', 7: '####...#..#...#..#...#...#..', 8: '.##.#..##..#.##.#..##..#.##.', 9: '.##.#..##..#.###...#...#.##.' };
  const floats = new Map(), W = 124, H = 146, CX = 60, CY = 102, DECK = 15, SMALL = 50;
  const spot = (i, j, z) => [CX + (i - j) * 32, CY + (i + j) * 16 - z];
  /* a skirt too grey or too dark to read takes its building's lead color, as its sign's frame does */
  const plain = c => { const v = hexToRgb(c), hi = Math.max(...v), lo = Math.min(...v); return hi < 90 || hi - lo < 28; };
  function skirt(p) { const l = leaderOf(p); return l && !plain(l.color) ? l.color : Marquee.palette(p).frame; }
  /* the building, shrunk to the deck: by day whatever the hour, for the float's own light */
  function small(p, day) {
    const { art } = MapView.artFor(p);
    let src, w, hh;
    if (art) {
      w = art.w; hh = art.h; src = art.base;
      if (day && art.src) { const [c, g] = mkCanvas(w, hh), d = g.createImageData(w, hh); d.data.set(art.src.base); g.putImageData(d, 0, 0); src = c; }
    } else { src = MapView.thumb(Object.assign({}, p, { flip: false }), 2); w = src.width; hh = src.height; }
    const sh = Math.max(1, Math.round(hh * SMALL / w)), [m, mg] = mkCanvas(SMALL * 2, sh * 2), [c, g] = mkCanvas(SMALL, sh);
    for (const k of [mg, g]) { k.imageSmoothingEnabled = true; k.imageSmoothingQuality = 'high'; }
    if (p.flip) { mg.translate(SMALL * 2, 0); mg.scale(-1, 1); }
    mg.drawImage(src, 0, 0, SMALL * 2, sh * 2); g.drawImage(m, 0, 0, SMALL, sh);
    const d = g.getImageData(0, 0, SMALL, sh);
    for (let k = 3; k < d.data.length; k += 4) d.data[k] = d.data[k] > 110 ? 255 : 0;       // true pixels, no soft edge
    g.putImageData(d, 0, 0);
    return c;
  }
  function build(q, f) {
    const { art } = MapView.artFor(q.p), base = skirt(q.p), light = ArtStyle.lightKey(), key = [q.p.id, q.n, base, light, f, art ? art.url.length : 0, +!!q.p.flip].join('|');
    if (floats.has(key)) return floats.get(key);
    if (floats.size > 260) floats.clear();
    const [c, g] = mkCanvas(W, H), T = ArtStyle.tone;
    const px = (x, y, col) => { g.fillStyle = col; g.fillRect(Math.floor(x), Math.floor(y), 1, 1); };
    /* a face of the deck, pixel by pixel: `col` gives a color for each point of it, u along and v across, or none */
    const face = (o, a, b, col) => {
      const ux = a[0] - o[0], uy = a[1] - o[1], vx = b[0] - o[0], vy = b[1] - o[1], det = ux * vy - uy * vx;
      const xs = [o[0], a[0], b[0], a[0] + vx], ys = [o[1], a[1], b[1], a[1] + vy];
      for (let y = Math.floor(Math.min(...ys)); y < Math.ceil(Math.max(...ys)); y++) for (let x = Math.floor(Math.min(...xs)); x < Math.ceil(Math.max(...xs)); x++) {
        const dx = x + 0.5 - o[0], dy = y + 0.5 - o[1], u = (dx * vy - dy * vx) / det, v = (ux * dy - uy * dx) / det;
        if (u < 0 || u >= 1 || v < 0 || v >= 1) continue;
        const k = col(u, v); if (k) px(x, y, k);
      }
    };
    const L = 0.86, B = 0.46, low = 2, ink = k => mix(base, ArtStyle.INK, k);
    const cloth = (n, a, b, band) => (u, v) => {                 // folds, a scalloped hem, a band under the deck
      const s = u * n, k = Math.floor(s);
      if (v < 0.16 - 0.16 * Math.sin((s - k) * Math.PI)) return null;
      return T(v > 0.9 ? band : k % 2 ? a : b);
    };
    face(spot(-L, B, low), spot(L, B, low), spot(-L, B, DECK), cloth(9, mix(base, '#FFFFFF', 0.18), base, '#FFF3D0'));
    face(spot(L, B, low), spot(L, -B, low), spot(L, B, DECK), cloth(5, ink(0.32), ink(0.5), '#E3C9A0'));
    face(spot(-L, -B, DECK), spot(L, -B, DECK), spot(-L, B, DECK), (u, v) => T((Math.floor(u * 14) + Math.floor(v * 7)) % 2 ? '#E9DFF6' : '#D6C7E4'));
    for (let k = 0; k <= 18; k++) px(...spot(-L + 2 * L * k / 18, B, DECK), (k + f) % 3 ? T('#B98A4E') : '#FFF2B8');   // the bulbs, chasing
    for (let k = 1; k <= 10; k++) px(...spot(L, B - 2 * B * k / 10, DECK), (18 + k + f) % 3 ? T('#8A6540') : '#FFE38A');
    const b = small(q.p, light === 'day'), [bx, by] = spot(-0.3, 0, DECK);
    g.drawImage(b, Math.round(bx - SMALL / 2), Math.round(by + SMALL / 4 - b.height + 1));
    const txt = String(q.n), bw = txt.length * 5 + 5, [ox, oy] = spot(0.36 - bw / 64, B, DECK + 1);                 // the board leans with the skirt, a pixel down every two
    for (let x = 0; x < bw; x++) for (let y = 0; y < 12; y++) px(ox + x, oy + (x >> 1) + y, x === 0 || y === 0 || x === bw - 1 || y === 11 ? T('#F2C75C') : ArtStyle.INK);
    [...txt].forEach((ch, k) => [...DIGITS[ch]].forEach((on, n) => { if (on === '#') { const x = 3 + k * 5 + n % 4; px(ox + x, oy + (x >> 1) + 2.5 + (n >> 2), '#FFE38A'); } }));
    ArtStyle.anchor(c, CX, CY);
    floats.set(key, c);
    return c;
  }

  /* ---------- on the map ---------- */
  const CONFETTI = ['#EE4C93', '#FFE38A', '#3FE0F0', '#B7A5F0', '#74C997', '#F29A74'];
  const half = v => Math.round(v * 2) / 2;
  const lit = () => clamp((Light.t - 0.3) / 0.4, 0, 1) * 0.6;    // after dark the floats and their people stand in their own light
  function both(g, make, x, y, alpha) {
    g.globalAlpha = alpha; ArtStyle.put(g, make(), x, y);
    const k = lit() * alpha;
    if (k > 0.02) { g.globalAlpha = k; ArtStyle.put(g, ArtStyle.inDay(make), x, y); }
    g.globalAlpha = 1;
  }
  /* in from one end of the avenue and out at the other, fading over a tile */
  const ends = i => clamp(Math.min(i - 0.4, WORLD.TI - 0.4 - i), 0, 1);
  const bobOf = (t, k) => Math.floor(t / 420 + k) % 2 ? 0.5 : 0;
  function items() {
    if (!phase) return [];
    const out = [], t = performance.now(), f = Math.floor(t / 160) % 3, j0 = J();
    const put = (i, j, draw, { r = 8, up = 16, dn = 8, key = 0, a = ends(i) } = {}) => {
      if (a <= 0) return;
      const [x, y] = MapView.tileToWorld(i, j);
      out.push({ i, j, key: i + j + key, box: { x0: x - r, x1: x + r, y0: y - up, y1: y + dn }, draw: g => { g.globalAlpha = a; draw(g, x, y, a); g.globalAlpha = 1; } });
    };
    for (const q of crowd) {                                     // dancing from before it comes until it has gone by
      const a = Math.min(clamp(clock - q.from, 0, 1), phase === 'roll' ? clamp(1 - (tail() - q.i - 2) / 1.5, 0, 1) : 1);
      put(q.i, q.j, (g, x, y) => { ArtStyle.shadow(g, x, y, 3); ArtStyle.put(g, Traffic._sprite(q.look, ArtStyle.danceFrame(t, q.ph), !q.far, q.flip), x, y); }, { a, key: q.far ? -1 : 1 });
    }
    if (phase !== 'roll') return out;
    const l = holderOf('reports');
    if (l) put(head(), j0, (g, x, y, a) => {                     // whoever holds the reports, a baton up on the beat
      const up = Math.floor(t / 300) % 2;
      ArtStyle.shadow(g, x, y, 3);
      both(g, () => WalkArt.figure(l, up ? 'wave1' : ArtStyle.walkFrame(head())), x, y, a);
      g.fillStyle = '#FFE38A'; for (let k = 0; k < 7; k++) g.fillRect(half(x) + 2 + k * 0.5, half(y) - (up ? 6 : 3.5) - k * 0.5, 0.5, 0.5);
    });
    list.forEach((q, k) => {
      const i = at(k), ld = leaderOf(q.p) || WORKER;
      put(i, j0, (g, x, y, a) => {
        const P = (di, dj) => MapView.tileToWorld(i + di, j0 + dj);
        g.fillStyle = ArtStyle.tone('#6E6790'); g.beginPath();   // its shadow on the road
        [P(-0.82, 0.46), P(0.92, 0.46), P(0.98, -0.36), P(-0.76, -0.36)].forEach(([X, Y], n) => (n ? g.lineTo(X, Y) : g.moveTo(X, Y))); g.fill();
        both(g, () => build(q, f), x, y - bobOf(t, k), a);
      }, { r: 34, up: 60, dn: 18 });
      put(i + 0.56, j0 + 0.05, (g, x, y, a) => both(g, () => WalkArt.figure(ld, Math.floor(t / 280 + k) % 2 ? 'wave0' : 'wave1'), x, y - DECK / 2 - bobOf(t, k), a), { up: 24, a: ends(i) });
    });
    const boss = holderOf('garbage');
    for (let k = 0; k < 3; k++) {                                // the crew sweep up behind, whoever holds the garbage first
      const i = tail() - k * 0.55;
      put(i, j0 + (k - 1) * 0.36, (g, x, y, a) => {
        const w = ArtStyle.walkFrame(i);
        ArtStyle.shadow(g, x, y, 3);
        both(g, () => (k === 0 && boss ? WalkArt.figure(boss, w) : WalkArt.crew(w)), x, y, a);
        g.globalAlpha = a; ArtStyle.broom(g, half(x), half(y), t, k, ArtStyle.tone);
      });
    }
    return out;
  }
  function drawGround(g) {                                       // the floats' light on the road after dark, and the confetti already down
    if (phase !== 'roll') return;
    const j0 = J(), k0 = lit(), toW = MapView.tileToWorld, front = at(0) + 1.5, back = tail() - 0.3;
    g.save(); g.beginPath();
    [[0, 0], [WORLD.TI, 0], [WORLD.TI, WORLD.TJ], [0, WORLD.TJ]].forEach(([i, j], n) => { const [x, y] = toW(i, j); n ? g.lineTo(x, y) : g.moveTo(x, y); }); g.clip();
    if (k0 > 0.02) for (const [r, a] of [[40, 0.09], [27, 0.12]]) {
      g.fillStyle = `rgba(255, 206, 150, ${a * k0 * 1.6})`; g.beginPath();
      list.forEach((q, k) => {
        const i = at(k); if (ends(i) < 0.5) return;
        const [x, y] = toW(i, j0);
        for (let s = -r; s <= r; s++) { const w = half(Math.sqrt(r * r - s * s)); if (w) g.rect(half(x - w), half(y + 4 + s * 0.5), w * 2, 0.5); }
      });
      g.fill();
    }
    const R = mulberry32(5);
    for (let k = 0, n = 48 * WORLD.NU; k < n; k++) {
      const i = 1 + R() * (WORLD.TI - 2), j = j0 - 0.65 + R() * 1.3;
      if (i > front || i < back) continue;                       // swept up once the crew has gone by
      const [x, y] = toW(i, j); g.fillStyle = CONFETTI[k % 6]; g.fillRect(half(x), half(y), 1, 0.5);
    }
    g.restore();
  }
  function drawAir(g) {                                          // confetti coming down over the floats
    if (phase !== 'roll') return;
    const R = mulberry32(9), t = performance.now(), long = list.length * GAP + 0.6;
    for (let k = 0, n = Math.min(150, 30 * list.length); k < n; k++) {
      const ph = (t / (2600 + R() * 1400) + R()) % 1, i = at(0) + 1.4 - R() * long, j = J() - 0.7 + R() * 1.4, r = R();
      if (ends(i) <= 0) continue;
      const [x, y] = MapView.tileToWorld(i, j), turn = Math.floor(t / 110 + r * 9) % 3;
      g.fillStyle = CONFETTI[k % 6];
      g.fillRect(half(x + Math.sin(t / 380 + r * 9) * 3), half(y - 62 * (1 - ph)), turn ? 1 : 0.5, turn === 2 ? 0.5 : 1);
    }
  }
  /* The float under a point of the map, the nearest one first: { p, n }, or null. */
  function floatAt(wx, wy) {
    if (phase !== 'roll' || !Traffic.active()) return null;
    for (let k = 0; k < list.length; k++) {
      if (ends(at(k)) < 0.5) continue;
      const [x, y] = MapView.tileToWorld(at(k), J()), X = Math.floor((wx - x) * 2) + CX, Y = Math.floor((wy - y) * 2) + CY;
      if (X < 0 || Y < 0 || X >= W || Y >= H) continue;
      if (build(list[k], 0).getContext('2d').getImageData(X, Y, 1, 1).data[3]) return list[k];
    }
    return null;
  }
  const words = q => q.p.name + ': ' + plural(q.n, 'task', 'tasks') + ' finished last week';
  const openReport = () => Proxima.openReport('weekly', addDays(week, -7));

  return { on, step, items, drawGround, drawAir, floatAt, words, openReport,
    _test: { list: weekList, state: () => ({ phase, clock, rolled, head: phase ? head() : 0, tail: phase ? tail() : 0, crowd: crowd.length, floats: list.map((q, k) => ({ id: q.p.id, n: q.n, i: at(k) })) }),
      start, roll, ahead: s => { rolled += s; }, end, build: k => build(list[k], 0), skirt, KEY } };
})();
