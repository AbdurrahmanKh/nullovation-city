/* The art style (0.3.22, "make the entire city uses the buildings art style"): what moves in the city, and its streets,
   drawn in the buildings' style, or the old style, kept to go back to ("I want to keep the option to go back to the old
   art style whenever I want"). How this computer shows the city, so it stays in this browser.

   New: every sprite is drawn at the buildings' pixel size, half a map pixel, lit from the top left, with a soft outline
   (each pixel round a shape takes a darker shade of the color it touches), and shown at half size like the buildings.
   - People, kids, dogs, cyclists and the garbage crew: today's simple shapes, finer ("A soft"), with a 4-frame walk and
     a 6-frame dance ("more frames"). Their simple, abstract look is a pillar.
   - Cars, the bus and the garbage truck: wheels, a skirt, a beltline, glass with a glint, lamps, turn signals, the bus's
     door at its stop, the truck's beacon; motion settled to half a map pixel.
   - Drones: the Flutter delivers (today's shape, rotors sweeping over four frames), the Visor is Claude's crew (a
     little robot whose eyes show how Claude is doing), the Copter flies in for an occasion (a party, Claude's update).
   - Ghosts: today's sheet with a glow round it in its color, a halo that breathes, by day and at night.
   - The streets: the city's own ground at twice the resolution, with one-pixel lines (MapView's buildWorld).
   Every sprite carries its anchor, `at` = { x, y, s }: the point that stands on the map's spot, in its own pixels, and
   its pixels per map pixel. put() draws either style's sprites the same way. (Art, in 30-pixel.js, is the buildings'
   art store.) */
