ICONS.tail = ['#oooooooooo#', '.#oooooooo#.', '..#oooooo#..', '...#oooo#...', '....#oo#....', '.....##.....'];

function progressRow(p, cls) {
  const pr = progressOf(p);
  const fill = h('i');
  fill.style.width = pr.pct + '%';
  const bar = h('div', { class: 'bar', role: 'progressbar', 'aria-valuemin': '0', 'aria-valuemax': '100', 'aria-valuenow': String(pr.pct), 'aria-label': 'Progress' }, fill);
  return h('div', { class: cls }, bar, h('span', { class: 'pct' }, pr.pct + '%'), pr.manual ? h('span', { class: 'manual-note' }, 'manual') : null);
}
function dueChip(t) {
  const d = dueInfo(t);
  return d ? h('span', { class: 'due ' + (d.tone || '') }, d.text) : null;
}
/* The pin for one open task (Tasks, Round 2, M4), as a small icon button: pressed, it stays in view; otherwise it
   shows while the row is pointed at or has the focus. After a change, the panels that show the task redraw, and the
   focus comes back to the same button. The star is set only in the task panel (0.1.40), so lists stay quiet. With
   chip, as in What is next, a pressed pin says Pinned beside it (0.1.41). */
function markButtons(p, t, cls = '', { chip = false } = {}) {
  if (!isOpenTask(t)) return [];
  const one = (kind, on, label, title, flip) => h('button', {
    class: 'icon-btn task-mark mark-' + kind + (on ? ' on' : '') + (chip ? ' mark-chip' : '') + (cls ? ' ' + cls : ''), type: 'button', 'data-mark': kind, 'data-task': t.id,
    'aria-pressed': String(on), 'aria-label': label, title, html: iconSvg(kind, chip ? 12 : 14, on ? undefined : 'transparent') + (chip && on ? '<span>Pinned</span>' : ''),
    onclick: e => {
      e.stopPropagation();
      const scope = e.currentTarget.closest('[id]'), sid = scope ? scope.id : null;
      flip();
      if (typeof FullView !== 'undefined' && FullView.live()) FullView.render();
      const place = cls ? '.' + cls.split(' ')[0] : '', back = sid && document.getElementById(sid);   // the same place: a task's row and What is next share a pin
      const b = back && ($(`[data-mark="${kind}"][data-task="${t.id}"]${place}`, back) || (place === '.next-mark' ? $(`[data-mark="${kind}"]${place}`, back) : null));   // What is next may show another task now
      if (b) b.focus();
    },
  });
  const pin = isPinned(p, t);
  return [
    one('pin', pin, (pin ? 'Unpin: ' : 'Pin as next: ') + t.text, pin ? 'Pinned: it comes first in What is next. Click to unpin.' : 'Pin it: it comes first in What is next and the status card',
      () => setPin(p, t, !pin)),
  ];
}
/* The hollow mark (Shifts UX, Round 1, C2, and Round 2, C1): an open task with no shift shows it where its mark would
   be, in the project view's rows, What is next and All tasks' rows. A click opens the three-part pick by it; pick(id)
   sets the shift, for the place to redraw and move the focus on. */
function shiftHollow(p, t, pick, cls = '') {
  if (!isOpenTask(t) || t.shift) return null;
  return h('button', { class: 'shift-mark none' + (cls ? ' ' + cls : ''), type: 'button', 'data-task': t.id, 'aria-haspopup': 'dialog', 'aria-expanded': 'false',
    'aria-label': 'Give it a shift: ' + t.text, title: 'No shift yet. Click to give it one',
    onclick: e => { e.stopPropagation(); ShiftPick.toggle(e.currentTarget, pick); } }, iconEl('shiftNone', 12));
}
/* The pick a hollow mark opens: "Give it a shift" over the three, under the mark (over it near the window's foot), its
   right edge on the mark's. The arrow keys move along it; Esc, a phone's back, a click elsewhere, scrolling or resizing
   close it with nothing set, the focus back on the mark. Opened from a shift's own mark (All tasks' full mark, since the
   UX inspection's F9.5: "A shift given by mistake cannot be changed from the list"), it says "Change its shift", the one
   it has filled and focused, a click on it taking it off, as in the task panel. */
