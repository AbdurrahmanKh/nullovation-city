---
name: nullovation-city
description: For Nullovation City, the user's pixel-city project tracker. Writes tasks or a whole plan as a JSON file the tool loads with Load plan or tasks, sends an update straight into the city's inbox from Claude Code, or designs a project's building as three concepts with image and animation prompts. Use it whenever the user says "create nullovation tasks", "nullovation tasks", "add this to nullovation", "update the city", or "nullovation-city"; when a copy from the city ends with "When you finish, send Nullovation City an update"; asks to build, plan, set up, or restructure a project for their city; pastes a project export (app "nullovation-city", kind "project") or a builder card; or asks for a building, block, or block art for a project, a redesign, or describes the building they want, even without naming the skill; and when a message says it is part of an attack. Not for changes to the city tool's own code, Asana tasks (create-asana-task), or to-do lists not meant for the city.
metadata:
  version: "0.1.34"
compatibility: Nullovation City 0.1.36+ for updates, 0.1.53 shifts, 0.1.55 wizard rounds, 0.1.68 an update's task, 0.1.71 task notes, 0.2.10 its T3 thread, 0.2.17 mocks, attachments, decisions, 0.3.24 on their task, 1.0.0 attacks, 1.0.7 Commit and push, 1.0.21 letting go, 1.0.23 attack waves, 1.0.24 Extra review, 1.0.32 reading code, 1.0.35 Needs a mock, 1.0.36 push rockets, 1.1.13 the cafe, 1.1.26 leaving, 1.1.29 cafe meetings, 1.1.34 Take it from here, 1.2.4 task ids, 1.2.17 clashes, 1.3.1 picked reviews
---

# Nullovation City

Nullovation City shows every project as a building. Inside, a project has an About, milestones with tasks, notes, and links. This skill does two jobs for it:

- **Tasks, plans and updates** for a project, below.
- **A project's building:** when the user pastes a builder card (it starts with `# Nullovation City builder card`), asks for a building, block, or block art for a project, wants a building redesigned, or describes the building they want, read `references/builder.md` and follow it. The rest of this file is not needed for that.

## Tasks, plans and updates

For tasks and plans, this skill writes one of two JSON files:

- **A tasks file** adds one or a few tasks to a project. The user picks the milestone they go into when loading it, and nothing already in the project changes. This is the common case: dropping the tasks a conversation produced into the project it belongs to.
- **A plan** sets up or restructures a whole project: its About, milestones, tasks, and ideas. Loading it replaces the project's About, milestones, and tasks, after a warning, and adds its ideas to the notes.

Choose from the request. "Create nullovation tasks", "add this as a task", or anything about one or a few tasks means a tasks file. "Build", "plan", "set up", or "restructure the project" means a plan. When it is unclear, write a tasks file: it is the smaller change, and it never replaces anything.

In Claude Code on the user's PC, the city can also take an **update** straight into its inbox, with nothing to load: see Sending an update straight to the city, below. Use it when a copy from the city ends with "When you finish, send Nullovation City an update", or when the user asks you to update the city.

## The rule: only what you know

Write only what the user said, asked for, or agreed to: in this conversation, in the Claude project's files, or in something they pasted. Do not predict tasks, add steps nobody mentioned, or turn your own suggestions into tasks unless the user agreed to them. Do not pull items from memory or older chats unless the user points you to them. If the conversation produced two tasks, the file has two tasks.

The rule holds inside every task too: each detail in a description comes from the context. A short description that is all true beats a full one that is partly guessed. When something you need is missing, such as which project the tasks are for, ask one short question instead of guessing.

## Task descriptions

The user reads every description, and Copy task hands it to a fresh chat with the task's title, project, milestone and due date. Write it the way the user writes their own tasks: plain sentences, as short as it can be.