const ArtStyle = (() => {
  const KEY = 'nullovation-city:art';
  const STYLES = ['new', 'old'];
  let style = (() => { try { const v = localStorage.getItem(KEY); return STYLES.includes(v) ? v : 'new'; } catch (e) { return 'new'; } })();
  const subs = [];
  const isNew = () => style === 'new';
  function setStyle(v) {
    if (!STYLES.includes(v) || v === style) return;
    style = v; cache.clear();
    try { localStorage.setItem(KEY, v); } catch (e) { /* this visit only */ }
    for (const f of subs) f();
  }
  const OPTIONS = [
    { value: 'new', label: 'New', hint: 'People, cars, drones, ghosts and the streets in the buildings’ style' },
    { value: 'old', label: 'Old', hint: 'As the city was drawn before 0.3.22' },
  ];

  /* ---------- color and drawing ---------- */
  const INK = '#2B2542';
  const mixC = (a, b, k) => mix(a, b, k).toUpperCase();
  const lite = (c, k) => mixC(c, '#FFFFFF', k), shade = (c, k) => mixC(c, INK, k);
  /* the city's night, but a yellow shirt or blond hair is not a lamp: those darken toward the night table's taupe.
     Inside inDay (the walkers on the panels, 1.0.11), the colors as drawn: a panel has no night. */
  let dayLock = 0;
  function inDay(f) { dayLock++; try { return f(); } finally { dayLock--; } }
  function tone(h) {
    if (dayLock) return h;
    const c = hexToRgb(h);
    if (isLightColor(...c)) return Light.mixHex(h, mix(h, '#4A4068', 0.62));
    const v = Light.rgb(...c); return v ? rgbToHex(v) : h;
  }
  const lk = () => dayLock ? 'day' : Math.round(Light.t * 20);
  const cache = new Map();
  const memo = (k, f) => { if (!cache.has(k)) { if (cache.size > 4000) cache.clear(); cache.set(k, f()); } return cache.get(k); };
  /* a position on the style's pixels: half a map pixel new, a whole one old */
  const snap = v => isNew() ? Math.round(v * 2) / 2 : Math.round(v);
  function put(g, img, x, y) {
    const { x: ax, y: ay, s } = img.at;
    g.drawImage(img, Math.round(x * s) / s - ax / s, Math.round(y * s) / s - ay / s, img.width / s, img.height / s);
  }
  const anchor = (c, x, y, s = 2) => { c.at = { x, y, s }; return c; };
  /* The soft outline on a canvas: each empty pixel touching the shape takes the color it touches, 55% of the way to
     `ink`; `skip(x, y)` leaves a pixel's neighbors unlined (a rotor's blur, a cord, a light). */
  function softOutline(c, ink, skip = () => false) {
    const g = c.getContext('2d'), w = c.width, h = c.height, d = g.getImageData(0, 0, w, h).data, out = g.createImageData(w, h);
    out.data.set(d);
    const [ir, ig, ib] = hexToRgb(ink);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const k = (y * w + x) * 4;
      if (d[k + 3]) continue;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= w || Y >= h || skip(X, Y)) continue;
        const q = (Y * w + X) * 4; if (d[q + 3] < 200) continue;
        out.data[k] = d[q] + (ir - d[q]) * 0.55; out.data[k + 1] = d[q + 1] + (ig - d[q + 1]) * 0.55; out.data[k + 2] = d[q + 2] + (ib - d[q + 2]) * 0.55; out.data[k + 3] = 255;
        break;
      }
    }
    g.putImageData(out, 0, 0);
    return c;
  }
  const px = (g, x, y, col, w = 1, h = 1) => { if (!col) return; g.fillStyle = col; g.fillRect(Math.round(x), Math.round(y), w, h); };

  /* ---------- people, kids, dogs, cyclists and the garbage crew ---------- */
  /* light and shade partners, from the city's palette where it has one */
  const PART = {
    '#F4A3C3': ['#FBD3E3', '#D9799F'], '#7FD6CE': ['#C4F0EB', '#3FA79E'], '#B7A5F0': ['#E0D8FB', '#8E7BD0'],
    '#FFE38A': ['#FFF4C8', '#F2C75C'], '#9CC7F3': ['#D2E6FA', '#6FA5DE'], '#F29A74': ['#FFB797', '#C9705A'],
    '#FFFFFF': ['#FFFFFF', '#D6CEE2'], '#D9799F': ['#F4A3C3', '#A8577B'], '#74C997': ['#A9E2BE', '#58AF80'],
    '#2B2542': ['#4A4068', '#1C1730'], '#7A7394': ['#908BA5', '#5A5073'], '#8E7BD0': ['#B7A5F0', '#6B5BB0'],
    '#3FA79E': ['#7FD6CE', '#2D7F78'], '#6E5446': ['#9C7C6B', '#4F3A31'], '#9C7C6B': ['#BFA08E', '#6E5446'],
    '#FFB797': ['#FFD3BE', '#E8907A'], '#433A5E': ['#5A5073', '#2B2542'], '#F4D2B8': ['#FBE6D6', '#E0AE92'], '#F2C75C': ['#FFE38A', '#C9A040'],
  };
  const litOf = c => (PART[c] || [mixC(c, '#FFFFFF', 0.3)])[0];
  const shdOf = c => (PART[c] || [0, mixC(c, INK, 0.3)])[1];
  /* Letters: H hair (h light, J shade), k skin (K shade), e eye, s shirt (l light, S shade), p pants (P shade), d shoes,
     m and M raised arms. Items come on top: C cap (c brim), a pack (A shade), f a glow, t a tote (T shade).
     Frames face right; a mirror turns them left. Front is walking toward you, back walking away. */
  const BODY = {
    head: [0, 3],
    frames: {
      0: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSS.', '.ssssSS.', '.ksssSK.', '..pppP..', '...pP...', '...pP...', '...dd...'],
      1: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSS.', '.ssssSS.', '.ksssSK.', '..pppP..', '..pP.P..', '..p...P.', '.dd...d.'],
      sit: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSS.', '.ssssSS.', '..kssK..', '..pppPP.', '..pP.pP.', '..dd.dd.'],
      talkL: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSS.', 'kssssSS.', '..sssSK.', '..pppP..', '...pP...', '...pP...', '...dd...'],
      talkR: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSS.', '.ssssSSK', '.ksssS..', '..pppP..', '...pP...', '...pP...', '...dd...'],
      up: ['m..hH..M', 's.hHHJ.S', 's.kkkK.S', '.s.kK.S.', '..lssS..', '.ssssSS.', '..sssS..', '..pppP..', '..pP.P..', '..pP.P..', '..dd.dd.'],
      /* the walk: a stride, passing a step higher, the other stride with the arms swapped, passing again */
      w0: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSS.', 'kssssSS.', '.ssssSSK', '..pppP..', '..pP.P..', '.pP...P.', '.d....d.'],
      w1: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSS.', '.ssssSS.', '.ksssSK.', '..pppP..', '...pP...', '..pP.P..', '..d..d..'],
      w2: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSS.', '.ssssSSK', 'kssssSS.', '..pppP..', '..p.pP..', '.p...pP.', '.d....d.'],
      w3: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSS.', '.ssssSS.', '.ksssSK.', '..pppP..', '...pP...', '..p..pP.', '..d..d..'],
      /* the dance, 10 wide: arms up, arms out low, one arm, a hop with arms up, arms out, the other arm */
      d0: ['.m..hH..M.', '.s.hHHJ.S.', '.s.kkkK.S.', '..s.kK.S..', '...lssS...', '..ssssSS..', '...sssS...', '...pppP...', '...pP.P...', '...pP.P...', '...dd.dd..'],
      d1: ['....hH....', '...hHHJ...', '...kkkK...', '....kK....', 'mslsssSSSM', '..ssssSS..', '...sssS...', '...pppP...', '..pP..pP..', '..dd..dd..'],
      d2: ['....hH....', '...hHHJ...', '...kkkK...', '....kK....', '..lsssSS..', '.kssssSS..', '...sssSK..', '...pppP...', '....pP....', '....pP....', '....dd....'],
      d3: ['.m..hH..M.', '.s.hHHJ.S.', '.s.kkkK.S.', '..s.kK.S..', '...lssS...', '..ssssSS..', '...sssS...', '...pppP...', '...pP.P...', '..pP...P..', '..d.....d.', '..........'],
      d4: ['....hH....', '...hHHJ...', '...kkkK...', '....kK....', 'mslsssSSSM', '..ssssSS..', '...sssS...', '...pppP...', '...pP.P...', '...pP.P...', '...dd.dd..'],
      d5: ['....hH....', '...hHHJ...', '...kkkK...', '....kK....', '..lsssSS..', '..ssssSSK.', '..ksssS...', '...pppP...', '....pP....', '....pP....', '....dd....'],
      run0: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', '.lsssSSK', 'ksssSS..', '..sssS..', '..pppP..', '.pP..pP.', 'pP....P.', 'd......d'],
      run1: ['...hH...', '..hHHJ..', '..kkkK..', '...kK...', 'klsssSS.', '..sssSSK', '..sssS..', '..pppP..', '..pP.pP.', '.pP...P.', '.d.....d'],
      kid0: ['..hH..', '.hHHJ.', '.kkkK.', '.lssS.', 'kssSSK', '.pppP.', '..pP..', '..dd..'],
      kid1: ['..hH..', '.hHHJ.', '.kkkK.', '.lssS.', 'kssSSK', '.pppP.', '.p..P.', '.d..d.'],
    },
    longHair: { front: [[2, 1, 'H'], [2, 6, 'J'], [3, 1, 'H'], [3, 2, 'H'], [3, 5, 'J'], [3, 6, 'J'], [4, 1, 'H'], [4, 6, 'J']], back: [[3, 2, 'H'], [3, 5, 'J'], [4, 2, 'H'], [4, 3, 'H'], [4, 4, 'J'], [4, 5, 'J'], [5, 3, 'H'], [5, 4, 'J']] },
    cap: [[0, 3, 'C'], [0, 4, 'C'], [1, 2, 'C'], [1, 3, 'C'], [1, 4, 'C'], [1, 5, 'c'], [1, 6, 'c']],
    pack: { front: [[4, 0, 'a'], [5, 0, 'A']], back: [[4, 2, 'a'], [4, 3, 'a'], [4, 4, 'A'], [5, 2, 'a'], [5, 3, 'f'], [5, 4, 'A'], [6, 3, 'A']] },
    tote: [[6, 7, 't'], [7, 7, 'T'], [7, 6, 'T']], phone: [[6, 7, 'f']],
    dress: [7, 8],
    dog: [['......J.', '.....kkJ', 'k....kke', '.kkkkkK.', '.kKkkK..', '.d...d..'], ['......J.', '.....kkJ', 'k....kke', '.kkkkkK.', '.kKkkK..', '..d.d...']],
  };
  /* A leader's own frames (Walking Worker, Round 3, 1.0.11): pacing with its hands behind its back, the walk with the
     hands taken in, and a wave with its near arm up, in two frames. */
  const handsIn = rows => rows.map((r, y) => y === 5 || y === 6 ? [...r].map((ch, x) => !'kK'.includes(ch) ? ch : x === 0 || x === 7 ? '.' : x === 1 ? 's' : x === 6 ? 'S' : ch).join('') : r);
  for (let k = 0; k < 4; k++) BODY.frames['pace' + k] = handsIn(BODY.frames['w' + k]);
  BODY.frames.hands = handsIn(BODY.frames[0]);
  BODY.frames.wave0 = ['...hH...', '..hHHJ.k', '..kkkK.k', '...kK..s', '.lsssSSs', '.ssssSS.', '.ksssS..', '..pppP..', '...pP...', '...pP...', '...dd...'];
  BODY.frames.wave1 = ['...hH..k', '..hHHJ.k', '..kkkK.s', '...kK..s', '.lsssSS.', '.ssssSS.', '.ksssS..', '..pppP..', '...pP...', '...pP...', '...dd...'];
  const WALK = 4, DANCE = 6, DANCE_MS = 240;
  const grid = rows => rows.map(r => r.split(''));
  const putCell = (g, y, x, ch) => { if (g[y] && x >= 0 && x < g[y].length) g[y][x] = ch; };
  function personGrid(look, frame, back) {
    const kid = String(frame).startsWith('kid'), g = grid(BODY.frames[frame]);
    if (back) {                                     // walking away: the head is all hair, no eyes
      for (let y = 0; y < g.length; y++) for (let x = 0; x < g[y].length; x++) {
        if ((kid ? y <= 3 : y >= BODY.head[0] && y <= BODY.head[1]) && 'kKe'.includes(g[y][x])) g[y][x] = x >= g[y].length / 2 ? 'J' : 'H';
      }
    }
    const o = String(frame).startsWith('d') ? 1 : 0;   // the dance frames are a column wider each side
    const P2 = (y, x, ch) => putCell(g, y, x + o, ch);
    if (look.long && !kid) for (const [y, x, ch] of back ? BODY.longHair.back : BODY.longHair.front) if (g[y] && (g[y][x + o] === '.' || back || 'sSl'.includes(g[y][x + o]))) P2(y, x, ch);
    if (look.dress && !kid && !String(frame).startsWith('run') && frame !== 'sit') {
      const last = BODY.dress[BODY.dress.length - 1];
      for (const y of BODY.dress) for (let x = 0; x < g[y].length; x++) if ('pP'.includes(g[y][x]) || (g[y][x] === '.' && x > 0 && x < g[y].length - 1 && ('pP'.includes(g[y][x - 1]) || 'pP'.includes(g[y][x + 1])) && y === last)) g[y][x] = x >= g[y].length / 2 ? 'S' : 's';
      for (let y = last + 1; y < g.length; y++) for (let x = 0; x < g[y].length; x++) if ('pP'.includes(g[y][x])) g[y][x] = g[y][x] === 'P' ? 'K' : 'k';   // bare legs
    }
    if (!kid) {
      if (look.item === 'cap') for (const [y, x, ch] of BODY.cap) P2(y, x, ch);
      if (look.item === 'pack') for (const [y, x, ch] of back ? BODY.pack.back : BODY.pack.front) P2(y, x, ch);
      if (look.item === 'tote') for (const [y, x, ch] of BODY.tote) P2(y, back ? 7 - x : x, back && ch === 't' ? 'T' : ch);
      if (look.item === 'phone' && !back) for (const [y, x, ch] of BODY.phone) P2(y, x, ch);
    }
    return g;
  }
  /* A cyclist, 16 wide: the head and a body leaning to the bars, on two 5 px wheels. */
  function bikeGrid(frame, back) {
    const hRows = BODY.frames[0].slice(0, BODY.head[1] + 1), t = hRows.length, H = t + 9, W = 16;
    const g = Array.from({ length: H }, () => Array(W).fill('.'));
    const P = (y, x, ch) => { if (g[y] && x >= 0 && x < W) g[y][x] = ch; };
    hRows.forEach((r, y) => [...r].forEach((ch, x) => { if (ch !== '.') P(y, x + 3, ch); }));
    if (back) for (let y = 2; y <= BODY.head[1]; y++) for (let x = 0; x < W; x++) if ('kKe'.includes(g[y][x])) g[y][x] = x >= 7 ? 'J' : 'H';
    ['lsssSkk.', 'sssS..k.'].forEach((r, y) => [...r].forEach((ch, x) => { if (ch !== '.') P(t + y, x + 4, ch); }));   // body, arm to the bars
    const wheel = cx => {
      for (const [dy, xs] of [[0, [-1, 0, 1]], [1, [-2, 2]], [2, [-2, 2]], [3, [-2, 2]], [4, [-1, 0, 1]]]) for (const dx of xs) P(t + 4 + dy, cx + dx, 'w');
      P(t + 6, cx, 'x');
      for (const [dy, dx] of [[1, -1], [1, 0], [1, 1], [2, -1], [2, 1], [3, -1], [3, 0], [3, 1]]) P(t + 4 + dy, cx + dx, '_');   // inside the wheel: no outline
    };
    wheel(3); wheel(12);
    for (const x of [4, 5, 6, 7]) P(t + 6, x, 'b');                // chain stay to the crank
    P(t + 2, 5, 'b'); P(t + 2, 6, 'b'); P(t + 3, 6, 'b'); P(t + 4, 6, 'b'); P(t + 5, 7, 'b');   // saddle and seat tube
    P(t + 5, 8, 'b'); P(t + 4, 9, 'b'); P(t + 3, 10, 'b');          // down tube up to the head
    P(t + 1, 11, 'b'); P(t + 2, 11, 'b'); P(t + 3, 11, 'b'); P(t + 4, 11, 'b'); P(t + 5, 12, 'b');   // stem and fork
    P(t + 1, 10, 'b');                                             // the bars
    ['.pPP', '...P'].forEach((r, y) => [...r].forEach((ch, x) => { if (ch !== '.') P(t + 2 + y, x + 6, ch); }));   // thigh and shin
    if (frame) { P(t + 4, 9, 'P'); P(t + 5, 9, 'd'); } else { P(t + 4, 8, 'P'); P(t + 5, 7, 'd'); P(t + 3, 9, '.'); P(t + 3, 8, 'P'); }
    return g;
  }
  /* A grid of letters painted, with its soft outline; wheels, frames and hubs ('wbx') get none. Anchored at the middle
     of its feet's bottom edge, `dy` building pixels lower. */
  function paintGrid(g, col, flip, dy = 0) {
    const H = g.length, W = Math.max(...g.map(r => r.length));
    const [c, x2] = mkCanvas(W + 2, H + 2);
    const at = (y, x) => (g[y] && g[y][x] && g[y][x] !== '.' && g[y][x] !== '_') ? g[y][x] : null;
    const soft = cl => mixC(cl, tone(INK), 0.55);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const ch = at(y, x); if (!ch || !col[ch]) continue;
      x2.fillStyle = col[ch]; x2.fillRect(1 + (flip ? W - 1 - x : x), 1 + y, 1, 1);
    }
    for (let y = -1; y <= H; y++) for (let x = -1; x <= W; x++) {     // a 1 px outline round the shape
      if (at(y, x) && col[at(y, x)]) continue;
      if (g[y] && g[y][x] === '_') continue;
      const nb = [[0, 1], [0, -1], [1, 0], [-1, 0]].map(([dy2, dx]) => at(y + dy2, x + dx)).filter(ch => ch && col[ch] && !'wbx'.includes(ch));
      if (!nb.length) continue;
      x2.fillStyle = soft(col[nb[0]]);
      x2.fillRect(1 + (flip ? W - 1 - x : x), 1 + y, 1, 1);
    }
    return anchor(c, 1 + W / 2, 1 + H + dy);
  }
  /* `P` the city's palettes: HAIR, SKIN, SHIRTS, PANTS, CAPS, PACK, TOTE, GLOW, BIKES */
  function colors(look, P, extra = {}) {
    const lift = c => c === INK ? '#433A5E' : c;     // ink hair and trousers sit a step above the outline
    const hair = lift(P.HAIR[look.hair]), skin = P.SKIN[look.skin], shirt = P.SHIRTS[look.shirt], pants = lift(P.PANTS[look.pants]), cap = P.CAPS[look.cap || 0];
    const raw = { H: hair, h: litOf(hair), J: shdOf(hair), k: skin, K: shdOf(skin), e: INK, s: shirt, l: litOf(shirt), S: shdOf(shirt), p: pants, P: shdOf(pants),
      d: '#433A5E', m: skin, M: shdOf(skin), C: cap, c: shdOf(cap), a: P.PACK, A: shdOf(P.PACK), t: P.TOTE, T: shdOf(P.TOTE), O: INK, ...extra };
    const out = {};
    for (const [k, v] of Object.entries(raw)) out[k] = tone(v);
    out.f = P.GLOW;                                 // the glow keeps its color by night
    return out;
  }
  /* sitting, a person is drawn a map pixel higher, on the bench */
  const person = (look, frame, back, flip, P) => paintGrid(personGrid(look, frame, back), colors(look, P), flip, frame === 'sit' ? 2 : 0);
  function dog(hex, frame, flip) {
    const col = { k: tone(hex), K: tone(shdOf(hex)), J: tone(shdOf(shdOf(hex))), e: tone(INK), d: tone(shdOf(shdOf(hex))), O: tone(INK) };
    if (hex === INK) { col.k = tone('#433A5E'); col.K = tone(INK); col.J = tone('#1C1730'); col.e = tone('#F4F1F8'); }
    return paintGrid(grid(BODY.dog[frame]), col, flip);
  }
  /* a cyclist rides a map pixel lower than they stand */
  const bike = (look, frame, back, flip, P) => paintGrid(bikeGrid(frame, back), colors(look, P, { b: P.BIKES[look.frame || 0], w: INK, x: '#908BA5' }), flip, -2);
  /* The walk and the dance frames for how far someone has walked, and the city's beat. */
  const walkFrame = walked => 'w' + (Math.floor(walked / (0.32 / WALK)) % WALK);
  const danceFrame = (now, ph) => 'd' + (((Math.floor(now / DANCE_MS + ph * 6)) % DANCE + DANCE) % DANCE);
  /* the crew's broom, in building pixels: a handle, and a gold head that swings */
  function broom(g, x, y, t, k, tn) {
    const swing = Math.floor(t / 220 + k * 2) % 2 ? 1 : -1;
    const p = (bx, by, c) => { g.fillStyle = c; g.fillRect(x + bx / 2, y + by / 2, 0.5, 0.5); };
    const o = tn(INK), h = tn('#9C7C6B'), gd = tn('#F2C75C'), gs = tn('#C9A040');
    const sx = swing > 0 ? 2 : 0;
    for (let b = 0; b < 5; b++) p(5 + Math.round(b * sx / 4), -9 + b, h);
    p(3 + sx, -4, o); p(4 + sx, -4, gd); p(5 + sx, -4, gd); p(6 + sx, -4, gs); p(7 + sx, -4, o);
    p(3 + sx, -3, o); p(4 + sx, -3, gs); p(5 + sx, -3, gd); p(6 + sx, -3, gs); p(7 + sx, -3, o);
    p(4 + sx, -2, o); p(5 + sx, -2, o); p(6 + sx, -2, o);
  }
  /* the shadow under the feet: a shade of the ground they stand on, on the buildings' pixels, cast half a map pixel
     right as the light falls, its ends softer (0.3.28, Rest of the City Art, Round 1); until 0.3.27 a see-through
     dark oval */
  function shadow(g, x, y, w) { ArtMore.shadow(g, x, y, w); }

  /* ---------- cars, the bus and the garbage truck ----------
     The map's tile is 32 by 16 building pixels across; a vehicle is drawn round its middle on the road, every part far
     to near, so the end we see is never painted over. */
  const HEADS = { 'i+': [1, 0], 'i-': [-1, 0], 'j+': [0, 1], 'j-': [0, -1] };
  const HW = 32, HH = 16;
  function inPoly(x, y, pts) { let c = false; for (let a = 0, b = pts.length - 1; a < pts.length; b = a++) { const [xa, ya] = pts[a], [xb, yb] = pts[b]; if ((ya > y) !== (yb > y) && x < (xb - xa) * (y - ya) / (yb - ya) + xa) c = !c; } return c; }
  function poly(g, pts, col) {
    if (!col) return;
    const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
    g.fillStyle = col;
    for (let y = Math.floor(Math.min(...ys)); y <= Math.ceil(Math.max(...ys)); y++) for (let x = Math.floor(Math.min(...xs)); x <= Math.ceil(Math.max(...xs)); x++) if (inPoly(x + 0.5, y + 0.5, pts)) g.fillRect(x, y, 1, 1);
  }
  /* a box on the map's grid: its two faces toward the camera and its top */
  function box(g, P, i0, i1, j0, j1, z0, z1, cols) {
    poly(g, [P(i0, j1, z0), P(i1, j1, z0), P(i1, j1, z1), P(i0, j1, z1)], cols.left);
    poly(g, [P(i1, j0, z0), P(i1, j1, z0), P(i1, j1, z1), P(i1, j0, z1)], cols.right);
    poly(g, [P(i0, j0, z1), P(i1, j0, z1), P(i1, j1, z1), P(i0, j1, z1)], cols.top);
  }
  const rightSign = h => (h === 'i+' || h === 'j-') ? 1 : -1;      // which side of the vehicle's width is its right
  /* `st`: stopped (the bus at its stop), blink 'L' or 'R' (a turn signal), frame (the truck's beacon and glows) */
  function vehicle(type, color, h, st) {
    const along = h[0] === 'i', plus = h[1] === '+';
    const W = 72, H = 64, ox = 36, oy = 44;
    const [c, g] = mkCanvas(W, H);
    const P = (i, j, z) => [ox + (i - j) * HW, oy + (i + j) * HH - z];
    const B = (l0, l1, w0, w1, z0, z1, cols) => along ? box(g, P, l0, l1, w0, w1, z0, z1, cols) : box(g, P, w0, w1, l0, l1, z0, z1, cols);
    const at = (l, w, z) => along ? P(l, w, z) : P(w, l, z);
    /* paint only the long side we see (windows, frames, doors), never a plane inside the body */
    const side = (l0, l1, w, z0, z1, col) => along ? box(g, P, l0, l1, -w, w, z0, z1, { left: col }) : box(g, P, -w, w, l0, l1, z0, z1, { right: col });
    const end = (Lx, w0, w1, z0, z1, col) => along ? box(g, P, Lx - 0.002, Lx, w0, w1, z0, z1, { right: col }) : box(g, P, w0, w1, Lx - 0.002, Lx, z0, z1, { left: col });
    const T = tone;
    const set = (col, k = 0.22) => ({ left: T(col), right: T(shade(col, k)), top: T(lite(col, 0.28)) });
    const sideCol = (col, k = 0.22) => along ? T(col) : T(shade(col, k));   // the long side we see is lit or in shade
    const glass = { left: T('#9CC7F3'), right: T('#6FA5DE'), top: T(lite(color, 0.4)) };
    const head = '#FFF2B8', tail = '#EE4C93', amber = '#FFC81E';
    const rs = rightSign(h);
    const wheel = (l, w) => { const [x, y] = at(l, w, 2); px(g, x - 1, y - 1, T(INK), 3, 3); px(g, x, y, T('#908BA5')); };
    const later = [];                                              // lamps and glows, after the outline
    if (type === 'car') {
      const L = 0.28, Wd = 0.15, cab = plus ? [-0.17, 0.08] : [-0.08, 0.17];
      for (const l of [-0.18, 0.18]) for (const w of [-Wd + 0.02, Wd - 0.02]) wheel(l, w);
      B(-L + 0.03, L - 0.03, -Wd + 0.03, Wd - 0.03, 0, 2, { left: T('#3B3456'), right: T(INK), top: null });   // under the body
      B(-L, L, -Wd, Wd, 2, 7, set(color));
      B(-L, L, -Wd - 0.001, Wd + 0.001, 2, 3, { left: T(shade(color, 0.35)), right: T(shade(color, 0.5)), top: null });   // the skirt
      side(-L + 0.02, L - 0.02, Wd + 0.002, 6, 7, along ? T(lite(color, 0.35)) : T(lite(shade(color, 0.22), 0.25)));   // a light beltline
      side(-0.005, 0.01, Wd + 0.003, 3, 6, sideCol(shade(color, 0.3)));                                              // the door's seam
      B(cab[0], cab[1], -0.12, 0.12, 7, 13, { left: T(color), right: T(shade(color, 0.22)), top: T(lite(color, 0.35)) });
      B(cab[0] + 0.035, cab[1] - 0.035, -0.121, 0.121, 8, 12, { left: glass.left, right: glass.right, top: null });
      side(cab[0] + 0.045, cab[0] + 0.065, 0.1215, 11, 12, T('#E6F4FF'));                                            // a glint on the glass
      end(L + 0.004, -Wd + 0.01, Wd - 0.01, 2, 3, T(shade(color, 0.55)));                                           // the bumper
      if (!plus) end(L + 0.005, -0.035, 0.035, 3, 4, T('#F4F1F8'));                                                 // the plate
      later.push(() => {
        for (const w of [-0.1, 0.1]) { const [x, y] = at(L + 0.006, w, 5); px(g, x, y, plus ? head : tail, 2, 1); }
        if (st.blink) { const sd = (st.blink === 'R' ? rs : -rs) * (Wd - 0.01); for (const l of [L - 0.03, -L + 0.03]) { const [x, y] = at(l, sd + Math.sign(sd) * 0.004, 6); px(g, x, y, amber); } }
      });
    } else if (type === 'bus') {
      const L = 0.55, Wd = 0.17, acc = '#F29A74';
      for (const l of [-0.38, 0.38]) for (const w of [-Wd + 0.02, Wd - 0.02]) wheel(l, w);
      B(-L + 0.03, L - 0.03, -Wd + 0.03, Wd - 0.03, 0, 2, { left: T('#3B3456'), right: T(INK), top: null });
      B(-L, L, -Wd, Wd, 2, 17, set(color));
      B(-L, L, -Wd - 0.001, Wd + 0.001, 2, 4, { left: T(shade(color, 0.35)), right: T(shade(color, 0.5)), top: null });
      side(-L, L, Wd + 0.002, 5, 7, sideCol(acc)); end(L + 0.002, -Wd, Wd, 5, 7, T(shade(acc, 0.15)));             // a coral stripe
      side(-L + 0.05, L - 0.05, Wd + 0.002, 9, 14, along ? glass.left : glass.right);
      for (let l = -L + 0.17; l < L - 0.1; l += 0.17) side(l, l + 0.025, Wd + 0.003, 9, 14, sideCol(color));      // window frames
      if (plus) {                                                  // the front: a windscreen split down the middle, and the sign
        end(L + 0.003, -Wd + 0.02, Wd - 0.02, 8, 15, T('#9CC7F3'));
        end(L + 0.004, -0.008, 0.008, 8, 15, T(color));
        end(L + 0.004, -0.12, 0.12, 15, 17, T(INK));
      } else {                                                     // the back: a small window and the plate
        end(L + 0.003, -Wd + 0.05, Wd - 0.05, 10, 14, T('#6FA5DE'));
        end(L + 0.004, -0.035, 0.035, 3, 4, T('#F4F1F8'));
      }
      if (rs > 0) {                                                // the door on the curb side, open at the stop
        const d0 = plus ? 0.3 : -0.4, d1 = d0 + 0.1;
        side(d0 - 0.015, d1 + 0.015, Wd + 0.004, 3, 15, T(shade(color, along ? 0.3 : 0.45)));
        side(d0, d1, Wd + 0.005, 4, 14, st.stopped ? T(INK) : (along ? glass.left : glass.right));
        if (st.stopped) side(d0, d1, Wd + 0.006, 4, 5, T('#5A5073'));
        else side(d0 + 0.045, d0 + 0.055, Wd + 0.006, 4, 14, T(shade(color, 0.4)));                               // the closed door's split
      }
      B(-L, L, -Wd, Wd, 17, 18, { left: T('#FFFFFF'), right: T('#E1DAE9'), top: T('#FFFFFF') });
      B(-0.14, 0.14, -0.09, 0.09, 18, 21, { left: T('#D6CEE2'), right: T('#B6ABCA'), top: T('#F4F1F8') });   // the air unit
      later.push(() => {
        for (const l of [-0.08, 0, 0.08]) { const [x, y] = at(l, 0, 21); px(g, x, y, T('#B6ABCA')); }           // its grille
        for (const w of [-0.12, 0.12]) { const [x, y] = at(L + 0.006, w, 5); px(g, x, y, plus ? head : tail, 2, 1); }
        if (plus) { for (const w of [-0.09, -0.03, 0.03]) { const [x, y] = at(L + 0.006, w, 16); px(g, x, y, '#3FE0F0', 2, 1); } }   // the route sign
      });
    } else {                                                       // the hover truck
      const L = 0.46, Wd = 0.18, cab = plus ? [0.18, L] : [-L, -0.18], bin = plus ? [-L + 0.07, 0.15] : [-0.15, L - 0.07], hop = plus ? [-L, -L + 0.07] : [L - 0.07, L];
      const parts = [
        [(hop[0] + hop[1]) / 2, () => {
          B(hop[0], hop[1], -Wd + 0.02, Wd - 0.02, 6, 20, { left: T('#433A5E'), right: T(INK), top: T('#5A5073') });
          if (!plus) {                                             // the back we see: the loader's mouth and a hazard stripe
            end(L + 0.002, -Wd + 0.06, Wd - 0.06, 11, 18, T('#1C1730'));
            for (let w = -Wd + 0.02, k = 0; w < Wd - 0.03; w += 0.04, k++) end(L + 0.003, w, w + 0.04, 7, 9, k % 2 ? T(INK) : T('#F2C75C'));
          }
        }],
        [(bin[0] + bin[1]) / 2, () => {
          B(bin[0], bin[1], -Wd, Wd, 6, 26, set('#3FA79E', 0.24));
          B(bin[0], bin[1], -Wd - 0.001, Wd + 0.001, 12, 16, { left: T('#F2C75C'), right: T(shade('#F2C75C', 0.2)), top: null });
          for (let l = bin[0] + 0.08; l < bin[1] - 0.04; l += 0.1) side(l, l + 0.02, Wd + 0.002, 17, 25, sideCol('#3FA79E', 0.38));
          const m = (bin[0] + bin[1]) / 2;                         // a small leaf mark on its side
          side(m - 0.02, m + 0.02, Wd + 0.003, 19, 20, T('#74C997')); side(m - 0.01, m + 0.01, Wd + 0.003, 20, 22, T('#74C997'));
          B(bin[0], bin[1], -Wd, Wd, 26, 27, { left: T(lite('#3FA79E', 0.3)), right: T('#3FA79E'), top: T(lite('#3FA79E', 0.45)) });   // the lid
        }],
        [(cab[0] + cab[1]) / 2, () => {
          B(cab[0], cab[1], -Wd + 0.01, Wd - 0.01, 6, 19, set('#7FD6CE', 0.24));
          side(cab[0] + 0.04, cab[1] - 0.06, Wd - 0.008, 13, 18, along ? glass.left : glass.right);   // its side window
          if (plus) end(L + 0.002, -Wd + 0.04, Wd - 0.04, 12, 18, T('#9CC7F3'));                    // the windscreen
          B(cab[0], cab[1], -Wd + 0.01, Wd - 0.01, 19, 20, { left: T(lite('#7FD6CE', 0.3)), right: T('#7FD6CE'), top: T(lite('#7FD6CE', 0.45)) });
        }],
      ];
      parts.sort((a, b) => a[0] - b[0]).forEach(p => p[1]());
      later.push(() => {
        const [bx, by] = at((cab[0] + cab[1]) / 2, 0, 22);        // the beacon turns: lit on one side, then the other
        px(g, bx - 1, by, T('#5A5073'), 3, 1); px(g, bx - (st.frame % 2 ? 1 : 0), by - 1, st.frame % 2 ? '#FFC81E' : '#F29A74', 2, 1);
        for (const t of [-0.3, 0.3]) for (const s2 of [-0.12, 0.12]) { const [x, y] = at(t, s2, 3); px(g, x - 1, y, st.frame % 2 ? '#3FE0F0' : '#C4F0EB', 3, 1); px(g, x, y + 1, '#3FE0F0'); }
        for (const w of [-0.11, 0.11]) { const [x, y] = at(L + 0.006, w, plus ? 9 : 10); px(g, x, y, plus ? head : tail, 2, 1); }
      });
    }
    softOutline(c, T(INK));
    later.forEach(f => f());
    return anchor(c, ox, oy);
  }
  /* A car or the bus, from the traffic's car: its turn signal blinks toward the street it turns into. */
  function car(c, colors) {
    const type = c.type === 'bus' ? 'bus' : 'car', color = type === 'bus' ? '#FFE38A' : colors[c.color];
    let blink = null;
    if (c.next && c.next !== c.h && Math.floor(performance.now() / 330) % 2) {
      const [a, b] = HEADS[c.h], [na, nb] = HEADS[c.next] || [0, 0];
      blink = (-b * na + a * nb) > 0 ? 'R' : 'L';
    }
    const st = { stopped: type === 'bus' && !!c.stopped, blink, frame: 0 };
    return memo(['v', type, color, c.h, st.stopped, blink, lk()].join(), () => vehicle(type, color, c.h, st));
  }
  /* The garbage truck heading h; its beacon turns every 300 ms. Drawn a map pixel above where it stands. */
  function truck(h, t) {
    const frame = Math.floor(t / 300) % 2;
    return memo(['t', h, frame, lk()].join(), () => anchor(vehicle('truck', '#3FA79E', h, { frame }), 36, 46));
  }

  /* ---------- drones: the Flutter, the Visor and the Copter ----------
     One character, one building pixel. Every drone leans into its flight (its rotors a pixel ahead, its load a pixel
     behind) and bobs when it hovers. A drone can carry a load on a cord: a parcel, or an envelope. The Visor's eyes say
     how Claude is doing: working, waiting for you (gold), finished (mint, happy), stopped on an error (gray crosses). */
  const VERSION = { delivery: 'flutter', claude: 'visor', party: 'copter' };
  /* the dark rim is the drone's own outline; rotor blur, the cord, lights, sparks and smoke get none */
  const NOLINE = new Set(['k', 'm', 'M', 'r', 'q', 'c', 'l', 'L', 'z', 'Z', 'E', 'A', 'D', 'F', 'y', 'Y']);
  /* rows of characters to a canvas with a one pixel margin and the soft outline; `after` rows go on top, unlined */
  function paintRows(rows, col, after = []) {
    const W = Math.max(...rows.concat(after).map(r => r.length)), H = Math.max(rows.length, after.length);
    const [c, g] = mkCanvas(W + 2, H + 2), skip = new Uint8Array((W + 2) * (H + 2));
    rows.forEach((r, y) => [...r].forEach((ch, x) => { if (!col[ch]) return; g.fillStyle = col[ch]; g.fillRect(x + 1, y + 1, 1, 1); if (NOLINE.has(ch)) skip[(y + 1) * (W + 2) + x + 1] = 1; }));
    softOutline(c, INK, (x, y) => skip[y * (W + 2) + x]);
    after.forEach((r, y) => [...r].forEach((ch, x) => { if (!col[ch]) return; g.fillStyle = col[ch]; g.fillRect(x + 1, y + 1, 1, 1); }));
    return c;
  }
  const shift = (r, n) => n > 0 ? '.'.repeat(n) + r.slice(0, r.length - n) : n < 0 ? r.slice(-n) + '.'.repeat(-n) : r;
  function droneColors(kind, color, T) {
    const base = kind === 'claude' ? '#F29A74' : kind === 'party' ? color : '#D6CEE2';
    const dark = kind === 'claude' ? '#A8584A' : kind === 'party' ? shade(color, 0.35) : '#5A5073';   // the city's lavender with a deeper rim, so it shows on pale buildings
    const light = kind === 'delivery' ? '#EE4C93' : kind === 'claude' ? '#FFE38A' : '#FFFFFF';
    return {
      k: T(dark), b: T(base), h: T(lite(base, 0.4)), s: T(shade(base, 0.2)), H: T(lite(base, 0.7)),
      r: T('#FFFFFF'), q: T('#C9C2DC'), m: T('#5A5073'), M: T('#433A5E'),
      l: light, L: lite(light, 0.55),
      e: T('#FFFFFF'), p: T(INK), E: kind === 'party' ? '#FFFFFF' : '#7FF5FF',
      w: T('#C9A08A'), W: T('#E2BFA8'), x: T('#9C7C6B'), c: T('#5A5073'),
      n: '#EE4C93', v: '#74C997',
      z: '#FFF2B8', Z: '#FFC81E',
      A: '#FFE38A', D: '#A4F0D2', F: '#D6D0E6', y: T('#8A8299'), Y: T('#B5AEC6'),   // eyes waiting, done, failed; smoke
    };
  }
  /* what a drone carries on its cord, `dx` pixels off its middle `cx`: the cord rows, then the load */
  const LOADS = { parcel: ['WWWWx', 'wwxwx', 'wwxwx'], envelope: ['qeeeeeq', 'eqeeeqe', 'eeqeqee', 'eeeqeee'] };
  function load(name, W, cx, dx, cord = 1) {
    const L = LOADS[name], half = Math.floor(L[0].length / 2), at = cx + dx;
    const row = r => ('.'.repeat(Math.max(0, at - half)) + r).padEnd(W, '.').slice(0, W);
    return { rows: Array.from({ length: cord }, () => row('.'.repeat(half) + 'c')).concat(L.map(row)), left: Math.max(0, at - half), h: L.length };
  }
  /* eyes on the visor: [x, row] in rows 2 to 4 of its middle */
  const EYES = {
    ask: shut => shut ? [[5, 4], [6, 4], [9, 4], [10, 4]] : [[5, 2], [6, 2], [9, 2], [10, 2], [5, 3], [6, 3], [9, 3], [10, 3], [5, 4], [6, 4], [9, 4], [10, 4]],
    done: () => [[5, 3], [10, 3], [4, 4], [6, 4], [9, 4], [11, 4]],
    fail: shut => shut ? [] : [[4, 2], [6, 2], [9, 2], [11, 2], [5, 3], [10, 3], [4, 4], [6, 4], [9, 4], [11, 4]],
  };
  const setAt = (r, x, ch) => r.slice(0, x) + ch + r.slice(x + 1);
  /* `f` the rotor frame (0 to 3), `lean` -1, 0 or 1 (which way it flies on screen), `t` the time */
  const V = {
    /* today's shape at the finer size: the rotors sweep in and out over four frames */
    flutter(f, lean, t) {
      const blink = Math.floor(t / 420) % 2;
      return { cx: 6, top: [['rrr........rrr', '.rrr......rrr.', '..rrr....rrr..', '.rrr......rrr.'][f]], mid: [
        '...kkkkkkkk...',
        '..khhhhhhhhk..',
        'kbhbbbbbbbbbsk',
        'kbbbbbbbbbbssk',
        blink ? '..nkkkllkkkk..' : '..kkkkllkkvk..',
        '...kkkLLkkk...'] };
    },
    /* a little robot: a dark visor with two lit eyes that look the way it flies, and blink */
    visor(f, lean, t, mood) {
      const rotor = [['qrrrq......qrrrq', '.qrrq......qrrq.', '..qrq......qrq..', '.qrrq......qrrq.'][f], '...m........m...'];
      const mid = ['....kkkkkkkk....', '..khhhhhhhhhhk..', '.khhMMMMMMMMbsk.', '.kbMMMMMMMMMbsk.', '.kbMMMMMMMMMbsk.', '.kbbbbbbbbbbbsk.', '..kssssssssssk..', '....kkkllkkk....'];
      if (mood !== 'work') {                                        // waiting for you, finished, or stopped on an error
        const sh = mood === 'ask' ? Math.floor(t / 120) % 14 === 0 : mood === 'fail' ? Math.floor(t / 110) % 9 === 0 : false;
        for (const [x, y] of EYES[mood](sh)) mid[y] = setAt(mid[y], x, { ask: 'A', done: 'D', fail: 'F' }[mood]);
        return { cx: 7, top: rotor, mid };
      }
      const shut = Math.floor(t / 140) % 30 === 0, look = lean || [0, 0, 1, 0, 0, -1][Math.floor(t / 900) % 6];
      const eyes = r => r.split('').map((ch, x) => (x === 4 + look || x === 10 + look) ? 'E' : ch).join('');
      mid[3] = shut ? mid[3] : eyes(mid[3]); mid[4] = eyes(mid[4]);
      return { cx: 7, top: rotor, mid };
    },
    /* a round body under one rotor, like a sycamore seed */
    copter(f) {
      return { cx: 6, top: [['rrrrrrrrrrrrr.', '..qrrrrrrrq...', '....qrrrq.....', '..qrrrrrrrq...'][f], '......m.......'], mid: [
        '.....kkkk.....',
        '...kkhhhhkk...',
        '..khhHhhbbbk..',
        '..khhbbbbbsk..',
        '..kMMMllMMMk..',
        '..kbbbbbbssk..',
        '...kssssssk...',
        '.....kkkk.....'] };
    },
  };
  /* A drone: version v, kind (delivery, claude or party), its color for a party, rotor frame f, the time t, its lean,
     whether it hovers, the tone T, and `o`: { mood, cargo, cord, swing, sparks }. Its `mid` and `held` (where its load
     hangs) are in canvas pixels. */
  function drone(v, kind, color, f, t, lean, hover, T, o = {}) {
    const col = droneColors(kind, color, T), mood = o.mood || 'work';
    const art = V[v](f, lean, t, mood), W = Math.max(...art.top.concat(art.mid).map(r => r.length));
    const rows = art.top.map(r => shift(r.padEnd(W, '.'), lean)).concat(art.mid.map(r => r.padEnd(W, '.')));
    const after = [], cargo = o.cargo || 'none';
    let held = null;
    if (cargo !== 'none') {                                         // the load trails a pixel behind, and swings `o.swing` while it hangs
      const ld = load(cargo, W, art.cx + 1, (hover ? 0 : -lean) + (o.swing || 0), o.cord == null ? 1 : o.cord);
      held = { x: ld.left + 1, y: rows.length + ld.rows.length - ld.h + 1, h: ld.h };
      rows.push(...ld.rows);
    } else if (kind === 'claude') {
      const on = mood === 'ask' ? Math.floor(t / 500) % 2 === 0 : mood !== 'fail';
      rows.push(('.'.repeat(art.cx + 1) + (on ? 'l' : '.')).padEnd(W, '.'));   // its warm light shines down; it blinks while it waits, and is out after an error
      if (hover && mood === 'work' && o.sparks !== false && Math.floor(t / 90) % 5 < 2) {   // a spark while it works
        while (after.length < rows.length) after.push('');
        after.push('.'.repeat(art.cx + (Math.floor(t / 450) % 2)) + 'z', '.'.repeat(art.cx + 1 - (Math.floor(t / 450) % 2)) + 'Z');
      }
    }
    if (mood === 'fail' && Math.floor(t / 900) % 2 === 0) {        // a puff of smoke rises off its side
      const k = Math.floor(t / 300) % 3, y0 = art.top.length + 4 - k;
      while (after.length <= y0) after.push('');
      after[y0] = '.'.repeat(W - 1 + (k === 1 ? 1 : 0)) + (k === 2 ? 'Y' : 'y');
    }
    if (mood === 'fail') after[0] = (after[0] || '').padEnd(W + 1, '.');   // one column more, smoke or not, so it never jumps
    const c = paintRows(rows, col, after);
    c.mid = art.cx + 2; c.held = held;
    return anchor(c, c.width / 2 - 1, 7);                           // its rotor row where today's is
  }
  /* what changes a drone's picture over time, beside its frame: its blinks, the Visor's look and eyes, its sparks */
  const tkey = (v, kind, t, lean, hover, o = {}) => o.mood && o.mood !== 'work'
    ? [o.mood, o.mood === 'ask' ? (Math.floor(t / 120) % 14 === 0) + ':' + Math.floor(t / 500) % 2 : o.mood === 'fail' ? (Math.floor(t / 110) % 9 === 0) + ':' + (Math.floor(t / 900) % 2 ? '' : Math.floor(t / 300) % 3) : '', o.cargo, o.cord, o.swing].join('|')
    : [o.cargo, o.cord, o.swing, o.sparks,
      v === 'flutter' ? Math.floor(t / 420) % 2 : v === 'visor' ? (Math.floor(t / 140) % 30 === 0) + ':' + (lean ? '' : Math.floor(t / 900) % 6) : '',
      kind === 'claude' && hover ? (Math.floor(t / 90) % 5 < 2) + ':' + Math.floor(t / 450) % 2 : ''].join('|');
  /* A drone with its middle at x, y: `o.v` picks another version than its kind's (Claude's mail comes by Copter). */
  function drawDrone(g, kind, spin, x, y, color, lean = 0, hover = false, o = {}) {
    const t = performance.now(), v = o.v || VERSION[kind], f = Math.floor(spin * 16) % 4;
    const img = memo(['d', v, kind, color, f, lean, hover, tkey(v, kind, t, lean, hover, o), lk()].join(), () => drone(v, kind, color, f, t, lean, hover, tone, o));
    put(g, img, x, y);
  }
  /* which way a drone flies on screen: -1 left, 1 right, 0 holding still or heading straight up or down the screen */
  function lean(d) {
    let sx, n;
    if (d.ang != null && !d.leaving && !d.arriving) { sx = -d.w * (Math.sin(d.ang) + Math.cos(d.ang)); n = Math.abs(d.w) * 1.42; }
    else { if (d.hold > 0 || !d.to) return 0; const di = d.to[0] - d.i, dj = d.to[1] - d.j; sx = di - dj; n = Math.hypot(di, dj) * 1.42; if (n < 0.02) return 0; }
    return Math.abs(sx) < 0.35 * n ? 0 : Math.sign(sx);
  }
  /* a parcel or an envelope set down on its own, with the same outline */
  const item = name => memo(['i', name, lk()].join(), () => paintRows(LOADS[name], droneColors('delivery', null, tone)));

  /* ---------- ghosts: today's sheet, each pixel 2 by 2, with a halo in its color that breathes ---------- */
  const GLOW = {
    red: { edge: '#FF3D7F', eye: '#E8195A' },
    yellow: { edge: '#FFC81E', eye: '#D98A00' },
  };
  const GBODY = [250, 244, 255, 0.62], GBODY_LIT = [255, 255, 255, 0.8], GBODY_SHD = [214, 204, 236, 0.66];
  const SHEET = ['...###...', '.#######.', '.#######.', '#########', '#########', '#########', '#########', '#########', '#########', '#########', '#########'];
  const HEMS = ['#.##.##.#', '.##.##.##', '##.##.##.'];
  const rgba = (h, a) => { const [r, g, b] = hexToRgb(h); return `rgba(${r}, ${g}, ${b}, ${a})`; };
  /* `pulse` 0 to 1 breathes the halo; the halo is drawn under the body, at dayA by day and nightA at night */
  function ghost(color, hem, ex, ey, pulse) {
    const c0 = GLOW[color], m = [];
    for (const r of SHEET.concat([HEMS[hem % 3]])) { const row = [...r].flatMap(ch => [ch === '#', ch === '#']); m.push(row, row.slice()); }
    const W = 18, H = m.length, P = 3;                             // three pixels round it for the halo
    const inside = (x, y) => y >= 0 && y < H && x >= 0 && x < W && m[y][x];
    /* how far each pixel is from the outside (inside) or from the shape (outside), stepping up, down and sideways */
    const dist = (x, y) => { for (let d = 1; d <= 4; d++) { for (let a = -d; a <= d; a++) { const b = d - Math.abs(a); for (const s of [b, -b]) if (inside(x + a, y + s) !== inside(x, y)) return d; } } return 9; };
    const eyes = new Set(); for (const x0 of [6 + 2 * ex, 10 + 2 * ex]) for (let dy = 0; dy < 4; dy++) for (let dx = 0; dx < 2; dx++) eyes.add((x0 + dx) + ',' + (8 + 2 * ey + dy));
    const [body, gb] = mkCanvas(W + 2 * P, H + 2 * P), [halo, gh] = mkCanvas(W + 2 * P, H + 2 * P);
    const tint = mixC(c0.edge, '#FFFFFF', 0.5);
    const dot = (g, x, y, f) => { g.fillStyle = f; g.fillRect(x + P, y + P, 1, 1); };
    for (let y = -P; y < H + P; y++) for (let x = -P; x < W + P; x++) {
      const d = dist(x, y);
      if (inside(x, y)) {
        let f;
        if (eyes.has(x + ',' + y)) f = c0.eye;
        else if (d === 1) f = c0.edge;
        else if (d === 2) f = tint;
        else {
          const lit = !inside(x - 2, y - 2) || !inside(x, y - 3) || !inside(x - 3, y), shd = !inside(x + 3, y) || !inside(x + 2, y + 2);
          const [r, g, b, a] = lit ? GBODY_LIT : shd ? GBODY_SHD : GBODY; f = `rgba(${r}, ${g}, ${b}, ${a})`;
        }
        dot(gb, x, y, f);
      } else if (d <= 3) dot(gh, x, y, rgba(c0.edge, [0, 0.75, 0.42, 0.16][d] * (0.7 + 0.3 * pulse)));
    }
    return { body, halo, W: W + 2 * P, H: H + 2 * P, P };
  }
  /* A ghost standing where the old one stands: its feet `fl` map pixels over the sidewalk; `al` its alpha. */
  function drawGhost(ctx, gh, x, y, fl, now, night, al, ex, ey, hem) {
    const pl = Math.round((0.5 + 0.5 * Math.sin((now + gh.ph * 1000) / 700)) * 3) / 3;
    const a = memo(['g', gh.color, hem, ex, ey, pl].join(), () => ghost(gh.color, hem, ex, ey, pl));
    const X = Math.round(x * 2) / 2 - 4 - a.P / 2, Y = Math.round((y - fl) * 2) / 2 - 11 - a.P / 2;
    ctx.globalAlpha = (0.55 * (1 - night) + 0.9 * night) * al; ctx.drawImage(a.halo, X, Y, a.W / 2, a.H / 2);
    ctx.globalAlpha = al; ctx.drawImage(a.body, X, Y, a.W / 2, a.H / 2);
    ctx.globalAlpha = 1;
  }

  return {
    isNew, style: () => style, setStyle, OPTIONS, onChange: f => subs.push(f),
    tone, inDay, lightKey: lk, snap, put, anchor, INK,
    person, dog, bike, walkFrame, danceFrame, broom, shadow,
    car, truck,
    drone, drawDrone, lean, item,
    drawGhost,
  };
})();
