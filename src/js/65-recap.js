/* ---------- the week: Saturday to Friday ---------- */
function weekStartOf(ts) {
  const d = new Date(ts);
  const back = (d.getDay() + 1) % 7;                     // days since Saturday
  return new Date(d.getFullYear(), d.getMonth(), d.getDate() - back).getTime();
}
const addDays = (ts, n) => { const d = new Date(ts); return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n).getTime(); };
function weekLabel(start, withYear = false) {
  const f = (ts, y) => new Date(ts).toLocaleDateString('en-GB', y ? { day: 'numeric', month: 'short', year: 'numeric' } : { day: 'numeric', month: 'short' });
  return f(start) + ' to ' + f(addDays(start, 6), withYear);
}
/* A task added, from its Activity line: added, or turned from a note (0.1.54). */
const addedTodo = s => s.startsWith('Added todo: ') ? s.slice(12) : s.startsWith('Turned into a task: ') ? s.slice(20) : null;
/* The week as it was told until 0.1.82, in the side bar's This week card and the panel Your week, is Proxima's weekly
   report since 0.1.83 (Proxima Reports, Round 1): one weekly report in place of two, in 76-proxima.js. */

function projectStatus(p, now = Date.now()) {
  const L = [];
  const pr = progressOf(p);
  L.push('## ' + p.name);
  if (leaderLine(p)) L.push(leaderLine(p) + '.');
  /* one task in the singular, and an empty project says so (UX inspection, F10.12) */
  L.push('Progress: ' + pr.pct + '%' + (pr.manual ? ', set manually.' : pr.total ? ' (' + pr.done + ' of ' + plural(pr.total, 'task', 'tasks') + ' done).' : ' (no tasks yet).'));
  const nx = nextTask(p);
  if (nx) { const d = dueInfo(nx, now); L.push('Next task: ' + nx.text + (d ? ' (' + d.text.toLowerCase() + ')' : '') + '.'); }
  const dl = deadlineInfo(p.deadline, now); if (dl) L.push(dl.text + '.');
  const cur = currentGroup(p);
  if (cur && cur.ms) L.push('Current milestone: ' + cur.ms.name + ' (' + cur.todos.filter(t => t.done).length + ' of ' + countedTasks(cur.todos).length + ' done).');
  const open = openTasks(p, now), waiting = waitingTasks(p, now);
  const msName = id => (p.milestones.find(m => m.id === id) || {}).name;
  if (open.length) {
    L.push('Open tasks:');
    for (const t of open.slice(0, 15)) {
      const extra = [msName(t.milestoneId), t.due ? dueInfo(t, now).text : null, t.repeat ? 'repeats ' + repeatText(t.repeat).toLowerCase() : null].filter(Boolean).join(', ');
      L.push('- ' + t.text + (extra ? ' (' + extra + ')' : ''));
      if ((t.description || '').trim()) L.push('  ' + Pictures.forClaude(t.description.trim(), { chat: true }).replace(/\s+/g, ' ').slice(0, 300));
    }
    if (open.length > 15) L.push('- and ' + (open.length - 15) + ' more');
  } else L.push('No open tasks.');
  if (waiting.length) {
    L.push('Repeats waiting for their next date:');
    for (const t of waiting.slice(0, 15)) L.push('- ' + t.text + ' (' + waitWords(t, now) + ')');
  }
  const last = [...allNotes(p)].sort((a, b) => b.at - a.at)[0];
  if (last) L.push('Latest note (' + fmtDate(last.at) + '): ' + ((last.title || '').trim() ? last.title.trim() + '. ' : '') + last.text.replace(/\s+/g, ' ').slice(0, 300));
  const ago = relAgo(p.updatedAt, now);                     // one way, in days, past 45 days too (F10.12)
  L.push('Updated ' + (ago.startsWith('on ') ? daysBetween(p.updatedAt, now) + ' days ago' : ago) + '.');
  return L.join('\n');
}
/* Copy status brief (UX inspection, F10.11, picked in Round 3, D1: "A summary, then the most urgent", his note: "What is
   starred and what is pinned too"): a summary first, the red and yellow buildings with why, what is overdue and what
   is due this week (the side bar's next 7 days), the starred task and the pinned ones; then each project, the red
   first, then the yellow, then the rest, the most to do and the soonest due first; the finished ones, every task done,
   in one line at the end. Until 0.3.19 every project in map order, and nothing on which were red or yellow. */
