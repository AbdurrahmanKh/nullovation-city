#!/usr/bin/env python3
"""Checks a Nullovation City tasks file, plan, or change (an update for the city's inbox) before it is handed over.

Errors are things the user would notice or the tool would drop: fix all of them.
Warnings are judgment calls: read them and fix what applies.

Usage: python3 check_plan.py <tasks-plan-or-change.json>
       python3 check_plan.py --send <change.json>

With --send, an update with no errors goes into the city's inbox, and the file given is removed; with an error, nothing
is sent. Write the update anywhere but the inbox, then send it this way: the city takes a file from its inbox within a
few seconds, so one written there by hand is taken before it can be checked, and one it cannot read is put aside with
an error the user sees.

An update names a task by its id, "taskId", as the city's summary and every copy give it, with its title beside it. Where
the summary can be read, a project or a task the city does not have is an error, so it is fixed here and the user never
sees it; and a task named by its title alone is sent with its id written in. An id you give is never written over: the
summary lists no id for a ticked task, so the id of a ticked copy stays its own, never the open copy's of the same title.
The city writes the summary only while it is open, so once it is old, an id it does not have is only a warning: the
task may have been added since, on the phone for one.
"""
import datetime, json, os, pathlib, re, sys, time

LIMITS = {'name': 120, 'description': 8000, 'milestone': 120, 'task': 500, 'task_description': 8000, 'idea_title': 200}
ICONS = {'doc', 'code', 'github', 'claude', 'chat', 'folder', 'web'}
DASHES = {'\u2014': 'em dash', '\u2013': 'en dash'}
STATUS_WORDS = ['currently', 'current work', 'right now', 'in progress', 'working on', 'next step', 'this week', 'upcoming', 'so far', 'at the moment', 'status']
LABELED = re.compile(r'^\s*(Why|Done when|Where|Notes)\s*:', re.M | re.I)
CODES = re.compile(r'(?<![A-Za-z0-9])[A-Z]{1,2}\d{1,2}[a-z]?(?![A-Za-z0-9])')
FILES = re.compile(r'(?<![A-Za-z])[A-Za-z]:\\|(?:^|[\s(])[\w./\\-]+\.(?:js|py|html|css|md|json|cs|ts|txt|png|gif|jpg|psd|pdf)\b', re.I)


def check_description(d, tw, warnings):
    """A task's description is what the task is and what the user wants, in plain sentences like theirs: no labeled
    lines, no round codes, no files, and never the process of making it."""
    if LABELED.search(d):
        warnings.append(f'{tw}: the description uses labeled lines (Why:, Done when:, Where:, Notes:); write plain sentences, as the user writes')
    codes = sorted(set(CODES.findall(d)))
    if codes:
        warnings.append(f'{tw}: the description names {", ".join(codes)}; round codes mean nothing to the user, so say the decision in plain words or leave it out')
    if FILES.search(d):
        warnings.append(f'{tw}: the description names files; the next session finds them, and mocks and attachments go in their own notes')
    if len(d) > 1500:
        warnings.append(f'{tw}: the description runs {len(d)} characters; keep what the task is and what the user wants, and leave the process in the conversation')


NOT_SENT = 'NOT SENT: fix the file, then send it again'
OLD_SUMMARY = 10 * 60      # seconds after which an id the summary does not have may be a task added since it was written


def load(path):
    try:
        return json.load(open(path, encoding='utf-8'))
    except Exception as e:
        hint = ''
        if 'escape' in str(e).lower():   # most often a Windows path written with single backslashes
            hint = '; JSON writes a backslash twice, so a Windows path reads "D:\\\\Storage\\\\..." in the file'
        print(f'ERROR: not valid JSON: {e}{hint}')
        return None


def inbox_folder():
    """The city's inbox, found as the skill says: ~/.claude/nullovation-city.json, else the Claude Code at work hooks,
    whose fourth argument is the city's folder."""
    home = pathlib.Path.home() / '.claude'
    try:
        cfg = json.load(open(home / 'nullovation-city.json', encoding='utf-8'))
        if cfg.get('inbox'):
            return pathlib.Path(cfg['inbox'])
        if cfg.get('folder'):
            return pathlib.Path(cfg['folder']) / 'inbox'
    except Exception:
        pass
    try:
        settings = json.load(open(home / 'settings.json', encoding='utf-8'))
        for groups in (settings.get('hooks') or {}).values():
            for g in groups or []:
                for h in g.get('hooks') or []:
                    args = h.get('args') or []
                    if len(args) >= 4 and 'nullovation-city-status' in str(args[0]):
                        return pathlib.Path(args[3]) / 'inbox'
    except Exception:
        pass
    return None


