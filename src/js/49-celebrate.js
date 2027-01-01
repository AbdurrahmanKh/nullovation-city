/* Celebrations (the sixth task idea, Celebrations, Rounds 1 and 2). Every tick sets off small particles round its
   building (T1), never a firework: a burst like the gold stars his decision rounds tool throws when its name is
   typed. 16 fly out of the building's middle, drift down and twinkle out over 1.5 seconds. Each building picks its
   kind in the project view's Building panel (T2), and starts on stars (T3). Particles are pixel art at the map's
   scale, about the size of the people, with the city's 1 px dark outline, and keep their colors at night, like the
   neon.
   Finishing a milestone of 2 tasks or more (S1) throws a 30 second street party round its building (S2): the building's
   particles burst every 2 seconds or so, party lights hang over its four streets, and, with the traffic on, a crowd
   dances round the block, six party drones loop over it and a bus pulls up to watch (those three live in Traffic).
   Proxima Pace announces it, with Go to it. A milestone throws its party once a day. Motion on Still shows none of it.
   An attack's party has parts and a tune of its own (The Attack Celebration, Round 1): it waits until its building is in
   view, as a push's rocket does, and comes as that rocket writes its version; its Copters set off a burst for each
   merged task, one after another, then turn round the building in one ring and the crew in another, each Copter lighting
   the street under it; and the building's leader stands on its grass and waves. */
