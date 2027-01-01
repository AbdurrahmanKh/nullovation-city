/*
  The setups that run on this PC, and whether they are old (Check T3 Links, Round 1, C1: "Claude code, T3, and other
  setup should appear under the logo, and proxima will also tell you to update"). Each script in src/setup that runs on
  the PC and writes into the Claude folder carries a number, SETUP, raised when the PC has to run it again, and says it
  in what it writes: Claude Code's hooks in each session's file, the T3 watcher in t3/watch.json. One that says a smaller
  number than the script this page carries, or none, is old: a line under the logo with Get the setup, until it has run,
  and a word from whoever holds the reports, once. The folder links' setup writes nothing the city could read, so it
  cannot be told apart.

  The city's skill on claude.ai is told of in the same place (his task "Update the city's skill on Claude.ai by itself":
  "The end goal is that the one on Claude.ai is always the newest."). claude.ai can take it from the city's repository by
  itself; the line is for when it did not. The page carries the skill's version (SKILL_VERSION), the T3 watcher says the
  one claude.ai has, as this PC last saw it. It is old once this PC looked again an hour or more after the newer one
  reached this city, so an update on its way is not trouble. Update with Claude starts a conversation in T3 that uploads
  it, and claude.ai's own question there waits for your yes. Kept in this browser: when the newer one came, and what was sent.
*/
const Setups = (() => {
  const ALL = [
    { id: 'claude', name: 'Claude Code', so: 'so Check T3 can miss', file: 'nullovation-claude-status.py', script: CLAUDE_SETUP_PY, here: () => ClaudeWork.setupHere(),
      first: 'Double-click it and pick a folder, then connect that same folder here.',
      again: () => 'Double-click it and pick ' + (ClaudeWork.folderName() || 'the same folder') + ' again.' },
    { id: 't3', name: 'T3', so: 'so T3 and attacks can miss things', file: 'nullovation-t3-links.py', script: T3_SETUP_PY, here: () => T3.setupHere(),
      first: 'Double-click it, then press Test T3 link here.', again: () => 'Double-click it, and it takes over from the old one.' },
  ];
  for (const x of ALL) x.newest = +(/^SETUP = (\d+)/m.exec(x.script) || [0, 0])[1];
  const isOld = x => { const n = x.here(); return n != null && n < x.newest; };
  const find = id => ALL.find(x => x.id === id);
  function get(id) {
    const x = find(id);
    downloadBlob(new Blob([x.script], { type: 'text/x-python' }), x.file);
    toast('Saved ' + x.file + '. ' + (isOld(x) ? x.again() : x.first));
  }
  /* What the reports' holder says of each old one, a page of its own, once for each number. */
  const notices = () => [...ALL.filter(isOld).map(x => ({ key: 'setup:' + x.id + ':' + x.newest, act: { label: 'Get the setup', run: () => get(x.id) },
    line: 'Maintenance call: the ' + x.name + ' setup on this PC is old, ' + x.so + '. Get the new one and run it.' })),
    ...(skillState() === 'old' ? [{ key: 'skill:' + SKILL_VERSION, act: skillAct(), line: 'Maintenance call: ' + skillWords().replace(/^The/, 'the') }] : [])];
  /* ---------- the skill on claude.ai ---------- */
  const KEY = 'nullovation-city:skill', GRACE_MS = 3600e3, REPO = 'https://github.com/AbdurrahmanKh/nullovation-city', PLUGINS = 'https://claude.ai/customize/plugins';
  let st = (() => { try { const r = JSON.parse(localStorage.getItem(KEY)); return r && typeof r === 'object' ? r : {}; } catch (e) { return {}; } })();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* this visit only */ } };
  const older = (a, b) => { const x = a.split('.').map(Number), y = b.split('.').map(Number); for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) < (y[i] || 0); return false; };
  /* '' while there is nothing to say, 'old', or 'sent' while Claude is at it */
  function skillState() {
    if (st.version !== SKILL_VERSION) { st = { version: SKILL_VERSION, at: Date.now() }; save(); }
    const has = T3.skillHere();
    if (!has || !older(has.version, SKILL_VERSION)) return '';
    if (has.at > Math.max(st.at, st.sent || 0) + GRACE_MS) return 'old';
    if (st.sent && Date.now() - st.sent < GRACE_MS) {
      const w = st.thread ? T3.watchedThread(st.thread) : null, is = w ? T3.T3_STATE[w.status] : '';
      return is === 'done' || is === 'failed' ? '' : 'sent';
    }
    return '';
  }
  const skillWords = () => 'The city\u2019s skill on claude.ai is old: it has ' + T3.skillHere().version + ', and ' + SKILL_VERSION + ' is out.' + (T3.skillHere().github ? ' Press Check for updates there.' : '');
  const skillAct = () => (T3.skillHere().github ? { label: 'Open claude.ai', run: () => window.open(PLUGINS, '_blank', 'noopener') } : { label: 'Update with Claude', run: updateSkill });
  const skillAsk = () => ['# Update the skill on claude.ai', '', 'Nullovation City\u2019s skill on my claude.ai account is ' + T3.skillHere().version + ', and ' + SKILL_VERSION + ' is out. Update my account\u2019s copy.', '',
    '1. Take the newest source into a new folder in your temp folder, never in this one: git clone --depth 1 ' + REPO,
    '2. In that clone, run python tools/pack_skill.py --plugin <another new temp folder>. It checks the skill against claude.ai\u2019s limits and prints the plugin\u2019s folder. Its version has to be ' + SKILL_VERSION + ' or newer; if it is not, stop and say so.',
    '3. Save that folder to my account with your SavePlugin tool. It takes the place of the nullovation-city I uploaded before. The tool asks me first: wait for my yes.',
    '4. With no SavePlugin tool, or when it says the plugin can only be uploaded on claude.ai, run python tools/pack_skill.py <that temp folder> instead, and tell me where the nullovation-city.skill file is, to upload at ' + PLUGINS + '.', '',
    'Change nothing else, and commit nothing. Reply in one short line: the version claude.ai has now, or what stopped it.'].join('\n');
  let sending = false;
  async function updateSkill() {
    const no = T3.why() || (!Cafe.folder() ? 'T3 is not heard from. Open T3 first' : '');
    if (no) { toast(no + '.', 'error'); return; }
    if (sending || skillState() !== 'old') return;
    sending = true;
    const list = T3.AGENTS.filter(x => x.model), was = { ...st };
    st = { version: st.version, at: st.at, sent: Date.now() }; save(); check();
    const failed = why => { st = was; save(); check(); toast('The skill was not sent to Claude: ' + String(why || 'T3 did not take it').replace(/\.$/, '') + '.', 'error'); };
    const gone = await T3.send({ project: null, folder: Cafe.folder(), text: skillAsk(), title: 'Update the skill on claude.ai', agent: list.find(x => /sonnet/i.test(x.model)) || list[0],
      effort: T3.EFFORTS.find(e => e.id === 'medium'), ultracode: false, kind: 'skill', on: a => {
        if (a.ok) { st.thread = String(a.thread || ''); st.env = String(a.env || ''); save(); check(); } else if (!a.late) failed(a.error);
      } });
    sending = false;
    if (gone) toast('Sent to Claude: the skill on claude.ai.');
  }
  const line = (id, words, act, calm) => h('div', { class: 'save-alert' + (calm ? ' calm' : ''), 'data-setup': id }, h('span', null, words + ' '), act ? h('button', { class: 'linkish', type: 'button', onclick: act.run }, act.label) : null);
  function skillLine(is) {
    if (!is) return [];
    if (is === 'old') return [line('skill', skillWords(), skillAct())];
    return [line('skill', 'Claude is updating the city\u2019s skill on claude.ai. It asks for your yes in T3.', st.thread && st.env ? { label: 'Check T3', run: () => T3.follow(T3.threadHref(st.env, st.thread)) } : null, true)];
  }

  let shown = '';
  function check() {
    const old = ALL.filter(isOld), is = skillState(), sig = [...old.map(x => x.id), is && [is, T3.skillHere().version, T3.skillHere().github, st.thread].join(' ')].join();
    if (sig === shown) return;
    shown = sig;
    const box = $('#setupAlert');
    box.replaceChildren(...old.map(x => line(x.id, 'The ' + x.name + ' setup on this PC is old, ' + x.so + '.', { label: 'Get the setup', run: () => get(x.id) })), ...skillLine(is));
    box.hidden = !old.length && !is;
    if (typeof Proxima !== 'undefined') Proxima.usage();
  }
  return { get, check, notices, isOld: id => isOld(find(id)) };
})();