def send(path, data):
    """Puts a checked update into the inbox under its own name (a number after it when the inbox has one by that
    name), written whole under another name first, so the city never reads half of it, then removes the file given."""
    inbox = inbox_folder()
    if inbox is None:
        print('NOT SENT: the city\'s inbox was not found: no ~/.claude/nullovation-city.json and no Claude Code at work hooks')
        return 1
    src = pathlib.Path(path).resolve()
    inbox.mkdir(parents=True, exist_ok=True)
    if src.parent == inbox.resolve():
        print(f'WARNING: {src.name} was written in the inbox itself, so the city may have taken it before this check; write the next one elsewhere and send it with --send')
        return 0
    name, n = src.name, 2
    while (inbox / name).exists():
        name = f'{src.stem}-{n}{src.suffix}'
        n += 1
    part = inbox / (name + '.part')     # the city takes only .json files
    with open(part, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    os.replace(part, inbox / name)
    src.unlink()
    print(f'SENT: {inbox / name}')
    return 0


def main(path, sending=False):
    data = load(path)
    if data is None:
        if sending:
            print(NOT_SENT)
        return 1
    if sending and not (isinstance(data, dict) and data.get('kind') in ('change', 'cafe-talk', 'cafe-meeting', 'leader-talks')):
        print('ERROR: only an update (kind "change"), a cafe talk or meeting, or how the leaders talk goes to the inbox; a tasks file or a plan is loaded in the city')
        print(NOT_SENT)
        return 1
    rc = check(data)
    if not sending:
        return rc
    if rc:
        print(NOT_SENT)
        return 1
    return send(path, data)


def check(data):
    errors, warnings = [], []

    def walk(x, where):
        if isinstance(x, str):
            for ch, name in DASHES.items():
                if ch in x:
                    errors.append(f'{where}: contains an {name}; use a comma, colon, semicolon, or hyphen')
        elif isinstance(x, dict):
            for k, v in x.items():
                walk(v, f'{where}.{k}')
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f'{where}[{i}]')
    walk(data, 'plan')

    if data.get('kind') == 'tasks':
        return check_tasks(data, errors, warnings)
    if data.get('kind') == 'change':
        return check_change(data, errors, warnings)
    if data.get('kind') == 'cafe-talk':
        return check_cafe(data, errors, warnings)
    if data.get('kind') == 'cafe-meeting':
        return check_meeting(data, errors, warnings)
    if data.get('kind') == 'leader-talks':
        return check_talks(data, errors, warnings)
    if data.get('app') != 'nullovation-city' or data.get('kind') != 'plan' or data.get('version') != 1:
        errors.append('the top level needs "app": "nullovation-city", "kind": "plan" or "tasks", "version": 1')
    p = data.get('project')
    if not isinstance(p, dict):
        errors.append('the plan needs a "project" object')
        return report(errors, warnings, None)
    if 'name' in p and (not isinstance(p['name'], str) or not p['name'].strip()):
        errors.append('project.name, when present, must be a non-empty string; leave it out to keep the name')
    if isinstance(p.get('name'), str) and len(p['name']) > LIMITS['name']:
        errors.append(f'project.name is over {LIMITS["name"]} characters')
    desc = p.get('description')
    if not isinstance(desc, str) or not desc.strip():
        errors.append('project.description (the About) is missing; the project view opens with it')
    else:
        if len(desc) > LIMITS['description']:
            errors.append(f'project.description is over {LIMITS["description"]} characters')
        if len(desc) > 900:
            warnings.append(f'the About is {len(desc)} characters; an About should be one to three sentences')
        hits = [w for w in STATUS_WORDS if w in desc.lower()]
        if hits:
            warnings.append(f'the About mentions {hits}; it should hold only facts unlikely to change, never current work or status')
    ms = p.get('milestones')
    if not isinstance(ms, list) or not ms:
        errors.append('project.milestones must be a non-empty list')
        ms = []
    if len(ms) > 6:
        warnings.append(f'{len(ms)} milestones; plans usually need two to five, so check for groups that could merge')
    seen, first_open, n_tasks = {}, None, 0
    for i, m in enumerate(ms):
        where = f'milestone {i + 1}'
        if not isinstance(m, dict) or not isinstance(m.get('name'), str) or not m['name'].strip():
            errors.append(f'{where} has no name')
            continue
        where = f'milestone "{m["name"]}"'
        if len(m['name']) > LIMITS['milestone']:
            errors.append(f'{where}: the name is over {LIMITS["milestone"]} characters')
        tasks = m.get('tasks')
        if not isinstance(tasks, list) or not tasks:
            errors.append(f'{where} has no tasks')
            continue
        if len(tasks) > 10:
            warnings.append(f'{where} has {len(tasks)} tasks; check that each is needed, or split the milestone')
        for j, t in enumerate(tasks):
            tw = f'{where}, task {j + 1}'
            if not isinstance(t, dict) or not isinstance(t.get('text'), str) or not t['text'].strip():
                errors.append(f'{tw} has no title ("text")')
                continue
            n_tasks += 1
            tw = f'task "{t["text"][:50]}"'
            if len(t['text']) > LIMITS['task']:
                errors.append(f'{tw}: the title is over {LIMITS["task"]} characters')
            elif len(t['text']) > 90:
                warnings.append(f'{tw}: the title is long; aim for under about 80 characters')
            key = t['text'].strip().lower()
            if key in seen:
                errors.append(f'{tw} appears twice, also in {seen[key]}')
            seen[key] = where
            d = t.get('description')
            if not isinstance(d, str) or not d.strip():
                errors.append(f'{tw} has no description; every task needs one to be ready to work on')
            else:
                if len(d) > LIMITS['task_description']:
                    errors.append(f'{tw}: the description is over {LIMITS["task_description"]} characters')
                check_description(d, tw, warnings)
            due = t.get('due')
            if due not in (None, ''):
                try:
                    datetime.date.fromisoformat(due)
                except Exception:
                    errors.append(f'{tw}: due must be YYYY-MM-DD, not {due!r}')
            check_shift(t, tw, errors)
            if 'done' in t and not isinstance(t['done'], bool):
                errors.append(f'{tw}: done must be true or false')
            if first_open is None and not t.get('done'):
                first_open = t['text']
    for i, idea in enumerate(p.get('ideas') or []):
        if not isinstance(idea, dict) or not (str(idea.get('title') or '').strip() or str(idea.get('text') or '').strip()):
            errors.append(f'idea {i + 1} is empty')
        elif len(str(idea.get('title') or '')) > LIMITS['idea_title']:
            errors.append(f'idea {i + 1}: the title is over {LIMITS["idea_title"]} characters')
    for i, link in enumerate(p.get('links') or []):
        if not isinstance(link, dict) or not isinstance(link.get('url'), str) or not link['url'].strip():
            errors.append(f'link {i + 1} has no url')
        elif link.get('icon') not in ICONS:
            warnings.append(f'link {i + 1}: icon {link.get("icon")!r} is not one of {sorted(ICONS)}; the tool picks one from the address')
    summary = f'{len(ms)} milestones, {n_tasks} tasks, {len(p.get("ideas") or [])} ideas, {len(p.get("links") or [])} links. What is next: {first_open or "nothing open"}'
    return report(errors, warnings, summary)


SHIFTS = ['create', 'think', 'errand']


def check_shift(t, tw, errors):
    if 'shift' in t and t['shift'] not in SHIFTS:
        errors.append(f'{tw}: shift, when given, is one of {", ".join(SHIFTS)}, in lower case; leave it out when you cannot tell')


