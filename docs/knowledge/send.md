# Claude's panel and the copies

The Claude button's panel, Build it and Think, Chat, Cowork, Code and Terminal, every copy's format, the status brief.

## How it works

### Copy for Claude formats

No copy carries the project's About any more (until 0.1.26 every copy ended with it). Since 0.1.63 every copy is made with Copy in Open in Claude's panel, which says what it copied ("Task copied for Claude.", "Note copied for Claude.", "Milestone copied for Claude, with its tasks.", "Status copied. Paste it into Claude.", "Status brief copied. Paste it into any Claude chat."); until 0.1.62 tasks had Copy task, notes and milestones Copy for Claude, and the project and the side bar Copy status and Copy status brief. A note's card keeps its small copy icon.

| Copy | Opens with | Then |
|---|---|---|
| Task | `# Task: <title>` | Project, milestone, due date, the repeat if any, the shift if any (0.1.53), state (open, done, done and in the archive, or ticked and coming back on a date), the description, and its wizard round with where it stands and where its file is, or its answers written in for a chat (0.1.55) |
| Note | `# Note: <title>` | Project, when it was written, and the note |
| Milestone | `# Milestone: <name>` | Project and progress (archived tasks counted); every open task with its due date, repeat and full description; the repeats waiting for their next date; then the done tasks as a list, those in the archive left out (0.1.49) |
| Builder card | `# Nullovation City builder card` | Project name and size signals (open and done tasks, milestones, notes, links), description, milestones, open and done tasks. Abdurrahman may add his own idea for the building under it. |
| Status brief | `# Nullovation City status, <date>` | Every project at once: since 0.3.20 a summary first, then the projects most urgent first (below) |

Since 0.1.51 a task's, a note's and a milestone's copies, and a project's status (so the status brief), carry `Leader: <name>, <role>` after the project when the building has a leader.

Since 0.3.20 the status brief opens with a summary (UX inspection, D1, picked in Round 3: "A summary, then the most urgent", his note: "What is starred and what is pinned too"), under `## Summary`: the red buildings and the yellow, each with why (`urgencyOf`'s reasons), or "No building is red or yellow."; what is overdue and what is due this week (the side bar's next 7 days), each task with its building and its due words, or "Nothing overdue." and "Nothing due this week."; the starred task; the pinned tasks. Lists stop at 15, "and N more" after. Then each project's status, the red first, then the yellow, then the rest, the most to do and the soonest due first, then by place on the map; the finished ones, with tasks and none open or coming back, in one line at the end, "Finished, every task done: ...". Until 0.3.19 every project in map order, about 47,000 characters for his city, with nothing on which were red, yellow or behind their pace (F10.11). Garbage stays out of it. `statusBrief` in `65-recap.js`.

