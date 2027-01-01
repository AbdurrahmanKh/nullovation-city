/* ---------- the leaders, living in the city ----------
   Leaders' Hangout, Rounds 1 and 2. Once the Nullovation Cafe is built, the leaders are out in the city as small
   figures, the map's own people in the hair, skin and clothes of their portraits (WalkArt.figure, as on Saturday's
   floats). Each lives its own casual life: mostly inside its building, out of sight ("they might casually enter
   buildings, so no need to render all 21 all the time"), now and then out by its door, round its block, into a
   neighbour's building, or over to the cafe for a seat. One with more going on is out more, and whoever holds a
   position (Gus, Proxima, Quill) is a regular, who comes and goes more often than the rest.
   - While Claude works on its building, a leader goes to its building and stays by its door, pacing, until the work
     stops or it is called for a coffee (Round 2, B1).
   - When a break kicks in at the cafe (Cafe.calls), the leaders in it walk over and sit down.
   - Out on a sidewalk, a leader now and then thinks of its building's next task, "I should <task>", in a think bubble
     (Round 2, B2). At the cafe, what it says shows over its head (Locals.say) beside its face, typed out in its voice.
   - Pointing at one says who it is and what it last said; a click opens a small card like a ghost's, with its buildings
     to open (Round 1, E2).
   They walk the sidewalks and cross at the zebras, as the city's people do, taking a plain crossing only where no zebra
   leads on. They are stepped and drawn with the street (Traffic.step, Traffic.items), so Traffic, Still and the old art
   style take them away as they take the critters; the cafe then shows its talks in its panel instead. Nothing of them
   is kept: where each one is starts afresh with the page. */