def check_task(t, tw, errors, warnings, seen, where):
    if not isinstance(t, dict) or not isinstance(t.get('text'), str) or not t['text'].strip():
        errors.append(f'{tw} has no title ("text")')
        return False
    tw = f'task "{t["text"][:50]}"'
    if len(t['text']) > LIMITS['task']:
        errors.append(f'{tw}: the title is over {LIMITS["task"]} characters')
    elif len(t['text']) > 90:
        warnings.append(f'{tw}: the title is long; aim for under about 80 characters')
    key = t['text'].strip().lower()
    if key in seen:
        errors.append(f'{tw} appears twice')
    seen[key] = where
    d = t.get('description')
    if not isinstance(d, str) or not d.strip():
        errors.append(f'{tw} has no description; every task needs one, even a short one')
    elif len(d) > LIMITS['task_description']:
        errors.append(f'{tw}: the description is over {LIMITS["task_description"]} characters')
    else:
        check_description(d, tw, warnings)
    due = t.get('due')
    if due not in (None, ''):
        try:
            datetime.date.fromisoformat(due)
        except Exception:
            errors.append(f'{tw}: due must be YYYY-MM-DD, not {due!r}')
    check_shift(t, tw, errors)
    return True


def check_tasks(data, errors, warnings):
    if data.get('app') != 'nullovation-city' or data.get('version') != 1:
        errors.append('the top level needs "app": "nullovation-city", "kind": "tasks", "version": 1')
    ms = data.get('milestone')
    if ms is not None and (not isinstance(ms, str) or len(ms) > LIMITS['milestone']):
        errors.append(f'milestone, when present, must be a name of up to {LIMITS["milestone"]} characters')
    tasks = data.get('tasks')
    if not isinstance(tasks, list) or not tasks:
        errors.append('a tasks file needs a non-empty "tasks" list')
        tasks = []
    seen = {}
    n = sum(1 for j, t in enumerate(tasks) if check_task(t, f'task {j + 1}', errors, warnings, seen, 'this file'))
    return report(errors, warnings, f'{n} tasks' + (f' for the milestone "{ms}"' if ms else ', milestone picked when loading') + '.')


CHANGES = {'done', 'add-note', 'add-tasks', 'edit-description', 'add-link', 'replace-plan', 'add-round', 'commit', 'committed', 'attack-groups'}
CLAUDE_CREDIT = re.compile(r'co-authored-by\s*:|generated with', re.I)   # what a commit message never carries (references/commit.md); a feature named for Claude is fine
NOTE_KINDS = ['decision', 'mocks', 'attachments', 'how']     # what the skill sends
TASK_KINDS = {'decision': 'Important decisions', 'mocks': 'Mocks', 'attachments': 'Important attachments'}   # a task's own, one each, by title
OLD_KINDS = ['status', 'plan']                             # the city still reads them, from an older skill
NOTE_ICONS = ['sticky', 'bulb', 'book', 'blueprint']


class City:
    """A project's tasks as the city has them, from its summary: the ids of the open ones and of repeats that wait, and
    every title that is not in the archive. With them, the tasks an update added since the summary was written (one sent a
    moment ago, or while the city is closed), which have no id yet and go by their title. `found` is False when the summary
    cannot be read, and nothing is checked then; `project` is None when the city has no project by that name. `age` is the
    seconds since the summary was written, and `unknown` the ids let through because it is old."""
    def __init__(self, project):
        self.found, self.project, self.names = False, None, []
        self.age, self.unknown = 0, []
        self.ids, self.titles, self.new = {}, {}, set()      # id: (title, state); title: [(id, state)]; titles added since
        inbox = inbox_folder()
        try:
            path = inbox.parent / 'city' / 'summary.json'
            d, written = json.load(open(path, encoding='utf-8')), path.stat().st_mtime
            projects = [p for p in d['projects'] if isinstance(p, dict) and isinstance(p.get('name'), str)]
        except Exception:
            return
        self.found, self.names = True, [p['name'] for p in projects]
        self.age = time.time() - written
        self.project = next((p for p in projects if key(p['name']) == key(project)), None)
        if self.project is None:
            return
        for m in self.project.get('milestones') or []:
            for state in ('open', 'waiting', 'done'):
                for t in m.get(state) or []:
                    title, ident = (t.get('task'), t.get('id')) if isinstance(t, dict) else (t, None)
                    if not isinstance(title, str):
                        continue
                    if isinstance(ident, str) and ident:
                        self.ids[ident] = (title, state)
                    self.titles.setdefault(key(title), []).append((ident if isinstance(ident, str) else '', state))
        for folder in (inbox, inbox / 'done'):               # what an update added since: not in the summary yet
            try:
                files = [x for x in folder.iterdir() if x.suffix == '.json' and x.stat().st_mtime >= written - 5]
            except Exception:
                continue
            for x in files:
                try:
                    self.adds(json.load(open(x, encoding='utf-8')))
                except Exception:
                    pass

    def adds(self, data):
        """The titles of the tasks an update adds to this project."""
        if not isinstance(data, dict) or key(data.get('project')) != key((self.project or {}).get('name')) or not isinstance(data.get('changes'), list):
            return
        for c in data['changes']:
            if not isinstance(c, dict):
                continue
            tasks = c.get('tasks') if c.get('do') == 'add-tasks' else None
            if c.get('do') == 'replace-plan' and isinstance(c.get('plan'), dict):
                tasks = [t for m in c['plan'].get('milestones') or [] if isinstance(m, dict) for t in m.get('tasks') or []]
            self.new |= {key(t['text']) for t in tasks or [] if isinstance(t, dict) and isinstance(t.get('text'), str)}

    def find(self, ident, title):
        """The task something names: (its id, its title, its state), by its id first, then its title, any case, with an
        id written where the title goes still its id. Its id is '' and its state 'new' for one added since the summary was
        written; None when the city has no such task."""
        for v in (ident, title):
            if isinstance(v, str) and v.strip() in self.ids:
                return (v.strip(), *self.ids[v.strip()])
        rows = self.titles.get(key(title)) if isinstance(title, str) else None
        if rows:
            ident, state = next((r for r in rows if r[1] == 'open'), rows[0])
            return ident, next((t for i, (t, _) in self.ids.items() if i == ident), title.strip()), state
        if isinstance(title, str) and key(title) in self.new:
            return '', title.strip(), 'new'
        return None


