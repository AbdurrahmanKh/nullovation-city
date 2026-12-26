/* ---------- the walkers' art (1.0.11) ----------
   Walking Worker, Rounds 1 to 3, the task "Suggest uses for the walking worker, with other workers and critters" in
   Nullovation City Hall: the city's small walkers, drawn as everything that moves in the new art style is (0.3.22), at
   the buildings' pixel, lit from the top left, with the soft outline (each pixel round a shape takes the color it
   touches, 55% of the way to the city's ink). People keep their simple shapes, the pillar ("A soft"): the crew and the
   leaders are the map's own people (ArtStyle.person), the leaders with their shirt in their own color. The critters
   are drawn the same way, simple and lively: a white cat with lavender patches, a gold snail, red ants carrying bits of
   the city, pigeons, a white duck and its gold ducklings. Frames face right; a mirror turns them left.
   On the map (Critters) each is shown at half size, as the buildings are; on the panels (Walkers) one screen pixel a
   building pixel, inside ArtStyle.inDay, since a panel has no night. */
const WalkArt = (() => {
  const INK = '#2B2542';
  const mixC = (a, b, k) => mix(a, b, k).toUpperCase();
  /* letters with no outline of their own: water */
  const NOLINE = new Set(['~', 'o']);
  const cache = new Map();
  const memo = (k, f) => { const key = k + '|' + ArtStyle.lightKey(); if (!cache.has(key)) { if (cache.size > 800) cache.clear(); cache.set(key, f()); } return cache.get(key); };

  /* rows of letters to a canvas, toned by the city's light: a one pixel margin, the soft outline, anchored at the
     middle of its feet's bottom edge */
  function paint(rows, col, flip = false) {
    const T = ArtStyle.tone, H = rows.length, W = Math.max(...rows.map(r => r.length));
    const [c, g] = mkCanvas(W + 2, H + 2);
    const at = (y, x) => { const ch = rows[y] && rows[y][x]; return ch && ch !== '.' && col[ch] ? ch : null; };
    const X = x => 1 + (flip ? W - 1 - x : x);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const ch = at(y, x); if (ch) { g.fillStyle = T(col[ch]); g.fillRect(X(x), 1 + y, 1, 1); } }
    for (let y = -1; y <= H; y++) for (let x = -1; x <= W; x++) {
      if (at(y, x)) continue;
      const nb = [[0, 1], [0, -1], [1, 0], [-1, 0]].map(([dy, dx]) => at(y + dy, x + dx)).filter(ch => ch && !NOLINE.has(ch));
      if (!nb.length) continue;
      g.fillStyle = mixC(T(col[nb[0]]), T(INK), 0.55); g.fillRect(X(x), 1 + y, 1, 1);
    }
    return ArtStyle.anchor(c, 1 + W / 2, 1 + H);
  }

  /* ---------- the critters ---------- */
  /* a white cat with lavender-gray patches: walk (4), sit, wash (2) */
  const CAT_COL = { W: '#FFFFFF', w: '#F4F1F8', V: '#D6CEE2', g: '#908BA5', G: '#7A7394', e: INK, n: '#F4A3C3' };
  const CAT_HEAD = ['.g......g.g', 'g.......wWW', 'g.......wWe', '.g.gGgwwWWn', '..wwwwwwWV.'];
  const CAT = {
    w0: CAT_HEAD.concat(['..wV...wV..', '.w..V.w..V.']),
    w1: CAT_HEAD.concat(['..wV...wV..', '..wV...wV..']),
    w2: CAT_HEAD.concat(['..Vw...Vw..', '.V..w.V..w.']),
    w3: CAT_HEAD.concat(['..Vw...Vw..', '..Vw...Vw..']),
    sit: ['....g.g..', '....wWW..', '....wWe..', '....wWWn.', '...gwwV..', '..gGwwV..', '.g.wwWV..', '.ggwWwV..'],
    wash0: ['....g.g..', '....wWW..', '....wVV..', '....wWWw.', '...gwwWw.', '..gGwwV..', '.g.wwWV..', '.ggwW.V..'],
    wash1: ['.....g.g.', '....wWW..', '....wVV..', '....wWWWw', '...gwwVw.', '..gGwwV..', '.g.wwWV..', '.ggwW.V..'],
  };
  const cat = (f, flip) => memo('cat' + f + flip, () => paint(CAT[f], CAT_COL, flip));

  /* a gold snail: its foot stretches, then its shell catches up */
  const SNAIL_COL = { l: '#FFF4C8', s: '#FFE38A', S: '#F2C75C', x: '#C9A040', b: '#E0D8FB', B: '#B7A5F0', e: INK };
  const SNAIL = [
    ['...lss.....', '..lsSSs....', '.lsxsSSs.e.e', '.sSxxsSs..b.b', '.sSSSxSS..bb', 'bbbbbbbbbbbb', 'BBBBBBBBBBB.'],
    ['...lss......', '..lsSSs.....', '.lsxsSSs..e.e', '.sSxxsSs...b.b', '.sSSSxSS...bb', 'bbbbbbbbbbbbb', 'BBBBBBBBBBBB.'],
    ['....lss.....', '...lsSSs....', '..lsxsSSs.e.e', '..sSxxsSs.b.b', '..sSSSxSS.bb', '.bbbbbbbbbbbb', '..BBBBBBBBBB.'],
  ];
  const snail = (f, flip) => memo('snail' + f + flip, () => paint(SNAIL[f], SNAIL_COL, flip));

  /* a red ant carrying a bit of the city, mint, pink or gold: its legs step in two frames */
  const ANT_COL = { k: '#C9705A', K: '#A8584A', d: '#A8584A', c: '#7FD6CE', C: '#3FA79E', p: '#F4A3C3', P: '#D9799F', y: '#FFE38A', Y: '#F2C75C' };
  const BITS = { mint: ['cC', 'CC'], pink: ['pP', 'PP'], gold: ['yY', 'YY'] };
  const ANT_BITS = Object.keys(BITS);
  function ant(f, bit, flip) {
    const b = BITS[bit];
    const rows = (b ? ['...' + b[0] + '.', '...' + b[1] + '.'] : ['......', '......']).concat(f ? ['kK.kKk', 'd.d.d.'] : ['kK.kKk', '.d.d.d']);
    return memo('ant' + f + bit + flip, () => paint(rows, ANT_COL, flip));
  }

  /* a pigeon: walk with a bobbing head (2), peck (2), flutter up (2) */
  const PIG_COL = { h: '#D6CEE2', k: '#B6ABCA', K: '#908BA5', t: '#7FD6CE', p: '#D9799F', w: '#7A7394', e: INK, b: '#433A5E', f: '#F4A3C3' };
  const PIGEON = {
    walk0: ['.....hk..', '.....keb.', '....tpK..', 'hkkkkkK..', '.wwKKK...', '...f.f...'],
    walk1: ['......hk.', '......keb', '....tpK..', 'hkkkkkK..', '.wwKKK...', '..f..f...'],
    peck0: ['.........', '.........', 'h....tpk.', 'hkkkkKkeb', '.wwKKK...', '...f.f...'],
    peck1: ['.........', '.........', 'h........', 'hkkkkKtp.', '.wwKKKkk.', '...f.fkeb'],
    fly0: ['..hh.....', '...hk....', '....kk.hk', 'hkkkkkkeb', '.wwKKKK..', '.........'],
    fly1: ['.........', '.........', '.......hk', 'hkkkkkkeb', '.wwkkKK..', '...hk....'],
  };
  const pigeon = (f, flip) => memo('pig' + f + flip, () => paint(PIGEON[f], PIG_COL, flip));

  /* a white duck and its gold ducklings: waddle (2), swim (the water hides their feet) */
  const DUCK_COL = { h: '#FFFFFF', k: '#F4F1F8', K: '#D6CEE2', e: INK, b: '#F2C75C', B: '#C9A040', f: '#F29A74', '~': '#C4F0EB', o: '#9CC7F3' };
  const DUCK = {
    walk0: ['......hk.', '......keb', 'h.....kKB', 'hkkkkkkK.', '.kkkkkKK.', '..KKKKK..', '..f..f...'],
    walk1: ['.......hk', '.......ke', 'h......kK', 'hkkkkkkkK', '.kkkkkkKK', '..KKKKK..', '...ff....'],
    swim: ['......hk.', '......keb', 'h.....kKB', 'hkkkkkkK.', '.kkkkkKK.', '~o~~o~~o~'],
  };
  const DUCKLING_COL = { h: '#FFF4C8', k: '#FFE38A', K: '#F2C75C', e: INK, b: '#F29A74', f: '#F29A74', '~': '#C4F0EB', o: '#9CC7F3' };
  const DUCKLING = {
    walk0: ['...hk.', '...keb', 'hkkkK.', '.kKKK.', '.f.f..'],
    walk1: ['....hk', '....ke', 'hkkkkK', '.kKKK.', '..ff..'],
    swim: ['...hk.', '...keb', 'hkkkK.', '~o~~o~'],
  };
  const duck = (f, flip) => memo('duck' + f + flip, () => paint(DUCK[f], DUCK_COL, flip));
  const duckling = (f, flip) => memo('dkl' + f + flip, () => paint(DUCKLING[f], DUCKLING_COL, flip));

  /* ---------- people: the map's own ---------- */
  /* a leader: the first hair and skin, its shirt in its own color */
  const LEADER_LOOK = { hair: 0, skin: 0, shirt: 0, pants: 0, long: false, dress: false, item: null, cap: 0 };
  function leader(color, frame, flip = false, back = false) {
    return memo('ld' + color + frame + flip + back, () => ArtStyle.person(LEADER_LOOK, frame, back, flip, { ...Traffic.PALETTE, SHIRTS: [color] }));
  }
  /* A leader as itself, for Saturday's parade: the map's own person in the hair, skin and clothes of its portrait, long
     hair when the portrait's falls past the jaw. Read once per portrait, from what its face shows; a leader with none,
     or not loaded yet, is the leader above. */
  const looks = new Map();
  const LONG = 0.3;                                             // of a side of the jaw
  function readLook(img, f) {
    const N = 48, [c, g] = mkCanvas(N, N), k = N / f.s;
    g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
    g.drawImage(img, -f.x * k, -f.y * k, f.w * k, f.h * k);
    const d = g.getImageData(0, 0, N, N).data;
    /* the color most of a box is, in shares of the frame: the fullest bucket of close colors, its mean */
    const most = (x0, x1, y0, y1, skip = null) => {
      const m = new Map();
      for (let y = Math.floor(y0 * N); y < y1 * N; y++) for (let x = Math.floor(x0 * N); x < x1 * N; x++) {
        const q = (y * N + x) * 4; if (d[q + 3] < 200) continue;
        const v = [d[q], d[q + 1], d[q + 2]]; if (skip && skip(v)) continue;
        const key = v.map(a => a >> 5).join(), e = m.get(key) || [0, 0, 0, 0];
        for (let a = 0; a < 3; a++) e[a] += v[a]; e[3]++; m.set(key, e);
      }
      const e = [...m.values()].sort((a, b) => b[3] - a[3])[0];
      return e ? e.slice(0, 3).map(a => a / e[3]) : null;
    };
    const off = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), dark = v => Math.max(...v) < 60;
    /* how much of a box is the hair, in its light or its shade */
    const share = (x0, x1, of) => {
      let n = 0, all = 0;
      for (let y = Math.floor(0.46 * N); y < 0.62 * N; y++) for (let x = Math.floor(x0 * N); x < x1 * N; x++) {
        const q = (y * N + x) * 4, v = [d[q], d[q + 1], d[q + 2]]; all++;
        if (d[q + 3] >= 200 && (off(v, of) < 45 || off(v, of.map(c => c * 0.6)) < 45)) n++;
      }
      return n / all;
    };
    const skin = most(0.4, 0.6, 0.34, 0.54, dark), hair = most(0.34, 0.66, 0.04, 0.17, dark) || most(0.34, 0.66, 0.04, 0.17), shirt = most(0.2, 0.8, 0.82, 1, dark) || most(0.2, 0.8, 0.82, 1);
    if (!skin || !hair || !shirt) return null;
    return { hair: rgbToHex(hair), skin: rgbToHex(skin), shirt: rgbToHex(shirt), long: Math.min(share(0.22, 0.38, hair), share(0.62, 0.78, hair)) > LONG };
  }
  function lookOf(l) {
    const url = l.portrait && Leaders.url(l.id), f = url && Leaders.frame(url);
    if (!f) return null;
    if (!looks.has(url)) {
      looks.set(url, null);                                       // read once its picture is ready
      loadImage(url).then(img => { looks.set(url, readLook(img, f)); cache.clear(); }, () => {});
    }
    return looks.get(url);
  }
  function figure(l, frame, flip = false, back = false) {
    const k = lookOf(l);
    if (!k) return leader(l.color, frame, flip, back);
    return memo(['fig', k.hair, k.skin, k.shirt, +k.long, frame, flip, back].join(), () => ArtStyle.person({ ...LEADER_LOOK, long: k.long }, frame, back, flip, { ...Traffic.PALETTE, HAIR: [k.hair], SKIN: [k.skin], SHIRTS: [k.shirt] }));
  }
  /* one of Gus's crew, as the garbage truck's: coral overalls, a gold cap */
  const crew = (frame, flip = false) => memo('crew' + frame + flip, () => ArtStyle.person(Garbage.CREW_LOOK, frame, false, flip, Traffic.PALETTE));
  /* the crew sweeping, the map's broom in its hands swinging: `k` 0 or 1 */
  function sweeper(k, flip = false) {
    return memo('sweep' + k + flip, () => {
      const [c, g] = mkCanvas(22, 18);
      g.save(); g.scale(2, 2); ArtStyle.put(g, crew(k ? 'talkR' : 'talkL'), 5.5, 8.5); ArtStyle.broom(g, 5, 8, k ? 0 : 230, 0, ArtStyle.tone); g.restore();
      if (!flip) return ArtStyle.anchor(c, 11, 17);
      const [m, mg] = mkCanvas(22, 18);
      mg.translate(22, 0); mg.scale(-1, 1); mg.drawImage(c, 0, 0);
      return ArtStyle.anchor(m, 11, 17);
    });
  }

  ArtStyle.onChange(() => cache.clear());
  return { paint, cat, snail, ant, ANT_BITS, pigeon, duck, duckling, leader, figure, lookOf, crew, sweeper };
})();
