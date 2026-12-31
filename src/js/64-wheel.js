/* The shortcut wheel: right-click a building, or press F with one selected, and its shortcuts fan out round it like
   a pie menu. They are its links marked as shortcuts, in the links' order, at most MAX_SHORTCUTS. The middle holds its
   leader's face (0.1.51), and stays empty while it has none. Each shortcut grows outward from the ring, so a label
   of about three words fits. A click opens a link the way the project view does; Enter, the key or the button under
   the wheel, steps inside, and beside it Take it from here hands the building to its leader (75-oneclick.js). The wheel
   and the status bubble never show together. Esc, a click elsewhere, or moving the map closes it. */
const Wheel = (() => {
  const R = 112;                                     // the ring the shortcuts stand on, in CSS pixels from the middle
  const R_SMALL = 76;                                // on a map narrower than the wheel, as a phone's (0.1.74)
  const EDGE = 8;                                    // the wheel keeps this far inside the map
  let el = null, onOutside = null, retake = null;
  function open(p, x, y) {
    const before = placeOf();                       // where the focus was, for Tab to go back to (X3, F13.4)
    close();
    if (App.selectedId && !FullView.shows(App.selectedId)) MapView.deselect();   // the status bubble closes for the wheel
    const acts = p.special ? Cafe.actions().filter(a => a.name !== 'Coffee') : null;      // the cafe: its special actions, Coffee where Enter is
    const list = acts ? [] : shortcutLinks(p).slice(0, MAX_SHORTCUTS), n = acts ? acts.length : list.length;
    const l = leaderOf(p);
    el = h('div', { class: 'wheel', role: 'menu', tabindex: '-1', 'aria-label': 'Shortcuts of ' + p.name + (l ? ', led by ' + leaderName(l) : ''), 'data-id': p.id },
      acts ? h('span', { class: 'wheel-hub wheel-cup', 'aria-hidden': 'true', html: iconSvg('cup', 28) }) : Leaders.hub(p),
      h('p', { class: 'wheel-name', dir: 'auto' }, p.name));
    list.forEach((l, k) => {
      const ang = k * 2 * Math.PI / n, t = linkTarget(l);                  // from the top, clockwise
      const sx = Math.sin(ang), cy = Math.cos(ang);
      /* the edge nearest the middle touches the ring: left-aligned on the right, right-aligned on the left, centered
         only near the top and the bottom, so two buttons either side of the bottom keep apart */
      const a = h('a', { class: 'btn wheel-item', role: 'menuitem', href: t.href, target: t.blank ? '_blank' : null, rel: t.blank ? 'noopener noreferrer' : null, title: t.title,
        'data-id': l.id, style: `--ax: ${clamp(0.5 - sx, 0, 1).toFixed(3)}; --ay: ${((1 + cy) / 2).toFixed(3)}` },
        iconEl(l.icon, 16), h('span', { class: 'wheel-label', dir: 'auto' }, t.name));
      a.addEventListener('click', linkClick(t));                   // a folder the browser cannot open: its path copied (F12.1)
      a.addEventListener('click', () => setTimeout(close, 0));
      el.append(a);
    });
    for (const a of acts || []) {
      const k = acts.indexOf(a), ang = k * 2 * Math.PI / n, sx = Math.sin(ang), cy = Math.cos(ang);
      el.append(h('button', { class: 'btn wheel-item', type: 'button', role: 'menuitem', title: a.title, 'data-act': a.name, style: `--ax: ${clamp(0.5 - sx, 0, 1).toFixed(3)}; --ay: ${((1 + cy) / 2).toFixed(3)}`,
        onclick: () => { close(); a.run(); } }, iconEl(a.icon, 16), h('span', { class: 'wheel-label' }, a.name)));
    }
    if (!n) el.append(h('p', { class: 'wheel-empty' }, 'No shortcuts yet. Links added in the project view show here.'));
    const enter = acts ? h('button', { class: 'btn btn-accent wheel-enter', type: 'button', title: 'Go for a coffee: zoom in and listen (Enter)' }, iconEl('cup', 16), 'Coffee')
      : h('button', { class: 'btn btn-accent wheel-enter', type: 'button', title: 'Step inside ' + p.name + ' (Enter)' }, iconEl('door', 16), 'Enter');
    enter.addEventListener('click', () => step(p.id));
    el.append(enter);
    let take = acts || !OneClick.offered() ? null : OneClick.wheelButton(p, close);
    const takes = () => (take ? [take.b, take.say].filter(Boolean) : []);
    if (take) { el.append(...takes()); OneClick.check(p); }
    $('#overlay').append(el);
    const items = $$('.wheel-item', el);
    const name = $('.wheel-name', el);
    const parts = [...el.children].filter(c => c !== enter && c !== name && !takes().includes(c));
    const off = c => { const r = c.getBoundingClientRect(), o = el.getBoundingClientRect(); return { left: r.left - o.left, right: r.right - o.left, top: r.top - o.top, bottom: r.bottom - o.top }; };
    /* the shortcuts stand on a ring of radius r; given half, the room either side of the middle, each is cut short where
       it would pass it, so those at the sides are cut and those at the top and the bottom keep their room. The name sits
       over the highest piece and Enter under the lowest; what it all spans comes back. */
    const ring = (r, half) => {
      el.style.setProperty('--r', r + 'px');
      items.forEach((a, k) => {
        const ang = k * 2 * Math.PI / n, x = Math.sin(ang) * r, ax = clamp(0.5 - Math.sin(ang), 0, 1);
        a.style.setProperty('--x', Math.round(x) + 'px');
        a.style.setProperty('--y', Math.round(-Math.cos(ang) * r) + 'px');
        const room = Math.min(ax < 1 ? (half - x) / (1 - ax) : Infinity, ax > 0 ? (half + x) / ax : Infinity);
        a.style.maxWidth = half ? Math.max(64, Math.floor(Math.min(216, room))) + 'px' : '';
      });
      const rects = parts.map(off);
      const hi = Math.min(...rects.map(q => q.top)), lo = Math.max(...rects.map(q => q.bottom));
      name.style.top = Math.round(hi - name.offsetHeight - 8) + 'px';
      enter.style.top = Math.round(lo + 10) + 'px';
      if (take) OneClick.beside(enter, take, Math.round(lo + 10));
      const all = [...el.children].map(off);
      return { minX: Math.min(...all.map(q => q.left)), maxX: Math.max(...all.map(q => q.right)),
        minY: Math.min(...all.map(q => q.top)), maxY: Math.max(...all.map(q => q.bottom)) };
    };
    /* then the whole wheel stays inside the map: one wider than the map, as on a phone, stands on a smaller ring with
       shorter labels (0.1.74) */
    const W = $('#mapWrap').clientWidth, H = $('#mapWrap').clientHeight;
    let { minX, maxX, minY, maxY } = ring(R);
    if (maxX - minX > W - 2 * EDGE) ({ minX, maxX, minY, maxY } = ring(R_SMALL, (W - 2 * EDGE) / 2));
    el.style.left = Math.round(clamp(x, EDGE - minX, Math.max(EDGE - minX, W - EDGE - maxX))) + 'px';
    el.style.top = Math.round(clamp(y, EDGE - minY, Math.max(EDGE - minY, H - EDGE - maxY))) + 'px';
    /* its folder's check came in: the button as it is now, in the same place */
    retake = take && (() => {
      const next = OneClick.wheelButton(p, close), had = take.b === document.activeElement;
      if (next.no === take.no) return;
      for (const c of takes()) c.remove();
      take = next; el.append(...takes());
      OneClick.beside(enter, take, parseInt(enter.style.top, 10));
      if (had) take.b.focus();
    });
    el.focus({ preventScroll: true });              // no shortcut picked yet, so Enter steps inside
    el.addEventListener('keydown', e => {
      if (e.key === 'Enter' && document.activeElement === el) { e.preventDefault(); e.stopPropagation(); step(p.id); return; }
      /* each arrow picks what lies its way round the ring, the shortcuts and Enter under them, from the one picked or
         from the middle (UX inspection, F13.2, and F13.4: Enter too); they stepped through the list in order. Down goes
         to Enter, as when it stood alone in the middle, and right from there is Take it from here. */
      const all = [...items, enter, ...(take ? [take.b] : [])], i = all.indexOf(document.activeElement);
      const d = ARROW_DIRS[e.key];
      if (d) {
        e.preventDefault();
        const mid = c => { const r = c.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, c }; }, foot = take ? [enter, take.b] : [];
        const from = i >= 0 ? mid(all[i]) : mid(el), q = toward(all.filter((c, k) => k !== i).map(c => (d === 'd' && foot.includes(c) ? { ...mid(c), x: mid(el).x } : mid(c))), from, d);
        if (q) q.c.focus();
      }
      else if (e.key === 'Tab') { e.preventDefault(); close(); if (!backTo(before)) tabInto($('#map')); }   // back where it was, else the map (F13.4)
    });
    onOutside = e => { if (el && !el.contains(e.target)) close(); };
    setTimeout(() => { if (!el) return; document.addEventListener('pointerdown', onOutside, true); window.addEventListener('wheel', close, { passive: true }); window.addEventListener('resize', close); }, 0);
  }
  /* steps inside, as the Enter button under the status bubble does */
  function step(id) {
    close();
    if (id === 'cafe') Cafe.coffee(); else if (getProject(id)) FullView.open(id);
  }
  function close() {
    if (!el) return false;
    el.remove(); el = retake = null;
    document.removeEventListener('pointerdown', onOutside, true);
    window.removeEventListener('wheel', close); window.removeEventListener('resize', close);
    return true;
  }
  return { open, close, step, tend: () => { if (retake) retake(); }, isOpen: () => !!el, owner: () => el && el.dataset.id };
})();