const ShiftPick = (() => {
  let pop = null, owner = null;
  function open(btn, pick, on = '') {
    close();
    owner = btn; btn.setAttribute('aria-expanded', 'true');
    const said = on ? 'Change its shift' : 'Give it a shift';
    pop = h('div', { class: 'shift-pop', role: 'dialog', 'aria-label': said }, h('span', { class: 'lbl' }, said),
      shiftPick(on, id => { close(); pick(id); }, { label: said }));
    pop.addEventListener('keydown', e => {
      const bs = $$('.sp-b', pop), i = bs.indexOf(document.activeElement);
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); e.stopPropagation(); bs[(i + (e.key === 'ArrowRight' ? 1 : bs.length - 1)) % bs.length].focus(); }
      else if (e.key === 'ArrowUp' || e.key === 'ArrowDown') { e.preventDefault(); e.stopPropagation(); }
      else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(true); }
    });
    pop.addEventListener('focusout', e => { const to = e.relatedTarget; if (pop && to && !pop.contains(to) && to !== owner) close(); });   // a click on its mark closes it itself
    document.body.append(pop);
    place();
    ($('.sp-b.on', pop) || $('.sp-b', pop)).focus({ preventScroll: true });
    document.addEventListener('pointerdown', outside, true);
    window.addEventListener('scroll', onScroll, true); window.addEventListener('resize', onScroll);
  }
  function place() {
    const r = owner.getBoundingClientRect(), w = pop.offsetWidth, ht = pop.offsetHeight;
    const left = clamp(r.right - w, 8, Math.max(8, innerWidth - w - 8));
    const top = r.bottom + 6 + ht > innerHeight - 8 && r.top - ht - 6 >= 8 ? r.top - ht - 6 : r.bottom + 6;
    pop.style.left = Math.round(left) + 'px'; pop.style.top = Math.round(top) + 'px';
  }
  function outside(e) { if (pop && !pop.contains(e.target) && !(owner && owner.contains(e.target))) close(); }
  function onScroll(e) { if (e && e.type === 'scroll' && pop && pop.contains(e.target)) return; close(); }
  function close(refocus) {
    if (!pop) return false;
    pop.remove(); pop = null;
    document.removeEventListener('pointerdown', outside, true);
    window.removeEventListener('scroll', onScroll, true); window.removeEventListener('resize', onScroll);
    if (owner) { owner.setAttribute('aria-expanded', 'false'); if (refocus && owner.isConnected) owner.focus(); }
    owner = null;
    return true;
  }
  const toggle = (btn, pick, on = '') => { if (owner === btn) close(true); else open(btn, pick, on); };
  return { toggle, close, isOpen: () => !!pop };
})();
function metaRow(p) {
  const bits = [];
  const dl = deadlineInfo(p.deadline);
  if (dl) bits.push(h('span', { class: dl.tone || null }, dl.text));
  bits.push(h('span', null, 'Updated ' + relAgo(p.updatedAt)));
  return h('p', { class: 'meta' }, bits);
}