function statusBrief(now = Date.now()) {
  const L = [];
  L.push('# Nullovation City status, ' + new Date(now).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }));
  L.push(plural(DB.projects.length, 'project', 'projects') + '.');
  const rows = DB.projects.map(p => {
    const open = openTasks(p, now), dated = open.map(t => ({ p, t, d: dueInfo(t, now) })).filter(x => x.d);
    return { p, u: urgencyOf(p, now), dated, soon: Math.min(Infinity, ...dated.map(x => x.d.diff)),
      finished: progressOf(p).total > 0 && !open.length && !waitingTasks(p, now).length };
  });
  const RANK = { red: 0, yellow: 1 }, rank = r => (r.u.color in RANK ? RANK[r.u.color] : 2);
  const byMap = (a, b) => (a.p.plot.u + a.p.plot.v) - (b.p.plot.u + b.p.plot.v) || (a.p.plot.u - a.p.plot.v) - (b.p.plot.u - b.p.plot.v);
  const live = rows.filter(r => !r.finished).sort((a, b) => rank(a) - rank(b) || b.u.count - a.u.count || a.soon - b.soon || byMap(a, b));
  const finished = rows.filter(r => r.finished).sort(byMap);
  const MAX = 15;
  const list = (title, items, line, none) => {
    if (!items.length) { if (none) L.push(none); return; }
    L.push(title + ':');
    for (const x of items.slice(0, MAX)) L.push('- ' + line(x));
    if (items.length > MAX) L.push('- and ' + (items.length - MAX) + ' more');
  };
  const why = r => r.p.name + ': ' + r.u.reasons.join('; ') + '.';
  const where = x => x.t.text + ', in ' + x.p.name + ' (' + x.d.text.charAt(0).toLowerCase() + x.d.text.slice(1) + ')';   // "due Wed 10 Dec"
  L.push('', '## Summary');
  const red = live.filter(r => r.u.color === 'red'), yellow = live.filter(r => r.u.color === 'yellow');
  if (!red.length && !yellow.length) L.push('No building is red or yellow.');
  list('Red', red, why);
  list('Yellow', yellow, why);
  const dated = rows.flatMap(r => r.dated).sort((a, b) => a.d.diff - b.d.diff || a.p.name.localeCompare(b.p.name));
  list('Overdue', dated.filter(x => x.d.diff < 0), where, 'Nothing overdue.');
  list('Due this week', dated.filter(x => x.d.diff >= 0 && x.d.diff <= 6), where, 'Nothing due this week.');
  const star = starredTask();
  L.push(star ? 'Starred: ' + star.t.text + ', in ' + star.p.name + '.' : 'No task wears the star.');
  list('Pinned', live.map(r => ({ p: r.p, t: pinnedTask(r.p) })).filter(x => x.t), x => x.t.text + ', in ' + x.p.name, 'No task is pinned.');
  for (const r of live) { L.push(''); L.push(projectStatus(r.p, now)); }
  if (finished.length) L.push('', 'Finished, every task done: ' + finished.map(r => r.p.name).join(', ') + '.');
  L.push('', REPORT_LINE);
  return L.join('\n');
}
/* One project's status for Claude: the status, then the line asking Claude to report back. */
function projectStatusForClaude(p, now = Date.now()) {
  return projectStatus(p, now) + '\n\n' + REPORT_LINE;
}
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); return true; } catch (e) { /* fall back below */ }
  try {
    const ta = h('textarea', { style: 'position:fixed;left:-9999px;top:0', 'aria-hidden': 'true' });
    ta.value = text; document.body.append(ta); ta.select();
    const ok = document.execCommand('copy'); ta.remove(); return ok;
  } catch (e) { return false; }
}
/* A small button that copies what it sits by, as it is written: text() gives it at the click. Its icon is a tick for a
   moment once it is copied. */
function copyBtn(cls, words, text) {
  const say = s => { b.title = s; b.setAttribute('aria-label', s); };
  const show = done => { b.classList.toggle('done', done); b.innerHTML = iconSvg(done ? 'tick' : 'copy', 13); say(done ? 'Copied' : words); };
  let back = 0;
  const b = h('button', { class: 'icon-btn ' + cls, type: 'button', onclick: async e => {
    e.stopPropagation();
    if (!await copyText(text())) { toast('The browser blocked copying. Try again.', 'error'); return; }
    clearTimeout(back); show(true); back = setTimeout(() => show(false), 1600);
  } });
  show(false);
  return b;
}
async function copyProjectStatus(p) {
  if (await copyText(projectStatusForClaude(p))) toast('Status copied. Paste it into Claude.');
  else toast('The browser blocked copying. Try again.', 'error');
}
function builderCard(p) {
  const L = [];
  const open = p.todos.filter(t => !t.done), done = p.todos.filter(t => t.done);
  const clean = s => String(s || '').replace(/\s+/g, ' ').trim();
  L.push('# Nullovation City builder card');
  L.push('For the nullovation-city-builder skill. Add your own idea for the building under this card if you have one.');
  L.push('');
  L.push('## Project');
  L.push('Name: ' + p.name);
  L.push('Size signals: ' + [plural(p.todos.length, 'task', 'tasks') + ' (' + open.length + ' open)', plural(p.milestones.length, 'milestone', 'milestones'),
    plural(allNotes(p).length, 'note', 'notes'), plural(p.links.length, 'link', 'links')].join(', '));
  L.push('');
  L.push('## Description');
  L.push(p.description.trim() || 'none');
  if (p.milestones.length) {
    L.push('');
    L.push('## Milestones');
    for (const g of groupsOf(p)) if (g.ms) L.push('- ' + clean(g.ms.name));
  }
  if (open.length) {
    L.push('');
    L.push('## Open tasks');
    for (const t of open.slice(0, 20)) L.push('- ' + clean(t.text));
    if (open.length > 20) L.push('- and ' + (open.length - 20) + ' more');
  }
  if (done.length) {
    L.push('');
    L.push('## Done tasks');
    for (const t of done.slice(0, 10)) L.push('- ' + clean(t.text));
    if (done.length > 10) L.push('- and ' + (done.length - 10) + ' more');
  }
  return L.join('\n');
}
async function copyBuilderCard(p) {
  if (await copyText(builderCard(p))) toast('Builder card copied. Paste it into a chat with the nullovation-city-builder skill.');
  else toast('The browser blocked copying. Try again.', 'error');
}
