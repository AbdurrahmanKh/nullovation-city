# Committing and pushing

Claude commits and pushes only when the user tells it to:

- **Commit and push, in the city.** When your work leaves changes to commit, the city shows your commit message on your page in the leader's card, with Commit and push. Pressing it sends a message into this thread that begins "Commit and push, as the nullovation-city skill's commit rules say". It reaches you through T3's tools, not typed in the chat, but it is the user pressing the button: do it, as below.
- **His own words**, such as "ok please commit".
- **An attack** (`references/attack.md`): each task commits on its own branch, and the merge thread commits and pushes.

Everywhere else the user commits himself: send the commit message (below) and stop.

## The rules, for every commit Claude makes

1. **Summary:** one line saying what the work changed, as anyone would write it in a repo's history, with the version after it (rule 9): `Beds on a grid (1.0.4)`.
2. **Description:** bullet points, one per addition or change, each saying what it is and what it does. No test counts or check numbers.
3. **Several commits:** when the work is best split, one Summary and Description per commit, each naming its files; one press commits them all, in order.
4. **Never credit Claude:** no `Co-Authored-By` line, no "Generated with" line, and never Claude as author or committer. The author is the repository's own git user: never pass `--author`, and never change git's config.
5. **Checked before the push:** read each commit back with `git log -1 --format=%an%n%ae%n%cn%n%ce%n%B <commit>` (or `git log @{upstream}..HEAD --format=...` for all of them) and push only when nothing credits Claude; otherwise fix the commit first.
6. **Only its own files:** commit only the files the work changed, the ones the message names (`git add -- <files>`), never other changes in the folder: the user's, or another session's. Never `git add -A` or `git add .`.
7. **Where it pushes:** the branch it is on, to its own upstream (`git push`). A branch with no upstream is committed and not pushed, and you say so. Never a force push.
8. **The message as shown:** commit with exactly the Summary and Description the card showed, then tell the city it is done, with the commit's id.
9. **Raise the version:** every commit raises the project's version, so each push has one the city's rocket can write. Raise the number the project keeps (a `VERSION` file, `version` in `package.json`, Unity's `bundleVersion` in `ProjectSettings/ProjectSettings.asset`, or wherever its docs or history put it), the last part by one unless the user or the project says otherwise, and name that file among the commit's files. A project that keeps none starts a `VERSION` file at its root with `0.1.0`. Once per commit: raise it as part of the work, before you send the commit message, and not again while that raise is still uncommitted. The project's own rules come first: where its history writes the version another way, or gives a change of this kind none, keep to that. The user's own commits stay as they write them.

## Sending the commit message

When your work leaves changes for the user to commit, send the commit message in your update as a `commit` change, with the rest of the update, and give it in your reply as the project asks (in Nullovation City, the Summary and the Description each in its own code block). One `commit` change an update; several commits go in its list, in order:

```json
{ "do": "commit", "commits": [
  { "summary": "Beds on a grid (1.0.4)", "description": "- Beds: drawn on a grid of 4 by 6, each bed its own box\n- Paths: the middle path kept wide", "files": ["src/js/beds.js", "CHANGELOG.md", "src/VERSION"] }
] }
```

- `files` are the paths as git names them, from the repository's root.
- The city shows it read only. To change it, the user replies in the box under it: send the whole message again, and the newer replaces the older on the card.
- **Reviewed before the commit:** the user can have a second Claude look at it first, with Review it beside Commit and push. When that finds a real problem, a prompt brings you its review file: see each problem under `critical` happen, fix those and only those, commit nothing, and send the whole `commit` message again, with what the fix changed in it. Then write the result file the prompt names. If the user committed meanwhile, the fix is a commit of its own, with its own message and version.
- None in an attack: its tasks and its merge thread never send `commit`, since the merge commits by itself.
- None when there is nothing to commit, or when you already committed because he told you to.

## After any push

However a push was asked, by the button or in his own words, tell the city once it went: an update with a `committed` change listing every commit that went up, newest first (`git push` prints the range; `git log --format='%H %s' <old>..<new>` lists it), so the building's rocket flies and its leader says it. Commits he made himself count when you push them. Never in an attack: the watcher tells the city. When there is no city to reach, skip it.

## When the button asks

1. **Read the message:** each commit's Summary, Description and Files, in order.
2. **Check the folder still holds the work:** `git status`. If those files have nothing left to commit (the user committed them by hand), commit nothing, say so in one line, and send no update.
3. **Commit each one in order:** `git add -- <its files>`, then `git commit -m "<Summary>" -m "<Description>"`.
4. **Check them** (rule 5), then **push** (rule 7).
5. **Tell the city:** send an update, as this skill says, with the copy's `taskId` and `task` and your `thread`, its `summary` one line ("Committed and pushed Beds on a grid (1.0.4)"), and one `committed` change. Its leader says it, and your page shows each commit with its id:

```json
{ "do": "committed", "commits": [{ "id": "<the full id, from git rev-parse HEAD>", "summary": "Beds on a grid (1.0.4)" }], "branch": "main", "pushed": true }
```

   Not pushed: `"pushed": false` and `"why"` ("the branch has no upstream"). Nothing else goes in that update: never `done` again, since ticking the task is the user's own word.
6. **Reply in a few words:** what was committed, its short id, and where it was pushed.
