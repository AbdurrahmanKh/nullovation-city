# The code: tree, build, moving it

The source tree, the core modules, the build, versions, moving between chats and Claude Code.

## How it works

### What it is, and what he keeps

Nullovation City is Abdurrahman's personal project tracker, drawn as an isometric pixel-art city. Every project is one building: click it for a quick status bubble, or step inside for everything else. It is one self-contained HTML file that runs offline in the browser, with everything stored locally. It holds his real projects, around 13 of them.

A building is a company that is always alive, whatever the project's status. Buildings never show progress or stage; the bubbles carry status. Since 0.1.31 a neglected building gathers garbage round it, on the ground, never on the building.

What Abdurrahman keeps:
- The tool: `index.html` at the root of the repo, which GitHub Pages also serves. A chat delivers it as `nullovation-city.html`. Since 0.1.67 the hosted page installs as an app, on the PC and the phone (The app, below).
- His data file: a JSON file on disk that the tool keeps up to date.
- Exported backups.
- The skills: `nullovation-city`, one skill for tasks, plans, updates and building designs, whose source is in the source, and `d-wizard`, which has its own repo.
- The source, in a GitHub repo that Abdurrahman pushes; Claude never pushes. It travels to chats as the archive `nullovation-city-source-v<version>.zip`: code, art scripts, building animations, tests, fonts, the two skills' sources, `CLAUDE.md` for Claude Code, and a copy of this file. Section 8 covers how it moves between chats and Claude Code.
  - **Replaced since 1.0.0:** Claude commits and pushes when he tells it to (claude-code.md, Commit and push; attack.md), and this copy is the short file with its topics in `docs/knowledge/`.

### Source tree (unpacked at `/home/claude/nc` in a chat, or the git repo on the PC for Claude Code)

The root keeps only `build.py`, the docs and the config; everything else sits in a folder by its job.

