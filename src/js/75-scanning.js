/* ---------- the scan, while Claude reads what is added to a running attack ----------
   His task "Make the attacks always waves" in Nullovation City Hall, Attack System: "Also I would love to be able to
   analyze "adding tasks" for that analysis though, the block will not block the entire screen, it will use the one with
   blue scanning of tasks in the mock when we created the mocks for blocking the screen with analysis": Analyze Lock,
   Round 1, A1, The scan, from its mock. Only the rows Claude reads are locked, blue in the list of Add more of its tasks
   (.atk-task.scan in style.css, put there by 75-attack.js). Over them two of Claude's drones hold a beam of light and
   run it down the rows; it opens round a task, goes along its words, and on to the next. That much is only for fun:
   Claude reads them all together, so the city cannot know which one it is on. When the waves come the beam goes down
   the panel once more; cancelled, or stopped by itself, it goes out, and the drones fly off either way.
   The beam and the drones are drawn on a canvas over the panel that takes no clicks, as the case board's are
   (75-analyzing.js, whose drones these are), at two screen pixels a building pixel and only while the rows are in view.
   On Still, and in the old art style, the rows are blue and nothing moves. */
const Scanning = (() => {
  const PX = 2, BEAT = 33;                                    // screen pixels a building pixel, and milliseconds between two pictures
  const BEAM = '#5FE6F5', CORE = '#E9FDFF';
  const SIDE = 12;                                            // the nearest a drone's middle comes to the panel's edge, so it is whole: the blue rows stand in for it (.atk-task.scan)
  const DWELL = 2.1;                                          // seconds the beam stays open round one task
  const view = () => $('#attackView');
  const calm = () => Motion.still() || !ArtStyle.isNew();
  /* the scan shown: its reading (key), what it is at (read, end or lift), the beam's height and the row it is open round */
  let S = null, cv = null, g = null, V = null, low = 0, timer = 0, raf = 0, last = 0;      // V: the panel's place, low: its foot's top, in building pixels

  const px = (x, y, w, hh, c, a = 1) => { if (a <= 0 || w <= 0 || hh <= 0) return; g.globalAlpha = Math.min(1, a); g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(hh)); g.globalAlpha = 1; };
  const box = el => { const r = el.getBoundingClientRect(); return { x0: (r.left - V.left) / PX, x1: (r.right - V.left) / PX, y0: (r.top - V.top) / PX, y1: (r.bottom - V.top) / PX }; };
  /* the rows Claude reads, as they are drawn now: the panel is drawn again under the scan as the watcher speaks */
  const rows = () => [...view().querySelectorAll('.atk-task.scan')].map(el => ({ id: el.dataset.id, el, ...box(el) }));

  function step(dt, list) {
    S.T += dt;
    const [L, R] = S.drones, n = list.length;
    if (S.phase === 'read' && !n) S.phase = 'lift';            // its rows are gone from view: folded, or the list drawn without them
    if (S.phase !== 'read') {
      /* the waves are in: once more down the panel, then off; cancelled, it goes out at once */
      if (S.phase === 'end' && S.y < low + 4) { S.open = 0; S.y += 300 * dt; L.y = R.y = S.y; L.hover = R.hover = false; return; }
      S.lit = false; S.away += dt;
      const v = 140 + S.away * 900;
      for (const [d, k] of [[L, -1], [R, 1]]) { d.y -= v * dt; d.x += k * v * 0.3 * dt; d.hover = false; d.lean = k; }
      return;
    }
    const x0 = Math.max(Math.min(...list.map(r => r.x0)) - 9, SIDE), x1 = Math.min(Math.max(...list.map(r => r.x1)) + 9, cv.width - SIDE);
    let at = list.find(r => r.id === S.on);
    if (!at) { at = list[S.next % n]; S.on = at.id; S.dwell = 0; }
    const cy = (at.y0 + at.y1) / 2;
    if (S.y == null) S.y = list[0].y0 - 6;
    const there = Analyzing.fly(L, x0, S.y, 320, dt) & Analyzing.fly(R, x1, S.y, 320, dt);      // both take their step
    S.lit = S.lit || !!there;                                   // the beam is lit once they hold it
    if (!S.lit || S.ask) { S.open = Math.max(0, S.open - dt * 5); return; }      // Claude asks you something: they wait too
    const dy = cy - S.y, v = 70 * dt;
    if (Math.abs(dy) > v) { S.y += Math.sign(dy) * v; S.open = Math.max(0, S.open - dt * 5); L.y = R.y = S.y; return; }
    S.y = L.y = R.y = cy;
    S.open = Math.min(1, S.open + dt * 5); S.dwell += dt;
    if (S.dwell > DWELL) { S.next = (list.indexOf(at) + 1) % n; S.on = n > 1 ? list[S.next].id : S.on; S.dwell = n > 1 ? 0 : -0.6; }
  }
  function draw(t, list) {
    const [L, R] = S.drones;
    g.clearRect(0, 0, cv.width, cv.height);
    g.save(); g.beginPath(); g.rect(0, 0, cv.width, Math.max(0, Math.floor(low))); g.clip();      // never over the panel's foot
    const at = list.find(r => r.id === S.on);
    if (S.lit) {
      const a = 1 - S.open, x = L.x + 6, w = R.x - L.x - 12, y = Math.round(S.y), flick = 0.85 + 0.15 * Math.sin(t / 70);
      px(x, y - 3, w, 7, BEAM, 0.1 * a); px(x, y - 1, w, 3, BEAM, 0.45 * a * flick); px(x, y, w, 1, CORE, a);
      if (at && S.open > 0.02) {
        /* open round the task: a frame of light, and the place it is at along its words */
        const o = S.open, hh = (at.y1 - at.y0) * o, y0 = (at.y0 + at.y1) / 2 - hh / 2, w2 = at.x1 - at.x0;
        px(at.x0, y0, w2, hh, BEAM, 0.08 * o);
        px(at.x0 - 1, y0 - 1, w2 + 2, 1, BEAM, o); px(at.x0 - 1, y0 + hh, w2 + 2, 1, BEAM, o); px(at.x0 - 1, y0, 1, hh, BEAM, o); px(at.x1, y0, 1, hh, BEAM, o);
        px(L.x + 6, y, at.x0 - L.x - 7, 1, CORE, o); px(at.x1 + 1, y, R.x - at.x1 - 7, 1, CORE, o);
        const words = at.el.querySelector('.atk-task-text'), b = words && box(words), u = clamp(S.dwell / (DWELL - 0.4), 0, 1);
        if (b && o > 0.9) { px(b.x0, b.y1, (b.x1 - b.x0) * u, 1, BEAM, 0.7); px(b.x0 + (b.x1 - b.x0) * u, b.y0, 1, b.y1 - b.y0 + 1, CORE, flick); }
      }
    }
    for (const d of [L, R]) { const im = Analyzing.visor(d, t, S.ask), bob = d.hover ? Math.round(Math.sin(t / 250 + d.ph)) : 0; g.drawImage(im, Math.round(d.x - im.at.x), Math.round(d.y + bob - im.at.y)); }
    g.restore();
  }

  /* ---------- its clock ---------- */
  const visible = () => !!S && Attack.shown();
  function fit() {
    if (!cv) { cv = h('canvas', { class: 'anz-cv scn-cv', 'aria-hidden': 'true' }); g = cv.getContext('2d'); document.body.append(cv); }
    V = view().getBoundingClientRect();
    const foot = $(':scope > .atk-foot', view()), w = Math.round(V.width / PX), hh = Math.round(V.height / PX);
    low = foot ? (foot.getBoundingClientRect().top - V.top) / PX : hh;
    if (cv.width !== w || cv.height !== hh) { cv.width = w; cv.height = hh; }
    Object.assign(cv.style, { left: V.left + 'px', top: V.top + 'px', width: w * PX + 'px', height: hh * PX + 'px' });
    g.imageSmoothingEnabled = false;
  }
  function run() { if (!timer && !raf) { last = performance.now(); beat(0); } }
  const beat = ms => { timer = setTimeout(() => { timer = 0; raf = requestAnimationFrame(tick); }, ms); };
  function tick(t) {
    raf = 0;
    if (!visible() || calm()) { rest(); if (S && S.phase !== 'read') S = null; return; }       // the panel closed or covered: it goes on once it is drawn again
    const dt = clamp((t - last) / 1000, 0, 0.1);
    last = t;
    fit();
    const list = rows();
    if (!S.drones) { const b = $('[data-key="more-read"]', view()), q = b ? box(b) : { x0: 40, x1: 40, y0: low, y1: low }, x = (q.x0 + q.x1) / 2; S.drones = [{ x: x - 8, y: q.y0, lean: 0, hover: false, ph: 0 }, { x: x + 8, y: q.y0, lean: 0, hover: false, ph: 2 }]; }      // they come from its button
    step(dt, list);
    if (S.phase !== 'read' && S.away > 0.9) { drop(); return; }
    draw(t, list);
    beat(BEAT - 8);
  }
  function rest() { clearTimeout(timer); cancelAnimationFrame(raf); timer = raf = 0; if (cv) { cv.remove(); cv = null; } }
  function drop() { rest(); S = null; }

  /* ---------- what the Attack panel asks of it ---------- */
  /* The panel was drawn, with rows Claude reads in view (read: its reading's key, and whether Claude asks something) or
     not: then the beam goes out. */
  function drawn(read) {
    if (read) { if (!S || S.key !== read.key || S.phase !== 'read') { drop(); S = { key: read.key, phase: 'read', T: 0, y: null, on: '', next: 0, dwell: 0, open: 0, away: 0, lit: false, ask: false, drones: null }; } S.ask = !!read.asks; }
    else if (S && S.phase === 'read') S.phase = 'lift';
    if (S && visible() && !calm()) run(); else if (S && S.phase !== 'read') drop();
  }
  /* The waves are in: once more down the panel. */
  function over() { if (S && S.phase === 'read') S.phase = 'end'; }

  function init() { ArtStyle.onChange(() => { if (S) { drop(); Attack.refresh(); } }); }
  return { init, drawn, over,
    _test: { state: () => S && { key: S.key, phase: S.phase, on: S.on, lit: S.lit, open: S.open, ask: S.ask, y: V && S.y != null ? V.top + S.y * PX : null, drones: (S.drones || []).map(d => ({ x: V ? V.left + d.x * PX : 0, y: V ? V.top + d.y * PX : 0 })) }, canvas: () => !!cv } };
})();
