# Data and storage

Where the city is kept, the data model, storage keys, the data file, backups.

## How it works

### Data, storage, and backups

- A browser with nothing saved starts a new city with one project: Nullovation City, on the city hall.
- Everything lives in the browser on that computer; nothing is uploaded anywhere unless the city syncs (since 0.1.73, Sync above). Since 1.0.17 the database (version 3) sits in IndexedDB, in its `city` store, beside the uploaded art, the handles of the data file and the daily backups' folder, and since 0.1.73 sync's base (IndexedDB version 4 since 1.0.17); until then it sat in localStorage under `nullovation-city:v1`. Only the small settings stay in localStorage. Another browser or device does not see any of it, except through sync.
- **Where the city is kept (1.0.17):** his task "Emergency: Saving failed because browser storage is full. Export a backup now." ("I should never run out of space!"). `load`, `save`, `closing`, `keep` in `10-store.js`; `saveCity` in `20-model.js`; `behind`, `loadBase` and `saveBase` in `18-sync.js`; `StorageUse` in `72-settings.js`.
  - **What filled it, read from Chrome on his PC (25 December 2026):** localStorage holds 5,242,880 characters an address, shared by every page of it, and the city and the Decision Wizard are both on abdurrahmankh.github.io. 5,240,815 were used: the wizard's 220 rounds, answers and list 3,468,564 (66%), the city 1,681,592 (32%), its news 81,966, everything else under 9,000. Of the city's own, wizard rounds kept in tasks were 1,096,372, descriptions 251,422, Activity 116,640.
  - **In IndexedDB:** one record, `{ at, text }`, in the `city` store, where a browser allows gigabytes. A city found in the box moves there on opening, and leaves the box only once the write is on disk. Tried on his own storage: 22 projects the same, the box from 5.24 to 3.56 million characters, and a city five times the size saved with nothing said.
  - **The last change before the page goes:** a write that large may not finish as the page closes (1 of 30 lost when tried), so a save still being written then goes into the box too, with its time (`savedAt`), when there is room; the next opening, or another tab, takes the newer and empties the box.
  - **A city in the box from an older version,** a tab left open on it, is taken when it is this city, changed since; another city there, made new by one, is put aside in the `city` store, never taken.
  - **Other tabs** hear of a save by a BroadcastChannel, `nullovation-city`.
  - **A save that fails** says why, "Saving failed: this browser has no room left. Free some disk space. The city keeps trying; export a backup now." or "Saving failed. The city keeps trying; export a backup before closing.", and is tried again every 15 seconds, not only at the next change.
  - **A city that cannot be opened:** `nullovation-city:home` says the city lives in IndexedDB; when that cannot be opened the page says "The city could not be opened", with Reload, and never starts a new city in its place. Without IndexedDB at all the city stays in the box, as before.
  - **Never an older city over the shared copy:** while saving failed, sync went on from memory and kept its base ahead of the saved city, so a reload would have read the older city as this browser's changes and sent it over the shared copy. Now the base is kept only once the city is on disk; and at its first sync a city read from the box behind its base, or made new with a token kept, takes its own state as the base, so the shared copy comes whole and nothing old goes. The first says "This browser had stopped saving the city, so it took its newest from the shared copy."
  - **Kept when the disk runs low:** the city asks the browser to keep this site's storage (`navigator.storage.persist`), which Chrome, Edge and Safari settle without asking you; not in Firefox, which would ask.
