# Nullovation City: what holds everywhere

Always loaded, so it stays short: only what holds now, wherever you work. Everything else is by topic in `docs/knowledge/`, opened when a task needs it.

## What it is

- **The city:** Abdurrahman's personal project tracker, drawn as an isometric pixel-art city. Every project is one building, a company that is always alive whatever the project's status: click it for its status card, step inside for everything else.
- **The tool:** `index.html`, one self-contained page that runs offline, hosted on GitHub Pages and installed as an app on the PC and the phone.
- **His data:** in his browser, a data file and daily backups on disk, and a shared copy in a private GitHub repository that keeps his cities the same.
- **Claude in it:** through a folder on his PC that Claude Code's hooks, a watcher of T3 Code and the city all use (the Claude folder). The city sends tasks to T3, shows Claude at work, and takes its updates.
- **The source:** this public repository. `d-wizard`, for decision rounds, and the Decision Wizard have repositories of their own.

## How to use the topics

- **Open the topic before you answer or build.** Find it in the list below, or in the note that comes with a file when you open its code. A task often needs two or three.
- **A topic holds, in this order:** how it works, its code, its tests, its decisions (`### Decided: <name>`) and its open items. A long one: `grep -n '^#'` first, then read the parts your task touches, and always their decisions.
- **Its decisions are settled.** Build on them; do not re-argue one unless Abdurrahman reopens it. His own words are kept there: read them before you decide what he meant.
- **Before you propose something, search for it:** `grep -rnoiE '.{0,150}(one word|another).{0,250}' docs/knowledge` (the lines are long, so take a piece). Much was already asked, built, or left out for good.
- **A line that begins `**Replaced since` wins over the line above it.** The old one is kept for its why.
- **A pointer such as "section 2, Check T3", "above" or "below" is from when this was one file:** it names a heading. `grep -rn '^#.*Check T3' docs/knowledge` finds it.

## Rules that hold everywhere

**The city**
- A building never shows progress, stage or status: bubbles carry status, and garbage lies round it, never on it.
- No building is special, the city hall included: a feature goes on any building, by the state it is in.
- The city's data goes nowhere but his private sync repository.
- Draw anything new in the new art style, at the buildings' pixel size, and say whether the old style (Settings, Look) shows it.
- The city never waits for an animation: a count or a bubble changes at once, and the drones follow. On Still nothing moves.
- Only a finished task counts as work. Pinning, a shift, a mark, a leader, a sign or a T3 link moves neither Updated nor urgency.

**What he sees and presses**
- News comes from leaders, always; a toast only answers his own click. A message stays until he acts on it or it is no longer true, and a bubble that opens by itself waits for a break and for Quiet.
- State and buttons go on the row or box that is already there, not in a new section that gathers them, and stay small until opened.
- Red means it needs him. What does not need him stays quiet.
- A delete has Undo, or asks first and says it cannot be undone. Esc closes one layer, a list before its panel, and keeps a title, a description and a note as written.
- The focus goes back to what opened a layer, or on to the next item when one goes (`placeOf` and `backTo` in `00-util.js`). Arrow keys move the way they point.
- Times are on the 12 hour clock (`fmtTime`). Numbers are in the body font; the pixel font is for names and titles. A main button is the deep pink (`--accent-btn`).
- A setting applies at once, with no dot and no toast; what only explains sits behind a ?.
- The button that hands a task to Claude says Claude.
- A phone: fields of 16 px, buttons of 30 px, the words tap and hold, and no Claude folder, so nothing is sent to Claude or T3 from it.

**Claude, T3 and his PC**
- Nothing written in the Claude folder can start Claude on words of its own: a file there names a thing, the words are the city's or the watcher's, and a send goes only with his click. No T3 key that can write is ever kept.
- Never guess which conversation, folder or commit something belongs to: with nothing sure, show nothing.
- A change to a script in `src/setup/` that a PC must run again raises that script's `SETUP`, past the number on `main`.

## The topics

