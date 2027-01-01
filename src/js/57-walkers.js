/* ---------- walkers on the panels (1.0.11) ----------
   Walking Worker, Round 3, the rows he picked, with his note on the first: "The problem with all of these that they
   take extra space to walk, I don't want that ... buttons and spaces are physical". So no walker takes room of its
   own: each walks on something already there, its line, bar or buttons, as if it were ground, and may pass over words.
   - The status card: one of Claude's Visors flies about the leader's box at random while Claude works on the building
     ("covering the text that is fine"); a gold snail crawls along that box's bottom line, right below Check T3, while a
     command Claude started runs on in the background; on an empty building's card, now and then a white cat walks
     along the progress bar, sits, washes a paw and walks off.
   - The building view: one of Gus's crew paces along the Tasks progress bar while Claude works on the building; now
     and then the leader's small figure strolls on its leader card's line, stops to wave and walks on (moved here from
     the status card, his note: "make it inside the building view, and on the line").
   - The side bar: red ants carry bits of the city across New project and Task, walking on the buttons, left to right
     while sync sends and back while it brings changes in; now and then the cat walks along the tops of the buttons at
     its foot.
   - News: the leader at work paces on top of its thought bubble, hands behind its back, and when the thought goes,
     falls out of the screen with it; while the garbage truck cleans, one of Gus's crew sweeps on top of Gus's face.
   - An attack (1.0.14, Attack Experience, Rounds 1 and 2): the building's leader paces on the Attack panel's rows and
     stops to wave when a task merges; and now and then one of the attack's Copters flies in over the map, over the
     Attack button, settles beside it a while and flies off (his note: "I also don't want it to be masked by its own
     space, it can move over the button itself and out of the panel"), the one walker not held to a spot of its own.
   - While Claude reads an attack's tasks (Analyze Lock, Round 1, M1, row 5): on the foot's top line of the locked panel
     the building's leader paces and watches, waving as the waves come; and on a long wait the cat walks by after a
     minute, the duck and her ducklings after 3, the ants after 5, each once.
   Each is a canvas laid over its spot, one screen pixel a building pixel, in day colors (a panel has no night). They
   show only in the new art style, as the drones' jobs do, and not on Still. Nothing is kept. */