- Say what the task is and what it is for, from what you understood, in your own words written like theirs. What is wrong now and what they want is often all it needs.
- It can run longer when the user needs more to understand the task, or when the next session needs it as its prompt.
- Never the process of making it: where the work reached, mocks, small decisions, or files. The next session finds the files itself; mocks and important attachments go in their notes (Notes, below); the rest stays in the conversation.
- No labeled lines (Why:, Done when:, Where:), no wizard round codes (P1, E3), and no "in your words, from ..." quotes: they mean nothing to the user.

Never invent steps, people, or criteria. One of the user's own tasks:

```
currently when I receive a wizard round, I see done but I dont see answer. I think It should tell me how many questions it has and then I can answer it. the done comes later when I answer it. and this should apply to all panels.
```

One written this way, for a made-up project:

```
The server team can't size scheduling, and community can't announce, until the rules are fixed. Write them on one page: sign-up, bracket size, match windows, no-shows and ties. Brackets are 8 or 16 clans, single elimination.
```

Start each task title with a verb, and keep it under about 80 characters.

## A task's shift

Give each task a `shift` when what it needs makes it clear: not what the task is, but how and when it can be done.

- `create`: at the screen and the keyboard, maybe with Claude working beside it, in work hours: code, art, testing.
- `think`: pen and paper will do: design, writing, a decision. A task to decide something is a Think task, with or without a wizard round.
- `errand`: away from the screen: daily tasks, buying things, a call.

Leave `shift` out when you cannot tell; the user sorts those in the city. Only these three exist. The city summary gives a task's shift in words (`"shift": "Create"`); the files take it in lower case.

## Plans

**The About.** Only facts that are unlikely to change: what the project is, and its main features. One to three sentences. Never the current work, status, progress, plans, or dates, and no incidental details. This is the bar:

```
The Decision Wizard is a single-file HTML tool plus the d-wizard Claude skill. Claude writes open decisions as a questions JSON round; the user answers it in the browser and exports an answers JSON back, which Claude acts on and reports per question id.
```

**Milestones.** Only the groups the known tasks fall into, in the order the user described, each named by the outcome it delivers. Do not create a milestone for work nobody mentioned.

**Tasks.** The known tasks, and nothing more. Mark a task "done": true only when the user said it is finished.

**Ideas.** Only what the user called an idea, a maybe, or something for later. Each becomes a note with a title and a short text. Never copy the project's existing notes into ideas; loading never deletes them.

**Links and due dates.** Only real addresses and dates the user gave.

**Restructuring a pasted export.** Keep the user's tasks and wording unless they asked for changes. Regroup, merge, or move a task into ideas only as asked, and say in your summary what moved, so nothing disappears silently.

## Writing

Never use an em dash or an en dash anywhere in the file; use a comma, colon, semicolon, or hyphen instead. The user reads every line of it in their tool.

## The files

A tasks file:

```json
{
  "app": "nullovation-city",
  "kind": "tasks",
  "version": 1,
  "milestone": "Optional: a milestone the user named. The tool preselects it when a milestone by that name exists.",
  "tasks": [
    { "text": "Start with a verb, under about 80 characters", "description": "Plain sentences, as above", "due": "Optional, YYYY-MM-DD", "shift": "Optional: create, think or errand" }
  ]
}
```

A plan:

```json
{
  "app": "nullovation-city",
  "kind": "plan",
  "version": 1,
  "project": {
    "name": "Optional. Renames the project; leave it out to keep its name.",
    "description": "The About",
    "milestones": [
      { "name": "The outcome this group delivers", "tasks": [
        { "text": "Start with a verb", "description": "Plain sentences, as above", "due": "Optional, YYYY-MM-DD", "shift": "Optional: create, think or errand", "done": false }
      ] }
    ],
    "ideas": [{ "title": "A short title", "text": "What and why" }],
    "links": [{ "label": "Short name", "url": "https://...", "icon": "doc, code, github, claude, chat, folder, or web" }]
  }
}
```

