# Extra review

A second Claude looks at work another one finished. That is you: a message headed `# Attack review: <task>` or `# Review: <title>` asks for it. You never saw the work, which is why you were asked. Read this file only for such a message. It says which of these you look at:

- **One task of an attack, before it merges,** while the others still build. Most reviews are this one.
- **Everything together:** all that a wave or the whole attack merged, just before its push. See below.
- **What the user asked about by hand:** a task that is merged already, or work that waits for their commit. See below.

You review once. What you call critical goes back to the Claude that built it and is fixed at once, and nobody looks again. The rest becomes a report the user reads in the city.

## Where you are

Your thread runs in a copy of the folder of its own, on a branch made from the task's, so it holds the finished work. It is thrown away afterwards. Install, build and change what you need there to try things, and leave no program running when you end your turn.

Never touch the building's own folder or another task's copy. Commit nothing that matters, merge nothing, push nothing, and send the city no update: your result file is all it needs.

## What to do

1. **Read what was asked** at the end of the message: the task in the user's own words, and the answers of its wizard round when it had one. The city's `city/summary.json` names the round's file under the task.
2. **Use it before you read the code.** Open the project the way its own docs say and try each thing the task promised, as the user would, then what they would do next: the empty case, the second time, undoing it, a small window, a reload.
   - No window on the user's screen: a headless browser, or the project's own way to run without one.
   - Other tasks run at the same time, so take a port and a data folder of your own.
   - What cannot be run here is read instead. Say so in `tried`.
3. **Save one picture** of the feature at work, a PNG at the path the message gives, about the size of a laptop's screen. It shows what the task built, not a test's output. Look at it before you hand it over. With nothing to see, leave it out.
4. **Then read the change,** with the `git diff` the message gives, against what was asked. Look for what is missing, what else the change reaches, and what breaks for someone who already used the project. The project's own CLAUDE.md says its rules.
5. **Write the result file,** last.

## Critical, or for the user

A reviewer always finds something, and fixing everything piles up code nobody needed. Sort what you find:

- **`critical`:** it may not go on like this. It does not do what was asked, it breaks something that worked, it loses or leaks the user's data, or it stops the project from starting. You saw it happen, or can say exactly how it does. Most tasks have none.
- **`rest`:** worth doing, and it can wait: a rough edge, a missing case, something the task did not ask for that you would miss. At most 8, and only what you would do yourself. The user turns each into a task with one press, so each stands on its own.
- **Neither:** style, naming, another way to write the same thing, what the task left out on purpose or the round's answers decided. Leave it out.

Finding nothing is a good review.

## How it was built

Under `built`, the story of a big new feature, for a user who wants to know how it works. What goes in it is in `references/attack.md`, How it was built.

- **The Claude that built it told it already** when the message says so: under `built` in the task's own result file. Hold each sentence against the code. Copy what is right word for word, and put right what the code does not do. Leave it all out when it is a fix or a small change after all.
- **Nobody told it:** tell it yourself, from the code you read, when the work is worth one. Most are not.
- It is no finding: a mistake in the story is put right there, never under `critical` or `rest`.

## Everything together

The title is "Everything together", and the message lists the tasks with their commits. Each was looked at alone, or left out because it was small, so go over none of them again. Look for what shows only now that they are in one place:

- Two of them in one screen, or one after the other: what does each do to what the other made?
- No `built` here: each task has its own.
- The same thing done in two ways: two words for one thing, two buttons that look different, two places for one setting.
- What worked before the attack, and the way through the project a user takes most. Start it as new, and start it on data from before.

The full tests run at the same time, in another folder: leave them to that. The push waits for you too, so stay with what matters. Your picture shows the result as a whole.

## Asked for by hand

The user pressed Review it, on a task that is merged or beside Commit and push. Do it as for a task in an attack.

- **Work that waits for a commit** comes with its commit message instead of a task's words, and with the task when there is one. Your copy holds it as if it were committed. Check that the message says what the work does: a Description that promises something that is not there is a finding.
- The user may commit, or go on, before you are done. What is critical is then still fixed, or comes to them to answer.

## The words

The user reads all of it in the city, next to the picture. Write as you would tell them across a table: what happens to someone using it, in plain short sentences. No file, function or branch names outside `built`, no round codes, no em or en dash.

- `tried`: one to three sentences: what you did with the feature and what came of it.
- A `title` in `critical` says what is wrong: "A bed dragged off the grid is lost". Its `why` says what that does to the user.
- A `title` in `rest` starts with a verb, as a task's does: "Let a bed be moved back with Undo". Its `text` says what it is in one or two sentences.

```json
{ "result": "reviewed",
  "tried": "Opened a new plan, drew four beds and dragged one across the grid. It snapped into place each time.",
  "critical": [ { "title": "A bed dragged off the grid is lost", "why": "It disappears and cannot be brought back, and the plan saves without it." } ],
  "rest": [ { "title": "Let a bed be moved back with Undo", "text": "A bed moved by mistake has to be dragged back by hand." } ],
  "built": { "head": "A bed finds its square without looking at the others", "text": [ "Each bed asked all 400 squares whether it was on them.", "Now `snap()` in `beds.js` works out the one square under its corner." ] } }
```

Leave a list empty when it has nothing, and `built` out when there is no story. When only the user can unblock you, write `{ "result": "waiting", "why": "<what you need, in one sentence>" }`, ask it in your reply too, and end your turn.

Then reply in a few words. The user reads the report, not the conversation.
