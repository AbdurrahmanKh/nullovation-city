'use strict';

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  if (attrs) {
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k === 'text') e.textContent = v;
      else if (k === 'html') e.innerHTML = v;
      else if (k.startsWith('on') && typeof v === 'function') e.addEventListener(k.slice(2), v);
      else if (k === 'value') e.value = v;
      else if (k === 'checked') e.checked = !!v;
      else if (v === true) e.setAttribute(k, '');
      else e.setAttribute(k, v);
    }
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    e.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return e;
}

/* The nearest box that scrolls, el itself or round it, with more than fits (UX inspection, F5.2 and F7.1), or null. */
function scrollerOf(el) {
  for (let e = el; e && e !== document.body; e = e.parentElement) {
    const o = getComputedStyle(e).overflowY;
    if ((o === 'auto' || o === 'scroll') && e.scrollHeight > e.clientHeight) return e;
  }
  return null;
}

/* The point nearest that way on screen (UX inspection, F3.1 and F13.2): from {x, y}, among points [{ x, y }], the one
   in direction d ('l', 'r', 'u' or 'd') with the least distance along plus twice the distance across; null with none.
   Planting's aim and the shortcut wheel's arrows use it. */
const ARROW_DIRS = { ArrowLeft: 'l', ArrowRight: 'r', ArrowUp: 'u', ArrowDown: 'd' };
function toward(points, from, d) {
  const [dx, dy] = { l: [-1, 0], r: [1, 0], u: [0, -1], d: [0, 1] }[d];
  let best = null, bk = Infinity;
  for (const pt of points) {
    const along = (pt.x - from.x) * dx + (pt.y - from.y) * dy, across = Math.abs((pt.x - from.x) * dy - (pt.y - from.y) * dx);
    if (along <= 1) continue;                                // only what lies that way
    const k = along + 2 * across;
    if (k < bk) { bk = k; best = pt; }
  }
  return best;
}

/* The city's shared keyboard pieces (UX inspection, X4, F6.7 and F12.9). A popup keeps Tab going round inside it, as
   Confirm's does; a list or a grid of choices moves with the arrow keys the way they point (`toward`). */
const TABBABLE = 'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])';
function trapTab(el) {
  el.addEventListener('keydown', e => {
    if (e.key !== 'Tab') return;
    const f = [...el.querySelectorAll(TABBABLE)].filter(x => !x.disabled && x.offsetParent !== null);
    if (!f.length) return;
    const i = f.indexOf(document.activeElement);
    if (e.shiftKey ? i <= 0 : (i < 0 || i === f.length - 1)) { e.preventDefault(); (e.shiftKey ? f[f.length - 1] : f[0]).focus(); }
  });
}
function arrowKeys(box, sel) {
  box.addEventListener('keydown', e => {
    const d = ARROW_DIRS[e.key];
    if (!d || e.altKey || e.ctrlKey || e.metaKey) return;
    const items = [...box.querySelectorAll(sel)].filter(x => x.offsetParent !== null), i = items.indexOf(document.activeElement);
    if (i < 0) return;
    e.preventDefault(); e.stopPropagation();
    const mid = c => { const r = c.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, c }; };
    const q = toward(items.filter(c => c !== items[i]).map(mid), mid(items[i]), d);
    if (q) q.c.focus();
  });
}

/* The next Tab stop (UX inspection, F4.8): a card opened from the keyboard away from the focus takes the focus itself,
   its box focused without a scroll, so the next Tab is its first control rather than whatever follows the old focus. */
function tabInto(el) {
  if (!el) return;
  if (!el.hasAttribute('tabindex')) el.tabIndex = -1;
  el.focus({ preventScroll: true });
}

/* Words about a key a phone has not got, such as Esc (0.1.74): the stylesheet hides them on a touch screen. */
const kbOnly = text => h('span', { class: 'kb-only' }, text);
/* Words for a mouse and for a finger, the one shown that fits the screen (UX inspection, X14). */
const byHand = (mouse, touch) => [h('span', { class: 'mouse-only' }, mouse), h('span', { class: 'touch-only' }, touch)];

