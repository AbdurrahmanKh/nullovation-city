/*
  The setups that run on this PC, and whether they are old (Check T3 Links, Round 1, C1: "Claude code, T3, and other
  setup should appear under the logo, and proxima will also tell you to update"). Each script in src/setup that runs on
  the PC and writes into the Claude folder carries a number, SETUP, raised when the PC has to run it again, and says it
  in what it writes: Claude Code's hooks in each session's file, the T3 watcher in t3/watch.json. One that says a smaller
  number than the script this page carries, or none, is old: a line under the logo with Get the setup, until it has run,
  and a word from whoever holds the reports, once. The folder links' setup writes nothing the city could read, so it
  cannot be told apart.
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
  const notices = () => ALL.filter(isOld).map(x => ({ key: 'setup:' + x.id + ':' + x.newest, act: { label: 'Get the setup', run: () => get(x.id) },
    line: 'Maintenance call: the ' + x.name + ' setup on this PC is old, ' + x.so + '. Get the new one and run it.' }));
  let shown = '';
  function check() {
    const old = ALL.filter(isOld), sig = old.map(x => x.id).join();
    if (sig === shown) return;
    shown = sig;
    const box = $('#setupAlert');
    box.replaceChildren(...old.map(x => h('div', { class: 'save-alert', 'data-setup': x.id }, h('span', null, 'The ' + x.name + ' setup on this PC is old, ' + x.so + '. '),
      h('button', { class: 'linkish', type: 'button', onclick: () => get(x.id) }, 'Get the setup'))));
    box.hidden = !old.length;
    if (typeof Proxima !== 'undefined') Proxima.usage();
  }
  return { get, check, notices, isOld: id => isOld(find(id)) };
})();
