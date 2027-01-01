# Nullovation City

Abdurrahman's personal project tracker, drawn as an isometric pixel-art city. Every project is one building: click it for a quick status bubble, or step inside for everything else. It is one self-contained HTML file that runs offline in the browser.

@docs/nullovation-city-knowledge.md

The file imported above is short: the rules that hold everywhere, and the list of topics in `docs/knowledge/`, which hold the rest: features, code, data, art, skills, decisions and open items. Open the topics a task touches before you answer, propose or build anything, and treat their decisions as settled. Build on what was decided; do not re-argue it unless Abdurrahman reopens it. Verify against the source, not memory: read the code, data or files before stating how something works or what was decided.

## Where things go

- `src/`: everything the page is built from, and nothing else: `VERSION`, `body.html`, `style.css`, the modules in `src/js/`, the shipped buildings and lots in `src/buildings/`, the characters' portraits in `src/portraits/`, Claude's airship in `src/air/`, the fonts, the setups for folder links and Claude Code at work in `src/setup/`, and the installed app's manifest, icons and service worker source in `src/app/`.
- `art/`: how the buildings are drawn. `art/kit/` is the 256 px kit, `art/buildings/` has one script per building, `art/lots/` the park lots, `art/props/` the street props, `art/canon/` the original 128 px designs, `art/sources/` the stills a script starts from, and `art/projects/` the art for Abdurrahman's own projects, which git leaves out, and `art/app/` the app's icon. Scripts render into `art/out/`.
- `tests/`: the passes, `tests/testkit.py` and `tests/run_tests.py`. `tools/`: `tools/pack.py`, `tools/pack_skill.py`, which packs the city's skill for claude.ai, `tools/without_notes.py`, which the build takes the notes out of the two Python setups with, and `tools/open_c.py`, which opens the pixel font's c in the city's copy from the upstream file in `tools/fonts/`.
- `docs/`: `docs/nullovation-city-knowledge.md`, always loaded, its topics in `docs/knowledge/`, and the plans and reports. `.claude/rules/` has one note a topic, which names the code that belongs to it. `tools/knowledge.py` lists the topics and says what does not hold together.
- The root keeps `build.py`, `index.html` (the page it builds), `sw.js` (the app's service worker, built beside the page since a worker only looks after its own folder), the docs and the config, `.claude-plugin/` among it, from which claude.ai takes the city's skill. New files go in their folder, never the root.

## Setup, once per machine

- `pip install -r requirements.txt`: Pillow, NumPy and Playwright. The tests drive Google Chrome; if it is not installed, run `python -m playwright install chrome`.
- Node on the PATH, only for `art/slim_gifs.py`; it also uses gifsicle when that is on the PATH.
- scipy, only for `art/buildings/city_hall.py`; global-land-mask, only for the Projection Court scripts in `art/projects/`.
- On Windows, use `python` where these notes say `python3`.

## Build and test

- Build: `python3 build.py` writes the page to `index.html` at the root, and `sw.js` beside it. The repo keeps both and GitHub Pages serves them, so rebuild with every change; test17 fails when either is older than the source.
- Test: `python3 tests/run_tests.py` builds, then runs every pass, 12 at a time and the longest first, and prints one line per pass. The 12 are for the whole PC: runs going on at once, in this folder and its copies, share them, and one that has to wait says so. A pass that fails beside the others runs once more, alone, by itself; one that passes then is named in the last line and is no problem, so never run it again by hand. A pass the others' load would upset goes in `SOLO` in `tests/run_tests.py`, which runs it alone after the rest (none so far). `python3 tests/run_tests.py 9 16` runs only those; `-j 1` runs one at a time, in order. Logs go to `tests/data/logs/`, screenshots to `tests/shots/`.
- While working: `python3 tests/run_tests.py --changed` asks git what changed since the last commit (in a copy on a branch of its own, since it left main; `--since <commit>` for another) and runs only the passes that touches, plus test17 and any pass that failed when it last ran. It runs every pass instead when a core file changed (`CORE` in `tests/run_tests.py`: the model, the map, the project view, the util, store, gif and boot modules, the style, the body, the fonts, `build.py` and `tests/testkit.py`), when a file in `src/` has no pass found for it, or when half the passes would run anyway. It prints which passes and why.
- A pass waits for what it checks, never a fixed time it could skip: `ready(pg)` in `tests/testkit.py` after a load, `until` for a state to come about, and `ClaudeWork.pollNow()` for the Claude folder read at once rather than up to 3 seconds later. Where a check needs time to pass (a party's 30 seconds, a bubble's 14), `fast_clock(ctx)` before the page loads puts its clock in the pass's hands and `pass_time(pg, ms)` lets that time go by at once. A fixed wait stays only for sound, which keeps its own time, a rate, or something not happening.
- A pass never checks how the city words something: no label, tooltip, line or toast compared with a sentence, and no phrase looked for in the skill, a setup or a message to Claude. It checks what the words are for: the state, the task's own title, the count, the name the pass gave (`'3 of 8' in text(...)`), or `SOME` in `tests/testkit.py`, any words, where a row is compared whole. What was sent to Claude is known by its builder (`helper.made_by(message) == 'merge_prompt'`) or the page's own constant (`ROUND_LINE`). His word, Shorter Tests, Round 2: "we will change it and it will fail but you will think this is what we want so you will change the test, it saves guard nothing."
- A pass runs the T3 helper with `Helper(env)` from `tests/testkit.py`, which loads its code once in place of a new Python for every step, 0.3 to 0.5 seconds each on Windows; `helper.real` where a process of its own is what is checked.
- A pass takes the folder for its own files from `work_dir` in `tests/testkit.py`, never `tempfile.mkdtemp`: it is taken away when the pass ends, so no pass leaves folders in `tests/data` or the temp folder.
- A new file in `src/` that no pass names in its code gets its passes in `COVERS` in `tests/run_tests.py`; without them `--changed` runs every pass for it.
- A new pass goes in `PASSES` in `tests/run_tests.py`, and prints `no console errors`; test17 fails while one is missing from the list.
- The passes are named by number and topic, from `tests/test02_map.py` to `tests/test160_attack_section.py`. `tests/testkit.py` holds their shared paths, draws the files they upload, and sets up the test city every browser pass starts from, so the passes do not depend on what a new city starts with.

## Every change to the tool

- Bump the patch in `src/VERSION`: 1.3.1, 1.3.2, and so on, and add the version to `CHANGELOG.md`. The minor goes up only when Abdurrahman says so (0.2.0 on 28 November 2026, after 0.1.99; 0.3.0 on 6 December 2026, after 0.2.19). 1.0.0 is the attack system's build, at his word (18 December 2026, "I want the city to be 1.0.0 after this"); 1.1.0 came at his word on 29 December 2026, after 1.0.52, 1.2.0 on 1 January 2027, after 1.1.34, and 1.3.0 the same day, after 1.2.23; patches go on from there. The version shows as very small text under the side bar logo.
- When a change to a script in `src/setup/` needs a PC to run that setup again, raise its `SETUP` number: the city then says the one on the PC is old, under the logo and through whoever holds the reports (`src/js/69-setups.js`).
- Back every change with tests: add checks for new behavior, run `--changed` after each edit while working, then run all passes once before calling the work done, and fix or explain every failure.
- Look before presenting: open the screenshots of what changed, and for art, show side-by-side comparisons.
- Keep the knowledge true, in the topic it belongs to: how it works now, its code's row, its pass, the decision with his words, and what is open. Say it once, as short as it reads well.
  - When something replaces an older line, add a line under that one that begins `**Replaced since <version>:**` and says what holds now, and where. Never delete a decision or his words.
  - No history of versions and no test counts there: `CHANGELOG.md` and the logs hold them.
  - The short file changes only when a rule that holds everywhere does, or the list of topics.
  - A new module gets its row in its topic's Code and its place in that topic's note in `.claude/rules/`; test17 fails while one is missing.
- Never branch, commit or push, and never add or change a remote: Abdurrahman does all of git himself. Work in the folder and leave the changes for him to commit, unless he tells you to. He tells you to in an attack (since 1.0.0), where each task commits on its own branch and the merge thread commits and pushes, as `.claude/skills/nullovation-city/references/attack.md` says (The New Attack System, Round 1, B1); and when he presses Commit and push on your page in the city, or asks in his own words, where you commit and push as `.claude/skills/nullovation-city/references/commit.md` says (Commit and Push Button, Round 1, R2). Every commit follows that file's rules and never credits Claude. With an update to the city, send the commit message as its `commit` change, so he can commit with one press. After every build, end with the push description: a one-line summary, and a description as bullet points, one per addition or change, each saying what it is and what it does; each in its own code block, ready to paste into GitHub Desktop. It says what changed in the tool, as anyone would write it in a repo's history: no test counts or check numbers.
- Report briefly: what changed, the new version, and the test count.

## Moving between Claude Code and claude.ai chats

The source travels as `nullovation-city-source-v<version>.zip`, with one `nc/` folder inside. Chats in the Nullovation City project on claude.ai unzip it into `/home/claude`, which makes `/home/claude/nc`, and work there.

- To continue in a chat: `python3 tools/pack.py` writes the archive one folder up, beside this folder. Abdurrahman attaches it to the chat, and replaces the project's knowledge file with `docs/nullovation-city-knowledge.md` when it changed; its topics travel in the archive, in `docs/knowledge/`.
- When a chat delivers a new archive: once Abdurrahman has committed his work, run `python3 tools/pack.py --apply <path to the zip> --dry-run` to see what changes, then the same without `--dry-run`. It refuses an archive older than this folder. Then build, run the tests, and hand him the chat's report as the commit message.

## Decisions

- Ambiguous design, UI or content questions go to a decision wizard round through the `d-wizard` skill. When the answer can be reasoned out, reason it out directly instead of asking.
- When answers come back, report on them by question id, act on what was decided, and draft a follow-up round only for questions the answers opened.
- When Abdurrahman corrects something, rebuild it properly rather than patching around it.
- Only what you know: never invent tasks, facts, features or decisions. Plans and tasks hold only what was actually discussed.

## Writing

- Never use the em dash or the en dash, in anything: replies, files, code comments, UI text. Use a comma, colon, semicolon or hyphen. `build.py` refuses to build if one reaches the tool.
- Keep replies short, plain and direct, with concrete numbers and names.
- UI text is short and plain, in the voice the tool already uses.

## Art

- Art fidelity over reinvention: when refining a building, keep its original design, size and proportions, and add detail, color and character. Never simplify, shrink, or swap in a different design unless asked.
- The style: pastel sci-fi in SNES-era pixel art, colorful with a lead color, never white on white, a little strange. The city hall, Abdurrahman's own building, is the standard to reach.
- Building art is 256 px wide, true pixel art, 2:1 isometric, lit from the top left, with a 1 px dark outline, drawn on the plot geometry in `docs/knowledge/art.md`. Animations are GIFs with calm motion.
- Every GIF must decode exactly in the tool's own decoder. Optimize with `art/slim_gifs.py`, which keeps a file only if it decodes pixel-identical and smaller.
- Show redesigns and new buildings for approval before installing them in the tool.
- No image model runs here. Images are drawn in code, or made by Abdurrahman in a service such as PixelLab from the city skill's building prompts.

## Skills

The city's skill is in `.claude/skills/nullovation-city/`, where Claude Code loads it: one skill (since 0.1.72 in the repo; on claude.ai since 0.1.38) that writes a tasks file or a whole plan as JSON, which the tool loads with Load plan or tasks, sends updates into the city's inbox, and designs a project's building as three concepts (`.claude/skills/nullovation-city/references/builder.md`).

- It has a version of its own, `metadata.version` in its header, apart from the city's: bump it with every change to the skill. Its `compatibility` line says which city versions its parts need, a few words each.
- claude.ai turns a skill down past its limits: the description at most 1,024 characters, the `compatibility` line 500, the name 64. The plugin around it has a description of its own, at most 500: the short one in `.claude-plugin/marketplace.json`, never the skill's. test17 checks them, and `tools/pack_skill.py` packs nothing past them. When a line is full, shorten what is there rather than leave a version out.
- It is also the source of the skill on claude.ai, which Claude Code sessions outside this repo load. After changing it, `python3 tools/pack_skill.py` packs it as `nullovation-city.skill` into `AI-nullovation-city/`, one folder up, for Abdurrahman to upload; never zip it by hand. claude.ai can also take it from this repository by itself (`docs/knowledge/skills.md`, On claude.ai by itself).

`d-wizard`, for decision rounds, is not part of this repo: it has its own. Claude Code gets it from the personal skills folder (`~/.claude/skills/d-wizard/`), chats and Cowork from the claude.ai plugin.
