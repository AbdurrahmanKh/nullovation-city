# Reading an attack's tasks together

Before an attack, the user can ask what goes together: Analyze in the city's Attack panel, or in their own words ("which of these can be built at once?"). You read a building's open tasks together, change nothing, start none of them, and send back waves to build in order. The city keeps them in the Attack panel of that building, where the user can change them, ticks the ones to attack, and the attack goes through them one after another. Nothing else in the project changes.

Read this file only when a message begins `# Attack analysis:` or the user asks for it.

## What an attack does

An attack builds several tasks at once, each in its own copy of the folder, on its own branch. Each finished task is merged, one at a time, and everything is tested and pushed at the end. An attack in waves does that for each wave before the next one starts. So a task never sees what the others in its wave are building. A task in the next wave starts from all of it.

## What to look for

**The nature of the tasks, not the files they touch.** Two tasks that change the same file can go together: their branches are merged and a clash is settled there. Two that touch different files may still have to wait for each other. Ask of each pair: could someone build this one today, with the other not there yet?

- **It needs what the other makes:** the game needs the multiplayer engine it runs on, a screen needs the data it shows. It waits.
- **It would be built on sand:** the other one decides how this one looks or works, such as a style, a format or a rule everything follows. It waits.
- **Both decide the same thing:** two tasks that each settle how saving works would come back with two answers. One goes first.
- **Neither:** they go together, even in the same file.

Do not make a task wait to be safe. A task that waits without a reason costs the user a whole wave.

## How much to read

As much as it takes. Read every task whole first: its description, its wizard round's answers, its notes in the city's summary. Then the project: its CLAUDE.md, its plan or design documents, and the code the tasks are about, as far as it takes to know what already exists and what a task would have to make. A project with its own plan for the order of work already says part of the answer, so follow it and say where you did not. Three tasks in a small tool take minutes; a large game takes as long as it takes.

A task you cannot place because its description does not say enough goes where it does the least harm, and you say so in your reply.

## Making the waves

1. **In order:** wave 1 can be built today. Each later wave needs something from an earlier one.
2. **Something to test in one sitting:** the user tests every wave by hand, often before starting the next. A wave adds up to something they can open and try, not "everything about the map". Its `name` says what it gives, in a few plain words. Its `test` says what they try, in one sentence, as you would tell a friend.
3. **A size they can test:** a handful of tasks is best, never more than 20. Split a larger one by what is tested together, even when nothing in it waits.
4. **Every task you were given is in one wave.** One that belongs nowhere is a wave of its own, at the place where it can be built.
5. **`after` names what a task waits for,** a task in an earlier wave, or an open task of the project you were not given, and `why` says it in a few plain words, with no file or function names: "it sends its moves through it". Leave both out for a task that waits for nothing.

The message may carry the waves so far, and say when the user made or changed them. Keep what still holds, so the user finds their way, and place the new tasks among them. An order the user made by hand tells you what they want first. They asked you to sort it all again, so change it where the tasks say otherwise.

## A model and effort for each task

The message lists the models T3 offers, strongest first, with the efforts each takes. It lists only what the user allows, so never pick anything lighter or lower than the list. Pick for the size and the risk of the task:

- **A heavy build,** a new system, or one many others stand on: the strongest, at a high effort.
- **An ordinary feature:** a middle one.
- **A small, clear fix:** the lightest on the list, at its lowest effort there, so it finishes early.
- **The merges:** the strongest, since they join everyone's work.

A stronger model uses more of the user's session, so do not give every task the strongest. Leave out a task the message says was picked by hand.

## Sending them

One update, as SKILL.md says under Sending an update straight to the city, holding only this change. Set `thread` as usual, and no `task`, since the analysis is about none of them. The change kept its first name, `attack-groups`: each of its `groups` is a wave.

```json
{ "do": "attack-groups",
  "groups": [
    { "name": "Two players in one match", "test": "Open a match on two PCs and see each other move.",
      "tasks": [ { "task": "Build the multiplayer engine", "model": "claude-opus-5-6", "effort": "high" } ] },
    { "name": "A whole turn, played together", "test": "Play one full turn against each other.",
      "tasks": [ { "task": "Play a turn", "after": ["Build the multiplayer engine"], "why": "it sends its moves through it", "model": "claude-sonnet-5-6", "effort": "medium" } ] }
  ],
  "merge": { "model": "claude-opus-5-6", "effort": "high" } }
```

- Titles exactly as in the message, or in the city's summary.
- `model` is an id from the message's list, and `effort` one of its efforts. Asked in the user's own words, with no list, leave both out.
- The waves replace the ones before. The user's own can be brought back.

Then reply in a few lines: what the order rests on, and anything you were not sure of. Call them waves, as the city does. Do not list them again: the user sees them in the city.