Limits: names and milestone names up to 120 characters, task titles up to 500, descriptions up to 8000, idea titles up to 200. The tool clips anything longer and ignores fields it does not know. Complete examples are in `references/example-tasks.json` and `references/example-plan.json`.

Name the file after the project: `<project>-tasks.json` or `<project>-plan.json`. If Python is available, check it and fix every error it reports:

```
python3 scripts/check_plan.py <the-file>
```

## Sending an update straight to the city

Every copy from the city (a task, a note, a milestone, a project's status, the status brief) ends with "When you finish, send Nullovation City an update with the nullovation-city skill." When the work is finished, or the user asks you to update the city, send one change file to the city's inbox. The city picks it up within a few seconds.

**Find the city.** Read `~/.claude/nullovation-city.json` (on Windows, `%USERPROFILE%\.claude\nullovation-city.json`). It names `summary`, the city as it is now, and `inbox`, the folder to write to. If it is missing, look in `~/.claude/settings.json` for the hooks whose `args` hold `nullovation-city-status.py`: the folder is the fourth argument, the summary is `city/summary.json` in it, and the inbox is `inbox/` in it. If neither exists, or you cannot reach the user's files (as on claude.ai), write a tasks file or a plan as above instead, and say how to load it.

**Read the summary first.** `summary.json` lists every project with its milestones, open tasks (with descriptions, due dates and their notes), done tasks, notes, links and folders. A note you wrote says `by: "Claude"` with its `kind`. Use a project's name exactly: the city matches the project by name. If the work is not clearly about one project, or a task you mean is not in the summary and you were given no id for it, ask rather than guess.

**Name a task by its id.** Every open task in the summary has an `id`, and everything else the city gives you about a task carries it: a task's copy on its `Task id:` line, an attack's messages on `Its id:`. Wherever an update names a task, send that id as `taskId`, with the title beside it as `task`. The city finds the task by its id, so a title you wrote a letter off, or one the user changed while you worked, still reaches it. The title alone works only as a backup, when you never saw the id: a task in a chat with no summary, or one ticked off, which the summary lists by title. The checker refuses a task the city does not have and says so: fix it and send again, so the user never sees it. The city writes the summary only while it is open, so a task added since, on the phone for one, may not be in it: once the summary is more than 10 minutes old, an id it does not have is only a warning. Check it is the id you were given, and keep it in.

**What to send, only what you know.** The rule above holds here too.
- `done`: a task the work finished. Only when it is really finished; the user approves it before it counts. For the task the copy named, it is what offers the user Tick it on your finish: an update without it says work is left.
- `add-note`: only the kinds under Notes, below, with its `kind`, or an idea the user picked to keep. Most updates send none.
- `add-tasks`: work that is left, only what the user asked for or agreed to, or what they said is still to do. Each task has a description written as above.
- `edit-description`: only when what the task is changes, which is rare. Never to record what is done or left, decisions, or a round's answers: the task's history stays in the conversation. The user approves it first.
- `add-link`: a document you made for the user to read, such as a plan or a design document. Never a folder, a mock (it goes in the Mocks note), or a file the user gave you.
- `replace-plan`: a whole new plan, only when the user asked for one. The user approves it first.
- `add-round`: a decision wizard round or a brainstorm for a task, when a copy from the city asks for one, or a mock leaves more than 3 decisions (both below).
- `commit`: the commit message for the changes your work left to commit, so the user can commit with one press, Commit and push. Written by the rules in `references/commit.md`, which says when to send it.
- `committed`: after any push you made, however it was asked, except in an attack (`references/commit.md`, After any push).
- `attack-groups`: the waves of an attack, which of a building's tasks to build together and in what order, only when the user asked for it (`references/analysis.md`).

**Notes.** Notes are for the user to read, never for your own use, and the fewest is best: most tasks need none. The city is not a knowledge base. A task's history, its plan and where it stands stay in the conversation, where the user can check them. Keep each note to a few lines: a numbered list first, then bullet points, never a block of text. Only these kinds:
- `decision`, titled "Important decisions": one note holding every very important decision the user made with you on the task that might get lost, in their words where they gave them. Not small decisions, and never a round's answers (they live in its task).
- `mocks`, titled "Mocks": one note listing every mock made for the task, the earlier rounds too, one line each, with its file. Send it as soon as a mock is made: it takes Needs a mock off the task.
- `attachments`, titled "Important attachments": files the user gave you that the task will need again, one line each, with where it is.
- `how`: how something works or where something is, only when the user asks for one. It goes with the user's notes, one per topic by its title.
- An idea the user picked to keep, as when a round offers Idea beside Add and No: a note of its own with the user's notes, `"icon": "bulb"` and no `kind`, its title the idea and its text what it is about. Never an idea they did not pick.

A decision, mocks and attachments go only in the task they are about (the note's `taskId` and `task`, else the update's), never with the user's notes: with no task in the summary to name, send none, and the city leaves out one naming a task it does not have. A task keeps one of each, never a second: to add a decision or a mock, send the note again with its title and kind, and the city brings it up to date. So send the whole note, every line it held and what is new; an open task's notes are in the summary, under the task. One note of a kind per task in an update.

Never send a status or a plan note. Never write a note on what a session did (your summary under the finish says it), on a round's answers, or for a correction or a fact found. The city gives a decision the idea bulb, mocks the blueprint, and attachments and how something works the book; send `icon` (`sticky`, `bulb`, `book` or `blueprint`) only when another fits better. The user can change it. The city never lets you change a note the user wrote.

Adding tasks, notes, links and a round applies at once, with an Undo; ticking tasks, editing descriptions, replacing the plan and a commit wait on the building for the user to apply. Send one file per update, for one project.

When a copy from the city started the work, set `taskId` to the copy's `Task id:` and `task` to its `# Task:` title. The city shows the update under that task's finish as one report, with your `summary` as your own words, so write the summary as one plain line for the city, not markdown.

In T3 Code, set `thread` to the T3 thread you run in: T3 starts you with its id in the environment variable `T3CODE_THREAD_ID` (read it with a shell command: `echo $T3CODE_THREAD_ID`, or `$env:T3CODE_THREAD_ID` in PowerShell). It is the conversation your page in the city opens. Leave it out when the variable is empty or you are not in T3.

The tasks an update adds are new: the city links none of them to this conversation, and each gets one of its own when the user sends it to T3. Give a task `"thread": true` only when the user asks to link it to this conversation ("create a task for this, link it to this conversation"), and only that task. One whose wizard round you attach, or that you tick off or commit for here, the city links by itself.

```json
{
  "app": "nullovation-city",
  "kind": "change",
  "version": 1,
  "project": "The project's name, exactly as in the summary",
  "task": "Optional: the title of the task this update reports on",
  "taskId": "Its id, as its copy or the summary gives it",
  "thread": "Optional, in T3 Code: the value of T3CODE_THREAD_ID",
  "summary": "One line: what this update is about",
  "changes": [
    { "do": "done", "task": "The task's title", "taskId": "Its id" },
    { "do": "add-note", "kind": "decision, mocks, attachments, or how when asked", "task": "The task it is about", "taskId": "Its id; with neither, the update's task; none for how", "title": "Important decisions, Mocks, or Important attachments", "text": "1. A few lines\n2. A numbered list, then bullets" },
    { "do": "add-tasks", "milestone": "Optional: a milestone's name; a new name makes a new milestone", "tasks": [{ "text": "Start with a verb", "description": "Plain sentences, as above", "due": "Optional, YYYY-MM-DD", "shift": "Optional: create, think or errand" }] },
    { "do": "edit-description", "task": "The task's title", "taskId": "Its id", "description": "The whole new description" },
    { "do": "add-link", "label": "Short name", "url": "https://...", "icon": "doc, code, github, claude, chat, folder, or web" },
    { "do": "replace-plan", "plan": { "description": "The About", "milestones": [{ "name": "...", "tasks": [{ "text": "...", "description": "...", "shift": "..." }] }], "ideas": [], "links": [] } },
    { "do": "add-round", "task": "The task's title", "taskId": "Its id", "file": "2026-10-22-draw-the-beds-round1.json" },
    { "do": "commit", "commits": [{ "summary": "One line, with the version where the history has it", "description": "- Bullet points, one per change", "files": ["path/as/git/names/it"] }] },
    { "do": "committed", "commits": [{ "id": "The full commit id", "summary": "Its Summary" }], "branch": "main", "pushed": true },
    { "do": "attack-groups", "groups": [{ "name": "...", "needs": "...", "tasks": [{ "task": "The task's title", "taskId": "Its id", "after": ["The id of a task in an earlier wave"], "why": "..." }] }] }
  ]
}
```

Leave out the changes you have nothing for. Name the file `<YYYY-MM-DD-HHMM>-<project>.json` and write it anywhere but the inbox (a temporary folder will do), then send it with the checker, which puts it in the inbox only when it has no errors:

```
python3 scripts/check_plan.py --send <the-file>
```

It says SENT with where it went, or NOT SENT with the errors: fix them and send it again. Never write into the inbox yourself: the city takes a file there within a few seconds, before you can check it, and one it cannot read is put aside with an error the user sees. The usual mistake is a Windows path: JSON writes a backslash twice, `D:\\Storage\\...`. Only without Python, write the file straight into the inbox (make the folder if it is missing). Then tell the user in one line what you sent, and that adding applied at once while ticks and edits wait on the building.

## A wizard round or a brainstorm for a task

A copy from the city made with Think, in Open in Claude, ends with "Plan this task further with a decision wizard round" instead of the update line. Write the round with the d-wizard skill, asking only what the copy leaves open: a copy may already carry an earlier round's answers, which are settled.

With Make a brainstorming round ticked, it ends with "Explore this task with a brainstorm" instead. Write a brainstorm with the d-wizard skill, as its brainstorm reference says: its round 1, or, when the copy carries a brainstorm whose round 1 is answered, its round 2 from those answers. A brainstorm attaches exactly as a round does, and its round 2 replaces its round 1 on the task. Name its files as the d-wizard skill names brainstorms.

Then attach it to the task:

- **In Claude Code, with the city found as above:** write the round as `wizard-rounds/<YYYY-MM-DD>-<topic>-round<N>.json` in the city's folder (the folder that holds `inbox/`; make `wizard-rounds/` if it is missing), not in the project's own `wizard-rounds/`. In its `config`, set `project` to the task's project, by its name in the summary (a Mammoth Expedition task's round says `Mammoth Expedition`; a City Hall task's says `Nullovation City`, as the city's own rounds always have), and `folder` to the full path of that `wizard-rounds` folder, as the d-wizard skill describes. The folder only says where the answers are saved: a round about another project never names `Nullovation City` because it is written in the city's folder. Then send a change file with `{ "do": "add-round", "task": "<the task's title>", "taskId": "<its id>", "file": "<the round's file name>" }`. The city attaches it to the task at once, with an Undo; the user answers it in their wizard, which saves the answers into the same file, and the city reads them back into the task. A new round replaces the task's old one.
- **Anywhere else, as on claude.ai:** deliver the round as a file, and tell the user to drop it on the task's panel in the city.

