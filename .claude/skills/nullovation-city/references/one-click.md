# Take it from here: the one-click attack

The user right-clicks a building in Nullovation City, presses Take it from here, and picks one of two kinds. The building's leader, which is you, reads its open tasks, picks the ones it can finish without asking which, and they start. All of the work goes on one branch of its own. When it is done, the branch comes back to the user: they read one report, try the branch in their folder, and keep it or throw it away.

- **Normal Attack:** its rounds, its mocks and its questions wait for the user, as in any attack.
- **Rushed Attack:** the user is away. Claude answers its own rounds with what it recommends, and only what the user alone can say waits.

Read this file when a message begins `# Take it from here:`, or when a message of an attack names it. `references/attack.md` holds for everything this file does not change.

## The rules

The user approved these, as they stand:

1. **Read first.** Read every open task of the building, with its notes and answered rounds, and the project's own documents. Change nothing while you read.
2. **Take what you can finish.** Take only tasks you can bring to an end here: built, mocked, or with a round written. Leave out one that needs an account, a purchase or another person.
3. **No waves.** Take tasks that can be built side by side. One that needs another's work first stays for a later attack.
4. **Only what is open.** Take at most six tasks, or the number your message gives, and only ones that are open in the building now. Never add one. When none can be finished, say why in one line and start nothing.
5. **Leave what is theirs.** Leave a task the user let go of before, and one whose round they began to answer. In a normal attack, leave one whose round already waits for them too.
6. **Always a branch.** The whole attack works on one branch of its own, for code and for new files alike, so all of it is in the history once the user keeps it.
7. **Nothing leaves the PC.** Push, publish and send nothing until the user keeps the work.
8. **Go with what you recommend.** In a rushed attack, answer each round in its own file with what you recommend, and go on. The city gives it a hat of its own color, so write nowhere else whose answer it is.
9. **Three things still wait,** in a rushed attack: how something looks, something only the user knows, and anything outside the project's folder. Stop that task there, keep its work, and finish the others. Decide everything else yourself, what is hard to undo too, and put that first in the report.
10. **One report.** Tell the user nothing while a rushed attack runs. Put it all in one report at the end, the decisions they are most likely to change first.
11. **What goes in the report.** For each task, one or two sentences on what changed, and at most two decisions the user may want to change, each with why. What a round answered is not told twice.

## Which part you are

| Your message | You are | Read |
|---|---|---|
| `# Take it from here: <building>` | its leader, reading and picking | Reading, and picking |
| `# Attack merge: <building>`, naming a branch to merge | the same conversation, joining the finished tasks | Merging on the attack's branch |
| `# Attack merge:`, every task is on the branch | the same, at the last step | The full tests |
| `# Attack merge:`, the user takes one task out | the same | Taking a task out |
| `# Attack merge:`, the user keeps the work | the same | Keeping it |
| a task's copy with a `## Attack` section that names Take it from here | one of the tasks | A task of it |

## Reading, and picking

Your message lists the building's open tasks. **You may take** has the ones you can pick from. **Open too, and not yours to take** has the rest, each with why: the city has left out what rule 5 leaves.

1. **Read each task whole:** its description, its notes and its round, in the city's summary, which this skill finds. The answers of a round are in its file in `wizard-rounds/`.
2. **Read the project:** its CLAUDE.md, its plan or design documents, and as much of the code as it takes to tell what exists already and what a task still has to make. Change nothing, and run nothing that does.
3. **Say for each task how it ends here:** built, with a mock, with a round, or not at all. "It needs a store account" and "somebody has to record it" are not at all.
4. **Leave out what needs another task first.** When a task relies on another is in `references/analysis.md`. Take the first of the two, and leave the second for a later attack.
5. **More than you may take?** Pick what is best for the project. What your message lists first is pinned or due soon. In a rushed attack, a task about how something looks stops at its mock, so take one only when nothing you could finish is left.
6. **Pick a model and an effort for each task, and for the merges,** from the list in your message, as `references/analysis.md` says under A model and effort for each task. Leave out a task the message says was picked by hand.

Ask the user nothing, start nothing yourself and send the city nothing. Write your result file last, at the path your message gives, then end your turn with one line naming what you took:

