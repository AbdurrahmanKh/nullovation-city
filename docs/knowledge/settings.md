# Settings, Edit City, folder links

The tabs, where a setting is kept, Edit City, opening folders in File Explorer.

## How it works

### Settings (0.1.24)

The side bar turns into Settings, and back with its arrow, so the map stays in view and shows every change as it is made. It opens from the button at the foot of the side bar, the gear on the map's bar, or the comma key; Esc closes it, after ending Edit City. On a narrow window the gear opens the drawer on Settings.
- **The header:** the title, the back arrow, and a small ? that shows the controls guide: move, zoom, status, hop, shortcuts (right-click or F), step inside (a double-click, or F then Enter, since 0.1.56; Enter until then), add a task (+ Task since 0.1.76, Enter on the map since 0.1.56, or T, since 0.1.42), search (/), All tasks (L, since 0.1.53), Reports (R, since 0.1.43), a building's conversations large (the key left of 1, since 1.1.1), Settings (the comma key) and Esc. It leaves out moving buildings, which Edit City's bar teaches (0.1.25). On a touch screen it shows a phone's own guide instead (0.1.75, S1): drag, pinch, tap, hold, double tap, + Task in the menu with the keys under its line (Add a task on a card until 0.1.76), the menu and back.
  - **Replaced since 1.3.0:** the key left of 1, P, and Ctrl+Alt with that key from any window of the PC are the secretary's; a building's conversations open large with Shift and the key left of 1.
- **Tabs:** eight pixel-icon tabs, City, Life, Look, Sound (0.1.78), Projects, Saving, Links and T3 (0.2.9), with the tab's name under them; arrow keys move between them.
  - **Replaced since 0.3.18:** the tabs stand in two rows of four, each with its name.
- **Ground rules:**
  - Changes apply at once and are saved, with no toast; actions such as Export, Download palette and Test folder links keep theirs.
  - Until 0.3.17 a pink dot marked a setting that differs from its default, and its tab; since 0.3.18 there are none (UX inspection, D2, Round 3: "Remove the dots"; his note in Round 2: "honestly the dots reads as "unsaved" to me"), and Reset to defaults stays, with its Undo.
  - Each tab has Reset to defaults, except Saving, whose data file and backups folder are connections rather than preferences. Reset all settings, at the foot, asks first. Resets never touch the projects, the map, or the parks picked in Edit City.
  - It opens again on the tab, and at the place on the page, where it was left.
  - Traffic, Bubbles and Time of day are on the bar and in Settings, with the same choices and icons, in step.
- **City:** the map's size, with the Edit City button; street props on or off, each kind on or off, How many, from a quarter to twice today's props, and Deal again.
  - How many: each prop has its own draw, so more only adds props and fewer only takes some away; none moves. Bus stops keep their pattern up to today's amount, and above it some stand off it.
  - Deal again lays the props out anew by the same rules, kept until dealt again.
  - At today's amount with no new deal, the plan is today's.
- **Life:** Traffic; who is out: cars, buses, drones, Claude's airship (1.0.18), cyclists, walkers; two sliders from a quarter to twice today's counts, Street traffic (cars, buses and drones) and Walkers (people and cyclists); and Crowds round busy buildings. Walkers kept in takes the crowds too; with bus stops off, the buses drive past.
- **Look:** Time of day; Auto's hours, when night starts (7:00 PM) and day starts (6:30 AM), with dusk and dawn blending over the 90 minutes before each; Bubbles; Garbage (0.1.31), on or off; Ghosts (0.1.47), on or off; Motion; Postcard, the caption on or off, as on screen or doubled; and Download palette.
  - Motion: Full; Saver, at most 30 frames a second; or Still: no traffic, every building and park on its first frame, and bubbles that do not bob. Until one is chosen it follows the system: Still when the system asks for reduced motion.
  - **Shadows (Traffic Too Heavy, Round 1, A1):** the small shadows on the street, on by default, kept on this computer (`nullovation-city:shadows`). Off, nothing on the street casts one (map.md, The art style, Shadows). His note on A1: "even with this it is extra performance correct? if yes lets add a setting to turn it off."
  - **Rest while I am away (Traffic Too Heavy, Round 1, C1):** under Motion, off until he switches it on, which is what lets the browser ask him, once; kept on this computer (`nullovation-city:idle-rest`). Shown only where the browser can say that nobody is at the PC (Chrome and Edge on a computer); a line under it says when the browser did not allow it, and the switch stays off. What rests and what does not: map.md, A lighter city. Both are in the tab's Reset to defaults.