- Export makes one JSON backup with the map, the city's settings, the leaders with their portraits (0.1.51), and every project with its uploaded art. The art is stored as text, about a third bigger than the image. Import restores them all; a backup from before 0.1.24 brings default settings.
- Pictures in a description or a note are files in the Claude folder, `pictures/`; the city, its data file, its backups and the shared copy hold only their names (description.md, Pictures in a description).
- Daily backups keep a dated copy a day in a folder of your choosing, the newest 14 (Settings, above).
- On a new device you import the data file or a backup, then connect the data file again; a first-launch prompt was decided against for now. Since 0.1.73 a device can connect sync instead and take the shared copy.
- **The data file:** a JSON file on disk, picked once, that the tool rewrites on every change (File System Access API).
  - A busy file gets quiet retries after 1, 3, and 8 seconds.
  - Failures name their cause: "moved or deleted" offers Pick the file again; "busy" offers Try again; ended permission becomes "paused" with Allow.
  - Only one tab writes at a time: the one in use. Other tabs stand by.
  - The tool never reads the data file back by itself. On a new device you import it.
- Storage keys:

| Key | Holds |
|---|---|
| `nullovation-city:v1` | The database until 1.0.16; since 1.0.17 only without IndexedDB, or for a moment when the page closes on a save |
| `nullovation-city:home` | `db` once the city lives in IndexedDB (1.0.17) |
| `nullovation-city:light` | Time of day choice |
| `nullovation-city:bubbles` | Bubbles choice |
| `nullovation-city:traffic` | Traffic on or off |
| `nullovation-city:crowds` | Crowd size before 0.1.24; read once into the city's settings |
| `nullovation-city:explorerLinks` | Folder links setting |
| `nullovation-city:motion` | Motion, when chosen |
| `nullovation-city:postcard` | The postcard's caption and size, when not the default |
| `nullovation-city:garbage` | Garbage on or off |
| `nullovation-city:ghosts` | Ghost tasks on or off (0.1.47) |
| `nullovation-city:lanterns` | Lanterns (1.0.33): the time up to which they have flown, and `off` when switched off |
| `nullovation-city:lamps` | Street lamps on or off (1.0.31) |
| `nullovation-city:shadows` | The street's small shadows on or off (Traffic Too Heavy, 1 January 2027) |
| `nullovation-city:idle-rest` | Rest while I am away, on or off: the map at rest with nobody at the PC (Traffic Too Heavy, 1 January 2027) |
| `nullovation-city:gus` | The days Gus last spoke: the day's first open and each alarm |
| `nullovation-city:gusMin` | Gus shrunk to his face in the side bar (0.1.33 to 0.1.58); removed since 0.1.59 |
| `nullovation-city:news` | The leaders' news (0.1.59; since 1.1.11 with the rounds left for later): what waits unread, what was said, how far behind each building was, the day due today was said, and the week; since 0.1.68 Claude's reports |
| `nullovation-city:news-room` | How tall News was when the page was last left, the room it keeps until it starts (1.2.23) |
| `nullovation-city:celebrate` | The day each milestone last threw its party (0.1.46) |
| `nullovation-city:cafe` | The Nullovation Cafe: the talk last heard of, how many of its breaks were heard, how long until the next one, and a break asked for and not in yet (1.1.13) |
| `nullovation-city:cafeMeeting` | The meeting Claude is writing, until it is in, and the model and effort used last |
| `nullovation-city:settings` | Settings' tab and the place on each page |
| `nullovation-city:fileWriter` | Which tab writes the data file |
| `nullovation-city:claudeSeen` | Claude Code sessions whose finish you have seen, by session |
| `nullovation-city:wizard` | Your wizard's address, when not the hosted one (0.1.55) |
| `nullovation-city:wizardHint` | Whether Wizard it has said, once, to give the wizard the wizard-rounds folder (0.1.55) |
| `nullovation-city:wizardOpen` | `tab` when Wizard it opens a browser tab rather than the wizard app (0.1.66) |
| `nullovation-city:sync` | Sync (0.1.73): the repository, the token, the branch, whether it is paused, and the time of this city's last change. This browser only |
| `nullovation-city:syncWriter` | Which tab syncs, renewed with each check (0.1.73) |
| `nullovation-city:artChanged` | A picture stored or taken out, so the other tabs load it (0.1.73); set and taken out at once, so nothing is kept |
| `nullovation-city:sound` | Sound (0.1.78): All sounds, Events only or No sound, the volumes of City sounds (0.1.79), Alerts, Character voices and Music, and how often the city's own sounds come (0.2.6) |
| `nullovation-city:claudeFolder` | The folder picked in Open in Claude's panel, by building, when it is not the first (0.1.63) |
| `nullovation-city:rockets` | Since 1.0.36, the push rockets waiting for their buildings, and the pushes that already had one (200 at most) |
| `nullovation-city:t3Agent` | The agent and model a T3 send uses, by building, when it is not T3's default (0.1.87) |
| `nullovation-city:t3Effort` | The effort a T3 send on a model uses, by building, when it is not Extra high (0.2.11) |
| `nullovation-city:t3OwnPicks` | Since 1.3.15: that what an attack's tasks and Analyze run on was copied once from the building's pick. They sit in the two keys above, as `<building>:attack` and `<building>:analyze` |
| `nullovation-city:t3Models` | The Claude models T3 offers and its default models, as the watcher last said them, for when it is away (1.0.13); since 1.3.13 T3's Claudes too, by name |
| `nullovation-city:t3Account` | The Claude account the city is on, where T3 has two, as last picked or heard from the watcher; the pick itself is `t3/account.json` in the Claude folder (1.3.13) |
| `nullovation-city:usage` | How much of Claude is used, as the T3 watcher last said it, for the next opening (1.0.18) |
| `nullovation-city:t3Held` | Sends held while T3 is closed, by their id: the building's and task's ids, the folder, the message, the agent, effort and thread (0.3.32), and the tasks an analysis reads |
| `nullovation-city:attackView` | `list` or `tracks`, how the Attack panel shows an attack |
| `nullovation-city:attackSeen` | The attacks over that you have looked at, so the button's tick goes, and since 1.0.25 a tile's (1.0.14; one by one since 1.0.25) |
| `nullovation-city:t3Talks` | Talks sent from the city, by their T3 thread: the building's id, the question, the environment, kept 21 days (1.0.15) |
| `nullovation-city:chatSent` | What you wrote in the leader's panel until T3 shows it, a day, and what was not sent and your answers to Claude's questions, 21 days (1.1.1) |
| `nullovation-city:skill` | The skill's version this city has and when it came, and when Claude was sent to update the one on claude.ai, with its conversation |
| `nullovation-city:chatLast` | The building last talked to, for Shift and the key left of 1 (1.1.1) |
| `nullovation-city:secretary` | The secretary's conversations, 40 at most: each one's T3 thread, title, when it was last seen, what was added in it and sent on from it, and what came of it; her folder; the ones you closed; and for 16 hours what you missed and the words that went straight to a leader (secretary.md) |
| `nullovation-city:lastHere` | When a hand was last on the city, in any of its windows, for While you were away |
| `nullovation-city:attackFold` | `1` while the Attack section of the leader's panel is folded (1.1.27) |
| `nullovation-city:chatFiles` | What each message sent from a leader's panel held, its pictures and files, by T3's id for the message, kept 20 days (1.1.12) |
| `nullovation-city:t3Sure` | The T3 thread each Claude Code session was paired with, by the session: its id, environment and title, kept 21 days, so Check T3 reaches it once the watcher no longer lists it |
| `nullovation-city:setupsUpdate` | `1` once he let the setups on this PC update themselves |
| `nullovation-city:setupTries` | For each setup that could not update itself: its number, how many tries failed, and when the last one counted was |
| `nullovation-city:t3Settled` | The conversations T3 last said are settled, by thread, with when, kept 21 days: the big T3's tick (1.1.5) |
| `nullovation-city:parade` | The week, by its Saturday, whose parade was seen (1.0.27) |
| `nullovation-city:proxima` | What Proxima's reports read and said (0.1.45), and the street parties not heard yet (0.3.32) |
| `nullovation-city:openTiles` | `t3` or `claude` when Open in Claude shows T3 only or Claude only (0.1.87) |
| `nullovation-city:ui` | Interface state |
| `nullovation-city:art`, `:dataFile`, `:dataFolder` | Art and data file storage; the daily backups' folder is the `backupDir` handle in IndexedDB, and the Claude folder the `claudeDir` handle |

