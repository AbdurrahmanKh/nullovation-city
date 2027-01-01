(async function boot() {
  let saved;
  try { saved = await Store.load(); } catch (e) {
    /* The city is in this browser and could not be read: say so, and never start a new one in its place (1.0.17). */
    document.body.replaceChildren(h('main', { class: 'no-city', role: 'alert' }, h('h1', null, 'The city could not be opened'),
      h('p', null, 'Your city is still in this browser, but the browser did not let the page read it. Close the other tabs of the city, then reload.'),
      h('button', { class: 'btn btn-accent', type: 'button', onclick: () => location.reload() }, 'Reload')));
    return;
  }
  /* Before version 3 the crowd size was kept in this browser; it moves into the city once, so nothing changes. */
  const oldCrowd = (() => { try { return localStorage.getItem('nullovation-city:crowds'); } catch (e) { return null; } })();
  if (saved && Array.isArray(saved.projects)) {
    setWorld(worldFrom(saved));
    DB = { app: 'nullovation-city', version: 3, world: worldState(), city: sanitizeCity(saved.city, oldCrowd), leaders: sanitizeLeaders(saved.leaders), projects: sanitizeProjects(saved.projects).map(x => x.p) };
    tidyLeaders();
    Leaders.seat();                                        // Gus, Proxima and Quill seated as leaders, once (0.2.15)
    makeAllCopies();                                       // every copy a schedule owes, the days the city was closed too (0.3.31)
    archiveDueTasks();                                     // done tasks past their 7 days go to the archive (A2a, D1)
    logOverdue();                                          // a task gone overdue, a line in Activity (0.1.69)
    saveCity();
  } else {
    DB = { app: 'nullovation-city', version: 3, world: worldState(), city: sanitizeCity(null, oldCrowd), leaders: [], projects: seedProjects() };
    DB.projects.forEach(backfillActivity);   // seeds start with their history, like saved projects do
    Leaders.seat();                          // a new city starts with Gus, Proxima and Quill (0.2.15)
    saveCity();
  }
  Store.keep();                                            // the browser asked to keep the city when its disk runs low (1.0.17)

  Menu.init();
  Leaders.init();
  Bubble.init();
  MapView.init();
  Sound.init();                                            // the Sound button, and audio from the first click (0.1.78)
  Settings.init();
  Reports.init();
  AllTasks.init();
  Garbage.refresh();                                       // the garbage already lying there, with no truck
  Lanterns.init();                                         // the tasks finished today, up over their buildings
  tidySpecials();                                          // a special building keeps to the map
  Cafe.init();                                             // the Nullovation Cafe: its breaks
  $('#btnSpecial').addEventListener('click', () => Cafe.openList());
  Gus.init();                                              // the Garbage Man, and his first word of the day
  Proxima.init();                                          // the Productivity Inspector: a weekly or monthly report, after Gus
  Usage.init();                                            // how much of Claude is used: the gauge, and what Proxima says of it (1.0.18)
  News.init();                                             // the leaders' news, after Gus and Proxima (0.1.59); it starts below
  QuillScreen.init();                                      // Rounds, beside Status brief: the rounds that wait for you
  Walkers.init();                                          // the walkers on the panels (1.0.11)
  Menu.refresh();                                          // the side bar's tiny buildings need the map's ground art

  const ui = Store.loadUi();
  const c = ui && ui.cam;
  if (c && [c.x, c.y, c.z].every(n => typeof n === 'number' && isFinite(n))) MapView.setCam(c);
  else MapView.frameAll();

  for (const p of DB.projects) if (p.art.has) Art.load(p.id);
  const portraits = Leaders.loadAll();                     // the leaders' portraits, from the art store
  // the generic buildings and the lot scenes, decoded once, a few at a time so the page stays responsive
  (async () => {
    const jobs = [...GENERICS.map(g => ['g:' + g.id, g.url]), ...SPECIALS.map(g => ['g:' + g.id, g.url]), ...LOTS.map(l => ['lot:' + l.id, l.url]),
      ...PROPS.flatMap(p => [['prop:' + p.id + ':front', p.front], ['prop:' + p.id + ':back', p.back]])];
    for (const [key, url] of jobs) {
      try { await Art.set(key, ArtMore.artUrl(key, url)); } catch (e) {}   // a park or generic redrawn for the new art (0.3.28)
      await new Promise(r => setTimeout(r, 0));
    }
    Menu.refresh();                                        // the side bar's tiny buildings, now with their real art
  })();
  AppInstall.init();                                       // Install, in Settings, Saving (0.1.67)
  DataFile.init();
  Backups.init();
  ClaudeWork.init();
  Attack.init();                                           // Attack, at the side bar's top (1.0.0)
  Analyzing.init();                                        // the case board while Claude reads an attack's tasks
  Scanning.init();                                         // the scan over the rows Claude reads for a running attack
  Sync.init();                                             // the shared copy on GitHub, and the other tabs following (0.1.73)
  Secretary.init();                                        // the secretary's button, and the panel beside the map
  /* The leaders' news starts once, with all it goes by: the Claude folder read, and the leaders' portraits. Started
     before, it took what was not read yet for gone. */
  const told = Promise.all([ClaudeWork.firstWord, portraits.catch(() => {})]).then(News.start);
  Away.init(told);                                         // what came while you were away, once the news knows it

  /* Esc backs out of one layer at a time: a leader's editor, the project view, the Attack panel, All tasks, then the
     side bar's panels.
     Edit City ends before Settings closes. */
  window.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    if (ShiftPick.close(true)) return;                     // a hollow mark's pick (Shifts UX)
    if (OpenInClaude.close(true)) return;
    if (Usage.close()) return;
    if (Wheel.close()) return;
    if (Ghosts.closeCard()) return;
    if (Locals.closeCard()) return;
    if (Confirm.isOpen()) { Confirm.cancel(); return; }
    if (Panel.isOpen()) { Panel.close(); return; }
    if (FullView.docked()) { FullView.escape(); return; }  // a note or a task beside the large view goes first
    if (Chat.closeFull()) return;                          // a leader's conversations, large over the city
    if (QuillScreen.close()) return;                       // the rounds that wait, over the city too
    if (Leaders.editorOpen()) { Leaders.escape(); return; }  // a leader's editor sits over the project view and All tasks (0.1.64)
    if (FullView.live()) { FullView.escape(); return; }      // the view, or a task's panel beside All tasks
    if (Attack.close()) return;                            // the Attack panel, level 1, before a card on the map (his note: "Esc should close the attack")
    if (MapView.cancelMode()) return;
    if (MapView.setEditing(false)) return;
    if (MapView.deselect()) return;
    if (AllTasks.close()) return;                          // on the map, over the side bar's panels (0.1.64)
    if (Settings.close()) return;
    if (Reports.close()) return;
    if (Leaders.escape()) return;                          // the list closes (0.1.61)
    if (Secretary.isOpen()) { Secretary.esc(); return; }     // the secretary's panel, which stays while you work on the map beside it
    Menu.closeDrawer();
  });
  /* A phone's back (0.1.75, G2): Android's back gesture or button closes what is open, one layer at a time, as Esc does,
     but keeping what was typed, as Done does; on the bare map it leaves the city, as before. While something is open on a
     touch screen, one entry in the browser's history stands guard: back takes it away, the city closes one layer, and
     stands guard again while more is open. Once everything is closed another way, the guard goes. */
  (() => {
    let guarded = false, skip = 0;
    const drawer = () => $('#menu').classList.contains('open');
    const openNow = () => QuickAdd.isOpen() || !!$('.dropup') || ShiftPick.isOpen() || OpenInClaude.isOpen() || Usage.isOpen() || Wheel.isOpen() || Ghosts.cardOpen() || Locals.cardOpen()
      || Confirm.isOpen() || Panel.isOpen() || Chat.isFull() || QuillScreen.isOpen() || Attack.isOpen() || Leaders.editorOpen() || FullView.live() || MapView.placing() || MapView.moving()
      || MapView.editing() || Bubble.isOpen() || AllTasks.isOpen() || Settings.isOpen() || Reports.isOpen() || Leaders.isOpen() || drawer();
    function one() {
      if (QuickAdd.isOpen()) { QuickAdd.back(); return; }      // its list first, then the line
      if (MapView.closeDrop()) return;
      if (ShiftPick.close(true)) return;
      if (OpenInClaude.close()) return;
      if (Usage.close()) return;
      if (Wheel.close()) return;
      if (Ghosts.closeCard()) return;
      if (Locals.closeCard()) return;
      if (Confirm.isOpen()) { Confirm.cancel(); return; }
      if (Panel.isOpen()) { Panel.close(); return; }
      if (FullView.docked()) { FullView.back(); return; }
      if (Chat.closeFull()) return;
      if (QuillScreen.back()) return;                        // a round first, then the list
      if (Leaders.editorOpen()) { Leaders.escape(); return; }
      if (FullView.live()) { FullView.back(); return; }
      if (Attack.close()) return;
      if (MapView.cancelMode()) return;
      if (MapView.setEditing(false)) return;
      if (MapView.deselect()) return;
      if (AllTasks.close()) return;
      if (Settings.close()) return;
      if (Reports.close()) return;
      if (Leaders.escape()) return;
      Menu.closeDrawer();
    }
    function guard() {
      if (!touchScreen()) return;
      const open = openNow();
      if (open && !guarded) { history.pushState({ nc: 'back' }, ''); guarded = true; }
      else if (!open && guarded) { guarded = false; skip++; history.back(); }
    }
    window.addEventListener('popstate', () => {
      if (skip) { skip--; return; }
      if (!guarded) return;
      guarded = false;
      one();
      setTimeout(guard, 0);
    });
    if (history.state && history.state.nc === 'back') history.replaceState(null, '');   // one left by the page before a reload
    for (const ev of ['pointerup', 'keyup', 'click']) document.addEventListener(ev, () => setTimeout(guard, 0), true);
  })();
  /* The comma key opens and closes Settings, and since 0.3.17 the ? key opens it on the controls guide (F1.3), unless
     you are typing or a dialog is open. */
  window.addEventListener('keydown', e => {
    if (e.key === '?' && !e.ctrlKey && !e.metaKey && !e.altKey && !e.repeat) {
      const t = e.target;
      if ((t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) || Confirm.isOpen() || Panel.isOpen()) return;
      e.preventDefault(); Settings.openHelp(); return;
    }
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey && !e.repeat) {   // search, from anywhere
      const t = e.target;
      if ((t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) || Confirm.isOpen() || Panel.isOpen()) return;
      e.preventDefault(); Search.focus(); return;
    }
    if (e.key !== ',' || e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
    const t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    if (Confirm.isOpen() || Panel.isOpen()) return;
    e.preventDefault();
    Settings.toggle();
  });
  window.addEventListener('beforeunload', () => persistSoon.flush());
  window.addEventListener('pagehide', () => { persistSoon.flush(); Store.closing(); });

  /* Keeps "updated" times and the light current while the page stays open. On a new day, repeats due that day come
     back, schedules make their copies and done tasks past their 7 days go to the archive, so the project view redraws
     too, unless something in it is being typed. */
  let today = ymd();
  const typing = () => { const a = document.activeElement; return !!(a && (a.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))); };
  setInterval(() => {
    Light.update(); MapView.invalidate(); Bubble.refresh(); Menu.refresh(); Backups.tick();
    const made = makeAllCopies();                          // a schedule's copy on its day (0.3.31), a Flutter bringing it to the roof
    for (const p of new Set(made.map(x => x.p))) { changed(p, { touch: false }); Traffic.copied(p); }
    if (logOverdue()) persistSoon();                       // within a minute of a task going overdue, or a date set in the past
    if (ymd() === today) { if (made.length && FullView.live() && !typing()) FullView.render(); return; }
    today = ymd();
    if (archiveDueTasks()) { persistSoon(); Menu.refresh(); }
    if (FullView.live() && !typing()) FullView.render();
  }, 60000);
})();