- **Projects:** rest days, picked by weekday from Saturday, and away until a date (with Clear).
  - Rest days count for neither One task per N days nor Work until finished; a building's reason says so.
  - Before the away date no system turns a building yellow or red; from that day every system counts from its start. Due dates count every day, rest or away.
  - Away also stops a late task's garbage growing (0.1.31): the city keeps the days away, from the day it is set to the day you are back, and Clear ends them today.
- **Saving:** the app, first, since 0.1.67 (The app, below); the data file; daily backups; Export and Import; and storage use: since 1.0.17 the city's size without its pictures, everything this site keeps here against what the browser allows, and the small settings in the 5 MB box they share with the site's other pages, with a bar and a warning near its limit (until 1.0.16, how much of about 5 MB the projects and settings took).
  - **Replaced since 0.3.23:** the order is the data file, Daily backups, Backup, The app, then Sync (sync.md, Sync and the app, set up in place).
  - Daily backups (Chrome and Edge): a folder picked once. The first time the city is open each day, before the day's changes, it saves `nullovation-city-daily-YYYY-MM-DD.json` there and keeps the newest 14. Only files with that name are counted and pruned, so exported backups in the same folder are never touched. One tab writes, the one the data file uses. Paused or failed shows under the logo too, with Allow or Pick the folder again.
- **Sound (0.1.78):** What plays, the bar's three choices in step with it, How often the city's own sounds come (0.2.6: Often, Sometimes or Seldom), and a volume for City sounds (0.1.79), Alerts, Character voices and Music (City sounds, below).
- **Links:** folder links in File Explorer, Get the setup, and Test folder links, which opens C:\Windows through a folder link; since 0.1.55 Decision wizard, your wizard's address, which Wizard it opens (the hosted wizard when empty; Wizard rounds in a task, above), and since 0.1.66 whether Wizard it opens the Wizard app or a Browser tab; since 0.1.28 Claude Code at work (above); and since 0.1.87 T3 Code: which tiles Open in Claude shows, Get the setup and Test T3 link (T3 Code, above), and The setups update themselves, off until allowed (What Claude Code tells the city, An old setup says so).
- **T3 (0.2.9):** how a task Claude works on in T3 moves: The T3 mark, The task, Drones and Working now, under a task as they make it, moving (T3 at work, below); and the most tasks a building's leader takes on Take it from here, 1 to 20, 6 until changed, which travels with the city (one-click.md). The T3 Code setup and its switches stay in Links.
- **Where each setting lives:** what the city is like travels in the data file and every backup: crowds, who is out, the sliders, street props, Deal again, the parks picked, Auto's hours, rest days, and away until with the days away. How this computer shows it stays in this browser: the Traffic, Bubbles and Time of day buttons, the camera, folder links, the data file, the daily backups' folder, motion, the garbage and ghosts switches, the postcard, the wizard's address (0.1.55) and whether it opens in the app or a tab (0.1.66), sound and its volumes (0.1.78), and how a task Claude works on in T3 moves (0.2.9).

### Edit City (0.1.24)

Opened from Settings, City. A bar over the map shows the size, Grow, Shrink and Done, and the map frames the whole city.
- **Lines:** each side has an arrow out that adds a line of plots on that side, while the city is under 11 plots that way, and an arrow in that takes off that side's outer line, only when the line is empty and the city is over 5 plots that way. So the city can be a rectangle, 5 to 11 plots each way. The arrows follow the map, and on a city bigger than the view they stay at its edge.
- **Rings:** Grow and Shrink, as before: a ring all round, while both ways stay within 5 to 11; Shrink only when the ring is empty.
- **Parks:** pointing at a park names its kind, and a click deals the next one. The picks travel with the city, kept by their place, so a line taken off and added back brings its picks back. Round all seven, back at the kind its place deals, the pick is dropped.
- **Buildings:** a plain drag moves one, with no hold, and a click does nothing. Outside Edit City, moving stays hold then drag with a mouse; on a touch screen a long press opens the wheel, so buildings move in Edit City only (0.1.75, G1).
- **Everything stays with its buildings:** a line or a ring moves the grid, not the city. Each plot keeps its place in the whole city, so parks, street details, crossings and props stay beside their buildings, and the view stays on them.
- Esc, Done, closing Settings, or planting a project ends it. Q and E do not hop in it.

### Folder links in File Explorer

A web page cannot open Explorer by itself, so a one-time setup adds a `nullovation-folder:` link type for the current Windows user.

