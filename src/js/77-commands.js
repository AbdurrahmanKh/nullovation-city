/* ---------- The leader's commands: one button beside New talk (Leader Commands, Round 1) ----------
   His task "More Actions by the leader" in Nullovation City Hall, Leader Large Panel: "I want a more commands for the
   leader where I can from one button do the following: 1. start an attack 2. start a quick one-click attack 3. archive
   the finished tasks. and if you can suggest useful stuff here I am open to ideas."
   - The button and its list are the leader's panel's (77-chat.js, A1: "Beside New talk", "Commands"). Here is what the
     list holds for a building: each line says what it would do there right now, and one that cannot run is greyed and
     says why (B1, 1).
   - Start an attack opens the Attack panel with the building picked, or the attack that runs there (2). Archive done
     tasks puts all of them away at once, with no question first and an Undo after (4). Start the next task sends the next
     one Claude can do (C1, 5); Check what is done and Suggest new tasks are each a talk of their own (6, 7). Its round asks
     Add, Idea or No: a task, a note with the idea bulb, or nothing (his task "Suggest new tasks asks Add or No and Idea":
     "a task can wait in the city as long as I want").
   - Take it from here, the one-click attack (3), opens the same window the wheel does (75-oneclick.js).
   - I'm leaving, and I'm back once told, only while an attack runs in the building (his task "Tell an attack's leader I'm
     leaving, so it goes on without me": "with no attack, there is no such command").
   - Where Claude does not run, on a phone or with T3 kept out of the city, Archive done tasks is there alone.
   - Commands of his own (Your Own Commands, Round 1), each of one building ("should be per project"), under the city's:
     a name, what Claude gets, and a sign he picks. A press sends it at once, as a new talk. Add a command and the pencil
     on a line turn the list into a form; what is half written there waits until Save or Cancel. Only he writes them.
   - A pressed command stands in the conversation as one: a teal bubble, its sign in a square at its front (readBack).
   - Later, his word: Commit the changes, typing / ("I might add /btw or other T3 commands"), the same list on the wheel. */
