/* Traffic: cars, a small bus, and delivery drones on the streets, people on the sidewalks, Claude's drones round a building it works on,
   and a street party's crowd, drones and watching bus when a milestone is finished (Celebrations, Round 1, S2).
   Everything steps in whole map pixels, calmly. The city is busiest around the buildings you
   worked on recently, and a building left alone goes quiet around it. */
const Traffic = (() => {
  const KEY = 'nullovation-city:traffic';
  let on = (() => { try { return localStorage.getItem(KEY) !== '0'; } catch (e) { return true; } })();
  const SW = 0.3, LANE = 0.35, CAR_GAP = 0.9;
  const HEADS = { 'i+': [1, 0], 'i-': [-1, 0], 'j+': [0, 1], 'j-': [0, -1] };
  const rightOf = h => { const [a, b] = HEADS[h]; return [-b, a]; };
  const keyOf = v => Object.keys(HEADS).find(k => HEADS[k][0] === v[0] && HEADS[k][1] === v[1]);
  const R = Math.random;
  const pickW = list => { let s = 0; for (const x of list) s += x[1]; let r = R() * s; for (const x of list) if ((r -= x[1]) < 0) return x[0]; return list.length ? list[list.length - 1][0] : null; };
  let NU = 0, NV = 0, wkey = '', ready = false, cars = [], people = [], riders = [], drones = [], busy = new Map(), weights = new Map(), seats = new Map();
  let last = 0, lastDraw = 0, lastW = 0;
  ArtStyle.onChange(() => { ready = false; });                     // another art style: the street starts afresh, with its drones and their jobs
  const S = () => WORLD.S, PITCH = () => WORLD.PITCH;
  const roadC = r => r * WORLD.PITCH + WORLD.GAP / 2;          // a road's centre line, in tiles
  const lotA0 = u => WORLD.MARGIN + u * WORLD.PITCH;           // a lot's first tile
  const SIDE = () => WORLD.S + SW, PER = () => SIDE() * 4;     // a block's sidewalk loop

  /* ---------- how busy each plot is: recent work draws people and cars ---------- */
  /* How busy a building is: everything that happened to it this week, each thing fading over seven days,
     plus a little for being touched today. 0 is idle, near 1 is a busy week. */
  function busyness(p, now = Date.now()) {
    const WEEK = 7 * 864e5;
    let score = 0;
    for (const e of p.activity || []) { if (isOverdueLine(e)) continue; const age = now - e.at; if (age >= 0 && age < WEEK) score += 1 - age / WEEK; }   // a task going overdue is nothing done (0.1.69)
    const t = Math.max(p.updatedAt || 0, (p.urgency && p.urgency.lastWorked) || 0);
    if (now - t < 864e5) score += 1.5;
    return 1 - Math.exp(-score / 5);
  }
  function refreshWeights(now = Date.now()) {
    weights = new Map();
    const lay = MapView.layout();
    for (let u = 0; u < NU; u++) for (let v = 0; v < NV; v++) {
      const p = lay.get(u + ',' + v);
      weights.set(u + ',' + v, p ? 0.03 + 0.97 * busyness(p, now) : 0.1);   // parks: a few people pass through and sit
    }
  }
  const BUSY = 0.3;                                             // at or above this, a building draws its own crowd
  /* The crowd size and who is out are the city's settings (DB.city), so they travel with it. */
  const CROWD_PER = { none: 0, small: 8, medium: 14, large: 20 }, CEILING = 150;
  const wAt = (u, v) => (u < 0 || v < 0 || u >= NU || v >= NV) ? 0 : (weights.get(u + ',' + v) ?? 0);
  /* Which project stands where: the map makes its layout anew each time it is asked, so a step asks once and every
     walker reads that (Traffic Too Heavy, Round 1, B1; until then each walker asked, 60 times a second). */
  let layNow = null;
  const projectAt = (u, v) => (layNow || MapView.layout()).get(u + ',' + v) || null;

  /* ---------- cars and the bus ---------- */
  const edgeLots = (ri, rj, h) => {                            // the two lots a street segment runs between
    if (h === 'i+') return [[ri, rj - 1], [ri, rj]];
    if (h === 'i-') return [[ri - 1, rj - 1], [ri - 1, rj]];
    if (h === 'j+') return [[ri - 1, rj], [ri, rj]];
    return [[ri - 1, rj - 1], [ri, rj - 1]];
  };
  const edgeW = (ri, rj, h) => 0.08 + 2 * edgeLots(ri, rj, h).reduce((s, [u, v]) => s + wAt(u, v), 0);
  const validEdge = (ri, rj, h) => { const [a, b] = HEADS[h]; const ti = ri + a, tj = rj + b; return ti >= 0 && tj >= 0 && ti <= NU && tj <= NV; };
  /* Saturday's parade (46-parade.js) has the avenue in front: until it ends no car turns into it, nor into the last
     stretch of a street that leads to it, where the only way on is the avenue. */
  const closed = (ri, rj, h) => typeof Parade !== 'undefined' && Parade.on() && (h[0] === 'i' ? rj === NV : h === 'j+' && rj === NV - 1);
  const openEdge = (ri, rj, h) => validEdge(ri, rj, h) && !closed(ri, rj, h);
  const onAvenue = c => closed(c.ri, c.rj, c.h);
  /* Whether every car and bus is off it; one told to turn into it picks again. Waited for too long, those left drive
     on from another street. */
  function avenueClear(hurry = false) {
    for (const c of cars) if (c.next && !onAvenue(c)) { const [a, b] = HEADS[c.h]; if (closed(c.ri + a, c.rj + b, c.next)) c.next = null; }
    if (hurry) cars = cars.map(c => (onAvenue(c) ? spawnCar(c.type) : c)).filter(Boolean);
    return !cars.some(onAvenue) && !(typeof Garbage !== 'undefined' && Garbage.onAvenue());
  }
  function carPos(c) {
    const [a, b] = HEADS[c.h], [ra, rb] = rightOf(c.h);
    return [roadC(c.ri) + a * c.t + ra * LANE, roadC(c.rj) + b * c.t + rb * LANE];
  }
  /* The end a car drives toward: the street segment's key, its end, and where its marks sit along the way. */
  function approach(c) {
    const along = c.h[0] === 'i', plus = c.h[1] === '+';
    const road = along ? c.rj : c.ri, from = along ? c.ri : c.rj;
    const li = plus ? from : from - 1;
    if (li < 0 || li >= (along ? NU : NV)) return null;
    const e = plus ? 1 : 0, E = plus ? lotA0(li) + S() : lotA0(li);
    const sign = plus ? 1 : -1, half = c.len / 2, base = roadC(from);
    const tAt = front => (front - sign * half - base) * sign;
    return { key: li + ',' + road + ',' + (along ? 1 : 2) + ',' + e, mark: MapView.crossMark(li, road, along, e),
      tStop: tAt(plus ? E - 0.12 : E + 0.13), tZebra: tAt(plus ? E - 0.45 : E + 0.45) };
  }
  function spawnCar(type) {
    const edges = [];
    for (let ri = 0; ri <= NU; ri++) for (let rj = 0; rj <= NV; rj++) for (const h of Object.keys(HEADS)) if (openEdge(ri, rj, h)) edges.push([[ri, rj, h], edgeW(ri, rj, h)]);
    for (let tries = 0; tries < 30; tries++) {
      const [ri, rj, h] = pickW(edges);
      const c = { type, ri, rj, h, t: 0.6 + R() * (PITCH() - 2), next: null, wait: 0, stopped: false,
        v: type === 'bus' ? 0.32 + R() * 0.1 : 0.42 + R() * 0.36, len: type === 'bus' ? 1.1 : 0.56,
        color: Math.floor(R() * CAR_COLORS.length) };
      const [i, j] = carPos(c);
      if (cars.every(o => { const [a, b] = carPos(o); return Math.hypot(a - i, b - j) > 1.4; })) return c;
    }
    return null;
  }
  function chooseNext(c) {
    const [a, b] = HEADS[c.h], ti = c.ri + a, tj = c.rj + b;
    const r = rightOf(c.h), l = [-r[0], -r[1]];
    if (c.party) {                                             // on its way to a party: the shortest way to its curb
      let best = null, bd = Infinity;
      for (const h of [c.h, keyOf(r), keyOf(l)]) if (openEdge(ti, tj, h)) { const d = segsTo(c.party.targets, ti, tj, h); if (d < bd) { bd = d; best = h; } }
      if (best) return best;
    }
    const ways = [[c.h, 1.6], [keyOf(r), 1], [keyOf(l), 1]].filter(([h]) => validEdge(ti, tj, h)), free = ways.filter(([h]) => openEdge(ti, tj, h));
    const opts = (free.length ? free : ways).map(([h, bias]) => [h, bias * edgeW(ti, tj, h)]);
    return opts.length ? pickW(opts) : keyOf([-a, -b]);        // a dead end at the map's edge: turn back
  }
  let stopCache = { from: null, list: [] };                  // the map's bus stops, rebuilt when its prop plan changes
  function busStops() {
    const all = MapView.props();
    if (stopCache.from !== all) stopCache = { from: all, list: all.filter(p => p.kind === 'busstop').map(p => Object.assign({ key: p.u + ',' + p.v + ',' + p.side }, p)) };
    return stopCache.list;
  }
  function updateCars(dt, now) {
    for (const c of cars) {
      if (c.wait > 0) { c.wait -= dt; if (c.wait <= 0 && c.watching) releaseBus(c); continue; }
      if (!c.next && c.t > PITCH() - 1.3) c.next = chooseNext(c);
      let step = c.v * dt;
      const ap = approach(c);
      if (ap) {
        if (ap.mark === 'stop' && !c.stopped && c.t < ap.tStop && c.t + step >= ap.tStop) { c.t = ap.tStop; c.stopped = true; c.wait = 0.8 + R() * 1.1; continue; }
        if (ap.mark === 'zebra' && (busy.get(ap.key) || 0) > now && c.t <= ap.tZebra + 0.02 && c.t + step > ap.tZebra) { c.t = Math.max(c.t, Math.min(ap.tZebra, c.t + step)); continue; }
      }
      const [ci, cj] = carPos(c), [ha, hb] = HEADS[c.h];
      const blocked = cars.some(o => {                           // someone close ahead in the same lane: hold back
        if (o === c || o.h !== c.h) return false;
        const [oi, oj] = carPos(o);
        const ahead = (oi - ci) * ha + (oj - cj) * hb, side = Math.abs((oi - ci) * hb - (oj - cj) * ha);
        return ahead > 0 && ahead < (c.len + o.len) / 2 + CAR_GAP * 0.6 && side < 0.2;
      });
      if (blocked) continue;
      if (c.party && c.party.targets.has(c.ri + ',' + c.rj + ',' + c.h)) {   // alongside the party's block: pull up to watch
        const mid = PITCH() / 2;
        if (c.t <= mid && c.t + step >= mid) { c.t = mid; c.watching = true; c.wait = Math.max(1, (c.party.until - now) / 1000 + 1); continue; }
      }
      if (c.type === 'bus' && !c.party) {                       // a bus stop on its side of the street: pull up to it and pause
        const [ra, rb] = rightOf(c.h);
        const s = busStops().find(s => {
          const ahead = (s.i - ci) * ha + (s.j - cj) * hb, side = (s.i - ci) * ra + (s.j - cj) * rb;
          return s.key !== c.served && ahead > 0 && ahead <= step && side > 0.2 && side < 0.8;
        });
        if (s) { c.t += (s.i - ci) * ha + (s.j - cj) * hb; c.served = s.key; c.wait = 2 + R() * 1.5; continue; }
      }
      c.t += step;
      const turn = c.next;
      if (!turn) continue;
      const r = rightOf(c.h), isRight = turn === keyOf(r), isStraight = turn === c.h, isBack = !isRight && !isStraight && turn === keyOf([-ha, -hb]);
      const at = isStraight ? PITCH() : isRight ? PITCH() - LANE : isBack ? PITCH() : PITCH() + LANE;
      if (c.t >= at) {
        const over = c.t - at;
        c.ri += ha; c.rj += hb; c.h = turn; c.next = null; c.stopped = false; c.served = null;
        c.t = (isStraight || isBack ? 0 : isRight ? LANE : -LANE) + over;
      }
    }
  }

  /* ---------- people ---------- */
  function loopPt(u, v, p) {
    const I0 = lotA0(u) - SW / 2, J0 = lotA0(v) - SW / 2, s = SIDE();
    p = ((p % PER()) + PER()) % PER();
    const k = Math.floor(p / s), f = p - k * s;
    return k === 0 ? [I0 + f, J0] : k === 1 ? [I0 + s, J0 + f] : k === 2 ? [I0 + s - f, J0 + s] : [I0, J0 + s - f];
  }
  const sideOf = p => Math.floor((((p % PER()) + PER()) % PER()) / SIDE());
  /* Where people can cross from a block: only at zebra crossings, to the block across the street. */
  function crossingsOf(u, v) {
    const out = [], s = SIDE(), a0 = lotA0(u), a1 = a0 + S(), b0 = lotA0(v), b1 = b0 + S();
    const I0 = a0 - SW / 2, I1 = a1 + SW / 2, J0 = b0 - SW / 2, J1 = b1 + SW / 2;
    const add = (li, road, along, e, from, to, u2, v2, p, p2) => {
      if (MapView.crossMark(li, road, along, e) === 'zebra') out.push({ p, u2, v2, p2, key: li + ',' + road + ',' + (along ? 1 : 2) + ',' + e, from, to });
    };
    if (v > 0) { const J = lotA0(v - 1) + S() + SW / 2; for (const [e, iz] of [[0, a0 + 0.23], [1, a1 - 0.23]]) add(u, v, true, e, [iz, J0], [iz, J], u, v - 1, iz - I0, 2 * s + (I1 - iz)); }
    if (v < NV - 1) { const J = lotA0(v + 1) - SW / 2; for (const [e, iz] of [[0, a0 + 0.23], [1, a1 - 0.23]]) add(u, v + 1, true, e, [iz, J1], [iz, J], u, v + 1, 2 * s + (I1 - iz), iz - I0); }
    if (u > 0) { const I = lotA0(u - 1) + S() + SW / 2; for (const [e, jz] of [[0, b0 + 0.23], [1, b1 - 0.23]]) add(v, u, false, e, [I0, jz], [I, jz], u - 1, v, 3 * s + (J1 - jz), s + (jz - J0)); }
    if (u < NU - 1) { const I = lotA0(u + 1) - SW / 2; for (const [e, jz] of [[0, b0 + 0.23], [1, b1 - 0.23]]) add(v, u + 1, false, e, [I1, jz], [I, jz], u + 1, v, s + (jz - J0), 3 * s + (J1 - jz)); }
    return out;
  }
  const crossCache = new Map();
  const crossings = (u, v) => { const k = u + ',' + v; if (!crossCache.has(k)) crossCache.set(k, crossingsOf(u, v)); return crossCache.get(k); };
  /* Park benches on empty plots, in the park scenes' own coordinates; a mirrored park swaps them. */
  const BENCHES = { park: [[2.0, 2.45]], pond: [[3.0, 3.35]], plaza: [[1.95, 3.45], [3.45, 1.95]], garden: [] };
  function benchSeats(u, v) {
    if (projectAt(u, v)) return [];
    const info = MapView.lotInfo(u, v);
    if (!info) return [];
    const out = [];
    for (const [a, b] of BENCHES[info.id] || []) {
      const [la, lb] = info.flip ? [b, a] : [a, b];
      for (const off of [0.1, 0.27]) out.push({ key: u + ',' + v + ',' + la + ',' + off, at: info.flip ? [lotA0(u) + la, lotA0(v) + lb + off] : [lotA0(u) + la + off, lotA0(v) + lb] });
    }
    return out;
  }
  const pickI = list => Math.floor(R() * list.length);
  /* A look: about half have long hair, and half of those wear a dress; at most one item each. */
  function newLook() {
    const look = { hair: pickI(HAIR), skin: pickI(SKIN), shirt: pickI(SHIRTS), pants: pickI(PANTS), long: R() < 0.5, dress: false, item: null, cap: 0 };
    look.dress = look.long && R() < 0.5;
    const r = R();
    look.item = r < 0.06 ? 'pack' : r < 0.18 ? 'tote' : r < 0.33 ? 'cap' : r < 0.43 ? 'phone' : null;
    if (look.item === 'cap') look.cap = pickI(CAPS);
    return look;
  }
  /* Who went inside, or off the street: the city keeps them and sends them out again (Traffic Too Heavy, Round 1, B1,
     "People who went inside come back out"). Someone who went into that building comes out of it; else, once a dozen
     are in, whoever has been in longest steps out where one is wanted, so nobody leaves one door and is at another
     the same second. Until 1.2.0 everyone who stepped out was a new person with a new look, so new small pictures
     were painted every second for as long as the city was open, and none was ever let go. */
  let indoors = [];
  const INDOORS_MAX = 300, INDOORS_STAY = 12;
  function goIn(q) {
    if (indoors.length >= INDOORS_MAX) indoors.shift();
    indoors.push({ at: q.u + ',' + q.v, look: q.look, run: q.run, buddy: q.buddy, sp: q.sp0 });
  }
  function comeOut(u, v) {
    const k = indoors.findIndex(o => o.at === u + ',' + v);
    if (k < 0 && indoors.length <= INDOORS_STAY) return null;
    return indoors.splice(Math.max(0, k), 1)[0];
  }
  /* A few run, twice as fast, and never stop; some walk with a kid or a dog beside them. */
  function newPerson(u, v, p, mode = 'walk') {
    const q = { u, v, p, dir: R() < 0.5 ? 1 : -1, sp: 0.2 + R() * 0.14, mode, t: 0, alpha: 1, walked: R(), lat: (R() - 0.5) * 0.1, talk: 0, talkT: 0,
      look: null, run: false, buddy: null };
    const was = comeOut(u, v);
    if (was) { q.look = was.look; q.run = was.run; q.buddy = was.buddy; q.sp = was.sp; }
    else {
      q.look = newLook(); q.run = R() < 0.03;
      if (q.run) { q.sp *= 2; q.look.dress = false; q.look.item = null; }
      else {
        const b = R();
        if (b < 0.06) q.buddy = { kind: 'kid', look: Object.assign(newLook(), { long: false, dress: false, item: null }) };
        else if (b < 0.11) q.buddy = { kind: 'dog', color: pickI(DOGS) };
      }
    }
    q.sp0 = q.sp;
    return q;
  }
  /* Cyclists ride the sidewalk loops three times as fast as walking, and cross at zebras; they never stop. */
  function newRider(u, v, p) {
    return { u, v, p, dir: R() < 0.5 ? 1 : -1, sp: 0.6 + R() * 0.3, mode: 'walk', alpha: 1, walked: R(),
      look: Object.assign(newLook(), { frame: pickI(BIKES) }) };
  }
  /* How many of each are out: today's counts on a 5 by 5 map, scaled with the map's area and by the two sliders,
     street traffic (cars, buses, drones) and walkers (people and cyclists); each kind can be kept in. The walkers stay
     under the city's ceiling of 150 people, and the crowds round busy buildings take what room is left. */
  const area = () => NU * NV / 25;
  const riderCount = () => DB.city.cyclists ? Math.round(2 * area() * DB.city.walk) : 0;
  function vehicleCounts() {
    const c = DB.city, m = c.street, few = Math.max(1, Math.round(2 * area() * m));
    /* with the new art, the two Flutters deliver whatever the map's size ("we have two, that's more than enough") */
    return { cars: c.cars ? Math.max(0, Math.round(16 * area() * m) - 2 * few) : 0, buses: c.buses ? few : 0, drones: c.drones ? (ArtStyle.isNew() ? 2 : few) : 0 };
  }
  function blockPick() {
    const list = [];
    for (let u = 0; u < NU; u++) for (let v = 0; v < NV; v++) list.push([[u, v], wAt(u, v) + 0.03]);
    return pickW(list);
  }
  function spawnPerson() { const [u, v] = blockPick(); return newPerson(u, v, R() * PER()); }
  /* Someone steps out of a building you worked on recently, or out of a park when there are none. */
  function personFromBuilding(at = null) {
    const list = [];
    if (!at) for (let u = 0; u < NU; u++) for (let v = 0; v < NV; v++) if (projectAt(u, v)) list.push([[u, v], wAt(u, v) + 0.02]);
    if (!at && !list.length) return spawnPerson();
    const [u, v] = at || pickW(list), s = SIDE();
    const front = R() < 0.5 ? 1 : 2, f = 0.6 + R() * (s - 1.2), p = front * s + f;
    const pt = loopPt(u, v, p), inside = front === 1 ? [pt[0] - 0.6, pt[1]] : [pt[0], pt[1] - 0.6];
    const q = newPerson(u, v, p, 'path');
    Object.assign(q, { path: [inside, pt], pos: inside, k: 0, then: 'walk', alpha: 0, fadeIn: true });
    return q;
  }
  const here = q => q.mode === 'walk' || q.mode === 'pause' || q.mode === 'dance' ? loopPt(q.u, q.v, q.p) : q.pos;
  function startPath(q, from, to, then) { Object.assign(q, { mode: 'path', path: [from, to], pos: from, k: 0, then }); }
  /* The extras each busy building should have, in proportion to how busy it is. */
  function extraTargets() {
    const busyOnes = [];
    for (let u = 0; u < NU; u++) for (let v = 0; v < NV; v++) if (projectAt(u, v) && wAt(u, v) >= BUSY) busyOnes.push([u + ',' + v, wAt(u, v)]);
    const out = new Map(), per = DB.city.walkers ? CROWD_PER[DB.city.crowd] || 0 : 0;
    const room = Math.max(0, CEILING - baseCount()), scale = busyOnes.length * per > room ? room / (busyOnes.length * per) : 1;
    for (const [k] of busyOnes) out.set(k, Math.floor(per * scale));
    return out;
  }
  const baseCount = () => DB.city.walkers ? Math.min(CEILING, Math.round(20 * area() * DB.city.walk)) : 0;
  let lastBalance = 0;
  function balanceExtras(now) {
    const want = extraTargets(), have = new Map();
    for (const q of people) if (q.home && !q.leaving) have.set(q.home, (have.get(q.home) || 0) + 1);
    for (const [k, n] of want) for (let m = have.get(k) || 0; m < n; m++) {           // step out of the building to join the crowd
      const [u, v] = k.split(',').map(Number), q = personFromBuilding([u, v]);
      q.home = k; q.p = q.p; people.push(q);
    }
    for (const q of people) {                                                            // a building gone quiet: its crowd goes inside
      if (!q.home || q.leaving) continue;
      const n = want.get(q.home) || 0, c = have.get(q.home) || 0;
      if (c > n && (q.mode === 'walk' || q.mode === 'pause')) { q.leaving = true; have.set(q.home, c - 1); }
    }
  }
  /* Each block's walkers, counted once a step: how many walk or stand there, and who stands (Traffic Too Heavy, Round 1, B1, "Walkers
     counted once a step"). Until then each walker went through all the others, every step. */
  function blockCounts() {
    const m = new Map();
    for (const o of people) {
      if (o.mode !== 'walk' && o.mode !== 'pause') continue;
      const k = o.u * 64 + o.v;
      let b = m.get(k); if (!b) m.set(k, b = { n: 0, standing: [] });
      b.n++; if (o.mode === 'pause') b.standing.push(o);
    }
    return m;
  }
  const NONE = { n: 0, standing: [] };
  function updatePeople(dt, now) {
    const target = baseCount();
    if (now - lastBalance > 1500) { lastBalance = now; balanceExtras(now); }
    const blocks = blockCounts();
    for (const q of people) {
      if (q.mode === 'dance') {                                  // a street party: dancing until it ends
        if (!parties.has(pkey(q.u, q.v))) { q.mode = 'walk'; q.dir = R() < 0.5 ? 1 : -1; }
        continue;
      }
      if (q.mode === 'pause') {                                  // standing: hands move now and then, as if talking
        q.talkT -= dt;
        if (q.talkT <= 0) { q.talk = q.talk ? 0 : 1 + Math.floor(R() * 2); q.talkT = q.talk ? 0.25 + R() * 0.5 : 0.3 + R() * 1.2; }
      } else q.talk = 0;
      if (q.mode === 'pause' || q.mode === 'sit') {
        q.t -= dt;
        if (q.t <= 0) {
          if (q.mode === 'sit') { seats.delete(q.seat); startPath(q, q.pos, q.back, 'walk'); }
          else q.mode = 'walk';
        }
        continue;
      }
      if (q.mode === 'path') {
        const [a, b] = q.path, len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 0.001;
        q.k = Math.min(len, q.k + q.sp * dt); q.walked += q.sp * dt;
        const f = Math.max(0, q.k) / len;                        // a guest may wait a moment before setting off
        q.pos = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
        if (q.fadeIn) q.alpha = Math.min(1, q.alpha + dt / 0.8);
        if (q.cross) busy.set(q.cross, now + 700);               // cars wait while someone is on the zebra
        if (q.k >= len) {
          q.cross = null; q.fadeIn = false;
          if (q.then === 'walk') { q.mode = 'walk'; if (q.nextBlock) { [q.u, q.v, q.p] = q.nextBlock; q.nextBlock = null; } }
          else if (q.then === 'sit') { q.mode = 'sit'; q.t = 10 + R() * 20; }
          else if (q.then === 'gone') q.mode = 'fade';
        }
        continue;
      }
      if (q.mode === 'fade') { q.alpha -= dt / 0.8; if (q.alpha <= 0) q.dead = true; continue; }
      /* walking the block's loop */
      const p0 = q.p, p1 = q.p + q.dir * q.sp * dt;
      q.p = p1; q.walked += q.sp * dt;
      const passed = x => { const P = PER(); const A = ((p0 % P) + P) % P, B = A + (p1 - p0); return q.dir > 0 ? (x > A && x <= B) || (x + P > A && x + P <= B) : (x < A && x >= B) || (x - P < A && x - P >= B); };
      if (q.guest) {
        const key = pkey(q.u, q.v);
        if (q.guestDone) {                                       // the party is over: off across the first zebra, or into the building
          const c = crossings(q.u, q.v).find(c => passed(c.p));
          if (c) { startPath(q, c.from, c.to, 'gone'); q.cross = c.key; q.guest = null; continue; }
          q.left = (q.left || 0) + dt;
          if (q.left > 6) { q.home = key; q.leaving = true; q.guest = null; }
          else continue;
        } else if (key === q.guest && parties.has(key)) {        // on the party's block: to their spot, then dance
          const P = PER(), d = (((q.partyP - q.p) % P) + P) % P;
          if (d < 0.2 || d > P - 0.2) startDance(q); else q.dir = d < P / 2 ? 1 : -1;
          continue;
        }
      } else if (!q.run && !q.leaving && parties.has(pkey(q.u, q.v))) { startDance(q); continue; }   // anyone passing joins in
      const cross = q.home ? null : crossings(q.u, q.v).find(c => passed(c.p));
      if (cross && R() < 0.3 * (0.3 + wAt(cross.u2, cross.v2))) {
        startPath(q, cross.from, cross.to, 'walk'); q.cross = cross.key; q.nextBlock = [cross.u2, cross.v2, cross.p2];
        continue;
      }
      const side = sideOf(q.p);
      const rate = q.leaving ? 1 : q.home ? 0.05 : 0.025 * wAt(q.u, q.v);
      if (projectAt(q.u, q.v) && (side === 1 || side === 2) && R() < dt * rate) {   // into a building
        const pt = loopPt(q.u, q.v, q.p);
        startPath(q, pt, side === 1 ? [pt[0] - 0.6, pt[1]] : [pt[0], pt[1] - 0.6], 'gone');
        continue;
      }
      if (!q.run && !q.buddy && R() < dt * 0.03) {               // a free bench in this park
        const seat = benchSeats(q.u, q.v).find(s => !seats.has(s.key));
        if (seat) { const pt = loopPt(q.u, q.v, q.p); seats.set(seat.key, q); q.seat = seat.key; q.back = pt; startPath(q, pt, seat.at, 'sit'); continue; }
      }
      const onBlock = blocks.get(q.u * 64 + q.v) || NONE;
      if (onBlock.standing.length >= Math.max(2, onBlock.n * 0.34)) continue;   // most of a crowd keeps moving
      if (q.run) continue;                                        // runners keep running
      if (R() < dt / (q.home ? 35 : 50)) { q.mode = 'pause'; q.t = 4 + R() * 8; onBlock.standing.push(q); }  // stop for a while; others nearby may join
      else if (R() < dt * 0.3) {
        const [i, j] = loopPt(q.u, q.v, q.p);
        const group = onBlock.standing.filter(o => o !== q && o.mode === 'pause');
        const near = group.find(o => { const [a, b] = loopPt(o.u, o.v, o.p); return Math.hypot(a - i, b - j) < 0.45; });
        if (near && group.filter(o => { const [a, b] = loopPt(o.u, o.v, o.p); return Math.hypot(a - i, b - j) < 0.6; }).length < (q.home ? 5 : 4)) { q.mode = 'pause'; q.t = near.t + R() * 3; onBlock.standing.push(q); }
      }
    }
    if (people.some(q => q.dead)) { for (const q of people) if (q.dead) goIn(q); people = people.filter(q => !q.dead); }
    const base = people.filter(q => !q.home).length;
    for (let k = base; k < target; k++) people.push(personFromBuilding());
  }
  function updateRiders(dt, now) {
    for (const q of riders) {
      if (q.mode === 'path') {                                   // across a zebra; cars wait for them too
        const [a, b] = q.path, len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 0.001;
        q.k = Math.min(len, q.k + q.sp * dt); q.walked += q.sp * dt;
        const f = q.k / len;
        q.pos = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
        busy.set(q.cross, now + 700);
        if (q.k >= len) { q.cross = null; q.mode = 'walk'; [q.u, q.v, q.p] = q.nextBlock; q.nextBlock = null; }
        continue;
      }
      const p0 = q.p, p1 = q.p + q.dir * q.sp * dt;
      q.p = p1; q.walked += q.sp * dt;
      const P = PER(), A = ((p0 % P) + P) % P, B = A + (p1 - p0);
      const passed = x => q.dir > 0 ? (x > A && x <= B) || (x + P > A && x + P <= B) : (x < A && x >= B) || (x - P < A && x - P >= B);
      const cross = crossings(q.u, q.v).find(c => passed(c.p));
      if (cross && R() < 0.3) { startPath(q, cross.from, cross.to, 'walk'); q.cross = cross.key; q.nextBlock = [cross.u2, cross.v2, cross.p2]; }
    }
  }

  /* ---------- delivery drones: hops between the buildings you are busy with ---------- */
  function droneTarget() {
    const list = [];
    for (let u = 0; u < NU; u++) for (let v = 0; v < NV; v++) list.push([[u, v], (projectAt(u, v) ? wAt(u, v) : 0.02) + 0.01]);
    const [u, v] = pickW(list);
    return [lotA0(u) + S() / 2 + (R() - 0.5), lotA0(v) + S() / 2 + (R() - 0.5)];
  }
  function updateDrones(dt) {
    for (const d of drones) {
      d.spin += dt;
      if (d.job) { jobStep(d, dt); continue; }
      if (d.hold > 0) { d.hold -= dt; continue; }
      const [ti, tj] = d.to, di = ti - d.i, dj = tj - d.j, dist = Math.hypot(di, dj);
      const step = d.sp * dt;
      if (dist <= step) { d.i = ti; d.j = tj; d.hold = 2 + R() * 3; d.to = droneTarget(); continue; }
      d.i += di / dist * step; d.j += dj / dist * step;
    }
  }

  /* ---------- Claude's drones: four fly in and work round a building while Claude Code works on it ----------
     Four since 1.0.14 (Attack Experience, Round 1, D1, his words: "robots go crazy under the attack, change the 6
     default to 4 for the city"); six until then. */
  const CREW = 4;
  let cdrones = [], lastCrew = -1e9;
  const plotMid = (u, v) => [lotA0(u) + S() / 2, lotA0(v) + S() / 2];
  function aroundPlot(u, v) {                                   // a point on a loose ring round the building
    const [ci, cj] = plotMid(u, v), a = R() * Math.PI * 2, r = 1.2 + R() * 1.2;
    return [ci + Math.cos(a) * r, cj + Math.sin(a) * r];
  }
  function mapEdge() {                                          // a point just past the map's edge, to come from and go to
    const TI = WORLD.MARGIN * 2 + NU * WORLD.PITCH - WORLD.GAP, TJ = WORLD.MARGIN * 2 + NV * WORLD.PITCH - WORLD.GAP, k = R();
    if (k < 0.25) return [-3, R() * TJ];
    if (k < 0.5) return [TI + 3, R() * TJ];
    if (k < 0.75) return [R() * TI, -3];
    return [R() * TI, TJ + 3];
  }
  /* Where a crew drone comes from (Tasks, Round 2, K5; 1.0.0): a building under attack gets its crew from the city
     hall (cityHall, 20-model.js), lifting off its roof, where any other's flies in high from just past the map's edge. */
  function crewStart(k) {
    const lay = MapView.layout(), p = lay.get(k), high = 120 + Math.round(R() * 16);
    if (p && typeof Attack !== 'undefined' && Attack.runningOn(p)) {
      const hall = cityHall();
      if (hall && hall.plot) { const [i, j] = plotMid(hall.plot.u, hall.plot.v); return { i, j, alt: 34, altTo: high }; }
    }
    const [i, j] = mapEdge();
    return { i, j, alt: high, altTo: high };
  }
  function workingPlots() {                                     // the plots whose Claude Code session is working now, or under an attack (D2)
    const out = new Map();
    if (!DB.city.drones || typeof ClaudeWork === 'undefined') return out;
    for (const [k, p] of MapView.layout()) {
      const s = ClaudeWork.statusOf(p, true);
      if ((s && s.sessions.some(x => x.state === 'working')) || attackMood(p) === 'work') out.set(k, p);
    }
    return out;
  }
  /* Under an attack the crew works until it ends, whether or not a thread is at work that second, then loops once and
     flies home (Attack Experience, Round 1, D2: "Stay until it ends"); between merges the threads rest a few seconds,
     and the crew used to fly off and come back. 'work' while one runs, 'done' for 15 seconds after it ends. */
  const attackMood = p => (Celebrate.holds(p) ? 'work' : typeof Attack !== 'undefined' && Attack.crewMood ? Attack.crewMood(p) : null);   // and until its party starts
  /* An attack's Copters (Attack Experience, Round 1, D1, his words: "I want 4 +2 per task, so an attack could be 12 (max
     is 12) but the attack gets 2 drones from the same type of the ones in the party (the rounded ones)"; Round 2, M1,
     as drawn): 2 for every task in the attack, merged ones too, so their count only grows, 12 drones at most with the
     crew; in its building's particle colors, lifting off the city hall with the crew, then looping round the building,
     rising and dipping, as a party's do. When the attack ends they stay for its street party in place of the party's
     own, else they fly off. Once a second, with the crew. Every attack has its own (1.0.25). */
  const ATTACK_MAX = 12;
  function attackCopters() {
    const want = new Map();
    for (const r of DB.city.drones && typeof Attack !== 'undefined' ? Attack.live() : []) if (r.p.plot) want.set('atk:' + r.p.plot.u + ',' + r.p.plot.v, r.a.tasks.length);
    if (DB.city.drones) for (const p of DB.projects) {          // one just over keeps its Copters until its party starts
      const w = p.plot && Celebrate.holds(p), key = w && 'atk:' + p.plot.u + ',' + p.plot.v;
      if (w && !want.has(key)) want.set(key, w.n);
    }
    for (const d of pdrones) {
      if (!d.atk || d.leaving || want.has(d.key)) continue;
      const pk = pkey(d.u, d.v);
      if (parties.has(pk)) { d.key = pk; d.atk = false; }      // the party took them on
      else { d.leaving = true; d.to = mapEdge(); d.altTo = 120 + Math.round(R() * 16); }
    }
    for (const [key, tasks] of want) {
      const [u, v] = key.slice(4).split(',').map(Number), p = MapView.layout().get(u + ',' + v);
      if (!p) continue;
      const colors = Celebrate.colorsOf(Celebrate.kindOf(p)), most = Math.min(2 * tasks, ATTACK_MAX - CREW);
      for (let n = pdrones.filter(d => d.key === key && !d.leaving).length; n < most; n++) {
        const { i, j, alt } = crewStart(u + ',' + v);
        pdrones.push({ key, atk: true, u, v, i, j, color: colors[n % colors.length], ang: (n / most) * Math.PI * 2 + R(), r: 1.7 + R() * 0.9,
          w: (0.45 + R() * 0.35) * (n % 2 ? -1 : 1), alt, base: 40 + (n % 4) * 13, sp: 2.4 + R() * 0.6, spin: R() * 5, arriving: true, leaving: false });
      }
    }
  }
  function crew(t) {                                            // once a second: send drones in, or home
    if (t - lastCrew < 1000) return;
    lastCrew = t;
    attackCopters();
    const work = workingPlots();
    for (const d of cdrones) if (!d.leaving && !work.has(d.plot)) { d.leaving = true; d.hold = R() * 0.8; d.to = mapEdge(); d.sp = 3 + R() * 0.6; d.altTo = 120 + Math.round(R() * 16); }
    for (const k of work.keys()) {
      const [u, v] = k.split(',').map(Number);
      let n = cdrones.filter(d => d.plot === k && !d.leaving).length;
      for (; n < CREW; n++) {
        const { i, j, alt, altTo } = crewStart(k);                // they come in high and settle to work; an attack's lift off the city hall
        cdrones.push({ plot: k, u, v, i, j, to: aroundPlot(u, v), alt, altTo, sp: 3 + R() * 0.6, hold: R() * 1.5, spin: R() * 5, leaving: false, there: false });
      }
    }
  }
  function updateCrew(dt) {
    for (const d of cdrones) {
      d.spin += dt;
      d.alt += (d.altTo - d.alt) * Math.min(1, dt * 1.2);
      if (d.hold > 0) { d.hold -= dt; continue; }
      const [ti, tj] = d.to, di = ti - d.i, dj = tj - d.j, dist = Math.hypot(di, dj), step = d.sp * dt;
      if (dist > step) { d.i += di / dist * step; d.j += dj / dist * step; continue; }
      d.i = ti; d.j = tj;
      if (d.leaving) { d.gone = true; continue; }
      if (!d.there) { d.there = true; d.sp = 0.6 + R() * 0.4; d.altTo = 30 + Math.round(R() * 60); }
      else d.altTo = Math.max(24, Math.min(96, d.altTo + Math.round((R() - 0.5) * 24)));
      d.hold = 0.4 + R() * 1.1; d.to = aroundPlot(d.u, d.v);
    }
    if (cdrones.some(d => d.gone)) cdrones = cdrones.filter(d => !d.gone);
  }

  /* ---------- a street party (Celebrations, Round 1, S2): the block dances, six party drones loop over it, and the
     nearest bus pulls up to watch; all of them go when it ends ---------- */
  const PARTY_CROWD = 20, PARTY_DRONES = 6;
  let parties = new Map(), pdrones = [];
  const pkey = (u, v) => u + ',' + v;
  /* The street segments with the block (u, v) on their right: where a bus pulls up at its curb. */
  function curbsOf(u, v) {
    const out = new Set();
    for (let ri = 0; ri <= NU; ri++) for (let rj = 0; rj <= NV; rj++) for (const h of Object.keys(HEADS)) {
      if (!validEdge(ri, rj, h)) continue;
      const [a, b] = HEADS[h], [ra, rb] = rightOf(h);
      const pi = roadC(ri) + a * PITCH() / 2 + ra * 1.5, pj = roadC(rj) + b * PITCH() / 2 + rb * 1.5;
      const lu = Math.floor((pi - WORLD.MARGIN) / PITCH()), lv = Math.floor((pj - WORLD.MARGIN) / PITCH());
      if (lu === u && lv === v) out.add(ri + ',' + rj + ',' + h);
    }
    return out;
  }
  /* How many segments from the segment starting at (ri, rj) heading h to one of the targets, never turning back. */
  function segsTo(targets, ri, rj, h) {
    const start = ri + ',' + rj + ',' + h, seen = new Set([start]);
    let front = [[ri, rj, h]];
    for (let d = 0; front.length && d < 400; d++) {
      const next = [];
      for (const [i, j, hd] of front) {
        if (targets.has(i + ',' + j + ',' + hd)) return d;
        const [a, b] = HEADS[hd], ti = i + a, tj = j + b, r = rightOf(hd);
        for (const h2 of [hd, keyOf(r), keyOf([-r[0], -r[1]])]) {
          const k = ti + ',' + tj + ',' + h2;
          if (validEdge(ti, tj, h2) && !seen.has(k)) { seen.add(k); next.push([ti, tj, h2]); }
        }
      }
      front = next;
    }
    return Infinity;
  }
  function releaseBus(c) { c.party = null; c.watching = false; if (c.vNorm) c.v = c.vNorm; c.next = null; }
  function startDance(q) { q.mode = 'dance'; q.ph = R(); q.danceBack = R() < 0.25; q.talk = 0; }
  /* An attack's party flies in two rings (The Attack Celebration, Round 1, P3): its Copters in one, evenly spaced and all
     turning together, the crew in a smaller, lower one the other way. r: tiles from the middle; w: radians a second. */
  const RINGS = { copters: { r: 2.25, w: 0.75, alt: 78 }, crew: { r: 1.75, w: -1, alt: 40 } }, RING_SPEED = 3.4;
  const ofAttack = key => { const pt = parties.get(key); return !!(pt && pt.attack); };
  function ring(d, k, n, o, dt, now) {
    const [ci, cj] = plotMid(d.u, d.v), ang = now / 1000 * o.w + k / n * Math.PI * 2;
    Object.assign(d, { ang, w: o.w, arriving: false, hold: 0, there: true });
    towards(d, ci + Math.cos(ang) * o.r, cj + Math.sin(ang) * o.r, RING_SPEED, dt);
    d.alt += (o.alt + 5 * Math.sin(now / 700 + k / n * Math.PI * 4) - d.alt) * Math.min(1, dt * 2);
  }
  /* The Copters over a party's block, those still flying in left out. */
  function copters(u, v) {
    const [ci, cj] = plotMid(u, v), key = pkey(u, v);
    return pdrones.filter(d => d.key === key && !d.leaving && Math.hypot(d.i - ci, d.j - cj) < 3);
  }
  function party(u, v, until, colors, attack = 0) {             // attack: how many tasks it merged, 0 for a milestone's
    if (!ready) reset();
    const key = pkey(u, v);
    parties.set(key, { u, v, until, colors, attack });
    let here = 0;                                               // those already on the block dance where they are
    for (const q of people) if (q.u === u && q.v === v && !q.run && !q.leaving && (q.mode === 'walk' || q.mode === 'pause')) { startDance(q); here++; }
    /* the rest walk over from the blocks across its zebras, or step out of its front, up to about 20 in all */
    const room = DB.city.walkers ? Math.max(0, Math.min(PARTY_CROWD - here, CEILING - people.length)) : 0, zebras = crossings(u, v);
    for (let k = 0; k < room; k++) {
      let q;
      if (zebras.length && k % 2 === 0) {
        const c = zebras[(k / 2) % zebras.length];
        q = newPerson(c.u2, c.v2, c.p2, 'path');
        Object.assign(q, { path: [c.to, c.from], pos: c.to, k: -R() * 1.2, then: 'walk', alpha: 0, fadeIn: true, cross: c.key, nextBlock: [u, v, c.p] });
      } else q = personFromBuilding([u, v]);
      Object.assign(q, { run: false, buddy: null, guest: key, partyP: R() * PER(), sp: 0.3 + R() * 0.1 });
      people.push(q);
    }
    /* an attack's Copters, over it, stay for its party in place of the party's own (Attack Experience, Round 2, M1) */
    const joining = pdrones.filter(d => d.key === 'atk:' + key && !d.leaving);
    for (const d of joining) { d.key = key; d.atk = false; }
    const most = attack ? clamp(2 * attack, PARTY_DRONES, ATTACK_MAX - CREW) : PARTY_DRONES;
    for (let k = joining.length; k < most; k++) {               // six party drones, in the colors of the building's particles; up to eight for an attack's
      const [i, j] = mapEdge();
      pdrones.push({ key, u, v, i, j, color: colors[k % colors.length], ang: (k / most) * Math.PI * 2, r: 1.3 + R() * 0.9,
        w: (0.8 + R() * 0.5) * (k % 2 ? -1 : 1), alt: 120 + Math.round(R() * 16), base: 34 + k * 9, sp: 3.2 + R() * 0.6, spin: R() * 5, arriving: true, leaving: false });
    }
    if (DB.city.buses) {                                        // the nearest bus heads over, faster than it drives on its rounds
      const [ci, cj] = plotMid(u, v), free = cars.filter(c => c.type === 'bus' && !c.party);
      free.sort((A, B) => { const [ai, aj] = carPos(A), [bi, bj] = carPos(B); return Math.hypot(ai - ci, aj - cj) - Math.hypot(bi - ci, bj - cj); });
      if (free.length) {
        const c = free[0];
        c.party = { key, until, targets: curbsOf(u, v) }; c.vNorm = c.v; c.v = 1.6;
        if (c.t < PITCH() - 1.3) c.next = null;
      }
    }
  }
  function endParty(key) {
    parties.delete(key);
    for (const d of pdrones) if (d.key === key && !d.leaving) { d.leaving = true; d.to = mapEdge(); d.altTo = 120 + Math.round(R() * 16); }
    for (const c of cars) if (c.party && c.party.key === key) { if (c.watching) c.wait = Math.min(c.wait, 1); else releaseBus(c); }   // the bus drives on a second later
    for (const q of people) if (q.guest === key) q.guestDone = true;
  }
  function updateParties(dt, now) {
    for (const [k, pt] of [...parties]) if (now >= pt.until) endParty(k);
    const rings = new Map();                                     // an attack's party: its Copters by block, in their ring
    for (const d of pdrones) if (!d.leaving && ofAttack(d.key)) { if (!rings.has(d.key)) rings.set(d.key, []); rings.get(d.key).push(d); }
    for (const list of rings.values()) list.forEach((d, k) => ring(d, k, list.length, RINGS.copters, dt, now));
    for (const d of pdrones) {
      d.spin += dt;
      if (d.leaving) {
        d.alt += (d.altTo - d.alt) * Math.min(1, dt * 1.2);
        const [ti, tj] = d.to, di = ti - d.i, dj = tj - d.j, dist = Math.hypot(di, dj), step = d.sp * dt;
        if (dist <= step) d.gone = true; else { d.i += di / dist * step; d.j += dj / dist * step; }
        continue;
      }
      if (rings.has(d.key)) continue;
      const [ci, cj] = plotMid(d.u, d.v);
      if (d.arriving) {                                         // fly in high, then settle on to the loop
        d.alt += (d.base - d.alt) * Math.min(1, dt * 0.9);
        const ti = ci + Math.cos(d.ang) * d.r, tj = cj + Math.sin(d.ang) * d.r, di = ti - d.i, dj = tj - d.j, dist = Math.hypot(di, dj), step = d.sp * dt;
        if (dist <= step) d.arriving = false; else { d.i += di / dist * step; d.j += dj / dist * step; }
        continue;
      }
      d.ang += d.w * dt;                                        // loops round the building, rising and dipping
      d.i = ci + Math.cos(d.ang) * d.r; d.j = cj + Math.sin(d.ang) * d.r;
      d.alt += (d.base + 12 * Math.sin(d.spin * 1.4 + d.ang) - d.alt) * Math.min(1, dt * 3);
    }
    if (pdrones.some(d => d.gone)) pdrones = pdrones.filter(d => !d.gone);
  }

  /* ---------- the drones' jobs, with the new art (0.3.22; ArtStyle.isNew) ----------
     Flutter: the two delivery drones wander between the buildings you are busy with, carrying nothing, until they get
     a job: a ticked task to ship off the map, or a repeat to bring back on its date. A job goes to the nearest free one;
     with both busy nothing happens, and nothing waits ("if busy no need to queue work. nothing will happen. let them
     wander around until they get a command."). Their trips off the map are short: off the nearest edge, out of sight
     for 0.6 seconds, and back ("they don't go for long when they are shipping something out").
     Visor: Claude's crew show how Claude is doing: working round the building, waiting for you (still, in a row along
     its front, gold eyes), finished (mint eyes, one loop round it, home) or stopped on an error (gray crosses; they sink,
     sputter and smoke, then limp home). Crew still on the way when Claude finishes or stops keep coming, and do it there.
     Copter: Claude's update lands: an envelope lowered on its line onto the roof. The street party's six are Copters.
     The city never waits for a drone: a bubble, a count or a building changes the moment it happens, and the drones
     follow it ("I'd like to see the bubble immediatly updating and not waiting for the drones to finish their animation").
     A job's spot is its building's roof, at its right shoulder (MapView.roofOf): a parcel at the door hid behind the
     building in front of it, and the bubbles cover the roof's middle. */
  let jdrones = [], jitems = [], waitSeen = null, lastJ = -1e9;
  const JCRUISE = 56, JFAST = 4, JOUT = 5;
  const jobsOn = p => on && ready && ArtStyle.isNew() && !Motion.still() && !!p && !!p.plot;   // the street running, so the map is up
  function roofSpot(p) {
    const [ci, cj] = plotMid(p.plot.u, p.plot.v), r = MapView.roofOf(p);
    const toW = MapView.tileToWorld, hw = toW(1, 0)[0] - toW(0, 0)[0], k = r.dx / (2 * hw);   // along the screen, at the same depth
    return { at: [ci + k, cj - k], roof: r.h };
  }
  const mapSize = () => [WORLD.MARGIN * 2 + NU * WORLD.PITCH - WORLD.GAP, WORLD.MARGIN * 2 + NV * WORLD.PITCH - WORLD.GAP];
  function nearEdge(i, j) {                                     // just past the map's nearest edge: a short trip out
    const [TI, TJ] = mapSize();
    return [[[-3, j], i], [[TI + 3, j], TI - i], [[i, -3], j], [[i, TJ + 3], TJ - j]].sort((a, b) => a[1] - b[1])[0][0];
  }
  function viaEdge(d, spot) {                                   // the point past an edge that makes the shortest trip out and back to the spot
    const [TI, TJ] = mapSize(), out = [];
    for (const [a, b] of [[d.i, d.j], spot]) out.push([-3, b], [TI + 3, b], [a, -3], [a, TJ + 3]);
    const trip = ([x, y]) => Math.hypot(x - d.i, y - d.j) + Math.hypot(x - spot[0], y - spot[1]);
    return out.sort((A, B) => trip(A) - trip(B))[0];
  }
  function towards(d, ti, tj, sp, dt) {                         // true once there
    const di = ti - d.i, dj = tj - d.j, dist = Math.hypot(di, dj), step = sp * dt;
    if (dist <= step) { d.i = ti; d.j = tj; return true; }
    d.i += di / dist * step; d.j += dj / dist * step; return false;
  }
  function altTo(d, a, rate, dt) { const s = rate * dt; if (Math.abs(a - d.alt) <= s) { d.alt = a; return true; } d.alt += Math.sign(a - d.alt) * s; return false; }
  const phase = (J, ph) => { J.ph = ph; J.t = 0; };
  /* where a load hangs: the altitude that sets a drone's load on the roof, from a drawing of it holding still */
  const probes = new Map();
  function probe(v, kind, o) {
    const k = v + kind + JSON.stringify(o);
    if (!probes.has(k)) probes.set(k, ArtStyle.drone(v, kind, null, 0, 0, 0, true, h => h, o));
    return probes.get(k);
  }
  const lowAlt = () => { const p = probe('flutter', 'delivery', { cargo: 'parcel' }); return (p.held.y + p.held.h) / 2 - 3.5; };
  const cordTo = alt => { const p = probe('copter', 'claude', { cargo: 'envelope', cord: 1 }); return Math.max(1, Math.round(2 * (alt + 3.5) - (p.held.y + p.held.h) + 1)); };

  /* ---- Flutter ---- */
  const freeFlutter = (i, j) => drones.filter(d => !d.job).sort((a, b) => Math.hypot(a.i - i, a.j - j) - Math.hypot(b.i - i, b.j - j))[0] || null;
  function jShip(p) {                                           // a ticked task: a parcel on its roof, flown off the map
    if (!jobsOn(p)) return false;
    const R0 = roofSpot(p), spot = R0.at, d = freeFlutter(...spot);
    if (!d) return false;                                       // both busy: nothing happens
    const item = { kind: 'parcel', i: spot[0], j: spot[1], e: R0.roof, t: 0, life: Infinity };
    jitems.push(item);
    d.job = { kind: 'ship', spot, roof: R0.roof, item, ph: 'go', t: 0 }; d.hold = 0;
    return true;
  }
  function jBack(p) {                                           // a repeat comes back: fetched from off the map, set down on its roof
    if (!jobsOn(p)) return false;
    const R0 = roofSpot(p), spot = R0.at, d = freeFlutter(...spot);
    if (!d) return false;
    d.job = { kind: 'back', spot, roof: R0.roof, edge: viaEdge(d, spot), ph: 'out', t: 0, away: 0.6 }; d.hold = 0;
    return true;
  }
  function endJob(d) { d.job = null; d.cargo = 'none'; d.hidden = false; d.to = droneTarget(); d.hold = 0; d.sp = 0.7 + R() * 0.3; }
  function jobStep(d, dt) {
    const J = d.job;
    J.t += dt;
    const high = Math.max(JCRUISE, J.roof + 22);
    if (J.ph === 'go') { d.to = J.spot; altTo(d, high, 30, dt); if (towards(d, ...J.spot, JFAST, dt)) phase(J, 'down'); }
    else if (J.ph === 'down') { d.to = null; if (altTo(d, J.roof + lowAlt(), 40, dt)) phase(J, J.kind === 'ship' ? 'grab' : 'drop'); }
    else if (J.ph === 'grab') { if (J.t > 0.35) { J.item.gone = true; d.cargo = 'parcel'; phase(J, 'up'); } }
    else if (J.ph === 'drop') { if (J.t > 0.35) { d.cargo = 'none'; jitems.push({ kind: 'parcel', i: J.spot[0], j: J.spot[1], e: J.roof, t: 0, life: 3.5, spark: true }); phase(J, 'up'); } }
    else if (J.ph === 'up') { if (altTo(d, high, 40, dt)) { if (J.kind === 'ship') { J.edge = nearEdge(d.i, d.j); J.away = 0.6; phase(J, 'out'); } else endJob(d); } }
    else if (J.ph === 'out') { d.to = J.edge; altTo(d, Math.max(72, high), 20, dt); if (towards(d, ...J.edge, JOUT, dt)) { d.hidden = true; phase(J, 'away'); } }
    else if (J.ph === 'away') {                                 // a moment off the map
      if (J.t >= J.away) { d.hidden = false; if (J.kind === 'ship') { d.cargo = 'none'; J.home = droneTarget(); phase(J, 'home'); } else { d.cargo = 'parcel'; phase(J, 'go'); } }
    }
    else if (J.ph === 'home') { d.to = J.home; altTo(d, 64, 20, dt); if (towards(d, ...J.home, JOUT, dt)) { endJob(d); d.hold = 1 + R() * 2; } }   // straight back in
  }
  /* a repeat comes back on its date: it waited, and now it is open again. Returns how many Flutters it sent. */
  function repeatsBack() {
    const now = Date.now(), today = startOfDay(now), cur = new Map();
    let sent = 0;
    for (const p of DB.projects) for (const t of p.todos) if (isWaiting(t, now)) cur.set(t.id, p);
    if (waitSeen) for (const [id, p] of waitSeen) {
      if (cur.has(id)) continue;
      const t = p.todos.find(x => x.id === id);
      if (t && !t.done && t.waiting && parseYmd(t.due) <= today && jBack(p)) sent++;
    }
    waitSeen = cur;
    return sent;
  }

  /* ---- Visor: Claude's crew ---- */
  function plotMoods() {
    const out = new Map();
    if (!DB.city.drones || typeof ClaudeWork === 'undefined') return out;
    for (const [k, p] of MapView.layout()) {
      const s = ClaudeWork.statusOf(p, true), ss = (s && s.sessions) || [];
      let m = !s ? null : ss.some(x => x.state === 'working') ? 'work' : ss.some(x => x.state === 'waiting') ? 'ask' : s.state === 'done' ? 'done' : s.state === 'failed' ? 'fail' : null;
      const am = attackMood(p);                                 // under an attack: at work until it ends (D2), still asking when a thread asks
      if (am === 'work') m = m === 'ask' ? 'ask' : 'work'; else if (am && !m) m = am;
      if (m) out.set(k, m);
    }
    for (const k of parties.keys()) if (ofAttack(k)) out.set(k, 'party');   // in their ring until it ends, whatever Claude is at
    return out;
  }
  function askSpot(d) {                                         // in a row along the building's front, facing you
    const [ci, cj] = plotMid(d.u, d.v), a = Math.PI / 4 + (d.slot - (CREW - 1) / 2) * 0.3;
    return [ci + Math.cos(a) * 1.9, cj + Math.sin(a) * 1.9];
  }
  function goHome(d, sp) { d.leaving = true; d.to = mapEdge(); d.sp = sp; d.altTo = 120 + Math.round(R() * 16); d.hold = 0; }
  function setMood(d, m) {
    d.mood = m; d.ang = null;
    if (m === 'work') { d.hold = R() * 0.6; d.to = aroundPlot(d.u, d.v); d.sp = 0.6 + R() * 0.4; d.altTo = 30 + Math.round(R() * 60); }
    else if (m === 'ask') { d.hold = 0; d.to = askSpot(d); d.sp = 1; d.altTo = 40 + (d.slot % 2) * 8; }
    else if (m === 'done') { const [ci, cj] = plotMid(d.u, d.v); d.ang = Math.atan2(d.j - cj, d.i - ci); d.r = Math.min(2.4, Math.max(1.3, Math.hypot(d.i - ci, d.j - cj))); d.w = 2.2; d.loop = Math.PI * 2; d.hold = 0; d.altTo = 36 + (d.slot % 3) * 8; }
    else if (m === 'fail') { d.to = [d.i, d.j]; d.hold = 3.4 + d.slot * 0.25; d.altTo = Math.max(12, d.alt - 16); }
  }
  const STAYS = ['work', 'ask', 'party'];                         // the moods a crew stays for
  function crewMoods(t) {                                       // once a second: crews in, their moods, home
    if (t - lastCrew < 1000) return;
    lastCrew = t;
    attackCopters();
    const moods = plotMoods();
    for (const d of cdrones) {
      if (d.leaving) continue;
      /* finishing: they go by themselves; but on the finish loop, Claude at work again calls them back, so a building
         never has two crews (Attack Experience, Round 1: one looping while a new one lifted off, up to 12 drones) */
      if (d.mood === 'done' || d.mood === 'fail') { const m2 = moods.get(d.plot); if (m2 === 'party' || (d.mood === 'done' && (m2 === 'work' || m2 === 'ask'))) setMood(d, m2); continue; }
      const m = moods.get(d.plot);
      if ((m === 'done' || m === 'fail') && !d.there) { d.next = m; continue; }   // still on the way in: they come anyway, and finish once there
      d.next = null;
      if (m) { if (m !== d.mood) setMood(d, m); }
      else goHome(d, 3 + R() * 0.6);
    }
    for (const [k, m] of moods) {
      if (!STAYS.includes(m)) continue;
      const [u, v] = k.split(',').map(Number), have = cdrones.filter(d => d.plot === k && !d.leaving && STAYS.includes(d.mood));
      const taken = new Set(have.map(d => d.slot));
      for (let s = 0; s < CREW && have.length < CREW; s++) {
        if (taken.has(s)) continue;
        const { i, j, alt, altTo } = crewStart(k);
        const d = { plot: k, u, v, i, j, alt, altTo, sp: 3 + R() * 0.6, hold: R() * 1.5, spin: R() * 5, leaving: false, there: false, slot: s, mood: m };
        d.to = m === 'ask' ? askSpot(d) : aroundPlot(u, v);
        cdrones.push(d); have.push(d);
      }
    }
  }
  function updateCrewMoods(dt, now) {
    const rings = new Map();
    for (const d of cdrones) if (d.mood === 'party' && !d.leaving) { if (!rings.has(d.plot)) rings.set(d.plot, []); rings.get(d.plot).push(d); }
    for (const list of rings.values()) list.forEach((d, k) => ring(d, k, list.length, RINGS.crew, dt, now));
    for (const d of cdrones) {
      d.spin += dt;
      if (d.mood === 'party' && !d.leaving) { d.altTo = d.alt; continue; }
      d.alt += (d.altTo - d.alt) * Math.min(1, dt * 1.2);
      if (d.leaving) { if (towards(d, ...d.to, d.sp, dt)) d.gone = true; continue; }
      if (d.mood === 'done') {                                  // one loop round the building, then home
        const [ci, cj] = plotMid(d.u, d.v), s = d.w * dt;
        d.ang += s; d.loop -= s; d.r += (2 - d.r) * Math.min(1, dt * 2);
        d.i = ci + Math.cos(d.ang) * d.r; d.j = cj + Math.sin(d.ang) * d.r;
        if (d.loop <= 0) goHome(d, 3 + R() * 0.6);
        continue;
      }
      if (d.mood === 'fail') { d.hold -= dt; if (d.hold <= 0) goHome(d, 1.4); continue; }   // they limp home
      if (d.hold > 0) { d.hold -= dt; continue; }
      if (!towards(d, ...d.to, d.sp, dt)) continue;
      if (!d.there) {
        d.there = true;
        if (d.next) { setMood(d, d.next); d.next = null; continue; }   // Claude finished or stopped while they flew in
        if (d.mood === 'work') { d.sp = 0.6 + R() * 0.4; d.altTo = 30 + Math.round(R() * 60); } else d.sp = 1;
      }
      if (d.mood === 'ask') { d.hold = 1e9; continue; }         // still, facing you, until you answer
      d.altTo = Math.max(24, Math.min(96, d.altTo + Math.round((R() - 0.5) * 24)));
      d.hold = 0.4 + R() * 1.1; d.to = aroundPlot(d.u, d.v);
    }
    if (cdrones.some(d => d.gone)) cdrones = cdrones.filter(d => !d.gone);
  }

  /* ---- Copter: Claude's update lands ---- */
  function jMail(p) {
    if (!jobsOn(p) || !DB.city.drones) return false;
    const R0 = roofSpot(p), spot = R0.at, [i, j] = nearEdge(...spot);
    jdrones.push({ i, j, spot, roof: R0.roof, alt: Math.max(96, R0.roof + 40), spin: R() * 5, ph: 'in', t: 0, cargo: 'envelope', cord: 1, swing: 0 });
    return true;
  }
  function copterStep(c, dt) {                                  // in, settle, lower the envelope on its line, reel it in, and off
    c.spin += dt; c.t += dt;
    const hover = c.roof + 30;
    if (c.ph === 'in') { c.to = c.spot; altTo(c, hover, 40, dt); if (towards(c, ...c.spot, 3.4, dt)) { c.to = null; phase(c, 'settle'); } }
    else if (c.ph === 'settle') { c.swing = [1, 0, -1, 0][Math.floor(c.t / 0.15) % 4]; if (altTo(c, hover, 40, dt) && c.t > 0.6) { c.swing = 0; phase(c, 'lower'); } }
    else if (c.ph === 'lower') {
      const full = cordTo(c.alt - c.roof); c.cord = 1 + Math.round((full - 1) * Math.min(1, c.t / 1));
      if (c.t >= 1.1) { c.cargo = 'none'; c.reel = full; jitems.push({ kind: 'envelope', i: c.spot[0], j: c.spot[1], e: c.roof, t: 0, life: 4 }); phase(c, 'reel'); }
    }
    else if (c.ph === 'reel') { c.reel = Math.max(0, cordTo(c.alt - c.roof) * (1 - c.t / 0.5)); if (c.t >= 0.5) { c.reel = 0; c.edge = nearEdge(c.i, c.j); phase(c, 'up'); } }
    else if (c.ph === 'up') { if (altTo(c, Math.max(72, c.roof + 40), 50, dt)) phase(c, 'out'); }
    else if (c.ph === 'out') { c.to = c.edge; if (towards(c, ...c.edge, 3.6, dt)) c.gone = true; }
  }
  function updateJobs(dt, now) {
    for (const c of jdrones) copterStep(c, dt);
    if (jdrones.some(c => c.gone)) jdrones = jdrones.filter(c => !c.gone);
    for (const it of jitems) it.t += dt;
    if (jitems.some(it => it.gone || it.t > it.life + 0.6)) jitems = jitems.filter(it => !it.gone && it.t <= it.life + 0.6);
    if (now - lastJ > 4000) { lastJ = now; repeatsBack(); }
  }
  /* ---- the new art's drones, parcels and envelopes ---- */
  const half = v => Math.round(v * 2) / 2;
  function sparkle(g, x, y, k) {                                // a four point star, growing then shrinking with k from 0 to 1
    const n = k < 0.5 ? 1 + Math.round(k * 4) : 3 - Math.round((k - 0.5) * 4);
    g.fillStyle = '#FFFFFF'; g.fillRect(x, y, 0.5, 0.5);
    for (let s = 1; s <= n; s++) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { g.fillStyle = s === n ? '#FFE38A' : '#FFF6D0'; g.fillRect(x + dx * s / 2, y + dy * s / 2, 0.5, 0.5); }
  }
  function drawGroundNew(g) {                                   // drone shadows, under everything else: smaller and fainter the higher it flies (0.3.28)
    const toW = MapView.tileToWorld;
    for (const d of drones.concat(cdrones, pdrones, jdrones)) {
      if (d.hidden) continue;
      const [x, y] = toW(d.i, d.j); ArtMore.droneShadow(g, x, y, d.alt || 0);
    }
  }
  function drawAirNew(g) {                                      // the jobs' parcels and envelopes, then the drones, over everything
    const toW = MapView.tileToWorld, now = performance.now();
    for (const it of jitems) {
      const [x, y0] = toW(it.i, it.j), y = y0 - (it.e || 0), img = ArtStyle.item(it.kind), pr = it.kind === 'parcel' ? probe('flutter', 'delivery', { cargo: 'parcel' }) : probe('copter', 'claude', { cargo: 'envelope', cord: 1 }),
        left = half(x) + 0.5 - pr.width / 4 + (pr.held.x - 1) / 2, a = it.life === Infinity ? Math.min(1, it.t / 0.3) : Math.min(1, it.t / 0.2, Math.max(0, (it.life + 0.6 - it.t) / 0.6));
      g.globalAlpha = a; g.drawImage(img, left, half(y) - img.height / 2, img.width / 2, img.height / 2); g.globalAlpha = 1;
      if (it.spark && it.t < 0.8) sparkle(g, half(x) + 3, half(y) - img.height / 2 - 1, it.t / 0.8);
    }
    for (const d of drones) {
      if (d.hidden) continue;
      const J = d.job, still = J ? ['down', 'grab', 'drop', 'up'].includes(J.ph) : d.hold > 0;
      const [x, y] = toW(d.i, d.j), bob = !J && d.hold > 0 ? half(Math.sin(d.spin * 1.7)) : 0;
      ArtStyle.drawDrone(g, 'delivery', d.spin, x, y - d.alt + bob, null, still ? 0 : ArtStyle.lean(d), still, { cargo: d.cargo || 'none' });
    }
    for (const d of cdrones) {
      const [x, y] = toW(d.i, d.j), m = d.mood || 'work', hover = d.hold > 0 && d.there && !d.leaving;
      const bob = hover && m !== 'fail' ? half(Math.sin(d.spin * 2.1)) : 0;
      const jx = m === 'fail' && !d.leaving && Math.floor(now / 700) % 2 === 0 ? [0, 0.5, 0, -0.5, 0.5, 0][Math.floor(now / 120) % 6] : 0;   // it sputters
      ArtStyle.drawDrone(g, 'claude', d.spin, x + jx, y - half(d.alt) + bob, null, ArtStyle.lean(d), hover, { mood: m === 'party' ? 'done' : m });   // mint eyes at the party
    }
    for (const d of pdrones) {
      const [x, y] = toW(d.i, d.j);
      ArtStyle.drawDrone(g, 'party', d.spin, x, y - half(d.alt), d.color, ArtStyle.lean(d), false);
    }
    for (const c of jdrones) {
      const [x, y] = toW(c.i, c.j), still = !c.to, Y = y - half(c.alt);
      ArtStyle.drawDrone(g, 'claude', c.spin, x, Y, null, still ? 0 : ArtStyle.lean(c), still, { v: 'copter', cargo: c.cargo, cord: c.cord, swing: c.swing, sparks: false });
      if (c.reel > 0) {                                         // the line reeled back in
        const p = probe('copter', 'claude', { cargo: 'envelope', cord: 1 }), x0 = half(x) + 0.5 - p.width / 4 + p.mid / 2, y0 = half(Y) - 3.5 + (p.held.y - 1) / 2;
        g.fillStyle = ArtStyle.tone('#5A5073'); g.fillRect(x0, y0, 0.5, half(c.reel / 2));
      }
    }
  }

  /* ---------- the art: drawn in code, in the city palette, by day and by night ---------- */
  const CAR_COLORS = ['#F4A3C3', '#7FD6CE', '#B7A5F0', '#FFE38A', '#9CC7F3', '#FFFFFF', '#F29A74'];
  const HAIR = ['#2B2542', '#6E5446', '#FFE38A', '#9C7C6B'], SKIN = ['#FFB797', '#9C7C6B', '#F4D2B8'];
  const SHIRTS = ['#F4A3C3', '#7FD6CE', '#B7A5F0', '#FFE38A', '#9CC7F3', '#F29A74', '#FFFFFF', '#D9799F', '#74C997'];
  const PANTS = ['#2B2542', '#7A7394', '#8E7BD0', '#3FA79E'];
  const CAPS = ['#B7A5F0', '#F29A74', '#FFE38A', '#7FD6CE', '#FFFFFF'], DOGS = ['#9C7C6B', '#FFFFFF', '#2B2542', '#FFE38A'];
  const BIKES = ['#8E7BD0', '#F29A74', '#3FA79E', '#D9799F'];
  const PACK = '#F29A74', TOTE = '#FFE38A', GLOW = '#3FE0F0', WHEEL = '#2B2542';
  const night = hex => mix(hex, '#141024', 0.58);
  const tone = hex => Light.mixHex(hex, night(hex));
  const shade = (hex, k) => mix(hex, '#2B2542', k), lite = (hex, k) => mix(hex, '#FFFFFF', k);
  let artKey = '', art = null;
  function inPoly(x, y, pts) { let c = false; for (let a = 0, b = pts.length - 1; a < pts.length; b = a++) { const [xa, ya] = pts[a], [xb, yb] = pts[b]; if ((ya > y) !== (yb > y) && x < (xb - xa) * (y - ya) / (yb - ya) + xa) c = !c; } return c; }
  function rasterBox(g, P, i0, i1, j0, j1, z0, z1, cols) {
    const faces = [[[P(i0, j1, z0), P(i1, j1, z0), P(i1, j1, z1), P(i0, j1, z1)], cols.left], [[P(i1, j0, z0), P(i1, j1, z0), P(i1, j1, z1), P(i1, j0, z1)], cols.right],
      [[P(i0, j0, z1), P(i1, j0, z1), P(i1, j1, z1), P(i0, j1, z1)], cols.top]];
    for (const [pts, col] of faces) {
      const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
      g.fillStyle = col;
      for (let y = Math.floor(Math.min(...ys)); y <= Math.ceil(Math.max(...ys)); y++) for (let x = Math.floor(Math.min(...xs)); x <= Math.ceil(Math.max(...xs)); x++) if (inPoly(x + 0.5, y + 0.5, pts)) g.fillRect(x, y, 1, 1);
    }
  }
  /* A 1 px outline round whatever is on the canvas. */
  function outline(c, col) {
    const g = c.getContext('2d'), w = c.width, h = c.height, src = g.getImageData(0, 0, w, h), d = src.data, out = g.createImageData(w, h);
    const [r, gg, b] = hexToRgb(col);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const k = (y * w + x) * 4;
      if (d[k + 3]) { out.data.set(d.subarray(k, k + 4), k); continue; }
      const nb = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => { const X = x + dx, Y = y + dy; return X >= 0 && Y >= 0 && X < w && Y < h && d[(Y * w + X) * 4 + 3]; });
      if (nb) { out.data[k] = r; out.data[k + 1] = gg; out.data[k + 2] = b; out.data[k + 3] = 255; }
    }
    g.putImageData(out, 0, 0);
    return c;
  }
  function vehicle(type, color, h) {
    const along = h[0] === 'i', plus = h[1] === '+';
    const [c, g] = mkCanvas(30, 26), ox = 15, oy = 17, HW = WORLD.TW / 2, HH = WORLD.TH / 2;
    const P = (i, j, z) => [ox + (i - j) * HW, oy + (i + j) * HH - z];
    const box = (l0, l1, w0, w1, z0, z1, cols) => along ? rasterBox(g, P, l0, l1, w0, w1, z0, z1, cols) : rasterBox(g, P, w0, w1, l0, l1, z0, z1, cols);
    const body = tone(color), cols = { left: body, right: tone(shade(color, 0.22)), top: tone(lite(color, 0.28)) };
    const glass = { left: tone('#9CC7F3'), right: tone('#6FA5DE'), top: tone(lite(color, 0.4)) };
    if (type === 'bus') {
      const L = 0.55, W = 0.17;
      box(-L, L, -W, W, 1, 9, cols);
      box(-L + 0.06, L - 0.06, -W - 0.001, W + 0.001, 5, 7, { left: glass.left, right: glass.right, top: cols.top });
      box(-L, L, -W, W, 9, 9.5, { left: tone('#FFFFFF'), right: tone('#E1DAE9'), top: tone('#FFFFFF') });
    } else {
      const L = 0.28, W = 0.15, cab = plus ? [-0.2, 0.07] : [-0.07, 0.2];
      box(-L, L, -W, W, 1, 4, cols);
      box(cab[0], cab[1], -0.12, 0.12, 4, 7, glass);
    }
    g.fillStyle = tone('#2B2542');                                // wheels
    for (const t of type === 'bus' ? [-0.4, 0.4] : [-0.17, 0.17]) { const [x, y] = along ? P(t, 0.17, 0) : P(0.17, t, 0); g.fillRect(Math.round(x), Math.round(y) - 1, 1, 1); }
    return { c: ArtStyle.anchor(outline(c, tone('#5A5073')), ox, oy, 1), ox, oy };
  }
  /* People are 5 px wide and 6 tall (kids 5), drawn facing right; walking left mirrors them. Walking toward you the face
     shows under the hair; walking away the head is all hair. A look adds at most one item. */
  const BODY = {
    0: ['..H..', '..k..', '.sss.', '.sss.', '..p..', '..p..'],
    1: ['..H..', '..k..', '.sss.', '.sss.', '.p.p.', '.p.p.'],
    sit: ['..H..', '..k..', '.sss.', '.sss.', '.pp..'],
    talkL: ['..H..', '..k..', 'ksss.', '.sss.', '..p..', '..p..'],
    talkR: ['..H..', '..k..', '.sssk', '.sss.', '..p..', '..p..'],
    up: ['k.H.k', 'k.k.k', '.sss.', '.sss.', '.p.p.', '.p.p.'],          // dancing: both arms up
    run0: ['..H..', '..k..', '.sssk', 'ksss.', '.p..p', 'p....'],
    run1: ['..H..', '..k..', 'ksss.', '.sssk', 'p..p.', '....p'],
    kid0: ['..H..', '..k..', '.sss.', '..p..', '..p..'],
    kid1: ['..H..', '..k..', '.sss.', '.p.p.', '.p.p.'],
  };
  const DOG = [['...g', 'gggg', 'g..g'], ['...g', 'gggg', '.gg.']];
  const BIKE = [['..H....', '..k....', '.sssb..', '.ss.b..', '..pbb..', 'ww.b.ww', 'ww...ww'],
                ['..H....', '..k....', '.sssb..', '.ss.b..', '..bbp..', 'ww.b.ww', 'ww...ww']];
  function personRows(look, frame, back) {
    const r = BODY[frame].map(row => row.split('')), kid = String(frame).startsWith('kid'), sit = frame === 'sit';
    const set = (y, x, ch) => { if (r[y]) r[y][x] = ch; };
    if (back) set(1, 2, 'H');
    if (look.long && !kid) {
      set(1, 1, 'H'); set(1, 3, 'H');
      if (back) for (const x of [1, 2, 3]) set(2, x, 'H');                   // falling down the back
    }
    if (look.dress && !kid && !String(frame).startsWith('run')) {
      if (sit) { r[3] = 'sssss'.split(''); r[4] = r[4].map(ch => ch === 'p' ? 'k' : ch); }
      else { r[4] = 'sssss'.split(''); r[5] = r[5].map(ch => ch === 'p' ? 'k' : ch); }
    }
    if (look.item === 'pack') {
      if (back) { set(2, 1, 'f'); set(2, 2, 'c'); set(3, 1, 'c'); set(3, 2, 'c'); }      // its screen glows at night
      else { set(2, 0, 'c'); set(3, 0, 'c'); }
    }
    if (look.item === 'tote') { set(3, 4, 't'); set(4, 4, 't'); }
    if (look.item === 'cap') { set(0, 2, 'C'); set(0, 3, 'C'); }                            // the brim points the way they walk
    if (look.item === 'phone') set(3, 4, 'f');
    return r.map(row => row.join(''));
  }
  function paint(rows, col, w, h, top) {
    const [c, g] = mkCanvas(w, h);
    rows.forEach((row, y) => [...row].forEach((ch, x) => { if (col[ch]) { g.fillStyle = col[ch]; g.fillRect(x, y + top, 1, 1); } }));
    return c;
  }
  const flipRows = rows => rows.map(row => [...row].reverse().join(''));
  function person(look, frame, back, flip) {
    const col = { H: tone(HAIR[look.hair]), k: tone(SKIN[look.skin]), s: tone(SHIRTS[look.shirt]), p: tone(PANTS[look.pants]),
      C: tone(CAPS[look.cap || 0]), c: tone(PACK), t: tone(TOTE), f: GLOW };                 // the glow keeps its color by night
    const rows = personRows(look, frame, back);
    return ArtStyle.anchor(paint(flip ? flipRows(rows) : rows, col, 5, 8, frame === 'sit' ? 1 : 7 - rows.length), 2, 7, 1);
  }
  function dog(color, frame, flip) {
    const rows = DOG[frame];
    return ArtStyle.anchor(paint(flip ? flipRows(rows) : rows, { g: tone(DOGS[color]) }, 4, 3, 0), 2, 3, 1);
  }
  function bike(look, frame, back, flip) {
    const rows = BIKE[frame].map((row, y) => back && y === 1 ? '..H....' : row);
    const col = { H: tone(HAIR[look.hair]), k: tone(SKIN[look.skin]), s: tone(SHIRTS[look.shirt]), p: tone(PANTS[look.pants]),
      b: tone(BIKES[look.frame]), w: tone(WHEEL) };
    return ArtStyle.anchor(paint(flip ? flipRows(rows) : rows, col, 7, 8, 1), 3, 7, 1);
  }
  function drone(frame, worker, color = null) {                 // a delivery drone with its parcel, one of Claude's (coral, with a warm light), or a party drone in a color
    const [c, g] = mkCanvas(9, 8);
    const col = color ? { '#': tone(shade(color, 0.35)), '+': color, r: tone('#FFFFFF'), l: '#FFFFFF' }
      : { '#': tone(worker ? '#A8584A' : '#7A7394'), '+': tone(worker ? '#F29A74' : '#D6CEE2'), r: tone('#FFFFFF'), l: worker ? '#FFE38A' : '#EE4C93', w: tone('#9C7C6B') };
    if (color) worker = true;
    const rows = worker ? [frame ? 'r.....r' : '.r...r.', '.#####.', '#+++++#', '.##l##.', '...l...']
      : [frame ? 'r.....r' : '.r...r.', '.#####.', '#+++++#', '.##l##.', '...w...', '..www..'];
    rows.forEach((row, y) => [...row].forEach((ch, x) => { if (col[ch]) { g.fillStyle = col[ch]; g.fillRect(x + 1, y + 1, 1, 1); } }));
    return c;
  }
  function artSet() {
    const k = Math.round(Light.t * 20) + ArtStyle.style();
    if (k === artKey && art) return art;
    artKey = k;
    const veh = {};
    for (const h of Object.keys(HEADS)) {
      veh['bus' + h] = vehicle('bus', '#FFE38A', h);
      CAR_COLORS.forEach((col, n) => { veh['car' + n + h] = vehicle('car', col, h); });
    }
    art = { veh, people: new Map(), drones: [drone(0), drone(1)], crew: [drone(0, true), drone(1, true)], party: new Map() };
    return art;
  }
  const cached = (key, make) => { const A = artSet(); if (!A.people.has(key)) A.people.set(key, make()); return A.people.get(key); };
  const partyDroneArt = (color, frame) => { const A = artSet(), k = color + frame; if (!A.party.has(k)) A.party.set(k, drone(frame, true, color)); return A.party.get(k); };
  const lookKey = l => [l.hair, l.skin, l.shirt, l.pants, +l.long, +l.dress, l.item || '', l.cap || 0, l.frame || 0].join('.');
  /* each in the art style picked (Art): the old sprites above, or the new ones in the buildings' style */
  const PALETTE = { HAIR, SKIN, SHIRTS, PANTS, CAPS, PACK, TOTE, GLOW, BIKES };
  const personArt = (look, frame, back, flip) => cached('p' + lookKey(look) + '.' + frame + '.' + (+back) + (+flip), () => ArtStyle.isNew() ? ArtStyle.person(look, frame, back, flip, PALETTE) : person(look, frame, back, flip));
  const dogArt = (color, frame, flip) => cached('d' + color + '.' + frame + '.' + (+flip), () => ArtStyle.isNew() ? ArtStyle.dog(DOGS[color], frame, flip) : dog(color, frame, flip));
  const bikeArt = (look, frame, back, flip) => cached('b' + lookKey(look) + '.' + frame + '.' + (+back) + (+flip), () => ArtStyle.isNew() ? ArtStyle.bike(look, frame, back, flip, PALETTE) : bike(look, frame, back, flip));
  /* Which way someone moves, in tiles: round the loop, or along a path. Toward you is +i or +j; to the right is +i or -j. */
  const LOOP = [[1, 0], [0, 1], [-1, 0], [0, -1]];
  function heading(q) {
    if (q.path && (q.mode === 'path' || q.mode === 'fade')) {
      const [a, b] = q.path, di = b[0] - a[0], dj = b[1] - a[1], n = Math.hypot(di, dj);
      if (n > 1e-6) return [di / n, dj / n];
    }
    const [a, b] = LOOP[sideOf(q.p)];
    return [a * q.dir, b * q.dir];
  }
  const facing = hd => ({ back: !!hd && hd[0] + hd[1] < 0, flip: !!hd && hd[0] - hd[1] < 0 });

  /* ---------- the map asks for these ---------- */
  /* `seen(box)`, when the map gives it, says whether a box of the map shows: who does not is neither made ready nor
     handed over, so the map neither sorts nor draws them (Traffic Too Heavy, Round 1, B1, "Nothing drawn where you cannot see it"). The
     pigeons still hear of everyone. */
  function items(seen = null) {
    const out = [], A = artSet(), toW = MapView.tileToWorld, beatNow = performance.now(), fine = ArtStyle.isNew();
    const near = (x, y) => !seen || seen({ x0: x - 8, x1: x + 8, y0: y - 12, y1: y + 6 });
    const dark = Light.t;                                          // 0 by day, 1 at night
    for (const c of cars) {
      const [i, j] = carPos(c), [x, y] = toW(i, j), a = A.veh[(c.type === 'bus' ? 'bus' : 'car' + c.color) + c.h];
      const [ha, hb] = HEADS[c.h], half = c.len / 2, toward = ha > 0 || hb > 0, box = { x0: x - 26, x1: x + 26, y0: y - 17, y1: y + 18 };
      if (seen && !seen(box)) continue;
      out.push({ i, j, key: i + j, box, draw: g => {
        if (dark > 0.3) {                                          // the beam on the road ahead
          const [rx, ry] = [-hb, ha], k = Math.min(1, (dark - 0.3) / 0.4);
          const p0 = toW(i + ha * half, j + hb * half), pl = toW(i + ha * (half + 0.9) + rx * 0.28, j + hb * (half + 0.9) + ry * 0.28), pr = toW(i + ha * (half + 0.9) - rx * 0.28, j + hb * (half + 0.9) - ry * 0.28);
          if (fine) ArtMore.drawBeam(g, x, y, [p0, pl, pr].map(([a, b]) => [a - x, b - y]), k);   // bands of light on the buildings' pixels (0.3.28)
          else {
            g.fillStyle = `rgba(255, 236, 170, ${0.28 * k})`;
            g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(pl[0], pl[1]); g.lineTo(pr[0], pr[1]); g.closePath(); g.fill();
          }
        }
        ArtStyle.put(g, fine ? ArtStyle.car(c, CAR_COLORS) : a.c, x, y);
        if (dark > 0.3 && !fine) {                                 // the new cars carry their own lamps
          const [rx, ry] = [-hb, ha], w = c.type === 'bus' ? 0.1 : 0.08;
          const end = toward ? half : -half, col = toward ? '#FFF2B8' : '#EE4C93';
          g.fillStyle = col;
          for (const sgn of (toward ? [1, -1] : [1, -1])) {
            const [lx, ly] = toW(i + ha * end + rx * w * sgn, j + hb * end + ry * w * sgn);
            g.fillRect(Math.round(lx), Math.round(ly) - 2, 1, 1);
          }
        }
      } });
    }
    const shadow = !ArtMore.shadows() ? () => {} : fine ? ArtStyle.shadow : (g, x, y, w) => { g.fillStyle = 'rgba(43, 37, 66, 0.28)'; g.fillRect(Math.round(x) - (w >> 1), Math.round(y), w, 1); };
    const crowd = [];                                              // where people stand, for the pigeons to shy from (1.0.11)
    for (const q of people) {
      const at = here(q);
      if (!at) continue;
      const moving = q.mode === 'walk' || q.mode === 'path', n = Math.floor(q.walked / 0.16) % 2;
      const beat = q.mode === 'dance' ? Math.floor(beatNow / 250 + q.ph * 4) : 0;    // dancing: arms up, one arm out, up, the other, a hop on each up
      const [bi, bj] = at, frame = q.mode === 'sit' ? 'sit' : q.mode === 'dance' ? (fine ? ArtStyle.danceFrame(beatNow, q.ph) : ['up', 'talkL', 'up', 'talkR'][beat % 4])
        : moving ? (q.run ? 'run' + n : fine ? ArtStyle.walkFrame(q.walked) : n) : q.talk === 1 ? 'talkL' : q.talk === 2 ? 'talkR' : 0;
      const hd = q.mode === 'sit' ? null : heading(q);
      const { back, flip } = q.mode === 'dance' ? { back: q.danceBack, flip: Math.floor(beat / 4 + q.ph * 2) % 2 === 1 } : facing(hd);
      const [i, j] = q.mode === 'sit' ? [bi, bj] : [bi + q.lat, bj - q.lat];
      const [x, y] = toW(i, j);
      crowd.push([i, j]);
      if (!near(x, y)) continue;
      const img = personArt(q.look, frame, back, flip), lift = q.mode === 'sit' ? 3 : q.mode === 'dance' && !fine && beat % 2 === 0 ? 1 : 0;   // the new dance hops in its frames
      /* only someone fading in or out is drawn see-through: the rest leave the map's setting as it is (Traffic Too Heavy, Round 1, B1; until
         then each set it twice a drawing, to what it already was) */
      const faded = (g, f) => { const a = Math.max(0, Math.min(1, q.alpha)); if (a >= 1) { f(); return; } g.globalAlpha = a; f(); g.globalAlpha = 1; };
      out.push({ i, j, key: i + j, box: { x0: x - 3, x1: x + 3, y0: y - 9, y1: y + 2 }, draw: g => faded(g, () => {
        if (q.mode !== 'sit') shadow(g, x, y, 3);
        ArtStyle.put(g, img, x, y - lift);
      }) });
      if (q.buddy && hd) {                                         // a kid or a dog, a step to the walker's right
        const bi2 = i - hd[1] * 0.12, bj2 = j + hd[0] * 0.12, [x2, y2] = toW(bi2, bj2);
        const kid = q.buddy.kind === 'kid';
        const bimg = kid ? personArt(q.buddy.look, moving ? 'kid' + n : 'kid0', back, flip) : dogArt(q.buddy.color, moving ? n : 0, flip);
        out.push({ i: bi2, j: bj2, key: bi2 + bj2, box: { x0: x2 - 3, x1: x2 + 3, y0: y2 - 8, y1: y2 + 2 }, draw: g => faded(g, () => {
          shadow(g, x2, y2, kid ? 3 : 4);
          ArtStyle.put(g, bimg, x2, y2);
        }) });
      }
    }
    for (const q of riders) {
      const at = here(q);
      if (!at) continue;
      const [i, j] = at, [x, y] = toW(i, j), { back, flip } = facing(heading(q));
      crowd.push([i, j]);
      if (!near(x, y)) continue;
      const img = bikeArt(q.look, Math.floor(q.walked / 0.25) % 2, back, flip);
      out.push({ i, j, key: i + j, box: { x0: x - 4, x1: x + 4, y0: y - 9, y1: y + 2 }, draw: g => {
        shadow(g, x, y, 5);
        ArtStyle.put(g, img, x, y);
      } });
    }
    const more = Parade.items()                                    // Saturday's parade, down the avenue in front
      .concat(Critters.items(crowd),                               // pigeons, ducks and fireflies, among the people (1.0.11)
        typeof Locals !== 'undefined' ? Locals.items() : []);      // the leaders out in the city, once the cafe is built
    for (const q of more) if (!seen || !q.box || seen(q.box)) out.push(q);
    return out;
  }
  function drawGroundOld(g) {                                   // drone shadows, under everything else
    if (!ArtMore.shadows()) return;
    const toW = MapView.tileToWorld;
    g.fillStyle = 'rgba(43, 37, 66, 0.22)';
    for (const d of drones.concat(cdrones, pdrones)) { const [x, y] = toW(d.i, d.j); g.fillRect(Math.round(x) - 2, Math.round(y), 5, 1); g.fillRect(Math.round(x) - 1, Math.round(y) + 1, 3, 1); }
  }
  function drawAirOld(g) {                                      // drones, over everything
    const A = artSet(), toW = MapView.tileToWorld;
    for (const d of drones) {
      const [x, y] = toW(d.i, d.j), bob = d.hold > 0 ? Math.round(Math.sin(d.spin * 1.7)) : 0;
      g.drawImage(A.drones[Math.floor(d.spin * 8) % 2], Math.round(x) - 4, Math.round(y) - d.alt - 4 + bob);
    }
    for (const d of cdrones) {
      const [x, y] = toW(d.i, d.j), bob = d.hold > 0 ? Math.round(Math.sin(d.spin * 2.1)) : 0;
      g.drawImage(A.crew[Math.floor(d.spin * 10) % 2], Math.round(x) - 4, Math.round(y) - Math.round(d.alt) - 4 + bob);
    }
    for (const d of pdrones) {
      const [x, y] = toW(d.i, d.j);
      g.drawImage(partyDroneArt(d.color, Math.floor(d.spin * 10) % 2), Math.round(x) - 4, Math.round(y) - Math.round(d.alt) - 4);
    }
  }
  function reset() {
    NU = WORLD.NU; NV = WORLD.NV; wkey = worldKey(); crossCache.clear(); busy.clear(); seats.clear();
    refreshWeights();
    const n = vehicleCounts();
    cars = [];
    for (let k = 0; k < n.cars; k++) { const c = spawnCar('car'); if (c) cars.push(c); }
    for (let k = 0; k < n.buses; k++) { const c = spawnCar('bus'); if (c) cars.push(c); }
    cdrones = []; lastCrew = -1e9; parties = new Map(); pdrones = []; jdrones = []; jitems = []; waitSeen = null;
    drones = Array.from({ length: n.drones }, () => { const [i, j] = droneTarget(); return { i, j, to: droneTarget(), alt: 64 + Math.round(R() * 16), sp: 0.7 + R() * 0.3, hold: 0, spin: R() * 5 }; });
    people = []; indoors = [];
    while (people.length < baseCount()) people.push(spawnPerson());
    for (const [k, n] of extraTargets()) {                         // the crowds round busy buildings, already out
      const [u, v] = k.split(',').map(Number);
      for (let m = 0; m < n; m++) { const q = newPerson(u, v, R() * PER()); q.home = k; people.push(q); }
    }
    riders = [];
    while (riders.length < riderCount()) { const [u, v] = blockPick(); riders.push(newRider(u, v, R() * PER())); }
    ready = true;
  }
  const worldKey = () => [WORLD.NU, WORLD.NV, WORLD.OU, WORLD.OV].join();
  function step(t) {
    if (!ready || wkey !== worldKey()) reset();
    const dt = last ? Math.min(0.1, (t - last) / 1000) : 0;
    last = t;
    if (t - lastW > 5000) { refreshWeights(); lastW = t; }
    /* The map wakes only when something is due (0.2.14), about 20 times a second for the street, so the time since the
       last step is walked in steps of a screen frame at most, as a 60 Hz screen stepped it. */
    const n = Math.max(1, Math.ceil(dt / STEP_MAX)), h = dt / n, fine = ArtStyle.isNew();   // the new art brings the drones' jobs and the crew's moods
    layNow = MapView.layout();
    try {
      for (let k = 1; k <= n; k++) {
        const tk = t - (n - k) * h * 1000;
        updateCars(h, tk); updatePeople(h, tk); updateRiders(h, tk); updateDrones(h);
        if (fine) { updateCrewMoods(h, tk); updateJobs(h, tk); } else updateCrew(h);
        updateParties(h, tk);
      }
      if (fine) crewMoods(t); else crew(t);
    } finally { layNow = null; }
    Parade.step(dt);
    if (typeof Locals !== 'undefined') Locals.step(dt, t);         // the leaders' own lives, on the street's beat
    if (beatOf(t) !== beatOf(lastDraw)) { lastDraw = t; return true; }      // drawn on the city's beat
    return false;
  }
  const STEP_MAX = 0.0175;
  return {
    /* Still: nothing moves, whatever the button says */
    active: () => on && !Motion.still(), isOn: () => on, step, nextIn: toBeat, items, reset, party, copters, PALETTE, avenueClear,
    drawGround: g => { Parade.drawGround(g); (ArtStyle.isNew() ? drawGroundNew : drawGroundOld)(g); }, drawAir: g => { Parade.drawAir(g); (ArtStyle.isNew() ? drawAirNew : drawAirOld)(g); },
    /* a task ticked: a free Flutter ships it; Claude's update landed: a Copter brings it (new art only) */
    ticked: p => jShip(p), mail: p => jMail(p),
    setOn: v => { on = !!v; try { localStorage.setItem(KEY, on ? '1' : '0'); } catch (e) { /* this visit only */ } last = 0; },
    stats: () => ({ cars: cars.filter(c => c.type === 'car').length, buses: cars.filter(c => c.type === 'bus').length, drones: drones.length, crew: cdrones.filter(d => !d.leaving).length, people: people.length, extras: people.filter(q => q.home).length, bikes: riders.length }),
    busyness: p => busyness(p),
    /* the sidewalks, for whoever else walks them: a block's loop, its length, and where it can be crossed */
    walk: { loopPt, per: () => PER(), side: () => SIDE(), SW, lotA0: u => lotA0(u) },
    crowd: () => DB.city.crowd,
    setCrowd: v => { if (!(v in CROWD_PER)) return; DB.city.crowd = v; persistSoon(); lastBalance = 0; },
    _state: () => ({ cars, people, riders, drones, cdrones, busy, parties, pdrones, jdrones, jitems, indoors }),
    _pictures: () => (art ? art.people.size : 0),                       // how many small pictures of people are kept, for the tests
    _crewStart: k => crewStart(k),                                       // where a crew drone sets off from (1.0.0, K5)
    _repeats: () => repeatsBack(),
    copied: p => jBack(p),                                      // a schedule's new copy is fetched to its roof, as a repeat coming back (0.3.31)
    _curbs: (u, v) => [...curbsOf(u, v)],
    /* for the tests: a look, and the sprite rows and canvases the map draws */
    _look: () => newLook(), _rows: (look, frame, back) => personRows(look, frame, back),
    _sprite: (look, frame, back, flip) => personArt(look, frame, back, flip),
  };
})();
