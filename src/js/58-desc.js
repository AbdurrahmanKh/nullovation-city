/* A task's description, and since notes are Markdown too a note's text, read and written in place (0.3.34, Description
   Area, Rounds 1 to 4). It reads as a page of
   Markdown in a lighter card, 360 px high, the rest scrolling and fading at its foot; a click writes where it landed, in
   ProseMirror (05-prosemirror.js), the marks hiding as they are typed: ## and a space make a title, - a list, - [ ] a box,
   --- a divider, a row between bars and Enter a table. Every change is saved as Markdown text (19-markdown.js) at once,
   as the field saved each key before. A box ticks where it is read, a link opens, and Full view reads and writes it in a
   big popup over the city, Claude at the top right of its header. A picture pasted or dropped goes in where you write,
   else at the end (58-pictures.js). One box at a time is written: the side panel's ('side') or the full view's ('full'). */
const Desc = (() => {
  const S = Markdown.schema, N = S.nodes, M = S.marks, P = PM;

  /* ---------- typing: a mark and a space, and the line takes its look ---------- */
  /* a line becomes a block of another kind, keeping the blank line before it */
  const blockRule = (re, type, attrsOf) => new P.InputRule(re, (state, m, start, end) => {
    const $s = state.doc.resolve(start);
    if (!$s.node(-1).canReplaceWith($s.index(-1), $s.indexAfter(-1), type)) return null;
    return state.tr.delete(start, end).setBlockType(start, start, type, { ...attrsOf(m), space: $s.parent.attrs.space });
  });
  /* **word** and the like: the marks go, the word takes the look, keeping the marks it already had */
  const markRule = (re, type) => new P.InputRule(re, (state, m, start, end) => {
    const s = start + m[0].search(/[*`~]/), $s = state.doc.resolve(s);
    if ($s.parent.type.spec.code) return null;
    return state.tr.replaceWith(s, end, S.text(m[1], type.create().addToSet($s.marks()))).removeStoredMark(type);
  });
  const linkRule = new P.InputRule(/(?:^|[^!])\[([^\]]+)\]\((<[^<>]+>|[^<)][^)]*)\)$/, (state, m, start, end) => {
    const s = start + m[0].indexOf('[');
    return state.tr.replaceWith(s, end, S.text(m[1], M.link.create({ href: m[2].trim() }).addToSet(state.doc.resolve(s).marks()))).removeStoredMark(M.link);
  });
  const imageRule = new P.InputRule(/!\[([^\]]*)\]\(([^)\s]+)\)$/, (state, m, start, end) => state.tr.replaceWith(start, end, N.image.create({ src: m[2], alt: m[1] })));
  /* [ ] and a space at the start of a list's line: a box */
  const boxRule = new P.InputRule(/^\[([ xX])\]\s$/, (state, m, start, end) => {
    const $s = state.doc.resolve(start), d = $s.depth - 1;
    if (d < 1 || $s.node(d).type !== N.list_item || $s.index(d) !== 0) return null;
    return state.tr.delete(start, end).setNodeMarkup($s.before(d), null, { ...$s.node(d).attrs, checked: m[1] !== ' ' });
  });
  /* - or 1. and a space at the start of a line that is a list's already: the mark goes, as it is shown */
  const markInList = new P.InputRule(/^\s*(?:[-+*]|\d+[.)])\s$/, (state, m, start, end) => {
    const $s = state.doc.resolve(start), d = $s.depth - 1;
    return d >= 1 && $s.node(d).type === N.list_item && $s.index(d) === 0 ? state.tr.delete(start, end) : null;
  });
  /* --- alone on a line: a divider, and a line under it to go on writing */
  const dividerRule = new P.InputRule(/^(?:---|\*\*\*|___)$/, (state, m, start) => {
    const $s = state.doc.resolve(start), d = $s.depth;
    if ($s.parent.type !== N.paragraph || $s.parent.content.size !== m[0].length - 1) return null;
    if (!$s.node(d - 1).canReplaceWith($s.index(d - 1), $s.indexAfter(d - 1), N.horizontal_rule)) return null;
    const from = $s.before(), tr = state.tr.replaceWith(from, $s.after(), [N.horizontal_rule.create({ raw: m[0], space: $s.parent.attrs.space }), N.paragraph.create()]);
    return tr.setSelection(P.TextSelection.create(tr.doc, from + 2));
  });
  const rules = P.inputRules({ rules: [
    blockRule(/^(#{1,6})\s$/, N.heading, m => ({ level: m[1].length })),
    dividerRule, markInList,
    P.wrappingInputRule(/^\s*([-+*])\s$/, N.bullet_list, m => ({ bullet: m[1] }), (m, n) => n.attrs.bullet === m[1]),
    P.wrappingInputRule(/^(\d+)([.)])\s$/, N.ordered_list, m => ({ order: +m[1], delim: m[2] }), (m, n) => n.childCount + n.attrs.order === +m[1] && n.attrs.delim === m[2]),
    P.wrappingInputRule(/^\s*>\s$/, N.blockquote),
    boxRule, imageRule, linkRule,
    markRule(/\*\*([^*\s](?:[^*]*[^*\s])?)\*\*$/, M.strong),
    markRule(/(?:^|[^*])\*([^*\s](?:[^*]*[^*\s])?)\*$/, M.em),
    markRule(/~~([^~\s](?:[^~]*[^~\s])?)~~$/, M.strike),
    markRule(/`([^`]+)`$/, M.code)] });

  /* ---------- keys ---------- */
  const lineEnd = $f => $f.parentOffset === $f.parent.content.size;
  /* ```js and Enter: a code block */
  function fenceLine(state, dispatch) {
    const { $from, empty } = state.selection;
    if (!empty || $from.parent.type !== N.paragraph || !lineEnd($from)) return false;
    const m = $from.parent.textContent.match(/^(`{3,}|~{3,})([^`]*)$/);
    if (!m || !$from.node(-1).canReplaceWith($from.index(-1), $from.indexAfter(-1), N.code_block)) return false;
    if (dispatch) {
      const from = $from.before(), tr = state.tr.replaceWith(from, $from.after(), N.code_block.create({ fence: m[1], params: m[2].trim(), space: $from.parent.attrs.space }));
      dispatch(tr.setSelection(P.TextSelection.create(tr.doc, from + 1)).scrollIntoView());
    }
    return true;
  }
  /* ``` on the code block's last line and Enter: the block ends, and a line after it */
  function fenceClose(state, dispatch) {
    const { $from, empty } = state.selection;
    if (!empty || $from.parent.type !== N.code_block || !lineEnd($from)) return false;
    const text = $from.parent.textContent, last = text.slice(text.lastIndexOf('\n') + 1);
    if (last.trim() !== $from.parent.attrs.fence) return false;
    if (dispatch) {
      const cut = $from.pos - last.length - (text.includes('\n') ? 1 : 0), after = $from.after();
      const tr = state.tr.delete(cut, $from.pos), at = tr.mapping.map(after);
      tr.insert(at, N.paragraph.create());
      dispatch(tr.setSelection(P.TextSelection.create(tr.doc, at + 1)).scrollIntoView());
    }
    return true;
  }
  /* | Shift | What it is | and Enter: a table with those heads and a row to fill */
  function tableLine(state, dispatch) {
    const { $from, empty } = state.selection;
    if (!empty || $from.parent.type !== N.paragraph || !lineEnd($from)) return false;
    for (let d = $from.depth; d > 0; d--) if ($from.node(d).type.spec.tableRole) return false;
    const m = $from.parent.textContent.match(/^\s*\|(.+)\|\s*$/);
    if (!m || !$from.node(-1).canReplaceWith($from.index(-1), $from.indexAfter(-1), N.table)) return false;
    if (dispatch) {
      const heads = m[1].split('|').map(x => x.trim());
      const cell = (type, text) => type.create(null, N.paragraph.create(null, text ? S.text(text) : null));
      const table = N.table.create({ space: $from.parent.attrs.space },
        [N.table_row.create(null, heads.map(x => cell(N.table_header, x))), N.table_row.create(null, heads.map(() => cell(N.table_cell)))]);
      const from = $from.before(), tr = state.tr.replaceWith(from, $from.after(), [table, N.paragraph.create()]);
      let at = null;
      tr.doc.nodeAt(from).descendants((n, p) => { if (at == null && n.type === N.table_cell) at = from + 1 + p + 2; });
      dispatch(tr.setSelection(P.TextSelection.create(tr.doc, at)).scrollIntoView());
    }
    return true;
  }
  /* Enter in a list: the next item, a box after a box; on an empty one, out of the list */
  function nextItem(state, dispatch) {
    const { $from } = state.selection;
    let d = $from.depth; while (d > 0 && $from.node(d).type !== N.list_item) d--;
    if (!d) return false;
    const item = $from.node(d);
    return P.splitListItem(N.list_item, { checked: item.attrs.checked === null ? null : false, line: null, space: false })(state, dispatch);
  }
  /* Enter elsewhere: a new line, as in plain text; Enter on an empty line leaves a blank line */
  const split = P.splitBlockAs((node, atEnd) => (atEnd || node.type !== N.heading ? { type: N.paragraph, attrs: { space: false } } : { type: node.type, attrs: { ...node.attrs, space: false } }));
  /* Backspace at the start of a title makes it text, at the start of a box takes the box off, at the start of a list's
     line takes it out of the list */
  function backAtStart(state, dispatch) {
    const { $from, empty } = state.selection;
    if (!empty || $from.parentOffset) return false;
    const para = $from.parent;
    if (para.type === N.heading) { if (dispatch) dispatch(state.tr.setBlockType($from.pos, $from.pos, N.paragraph, { space: para.attrs.space })); return true; }
    const d = $from.depth - 1, item = d > 0 ? $from.node(d) : null;
    if (!item || item.type !== N.list_item || $from.index(d) !== 0) return false;
    if (item.attrs.checked !== null) { if (dispatch) dispatch(state.tr.setNodeMarkup($from.before(d), null, { ...item.attrs, checked: null })); return true; }
    return P.liftListItem(N.list_item)(state, dispatch);
  }
  const lineBreak = (state, dispatch) => { if (dispatch) dispatch(state.tr.replaceSelectionWith(N.hard_break.create()).scrollIntoView()); return true; };
  const keys = P.keymap({
    'Enter': P.chainCommands(fenceClose, P.newlineInCode, fenceLine, tableLine, nextItem, P.createParagraphNear, P.liftEmptyBlock, split),
    'Shift-Enter': P.chainCommands(P.newlineInCode, lineBreak),
    'Backspace': P.chainCommands(P.undoInputRule, backAtStart),
    'Mod-z': P.undo, 'Mod-y': P.redo, 'Shift-Mod-z': P.redo,
    'Tab': P.chainCommands(P.goToNextCell(1), P.sinkListItem(N.list_item)),
    'Shift-Tab': P.chainCommands(P.goToNextCell(-1), P.liftListItem(N.list_item)) });

  /* A blank line before a line that became a list or a quote belongs to the list or the quote, so it is kept on save. */
  const OUTER = [N.bullet_list, N.ordered_list, N.blockquote, N.list_item];
  const spaceUp = new P.Plugin({ appendTransaction(trs, _, state) {
    if (!trs.some(t => t.docChanged)) return null;
    const fix = [];
    state.doc.descendants((node, pos) => { const kid = node.firstChild; if (OUTER.includes(node.type) && kid && kid.attrs.space) fix.push([pos, node, kid]); });
    if (!fix.length) return null;
    const tr = state.tr;
    for (const [pos, node, kid] of fix) { tr.setNodeMarkup(pos + 1, null, { ...kid.attrs, space: false }); tr.setNodeMarkup(pos, null, { ...node.attrs, space: true }); }
    return tr;
  } });

  /* a list's line with a box: ticked with a click while writing, the caret staying where it is */
  function itemView(node, view, getPos) {
    const li = document.createElement('li');
    li.dir = 'auto';
    const dress = n => { li.className = [n.attrs.checked === null ? '' : 'task', n.attrs.space ? 'sp' : ''].filter(Boolean).join(' '); };
    dress(node);
    if (node.attrs.checked === null) return { dom: li, contentDOM: li, update: n => n.type === N.list_item && n.attrs.checked === null && (dress(n), true) };
    const cb = h('input', { type: 'checkbox', class: 'cb', 'aria-label': 'Done', checked: node.attrs.checked });
    cb.contentEditable = 'false';
    cb.addEventListener('mousedown', e => e.preventDefault());
    cb.addEventListener('change', () => {
      const pos = getPos(); if (pos == null) return;
      const it = view.state.doc.nodeAt(pos);
      view.dispatch(view.state.tr.setNodeMarkup(pos, null, { ...it.attrs, checked: cb.checked }));
    });
    const body = h('div');
    li.append(cb, body);
    return { dom: li, contentDOM: body,
      update: n => { if (n.type !== N.list_item || n.attrs.checked === null) return false; cb.checked = !!n.attrs.checked; dress(n); return true; },
      stopEvent: e => e.target === cb, ignoreMutation: m => m.target === cb || m.target === li };
  }

  /* ---------- pictures ---------- */
  const pictureView = n => (Pictures.is(n.attrs.src) ? { dom: Pictures.el(n.attrs.src, n.attrs.alt, { edit: true }), ignoreMutation: () => true } : null);
  /* Each on a line of its own where the caret is: on an empty line, after the line it ends, before the one it starts, or
     between the two halves of the one it is in; in a table's cell, which holds one line, among its words. The caret goes on
     under them, on a new line when nothing follows. */
  function putPictures(view, list) {
    const tr = view.state.tr.deleteSelection(), $f = tr.selection.$from, d = $f.depth, line = $f.parent;
    const pics = list.map(x => N.image.create(x));
    if (!d || !$f.node(d - 1).canReplaceWith($f.index(d - 1), $f.indexAfter(d - 1), N.paragraph) || $f.node(d - 1).type.spec.tableRole) tr.insert($f.pos, pics);
    else {
      const own = pics.map(x => N.paragraph.create(null, x)), plain = line.type === N.paragraph, last = d === 1 && $f.index(0) === tr.doc.childCount - 1;
      const size = own.reduce((n, x) => n + x.nodeSize, 0), empty = N.paragraph.create();
      let at;                                                // where they end
      if (plain && !line.content.size) {
        const from = $f.before();
        own[0] = N.paragraph.create(line.attrs, pics[0]);
        tr.replaceWith(from, $f.after(), last ? [...own, empty] : own); at = from + size;
      } else if (plain && !$f.parentOffset) {                  // a blank line over the line stays over the picture
        const from = $f.before();
        own[0] = N.paragraph.create(line.attrs, pics[0]);
        tr.setNodeMarkup(from, null, { ...line.attrs, space: false }).insert(from, own); at = from + size;
      }
      else if (plain && $f.parentOffset < line.content.size) { const from = $f.pos + 1; tr.split($f.pos, 1, [{ type: N.paragraph, attrs: { space: false } }]).insert(from, own); at = from + size; }
      else { const from = $f.after(); tr.insert(from, last ? [...own, empty] : own); at = from + size; }
      const $at = tr.doc.resolve(at);
      tr.setSelection($at.nodeAfter && $at.nodeAfter.isTextblock && ((plain && $f.parentOffset < line.content.size) || last) ? P.TextSelection.create(tr.doc, at + 1) : P.TextSelection.create(tr.doc, at - 1));
    }
    view.dispatch(tr.scrollIntoView());
  }
  /* Files given to a box: each picture saved, then in the text, where you write or at its end. */
  async function give(place, files) {
    const st = at(place), no = Pictures.why();
    if (!st || st.readOnly || !files.length) return;
    if (no) { toast(no, 'error', ClaudeWork.state() === 'off' && !touchScreen() ? { label: 'Settings', run: () => Settings.open('links') } : null); return; }
    const { got, no: out } = await Pictures.take(files), it = itemOf(st), marks = got.map(Pictures.mark);
    const full = !!it && got.length > 0 && textOf(st).length + marks.join('\n').length + 2 > MOST;
    if (full) out.push('There is no more room in this text.');
    if (out.length) toast(out.join(' '), 'error');
    if (!it || !got.length || full) return;
    if (st.view) { putPictures(st.view, got); st.view.focus(); return; }
    it[st.kind.field] = [textOf(st).replace(/\s+$/, ''), ...marks].filter(Boolean).join('\n');
    kept(st, it);
    if (st.el.isConnected) { show(st); st.el.scrollTop = st.el.scrollHeight; }
  }
  /* Pasted anywhere in the panel or the full view, its title too, which takes no picture: into its text. Words win when a
     paste has both, as in a leader's box. */
  document.addEventListener('paste', e => {
    if (e.defaultPrevented) return;
    const place = ['full', 'side'].find(at), on = document.activeElement;
    if (!place || at(place).readOnly) return;
    const home = at(place).el.closest('.modal, #pvSide');
    if (on && on !== document.body ? !(home && home.contains(on)) : document.querySelector('.ch-pop') || (Panel.isOpen() && place !== 'full')) return;      // the large conversation, or a popup, is over it
    const f = ChatFiles.pasted(e);
    if (!f.length) return;
    e.preventDefault();
    give(place, f);
  });
  const over = (place, yes) => { const st = at(place); if (st) st.el.classList.toggle('over', !!yes && !st.readOnly); };
  /* Let go on the box: where it lands, writing from there. */
  function dropped(st, e) {
    if (!ChatFiles.hasFiles(e.dataTransfer) || st.readOnly) return;
    e.preventDefault(); e.stopPropagation();
    over(st.place, false);
    const files = [...e.dataTransfer.files], spot = { x: e.clientX, y: e.clientY };
    if (!files.some(f => /^image\//.test(f.type)) || Pictures.why()) { give(st.place, files); return; }      // says why, and writes nothing
    if (!st.view) start(st, spot); else { const r = st.view.posAtCoords({ left: spot.x, top: spot.y }); if (r) st.view.dispatch(st.view.state.tr.setSelection(P.TextSelection.near(st.view.state.doc.resolve(r.pos)))); }
    give(st.place, files);
  }

  /* pasted text is read as Markdown; copied text is written as Markdown */
  function pasted(text, $at) {
    if ($at.parent.type.spec.code) return new P.Slice(text ? P.Fragment.from(S.text(text)) : P.Fragment.empty, 0, 0);
    return P.Slice.maxOpen(Markdown.read(text).content);
  }
  function copied(slice) {
    const c = slice.content;
    try { return Markdown.write(N.doc.create(null, c.firstChild && c.firstChild.isInline ? N.paragraph.create(null, c) : c)); }
    catch (e) { return c.textBetween(0, c.size, '\n'); }
  }

  /* ---------- the box ---------- */
  const boxes = {}, MOST = 8000;                         // place: the box shown there, until what was written in it ends; the most letters a text holds
  const drawn = {};                                      // place: the box last drawn there, written in or not: where a picture goes
  const at = place => (drawn[place] && drawn[place].el.isConnected ? drawn[place] : null);
  /* what a box writes: which text of which thing, its names, and where to find it again, since a redraw keeps the box */
  const KINDS = {
    task: { field: 'description', label: 'Task description', find: (p, id) => p.todos.find(x => x.id === id),
      view: { side: 'pvTaskDescView', full: 'pvFullDescView' }, edit: { side: 'pvTaskDesc', full: 'pvFullDesc' } },
    note: { field: 'text', label: 'Note text', find: (p, id) => allNotes(p).find(x => x.id === id),
      view: { side: 'pvNoteBodyView', full: 'pvFullNoteView' }, edit: { side: 'pvNoteBody', full: 'pvFullNote' } } };
  const itemOf = st => st.kind.find(st.p, st.id) || null;
  const textOf = st => { const it = itemOf(st); return (it && it[st.kind.field]) || ''; };
  function make(kind, p, item, { place, hint = '', readOnly = false, onChange = null }) {
    const was = boxes[place];
    if (was && was.view && was.kind === kind && was.id === item.id && was.p === p) return was.el;   // being written: the same box, its editor kept, as the panel draws again
    if (was) stop(place);
    const st = { kind, p, id: item.id, place, hint, readOnly, onChange, view: null };
    st.el = h('div', { id: kind.view[place], class: 'pv-desc md desc-' + place, tabindex: readOnly ? null : '0', title: readOnly ? null : 'Click to write',
      onclick: e => clicked(st, e), onkeydown: e => keyed(st, e), onchange: e => ticked(st, e), onscroll: () => fade(st), onfocusout: e => left(st, e),
      ondragover: e => { if (!ChatFiles.hasFiles(e.dataTransfer) || st.readOnly || !takesDrop(e)) return; e.preventDefault(); e.stopPropagation(); e.dataTransfer.dropEffect = 'copy'; over(st.place, true); },
      ondragleave: e => { if (!st.el.contains(e.relatedTarget)) over(st.place, false); }, ondrop: e => { if (takesDrop(e)) dropped(st, e); } });
    st.el.addEventListener('load', () => fade(st), true);     // a picture came in, and the text is longer
    boxes[place] = drawn[place] = st;
    show(st);
    return st.el;
  }
  function show(st) {
    const text = textOf(st);
    st.el.classList.remove('writing');
    st.el.classList.toggle('empty', !text.trim());
    if (!st.readOnly) { st.el.tabIndex = 0; st.el.title = 'Click to write'; }
    st.el.replaceChildren(text.trim() ? Markdown.dom(text, { readOnly: st.readOnly }) : (st.hint || 'Nothing written.'));
    requestAnimationFrame(() => fade(st));
  }
  /* a picture is the box's own; a round's file goes on to the panel around it */
  const takesDrop = e => [...e.dataTransfer.items].some(x => x.kind === 'file' && /^image\//.test(x.type));
  /* the foot fades while more is below, as you read */
  const fade = st => st.el.classList.toggle('more', !st.view && st.place === 'side' && st.el.scrollHeight - st.el.scrollTop - st.el.clientHeight > 2);
  function clicked(st, e) {
    if (st.view || st.readOnly || e.target.closest('a.md-a, input.cb, .md-copy, .cf-shot')) return;
    const sel = getSelection();
    if (sel && !sel.isCollapsed && st.el.contains(sel.anchorNode)) return;    // text being picked out to copy
    start(st, { x: e.clientX, y: e.clientY });
  }
  function keyed(st, e) {
    if (st.view || st.readOnly || e.target !== st.el) return;
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); start(st, 'end'); }
  }
  /* a box ticked as you read: its one line of the text changes */
  function ticked(st, e) {
    if (st.view || !e.target.matches('input.cb') || e.target.dataset.line == null) return;
    const it = itemOf(st); if (!it) return;
    it[st.kind.field] = Markdown.tick(it[st.kind.field], +e.target.dataset.line, e.target.checked);
    kept(st, it);
    const top = st.el.scrollTop, line = e.target.dataset.line;
    show(st);
    st.el.scrollTop = top;
    const again = $(`input.cb[data-line="${line}"]`, st.el); if (again) again.focus({ preventScroll: true });
  }
  function start(st, at) {
    if (st.readOnly || st.view) return;
    boxes[st.place] = st;                                  // written in once before, and left since
    for (const k of Object.keys(boxes)) if (k !== st.place) stop(k, { quiet: true });
    if (!itemOf(st)) return;
    const top = st.el.scrollTop;
    st.el.replaceChildren();
    st.el.classList.remove('empty', 'more');
    st.el.classList.add('writing');
    st.el.removeAttribute('tabindex'); st.el.removeAttribute('title');
    const doc = Markdown.read(textOf(st));
    st.view = new P.EditorView(st.el, {
      state: P.EditorState.create({ doc, plugins: [rules, keys, P.keymap(P.baseKeymap), P.history(), P.tableEditing(), spaceUp] }),
      nodeViews: { list_item: itemView, image: pictureView },
      handlePaste: (v, e) => { const f = ChatFiles.pasted(e); if (f.length) give(st.place, f); return f.length > 0; }, handleDrop: (v, e, s, moved) => !moved && ChatFiles.hasFiles(e.dataTransfer) && takesDrop(e),
      attributes: { id: st.kind.edit[st.place], class: 'md-edit', role: 'textbox', 'aria-multiline': 'true', 'aria-label': st.kind.label, spellcheck: 'true' },
      clipboardTextParser: pasted, clipboardTextSerializer: copied,
      dispatchTransaction: tr => { const v = st.view; if (!v) return; v.updateState(v.state.apply(tr)); if (tr.docChanged) save(st); },
    });
    st.el.scrollTop = top;
    let sel = null;
    if (at && at.x != null) { const r = st.view.posAtCoords({ left: at.x, top: at.y }); if (r) sel = P.TextSelection.near(st.view.state.doc.resolve(r.pos)); }
    if (!sel) sel = at === 'start' ? P.TextSelection.atStart(doc) : P.TextSelection.atEnd(doc);
    st.view.dispatch(st.view.state.tr.setSelection(sel).scrollIntoView());
    st.view.focus();
  }
  /* each change is kept at once, as the field kept each key */
  function save(st) {
    const it = itemOf(st); if (!it) return;
    it[st.kind.field] = Markdown.write(st.view.state.doc).slice(0, MOST);
    kept(st, it);
  }
  /* saved as it is typed, which is not work; a note's card and foot follow it */
  function kept(st, it) {
    changed(st.p, { touch: false });
    if (st.onChange) st.onChange(it);
  }
  /* the focus left the box: it reads again; drawn again in place (the panel's redraw), it goes on being written */
  function left(st, e) {
    if (!st.view || (e.relatedTarget && st.el.contains(e.relatedTarget))) return;
    setTimeout(() => { if (st.view && st.el.isConnected && !st.el.contains(document.activeElement)) stop(st.place); }, 0);
  }
  function stop(place, { quiet = false } = {}) {
    const st = boxes[place]; if (!st) return;
    if (!st.view) { if (!quiet) delete boxes[place]; return; }
    const top = st.el.scrollTop;
    st.view.destroy(); st.view = null;
    if (st.el.isConnected) { show(st); st.el.scrollTop = top; }
    if (!quiet) delete boxes[place];
  }

  /* ---------- the full view ---------- */
  function popup(kind, p, item, { title, above, claude, onClose }) {
    stop('side', { quiet: true });
    const el = make(kind, p, item, { place: 'full', hint: 'Nothing written yet. Click here to write.' });
    Panel.open(title, h('div', { class: 'df-body' }, h('div', { class: 'df-col' }, el)), 'desc-full', {
      above: h('p', { class: 'df-ms' }, ...above),
      actions: [OpenInClaude.button({ id: 'pvFullClaude', ...claude, project: p, label: 'Claude', cls: 'btn-accent', accent: '#FFFFFF' })],
      onClose: () => { stop('full'); if (onClose) onClose(); } });
  }
  const box = (p, t, opts) => make(KINDS.task, p, t, opts);
  const note = (p, n, opts) => make(KINDS.note, p, n, opts);
  function full(p, t, { claude, milestone, onClose }) {
    popup(KINDS.task, p, t, { title: t.text, claude, onClose,
      above: [h('span', { class: 'ms-flag', html: iconSvg('flag', 14) }), milestone || 'No milestone'] });
  }
  /* a note in Full view, its task over it, or its project for one in Notes */
  function fullNote(p, n, { claude, onClose }) {
    const t = noteTask(p, n.id);
    popup(KINDS.note, p, n, { title: noteHead(n), claude, onClose,
      above: [h('span', { class: 'note-ic', 'aria-hidden': 'true', html: iconSvg(noteIcon(n), 14) }), h('bdi', null, t ? 'Note in ' + t.text : 'Note in ' + p.name)] });
  }

  return {
    box, note, full, fullNote,
    /* the side's box being written: start it (the line over the map's Ctrl+Enter), put the focus back after a redraw,
       and end it as the panel closes */
    write: (place, at = 'end') => { const st = boxes[place]; if (st) start(st, at); },
    writing: place => !!(boxes[place] && boxes[place].view),
    refocus: place => { const st = boxes[place]; if (st && st.view && st.el.isConnected) st.view.focus(); },
    stop, give, over,
  };
})();