const Celebrate = (() => {
  const KEY = 'nullovation-city:celebrate';
  const BURST_MS = 1500, BURST_N = 16, PARTY_EVERY = 2000, MIN_TASKS = 2;
  let PARTY_MS = 30000;
  const R = Math.random;

  /* ---------- the kinds: rows of letters in the city palette, drawn with a 1 px dark outline ---------- */
  const C = { K: '#2B2542', W: '#FFFFFF', g: '#F2C75C', y: '#FFE38A', G: '#58AF80', L: '#74C997', l: '#A9E2BE', P: '#EE4C93',
    p: '#F4A3C3', c: '#3FE0F0', t: '#7FD6CE', v: '#8E7BD0', a: '#B7A5F0', i: '#E0D8FB', s: '#6FA5DE', S: '#9CC7F3', o: '#F29A74' };
  const ZERO = ['.x.', 'x.x', 'x.x', 'x.x', '.x.'], ONE = ['.x.', 'xx.', '.x.', '.x.', 'xxx'];
  const tint = (rows, k) => ({ rows, sub: { x: k } });
  const DEFS = {
    stars: { colors: ['g'], frames: [{ rows: ['..y..', '.yyg.', 'yyggg', '.ggg.', '.g.g.'] }] },
    binary: { colors: ['c'], frames: [tint(ZERO, 'c'), tint(ONE, 'c')] },
    'gold-binary': { colors: ['g'], frames: [tint(ZERO, 'g'), tint(ONE, 'g')] },
    dollars: { colors: ['L'], frames: [{ rows: ['..G..', '.LLL.', 'L.G..', '.LLL.', '..G.L', '.LLL.', '..G..'] }] },
    lightning: { colors: ['y'], frames: [{ rows: ['...y', '..yy', '.yy.', 'yyyy', '.yy.', 'yy..', 'y...'] }] },
    sparkles: { colors: ['g'], frames: [{ rows: ['..y..', '..y..', 'yyWgg', '..g..', '..g..'] }] },
    hearts: { colors: ['P'], frames: [{ rows: ['pP.PP', 'PPPPP', '.PPP.', '..P..'] }] },
    leaves: { colors: ['L'], frames: [{ rows: ['...LL', '..LlL', '.LlL.', 'LLL..', 'G....'] }] },
    buttons: { colors: ['P', 't', 'g', 's'], frames: ['P', 't', 'g', 's'].map(k => tint(['.x.', 'xWx', '.x.'], k)).concat([{ rows: ['.i.', 'iii', '.i.'] }]) },
    bubbles: { colors: ['W'], frames: [{ rows: ['.WWWWW.', 'WWWWWWW', 'WvWvWvW', '.WWWWW.', '.W.....'] }] },
    coins: { colors: ['g'], turns: true, frames: [{ rows: ['.yy.', 'yWyg', 'yygg', 'yggg', '.gg.'] }, { rows: ['yg', 'Wg', 'yg', 'yg', 'gg'] }, { rows: ['g', 'g', 'g', 'g', 'g'] }] },
    confetti: { colors: ['P', 'c', 'g', 's', 'L', 'a', 'o'],
      frames: [['xx', 'xx'], ['xxx'], ['x', 'x', 'x']].flatMap(rows => ['P', 'c', 'g', 's', 'L', 'a', 'o'].map(k => tint(rows, k))) },
  };
  const defOf = id => DEFS[id] || DEFS.stars;
  const kindOf = p => (p && PARTICLE_IDS.includes(p.particles) ? p.particles : 'stars');
  /* The colors a kind shows, for the party drones. */
  const colorsOf = id => defOf(id).colors.map(k => C[k]);
  const sprites = new Map();
  function sprite(id, n) {
    const key = id + ':' + n;
    if (sprites.has(key)) return sprites.get(key);
    const f = defOf(id).frames[n], w = f.rows[0].length + 2, hgt = f.rows.length + 2;
    const [c, g] = mkCanvas(w, hgt), on = new Set();
    f.rows.forEach((row, y) => [...row].forEach((ch, x) => {
      const k = (f.sub && f.sub[ch]) || ch;
      if (ch !== '.' && C[k]) { g.fillStyle = C[k]; g.fillRect(x + 1, y + 1, 1, 1); on.add((x + 1) + ',' + (y + 1)); }
    }));
    g.fillStyle = C.K;                                               // the city's 1 px dark outline
    for (let y = 0; y < hgt; y++) for (let x = 0; x < w; x++) {
      if (on.has(x + ',' + y)) continue;
      if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => on.has((x + dx) + ',' + (y + dy)))) g.fillRect(x, y, 1, 1);
    }
    const s = { c, w, h: hgt };
    sprites.set(key, s);
    return s;
  }
  /* The frame a particle shows: coins turn as they fly (full, half, edge, half); the rest keep their own. */
  function frameOf(id, q, now) {
    const d = defOf(id);
    if (d.turns) return [0, 1, 2, 1][Math.floor(now / 125 + q.ph * 4) % 4];
    return q.f % d.frames.length;
  }

  /* ---------- a burst: out from the building's middle, a little fall, then a twinkle ---------- */
  let bursts = [];
  function parts(n = BURST_N) {
    return Array.from({ length: n }, (_, k) => {
      const a = R() * Math.PI * 2, d = 24 + R() * 26;
      return { dx: Math.cos(a) * d, dy: Math.sin(a) * d * 0.75 - 10, delay: R() * 100, f: k, ph: R() };
    });
  }
  function burst(p, at = performance.now()) {
    if (!p || Motion.still()) return;
    bursts.push({ pid: p.id, t0: at, parts: parts() });
    MapView.kick();
  }
  const ease = u => 1 - Math.pow(1 - u, 3);                       // close to that burst's cubic-bezier(.2, .7, .3, 1)
  /* One burst at time now, round the point ox, oy, in map pixels; scale shrinks it for the picker's tiles. */
  function drawBurst(g, id, b, ox, oy, now, scale = 1) {
    if (ArtMore.more()) return ArtMore.drawBurst(g, id, b, ox, oy, now, scale, BURST_MS);   // finer and lit, with the new art (0.3.28)
    const d = defOf(id);
    for (const q of b.parts) {
      const u = (now - b.t0 - q.delay) / BURST_MS;
      if (u <= 0 || u >= 1) continue;
      const e = ease(u), x = ox + q.dx * e * scale, y = oy + (q.dy + 14 * u) * e * scale;
      if (u > 0.8) {                                               // it twinkles out as a dot of its own color
        g.fillStyle = C[d.colors[q.f % d.colors.length]];
        const s = u > 0.9 ? 1 : 2;
        g.fillRect(Math.round(x - s / 2), Math.round(y - s / 2), s, s);
        continue;
      }
      const s = sprite(id, frameOf(id, q, now));
      g.drawImage(s.c, Math.round(x - s.w / 2), Math.round(y - s.h / 2));
    }
  }

  /* ---------- the street party ---------- */
  let parties = new Map();                                          // project id -> { pid, mid, t0, until, next }
  /* ms: the day each milestone had its party; wait: project id -> the attack's party it is owed */
  const load = () => { try { const v = JSON.parse(localStorage.getItem(KEY) || 'null'); if (v && typeof v === 'object' && v.ms) return { ms: v.ms, wait: v.wait && typeof v.wait === 'object' ? v.wait : {} }; } catch (e) { /* nothing kept */ } return { ms: {}, wait: {} }; };
  let state = load();
  window.addEventListener('storage', e => { if (e.key === KEY) { state = load(); MapView.kick(); } });   // another tab is owed one, or had it
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* this visit only */ } };
  /* A tick anywhere: its particles, and a party when it finished its milestone. */
  function ticked(p, t) {
    if (!p || !t) return;
    burst(p);
    if (!t.milestoneId) return;
    const m = (p.milestones || []).find(x => x.id === t.milestoneId);
    const ts = p.todos.filter(x => x.milestoneId === t.milestoneId);
    if (!m || ts.length < MIN_TASKS || !ts.every(x => x.done)) return;      // a repeat is never done, so its milestone never finishes
    const today = ymd(Date.now());
    if (state.ms[m.id] === today) return;                         // once a day: unticking and ticking again throws no second one
    state.ms[m.id] = today;
    for (const k of Object.keys(state.ms)) if (state.ms[k] !== today) delete state.ms[k];
    save();
    party(p, m, ts.length);
  }
  /* An attack over with a task merged throws its street party round its building, the reports' holder saying it at once
     (Attack Experience, Round 1, L3; Round 2, M1: none when nothing merged). The party itself waits in this browser until
     you would see it (The Attack Celebration, Round 1, W1), one a building: two attacks' tasks burst in the one party. */
  function attackParty(p, a) {
    const n = p && a ? a.tasks.filter(x => x.merged).length : 0;
    if (!n) return;
    const m = { id: 'attack:' + a.id, name: 'The attack' };
    state = load();
    const had = state.wait[p.id];
    state.wait[p.id] = { mid: m.id, n: n + (had ? had.n : 0), at: Date.now() };
    save();
    MapView.kick();
    if (typeof Proxima !== 'undefined') Proxima.announce(p, m, n, a);
  }
  function party(p, m, n) {
    if (!Motion.still()) start(p, m.id);
    if (typeof Proxima !== 'undefined') Proxima.announce(p, m, n, null);
  }
  /* merged: how many tasks an attack's party has a burst for; 0 for a milestone's. */
  const BURST_GAP = 420, SALVO_MS = 4600, SALVO_AT = 500;          // the bursts' beat, quicker with many, and when the first goes
  function start(p, mid, merged = 0) {
    const now = performance.now(), gap = merged ? Math.min(BURST_GAP, SALVO_MS / merged) : 0, ms = PARTY_MS + merged * gap;
    parties.set(p.id, { pid: p.id, mid, t0: now, until: now + ms, next: now + (merged ? SALVO_AT + merged * gap + 900 : PARTY_EVERY), merged, gap, done: 0 });
    if (typeof Traffic !== 'undefined' && Traffic.active() && p.plot) Traffic.party(p.plot.u, p.plot.v, now + ms, colorsOf(kindOf(p)), merged);
    if (typeof Sound !== 'undefined') Sound.party(p, ms, merged > 0);          // its cheer and music (0.1.78)
    MapView.kick();
  }
  /* The attacks' parties that wait: each starts once its building has been in view a moment and its rocket, when it has
     one, is up and writing its version. */
  const SETTLE = 700;
  const near = new Map();                                           // when each waiting building came into view
  function begin(now) {
    for (const pid of Object.keys(state.wait)) {
      const p = getProject(pid);
      if (!p || !Rocket.inSight(p)) { near.delete(pid); continue; }
      if (!near.has(pid)) near.set(pid, now);
      if (now - near.get(pid) < SETTLE || !Rocket.written(pid, now)) continue;
      const w = state.wait[pid];
      near.delete(pid);
      state = load(); delete state.wait[pid]; save();
      start(p, w.mid, w.n);
    }
  }
  /* The attack's drones stay by the building for the party that is about to start; one not seen within a few seconds lets
     them go, and brings drones of its own when it comes. */
  const HOLD_MS = 12000;
  const holds = p => { const w = p && state.wait[p.id]; return w && (Date.now() - w.at < HOLD_MS || !Rocket.written(p.id, performance.now())) && !Motion.still() ? w : null; };
  /* One burst for each merged task, set off by the Copters one after another. */
  function salvo(p, pt, now) {
    while (pt.done < pt.merged && now >= pt.t0 + SALVO_AT + pt.done * pt.gap) {
      const cs = p.plot && typeof Traffic !== 'undefined' && Traffic.active() ? Traffic.copters(p.plot.u, p.plot.v) : [], d = cs[pt.done % (cs.length || 1)];
      const b = { pid: p.id, t0: now, parts: parts(BURST_N + 2) };
      if (d) { const [x, y] = MapView.tileToWorld(d.i, d.j); b.at = [x, y - d.alt + 4]; }
      bursts.push(b);
      pt.done++;
    }
  }
  /* Each frame: the bursts that are done go, a party bursts every 2 seconds or so, and ends after 30. True while
     anything is moving. */
  function step(now) {
    if (Motion.still()) { if (bursts.length || parties.size) { bursts = []; parties.clear(); return true; } return false; }
    begin(now);
    bursts = bursts.filter(b => now - b.t0 < BURST_MS + 120 && getProject(b.pid));
    for (const [id, pt] of [...parties]) {
      const p = getProject(id);
      if (!p || now >= pt.until) { parties.delete(id); continue; }
      if (pt.merged) salvo(p, pt, now);
      if (now >= pt.next) { bursts.push({ pid: id, t0: now, parts: parts() }); pt.next = now + PARTY_EVERY - 250 + R() * 500; }
    }
    return bursts.length > 0 || parties.size > 0;
  }

  /* ---------- the party lights: strings across the four streets round the block, glowing at night ---------- */
  const BULBS = ['#EE4C93', '#FFE38A', '#3FE0F0', '#B7A5F0', '#74C997'];
  const POLE = 11, SAG = 3;
  const tone = hex => Light.mixHex(hex, mix(hex, '#141024', 0.58));
  function strings(u, v) {
    const { MARGIN, PITCH, S } = WORLD, a0 = MARGIN + u * PITCH, a1 = a0 + S, b0 = MARGIN + v * PITCH, b1 = b0 + S;
    const out = [];
    for (const f of [0.2, 0.5, 0.8]) {
      const i = a0 + S * f, j = b0 + S * f;
      out.push([[a0 - 0.15, j], [a0 - 1.85, j]], [[a1 + 0.15, j], [a1 + 1.85, j]], [[i, b0 - 0.15], [i, b0 - 1.85]], [[i, b1 + 0.15], [i, b1 + 1.85]]);
    }
    return out;
  }
  function drawString(g, A, B, now, n) {
    const toW = MapView.tileToWorld, [xa, ya] = toW(...A), [xb, yb] = toW(...B);
    if (ArtMore.more()) return ArtMore.drawString(g, xa, ya, xb, yb, now, n, POLE, SAG);   // poles with a cap and a foot, bulbs that glow at night (0.3.28)
    g.fillStyle = tone('#5A5073');
    for (const [x, y] of [[xa, ya], [xb, yb]]) g.fillRect(Math.round(x), Math.round(y) - POLE, 1, POLE);
    g.fillStyle = tone('#D6CEE2');
    for (const [x, y] of [[xa, ya], [xb, yb]]) g.fillRect(Math.round(x), Math.round(y) - POLE - 1, 1, 1);
    const steps = Math.max(2, Math.round(Math.max(Math.abs(xb - xa), Math.abs(yb - ya))));
    const beat = Math.floor(now / 450);
    for (let k = 0; k <= steps; k++) {
      const s = k / steps, x = Math.round(xa + (xb - xa) * s), y = Math.round(ya + (yb - ya) * s - POLE - SAG * 4 * s * (1 - s));
      g.fillStyle = tone('#7A7394'); g.fillRect(x, y, 1, 1);
      if (k % 2 === 1 && k < steps) { g.fillStyle = BULBS[((k - 1) / 2 + beat + n) % BULBS.length]; g.fillRect(x, y + 1, 1, 1); }   // the lights chase along
    }
  }
  /* The strings, as figures the map sorts by depth, so a building in front hides the ones behind it. */
  function items() {
    if (!parties.size) return [];
    const out = [], toW = MapView.tileToWorld, now = performance.now();
    for (const pt of parties.values()) {
      const p = getProject(pt.pid);
      if (!p || !p.plot) continue;
      strings(p.plot.u, p.plot.v).forEach(([A, B], n) => {
        const [xa, ya] = toW(...A), [xb, yb] = toW(...B), i = (A[0] + B[0]) / 2, j = (A[1] + B[1]) / 2;
        out.push({ i, j, key: i + j, light: true, box: { x0: Math.min(xa, xb) - 2, x1: Math.max(xa, xb) + 2, y0: Math.min(ya, yb) - POLE - SAG - 2, y1: Math.max(ya, yb) + 2 },
          draw: g => drawString(g, A, B, now, n) });
      });
      if (pt.merged) lights(p, out);
    }
    return out;
  }
  /* Each Copter of an attack's party lights the street under it. Its light is sorted a little farther out than it flies,
     so the building hides the ones behind it and none falls on its front. */
  function lights(p, out) {
    if (typeof Traffic === 'undefined' || !Traffic.active()) return;
    const { MARGIN, PITCH, S } = WORLD, ci = MARGIN + p.plot.u * PITCH + S / 2, cj = MARGIN + p.plot.v * PITCH + S / 2;
    Traffic.copters(p.plot.u, p.plot.v).forEach((d, n) => {
      const [x, y] = MapView.tileToWorld(d.i, d.j), i = ci + (d.i - ci) * 1.5, j = cj + (d.j - cj) * 1.5, c = cone(BULBS[n % BULBS.length], Math.max(8, Math.round(d.alt) - 3));
      out.push({ i, j, key: i + j, beam: true, box: { x0: x - 12, x1: x + 12, y0: y - d.alt, y1: y + 6 }, draw: g => ArtStyle.put(g, c, x, y) });
    });
  }
  /* A Copter's light h map px tall, widening to a pool on the street: one picture for each color, height and light. */
  let cones = new Map();
  function cone(hex, h) {
    const t = Math.round(Light.t * 10) / 10, key = [hex, h, t].join(), a = 0.2 + 0.2 * t;
    if (cones.has(key)) return cones.get(key);
    if (cones.size > 200) cones = new Map();
    const W = 44, [c, g] = mkCanvas(W, h * 2 + 12), row = (y, w, k) => g.fillRect(W / 2 - w, y, w * 2, k);
    g.fillStyle = hex;
    g.globalAlpha = a * 0.75;
    for (let k = 0; k < h; k++) row(k * 2, Math.round((1 + 9 * k / h) * 2), 2);
    g.globalAlpha = a + 0.16;
    for (let q = -10; q <= 10; q++) row(h * 2 + q, Math.round(21 * Math.sqrt(1 - q * q / 108)), 1);
    ArtStyle.anchor(c, W / 2, h * 2);
    cones.set(key, c);
    return c;
  }
  /* The building a leader is at the party of, its party's start and its end; null with none (Locals draws it there). */
  function hosted(id) {
    for (const pt of parties.values()) {
      const p = pt.merged ? getProject(pt.pid) : null, l = p && p.plot && leaderOf(p);
      if (l && l.id === id) return { p, t0: pt.t0, until: pt.until };
    }
    return null;
  }
  /* The particles, over everything but the bubbles. geomOf gives a building's place on the map, or null. */
  function drawAir(g, geomOf) {
    if (!bursts.length) return;
    const now = performance.now();
    for (const b of bursts) {
      const p = getProject(b.pid), geo = p && geomOf(b.pid);
      if (!geo) continue;
      drawBurst(g, kindOf(p), b, ...(b.at || [geo.X, geo.top + 0.42 * (geo.base - geo.top)]), now);
    }
  }

  /* ---------- the picker in the Building panel: a tile per kind, which plays its burst while pointed at ---------- */
  function tile(id) {
    const W = 40, H = 30, sc = Math.max(2, Math.round(2 * (window.devicePixelRatio || 1)));
    const [c, g] = mkCanvas(W * sc, H * sc);
    c.style.width = W * 2 + 'px'; c.style.height = H * 2 + 'px';
    let b = null, timer = 0;
    const still = () => {                                          // at rest: three of them, as if mid-burst
      g.setTransform(sc, 0, 0, sc, 0, 0); g.imageSmoothingEnabled = false; g.clearRect(0, 0, W, H);
      const d = defOf(id);
      [[12, 13, 0], [27, 10, 1], [20, 21, 2]].forEach(([x, y, k]) => { if (ArtMore.more()) { ArtStyle.put(g, ArtMore.sprite(id, id === 'confetti' ? k * 3 : k % ArtMore.nFrames(id)), x, y); return; } const s = sprite(id, k % d.frames.length); g.drawImage(s.c, Math.round(x - s.w / 2), Math.round(y - s.h / 2)); });
    };
    const paint = () => {
      if (!c.isConnected) { stop(); return; }
      const now = performance.now();
      if (!b || now - b.t0 > BURST_MS + 200) b = { t0: now, parts: parts() };
      g.setTransform(sc, 0, 0, sc, 0, 0); g.imageSmoothingEnabled = false; g.clearRect(0, 0, W, H);
      drawBurst(g, id, b, W / 2, H / 2 + 2, now, 0.42);
    };
    const play = () => { if (timer || Motion.still()) return; b = null; paint(); timer = setInterval(paint, 40); };
    const stop = () => { clearInterval(timer); timer = 0; still(); };
    still();
    return { canvas: c, play, stop };
  }
  /* The Building panel's section: Stars pressed until another kind is picked. */
  function picker(p, onPick) {
    const grid = h('div', { class: 'pv-particles', role: 'group', 'aria-label': 'Particles' });
    for (const [id, name] of PARTICLE_KINDS) {
      const t = tile(id), on = kindOf(p) === id;
      const btn = h('button', { class: 'pick-particle' + (on ? ' on' : ''), type: 'button', 'aria-pressed': String(on), 'data-kind': id, title: name,
        onclick: () => { if (kindOf(p) !== id) { p.particles = id; changed(p, { touch: false }); } burst(p); onPick && onPick(id); },
        onmouseenter: t.play, onmouseleave: t.stop, onfocus: t.play, onblur: t.stop },
        h('span', { class: 'pick-particle-art' }, t.canvas), h('span', { class: 'pick-particle-name' }, name));
      grid.append(btn);
    }
    return grid;
  }

  /* A tick whose building is out of sight bursts round the control that ticked it (UX inspection, F4.2): the building's
     own particles, in the page, flying out and fading in a second; none on Still. */
  function burstAt(p, rect) {
    if (!rect || (typeof Motion !== 'undefined' && Motion.still())) return;
    const id = kindOf(p), n = defOf(id).frames.length, box = h('div', { class: 'tick-burst', 'aria-hidden': 'true' });
    const cx = rect.left + rect.width / 2, cy = rect.top + rect.height / 2;
    for (let k = 0; k < 12; k++) {
      const fine = ArtMore.more(), c = fine ? ArtMore.sprite(id, k % ArtMore.nFrames(id)) : sprite(id, k % n).c, a = (k / 12) * 2 * Math.PI + 0.3, d = 24 + (k % 3) * 10, img = h('img', { src: c.toDataURL(), alt: '' });
      img.style.cssText = `left:${cx}px;top:${cy}px;width:${c.width * (fine ? 1.5 : 3)}px;--dx:${Math.round(Math.cos(a) * d)}px;--dy:${Math.round(Math.sin(a) * d)}px`;
      box.append(img);
    }
    document.body.append(box);
    setTimeout(() => box.remove(), 1200);
  }
  return {
    ticked, attackParty, burst, burstAt, step, items, drawAir, picker, kindOf, colorsOf, sprite,
    waiting: () => Object.keys(state.wait).some(id => getProject(id)), holds, hosted,
    busy: () => bursts.length > 0 || parties.size > 0,
    partyOf: id => { const pt = parties.get(id); return pt ? { mid: pt.mid, left: Math.max(0, pt.until - performance.now()) } : null; },
    _test: { partyMs: ms => { PARTY_MS = ms; },
      end: () => {                                                // every party ends now, as at its 30 seconds
        const now = performance.now();
        for (const pt of parties.values()) pt.until = now;
        if (typeof Traffic !== 'undefined') for (const pt of Traffic._state().parties.values()) pt.until = now;
      }, bursts: () => bursts.map(b => ({ pid: b.pid, t0: b.t0, n: b.parts.length, at: b.at || null })), parties: () => [...parties.keys()],
      state: () => JSON.parse(JSON.stringify(state)), forget: () => { state = { ms: {}, wait: {} }; near.clear(); save(); }, strings, BURST_MS, MIN_TASKS, defs: () => Object.keys(DEFS) },
  };
})();