const Bubble = (() => {
  let el, enter, tail = null, openId = null;
  /* How far the card's top sits from its building's, once you flip its leader's pages (1.0.37): the card stands on its
     building by its foot, so a longer or shorter page moved its head, arrows and all, up or down under the pointer. From
     the first flip its top stays, the page growing down or ending higher, until the card opens again. */
  let lift = null, topNow = null;
  let shownIds = new Set();
  const ticking = new Map();
  const was = new Map();                    // a ticked repeat's date and state before the tick, for unticking it

  function init() {
    el = $('#bubble'); enter = $('#enterBtn');
    $('#doorIcon').innerHTML = iconSvg('door', 20, '#FFC2DD');
    enter.addEventListener('click', () => { if (openId === 'cafe') Cafe.coffee(); else if (openId) FullView.open(openId); });
  }
  function clearTicks() { for (const t of ticking.values()) clearTimeout(t); ticking.clear(); }
  /* The status card and a speech card at the map's top left never share the map (UX inspection, F1.1): selecting a
     building minimizes the one that speaks, Gus's, Proxima's or a leader's, its pages waiting in News. Until 0.2.18 a
     click on a row of Gus's report opened the card under his, which hid its title and the start of every task. */
  function minimizeSpeech() {
    if (typeof Gus !== 'undefined' && Gus.isSaying()) Gus.hush();
    if (typeof Proxima !== 'undefined' && Proxima.isSaying()) Proxima.hush();
    if (typeof News !== 'undefined') News.hide();
  }
  function open(id) {
    const was = openId;
    minimizeSpeech();
    if (openId !== id) { shownIds = new Set(); clearTicks(); }
    openId = id; lift = null;
    if (was && was !== id) News.release(was);               // the news the last card held, read
    el.hidden = false; enter.hidden = false;
    el.classList.remove('show');
    if (was !== id) el.scrollTop = 0;
    render(false); position();
    requestAnimationFrame(() => el.classList.add('show'));
  }
  function close() {
    const was = openId;
    openId = null; clearTicks();
    el.hidden = true; enter.hidden = true; el.classList.remove('show');
    News.release(was);
  }
  function refresh() {
    if (!openId) return;
    if (!getBuilding(openId)) { close(); return; }
    render(false); position();
  }
  function keepTop() {
    const a = openId && lift == null && topNow != null ? MapView.anchors(openId) : null;
    if (a) lift = topNow - a.topY;
  }
  function height() { return el && !el.hidden ? el.offsetHeight : 0; }
  /* Opened by a tap (0.1.74), the card lets taps through to the map for a moment, so a second tap of a double tap
     reaches the building under it, as nothing can mean to tap a card that was not there yet. */
  let throughT = 0;
  function letThrough(ms) {
    if (!el) return;
    el.style.pointerEvents = 'none';
    clearTimeout(throughT);
    throughT = setTimeout(() => { el.style.pointerEvents = ''; }, ms);
  }
  /* The card's top: under the Menu button while it shows, on a phone (0.1.74), so the button never covers its name. */
  function topRoom() {
    const t = $('#menuToggle');
    return t && t.offsetParent ? t.offsetTop + t.offsetHeight + 8 : 12;
  }

  function tick(p, t, checked, li) {
    /* ticks from the bubble count in Activity and the week too; a repeat moves on to its next date (R4) */
    if (checked) { const w = tickTask(p, t); if (t.repeat) { was.set(t.id, w); repeatToast(p, t, w); } }
    else { untickTask(p, t, was.get(t.id)); was.delete(t.id); }
    clearTimeout(ticking.get(t.id)); ticking.delete(t.id);
    if (checked) {
      /* the ticked line stays struck through for a moment, then the next one slides up */
      ticking.set(t.id, setTimeout(() => {
        ticking.delete(t.id);
        if (openId === p.id) { render(true); position(); }
      }, reducedMotion() ? 0 : 750));
    }
    if (li) li.classList.toggle('ticked', checked);
    p.updatedAt = Date.now();
    persistSoon(); MapView.invalidate(); Menu.refresh();
    const prog = $('.b-prog', el), meta = $('.meta', el);
    if (prog) prog.replaceWith(progressRow(p, 'b-prog'));
    if (meta) meta.replaceWith(metaRow(p));
  }

  /* Enter under a building's card; Coffee under the cafe's, which has no inside (Leaders' Hangout, Round 2, A1b: "like
     Enter but maybe it has a coffee icon"). */
  function dress(cafe) {
    if (enter.dataset.for === (cafe ? 'cafe' : '')) return;
    enter.dataset.for = cafe ? 'cafe' : '';
    $('#doorIcon').innerHTML = iconSvg(cafe ? 'cup' : 'door', 20, '#FFC2DD');
    enter.lastChild.textContent = cafe ? 'Coffee' : 'Enter';
    enter.title = cafe ? 'Go for a coffee: zoom in and listen' : '';
  }
  function render(animateNew) {
    const p = getProject(openId);
    dress(!p && openId === 'cafe');
    if (!p && openId === 'cafe' && getBuilding('cafe')) { tail = Cafe.card(el); return; }
    if (!p) return;
    const focusId = document.activeElement && el.contains(document.activeElement) ? (document.activeElement.closest('li') || {}).dataset?.id : null;
    const a = document.activeElement, keep = a && el.contains(a) && a.id ? { id: a.id, at: typeof a.selectionStart === 'number' ? a.selectionStart : null } : null;
    const { list: visible, current } = bubbleTodos(p, BUBBLE_TODOS, new Set(ticking.keys()));
    const openCount = openTasks(p).length;
    const moreCount = openCount - visible.filter(t => isOpenTask(t)).length;
    const waiting = waitingTasks(p);

    const kids = [
      h('button', { class: 'icon-btn b-close', type: 'button', 'aria-label': 'Close status', html: iconSvg('close', 16), onclick: () => MapView.deselect() }),
      h('h2', { class: 'b-title', dir: 'auto' }, p.name),
      Leaders.statusLine(p),                                   // who leads it (0.1.51, L1), and what it says (0.1.59): its news and Claude's
      typeof Attack !== 'undefined' ? Attack.cardButton(p) : null,        // while the building is under attack, opens its attack
    ];
    const urg = urgencyOf(p);
    if (urg.color) kids.push(h('p', { class: 'b-urg ' + urg.color }, h('span', { class: 'b-urg-dot', 'aria-hidden': 'true' }),
      h('span', null, (urg.color === 'red' ? 'Red: ' : 'Yellow: ') + urg.reasons.join('. ') + '.')));
    if (current && current.ms) kids.push(h('p', { class: 'b-ms' }, 'Milestone: ', h('bdi', null, current.ms.name)));
    if (visible.length) {
      const ul = h('ul', { class: 'b-todos', 'aria-label': 'Next tasks' });
      for (const t of visible) {
        const cls = [ticking.has(t.id) ? 'ticked' : '', animateNew && !shownIds.has(t.id) ? 'slide-in' : ''].join(' ').trim() || null;
        const li = h('li', { class: cls, 'data-id': t.id });
        /* one line: the square ticks it, the text opens it, the copy button sits at the end */
        li.append(
          h('input', { type: 'checkbox', class: 'cb', checked: t.done || ticking.has(t.id), 'aria-label': 'Done: ' + t.text, onchange: e => tick(p, t, e.target.checked, li) }),
          h('button', { class: 'txt b-task', type: 'button', dir: 'auto', title: 'Open this task', onclick: () => FullView.openTask(p.id, t.id) }, t.text, dueChip(t) ? ' ' : null, dueChip(t),
            t.repeat ? h('span', { class: 'repeat-mark', title: 'Repeats: ' + repeatText(t.repeat), 'aria-label': 'Repeats: ' + repeatText(t.repeat), html: iconSvg('repeat', 12) }) : null,
            shiftTag(t, 'b-shift')),                          // its small mark; no hollow mark here (Shifts UX, Round 2, C1)
          ...[ticking.has(t.id) ? null : Rounds.hatButton(p, t, 'b-round'), ticking.has(t.id) ? null : mockMark(t), ticking.has(t.id) ? null : leftMark(t, { full: false })].filter(Boolean),   // its wizard round (0.1.55), and work on a branch (1.0.21)
          ...(ticking.has(t.id) ? [] : markButtons(p, t, 'b-mark')),
          h('button', { class: 'icon-btn b-copy', type: 'button', 'aria-label': 'Copy this task for Claude', title: 'Copy this task for Claude', html: iconSvg('copy', 14), onclick: () => copyTask(p, t) }));
        ul.append(li);
      }
      kids.push(ul);
    } else {
      kids.push(h('p', { class: 'b-empty' }, !p.todos.length ? 'No tasks yet. Add one with + Task, or enter the building.' : waiting.length
        ? 'Nothing open now. ' + (waiting.length === 1 ? backLine(waiting[0]) : plural(waiting.length, 'repeat comes', 'repeats come') + ' back from ' + backWhen(waiting[0]) + '.')
        : 'All tasks are done.'));
    }
    shownIds = new Set(visible.map(t => t.id));
    if (moreCount > 0) kids.push(h('p', { class: 'b-more' }, moreCount === 1 ? '1 more open task inside' : moreCount + ' more open tasks inside'));
    /* No add field (0.1.76, The City on a Phone, Round 2, A3: "you don't add tasks from here"): a task is added with
       + Task, Enter on the map or T, on the line over the map, or inside the building. It had one from 0.1.42. */
    kids.push(progressRow(p, 'b-prog'));
    kids.push(metaRow(p));
    kids.push(h('div', { class: 'b-actions' },
      h('button', { class: 'btn btn-quiet btn-small b-status', type: 'button', title: 'Copies this project\u2019s full status for a Claude chat', onclick: () => copyProjectStatus(p) }, iconEl('copy', 14), 'Copy status'),
      p.urgency.system !== 'none' && !asleep(p) ? h('button', { class: 'btn btn-small b-worked', type: 'button', title: 'Counts as finishing a task, for ' + urgencyName(p), onclick: () => {
        iWorked(p); changed(p); render(false); position(); FullView.render();
        toast('Checked in. ' + (p.urgency.system === 'finish' ? 'Work until finished stays yellow for 24 hours.' : 'No bubble until ' + (p.urgency.days === 1 ? 'tomorrow at this time.' : p.urgency.days + ' days from now.')));
      } }, 'I worked!') : null));
    tail = h('span', { class: 'tail', 'aria-hidden': 'true', html: iconSvg('tail', 24) });
    tail.style.color = 'var(--edge)';
    tail.style.setProperty('--ic-o', 'var(--paper)');
    kids.push(tail);
    const sc = el.scrollTop;                                                 // a tall card keeps its place when drawn again (0.1.95)
    el.replaceChildren(...kids.filter(Boolean));
    el.scrollTop = sc;
    if (focusId) { const cb = $(`li[data-id="${focusId}"] .cb`, el); if (cb) cb.focus(); }
    else keepFocus(keep);                                                    // a reply being typed, or a topic's arrow (0.1.94)
    if (typeof ClaudeWork !== 'undefined') ClaudeWork.markSeen(p.id);
  }

  function position() {
    if (!openId || !el) return;
    const hide = MapView.moving() || FullView.shows(openId);   // the project view already shows this project
    el.style.visibility = hide ? 'hidden' : '';
    enter.style.visibility = hide ? 'hidden' : '';
    if (hide) return;
    const a = MapView.anchors(openId); if (!a) return;
    const wrap = $('#mapWrap');
    const W = wrap.clientWidth;
    /* a card taller than the map scrolls, its tail hidden, so its tasks and buttons stay in reach (0.1.95); it stops
       short of the map's buttons by Enter's height, so Enter always fits under it (1.0.1, Enter Never on the Side,
       Round 1, E1) */
    const tools = $('.map-tools'), foot = tools && tools.offsetParent ? tools.offsetTop - 8 : wrap.clientHeight;
    const floor = Math.min(wrap.clientHeight, foot), ew = enter.offsetWidth, eh = enter.offsetHeight;
    const kept = lift == null ? null : Math.max(topRoom(), a.topY + lift);
    const room = Math.max(160, floor - (kept == null ? topRoom() : kept) - 12 - eh - 8);
    const tall = el.scrollHeight > room, turned = tall !== el.classList.contains('tall');
    el.classList.toggle('tall', tall);
    el.style.maxHeight = tall ? room + 'px' : '';
    if (tall || turned) {                                    // its scrollbar takes its room from the card's edge, never from what it holds (1.0.37); on each page, as a card just short of scrolling turns tall with no bar
      el.style.paddingRight = '';
      const bar = tall ? el.offsetWidth - el.clientWidth : 0;
      if (bar) el.style.paddingRight = Math.max(3, parseFloat(getComputedStyle(el).paddingRight) - bar) + 'px';
    }
    const bw = el.offsetWidth, bh = el.offsetHeight;
    const left = clamp(a.topX - bw / 2, 12, Math.max(12, W - bw - 12));
    const top = topNow = kept == null ? Math.max(topRoom(), a.topY - bh - 20) : kept;
    el.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`;
    if (tail) tail.style.left = Math.round(clamp(a.topX - left, 24, bw - 24) - 12) + 'px';
    /* Enter at the building's door while the door is in the map and clear of the card; else right under the card, below
       the door as far as the card's width allows (1.0.1, Enter Never on the Side, Round 1, E1: "the enter button should
       not appear on the side"). Until 1.0.0 a card over the door put Enter beside it with no room under, and a door
       below the window pushed it up onto the card's foot. */
    let ex = a.baseX - ew / 2, ey = a.baseY + 12;
    const onCard = ex < left + bw + 6 && ex + ew > left - 6 && ey < top + bh + 6 && ey + eh > top - 6;
    const inMap = ex >= 8 && ex + ew <= W - 8 && ey >= 8 && ey + eh <= floor;
    if (onCard || !inMap) { ex = clamp(ex, left, left + bw - ew); ey = top + bh + 8; }
    /* inside the window and above the map's bar, wherever the card is (UX inspection, X9): it fell under the bar on a
       fresh city's first click, and below the window at 4x */
    ex = clamp(ex, 8, Math.max(8, W - ew - 8)); ey = clamp(ey, 8, Math.max(8, floor - eh));
    enter.style.transform = `translate(${Math.round(ex)}px, ${Math.round(ey)}px)`;
  }

  return { init, open, close, refresh, position, height, keepTop, letThrough, isOpen: () => !!openId, openId: () => openId };
})();

const Confirm = (() => {
  let back = null, resolver = null, prevFocus = null;
  function ask({ title, body, confirm = 'Confirm', danger = false }) {
    if (back) done(false);
    return new Promise(resolve => {
      prevFocus = document.activeElement;
      resolver = resolve;
      const no = h('button', { class: 'btn', type: 'button', onclick: () => done(false) }, 'Cancel');
      const yes = h('button', { class: 'btn ' + (danger ? 'btn-danger' : 'btn-accent'), type: 'button', onclick: () => done(true) }, confirm);
      const m = h('div', { class: 'modal small', role: 'alertdialog', 'aria-modal': 'true', 'aria-labelledby': 'cfTitle', 'aria-describedby': 'cfBody' },
        h('h2', { id: 'cfTitle', class: 'fv-title' }, title),
        h('p', { id: 'cfBody', class: 'confirm-body' }, body),
        h('div', { class: 'confirm-actions' }, no, yes));
      m.addEventListener('keydown', e => { if (e.key === 'Tab') { e.preventDefault(); (document.activeElement === yes ? no : yes).focus(); } });
      back = h('div', { class: 'backdrop top' }, m);
      back.addEventListener('mousedown', e => { if (e.target === back) done(false); });
      document.body.append(back);
      requestAnimationFrame(() => { if (back) no.focus(); });  // not during the key press that opened it
    });
  }
  function done(v) {
    if (!back) return;
    back.remove(); back = null;
    const r = resolver; resolver = null;
    if (prevFocus && document.contains(prevFocus)) prevFocus.focus();
    if (r) r(v);
  }
  return { ask, isOpen: () => !!back, cancel: () => done(false) };
})();

/* A plain centered panel: used by Proxima's reports, and since 0.1.68 to read what Claude sent (cls 'cr', a smaller one).
   Since 0.3.34 a task's description in full ('desc-full'): `above`, a line over its title, `actions`, buttons beside its
   x, and `onClose`, called however it closes. */
const Panel = (() => {
  let back = null, prevFocus = null, onClosed = null;
  function open(titleText, bodyNodes, cls = '', { above = null, actions = [], onClose = null } = {}) {
    close();
    prevFocus = placeOf();
    const title = h('h2', { id: 'pnTitle', class: 'fv-title', dir: 'auto' }, titleText);
    const m = h('div', { class: 'modal panel' + (cls ? ' ' + cls : ''), role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': 'pnTitle', tabindex: '-1' },
      h('header', { class: 'fv-head' },
        above ? h('div', { class: 'fv-head-text' }, above, title) : title,
        h('div', { class: 'fv-actions' }, ...actions, h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'Close', html: iconSvg('close', 18), onclick: close }))),
      bodyNodes);
    onClosed = onClose;
    back = h('div', { class: 'backdrop' }, m);
    back.addEventListener('mousedown', e => { if (e.target === back) close(); });
    trapTab(m);                                              // Tab goes round inside it, as Confirm's does (X4)
    document.body.append(back);
    m.focus();
  }
  function close() {
    if (!back) return;
    back.remove(); back = null;
    const done = onClosed; onClosed = null;
    if (done) done();                                       // before the focus goes back: the caller may draw again first
    const pl = prevFocus; prevFocus = null;
    if (pl && pl.el.isConnected) pl.el.focus();
    focusBack(pl);                                          // drawn again by the caller (Load plan or tasks): found again (X3)
  }
  return { open, close, isOpen: () => !!back };
})();