- `build.py`: builds the tool. `python3 build.py [output]`, with the default output `index.html` at the root.
- `index.html`: the page, built from `src/`. The repo keeps it with the source and GitHub Pages serves it from the branch; test17 fails if it is older than the source.
- `sw.js` (0.1.67): the installed app's service worker, built from `src/app/sw.js` beside the page, since a worker only looks after the pages in its own folder. Kept and checked like `index.html`.
- `src/`: everything the page is built from, and nothing else.
  - `src/VERSION`: the version, the one source for it.
  - `src/body.html`, `src/style.css`, and `src/js/*.js`, concatenated in name order.
  - `src/buildings/`: the shipped building and lot animations and stills, with `meta.json` (id, title, footprint, width, height, frames) and `lots.json`.
  - `src/portraits/`: the characters' portraits (0.1.48), one PNG each named for who it is: `gus.png`, `proxima.png` and since 0.1.69 `quill.png`, 256 by 256 on a see-through background.
  - `src/buildings/special-cafe.gif` and `.png`, its cut-outs `special-cafe-table0.png`, `-table1.png`, `-box0.png` and `-box1.png`, and `specials.json`: the special buildings (1.1.13), one for now, the Nullovation Cafe (its seats, its standing spot, the way in and its cut-outs, in the picture's own pixels).
  - `src/air/` (1.0.18): Claude's airship, `airship.png` and `airship.json`, written by `art/props/airship.py --install`.
  - `src/fonts/`: the five Pixelify Sans and Readex Pro files the build embeds, with their licenses. Since 0.1.86 the Latin Pixelify file is the city's own, its C and c opened (`tools/open_c.py`).
  - `src/setup/nullovation-folder-links.ps1`: the folder links setup, embedded in the tool.
  - `src/setup/nullovation-claude-status.py`: the Claude Code at work setup and hook script, embedded in the tool.
  - `src/setup/nullovation-t3-links.py` (0.1.87): the T3 setup and the helper its `nullovation-t3:` links run, embedded in the tool; since 0.1.93 the watcher, which since 0.1.98 also settles a ticked task's threads.
  - `src/app/` (0.1.67): the installed app's `manifest.webmanifest`, its icons (`icon-512.png`, `icon-192.png`, `icon-maskable-512.png`, `icon-180.png`) and `sw.js`, the service worker's source with `{{VERSION}}` in it. GitHub Pages serves this folder as it is; nothing in it is embedded in the page.
- `art/`: the art pipeline (section 4). Nothing in it ships until it is installed into `src/buildings/`, or for the app's icon, `src/app/` (`art/app/icons.py --install`).
- `tests/`: the passes; `testkit.py` for their shared paths, fixtures, test city and `until`; and `run_tests.py`, which builds, then runs the passes 12 at a time with one line per pass: `python3 tests/run_tests.py [9 16 ...]`, or `--changed` for the passes a change needs (Tests, below).
- `tools/pack.py`: writes the source archive, and applies one back over a folder (section 8).
- `tools/pack_skill.py` (26 December 2026): packs the city's skill as `nullovation-city.skill` into `AI-nullovation-city/`, one folder up, and packs nothing claude.ai would turn down (section 5, What claude.ai takes); `--check` only checks; `--plugin <folder>` lays it out for Claude Code's SavePlugin tool.
- `.claude-plugin/marketplace.json`: what lets claude.ai take the skill from this repository by itself (`skills.md`).
- `tools/open_c.py` and `tools/fonts/` (0.1.86): the script that opens the pixel font's C and c, and the upstream Latin file of Pixelify Sans it starts from.
- `tools/without_notes.py`: a Python setup's code without its comments and the texts under its functions, which `build.py` puts in the page. Each line stays where it was, so an error on the PC names the line in `src/setup/`; the top keeps what `--help` prints; and the build stops when the copy is not the same code as the source.
- `tools/prosemirror/` (0.3.34): `entry.js`, the parts of ProseMirror the city uses, and `build.py`, which bundles them into `src/js/05-prosemirror.js` from packages installed outside the repo, as its `README.md` says.
- `CLAUDE.md`: the working rules for Claude Code. It imports `docs/nullovation-city-knowledge.md`, the copy of this file that travels with the source.
- `CHANGELOG.md`: one entry per version, from 0.1.17. `requirements.txt`: the Python packages for the tests and the art.
- `.claude/skills/`: the source of the `nullovation-city` skill, where Claude Code loads project skills (the separate `nullovation-city-builder` went at 0.1.72; its part is `references/builder.md`).
- `.nojekyll`: makes GitHub Pages serve the files as they are.
- Made by runs, kept by neither git nor the archive: `tests/shots/` (screenshots), `tests/data/` (generated fixtures, logs, files the passes write), `art/out/` and `art/canon/out/` (renders).
- Kept on this machine and in the archive, but not in git: `art/unslimmed/` and `art/projects/`.

### Modules (`src/js`)

Each module has its row in its own topic, under Code; those no topic owns are below.

### Build

`build.py` does the following:
- concatenates the modules, CSS, and body;
- embeds the fonts;
- makes `25-generics.js` in memory from `src/buildings/meta.json`, `lots.json`, `props.json` and the GIFs and prop PNGs (`prop-<id>-front.png` and `-back.png`); it refuses a prop whose `faces` in `props.json` is not `se` or `sw`;
- makes `26-extra.js` in memory with `APP_VERSION` from `src/VERSION` and the three setup scripts (`FOLDER_SETUP_PS1`, `CLAUDE_SETUP_PY`, and since 0.1.87 `T3_SETUP_PY`), the two in Python without their notes (`tools/without_notes.py`; Decided: The setups without their notes);
- makes `27-portraits.js` in memory with `PORTRAITS`, every PNG in `src/portraits` by its name (0.1.48);
- makes `28-air.js` in memory with `AIRSHIP`, Claude's airship from `src/air` (1.0.18);
- puts the special buildings (1.1.13) in `25-generics.js` as `SPECIALS`, from `src/buildings/specials.json`, each one's GIF (`special-<id>.gif`) and its cut-outs (`special-<id>-<piece>.png`);
- writes nothing into `src/`;
- replaces `{{VERSION}}` in the body;
- writes one self-contained HTML file: `index.html` at the root, unless given a path;
- writes `sw.js` beside it (0.1.67), `src/app/sw.js` with the version in it, refusing an em or en dash there too; the page carries `<meta name="theme-color">`;
- finds the source from its own location, so it runs from any folder;
- writes UTF-8 with LF line ends, so a build on Windows is byte-identical to one in a chat.

### The knowledge, by topic (1.1.33)

Abdurrahman's task "Make the knowledge file light" in Nullovation City Hall, Optimization. One file held everything and was loaded whole into every conversation: 1.35 MB on 1 January 2027, 54% of a conversation before a word was said, and growing by 350 KB a week.
- **The short file,** `docs/nullovation-city-knowledge.md`, is all that is always loaded, with `CLAUDE.md`, which imports it: what the city is, the rules that hold everywhere, and the topics with when to open each. At most 16,000 bytes (`MOST` in `tools/knowledge.py`).
- **The secretary reads them too:** the T3 watcher keeps the short file and the topics in her folder, from `main` on GitHub (secretary.md). So both stay at these paths, a topic's name is small letters, numbers and hyphens, and she knows a change once it is pushed.
- **The topics,** `docs/knowledge/`: how it works, its code, its tests, its decisions and what is open, one file each. Everything the old file held is there word for word; only its nine headings went.
- **The notes,** `.claude/rules/`, one a topic: Claude Code shows it when Claude reads or edits the code it names (`paths`), and it says which topic to open. A subagent that starts without CLAUDE.md gets it too, the first time it opens such a file.
- **Replaced lines:** a line that begins `**Replaced since` sits under the older line it replaces and says what holds now.
- **What nobody writes any more:** the state line that every version added to, and the test counts of every run. They stopped at the split, in `history.md`; `CHANGELOG.md` has each version.
- **`python3 tools/knowledge.py`** lists the topics with their sizes and says what does not hold together: a topic not listed, a module with no topic or no row, a short file grown long. test17 checks the same. `--lost <commit>` lists the lines the knowledge had at a commit and has nowhere now.
- **A branch from before the split** changes the old file: take its lines with `git diff <base>...<branch> -- docs/nullovation-city-knowledge.md`, put each in its topic, and leave out the state line and the test counts.

## Code

| File | Role |
|---|---|
| `20-model.js` | The world grid and its place in the city, the city's settings, projects, tasks, milestones, pins and the star (`setPin`, `setStar`, `tidyMarks`), the particle kinds (`PARTICLE_KINDS`, 0.1.46), urgency with rest days and away until, plan and tasks loading, Copy for Claude texts and `REPORT_LINE`, a task gone overdue in Activity (`logOverdue`, 0.1.69), and a shift's marks and the three-part pick (`SHIFT_ICON`, `shiftMark`, `shiftTag`, `shiftPick`, 0.1.77); since 1.0.23 what goes together in a building's attacks (`readAttackPlan`); since 1.0.24 a task's review in an attack (`readReview`); since 1.0.25 which building is the city hall (`cityHall`), for an attack's drones; since 1.2.4 the one place a task is found by what Claude sent, its id first and its name as the backup (`findTask`, `taskRef`), and the id's line in a copy (`TASK_ID_LINE`) |
| `25-generics.js` | Made by the build in memory, never on disk: the generic buildings and lots from `src/buildings` |
| `26-extra.js` | Made by the build in memory, never on disk: `APP_VERSION`, the folder links setup, the Claude Code at work setup and since 0.1.87 the T3 setup (`T3_SETUP_PY`) |
| `27-portraits.js` | Made by the build in memory, never on disk (0.1.48): `PORTRAITS`, each portrait in `src/portraits` as a PNG data address, by its file's name (`PORTRAITS.gus`, `PORTRAITS.proxima`, `PORTRAITS.quill`) |
| `28-air.js` | Made by the build in memory, never on disk (1.0.18): `AIRSHIP`, the airship's nine frames in one strip and where its board is, from `src/air` |
| `90-boot.js` | Start-up, Esc backing out one layer at a time (since 0.1.64 a leader's editor, the project view, All tasks, then Settings, Reports and the Leaders panel), a phone's back doing the same while it keeps what was typed (0.1.75), the line over the map's list before the line (0.1.76), a hollow mark's pick before everything (0.1.77), and the comma key |

- **In claude.ai:** Nullovation City chats run in the Nullovation City project, which holds this file and the instructions. Each chat needs the newest source archive attached, since project knowledge takes documents but not zip archives, and a chat cannot write back to project files. The chat unzips it into `/home/claude`, which makes `/home/claude/nc`, works there, and delivers the built HTML, a new archive, and this file when it changed, to replace the project's copy.
- **In Claude Code:** Claude Code works in the git repo on the PC, or in an `nc` folder unzipped anywhere. Started there, it reads `CLAUDE.md`, which imports `docs/nullovation-city-knowledge.md`, and loads the two city skills from `.claude/skills/`; `d-wizard` comes from the personal skills folder. It runs natively on Windows, best with Git for Windows installed, or in WSL. On Windows, `python` replaces `python3` in every command.
- **Between them:** `python tools/pack.py` writes `nullovation-city-source-v<version>.zip` one folder up, beside the source folder, to attach to a chat. `python tools/pack.py --apply <zip>` brings the folder up to an archive a chat delivered: it writes changed files, removes files the archive no longer has, keeps what runs make and `.git/`, refuses an older archive unless `--force` is added, and shows the changes first with `--dry-run`.
- **Which copy wins:** `docs/nullovation-city-knowledge.md` in the newest archive is the current knowledge file. If the project's copy is older, the archive's copy wins.
- **What the archive leaves out:** `tests/shots/`, `tests/data/`, `art/out/`, `art/canon/out/`, `__pycache__/`, `.git/`, and Claude Code's local settings. It carries `index.html`, and keeps `art/unslimmed/` and `art/projects/`, which git leaves out.
- **GitHub:** the repo, github.com/AbdurrahmanKh/nullovation-city, is public and the home of the source. Since 0.1.73 the city's shared copy for sync lives in a private repository of its own, which the cities write themselves; Claude never touches it. Abdurrahman pushes; Claude never does. GitHub Pages serves `index.html` from the branch at https://abdurrahmankh.github.io/nullovation-city/, with `sw.js` and `src/app/` for the app since 0.1.67, so a push publishes the page and the app. `art/projects/` stays out of git. The public repo shows this file's project names; the tests use neutral names since 0.1.19.

## Tests

- **test17_source:** the source travels: no chat paths in the scripts; the layout (only `build.py` at the root, nothing written into `src/`, git leaving out what runs make, no `dist/`, `.nojekyll` in place; nothing of the decision wizard: no copy of the d-wizard skill or the wizard, and a new city with no Decision Wizard project, the wizard opened at its own address since 0.1.55); `index.html` matching a fresh build, and since 0.1.67 `sw.js` too, written beside the page wherever it goes; what the archive holds and leaves out (the app's files since 0.1.67); a byte-identical build from a copy in another folder; and applying archives safely. Since 0.1.48 also the portraits: both in `src/portraits`, 256 by 256 with a hard see-through background, carried byte for byte in the page and held in the archive. Since 1.1.1 also that every pass is in `PASSES`, the runner's list, once: one left out never runs with the rest. It needs no browser.
- **test17_source, the knowledge (1.1.33):** the changelog starting with this version; every topic listed and there, every module with its topic and its row, the short file short; on a copy, each of those going wrong being named, and a line taken out being found by `--lost`; the archive carrying the topics and the notes.

## Decisions

### Decided: Versioning

- **Versioning:** the tool started at 0.1.0. Every small fix or UI change bumps the patch (0.1.1, 0.1.2, and so on). 1.0.0 is the attack system's build, at his word on 18 December 2026, "I want the city to be 1.0.0 after this" (`docs/attack-plan.md`); until then it waited for production. 1.1.0 came on 29 December 2026, after 1.0.52, at his word while an attack of seven tasks merged: "after the final merge: I want you to make the app 1.1.0 please"; it changed nothing else in the tool. 1.2.0 came the same way on 1 January 2027, after 1.1.34: "when this is all done, let the version be 1.2.0". 1.3.0 came the same day, after 1.2.23, with the secretary: "commit it then commit the secertary update with a number of 1.3.0". The version shows in very small text under the side bar logo.

### Decided: Repo layout

- **Repo layout (0.1.17):** `src/` holds everything the page is built from, `art/` how the buildings are drawn, `tests/` the passes, `tools/` the chat archive; only `build.py` and the page it builds, `index.html`, stay at the root besides the docs and config. The build writes nothing into `src/`.

### Decided: Nothing of the decision wizard in this repo

- **Nothing of the decision wizard in this repo:** it has its own. A new city starts with only Nullovation City, empty since 0.2.19. Since 0.1.55 the tool talks to the wizard for a task's round (Wizard rounds in a task, below), opening it at its own address; no copy of it or its skill lives here.

### Decided: Git

- **Git:** Abdurrahman does all of it: branches, commits and pushes. Claude works in the folder and never branches, commits, pushes or touches the remote.
  - **Replaced since 1.0.0:** Claude commits and pushes when he tells it to: in an attack, with Commit and push, or in his own words (claude-code.md, Commit and push; attack.md).

### Decided: The page in the repo

- **The page in the repo (0.1.18):** `index.html` at the root is built and committed with every change, and GitHub Pages serves it straight from the branch. There is no `dist/` folder; the chat archive goes one folder up, beside the source folder.

### Decided: The setups without their notes

- **T3 Script Size, Round 1 (1 January 2027, 1.2.2, Abdurrahman's task "optimize the file size of the T3 link script" in Nullovation City Hall, SmallThings):** "it rose from 60kb or something to around 400kb maybe we can optimize it". `2027-01-01-t3-script-size-round1.json` in the Claude folder's `wizard-rounds`, every question answered the same day. Nothing in the script was unused and almost nothing written twice: it grew with what it does, and a quarter of it was notes for whoever works on it.
  - **A1, Leave the notes out:** the page hands out the T3 setup at 271 KB instead of 367. Turned down: packing it to about 80 KB, unreadable, which the antivirus may take for a harmful script; and leaving it.
  - **A1a, Both setups:** the Claude Code setup too, from 35 to 25 KB. Not the page's own code, whose notes are about 460 KB of its 8.65 MB.
  - **B1, No, keep one file:** the source stays one file, never split into parts the build joins.
  - **Reasoned, not asked:** write notes in `src/setup/` as before, they cost the PC nothing; `SETUP` stays, since the code is the same; and no limit on the size, since it grows with what it does.

### Decided: The light knowledge file

- **The light knowledge file (1 January 2027, 1.1.33, Abdurrahman's task "Make the knowledge file light" in Nullovation City Hall, Optimization):** "a short file that is always loaded and only says what holds now, and the rest split by topic, opened only when a task needs it. Nothing gets lost. It should also stop the attack's tasks from clashing on that one file at every merge." His worry: "I am just fearing that something might get lost. will the quality of the knowledge get worse? tell me how this will work." Explained first, with a trial on a copy, then "yes yes": build it, and mark each old rule that a newer one replaced, nothing deleted.
  - **Tried before he said yes:** a fresh Claude with only a list of topics and the pieces, 16 requests: it found all 14 that were settled already. At the build, three of his kind of requests to a new conversation: each opened the right topics and found the decision. It started at 49,000 tokens, where one here started at 538,000.
  - **Never a topic named claude:** on Windows `claude.md` is `CLAUDE.md`, and Claude Code loaded all of it by itself with any file beside it. test17 refuses the name.
  - **Reasoned at the build, not asked:** each title placed by hand; an attack's knowledge in three topics and a task's in three, so that two tasks seldom meet in one; a topic over making the lines shorter, since shortening is where something would get lost; the skill unchanged, so nothing to upload; the notes pointing to a topic rather than loading it, since one can be 40,000 tokens.

## Open items

- The knowledge by topic: built at 1.1.33. Whether Claude opens the right topic by itself, task after task, is still to be seen: when it misses one, its line in the short file's list is what to change. The topics still grow; the big ones (`python3 tools/knowledge.py`) can be split again.