Since 0.1.36 every copy for Claude (a task, a note, a milestone, a project's status, the status brief) ends with `REPORT_LINE`, "When you finish, send Nullovation City an update with the nullovation-city skill." The builder card does not. Since 0.1.55 a task's copy sent by Think (Make a wizard round until 0.1.62) ends with `ROUND_LINE` instead, and since 0.1.63 with Make a brainstorming round ticked, `BRAINSTORM_LINE` (Wizard rounds in a task, above).

Pictures in a description or a note are named by their full path in every copy, with a line that asks Claude to open them; a chat gets a few words in their place (description.md, Pictures in a description).

### Open in Claude

Open in Claude wears the Claude icon (the chat icon until 0.1.26): in the task, milestone and note panels, on What is next, in an archived task's panel, beside the project's status in the About, as Status brief under This week in the side bar (0.1.64), and since 0.1.64 as the Claude icon alone on each task in Due this week and All tasks. Since 0.1.63 it opens a small panel (Open in Claude Panel, Round 1, and Abdurrahman's sketch), a menu until then. It opens the Claude desktop app through the app's `claude://` links, or Claude Code in a terminal through its own `claude-cli://` link, with the same text filled in and ready to send:
- **Replaced since 0.3.16:** every button that hands to Claude says Claude (panels.md, The UX inspection's fixes, X20).
- **The T3 tile (0.1.87):** first in the row, it starts a T3 Code thread in the panel's folder with the text already sent, on the agent named under it (T3 Code, below). Settings, Links, T3 Code says which tiles show: T3 and Claude (the default, six tiles in a panel 404 px wide), T3 only (the T3 tile and Copy) or Claude only (the five below, as before).
- **Five tiles in a row:** Chat, marked "no folder"; Cowork, with its own icon since 0.1.63 (two figures; the folder icon is for folders); Code; Terminal; and Copy, which only copies the text and says what it copied (A1). The status brief's panel (0.1.64) puts Copy first, as a wide row, Copy status brief, with the four Claude tiles under it. On a touch screen, since 0.1.75, the panel is Copy alone, as a wide row, with a task's Build it and Think over it, and no folder (B4): the desktop app's and the terminal's links cannot open on a phone.
  - **Chat:** a new chat.
  - **Cowork:** a new task in the panel's folder. Since 0.1.63 one folder only, and no file links, except a task's round file, attached when its full path is known (Wizard rounds in a task, above); until then every local folder and file link of the project.
  - **Code:** a new Claude Code session in the panel's folder. Without a folder link it is greyed out, saying it needs one.
  - **Terminal (0.1.37):** Claude Code in a new terminal (Windows Terminal first, then PowerShell, then cmd) in the panel's folder: `claude-cli://open?q=<text>&cwd=<folder>`. Its own icon, a terminal with a prompt. Greyed out without a folder on this computer: a network path or one with `..` does not count, though Code still opens there. Claude Code registers the link the first time it gets a prompt in a terminal on the computer.
- **The folder (0.1.63):** under the tiles, "Folder: <path>": the project's first local folder link. With two or more, the line is a button with > (∨ while open) that lists them, each by its name over its full path; the one picked is kept for that building in this browser (`nullovation-city:claudeFolder`), and picking the first again forgets it. With none: "No folder link: Code and Terminal need one." ("T3, Code and Terminal" since 0.1.87, "T3 needs one." with T3 only). A copy with no project, the status brief, says "No project folder: Chat, Cowork or Copy." Until 0.1.86 a single folder's line read "Folder:<path>" with no space, a flex row dropping it.
- **Build it and Think (0.1.63, A2):** a task's panel, in the task panel and What is next while the task is open, has two tabs over the tiles: Build it, with the Claude icon, picked each time it opens (since 0.1.77 Think for a Think task, Shifts, redrawn, above), which sends the task to do; and Think, with the wizard's hat, which sends the task's copy asking for a decision wizard round about it, or with its checkbox, Make a brainstorming round (unticked each time), a brainstorm (Wizard rounds in a task, above). The tiles and the folder are the same in both; Copy copies what that tab sends ("Copied: asking Claude for a wizard round on this task." or "...a brainstorm on this task."). A done task, a note, a milestone, a project's status and the status brief have no tabs. From 0.1.55 to 0.1.62 a second row, Make a wizard round, did Think's job. A copy's text can differ by where it goes: a chat gets a round's answers written in.
- **Keys:** the focus goes to the tab picked, else the first tile it can use; the arrow keys move along the tabs or the tiles; Esc, a click elsewhere, scrolling the page or resizing it close the panel, the focus back on the button. At most 344 px wide, narrower on a narrow window.

Nothing is sent by itself: Claude shows the text and waits. The text also goes on the clipboard, for a computer without the app. The app fills in about 14,000 characters, so a text over 13,500 opens Claude empty and stays on the clipboard to paste; the terminal link fills in at most 5,000, so Terminal does the same past 5,000. The app always asks before using a folder a link passes to Cowork or Code ("Folders passed through a link are treated as untrusted"), and the city cannot turn that off. The more menu also has Builder card in a Claude chat. Esc closes the panel before anything else.

## Code

| File | Role |
|---|---|
| `65-recap.js` | The week's dates (`weekStartOf`, `weekLabel`), `addedTodo`, the project's status and the status brief; the weekly recap and Your week until 0.1.82; since 1.1.24 the small button that copies what it sits by (`copyBtn`) |
| `67-claude.js` | Open in Claude: its panel (0.1.63; a menu until then) with its tiles, Copy, the folder and its pick, and a task's Build it and Think (`forTask`, 0.1.64), the button as words or the icon alone and the status brief's Copy first (0.1.64), Copy alone on a touch screen (0.1.75), Think first for a Think task (0.1.77), and the `claude://` and `claude-cli://` links it builds; since 0.1.87 the T3 tile first in the row, its agent line, and the tiles Settings says (`T3.tiles`) |

## Tests

- **test18_open_in_claude:** Open in Claude, the panel since 0.1.63: the five tiles in every place and no tabs but on an open task, the links for Chat, Cowork, Code and Terminal with the one folder (Cowork with no file links), the folder line and its > with several folders, picking one and keeping it for the building, Copy and its toast, Esc and the focus, a task's Build it and Think, the brainstorm box and Think's Copy, What is next, a milestone's, a note's, Arabic text, a text over each limit, the builder card, no folder link, a network folder (Code on, Terminal off), the status brief, a click elsewhere, and a 390 px window. It saves `tests/shots/oc-1-status-panel.png` to `oc-5-brief-panel.png`.

## Decisions

### Decided: Connect to local Claude

- **Connect to local Claude (0.1.19):** Open in Claude beside every Copy for Claude, offering Chat, Cowork and Claude Code through the desktop app's `claude://` links. The text is filled in, never sent.
  - **Replaced since 0.1.63:** it is a panel, named Claude, with T3 first, then Chat, Cowork, Code, Terminal and Copy (Open in Claude, above; t3.md).

### Decided: Connecting to local Claude

- **Connecting to local Claude (9 October 2026, Abdurrahman's task "Design in details, connecting to local Claude" in Nullovation City Hall, Quick Wins). The plan went to `wizard-rounds/2026-10-09-local-claude-round1.json`, one folder up from the source; its first piece, Claude Code at work, is built at 0.1.28 (section 2).**
  - **Asked for:** design in detail what Open in Claude can do to make work faster, not cosmetics; and a building that looks like it is working while Claude works on it, until Claude finishes, with a solution for Claude, Cowork, Claude Code and Claude Code in the terminal; then pick the simplest thing and build it alone.
  - **What each surface allows (checked in Anthropic's docs, 9 October 2026):**
    - Claude Code, in the terminal, VS Code, JetBrains and the Claude app's Code tab, reads hooks from `~/.claude/settings.json`; cloud sessions do not. Stop fires when Claude finishes a reply but not on an interrupt; StopFailure on an API error; PermissionRequest and the permission_prompt notification when it waits for you.
    - Cowork and chat are merging into one Claude (announced 16 September 2026, rolling out over weeks). Plugin hooks are documented to load in Cowork and to be ignored in Chat; Cowork's remote sessions run on Anthropic's servers.
    - A chat can reach this PC only through a local MCP server Claude chooses to call.
    - The desktop app's links prefill only, never send: `claude://claude.ai/new`, `claude://claude.ai/chat/<id>`, `claude://claude.ai/project/<id>`, `claude://code/new` (`q` or `prompt`, the first `folder`) and `claude://cowork/new` (`q`, `folder` and `file`, repeated); a folder in a link asks for confirmation every time. Claude Code's own `claude-cli://open?q=&cwd=` opens a terminal (Windows Terminal first), with `q` up to 5,000 characters. No documented link resumes a session.
  - **The pick:** Claude Code's hooks, the only surface with a signal that is always right, covering three of the four surfaces with one setup; the folder, the matching and the bubble are what the others would reuse.
  - **Reasoned while building:**
    - The hooks write files and the city reads them, rather than a local server: nothing keeps running, and the city already reads folders.
    - Python with no shell (exec form), from the Python that ran the install: no quoting of Windows paths, the same under Git Bash or PowerShell. In the background, so Claude never waits for them.
    - Working goes quiet after 20 minutes without an event, since an interrupt reports nothing; the idle notice, about a minute after Claude stops, ends a stretch of work that never reported its end.
    - A finish shows until you open the card, since "Claude finished" is news until you have seen it; working shows all the time it lasts.
    - The Claude bubble sits beside the urgency bubble, never over it, and hides with No bubbles like the rest.
    - The folder is `~/Nullovation City/Claude`, not under AppData, which Chrome will not open.
    - The card's line takes the copy's task title, kept for the session, so a short follow-up such as "yes" does not replace it.

### Decided: Even better Claude connections

- **Even better Claude connections (13 October 2026, Abdurrahman's task "Even better Claude connections" in Nullovation City Hall, Quick Wins: "Connecting to claude proved to be amazing. plan the next connection and working with claude with d-wizard." One round, `2026-10-13-claude-connections-round1.json`, delivered in the chat, replacing the unanswered `2026-10-09-local-claude-round1.json`; answered 14 October). Built at 0.1.34 to 0.1.37; section 2, Claude Code at work and Claude reads and updates the city.**
  - **A1, what Claude may change and how:** applies at once (with Undo): add-tasks, add-note, add-link. Asks first: done, edit-description, replace-plan.
    - **Replaced since 0.1.55:** add-round applies at once too, and since 1.0.7 a commit message asks first (claude-code.md, Claude reads and updates the city, and Commit and push).
  - **A2, how a session knows to report:** from the copy: a line at the end of every copy for Claude.
  - **A3, how Claude reads the city:** a summary for Claude, written by the city.
  - **B1, the task a city copy started:** offer to tick it (Tick it on the finish line). Comment: "There will be a task master, that only work with claude, showing where currently the garbage man shows, offering to tick tasks from there."
    - **Replaced since 0.1.96:** on a card Tick it comes only where Claude asks for it, and there is no Task Master: each building's leader says Claude's news (news.md; leaders.md, Leader UX).
  - **B2, a finish and urgency:** only ticked tasks count.
  - **B3, more ways to see Claude at work:** Activity line, now. A crowd while it works, now: "Just drones coming and moving around that building, maybe like 6 drones." The side list, now: "We need a Claude character with a Claude mascot." The tab's title count, now. A Windows notification, later: "give me a block to paste this task into the building please" (given in the chat as a tasks file).
  - **C1, tracking Cowork:** the plugin hook test. **C2, tracking chats:** leave untracked: "lets see if I will need this later or not".
  - **D1, Open in Claude faster:** Claude Code in the terminal, now. Later: one click ("I am not sure about the UX of this."), next task to Claude, continue a session, chat links.
  - **E1, build order:** Tick it on the finish line, Claude reads the city, Claude updates the city, Open in Claude faster, new places to see Claude's work, the Cowork tracking test.
  - **Reasoned while building:**
    - The summary and the inbox live in the Claude folder the hooks already write to, so the skill finds both through one config file, and nothing new runs.
    - One tab takes inbox files and writes the summary and the finish lines: the one that writes the data file, so two tabs never apply a change twice.
    - A finish line is written once per session and task, with the finish's own time, so reloads and repeated finishes never double it; it counts for busyness (the round said it would) but not as work (B2).
    - The crowd while it works is the six drones alone, no people, as the comment asked; coral, with no parcel, so they read apart from the delivery drones, and following the same Traffic and drones settings.
      - **Replaced since 1.0.14:** the crew is four (attack.md, An attack, alive).
    - The side list belongs to the Task Master, so it waits for the Task Master round (section 7).
      - **Replaced since 0.1.92:** there is no Task Master: the leaders at work head News (news.md, The leaders at work).

### Decided: Open in Claude Panel

- **Open in Claude Panel (23 October 2026, from Abdurrahman's notes on the Claude connection map page, with a diagram drawn in app.diagrams.net, and Open in Claude Panel, Round 1, `2026-10-23-open-in-claude-panel-round1.json`, delivered in the chat and answered the same day). Built at 0.1.63; section 2, Open in Claude, and Wizard rounds in a task.**
  - **From his notes:** a task's menu of four rows and a second row was "too much": one panel with two tabs, Build it (the Claude icon, picked by default) and Think (the wizard's hat); four buttons, Chat ("no folder"), Cowork ("needs a new icon, folder icon is for folders"), Code and Terminal; under them "Folder: <path>", with a > to pick one when several are linked: "only one folder allowed, remove the cowork idea where you can pick multifolder until needed"; Think with a checkbox, Make a brainstorming round. The copies work as they are ("we can mix it in the next"). The leader should feel like the one saying Claude's lines.
  - **A1, copy in the panel:** a fifth button, Copy, which only copies; the separate copy buttons go (Copy task, Copy for Claude, Copy status, Copy status brief). Not picked: Copy as its own button; both.
  - **A2, where Think shows:** tasks only (the task panel and What is next); elsewhere no tabs. Not picked: everywhere.
  - **A3, a brainstorm and its task:** it attaches like a round; round 2, written from round 1's answers, replaces it. Not picked: not attached.
  - **B1, Chat in a Claude project:** left out. The app's documented links cannot start a chat inside a project with text filled in.
  - **C1, the extra permission prompt:** the Claude app confirming a folder a link passes to Cowork or Code, which the city cannot turn off. In his words, "I meant 2 but maybe even a claude code set to \"auto\" will do the same thing." Untested.
  - **D1, Claude's lines in the leader's mouth:** as Leader UX already decided (B3, T1), and Tick it's toast too, which Leader UX T1 had left as a plain toast; asked in the chat, Abdurrahman answered "the leader".
  - **E1, the connection map page:** brought up to date at once.
  - **Reasoned, not asked:** with one folder, Cowork stops attaching file links too, keeping only a task's round file, which is how Cowork reads its answers; the folder picked is kept per building in this browser; the panel opens on Build it with the box unticked each time; a done task has no Think, since a round attaches to open tasks only; a note's card keeps its small copy icon, since the card has no Open in Claude to hold Copy.

## Open items

- Even better Claude connections, later: a Windows notification, one click on Open in Claude, the next task to Claude, continuing a session, chat links. Chats stay untracked for now.