const Commands = (() => {
  const TRY_AGAIN = 3 * 60e3;                                // how long a task just sent is left alone while T3 answers
  const sentNow = new Map();                                 // a task: when it was sent from here, until its thread is known
  const CHECK = 'Check what is done', SUGGEST = 'Suggest new tasks', TAKE = 'Take it from here';
  const CITYS = { [CHECK]: 'tick', [SUGGEST]: 'bulb', [TAKE]: 'leader' };      // the city's own that are a talk with Claude, and their signs
  const CARRIER = 'Pick what to add next';                   // the task a round of suggestions hangs on: a round needs one

  /* Why Claude cannot be started from this building, in a few words, or ''. */
  const cannot = p => (T3.why() ? 'Connect the Claude folder first' : !OpenInClaude.folderFor(p) ? 'T3 needs a folder link' : '');
  const sent = t => Date.now() - (sentNow.get(t.id) || 0) < TRY_AGAIN;
  const claudeRuns = () => typeof T3 !== 'undefined' && T3.tiles() !== 'claude' && !touchScreen();

  /* The next task Claude can do: in the status card's order, the pinned one first, then what is due soon, then the
     building's own. Not an errand, nor one that waits for your answers, nor one with a conversation of its own, which is
     started already, nor one of an attack that runs here. */
  function next(p) {
    const run = Attack.live().find(r => r.p.id === p.id), taken = new Set();
    if (run) for (const x of [...run.a.tasks.filter(y => !y.let), ...(run.a.waves || []).flatMap(w => w.tasks || [])]) taken.add(x.id);
    const can = t => t.shift !== 'errand' && !taken.has(t.id) && !T3.latest(t) && !(t.round && !roundState(t).done) && !sent(t);
    return [...new Set([...bubbleTodos(p, Infinity).list, ...openTasks(p)])].find(can) || null;
  }
  /* A task that needs its round is thought through first, as in Claude's panel; one whose round is answered is built. */
  const thinks = t => needsRound(t) || (t.shift === 'think' && !t.round);
  function startNext(p, t, onThread) {
    const o = OpenInClaude.forTask(p, t), think = thinks(t);
    sentNow.set(t.id, Date.now());
    return T3.send({ project: p, folder: OpenInClaude.folderFor(p), text: think ? o.think('t3') : o.text('t3'), title: (think ? 'Think: ' : '') + t.text, task: t, kind: think ? 'think' : 'build',
      onThread: x => { sentNow.delete(t.id); onThread({ id: x.thread, env: x.env, title: t.text }, t); }, failed: () => { sentNow.delete(t.id); Chat.refresh(); } });
  }

  /* ---------- what Claude gets ---------- */
  /* Each begins with its name, which it goes by in the conversation (readBack). */
  function checkText(p) {
    const L = ['# Command: ' + CHECK, '', 'Go through this building\'s open tasks and tell me which ones are done already.', '',
      '1. Read what each task asks for in the city\'s summary, which the nullovation-city skill finds: its description, its notes and its round. They are listed below.',
      '2. Look for it in the project itself: its files, its history in git, what runs. Only look: change nothing, and start none of them.',
      '3. A task is done only when everything it asks for is there and you saw it. When a part is missing it is half done: say what is left. When you cannot tell from this computer, say so and do not guess.',
      '4. Send one update with the nullovation-city skill: a `done` change for each task that is done, naming it by its id below (`taskId`) with its title, which asks me to tick it. Nothing else goes in it: no new tasks, no notes, no new descriptions. When none is done, send nothing.',
      '5. Reply in a few lines: the done ones, each with where you saw it; the half done ones, each with what is left; then how many are not started.', '',
      '## Open tasks (' + openTasks(p).length + ')'];
    const open = openTasks(p), named = new Set();
    for (const m of [...p.milestones, null]) {
      const ts = open.filter(t => (m ? t.milestoneId === m.id : !named.has(t.id)));
      if (!ts.length) continue;
      ts.forEach(t => named.add(t.id));
      L.push('', '### ' + (m ? m.name : 'No milestone'));
      for (const t of ts) L.push('- ' + t.text + ' [id ' + t.id + ']' + (t.shift === 'errand' ? ' (done away from the computer: leave it)' : T3.isWorking(p, t) ? ' (Claude is at work on it now: leave it)' : ''));
    }
    return L.join('\n');
  }
  const suggestText = () => ['# Command: ' + SUGGEST, '', 'Study this project and suggest what to add to it next, as a decision wizard round I pick from.', '',
    '1. Look first: its description, its open and done tasks and its notes in the city\'s summary, which the nullovation-city skill finds, then the project itself in this folder: what it does today, what is half there, and what someone using it would miss.',
    '2. Write the round with the d-wizard skill: at most 10 suggestions, the best first, in one table I answer Add, Idea or No for each. Every one is a task by itself, and says how it is today, what you suggest, and why it is worth it here. Leave out what is a task or an idea in its notes already, and what was decided against.',
    '3. Send it in one update with the nullovation-city skill: add a task named "' + CARRIER + '" and attach the round to it. When that task is open already, attach the round to it and add no other.',
    '4. Start none of them, and end your turn. When I say done, read my answers and send them in one update: each one I picked Add as a task with its description, each one I picked Idea as a note of its own (add-note with "icon": "bulb" and no kind, its title the idea, its text the description), nothing for a No, and ask to tick off "' + CARRIER + '".'].join('\n');

  /* ---------- the lines ---------- */
  /* Each is { id, icon, name, say, tip, off, rule, run(v) }; run gets what the panel lends it: talk(name, text), which
     starts a talk of its own, open(thread, task), which shows a conversation there, and leave(), which closes the large
     view for a panel of the city's. */
  function lines(p) {
    const done = p.todos.filter(canArchive).length, archive = { id: 'archive', icon: 'archive', name: 'Archive done tasks', off: !done, say: !done ? 'None to archive' : done === 1 ? '1 task' : 'All ' + done + ' of them',
      tip: done ? 'They go to the archive now, with Undo. By themselves they go 7 days after their tick' : '', run: () => FullView.archiveDone(p) };
    if (!claudeRuns()) return [archive];
    const no = cannot(p), why = no ? T3.why() || 'T3 works in the building’s folder: add a link to a folder on this computer' : '', open = openTasks(p).length, run = Attack.tally(p), t = no ? null : next(p);
    const line = (id, icon, name, off, say, tip, go) => ({ id, icon, name, off: !!off, say: off || say, tip: off ? (off === no ? why : '') : tip, run: go });
    const away = run ? Attack.leaving(p) : null;               // told to its leader, under Open the attack
    return [
      run ? line('attack', 'attack', 'Open the attack', '', run.words, 'Opens the attack that runs here', x => { x.leave(); Attack.openOn(p); })
        : line('attack', 'attack', 'Start an attack', no || (open ? '' : 'Nothing open here'), plural(open, 'open task', 'open tasks'), 'Opens the Attack panel with this building picked', x => { x.leave(); Attack.openOn(p); }),
      ...(away ? [away.on ? line('leave', 'sun', 'I\u2019m back', '', 'What it asks waits for you again', 'What comes up in this attack waits for you again', () => Attack.tell(p, false))
        : line('leave', 'moon', 'I\u2019m leaving', '', away.name + ' goes on with the attack', 'What Claude asks in this attack gets what it recommends, from a minute on, until you\u2019re back. How something looks and what only you know still wait for you', () => Attack.tell(p, true))] : []),
      OneClick.command(p),
      { ...line('next', 'caretR', 'Start the next task', no || (t ? '' : open ? 'None that Claude can start' : 'Nothing open here'), t && t.text, t && (thinks(t) ? 'Claude writes a wizard round on it first: ' : 'Claude starts on it in T3: ') + t.text, x => startNext(p, t, x.open)), rule: true },
      line('check', CITYS[CHECK], CHECK, no || (open ? '' : 'Nothing open here'), open === 1 ? 'Looks at the open task' : 'Goes through the ' + open + ' open tasks', 'Claude looks for each in the project, and asks to tick the ones that are done', x => x.talk(CHECK, checkText(p))),
      line('suggest', CITYS[SUGGEST], SUGGEST, no, 'As a wizard round', 'Claude studies the project; what you pick becomes tasks, or ideas in its notes', x => x.talk(SUGGEST, suggestText())),
      archive,
      ...[...ownOf(p).map(c => ({ ...line('own-' + c.id, c.icon, c.name, no, oneLine(c.text), cutWord(c.text, 300), x => x.talk(c.name, '# Command: ' + c.name + '\n\n' + c.text)), own: c.id })),
        { ...line('add', 'plus', 'Add a command', '', 'For this building only', 'A command you write yourself, in ' + p.name + ' alone'), form: '' }].map((l, i) => (i ? l : { ...l, rule: true })),
    ];
  }

  /* ---------- commands of his own ---------- */
  const ownOf = p => p.commands || [], oneLine = s => String(s).replace(/\s+/g, ' ').trim();
  const SIGN_NAMES = { chat: 'Speech bubble', terminal: 'Terminal', doc: 'Page', web: 'Globe', star: 'Star', flag: 'Flag', disk: 'Disk', repeat: 'Two arrows', chart: 'Chart', book: 'Book' };
  const drafts = new Map();                                  // a building and a command, '' for a new one: what is written in its form and not saved
  const saved = (p, id) => { const c = ownOf(p).find(x => x.id === id); return c ? { name: c.name, text: c.text, icon: c.icon } : { name: '', text: '', icon: COMMAND_SIGNS[0] }; };
  function touched(p, id) { const d = drafts.get(p.id + '|' + id), c = saved(p, id); return !!d && (d.name !== c.name || d.text !== c.text || d.icon !== c.icon); }
  function keep(p, list) { if (list.length) p.commands = list; else delete p.commands; changed(p, { touch: false, redraw: false }); }
  /* The form, in the list's place. ids begins its parts' ids; back(id) shows the list again, the focus on that line. */
  function form(p, id, ids, back) {
    const key = p.id + '|' + id, was = ownOf(p).some(c => c.id === id), d = (touched(p, id) && drafts.get(key)) || saved(p, id), here = 'own-' + id;
    drafts.set(key, d);
    const ready = () => !!oneLine(d.name) && !!d.text.trim(), leave = to => { drafts.delete(key); back(to); };
    const save = () => {
      if (!ready()) return;
      const c = { id: id || uid('cm'), name: oneLine(d.name), text: d.text.trim(), icon: d.icon }, l = [...ownOf(p)], i = l.findIndex(x => x.id === c.id);
      if (i < 0) l.push(c); else l[i] = c;
      keep(p, l);
      leave('own-' + c.id);
    };
    const remove = () => {
      const i = ownOf(p).findIndex(c => c.id === id), c = ownOf(p)[i];
      if (!c) { leave('add'); return; }
      keep(p, ownOf(p).filter(x => x !== c));
      leave('add');
      toast('Deleted the command ' + c.name + '.', '', { label: 'Undo', run: () => {
        const q = getProject(p.id);
        if (!q || ownOf(q).some(x => x.id === c.id)) return;
        keep(q, [...ownOf(q).slice(0, i), c, ...ownOf(q).slice(i)]);
        Chat.refresh();
      } });
    };
    const go = h('button', { id: ids + '-save', class: 'btn btn-accent btn-small', type: 'button', onclick: save }, 'Save');
    const fit = () => { text.style.height = 'auto'; text.style.height = clamp(text.scrollHeight + 4, 96, 280) + 'px'; };
    const name = h('input', { id: ids + '-name', class: 'field', type: 'text', dir: 'auto', maxlength: '60', autocomplete: 'off', placeholder: 'Two or three words', oninput: () => { d.name = name.value; go.disabled = !ready(); },
      onkeydown: e => { if (e.key === 'Enter' && !e.isComposing && !e.ctrlKey && !e.metaKey) { e.preventDefault(); text.focus(); } } });
    const text = h('textarea', { id: ids + '-text', class: 'field', rows: '4', dir: 'auto', maxlength: '8000', placeholder: 'Write it as you would to ' + News.speakerOf(p).name, oninput: () => { d.text = text.value; go.disabled = !ready(); fit(); } });
    name.value = d.name; text.value = d.text; go.disabled = !ready();
    const signs = h('div', { class: 'ch-own-signs', role: 'group', 'aria-label': 'Sign' }, COMMAND_SIGNS.map(s => h('button', { class: 'ch-own-sign', type: 'button', 'data-sign': s, 'aria-pressed': String(s === d.icon), 'aria-label': SIGN_NAMES[s], title: SIGN_NAMES[s], html: iconSvg(s, 16),
      onclick: () => { d.icon = s; for (const b of signs.children) b.setAttribute('aria-pressed', String(b.dataset.sign === s)); } })));
    arrowKeys(signs, '.ch-own-sign');
    requestAnimationFrame(() => { if (text.isConnected) fit(); });
    return h('div', { class: 'ch-menu ch-cmd-list ch-own', role: 'group', 'aria-labelledby': ids + '-title', onkeydown: e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); e.stopPropagation(); save(); } } },
      h('div', { class: 'ch-own-h' }, h('button', { id: ids + '-back', class: 'icon-btn', type: 'button', 'aria-label': 'Back to the commands', title: 'Back to the commands: what you wrote waits here', html: iconSvg('caretR', 11), onclick: () => back(was ? here : 'add') }), h('b', { id: ids + '-title' }, was ? 'Change the command' : 'Add a command')),
      h('label', { for: ids + '-name' }, 'Name'), name, h('label', { for: ids + '-text' }, 'What Claude gets'), text, h('p', { class: 'ch-own-l' }, 'Sign'), signs,
      h('div', { class: 'ch-own-foot' }, go, h('button', { id: ids + '-cancel', class: 'btn btn-quiet btn-small', type: 'button', onclick: () => leave(was ? here : 'add') }, 'Cancel'),
        was ? h('button', { id: ids + '-delete', class: 'icon-btn ch-own-del', type: 'button', 'aria-label': 'Delete this command', title: 'Delete this command', html: iconSvg('bin', 16), onclick: remove }) : null));
  }

  /* A command as it stands in the conversation, read from what Claude got: its name, its sign, and its words without the
     lines the city puts over them. plain: his own words, shown as typed. null for any other message. A conversation his
     secretary's panel sent on to this building's leader stands the same way (79-secretary.js). */
  function readBack(p, text) {
    const on = /^(?:Project: .*\n(?:Leader: .*\n)?\n)?# My conversation with (.+)(?:\n+|$)/.exec(String(text).trim());
    if (on) return { name: 'Your conversation with ' + on[1].trim(), icon: 'chat', words: String(text).trim().slice(on[0].length).trim(), plain: false };
    const m = /^(?:Project: .*\n(?:Leader: .*\n)?\n)?# (?:Command: (.+)|(Take it from here): .*(?:\nProject: .*)?(?:\nLeader: .*)?)(?:\n+|$)/.exec(String(text).trim());
    if (!m) return null;
    const name = (m[1] || m[2]).trim(), c = ownOf(p).find(x => x.name === name);
    return { name, icon: c ? c.icon : CITYS[name] || COMMAND_SIGNS[0], words: String(text).trim().slice(m[0].length).trim(), plain: !!c || !CITYS[name] };
  }
  return { lines, form, touched, readBack, startNext, cannot, thinks, sent,      // the secretary's Start on it is the same start (79-secretary.js)
    _test: { next, checkText, suggestText, sentNow } };
})();
