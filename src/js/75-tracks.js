/* An attack as tracks (his task "Show an attack as tracks, to see where its hours went"; Attack UX: Creative, Round 1, A1):
   a line for each task over the hours, in the color of what it was at, so a slow attack says why. A merged task drops into
   the branch it went into, one you let go of ends at a mark, and over the lines it says how long each thing took in all.
   The stretches are the T3 watcher's (track in t3/watch.json, readTrack in 20-model.js); the Attack panel gives the rows,
   their order and what their ends say (tracksEl in 75-attack.js). */
const Tracks = (() => {
  const ROW = 30, MIN = 60e3, cap = x => x.charAt(0).toUpperCase() + x.slice(1);
  /* letter -> its class, what it is while it lasts, and what it was, in the order the totals stand in */
  const KINDS = { w: ['work', 'Claude at work', 'Claude at work'], t: ['tests', 'its tests', 'Its tests'], h: ['him', 'waiting for you', 'Waited for you'], l: ['line', 'waiting its turn', 'Waited its turn'],
    r: ['review', 'being reviewed', 'Reviewed by a second Claude'], y: ['try', 'trying it out', 'Tried with what was merged, its tests too'], m: ['merge', 'merging', 'Merging'], f: ['full', 'the full tests', 'The full tests, then the push'], u: ['usage', 'out of usage', 'Out of usage'] };
  const OFF = 'Nothing ran: T3 or this PC was off';
  /* A track as stretches, [letter, from, to]; the one it is at lasts until end. */
  function stretches(track, end) {
    if (!track) return [];
    let t = track.at;
    const out = [];
    for (const bit of track.s.split(' ')) {
      const from = t, open = bit.length < 2;
      t = open ? Math.max(t, end) : t + Number(bit.slice(1)) * 1000;
      if (Math.min(t, end) > from) out.push([bit[0], from, Math.min(t, end)]);
      if (open) break;
    }
    return out;
  }
  function long(ms) { const m = Math.max(1, Math.round(ms / MIN)); return m < 60 ? m + ' min' : Math.floor(m / 60) + ' h' + (m % 60 && m < 1200 ? ' ' + (m % 60) + ' min' : ''); }
  /* The hours along the top: at most seven, on round times counted from midnight, a day where one starts. */
  function hours(from, to) {
    const step = ([5, 10, 15, 30, 60, 120, 180, 240, 360, 720, 1440, 2880, 7200].find(m => (to - from) / (m * MIN) <= 7) || 14400) * MIN, out = [], edge = (to - from) * 0.02;
    for (let t = startOfDay(from); t < to - edge; t += step) if (t > from + edge) {
      const d = new Date(t), day = step >= 1440 * MIN || (!d.getHours() && !d.getMinutes() && to - from > 24 * 60 * MIN);
      out.push([t, day ? fmtDate(t) : d.getMinutes() ? fmtTime(t).slice(0, -3) : fmtTime(t).replace(':00', '')]);
    }
    return out;
  }
  const ROCKET = '<svg viewBox="0 0 9 15" width="18" height="30" shape-rendering="crispEdges"><path fill="#2B2542" d="M4 0h1v1h1v2h1v5h1v1h1v3H7v-1H6v1H3v-1H2v1H0V9h1V8h1V3h1V1h1z"/><path fill="#FFF4E2" d="M4 1h1v2h1v7H3V3h1z"/><path fill="#E8195A" d="M4 1h1v1H4zM3 3h3v1H3zM1 9h1v2H1zM7 9h1v2H7z"/><path fill="#8EC8FF" d="M4 5h1v2H4z"/><path fill="#FFC94D" d="M3 12h3v1H3zM4 13h1v2H4z"/></svg>';
  function totals(all) { const sum = {}; for (const [k, from, to] of all) if (KINDS[k]) sum[k] = (sum[k] || 0) + to - from; return Object.keys(KINDS).filter(k => sum[k] >= 0.8 * MIN).map(k => [k, long(sum[k])]); }
  /* o: rows, each { key, title, t (its task, or null), segs, in or out (when it merged, or was let go of), version, end };
     finish: the last step's stretches; pushed: when it was; from and now: its hours; over: nothing of it is at work; base:
     the branch it merges into; mainEnd: what its row's end says while the last step needs you; open(row): its task. */
  function el(o) {
    const { rows, finish, over } = o, n = rows.length, begun = [...rows.flatMap(r => r.segs), ...finish].map(s => s[1]);
    const from = Math.min(o.from, ...begun), last = Math.max(o.now, from + 40 * MIN), to = from + (last - from) * (over ? 1.03 : 1.045);
    const X = t => (Math.min(1, Math.max(0, (t - from) / (to - from))) * 100).toFixed(3) + '%', wide = (x, y) => 'left:' + X(x) + ';width:max(2px, calc(' + X(y) + ' - ' + X(x) + '))';
    const seg = ([k, a, b], open) => { const K = KINDS[k];
      return h('i', { class: 'tk-s s-' + (K ? K[0] : 'off'), style: wide(a, b), title: (!K ? OFF : open ? cap(K[1]) : K[2]) + (open ? ' since ' + fmtTime(a) : ', ' + fmtTime(a) + ' to ' + fmtTime(b)) + ', ' + long(b - a) }, k === 'h' && (b - a) / (to - from) > 0.035 ? h('b', { 'aria-hidden': 'true' }, '?') : null); };
    const inWords = segs => totals(segs).map(([k, t]) => KINDS[k][1] + ' ' + t).join(', ');
    const lane = (segs, live, ...more) => h('span', { class: 'tk-lane' }, segs.map((s, i) => seg(s, live && i === segs.length - 1)), h('span', { class: 'sr-only' }, inWords(segs)), ...more);
    const axis = h('li', { class: 'tk-axis', 'aria-hidden': 'true' }, h('span'), h('span', { class: 'tk-lane' },
      hours(from, to).map(([t, say]) => h('span', { class: 'tk-tick', style: 'left:' + X(t) }, h('i'), !over && Math.abs(t - o.now) < (to - from) * 0.07 ? null : h('span', null, say))),
      over ? null : h('span', { class: 'tk-now', style: 'left:' + X(o.now) }, h('i'), h('b', null, 'Now'))), h('span'));
    const row = (r, i) => h('li', { class: 'tk-row' + (r.in ? ' in' : r.out ? ' out' : ''), 'data-row': r.key },
      r.t ? h('button', { class: 'tk-name', type: 'button', dir: 'auto', 'data-key': 'r-' + r.t.id, title: r.title + '. Open this task', onclick: () => o.open(r) }, r.title) : h('span', { class: 'tk-name', dir: 'auto', title: r.title }, r.title),
      lane(r.segs, !over && !r.in && !r.out, r.in ? h('i', { class: 'tk-down', style: 'left:' + X(r.in) + ';height:' + ((n - i) * ROW + 1) + 'px' }) : r.out ? h('i', { class: 'tk-cut', style: 'left:' + X(r.out), title: 'Let go at ' + fmtTime(r.out) }) : null),
      h('span', { class: 'tk-end' }, r.end || (r.in ? h('span', { class: 'tk-v' }, r.version || 'Merged') : r.out ? h('span', { class: 'tk-let' }, 'Let go') : null)));
    const inn = rows.filter(r => r.in), until = Math.max(from + 1, over ? 0 : o.now, ...finish.map(s => s[2]), ...inn.map(r => r.in), ...o.pushed);
    const main = h('li', { class: 'tk-row tk-main', 'data-row': 'finish' }, h('span', { class: 'tk-name', dir: 'auto' }, o.base), h('span', { class: 'tk-lane' }, h('i', { class: 'tk-base', style: wide(from, until) }), finish.map((s, i) => seg(s, !over && i === finish.length - 1)),
      inn.map(r => h('i', { class: 'tk-st', style: 'left:' + X(r.in), title: r.title + ': merged at ' + fmtTime(r.in) + (r.version ? ', ' + r.version : ''), html: iconSvg('tick', 9, '#0E2A26') })),
      o.pushed.map(t => h('i', { class: 'tk-rocket', style: 'left:' + X(t), title: 'Pushed at ' + fmtTime(t), html: ROCKET }))), h('span', { class: 'tk-end' }, o.mainEnd || (inn.length ? h('span', { class: 'tk-v' }, inn.length + ' merged') : null)));
    const sums = totals([...rows.flatMap(r => r.segs), ...finish]);
    return h('section', { class: 'tk' + (over ? ' over' : ''), 'aria-label': 'The attack over its hours' },
      sums.length ? h('p', { class: 'tk-key' }, sums.map(([k, t]) => h('span', { class: 'tk-k' }, h('i', { class: 'tk-s s-' + KINDS[k][0], 'aria-hidden': 'true' }), h('b', null, t), ' ' + KINDS[k][1]))) : null,
      h('ol', { class: 'tk-rows', style: '--n:' + n + ';--row:' + ROW + 'px' }, axis, rows.map(row), main));
  }
  return { stretches, el };
})();
