const MapView = (() => {
  const { S, MARGIN, TW, TH, PITCH } = WORLD;
  const HW = TW / 2, HH = TH / 2;
  const SLAB = 14;
  let NU = 0, NV = 0, OU = 0, OV = 0, TI = 0, TJ = 0, WX0 = 0, WX1 = 0, WY0 = 0, WY1 = 0;   // set by applyWorld() from WORLD

  let canvas, ctx, wrap;
  let dpr = 1, vw = 1, vh = 1;               // canvas size in device pixels
  const cam = { x: 0, y: 220, z: 2 };         // z: device pixels per art pixel; whole numbers are crisp
  let worldCanvas = null, layers = null, barePlot = null, rings = null;
  const animIdx = new Map();   // last drawn frame per animated block
  Light.onChange(() => {
    if (!layers) return;
    bcache.clear(); flat.clear();
    layers = renderPlotLayers(); barePlot = renderBarePlot(); worldCanvas = buildWorld();
    invalidate();
  });
  ArtStyle.onChange(() => { if (!layers) return; worldCanvas = buildWorld(); invalidate(); });   // the streets in the other style
  const bcache = new Map();
  let ghost = null;            // the project being aimed while planting
  let planting = null;         // { id, t0, dur, then }: a freshly planted block solidifying
  let dirty = true, raf = 0, lastT = 0, clean = false;
  const anim = { glide: null, zoom: null };
  const keys = new Set();
  let hoverId = null;
  let lightId = null;                                     // a building lit from outside the map: a row pointed at in All tasks
  let mode = { name: 'idle' };               // idle | place {pendingName, pendingId, target} | move {id, target, gx, gy}
  let gesture = null;
  const pointers = new Map();
  let settleTimer = null, lastAnchor = null;

  /* ---------- geometry ---------- */
  const tileToWorld = (i, j) => [(i - j) * HW, (i + j) * HH];
  const worldToTile = (x, y) => [(y / HH + x / HW) / 2, (y / HH - x / HW) / 2];
  const plotTop = (u, v) => tileToWorld(MARGIN + u * PITCH, MARGIN + v * PITCH);
  const zMin = () => 1;
  /* the closest zoom, always an even step (8x on a screen at 1x): at 110%, 8.8 rounded to 9 sat past the last step, 8 */
  const zMax = () => Math.max(4, 2 * Math.round(4 * dpr));
  function xf() { const z = cam.z; return { z, tx: Math.round(vw / 2 - cam.x * z), ty: Math.round(vh / 2 - cam.y * z) }; }
  function worldToCss(x, y) { const { z, tx, ty } = xf(); return [(x * z + tx) / dpr, (y * z + ty) / dpr]; }
  function cssToWorld(cx, cy) { const { z, tx, ty } = xf(); return [(cx * dpr - tx) / z, (cy * dpr - ty) / z]; }
  function clampCam() { cam.x = clamp(cam.x, WX0, WX1); cam.y = clamp(cam.y, WY0, WY1); }

  /* ---------- the streets' fixed choices, shared by the ground and the traffic on it ---------- */
  const seed = (...k) => mulberry32(k.reduce((h, v) => (Math.imul(h ^ (v + 0x9e37), 0x85ebca6b) + 0x27d4eb2f) >>> 0, 17));
  const pick = (r, weights) => { let x = r() * weights.reduce((s, w) => s + w[1], 0); for (const [v, w] of weights) { if ((x -= w) < 0) return v; } return weights[0][0]; };
  /* At each end of a street segment: a zebra crossing, a stop line, or nothing. A segment along i runs beside lot li
     on the u axis, across road ri on the v axis; along j the other way round. Dealt by the city's plot, so a mark
     stays where it is when the map grows. */
  const crossMark = (li, ri, along, e) => pick(seed(li + (along ? OU : OV), ri + (along ? OV : OU), along ? 1 : 2, e, 7), [['zebra', 55], ['stop', 30], ['none', 15]]);

  /* ---------- street props: fixed per block side, like the street details ---------- */
  /* A block's four sides, each measured from its own corner going round clockwise: the north-east side from the top
     corner, the south-east from the right, the south-west from the bottom, the north-west from the left. A prop faces
     its street: its front shows on the south-east and south-west sides, its back on the north-east and north-west.
     Its foot stands on the sidewalk; on the front sides it stands near the curb, so it reaches back over the plot's rim,
     and on the back sides near the plot, so it stays out of the street. */
  const PROP_SIDES = [
    { name: 'ne', back: true, off: 0.06, at: (a0, b0, a1, b1, a, o) => [a0 + a, b0 - o] },
    { name: 'se', back: false, off: 0.22, at: (a0, b0, a1, b1, a, o) => [a1 + o, b0 + a] },
    { name: 'sw', back: false, off: 0.22, at: (a0, b0, a1, b1, a, o) => [a1 - a, b1 + o] },
    { name: 'nw', back: true, off: 0.06, at: (a0, b0, a1, b1, a, o) => [a0 - o, b1 - a] },
  ];
  /* Which street a view faces as drawn: a front the one named in props.json (PROPS' faces), south-east or south-west;
     its back the opposite one, the same diagonal turned around. Mirrored, a view turns to the other street on the same
     side of the camera (south-east and south-west, or north-east and north-west), so each view serves two sides and is
     mirrored on the one it does not face. */
  const TURNED = { se: 'nw', sw: 'ne', ne: 'sw', nw: 'se' };
  function propFaces(kind, back) {
    const pr = typeof PROPS === 'undefined' ? null : PROPS.find(p => p.id === kind);
    const front = pr ? pr.faces : 'sw';
    return back ? TURNED[front] : front;
  }
  let propCache = { key: '', list: [] };
  const mod = (x, m) => ((x % m) + m) % m;
  /* Bus stops follow a fixed pattern; a vending machine stands mid-block; a holo billboard by the corner, just past
     where a zebra lands; a bin on a building's two front sides, where people walk in. At most two to a side, kept
     apart. Every draw is taken whatever the block holds, so planting a building only adds or takes away its bins.
     Each side is dealt by the city's plot, so the props stay with their blocks when the map grows.
     The amount scales how many: each prop has its own draw, so a higher amount only adds props and a lower one only
     takes some away, and none moves. Bus stops keep the pattern up to today's amount, and above it some stand off the
     pattern too. Deal again lays them out anew by the same rules. A kind turned off is only taken away. */
  function propPlan() {
    const c = DB.city, built = new Set(buildings().map(p => p.plot.u + ',' + p.plot.v));
    const key = [NU, NV, OU, OV, c.props, c.busstop, c.vending, c.billboard, c.bin, c.amount, c.deal].join(':') + ':' + [...built].sort().join(';');
    if (propCache.key === key) return propCache.list;
    const list = [], amt = c.amount, deal = c.deal;
    const pat = deal ? (r => [1 + Math.floor(r() * 4), 1 + Math.floor(r() * 4), 1 + Math.floor(r() * 4), Math.floor(r() * 5)])(mulberry32(deal * 7919 + 13)) : [3, 5, 7, 0];
    if (c.props) for (let u = 0; u < NU; u++) for (let v = 0; v < NV; v++) {
      const U = u + OU, V = v + OV;
      const a0 = MARGIN + u * PITCH, b0 = MARGIN + v * PITCH, a1 = a0 + S, b1 = b0 + S;
      PROP_SIDES.forEach((sd, k) => {
        const r = deal ? seed(U, V, k, 61, deal) : seed(U, V, k, 61), d = Array.from({ length: 6 }, () => r());
        const e = (deal ? seed(U, V, k, 62, deal) : seed(U, V, k, 62))();
        const want = [];
        if (mod(U * pat[0] + V * pat[1] + k * pat[2] + pat[3], 5) === 0 ? e < Math.min(1, amt) : e < (amt - 1) * 0.25) want.push(['busstop', 1.2 + d[0] * 1.6]);
        if (built.has(u + ',' + v) && !sd.back && d[1] < 0.6 * amt) want.push(['bin', 0.9 + d[2] * 2.2]);
        if (d[3] < 0.2 * amt) want.push(['vending', 1.5 + d[4]]);
        if (d[5] < 0.15 * amt) want.push(['billboard', 0.62]);
        const placed = [];
        for (const [kind, a] of want) {
          if (placed.length >= 2) break;
          if (placed.some(o => Math.abs(o.a - a) < (kind === 'busstop' || o.kind === 'busstop' ? 1.1 : 0.8))) continue;
          placed.push({ kind, a });
        }
        for (const { kind, a } of placed) {
          if (!c[kind]) continue;
          const [i, j] = sd.at(a0, b0, a1, b1, a, sd.off);
          list.push({ kind, u, v, side: sd.name, a, i, j, back: sd.back, mirror: propFaces(kind, sd.back) !== sd.name });
        }
      });
    }
    propCache = { key, list };
    return list;
  }

  /* ---------- static art ---------- */
  /* The ground: a street grid. Every lot is a block wrapped in sidewalks, the gaps between lots
     are two-lane streets, a ring road runs round the city, and empty lots are grass. Every detail is dealt by the
     city's plot or tile, never by its place on the grid, so it stays put when a line or a ring is added.
     With the new art (ArtStyle, 0.3.22) it is drawn at twice the resolution, the buildings' pixel size, with one-pixel
     lines, more and finer grain, and a dark line at the curb's foot: K is its pixels per map pixel, kept on it as k. */
  function buildWorld() {
    const w = WX1 - WX0, hgt = WY1 - WY0 + 2, K = ArtStyle.isNew() ? 2 : 1;
    const [c, g] = mkCanvas(w * K, hgt * K);
    c.k = K;
    const ox = -WX0;
    const pt = (i, j) => { const [x, y] = tileToWorld(i, j); return [K * (ox + x), K * y]; };
    const Q = (i0, j0, i1, j1, col) => fillPoly(g, [pt(i0, j0), pt(i1, j0), pt(i1, j1), pt(i0, j1)], col);
    const left = [0, K * TJ * HH], bottom = [K * (ox + (TI - TJ) * HW), K * (TI + TJ) * HH], right = [K * w, K * TI * HH];
    fillPoly(g, [left, bottom, [bottom[0], bottom[1] + K * SLAB], [left[0], left[1] + K * SLAB]], worldColor('slabL'));
    fillPoly(g, [bottom, right, [right[0], right[1] + K * SLAB], [bottom[0], bottom[1] + K * SLAB]], worldColor('slabR'));
    g.fillStyle = worldColor('strata');
    const stepsL = K * (TI * HW) / 2, stepsR = K * (TJ * HW) / 2;
    for (let k = 0; k < stepsL; k++) g.fillRect(2 * k, left[1] + 6 * K + k, 2, 1);
    for (let k = 0; k < stepsR; k++) g.fillRect(bottom[0] + 2 * k, bottom[1] + 5 * K - k, 2, 1);

    /* lots and roads along each axis: i runs over u, j over v */
    const axis = (n, span) => {
      const lots = [], roads = [[0, MARGIN]];
      for (let k = 0; k < n; k++) {
        const l0 = MARGIN + k * PITCH;
        lots.push([l0, l0 + S]);
        roads.push(k < n - 1 ? [l0 + S, l0 + PITCH] : [l0 + S, span]);
      }
      return { lots, roads };
    };
    const I = axis(NU, TI), J = axis(NV, TJ);
    const SW = 0.3, PX = 1 / (16 * K), MP = 1 / 16;   // sidewalk width, one pixel and one map pixel in tile units
    const DOTS = K === 2 ? { grain: 22, grass: 160 } : { grain: 9, grass: 70 };   // finer pixels, more of them
    const C = k => worldColor(k);
    Q(0, 0, TI, TJ, C('road'));                           // asphalt everywhere, then everything on top of it
    const px = (i, j, col) => { const [x, y] = pt(i, j); g.fillStyle = col; g.fillRect(Math.round(x), Math.round(y), 1, 1); };
    const ellipse = (ci, cj, r, col, n = 20) => fillPoly(g, Array.from({ length: n }, (_, k) => pt(ci + r * Math.cos(k / n * 2 * Math.PI), cj + r * Math.sin(k / n * 2 * Math.PI))), col);
    for (let i = 0; i < TI; i++) for (let j = 0; j < TJ; j++) {        // a faint grain, dealt by the city's tile
      const r = seed(i + OU * PITCH, j + OV * PITCH, 5);
      for (let n = 0; n < DOTS.grain; n++) px(i + r(), j + r(), r() < 0.6 ? C('roadDk') : C('roadLt'));
    }
    for (const along of [true, false]) {        // a street segment: along i (j across the road) or along j
      const lotsA = along ? I.lots : J.lots, roadsA = along ? J.roads : I.roads;
      const oL = along ? OU : OV, oR = along ? OV : OU;
      for (let li = 0; li < lotsA.length; li++) {
        const [l0, l1] = lotsA[li];
        for (let ri = 0; ri < roadsA.length; ri++) {
          const [r0, r1] = roadsA[ri];
          const outer = ri === 0 || ri === roadsA.length - 1;
          const q = (a0, a1, c0, c1, col) => along ? Q(a0, c0, a1, c1, col) : Q(c0, a0, c1, a1, col);
          const P = (a, c) => along ? [a, c] : [c, a];
          const r = seed(li + oL, ri + oR, along ? 1 : 2);
          const in0 = r0 + SW, in1 = r1 - SW, mid = (r0 + r1) / 2;
          /* wear: a repaired patch, a crack, a manhole, a drain at the curb */
          if (r() < 0.4) {
            const len = 0.35 + r() * 0.5, w = 0.14 + r() * 0.16, a = l0 + 0.5 + r() * (l1 - l0 - 1 - len), c = in0 + 0.04 + r() * (in1 - in0 - w - 0.08);
            q(a, a + len, c, c + w, C('patchEdge')); q(a + MP, a + len - MP, c + MP, c + w - MP, C('patch'));
          }
          if (r() < 0.35) {
            let [ci, cj] = P(l0 + 0.6 + r() * (l1 - l0 - 1.2), in0 + 0.1 + r() * (in1 - in0 - 0.2));
            const [x0, y0] = pt(ci, cj); let x = Math.round(x0), y = Math.round(y0);
            g.fillStyle = C('crack');
            for (let k = 0; k < 7 + r() * 8; k++) { g.fillRect(x, y, 1, 1); x += r() < 0.5 ? 1 : -1; y += r() < 0.35 ? 1 : 0; }
          }
          if (r() < 0.3) {
            const [ci, cj] = P(l0 + 0.7 + r() * (l1 - l0 - 1.4), r() < 0.5 ? (in0 + mid) / 2 : (mid + in1) / 2);
            ellipse(ci, cj, 0.11, C('manhole')); ellipse(ci, cj, 0.075, C('manholeHi')); ellipse(ci, cj, 0.05, C('manhole'));
          }
          if (r() < 0.45) {
            const a = l0 + 0.5 + r() * (l1 - l0 - 1), side = r() < 0.5;
            const c0 = side ? in0 : in1 - 0.07;
            q(a, a + 0.16, c0, c0 + 0.07, C('drain'));
            for (let k = 1; k < 4; k++) q(a + k * 0.04, a + k * 0.04 + PX, c0 + PX, c0 + 0.07 - PX, C('roadLt'));
          }
          /* markings: each street its own; the ring road is always the avenue with a double line. The ring road deals
             its own marking too, unused, so a street that stops or starts being the ring keeps its sidewalks. */
          const own = pick(r, [['dash', 45], ['double', 18], ['none', 17], ['arrows', 20]]);
          const dashes = own === 'dash' || own === 'arrows' ? (() => { const step = 0.55 + r() * 0.35; return { step, len: step * (0.4 + r() * 0.2), phase: r() * step }; })() : null;
          const kind = outer ? 'double' : own;
          if (kind === 'dash' || kind === 'arrows') {
            const { step, len, phase } = dashes;
            for (let k = l0 + 0.62 + phase; k < l1 - 0.62; k += step) q(k, Math.min(k + len, l1 - 0.62), mid - MP / 2, mid + MP / 2, C('dash'));
          } else if (kind === 'double') {
            q(l0 + 0.5, l1 - 0.5, mid - PX * 1.5, mid - PX / 2, C('dash'));
            q(l0 + 0.5, l1 - 0.5, mid + PX / 2, mid + PX * 1.5, C('dash'));
          }
          if (kind === 'arrows') {                                  // turn arrows in each lane, pointing at the next crossing
            for (const [end, dir] of [[l0 + 0.62, -1], [l1 - 0.62, 1]]) {
              const lane = dir > 0 ? (mid + in1) / 2 : (in0 + mid) / 2;
              const tip = end, back = end - dir * 0.34;
              fillPoly(g, [pt(...P(tip, lane)), pt(...P(tip - dir * 0.12, lane - 0.09)), pt(...P(tip - dir * 0.12, lane + 0.09))], C('paint'));
              q(Math.min(back, tip - dir * 0.12), Math.max(back, tip - dir * 0.12), lane - PX, lane + PX, C('paint'));
            }
          }
          /* sidewalks: each side its own paving, and some with a grass verge */
          for (const [s0, s1, roadSide] of [[r0, r0 + SW, r0 + SW], [r1 - SW, r1, r1 - SW]]) {
            q(l0, l1, s0, s1, C('walk'));
            const pave = pick(r, [['tiles', 45], ['brick', 30], ['plain', 25]]);
            if (pave === 'tiles') for (let k = l0 + 0.5; k < l1; k += 0.5) q(k, k + PX, s0, s1, C('joint'));
            else if (pave === 'plain') for (let k = l0 + 1; k < l1; k += 1) q(k, k + PX, s0, s1, C('joint'));
            else {
              const m1 = (s0 + s1) / 2;
              q(l0, l1, m1 - PX / 2, m1 + PX / 2, C('joint'));
              for (let k = l0 + 0.25; k < l1; k += 0.25) { q(k, k + PX, s0, m1, C('joint')); q(k + 0.125, k + 0.125 + PX, m1, s1, C('joint')); }
            }
            if (r() < 0.28) {                                      // a grass verge along the curb, with a few shrubs
              const v0 = roadSide === s1 ? s1 - 0.11 : s0, v1 = v0 + 0.11;
              q(l0 + 0.4, l1 - 0.4, v0, v1, C('verge'));
              for (let k = l0 + 0.5 + r() * 0.3; k < l1 - 0.5; k += 0.35 + r() * 0.4) px(...P(k, (v0 + v1) / 2), C('vergeDk'));
            }
            q(l0, l1, roadSide === s1 ? s1 - PX : s0, roadSide === s1 ? s1 : s0 + PX, C('curb'));   // the curb edge facing the road
            if (K === 2) q(l0, l1, roadSide === s1 ? s1 : s0 - PX, roadSide === s1 ? s1 + PX : s0, C('roadDk'));   // and its foot in the road
          }
          /* each end: a crosswalk, a stop line, or nothing */
          for (const [end, e] of [[l0 + 0.06, 0], [l1 - 0.4, 1]]) {
            const how = crossMark(li, ri, along, e);
            if (how === 'zebra') for (let s0 = in0 + 0.1; s0 + 0.12 <= in1 - 0.05; s0 += 0.24) q(end, end + 0.34, s0, s0 + 0.12, C('stripe'));
            else if (how === 'stop') {                            // across the lane that drives toward this end, on the right
              const at = e ? end + 0.3 : end, far = along ? e : !e;
              q(at, at + 0.05, far ? mid : in0 + 0.05, far ? in1 - 0.05 : mid, C('paint'));
            }
          }
        }
      }
    }
    for (let ai = 0; ai < I.roads.length; ai++) for (let bi = 0; bi < J.roads.length; bi++) {   // crossings: corners, and each its own middle
      const [a0, a1] = I.roads[ai], [b0, b1] = J.roads[bi];
      for (const [i0, i1] of [[a0, a0 + SW], [a1 - SW, a1]]) for (const [j0, j1] of [[b0, b0 + SW], [b1 - SW, b1]]) Q(i0, j0, i1, j1, C('walk'));
      const ci = (a0 + a1) / 2, cj = (b0 + b1) / 2, rr = Math.min(a1 - a0, b1 - b0) / 2 - SW;
      const r = seed(ai + OU, bi + OV, 91);
      const ring = ai === 0 || ai === I.roads.length - 1 || bi === 0 || bi === J.roads.length - 1;
      const kind = ring ? pick(r, [['plain', 70], ['manhole', 30]]) : pick(r, [['plain', 50], ['manhole', 22], ['island', 12], ['box', 16]]);
      if (kind === 'manhole') { ellipse(ci + 0.15, cj - 0.1, 0.11, C('manhole')); ellipse(ci + 0.15, cj - 0.1, 0.075, C('manholeHi')); ellipse(ci + 0.15, cj - 0.1, 0.05, C('manhole')); }
      else if (kind === 'island') {                                // a small roundabout: a curb ring, grass, and a painted circle round it
        ellipse(ci, cj, rr * 0.72, C('paint'), 28); ellipse(ci, cj, rr * 0.72 - PX, C('road'), 28);
        ellipse(ci, cj, rr * 0.42, C('curb'), 24); ellipse(ci, cj, rr * 0.42 - PX, C('island'), 24);
        const rs = seed(ai + OU, bi + OV, 92);
        for (let n = 0; n < 6; n++) { const t = rs() * Math.PI * 2, d = rs() * rr * 0.28; px(ci + d * Math.cos(t), cj + d * Math.sin(t), C('vergeDk')); }
      } else if (kind === 'box') {                                 // a yellow box junction: keep clear
        const d = rr * 0.62, col = C('dash');
        Q(ci - d, cj - d, ci + d, cj - d + PX, col); Q(ci - d, cj + d - PX, ci + d, cj + d, col);
        Q(ci - d, cj - d, ci - d + PX, cj + d, col); Q(ci + d - PX, cj - d, ci + d, cj + d, col);
        for (let s = 0; s <= 1; s += PX / (4 * d)) { px(ci - d + 2 * d * s, cj - d + 2 * d * s, col); px(ci - d + 2 * d * s, cj + d - 2 * d * s, col); }
      }
    }
    I.lots.forEach(([a0, a1], u) => J.lots.forEach(([b0, b1], v) => {   // empty lots are grass until a building is planted
      const rnd = seed(u + OU, v + OV, 99);
      Q(a0, b0, a1, b1, Light.mixHex('#D4F2DE', '#1D302C'));
      for (let n = 0; n < DOTS.grass; n++) {
        const [x, y] = pt(a0 + 0.1 + rnd() * (a1 - a0 - 0.2), b0 + 0.1 + rnd() * (b1 - b0 - 0.2));
        g.fillStyle = rnd() < 0.8 ? Light.mixHex('#A9E2BE', '#26423A') : Light.mixHex('#FFFFFF', '#2F5046');
        g.fillRect(Math.round(x), Math.round(y), 1, 1);
      }
    }));
    g.fillStyle = worldColor('rim');
    for (let k = 0; k < stepsL; k++) g.fillRect(2 * k, left[1] + k - 1, 2, 1);
    for (let k = 0; k < stepsR; k++) g.fillRect(bottom[0] + 2 * k, bottom[1] - k - 1, 2, 1);
    return c;
  }
  function buildRings() {
    return {
      sel: ringCanvas(70, 35, 2, PAL.ring),
      selHi: ringCanvas(72, 36, 1, PAL.ringHi),
      hover: ringCanvas(70, 35, 1, PAL.ringHi),
      free: fillCanvas(64, 32, 'rgba(183, 165, 240, 0.16)'),
      freeRing: ringCanvas(64, 32, 1, 'rgba(255, 255, 255, 0.42)'),   // a very subtle white line round a free plot while planting (F3.4)
      target: fillCanvas(64, 32, PAL.target),
      targetRing: ringCanvas(66, 33, 1, PAL.ring),
    };
  }
  function bld(p) {
    let b = bcache.get(p.id);
    if (!b) { b = renderBuilding(p.id); bcache.set(p.id, b); }
    return b;
  }

  /* Where every part of a block lands in world space. lift raises it while it is carried.
     Art either brings its own plot (bottom edge on the ground at the plot's front corner) or
     stands on the standard plot the tool draws (bottom edge on the plot surface's front corner).
     Both are fit to the plot width. */
  /* Uploaded art wins, then the chosen generic building, then the code-drawn placeholder.
     Generic buildings bring the city's standard plot with them. */
  function artFor(p) {
    const custom = p && p.art && p.art.has ? Art.get(p.id) : null;
    if (custom) return { art: custom, ownPlot: !!p.art.includesPlot };
    const gen = p && p.generic ? Art.get('g:' + p.generic) : null;
    return gen ? { art: gen, ownPlot: true } : { art: null, ownPlot: false };
  }
  function blockGeom(p, u, v, lift = 0) {
    const [X, Y] = plotTop(u, v);
    const { art, ownPlot } = artFor(p);
    const plotX = X - 64, plotY = Y - PLOT.RAISE - PLOT.T - lift;
    if (art) {
      const s = PLOT.W / art.w, dh = art.h * s;
      const bottom = (ownPlot ? Y + 64 : Y - PLOT.RAISE + 64) - lift;
      return { kind: ownPlot ? 'artWhole' : 'artOnPlot', X, Y, art, s, plotX, plotY, flip: !!(p && p.flip),
        dx: X - 64, dy: bottom - dh, dw: PLOT.W, dh, top: Math.min(bottom - dh, plotY + PLOT.T), base: Y + 64 - lift };
    }
    const b = bld(p);
    const fy = Y - PLOT.RAISE + 48 - lift;     // floor point of the placeholder's footprint
    const dy = fy - (b.CH - BLD.PAD);
    return { kind: 'placeholder', X, Y, b, plotX, plotY, flip: !!(p && p.flip), dx: X - 32 - BLD.PAD, dy, top: dy + BLD.PAD, base: Y + 64 - lift };
  }
  /* In-between scales above 1 (like 1.5 device pixels per art pixel at 3x) are drawn sharp: the art is first
     enlarged crisply to the next whole scale, then scaled down smoothly, so pixels stay square and even. */
  let sharpCanvas = null, sharpCtx = null;
  function drawArt(art, x, y, w, hgt, frame = null) {
    const eff = cam.z * (w / art.w);          // device pixels per source pixel
    const idx = frame == null ? Art.indexAt(art, performance.now()) : frame;
    const between = Math.abs(eff - Math.round(eff)) > 0.02;
    if (between && eff > 1) {
      const k = Math.ceil(eff), sw = art.w * k, sh = Math.ceil(art.h * k);
      if (!sharpCanvas) { sharpCanvas = document.createElement('canvas'); sharpCtx = sharpCanvas.getContext('2d'); }
      if (sharpCanvas.width < sw || sharpCanvas.height < sh) { sharpCanvas.width = Math.max(sharpCanvas.width, sw); sharpCanvas.height = Math.max(sharpCanvas.height, sh); }
      sharpCtx.clearRect(0, 0, sw, sh);
      sharpCtx.imageSmoothingEnabled = false;
      Art.draw(sharpCtx, art, idx, 0, 0, sw, sh);
      ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'medium';
      ctx.drawImage(sharpCanvas, 0, 0, sw, sh, x, y, w, hgt);
      ctx.imageSmoothingEnabled = false;
      return;
    }
    ctx.imageSmoothingEnabled = between || eff < 1;   // sharp at whole scales; smooth only when shrinking
    if (eff < 1) ctx.imageSmoothingQuality = 'high';
    Art.draw(ctx, art, idx, x, y, w, hgt);
    ctx.imageSmoothingEnabled = false;
  }
  function drawBlock(g, frame = null) {
    if (g.flip) { ctx.save(); ctx.translate(2 * g.X, 0); ctx.scale(-1, 1); }
    if (g.kind === 'artWhole') drawArt(g.art, g.dx, g.dy, g.dw, g.dh, frame);
    else if (g.kind === 'artOnPlot') { ctx.drawImage(barePlot, g.plotX, g.plotY); drawArt(g.art, g.dx, g.dy, g.dw, g.dh, frame); }
    else {
      ctx.drawImage(layers.under, g.plotX, g.plotY);
      ctx.drawImage(g.b.canvas, g.dx, g.dy);
      ctx.drawImage(layers.over, g.plotX, g.plotY);
    }
    if (g.flip) ctx.restore();
  }
  /* Empty lots are little parks, one of a few scenes picked by the city's plot (U, V). */
  const lotPlan = new Map();
  function mixHash(u, v) {
    let h = (Math.imul(u + 1, 374761393) + Math.imul(v + 1, 668265263)) | 0;
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return (h ^ (h >>> 16)) >>> 0;
  }
  /* Scenes are shuffled by a hash, then nudged so no park repeats a neighbour. Round the city's origin each plot checks
     the neighbours nearer the origin: from (0, 0) outward the one above and the one to the left, as before, and in the
     other three quarters the mirror of that. So every two neighbours are checked once, and a plot's scene depends only
     on its place in the city, never on where the map's edge is. */
  function lotVariant(U, V) {
    const key = U + ',' + V;
    if (lotPlan.has(key)) return lotPlan.get(key);
    const n = LOTS.length, near = [];
    if (U >= 0 && V >= 0) { if (V > 0) near.push(lotVariant(U, V - 1)); if (U > 0) near.push(lotVariant(U - 1, V)); }
    else if (U < 0 && V >= 0) { near.push(lotVariant(U + 1, V)); if (V > 0) near.push(lotVariant(U, V - 1)); }
    else if (U < 0) near.push(lotVariant(U + 1, V), lotVariant(U, V + 1));
    else { near.push(lotVariant(U, V + 1)); if (U > 0) near.push(lotVariant(U - 1, V)); }
    let k = mixHash(U, V) % n;
    for (let tries = 0; tries < n && near.includes(k); tries++) k = (k + 1) % n;
    lotPlan.set(key, k);
    return k;
  }
  /* A park's scene: the one picked for it in Edit City, or else the one dealt by its place. */
  function lotIndex(u, v) {
    const U = u + OU, V = v + OV, pick = DB.city.parks[U + ',' + V], at = pick ? LOTS.findIndex(l => l.id === pick) : -1;
    return at >= 0 ? at : lotVariant(U, V);
  }
  const lotFlip = (u, v) => mod((u + OU) * 7 + (v + OV) * 13, 3) === 1;   // mirror some of them, for variety
  function lotScene(u, v) {
    if (typeof LOTS === 'undefined' || !LOTS.length) return null;
    return Art.get('lot:' + LOTS[lotIndex(u, v)].id);
  }
  function drawLot(u, v) {
    const art = lotScene(u, v);
    if (!art) return;
    const [X, Y] = plotTop(u, v);
    const s = PLOT.W / art.w, dh = art.h * s;
    const flip = lotFlip(u, v);
    if (flip) { ctx.save(); ctx.translate(2 * X, 0); ctx.scale(-1, 1); }
    drawArt(art, X - 64, Y + 64 - dh, PLOT.W, dh);
    if (flip) ctx.restore();
  }
  /* A small canvas drawn at half size, like the props: sharp at every zoom. Garbage uses it. */
  const halfArt = new WeakMap();
  function drawHalf(c, x, y) {
    let a = halfArt.get(c);
    if (!a) { a = { w: c.width, h: c.height, base: c, frames: [] }; halfArt.set(c, a); }
    drawArt(a, x, y, c.width / 2, c.height / 2, 0);
  }
  function drawRing(r, X, Y) {
    if (r.half) ctx.drawImage(r.canvas, X - r.cx, Y + 32 - r.cy, r.canvas.width / 2, r.canvas.height / 2);   // drawn at the buildings' pixels (0.3.28)
    else ctx.drawImage(r.canvas, X - r.cx, Y + 32 - r.cy);
  }
  /* A building's marquee sign (0.3.27, Marquee in 41-marquee.js): where it lands in world space, at half size like the
     buildings, its anchor on its spot from the plot's middle. Drawn with its block, after it, so the block's depth sort
     holds it too. */
  function signAt(p, u, v, lift = 0) {
    if (typeof Marquee === 'undefined' || !Marquee.on(p)) return null;
    const o = Marquee.of(p), r = Marquee.render(p), [X, Y] = plotTop(u, v);
    return { r, x: X + o.at[0] - r.rx / 2, y: Y + 32 + o.at[1] - r.ry / 2 - lift, w: r.w / 2, h: r.h / 2 };
  }
  function drawSign(p, u, v, lift = 0) {
    const s = signAt(p, u, v, lift);
    if (s) drawHalf(s.r.frames[Marquee.frameAt(performance.now())], s.x, s.y);
  }
  /* The props on screen, as figures for the depth sort: each stands on the middle of its bottom row, at half size like
     the buildings, and a mirrored one turns round that point. People walk through them, in front or behind by depth. */
  function propItems() {
    if (typeof PROPS === 'undefined') return [];
    const out = [], z = cam.z, hx = vw / (2 * z), hy = vh / (2 * z);
    for (const pr of propPlan()) {
      const art = Art.get('prop:' + pr.kind + ':' + (pr.back ? 'back' : 'front'));
      if (!art) continue;
      const [x, y] = tileToWorld(pr.i, pr.j), X = Math.round(x), Y = Math.round(y), w = art.w / 2, hgt = art.h / 2;
      const left = X - Math.round(art.w / 2) / 2, top = Y + 1 - hgt;
      const box = { x0: X - w / 2 - 1, x1: X + w / 2 + 1, y0: top, y1: Y + 1 };
      if (box.x1 < cam.x - hx || box.x0 > cam.x + hx || box.y1 < cam.y - hy || box.y0 > cam.y + hy) continue;
      out.push({ i: pr.i, j: pr.j, key: pr.i + pr.j, box, prop: pr, draw: () => {
        if (pr.mirror) { ctx.save(); ctx.translate(2 * X, 0); ctx.scale(-1, 1); }
        drawArt(art, left, top, w, hgt, 0);
        if (pr.mirror) ctx.restore();
      } });
    }
    lastProps = out.length;
    return out;
  }
  let lastProps = 0;

  /* A block as one flat image at 1x: used to fade it as a unit, for previews, and for PNG export. */
  function flatBlock(p, frame = 0, scale = 2) {
    const g0 = blockGeom(p, 0, 0), [X0, Y0] = plotTop(0, 0);
    const minX = g0.X - 64, minY = Math.floor(Math.min(g0.top, g0.plotY)), maxY = Math.ceil(g0.base) + 1;
    const [cv, gc] = mkCanvas(PLOT.W * scale, (maxY - minY) * scale);
    const saved = ctx, zs = cam.z;
    ctx = gc; cam.z = scale;
    ctx.scale(scale, scale);
    ctx.translate(-minX, -minY);
    drawBlock(g0, g0.art ? frame : null);
    gc.setTransform(1, 0, 0, 1, 0, 0);          // leave the canvas clean for anyone who draws on it next
    ctx = saved; cam.z = zs;
    return { canvas: cv, ox: minX - X0, oy: minY - Y0, scale };
  }
  /* Draws a flattened block back onto the map at world size. */
  function drawFlat(c, x, y) {
    const w = c.canvas.width / c.scale, hh = c.canvas.height / c.scale, eff = cam.z / c.scale;
    ctx.imageSmoothingEnabled = Math.abs(eff - Math.round(eff)) > 0.02 || eff < 1;
    ctx.drawImage(c.canvas, x, y, w, hh);
    ctx.imageSmoothingEnabled = false;
  }
  const flat = new Map();
  function composed(p) {
    const id = p.id;
    const { art, ownPlot } = artFor(p);
    const key = (art ? art.url.length + ':' + art.w + ':' + ownPlot + ':' + (p.generic || '') : 'p') + ':' + (p.flip ? 'f' : '') + ':' + Light.t;
    const hit = flat.get(id);
    if (hit && hit.key === key) return hit;
    const out = Object.assign({ key }, flatBlock(p, 0));
    flat.set(id, out);
    return out;
  }
  /* Where a drone sets a load down on a building (0.3.22): the right shoulder of its roof, clear of the bubbles over
     its middle. Returns { h, dx }: how high the roof stands there over the plot's middle, and how far right, in map
     pixels. Read from the building's own picture: the roof's level is where most of its middle tops out (not a spire),
     and its span the columns round the middle within 8 map pixels of that level; the spot is 78% of the way across. */
  const roofs = new Map();
  function roofOf(p) {
    const c = composed(p), hit = roofs.get(p.id);
    if (hit && hit.key === c.key) return hit.r;
    let h = 40, dx = 0;
    try {
      const cv = c.canvas, w = cv.width, ht = cv.height, d = cv.getContext('2d').getImageData(0, 0, w, ht).data, mid = -c.ox * c.scale, tops = [];
      const top = x => { for (let y = 0; y < ht; y++) if (d[(y * w + x) * 4 + 3] > 200) return y; return ht; };
      const m0 = Math.max(0, Math.round(mid - w * 0.2)), m1 = Math.min(w - 1, Math.round(mid + w * 0.2)), slack = 8 * c.scale;
      for (let x = m0; x <= m1; x++) tops.push(top(x));
      const level = tops.slice().sort((A, B) => A - B)[Math.floor(tops.length * 0.35)];
      let a = Math.round(mid), b = Math.round(mid);
      while (a > m0 && top(a - 1) <= level + slack) a--;
      while (b < m1 && top(b + 1) <= level + slack) b++;
      const x = Math.round(a + (b - a) * 0.78);
      dx = (x - mid) / c.scale;
      const [, Y] = plotTop(p.plot.u, p.plot.v), [, my] = tileToWorld(MARGIN + p.plot.u * PITCH + S / 2, MARGIN + p.plot.v * PITCH + S / 2);
      h = Math.max(6, my - (Y + c.oy + Math.min(top(x), level + slack) / c.scale));
    } catch (e) { /* the picture could not be read: a middling height */ }
    roofs.set(p.id, { key: c.key, r: { h, dx } });
    return { h, dx };
  }
  /* How high a building's picture stands at a column dx map pixels right of its plot's middle, as seen: over the plot's
     middle, in map pixels; for a marquee sign's first spot on a wall (0.3.27). */
  const tops = new Map();
  function topAt(p, dx) {
    const c = composed(p);
    let hit = tops.get(p.id);
    if (!hit || hit.key !== c.key) tops.set(p.id, hit = { key: c.key, at: new Map() });
    if (hit.at.has(dx)) return hit.at.get(dx);
    let h = 40;
    try {
      const cv = c.canvas, x = clamp(Math.round(-c.ox * c.scale + dx * c.scale), 0, cv.width - 1), d = cv.getContext('2d').getImageData(x, 0, 1, cv.height).data;
      for (let y = 0; y < cv.height; y++) if (d[y * 4 + 3] > 200) { h = Math.max(0, 32 - c.oy - y / c.scale); break; }
    } catch (e) { /* the picture could not be read: a middling height */ }
    hit.at.set(dx, h);
    return h;
  }
  /* Canvas pixels per map pixel for previews: two screen pixels per map pixel, sharp on any screen. */
  const previewScale = () => Math.max(2, Math.round(2 * (window.devicePixelRatio || 1)));
  /* A preview canvas that keeps playing, and follows day and night, while it is on the page. */
  function livePreview(p, scale = 2) {
    const first = flatBlock(p, 0, scale).canvas;
    let last = '';
    const tick = () => {
      if (!first.isConnected) { clearInterval(timer); return; }
      const { art } = artFor(p);
      const i = art && art.animated ? Art.indexAt(art, performance.now()) : 0;
      const key = i + ':' + Light.t;
      if (key === last) return;
      last = key;
      const g = first.getContext('2d');
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.clearRect(0, 0, first.width, first.height);
      g.drawImage(flatBlock(p, i, scale).canvas, 0, 0);
    };
    const timer = setInterval(tick, 40);
    tick();
    return first;
  }
  /* The project view's header: a live banner of the building's own block of the city, its neighbours,
     parks, and streets included, in the city's current light. It is the map's own drawing, pointed at
     a small canvas for a moment, with no selection marks. */
  function profileScene(p, cssW = 420, minCssH = 0) {
    const sc = previewScale();
    const u = p.plot ? p.plot.u : 0, v = p.plot ? p.plot.v : 0;
    const g0 = blockGeom(p, u, v);
    const worldW = Math.max(180, Math.round(cssW / 2));
    let minY = Math.floor(Math.min(g0.top, g0.plotY)) - 16, maxY = Math.ceil(g0.base) + 22;
    const need = Math.ceil(minCssH / 2) - (maxY - minY);           // a short building gets more street around it
    if (need > 0) { minY -= Math.ceil(need / 2); maxY += Math.floor(need / 2); }
    return liveScene(sc, 2, worldW, maxY - minY, g0.X, (minY + maxY) / 2);
  }
  /* A marquee sign's own scene, in its Building panel (0.3.27): closer, 4 screen pixels a map pixel, round a point. */
  function signScene(p, cssW, cssH, at) {
    const k = 4, sc = Math.max(k, Math.round(k * (window.devicePixelRatio || 1))), u = p.plot ? p.plot.u : 0, v = p.plot ? p.plot.v : 0, [X, Y] = plotTop(u, v);
    return liveScene(sc, k, Math.round(cssW / k), Math.round(cssH / k), X + at[0], Y + 32 + at[1]);
  }
  /* The map's own drawing pointed at a small canvas round (cx, cy), worldW by worldH map pixels, sc canvas pixels and
     k screen pixels a map pixel, drawn again every 110 ms while it is on the page. */
  function liveScene(sc, k, worldW, worldH, cx, cy) {
    const [cv, gc] = mkCanvas(worldW * sc, worldH * sc);
    cv.style.width = worldW * k + 'px'; cv.style.height = worldH * k + 'px';
    const shot = () => {
      const saved = { ctx, vw, vh, x: cam.x, y: cam.y, z: cam.z, clean, noBubbles };
      ctx = gc; vw = cv.width; vh = cv.height; cam.x = cx; cam.y = cy; cam.z = sc; clean = true; noBubbles = true;
      try { paint(); } finally {
        ctx = saved.ctx; vw = saved.vw; vh = saved.vh; cam.x = saved.x; cam.y = saved.y; cam.z = saved.z; clean = saved.clean; noBubbles = saved.noBubbles;
        ctx.setTransform(1, 0, 0, 1, 0, 0);
      }
    };
    shot();
    const timer = setInterval(() => { if (!cv.isConnected) { clearInterval(timer); return; } shot(); }, 110);
    return cv;
  }
  function blockPng(p) {
    const c = composed(p).canvas;
    c.toBlob(blob => {
      if (!blob) { toast('The block could not be saved. Try again.', 'error'); return; }
      downloadBlob(blob, slug(p.name) + '-block.png');
      toast('Block saved as a PNG at 1x.');
    }, 'image/png');
  }

  /* Which project shows on which plot right now, including the preview while carrying one. */
  function displayLayout() {
    const m = new Map();
    for (const p of buildings()) m.set(p.plot.u + ',' + p.plot.v, p);
    if (mode.name === 'move') {
      const M = getBuilding(mode.id), T = mode.target;
      if (M && T && !(T.u === M.plot.u && T.v === M.plot.v)) {
        const A = M.plot.u + ',' + M.plot.v, K = T.u + ',' + T.v;
        const O = m.get(K);
        m.delete(A);
        if (O) m.set(A, O);
        m.set(K, M);
      }
    }
    return m;
  }

  /* A zoom between the even ones (3x, or any zoom while it glides, the wheel turns or two fingers pinch) is drawn whole
     at the next even zoom, where every building pixel lands on whole pixels, then shrunk smoothly onto the screen in
     one go: the look drawArt gives each piece of art at such a zoom, for one picture a frame rather than one for every
     building, park, prop and piece of garbage, which took a city with its garbage at the ceiling to 26 frames a second
     at 3x (0.1.85). At a whole zoom the shrunk frame is laid on the screen's own pixels, so the ground stays crisp. */
  let stage = null, stageCtx = null, pin = null, staging = true, staged = false, stagedAt = 0;   // staging: off only for the tests, to draw the old way
  const dropStage = debounce(() => { if (performance.now() - stagedAt > 2500) { stage = null; stageCtx = null; } }, 3000);   // a glide's big stage is let go once unused
  /* How far the panels docked on the map's left reach, in the map's own pixels: nobody of the street under them is
     sorted or drawn (Traffic Too Heavy, Round 1, B1, "Nothing drawn where you cannot see it"). Only the street's own figures, which are
     drawn again on every beat: a building or a prop is drawn there as before, so a panel that closes never uncovers
     a gap. A postcard and a building's own picture have no panel over them. */
  let cutX = -Infinity;
  function paint() {
    const z = cam.z, half = z / 2;
    staged = false;
    cutX = clean || ctx.canvas !== canvas || typeof panelEdge !== 'function' ? -Infinity : (panelEdge() * dpr - xf().tx) / z - 4;
    if (!staging || half <= 1 || Math.abs(half - Math.round(half)) <= 0.02) { if (stage) dropStage(); draw(); return; }
    staged = true; stagedAt = performance.now();
    const Z = 2 * Math.ceil(half), s = z / Z, { tx, ty } = xf();
    const whole = Math.abs(z - Math.round(z)) < 1e-6;
    /* where the frame starts on the stage, and where the stage lands on the screen, never past the screen's left or top */
    const at = d => { if (whole) { const m = Math.ceil(d / z); return [Z * m, d - z * m]; } const f = Math.ceil(d / s); return [f, d - s * f]; };
    const [ftx, ox] = at(tx), [fty, oy] = at(ty);
    const W = Math.ceil((vw + 2 * z) / s) + 2, H = Math.ceil((vh + 2 * z) / s) + 2;
    if (!stage) { stage = document.createElement('canvas'); stageCtx = stage.getContext('2d', { alpha: false }); }
    if (stage.width < W || stage.height < H || stage.width * stage.height > 2 * W * H) { stage.width = W; stage.height = H; }   // shrinks once a glide's start has passed
    const saved = { ctx, vw, vh, z };
    ctx = stageCtx; vw = W; vh = H; cam.z = Z; pin = { z: Z, tx: ftx, ty: fty };
    try { draw(); } finally { ctx = saved.ctx; vw = saved.vw; vh = saved.vh; cam.z = saved.z; pin = null; }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'medium';
    ctx.drawImage(stage, 0, 0, W, H, ox, oy, W * s, H * s);
    ctx.imageSmoothingEnabled = false;
    if (!noBubbles) placeHoverLabel();                       // by the real camera, now it is back
  }
  function draw() {
    const { z, tx, ty } = pin || xf();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = worldColor('haze');
    ctx.fillRect(0, 0, vw, vh);
    ctx.setTransform(z, 0, 0, z, tx, ty);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(worldCanvas, WX0, WY0, worldCanvas.width / worldCanvas.k, worldCanvas.height / worldCanvas.k);
    const lay = displayLayout();
    const slots = mode.name === 'place' || mode.name === 'move';
    const T = mode.target;
    const moving = typeof Traffic !== 'undefined' && Traffic.active();
    const lamps = typeof Lamps !== 'undefined';                   // a lamp by each building with a finished milestone, and its light
    if (lamps) { Lamps.place(lay, p => clean || matchesFilter(p)); Lamps.drawGround(ctx); }
    if (moving) { Airship.drawGround(ctx); Traffic.drawGround(ctx); }
    const junk = typeof Garbage !== 'undefined';                   // garbage lies flat: with the ground, or on its plot
    if (junk) { Garbage.prepare(clean ? null : { x0: cam.x - vw / (2 * z), x1: cam.x + vw / (2 * z), y0: cam.y - vh / (2 * z), y1: cam.y + vh / (2 * z) }); Garbage.drawGround(ctx); }
    /* What shows: the screen, less what the docked panels cover. A figure past it, by more than its own drawing could
       reach, is neither sorted nor drawn; a plot gets more room, for its rings, its sign and a park's trees. */
    const vx0 = -tx / z, vx1 = (vw - tx) / z, vy0 = -ty / z, vy1 = (vh - ty) / z, open = ctx.canvas === canvas || pin ? cutX : -Infinity;
    const seen = (b, pad = SEEN_PAD) => b.x1 >= vx0 - pad && b.x0 <= vx1 + pad && b.y1 >= vy0 - pad && b.y0 <= vy1 + pad;
    const seenOpen = b => seen(b) && b.x1 >= open - SEEN_PAD;
    const plots = [];
    for (let d = 0; d <= NU + NV - 2; d++) for (let u = 0; u < NU; u++) {
      const v = d - u;
      if (v < 0 || v >= NV) continue;
      const [X, Y] = plotTop(u, v), p = lay.get(u + ',' + v);
      const a0 = MARGIN + u * PITCH, b0 = MARGIN + v * PITCH;
      const box = { x0: X - 64, x1: X + 64, y0: p ? Math.min(blockGeom(p, u, v).top, (signAt(p, u, v) || { y: Infinity }).y) : Y - 30, y1: Y + 66 };
      if (seen(box, PLOT_PAD)) plots.push({ plot: true, u, v, a0, a1: a0 + S, b0, b1: b0 + S, key: a0 + b0 + S, box });
    }
    const party = typeof Celebrate !== 'undefined';               // a street party's lights, sorted with the figures
    const haunt = typeof Ghosts !== 'undefined';               // ghost tasks creeping round their blocks, sorted with the figures
    const items = (moving ? Traffic.items(seenOpen) : []).concat(propItems(), junk ? Garbage.items() : [], party ? Celebrate.items() : [], haunt ? Ghosts.items() : [], lamps ? Lamps.items() : [],
      typeof Cafe !== 'undefined' ? Cafe.items(lay, moving) : []).filter(it => !it.box || seen(it.box));   // who sits at the cafe, and its tables in front of them
    drawn = { plots: plots.length, items: items.length };
    for (const it of items.length ? depthSort(plots, items) : plots) {
      if (it.plot) { drawPlot(it.u, it.v, lay, slots, T); if (junk) Garbage.drawOnPlot(ctx, it.u, it.v); } else it.draw(ctx);
    }
    if (moving) Traffic.drawAir(ctx);
    if (party) Celebrate.drawAir(ctx, id => {                      // a tick's particles, round the building's middle
      for (const [k, q] of lay) if (q.id === id) { const [u, v] = k.split(',').map(Number); return blockGeom(q, u, v); }
      return null;
    });
    Lanterns.drawAir(ctx);                                      // a lantern over its building for each task finished today
    if (typeof Rocket !== 'undefined') Rocket.drawAir(ctx);        // a push's rocket, with the traffic on or off
    if (moving) Airship.drawAir();                              // Claude's airship over it all, under the bubbles (1.0.18)
    if (!noBubbles) { drawUrgency(); if (!pin) { placeHoverLabel(); if (typeof Locals !== 'undefined') Locals.place(); } }   // and what a leader says or thinks, over its head
  }

  /* One plot: its park or its building, with its ring. */
  function drawPlot(u, v, lay, slots, T) {
    const [X, Y] = plotTop(u, v);
    const p = lay.get(u + ',' + v);
    const isTarget = slots && T && T.u === u && T.v === v;
    if (!p) {
      drawLot(u, v);
      if (editing && editHover && editHover.u === u && editHover.v === v && !clean) { drawRing(rings.free, X, Y); drawRing(rings.freeRing, X, Y); }
      if (!slots) return;
      if (isTarget && mode.name === 'place') {
        drawRing(rings.target, X, Y); drawRing(rings.targetRing, X, Y);
        const c = composed(ghost);
        ctx.globalAlpha = 0.42; drawFlat(c, X + c.ox, Y + c.oy); ctx.globalAlpha = 1;
      } else { drawRing(rings.free, X, Y); drawRing(rings.freeRing, X, Y); }
      return;
    }
    const carried = mode.name === 'move' && p.id === mode.id;
    if (clean) { /* postcard: no selection marks */ }
    else if (carried) { drawRing(rings.target, X, Y); drawRing(rings.targetRing, X, Y); }
    else if (p.id === App.selectedId && mode.name !== 'move') { if (ArtMore.more()) drawRing(ArtMore.rings().sel, X, Y); else { drawRing(rings.selHi, X, Y); drawRing(rings.sel, X, Y); } }
    else if ((p.id === hoverId || p.id === lightId) && !slots) drawRing(ArtMore.more() ? ArtMore.rings().hover : rings.hover, X, Y);
    const lift = carried ? 6 : 0;
    if (planting && planting.id === p.id && !clean) {
      const e = easeOut(clamp((performance.now() - planting.t0) / planting.dur, 0, 1));
      const c = composed(p);
      ctx.globalAlpha = 0.42 + 0.58 * e; drawFlat(c, X + c.ox, Y + c.oy - Math.round((1 - e) * 7)); drawSign(p, u, v, Math.round((1 - e) * 7)); ctx.globalAlpha = 1;
    } else if (clean || matchesFilter(p)) { drawBlock(blockGeom(p, u, v, lift)); drawSign(p, u, v, lift); }
    else {
      const c = composed(p);
      ctx.globalAlpha = 0.3; drawFlat(c, X + c.ox, Y + c.oy - lift); drawSign(p, u, v, lift); ctx.globalAlpha = 1;
    }

  }
  /* Back to front: a figure is drawn after a plot when it is past that plot along either axis, or inside it;
     figures among themselves by depth. Only things that overlap on screen get an order. The same order as before
     1.2.0, found more cheaply (B1, "The small ones together"): until then every two were compared, and the next to draw
     was looked for among them all; now they are walked by their left edge, so only those that overlap sideways meet,
     and the next is the top of a heap. */
  function depthSort(plots, sprites) {
    const all = plots.concat(sprites), n = all.length;
    const after = Array.from({ length: n }, () => []), indeg = new Array(n).fill(0);
    const edge = (x, y) => { after[x].push(y); indeg[y]++; };
    const pair = (x, y) => {                                     // x before y in the list, their boxes overlapping
      const A = all[x], B = all[y];
      if (A.plot && B.plot) { if (A.key !== B.key) A.key < B.key ? edge(x, y) : edge(y, x); return; }
      if (A.plot || B.plot) {
        const [pi, si] = A.plot ? [x, y] : [y, x], P = all[pi], f = all[si];
        const inside = f.i >= P.a0 && f.i <= P.a1 && f.j >= P.b0 && f.j <= P.b1;
        (inside || P.a1 <= f.i || P.b1 <= f.j) ? edge(pi, si) : edge(si, pi);
        return;
      }
      A.key <= B.key ? edge(x, y) : edge(y, x);
    };
    const byLeft = all.map((_, k) => k).sort((a, b) => all[a].box.x0 - all[b].box.x0 || a - b);
    let open = [];
    for (const y of byLeft) {
      const B = all[y].box;
      let m = 0;
      for (let q = 0; q < open.length; q++) {
        const x = open[q], A = all[x].box;
        if (A.x1 <= B.x0) continue;                              // ended left of here: it meets nobody further on
        open[m++] = x;
        if (A.x0 < B.x1 && A.y0 < B.y1 && B.y0 < A.y1) x < y ? pair(x, y) : pair(y, x);
      }
      open.length = m; open.push(y);
    }
    /* the next to draw: of those with nothing left before them, the least deep, the earlier in the list on a tie */
    const heap = [], less = (a, b) => all[a].key < all[b].key || (all[a].key === all[b].key && a < b);
    const push = v => { let k = heap.push(v) - 1; while (k > 0) { const up = (k - 1) >> 1; if (!less(heap[k], heap[up])) break; [heap[k], heap[up]] = [heap[up], heap[k]]; k = up; } };
    const pop = () => {
      const top = heap[0], last = heap.pop();
      if (heap.length) {
        heap[0] = last;
        for (let k = 0; ;) { const l = 2 * k + 1, r = l + 1; let m = k; if (l < heap.length && less(heap[l], heap[m])) m = l; if (r < heap.length && less(heap[r], heap[m])) m = r; if (m === k) break; [heap[k], heap[m]] = [heap[m], heap[k]]; k = m; }
      }
      return top;
    };
    for (let x = 0; x < n; x++) if (indeg[x] === 0) push(x);
    const out = [], done = new Array(n).fill(false);
    while (out.length < n) {
      let best = -1;
      while (heap.length && best < 0) { const x = pop(); if (!done[x]) best = x; }
      if (best < 0) for (let x = 0; x < n; x++) if (!done[x] && (best < 0 || all[x].key < all[best].key)) best = x;   // never expected: fall back to depth
      done[best] = true; out.push(all[best]);
      for (const y of after[best]) if (--indeg[y] === 0 && !done[y]) push(y);
    }
    return out;
  }

  /* A menu that opens upward from a button at the bottom of the map: every option, the current one ticked.
     Arrow keys move, Enter picks, Esc or a click outside closes. Clicking the button again closes it too. */
  let openDrop = null;
  /* A drop-up: the options as the same buttons as the map's bar, stacked above the one clicked. Each option
     has its own icon, so the bar's button wears the chosen one. Arrow keys move, Esc or a click outside closes. */
  function dropUp(btn, options, current, onPick) {
    if (openDrop) { const was = openDrop.btn; closeDrop(); if (was === btn) return; }
    const host = btn.closest('.map-tools') || document.body;
    const menu = h('div', { class: 'dropup', role: 'group', 'aria-label': btn.title || 'Options' },
      options.map(o => h('button', { class: 'btn dropup-btn', type: 'button', 'data-value': o.value, title: o.hint || o.label, 'aria-pressed': String(o.value === current),
        onclick: () => { closeDrop(); onPick(o.value); btn.focus(); } },
        h('span', { 'aria-hidden': 'true', html: iconSvg(o.icon, 14) }), h('span', null, o.label))));
    host.appendChild(menu);
    menu.style.left = btn.offsetLeft + 'px';
    menu.style.minWidth = btn.offsetWidth + 'px';
    btn.setAttribute('aria-expanded', 'true');
    const items = [...menu.querySelectorAll('.dropup-btn')];
    (items.find(i => i.getAttribute('aria-pressed') === 'true') || items[0]).focus();
    const onKey = e => {
      const k = items.indexOf(document.activeElement);
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); closeDrop(); btn.focus(); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); items[(k + 1) % items.length].focus(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); items[(k - 1 + items.length) % items.length].focus(); }
    };
    const onDown = e => { if (!menu.contains(e.target) && !btn.contains(e.target)) closeDrop(); };
    menu.addEventListener('keydown', onKey);
    setTimeout(() => document.addEventListener('pointerdown', onDown, true), 0);
    openDrop = { menu, btn, onDown };
  }
  function closeDrop() {
    if (!openDrop) return;
    document.removeEventListener('pointerdown', openDrop.onDown, true);
    openDrop.btn.setAttribute('aria-expanded', 'false');
    openDrop.menu.remove(); openDrop = null;
  }

  /* ---------- urgency bubbles: drawn over everything, in their own colors by day and by night ---------- */
  const BUB_KEY = 'nullovation-city:bubbles';
  let bubbleMode = (() => { try { const v = localStorage.getItem(BUB_KEY); return ['all', 'red', 'tasks', 'claude', 'none'].includes(v) ? v : 'all'; } catch (e) { return 'all'; } })();
  /* The Claude view (1.0.18, Claude Usage, Round 1, A1) while the city knows Claude's usage; else red and yellow. */
  const bubblesNow = () => (bubbleMode === 'claude' && !Usage.has() ? 'all' : bubbleMode);
  let noBubbles = false, lastBobKey = '', lastBobCheck = 0;
  const BUB = {
    red: { edge: '#5A1030', fill: '#E0356F', hi: '#FF7FA6', ink: '#FFFFFF' },
    yellow: { edge: '#6A4A08', fill: '#FFD23F', hi: '#FFF0A0', ink: '#3A2A06' },
    grey: { edge: '#7A7394', fill: '#F4F1F8', hi: '#FFFFFF', ink: '#2B2542' },        // the tasks view: near white
    cafe: { edge: '#5B3320', fill: '#FFE7C2', hi: '#FFF8E8', ink: '#6B3A1E' },        // a break at the cafe: a cup, coffee on cream
    claude: { edge: '#5C2416', fill: '#D9775A', hi: '#F5B39A', ink: '#FFF6EE' },      // Claude Code working
    ask: { edge: '#5C2416', fill: '#FFF1E4', hi: '#FFFFFF', ink: '#C24A2A' },         // Claude Code waiting for you: Claude's colors the other way round (Claude at Work, B1)
    done: { edge: '#0F4D3C', fill: '#3CC795', hi: '#A4F0D2', ink: '#FFFFFF' },        // Claude Code finished: your turn
    failed: { edge: '#3E3656', fill: '#9C93B8', hi: '#D6D0E6', ink: '#FFFFFF' },      // Claude Code stopped on an error
    star: { edge: '#2E1A5C', fill: '#6E46C9', hi: '#A98BEE', ink: '#FFD23F' },        // the city's starred task: a gold star on purple (Star and What is next, A1)
    sleep: { edge: '#1C2A66', fill: '#6A82DC', hi: '#A8B8F4', ink: '#FFFFFF' },       // a building asleep: white Zs on periwinkle (Building Sleep, Round 1)
  };
  const STAR = ['0001000', '0011100', '1111111', '0111110', '0011100', '0110110', '0100010'];
  /* Hovering a building (Tasks, Round 2, M1 to M3): after a short rest, its open tasks as a white bubble, and the
     next task in one line under the bubbles. It shows in any Bubbles choice, No bubbles too, since you asked for it;
     never in the postcard, on the selected building, or while planting, moving or in Edit City. */
  const HOVER_MS = 250, HOVER_CHARS = 40;
  let hoverShow = null, hoverTimer = 0, hoverGeo = null;
  function hoverAllowed(id) {
    return !!id && id === hoverShow && !editing && mode.name === 'idle' && id !== App.selectedId && !(typeof Wheel !== 'undefined' && Wheel.isOpen());
  }
  function armHover(id) {
    clearTimeout(hoverTimer); hoverTimer = 0;
    if (hoverShow) { hoverShow = null; hideHoverLabel(); invalidate(); }
    if (id) hoverTimer = setTimeout(() => { hoverTimer = 0; hoverShow = id; invalidate(); }, HOVER_MS);
  }
  function hideHoverLabel() { const el = $('#hoverTask'); if (el) el.hidden = true; }
  /* The label sits under the building's bubbles, centred on them; it follows the camera as the map is drawn. */
  function placeHoverLabel() {
    const el = $('#hoverTask'); if (!el) return;
    const p = hoverAllowed(hoverShow) ? getProject(hoverShow) : null;
    const t = p ? nextTask(p) : null;
    if (!t || !hoverGeo || hoverGeo.id !== p.id) { el.hidden = true; return; }
    const text = t.text.length > HOVER_CHARS ? t.text.slice(0, HOVER_CHARS - 1).trimEnd() + '…' : t.text;
    const mark = isStarred(p, t) ? 'star' : isPinned(p, t) ? 'pin' : '';
    const hat = hatOf(t);                                                      // its wizard round's hat (0.1.55, X1), or Needs a round's (0.3.25)
    const mock = needsMock(t), key = mark + '|' + hat + '|' + mock + '|' + (t.shift || '') + '|' + text;
    if (el.dataset.key !== key) {
      el.dataset.key = key;
      el.replaceChildren(...[mark ? iconEl(mark, 12) : null, hat ? hatSpan(hat, 12) : null, mock ? mockSpan(12) : null, shiftTag(t), h('span', { dir: 'auto' }, text)].filter(Boolean));   // its shift's small mark (Shifts UX)
      el.title = t.text;
    }
    el.dataset.id = p.id;
    el.hidden = false;
    const [cx, cy] = worldToCss(hoverGeo.x, hoverGeo.y);
    const W = wrap.clientWidth, Hh = wrap.clientHeight, w = el.offsetWidth, hh = el.offsetHeight;
    el.style.transform = `translate(${Math.round(clamp(cx - w / 2, 4, Math.max(4, W - w - 4)))}px, ${Math.round(clamp(cy + 4, 4, Math.max(4, Hh - hh - 4)))}px)`;
  }
  const GLYPH = {
    '0': ['111', '101', '101', '101', '111'], '1': ['010', '110', '010', '010', '111'], '2': ['111', '001', '111', '100', '111'],
    '3': ['111', '001', '111', '001', '111'], '4': ['101', '101', '111', '001', '001'], '5': ['111', '100', '111', '001', '111'],
    '6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '010', '010', '010'], '8': ['111', '101', '111', '101', '111'],
    '9': ['111', '101', '111', '001', '111'], '!': ['1', '1', '1', '0', '1'], '?': ['111', '001', '011', '000', '010'],
    '%': ['101', '001', '010', '100', '101'], '<': ['001', '010', '100', '010', '001'],   // a building's part of Claude's week (1.0.18)
  };
  /* Claude's spark, turning between two frames while it works; a tick when it has finished; a cross when it stopped. */
  const SPARK = [['0001000', '0101010', '0011100', '1111111', '0011100', '0101010', '0001000'],
    ['1000001', '0101010', '0011100', '0111110', '0011100', '0101010', '1000001']];
  const TICK = ['00001', '00011', '10110', '11100', '01000'], CROSS = ['10001', '01010', '00100', '01010', '10001'];
  /* A building asleep (Building Sleep, Round 1): a small z, then a big Z rising beside it, in turn; both on Still. */
  const ZZZ = [['0000000000', '0000000000', '0000000000', '1111000000', '0010000000', '0100000000', '1111000000'],
    ['0000011111', '0000000010', '0000000100', '1111001000', '0010011111', '0100000000', '1111000000']];
  const idHash = id => { let x = 0; for (const c of id) x = (x * 31 + c.charCodeAt(0)) | 0; return Math.abs(x); };
  /* A building's bubbles: just above its top, bobbing a pixel, slowly, out of step with its neighbours. The urgency
     bubble (or the open tasks), then Claude Code's beside it, all of them centred over the building.
     Claude Code's are one for each thing that is true there (1.0.19, Claude at Work, Round 1, B1: "A bubble for each"):
     the spark, turning, while it works; a ? while something waits for you; a tick once one is handed back; a cross
     once one stopped on an error, each with its number from two up. Until 1.0.18 the most pressing of them had the one
     bubble, so a question held the spark still while two others worked, and a finish beside them showed nowhere. */
  function bubblesFor(p, u, v, wall, t) {
    const out = [], bubbleMode = bubblesNow();
    if (p.special) { /* no project: only its own marks, below */ }
    else if (bubbleMode === 'tasks') {                              // every project: how many tasks are still open
      const count = openTasks(p).length;
      out.push({ kind: 'urgency', color: 'grey', count, text: String(Math.min(count, 99)) });
    } else if (bubbleMode === 'claude') {                           // each building's part of Claude's week
      const text = Usage.bubble(p);
      if (text) out.push({ kind: 'urgency', color: 'claude', count: text, text });
    } else if (bubbleMode !== 'none') {
      const urg = urgencyOf(p, wall);
      if (urg.color && !(bubbleMode === 'red' && urg.color !== 'red')) out.push({ kind: 'urgency', color: urg.color, count: urg.count, text: urg.count <= 1 ? '!' : String(Math.min(urg.count, 99)) });
    }
    if (bubbleMode !== 'none' && asleep(p, wall)) {
      const frame = calm() ? 1 : Math.floor(t / 900) % 2;
      out.push({ kind: 'sleep', color: 'sleep', count: 0, icon: ZZZ[frame], text: '', frame });
    }
    if (bubbleMode !== 'none' && openTaskById(p, p.star)) out.push({ kind: 'star', color: 'star', count: 0, icon: STAR, text: '' });
    if (bubbleMode !== 'none' && typeof ClaudeWork !== 'undefined') {
      const n = ClaudeWork.mapStatus(p), frame = calm() ? 0 : Math.floor(t / 320) % 2;
      const add = (state, color, icon, text = '', frame = 0) => { if (n[state]) out.push({ kind: 'claude', state, color, count: n[state], icon, text: text + (n[state] > 1 ? Math.min(n[state], 9) : ''), frame }); };
      add('working', 'claude', SPARK[frame], '', frame);
      add('waiting', 'ask', null, '?');
      add('done', 'done', TICK);
      add('failed', 'failed', CROSS);
    }
    if (p.special && bubbleMode !== 'none' && typeof Cafe !== 'undefined') out.push(...Cafe.marks(t));   // a break at the cafe, or Claude writing one
    const hov = !p.special && hoverAllowed(p.id);
    if (!out.length && !hov) return out;
    const g = blockGeom(p, u, v), hh = 11, k = idHash(p.id);
    const bob = calm() ? 0 : (ArtMore.more() ? v => Math.round(v * 2) / 2 : Math.round)(   // in half map pixels with the new art
      Math.sin(t / (1500 + (k % 420)) + (k % 628) / 100));
    const size = b => {
      b.tw = b.text ? [...b.text].reduce((w, ch) => w + GLYPH[ch][0].length, 0) + b.text.length - 1 : 0;
      const iw = b.icon ? b.icon[0].length : 0;
      b.w = Math.max(9, iw + (iw && b.tw ? 1 : 0) + b.tw + 6);
    };
    out.forEach(size);
    const y = Math.round(g.top) - 6 - hh;
    let x = Math.round(g.X - (out.reduce((a, b) => a + b.w, 0) + 2 * (out.length - 1)) / 2);
    for (const b of out) { Object.assign(b, { p, x, y: y + bob, h: hh, bob }); x += b.w + 2; }
    if (hov) {
      /* The hover's white count joins on the left, so the bubbles already there stay where they are; the Tasks view
         already shows the count, so there only the label is added. */
      if (bubbleMode !== 'tasks') {
        const count = openTasks(p).length;
        const hb = { kind: 'hover', color: 'grey', count, text: String(Math.min(count, 99)) };
        size(hb);
        Object.assign(hb, { p, x: out.length ? out[0].x - 2 - hb.w : Math.round(g.X - hb.w / 2), y: y + bob, h: hh, bob });
        out.unshift(hb);
      }
      const x0 = out[0].x, x1 = out[out.length - 1].x + out[out.length - 1].w;
      hoverGeo = { id: p.id, x: (x0 + x1) / 2, y: y + hh + 2 };
    }
    return out;
  }
  function eachBubble(fn) {
    const wall = Date.now(), t = performance.now();
    for (const [key, p] of displayLayout().entries()) {
      if (!matchesFilter(p)) continue;                       // a building a search leaves out shows none (F2.2)
      const [u, v] = key.split(',').map(Number);
      for (const b of bubblesFor(p, u, v, wall, t)) if (fn(b) === true) return b;
    }
    return null;
  }
  function drawUrgency() { ctx.imageSmoothingEnabled = false; eachBubble(drawBubble); }
  function drawBubble(b) {
    if (ArtMore.more()) { ArtMore.drawBubble(ctx, b, BUB[b.color]); return; }   // rounder and lit, a finer number (0.3.28)
    const c = BUB[b.color], { x, y, w } = b, hh = b.h, tx = x + Math.floor(w / 2);
    ctx.fillStyle = c.edge;
    ctx.fillRect(x + 1, y, w - 2, hh); ctx.fillRect(x, y + 1, w, hh - 2);      // the outline, corners rounded off
    ctx.fillRect(tx - 2, y + hh, 4, 1); ctx.fillRect(tx - 1, y + hh + 1, 2, 1); // the tail
    ctx.fillStyle = c.fill;
    ctx.fillRect(x + 1, y + 1, w - 2, hh - 2);
    ctx.fillRect(tx - 1, y + hh - 1, 2, 2);
    ctx.fillStyle = c.hi;
    ctx.fillRect(x + 2, y + 1, w - 4, 1);
    ctx.fillStyle = c.ink;
    const iw = b.icon ? b.icon[0].length : 0;
    let cx = x + Math.floor((w - (iw + (iw && b.tw ? 1 : 0) + b.tw)) / 2);
    if (b.icon) {
      const iy = y + Math.floor((hh - b.icon.length) / 2);
      for (let r = 0; r < b.icon.length; r++) for (let q = 0; q < iw; q++) if (b.icon[r][q] === '1') ctx.fillRect(cx + q, iy + r, 1, 1);
      cx += iw + 1;
    }
    for (const ch of b.text) {
      const gl = GLYPH[ch];
      for (let r = 0; r < 5; r++) for (let q = 0; q < gl[r].length; q++) if (gl[r][q] === '1') ctx.fillRect(cx + q, y + 3 + r, 1, 1);
      cx += gl[0].length + 1;
    }
  }
  /* A cheap signature of every visible bubble, so the map redraws only when one bobs or changes. */
  function bubbleKey() {
    let key = '';
    eachBubble(b => { key += b.p.id + b.color + b.count + b.bob + (b.frame || 0) + b.text + ';'; });
    return key;
  }
  function setBubbleMode(mode) {
    bubbleMode = mode;
    try { localStorage.setItem(BUB_KEY, mode); } catch (e) { /* the choice lasts for this visit */ }
    invalidate();
  }

  /* ---------- frame loop ---------- */
  /* The loop wakes only when something is due (0.2.14). What follows your hand or glides (the arrow keys, a glide, a
     zoom, a building being planted, a tick's particles, a garbage truck) asks for the screen's next frame, as before.
     What only keeps its own pace (the street, a building's next frame, a bubble's bob, a gust) says how long until it
     is due, on the city's beat (BEAT_MS), and the loop sleeps until then, where it woke with every frame of the screen,
     60 to 144 times a second, to find nothing to do in most of them. Anything that changes the map still draws on the
     next frame. */
  let wakeT = 0;
  /* The map at rest with nobody at the PC (Idle, in 30-pixel.js): what keeps its own pace is not stepped and asks for no
     wake, so everyone stays where they stood; the loop looks once a second whether a bubble changed, and anything that
     changes the map still draws it. An exchange being said at the cafe plays to its end first. */
  const resting = () => Idle.resting() && !(typeof Cafe !== 'undefined' && Cafe.live());
  const calm = () => Motion.still() || resting();              // a bubble neither bobs nor blinks
  const REST_LOOK = 1000;
  const onBeat = at => Math.ceil(at / BEAT_MS - 1e-6) * BEAT_MS;   // the first beat at or after a time
  function kick() {
    if (raf) return;
    if (wakeT) { clearTimeout(wakeT); wakeT = 0; }
    raf = requestAnimationFrame(frame);
  }
  const WAKE_EARLY = 2;                                      // the timer ends this much before, so the frame is the screen's first one once it is due
  function wakeIn(ms) {
    if (raf) return;
    if (ms <= WAKE_EARLY) { kick(); return; }
    clearTimeout(wakeT);
    wakeT = setTimeout(() => { wakeT = 0; kick(); }, ms - WAKE_EARLY);
  }
  let changes = 0;                                            // how often something changed the map, for what is kept between two changes (the lamps' count)
  function invalidate() { changes++; dirty = true; kick(); }
  function frame(t) {
    raf = 0;
    const dt = lastT ? Math.min(50, t - lastT) : 16;
    lastT = t;
    let more = false, wait = Infinity;                     // more: the screen's next frame; wait: ms until something is due
    const due = ms => { if (ms < wait) wait = ms; };
    if (keys.size) {
      const dx = (keys.has('r') ? 1 : 0) - (keys.has('l') ? 1 : 0);
      const dy = (keys.has('d') ? 1 : 0) - (keys.has('u') ? 1 : 0);
      if (dx || dy) {
        const len = Math.hypot(dx, dy), sp = ((720 * dpr) / cam.z) * (dt / 1000);
        cam.x += (dx / len) * sp; cam.y += (dy / len) * sp;
        clampCam(); dirty = true; saveUiSoon();
      }
      more = true;
    }
    if (anim.glide) {
      const a = anim.glide, k = clamp((t - a.t0) / a.dur, 0, 1), e = easeOut(k);
      cam.x = lerp(a.fx, a.tx, e); cam.y = lerp(a.fy, a.ty, e);
      clampCam(); dirty = true;
      if (k >= 1) { anim.glide = null; saveUiSoon(); } else more = true;
    }
    if (anim.fly) {                                           // to a building, closer and across at once
      const a = anim.fly, k = clamp((t - a.t0) / a.dur, 0, 1), e = easeOut(k);
      cam.z = lerp(a.fz, a.tz, e); cam.x = lerp(a.fx, a.tx, e); cam.y = lerp(a.fy, a.ty, e);
      clampCam(); updateZoomLabel(); dirty = true;
      if (k >= 1) { anim.fly = null; cam.z = a.tz; saveUiSoon(); } else more = true;
    }
    if (anim.zoom) {
      const a = anim.zoom, k = clamp((t - a.t0) / a.dur, 0, 1);
      zoomAt(a.ax, a.ay, lerp(a.from, a.to, easeOut(k)));
      if (k >= 1) anim.zoom = null; else more = true;
      dirty = true;
    }
    const still = Motion.still(), rest = resting(), held = still || rest;
    Motion.hold(rest);                                       // the page's own moving parts hold with the map
    if (t - lastBobCheck > 90) {
      lastBobCheck = t;
      const key = bubbleKey();
      if (key !== lastBobKey) { lastBobKey = key; dirty = true; }
    }
    if (rest) due(REST_LOOK); else if (lastBobKey && !still) due(onBeat(lastBobCheck + 90) - t);
    if (!rest && typeof Traffic !== 'undefined' && Traffic.active()) { if (Traffic.step(t)) dirty = true; due(Traffic.nextIn(t)); }
    if (!rest && Airship.on()) { if (Airship.step(t)) dirty = true; due(Airship.nextIn(t)); }
    if (!rest && typeof Garbage !== 'undefined') { if (Garbage.step(t)) dirty = true; if (Garbage.busy() && !still) due(Garbage.nextIn(t)); }
    if (typeof Celebrate !== 'undefined') { if (Celebrate.step(t)) { dirty = true; more = true; } else if (Celebrate.waiting() && !held) due(250); }   // an attack's party waits for its building too
    if (typeof Rocket !== 'undefined') { if (Rocket.step(t)) { dirty = true; more = true; } else if (Rocket.waiting() && !held) due(250); }   // a waiting one looks for its building
    if (typeof Lamps !== 'undefined' && Lamps.step(t)) { dirty = true; more = true; }   // a lamp just come on
    if (!rest && typeof Ghosts !== 'undefined') { if (Ghosts.step(t)) dirty = true; if (Ghosts.busy()) due(Ghosts.nextIn(t)); }
    if (!rest) { const hx = vw / (2 * cam.z), hy = vh / (2 * cam.z);
      if (Lanterns.moving(cam.x - hx, cam.x + hx, cam.y - hy, cam.y + hy)) { if (Lanterns.step(t)) dirty = true; due(Lanterns.nextIn(t)); } }
    if (planting) {
      dirty = true; more = true;
      if (t - planting.t0 >= planting.dur) { const done = planting.then; planting = null; if (done) setTimeout(done, 0); }
    }
    /* The buildings and parks that move: only those in view ask for a drawing when their next frame comes (0.2.14);
       until then every animated one did, wherever the camera was. One coming into view is drawn by the camera's move. */
    playing = 0;
    if (!held) {
      const hx = vw / (2 * cam.z), hy = vh / (2 * cam.z), lay = displayLayout();
      let chase = false;                                   // a marquee sign in view: its bulbs step on the beat
      for (let u = 0; u < NU; u++) for (let v = 0; v < NV; v++) {
        const p = lay.get(u + ',' + v), a = p ? artFor(p).art : lotScene(u, v);
        if (!chase && p && typeof Marquee !== 'undefined' && Marquee.on(p)) {
          const [X, Y] = plotTop(u, v);
          chase = !(X + 64 < cam.x - hx || X - 64 > cam.x + hx || Y + 72 < cam.y - hy || Y - 150 > cam.y + hy);
        }
        if (!a || !a.animated) continue;
        const [X, Y] = plotTop(u, v);
        if (X + 64 < cam.x - hx || X - 64 > cam.x + hx || Y + 66 < cam.y - hy || Y + 56 - a.h * (PLOT.W / a.w) > cam.y + hy) continue;
        playing++;
        const key = p ? p.id : 'lot:' + u + ',' + v, i = Art.indexAt(a, t);
        if (animIdx.get(key) !== i) { animIdx.set(key, i); dirty = true; }
        due(onBeat(t + Art.nextIn(a, t)) - t);
      }
      if (chase) {
        const i = Marquee.frameAt(t);
        if (i !== signStep) { signStep = i; dirty = true; }
        due(onBeat(t + Marquee.nextIn(t)) - t);
      }
    }
    if (dirty && Motion.saver() && t - lastPaint < 32) due(32 - (t - lastPaint));   // Saver: drawn once 32 ms have passed
    else if (dirty) { paint(); dirty = false; lastPaint = t; paints++; Bubble.position(); if (editing) placeArrows(); }
    frames++;
    if (more) kick(); else if (wait < Infinity) wakeIn(wait); else lastT = 0;
  }
  const SEEN_PAD = 16, PLOT_PAD = 80;                        // how far past the screen a figure, and a plot, is still drawn
  let drawn = { plots: 0, items: 0 };                        // what the last drawing held, for the tests
  let frames = 0, playing = 0, signStep = -1;                             // how often the loop woke, for the tests; the bulbs' last step
  let lastPaint = 0, paints = 0;

  /* ---------- camera ---------- */
  function updateZoomLabel() {
    /* the screen pixels a building pixel takes, so every step reads as a whole number on every screen: a phone since
       0.1.75 (S2), where points read 0.7x on opening, and a computer since 0.1.89, where a screen at 110% read 0.9x,
       1.8x, 2.7x and 3.6x. Only a zoom on its way between two steps shows a tenth. */
    const v = Math.round(cam.z * 10) / 10;
    $('#zoomLevel').textContent = (Number.isInteger(v) ? v : v.toFixed(1)) + 'x';
    /* at its end a zoom button greys out, as a press there does nothing (UX inspection, F11.19) */
    const L = zoomLevels(), to = anim.zoom ? anim.zoom.to : cam.z;
    $('#zoomIn').disabled = to >= L[L.length - 1] - 1e-6; $('#zoomOut').disabled = to <= L[0] + 1e-6;
  }
  function zoomAt(cssX, cssY, z) {
    z = clamp(z, zMin(), zMax());
    const px = cssX * dpr, py = cssY * dpr;
    const wx = (px - vw / 2) / cam.z + cam.x, wy = (py - vh / 2) / cam.z + cam.y;
    cam.z = z;
    cam.x = wx - (px - vw / 2) / z; cam.y = wy - (py - vh / 2) / z;
    clampCam(); invalidate(); updateZoomLabel(); saveUiSoon();
  }
  function scheduleSettle() { clearTimeout(settleTimer); settleTimer = setTimeout(settle, 170); }
  /* After scrolling stops, ease onto the nearest whole-number zoom, where pixels are sharp. */
  function settle() {
    if (gesture && gesture.type === 'pinch') return;
    const target = snapZ(cam.z);
    const [ax, ay] = lastAnchor || [vw / dpr / 2, vh / dpr / 2];
    if (Math.abs(target - cam.z) < 0.001) { cam.z = target; invalidate(); updateZoomLabel(); return; }
    if (reducedMotion()) { zoomAt(ax, ay, target); return; }
    anim.zoom = { from: cam.z, to: target, t0: performance.now(), dur: 200, ax, ay };
    kick();
  }
  /* Whole even steps keep the 256 px buildings pixel-exact; 3x is added too, drawn sharp by drawArt. */
  function zoomLevels() {
    const L = [1];
    for (let z = 2; z <= zMax(); z += 2) L.push(z);
    const three = Math.round(3 * dpr);
    if (!L.includes(three) && three <= zMax()) L.push(three);
    return L.sort((a, b) => a - b);
  }
  function snapZ(z) {
    const L = zoomLevels();
    return L.reduce((best, x) => Math.abs(x - z) < Math.abs(best - z) ? x : best, L[0]);
  }
  function zoomStep(dir) {
    const cur = snapZ(anim.zoom ? anim.zoom.to : cam.z), L = zoomLevels();
    const target = L[clamp(L.indexOf(cur) + dir, 0, L.length - 1)];
    const ax = vw / dpr / 2, ay = vh / dpr / 2;
    if (reducedMotion()) { zoomAt(ax, ay, target); return; }
    anim.zoom = { from: cam.z, to: target, t0: performance.now(), dur: 200, ax, ay };
    kick();
  }
  function cancelGlide() { anim.glide = null; anim.fly = null; }
  /* Glides so the building sits in the open part of the map, right of a panel that covers leftCss pixels. */
  function glideBeside(id, leftCss) {
    const p = getBuilding(id); if (!p || !p.plot) return;
    const g = blockGeom(p, p.plot.u, p.plot.v);
    const Wc = vw / dpr, off = Math.min(leftCss, Wc * 0.75) / 2;
    const tx = g.X - (off * dpr) / cam.z, ty = (g.top + g.base) / 2;
    if (reducedMotion()) { cam.x = tx; cam.y = ty; clampCam(); invalidate(); return; }
    anim.glide = { fx: cam.x, fy: cam.y, tx, ty, t0: performance.now(), dur: 380 };
    kick();
  }
  /* A spot of the streets to the middle of the map: the parade's Watch it. */
  function glideToTile(i, j) {
    const [tx, ty] = tileToWorld(i, j);
    if (reducedMotion()) { cam.x = tx; cam.y = ty; clampCam(); invalidate(); return; }
    anim.glide = { fx: cam.x, fy: cam.y, tx, ty, t0: performance.now(), dur: 600 };
    kick();
  }
  function glideTo(id) {
    const p = getBuilding(id); if (!p) return;
    const g = blockGeom(p, p.plot.u, p.plot.v);
    const z = cam.z, Hc = vh / dpr;
    const bubbleH = Bubble.height() || 240;
    const blockH = ((g.base - g.top) * z) / dpr;
    const need = blockH + bubbleH + 22 + 58;   // bubble and its tail above, Enter below
    const baseY = need + 32 <= Hc ? (Hc - need) / 2 + bubbleH + 22 + blockH : 16 + bubbleH + 22 + blockH;
    const tx = g.X, ty = g.base - (baseY * dpr - vh / 2) / z;
    if (reducedMotion()) { cam.x = tx; cam.y = ty; clampCam(); invalidate(); return; }
    anim.glide = { fx: cam.x, fy: cam.y, tx, ty, t0: performance.now(), dur: 380 };
    kick();
  }
  /* Glides to a building and zooms in on it, to at least `z` screen pixels a building pixel on a plain screen: the
     cafe's coffee button, close enough to read what the leaders say. */
  function zoomOn(id, z = 4) {
    const p = getBuilding(id); if (!p) return;
    const g = blockGeom(p, p.plot.u, p.plot.v), L = zoomLevels(), want = Math.max(cam.z, L.find(x => x >= z * dpr - 1e-6) || L[L.length - 1]);
    const edge = panelEdge(), off = edge ? Math.min(edge, vw / dpr * 0.75) / 2 : 0;
    const ty = g.base - 46, tx = g.X - (off * dpr) / want;
    cancelGlide(); anim.zoom = null;
    if (reducedMotion()) { cam.z = want; cam.x = tx; cam.y = ty; clampCam(); updateZoomLabel(); invalidate(); saveUiSoon(); return; }
    anim.fly = { fx: cam.x, fy: cam.y, fz: cam.z, tx, ty, tz: want, t0: performance.now(), dur: 520 };
    kick();
  }
  function frameAll() {
    const ps = buildings();
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    if (!ps.length) { minX = WX0; maxX = WX1; minY = WY0; maxY = WY1; }
    for (const p of ps) {
      const [X, Y] = plotTop(p.plot.u, p.plot.v);
      minX = Math.min(minX, X - 72); maxX = Math.max(maxX, X + 72);
      minY = Math.min(minY, Y - 100); maxY = Math.max(maxY, Y + 72);
    }
    const z = Math.floor(Math.min((vw * 0.85) / (maxX - minX), (vh * 0.85) / (maxY - minY)));
    cam.z = snapZ(clamp(z, Math.max(zMin(), Math.round(dpr)), Math.min(zMax(), Math.round(4 * dpr))));
    cam.x = (minX + maxX) / 2; cam.y = (minY + maxY) / 2;
    clampCam(); updateZoomLabel(); invalidate();
  }
  function setCam(c) {
    cam.x = c.x; cam.y = c.y;
    cam.z = snapZ(c.z * dpr);   // the saved zoom, in points, onto this screen's nearest step
    clampCam(); updateZoomLabel(); invalidate();
  }
  const saveUiSoon = debounce(() => Store.saveUi({ cam: { x: cam.x, y: cam.y, z: cam.z / dpr } }), 500);

  function resize() {
    const r = wrap.getBoundingClientRect();
    const nd = window.devicePixelRatio || 1;
    if (nd !== dpr) { const pts = cam.z / dpr; dpr = nd; cam.z = snapZ(pts * nd); anim.zoom = null; }   // the browser's zoom changed: the same size, on a step
    vw = Math.max(1, Math.round(r.width * dpr)); vh = Math.max(1, Math.round(r.height * dpr));
    canvas.width = vw; canvas.height = vh;
    ctx.imageSmoothingEnabled = false;
    updateZoomLabel(); invalidate();
  }

  /* ---------- hit testing ---------- */
  function hitGeom(g, wx, wy) {
    if (g.flip) wx = 2 * g.X - wx;
    const cy = g.Y + 32 - PLOT.RAISE;
    if (Math.abs(wx - g.X) / 64 + Math.abs(wy - cy) / 32 <= 1) return true;
    if (g.kind === 'placeholder') {
      const b = g.b, lx = Math.floor(wx - g.dx), ly = Math.floor(wy - g.dy);
      return lx >= 0 && ly >= 0 && lx < b.CW && ly < b.CH && b.mask[ly * b.CW + lx] === 1;
    }
    const a = g.art, lx = Math.floor((wx - g.dx) / g.s), ly = Math.floor((wy - g.dy) / g.s);
    return lx >= 0 && ly >= 0 && lx < a.w && ly < a.h && a.mask[ly * a.w + lx] === 1;
  }
  function hitSign(p, u, v, wx, wy) {
    const s = signAt(p, u, v);
    if (!s || wx < s.x || wy < s.y || wx >= s.x + s.w || wy >= s.y + s.h) return false;
    const c = s.r.frames[0], lx = Math.floor((wx - s.x) * 2), ly = Math.floor((wy - s.y) * 2);
    try { return c.getContext('2d').getImageData(lx, ly, 1, 1).data[3] > 0; } catch (e) { return true; }
  }
  function hitProject(cx, cy) {
    const [wx, wy] = cssToWorld(cx, cy);
    const onBubble = eachBubble(b => wx >= b.x - 1 && wx <= b.x + b.w + 1 && wy >= b.y - 1 && wy <= b.y + b.h + 3);
    if (onBubble) return onBubble.p;
    const list = [...displayLayout().entries()].map(([k, p]) => { const [u, v] = k.split(',').map(Number); return { p, u, v }; });
    list.sort((a, b) => (b.u + b.v) - (a.u + a.v));
    for (const { p, u, v } of list) if (hitGeom(blockGeom(p, u, v), wx, wy) || hitSign(p, u, v, wx, wy) || Lamps.hit(p, wx, wy)) return p;
    return null;
  }
  /* Forgiving: the gap around a plot still counts as that plot. */
  function plotNear(cx, cy) {
    const [wx, wy] = cssToWorld(cx, cy);
    const [i, j] = worldToTile(wx, wy + PLOT.RAISE);
    const u = Math.round((i - MARGIN - S / 2) / PITCH), v = Math.round((j - MARGIN - S / 2) / PITCH);
    if (u < 0 || v < 0 || u >= NU || v >= NV) return null;
    const ci = MARGIN + u * PITCH + S / 2, cj = MARGIN + v * PITCH + S / 2;
    if (Math.abs(i - ci) > PITCH / 2 + 0.5 || Math.abs(j - cj) > PITCH / 2 + 0.5) return null;
    return { u, v };
  }
  const same = (a, b) => (!a && !b) || (a && b && a.u === b.u && a.v === b.v);

  /* ---------- selection, placing, moving ---------- */
  function select(id, { glide = true } = {}) {
    Wheel.close();                                           // the wheel closes for the status bubble
    if (typeof Ghosts !== 'undefined') Ghosts.closeCard();   // and so does a ghost's card
    if (typeof Locals !== 'undefined') Locals.closeCard();   // and a leader's
    App.selectedId = id; hideTip();
    Bubble.open(id);
    if (glide) { const edge = panelEdge(); if (edge) glideBeside(id, edge); else glideTo(id); }   // with a panel open, into the open strip
    invalidate();
  }
  function deselect() {
    if (!App.selectedId) return false;
    App.selectedId = null; Bubble.close(); invalidate();
    return true;
  }
  async function startPlace(name, generic, special = null) {
    setEditing(false);
    if (!freePlots().length) {
      if (!canResize(1)) {
        if (WORLD.NU < WORLD.MAX_N || WORLD.NV < WORLD.MAX_N) toast('Every plot is taken. Add a line of plots in Edit City, under Settings, then plant it.', 'error');
        else toast('Every plot is taken, and the map is at its largest. Delete a project to free one up.', 'error');
        return false;
      }
      const ok = await Confirm.ask({ title: 'Every plot is taken', body: 'Add a ring of plots around the city? The map grows from ' + WORLD.NU + ' by ' + WORLD.NV + ' to ' + (WORLD.NU + 2) + ' by ' + (WORLD.NV + 2) + ' plots.', confirm: 'Add a ring' });
      if (!ok || !resizeWorld(1)) return false;
    }
    deselect();
    const pendingId = uid('p');
    ghost = { id: '__ghost', art: { has: false, includesPlot: false }, generic: generic || null };
    flat.delete('__ghost');
    mode = { name: 'place', pendingName: name, pendingId, generic: generic || null, special, target: null };
    $('#bannerName').textContent = name;
    $('#banner').hidden = false;
    canvas.classList.add('placing');
    invalidate();
    return true;
  }
  function placeAt(t) {
    const { pendingName, pendingId, generic, special } = mode;
    endPlace();
    if (special) {                                           // a special building: no project, and nothing to step inside
      const b = Cafe.planted(t);
      if (reducedMotion() || !b) return;
      planting = { id: b.id, t0: performance.now(), dur: 450, then: null };
      kick();
      return;
    }
    const p = createProject(pendingName, t, pendingId, generic);
    Menu.refresh();
    const plan = () => { select(p.id, { glide: false }); FullView.open(p.id, { section: 'about' }); };
    if (reducedMotion()) { plan(); return; }
    planting = { id: p.id, t0: performance.now(), dur: 450, then: plan };
    kick();
  }
  /* While planting, from the keyboard (UX inspection, F3.1): an arrow key moves the aim to the nearest free plot that
     way on screen, the first press to the free plot nearest the middle of the view; Enter plants where it aims. The map
     glides to keep the aim in view. */
  function aim(d) {
    const free = freePlots(); if (!free.length) return;
    const pts = free.map(t => { const [X, Y] = plotTop(t.u, t.v), [x, y] = worldToCss(X, Y + 32); return { x, y, t }; });
    const cur = mode.target && pts.find(q => q.t.u === mode.target.u && q.t.v === mode.target.v);
    let best = null;
    if (!mode.target || !d) {
      const mx = vw / dpr / 2, my = vh / dpr / 2;
      for (const q of pts) { const k = (q.x - mx) ** 2 + (q.y - my) ** 2; if (!best || k < best.k) best = { t: q.t, k }; }
    } else {
      const at = cur || (() => { const [X, Y] = plotTop(mode.target.u, mode.target.v), [x, y] = worldToCss(X, Y + 32); return { x, y }; })();
      const q = toward(pts, at, d); best = q && { t: q.t };
    }
    if (!best) return;                                     // nothing further that way
    mode.target = { u: best.t.u, v: best.t.v };
    const [X, Y] = plotTop(best.t.u, best.t.v), [x, y] = worldToCss(X, Y + 32), m = 80;
    if (x < m || x > vw / dpr - m || y < m || y > vh / dpr - m) {
      if (reducedMotion()) { cam.x = X; cam.y = Y + 32; clampCam(); }
      else { anim.glide = { fx: cam.x, fy: cam.y, tx: X, ty: Y + 32, t0: performance.now(), dur: 380 }; kick(); }
    }
    invalidate();
  }
  function endPlace() {
    mode = { name: 'idle' }; ghost = null;
    $('#banner').hidden = true;
    canvas.classList.remove('placing', 'over-building');
    invalidate();
  }
  function beginMove(p, x, y) {
    if (!gesture || gesture.hit !== p || gesture.type !== 'maybe') return;
    gesture.type = 'move';
    const [X, Y] = plotTop(p.plot.u, p.plot.v);
    const [cx, cy] = worldToCss(X, Y + 32);
    mode = { name: 'move', id: p.id, target: { u: p.plot.u, v: p.plot.v }, gx: cx - x, gy: cy - y };
    canvas.classList.add('moving'); hideTip();
    Bubble.position();
    invalidate();
  }
  function finishMove(commit = true) {
    const M = getBuilding(mode.id), T = mode.target;
    mode = { name: 'idle' };
    canvas.classList.remove('moving');
    if (commit && M && T && !(T.u === M.plot.u && T.v === M.plot.v)) {
      const O = projectAt(T.u, T.v);
      if (O) O.plot = { u: M.plot.u, v: M.plot.v };
      M.plot = { u: T.u, v: T.v };
      changed(null, { touch: false });       // moving a building is not work on the project
    }
    invalidate(); Bubble.position();
    if (editing) editUi();
  }
  function cancelMode() {
    if (mode.name === 'place') { endPlace(); return true; }
    if (mode.name === 'move') { if (gesture) { clearTimeout(gesture.hold); gesture = null; } finishMove(false); return true; }
    return false;
  }

  /* ---------- hover label ---------- */
  function showTip(text, x, y) {
    const t = $('#tip');
    t.textContent = text; t.setAttribute('dir', 'auto'); t.hidden = false;
    const W = wrap.clientWidth, Hh = wrap.clientHeight;
    const w = t.offsetWidth, hh = t.offsetHeight;
    t.style.transform = `translate(${Math.round(clamp(x + 14, 8, W - w - 8))}px, ${Math.round(clamp(y + 18, 8, Hh - hh - 8))}px)`;
  }
  function hideTip() { const t = $('#tip'); if (t) t.hidden = true; }
  function hover(x, y) {
    if (mode.name === 'place') {
      const t = plotNear(x, y);
      const taken = t && projectAt(t.u, t.v), free = t && !taken ? t : null;
      if (!same(free, mode.target)) { mode.target = free; invalidate(); }
      canvas.classList.toggle('over-building', !!free);
      if (taken) showTip('Taken by ' + taken.name, x, y); else hideTip();   // a taken plot says so (F3.4)
      return;
    }
    if (mode.name === 'move') return;
    if (editing) {
      const hit = hitProject(x, y), t = hit ? null : plotNear(x, y), park = t && !projectAt(t.u, t.v) ? t : null;
      if (!same(park, editHover)) { editHover = park; invalidate(); }
      canvas.classList.toggle('over-building', !!park);
      canvas.classList.toggle('edit-grab', !!hit);
      if (park) showTip(parkName(LOTS[lotIndex(park.u, park.v)].id) + ': click for the next kind', x, y);
      else if (hit) showTip(hit.name + ': drag to move', x, y);
      else hideTip();
      return;
    }
    const gh = ghostAt(x, y);                               // a ghost task in front: its task by the pointer (X1)
    if (gh) {
      if (hoverId) { hoverId = null; invalidate(); }
      armHover(null);
      canvas.classList.add('over-building');
      const w = Ghosts.taskOf(gh);
      if (w && w.t && Ghosts.cardGhost() !== gh) showTip(w.t.text, x, y); else hideTip();   // its card open: the card says it
      return;
    }
    const lc = localAt(x, y);                               // a leader out in the city: who it is, and what it last said
    if (lc) {
      if (hoverId) { hoverId = null; invalidate(); }
      armHover(null);
      canvas.classList.add('over-building');
      if (Locals.cardOf() !== lc) showTip(Locals.words(lc), x, y); else hideTip();
      return;
    }
    if (shipAt(x, y)) {                                     // Claude's airship: what its board says, a click opens the rest (1.0.18)
      if (hoverId) { hoverId = null; invalidate(); }
      armHover(null); canvas.classList.add('over-building');
      if (Usage.isOpen()) hideTip(); else showTip(Usage.title(), x, y);
      return;
    }
    const lamp = lanternAt(x, y);                           // a lantern: the task it stands for, a click opens it
    if (lamp) {
      if (hoverId) { hoverId = null; invalidate(); }
      armHover(null); canvas.classList.add('over-building');
      showTip(lamp.t.text, x, y);
      return;
    }
    const fl = floatAt(x, y);                               // a float of Saturday's parade: its count in words, a click opens the week's report
    if (fl) {
      if (hoverId) { hoverId = null; invalidate(); }
      armHover(null); canvas.classList.add('over-building');
      showTip(Parade.words(fl), x, y);
      return;
    }
    const hit = hitProject(x, y);
    const id = hit ? hit.id : null;
    if (id !== hoverId) { hoverId = id; invalidate(); armHover(id); }
    canvas.classList.toggle('over-building', !!hit);
    if (hit && onLamp(hit, x, y)) showTip(Lamps.words(hit), x, y);   // its street lamp: what it finished
    else if (hit && hit.id !== App.selectedId) showTip(hit.name, x, y); else hideTip();
  }

  const bubbleOver = (wx, wy) => eachBubble(b => wx >= b.x - 1 && wx <= b.x + b.w + 1 && wy >= b.y - 1 && wy <= b.y + b.h + 3);
  /* Whether a point on a building's place is on its street lamp, which stands in front of it. */
  const onLamp = (p, cx, cy) => Lamps.hit(p, ...cssToWorld(cx, cy));
  /* Claude's airship under a point on the canvas; a bubble in front of it comes first. */
  function shipAt(cx, cy) {
    if (editing || mode.name !== 'idle') return false;
    const [wx, wy] = cssToWorld(cx, cy);
    return Airship.at(wx, wy) && !bubbleOver(wx, wy);
  }
  /* The lantern under a point on the canvas, the same way. */
  function lanternAt(cx, cy) {
    if (editing || mode.name !== 'idle') return null;
    const [wx, wy] = cssToWorld(cx, cy), l = Lanterns.at(wx, wy);
    return l && !bubbleOver(wx, wy) ? l : null;
  }
  /* The parade's float under a point on the canvas; a bubble in front of it comes first, as before the airship. */
  function floatAt(cx, cy) {
    if (editing || mode.name !== 'idle') return null;
    const [wx, wy] = cssToWorld(cx, cy), fl = Parade.floatAt(wx, wy);
    return fl && !bubbleOver(wx, wy) ? fl : null;
  }
  /* The leader under a point on the canvas, out in the city or at the cafe. */
  function localAt(cx, cy) {
    if (typeof Locals === 'undefined' || editing || mode.name !== 'idle') return null;
    const [wx, wy] = cssToWorld(cx, cy);
    return bubbleOver(wx, wy) ? null : Locals.at(wx, wy);
  }
  /* The ghost task under a point on the canvas, when the ghosts show. */
  function ghostAt(cx, cy) {
    if (typeof Ghosts === 'undefined' || editing || mode.name !== 'idle') return null;
    const [wx, wy] = cssToWorld(cx, cy);
    return Ghosts.at(wx, wy);
  }

  /* ---------- input ---------- */
  function local(e) { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
  function onDown(e) {
    if (e.pointerType !== 'mouse') clicks = tapCount(e);      // a finger counts its own taps; a mouse press sets its own count
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    Menu.closeDrawer();
    const [x, y] = local(e);
    try { canvas.setPointerCapture(e.pointerId); } catch (_) { /* ignore */ }
    pointers.set(e.pointerId, { x, y });
    cancelGlide();
    if (pointers.size === 2) { beginPinch(); return; }
    if (pointers.size > 2) return;
    const ghost = ghostAt(x, y), who = !ghost && localAt(x, y), ship = !ghost && !who && shipAt(x, y), lamp = !ghost && !who && !ship && lanternAt(x, y), float = !ghost && !who && !ship && !lamp && floatAt(x, y), hit = mode.name === 'place' || ghost || who || ship || lamp || float ? null : hitProject(x, y);
    armHover(null);                                          // a press ends the hover; letting go starts it again
    gesture = { type: 'maybe', id: e.pointerId, sx: x, sy: y, lx: x, ly: y, hit, ghost, local: who, ship, lamp, float, hold: null };
    if (hit && mode.name === 'idle' && !editing) gesture.hold = e.pointerType === 'mouse'
      ? setTimeout(() => beginMove(hit, x, y), 380)
      : setTimeout(() => holdWheel(hit, x, y), LONG_MS);
  }
  function onMove(e) {
    const [x, y] = local(e);
    if (pointers.has(e.pointerId)) pointers.set(e.pointerId, { x, y });
    if (gesture && gesture.type === 'pinch') { updatePinch(); return; }
    if (!gesture || gesture.id !== e.pointerId) { if (e.pointerType === 'mouse') hover(x, y); return; }
    const dx = x - gesture.lx, dy = y - gesture.ly;
    gesture.lx = x; gesture.ly = y;
    if (gesture.type === 'maybe' && Math.hypot(x - gesture.sx, y - gesture.sy) > 5) {
      clearTimeout(gesture.hold);
      if (editing && gesture.hit && mode.name === 'idle') beginMove(gesture.hit, gesture.sx, gesture.sy);
      else { gesture.type = 'pan'; canvas.classList.add('panning'); hideTip(); }
    }
    if (gesture.type === 'pan') {
      cam.x -= (dx * dpr) / cam.z; cam.y -= (dy * dpr) / cam.z;
      clampCam(); invalidate(); saveUiSoon();
      if (mode.name === 'place') hover(x, y);
    } else if (gesture.type === 'move') {
      const t = plotNear(x + mode.gx, y + mode.gy);
      if (t && !same(t, mode.target)) { mode.target = t; invalidate(); }
    }
  }
  function onUp(e) {
    const [x, y] = local(e);
    pointers.delete(e.pointerId);
    try { canvas.releasePointerCapture(e.pointerId); } catch (_) { /* ignore */ }
    if (gesture && gesture.type === 'pinch') { if (pointers.size < 2) { gesture = null; scheduleSettle(); } return; }
    if (!gesture || gesture.id !== e.pointerId) return;
    clearTimeout(gesture.hold);
    const g = gesture; gesture = null;
    canvas.classList.remove('panning');
    if (e.type === 'pointercancel') { if (g.type === 'move') finishMove(false); return; }
    if (g.type === 'maybe' && g.local) { hideTip(); lastTap = null; Locals.open(g.local); }   // a leader in the city: its small card
    else if (g.type === 'maybe' && g.ship) { hideTip(); lastTap = null; Usage.open(); }   // the airship opens the usage panel
    else if (g.type === 'maybe' && g.lamp) { hideTip(); lastTap = null; FullView.openTask(g.lamp.p.id, g.lamp.t.id); }   // a lantern opens its task
    else if (g.type === 'maybe' && g.float) { hideTip(); lastTap = null; Parade.openReport(); }   // a float opens the week's report
    else if (g.type === 'maybe') click(x, y, g.hit, g.ghost);
    else if (g.type === 'move') finishMove(true);
    if (e.pointerType === 'mouse' && mode.name === 'idle' && !editing) {     // the building under the pointer now
      const hit = ghostAt(x, y) || localAt(x, y) || shipAt(x, y) || lanternAt(x, y) || floatAt(x, y) ? null : hitProject(x, y);
      hoverId = hit ? hit.id : null; invalidate(); armHover(hoverId);
    }
  }
  function click(x, y, hit, ghost = null) {
    if (editing) {
      const t = hit ? null : plotNear(x, y);
      if (t && !projectAt(t.u, t.v)) cyclePark(t.u, t.v);
      return;
    }
    if (mode.name === 'place') {
      const t = plotNear(x, y);
      if (t && !projectAt(t.u, t.v)) placeAt(t);
      return;
    }
    if (ghost) { hideTip(); lastTap = null; Ghosts.open(ghost); return; }   // a ghost task's card (C4)
    if (typeof Ghosts !== 'undefined') Ghosts.closeCard();
    if (typeof Locals !== 'undefined') Locals.closeCard();
    /* A double-click steps inside the building the first click picked (E1): the browser counts the clicks, and the map
       may have glided under the pointer between the two, so the first click's building counts. */
    const now = performance.now(), tap = lastTap;
    lastTap = hit ? { id: hit.id, at: now } : null;
    if (tap && clicks >= 2 && now - tap.at < DOUBLE_MS && getProject(tap.id)) {
      lastTap = null; hideTip(); Wheel.close(); FullView.open(tap.id);
      return;
    }
    if (tap && clicks >= 2 && now - tap.at < DOUBLE_MS && tap.id === 'cafe' && getBuilding('cafe')) {   // the cafe has no inside: a double-click goes for a coffee
      lastTap = null; hideTip(); Wheel.close(); Cafe.coffee();
      return;
    }
    if (hit) {
      if (hit.id !== App.selectedId) select(hit.id); else glideTo(hit.id);
      if (lastTouch && now - lastTouch.at < TAP_MS) Bubble.letThrough(TAP_MS);   // the card lets a second tap reach the building
    }
    else deselect();
  }
  let lastTap = null, clicks = 0;
  const DOUBLE_MS = 800;
  /* A long press on a touch screen opens the building's shortcut wheel, as a right-click does (0.1.75, G1); there,
     buildings move in Edit City only. Lifting the finger leaves the wheel open, and nothing under it is clicked. */
  const LONG_MS = 500;
  function holdWheel(hit, x, y) {
    if (!gesture || gesture.type !== 'maybe') return;
    gesture.type = 'held';
    hideTip(); armHover(null);
    if (Wheel.owner() !== hit.id) Wheel.open(hit, x, y);
  }
  /* A double tap steps inside on a phone too (0.1.74): a second touch soon after the first and near it, as a phone
     counts one, is the double-click E1 asked for. */
  let lastTouch = null;
  const TAP_MS = 350, TAP_PX = 30;
  function tapCount(e) {
    const now = performance.now(), [x, y] = local(e), was = lastTouch;
    lastTouch = { at: now, x, y };
    return was && now - was.at < TAP_MS && Math.hypot(x - was.x, y - was.y) < TAP_PX ? 2 : 1;
  }
  function beginPinch() {
    if (gesture) clearTimeout(gesture.hold);
    if (mode.name === 'move') finishMove(false);
    const [a, b] = [...pointers.values()];
    gesture = { type: 'pinch', d0: Math.hypot(a.x - b.x, a.y - b.y) || 1, z0: cam.z, mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2 };
    canvas.classList.remove('panning');
  }
  function updatePinch() {
    const [a, b] = [...pointers.values()];
    if (!a || !b) return;
    const d = Math.hypot(a.x - b.x, a.y - b.y) || 1, mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    cam.x -= ((mx - gesture.mx) * dpr) / cam.z; cam.y -= ((my - gesture.my) * dpr) / cam.z;
    gesture.mx = mx; gesture.my = my;
    zoomAt(mx, my, (gesture.z0 * d) / gesture.d0);
    lastAnchor = [mx, my];
  }
  function onWheel(e) {
    if (e.target.closest && e.target.closest('.lv1, #pvSide')) return;   // All tasks, a leader's editor and a task's panel beside All tasks scroll themselves (0.1.64)
    /* a card over the map with more than fits scrolls itself: a status card taller than the map (0.1.95), Gus's report,
       and since 0.3.5 the leaders' card, whose reply box and Check T3 the wheel could not reach (UX inspection, F7.1) */
    if (e.target !== canvas && scrollerOf(e.target)) return;
    const say = e.target.closest && e.target.closest('.lc-say'), page = say && scrollerOf($('.lc-body', say));
    if (page) { e.preventDefault(); page.scrollTop += e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1); return; }   // over a bubble's head, which stays while its page scrolls (1.0.37)
    if (FullView.isOpen()) {
      if (e.target.closest && e.target.closest('#pv, #pvSide')) return;   // the panels scroll themselves
      e.preventDefault();
      FullView.scrollBy(e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1));
      return;
    }
    e.preventDefault();
    const [x, y] = local(e);
    const unit = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1;
    const k = e.ctrlKey ? 0.01 : 0.0022;       // ctrl + wheel is a trackpad pinch
    cancelGlide(); anim.zoom = null;
    zoomAt(x, y, cam.z * Math.exp(-e.deltaY * unit * k));
    lastAnchor = [x, y];
    scheduleSettle();
  }
  function keyDir(e) {
    switch (e.key) { case 'ArrowLeft': return 'l'; case 'ArrowRight': return 'r'; case 'ArrowUp': return 'u'; case 'ArrowDown': return 'd'; default: break; }
    switch (e.code) { case 'KeyA': return 'l'; case 'KeyD': return 'r'; case 'KeyW': return 'u'; case 'KeyS': return 'd'; default: return null; }
  }
  const typing = e => { const t = e.target; return !!t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)); };

  function applyWorld() {
    NU = WORLD.NU; NV = WORLD.NV; OU = WORLD.OU; OV = WORLD.OV; TI = WORLD.TI; TJ = WORLD.TJ;
    WX0 = -TJ * HW; WX1 = TI * HW; WY0 = 0; WY1 = (TI + TJ) * HH + SLAB;
    worldCanvas = buildWorld();
  }
  /* The map's four sides, named like a block's: the north-east side is the line v = 0 (top right on screen), the
     south-east u = NU - 1, the south-west v = NV - 1, and the north-west u = 0. A line added on the north-west or
     north-east side moves the grid's start, so the plots there shift by one and the city's origin by one back. */
  const SIDES = ['ne', 'se', 'sw', 'nw'];
  const lineOf = side => side === 'nw' ? (p => p.u === 0) : side === 'se' ? (p => p.u === WORLD.NU - 1) : side === 'ne' ? (p => p.v === 0) : (p => p.v === WORLD.NV - 1);
  const lineEmpty = side => !buildings().some(p => lineOf(side)(p.plot));
  const outerRingEmpty = () => SIDES.every(lineEmpty);
  const fits = n => n >= WORLD.MIN_N && n <= WORLD.MAX_N;
  /* A ring fits when both sides stay within 5 to 11; taking one off also needs the ring empty. */
  const canResize = dir => fits(WORLD.NU + 2 * dir) && fits(WORLD.NV + 2 * dir) && (dir > 0 || outerRingEmpty());
  const canLine = (side, dir) => fits((side === 'nw' || side === 'se' ? WORLD.NU : WORLD.NV) + dir) && (dir > 0 || lineEmpty(side));
  /* Moves the grid: du and dv plots added before it on each axis, and the new size. The view stays on the same
     buildings, and everything dealt by place stays with them. */
  function reshape(du, dv, nu, nv) {
    cancelMode();
    for (const p of buildings()) p.plot = { u: p.plot.u + du, v: p.plot.v + dv };
    setWorld({ nu, nv, ou: WORLD.OU - du, ov: WORLD.OV - dv }); DB.world = worldState();
    cam.x += (du - dv) * PITCH * HW; cam.y += (du + dv) * PITCH * HH;
    applyWorld(); clampCam();
    persistNow(); invalidate(); Menu.refresh(); Bubble.position();
    if (typeof Settings !== 'undefined') Settings.refresh();
    if (editing) editUi();
    return true;
  }
  /* Adds (dir 1) or removes (dir -1) one ring of plots around the city. */
  function resizeWorld(dir) {
    if (!canResize(dir)) return false;
    return reshape(dir, dir, WORLD.NU + 2 * dir, WORLD.NV + 2 * dir);
  }
  /* Adds (dir 1) or takes off (dir -1) one line of plots on one side of the city. */
  function addLine(side, dir) {
    if (!SIDES.includes(side) || !canLine(side, dir)) return false;
    const du = side === 'nw' ? dir : 0, dv = side === 'ne' ? dir : 0;
    return reshape(du, dv, WORLD.NU + (side === 'nw' || side === 'se' ? dir : 0), WORLD.NV + (side === 'ne' || side === 'sw' ? dir : 0));
  }
  /* ---------- Edit City: lines, rings, parks and buildings, from the City tab of Settings ---------- */
  let editing = false, editHover = null;
  const SIDE_NAMES = { ne: 'north-east', se: 'south-east', sw: 'south-west', nw: 'north-west' };
  const SIDE_TURN = { nw: 0, ne: 90, se: 180, sw: 270 };            // the arrow icon points north-west
  const parkName = id => (id.charAt(0).toUpperCase() + id.slice(1)).replace(/-/g, ' ');
  function setEditing(on) {
    on = !!on;
    if (on === editing) return false;
    if (on) {
      cancelMode(); deselect(); hideTip();
      if (typeof AllTasks !== 'undefined') AllTasks.close(false);    // Edit City frames the whole map: the panels on it close (0.1.64)
      if (typeof Attack !== 'undefined') Attack.close(false);
      if (typeof Leaders !== 'undefined') Leaders.closeEditor(false);
    } else { if (mode.name === 'move') { if (gesture) { clearTimeout(gesture.hold); gesture = null; } finishMove(false); } editHover = null; hideTip(); }
    editing = on;
    $('#editBar').hidden = !on; $('#editArrows').hidden = !on;
    canvas.classList.toggle('editing', on);
    canvas.classList.remove('edit-grab', 'over-building');
    if (on) { buildArrows(); frameCity(); editUi(); }
    invalidate();
    if (typeof Settings !== 'undefined') Settings.editingChanged(on);
    return true;
  }
  /* Opening Edit City frames the whole map, its four arrow pairs included, between its bar and the map's buttons. */
  function frameCity() {
    const pad = 3 * PITCH * HW, top = 130 * dpr, bottom = 80 * dpr;
    const w = WX1 - WX0 + 2 * pad, hh = WY1 - WY0 + 2 * pad;
    const fit = Math.min(vw * 0.94 / w, (vh - top - bottom) * 0.94 / hh);
    const L = zoomLevels(), z = L.filter(x => x <= fit).pop() || L[0];
    cam.z = z;
    cam.x = (WX0 + WX1) / 2;
    cam.y = (WY0 + WY1) / 2 + (vh / 2 - (top + (vh - top - bottom) / 2)) / z;
    anim.glide = null; anim.zoom = null;
    clampCam(); updateZoomLabel(); saveUiSoon();
  }
  /* Each side: an arrow out that adds a line, and an arrow in that takes off the outer line; the arrow in shows only
     when that line is empty and the city is longer than 5 plots that way, and the arrow out while it is under 11. */
  function buildArrows() {
    const box = $('#editArrows');
    box.replaceChildren(...SIDES.map(side => h('div', { class: 'edit-side', 'data-side': side },
      [1, -1].map(dir => h('button', { class: 'btn edit-arrow', type: 'button', 'data-dir': dir > 0 ? 'out' : 'in',
        'aria-label': dir > 0 ? 'Add a line on the ' + SIDE_NAMES[side] + ' side' : 'Take off the ' + SIDE_NAMES[side] + ' line',
        title: dir > 0 ? 'Add a line on the ' + SIDE_NAMES[side] + ' side' : 'Take off the ' + SIDE_NAMES[side] + ' line',
        onclick: () => { addLine(side, dir); },
      }, h('span', { class: 'edit-arrow-ic', style: 'transform: rotate(' + ((SIDE_TURN[side] + (dir > 0 ? 0 : 180)) % 360) + 'deg)', html: iconSvg('arrow', 16) }))))));
  }
  function editUi() {
    if (!editing) return;
    $('#editSize').textContent = WORLD.NU + ' by ' + WORLD.NV + ' plots';
    $('#btnGrow').disabled = !canResize(1);
    $('#btnShrink').disabled = !fits(WORLD.NU - 2) || !fits(WORLD.NV - 2);
    for (const el of $$('#editArrows .edit-side')) {
      const side = el.dataset.side;
      el.querySelector('[data-dir="out"]').hidden = !canLine(side, 1);
      el.querySelector('[data-dir="in"]').hidden = !canLine(side, -1);
    }
    placeArrows();
  }
  /* The arrows sit just outside the middle of each side, and follow the map as it pans and zooms. A city bigger than
     the view keeps them at its edge, between the bar and the map's buttons, so every side stays in reach. */
  function placeArrows() {
    if (!editing) return;
    const at = { nw: [-1.6, TJ / 2], ne: [TI / 2, -1.6], se: [TI + 2.2, TJ / 2], sw: [TI / 2, TJ + 2.2] };
    const bar = $('#editBar'), W = wrap.clientWidth, H = wrap.clientHeight;
    const top = bar.offsetTop + bar.offsetHeight + 34, bottom = H - 84;
    for (const el of $$('#editArrows .edit-side')) {
      let [cx, cy] = worldToCss(...tileToWorld(...at[el.dataset.side]));
      const half = el.offsetWidth / 2 + 8;
      cx = clamp(cx, half, W - half); cy = clamp(cy, top, Math.max(top, bottom));
      el.style.transform = `translate(${Math.round(cx)}px, ${Math.round(cy)}px) translate(-50%, -50%)`;
    }
  }
  /* A click on a park deals its next kind. Back at the kind its place deals, the pick is dropped. */
  function cyclePark(u, v) {
    const U = u + OU, V = v + OV, next = LOTS[(lotIndex(u, v) + 1) % LOTS.length].id;
    if (next === LOTS[lotVariant(U, V)].id) delete DB.city.parks[U + ',' + V]; else DB.city.parks[U + ',' + V] = next;
    persistSoon(); invalidate();
    const t = $('#tip'); if (t && !t.hidden) t.textContent = parkName(next) + ': click for the next kind';
  }

  /* Q and E (or [ and ]) step through buildings in map order: top to bottom, then left to right. */
  function hop(dir) {
    const list = DB.projects.filter(matchesFilter).sort((a, b) =>
      (a.plot.u + a.plot.v) - (b.plot.u + b.plot.v) || (a.plot.u - a.plot.v) - (b.plot.u - b.plot.v));
    if (!list.length) return;
    const from = App.selectedId || Wheel.owner();           // from the building whose wheel is open, too
    let i = list.findIndex(p => p.id === from);
    i = i < 0 ? (dir > 0 ? 0 : list.length - 1) : (i + dir + list.length) % list.length;
    select(list[i].id);
  }
  /* The postcard's options, on this computer: the caption with the date, and the size, as on screen or doubled. */
  const CARD_KEY = 'nullovation-city:postcard', CARD_DEFAULT = { caption: true, size: 'screen' };
  let card = (() => { try { const v = JSON.parse(localStorage.getItem(CARD_KEY) || 'null'); return v && typeof v === 'object' ? { caption: v.caption !== false, size: v.size === 'double' ? 'double' : 'screen' } : { ...CARD_DEFAULT }; } catch (e) { return { ...CARD_DEFAULT }; } })();
  function setCard(o) {
    card = Object.assign({}, card, o);
    try { if (card.caption === CARD_DEFAULT.caption && card.size === CARD_DEFAULT.size) localStorage.removeItem(CARD_KEY); else localStorage.setItem(CARD_KEY, JSON.stringify(card)); } catch (e) { /* this visit only */ }
  }
  /* Saves the current view as a PNG, without selection marks, with a small caption. Doubled, the same view is drawn
     at twice the scale on a canvas twice the size. */
  async function postcard() {
    try { await document.fonts.load('600 16px "Readex Pro"'); } catch (e) { /* fall back to any font */ }
    const k = card.size === 'double' ? 2 : 1;
    const out = document.createElement('canvas');
    out.width = vw * k; out.height = vh * k;
    const g = out.getContext('2d');
    const saved = { ctx, vw, vh, z: cam.z };
    ctx = g; vw = out.width; vh = out.height; cam.z = saved.z * k; clean = true;
    try { paint(); } finally {
      ctx = saved.ctx; vw = saved.vw; vh = saved.vh; cam.z = saved.z; clean = false;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
    invalidate();
    if (card.caption) caption(g, out.width, out.height, dpr * k);
    out.toBlob(blob => {
      if (!blob) { toast('The postcard could not be made. Try again.', 'error'); return; }
      const a = h('a', { href: URL.createObjectURL(blob), download: 'nullovation-city-' + ymd() + '.png' });
      document.body.append(a); a.click();
      setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
      toast('Postcard saved as a PNG.');
    }, 'image/png');
  }
  function caption(g, vw, vh, u) {
    const fs = Math.round(15 * u), pad = Math.round(14 * u), padIn = Math.round(9 * u), bw = Math.max(2, Math.round(2 * u));
    const text = 'Nullovation City, ' + new Date().toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
    g.font = `600 ${fs}px "Readex Pro", system-ui, sans-serif`;
    const tw = Math.ceil(g.measureText(text).width);
    const boxW = tw + padIn * 2, boxH = fs + padIn * 2, x = pad, y = vh - pad - boxH;
    g.fillStyle = '#6B6388'; g.fillRect(x - bw, y - bw, boxW + bw * 2, boxH + bw * 2);
    g.fillStyle = '#221D33'; g.fillRect(x, y, boxW, boxH);
    g.fillStyle = '#ECE8F6'; g.textBaseline = 'middle'; g.fillText(text, x + padIn, y + boxH / 2 + Math.round(u));
  }

  function init() {
    canvas = $('#map'); wrap = $('#mapWrap');
    ctx = canvas.getContext('2d', { alpha: false });
    applyWorld();
    layers = renderPlotLayers();
    barePlot = renderBarePlot();
    rings = buildRings();
    dpr = window.devicePixelRatio || 1;
    resize();
    new ResizeObserver(resize).observe(wrap);
    window.addEventListener('resize', resize);
    canvas.addEventListener('pointerdown', onDown);
    canvas.addEventListener('mousedown', e => { clicks = e.detail || 1; });   // the browser's click count, for a double-click
    canvas.addEventListener('pointermove', onMove);
    canvas.addEventListener('pointerup', onUp);
    canvas.addEventListener('pointercancel', onUp);
    canvas.addEventListener('pointerleave', () => { if (!gesture && hoverId) { hoverId = null; invalidate(); } armHover(null); hideTip(); });
    wrap.addEventListener('wheel', onWheel, { passive: false }); // also over the bubble and Enter button
    /* Right-click on a building opens its shortcut wheel; not while planting, moving, or in Edit City. */
    canvas.addEventListener('contextmenu', e => {
      e.preventDefault();
      if (editing || mode.name !== 'idle') return;
      const [x, y] = local(e), hit = hitProject(x, y);
      armHover(null);
      /* a phone's own long press says this too: the finger lifting then clicks nothing, and an open wheel stays (G1) */
      if (gesture && gesture.type === 'maybe') { clearTimeout(gesture.hold); gesture.type = 'held'; }
      if (hit && Wheel.owner() === hit.id) return;
      if (hit) { hideTip(); Wheel.open(hit, x, y); } else Wheel.close();
    });
    $('#camIcon').innerHTML = iconSvg('camera', 18);
    $('#camIcon').style.display = 'inline-flex';
    $('#btnPostcard').addEventListener('click', () => postcard());
    /* The options of the two drop-ups. Change an option's icon here and its button changes with it. */
    const LIGHTS = [{ value: 'auto', label: 'Auto', icon: 'clock', hint: 'Follows your clock' }, { value: 'day', label: 'Day', icon: 'sun' },
      { value: 'dusk', label: 'Dusk', icon: 'dusk' }, { value: 'night', label: 'Night', icon: 'moon' }];
    const BUBBLES = [{ value: 'all', label: 'Bubbles', icon: 'alert', hint: 'Red and yellow: what needs you' }, { value: 'red', label: 'Red only', icon: 'flag' },
      { value: 'tasks', label: 'Tasks', icon: 'task', hint: 'Open tasks in every project' }, { value: 'claude', label: 'Claude', icon: 'claude', hint: "Each building's part of Claude's week" },
      { value: 'none', label: 'No bubbles', icon: 'close' }];
    const bubblesOffered = () => BUBBLES.filter(o => o.value !== 'claude' || Usage.has());   // offered while the city knows Claude's usage (1.0.18)
    const optionOf = (list, v) => list.find(o => o.value === v) || list[0];
    const lightUi = () => {
      const o = optionOf(LIGHTS, Light.mode);
      $('#lightLabel').textContent = o.value === 'auto' ? 'Auto: ' + Light.phase() : o.label;
      $('#lightIcon').innerHTML = iconSvg(o.icon, 14);
      $('#btnLight').title = 'Time of day: choose Auto, Day, Dusk, or Night';
    };
    $('#btnLight').addEventListener('click', () => dropUp($('#btnLight'), LIGHTS, Light.mode, v => {
      Light.setMode(v); lightUi(); Settings.refresh();
      toast(v === 'auto' ? 'The city follows your clock: day, dusk, night, and dawn.' : 'The city stays at ' + v + '.');
    }));
    Light.onChange(lightUi);
    lightUi();
    const bubUi = () => {
      const o = optionOf(BUBBLES, bubblesNow());
      $('#bubblesIcon').innerHTML = iconSvg(o.icon, 14);
      $('#bubblesLabel').textContent = o.label;
      $('#btnBubbles').title = 'Bubbles: ' + { all: 'red and yellow urgency', red: 'red urgency only', tasks: 'open tasks in every project', claude: "each building's part of Claude's week", none: 'hidden' }[bubblesNow()] + '. Click to choose.';
    };
    $('#btnBubbles').addEventListener('click', () => dropUp($('#btnBubbles'), bubblesOffered(), bubblesNow(), v => {
      setBubbleMode(v); bubUi(); Settings.refresh();
      toast({ all: 'Showing red and yellow bubbles.', red: 'Showing red bubbles only.', tasks: 'Showing open tasks in every project.', claude: "Showing each building's part of Claude's week.", none: 'Bubbles are hidden.' }[v]);
    }));
    bubUi();
    const trafficUi = () => {
      $('#trafficIcon').innerHTML = iconSvg('car', 14);
      $('#trafficLabel').textContent = Traffic.isOn() ? 'Traffic' : 'No traffic';
      $('#btnTraffic').setAttribute('aria-pressed', String(Traffic.isOn()));
      $('#btnTraffic').title = Traffic.isOn() ? 'Cars and people are out. Click to clear the streets.' : 'The streets are empty. Click to bring the traffic back.';
    };
    $('#btnTraffic').addEventListener('click', () => { Traffic.setOn(!Traffic.isOn()); trafficUi(); invalidate(); kick(); Settings.refresh(); });
    trafficUi();
    syncBar = () => { lightUi(); bubUi(); trafficUi(); };
    LIGHT_OPTIONS = LIGHTS; bubbleOptions = bubblesOffered;
    $('#gearIcon').innerHTML = iconSvg('gear', 16);
    $('#btnSettings').addEventListener('click', () => Settings.toggle());
    $('#zoomIn').addEventListener('click', () => zoomStep(1));
    $('#zoomOut').addEventListener('click', () => zoomStep(-1));
    window.addEventListener('keydown', e => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (typing(e) || FullView.live() || Confirm.isOpen() || Panel.isOpen()) return;
      if (mode.name === 'place') {                           // planting from the keyboard (F3.1)
        const d = keyDir(e);
        if (e.key === 'Enter') { e.preventDefault(); if (!e.repeat) { if (mode.target) placeAt(mode.target); else aim(null); } return; }
        if (d) { e.preventDefault(); aim(d); return; }
      }
      if (e.code === 'KeyQ' || e.code === 'BracketLeft' || e.code === 'KeyE' || e.code === 'BracketRight') {
        e.preventDefault();
        if (!e.repeat && mode.name === 'idle' && !editing) { hop(e.code === 'KeyQ' || e.code === 'BracketLeft' ? -1 : 1); if (App.selectedId) tabInto($('#bubble')); }   // Tab goes into its card first (F4.8)
        return;
      }
      /* F opens the selected building's shortcut wheel, round the building, and closes it again */
      if (e.code === 'KeyF') {
        e.preventDefault();
        if (e.repeat || mode.name !== 'idle' || editing) return;
        if (Wheel.close()) return;
        const p = App.selectedId && getBuilding(App.selectedId), a = p && anchors(p.id);
        if (a) Wheel.open(p, a.baseX, Math.round((a.topY + a.baseY) / 2));
        return;
      }
      /* Enter opens the one-line add, on the selected building's project when one is selected (Rethink the One-Line
         Add, E1), unless a button or a link has the focus and takes it. With the wheel open it still steps inside
         its building; F then Enter, or a double-click, steps inside from the map. */
      if (e.key === 'Enter') {
        const t = e.target;
        if (e.repeat || e.shiftKey || (t && t !== document.body && t !== canvas && t.id !== 'bubble') || mode.name !== 'idle' || editing) return;
        e.preventDefault();
        const id = Wheel.owner();
        if (id === 'cafe') { Wheel.close(); Cafe.coffee(); } else if (id) { Wheel.close(); FullView.open(id); } else QuickAdd.open();
        return;
      }
      const d = keyDir(e);
      if (!d || Wheel.isOpen()) return;                      // with the wheel open, the arrows move round it
      e.preventDefault(); keys.add(d); cancelGlide(); kick();
    });
    window.addEventListener('keyup', e => { const d = keyDir(e); if (d) keys.delete(d); });
    window.addEventListener('blur', () => keys.clear());
  }

  let syncBar = () => {}, LIGHT_OPTIONS = [], bubbleOptions = () => [];
  function anchors(id) {
    const p = getBuilding(id); if (!p) return null;
    let u = p.plot.u, v = p.plot.v;
    for (const [k, q] of displayLayout()) if (q.id === id) [u, v] = k.split(',').map(Number);
    const g = blockGeom(p, u, v);
    const [topX, topY] = worldToCss(g.X, g.top);
    const [baseX, baseY] = worldToCss(g.X, g.base);
    return { topX, topY, baseX, baseY };
  }
  /* The same block the map draws, alone on a canvas at 1x: used as the art preview. */
  const blockPreview = p => livePreview(p);

  /* Lights a building with the hover ring, the map left where it is (All tasks, D1); null puts it out. */
  function light(id) { if (id !== lightId) { lightId = id || null; invalidate(); } }
  return {
    init, invalidate, frameAll, setCam, select, deselect, glideTo, glideToTile, startPlace, cancelMode, anchors, blockPreview, light, _lit: () => lightId,
    resizeWorld, outerRingEmpty, canResize, addLine, canLine, lineEmpty, hop, postcard, applyWorld, blockPng,
    moving: () => mode.name === 'move', placing: () => mode.name === 'place', _aim: () => (mode.target ? { ...mode.target } : null), closeDrop: () => { const was = !!openDrop; closeDrop(); return was; }, dropUp,
    genericPreview: (id, scale = 2) => livePreview({ id: '__pick_' + id, art: { has: false, includesPlot: false }, generic: id }, scale),
    previewScale, profileScene, signScene, glideBeside,
    bubbleMode: () => bubblesNow(), bubbleAt: id => eachBubble(b => b.p.id === id && b.kind !== 'claude'), claudeBubbleAt: (id, state) => eachBubble(b => b.p.id === id && b.kind === 'claude' && (!state || b.state === state)),
    _bubblesOf: id => { const out = []; eachBubble(b => { if (b.p.id === id) out.push({ kind: b.kind, color: b.color, text: b.text, x: b.x, y: b.y - b.bob, w: b.w, frame: b.frame || 0 }); }); return out; },   // for the tests
    plotTop, crossMark, layout: () => displayLayout(), tileToWorld, drawHalf,
    props: () => propPlan(), propsDrawn: () => lastProps,
    _depthOrder: sprites => depthSort([], sprites),                // for the tests: figures among themselves, back to front
    lotInfo: (u, v) => (typeof LOTS !== 'undefined' && LOTS.length ? { id: LOTS[lotIndex(u, v)].id, flip: lotFlip(u, v) } : null),
    /* for the tests: a fingerprint of the ground's pixels in a box round a plot, in world pixels from its top corner */
    _groundHash: (u, v, x0, y0, w, hh) => {
      const [X, Y] = plotTop(u, v), k = worldCanvas.k, d = worldCanvas.getContext('2d').getImageData(Math.round((X + x0 - WX0) * k), Math.round((Y + y0 - WY0) * k), w * k, hh * k).data;
      let x = 2166136261; for (let k = 0; k < d.length; k++) x = Math.imul(x ^ d[k], 16777619);
      return x >>> 0;
    },
    kick: () => kick(),
    /* for the cafe and the leaders in the city: a building's place, and the camera brought close to one */
    geomOf: p => blockGeom(p, p.plot.u, p.plot.v), zoomOn, startSpecial: (name, id) => startPlace(name, id, id),
    thumb: (p, scale = 1) => {                             // a still, full building, for the side bar; at 2, each of its pixels whole
      let c;
      try { c = flatBlock(p, 0, scale).canvas; } catch (e) { c = mkCanvas(128, 96)[0]; }   // before the map is ready: an empty frame, redrawn later
      c.className = 'thumb';
      return c;
    },
    artFor, roofOf, topAt, plotTop, _signAt: (p, u, v) => signAt(p, u, v),
    dropCache: id => { bcache.delete(id); flat.delete(id); roofs.delete(id); tops.delete(id); },
    plotCss: (u, v) => { const [X, Y] = plotTop(u, v); return worldToCss(X, Y + 32); },
    worldCss: (wx, wy) => worldToCss(wx, wy), cssWorld: (cx, cy) => cssToWorld(cx, cy),
    camState: () => ({ x: cam.x, y: cam.y, z: cam.z, dpr }), atMaxZoom: () => cam.z >= zMax() - 1e-6,
    _playing: () => playing,                                // for the tests: the animated buildings and parks in view
    _frames: () => frames,                                  // for the tests: how many times the loop has woken
    _paints: () => paints,                                  // for the tests: how many times the map has been drawn
    changes: () => changes,
    _drawn: () => drawn,                                    // for the tests: the plots and figures the last drawing sorted
    _depthSort: (plots, sprites) => depthSort(plots, sprites),   // for the tests: plots and figures, back to front
    _staged: () => staged, _stage: on => { staging = !!on; invalidate(); },   // for the tests: whether the last paint was drawn whole at the next even zoom; and the old way
    editing: () => editing, setEditing, cyclePark,
    syncBar: () => syncBar(), setBubbleMode, lightOptions: () => LIGHT_OPTIONS, bubbleOptions: () => bubbleOptions(),
    card: () => ({ ...card }), setCard, CARD_DEFAULT,
  };
})();