const uid = (p = 'id') => p + '_' + Math.random().toString(36).slice(2, 8) + Date.now().toString(36).slice(-5);

function hashStr(s) {
  let x = 2166136261;
  for (let i = 0; i < s.length; i++) { x ^= s.charCodeAt(i); x = Math.imul(x, 16777619); }
  return x >>> 0;
}
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const easeOut = t => 1 - Math.pow(1 - t, 3);
/* The system's reduced motion, read live from one query: the map asks every time it draws a building, so the query is
   made once (0.1.85), where making it each time cost a tenth of a millisecond a frame. */
const reducedMotion = (() => { const q = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null; return () => !!(q && q.matches); })();
/* A narrow window, or a phone on its side (0.1.74): the side bar is a drawer there, as the stylesheet's small screens say. */
const NARROW_SCREEN = '(max-width: 760px), (max-height: 520px) and (pointer: coarse)';
const narrowScreen = () => !!(window.matchMedia && window.matchMedia(NARROW_SCREEN).matches);
/* A touch screen with no mouse to point, a phone or a tablet (0.1.75): Copy only in Open in Claude, back closing what is
   open, and the zoom counted in screen pixels. */
const touchScreen = () => !!(window.matchMedia && window.matchMedia('(hover: none) and (pointer: coarse)').matches);

function debounce(fn, ms) {
  let t = null, args = [];
  const d = (...a) => { args = a; clearTimeout(t); t = setTimeout(() => { t = null; fn(...args); }, ms); };
  d.flush = () => { if (t) { clearTimeout(t); t = null; fn(...args); } };
  return d;
}

/* ---------- dates ---------- */
const DAY = 86400000;
function startOfDay(ts) { const d = new Date(ts); d.setHours(0, 0, 0, 0); return d.getTime(); }
function fmtDate(ts) {
  const d = new Date(ts), now = new Date();
  const opts = { day: 'numeric', month: 'short' };
  if (d.getFullYear() !== now.getFullYear()) opts.year = 'numeric';
  return d.toLocaleDateString('en-GB', opts);
}
function fmtStamp(ts) {
  const d = new Date(ts);
  return fmtDate(ts) + ', ' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
}
function daysBetween(a, b) { return Math.round((startOfDay(b) - startOfDay(a)) / DAY); }
/* The focus back on an element drawn again, found by its id, a field's caret where it was (0.1.94). */
function keepFocus(keep) {
  if (!keep) return;
  const el = document.getElementById(keep.id);
  if (!el) return;
  el.focus({ preventScroll: true });
  if (keep.at != null && typeof el.setSelectionRange === 'function') { const n = Math.min(keep.at, el.value.length); try { el.setSelectionRange(n, n); } catch (e) { /* not a text field */ } }
}
function relAgo(ts, now = Date.now()) {
  const s = Math.max(0, (now - ts) / 1000);
  if (s < 60) return 'just now';
  const m = Math.floor(s / 60);
  if (m < 60) return m === 1 ? '1 minute ago' : m + ' minutes ago';
  const hr = Math.floor(m / 60);
  if (hr < 24) return hr === 1 ? '1 hour ago' : hr + ' hours ago';
  const days = daysBetween(ts, now);
  if (days <= 1) return 'yesterday';
  if (days < 45) return days + ' days ago';
  return 'on ' + fmtDate(ts);
}
const weekdayOf = s => new Date(parseYmd(s)).toLocaleDateString('en-GB', { weekday: 'short' });   // 'Fri', for a YYYY-MM-DD
function parseYmd(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || '');
  if (!m) return null;
  return new Date(+m[1], +m[2] - 1, +m[3]).getTime();
}
function ymd(ts = Date.now()) {
  const d = new Date(ts);
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
}
function deadlineInfo(s, now = Date.now()) {
  const due = parseYmd(s);
  if (due == null) return null;
  const diff = daysBetween(now, due);
  if (diff === 0) return { text: 'Due today', tone: 'soon' };
  if (diff === 1) return { text: 'Due tomorrow', tone: 'soon' };
  if (diff > 1) return { text: 'Due ' + fmtDate(due) + ', in ' + diff + ' days', tone: diff <= 3 ? 'soon' : '' };
  const o = -diff;
  return { text: 'Due ' + fmtDate(due) + ', ' + (o === 1 ? '1 day' : o + ' days') + ' overdue', tone: 'late' };
}

