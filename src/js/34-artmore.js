/* The rest of the city in the buildings' style (0.3.28, his task "Bring the rest of the city into the buildings' art
   style", from Rest of the City Art, Round 1): what 33-artstyle.js left in the old style, drawn with the new art
   style and the old kept for Old, in Settings, Look, Art style. Every sprite is drawn at the buildings' pixel size,
   half a map pixel, lit from the top left, with a soft outline, as the people, cars, drones and ghosts are.
   - The party particles (the Building panel's tiles show them too) and the party lights
   - The map's bubbles, their numbers and icons, and the rings round a picked or pointed building
   - The headlight beams at night, and the shadows under people, drones, ghosts and the garbage truck
   - Claude's drones on a task's T3 mark: the Visor, Claude's crew on the map
   - The interface's icons, colored ("Colored", I1)
   - The four parks and the generic buildings drawn anew: ART_NEW, from src/buildings/*-new.gif, swapped in for the
     style (`swapArt`) */
const ArtMore = (() => {
  const more = () => ArtStyle.isNew();
  const INK = '#2B2542';
  const mixC = (a, b, k) => mix(a, b, k).toUpperCase();
  const lite = (c, k) => mixC(c, '#FFFFFF', k), shade = (c, k) => mixC(c, INK, k);
  const T = h => ArtStyle.tone(h);
  const cache = new Map();
  const memo = (k, f) => { if (!cache.has(k)) { if (cache.size > 3000) cache.clear(); cache.set(k, f()); } return cache.get(k); };
  const h2 = v => Math.round(v * 2) / 2;

  /* ---------- lit masks: rows of letters, each a material shaded by which way its pixel faces ----------
     A pixel whose top or left neighbour is not its own material faces the light (its ramp's light, or its highlight
     toward the top left of the shape); one whose bottom or right neighbour is not faces away (its shade). Fixed
     letters keep their color. Then the soft outline, as the people's. */
  const RAMP = {
    gold: ['#FFF8DC', '#FFE38A', '#F2C75C', '#C99A3A'], cyan: ['#D8FBFF', '#8AF0F8', '#3FE0F0', '#1FA2BE'],
    green: ['#D6F5E2', '#A9E2BE', '#74C997', '#4C9C70'], yel: ['#FFFFFF', '#FFF4C8', '#FFE38A', '#E8B640'],
    pink: ['#FFE3EE', '#F4A3C3', '#EE4C93', '#B8306C'], teal: ['#E0FAF7', '#C4F0EB', '#7FD6CE', '#3FA79E'],
    blue: ['#E3F0FC', '#9CC7F3', '#6FA5DE', '#4A7CB8'], lav: ['#F3EFFE', '#E0D8FB', '#B7A5F0', '#8E7BD0'],
    coral: ['#FFE0D2', '#FFB797', '#F29A74', '#C9705A'], white: ['#FFFFFF', '#FFFFFF', '#F4F1F8', '#C9C2DC'],
    leaf: ['#C9F0D8', '#A9E2BE', '#58AF80', '#3E8A62'],
  };
  function litPaint(rows, mat, fixed = {}) {
    const H = rows.length, W = Math.max(...rows.map(r => r.length));
    const at = (x, y) => (y >= 0 && y < H && x >= 0 && x < W ? rows[y][x] || '.' : '.');
    const box = {};                                                 // each material's middle, for which side is lit
    rows.forEach((r, y) => [...r].forEach((ch, x) => { if (ch === '.') return; const b = box[ch] || (box[ch] = { x0: x, x1: x, y0: y, y1: y }); b.x0 = Math.min(b.x0, x); b.x1 = Math.max(b.x1, x); b.y0 = Math.min(b.y0, y); b.y1 = Math.max(b.y1, y); }));
    const [c, g] = mkCanvas(W + 2, H + 2);
    rows.forEach((r, y) => [...r].forEach((ch, x) => {
      if (ch === '.') return;
      let col = fixed[ch];
      if (!col) {
        const ramp = RAMP[mat[ch]]; if (!ramp) return;
        const b = box[ch], s = ((b.x0 + b.x1) / 2 - x) / (b.x1 - b.x0 + 1) + ((b.y0 + b.y1) / 2 - y) / (b.y1 - b.y0 + 1);
        const ul = at(x - 1, y) !== ch || at(x, y - 1) !== ch, dr = at(x + 1, y) !== ch || at(x, y + 1) !== ch;
        const k = ul && !dr ? (s > -0.15 ? 0 : 1) : dr && !ul ? 3 : ul && dr ? (s > 0 ? 1 : 3) : (s > 0.12 ? 1 : 2);
        col = ramp[k];
      }
      g.fillStyle = col; g.fillRect(x + 1, y + 1, 1, 1);
    }));
    return softOutline(c, INK);
  }
  function softOutline(c, ink) {
    const g = c.getContext('2d'), w = c.width, h = c.height, d = g.getImageData(0, 0, w, h).data, out = g.createImageData(w, h);
    out.data.set(d);
    const [ir, ig, ib] = hexToRgb(ink);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const k = (y * w + x) * 4;
      if (d[k + 3]) continue;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= w || Y >= h) continue;
        const q = (Y * w + X) * 4; if (d[q + 3] < 200) continue;
        out.data[k] = d[q] + (ir - d[q]) * 0.55; out.data[k + 1] = d[q + 1] + (ig - d[q + 1]) * 0.55; out.data[k + 2] = d[q + 2] + (ib - d[q + 2]) * 0.55; out.data[k + 3] = 255;
        break;
      }
    }
    g.putImageData(out, 0, 0);
    return c;
  }
  const centered = c => ArtStyle.anchor(c, c.width / 2, c.height / 2, 2);

  /* ---------- the party particles: today's kinds, finer, lit, with the soft outline ---------- */
  const STAR = ['.....#.....', '....###....', '....#W#....', '###########', '.#########.', '..#######..', '..#######..', '.####.####.', '.###...###.', '.##.....##.'];
  const ZERO = ['.####.', '##..##', '##..##', '##.###', '##.###', '###.##', '###.##', '##..##', '##..##', '.####.'];
  const ONE = ['..##..', '.###..', '####..', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..', '######'];
  const DOLLAR = ['...##...', '.######.', '##.##.##', '##.##...', '.#####..', '...#####', '...##.##', '##.##.##', '.######.', '...##...'];
  const BOLT = ['.....###', '....###.', '...###..', '..###...', '.#######', '#######.', '...###..', '..###...', '.###....', '.##.....', '.#......'];
  const SPARK = ['.....#.....', '.....#.....', '.....#.....', '....###....', '...##W##...', '####WWW####', '...##W##...', '....###....', '.....#.....', '.....#.....', '.....#.....'];
  const HEART = ['.##...##.', '#W##.####', '#########', '#########', '.#######.', '..#####..', '...###...', '....#....'];
  const LEAF = ['.......###', '.....####v', '....####v#', '...###v##.', '..##v###..', '.##v###...', '.#v###....', '.v###.....', 'v.........'];
  const BUTTON = ['..###..', '.#W###.', '#W#####', '#######', '#######', '.#####.', '..###..'];
  const DPAD = ['..###..', '..###..', '#######', '###W###', '#######', '..###..', '..###..'];
  const BUBBLE = ['.##########.', '############', '############', '##v##v##v###', '############', '.##########.', '..##........', '.#..........'];
  const COIN = [['..#####..', '.#######.', '##WW#####', '##W##c###', '#####c###', '#####c###', '#####c###', '.#######.', '..#####..'],
    ['.###.', '#W###', '#W###', '##c##', '##c##', '##c##', '##c##', '#####', '.###.'], ['##', '##', '##', '##', '##', '##', '##', '##', '##']];
  const BITS = [['#####', '#####', '#####'], ['..#..', '.###.', '#####', '.###.', '..#..'], ['##', '##', '##', '##', '##']];
  const CONF = ['pink', 'cyan', 'gold', 'blue', 'green', 'lav', 'coral'];
  const W1 = { W: '#FFFFFF' };
  const DEFS = {
    stars: { light: '#FFE38A', frames: [() => litPaint(STAR, { '#': 'gold' }, W1)] },
    binary: { light: '#8AF0F8', frames: [() => litPaint(ZERO, { '#': 'cyan' }), () => litPaint(ONE, { '#': 'cyan' })] },
    'gold-binary': { light: '#FFE38A', frames: [() => litPaint(ZERO, { '#': 'gold' }), () => litPaint(ONE, { '#': 'gold' })] },
    dollars: { light: '#A9E2BE', frames: [() => litPaint(DOLLAR, { '#': 'green' })] },
    lightning: { light: '#FFF4C8', frames: [() => litPaint(BOLT, { '#': 'yel' })] },
    sparkles: { light: '#FFE38A', frames: [() => litPaint(SPARK, { '#': 'gold' }, W1)] },
    hearts: { light: '#F4A3C3', frames: [() => litPaint(HEART, { '#': 'pink' }, W1)] },
    leaves: { light: '#A9E2BE', frames: [() => litPaint(LEAF, { '#': 'leaf' }, { v: '#3E8A62' })] },
    buttons: { light: '#E0D8FB', frames: ['pink', 'teal', 'gold', 'blue'].map(m => () => litPaint(BUTTON, { '#': m }, W1)).concat([() => litPaint(DPAD, { '#': 'lav' }, { W: '#8E7BD0' })]) },
    bubbles: { light: '#FFFFFF', frames: [() => litPaint(BUBBLE, { '#': 'white' }, { v: '#8E7BD0' })] },
    coins: { light: '#FFE38A', turns: true, frames: COIN.map(r => () => litPaint(r, { '#': 'gold' }, { W: '#FFFFFF', c: '#C99A3A' })) },
    confetti: { turns: true, colors: CONF, frames: BITS.flatMap(r => CONF.map(m => () => litPaint(r, { '#': m }))) },
  };
  const defOf = id => DEFS[id] || DEFS.stars;
  function sprite(id, n) {
    return memo('p:' + id + ':' + n, () => { const d = defOf(id); return centered(d.frames[n % d.frames.length]()); });
  }
  const nFrames = id => defOf(id).frames.length;
  /* the frame a particle shows: coins turn (full, half, edge, half), confetti tumbles the same way in its own color */
  function frameOf(id, q, now) {
    const d = defOf(id), step = [0, 1, 2, 1][Math.floor(now / (id === 'confetti' ? 110 : 125) + q.ph * 4) % 4];
    if (id === 'confetti') return step * CONF.length + q.f % CONF.length;
    if (d.turns) return step;
    return q.f % d.frames.length;
  }
  const lightOf = (id, q) => id === 'confetti' ? RAMP[CONF[q.f % CONF.length]][1] : defOf(id).light;
  /* a twinkle: a four point star, its arms shrinking as it goes out */
  function twinkle(g, x, y, col, k) {
    const n = k < 0.5 ? 2 : k < 0.8 ? 1 : 0;
    g.fillStyle = '#FFFFFF'; g.fillRect(x, y, 0.5, 0.5);
    g.fillStyle = col;
    for (let s = 1; s <= n; s++) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) g.fillRect(x + dx * s / 2, y + dy * s / 2, 0.5, 0.5);
  }
  /* One burst, as Celebrate's: the same flight, every position on the buildings' pixels. */
  function drawBurst(g, id, b, ox, oy, now, scale, BURST_MS) {
    const ease = u => 1 - Math.pow(1 - u, 3);
    for (const q of b.parts) {
      const u = (now - b.t0 - q.delay) / BURST_MS;
      if (u <= 0 || u >= 1) continue;
      const e = ease(u), x = h2(ox + q.dx * e * scale), y = h2(oy + (q.dy + 14 * u) * e * scale);
      if (u > 0.8) { twinkle(g, x, y, lightOf(id, q), (u - 0.8) / 0.2); continue; }
      ArtStyle.put(g, sprite(id, frameOf(id, q, now)), x, y);
    }
  }

  /* ---------- the party lights: poles with a cap and a foot, a fine wire, bulbs with a glint that glow at night ---------- */
  const BULBS = ['#EE4C93', '#FFE38A', '#3FE0F0', '#B7A5F0', '#74C997'];
  function drawString(g, xa, ya, xb, yb, now, n, POLE, SAG) {
    const p = (x, y, col, w = 0.5, hh = 0.5) => { g.fillStyle = col; g.fillRect(x, y, w, hh); };
    const night = Light.t;
    for (const [x0, y0] of [[xa, ya], [xb, yb]]) {
      const x = Math.round(x0), y = Math.round(y0);
      p(x - 0.5, y - 0.5, T('#433A5E'), 2, 0.5);                       // its foot
      p(x, y - POLE, T('#B5AEC6'), 0.5, POLE - 0.5); p(x + 0.5, y - POLE, T('#6B6388'), 0.5, POLE - 0.5);   // lit on the left
      p(x - 0.5, y - POLE - 0.5, T('#E0D8FB'), 1, 0.5); p(x + 0.5, y - POLE - 0.5, T('#9C93B8'), 0.5, 0.5);   // its cap
      p(x, y - POLE - 1, T('#FFFFFF'));
    }
    const steps = Math.max(4, Math.round(Math.max(Math.abs(xb - xa), Math.abs(yb - ya)) * 2));
    const beat = Math.floor(now / 450), wire = T('#5A5073');
    const at = s => [h2(Math.round(xa) + 0.5 + (Math.round(xb) - Math.round(xa)) * s), h2(ya + (yb - ya) * s - POLE - SAG * 4 * s * (1 - s))];
    for (let k = 0; k <= steps; k++) { const [x, y] = at(k / steps); p(x, y, wire); }
    for (let k = 1; 2 * k < steps / 2; k++) {                          // a bulb every map pixel and a half or so, under the wire
      const s = (4 * k) / steps; if (s >= 0.98) break;
      const [x, y] = at(s), col = BULBS[(k - 1 + beat + n) % BULBS.length];
      p(x, y + 0.5, T('#433A5E'));                                        // its socket
      if (night > 0.3) { g.globalAlpha = 0.32 * Math.min(1, (night - 0.3) / 0.4); p(x - 1, y + 1, col, 2.5, 1.5); p(x - 0.5, y + 0.5, col, 1.5, 2.5); g.globalAlpha = 1; }
      p(x - 0.5, y + 1, lite(col, 0.55)); p(x, y + 1, col); p(x - 0.5, y + 1.5, col); p(x, y + 1.5, shade(col, 0.22));
    }
  }

  /* ---------- the map's bubbles: rounder, lit, a finer number with its shadow ---------- */
  const DIG = {
    '0': ['.####.', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '.####.'],
    '1': ['..##..', '.###..', '####..', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..', '######'],
    '2': ['.####.', '##..##', '....##', '....##', '...##.', '..##..', '.##...', '##....', '##....', '######'],
    '3': ['.####.', '##..##', '....##', '....##', '..###.', '....##', '....##', '....##', '##..##', '.####.'],
    '4': ['...###', '..####', '.##.##', '##..##', '##..##', '######', '....##', '....##', '....##', '....##'],
    '5': ['######', '##....', '##....', '#####.', '....##', '....##', '....##', '....##', '##..##', '.####.'],
    '6': ['.####.', '##..##', '##....', '##....', '#####.', '##..##', '##..##', '##..##', '##..##', '.####.'],
    '7': ['######', '....##', '....##', '...##.', '...##.', '..##..', '..##..', '..##..', '..##..', '..##..'],
    '8': ['.####.', '##..##', '##..##', '##..##', '.####.', '##..##', '##..##', '##..##', '##..##', '.####.'],
    '9': ['.####.', '##..##', '##..##', '##..##', '.#####', '....##', '....##', '##..##', '##..##', '.####.'],
    '!': ['##', '##', '##', '##', '##', '##', '##', '..', '##', '##'],
    '?': ['.####.', '##..##', '....##', '....##', '...##.', '..##..', '..##..', '......', '..##..', '..##..'],
    '%': ['##..##', '##..##', '...##.', '...##.', '..##..', '..##..', '.##...', '.##...', '##..##', '##..##'],   // a building's part of Claude's week (1.0.18)
    '<': ['....##', '...##.', '..##..', '.##...', '##....', '##....', '.##...', '..##..', '...##.', '....##'],
  };
  /* Today's bubble icons at twice the detail (Scale2x keeps their diagonals smooth). */
  function scale2x(rows) {
    const H = rows.length, W = rows[0].length, at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? '0' : rows[y][x]);
    const out = Array.from({ length: H * 2 }, () => Array(W * 2).fill('0'));
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const P = at(x, y), A = at(x, y - 1), B = at(x + 1, y), C = at(x - 1, y), D = at(x, y + 1);
      out[2 * y][2 * x] = C === A && C !== D && A !== B ? A : P;
      out[2 * y][2 * x + 1] = A === B && A !== C && B !== D ? B : P;
      out[2 * y + 1][2 * x] = D === C && D !== B && C !== A ? C : P;
      out[2 * y + 1][2 * x + 1] = B === D && B !== A && D !== C ? D : P;
    }
    return out.map(r => r.join(''));
  }
  const fineIcon = rows => memo('bi:' + rows.join('/'), () => scale2x(rows));
  /* b: the bubble as the map lays it out, in map pixels (x, y, w, h, text, icon, color); c: its colors. Drawn at its
     size in building pixels, its tail too, kept until its look changes. */
  function bubbleCanvas(b, c) {
    const W = b.w * 2, H = b.h * 2, key = ['b', b.color, b.text, b.icon ? b.icon.join('') : '', W].join('|');
    return memo(key, () => {
      const [cv, g] = mkCanvas(W, H + 6);
      const rows = [];                                                 // the shape: a rounded box, its corners cut by two
      for (let y = 0; y < H; y++) { const cut = y === 0 || y === H - 1 ? 2 : y === 1 || y === H - 2 ? 1 : 0; rows.push([cut, W - cut]); }
      const tx = Math.floor(W / 2);
      const p = (x, y, col, w = 1, hh = 1) => { g.fillStyle = col; g.fillRect(x, y, w, hh); };
      rows.forEach(([a, z], y) => p(a, y, c.edge, z - a, 1));          // the outline
      [[-4, 4, 0], [-3, 3, 1], [-2, 2, 2], [-1, 1, 3]].forEach(([a, z, k]) => p(tx + a, H - 1 + k, c.edge, z - a, 1));   // the tail
      const fill = c.fill, lo = mixC(c.fill, c.edge, 0.22);
      rows.forEach(([a, z], y) => { if (y === 0 || y === H - 1) return; const a1 = a + (y === 1 || y === H - 2 ? 1 : 1), z1 = z - 1; p(a1, y, y >= H - 4 ? lo : fill, z1 - a1, 1); });
      [[-3, 3, 0], [-2, 2, 1], [-1, 1, 2]].forEach(([a, z, k]) => p(tx + a, H - 1 + k, k === 0 ? lo : lo, z - a, 1));
      p(3, 1, c.hi, W - 7, 1); p(2, 2, c.hi, 1, 1); p(1, 3, c.hi, 1, Math.max(1, H - 8));   // light on its top and left
      p(W - 2, 3, mixC(c.fill, c.edge, 0.12), 1, H - 7);
      /* the number and the icon, centred, each with a shadow a pixel down and right */
      const glyphs = [...(b.text || '')].map(ch => DIG[ch]).filter(Boolean);
      const icon = b.icon ? fineIcon(b.icon) : null, iw = icon ? icon[0].length : 0;
      const tw = glyphs.reduce((s, gl) => s + gl[0].length, 0) + Math.max(0, glyphs.length - 1) * 2;
      const total = iw + (iw && tw ? 2 : 0) + tw;
      let x = Math.floor((W - total) / 2);
      const sh = mixC(c.fill, c.edge, 0.45);
      const stamp = (rr, x0, y0, on) => { for (const [dx, dy, col] of [[1, 1, sh], [0, 0, c.ink]]) rr.forEach((r, y) => [...r].forEach((ch, q) => { if (ch === on) p(x0 + q + dx, y0 + y + dy, col); })); };
      if (icon) { stamp(icon, x, Math.floor((H - icon.length) / 2) - 1, '1'); x += iw + 2; }
      for (const gl of glyphs) { stamp(gl, x, Math.floor((H - 10) / 2) - 1, '#'); x += gl[0].length + 2; }
      return cv;
    });
  }
  function drawBubble(ctx, b, c) {
    const cv = bubbleCanvas(b, c);
    ctx.drawImage(cv, b.x, b.y, cv.width / 2, cv.height / 2);
  }

  /* ---------- the rings: a lit pink rim with a glow inside it for a picked building, a fine white line for a pointed one ---------- */
  function ringCanvas(hw, hh, kind) {
    const W2 = hw * 2, H2 = hh * 2, pad = 4, cw = W2 * 2 + pad * 2, ch = H2 * 2 + pad * 2, cx = cw / 2, cy = ch / 2;
    const [c, g] = mkCanvas(cw, ch);
    const depth = (x, y) => {                                         // how many rows in from the diamond's edge a pixel lies, 0 outside
      const e = Math.abs(x + 0.5 - cx) / W2 + Math.abs(y + 0.5 - cy) / H2;
      if (e > 1) return 0;
      return Math.floor((1 - e) * H2) + 1;
    };
    for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) {
      const d = depth(x, y); if (!d) continue;
      const nw = x < cx && y < cy, se = x >= cx && y >= cy;
      let col = null, a = 1;
      if (kind === 'sel') {
        if (d === 1) col = nw ? '#FFFFFF' : se ? '#FFB8D4' : '#FFD9E8';
        else if (d <= 3) col = nw ? '#FF6FA8' : se ? '#C93A7A' : '#EE4C93';
        else if (d === 4) col = nw ? '#B8306C' : '#EE4C93', a = nw ? 1 : 0.7;
        else if (d <= 6) col = '#EE4C93', a = 0.26;
        else if (d <= 9) col = '#EE4C93', a = 0.14;
        else if (d <= 12 && (x + y) % 2 === 0) col = '#EE4C93', a = 0.1;
      } else if (kind === 'hover') {
        if (d === 1) col = nw ? '#FFFFFF' : '#E0D8FB', a = nw ? 1 : 0.85;
        else if (d === 2) col = '#FFFFFF', a = 0.3;
        else if (d <= 4 && (x + y) % 2 === 0) col = '#FFFFFF', a = 0.14;
      }
      if (!col) continue;
      g.globalAlpha = a; g.fillStyle = col; g.fillRect(x, y, 1, 1);
    }
    g.globalAlpha = 1;
    return { canvas: c, cx: cx / 2, cy: cy / 2, half: true };
  }
  const rings = () => memo('rings', () => ({ sel: ringCanvas(70, 35, 'sel'), hover: ringCanvas(70, 35, 'hover') }));

  /* ---------- the headlight beam: bands of light on the road, brightest near the car, dithered at its far end ---------- */
  function beam(rel, k) {
    const key = 'beam:' + rel.map(p => p.map(v => v.toFixed(2)).join(',')).join(';') + ':' + Math.round(k * 8);
    return memo(key, () => {
      const [p0, pl, pr] = rel, xs = [p0[0], pl[0], pr[0]], ys = [p0[1], pl[1], pr[1]];
      const x0 = Math.floor(Math.min(...xs)) - 1, y0 = Math.floor(Math.min(...ys)) - 1, x1 = Math.ceil(Math.max(...xs)) + 1, y1 = Math.ceil(Math.max(...ys)) + 1;
      const [c, g] = mkCanvas((x1 - x0) * 2, (y1 - y0) * 2);
      const mid = [(pl[0] + pr[0]) / 2, (pl[1] + pr[1]) / 2], ax = mid[0] - p0[0], ay = mid[1] - p0[1], len2 = ax * ax + ay * ay;
      const inTri = (x, y) => { const s = (a, b, p) => (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]); const P = [x, y], d1 = s(p0, pl, P), d2 = s(pl, pr, P), d3 = s(pr, p0, P); return !((d1 < 0 || d2 < 0 || d3 < 0) && (d1 > 0 || d2 > 0 || d3 > 0)); };
      for (let Y = 0; Y < c.height; Y++) for (let X = 0; X < c.width; X++) {
        const x = x0 + (X + 0.5) / 2, y = y0 + (Y + 0.5) / 2;
        if (!inTri(x, y)) continue;
        const t = ((x - p0[0]) * ax + (y - p0[1]) * ay) / len2;
        const a = t < 0.4 ? 0.36 : t < 0.75 ? 0.24 : (X + Y) % 2 === 0 ? 0.16 : 0;
        if (!a) continue;
        g.fillStyle = `rgba(255, 236, 170, ${a * k})`; g.fillRect(X, Y, 1, 1);
      }
      c.off = [x0, y0];
      return c;
    });
  }
  function drawBeam(g, x, y, rel, k) {
    const c = beam(rel, k);
    g.drawImage(c, h2(x) + c.off[0], h2(y) + c.off[1], c.width / 2, c.height / 2);
  }

  /* ---------- shadows: a shade of the ground they stand on, on the buildings' pixels, cast a little to the right ----------
     Until 1.2.0 each was a multiply of the ground in the city's lavender. A multiply makes the graphics card read back
     what is under it, once for every shadow, about 200 of them a frame: two fifths of what the city took with the
     street on (Traffic Too Heavy, Round 1, A1, "Plain see-through shadows"). Now each is one small picture, a
     see-through tint, kept per width and light: the tint is what that multiply does to the sidewalk, so on the
     sidewalk it is the same color in any light, and near it on the road and the grass. The garbage truck's and the
     airship's, one or two a frame, keep the multiply. Settings, Look, Shadows turns every one of them off. */
  const SHADE = '#A79DC8', SHADE_SOFT = '#CFC8E3', SHADE_HIGH = '#BCB4D8';
  const SHADOW_KEY = 'nullovation-city:shadows';
  let shadowsOn = (() => { try { return localStorage.getItem(SHADOW_KEY) !== '0'; } catch (e) { return true; } })();
  const shadows = () => shadowsOn;
  function setShadows(v) {
    shadowsOn = !!v;
    try { localStorage.setItem(SHADOW_KEY, shadowsOn ? '1' : '0'); } catch (e) { /* this visit only */ }
    MapView.invalidate(); MapView.kick();
  }
  /* A shade as a tint: the color and how see-through, that laid plainly over the sidewalk gives what a multiply by the
     shade gives there. */
  function tint(shade) {
    const c = hexToRgb(shade), ground = hexToRgb(worldColor('walk')), a = 1 - Math.min(...c) / 255;
    return `rgba(${c.map((v, k) => Math.round(ground[k] * (v / 255 - (1 - a)) / a)).join(', ')}, ${a.toFixed(3)})`;
  }
  /* A shadow's picture, two pixels to a map pixel: rows of [x, width, shade] runs, each row half a map pixel deep. */
  function strip(key, w, rows) {
    return memo('shade:' + key + ':' + ArtStyle.lightKey(), () => {
      const [c, g] = mkCanvas(w * 2, rows.length);
      rows.forEach((row, y) => { for (const [x, n, shade] of row) { g.fillStyle = tint(shade); g.fillRect(x * 2, y, n * 2, 1); } });
      return c;
    });
  }
  const lay = (g, c, x, y) => g.drawImage(c, x, y, c.width / 2, c.height / 2);
  function shadow(g, x, y, w) {
    if (!shadowsOn) return;
    const c = strip('p' + w, w + 2, [[[0, 0.5, SHADE_SOFT], [0.5, w + 1, SHADE], [w + 1.5, 0.5, SHADE_SOFT]], [[0.5, 0.5, SHADE_SOFT], [1, w, SHADE], [w + 1, 0.5, SHADE_SOFT]]]);
    lay(g, c, h2(x) + 0.5 - w / 2 - 1, h2(y));
  }
  /* the garbage truck's, under its hover: one a frame, so it keeps the multiply */
  function truckShadow(g, x, y) {
    if (!shadowsOn) return;
    const X = h2(x) + 0.5, Y = h2(y);
    g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = SHADE;
    for (let r = 0; r < 3; r++) { const w = 13 * (1 - r * 0.18); g.fillRect(X - w / 2, Y - 1 + r * 0.5, w, 0.5); }
    g.restore();
  }
  /* a drone's, smaller and fainter the higher it flies */
  function droneShadow(g, x, y, alt) {
    if (!shadowsOn) return;
    const w = alt < 36 ? 5 : alt < 66 ? 4 : 3, core = alt < 50 ? SHADE : SHADE_HIGH;
    const c = strip('d' + w + core, w + 1, [[[0, 0.5, SHADE_SOFT], [0.5, w, core], [w + 0.5, 0.5, SHADE_SOFT]], [[1, w - 1, core]]]);
    lay(g, c, h2(x) + 0.5 - w / 2 - 0.5, h2(y));
  }
  /* a ghost's: a shade by day that shrinks as it floats up; at night a pool of its own glow on the ground */
  function ghostShadow(g, x, y, fl, color, night, al) {
    const w = fl > 2 ? 3 : 4, X = h2(x) + 0.5, Y = h2(y);
    g.save();
    if (shadowsOn && night < 1) { g.globalAlpha = al * (1 - night); lay(g, strip('g' + w, w, [[[0, w, SHADE]], [[0.5, w - 1, SHADE]]]), X - w / 2, Y); }
    if (night > 0) {
      const edge = color === 'red' ? '#FF3D7F' : '#FFC81E';
      g.globalCompositeOperation = 'lighter'; g.fillStyle = edge;
      g.globalAlpha = al * night * 0.34; g.fillRect(X - w / 2 - 0.5, Y, w + 1, 1);
      g.globalAlpha = al * night * 0.16; g.fillRect(X - w / 2 - 1.5, Y, w + 3, 1); g.fillRect(X - w / 2, Y - 0.5, w, 2);
    }
    g.restore();
  }

  /* ---------- Claude's drones on a task's T3 mark: the Visor, as Claude's crew fly on the map ---------- */
  function visorStrips() {
    return memo('visor', () => {
      const strip = (lean, o) => {
        const fr = [0, 1, 2, 3].map(f => ArtStyle.drone('visor', 'claude', null, f, 0, lean, false, h => h, o));
        const w = Math.max(...fr.map(c => c.width)), hh = Math.max(...fr.map(c => c.height));
        const [c, g] = mkCanvas(w * 4, hh);
        fr.forEach((f, k) => g.drawImage(f, k * w + Math.floor((w - f.width) / 2), 0));
        return { url: c.toDataURL(), w, h: hh };
      };
      const out = { ask: strip(0, { mood: 'ask' }) };                // parked by a task that waits on you, its eyes gold
      for (const lean of [-1, 0, 1]) out[lean] = strip(lean, {});
      return out;
    });
  }
  function visorCss() {
    if (document.getElementById('t3VisorCss')) return;
    const s = visorStrips(), w = s[0].w, hh = s[0].h, a = s.ask;
    const st = document.createElement('style'); st.id = 't3VisorCss';
    st.textContent = `.t3-drone.vis { left: ${-w / 2}px; top: ${-Math.round(hh / 2)}px; width: ${w}px; height: ${hh}px; background: url(${s[0].url}) 0 0 / ${w * 4}px ${hh}px no-repeat; image-rendering: pixelated; animation: t3-vis-rot .28s steps(4, end) infinite; }
.t3-drone.vis[data-lean="-1"] { background-image: url(${s[-1].url}); }
.t3-drone.vis[data-lean="1"] { background-image: url(${s[1].url}); }
.t3-drone.vis > span { display: none; }
@keyframes t3-vis-rot { from { background-position-x: 0; } to { background-position-x: -${w * 4}px; } }
.t3-open .t3-park .t3-drone.vis { width: ${a.w}px; height: ${a.h}px; background: url(${a.url}) 0 0 / ${a.w * 4}px ${a.h}px no-repeat; animation-name: t3-vis-ask; }
@keyframes t3-vis-ask { from { background-position-x: 0; } to { background-position-x: -${a.w * 4}px; } }`;
    document.head.appendChild(st);
  }

  /* ---------- the interface's icons: colored, lit from the top left, outlined, on today's grids ----------
     Every icon keeps its shape. Its strokes become its outline, a deep shade of its color; what they enclose and its
     accent are filled with its colors, lit on the side facing the top left and shaded on the other. Icons that are
     only a sign (an arrow, a plus, a cross) keep the text's color, lit and shaded the same way. */
  const ICON_MAT = {
    sun: ['gold', 'gold'], moon: ['lav', 'lav'], dusk: ['coral', 'gold'], doc: ['white', 'lav'], task: ['white', 'green'], code: ['teal', 'teal'],
    chat: ['white', 'lav'], cowork: ['coral', 'lav'], terminal: ['lav', 'green'], folder: ['gold', 'gold'], web: ['blue', 'blue'],
    claude: ['coral', 'coral'], github: ['lav', 'lav'], door: ['coral', 'gold'], cup: ['white', 'coral'], flag: ['pink', 'pink'], camera: ['lav', 'cyan'], recap: ['white', 'gold'],
    car: ['pink', 'cyan'], alert: ['pink', 'pink'], pencil: ['gold', 'gold'], clock: ['lav', 'coral'], copy: ['white', 'lav'], leader: ['lav', 'lav'],
    gear: ['white', 'lav'], disk: ['blue', 'blue'], pin: ['pink', 'pink'], star: ['gold', 'gold'], chart: ['teal', 'teal'], trophy: ['gold', 'gold'],
    flame: ['coral', 'coral'], archive: ['coral', 'coral'], bin: ['lav', 'lav'], sticky: ['gold', 'gold'], bulb: ['gold', 'gold'], book: ['teal', 'teal'],
    blueprint: ['blue', 'blue'], walker: ['coral', 'coral'], sound: ['white', 'lav'], soundEvents: ['white', 'lav'], soundOff: ['white', 'lav'],
    tCritical: ['pink', 'pink'], tApproval: ['white', 'green'], tAnswer: ['blue', 'blue'], tWizard: ['lav', 'lav'], tHeadsup: ['gold', 'gold'],
    tAttach: ['lav', 'lav'], tNews: ['white', 'lav'], shiftCreate: ['lav', 'lav'], shiftThink: ['white', 'white'], shiftErrand: ['coral', 'coral'],
    review: ['lav', 'cyan'], download: ['teal', 'teal'], branch: ['blue', 'white'], repeat: ['teal', 'teal'], tick: ['green', 'green'],
  };
  const SOLID = new Set(['sun', 'moon', 'dusk', 'github', 'gear', 'claude', 'tCritical', 'tAnswer', 'tWizard', 'tHeadsup', 'shiftCreate', 'shiftThink', 'shiftErrand', 'walker', 'tick', 'download', 'repeat', 'branch', 'flag', 'sound', 'soundEvents', 'soundOff']);   // their strokes are the body itself
  function iconCells(name, rows, sign) {
    return memo('ic:' + name + (sign ? ':sign' : ''), () => {
      const H = rows.length, W = rows[0].length, mat = sign ? null : ICON_MAT[name];
      const at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? '.' : rows[y][x]);
      const out = [];                                                 // [x, y, kind]: o outline, f/b/a fill, body, accent (0 lit, 1, 2 shade), w white
      if (!mat) {                                                      // a sign: the text's color, lit and shaded
        rows.forEach((r, y) => [...r].forEach((ch, x) => {
          if (ch === '.') return;
          const ul = at(x - 1, y) === '.' || at(x, y - 1) === '.', dr = at(x + 1, y) === '.' || at(x, y + 1) === '.';
          out.push([x, y, ch === '#' ? (ul && !dr ? 'iL' : dr && !ul ? 'iD' : 'i') : ch === '+' ? 'acc' : 'w']);
        }));
        return { cells: out, mat: null };
      }
      /* what the strokes enclose: the empty cells the border cannot reach */
      const reach = new Set(), q = [];
      for (let x = 0; x < W; x++) for (const y of [0, H - 1]) if (at(x, y) === '.') { reach.add(x + ',' + y); q.push([x, y]); }
      for (let y = 0; y < H; y++) for (const x of [0, W - 1]) if (at(x, y) === '.' && !reach.has(x + ',' + y)) { reach.add(x + ',' + y); q.push([x, y]); }
      while (q.length) { const [x, y] = q.pop(); for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + dx, Y = y + dy, k = X + ',' + Y; if (X < 0 || Y < 0 || X >= W || Y >= H || reach.has(k) || at(X, Y) !== '.') continue; reach.add(k); q.push([X, Y]); } }
      const solid = SOLID.has(name);
      const kindAt = (x, y) => { const ch = at(x, y); if (ch === '.') return reach.has(x + ',' + y) || x < 0 || y < 0 || x >= W || y >= H ? null : 'fill'; if (ch === '#') return solid ? 'body' : 'line'; if (ch === '+') return 'acc'; return 'w'; };
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
        const k = kindAt(x, y); if (!k) continue;
        if (k === 'line') { out.push([x, y, 'o']); continue; }
        if (k === 'w') { out.push([x, y, 'w']); continue; }
        const same = (X, Y) => kindAt(X, Y) === k;
        const ul = !same(x - 1, y) || !same(x, y - 1), dr = !same(x + 1, y) || !same(x, y + 1);
        const tone = ul && !dr ? 0 : dr && !ul ? 2 : 1;
        out.push([x, y, (k === 'acc' ? 'a' : k === 'body' ? 'b' : 'f') + tone]);
      }
      return { cells: out, mat };
    });
  }
  /* An icon as iconSvg draws it, its cells' colors run together along each row. `tag` names it for a redraw; `sign`
     draws it in the text's color with its accent, for a colored button. */
  function iconSvg(name, rows, size, accent, tag = '', sign = false) {
    const { cells, mat } = iconCells(name, rows, sign), W = rows[0].length, H = rows.length;
    let fills;
    if (!mat) fills = { i: 'currentColor', iL: 'color-mix(in srgb, currentColor 62%, #FFFFFF)', iD: 'color-mix(in srgb, currentColor 72%, #2B2542)', acc: accent, w: 'var(--ic-o, #FFFFFF)' };
    else {
      const [m1, m2] = mat, A = RAMP[m1], B = RAMP[m2];
      fills = { o: shade(A[3], 0.3), w: '#FFFFFF',
        f0: A[1], f1: A[2], f2: A[3],                                   // what the strokes enclose
        b0: A[1], b1: A[2], b2: A[3],                                   // a body drawn by its strokes
        a0: B[1], a1: B[2], a2: B[3] };
    }
    let out = '';
    for (let n = 0; n < cells.length;) {
      const [x, y, k] = cells[n];
      let m = n + 1; while (m < cells.length && cells[m][1] === y && cells[m][0] === x + (m - n) && fills[cells[m][2]] === fills[k]) m++;
      out += `<rect x="${x}" y="${y}" width="${m - n}" height="1" style="fill:${fills[k]}"/>`;
      n = m;
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${size}" height="${Math.round(size * H / W)}" shape-rendering="crispEdges" aria-hidden="true" focusable="false"${tag}>${out}</svg>`;
  }

  /* ---------- switching the style: the icons drawn again in place, and the parks and generic buildings swapped ---------- */
  /* the art a generic building or a park shows: the new drawing with the new style, where there is one */
  const artUrl = (key, url) => (more() && typeof ART_NEW !== 'undefined' && ART_NEW[key]) || url;
  async function swapArt() {
    if (typeof ART_NEW === 'undefined') return;
    const old = new Map([...GENERICS.map(g => ['g:' + g.id, g.url]), ...LOTS.map(l => ['lot:' + l.id, l.url])]);
    for (const key of Object.keys(ART_NEW)) {
      try { await Art.set(key, artUrl(key, old.get(key))); } catch (e) { /* that one stays as it was */ }
    }
    for (const p of DB.projects) MapView.dropCache(p.id);
    MapView.invalidate();
  }
  function restyle() {
    for (const svg of document.querySelectorAll('svg[data-ic]')) {
      const fresh = iconSvg_(svg.dataset.ic, +svg.getAttribute('width'), svg.dataset.acc);
      if (fresh) svg.outerHTML = fresh;
    }
    swapArt();
    if (typeof FullView !== 'undefined') FullView.render();
    if (typeof AllTasks !== 'undefined') AllTasks.refresh();
    if (typeof Menu !== 'undefined') Menu.refresh();
  }
  const iconSvg_ = (name, size, accent) => (typeof window.iconSvg === 'function' ? window.iconSvg(name, size, accent) : '');
  ArtStyle.onChange(restyle);

  return { more, sprite, nFrames, drawBurst, drawString, drawBubble, rings, drawBeam, shadow, truckShadow, droneShadow, ghostShadow, shadows, setShadows, visorStrips, visorCss, iconSvg, artUrl, swapArt, litPaint, RAMP };
})();
