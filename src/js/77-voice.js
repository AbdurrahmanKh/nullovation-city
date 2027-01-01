/* ---------- The leader's voice inside its building (Leader Voices, Round 1) ----------
   His task "Leader has no voice anymore" in Nullovation City Hall, Leader Large Panel. A leader talked from its bubble,
   and since bubbles wait until you step out (0.1.91) it was silent inside, the panel's words with it (1.1.1).
   - Its words type out as it says them, letter by letter in the voice it is tuned to, as in its bubble (B1; the pace of
     Speaker Pace, a click shows the rest): its line as you step into a building with nothing going on, a new message of
     Claude's in the conversation in view, the last one of a conversation with something new as you open it, and its short
     lines at the foot of the screen (A1, 1 to 4). Never over words that stand still, his note on 3: "only if the text is
     moving". A message taller than the panel comes in at its first line (D1, 12), and the big face and the one beside the
     words bob (13). What is new in a conversation is said by the panel, which knows it (77-chat.js, newWords).
   - With no words (C1), its own beeps on a little tune (78-sound.js, CALLS): its hello as you step in, a call for you in
     place of the city's alert (Hm-hm? for a question and for a wizard round, Yoo-hoo! for an OK, Uh-oh when it stopped,
     Ta-da! when it is done), and Mm-hm once Claude read yours.
   One mouth: new words take the place of the ones being said, and words and calls wait for each other. Out of view it
   says nothing, and Claude Code's alerts play as ever. */
const LeaderVoice = (() => {
  const who = sp => 'ld:' + (sp.l ? sp.l.id : WORKER.id);
  const inside = p => !!p && (FullView.shows(p.id) || Chat.isIn(p.id));
  let cur = null, T = null, mouthAt = 0, bobT = 0;            // the words being said, their typer, and when a call ends
  const bigFaces = () => $$('.ch-who .ld-face, .sp-face .ld-face').filter(f => f.offsetParent);

  /* ---------- words ---------- */
  /* find gives the words' element, again after the panel is drawn; face the small one beside them. */
  function say(id, sp, find, face = () => null) {
    const el = find();
    if (!el || document.hidden) return;
    hush();
    cur = { id, who: who(sp), find, face, el };
    if (!T) T = News.typer(() => cur && cur.find(), () => (cur ? [...bigFaces(), cur.face()] : []));
    T.speak(id, cur.who, Math.max(0, mouthAt - performance.now()));
  }
  /* After anything is drawn: words drawn again carry on where they were, and gone ones end with their voice. */
  function check() {
    if (!cur) return;
    const el = cur.find();
    if (!el) hush(); else if (el !== cur.el) { cur.el = el; T.speak(cur.id, cur.who); }
  }
  function hush() { if (cur) { T.hush(); cur = null; } }
  const talking = () => (cur ? T.left() : 0);

  /* ---------- a call, its hello, its Mm-hm ---------- */
  function brief(kind, p) {
    const sp = News.speakerOf(p), secs = Sound.call(who(sp), kind, sp.name);
    if (!secs) return;
    const faces = bigFaces();
    mouthAt = performance.now() + secs * 1000 + 90;
    for (const f of faces) f.classList.add('talking');
    clearTimeout(bobT);
    bobT = setTimeout(() => { if (!talking()) for (const f of faces) f.classList.remove('talking'); }, secs * 1000);
  }
  const hello = p => { hush(); brief('hello', p); };
  const read = p => { if (!talking() && performance.now() >= mouthAt) brief('read', p); };
  /* The call for you, once its words are said. It waits a moment first: a round Claude attached can be read just after
     the turn that sent it ended, and then it is a question. */
  let due = null;
  function call(kind, p) {
    if (!inside(p) || document.hidden || Sound.voicesQuiet() || !Sound.vol('alerts')) return false;
    if (due) clearTimeout(due.t);
    const go = () => {
      const left = Math.max(talking(), mouthAt - performance.now());
      if (left > 0) due.t = setTimeout(go, left + 90); else { due = null; if (inside(p) && !document.hidden) brief(kind, p); }
    };
    due = { t: setTimeout(go, 500) };
    return true;
  }
  /* A session of Claude's got to its end, to a wait or to an error: true when its leader calls, so no alert plays. */
  function session(p, s) {
    const th = s.thread ? T3.watchedThread(s.thread) : null;
    return call(s.state === 'failed' ? 'stopped' : s.state === 'done' ? (News.sentRound(p, s) ? 'ask' : 'done') : s.wait === 'approval' || (!s.wait && th && th.approval) ? 'ok' : 'ask', p);
  }

  /* ---------- a toast its leader says ---------- */
  let toasts = 0;
  function toasted(el, lead) {
    const p = lead ? getProject(lead.dataset.pid) || (lead.dataset.pid === Secretary.ID ? Secretary.home : null) : null, msg = $('.toast-msg', el);
    if (inside(p) && msg) say('toast:' + (++toasts), News.speakerOf(p), () => (msg.isConnected ? msg : null), () => $('.ld-face', lead)); else check();
  }

  return { say, check, hush, hello, read, call, session, toasted, inside, _test: { now: () => cur && { id: cur.id, ...T.state() }, waiting: () => !!due } };
})();
