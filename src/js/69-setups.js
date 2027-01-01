/*
  The setups that run on this PC, and whether they are old (Check T3 Links, Round 1, C1: "Claude code, T3, and other
  setup should appear under the logo, and proxima will also tell you to update"). Each script in src/setup that runs on
  the PC and writes into the Claude folder carries a number, SETUP, raised when the PC has to run it again, and says it
  in what it writes: Claude Code's hooks in each session's file, the T3 watcher in t3/watch.json. One that says a smaller
  number than the script this page carries, or none, is old: a line under the logo with Get the setup, until it has run,
  and a word from whoever holds the reports, once. The folder links' setup writes nothing the city could read, so it
  cannot be told apart.

  The city's skill on claude.ai is told of in the same place (his task "Update the city's skill on Claude.ai by itself":
  "The end goal is that the one on Claude.ai is always the newest."). claude.ai can take it from the city's repository by
  itself; the line is for when it did not. The page carries the skill's version (SKILL_VERSION), the T3 watcher says the
  one claude.ai has, as this PC last saw it. It is old once this PC looked again an hour or more after the newer one
  reached this city, so an update on its way is not trouble. Update with Claude starts a conversation in T3 that uploads
  it, and claude.ai's own question there waits for your yes. Kept in this browser: when the newer one came, what was sent,
  and how it ended. Claude's last line there says whether it worked; when it did not, or no word came for an hour, the line
  stays and says so, with Try again (his task "Keep the warning when Claude could not update the skill").

  Once you let them, the setups update themselves (his task "Let the T3 and Claude Code setups update themselves": "When a
  newer setup comes with the city I pushed, the one running on my PC should notice it, make sure it really is mine, and
  update itself. The leader tells me it happened. I allow it once, and I can turn it off."). The allow is kept in this
  browser, off until given: under the logo on an old setup's line, or in Settings, Links. With it on, an old setup is
  asked of the T3 watcher (t3/update-<id>.json, naming the setup and its number, never the script: the watcher takes
  that from the city's repository on GitHub itself). Meanwhile its line and the maintenance call wait; whoever holds
  the reports says once it is done. A try the watcher says failed leaves a calm line, with why and that it tries again by itself; only
  the third brings the old line and the maintenance call (his task "Keep a first failed try quiet": "It could say it will
  try again, and call you only after a few tries have failed.").
*/
const Setups = (() => {
  const ALL = [
    { id: 'claude', name: 'Claude Code', so: 'so Check T3 can miss', file: 'nullovation-claude-status.py', script: CLAUDE_SETUP_PY, here: () => ClaudeWork.setupHere(),
      first: 'Double-click it and pick a folder, then connect that same folder here.',
      again: () => 'Double-click it and pick ' + (ClaudeWork.folderName() || 'the same folder') + ' again.' },
    { id: 't3', name: 'T3', so: 'so T3 and attacks can miss things', file: 'nullovation-t3-links.py', script: T3_SETUP_PY, here: () => T3.setupHere(),
      first: 'Double-click it, then press Test T3 link here.', again: () => 'Double-click it, and it takes over from the old one.' },
  ];
  for (const x of ALL) x.newest = +(/^SETUP = (\d+)/m.exec(x.script) || [0, 0])[1];
  const isOld = x => { const n = x.here(); return n != null && n < x.newest; };
  const find = id => ALL.find(x => x.id === id);
  function get(id) {
    const x = find(id);
    downloadBlob(new Blob([x.script], { type: 'text/x-python' }), x.file);
    toast('Saved ' + x.file + '. ' + (isOld(x) ? x.again() : x.first));
  }
  /* ---------- updating themselves ---------- */
  const AUTO_KEY = 'nullovation-city:setupsUpdate';    // '1' once you let the setups on this PC update themselves
  const ON_ITS_WAY = 2 * 60e3;                         // an old setup's line waits this long for the watcher, from the first ask
  const ASK_AGAIN = 10 * 60e3;                         // and one still old is asked for again this often: GitHub may not have had it yet
  const asked = new Map();                             // a setup's id: { n, first, last }, for this visit
  const auto = () => { try { return localStorage.getItem(AUTO_KEY) === '1'; } catch (e) { return false; } };
  const word = () => (typeof T3 !== 'undefined' && T3.updates ? T3.updates() : null);   // the watcher's, from one that takes a newer setup
  const can = () => !!word();
  const stopped = x => { const w = word(); return (w && w.failed.find(f => f.id === x.id && f.setup === x.newest)) || null; };   // the try of it that failed, with why
  /* How many tries of it failed, kept in this browser, each told from the last by when the watcher made it. A reload asks
     at once, so tries close together count as one: a minute without internet is one failed try, however often you reload. */
  const TRIES_KEY = 'nullovation-city:setupTries', CALL_AFTER = 3, CLOSE = ASK_AGAIN / 2;
  let tries = (() => { try { const r = JSON.parse(localStorage.getItem(TRIES_KEY)); return r && typeof r === 'object' ? r : {}; } catch (e) { return {}; } })();   // a setup's id: { n, count, at }
  function keepTries() { try { localStorage.setItem(TRIES_KEY, JSON.stringify(tries)); } catch (e) { /* this visit only */ } }
  function failures(x) {
    const no = stopped(x), t = tries[x.id], same = t && t.n === x.newest;
    if (!no) return 0;
    if (same && Math.abs((no.at || 0) - t.at) < CLOSE) return t.count;
    tries[x.id] = { n: x.newest, count: same ? t.count + 1 : 1, at: no.at || 0 };
    keepTries();
    return tries[x.id].count;
  }
  /* One that failed and is tried again by itself: nothing for you to do yet. */
  const trying = x => { const a = asked.get(x.id); return auto() && can() && !!stopped(x) && !(a && a.lost) && failures(x) < CALL_AFTER; };
  const coming = x => { const a = asked.get(x.id); return auto() && can() && !stopped(x) && !!a && a.n === x.newest && Date.now() - a.first < ON_ITS_WAY; };
  function setAuto(on) {
    try { if (on) localStorage.setItem(AUTO_KEY, '1'); else localStorage.removeItem(AUTO_KEY); } catch (e) { /* this visit only */ }
    asked.clear();
    tries = {}; keepTries();
    check();
  }
  /* Asks the watcher for each old setup, all in one file, and again while one stays old. */
  let again = 0;
  function tend(old) {
    clearTimeout(again);
    if (!old.length || !auto() || !can()) return;
    const now = Date.now(), due = old.filter(x => { const a = asked.get(x.id); return !a || a.n !== x.newest || now - a.last >= ASK_AGAIN; });
    for (const x of due) { const a = asked.get(x.id); asked.set(x.id, { n: x.newest, first: a && a.n === x.newest ? a.first : now, last: now }); }
    if (due.length) {
      const id = uid('up');
      ClaudeWork.write('t3/update-' + id + '.json', JSON.stringify({ app: 'nullovation-city', kind: 't3-update', version: 1, id, at: now, setups: due.map(x => ({ id: x.id, setup: x.newest })) }))
        .catch(() => { for (const x of due) Object.assign(asked.get(x.id), { first: 0, lost: true }); check(); });     // no writing there: its line says it is old, as before, and the ask waits its turn
    }
    again = setTimeout(check, 20e3);                   // a wait that ran out shows the line, and the next ask goes
  }
  function allow() {
    setAuto(true);
    toast('The setups update themselves from now on. Settings, Links turns it off.');
  }
  const updated = () => (word() || { done: [] }).done.filter(d => find(d.id) && !isOld(find(d.id)));   // those that updated themselves this week
  /* What the reports' holder says: each old one that is not on its way or tried again, a page of its own, once for each number; each one
     that updated itself this week, once; and the skill on claude.ai. */
  const notices = () => [...ALL.filter(x => isOld(x) && !coming(x) && !trying(x)).map(x => ({ key: 'setup:' + x.id + ':' + x.newest, act: { label: 'Get the setup', run: () => get(x.id) },
    line: 'Maintenance call: the ' + x.name + ' setup on this PC is old, ' + x.so + '. Get the new one and run it.' })),
    ...updated().map(d => ({ key: 'setup-done:' + d.id + ':' + d.to, back: true, line: 'Maintenance done: the ' + find(d.id).name + ' setup on this PC updated itself.' })),
    ...skillNotice()];
  function skillNotice() {
    const is = skillState();
    return is !== 'old' && is !== 'failed' ? [] : [{ key: is === 'old' ? 'skill:' + SKILL_VERSION : 'skill-failed:' + st.sent, act: skillAct(is), line: 'Maintenance call: ' + skillWords(is).replace(/^The/, 'the') }];
  }
  /* ---------- the skill on claude.ai ---------- */
  const KEY = 'nullovation-city:skill', GRACE_MS = 3600e3, REPO = 'https://github.com/AbdurrahmanKh/nullovation-city', PLUGINS = 'https://claude.ai/customize/plugins';
  let st = (() => { try { const r = JSON.parse(localStorage.getItem(KEY)); return r && typeof r === 'object' ? r : {}; } catch (e) { return {}; } })();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* this visit only */ } };
  const older = (a, b) => { const x = a.split('.').map(Number), y = b.split('.').map(Number); for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) < (y[i] || 0); return false; };
  /* '' while there is nothing to say, 'old', 'sent' while Claude is at it, or 'failed' once it ended with the old one still there */
  function skillState() {
    if (st.version !== SKILL_VERSION) { st = { version: SKILL_VERSION, at: Date.now() }; save(); }
    const has = T3.skillHere();
    if (!has || !older(has.version, SKILL_VERSION)) return '';
    if (!st.sent) return has.at > st.at + GRACE_MS ? 'old' : '';
    const w = st.thread ? T3.watchedThread(st.thread) : null, is = w ? T3.T3_STATE[w.status] : '', end = w ? endOf(w, is) : null;
    if (end && JSON.stringify(end) !== JSON.stringify(st.end)) { st.end = end; save(); }      // kept: T3 lists a conversation for a day
    if (is === 'working' || is === 'waiting') { if (st.end) { delete st.end; save(); } return 'sent'; }      // gone on with after its end, too
    if (!st.end) return Date.now() - st.sent < GRACE_MS ? 'sent' : has.github ? 'old' : 'failed';
    if (st.end.ok && has.at <= st.end.at + GRACE_MS) return '';                              // updated, and this PC has not looked since
    return has.github ? 'old' : 'failed';
  }
  /* How its conversation ended, by the last line skillAsk asks for: { ok, at, why }, null with no reply read yet. */
  function endOf(w, is) {
    const text = T3.lastOf(w), at = (w.last && w.last.at) || w.updated || st.sent;
    if (is === 'failed') return { ok: false, at, why: 'its conversation stopped' };
    if (is !== 'done' || !text) return null;
    const no = /^[\s*_>`-]*not updated\b[\s*_:]*(.*)$/im.exec(text), yes = /^[\s*_>`-]*updated\b[\s*_:]*v?(\d+(?:\.\d+)+)/im.exec(text);
    if (no || !yes) return { ok: false, at, why: no ? cutWord(Markdown.plain(no[1]), 160).replace(/\.$/, '') : '' };
    return older(yes[1], SKILL_VERSION) ? { ok: false, at, why: 'it found only ' + yes[1] } : { ok: true, at, why: '' };
  }
  function skillWords(is) {
    const has = T3.skillHere(), both = 'it has ' + has.version + ', and ' + SKILL_VERSION + ' is out.';
    if (is !== 'failed') return 'The city\u2019s skill on claude.ai is old: ' + both + (has.github ? ' Press Check for updates there.' : '');
    const why = !st.end ? 'no word came from T3' : st.end.ok ? 'it said it did, and the old one is still there' : st.end.why;
    return 'Claude did not update the city\u2019s skill on claude.ai' + (why ? ': ' + why : '') + '. Still old: ' + both;
  }
  const skillAct = is => (T3.skillHere().github ? { label: 'Open claude.ai', run: () => window.open(PLUGINS, '_blank', 'noopener') } : { label: is === 'failed' ? 'Try again' : 'Update with Claude', run: updateSkill });
  const skillAsk = () => ['# Update the skill on claude.ai', '', 'Nullovation City\u2019s skill on my claude.ai account is ' + T3.skillHere().version + ', and ' + SKILL_VERSION + ' is out. Update my account\u2019s copy.', '',
    '1. Take the newest source into a new folder in your temp folder, never in this one: git clone --depth 1 ' + REPO,
    '2. In that clone, run python tools/pack_skill.py --plugin <another new temp folder>. It checks the skill against claude.ai\u2019s limits and prints the plugin\u2019s folder. Its version has to be ' + SKILL_VERSION + ' or newer; if it is not, stop and say so.',
    '3. Save that folder to my account with your SavePlugin tool. It takes the place of the nullovation-city I uploaded before. The tool asks me first: wait for my yes.',
    '4. With no SavePlugin tool, or when it says the plugin can only be uploaded on claude.ai, run python tools/pack_skill.py <that temp folder> instead, and tell me where the nullovation-city.skill file is, to upload at ' + PLUGINS + '.', '',
    'Change nothing else, and commit nothing. End with one short line, in exactly one of these two forms, since the city reads it: "Updated: <the version claude.ai has now>" once SavePlugin saved it, or "Not updated: <what stopped it, in a few words>", also when I said no or have to upload it myself.'].join('\n');
  let sending = false;
  async function updateSkill() {
    const no = T3.why() || (!Cafe.folder() ? 'T3 is not heard from. Open T3 first' : '');
    if (no) { toast(no + '.', 'error'); return; }
    if (sending || !['old', 'failed'].includes(skillState())) return;
    sending = true;
    const list = T3.AGENTS.filter(x => x.model), was = { ...st };
    st = { version: st.version, at: st.at, sent: Date.now() }; save(); check();
    const failed = why => { st = was; save(); check(); toast('The skill was not sent to Claude: ' + String(why || 'T3 did not take it').replace(/\.$/, '') + '.', 'error'); };
    const gone = await T3.send({ project: null, folder: Cafe.folder(), text: skillAsk(), title: 'Update the skill on claude.ai', agent: list.find(x => /sonnet/i.test(x.model)) || list[0],
      effort: T3.EFFORTS.find(e => e.id === 'medium'), ultracode: false, kind: 'skill', on: a => {
        if (a.ok) { st.thread = String(a.thread || ''); st.env = String(a.env || ''); save(); check(); } else if (!a.late) failed(a.error);
      } });
    sending = false;
    if (gone) toast('Sent to Claude: the skill on claude.ai.');
  }
  const line = (id, words, act, calm) => h('div', { class: 'save-alert' + (calm ? ' calm' : ''), 'data-setup': id }, h('span', null, words + ' '), act ? h('button', { class: 'linkish', type: 'button', onclick: act.run }, act.label) : null);
  function skillLine(is) {
    if (!is) return [];
    const look = st.thread && st.env ? { label: 'Check T3', run: () => T3.follow(T3.threadHref(st.env, st.thread)) } : null;
    if (is === 'sent') return [line('skill', 'Claude is updating the city\u2019s skill on claude.ai. It asks for your yes in T3.', look, true)];
    const l = line('skill', skillWords(is), skillAct(is));
    if (is === 'failed' && look) l.append(h('span', null, ', or '), h('button', { class: 'linkish', type: 'button', onclick: look.run }, look.label));
    return [l];
  }

  let shown = '', waited = 0;
  function check() {
    const all = ALL.filter(isOld);
    tend(all);
    const old = all.filter(x => !coming(x)), offer = !auto() && can(), is = skillState();   // one on its way has no line yet
    clearTimeout(waited);
    if (is === 'sent' && Date.now() - st.sent < GRACE_MS) waited = setTimeout(check, st.sent + GRACE_MS - Date.now() + 1000);      // no word by then: the line says so
    const sig = JSON.stringify([old.map(x => [x.id, (stopped(x) || {}).why || '', trying(x)]), offer, updated().map(d => d.id + d.to), is && [is, T3.skillHere().version, T3.skillHere().github, st.thread, skillWords(is)]]);
    if (sig === shown) return;
    shown = sig;
    const box = $('#setupAlert');
    box.replaceChildren(...old.map(x => { const no = stopped(x);
      if (trying(x)) return line(x.id, 'The ' + x.name + ' setup on this PC is old and could not update itself yet: ' + no.why + ' It tries again by itself within ' + ASK_AGAIN / 60e3 + ' minutes.', null, true);
      const l = line(x.id, 'The ' + x.name + ' setup on this PC is old, ' + x.so + '.' + (no ? ' It could not update itself: ' + no.why : ''), { label: 'Get the setup', run: () => get(x.id) });
      if (offer) l.append(h('span', null, ', or '), h('button', { class: 'linkish', 'data-allow': '', type: 'button', onclick: allow }, 'let the setups update themselves'));
      return l; }), ...skillLine(is));
    box.hidden = !old.length && !is;
    if (typeof Proxima !== 'undefined') Proxima.usage();
    if (typeof Settings !== 'undefined' && Settings.isOpen()) Settings.refresh();
  }
  /* Settings, Links: what stands in the switch's way. */
  const autoNote = () => (can() ? '' : 'The T3 watcher does the updating, and the one on this PC does not yet: run the newest T3 setup once.');
  return { get, check, notices, isOld: id => isOld(find(id)), auto, setAuto, autoNote };
})();
