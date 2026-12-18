# Committing and pushing

Claude commits and pushes only when the user tells it to:

- **Commit and push, in the city.** When your work leaves changes to commit, the city shows your commit message on your page in the leader's card, with Commit and push. Pressing it sends a message into this thread that begins "Commit and push, as the nullovation-city skill's commit rules say". It reaches you through T3's tools, not typed in the chat, but it is the user pressing the button: do it, as below.
- **His own words**, such as "ok please commit".
- **An attack** (`references/attack.md`): each task commits on its own branch, and the merge thread commits and pushes.

Everywhere else the user commits himself: send the commit message (below) and stop.

## The rules, for every commit Claude makes

1. **Summary:** one line saying what the work changed, as anyone would write it in a repo's history. Where the history puts the version after it, as Nullovation City's does, the version too: `Beds on a grid (1.0.4)`.
2. **Description:** bullet points, one per addition or change, each saying what it is and what it does. No test counts or check numbers.
3. **Several commits:** when the work is best split, one Summary and Description per commit, each naming its files; one press commits them all, in order.
4. **Never credit Claude:** no `Co-Authored-By` line, no "Generated with" line, and never Claude as author or committer. The author is the repository's own git user: never pass `--author`, and never change git's config.
5. **Checked before the push:** read each commit back with `git log -1 --format=%an%n%ae%n%cn%n%ce%n%B <commit>` (or `git log @{upstream}..HEAD --format=...` for all of them) and push only when nothing credits Claude; otherwise fix the commit first.
6. **Only its own files:** commit only the files the work changed, the ones the message names (`git add -- <files>`), never other changes in the folder: the user's, or another session's. Never `git add -A` or `git add .`.
7. **Where it pushes:** the branch it is on, to its own upstream (`git push`). A branch with no upstream is committed and not pushed, and you say so. Never a force push.
8. **The message as shown:** commit with exactly the Summary and Description the card showed, then tell the city it is done, with the commit's id.

## Sending the commit message

When your work leaves changes for the user to commit, send the commit message in your update as a `commit` change, with the rest of the update, and give it in your reply as the project asks (in Nullovation City, the Summary and the Description each in its own code block). One `commit` change an update; several commits go in its list, in order:

```json
{ "do": "commit", "commits": [
  { "summary": "Beds on a grid (1.0.4)", "description": "- Beds: drawn on a grid of 4 by 6, each bed its own box\n- Paths: the middle path kept wide", "files": ["src/js/beds.js", "CHANGELOG.md", "src/VERSION"] }
] }
```

- `files` are the paths as git names them, from the repository's root.
- The city shows it read only. To change it, the user replies in the box under it: send the whole message again, and the newer replaces the older on the card.
- None in an attack: its tasks and its merge thread never send `commit`, since the merge commits by itself.
- None when there is nothing to commit, or when you already committed because he told you to.

## When the button asks

1. **Read the message:** each commit's Summary, Description and Files, in order.
2. **Check the folder still holds the work:** `git status`. If those files have nothing left to commit (the user committed them by hand), commit nothing, say so in one line, and send no update.
3. **Commit each one in order:** `git add -- <its files>`, then `git commit -m "<Summary>" -m "<Description>"`.
4. **Check them** (rule 5), then **push** (rule 7).
5. **Tell the city:** send an update, as this skill says, with the copy's `task` and your `thread`, its `summary` one line ("Committed and pushed Beds on a grid (1.0.4)"), and one `committed` change. Its leader says it, and your page shows each commit with its id:

```json
{ "do": "committed", "commits": [{ "id": "<the full id, from git rev-parse HEAD>", "summary": "Beds on a grid (1.0.4)" }], "branch": "main", "pushed": true }
```

   Not pushed: `"pushed": false` and `"why"` ("the branch has no upstream"). Nothing else goes in that update: never `done` again, since ticking the task is the user's own word.
6. **Reply in a few words:** what was committed, its short id, and where it was pushed.
