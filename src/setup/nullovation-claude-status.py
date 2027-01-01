"""Nullovation City: Claude Code at work.

Lets the city show a bubble over a building while Claude Code works in one of its folders, and when it needs you or
has finished. Claude Code runs this script from hooks in your user settings (~/.claude/settings.json), which apply in
the terminal, in VS Code and JetBrains, and in the Code tab of the Claude desktop app. Each hook writes one small
JSON file per session into a folder; the city reads that folder, once you connect it in Settings, Links.

    double-click it                                               ask which folder, then add the hooks
    python nullovation-claude-status.py --install --folder PATH   add the hooks, writing to that folder
    python nullovation-claude-status.py --install                 the same, keeping the folder already set
    python nullovation-claude-status.py --install --update        the same, only where the hooks are set up already
    python nullovation-claude-status.py --uninstall               take the hooks out again
    python nullovation-claude-status.py --status                  list what the folder holds now

Run with no arguments (a double-click, when .py files open with Python), it asks which folder Claude Code should
write to, starting at the one already set, then installs and waits for Enter before the window closes, so the result
stays on screen; --no-pause skips the wait. Running it again moves the hooks to the folder picked. --update is how a
newer setup runs by itself, once you allowed that in the city: it keeps the folder, leaves your clipboard alone, and does
nothing on a PC where the hooks were never set up.

--install copies this script to ~/.claude/hooks/nullovation-city-status.py and points the hooks there, so the file
you downloaded can be deleted afterwards. It keeps every other setting and hook as it is, saves the settings file as
it was to settings.json.nullovation-backup first, and can run again safely: it replaces its own hooks, never doubles
them. The folder is the one picked or named, else the one already set, else ~/Nullovation City/Claude; Chrome cannot
open folders inside AppData. It writes the folder down in ~/.claude/nullovation-city.json, where the nullovation-city
skill finds the city's summary (city/summary.json, which the city keeps) and its inbox (inbox/, where Claude drops
changes for the city). It leaves README-nullovation-city.txt in the folder, which is how the city knows the
folder it watches is the one the hooks write to.

The hooks never slow Claude down (they run in the background), never print anything Claude would read, and never
block or change anything Claude does: they only write the files. Nothing leaves this computer.

Each file is <session id>.json:
    state    working, waiting (a permission or a question for you), done (your turn), failed (an API error),
             background (a reply ended while a command, a subagent or a workflow it started still runs, so Claude
             comes back to it),
             idle (no longer working, such as after an interrupt) or ended (the session closed)
    until    while background, when the last of those runs out of time, in milliseconds
    asker    while waiting, the subagent that asks, by its id; empty when Claude itself asks
    cwd      the folder Claude Code runs in; the city matches it to a project's folder links
    project  the "Project:" line of a copy from the city, when the prompt was one
    task     the title of that copy (# Task:, # Note:, # Milestone:), kept for the whole session, read again from the
             transcript when the file is made again after it was cleared
    taskId   the id of that task, from the "Task id:" line of a task's copy (the city's 1.2): the city finds the task by
             it, whatever the task is called by then
    ask      the first line of the latest prompt
    reply    the start of Claude's last reply
    entry    where Claude Code was started, from CLAUDE_CODE_ENTRYPOINT (t3-code in T3 Code)
    thread   in T3 Code, the id of the T3 thread the session runs in, which T3 gives every agent it starts
    at, since, started   milliseconds since 1970: the last event, when this state began (working and background
             count as one stretch), when the session began
"""
import datetime, json, os, pathlib, re, shutil, sys, time

APP = 'nullovation-city'
SETUP = 2                                          # raise it when a PC has to run this setup again: the city then says the one there is old
NAME = 'nullovation-city-status.py'              # the installed copy's name, which marks the hooks as ours
STALE_DAYS = 3                                   # session files older than this are cleared at the next session start

