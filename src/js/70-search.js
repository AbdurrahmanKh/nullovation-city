/* Search the city, its matches listed under the field (Search That Finds the Task, Round 1): tasks, done and archived ones
   too, notes, links and rounds, buildings and milestones, the best first in one list, each naming its building; a click
   opens it. The side bar's other lists step aside while a search lasts. The words are looked for in what the page already
   holds, anew at each letter, with no index: about 400,000 letters in his city, a millisecond or so. Of a round only its title is read (C1). */
const Search = (() => {
  const FIRST = 8, MORE = 100;
  /* what a row is, by its kind: its icon and what is said of it after its building */
  const KINDS = {
    building: { icon: x => MapView.thumb(x.p), about: () => 'building' },
    milestone: { icon: () => iconEl('flag', 15), about: () => 'milestone' },
    task: { tab: 'Tasks', icon: x => (x.t.done ? iconEl('tick', 13) : h('span', { class: 'sr-box' })), about: x => stateOf(x.t) },
    note: { tab: 'Notes', icon: x => iconEl(noteIcon(x.n), 15), about: x => (x.t ? 'note in ' + x.t.text : 'note') },
    link: { tab: 'Links', icon: x => iconEl(x.l.icon || guessIcon(x.l.url), 15), about: () => 'link' },
    round: { tab: 'Rounds', icon: x => hatEl(x.t, 15), about: x => low(roundStateText(roundState(x.t))) } };
  const low = s => s.charAt(0).toLowerCase() + s.slice(1);
  function stateOf(t) {
    if (t.done) { const day = t.doneAt ? 'done ' + fmtDate(t.doneAt) : 'done'; return t.archived ? 'archived, ' + day : day; }
    if (isWaiting(t)) return 'back ' + fmtDate(parseYmd(t.due));
    const d = dueInfo(t); return d ? low(d.text) : '';
  }

  /* ---------- finding ---------- */
  let q = '', hits = [], found = new Set();
  const cut = s => norm(s).split(/\s+/).filter(Boolean);
  /* The matches of what is typed, best first: the words in the title before the words inside the text, an open task before
     a done one and an archived one, then the newest. Every word has to be there, in any order; the building's own name
     counts for the words it holds, beside at least one that is in the thing itself (p7). */
  function find(typed) {
    const ws = cut(typed), out = [];
    if (!ws.length) return out;
    const inAll = (list, s) => list.every(w => s.includes(w));
    for (const p of DB.projects) {
      const name = norm(p.name), rest = ws.filter(w => !name.includes(w)), need = rest.length ? rest : ws;
      const add = (kind, id, title, text, rank, at, of, words = need) => {
        const t = norm(title), deep = !inAll(words, t);
        if (deep && !(text && inAll(words, t + '\n' + norm(text)))) return;
        out.push({ kind, id, p, title, text: deep ? text : '', ws, rank: rank + (deep ? 10 : 0), at: at || 0, ...of });
      };
      const generic = p.generic ? (GENERICS.find(g => g.id === p.generic) || {}).name || '' : '';
      add('building', p.id, p.name, [p.description, generic].filter(Boolean).join('\n'), 0, 0, null, ws);
      for (const m of p.milestones) add('milestone', m.id, m.name, '', 3, 0, { m });
      for (const t of p.todos) {
        add('task', t.id, t.text, Pictures.without(t.description), t.archived ? 5 : t.done ? 4 : 1, t.doneAt, { t });
        if (t.round) add('round', t.id + ':round', t.round.title, '', 2, t.round.at, { t });
      }
      for (const { n, t } of notesOf(p)) add('note', n.id, noteHead(n), n.text, 2, n.updatedAt || n.at, { n, t });
      for (const l of p.links) add('link', l.id, l.label || suggestLabel(l.url) || l.url, l.url, 2, 0, { l });
    }
    return out.sort((a, b) => a.rank - b.rank || b.at - a.at);
  }
  const notesOf = p => [...p.notes.map(n => ({ n, t: null })), ...p.todos.flatMap(t => (t.notes || []).map(n => ({ n, t })))];
  const run = () => { q = App.filter.q; hits = find(q); found = new Set(hits.map(x => x.p.id)); };
  /* whether a building holds a match: the map, the ghosts, Q and E ask for each building at every drawing */
  const finds = pid => { if (q !== App.filter.q) run(); return found.has(pid); };

  /* ---------- showing ---------- */
  let kind = '', lit = '', most = FIRST, shown = [], last = '';
  /* A text with the words in it marked, letter by letter, since the search reads an Arabic letter's forms as one */
  function marked(s, ws) {
    const at = []; let n = '';
    [...s].forEach((c, i) => { const f = /\s/.test(c) ? ' ' : norm(c); for (let k = 0; k < f.length; k++) at.push(i); n += f; });
    const on = new Set();
    for (const w of ws) for (let i = n.indexOf(w); i >= 0; i = n.indexOf(w, i + 1)) for (let k = 0; k < w.length; k++) on.add(at[i + k]);
    const out = []; let run = '', was = false;
    const end = () => { if (run) out.push(was ? h('mark', null, run) : run); run = ''; };
    [...s].forEach((c, i) => { if (on.has(i) !== was) { end(); was = on.has(i); } run += c; });
    end(); return out;
  }
  /* The piece of a text the words are in, with none of its Markdown's marks; as it was written when they are in the marks */
  function piece(x) {
    const flat = s => s.replace(/\s+/g, ' ').trim(), at = s => { const n = s.toLowerCase(), i = x.ws.map(w => n.indexOf(w)).filter(i => i >= 0); return i.length ? Math.min(...i) : -1; };
    let s = flat(Markdown.plain(x.text)), i = at(s);
    if (i < 0) { const raw = flat(x.text), j = at(raw); if (j >= 0) { s = raw; i = j; } else i = 0; }
    let a = Math.max(0, i - 34); if (a) a = Math.min(i, s.indexOf(' ', a) + 1);
    return (a ? '\u2026' : '') + s.slice(a, a + 150).trim();
  }
  const keyOf = x => x.kind + ':' + x.p.id + ':' + x.id;
  const light = x => MapView.light(x ? x.p.id : null);
  function row(x) {
    const past = x.kind === 'task' && x.t.done, about = KINDS[x.kind].about(x), late = x.kind === 'task' && !past && x.t.due && !isWaiting(x.t) && dueInfo(x.t).tone === 'late';
    const link = x.kind === 'link' ? linkTarget(x.l) : null;
    const el = h(link ? 'a' : 'button', { class: 'sr-row' + (past ? ' past' : ''), role: 'option', 'data-id': keyOf(x),
      ...(link ? { href: link.href || null, title: link.title, ...(link.blank ? { target: '_blank', rel: 'noopener noreferrer' } : {}) } : { type: 'button' }),
      onpointerenter: () => light(x), onpointerleave: () => light(null), onfocus: () => light(x), onblur: () => light(null) },
      h('span', { class: 'sr-ic', 'aria-hidden': 'true' }, KINDS[x.kind].icon(x)),
      h('span', { class: 'sr-in' },
        h('span', { class: 'sr-t', dir: 'auto' }, ...marked(x.title, x.ws)),
        x.text ? h('span', { class: 'sr-x', dir: 'auto' }, ...marked(piece(x), x.ws)) : null,
        h('span', { class: 'sr-meta' }, x.kind === 'building' ? null : h('span', { dir: 'auto' }, x.p.name), about ? h('span', { class: 'sr-s' + (late ? ' late' : ''), dir: 'auto' }, about) : null)));
    el.addEventListener('click', e => { lit = keyOf(x); mark(); if (link) linkClick(link)(e); else open(x); });
    return el;
  }
  /* a click on one opens it the way it opens everywhere else (p5) */
  function open(x) {
    light(null); Menu.closeDrawer();
    ({ building: () => MapView.select(x.p.id), milestone: () => FullView.openMilestone(x.p.id, x.m.id), task: () => FullView.openTask(x.p.id, x.t.id),
      note: () => FullView.openNote(x.p.id, x.n.id, x.t && x.t.id), round: () => Rounds.view(x.p, x.t) })[x.kind]();
  }
  const rows = () => [...document.querySelectorAll('#searchRows .sr-row')];
  const litRow = () => rows().find(r => r.dataset.id === lit) || rows()[0] || null;
  function mark() {
    const on = litRow();
    rows().forEach((r, i) => { r.id = 'sr-' + i; r.classList.toggle('on', r === on); r.setAttribute('aria-selected', String(r === on)); });
    if (on) $('#search').setAttribute('aria-activedescendant', on.id); else $('#search').removeAttribute('aria-activedescendant');
  }
  function tabs() {
    return Object.entries(KINDS).filter(([, k]) => k.tab).map(([id, k]) => {
      const n = hits.filter(x => x.kind === id).length;
      return n ? h('button', { class: 'sr-tab', type: 'button', 'data-id': id, 'aria-pressed': String(kind === id), onclick: () => { kind = kind === id ? '' : id; most = FIRST; lit = ''; render(); } },
        k.tab, h('span', { class: 'n' }, String(n))) : null;
    });
  }
  function render() {
    const on = filterActive(), box = $('#searchList');
    if (on) run(); else { q = ''; hits = []; found.clear(); }
    if (kind && !hits.some(x => x.kind === kind)) kind = '';
    $('#sbLists').classList.toggle('searching', on);
    $('#search').setAttribute('aria-expanded', String(on && hits.length > 0));
    box.hidden = !on || !hits.length;
    const list = kind ? hits.filter(x => x.kind === kind) : hits, left = list.length - most;
    shown = list.slice(0, most);
    /* drawn again only when something it shows changed, so a row under the pointer stays put */
    const now = JSON.stringify([q, kind, hits.length, left, tabs().map(b => b && b.textContent), shown.map(x => [keyOf(x), x.title, x.text && piece(x), x.p.name, KINDS[x.kind].about(x), x.l && x.l.url + x.l.icon, x.n && noteIcon(x.n)])]);
    if (now === last) { mark(); return; }
    last = now;
    inPlace(() => {
      $('#searchKinds').replaceChildren(...tabs().filter(Boolean));
      $('#searchRows').replaceChildren(...shown.map(row));
      $('#searchMore').replaceChildren(...(left > 0 ? [h('button', { class: 'due-more-btn', type: 'button', onclick: () => { const from = most; most += MORE; render(); const r = rows()[from]; if (r) r.focus(); } }, 'Show ' + Math.min(left, MORE) + ' more')] : []));
    }, box);
    mark();
  }
  /* the line under the field: how many matches, in how many buildings */
  function count() {
    if (!hits.length) return ['No match in the city.'];
    const b = n => h('b', null, String(n));
    return [b(hits.length), hits.length === 1 ? ' match in ' : ' matches in ', b(found.size), found.size === 1 ? ' building' : ' buildings'];
  }

  /* ---------- the field ---------- */
  function typed() {
    App.filter.q = norm($('#search').value);
    kind = ''; lit = ''; most = FIRST; light(null);
    const s = scrollerOf($('#searchList')); if (s) s.scrollTop = 0;
    MapView.invalidate(); Menu.refresh();
  }
  /* Up and Down move the light along the list, the focus staying in the field; Enter opens the match that is lit, the
     first one until you move (B1; from 0.3.0 it went from building to building, as Q and E still do). Esc empties the
     field before it closes anything. */
  function key(e) {
    if (!filterActive() || e.isComposing || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      const all = rows(), i = all.indexOf(litRow()), r = all[Math.max(0, Math.min(all.length - 1, i + (e.key === 'ArrowDown' ? 1 : -1)))];
      if (!r) return;
      lit = r.dataset.id; mark(); r.scrollIntoView({ block: 'nearest' }); light(shown[all.indexOf(r)]);
    } else if (e.key === 'Enter') { e.preventDefault(); const r = litRow(); if (r) r.click(); }
    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); $('#search').value = ''; typed(); }
  }
  /* The / key: in the field from anywhere, what was typed there selected (p9) */
  function focus() {
    for (const P of [Settings, Reports, Leaders]) if (P.isOpen()) P.close();
    if (narrowScreen()) Menu.toggleDrawer(true);
    $('#search').focus(); $('#search').select();
  }
  function init() {
    $('#search').addEventListener('input', typed);
    $('#search').addEventListener('keydown', key);
    arrowKeys($('#searchRows'), '.sr-row');
  }
  return { init, render, count, finds, find, focus, marked };
})();
