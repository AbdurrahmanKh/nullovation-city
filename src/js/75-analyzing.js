/* ---------- the case board, while Claude reads an attack's tasks ----------
   His task "Analyze Lock state while analysing" in Nullovation City Hall, Attack System: "I need to lock the panel when
   analyzing, make the analyzing more fun ... it needs to feel "under work" and "being analyzed" make it fun."; Analyze
   Lock, Round 1, A1, The case board, from its mock. The tasks Claude reads become notes pinned on a board in the list's
   place, one color a milestone, beside a photo of the building. One of Claude's drones goes over them with a magnifying
   glass, another tries white string from pin to pin. That much is only for fun: Claude reads them all together, so the
   city cannot know which one it is on. When the waves come the string is real, red, from each task to the one it waits
   for, and the notes fly into their waves. Cancelled, or stopped by itself, the pins pop out and the notes are rows
   again. A click on a drone makes it hop (M1, row 6), and changes nothing.
   What is locked, Cancel and what the leader says are the Attack panel's (75-attack.js); who comes by on a long wait
   walks with the other walkers (57-walkers.js). The board is the panel's own element, put back each time the panel is
   drawn; the drones, the string and the glass's ring are drawn over it on a canvas that takes no clicks, at two screen
   pixels a building pixel. On Still, and in the old art style, the notes hang there and nothing moves. */