| Topic | Holds | Open it for |
|---|---|---|
| [attack](knowledge/attack.md) | The panel, starting, the rows, merges, the push, letting go, stopping, several at once, tracks, the wall of pictures, I'm leaving | anything of an attack while it runs, or its panel |
| [attack-waves](knowledge/attack-waves.md) | Analyze and its case board, waves, what waits for what, Auto start waves, a model for each task, the least model | an attack's analysis, waves or models |
| [attack-checks](knowledge/attack-checks.md) | Joining a finished task at its merge, two that disagree, Extra review, reading its code first | how an attack's work is joined, reviewed or read before it is committed |
| [one-click](knowledge/one-click.md) | Take it from here, a normal and a rushed one, the branch that comes back, the report of every attack | an attack a leader makes by itself, or the report of any attack |
| [tasks](knowledge/tasks.md) | The line over the map and its marks, repeats and copies, pins and the star, What is next, a task into a note and back, the first round of task ideas | adding or ticking a task, repeats, pins, the star |
| [all-tasks](knowledge/all-tasks.md) | The list of every open task, Create, Think and Errand, archiving and restoring | the All tasks panel, a task's shift, the archive |
| [description](knowledge/description.md) | A task's description and a note's text as Markdown, the editor, pictures in them, Full view | writing or reading a description or a note's text, Markdown anywhere |
| [rounds](knowledge/rounds.md) | Rounds and brainstorms on a task, Wizard it, answers, Done Answering, Later, Read, Quill's screen, Needs a round, Needs a mock | a decision wizard round or a mock on a task, the rounds that wait |
| [news](knowledge/news.md) | The News section, the bubble, message types and pages, what a card shows, Quiet, what stays and what goes, Claude's reports | a message, a bubble, the status card's leader lines, the News faces |
| [leader-panel](knowledge/leader-panel.md) | A building's conversations like a chat, the box, questions, pictures, links, Send later, Commands, the leader's voice inside, talks with no task | anything in the leader's panel, small or large |
| [leaders](knowledge/leaders.md) | Leaders, their faces, lines and editor, picking one, positions, Gus, Proxima and Quill as leaders | a leader, its face, its lines, a position |
| [secretary](knowledge/secretary.md) | Your secretary's side panel and its keys, her conversations, what she knows of the city, a problem that becomes a task, what you missed while away | her panel, the key left of 1, the bubble and the list after two hours or more away |
| [claude-code](knowledge/claude-code.md) | The hooks and the bubbles on a building, the Claude folder, the inbox and the summary, Claude's notes, Commit and push, how much of Claude is used, old setups | hooks, updates from Claude, notes by Claude, commits from the city, usage, the airship |
| [t3](knowledge/t3.md) | Sending to T3, the helper and its setup, the watcher, models and efforts, Ultracode, settling threads | how the city reaches T3, the T3 setup script, the agent list |
| [t3-threads](knowledge/t3-threads.md) | Check T3 and which conversation is whose, linking and unlinking, how a task at work moves and one that waits stops | the T3 mark on a row, which thread belongs to what, the drones on a task |
| [send](knowledge/send.md) | The Claude button's panel, Build it and Think, Chat, Cowork, Code and Terminal, every copy's format, the status brief | what a copy says, the panel that sends a task |
| [panels](knowledge/panels.md) | The project view, the task panel, the status card, links and notes, the shortcut wheel, the side bar, search, times, the UX inspection's fixes | a panel's layout, the keyboard, Esc, Undo, links, the wheel, the side bar |
| [settings](knowledge/settings.md) | The tabs, where a setting is kept, Edit City, opening folders in File Explorer | a setting, the map's size, the folder links setup |
| [map](knowledge/map.md) | The city map, zoom, streets and props, cars, people and drones, the new and the old art style, marquee signs, speed | anything drawn on the map, frame rate, the bar at its foot |
| [life](knowledge/life.md) | Celebrations, the push rocket, Saturday's parade, lanterns, street lamps, walkers and critters | something that moves in the city for fun |
| [cafe](knowledge/cafe.md) | The cafe, breaks, meetings, the leaders living in the city, special buildings, what Claude writes for it | the cafe, a leader's figure on the map |
| [urgency](knowledge/urgency.md) | Red and yellow, pace, building sleep, garbage and its points, Gus's report, ghost tasks | what makes a building red or yellow, garbage, ghosts, sleep |
| [reports](knowledge/reports.md) | Weeks, Records, the daily, weekly and monthly reports | a report, a count of finished tasks, the streak |
| [sound](knowledge/sound.md) | The city's sounds, alerts, how often, character voices and their editor, the pace of a line | anything heard |
| [sync](knowledge/sync.md) | The shared copy on GitHub, merging two cities, setting Sync up, the installed app | sync, the service worker, installing |
| [phone](knowledge/phone.md) | Touch, small screens, back, the mark keys, what a phone leaves out | anything that must work by touch or on a small screen |
| [data](knowledge/data.md) | Where the city is kept, the data model, storage keys, the data file, backups | a new field, a new key, saving, import and export |
| [code](knowledge/code.md) | The source tree, the core modules, the build, versions, moving between chats and Claude Code | where a file goes, the build, start-up |
| [tests](knowledge/tests.md) | Running them, only what a change needs, how a pass waits, why they were shortened | the runner, the test kit, a slow or flaky pass |
| [art](knowledge/art.md) | Sizes, the plot, night colors, GIF rules, the pipeline, the generic buildings | drawing or changing a building, a lot or a color |
| [art-projects](knowledge/art-projects.md) | Every building and leader made for a project, how it moves, the art library, what waits | a project's building or a character's picture |
| [pixellab](knowledge/pixellab.md) | The account, every recipe with its settings and cost, what was tried | before any PixelLab call |
| [skills](knowledge/skills.md) | The skill's versions, what claude.ai takes, the building designs | changing the skill or packing it |
| [history](knowledge/history.md) | The line that listed every version and every test run's counts, up to the split | only to look something up: nobody writes here any more |
