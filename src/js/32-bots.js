/* ---------- the model, as a bot (his task "The pick model is all over the place": "we need an icon for the thing I
   believe, its everywhere in the app. a bot or something that shows the model on it"; Pick the Model, Rounds 1 and 2)
   ----------
   Claude's drone in four bodies, each with a color of its own: Haiku gray and the smallest, Sonnet green, Opus orange,
   Fable red, half its brain under glass. Everywhere a model is picked the same button shows it, one size: the bot, a short
   name, and five bars for the effort, all in that effort's color. At Max, Opus and Fable have angry eyes and a small shake;
   with Ultracode two small ones stand behind. What is picked is in the button's own words too, for its tooltip and a
   screen reader. Its list opens at it, over whatever is there, and moves nothing. */
const Bots = (() => {
  const COL = {                                            // its line, lit, middle and shade
    haiku: ['#494263', '#E8E4F3', '#B7AFCD', '#8C84A8'], sonnet: ['#1F5B3E', '#C3F5C6', '#72D08A', '#48A56B'],
    opus: ['#7F3B33', '#F8CDB4', '#F2956B', '#C56E52'], fable: ['#6A1730', '#FFB3AC', '#E8505A', '#B5324A'],
    '': ['#3B3456', '#8B82A8', '#6A6188', '#544C70'] };    // a model that is not known: dim, its eyes shut
  const BRAIN_COL = { o: '#8A3A66', L: '#FFD3E4', m: '#F59FC2', s: '#CF6F9C' }, FACE = '#2A2440', CYAN = '#74F0FF', HOT = '#FFD95A', LAMP = '#FFE27A';
  const MAD = { 3: ['#..', '##.', '###'], 4: ['#...', '###.', '####', '.###'] };      // the left eye, its brow cut down to the middle
  const BRAIN = ['.....oooooooo.....', '...ooLLLooLLLoo...', '..oLLLLLooLLLLLo..', '.oLLooLLooLLooLmo.', '.oLoLLLmoomLLLomo.', 'oLLLLoomoomooLLLmo', 'oLooLLLmoomLLLoomo', 'oLLLomLsoosmLomLso'];
  function grid(w, h) {
    const m = new Map(), put = (x, y, c) => { if (x >= 0 && y >= 0 && x < w && y < h && c) m.set(y * 100 + x, c); }, g = { w, h, m, put };
    g.box = (x, y, W, H, c) => { for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) put(x + i, y + j, c); return g; };
    /* a rounded body: a dark line round it, lit from the top left. r: the corner's steps, one cut a row */
    g.body = (x, y, W, H, r, [k, L, c, s]) => {
      const cut = j => r[j] ?? r[H - 1 - j] ?? 0;
      for (let j = 0; j < H; j++) {
        const a = cut(j), up = j ? cut(j - 1) : 99, dn = j < H - 1 ? cut(j + 1) : 99;
        for (let i = a; i < W - a; i++) {
          const edge = i === a || i === W - 1 - a || j === 0 || j === H - 1 || i < up || i >= W - up || i < dn || i >= W - dn;
          put(x + i, y + j, edge ? k : j <= 1 || (i <= a + 1 && j < H * 0.6) || (j === 2 && i < W * 0.55) ? L : j >= H - 2 || (i >= W - a - 3 && j > 2) || (j === H - 3 && i > W * 0.5) ? s : c);
        }
      }
      return g;
    };
    g.face = (x, y, W, H) => {
      for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) if (!((i === 0 || i === W - 1) && (j === 0 || j === H - 1))) put(x + i, y + j, FACE);
      put(x + 1, y + 1, '#4A4168'); put(x + 2, y + 1, '#4A4168');
      return g;
    };
    g.rotor = (x, y, W, st) => {
      for (let i = 0; i < W; i++) put(x + i, y, i === 0 || i === W - 1 ? '#BDB4D8' : '#F1ECFF');
      const c = x + (W >> 1);
      for (let j = 1; j <= st; j++) { put(c, y + j, '#9A91B8'); if (W % 2 === 0) put(c - 1, y + j, '#C9C1E0'); }
      return g;
    };
    g.eyes = (x, x2, y, W, H, mad) => {
      for (const [e, right] of [[x, false], [x2, true]]) for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) if (!mad || MAD[W][j][right ? W - 1 - i : i] === '#') put(e + i, y + j, mad ? HOT : CYAN);
      return g;
    };
    return g;
  }
  const BODY = {
    haiku: c => grid(15, 15).rotor(2, 0, 11, 2).body(1, 3, 13, 12, [4, 2, 1, 1], c).face(3, 7, 9, 4).eyes(5, 8, 8, 2, 2),
    sonnet: c => grid(24, 18).rotor(0, 2, 8, 3).rotor(16, 2, 8, 3).body(3, 3, 18, 14, [5, 3, 2, 1, 1], c).face(6, 7, 12, 6).eyes(8, 13, 8, 3, 3).box(10, 16, 4, 1, LAMP),
    opus: (c, mad) => grid(32, 24).rotor(0, 4, 9, 3).rotor(23, 4, 9, 3).rotor(5, 0, 9, 4).rotor(18, 0, 9, 4).body(0, 8, 9, 9, [1, 1], c).body(23, 8, 9, 9, [1, 1], c)
      .body(5, 4, 22, 19, [2, 1], c).box(8, 7, 16, 1, c[3]).face(8, 9, 16, 7).eyes(10, 18, 11, 4, 4, mad).box(11, 18, 10, 1, c[0]).box(11, 20, 10, 1, c[0]),
    fable: (c, mad) => {                                   // half a brain under a glass dome, its glints over it
      const g = grid(30, 30).body(4, 0, 22, 15, [6, 4, 2, 1, 1], ['#6E86A8', '#EAF8FF', '#5D5C86', '#4B4870']);
      BRAIN.forEach((r, j) => [...r].forEach((x, i) => g.put(6 + i, 3 + j, BRAIN_COL[x])));
      g.put(8, 3, '#FFFFFF'); g.put(7, 4, '#FFFFFF'); g.put(7, 5, '#CFEFFF');
      return g.rotor(0, 11, 8, 4).rotor(22, 11, 8, 4).body(2, 11, 26, 14, [3, 1], c).body(7, 20, 16, 10, [1, 1], c).face(6, 15, 18, 8).eyes(8, 18, 17, 4, 4, mad).box(11, 25, 8, 1, c[0]).box(11, 27, 8, 1, c[0]);
    },
    '': c => grid(24, 18).rotor(0, 2, 8, 3).rotor(16, 2, 8, 3).body(3, 3, 18, 14, [5, 3, 2, 1, 1], c).face(6, 7, 12, 6).box(8, 10, 3, 1, '#8B82A8').box(13, 10, 3, 1, '#8B82A8') };
  const KINDS = ['haiku', 'sonnet', 'opus', 'fable'], WILD = ['opus', 'fable'];
  /* The kind of a model, by its id or its name: claude-opus-5-6, Opus 5.6; none for one the city does not know. */
  const kindOf = s => KINDS.find(k => String(s || '').toLowerCase().includes(k)) || '';
  const svgOf = (w, h, cls, rects) => '<svg class="' + cls + '" viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" height="' + h + '" shape-rendering="crispEdges" aria-hidden="true">'
    + rects.map(([x, y, W, H, c]) => '<rect x="' + x + '" y="' + y + '" width="' + W + '" height="' + H + '" fill="' + c + '"/>').join('') + '</svg>';
  const drawn = new Map();                                  // each picture, drawn once
  const once = (k, make) => { if (!drawn.has(k)) drawn.set(k, make()); return drawn.get(k); };
  function pic(kind, mad = false) {
    return once(kind + (mad ? '!' : ''), () => {
      const g = BODY[kind](COL[kind], mad), rects = [];
      for (let y = 0; y < g.h; y++) for (let x = 0; x < g.w;) {
        const c = g.m.get(y * 100 + x);
        let n = 1;
        if (c) { while (x + n < g.w && g.m.get(y * 100 + x + n) === c) n++; rects.push([x, y, n, 1, c]); }
        x += n;
      }
      return { w: g.w, h: g.h, svg: svgOf(g.w, g.h, 'bt', rects) };
    });
  }
  /* the small ones that come with Ultracode */
  const KID = ['.kkkkkkkk.', 'kLLLLLLmsk', 'kLFFFFFFsk', 'kmFcFFcFsk', 'kmFFFFFFsk', 'kmmmmmsssk', '.kkkkkkkk.'];
  const kid = kind => once('kid:' + kind, () => { const [k, L, m, s] = COL[kind], c = { k, L, m, s, F: FACE, c: CYAN }; return svgOf(10, 7, 'bt-kid', KID.flatMap((r, y) => [...r].map((q, x) => [x, y, 1, 1, c[q]]).filter(z => z[4]))); });

  /* ---------- the effort's bars ---------- */
  const LEVELS = ['low', 'medium', 'high', 'xhigh', 'max'], HUE = ['#79CF92', '#B5CF7C', '#E6CB74', '#E8A26C', '#E4707A'], OFF = '#4B4268';
  const barsSvg = effort => once('bars:' + effort, () => { const n = LEVELS.indexOf(effort) + 1; return svgOf(19, 11, 'bt-bars', LEVELS.map((x, i) => [i * 4, 8 - i * 2, 3, 3 + i * 2, i < n ? HUE[n - 1] : OFF])); });
  const bars = effort => h('span', { class: 'bt-b', 'aria-hidden': 'true', html: barsSvg(effort || '') });

  /* ---------- the bot itself ---------- */
  const isWild = (model, effort) => effort === 'max' && WILD.includes(kindOf(model));
  const BOX = { w: 44, h: 28 };                             // its place in the button: it stands in the middle of it, and out of it only by its size
  function bot({ model, effort = '', code = false }, loose = false) {
    const kind = kindOf(model), mad = isWild(model, effort), g = pic(kind, mad), at = loose ? '' : 'left:' + Math.round((BOX.w - g.w) / 2) + 'px;top:' + Math.floor((BOX.h - g.h) / 2) + 'px;';
    return h('span', { class: 'bt-at' + (loose ? ' loose' : '') + (mad ? ' mad' : ''), 'data-bot': kind || 'none', 'aria-hidden': 'true', style: at + 'width:' + g.w + 'px;height:' + g.h + 'px', html: (code ? kid(kind) + kid(kind) : '') + g.svg });
  }
  const icon = model => h('span', { class: 'bt-i', 'data-bot': kindOf(model) || 'none', 'aria-hidden': 'true', html: pic(kindOf(model)).svg });
  const shortName = (model, name) => { const k = kindOf(model); return k ? k[0].toUpperCase() + k.slice(1) : String(name || 'Default').split(/[ (]/)[0]; };
  /* The button, the same size everywhere. words: what is picked, whole, for the tooltip and a screen reader (of: whose).
     x: { model, effort, code }; the rest of o goes on the button as it is (id, data-key, class). */
  function button(x, { words, of = 'The model', more = 'Click to change it', open = false, name = '', onclick, cls = '', ...o }) {
    return h('button', { class: 'bt-chip' + (open ? ' open' : '') + (cls ? ' ' + cls : ''), type: 'button', 'aria-haspopup': 'true', 'aria-expanded': String(!!open), 'aria-label': of + ': ' + words, title: words + '. ' + more, 'data-effort-now': x.effort || '', onclick, ...o },
      bot(x), h('span', { class: 'bt-n', dir: 'auto' }, shortName(x.model, name)), bars(x.effort));
  }

  /* ---------- a list that opens at its bot ----------
     Over everything, at the button and nothing moved for it (B1: "Over the panel, at the bot"): under it, or over it where
     there is more room. It stays where it was in the page, so the keyboard and the panel's own keys go on working, and is
     only lifted to the top. Esc, a click anywhere else, or Tab past either end closes it: shut(true) brings the focus back to
     the button. */
  let live = null;
  const up = m => !!m && m.el.isConnected;
  function place(m) {
    const r = m.btn.getBoundingClientRect(), s = m.el.style, gap = 6, edge = 8;
    s.maxHeight = '';
    const w = m.el.offsetWidth, tall = m.el.offsetHeight, below = innerHeight - r.bottom - gap - edge, above = r.top - gap - edge, under = tall <= below || below >= above, room = Math.max(120, under ? below : above);
    if (tall > room) s.maxHeight = Math.floor(room) + 'px';
    const hh = Math.min(tall, room);
    s.left = Math.round(Math.max(edge, Math.min(r.left, innerWidth - w - edge))) + 'px';
    s.top = Math.round(Math.max(edge, Math.min(under ? r.bottom + gap : r.top - gap - hh, innerHeight - hh - edge))) + 'px';
  }
  function float(el, btn, shut) {
    const m = { el, btn, shut, key: btn.id || btn.dataset.key || '' };
    el.classList.add('bt-list');
    if ('popover' in el) el.popover = 'manual';
    queueMicrotask(() => {
      if (!el.isConnected) return;
      live = m;
      if (el.showPopover) try { el.showPopover(); } catch (e) { /* it shows where it stands */ }
      place(m);
    });
    return el;
  }
  const again = () => { if (up(live) && live.btn.isConnected) place(live); };
  addEventListener('scroll', e => { if (live && e.target !== live.el) again(); }, true);
  addEventListener('resize', again);
  addEventListener('keydown', e => { if (e.key !== 'Escape' || !up(live)) return; e.preventDefault(); e.stopPropagation(); const m = live; live = null; m.shut(true); }, true);
  /* Tab past its end closes it on the button first, so Tab itself then goes on from there, to what comes after the list; back
     past its start ends on the button, and back from the button closes it too (his task "Close the model list when Tab
     leaves it"). */
  addEventListener('keydown', e => {
    if (e.key !== 'Tab' || !up(live)) return;
    const m = live, at = document.activeElement, stops = [...m.el.querySelectorAll(TABBABLE)].filter(x => !x.disabled), first = at === stops[0];
    if (e.shiftKey ? !first && at !== m.btn : at !== stops[stops.length - 1]) return;
    if (e.shiftKey && first) { e.preventDefault(); e.stopPropagation(); }
    live = null; m.shut(true);
  }, true);
  document.addEventListener('click', e => {
    const m = live;
    if (!up(m) || m.el.contains(e.target) || m.btn.contains(e.target)) return;
    setTimeout(() => { if (up(live) && live.key === m.key) { const now = live; live = null; now.shut(false); } });      // what was clicked does its own first
  }, true);

  return { kindOf, isWild, bot, icon, bars, button, float, LEVELS };
})();
