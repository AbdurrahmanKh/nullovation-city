/* ---------- Take it from here, the one-click attack (his task "The one-click-attack"; The One-Click Attack, Round 1, and
   Round 2 on its mock) ----------
   His words: "I right click a building I click something along these lines ... and then the leader will do what he thinks is
   best for the project", and "it will come back to me with a branch to test, so it doesn't ruin anything if it gets stuff
   wrong."
   - Where it starts: a button beside Enter on the building's wheel, and a line in its leader's commands, both greyed with
     why where it cannot. Both open the warning, where you pick a normal attack or a rushed one, and the pick starts it.
   - The leader reads the open tasks it may take (pool), on the case board Analyze has, picks at most as many as Settings,
     T3 says, and they start by themselves, in no waves. What it may take, and the copies of all of it, go with your click:
     what Claude writes only names tasks. The watcher runs it (one, in src/setup/nullovation-t3-links.py).
   - The work goes on a branch of the attack's own, never on the building's. Once its full tests passed it waits for you:
     Try it in my folder, Keep it, Throw it away, and Take it out on one task (A1: the next attack there starts once you
     decide). A rushed one answers its own rounds; how something looks still waits for you.
   - Kept, the work is on main and pushed, its tasks are ticked, and the rounds Claude answered are yours. Thrown away, the
     tasks are open as before and those rounds open again.
   Here is what is its own: what it may take, the warning, and what its rows, its leader and its last step say. Sending it,
   and its record, are with the other attacks' (75-attack.js); the report is every attack's (75-report.js). */
