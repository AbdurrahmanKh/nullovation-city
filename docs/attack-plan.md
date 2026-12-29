# The Attack System: the plan

An attack takes one building and works on many of its tasks at once, each in T3, each on its own branch, then merges them into main one by one, tests, commits and pushes. Written 18 December 2026 from Abdurrahman's task "The new attack system" in Nullovation City Hall, Task Improvements, The New Attack System, Round 1 (`2026-12-18-new-attack-system-round1.json` in the Claude folder's `wizard-rounds`, attached to the task), and the chat that followed. Built at 1.0.0, at his word: "I want the city to be 1.0.0 after this." (the knowledge file's section 2, The Attack System).

As built, where it differs from what follows:
- Attack sits just under + New project and + Task, their row wrapping: the two fill the side bar's 292 px, so it could not sit on their row (C2). His to change.
- The result files are `t3/attack-<attack>/task-<key>.json` for a task, `merge-<key>.json` for a merge and `finish.json` for the finish; a task's may also carry its `summary` and `changes` for its commit.
- A row can also say Starting, Handed back to you (done said with no commit on its branch, or no result at all) and Did not start.
- A task whose round still waits for your answers when picked starts too, and its thread waits for Done Answering (the skill's attack file).
- A task added while the attack finishes is refused, and the watcher keeps a finished attack for two weeks (a day until 1.0.20).
- Since 1.0.20 a running attack moves along from inside the city (Moving an Attack Along, Round 1): a row says what its task needs with the button for it, Carry on or Merge it now; a merge stuck on changes left in the folder goes again by itself once it is clean; and a round moves on without your answers. The knowledge file, The Attack System, Moving it along.
- Since 1.0.21 a task can be let go of while the attack runs, and the whole attack stopped (Better Attack System, Round 1, B1 and B2): what is merged stays, what is not keeps its branch, and nothing is pushed after a stop. The knowledge file, The Attack System, Letting go, and stopping it.
- Since 1.0.22 a finished task is tried in its own copy with what is merged already, its tests included, before it joins the line (Better Attack System, Brainstorm 1), so a clash is settled there and never in the building's folder; two tasks that want opposite things wait on you, on the row. The knowledge file, The Attack System, Tried early with what is merged.
- Since 1.0.23 Claude can read a building's tasks together before an attack and send back groups to build in order (Better Attack System, Brainstorm 1); each task, and the merges, run on a model and effort of their own, in place of one agent for the whole attack; and with a toggle on, off by default, the next group starts by itself. The knowledge file, The Attack System, What goes together.
- The groups are waves he makes and changes himself (Attack Waves, Round 1): an attack goes through them one after another, each merged, tested and pushed, and waits for him between two unless Auto start waves is ticked. The knowledge file, The Attack System, Waves you make and change.
- Since 1.0.24 Extra review, a box beside Attack for the whole attack, has a second Claude review each finished task and try it out before it joins the line (Better Attack System, Round 1, D1): what is critical is fixed first, once, by the Claude that built it, and the rest is a report. The knowledge file, The Attack System, Extra review.

It replaces the attack of Attack System, Round 1, one task in each of several buildings. In his words: "The attack is against one building: try to finish as much tasks as possible in one go instead of attacking different buildings (although that should be possible but might come next as right now, I can do that manually using the city itself)".

What was decided, and where:
- **His description (the task):** Attack opens its own popup that covers most of the screen; you pick a building, see its unfinished tasks, and pick several; a clear [Need Wizard] button sits beside each picked task; the Attack button starts every picked task at the same time, always in T3; a task that needs a wizard acts as Think, the rest as Build it; every round that needs answering lines up in a side panel, Unanswered wizard rounds, while the other tasks already work, and the panel closes once every round is answered; each task works on its own branch, his preferred way ("Or (preferably) he works on each branch alone"), over preparing everything and building only the first; Claude merges them one by one; the attack shows its time and its finished tasks and stays archived; a new file in the skill says what Claude does in an attack; Claude commits and pushes in an attack, as long as it does not credit Claude and writes the commit the way he does.
- **A1 (Round 1):** a building whose folder has no git cannot be attacked, with his note: "I'd rather have one logic for all attacks."
- **A2 (Round 1):** each task runs only the tests for what it changed, with his note: "After all merges we do the full tests right?" Yes: the full set runs once, after the last merge.
- **B1 (Round 1):** Claude commits and pushes only in an attack.
- **B2 (Round 1):** one commit per task, with its own version.
- **B3 (Round 1):** Claude pushes by itself once the last task is merged and the full tests pass.
- **C1 (Round 1):** a finished attack is kept in the Attack popup.
- **In the chat (18 December):** each merge is its own prompt, waiting for the one before ("I want the merges to wait for each others"), sent by the T3 watcher rather than a new Claude Code hook; every task of a running attack shows as a row with what its branch is doing; a task's merge starts as soon as it is done, in the order the tasks finish, one at a time ("ok I will go with what you said"), in place of merging only once every task is done; and no Merge now button ("in fact no need for merge now at all in this case").
- **Still standing from before:** the Attack button sits at the side bar's top, after + New project and + Task (Attack System, Round 1, C2); the Need Wizard button sets the task's own Needs a round mark (Needs a Wizard Round, Round 1, A1: "In both"); an attack's drones lift off from the city hall (Tasks, Round 2, K5).

Everything else below is reasoned, not asked, and marked so where it matters.

## 1. Starting an attack

- **The button:** Attack, at the side bar's top after + New project and + Task. PC only: T3 runs on the PC (T3 Connection, D1), so a phone has no Attack button.
- **The popup:** covers most of the screen, as he asked. Esc closes it; a running attack goes on without it, and opening it again shows that attack.
- **The building:** a list of buildings to pick from. One can be attacked when its folder, the one Open in Claude picks for it, is a git repository with at least one commit (A1). The rest show greyed with why: "Its folder has no git." or "It has no folder link: T3 needs one." (reasoned).
- **Its tasks:** every open task of the building, by milestone, each with a box to pick it. Errands cannot be picked (reasoned in Attack System, Round 1). A task whose round waits for answers says so, and its round joins the side panel as soon as the attack starts.
- **Need Wizard:** beside each picked task, a clear button that marks it Needs a round, the same mark as the task panel's box, so it stays on the task. Its look and words come with the popup's mock.
- **The agent:** the building's T3 agent and effort, as Open in Claude names them, one for the whole attack, with the same pick to change it (reasoned).
- **Attack:** greyed while the folder cannot be attacked, saying why. One click starts every picked task at once. (Files not committed there greyed it too, reasoned, until Attack UX: Methodical, Round 1, A1, "Start anyway": they stay as they are, and each task's copy is made from the last commit.)
- **One at a time (reasoned):** one running attack in the city. Tasks picked while it runs join it with Attack again; attacking several buildings at once comes later.

## 2. Each task on its own

- **One ask, one link (reasoned, as every send today):** the click writes the attack into the Claude folder as `t3/attack-<id>.json` (the building, its folder, the agent, and each task with its title, its copy and whether it needs a round), then follows `nullovation-t3:attack/<id>`, so a page cannot start Claude on the PC without the click.
- **Its own copy of the folder:** the helper starts one T3 thread per task with `t3 thread start <folder> - --worktree main --branch attack/<date>-<task>`. T3 makes the copy itself, in `C:\Users\Abd_k\.t3\worktrees`, on its own branch from main's last commit. This is the "_temp folder with all branches inside" he pictured: one folder can hold one branch at a time, so each task gets a folder of its own.
- **A task that has a thread already** goes on in it, as Build it does, told first to move itself into its own copy on its branch (T3's move to a new worktree keeps the conversation). So a task that was thought through keeps its thinking.
- **Its message:** the task's copy as Build it or Think sends it today, with a line saying it is part of an attack and to follow the skill's `references/attack.md`.
- **Needs a round:** it starts as Think does, writes its round with the d-wizard skill and attaches it with add-round. Once you press Done Answering, its thread builds the task in its copy (Attack System, Round 1, reasoned: a task waiting for answers starts by itself once its round is answered).
- **Building it:** Claude works only in its copy, and commits on its branch as it goes (local only, never pushed). It leaves the version, the changelog and the built files (for the city: `index.html` and `sw.js`) to the merge, since every task would change them. It runs only the tests for what it changed (A2; for the city, `--changed`). It ends by writing its result into the Claude folder, `t3/attack-<id>/<task>.json`: done, or waiting on you with why.
- **On its building:** a session in a copy is in no folder the building links, so the city pairs it with its task by its T3 thread (`T3CODE_THREAD_ID`, which the hooks already carry), and it shows on the building as any session does.

## 3. The Unanswered wizard rounds panel

Beside the popup's list, his side panel. It opens when the first round in the attack waits for answers: a round the task had when picked, or one Claude attaches. Each row has the round's hat, its title, how many questions it has, Wizard it, and Done Answering once its first answer is in, as the round's own page has them today. The panel closes once every round in it is answered and Done Answering pressed. The other tasks work all the while.

## 4. Merging

- **The merge thread:** one T3 thread per attack, in the building's folder itself, on main, titled "Attack merge: <building>", on the attack's agent. The T3 watcher starts it when the first task is done.
- **The line:** a task joins the line as soon as it is done, in the order the tasks finish, and one merge runs at a time. There is no Merge now.
- **Each merge, one prompt:** the watcher sends "Merge <branch>". Claude merges it into main and fixes any clash with what is already merged. It gives the task the next version and its changelog line (for the city, the next patch), rebuilds, and runs the tests for what changed. Then it commits the task as one commit (B2), written as in section 7. It writes its result (merged, with the commit and the version, or waiting on you, with why) and ends its turn.
- **The next one:** the watcher sees the turn end within 3 seconds and checks with git that the branch is in main. It then deletes the branch and its copy, and sends the next merge if a task is in line. A merge that needs you asks in the merge thread; the line waits, and its row says so, with Open in T3. A merge thread stopped on an error says so the same way.
- **Why the watcher:** the watcher already reads every T3 thread every 3 seconds while T3 is open. It already waits for a turn to end before acting (it settles a ticked task's threads that way), and it already sends prompts into threads. It runs from sign-in, so an attack goes on with the city closed, as long as T3 is open.
- **Why not T3's own queue:** T3 keeps a message sent to a busy thread as its next turn, so the next merge would start even after one that got stuck. The watcher sends the next only once the last one says merged.
- **Why not a new Claude Code hook:** Claude Code's hooks fire in every Claude session on the PC, and the city's only write a file and never hold Claude up. A Stop hook can keep Claude going but cannot wake a thread that has stopped, so the watcher would still be needed, and the attack would run from two places.

## 5. Finishing

- **When:** the line is empty and no task is left working, waiting on you, or waiting for answers.
- **The full tests (A2):** the watcher sends "Finish the attack". Claude runs the full set on main, and fixes what fails as one more commit (reasoned).
- **Nothing credits Claude:** before pushing, Claude checks every commit not yet on the remote for Claude as author or committer, a Co-Authored-By line, or a Generated with line. If it finds one, it stops and pushes nothing, saying which.
- **The push (B3):** Claude pushes main by itself. A push to main goes live: GitHub Pages serves the city and the Decision Wizard from main. A folder with no remote only commits, and the attack says so.
- **The tasks:** for each merged task, Claude asks to tick it off (a done change), which waits on the building for your Tick it, as today (reasoned; said in the round's popup). Ticking it settles its T3 thread, as today.
- **The record:** the attack ends and is kept (section 6).

## 6. In the popup

While it runs, the running attack: its building and how long it has run, then every task in it as a row, merged ones included, each with its branch's name small under it. A row says one of:
- Writing its round
- Waiting for your answers
- Working
- Waiting on you (Claude asked something in its thread)
- Done, with its place in line
- Merging
- Merging, waiting on you
- Merged, with its version
- Stopped on an error

Each row opens its T3 thread, as a task's T3 mark does. The city reads all of it from the watcher, which writes the attack's state into `t3/watch.json` with the threads, every 3 seconds.

**Finished attacks (C1):** under the attack you start, Past attacks, newest first. Each has its building, the day it ran, how long it took (from Attack to the push), its finished tasks each with its version, and any task that did not finish. Kept with the city's data, so it syncs as the rest does (reasoned).

## 7. Commit and push

- **Only in an attack (B1).** Everywhere else, Claude never commits or pushes, as today.
- **Written as he writes them:** a one-line Summary and a Description of bullets, one per change, each saying what it is and what it does: the push description the repo's CLAUDE.md already asks for, with no test counts.
- **Never crediting Claude:** no Co-Authored-By line and no Generated with line; the author is his own git user. Checked before every push (section 5).
- **The rules that change, at the build:**
  - The repo's CLAUDE.md, "Never branch, commit or push": except in an attack, as `.claude/skills/nullovation-city/references/attack.md` says.
  - The repo's CLAUDE.md, "Never go to 1.0.0 before production": the attack system's build is 1.0.0.
  - His own `C:\Users\Abd_k\.claude\CLAUDE.md`, which every attack thread reads too, says "Do not run git commit or git push": the same exception for an attack, changed only with his OK at the build.

## 8. The skill

A new file, `.claude/skills/nullovation-city/references/attack.md`, which SKILL.md points to when a copy says it is part of an attack:
- **An attack task:** work only in your own copy; commit on your branch; leave the version, the changelog and built files to the merge; run only the tests for what you changed; write your result file; never push.
- **The merge thread:** one branch per prompt; fix clashes; the next version and the changelog; rebuild and test; one commit per task, written as section 7 says; the result file; on Finish the attack, the full tests, the check, then the push.
- The skill's version goes up, and `nullovation-city.skill` is zipped for claude.ai, as every skill change is.

## 9. Building it

- **The city:** an Attack module for the popup, its rows, the side panel and Past attacks; the city's data keeps `attacks`; the ask and its link; reading the attack's state from `t3/watch.json`; pairing a session in a copy with its task by its thread.
- **The helper and the watcher** (`src/setup/nullovation-t3-links.py`): the `attack` link starting the threads in their copies; the line; the merge and finish prompts; the git checks; deleting branches and copies; the attack's state in `t3/watch.json`.
- **The hooks:** nothing new.
- **Tests:** the fake t3 takes `--worktree` and `--branch`; a small git repository in the test data; passes for the popup, the side panel, the line and Past attacks.
- **The version:** 1.0.0.
- **After the build, on his PC:** run the T3 setup again, in Settings, Links, for the new helper and watcher. Then add the `nullovation-city` folder as a folder link of Nullovation City Hall and pick it in the attack. Its first folder link today is the outer `Nullovation-City` folder, a git repository with no commits, which cannot be attacked.

## 10. Later, not in this plan

- Attacking several buildings at once (his description: "might come next").
