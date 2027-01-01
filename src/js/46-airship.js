/* ---------- Claude's airship (1.0.18) ----------
   Claude Usage, Round 1, A1: an airship crosses the city slowly and turns back at its edge, its lit board saying how
   much of Claude's week is used, then of the session (NOW), a few seconds each; out, it says when Claude is back. The
   board is calm, gold from 75% and red from 90%. A click on it opens the usage panel; the mouse resting on it says both.
   It flies while the city knows Claude's usage (Usage, from the T3 watcher), with the traffic, and Settings, Life can
   keep it in. Its art is src/air (art/props/airship.py): nine frames, 0 its nose down the right, 8 up the left, seven
   between them for its turn. Over everything on the map but the bubbles; its shadow on the ground under it. */
const Airship = (() => {
  const M = AIRSHIP, LAST = M.frames - 1;
  const SPEED = 0.4, DRIFT = 0.07, ALT = 88, TURN = 2.6, PAGE = 3600;     // tiles a second along, and across to its next lane; map px up; seconds to turn; ms a page
  const HUE = { calm: ['#4FF0FF', '#1E6F80'], gold: ['#FFD94A', '#7A6222'], red: ['#FF5A7A', '#7C2440'] };
  let img = null, last = 0, skew = 0;
  const ship = { i: 0, j: 0, lane: 0, dir: 1, turn: 0, placed: '' };
  { const im = new Image(); im.onload = () => { img = im; if (on()) MapView.invalidate(); }; im.src = M.url; }

  const on = () => !!img && typeof Usage !== 'undefined' && Usage.has() && Traffic.active() && DB.city.airship !== false;
  /* Its lanes run along the city's a axis; it is seen ALT px above its lane, so they start nearer the front. */
  const laneAt = f => WORLD.TJ * (0.3 + 0.62 * f);
  function place() {
    const key = [WORLD.TI, WORLD.TJ].join();
    if (ship.placed === key) return;
    ship.placed = key; ship.i = WORLD.TI * (0.25 + 0.4 * Math.random()); ship.j = ship.lane = laneAt(Math.random()); ship.dir = Math.random() < 0.5 ? 1 : -1; ship.turn = 0;
  }
  function step(t) {
    if (!on()) { last = 0; return false; }
    place();
    if (!last) { last = t; return true; }
    const dt = Math.min(0.5, (t - last) / 1000);
    if (dt < 0.045) return false;
    last = t;
    if (ship.turn) {                                                     // round at the edge, slowly, still drifting on a little
      ship.turn += dt;
      ship.i += ship.dir * SPEED * 0.35 * dt * (1 - 2 * Math.min(1, ship.turn / TURN));
      if (ship.turn >= TURN) { ship.turn = 0; ship.dir = -ship.dir; }
      return true;
    }
    ship.i += ship.dir * SPEED * dt;
    const d = ship.lane - ship.j; ship.j += Math.sign(d) * Math.min(Math.abs(d), DRIFT * dt);
    if (ship.dir > 0 ? ship.i > WORLD.TI - 1 : ship.i < 1) { ship.turn = 1e-6; ship.lane = laneAt(Math.random()); }
    return true;
  }
  const frameNow = () => {
    const at = ship.dir > 0 ? 0 : LAST;
    if (!ship.turn) return at;
    const k = clamp(Math.floor(ship.turn / TURN * M.frames), 0, LAST);
    return ship.dir > 0 ? k : LAST - k;
  };
  const snap = v => Math.round(v * 2) / 2;                                // a building's pixel, half a map pixel
  function spot(t) {
    place();
    const [wx, wy] = MapView.tileToWorld(ship.i, ship.j);
    return { x: snap(wx - M.cx / 2), y: snap(wy - ALT - Math.sin((t + skew) / 1700) * 1.5 - M.cy / 2), wx, wy };
  }

  /* ---------- the board's letters: 5 by 7 for the number, 3 by 5 for its word ---------- */
  const F5 = { 0: '01110100011000110001100011000101110', 1: '00100011000010000100001000010001110', 2: '01110100010000100010001000100011111', 3: '11111000100010000010000011000101110', 4: '00010001100101010010111110001000010', 5: '11111100001111000001000011000101110', 6: '00110010001000011110100011000101110', 7: '11111000010001000100010000100001000', 8: '01110100011000101110100011000101110', 9: '01110100011000101111000010001001100', '%': '11000110010001000100010001001100011', ':': '0010100' };
  const F3 = { A: '010101111101101', B: '110101110101110', C: '011100100100011', E: '111100110100111', K: '101101110101101', M: '1000111011101011000110001', N: '1000111001101011001110001', O: '010101101101010', P: '110101110100100', W: '1000110001101011010101010' };
  function letters(put, s, x, y, font, scale = 1) {                      // put(x, y) for each lamp of the words; returns their width
    const H = font === F5 ? 7 : 5;
    let cx = x;
    for (const ch of s) {
      const m = font[ch]; if (!m) continue;
      const w = m.length / H, narrow = font === F5 && ch === '1' ? 1 : 0;    // the 5 by 7's 1 is three wide
      for (let r = 0; r < H; r++) for (let q = 0; q < w; q++) if (m[r * w + q] === '1') for (let a = 0; a < scale; a++) for (let b = 0; b < scale; b++) put(cx + (q - narrow) * scale + a, y + r * scale + b);
      cx += (w - 2 * narrow + 1) * scale;
    }
    return cx - x - scale;
  }
  const wide = (s, font, scale) => letters(() => {}, s, 0, 0, font, scale);
  /* What it says: the week, then the session; out, only when Claude is back. */
  const hour = ts => { const [v, half] = fmtTime(ts).split(' '); return { v, half }; };
  function pages(u = Usage.now()) {
    if (u.week && u.week.out) return [{ k: 'BACK', ...hour(u.week.resets), lv: 'red' }];
    if (u.session && u.session.out) return [{ k: 'BACK', ...hour(u.session.resets), lv: 'red' }];
    return [['WEEK', u.week], ['NOW', u.session]].filter(x => x[1]).map(([k, w]) => ({ k, v: w.used + '%', n: w.used, lv: Usage.level(w.used) }));
  }
  function face(pg, dark) {                                              // the board, flat, a pixel a lamp
    const w = M.bw, hh = M.bh, [c, g] = mkCanvas(w, hh), [hi, lo] = HUE[pg.lv];
    const px = (x, y, col) => { g.fillStyle = col; g.fillRect(x, y, 1, 1); }, lamp = (x, y) => px(x, y, hi);
    for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) px(x, y, (x + y) % 2 ? '#241E3B' : '#1D1830');   // unlit lamps
    const vw = wide(pg.v, F5, 2), kw = wide(pg.k, F3, 1);
    if (pg.k === 'BACK') {
      if (!dark) { letters(lamp, pg.k, Math.floor((w - kw) / 2), 2, F3); const x = Math.floor((w - vw - 3 - wide(pg.half, F3, 1)) / 2); letters(lamp, pg.v, x, 9, F5, 2); letters(lamp, pg.half, x + vw + 3, 18, F3); }   // AM or PM small, on the hour's foot
      return c;
    }
    const x0 = Math.floor((w - (kw + 4 + vw)) / 2), full = w - 8, lit = Math.round(full * pg.n / 100);
    letters(lamp, pg.k, x0, 7, F3); letters(lamp, pg.v, x0 + kw + 4, 3, F5, 2);
    for (let q = 0; q < full; q++) { px(4 + q, hh - 5, q < lit ? hi : lo); px(4 + q, hh - 4, q < lit ? hi : lo); }
    return c;
  }
  /* A frame at the light, its lit windows kept, with what the board says on it; kept until either changes. */
  const KEEP = new Set(['#FFE38A', '#2B2542'].map(x => parseInt(x.slice(1), 16)));
  let plain = new Map(), dressed = new Map(), lightAt = -1;
  function bare(k) {
    if (lightAt !== Light.t) { plain = new Map(); dressed = new Map(); lightAt = Light.t; }
    if (plain.has(k)) return plain.get(k);
    const [c, g] = mkCanvas(M.w, M.h);
    g.drawImage(img, k * M.w, 0, M.w, M.h, 0, 0, M.w, M.h);
    if (Light.t > 0) {
      const d = g.getImageData(0, 0, M.w, M.h), a = d.data;
      for (let i = 0; i < a.length; i += 4) {
        if (!a[i + 3] || KEEP.has((a[i] << 16) | (a[i + 1] << 8) | a[i + 2])) continue;
        const n = Light.rgb(a[i], a[i + 1], a[i + 2]); if (n) { a[i] = n[0]; a[i + 1] = n[1]; a[i + 2] = n[2]; }
      }
      g.putImageData(d, 0, 0);
    }
    plain.set(k, c);
    return c;
  }
  function picture(t) {
    const k = frameNow(), at = M.boards[k], base = bare(k);
    if (!at) return base;                                                // turning: its board out
    const ps = pages(); if (!ps.length) return base;
    const pg = ps[Math.floor((t + skew) / PAGE) % ps.length], dark = pg.k === 'BACK' && Math.floor((t + skew) / 700) % 4 === 3;
    const beat = pg.lv === 'red' && Math.floor((t + skew) / 420) % 2 === 1, key = [k, pg.k, pg.v, pg.half, pg.lv, dark, beat].join('|');
    if (dressed.has(key)) return dressed.get(key);
    if (dressed.size > 24) dressed.clear();
    const [c, g] = mkCanvas(M.w, M.h), f = face(pg, dark);
    g.drawImage(base, 0, 0);
    for (let i = 0; i < M.bw; i++) g.drawImage(f, i, 0, 1, M.bh, at[0] + i, at[1] + (i >> 1), 1, M.bh);   // its columns a pixel down every two, as the signs' are
    if (beat) { g.fillStyle = '#FF5A7A'; g.fillRect(at[0] + (k ? 14 : 40), at[1] - 14, 3, 3); }            // a lamp on its back, low or out
    dressed.set(key, c);
    return c;
  }
  function drawGround(g) {                                               // its shadow, an oval on the streets and roofs under it
    if (!on() || !ArtMore.shadows()) return;
    const { wx, wy } = spot(performance.now());
    g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = Light.t > 0.5 ? '#B9B2D6' : '#D3CAE6';
    for (let r = -10; r <= 10; r += 0.5) { const w = snap(26 * Math.sqrt(Math.max(0, 1 - (r / 10) ** 2))); g.fillRect(snap(wx) - w, snap(wy + r), 2 * w, 0.5); }
    g.restore();
  }
  function drawAir() {
    if (!on()) return;
    const t = performance.now(), s = spot(t);
    MapView.drawHalf(picture(t), s.x, s.y);
  }
  /* Whether a point of the map is on it. */
  function at(wx, wy) {
    if (!on()) return false;
    const s = spot(performance.now()), x = Math.floor((wx - s.x) * 2), y = Math.floor((wy - s.y) * 2);
    if (x < 0 || y < 0 || x >= M.w || y >= M.h) return false;
    return bare(frameNow()).getContext('2d').getImageData(x, y, 1, 1).data[3] > 0;
  }
  return { on, step, nextIn: toBeat, drawGround, drawAir, at,
    _test: { ship, pages, hour, face, picture: () => picture(performance.now()), frame: frameNow, spot: () => spot(performance.now()), ahead: ms => { skew += ms; } } };
})();
