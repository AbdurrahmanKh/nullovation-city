/* A task's decision wizard round (0.1.55): idea 3 of the task ideas, from Tasks, Round 2 (W1 to W6) and Wizard Rounds
   in a Task, Rounds 1 to 3. A round is a questions file for Abdurrahman's Decision Wizard, which Claude writes with the
   d-wizard skill. The task keeps it, and its answers, in the city's data (W2, W4); its file sits in the Claude folder's
   wizard-rounds, which the city and the wizard share (F1); and a hat on the task's rows says where it stands: gray
   until it is answered, teal once it is (A2, H1). A new round replaces the old one (W6).
   Since 0.1.63 a task's round can be a brainstorm too, the wizard's two rounds through the six thinking hats, asked for
   with Think's Make a brainstorming round; it attaches like a round, and its second round replaces its first (Open in
   Claude Panel, Round 1, A3). Its progress is cards seen, and it counts as answered once its last card is seen.
   This file is the model: reading a wizard's files, a round's state, its words for Claude, and the hat. */
const ROUNDS_DIR = 'wizard-rounds';
const WIZARD_HOSTED = 'https://abdurrahmankh.github.io/decision-wizard/';
const WIZARD_KEY = 'nullovation-city:wizard';
const ROUND_MAX = 300000;                  // characters a round and its answers may take in a task
/* The last line of Make a wizard round's copy, in place of the update line (Wizard Rounds in a Task, Round 1). */
const ROUND_LINE = 'Plan this task further with a decision wizard round: write it with the d-wizard skill, asking only what is still open, then send it to Nullovation City with the nullovation-city skill so it attaches to this task (from a chat, give it to me as a file). Do not start the task itself yet.';
/* Think with Make a brainstorming round ticked (0.1.63, A3): the same, for a brainstorm. */
const BRAINSTORM_LINE = 'Explore this task with a brainstorm: write it with the d-wizard skill, its round 1, or its round 2 when this task already has a brainstorm whose round 1 is answered, then send it to Nullovation City with the nullovation-city skill so it attaches to this task (from a chat, give it to me as a file). Do not start the task itself yet.';