/* ---------- search ---------- */
function norm(s) {
  return String(s || '').toLowerCase()
    .replace(/[\u064B-\u065F\u0670\u0640]/g, '')
    .replace(/[\u0623\u0625\u0622\u0671]/g, '\u0627')
    .replace(/\u0649/g, '\u064A')
    .replace(/\u0629/g, '\u0647')
    .replace(/\u0624/g, '\u0648')
    .replace(/\u0626/g, '\u064A')
    .trim();
}

/* ---------- files ---------- */
function readAsDataURL(file) {
  return new Promise((resolve, reject) => {
    const r = new FileReader();
    r.onload = () => resolve(r.result);
    r.onerror = () => reject(r.error);
    r.readAsDataURL(file);
  });
}
function loadImage(src) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error('Image failed to load'));
    img.src = src;
  });
}

/* A speech bubble at the map's top left (0.1.57): with its face at 100 px, a bubble squeezed into a narrow space, such as
   the strip of map beside the project view, puts its words under the face rather than in a thin column beside it. */
const SAY_NARROW = 360;
function fitSay(box) {
  const parent = box && box.offsetParent;
  if (!parent) return;
  const face = $('.gus-face, .ld-face', box), small = face ? 100 - face.offsetWidth : 0;   // a smaller face leaves the words more room
  box.classList.toggle('narrow', parent.clientWidth - box.offsetLeft - 22 < SAY_NARROW - small);
}
/* A speech bubble's face: 100 px, and 64 px on a small screen (0.1.75, L2), so a phone keeps the words beside it. */
const sayFace = () => (narrowScreen() ? 64 : 100);
function downloadBlob(blob, name) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = name;
  document.body.append(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
}
const slug = s => (String(s || '').toLowerCase().replace(/[^a-z0-9\u0600-\u06ff]+/g, '-').replace(/^-+|-+$/g, '') || 'project').slice(0, 60);

/* ---------- toast ---------- */
/* An action, such as Undo, adds a button and keeps the toast up longer; a list of them adds a button each. `lead`
   puts something before the words: a leader's face and name, when a leader says it (0.1.56). */
const toast = (() => {
  let t = null;
  /* stay: it stays until closed, with a close button (UX inspection, F8.16, a hint read once) */
  return (msg, kind = '', action = null, { lead = null, stay = false } = {}) => {
    const el = $('#toast'), acts = (Array.isArray(action) ? action : [action]).filter(Boolean);
    el.textContent = '';
    if (lead) el.append(lead, h('span', { class: 'toast-msg', dir: 'auto' }, msg));
    else el.textContent = msg;
    const hide = () => { clearTimeout(t); el.className = 'toast' + (kind ? ' ' + kind : ''); };
    for (const a of acts) el.append(lead ? '' : ' ', h('button', { class: 'toast-act', type: 'button', onclick: () => { hide(); a.run(); } }, a.label));
    if (stay) el.append(' ', h('button', { class: 'icon-btn toast-close', type: 'button', 'aria-label': 'Close', title: 'Close', html: iconSvg('close', 12), onclick: hide }));
    el.className = 'toast show' + (kind ? ' ' + kind : '') + (acts.length || stay ? ' has-act' : '') + (lead ? ' has-lead' : '');
    clearTimeout(t);
    if (!stay) t = setTimeout(hide, kind === 'error' || acts.length ? 6000 : 3200);
  };
})();

const plural = (n, one, many) => n + ' ' + (n === 1 ? one : many);