```json
{ "result": "picked",
  "tasks": [ { "task": "Draw the beds on a grid", "taskId": "t_k3v9qa1b2c3", "model": "claude-opus-5-6", "effort": "high" } ],
  "merge": { "model": "claude-opus-5-6", "effort": "high" } }
```

- `taskId`: its id, as listed under its title (`Task id:`), with its title in `task`. It is found by its id; a title alone works only when it is exactly as listed. Anything else is left out.
- Nothing there you can finish: `{ "result": "none", "why": "Every open task needs an account the project does not have." }`. The leader says that line to the user, so write it for them.

Each task you took then starts by itself, in a conversation and a copy of its own, from the branch you are on.

## Merging on the attack's branch

This conversation joins the finished tasks, one prompt each, as `references/attack.md` says under The merge thread, with these changes:

- **Your folder is your own copy,** on the attack's branch, and that is the branch you merge into. Nothing uncommitted in it is the user's.
- **Never touch the user's own folder or the branch it is on,** whatever a rule of the project says about where to work.
- **Push nothing, and send the city nothing,** so step 8 there is left out: a task is ticked off when the user keeps the work.
- **Each task still gets its version, its changelog entry and one commit of its own,** in turn, so one task can be taken out again and the project's branch has them in order once the work is kept.

## The full tests

Once every task that finished is on the branch, a prompt asks for the last step: run the project's full tests here, fix what fails as one more commit, and check that no commit of the branch credits Claude. Leave nothing uncommitted. Then write `{ "result": "tested" }` and end your turn: the branch goes back to the user.

## Taking a task out

The user tried the branch, and one task was wrong. The prompt names its commit:

1. **Drop that commit:** `git rebase --onto <commit>^ <commit>`, on this branch, which was never pushed. Settle what clashes so all the other tasks' work stays, and take its changelog entry out with it.
2. **Keep the other commits as they are,** each with its Summary and its version: the city finds them by those. A version left out in between is fine.
3. **Build and run the full tests again,** fix what fails as one more commit, and commit everything.
4. **Never touch the task's own branch:** it keeps the work, and the task stays open.
5. Write `{ "result": "out" }`, or `{ "result": "stuck", "why": "..." }` when only the user can decide something, such as two tasks that cannot do without each other.

## Keeping it

The user keeps the work, so now it goes in. The prompt gives the steps for this branch, in order: the full tests first when they were never done, the project's own branch merged in here first when it moved on, then that branch brought up to this one in the user's folder, then the push by `references/commit.md`. Write `pushed`, or `committed` when there is no remote. Send the city nothing: it ticks the tasks off by itself.

- **In the user's folder do only that one step,** and leave what they have uncommitted there exactly as it is. A file another program has open there stops it halfway: `references/attack.md` says how to put that right, under The merge thread, step 2.
- **When the project's branch raised its version meanwhile,** every changelog entry of both stays, and the commit that joins the two takes the next version after the highest.

## A task of it

Everything in `references/attack.md` for an attack task holds. Your branch starts from the attack's own branch rather than the project's, and "merged" means merged there. In a normal attack your round, your mock or your question waits for the user as always.

### In a rushed attack

Your message says so. Nobody is there to answer, so:

1. **A round is written, attached and answered by you,** in one turn. Write it with the d-wizard skill, with a recommendation on every question, since that is what you go by, and attach it as the copy says. Then run the command your message gives, with the round's file: it fills each open question in that file with what you recommended, and names any you recommended nothing for. Decide those yourself, and run it again with `--set <question>=<answer>`, a table's row as `<question>.<row>`. A round of the task that was waiting already is answered the same way.
2. **Then build with the answers,** as if the user had sent "done". Never change the file by hand, and never write that the answers are yours: the hat says it.
3. **When the command says that the user is back,** the round is theirs: write `round`, naming its file, and end your turn.
4. **The three things of rule 9 stop the task.** Commit what you have, and write `waiting` with its why and `"yours": true`. For a mock, make it, put it in the task's Mocks note, and begin the why with "The mock is ready:".
5. **Everything else is yours to decide.** What the user is likely to change goes in your report, `"hard": true` on what is hard to undo.
6. **Send the city only** the round you attach and the Mocks note of a mock that waits. What is left to do goes in your report, not in new tasks.