- **The setup:** `nullovation-folder-links.ps1`, from Settings, Links, Get the setup. Test folder links there checks it once it has run. Run it from a normal PowerShell window, not admin:
  - Install: `powershell -ExecutionPolicy Bypass -File .\nullovation-folder-links.ps1`
  - Remove: add `-Uninstall`.
  - It waits for Enter before closing, so the result stays on screen; `-NoPause` skips that.
- **The helper:**
  - It reads paths forgivingly.
  - It opens a folder, or a file's folder with the file selected. A web page on a drive of this PC (.html, .htm) opens in the browser Windows uses for the web, whatever .html files belong to. It opens or runs nothing else. A PC set up before that (1.1.8) runs the setup again; until then a page is selected in its folder.
  - When it cannot open something, it shows a popup saying why.
  - It records each click in `%LOCALAPPDATA%\Nullovation City\last-link.txt`.
  - It tries to bring the Explorer window to the front.
- **Checking it from PowerShell:** `Test-Path 'HKCU:\Software\Classes\nullovation-folder'` should print True, and `Start-Process 'nullovation-folder:C%3A%5CWindows'` should open C:\Windows.

## Code

| File | Role |
|---|---|
| `72-settings.js` | Settings: the panel, its tabs (eight since 0.2.9, T3 last), dots and resets, and storage use; since Traffic Too Heavy (1 January 2027) Shadows and Rest while I am away, in Look (`shadows`, `idle` in `DEFS`) |

## Tests

