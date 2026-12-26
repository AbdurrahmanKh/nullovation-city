/* ---------- Talking to a leader with no task (1.0.15) ----------
   His task "Create a way to talk to T3 without a task" in Nullovation City Hall, UX improvements: "I need a way to talk
   to T3 without starting a task, like when I need to ask a question or something ... I think I should "talk to the
   leader" some how." Designed in Talk Without a Task, Rounds 1 and 2.
   Talk to <leader>, under the leader card inside a building and nowhere else (Round 1, W1), opens a box in place: a
   field, Send, and the building's own T3 agent and effort under it, with its arrow to change it (A1). Claude gets a
   Project: and a Leader: line, then your words, with no line asking for an update, since a talk is not a task (M1);
   the thread is titled with your first words, cut at a word. Sent, it is a conversation with no task on its building,
   as a thread started in T3 itself is: its page says "your question" (67-t3.js keeps its thread with the question),
   shows Claude's answer in four lines with Read, waits in News, and its x closes it and settles its thread (C1). No
   Make it a task (Round 2, M1, row 9: "don't add this, I will just tell him to make a task"). A building with no leader
   talks through whoever speaks for it, Proxima or the Worker; one with no folder link has Talk greyed out, saying why;
   one with several folders uses the one picked in Open in Claude. With Open in Claude set to Claude only, T3 stays
   out of the city, and so does Talk. */
const Talk = (() => {
  let openFor = '', agents = false, whyFor = '';      // the building whose box is open, its agent list open, a why said
  const drafts = new Map();                           // building id -> what is typed, while the page stays open
  const first = n => String(n || '').trim().split(/\s+/)[0] || 'the leader';
  const base = path => String(path || '').split('\\').filter(Boolean).pop() || path;
  /* why a talk cannot go from this building now, or '' */
  function cannot(p) {
    if (!OpenInClaude.folderFor(p)) return "T3 starts a thread in the building's folder: add a link to a folder on this computer";
    return T3.why();
  }
  /* What Claude gets (M1): who it speaks for, then your words. */
  function message(p, text) {
    const l = leaderOf(p);
    return ['Project: ' + p.name, l ? 'Leader: ' + leaderName(l) + (l.role ? ', ' + l.role : '') : null, '', text].filter(x => x != null).join('\n');
  }
  function focusOn(sel) { const b = document.querySelector(sel); if (b) b.focus({ preventScroll: true }); }
  /* The foot under the leader card: the button, or the box while it is open. */
  function foot(p) {
    if (!p || typeof T3 === 'undefined' || T3.tiles() === 'claude') return null;
    const sp = typeof News !== 'undefined' ? News.speakerOf(p) : null;
    if (!sp) return null;
    const name = first(sp.name), no = cannot(p), open = openFor === p.id && !no;
    const el = h('div', { id: 'pvTalk', class: 'pv-talk' + (open ? ' open' : '') });
    el.style.setProperty('--ld', sp.color);
    if (!open) {
      el.append(h('div', { class: 'pv-talk-row' }, h('button', { id: 'pvTalkBtn', class: 'btn btn-small btn-quiet pv-talk-btn' + (no ? ' off' : ''), type: 'button',
        'aria-disabled': no ? 'true' : null, 'aria-expanded': 'false', title: no ? no + '.' : 'Ask ' + name + ' something: a new T3 thread in the building’s folder, with no task',
        onclick: () => {
          if (no) { whyFor = p.id; redraw(p); focusOn('#pvTalkBtn'); return; }     // greyed, it says why (as the T3 tile does, F6.5)
          openFor = p.id; agents = false; whyFor = ''; redraw(p); focusOn('#pvTalkIn');
        } }, iconEl('chat', 14), 'Talk to ' + name)),
        ...(whyFor === p.id && no ? [h('p', { class: 'note pv-talk-why', role: 'status' }, no + '.')] : []));   // append writes a null as the word (until 1.0.19 under every Talk)
      return el;
    }
    const f = OpenInClaude.folderFor(p);
    const inp = h('input', { id: 'pvTalkIn', class: 'field ld-reply-in pv-talk-in', type: 'text', dir: 'auto', maxlength: '20000', placeholder: 'Ask ' + name + ' something',
      'aria-label': 'Your question for ' + name, oninput: e => drafts.set(p.id, e.target.value),
      onkeydown: e => {
        if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); e.stopPropagation(); go(p); }
      } });
    inp.value = drafts.get(p.id) || '';
    el.append(
      h('div', { class: 'pv-talk-head' }, h('b', null, 'Talk to ' + name),
        h('button', { id: 'pvTalkClose', class: 'icon-btn', type: 'button', 'aria-label': 'Close', title: 'Close: nothing is sent', html: iconSvg('close', 12), onclick: () => close(p) })),
      h('div', { class: 'ld-reply-row' }, inp,
        h('button', { id: 'pvTalkSend', class: 'btn btn-small btn-accent ld-reply-send', type: 'button', title: 'Sends it to Claude as a new T3 thread', onclick: () => go(p) }, 'Send')),
      ...T3.agentEls(p, f, { id: 'pvTalkAgent', open: agents,
        toggle: () => { agents = !agents; redraw(p); focusOn('#pvTalkAgent'); },
        onModel: id => { redraw(p); focusOn('#pvTalk [data-agent="' + id + '"]'); },
        onEffort: () => { agents = false; redraw(p); focusOn('#pvTalkAgent'); },
        onCode: () => { redraw(p); focusOn('#pvTalk [data-ultra]'); } }),
      h('p', { class: 'note pv-talk-note' }, 'A new T3 thread in ' + base(f) + '.', h('span', { class: 'kb-only' }, ' Enter sends.')));
    arrowKeys(el, '.oc-folders .oc-folder-opt');                 // the agent list moves with the arrows, as in Open in Claude
    /* Esc closes the agent list first, then the box, before the project view */
    el.addEventListener('keydown', e => {
      if (e.key !== 'Escape') return;
      e.preventDefault(); e.stopPropagation();
      if (agents) { agents = false; redraw(p); focusOn('#pvTalkAgent'); } else close(p);
    });
    return el;
  }
  function redraw(p) {
    const el = document.getElementById('pvTalk');
    if (!el) return;
    const nu = foot(p);
    if (nu) el.replaceWith(nu); else el.remove();
  }
  function close(p) {
    openFor = ''; agents = false;
    redraw(p); focusOn('#pvTalkBtn');
  }
  async function go(p) {
    const inp = document.getElementById('pvTalkIn'), text = inp ? inp.value.trim() : '';
    if (!text) { if (inp) inp.focus(); return; }
    const ok = await T3.send({ project: p, folder: OpenInClaude.folderFor(p), text: message(p, text), title: cutWord(text, 60), kind: 'talk', ask: text });
    if (!ok) return;
    drafts.delete(p.id); openFor = ''; agents = false;
    redraw(p); focusOn('#pvTalkBtn');
  }
  return { foot, isOpen: pid => openFor === pid, _message: message };
})();