# hook event -> [(matcher or None, state)]
HOOKS = {
    'SessionStart': [(None, 'start')],
    'UserPromptSubmit': [(None, 'working')],
    'PreToolUse': [('AskUserQuestion', 'waiting')],
    'PostToolUse': [(None, 'working')],
    'PermissionRequest': [(None, 'waiting')],
    'Notification': [('permission_prompt|elicitation_dialog', 'waiting'), ('idle_prompt', 'idle')],
    'Stop': [(None, 'done')],
    'StopFailure': [(None, 'failed')],
    'SessionEnd': [(None, 'ended')],
}
STATES = {'start', 'working', 'waiting', 'done', 'failed', 'idle', 'ended'}
MARK = 'README-nullovation-city.txt'             # left in the folder by the setup; the city looks for it


def home():
    return pathlib.Path(os.path.expanduser('~'))


def default_folder():
    return home() / 'Nullovation City' / 'Claude'


def settings_path():
    return home() / '.claude' / 'settings.json'


def installed_path():
    return home() / '.claude' / 'hooks' / NAME


def config_path():
    """Where the city's folder is written down for Claude: the nullovation-city skill reads it to find the city's
    summary and inbox from any folder Claude Code works in."""
    return home() / '.claude' / 'nullovation-city.json'


def current_folder():
    """The folder the installed hooks write to, or None when they are not installed."""
    try:
        hooks = load_settings(settings_path()).get('hooks') or {}
        for groups in hooks.values():
            for g in groups if isinstance(groups, list) else []:
                for h in (g.get('hooks') or []) if isinstance(g, dict) else []:
                    if ours(h) and len(h.get('args') or []) >= 4:
                        return pathlib.Path(h['args'][3])
    except Exception:
        pass
    return None


def ask_folder(start):
    """Asks which folder Claude Code should write to: a folder picker, or a typed path when there is no picker.
    Returns None when the question is cancelled."""
    print('Which folder should Claude Code write its session notes to?')
    print('Pick the folder Nullovation City watches (Settings, Links, Claude Code at work), or a new one.')
    if not os.environ.get('NULLOVATION_NO_GUI'):
        try:
            import tkinter
            from tkinter import filedialog
            root = tkinter.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            got = filedialog.askdirectory(parent=root, initialdir=str(start), mustexist=False,
                                          title='Nullovation City: the folder for Claude Code\'s session notes')
            root.destroy()
            return pathlib.Path(got) if got else None
        except Exception:
            pass                                   # no picker on this Python: ask in the window instead
    try:
        typed = input('Paste the folder\'s path, or press Enter for ' + str(start) + ': ').strip().strip('"')
    except (EOFError, KeyboardInterrupt):
        return None
    return pathlib.Path(typed) if typed else pathlib.Path(start)


def now_ms():
    return int(time.time() * 1000)


def one_line(text, n):
    for line in str(text or '').splitlines():
        line = ' '.join(line.split())
        if line:
            return line if len(line) <= n else line[:n - 3].rstrip() + '...'
    return ''


def read_copy(prompt):
    """The project, title and id of a copy from the city: '# Task: <title>', then 'Project: <name>' and, on a task's own
    copy, 'Task id: <id>' near the top. The id is '' on a note's or a milestone's copy, and on one from before 1.2."""
    lines = str(prompt or '').splitlines()[:12]
    task = project = ident = head_of = ''
    for line in lines:
        s = line.strip()
        for head in ('# Task:', '# Note:', '# Milestone:'):
            if not task and s.startswith(head):
                task, head_of = one_line(s[len(head):], 160), head
        if not project and s.startswith('Project:'):
            project = one_line(s[len('Project:'):], 160)
        if not ident and head_of == '# Task:' and s.startswith('Task id:') and re.match(r'^[A-Za-z0-9_-]{1,60}$', s[len('Task id:'):].strip()):
            ident = s[len('Task id:'):].strip()
    return project, task, ident


COPY_MARKS = ('# Task:', '# Note:', '# Milestone:')