key = lambda s: str(s or '').strip().lower()


def check_named(x, where, city, errors, need=False, stamp=True):
    """The task a part of an update names, by its "taskId" and its "task": shaped right, and, where the summary can be
    read, a task the city has. Returns what was found (its id, title and state), and writes the id into a part that gave
    none, so the city finds the task by it whatever it is called when the update is read. An id that was given stays as
    it is, found or not: the summary has none for a ticked or archived task, which the city still knows by its id, and
    the title beside it may be a newer copy's. The city takes one it does not have by the title itself. One an old summary
    does not have is
    also noted in city.unknown, to warn of it and refuse nothing: the task may have been added since."""
    ident, title = x.get('taskId'), x.get('task')
    if 'taskId' in x and (not isinstance(ident, str) or not re.match(r'^[A-Za-z0-9_-]{1,60}$', ident.strip())):
        errors.append(f'{where}: "taskId", when given, is the task\'s id, as the summary and its copy give it')
        return None
    if 'task' in x and (not isinstance(title, str) or not title.strip()):
        errors.append(f'{where}: "task", when given, is the task\'s title, as in the summary; its id goes in "taskId"')
        return None
    if not ident and not title:
        if need:
            errors.append(f'{where} needs "taskId": the task\'s id, as the summary and its copy give it, with its title in "task"')
        return None
    if city is None or not city.found or city.project is None:
        return None
    if ident and city.age > OLD_SUMMARY and ident.strip() not in city.ids:
        if ident.strip() not in city.unknown:
            city.unknown.append(ident.strip())
        return None
    got = city.find(ident, title)
    if got is None:
        said = ' and '.join(x for x in ((f'"{title.strip()}"' if title else ''), (f'the id {ident.strip()}' if ident else '')) if x)
        errors.append(f'{where}: the city has no task {said} in {city.project["name"]}, so it could not tell which task is meant. Name it by its id, "taskId", as the '
                      'summary gives it under the project\'s open tasks; when the task is gone, ticked off and archived or deleted, leave this out')
        return None
    if stamp and got[0] and (not ident or ident.strip() == got[0]):
        x['taskId'] = got[0]
        if not title or title.strip() == got[0]:
            x['task'] = got[1]                      # its title beside it, for a reader and as the backup
    return got