## Code

| File | Role |
|---|---|
| `10-store.js` | IndexedDB storage for the city since 1.0.17 (`load`, `save`, `closing`, `settled`, `why`, `onOther`), art, the file and folder handles and, since 0.1.73, sync's base (`getSync`, `putSync`, `dropSync`); it tells Sync of every picture stored or taken out |
| `15-datafile.js` | The data file: saving, retries, named causes, one writer across tabs |
| `16-backups.js` | Daily backups: the folder, the day's copy, keeping the newest 14 |

## Data

### Data model (database version 3)

- **Database:** `{ app: 'nullovation-city', version: 3, world: { nu, nv, ou, ov }, city, leaders: [], projects: [] }`; `leaders` since 0.1.51, empty when missing.
  - `world`: the map is `nu` plots along u (down to the right on screen) by `nv` along v (down to the left), and its plot (u, v) is the city's plot (u + ou, v + ov). Before version 3 it was `{ size }`, square, at the city's origin, and older data still reads that way.
  - `city`: the city's settings, which travel with it: `crowd`; `cars`, `buses`, `drones`, `cyclists`, `walkers`; `street` and `walk` (0.25 to 2); `props`, `busstop`, `vending`, `billboard`, `bin`, `amount` (0.25 to 2) and `deal`; `night` and `day` (HH:MM); `rest` (weekdays, 0 for Sunday) and `away` (YYYY-MM-DD); `awaySpans`, the days away as `[from, back]` pairs of YYYY-MM-DD, the last 12, which a late task's garbage does not grow on (0.1.31); and `parks`, the kinds picked in Edit City, by the city's plot as `"U,V"`; since 1.0.41 `analyzeMin`, `{ model, effort }`, the least Claude may pick when it analyzes an attack, an empty model for any; `oneMost`, the most tasks a building's leader takes on Take it from here (1 to 20, 6). Since 1.1.13 also the Nullovation Cafe: `cafe`, the building itself once built (`{ id: 'cafe', special: 'cafe', name, plot, flip, sign, builtAt }`), `cafeTalks`, the last 30 talks, `cafeHour`, when Claude writes each morning (HH:MM, 08:00), and `cafeAgent`, `{ model, effort }`, an empty model for Sonnet 5.6, never Low (section 2, The Nullovation Cafe). Defaults are `CITY_DEFAULTS` in `20-model.js`.
