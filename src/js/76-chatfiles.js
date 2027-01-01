/* ---------- Pictures and files in a leader's conversation (Pictures in the Chat, Round 1) ----------
   His task "Pasting images in the chat" in Nullovation City Hall, Leader Large Panel: "I always switch to T3 just to paste
   images for visual bugs and mocks." The panel (77-chat.js) draws a box and its messages; what they hold is here.
   - In the box (A1, "Small, over your words"): what you paste or drop waits over your words, a small one each with an x
     and its number, up to 8, T3's most. A click shows it large. Enter sends it all as one message.
   - Its number goes among the words too (p2, his note: "I would like to see them in text too, like [1] and [2] but with
     nice design"): pasted while there are words, it lands where the caret is, and a click on a number puts it there. It
     reads as a gold square, in the box and in the message, where a click opens that picture. One Backspace takes it whole,
     and with one taken out of the box the rest are numbered again. Claude gets them named so: picture 2.png.
   - In a message (p1): over its words, one at its own size up to a limit, several side by side; what is no picture is its
     name and size. The pictures you pasted in T3 itself and the ones Claude shows you are drawn the same (p9).
   - One, large (p3): over everything, the arrows going through the conversation's, a small one at twice its size.
   A file is saved in the Claude folder, t3/files, the moment it comes, and its send names it: the T3 helper hands it to T3.
   Kept in this browser (nullovation-city:chatFiles): what each message sent from here held, by T3's id for it. */
