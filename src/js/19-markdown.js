/* Markdown in a task's description (0.3.34, Description Area, Rounds 1 to 4) and in a note's text. Each is kept as
   Markdown text, as before, so the copies for Claude get every mark. It is read here into a ProseMirror document, the one its box shows and
   its editor writes in (58-desc.js), and written back to text. Read and written again with nothing changed, it comes back
   as it was: each line stays a line, a blank line before a block is its `space`, and a list keeps its bullet, its
   number's mark and its indent; so writing one word never reshapes the rest.
   It reads titles # to ######, paragraphs line by line, - * + and 1. 1) lists with - [ ] boxes and nesting, > quotes,
   ``` code blocks, --- dividers and | tables |; in a line **bold**, *italics*, ~~struck out~~, `code`, [links](address),
   bare https:// addresses and ![pictures](address), one of his own by its name (58-pictures.js). It reads no escapes, so a Windows path keeps its backslashes. */
const Markdown = (() => {
  const SP = { space: { default: false } };
  const cls = (n, own) => [own, n.attrs.space ? 'sp' : ''].filter(Boolean).join(' ') || null;
  /* an address a link may open, and one a picture may show: never a script */
  const safeHref = u => (/^\s*(javascript|data|vbscript):/i.test(u || '') ? null : u || null);
  const imgSrc = u => (/^(https?:|file:|data:image\/)/i.test(u || '') ? u : null);

  const TB = PM.tableNodes({ tableGroup: 'block', cellContent: 'paragraph', cellAttributes: {} });
  TB.table = { ...TB.table, attrs: { ...(TB.table.attrs || {}), ...SP, delim: { default: null } }, toDOM: n => ['table', { class: cls(n) }, ['tbody', 0]] };

  const S = new PM.Schema({
    nodes: {
      doc: { content: 'block+' },
      paragraph: { group: 'block', content: 'inline*', attrs: SP, parseDOM: [{ tag: 'p' }], toDOM: n => ['p', { class: cls(n), dir: 'auto' }, 0] },
      heading: { group: 'block', content: 'inline*', defining: true, attrs: { level: { default: 1 }, ...SP },
        parseDOM: [1, 2, 3, 4, 5, 6].map(level => ({ tag: 'h' + level, attrs: { level } })),
        toDOM: n => ['h' + n.attrs.level, { class: cls(n, 'md-h' + n.attrs.level), dir: 'auto' }, 0] },
      blockquote: { group: 'block', content: 'block+', defining: true, attrs: SP, parseDOM: [{ tag: 'blockquote' }], toDOM: n => ['blockquote', { class: cls(n) }, 0] },
      code_block: { group: 'block', content: 'text*', marks: '', code: true, defining: true, attrs: { params: { default: '' }, fence: { default: '```' }, ...SP },
        parseDOM: [{ tag: 'pre', preserveWhitespace: 'full' }], toDOM: n => ['pre', { class: cls(n) }, ['code', 0]] },
      horizontal_rule: { group: 'block', attrs: { raw: { default: '---' }, ...SP }, parseDOM: [{ tag: 'hr' }], toDOM: n => ['hr', { class: cls(n) }] },
      bullet_list: { group: 'block', content: 'list_item+', attrs: { bullet: { default: '-' }, indent: { default: 0 }, ...SP },
        parseDOM: [{ tag: 'ul' }], toDOM: n => ['ul', { class: cls(n) }, 0] },
      ordered_list: { group: 'block', content: 'list_item+', attrs: { order: { default: 1 }, delim: { default: '.' }, indent: { default: 0 }, ...SP },
        parseDOM: [{ tag: 'ol', getAttrs: d => ({ order: +(d.getAttribute('start') || 1) }) }],
        toDOM: n => ['ol', { start: n.attrs.order !== 1 ? n.attrs.order : null, class: cls(n) }, 0] },
      /* checked: null, a plain item; true or false, a box. line: where it sits in the text, so a tick changes that line
         alone. num: its own number, kept only in a list whose numbers do not simply count up (1. 1. 1.) */
      list_item: { content: 'paragraph block*', defining: true, attrs: { checked: { default: null }, line: { default: null }, num: { default: null }, ...SP },
        parseDOM: [{ tag: 'li', getAttrs: d => { const b = d.querySelector(':scope > input[type="checkbox"]'); return { checked: b ? b.checked : null }; } }],
        toDOM: n => (n.attrs.checked === null ? ['li', { class: cls(n), dir: 'auto' }, 0]
          : ['li', { class: cls(n, 'task'), dir: 'auto' }, ['input', { type: 'checkbox', class: 'cb', checked: n.attrs.checked ? '' : null, 'data-line': n.attrs.line, 'aria-label': 'Done' }], ['div', 0]]) },
      ...TB,
      text: { group: 'inline' },
      image: { inline: true, group: 'inline', draggable: true, attrs: { src: {}, alt: { default: '' }, title: { default: null } },
        parseDOM: [{ tag: 'img[data-pic]', getAttrs: d => ({ src: d.getAttribute('data-pic'), alt: d.getAttribute('alt') || '' }) },
          { tag: 'img[src]', getAttrs: d => ({ src: d.getAttribute('src'), alt: d.getAttribute('alt') || '', title: d.getAttribute('title') }) }],
        toDOM: n => ['img', Pictures.is(n.attrs.src) ? { 'data-pic': n.attrs.src, alt: n.attrs.alt } : { src: imgSrc(n.attrs.src), alt: n.attrs.alt, title: n.attrs.title }] },
      hard_break: { inline: true, group: 'inline', selectable: false, parseDOM: [{ tag: 'br' }], toDOM: () => ['br'] },
    },
    marks: {
      link: { attrs: { href: {}, title: { default: null }, bare: { default: false } }, inclusive: false,
        parseDOM: [{ tag: 'a[href]', getAttrs: d => ({ href: d.getAttribute('data-href') || d.getAttribute('href') }) }],
        toDOM: m => ['a', { class: 'md-a', 'data-href': m.attrs.href, title: m.attrs.href }, 0] },
      strong: { parseDOM: [{ tag: 'strong' }, { tag: 'b' }], toDOM: () => ['strong', 0] },
      em: { parseDOM: [{ tag: 'em' }, { tag: 'i' }], toDOM: () => ['em', 0] },
      strike: { parseDOM: [{ tag: 's' }, { tag: 'del' }], toDOM: () => ['s', 0] },
      code: { parseDOM: [{ tag: 'code' }], toDOM: () => ['code', 0] },
    },
  });
  const N = S.nodes, M = S.marks;

  /* ---------- reading a line ---------- */
  /* Where a link goes, in brackets: an address, or one between < and >, as a path with spaces is written; a ( ) inside it
     stays with it. The text keeps it as written (write), and hrefOf is the address alone: with no < >, no "title" after
     it, and for a file on this PC no line number (page.js:42, page.js#L42), which File Explorer cannot find. */
  const TO = '<[^<>\\n]+>|(?:[^()]|\\([^()]*\\))+';
  const LINK = new RegExp('^\\[([^\\]]+)\\]\\((' + TO + ')\\)');
  const hrefOf = raw => {
    let u = String(raw || '').trim();
    const m = u.match(/^<([^<>]*)>/);
    u = m ? m[1].trim() : u.replace(/\s+(?:"[^"]*"|'[^']*')$/, '');
    if (!winPathOf(u)) return u;
    if (/%[0-9a-f]{2}/i.test(u) && !/^file:/i.test(u)) { try { u = decodeURIComponent(u); } catch (e) { /* a % of its own */ } }
    return u.replace(/(?:#L\d+(?:-L?\d+)?|(\.\w+):\d+(?::\d+)?)$/i, '$1');
  };
  /* an address written bare, with what only ends the sentence left off it */
  const URL_AT = /^https?:\/\/[^\s<>"`]+/i;
  const bareUrl = (s, i) => {
    const m = (i === 0 || !/[\p{L}\p{N}_]/u.test(s[i - 1])) && s.slice(i).match(URL_AT);
    if (!m) return null;
    let u = m[0].replace(/[.,;:!?'*]+$/, '');
    if (u.endsWith(')') && !u.includes('(')) u = u.slice(0, -1).replace(/[.,;:!?'*]+$/, '');
    return /^https?:\/\/./i.test(u) ? u : null;
  };
  function inline(s, marks = []) {
    const out = []; let buf = '', i = 0;
    const flush = () => { if (buf) { out.push(S.text(buf, marks)); buf = ''; } };
    const add = (type, attrs) => type.create(attrs).addToSet(marks);
    while (i < s.length) {
      const r = s.slice(i), c = s[i]; let m = null;
      if (c === '`' && (m = r.match(/^(`+)([^`]|[^`][\s\S]*?[^`])\1(?!`)/))) { flush(); out.push(S.text(m[2], add(M.code))); }
      else if (c === '!' && (m = r.match(/^!\[([^\]]*)\]\(([^)\s]+)\)/))) { flush(); out.push(N.image.create({ src: m[2], alt: m[1] })); }
      else if (c === '[' && (m = r.match(LINK))) { flush(); out.push(...inline(m[1], add(M.link, { href: m[2].trim() }))); }
      else if (c === '*' && (m = r.match(/^\*\*(?=\S)([\s\S]*?\S)\*\*/))) { flush(); out.push(...inline(m[1], add(M.strong))); }
      else if (c === '~' && (m = r.match(/^~~(?=\S)([\s\S]*?\S)~~/))) { flush(); out.push(...inline(m[1], add(M.strike))); }
      else if (c === '*' && s[i - 1] !== '*' && (m = r.match(/^\*(?=[^\s*])([\s\S]*?[^\s*])\*(?!\*)/))) { flush(); out.push(...inline(m[1], add(M.em))); }
      else if (/[hH]/.test(c) && (m = bareUrl(s, i))) { flush(); out.push(S.text(m, add(M.link, { href: m, bare: true }))); m = [m]; }
      if (m) { i += m[0].length; continue; }
      buf += c; i++;
    }
    flush();
    return out;
  }

  /* ---------- reading the blocks ---------- */
  const RX = {
    fence: /^ {0,3}(`{3,}|~{3,})[ \t]*(.*)$/,
    heading: /^ {0,3}(#{1,6})(?:[ \t]+(.*))?$/,
    hr: /^ {0,3}(?:(?:-[ \t]*){3,}|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,})$/,
    quote: /^ {0,3}> ?(.*)$/,
    item: /^([ \t]*)([-*+]|\d{1,9}[.)])([ \t]+)(.*)$/,
    row: /^\s*\|.*\|\s*$/,
    delim: /^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$/,
  };
  const indentOf = l => { let n = 0; for (const ch of l) { if (ch === ' ') n++; else if (ch === '\t') n += 4 - (n % 4); else break; } return n; };
  /* a line with its first `cols` columns of indent taken off */
  const dedent = (l, cols) => { let n = 0, i = 0; while (i < l.length && n < cols && (l[i] === ' ' || l[i] === '\t')) { n += l[i] === '\t' ? 4 - (n % 4) : 1; i++; } return l.slice(i); };
  const cells = l => {
    let s = l.trim();
    if (s.startsWith('|')) s = s.slice(1);
    if (s.endsWith('|') && !s.endsWith('\\|')) s = s.slice(0, -1);
    return s.split(/(?<!\\)\|/).map(c => c.trim().replace(/\\\|/g, '|'));
  };
  const isItem = l => RX.item.test(l) && !RX.hr.test(l);

  function readBlocks(L, base) {
    const out = []; let i = 0, space = false;
    const push = node => { out.push(node); space = false; };
    while (i < L.length) {
      const l = L[i]; let m;
      if (!l.trim()) { if (out.length) space = true; i++; continue; }
      if ((m = l.match(RX.fence)) && !(m[1][0] === '`' && m[2].includes('`'))) {   // ```code``` on one line is inline code, not a fence
        const fence = m[1], code = [];
        const closes = x => { const t = x.trim(); return t[0] === fence[0] && /^(`{3,}|~{3,})$/.test(t) && t.length >= fence.length; };
        i++;
        while (i < L.length && !closes(L[i])) code.push(L[i++]);
        i++;
        push(N.code_block.create({ params: m[2].trim(), fence, space }, code.length && code.join('\n') ? S.text(code.join('\n')) : null));
        continue;
      }
      if ((m = l.match(RX.heading))) { push(N.heading.create({ level: m[1].length, space }, inline(m[2] || ''))); i++; continue; }
      if (RX.hr.test(l)) { push(N.horizontal_rule.create({ raw: l, space })); i++; continue; }
      if (RX.row.test(l) && i + 1 < L.length && L[i + 1].includes('|') && L[i + 1].includes('-') && RX.delim.test(L[i + 1])) {
        const head = cells(l), delim = L[i + 1], rows = [];
        i += 2;
        while (i < L.length && RX.row.test(L[i])) rows.push(cells(L[i++]));
        const row = (cs, type) => N.table_row.create(null, head.map((_, k) => type.create(null, N.paragraph.create(null, inline(cs[k] || '')))));
        push(N.table.create({ space, delim }, [row(head, N.table_header), ...rows.map(r => row(r, N.table_cell))]));
        continue;
      }
      if (RX.quote.test(l)) {
        const inner = [], at = i;
        while (i < L.length && (m = L[i].match(RX.quote))) { inner.push(m[1]); i++; }
        const kids = readBlocks(inner, base + at);
        push(N.blockquote.create({ space }, kids.length ? kids : [N.paragraph.create()]));
        continue;
      }
      if (isItem(l)) { const [list, next] = readList(L, i, base, space); push(list); i = next; continue; }
      push(N.paragraph.create({ space }, inline(l)));
      i++;
    }
    return out;
  }

  function readList(L, i, base, space) {
    const first = L[i].match(RX.item), indent = indentOf(first[1]), ordered = /\d/.test(first[2]);
    const mark = ordered ? first[2].slice(-1) : first[2];
    const same = l => { const m = isItem(l) && l.match(RX.item); return !!m && indentOf(m[1]) === indent && (ordered ? /\d/.test(m[2]) && m[2].slice(-1) === mark : m[2] === mark); };
    const items = [], nums = []; let gap = false;
    while (i < L.length && same(L[i])) {
      const m = L[i].match(RX.item), at = indentOf(m[1] + ' '.repeat(m[2].length) + m[3]);
      if (ordered) nums.push(+m[2].slice(0, -1));
      let text = m[4], checked = null, c;
      if ((c = text.match(/^\[([ xX])\](?:[ \t]+([\s\S]*)|$)/))) { checked = c[1] !== ' '; text = c[2] || ''; }
      const kids = [N.paragraph.create(null, inline(text))], line = base + i;
      let inner = false;
      i++;
      while (i < L.length) {
        const l = L[i];
        if (!l.trim()) {                                     // a blank line: the item goes on only if a deeper line follows
          let j = i; while (j < L.length && !L[j].trim()) j++;
          if (j < L.length && indentOf(L[j]) >= at) { inner = true; i = j; continue; }
          break;
        }
        const ind = indentOf(l);
        if (isItem(l) && ind > indent) {                      // a list inside it
          const [sub, next] = readList(L, i, base, inner);
          kids.push(sub.type.create({ ...sub.attrs, indent: Math.max(0, ind - at) }, sub.content));
          i = next; inner = false; continue;
        }
        if (ind < at) break;
        kids.push(N.paragraph.create({ space: inner }, inline(dedent(l, at))));
        inner = false; i++;
      }
      items.push(N.list_item.create({ checked, line, space: gap }, kids));
      gap = false;
      if (i < L.length && !L[i].trim()) {                    // a blank line between two of its items
        let j = i; while (j < L.length && !L[j].trim()) j++;
        if (j < L.length && same(L[j])) { gap = true; i = j; }
      }
    }
    const attrs = ordered ? { order: +first[2].slice(0, -1), delim: mark, indent, space } : { bullet: mark, indent, space };
    const counts = nums.every((n, k) => n === nums[0] + k);  // numbers that count up are written again as they come; others as they were
    const kept = ordered && !counts ? items.map((it, k) => it.type.create({ ...it.attrs, num: nums[k] }, it.content)) : items;
    return [(ordered ? N.ordered_list : N.bullet_list).create(attrs, kept), i];
  }

  function read(text) {
    const kids = readBlocks(String(text || '').replace(/\r\n?/g, '\n').split('\n'), 0);
    return N.doc.create(null, kids.length ? kids : [N.paragraph.create()]);
  }

  /* ---------- writing it back ---------- */
  const ORDER = ['link', 'strong', 'em', 'strike', 'code'];
  const WRAP = { strong: '**', em: '*', strike: '~~', code: '`' };
  const opens = m => (m.type === M.link ? (m.attrs.bare ? '' : '[') : WRAP[m.type.name]);
  const closes = m => (m.type === M.link ? (m.attrs.bare ? '' : '](' + m.attrs.href + ')') : WRAP[m.type.name]);
  function inlineText(node, br) {
    let s = '';
    const open = [];
    node.forEach(c => {
      const ms = [...c.marks].sort((a, b) => ORDER.indexOf(a.type.name) - ORDER.indexOf(b.type.name));
      let keep = 0;
      while (keep < open.length && keep < ms.length && open[keep].eq(ms[keep])) keep++;
      while (open.length > keep) s += closes(open.pop());
      for (let k = keep; k < ms.length; k++) { s += opens(ms[k]); open.push(ms[k]); }
      s += c.isText ? c.text : c.type === N.hard_break ? br : c.type === N.image ? '![' + c.attrs.alt + '](' + c.attrs.src + ')' : '';
    });
    while (open.length) s += closes(open.pop());
    return s;
  }
  function blocksText(node) {
    let s = '';
    node.forEach((b, _, i) => { s += (i ? '\n' + (b.attrs.space ? '\n' : '') : '') + blockText(b); });
    return s;
  }
  function listText(n) {
    const out = [];
    let num = n.attrs.order - 1;
    n.forEach((item, _, k) => {
      num = item.attrs.num != null ? item.attrs.num : num + 1;
      const marker = n.type === N.ordered_list ? num + n.attrs.delim : n.attrs.bullet;
      const box = item.attrs.checked === null ? '' : '[' + (item.attrs.checked ? 'x' : ' ') + '] ';
      const pad = ' '.repeat(marker.length + 1);
      const [head, ...rest] = blocksText(item).split('\n');
      out.push((k && item.attrs.space ? '\n' : '') + marker + ' ' + box + head + rest.map(r => '\n' + (r ? pad + r : '')).join(''));
    });
    const ind = ' '.repeat(n.attrs.indent);
    return out.join('\n').split('\n').map(l => (l ? ind + l : l)).join('\n');
  }
  function tableText(n) {
    const rows = [];
    n.forEach(r => { const cs = []; r.forEach(c => cs.push(inlineText(c.firstChild || c, ' ').replace(/\|/g, '\\|'))); rows.push('| ' + cs.join(' | ') + ' |'); });
    const cols = n.firstChild ? n.firstChild.childCount : 0;
    rows.splice(1, 0, n.attrs.delim && cells(n.attrs.delim).length === cols ? n.attrs.delim : '|' + ' --- |'.repeat(cols));
    return rows.join('\n');
  }
  function blockText(b) {
    switch (b.type) {
      case N.paragraph: return inlineText(b, '\n');
      case N.heading: return '#'.repeat(b.attrs.level) + (b.content.size ? ' ' + inlineText(b, ' ') : '');
      case N.blockquote: return blocksText(b).split('\n').map(l => (l ? '> ' + l : '>')).join('\n');
      case N.code_block: return b.attrs.fence + b.attrs.params + '\n' + (b.textContent ? b.textContent + '\n' : '') + b.attrs.fence;
      case N.horizontal_rule: return b.attrs.raw;
      case N.bullet_list: case N.ordered_list: return listText(b);
      case N.table: return tableText(b);
      default: return b.textContent;
    }
  }
  const write = doc => blocksText(doc).replace(/^\n+/, '').replace(/\s+$/, '');

  /* a box ticked where it is read: that one line changes, nothing else */
  function tick(text, line, on) {
    const L = String(text || '').replace(/\r\n?/g, '\n').split('\n');
    if (L[line] == null) return text;
    L[line] = L[line].replace(/^((?:[ \t]*>[ \t]?)*[ \t]*(?:[-*+]|\d{1,9}[.)])[ \t]+)\[[ xX]\]/, (m, lead) => lead + (on ? '[x]' : '[ ]'));
    return L.join('\n');
  }

  /* the description to read: links that open as the project's links do, and boxes to tick unless it is only to read */
  function aim(a, to) {
    const t = linkTarget({ url: hrefOf(to) });
    if (t.href) a.setAttribute('href', t.href);
    if (t.blank) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
    a.title = t.title;
    if (t.copies) a.addEventListener('click', linkClick(t));
    if (!t.href) a.addEventListener('click', e => e.preventDefault());
    return a;
  }
  /* plain words with the web addresses in them as links, for what is not Markdown: your own messages, and a question */
  function links(text) {
    const s = String(text || ''), out = [];
    let from = 0;
    for (let i = 0; i < s.length; i++) {
      const u = /[hH]/.test(s[i]) && bareUrl(s, i);
      if (!u) continue;
      if (i > from) out.push(s.slice(from, i));
      out.push(aim(h('a', { class: 'md-a' }, u), u));
      from = i + u.length; i = from - 1;
    }
    if (from < s.length) out.push(s.slice(from));
    return out;
  }
  function dom(text, { readOnly = false } = {}) {
    const frag = PM.DOMSerializer.fromSchema(S).serializeFragment(read(text).content);
    for (const cb of frag.querySelectorAll('input.cb')) cb.disabled = readOnly;
    for (const a of frag.querySelectorAll('a.md-a')) aim(a, a.getAttribute('data-href'));
    for (const im of frag.querySelectorAll('img[data-pic]')) im.replaceWith(Pictures.el(im.getAttribute('data-pic'), im.alt));
    for (const c of frag.querySelectorAll('code')) {                         // an address in code marks opens too
      const u = c.textContent;
      if (!c.closest('pre, a') && bareUrl(u, 0) === u) { const a = aim(h('a', { class: 'md-a' }), u); c.replaceWith(a); a.append(c); }
    }
    for (const pre of frag.querySelectorAll('pre')) {                        // a code block has its copy button, beside it so it stays put as the block scrolls
      const box = h('div', { class: 'md-code' });
      pre.replaceWith(box);
      box.append(pre, copyBtn('md-copy', 'Copy this block', () => pre.textContent));
    }
    return frag;
  }

  /* the text with its marks taken off, a line a line with no blank ones, for a preview: a list keeps its bullets and
     numbers, a box shows as one, a table's cells sit side by side */
  function plain(text) {
    const out = [];
    const words = n => { let s = ''; n.forEach(c => { s += c.isText ? c.text : c.type === N.hard_break ? '\n' : c.type === N.image ? c.attrs.alt : ''; }); return s; };
    const walk = (node, lead) => {
      if (node.type === N.bullet_list || node.type === N.ordered_list) {
        let num = node.attrs.order - 1;
        node.forEach(item => {
          num = item.attrs.num != null ? item.attrs.num : num + 1;
          const mark = item.attrs.checked !== null ? (item.attrs.checked ? '\u2611 ' : '\u2610 ') : node.type === N.ordered_list ? num + node.attrs.delim + ' ' : '\u2022 ';
          item.forEach((kid, _, k) => (k ? walk(kid, lead + '  ') : out.push(lead + mark + words(kid))));
        });
      } else if (node.type === N.blockquote) node.forEach(kid => walk(kid, lead));
      else if (node.type === N.table) node.forEach(row => { const cs = []; row.forEach(c => cs.push(words(c.firstChild || c))); out.push(lead + cs.filter(Boolean).join(' \u00b7 ')); });
      else if (node.type === N.code_block) out.push(...node.textContent.split('\n').map(l => lead + l));
      else if (node.isTextblock) out.push(...words(node).split('\n').map(l => lead + l));
    };
    read(text).forEach(b => walk(b, ''));
    return out.filter(l => l.trim()).join('\n');
  }
  /* a plain line without its bullet, number or box, to name something by */
  const bare = line => line.trim().replace(/^(?:[\u2022\u2610\u2611]|\d{1,9}[.)])\s+/, '');

  return { schema: S, read, write, tick, dom, links, plain, bare, inline, safeHref, imgSrc, hrefOf };
})();
