/* ---------- critters on the map (1.0.11) ----------
   Walking Worker, Round 3, the map's rows he picked (M2, M3, M5; the robot, the cat on a bench and the leader stepping
   out were left out): pigeons peck and hop about the park paths and a plaza's paving, and flutter up when someone walks
   close; now and then a duck and three ducklings walk in from the sidewalk in a line, swim a round of the pond and walk
   out; at night fireflies drift over every park and blink in gold. They join the street's people (Traffic.items),
   sorted by depth with them, so they follow Traffic and Still as the people do, and show only in the new art style, as
   the drones' jobs do. Every spot is in a park's own tiles (a down the right, b down the left from its top corner), read
   from the new pictures of the parks (0.3.28); a mirrored park swaps them, as its benches do. */
const Critters = (() => {
  const A = WalkArt;
  const lotA0 = u => WORLD.MARGIN + u * WORLD.PITCH;
  let skew = 0;                                               // the tests' own time ahead
  const clock = () => performance.now() + skew;
  /* the empty plots and their parks, looked up again once a second at most */
  let seen = { at: -1e9, key: '', list: [] };
  function parks() {
    const now = clock(), key = [WORLD.NU, WORLD.NV, WORLD.OU, WORLD.OV].join();
    if (now - seen.at < 1000 && seen.key === key) return seen.list;
    const list = [];
    for (let u = 0; u < WORLD.NU; u++) for (let v = 0; v < WORLD.NV; v++) {
      if (projectAt(u, v)) continue;
      const info = MapView.lotInfo(u, v);
      if (info) list.push({ u, v, id: info.id, flip: info.flip, key: u + ',' + v + ',' + info.id + ',' + (+!!info.flip) });
    }
    seen = { at: now, key, list };
    return list;
  }
  const lotPt = (L, a, b) => L.flip ? [lotA0(L.u) + b, lotA0(L.v) + a] : [lotA0(L.u) + a, lotA0(L.v) + b];
  const flipOf = (di, dj) => di - dj < 0;                        // heading left on the screen
  /* where one is along a path of [a, b] points at `sp` tiles a second, `s` seconds in: [a, b, da, db, done, walked] */
  function along(path, sp, s) {
    let d = Math.max(0, s) * sp; const walked = d;
    for (let k = 1; k < path.length; k++) {
      const [a, b] = path[k - 1], [c, e] = path[k], n = Math.hypot(c - a, e - b);
      if (d <= n || k === path.length - 1) { const f = n ? Math.min(1, d / n) : 1; return [a + (c - a) * f, b + (e - b) * f, (c - a) / (n || 1), (e - b) / (n || 1), d > n && k === path.length - 1, walked]; }
      d -= n;
    }
    const [a, b] = path[path.length - 1]; return [a, b, 0, 0, true, walked];
  }
  const pathLen = path => path.reduce((s, p, k) => k ? s + Math.hypot(p[0] - path[k - 1][0], p[1] - path[k - 1][1]) : 0, 0);
  function item(kind, i, j, w, h, draw) {
    const [x, y] = MapView.tileToWorld(i, j);
    return { kind, i, j, key: i + j, box: { x0: x - w, x1: x + w, y0: y - h, y1: y + 2 }, draw: g => draw(g, x, y) };
  }
  const hashOf = L => (L.u * 7 + L.v * 13) % 10;

  /* ---------- pigeons: a few on each park's path and plaza, by its front, where the sidewalk passes ---------- */
  const PIG_HOME = { plaza: [[3.55, 1.25], [3.7, 1.75], [3.45, 2.55], [1.3, 3.6], [2.15, 3.72], [2.75, 3.5]],
    park: [[3.75, 1.45], [3.55, 1.8], [3.25, 1.5], [2.85, 1.75], [2.45, 1.95], [3.9, 1.95]] };
  const NEAR = 0.42, FLY = 1100, REST = 2500;
  const flocks = new Map();
  function pigeons(L, now, crowd) {
    if (!flocks.has(L.key)) flocks.set(L.key, PIG_HOME[L.id].map((h, k) => ({ home: h, at: h.slice(), since: now - k * 700, ph: k * 0.37, fly: null, rest: 0, face: k % 2 === 1, leg: null })));
    const out = [];
    for (const q of flocks.get(L.key)) {
      const [i, j] = lotPt(L, q.at[0], q.at[1]);
      if (!q.fly && now > q.rest) {                              // someone close: off it goes, away from them
        const near = crowd.find(([pi, pj]) => Math.hypot(pi - i, pj - j) < NEAR);
        if (near) {
          let da = i - near[0], db = j - near[1]; if (L.flip) [da, db] = [db, da];
          const n = Math.hypot(da, db) || 1, go = 0.55 + Math.random() * 0.25, clampA = v => Math.min(3.8, Math.max(0.6, v));
          q.fly = { from: q.at.slice(), to: [clampA(q.at[0] + da / n * go), clampA(q.at[1] + db / n * go)], t: now };
          const [ti, tj] = lotPt(L, q.fly.to[0], q.fly.to[1]); q.face = flipOf(ti - i, tj - j);
        }
      }
      let frame, lift = 0;
      if (q.fly) {
        const f = Math.min(1, (now - q.fly.t) / FLY);
        q.at = [q.fly.from[0] + (q.fly.to[0] - q.fly.from[0]) * f, q.fly.from[1] + (q.fly.to[1] - q.fly.from[1]) * f];
        lift = Math.sin(f * Math.PI) * 7; frame = Math.floor(now / 90) % 2 ? 'fly1' : 'fly0';
        if (f >= 1) { q.fly = null; q.since = now; q.rest = now + REST; q.leg = null; }
      } else {
        const T = (now - q.since) / 1000, cyc = 3.6 + (q.ph % 1) * 1.4, c = T % cyc, n = Math.floor(T / cyc);
        if (c < 1.0) {                                           // a hop to a spot near home, then three pecks
          if (!q.leg || q.leg.n !== n) {
            const ang = Math.random() * Math.PI * 2, r = Math.random() * 0.22, home = q.home.map((v, k) => v + (q.at[k] - v) * 0.3);
            q.leg = { n, from: q.at.slice(), to: [home[0] + Math.cos(ang) * r, home[1] + Math.sin(ang) * r] };
            const [ti, tj] = lotPt(L, q.leg.to[0], q.leg.to[1]), [fi, fj] = lotPt(L, q.leg.from[0], q.leg.from[1]); q.face = flipOf(ti - fi, tj - fj);
          }
          q.at = [q.leg.from[0] + (q.leg.to[0] - q.leg.from[0]) * c, q.leg.from[1] + (q.leg.to[1] - q.leg.from[1]) * c];
          frame = Math.floor(c / 0.18) % 2 ? 'walk1' : 'walk0';
        } else frame = ['peck0', 'peck1', 'walk0'][Math.floor((c - 1.0) / 0.22) % 3];
      }
      const [i2, j2] = lotPt(L, q.at[0], q.at[1]), img = A.pigeon(frame, q.face), up = lift;
      out.push(item('pigeon', i2, j2, 3, 6 + up, (g, x, y) => { ArtStyle.shadow(g, x, y, 2); ArtStyle.put(g, img, x, ArtStyle.snap(y - up)); }));
    }
    return out;
  }

  /* ---------- ducks: in from the sidewalk at the pond's front, a round of the water, and out ---------- */
  const DUCK_PATH = [[4.2, 3.05], [3.45, 2.6], [3.0, 2.2], [2.25, 1.6], [1.4, 1.75], [1.5, 2.35], [2.3, 2.6], [2.95, 2.3], [3.45, 2.6], [4.2, 3.05], [4.2, 3.6]];
  const DUCK_SP = 0.2, DUCK_CYC = 75, DUCK_TOTAL = pathLen(DUCK_PATH) / DUCK_SP;
  const FAMILY = [[0, 'duck'], [1.1, 'duckling'], [1.9, 'duckling'], [2.7, 'duckling']];
  const inWater = (a, b) => ((a - 2) / 1.0) ** 2 + ((b - 2) / 0.78) ** 2 <= 1.0;
  function ducks(L, now) {
    const out = [], T = (now / 1000 + hashOf(L) * 7) % DUCK_CYC;
    FAMILY.forEach(([lag, kind], k) => {
      const tt = T - lag; if (tt < 0 || tt > DUCK_TOTAL) return;
      const [a, b, da, db, done, walked] = along(DUCK_PATH, DUCK_SP, tt); if (done) return;
      const [i, j] = lotPt(L, a, b), [i1, j1] = lotPt(L, a + da, b + db), flip = flipOf(i1 - i, j1 - j);
      const wet = inWater(a, b), frame = wet ? 'swim' : Math.floor(walked / 0.05) % 2 ? 'walk1' : 'walk0';
      const fade = Math.max(0, Math.min(1, tt / 0.8, (DUCK_TOTAL - tt) / 0.8));
      const img = (kind === 'duck' ? A.duck : A.duckling)(frame, flip), bob = wet ? ArtStyle.snap(Math.sin(now / 420 + k) * 0.5) : 0;
      out.push(item(kind, i, j, 4, 5, (g, x, y) => { g.globalAlpha = fade; if (!wet) ArtStyle.shadow(g, x, y, kind === 'duck' ? 3 : 2); ArtStyle.put(g, img, x, y + (wet ? 1 : 0) + bob); g.globalAlpha = 1; }));
    });
    return out;
  }

  /* ---------- fireflies: after dark, a dozen over every park, drifting and blinking in gold ---------- */
  const FLIES = 12, DUSK = 0.35, SHADES = 32;
  /* One ready picture for each firefly, where each was four see-through squares drawn again every frame (1.3.3 and
     before): two pixels to a map pixel, its middle at (3, 3), made once for each of 32 strengths of glow. */
  const glows = [];
  function glowArt(n) {
    if (glows[n]) return glows[n];
    const [c, g] = mkCanvas(7, 7), al = n / SHADES;
    g.fillStyle = '#FFE38A';
    g.globalAlpha = al * 0.16; g.fillRect(0, 1, 7, 5); g.fillRect(1, 0, 5, 7);
    g.globalAlpha = al * 0.4; g.fillRect(2, 2, 3, 3);
    g.globalAlpha = al; g.fillStyle = '#FFF8D6'; g.fillRect(3, 3, 1, 1);
    return glows[n] = c;
  }
  /* Below two screen pixels to a map pixel the picture is smoothed: taken pixel by pixel, its bright middle, half a map
     pixel wide, would drop out on the way down. */
  function drawGlow(g, n, x, y) {
    const was = g.imageSmoothingEnabled, t = g.getTransform();
    g.imageSmoothingEnabled = Math.abs(t.a) < 2;
    g.drawImage(glowArt(n), Math.round(x * 2) / 2 - 1.5, Math.round(y * 2) / 2 - 1.5, 3.5, 3.5);
    g.imageSmoothingEnabled = was;
  }
  function fireflies(L, now) {
    if (Light.t < DUSK) return [];
    const out = [], s = now / 1000, k0 = hashOf(L), dark = Math.min(1, (Light.t - DUSK) / (1 - DUSK) * 1.4);
    for (let k = 0; k < FLIES; k++) {
      const ph = k0 + k * 1.91;
      const a = 2 + 1.55 * Math.sin(s * (0.11 + k * 0.013) + ph), b = 2 + 1.55 * Math.sin(s * (0.087 + k * 0.011) + ph * 1.7);
      const alt = 5 + 3 * Math.sin(s * 0.7 + ph * 2.3), glow = Math.max(0, Math.sin(s * (1.1 + k * 0.17) + ph * 3)) ** 2;
      if (glow < 0.04) continue;
      const shade = Math.round(glow * dark * SHADES);
      if (!shade) continue;
      const [i, j] = lotPt(L, a, b);
      out.push(item('firefly', i, j, 2, alt + 2, (g, x, y) => drawGlow(g, shade, x, y - alt)));
    }
    return out;
  }

  /* The map's critters now, given where the street's people stand ([i, j] in tiles), for the pigeons to shy from. */
  function items(crowd) {
    if (!ArtStyle.isNew()) return [];                          // the old style shows none, as its drones take on no jobs
    const out = [], now = clock(), list = parks();
    for (const L of list) {
      if (PIG_HOME[L.id]) out.push(...pigeons(L, now, crowd));
      if (L.id === 'pond') out.push(...ducks(L, now));
      out.push(...fireflies(L, now));
    }
    if (flocks.size > list.length) for (const k of [...flocks.keys()]) if (!list.some(L => L.key === k)) flocks.delete(k);
    return out;
  }
  return { items, _test: { parks: () => parks().map(L => ({ ...L })), flocks: () => [...flocks.entries()].map(([k, f]) => ({ k, n: f.length, flying: f.filter(q => q.fly).length })),
    PIG_HOME, DUCK_PATH, DUCK_CYC, DUCK_TOTAL, inWater, lotPt, skew: ms => { skew = ms; seen.at = -1e9; } } };
})();
