/* Leaders in the city (0.1.51): the side bar's Leaders section, the leader panel that adds or edits one (its portrait,
   name, role, signature color and the buildings it leads), the picker beside the project view, the leader card under
   the building's picture, the line in the status card, and the face in the shortcut wheel's middle. A leader without a
   portrait shows a silhouette on its signature color, as the October design said. Portraits are read from the art
   store once and kept here by leader. Every portrait is framed by its figure (0.1.52), so one drawn small on a big
   see-through canvas fills its frame like the rest; the file itself is never changed. */
const Leaders = (() => {
  const urls = new Map();                                    // a leader's id: its portrait's data address
  const frames = new Map();                                  // a portrait's data address: how to frame it
  const PORTRAIT_MAX = 1024, PORTRAIT_BYTES = 3 * 1024 * 1024;

  /* ---------- a face: the portrait shrunk smooth into a frame of its signature color, or a silhouette ---------- */
  const SIL = ['................', '................', '......####......', '.....######.....', '....########....', '....########....',
    '....########....', '.....######.....', '......####......', '.......##.......', '...##########...', '..############..',
    '.##############.', '.##############.', '################', '################'];
  function silhouette(color) {
    let rects = '';
    SIL.forEach((row, y) => { for (let x = 0; x < 16;) { if (row[x] !== '#') { x++; continue; } let e = x; while (row[e] === '#') e++; rects += `<rect x="${x}" y="${y}" width="${e - x}" height="1"/>`; x = e; } });
    return `<svg viewBox="0 0 16 16" fill="${shadeHex(color, -0.42)}" aria-hidden="true">${rects}</svg>`;
  }
  function face(l, size = 48, { round = false, url } = {}) {
    const el = h('span', { class: 'ld-face' + (round ? ' round' : ''), 'aria-hidden': 'true' });
    el.style.setProperty('--face', size + 'px');
    el.style.setProperty('--ld', l.color);
    el.style.setProperty('--ld-ring', shadeHex(l.color, -0.45));
    const src = url !== undefined ? url : (l.portrait ? urls.get(l.id) : null);
    if (src) el.append(placed(h('img', { class: 'face-pic', alt: '', src, draggable: 'false' }), frames.get(src), size));
    else el.innerHTML = silhouette(l.color);
    return breathe(el, l.id);
  }
  /* Alive (0.1.62, Leader UX E1): wherever a leader's face shows, it rises a pixel and back every few seconds, each
     leader on its own slow rhythm. The rhythm and its place in it come from the leader and the page's clock, so its
     faces breathe together, and a face drawn again carries on where it was. Motion on Still holds it (m-still). */
  const breathMs = k => 3400 + (k % 2001);                  // 3.4 to 5.4 seconds a breath
  function breathe(el, key) {
    const k = hashStr('breath:' + key);
    el.classList.add('breathes');
    el.dataset.breath = String(k);
    el.style.setProperty('--breath', breathMs(k) + 'ms');
    inStep(el);
    return el;
  }
  function inStep(el) {
    const k = Number(el.dataset.breath), dur = breathMs(k);
    el.style.setProperty('--breath-at', -Math.round((performance.now() + Math.floor(k / 2048) % dur) % dur) + 'ms');
  }
  /* A face drawn while hidden starts breathing only once it shows, and one that stops talking starts again: each
     time, it falls back in step with the leader's other faces. */
  document.addEventListener('animationstart', e => {
    const el = e.animationName === 'face-breathe' && e.target.parentElement;
    if (el && el.dataset.breath) inStep(el);
  }, true);
  /* The figure's frame: a square round the portrait's drawn pixels, its foot on the frame's foot and the head a
     little under its top, as Gus and Proxima fill theirs. A picture with no see-through pixels is cropped square,
     from the top when it is tall. Read from the first frame, so an animated GIF keeps playing. */
  const HEAD_ROOM = 0.97;                                    // the figure's height, of the frame's
  function frameOf(img) {
    const w = img.naturalWidth, hh = img.naturalHeight;
    const c = document.createElement('canvas'); c.width = w; c.height = hh;
    const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, w, hh).data;
    let x0 = w, y0 = hh, x1 = -1, y1 = -1;
    for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] >= 8) {
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
    }
    if (x1 < 0 || (x0 === 0 && y0 === 0 && x1 === w - 1 && y1 === hh - 1)) {
      const s = Math.min(w, hh);
      return { x: (w - s) / 2, y: hh > w ? 0 : (hh - s) / 2, s, w, h: hh };
    }
    const bw = x1 - x0 + 1, bh = y1 - y0 + 1, s = Math.max(bw, bh / HEAD_ROOM);
    return { x: x0 + bw / 2 - s / 2, y: y1 + 1 - s, s, w, h: hh };
  }
  async function measure(url) {
    if (!url || frames.has(url)) return frames.get(url) || null;
    try { const f = frameOf(await loadImage(url)); frames.set(url, f); return f; } catch (e) { return null; }
  }
  /* The picture sized and moved so its frame fills the face; shrunk smooth, and grown in whole pixels. */
  function placed(img, f, size) {
    if (!f) return img;
    const k = size / f.s;
    img.classList.add('framed');
    if (k > 1) img.classList.add('up');
    Object.assign(img.style, { width: f.w * k + 'px', height: f.h * k + 'px', left: -f.x * k + 'px', top: -f.y * k + 'px' });
    return img;
  }
  const noFace = size => { const el = h('span', { class: 'ld-face ld-none', 'aria-hidden': 'true' }); el.style.setProperty('--face', size + 'px'); return el; };

  /* ---------- portraits ---------- */
  async function loadAll() {
    for (const l of DB.leaders) if (l.portrait && !urls.has(l.id)) { const u = await Store.getArt(portraitKey(l.id)); if (u) urls.set(l.id, u); }
    for (const u of urls.values()) await measure(u);
    refreshAll();
  }
  async function readPortrait(f) {
    if (!/^image\/(png|gif|jpeg|webp)$/.test(f.type) && !/\.(png|gif|jpe?g|webp)$/i.test(f.name)) throw new Error('A portrait takes a PNG, GIF, JPEG or WebP.');
    if (f.size > PORTRAIT_BYTES) throw new Error('This image is over 3 MB. A portrait needs far less: 256 by 256 px is plenty.');
    const url = await readAsDataURL(f);
    let img;
    try { img = await loadImage(url); } catch (e) { throw new Error('That image could not be read. Export it again and retry.'); }
    if (img.naturalWidth > PORTRAIT_MAX || img.naturalHeight > PORTRAIT_MAX)
      throw new Error('This image is ' + img.naturalWidth + ' by ' + img.naturalHeight + ' px. A portrait is at most 1024 px; 256 by 256 is plenty.');
    return url;
  }
  async function putPortrait(l, url) {
    const kept = await Store.putArt(portraitKey(l.id), url);
    await measure(url);
    urls.set(l.id, url); l.portrait = true;
    return kept;
  }

  /* ---------- the Leaders panel (0.1.61, Leader UX C1 and L3): a Leaders button beside All tasks at the side bar's foot
     turns the side bar into every leader, as Reports and Settings do; New leader at its top. The side bar is level 0, and
     since 0.1.64 (SideBar Cleanup) a click on a leader opens its editor at level 1, a panel docked on the left of the
     map like the project view, with room for all a leader will hold; its face stays marked in the list. It opens over
     the project view or All tasks, and they are back as they were once it closes. ---------- */
  let editing = null;                                        // the leader the editor shows, while it shows
  let voiceOpen = false, hushVoice = null;                   // its voice section, open or not this visit (F3); its Hear it, to stop
  let talksOpen = false;                                     // its How it talks, open or not this visit, as Leads
  let leadsOpen = false;                                     // its Leads, open or not this visit, as Voice (Leaders View, E1)
  let voiceHooks = null;                                     // the open editor's voice: ask before a change not saved goes
  /* Leaving the editor with a voice not saved asks first (Leader Voice UX, Round 3, part 7): Done, Esc, its close
     button, the side bar's back arrow, another leader and New leader. */
  const leave = then => { if (editing && voiceHooks && voiceHooks.guard && voiceHooks.guard(then)) return; then(); };
  const isOpen = () => !!$('#leadersPanel') && !$('#leadersPanel').hidden;
  /* ---------- the City Council's three, seated once in every city (0.2.15): Gus, Proxima and Quill, leaders like the
     others, after the ones already there (Round 1, P1), each with its position, its own portrait in the art store and
     its own voice. A leader named Quill is him and takes his position (A2). Seated, a city never seats them again, so
     one deleted does not come back (D1a). Resolves whether it seated any. ---------- */
  function seat() {
    if (!DB.city) return false;
    if (DB.city.council) return seatSecretary();
    DB.city.council = DB.city.secretary = true;
    const added = [];
    for (const [k, s] of Object.entries(SHIPS)) {
      let l = DB.leaders.find(x => x.ships === k) || (k === 'quill' ? DB.leaders.find(x => !x.ships && leaderName(x).toLowerCase() === 'quill') : null);
      if (l) { if (!l.ships) l.ships = k; }
      else {
        l = blankLeader({ id: getLeader(k) ? uid('ld') : k, name: s.name, role: s.role, color: s.color, portrait: !!PORTRAITS[k], ships: k });
        DB.leaders.push(l);
        added.push(l);
      }
      for (const pos of s.positions) if (!holderOf(pos)) setHolder(pos, l.id);
    }
    for (const l of added) if (l.portrait) urls.set(l.id, PORTRAITS[l.ships]);
    (async () => {
      for (const l of added) if (l.portrait) { await Store.putArt(portraitKey(l.id), PORTRAITS[l.ships]); await measure(PORTRAITS[l.ships]); }
      if (added.length) refreshSoon();
    })();
    return true;
  }
  /* The secretary's desk came later (The Secretary, Brainstorm 1: "I think no need for a new character proxima is the
     seceratry for now"): a city seated before it gives it to Proxima once, where no one holds it. */
  function seatSecretary() {
    if (DB.city.secretary) return false;
    DB.city.secretary = true;
    const l = DB.leaders.find(x => x.ships === 'proxima');
    if (l && !holderOf('secretary')) setHolder('secretary', l.id);
    return true;
  }
  /* A position changed hands: everyone who says one hears of it. */
  function councilChanged() {
    persistNow();
    refreshAll();
  }

  function init() {
    $('#ldPlus').innerHTML = iconSvg('plus', 12); $('#ldPlus').style.display = 'inline-flex';
    $('#sbLeaderIcon').innerHTML = iconSvg('leader', 16); $('#sbLeaderIcon').style.display = 'inline-flex';
    $('#ldBack').innerHTML = iconSvg('back', 18);
    $('#ldClose').innerHTML = iconSvg('close', 18);
    $('#btnNewLeader').addEventListener('click', () => leave(() => create()));
    $('#btnOpenLeaders').addEventListener('click', () => { open(); showList(); });
    $('#ldBack').addEventListener('click', () => leave(() => close()));
    $('#ldClose').addEventListener('click', () => { if (editing) leave(() => showList(editing.id)); });
    const esc = e => { if (e.key === 'Escape' && escape()) { e.preventDefault(); e.stopPropagation(); } };
    $('#leadersPanel').addEventListener('keydown', esc);
    $('#ldView').addEventListener('keydown', esc);
    renderSection();
  }
  function open() {
    if (typeof Settings !== 'undefined') Settings.close(false);  // the three share the side bar; All tasks is on the map (0.1.64)
    if (typeof Reports !== 'undefined') Reports.close(false);
    Menu.toggleDrawer(true);
    $('#sbLists').hidden = true; $('#leadersPanel').hidden = false;
    $('#menu').classList.add('in-leaders');
    $('#menu').scrollTop = 0;
  }
  function close(refocus = true) {
    if (!isOpen()) return false;
    closeEditor();                                           // its editor goes with it
    $('#leadersPanel').hidden = true;
    $('#menu').classList.remove('in-leaders');
    Menu.listsBack();
    if (refocus) $('#btnOpenLeaders').focus({ preventScroll: true });
    return true;
  }
  /* Esc: the editor goes back to the list, asking first about a voice not saved; the list closes. Esc while it asks
     keeps the editor as it was. */
  function escape() {
    if (editing) {
      if (voiceHooks && voiceHooks.dismiss()) return true;
      leave(() => { if (editing) showList(editing.id); });
      return true;
    }
    if (!isOpen()) return false;
    return close();
  }
  /* The editor closes, back to whatever it covered on the map. */
  function closeEditor() {
    if (!editing) return false;
    const hooks = voiceHooks; voiceHooks = null;
    editing = null; drawMark = null;
    if (hushVoice) { hushVoice(); hushVoice = null; }       // its voice stops with it
    $('#ldView').hidden = true; $('#ldEdit').replaceChildren();
    renderSection();
    if (hooks && hooks.lost) hooks.lost();                   // closed from outside with a voice not saved
    return true;
  }
  /* The list, with the editor closed and the focus on the leader just edited when there is one, else on the panel. */
  function showList(focusId = null) {
    closeEditor();
    if (fromPick) { fromPick = false; close(false); const f = $('#pvLeaderFace, #chPick'); if (f) f.focus({ preventScroll: true }); return; }
    /* on a narrow window the drawer comes back on the list, as the editor covered the map (UX inspection, F10.2) */
    if (!isOpen()) open(); else if (narrowScreen()) Menu.toggleDrawer(true);
    renderSection();
    const t = focusId && $(`.ld-tile[data-id="${focusId}"]`, $('#ldList'));
    (t || $('#leadersPanel')).focus({ preventScroll: true });
  }
  /* Every leader, a grid of faces three across, each with its name under it, as Start from a leader's voice shows them;
     its role, the positions it holds (0.2.15, Gus and Proxima as Leaders, Round 2, K1, 5) and the buildings it leads in
     its tooltip (Leaders View, Round 1, S1). Until 0.2.7 a row each: the face, the name in its color, the role and the
     buildings, which took about 1,340 px for 18 leaders. */
  const tipOf = l => {
    const ps = leaderProjects(l).map(p => p.name).sort((x, y) => x.localeCompare(y)), holds = holdsLine(l);
    return leaderName(l) + (l.role ? ', ' + l.role : '') + '. ' + (holds ? holds + ' ' : '') + (ps.length ? 'Leads ' + ps.join(', ') : 'Leads no building yet') + '.';
  };
  const tile = (l, size, attrs) => {
    const b = h('button', Object.assign({ class: 'ld-tile', type: 'button', 'data-id': l ? l.id : '' }, attrs),
      l ? face(l, size) : noFace(size), h('span', { class: 'ld-tile-name', dir: 'auto' }, l ? leaderName(l) : 'No leader'));
    if (l) b.style.setProperty('--ld', l.color);
    return b;
  };
  function renderSection() {
    const list = $('#ldList');
    if (!list) return;
    renderCouncilRow();
    const a = document.activeElement, keep = a && list.contains(a) && a.dataset ? a.dataset.id : null;
    list.replaceChildren(...DB.leaders.map(l => h('li', null, tile(l, 64, { 'aria-current': editing && editing.id === l.id ? 'true' : null, title: tipOf(l),
      onclick: () => leave(() => edit(l.id)) }))));
    if (!DB.leaders.length) list.append(h('li', { class: 'ld-empty' }, 'No leaders yet. Add one with a portrait, then give it a building.'));
    if (keep) { const r = $(`.ld-tile[data-id="${keep}"]`, list); if (r) r.focus({ preventScroll: true }); }
  }
  /* ---------- the City Council (Round 3, K1, as drawn): one row at the top of the Leaders panel, over the grid, with the
     faces of the leaders who hold positions; a click opens the council, a popup over the city with the positions side by
     side, each its name, its leader's face and name, and what it says, or No one and what goes unsaid. A click on a
     position opens the leaders' grid under them, No one first, its leader marked; a click picks. (Round 2, K1, his note:
     "one row: The City Council, when you click it, it will show all positions in a new popup", "positions are
     horizontal in that popup".) ---------- */
  function renderCouncilRow() {
    const wrap = $('#ldCouncilWrap');
    if (!wrap) return;
    const had = document.activeElement && document.activeElement.id === 'ldCouncil';
    const seated = [...new Set(POSITION_IDS.map(holderOf).filter(Boolean))];
    const names = POSITIONS.map(x => { const l = holderOf(x.id); return x.name + ': ' + (l ? leaderName(l) : 'no one'); }).join('. ');
    wrap.replaceChildren(h('button', { id: 'ldCouncil', class: 'cc-row', type: 'button', 'aria-haspopup': 'dialog', title: 'The City Council. ' + names + '.', onclick: () => openCouncil() },
      h('span', { class: 'cc-row-text' }, h('b', null, 'The City Council'), h('small', null, 'Who holds each position')),
      h('span', { class: 'cc-faces', 'aria-hidden': 'true' }, ...seated.map(l => face(l, 28)))));
    if (had) $('#ldCouncil').focus({ preventScroll: true });
  }
  let councilPick = null;                                    // the position whose grid is open in the council
  function openCouncil() {
    councilPick = null;
    Panel.open('The City Council', h('div', { id: 'ccBody', class: 'cc-body' }), 'cc-panel');
    drawCouncil();
    const first = $('.cc-seat', $('#ccBody')); if (first) first.focus();
  }
  function drawCouncil(focus = null) {
    const body = $('#ccBody');
    if (!body) return;
    const seats = POSITIONS.map(x => {
      const l = holderOf(x.id), on = councilPick === x.id;
      const b = h('button', { class: 'cc-seat' + (on ? ' open' : '') + (l ? '' : ' empty'), type: 'button', 'data-pos': x.id, 'aria-expanded': String(on), 'aria-controls': on ? 'ccPick' : null,
        title: (l ? leaderName(l) + ' holds ' + positionWords(x.id) : 'No one holds ' + positionWords(x.id)) + '. Give it to another leader.',
        onclick: () => { councilPick = on ? null : x.id; drawCouncil(x.id); } },
        h('b', { class: 'cc-pos' }, x.name), l ? face(l, 64) : noFace(64),
        h('span', { class: 'cc-name' + (l ? '' : ' none'), dir: 'auto' }, l ? leaderName(l) : 'No one'),
        h('small', { class: 'cc-what' }, l ? x.what : x.empty));
      if (l) b.style.setProperty('--ld', l.color);
      return h('li', null, b);
    });
    const kids = [h('ul', { class: 'cc-seats', 'aria-label': 'Positions' }, ...seats)];
    if (councilPick) {
      const pos = councilPick, cur = holderOf(pos);
      const pickOne = l => {
        const on = l ? cur === l : !cur;
        return tile(l, 48, { class: 'ld-tile cc-opt' + (on ? ' on' : ''), 'aria-pressed': String(on), 'data-id': l ? l.id : '',
          title: l ? leaderName(l) + (l.role ? ', ' + l.role : '') + '. ' + (holdsLine(l) || 'Holds no position yet.') : 'No one: ' + positionOf(pos).empty.replace('No one holds it: ', ''),
          onclick: () => {
            if (!on) {
              setHolder(pos, l ? l.id : '');
              councilChanged();
              toast(l ? leaderName(l) + ' holds ' + positionWords(pos) + ' now.' : 'No one holds ' + positionWords(pos) + ' now.');
            }
            councilPick = null; drawCouncil(pos);
          } });
      };
      const none = pickOne(null);
      $('.ld-tile-name', none).textContent = 'No one';
      kids.push(h('div', { id: 'ccPick', class: 'cc-pick' }, h('p', null, 'Who holds ' + positionWords(pos) + '?'),
        h('div', { class: 'ld-grid', role: 'group', 'aria-label': 'Leaders' }, none, ...DB.leaders.map(pickOne))));
    }
    const a = document.activeElement, was = !focus && a && body.contains(a) ? (a.dataset.pos ? '.cc-seat[data-pos="' + a.dataset.pos + '"]' : '.cc-opt[data-id="' + (a.dataset.id || '') + '"]') : null;
    body.replaceChildren(...kids);
    const back = focus ? $(`.cc-seat[data-pos="${focus}"]`, body) : was ? $(was, body) : null;   // drawn again, the focus stays put
    if (back) back.focus({ preventScroll: true });
  }
  let drawMark = null;                                       // the open editor's Stamp, shown while its leader holds Reviews
  const refreshSoon = debounce(() => refreshAll(), 120);
  function refreshAll() {
    renderSection();
    drawCouncil();                                           // the council, while it is open
    if (drawMark) drawMark();
    if (typeof Gus !== 'undefined') Gus.render();            // the garbage's and the reports' bubbles wear their leaders (0.2.15)
    if (typeof Proxima !== 'undefined') Proxima.refresh();
    if (typeof News !== 'undefined') { News.renderSection(); News.redraw(); }   // the faces in News and its bubble, once portraits load (0.1.60)
    Bubble.refresh();
    if (typeof FullView !== 'undefined') FullView.render();
    Chat.refresh();                                          // and the secretary's panel and her button
  }

  /* ---------- the leader panel: add one, or edit one (changes apply at once) ---------- */
  /* fromPick: opened from Pick a leader, which closes for it; the editor closing then brings the side bar back to the
     lists, as it was, rather than the Leaders grid, which showed the same faces as the picker (UX inspection, F10.3) */
  let fromPick = false;
  function create({ assign = null, onAdded = null, fromPick: fp = false } = {}) { fromPick = fp; form(blankLeader(), { isNew: true, assign, onAdded }); }
  function edit(id, { fromPick: fp = false } = {}) { const l = getLeader(id); fromPick = fp; if (l) form(l, { isNew: false }); }
  function form(l, { isNew, assign = null, onAdded = null }) {
    if (hushVoice) { hushVoice(); hushVoice = null; }       // another leader's Hear it stops
    if (voiceHooks && voiceHooks.lost) voiceHooks.lost();   // another leader's voice not saved, offered in a toast
    voiceHooks = null;
    let draftUrl = null;                                      // a new leader's portrait, kept until Add
    const picked = new Set(assign ? [assign.id] : []);        // a new leader's buildings, until Add
    const live = !isNew;
    const save = () => { if (live) { persistSoon(); refreshSoon(); } };

    const faceBox = h('div', { class: 'ld-big' });
    const drawFace = () => faceBox.replaceChildren(face(l, 128, isNew ? { url: draftUrl } : {}));
    const has = () => (isNew ? !!draftUrl : l.portrait && urls.has(l.id));
    const err = h('p', { class: 'plan-err ld-err', role: 'alert', hidden: true });
    const file = h('input', { type: 'file', accept: 'image/png,image/gif,image/jpeg,image/webp,.png,.gif,.jpg,.jpeg,.webp', hidden: true,
      onchange: async e => {
        const f = e.target.files[0]; e.target.value = ''; if (!f) return;
        let url;
        try { url = await readPortrait(f); } catch (x) { err.textContent = x.message; err.hidden = false; return; }
        err.hidden = true;
        await measure(url);
        if (isNew) draftUrl = url;
        else { const kept = await putPortrait(l, url); save(); if (!kept) toast('Portrait added for this session only: this browser is not saving it. Export a backup to keep it.', 'error'); }
        drawFace(); drawPortrait();
      } });
    /* The face is the button (Leaders View, Round 1, P1): a click uploads the portrait, or replaces it, a pencil on its
       corner saying so (a plus with none yet). Remove is a small x on the other corner, shown while the face is pointed
       at or has the focus, and always on a touch screen. What a portrait can be is the face's tooltip (Round 2, N1).
       Until 0.2.7, Upload portrait, then Replace portrait and Remove, under the face, over that line. */
    const badge = h('span', { class: 'ld-face-pen', 'aria-hidden': 'true' });
    const faceBtn = h('button', { id: 'ldFaceBtn', class: 'ld-facebtn', type: 'button', onclick: () => file.click() }, faceBox, badge);
    /* Gus's, Proxima's and Quill's own portrait comes back on Remove (Gus and Proxima as Leaders, Round 1, E1) */
    const own = !isNew && l.ships && PORTRAITS[l.ships];
    const rmBtn = h('button', { id: 'ldFaceRemove', class: 'ld-face-rm', type: 'button', 'aria-label': 'Remove portrait', title: own ? 'Remove portrait: back to ' + (SHIPS[l.ships].name.split(' ')[0]) + '\'s own' : 'Remove portrait',
      onclick: async () => {
        if (isNew) draftUrl = null;
        else if (own) { await putPortrait(l, own); save(); }
        else { await Store.deleteArt(portraitKey(l.id)); urls.delete(l.id); l.portrait = false; save(); }
        drawFace(); drawPortrait(); faceBtn.focus({ preventScroll: true });
      } }, iconEl('close', 12));
    function drawPortrait() {
      const what = has() ? 'Replace portrait' : 'Upload portrait';
      faceBtn.setAttribute('aria-label', what);
      faceBtn.title = what + '. A PNG, GIF, JPEG or WebP, up to 1024 px. 256 by 256 pixel art on a see-through background fits best.';
      badge.replaceChildren(iconEl(has() ? 'pencil' : 'plus', 14));
      rmBtn.hidden = !has() || (!!own && urls.get(l.id) === own);
    }

    const name = h('input', { id: 'ldName', class: 'field', type: 'text', dir: 'auto', maxlength: String(LEADER_MAX.name), value: l.name, placeholder: 'Name', autocomplete: 'off', 'aria-label': 'Name',
      oninput: e => { l.name = e.target.value; err.hidden = true; save(); },
      onblur: e => { if (live && !e.target.value.trim()) { l.name = 'Leader'; e.target.value = l.name; save(); } },
      onkeydown: e => { if (e.key === 'Enter') { e.preventDefault(); if (isNew) add(); } } });
    const role = h('input', { id: 'ldRole', class: 'field', type: 'text', dir: 'auto', maxlength: String(LEADER_MAX.role), value: l.role, placeholder: 'Mayor, Head chef, Chief of Staff', autocomplete: 'off', 'aria-label': 'Role',
      oninput: e => { l.role = e.target.value; save(); },
      onblur: e => { if (live) { l.role = e.target.value.replace(/\s+/g, ' ').trim(); e.target.value = l.role; save(); } },
      onkeydown: e => { if (e.key === 'Enter') { e.preventDefault(); if (isNew) add(); } } });

    const swatches = h('div', { class: 'ld-swatches', role: 'group', 'aria-label': 'Signature color' });
    const other = h('input', { class: 'ld-other', type: 'color', value: l.color.toLowerCase(), 'aria-label': 'Another color', title: 'Another color', oninput: e => pickColor(e.target.value) });
    const drawSwatches = () => swatches.replaceChildren(...LEADER_COLORS.map(c => {
      const b = h('button', { class: 'ld-swatch', type: 'button', 'aria-pressed': String(c === l.color), 'aria-label': 'Color ' + c, title: c, onclick: () => pickColor(c) });
      b.style.background = c;
      return b;
    }), other);
    function pickColor(c) { l.color = c.toUpperCase(); other.value = l.color.toLowerCase(); drawFace(); drawSwatches(); drawMark(); voiceBox.style.setProperty('--ld', l.color); save(); }

    /* The mark in its stamp (The Leader of Reviews, Round 1, B2), for the one who holds Reviews alone */
    const marks = h('div', { class: 'ld-marks', role: 'group', 'aria-label': 'Stamp' }), markBox = h('div', { id: 'ldMarks', class: 'ld-field' }, h('span', { class: 'lbl' }, 'Stamp on its reviews'), marks);
    drawMark = () => {
      const at = marks.contains(document.activeElement) ? document.activeElement.dataset.id : '';
      markBox.hidden = isNew || holderOf('reviews') !== l;
      if (markBox.hidden) { marks.replaceChildren(); return; }
      marks.style.setProperty('--ld', l.color);
      marks.replaceChildren(...STAMP_MARKS.map(m => h('button', { class: 'ld-mark', type: 'button', 'data-id': m.id, 'aria-pressed': String(m === markOf(l)), 'aria-label': m.name, title: m.name,
        onclick: () => { l.mark = m.id; save(); drawMark(); } }, Reviews.stamp(null, 'mid', m))));
      if (at) $('[data-id="' + at + '"]', marks).focus({ preventScroll: true });
    };

    /* ---------- Leads (Leaders View, Rounds 1 and 2): a section that folds as Voice does, its header naming the buildings
       it leads, closed at first and then as left, for every leader, until the city is reloaded (E1). Open, only the
       buildings it leads, each with an x, and a field to add one, its list as the quick add's: it opens on a click into
       the field with every other building and who leads it now, and typing narrows it, the best fit first (L1, his note
       on E1, and L2). Up and Down move, Enter or a click adds, Esc closes the list. A building another leader has moves
       here, as ticking it did. Until 0.2.7, every building with a checkbox, "led by" beside the others'. ---------- */
    const mine = () => (isNew ? DB.projects.filter(p => picked.has(p.id)) : leaderProjects(l)).slice().sort((a, b) => a.name.localeCompare(b.name));
    const thumbs = new Map();                                 // a building's picture, drawn once while the editor shows
    const thumbOf = p => {
      if (!thumbs.has(p.id)) thumbs.set(p.id, MapView.thumb(p));
      const src = thumbs.get(p.id), c = document.createElement('canvas');
      c.width = src.width; c.height = src.height; c.className = 'thumb';
      c.getContext('2d').drawImage(src, 0, 0);
      return c;
    };
    const leadsCaret = h('span', { class: 'ld-vcaret', 'aria-hidden': 'true' });
    const leadsSum = h('span', { id: 'ldLeadsSum', class: 'ld-vname', dir: 'auto' });
    const leadsToggle = h('button', { id: 'ldLeadsToggle', class: 'ld-vtoggle', type: 'button', 'aria-controls': 'ldLeadsBody', onclick: () => { leadsOpen = !leadsOpen; drawLeadsOpen(); } },
      leadsCaret, h('span', { class: 'lbl', id: 'ldLeadsH' }, 'Leads'), leadsSum);
    const chips = h('ul', { id: 'ldLeadsChips', class: 'ld-chips', 'aria-label': 'Buildings it leads' });
    function drawChips() {
      const ps = mine();
      chips.replaceChildren(...ps.map(p => h('li', { class: 'ld-chip', 'data-id': p.id },
        h('span', { class: 'ld-chip-thumb', 'aria-hidden': 'true' }, thumbOf(p)), h('span', { class: 'ld-chip-name', dir: 'auto' }, p.name),
        h('button', { class: 'icon-btn ld-chip-x', type: 'button', 'aria-label': 'Stop leading ' + p.name, title: 'Stop leading ' + p.name, onclick: () => drop(p) }, iconEl('close', 12)))));
      chips.hidden = !ps.length;
      leadsSum.textContent = ps.length ? ps.map(p => p.name).join(', ') : 'No building yet';
      leadsSum.title = leadsSum.textContent;
    }
    function lead(p) {
      if (isNew) picked.add(p.id);
      else { setLeader(p, l.id); changed(p, { touch: false }); refreshSoon(); }
      addIn.value = '';
      drawChips(); suggest();
    }
    function drop(p) {
      const at = mine().findIndex(x => x.id === p.id);
      if (isNew) picked.delete(p.id);
      else { setLeader(p, ''); changed(p, { touch: false }); refreshSoon(); }
      drawChips();
      const xs = $$('.ld-chip-x', chips);
      (xs[Math.min(at, xs.length - 1)] || addIn).focus({ preventScroll: true });   // the next one's x, else the field
    }
    const addIn = h('input', { id: 'ldAddBld', class: 'field ld-add-in', type: 'text', dir: 'auto', placeholder: 'Add a building', autocomplete: 'off', spellcheck: 'false',
      role: 'combobox', 'aria-label': 'Add a building', 'aria-autocomplete': 'list', 'aria-controls': 'ldAddList', 'aria-expanded': 'false' });
    const addList = h('ul', { id: 'ldAddList', class: 'qa-list ld-add-list', role: 'listbox', 'aria-label': 'Buildings', hidden: '' });
    let sug = null;                                           // the list while it shows: its buildings, the one highlighted, what was typed
    function suggest() {
      if (document.activeElement !== addIn) { closeSug(); return; }
      const q = addIn.value.trim(), own = new Set(mine().map(p => p.id));
      const others = DB.projects.filter(p => !own.has(p.id)).sort((a, b) => a.name.localeCompare(b.name));
      const items = q ? others.map((p, i) => [p, QuickAdd.rankOf(p.name, q), i]).filter(x => x[1] >= 0).sort((a, b) => a[1] - b[1] || a[2] - b[2]).map(x => x[0]) : others;
      sug = { items, q, index: q && items.length ? 0 : -1 };   // typed, the best fit is ready for Enter, as in the quick add
      drawSug();
    }
    function drawSug() {
      const { items, index } = sug;
      addList.replaceChildren(...(items.length ? items.map((p, i) => {
        const by = leaderOf(p);
        return h('li', { id: 'ldAddOpt' + i, class: 'qa-opt ld-add-opt' + (i === index ? ' on' : ''), role: 'option', 'aria-selected': String(i === index), 'data-id': p.id,
          onmousedown: e => e.preventDefault(), onclick: () => lead(p) },
          h('span', { class: 'qa-thumb', 'aria-hidden': 'true' }, thumbOf(p)), h('span', { class: 'qa-label', dir: 'auto' }, p.name),
          h('span', { class: 'qa-note', dir: 'auto' }, by ? 'led by ' + leaderName(by) : 'No leader'));
      }) : [h('li', { class: 'qa-opt info', role: 'presentation' }, !DB.projects.length ? 'No buildings yet.' : sug.q ? 'No building by that name.' : 'It leads every building.')]));
      addList.hidden = false;
      addIn.setAttribute('aria-expanded', 'true');
      const on = index >= 0 && $('#ldAddOpt' + index, addList);
      if (on) { addIn.setAttribute('aria-activedescendant', on.id); on.scrollIntoView({ block: 'nearest' }); } else addIn.removeAttribute('aria-activedescendant');
    }
    function closeSug() {
      sug = null;
      addList.hidden = true; addList.replaceChildren();
      addIn.setAttribute('aria-expanded', 'false'); addIn.removeAttribute('aria-activedescendant');
    }
    addIn.addEventListener('focus', suggest);
    addIn.addEventListener('input', suggest);
    addIn.addEventListener('blur', closeSug);
    addIn.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (!sug) suggest();
        const n = sug ? sug.items.length : 0;
        if (!n) return;
        const down = e.key === 'ArrowDown';
        sug.index = sug.index < 0 ? (down ? 0 : n - 1) : (sug.index + (down ? 1 : n - 1)) % n;
        drawSug();
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (sug && sug.index >= 0 && sug.items[sug.index]) lead(sug.items[sug.index]);
      } else if (e.key === 'Escape' && sug) { e.preventDefault(); e.stopPropagation(); closeSug(); }   // the list first, then the editor
    });
    const leadsBody = h('div', { id: 'ldLeadsBody', class: 'ld-lbody' }, chips, h('div', { class: 'ld-add' }, addIn, addList));
    const leadsBox = h('div', { class: 'ld-field ld-leads', role: 'group', 'aria-labelledby': 'ldLeadsH' }, h('div', { class: 'ld-vhead' }, leadsToggle), leadsBody);
    function drawLeadsOpen() {
      leadsCaret.replaceChildren(iconEl(leadsOpen ? 'caretD' : 'caretR', 12));
      leadsToggle.setAttribute('aria-expanded', String(leadsOpen));
      leadsBody.hidden = !leadsOpen; leadsBox.classList.toggle('open', leadsOpen);
      if (!leadsOpen) closeSug();
    }

    /* How it talks (Leaders' Hangout, Round 1, B4): a few lines Claude reads when it writes what the leaders say at the
       cafe. It folds as Leads does, its start on its header, and saves as it is typed. */
    const talksCaret = h('span', { class: 'ld-vcaret', 'aria-hidden': 'true' });
    const talksSum = h('span', { id: 'ldTalksSum', class: 'ld-vname', dir: 'auto' });
    const talksToggle = h('button', { id: 'ldTalksToggle', class: 'ld-vtoggle', type: 'button', 'aria-controls': 'ldTalksBody', onclick: () => { talksOpen = !talksOpen; drawTalksOpen(); if (talksOpen) talksIn.focus(); } },
      talksCaret, h('span', { class: 'lbl', id: 'ldTalksH' }, 'How it talks'), talksSum);
    const drawTalksSum = () => { talksSum.textContent = l.talks ? cutWord(l.talks.replace(/\s+/g, ' '), 46) : 'Nothing written yet'; };
    const talksIn = h('textarea', { id: 'ldTalks', class: 'ld-talks-text', dir: 'auto', maxlength: String(TALKS_MAX), 'aria-labelledby': 'ldTalksH', placeholder: 'Short sentences. Grumbles before the point. Never gushes.',
      oninput: e => { const v = readTalksLike(e.target.value); if (v) l.talks = v; else delete l.talks; drawTalksSum(); save(); } }, l.talks || '');
    const talksBody = h('div', { id: 'ldTalksBody', class: 'ld-lbody' }, talksIn, h('p', { class: 'ld-talks-note' }, 'A few lines. Claude reads them when it writes what the leaders say at the cafe.'));
    const talksBox = h('div', { class: 'ld-field ld-leads ld-talks', role: 'group', 'aria-labelledby': 'ldTalksH' }, h('div', { class: 'ld-vhead' }, talksToggle), talksBody);
    function drawTalksOpen() {
      talksCaret.replaceChildren(iconEl(talksOpen ? 'caretD' : 'caretR', 12));
      talksToggle.setAttribute('aria-expanded', String(talksOpen));
      talksBody.hidden = !talksOpen; talksBox.classList.toggle('open', talksOpen);
    }
    drawTalksSum(); drawTalksOpen();

    function add() {
      const nm = name.value.replace(/\s+/g, ' ').trim();
      if (!nm) { err.textContent = 'Give the leader a name.'; err.hidden = false; name.focus(); return; }
      if (dirty()) { ask('leave', add, 'adding'); return; }  // its voice, tried and not saved, asks first
      l.name = nm; l.role = role.value.replace(/\s+/g, ' ').trim(); l.createdAt = Date.now();
      DB.leaders.push(l);
      (async () => {
        if (!l.voice) { const v = bare(saved); v.gain = await VS.loudness(v); l.voice = sanitizeVoice(v); }   // its first voice, a pick from its id (O1)
        let kept = true;
        if (draftUrl) kept = await putPortrait(l, draftUrl);
        const ps = DB.projects.filter(p => picked.has(p.id));
        for (const p of ps) setLeader(p, l.id);
        persistNow(); showList(l.id); refreshAll(); MapView.invalidate();
        toast('Added ' + leaderName(l) + (ps.length === 1 ? ', who leads ' + ps[0].name : ps.length ? ', who leads ' + plural(ps.length, 'building', 'buildings') : '') + '.'
          + (kept ? '' : ' The portrait is held for this session only.'), kept ? '' : 'error');
        if (onAdded) onAdded(l);
      })();
    }
    async function remove() {
      const ps = leaderProjects(l);
      const gone = positionsOf(l).map(id => positionOf(id).gone).join(' ');   // what its positions leave unsaid (0.2.15)
      const ok = await Confirm.ask({ title: ['Delete ', h('bdi', null, leaderName(l)), '?'],
        body: (ps.length === 1 ? ps[0].name + ' keeps running, with no leader. ' : ps.length ? 'Their ' + ps.length + ' buildings keep running, with no leader. ' : '')
          + (gone ? gone + ' ' : '') + (l.portrait ? 'The portrait is removed from this browser.' : '') || 'Nothing else changes.',
        confirm: 'Delete leader', danger: true });
      if (!ok) return;
      DB.leaders = DB.leaders.filter(x => x.id !== l.id);
      for (const p of DB.projects) if (p.leader === l.id) p.leader = '';
      await Store.deleteArt(portraitKey(l.id)); urls.delete(l.id);
      voiceHooks = null;                                     // its voice goes with it, nothing to offer
      persistNow(); showList(); councilChanged(); MapView.invalidate();
      toast('Deleted ' + leaderName(l) + '.');
    }

    /* ---------- its voice (0.1.82, Character voices; redone at 0.2.4, Leader Voice UX, Rounds 1 to 4). His rules: "a
       preset just change the settings below it", and "I don't want special voices": a voice is only its settings, and a
       pick only sets them. The section folds under one header, its voice's name and Hear it on it (Round 3), closed at
       first and then as left, for every leader, until the city is reloaded (F3). Open: the line, one dropdown of the male
       and female picks (Round 2, P1), Start from a leader's voice (Round 3), and every setting in two groups, How it
       sounds and How it talks. Nothing saves until Save (Round 1, T3); closing the section, or leaving the editor, with a
       change not saved asks first (Round 3, part 7, and F1). A voice with no pick keeps its sound exactly, as plain
       settings (Round 2, O2), shown since 0.2.5 as the pick it is closest to, tuned ("not picked yet should be
       impossible"), and a new leader starts on a pick from its id (O1). A pick, a slider let go, a switch, a
       leader's voice or Cancel says the greeting in the voice, the face talking (Round 1, H2). ---------- */
    const VS = Sound.voices;
    const pickOf = id => VS.presets.find(p => p.id === id) || null;
    /* a voice as the editor holds it: its pick, else the pick it is closest to with its pitch from it, its sound kept
       (0.2.5); and ref, the pick's note its pitch moves from, which is not kept */
    const held = v => {
      const w = { ...VS.make({}), ...v };
      let p = pickOf(w.from), pitch = Math.round(w.pitch || 0);
      if (!p) { const n = VS.nearest(w); p = pickOf(n.from); pitch = n.pitch; }
      return { ...w, from: p.id, pitch, ref: p.v.base };
    };
    const bare = c => { const v = { ...c }; delete v.ref; return v; };
    let saved = held(l.voice || (isNew ? VS.start(l) : VS.own(l)));
    let cur = { ...saved };
    const SAME = ['from', 'pitch', 'base', ...VOICE_KEYS];
    /* the note counts as the same within a fifth of a percent, so a voice off the semitones (a leader's own, Gus's) is
       not changed by moving its pitch away and back */
    const same = (k, a, b) => (k === 'base' ? Math.abs(a - b) <= b * 0.002 : a === b);
    const dirty = () => SAME.some(k => !same(k, cur[k], saved[k]));
    const tuned = c => { const p = pickOf(c.from); return c.pitch !== 0 || VOICE_KEYS.some(k => c[k] !== p.v[k]); };
    const voiceName = c => { const p = pickOf(c.from); return p.name + ', ' + p.group + (tuned(c) ? ', tuned' : ''); };
    let asked = 0;                                            // the latest save asked for, so a late loudness is let go
    /* Save: measured as loud as a leader's, as since 0.1.82, then kept; a new leader's waits for Add. */
    async function saveVoice() {
      const v = bare(cur), ask = ++asked, had = document.activeElement === saveBtn;
      v.gain = await VS.loudness(v);
      if (ask !== asked) return;
      l.voice = sanitizeVoice(v);
      saved = held(l.voice);
      if (SAME.every(k => cur[k] === v[k])) cur = { ...saved };
      save();
      drawReadouts();
      if (had) toggle.focus({ preventScroll: true });
    }

    const sampleLine = () => {
      const ps = isNew ? DB.projects.filter(p => picked.has(p.id)) : leaderProjects(l);
      const p = [...ps].sort((a, b) => a.name.localeCompare(b.name))[0];
      return p ? leaderGreeting(p) : leaderSay('greet_empty');
    };
    const lineEl = h('p', { id: 'ldVoiceLine', class: 'ld-voice-line', dir: 'auto', hidden: !voiceOpen, onclick: () => { if (hearing) stopHear(); } }, sampleLine());
    const quiet = h('p', { class: 'note ld-voice-quiet', hidden: true });
    const drawQuiet = show => {
      const q = Sound.voicesQuiet();
      quiet.hidden = !q || !show;
      quiet.textContent = q === 'off' ? 'Sound is off, so the city says nothing. Turn it on with the speaker on the map\'s bar.' : 'Character voices are at 0% in Settings, Sound, so the city says nothing.';
    };
    let hearing = null;
    function stopHear() {
      if (hearing) { cancelAnimationFrame(hearing.raf); clearTimeout(hearing.timer); if (hearing.voice) hearing.voice.stop(); hearing = null; }
      lineEl.classList.remove('typing'); faceBox.classList.remove('talking');
      lineEl.textContent = sampleLine();
      lineEl.hidden = !voiceOpen;                             // closed, the line folds away once said (F2)
    }
    hushVoice = () => { stopHear(); closeDd(false); };
    /* The greeting typed out in the voice, a letter at the city's pace and the voice's speed, as a bubble types it
       (linePace); with the section closed, under the header while it plays (F2). A click on the words ends it (1.0.16). */
    function hear() {
      stopHear(); drawQuiet(true);
      const text = sampleLine(), chars = [...text], pace = linePace(chars.length, cur.speed || 1);
      const me = hearing = { raf: 0, timer: 0, voice: Sound.say(bare(cur), chars.slice(0, pace.said(chars.length)), pace.step / 1000) };
      lineEl.hidden = false;
      if (Motion.still()) {
        if (!voiceOpen) me.timer = setTimeout(() => { if (hearing === me) { me.voice = null; stopHear(); } }, chars.length * pace.every + 400);
        return;
      }
      const spans = chars.map(ch => h('span', { class: 'ty' }, ch));
      lineEl.replaceChildren(...spans); lineEl.classList.add('typing'); faceBox.classList.add('talking');
      const t0 = performance.now();
      const frame = now => {
        if (hearing !== me) return;
        const n = Math.min(spans.length, Math.floor((now - t0) / pace.every) + 1);
        for (let i = 0; i < n; i++) spans[i].classList.add('on');
        if (n >= spans.length) { me.voice = null; stopHear(); } else me.raf = requestAnimationFrame(frame);
      };
      me.raf = requestAnimationFrame(frame);
    }

    /* the header: Voice, its voice's name, and Hear it, which plays it without opening (Round 3) */
    const caret = h('span', { class: 'ld-vcaret', 'aria-hidden': 'true' });
    const nameEl = h('span', { id: 'ldVoiceName', class: 'ld-vname', dir: 'auto' });
    const toggle = h('button', { id: 'ldVoiceToggle', class: 'ld-vtoggle', type: 'button', 'aria-controls': 'ldVoiceBody', onclick: () => setOpen(!voiceOpen) },
      caret, h('span', { class: 'lbl', id: 'ldVoiceH' }, 'Voice'), nameEl);
    const head = h('div', { class: 'ld-vhead' }, toggle,
      h('button', { id: 'ldHear', class: 'btn btn-small', type: 'button', onclick: hear }, iconEl('sound', 14), 'Hear it'));
    function setOpen(on) {
      if (!on && dirty()) { ask('fold', () => setOpen(false)); return; }
      voiceOpen = on; drawOpen();
    }
    function drawOpen() {
      caret.replaceChildren(iconEl(voiceOpen ? 'caretD' : 'caretR', 12));
      toggle.setAttribute('aria-expanded', String(voiceOpen));
      body.hidden = !voiceOpen; voiceBox.classList.toggle('open', voiceOpen);
      if (!hearing) { lineEl.hidden = !voiceOpen; drawQuiet(voiceOpen && !quiet.hidden); }
      if (!voiceOpen) closeDd(false);
    }

    /* the voice dropdown: Male and Female as separators, each pick low to high, with its pitch and its sound (P1) */
    let ddOpen = false;
    const ddBtn = h('button', { id: 'ldVoicePick', class: 'field ld-vpick', type: 'button', 'aria-haspopup': 'listbox', 'aria-expanded': 'false',
      onclick: () => (ddOpen ? closeDd(true) : openDd()),
      onkeydown: e => { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); openDd(); } } });
    const ddWrap = h('div', { class: 'ld-vdd' }, ddBtn);
    const ddOutside = e => { if (!ddWrap.contains(e.target)) closeDd(false); };
    function openDd() {
      if (!ddOpen) {
        ddOpen = true;
        const list = h('ul', { id: 'ldVoiceList', class: 'qa-list ld-vlist', role: 'listbox', 'aria-label': 'Voices' });
        for (const [g, label] of [['male', 'Male'], ['female', 'Female']]) {
          list.append(h('li', { class: 'ld-vsep', role: 'presentation' }, label));
          for (const p of VS.presets.filter(x => x.group === g).sort((a, b) => a.v.base - b.v.base))
            list.append(h('li', { class: 'qa-opt ld-vopt', role: 'option', tabindex: '-1', 'data-voice': p.id, 'aria-selected': String(cur.from === p.id), title: p.note,
              onclick: () => pick(p.id) },
              h('span', { class: 'ld-vopt-name' }, p.name), h('span', { class: 'ld-vopt-hz' }, Math.round(p.v.base) + ' Hz'), h('span', { class: 'qa-note' }, p.note)));
        }
        list.addEventListener('keydown', e => {
          const items = $$('[role="option"]', list), i = items.indexOf(document.activeElement);
          if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); items[(i + (e.key === 'ArrowDown' ? 1 : items.length - 1)) % items.length].focus(); }
          else if (e.key === 'Home' || e.key === 'End') { e.preventDefault(); items[e.key === 'Home' ? 0 : items.length - 1].focus(); }
          else if ((e.key === 'Enter' || e.key === ' ') && i >= 0) { e.preventDefault(); items[i].click(); }
          else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); closeDd(true); }
          else if (e.key === 'Tab') closeDd(false);
        });
        ddWrap.append(list);
        document.addEventListener('pointerdown', ddOutside, true);
      }
      ddBtn.setAttribute('aria-expanded', 'true');
      const opts = $$('#ldVoiceList [role="option"]', ddWrap);
      (opts.find(o => o.getAttribute('aria-selected') === 'true') || opts[0]).focus();
    }
    function closeDd(refocus) {
      if (!ddOpen) return;
      ddOpen = false;
      document.removeEventListener('pointerdown', ddOutside, true);
      const list = $('#ldVoiceList', ddWrap); if (list) list.remove();
      ddBtn.setAttribute('aria-expanded', 'false');
      if (refocus) ddBtn.focus();
    }
    function pick(id) { const p = pickOf(id); cur = held({ ...p.v, from: p.id, pitch: 0 }); closeDd(true); drawVoice(); hear(); }
    function drawPick() {
      const p = pickOf(cur.from);
      ddBtn.replaceChildren(h('span', { class: 'ld-vpick-name' }, p.name + ', ' + p.group), h('span', { class: 'ld-vpick-hz' }, Math.round(p.v.base) + ' Hz'));
      ddBtn.setAttribute('aria-label', 'Voice: ' + p.name + ', ' + p.group + '. Pick another');
    }

    /* Start from a leader's voice (Round 3): every other leader, its face and name; a click brings its voice in, its
       pick (or the one it is closest to) and its sliders, naming nobody */
    const others = () => DB.leaders.filter(x => x.id !== l.id);
    const fromBtn = h('button', { id: 'ldVoiceFrom', class: 'btn btn-small ld-vfrom', type: 'button', 'aria-haspopup': 'dialog', onclick: () => openFrom() },
      iconEl('leader', 14), 'Start from a leader\'s voice');
    function openFrom() {
      const grid = h('div', { id: 'ldFromGrid', class: 'ld-from-grid' }, ...others().map(x => h('button', { class: 'ld-from-opt', type: 'button', 'data-id': x.id,
        title: 'Start from ' + leaderName(x) + '\'s voice',
        onclick: () => { cur = held(VS.of('ld:' + x.id)); Panel.close(); drawVoice(); hear(); } },
        face(x, 64), h('span', { class: 'ld-from-name', dir: 'auto' }, leaderName(x)))));
      Panel.open('Start from a leader\'s voice', [grid], 'cr ld-from');
      const first = $('.ld-from-opt', grid); if (first) first.focus();
    }

    /* the two groups: How it sounds, its note and its color; How it talks, how its line types out (Round 1, T1) */
    const ord = n => ['', 'letter', '2nd letter', '3rd letter', '4th letter'][n];
    const SL = [
      { key: 'pitch', g: 'sound', name: 'Pitch', min: -12, max: 12, step: 1 },
      { key: 'tone', g: 'sound', name: 'Tone', min: 0, max: 100, step: 5, scale: 100, show: x => (x < 0.15 ? 'Soft' : x < 0.4 ? 'Round' : x < 0.7 ? 'Reedy' : 'Thin') },
      { key: 'range', g: 'sound', name: 'Range', min: 0, max: 8, step: 1, show: x => (x === 0 ? 'Flat' : x <= 2 ? 'Calm' : x <= 5 ? 'Lively' : 'Sing-song') },
      { key: 'wobble', g: 'sound', name: 'Wobble', min: 0, max: 100, step: 5, scale: 100, show: x => (x === 0 ? 'None' : x < 0.35 ? 'Slight' : x < 0.7 ? 'Shaky' : 'Trembling') },
      { key: 'speed', g: 'talk', name: 'Speed', min: 60, max: 160, step: 2, scale: 100, show: x => x.toFixed(2) + 'x' },
      { key: 'every', g: 'talk', name: 'Chatter', min: 1, max: 4, step: 1, show: x => 'Every ' + ord(x) },
      { key: 'len', g: 'talk', name: 'Length', min: 30, max: 100, step: 1, scale: 1000, show: x => Math.round(x * 1000) + ' ms' },
    ];
    const outs = {}, ins = {};
    const sliderRow = s => {
      const id = 'ldV-' + s.key;
      const r = h('input', { id, type: 'range', min: String(s.min), max: String(s.max), step: String(s.step),
        oninput: e => {
          const x = +e.target.value / (s.scale || 1);
          if (s.key === 'pitch') { cur.pitch = x; cur.base = Math.round(cur.ref * Math.pow(2, x / 12) * 100) / 100; } else cur[s.key] = x;
          drawReadouts();
        },
        onchange: () => hear() });
      const o = h('output', { for: id });
      ins[s.key] = r; outs[s.key] = o;
      return h('div', { class: 'ld-vslider' + (s.key === 'pitch' ? ' ld-vpitch' : '') }, h('label', { class: 'lbl', for: id }, s.name), h('span', { class: 'ld-vtrack' }, r), o);
    };
    const sw = (key, name, note) => {
      const c = h('input', { type: 'checkbox', class: 'cb', id: 'ldV-' + key, onchange: e => { cur[key] = e.target.checked; drawReadouts(); hear(); } });
      ins[key] = c;
      return h('label', { class: 'check ld-vswitch' }, c, h('span', null, h('b', null, name), ' ', h('span', { class: 'note' }, note)));
    };
    const group = (name, note, ...rows) => h('div', { class: 'ld-vgroup', role: 'group', 'aria-label': name },
      h('p', { class: 'ld-vgroup-head' }, h('span', { class: 'lbl' }, name), ' ', h('span', { class: 'note' }, note)), ...rows);
    const groups = h('div', { class: 'ld-vgroups' },
      group('How it sounds', 'its note and its color', ...SL.filter(s => s.g === 'sound').map(sliderRow),
        h('div', { class: 'ld-vswitches' }, sw('robot', 'Robot', 'made of metal'), sw('radio', 'Radio', 'through a radio'))),
      group('How it talks', 'how its line types out', ...SL.filter(s => s.g === 'talk').map(sliderRow)));

    /* Save and Cancel, greyed out until something changes (Round 1, T3; named at Round 3) */
    const cancelBtn = h('button', { id: 'ldVoiceCancel', class: 'btn btn-small', type: 'button',
      onclick: () => { hideAsk(); cur = { ...saved }; drawVoice(); toggle.focus({ preventScroll: true }); hear(); } }, 'Cancel');
    const saveBtn = h('button', { id: 'ldVoiceSave', class: 'btn btn-small', type: 'button', onclick: () => { hideAsk(); saveVoice(); } }, 'Save');
    const vfoot = h('div', { class: 'ld-vfoot' }, cancelBtn, saveBtn, h('p', { class: 'note' }, 'Nothing in Voice saves until Save.'));

    /* Asked before a change not saved goes (Round 3, part 7, and F1): under the header when the section closes, over
       Done when the editor does. Save it or Drop it, then on; Esc keeps the editor as it was. */
    const askBox = h('div', { id: 'ldVoiceAsk', class: 'ld-vask', role: 'alertdialog', 'aria-labelledby': 'ldVoiceAskText', hidden: true,
      onkeydown: e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); hideAsk(true); } } });
    let askBack = null;
    function ask(where, then, verb = 'closing') {
      askBack = document.activeElement;
      askBox.replaceChildren(h('p', { id: 'ldVoiceAskText' }, h('b', { dir: 'auto' }, (l.name.trim() ? leaderName(l) + '\'s voice' : 'The voice') + ' changed.'), ' Save it before ' + verb + '?'),
        h('span', { class: 'ld-vask-btns' },
          h('button', { id: 'ldVoiceAskSave', class: 'btn btn-small', type: 'button', onclick: async () => { hideAsk(); await saveVoice(); if (!dirty()) then(); } }, 'Save it'),
          h('button', { id: 'ldVoiceAskDrop', class: 'btn btn-small', type: 'button', onclick: () => { hideAsk(); cur = { ...saved }; drawVoice(); then(); } }, 'Drop it')));
      if (where === 'fold') head.after(askBox); else foot.before(askBox);
      askBox.hidden = false;
      $('#ldVoiceAskSave', askBox).focus({ preventScroll: true });
      askBox.scrollIntoView({ block: 'nearest' });
    }
    function hideAsk(refocus) {
      if (askBox.hidden) return false;
      askBox.hidden = true;
      if (refocus && askBack && document.contains(askBack)) askBack.focus({ preventScroll: true });
      askBack = null;
      return true;
    }
    voiceHooks = {
      guard: live ? then => { if (!dirty()) return false; ask('leave', then); return true; } : null,
      dismiss: () => hideAsk(true),
      /* closed from outside (the project view, All tasks, Settings): the change is not lost, a toast offers to save it */
      lost: live ? () => {
        if (!dirty()) return;
        const v = bare(cur), who = leaderName(l);
        toast(who + '\'s voice was not saved.', '', { label: 'Save it', run: async () => {
          if (!getLeader(l.id)) return;
          v.gain = await VS.loudness(v); l.voice = sanitizeVoice(v); persistSoon();
          toast('Saved ' + who + '\'s voice.');
        } });
      } : null,
    };

    function drawReadouts() {
      const p = pickOf(cur.from);
      for (const s of SL) {
        if (s.key !== 'pitch') { outs[s.key].textContent = s.show(cur[s.key]); continue; }
        outs.pitch.replaceChildren(Math.round(cur.base) + ' Hz' + (cur.pitch ? ', ' + (cur.pitch > 0 ? '+' : '') + cur.pitch : ''),
          cur.pitch ? h('span', { class: 'ld-vfrom-pick' }, ' from ' + p.name) : '');
      }
      drawPick();
      nameEl.textContent = voiceName(cur);
      const d = dirty();
      saveBtn.disabled = cancelBtn.disabled = !d;
      if (!d) hideAsk();
      fromBtn.disabled = !others().length;
      fromBtn.title = others().length ? 'Bring in another leader\'s voice, to change from there' : 'No other leader yet';
    }
    function drawVoice() {
      for (const s of SL) ins[s.key].value = String(Math.round((s.key === 'pitch' ? cur.pitch : cur[s.key]) * (s.scale || 1)));
      for (const k of ['robot', 'radio']) ins[k].checked = !!cur[k];
      drawReadouts();
    }
    const body = h('div', { id: 'ldVoiceBody', class: 'ld-vbody' }, h('div', { class: 'ld-vpickrow' }, ddWrap, fromBtn), groups, vfoot);
    const voiceBox = h('div', { class: 'ld-field ld-voice', role: 'group', 'aria-labelledby': 'ldVoiceH' }, head, lineEl, quiet, body);
    voiceBox.style.setProperty('--ld', l.color);
    drawOpen(); drawVoice();

    drawFace(); drawPortrait(); drawSwatches(); drawChips(); drawLeadsOpen();
    /* Delete leader at the foot's left, apart from Done at its right (Leaders View, Round 1, D1); right beside it until 0.2.7 */
    const foot = isNew
      ? h('div', { class: 'confirm-actions ld-actions' }, h('button', { id: 'ldCancel', class: 'btn', type: 'button', onclick: () => showList() }, 'Cancel'),
          h('button', { id: 'ldAdd', class: 'btn btn-accent', type: 'button', onclick: add }, 'Add leader'))
      : h('div', { class: 'confirm-actions ld-actions' }, h('button', { id: 'ldDelete', class: 'btn btn-danger btn-small ld-del', type: 'button', onclick: remove }, 'Delete leader'),
          h('button', { id: 'ldDone', class: 'btn btn-accent', type: 'button', onclick: () => leave(() => showList(l.id)) }, 'Done'));
    /* the editor, at level 1 on the map (0.1.64), with the list still in the side bar and its row marked; on a narrow
       window the drawer closes, as the editor covers the map */
    if (!isOpen()) open();
    editing = l;
    renderSection();
    if (narrowScreen()) Menu.closeDrawer();
    $('#ldEditTitle').replaceChildren(...(isNew ? ['New leader'] : ['Leader: ', h('bdi', null, leaderName(l))]));
    if (typeof FullView !== 'undefined') FullView.closeBeside();   // a task's panel beside All tasks goes, as the editor covers the list
    $('#ldView').hidden = false;
    $('#ldView').scrollTop = 0;
    /* The leader open at the top, Leads and Voice folding under it (Leaders View, Round 1, E1). The lines "One leader
       per building; a leader can lead several." under Leads and "Changes save as you make them, the voice with its
       Save." over Done are gone (Round 2, N1): Leads says who leads each building, and Voice says what it saves. */
    $('#ldEdit').replaceChildren(
      h('div', { class: 'ld-form' },
        h('div', { class: 'ld-top' }, h('div', { class: 'ld-facewrap' }, faceBtn, rmBtn), file),
        h('div', { class: 'ld-fields' },
          err,
          h('label', { class: 'ld-field' }, h('span', { class: 'lbl' }, 'Name'), name),
          h('label', { class: 'ld-field' }, h('span', { class: 'lbl' }, 'Role'), role),
          h('div', { class: 'ld-field' }, h('span', { class: 'lbl' }, 'Signature color'), swatches),
          markBox),
        leadsBox,
        talksBox,
        voiceBox),
      foot);
    drawMark();
    /* on a touch screen an existing leader opens with the focus on the editor, so no keyboard comes up over it for
       someone who came to look; Name takes it for a new leader (UX inspection, F10.19) */
    if (isNew || !touchScreen()) { name.focus({ preventScroll: true }); if (isNew) name.select(); }
    else tabInto($('#ldView'));
  }

  /* ---------- picking a building's leader, beside the project view: the same grid of faces as the Leaders panel, the one
     in charge marked, No leader first, each one's role and where else it leads in its tooltip (Leaders View, Round 1,
     X1: "its basically the same grid we always use"). Until 0.2.7 a row each, with the role and "also leads". ---------- */
  function pickList(p, after) {
    const opt = l => {
      const on = l ? p.leader === l.id : !p.leader;
      const also = l ? leaderProjects(l).filter(x => x.id !== p.id).length : 0;
      return tile(l, 64, { class: 'ld-tile ld-opt' + (on ? ' on' : ''), 'aria-pressed': String(on),
        title: l ? leaderName(l) + (l.role ? ', ' + l.role : '') + '.' + (also ? ' Also leads ' + plural(also, 'building', 'buildings') + '.' : '') : 'No leader: the building runs on its own.',
        onclick: () => {
          if (!on) {
            setLeader(p, l ? l.id : ''); changed(p, { touch: false });
            toast(l ? leaderName(l) + ' leads ' + p.name + ' now.' : p.name + ' has no leader now.');
          }
          after();
        } });
    };
    return h('div', { class: 'ld-pick' },
      h('p', { class: 'note' }, 'Who leads ' + p.name + '. A leader can lead several buildings.'),
      h('div', { class: 'ld-opts ld-grid', role: 'group', 'aria-label': 'Leaders' }, opt(null), ...DB.leaders.map(opt)),
      h('div', { class: 'inline ld-pick-btns' },
        h('button', { id: 'ldPickNew', class: 'btn', type: 'button', onclick: () => { FullView.closeLeaderPick(); create({ assign: p, onAdded: () => after(), fromPick: true }); } }, iconEl('plus', 14), 'New leader'),
        p.leader ? h('button', { id: 'ldPickEdit', class: 'btn btn-quiet', type: 'button', onclick: () => { FullView.closeLeaderPick(); edit(p.leader, { fromPick: true }); } }, iconEl('pencil', 14), 'Edit ' + leaderName(leaderOf(p))) : null));
  }

  /* ---------- where a leader shows ---------- */
  /* inside the building the leader's panel holds its conversations across the whole width (77-chat.js, The Leader's
     Terminal); until then a leader card sat under the building's picture, a page of news at a time. Drawn again in place
     when its building's news changes. */
  const redrawCard = () => Chat.refresh();
  /* the status card's line under the building's name: the face at 48 px (32 until 0.1.57), the name and the role, then
     what its leader says (0.1.59): the building's news, read as the card shows it, and Claude's lines in its voice. A
     building with no leader has Proxima say it, when there is something to say. */
  function statusLine(p) {
    const el = News.card(p, 'card');                                         // the same card, its face at 48 px (0.1.96)
    return el ? h('div', { class: 'b-leader lc-place' + (el.classList.contains('typed') ? ' has-news' : '') }, el) : null;
  }
  /* the shortcut wheel's middle, kept for the leader's face since 0.1.26 */
  function hub(p) {
    const l = leaderOf(p);
    const el = h('div', { class: 'wheel-hub' + (l ? ' has-leader' : ''), 'aria-hidden': 'true' }, l ? face(l, 64, { round: true }) : null);
    if (l) el.style.setProperty('--ld', l.color);
    return el;
  }

  /* ---------- leaders in backups and project files ---------- */
  async function dropAll() {
    for (const l of DB.leaders) await Store.deleteArt(portraitKey(l.id));
    urls.clear(); DB.leaders = [];
  }
  /* A backup's leaders, with their portraits; resolves how many portraits this browser holds for this session only. */
  async function restore(list) {
    const out = sanitizeLeaders(list), raws = (Array.isArray(list) ? list : []).filter(r => r && typeof r === 'object');
    let lost = 0;
    for (let i = 0; i < out.length; i++) {
      const l = out[i], r = raws[i], url = r && typeof r.portraitUrl === 'string' && /^data:image\//.test(r.portraitUrl) ? r.portraitUrl : null;
      l.portrait = false;
      if (url && !(await putPortrait(l, url))) lost++;
    }
    DB.leaders = out;
    return lost;
  }
  /* A portrait that came from another city, or another tab of this one (0.1.73): kept for its leader, in the art
     store too unless it is there already, and a portrait gone from the other side let go of. */
  async function keep(id, url, store = true) {
    if (store) await Store.putArt(portraitKey(id), url);
    await measure(url);
    urls.set(id, url);
    refreshSoon();
  }
  async function forget(id, store = true) {
    if (store) await Store.deleteArt(portraitKey(id));
    urls.delete(id);
    refreshSoon();
  }
  /* A project file carries its leader: its name, role, color, voice (0.1.82) and portrait. */
  async function carry(l) {
    if (!l) return null;
    const url = l.portrait ? (await Store.getArt(portraitKey(l.id))) || urls.get(l.id) || null : null;
    return { name: leaderName(l), role: l.role, color: l.color, ...(l.voice ? { voice: l.voice } : {}), ...(url ? { portraitUrl: url } : {}) };
  }
  /* A project file's leader in this city: one of its leaders by the same name, else a new one. Resolves its id. */
  async function adopt(info) {
    if (!info || typeof info !== 'object') return '';
    const [l] = sanitizeLeaders([Object.assign({}, info, { id: uid('ld') })]);
    if (!l) return '';
    const same = DB.leaders.find(x => norm(leaderName(x)) === norm(l.name));
    if (same) return same.id;
    l.portrait = false;
    const url = typeof info.portraitUrl === 'string' && /^data:image\//.test(info.portraitUrl) ? info.portraitUrl : null;
    if (url) await putPortrait(l, url);
    DB.leaders.push(l);
    return l.id;
  }

  /* A toast its leader says (0.1.56): the face at 40 px, its name in its color over the building's; null with no leader.
     The line over the map's Task added, and since 0.1.63 Tick it's Ticked off (Open in Claude Panel, D1). */
  function toastLead(p) {
    const l = typeof leaderOf === 'function' ? leaderOf(p) : null;
    if (!l) return null;
    const lead = h('span', { class: 'toast-lead' }, face(l, 40),
      h('span', { class: 'toast-who' }, h('b', { class: 'ld-name', dir: 'auto' }, leaderName(l)), h('span', { dir: 'auto' }, p.name)));
    lead.style.setProperty('--ld', l.color);
    lead.dataset.pid = p.id;                                 // whose building, for its voice there (77-voice.js)
    return lead;
  }

  return { init, loadAll, seat, openCouncil, renderSection, refreshAll, create, edit, open, close, closeEditor, escape, isOpen, editing: () => editing, editorOpen: () => !!editing, pickList, redrawCard, statusLine, hub, face, breathe, toastLead,
    url: id => urls.get(id) || null, frame: url => frames.get(url) || null, measure, dropAll, restore, carry, adopt, keep, forget };
})();