- **Project:**
  - identity: `id`, `name`, `description`, `deadline`, `progressOverride`;
  - marks (0.1.39): `pin`, the id of the task pinned as next, and `star`, the id of the city's starred task, each empty when unset; at most one project in the city has a `star`;
  - `leader` (0.1.51): the id of the leader who leads it, or empty;
  - content: `todos`, `links`, `milestones` (`{ id, name, collapsed }`, and `archiveCollapsed` while folded in the archive, 0.1.50), `notes`;
  - placement and art: `plot: { u, v }`, `art: { has, includesPlot }`, `generic` (a generic building's id, or null), `flip`, `particles` (one of `PARTICLE_IDS`, 0.1.46; stars when missing); `sign` (0.3.27), its marquee sign, only what differs from a new one (section 2, Marquee signs);
  - history: `activity`, the log that busyness reads: `{ at, text }`, and `ref` on Claude Code's finish lines (0.1.37), which keeps each from being written twice;
  - `attacks` (1.0.0): its attacks, at most 30, `{ id, at, end, folder, pushed, tasks: [{ id, key, title, branch, ra, merged, version }] }`, `ra` the title of the round a task had answered as it joined ('' with none), `end` once over and `merged` and `version` once a task is merged, since 1.0.21 `let` once it was let go of, and `stopped` and `dirty` on an attack that was stopped; since 1.0.24 `review: true` on an attack with Extra review, and a task's `review`, its report; since 1.0.32 `readFirst: true` on one whose merges wait to be read; since 1.0.35 `mock: true` on a task asked for a mock as it joined; a task's `report`, what its Claude says of it; `one`, `branch`, `back`, `untested`, `kept` or `thrown` on one its leader made by itself, its tasks with `out`, `led` or `stays` (one-click.md); what a running attack is doing comes from the watcher, never kept (section 2, The Attack System); synced one by one, as tasks are;
  - `attackPlan` (1.0.23): what goes together in its attacks, the model each task runs on, and whether the next group starts by itself (section 2, The Attack System, What goes together); also Extra review (1.0.24) and I read the code first (1.0.32), as you left them, and `adder` (1.3.15), what the tasks you add to its running attack run on, `to` naming that attack;
    Since 1.3.1 `looks`, what Extra review looks at, and on an attack `final`, `whole`, `tab` and its tasks' `look` and `commit`;
  - `reviews` (1.3.1): the reviews asked for beside a commit, at most 30 since 1.3.12, 10 before (all of it in attack-checks.md, Extra review, made a feature, and How it was built);
  - `commands` (1.2.21): its own commands in its leader's list, `{ id, name, text, icon }`, `icon` one of `COMMAND_SIGNS`; missing when it has none. Two cities merge them one by one (leader-panel.md, The leader's commands);
  - urgency: `urgency: { system: 'none' | 'finish' | 'pace', days, lastWorked, pickedAt }`, and since 0.3.21 `sleep: { until }` while it sleeps (until empty: until you wake it) and `woke`, its last wake (section 2, Building sleep);
  - timestamps: `createdAt`, `updatedAt`.
