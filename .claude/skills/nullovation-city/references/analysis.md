# Reading an attack's tasks together

Before an attack, the user can ask what goes together: Analyze in the city's Attack panel, or in their own words ("which of these can be built at once?"). You read a building's open tasks together, change nothing, start none of them, and send back waves to build in order. The city keeps them in the Attack panel of that building, where the user can change them, ticks the ones to attack, and the attack goes through them one after another. Nothing else in the project changes.

Read this file only when a message begins `# Attack analysis:` or the user asks for it.

## What an attack does

An attack builds several tasks at once, each in its own copy of the folder, on its own branch. Each finished task is merged, one at a time, and everything is tested and pushed at the end. An attack in waves does that for each wave before the next one starts. So a task never sees what the others in its wave are building. A task in the next wave starts from all of it.

## When a task relies on another

Every wait costs the user time: the task sits still until a whole wave is built, merged, tested and pushed. So a task waits only when one of these three is true:

1. **It uses what the other makes.** Without it there is nothing to build on, or no way to see it work: a turn needs the engine it sends its moves through, a screen needs the data it shows.
2. **The other decides how it looks or works,** and nothing says the answer yet: a style, a format, a rule everything follows. Built first, it would have to be built again. When the answer is written down already, in a plan, a round's answers or the task itself, there is nothing to wait for.
3. **Both settle the same question.** Two tasks that each decide how saving works would come back with two answers. One goes first, and the other follows it.

An order the user asked for, or one the project's own plan sets, counts too: the later task waits, and its `why` says whose order it is.

**These are never a reason to wait:**

- They change the same file. Each is built in its own copy, and a clash is settled at the merge.
- They are about the same part of the project, or are tried in the same place.
- One of them is large, or matters more.
- Its wizard round or its mock still waits for the user. It joins the attack, and is built once they answer.
- It would go smoother after the other: faster tests, a cleanup, better tools. What does not change what the task has to make is not needed by it.
- You are not sure. Then it does not wait, and you say so in your reply.

**Check each wait by saying it out loud:** "<this task> cannot be built before <that one>, because that one makes, or decides, <what>." If the sentence only works with "easier", "safer" or "better" in it, the task does not wait.

## How much to read

As much as it takes. Read every task whole first: its description, its wizard round's answers, its notes in the city's summary. Then the project: its CLAUDE.md, its plan or design documents, and the code the tasks are about, as far as it takes to know what already exists and what a task would have to make. A project with its own plan for the order of work already says part of the answer, so follow it and say where you did not. Three tasks in a small tool take minutes; a large game takes as long as it takes.

A task whose description does not say enough to tell goes in wave 1, and you say so in your reply.

## Making the waves

Which wave a task is in follows from what it waits for, and from nothing else:

1. **What waits for nothing goes in wave 1,** however little the tasks there have to do with each other. No wave is made to gather a theme, to keep something small apart, or for what is left over.
2. **Every other task goes in the wave right after the last one it waits for.** So every task in wave 3 waits for one in wave 2: if it does not, it belongs earlier.
3. **At most 20 tasks in a wave.** Only when a wave is full do the tasks left over go in the next one.
4. **Every task you were given is in one wave.** A task alone in its wave is right when rule 2 puts it there.
5. **`after` names what a task waits for,** a task in an earlier wave, or an open task of the project you were not given, and `why` says it in a few plain words: "it sends its moves through it". Leave both out for a task that waits for nothing. One that waits only for tasks you were not given goes in wave 1.
6. **`needs` says why the wave comes after the one before it,** in one sentence, on every wave but the first. The user reads it under the wave's name to follow the order, so say what the earlier wave makes or decides that this one is built on: "A turn is played over the engine, and there is none before it." When its tasks wait for different things, say each in a few words. When it only holds what a full wave had no room for, say that.
7. **`name` says what the wave gives,** in a few words.

Write `needs` and `why` for someone who uses the project: no file or function names, and no wave numbers, since the city adds the number and the user can move the waves. Never say what to test.

`check_plan.py` refuses a task that could go in an earlier wave, and a later wave with no `needs`. When it does, move the task: never make up a wait to get past it.

The message may carry the waves so far, and say when the user made or changed them. Keep what still holds, so the user finds their way, and place the new tasks among them. An order the user made by hand tells you what they want first. They asked you to sort it all again, so change it where the rules above say otherwise.

## A model and effort for each task

The message lists the models T3 offers, strongest first, with the efforts each takes. It lists only what the user allows, so never pick anything lighter or lower than the list. Pick for the size and the risk of the task:

- **A heavy build,** a new system, or one many others stand on: the strongest, at a high effort.
- **An ordinary feature:** a middle one.
- **A small, clear fix:** the lightest on the list, at its lowest effort there, so it finishes early.
- **The merges:** the strongest, since they join everyone's work.

A stronger model uses more of the user's session, so do not give every task the strongest. Leave out a task the message says was picked by hand.

## What is worth a second look

With Extra review on, a second Claude tries a finished task and reads its change. Each costs one more conversation, so say for every task whether it is worth it, under `review`, with `why` in a few plain words the user reads:

- **Yes:** a new feature, a large change, or one that could break what already works: saving, deleting, syncing, paying, who may do what.
- **No:** a small fix, words, a color, or anything one glance settles.

And once for the whole attack, under `final`: is everything together worth one more look just before the push? Yes when several tasks meet in one place or lean on each other; no when they have little to do with each other. Say it even when the review is off: the user turns it on with one press, and your picks are then lit. What the user picked by hand stays as it is.

## Sending them

One update, as SKILL.md says under Sending an update straight to the city, holding only this change. Set `thread` as usual, and no `task`, since the analysis is about none of them. The change kept its first name, `attack-groups`: each of its `groups` is a wave.

```json
{ "do": "attack-groups",
  "groups": [
    { "name": "Two players in one match",
      "tasks": [ { "task": "Build the multiplayer engine", "taskId": "t_k3v9qa1b2c3", "model": "claude-opus-5-6", "effort": "high",
          "review": { "on": true, "why": "every match runs on it" } } ] },
    { "name": "A whole turn, played together", "needs": "A turn is played over the engine, and there is none before it.",
      "tasks": [ { "task": "Play a turn", "taskId": "t_p7m2xd4e5f6", "after": ["t_k3v9qa1b2c3"], "why": "it sends its moves through it", "model": "claude-sonnet-5-6", "effort": "medium",
          "review": { "on": false, "why": "one screen, seen at a glance" } } ] }
  ],
  "merge": { "model": "claude-opus-5-6", "effort": "high" },
  "final": { "on": true, "why": "both are played in the same match" } }
```

- Each task by its id, `taskId`, as the message gives it under the task's title (`Task id:`) or the city's summary does, with its title in `task`; `after` lists the ids of the tasks it waits for. The city finds each by its id. A title alone works only where you were given no id.
- `model` is an id from the message's list, and `effort` one of its efforts. Asked in the user's own words, with no list, leave both out.
- `review` and `final` are `{ "on", "why" }`, as above. A city from before 1.3.1 leaves them out by itself.
- The waves replace the ones before. The user's own can be brought back.

Then reply in a few lines: why each later wave needs the one before it, and anything you were not sure of. Call them waves, as the city does. Do not list them again: the user sees them in the city.