/* Where Wizard it opens the wizard: the hosted one, unless Settings, Links names your own copy. */
function wizardSetting() { try { return (localStorage.getItem(WIZARD_KEY) || '').trim(); } catch (e) { return ''; } }
function wizardUrl() { const v = wizardSetting(); return /^(https?|file):\/\//i.test(v) ? v : WIZARD_HOSTED; }
/* How Wizard it opens a round (0.1.66): in the installed wizard app, through the web+dwizard: link it registers with
   the system, so from any browser; or in a browser tab. Kept in this browser; the app is the default. */
const WIZARD_OPEN_KEY = 'nullovation-city:wizardOpen';
function wizardOpens() { try { return localStorage.getItem(WIZARD_OPEN_KEY) === 'tab' ? 'tab' : 'app'; } catch (e) { return 'app'; } }

/* What a wizard's file holds: a round ({ config, questions }) or a brainstorm ({ config with kind 'brainstorm', topic,
   and its cards }), its answers ({ meta, answers }, with the round under `round` when the wizard saved them), or
   neither (null). A round is kept whole, as the wizard reads it. */
function isBrainstormFile(r) {
  return !!(r && typeof r === 'object' && r.config && typeof r.config === 'object' && r.config.kind === 'brainstorm'
    && typeof r.config.title === 'string' && r.config.title.trim() && r.topic && typeof r.topic === 'object' && typeof r.topic.question === 'string'
    && (Array.isArray(r.suggest) || Array.isArray(r.ideas)));
}
function readWizardFile(d) {
  if (!d || typeof d !== 'object') return null;
  const isRound = r => !!(r && typeof r === 'object' && r.config && typeof r.config === 'object' && typeof r.config.title === 'string' && r.config.title.trim()
    && Array.isArray(r.questions) && r.questions.length && r.questions.every(q => q && typeof q === 'object' && typeof q.id === 'string'));
  const keep = r => (isBrainstormFile(r) ? r : isRound(r) ? { config: r.config, questions: r.questions } : null);
  if (d.meta && typeof d.meta === 'object' && d.meta.tool === 'decision-wizard' && Array.isArray(d.answers))
    return { round: keep(d.round), answers: { meta: d.meta, answers: d.answers } };
  const round = keep(d);
  return round ? { round, answers: null } : null;
}
/* A task's round that is a brainstorm, and which of its two rounds. */
const isBrainstorm = r => !!(r && r.q && r.q.config && r.q.config.kind === 'brainstorm');
const brainstormRound = r => (Number(r.q.config.round) === 2 ? 2 : 1);
const HAT_NAMES = { blue: 'Blue', white: 'White', red: 'Red', yellow: 'Yellow', black: 'Black', green: 'Green' };
const hatName = id => HAT_NAMES[id] || String(id || '');
const roundTitleOf = q => String(q.config.title).trim().slice(0, 200);
/* A file name the folder can hold: a name only, never a path. */
function safeRoundFile(name) {
  const n = String(name || '').split(/[\\/]/).pop().trim();
  return /^[^:*?"<>|]{1,150}\.json$/i.test(n) ? n : '';
}
const roundFileName = title => ymd() + '-' + slug(title) + '.json';
/* A round as a task keeps it: its title, its file in wizard-rounds, the folder it names (its full path, when Claude
   Code wrote it), the questions, the answers, and whether you marked it answered with questions skipped (S1). */
function makeRound(w, file = '') {
  const c = w.round.config;
  return { title: roundTitleOf(w.round), file: safeRoundFile(file) || roundFileName(c.title), folder: typeof c.folder === 'string' ? c.folder.trim().slice(0, 400) : '',
    q: w.round, a: answersFit(w.answers, w.round) ? w.answers : null, marked: false, ...(answersFit(w.answers, w.round) && w.answers.meta.by === 'claude' ? { by: 'claude' } : {}), at: Date.now() };
}
/* Answers belong to a round when the wizard named it, or named nothing. */
function answersFit(a, q) {
  if (!a) return false;
  const named = String(a.meta.wizard_title || '').trim();
  return !named || named === roundTitleOf(q);
}
/* A task's round as read from saved data: whole, or not at all. */
function readRound(t) {
  const r = t && t.round;
  if (!r || typeof r !== 'object') return {};
  const q = readWizardFile(r.q), a = r.a ? readWizardFile(r.a) : null;
  if (!q || !q.round) return {};
  const out = { title: roundTitleOf(q.round), file: safeRoundFile(r.file) || roundFileName(q.round.config.title), folder: typeof r.folder === 'string' ? r.folder.slice(0, 400) : '',
    q: q.round, a: a && a.answers ? a.answers : null, marked: r.marked === true, ...(r.went === true ? { went: true } : {}), ...(r.led === true ? { led: true } : {}), ...(r.by === 'claude' ? { by: 'claude' } : {}), ...(r.later === true ? { later: true } : {}), at: typeof r.at === 'number' ? r.at : Date.now() };
  try { if (JSON.stringify(out).length > ROUND_MAX) return {}; } catch (e) { return {}; }
  return { round: out };
}

/* ---------- where a round stands ---------- */
const isBatchDone = a => a.status === 'batch' && a.total_items > 0 && a.answered_items >= a.total_items;
const isAnswered = a => !!a && (['picked', 'custom', 'ranked'].includes(a.status) || isBatchDone(a));
/* How many questions, how many answered, how many open, and whether it counts as answered: nothing open (A1), or
   marked answered with the rest skipped on purpose (S1). went: Claude went on without any answer (Go on without my
   answers, in an attack, 1.0.20), so it waits for none either. led: its building's leader answered it for you while you
   were away, with what Claude recommends, or its answers are Claude's own (by), as in a rushed attack, whose rounds Claude
   answers in their files; an answer of your own makes it yours again, and so does keeping what came of them. */
function roundState(t) {
  const r = t && t.round;
  if (!r) return null;
  if (isBrainstorm(r)) return brainstormState(r);
  let total = r.q.questions.length, answered = 0;
  if (r.a) {
    const m = r.a.meta || {};
    answered = Number.isFinite(m.answered) ? m.answered : r.a.answers.filter(isAnswered).length;
    if (Number.isFinite(m.total) && m.total > 0) total = m.total;
  }
  answered = clamp(answered, 0, total);
  const open = total - answered;
  const done = (open === 0 && total > 0) || (r.marked && (answered > 0 || !!r.went));
  return { total, answered, open, done, marked: r.marked && open > 0, skipped: r.marked ? open : 0, led: done && ((!!r.led && !answered) || r.by === 'claude') };
}
/* A brainstorm's progress: its cards seen, of the cards the wizard counts (or those it holds, before any answers); it
   counts as answered once its last card, Blue's recap or the order, is seen, or when marked answered. */
function brainstormState(r) {
  const q = r.q, n = x => (Array.isArray(x) ? x.length : 0);
  let total = brainstormRound(r) === 2 ? 1 + (q.extras && n(q.extras.ideas) ? 1 : 0) + n(q.ideas) + (q.extras ? n(q.extras.ideas) : 0) + 1 : (n(q.hold) || 6) + n(q.sparks) + (n(q.suggest) || 6) + 1;
  let answered = 0, last = false;
  if (r.a) {
    const m = r.a.meta || {}, list = r.a.answers.filter(a => a && typeof a === 'object');
    if (Number.isFinite(m.total) && m.total > 0) total = m.total;
    answered = Number.isFinite(m.seen) ? m.seen : list.filter(a => a.seen === true).length;
    last = list.some(a => (a.step === 'recap' || a.step === 'order') && a.seen === true);
  }
  answered = clamp(answered, 0, total);
  const open = total - answered, done = last || (open === 0 && total > 0) || (r.marked && (answered > 0 || !!r.went));
  return { total, answered, open, done, marked: r.marked && !last && open > 0, skipped: r.marked && !last ? open : 0, brainstorm: brainstormRound(r) };
}
/* In the card: "Waiting: 3 of 8 answered", "Answered: 8 of 8", "Answered: 6 of 8, 2 skipped"; for a brainstorm, cards
   seen: "Waiting: 5 of 17 cards seen", "Answered: 17 of 17 cards seen"; "Auto-answered" when Claude gave the answers (The
   One-Click Attack, Round 2, part 12, his words: "too long text, just : auto-answered"). */
const AUTO_ANSWERED = 'Auto-answered';
function roundStateText(st) {
  const of = st.answered + ' of ' + st.total + (st.brainstorm ? ' cards seen' : '');
  if (st.led) return AUTO_ANSWERED;
  if (st.done && !st.answered) return 'Skipped: Claude went on without your answers';
  if (!st.done) return 'Waiting: ' + of + (st.brainstorm ? '' : ' answered');
  return 'Answered: ' + of + (st.skipped ? ', ' + st.skipped + ' skipped' : '');
}
/* How big a round is, for the line that says it arrived (0.2.16, Received Round, Round 1, B2): "4 questions", or for a
   brainstorm "17 cards". */
const roundSize = st => (st ? plural(st.total, st.brainstorm ? 'card' : 'question', st.brainstorm ? 'cards' : 'questions') : null);
/* For Claude: "Waiting for answers (8 questions)", "3 of 8 answered", "Answered, 8 of 8", "6 of 8 answered, 2 skipped on
   purpose"; for a brainstorm "Waiting for answers (17 cards)", "5 of 17 cards seen", "Answered, 17 of 17 cards seen". */
function roundWords(st) {
  if (st.brainstorm) {
    if (!st.done) return st.answered ? st.answered + ' of ' + st.total + ' cards seen' : 'Waiting for answers (' + plural(st.total, 'card', 'cards') + ')';
    return 'Answered, ' + st.answered + ' of ' + st.total + ' cards seen' + (st.skipped ? ', ' + st.skipped + ' skipped on purpose' : '');
  }
  if (!st.done) return st.answered ? st.answered + ' of ' + st.total + ' answered' : 'Waiting for answers (' + plural(st.total, 'question', 'questions') + ')';
  return st.skipped ? st.answered + ' of ' + st.total + ' answered, ' + st.skipped + ' skipped on purpose' : 'Answered, ' + st.answered + ' of ' + st.total;
}

/* ---------- a round's answers, in words ---------- */
const endStop = s => (/[.!?:]$/.test(s) ? s : s + '.');
/* One answer: what was picked or typed, the order of a ranking, a number with its unit; Open or Skipped when there is
   none. */
function answerWords(a, marked) {
  const none = marked ? 'Skipped' : 'Open';
  if (!a) return none;
  if (a.status === 'picked' || a.status === 'custom') {
    if (typeof a.answer === 'number') return a.answer + (a.unit ? ' ' + a.unit : '');
    return String(a.answer == null ? '' : a.answer).trim() || none;
  }
  if (a.status === 'ranked') return Array.isArray(a.answer) && a.answer.length ? 'In this order: ' + a.answer.join(', ') : none;
  if (a.status === 'not_needed') return 'Not needed';
  if (a.status === 'batch') return (a.answered_items || 0) + ' of ' + (a.total_items || 0) + ' rows answered';
  return none;
}
function answerLine(a, q, marked, indent = '') {
  const id = a.id || (q && q.id) || '', title = String(a.issue || (q && q.title) || '').trim(), question = String(a.question || (q && q.question) || '').trim();
  let s = indent + '- ' + [id, title].filter(Boolean).join(', ') + ': ' + (question ? question + ' ' : '') + endStop(answerWords(a, marked));
  if (a.comment && String(a.comment).trim()) s += ' Note: ' + endStop(String(a.comment).trim());
  const out = [s];
  if (a.status === 'batch' && Array.isArray(a.items)) for (const it of a.items)
    out.push(indent + '  - ' + String(it.label || it.id || '').trim() + ': ' + endStop(String(it.answer || '').trim() || (marked ? 'Skipped' : 'Open')) + (it.comment && String(it.comment).trim() ? ' Note: ' + endStop(String(it.comment).trim()) : ''));
  if (Array.isArray(a.followups)) for (const f of a.followups) if (f && f.status !== 'not_needed') out.push(...answerLine(f, null, marked, indent + '  '));
  return out;
}
/* A brainstorm's answers in words, card by card: your own cards and what you killed, kept and took, in round 1 each hat's
   turn, sparks and suggestions; in round 2 the extras, each idea on the council, and your order. */
function brainstormAnswerLines(r) {
  if (!r.a) return ['No answers yet.'];
  const words = list => (Array.isArray(list) ? list : []).filter(c => c && String(c.text || '').trim()).map(c => '"' + String(c.text).trim() + '"' + (c.killed ? ' (killed)' : ''));
  const joined = y => { const t = y.join('; '); return /[.!?]"$/.test(t) ? t : t + '.'; };   // no second stop after a card's own
  const out = [];
  for (const a of r.a.answers) {
    if (!a || typeof a !== 'object') continue;
    const hat = hatName(a.hat);
    if (a.step === 'hold') {
      const y = words(a.yours);
      out.push('- ' + hat + ', your turn: ' + (a.question ? String(a.question).trim() + ' ' : '') + (y.length ? joined(y) : 'Nothing written.'));
    } else if (a.step === 'spark') {
      out.push('- ' + hat + "'s sparks:");
      for (const sp of Array.isArray(a.sparks) ? a.sparks : []) { const y = words(sp.yours); out.push('  - ' + String(sp.text || '').trim() + ' ' + (y.length ? joined(y) : 'Nothing written.')); }
      const y = words(a.yours); if (y.length) out.push('  - Yours: ' + joined(y));
    } else if (a.step === 'suggest') {
      out.push('- ' + hat + ' suggests' + (a.question ? ': ' + String(a.question).trim() : ':'));
      for (const c of Array.isArray(a.ideas) ? a.ideas : []) out.push('  - "' + String(c.text || '').trim() + '" (' + (c.killed ? 'killed' : 'kept') + ')');
      const y = words(a.yours); if (y.length) out.push('  - Yours: ' + joined(y));
    } else if (a.step === 'extras') {
      const list = Array.isArray(a.ideas) ? a.ideas : [];
      if (list.length) { out.push('- Extras:'); for (const c of list) out.push('  - "' + String(c.text || '').trim() + '" (' + (c.killed ? 'killed' : 'kept') + ')'); }
    } else if (a.step === 'council') {
      const i = a.idea || {};
      out.push('- Idea ' + (i.id || '') + ': "' + String(i.text || a.issue || '').trim() + '"' + (a.skipped ? ' (killed with the extras)' : a.killed ? ' (killed)' : ''));
      if (a.rewrite && a.rewrite.text) out.push('  - In your words: "' + String(a.rewrite.text).trim() + '"');
      for (const c of Array.isArray(a.changes) ? a.changes : []) if (!c.killed) out.push('  - A change, from ' + hatName(c.hat) + ': "' + String(c.text || '').trim() + '"');
      for (const c of Array.isArray(a.answers) ? a.answers : []) if (!c.killed) out.push('  - You answered ' + hatName(c.hat) + (c.question ? ' (' + String(c.question).trim() + ')' : '') + ': "' + String(c.text || '').trim() + '"');
      for (const c of Array.isArray(a.taken) ? a.taken : []) if (!c.killed) out.push('  - Taken from ' + hatName(c.hat) + ' as a new idea: "' + String(c.text || '').trim() + '"');
      for (const c of Array.isArray(a.variants) ? a.variants : []) if (!c.killed) out.push('  - Your variant: "' + String(c.text || '').trim() + '"');
    } else if (a.step === 'order') {
      const list = Array.isArray(a.order) ? a.order : [];
      if (list.length) { out.push('- Your order' + (a.ranked === false ? ', left to Claude:' : ':')); list.forEach((c, k) => out.push('  ' + (k + 1) + '. "' + String(c.text || '').trim() + '"')); }
    }
  }
  return out.length ? out : ['No answers yet.'];
}
/* Every question of the round with its answer, in the round's order; a question the answers do not have yet is open. */
function roundAnswerLines(r) {
  if (isBrainstorm(r)) return brainstormAnswerLines(r);
  const st = roundState({ round: r }), byId = new Map((r.a ? r.a.answers : []).filter(a => a && a.id).map(a => [a.id, a]));
  const out = [];
  for (const q of r.q.questions) out.push(...answerLine(byId.get(q.id) || { id: q.id, status: 'open' }, q, st.marked));
  return out;
}
/* What Claude takes for each question you leave open, when a task in an attack goes on without your answers (Moving an
   Attack Along, Round 1, G1: "Show me the list first"): what the round recommends, a table's rows each by its own, and
   nothing ('') where it recommends nothing, which Claude thinks through itself. A follow-up counts when what is taken, or
   what you answered, opens it. */
function pickWords(q, a) {
  if (q.type === 'batch') {
    const had = new Set(((a && a.items) || []).filter(x => x && String(x.answer || '').trim()).map(x => x.id)), rows = (q.items || []).filter(it => !had.has(it.id)).map(it => it.recommend || '');
    return rows.some(Boolean) ? talliedWords(rows, 'its own pick') : '';
  }
  if (q.recommend == null) return '';
  return Array.isArray(q.recommend) ? 'In this order: ' + q.recommend.join(', ') : q.recommend + (typeof q.recommend === 'number' && q.unit ? ' ' + q.unit : '');
}
/* A table's rows added up by their answer: "Yes (all 3)", or "On the map (5), Later (1), its own pick (1)", none for a row
   with nothing. */
function talliedWords(list, none) {
  const by = new Map();
  for (const k of list) by.set(k, (by.get(k) || 0) + 1);
  if (by.size === 1) { const [k, n] = [...by][0]; return (k || none) + (n > 1 ? ' (all ' + n + ')' : ''); }
  return [...by].sort((x, y) => (x[0] ? 0 : 1) - (y[0] ? 0 : 1) || y[1] - x[1]).map(([k, n]) => (k || none) + ' (' + n + ')').join(', ');
}
function roundPicks(t) {
  const r = t && t.round;
  if (!r || isBrainstorm(r)) return [];                        // a brainstorm recommends nothing
  const byId = new Map((r.a ? r.a.answers : []).filter(a => a && a.id).map(a => [a.id, a])), out = [];
  const put = (q, a) => out.push({ q: String(q.title || q.question || q.id || '').trim(), pick: pickWords(q, a) });
  for (const q of r.q.questions) {
    const a = byId.get(q.id), subs = Array.isArray(q.followups) ? q.followups.filter(f => f && typeof f === 'object') : [];
    if (!isAnswered(a)) {
      put(q, a);
      for (const f of subs) if (q.recommend != null && (!Array.isArray(f.when) || f.when.includes(q.recommend))) put(f);
    } else for (const x of Array.isArray(a.followups) ? a.followups : []) { const f = x && x.status === 'open' && subs.find(y => y.id === x.id); if (f) put(f, x); }
  }
  return out;
}

/* What each question of a round was answered with, in a few words, for an attack's report (The One-Click Attack, Round 2,
   part 10): each by its title, a table's rows added up, and a follow-up that was asked under its own. Where Claude only
   went on with what it recommends, that; '' is its own call. */
function roundGiven(r) {
  if (!r || isBrainstorm(r)) return [];
  if (!roundState({ round: r }).answered) return roundPicks({ round: { ...r, a: null } }).map(x => ({ q: x.q, a: x.pick }));
  const out = [], title = q => String(q.title || q.question || q.id || '').trim();
  for (const q of r.q.questions) {
    const a = answerOf(r, q.id), rows = a && a.status === 'batch' && Array.isArray(a.items) ? a.items.map(x => String((x && x.answer) || '').trim()) : null;
    out.push({ q: title(q), a: rows && rows.length ? talliedWords(rows, 'open') : answerWords(a, false) });
    for (const f of followsOf(q)) { const x = ((a && a.followups) || []).find(y => y && y.id === f.id); if (isAnswered(x)) out.push({ q: title(f), a: answerWords(x, false) }); }
  }
  return out;
}

/* ---------- answering a round in the city ---------- */
/* His task "Wizard rounds can get stuck", Stuck Rounds, Round 1, B1: a round read in its conversation can be answered
   there (77-read.js). The answers are written as the wizard writes its own into the round's file, so the wizard takes
   them in as it does another device's, and Claude reads them the same. */
const optLabel = o => String(o && typeof o === 'object' ? o.label : o);
const optText = o => (o && typeof o === 'object' && typeof o.text === 'string' ? o.text : '');
const kindOfQ = q => (q.type === 'batch' && Array.isArray(q.items) ? 'batch' : ['number', 'rank', 'bracket'].includes(q.type) ? q.type : 'one');
const followsOf = q => (kindOfQ(q) === 'one' && Array.isArray(q.followups) ? q.followups.filter(f => f && typeof f === 'object' && typeof f.id === 'string') : []);
/* Whether an answer opens a follow-up: any answer when it names none, else one of those it names. */
const followOpens = (f, a) => isAnswered(a) && (!Array.isArray(f.when) || !f.when.length || (a.status === 'picked' && f.when.includes(a.answer)));
/* A question with its open follow-ups answered too, as the wizard counts it. */
const isWhole = (q, a) => isAnswered(a) && followsOf(q).every(f => !followOpens(f, a) || isAnswered((a.followups || []).find(x => x && x.id === f.id)));
const answerOf = (r, id) => (r.a ? r.a.answers.find(a => a && a.id === id) : null) || null;
/* What a question's answer reads as once v is picked for it; null takes its answer off. Its note stays. */
function entryWith(q, had, v) {
  const e = {};
  if (q.section !== undefined) e.section = q.section;
  e.issue = q.title;
  if (q.question) e.question = q.question;
  const off = v == null, kind = kindOfQ(q);
  e.status = off ? 'open' : kind === 'rank' ? 'ranked' : 'picked';
  e.answer = off ? '' : v;
  if (!off && kind === 'number' && q.unit) e.unit = q.unit;
  if (had && String(had.comment || '').trim()) e.comment = had.comment;
  return { id: q.id, ...e };
}
/* The round's answers with these edits in them, whole, a line for every question in its order. An edit is { q, v }, with
   row for a table's row and f for a follow-up; v null takes the answer off. One of Claude's picks (pick) only fills what is
   open: an answer the wizard saved meanwhile stays. */
function answerRound(r, edits) {
  const fits = (e, had) => !e.pick || !had;
  const answers = r.q.questions.map(q => {
    const had = answerOf(r, q.id), mine = edits.filter(e => e.q === q.id);
    if (kindOfQ(q) === 'batch') {
      const rows = new Map(((had && had.items) || []).filter(x => x && x.id).map(x => [x.id, x]));
      const items = q.items.map(it => {
        const was = rows.get(it.id) || {}, e = mine.filter(x => x.row === it.id && fits(x, was.answer)).pop();
        return { id: it.id, label: it.label, answer: e ? e.v || '' : was.answer || '', comment: String(was.comment || '').trim() };
      });
      return { id: q.id, section: q.section, issue: q.title, ...(q.question ? { question: q.question } : {}), status: 'batch', answered_items: items.filter(x => x.answer).length, total_items: items.length, items };
    }
    const own = mine.filter(x => !x.f && fits(x, isAnswered(had))).pop(), a = own ? entryWith(q, had, own.v) : had ? { ...had } : entryWith(q, null, null);
    const fs = followsOf(q);
    if (fs.length) a.followups = fs.map(f => {
      const was = ((had && had.followups) || []).find(x => x && x.id === f.id) || null, e = mine.filter(x => x.f === f.id && fits(x, isAnswered(was))).pop();
      if (isAnswered(a) && !followOpens(f, a)) return { ...entryWith(f, null, null), status: 'not_needed' };
      return e ? entryWith(f, was, e.v) : was && was.status !== 'not_needed' ? { ...was } : entryWith(f, was, null);
    });
    return a;
  });
  const answered = r.q.questions.filter((q, i) => isWhole(q, answers[i])).length, total = r.q.questions.length;
  return { meta: { tool: 'decision-wizard', ...((r.a && r.a.meta) || {}), wizard_title: String(r.q.config.title || ''), exported_at: new Date().toISOString(), total, answered, open: total - answered }, answers };
}
/* What Claude recommends for everything still open, as edits; a question it has no pick for stays open. */
function pickEdits(r) {
  const out = [];
  if (!r || isBrainstorm(r)) return out;
  for (const q of r.q.questions) {
    let a = answerOf(r, q.id);
    if (kindOfQ(q) === 'batch') {
      const had = new Set(((a && a.items) || []).filter(x => x && x.answer).map(x => x.id));
      for (const it of q.items) if (it.recommend && !had.has(it.id)) out.push({ q: q.id, row: it.id, v: it.recommend, pick: true });
      continue;
    }
    if (!isAnswered(a)) { if (q.recommend == null) continue; out.push({ q: q.id, v: q.recommend, pick: true }); a = entryWith(q, a, q.recommend); }
    const subs = (answerOf(r, q.id) || {}).followups || [];
    for (const f of followsOf(q)) if (f.recommend != null && followOpens(f, a) && !isAnswered(subs.find(x => x && x.id === f.id))) out.push({ q: q.id, f: f.id, v: f.recommend, pick: true });
  }
  return out;
}

/* The round's full path, when the round named its folder (Claude Code writes it so); else ''. */
function roundPath(r) {
  if (!r || !r.folder) return '';
  const sep = r.folder.includes('\\') || /^[a-z]:/i.test(r.folder) ? '\\' : '/';
  return r.folder.replace(/[\\/]+$/, '') + sep + r.file;
}
/* What a copy for Claude says about the task's round. Through its file (A2) wherever Claude can read the file; with
   the answers written in for a chat, which cannot (C1), and on a computer with no Claude folder. */
function roundForClaude(t, { inline = false } = {}) {
  const r = t.round;
  if (!r) return [];
  const st = roundState(t);
  const L = ['', (isBrainstorm(r) ? '## Brainstorm, round ' + brainstormRound(r) + ': ' : '## Wizard round: ') + r.title, endStop(roundWords(st))];
  if (!inline) {
    const path = roundPath(r);
    const what = isBrainstorm(r) ? 'Its cards and answers' : 'Its questions and answers';
    L.push(path ? what + ' are in ' + path + ': read them there.'
      : what + ' are in ' + ROUNDS_DIR + '/' + r.file + ' in the Claude folder, which ~/.claude/nullovation-city.json names: read them there.');
  } else if (r.a || st.marked) L.push(...roundAnswerLines(r));
  return L;
}

/* ---------- the hat ---------- */
/* The Decision Wizard's own hat, flat and in one color (H1): gray while the round waits for answers, teal once it is
   answered, and violet when Claude answered it, as its leader does while you are away and in a rushed attack (his words: "A
   round answered for me gets a hat of its own color, not my green"), as bright as the teal (The One-Click Attack, Round 2,
   part 12: "pick a brighter color as bright as the green"). */
const HAT_PATHS = '<path d="M5.2 17.2 10.4 4.1c.4-1 1.4-1.6 2.4-1.3 1.4.4 2.9 1.6 4.6 3.9.3.4-.2.9-.6.6-1.1-.8-2.2-1.2-3.2-1.1l3.3 11z"/><path d="M1.8 18.6c0-1.4 4.5-2.6 10.2-2.6s10.2 1.2 10.2 2.6S17.7 21 12 21 1.8 20 1.8 18.6z"/>';
const hatSvg = size => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="${size}" height="${size}" fill="currentColor" aria-hidden="true" focusable="false">${HAT_PATHS}</svg>`;
const HAT_CLASS = { open: 'hat-open', done: 'hat-done', need: 'hat-need', led: 'hat-led' };
const hatKind = t => { const st = roundState(t); return st.done ? (st.led ? 'led' : 'done') : 'open'; };       // of a task with a round
const hatSpan = (kind, size = 14) => h('span', { class: 'hat ' + HAT_CLASS[kind], 'aria-hidden': 'true', html: hatSvg(size) });
/* The round's own hat, as its card and popup show it, whatever the task's mark. */
function hatEl(t, size = 14) {
  const st = roundState(t);
  return st ? hatSpan(hatKind(t), size) : null;
}

/* ---------- Needs a round (0.3.25) ---------- */
/* His task "Third state: need decision round" (Nullovation City Hall, DecisionWizardExperience), designed in Needs a
   Wizard Round, Rounds 1 and 2: a task marked by hand as needing a wizard round before any work, with no round yet
   or with its round answered (B2), so the attack can send it to Claude for its round. Its hat is the outline (L1).
   The mark goes when a new round arrives, and a round waiting for your answers takes its place. */
const canNeedRound = t => !!(t && isOpenTask(t) && (!t.round || roundState(t).done));
const needsRound = t => !!(t && t.needRound === true && canNeedRound(t));
function setNeedRound(t, on) { if (on) t.needRound = true; else delete t.needRound; }
/* A new round answers the mark (W6, B2); what it replaced, the round and the mark, comes back with Undo. */
function giveRound(t, round) {
  const was = { round: t.round || null, need: t.needRound === true };
  t.round = round; delete t.needRound;
  return was;
}
function takeBack(t, was) {
  if (was.round) t.round = was.round; else delete t.round;
  setNeedRound(t, was.need);
}

/* ---------- Needs a mock (his task "Needs Mock when thinking") ---------- */
/* His words: "it will simply add a line to Claude to Mock first, if round and mock, then the round should come with an
   accompanying mock." Designed in Needs a Mock, Round 1. A task marked by hand, on any open task, a round waiting or
   not. Its mark is a page laid out in blocks (A1), an outline in the hat's gray, beside the hat. It comes off by itself
   once Claude's Mocks note is on the task (B1). */
const MOCK_PATHS = '<path d="M3 4h18v16H3z"/><path d="M3 8.6h18"/><path d="M6.4 12h4.8v4.6H6.4z"/><path d="M14 12.4h4M14 16.2h4"/>';
const mockSvg = size => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true" focusable="false">${MOCK_PATHS}</svg>`;
const mockSpan = (size = 14) => h('span', { class: 'mock-ic', 'aria-hidden': 'true', html: mockSvg(size) });
const needsMock = t => !!(t && t.needMock === true && isOpenTask(t));
function setNeedMock(t, on) { if (on) t.needMock = true; else delete t.needMock; }
/* What a task's rows wear beside the hat: a mark with nothing to open. */
const mockMark = (t, cls = '') => (needsMock(t) ? h('span', { class: 'mock-mark' + (cls ? ' ' + cls : ''), role: 'img', 'data-task': t.id, 'aria-label': 'Needs a mock: ' + t.text, title: 'Needs a mock', html: mockSvg(14) }) : null);
/* What Claude is told (M1, 4 and 5), at the end of the task's message: on Build it, and with a wizard round. */
const MOCK_LINE = 'Make a mock first, before you build any of it: something I can open and look at, with how it is now beside it when it changes something. Show it to me, put it in this task\'s Mocks note, and wait for my answer.';
const ROUND_MOCK_LINE = 'Make a mock to go with the round: something I can open and look at, showing what its questions ask about. The questions name it, and I get the two together. Put it in this task\'s Mocks note.';
/* For Claude: a line in a task's copy and the milestone's (Needs a Wizard Round, B1: always a wizard round). A copy that
   asks for a brainstorm leaves the mock out: a brainstorm asks for none (mock false). */
function needWords(t, mock = true) {
  const r = needsRound(t) ? (t.round ? 'its next wizard round' : 'a wizard round') : '', m = mock && needsMock(t);
  return r || m ? 'Needs ' + (r ? r + (m ? ', with a mock,' : '') : 'a mock') + ' before any work.' : '';
}

/* What a task's rows wear: the outline while it needs a round, else its round's gray or teal. A hat shows on an open
   task only: a ticked, waiting or archived task keeps its round, and wears none. */
function hatOf(t) {
  if (!t || !isOpenTask(t)) return '';
  if (needsRound(t)) return 'need';
  return t.round ? hatKind(t) : '';
}