def ask_line(prompt):
    """The prompt's first line, past a talk's head: a question sent from a building's leader card starts with its Project:
    and Leader: lines (Talk Without a Task, 1.0.15), which say who it speaks for, not what it asks. Past the line T3 puts
    over a message sent through its tools too."""
    lines = str(prompt or '').splitlines()
    i = 0
    while i < len(lines) and (not lines[i].strip() or re.match(r'\s*((Project|Leader):|\[T3 Code: )', lines[i])):
        i += 1
    return one_line('\n'.join(lines[i:]), 160) or one_line(prompt, 160)


def copy_in(transcript):
    """The project, title and id of the latest copy from the city among a session's prompts, read from its transcript, for
    a session whose file is new: after three quiet days a new session clears it, and the next prompt made it again
    with no task, so the city named that prompt in place of the task (0.1.97, found on Check T3, Round 1). Lines that
    name no copy are skipped unread, so a long transcript is read in a moment."""
    path = pathlib.Path(str(transcript or ''))
    if not transcript or not path.is_file():
        return '', '', ''
    project = task = ident = ''
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            if not any(m in line for m in COPY_MARKS):
                continue
            try:
                e = json.loads(line)
            except Exception:
                continue
            if not isinstance(e, dict) or e.get('type') != 'user' or e.get('isMeta') or e.get('isCompactSummary'):
                continue
            c = (e.get('message') or {}).get('content')
            if isinstance(c, list):                  # a prompt's text, never a tool's output
                c = next((b.get('text') for b in c if isinstance(b, dict) and b.get('type') == 'text'), None)
            if not isinstance(c, str) or re.match(r'\s*<[a-zA-Z][\w-]*[\s>]', c):
                continue
            p, t, i = read_copy(c)
            if t:                                    # the latest copy names the task, as each prompt's does
                project, task, ident = p, t, i
    return project, task, ident


# ---------- what a session left running in the background ----------
# A command Claude Code runs in the background (Bash or PowerShell with run_in_background, one it moved there itself,
# or a Monitor), a subagent in the background and a workflow all keep going after Claude's reply ends, so that reply's
# Stop does not mean the work is done: Claude comes back in a turn of its own once they report. Claude Code lists what
# is still out with the Stop event itself (background_tasks, each with its id and type); an older one does not, and
# the session's transcript says it. There each start is a tool result naming its task (backgroundTaskId, a Monitor's
# or a workflow's taskId, a subagent's agentId); each end is a <task-notification> naming it with a <status>, or
# Claude stopping it (TaskStop, KillShell before it). A Monitor's events carry no status, so they end nothing.
# What is still out has a deadline, so a session that died without a word never keeps a building busy: a command's is
# Claude Code's own limit for it, its timeout, 30 minutes when none is given, 2 hours at most; a subagent or a workflow
# has none, so it gets 2 hours, moved on by its own tools as it works.
BG_DEFAULT_MS = 30 * 60 * 1000
BG_MAX_MS = 2 * 3600 * 1000
BG_MARGIN_MS = 2 * 60 * 1000
BG_MARKS = ('backgroundTaskId', '"taskId"', 'run_in_background', '"Monitor"', 'task-notification', 'TaskStop', 'KillShell', 'async_launched')
# The types in background_tasks that bring Claude back once they are over. The rest are its own housekeeping (a memory
# save, a scan) or a teammate, which waits for work rather than doing one piece of it.
BG_TYPES = {'shell': BG_DEFAULT_MS, 'monitor': BG_DEFAULT_MS, 'MCP task': BG_DEFAULT_MS, 'subagent': BG_MAX_MS, 'workflow': BG_MAX_MS}


def stamp_ms(text):
    try:
        return int(datetime.datetime.fromisoformat(str(text).replace('Z', '+00:00')).timestamp() * 1000)
    except Exception:
        return 0


