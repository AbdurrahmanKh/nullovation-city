/* Settings: the side bar turns into them, one tab at a time. Changes apply at once and are saved, with no toast;
   actions such as Export keep theirs. A setting that differs from its default shows a dot, and so does its tab.
   What the city is like (DB.city) travels with it in the data file and backups; how this computer shows it (the
   bar's buttons, motion, the postcard, folder links) stays in this browser. Resetting touches settings only. */
const Settings = (() => {
  const UI_KEY = 'nullovation-city:settings';
  const TABS = [
    { id: 'city', label: 'City', icon: 'brand' }, { id: 'life', label: 'Life', icon: 'walker' }, { id: 'look', label: 'Look', icon: 'sun' }, { id: 'sound', label: 'Sound', icon: 'sound' },
    { id: 'projects', label: 'Projects', icon: 'flag' }, { id: 'saving', label: 'Saving', icon: 'disk' }, { id: 'links', label: 'Links', icon: 'folder' },
    { id: 't3', label: 'T3', icon: 't3', accent: 'var(--tab-acc, var(--accent))' },   // T3 at work (0.2.9); its 3 white while picked
  ];
  const LIFE = ['cars', 'buses', 'drones', 'airship', 'cyclists', 'walkers', 'street', 'walk', 'crowd'];
  const PROPS_KEYS = ['props', 'busstop', 'vending', 'billboard', 'bin', 'amount', 'deal'];
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

  /* Every setting: the tab it sits in, how to read it, its default, and how to set it. */
  const city = k => ({ get: () => DB.city[k], def: () => CITY_DEFAULTS[k], set: v => setCity(k, v) });
  const DEFS = {
    props: { tab: 'city', ...city('props') }, busstop: { tab: 'city', ...city('busstop') }, vending: { tab: 'city', ...city('vending') },
    billboard: { tab: 'city', ...city('billboard') }, bin: { tab: 'city', ...city('bin') }, amount: { tab: 'city', ...city('amount') },
    deal: { tab: 'city', ...city('deal') },
    traffic: { tab: 'life', get: () => Traffic.isOn(), def: () => true, set: v => { Traffic.setOn(v); MapView.syncBar(); MapView.invalidate(); MapView.kick(); } },
    cars: { tab: 'life', ...city('cars') }, buses: { tab: 'life', ...city('buses') }, drones: { tab: 'life', ...city('drones') }, airship: { tab: 'life', ...city('airship') },
    cyclists: { tab: 'life', ...city('cyclists') }, walkers: { tab: 'life', ...city('walkers') },
    street: { tab: 'life', ...city('street') }, walk: { tab: 'life', ...city('walk') }, crowd: { tab: 'life', ...city('crowd') },
    /* the art style (0.3.22): the buildings' style for what moves and the streets, or the old one, kept on this computer */
    art: { tab: 'look', get: () => ArtStyle.style(), def: () => 'new', set: v => { ArtStyle.setStyle(v); MapView.invalidate(); MapView.kick(); } },
    light: { tab: 'look', get: () => Light.mode, def: () => 'auto', set: v => { Light.setMode(v); MapView.syncBar(); } },
    hours: { tab: 'look', get: () => [DB.city.night, DB.city.day], def: () => [CITY_DEFAULTS.night, CITY_DEFAULTS.day], set: v => { setCity('night', v[0]); setCity('day', v[1]); } },
    bubbles: { tab: 'look', get: () => MapView.bubbleMode(), def: () => 'all', set: v => { MapView.setBubbleMode(v); MapView.syncBar(); } },
    garbage: { tab: 'look', get: () => Garbage.isOn(), def: () => true, set: v => Garbage.setOn(v) },
    ghosts: { tab: 'look', get: () => Ghosts.isOn(), def: () => true, set: v => Ghosts.setOn(v) },
    lanterns: { tab: 'look', get: () => Lanterns.isOn(), def: () => true, set: v => Lanterns.setOn(v) },
    lamps: { tab: 'look', get: () => Lamps.isOn(), def: () => true, set: v => Lamps.setOn(v) },
    /* the street's shadows, and the map at rest with nobody at the PC (Traffic Too Heavy, Round 1, A1 and C1), on this computer */
    shadows: { tab: 'look', get: () => ArtMore.shadows(), def: () => true, set: v => ArtMore.setShadows(v) },
    idle: { tab: 'look', get: () => Idle.isOn(), def: () => false, set: v => Idle.setOn(v) },
    /* Quiet (0.1.91, City as My Terminal): every bubble waits in News until it is turned off */
    quiet: { tab: 'look', get: () => Hold.quiet(), def: () => false, set: v => Hold.setQuiet(v) },
    motion: { tab: 'look', get: () => Motion.mode(), def: () => Motion.dflt(), set: v => { Motion.set(v); MapView.invalidate(); MapView.kick(); } },
    caption: { tab: 'look', get: () => MapView.card().caption, def: () => MapView.CARD_DEFAULT.caption, set: v => MapView.setCard({ caption: v }) },
    cardSize: { tab: 'look', get: () => MapView.card().size, def: () => MapView.CARD_DEFAULT.size, set: v => MapView.setCard({ size: v }) },
    /* sound (0.1.78, City Sounds): the bar's choice and a volume per group, kept on this computer */
    sound: { tab: 'sound', get: () => Sound.mode(), def: () => 'all', set: v => Sound.setMode(v) },
    volCity: { tab: 'sound', get: () => Sound.vol('city'), def: () => Sound.VOL_DEF, set: v => Sound.setVol('city', v) },
    volAlerts: { tab: 'sound', get: () => Sound.vol('alerts'), def: () => Sound.VOL_DEF, set: v => Sound.setVol('alerts', v) },
    volVoices: { tab: 'sound', get: () => Sound.vol('voices'), def: () => Sound.VOL_DEF, set: v => Sound.setVol('voices', v) },
    volMusic: { tab: 'sound', get: () => Sound.vol('music'), def: () => Sound.VOL_DEF, set: v => Sound.setVol('music', v) },
    /* how often the city's own sounds come (0.2.6) */
    often: { tab: 'sound', get: () => Sound.often(), def: () => Sound.OFTEN_DEF, set: v => Sound.setOften(v) },
    rest: { tab: 'projects', ...city('rest') }, away: { tab: 'projects', ...city('away') },
    explorer: { tab: 'links', get: () => explorerLinks(), def: () => false, set: v => { try { localStorage.setItem(EXPLORER_KEY, v ? '1' : '0'); } catch (e) { /* this visit only */ } if (FullView.isOpen()) FullView.render(); } },
    /* where Wizard it opens the decision wizard (0.1.55): empty for the hosted one, or your own copy's address */
    wizard: { tab: 'links', get: () => wizardSetting(), def: () => '', set: v => { try { if (v) localStorage.setItem(WIZARD_KEY, v); else localStorage.removeItem(WIZARD_KEY); } catch (e) { /* this visit only */ } } },
    /* and whether it opens a round in the installed wizard app or in a tab (0.1.66) */
    wizardOpen: { tab: 'links', get: () => wizardOpens(), def: () => 'app', set: v => { try { if (v === 'tab') localStorage.setItem(WIZARD_OPEN_KEY, 'tab'); else localStorage.removeItem(WIZARD_OPEN_KEY); } catch (e) { /* this visit only */ } } },
    /* which tiles Open in Claude shows: T3 and Claude, T3 only or Claude only (0.1.87, T3 Connection, A3) */
    tiles: { tab: 'links', get: () => T3.tiles(), def: () => 'both', set: v => T3.setTiles(v) },
    /* whether ticking a task settles its T3 threads (0.1.98) */
    t3Settle: { tab: 'links', get: () => T3.settles(), def: () => true, set: v => T3.setSettles(v) },
    /* whether a newer setup that came with the city is taken and run by the T3 watcher itself: off until you allow it */
    setupsUpdate: { tab: 'links', get: () => Setups.auto(), def: () => false, set: v => Setups.setAuto(v) },
    /* T3 at work (0.2.9): how a task Claude works on in T3 moves */
    t3Mark: { tab: 't3', get: () => T3.look().mark, def: () => T3.LOOK_DEF.mark, set: v => T3.setLook('mark', v) },
    t3Task: { tab: 't3', get: () => T3.look().task, def: () => T3.LOOK_DEF.task, set: v => T3.setLook('task', v) },
    t3Drones: { tab: 't3', get: () => T3.look().drones, def: () => T3.LOOK_DEF.drones, set: v => T3.setLook('drones', v) },
    t3Now: { tab: 't3', get: () => T3.look().now, def: () => T3.LOOK_DEF.now, set: v => T3.setLook('now', v) },
    /* the most tasks a building's leader takes by itself (75-oneclick.js): it travels with the city, as the tasks do */
    oneMost: { tab: 't3', get: () => DB.city.oneMost, def: () => ONE_MOST.def, set: v => { DB.city.oneMost = v; persistSoon(); } },
  };
  const changedFromDefault = k => !same(DEFS[k].get(), DEFS[k].def());
  function setCity(k, v) {
    if (same(DB.city[k], v)) return;
    if (k === 'away') noteAway(v);
    DB.city[k] = v;
    persistSoon();
    if (LIFE.includes(k)) Traffic.reset();
    if (k === 'night' || k === 'day') { Light.update(); MapView.syncBar(); }
    if (k === 'rest' || k === 'away') { Bubble.refresh(); Menu.refresh(); if (FullView.isOpen()) FullView.render(); }
    MapView.invalidate();
  }
  function set(k, v) { DEFS[k].set(v); refresh(); }

  /* ---------- the panel ---------- */
  let ui = (() => { try { const v = JSON.parse(localStorage.getItem(UI_KEY) || 'null'); return v && typeof v === 'object' ? v : {}; } catch (e) { return {}; } })();
  if (!TABS.some(t => t.id === ui.tab)) ui.tab = 'city';
  if (!ui.scroll || typeof ui.scroll !== 'object') ui.scroll = {};
  const writeUi = () => { try { localStorage.setItem(UI_KEY, JSON.stringify({ tab: ui.tab, scroll: ui.scroll })); } catch (e) { /* this visit only */ } };
  const saveUi = debounce(writeUi, 250);
  const isOpen = () => !$('#settings').hidden;
  /* The control that opened Settings, the map's gear or the side bar's button, gets the focus back when it closes, in
     view (UX inspection, X3, F11.13); the side bar's button when nothing outside had the focus. */
  let opener = null;
  function open(tab) {
    if (!isOpen()) { const a = document.activeElement; opener = a && !$('#settings').contains(a) ? placeOf(a) : null; }
    if (tab) ui.tab = tab;
    if (typeof Reports !== 'undefined') Reports.close(false);   // the three share the side bar; All tasks is on the map (0.1.64)
    if (typeof Leaders !== 'undefined') Leaders.close(false);
    Menu.toggleDrawer(true);
    $('#sbLists').hidden = true; $('#settings').hidden = false;
    $('#menu').classList.add('in-settings');
    showTab(ui.tab);
    refresh();
    saveUi();
    const btn = $('#setTabs [aria-selected="true"]'); if (btn) btn.focus({ preventScroll: true });
  }
  function close(refocus = true) {
    if (!isOpen()) return false;
    MapView.setEditing(false);
    rememberScroll();
    $('#settings').hidden = true; Menu.listsBack();
    $('#menu').classList.remove('in-settings');
    saveUi();
    const o = opener; opener = null;
    if (refocus && !backTo(o)) $('#btnOpenSettings').focus({ preventScroll: true });
    return true;
  }
  const toggle = () => { if (isOpen()) close(); else open(); };
  function rememberScroll() { ui.scroll[ui.tab] = $('#menu').scrollTop; }
  function showTab(id) {
    if (isOpen() && id !== ui.tab) rememberScroll();
    ui.tab = id;
    for (const b of $$('#setTabs .set-tab')) { const on = b.dataset.tab === id; b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1; }
    for (const pg of $$('#setBody .set-page')) pg.hidden = pg.dataset.tab !== id;
    $('#setTabName').textContent = TABS.find(t => t.id === id).label;
    writeUi();
    $('#btnTabReset').hidden = !TAB_RESET[id];
    $('#menu').scrollTop = ui.scroll[id] || 0;
    if (id === 'saving') { StorageUse.render(); if (typeof Sync !== 'undefined') Sync.render(); }
    saveUi();
  }

  /* ---------- the controls ---------- */
  /* A row of choices as one dropdown (UX inspection, F11.4, his notes: "make it drop down", and on its mock "when there
     are icons, show the icons in the drop down"): a button showing what is picked, with its icon, and under it, opened,
     every choice with its icon, the picked one marked; the arrow keys move, Enter or a click picks, Esc or a click
     elsewhere closes. Until 0.3.17 a row of the bar's buttons, the picked one barely set apart. Redrawn on every
     refresh, it stays open while it was, and keeps the keyboard's place. */
  const openRows = new Set();
  const choiceRow = (box, options, current, onPick) => {
    const a = document.activeElement, had = box.contains(a) ? (a.classList.contains('set-dd') ? 'dd' : a.dataset.value) : null;
    const id = box.id, cur = options.find(o => same(o.value, current)) || options[0];
    const list = h('div', { class: 'set-dd-list', role: 'listbox', 'aria-label': box.getAttribute('aria-label') || '', hidden: !openRows.has(id) });
    const dd = h('button', { class: 'btn set-dd', type: 'button', 'aria-haspopup': 'listbox', 'aria-expanded': String(openRows.has(id)), title: cur.hint || cur.label,
      onclick: () => { if (openRows.has(id)) shut(false); else { openRows.add(id); list.hidden = false; dd.setAttribute('aria-expanded', 'true'); (list.querySelector('[aria-pressed="true"]') || list.querySelector('.set-choice')).focus(); } } },
      cur.icon ? h('span', { class: 'set-dd-ic', 'aria-hidden': 'true', html: iconSvg(cur.icon, 14) }) : null, h('span', { class: 'set-dd-label' }, cur.label),
      h('span', { class: 'set-dd-caret', 'aria-hidden': 'true' }, '\u25BE'));
    const shut = refocus => { openRows.delete(id); list.hidden = true; dd.setAttribute('aria-expanded', 'false'); if (refocus) dd.focus(); };
    list.append(...options.map(o => h('button', { class: 'btn set-choice', type: 'button', role: 'option', 'data-value': o.value, 'aria-pressed': String(same(o.value, current)),
      'aria-selected': String(same(o.value, current)), title: o.hint || o.label, onclick: () => { shut(true); onPick(o.value); } },
      o.icon ? h('span', { 'aria-hidden': 'true', html: iconSvg(o.icon, 14) }) : null, h('span', null, o.label))));
    list.addEventListener('keydown', e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); shut(true); } });
    arrowKeys(list, '.set-choice');
    box.replaceChildren(dd, list);
    if (had === 'dd') dd.focus();
    else if (had != null) { const b = list.querySelector(`[data-value="${had}"]`); if (b && !list.hidden) b.focus(); else dd.focus(); }
  };
  /* a click outside an open dropdown closes it */
  document.addEventListener('pointerdown', e => {
    for (const id of [...openRows]) {
      const box = document.getElementById(id); if (!box || box.contains(e.target)) continue;
      openRows.delete(id); const l = box.querySelector('.set-dd-list'), d = box.querySelector('.set-dd');
      if (l) l.hidden = true; if (d) d.setAttribute('aria-expanded', 'false');
    }
  }, true);
  /* The short lines (F11.7), each by the start of its note; the whole note opens under the ? beside it. */
  const NOTE_SHORT = [
    ['Everything that moves.', 'Everything that moves on the streets.'],
    ['New draws the people', 'What moves, and the streets, in the buildings\u2019 style.'],
    ["Auto's hours.", 'When Auto turns to night and to day.'],
    ['Litter round buildings', 'Litter round buildings left alone.'],
    ['Overdue tasks, and the next task', 'Overdue and behind tasks, as ghosts round their blocks.'],
    ['Each task you finish floats', 'The tasks you finish, as lanterns until the next day.'],
    ['A lamp by each building', 'A lamp for what a building finished.'],
    ['The small shadows on the ground', 'The small shadows on the street.'],
    ['With no mouse or key used', 'The map holds still while nobody is at this PC.'],
    ['Bubbles that would open by themselves', 'News waits in News while it is on.'],
    ["The city's 32 colors", 'The palette, for image tools.'],
    ['Sound starts with your first click', 'Starts with your first click, tap or key.'],
    ["For the city's own sounds", 'How often the street\u2019s sounds come.'],
    ["The city's hum", 'The hum, the buildings at work and the street.'],
    ['Claude Code finishing', 'Claude Code, the garbage\u2019s alarms and your tasks.'],
    ['No yellow or red from urgency', 'No red or yellow until that day; due dates still count.'],
    ['Opens C:', 'Tries a folder link.'],
    ["Wizard it opens a task's round", 'Where Wizard it opens a task\u2019s round.'],
    ['Leave it empty for the hosted wizard', 'Empty for the hosted wizard, or an address of your own.'],
    ['A bubble over a building while Claude Code works', 'A bubble over a building while Claude Code works there.'],
    ["Open in Claude's T3 tile", 'Open in Claude\u2019s T3 tile sends a task to T3 Code.'],
    ['The T3 watcher settles them', 'Ticking a task settles its T3 threads.'],
    ['The helper answers', 'Tries the T3 link.'],
    ['When a newer Claude Code or T3 setup comes', 'A newer setup is taken from your repository and run.'],
    ['While Claude works on a task in T3', 'A task Claude works on in T3 moves, as below.'],
    ["Two of Claude's drones", 'Claude\u2019s drones round the T3 mark.'],
    ['A Working now group', 'A Working now group at the top of a building\u2019s tasks.'],
    ['When you press Take it from here', 'How many open tasks it picks by itself.'],
  ];
  const DAYS = [[6, 'Sat'], [0, 'Sun'], [1, 'Mon'], [2, 'Tue'], [3, 'Wed'], [4, 'Thu'], [5, 'Fri']];   // weeks run Saturday to Friday
  const MOTIONS = [{ value: 'full', label: 'Full' }, { value: 'saver', label: 'Saver', hint: 'Saver: smoother on battery, at most 30 frames a second' }, { value: 'still', label: 'Still', hint: 'Nothing moves' }];
  const SIZES = [{ value: 'screen', label: 'As on screen' }, { value: 'double', label: 'Doubled' }];
  const WIZARD_OPENS = [{ value: 'app', label: 'Wizard app', hint: 'The installed Decision Wizard app, from any browser' }, { value: 'tab', label: 'Browser tab', hint: 'A tab in this browser' }];
  /* the sliders' value in words beside the number: Normal at today's counts (UX inspection, F11.8) */
  const times = v => (Math.round(v * 100) / 100) + 'x' + (v === 1 ? ', normal' : v < 1 ? ', fewer' : ', more');
  const pct = v => Math.round(v * 100) + '%';
  const SOUND_NOTES = { all: 'Every sound the city makes.', events: "Tasks, alerts, voices and the street party; the city's own hum, street life and cleanup stay quiet.", off: 'The city makes no sound.' };
  const OFTEN_NOTES = {
    often: 'A car, a honk, the bus, a drone or a bell about every 2 seconds by day, and every 4 to 5 at night.',
    sometimes: 'A car, a honk, the bus, a drone or a bell about every 4 to 5 seconds by day, and every 8 to 10 at night.',
    seldom: 'A car, a honk, the bus, a drone or a bell about every 9 seconds by day, and every 16 to 20 at night.' };
  function slider(id, key) {
    const inp = $('#' + id);
    Object.assign(inp, { min: AMOUNTS.min, max: AMOUNTS.max, step: AMOUNTS.step });
    inp.addEventListener('input', () => { set(key, +inp.value); });
  }
  function check(id, key) { $('#' + id).addEventListener('change', e => set(key, e.target.checked)); }

  function init() {
    $('#setBack').innerHTML = iconSvg('back', 18);
    $('#setHelpBtn').innerHTML = iconSvg('help', 14);
    $('#sbGearIcon').innerHTML = iconSvg('gear', 16);
    $('#sbGearIcon').style.display = 'inline-flex';
    $('#setTabs').replaceChildren(...TABS.map(t => h('button', { class: 'set-tab', type: 'button', role: 'tab', 'data-tab': t.id, 'aria-label': t.label, title: t.label,
      onclick: () => showTab(t.id) }, h('span', { class: 'set-tab-ic', 'aria-hidden': 'true', html: iconSvg(t.icon, 18, t.accent) }), h('span', { class: 'set-tab-name' }, t.label))));
    $('#setTabs').addEventListener('keydown', e => {
      const k = TABS.findIndex(t => t.id === ui.tab);
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        const next = TABS[(k + (e.key === 'ArrowRight' ? 1 : TABS.length - 1)) % TABS.length].id;
        showTab(next); $('#setTabs [aria-selected="true"]').focus();
      }
    });
    $('#setTabs').after(h('p', { id: 'setTabName', class: 'set-tab-title', 'aria-hidden': 'true' }));
    /* Settings' head, its tabs and the tab's name stay at the top while a long tab scrolls, on the side bar's own
       panel so nothing shows behind them (UX inspection, F11.6, his note: "I see scrolled elements behind it"); the
       controls guide comes under them */
    const top = h('div', { class: 'set-top' }), head = $('#settings .set-head');
    head.before(top); top.append(head, $('#setTabs'), $('#setTabName'));
    /* F11.7: one short line per setting, the rest behind a small ?, which opens it in place; a note that holds a
       control (Get the setup) stays whole, so the control is never behind the ? */
    for (const n of $$('#setBody .set-page .note')) {
      const t = n.textContent.replace(/\s+/g, ' ').trim(), m = NOTE_SHORT.find(([k]) => t.startsWith(k));
      if (!m || n.querySelector('button, a[href], input, select, textarea')) continue;
      const full = h('span', { class: 'set-full', hidden: true }, ...n.childNodes), short = h('span', { class: 'set-short' }, m[1] + ' ');
      const more = h('button', { class: 'set-more', type: 'button', 'aria-expanded': 'false', 'aria-label': 'More about this', title: t,
        onclick: () => { const open = full.hidden; full.hidden = !open; short.hidden = open; more.setAttribute('aria-expanded', String(open)); } }, '?');
      n.replaceChildren(short, full, more);
    }
    for (const pg of $$('#setBody .set-page')) pg.setAttribute('aria-label', TABS.find(t => t.id === pg.dataset.tab).label);
    $('#setBack').addEventListener('click', close);
    $('#btnOpenSettings').addEventListener('click', () => open());
    $('#setHelpBtn').addEventListener('click', () => showHelp(!!$('#setHelp').hidden));
    $('#menu').addEventListener('scroll', () => { if (isOpen()) { rememberScroll(); saveUi(); } }, { passive: true });

    /* City */
    $('#btnEditCity').addEventListener('click', () => { MapView.setEditing(!MapView.editing()); refresh(); });
    check('optProps', 'props');
    for (const k of ['busstop', 'vending', 'billboard', 'bin']) check('opt' + k[0].toUpperCase() + k.slice(1), k);
    slider('optAmount', 'amount');
    $('#btnDeal').addEventListener('click', () => set('deal', DB.city.deal + 1));
    /* Life */
    check('optTraffic', 'traffic');
    for (const k of ['cars', 'buses', 'drones', 'airship', 'cyclists', 'walkers']) check('opt' + k[0].toUpperCase() + k.slice(1), k);
    slider('optStreet', 'street'); slider('optWalk', 'walk');
    $('#optCrowds').addEventListener('change', e => set('crowd', e.target.value));
    /* Look */
    const hoursIn = () => { const n = $('#optNight').value, d = $('#optDay').value; if (/^\d\d:\d\d$/.test(n) && /^\d\d:\d\d$/.test(d)) set('hours', [n, d]); };
    $('#optNight').addEventListener('change', hoursIn); $('#optDay').addEventListener('change', hoursIn);
    $('#optCaption').addEventListener('change', e => set('caption', e.target.checked));
    check('optGarbage', 'garbage');
    check('optGhosts', 'ghosts');
    check('optLanterns', 'lanterns');
    check('optLamps', 'lamps');
    check('optShadows', 'shadows');
    check('optIdle', 'idle');
    check('optQuiet', 'quiet');
    /* Sound */
    for (const [id, key] of [['optVolCity', 'volCity'], ['optVolAlerts', 'volAlerts'], ['optVolVoices', 'volVoices'], ['optVolMusic', 'volMusic']]) {
      const inp = $('#' + id);
      Object.assign(inp, { min: 0, max: 1, step: 0.05 });
      inp.addEventListener('input', () => set(key, +inp.value));
    }
    $('#btnPalette').addEventListener('click', () => paletteCanvas().toBlob(blob => {
      if (!blob) return;
      downloadBlob(blob, 'nullovation-city-palette.png');
      toast('Palette saved: 32 colors as 8 px swatches.');
    }, 'image/png'));
    /* Projects */
    $('#optAway').addEventListener('change', e => set('away', parseYmd(e.target.value) != null ? e.target.value : ''));
    $('#btnAwayClear').addEventListener('click', () => set('away', ''));
    /* Links */
    check('optExplorer', 'explorer');
    check('optT3Settle', 't3Settle');
    check('optSetupsUpdate', 'setupsUpdate');
    /* T3 */
    check('optT3Drones', 't3Drones');
    check('optT3Now', 't3Now');
    Object.assign($('#optOneMost'), { min: ONE_MOST.min, max: ONE_MOST.max, step: 1 });
    $('#optOneMost').addEventListener('input', e => set('oneMost', +e.target.value));
    $('#optWizard').placeholder = WIZARD_HOSTED;
    $('#optWizard').addEventListener('change', e => {
      const v = e.target.value.trim();
      if (v && !/^(https?|file):\/\//i.test(v)) { toast('The wizard\'s address starts with https://, or file:// for a copy on this computer.', 'error'); e.target.value = wizardSetting(); return; }
      set('wizard', v);
    });
    $('#btnFolderSetup').addEventListener('click', () => {
      downloadBlob(new Blob([FOLDER_SETUP_PS1], { type: 'text/plain' }), 'nullovation-folder-links.ps1');
      toast('Saved nullovation-folder-links.ps1. Right-click it, choose Run with PowerShell, then turn on the setting.');
    });
    $('#btnFolderTest').addEventListener('click', () => {
      const a = h('a', { href: explorerHref('C:\\Windows') });
      document.body.append(a); a.click(); a.remove();
      toast('Opening C:\\Windows through a folder link. If nothing opens, the setup has not run on this PC.');
    });
    $('#btnT3Setup').addEventListener('click', () => Setups.get('t3'));
    $('#btnT3Test').addEventListener('click', () => T3.test());
    $('#btnClaudeSetup').addEventListener('click', () => Setups.get('claude'));
    /* Resets */
    $('#btnTabReset').addEventListener('click', () => resetTab(ui.tab));
    $('#btnResetAll').addEventListener('click', async () => {
      const ok = await Confirm.ask({ title: 'Reset all settings?', body: 'Every setting goes back to its default, in the city and on this computer. Your projects, the map, and the parks you picked stay as they are.', confirm: 'Reset all settings', danger: true });
      if (ok) for (const t of TABS) resetTab(t.id);
    });
    showTab(ui.tab);
    refresh();
  }
  /* What each tab's Reset to defaults puts back. The Saving tab holds connections, not preferences, so it has none. */
  const TAB_RESET = {
    city: () => { for (const k of PROPS_KEYS) DEFS[k].set(DEFS[k].def()); },
    life: () => { DEFS.traffic.set(true); for (const k of LIFE) DEFS[k].set(DEFS[k].def()); },
    look: () => { for (const k of ['art', 'light', 'hours', 'bubbles', 'garbage', 'ghosts', 'lanterns', 'lamps', 'shadows', 'idle', 'quiet', 'caption', 'cardSize']) DEFS[k].set(DEFS[k].def()); Motion.set(null); MapView.invalidate(); MapView.kick(); },
    sound: () => { for (const k of ['sound', 'often', 'volCity', 'volAlerts', 'volVoices', 'volMusic']) DEFS[k].set(DEFS[k].def()); },
    projects: () => { DEFS.rest.set([]); DEFS.away.set(''); },
    links: () => { DEFS.explorer.set(false); DEFS.wizard.set(''); DEFS.wizardOpen.set('app'); DEFS.tiles.set('both'); DEFS.t3Settle.set(true); DEFS.setupsUpdate.set(false); },
    t3: () => { for (const k of ['t3Mark', 't3Task', 't3Drones', 't3Now', 'oneMost']) DEFS[k].set(DEFS[k].def()); },
  };
  /* The controls guide, shown or hidden; the ? key opens Settings on it (UX inspection, F1.3: nothing on a first visit
     pointed to it, and "? all keys" by the bar now does). */
  function showHelp(show = true) {
    const box = $('#setHelp'); if (!box) return;
    box.hidden = !show; $('#setHelpBtn').setAttribute('aria-expanded', String(show));
    if (show) { box.scrollIntoView({ block: 'start' }); $('#setHelpBtn').focus({ preventScroll: true }); }
  }
  function openHelp() { if (!isOpen()) open(); showHelp(true); }
  /* Reset to defaults says what it did, with Undo, which puts the tab back as it was (UX inspection, F11.12): it acted
     at once and said nothing, so a misclick lost hand-set hours, rest days or volumes. */
  function resetTab(id) {
    if (!TAB_RESET[id]) return;
    const was = Object.entries(DEFS).filter(([, d]) => d.tab === id && d.get).map(([k, d]) => [k, d.get()]).filter(([, v]) => v !== undefined).map(([k, v]) => [k, JSON.parse(JSON.stringify(v))]);
    TAB_RESET[id](); refresh();
    const name = (TABS.find(t => t.id === id) || {}).label || 'The tab';
    toast(name + ' is back to its defaults.', '', { label: 'Undo', run: () => { for (const [k, v] of was) DEFS[k].set(v); refresh(); toast(name + ' is as it was.'); } });
  }
  /* Edit City on a narrow window (UX inspection, F11.2): the drawer closes, so its bar and arrows show over the map,
     and comes back on Settings after Done; it stayed open over them. */
  let editFromDrawer = false;
  function editingChanged(on) {
    if (on && narrowScreen() && $('#menu').classList.contains('open')) { editFromDrawer = true; Menu.closeDrawer(); }
    else if (!on && editFromDrawer) { editFromDrawer = false; if (isOpen()) Menu.toggleDrawer(true); }
    refresh();
  }

  /* Puts every control in step with the values, and the dots on what differs from its default. */
  function refresh() {
    if (!$('#setTabs') || !$('#setTabs').children.length) return;
    const c = DB.city;
    $('#mapSize').textContent = WORLD.NU + ' by ' + WORLD.NV + ' plots';
    $('#btnEditCity').textContent = MapView.editing() ? 'Done editing' : 'Edit City';
    $('#btnEditCity').setAttribute('aria-pressed', String(MapView.editing()));
    $('#optProps').checked = c.props;
    for (const k of ['busstop', 'vending', 'billboard', 'bin']) { const el = $('#opt' + k[0].toUpperCase() + k.slice(1)); el.checked = c[k]; el.disabled = !c.props; }
    $('#optAmount').value = c.amount; $('#optAmountOut').textContent = times(c.amount); $('#optAmount').disabled = !c.props;
    $('#btnDeal').disabled = !c.props;
    $('#optTraffic').checked = Traffic.isOn();
    /* Traffic off greys out what only shows with it, as Street props does its parts (UX inspection, F11.17) */
    const moving = Traffic.isOn();
    for (const k of ['cars', 'buses', 'drones', 'airship', 'cyclists', 'walkers']) { const el = $('#opt' + k[0].toUpperCase() + k.slice(1)); el.checked = c[k]; el.disabled = !moving; }
    for (const id of ['optStreet', 'optWalk', 'optCrowds']) $('#' + id).disabled = !moving;
    $('#optStreet').value = c.street; $('#optStreetOut').textContent = times(c.street);
    $('#optWalk').value = c.walk; $('#optWalkOut').textContent = times(c.walk);
    $('#optCrowds').value = c.crowd;
    choiceRow($('#optArt'), ArtStyle.OPTIONS, ArtStyle.style(), v => set('art', v));
    choiceRow($('#optLight'), MapView.lightOptions(), Light.mode, v => set('light', v));
    if (document.activeElement !== $('#optNight')) $('#optNight').value = c.night;
    if (document.activeElement !== $('#optDay')) $('#optDay').value = c.day;
    choiceRow($('#optBubbles'), MapView.bubbleOptions(), MapView.bubbleMode(), v => set('bubbles', v));
    choiceRow($('#optMotion'), MOTIONS, Motion.mode(), v => set('motion', v));
    $('#motionNote').textContent = { full: 'Everything moves.', saver: 'Saver: smoother on battery, drawn at most 30 times a second.', still: 'Nothing moves: no traffic, and every building and park on its first frame.' }[Motion.mode()]
      + (Motion.dflt() === 'still' ? ' This computer asks for reduced motion, so Still is the default.' : '');
    $('#optCaption').checked = MapView.card().caption;
    $('#optGarbage').checked = Garbage.isOn();
    $('#optGhosts').checked = Ghosts.isOn();
    $('#optLanterns').checked = Lanterns.isOn();
    $('#optLamps').checked = Lamps.isOn();
    $('#optShadows').checked = ArtMore.shadows();
    /* resting while away: only where the browser can say so; its switch follows Chrome's answer, which comes a moment later */
    for (const id of ['idleRow', 'idleNote']) $('#' + id).hidden = !Idle.can;
    $('#optIdle').checked = Idle.isOn(); $('#idleRefused').hidden = !Idle.can || !Idle.refused();
    $('#optQuiet').checked = Hold.quiet();
    choiceRow($('#optCardSize'), SIZES, MapView.card().size, v => set('cardSize', v));
    choiceRow($('#optSound'), Sound.OPTIONS, Sound.mode(), v => set('sound', v));
    $('#soundNote').textContent = SOUND_NOTES[Sound.mode()];
    choiceRow($('#optOften'), Sound.OFTEN_OPTIONS, Sound.often(), v => set('often', v));
    for (const b of $$('#optOften .set-choice, #optOften .set-dd')) b.disabled = Sound.mode() !== 'all';   // the city's own sounds only, which Events only leaves out
    $('#oftenNote').textContent = Sound.mode() !== 'all' ? 'Pick All sounds to set how often.' : OFTEN_NOTES[Sound.often()];   // what unlocks it (F11.18)
    $('#volNote').hidden = Sound.mode() === 'all';
    $('#volNote').textContent = Sound.mode() === 'off' ? 'Pick Events only or All sounds to set these.' : 'Pick All sounds to set City sounds.';
    for (const [id, g] of [['optVolCity', 'city'], ['optVolAlerts', 'alerts'], ['optVolVoices', 'voices'], ['optVolMusic', 'music']]) {
      if (document.activeElement !== $('#' + id)) $('#' + id).value = Sound.vol(g);
      $('#' + id + 'Out').textContent = pct(Sound.vol(g));
      $('#' + id).disabled = Sound.mode() === 'off' || (g === 'city' && Sound.mode() !== 'all');   // Events only leaves the city out
    }
    const dayFocus = $('#optRest').contains(document.activeElement) ? document.activeElement.dataset.day : null;
    $('#optRest').replaceChildren(...DAYS.map(([d, name]) => h('button', { class: 'btn set-day', type: 'button', 'aria-pressed': String(c.rest.includes(d)), 'data-day': d,
      title: c.rest.includes(d) ? name + ': a rest day' : name + ': counts', onclick: () => { const r = DB.city.rest; set('rest', r.includes(d) ? r.filter(x => x !== d) : [...r, d].sort()); } }, name)));
    if (dayFocus != null) $(`#optRest [data-day="${dayFocus}"]`).focus();
    if (document.activeElement !== $('#optAway')) $('#optAway').value = c.away;
    $('#btnAwayClear').disabled = !c.away;
    $('#optExplorer').checked = explorerLinks();
    if (document.activeElement !== $('#optWizard')) $('#optWizard').value = wizardSetting();
    choiceRow($('#optWizardOpen'), WIZARD_OPENS, wizardOpens(), v => set('wizardOpen', v));
    choiceRow($('#optTiles'), T3.TILES, T3.tiles(), v => set('tiles', v));
    $('#t3Watch').textContent = T3.watchWords();                   // the watcher (0.1.93, T3 Connection Research, Round 2, W2)
    $('#optT3Settle').checked = T3.settles();
    $('#optSetupsUpdate').checked = Setups.auto();
    const sn = $('#setupsNote'); sn.textContent = Setups.autoNote(); sn.hidden = !sn.textContent;   // what stands in the switch's way
    $('#tilesNote').textContent = T3.TILE_NOTES[T3.tiles()];
    const L = T3.look();                                            // T3 at work (0.2.9)
    choiceRow($('#optT3Mark'), T3.MARKS, L.mark, v => set('t3Mark', v));
    choiceRow($('#optT3Task'), T3.TASK_LOOKS, L.task, v => set('t3Task', v));
    $('#optT3Drones').checked = L.drones;
    $('#optT3Now').checked = L.now;
    $('#optOneMost').value = c.oneMost; $('#optOneMostOut').textContent = c.oneMost;
    $('#t3Sample').replaceChildren(T3.sample());
    if (!$('#cafeSetBox').contains(document.activeElement)) $('#cafeSetBox').replaceChildren(...Cafe.settingsRows());   // the cafe's talk: when Claude writes it, and on what
    /* the dots */
    const tabs = new Set();
    for (const row of $$('#setBody [data-set]')) {
      const k = row.dataset.set, on = changedFromDefault(k);
      row.classList.toggle('changed', on);
      if (on) tabs.add(DEFS[k].tab);
    }
    for (const b of $$('#setTabs .set-tab')) b.classList.toggle('changed', tabs.has(b.dataset.tab));
    $('#btnResetAll').disabled = !Object.keys(DEFS).some(changedFromDefault);
    if (ui.tab === 'saving') StorageUse.render();
  }

  /* Storage use: the city, everything this site keeps here against what the browser allows, and the small settings' box
     of 5 MB, which every page of the same address shares. Until 1.0.17 the city was in that box too, and the Decision
     Wizard's rounds filled it. */
  const StorageUse = (() => {
    const LIMIT = 5 * 1024 * 1024;                     // the characters a browser keeps per address in localStorage
    const kb = n => n < 1024 * 1024 ? Math.max(1, Math.round(n / 1024)) + ' KB' : n < 1024 ** 3 ? (n / 1024 / 1024).toFixed(1) + ' MB' : Math.round(n / 1024 ** 3) + ' GB';
    function box() {
      let own = 0, others = 0;
      try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i), n = k.length + (localStorage.getItem(k) || '').length; if (k.startsWith('nullovation-city')) own += n; else others += n; } } catch (e) { /* none */ }
      return { own, others };
    }
    let site = null;
    async function estimate() {
      try { if (navigator.storage && navigator.storage.estimate) { const e = await navigator.storage.estimate(); site = { usage: e.usage || 0, quota: e.quota || 0 }; } } catch (e) { site = null; }
      render(false);
    }
    const line = (...kids) => h('p', { class: 'save-status storage-line' }, ...kids);
    const bad = text => h('p', { class: 'save-status bad' }, text);
    function render(ask = true) {
      const el = $('#storageBox');
      if (!el) return;
      const { own, others } = box(), pct = Math.min(100, Math.round((own + others) / LIMIT * 100)), tone = pct >= 80 ? 'bad' : pct >= 60 ? 'soon' : '';
      const b = n => h('b', null, kb(n));
      el.replaceChildren(...[
        line('The city: ', b(Store.size()), ', without its pictures'),
        site ? line('Everything this site keeps here: ', b(site.usage), site.quota ? ', of ' + kb(site.quota) + ' this browser allows' : '') : null,
        site && site.quota && site.usage / site.quota >= 0.8 ? bad('This browser is nearly out of room. Free some disk space, and export a backup.') : null,
        line('Small settings: ', b(own), ...(others > 1024 ? [', in a box of 5 MB shared with this site\'s other pages, such as the Decision Wizard: ', b(others)] : [', of the 5 MB a site gets for them'])),
        h('div', { class: 'bar storage-bar ' + tone, role: 'meter', 'aria-valuemin': 0, 'aria-valuemax': 100, 'aria-valuenow': pct, 'aria-label': 'The small settings\' box used' }, h('i', { style: 'width:' + pct + '%' })),
        tone === 'bad' ? bad('That box is nearly full. The city is safe outside it, but its small settings and the other pages may stop being kept.') : null].filter(Boolean));
      if (ask) estimate();
    }
    return { render, used: () => Store.size() + box().own };
  })();

  return { init, open, close, toggle, isOpen, refresh, editingChanged, openHelp, showTab, tab: () => ui.tab, resetTab, set, changed: changedFromDefault, storageUsed: () => StorageUse.used() };
})();