const Walkers = (() => {
  const live = new Map();                                     // key: the walker on its spot
  const H = 22;                                               // a line walker's canvas: its height over the ground
  let timer = 0, last = 0;
  const now = () => performance.now();
  const allowed = () => ArtStyle.isNew() && !Motion.still();
  const shown = el => !!el && el.isConnected && el.getClientRects().length > 0 && el.getBoundingClientRect().width > 0;
  const rnd = (a, b) => a + Math.random() * (b - a);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const day = f => ArtStyle.inDay(f);
  function put(g, img, x, y, a = 1) {
    if (!img || a <= 0) return;
    g.globalAlpha = Math.min(1, a); g.drawImage(img, Math.round(x - img.at.x), Math.round(y - img.at.y)); g.globalAlpha = 1;
  }
  /* fading in and out at a line's ends, as if from behind what it walks on */
  const edge = (x, L) => clamp(Math.min(x + 2, L + 2 - x) / 8, 0, 1);

  /* ---------- where each walks: a line on top of elements, or along a box's bottom, or the whole box ---------- */
  function within(host, el) {
    const h = host.getBoundingClientRect(), r = el.getBoundingClientRect(), ox = h.left + host.clientLeft, oy = h.top + host.clientTop;
    return { x0: r.left - ox, x1: r.right - ox, y0: r.top - oy, y1: r.bottom - oy };
  }
  /* the tops of `els` on their top row, as one line from the first's left to the last's right; `lift` their edge,
     drawn 2 px outside them, and `inset` kept off each end (a bubble's round corners) */
  const onTop = (host, els, inset = 0, lift = 2) => () => {
    const rs = els().filter(shown).map(e => within(host, e));
    if (!rs.length) return null;
    const top = Math.min(...rs.map(r => r.y0)), row = rs.filter(r => r.y0 - top < 4);
    return { x0: Math.min(...row.map(r => r.x0)) - lift + inset, x1: Math.max(...row.map(r => r.x1)) + lift - inset, y: top - lift };
  };
  /* a box's own top line, drawn 2 px over it */
  const onEdge = (host, x0 = 0, x1 = null) => () => ({ x0, x1: x1 == null ? host.clientWidth : x1, y: -2 });
  /* a box's own bottom line, from inside: the box is the host, its edge drawn just under it */
  const onBottom = (host, inset = 0) => () => ({ x0: inset, x1: host.clientWidth - inset, y: host.clientHeight });

  /* ---------- the art: the map's own, one canvas pixel a building pixel ---------- */
  const vis = new Map();
  function visorArt(f, lean, hover, t) {
    const k = [f, lean, hover, Math.floor(t / 140) % 30 === 0, lean ? '' : Math.floor(t / 900) % 6, hover ? (Math.floor(t / 90) % 5 < 2) + ':' + Math.floor(t / 450) % 2 : ''].join();
    if (!vis.has(k)) { if (vis.size > 300) vis.clear(); vis.set(k, day(() => ArtStyle.drone('visor', 'claude', null, f, t, lean, hover, ArtStyle.tone, {}))); }
    return vis.get(k);
  }
  const walkOf = (x, step = 3) => 'w' + (Math.floor(Math.abs(x) / step) & 3);
  const fadeBy = (w, f, dt, secs) => (w.ending ? f - dt / secs : Math.min(1, f + dt / secs));

  /* ---------- the walkers: each steps on (dt seconds, its line's length L, or its box W by Ht), says whether it moves
     now (if not, it is looked at four times a second), and draws itself, its ground at the canvas's foot ---------- */
  /* Claude's Visor: flies to a spot in the box, hovers there with a spark, and on; when Claude stops, it rises out */
  function visor() {
    let x = null, y = null, to = null, hold = rnd(0.4, 1), lean = 0, fade = 0, out = 0;
    return { kind: 'box', phase: () => (hold > 0 ? 'hover' : 'fly'), at: () => [x, y],
      step(dt, W, Ht) {
        const lo = [10, 9], hi = [Math.max(11, W - 10), Math.max(10, Ht - 12)], pick = () => [rnd(lo[0], hi[0]), rnd(lo[1], hi[1])];
        if (x == null) [x, y] = pick();
        x = clamp(x, lo[0], hi[0]); y = clamp(y, lo[1] - 30, hi[1]);
        fade = Math.min(1, fade + dt / 0.4);
        if (this.ending) { hold = 0; lean = 0; y -= 34 * dt; out += dt / 0.6; if (out >= 1) this.done = true; return true; }
        out = 0;
        if (hold > 0) { hold -= dt; lean = 0; if (hold <= 0) to = pick(); return true; }
        if (!to) to = pick();                                  // Claude started again before the first hover was over, which its ending had cut (1.0.23)
        const dx = to[0] - x, dy = to[1] - y, n = Math.hypot(dx, dy), sp = 26;
        lean = Math.abs(dx) > 0.35 * n ? Math.sign(dx) : 0;
        if (n <= sp * dt) { x = to[0]; y = to[1]; hold = rnd(0.5, 1.8); } else { x += dx / n * sp * dt; y += dy / n * sp * dt; }
        return true;
      },
      draw(g, W, Ht, t) {
        const hover = hold > 0 && !this.ending, f = hover ? Math.floor(t / 125) % 4 : Math.floor(t / 62) % 4, bob = hover ? Math.round(Math.sin(t / 250)) : 0;
        put(g, visorArt(f, lean, hover, t), x, y + bob, fade * (1 - out));
      } };
  }
  /* the snail: its foot stretches, its shell catches up, three pixels a step; it turns at the ends */
  function snail() {
    let x = 14, dir = 1, u = 0, fade = 0;
    return { kind: 'line', phase: () => 'crawl', at: () => [x],
      step(dt, L) {
        fade = fadeBy(this, fade, dt, 0.5);
        if (this.ending && fade <= 0) { this.done = true; return false; }
        u += dt;
        if (u >= 0.9) { u -= 0.9; x += 3 * dir; if (x > L - 10) { x = L - 10; dir = -1; } if (x < 10) { x = 10; dir = 1; } }
        return true;
      },
      draw(g) { put(g, day(() => WalkArt.snail(Math.min(2, Math.floor(u / 0.3)), dir < 0)), x, H, fade); } };
  }
  /* Now and then: in from the line's left end, a while at a spot, off its right end, gone a while. `stay(u)` gives
     its frame u seconds into its stay, or null once the stay is over; `walk(x)` its walking frame, `still(f)` a frame. */
  function visitor({ first, sp, gone, at, stay, walk, still }) {
    let ph = 'wait', T = first, x = -6, spot = 0, u = 0, fade = 1, frame = null;
    return { kind: 'line', phase: () => ph, at: () => [x],
      step(dt, L) {
        if (this.ending && ph === 'wait') { this.done = true; return false; }
        fade = fadeBy(this, fade, dt, 0.4);
        if (this.ending && fade <= 0) { this.done = true; return false; }
        if (ph === 'wait') { T -= dt; if (T > 0) return false; ph = 'in'; x = -6; spot = Math.round(L * rnd(at[0], at[1])); }
        if (ph === 'in') { x += sp * dt; if (x >= spot) { x = spot; ph = 'stay'; u = 0; frame = stay(0); } }
        else if (ph === 'stay') { u += dt; frame = stay(u); if (frame == null) ph = 'out'; }
        else if (ph === 'out') { x += sp * dt; if (x > L + 6) { ph = 'wait'; T = rnd(gone[0], gone[1]); return false; } }
        return true;
      },
      draw(g, L) {
        if (ph === 'wait') return;
        put(g, day(() => ph === 'stay' ? still(frame) : walk(x)), x, H, fade * edge(x, L));
      } };
  }
  const catStay = u => (u > 7 ? null : u < 1.2 || u > 5.6 ? 'sit' : Math.floor(u / 0.35) % 2 ? 'wash1' : 'wash0'), catWalk = x => WalkArt.cat(walkOf(x), false);
  const catVisit = first => visitor({ first, sp: 16, gone: [18, 34], at: [0.3, 0.62], stay: catStay, walk: catWalk, still: f => WalkArt.cat(f, false) });
  const leaderStroll = color => visitor({ first: rnd(2.5, 4.5), sp: 16, gone: [24, 40], at: [0.25, 0.45],
    stay: u => (u > 3.2 ? null : u < 0.5 || u > 2.7 ? 0 : Math.floor(u / 0.3) % 2 ? 'wave1' : 'wave0'),
    walk: x => WalkArt.leader(color, walkOf(x)), still: f => WalkArt.leader(color, f) });
  /* Pacing from end to end, `rest` seconds standing at each, and with `stops` now and then on the way; `art(x, flip)`
     walking, `art(null, flip)` standing. */
  function pacer({ sp, inset, art, rest, stops }) {
    let x = null, dir = 1, wait = 0.6, fade = 0, next = rnd(2, 5);
    return { kind: 'line', phase: () => (wait > 0 ? 'rest' : 'walk'), at: () => [x], dir: () => dir,
      step(dt, L) {
        const a = inset, b = Math.max(inset + 1, L - inset);
        if (x == null) x = Math.round(rnd(a, b));
        x = clamp(x, a, b);
        fade = fadeBy(this, fade, dt, 0.5);
        if (this.ending && fade <= 0) { this.done = true; return false; }
        if (wait > 0) { wait -= dt; return true; }
        x += sp * dir * dt;
        if (x >= b) { x = b; dir = -1; wait = rest; } else if (x <= a) { x = a; dir = 1; wait = rest; }
        if (stops && (next -= dt) <= 0) { next = rnd(2, 5); wait = rnd(1, 2.2); }
        return true;
      },
      draw(g) { put(g, day(() => art(wait > 0 ? null : x, dir < 0)), x, H, fade); } };
  }
  /* the ants: a line of them carrying bits of the city, one setting off every 0.55 seconds while sync moves, five at
     least for each move it begins; they go out left to right, and in right to left */
  function ants() {
    const list = [];
    let want = 0, dir = 'out', gap = 0, going = '';
    return { kind: 'line', phase: () => (list.length ? 'march' : 'rest'), at: () => list.map(a => Math.round(a.x)), dir: () => dir,
      feed(m) { going = m.going; if (m.fresh) { dir = m.dir || 'out'; want = Math.max(want, 5); } else if (going) dir = going; },
      step(dt, L) {
        for (const a of list) a.x += (a.dir === 'out' ? 1 : -1) * 20 * dt;
        for (let k = list.length - 1; k >= 0; k--) if (list[k].x > L + 8 || list[k].x < -8) list.splice(k, 1);
        if ((gap -= dt) <= 0 && (want > 0 || going) && !this.ending) {
          gap = 0.55; want = Math.max(0, want - 1);
          list.push({ x: dir === 'out' ? -7 : L + 7, dir, bit: WalkArt.ANT_BITS[list.length % 3], t: rnd(0, 1) });
        }
        if (!list.length && !want && (!going || this.ending)) this.done = true;
        return list.length > 0;
      },
      draw(g, L, Ht, t) {
        for (const a of list) put(g, day(() => WalkArt.ant(Math.floor(t / 150 + a.t * 2) & 1, a.bit, a.dir !== 'out')), a.x, H, edge(a.x, L));
      } };
  }
  /* the duck and her three ducklings, one after another, from one end to the other */
  function ducks() {
    let x = -8, fade = 1;
    return { kind: 'line', phase: () => 'walk', at: () => [x],
      step(dt, L) {
        fade = fadeBy(this, fade, dt, 0.4);
        x += 12 * dt;
        if (x > L + 50 || (this.ending && fade <= 0)) this.done = true;
        return true;
      },
      draw(g, L) {
        const foot = k => 'walk' + (Math.floor(x / 3 + k) & 1);
        put(g, day(() => WalkArt.duck(foot(0), false)), x, H, fade * edge(x, L));
        for (let k = 0; k < 3; k++) put(g, day(() => WalkArt.duckling(foot(k), false)), x - 14 - k * 10, H, fade * edge(x - 14 - k * 10, L));
      } };
  }
  const antsBy = () => { const a = ants(); a.feed({ fresh: true, going: '', dir: 'out' }); return a; };
  const catBy = () => visitor({ first: 0, sp: 16, gone: [1e9, 1e9], at: [0.24, 0.32], stay: catStay, walk: catWalk, still: f => WalkArt.cat(f, false) });
  /* Gus's crew sweeping: a step to the next spot, then a sweep, the litter ahead of its broom going with a sparkle */
  function sweeper() {
    const STEP = 12, LEG = 1.0, SWEEP = 1.8;
    let j = 0, dir = 1, u = LEG, fade = 0, n = 1;
    return { kind: 'line', phase: () => (u < LEG ? 'step' : 'sweep'), at: () => [j],
      step(dt, L) {
        n = Math.max(1, Math.floor((L - 12) / STEP));
        fade = fadeBy(this, fade, dt, 0.5);
        if (this.ending && fade <= 0) { this.done = true; return false; }
        u += dt;
        if (u >= LEG + SWEEP) { u = 0; if (j + dir > n || j + dir < 0) dir = -dir; j += dir; }
        return true;
      },
      draw(g, L) {
        const spot = k => 6 + clamp(k, 0, n) * ((L - 12) / n), sweeping = u >= LEG;
        const x = sweeping ? spot(j) : spot(j - dir) + (spot(j) - spot(j - dir)) * (u / LEG);
        if (!sweeping) { put(g, day(() => WalkArt.crew(walkOf(x), dir < 0)), x, H, fade); return; }
        const ahead = Math.round(x + (dir > 0 ? 9 : -9)), left = 1 - (u - LEG) / SWEEP;
        g.globalAlpha = fade;
        if (left > 0.25) for (const [dx, c] of [[-1, '#F4A3C3'], [2, '#9CC7F3'], [4, '#FFE38A']]) { g.fillStyle = c; g.fillRect(ahead + dx, H - 2, 2, 2); }
        else { const s = Math.round((0.25 - left) * 12); g.fillStyle = '#FFF8D6'; g.fillRect(ahead + 1, H - 2 - s, 1, 2 * s + 1); g.fillRect(ahead + 1 - s, H - 2, 2 * s + 1, 1); }
        g.globalAlpha = 1;
        put(g, day(() => WalkArt.sweeper(Math.floor(u / 0.22) & 1, dir < 0)), x, H, fade);
      } };
  }

  /* The leader on the attack's rows: it paces as on its thought bubble, and stops to wave when a task merges. */
  function wavePacer(color) {
    const P = pacer({ sp: 10, inset: 4, rest: 1.2, stops: true, art: (x, fl) => WalkArt.leader(color, x == null ? 'hands' : 'pace' + (Math.floor(Math.abs(x) / 2.5) & 3), fl) });
    let seen = Attack.waveAt(), wave = 0;
    const step0 = P.step, draw0 = P.draw;
    P.step = function (dt, L) {
      const w = Attack.waveAt();
      if (w !== seen) { seen = w; wave = 2.6; }
      if (wave > 0) { wave -= dt; step0.call(this, 0, L); return true; }
      return step0.call(this, dt, L);
    };
    P.draw = function (g, L, Ht, t) {
      if (wave > 0 && P.at()[0] != null) { put(g, day(() => WalkArt.leader(color, Math.floor(t / 280) % 2 ? 'wave1' : 'wave0')), P.at()[0], H); return; }
      draw0.call(this, g, L, Ht, t);
    };
    return P;
  }
  /* One of the attack's Copters, at the walkers' size (Round 2, B5): in over the map from past the side bar, over the
     Attack button itself, down beside it on the floor of its row, a while hovering there, and off over the map; every 20
     to 40 seconds, the first a few seconds after the attack starts. Its canvas lies over the side bar and the map's edge.
     With several attacks it is still one at a time, each visit in the next attacked building's color (1.0.25). */
  function skyRegion() {
    const b = $('#btnAttack'), m = $('#menu');
    if (!shown(b) || !m) return null;
    const r = b.getBoundingClientRect(), mr = m.getBoundingClientRect();
    if (r.bottom < mr.top || r.top > mr.bottom) return null;  // the side bar scrolled past it
    const x = Math.round(r.left - 24), y = Math.round(r.top - 64), w = Math.round(mr.right + 160 - x);
    return { x, y, w, h: Math.round(r.bottom + 8 - y), L: w, bx0: 24, bx1: 24 + Math.round(r.width), top: 64, floor: 64 + Math.round(r.height) };
  }
  function skyCopter(colorOf) {
    let ph = 'wait', color = null, visits = 0, T = rnd(4, 8), x = 0, y = 0, u = 0, fade = 0, lean = 0, path = [], spot = null;
    const SP = 34;
    return { kind: 'sky', region: skyRegion, phase: () => ph, at: () => [Math.round(x), Math.round(y)],
      step(dt) {
        const g = this.geo;
        if (ph === 'wait') {
          if (this.ending) { this.done = true; return false; }
          if ((T -= dt) > 0) return false;
          const c = colorOf(visits) || color;
          if (!c) { T = 1; return false; }             // no attack to take its color from at this moment: it waits, and looks again
          visits++; color = c; ph = 'in'; fade = 0; x = g.w + 8; y = rnd(2, 10);
          spot = [g.bx1 + rnd(18, 46), g.floor];
          path = [[g.bx0 + (g.bx1 - g.bx0) * rnd(0.35, 0.7), g.top - rnd(6, 14)], spot];   // over the button itself, then beside it
        }
        if (this.ending && ph !== 'out') { ph = 'out'; path = [[g.w + 10, rnd(0, 10)]]; }
        if (ph === 'stay') {
          lean = 0;
          if ((u += dt) > 4.5) { ph = 'out'; path = [[spot[0] + 12, spot[1] - 22], [g.w + 10, rnd(0, 12)]]; }
          return true;
        }
        const [tx, ty] = path[0], dx = tx - x, dy = ty - y, n = Math.hypot(dx, dy), d = SP * dt;
        lean = Math.abs(dx) > 0.3 * n ? Math.sign(dx) : 0;
        if (n <= d) {
          x = tx; y = ty; path.shift();
          if (!path.length) { if (ph === 'in') { ph = 'stay'; u = 0; } else { ph = 'wait'; T = rnd(20, 40); return false; } }
        } else { x += dx / n * d; y += dy / n * d; }
        fade = ph === 'out' ? clamp((g.w + 10 - x) / 40, 0, 1) : Math.min(1, fade + dt / 0.5);
        return true;
      },
      draw(g, W, Ht, t) {
        if (ph === 'wait') return;
        const hover = ph === 'stay', f = Math.floor(t / (hover ? 125 : 62)) % 4;
        const img = day(() => ArtStyle.drone('copter', 'party', color, f, t, lean, hover, ArtStyle.tone, {}));
        put(g, img, x, y - (img.height - img.at.y) + (hover ? Math.round(Math.sin(t / 260)) - 1 : 0), fade);
      } };
  }

  /* ---------- the spots: where each walker shows, and while what ---------- */
  const working = (p, bg) => typeof ClaudeWork !== 'undefined' && ClaudeWork.sessionsOf(p).some(s => s.state === 'working' && (bg == null || !!s.bg === bg));
  const cardProject = () => (typeof Bubble !== 'undefined' && Bubble.isOpen() ? getProject(Bubble.openId()) : null);
  const viewProject = () => (typeof FullView !== 'undefined' && FullView.isOpen() ? getProject(FullView.currentId()) : null);
  const leaderBox = () => $('#bubble .b-leader .lc');
  const LONG = [[300, 'ants', antsBy], [180, 'ducks', ducks], [60, 'cat', catBy]];   // seconds into a reading, and who comes by, each once
  const been = new Set();                                     // those who did, by their key
  let antsSeen = null;                                        // the sync moves the ants have carried
  const SPOTS = [
    { id: 'visor', find() {                                    // Claude at work on the building
      const p = cardProject(), box = p && working(p, false) && leaderBox();
      return box ? [{ key: 'visor:' + p.id, host: box, make: visor }] : []; } },
    { id: 'snail', find() {                                    // a command Claude started runs on in the background
      const p = cardProject(), box = p && working(p, true) && leaderBox();
      return box ? [{ key: 'snail:' + p.id, host: box, line: onBottom(box, 0), make: snail }] : []; } },
    { id: 'cat-card', find() {                                 // a building with no tasks
      const p = cardProject(), row = p && !p.todos.length && $('#bubble .b-prog'), bar = row && $('.bar', row);
      return bar ? [{ key: 'cat-card:' + p.id, host: row, line: onTop(row, () => [bar]), make: () => catVisit(rnd(1, 2)) }] : []; } },
    { id: 'crew', find() {                                     // Claude at work on the building
      const p = viewProject(), row = p && working(p) && $('#pv [data-sec="todos"] .fv-prog'), bar = row && $('.bar', row);
      return bar ? [{ key: 'crew:' + p.id, host: row, line: onTop(row, () => [bar]), make: () => pacer({ sp: 18, inset: 6, rest: 0.7, art: (x, fl) => WalkArt.crew(x == null ? 0 : walkOf(x), fl) }) }] : []; } },
    { id: 'stroll', find() {                                   // a building with a leader
      const p = viewProject(), l = p && leaderOf(p), box = l && $('#pvLeader .ch');
      return box ? [{ key: 'stroll:' + p.id + ':' + l.id, host: box, line: onBottom(box, 2), make: () => leaderStroll(l.color) }] : []; } },
    { id: 'ants', find() {                                     // sync sending or bringing changes in
      const m = typeof Sync !== 'undefined' && Sync.connected() ? Sync.moves() : null, host = $('#newBtns');
      if (!m || !host) return [];
      if (antsSeen == null) antsSeen = m.n;                    // moves before the city looked are not carried
      if (!(m.going || m.n !== antsSeen || live.has('ants'))) return [];
      return [{ key: 'ants', host, line: onTop(host, () => [$('#btnNew'), $('#btnTask')]), make: ants,
        feed: w => { const fresh = m.n !== antsSeen; antsSeen = m.n; w.feed({ going: m.going, dir: m.dir, fresh }); } }]; } },
    { id: 'cat-foot', find() {                                 // always, now and then
      const foot = $('#sbLists .sb-foot');
      return shown(foot) ? [{ key: 'cat-foot', host: foot, line: onTop(foot, () => [...foot.querySelectorAll('.btn')]), make: () => catVisit(rnd(4, 9)) }] : []; } },
    { id: 'pacer', find() {                                    // a leader at work, its thought bubble in News
      return [...document.querySelectorAll('#newsWork .news-work')].map(row => {
        const p = getProject(row.dataset.pid), sp = p && News.speakerOf(p), bubble = $('.news-thought', row);
        return sp && bubble ? { key: 'pacer:' + row.dataset.k, host: row, fall: true, color: sp.color, line: onTop(row, () => [bubble], 10, 0),
          make: () => pacer({ sp: 10, inset: 4, rest: 1.2, stops: true, art: (x, fl) => WalkArt.leader(sp.color, x == null ? 'hands' : 'pace' + (Math.floor(Math.abs(x) / 2.5) & 3), fl) }) } : null;
      }).filter(Boolean); } },
    { id: 'sweep', find() {                                    // the garbage truck out cleaning
      const l = typeof Gus !== 'undefined' && Gus.shows() && Garbage.trucks() > 0 ? Gus.holder() : null;
      const tile = l && $('#newsList .news-tile[data-k="ld:' + l.id + '"]'), face = tile && $('.ld-face', tile);
      return face ? [{ key: 'sweep', host: tile, line: onTop(tile, () => [face]), make: sweeper }] : []; } },
    { id: 'atk-pace', find() {                                 // an attack running, its panel in view: the leader on the rows
      const L = typeof Attack !== 'undefined' ? Attack.pacing() : null;
      return L ? [{ key: 'atk-pace:' + L.key, host: L.host, color: L.color, line: onTop(L.host, () => [L.rows], 6, 2), make: () => wavePacer(L.color) }] : []; } },
    { id: 'read-watch', find() {                               // Claude reads an attack's tasks, the panel locked: its leader watches
      const C = typeof Attack !== 'undefined' ? Attack.company() : null;
      return C ? [{ key: 'read-watch:' + C.key, host: C.foot, color: C.color, line: onEdge(C.foot, 12, Math.max(60, C.side)), make: () => wavePacer(C.color) }] : []; } },
    { id: 'read-by', find() {                                  // and the longer it takes, the more come by
      const C = typeof Attack !== 'undefined' ? Attack.company() : null, who = C && LONG.find(l => C.secs >= l[0]);
      return who ? [{ key: 'read-' + who[1] + ':' + C.key + ':' + C.at, once: true, host: C.foot, line: onEdge(C.foot), make: who[2] }] : []; } },
    { id: 'atk-copter', find() {                               // an attack running: a Copter now and then by the Attack button
      const n = typeof Attack !== 'undefined' ? Attack.live().length : 0;
      const colorOf = i => { const rs = Attack.live(); return rs.length ? Celebrate.colorsOf(Celebrate.kindOf(rs[i % rs.length].p))[0] : null; };
      return n ? [{ key: 'atk-copter', host: document.body, make: () => skyCopter(colorOf) }] : []; } },
  ];

  /* ---------- placing, stepping and drawing ---------- */
  function make(inst) {
    const c = document.createElement('canvas');
    c.className = 'walker'; c.setAttribute('aria-hidden', 'true'); c.dataset.walker = inst.key.split(':')[0];
    c.hidden = true;                                          // until its spot is measured

    const w = Object.assign(inst.make(), { key: inst.key, c, g: c.getContext('2d'), fall: !!inst.fall, once: !!inst.once, color: inst.color });
    if (w.kind === 'sky') c.classList.add('sky');            // over the side bar and the map, not held to a spot
    attach(w, inst);
    live.set(inst.key, w);
    return w;
  }
  function attach(w, inst) {
    w.host = inst.host; w.line = inst.line; if (inst.color) w.color = inst.color;
    if (w.c.parentNode !== w.host) w.host.appendChild(w.c);
  }
  function drop(w) { w.c.remove(); live.delete(w.key); }
  /* its spot in its host now: the host's own box, or a line with the room over it */
  function geometry(w) {
    if (w.kind === 'sky') return w.region();
    if (!shown(w.host)) return null;
    if (w.kind === 'box') return { x: 0, y: 0, w: w.host.clientWidth, h: w.host.clientHeight, L: w.host.clientWidth };
    const ln = w.line();
    if (!ln || ln.x1 - ln.x0 < 12) return null;
    const L = Math.round(ln.x1 - ln.x0);
    return { x: Math.round(ln.x0), y: Math.round(ln.y) - H, w: L, h: H, L };
  }
  function place(w, geo) {
    const c = w.c, s = c.style;
    if (c.width !== geo.w || c.height !== geo.h) { c.width = geo.w; c.height = geo.h; }
    for (const [k, v] of [['left', geo.x], ['top', geo.y], ['width', geo.w], ['height', geo.h]]) if (s[k] !== v + 'px') s[k] = v + 'px';
    if (c.hidden) c.hidden = false;
  }
  /* The leader at work, its thought gone: it falls from where it stood, out of the screen. */
  function fall(w) {
    live.delete(w.key);
    const r = w.vp, c = w.c;
    if (!r || !r.width || c.hidden) { c.remove(); return; }
    c.classList.add('falling');
    document.body.appendChild(c);
    c.style.left = Math.round(r.left) + 'px'; c.style.top = Math.round(r.top) + 'px';
    const f = { key: 'fall:' + w.key + ':' + now(), kind: 'fall', c, g: w.g, falling: true, y: r.top, v: -60, x: w.at()[0], flip: w.dir() < 0, color: w.color };
    live.set(f.key, f);
  }
  function stepFall(f, dt) {
    f.v += 900 * dt; f.y += f.v * dt;
    f.c.style.top = Math.round(f.y) + 'px';
    f.g.clearRect(0, 0, f.c.width, f.c.height);
    put(f.g, day(() => WalkArt.leader(f.color, 'up', f.flip)), f.x, H);
    if (f.y > innerHeight + 4) { f.c.remove(); live.delete(f.key); }
    return true;
  }
  const refind = key => { for (const s of SPOTS) { const inst = s.find().find(i => i.key === key); if (inst) return inst; } return null; };
  function tick() {
    timer = 0;
    if (!allowed()) { clear(); return; }
    if (Motion.held()) { last = now(); timer = setTimeout(tick, 1000); return; }   // the map at rest with nobody at the PC: they wait where they are
    const t = now(), dt = Math.min(0.3, Math.max(0, (t - last) / 1000)); last = t;   // a waiting walker is looked at four times a second
    let busy = false;
    for (const w of [...live.values()]) {
      if (w.falling) { busy = stepFall(w, dt) || busy; continue; }
      if (!w.host.isConnected) {                                // its spot drawn again: the same walker on the new one
        const inst = refind(w.key);
        if (inst) attach(w, inst); else { if (w.fall) fall(w); else drop(w); continue; }
      }
      const geo = geometry(w);
      if (!geo) { w.c.hidden = true; if (w.ending) drop(w); continue; }   // out of sight: it waits there
      place(w, geo);
      w.geo = geo;
      const moving = w.step(dt, geo.L, geo.h, t);
      if (w.done || (w.once && w.phase() === 'wait')) { if (w.once) been.add(w.key); drop(w); continue; }
      w.g.clearRect(0, 0, geo.w, geo.h);
      w.draw(w.g, geo.L, geo.h, t);
      if (w.fall) w.vp = w.c.getBoundingClientRect();
      busy = busy || moving;
    }
    if (live.size) timer = setTimeout(tick, busy ? 50 : 250);
  }
  function scan() {
    if (!allowed()) { clear(); return; }
    if (document.hidden) return;
    const found = new Map();
    for (const s of SPOTS) for (const inst of s.find()) if (!(inst.once && been.has(inst.key))) found.set(inst.key, inst);
    for (const w of [...live.values()]) {
      if (w.falling || found.has(w.key)) continue;
      if (w.fall && !w.host.isConnected) fall(w); else w.ending = true;
    }
    for (const [k, inst] of found) {
      const w = live.get(k) || make(inst);
      w.ending = false;
      attach(w, inst);
      if (inst.feed) inst.feed(w);
    }
    if (live.size && !timer) { last = now(); timer = setTimeout(tick, 0); }
  }
  function clear() { for (const w of [...live.values()]) drop(w); clearTimeout(timer); timer = 0; }
  function init() {
    setInterval(scan, 500);
    ArtStyle.onChange(() => { vis.clear(); scan(); });
  }
  return { init, scan,
    _test: { visor, skyCopter, live: () => [...live.values()].map(w => ({ key: w.key, kind: w.kind, phase: w.phase ? w.phase() : 'fall', at: w.at ? w.at() : [w.x], ending: !!w.ending, falling: !!w.falling,
      box: (r => [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)])(w.c.getBoundingClientRect()), host: w.host ? (w.host.id || w.host.className) : 'body' })),
      SPOTS: SPOTS.map(s => s.id) } };
})();