def notice_text(e):
    """The text of a task notification, wherever the transcript keeps it: a turn of its own, one queued while Claude
    was busy, or the queue's own record of it. Never a tool's output, which may quote one."""
    kind, s = e.get('type'), None
    if kind == 'queue-operation':
        s = e.get('content')
    elif kind == 'attachment':
        a = e.get('attachment')
        s = a.get('prompt') if isinstance(a, dict) and a.get('type') == 'queued_command' else None
    elif kind == 'user':
        c = (e.get('message') or {}).get('content')
        if isinstance(c, list):
            c = next((b.get('text') for b in c if isinstance(b, dict) and b.get('type') == 'text'), None)
        s = c
    return s if isinstance(s, str) and s.lstrip().startswith('<task-notification>') else ''


def still_running(transcript, now):
    """What this session left running in the background as its transcript tells it: each task's deadline, by its id."""
    path = pathlib.Path(str(transcript or ''))
    if not transcript or not path.is_file():
        return {}
    uses, deadline, ended = {}, {}, set()
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            if not any(m in line for m in BG_MARKS):   # most lines name none of it; skip them unread
                continue
            try:
                e = json.loads(line)
            except Exception:
                continue
            if not isinstance(e, dict) or e.get('isSidechain'):
                continue
            text = notice_text(e)
            if text:
                m = re.search(r'<task-id>\s*([\w-]+)\s*</task-id>', text)
                if m and '<status>' in text:
                    ended.add(m.group(1))
                continue
            c = (e.get('message') or {}).get('content')
            for b in c if isinstance(c, list) else []:
                if not isinstance(b, dict):
                    continue
                if b.get('type') == 'tool_use':
                    i = b.get('input') if isinstance(b.get('input'), dict) else {}
                    name = str(b.get('name') or '')
                    if name in ('TaskStop', 'KillShell'):
                        ended.update(v for k, v in i.items() if k in ('task_id', 'shell_id', 'id') and isinstance(v, str))
                    elif i.get('run_in_background') is True or name == 'Monitor':
                        uses[b.get('id')] = (name, i)
                elif b.get('type') == 'tool_result' and not b.get('is_error'):
                    r = e.get('toolUseResult')
                    if not isinstance(r, dict):
                        continue
                    name, i = uses.get(b.get('tool_use_id')) or ('', {})      # one Claude Code moved there itself was not asked to be
                    if r.get('status') == 'async_launched':                   # a subagent, or a workflow
                        task, wait = r.get('taskId') or r.get('agentId'), BG_MAX_MS
                    else:
                        task = r.get('backgroundTaskId') or (r.get('taskId') if name == 'Monitor' else None)
                        wait = BG_MAX_MS if r.get('persistent') else r.get('timeoutMs') if name == 'Monitor' else i.get('timeout')
                    if not isinstance(task, str) or not task:
                        continue
                    if not isinstance(wait, (int, float)) or isinstance(wait, bool) or wait <= 0:
                        wait = BG_DEFAULT_MS
                    deadline[task] = (stamp_ms(e.get('timestamp')) or now) + min(wait, BG_MAX_MS) + BG_MARGIN_MS
    return {t: d for t, d in deadline.items() if t not in ended}


def left_running(event, now):
    """The deadlines, soonest first, of what a reply that just ended left running. Claude Code's own list, when the
    event carries one, says what is out; the transcript says until when, and all of it for an older Claude Code."""
    known, listed = still_running(event.get('transcript_path'), now), event.get('background_tasks')
    if isinstance(listed, list):
        out = []
        for t in listed:
            limit = BG_TYPES.get(t.get('type')) if isinstance(t, dict) else None
            if limit == BG_MAX_MS:
                out.append(now + limit + BG_MARGIN_MS)
            elif limit:
                out.append(known.get(t.get('id')) or now + limit + BG_MARGIN_MS)
    else:
        out = list(known.values())
    return sorted(d for d in out if d > now)


# ---------- the hook: one event in, one file out ----------

def log_error(folder, message):
    try:
        path = pathlib.Path(folder) / 'hook-errors.log'
        if path.exists() and path.stat().st_size > 64 * 1024:
            path.unlink()
        with open(path, 'a', encoding='utf-8') as f:
            f.write(time.strftime('%Y-%m-%d %H:%M:%S') + ' ' + message + '\n')
    except Exception:
        pass


