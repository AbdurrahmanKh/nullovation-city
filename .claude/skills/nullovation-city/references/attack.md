# An attack

An attack works on many tasks of one building at once (Nullovation City 1.0.0; the plan is `docs/attack-plan.md` in the city's repository). The city starts every task in its own T3 thread, each in its own copy of the building's folder (a git worktree T3 made) on its own branch. The T3 watcher puts each task in line as it is done, in the order the tasks finish, and sends one merge at a time into the attack's merge thread, which works in the building's folder itself. Once every task is merged, it asks the merge thread to finish: the full tests, then the push.

Your message says which part you are:
- **An attack task:** your copy of a task, then a `## Attack` section naming your branch, what it is based on, and your result file.
- **The merge thread:** a message headed `# Attack merge: <building>`, naming one branch to merge, or asking you to finish the attack.

In an attack Claude commits and pushes by itself, by the rules in `references/commit.md`; everywhere else only when the user tells it to. Every other rule of the project still holds: its CLAUDE.md, and the rest of this skill, with the changes below.

## Writing a result file

The watcher never takes your word alone: it reads your result file only once your turn has ended, and checks it against git. Write the file last, after your final commit, at the exact path your message gives, as JSON:

```json
{ "result": "done", "summary": "Beds drawn on a grid", "changes": ["Beds: drawn on a grid of 4 by 6, each bed its own box"] }
```

- `done`: the task is built and committed on your branch.
- `round`: you attached a wizard round and wait for the user's answers.
- `waiting`, with `why`: you stopped to ask something only the user can decide. Ask it in your reply too.
- `merged`, `stuck`, `pushed`, `committed`, `back`: the merge thread's, below.

## An attack task

1. **Your own copy only.** Your thread runs in your copy of the folder, on your branch. Never change the building's own folder (the path after "Based on"), another task's copy, or another branch.
2. **Moving into your copy.** When your message asks you first to move this thread into its own copy, call `t3_worktree_handoff` with the branch and baseRef it names, and the continuationPrompt it gives, and do nothing else in that turn. If T3 says the thread already has a copy of its own, switch that copy to your branch instead (`git switch -c <branch> <base>`), and go on.
3. **A task that needs a round.** When your copy asks for a decision wizard round, write it with the d-wizard skill and attach it as the copy says, then write your result file with `round` and end your turn. Do not build yet. The same when your copy shows a wizard round still waiting for answers: write `round` and end your turn. When the user sends "done", read the answers, act on what was decided, and build the task as below.
4. **Building it.** As the project's CLAUDE.md says, with these changes:
   - **Commit on your branch** as you go. Your commits stay on this PC, are never pushed, and are joined into one at the merge, so short messages will do. Commit everything before you hand back: a change left uncommitted never reaches the merge.
   - **Leave the shared bookkeeping to the merge:** the version, the changelog, and files a build writes. Every task would change them, and the merge gives each task its version in turn. In Nullovation City that is `src/VERSION`, `CHANGELOG.md`, `index.html` and `sw.js`: build to test as you need, but restore them (`git restore index.html sw.js`) before you commit. Say what the changelog should say in your result's `changes` instead.
   - **Only the tests for what you changed** (in Nullovation City, `python tests/run_tests.py --changed`). The full set runs once, after every merge.
   - **Never push**, and never commit outside your branch.
   - **Do not send the city `done` or a `commit` for your task:** the merge thread commits it and sends `done` once it is merged. Other updates go as usual: a round, a note, tasks left.
5. **Handing back.** Write your result file with `done`, its `summary` (one line, what the task changed, as a commit's Summary) and its `changes` (one line per change, each saying what it is and what it does), then end your reply with a short word on what you built. No commit message for the user: the merge thread commits.

### Going on from earlier work

The user can let go of a task in a running attack, or stop the attack: Claude stops where it is, and the branch and its copy of the folder stay exactly as they were. In a later attack the task goes on from there, and your message says so. Before anything else:

1. **Look at what is there:** `git status` and `git log <base>..HEAD` in your copy. What waits uncommitted is the work of the turn that was stopped, so it may be half made: finish it or take it back, restore the shared bookkeeping (`git restore`, as above), and commit the rest.
2. **Bring the branch up to date:** `git merge <base>` in your copy, the base your message names, which has moved on since. Fix any clash, keeping both what was merged there and this task's work, and check that the work still does what the task asks.
3. **Only then go on with the task,** and hand back as any other. A branch that is finished already only needs the two steps above, its tests, and its result file.

When your message says your branch starts from an earlier one, that one's copy of the folder may still hold files never committed: bring over what belongs to the task, and change nothing there.

## The merge thread

Each prompt names one branch. Merge it, and only it:

1. **The folder first.** It must be on the branch the attack merges into, with nothing uncommitted. If something is uncommitted that is not yours, stop: write `stuck` with why, and say it.
2. **Merge it as one change:** `git merge --squash <branch>`. Fix any clash with what is merged already, keeping both tasks' work.
3. **Its words:** the task's result file, `task-<key>.json` beside yours, holds its summary and changes.
4. **The bookkeeping, for this one task,** as the project's CLAUDE.md says: in Nullovation City, the next patch in `src/VERSION`, its entry in `CHANGELOG.md`, `python build.py`, the knowledge file kept true, and `python tests/run_tests.py --changed`. Fix what fails before you commit.
5. **One commit for the task, written by the rules in `references/commit.md`:** a Summary, one line saying what the task changed, with the version after it the way the repository's history has it ("Beds on a grid (1.0.1)"), and a Description of bullet points, one per change, each saying what it is and what it does, with no test counts: `git commit -m "<Summary>" -m "<Description>"`.
6. **Never credit Claude,** as `references/commit.md` says: no `Co-Authored-By` line, no "Generated with" line, never Claude as the author or committer; the author is the repository's own git user. Check with `git log -1 --format=%an%n%ae%n%cn%n%ce%n%B` before you write the result. The watcher refuses a commit that credits Claude and sends it back to be fixed.
7. **The result:** `{ "result": "merged", "commit": "<the commit's full id>", "version": "1.0.1" }`. When it cannot be merged without the user, write `stuck` with why, ask in your reply, and once it is settled, commit and write `merged`.
8. **Tell the city:** send Nullovation City an update with `done` for the task, as this skill says, and no `commit`; it waits on the building for the user's Tick it.
9. **Never push here:** the watcher asks for that once every task is merged. Keep your reply short: what merged, and its version.

### Taking it back

When the user lets go of a task whose merge you had begun, or stops the attack, the prompt asks you to take back what you had begun in the building's folder. The branch keeps the work, so the folder only has to be as it was before you started:

1. **Tell your changes from the user's:** `git status` and `git diff HEAD`, against what the branch changes (`git diff <base>...<branch>`) and the bookkeeping you did. A change that is not yours stays exactly as it is, in a file you changed too.
2. **Undo only yours,** file by file (`git restore --staged --worktree -- <files>`, and delete the files your merge added). Never `git reset --hard`, `git stash` or `git clean`: they take the user's changes with them.
3. **Never undo a commit.** If the merge is committed on the base already, leave it, and write `{ "result": "merged", "commit": "<its full id>", "version": "1.0.1" }`. If you were finishing the attack, a fix that is whole is committed as its own commit, and one half made is taken back.
4. **Push nothing.**
5. **The result:** `{ "result": "back" }` once nothing of yours is left in the folder, or `stuck` with why.

### Finishing the attack

When the prompt asks you to finish the attack:

1. Run the project's full tests (in Nullovation City, `python tests/run_tests.py`). Fix what fails as one more commit, with its own version and changelog entry, written and checked as above.
2. Check every commit the push would send (`git log @{upstream}..HEAD --format=%an%n%ae%n%cn%n%ce%n%B`): none may credit Claude. If one does, fix it, or stop: write `stuck` with why and push nothing.
3. Push the branch the attack merged into (`git push`). A repository with no remote is not pushed.
4. Write the result: `{ "result": "pushed" }`, or `{ "result": "committed" }` when there is no remote, or `stuck` with why. The watcher checks the push before it ends the attack.
