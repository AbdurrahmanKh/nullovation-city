/* Pictures in a task's description and in a note's text (his task "Paste a picture into a task's description": "a screenshot
   of a bug or a mock, right where I describe it, and Claude gets it when I send the task", and "I don't want too much data
   uploaded to the repo").
   - A picture is a file in the Claude folder on this PC, pictures/<name>. The text holds only its name, as a Markdown
     picture, ![picture](pictures/p-....png), about 45 letters. So sync, the data file and the backups carry the text as
     before, and no picture ever goes up: git never forgets one, even once its task is gone.
   - Everything sent to Claude goes from this PC, so Claude opens the file itself: a copy names it by its full path
     (forClaude), and what Claude sends back is put as the city keeps it (fromClaude).
   - Where the folder is not, on the phone or another computer, a line stands in its place (away).
   Nothing is ever taken out of the folder here: the same picture may stand in a second text, in an undo or in a backup.
   Reading one, making it fit and showing it large are the leader's conversation's own (76-chatfiles.js). */
const Pictures = (() => {
  const DIR = 'pictures/', NAME = /^pictures\/p-[a-z0-9]{6,24}\.(?:png|jpg|webp|gif)$/;
  const MARK = /!\[([^\]\n]*)\]\((pictures\/[^()\s]+)\)/g;
  const is = src => NAME.test(src || '');
  const mark = x => '![' + x.alt + '](' + x.src + ')';

  /* ---------- taken in ---------- */
  /* Why none can be taken here, in words, or '' where it can. */
  function why() {
    if (ClaudeWork.folder()) return '';
    const s = ClaudeWork.state();
    return touchScreen() || s === 'unsupported' ? 'Pictures are kept on your PC: add them there.'
      : s === 'paused' ? 'Pictures are kept in the Claude folder: allow it first, under the logo.' : 'Pictures are kept in the Claude folder on this PC: connect it first.';
  }
  /* Files read, made fit and saved: { got: [{ src, alt }], no: what stays out and why }. */
  async function take(files) {
    const got = [], no = [];
    for (const f of files) {
      const pasted = /^image\.\w+$/i.test(f.name || ''), name = pasted ? 'The picture' : f.name || 'The file';
      if (!/^image\//.test(f.type)) { no.push(name + ' is not a picture.'); continue; }
      const x = f.size ? await ChatFiles.fit(f) : { img: false };
      if (!x.img) { no.push(name + (x.m ? ' is over 10 MB.' : ' could not be read.')); continue; }
      const src = DIR + uid('p').replace('_', '-') + '.' + x.end;
      try { await ClaudeWork.write(src, x.blob); } catch (e) { no.push(name + ' could not be saved in the Claude folder.'); continue; }
      ChatFiles.hold(src, x.m);
      got.push({ src, alt: pasted ? 'picture' : (f.name.replace(/\.\w+$/, '').replace(/[\x00-\x1f"<>|[\]()\s]+/g, ' ').trim().slice(0, 80) || 'picture') });
    }
    return { got, no };
  }

  /* ---------- drawn in a text ---------- */
  const away = () => (!ClaudeWork.folder() && (touchScreen() || ['unsupported', 'off'].includes(ClaudeWork.state())) ? 'A picture, kept on your PC'
    : ClaudeWork.state() === 'paused' ? 'A picture, once the Claude folder is allowed' : 'A picture that is not on this PC');
  /* One where it stands: at its own size up to a limit, large on a click. edit: in the editor, where a click picks it. */
  function el(src, alt = '', { edit = false } = {}) {
    const box = h('span', { class: 'md-pic', 'data-pic': src }), im = h('img', { alt: alt || 'A picture', draggable: 'false' });
    const shot = edit ? h('span', { class: 'cf-shot' }, im)
      : h('button', { class: 'cf-shot', type: 'button', 'data-file': src, title: 'See it large', 'aria-label': (alt && alt !== 'picture' ? alt : 'The picture') + ', see it large', onclick: () => large(box, src) }, im);
    const show = p => {
      if (p) { im.style.setProperty('--w', p.w); im.style.setProperty('--h', p.h); im.src = p.url; }
      box.replaceChildren(p ? shot : h('span', { class: 'md-pic-off' }, away()));
    };
    box._find = () => { const x = ChatFiles.look(src); if (x instanceof Promise) x.then(show); else show(x); };
    const now = ChatFiles.look(src);
    if (now && !(now instanceof Promise)) show(now); else ClaudeWork.firstWord.then(box._find);      // the folder may still be opening, after a reload
    return box;
  }
  /* The folder is there now: the ones that waited for it look again. */
  const again = () => { for (const x of document.querySelectorAll('.md-pic-off')) x.parentElement._find(); };
  function large(box, src) {
    const all = [...(box.closest('.md') || box).querySelectorAll('.cf-shot[data-file]')].map(x => x.dataset.file);
    ChatFiles.view(all, Math.max(0, all.indexOf(src)));
  }

  /* ---------- to Claude, and back ---------- */
  /* A text as Claude gets it: each picture by its full path, which the city knows from the T3 watcher, else by its name in
     the Claude folder. chat: where Claude can open no file of this PC. */
  function forClaude(text, { chat = false } = {}) {
    const root = chat ? '' : Cafe.root(), sep = root.includes('\\') ? '\\' : '/';
    return String(text || '').replace(MARK, (w, alt, src) => (!is(src) ? w : chat ? '(a picture, kept on my PC)' : root ? '![' + alt + '](<' + root + sep + src.replace('/', sep) + '>)' : w));
  }
  /* The line a copy ends its words with when they hold any. */
  function line(text, { chat = false } = {}) {
    if (chat || !has(text)) return [];
    return ['', 'Its pictures are files on this PC, each named where it stands' + (Cafe.root() ? '' : ', in the Claude folder, which ~/.claude/nullovation-city.json names') + ': open every one before you start.'];
  }
  const names = text => [...String(text || '').matchAll(MARK)].map(m => m[2]).filter(is);
  const has = text => names(text).length > 0;
  /* Their full paths, for Cowork, which takes files beside the words. */
  const paths = text => { const root = Cafe.root(), sep = root.includes('\\') ? '\\' : '/'; return root ? [...new Set(names(text))].map(n => root + sep + n.replace('/', sep)) : []; };
  /* What Claude sends back, its full paths as the city keeps them. */
  const fromClaude = text => String(text || '').replace(/!\[([^\]\n]*)\]\((?:<([^<>\n]+)>|([^()\n]+))\)/g, (w, alt, a, b) => {
    const m = (a || b).trim().match(/[\\/](pictures)[\\/]([^\\/]+)$/), src = m ? DIR + m[2] : '';
    return is(src) ? mark({ alt, src }) : w;
  });
  /* The words alone, for a line that shows only some of them. */
  const without = text => String(text || '').replace(MARK, (w, alt, src) => (is(src) ? '' : w));

  return { is, mark, why, take, el, again, forClaude, line, paths, fromClaude, without, has };
})();