def write_atomic(path, data):
    tmp = path.with_name(path.name + '.' + str(os.getpid()) + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    for attempt in range(8):                       # Windows refuses the swap while a reader holds the file; try again
        try:
            os.replace(str(tmp), str(path))
            return
        except PermissionError:
            time.sleep(0.05 * (attempt + 1))
    try:
        tmp.unlink()
    except Exception:
        pass
    raise PermissionError('could not replace ' + path.name)


def prune(folder):
    cutoff = time.time() - STALE_DAYS * 86400
    for f in pathlib.Path(folder).iterdir():
        try:
            if f.suffix == '.json' and f.stat().st_mtime < cutoff:
                f.unlink()
            elif f.name.endswith('.tmp') and f.stat().st_mtime < time.time() - 3600:
                f.unlink()
        except Exception:
            pass


THOUGHT_MAX = 240                                  # characters of a thought the city shows (0.1.92)
THOUGHT_TAIL = 512 * 1024                          # how far back from the transcript's end a thought is looked for


# The end of a thought, where it has got to: its last sentences, up to THOUGHT_MAX characters.
def gist(text):
    t = ' '.join(str(text).split())
    if len(t) <= THOUGHT_MAX:
        return t
    tail = t[-THOUGHT_MAX:]
    m = re.search(r'(?<=[.!?])\s+', tail)
    return chr(0x2026) + (tail[m.end():] if m and m.end() < len(tail) - 40 else tail.lstrip())


# Claude's latest thought in this session (0.1.92, City as My Terminal, Round 1, T1): the text of the newest thinking
# block in the transcript's tail, a subagent's left out; '' when there is none, or it carries no text.
def latest_thought(path):
    if not path:
        return ''
    p = pathlib.Path(path)
    size = p.stat().st_size
    with open(p, 'rb') as f:
        f.seek(max(0, size - THOUGHT_TAIL))
        lines = f.read().decode('utf-8', 'replace').splitlines()
    if size > THOUGHT_TAIL:
        lines = lines[1:]                          # the first may be cut in half
    for line in reversed(lines):
        if '"thinking"' not in line:
            continue                               # most lines say nothing of it: skipped unread
        try:
            d = json.loads(line)
        except Exception:
            continue
        if not isinstance(d, dict) or d.get('type') != 'assistant' or d.get('isSidechain'):
            continue
        content = d['message'].get('content') if isinstance(d.get('message'), dict) else None
        for c in reversed(content if isinstance(content, list) else []):
            if isinstance(c, dict) and c.get('type') == 'thinking' and str(c.get('thinking') or '').strip():
                return gist(c['thinking'])
    return ''


def hook(state, folder):
    at = now_ms()
    folder = pathlib.Path(folder)
    try:
        raw = sys.stdin.buffer.read().decode('utf-8', 'replace')
        event = json.loads(raw) if raw.strip() else {}
        session = str(event.get('session_id') or '').strip()
        if not session or any(c in session for c in '/\\:*?"<>|') or state not in STATES:
            log_error(folder, 'skipped an event without a usable session id: ' + one_line(raw, 200))
            return
        folder.mkdir(parents=True, exist_ok=True)
        if state == 'start':
            prune(folder)
        running = []
        if state == 'done':                        # read before the file, so a later event is seen as later
            try:
                running = left_running(event, at)
            except Exception as e:
                log_error(folder, 'reading the transcript: ' + type(e).__name__ + ': ' + str(e))
            if running:
                state = 'background'               # the reply ended, but Claude is coming back to it
        path = folder / (session + '.json')
        old = {}
        if path.exists():
            try:
                old = json.loads(path.read_text(encoding='utf-8'))
            except Exception:
                old = {}
        if isinstance(old.get('at'), (int, float)) and old['at'] > at:
            return                                 # a later event already landed; the hooks run in the background
        was = old.get('state')
        # A subagent's tools run the session's hooks too, under its own agent_id. They say it is at work, not that
        # Claude's turn goes on: until 1.0.19 one still at work after the reply ended, or while Claude waited for you,
        # turned a finish or a question back into work.
        agent, asker = str(event.get('agent_id') or ''), old.get('asker') if was == 'waiting' else None
        if agent:
            if state not in ('working', 'waiting') or was in ('done', 'failed', 'ended') and state == 'working':
                return
            if was == 'waiting' and asker is not None and asker != agent:
                return                             # Claude's own question, or another subagent's, stands until answered
            if state == 'working' and was in ('background', 'idle'):
                state = 'background'               # the reply is over; the subagent is not
        if state == 'start':
            state = was if was in ('working', 'waiting', 'background') else 'idle'
        elif state == 'idle' and was not in ('working', 'waiting'):
            state = was or 'idle'                  # idle only ends a stretch of work that never reported its end
        data = dict(old)
        data.update({'v': 1, 'setup': SETUP, 'app': APP, 'kind': 'claude-session', 'session': session, 'state': state,
                     'event': str(event.get('hook_event_name') or ''), 'at': at})
        data.setdefault('started', at)
        if (state != was and not {state, was} <= {'working', 'background'}) or 'since' not in data:
            data['since'] = at                     # working and background are one stretch of work
        if state == 'background' and running:
            data['until'] = running[-1]
        elif state == 'background' and agent:      # it is at work: its deadline moves on
            data['until'] = max(old.get('until') or 0, at + BG_DEFAULT_MS + BG_MARGIN_MS)
        elif state != 'background':
            data.pop('until', None)
        name = str(event.get('hook_event_name') or '')
        if state == 'working' and name == 'PostToolUse':      # Claude's latest thought, as it goes (0.1.92)
            try:
                thought = latest_thought(event.get('transcript_path'))
            except Exception as e:
                thought = ''
                log_error(folder, 'reading a thought: ' + type(e).__name__ + ': ' + str(e))
            if thought:
                data['thought'], data['thoughtAt'] = thought, at
        if state not in ('working', 'background') or name == 'UserPromptSubmit':
            data.pop('thought', None)              # a new turn, or the work over: its thoughts go with it
            data.pop('thoughtAt', None)
        if state == 'waiting':                     # what it waits for (0.1.91): an approval, a question or a form
            name, kind = str(event.get('hook_event_name') or ''), str(event.get('notification_type') or '')
            data['wait'] = ('question' if name == 'PreToolUse' else 'form' if kind == 'elicitation_dialog'
                            else 'approval' if name == 'PermissionRequest' or kind == 'permission_prompt' else data.get('wait') or 'approval')
            # who asked: a subagent, '' for Claude itself, None when only a notification says so, which names no one
            data['asker'] = asker if name == 'Notification' else agent
        else:
            data.pop('wait', None)
            data.pop('asker', None)
        if event.get('cwd') and not (agent and old.get('cwd')):      # a subagent may work in a copy of the folder
            data['cwd'] = str(event['cwd'])
        entry = os.environ.get('CLAUDE_CODE_ENTRYPOINT')
        if entry:
            data['entry'] = entry
        thread = os.environ.get('T3CODE_THREAD_ID') or ''
        if re.match(r'^[A-Za-z0-9._:-]{1,80}$', thread):
            data['thread'] = thread                # the T3 thread it runs in (0.2.10): T3 starts every agent with its thread's id
        prompt = event.get('prompt') if name == 'UserPromptSubmit' and not agent else None
        if prompt and re.match(r'\s*<[a-zA-Z][\w-]*[\s>]', prompt):
            prompt = None                          # a turn Claude Code starts by itself, such as a background task's notice
        if prompt:
            project, task, ident = read_copy(prompt)
            if project:
                data['project'] = project
            if task:
                data['task'] = task
                data.pop('taskId', None)           # the id is the copy's own: never an earlier copy's on a later one
                if ident:
                    data['taskId'] = ident
            data['ask'] = ask_line(prompt)
            data.pop('reply', None)
        if not old and not data.get('task'):      # a new file: the session's copy, if it began on one, is in its transcript
            try:
                project, task, ident = copy_in(event.get('transcript_path'))
            except Exception as e:
                project = task = ident = ''
                log_error(folder, 'reading the copy: ' + type(e).__name__ + ': ' + str(e))
            if task:
                data['task'] = task
                if ident:
                    data['taskId'] = ident
                if project and not data.get('project'):
                    data['project'] = project
        if state in ('done', 'background') and event.get('last_assistant_message'):
            data['reply'] = one_line(event['last_assistant_message'], 240)
        write_atomic(path, data)
    except Exception as e:                         # never stop Claude Code over the city: note it and go on
        log_error(folder, state + ': ' + type(e).__name__ + ': ' + str(e))


# ---------- install and uninstall ----------

def ours(handler):
    if not isinstance(handler, dict):
        return False
    parts = [str(handler.get('command') or '')] + [str(a) for a in (handler.get('args') or [])]
    return any(p.replace('\\', '/').endswith('/' + NAME) or p == NAME for p in parts)


def strip_ours(hooks):
    """The hooks without ours, dropping groups and events that end up empty."""
    out = {}
    for event, groups in hooks.items():
        if not isinstance(groups, list):
            out[event] = groups
            continue
        kept = []
        for g in groups:
            if isinstance(g, dict) and isinstance(g.get('hooks'), list):
                hs = [h for h in g['hooks'] if not ours(h)]
                if hs:
                    kept.append(dict(g, hooks=hs))
                elif not g['hooks']:
                    kept.append(g)
            else:
                kept.append(g)
        if kept:
            out[event] = kept
    return out


def load_settings(path):
    if not path.exists():
        return {}
    text = path.read_text(encoding='utf-8-sig')
    if not text.strip():
        return {}
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError('it does not hold a JSON object')
    return data


def save_settings(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.nullovation-tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(str(tmp), str(path))


def handler(state, script, folder):
    return {'type': 'command', 'command': sys.executable, 'args': [str(script), 'hook', state, str(folder)],
            'async': True, 'timeout': 10}


def install(folder, quiet=False):
    folder = pathlib.Path(folder).expanduser().resolve()
    path = settings_path()
    try:
        settings = load_settings(path)
    except Exception as e:
        print('Your Claude Code settings file could not be read, so nothing changed:')
        print('  ' + str(path))
        print('  ' + type(e).__name__ + ': ' + str(e))
        print('Fix the file (it must be valid JSON), then run this again.')
        return 1
    if path.exists():
        shutil.copy2(str(path), str(path.with_name(path.name + '.nullovation-backup')))
    script = installed_path()
    script.parent.mkdir(parents=True, exist_ok=True)
    if pathlib.Path(__file__).resolve() != script.resolve():
        shutil.copyfile(__file__, str(script))
    folder.mkdir(parents=True, exist_ok=True)
    try:
        (folder / MARK).write_text(
            'Claude Code writes here for Nullovation City: one small file per session, from the hooks the setup\n'
            'added to ' + str(path) + '.\n\n'
            'In Nullovation City, Settings, Links, Claude Code at work watches this folder.\n'
            'To write somewhere else, double-click the setup again and pick another folder.\n'
            'To take the hooks out: python "' + str(script) + '" --uninstall\n', encoding='utf-8')
    except Exception:
        pass
    try:
        save_settings(config_path(), {'app': APP, 'kind': 'claude-folder', 'folder': str(folder),
                                      'summary': str(folder / 'city' / 'summary.json'), 'inbox': str(folder / 'inbox')})
    except Exception:
        pass
    try:                                           # so the city knows at once, before a session's next word
        write_atomic(folder / 'claude-setup.json', {'app': APP, 'kind': 'claude-setup', 'setup': SETUP, 'at': now_ms()})
    except Exception:
        pass
    hooks = settings.get('hooks') if isinstance(settings.get('hooks'), dict) else {}
    hooks = strip_ours(hooks)
    for event, pairs in HOOKS.items():
        groups = hooks.setdefault(event, [])
        for matcher, state in pairs:
            g = {'hooks': [handler(state, script, folder)]}
            if matcher:
                g = {'matcher': matcher, **g}
            groups.append(g)
    settings['hooks'] = hooks
    save_settings(path, settings)
    print('Claude Code at work is set up.')
    print('  Hooks added to ' + str(path) + ' (the old file is beside it as settings.json.nullovation-backup).')
    print('  The hooks run ' + str(script))
    print('  Sessions are written to this folder:')
    print('    ' + str(folder))
    print('In Nullovation City, Settings, Links, Claude Code at work must watch that same folder.')
    if os.name == 'nt' and not quiet:             # never by itself: the clipboard is yours
        try:
            import subprocess
            subprocess.run(['clip'], input=str(folder).encode('utf-16-le'), check=True)
            print('The folder\'s path is on your clipboard: paste it into the picker\'s address bar.')
        except Exception:
            pass
    print('Claude Code picks the hooks up by itself; sessions already open may need a restart.')
    return 0


def uninstall():
    path = settings_path()
    try:
        settings = load_settings(path)
    except Exception as e:
        print('Your Claude Code settings file could not be read, so nothing changed: ' + type(e).__name__ + ': ' + str(e))
        return 1
    hooks = settings.get('hooks')
    if isinstance(hooks, dict):
        hooks = strip_ours(hooks)
        if hooks:
            settings['hooks'] = hooks
        else:
            settings.pop('hooks', None)
        save_settings(path, settings)
    script = installed_path()
    if script.exists() and pathlib.Path(__file__).resolve() != script.resolve():
        script.unlink()
    if config_path().exists():
        config_path().unlink()
    print('Took the Nullovation City hooks out of ' + str(path) + '. Every other setting is as it was.')
    print('The folder of session files stays; delete it if you like.')
    return 0


def status(folder):
    folder = pathlib.Path(folder).expanduser()
    files = sorted(folder.glob('*.json')) if folder.is_dir() else []
    if not files:
        print('No sessions in ' + str(folder) + ' yet.')
        return 0
    for f in files:
        try:
            d = json.loads(f.read_text(encoding='utf-8'))
        except Exception:
            continue
        ago = max(0, (now_ms() - int(d.get('at') or 0)) // 60000)
        print('%-8s %4d min ago  %s  %s' % (d.get('state'), ago, d.get('cwd', ''), d.get('task') or d.get('ask') or ''))
    return 0


def main(argv):
    if argv[:1] == ['hook']:                       # from Claude Code: hook <state> <folder>
        if len(argv) >= 3:
            hook(argv[1], argv[2])
        return 0                                   # a hook always succeeds, whatever happened
    folder = current_folder() or default_folder()   # running again keeps the folder already set
    if '--folder' in argv:
        i = argv.index('--folder')
        if i + 1 >= len(argv):
            print('--folder needs a path.')
            return 2
        folder = pathlib.Path(argv[i + 1])
    if '--help' in argv or '-h' in argv:
        print('\n\n'.join(part for part in __doc__.strip().split('\n\n') if 'nullovation-claude-status.py' in part))
        return 0
    if '--uninstall' in argv:
        code = uninstall()
    elif '--status' in argv:
        code = status(folder)
    elif '--update' in argv and current_folder() is None:
        print('Claude Code at work is not set up on this PC, so there is nothing to update.')
        code = 1
    else:                                          # --install, or nothing at all, as from a double-click
        asking = '--ask' in argv or (not argv and sys.stdin is not None and sys.stdin.isatty())
        picked = ask_folder(folder) if asking else folder
        if picked is None:
            print('Nothing changed.')
            code = 0
        else:
            code = install(picked, quiet='--update' in argv)
    if '--no-pause' not in argv and sys.stdin is not None and sys.stdin.isatty():
        try:
            input('\nPress Enter to close.')
        except (EOFError, KeyboardInterrupt):
            pass
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