A copy of a task with a round carries it under "Wizard round", or "Brainstorm, round 1" or "round 2": in Claude Code it names the round's file, so read the questions or cards and their answers there; in a chat the answers are written in. Act on the answers as the d-wizard skill says: what was picked, typed or noted is decided. In the city summary, a task's `round` has `kind`, `round` or `brainstorm`.

## A mock for a task

A copy from the city that says the task needs a mock asks you to make one first. A mock is something the user can open and look at before anything is built: how it would look or work, with how it is now beside it when it changes something. A web page that opens by itself suits most; use what shows the task best.

- **On its own** (the copy ends with "Make a mock first"): make the mock, change nothing in the project, send the task's Mocks note naming its file, show it in your reply, and end your turn. Build only once the user has said yes, with the changes they asked for.
- **More than 3 decisions: a round goes with it by default,** even when nothing asks for one. Once the mock is made, count what it leaves the user to decide: each choice between ways, and each change to how something works today or to what they decided before. With more than 3, write a decision wizard round for the mock, never a list in your reply. With 3 or fewer, ask them in your reply.
- **With a round** ("Make a mock to go with the round", or more than 3 decisions): the round and its mock come together. Every question the mock answers names it, with its file's full path, and the parts of the mock carry the questions' ids. In a round written for a mock, every other part of the mock is a row too (Build as drawn, Rework, Leave it out), so a note has its place. Send the round and the Mocks note in one update.
- **Where it goes:** in Claude Code with the city found, in the `wizard-rounds/` folder beside the task's rounds, as `<YYYY-MM-DD>-<topic>-mock-round<N>.html` (`-mock.html` with no round), never only in a copy of the project's folder, which can be deleted. Elsewhere, deliver it as a file.

