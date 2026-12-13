/* Marquee signs (0.3.27), his task "Build the Marquee system": "isometric signs that get attached to buildings ...
   after generating the Marquee, you can choose to mirror it (add to the sidde you want) and appear part of the
   building." Designed in Marquee Signs, Round 1: drawn in code (S1), in its building's colors (S3), saying the words
   you write, the project's name until you do (S2), on every building unless you turn its sign off (S4), put in place by
   you (P2), its bulbs chasing day and night (L1), the same while the building sleeps (L2) and in both art styles (R1).
   Where it sits waits for this build (P1: "Decide after the next mock"), so a sign can sit flat on the wall, stick out
   from it, stand on the roof or on posts on its plot, to try each in the city.

   A sign is drawn flat once, at the buildings' pixel size, half a map pixel: a frame, a dark panel, the words in a pixel
   font (3 by 5, or 5 by 7 when big) with a shadow, and bulbs every other pixel round its edge. Then each column moves
   down or up by the city's 2:1 slant, so the words read left to right on either side, and its top and its near end
   take a pixel of depth. Its four frames are the bulbs' chase. A sign mirrors with its building: its spot and its side
   are kept as on the building unmirrored. */
const Marquee = (() => {
  /* 3 by 5 letters, row by row (the art experiments' font, with the digits and marks added) */
  const F3 = {
    A: '010101111101101', B: '110101110101110', C: '011100100100011', D: '110101101101110', E: '111100110100111', F: '111100110100100',
    G: '011100101101011', H: '101101111101101', I: '111010010010111', J: '001001001101010', K: '101101110101101', L: '100100100100111',
    M: '101111111101101', N: '110101101101101', O: '010101101101010', P: '110101110100100', Q: '010101101110011', R: '110101110101101',
    S: '011100010001110', T: '111010010010010', U: '101101101101111', V: '101101101101010', W: '101101111111101', X: '101101010101101',
    Y: '101101010010010', Z: '111001010100111',
    0: '111101101101111', 1: '010110010010111', 2: '111001111100111', 3: '111001011001111', 4: '101101111001001',
    5: '111100111001111', 6: '111100111101111', 7: '111001001010010', 8: '111101111101111', 9: '111101111001111',
    ' ': '000000000000000', ',': '000000000010100', '.': '000000000000010', '!': '010010010000010', '?': '111001011000010',
    "'": '010010000000000', '-': '000000111000000', '&': '010101010101011', ':': '000010000010000', '+': '000010111010000',
  };
  /* 5 by 7 letters, for a big sign */
  const F5 = {
    A: '01110100011000111111100011000110001', B: '11110100011000111110100011000111110', C: '01110100011000010000100001000101110',
    D: '11110100011000110001100011000111110', E: '11111100001000011110100001000011111', F: '11111100001000011110100001000010000',
    G: '01110100011000010111100011000101111', H: '10001100011000111111100011000110001', I: '01110001000010000100001000010001110',
    J: '00111000100001000010000101001001100', K: '10001100101010011000101001001010001', L: '10000100001000010000100001000011111',
    M: '10001110111010110101100011000110001', N: '10001100011100110101100111000110001', O: '01110100011000110001100011000101110',
    P: '11110100011000111110100001000010000', Q: '01110100011000110001101011001001101', R: '11110100011000111110101001001010001',
    S: '01111100001000001110000010000111110', T: '11111001000010000100001000010000100', U: '10001100011000110001100011000101110',
    V: '10001100011000110001100010101000100', W: '10001100011000110101101011010101010', X: '10001100010101000100010101000110001',
    Y: '10001100010101000100001000010000100', Z: '11111000010001000100010001000011111',
    0: '01110100011001110101110011000101110', 1: '00100011000010000100001000010001110', 2: '01110100010000100010001000100011111',
    3: '11111000100010000010000011000101110', 4: '00010001100101010010111110001000010', 5: '11111100001111000001000011000101110',
    6: '00110010001000011110100011000101110', 7: '11111000010001000100010000100001000', 8: '01110100011000101110100011000101110',
    9: '01110100011000101111000010001001100',
    ' ': '00000000000000000000000000000000000', '.': '00000000000000000000000000110001100', ',': '00000000000000000000011000010001000',
    '!': '00100001000010000100001000000000100', '?': '01110100010000100010001000000000100', "'": '00100001000100000000000000000000000',
    '-': '00000000000000011111000000000000000', '&': '01100100101010001000101011001001101', ':': '00000011000110000000011000110000000',
    '+': '00000001000010011111001000010000000',
  };
  const SIDES = ['left', 'right'], MOUNTS = ['wall', 'hanging', 'roof', 'posts'], SIZES = ['small', 'big'];
  const MAX = 20, CHASE_MS = 100;
  const LEGS = { wall: 0, hanging: 0, roof: 5, posts: 14 };          // building pixels under the panel
  const POST = '#3B3358', POST_HI = '#5E5285';                        // posts, legs and the hanging arm: the city's dark steel

  /* Only the letters the font has: A to Z, 0 to 9 and . , ! ? ' - & : +. The rest is left out; accents come off. */
  const clean = s => String(s || '').toUpperCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^A-Z0-9 .,!?'&:+-]/g, '').replace(/ +/g, ' ').replace(/^ /, '');
  /* The project's name until you write the words (S2a): cut at a word when it runs past 20 letters. */
  function defaultWords(p) {
    const s = clean(p && p.name).trim();
    if (s.length <= MAX) return s;
    const cut = s.slice(0, MAX + 1).lastIndexOf(' ');
    return (cut > 0 ? s.slice(0, cut) : s.slice(0, MAX)).replace(/[ ,:&+-]+$/, '').replace(/ (AND|OF|THE|A|TO|FOR|IN)$/, '');
  }
  /* A sign's settings as saved: only what differs from a new sign. */
  function read(s) {
    if (!s || typeof s !== 'object') return null;
    const out = {}, num = n => typeof n === 'number' && isFinite(n);
    if (s.off === true) out.off = true;
    const text = typeof s.text === 'string' ? clean(s.text).trim().slice(0, MAX) : '';
    if (text) out.text = text;
    if (s.side === 'right') out.side = 'right';
    if (MOUNTS.includes(s.mount) && s.mount !== 'posts') out.mount = s.mount;
    if (s.size === 'big') out.size = 'big';
    if (Array.isArray(s.at) && s.at.length === 2 && s.at.every(num)) out.at = [clamp(Math.round(s.at[0] * 2) / 2, -64, 64), clamp(Math.round(s.at[1] * 2) / 2, -140, 40)];
    return Object.keys(out).length ? out : null;
  }
  /* Where a sign stands until you move it, from the plot's middle in map pixels, on the building unmirrored: on posts
     at the plot's front edge, as in the first mock; on the wall, a third of the way up its side, and sticking out,
     its arm's plate on the wall a little higher, each by the building's height there, read from its picture; on the
     roof, standing on its level (MapView.roofOf). A hanging sign's anchor is its plate, where it holds the wall. */
  const half = n => Math.round(n * 2) / 2;
  function spot(p, mount, side) {
    const L = side === 'left' ? -1 : 1, seen = x => (p && p.flip ? -x : x);
    if (mount === 'wall') return [14 * L, half(-MapView.topAt(p, seen(14 * L)) * 0.3)];
    if (mount === 'hanging') return [9 * L, half(-MapView.topAt(p, seen(9 * L)) * 0.45)];
    if (mount === 'roof') return [0, -Math.round(MapView.roofOf(p).h)];
    return [27 * L, 13];
  }
  /* A sign as it shows: its side and spot follow the building's mirror. */
  function of(p) {
    const s = (p && p.sign) || {}, flip = !!(p && p.flip);
    const side0 = s.side === 'right' ? 'right' : 'left', mount = MOUNTS.includes(s.mount) ? s.mount : 'posts';
    const at0 = Array.isArray(s.at) ? s.at : spot(p, mount, side0);
    return { on: !s.off, text: s.text || defaultWords(p), own: !!s.text, side0, side: flip ? (side0 === 'left' ? 'right' : 'left') : side0,
      mount, size: s.size === 'big' ? 'big' : 'small', at: [flip ? -at0[0] : at0[0], at0[1]], placed: Array.isArray(s.at) };
  }
  const on = p => !!(p && !(p.sign && p.sign.off));

  /* Its building's colors (S3), from the building's own picture by day: the frame is its lead color, the panel a deep
     shade of it, the words its second color made bright, and the bulbs the color of its lit windows, else butter. */
  const pals = new Map();
  function colorsOf(rgba, upTo = rgba.length) {
    const n = new Map();
    for (let i = 0; i < upTo; i += 4) {
      if (rgba[i + 3] < 200) continue;
      const k = (rgba[i] << 16) | (rgba[i + 1] << 8) | rgba[i + 2];
      n.set(k, (n.get(k) || 0) + 1);
    }
    return [...n].map(([k, count]) => {
      const c = [(k >> 16) & 255, (k >> 8) & 255, k & 255], [hh, ss, ll] = rgbToHsl(...c);
      return { hex: rgbToHex(c), n: count, h: hh, s: ss, l: ll, light: isLightColor(...c) };
    });
  }
  const hueGap = (a, b) => { const d = Math.abs(a - b) % 1; return Math.min(d, 1 - d); };
  const hsl = (hh, ss, ll) => rgbToHex(hslToRgb(hh, clamp(ss, 0, 1), clamp(ll, 0, 1)));
  function palette(p) {
    const { art } = MapView.artFor(p);
    const key = art ? 'a' + art.url.length + ':' + art.w + ':' + art.h + ':' + art.count : 'b' + hashStr(p.id);
    const hit = pals.get(p.id);
    if (hit && hit.key === key) return hit;
    let cols;
    if (art && art.src) {                                    // the building, not its plot: the rows over the plot's diamond, when they hold enough of it
      const rows = Math.max(0, art.h - Math.round(art.w / 2)), up = colorsOf(art.src.base, rows * art.w * 4);
      cols = up.reduce((n, c) => n + c.n, 0) >= 400 ? up : colorsOf(art.src.base);
    }
    else {                                                    // the code-drawn placeholder: its two colors, as renderBuilding picks them
      const seed = hashStr(p.id), a = hexToRgb(BUILD_COLORS[seed % BUILD_COLORS.length]), b = hexToRgb(BUILD_COLORS[(seed >>> 11) % BUILD_COLORS.length]);
      cols = colorsOf(new Uint8ClampedArray([...a, 255, ...a, 255, ...a, 255, ...b, 255]));
    }
    const ranked = cols.filter(c => !c.light && c.s >= 0.25 && c.l >= 0.3 && c.l <= 0.88).sort((A, B) => B.n * (0.4 + B.s) - A.n * (0.4 + A.s));
    const lead = ranked[0] || { hex: '#B7A5F0', h: 0.71, s: 0.7, l: 0.79, n: 1 };
    const lit = cols.filter(c => c.light && c.n >= 3).sort((A, B) => B.n - A.n)[0];
    const second = ranked.find(c => hueGap(c.h, lead.h) > 0.1 && c.n >= lead.n * 0.06)   // its second color; else its lights'; else across the wheel
      || (lit && hueGap(lit.h, lead.h) > 0.1 ? lit : { h: (lead.h + 0.45) % 1, s: 0.6 });
    const text = hsl(second.h, Math.max(second.s, 0.6), 0.74), bulb = lit ? lit.hex : '#FFE38A';
    const out = { key, frame: lead.hex, frameHi: lighten(lead.hex, 0.35), frameDk: darken(lead.hex, 0.45),
      panel: hsl(lead.h, clamp(lead.s * 0.7, 0.2, 0.55), 0.18), text, textDk: darken(text, 0.6), bulb, bulbOff: darken(bulb, 0.5) };
    pals.set(p.id, out);
    return out;
  }

  /* The flat sign: a role for each pixel (1 frame, 2 panel, 3 letter, 4 its shadow) and its bulbs round the edge in
     chase order, clockwise from the top left. Its corners are left open. */
  function flatSign(text, big) {
    const F = big ? F5 : F3, gw = big ? 5 : 3, gh = big ? 7 : 5, adv = gw + 1, chars = [...text];
    const W = Math.max(3, chars.length) * adv - 1 + 8, H = gh + 8, role = new Uint8Array(W * H).fill(1);
    for (let y = 2; y < H - 2; y++) for (let x = 2; x < W - 2; x++) role[y * W + x] = 2;
    const x0 = 4 + Math.floor((W - 8 - (chars.length * adv - 1)) / 2);
    for (const [layer, d] of [[4, 1], [3, 0]]) chars.forEach((ch, i) => {
      const g = F[ch] || F[' '];
      for (let k = 0; k < g.length; k++) if (g[k] === '1') {
        const x = x0 + i * adv + (k % gw) + d, y = 4 + Math.floor(k / gw) + d;
        if (x < W - 2 && y < H - 2) role[y * W + x] = layer;
      }
    });
    for (const [x, y] of [[0, 0], [W - 1, 0], [0, H - 1], [W - 1, H - 1]]) role[y * W + x] = 0;
    const bulbs = [];
    for (let x = 1; x < W - 1; x += 2) bulbs.push([x, 0]);
    for (let y = 2; y < H - 1; y += 2) bulbs.push([W - 1, y]);
    for (let x = W - 2 - ((W - 3) % 2); x >= 1; x -= 2) bulbs.push([x, H - 1]);
    for (let y = H - 3; y >= 2; y -= 2) bulbs.push([0, y]);
    return { W, H, role, bulbs };
  }
  /* The sign on the map, in building pixels, as four canvases of the bulbs' chase, and its anchor (rx, ry): the middle
     of the line it stands on. On the wall, on the roof and on posts it faces the side picked: on the left side each
     column steps down to the right, as the building's left wall does. Sticking out, it stands across that wall, so it
     slants the other way, and an arm along its top holds it to the wall. Faces turned right are a little darker, as the
     buildings' are, lit from the top left; its words and its lit bulbs keep their color at night. */
  function build(o, pal) {
    const f = flatSign(o.text, o.size === 'big'), { W, H } = f;
    const hang = o.mount === 'hanging', legs = LEGS[o.mount], top = hang ? 4 : 1;
    const s = hang ? (o.side === 'left' ? -1 : 1) : (o.side === 'left' ? 1 : -1);
    const xa = hang && s > 0 ? -3 : -1, xb = hang && s < 0 ? W + 2 : W;
    const raw = x => (s > 0 ? Math.floor(x / 2) : -Math.floor(x / 2));
    let lo = Infinity, hi = -Infinity;
    for (let x = xa; x <= xb; x++) { lo = Math.min(lo, raw(x)); hi = Math.max(hi, raw(x)); }
    const off = x => raw(x) - lo, ox = -xa, cw = xb - xa + 1, chh = top + H + legs + (hi - lo) + 1;
    const shade = hex => { const v = Light.rgb(...hexToRgb(hex)); return v ? rgbToHex(v) : hex; };
    const tint = hex => (s < 0 ? mix(hex, '#2B2542', 0.16) : hex);
    const C = { 1: shade(tint(pal.frame)), 2: shade(tint(pal.panel)), 3: pal.text, 4: shade(pal.textDk), hi: shade(pal.frameHi), dk: shade(pal.frameDk),
      on: pal.bulb, off: shade(pal.bulbOff), post: shade(POST), postHi: shade(POST_HI) };
    const [base, g] = mkCanvas(cw, chh);
    const put = (gg, x, y, c) => { gg.fillStyle = c; gg.fillRect(ox + x, y, 1, 1); };
    if (legs) for (const lx of [2, W - 4]) for (const [cx, c] of [[lx, C.postHi], [lx + 1, C.post]]) {
      for (let k = 0; k < legs; k++) put(g, cx, top + H + off(cx) + k, c);
    }
    for (let x = 1; x < W - 1; x++) put(g, x, top - 1 + off(x), C.hi);                  // its top
    const xe = s > 0 ? W : -1;
    for (let y = 1; y < H - 1; y++) put(g, xe, top + y + off(xe), C.dk);               // its near end
    if (hang) {
      const wall = s < 0 ? W + 2 : -3, from = Math.min(1, wall), to = Math.max(W - 2, wall);
      for (let x = from; x <= to; x++) put(g, x, top - 3 + off(x), C.post);           // the arm
      for (const x of [2, W - 3]) for (const y of [top - 2, top - 1]) put(g, x, y + off(x), C.postHi);
      for (let y = top - 4; y <= top + 1; y++) put(g, wall, y + off(wall), C.postHi);  // the plate on the wall
    }
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const r = f.role[y * W + x]; if (r) put(g, x, top + y + off(x), C[r]); }
    const frames = [0, 1, 2, 3].map(k => {
      const [c, gg] = mkCanvas(cw, chh);
      gg.drawImage(base, 0, 0);
      f.bulbs.forEach(([bx, by], i) => put(gg, bx, top + by + off(bx), ((i - k) % 4 + 4) % 4 < 2 ? C.on : C.off));
      return c;
    });
    const mid = Math.floor(W / 2), wall = s < 0 ? W + 2 : -3;
    return { frames, rx: ox + (hang ? wall : mid), ry: hang ? top + 2 + off(wall) : top + H + legs + off(mid), w: cw, h: chh, s };
  }
  const built = new Map();
  function render(p) {
    const o = of(p), pal = palette(p);
    const key = [o.text, o.size, o.side, o.mount, pal.key, Light.t].join('|');
    const hit = built.get(p.id);
    if (hit && hit.key === key) return hit;
    const out = Object.assign({ key }, build(o, pal));
    built.set(p.id, out);
    return out;
  }
  /* The chase, on the city's beat: two bulbs lit in every four, a step every 100 ms; Still holds it. */
  const frameAt = t => (Motion.still() ? 0 : Math.floor(t / CHASE_MS) % 4);
  const nextIn = t => (Motion.still() ? Infinity : CHASE_MS - (t % CHASE_MS));

  /* ---------- changing a sign ---------- */
  function set(p, patch) {
    const merged = Object.assign({}, p.sign || {}, patch);
    if (merged.at == null) delete merged.at;
    const next = read(merged);
    if (next) p.sign = next; else delete p.sign;
    changed(p, { touch: false });
  }
  /* Moves it by map pixels as seen, kept as on the building unmirrored. */
  function move(p, dx, dy) {
    const o = of(p), k = p.flip ? -1 : 1, at0 = [o.at[0] * k, o.at[1]];
    set(p, { at: [at0[0] + dx * k, at0[1] + dy] });
  }

  /* ---------- the Sign in the Building panel ---------- */
  let unfolded = null;                                         // the project whose sign is open to change, kept while it draws again
  const choice = (id, label, options, current, pick) => h('div', { class: 'sg-row' },
    h('span', { class: 'sg-label', id: id + 'L' }, label),
    h('div', { id, class: 'sg-opts', role: 'group', 'aria-labelledby': id + 'L' }, options.map(([v, name]) =>
      h('button', { class: 'btn sg-opt', type: 'button', 'data-v': v, 'aria-pressed': String(v === current), onclick: () => pick(v) }, name))));
  function panel(p) {
    const box = h('div', { class: 'sg-edit', id: 'pvSignEdit' });
    const change = h('button', { id: 'pvSignChange', class: 'btn btn-quiet btn-small', type: 'button', 'aria-expanded': 'false', onclick: () => fold(change.getAttribute('aria-expanded') === 'true') }, 'Change');
    const show = h('input', { id: 'pvSignOn', type: 'checkbox', class: 'cb', checked: on(p), onchange: e => { set(p, { off: !e.target.checked }); draw(); } });
    const row = h('div', { class: 'pv-h-row' }, h('span', { class: 'set-hrow sg-head' }, h('h3', { class: 'pv-h' }, 'Sign')), change);
    const sec = h('section', { class: 'sg' }, row, h('label', { class: 'check' }, show, 'Show a sign'), box);
    const fold = shut => { unfolded = shut ? null : p.id; draw(); };
    let scene = null;
    function draw() {
      const o = of(p), open = unfolded === p.id && o.on;
      change.hidden = !o.on;
      change.setAttribute('aria-expanded', String(open)); change.textContent = open ? 'Done' : 'Change';
      if (!open) { box.replaceChildren(); scene = null; return; }
      if (!scene) scene = sceneFor(p, () => { const b = $('#pvSignBack', box); if (b) b.hidden = false; });
      const had = document.activeElement && box.contains(document.activeElement) ? document.activeElement : null;
      const keep = had && had.closest('[data-v]') ? { group: had.closest('.sg-opts').id, v: had.dataset.v } : had && had.id ? { id: had.id } : null;
      const words = h('input', { id: 'pvSignWords', class: 'field', type: 'text', maxlength: String(MAX), value: p.sign && p.sign.text ? p.sign.text : '', placeholder: defaultWords(p),
        spellcheck: 'false', autocomplete: 'off', 'aria-label': 'Words on the sign', title: "Letters, numbers and . , ! ? ' - & : +",
        oninput: e => set(p, { text: e.target.value }) });
      box.replaceChildren(scene,
        Explain.line('sign', ...byHand('Drag the sign on its building to move it, or use the arrow keys.', 'Drag the sign on its building to move it.')),
        h('label', { class: 'sg-row' }, h('span', { class: 'sg-label' }, 'Words'), words),
        choice('pvSignSide', 'Side', [['left', 'Left'], ['right', 'Right']], o.side0, v => { set(p, { side: v }); draw(); }),
        choice('pvSignMount', 'Sits', [['wall', 'Wall'], ['hanging', 'Sticking out'], ['roof', 'Roof'], ['posts', 'Posts']], o.mount, v => { set(p, { mount: v }); draw(); }),
        choice('pvSignSize', 'Size', [['small', 'Small'], ['big', 'Big']], o.size, v => { set(p, { size: v }); draw(); }),
        h('button', { id: 'pvSignBack', class: 'btn btn-small sg-back', type: 'button', hidden: !o.placed, onclick: () => { set(p, { at: null }); draw(); scene.focus(); } }, 'Put it back'));
      Explain.mark(box, 'sign', 'the sign');
      const back = keep && (keep.group ? box.querySelector(`#${keep.group} [data-v="${keep.v}"]`) : box.querySelector('#' + keep.id));
      if (back) back.focus({ preventScroll: true });
    }
    draw();
    return sec;
  }
  /* The building's own block of the city, live and close, round its sign, where the sign moves: dragged, or a building
     pixel at a time with the arrow keys (Shift for four map pixels). Let go near its edge, it turns round the sign. */
  const SCENE_W = 360, SCENE_H = 280;
  function sceneFor(p, moved) {
    const at = () => { const o = of(p); return [o.at[0], o.at[1] - 12]; };
    let cv = MapView.signScene(p, SCENE_W, SCENE_H, at()), center = at();
    const wrap = h('div', { id: 'pvSignScene', class: 'sg-scene', tabindex: '0', role: 'group', 'aria-label': "The sign's spot. Arrow keys move it", title: 'Drag the sign to move it' }, cv);
    let drag = null;
    const world = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * (SCENE_W / 4), (e.clientY - r.top) / r.height * (SCENE_H / 4)]; };
    const follow = () => {                                     // the sign near the scene's edge: the scene turns round it
      const a = at();
      if (Math.abs(a[0] - center[0]) < SCENE_W / 8 - 12 && Math.abs(a[1] - center[1]) < SCENE_H / 8 - 12) return;
      center = a; const next = MapView.signScene(p, SCENE_W, SCENE_H, a); cv.replaceWith(next); cv = next;
    };
    wrap.addEventListener('pointerdown', e => {
      if (e.button) return;
      e.preventDefault(); wrap.focus({ preventScroll: true });
      drag = { at: world(e), id: e.pointerId };
      try { wrap.setPointerCapture(e.pointerId); } catch (err) { /* the pointer is gone */ }
      wrap.classList.add('dragging');
    });
    wrap.addEventListener('pointermove', e => {
      if (!drag || e.pointerId !== drag.id) return;
      const [x, y] = world(e), dx = Math.round((x - drag.at[0]) * 2) / 2, dy = Math.round((y - drag.at[1]) * 2) / 2;
      if (!dx && !dy) return;
      drag.at = [drag.at[0] + dx, drag.at[1] + dy];
      move(p, dx, dy); moved();
    });
    const end = e => { if (!drag || e.pointerId !== drag.id) return; drag = null; wrap.classList.remove('dragging'); follow(); };
    wrap.addEventListener('pointerup', end); wrap.addEventListener('pointercancel', end);
    wrap.addEventListener('keydown', e => {
      const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
      if (!d) return;
      e.preventDefault(); e.stopPropagation();
      const k = e.shiftKey ? 4 : 0.5;
      move(p, d[0] * k, d[1] * k); moved(); follow();
    });
    return wrap;
  }

  return { of, on, render, read, clean, defaultWords, palette, frameAt, nextIn, set, move, panel, MAX, MOUNTS, SIDES, SIZES, _flat: flatSign };
})();
