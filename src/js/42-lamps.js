/* Street lamps (Street Lamps, Round 1): what a building finished stays in the street. A building with a finished
   milestone has one lamp on its block, and only ever one: it grows finer at 2, 5, 10 and 25 milestones, its light
   reaching a little further with each one between, so it stays calm however many there are (his note on a lamp for each:
   "I feel like I could be overwhelmed when 1 building have tens of these?"). A building with none finished has none. A
   milestone counts as the street party counts it: two tasks or more, all done, the archive included. The number is read
   from the tasks each time the map is drawn, so an undo, a sync or a milestone reopened is followed at once, and nothing
   is kept. Pointing at the lamp says how many and the last one; a click on it is a click on its building. Its switch is
   in Settings, Look, kept on this computer. Both art styles have it. */
const Lamps = (() => {
  const KEY = 'nullovation-city:lamps', STEPS = [1, 2, 5, 10, 25], MIN_TASKS = 2, FLICK = 750;
  let on = (() => { try { return localStorage.getItem(KEY) !== '0'; } catch (e) { return true; } })();

  /* ---------- what each building finished ---------- */
  function finished(p) {
    if (!p.milestones || !p.milestones.length) return [];
    const by = new Map();
    for (const t of p.todos) {
      if (!t.milestoneId) continue;
      let q = by.get(t.milestoneId);
      if (!q) by.set(t.milestoneId, q = { n: 0, open: 0, at: 0 });
      q.n++; if (!t.done) q.open++; else if (t.doneAt > q.at) q.at = t.doneAt;
    }
    return p.milestones.map(m => ({ m, q: by.get(m.id) })).filter(x => x.q && x.q.n >= MIN_TASKS && !x.q.open).map(x => ({ id: x.m.id, name: x.m.name, at: x.q.at }));
  }
  /* The same, for the map's drawing, 20 times a second: a building's is counted again only when something changed the
     map (`MapView.changes`, which every change to a task goes through) or its lists are new ones, and kept between
     (Traffic Too Heavy, Round 1, B1, "The small ones together"); until then every lamp counted with every frame. */
  const kept = new Map();
  function finishedNow(p) {
    const stamp = MapView.changes(), was = kept.get(p.id);
    if (was && was.stamp === stamp && was.todos === p.todos && was.ms === p.milestones && was.n === p.todos.length) return was.list;
    if (kept.size > 400) kept.clear();
    const list = finished(p);
    kept.set(p.id, { stamp, todos: p.todos, ms: p.milestones, n: p.todos.length, list });
    return list;
  }
  const stepOf = n => STEPS.filter(s => n >= s).length;

  /* ---------- the five lamps, drawn at the buildings' pixel, two to a map pixel ---------- */
  const LIT = { a: '#FFFBE6', b: '#FFE9A6', c: '#FFD36E' }, BODY = { l: '#C6BCDD', p: '#9C92BC', q: '#6A6290', d: '#5B5380', g: '#F2C75C', h: '#C9973F' };
  const DAY = { a: '#F8F4EC', b: '#E9DCC3', c: '#D0BD9D' };          // the glass by day, unlit
  const GLOBE = ['.aaa.', 'aabbc', 'abbbc', 'abbcc', '.bcc.'], SMALL = ['.ab.', 'aabc', 'abbc', '.cc.'];
  const FORMS = [null,
    { w: 12, h: 30, reach: 30, halo: 20, f: a => { a.globe(3, 1); a.rect(4, 6, 4, 1, 'l'); a.pole(5, 7, 27); a.base(5, 28, 2); } },
    { w: 24, h: 36, reach: 40, halo: 26, f: a => { a.pole(11, 4, 33); a.rect(11, 2, 2, 2, 'g'); a.rect(5, 6, 14, 1, 'l'); a.set(4, 7, 'l'); a.set(19, 7, 'q'); a.globe(2, 8); a.globe(17, 8); a.set(9, 7, 'p'); a.set(14, 7, 'q'); a.base(11, 34, 3); } },
    { w: 26, h: 42, reach: 50, halo: 32, f: a => { a.globe(10, 1); a.rect(11, 6, 4, 1, 'g'); a.pole(12, 7, 39); a.rect(5, 12, 16, 1, 'l'); a.set(4, 11, 'l'); a.set(21, 11, 'q'); a.rect(3, 10, 4, 1, 'g'); a.rect(19, 10, 4, 1, 'g'); a.globe(2, 5); a.globe(18, 5); a.set(11, 13, 'l'); a.set(14, 13, 'q'); a.rect(11, 24, 4, 1, 'g'); a.base(12, 40, 4); } },
    { w: 34, h: 50, reach: 62, halo: 40, f: a => { a.globe(14, 1); a.rect(15, 6, 4, 1, 'g'); a.pole(16, 7, 47); a.rect(9, 11, 16, 1, 'l'); a.set(8, 10, 'l'); a.set(25, 10, 'q'); a.globe(6, 5); a.globe(22, 5); a.rect(4, 21, 26, 1, 'l'); a.set(3, 20, 'l'); a.set(30, 20, 'q'); a.globe(1, 15); a.globe(27, 15); for (const y of [12, 22, 34]) a.rect(15, y, 4, 1, 'g'); a.base(16, 48, 5); a.rect(14, 45, 6, 2, 'p'); } },
    { w: 40, h: 60, reach: 76, halo: 50, f: a => { a.rect(19, 0, 2, 2, 'g'); a.globe(17, 3); a.rect(18, 8, 4, 1, 'g'); a.rect(18, 9, 4, 47, 'p'); a.rect(20, 9, 2, 47, 'q'); a.rect(18, 9, 1, 47, 'g');
      for (const [y, r] of [[15, 9], [26, 14]]) { a.rect(20 - r, y, r * 2, 1, 'g'); a.set(19 - r, y - 1, 'g'); a.set(20 + r, y - 1, 'h'); a.globe(17 - r, y - 6); a.globe(18 + r, y - 6); a.rect(17, y + 1, 6, 1, 'g'); }
      a.globe(11, 28, true); a.globe(25, 28, true); a.rect(17, 42, 6, 1, 'g'); a.base(19, 58, 7); a.rect(15, 54, 10, 3, 'l'); a.rect(20, 54, 5, 3, 'q'); a.rect(15, 54, 10, 1, 'g'); } }];
  const cache = new Map();
  function sprite(k, lit) {
    const key = k + (lit ? '+' : '-') + ArtStyle.lightKey();
    if (cache.has(key)) return cache.get(key);
    if (cache.size > 300) cache.clear();
    const { w, h: H, f } = FORMS[k], grid = new Map();
    const set = (x, y, ch) => { if (x >= 0 && y >= 0 && x < w && y < H) grid.set(y * w + x, ch); };
    const rect = (x, y, n, m, ch) => { for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) set(x + i, y + j, ch); };
    f({ set, rect, pole: (x, y0, y1) => { rect(x, y0, 1, y1 - y0 + 1, 'p'); rect(x + 1, y0, 1, y1 - y0 + 1, 'q'); },
      globe: (x, y, small) => (small ? SMALL : GLOBE).forEach((r, j) => [...r].forEach((ch, i) => { if (ch !== '.') set(x + i, y + j, ch); })),
      base: (x, y, r) => { for (let i = -r; i <= r + 1; i++) { set(x + i, y, i <= 0 ? 'l' : 'd'); if (Math.abs(i - 0.5) < r - 0.5) set(x + i, y - 1, i <= 0 ? 'l' : 'q'); } } });
    const glass = ch => 'abc'.includes(ch), ink = ArtStyle.tone('#2B2542');
    const col = ch => glass(ch) ? (lit ? LIT[ch] : ArtStyle.tone(DAY[ch])) : ArtStyle.tone(BODY[ch]);
    const [c, g] = mkCanvas(w, H);
    for (let y = 0; y < H; y++) for (let x = 0; x < w; x++) {
      const ch = grid.get(y * w + x);
      if (ch) { g.fillStyle = col(ch); g.fillRect(x, y, 1, 1); continue; }
      const nb = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([i, j]) => x + i < 0 || x + i >= w ? null : grid.get((y + j) * w + x + i)).find(Boolean);
      if (nb) { g.fillStyle = mix(glass(nb) && lit ? '#C98F3C' : col(nb), ink, 0.55); g.fillRect(x, y, 1, 1); }      // the soft outline
    }
    ArtStyle.anchor(c, w / 2, H - 1);
    cache.set(key, c);
    return c;
  }
  const halos = new Map();
  function halo(R) {
    if (halos.has(R)) return halos.get(R);
    const [c, g] = mkCanvas(R * 2, R * 2);
    for (let y = 0; y < R * 2; y++) for (let x = 0; x < R * 2; x++) {
      const d = Math.hypot(x + 0.5 - R, y + 0.5 - R) / R, al = d < 0.42 ? 0.26 : d < 0.68 ? 0.13 : d < 0.96 ? 0.06 : 0;
      if (al) { g.fillStyle = `rgba(255, 221, 140, ${al})`; g.fillRect(x, y, 1, 1); }
    }
    ArtStyle.anchor(c, R, R); halos.set(R, c);
    return c;
  }

  /* ---------- where it stands ---------- */
  /* On the block's south-east sidewalk near the curb, toward the right corner: the building in front hides the front
     corner, and the sign starts out on the left. Past any street prop that stands there. */
  const OFF = 0.24, SPOTS = [1.15, 0.75, 1.55, 0.35, 1.95, 2.35, 2.75], CLEAR = { bin: 0.45, vending: 0.55, billboard: 0.75, busstop: 0.85 };
  function along(u, v) {
    const near = MapView.props().filter(q => q.u === u && q.v === v && q.side === 'se');
    return SPOTS.find(b => near.every(q => Math.abs(q.a - b) >= CLEAR[q.kind])) || SPOTS[0];
  }

  /* ---------- the lamps now: worked out for each drawing, from where each building shows ---------- */
  let now = [], seen = null, born = new Map();
  const dark = () => clamp((Light.t - 0.3) / 0.4, 0, 1);
  function reachOf(n) {
    const k = stepOf(n), r = FORMS[k].reach;
    if (k === STEPS.length) return r + Math.min(14, (n - STEPS[k - 1]) * 0.5);
    return r + (FORMS[k + 1].reach - r) * 0.8 * (n - STEPS[k - 1]) / (STEPS[k] - STEPS[k - 1]);
  }
  /* A lamp just come on or grown: dark for a moment, a flicker, then steady. */
  const power = (id, t) => { const b = born.get(id), s = b == null ? 1 : (t - b) / FLICK; return s >= 1 || s < 0 ? 1 : s < 0.33 ? 0 : Math.floor(s * 11) % 2 ? 0.25 : 0.9; };
  function place(lay, shows, t = performance.now()) {
    now = [];
    if (!on) { seen = null; return; }
    const next = new Map(), still = Motion.still();
    for (const [key, p] of lay) {
      const list = finishedNow(p), n = list.length, was = seen && seen.get(p.id);
      next.set(p.id, n);
      if (was != null && n > was && !still) born.set(p.id, t);
      if (!n) continue;
      const [u, v] = key.split(',').map(Number), { MARGIN, PITCH, S } = WORLD;
      const i = MARGIN + u * PITCH + S + OFF, j = MARGIN + v * PITCH + along(u, v), [x, y] = MapView.tileToWorld(i, j);
      const w = power(p.id, t);
      now.push({ p, n, list, i, j, x, y, w, k: w < 0.1 && was ? stepOf(Math.max(1, n - 1)) : stepOf(n), dim: !shows(p) });
    }
    seen = next;
  }
  /* The light on the ground: one shape for each band, so the pools of two lamps that meet join. Kept as a picture until
     a lamp or its light changes. */
  let pool = { key: '', c: null, x: 0, y: 0 };
  const BANDS = [[1, 0.09], [0.7, 0.1], [0.42, 0.12]];
  function drawGround(g) {
    const d = dark(), lit = d ? now.filter(q => !q.dim && q.w > 0.1) : [];
    if (!lit.length) return;
    const pts = lit.map(q => [Math.round(q.x * 2), Math.round(q.y * 2), Math.round(reachOf(q.n) * 2 * q.w)]), key = pts.join(';');
    if (pool.key !== key) {
      const x0 = Math.min(...pts.map(q => q[0] - q[2])), y0 = Math.min(...pts.map(q => q[1] - (q[2] >> 1))) - 1;
      const [c, cg] = mkCanvas(Math.max(...pts.map(q => q[0] + q[2])) - x0, Math.max(...pts.map(q => q[1] + (q[2] >> 1))) + 2 - y0);
      for (const [f, al] of BANDS) {
        cg.fillStyle = `rgba(255, 214, 122, ${al})`; cg.beginPath();
        for (const [x, y, R] of pts) {
          const r = R * f, m = Math.floor(r / 2);
          for (let q = -m; q <= m; q++) { const w = Math.round(Math.sqrt(Math.max(0, r * r - q * q * 4))); if (w) cg.rect(x - x0 - w, y - y0 + q, w * 2, 1); }
        }
        cg.fill();
      }
      pool = { key, c, x: x0 / 2, y: y0 / 2 };
    }
    g.save(); g.globalAlpha = d; g.drawImage(pool.c, pool.x, pool.y, pool.c.width / 2, pool.c.height / 2); g.restore();
  }
  const tall = q => FORMS[q.k].h / 2;
  function items() {
    return now.map(q => {
      const f = FORMS[q.k], { x, y } = q;
      return { i: q.i, j: q.j, key: q.i + q.j, lamp: true, box: { x0: x - f.halo / 2 - 1, x1: x + f.halo / 2 + 1, y0: y - tall(q) - f.halo / 2, y1: y + 2 }, draw: g => {
        const d = dark();
        g.save();
        if (q.dim) g.globalAlpha = 0.3; else ArtStyle.shadow(g, x, y, 5 + q.k);
        ArtStyle.put(g, sprite(q.k, d > 0.2 && !q.dim && q.w > 0.5), x, y);
        if (d && !q.dim && q.w) { g.globalAlpha = d * q.w; ArtStyle.put(g, halo(f.halo), x, y - tall(q) + 5); }
        g.restore();
      } };
    });
  }

  /* ---------- pointing at it ---------- */
  function hit(p, wx, wy) {
    const q = now.find(l => l.p.id === p.id);
    return !!q && Math.abs(wx - q.x) <= FORMS[q.k].w / 4 + 1 && wy <= q.y + 1 && wy >= q.y - tall(q);
  }
  function words(p) {
    const list = finished(p), last = list.reduce((a, b) => (!a || b.at >= a.at ? b : a), null);
    return last ? p.name + ': ' + plural(list.length, 'milestone', 'milestones') + ' finished, ' + (list.length > 1 ? 'the last ' : '') + last.name : p.name;
  }
  /* True while a lamp just come on flickers, so the map draws on. */
  function step(t) {
    let any = false;
    for (const [id, b] of born) { any = true; if (t - b > FLICK) born.delete(id); }
    return any;
  }
  function setOn(v) {
    on = !!v;
    try { localStorage.setItem(KEY, on ? '1' : '0'); } catch (e) { /* this visit only */ }
    MapView.invalidate(); MapView.kick();
  }
  return { isOn: () => on, setOn, place, drawGround, items, hit, words, step, finished, stepOf, reachOf, STEPS,
    _test: { now: () => now.map(q => ({ id: q.p.id, n: q.n, k: q.k, x: q.x, y: q.y, w: q.w, dim: q.dim })), pool: () => pool, sprite } };
})();