- **Task:** `{ id, text, description, done, doneAt, due, milestoneId }`, with dates as YYYY-MM-DD; since 0.1.42 also `repeat`, when it repeats, and `waiting: true` while a ticked repeat waits for its due date (section 2, Recurring tasks and one-line adding); since 0.1.49, on a done task, `archived: true` with `archivedAt`, and `archiveFrom`, the day its 7 days count from after a restore (section 2, The archive); since 0.1.53 `shift`, one of `create`, `think` or `errand`, when it has one (section 2, All tasks and shifts); since 0.1.55 `round`, its decision wizard round, `{ title, file, folder, q, a, marked, at }`, with `went: true` once Claude went on without your answers (1.0.20), `by: 'claude'` while its answers are Claude's (section 2, Wizard rounds in a task), and `later: true` while it is left for later (1.2.20), and since 0.3.25 `needRound: true` while it is marked Needs a round, and since 1.0.35 `needMock: true` while it is marked Needs a mock; since 0.1.90 `threads`, the T3 threads its sends started, `[{ id, env, agent, kind, title, at, last }]`, at most 12, and since 0.2.11 a thread's `effort`, one of `low`, `medium`, `high`, `xhigh`, `max` (or `ultrathink` on one started before 1.0.28), when the city named one, and `ultracode: true` when it started with Ultracode (section 2, T3 Code); since 1.0.21 `left`, the branch an attack left its work on (section 2, The Attack System, Letting go, and stopping it).
- **Note:** a `title`, `text`, and `at` timestamp; since 0.1.71 also `icon`, and on one of Claude's `by: 'claude'`, its `kind` and `updatedAt` (section 2, Claude's notes). A task may carry `notes`, its own.
- **Leader (0.1.51):** `{ id, name, role, color, portrait, createdAt }`: `color` is #RRGGBB, `portrait` says whether the art store holds one under `leader:` and the id; since 0.1.82 `voice`, once one is saved, and since 0.2.4 from the start for a new leader (section 2, Character voices); since 0.2.15 `positions`, the positions it holds, and `ships`, for Gus, Proxima and Quill (section 2, The City Council). Since 1.1.13 also `talks`, how it talks, up to 700 characters, which Claude reads when it writes the cafe's talk (section 2, The Nullovation Cafe), and `mark`, the mark in its stamp on reviews, once one is picked (`lens`, `feather`, `bell`, `letter` or `glass`). A project's `leader` holds a leader's id, or is empty. The city's `council` (0.2.15) says the three were seated, and `secretary` that the secretary's desk was given out once. In a backup each leader also carries `portraitUrl`.
- **Link:** `{ id, label, url, icon, shortcut }`; `icon` is one of `LINK_ICONS`, and `shortcut` is true unless turned off. `MAX_SHORTCUTS` (8) is how many a wheel shows.
- **Constants:** `WORLD = { NU, NV, OU, OV, S: 4, GAP: 2, MARGIN: 2, TW: 32, TH: 16, MIN_N: 5, MAX_N: 11 }`, set from `world` by `setWorld`.