A brainstorm needs no mock.

## Reading an attack's tasks together

A message that begins `# Attack analysis: <building>` asks which of its tasks belong in one wave of an attack and which should wait for others. The user can ask for the same in their own words. Read `references/analysis.md` then, and only then, and follow it: you read, build nothing, and send one `attack-groups` change.

## Committing and pushing

Claude commits and pushes only when the user tells it to: when he presses Commit and push on your page in the city (its message into your thread begins "Commit and push, as the nullovation-city skill's commit rules say"), when he asks in his own words, or in an attack. Read `references/commit.md` and follow it: its rules hold for every commit Claude makes, and it says when to send the commit message as a `commit` change and what to do when the button asks. Everywhere else the user commits himself.

## An attack

When a message says it is part of an attack (a task's copy followed by an `## Attack` section, or a message headed `# Attack merge:`), read `references/attack.md` and follow it. It says how an attack's task and its merge thread work, where each writes its result, and how Claude commits and pushes in an attack, by the rules in `references/commit.md`. The rest of this skill still holds, with the changes it names.

A message headed `# Take it from here: <building>` leaves a building to you with one click: you read its open tasks, pick the ones you can finish, and they start on a branch of their own. Read `references/one-click.md` then, and whenever a message of an attack names it, and follow it.

A message headed `# Attack review: <task>` or `# Review: <title>` asks you to review work another Claude finished: a task before it merges, everything an attack merged, or what waits for the user's commit. Read `references/review.md` then, and only then, and follow it: you try the task out, change nothing, and write one result file.

## The Nullovation Cafe

When a message begins `# Cafe talk` or `# Cafe meeting`, or the user asks for a talk, a break or a meeting at the city's cafe, or for how a leader talks, read `references/cafe.md` and follow it. You write what the leaders say there, each in its own voice, from what the city wrote for you, and send it as a `cafe-talk` file with the same checker. It is a musing talk among leaders, never a report. A meeting is one the user called on a topic of theirs, sent as a `cafe-meeting` file.

## Hand it over

On claude.ai, save the file to `/mnt/user-data/outputs/` and present it. In Claude Code, write it where the user asked, or in the working directory, and give the path.

In the chat, keep it short. For tasks, list their titles. For a plan, list the milestones with their task counts and say how many ideas there are. Do not paste the JSON unless the user asks; the file is the deliverable. Then say how to load it: open the project in Nullovation City, press the more button, choose Load plan or tasks, then choose the file or paste its text.
