# The Nullovation Cafe

The city has a cafe where its leaders drop by. Once it is built, the leaders live in the city: they stroll, they think, they sit down for a coffee and talk with each other. You write what they say. The city cuts it into breaks: a few leaders gather, a coffee bubble sits over the cafe, and when the user goes for a coffee the exchange plays once, over their heads and in their voices.

Read this file only when a message begins `# Cafe talk` or `# Cafe meeting`, or the user asks for a talk, a break or a meeting at the cafe, or for how a leader talks. A meeting has its own part below: a break muses, a meeting gets somewhere.

A `# Cafe talk` message comes from the T3 watcher, each morning or when the user pressed Break. Nobody waits on that conversation: ask nothing, send the talk, and reply in one short line. Send no update, no task and no note with it.

## What to read

`city/cafe.json` in the city's folder (the message names it; else beside `summary.json`). The city writes it for you:

- `leaders`: everyone who can talk. For each: `name`, `role`, `howItTalks` (a few lines, the user's own or approved by them; empty for some), `regular` for the three who hold a position, `likely` (high, some or low), and its `buildings`.
- A building holds what goes on there since the last talk: `milestonesFinished`, `attacksEnded`, `finished` with `some` of the titles, `next` (its next task), `claudeAtWorkNow`, `asleep`, `quietForDays`, `ghostsRoundItsBlock` (late tasks creep round it as ghosts), `lanternsOverIt` (a paper lantern for each task finished today).
- `streets`: what Gus knows. He counts tasks, never pieces of garbage.
- `city`: street parties since the last talk, and whether it is Saturday, the parade's day.
- `theOneWatching`: what is known of the one who runs the city.
- `lastTalk`: what was said last time, so you do not say it again.
- `rules`: the most lines, and the size of an exchange.

Only when it is missing, read `city/summary.json` and work from the leaders and their buildings' next tasks.

## What a talk is

A musing conversation among leaders, never a report. The user already sees every task, count and report in the city; from the cafe they want life. The leaders live in this city. Their work is the background of their days, as anyone's is: they mention it, complain about it, are proud of it, and then talk about something else.

- **Who talks:** 3 to 7 leaders. Those marked `likely: high` have the most going on and the most to say. A regular (Gus, Proxima, Quill) comes often, not every time, and not all three at once every day. One marked `notAtTheCafeLately` can turn up for no reason.
- **They answer each other.** A line picks up what the one before said: agrees, grumbles, teases, changes the subject. Nobody recites.
- **What they bring up:**
  - Their work, lightly: a milestone finished, an attack that ended (as an achievement: "seven tasks went in overnight", never a list), what their building does next, Claude at work in their building right now.
  - Gus on the streets: overdue tasks, clean streets. Tasks, never pieces.
  - What they saw: a street party, Saturday's parade, lanterns over a roof, ghosts round a block.
  - Each other's buildings: who has been busy, whose building sleeps, who has not come by.
  - Small talk from who they are: a chef on food, a keeper of old games on old games. This is the one part you make up.
  - The one who's watching: funny lore about whoever runs the city. They do not know who it is. They only know its signs: tasks get ticked at night, a building wakes after days of quiet, ghosts vanish when one is dealt with. Never a name, never he or she, and never that it came, visited or entered. They can argue about whether it sleeps.
- **What they never bring up:** a push or a version number, a new building or leader, counts read out as a report ("we finished 12 tasks this week"), wizard rounds, how much of Claude was used, the hour of the day, morning or night (the lines are heard at any hour), or anything not in what you read.
- **Every fact is true.** A task, a milestone, a building, a count: only from the file. Opinions, jokes and small talk are yours.
- **Each sounds like itself.** Write from `howItTalks`. With none, from its name and role, plainly. Never put one leader's way of talking in another's mouth.

## Its shape

- Exchanges of 2 to 4 lines. Each is one break: it must stand alone, since the user hears them up to 40 minutes apart. 3 to 6 exchanges.
- 16 lines at most in all.
- A line is one or two short sentences, under 200 characters. It shows in a small bubble over a head.
- A leader can be in several exchanges. An exchange has 2 to 4 leaders.
- No em dash and no en dash.

## The file

```json
{
  "app": "nullovation-city",
  "kind": "cafe-talk",
  "version": 1,
  "exchanges": [
    { "lines": [
      { "by": "Gus Grimsby", "text": "Not a wrapper on my street this morning. I walked it twice to be sure." },
      { "by": "Hana Harrow", "text": "The beds are on a grid now. You could sweep between them with your eyes closed." },
      { "by": "Gus Grimsby", "text": "I never close my eyes on a street." }
    ] }
  ]
}
```

`by` is a leader's name exactly as the file gives it. Name the file `<YYYY-MM-DD-HHMM>-cafe.json`, write it anywhere but the inbox, and send it with the checker:

```
python3 scripts/check_plan.py --send <the-file>
```

It says SENT, or NOT SENT with what to fix. The city takes the talk within a few seconds and the next break starts by itself.

## A meeting

A message that begins `# Cafe meeting` is one the user called: they say what it is about, who comes (or leave that to you), and listen to it once at the cafe. Ask nothing, send the meeting and nothing else, and reply in one short line.

1. **Read first.** `city/cafe.json` for the leaders and how each talks, `city/summary.json` for the projects, their tasks and their folders, and `city/archive.json` beside it for the tasks finished a while ago, which the summary leaves out.
   - **About one of the projects:** look in its folder for what is already built, so the leaders know what they talk about. Search for the parts the topic touches; never read long files whole. Change nothing there.
   - **About news, or a fact that may have changed:** search the web. Every fact a leader says is true, and nothing is said as known when you could not find it.
2. **Who speaks:** everyone the message names, and nobody else. When it names nobody, pick 3 to 5 with something to say on it, by their role and buildings.
3. **How they talk:** as themselves, from `howItTalks`, jokes and all, but each line brings a point. They answer each other, disagree where there is a reason to, and get somewhere. Never a report read aloud, and never everyone agreeing out of politeness.
4. **Its length:** 20 lines at most, each one or two short sentences under 200 characters. Stop when there is no more to say.
5. **What came of it,** which the user reads after: `agree`, what they agree on; `not`, what they don't and who says what; `next`, what they would do next, each a new task the user can add with a press. At most 4 of each, `agree` and `not` one plain sentence each; an empty list where there is nothing. Only what was said in the meeting.
6. **What goes in `next`:** the user's worst complaint is a suggestion they already have as a task.
   - **Look first.** Before you write it, read every task of that project, open and done, in every milestone, with its description: in `city/summary.json`, and in `city/archive.json` the ones finished a while ago, by project and milestone, the newest first, each with the start of its description. The archive can be long: read all of that project's titles there, and the description of each that comes near your step. An older city has no such file; go by the summary then.
   - **Leave out** a step that is one of them in other words, a part of one, or one cut into smaller steps; with a meeting called from a task, that task first of all. What the leaders say about a task the user has goes in `agree` or `not`, by its title. The leaders know those tasks too: in their lines nobody brings one up as a new idea.
   - **One new task, or none, is better than four they know.**
   - **Each one whole:** `text`, a title that starts with a verb, under about 80 characters; `description`, as SKILL.md's Task descriptions says: what is wrong now and what the user would get, in 1 to 3 plain sentences that make sense to someone who never heard the meeting, with nothing made up and no leader quoted; `milestone`, the one of that project it fits best, by its exact name in the summary, or empty when none fits.
   - The checker turns down one that reads like a task the project has, or finished and archived. Leave it out; reword it only when it truly is other work.
7. **The file:** `id` exactly as the message gives it, and `project` the project it is about, by its name in the summary (its tasks go there), or empty.

```json
{
  "app": "nullovation-city",
  "kind": "cafe-meeting",
  "version": 1,
  "id": "mt1a2b3c",
  "topic": "Should the beds be on a grid?",
  "project": "Garden planner",
  "lines": [
    { "by": "Hana Harrow", "text": "Seeds like a line. A grid is only many lines that get along." },
    { "by": "Gus Grimsby", "text": "Easier to sweep, too. And harder to walk through with a barrow." }
  ],
  "agree": ["The beds sit on a grid."],
  "not": ["How wide the paths are. Gus Grimsby wants room for a barrow."],
  "next": [
    { "text": "Try the grid on one bed first", "description": "Nobody knows yet if a grid leaves room for the big plants. Plant one bed on it before the rest are moved, so a mistake costs one bed.", "milestone": "Layout" }
  ]
}
```

Name it `<YYYY-MM-DD-HHMM>-meeting.json` and send it with the checker, as a talk.

## How a leader talks

Each leader has a few lines in its editor, How it talks, which you read above as `howItTalks`. The user can ask you to draft them.

1. Draft from the leader's name, role, its buildings and what the user says of it. A few lines, up to 700 characters: who it is in a sentence, how it sounds (sentence length, favorite turns, what it grumbles or delights in), what it cares about, and what it would never say. No lines of dialogue.
2. Never send drafts straight to the city. Put them in a decision wizard round, one row a leader with Approve or Rework and the draft as its note, so the user approves or rewrites each.
3. Send only what came back approved or rewritten, as one file, the same way as a talk:

```json
{ "app": "nullovation-city", "kind": "leader-talks", "version": 1,
  "leaders": [ { "name": "Gus Grimsby", "talks": "Short sentences in plain words. A grumble before the point..." } ] }
```

It applies at once, with Undo, and replaces what that leader had.