const Locals = (() => {
  const R = Math.random, rnd = (a, b) => a + R() * (b - a);
  const W = () => Traffic.walk;
  const SPEED = 0.3, PIC = 30.625;                              // tiles a second on a sidewalk; picture pixels a tile, across
  const CAP = 6;                                                // how many are out for no reason at once
  let all = new Map(), lastPlan = 0, skew = 0, wkey = '';
  const PARTY_P = 1.52, BEAT = 260;                            // at its building's party: its place along the block's loop, in sides, and the beat it waves and hops to
  const clock = () => performance.now() + skew;
  const on = () => typeof Cafe !== 'undefined' && Cafe.built() && ArtStyle.isNew();
  const cafe = () => DB.city.cafe;

  /* ---------- the sidewalks ---------- */
  const side = () => W().side(), per = () => W().per();
  const loopPt = (u, v, p) => W().loopPt(u, v, p);
  const doorP = () => side() * 1.5;                             // the middle of a building's front right side
  const inside = (u, v) => { const [i, j] = loopPt(u, v, doorP()); return [i - 0.6, j]; };
  /* where a block's sidewalk can be crossed, the zebras marked: the people's own crossings, and the plain corners too */
  const crossCache = new Map();
  function crossings(u, v) {
    const key = u + ',' + v;
    if (crossCache.has(key)) return crossCache.get(key);
    const out = [], s = side(), S = WORLD.S, SW = W().SW, a0 = W().lotA0(u), a1 = a0 + S, b0 = W().lotA0(v), b1 = b0 + S;
    const I0 = a0 - SW / 2, I1 = a1 + SW / 2, J0 = b0 - SW / 2, J1 = b1 + SW / 2;
    const add = (li, road, along, e, from, to, u2, v2, p, p2) => out.push({ p, u2, v2, p2, from, to, zebra: MapView.crossMark(li, road, along, e) === 'zebra' });
    if (v > 0) { const J = W().lotA0(v - 1) + S + SW / 2; for (const [e, iz] of [[0, a0 + 0.23], [1, a1 - 0.23]]) add(u, v, true, e, [iz, J0], [iz, J], u, v - 1, iz - I0, 2 * s + (I1 - iz)); }
    if (v < WORLD.NV - 1) { const J = W().lotA0(v + 1) - SW / 2; for (const [e, iz] of [[0, a0 + 0.23], [1, a1 - 0.23]]) add(u, v + 1, true, e, [iz, J1], [iz, J], u, v + 1, 2 * s + (I1 - iz), iz - I0); }
    if (u > 0) { const I = W().lotA0(u - 1) + S + SW / 2; for (const [e, jz] of [[0, b0 + 0.23], [1, b1 - 0.23]]) add(v, u, false, e, [I0, jz], [I, jz], u - 1, v, 3 * s + (J1 - jz), s + (jz - J0)); }
    if (u < WORLD.NU - 1) { const I = W().lotA0(u + 1) - SW / 2; for (const [e, jz] of [[0, b0 + 0.23], [1, b1 - 0.23]]) add(v, u + 1, false, e, [I1, jz], [I, jz], u + 1, v, s + (jz - J0), 3 * s + (J1 - jz)); }
    crossCache.set(key, out);
    return out;
  }
  /* the shorter way round a block's loop from p to q, as a signed distance */
  const round = (p, q) => { const P = per(); let d = (((q - p) % P) + P) % P; if (d > P / 2) d -= P; return d; };
  /* The crossings from one block to another: the fewest, a zebra counting less than a plain corner. */
  function route(u, v, u2, v2) {
    if (u === u2 && v === v2) return [];
    const key = (a, b) => a + ',' + b, best = new Map([[key(u, v), 0]]), from = new Map(), open = [[0, u, v]];
    while (open.length) {
      open.sort((a, b) => a[0] - b[0]);
      const [c, a, b] = open.shift();
      if (a === u2 && b === v2) break;
      if (c > best.get(key(a, b))) continue;
      for (const x of crossings(a, b)) {
        const k = key(x.u2, x.v2), n = c + (x.zebra ? 1 : 2.6);
        if (!best.has(k) || n < best.get(k)) { best.set(k, n); from.set(k, { a, b, x }); open.push([n, x.u2, x.v2]); }
      }
    }
    const out = [];
    for (let k = key(u2, v2); from.has(k); k = key(from.get(k).a, from.get(k).b)) out.unshift(from.get(k).x);
    return out;
  }

  /* ---------- the cafe's own ground, in its picture's pixels ---------- */
  const scene = () => Cafe.scene();
  const fx = x => (cafe().flip ? scene().w - x : x);
  function picWorld(x, y) { const [X, Y] = MapView.plotTop(cafe().plot.u, cafe().plot.v), s = scene(); return [X - 64 + fx(x) / 2, Y + 64 - s.h / 2 + y / 2]; }
  /* where a point of its ground is in the city's tiles, for its place among the figures */
  function picDeep(x, y) {
    const s = scene(), p = (fx(x) - 127.5) / PIC, q = (y - (s.h - 129.5)) / (PIC / 2), k = v => clamp(v, 0.02, 3.98);
    return [W().lotA0(cafe().plot.u) + k((p + q) / 2), W().lotA0(cafe().plot.v) + k((q - p) / 2)];
  }
  /* the sidewalk's front corner, where one steps on to its ground, in its picture's pixels */
  const corner = () => { const s = scene(), ab = WORLD.S + W().SW / 2; return [127.5, (s.h - 129.5) + 2 * ab * (PIC / 2)]; };
  const STANDS = [[0, 0], [-15, 7], [15, 7], [-26, -3], [27, 0], [2, 13]];       // round the picture's own standing spot
  const spots = () => { const s = scene(); return s.seats.map((q, k) => ({ k, seat: true, x: q[0], y: q[1], gy: q[2], face: q[3], table: q[4], back: q[5] === 'back' }))
    .concat(STANDS.map(([dx, dy], k) => ({ k: s.seats.length + k, seat: false, x: s.stand[0][0] + dx, y: s.stand[0][1] + dy, gy: s.stand[0][1] + dy }))); };
  const taken = () => new Set([...all.values()].filter(L => L.spot != null).map(L => L.spot));
  function freeSpot(wantSeat = true) {
    const used = taken(), free = spots().filter(q => !used.has(q.k));
    const seats = free.filter(q => q.seat);
    return (wantSeat && seats.length ? seats[Math.floor(R() * seats.length)] : free.find(q => !q.seat) || seats[0]) || null;
  }

  /* ---------- a leader ---------- */
  const homes = l => leaderProjects(l).filter(p => p.plot);
  const regular = l => positionsOf(l).length > 0;
  /* how much is going on in its buildings, 0 to 1: the week's work there, as the street's crowds weigh it */
  const busy = l => Math.min(1, Math.max(0, ...homes(l).map(p => Traffic.busyness(p))));
  const eager = l => (regular(l) ? 1 : 0.3 + 0.7 * busy(l));
  const working = l => homes(l).find(p => typeof ClaudeWork !== 'undefined' && ClaudeWork.mapStatus(p).working > 0) || null;
  function fresh(l, now) {
    const h = homes(l)[0];
    return { id: l.id, where: 'in', at: h ? { u: h.plot.u, v: h.plot.v } : null, legs: [], pos: null, hd: [0, 1], walked: 0, alpha: 0, fade: 0, spot: null, goal: 'in', sp: SPEED * rnd(0.9, 1.12),
      wake: now + rnd(4, 150) * 1000 / eager(l), until: 0, thinkAt: now + rnd(8, 40) * 1000, think: null, talking: false, box: null, hurry: 1 };
  }
  const outdoors = L => L.where === 'loop' || L.where === 'line';
  const atCafe = L => L.where === 'pic' || (L.where === 'in' && !L.at);
  const settled = L => L.where === 'pic' && !L.legs.length && L.spot != null;

  /* ---------- legs: what a leader walks next ---------- */
  const loopLeg = (u, v, p, q) => ({ t: 'loop', u, v, p, d: round(p, q), len: Math.abs(round(p, q)) });
  const lineLeg = (a, b, o = {}) => ({ t: 'line', a, b, len: Math.hypot(b[0] - a[0], b[1] - a[1]) || 0.001, ...o });
  const picLeg = (a, b, o = {}) => ({ t: 'pic', a, b, len: (Math.hypot(b[0] - a[0], (b[1] - a[1]) * 2) || 0.5) / PIC, ...o });
  /* out of wherever it is, on to a sidewalk: returns the block and place on its loop it will stand at */
  function stepOut(L, legs) {
    if (L.where === 'loop') return { u: L.u, v: L.v, p: L.p };
    if (L.where === 'pic' || !L.at) {                            // from its seat, or from inside the cafe
      const s = scene(), c = cafe().plot, w = s.walk, from = L.where === 'pic' && L.pos ? [L.pos.x, L.pos.y] : w[2];
      if (L.where !== 'pic') legs.push({ t: 'show', pic: w[2] });
      legs.push(picLeg(from, w[2]), picLeg(w[2], w[1]), picLeg(w[1], w[0]), picLeg(w[0], corner(), { leave: true }));
      return { u: c.u, v: c.v, p: 2 * side() };
    }
    const { u, v } = L.at, door = loopPt(u, v, doorP());       // out of a building's door
    legs.push({ t: 'show', tile: inside(u, v) }, lineLeg(inside(u, v), door, { fadeIn: true }));
    return { u, v, p: doorP() };
  }
  function walkTo(L, legs, at, u2, v2, p2) {
    let { u, v, p } = at;
    for (const x of route(u, v, u2, v2)) {
      legs.push(loopLeg(u, v, p, x.p), lineLeg(x.from, x.to));
      u = x.u2; v = x.v2; p = x.p2;
    }
    legs.push(loopLeg(u, v, p, p2));
    return { u, v, p: p2 };
  }
  function start(L, legs, goal) { L.legs = legs; L.goal = goal; L.until = 0; L.pace = null; if (L.spot != null && goal !== 'cafe') L.spot = null; }
  /* into a building, out of sight */
  function goInside(L, u, v) {
    const legs = [], at = stepOut(L, legs);
    walkTo(L, legs, at, u, v, doorP());
    legs.push(lineLeg(loopPt(u, v, doorP()), inside(u, v), { fadeOut: true }), { t: 'hide', at: { u, v } });
    start(L, legs, 'in');
  }
  function goHome(L, l) {
    const h = working(l) || homes(l)[0];
    if (h) goInside(L, h.plot.u, h.plot.v); else goCafe(L, true);     // no building of its own: the cafe is its place
  }
  /* to the cafe: a seat, or a place to stand; `inside`, out of sight behind its glass */
  function goCafe(L, inside = false) {
    if (L.where === 'pic' && L.spot != null && !inside) { L.goal = 'cafe'; return true; }
    const q = inside ? null : freeSpot();
    if (!inside && !q) return false;
    const legs = [], s = scene(), c = cafe().plot, w = s.walk;
    if (L.where !== 'pic' && !(L.where === 'in' && !L.at)) {
      const at = stepOut(L, legs);
      walkTo(L, legs, at, c.u, c.v, 2 * side());
      legs.push(picLeg(corner(), w[0], { enter: true }), picLeg(w[0], w[1]), picLeg(w[1], w[2]));
    } else if (L.where !== 'pic') legs.push({ t: 'show', pic: w[2] });
    const from = L.where === 'pic' && L.pos ? [L.pos.x, L.pos.y] : w[2];
    if (inside) { if (L.where === 'pic') legs.push(picLeg(from, w[2])); legs.push({ t: 'hide', at: null }); start(L, legs, 'in'); return true; }
    legs.push(picLeg(from, [q.x, q.gy], { sit: q.k }));
    start(L, legs, 'cafe'); L.spot = q.k;
    return true;
  }
  /* by its building's door, pacing, while Claude works there */
  function goWork(L, p) {
    const legs = [], at = stepOut(L, legs);
    walkTo(L, legs, at, p.plot.u, p.plot.v, doorP() + 0.5);
    start(L, legs, 'work'); L.work = p.id;
  }
  function stroll(L, l) {
    const legs = [], at = stepOut(L, legs), far = rnd(2.5, 7) * (R() < 0.5 ? -1 : 1);
    legs.push(loopLeg(at.u, at.v, at.p, at.p + far));
    if (far > per() / 2 || far < -per() / 2) legs[legs.length - 1].d = far, legs[legs.length - 1].len = Math.abs(far);
    start(L, legs, 'stroll');
  }
  /* now and then, into a neighbour's building for a while */
  function visit(L, l) {
    const here = L.at || (L.where === 'loop' ? { u: L.u, v: L.v } : null);
    if (!here) return false;
    const near = DB.projects.filter(p => p.plot && Math.abs(p.plot.u - here.u) + Math.abs(p.plot.v - here.v) <= 2 && !(p.plot.u === here.u && p.plot.v === here.v));
    if (!near.length) return false;
    const p = near[Math.floor(R() * near.length)];
    goInside(L, p.plot.u, p.plot.v); L.goal = 'visit';
    return true;
  }

  /* ---------- each one's next thing ---------- */
  function decide(L, l, now, outNow) {
    const called = Cafe.calls(l.id), moving = L.legs.length > 0;
    if (called) {                                               // a break: over to the cafe, and sat down
      L.hurry = Cafe.hurried() ? 2.4 : 1.25;
      if (L.goal !== 'cafe' || (!moving && L.where !== 'pic')) { if (!goCafe(L)) L.hurry = 1; }
      L.until = 0;
      return;
    }
    L.hurry = 1;
    if (moving) return;
    const job = working(l);
    if (job) {                                                  // Claude works on its building: there it stays, by its door
      if (L.goal !== 'work' || L.work !== job.id) goWork(L, job);
      return;
    }
    if (L.goal === 'work') { goHome(L, l); return; }
    if (L.where === 'in') {
      if (now < L.wake || outNow >= CAP) return;
      const r = R(), coffee = regular(l) ? 0.6 : 0.2 + 0.25 * busy(l);
      if (r < coffee && goCafe(L)) { L.until = now + rnd(40, 110) * 1000; return; }
      if (r > 0.86 && L.at && visit(L, l)) return;
      if (L.at) stroll(L, l); else { L.wake = now + rnd(30, 90) * 1000; }
      return;
    }
    if (!L.until) L.until = now + (L.where === 'pic' ? rnd(35, 110) : rnd(3, 9)) * 1000;      // sat down, or stopped on the sidewalk
    if (now < L.until) return;
    L.until = 0;
    if (L.where === 'pic') { goHome(L, l); return; }
    if (L.goal === 'stroll' && R() < 0.45) { stroll(L, l); return; }        // on round the block a little more
    goHome(L, l);
  }
  function plan(now) {
    const ids = new Set(DB.leaders.map(l => l.id));
    for (const id of [...all.keys()]) if (!ids.has(id)) all.delete(id);
    let outNow = [...all.values()].filter(L => L.where !== 'in' && L.goal !== 'work' && !Cafe.calls(L.id)).length;
    for (const l of DB.leaders) {
      if (!all.has(l.id)) all.set(l.id, fresh(l, now));
      const L = all.get(l.id), was = L.where;
      if (L.where === 'in' && L.at && !homes(l).some(p => p.plot.u === L.at.u && p.plot.v === L.at.v) && L.goal !== 'visit') { const h = homes(l)[0]; L.at = h ? { u: h.plot.u, v: h.plot.v } : null; }
      decide(L, l, now, outNow);
      if (was === 'in' && L.legs.length) outNow++;
    }
  }

  /* ---------- moving ---------- */
  function arrive(L, leg, now) {
    if (leg.t === 'loop') { L.p = (((leg.p + leg.d) % per()) + per()) % per(); }
    if (leg.fadeOut) { L.alpha = 0; }
    if (leg.sit != null) { L.spot = leg.sit; }
  }
  function advance(L, dt, now) {
    let left = L.sp * L.hurry * dt;
    while (left > 0 && L.legs.length) {
      const leg = L.legs[0];
      if (leg.t === 'show') { L.legs.shift(); L.alpha = 0; L.fade = 1; if (leg.pic) { L.where = 'pic'; L.pos = { x: leg.pic[0], y: leg.pic[1] }; } else { L.where = 'line'; L.pos = { i: leg.tile[0], j: leg.tile[1] }; } continue; }
      if (leg.t === 'hide') { L.legs.shift(); L.where = 'in'; L.at = leg.at; L.pos = null; L.box = null; L.spot = null; L.alpha = 0; L.wake = now + rnd(35, 170) * 1000 / eager(getLeader(L.id) || { id: L.id }); continue; }
      if (leg.k == null) leg.k = 0;
      const step = Math.min(left, leg.len - leg.k);
      leg.k += step; left -= step; L.walked += step;
      const f = leg.len ? leg.k / leg.len : 1;
      if (leg.t === 'loop') {
        L.where = 'loop'; L.u = leg.u; L.v = leg.v; L.p = leg.p + leg.d * f;
        const a = loopPt(leg.u, leg.v, L.p), b = loopPt(leg.u, leg.v, L.p + Math.sign(leg.d || 1) * 0.05);
        L.pos = { i: a[0], j: a[1] }; L.hd = [b[0] - a[0], b[1] - a[1]];
      } else if (leg.t === 'line') {
        L.where = 'line'; L.pos = { i: leg.a[0] + (leg.b[0] - leg.a[0]) * f, j: leg.a[1] + (leg.b[1] - leg.a[1]) * f }; L.hd = [leg.b[0] - leg.a[0], leg.b[1] - leg.a[1]];
        if (leg.fadeIn) L.alpha = Math.min(1, f * 1.6);
        if (leg.fadeOut) L.alpha = Math.max(0, 1 - f * 1.4);
      } else {
        L.where = 'pic'; L.pos = { x: leg.a[0] + (leg.b[0] - leg.a[0]) * f, y: leg.a[1] + (leg.b[1] - leg.a[1]) * f };
        const dx = (leg.b[0] - leg.a[0]) / PIC * (cafe().flip ? -1 : 1), dy = (leg.b[1] - leg.a[1]) / (PIC / 2);
        L.hd = [(dx + dy) / 2, (dy - dx) / 2];
      }
      if (leg.k >= leg.len - 1e-9) {
        L.legs.shift(); arrive(L, leg, now);
        if (leg.leave) { const c = cafe().plot; L.where = 'loop'; L.u = c.u; L.v = c.v; L.p = 2 * side(); const a = loopPt(c.u, c.v, L.p); L.pos = { i: a[0], j: a[1] }; }
      }
    }
    if (L.fade) { L.alpha = Math.min(1, L.alpha + dt / 0.5); if (L.alpha >= 1) L.fade = 0; }
    else if (L.where !== 'in' && !(L.legs[0] && (L.legs[0].fadeIn || L.legs[0].fadeOut))) L.alpha = Math.min(1, L.alpha + dt / 0.5);
    /* by its door while Claude works: a few steps one way, a few back, hands behind its back */
    if (!L.legs.length && L.goal === 'work' && L.where === 'loop') {
      if (!L.pace || now > L.pace.until) { const to = doorP() + (L.pace && L.pace.to > doorP() ? -0.55 : 0.55); L.pace = { to, until: now + rnd(2.5, 6) * 1000 }; L.legs = [Object.assign(loopLeg(L.u, L.v, L.p, to), { pace: true })]; }
    }
  }
  function step(dt, t) {
    if (!on()) { if (all.size) { all = new Map(); hideBubbles(); closeCard(); } return; }
    const key = [WORLD.NU, WORLD.NV, WORLD.OU, WORLD.OV, cafe().plot.u, cafe().plot.v, cafe().flip].join();
    if (key !== wkey) { wkey = key; crossCache.clear(); all = new Map(); hideBubbles(); closeCard(); }   // the map or the cafe moved: everyone starts afresh
    const now = clock();
    if (now - lastPlan > 900) { lastPlan = now; plan(now); Cafe.tick(now); }
    for (const L of all.values()) {
      const was = L.party;
      L.party = Celebrate.hosted(L.id);
      if (was && !L.party && L.where !== 'in') { L.alpha = 0; L.fade = 1; }      // back to where it was
    }
    for (const L of all.values()) if (L.legs.length || L.fade || (L.goal === 'work' && L.where === 'loop')) advance(L, dt, now);
    think(now);
    if (card) placeCard();
  }

  /* ---------- on the map ---------- */
  const worldOf = L => (L.pos.x != null ? picWorld(L.pos.x, L.pos.y) : MapView.tileToWorld(L.pos.i, L.pos.j));
  function frameOf(L, l, now) {
    const moving = L.legs.length > 0 && L.legs[0].t !== 'show';
    if (moving) return (L.legs[0].pace ? 'pace' : 'w') + (Math.floor(L.walked / 0.08) % 4);
    if (L.talking) return Math.floor(now / 260) % 2 ? 'talkL' : 'talkR';
    return L.goal === 'work' ? 'hands' : 0;
  }
  function draw(g, L, l, x, y, now, seat) {
    const hd = L.hd, back = !seat && hd[0] + hd[1] < 0, flip = seat ? seat.face * (cafe().flip ? -1 : 1) < 0 : hd[0] - hd[1] < 0;
    const sitting = seat && seat.seat && !L.legs.length;
    const img = WalkArt.figure(l, sitting ? 'sit' : frameOf(L, l, now), flip, back);
    const hop = L.talking && sitting && Math.floor(now / 260) % 2 ? 0.5 : 0;
    g.globalAlpha = L.alpha;
    if (!sitting) ArtStyle.shadow(g, x, y, 7);
    ArtStyle.put(g, img, x, y - hop);
    g.globalAlpha = 1;
  }
  /* The leader of a building whose attack is over, at its party (The Attack Celebration, Round 1, P5): on the grass by its
     door, two waves, then two hops, wherever else it was. */
  function partying(L, l) {
    const { p, t0, until } = L.party, [i, j] = loopPt(p.plot.u, p.plot.v, PARTY_P * side()), [x, y] = MapView.tileToWorld(i - 0.5, j);
    const now = performance.now(), b = Math.floor(now / BEAT) % 8, up = b > 4 && b % 2 === 1, frame = b < 4 ? 'wave' + (b % 2) : up ? 'up' : 0;
    const a = clamp(Math.min(now - t0, until - now) / 600, 0, 1);
    L.box = { x0: x - 4, x1: x + 4, y0: y - 12, y1: y + 2 };
    return { kind: 'leader', party: true, i: i + 0.12, j: j + 0.12, key: i + j + 0.3, box: L.box, draw: g => {
      g.globalAlpha = a; ArtStyle.shadow(g, x, y, 7); ArtStyle.put(g, WalkArt.figure(l, frame), x, y - (up ? 1.5 : 0)); g.globalAlpha = 1;
    } };
  }
  /* the leaders on the sidewalks, among the street's people */
  function items() {
    if (!on()) return [];
    const out = [], now = clock();
    for (const L of all.values()) {
      if (!L.party && (L.where === 'in' || !L.pos || L.pos.x != null)) continue;
      const l = getLeader(L.id); if (!l) continue;
      if (L.party) { out.push(partying(L, l)); continue; }
      const [x, y] = MapView.tileToWorld(L.pos.i, L.pos.j);
      L.box = { x0: x - 4, x1: x + 4, y0: y - 12, y1: y + 2 };
      out.push({ kind: 'leader', i: L.pos.i, j: L.pos.j, key: L.pos.i + L.pos.j, box: L.box, draw: g => draw(g, L, l, x, y, now, null) });
    }
    return out;
  }
  /* those on the cafe's own ground: walking in, standing, or on its stools, each before or after its own table */
  function cafeItems() {
    if (!on()) return [];
    const out = [], now = clock(), sp = spots(), s = scene();
    for (const L of all.values()) {
      if (L.where !== 'pic' || !L.pos || L.party) continue;
      const l = getLeader(L.id); if (!l) continue;
      const q = !L.legs.length && L.spot != null ? sp[L.spot] : null;
      const [x, y] = q && q.seat ? picWorld(q.x, q.y + 3) : picWorld(L.pos.x, L.pos.y);
      let [i, j] = picDeep(L.pos.x, q ? q.gy : L.pos.y), dz = 0;
      if (q && q.seat) { [i, j] = picDeep(...s.pieces['table' + q.table].ground); dz = q.back ? -0.05 : 0.05; }
      L.box = { x0: x - 4, x1: x + 4, y0: y - 12, y1: y + 2 };
      out.push({ kind: 'leader', i, j, key: i + j + dz, box: L.box, draw: g => draw(g, L, l, x, y, now, q) });
    }
    return out;
  }
  /* The leader under a point of the map, in world pixels; the one in front wins. */
  function at(wx, wy) {
    if (!on() || !Traffic.active()) return null;
    let best = null;
    for (const L of all.values()) {
      const b = L.box; if (!L.party && (L.where === 'in' || L.alpha < 0.5) || !b) continue;
      if (wx >= b.x0 - 1 && wx <= b.x1 + 1 && wy >= b.y0 - 1 && wy <= b.y1 + 1 && (!best || b.y1 > best.box.y1)) best = L;
    }
    return best;
  }
  function words(L) {
    const l = getLeader(L.id); if (!l) return '';
    const leads = leaderProjects(l).map(p => p.name), last = Cafe.lastLine(l.id);
    return leaderName(l) + (l.role ? ', ' + l.role : '') + (leads.length ? ': ' + joinAnd(leads) : '') + (last ? '. \u201C' + cutWord(last, 70) + '\u201D' : '');
  }
  const joinAnd = a => (a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]);

  /* ---------- what one says or thinks, over its head ---------- */
  let sayEl = null, thinkEl = null, saying = null, typer = null;
  const SAY_FACE = 48;                                         // as on the status card
  function els() {
    if (sayEl) return;
    sayEl = h('div', { id: 'loSay', class: 'lo-say', role: 'status', hidden: true }, h('span', { class: 'lo-face', id: 'loSayFace' }), h('div', { class: 'lo-words' }, h('b', { class: 'lo-who', id: 'loSayWho', dir: 'auto' }), h('span', { class: 'lo-text', id: 'loSayText', dir: 'auto' })));
    thinkEl = h('div', { id: 'loThink', class: 'lo-think', 'aria-hidden': 'true', hidden: true }, h('span', { class: 'lo-text', dir: 'auto' }), h('i', { class: 'lo-dot d1' }), h('i', { class: 'lo-dot d2' }));
    $('#overlay').append(sayEl, thinkEl);
  }
  /* One says a line at the cafe: its face beside the words, bobbing while they type out over its head in its voice. Returns how long the words take to land. */
  function say(id, text, key) {
    els();
    const L = all.get(id), l = getLeader(id);
    for (const q of all.values()) q.talking = false;
    if (!L || !l) { saying = null; sayEl.hidden = true; return 0; }
    L.talking = true; saying = { id, key };
    $('#loSayFace').replaceChildren(Leaders.face(l, SAY_FACE));
    $('#loSayWho').textContent = leaderName(l); $('#loSayWho').style.color = l.color;
    $('#loSayText').textContent = text;
    sayEl.hidden = false; sayEl.style.setProperty('--ld', l.color);
    place();
    if (!typer) typer = News.typer('#loSayText', '#loSayFace .ld-face');
    typer.speak('cafe:' + key, 'ld:' + id);
    const speed = typeof Sound !== 'undefined' && Sound.voices ? Sound.voices.speed('ld:' + id) : 1;
    return Motion.still() ? 0 : Math.min(3000, text.length * 26 / speed);
  }
  function hush() {
    for (const q of all.values()) q.talking = false;
    saying = null;
    if (typer) typer.hush();
    if (sayEl) sayEl.hidden = true;
  }
  function hideBubbles() { hush(); thinking = null; if (thinkEl) thinkEl.hidden = true; }
  /* "I should <its building's next task>", now and then, over one out on a sidewalk */
  let thinking = null;
  const THINK_MS = 5200, THINK_CHARS = 46;
  function thought(l) {
    const tasks = homes(l).map(p => nextTask(p)).filter(Boolean);
    if (!tasks.length) return '';
    const t = tasks[Math.floor(R() * tasks.length)].text.trim();
    return 'I should ' + cutWord(/^[A-Z][a-z]/.test(t) ? t[0].toLowerCase() + t.slice(1) : t, THINK_CHARS).replace(/[.!]+$/, '');
  }
  function think(now) {
    els();
    if (thinking && (now > thinking.until || !all.get(thinking.id) || !outdoors(all.get(thinking.id)) || all.get(thinking.id).party)) { thinking = null; thinkEl.hidden = true; }
    if (thinking || saying) return;
    for (const L of all.values()) {
      if (!outdoors(L) || L.party || now < L.thinkAt || L.alpha < 1 || Cafe.calls(L.id)) continue;
      L.thinkAt = now + rnd(35, 90) * 1000;
      const l = getLeader(L.id), text = l && visible(L) ? thought(l) : '';
      if (!text) continue;
      thinking = { id: L.id, until: now + THINK_MS };
      $('.lo-text', thinkEl).textContent = text;
      thinkEl.hidden = false;
      place();
      return;
    }
  }
  /* whether one is in view, close enough for words over its head to be read */
  const NEAR_Z = 2;
  function visible(L, z = NEAR_Z) {
    if (!L.box) return false;
    const c = MapView.camState(), [x, y] = MapView.worldCss((L.box.x0 + L.box.x1) / 2, L.box.y0), wrap = $('#mapWrap');
    return c.z / c.dpr >= z - 1e-6 && x > 30 && y > 40 && x < wrap.clientWidth - 30 && y < wrap.clientHeight - 20;
  }
  function over(el, L) {
    if (!L || !L.box || (L.where === 'in' && !L.party)) { el.style.visibility = 'hidden'; return; }
    const [x, y] = MapView.worldCss((L.box.x0 + L.box.x1) / 2, L.box.y0), wrap = $('#mapWrap');
    el.style.visibility = visible(L) ? '' : 'hidden';
    const w = el.offsetWidth, hh = el.offsetHeight, left = clamp(x - w / 2, 6, Math.max(6, wrap.clientWidth - w - 6));
    el.style.transform = `translate(${Math.round(left)}px, ${Math.round(Math.max(4, y - hh - 8))}px)`;
    el.style.setProperty('--tail', Math.round(clamp(x - left, 12, w - 12)) + 'px');
  }
  /* placed again with every drawing of the map */
  function place() {
    if (saying && sayEl && !sayEl.hidden) over(sayEl, all.get(saying.id));
    if (thinking && thinkEl && !thinkEl.hidden) over(thinkEl, all.get(thinking.id));
  }

  /* ---------- its card: who it is, its buildings to open, and what it last said (Round 1, E2) ---------- */
  let card = null, cardL = null;
  function open(L) {
    const l = getLeader(L.id); if (!l) return;
    MapView.deselect(); Wheel.close(); if (typeof Ghosts !== 'undefined') Ghosts.closeCard();
    if (!card) { card = h('div', { id: 'localCard', class: 'ghost-card local-card', role: 'dialog', 'aria-label': 'Leader' }); $('#overlay').append(card); }
    cardL = L;
    const leads = leaderProjects(l), last = Cafe.lastLine(l.id), next = thought(l);
    const kids = leads.map(p => h('button', { class: 'btn btn-small lcd-go', type: 'button', title: 'Go to ' + p.name, onclick: () => { closeCard(); MapView.select(p.id); } }, iconEl('door', 14, '#FFC2DD'), h('bdi', null, p.name)));
    card.replaceChildren(...[
      h('button', { class: 'icon-btn gc-close', type: 'button', 'aria-label': 'Close', html: iconSvg('close', 14), onclick: () => closeCard() }),
      h('div', { class: 'lcd-head' }, Leaders.face(l, 40), h('div', null, h('h2', { class: 'gc-task lcd-name', dir: 'auto', style: 'color:' + l.color }, leaderName(l)), h('p', { class: 'gc-project', dir: 'auto' }, l.role || positionsOf(l).map(id => positionOf(id).name).join(', ')))),
      last ? h('p', { class: 'lcd-said', dir: 'auto' }, '\u201C' + last + '\u201D') : null,
      !last && next && outdoors(L) ? h('p', { class: 'lcd-said lcd-thinks', dir: 'auto' }, next + '.') : null,
      h('div', { class: 'gc-actions lcd-leads' }, ...(kids.length ? kids : [h('span', { class: 'lcd-none' }, 'Leads no building.')])),
      h('span', { class: 'gc-tail', 'aria-hidden': 'true', html: iconSvg('tail', 18) })].filter(Boolean));
    card.style.setProperty('--gc-glow', l.color);
    card.hidden = false;
    placeCard();
    ($('.lcd-go', card) || $('.gc-close', card)).focus({ preventScroll: true });
    MapView.invalidate();
  }
  function placeCard() {
    if (!card || !cardL) return;
    if (!cardL.box || (cardL.where === 'in' && !cardL.party)) { closeCard(); return; }
    const b = cardL.box, [cx, cy] = MapView.worldCss((b.x0 + b.x1) / 2, b.y0);
    const wrap = $('#mapWrap'), cw = card.offsetWidth, ch = card.offsetHeight;
    const left = clamp(cx - cw / 2, 8, Math.max(8, wrap.clientWidth - cw - 8)), top = Math.max(8, cy - ch - 12);
    card.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`;
    const tail = $('.gc-tail', card);
    if (tail) tail.style.left = Math.round(clamp(cx - left, 14, cw - 14) - 6) + 'px';
  }
  function closeCard() {
    const had = !!cardL;
    cardL = null;
    if (card) card.hidden = true;
    return had;
  }

  return {
    on, step, items, cafeItems, at, words, open, closeCard, cardOpen: () => !!cardL, cardOf: () => cardL, place, say, hush,
    /* for the cafe: who has sat down, and one brought there at once when a break will not wait */
    seated: ids => ids.every(id => { const L = all.get(id); return L && settled(L); }),
    summon(ids) {
      for (const id of ids) {
        const L = all.get(id); if (!L || settled(L)) continue;
        const q = L.spot != null ? spots()[L.spot] : freeSpot(); if (!q) continue;
        L.legs = []; L.where = 'pic'; L.pos = { x: q.x, y: q.gy }; L.spot = q.k; L.goal = 'cafe'; L.alpha = 0; L.fade = 1; L.until = 0; L.at = null;
      }
    },
    release(ids, now = clock()) { for (const id of ids) { const L = all.get(id); if (L && L.where === 'pic') L.until = now + rnd(12, 45) * 1000; } },
    showing: () => on() && Traffic.active(),
    _test: {
      list: () => [...all.values()].map(L => ({ id: L.id, where: L.where, goal: L.goal, legs: L.legs.length, spot: L.spot, alpha: L.alpha, pos: L.pos ? { ...L.pos } : null, box: L.box ? { ...L.box } : null, at: L.at ? { ...L.at } : null, talking: L.talking, party: !!L.party })),
      ahead: ms => { skew += ms; }, plan: () => { lastPlan = 0; },
      send: (id, what) => { const L = all.get(id), l = getLeader(id); if (!L || !l) return false; if (what === 'cafe') return goCafe(L); if (what === 'home') goHome(L, l); else if (what === 'stroll') stroll(L, l); else if (what === 'think') L.thinkAt = 0; return true; },
      route, crossings, thought: id => thought(getLeader(id)), thinking: () => (thinking ? { ...thinking, text: $('.lo-text', thinkEl).textContent } : null), saying: () => (saying ? { ...saying } : null),
      speed: k => { for (const L of all.values()) L.sp = SPEED * k; },
    },
  };
})();