const ChatFiles = (() => {
  const MOST = 8, IMAGE_MOST = 10 * 1024 * 1024, FILE_MOST = 50 * 1024 * 1024, DIR = 't3/files/';
  const KINDS = { 'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp', 'image/gif': 'gif' };      // the ones T3 hands Claude as a picture
  const size = n => (n >= 1024 * 1024 ? (n / 1024 / 1024).toFixed(1) + ' MB' : Math.max(1, Math.round(n / 1024)) + ' KB');
  const plain = s => String(s || '').replace(/[\x00-\x1f"<>|[\]]+/g, ' ').trim().slice(0, 100);

  /* ---------- a picture as the page can show it ---------- */
  const pics = new Map();                                    // its name in t3/files: { url, w, h }, null when it is not there, or the promise of it
  const measure = blob => new Promise(ok => {
    const url = URL.createObjectURL(blob), im = new Image();
    im.onload = () => ok(im.naturalWidth && im.naturalHeight ? { url, w: im.naturalWidth, h: im.naturalHeight, im } : null);
    im.onerror = () => { URL.revokeObjectURL(url); ok(null); };
    im.src = url;
  });
  const at = file => (file.includes('/') ? file : DIR + file);       // one of a description's says its own folder (58-pictures.js)
  function look(file) {
    if (!pics.has(file)) pics.set(file, (async () => {
      const f = typeof ClaudeWork !== 'undefined' ? await ClaudeWork.file(at(file)) : null, m = f && await measure(f), got = m ? { url: m.url, w: m.w, h: m.h } : null;
      if (got) pics.set(file, got); else pics.delete(file);     // not there yet, or the folder not open: asked again when it is drawn again
      return got;
    })());
    return pics.get(file);
  }
  const hold = (file, m) => { pics.set(file, { url: m.url, w: m.w, h: m.h }); };      // one just saved, shown with no read
  const ready = file => { const x = look(file); return x && !(x instanceof Promise) ? x : null; };
  function imgEl(file, { w = 0, h: tall = 0 } = {}) {
    const im = h('img', { alt: '', decoding: 'async', draggable: 'false' }), x = ready(file);
    const room = (a, b) => { im.style.setProperty('--w', a); im.style.setProperty('--h', b); }, set = p => { room(p.w, p.h); im.src = p.url; im.classList.remove('off'); };
    if (x) set(x); else { if (w && tall) room(w, tall); im.classList.add('off'); find(3); }
    /* not there at once: the Claude folder may still be opening, after a reload */
    function find(left) {
      Promise.resolve(look(file)).then(p => {
        const b = im.closest('.cf-shot');
        if (p) set(p); else if (left) setTimeout(() => find(left - 1), 1000); else if (b) b.replaceWith(h('span', { class: 'cf-gone' }, 'This picture is no longer kept.'));
      });
    }
    return im;
  }

  /* ---------- what waits in a box ---------- */
  const box = new Map();                                     // a draft's key: its files, in order: { id, name, pasted, file, img, size, w, h, wait }
  let words = { get: () => '', set: () => {}, insert: () => {}, moved: () => {} };      // the words over the same key (77-chat.js)
  const of = key => box.get(key) || [], count = key => of(key).length;
  const put = (key, v) => { if (v.length) box.set(key, v); else box.delete(key); };
  const hasFiles = dt => !!dt && [...dt.types].includes('Files');

  /* What came is there at once, in its place, while it is read and saved. */
  function add(key, list) {
    if (!list.length) return;
    if (!T3.able('files')) {
      toast('Pictures go from here once the new T3 setup has run on this PC.', 'error', typeof Setups !== 'undefined' ? { label: 'Get the setup', run: () => Setups.get('t3') } : null);
      return;
    }
    const v = [...of(key)], fits = list.slice(0, Math.max(0, MOST - v.length)), over = list.length - fits.length, first = v.length + 1;
    for (const f of fits) {
      const x = { id: uid('cf').replace(/_/g, '-').toLowerCase(), name: plain(f.name) || 'a file', pasted: /^image\.\w+$/i.test(f.name || ''), file: '', img: /^image\//.test(f.type), size: f.size, w: 0, h: 0, wait: null };
      x.wait = take(x, f).then(() => { x.wait = null; words.moved(); return ''; }, e => { x.wait = null; out(key, x.id); return x.name + ' ' + (e && e.say ? e.say : 'could not be read') + '.'; });
      v.push(x);
    }
    put(key, v);
    Promise.all(v.map(x => x.wait)).then(got => {            // what stays out, said together
      const no = [...got.filter(Boolean), over ? 'T3 takes ' + MOST + ' in one message: ' + (over === 1 ? 'the last one stays' : 'the last ' + over + ' stay') + ' out.' : ''].filter(Boolean);
      if (no.length) toast(no.join(' '), 'error');
    });
    if (fits.length && words.get(key).trim()) words.insert(key, fits.map((_, i) => '[' + (first + i) + ']').join(' '));
    words.moved();
  }
  /* A file made fit for Claude: a picture of a kind it does not take, or over 10 MB, is drawn again as one it does. img:
     whether it goes as a picture, end its ending then; m: what the browser makes of it, null when it cannot draw it. */
  async function fit(f) {
    let blob = f, type = f.type, m = /^image\//.test(type) ? await measure(f) : null;
    if (m && (!KINDS[type] || f.size > IMAGE_MOST) && type !== 'image/gif') {
      const again = await redraw(m);
      if (again) { blob = again; type = again.type; m = await measure(blob); }
    }
    return { blob, m, img: !!(m && KINDS[type] && blob.size <= IMAGE_MOST), end: KINDS[type] || '' };
  }
  /* One file read and saved in the Claude folder; what the browser cannot draw goes as a file. */
  async function take(x, f) {
    const no = say => { const e = new Error(say); e.say = say; return e; };
    if (!f.size) throw no('is empty');
    const { blob, m, img, end: kind } = await fit(f);
    if (blob.size > FILE_MOST) throw no('is over 50 MB, the most T3 takes');
    const end = img ? kind : ((/\.([a-z0-9]{1,10})$/i.exec(f.name || '') || [])[1] || 'bin').toLowerCase(), file = x.id + '.' + end;
    try { await ClaudeWork.write(DIR + file, blob); } catch (e) { throw no('could not be saved in the Claude folder'); }
    if (img) hold(file, m);
    Object.assign(x, { file, img, size: blob.size, w: m ? m.w : 0, h: m ? m.h : 0, ...(img ? { name: x.name.replace(/\.\w+$/, '') + '.' + end } : {}) });
  }
  async function redraw(m) {
    const c = document.createElement('canvas'), as = (t, q) => new Promise(ok => c.toBlob(ok, t, q));
    for (let k = 1; k > .08; k /= 1.5) {
      c.width = Math.max(1, Math.round(m.w * k)); c.height = Math.max(1, Math.round(m.h * k));
      c.getContext('2d').drawImage(m.im, 0, 0, c.width, c.height);
      for (const [t, q] of [['image/png'], ['image/webp', .92]]) { const b = await as(t, q); if (b && b.type === t && b.size <= IMAGE_MOST) return b; }
    }
    return null;
  }
  /* One taken out: its number goes from the words, and the ones after it move down. */
  function out(key, id) {
    const v = of(key), i = v.findIndex(x => x.id === id);
    if (i < 0) return;
    const [x] = v.slice(i, i + 1), n = i + 1;
    put(key, v.filter(y => y !== x));
    if (x.file) ClaudeWork.remove(DIR + x.file).catch(() => { /* the T3 watcher clears it in three weeks */ });
    const was = words.get(key), now = was.replace(/( ?)\[([1-8])\]/g, (w, sp, d) => (+d === n ? '' : +d > n ? sp + '[' + (d - 1) + ']' : w));
    if (now !== was) words.set(key, now);
    words.moved();
  }
  const saving = key => (of(key).some(x => x.wait) ? Promise.all(of(key).map(x => x.wait)) : null);
  /* All of a box, as its message takes them: each named so Claude can tell which one a [2] in the words is. */
  function claim(key) {
    const v = of(key);
    box.delete(key);
    return v.map((x, i) => ({ file: x.file, name: x.pasted ? 'picture ' + (i + 1) + x.file.slice(x.file.lastIndexOf('.')) : v.length > 1 ? (i + 1) + ' ' + x.name : x.name, img: x.img, size: x.size, w: x.w, h: x.h }));
  }
  function giveBack(key, files) { if (files.length) box.set(key, files.map(f => ({ id: f.file.replace(/\.\w+$/, ''), wait: null, pasted: /^picture \d\.\w+$/.test(f.name), ...f, name: f.name.replace(/^\d /, '') }))); }
  function move(from, to) { if (box.has(from)) { box.set(to, box.get(from)); box.delete(from); } }
  /* What a send says of them (67-t3.js); question: the one of Claude's that they answer. */
  const wire = files => (files || []).map(f => ({ file: f.file, name: f.name, ...(f.question ? { question: f.question } : {}) }));

  const xBtn = (n, go) => h('button', { class: 'cf-x', type: 'button', title: 'Take it out', 'aria-label': 'Take ' + n + ' out', html: iconSvg('close', 9), onclick: go });
  function strip(key) {
    const v = of(key);
    return { sig: v.length ? JSON.stringify([key, v.map(x => [x.id, !!x.wait, x.img, x.name])]) : '', make: () => v.map((x, i) => {
      const n = i + 1, num = h('button', { class: 'cf-n', type: 'button', title: 'Put its number in your words', 'aria-label': 'Put ' + n + ' in your words', onpointerdown: e => e.preventDefault(), onclick: () => words.insert(key, '[' + n + ']') }, String(n));
      const see = x.img && !x.wait ? h('button', { class: 'cf-b', type: 'button', title: x.w + ' by ' + x.h + ', ' + size(x.size) + '. Click to see it large', 'aria-label': 'Picture ' + n + ', see it large', onclick: () => { const l = of(key).filter(y => y.img && !y.wait); view(l.map(y => y.file), l.indexOf(x)); } }, imgEl(x.file, x))
        : x.img ? h('span', { class: 'cf-b wait', role: 'status' }, 'Reading it') : docEl(x);
      return h('span', { class: 'cf-one' + (x.img ? '' : ' doc') }, see, num, xBtn(x.img ? 'picture ' + n : x.name, () => out(key, x.id)));
    }) };
  }
  const docEl = f => h('span', { class: 'cf-doc' }, h('span', { class: 'cf-doc-ic', 'aria-hidden': 'true', html: iconSvg('doc', 16) }), h('span', { class: 'cf-doc-n' }, h('b', { dir: 'auto' }, f.name), h('span', null, f.size ? size(f.size) : 'A file')));
  const hint = key => 'Say something about ' + (count(key) > 1 ? 'them' : 'it') + ', or send ' + (count(key) > 1 ? 'them' : 'it') + ' as ' + (count(key) > 1 ? 'they are' : 'it is');

  /* ---------- a number among the words ---------- */
  const REF = /\[([1-8])\](?!\()/g;                          // not a Markdown link, [1](address)
  const refs = (text, n) => [...String(text).matchAll(REF)].filter(m => +m[1] <= n);
  /* The number the caret stands right after (Backspace) or right before (Delete): from where to where, or null. */
  const refAt = (text, at, back, n) => { const m = refs(text, n).find(x => (back ? x.index + 3 : x.index) === at); return m ? [m.index, m.index + 3] : null; };
  /* The words with each number as its square; make: what one is, given its number. */
  function split(text, n, make, rest = x => [x]) {
    const got = []; let from = 0;
    for (const m of refs(text, n)) { if (m.index > from) got.push(...rest(text.slice(from, m.index))); got.push(make(+m[1])); from = m.index + 3; }
    if (from < text.length) got.push(...rest(text.slice(from)));
    return got;
  }
  /* In the box: the same three characters, the brackets the square's own color, so the words over the field sit exactly on it. */
  const inked = (text, n) => split(text, n, d => h('span', { class: 'cf-ink' }, h('i', null, '['), String(d), h('i', null, ']')));

  /* ---------- what a message holds ---------- */
  const KEEP = 'nullovation-city:chatFiles', KEPT_FOR = 20 * 864e5;      // the files themselves go after three weeks
  const kept = (() => {
    try {
      const v = JSON.parse(localStorage.getItem(KEEP) || '{}'), now = Date.now();
      return new Map(Object.entries(v && typeof v === 'object' ? v : {}).filter(([, x]) => x && Array.isArray(x.files) && now - (x.at || 0) < KEPT_FOR));
    } catch (e) { return new Map(); }
  })();
  /* T3 has a message with files: what it held, by T3's id for it, so it shows whatever T3's own data says. */
  function keep(id, files) {
    if (!id || !files || !files.length || kept.has(id)) return;
    kept.set(id, { at: Date.now(), files });
    try { localStorage.setItem(KEEP, JSON.stringify(Object.fromEntries(kept))); } catch (e) { /* while the page stays open */ }
  }
  /* What a message of yours holds: as it went from here, else as the T3 watcher found it. */
  const held = i => { const k = i.m && kept.get(i.m); return k ? k.files : i.files || []; };
  /* As the watcher says it, taken with care: a picture has its copy's name, anything else only its own. */
  const readList = v => (Array.isArray(v) ? v : []).filter(f => f && typeof f.name === 'string').slice(0, 20).map(f => {
    const file = typeof f.file === 'string' && /^[a-z0-9][a-z0-9_-]{3,120}\.[a-z0-9]{1,10}$/.test(f.file) ? f.file : '';
    return { name: f.name.slice(0, 200), size: typeof f.size === 'number' ? f.size : 0, file, img: !!file };
  });
  const readPics = v => { const o = {}; for (const [k, f] of Object.entries(v && typeof v === 'object' ? v : {})) { const [x] = readList([{ name: 'a picture', file: f }]); if (x && x.file) o[k] = x.file; } return o; };
  /* In a few words, where a message is only named: a row, a card on the map. */
  function say(files) {
    const n = files.length;
    return !n ? '' : files.every(f => f.img) ? (n === 1 ? 'A picture' : n + ' pictures') : n === 1 ? files[0].name : n + ' files';
  }
  const shot = (f, n = 0, name = '') => h('button', { class: 'cf-shot', type: 'button', 'data-file': f.file, title: 'See it large', 'aria-label': (n ? 'Picture ' + n : name || 'The picture') + ', see it large' }, imgEl(f.file, f), n ? h('b', { class: 'cf-n' }, String(n)) : null);
  /* Over a message's words: its pictures, then what is no picture, numbered once there are two or its words name one. */
  function shots(files, text) {
    if (!files.length) return null;
    const nums = files.length > 1 || refs(text, files.length).length > 0, all = files.map((f, i) => [f, nums ? i + 1 : 0]);
    const doc = ([f, n]) => { const e = docEl({ ...f, name: n ? f.name.replace(new RegExp('^' + n + ' '), '') : f.name }); if (n) e.append(h('b', { class: 'cf-n' }, String(n))); return e; };
    const pic = all.filter(([f]) => f.img), other = all.filter(([f]) => !f.img);
    return h('div', { class: 'cf-shots' + (pic.length > 1 ? ' many' : '') }, ...pic.map(([f, n]) => shot(f, n)), ...other.map(doc));
  }
  /* A line of your words, its numbers as squares that open their picture. */
  const line = (text, files) => split(text, files.length, d => { const f = files[d - 1]; return f.img ? h('button', { class: 'cf-ref', type: 'button', 'data-file': f.file, title: 'Picture ' + d + ': see it large', 'aria-label': 'Picture ' + d }, String(d)) : h('b', { class: 'cf-ref', title: f.name }, String(d)); }, Markdown.links);
  /* Claude's words, its pictures on this PC drawn where it put them: by is how each is written there -> its copy. */
  function claudes(text, by, md) {
    const at = [], frag = md(String(text).replace(/!\[([^\]]*)\]\(([^)\n]*)\)/g, (w, alt, u) => (by[u] ? '\uE000' + (at.push([by[u], alt, w]) - 1) + '\uE001' : w)));
    if (!at.length) return frag;
    const walk = document.createTreeWalker(frag, NodeFilter.SHOW_TEXT), found = [];
    while (walk.nextNode()) if (walk.currentNode.data.includes('\uE000')) found.push(walk.currentNode);
    for (const t of found) {
      const code = !!t.parentElement && !!t.parentElement.closest('code, pre');
      t.replaceWith(...t.data.split(/\uE000(\d+)\uE001/).map((w, i) => { if (!(i % 2)) return w; const [file, alt, was] = at[+w]; return code ? was : shot({ file }, 0, alt); }).filter(w => w !== ''));
    }
    return frag;
  }

  /* ---------- one, large, over everything ---------- */
  let pop = null, back = null;
  /* about: whose they are and when each was, for the pictures of an attack's task (the panel's wall): { title, say(i) } */
  function view(files, i, about = null) {
    close();
    const im = h('img', { alt: '', onclick: e => e.stopPropagation() }), nEl = h('span', { class: 'cf-v-n' }), sEl = h('span', { class: 'cf-v-s' }), many = files.length > 1;
    const show = async () => {
      const at = i, x = ready(files[i]) || await look(files[i]);
      if (!pop || at !== i) return;
      nEl.textContent = [about ? about.say(i) : '', many ? (i + 1) + ' of ' + files.length : ''].filter(Boolean).join(', ');
      sEl.textContent = x ? '' : 'This picture is no longer kept';
      im.hidden = !x;
      if (!x) return;
      const k = Math.min((innerWidth - (many ? 220 : 60)) / x.w, (innerHeight - 130) / x.h), s = k >= 2 ? 2 : Math.min(k, 1);
      sEl.textContent = x.w + ' by ' + x.h + (s === 2 ? ', at twice its size' : s < 1 ? ', at ' + Math.max(1, Math.round(s * 100)) + '% of its size' : '');
      im.src = x.url; im.style.width = Math.round(x.w * s) + 'px'; im.style.imageRendering = s === 2 ? 'pixelated' : '';
    };
    const go = d => { i = (i + d + files.length) % files.length; show(); };
    const arrow = (d, icon, name) => (many ? h('button', { class: 'icon-btn cf-v-go', type: 'button', 'aria-label': name, title: name, html: iconSvg(icon, 18), onclick: e => { e.stopPropagation(); go(d); } }) : null);
    back = placeOf();
    pop = h('div', { class: 'cf-view', role: 'dialog', 'aria-modal': 'true', 'aria-label': about ? 'The pictures of ' + about.title : 'The picture, large', tabindex: '-1', onclick: close },
      h('div', { class: 'cf-v-top' }, about ? h('b', { class: 'cf-v-t', dir: 'auto' }, about.title) : null, nEl, sEl, h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'Close', title: 'Close (Esc)', html: iconSvg('close', 16) })),
      h('div', { class: 'cf-v-mid' }, arrow(-1, 'pgPrev', 'The one before'), im, arrow(1, 'pgNext', 'The next one')));
    pop._go = many ? go : null;
    trapTab(pop);
    document.body.append(pop);
    show();
    pop.focus({ preventScroll: true });
  }
  function close() {
    if (!pop) return false;
    pop.remove(); pop = null;
    const b = back; back = null;
    if (b && b.el.isConnected) b.el.focus({ preventScroll: true }); else focusBack(b);
    return true;
  }
  document.addEventListener('keydown', e => {                // before anything under it hears them
    if (!pop) return;
    const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (e.key === 'Escape') close(); else if (d && pop._go) pop._go(d); else { if (e.key !== 'Tab' && e.key !== 'Enter' && e.key !== ' ' && !e.ctrlKey && !e.metaKey) e.stopPropagation(); return; }
    e.preventDefault(); e.stopPropagation();
  }, true);
  /* A click on a picture in the messages, or on its number: large, among all those of the conversation in view. */
  function clicked(e) {
    const b = e.target.closest('button[data-file]');
    if (!b) return false;
    const flow = b.closest('.ch-in') || b.parentElement, all = [...flow.querySelectorAll('.cf-shot')], row = b.closest('.ch-b');
    const on = b.classList.contains('cf-shot') ? b : row && [...row.querySelectorAll('.cf-shot')].find(x => x.dataset.file === b.dataset.file), i = all.indexOf(on);
    view(i < 0 ? [b.dataset.file] : all.map(x => x.dataset.file), Math.max(0, i));
    return true;
  }

  /* ---------- pasting and dropping ---------- */
  /* What a paste holds for a box: words win when it has both, as cells copied from a sheet do. */
  function pasted(e) {
    const c = e.clipboardData, f = c ? [...c.files] : [];
    return f.length && !c.getData('text/plain').trim() ? f : [];
  }
  /* on: the panel; into(): the key of its box, or '' while it takes none; who: who gets it; over: where the line shows. */
  function dropOn(on, into, who, over) {
    let line = null;
    const show = yes => { if (yes && !line) over.append(line = h('div', { class: 'cf-drop' }, h('span', null, 'Drop it to send it to ' + who()))); else if (!yes && line) { line.remove(); line = null; } };
    on.addEventListener('dragover', e => { if (!hasFiles(e.dataTransfer) || !into()) return; e.preventDefault(); e.dataTransfer.dropEffect = 'copy'; show(true); });
    on.addEventListener('dragleave', e => { if (!on.contains(e.relatedTarget)) show(false); });
    on.addEventListener('drop', e => { if (!hasFiles(e.dataTransfer)) return; show(false); const key = into(); if (!key) return; e.preventDefault(); add(key, [...e.dataTransfer.files]); });
  }
  /* A file let go just beside the panel, or beside a description's box, would open in the city's place: there it does nothing. */
  document.addEventListener('dragover', e => { if (!e.defaultPrevented && hasFiles(e.dataTransfer) && document.querySelector('.ch, .pv-desc')) { e.preventDefault(); e.dataTransfer.dropEffect = 'none'; } });

  return { look, fit, hold, hasFiles, over: o => { words = o; }, add, count, strip, hint, saving, claim, giveBack, move, wire, refAt, inked, refs, keep, held, readList, readPics, say, shots, line, claudes, clicked, view, close, isOpen: () => !!pop, pasted, dropOn,
    _test: { box: key => of(key).map(x => ({ file: x.file, name: x.name, img: x.img, size: x.size, w: x.w, h: x.h, waits: !!x.wait })), keys: () => [...box.keys()], clear: () => { box.clear(); kept.clear(); pics.clear(); }, kept: () => Object.fromEntries(kept) } };
})();