const Analyzing = (() => {
  const PX = 2;                                               // screen pixels a building pixel: twice the walkers', so what they do can be seen
  const LENS = 27, ZOOM = 1.5;                                // the glass, in building pixels, and how much larger it shows what is under it
  const PAPER = ['#FFF4C8', '#FBD3E3', '#D4F2DE', '#CFE3FA', '#E0D8FB', '#FFD9C7'], PIN = ['#E8195A', '#3FA79E', '#F2C75C', '#6FA5DE', '#8E7BD0', '#F29A74'];
  const LIFT = 0.95;                                          // how long the notes take to be rows again, seconds
  const BEAT = 33;                                            // milliseconds between two pictures
  const rnd = (a, b) => a + Math.random() * (b - a), any = a => a[Math.floor(Math.random() * a.length)];
  const view = () => $('#attackView'), footEl = () => $('.atk-foot', view());
  const calm = () => Motion.still() || !ArtStyle.isNew();
  /* the board shown: its reading (key), its element, its notes, what it is at (read, end or lift) and for how long */
  let S = null, rowsWere = null, cv = null, g = null, V = null, low = 0, timer = 0, raf = 0, last = 0;      // V: the panel's place, low: its foot's top, in building pixels
  const strings = [], bits = [];

  /* ---------- drawing, in building pixels from the panel's corner ---------- */
  const px = (x, y, w, hh, c, a = 1) => { if (a <= 0) return; g.globalAlpha = Math.min(1, a); g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), w, hh); g.globalAlpha = 1; };
  function box(el) { const r = el.getBoundingClientRect(); return { x0: (r.left - V.left) / PX, x1: (r.right - V.left) / PX, y0: (r.top - V.top) / PX, y1: (r.bottom - V.top) / PX, w: r.width / PX }; }
  /* the part of the board in view, over the panel's foot */
  const seen = b => ({ y0: Math.max(0, b.y0), y1: Math.min(low, b.y1) });
  function line(x0, y0, x1, y1, each) { const n = Math.max(1, Math.round(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)))); for (let i = 0; i <= n; i++) each(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n); }
  function spark(x, y, n, cols, v) { if (y < low) for (let i = 0; i < n; i++) { const a = rnd(0, Math.PI * 2); bits.push({ x, y, vx: Math.cos(a) * rnd(0.3, 1) * v, vy: Math.sin(a) * rnd(0.3, 1) * v - 22, t: 0, life: rnd(0.25, 0.6), c: any(cols), s: Math.random() < 0.3 ? 2 : 1 }); } }

  /* ---------- Claude's drones, as they fly on the map ---------- */
  const art = new Map();
  function visor(d, t, ask = S.ask) {
    const f = Math.floor(t / (d.hover ? 125 : 62)) % 4, mood = d.poke > 0 ? 'done' : ask ? 'ask' : '', lean = d.poke > 0 ? 0 : d.lean;
    const k = [f, lean, d.hover, mood, Math.floor(t / 140) % 30 === 0, lean ? '' : Math.floor(t / 900) % 6, d.hover ? (Math.floor(t / 90) % 5 < 2) + ':' + Math.floor(t / 450) % 2 : ''].join();
    if (!art.has(k)) { if (art.size > 400) art.clear(); art.set(k, ArtStyle.inDay(() => ArtStyle.drone('visor', 'claude', null, f, t, lean, d.hover, ArtStyle.tone, mood ? { mood } : {}))); }
    return art.get(k);
  }
  function drawDrone(d, t) {
    const im = visor(d, t), hop = d.poke > 0 ? Math.sin((1 - d.poke / 0.8) * Math.PI) * 11 : 0, bob = d.hover ? Math.round(Math.sin(t / 250 + d.ph)) : 0;
    g.drawImage(im, Math.round(d.x - im.at.x), Math.round(d.y + bob - hop - im.at.y));
  }
  /* a step toward a spot, slower as it comes near; true once there */
  function fly(d, tx, ty, sp, dt) {
    if (d.poke > 0) { d.hover = true; return false; }          // poked: it stops for its hop
    const dx = tx - d.x, dy = ty - d.y, n = Math.hypot(dx, dy), v = Math.min(sp, n * 5 + 14) * dt;
    d.hover = n < 3; d.lean = Math.abs(dx) > 0.35 * n && n > 4 ? Math.sign(dx) : 0;
    if (n <= v || n < 0.6) { d.x = tx; d.y = ty; d.hover = true; d.lean = 0; return true; }
    d.x += dx / n * v; d.y += dy / n * v;
    return false;
  }

  /* ---------- the board and its notes ---------- */
  const pictures = {};                                        // the cork, and a pin of each color, drawn once
  function cork() {
    if (pictures.cork) return pictures.cork;
    const [c, k] = mkCanvas(64, 64), r = mulberry32(hashStr('cork'));
    k.fillStyle = '#A9785A'; k.fillRect(0, 0, 64, 64);
    for (let i = 0; i < 620; i++) { k.fillStyle = ['#B98767', '#9A6B4F', '#C79674', '#8F6248', '#A9785A'][Math.floor(r() * 5)]; k.fillRect(Math.floor(r() * 64), Math.floor(r() * 64), r() < 0.2 ? 2 : 1, 1); }
    return pictures.cork = 'url(' + c.toDataURL() + ')';
  }
  function pinPicture(col) {
    if (pictures[col]) return pictures[col];
    const [c, k] = mkCanvas(7, 8), put = (x, y, w, hh, s) => { k.fillStyle = s; k.fillRect(x, y, w, hh); };
    put(2, 5, 4, 2, 'rgba(43, 37, 66, .3)'); put(1, 0, 5, 5, '#2B2542'); put(2, 0, 3, 4, col); put(1, 1, 5, 2, col); put(2, 1, 1, 1, 'rgba(255, 255, 255, .85)'); put(3, 5, 1, 2, '#D6CEE2');
    return pictures[col] = 'url(' + c.toDataURL() + ')';
  }
  /* A note's letters: the largest its words fit in with none broken, else the smallest, and as many whole lines as it
     holds. Each size is its class, its letters, a line and the room round the words (style.css). */
  const SIZES = [['big', 14, 18.2, 18, 21], ['mid', 12.5, 16, 18, 21], ['small', 11, 13.4, 16, 16]];
  let ruler = null;
  function linesAt(text, size, width) {
    ruler = ruler || mkCanvas(1, 1)[1];
    ruler.font = size + 'px ' + getComputedStyle(document.body).fontFamily;
    const space = ruler.measureText(' ').width;
    let n = 1, x = 0;
    for (const word of text.split(/\s+/)) {
      const w = ruler.measureText(word).width;
      if (x && x + space + w > width) { n++; x = 0; }
      if (w > width) return Infinity;
      x += (x ? space : 0) + w;
    }
    return n;
  }
  function letters(e, text, w, hh) {
    const [name, , line, , pad] = SIZES.find(([, size, l, side, p]) => linesAt(text, size, w - side - 1) <= Math.floor((hh - p) / l)) || SIZES[2];
    e.classList.add(name); e.firstChild.style.webkitLineClamp = Math.floor((hh - pad) / line);
  }
  /* A place for each note: a grid that fills the room down to the panel's foot, each a little off and turned, the same each
     time for the same task. `flight`: they come from the rows they were, one after another. */
  function lay(p, ids) {
    const el = S.el, v = view();
    if (S.fresh) v.scrollTop = 0;                               // the list gives way to the board: it is in view whole
    const list = ids.map(id => p.todos.find(t => t.id === id)).filter(Boolean), W = Math.round(el.clientWidth), at = el.getBoundingClientRect(), f = footEl();
    const cells = list.length + 1, cols = W < 420 || cells === 4 ? 2 : cells <= 6 ? 3 : cells <= 20 ? 4 : 5, deep = Math.ceil(cells / cols), room = v.getBoundingClientRect().bottom - f.offsetHeight - at.top - v.scrollTop - 24;
    const cellH = clamp((room - 44) / deep, 72, 200), H = Math.round(Math.max(room, deep * cellH + 44)), cw = (W - 40) / cols, top = 22 + (H - 44 - deep * cellH) / 2, ms = [...new Set(list.map(t => t.milestoneId))];
    const notes = h('div', { class: 'anz-notes' });
    S.W = W; S.H = H; S.tall = innerHeight; S.N = []; S.at = new Map();
    el.style.height = H + 'px'; el.style.backgroundImage = cork();
    [null, ...list].forEach((t, i) => {
      const r = mulberry32(hashStr(t ? t.id : 'photo')), cx = 20 + (i % cols + 0.5) * cw + (r() - 0.5) * 10, cy = top + (Math.floor(i / cols) + 0.5) * cellH + (r() - 0.5) * Math.min(26, cellH - 66);
      const w = Math.round(Math.min(cw - 16, 134)), hh = Math.round(Math.min(cellH - 14, 112)), turn = (r() - 0.5) * 6, k = t ? ms.indexOf(t.milestoneId) % PAPER.length : 0;
      const e = t ? h('div', { class: 'anz-note', 'data-id': t.id, dir: 'auto' }, h('span', null, t.text))
        : h('div', { class: 'anz-photo' }, h('span', { class: 'anz-photo-pic' }, MapView.thumb(p, 2)), h('span', { class: 'anz-photo-name', dir: 'auto', style: 'font-size:' + Math.min(11.5, 200 / p.name.length).toFixed(1) + 'px' }, p.name));
      Object.assign(e.style, { left: Math.round(cx - w / 2) + 'px', top: Math.round(cy - hh / 2) + 'px', width: w + 'px', height: hh + 'px', rotate: turn.toFixed(2) + 'deg' });
      if (t) { e.style.background = PAPER[k]; letters(e, t.text, w, hh); }
      const a = turn * Math.PI / 180, d = hh / 2 - 7, pin = [Math.round((cx + Math.sin(a) * d) / PX), Math.round((cy - Math.cos(a) * d) / PX)];      // near its top edge, turned with it
      const dot = h('i', { class: 'anz-pin' }); dot.style.backgroundImage = pinPicture(PIN[k]); dot.style.left = pin[0] * PX - 6 + 'px'; dot.style.top = pin[1] * PX - 6 + 'px';
      const n = { id: t ? t.id : '', el: e, dot, cx, cy, w, h: hh, pin, c: PIN[k], up: false, delay: 0.06 * i };
      notes.append(e, dot); S.N.push(n); S.at.set(n.id, n);
    });
    S.inner = h('div', { class: 'anz-lens-in' }); S.lens = h('div', { class: 'anz-lens' }, S.inner); S.notes = notes;
    el.replaceChildren(notes, S.lens);
    const flight = S.fresh && rowsWere && !calm();
    if (flight) enter(at, f.getBoundingClientRect().top - 6); else for (const n of S.N) { n.delay = -1; pinned(n); }
    rowsWere = null; S.fresh = false;
    const b = $('#atkAnalyze', v), q = b && b.getBoundingClientRect(), vr = v.getBoundingClientRect(), x = q ? ((q.left + q.right) / 2 - vr.left) / PX : W / PX / 2, y = q ? (q.top - vr.top) / PX : vr.height / PX;
    const drone = ph => ({ x, y, lean: 0, hover: false, poke: 0, ph });
    S.glass = drone(rnd(0, 6)); S.thread = drone(rnd(0, 6)); S.drones = [S.glass, S.thread];
    strings.length = bits.length = 0;
  }
  const pinned = n => { n.up = true; n.dot.classList.add('up'); };
  function enter(at, low) {
    for (const n of S.N) {
      const r = rowsWere.get(n.id), x = r ? r.left - at.left - (n.cx - n.w / 2) : 0, y = r ? Math.min(r.top, low - n.h) - at.top - (n.cy - n.h / 2) : -40;     // none starts over the foot
      n.el.animate([{ translate: `${x}px ${y}px`, rotate: '0deg', opacity: r ? 1 : 0 }, { translate: '0 0', rotate: n.el.style.rotate, opacity: 1 }], { duration: 520, delay: n.delay * 1000, easing: 'cubic-bezier(.2,.9,.25,1.12)', fill: 'backwards' });
    }
  }

  /* the notes again, for the glass; a copied canvas is empty, so the photo's picture is drawn in it */
  function twin(notes) {
    const copy = notes.cloneNode(true), from = notes.querySelectorAll('canvas');
    copy.querySelectorAll('canvas').forEach((c, i) => { c.getContext('2d').drawImage(from[i], 0, 0); });
    return copy;
  }

  /* ---------- the show ---------- */
  /* a note in view, not one of the last few */
  function pick(recent, not) {
    const b = box(S.el), c = seen(b), can = S.N.filter(n => n.id && n !== not && b.y0 + n.pin[1] > c.y0 && b.y0 + (n.cy + n.h / 2) / PX < c.y1 + 6), fresh = can.filter(n => !recent.includes(n));
    const n = any(fresh.length ? fresh : can.length ? can : S.N);
    recent.push(n); if (recent.length > 3) recent.shift();
    return n;
  }
  function step(dt) {
    const b = box(S.el), G = S.glass, Y = S.thread;
    S.u = S.landed ? (performance.now() - S.landed) / 1000 : S.u + dt; S.T += dt;      // its end keeps the rows' own time, however busy the page is
    for (const d of S.drones) if (d.poke > 0) d.poke -= dt;
    for (let i = bits.length - 1; i >= 0; i--) { const p = bits[i]; p.t += dt; if (p.t > p.life) { bits.splice(i, 1); continue; } p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 120 * dt; }
    for (const n of S.N) if (!n.up && !n.gone && S.T > n.delay + 0.5) { pinned(n); spark(b.x0 + n.pin[0], b.y0 + n.pin[1], 3, ['#FFFFFF', n.c], 20); }
    for (let i = strings.length - 1; i >= 0; i--) { const s = strings[i]; if (s.real) continue; if (s.b && (s.t += dt) > s.life) s.drop += dt; if (s.drop > 0.8) strings.splice(i, 1); }
    if (S.phase === 'read' && !S.ask) read(dt, b, G, Y); else if (S.phase === 'end') end(dt, b, G, Y); else if (S.phase === 'lift') lifting(dt);
    else for (const d of S.drones) { d.hover = true; d.lean = 0; }      // Claude asks you something: they wait too
  }
  function read(dt, b, G, Y) {
    if (S.T < 1.2 && !S.glassed) { fly(G, b.x0 + b.w * 0.6, b.y0 + 30, 300, dt); fly(Y, b.x0 + b.w * 0.3, b.y0 + 24, 300, dt); return; }
    if (!S.glassed) { S.glassed = true; S.inner.replaceChildren(twin(S.notes)); Object.assign(S.inner.style, { width: S.W + 'px', height: S.H + 'px', backgroundImage: cork() }); S.recent = []; S.recent2 = []; S.dwell = 0; S.rest = 0.8; }
    S.open = Math.min(1, S.open + dt * 4);
    /* the glass: over a note, along its words, and on to the next */
    if (!S.to) { S.to = pick(S.recent); S.dwell = 0; }
    const n = S.to, along = clamp((S.dwell - 0.1) / 1.7, 0, 1) - 0.5;
    const there = fly(G, b.x0 + n.cx / PX + along * n.w / PX * 0.55 + 21, b.y0 + n.cy / PX - 27, 105, dt);
    if (there || S.dwell > 0) { S.dwell += dt; if (S.dwell > 2.1) S.to = null; }
    /* the string: from one pin to another, to see whether they go together */
    if (S.pull) {
      const e = S.pull;
      if (fly(Y, b.x0 + e.pin[0], b.y0 + e.pin[1] - 9, 95, dt)) {
        const s = strings[strings.length - 1];
        if (s && !s.b) { s.b = e; s.life = rnd(2.2, 3.6); spark(Y.x, Y.y + 9, 4, ['#FFE38A', '#FFFFFF'], 24); }
        S.held = e; S.pull = null; S.rest = rnd(0.5, 1.1);
      }
    } else if ((S.rest -= dt) < 0) {
      if (!S.held) { S.held = S.pull = pick(S.recent2); S.rest = 0.2; }
      else { const e = pick(S.recent2, S.held); if (e !== S.held) { strings.push({ a: S.held, b: null, t: 0, life: 9, drop: 0 }); S.pull = e; } }
    }
  }
  /* the waves are in: red string from each task to the one it waits for, then the notes go */
  function end(dt, b, G, Y) {
    S.open = Math.max(0, S.open - dt * 6);
    const each = Math.min(0.32, 1.1 / Math.max(1, S.pairs.length));
    while (S.tied < S.pairs.length && S.u >= S.tied * each) {
      const [from, to] = S.pairs[S.tied++].map(id => S.at.get(id));
      if (!from || !to) continue;
      strings.push({ a: from, b: to, real: true, drop: 0, gone: 0 }); spark(b.x0 + to.pin[0], b.y0 + to.pin[1], 8, ['#FFE38A', '#FFFFFF', '#E8195A'], 40);
      Y.goal = to; G.goal = from;
    }
    if (S.u > S.leave) for (const s of strings) if (s.real) s.gone += dt * 3;
    if (S.u > S.leave + 0.4) { off(dt); return; }
    for (const d of S.drones) if (d.goal) fly(d, b.x0 + d.goal.pin[0] + (d === G ? 14 : -14), b.y0 + d.goal.pin[1] - 10, 260, dt); else d.hover = true;
  }
  function lifting(dt) { S.open = 0; off(dt); }
  /* the drones leave, up and to a side each, faster and faster */
  function off(dt) {
    S.away += dt;
    const v = 140 + S.away * 900;
    for (const [d, k] of [[S.glass, 1], [S.thread, -1]]) { d.y -= v * dt; d.x += k * v * 0.3 * dt; d.hover = false; d.lean = k; }
  }

  function drawString(s, b) {
    const Y = S.thread, [x0, y0] = s.a.pin, [x1, y1] = s.b ? s.b.pin : [Y.x - b.x0, Y.y + 6 - b.y0], a = 1 - clamp(Math.max(s.drop * 1.6 - 0.3, s.gone || 0), 0, 1);
    const n = Math.max(6, Math.round(Math.hypot(x1 - x0, y1 - y0))), sag = 3 + n * 0.07 + s.drop * 60;
    for (let i = 0; i <= n; i++) {
      const k = i / n, x = b.x0 + x0 + (x1 - x0) * k, y = b.y0 + y0 + (y1 - y0) * k + sag * 4 * k * (1 - k) + s.drop * s.drop * 150 * (1 - k);
      px(x, y + 1, 1, 1, '#5E2B2B', 0.35 * a); px(x, y, 1, 1, s.real ? '#E8195A' : '#F2EEDC', a); if (s.real) px(x, y - 1, 1, 1, '#FF6FA3', 0.75 * a);
    }
    for (const n of [s.a, s.b]) if (n && n.up) { const x = b.x0 + n.pin[0], y = b.y0 + n.pin[1]; px(x - 1, y - 2, 3, 3, n.c, a); px(x - 1, y - 2, 1, 1, '#FFFFFF', 0.85 * a); }     // it goes round the needle, under the pin's head
  }
  function draw(t) {
    const b = box(S.el), c = seen(b), G = S.glass;
    g.clearRect(0, 0, cv.width, cv.height);
    g.save(); g.beginPath(); g.rect(Math.floor(b.x0) - 4, Math.floor(c.y0) - 6, Math.ceil(b.w) + 8, Math.max(0, Math.ceil(c.y1 - c.y0) + 6)); g.clip();
    for (const s of strings) drawString(s, b);
    g.restore();
    /* the glass: what is under it, larger, in a gold ring, its handle up to the drone */
    const on = S.phase === 'read' && S.glassed && S.open > 0.02;
    S.lens.style.display = on ? 'block' : 'none';
    if (on) {
      const x = Math.round(G.x - 21 - b.x0), y = Math.round(G.y + 30 - b.y0), r = LENS * PX, gx = Math.round(b.x0) + x, gy = Math.round(b.y0) + y, R = LENS * S.open;
      S.lens.style.transform = `translate(${x * PX - r}px, ${y * PX - r}px) scale(${S.open})`; S.inner.style.transform = `translate(${r - x * PX * ZOOM}px, ${r - y * PX * ZOOM}px) scale(${ZOOM})`;
      line(gx + R * 0.72, gy - R * 0.72, G.x - 3, G.y + 5, (u, v) => px(u - 1, v - 1, 4, 4, '#2B2542')); line(gx + R * 0.72, gy - R * 0.72, G.x - 3, G.y + 5, (u, v) => { px(u, v, 2, 2, '#C98A5E'); px(u, v, 1, 1, '#F2C7A0'); });
      for (let i = 0; i < 260; i++) {
        const a = i / 260 * Math.PI * 2, u = Math.cos(a), v = Math.sin(a);
        px(gx + u * (R + 2), gy + v * (R + 2), 1, 1, '#2B2542'); px(gx + u * (R + 1), gy + v * (R + 1), 1, 1, u + v < -0.4 ? '#FFF4C8' : '#F2C75C'); px(gx + u * R, gy + v * R, 1, 1, u + v > 0.5 ? '#C9A040' : '#F2C75C'); px(gx + u * (R - 1), gy + v * (R - 1), 1, 1, '#2B2542', 0.5);
      }
      for (let i = 0; i < 9; i++) { const a = Math.PI * (1.08 + i * 0.035); px(gx + Math.cos(a) * (R - 5), gy + Math.sin(a) * (R - 5), 2, 1, '#FFFFFF', 0.75); }
    }
    for (const p of bits) if (p.y < low - 1) px(p.x, p.y, p.s, p.s, p.c, 1 - Math.max(0, p.t / p.life - 0.5) * 1.6);
    for (const d of S.drones) drawDrone(d, t);
  }

  /* ---------- the two ends, over the list that came back ---------- */
  /* Its tasks go to their places in the list: each row from where its note hung. Then the panel is drawn again, with what
     came meanwhile (busy). */
  function land() {
    const col = S.el.parentElement, rows = [...col.querySelectorAll('.atk-task[data-id]')].filter(r => S.from.has(r.dataset.id));
    S.landed = performance.now();
    const from = (r, turn) => { const a = S.from.get(r.dataset.id), b = r.getBoundingClientRect(); return { translate: `${a.left - b.left}px ${a.top - b.top}px`, clipPath: `inset(-2px ${Math.max(0, b.width - a.width)}px -2px -2px)`, rotate: turn }; }, home = { translate: '0 0', clipPath: 'inset(-2px -2px -2px -2px)', rotate: '0deg' };
    if (S.phase === 'lift') {
      for (const n of S.N) { n.gone = true; n.up = false; n.dot.remove(); if (V) { const b = box(S.el); spark(b.x0 + n.pin[0], b.y0 + n.pin[1], 3, [n.c, n.c, '#D6CEE2'], 30); } }
      for (const s of strings) { s.b = s.b || s.a; s.t = 99; }
      for (const r of rows) r.animate([from(r, '0deg'), home], { duration: 380, easing: 'cubic-bezier(.2,.9,.3,1)' });
      S.done = LIFT;
      return;
    }
    const t0 = S.pairs.length ? 1500 : 600, gap = Math.min(55, 1100 / Math.max(1, rows.length)), gone = t0 + rows.length * gap + 400;
    for (const s of strings) if (!s.real) { s.b = s.b || s.a; s.t = 99; }                                 // the string it tried falls
    S.leave = t0 / 1000; S.done = gone / 1000 + 0.6;
    rows.forEach((r, i) => {
      const n = S.at.get(r.dataset.id), at = t0 + i * gap;
      r.animate([from(r, '-2deg'), home], { duration: 560, delay: at, easing: 'cubic-bezier(.2,.9,.3,1)', fill: 'backwards' });
      r.animate([{ opacity: 0 }, { opacity: 0, offset: 0.999 }, { opacity: 1 }], { duration: at, fill: 'backwards' });
      n.el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160, delay: at, fill: 'forwards' }); n.dot.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 1, delay: at, fill: 'forwards' });
    });
    for (const e of col.querySelectorAll('.atk-ms-row, .atk-wave-say, .atk-sorted, .atk-none-h, .atk-none-name, .atk-task[data-id]')) if (!rows.includes(e)) e.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, delay: gone - 120, fill: 'backwards' });
    for (const e of col.querySelectorAll('.atk-none')) e.animate({ borderTopColor: ['transparent', getComputedStyle(e).borderTopColor] }, { duration: 260, delay: gone - 120, fill: 'backwards' });      // its line would cross the cork
    S.el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 380, delay: gone - 380, easing: 'steps(6, end)', fill: 'both' });
    col.style.minHeight = S.H + 34 + 'px';                       // the panel's foot stays where it is until the board is gone
  }

  /* ---------- its clock ---------- */
  const visible = () => !!S && Attack.shown() && S.el.isConnected && S.el.getClientRects().length > 0;
  function fit() {
    if (!cv) { cv = h('canvas', { class: 'anz-cv', 'aria-hidden': 'true' }); g = cv.getContext('2d'); document.body.append(cv); }
    V = view().getBoundingClientRect(); low = footEl() ? box(footEl()).y0 : V.height / PX;
    const w = Math.round(V.width / PX), hh = Math.round(V.height / PX);
    if (cv.width !== w || cv.height !== hh) { cv.width = w; cv.height = hh; }
    Object.assign(cv.style, { left: V.left + 'px', top: V.top + 'px', width: w * PX + 'px', height: hh * PX + 'px' });
    g.imageSmoothingEnabled = false;
  }
  function run() { if (!timer && !raf) { last = performance.now(); beat(0); } }
  const beat = ms => { timer = setTimeout(() => { timer = 0; raf = requestAnimationFrame(tick); }, ms); };
  function tick(t) {
    raf = 0;
    if (!visible() || calm()) { rest(); return; }                  // the panel closed, covered, or on another building: it goes on once it is drawn again
    const dt = clamp((t - last) / 1000, 0, 0.1);
    last = t;
    fit(); step(dt);
    if (S.landed && S.u > S.done) { drop(); Attack.refresh(); return; }
    draw(t);
    beat(BEAT - 8);
  }
  function rest() { if (S && S.lens) S.lens.style.display = 'none'; clearTimeout(timer); cancelAnimationFrame(raf); timer = raf = 0; if (cv) { cv.remove(); cv = null; } }
  function drop() { rest(); S = null; strings.length = bits.length = 0; }

  /* ---------- what the Attack panel asks of it ---------- */
  /* Analyze pressed: where each task's row is, for its note to come from. */
  function begin() { rowsWere = new Map([...view().querySelectorAll('.atk-task[data-id]')].map(r => [r.dataset.id, r.getBoundingClientRect()])); }
  /* The board in the list's place: the same one as long as the same reading is shown. */
  function board(key) {
    if (!S || S.key !== key || S.phase !== 'read') { drop(); S = { key, el: h('div', { class: 'anz-board', 'aria-hidden': 'true', inert: true }), phase: 'read', landed: 0, away: 0, u: 0, T: 0, open: 0, ask: false, fresh: true, N: null, tied: 0, pairs: [] }; }
    return S.el;
  }
  /* The panel was drawn, with a reading in view (read: its building, its tasks and whether Claude asks something) or not. */
  function drawn(read) {
    if (!S) return;
    if (read && S.phase === 'read') { S.ask = read.asks; if (!S.N) lay(read.p, read.ids); }
    else if (S.phase !== 'read' && !S.landed && S.el.isConnected) land();
    if (visible() && !calm()) run();
  }
  /* It is over: the waves are in, with which task waits for which (pairs of ids), or none and the notes are rows again.
     Whether there is anything to show. */
  function over(phase, pairs = []) {
    if (!visible() || !S.N || calm()) { drop(); return false; }
    S.from = new Map(S.N.filter(n => n.id).map(n => { const b = S.el.getBoundingClientRect(); return [n.id, { left: b.left + n.cx - n.w / 2, top: b.top + n.cy - n.h / 2, width: n.w }]; }));
    Object.assign(S, { phase, pairs, u: 0, tied: 0, ask: false, leave: 9 });
    return true;
  }
  /* The list is drawn again under it: the board goes over it, or behind it as its notes become rows. */
  function under(col) { if (S && S.phase !== 'read' && !S.landed) { S.el.classList.add('over', S.phase); col.classList.add('anz-under'); col.append(S.el); } return col; }
  /* While it plays the panel is not drawn from under it: what comes meanwhile waits for its end; what you press does not. */
  const busy = () => !!(S && S.landed && S.phase !== 'read');
  const again = () => { if (S && S.phase === 'read' && S.N && S.el.isConnected && (Math.round(S.el.clientWidth) !== S.W || Math.abs(innerHeight - S.tall) > 24)) { drop(); Attack.refresh(); } };

  function init() {
    addEventListener('resize', () => { if (S) again(); });
    ArtStyle.onChange(() => { art.clear(); if (S) { drop(); Attack.refresh(); } });
    document.addEventListener('pointerdown', e => {
      if (!S || S.phase !== 'read' || !S.drones || !V || !visible() || calm() || !(e.target.closest && e.target.closest('#attackView'))) return;
      const x = (e.clientX - V.left) / PX, y = (e.clientY - V.top) / PX, d = S.drones.find(k => Math.abs(k.x - x) < 13 && Math.abs(k.y - y) < 13);
      if (d) { d.poke = 0.8; spark(d.x, d.y - 4, 8, ['#FFE38A', '#FFFFFF', '#F4A3C3'], 40); }
    });
  }
  return { init, begin, board, drawn, over, under, busy, drop, visor, fly,     // its drones, for the scan too (75-scanning.js)
    _test: { state: () => S && { key: S.key, phase: S.phase, notes: S.N ? S.N.filter(n => n.id).map(n => n.id) : null, ask: S.ask, open: S.open, strings: strings.map(s => ({ from: s.a.id, to: s.b ? s.b.id : '', real: !!s.real })),
      drones: (S.drones || []).map(d => ({ x: V ? V.left + d.x * PX : 0, y: V ? V.top + d.y * PX : 0, poked: d.poke > 0 })) }, canvas: () => !!cv } };
})();
