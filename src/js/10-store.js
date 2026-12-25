/*
  Store: the only code that knows where data lives.
  Since 1.0.17 the city lives in IndexedDB, as its pictures always have, where a browser allows gigabytes. Until then it
  lived in localStorage, a box of 5 MB that every page of the same address shares: the Decision Wizard's rounds filled
  it, and the city could not save. The small settings stay in that box. The city is one record, { at, text }; its text
  goes into the box only without IndexedDB, or for a moment when the page closes on a save still being written, and the
  next load takes the newer of the two. Moving the tool to a published page later means replacing this object only.
*/
const Store = (() => {
  const KEY = 'nullovation-city:v1';
  const UI_KEY = 'nullovation-city:ui';
  const ART_PREFIX = 'nullovation-city:art:';
  const memArt = new Map(), memSync = new Map();

  let lsOk = false;
  try {
    const k = '__nc_probe';
    localStorage.setItem(k, '1');
    localStorage.removeItem(k);
    lsOk = true;
  } catch (e) { lsOk = false; }

  let dbPromise = null, dbNow = null;                  // dbNow: the open database itself, for a save as the page closes
  function db() {
    if (dbPromise) return dbPromise;
    dbPromise = new Promise(resolve => {
      const none = () => resolve(null);
      try {
        if (!window.indexedDB) return none();
        const req = indexedDB.open('nullovation-city', 4);
        req.onupgradeneeded = () => {
          for (const name of ['art', 'handles', 'sync', 'city']) {  // sync (0.1.73): the shared copy this city last synced; city (1.0.17)
            try { if (!req.result.objectStoreNames.contains(name)) req.result.createObjectStore(name); } catch (e) { /* exists */ }
          }
        };
        req.onsuccess = () => {
          const d = dbNow = req.result, gone = () => { if (dbNow === d) { dbNow = null; dbPromise = null; } };
          d.onversionchange = () => { d.close(); gone(); };
          d.onclose = gone;                                          // closed by the browser: opened again when next needed
          resolve(d);
        };
        req.onerror = none;
        req.onblocked = () => setTimeout(none, 5000);                // another tab still lets go of it
      } catch (e) { none(); }
    });
    return dbPromise;
  }
  async function idb(mode, fn, store = 'art') {
    const d = await db();
    if (!d) throw new Error('IndexedDB unavailable');
    return new Promise((resolve, reject) => {
      let req;
      try {
        const tx = d.transaction(store, mode);
        req = fn(tx.objectStore(store));
        tx.oncomplete = () => resolve(req ? req.result : undefined);
        tx.onerror = () => reject(tx.error);
        tx.onabort = () => reject(tx.error);
      } catch (e) { reject(e); }
    });
  }

  /* ---------- the city (1.0.17) ---------- */
  const HOME_KEY = 'nullovation-city:home';            // 'db' once the city lives in IndexedDB, so a browser that cannot open it never starts a new city over it
  const NOW = 'now', ASIDE = 'aside';                  // the city's record, and one that was not this city's, kept rather than dropped
  let inBox = false;                                   // no IndexedDB: the city stays in the box, as before 1.0.17
  let origin = '';                                     // where this load found the city: 'db', 'box' or 'new'
  let textNow = '', atNow = 0, writing = 0, savedOk = true, why = '', last = Promise.resolve(true);
  const heard = [], chan = (() => { try { return new BroadcastChannel('nullovation-city'); } catch (e) { return null; } })();
  if (chan) chan.onmessage = e => { if (e.data === 'city') heard.forEach(f => f()); };
  const box = { get: k => { try { return lsOk ? localStorage.getItem(k) : null; } catch (e) { return null; } },
    set: (k, v) => { try { if (!lsOk) return false; localStorage.setItem(k, v); return true; } catch (e) { return false; } },
    drop: k => { try { localStorage.removeItem(k); } catch (e) { /* ignore */ } } };
  const parse = raw => { try { const v = JSON.parse(raw); return v && Array.isArray(v.projects) ? v : null; } catch (e) { return null; } };
  const newest = c => Math.max(0, ...c.projects.map(p => (p && p.updatedAt) || 0));
  /* Starts the write at once when the database is open, so a save as the page closes is on its way before it goes. */
  function put(rec, key = NOW) {
    const go = d => new Promise((resolve, reject) => {
      const tx = d.transaction('city', 'readwrite');
      tx.objectStore('city').put(rec, key);
      tx.oncomplete = () => resolve(true);
      tx.onabort = tx.onerror = () => reject(tx.error || new Error('aborted'));
      if (tx.commit) tx.commit();
    });
    const open = () => db().then(d => { if (!d) throw new Error('IndexedDB unavailable'); return go(d); });
    if (!dbNow) return open();
    return go(dbNow).catch(e => { if (!e || e.name !== 'InvalidStateError') throw e; dbNow = null; dbPromise = null; return open(); });   // it had closed: opened again
  }
  /* Is the city in the box the one to take over the record? One the page left as it closed says when it was saved. One
     from before 1.0.17, or from a tab still on it, does not: it is taken when it is this city, changed since. */
  function newer(boxed, rec, city) {
    if (boxed.savedAt) return boxed.savedAt > rec.at;
    const ids = new Set(city.projects.map(p => p.id));
    return boxed.projects.filter(p => ids.has(p.id)).length * 2 >= ids.size && newest(boxed) > newest(city);
  }
  async function load() {
    const raw = box.get(KEY), boxed = raw ? parse(raw) : null;
    const d = await db();
    if (!d) {
      if (box.get(HOME_KEY) === 'db') throw new Error('closed');     // the city is there and cannot be opened: never a new one in its place
      inBox = true; origin = boxed ? 'box' : 'new';
      return boxed;
    }
    const rec = await idb('readonly', st => st.get(NOW), 'city');     // a read that fails is not an empty city: it throws
    const city = rec ? parse(rec.text) : null;
    origin = city ? 'db' : 'new';
    if (city && !writing) { textNow = rec.text; atNow = rec.at; }
    if (!raw) return city;
    let out = city;
    if (boxed && (!city || newer(boxed, rec, city))) {
      if (!boxed.savedAt) origin = 'box';
      const at = boxed.savedAt || Date.now();
      delete boxed.savedAt;
      const text = JSON.stringify(boxed);
      try { await put({ at, text }); } catch (e) { if (!city) inBox = true; return boxed; }   // no room there either: it stays in the box
      textNow = text; atNow = at; out = boxed;
    } else if (boxed && !boxed.savedAt && newest(boxed) > newest(city)) {
      try { await put({ at: Date.now(), text: raw }, ASIDE); } catch (e) { return city; }     // another city, saved here by an older version
    }
    if (box.get(KEY) === raw) box.drop(KEY);           // moved out, and only then
    box.set(HOME_KEY, 'db');
    return out;
  }
  /* Resolves true once the city is on disk, false when it could not be kept; why() then says 'full' or 'failed'. */
  function save(data) {
    const text = JSON.stringify(data), at = Math.max(Date.now(), atNow + 1);
    textNow = text; atNow = at;
    const done = (ok, w = '') => { savedOk = ok; why = w; return ok; };
    if (inBox) return last = Promise.resolve(box.set(KEY, text) ? done(true) : done(false, lsOk ? 'full' : 'failed'));
    writing++;
    return last = put({ at, text }).then(() => {
      writing--;
      if (box.get(HOME_KEY) !== 'db') box.set(HOME_KEY, 'db');
      if (chan) chan.postMessage('city');
      return done(true);
    }, e => { writing--; return done(false, e && e.name === 'QuotaExceededError' ? 'full' : 'failed'); });
  }
  /* The page closes: a save still being written may not finish, so the city goes into the box too, when there is room. */
  function closing() {
    if (inBox || !textNow || (!writing && savedOk)) return;
    box.set(KEY, '{"savedAt":' + atNow + ',' + textNow.slice(1));
  }
  /* Asks the browser not to clear this site when the disk runs low. Chrome, Edge and Safari decide without asking you. */
  function keep() {
    try { if (navigator.storage && navigator.storage.persist && !/firefox/i.test(navigator.userAgent)) navigator.storage.persist().catch(() => {}); } catch (e) { /* as before */ }
  }

  return {
    persistent: () => lsOk || !inBox,
    load, save, closing, keep,
    origin: () => origin,
    why: () => why,
    size: () => textNow.length,
    settled: () => last,                               // the last save, true once it is on disk
    onOther: f => heard.push(f),                       // another tab saved the city
    _test: {                                           // the city as it is on disk, for the tests
      text: async () => { await last; const r = inBox ? null : await idb('readonly', st => st.get(NOW), 'city'); return r ? r.text : box.get(KEY); },
      put: (text, at = Date.now()) => put({ at, text }),
      aside: () => idb('readonly', st => st.get(ASIDE), 'city'),
      drop: () => idb('readwrite', st => st.delete(NOW), 'city'),
    },
    loadUi() {
      if (!lsOk) return null;
      try { const raw = localStorage.getItem(UI_KEY); return raw ? JSON.parse(raw) : null; } catch (e) { return null; }
    },
    saveUi(o) {
      if (!lsOk) return;
      try { localStorage.setItem(UI_KEY, JSON.stringify(o)); } catch (e) { /* ignore */ }
    },
    async getArt(id) {
      try { const v = await idb('readonly', st => st.get(id)); if (v) return v; } catch (e) { /* fall through */ }
      if (lsOk) { try { const v = localStorage.getItem(ART_PREFIX + id); if (v) return v; } catch (e) { /* ignore */ } }
      return memArt.get(id) || null;
    },
    /* Resolves true when the art survives a reload, false when it is held in memory only. Sync hears of every picture
       put or taken out (0.1.73): its fingerprint, and the other tabs, which load it. */
    async putArt(id, dataUrl) {
      const told = v => { if (typeof Sync !== 'undefined') Sync.artChanged(id); return v; };
      try {
        await idb('readwrite', st => st.put(dataUrl, id));
        if (lsOk) { try { localStorage.removeItem(ART_PREFIX + id); } catch (e) { /* ignore */ } }
        memArt.delete(id);
        return told(true);
      } catch (e) { /* fall through */ }
      if (lsOk) {
        try { localStorage.setItem(ART_PREFIX + id, dataUrl); memArt.delete(id); return told(true); } catch (e) { /* quota */ }
      }
      memArt.set(id, dataUrl);
      return told(false);
    },
    /* File and folder handles (Chrome and Edge): the data file, and the daily backups' folder. Resolves false when a
       handle can only live in memory. */
    async putHandle(hdl, key = 'dataFile') { try { await idb('readwrite', st => st.put(hdl, key), 'handles'); return true; } catch (e) { return false; } },
    async getHandle(key = 'dataFile') { try { return (await idb('readonly', st => st.get(key), 'handles')) || null; } catch (e) { return null; } },
    async deleteHandle(key = 'dataFile') { try { await idb('readwrite', st => st.delete(key), 'handles'); } catch (e) { /* ignore */ } },
    async deleteArt(id) {
      try { await idb('readwrite', st => st.delete(id)); } catch (e) { /* ignore */ }
      if (lsOk) { try { localStorage.removeItem(ART_PREFIX + id); } catch (e) { /* ignore */ } }
      memArt.delete(id);
      if (typeof Sync !== 'undefined') Sync.artChanged(id, true);
    },
    /* Sync's own records (0.1.73): the shared copy this city last synced, its base. Held in memory without IndexedDB. */
    async getSync(key) { try { return (await idb('readonly', st => st.get(key), 'sync')) || null; } catch (e) { return memSync.get(key) || null; } },
    async putSync(key, v) { try { await idb('readwrite', st => st.put(v, key), 'sync'); } catch (e) { memSync.set(key, v); } },
    async dropSync(key) { try { await idb('readwrite', st => st.delete(key), 'sync'); } catch (e) { /* ignore */ } memSync.delete(key); },
  };
})();