def check_change(data, errors, warnings):
    if data.get('app') != 'nullovation-city' or data.get('version') != 1:
        errors.append('the top level needs "app": "nullovation-city", "kind": "change", "version": 1')
    if not isinstance(data.get('project'), str) or not data['project'].strip():
        errors.append('a change needs "project": the project name, exactly as in the city summary')
    city = City(data.get('project')) if isinstance(data.get('project'), str) else None
    if city is not None and city.found and city.project is None:
        errors.append(f'the city has no project "{data["project"].strip()}", so it would put the update aside with an error the user sees. Its projects: ' + '; '.join(city.names))
    if city is not None and city.found and city.project is not None:
        city.adds(data)                             # a task this update adds can be named in it at once
    check_named(data, 'the update', city, errors)
    if 'thread' in data and (not isinstance(data['thread'], str) or not re.match(r'^[A-Za-z0-9._:-]{1,80}$', data['thread'])):
        errors.append('"thread", when given, is the T3 thread id from T3CODE_THREAD_ID, as it is; leave it out outside T3')
    changes = data.get('changes')
    if not isinstance(changes, list) or not changes:
        errors.append('a change needs a non-empty "changes" list')
        changes = []
    kinds, seen, task_notes = [], {}, {}
    for i, c in enumerate(changes):
        where = f'change {i + 1}'
        if not isinstance(c, dict) or c.get('do') not in CHANGES:
            errors.append(f'{where}: "do" must be one of {sorted(CHANGES)}')
            continue
        do = c['do']
        kinds.append(do)
        if do in ('done', 'edit-description', 'add-round'):
            got = check_named(c, f'{where} ({do})', city, errors, need=True)
            if got and do == 'done' and got[2] == 'done':
                warnings.append(f'{where} (done): "{got[1]}" is ticked off already, so the city leaves this out')
        if do == 'edit-description' and (not isinstance(c.get('description'), str) or not c['description'].strip()):
            errors.append(f'{where} (edit-description) needs the whole new "description"')
        elif do == 'edit-description':
            warnings.append(f'{where} (edit-description): only for a change to what the task is; progress, decisions and round answers never go in a description')
            check_description(c['description'], where + ' (edit-description)', warnings)
        if do == 'add-note' and not (str(c.get('title') or '').strip() or str(c.get('text') or '').strip()):
            errors.append(f'{where} (add-note) is empty')
        if do == 'add-note':
            if 'task' in c or 'taskId' in c:
                check_named(c, f'{where} (add-note)', city, errors)
            if c.get('kind') in OLD_KINDS:
                errors.append(f'{where} (add-note): the skill no longer sends a {c["kind"]} note; a task\'s history and Claude\'s plans stay in the conversation, and notes are for the user to read')
            elif 'kind' in c and c['kind'] not in NOTE_KINDS:
                errors.append(f'{where} (add-note): "kind" is one of {", ".join(NOTE_KINDS)}')
            elif 'kind' not in c and str(c.get('title') or '').strip().lower() in [t.lower() for t in TASK_KINDS.values()]:
                kind = next(k for k, t in TASK_KINDS.items() if t.lower() == str(c['title']).strip().lower())
                errors.append(f'{where} (add-note) is titled {c["title"].strip()} with no "kind": the city would keep it with the user\'s notes as a new note each time. Send "kind": "{kind}" and its task.')
            elif 'kind' not in c and c.get('icon') == 'bulb':
                pass                                        # an idea the user picked to keep: a note of its own, with theirs
            elif 'kind' not in c:
                warnings.append(f'{where} (add-note) names no "kind": the city keeps it with the user\'s notes as a new note. Name decision, mocks, attachments or how, or send "icon": "bulb" for an idea the user picked to keep.')
            elif c['kind'] == 'how':
                warnings.append(f'{where} (add-note): send how something works only when the user asked for it; the city is not a knowledge base')
            elif not str(c.get('task') or c.get('taskId') or data.get('task') or data.get('taskId') or '').strip():
                errors.append(f'{where} (add-note): a {c["kind"]} note names no task. It goes on the task it is about, never with the user\'s notes, and the city leaves it out: name the task, by its id as in the summary, or send none')
            else:
                own = c if str(c.get('task') or c.get('taskId') or '').strip() else data
                nk = (str(own.get('taskId') or '').strip() or key(own.get('task')), c['kind'])      # by its id once found, which check_named wrote in
                if nk in task_notes:
                    errors.append(f'{where} (add-note): a second {c["kind"]} note for the same task as {task_notes[nk]}. A task keeps one {c["kind"]} note: send one, with every line it held and what is new')
                task_notes[nk] = where
            if 'icon' in c and c['icon'] not in NOTE_ICONS:
                errors.append(f'{where} (add-note): "icon", when given, is one of {", ".join(NOTE_ICONS)}')
            text = str(c.get('text') or '')
            if len([x for x in text.splitlines() if x.strip()]) > 8:
                warnings.append(f'{where} (add-note) runs over 8 lines: a note is a few lines for the user to read; the rest belongs in the project\'s own files')
        if do == 'add-link' and (not isinstance(c.get('url'), str) or not c['url'].strip()):
            errors.append(f'{where} (add-link) has no url')
        elif do == 'add-link' and not re.match(r'^[a-z][a-z0-9+.-]*://', c['url'].strip(), re.I) and not re.search(r'\.[A-Za-z0-9]{1,5}$', c['url'].strip()):
            warnings.append(f'{where} (add-link) looks like a folder; a link is for a document made for the user to read')
        if do == 'add-tasks':
            tasks = c.get('tasks')
            if not isinstance(tasks, list) or not tasks:
                errors.append(f'{where} (add-tasks) needs a non-empty "tasks" list')
            else:
                for j, task in enumerate(tasks):
                    check_task(task, f'{where}, task {j + 1}', errors, warnings, seen, where)
                    check_linked(task, f'{where}, task {j + 1}', data, errors, warnings)
        if do == 'add-round':
            name = c.get('file')
            if not isinstance(name, str) or not name.strip().lower().endswith('.json') or any(x in name for x in '/\\:'):
                errors.append(f'{where} (add-round) needs "file": the round file\'s name in wizard-rounds, such as 2026-10-22-draw-the-beds-round1.json')
            rd = c.get('round')
            brainstorm = isinstance(rd, dict) and isinstance(rd.get('config'), dict) and rd['config'].get('kind') == 'brainstorm' \
                and isinstance(rd.get('topic'), dict) and (isinstance(rd.get('suggest'), list) or isinstance(rd.get('ideas'), list))
            if 'round' in c and not brainstorm and not (isinstance(rd, dict) and isinstance(rd.get('config'), dict) and isinstance(rd.get('questions'), list)):
                errors.append(f'{where} (add-round): "round", when given, is the round itself: {{ "config": {{...}}, "questions": [...] }}, or a brainstorm with "config" (kind "brainstorm"), "topic" and its cards')
        if do == 'commit':
            check_commit(c, where, errors, warnings)
        if do == 'committed':
            check_committed(c, where, errors)
        if do == 'attack-groups':
            check_groups(c, where, errors, warnings, city)
        if do == 'replace-plan' and not isinstance(c.get('plan'), dict):
            errors.append(f'{where} (replace-plan) needs a "plan" object with the About, milestones and tasks')
    if city is not None and city.unknown:
        n, unit = next((int(city.age // s), u) for s, u in ((86400, 'day'), (3600, 'hour'), (60, 'minute')) if city.age >= s)
        warnings.append(f'the city\'s summary is {n} {unit}{"" if n == 1 else "s"} old and has no task with the id {", ".join(city.unknown)}. The city writes it only while it '
                        'is open, so a task added since, on the phone for one, is not in it yet. The id goes as written, for the city to find: keep it in.')
    if kinds.count('commit') > 1:
        errors.append('one "commit" change an update: put every commit in its "commits" list, in order')
    if kinds.count('attack-groups') > 1:
        errors.append('one "attack-groups" change an update: its waves replace the ones before')
    ask = [k for k in kinds if k in ('done', 'edit-description', 'replace-plan', 'commit')]
    return report(errors, warnings, f'{len(kinds)} changes for "{data.get("project")}": {", ".join(kinds) or "none"}.'
                  + (f' {len(ask)} wait for the user to apply.' if ask else ' All apply at once, with Undo.'))


def check_linked(t, tw, data, errors, warnings):
    """A task the update adds is new, with no T3 conversation: "thread": true links it to this one, when the user asked."""
    if not isinstance(t, dict) or 'thread' not in t:
        return
    if t['thread'] is not True:
        errors.append(f'{tw}: "thread" on a task is true, to link it to this conversation, or left out; the thread\'s id goes in the update\'s own "thread"')
    elif not data.get('thread'):
        errors.append(f'{tw} is linked to this conversation, but the update names no "thread"')
    else:
        warnings.append(f'{tw} is linked to this conversation: only when the user asked for it; a new task has none')


def check_groups(c, where, errors, warnings, city):
    """What goes together in a building's attacks (references/analysis.md): waves in the order to build them, each with its
    name, why it needs the one before it, and its tasks. A task is in the first wave it can be built in: wave 1 when it waits
    for nothing, else the one right after the last it waits for, unless every wave between is full. A task is named by its
    id, "taskId", with its title, and what it waits for by id or title: the two ways mean the same task here."""
    groups = c.get('groups')
    if not isinstance(groups, list) or not groups:
        errors.append(f'{where} (attack-groups) needs a non-empty "groups" list: {{ "name", "needs", "tasks" }} each')
        return
    if len(groups) > 20:
        errors.append(f'{where} (attack-groups): at most 20 waves')
    sure = city is not None and city.found and city.project is not None
    known = {i for i, (_, state) in city.ids.items() if state == 'open'} | {key(t) for t, rows in city.titles.items() if any(st == 'open' for _, st in rows)} if sure else None

    rows = [t for g in groups if isinstance(g, dict) and isinstance(g.get('tasks'), list) for t in g['tasks'] if isinstance(t, dict)]
    alias = {key(t['taskId']): key(t['task']) for t in rows if isinstance(t.get('taskId'), str) and isinstance(t.get('task'), str) and t['task'].strip()}

    def one(ident, title):
        """A task's own key, the same however it is named: its id when the city has it, else its title, which a row that
        gives both ties to its id."""
        got = city.find(ident, title) if sure else None
        if got and got[0]:
            return got[0]
        k = key(title) if isinstance(title, str) and title.strip() else key(ident)
        return alias.get(k, k)

    def agent(x, w):
        model, effort = x.get('model'), x.get('effort')
        if model is not None and not (isinstance(model, str) and re.match(r'^[A-Za-z0-9][A-Za-z0-9._:-]{0,79}$', model)):
            errors.append(f'{w}: "model" is an id from the message\'s list, such as claude-opus-5-6')
        if effort is not None and (model is None or effort not in ('low', 'medium', 'high', 'xhigh', 'max')):
            errors.append(f'{w}: "effort" is low, medium, high, xhigh or max, and goes with a "model"')

    def worth(x, w, what):
        """Whether a second Claude looks at it, and why: what the user reads on its magnifier."""
        if x is None:
            return
        if not isinstance(x, dict) or not isinstance(x.get('on'), bool):
            errors.append(f'{w}: "{what}" is {{ "on": true or false, "why" }}')
        elif not isinstance(x.get('why'), str) or not x['why'].strip():
            errors.append(f'{w}: "{what}" needs "why", in a few plain words')
        elif FILES.search(x['why']):
            warnings.append(f'{w}: the "why" of "{what}" names a file; say it as someone using the project would')

    named = lambda t: isinstance(t, dict) and (isinstance(t.get('task'), str) and t['task'].strip() or isinstance(t.get('taskId'), str) and t['taskId'].strip())
    placed = {one(t.get('taskId'), t.get('task')) for g in groups if isinstance(g, dict) and isinstance(g.get('tasks'), list) for t in g['tasks'] if named(t)}
    before, seen, sizes = {}, {}, []           # before: each task placed so far, by its wave's place
    for i, g in enumerate(groups):
        w = f'{where} (wave {i + 1})'
        sizes.append(len(g['tasks']) if isinstance(g, dict) and isinstance(g.get('tasks'), list) else 0)
        if not isinstance(g, dict) or not isinstance(g.get('name'), str) or not g['name'].strip():
            errors.append(f'{w} needs a "name": what the wave gives, in a few plain words')
            continue
        needs = g.get('needs')
        if i and not (isinstance(needs, str) and needs.strip()):
            errors.append(f'{w} needs "needs": why it comes after the wave before it, in one plain sentence')
        elif not i and needs:
            errors.append(f'{w} comes first, so it has no "needs"')
        elif needs and (FILES.search(needs) or re.search(r'\bwaves? \d', needs, re.I)):
            warnings.append(f'{w}: "needs" names a file or a wave\'s number; say it as someone using the project would, the city adds the number')
        tasks = g.get('tasks')
        if not isinstance(tasks, list) or not tasks:
            errors.append(f'{w} has no tasks')
            continue
        if len(tasks) > 20:
            errors.append(f'{w}: a wave starts at most 20 tasks at once; the rest go in the next one')
        here = set()
        for j, t in enumerate(tasks):
            tw = f'{w}, task {j + 1}'
            if not named(t):
                errors.append(f'{tw} needs "taskId": its id, as the message gives it, with its title in "task"')
                continue
            k, name = one(t.get('taskId'), t.get('task')), str(t.get('task') or t.get('taskId')).strip()
            if k in seen:
                errors.append(f'{tw}: "{name}" is in {seen[k]} already; a task goes in one wave')
            seen[k] = w
            here.add(k)
            if known is not None and k not in known:
                errors.append(f'{tw}: "{name}" is not an open task of this project in the city\'s summary, so the city would leave it out')
            elif sure and not t.get('taskId') and city.find(t.get('taskId'), t.get('task'))[0]:
                t['taskId'] = city.find(t.get('taskId'), t.get('task'))[0]
            after = t.get('after') or []
            after = [one(a, a) for a in (after if isinstance(after, list) else [after])]
            for a, said in zip(after, t.get('after') if isinstance(t.get('after'), list) else [t.get('after')]):
                if a not in before and (a in placed or known is None or a not in known):
                    errors.append(f'{tw} waits for "{said}", which is not in an earlier wave' + ('' if a in placed else ' nor an open task you were not given'))
            first = max([before[a] + 1 for a in after if a in before], default=0)      # the first wave it can be built in
            room = next((n for n in range(first, i) if sizes[n] < 20), None)
            if room is not None and all(a in before or a not in placed for a in after):
                errors.append(f'{tw}: "{name}" ' + ('waits for nothing in an earlier wave' if not first else f'waits for nothing after wave {first}') + f', so it goes in wave {room + 1}')
            if after and not (isinstance(t.get('why'), str) and t['why'].strip()):
                errors.append(f'{tw} waits, so it needs "why", in a few plain words')
            if FILES.search(str(t.get('why') or '')):
                warnings.append(f'{tw}: "why" names a file; say it as someone using the project would')
            agent(t, tw)
            worth(t.get('review'), tw, 'review')
        before.update((k, i) for k in here)
    worth(c.get('final'), f'{where} (everything together)', 'final')
    if 'merge' in c:
        if not isinstance(c['merge'], dict):
            errors.append(f'{where} (attack-groups): "merge" is {{ "model", "effort" }}')
        else:
            agent(c['merge'], f'{where} (the merges)')


def check_commit(c, where, errors, warnings):
    """A commit message for the user's Commit and push button: one commit or several, each its Summary, its
    Description of bullets and its files (references/commit.md)."""
    commits = c.get('commits')
    if not isinstance(commits, list) or not commits:
        errors.append(f'{where} (commit) needs a non-empty "commits" list: {{ "summary", "description", "files" }} each')
        return
    if len(commits) > 10:
        errors.append(f'{where} (commit): at most 10 commits')
    for j, m in enumerate(commits):
        w = f'{where} (commit {j + 1})'
        if not isinstance(m, dict):
            errors.append(f'{w} is not an object')
            continue
        summary, desc, files = m.get('summary'), m.get('description'), m.get('files')
        if not isinstance(summary, str) or not summary.strip() or '\n' in summary.strip():
            errors.append(f'{w} needs "summary": one line saying what the work changed')
        elif len(summary) > 200:
            errors.append(f'{w}: "summary" runs over 200 characters; one short line')
        if not isinstance(desc, str) or not desc.strip():
            errors.append(f'{w} needs "description": bullet points, one per addition or change')
        elif any(x.strip() and not x.lstrip().startswith('- ') for x in desc.splitlines()):
            errors.append(f'{w}: "description" is bullet points, each line starting with "- "')
        elif re.search(r'\b\d+\s+(tests?|checks?|passes)\b', desc, re.I):
            warnings.append(f'{w}: the description counts tests or checks; it says what changed, as anyone would write it in a repo\'s history')
        if not isinstance(files, list) or not files or not all(isinstance(x, str) and x.strip() for x in files):
            errors.append(f'{w} needs "files": the files this commit holds, as git names them')
        for text in (summary, desc):
            if isinstance(text, str) and CLAUDE_CREDIT.search(text):
                errors.append(f'{w} credits Claude: a commit never carries a Co-Authored-By or a Generated with line')
                break


def check_committed(c, where, errors):
    """What Claude committed when the button asked: each commit's full id and Summary, the branch, and whether it pushed."""
    commits = c.get('commits')
    if not isinstance(commits, list) or not commits:
        errors.append(f'{where} (committed) needs a non-empty "commits" list: {{ "id", "summary" }} each')
    else:
        for j, m in enumerate(commits):
            if not isinstance(m, dict) or not isinstance(m.get('id'), str) or not re.match(r'^[0-9a-f]{40}$', m['id'].strip(), re.I):
                errors.append(f'{where} (committed {j + 1}) needs "id": the full id of the commit, from git rev-parse HEAD')
            if not isinstance(m, dict) or not isinstance(m.get('summary'), str) or not m['summary'].strip():
                errors.append(f'{where} (committed {j + 1}) needs "summary": the Summary of the commit')
    if not isinstance(c.get('branch'), str) or not c['branch'].strip():
        errors.append(f'{where} (committed) needs "branch": the branch it committed on')
    if not isinstance(c.get('pushed'), bool):
        errors.append(f'{where} (committed) needs "pushed": true once git push went through, false when it did not')
    elif c['pushed'] is False and (not isinstance(c.get('why'), str) or not c['why'].strip()):
        errors.append(f'{where} (committed) is not pushed, so it needs "why"')


def leader_names():
    """The leaders' names, from the city's summary; None when it cannot be read."""
    inbox = inbox_folder()
    try:
        d = json.load(open(inbox.parent / 'city' / 'summary.json', encoding='utf-8'))
        return {l['name'].strip().lower() for l in d['leaders']}
    except Exception:
        return None


def project_tasks(name):
    """A project's tasks and milestones, from the city's summary: (every task's title, the milestones' names, the titles
    in its archive), or None when it cannot be read or has no such project. The archive is in a file of its own beside
    it, city/archive.json; a city from before it has none, and the summary's tasks are all there is to go by."""
    def part(file):
        d = json.load(open(inbox_folder().parent / 'city' / file, encoding='utf-8'))
        return next(p for p in d['projects'] if p['name'].strip().lower() == name.strip().lower()).get('milestones') or []
    try:
        ms = part('summary.json')
        has = [t['task'] for m in ms for k in ('open', 'waiting') for t in m.get(k) or []] + [t for m in ms for t in m.get('done') or []], [m['name'] for m in ms if m['name'] != 'No milestone']
    except Exception:
        return None
    try:
        return *has, [t['task'] for m in part('archive.json') for t in m.get('done') or []]
    except Exception:                       # no archive file, or nothing of this project in it
        return *has, []


SMALL = set("a an the to of for in on at it its i my me when from and or with is be one all by as that this so let make give add new not every each up off out into which".split())


def title_words(title):
    """What a title is about: its words without the small ones and without their endings."""
    return {re.sub(r'(ing|ed|es|s)$', '', w) for w in re.findall(r'\w+', title.lower().replace("'s", '').replace('\u2019s', '')) if w not in SMALL and len(w) > 1}


def task_like(title, tasks):
    """The task a title says again in other words, or None: the same title, or 3 words or more in common that are three
    quarters of the shorter one's. Measured on the first 5 meetings: it finds the 4 they repeated, and nothing else."""
    a = title_words(title)
    for t in tasks:
        b = title_words(t)
        both = len(a & b)
        if title.strip().lower() == t.strip().lower() or (both >= 3 and both >= 0.75 * min(len(a), len(b))):
            return t
    return None


CAFE = {'meeting': 20, 'who': 6, 'came': 4, 'lines': 16, 'exchange': (2, 4), 'text': 280, 'talks': 700}


def check_cafe(data, errors, warnings):
    """What the leaders say at the Nullovation Cafe (references/cafe.md): exchanges of 2 to 4 lines, 16 lines at most,
    each line by a leader of the city, by name."""
    if data.get('app') != 'nullovation-city' or data.get('version') != 1:
        errors.append('the top level needs "app": "nullovation-city", "kind": "cafe-talk", "version": 1')
    ex = data.get('exchanges')
    if not isinstance(ex, list) or not ex:
        errors.append('a cafe talk needs a non-empty "exchanges" list')
        ex = []
    known, n, who = leader_names(), 0, set()
    for i, e in enumerate(ex):
        lines = e.get('lines') if isinstance(e, dict) else None
        if not isinstance(lines, list) or not lines:
            errors.append(f'exchange {i + 1} needs a non-empty "lines" list')
            continue
        lo, hi = CAFE['exchange']
        if not lo <= len(lines) <= hi:
            errors.append(f'exchange {i + 1} has {len(lines)} lines: an exchange is {lo} to {hi}')
        for j, l in enumerate(lines):
            lw = f'exchange {i + 1}, line {j + 1}'
            by, text = (l.get('by'), l.get('text')) if isinstance(l, dict) else (None, None)
            if not isinstance(by, str) or not by.strip():
                errors.append(f'{lw} needs "by", a leader\'s name')
            elif known is not None and by.strip().lower() not in known:
                errors.append(f'{lw} is by "{by}", who is not a leader in the city: use a name exactly as the cafe\'s context gives it')
            else:
                who.add(by.strip().lower())
            if not isinstance(text, str) or not text.strip():
                errors.append(f'{lw} needs "text"')
            elif len(text) > CAFE['text']:
                errors.append(f'{lw} is {len(text)} characters: {CAFE["text"]} at most, and shorter reads better over a head')
            n += 1
    if n > CAFE['lines']:
        errors.append(f'{n} lines in all: a talk is {CAFE["lines"]} at most')
    if ex and len(who) < 2 and not errors:
        warnings.append('only one leader talks: a talk is among leaders')
    return report(errors, warnings, f'A cafe talk: {len(ex)} exchanges, {n} lines, {len(who)} leaders.')


def check_meeting(data, errors, warnings):
    """A meeting the user called at the cafe (references/cafe.md, A meeting): 20 lines at most, each by a leader of the
    city, and what came of it."""
    if data.get('app') != 'nullovation-city' or data.get('version') != 1:
        errors.append('the top level needs "app": "nullovation-city", "kind": "cafe-meeting", "version": 1')
    for k in ('id', 'topic'):
        if not isinstance(data.get(k), str) or not data[k].strip():
            errors.append(f'it needs "{k}"' + (', exactly as the message gives it' if k == 'id' else ', what it is about'))
    lines = data.get('lines')
    if not isinstance(lines, list) or len(lines) < 2:
        errors.append('a meeting needs a "lines" list, two at least')
        lines = lines if isinstance(lines, list) else []
    known, who = leader_names(), set()
    for j, l in enumerate(lines):
        by, text = (l.get('by'), l.get('text')) if isinstance(l, dict) else (None, None)
        if not isinstance(by, str) or not by.strip():
            errors.append(f'line {j + 1} needs "by", a leader\'s name')
        elif known is not None and by.strip().lower() not in known:
            errors.append(f'line {j + 1} is by "{by}", who is not a leader in the city: use a name exactly as the cafe\'s context gives it')
        else:
            who.add(by.strip().lower())
        if not isinstance(text, str) or not text.strip():
            errors.append(f'line {j + 1} needs "text"')
        elif len(text) > CAFE['text']:
            errors.append(f'line {j + 1} is {len(text)} characters: {CAFE["text"]} at most, and shorter reads better over a head')
    if len(lines) > CAFE['meeting']:
        errors.append(f'{len(lines)} lines: a meeting is {CAFE["meeting"]} at most')
    if len(who) > CAFE['who']:
        errors.append(f'{len(who)} leaders talk: {CAFE["who"]} at most')
    for k in ('agree', 'not', 'next'):
        v = data.get(k)
        if not isinstance(v, list):
            errors.append(f'it needs "{k}", a list, empty when there is nothing')
            continue
        if k != 'next' and any(not isinstance(x, str) or not x.strip() for x in v):
            errors.append(f'"{k}" is a list of plain sentences')
        elif len(v) > CAFE['came']:
            errors.append(f'"{k}" has {len(v)}: {CAFE["came"]} at most')
    project = data.get('project', '')
    if not isinstance(project, str):
        errors.append('"project" is a project\'s name, or empty')
        project = ''
    has = project_tasks(project) if project.strip() else None
    for i, x in enumerate(data['next'] if isinstance(data.get('next'), list) else []):
        w = f'next {i + 1}'
        if not isinstance(x, dict) or any(not isinstance(x.get(f), str) or not x[f].strip() for f in ('text', 'description')):
            errors.append(f'{w} needs a "text", the task\'s title, and a "description", what it is and what it is for')
            continue
        ms = x.get('milestone', '')
        if not isinstance(ms, str):
            errors.append(f'{w}: "milestone" is a milestone\'s name, or empty')
        elif has and ms.strip() and ms.strip().lower() not in {m.strip().lower() for m in has[1]}:
            errors.append(f'{w}: "{ms}" is no milestone of {project}: use one exactly as the summary gives it, or leave it empty')
        like, past = (task_like(x['text'], has[0]), task_like(x['text'], has[2])) if has else (None, None)
        if like or past:
            errors.append(f'{w}, "{x["text"]}", reads like a task {project} ' + (f'already has, "{like}"' if like else f'finished, in its archive, "{past}"') + ': leave it out, or reword it if it truly is other work')
    return report(errors, warnings, f'A cafe meeting: {len(lines)} lines, {len(who)} leaders.')


def check_talks(data, errors, warnings):
    """How each leader talks, a few lines each, once the user approved them: into each leader's editor."""
    if data.get('app') != 'nullovation-city' or data.get('version') != 1:
        errors.append('the top level needs "app": "nullovation-city", "kind": "leader-talks", "version": 1')
    ls = data.get('leaders')
    if not isinstance(ls, list) or not ls:
        errors.append('it needs a non-empty "leaders" list')
        ls = []
    known = leader_names()
    for i, l in enumerate(ls):
        name, talks = (l.get('name'), l.get('talks')) if isinstance(l, dict) else (None, None)
        if not isinstance(name, str) or not name.strip():
            errors.append(f'leader {i + 1} needs "name"')
        elif known is not None and name.strip().lower() not in known:
            errors.append(f'"{name}" is not a leader in the city: use its name exactly as the summary gives it')
        if not isinstance(talks, str) or not talks.strip():
            errors.append(f'leader {i + 1} needs "talks", a few lines on how it talks')
        elif len(talks) > CAFE['talks']:
            errors.append(f'leader {i + 1}: "talks" is {len(talks)} characters, {CAFE["talks"]} at most')
    return report(errors, warnings, f'How {len(ls)} leaders talk. It applies at once, with Undo.')


def report(errors, warnings, summary):
    for e in errors:
        print('ERROR:', e)
    for w in warnings:
        print('WARNING:', w)
    if summary:
        print('SUMMARY:', summary)
    print('OK' if not errors else f'{len(errors)} errors to fix')
    return 1 if errors else 0


if __name__ == '__main__':
    args = sys.argv[1:]
    sending = '--send' in args
    args = [a for a in args if a != '--send']
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(args[0], sending))