- **test12_folder_links:** folder links. Since 1.1.8, on Windows, the helper itself run as Windows runs it, with what it would open written down: a web page on this PC opens in the browser by its address, any other file is only selected in its folder, and a folder opens as before.
- **test20_settings:** the panel: its three ways in and Esc, the seven tabs (six until 0.1.77), today's controls in their new places, the bar and Settings in step, no toast for a change while actions keep theirs, the dots, Reset to defaults and Reset all settings, reopening at the same tab and place, and the gear on a narrow window. It saves every tab, `tests/shots/200-settings-*.png`.
- **test21_city_settings:** the settings: who is out and both sliders, the 150 ceiling on 11 by 11, the crowds; street props by kind, How many (none moving) and Deal again; Auto's hours; Still and Saver; the postcard's caption and size; rest days and away until against fixed dates; Test folder links; daily backups in a folder held in memory (the day's copy, the newest 14, exported backups untouched, paused and Allow); storage use; and what a backup carries, imported into a fresh browser, with older backups bringing defaults.
- **test22_edit_city:** lines on every side and rings, on and off again, keeping every park, crossing mark, prop, building and the ground's pixels in place; rectangles from 5 to 11; a line with a building on it staying; park picks kept by place; and Edit City itself: the arrows and when they show, framing the city and keeping the arrows in reach on 11 by 11, cycling a park, dragging a building, Grow and Shrink, and the ways out. It saves `tests/shots/220-*.png` to `224-*.png`.
- **test80_settings (0.3.8):** the drop-ups, the zoom's ends, the sliders' words, Traffic off, Reset to defaults and its Undo, Sound's lines, the import's question and copy, no file picker, and Edit City on a phone.

## Decisions

### Decided: Folder links

- **Folder links:** the `nullovation-folder:` link type plus the one-time setup.

### Decided: Settings and Edit City

- **Settings and Edit City (7 October 2026, two wizard rounds: `wizard-rounds/2026-10-07-settings-round1.json` and `-round2.json`, answered in `nullovation-city-settings-round-1-answers-2026-10-08.json` and `-round-2-answers-2026-10-08.json`, one folder up from the source). Built at 0.1.24; section 2, Settings and Edit City.**
  - **The panel:** opens from both a Settings button at the bottom of the side bar and a gear on the bottom bar (P1); the side bar turns into Settings, with a back arrow (P2); tabs (P3).
  - **Today's controls (P4):** Map size, crowds, folder links, Download palette, Export and Import, and the data file move into Settings; the Controls guide moves behind a small ? in the header; Copy status brief with Open in Claude stays outside, beside This week; Traffic, Bubbles and Time of day are in both places, in sync.
    - Map size: Abdurrahman asked for Edit City, which shows the old Grow and Shrink, an arrow on each side adding a line in that direction, and a click on a park cycling its kind.
  - **Ground rules (P5, all approved):** changes apply at once with no Save button; Reset to defaults per tab, and Reset all settings at the bottom behind a confirm, settings only; a dot on a setting that differs from its default; the comma key opens and closes Settings; no toast per change, while actions keep theirs; it reopens where it was left. Taken as given: Esc closes it; a setting with a bar button shares its choices and icons and stays in sync.
    - **Replaced since 0.3.18:** there are no dots; Reset to defaults stays, with Undo (UX inspection, D2). Wherever an older line gives a setting its dot, it has none.
  - **Where settings live (S1):** the split. The city travels in the data file and backups: map size, crowds, who is out, amounts, street props, parks, Auto's hours, rest days, away until. The computer keeps the rest: the view buttons, the camera, folder links, the data file, the daily backups folder, motion.
  - **Now:** who is out (C1); amounts, as sliders to play with (C1); street props on or off and by kind, with an amount or distribution setting (C1), which became both a slider and Deal again (R1); parks, through Edit City (V1); the postcard's caption and size (V1); Auto's hours you set (V2); rest days and away until (U1); daily backups and storage use (D1); Test folder links (L1); motion (I1).
  - **Edit City (round 2):** an arrow out and an arrow in on each side, the arrow in only when the line is empty and the side longer than 5 plots (E1); in Edit City a building moves with a plain drag and a click does nothing (E2).
  - **The tabs (T1, all approved):** City (the map, Edit City, street props), Life (Traffic, who is out, the two sliders, crowds), Look (Time of day with Auto's hours, Bubbles, Motion, Postcard, Download palette), Projects (rest days, away until), Saving (the data file, daily backups, Export and Import, storage use), Links (folder links, Get the setup, Test folder links).
  - **Opening the city on a new computer (D2):** kept manual: a new browser starts a fresh city, and you import from Settings.
  - **Later:** the leader speech bubbles switch, with the leaders; a bin for deleted projects; Open in Claude options and desktop notifications, which would join the Links tab; interface size.
  - **Left out:** quiet nights, city moods, name labels, a default urgency for new projects, a calendar file, a theme, sound, and an Arabic interface.
    - **Replaced since 0.1.78:** the city has sound (sound.md).
  - **Reasoned while building (not asked in the rounds):**
    - Adding or taking off a line or a ring keeps the parks, street marks and props with their buildings, which Grow did not: it shifted every plot and dealt everything again by grid position. The map now keeps an origin, so each plot has its place in the whole city, and everything is dealt by that place.
      - Parks: round the origin each plot checks its neighbors nearer the origin, so no two neighbors share a kind and a park never depends on where the edge is. Today's cities keep every park.
      - Streets: the ring road deals its own marking too, unused, so a street that stops or starts being the ring road keeps its sidewalks. At the upgrade the ring road's sidewalks and verges, the asphalt grain and the grass under the parks were dealt once more; every park, prop and crossing mark stayed.
    - The sliders run from a quarter to twice today's counts in quarter steps, the props' slider too. Walkers off takes the crowds with them; at twice on a big map the walkers stay under the city's 150 people, and the crowds use what room is left.
    - How many props: each has its own draw, so the slider adds or takes away without moving any; a kind turned off only takes that kind away. At today's amount with no new deal, the plan is today's.
    - The park picks travel with the city, kept by their place, and no reset touches them: they are the city's layout, like the buildings' places. Back at the kind its place deals, a pick is dropped.
    - Motion follows the system's reduced motion setting until one is chosen; Still stops the traffic, holds every building and park on its first frame, and stops the bubbles bobbing. The postcard's options stay on the computer, like the view buttons.
    - Rest days and away until pause only the urgency systems; due dates count every day. From the away date every system counts from its start.
    - Daily backups: the copy is taken the first time the city is open each day, before the day's changes, and named `nullovation-city-daily-YYYY-MM-DD.json`, so pruning never touches exported backups, which are named `nullovation-city-backup-YYYY-MM-DD.json`.
    - The Saving tab has no Reset to defaults: the data file and the backups folder are connections, not preferences.
    - Paused or failed saving shows under the logo, so it stays in view over the lists and over Settings.
    - Edit City lives in Settings: closing Settings ends it, and Esc leaves Edit City first. It frames the whole city when it opens, and on a city bigger than the view its arrows stay at the view's edge.
    - The controls guide adds the comma key and Esc. At 0.1.25 Abdurrahman had Rearrange taken out of it: it read as if moving worked anywhere, and Edit City's bar teaches it.

## Open items

- Settings, later: the leader speech bubbles switch, a bin for deleted projects, Open in Claude options, desktop notifications, and interface size (section 6, Settings and Edit City).