const OneClick = (() => {
  const POOL = 120;                                          // the most open tasks a leader reads (ONE_POOL in the helper)
  const READ_MAX = 115000;                                   // and the longest its reading may be
  const MOVE_MS = 20000;                                     // how long a press waits for the watcher
  const KEEPS = 'Its own branch keeps the work';
  const kit = () => Attack.kit;
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const first = p => Attack.leadName(News.speakerOf(p));
  const most = () => DB.city.oneMost;
  const upTo = () => (most() === 1 ? 'one open task' : 'up to ' + countWord(most()) + ' open tasks');
  /* Claude runs from here: not on a phone, nor with T3 kept out of the city. */
  const offered = () => typeof T3 !== 'undefined' && T3.tiles() !== 'claude' && !touchScreen();

  /* ---------- what it may take ---------- */
  /* The building's open tasks in its own order, the pinned one and what is due soon first. Left out, each with why: an
     errand, one let go of in an earlier attack, one whose round you began, a brainstorm, one Claude is at already or that
     asks you something, and in a normal attack one whose round waits for you (Round 1, B1; Round 2, r3). */
  function leaves(p, t, kind) {
    const rs = t.round ? roundState(t) : null;
    if (t.shift === 'errand') return 'done away from the screen';
    if (t.left) return 'the user let go of it in an earlier attack, and its branch keeps the work';
    if (rs && !rs.done) {
      if (rs.brainstorm) return 'its brainstorm waits for the user';
      if (rs.answered) return 'the user began to answer its wizard round';
      if (kind === 'normal') return 'its wizard round waits for the user';
    }
    if (T3.isWorking(p, t)) return 'Claude is at work on it already';
    const th = T3.latest(t), st = th && th.env ? T3.stateOf(p, t) : '';
    return st === 'waiting' || st === 'approval' ? 'Claude asks the user something in its conversation' : '';
  }
  function pool(p, kind) {
    const take = [], leave = [];
    for (const t of new Set([...bubbleTodos(p, Infinity).list, ...openTasks(p)])) { const why = leaves(p, t, kind); if (why) leave.push({ t, why }); else take.push(t); }
    return { take: take.slice(0, POOL), leave: [...leave, ...take.slice(POOL).map(t => ({ t, why: 'past the first ' + POOL }))] };
  }
  const reads = (p, kind) => pool(p, kind).take.map(t => t.id);

  /* ---------- where it starts ---------- */
  /* Why it cannot start on a building, in a few words and whole, or null. */
  function cannot(p) {
    const no = (say, tip = say) => ({ say, tip: endStop(tip) }), r = kit().runOf(p);
    if (r) return !r.a.one || stage(r.a) === 'run' ? no('An attack runs here already') : no('Its branch waits for you', 'Keep the branch of its last attack or throw it away, in the Attack panel. Then it can start another');
    if (kit().lockOf(p)) return no('Claude is reading its tasks');
    if (T3.why()) return no('Connect the Claude folder first', T3.why());
    if (!OpenInClaude.folderFor(p)) return no('T3 needs a folder link', 'T3 works in the building\u2019s folder: add a link to a folder on this computer');
    const stops = kit().blocked('try again'), w = T3.watched();
    if (stops) return no(!w ? 'The T3 watcher is not running' : !w.running ? 'T3 is closed' : 'Run the T3 setup again', stops);
    if (!T3.able('oneClick')) return no('Run the T3 setup again', 'Run the T3 setup again, in Settings, Links, so a building\u2019s leader can pick its own tasks');
    const f = kit().folderNo(p);
    if (f) return no(f.split(/[:.]/)[0], f);
    if (!openTasks(p).length) return no('Nothing open here');
    return ONE_KINDS.some(k => pool(p, k).take.length) ? null : no('Nothing here it can take', 'Every open task here is an errand, waits for you, or is one you let go of');
  }
  /* The watcher checks its folder for the answer above, while the wheel or the warning is open. */
  function check(p) {
    const f = OpenInClaude.folderFor(p);
    if (f && !T3.why()) { if (Attack.isOpen()) kit().askChecks(); else T3.checkFolders([f]); }
  }
  /* On the wheel, beside Enter (part 1): its button (b), and why it cannot, under it (say). Two pieces of the wheel, each as
     big as it looks, since the words may be wider than the button and Enter is right beside it. */
  function wheelButton(p, close) {
    const no = cannot(p), tip = first(p) + ' picks ' + upTo() + ' and starts on them. You pick how first';
    return { no: no ? no.tip : '', say: no ? h('p', { class: 'take-no' }, no.say) : null,
      b: h('button', { class: 'btn take-it' + (no ? ' off' : ''), type: 'button', 'aria-disabled': no ? 'true' : null, title: no ? no.tip : tip, onclick: () => { if (no) return; close(); warn(p); } },
        h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg('leader', 16) }), 'Take it from here') };
  }
  /* Enter and it side by side, their middle where Enter's was. */
  function beside(enter, { b, say }, top) {
    const gap = 8, we = enter.offsetWidth, tall = enter.offsetHeight, x = -Math.round((we + gap + b.offsetWidth) / 2), at = x + we + gap;
    Object.assign(enter.style, { transform: 'none', left: x + 'px' });
    Object.assign(b.style, { left: at + 'px', top: top + 'px', height: tall + 'px' });
    if (say) Object.assign(say.style, { left: at + Math.round((b.offsetWidth - say.offsetWidth) / 2) + 'px', top: top + tall + 4 + 'px' });
  }
  /* In its leader's commands (77-commands.js), under Start an attack. */
  function command(p) {
    const no = cannot(p);
    return { id: 'take', icon: 'leader', name: 'Take it from here', off: !!no, say: no ? no.say : first(p) + ' picks ' + upTo().replace(' open', ''), tip: no ? no.tip : first(p) + ' picks ' + upTo() + ' and starts on them. You pick how first',
      run: x => { x.leave(); warn(p); } };
  }

  /* ---------- the warning (part 2) ---------- */
  const leaderEl = (p, words) => {
    const sp = News.speakerOf(p), el = h('div', { class: 'take-lead' }, h('span', { class: 'take-lead-face' }, Leaders.face(sp.l || WORKER, 64)),
      h('div', { class: 'take-lead-body' }, h('p', { class: 'atk-lead-who' }, h('b', { dir: 'auto' }, sp.name), sp.role ? h('span', { class: 'atk-lead-role', dir: 'auto' }, sp.role) : null), h('p', { class: 'atk-lead-line', dir: 'auto' }, words)));
    el.style.setProperty('--ld', sp.color);
    return el;
  };
  const KINDS = {
    normal: { name: 'Normal Attack', icon: size => iconSvg('attack', size), say: ['Its rounds, its mocks and its questions wait for you.', 'The other tasks go on without you.'], none: 'Every task it could take has a round that waits for you.' },
    rushed: { name: 'Rushed Attack', icon: size => hatSvg(size), tag: 'Experimental', say: ['Claude answers its own rounds with what it recommends, and the report shows you every answer.', 'How something looks still waits for you.'], none: 'Every task it could take waits for you.' },
  };
  function warn(p) {
    check(p);
    const status = h('p', { class: 'take-status', role: 'status' });
    const card = k => {
      const K = KINDS[k], none = !pool(p, k).take.length;
      return h('button', { class: 'take-kind k-' + k, type: 'button', 'data-kind': k, 'aria-disabled': none ? 'true' : null, onclick: () => {
        const no = none ? { tip: K.none } : cannot(p);         // its folder may have been checked meanwhile
        if (no) { status.textContent = no.tip; return; }
        Panel.close();
        begin(p, k);
      } }, h('span', { class: 'take-kind-top' }, h('span', { class: 'ic', 'aria-hidden': 'true', html: K.icon(20) }), h('b', null, K.name), K.tag ? h('span', { class: 'take-tag' }, K.tag) : null),
        (none ? [K.none] : K.say).map(x => h('span', { class: 'take-kind-say' }, x)));
    };
    const usage = Usage.attackLine(), fact = (icon, words) => h('li', null, h('span', { class: 'ic', 'aria-hidden': 'true', html: iconSvg(icon, 14) }), h('span', null, words));
    Panel.open('Take it from here', h('div', { class: 'cr-body take-warn' },
      leaderEl(p, 'I\u2019ll read every open task, take ' + upTo().replace(' open tasks', '') + ' I can finish, and start. I won\u2019t ask you which.'),
      h('div', { class: 'take-pick' }, h('h3', { class: 'cr-h' }, 'Pick one and it starts'), h('div', { class: 'take-kinds' }, ONE_KINDS.map(card)), status),
      h('ul', { class: 'take-facts' }, fact('branch', 'The work goes on a branch of its own. Your folder, main and GitHub stay as they are until you keep it.'), usage ? fact('claude', usage.textContent) : null)),
      'cr take-panel', { above: h('p', { class: 'pv-task-ms', dir: 'auto' }, p.name) });
  }
  function begin(p, kind) {
    const { take, leave } = pool(p, kind);
    return kit().sendTake(p, { kind, tasks: take, read: readText(p, kind, take, leave) });
  }
  /* What the leader reads: the building, the tasks it may take, and those it may not, each with why. Its rules follow, in the
     helper's own words (pick_message). Enough of each task to pick by; the city's summary has the whole of it. */
  function readText(p, kind, take, leave) {
    const own = t => { const o = kit().ownAgent(p, t.id); return o ? ['Its model is picked already, ' + o.a.short + (o.effort ? ', ' + o.effort.label : '') + ': leave it out of your answer.'] : []; };
    const words = most => ['# Take it from here: ' + p.name, 'Project: ' + p.name, ...(leaderLine(p) ? [leaderLine(p)] : []), '',
      'You lead this building, and the user left it to you with one click: '
        + (kind === 'rushed' ? 'a rushed attack. They are away: no round waits for their answers, and how something looks, what only they know and anything outside the project\u2019s folder are left for them.'
          : 'a normal attack. The rounds, the mocks and the questions of its tasks wait for their answers, as in any attack.'), '',
      'These are its open tasks as the city has them. Its summary, which the nullovation-city skill finds, has the whole of each with its notes, and the answers of a round are in its file, in ' + ROUNDS_DIR + ' in the Claude folder.', '',
      '## You may take (' + take.length + ')',
      ...take.flatMap(t => {
        const ms = p.milestones.find(m => m.id === t.milestoneId), d = Pictures.forClaude((t.description || '').trim());
        return ['', '### ' + t.text, TASK_ID_LINE + t.id, ...(ms ? ['Milestone: ' + ms.name] : []), ...(t.due && dueInfo(t) ? [endStop(dueInfo(t).text)] : []),
          ...(t.round ? ['Its wizard round, ' + t.round.title + ': ' + roundWords(roundState(t)) + ', in ' + t.round.file] : []), ...(needWords(t) ? [needWords(t)] : []), ...own(t),
          d ? (d.length > most ? d.slice(0, most) + ' \u2026 (cut short here: the summary has the whole of it)' : d) : 'No description yet.'];
      }),
      ...(leave.length ? ['', '## Open too, and not yours to take', ...leave.map(({ t, why }) => '- ' + t.text + ': ' + why)] : [])].join('\n');
    let most = Math.max(300, Math.floor(90000 / take.length)), text = words(most);
    while (text.length > READ_MAX && most > 60) { most = Math.floor(most / 2); text = words(most); }
    return text;
  }

  /* ---------- where it stands ---------- */
  /* run, while its tasks are at work and its tests run; back, its branch waiting for you; try, your folder on it; out, a task
     coming off it; keep, on its way in; and once it is over kept, thrown or none, with nothing on its branch. */
  function stage(a, v = kit().viewOf(a)) {
    if (!a || !a.one) return '';
    if (a.end) return a.kept ? 'kept' : a.thrown ? 'thrown' : 'none';
    if (!v || v.state !== 'back') return 'run';
    const one = v.one || {};
    return one.act ? (one.act.do === 'keep' ? 'keep' : 'out') : one.tryAt ? 'try' : 'back';
  }
  const waits = a => ['back', 'try', 'out', 'keep'].includes(stage(a));      // its branch came back, and is yours to decide on
  const inOf = a => a.tasks.filter(x => x.merged && !x.out);                 // on its branch
  const count = a => kit().rowsOf(a).filter(x => !x.let || x.out || x.stays || a.stopped).length;      // what it took, but for one you let go of while it ran
  /* Pressed a moment ago, until the watcher's word on it moves or a while went by. */
  const pressed = new Map();                                 // an attack's id: { do, key, at, sig }
  const sigOf = v => { const o = (v && v.one) || {}; return JSON.stringify([v && v.state, o.tryAt, o.act, o.asked]); };
  function pressedNow(a, v) {
    const m = pressed.get(a.id);
    if (m && m.sig === sigOf(v) && Date.now() - m.at < MOVE_MS) return m;
    pressed.delete(a.id);
    return null;
  }
  async function press({ p, a }, what, key = '') {
    const v = kit().viewOf(a);
    if (!v || pressedNow(a, v) || !await T3.askOne(a.id, { do: what, ...(key ? { key } : {}) })) return;
    pressed.set(a.id, { do: what, key, at: Date.now(), sig: sigOf(v) });
    if (!kit().inView(a)) { told.set(a.id, what); say(p, SAID[what], 'Open the attack'); }
    setTimeout(kit().refresh, MOVE_MS + 50);
    kit().refresh();
  }
  /* Pressed with the panel out of view, as from the report over the map: its leader says it, and what came of it. */
  const told = new Map();                                    // an attack's id: what was pressed there last
  const SAID = { try: 'I\u2019m putting your folder on the branch.', home: 'I\u2019m putting your folder back.', out: 'I\u2019m taking that one out.', keep: 'Keeping it. I\u2019m bringing our work in now.', throw: 'I\u2019m throwing it away.' };
  const say = (p, words, open = '', bad = '') => toast(words, bad, open ? [{ label: open, run: () => Attack.openOn(p) }] : [], { lead: Leaders.toastLead(p) });
  /* the watcher moved: what a press out of view came to, when nothing else says it */
  function tend({ p, a }, v) {
    const what = told.get(a.id), one = v.one || {}, at = stage(a, v);
    if (!what || pressedNow(a, v)) return;
    if (!one.act) told.delete(a.id);
    if (kit().inView(a)) return;
    if (one.why) say(p, one.why, 'Open the attack', 'error');
    else if (what === 'try' && at === 'try') say(p, 'Your folder is on the branch now. Try our work, then keep it or throw it away.', 'Open the attack');
    else if (what === 'home' && at === 'back') say(p, 'Your folder is back on ' + (v.base || 'main') + '. The branch still waits for you.');
    else if (one.act && ['ask', 'fail'].includes(actState(a, v, one.act).tone)) { told.delete(a.id); say(p, line({ p, a }, v), 'Open the attack', 'error'); }
  }

  /* ---------- its rows (parts 4, 7 and 8) ---------- */
  /* What came back without a place on the branch, by why it waits. */
  const STAYS = { mock: ['Its mock is ready', 'It waits for you', 'chat'], round: ['Its round is ready', 'It waits for your answers', 'tWizard'], waiting: ['It asks you something', 'It waits for you', 'tAnswer'], clash: ['Two tasks disagree', 'It waits for you', 'tHeadsup'] };
  function standing(a, x, v, thread) {
    if (!a.one) return null;
    const at = stage(a, v), m = v && pressedNow(a, v), act = (v && (v.one || {}).act) || {};
    if (x.out) return { word: 'Taken out', sub: KEEPS, tone: 'let', icon: 'branch', thread };
    if (x.merged) {
      if (at === 'kept') return { word: 'On ' + (a.base || 'main') + (x.version ? ', ' + x.version : ''), tone: 'merged', icon: 'tick', thread };
      if (at === 'thrown') return { word: 'Thrown away', tone: 'let', icon: 'branch', thread };
      if ((m && m.do === 'out' && m.key === x.key) || (act.do === 'out' && act.key === x.key && act.state === 'working')) return { word: 'Taking it out', tone: 'work', icon: 'claude', thread };
      return { word: 'On the branch', tone: 'merged', icon: 'tick', thread };
    }
    if (!x.let) return null;
    const s = x.stays && STAYS[x.stays.as];
    if (s) return { word: s[0], sub: s[1], tone: 'ask', icon: s[2], why: x.stays.why, thread };
    return at !== 'run' && (a.stopped || x.stays) ? { word: 'Not finished', sub: KEEPS, tone: 'let', icon: 'branch', why: x.stays && x.stays.why, thread } : null;       // else let go of by you, as in any attack
  }
  /* Take it out, on a task of a branch that came back, while the row is pointed at (part 8). undefined: Let go's place. */
  function outButton(a, x, v, sure) {
    if (!a.one || !x.merged) return undefined;
    if (!['back', 'try'].includes(stage(a, v)) || pressedNow(a, v) || sure === x.key || x.out || inOf(a).length < 2) return null;
    return h('button', { class: 'btn btn-small btn-quiet atk-let', type: 'button', 'data-key': 'let-' + x.key, 'aria-label': 'Take out ' + x.title, title: 'Takes this task off the branch. It stays open, and its own branch keeps the work', onclick: () => kit().ask(x.key) }, 'Take it out');
  }
  const outWords = a => { const rest = inOf(a).length - 1; return (stage(a) === 'try' ? 'Your folder goes back to ' + (a.base || 'main') + ' first. ' : '') + 'Claude takes it off the branch and tests the other ' + (rest === 1 ? 'one' : countWord(rest)) + ' again. The task stays open, and its own branch keeps the work.'; };

  /* ---------- its last step: the full tests, then what is yours to decide (part 7) ---------- */
  const CARRY = { label: 'Carry on', title: 'Claude goes on with it from where it is, in the same conversation' };
  const PRESSED = { try: 'Switching your folder', home: 'Going back', out: 'Taking it out', keep: 'Keeping it', throw: 'Throwing it away' };
  const WORKS = { tone: 'work', icon: 'claude' };
  /* What a press of yours is at with Claude, while a task comes off the branch or the branch goes in. */
  function actState(a, v, act) {
    const k = kit(), th = (v.merge || {}).thread, at = act.stateAt;
    if (k.movingNow(v.id, 'finish', act)) return { word: 'Going on', ...WORKS };
    if (act.state === 'asks') return { ...k.asksState(th, act.why), at };
    if (act.state === 'stuck') return { word: 'Waiting on you', tone: 'ask', icon: 'tHeadsup', why: act.why, act: CARRY, at };
    if (act.state === 'stopped') return { ...k.stoppedState(act, v, CARRY), at };
    return { word: act.do === 'keep' ? 'Keeping it' : 'Testing again', at, ...WORKS };
  }
  /* What a branch that came back is in the middle of: what you pressed a moment ago (m), else what Claude is at with it. */
  const doing = (a, v, m) => (m ? m.do : ['out', 'keep'].includes(stage(a, v)) ? v.one.act.do : '');
  /* Where the last step stands: its title, what it says, its tile, and whether the branch is yours to decide on. */
  function lastStep(r, v) {
    const { a } = r, k = kit(), at = stage(a, v), one = v.one || {}, act = one.act || {}, n = inOf(a).length, m = pressedNow(a, v), did = doing(a, v, m), base = v.base || 'main', Base = cap(base);
    if (at === 'run') return { title: 'The full tests, then it comes back to you', why: (v.state === 'finishing' ? 'Every task it finished is on its branch. ' : n ? 'Its branch has ' + countWord(n) + ' of its tasks so far. ' : 'Everything goes on a branch of its own. ') + Base + ' stays as it is.',
      s: v.state === 'finishing' ? k.finishState(v) : { word: 'After the last task', tone: 'wait', icon: 'clock' }, src: v.finish || {} };
    if (did === 'out' || did === 'keep') {
      const s = m ? { word: PRESSED[did], ...WORKS } : actState(a, v, act), rest = did === 'out' ? n - 1 : n;
      return { title: did === 'keep' ? 'Bringing it into ' + base : 'The full tests again', s, src: act, yours: !m && ['stuck', 'stopped'].includes(act.state) && s.word !== 'Going on',
        why: did === 'keep' ? 'If ' + base + ' moved on, Claude joins the two and tests them first. Then it pushes.' : 'One task comes off, so the other ' + (rest === 1 ? 'one is' : countWord(rest) + ' are') + ' tested once more.' };
    }
    const s = m ? { word: PRESSED[m.do], ...WORKS } : at === 'try' ? { word: 'In your folder', tone: 'ask', icon: 'folder', at: one.tryAt } : { word: 'Ready to try', tone: 'ask', icon: 'branch', at: one.backAt };
    if (at === 'try') return { title: 'You are trying its branch', why: 'Your folder is on it now. It goes back to ' + base + ' when you keep it, throw it away, or press Back to ' + base + '.', s, yours: !m };
    return { title: 'Its branch is ready to try', why: 'It has ' + plural(n, 'task', 'tasks').replace(/^\d+/, countWord(n)) + ', and ' + (one.untested ? 'you stopped it before the full tests were done. ' : 'the full tests passed. ') + Base + ' and GitHub don\u2019t have ' + (n === 1 ? 'it' : 'them') + ' yet.', s, yours: !m };
  }
  const dirtyIn = a => { const f = T3.folderState(a.folder); return (f && f.dirty) || 0; };
  const btn = (cls, key, label, title, go, off = '') => h('button', { class: 'btn btn-small ' + cls, type: 'button', 'data-key': key, 'aria-disabled': off ? 'true' : null, title: off ? endStop(off) : title, onclick: e => { e.stopPropagation(); if (!off) go(); } }, label);
  /* The buttons, on the last row and at the report's foot (from). askThrow: Throw it away asks first. */
  function buttons(r, v, askThrow, { from = '', after = () => {} } = {}) {
    const { a } = r, at = stage(a, v), one = v.one || {}, base = v.base || 'main', act = one.act || {}, n = dirtyIn(a), go = what => () => { after(); press(r, what); };
    return [at === 'try' ? null : btn('atk-act', from + 'one-try', 'Try it in my folder', 'Your folder goes on the branch, and back to ' + base + ' when you are done', go('try'), n ? 'Your folder has ' + plural(n, 'file', 'files') + ' not committed' : ''),
      act.do === 'keep' ? null : btn('atk-act', from + 'one-keep', 'Keep it', (one.untested ? 'Runs the full tests first, then puts' : 'Puts') + ' the work on ' + base + ' and pushes it, and ticks its tasks off', go('keep')),
      btn('btn-quiet', from + 'one-throw', 'Throw it away', 'Deletes the branch. It asks first', askThrow),
      at === 'try' ? btn('btn-quiet', from + 'one-home', 'Back to ' + base, 'Your folder goes back to ' + base + '. The branch still waits for you', go('home')) : null].filter(Boolean);
  }
  /* why it cannot be tried yet, in words, wherever its button shows */
  function dirtyWords(a, v) {
    const n = stage(a, v) === 'try' || (v.one || {}).why ? 0 : dirtyIn(a);
    return n ? plural(n, 'file', 'files') + ' in your folder ' + (n === 1 ? 'is' : 'are') + ' not committed. Commit ' + (n === 1 ? 'it or put it' : 'them or put them') + ' back, then you can try it.' : '';
  }
  function throwWords(a) {
    const n = inOf(a).length, k = inOf(a).filter(x => x.led).length;
    return 'The branch goes, with the work of ' + (n === 1 ? 'its one task. The task stays' : 'all ' + countWord(n) + ' tasks. The tasks stay') + ' open.'
      + (k ? (k === 1 ? ' The round Claude answered is cleared, and waits for you again.' : ' The ' + countWord(k) + ' rounds Claude answered are cleared, and wait for you again.') : '');
  }
  /* The last row. sure: the panel's question that is open; done: it is answered. */
  function lastRow(r, v, sure, done) {
    const { p, a } = r, k = kit(), l = lastStep(r, v), s = k.atRest(a, l.s), one = v.one || {}, asks = sure === 'one-throw' && l.yours;
    const row = (words, cls = '') => (words ? h('span', { class: 'atk-state-why' + (cls ? ' ' + cls : ''), dir: 'auto' }, words) : null);
    return h('li', { class: 'atk-row atk-last t-' + s.tone, 'data-row': 'finish' }, h('span', { class: 'atk-dot', 'aria-hidden': 'true' }),
      h('span', { class: 'atk-row-text' }, h('span', { class: 'atk-row-top' }, h('span', { class: 'atk-row-title' }, l.title)), row(l.why), k.nowEl(s), row(s.why), row(l.yours && (one.why || dirtyWords(a, v)), 'take-dirty'),
        asks ? k.sureEl('one-throw', throwWords(a), 'Throw it away', () => { done(); press(r, 'throw'); }, '[data-key="one-throw"]')
          : s.act || l.yours ? h('span', { class: 'atk-acts' }, k.actBtn('finish', s, l.src), l.yours ? buttons(r, v, () => k.ask('one-throw')) : null) : null),
      k.tileOf(p, { key: 'finish', title: 'the attack\u2019s own work' }, { ...s, thread: (v.merge || {}).thread }, v.env));
  }

  /* ---------- what its leader says, on its box, its tile and once it is over ---------- */
  const onIt = (n, all) => (n === all ? (n === 1 ? 'The task is' : n === 2 ? 'Both tasks are' : 'All ' + countWord(n) + ' tasks are') : cap(countWord(n)) + ' of the ' + countWord(all) + ' tasks ' + (n === 1 ? 'is' : 'are'));
  const branchLine = a => onIt(inOf(a).length, count(a)) + ' on the branch' + (a.untested ? ', with no full tests yet.' : ', and the full tests passed.');
  const backLine = a => (a.stopped ? 'You stopped us. ' : 'We\u2019re back. ') + branchLine(a);
  /* the same on the map, where nothing round it says what branch that is (part 6) */
  const backWords = a => onIt(inOf(a).length, count(a)) + ' done' + (a.untested ? ', on a branch you can try. You stopped us before its full tests.' : ' and tested, on a branch you can try.');
  /* while its branch is yours to decide on; until then its leader says what any attack's does (lineOf in 75-attack.js) */
  function line(r, v) {
    const { a } = r, m = v && pressedNow(a, v), did = doing(a, v, m), rest = inOf(a).length - 1;
    if (!did) return stage(a, v) === 'try' ? 'You\u2019re trying our work. Keep it, or throw it away.' : backLine(a);
    if (did !== 'out' && did !== 'keep') return SAID[did];
    const s = m ? WORKS : actState(a, v, v.one.act);
    if (s.tone === 'ask' || s.tone === 'fail') return 'We need you before ' + (did === 'keep' ? 'the work goes in.' : 'that one is out.');
    return did === 'keep' ? 'Keeping it. I\u2019m bringing our work into ' + (v.base || 'main') + ' now.' : 'Taking that one out. I\u2019ll test the other ' + (rest === 1 ? 'one' : countWord(rest)) + ' again.';
  }
  const TILE = { back: ['ask', 'Ready to try'], try: ['ask', 'You are trying it'], out: ['work', 'Taking one out'], keep: ['work', 'Keeping it'] };
  function brief(r, v) {
    const { a } = r, at = stage(a, v), n = inOf(a).length;
    if (a.end) return { tone: 'over', words: at === 'kept' ? 'Kept, ' + n + ' on ' + (a.base || 'main') : at === 'thrown' ? 'Thrown away' : 'Over, nothing on it' };
    if (at === 'run') return v && v.state === 'finishing' && kit().finishState(v).tone === 'work' ? { tone: 'work', words: 'Testing its branch' } : null;
    const m = pressedNow(a, v), act = (v.one || {}).act;
    if (m) return { tone: 'work', words: PRESSED[m.do] };
    if (act && ['ask', 'fail'].includes(actState(a, v, act).tone)) return { tone: 'ask', words: 'It needs you' };
    return { tone: TILE[at][0], words: TILE[at][1] };
  }
  const overLine = a => ({ kept: 'Kept: ' + (inOf(a).length === 1 ? 'one task is' : countWord(inOf(a).length) + ' tasks are') + ' on ' + (a.base || 'main') + (a.pushed ? ' and pushed' : '') + '.' + (Date.now() - a.end < 5 * 60e3 ? ' Party\u2019s on!' : ''),
    thrown: 'Thrown away. The tasks are open as before.', none: noneSaid(a) })[stage(a)];
  const noneSaid = a => { const k = a.tasks.filter(x => x.stays && STAYS[x.stays.as]).length; return 'Nothing made it onto the branch' + (k ? ': ' + (k === 1 ? 'one task waits' : countWord(k) + ' tasks wait') + ' for you.' : '.'); };
  const overWords = (p, a) => ({ kept: 'Kept: ' + (inOf(a).length === 1 ? 'one task of ' + p.name + ' is' : countWord(inOf(a).length) + ' tasks of ' + p.name + ' are') + ' on ' + (a.base || 'main') + (a.pushed ? ' and pushed' : '') + ', and ticked off.',
    thrown: 'The branch is gone. The tasks of ' + p.name + ' are open as before.', none: noneSaid(a) })[stage(a)];
  const cameTo = a => ({ kept: inOf(a).length + ' kept' + (a.pushed ? ' and pushed' : ', not pushed'), thrown: 'thrown away, ' + countWord(inOf(a).length) + (inOf(a).length === 1 ? ' task' : ' tasks') + ' open again', none: 'nothing on its branch' })[stage(a)];
  function stopWords(a) {
    const n = inOf(a).length, rest = count(a) - n;
    if ((kit().viewOf(a) || {}).state === 'finishing') return 'Claude stops testing. ' + (n === 1 ? 'The task on the branch comes' : 'The ' + countWord(n) + ' tasks on the branch come') + ' back to you now, and the full tests run if you keep ' + (n === 1 ? 'it.' : 'them.');
    return 'Claude stops everywhere. ' + (n ? (n === 1 ? 'The task on the branch is tested and comes back to you now' : 'The ' + countWord(n) + ' tasks on the branch are tested and come back to you now') + (rest ? ', and the rest keep their own branches.' : '.')
      : 'Nothing is on the branch yet, and the tasks keep their own branches.');
  }
  /* How it goes, behind the ? of its leader's box. */
  const about = v => 'Each finished task goes on ' + ((v && (v.one || {}).branch) || 'a branch of the attack\u2019s own') + ', one at a time. Once all of them are on it, Claude runs the full tests there and it comes back to you. ' + cap((v && v.base) || 'main') + ' and your folder stay as they are until you keep it.';

  /* ---------- once it is over ---------- */
  /* Kept: its tasks are ticked off and the rounds Claude answered are yours (Round 1, D1; Round 2, part 12). Thrown away:
     those rounds are open again, and the conversations whose copies are gone let go of, so the next one is new. */
  function settle(p, a, v) {
    const on = inOf(a).map(x => ({ x, t: p.todos.find(t => t.id === x.id), vt: v.tasks.find(y => y.key === x.key) || {} })).filter(o => o.t);
    if (a.kept) for (const { x, t } of on) { if (x.led && t.round && t.round.file === x.led) Rounds.keep(t); if (isOpenTask(t)) tickTask(p, t); }
    else if (a.thrown) for (const { x, t, vt } of on) {
      if (x.led && t.round && t.round.file === x.led) { Rounds.clear(p, t); News.reopenRound(p, t); }
      if (vt.thread) T3.unlink(p, t, vt.thread);
    }
    if (typeof FullView !== 'undefined' && FullView.live()) FullView.render();
  }

  return { offered, cannot, check, wheelButton, beside, command, warn, reads, stage, waits, inOf, count, press, tend, standing, outButton, outWords, lastStep, lastRow, buttons, dirtyWords, throwWords, stopWords, branchLine, backWords, line, brief, overLine, overWords,
    cameTo, about, settle, noneSaid, KINDS, STAYS, leaderEl, first, _test: { pool, readText, begin } };
})();