## Tests

- **test04_seed_data:** the data version (3), the map and the city's settings in the data file, Grow and Shrink in Edit City, and the real start: a browser with nothing saved gets one project, Nullovation City.
- **test14_data_file:** the data file.
- **test105_storage (1.0.17):** a city from before moved out of the box into IndexedDB, the box emptied; the box filled to its last character and the city still saving and opening whole; Storage use with the box full and free; twenty changes made the moment before a reload or a close, on a city of 1.2 million letters, none lost; which city wins when the box holds one too (left by a page closing, by a tab on an older version, behind, or another city put aside); another tab following; no room in the browser, its words, and the save tried again by itself; no IndexedDB; and a city that cannot be opened said, with no new one started. test46 checks a city opened behind what it had synced, and one gone from the browser, both taking the shared copy with nothing sent, and the base kept back while saving fails. It saves `tests/shots/1050-storage-full-box.png` to `1053-no-city.png`. Passes that read the saved city use `Store._test.text()`.

## Decisions

### Decided: The data file

- **The data file:** quiet retries, named causes, one writer across tabs.

### Decided: Storage Full

- **Storage Full (25 December 2026, 1.0.17, Abdurrahman's task "Emergency: Saving failed because browser storage is full. Export a backup now." in Nullovation City Hall, Important):** "I need to solve this right now! I should never run out of space! lets break down what are these 5 MB and if we can move things out of the browser. and suggest solutions to never see this again!" No round. First his way out, in the chat: two answered rounds deleted in the wizard, their files checked in `wizard-rounds`, which let the city save again without a reload. Section 2, Where the city is kept.
  - **Reasoned at the build, not asked:** the city moves to IndexedDB, where its pictures already are, rather than trimming what it keeps; one record, as before, rather than one a project; the small settings stay in localStorage; nothing the city keeps was cut, the wizard rounds in tasks included; an older city never goes over the shared copy.
  - **The wizard** keeps its rounds in the same 5 MB box, about 300 KB more a week, so it needs the same move, in its own repo: a task in the city, in Decision Wizard.

## Open items

- Where the city is kept (section 2): built at 1.0.17 and waits for his push and a reload in every window of the city. The Decision Wizard still fills the 5 MB box: 128 KB were free on 25 December before the city's move, about 1.8 MB after it, about six weeks at its pace; the city then keeps saving, but the wizard, and the city's small settings and news, would not. His daily backups were not set up (no daily copy in his Backups folder) and his data file was last written on 24 October.
- Two tabs of one city (found at 0.2.15, not changed): a tab follows another's save 250 ms after it (`follow` in `18-sync.js`), reading the city from storage; a change made in the first tab and not yet saved (the 300 ms before `persistSoon` writes it) is lost to that read. Seen in test46 when the timing moved, which now waits for the second tab's opening save to land. Rare by hand; mending it means merging the two, or flushing first, which loses the other tab's change instead.
