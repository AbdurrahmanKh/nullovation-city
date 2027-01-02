# An attack

An attack works on many tasks of one building at once (Nullovation City 1.0.0; the plan is `docs/attack-plan.md` in the city's repository). It may go in waves, one after another: to you each wave is an attack of its own, merged, tested and pushed before the next one starts. The city starts every task in its own T3 thread, each in its own copy of the building's folder (a git worktree T3 made) on its own branch. With Extra review on, a second Claude reviews the finished tasks the user picked first (`references/review.md`), and everything together before the push when that was picked too. The T3 watcher puts each finished task in line, in the order the tasks finish, and sends one merge at a time into the attack's merge thread, which works in the building's folder itself and joins each task there with what is merged already. With I read the code first ticked, each merge waits in that folder, not committed, until the user has read it. Once every task is merged, it asks the merge thread to finish: the full tests, then the push.

A building's leader can make an attack by itself too, when the user presses Take it from here. All of that one goes on a branch of its own, which comes back to the user instead of being pushed. Its messages name `references/one-click.md`: read that file with this one.

Your message says which part you are:
- **An attack task:** your copy of a task, then a `## Attack` section naming your branch, what it is based on, and your result file.
- **The merge thread:** a message headed `# Attack merge: <building>`, naming one branch to merge, or asking you to finish the attack.

In an attack Claude commits and pushes by itself, by the rules in `references/commit.md`; everywhere else only when the user tells it to. Every other rule of the project still holds: its CLAUDE.md, and the rest of this skill, with the changes below.

## Writing a result file

The watcher never takes your word alone: it reads your result file only once your turn has ended, and checks it against git. Write the file last, after your final commit, at the exact path your message gives, as JSON:

```json
{ "result": "done", "summary": "Beds drawn on a grid", "changes": ["Beds: drawn on a grid of 4 by 6, each bed its own box"],
  "report": { "text": "Beds snap to a grid, and one bed can take several squares.", "decisions": [ { "what": "A square is 30 cm.", "why": "Seed packets give their spacing in tens of centimetres." } ] } }
```

- `done`: the task is built and committed on your branch, with your part of the report, below.
- `round`: you attached a wizard round and wait for the user's answers. Name its file in `wizard-rounds/` with it, `{ "result": "round", "round": "<its file name>" }`: the watcher reads the answers there as they come.
- `waiting`, with `why`: you stopped to ask something only the user can decide. Ask it in your reply too.
- `fixed`: what a review found is fixed, below.
- `merged`, `ready`, `stuck`, `clash`, `tested`, `pushed`, `committed`, `back`: the merge thread's, below; `picked`, `none` and `out` too, in an attack a leader made (`references/one-click.md`).

## When the user is away

The user can tell an attack's leader "I'm leaving": that attack then goes on without them, and the watcher answers in their place. Its message, or its answer to a question you asked, begins "The user is away, and left this attack to its leader". Then:

1. **Go with what you recommended:** for each question still open, of a round or of your own, take the choice you recommended, and where you recommended nothing decide it yourself by what the task asks for. Go on with the work, say in your reply what you went with, and do not ask about it again.
2. **Three things still wait for the user,** and only these: how something looks (a mock, or drawings to choose from), something only they know, and anything outside the project's folder. When what you asked is one of those, decide nothing: end your turn with your result file as you would write it to wait for them (`round`, `waiting` or `stuck`, with its why), and `"yours": true` in it. It then waits until they are back.
3. **Never answer a wizard round's file yourself:** its answers are the user's. You only build on what you recommended. The one exception is a rushed attack, whose message gives you the command for it (`references/one-click.md`).

## An attack task

1. **Your own copy only.** Your thread runs in your copy of the folder, on your branch. Never change the building's own folder (the path after "Based on"), another task's copy, or another branch.
2. **Moving into your copy.** When your message asks you first to move this thread into its own copy, call `t3_worktree_handoff` with the branch and baseRef it names, and the continuationPrompt it gives, and do nothing else in that turn. If T3 says the thread already has a copy of its own, switch that copy to your branch instead (`git switch -c <branch> <base>`), and go on.
3. **A task that needs a round.** When your copy asks for a decision wizard round, write it with the d-wizard skill and attach it as the copy says, then write your result file with `round`, naming the round's file, and end your turn. Do not build yet. The same when your copy shows a wizard round still waiting for answers: write `round` with its file's name and end your turn. "done" comes from the user, or by itself a minute after the last question is answered: read the round's file then, act on what was decided, and build the task as below.
4. **A task that needs a mock.** When your copy asks for a mock, make it before you build anything, as the skill's A mock for a task says, in the city's `wizard-rounds/` folder rather than your copy, which goes after the merge. With a round, the two come together, and your result is `round`, naming the round's file: a mock that leaves more than 3 decisions brings a round even when your copy asks for none. On its own, send the Mocks note, write your result file with `waiting` and a why that begins "The mock is ready:" and says in a few words what it shows, show it in your reply, and end your turn. When the user says yes, or what to change, go on: build the task as below.
5. **Building it.** As the project's CLAUDE.md says, with these changes:
   - **Commit on your branch** as you go. Your commits stay on this PC, are never pushed, and are joined into one at the merge, so short messages will do. Commit everything before you hand back: a change left uncommitted never reaches the merge.
   - **Leave the shared bookkeeping to the merge:** the version, the changelog, and files a build writes. Every task would change them, and the merge gives each task its version in turn. In Nullovation City that is `src/VERSION`, `CHANGELOG.md`, `index.html` and `sw.js`: build to test as you need, but restore them (`git restore index.html sw.js`) before you commit. Say what the changelog should say in your result's `changes` instead.
   - **Only the tests for what you changed** (in Nullovation City, `python tests/run_tests.py --changed`). The full set runs once, after every merge.
   - **Never push**, and never commit outside your branch.
   - **Do not send the city `done` or a `commit` for your task:** the merge thread commits it and sends `done` once it is merged. Other updates go as usual: a round, a note, tasks left.
6. **Handing back.** Write your result file with `done`, its `summary` (one line, what the task changed, as a commit's Summary), its `changes` (one line per change, each saying what it is and what it does) and its `report`, then end your reply with a short word on what you built. No commit message for the user: the merge thread commits.
7. **After the merge, your copy is gone.** When the user writes to you again, as to ask how something works, T3 makes it anew from the base. It is deleted again ten minutes after your turn, unless a file there is not committed or a commit there is on no other branch. Files git leaves out are deleted with it: put one worth keeping in the building's folder.

### Your part of the report

Once an attack is over, the user reads one report on it in the city, made of what each task says of itself under `report`:

- `text`: one or two sentences on what changed for the user, as someone using the project would say it.
- `decisions`: what you decided on your own that they may want to change, each `what` it is and `why`, in one sentence each. At most two, the one they are most likely to change first, with `"hard": true` on one that is hard to undo. None is fine, and better than one that nobody would change.
- What a wizard round answered is not told twice: the city shows the round itself.
- No file, function, branch or test names. They read it to know what happened, not how.

### How it was built

When your message asks for `built`, your task gets a review, and the user reads there how a big feature was built. Most tasks have none: only a big new feature, or a clever way of doing something that a developer would tell another about. Never a fix, or a change where nothing big changed.

```json
"built": { "head": "A bed finds its square without looking at the others",
  "text": [ "Each bed asked all 400 squares whether it was on them. With 90 beds a drop took 160 ms.", "Now `snap()` in `beds.js` works out the one square under its corner, and looks at nothing else." ],
  "numbers": { "what": "Time to drop a bed", "rows": [ { "name": "90 beds", "before": "160 ms", "now": "5 ms" } ], "note": "Measured on this PC." },
  "watch": "A plan wider than 200 squares rounds the last one.", "made": "Canvas, and one number kept for each bed." }
```

- **`head`:** the trick itself in one short line, not the task's title.
- **`text`:** one to three short paragraphs, as one developer tells another: what was hard, then what the trick is. Functions, files and settings by name, each in backticks.
- **`numbers`,** only when you measured them and the story needs them: at most 5 rows, `before` and `now` with the same unit.
- **`watch` and `made`,** when there is something to say: what to watch for, and what it is made with.
- No picture, and nothing on what was not done. The reviewer holds it against the code, so tell only what is there.

### Reading notes

When your message says the user reads this task's code before it lands, your result carries `reading` too. You built it, so you know best how it is read:

```json
{ "result": "done", "summary": "Beds drawn on a grid", "changes": ["..."],
  "reading": { "order": [ { "place": "src/js/beds.js:120", "why": "Every bed is placed here: the rest follows from it." } ],
    "doubts": ["A bed dragged off the grid snaps back. Nobody said what should happen."], "try": ["Open a plan.", "Drag a bed across the grid."] } }
```

- `order`: only code you changed, in the order that makes your change easiest to follow, the heart of it first, each with a changed line to start at and what to look at there. One line changed is one entry. What you did not change but helps to understand it, say in a few words in the `why` of the entry it explains, never as an entry of its own. At most 8. Leave out tests unless they are the point, and anything a build writes. The city checks each entry against git and leaves out one that is not on a change of yours.
- `doubts`: where a mistake is most likely, and what you decided without being told. At most 6, each one sentence the user reads. An honest "none" is an empty list.
- `try`: how the user sees it work by hand, one step a line, at most 6.

### Going on from earlier work

The user can let go of a task in a running attack, or stop the attack: Claude stops where it is, and the branch and its copy of the folder stay exactly as they were. In a later attack the task goes on from there, and your message says so. Before anything else:

1. **Look at what is there:** `git status` and `git log <base>..HEAD` in your copy. What waits uncommitted is the work of the turn that was stopped, so it may be half made: finish it or take it back, restore the shared bookkeeping (`git restore`, as above), and commit the rest.
2. **Bring the branch up to date:** `git merge <base>` in your copy, the base your message names, which has moved on since. Fix any clash, keeping both what was merged there and this task's work, and check that the work still does what the task asks.
3. **Only then go on with the task,** and hand back as any other. A branch that is finished already only needs the two steps above, its tests, and its result file.

When your message says your branch starts from an earlier one, that one's copy of the folder may still hold files never committed: bring over what belongs to the task, and change nothing there.

### A copy from before

A wave can start by itself, hours after the user set it up. Your message then says when your copy was made. Before anything else, read how the task stands now in the city's summary, at the path the message gives, under the building, by the task's id, which your copy gives on its `Task id:` line (its title may have changed since; by its title only when the summary has no ids), and go by that in place of the copy: its description, its notes and its round.

- An answered round is settled: read its file and build with the answers.
- Write a round first only when `needsRound` is true there, and make a mock first only when `needsMock` is, whatever the copy asks.
- When the task is not among the building's open ones any more, build nothing: write `waiting` with why, say it in your reply, and end your turn.

### Fixing what the review found

With Extra review on and your task picked for it, a second Claude that never saw your work tried your finished task and read its change. When it found something that has to be fixed before the merge, the watcher sends you its review file. It comes once: nobody reviews the fix.

1. **Read `critical` in the review file,** and see each problem happen yourself before you change anything.
2. **Fix those, and only those,** in your own copy: the cause, not the one case the review met. Run the tests for what you changed (in Nullovation City, `python tests/run_tests.py --changed`), leave the shared bookkeeping alone, and commit.
3. **Leave `rest` alone:** it is the user's to decide on.
4. **A problem that is none stays as it is:** the reviewer misread it, or the task or its round decided it so. Name it under `left` with why, in plain words the user reads. When it is a matter of taste, the task's own words win.
5. **Write the result** in the fix's own file, `fix-<key>.json`: `{ "result": "fixed", "left": [ { "title": "The grid hides the paths", "why": "The paths are drawn over the grid." } ] }`, with `left` out when you fixed them all. Bring `task-<key>.json` up to date only if your task's changes now read differently. Reply in a few words.

When only the user can say how a problem should be fixed, write `waiting` with why, and ask it in your reply.

### When your task and a merged one disagree

Nobody tries your finished task with what is merged: the merge thread joins the two at its merge. When it finds that your task and a merged one want opposite things, your task steps aside and the user decides. They may come to your conversation and say what they want. Then:

1. **Bring the merged work in first:** `git merge <base>` in your copy, the base your first message names, so you settle it against what is there now.
2. **Settle it the way they said,** on your branch, keeping everything else of both. Run the tests for what you changed, leave the shared bookkeeping as the base has it, and commit.
3. **End your turn as after any change:** bring `task-<key>.json` up to date if your task's changes now read differently, and reply in a few words. The task goes back in line by itself.

## The merge thread

Each prompt names one branch. Merge it, and only it:

1. **The folder first.** It must be on the branch the attack merges into. Files the user left uncommitted there may stay while the merge touches none of them:
   - List what is uncommitted, staged, untracked and deleted files too (`git status --porcelain --untracked-files=all`), and keep the list: every file on it is the user's until this merge is over, except what an earlier try of this same merge left.
   - Compare it with the files this merge changes: the branch's (`git diff --name-only --no-renames <base>...<branch>`), and the ones the bookkeeping, the build and the tests write (step 4).
   - **No file on both:** merge, and leave the user's files exactly as they are. Git refuses a merge while something else is staged: take those files off the index (`git restore --staged -- <files>`, which leaves them as they are in the folder) and stage them again after the commit.
   - **A file on both:** stop before you merge, and ask in your reply what to do with it. Write `stuck` with why, naming the files, and the same files under `files`, so the merge goes on by itself once they are committed or put back: `{ "result": "stuck", "why": "Config.json is changed in your folder, and this task changes it too.", "files": ["Config.json"] }`.
   - Never discard, stash, overwrite or commit a change that is not yours unless the user tells you to, not even to get a test to pass. When a test fails only because of what they left there, say so in `stuck`.
2. **Merge it as one change:** `git merge --squash <branch>`. Nobody tried the branch with what is merged: joining the two is yours. Settle what clashes so the work of both stays. The prompt quotes what this task asked for, the prompts before it what each merged task asked for, and `git log` has what each one changed. Look past git too: two tasks that touched different lines merge clean and can still break each other, which the tests of step 4 show.
   - **Two tasks that want opposite things** are the one case for the user: both cannot stay, and which one wins changes what they get, not how the code is joined. Pick neither. Take your merge back out of the folder, as under Taking it back, and write the clash in your result file, in place of `back`. Say the same in your reply, and end your turn:

     ```json
     { "result": "clash", "with": "Draw the beds on a grid", "why": "The grid gives every bed one size. This task lets you drag a bed to any size.", "settle": "Keep the grid, and let a bed take several squares." }
     ```

     - `with`: the merged task's title.
     - `why`: what each of the two does, in one or two short sentences, as someone using it would say it. No file, function or branch names.
     - `settle`: how you would settle it, in one plain sentence, when there is a way that keeps what both are for. Leave it empty when only the user can say.
   - **The task then steps aside, and the next one merges.** When the user agrees with your way, its prompt comes again and says so: merge it, and settle it that way. When they say what they want in the task's own conversation instead, its branch comes back changed: merge it as it is then.
   - **A file another program has open there,** as Unity or an editor does, is one git cannot replace: it stops halfway, or goes on and leaves that one as it was. What `git status` then shows and your list does not have is git's doing, not the user's: put exactly that back (`git restore --staged --worktree -- <files>`, and delete the new ones), and write `stuck` with why, naming the file to close, with no `files`.
3. **Its words:** the task's result file, `task-<key>.json` beside yours, holds its summary and changes.
4. **The bookkeeping, for this one task,** as the project's CLAUDE.md says: in Nullovation City, the next patch in `src/VERSION`, its entry in `CHANGELOG.md`, `python build.py`, the knowledge file kept true, and `python tests/run_tests.py --changed`; in another project, its version as `references/commit.md` raises it (rule 9). Fix what fails before you commit.
5. **One commit for the task, written by the rules in `references/commit.md`:** a Summary, one line saying what the task changed, with the version after it the way the repository's history has it ("Beds on a grid (1.0.1)"), and a Description of bullet points, one per change, each saying what it is and what it does, with no test counts: `git add -- <files>` for those of the merge's files not staged yet, then `git commit -m "<Summary>" -m "<Description>" -- <the merge's files>`, naming only the files this merge changed, so nothing of the user's goes in with it.
6. **Never credit Claude,** as `references/commit.md` says: no `Co-Authored-By` line, no "Generated with" line, never Claude as the author or committer; the author is the repository's own git user. Check with `git log -1 --format=%an%n%ae%n%cn%n%ce%n%B` before you write the result. The watcher refuses a commit that credits Claude and sends it back to be fixed.
7. **The result:** `{ "result": "merged", "commit": "<the commit's full id>", "version": "1.0.1" }`. When it cannot be merged without the user, write `stuck` with why, ask in your reply, and once it is settled, commit and write `merged`.
8. **Tell the city:** send Nullovation City an update with `done` for the task, as this skill says, and no `commit`; it waits on the building for the user's Tick it. Name the task by its id, which the prompt gives on `Its id:`, as `taskId` on the update and on the `done`, with its title in `task`: the city then puts the tick in the task's own conversation, whatever the task is called by now.
9. **Never push here:** the watcher asks for that once every task is merged. Keep your reply short: what merged, and its version, and when files of the user's are still uncommitted there, one line naming them ("Still uncommitted in your folder, left as they were: Environment.asset and 2 more.").

### Reading it first

When the prompt says the user reads this task's code before it lands, the merge stops before its commit. They read it in the building's folder, with their own tools:

1. **Steps 1 to 4 above, and no further:** the folder first, the merge as one change, its words, the bookkeeping and the tests. Commit nothing, and send the city nothing yet.
2. **Write `ready`,** with what helps them read it:

   ```json
   { "result": "ready", "version": "1.0.1", "order": [ { "place": "src/js/beds.js:120", "why": "Every bed is placed here: the rest follows from it." } ],
     "doubts": ["A bed dragged off the grid snaps back. Nobody said what should happen."], "try": ["Open a plan.", "Drag a bed across the grid."] }
   ```

   - `order`, at most 8, `doubts` and `try`, at most 6 each, as under Reading notes above. The task's own result file may hold them under `reading`: start from those, and put right what the merge changed, a line that moved or a clash you settled.
   - `order` lists only code the task changed, here too: never a place you only read, the version, the changelog or what a build writes. One line changed is one entry, and what did not change but helps goes in the `why` of the entry it explains. Something you had to change outside the task's files goes under `doubts`. The city leaves out an entry that is not on a change of the task's.
   - Paths are from the folder, with a changed line to start at. Words are for the user: plain and short.
3. **Reply in a few words** that it is ready to read, and end your turn. The city shows the user how much the task changed, your notes, and Commit it.
4. **A change they ask for here** is yours to make, in the folder: make it, run the tests for what changed again, keep your result true (`ready`, with the notes as they are now), and still commit nothing.
5. **Commit only when the watcher's message says they have read it.** Commit the merge's own files as they stand in the folder, with what they changed in those themselves. Every other uncommitted file stays out and as it is, one that changed while they read and tried it too, such as a setting they test with or a file an editor rewrites, unless they told you it belongs to this task. Build again and run the tests for what changed if anything did since your last run, then steps 5 to 9 above: the commit, the check that it credits nobody, `merged`, and `done` for the city.
6. **Let go of, or the attack stopped, while it waits:** the prompt asks you to take it back, as below. Nothing is committed, so everything of the merge is yours to undo, and what they changed in a file of the merge goes with it only if it was your line too: when in doubt, leave it and say so.

### Taking it back

When the user lets go of a task whose merge you had begun, or stops the attack, the prompt asks you to take back what you had begun in the building's folder. The branch keeps the work, so the folder only has to be as it was before you started:

1. **Tell your changes from the user's:** `git status` and `git diff HEAD`, against what the branch changes (`git diff <base>...<branch>`) and the bookkeeping you did. A change that is not yours stays exactly as it is, in a file you changed too.
2. **Undo only yours,** file by file (`git restore --staged --worktree -- <files>`, and delete the files your merge added). Never `git reset --hard`, `git stash` or `git clean`: they take the user's changes with them.
3. **Never undo a commit.** If the merge is committed on the base already, leave it, and write `{ "result": "merged", "commit": "<its full id>", "version": "1.0.1" }`. If you were finishing the attack, a fix that is whole is committed as its own commit, and one half made is taken back.
4. **Push nothing.**
5. **The result:** `{ "result": "back" }` once nothing of yours is left in the folder, or `stuck` with why.

### Finishing the attack

When the prompt asks you to finish the attack:

1. Run the project's full tests (in Nullovation City, `python tests/run_tests.py`). Fix what fails as one more commit, with its own version and changelog entry, written and checked as above. Files the user left uncommitted stay as they are, as in step 1 of the merge, and do not hold the push.
2. Check every commit the push would send (`git log @{upstream}..HEAD --format=%an%n%ae%n%cn%n%ce%n%B`): none may credit Claude. If one does, fix it, or stop: write `stuck` with why and push nothing.
3. Push the branch the attack merged into (`git push`). A repository with no remote is not pushed.
4. Write the result: `{ "result": "pushed" }`, or `{ "result": "committed" }` when there is no remote, or `stuck` with why. The watcher checks the push before it ends the attack.
5. **When the prompt says to push nothing,** do steps 1 and 2, then write `{ "result": "tested" }` and end your turn. Either something was answered for the user while they were away, so the push is theirs to ask for, or a second Claude looks at everything together while you run the tests, and the push waits for both. A later prompt asks for it: then steps 2 to 4, with the full tests again first only if something was committed since they passed.
6. **What that review found comes here first,** when it has to be fixed before the push. The prompt names its review file:
   - See each problem under `critical` happen, then fix those and only those, in the building's folder, the cause of each. `rest` is the user's.
   - Commit it as one more commit, with its own version and changelog entry, written and checked as above, and run the full tests again.
   - Push nothing. Write the fix's own file, `fix-whole.json` (the prompt gives its path): `{ "result": "fixed" }`, with `left` for a problem that is none, as under Fixing what the review found.
   - The same prompt can come for one merged task the user had reviewed by hand while the attack runs: fix it the same way, before the next merge.
