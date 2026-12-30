/* What a link in a conversation opens (his task "Analyze : everything else in T3"; Everything Else in T3, Round 1, C1).
   T3 opens a file Claude links in a viewer of its own, and a conversation it names in its window; here a link to a file
   only showed it in File Explorer, and one to a conversation did nothing. A click on one now opens:
   - a wizard round, in the Claude folder's wizard-rounds: in your wizard, as Wizard it does (61-rounds.js);
   - a document (.md): over the city to read, as Full view shows a description, and so do the links inside it;
   - a picture: large over the city, as one in a message does (76-chatfiles.js);
   - another conversation (t3-thread://, t3code://threads/): large, in its building's panel.
   A page cannot read a file of the PC, so the T3 watcher brings a document or a picture, as it is that moment, and only one
   that Claude named in that conversation, or a document it brought from there. Any other link, and these while the watcher
   cannot bring them, goes where it went before. */
const ChatLinks = (() => {
  const DOC = /\.(?:md|markdown)$/i, PICTURE = /\.(?:png|jpe?g|webp|gif)$/i, TALK = /^t3(?:-thread:\/\/v\d+|code:\/\/threads)\/([^/]+)\/([^/?#]+)/i;
  const nameOf = win => win.slice(win.lastIndexOf('\\') + 1);
  /* What an address names: { kind, win } for a file, { kind: 'talk', id, env }, or null for a link that goes as it is. */
  function read(raw) {
    const to = Markdown.hrefOf(raw).replace(/^\/(?=[A-Za-z]:[\\/])/, ''), m = to.match(TALK);
    if (m) { try { return { kind: 'talk', env: decodeURIComponent(m[1]), id: decodeURIComponent(m[2]) }; } catch (e) { return null; } }
    const win = winPathOf(to);
    if (!win || win.startsWith('\\\\')) return null;
    const dir = ClaudeWork.folderName();
    if (dir && /\.json$/i.test(win) && win.toLowerCase().endsWith(('\\' + dir + '\\' + ROUNDS_DIR + '\\' + nameOf(win)).toLowerCase())) return { kind: 'round', win };
    return DOC.test(win) ? { kind: 'doc', win } : PICTURE.test(win) ? { kind: 'picture', win } : null;
  }
  const opens = (k, thread) => (k.kind === 'round' ? true : k.kind === 'talk' ? Chat.can() : !!thread && T3.bringsFiles());
  const SAYS = { round: 'Opens in your wizard: ', doc: 'Opens here to read: ', picture: 'Opens large: ' };

  let plainly = false;                                       // a click let through to where the link itself goes
  const asItIs = a => { plainly = true; try { a.click(); } finally { plainly = false; } };
  /* A click in a conversation, or in a document opened from it: true when its link opens here. p: the building it is in. */
  function clicked(e, p, thread) {
    const a = e.target.closest && e.target.closest('a.md-a');
    if (!a || plainly || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return false;
    const k = read(a.dataset.href);
    if (!k || !opens(k, thread)) return false;
    e.preventDefault(); e.stopPropagation();
    if (k.kind === 'talk') talk(k, p);
    else if (k.kind === 'round') Rounds.openFile(nameOf(k.win)).then(ok => { if (!ok) asItIs(a); });
    else if (k.kind === 'picture') T3.bringFile(thread, k.win).then(x => { if (x && x.file) ChatFiles.view([x.file], 0); else asItIs(a); });
    else openDoc(k.win, p, thread, a);
    return true;
  }
  /* Pointed at, it says so: whether the watcher is there is known only then. */
  function pointed(e, thread) {
    const a = e.target.closest && e.target.closest('a.md-a'), k = a && read(a.dataset.href);
    if (k && opens(k, thread)) a.title = k.kind === 'talk' ? 'Opens that conversation here' : SAYS[k.kind] + k.win;
  }

  /* The conversation in the panel of its building: its task's, else its folder's, else the one you are in. */
  function talk(k, p) {
    const on = T3.keepers(k.id)[0] || T3.addedIn(k.id)[0], w = T3.watchedThread(k.id), at = on ? on.p : (w && w.folder && ClaudeWork.folderOwner(w.folder)) || p;
    Panel.close();
    Chat.openThread(at, { id: k.id, env: k.env, title: w ? w.title : '' }, on ? on.t : null);
  }

  /* A document's own links: one beside it, written from where it is, by its whole path. */
  function whole(raw, dir) {
    const to = Markdown.hrefOf(raw);
    if (!to || /^(?:[a-z][a-z0-9+.-]*:|#|\/)/i.test(to) || winPathOf(to)) return raw;
    const out = dir.split('\\');
    let rel = to.replace(/#.*$/, '');
    try { rel = decodeURIComponent(rel); } catch (e) { /* a % of its own */ }
    for (const x of rel.split(/[\\/]/)) if (x === '..') { if (out.length > 1) out.pop(); } else if (x && x !== '.') out.push(x);
    return '<' + out.join('\\') + '>';
  }
  function openDoc(win, p, thread, a) {
    const dir = win.slice(0, win.lastIndexOf('\\')), body = h('div', { class: 'md', dir: 'auto' }), el = h('div', { class: 'pv-desc desc-full', tabindex: '-1' }, body);
    const show = () => h('button', { id: 'dlShow', class: 'btn btn-sm', type: 'button', title: 'Goes where the link itself goes: ' + win, onclick: () => asItIs(a) }, explorerLinks() ? 'Show in File Explorer' : 'Open the file');
    body.append(h('p', { class: 'dl-wait', role: 'status' }, 'Reading it from your PC.'));
    Panel.open(nameOf(win), h('div', { class: 'df-body' }, h('div', { class: 'df-col' }, el)), 'desc-full doc-read', { above: h('p', { class: 'df-ms' }, h('bdi', null, dir)), actions: [show()] });
    const m = el.closest('.modal');
    m.addEventListener('click', e => { clicked(e, p, thread); });
    m.addEventListener('pointerover', e => pointed(e, thread));
    T3.bringFile(thread, win).then(x => {
      if (!m.isConnected) return;                            // closed meanwhile
      if (!x || typeof x.text !== 'string') { body.replaceChildren(h('p', { class: 'dl-wait' }, (x && x.why) || 'The T3 watcher did not bring it. Try again.')); return; }
      const near = s => s.replace(/(!?)\[([^\]\n]*)\]\((<[^<>\n]+>|[^()\s]+)((?:\s+"[^"\n]*")?)\)/g, (all, pic, words, to) => (pic && /^<?(?:https?:|data:image)/i.test(to) ? all : '[' + (words || 'a picture') + '](' + whole(to, dir) + ')'));
      const text = x.text.replace(/^\uFEFF/, '').split(/(^```[^\n]*\n[\s\S]*?^```)/m).map((s, i) => (i % 2 ? s : near(s))).join('');      // a code block stays as written
      body.replaceChildren(text.trim() ? Markdown.dom(text, { readOnly: true }) : h('p', { class: 'dl-wait' }, 'There is nothing in it.'));
    });
  }
  return { clicked, pointed, _test: { read, whole } };
})();
