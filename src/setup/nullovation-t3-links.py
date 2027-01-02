"""Nullovation City: tasks sent to T3 Code.

Lets the city's T3 tile, in Open in Claude's panel, start a T3 Code thread in a building's folder with the task already
sent, so the agent is at work at once (T3 Connection, Round 1, A1 and A1a). A web page cannot run a program on this
PC, so this teaches Windows one new kind of link, nullovation-t3:, and the small helper it runs. Run it once on this
PC: a double-click, when .py files open with Python. No admin rights needed; it only touches your own user account.

    double-click it                                         add the link type, then wait for Enter
    python nullovation-t3-links.py --install                the same; --no-pause skips the wait
    python nullovation-t3-links.py --uninstall              take the link type out again
    python nullovation-t3-links.py --status                 say what is set up on this PC

How a send works: the city writes the send into the Claude folder, as t3/send-<id>.json (the building's folder, the
task's copy, its title, the agent, the model and its effort), then follows a link that names only that file:
nullovation-t3:send/<id>. Windows runs this helper with the link; the helper takes the file, runs T3's own command,

    t3 thread start "<building's folder>" - --title "<task>" --provider <agent> --model <model> --option effort=<effort> --json

with the task's copy on its input, and writes what T3 said back beside it, as t3/<id>.done.json: the new thread's id,
or why it could not start. The city reads that and says it was sent, with Open, which shows the thread in T3.
A building's folder that no T3 project holds yet is added to T3 as a project first (t3 project add).

Since Nullovation City 0.1.90 a task keeps the threads its sends started, and a send that names one of them goes on in
it rather than starting another:

    t3 thread send <thread> - --json

with the copy on its input: an idle thread starts on it at once, and a busy one gets it as its next turn.

Since 0.2.11 a send that names a model names its effort too: low, medium, high, xhigh or max, passed as
--option effort=<effort>, and with T3's Ultracode switch on, --option ultracode=true. T3's default names no model, so T3
keeps the effort its settings give.

Since 0.1.93 it also watches T3 (T3 Connection Research, Round 2, W2): a small program that starts when you sign in,
reads Claude's T3 threads every few seconds while T3 is open, through T3's own agent tools, and writes what it sees
into the Claude folder as t3/watch.json, which the city reads: each thread's state, its latest message, and what it
asks while it waits. It rests while T3 is closed. Its key is a read-only token it asks T3 for, kept in
%LOCALAPPDATA%\\Nullovation City, never in the Claude folder.

    python nullovation-t3-links.py watch                    run the watcher (the setup starts it, and Windows at sign-in)
    python nullovation-t3-links.py watch --once             one look, then stop

Since 0.1.98 the watcher also settles a task's T3 threads when the task is ticked off in the city, and makes them
active again when it is reopened. The city writes what it asks as t3/organize-<id>.json in the Claude folder; the
watcher takes it, and settles a thread once Claude's turn there has ended, since T3 settles no thread that runs, waits
on you or has a message queued. Your threads run in full access, and T3 lets only an agent signed in at full access
change them, so for each batch the watcher signs one in through T3's own sign-in for agents, approved with a short
session from t3 auth session issue, and revokes both keys at once: none that can write is ever kept.

Since 1.0.0 it runs an attack (docs/attack-plan.md): many tasks of one building at once, each in a T3 thread in its
own copy of the building's folder on its own branch (t3 thread start ... --worktree <base> --branch <branch>). The city
writes the attack as t3/attack-<id>.json and follows nullovation-t3:attack/<id>; the helper starts every task's thread
and hands the attack to the watcher, which keeps it in %LOCALAPPDATA%\\Nullovation City\\t3-attacks.json. As each task
is done, Claude says so in a small result file, and the watcher puts it in line; it sends one merge at a time into the
attack's merge thread, in the building's folder itself, and the next only once Claude says the last one is merged and
git shows its commit on the branch. Once every task is merged, it asks Claude to finish: the full tests, then the push.
The watcher also tells the city, for the Attack panel, whether a building's folder can be attacked: git, a commit, a
branch, and no merge half way. Files not committed there do not hold it: how many there are is said, they stay as they
are, and each task's copy is made from the last commit.

Since 1.0.13 it also tells the city which Claude models T3 offers (its orchestrator_capabilities list, read each
minute), and T3's default model: the PC's, from T3's settings, and each project's own. So the city's T3 agent list
follows T3, and a new model needs no new city.

Since 1.0.18 it also tells the city how much of Claude is used (Claude Usage, Round 1): the session of 5 hours and the
week, as Claude says them with each of its replies, which T3 writes into its own log on this PC; how full each week
got, and the sessions that ran out; and each folder's part of the week, worked out from the transcripts Claude Code
keeps (~/.claude/projects), each message counted once by what it cost at the model's price. It only reads: nothing asks
Claude, so it costs no usage. The history it needs is kept in %LOCALAPPDATA%\\Nullovation City\\t3-usage.json.

Since 1.0.20 an attack moves along from inside the city (Moving an Attack Along, Round 1): a task that stopped says why,
in T3's own words, or when your usage is back; a merge stuck on changes left in the building's folder goes again by
itself once the folder is clean; and Carry on and Merge it now in the Attack panel are asks the city writes as
t3/go-<id>.json, naming only the attack and the task: the watcher takes each once and sends its own words.

Since 1.0.21 a task can be let go of in a running attack, and the whole attack stopped, both only when you say so: the
city writes t3/let-<id>.json, naming the attack, and the task or none for all of it. Claude stops where it is, as Stop
does in T3's own window; the task's branch and its copy of the folder are left exactly as they are; a merge that had
begun is taken back out of the building's folder by Claude, so nothing of it is left there; and after a stop nothing is
pushed. A task let go of goes on from its branch in the next attack that has it. The watcher also tells the city which
of the branches left behind are still there, and whether work waits on them. One that waits on you is let go of by itself
once you tick it off in the city, when its branch has nothing on it; with work there it waits until you say so.

A finished task joins the line as it is, and its merge joins it with what is merged: the merge thread settles what
clashes there, given what the task asked for, and runs the tests, once. You hear of it only when two tasks want opposite
things: the merge thread takes that merge back out of the folder and says what they disagree about in plain words, and
how it would settle it; the task steps aside until you say, and the next one merges. (From 1.0.22 to 1.2.16 each finished
task was tried with what is merged first, in its own conversation, and again after every merge git found a clash with.)

Since 1.0.23 each task of an attack runs on a model and effort of its own, and so do the merges, picked by Claude's
analysis or by hand: a task that has a conversation already has it changed there first (t3 thread configure). In a
running attack the city changes one with t3/tune-<id>.json. An attack goes in waves: each is a run of its own here, with
its own merges, full tests and push. With the city's Auto start waves on, the click that starts one carries the waves
after it: the watcher starts the next by itself once the one before is merged and pushed, but for what you let go of, one
task a look. A task not started, one in the next wave that waits for a task you let go of, a stop, or a folder that is not
ready, and it waits for you, the city saying why. Until a wave starts the city can change it: it sends the waves to come
again, by a link as the click did, and they take the place of those before. Each task of a wave that starts by itself is
told when its copy was made, and to read how it stands now in the city's summary (city/summary.json) before anything
else; one ticked off since is not started.

The watcher also says since when each task of an attack, its merge and its last step stand as they do (stateAt), and a
command of Claude's since it runs (runsAt), so the city's tiles say for how long.

And it keeps what each task of an attack was at, stretch after stretch, with the last step's (track), so the city can show
the whole attack over its hours, as tracks. It notes it at each look; nothing asks Claude for it. An attack that ran before
this was so has none.

Since 1.0.24, with Extra review ticked for an attack, a second Claude that never saw the work reviews each finished task
once, in a conversation and a copy of the folder of its own, while the other tasks still build. It uses what was built,
and saves a picture of it. What is critical goes back to the task's own conversation to be fixed before its merge; the
rest comes to the city as a report, with how a big feature was built. It is not reviewed again after
the fix. Its copy goes once the task is merged or let go of, and its conversation is settled in T3.
Which tasks are reviewed is picked in the city, and so is a review of everything together (Extra Review, Round 2): of a
wave, or of the final result. That one runs beside the full tests, the push waits for both, and a real problem is fixed
first, as one more commit. And Review it, on a task that is merged or beside Commit and push, asks for one by hand: its
click comes as t3/attack-<id>.json does, and work not committed yet is reviewed in a commit of its own that is on no
branch of yours, made without touching the folder. What it found goes back to the Claude that built it, or, in an attack
that still runs, to the merge conversation; in one that is over it comes to you.

Since 1.0.48 an attack that is over, finished or stopped, has its merge conversation settled too, unless a stop left
changes in the folder.

Since 1.0.25 several attacks run at once, each on its own building and never two in one folder: each has its own merge
conversation, line, full tests and push, and the next wave follows its own attack whatever the others do. Starting one
while the watcher moves another along loses nothing of either.

With I read the code first ticked for an attack (his task "Attack System for building real apps"), each merge stops
before its commit: Claude merges the task into the building's folder, does the bookkeeping and the tests, and says ready,
with an order to read the code in, what it is unsure of and how to try it. The watcher checks that against git, counts
what the task changed, and waits; the city's Commit it is an ask (t3/go-<id>.json), and only then does Claude commit, with
whatever was changed in the folder meanwhile. Letting go of the task, or stopping the attack, takes the merge back out.

In an attack a task that waits on a wizard round goes on by itself a minute after its last question is answered: Claude
names the round's file in its result, the watcher reads it in wizard-rounds, and a changed answer or note starts the
minute again. Wait in the Attack panel is an ask (t3/tune-<id>.json) that stops it; with T3 closed the minute waits too.

The city shows a whole conversation with a building's leader, like a chat (The Leader's Terminal, Rounds 1 and 2): the
watcher keeps every conversation of Claude's it sees in a file of its own, t3/chats/<thread>.json, your messages and
Claude's with their times and whether Claude has read yours, all as T3 itself says them, and follows the one open in the
city about twice a second. What Claude did in between, its commands and files, stays in T3. A message sent while Claude
works joins its turn, and an answer to its question goes in: both by an agent signed in at full access for that one
message, as a ticked task's threads are settled, since a narrower key may not touch your threads. Stop, and a
conversation's model changed from the city, are asks the city writes as t3/chat-ask-<id>.json, naming the thread and
nothing to say to it. So is a document (.md) or a picture that a conversation names, when you click its link there: the
watcher answers with it as it is now, and with no other file (Everything Else in T3, Round 1).

A picture or another file pasted where you write to a leader (Pictures in the Chat, Round 1) is saved by the city in
t3/files, and the send names it: it goes into T3 as your message's own attachment, so Claude sees it at once. A queued
message and an answer to a question carry where it is saved instead, which Claude opens. The watcher finds the pictures
of a conversation again, those you pasted in T3 itself and those Claude shows you, and keeps a copy of each in t3/files
for the city to show. T3's tools never say a message held one, so that is read from T3's own data on this PC, read only.

The Attack panel shows an attack as a wall of pictures too, one card for each task: the last pictures its Claude looked at
while checking its own work. Claude Code keeps every picture Claude looks at in the conversation's transcript on this PC, so
the watcher copies the newest of them from there into t3/files, and lists them in t3/attack-<id>/pictures.json. Claude does
nothing for it, and what it only read to know, a picture older than its work or one you gave it, is left out.

You can leave an attack to its building's leader (his task "Tell an attack's leader I'm leaving, so it goes on without me"):
I'm leaving and I'm back are asks (t3/tune-<id>.json) that name the attack and nothing to say. While you are away the watcher
answers what Claude asks there, a minute after you left and a minute after it came: a question as T3's window would, by an
agent signed in at full access for it, and a wizard round you have not begun, what Claude stopped to ask, and a merge stuck
on something to decide, in its own words: go with what you recommended. How something looks, what only you know, anything
outside the project's folder, a round you began, code you read first and an OK still wait for you. What was answered is
kept for the city to show, and holds the push: the last step ends once the tests pass, and pushes when you press Push it.
A wave that starts by itself still starts, from what is merged on this PC.

A conversation's file also says which other Claudes its Claude has at work (helpers), as T3's own data on this PC has them.

Take it from here, on a building, is an attack its leader makes by itself (The One-Click Attack, Rounds 1 and 2): the click
carries the building's open tasks and their copies as any attack does, the leader reads them in a conversation and a copy
of the folder of its own, on a branch of its own, and says in pick.json which it takes. The watcher starts those, a
conversation each, and the leader merges them on that branch, never on the building's own. Once they are in, the full tests
run there and the branch waits for you: nothing is pushed. Trying it in the folder, going back, taking a task out, keeping
it (joined with what changed since, tested and pushed) and throwing it away are asks (t3/one-<id>.json) that name the
attack and nothing to say. A normal one asks you as any attack does; a rushed one is left to the leader from its start: it
answers its own rounds,

    python nullovation-t3-links.py answer <round file> --for <attack>/<task> [--set <question>=<answer>]

which writes what the round recommends into the round's own file, as the wizard writes an answer, and says that Claude
gave it. It works in a rushed attack only, and never on a round you began. How something looks, what only you know and
anything outside the project's folder still wait for you, and what is waiting stays off the branch. Every task of an
attack says for the report what changed and what you may want to change, once it is done.

Once you allowed it in the city (Settings, Links), a newer setup that came with the city is taken by the watcher itself
(his task "Let the T3 and Claude Code setups update themselves"): the city asks with t3/update-<id>.json, which names a
setup and its number and nothing else. The watcher takes the newer one only from the city's own repository on GitHub, at
the address written in this file, never from the Claude folder; it has to be that setup, with a higher number than the
one here; and it runs as your double-click would, keeping the folder. This one for T3, and the Claude Code at work one.

The watcher also says which version of the city's skill claude.ai has (his task "Update the city's skill on Claude.ai by
itself"): Claude Code keeps a copy of your account's skills in ~/.claude, renewed as a session starts, and the version is
read from there. It only reads, and asks claude.ai nothing.

A message from a leader's panel can wait for its hour, or for the building's attack to be over (his task "send the prompt
after a time"): its send says when, and the helper puts it aside in %LOCALAPPDATA%\\Nullovation City\\t3-later.json rather
than handing it to T3, so what goes later is what you sent with your click. The watcher sends it when it is due, or as soon
as T3 is open after that: as the next turn of a busy conversation, and never while Claude waits for your answer there.
Another time, Send now and taking it back are asks (t3/later-<id>.json) that name the message and nothing to say.

The city has a secretary (his task "Idea: a secretary for the city"; The Secretary, Round 1): a side panel of its own
conversations, in a folder of their own outside every project, %LOCALAPPDATA%\\Nullovation City\\secretary, so what he asks
it to remember is there in the next one. Its send says only that it is for the secretary: this file makes the folder, with
what the secretary is there for and a rule that keeps it out of his mail, and adds it to T3 as a project of its own. And
Ctrl+Alt+` opens it from any window of the PC: the watcher holds that key, tells the city with t3/call.json, which names
nothing, and brings the city's window to the front, or starts the installed city when none is open.

The secretary knows how the city works, in every city (his task "Let Proxima read the knowledge of Nullovation City"): the
watcher keeps the city's knowledge, the texts in docs/knowledge, in the secretary's folder, taken from the city's own
repository on GitHub and looked at again every half hour. It only reads there, and says nothing of this PC or the city.
While GitHub cannot be reached, the city says in the secretary's panel when it last came in.

A link carries only a file's name, never a prompt, and only the city writes that folder, so no other web page can make
this PC run anything: a link naming a file that is not there does nothing, a send is taken once, and one older than
two minutes is refused. The helper never runs anything but T3's own command. T3 Code has to be running (its app
open, or its background service). The Claude folder is the one the Claude Code at work setup picked, read from
~/.claude/nullovation-city.json, else from the hooks in ~/.claude/settings.json, so that setup runs first.

Each run is noted in %LOCALAPPDATA%\\Nullovation City\\last-t3.txt (never the task's copy itself).
"""
import base64, contextlib, hashlib, json, os, pathlib, re, secrets, shutil, sqlite3, subprocess, sys, tempfile, time, urllib.parse, zlib

APP = 'nullovation-city'
SETUP = 32                                         # raise it when a PC has to run this setup again: the city then says the one there is old
SCHEME = 'nullovation-t3'
KEY = r'Software\Classes' + '\\' + SCHEME          # under HKEY_CURRENT_USER
NAME = 'nullovation-t3-links.py'                 # the installed copy's name
HOOK_NAME = 'nullovation-city-status.py'          # the Claude Code at work hooks, which name the Claude folder
SUB = 't3'                                       # where sends and answers go, inside the Claude folder
MAX_AGE = 120                                    # seconds: a send older than this is refused
WAIT_FOR_FILE = 5.0                              # seconds the helper waits for the city's file to land
KEEP_DAYS = 1                                    # answers the city never read are cleared after this
LINK = re.compile(r'^' + SCHEME + r':(?://)?(send|test|attack)/([A-Za-z0-9-]{8,64})/?$', re.I)
SLUG = re.compile(r'^[A-Za-z0-9._:-]{1,80}$')
EFFORTS = ('low', 'medium', 'high', 'xhigh', 'max')   # T3's efforts for Claude's models (0.2.11)
NO_WINDOW = 0x08000000                           # CREATE_NO_WINDOW: T3's command runs with no console showing


def home():
    return pathlib.Path(os.path.expanduser('~'))


def local_dir():
    base = os.environ.get('LOCALAPPDATA') or str(home() / 'AppData' / 'Local')
    return pathlib.Path(base) / 'Nullovation City'


def installed_path():
    return local_dir() / NAME


def t3_home():
    return pathlib.Path(os.environ.get('T3CODE_HOME') or (home() / '.t3'))


def note(text):
    """One line on the last run, beside the installed helper, for when something did not work."""
    try:
        local_dir().mkdir(parents=True, exist_ok=True)
        (local_dir() / 'last-t3.txt').write_text(time.strftime('%Y-%m-%dT%H:%M:%S') + '\n' + text + '\n', encoding='utf-8')
    except Exception:
        pass


def say(text):
    """A small window, for what the city cannot say itself: a link it never wrote, or no Claude folder."""
    note(text)
    if os.environ.get('NULLOVATION_QUIET') or sys.platform != 'win32':
        return
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, text, 'Nullovation City', 0x30 | 0x40000)   # a warning, on top
    except Exception:
        pass


def load_json(path):
    try:
        data = json.loads(pathlib.Path(path).read_text(encoding='utf-8-sig'))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def claude_folder():
    """The Claude folder the city and the hooks share: ~/.claude/nullovation-city.json first, else the folder the
    Claude Code at work hooks write to, in ~/.claude/settings.json."""
    cfg = load_json(home() / '.claude' / 'nullovation-city.json')
    if cfg and isinstance(cfg.get('folder'), str) and cfg['folder'].strip():
        return pathlib.Path(cfg['folder'])
    for h, args in our_hooks():
        return pathlib.Path(args[3])
    return None


def our_hooks():
    """The Claude Code at work hooks in ~/.claude/settings.json, each with its arguments: the script, hook, the state, the folder."""
    settings = load_json(home() / '.claude' / 'settings.json') or {}
    for groups in (settings.get('hooks') or {}).values():
        for g in groups if isinstance(groups, list) else []:
            for h in (g.get('hooks') or []) if isinstance(g, dict) else []:
                args = [str(a) for a in (h.get('args') or [])] if isinstance(h, dict) else []
                if len(args) >= 4 and args[0].replace('\\', '/').endswith('/' + HOOK_NAME):
                    yield h, args


# ---------- T3's own command ----------

def t3_command():
    """How to run T3's t3 command, and with what in its environment. T3 writes t3.cmd, which runs its desktop app's
    bundled CLI; the helper runs that same program straight, with the same settings, rather than through cmd.exe, so
    a task's title is passed exactly as written, whatever it holds. Returns (argv, env), or None when T3 is not
    installed."""
    cmd = t3_home() / 'bin' / 't3.cmd'
    try:
        text = cmd.read_text(encoding='utf-8', errors='replace')
    except Exception:
        return None
    m = re.search(r'^\s*"([^"\r\n]+)"\s+"([^"\r\n]+)"\s+%\*', text, re.M)
    if not m:
        return None
    env = dict(os.environ)
    for k, v in re.findall(r'^\s*set\s+"([A-Za-z0-9_]+)=([^"\r\n]*)"', text, re.M | re.I):
        env[k] = v
    env.setdefault('T3CODE_HOME', str(t3_home()))
    return [m.group(1), m.group(2)], env


def run_t3(args, stdin=b'', timeout=180):
    """(exit code, what it printed, what it printed as errors); exit code None when it could not run at all."""
    found = t3_command()
    if not found:
        return None, '', 'not found'
    argv, env = found
    try:
        r = subprocess.run(argv + args, input=stdin, capture_output=True, env=env, timeout=timeout,
                           creationflags=NO_WINDOW if sys.platform == 'win32' else 0)
    except subprocess.TimeoutExpired:
        return None, '', 'timeout'
    except Exception as e:
        return None, '', 'could not run: ' + str(e)
    return r.returncode, r.stdout.decode('utf-8', 'replace'), r.stderr.decode('utf-8', 'replace')


def plain_error(code, err, doing='start the thread'):
    """T3's error, said the way the city says things."""
    first = next((line.strip() for line in err.splitlines() if line.strip()), '')
    if code is None and err == 'not found':
        return "T3 Code's t3 command was not found on this PC. Open T3 Code once, so it writes it."
    if code is None and err == 'timeout':
        return 'T3 Code took too long to answer. Check it is open, then send again.'
    if 'No running T3 Code server' in err:
        return 'T3 Code is not running. Open it, then send again.'
    if 'Could not reach' in err or 'unreachable' in err.lower() or 'ECONNREFUSED' in err:
        return 'T3 Code did not answer. Check it is open, then send again.'
    return 'T3 could not ' + doing + ': ' + (first[:300] or 'it gave no reason.')


def failed(code, err, doing='start the thread'):
    """A failed answer; T3 not running is marked, so the city holds the send until T3 is open (0.1.91)."""
    out = {'ok': False, 'error': plain_error(code, err, doing)}
    if 'No running T3 Code server' in (err or ''):
        out['down'] = True
    return out


def environment_id():
    try:
        return (t3_home() / 'userdata' / 'environment-id').read_text(encoding='utf-8').strip()
    except Exception:
        return ''


# ---------- a send ----------

def write_answer(folder, ident, data):
    """t3/<id>.done.json, swapped in whole so the city never reads half of it."""
    out = folder / SUB / (ident + '.done.json')
    tmp = out.with_suffix('.tmp')
    tmp.write_text(json.dumps({'app': APP, 'kind': 't3-sent', 'version': 1, 'id': ident, 'at': int(time.time() * 1000), **data}), encoding='utf-8')
    os.replace(tmp, out)


def tidy(folder):
    """Answers the city never read, and sends nobody took, are cleared after a day. The Claude account he picked stays:
    it is written once, at his press."""
    try:
        for f in (folder / SUB).iterdir():
            if f.is_file() and f.suffix == '.json' and f.name != ACCOUNT_FILE and time.time() - f.stat().st_mtime > KEEP_DAYS * 86400:
                f.unlink()
    except Exception:
        pass


def read_send(d, ident, folder):
    """The send as the city wrote it, checked; (send, None) or (None, why)."""
    if not d or d.get('app') != APP or d.get('kind') != 't3-send' or d.get('id') != ident:
        return None, 'The send is not one Nullovation City wrote.'
    at = d.get('at')
    if not isinstance(at, (int, float)) or abs(time.time() * 1000 - at) > MAX_AGE * 1000:
        return None, 'The send is too old to start: send it again from the city.'
    thread = d.get('thread') or ''
    if thread and not (isinstance(thread, str) and SLUG.match(thread)):
        return None, 'The send names a thread T3 would not know.'
    action = d.get('action') or 'send'
    if action not in ('send', 'reply', 'answer'):
        return None, 'The send asks for something the helper does not do.'
    if action != 'send' and not thread:
        return None, 'A reply names its thread.'
    files, why = read_files(d, folder)
    if why:
        return None, why
    if action == 'answer':
        request, answers = d.get('request'), d.get('answers')
        if not (isinstance(request, str) and SLUG.match(request)):
            return None, 'The answer names no question T3 would know.'
        for q in list(answers) if isinstance(answers, dict) else []:
            answers = with_files(answers, q, [f for f in files if f['question'] == q])
        ok_value = lambda v: (isinstance(v, str) and 0 < len(v) <= 20000) or (isinstance(v, list) and 0 < len(v) <= 20 and all(isinstance(x, str) and 0 < len(x) <= 2000 for x in v))
        if not isinstance(answers, dict) or not 0 < len(answers) <= 8 or not all(isinstance(k, str) and len(k) <= 200 and ok_value(v) for k, v in answers.items()):
            return None, 'The answer holds nothing T3 would take.'
        return {'folder': '', 'message': '', 'title': '', 'provider': '', 'model': '', 'effort': '', 'thread': thread, 'action': 'answer', 'request': request, 'answers': answers, 'mode': '', 'files': files}, None
    mode = d.get('mode') or 'auto'
    if action == 'reply' and mode not in ('auto', 'steer', 'queue'):
        return None, 'The reply names a way T3 would not know.'
    hers = d.get('secretary') is True and not thread          # its folder is this file's to say, never the city's
    where = str(secretary_dir()) if hers else d.get('folder')
    if not thread and not hers and (not isinstance(where, str) or not os.path.isabs(where) or not os.path.isdir(where)):
        return None, 'The building\'s folder was not found on this PC: ' + str(where)
    message = d.get('message')
    if not isinstance(message, str) or not (message.strip() or (files and thread)) or len(message) > 120000:
        return None, 'The send has no task in it.'
    provider, model = d.get('provider') or '', d.get('model') or ''
    if bool(provider) != bool(model) or (provider and not (SLUG.match(str(provider)) and SLUG.match(str(model)))):
        return None, 'The send names an agent T3 would not know.'
    effort = d.get('effort') or ''
    if effort and (not provider or effort not in EFFORTS):
        return None, 'The send names an effort T3 would not know.'
    title = re.sub(r'\s+', ' ', d.get('title') if isinstance(d.get('title'), str) else '').strip()[:80]
    return {'folder': where if isinstance(where, str) else '', 'message': message, 'title': title, 'provider': str(provider), 'model': str(model),
            'effort': effort, 'thread': thread, 'action': action, 'mode': mode if action == 'reply' else '', 'files': files,
            **({'ultracode': True} if provider and d.get('ultracode') is True else {}), **({'untitled': True} if d.get('untitled') is True else {}), **({'secretary': True} if hers else {})}, None


# ---------- pictures and files in a message (his task "Pasting images in the chat"; Pictures in the Chat, Round 1) ----------
# The city saves what you paste in t3/files in the Claude folder, and its send names each by the name it gave it, so no
# other file on this PC can leave this way. T3's command takes words only; its agent tools take attachments, which reach
# Claude as the picture itself, with where it is saved. They always deliver at once, never into T3's queue, and an answer to
# a question takes none: there the message says where each file is saved, in T3's own words, and Claude opens it.

FILES = 'files'                               # in the Claude folder's t3
FILE_NAME = re.compile(r'^[a-z0-9][a-z0-9_-]{3,120}\.[a-z0-9]{1,10}$')
FILES_MOST = 8                                # what T3 takes in one message
IMAGE_MOST, FILE_MOST = 10 * 1024 * 1024, 50 * 1024 * 1024
IMAGE_EXT = {'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp', 'image/gif': 'gif'}


def image_kind(path):
    """The kind of picture a file is, by its first bytes, of those T3 hands to Claude; '' when it is none, or too big."""
    try:
        if path.stat().st_size > IMAGE_MOST:
            return ''
        with open(path, 'rb') as f:
            b = f.read(12)
    except Exception:
        return ''
    return 'image/png' if b.startswith(b'\x89PNG\r\n\x1a\n') else 'image/jpeg' if b.startswith(b'\xff\xd8\xff') else 'image/gif' if b.startswith(b'GIF8') \
        else 'image/webp' if b[:4] == b'RIFF' and b[8:12] == b'WEBP' else ''


def read_files(d, folder):
    """The files a send names, each one the city saved: { name, path, image, mime, size }; or why it cannot go."""
    named = d.get('files') or []
    if not isinstance(named, list) or len(named) > FILES_MOST:
        return None, 'T3 takes ' + str(FILES_MOST) + ' files in one message.'
    out = []
    for f in named:
        saved = f.get('file') if isinstance(f, dict) else None
        if not isinstance(saved, str) or not FILE_NAME.match(saved):
            return None, 'The send names a file the city did not save.'
        path = folder / SUB / FILES / saved
        name = re.sub(r'[\x00-\x1f"<>|\[\]]+', ' ', str(f.get('name') or '')).strip()[:120] or saved
        try:
            size = path.stat().st_size
        except Exception:
            return None, name + ' is no longer in the Claude folder. Paste it again.'
        if not 0 < size <= FILE_MOST:
            return None, name + (' is empty.' if not size else ' is over 50 MB, the most T3 takes.')
        kind = image_kind(path)
        out.append({'name': name, 'path': path, 'image': bool(kind), 'mime': kind or 'application/octet-stream', 'size': size, 'question': str(f.get('question') or '')})
    return out, None


def file_lines(files):
    """Where each file is saved, as T3 says it under a message that holds one."""
    return ['[Attached ' + ('image' if f['image'] else 'file') + ' "' + f['name'] + '" is saved at: ' + str(f['path']) + ']' for f in files]


def with_lines(message, files):
    return '\n\n'.join([x for x in (message, *file_lines(files)) if x.strip()])


def with_files(answers, question, files):
    """An answer with files, as T3's own window sends it: where each is saved, after the words."""
    if not files:
        return answers
    said = answers[question]
    said = [x for x in said if x] if isinstance(said, list) else said
    lines = '\n'.join('Attached ' + ('image' if f['image'] else 'file') + ' ' + f['name'] + ': ' + str(f['path']) for f in files)
    return {**answers, question: [*said, lines] if isinstance(said, list) else said + '\n\n' + lines if isinstance(said, str) and said.strip() else lines}


def upload(mcp, files):
    """Hands each file to T3, which keeps it until the message that names it: the attachments that message takes."""
    import urllib.request
    out = []
    for f in files:
        about = {'type': 'image' if f['image'] else 'file', 'name': f['name'], 'mimeType': f['mime'], 'sizeBytes': f['size']}
        got = mcp.tool('t3_attachment_prepare_upload', {'upload': about})
        where = got.get('relativeUrl') if isinstance(got, dict) else None
        if not where or not str(where).startswith('/') or not got.get('attachmentId'):
            raise RuntimeError('T3 gave no place to upload ' + f['name'])
        req = urllib.request.Request(mcp.origin + str(where), data=f['path'].read_bytes(), method='POST', headers={'Content-Type': f['mime']})
        with urllib.request.urlopen(req, timeout=60):
            pass
        out.append({**about, 'id': str(got['attachmentId'])})
    return out


def project_of(mcp, folder, exact=False):
    """The T3 project that holds a folder, the deepest: its id, or ''. exact: only one whose folder is that very one."""
    want, best, at = os.path.normcase(os.path.abspath(folder)), ('', ''), 0
    for _ in range(20):
        got = mcp.tool('t3_project_list', {'cursor': at, 'limit': 50})
        for p in (got.get('projects') if isinstance(got, dict) else None) or []:
            root = os.path.normcase(os.path.abspath(p['workspaceRoot'])) if isinstance(p, dict) and isinstance(p.get('workspaceRoot'), str) and p['workspaceRoot'] else ''
            if root and (want == root or (not exact and want.startswith(root.rstrip(os.sep) + os.sep))) and len(root) > len(best[0]):
                best = (root, str(p.get('id') or ''))
        at = got.get('nextCursor') if isinstance(got, dict) else None
        if not isinstance(at, int) or isinstance(at, bool):
            break
    return best[1]


def start_with_files(s, tell):
    """A new talk whose first message holds files: T3's own launch takes them with it. When T3 will not, it starts as any
    thread does, its message saying where they are saved."""
    s = on_account(s)
    def go(mcp):
        pid = s.get('project') or project_of(mcp, s['folder'])
        added = False
        if not pid:
            code, _, err = run_t3(['project', 'add', s['folder']])
            if code != 0:
                raise RuntimeError(plain_error(code, err))
            added, pid = True, project_of(mcp, s['folder'])
        effort = s['effort'] if s['provider'] else ''
        options = {**({'effort': effort} if effort else {}), **({'ultracode': True} if s.get('ultracode') else {})}
        got = mcp.tool('t3_thread_launch', {'projectId': pid, 'title': s['title'], 'message': s['message'], 'attachments': upload(mcp, s['files']), 'workspaceStrategy': {'type': 'root'}, **({'generateTitle': True} if s.get('untitled') else {}),
                                            **({'modelSelection': {'instanceId': s['provider'], 'model': s['model'], **({'options': options} if options else {})}} if s['provider'] else {})})
        if not isinstance(got, dict) or not got.get('threadId'):
            raise RuntimeError('T3 started something but gave no thread id back')
        tell({'ok': True, 'thread': str(got['threadId']), 'project': pid, 'env': environment_id(), 'files': len(s['files']), **({'added': True} if added else {}),
              **({'effort': effort} if effort and not s.get('asDefault') else {}), **({'ultracode': True} if s.get('ultracode') and not s.get('asDefault') else {})})
        return True
    return or_lines(go, s, tell, lambda: start_thread({**s, 'message': with_lines(s['message'], s['files'])}))


def or_lines(go, s, tell, instead):
    """Runs go at full access; when T3 does not take it, the same message by T3's command (instead), its files by where they
    are saved, so nothing you pasted is lost on the way."""
    try:
        got = operate(go)
        if got is True:
            return None
    except Exception as e:
        note('Not taken by T3 tools, sent by its command: ' + str(e)[:200])
        got = None
    if got and got.get('down'):
        return got
    if tell.told:                                 # T3 has it: only the clearing up after it failed
        return None
    sent = instead()
    return {**sent, 'files': len(s['files'])} if sent.get('ok') and s['files'] else sent


# ---------- a reply and an answer (0.1.94, City as My Terminal, Round 1, R1 to R3) ----------
# Steering a running turn and answering a question take T3's agent tools with write access, which the t3 command does
# not offer, and T3 lets an agent write into a thread only up to the access it was signed in with. His threads run in full
# access, so the helper signs an agent in at full access for this one message, as the watcher does to settle threads, and
# revokes its keys at once: none that can write is ever kept. (Until The Leader's Terminal it used a key from t3 auth
# session issue, which acts at approval-required: T3 took no answer with it, and every steer went as the next turn.) A
# reply to an idle thread, and Queue, go through t3 thread send, as a task's send does.

REPLY_LABEL = 'Nullovation City reply'        # the agent signed in for one message, with a few letters of its own


def operate(call):
    """Runs call(mcp) as an agent that can write, its keys revoked after, whatever happens."""
    rt = t3_server()
    if not rt:
        return {'ok': False, 'down': True, 'error': 'T3 Code is not running. Open it, then send again.'}
    return full_access(rt['origin'], call, REPLY_LABEL + ' ' + secrets.token_hex(3))


def sent_as(got):
    """How T3 took a message: its own id for it, the turn it went into and how (started, queued, steered or answered), so
    the city finds it again in the conversation."""
    got = got if isinstance(got, dict) else {}
    return {k: str(got[of])[:300] for k, of in (('message', 'messageId'), ('run', 'runId'), ('delivery', 'delivery')) if isinstance(got.get(of), str) and got[of]}


def deliver(s, tell):
    """A message T3's own tools take in at once: a running turn is steered, Claude reading it between two of its steps, and
    one with files goes with them, starting an idle conversation too. When T3 will not, the message goes by T3's command:
    as the next turn of a busy one, and says so. tell(answer) says it to the city at once, before the keys are revoked."""
    steers = s['mode'] == 'steer'
    kept = configure_thread(s['thread'], s) if s['files'] and s['provider'] else ''
    def go(mcp):
        got = mcp.tool('t3_thread_send_attachments', {'threadId': s['thread'], 'attachments': upload(mcp, s['files']), **({'message': s['message']} if s['message'].strip() else {})}) if s['files'] \
            else mcp.tool('t3_thread_send', {'threadId': s['thread'], 'message': s['message'], 'mode': 'steer'})
        tell({'ok': True, 'thread': s['thread'], 'env': environment_id(), 'continued': True, **({'steered': True} if steers else {}), **sent_as(got),
              **({'files': len(s['files'])} if s['files'] else {}), **({'agentWhy': kept} if kept else {})})
        return True
    def instead():
        got = send_to_thread({**s, 'provider': '', 'message': with_lines(s['message'], s['files'])})
        return {**got, **({'queued': True} if steers else {}), **({'agentWhy': kept} if kept else {})} if got.get('ok') else got
    return or_lines(go, s, tell, instead)


def answer_question(s, tell):
    """A pending question answered, as T3's window would (t3_pending_request respond)."""
    def go(mcp):
        mcp.tool('t3_pending_request', {'action': 'respond', 'threadId': s['thread'], 'requestId': s['request'], 'answers': s['answers']})
        tell({'ok': True, 'thread': s['thread'], 'env': environment_id(), 'answered': True, **({'files': len(s['files'])} if s['files'] else {})})
        return True
    try:
        got = operate(go)
        return None if got is True else got
    except Exception as e:
        return None if tell.told else {'ok': False, 'error': 'T3 did not take the answer: ' + str(e)[:300]}


def last_json(out):
    """The object T3's command printed, on its last line or over several."""
    for text in [*reversed(out.strip().splitlines()), out[out.find('{'):] if '{' in out else '']:
        try:
            d = json.loads(text)
        except Exception:
            continue
        if isinstance(d, dict):
            return d
    return {}


def send_to_thread(s):
    """Runs t3 thread send: the copy goes on in the task's thread, at once on an idle one, as its next turn on a busy
    one. Returns the answer, naming the same thread, so the city knows it went where it was meant to. A reply that names a
    model just picked for the conversation has T3 change it first; when T3 will not, it goes on as it was, and says why."""
    why = configure_thread(s['thread'], s) if s.get('action') == 'reply' and s.get('provider') else ''
    code, out, err = run_t3(['thread', 'send', s['thread'], '-', '--json'], s['message'].encode('utf-8'))
    if code != 0:
        return failed(code, err, 'send it to the thread')
    return {'ok': True, 'thread': s['thread'], 'env': environment_id(), 'continued': True, **sent_as(last_json(out)), **({'agentWhy': why} if why else {})}


def configure_thread(tid, agent):
    """Runs t3 thread configure: a conversation that has started goes on, with all it knows, on another model and effort
    (1.0.23; Better Attack System, Round 1, F1: "Let me change it"). Returns why T3 would not, or ''."""
    args = ['thread', 'configure', tid, '--provider', own_account(tid, agent['provider']), '--model', agent['model']]
    if agent.get('effort') in EFFORTS:
        args += ['--option', 'effort=' + agent['effort']]
    if agent.get('ultracode'):                    # left out, T3 takes the switch off: the choice named is the whole of it
        args += ['--option', 'ultracode=true']
    code, _, err = run_t3(args + ['--json'], timeout=60)
    return '' if code == 0 else plain_error(code, err, 'change its model')


def start_thread(s):
    """Runs t3 thread start; adds the folder to T3 as a project first when none holds it. Returns the answer."""
    s = on_account(s)
    args = ['thread', 'start', s.get('project') or s['folder'], '-'] + (['--title', s['title']] if s['title'] else [])
    if s.get('worktree'):                         # an attack's task: its own copy of the folder, on its own branch (1.0.0)
        args += ['--worktree', s['worktree'], '--branch', s['branch']]
    effort = s.get('effort') if s['provider'] and s.get('effort') in EFFORTS else ''
    named = '' if s.get('asDefault') else effort  # T3's default, sent on his account: the answer names no effort, as before
    code = bool(s['provider'] and s.get('ultracode'))
    if s['provider']:
        args += ['--provider', s['provider'], '--model', s['model']]
        if effort:
            args += ['--option', 'effort=' + effort]
        if code:
            args += ['--option', 'ultracode=true']
    args.append('--json')
    stdin = s['message'].encode('utf-8')
    code_, out, err = run_t3(args, stdin)
    added = False
    if code_ not in (None, 0) and 'No T3 Code project matches' in err:
        acode, _, aerr = run_t3(['project', 'add', s['folder']])
        if acode != 0:
            return failed(acode, aerr)
        added = True
        code_, out, err = run_t3(args, stdin)
    if code_ != 0:
        return {**failed(code_, err), **({'added': True} if added else {})}
    launched = None
    for line in reversed(out.strip().splitlines()):
        try:
            launched = json.loads(line)
            break
        except Exception:
            continue
    if not isinstance(launched, dict) or not launched.get('threadId'):
        return {'ok': False, 'error': 'T3 started something but gave no thread id back.'}
    return {'ok': True, 'thread': str(launched['threadId']), 'project': str(launched.get('projectId') or ''),
            'env': environment_id(), **({'added': True} if added else {}), **({'effort': named} if named else {}), **({'ultracode': True} if code and not s.get('asDefault') else {})}


def hand_over(s, tell):
    """A checked send, given to T3 the way it asks; what T3 said, told to tell as soon as it is known."""
    files = s['files']
    if s['action'] == 'answer':
        answer = answer_question(s, tell)
    elif s['thread']:                             # Queue waits in T3's own queue, which takes no files: it says where they are saved
        now = s['action'] == 'reply' and (s['mode'] == 'steer' or (files and s['mode'] == 'auto'))
        answer = deliver(s, tell) if now else send_to_thread({**s, 'message': with_lines(s['message'], files)})
    else:
        s, answer = at_the_desk(s) if s.get('secretary') else (s, None)
        answer = answer or (start_with_files(s, tell) if files else start_thread(s))
    if answer and answer.get('ok') and files:
        answer = {**answer, 'files': len(files)}
    if answer:
        tell(answer)
    return tell.told or {}


# ---------- a message that waits for its hour (his task "send the prompt after a time"; Send Later, Round 1) ----------
# The click is his, and so are the words: the helper takes the send as it takes any, checks it, and keeps it in AppData
# rather than in the Claude folder, so nothing written in that folder changes what goes later. An ask of the city's names
# the message and what to do with it. The watcher sends each once: what it was sending when it stopped is never sent
# again by itself, and says so.

LATER_FILE = 't3-later.json'
LATER_AHEAD = 370 * 86400000                  # ms: the furthest hour a message can wait for
LATER_LATE = 180000                           # ms past its hour from which it was late, and says why
LATER_OFF = 2 * 86400000                      # ms: one a tick took back is kept this long, for Undo
LATER_SENT = 7 * 86400000                     # ms: the city is told of one that went this long
LATER_MOST = 100
LATER_DOES = ('time', 'now', 'drop', 'tick', 'untick', 'hand')


def read_when(x):
    """When a message goes: { kind: at, at } or { kind: attack, folder }, once the attack in that folder is over; None when
    it is neither."""
    now = time.time() * 1000
    if not isinstance(x, dict):
        return None
    if x.get('kind') == 'at' and isinstance(x.get('at'), (int, float)) and not isinstance(x['at'], bool) and now - 60000 <= x['at'] <= now + LATER_AHEAD:
        return {'kind': 'at', 'at': int(x['at'])}
    if x.get('kind') == 'attack' and isinstance(x.get('folder'), str) and os.path.isabs(x['folder']):
        return {'kind': 'attack', 'folder': x['folder'], **({'hand': True} if x.get('hand') is True else {})}
    return None


def read_later():
    d = load_json(local_dir() / LATER_FILE) or {}
    rows = lambda k: [x for x in d[k] if isinstance(x, dict) and isinstance(x.get('id'), str)] if isinstance(d.get(k), list) else []
    return {'waits': [x for x in rows('waits') if isinstance(x.get('send'), dict) and isinstance(x.get('when'), dict)], 'sent': rows('sent')}


def keep_later(change):
    """The messages that wait, changed in one go, since the helper and the watcher both write them."""
    with alone('t3-later'):
        d = read_later()
        was = json.dumps(d)
        change(d)
        if json.dumps(d) != was:
            tmp = (local_dir() / LATER_FILE).with_suffix('.tmp')
            tmp.write_text(json.dumps(d), encoding='utf-8')
            os.replace(tmp, local_dir() / LATER_FILE)
    return d


def put_aside(d):
    """A send for later, kept until the watcher sends it: what the helper answers the city."""
    when = read_when(d['later'])
    if not when or d.get('action') == 'answer':
        return {'ok': False, 'error': 'That hour is over. Pick another.'}
    about = {k: d['later'][k][:most] for k, most in (('pid', 80), ('tid', 80), ('ask', 20000)) if isinstance(d['later'].get(k), str) and d['later'][k]}
    full = []
    def add(x):
        if len(x['waits']) >= LATER_MOST:
            full.append(1)
        else:
            x['waits'].append({'id': d['id'], 'made': int(time.time() * 1000), 'when': when, **about, 'send': {k: v for k, v in d.items() if k != 'later'}})
    keep_later(add)
    return {'ok': False, 'error': str(LATER_MOST) + ' messages wait already.'} if full else {'ok': True, 'later': d['id']}


def later_files():
    """The files the messages that wait hold, which stay in t3/files until they go."""
    return {f.get('file') for x in read_later()['waits'] for f in (x['send'].get('files') or []) if isinstance(f, dict)}


def take_laters(folder):
    """The city's asks about a message that waits (t3/later-<id>.json): another time, now, or back; back for a tick of its
    task, and waiting again when that is undone; and whether its attack still has waves only you start (hand)."""
    return take_asks(folder, 'later', 't3-later-ask', lambda d: d.get('do') in LATER_DOES and named(d, 'message')
                     and (d['do'] != 'time' or read_when(d.get('when')) is not None) and (d['do'] != 'hand' or isinstance(d.get('on'), bool)))


class Later:
    """Sends each message that waits once it is due, and says what waits and what went."""

    def __init__(self, folder):
        self.folder = folder

    def one(self, ident, change):
        """One that waits, changed: change(it) returns False to take it away."""
        def go(d):
            d['waits'] = [x for x in d['waits'] if x['id'] != ident or change(x) is not False]
        keep_later(go)

    def mark(self, ident, **to):
        """Values put on one that waits; None takes one off."""
        def change(x):
            x.update(to)
            for k in [k for k, v in to.items() if v is None]:
                del x[k]
        self.one(ident, change)

    def asked(self, d, now):
        do = d['do']
        def change(x):
            if do == 'drop':
                return False
            if do == 'time':
                for k in ('why', 'asks', 'now'):
                    x.pop(k, None)
                x['when'] = read_when(d['when'])
            elif do == 'now':
                x.pop('why', None)
                x['now'] = True
            elif do == 'tick':
                x.setdefault('off', now)
            elif do == 'untick':
                x.pop('off', None)
                if x['when']['kind'] == 'at' and x['when']['at'] < now:
                    return False                  # its hour went by while the task was ticked: nothing is sent late for that
            elif x['when']['kind'] == 'attack':
                x['when'].pop('hand', None)
                if d['on']:
                    x['when']['hand'] = True
        self.one(d['message'], change)

    @staticmethod
    def over(when):
        """Whether the attack a message waits for is over: none at work in its folder, and no wave of it to come, by itself
        or by you."""
        runs = read_attacks()
        return not when.get('hand') and not any(any(same_path(x.get('folder'), when['folder']) for x in (r, home_of(r))) and (r.get('state') != 'finished' or r.get('then')) for r in runs.values())

    def step(self, w, running):
        """One look: the city's asks, then what is due. Returns what watch.json says of it."""
        now = int(time.time() * 1000)
        for d in take_laters(self.folder):
            self.asked(d, now)
        if (local_dir() / LATER_FILE).exists():
            keep_later(self.tend)
            busy = set()
            for x in sorted(read_later()['waits'], key=lambda x: (x['when'].get('at') or 0, x.get('made') or 0)):
                self.move(w, x, now, running, busy)
        d = read_later()
        out = {}
        if d['waits']:
            out['later'] = [self.view(x) for x in d['waits']]
        if d['sent']:
            out['laterSent'] = d['sent']
        return out

    @staticmethod
    def tend(d):
        now = time.time() * 1000
        d['waits'] = [x for x in d['waits'] if not x.get('off') or now - x['off'] < LATER_OFF]
        d['sent'] = [x for x in d['sent'] if now - (x.get('at') or 0) < LATER_SENT]
        for x in d['waits']:
            if x.pop('sending', None):            # the watcher was stopped in the middle of it: it may have gone
                x['why'] = 'The PC or the watcher stopped while it was being sent. Look in the conversation before you send it again.'

    @staticmethod
    def view(x):
        s = x['send']
        return {'id': x['id'], 'made': x.get('made') or 0, 'when': x['when'], **{k: x[k] for k in ('pid', 'tid', 'ask', 'off', 'why', 'asks') if x.get(k)}, 'project': str(s.get('project') or ''), 'thread': str(s.get('thread') or ''),
                'title': str(s.get('title') or ''), 'text': '' if x.get('ask') else str(s.get('message') or ''), **({'files': s['files']} if s.get('files') else {})}

    def move(self, w, x, now, running, busy):
        when, tid = x['when'], str(x['send'].get('thread') or '')
        if x.get('off') or x.get('why'):
            return
        if not (x.get('now') or (when['at'] <= now if when['kind'] == 'at' else self.over(when))):
            return
        if not running or tid in busy:            # one a look into a conversation, so the next goes after it
            return
        status = w.status(tid) if tid else ''
        if status == 'waiting':                   # Claude waits for your answer there, and a message would be taken for it
            if not x.get('asks'):
                self.mark(x['id'], asks=True)
            return
        busy.add(tid or x['id'])
        self.mark(x['id'], sending=True)
        answer = self.send({**x['send'], 'at': now, **({'mode': 'queue' if status in ACTIVE else 'auto'} if tid else {})})
        if answer.get('down'):                    # T3 closed just then: it waits for it to open
            self.mark(x['id'], sending=None)
            return
        if not answer.get('ok'):
            self.mark(x['id'], sending=None, now=None, why=str(answer.get('error') or 'T3 did not take it.')[:300])
            return
        late = '' if x.get('now') or when['kind'] != 'at' or now - when['at'] < LATER_LATE else 'asks' if x.get('asks') else 'closed'
        went = {'id': x['id'], 'at': now, 'thread': str(answer.get('thread') or tid), 'env': str(answer.get('env') or ''), **({'message': answer['message']} if answer.get('message') else {}),
                **({'new': True} if not tid else {}), **{k: x[k] for k in ('pid', 'ask') if x.get(k)}, **({'late': late, 'was': when['at']} if late else {})}
        def done(d):
            d['waits'] = [y for y in d['waits'] if y['id'] != x['id']]
            d['sent'].append(went)
        keep_later(done)
        watch_log('Sent at its time: ' + x['id'])

    def send(self, d):
        s, why = read_send(d, d.get('id'), self.folder)
        if not s:
            return {'ok': False, 'error': why}
        def tell(answer):
            tell.told = answer
        tell.told = None
        return hand_over(s, tell)


def open_link(link):
    m = LINK.match(str(link).strip())
    if not m:
        say('Nullovation City could not read this T3 link:\n\n' + str(link)[:200])
        return 1
    what, ident = m.group(1).lower(), m.group(2)
    folder = claude_folder()
    if not folder or not folder.is_dir():
        say('Nullovation City sends tasks to T3 through the Claude folder, and it was not found. Run the Claude Code at work setup first (Settings, Links).')
        return 1
    (folder / SUB).mkdir(exist_ok=True)
    tidy(folder)
    if what == 'test':
        code, _, err = run_t3(['thread', 'list', '--project', str(folder), '--json'], timeout=60)
        found = code is not None or err != 'not found'
        running = found and 'No running T3 Code server' not in err and code is not None
        write_answer(folder, ident, {'ok': True, 'test': True, 't3': found, 'running': running})
        note('Test: T3 found ' + str(found) + ', running ' + str(running))
        return 0
    if what == 'attack':
        return open_attack(folder, ident)
    send = folder / SUB / ('send-' + ident + '.json')
    waited = 0.0
    while not send.exists() and waited < WAIT_FOR_FILE:
        time.sleep(0.2)
        waited += 0.2
    taken = folder / SUB / (ident + '.running.json')
    try:
        os.replace(send, taken)                   # taken once: a second click on the same link finds nothing
    except Exception:
        say('Nullovation City sent nothing for this link, or it was sent already.')
        return 1
    d = load_json(taken)
    s, why = read_send(d, ident, folder)
    if not s:
        write_answer(folder, ident, {'ok': False, 'error': why})
        note('Refused ' + ident + ': ' + why)
        try:
            taken.unlink()
        except Exception:
            pass
        return 1
    def tell(answer):                             # said to the city as soon as T3 has it
        tell.told = answer
        write_answer(folder, ident, answer)
    tell.told = None
    if d.get('later') is not None:                # for its hour: put aside, and the watcher sends it
        answer = put_aside(d)
        tell(answer)
    else:
        answer = hand_over(s, tell)
    try:
        taken.unlink()
    except Exception:
        pass
    note(('Put aside ' if answer.get('later') else 'Sent ' if answer.get('ok') else 'Not sent ') + ident + (' to T3 thread ' + s['thread'] if s['thread'] else ' to T3 in ' + s['folder']) + ': '
         + (answer.get('thread') or answer.get('error') or ''))
    return 0 if answer.get('ok') else 1


# ---------- the watcher (0.1.93, T3 Connection Research, Round 2, W2) ----------
# A small program that starts when you sign in (W2a), reads T3 every few seconds while T3 is open through its
# documented agent tools, and writes what it sees into the Claude folder as t3/watch.json, which the city reads as it
# reads Claude's hooks. Claude's threads only, until production (W2b). It rests while T3 is closed, and writes nothing
# but that file. Its key is a read-only token it gets from T3 for itself (t3 auth session issue, an MCP client's), kept
# beside the installed helper in your AppData, never in the Claude folder, which a web page can read.

WATCH_FILE = 'watch.json'                     # in the Claude folder's t3
WATCH_EVERY = 3.0                             # seconds between looks while T3 is open
REST_EVERY = 10.0                             # and while it is closed
BEAT = 30.0                                   # an unchanged file is written again this often, so the city knows the watcher is there
RECENT_MS = 24 * 3600 * 1000                  # a thread shows while it works or waits, or was busy this recently
MAX_THREADS = 40                              # besides those of the attacks still going, which are all kept (1.0.25)
LIST_PAGES = 5                                # the most pages of T3's thread list one look reads
LAST_MAX = 20000                              # characters of a thread's latest message one read gives, T3's most
WHOLE_MAX = 60000                             # read on past it to here, for the whole message (Talk Without a Task, R1a)
TOKEN_TTL = '30d'
TOKEN_LABEL = 'Nullovation City watcher'
RUN_KEY = r'Software\Microsoft\Windows\CurrentVersion\Run'
RUN_NAME = 'Nullovation City T3 watcher'
ACTIVE = {'preparing', 'queued', 'starting', 'running', 'waiting'}


def thread_status(t, pending=None):
    """A thread's state as T3's own window shows it (his task "The Yellow T3 when its running test should look like its
    working too": "its working and not to be interrupted"). T3 lists a thread as waiting both while it waits on you and
    while Claude waits on a command it started in the background, such as the tests; its window says Working for the
    second (read in T3 v0.1.11's code, 19 December 2026). It waits on you only while T3 holds a request for you, a
    question or an approval: the read's pendingRequestCount, so an approval asked while the tests run still waits on
    you. With no count read, a command still pending says Claude waits on it. Returns the status, and whether the
    thread waits on its own run rather than on you (written as bgWait)."""
    st = str(t.get('status') or 'idle')
    if st != 'waiting':
        return st, False
    if pending is None:
        pending = 0 if t.get('pendingBackgroundTasks') else None
    return ('running', True) if pending == 0 else (st, False)


def whole_text(mcp, tid, i):
    """A message's whole text, and whether T3 has more of it still (Talk Without a Task, Round 1, R1a: "The whole message"):
    T3 gives at most 20,000 characters a read, and the rest read again from where it stopped, by its itemId."""
    text, more, at = str(i.get('text') or ''), bool(i.get('textTruncated')), i.get('nextTextOffset')
    while more and len(text) < WHOLE_MAX and i.get('itemId') and isinstance(at, int) and not isinstance(at, bool):
        nxt = mcp.tool('t3_thread_read', {'threadId': tid, 'itemId': i['itemId'], 'textOffset': at, 'maxCharsPerItem': LAST_MAX})
        j = next((x for x in (nxt.get('items', []) if isinstance(nxt, dict) else []) if isinstance(x, dict) and x.get('itemId') == i['itemId']), None)
        if not j or not str(j.get('text') or ''):
            break
        text, more, at = text + str(j['text']), bool(j.get('textTruncated')), j.get('nextTextOffset')
    return text[:WHOLE_MAX], more or len(text) > WHOLE_MAX


def token_path():
    return local_dir() / 't3-watch-token.json'


def watch_log(text):
    try:
        local_dir().mkdir(parents=True, exist_ok=True)
        (local_dir() / 'last-t3-watch.txt').write_text(time.strftime('%Y-%m-%dT%H:%M:%S') + '\n' + text + '\n', encoding='utf-8')
    except Exception:
        pass


def pid_alive(pid):
    """Whether a process still runs: T3's own runtime file can outlive T3."""
    if not isinstance(pid, int) or pid <= 0:
        return False
    if sys.platform != 'win32':
        try:
            os.kill(pid, 0)
            return True
        except Exception:
            return False
    import ctypes
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, pid)                  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    try:
        code = ctypes.c_ulong()
        return bool(k.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259   # STILL_ACTIVE
    finally:
        k.CloseHandle(h)


def t3_server():
    """T3's server while it runs: its address and version, from its own runtime file; None while it is closed."""
    rt = load_json(t3_home() / 'userdata' / 'server-runtime.json')
    if not rt or not isinstance(rt.get('origin'), str) or not rt['origin'].startswith('http://127.0.0.1:'):
        return None
    return rt if pid_alive(rt.get('pid')) else None


def watch_token(force=False):
    """The watcher's read-only key: kept until 2 days before it runs out, a new one asked of T3 otherwise, the old
    one revoked."""
    kept = load_json(token_path()) or {}
    if not force and kept.get('token') and isinstance(kept.get('expiresAt'), str):
        try:
            left = time.mktime(time.strptime(kept['expiresAt'][:19], '%Y-%m-%dT%H:%M:%S')) - time.mktime(time.gmtime())
            if left > 2 * 86400:
                return kept['token']
        except Exception:
            pass
    code, out, err = run_t3(['auth', 'session', 'issue', '--subject', 'mcp-client', '--scope', 'orchestration:read',
                             '--ttl', TOKEN_TTL, '--label', TOKEN_LABEL, '--json'], timeout=60)
    if code != 0:
        raise RuntimeError('T3 gave no key: ' + (err.strip().splitlines() or ['no reason'])[0][:200])
    issued = json.loads(out[out.find('{'):]) if '{' in out else {}
    if not issued.get('token'):
        raise RuntimeError('T3 gave no key back.')
    if kept.get('sessionId') and kept.get('sessionId') != issued.get('sessionId'):
        run_t3(['auth', 'session', 'revoke', str(kept['sessionId'])], timeout=60)
    local_dir().mkdir(parents=True, exist_ok=True)
    token_path().write_text(json.dumps({'sessionId': issued.get('sessionId'), 'token': issued['token'], 'expiresAt': issued.get('expiresAt')}), encoding='utf-8')
    return issued['token']


class Mcp:
    """T3's agent tools at /mcp, as an outside MCP client: no Origin header, the bearer key, one MCP session."""

    def __init__(self, origin, token):
        self.origin = origin.rstrip('/')
        self.url, self.token, self.sid, self.n = self.origin + '/mcp', token, None, 0

    def post(self, body):
        import urllib.request
        req = urllib.request.Request(self.url, data=json.dumps(body).encode('utf-8'), method='POST', headers={
            'Authorization': 'Bearer ' + self.token, 'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream',
            **({'Mcp-Session-Id': self.sid} if self.sid else {})})
        with urllib.request.urlopen(req, timeout=30) as r:
            self.sid = r.headers.get('Mcp-Session-Id') or self.sid
            raw, kind = r.read().decode('utf-8', 'replace'), r.headers.get('Content-Type', '')
        if 'event-stream' in kind:
            datas = [line[5:].strip() for line in raw.splitlines() if line.startswith('data:')]
            raw = datas[-1] if datas else ''
        return json.loads(raw) if raw.strip() else None

    def rpc(self, method, params=None):
        self.n += 1
        got = self.post({'jsonrpc': '2.0', 'id': self.n, 'method': method, **({'params': params} if params is not None else {})})
        if not got or 'error' in got:
            raise RuntimeError('T3 refused ' + method + ': ' + json.dumps((got or {}).get('error'))[:200])
        return got['result']

    def open(self):
        self.sid = None
        self.rpc('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'nullovation-city-watcher', 'version': '1'}})
        self.post({'jsonrpc': '2.0', 'method': 'notifications/initialized'})

    def tool(self, name, args):
        r = self.rpc('tools/call', {'name': name, 'arguments': args})
        text = ''.join(c.get('text', '') for c in r.get('content') or [] if isinstance(c, dict))
        try:
            data = json.loads(text)
        except Exception:
            data = text
        if r.get('isError'):
            raise RuntimeError(name + ': ' + (data.get('message') if isinstance(data, dict) else str(data))[:200])
        return data


def reading(rt):
    """T3's agent tools with the read-only key; one T3 no longer knows is asked for anew."""
    mcp = Mcp(rt['origin'], watch_token())
    try:
        mcp.open()
    except Exception as e:
        if '401' not in str(e):
            raise
        mcp = Mcp(rt['origin'], watch_token(force=True))
        mcp.open()
    return mcp


# ---------- settling a task's threads (0.1.98, "Ticking the task also closes the T3") ----------
# Ticking a task off in the city settles its T3 threads, and reopening it makes them active again. T3 offers this only
# through its agent tools (t3_thread_organize), and lets an agent change a thread only up to the access it was signed in
# with: his threads run in full access, while a key from t3 auth session issue acts at approval-required (checked on
# his PC on 27 November 2026, T3 v0.1.11: "runs in full-access/default, above this caller's approval-required/default
# limit"). So for each batch the watcher signs an agent in at full access through T3's own sign-in for agents (OAuth,
# with PKCE), approved by a short session the t3 command issues as the owner, as T3's window would approve it, and
# revokes both keys after: none that can write is ever kept.
# Cancel on an attack's analysis asks for a thread to be stopped and settled (his task "Analyze Lock state while
# analysing": "the T3 thread will stop and settle if you do"): Claude's turn there is stopped first, as Stop does in T3's
# own window, and the thread settles once that has ended.

ORGANIZE_FILE = 't3-organize.json'            # in AppData: what the city asked, until T3 has done it
ORGANIZE_DAYS = 2                             # an ask older than this is given up
ORGANIZE_RETRY = 30.0                         # seconds before a thread T3 would not settle yet is tried again
STOPPED_RETRY = 3.0                           # and one just stopped, whose turn is ending
ORGANIZE_KEEP = 3600 * 1000                   # results are said in watch.json for an hour
ORGANIZE_LABEL = 'Nullovation City settle'    # the agent signed in; its sign-in session is this, with " sign-in"
SIGN_IN_REDIRECT = 'http://127.0.0.1:9/nullovation-city'   # never opened: T3 hands the code back in its answer
OWNER_SCOPES = ['orchestration:read', 'orchestration:operate', 'settings:write', 'source-control:write', 'access:write']
NOT_YET = ('is still running', 'has a queued message', 'is waiting on an approval or question')   # T3 settles it later
NOTHING_TO_DO = ('is archived', 'thread_not_found', 'was not found', 'not found')                 # gone, or out of the way


def organize_path():
    return local_dir() / ORGANIZE_FILE


def read_organize():
    """The asks waiting, by thread ({ do, at, tried }), and the results of the last hour."""
    d = load_json(organize_path()) or {}
    items = d.get('threads') if isinstance(d.get('threads'), dict) else {}
    items = {k: v for k, v in items.items() if isinstance(k, str) and SLUG.match(k) and isinstance(v, dict) and v.get('do') in ('settle', 'unsettle')}
    done = [r for r in d.get('done') or [] if isinstance(r, dict) and isinstance(r.get('at'), (int, float))]
    return items, done


def write_organize(items, done):
    local_dir().mkdir(parents=True, exist_ok=True)
    out = organize_path()
    tmp = out.with_suffix('.tmp')
    tmp.write_text(json.dumps({'threads': items, 'done': done}), encoding='utf-8')
    os.replace(tmp, out)


def take_organize(folder):
    """The city's asks (t3/organize-<id>.json in the Claude folder), each taken once and merged into the watcher's own
    list in AppData, oldest first, so a thread's latest ask wins. An unsettle for a thread whose settle still waits only
    takes the settle back: it never settled. One named under stop too has Claude's turn stopped first. Returns whether any
    came."""
    try:
        files = sorted((folder / SUB).glob('organize-*.json'))
    except Exception:
        files = []
    asks, now = [], time.time() * 1000
    for f in files:
        d = load_json(f)
        try:
            f.unlink()
        except Exception:
            continue
        at = d.get('at') if d else None
        if not d or d.get('app') != APP or d.get('kind') != 't3-organize' or not isinstance(at, (int, float)) or abs(now - at) > ORGANIZE_DAYS * 86400000:
            watch_log('Left out ' + f.name + ': not an ask Nullovation City wrote, or too old.')
            continue
        stops = d.get('stop') if isinstance(d.get('stop'), list) else []
        for do in ('settle', 'unsettle'):
            ids = d.get(do)
            for tid in (ids[:40] if isinstance(ids, list) else []):
                if isinstance(tid, str) and SLUG.match(tid):
                    asks.append((at, do, tid, do == 'settle' and tid in stops))
    if not asks:
        return False
    items, done = read_organize()
    for at, do, tid, stop in sorted(asks):
        had = items.get(tid)
        if had and had.get('at', 0) > at:
            continue
        if do == 'unsettle' and had and had.get('do') == 'settle':
            del items[tid]
        else:
            items[tid] = {'do': do, 'at': at, **({'stop': True} if stop else {})}
    write_organize(items, done)
    return True


def http_json(origin, method, path, body=None, token=None, form=False):
    """One request to T3's server, with no Origin header, as an outside client; its answer, or an error."""
    import urllib.request, urllib.error
    headers = {'Accept': 'application/json'}
    data = None
    if body is not None:
        data = urllib.parse.urlencode(body).encode() if form else json.dumps(body).encode()
        headers['Content-Type'] = 'application/x-www-form-urlencoded' if form else 'application/json'
    if token:
        headers['Authorization'] = 'Bearer ' + token
    try:
        with urllib.request.urlopen(urllib.request.Request(origin.rstrip('/') + path, data=data, method=method, headers=headers), timeout=30) as r:
            raw = r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        raise RuntimeError('T3 refused ' + path + ' (' + str(e.code) + '): ' + e.read().decode('utf-8', 'replace')[:200])
    return json.loads(raw) if raw.strip() else {}


def sign_in(origin, owner, label=ORGANIZE_LABEL):
    """An agent signed in at full access through T3's sign-in for agents, approved by the owner's session: its key."""
    meta = http_json(origin, 'GET', '/.well-known/oauth-protected-resource/mcp')
    resource = meta.get('resource') or origin.rstrip('/') + '/mcp'
    client = http_json(origin, 'POST', '/oauth/mcp/register', {'client_name': label, 'redirect_uris': [SIGN_IN_REDIRECT], 'token_endpoint_auth_method': 'none'})
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
    asked = {'response_type': 'code', 'client_id': client.get('client_id', ''), 'redirect_uri': SIGN_IN_REDIRECT, 'code_challenge': challenge,
             'code_challenge_method': 'S256', 'state': secrets.token_urlsafe(8), 'resource': resource}
    details = http_json(origin, 'POST', '/oauth/mcp/approval', asked, token=owner)
    if not details.get('csrfToken'):
        raise RuntimeError('T3 would not let the watcher approve its own sign-in.')
    decided = http_json(origin, 'POST', '/oauth/mcp/decision', {'authorization': asked, 'decision': {'_tag': 'browser-session', 'access': 'full-access', 'csrfToken': details['csrfToken']}}, token=owner)
    q = urllib.parse.parse_qs(urllib.parse.urlparse(str(decided.get('redirectTo') or '')).query)
    if not q.get('code'):
        raise RuntimeError('T3 gave no sign-in code: ' + (q.get('error_description') or q.get('error') or ['no reason'])[0][:200])
    got = http_json(origin, 'POST', '/oauth/mcp/token', {'grant_type': 'authorization_code', 'code': q['code'][0], 'redirect_uri': SIGN_IN_REDIRECT,
                                                         'client_id': asked['client_id'], 'code_verifier': verifier, 'resource': resource}, form=True)
    if not got.get('access_token'):
        raise RuntimeError('T3 gave no key for the sign-in.')
    return got['access_token']


def revoke_keys(label, all_of=False):
    """Every session made under this label, and any a run that broke off left behind over ten minutes ago: found by their
    labels. all_of: every one of them, whenever it was made (the setup taken out)."""
    code, out, _ = run_t3(['auth', 'session', 'list', '--json'], timeout=60)
    try:
        sessions = json.loads(out[out.find('['):]) if code == 0 and '[' in out else []
    except Exception:
        sessions = []
    ours, old = {label, label + ' sign-in'}, time.time() * 1000 - 600000
    for s in sessions if isinstance(sessions, list) else []:
        if not isinstance(s, dict) or not s.get('sessionId'):
            continue
        name = str((s.get('client') or {}).get('label') or '')
        left = name.startswith((ORGANIZE_LABEL, REPLY_LABEL)) and (all_of or 0 < iso_ms(s.get('issuedAt')) < old)
        if name in ours or left:
            run_t3(['auth', 'session', 'revoke', str(s['sessionId'])], timeout=60)


def full_access(origin, call, label=ORGANIZE_LABEL):
    """Runs call(mcp) as an agent signed in at full access for this batch only; both keys revoked after, whatever
    happens. The label names its sessions, so two at once never take each other's away."""
    code, out, err = run_t3(['auth', 'session', 'issue'] + [x for s in OWNER_SCOPES for x in ('--scope', s)]
                            + ['--ttl', '5m', '--label', label + ' sign-in', '--json'], timeout=60)
    try:
        owner = json.loads(out[out.find('{'):]) if code == 0 and '{' in out else {}
    except Exception:
        owner = {}
    if not owner.get('token'):
        raise RuntimeError(plain_error(code, err, 'give the watcher a key'))
    try:
        mcp = Mcp(origin, sign_in(origin, owner['token'], label))
        mcp.open()
        return call(mcp)
    finally:
        if owner.get('sessionId'):
            run_t3(['auth', 'session', 'revoke', str(owner['sessionId'])], timeout=60)
        revoke_keys(label)


# ---------- an attack (1.0.0, The New Attack System; docs/attack-plan.md) ----------
# Many tasks of one building at once. The helper starts each task's T3 thread in its own copy of the building's folder,
# on its own branch (T3 makes the copy, a git worktree, in ~/.t3/worktrees), and hands the attack to the watcher, which
# keeps it in AppData, never in the Claude folder, which a web page can read. Claude says how each task ended in a small
# result file in the Claude folder (t3/attack-<id>/task-<key>.json); that only ever starts a check, never a command:
# a task is done once its thread's turn has ended, the file says done, and git shows commits on its branch. The watcher
# puts done tasks in line in the order they finish and sends one merge at a time into the attack's merge thread, in the
# building's folder itself, the next only once Claude says the last is merged and git shows its commit on the branch the
# attack merges into; a commit that credits Claude is sent back to be fixed. Once every task is merged it asks Claude to
# finish: the full tests, then the push. Every prompt the watcher sends is its own words with names it checked; nothing
# a file says is ever passed on as a prompt.
# Several run at once since 1.0.25 (his task "Run several attacks at once, each on its own building"), never two in one
# folder, which both would merge into: each has its own merge conversation, line, full tests and push, so one that is
# stuck holds back only itself.

ATTACK_FILE = 't3-attacks.json'               # in AppData: the attacks the watcher runs
ATTACK_KEEP = 14 * 86400 * 1000               # a finished attack is said in watch.json for two weeks: the city may be closed as it ends
ATTACK_GRACE = 20000                          # ms after a prompt before a thread not at work counts as having handed back
ATTACK_TASKS = 20                             # the most tasks one ask starts
CHECK_STALE = 120000                          # ms: the city's folder check is answered while it is this fresh
CHECK_EVERY = 5.0                             # seconds between two checks of the same folder
BRANCH = re.compile(r'^attack/[a-z0-9][a-z0-9-]{0,70}$')
TASK_KEY = re.compile(r'^[A-Za-z0-9_-]{1,40}$')
SHA = re.compile(r'^[0-9a-f]{7,40}$')
FAILED = {'failed', 'interrupted', 'cancelled', 'rolled_back'}
BASE = re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_./-]{0,119}$')   # a branch an attack merges into, as the city names it
STOP_WAIT = 60000                             # ms T3 is given to stop a task's turn before it is let go of anyway: it works only in its own copy
COMMIT_LOG = 200                              # the most new commits looked at for a commit message
TICK_WAIT = 15000                             # ms a task that waits on you is ticked off before the attack lets go of it: the tick's Undo is over by then
LEFT_EVERY = 20.0                             # seconds between two looks at the same branch left behind
ENDED = ('merged', 'failed', 'let')           # the states of a task the attack no longer waits for
TESTS = re.compile(r'\b(tests?|testing|passes)\b', re.I)   # a command of Claude's that is its tests, by its words for it, as the city's tiles tell it
AWAY = 5 * 60000                              # ms between two looks past which the PC, or this watcher, was off: nothing is known of what ran
TRACK_MOST = 400                              # the most stretches kept of one task: past that, those under a minute go


def track_kind(run, x, now):
    """What a task is at, for its track: w Claude at work, t its tests, h waiting for you, l waiting its turn, r reviewed by a
    second Claude, m merging, u out of usage. '' once it is over, and None where its track stays as it is. An attack from
    before 1.2.17 also has y, tried with what was merged: its track keeps it."""
    state, m = x['state'], run.get('merge') or {}
    held = lambda y: 'u' if (y.get('back') or 0) > now else 'h'
    if state in ENDED:
        return ''
    if state == 'merging':
        return {'asks': 'h', 'stuck': 'h', 'ready': 'h', 'stopped': held(m)}.get(m.get('state'), 'm')
    if state in ('background', 'fixing'):
        return 't' if TESTS.search(str(x.get('why') or '')) else 'w'
    if state == 'stopped':
        return held(x)
    return {'working': 'w', 'done': 'l', 'reviewing': 'r', 'round': 'h', 'waiting': 'h', 'idle': 'h', 'clash': 'h'}.get(state)


def finish_kind(run, now):
    """The same for an attack's last step: f the full tests, then the push."""
    f = run.get('finish') or {}
    if run.get('state') == 'back':                # its branch came back: tested again only while a task is taken out
        return 'f' if (run['one'].get('act') or {}).get('state') == 'working' else ''
    if run.get('state') == 'finished' or f.get('state') in ('pushed', 'committed'):
        return ''
    if not f.get('sent'):
        return None
    return {'asks': 'h', 'stuck': 'h', 'held': 'h', 'review': 'r', 'fixing': 'w', 'stopped': 'u' if (f.get('back') or 0) > now else 'h'}.get(f.get('state'), 'f')


def put_track(x, kind, since, now, closed, away):
    """One look's word on a track, kept as [kind, from] for each stretch. While T3 is closed nothing runs ('-'), and nothing is
    known of the time the PC was off (away: when it was last looked at); what waits for you waits all the same."""
    had = x.get('track')
    if kind is None or (not had and (not kind or closed)):
        return
    if not had:
        x['track'] = [[kind, since if since and now - since <= AWAY else now]]
        return
    last = had[-1]
    if away and last[0] not in ('h', '-', '') and away >= last[1]:
        had.append(['-', away])
    if closed and kind:
        kind = 'h' if last[0] == 'h' else '-'
    if had[-1][0] != kind:
        had.append([kind, now])
    if len(had) > TRACK_MOST:
        x['track'] = [e for i, e in enumerate(had) if i in (0, len(had) - 1) or had[i + 1][1] - e[1] >= 60000]


def track_words(x):
    """A track as the city reads and keeps it: when it began, and its stretches, each its letter and its seconds ("w1860 t780
    m1680"). The one it is at has none, so nothing is written anew while it lasts."""
    had = x.get('track')
    if not had:
        return {}
    at, out = had[0][1], []
    secs = lambda t: round((t - at) / 1000)
    for i, (kind, since) in enumerate(had):
        if i < len(had) - 1:
            out.append((kind or '-') + str(secs(had[i + 1][1]) - secs(since)))
        elif kind:
            out.append(kind)
    return {'track': {'at': at, 's': ' '.join(out)}}


def awaited(t):
    """What a waiting thread waits on of its own: the background commands its turn called T3 to wait for
    (pendingBackgroundTasks, awaited), each by Claude's own words for it, such as "Run the passes the change needs". T3
    shows such a thread as waiting, as it shows one waiting on you; it is at work (his note: "it shows waiting on you
    while its running test ... I should know that it is running tests")."""
    if not isinstance(t, dict) or t.get('status') != 'waiting':
        return []
    return [str(x.get('description') or x.get('kind') or 'a command')[:160] for x in (t.get('pendingBackgroundTasks') or [])
            if isinstance(x, dict) and x.get('awaited')][:3]


GO_STALE = 600000                             # ms: an ask to carry on older than this is left out (1.0.20)
HANDED = ('round', 'waiting', 'idle', 'stopped', 'clash')   # the states of a task whose turn is over: it waits on something
OLD_BY = 5000                                 # ms: a word this much older than a thread's return to work is its last turn's
CLEAN_EVERY = 5000                            # ms between two looks at a stuck merge's folder
MERGE_KEY = 'merge'                           # the attack's merges, as an ask to change a model names them (1.0.23)
REVIEW_KEY = 'review'                         # and its reviews (1.0.24)
WHOLE_KEY = 'whole'                           # a review of everything a wave merged, or the whole attack, together
FOLLOWING = 20                                # the most waves one ask carries to start by themselves
PICTURE_MAX = 12 * 1024 * 1024                # bytes: a review's picture larger than this is left out
ROUNDS = 'wizard-rounds'                      # in the Claude folder: the rounds, each with its answers as they come
ROUND_FILE = re.compile(r'^[^\\/:*?"<>|\x00-\x1f]{1,160}\.json$')
ANSWER_WAIT = 60000                           # ms after the last answer to a round before Claude goes on with it
FINISH_KEY = 'finish'                         # the attack's last step, as an ask to carry on names it
LEAVE_WAIT = 60000                            # ms: nothing is answered for you in the first minute after you left, nor in a question's first
LEAVE_MOST = 6                                # times one task, or one merge, is told to go on without you; after that it waits for you
LEAVE_LABEL = 'Nullovation City leader'       # the agent signed in to answer a question for you
RECOMMENDED = re.compile(r'\s*\(recommended\)\s*$', re.I)        # how Claude marks the choice it recommends
MOCK_READY = re.compile(r'^\s*The mock is ready\b', re.I)         # a look to say yes to: yours, always
ONE_DOES = ('try', 'home', 'out', 'keep', 'throw')   # what the city asks of an attack whose branch came back (t3/one-<id>.json)
ONE_POOL = 120                                # the most open tasks a leader picks from
ONE_MOST = 6                                  # and takes, unless the city names another number
PICK_FILE = 'pick.json'                       # what the leader took, in the attack's results folder
PICK_KEY = 'pick'                             # its reading, as an ask to carry on names it
RUSH_MOST = 3                                 # times a rushed attack has what stopped carry on by itself, before it comes back without it
RUSH_REST = 60000                             # ms something stands still before that
DROP_EVERY = 60000                            # ms between two tries to take away a copy a program still holds
DROP_FOR = 3600000                            # and for how long
REMOVE_WAIT = 600                             # seconds git has to take a copy away: one cut short is left half there
COPIES_FILE = 't3-copies.json'                # in AppData: the merged tasks, whose copies went, known here long after their attack is forgotten
COPIES_MOST = 1000                            # the newest kept
COPY_EVERY = 60000                            # ms between two looks for a copy that came back
COPY_REST = 600000                            # ms its conversation is quiet before it goes, so a second question still finds it
REPORT_ROWS = 2                               # the most decisions one task puts in the report
LIMIT_LEFT = re.compile(r'\bresets? in\s+(?:(\d+)\s*d\w*\s*)?(?:(\d+)\s*h\w*\s*)?(?:(\d+)\s*m\w*)?', re.I)


def limit_back(text, at):
    """When the usage is back, in ms, from T3's notice ("... until the 5-hour limit resets in 4h 8m") and its time; None
    when it says none."""
    m = LIMIT_LEFT.search(str(text or ''))
    if not m or not at or not any(m.groups()):
        return None
    d, h, mi = (int(x or 0) for x in m.groups())
    return at + ((d * 24 + h) * 60 + mi) * 60000


def resumes_limited():
    """Whether T3 goes on by itself with a thread its usage limit stopped, once the usage is back: its own setting,
    Resume after usage limits (Settings, Threads), off until it is turned on."""
    d = load_json(t3_home() / 'userdata' / 'settings.json')
    return isinstance(d, dict) and d.get('autoResumeLimitedThreads') is True


CREDIT = re.compile(r'co-authored-by:[^\n]*(claude|anthropic)|generated with \[?claude|noreply@anthropic\.com', re.I)


def attacks_path():
    return local_dir() / ATTACK_FILE


def read_attacks():
    d = load_json(attacks_path()) or {}
    runs = d.get('attacks') if isinstance(d.get('attacks'), dict) else {}
    return {k: v for k, v in runs.items() if isinstance(k, str) and TASK_KEY.match(k) and isinstance(v, dict) and isinstance(v.get('tasks'), dict)}


def write_attacks(runs):
    local_dir().mkdir(parents=True, exist_ok=True)
    out = attacks_path()
    tmp = out.with_suffix('.tmp')
    tmp.write_text(json.dumps({'attacks': runs}), encoding='utf-8')
    os.replace(tmp, out)


@contextlib.contextmanager
def alone(name):
    """A file of the watcher's in AppData, held by this program for the moment it changes it."""
    local_dir().mkdir(parents=True, exist_ok=True)
    with open(local_dir() / (name + '.lock'), 'a+') as lock:
        held = False
        try:
            if sys.platform == 'win32':
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            held = True
        except OSError:
            watch_log('Another program held ' + name + ' for long: written without waiting for it.')
        try:
            yield
        finally:
            if held and sys.platform == 'win32':
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def keep_attacks(change):
    """The attacks' file changed in one go (1.0.25). The helper that starts an attack and the watcher that moves the others
    along are two programs, each at its own for a minute or more, and either would write over what the other did
    meanwhile. So each reads the file again at the end, puts in what is its own, and leaves the rest as it finds it. The
    lock is held for that moment only, and goes with the program that holds it."""
    with alone('t3-attacks'):
        runs = read_attacks()
        change(runs)
        write_attacks(runs)


def take_in(run, other):
    """Tasks that joined an attack in another program's copy of it, put into this one, which is right about the rest. One
    that joined as the attack was finishing opens it again: it is finished once that task is in too. And the waves to
    come, when the city changed them there since (thenAt)."""
    if other.get('thenAt', 0) > run.get('thenAt', 0):
        run.pop('then', None)
        run.update({k: other[k] for k in ('then', 'thenAt') if k in other})
    came = [k for k in other.get('order') or [] if k in other['tasks'] and (k not in run['tasks'] or (run['tasks'][k]['state'] == 'failed' and other['tasks'][k]['state'] != 'failed'))]
    for k in came:
        run['tasks'][k] = other['tasks'][k]
        if k in other.get('unpicked', []) and k not in run.get('unpicked', []):
            run.setdefault('unpicked', []).append(k)
        if k not in run['order']:
            run['order'].append(k)
    if run.get('state') in ('finishing', 'finished') and not run.get('stopped') and any(run['tasks'][k]['state'] != 'failed' for k in came):
        run.update({'state': 'running', 'finish': {}})
        for k in ('ended', 'pushed', 'tidied'):   # its merge conversation is at work again, and settles again after
            run.pop(k, None)


def home_of(run):
    """The building's own folder and the branch it is on. A one-click attack merges in a copy of its own, on a branch of
    its own (run's folder and base), and keeps where the building is as its home; any other attack merges right there."""
    return run.get('home') or run


def running_in(runs, folder):
    """The attack that works in a folder now, or None: two there would merge into each other (1.0.25)."""
    return next((r for r in runs.values() if r.get('state') != 'finished' and same_path(home_of(r).get('folder'), folder)), None)


def git_command():
    found = shutil.which('git')
    if found:
        return found
    for c in (r'C:\Program Files\Git\cmd\git.exe', r'C:\Program Files\Git\bin\git.exe'):
        if os.path.exists(c):
            return c
    return None


def git(folder, *args, timeout=60, index=''):
    """(exit code, what it printed, its errors), git run in a folder with no window; a repository's own file monitor is
    never started, since a check runs in folders the city names. index: a file git uses in place of the folder's own index."""
    exe = git_command()
    if not exe:
        return None, '', 'git was not found on this PC'
    try:
        r = subprocess.run([exe, '-C', str(folder), '-c', 'core.fsmonitor=false'] + list(args), capture_output=True, timeout=timeout,
                           creationflags=NO_WINDOW if sys.platform == 'win32' else 0, **({'env': {**os.environ, 'GIT_INDEX_FILE': str(index)}} if index else {}))
    except Exception as e:
        return None, '', str(e)
    return r.returncode, r.stdout.decode('utf-8', 'replace').strip(), r.stderr.decode('utf-8', 'replace').strip()


def same_path(a, b):
    k = lambda p: os.path.normcase(os.path.normpath(str(p or '')))
    return bool(a) and bool(b) and k(a) == k(b)


def last_of(run, pushed):
    """The newest commit's Summary on the branch an attack pushed, so the city's rocket names its version, a fix made
    at the finish included. Its own field: a run's head is where the attack started."""
    if not pushed:
        return {}
    code, summary, _ = git(home_of(run)['folder'], 'log', '-1', '--format=%s', home_of(run)['base'])
    return {'last': summary[:200]} if code == 0 and summary else {}


def folder_state(folder):
    """What an attack needs of a building's folder: its own git repository, a commit, a branch and no merge half way. Files
    not committed there are counted and hold nothing (Attack UX: Methodical, Round 1, A1: "Start anyway"): every task works
    in a copy made from the last commit, and a merge leaves them alone."""
    if not os.path.isdir(folder):
        return {'ok': False, 'why': 'Its folder was not found on this PC.'}
    code, top, _ = git(folder, 'rev-parse', '--show-toplevel')
    if code is None:
        return {'ok': False, 'why': 'git was not found on this PC.'}
    if code != 0:
        return {'ok': False, 'git': False, 'why': 'Its folder has no git.'}
    if not same_path(top, folder):
        return {'ok': False, 'git': True, 'why': 'Its folder is inside a git repository: link the repository\'s own folder, ' + os.path.normpath(top) + '.'}
    code, head, _ = git(folder, 'rev-parse', '--verify', '-q', 'HEAD')
    if code != 0 or not head:
        return {'ok': False, 'git': True, 'why': 'Its folder\'s git has no commits yet.'}
    code, branch, _ = git(folder, 'symbolic-ref', '--short', '-q', 'HEAD')
    if code != 0 or not branch:
        return {'ok': False, 'git': True, 'why': 'Its folder is not on a branch.'}
    code, st, _ = git(folder, 'status', '--porcelain', '--untracked-files=no')
    dirty = len([x for x in st.splitlines() if x.strip()]) if code == 0 else 0
    out = {'ok': True, 'git': True, 'branch': branch, 'head': head, 'dirty': dirty}
    if dirty and (git(folder, 'ls-files', '--unmerged')[1].strip() or any(git(folder, 'rev-parse', '-q', '--verify', x)[0] == 0 for x in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD'))):
        out.update({'ok': False, 'why': 'Its folder is in the middle of a merge: finish it, or undo it, first.'})
    return out


def uncommitted(folder):
    """The files a folder holds changed and not committed, staged, deleted and new ones too, as git names them."""
    names = set()
    for args in (('diff', '--name-only', '--no-renames', '-z', 'HEAD'), ('ls-files', '--others', '--exclude-standard', '-z')):
        code, out, _ = git(folder, *args)
        names |= {x for x in out.split('\0') if x} if code == 0 else set()
    return names


HELD_MOST = 200                                # the most files looked at after a switch, for ones another program held


def switch_whole(folder, to, back, words):
    """The user's own folder from the branch it is on (back) to another one, all of it or none. A file another program has
    open, as Unity or an editor does, is one git cannot replace: it switches all the same, says that went well, and leaves
    that file as it was, which from then on looks like a change of the user's. Such a switch is taken back. Nothing is ever
    thrown away: a file left behind is told by holding exactly what it held before, and is not touched. Returns why the
    folder did not go, for the user, or ''; words is what the two branches are to them, (to, back)."""
    some = lambda names: ', '.join(names[:2]) + (' and ' + str(len(names) - 2) + ' more' if len(names) > 2 else '')
    had = uncommitted(folder)
    code, _, err = git(folder, 'switch', to, timeout=600)
    if code != 0 and git(folder, 'symbolic-ref', '--short', '-q', 'HEAD')[1] != to:
        own = [x for x in sorted(had)[:HELD_MOST] if git(folder, 'rev-parse', '-q', '--verify', to + ':' + x)[0] == 0]
        if own:                                   # a new file of theirs, by the name of one there
            return ('A new file in your folder has the name of one' if len(own) == 1 else str(len(own)) + ' new files in your folder have the names of some') + ' on ' + words[0] + ': ' + some(own) \
                + '. Move ' + ('it' if len(own) == 1 else 'them') + ' away, then press again.'
        return 'git would not switch your folder: ' + (plain(err, 240) or 'it gave no reason.')

    def as_it_was(name):
        now = git(folder, 'hash-object', '--', name)[1]
        return bool(now) and now == git(folder, 'rev-parse', '-q', '--verify', back + ':' + name)[1]
    held = [x for x in sorted(uncommitted(folder) - had)[:HELD_MOST] if as_it_was(x)]
    if not held:
        return ''
    for i in range(0, len(held), 50):             # told that they are as on the other branch, git leaves them be on the way back
        git(folder, 'add', '-f', '--', *held[i:i + 50])
    git(folder, 'switch', back, timeout=600)
    n = len(held)
    return (('1 file in your folder is' if n == 1 else str(n) + ' files in your folder are') + ' open in another program, so your folder stayed on ' + words[1] + ': ' + some(held)
            + '. Close ' + ('it' if n == 1 else 'them') + ' there, then press again.')


def branch_files(folder, base, branch):
    """The files a branch changed since it left the base."""
    code, out, _ = git(folder, 'diff', '--name-only', '--no-renames', '-z', base + '...refs/heads/' + branch)
    return {x for x in out.split('\0') if x} if code == 0 else set()


def commit_made(folder, summary, files, since):
    """Whether a commit message Claude sent is in git already, made by hand or in the chat (Commits You Made Yourself,
    Round 1): {'id', 'summary', 'branch'}, else None. A commit made since the message was written counts when it has the
    message's Summary, on any branch here; else when the new commits on the folder's branch hold every file the message
    names, since a commit made by hand may have words of its own. A file changed again since is later work: until 1.0.45
    it kept the message on the card, and in a folder where work goes on that was most of them. Files that are only clean
    do not count: undoing the work is not committing it. It reads git and changes nothing."""
    code, top, _ = git(folder, 'rev-parse', '--show-toplevel')
    if code != 0 or not top:
        return None
    words = lambda s: re.sub(r'\s+', ' ', str(s or '')).strip().rstrip('.').casefold()

    def new(*args):
        code, out, _ = git(top, '-c', 'core.quotepath=false', 'log', '--since=@%d' % since, '-n', str(COMMIT_LOG), '--format=%x1e%H%x1f%ct%x1f%s', *args)
        got = []
        for one in out.split('\x1e') if code == 0 else []:
            head, *names = one.strip('\n').split('\n')
            part = head.split('\x1f')
            if len(part) == 3 and SHA.match(part[0]) and part[1].isdigit() and int(part[1]) >= since:
                got.append({'id': part[0], 'summary': part[2].strip()[:200], 'files': [n for n in names if n]})
        return got

    hit = next((c for c in new('HEAD', '--branches') if words(c['summary']) == words(summary)), None)
    if not hit and files:
        mine = new('HEAD', '--diff-merges=first-parent', '--name-only')
        holds = lambda c, f: any(n == f or n.startswith(f.rstrip('/') + '/') for n in c['files'])
        if mine and all(any(holds(c, f) for c in mine) for f in files):
            hit = max(mine, key=lambda c: sum(holds(c, f) for f in files))   # the newest of those that hold the most of it
    if not hit:
        return None
    here = git(top, 'symbolic-ref', '--short', '-q', 'HEAD')[1]
    on = git(top, 'branch', '--contains', hit['id'], '--format=%(refname:short)')[1].split('\n')
    return {'id': hit['id'], 'summary': hit['summary'], 'branch': here if here in on else on[0]}


def read_agent(d, whose):
    """The agent, model and effort an ask names, checked: (agent, None) or (None, why). With none named, all empty: T3's
    default, or the attack's own."""
    provider, model, effort = d.get('provider') or '', d.get('model') or '', d.get('effort') or ''
    if bool(provider) != bool(model) or (provider and not (SLUG.match(str(provider)) and SLUG.match(str(model)))):
        return None, whose + ' names an agent T3 would not know.'
    if effort and (not provider or effort not in EFFORTS):
        return None, whose + ' names an effort T3 would not know.'
    return {'provider': str(provider), 'model': str(model), 'effort': effort, **({'ultracode': True} if provider and d.get('ultracode') is True else {})}, None


def read_attack_tasks(raw, branches, most=ATTACK_TASKS):
    """An attack's tasks as the city wrote them, checked: (tasks, None) or (None, why). branches: those named already."""
    tasks, keys = [], set()
    for t in raw if isinstance(raw, list) else []:
        if not isinstance(t, dict):
            continue
        key, branch, thread, message = t.get('key'), t.get('branch'), t.get('thread') or '', t.get('message')
        if not (isinstance(key, str) and TASK_KEY.match(key)) or key in keys:
            return None, 'A task in the attack has no name the helper would take.'
        if not (isinstance(branch, str) and BRANCH.match(branch)) or branch in branches:
            return None, 'A task in the attack names a branch git would not take: ' + str(branch)[:80]
        if thread and not (isinstance(thread, str) and SLUG.match(thread)):
            return None, 'A task in the attack names a thread T3 would not know.'
        left = t.get('left') or ''                # the branch an earlier attack left its work on (1.0.21)
        if left and not (isinstance(left, str) and BRANCH.match(left)):
            return None, 'A task in the attack names a branch git would not take: ' + str(left)[:80]
        if not isinstance(message, str) or not message.strip() or len(message) > 120000:
            return None, 'A task in the attack has no copy in it.'
        agent, why = read_agent(t, 'A task in the attack')
        if why:
            return None, why
        ident = t.get('id')                       # the city's own name for the task, and the tasks it waits for
        after = [x for x in t['after'] if isinstance(x, str) and TASK_KEY.match(x)][:10] if isinstance(t.get('after'), list) else []
        keys.add(key)
        branches.add(branch)
        title = re.sub(r'\s+', ' ', t.get('title') if isinstance(t.get('title'), str) else '').strip()[:200] or 'A task'
        tasks.append({'key': key, 'branch': branch, 'thread': thread, 'left': left, 'message': message, 'title': title, 'kind': 'think' if t.get('kind') == 'think' else 'build',
                      **({'look': False} if t.get('look') is False else {}),        # Extra review, but not for this one
                      **({'id': ident} if isinstance(ident, str) and TASK_KEY.match(ident) else {}), **({'after': after} if after else {}),
                      **({'agent': agent} if agent['provider'] else {})})
    if not tasks or len(tasks) > most:
        return None, 'The attack has no task in it.' if not tasks else 'An attack starts at most ' + str(most) + ' tasks at once.'
    return tasks, None


def read_one(d):
    """Take it from here, as the city wrote it (his task "The one-click-attack"): which kind, the branch all of it goes on,
    the most tasks it takes, what its leader reads, and the models it may pick. (None, None) for any other attack."""
    o = d.get('one')
    if not isinstance(o, dict):
        return None, None
    if o.get('kind') not in ('normal', 'rushed') or not (isinstance(o.get('branch'), str) and BRANCH.match(o['branch'])):
        return None, 'The attack names no kind, or a branch git would not take.'
    if not isinstance(o.get('read'), str) or not o['read'].strip() or len(o['read']) > 120000:
        return None, 'The attack has nothing in it for its leader to read.'
    models = [{'provider': m['provider'], 'model': m['model'], 'efforts': [e for e in m['efforts'] if e in EFFORTS] if isinstance(m.get('efforts'), list) else []}
              for m in (o['models'] if isinstance(o.get('models'), list) else []) if isinstance(m, dict) and all(isinstance(m.get(k), str) and SLUG.match(m[k]) for k in ('provider', 'model'))]
    most = o['most'] if isinstance(o.get('most'), int) and not isinstance(o.get('most'), bool) else ONE_MOST
    return {'kind': o['kind'], 'branch': o['branch'], 'read': o['read'], 'most': min(max(most, 1), ATTACK_TASKS), 'models': models[:30]}, None


WHOLES = ('wave', 'final')                     # what a review of everything together looks at: this wave, or the attack from its start


def read_attack_ask(d, ident):
    """The attack as the city wrote it, checked; (ask, None) or (None, why)."""
    if not d or d.get('app') != APP or d.get('kind') != 't3-attack' or d.get('id') != ident:
        return None, 'The attack is not one Nullovation City wrote.'
    at = d.get('at')
    if not isinstance(at, (int, float)) or abs(time.time() * 1000 - at) > MAX_AGE * 1000:
        return None, 'The attack is too old to start: start it again from the city.'
    attack = d.get('attack')
    if not (isinstance(attack, str) and TASK_KEY.match(attack)):
        return None, 'The attack has no name the helper would take.'
    where = d.get('folder')
    if not isinstance(where, str) or not os.path.isabs(where) or not os.path.isdir(where):
        return None, 'The building\'s folder was not found on this PC: ' + str(where)
    agent, why = read_agent(d, 'The attack')
    merge, mwhy = read_agent(d['merge'] if isinstance(d.get('merge'), dict) else {}, 'The attack\'s merge conversation')
    reviewer, rwhy = read_agent(d['reviewer'] if isinstance(d.get('reviewer'), dict) else {}, 'The attack\'s review')
    if why or mwhy or rwhy:
        return None, why or mwhy or rwhy
    waves = d.get('do') == 'waves'                # only the waves to come of one that runs: it starts nothing
    one, why = read_one(d)
    if why:
        return None, why
    branches, tasks = {one['branch']} if one else set(), []
    if not waves:                                 # for a leader who picks, every task it may take
        tasks, why = read_attack_tasks(d.get('tasks'), branches, ONE_POOL if one else ATTACK_TASKS)
        if why:
            return None, why
    then, names = [], {attack}                    # the waves that start by themselves after it (1.0.23)
    for g in (d['then'] if isinstance(d.get('then'), list) else [])[:FOLLOWING]:
        name = g.get('attack') if isinstance(g, dict) else None
        if not (isinstance(name, str) and TASK_KEY.match(name)) or name in names:
            return None, 'A wave after the attack has no name the helper would take.'
        after, why = read_attack_tasks(g.get('tasks'), branches)
        if why:
            return None, why
        names.add(name)
        then.append({'attack': name, 'tasks': after, **({'whole': g['whole']} if g.get('whole') in WHOLES else {})})
    project = re.sub(r'\s+', ' ', d.get('project') if isinstance(d.get('project'), str) else '').strip()[:120] or 'its building'
    return {'attack': attack, 'at': int(at), 'do': 'waves' if waves else 'start', 'folder': where, **agent, 'project': project, 'tasks': tasks, 'merge': merge if merge['provider'] else None, 'then': then,
            'review': d.get('review') is True, 'reviewer': reviewer if reviewer['provider'] else None, 'readFirst': d.get('readFirst') is True, 'one': one,
            **({'whole': d['whole']} if d.get('whole') in WHOLES else {}), **({'since': d['since']} if isinstance(d.get('since'), str) and TASK_KEY.match(d['since']) else {})}, None


def results_dir(claude, attack):
    return claude / SUB / ('attack-' + attack)


def copies_in(folder):
    """A folder's copies, its git worktrees: [[its path, the branch it is on, '' for none]]."""
    code, out, _ = git(folder, 'worktree', 'list', '--porcelain')
    got = []
    for line in out.splitlines() if code == 0 else []:
        if line.startswith('worktree '):
            got.append([line[9:].strip(), ''])
        elif line.startswith('branch refs/heads/') and got:
            got[-1][1] = line[18:].strip()
    return [x for x in got if not same_path(x[0], folder)]


def copy_of(folder, branch):
    """Where a branch's own copy of the folder is, or None."""
    return next((path for path, on in copies_in(folder) if on == branch), None)


def remove_copy(folder, path, force=True):
    """git takes a copy of the folder away: (its exit code, its errors). Long paths on, since Windows stops git at 260
    characters, and a folder Unity had worked in then stayed, half deleted. Without force git refuses one that holds files
    never committed."""
    code, _, err = git(folder, '-c', 'core.longpaths=true', 'worktree', 'remove', *(['--force'] if force else []), path, timeout=REMOVE_WAIT)
    return code, err


def elsewhere(folder, sha):
    """Whether a commit is on a branch that is no attack's, here or on GitHub: an attack's own branches go."""
    code, out, _ = git(folder, 'for-each-ref', '--contains', sha, '--format=%(refname)', 'refs/heads', 'refs/remotes')
    return code == 0 and any(not ref.startswith('refs/heads/attack/') for ref in out.split())


def in_use(path):
    """Whether a program has a folder open, or a file in it: Windows then refuses to rename it, to its own name too, which
    moves nothing."""
    try:
        os.rename(path, path)
        return False
    except OSError:
        return True


def holds(folder, branch, sha):
    """Whether a branch has a commit in it."""
    return git(folder, 'merge-base', '--is-ancestor', sha, 'refs/heads/' + branch)[0] == 0


def branch_work(folder, branch, base):
    """What waits on one of an attack's branches (1.0.21): { there, work, changes, path, sure }, work its commits past the
    branch the attack merged into and the files its own copy of the folder holds uncommitted; sure when git answered all of
    it, the copy's files too. None when the folder's git cannot say."""
    if git(folder, 'rev-parse', '--verify', '-q', 'refs/heads/' + base)[0] != 0:
        return None
    found = git(folder, 'rev-parse', '--verify', '-q', 'refs/heads/' + branch)[0]
    if found != 0:
        return {'there': False, 'work': 0, 'changes': 0, 'path': None, 'sure': found == 1}      # 1: git looked, and it is not there
    code, n, _ = git(folder, 'rev-list', '--count', 'refs/heads/' + base + '..refs/heads/' + branch)
    path, changes, c = copy_of(folder, branch), 0, None
    if path and os.path.isdir(path):
        c, st, _ = git(path, 'status', '--porcelain')
        changes = len([x for x in st.splitlines() if x.strip()]) if c == 0 else 0
    else:
        path = None
    return {'there': True, 'work': (int(n) if code == 0 and n.isdigit() else 0) + changes, 'changes': changes, 'path': path, 'sure': code == 0 and c == 0}


def left_behind(run, says):
    """The tasks an attack has let go of, in this wave and the ones before it, that are still to be built, {id: title}: not
    one merged after all, nor one ticked off since. A record from before tasks had an id goes by its key."""
    rows = [(t.get('id') or k, t) for k, t in run['tasks'].items()]
    left = {**(run.get('left') or {}), **{i: t['title'] for i, t in rows if t['state'] == 'let'}}
    built = {i for i, t in rows if t['state'] == 'merged'}
    return {i: title for i, title in left.items() if i not in built and not says.gone({'id': i, 'title': title})}


class CitySays:
    """How a building's tasks stand in the city now, by its summary: which are open, and which are not open any more, ticked
    off or a repeat that waits for its date. A task is found by its id, which the summary gives for one that is open or waits
    (the city's 1.2, his task "Find a task by its id, not by its name, when Claude updates the city"), so one renamed since
    its wave was set up is still the same task, and one whose id the summary no longer has is not open, whatever became of
    it. By its title where there is no id: a summary from before, or a record from before tasks had one. Nothing is open and
    nothing gone when the summary cannot be read."""
    def __init__(self, claude, project):
        d, one = load_json(claude / 'city' / 'summary.json') or {}, lambda v, n: re.sub(r'\s+', ' ', v if isinstance(v, str) else '').strip()[:n]     # cut as an ask's names are
        rows = lambda x, k: x[k] if isinstance(x, dict) and isinstance(x.get(k), list) else []
        p = next((x for x in rows(d, 'projects') if isinstance(x, dict) and one(x.get('name'), 120) == project), {})
        self.ids, self.now, self.away, self.past = {}, {}, set(), set()      # by id: (its row, open or not); by title: open, waiting, ticked off
        for m in rows(p, 'milestones'):
            for kind in ('open', 'waiting'):
                for x in rows(m, kind):
                    if not isinstance(x, dict):
                        continue
                    if isinstance(x.get('id'), str) and x['id']:
                        self.ids[x['id']] = (x, kind == 'open')
                    if kind == 'open':
                        self.now[one(x.get('task'), 200)] = x
                    else:
                        self.away.add(one(x.get('task'), 200))
            self.past |= {one(x, 200) for x in rows(m, 'done')}

    def open(self, t):
        """The open task's row in the summary, or None."""
        if self.ids and t.get('id'):
            known = self.ids.get(t['id'])
            return known[0] if known and known[1] else None
        return self.now.get(t['title'])

    def gone(self, t):
        """Whether it is not open any more: ticked off, or a repeat that waits for its date."""
        if self.ids and t.get('id'):
            known = self.ids.get(t['id'])
            return not (known and known[1])
        return t['title'] not in self.now and (t['title'] in self.past or t['title'] in self.away)


def task_id(t):
    """The line that gives a task's id in a message about it: what Claude sends the city back as taskId, so the city finds
    the task whatever it is called by then. None for a record from before tasks had an id."""
    return ['- Its id: ' + t['id']] if t.get('id') else []


def copied_at(t, run, results):
    """Where a task of a wave that started by itself stands now, for the messages that carry its copy from before."""
    at = time.localtime(t['asOf'] / 1000)
    hour = '%d:%02d %s' % (at.tm_hour % 12 or 12, at.tm_min, 'AM' if at.tm_hour < 12 else 'PM')   # the 12 hour clock, as the city writes every time
    return ('The copy above is from ' + time.strftime('%d %b, ', at) + hour + ', when its wave was set to start by itself, and the task may have '
            'changed since. How it stands now is in ' + str(results.parents[1] / 'city' / 'summary.json') + ', under ' + run['project'] + ', by its id'
            + (', ' + t['id'] if t.get('id') else '') + ': its title may have changed too.')


# What every task says for the report the user reads once the attack is over (The One-Click Attack, Round 2, R1, "What goes in
# the report"; on every attack since his note there: "is there any reason not to have the final attack report like this for
# normal attacks?").
REPORT_LINE = (
    '- The user reads a short report once the attack is over. Add "report" to your result for it: { "text": "<one or two sentences on what changed for them>", "decisions": '
    '[ { "what": "<something you decided on your own that they may want to change>", "why": "<why, in one sentence>", "hard": true } ] }. At most ' + str(REPORT_ROWS) + ' decisions, the '
    'one they are most likely to change first, "hard" only on one that is hard to undo, and none is fine. Plain words, no file names, and nothing a wizard round answered.')

# How it was built (his task of that name, Rounds 1 and 2): a short story of a big feature, told in its review. The Claude
# that built the task tells it, and the one that reviews it holds it against the code, or tells it when nobody has.
BUILT_LINE = (
    'How it was built: only for a big new feature, or a clever way of doing something that a developer would tell another about, never for a fix or a small change, and most tasks have none. '
    'Add "built" to your result for it: { "head": "<the trick, in one short line>", "text": [ "<one to three short paragraphs: what was hard, and what the trick is>" ], "numbers": { "what": '
    '"<what was measured>", "rows": [ { "name": "<which one>", "before": "<88%>", "now": "<48%>" } ], "note": "<how it was measured>" }, "watch": "<what to watch for>", "made": "<what it is '
    'made with>" }. Write it as one developer to another, with functions, files and settings by name, each in `backticks`. numbers only when you measured them and they are needed; watch and made '
    'when there is something to say. Nothing on what was not done, and no picture.')


def answer_line(run, key):
    """The command Claude answers a round with, on this PC."""
    python, script = pathlib.Path(sys.executable).with_name('python.exe'), installed_path()
    return ('"' + str(python if python.exists() else sys.executable) + '" "' + str(script if script.exists() else os.path.abspath(__file__)) + '" answer "<the round\'s file, in '
            + ROUNDS + '>" --for ' + run['id'] + '/' + key)


def rushed_lines(run, t):
    """What a task of a rushed attack is told besides, whatever its copy says of waiting (The One-Click Attack, Round 1, B1
    and B2, and Round 2, R1): enough for a skill from before."""
    return ['- This attack is rushed: the user is away and asked it to go on without them. Never stop for a wizard round, whatever the copy above says about waiting for its answers. '
            'When the copy asks for one, write it and attach it as always. Then answer it yourself, or the one above that still waits, in its own file, with this command:',
            '  ' + answer_line(run, t['key']),
            '  It fills every open question with what you recommended there, and says which have no recommendation: give those with --set <question>=<answer> (a table\'s row is '
            '<question>.<row>). Then build with the answers.',
            '- Three things still wait for the user, and only these: how something looks (a mock, or drawings to choose from), something only they know, and anything outside the '
            'project\'s folder. Stop there, commit what you have, and write { "result": "waiting", "why": "<what waits, in a few words>", "yours": true }. Decide everything else '
            'yourself, what is hard to undo too, and say it in your report.']


def pick_message(run, read, results):
    """What the building's leader is sent on Take it from here: the open tasks as the city wrote them, then its rules, word for
    word as approved (The One-Click Attack, Round 1, G1, and Round 2, R1)."""
    one = run['one']
    models = '; '.join(m['model'] + (' (' + ', '.join(m['efforts']) + ')' if m['efforts'] else '') for m in one['models'])
    return '\n'.join([
        read.rstrip(), '', '## What to do',
        'The user pressed Take it from here: this building is yours to lead now, and you pick what gets done. Follow the nullovation-city skill\'s references/one-click.md, its part '
        'for the reading.', '',
        '1. Read first. Read every open task of the building, with its notes and answered rounds, and the project\'s own documents. Change nothing while you read.',
        '2. Take what you can finish. Take only tasks you can bring to an end here: built, mocked, or with a round written. Leave out one that needs an account, a purchase or '
        'another person.',
        '3. No waves. Take tasks that can be built side by side. One that needs another\'s work first stays for a later attack.',
        '4. Only what is open. Take at most ' + str(one['most']) + ', and only ones listed above under You may take. Never add one. When none can be finished, say why in one line and '
        'start nothing.',
        *(['5. Pick a model and an effort for each task, and for the merges, from these: ' + models + '. The strongest for the heavy builds and the merges.'] if models else []), '',
        'Ask the user nothing, and send the city nothing: each task you take starts by itself, in a conversation of its own. This conversation then merges them, one prompt per task, '
        'into ' + one['branch'] + ', the branch you are on, in this copy of the folder. The user\'s own folder, ' + run['home']['folder'] + ', stays as it is.', '',
        '- Your result file: ' + str(results / PICK_FILE), '',
        'Write it last, as JSON, then end your turn: { "result": "picked", "tasks": [ { "task": "<its title>", "taskId": "<its id>", "model": "<model>", "effort": "<effort>" } ], "merge": { "model": '
        '"<model>", "effort": "<effort>" } }, or { "result": "none", "why": "<one line the user reads>" }.'])


def task_message(run, t, results, how='', had=None):
    """A task's copy as the city wrote it, with what the attack needs said after it. how: move, a thread that has to move
    into its own copy first; kept, a thread that goes on in the copy an earlier attack left it in; from, a new thread
    whose branch starts from the one an earlier attack left (1.0.21)."""
    lines = [t['message'].rstrip(), '', '## Attack',
             'This task is part of an attack on ' + run['project'] + ': several of its tasks are worked on at once, each in its own copy of the '
             'folder on its own branch, and merged into ' + run['base'] + ' one by one once done. Follow the nullovation-city skill\'s '
             'references/attack.md, its part for an attack task.' + (' The user did not pick these tasks: they left the building to its leader with one click, Take it from here, '
                                                                     'and try the attack\'s own branch once it comes back.' if run.get('one') else ''),
             '- Your branch: ' + t['branch'],
             '- Based on: ' + run['base'] + ', in ' + home_of(run)['folder'],
             '- Your result file: ' + str(results / ('task-' + t['key'] + '.json')),
             '- With a wizard round, your result names its file in wizard-rounds, so its answers are seen as they come: '
             '{ "result": "round", "round": "<its file name>" }. "done" can come by itself, a minute after the last question is answered.',
             REPORT_LINE]
    if run.get('review') and t.get('look') is not False and t['key'] not in run.get('unpicked', []):      # a second Claude reads it, and holds the story against the code
        lines.append('- ' + BUILT_LINE)
    if run.get('one', {}).get('kind') == 'rushed':
        lines += rushed_lines(run, t)
    if t.get('asOf'):                             # its wave started by itself (Attack UX: Methodical, Round 1, 11)
        lines.append('- ' + copied_at(t, run, results) + ' Read that before anything else, and go by it in place of the copy: its description, its notes and its round. An '
                     'answered round is settled: read its file and build with the answers. Write a wizard round first only when needsRound is true there, and make a mock first '
                     'only when needsMock is, whatever the copy asks. If the task is not open there any more, build nothing and write '
                     '{ "result": "waiting", "why": "<how it stands there>" }.')
    if run.get('readFirst'):                      # the one who built it knows best how to read it
        lines.append('- The user reads this task\'s code before it lands: add "reading" to your result, as references/attack.md says under Reading notes: '
                     '{ "order": [ { "place": "<path from the folder>:<line>", "why": "<what to look at there>" } ], "doubts": [ "<what you are least sure of>" ], '
                     '"try": [ "<one step to try it by hand>" ] }, the order the one that makes your change easiest to follow. It lists only code you changed, each '
                     'place on a changed line, so one line changed is one place; what you did not change and helps to understand it, say in a few words in the why of '
                     'the place it explains.')
    if how == 'kept':
        lines = ['This task goes on in this thread, now as part of a new attack, from the work it has already: an earlier attack let go of it, and its '
                 'branch and your copy of the folder are as you left them. First bring your branch up to date, as references/attack.md says under Going on '
                 'from earlier work, then go on with the task.', ''] + lines
    elif how == 'from':
        lines.append('- Earlier work: your branch starts from ' + t['left'] + ', where an earlier attack left this task. Bring it up to date first, as '
                     'references/attack.md says under Going on from earlier work.'
                     + (' Its copy of the folder, ' + had['path'] + ', still holds ' + str(had['changes']) + (' files' if had['changes'] != 1 else ' file')
                        + ' never committed: bring over what belongs to the task, and change nothing there.' if had and had.get('changes') else ''))
    elif how == 'move':
        lines = ['This task goes on in this thread, now as part of an attack. First move this thread into its own copy of the folder: call '
                 't3_worktree_handoff with branch "' + t['branch'] + '" and baseRef "' + run['base'] + '", with "Go on with the attack task above." '
                 'as its continuationPrompt, and do nothing else in this turn.', ''] + lines
    return '\n'.join(lines)


def new_run(a, fs, now):
    """An attack about to start, as the watcher keeps it."""
    return {'id': a['attack'], 'project': a['project'], 'folder': a['folder'], 'base': fs['branch'], 'head': fs['head'], 'provider': a['provider'],
            'model': a['model'], 'effort': a['effort'], **({'mergeAgent': a['merge']} if a.get('merge') else {}), **({'then': a['then']} if a.get('then') else {}),
            **({'review': True} if a.get('review') else {}), **({'reviewAgent': a['reviewer']} if a.get('reviewer') else {}),
            **({'whole': a['whole']} if a.get('whole') else {}), 'root': a.get('root') or fs['head'],       # where the attack began, its first wave: what its final review looks at
            **({'unpicked': [t['key'] for t in a['tasks'] if t.get('look') is False]} if any(t.get('look') is False for t in a.get('tasks') or []) else {}),
            **({'readFirst': True} if a.get('readFirst') else {}),        # each merge waits in the folder to be read, before its commit
            'started': now, 'tasks': {}, 'order': [], 'line': [], 'merge': {}, 'finish': {}, 'state': 'running'}


def runs_on(agent):
    """What a conversation runs on, for its row: the model, effort and Ultracode, or nothing where none is named, as an
    attack on T3's default has it."""
    return {k: agent[k] for k in ('model', 'effort', 'ultracode') if agent.get(k)}


def start_one(run, t, results, now):
    """One task's conversation: a new one in its own copy of the folder, or on in the task's own, on the task's model when it
    has one picked (1.0.23), else on the attack's. Returns what the attack keeps of it, and T3's answer."""
    own, kept = t.get('agent') or {}, ''
    agent = own if own.get('provider') else run

    def fresh(how='', base=run['base'], had=None):
        return start_thread({'folder': home_of(run)['folder'], 'message': task_message(run, t, results, how, had), 'title': t['title'][:80], 'provider': agent.get('provider', ''),
                             'model': agent.get('model', ''), 'effort': agent.get('effort', ''), 'ultracode': agent.get('ultracode'), 'worktree': base, 'branch': t['branch']})

    def on_in(task, how):                         # on in its own conversation, which takes the model picked for it first
        nonlocal kept
        message = task_message(run, task, results, how)
        if own.get('provider'):
            kept = configure_thread(t['thread'], own)
        return send_to_thread({'thread': t['thread'], 'message': message})
    had, came, new = branch_work(run['folder'], t['left'], run['base']) if t['left'] else None, '', True
    if had and had['there']:                      # work an earlier attack left: on in its own conversation and copy, else a new one from its branch
        res = on_in({**t, 'branch': t['left']}, 'kept') if t['thread'] and had['path'] else {}
        if res.get('ok') or res.get('down'):
            t, new = {**t, 'branch': t['left']}, False
        else:
            res, came, kept = fresh('from', t['left'], had), t['left'], ''
    elif t['thread']:
        res, new = on_in(t, 'move'), False
    else:
        res = fresh()
    ok, on = bool(res.get('ok')), runs_on(agent) if new or (own.get('provider') and not kept) else {}
    rec = {'title': t['title'], 'branch': t['branch'], 'kind': t['kind'], 'thread': res.get('thread', '') if ok else '', **({'from': came} if came else {}), **({'id': t['id']} if t.get('id') else {}),
           **({'ask': t['message'] + ('\n\n' + copied_at(t, run, results) if t.get('asOf') else '')} if ok else {}),       # what the task asked, for the one who reviews it (1.0.24)
           **({'agent': own} if own.get('provider') else {}), **({'on': on} if on else {}), **({'agentWhy': kept, 'agentAt': now} if ok and kept else {}),
           'state': 'working' if ok else 'failed', 'since': now, **({} if ok else {'why': str(res.get('error') or '')[:300]})}
    return rec, res


def start_attack(claude, a):
    """Starts each task's thread in its own copy of the folder, or sends it into the task's own thread, and hands the
    attack to the watcher. Tasks for an attack already running join it. Returns the answer for the city."""
    runs, now = read_attacks(), int(time.time() * 1000)
    run = runs.get(a['attack'])
    if run and run.get('state') == 'finished':
        return {'ok': False, 'error': 'That attack is over: start a new one.'}
    if run and run.get('state') in ('finishing', 'stopping'):
        return {'ok': False, 'error': 'The attack is ' + run['state'] + ': start a new one once it is done.'}
    if run and not same_path(home_of(run).get('folder'), a['folder']):
        return {'ok': False, 'error': 'The attack runs in another folder.'}
    if run and run.get('state') in ('reading', 'back'):
        return {'ok': False, 'error': 'Its leader is still reading the tasks.' if run['state'] == 'reading' else 'Its branch waits for you: keep it or throw it away first.'}
    new = not run
    if new:
        busy = running_in(runs, a['folder'])
        if busy:
            return {'ok': False, 'error': 'An attack works in this folder already, the one on ' + str(busy.get('project') or 'another building') + '.'}
        fs = folder_state(a['folder'])
        if not fs.get('ok'):
            return {'ok': False, 'error': fs.get('why') or 'Its folder cannot be attacked.'}
        was = runs.get(a.get('since') or '') or {}           # the wave before this one, which the city names: the final review looks at all of them
        root = was.get('root') or was.get('head') if same_path(home_of(was).get('folder'), a['folder']) else ''
        run = new_run({**a, **({'root': root} if root and git(a['folder'], 'merge-base', '--is-ancestor', root, fs['head'])[0] == 0 else {})}, fs, now)
    results = results_dir(claude, run['id'])
    results.mkdir(parents=True, exist_ok=True)
    out, down = [], None
    for t in a['tasks']:
        had = run['tasks'].get(t['key'])
        if had and had.get('state') != 'failed':
            out.append({'key': t['key'], 'ok': True, 'thread': had.get('thread', ''), 'branch': had['branch'], 'again': True})
            continue
        if down:                                  # T3 closed: the rest would fail the same way
            res = down
            rec = {'title': t['title'], 'branch': t['branch'], 'kind': t['kind'], 'thread': '', 'state': 'failed', 'since': now, 'why': str(res.get('error') or '')[:300]}
        else:
            rec, res = start_one(run, t, results, now)
            down = res if not res.get('ok') and res.get('down') else None
        run['tasks'][t['key']] = rec
        if t.get('look') is False and t['key'] not in run.get('unpicked', []):
            run.setdefault('unpicked', []).append(t['key'])
        if t['key'] not in run['order']:
            run['order'].append(t['key'])
        out.append({'key': t['key'], 'ok': bool(res.get('ok')), 'thread': rec['thread'], 'branch': rec['branch'], **({} if res.get('ok') else {'error': rec['why']}),
                    **({'agentError': rec['agentWhy']} if rec.get('agentWhy') else {})})
    started = [x for x in out if x['ok'] and not x.get('again')]
    if new and not started:
        first = next((x.get('error') for x in out if x.get('error')), '') or 'T3 started none of its tasks.'
        return {'ok': False, 'error': first, **({'down': True} if down else {})}

    def join(kept):                               # the file as it is now: the other attacks moved on while this one started
        if run['id'] in kept:
            take_in(kept[run['id']], run)
        else:
            kept[run['id']] = run
    keep_attacks(join)
    return {'ok': True, 'attack': run['id'], 'env': environment_id(), 'base': run['base'], 'tasks': out}


def start_one_click(claude, a):
    """Take it from here: starts the conversation of the building's leader, in a copy of the folder of its own on the
    attack's own branch, where it reads the open tasks now and merges them later. The tasks themselves start by the
    watcher, from the copies this click brought, once the leader has said which: what it writes only names them. Returns
    the answer for the city."""
    runs, now, one = read_attacks(), int(time.time() * 1000), a['one']
    if a['attack'] in runs:
        return {'ok': False, 'error': 'That attack has started already.'}
    busy = running_in(runs, a['folder'])
    if busy:
        return {'ok': False, 'error': 'An attack works in this folder already, the one on ' + str(busy.get('project') or 'another building') + '.'}
    fs = folder_state(a['folder'])
    if not fs.get('ok'):
        return {'ok': False, 'error': fs.get('why') or 'Its folder cannot be attacked.'}
    run = new_run(a, fs, now)
    run.update({'state': 'reading', 'base': one['branch'], 'home': {'folder': a['folder'], 'base': fs['branch']}, 'one': {k: one[k] for k in ('kind', 'branch', 'most', 'models')},
                'pool': a['tasks'], 'pick': {'state': 'reading', 'at': now, 'sent': now}, **({'away': {'at': now, 'rushed': True}} if one['kind'] == 'rushed' else {})})
    results = results_dir(claude, run['id'])
    results.mkdir(parents=True, exist_ok=True)
    got = start_thread({'folder': a['folder'], 'message': pick_message(run, one['read'], results), 'title': ('Take it from here: ' + a['project'])[:80], 'provider': a['provider'], 'model': a['model'],
                        'effort': a['effort'], 'ultracode': a.get('ultracode'), 'worktree': fs['branch'], 'branch': one['branch']})
    if not got.get('ok'):
        return {'ok': False, 'error': str(got.get('error') or 'T3 did not take it.')[:300], **({'down': True} if got.get('down') else {})}
    run['merge'] = {'thread': got.get('thread', '')}
    keep_attacks(lambda kept: kept.update({run['id']: run}))
    return {'ok': True, 'attack': run['id'], 'env': environment_id(), 'base': fs['branch'], 'reading': True, 'thread': got.get('thread', ''), 'tasks': []}


def change_waves(a):
    """The waves to come of a running attack as the city has them now (his task "Turn the attack's groups into waves I can
    create and change"; Attack Waves, Round 1, A3): in the place of those it carried, until the next one starts. They
    come by a link, as the click that starts an attack does, since they carry what Claude is told. Returns the answer."""
    said = {'ok': False, 'error': 'That wave is over already.'}

    def put(kept):
        run = kept.get(a['attack'])
        if run and run.get('state') in ('running', 'finishing') and not run.get('one') and same_path(run.get('folder'), a['folder']):
            run.pop('then', None)
            run.update({'thenAt': a['at'], **({'then': a['then']} if a['then'] else {})})
            said.clear()
            said.update({'ok': True, 'attack': run['id'], 'then': [g['attack'] for g in a['then']]})
    keep_attacks(put)
    return said


def open_attack(claude, ident):
    ask = claude / SUB / ('attack-' + ident + '.json')
    waited = 0.0
    while not ask.exists() and waited < WAIT_FOR_FILE:
        time.sleep(0.2)
        waited += 0.2
    taken = claude / SUB / (ident + '.running.json')
    try:
        os.replace(ask, taken)                    # taken once, as a send is
    except Exception:
        say('Nullovation City sent no attack for this link, or it was started already.')
        return 1
    d = load_json(taken)
    look = bool(d) and d.get('kind') == 't3-look'
    a, why = (read_look_ask if look else read_attack_ask)(d, ident)
    try:
        taken.unlink()
    except Exception:
        pass
    if not a:
        write_answer(claude, ident, {'ok': False, 'error': why})
        note('Refused attack ' + ident + ': ' + why)
        return 1
    if look:                                      # Review it: one review, asked for by hand
        answer = start_look(claude, a)
        write_answer(claude, ident, answer)
        note(('Review ' if answer.get('ok') else 'No review ') + a['id'] + ' on ' + a['project'] + ': ' + str(answer.get('thread') or answer.get('error') or ''))
        return 0 if answer.get('ok') else 1
    answer = change_waves(a) if a['do'] == 'waves' else start_one_click(claude, a) if a['one'] else start_attack(claude, a)
    write_answer(claude, ident, answer)
    note(('Attack ' if answer.get('ok') else 'No attack ') + a['attack'] + ' on ' + a['project'] + ': '
         + (', '.join(x['key'] + (' ' + x['thread'] if x['ok'] else ' failed') for x in answer.get('tasks', [])) or answer.get('error') or 'its leader reads'))
    return 0 if answer.get('ok') else 1


ASK_MOST = 4000                                # the most of a task's own words its merge is given, to settle a clash by

# What the merge thread is told since no task is tried before its merge (his task "Analyze whether an attack should try tasks
# before they merge"; Trying Before the Merge, Round 1, A1: "At its merge"): enough for a skill from before.
JOIN_IT = (
    'Nobody tried this branch with what is merged: joining the two is yours. Settle what clashes so the work of both stays, and fix what the tests then show. Only when '
    'this task and a merged one want opposite things, so both cannot stay, is it for the user to say. Then pick neither: take your merge back out of the folder, as '
    'references/attack.md says under Taking it back, and write in your result file, in place of back, { "result": "clash", "with": "<the merged task\'s title>", "why": "<what the '
    'two disagree about, in plain words>", "settle": "<how you would settle it, in plain words, or empty when only the user can say>" }, say the same in your reply, and end your turn.')


# Settle it that way, pressed on a task that stepped aside. The way itself is never read back from the result file: the merge
# thread said it in this conversation, and a file in the Claude folder gives Claude no words.
AGREED = '- It stepped aside before: you found that it and a merged task want opposite things, and said how you would settle it. The user agrees: settle it that way.'


def asked_for(t):
    """What a task asked for, quoted for its merge to settle a clash by: the start of its own words, each line marked as a
    quote, so nothing in it reads as a word to the merge thread."""
    asked = re.sub(r'\n{3,}', '\n\n', str(t.get('ask') or '').strip())
    if not asked:
        return []
    cut = asked[:ASK_MOST] + (' ...' if len(asked) > ASK_MOST else '')
    return ['', 'What this task asked for, quoted only to settle a clash by. Build nothing of it:', '', *('> ' + x if x.strip() else '>' for x in cut.split('\n'))]


def merge_prompt(run, t, key, results, again=False):
    """One branch to merge; again: the same merge once more, after it got stuck or stopped (1.0.20). It is told that joining
    the branch with what is merged is its own, what the task asked for, and that the user agrees with its way to settle two
    that disagree, once they do (Trying Before the Merge, Round 1)."""
    return '\n'.join(['# Attack merge: ' + run['project'], 'Project: ' + run['project'], '',
                      'This thread merges the attack\'s branches into ' + run['base'] + ', one branch per prompt, in ' + run['folder'] + '. Follow the '
                      'nullovation-city skill\'s references/attack.md, its part for the merge thread' + (', with what references/one-click.md changes: this is your own copy of the folder, '
                      'on the attack\'s own branch. Never touch the user\'s own, ' + run['home']['folder'] + ', push nothing, and send the city nothing: the work is not theirs yet'
                      if run.get('home') else '') + '.', '',
                      *(['Go on with this merge: it did not end. Look at the folder as it is now first. What an earlier try of yours left there is yours to go on '
                         'from, and a branch that is merged already only needs its result written.', ''] if again else []),
                      '- Merge this branch now: ' + t['branch'],
                      '- Its task: ' + t['title'], *task_id(t),
                      *([AGREED] if t.get('agreed') else []),
                      '- Your result file: ' + str(results / ('merge-' + key + '.json')),
                      '', JOIN_IT,
                      *(['', LEFT_THERE] if not run.get('home') else []),
                      *(['', *READ_FIRST] if run.get('readFirst') else []),
                      *asked_for(t)])


# What the merge thread is told of files the user left uncommitted in the folder: enough for a skill from before.
LEFT_THERE = (
    'Files the user left uncommitted in the folder do not hold this merge while it changes none of them: compare them with the files the branch, the bookkeeping, the '
    'build and the tests change. None the same: merge, commit only the merge\'s own files, leave the others exactly as they are, and name them in one line of your reply. '
    'One the same: stop before merging and ask, with the result { "result": "stuck", "why": "<why, naming them>", "files": [ "<path from the folder>" ] }. Never discard, '
    'stash or commit a change that is not yours unless the user says so.')


# What the merge thread is told when the user reads each task's code before it lands: enough for a skill from before.
READ_FIRST = [
    'The user reads this task\'s code before it lands, as references/attack.md says under Reading it first. Do everything of the merge but the commit: merge it as one '
    'change, settle what clashes, the bookkeeping, the tests. Then stop, with all of it in the folder and nothing committed, send the city nothing yet, and write the '
    'result as JSON:', '',
    '{ "result": "ready", "version": "<the version you gave it>", "order": [ { "place": "<path from the folder>:<line>", "why": "<what to look at there>" } ], '
    '"doubts": [ "<what you are least sure of, in a sentence>" ], "try": [ "<one step to try it by hand>" ] }', '',
    '- order: the files in the order that makes the change easiest to follow, the heart of it first, at most 8. Only code the task changed, each place on a changed '
    'line, so one line changed is one place: never the version, the changelog or what a build writes. What did not change and helps to understand it, say in a few words '
    'in the why of the place it explains, never as a place of its own.',
    '- doubts: where a mistake is most likely, or what you decided without being told, at most 6. None is a fine answer.',
    '- try: how the user sees it work, step by step, at most 6.',
    '- The task\'s own result file, task-<key>.json beside yours, may hold these under "reading", from the Claude that built it: start from them, and put right what '
    'the merge changed.', '',
    'Reply in a few words that it is ready to read. The user may ask you here to change something: change it in the folder, run the tests again, keep the result true, '
    'and still commit nothing. A message from the watcher says when to commit.']


def commit_prompt(run, t, key, results):
    """The user's word that a task's code is read: now its commit."""
    return '\n'.join(['# Attack merge: ' + run['project'], 'Project: ' + run['project'], '',
                      'The user has read this task\'s code: commit it now, as the nullovation-city skill\'s references/attack.md says under Reading it first. Commit the '
                      'merge\'s own files as they stand in the folder, with what the user or you changed in them since, and leave every other uncommitted file out and as it is: build again and run the tests for what changed if anything did, then one commit '
                      'by the commit rules, never crediting Claude, the city told with done for the task, and the result { "result": "merged", "commit": "<the commit\'s full '
                      'id>", "version": "<its version>" }. Push nothing.', '',
                      '- The branch: ' + t['branch'],
                      '- Its task: ' + t['title'], *task_id(t),
                      '- Your result file: ' + str(results / ('merge-' + key + '.json'))])


# What of a task that waits to be read the city keeps, at most: how many of each.
READY_ROWS = {'order': 8, 'doubts': 6, 'try': 6}


def read_ready(d, other=None, merged=None, built=None):
    """The reading notes of a merge that waits to be read, as Claude wrote them, checked and cut: the order to read the code
    in, what Claude is unsure of, and how to try it. What the merge thread left out comes from the task's own result. The
    order holds only what the task changed: merged and built look its places up (changes_of), the merge thread's in the
    building's folder and the task's on its branch, whose lines each of them counted."""
    def notes(x, lines_of):
        x = x if isinstance(x, dict) else {}
        lines = lambda k: [plain(v, 300) for v in (x.get(k) if isinstance(x.get(k), list) else []) if plain(v, 300)][:READY_ROWS[k]]
        order = [{'place': plain(v.get('place'), 200), **({'why': plain(v.get('why'), 300)} if plain(v.get('why'), 300) else {})}
                 for v in (x.get('order') if isinstance(x.get('order'), list) else []) if isinstance(v, dict) and plain(v.get('place'), 200)]
        if lines_of:
            order = only_changed(order, lines_of)
        return {'order': order[:READY_ROWS['order']], 'doubts': lines('doubts'), 'try': lines('try')}
    mine, theirs = notes(d, merged), notes((other or {}).get('reading'), built)
    return {k: mine[k] or theirs[k] for k in mine}


# A place in the reading order: a file, and the line or lines to start at. "The line to start at" may sit a little off the
# change: a few lines under it, or some above, as the line that names what holds it.
PLACE = re.compile(r'^(.*?)(?::(\d+)(?:-(\d+))?)?(?::\d+)?$')
HUNK = re.compile(r'^@@ -\S+ \+(\d+)(?:,(\d+))? @@', re.M)
NEAR_UNDER, NEAR_ABOVE = 3, 10


def only_changed(order, lines_of):
    """Read it in this order, only what the task changed (his task "Show only changed code in What to read"): a place in a
    file it did not change, or nowhere near a changed line, is left out, and so is a second place on the same change. A
    place on a changed line is weighed first, then one near it, then a file named whole; what stays keeps Claude's order.
    lines_of: the changed lines of a path, empty when it changed with none to point at, None when it did not change."""
    found = []
    for i, y in enumerate(order):
        m = PLACE.match(y['place'].replace('\\', '/').strip())
        path = m[1][2:] if m[1].startswith('./') else m[1]
        changed = lines_of(path)
        if changed is None:
            continue
        first = int(m[2]) if m[2] and changed else None
        last = max(first, int(m[3] or first)) if first is not None else None
        rank = 2 if first is None else 0 if any(first <= n <= last for n in changed) else 1
        found.append((rank, i, path.casefold(), first, last, changed))
    taken, keep = {}, set()
    for rank, i, path, first, last, changed in sorted(found, key=lambda x: x[:2]):
        near = changed or {0} if first is None else {n for n in changed if first - NEAR_UNDER <= n <= last + NEAR_ABOVE}
        if near - taken.get(path, set()):
            taken.setdefault(path, set()).update(near)
            keep.add(i)
    return [y for i, y in enumerate(order) if i in keep]


def lines_changed(folder, rev, name):
    """The lines of a file that the diff against rev leaves changed, numbered as it reads after it, both sides of a spot
    where lines were only taken out: empty when it changed with no line to point at (binary, deleted), None when it did
    not change."""
    code, out, _ = git(folder, '--literal-pathspecs', 'diff', '--no-color', '--no-ext-diff', '-U0', rev, '--', name)
    if code != 0 or not out:
        return None
    lines = set()
    if not re.search(r'^deleted file mode ', out, re.M):
        for m in HUNK.finditer(out):
            at, n = int(m[1]), int(m[2] or 1)
            lines.update(range(at, at + n) if n else (at, at + 1))
    return lines


def changes_of(folder, base, branch):
    """What a task changed, to check the places of its reading order against: a look-up of a path's changed lines in the
    building's folder as the merge left it, and one on the task's branch. Only the files its branch changed count, not what
    the merge adds (the version, the changelog, what a build writes). Both None when git cannot say."""
    own = base + '...refs/heads/' + branch
    code, out, _ = git(folder, 'diff', '--name-only', '-z', own)
    if code != 0:
        return None, None
    files = {n.casefold(): n for n in out.split('\0') if n}
    look = lambda rev: lambda path: lines_changed(folder, rev, files[path.casefold()]) if path.casefold() in files else None
    return look(base), look(own)


def change_size(folder, base, branch):
    """How much a task changed, for the one who reads it: its files, and the lines added and removed on its branch since it
    left the base. What the merge adds on top (the version, the changelog, what a build writes) is not the task's."""
    code, out, _ = git(folder, 'diff', '--numstat', base + '...refs/heads/' + branch)
    rows = [x.split('\t') for x in out.splitlines() if x.count('\t') >= 2] if code == 0 else []
    n = lambda v: int(v) if v.isdigit() else 0    # a binary file counts as a file, with no lines
    return {'files': len(rows), 'added': sum(n(r[0]) for r in rows), 'removed': sum(n(r[1]) for r in rows)}


NO_PUSH = ('Push nothing: questions of this attack were answered for the user while they were away, so the push is theirs to ask for. Once the tests '
           'pass, write { "result": "tested" } in your result file and end your turn.')


# The same, while a second Claude looks at everything the attack merged: the watcher asks for the push once both are done.
NO_PUSH_YET = ('Push nothing yet: a second Claude looks at everything this attack merged at the same time, and the push waits for both. Once the tests '
           'pass and everything is committed, write { "result": "tested" } and end your turn; a later prompt asks for the push, or brings what has to be fixed first')


def finish_prompt(run, results, again=False, hold=False, waits=False):
    """The attack's last step. hold: something was answered for the user while they were away, so it ends before the push,
    which waits for their Push it. waits: it ends there too, since the push waits for a review."""
    return '\n'.join(['# Attack merge: ' + run['project'], 'Project: ' + run['project'], '',
                      ('Go on with finishing the attack from where it is now: ' if again else 'Every task ' + ('still in' if any(t.get('state') == 'let' for t in run['tasks'].values()) else 'of')
                       + ' the attack is merged into ' + run['base'] + '. Finish the attack, ')
                      + 'as the nullovation-city skill\'s references/attack.md says: '
                      'the full tests, a fix for what fails as one more commit, the check that no commit credits Claude' + ('. ' + NO_PUSH if hold else '. ' + NO_PUSH_YET if waits else ', then the push.'), '',
                      '- Your result file: ' + str(results / 'finish.json')])


def tested_prompt(run, results, again=False):
    """The last step of an attack on a branch of its own: the full tests there, and then it comes back to the user."""
    some = any(t.get('state') == 'let' for t in run['tasks'].values())
    return '\n'.join(['# Attack merge: ' + run['project'], 'Project: ' + run['project'], '',
                      ('Go on with finishing the attack from where it is now: ' if again else 'Every task ' + ('still in' if some else 'of') + ' the attack is on ' + run['base'] + '. Finish it, ')
                      + 'as the nullovation-city skill\'s references/one-click.md says: the full tests here, a fix for what fails as one more commit, and the check that no commit of this branch '
                      'credits Claude. Push nothing, and leave ' + run['home']['base'] + ' and the user\'s own folder alone: the branch goes back to them, to try it first. Once the tests pass and '
                      'everything is committed, write { "result": "tested" } and end your turn.', '',
                      '- Your result file: ' + str(results / 'finish.json')])


def out_prompt(run, t, key, results, again=False):
    """One task taken off the attack's branch again (The One-Click Attack, Round 1, C2: "Take it out")."""
    return '\n'.join(['# Attack merge: ' + run['project'], 'Project: ' + run['project'], '',
                      *(['Go on with this from where it is now: your last turn ended before it was done.', ''] if again else []),
                      'The user tried this branch and takes one task out of it. As the nullovation-city skill\'s references/one-click.md says under Taking a task out: drop its commit from ' + run['base']
                      + ' (nothing of this branch was ever pushed), settle what the other tasks\' work needs so all of it stays, keep their versions and Summaries as they are, run the full '
                      'tests again, fix what fails as one more commit, and leave everything committed.', '',
                      '- The task to take out: ' + t['title'], *task_id(t),
                      '- Its commit: ' + str(t.get('commit') or ''),
                      '- Its own branch keeps its work: ' + t['branch'] + '. Never touch it.',
                      '- Your result file: ' + str(results / ('out-' + key + '.json')), '',
                      'Then write { "result": "out" }, or { "result": "stuck", "why": "<why>" } when only the user can decide something.'])


def keep_prompt(run, results, again=False):
    """Keep it: the attack's branch into the building's own branch, and pushed (Round 2, part 12)."""
    home, branch = run['home'], run['base']
    return '\n'.join(['# Attack merge: ' + run['project'], 'Project: ' + run['project'], '',
                      *(['Go on with this from where it is now: your last turn ended before it was done.', ''] if again else []),
                      'The user keeps the work of this branch. Bring it in, as the nullovation-city skill\'s references/one-click.md says under Keeping it:', '',
                      *(['0. The attack was stopped before its full tests were done: run them here first, and fix what fails as one more commit.'] if run['one'].get('untested') else []),
                      '1. When ' + home['base'] + ' has commits this branch does not (git log ' + branch + '..' + home['base'] + '), merge ' + home['base'] + ' into ' + branch + ' here first, settle what clashes so the '
                      'work of both stays, run the full tests again and commit.',
                      '2. Then, in the user\'s own folder, ' + home['folder'] + ', which is on ' + home['base'] + ': git merge --ff-only ' + branch + '. Do nothing else there. Files the user left uncommitted '
                      'stay exactly as they are: when git refuses because of one, stop, with the result { "result": "stuck", "why": "<why, naming them>", "files": [ "<path from the folder>" ] }. A file another '
                      'program has open there makes git stop halfway or leave that one as it was: put back what only git left, never a file of the user\'s, and write stuck, naming the file to close.',
                      '3. Check that no commit the push would send credits Claude, then push ' + home['base'] + ' by references/commit.md.', '',
                      '- Your result file: ' + str(results / 'keep.json'), '',
                      'Then write { "result": "pushed" }, or { "result": "committed" } when there is no remote.'])


def push_prompt(run, results):
    """The push that waited: for the user, who is back, has seen what was answered for them and asks for it, or for the
    review of everything together, which is done."""
    return '\n'.join(['# Attack merge: ' + run['project'], 'Project: ' + run['project'], '',
                      ('The review the push waited for is done, and nothing is left to fix' if (run.get('finish') or {}).get('waits') and not answered_for(run) and not (run.get('away') or {}).get('at')
                       else 'The user is back and asks for the push that waited') + ': push ' + run['base'] + ' now, as the nullovation-city skill\'s references/attack.md says under '
                      'Finishing the attack. Run the full tests again first only if something was committed since they passed. Check that no commit the push would '
                      'send credits Claude, push, then write { "result": "pushed" }, or { "result": "committed" } when there is no remote.', '',
                      '- Your result file: ' + str(results / 'finish.json')])


# ---------- an attack left to its leader (his task "Tell an attack's leader I'm leaving, so it goes on without me") ----------
# The city asks with t3/tune-<id>.json, do leave or back, which names the attack and nothing to say. While he is away the
# watcher answers what waits in that attack, a minute after he left and a minute after it came: Claude's questions and
# rounds get what Claude recommends, in the watcher's own words. The rules are the ones he picked for the rushed one-click
# attack (The One-Click Attack, Round 1, B1 and B2): how something looks, what only he knows, anything outside the
# project's folder and a round he began wait for him, and so does code he reads first; two tasks that want opposite things
# are settled Claude's way. Claude tells the three apart itself, and says so with "yours": true in its result. What was
# answered is kept (said), and holds the push until his Push it.

def leave_prompt(what, result=''):
    """What Claude is told in the user's place. what: the sentence for the thing it waits on."""
    return ('The user is away, and left this attack to its leader: go on without them. ' + what + ' Where you recommended nothing, decide it yourself by what the '
            'task asks for. Say in your reply what you went with, and do not ask about it again.\n\n'
            'Three things still wait for the user, and only these: how something looks (a mock, or drawings to choose from), something only they know, and anything '
            'outside the project\'s folder. If what you asked is one of those, decide nothing: end your turn with your result file as you would write it to wait '
            'for them (round, waiting or stuck, with its why), and "yours": true in it.' + ('\n\n- Your result file: ' + str(result) if result else ''))


LEAVE_SAYS = {'ask': 'For what you just asked, go with what you recommended.',
              'waiting': 'For what you stopped to ask, go with what you recommended, then go on with the task.',
              'round': 'For each question of your wizard round, go with what you recommended, then go on with the task.',
              'merge': 'For what this merge got stuck on, go with what you recommended, then finish the merge as before.',
              'finish': 'For what finishing the attack got stuck on, go with what you recommended, then finish it as before.'}


def rushed_round(run, key, left):
    """What Claude is told when it stopped for its round in a rushed attack: its answers are in the round's file by now, but
    those it recommended nothing for."""
    return ('The open questions of your wizard round are answered in its own file now, with what you recommended. Go on with the task by them.'
            + (' These have no recommendation: ' + ', '.join(left) + '. Decide them yourself and put them in with ' + answer_line(run, key) + ' --set <question>=<answer>.' if left else ''))


# ---------- a wizard round answered by Claude, in the round's own file ----------
# In a rushed attack Claude answers its own rounds with what it recommends (The One-Click Attack, Round 2, R1, "Go with what
# you recommend"), so nothing waits and the round's JSON is whole. The file is written as the wizard writes its own, so the
# wizard takes the answers in as another device's, and its meta says "by": "claude", which is how the city gives the round
# its own hat. The same as answerRound and pickEdits in the city (src/js/21-rounds.js).

def kind_of(q):
    return 'batch' if q.get('type') == 'batch' and isinstance(q.get('items'), list) else q['type'] if q.get('type') in ('number', 'rank', 'bracket') else 'one'


def follows_of(q):
    return [f for f in q['followups'] if isinstance(f, dict) and isinstance(f.get('id'), str)] if kind_of(q) == 'one' and isinstance(q.get('followups'), list) else []


def is_answered(a):
    return bool(a) and (a.get('status') in ('picked', 'custom', 'ranked') or (a.get('status') == 'batch' and (a.get('total_items') or 0) > 0 and (a.get('answered_items') or 0) >= a['total_items']))


def opens(f, a):
    return is_answered(a) and (not f.get('when') or (a.get('status') == 'picked' and a.get('answer') in f['when']))


def entry(q, had, v):
    """A question's answer once v is given for it; None leaves it open. A note already there stays."""
    e, kind = {'id': q.get('id')}, kind_of(q)
    if 'section' in q:
        e['section'] = q['section']
    e['issue'] = q.get('title')
    if q.get('question'):
        e['question'] = q['question']
    labels = [o.get('label') if isinstance(o, dict) else o for o in q.get('options') or []]
    e['status'] = 'open' if v is None else 'ranked' if kind == 'rank' else 'picked' if kind == 'number' or v in labels else 'custom'
    e['answer'] = '' if v is None else v
    if v is not None and kind == 'number' and q.get('unit'):
        e['unit'] = q['unit']
    if had and str(had.get('comment') or '').strip():
        e['comment'] = had['comment']
    return e


def given(q, text):
    """An answer as it was typed after --set, read by the question's kind: a number, or an order with | between."""
    kind = kind_of(q)
    if kind == 'rank':
        return [x.strip() for x in text.split('|') if x.strip()]
    if kind == 'number':
        try:
            n = float(text)
            return int(n) if n == int(n) else n
        except ValueError:
            return None
    return text


def round_of(d):
    """(the round, its answers so far) of a wizard's file, as Claude wrote it or as the wizard saved it; (None, None) for a
    brainstorm, which is thought through, never filled in, and for anything else."""
    if not isinstance(d, dict):
        return None, None
    saved = isinstance(d.get('meta'), dict) and d['meta'].get('tool') == 'decision-wizard'
    rd = d.get('round') if saved else d
    if not isinstance(rd, dict) or not isinstance(rd.get('config'), dict) or rd['config'].get('kind') == 'brainstorm' or not isinstance(rd.get('questions'), list) \
            or not rd['questions'] or not all(isinstance(q, dict) and isinstance(q.get('id'), str) for q in rd['questions']):
        return None, None
    return rd, {a['id']: a for a in (d.get('answers') or []) if isinstance(a, dict) and a.get('id')} if saved else {}


def filled(rd, had, sets, off=False):
    """Every question of a round answered: what it has already, else what --set gives, else what it recommends. off: none of
    them, every question open again. (the answers, the ids still without one)."""
    out, left = [], []
    text = lambda q, ident, rec: given(q, sets[ident]) if ident in sets else rec
    for q in rd['questions']:
        was, ident = had.get(q['id']) or {}, q['id']
        if kind_of(q) == 'batch':
            rows, items = {x.get('id'): x for x in was.get('items') or [] if isinstance(x, dict)}, []
            for it in q['items']:
                old, name = rows.get(it.get('id')) or {}, ident + '.' + str(it.get('id'))
                v = '' if off else old.get('answer') or sets.get(name) or it.get('recommend') or ''
                if not v:
                    left.append(name)
                items.append({'id': it.get('id'), 'label': it.get('label'), 'answer': v, 'comment': str(old.get('comment') or '').strip()})
            n = sum(1 for x in items if x['answer'])
            out.append({'id': ident, 'section': q.get('section'), 'issue': q.get('title'), **({'question': q['question']} if q.get('question') else {}), 'status': 'batch',
                        'answered_items': n, 'total_items': len(items), 'items': items})
            continue
        a = entry(q, was, None) if off else was if is_answered(was) else entry(q, was, text(q, ident, q.get('recommend')))
        a = dict(a)
        if not is_answered(a):
            left.append(ident)
        fs, subs = follows_of(q), {x.get('id'): x for x in was.get('followups') or [] if isinstance(x, dict)}
        if fs:
            a['followups'] = []
            for f in fs:
                old = subs.get(f['id'])
                if off or not is_answered(a):
                    a['followups'].append(entry(f, old, None))
                elif not opens(f, a):
                    a['followups'].append({**entry(f, None, None), 'status': 'not_needed'})
                else:
                    e = old if is_answered(old) else entry(f, old, text(f, f['id'], f.get('recommend')))
                    if not is_answered(e):
                        left.append(f['id'])
                    a['followups'].append(e)
        out.append(a)
    return out, left


def picks_of(answers):
    """The answers alone, by question, row and follow-up: what tells one set of them from another."""
    out = {}
    for a in answers or []:
        if a.get('status') == 'batch':
            out.update({str(a.get('id')) + '.' + str(x.get('id')): x['answer'] for x in a.get('items') or [] if isinstance(x, dict) and x.get('answer')})
        elif is_answered(a):
            out[str(a.get('id'))] = a.get('answer')
        out.update({str(f.get('id')): f.get('answer') for f in a.get('followups') or [] if isinstance(f, dict) and is_answered(f)})
    return out


def save_round(path, was, rd, answers, by):
    """A round's file with its answers, as the wizard saves one; by says who gave them."""
    whole = lambda q, a: is_answered(a) and all(not opens(f, a) or is_answered(next((x for x in a.get('followups') or [] if x.get('id') == f['id']), None)) for f in follows_of(q))
    done, now = sum(1 for q, a in zip(rd['questions'], answers) if whole(q, a)), time.time()
    meta = {**{k: v for k, v in ((was or {}).get('meta') or {}).items() if k != 'by'}, 'tool': 'decision-wizard', 'wizard_title': str(rd['config'].get('title') or ''),
            'exported_at': time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(now)) + '.%03dZ' % int(now % 1 * 1000), 'total': len(answers), 'answered': done, 'open': len(answers) - done,
            **({'by': by} if by else {})}
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps({'meta': meta, 'answers': answers, 'round': rd}, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(tmp, path)


def answer_file(path, sets=None):
    """A round's open questions answered with what it recommends. {'left': [...]} names those that recommend nothing, and
    nothing is written while there are some; {'why'} says what is wrong with the file; else {'total', 'picks'}."""
    d = load_json(path)
    rd, had = round_of(d)
    if not rd:
        return {'why': 'That file holds no wizard round with questions in it.'}
    answers, left = filled(rd, had, sets or {})
    if left:
        return {'left': left}
    save_round(path, d, rd, answers, 'claude')
    return {'total': len(answers), 'picks': picks_of(answers)}


def clear_file(path, picks):
    """A round Claude answered, open again as if it never had (Round 1, D2: "clear the round for later"), unless its answers
    changed since: then they are the user's. The wizard takes an open question from the file as another device's too."""
    d = load_json(path)
    rd, had = round_of(d)
    if not rd or not had or picks_of(had.values()) != picks:
        return False
    save_round(path, d, rd, filled(rd, had, {}, True)[0], '')
    return True


def said_answered(claude, attack, key):
    """The rounds Claude answered itself in one task of a rushed attack: [{ file, at, picks }]."""
    d = load_json(results_dir(claude, attack) / ('answered-' + key + '.json')) or {}
    return [x for x in d.get('rounds') or [] if isinstance(x, dict) and ROUND_FILE.match(str(x.get('file') or '')) and isinstance(x.get('at'), int) and isinstance(x.get('picks'), dict)]


def say_answered(claude, attack, key, name, picks):
    out, rows = results_dir(claude, attack) / ('answered-' + key + '.json'), [x for x in said_answered(claude, attack, key) if x['file'] != name]
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix('.tmp')
    tmp.write_text(json.dumps({'rounds': rows + [{'file': name, 'at': int(time.time() * 1000), 'picks': picks}]}, ensure_ascii=False), encoding='utf-8')
    os.replace(tmp, out)


def answer_command(argv):
    """answer <round file> --for <attack>/<key> [--set <question>=<answer>]: Claude's own way to answer a round in a rushed
    attack. Only there: any other round waits for its user."""
    folder, name, whose, sets, rest = claude_folder(), '', '', {}, list(argv)
    while rest:
        x = rest.pop(0)
        if x == '--for' and rest:
            whose = rest.pop(0)
        elif x == '--set' and rest and '=' in rest[0]:
            k, v = rest.pop(0).split('=', 1)
            sets[k.strip()] = v.strip()
        elif not name:
            name = pathlib.PureWindowsPath(x).name
    attack, _, key = whose.partition('/')
    run = read_attacks().get(attack) or {}
    if not folder or not ROUND_FILE.match(name) or (run.get('one') or {}).get('kind') != 'rushed' or key not in run.get('tasks', {}):
        print('NOT DONE: only a task of a rushed attack answers its own round: name the round\'s file, and --for as your message has it.')
        return 1
    if (run.get('away') or {}).get('back', 0) > (run.get('away') or {}).get('at', 0):
        print('NOT DONE: the user is back, so this round waits for them: write your result file with round, naming its file, and end your turn.')
        return 1
    got = answer_file(folder / ROUNDS / name, sets)
    if got.get('why') or got.get('left'):
        print('NOT DONE: ' + (got.get('why') or 'these have no recommendation: ' + ', '.join(got['left']) + '. Decide them yourself, and run it again with --set <question>=<answer> for each.'))
        return 1
    say_answered(folder, attack, key, name, got['picks'])
    print('ANSWERED: all ' + str(got['total']) + ' questions, in ' + str(folder / ROUNDS / name) + '. Build with them.')
    return 0


def round_stands(folder, name):
    """How far the user is with a round: none, some or all of it answered; '' for a brainstorm, which is theirs to think
    through, and for a file that cannot be read."""
    d = load_json(folder / ROUNDS / name) if name else None
    if not isinstance(d, dict):
        return ''
    m = d.get('meta')
    if not isinstance(m, dict):
        return '' if (d.get('config') or {}).get('kind') == 'brainstorm' or not isinstance(d.get('questions'), list) else 'none'
    if m.get('tool') != 'decision-wizard' or m.get('kind') == 'brainstorm':
        return ''
    if isinstance(m.get('total'), int) and m['total'] > 0 and m.get('open') == 0:
        return 'all'
    began = lambda a: isinstance(a, dict) and (a.get('status') in ('picked', 'custom', 'ranked') or a.get('answered_items') or str(a.get('comment') or '').strip())
    return 'some' if any(began(a) for a in d.get('answers') or []) else 'none'


def leave_answers(req, more=''):
    """One request of Claude's answered in the user's place: (the answers for T3, what was asked and answered). A question
    takes the leader's words where it takes words, so Claude tells what is the user's own; else the choice it recommends,
    or its first."""
    answers, said = {}, []
    for q in req.get('questions') or []:
        labels = [str(o.get('label') or '') for o in q.get('options') or []]
        rec = next((x for x in labels if RECOMMENDED.search(x)), '')
        pick = leave_prompt(LEAVE_SAYS['ask'] + more) if q.get('custom') or not labels else rec or labels[0]
        answers[str(q.get('id'))] = [pick] if q.get('multi') and pick in labels else pick
        said.append({'q': re.sub(r'\s+', ' ', str(q.get('question') or q.get('header') or '')).strip()[:300], 'a': RECOMMENDED.sub('', rec or ('' if q.get('custom') or not labels else labels[0]))[:200]})
    return answers, said


def answered_for(run):
    """How many things were answered for the user in this attack that no Push it of theirs covers yet: while there are
    some, nothing is pushed."""
    a = run.get('away') or {}
    ok = a.get('ok', 0)
    return (0 if ok else a.get('carried', 0)) + sum(1 for s in a.get('said') or [] if s.get('at', 0) > ok)


def away_view(run):
    """An attack left to its leader, for the city: since when, when he was back, what was answered, and whether the push
    waits for it."""
    a = run.get('away') or {}
    if not a.get('at'):
        return {}
    return {'away': {**{k: a[k] for k in ('at', 'back', 'ok', 'rushed') if a.get(k)}, 'said': list(a.get('said') or [])[-80:], **({'waits': True} if answered_for(run) and not run.get('one') else {})}}


def back_prompt(run, t, key, results):
    """A merge, or the last step, taken back out of the building's folder once its task is let go of or the attack is
    stopped (1.0.21)."""
    why = 'The user stopped the attack' if run.get('state') == 'stopping' else 'The user took this task out of the attack'
    return '\n'.join(['# Attack merge: ' + run['project'], 'Project: ' + run['project'], '',
                      why + ': take back what ' + ('you had begun of this merge' if t else 'you had begun of finishing it') + ' in ' + run['folder'] + ', as the nullovation-city skill\'s '
                      'references/attack.md says under Taking it back. Undo only your own changes, leave every other one exactly as it is, and push nothing.', '',
                      *(['- The branch, which keeps the work: ' + t['branch'], '- Its task: ' + t['title'], *task_id(t)] if t else []),
                      '- Your result file: ' + str(results / ('back-' + key + '.json'))])


def carry_prompt(run, t, key, results):
    """Carry on, for an attack's task whose turn stopped before it ended (Moving an Attack Along, Round 1)."""
    return '\n'.join(['Carry on with this task from where you stopped: your last turn ended before the work did. Look at your copy of the folder as it is '
                      'now, then go on as before, by the nullovation-city skill\'s references/attack.md.', '',
                      '- Your branch: ' + t['branch'],
                      '- Your result file: ' + str(results / ('task-' + key + '.json'))])


def told(results, key):
    """How a task was built, as the Claude that built it told it with its result; None when it told nothing."""
    return read_built(load_json(results / ('task-' + key + '.json')) or {})


def review_asks(results, key, critical, before='before it merges', built=True):
    """What every review is asked to do and to write, whatever it looks at. critical: what becomes of what it calls critical.
    built: whether it says how the work was built too, which a look at everything together does not."""
    story = [] if not built else [
        '- built: the Claude that built this told how, under "built" in ' + str(results / ('task-' + key + '.json')) + '. Hold each sentence of it against the code. What is right you copy word for word into '
        '"built" in your own result, and what the code does not do you put right there. Leave it out when it is not worth telling.' if told(results, key) else '- built: ' + BUILT_LINE]
    return ['- Use it too: open the project the way its own docs say, with no window on the user\'s screen, try each thing the task promised, and save one picture of it at work.',
            '- Your picture: ' + str(results / ('review-' + key + '.png')),
            '- Your result file: ' + str(results / ('review-' + key + '.json')), '',
            'Write the result last, as JSON, in words the user reads: plain and short, with no file names' + (' outside "built"' if built else '') + '.', '',
            '{ "result": "reviewed", "tried": "<what you tried and what came of it, in one to three sentences>", "critical": [ { "title": "<what is wrong, in a few '
            'words>", "why": "<what happens to someone using it>" } ], "rest": [ { "title": "<a task to do later, in a few words>", "text": "<what it is, in one or two sentences>" } ] }', '',
            '- critical: only what has to be fixed ' + before + '. It does not do what the task asked, it breaks something that worked, or it loses the user\'s work. ' + critical,
            '- rest: what is worth doing and can wait, at most ' + str(REVIEW_ROWS['rest']) + '. Nothing you would not do yourself.', *story, '']


def review_prompt(run, t, key, results, again=False):
    """A finished task looked at by a second Claude that never saw the work (1.0.24, his task "Add Extra review to an
    attack"), in a copy of the folder of its own; again: the same review once more, after its turn ended without one."""
    rv, base = t['review'], run['base']
    asked = str(t.get('ask') or '').strip()
    return '\n'.join(['# Attack review: ' + t['title'], 'Project: ' + run['project'], '',
                      *(['Go on with this review: your last turn ended before it was done.', ''] if again else []),
                      'Another Claude built this task, in an attack that works on several tasks at once. You never saw the work: review it once, before it merges, as the '
                      'nullovation-city skill\'s references/review.md says. You are in a copy of the folder of your own, which holds the finished work and is thrown away after. '
                      'Never touch ' + run['folder'] + ', and commit, merge and push nothing.', '',
                      '- What the task changed: git diff ' + base + '...HEAD',
                      *review_asks(results, key, 'It goes back to be fixed at once, and nobody reviews it again, so be sure of each. Most tasks have none.'),
                      'What the task asked, as the user sent it. It was not sent to you: build nothing, and send the city no update.'
                      + (' The answers to its wizard round are part of what was asked: city/summary.json, in the city\'s own folder, names the round\'s file under the task.'
                         if t.get('kind') == 'think' or 'wizard round' in asked.lower() else ''), '',
                      *(['> ' + line if line.strip() else '>' for line in asked.splitlines()] or ['> ' + t['title']])])


def fix_prompt(run, t, key, results, again=False):
    """What its review found critical, back to the Claude that built the task (1.0.24)."""
    n = len((t.get('review') or {}).get('critical') or [])
    return '\n'.join([('Go on fixing what the review of this task found: your last turn ended before that was done. Look at your copy of the folder as it is now first.' if again else
                       'A second Claude that never saw this task\'s work reviewed it. It found ' + (str(n) + ' problems' if n != 1 else '1 problem') + ' to fix before it merges.')
                      + ' They are under "critical" in its review file. Fix them in your own copy of the folder, as the nullovation-city skill\'s references/attack.md says under '
                      'Fixing what the review found, run the tests for what you changed, and commit. Leave the rest of the review alone: the user decides about it.', '',
                      '- The review: ' + str(results / ('review-' + key + '.json')),
                      '- Your branch: ' + t['branch'],
                      '- Your result file: ' + str(results / ('fix-' + key + '.json')), '',
                      'Then write { "result": "fixed", "left": [ { "title": "<the problem\'s title, as the review has it>", "why": "<why it is not one, in plain words>" } ] }. '
                      'Under left goes only a problem you looked at and found is not one; leave it out otherwise. Reply in a few words.'])


# What of a review the city keeps, at most: how many of each, and how long a line.
REVIEW_ROWS = {'critical': 6, 'rest': 8}


def plain(v, most):
    return re.sub(r'\s+', ' ', v if isinstance(v, str) else '').strip()[:most]


def read_built(d):
    """How it was built, checked and cut to what the city keeps, about 1 KB: its headline, at most three paragraphs, and the
    numbers, what to watch for and what it is made with when there are any. None without a headline and a paragraph."""
    x = d.get('built') if isinstance(d.get('built'), dict) else {}
    n, some = x.get('numbers') if isinstance(x.get('numbers'), dict) else {}, lambda v: v if isinstance(v, list) else []
    head, text = plain(x.get('head'), 120), [t for t in (plain(v, 700) for v in some(x.get('text'))) if t][:3]
    if not head or not text:
        return None
    rows = [{k: plain(y.get(k), 40) for k in ('name', 'before', 'now')} for y in some(n.get('rows')) if isinstance(y, dict) and plain(y.get('name'), 40) and plain(y.get('now'), 40)][:5]
    words = lambda d, keys: {k: plain(d.get(k), 400) for k in keys if plain(d.get(k), 400)}
    return {'head': head, 'text': text, **({'numbers': {'rows': rows, **words(n, ('what', 'note'))}} if rows else {}), **words(x, ('watch', 'made'))}


def read_review(d, results, key, built=True):
    """A review as Claude wrote it, checked and cut to what the city keeps: what it tried, what has to be fixed first, the
    rest, the name of its picture when there is one, and how the work was built, with whose words those are: the builder's
    as they were (checked), put right (righted), or the reviewer's own (told)."""
    picture, story = results / ('review-' + key + '.png'), read_built(d) if built else None
    rows = lambda k, a, b, na, nb: [{a: plain(x.get(a), na), **({b: plain(x.get(b), nb)} if plain(x.get(b), nb) else {})}
                                    for x in (d.get(k) if isinstance(d.get(k), list) else []) if isinstance(x, dict) and plain(x.get(a), na)][:REVIEW_ROWS[k]]
    try:
        seen = 0 < picture.stat().st_size <= PICTURE_MAX
    except OSError:
        seen = False
    return {'tried': plain(d.get('tried'), 800), 'critical': rows('critical', 'title', 'why', 160, 400), 'rest': rows('rest', 'title', 'text', 160, 600),
            **({'picture': picture.name} if seen else {}), **({'built': {**story, 'by': 'told' if not told(results, key) else 'checked' if told(results, key) == story else 'righted'}} if story else {})}


def read_report(d):
    """What a finished task says for the user's report: a sentence or two on what changed, else its summary, and what it
    decided on its own that they may want to change, one hard to undo first."""
    x = d.get('report') if isinstance(d.get('report'), dict) else {}
    rows = [{'what': plain(y.get('what'), 240), **({'why': plain(y.get('why'), 400)} if plain(y.get('why'), 400) else {}), **({'hard': True} if y.get('hard') is True else {})}
            for y in (x['decisions'] if isinstance(x.get('decisions'), list) else []) if isinstance(y, dict) and plain(y.get('what'), 240)][:REPORT_ROWS]
    return {'text': plain(x.get('text'), 500) or plain(d.get('summary'), 300), **({'decisions': sorted(rows, key=lambda y: not y.get('hard'))} if rows else {})}


def answers_of(folder, name):
    """What tells a round's answers apart, picks and notes both, once none of its questions is open; '' until then. The
    wizard writes them into the round's own file as they are given. A brainstorm is never answered whole that way."""
    d = load_json(folder / ROUNDS / name)
    m = (d or {}).get('meta')
    if not isinstance(m, dict) or m.get('tool') != 'decision-wizard' or m.get('kind') == 'brainstorm' or not isinstance(d.get('answers'), list):
        return ''
    if not (isinstance(m.get('total'), int) and m['total'] > 0 and m.get('open') == 0):
        return ''
    return hashlib.sha256(json.dumps(d['answers'], sort_keys=True).encode('utf-8')).hexdigest()[:16]


def take_asks(folder, name, kind, fine):
    """The city's asks of one kind (t3/<name>-<id>.json), each taken once, oldest first. An ask names what to move, never
    what to say: the words are the watcher's own."""
    try:
        files = sorted((folder / SUB).glob(name + '-*.json'))
    except Exception:
        files = []
    out, now = [], time.time() * 1000
    for f in files:
        d = load_json(f)
        try:
            f.unlink()
        except Exception:
            continue
        at = d.get('at') if d else None
        if not d or d.get('app') != APP or d.get('kind') != kind or not isinstance(at, (int, float)) or abs(now - at) > GO_STALE or not fine(d):
            watch_log('Left out ' + f.name + ': not an ask Nullovation City wrote, or too old.')
            continue
        out.append((at, d))
    return [d for _, d in sorted(out, key=lambda x: x[0])]


def named(d, *keys):
    return all(isinstance(d.get(k), str) and TASK_KEY.match(d[k]) for k in keys)


def take_goes(folder):
    """The asks to carry on (t3/go-<id>.json): the attack, and the task's key or finish."""
    return [(d['attack'], d['key']) for d in take_asks(folder, 'go', 't3-attack-go', lambda d: named(d, 'attack', 'key'))]


def take_lets(folder):
    """The asks to let go of a task, or to stop the whole attack (t3/let-<id>.json, 1.0.21): the attack, and the task's
    key, or None for all of it."""
    return [(d['attack'], d['key'] if d['do'] == 'let' else None) for d in take_asks(folder, 'let', 't3-attack-let',
            lambda d: d.get('do') == 'stop' and named(d, 'attack') or d.get('do') == 'let' and named(d, 'attack', 'key'))]


def take_tunes(folder):
    """The asks about how a running attack goes on (t3/tune-<id>.json, 1.0.23): a task's model and effort, or its merges'
    or its reviews' (do agent), or the waves after it no longer starting by themselves (do alone); since 1.0.24 Extra
    review on or off for what is not reviewed yet (do review), and one task on without its review (do skip); and I read the
    code first on or off for the merges still to come (do readFirst); and Wait, on a task that would go on a minute after
    its round was answered (do hold); and I'm leaving and I'm back, told to its leader (do leave, do back)."""
    return take_asks(folder, 'tune', 't3-attack-tune', lambda d: d.get('do') in ('alone', 'leave', 'back') and named(d, 'attack')
                     or d.get('do') == 'look' and named(d, 'attack', 'key') and isinstance(d.get('on'), bool) and (d['key'] != WHOLE_KEY or not d['on'] or d.get('of') in WHOLES)
                     or d.get('do') in ('review', 'readFirst') and named(d, 'attack') and isinstance(d.get('on'), bool) or d.get('do') in ('skip', 'hold') and named(d, 'attack', 'key')
                     or d.get('do') == 'agent' and named(d, 'attack', 'key') and bool(d.get('model')) and not read_agent(d, '')[1])


def take_ones(folder):
    """The asks about an attack whose branch came back (t3/one-<id>.json): try it, back to where the folder was, take a task
    out, keep it, or throw it away: (the attack, what, the task's key or None)."""
    return [(d['attack'], d['do'], d.get('key')) for d in take_asks(folder, 'one', 't3-attack-one',
            lambda d: d.get('do') in ONE_DOES and named(d, 'attack') and (d['do'] != 'out' or named(d, 'key')))]


def credit_prompt(run, sha, key, results):
    return '\n'.join(['Project: ' + run['project'], '',
                      'The commit ' + sha + ' credits Claude, in its author, its committer or its message. No commit may: amend it so it does not, '
                      'then write your result again.', '', '- Your result file: ' + str(results / ('merge-' + key + '.json'))])


def credits_claude(folder, sha):
    code, out, _ = git(folder, 'log', '-1', '--format=%an%n%ae%n%cn%n%ce%n%B', sha)
    if code != 0:
        return False
    who = out.splitlines()[:4]
    return bool(CREDIT.search(out)) or any(re.search(r'\bclaude\b|anthropic', w, re.I) for w in who)


def drop_branch(run, t):
    """A merged task's copy of the folder and its branch go: git's own worktree, then the branch. The branch an earlier
    attack left its work on goes too, when this one started from it, unless its copy holds files never committed."""
    folder, old = run['folder'], t.get('from')
    had = branch_work(folder, old, run['base']) if old else None
    if had and had['there'] and had['changes']:
        watch_log('Kept the branch ' + old + ': its copy holds files never committed.')
        old = None
    drop_copies(folder, [t['branch']] + ([old] if had and had['there'] and old else []))


def settle_later(tid, now):
    """A thread of the watcher's own to settle: put with the city's asks, so it settles once its turn has ended."""
    items, done = read_organize()
    items[tid] = {'do': 'settle', 'at': now}
    write_organize(items, done)


def drop_review(run, t, now):
    """A review's own copy of the folder goes, with its branch, since nothing in it is anyone's work; and its
    conversation is settled in T3, as a ticked task's are. Once its task is merged or let go of."""
    rv = t.get('review') or {}
    branch = rv.pop('branch', None)
    if branch and git(run['folder'], 'rev-parse', '--verify', '-q', 'refs/heads/' + branch)[0] == 0:
        drop_copies(run['folder'], [branch])
    if branch and rv.get('thread'):
        settle_later(rv['thread'], now)


def drop_copies(folder, branches, keep=False):
    """Each branch's copy of the folder goes, and the branch with it; keep: the copies alone. Returns the branches that are
    still there, as one whose copy a program still holds."""
    left = []
    for branch in branches:
        path = copy_of(folder, branch)
        if path:
            c, err = remove_copy(folder, path)
            if c != 0:
                watch_log('Could not remove the copy ' + path + ': ' + err[:200])
        if keep:
            continue
        c, _, err = git(folder, 'branch', '-D', branch)
        if c != 0 and git(folder, 'rev-parse', '--verify', '-q', 'refs/heads/' + branch)[0] == 0:
            left.append(branch)
            watch_log('Could not delete the branch ' + branch + ': ' + err[:200])
    return left


# ---------- a copy that came back (his task "Clean up the copy of the folder a question brings back") ----------
# A merged task's copy of the folder and its branch go at its merge. When its conversation is used again, as to ask how
# something works, T3 makes both anew, the branch from the one the building's folder is on. So the watcher looks for them once
# a minute, and takes them away once the conversation has been quiet for ten minutes, but only when nothing would be lost: no
# file there waits uncommitted, and every commit there is on a branch that is no attack's. A change asked for after the merge
# and not in yet stays, with its copy, until it is. T3 makes them again the next time the conversation is used.
def place_of(run, branch):
    """A branch of an attack and the building's folder it belongs to, the folder written one way however the city named it."""
    return os.path.normcase(os.path.normpath(home_of(run)['folder'])), branch


def merged_tasks(runs):
    """The merged tasks whose copies went, {(the building's folder, the branch): the conversation}, the newest last: those of
    the attacks kept now, and of the ones before them. A one-click attack's only once it is over: until then each branch
    stays, for a task taken out."""
    path = local_dir() / COPIES_FILE
    had = (load_json(path) or {}).get('tasks')
    had = [t for t in had if isinstance(t, dict) and all(isinstance(t.get(k), str) and t[k] for k in ('folder', 'branch', 'thread')) and BRANCH.match(t['branch'])] if isinstance(had, list) else []
    known = {(t['folder'], t['branch']): t['thread'] for t in had}
    was = dict(known)
    for run in sorted(runs.values(), key=lambda r: r.get('started', 0)):
        for t in run['tasks'].values() if not run.get('home') or run.get('state') == 'finished' else []:
            if t.get('state') == 'merged' and t.get('thread') and BRANCH.match(t.get('branch') or ''):
                known[place_of(run, t['branch'])] = t['thread']
    if known != was:
        known = dict(list(known.items())[-COPIES_MOST:])
        tmp = path.with_suffix('.tmp')
        tmp.write_text(json.dumps({'tasks': [{'folder': f, 'branch': b, 'thread': x} for (f, b), x in known.items()]}), encoding='utf-8')
        os.replace(tmp, path)
    return known


# ---------- a review of everything together, and one asked for by hand (his task "Make Extra report a glorious feature") ----------
# Extra Review, Round 2, parts 12 and 14. Besides each finished task before its merge, a second Claude looks at three more
# things, each a conversation in a copy of the folder of its own: what a wave merged, or the whole attack, all of it together,
# while the full tests run, and the push waits for both (whole); a task that is merged already (task); and work Claude left
# to commit (commit), both when he presses Review it. Each comes once. What it finds has to be fixed goes back first: into
# the merge conversation, as one more commit before the push, while the attack runs, or to the Claude that built what waits
# to be committed. In an attack that is over nothing starts by itself: the city asks him. They are kept here apart from the
# attacks (t3-looks.json), since a review asked for by hand may belong to none that runs.
LOOKS_FILE = 't3-looks.json'
LOOK_OVER = ('done', 'let')
LOOK_KINDS = ('whole', 'task', 'commit')
LOOK_FILES = 200                              # the most files of one commit message that are looked at


def read_looks():
    d = (load_json(local_dir() / LOOKS_FILE) or {}).get('looks')
    return {k: v for k, v in d.items() if TASK_KEY.match(k) and isinstance(v, dict) and v.get('kind') in LOOK_KINDS and v.get('state')} if isinstance(d, dict) else {}


def keep_looks(change):
    """The reviews' file changed in one go: the helper that starts one and the watcher that moves them are two programs."""
    with alone('t3-looks'):
        looks = read_looks()
        change(looks)
        out = local_dir() / LOOKS_FILE
        tmp = out.with_suffix('.tmp')
        tmp.write_text(json.dumps({'looks': looks}), encoding='utf-8')
        os.replace(tmp, out)


def look_branch(v):
    return 'attack/review-' + re.sub(r'[^a-z0-9]', '', v['id'].lower())[-40:]


def snapshot(folder, files):
    """Work that waits to be committed, as a commit on no branch: the files the commit message names as they stand in the
    folder, over its last commit. It is made with an index of its own, so neither the folder nor what is staged there
    changes. (its id, None), or (None, why)."""
    there = uncommitted(folder)
    names = [f for f in dict.fromkeys(f.replace('\\', '/') for f in files) if f in there]
    if not names:
        return None, 'Nothing of that commit is left in its folder: it may be committed already.'
    own = pathlib.Path(tempfile.mkdtemp(prefix='nc-index-'))
    try:
        ix = own / 'index'
        for args in (['read-tree', 'HEAD'], ['--literal-pathspecs', 'add', '-A', '--', *names], ['write-tree']):
            code, out, err = git(folder, *args, index=ix)
            if code != 0:
                return None, 'git could not read what waits there: ' + err[:200]
        code, sha, err = git(folder, 'commit-tree', out, '-p', 'HEAD', '-m', 'What waits to be committed, for its review')
        return (sha, None) if code == 0 and SHA.match(sha) else (None, 'git could not read what waits there: ' + err[:200])
    finally:
        shutil.rmtree(own, ignore_errors=True)


def look_prompt(v, results, again=False):
    """What a review of all of an attack's work together, of a merged task, or of work that waits to be committed is told.
    It is headed as the review of a task is, and asked for the same; only what it looks at is its own."""
    whole, commit = v['kind'] == 'whole', v['kind'] == 'commit'
    asked = str(v.get('ask') or '').strip()
    return '\n'.join([('# Review: ' if commit else '# Attack review: ') + v['title'], 'Project: ' + v['project'], '',
                      *(['Go on with this review: your last turn ended before it was done.', ''] if again else []),
                      *(['Every task ' + ('of this wave' if v.get('of') == 'wave' else 'of this attack') + ' was built by a Claude of its own and merged, one after another. Look at all of it together, '
                         'before it is pushed, as the nullovation-city skill\'s references/review.md says under Everything together: what shows only once the tasks are in one place. Each was '
                         'looked at alone or left out on purpose, so do not review them one by one again.', '', 'The tasks, each with its commit:', *v.get('tasks', []), ''] if whole else
                        ['Another Claude built this, and ' + ('it waits for the user to commit it' if commit else 'it is merged already') + '. You never saw the work: the user asks you to review it once, as the nullovation-city skill\'s '
                         'references/review.md says.', '']),
                      'You are in a copy of the folder of your own, which holds the work and is thrown away after. Never touch ' + v['folder'] + ', and commit, merge and push nothing.', '',
                      '- What changed: git diff ' + v['from'] + '..' + v['to'],
                      *review_asks(results, v['key'], 'It goes back to be fixed, and nobody reviews it again, so be sure of each. Most work has none.',
                                   'before it is ' + ('committed' if commit else 'pushed') if whole or commit else 'soon', not whole),
                      *(['What the task asked, as the user sent it. It was not sent to you: build nothing, and send the city no update.', '', *('> ' + line if line.strip() else '>' for line in asked.splitlines())]
                        if asked else ['Build nothing, and send the city no update.'])])


def look_fix_prompt(v, results, again=False):
    """What such a review found has to be fixed: to the merge conversation, before the push, or to the Claude whose work
    waits to be committed."""
    n, commit = len((v.get('review') or {}).get('critical') or []), v['kind'] == 'commit'
    what = 'everything this attack merged' if v['kind'] == 'whole' else 'the work you left to commit' if commit else 'the task \u201c' + v['title'] + '\u201d, which you merged'
    return '\n'.join([*([] if commit else ['# Attack merge: ' + v['project']]), 'Project: ' + v['project'], '',
                      ('Go on fixing what the review found: your last turn ended before that was done. Look at the folder as it is now first.' if again else
                       'A second Claude that never saw the work reviewed ' + what + '. It found ' + (str(n) + ' problems' if n != 1 else '1 problem') + ' to fix before it is ' + ('committed' if commit else 'pushed') + '.')
                      + ' They are under "critical" in its review file. See each one happen, then fix those and only those, the cause of each. Leave the rest of the review alone: the user decides about it.', '',
                      *(['Fix them in ' + v['folder'] + ' and run the tests for what you changed. Commit nothing. Then send the city the whole commit message again, as the nullovation-city skill\'s references/commit.md says, '
                         'so it says what is there now. If the user committed the work meanwhile, what you fixed is a change of its own, with a commit message of its own.'] if commit else
                        ['Fix them in ' + v['folder'] + ', on ' + v['base'] + ', as one more commit, as the nullovation-city skill\'s references/attack.md says under Finishing the attack: its own version and '
                         'changelog entry, never crediting Claude, and the full tests again. Files the user left uncommitted stay as they are. Push nothing: a later prompt asks for it.']), '',
                      '- The review: ' + str(results / ('review-' + v['key'] + '.json')),
                      '- Your result file: ' + str(results / ('fix-' + v['key'] + '.json')), '',
                      'Then write { "result": "fixed", "left": [ { "title": "<the problem\'s title, as the review has it>", "why": "<why it is not one, in plain words>" } ] }. '
                      'Under left goes only a problem you looked at and found is not one; leave it out otherwise. Reply in a few words.'])


def read_look_ask(d, ident):
    """A review asked for by hand, as the city wrote it, checked: (ask, None) or (None, why). Like an attack's start it comes
    with a link, his click on it, since it carries what the task asked."""
    if not d or d.get('app') != APP or d.get('kind') != 't3-look' or d.get('id') != ident:
        return None, 'The review is not one Nullovation City wrote.'
    at, where, kind = d.get('at'), d.get('folder'), d.get('of')
    if not isinstance(at, (int, float)) or abs(time.time() * 1000 - at) > MAX_AGE * 1000:
        return None, 'The review is too old to start: ask for it again in the city.'
    if kind not in ('task', 'commit') or not named(d, 'look', 'attack', 'key'):
        return None, 'The review has no name the helper would take.'
    if not isinstance(where, str) or not os.path.isabs(where) or not os.path.isdir(where):
        return None, 'The building\'s folder was not found on this PC: ' + str(where)
    agent, why = read_agent(d, 'The review')
    if why:
        return None, why
    fixer, sha = d.get('fixer') or '', d.get('commit') or ''
    if (fixer and not (isinstance(fixer, str) and SLUG.match(fixer))) or (sha and not (isinstance(sha, str) and SHA.match(sha))):
        return None, 'The review names a thread T3 would not know, or no commit.'
    files = [f for f in d['files'] if isinstance(f, str) and f.strip()][:LOOK_FILES] if isinstance(d.get('files'), list) else []
    ask = d.get('ask') if isinstance(d.get('ask'), str) and len(d['ask']) <= 120000 else ''
    return {'id': d['look'], 'kind': kind, 'attack': d['attack'], 'key': d['key'], 'title': plain(d.get('title'), 200) or 'A task', 'project': plain(d.get('project'), 120) or 'its building', 'folder': where,
            'ask': ask, 'fixer': fixer, 'commit': sha, 'files': files, **({'agent': agent} if agent['provider'] else {})}, None


def start_look(claude, a):
    """Review it: its conversation started, in a copy of the folder made from what it looks at. Returns the answer."""
    fs, run = folder_state(a['folder']), read_attacks().get(a['attack'])
    if not fs.get('ok'):
        return {'ok': False, 'error': fs.get('why') or 'Its folder cannot be read.'}
    if any(v['attack'] == a['attack'] and v['key'] == a['key'] and v['state'] not in LOOK_OVER + ('stopped',) for v in read_looks().values()):
        return {'ok': False, 'error': 'It is being reviewed already.'}
    v = {**{k: a[k] for k in ('id', 'kind', 'attack', 'key', 'title', 'project', 'folder', 'ask', 'fixer')}, **({'agent': a['agent']} if a.get('agent') else {}), 'base': fs['branch'], 'state': 'starting'}
    if a['kind'] == 'commit':
        to, why = snapshot(a['folder'], a['files'])
        if not to:
            return {'ok': False, 'error': why}
        v.update({'from': fs['head'], 'to': to})
    else:
        sha = ((run or {}).get('tasks') or {}).get(a['key'], {}).get('commit') or a['commit']
        to = git(a['folder'], 'rev-parse', '--verify', '-q', sha + '^{commit}')[1] if sha else ''
        first = git(a['folder'], 'rev-parse', '--verify', '-q', to + '^')[1] if to else ''
        if not first:
            return {'ok': False, 'error': 'Its commit was not found in its folder.'}
        v.update({'from': first, 'to': to})
    began = begin_look(claude, v)
    if v['state'] == 'starting' or not began.get('ok'):
        return {'ok': False, 'error': began.get('error') or 'T3 did not start it.', **({'down': True} if began.get('down') else {})}
    keep_looks(lambda looks: looks.update({v['id']: v}))
    return {'ok': True, 'look': v['id'], 'thread': v['thread'], 'env': environment_id()}


def begin_look(claude, v):
    """A review's conversation, started in a copy of the folder of its own, made from a branch at what it looks at. What an
    earlier review of the same thing left is gone first. Returns T3's answer, and says on v how it stands."""
    results, now, branch = results_dir(claude, v['attack']), int(time.time() * 1000), look_branch(v)
    results.mkdir(parents=True, exist_ok=True)
    for name in ('review-' + v['key'] + '.json', 'review-' + v['key'] + '.png', 'fix-' + v['key'] + '.json'):
        try:
            (results / name).unlink()
        except OSError:
            pass
    drop_copies(v['folder'], [b for b in (branch, branch + '-from') if git(v['folder'], 'rev-parse', '--verify', '-q', 'refs/heads/' + b)[0] == 0])
    git(v['folder'], 'branch', branch + '-from', v['to'])
    agent = v.get('agent') or {}
    got = start_thread({'folder': v['folder'], 'message': look_prompt(v, results), 'title': (('Review: ' if v['kind'] == 'commit' else 'Attack review: ') + v['title'])[:80], 'provider': agent.get('provider', ''),
                        'model': agent.get('model', ''), 'effort': agent.get('effort', ''), 'ultracode': agent.get('ultracode'), 'worktree': branch + '-from', 'branch': branch})
    v.update({'step': 'review', 'started': v.get('started') or now, 'since': now})
    if got.get('ok'):
        v.update({'state': 'reviewing', 'thread': got['thread'], 'review': {}, 'asked': now, 'went': now})
        v.pop('why', None)
    elif got.get('down'):
        v['state'] = 'starting'                   # T3 closed meanwhile: asked again at the next look
    else:
        v.update({'state': 'stopped', 'why': str(got.get('error') or 'T3 did not start it.')[:300]})
    if not got.get('ok'):
        drop_copies(v['folder'], [branch + '-from'])
    return got


class Looks:
    def __init__(self, folder):
        self.folder, self.items, self.had, self.was = folder, {}, set(), ''

    def load(self):
        self.items = read_looks()
        self.had, self.was = set(self.items), json.dumps(self.items, sort_keys=True)

    def keep(self, now):
        """Kept in AppData, with what the helper started meanwhile, and said for watch.json as long as an attack is."""
        self.items = {k: v for k, v in self.items.items() if v['state'] not in LOOK_OVER or now - v.get('ended', now) <= ATTACK_KEEP}
        if json.dumps(self.items, sort_keys=True) != self.was:
            def put(kept):
                for k, v in kept.items():
                    if k not in self.had or (k in self.items and v.get('started', 0) > self.items[k].get('started', 0)):
                        self.items[k] = v
                kept.clear()
                kept.update(self.items)
            keep_looks(put)
        env, view = environment_id(), lambda d, keys: {k: d[k] for k in keys if d.get(k) not in (None, '', {})}
        return [{**view(v, ('id', 'kind', 'of', 'attack', 'key', 'title', 'project', 'state', 'stateAt', 'step', 'thread', 'fixer', 'why', 'back', 'started', 'ended')), 'env': env,
                 **({'review': view(v['review'], ('at', 'tried', 'critical', 'rest', 'built', 'picture', 'fixedAt'))} if (v.get('review') or {}).get('at') else {})}
                for v in sorted(self.items.values(), key=lambda v: v.get('started', 0))]

    def of(self, run):
        """The reviews an attack's push waits for: those of what it merged that are not over."""
        return [v for v in self.items.values() if v['attack'] == run['id'] and v['kind'] != 'commit' and v['state'] not in LOOK_OVER]

    def fixing(self, run):
        """Whether the merge conversation is fixing what one of them found, or is about to: no merge starts meanwhile."""
        return any(v.get('step') == 'fix' for v in self.of(run))

    def threads(self):
        return {v.get('thread') for v in self.items.values() if v['state'] not in LOOK_OVER} | {v.get('fixer') for v in self.items.values() if v['state'] not in LOOK_OVER and v.get('step') == 'fix'}

    def whole(self, w, run, now):
        """Everything a wave merged, or the attack from its start, looked at while the full tests run."""
        folder, head = run['folder'], git(run['folder'], 'rev-parse', run['base'])[1]
        since = (run.get('root') if run['whole'] == 'final' else '') or run['head']
        for v in self.of(run):
            if v['kind'] == 'whole':              # it was at the last step before, and a task joined: looked at again, all of it
                self.end(w, v, now, 'let')
        v = {'id': ('w-' + run['id'])[:40], 'kind': 'whole', 'of': run['whole'], 'attack': run['id'], 'key': WHOLE_KEY, 'title': 'Everything together', 'project': run['project'], 'folder': folder, 'base': run['base'],
             'from': since, 'to': head, 'agent': run.get('reviewAgent') or {k: run.get(k) for k in ('provider', 'model', 'effort', 'ultracode')}, 'state': 'starting', 'started': now, 'step': 'review',
             'tasks': ['- ' + line for line in git(folder, 'log', '--reverse', '--format=%h %s', since + '..' + head)[1].splitlines()][:60]}
        self.items[v['id']] = v
        begin_look(self.folder, v)

    def end(self, w, v, now, state='done'):
        """Over: its copy of the folder goes, and its conversation is settled. One let go of is stopped first."""
        if state == 'let' and v.get('thread') and w.at_it(v['thread']):
            w.halt(v, [v['thread']], now)
        drop_copies(v['folder'], [b for b in (look_branch(v), look_branch(v) + '-from') if git(v['folder'], 'rev-parse', '--verify', '-q', 'refs/heads/' + b)[0] == 0])
        if v.get('thread'):
            settle_later(v['thread'], now)
        for k in ('why', 'back', 'asked', 'ran', 'halts', 'ask', 'agent', 'tasks'):
            v.pop(k, None)
        v.update({'state': state, 'ended': now})

    def asked(self, w, goes, tunes, runs, now):
        """What he pressed on one: Carry on, or Go on without it."""
        for v in [v for v in self.items.values() if v['state'] not in LOOK_OVER]:
            at, run = (v['attack'], v['key']), runs.get(v['attack'])
            if any(d['do'] == 'skip' and (d['attack'], d['key']) == at for d in tunes) and v['state'] in ('stopped', 'waiting', 'starting'):
                self.end(w, v, now, 'done' if (v.get('review') or {}).get('at') else 'let')
            elif at in goes and v['state'] in ('stopped', 'waiting'):
                self.again(w, v, run, now)

    def again(self, w, v, run, now):
        results = results_dir(self.folder, v['attack'])
        if v.get('step') == 'fix':
            self.fix(w, v, run, now, True)
        elif not v.get('thread'):
            begin_look(self.folder, v)
        else:
            got = send_to_thread({'thread': v['thread'], 'message': look_prompt(v, results, True)})
            if got.get('ok'):
                for k in ('why', 'back', 'ran'):
                    v.pop(k, None)
                v.update({'state': 'reviewing', 'asked': now, 'went': now})
            else:
                v['why'] = str(got.get('error') or 'T3 did not take it.')[:300]

    def fixer(self, v, run):
        """Who fixes what it found: the Claude whose work waits to be committed, or the merge conversation of an attack that is
        not pushed yet. '' for anything else: it comes to the user."""
        if v['kind'] == 'commit':
            return v.get('fixer') or ''
        f = (run or {}).get('finish') or {}
        fine = run and not run.get('stop') and (run.get('state') == 'running' or (run.get('state') == 'finishing' and f.get('waits') and not f.get('pushing')))
        return ((run.get('merge') or {}).get('thread') or '') if fine else ''

    def fix(self, w, v, run, now, again=False):
        """Sent once whoever fixes it has nothing else at hand: no merge half way, and the full tests done."""
        tid = self.fixer(v, run)
        if not tid:
            self.end(w, v, now)                   # the attack went on without it: what it found is the user's to answer
            return
        m, f = (run or {}).get('merge') or {}, (run or {}).get('finish') or {}
        if w.at_it(tid) or (v['kind'] != 'commit' and (m.get('current') or (run['state'] == 'finishing' and not f.get('tested')))):
            return
        results = results_dir(self.folder, v['attack'])
        if not again:
            v['was'] = git(v['folder'], 'rev-parse', v['base'])[1]
        got = send_to_thread({'thread': tid, 'message': look_fix_prompt(v, results, again)})
        for k in ('why', 'back', 'ran'):
            v.pop(k, None)
        v['by'] = tid
        if got.get('ok'):
            v.update({'state': 'fixing', 'asked': now, 'went': now})
        else:
            v.update({'state': 'stopped', 'why': str(got.get('error') or 'T3 did not take it.')[:300]})

    def reviewed(self, w, v, run, st, again, now):
        r = w.result({'id': v['attack']}, 'review-' + v['key'] + '.json', v.get('went'))
        said = r['result'] if r else ''
        if said != 'reviewed':
            return w.not_yet(v, v.get('thread'), st, again, now, plain(r.get('why'), 300) if said == 'waiting' else None, 'Its turn ended without a review.')
        v['review'] = {**read_review(r, results_dir(self.folder, v['attack']), v['key'], v['kind'] != 'whole'), 'at': now}
        if v['review']['critical'] and self.fixer(v, run):
            v['step'] = 'fix'
            return 'fix'                          # waits for its turn there
        self.end(w, v, now)
        return None

    def fixed(self, w, v, run, st, again, now):
        r = w.result({'id': v['attack']}, 'fix-' + v['key'] + '.json', v.get('went'))
        said, words = r['result'] if r else '', 'Its turn ended without saying the problems are fixed.'
        if said == 'fixed':
            left = {plain(x.get('title'), 160).lower(): plain(x.get('why'), 400) or 'Claude looked again and found it is none.' for x in (r.get('left') if isinstance(r.get('left'), list) else []) if isinstance(x, dict)}
            crit = v['review']['critical']
            stay = [c for c in crit if c['title'].lower() in left]
            if v['kind'] == 'commit' or len(stay) == len(crit) or git(v['folder'], 'rev-parse', v['base'])[1] != v.get('was'):
                for c in stay:
                    c['left'] = left[c['title'].lower()]
                v['review']['fixedAt'] = now
                self.end(w, v, now)
                return None
            words = 'It says fixed, but nothing was committed since the review.'
        return w.not_yet(v, v.get('by'), st, again, now, plain(r.get('why'), 300) if said in ('waiting', 'stuck') else None, words)

    def step(self, w, goes, tunes, now):
        """Each one moved on, while T3 is open."""
        runs = read_attacks()
        self.asked(w, goes, tunes, runs, now)
        for v in [v for v in self.items.values() if v['state'] not in LOOK_OVER]:
            try:
                self.move(w, v, runs.get(v['attack']), now)
            except Exception as e:
                watch_log('The review of ' + str(v.get('title')) + ' did not move on: ' + str(e))

    def move(self, w, v, run, now):
        was = v['state']
        if was == 'starting':
            begin_look(self.folder, v)
        elif was == 'fix':
            self.fix(w, v, run, now)
        else:
            tid = v.get('by') if v.get('step') == 'fix' else v.get('thread')
            st = w.status(tid)
            if st in ACTIVE:
                for k in ('back', 'asked'):
                    v.pop(k, None)
                waits = w.waits(tid)
                v['state'] = 'waiting' if st == 'waiting' and not waits else 'fixing' if v.get('step') == 'fix' else 'reviewing'
                v.pop('why', None)
                if waits:
                    v['why'] = '; '.join(waits)
            elif st:
                latest = str((w.all.get(tid) or {}).get('latestRunId') or '')
                again = bool(v.get('ran')) and latest != v['ran']       # a turn began since it last stood still, and ended between two looks
                if again and was in ('waiting', 'stopped'):
                    v['went'] = v.get('stateAt', now) + OLD_BY
                v['ran'] = latest
                state = (self.fixed if v.get('step') == 'fix' else self.reviewed)(w, v, run, st, again, now)
                if state:
                    v['state'] = state
        if v['state'] != was:
            v['stateAt'] = now
            if was in ('stopped', 'waiting') and v['state'] in ('reviewing', 'fixing'):
                v['went'] = now                   # at it again after it stood still: an older word of its is its last turn's
        alone = run and (w.left(run) or (run.get('one') or {}).get('kind') == 'rushed')      # left to its leader: what stands still goes on once by itself, then without a review
        if alone and v.get('step') == 'review' and v['state'] in ('stopped', 'waiting') and not (v.get('back') or 0) > now and now - v.get('stateAt', now) > LEAVE_WAIT:
            if v.get('tried'):
                self.end(w, v, now, 'let')
            else:
                v['tried'] = True
                self.again(w, v, run, now)


MODELS_EVERY = 60.0                           # seconds between reads of T3's models (1.0.13)


def model_selection(sel):
    """A model selection as T3 keeps it ({instanceId, model, options}, its options a list of {id, value} or an object),
    as the city reads it: its provider, model and effort, and Ultracode when it is on. None when it names no model."""
    if not isinstance(sel, dict) or not isinstance(sel.get('model'), str) or not SLUG.match(sel['model']):
        return None
    opts = sel.get('options')
    if isinstance(opts, list):
        opts = {o.get('id'): o.get('value') for o in opts if isinstance(o, dict)}
    opts = opts if isinstance(opts, dict) else {}
    prov, effort = str(sel.get('instanceId') or sel.get('provider') or ''), opts.get('effort')
    return {'provider': prov if SLUG.match(prov) else '', 'model': sel['model'], **({'effort': effort} if effort in EFFORTS else {}),
            **({'ultracode': True} if opts.get('ultracode') is True else {})}


def claude_models(caps):
    """Claude's models from T3's orchestrator_capabilities, in T3's order (T3 New Models, Round 1, C1: Claude only):
    each one's id, label, the efforts T3 offers for it, its default effort and whether it takes Ultracode."""
    out = []
    for p in (caps.get('providers') if isinstance(caps, dict) else None) or []:
        if not isinstance(p, dict) or p.get('driverKind') != 'claudeAgent' or not SLUG.match(str(p.get('providerInstanceId') or '')):
            continue
        for m in p.get('models') or []:
            if not isinstance(m, dict) or not SLUG.match(str(m.get('id') or '')):
                continue
            eff = next((o for o in m.get('options') or [] if isinstance(o, dict) and o.get('id') == 'effort'), None)
            out.append({'provider': p['providerInstanceId'], 'id': m['id'], 'label': str(m.get('label') or m['id'])[:60],
                        'ultracode': any(isinstance(o, dict) and o.get('id') == 'ultracode' for o in m.get('options') or []),
                        **({'efforts': [v for v in eff.get('values') or [] if v in EFFORTS], 'effort': eff.get('default') if eff.get('default') in EFFORTS else ''}
                           if eff else {'efforts': []})})
    return out[:60]


def claude_accounts(caps):
    """T3's Claudes, each signed in to its own account, in T3's order and by the names T3 gives them (Claude Account,
    Round 1): those that list a model. One turned off in T3 lists none."""
    out = []
    for p in (caps.get('providers') if isinstance(caps, dict) else None) or []:
        if isinstance(p, dict) and p.get('driverKind') == 'claudeAgent' and SLUG.match(str(p.get('providerInstanceId') or '')) \
                and any(isinstance(m, dict) and SLUG.match(str(m.get('id') or '')) for m in p.get('models') or []):
            out.append({'id': p['providerInstanceId'], 'name': str(p.get('displayName') or p['providerInstanceId'])[:40]})
    return out[:12]


FIRST_CLAUDE = 'claudeAgent'                  # the Claude every T3 has
ACCOUNT_FILE = 'account.json'                 # in the Claude folder's t3: the Claude account the city is on, as he picked it


def own_account(tid, provider):
    """The Claude a conversation goes on with: the one it started on, whatever he picked later (Claude Account, Round 1,
    p3). The model asked for names one of T3's Claudes; when the watcher knows the thread runs on another, that one is
    named in its place. Another agent, or a thread the watcher does not list, goes as asked."""
    folder = claude_folder()
    w = load_json(pathlib.Path(folder) / SUB / WATCH_FILE) if folder else None
    if not isinstance(w, dict):
        return provider
    ids = [a.get('id') for a in w.get('accounts') or [] if isinstance(a, dict)]
    own = next((t.get('account') for t in w.get('threads') or [] if isinstance(t, dict) and t.get('id') == tid), None)
    return own if provider in ids and own in ids else provider


def picked_account(folder=None, when=False):
    """The Claude account he picked in the city, as its file in the Claude folder names it, or ''; with when, also the
    time of the pick. The file names an account and nothing else: the city writes it at his click."""
    folder = folder or claude_folder()
    d = load_json(pathlib.Path(folder) / SUB / ACCOUNT_FILE) if folder else None
    ok = isinstance(d, dict) and d.get('app') == 'nullovation-city' and d.get('kind') == 't3-account' and isinstance(d.get('account'), str) and SLUG.match(d['account'])
    pick = d['account'] if ok else ''
    return (pick, d['at'] if ok and isinstance(d.get('at'), int) else 0) if when else pick


def city_account(folder=None):
    """The Claude account the city is on: { id, ids, defaults, models }, its id, every Claude's id, and T3's default
    models and each Claude's models as the watcher last wrote them; None while he has picked none, while T3 has fewer
    than two Claudes, or once T3 no longer lists the one he picked (p4: the city is on T3's first Claude then, and the
    pick holds again when T3 lists it again)."""
    folder = folder or claude_folder()
    pick = picked_account(folder)
    w = load_json(pathlib.Path(folder) / SUB / WATCH_FILE) if pick else None
    if not isinstance(w, dict):
        return None
    ids = [a['id'] for a in w.get('accounts') or [] if isinstance(a, dict) and isinstance(a.get('id'), str) and SLUG.match(a['id'])]
    if len(ids) < 2 or pick not in ids:
        return None
    return {'id': pick, 'ids': ids, 'defaults': w.get('defaults') if isinstance(w.get('defaults'), dict) else {},
            'models': [m for m in w.get('models') or [] if isinstance(m, dict) and isinstance(m.get('id'), str)]}


def default_of(folder, defaults):
    """T3's default model for a folder, as the watcher wrote it: the default of the T3 project that holds it, the
    deepest, else the PC's."""
    key = lambda f: str(f or '').replace('/', '\\').rstrip('\\').lower()
    k, best = key(folder), None
    for x in defaults.get('projects') or []:
        r = key(x.get('folder')) if isinstance(x, dict) else ''
        if r and k and (k == r or k.startswith(r + '\\')) and (best is None or len(r) > len(key(best.get('folder')))):
            best = x
    d = best or defaults.get('global')
    return d if isinstance(d, dict) and isinstance(d.get('model'), str) and SLUG.match(d['model']) else None


def model_there(model, acct):
    """A model as the account the city is on lists it: itself, else that account's newest of its kind (one Claude can
    list what another does not), else as asked, and T3 says why it will not."""
    own = [m['id'] for m in acct['models'] if m.get('provider') == acct['id']]
    kind = re.match(r'claude-[a-z]+', model)
    same = [m for m in own if kind and re.match(r'claude-[a-z]+', m) and re.match(r'claude-[a-z]+', m).group(0) == kind.group(0)]
    if model in own or not same:
        return model
    return max(same, key=lambda m: [int(n) for n in re.findall(r'-(\d+)', m)])


def on_account(s):
    """A thread about to start, on the Claude account the city is on (Claude Account, Round 1): everything the city
    starts follows his one choice. A start that names a Claude names that account; one on T3's default takes the
    default's model and effort there (A1, "The account I picked"), since T3's own default names one Claude. Another
    agent's start, and any start while he has picked none, goes as it came. Only a new thread comes here: one that
    already runs stays on the account it started on."""
    acct = city_account()
    if not acct:
        return s
    if s.get('provider'):
        if s['provider'] not in acct['ids'] or s['provider'] == acct['id']:
            return s
        return {**s, 'provider': acct['id'], 'model': model_there(s['model'], acct)}
    d = default_of(s.get('folder'), acct['defaults'])
    prov = (d or {}).get('provider') or ''
    if not d or prov == acct['id'] or (prov and prov not in acct['ids']) or (not prov and not d['model'].startswith('claude')):
        return s                                  # no default known, already there, or another agent's: T3's own
    return {**s, 'provider': acct['id'], 'model': model_there(d['model'], acct), 'effort': d['effort'] if d.get('effort') in EFFORTS else '',
            'ultracode': d.get('ultracode') is True, 'asDefault': True}


def claude_homes():
    """Each Claude's own folder, by its account's id in T3: where Claude Code keeps its transcripts. T3's settings name
    one for a Claude that has its own (config.homePath); the others use ~/.claude."""
    own = home() / '.claude'
    out = {FIRST_CLAUDE: own}
    d = load_json(t3_home() / 'userdata' / 'settings.json')
    for k, v in ((d.get('providerInstances') if isinstance(d, dict) else None) or {}).items():
        if isinstance(v, dict) and v.get('driver') == 'claudeAgent' and SLUG.match(str(k)):
            at = (v.get('config') or {}).get('homePath') if isinstance(v.get('config'), dict) else None
            out[k] = pathlib.Path(at) if isinstance(at, str) and at.strip() else own
    return out


def t3_default():
    """T3's default model for new threads, the PC's (Settings, Threads, Default model), from T3's own settings file;
    None when T3 picks one by itself."""
    d = load_json(t3_home() / 'userdata' / 'settings.json')
    return model_selection(d.get('defaultModelSelection')) if isinstance(d, dict) else None


def iso_ms(s):
    """An ISO time as milliseconds, or 0."""
    try:
        import datetime
        return int(datetime.datetime.fromisoformat(str(s).replace('Z', '+00:00')).timestamp() * 1000)
    except Exception:
        return 0


# ---------- how much of Claude is used (1.0.18, Claude Usage, Round 1) ----------
# Claude counts two windows on a plan: a session of 5 hours and a week. It says where both stand with each reply, and T3
# writes that into its provider log (a rate_limit_event, its unifiedWindows: utilization from 0 to 1, resetsAt in
# seconds, and rejected once it is out); T3's own cache of them is older but cleaner. The log is let go after about two
# weeks, so how full each week got and the sessions that ran out are kept beside the installed helper. A folder's part
# of the week is worked out from Claude Code's transcripts: every assistant message of the week once, by its id, weighed
# by its model's price.

USAGE_FILE = 't3-usage.json'                  # in AppData: the windows as last seen, the weeks and the sessions out
USAGE_KEPT = 2                                # its v: a file without it may hold every Claude's words as T3's first one's (until 1.3.14)
# Which Claude a line of T3's log is from. Its provider is the kind of agent, "claudeAgent" for every Claude; the account
# is in the session's id: provider-session:provider-instance:claudeAgent_work:thread:...
LOG_ACCOUNT = re.compile(r'^provider-session:provider-instance:([^:]+):')
USAGE_WEEKS = 12                              # how many weeks are kept
USAGE_OUTS = 40                               # and how many sessions that ran out
WINDOWS = {'five_hour': 'session', 'seven_day': 'week'}
WEEK_MS, HOUR_MS = 7 * 86400 * 1000, 3600 * 1000
USAGE_DROP = 5                                # points: a fall of more within one window is Claude starting it over early
USAGE_LIST = 20.0                             # seconds between looks for new transcripts
USAGE_READ = 0.6                              # seconds one look may spend on them, so an attack never waits for a week's reading
USAGE_CHUNK = 8 * 1024 * 1024
USAGE_FOLDERS = 80
# a model's price per million tokens, in and out, when T3's own list of prices has none for it: only their proportions count
PRICES = (('fable', 8.0, 40.0), ('opus', 4.0, 20.0), ('sonnet', 2.0, 10.0), ('haiku', 0.5, 2.5))


def usage_path():
    return local_dir() / USAGE_FILE


CAFE_HEAD = '# Cafe '                             # what a run of the Nullovation Cafe's begins with (cafe_prompt)
CAFE_PART = '\0cafe'                               # and where its cost is kept, apart from every folder


def whole_lines(path, offset, most=None):
    """The whole lines of a file from an offset on, at most about `most` bytes of them, and the offset after them: a
    line still being written waits for its end."""
    with open(path, 'rb') as f:
        f.seek(offset)
        data = f.read() if most is None else f.read(most)
        while most is not None and data and b'\n' not in data:        # a line longer than the chunk: read to its end
            more = f.read(most)
            if not more:
                break
            data += more
    end = data.rfind(b'\n') + 1
    return data[:end].splitlines(), offset + end


def account_skill():
    """The city's skill as the claude.ai account has it: {version, at, github}, or None with none on this PC. Claude Code
    copies the account's skills into ~/.claude/skills/synced/<account>/ and its plugins into ~/.claude/plugins/synced/
    <account>/, and writes .last-complete-round there each time it looked: that is at, in ms. github: the account takes it
    from the city's repository, as a marketplace. With several accounts, the one looked at last counts."""
    rounds = {}
    for kind in ('skills', 'plugins'):
        for mark in (home() / '.claude' / kind / 'synced').glob('*/.last-complete-round'):
            rounds.setdefault(mark.parent.name, {})[kind] = (mark.parent, int(mark.stat().st_mtime * 1000))
    if not rounds:
        return None
    account = rounds[max(rounds, key=lambda a: max(at for _, at in rounds[a].values()))]
    found = []
    for kind, (folder, at) in account.items():
        for pat in ('nullovation-city/SKILL.md',) if kind == 'skills' else ('[!.]*/SKILL.md', '[!.]*/skills/nullovation-city/SKILL.md'):
            for f in folder.glob(pat):
                with open(f, encoding='utf-8', errors='replace') as src:
                    head = src.read(6000).split('\n---', 1)[0]
                v = re.search(r'^\s+version:\s*["\']?(\d+(?:\.\d+)*)', head, re.M)
                if v and re.search(r'^name:\s*["\']?nullovation-city["\']?\s*$', head, re.M):
                    found.append((tuple(map(int, v.group(1).split('.'))), at, v.group(1)))
    if not found:
        return None
    _, at, version = max(found)
    kept = load_json(account['plugins'][0] / '.marketplaces.json') if 'plugins' in account else None
    rows = kept.get('rows') if isinstance(kept, dict) else None
    return {'version': version, 'at': at, 'github': any(isinstance(r, dict) and 'nullovation-city' in json.dumps(r.get('source') or '').lower() for r in rows or [])}


def minute(ms):
    """When a window starts over, to the minute: Claude says it a moment apart from one reply to the next."""
    return round(ms / 60000) * 60000


class UsageOf:
    """One Claude account's usage (Claude Account, Round 1, A2): its session and its week as Claude last said them, and
    each folder's part of its week, from its own transcripts."""
    def __init__(self, kept=None):
        kept = kept if isinstance(kept, dict) else {}
        self.windows = {k: v for k, v in (kept.get('windows') or {}).items() if isinstance(v, dict) and isinstance(v.get('resets'), int)}
        self.weeks = {str(k): v for k, v in (kept.get('weeks') or {}).items() if isinstance(v, (int, float))}
        self.outs = [o for o in kept.get('outs') or [] if isinstance(o, dict) and isinstance(o.get('resets'), int)]
        self.seen = int(kept.get('at') or 0)      # the newest word of Claude's read so far, in ms
        self.cache_at = 0.0                       # T3's cache of this account, as last read
        self.since, self.files, self.queue, self.listed, self.first = 0, {}, [], 0.0, False
        self.messages, self.costs = {}, {}        # a message's id -> (folder, cost); a folder -> its cost this week
        self.cafe = set()                         # the transcripts of the cafe's own runs

    def kept(self):
        return {'at': self.seen, 'windows': self.windows, 'weeks': self.weeks, 'outs': self.outs}

    def take(self, name, used, resets, out, at, cache=False):
        """One word of Claude's on a window. Sessions running side by side say theirs a moment apart and out of order, so
        within one window the highest counts, until it falls by more than USAGE_DROP: Claude started it over early. From
        T3's cache a fall says nothing: T3 brings it up to date a window at a time, so the session in it can be hours
        older than its checkedAt."""
        resets = minute(resets)
        used = 100 if out else min(100, max(0, round(used)))
        if name == 'week':
            k = str(resets)
            self.weeks[k] = max(self.weeks.get(k, 0), used)
            self.weeks = dict(sorted(self.weeks.items(), key=lambda x: int(x[0]))[-USAGE_WEEKS:])
        had = self.windows.get(name)
        if used >= 100 and not any(o['resets'] == resets and o.get('week', False) == (name == 'week') for o in self.outs):
            self.outs = sorted(self.outs + [{'at': at, 'resets': resets, **({'week': True} if name == 'week' else {})}], key=lambda o: o['at'])[-USAGE_OUTS:]
        if had and (at < had.get('at', 0) or cache and resets < had['resets']):
            return
        if had and had['resets'] == resets and (cache or had['used'] - used <= USAGE_DROP):
            used = max(used, had['used'])
        self.windows[name] = {'used': used, 'resets': resets, 'at': at}

    def week_start(self, now):
        w = self.windows.get('week')
        if not w:
            return now - WEEK_MS
        return w['resets'] if w['resets'] <= now else w['resets'] - WEEK_MS

    def shown(self, id_):
        """What the city shows of it."""
        total = sum(self.costs.values())
        top = sorted(((f, c) for f, c in self.costs.items() if f and f != CAFE_PART and c > 0), key=lambda x: -x[1])[:USAGE_FOLDERS]
        out = {'at': self.seen, 'account': id_, **{k: {'used': w['used'], 'resets': w['resets']} for k, w in self.windows.items()},
               'weeks': [{'resets': int(k), 'used': v} for k, v in self.weeks.items()],
               'outs': self.outs}
        if self.first:                                                # in thousandths, so it moves only when a part does
            out['parts'] = [{'folder': f, 'n': max(1, round(c / total * 1000))} for f, c in top] if total else []
            out['cafe'] = round(self.costs.get(CAFE_PART, 0) / total * 1000, 2) if total else 0      # the cafe's own runs, apart from every folder
        return out


class Usage:
    """How much of Claude is used, each of T3's Claudes apart (Claude Account, Round 1, A2): two accounts have a session
    and a week each, so one's words never count for the other. T3's log names the account in every line's session, and T3
    keeps a cache for each."""
    def __init__(self, budget=USAGE_READ):
        self.budget = budget
        kept = load_json(usage_path()) or {}
        by = kept.get('by') if isinstance(kept.get('by'), dict) else {FIRST_CLAUDE: kept}      # a file from before there were two: T3's first Claude's
        self.by = {k: UsageOf(v) for k, v in by.items() if SLUG.match(str(k))}
        self.mend = bool(kept) and kept.get('v') != USAGE_KEPT
        self.seen = max([a.seen for a in self.by.values()] + [0])
        self.wrote = ''
        self.logs = {}                            # a log's path -> how far it is read
        self.homes, self.homes_at = {}, None      # each Claude's own folder, as T3's settings last said
        self.rates, self.rates_at = {}, None

    def of(self, k):
        if k not in self.by:
            self.by[k] = UsageOf()
        return self.by[k]

    def homes_now(self):
        f = t3_home() / 'userdata' / 'settings.json'
        try:
            at = f.stat().st_mtime
        except OSError:
            at = 0
        if at != self.homes_at or not self.homes:
            self.homes_at, self.homes = at, claude_homes()
        return self.homes

    # --- the session and the week ---
    def limits(self):
        found, homes, was = [], self.homes_now(), None
        if self.mend and len(homes) > 1:          # every Claude's words counted for the first: read again from the log
            a = self.of(FIRST_CLAUDE)
            was, a.windows, a.seen, self.seen = a.windows, {}, 0, 0
        self.mend, start = False, self.seen
        d = t3_home() / 'userdata' / 'logs' / 'provider'
        for f in (d.iterdir() if d.is_dir() else ()):
            if '.log' not in f.name:
                continue
            try:
                st = f.stat()
            except OSError:
                continue
            key, had = str(f), self.logs.get(str(f))
            if had is None and start and st.st_mtime * 1000 < start - HOUR_MS:
                had = self.logs[key] = st.st_size                     # read before this watcher started
            if had is not None and st.st_size == had:
                continue
            if had is None or st.st_size < had:                       # new, or T3 started the log over
                had = 0
            lines, self.logs[key] = whole_lines(f, had)
            for e in map(self.event, lines):
                who = e and (e[0] or (FIRST_CLAUDE if len(homes) == 1 else ''))      # one that names no account counts only where there is one
                if who in homes:
                    found.append((who, e[1], e[2], False))
        for k in homes:
            try:
                f, a = t3_home() / 'caches' / (k + '.json'), self.of(k)
                at = f.stat().st_mtime
                if at != a.cache_at:
                    a.cache_at = at
                    e = self.cached(load_json(f))
                    if e:
                        found.append((k, *e, True))
            except OSError:
                pass
        for k, at, windows, cache in sorted(found, key=lambda e: e[1]):
            a = self.of(k)
            for name, used, resets, out in windows:
                a.take(name, used, resets, out, at, cache)
            a.seen = max(a.seen, at)
            self.seen = max(self.seen, at)
        if was is not None:
            self.sort_out(was, found)
        if found or was is not None:
            self.keep()

    def sort_out(self, was, found):
        """What the first Claude was given of another's goes, known by when its window starts over: one that another
        account says and the first never did. What the log no longer holds stays as it was kept."""
        said = lambda mine: {(name, minute(resets)) for k, _, windows, _ in found if (k == FIRST_CLAUDE) == mine for name, _, resets, _ in windows}
        strays, a = said(False) - said(True), self.of(FIRST_CLAUDE)
        a.weeks = {k: v for k, v in a.weeks.items() if ('week', int(k)) not in strays}
        a.outs = [o for o in a.outs if ('week' if o.get('week') else 'session', o['resets']) not in strays]
        for name, w in was.items():
            if name not in a.windows and (name, w['resets']) not in strays:
                a.windows[name] = w
                a.seen = max(a.seen, w.get('at', 0))
                self.seen = max(self.seen, a.seen)

    @staticmethod
    def event(line):
        """A rate_limit_event in T3's log, as (the account that said it, when, its windows); '' for one that names none."""
        if b'"rate_limit_event"' not in line:
            return None
        try:
            d = json.loads(line[line.index(b'{'):])
            if d.get('provider', FIRST_CLAUDE) != FIRST_CLAUDE:   # the kind of agent, and every Claude's is the first one's id
                return None
            pay = d['event']['payload']
            info = pay['rate_limit_info']
            at = iso_ms(pay.get('written_at')) or iso_ms(line[1:25].decode('ascii', 'ignore'))
            got = [(WINDOWS[k], float(w['utilization']) * 100, int(w['resetsAt']) * 1000, w.get('status') == 'rejected')
                   for k, w in (info.get('unifiedWindows') or {}).items() if k in WINDOWS and isinstance(w, dict) and w.get('resetsAt')]
            who = LOG_ACCOUNT.match(str(d.get('providerSessionId') or ''))
            return (urllib.parse.unquote(who.group(1)) if who else '', at, got) if at and got else None
        except Exception:
            return None

    @staticmethod
    def cached(d):
        """T3's own cache of them, for a PC whose log says nothing yet. A session at 0 with no time to start over is none
        running: one that is over already."""
        u = d.get('usageLimits') if isinstance(d, dict) else None
        if not isinstance(u, dict):
            return None
        got, at = [], iso_ms(u.get('checkedAt'))
        for w in u.get('windows') or []:
            if isinstance(w, dict) and w.get('id') == 'five_hour' and w.get('usedPercent') == 0 and not w.get('resetsAt'):
                got.append(('session', 0.0, at - 60000, False))
            elif isinstance(w, dict) and w.get('id') in WINDOWS and isinstance(w.get('usedPercent'), (int, float)) and iso_ms(w.get('resetsAt')):
                got.append((WINDOWS[w['id']], float(w['usedPercent']), iso_ms(w['resetsAt']), w['usedPercent'] >= 100))
        return (at, got) if got and at else None

    def keep(self):
        body = json.dumps({'v': USAGE_KEPT, 'at': self.seen, 'by': {k: a.kept() for k, a in self.by.items() if a.windows}}, sort_keys=True)
        if body == self.wrote:
            return
        self.wrote = body
        try:
            local_dir().mkdir(parents=True, exist_ok=True)
            tmp = usage_path().with_suffix('.tmp')
            tmp.write_text(body, encoding='utf-8')
            os.replace(tmp, usage_path())
        except OSError as e:
            watch_log('Keeping the usage: ' + str(e))

    # --- each folder's part of the week ---
    def price(self, model):
        """A model's price per million: tokens in, out, read from the cache, and written to it for 5 minutes or an hour."""
        f = t3_home() / 'userdata' / 'usage-model-rates.json'
        try:
            at = f.stat().st_mtime
        except OSError:
            at = 0
        if at != self.rates_at:
            self.rates_at = at
            doc = (load_json(f) or {}).get('document')
            self.rates = doc if isinstance(doc, dict) else {}
        r = self.rates.get(model) or self.rates.get('anthropic/' + model)
        if isinstance(r, dict) and isinstance(r.get('input_cost_per_token'), (int, float)) and isinstance(r.get('output_cost_per_token'), (int, float)):
            i, o = r['input_cost_per_token'] * 1e6, r['output_cost_per_token'] * 1e6
            read = r.get('cache_read_input_token_cost')
            return i, o, (read * 1e6 if isinstance(read, (int, float)) else i * 0.1), i * 1.25, i * 2
        i, o = next(((a, b) for k, a, b in PRICES if k in model), PRICES[1][1:])
        return i, o, i * 0.05, i * 1.25, i * 2

    def is_cafe(self, line):
        """Whether a transcript's line is a person's prompt that starts a run of the cafe's (cafe_prompt). By its words, not
        its folder: T3 runs it in the project that holds the folder asked for, which can be a building's own."""
        if CAFE_HEAD.encode() not in line or b'"user"' not in line:
            return False
        try:
            d = json.loads(line)
        except ValueError:
            return False
        m = d.get('message') if isinstance(d, dict) and d.get('type') == 'user' else None
        said = m.get('content') if isinstance(m, dict) else None
        if isinstance(said, list):
            said = next((x.get('text') for x in said if isinstance(x, dict) and x.get('type') == 'text'), None)
        return isinstance(said, str) and re.sub(r'^\s*\[T3 Code:[^\n]*\]\s*', '', said).startswith(CAFE_HEAD)

    def count(self, a, line, cafe=False):
        """One line of an account's transcript: an assistant message's cost, on the folder it was written in, or on the cafe
        when it is one of its runs. Claude Code writes a message's id on several lines, and again in a session forked from
        another: the last one stands."""
        if b'"assistant"' not in line or b'"usage"' not in line:
            return
        try:
            d = json.loads(line)
        except ValueError:
            return
        m = d.get('message') if isinstance(d, dict) and d.get('type') == 'assistant' else None
        u = m.get('usage') if isinstance(m, dict) else None
        if not isinstance(u, dict) or not m.get('id') or str(m.get('model') or '<').startswith('<') or iso_ms(d.get('timestamp')) < a.since:
            return
        n = lambda o, k: o.get(k) if isinstance(o.get(k), (int, float)) else 0
        c = u.get('cache_creation') if isinstance(u.get('cache_creation'), dict) else {}
        hour = n(c, 'ephemeral_1h_input_tokens')
        i, o, read, five, one = self.price(str(m['model']))
        cost = n(u, 'input_tokens') * i + n(u, 'output_tokens') * o + n(u, 'cache_read_input_tokens') * read + max(0, n(u, 'cache_creation_input_tokens') - hour) * five + hour * one
        folder, had = CAFE_PART if cafe else str(d.get('cwd') or ''), a.messages.get(m['id'])
        if had:
            a.costs[had[0]] -= had[1]
        a.messages[m['id']] = (folder, cost)
        a.costs[folder] = a.costs.get(folder, 0) + cost

    def parts(self, a, now, root, end):
        """Reads on in an account's transcripts, under root, until end."""
        since = a.week_start(now)
        if abs(since - a.since) > HOUR_MS:                            # a new week: counted from nothing
            a.since, a.files, a.queue, a.listed, a.first = since, {}, [], 0.0, False
            a.messages, a.costs, a.cafe = {}, {}, set()
        if not a.queue and time.monotonic() - a.listed > USAGE_LIST or not a.listed:
            a.listed = time.monotonic()
            for f in (root.rglob('*.jsonl') if root.is_dir() else ()):
                try:
                    st = f.stat()
                except OSError:
                    continue
                if st.st_mtime * 1000 >= since and a.files.get(str(f), 0) < st.st_size:
                    a.queue.append(str(f))
        while a.queue and time.monotonic() < end:
            f = a.queue[-1]
            try:
                lines, at = whole_lines(f, a.files.get(f, 0), USAGE_CHUNK)
            except OSError:
                a.queue.pop()
                continue
            for line in lines:
                if f not in a.cafe and self.is_cafe(line):
                    a.cafe.add(f)
                self.count(a, line, f in a.cafe)
            if at == a.files.get(f, 0):                               # nothing more in it for now
                a.queue.pop()
            a.files[f] = at
        if not a.queue:
            a.first = True

    def now(self, first=None):
        """What the city shows, for watch.json: one Claude's usage, T3's first unless another is asked for, and every
        other Claude's under by, by its account; None while nothing is known."""
        now = int(time.time() * 1000)
        self.limits()
        homes = self.homes_now()
        known = [k for k in homes if k in self.by and self.by[k].windows]
        if not known:
            return None
        if first in known:
            known = [first] + [k for k in known if k != first]
        end, out = time.monotonic() + self.budget, []
        for k in known:                                               # the first one reads first: the others take what time is left
            self.parts(self.by[k], now, homes[k] / 'projects', end)
            out.append(self.by[k].shown(k))
        return {**out[0], **({'by': {o['account']: o for o in out[1:]}} if out[1:] else {})}


# ---------- whole conversations (The Leader's Terminal, Rounds 1 and 2) ----------
# His words: "It shows a whole conversation, my messages and Claude's from the start with the newest at the bottom ... What
# Claude did in between, its commands and file changes, stays in T3." So each of Claude's conversations the watcher sees is
# kept in a file of its own in the Claude folder, which the city reads: it opens at once, and reads with T3 closed too.
# Everything in it is as T3 says it: who wrote a message, when, in which turn, and whether Claude has read it (T3 marks a
# message done once Claude has it), so nothing is asked of Claude or its hooks for it. Only the newest messages are read
# again when a conversation changes; the largest of his, 294 messages, takes T3 about a fifth of a second the first time.

CHATS = 'chats'                               # in the Claude folder's t3
CHAT_OPEN = 'chat-open.json'                  # the conversation in view in the city, which says it again while it is
CHAT_OPEN_STALE = 45000                       # ms after which nobody is looking
CHAT_PAGE = 100                               # messages a read asks for the first time, T3's most (a page also holds at most 30,000 bytes)
CHAT_TAIL = 12                                # and once most of it is kept
CHAT_PAGES = 80                               # the most pages one conversation is read back
CHAT_BUDGET = 1.5                             # seconds one look spends on conversations, so an attack never waits for them
CHAT_KEEP = 21 * 86400                        # seconds a conversation's file stays after its last change
FOLLOW_EVERY = 0.5                            # seconds between two looks at the one in view
HELPER_WORDS = 160                            # characters of what a helper is on
AGENT_EVERY = 5.0                             # seconds before the model of the one in view is read again
BRING_PATH = re.compile(r'^[A-Za-z]:\\[^\x00-\x1f<>"|?*]{1,400}\.(?:md|markdown|png|jpe?g|webp|gif)$', re.I)       # what a click in a conversation may ask to see
DOC_NAME, DOC_MOST = re.compile(r'\.(?:md|markdown)$', re.I), 2 * 1024 * 1024
STOP_STALE = 60000                            # ms: an ask to stop older than this would stop a later turn


def run_no(rid):
    """A turn's number in its conversation, as T3's own ids end (run:thread:...:ordinal:6), else one made of the id."""
    m = re.search(r'ordinal(?::|%3A)(\d+)$', str(rid or ''))
    return int(m.group(1)) if m else zlib.crc32(str(rid).encode('utf-8')) if rid else 0


class Shown:
    """The pictures and files of a conversation, for the city to show: what a message of yours holds, and the pictures on
    this PC that Claude shows in its own. T3's tools give a message's words alone, so what it holds comes from T3's own
    data, opened read only and only when a conversation changed; should an update of T3's change it, those messages read as
    their words again, and what you paste in the city is not touched by it."""

    PICTURE = re.compile(r'!\[[^\]]*\]\(([^)\n]*)\)')                       # as the city reads them (77-chat.js)
    REF = re.compile(r'!?\[([^\]]*)\]\(t3-context://v1/[a-z-]+/([^)\s]+)\)')   # where T3 has one among your words
    OURS = re.compile(r'\n*\[Attached (?:image|file) "([^"\n]*)" is saved at: ([^\]\n]+)\]')

    def __init__(self, folder):
        self.dir, self.held, self.said, self.known, self.asked = folder / SUB / FILES, {}, '', {}, False

    def keep(self, path, name):
        """A copy of a picture in the Claude folder under that name, made once; '' when it is no picture Claude could show."""
        path = pathlib.Path(path)
        kind = image_kind(path)
        if not kind:
            return ''
        name += '.' + IMAGE_EXT[kind]
        out = self.dir / name
        if not out.exists():
            self.dir.mkdir(parents=True, exist_ok=True)
            tmp = out.with_suffix('.tmp')
            shutil.copyfile(path, tmp)
            os.replace(tmp, out)
        return name

    def load(self, tid):
        """What T3 holds for a conversation: a message's id -> its attachments in order, and the names T3 gives them in words."""
        out, data = {}, t3_home() / 'userdata'
        try:
            db = sqlite3.connect('file:' + urllib.parse.quote((data / 'statev2.sqlite').as_posix()) + '?mode=ro', uri=True, timeout=2)
            try:
                rows = db.execute("select message_id, payload_json from orchestration_v2_projection_messages where thread_id = ? and payload_json like '%\"attachments\":[{%'", (tid,)).fetchall()
            finally:
                db.close()
            for mid, raw in rows:
                d = json.loads(raw)
                got = [a for a in d.get('attachments') or [] if isinstance(a, dict) and re.match(r'^[a-z0-9_-]{4,128}$', str(a.get('id') or ''), re.I)]
                records = (d.get('context') or {}).get('records') or []
                out[str(mid)] = {'files': [self.of_t3(a, data / 'attachments') for a in got],
                                 'refs': {str(r.get('contextId')): [a['id'] for a in got].index(r['attachmentId']) + 1 for r in records if isinstance(r, dict) and r.get('attachmentId') in [a['id'] for a in got]}}
        except Exception as e:
            if str(e) != self.said:               # said once, not at every look
                self.said = str(e)
                watch_log("Reading the pictures of T3's messages: " + str(e))
        self.held[tid] = out

    def of_t3(self, a, where):
        file = ''
        if a.get('type') == 'image':
            path = next(iter(sorted(where.glob(str(a['id']) + '.*'))), None)
            file = self.keep(path, str(a['id']).lower()) if path else ''
        return {'name': str(a.get('name') or 'a file')[:200], 'size': a.get('sizeBytes') if isinstance(a.get('sizeBytes'), int) else 0, **({'file': file} if file else {})}

    def yours(self, tid, mid, text):
        """A message of yours: its words with the number of a picture where T3 had it among them, and what it holds."""
        files = []
        def ours(m):                              # one the city sent by where it was saved
            path = pathlib.Path(m.group(2))
            if path.parent != self.dir or not FILE_NAME.match(path.name):
                return m.group(0)
            try:
                files.append({'name': m.group(1), 'size': path.stat().st_size, **({'file': path.name} if image_kind(path) else {})})
            except Exception:
                files.append({'name': m.group(1), 'size': 0})
            return ''
        text = self.OURS.sub(ours, text)
        known = self.known.setdefault(tid, set())
        if mid and mid not in known:
            known.add(mid)
            if not self.asked:                    # once a read, however many are new in it
                self.asked = True
                self.load(tid)
        got = (self.held.get(tid) or {}).get(mid) or {'files': [], 'refs': {}}
        files += got['files']
        text = self.REF.sub(lambda m: '[' + str(got['refs'][m.group(2)]) + ']' if m.group(2) in got['refs'] else m.group(1), text)
        return re.sub(r'^\[User attached one or more files[^\]]*\]$', '', text.strip()) if files else text, files

    def claudes(self, text, had):
        """The pictures on this PC that a message of Claude's shows: each as it is written there -> its copy's name. had: the
        same as last read, for one that is gone from where Claude kept it since."""
        out = {}
        for m in self.PICTURE.finditer(text):
            said = m.group(1)
            path = said.strip().strip('<>')
            if path.lower().startswith('file:///'):
                path = urllib.parse.unquote(path[8:] if re.match(r'^file:///[a-z]:', path, re.I) else path[7:])
            if said in out or not os.path.isabs(path):
                continue
            try:
                path = path if os.path.exists(path) else urllib.parse.unquote(path)
                name = self.copied(path)
                if name:
                    out[said] = name
            except Exception:
                if had.get(said) and (self.dir / had[said]).is_file():
                    out[said] = had[said]         # else it stays a link
        return out

    def copied(self, path):
        """A picture's copy as it is now, by its name; '' when it is none the city can show."""
        at = os.stat(path)
        return self.keep(path, 'c-' + hashlib.sha1((os.path.normcase(path) + '|' + str(at.st_mtime_ns) + '|' + str(at.st_size)).encode('utf-8')).hexdigest()[:24])

    def sweep(self, chats):
        """What no conversation kept here shows any more goes, three weeks after it came."""
        if not self.dir.is_dir():
            return
        shown = later_files()                     # and what waits with a message for its hour
        for f in chats.glob('*.json'):
            shown.update(re.findall(r'"([a-z0-9][a-z0-9_-]{3,120}\.[a-z0-9]{1,10})"', f.read_text(encoding='utf-8', errors='replace')))
        for f in self.dir.iterdir():
            if f.is_file() and f.name not in shown and time.time() - f.stat().st_mtime > CHAT_KEEP:
                f.unlink()


class Helpers:
    """The other Claudes a conversation's Claude has at work right now (his task "Show Claude's helpers while they work": "how
    many are working and on what"). T3's tools do not say, so it comes from T3's own data, opened read only: a row for each,
    with the few words Claude sent it off with, and done once it ends. A workflow is a row too, but no Claude: its agents
    are rows of its own thread."""

    def __init__(self):
        self.said = ''

    def now(self):
        """A conversation -> its helpers at work, the first sent first: { what, at }, with the workflow's words as 'of'."""
        rows, out = {}, {}
        try:
            db = sqlite3.connect('file:' + urllib.parse.quote((t3_home() / 'userdata' / 'statev2.sqlite').as_posix()) + '?mode=ro', uri=True, timeout=2)
            try:
                for tid, child, at, raw in db.execute('select thread_id, child_thread_id, started_at, payload_json from orchestration_v2_projection_subagents where completed_at is null order by started_at, subagent_id'):
                    rows.setdefault(tid, []).append((child, iso_ms(at), json.loads(raw)))
            finally:
                db.close()
            self.said = ''
        except Exception as e:
            if str(e) != self.said:               # said once, not at every look
                self.said = str(e)
                watch_log("Reading T3's helpers: " + str(e))
            return {}
        def under(tid, of, deep):
            got = []
            for child, at, d in rows.get(tid, []):
                what = ' '.join(str(d.get('title') or d.get('prompt') or '').split())[:HELPER_WORDS]
                flow = str(d.get('prompt') or '').lstrip().startswith('export const meta')
                if not flow:
                    got.append({'what': what, 'at': at, **({'of': of} if of else {})})
                if child and deep:
                    got += under(child, what if flow else of, deep - 1)
            return got
        for tid in rows:
            got = under(tid, '', 4)
            if got:
                out[tid] = got
        return out


class Chats:
    def __init__(self, folder):
        self.dir, self.ask, self.kept, self.swept = folder / SUB / CHATS, folder / SUB / CHAT_OPEN, {}, 0.0
        self.shown, self.beside = Shown(folder), {}

    LINKED = re.compile(r'\]\(\s*<?([^)>\n]+)>?')

    def bring(self, tid, path):
        """A document or a picture on this PC, as it is now, for the city to open from a conversation (Everything Else in T3,
        Round 1, C1): { ok, text }, { ok, file }, or why not. Only one that Claude named in that conversation, or that a
        document brought from there links to: an ask alone opens no other file of the PC."""
        spelled = lambda s: s.replace('/', '\\').lower()
        want, beside = spelled(path), self.beside.setdefault(tid, set())
        if want not in beside and not any(want in spelled(t) or want in spelled(urllib.parse.unquote(t)) for t in (i['text'] for i in self.held(tid)['items'] if i['by'] == 'claude')):
            return {'ok': False, 'why': 'Claude does not name that file in this conversation.'}
        p = pathlib.Path(path)
        try:
            if not DOC_NAME.search(path):
                name = self.shown.copied(path)
                return {'ok': True, 'file': name} if name else {'ok': False, 'why': 'It is no picture the city can show.'}
            if p.stat().st_size > DOC_MOST:
                return {'ok': False, 'why': 'It is too long to read here.'}
            text = p.read_text(encoding='utf-8', errors='replace')
        except FileNotFoundError:
            return {'ok': False, 'why': 'It is not there any more.'}
        except Exception as e:
            return {'ok': False, 'why': 'It could not be read: ' + (getattr(e, 'strerror', '') or type(e).__name__) + '.'}
        beside.update(spelled(os.path.normpath(os.path.join(str(p.parent), urllib.parse.unquote(m.split('#')[0].strip())))) for m in self.LINKED.findall(text))
        return {'ok': True, 'text': text}

    def path(self, tid):
        return self.dir / (re.sub(r'[^A-Za-z0-9._-]', '_', tid) + '.json')

    def held(self, tid):
        """What is kept of a conversation: in memory, else its file, so a watcher started again reads only what is new."""
        c = self.kept.get(tid)
        if c is None:
            d = load_json(self.path(tid)) or {}
            good = d.get('app') == APP and d.get('kind') == 't3-chat' and d.get('version') == 1 and d.get('id') == tid and d.get('files') == 1      # one from before pictures showed is read whole again
            c = self.kept[tid] = {'items': [i for i in d.get('items') or [] if isinstance(i, dict) and isinstance(i.get('n'), int)] if good else [],
                                  'long': {}, 'queue': [], 'helpers': [], 'stamp': '', 'body': '', 'agent': d.get('agent') if good else None, 'agentAt': 0.0}
        return c

    def item(self, mcp, tid, r, long, was):
        """One message as the city shows it, or None for one that is nobody's words: T3's own notices to Claude, and one
        that has no text yet. by: you (typed in T3), sent (the city, its helper or its watcher; from: another
        conversation), or claude; read: Claude has it; say: words Claude said between two steps; files: what yours holds;
        pics: the pictures Claude shows. was: the same as last read, for one that cannot be found again."""
        typ, by = r.get('type'), None
        if typ == 'assistant_message':
            by = 'claude'
        elif typ == 'user_message' and not (r.get('createdBy') == 'agent' and r.get('creationSource') in ('provider', 'server')):
            by = 'you' if r.get('createdBy') == 'user' else 'sent'
        if not by or not str(r.get('text') or '').strip():
            return None
        n, text, more, files, pics = r['position'], str(r['text']), False, [], {}
        if r.get('textTruncated'):
            had = long.get(n)
            if not had or had[0] != r.get('updatedAt'):
                had = long[n] = (r.get('updatedAt'), *whole_text(mcp, tid, r))
            text, more = had[1], had[2]
        if by != 'claude':
            text, files = self.shown.yours(tid, str(r.get('messageId') or ''), text)
            if not files and was.get('files') and was.get('m') == str(r.get('messageId') or ''):
                text, files = was['text'], was['files']
        elif '![' in text:
            pics = self.shown.claudes(text, was.get('pics') or {})
        out = {'n': n, 'by': by, 'at': iso_ms(r.get('updatedAt')), 'run': run_no(r.get('runId')), 'text': text.replace('\r\n', '\n')}
        if files:
            out['files'] = files
        if pics:
            out['pics'] = pics
        if more:
            out['more'] = True
        if by == 'claude':
            if re.search(r'(?::|%3A)thinking(?::|%3A)', str(r.get('itemId') or '')):
                out['say'] = True
        else:
            out['m'] = str(r.get('messageId') or '')
            if r.get('status') == 'completed':
                out['read'] = True
            if r.get('senderThreadId'):
                out['from'] = str(r['senderThreadId'])
        return out

    def read(self, mcp, tid):
        """The newest messages read again, and back from them until they meet what is kept, so one taken back in T3 goes too.
        Returns the thread as T3 gave it with them."""
        c, fresh, before, th = self.held(tid), [], None, {}
        self.shown.asked = False
        near = c['items'][-2 * CHAT_TAIL:]        # and back to one of yours Claude had not read by then: it may have since
        top = min([near[-1]['n']] + [i['n'] for i in near if i['by'] != 'claude' and not i.get('read')]) if near else -1
        for _ in range(CHAT_PAGES):
            got = mcp.tool('t3_thread_read', {'threadId': tid, 'view': 'messages', 'limit': CHAT_TAIL if c['items'] else CHAT_PAGE, 'runLimit': 1,
                                              'maxCharsPerItem': LAST_MAX, **({'beforePosition': before} if before is not None else {})})
            got = got if isinstance(got, dict) else {}
            rows = [r for r in got.get('items') or [] if isinstance(r, dict) and isinstance(r.get('position'), int)]
            if before is None:
                th = got.get('thread') if isinstance(got.get('thread'), dict) else {}
            fresh, before = rows + fresh, got.get('earlierPosition')
            if not rows or not isinstance(before, int) or rows[0]['position'] <= top:
                break
        start = fresh[0]['position'] if fresh else 0
        was = {i['n']: i for i in c['items']}
        c['items'] = [i for i in c['items'] if i['n'] < start] + [x for x in (self.item(mcp, tid, r, c['long'], was.get(r['position']) or {}) for r in fresh) if x]
        return th

    def write(self, tid, data):
        """A conversation's file, swapped in whole, only when something in it changed."""
        c, body = self.held(tid), json.dumps(data, sort_keys=True, ensure_ascii=False)
        if body == c['body']:
            return
        self.dir.mkdir(parents=True, exist_ok=True)
        out = self.path(tid)
        tmp = out.with_suffix('.tmp')
        tmp.write_text(json.dumps({'app': APP, 'kind': 't3-chat', 'version': 1, 'files': 1, 'at': int(time.time() * 1000), **data}, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, out)                      # the city may be reading it this very moment: then the next step writes it
        c['body'] = body

    def open_now(self):
        """The conversations in view in the city, three at most, while it goes on saying so."""
        d = load_json(self.ask)
        at = d.get('at') if d else None
        if not d or d.get('app') != APP or d.get('kind') != 't3-chat-open' or not isinstance(at, (int, float)) or abs(time.time() * 1000 - at) > CHAT_OPEN_STALE:
            return []
        return [t for t in (d.get('threads') if isinstance(d.get('threads'), list) else []) if isinstance(t, str) and SLUG.match(t)][:3]

    def sweep(self):
        """Once an hour, the files nothing changed for three weeks go."""
        if time.time() - self.swept < 3600:
            return
        self.swept = time.time()
        try:
            for f in self.dir.glob('*.json'):
                if time.time() - f.stat().st_mtime > CHAT_KEEP:
                    f.unlink()
            self.shown.sweep(self.dir)
        except Exception:
            pass


# ---------- the Nullovation Cafe: Claude writes what its leaders say (Leaders' Hangout, Rounds 1 and 2) ----------
CAFE_WAIT = 20 * 60 * 1000                    # ms a run may take before it counts as over
CAFE_AGAIN = 10 * 60 * 1000                   # ms before a morning's run that would not start is tried again
CAFE_HOUR = re.compile(r'^([01]\d|2[0-3]):[0-5]\d$')


def cafe_path():
    return local_dir() / 't3-cafe.json'


def cafe_prompt(folder):
    """The watcher's own words for a run: never the city's, as for every prompt it sends. The skill's references/cafe.md
    says how; the rest is enough for a skill from before it."""
    inbox, context = folder / 'inbox', folder / 'city' / 'cafe.json'
    return '\n'.join([
        CAFE_HEAD + 'talk',
        '',
        'Write what the leaders say at the Nullovation Cafe, as the nullovation-city skill\'s references/cafe.md says. Read it first.',
        'Nobody is waiting on this conversation: ask nothing, and send nothing but the talk.',
        '',
        '- What to read: ' + str(context) + ' (the leaders, how each talks, what goes on in their buildings and in the city). If it is missing, read city/summary.json beside it.',
        '- Where it goes: one file in ' + str(inbox) + ', sent with the skill\'s checker: python scripts/check_plan.py --send <the file>.',
        '',
        'For a skill with no references/cafe.md, this is all of it:',
        '- A musing talk among 3 to 7 of the leaders, never a report. Their work is the background of their lives: what a building finished or does next, a milestone, an attack that ended. They also talk about what they saw in the city, each other\'s buildings, small things from who they are, and "the one who\'s watching", who runs the city and is never named, never a he or a she, and never said to come or enter.',
        '- Every fact comes from what you read. The wording, the opinions and the small talk are yours. Each line sounds like its leader: its howItTalks, else its name and role.',
        '- Leaders marked likely high have the most to say. A regular comes often, not always. Never the push of a version, a new building, counts of finished tasks as a report, wizard rounds, how much of Claude was used, or the hour of the day.',
        '- Exchanges of 2 to 4 lines, at most 16 lines in all, each line one or two short sentences under 200 characters. Do not repeat lastTalk.',
        '- The file: {"app": "nullovation-city", "kind": "cafe-talk", "version": 1, "exchanges": [{"lines": [{"by": "<a leader\'s name, exactly>", "text": "..."}]}]}. Name it <YYYY-MM-DD-HHMM>-cafe.json.',
        '- If the checker does not know a cafe-talk file, write it into the inbox yourself: first as <name>.part, then rename it to <name>.json.',
        '',
        'Reply in one short line.'])


class CafeRuns:
    """Starts Claude on the cafe's talk: each morning at the hour the city names, or the first time T3 is open after it,
    and whenever the city asks for a break (t3/cafe-ask-<id>.json, which names nothing to say). It asks for a folder of
    its own, <the Claude folder>/cafe, though T3 runs it in the project that holds that folder when one does, so its part
    of Claude's usage is told by its words (Usage.is_cafe), on the model the city picked
    (t3/cafe.json). One run at a time; its thread settles once its turn has ended."""

    def __init__(self, folder):
        self.folder = folder
        self.state = load_json(cafe_path()) or {}

    def keep(self):
        local_dir().mkdir(parents=True, exist_ok=True)
        tmp = cafe_path().with_suffix('.tmp')
        tmp.write_text(json.dumps(self.state), encoding='utf-8')
        os.replace(tmp, cafe_path())

    def config(self):
        d = load_json(self.folder / SUB / 'cafe.json')
        if not d or d.get('app') != APP or d.get('kind') != 't3-cafe' or d.get('on') is not True:
            return None
        hour = d.get('hour') if isinstance(d.get('hour'), str) and CAFE_HOUR.match(d['hour']) else '08:00'
        agent, why = read_agent(d, 'The cafe')
        if why or (agent.get('effort') == 'low'):
            agent = {'provider': '', 'model': '', 'effort': ''}
        return {'hour': hour, 'agent': agent}

    def sent(self, since):
        """Whether a talk reached the city's inbox since: there, or taken by the city already."""
        for sub in ('inbox', 'inbox/done'):
            try:
                files = [f for f in (self.folder / sub).glob('*.json') if f.stat().st_mtime * 1000 >= since - 2000]
            except Exception:
                files = []
            for f in files:
                d = load_json(f)
                if d and d.get('app') == APP and d.get('kind') == 'cafe-talk':
                    return True
        return False

    def step(self, w, running, now=None):
        """One look. Returns what watch.json says of the cafe."""
        now = now or int(time.time() * 1000)
        st, cfg = self.state, self.config()
        here = self.folder / 'cafe'
        out = lambda: {'folder': str(here), 'state': 'writing' if st.get('thread') else 'idle', **({'last': st['last']} if st.get('last') else {})}
        if st.get('thread'):                              # a run under way: over once its turn has ended
            tid, at = st['thread'], st.get('at') or 0
            listed = running and tid in w.all
            over = (listed and not w.at_it(tid) and now - at > 20000) or now - at > CAFE_WAIT
            if not over:
                return out()
            ok = self.sent(at)
            said = {}
            if listed and not ok:
                try:
                    w.stopped_words(said, tid)
                except Exception:
                    said = {}
            why = '' if ok else said.get('why') or 'its turn ended with nothing sent'
            st['last'] = {'at': now, 'ok': ok, **({} if ok else {'error': str(why)[:200]})}
            st.pop('thread', None)
            if running:
                settle_later(tid, now)
            self.keep()
            return out()
        if not cfg or not running:
            return out()
        asked = bool(take_asks(self.folder, 'cafe-ask', 't3-cafe-ask', lambda d: True))
        today = time.strftime('%Y-%m-%d')
        due = st.get('day') != today and time.strftime('%H:%M') >= cfg['hour'] and now - (st.get('tried') or 0) > CAFE_AGAIN
        if not (asked or due):
            return out()
        try:
            here.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        a = cfg['agent']
        got = start_thread({'folder': str(here), 'title': 'Cafe talk, ' + time.strftime('%d %b').lstrip('0'), 'message': cafe_prompt(self.folder),
                            'provider': a['provider'], 'model': a['model'], 'effort': a['effort']})
        if got.get('ok'):
            st.update({'thread': got['thread'], 'at': now})
            if due:
                st['day'] = today
            st.pop('tried', None)
        else:
            st['last'] = {'at': now, 'ok': False, 'error': str(got.get('error') or 'T3 did not start it')[:200]}
            if due:
                st['tried'] = now
        self.keep()
        return out()


# ---------- the city's secretary (his task "Idea: a secretary for the city"; The Secretary, Round 1) ----------
# Whoever holds the position in Leaders has a side panel of its own conversations. They run in one folder, always the same
# one and outside every project (C1: "What you ask her to remember, she still knows in the next talk"), since Claude keeps
# its memory by folder. T3 runs a thread in the project that holds its folder, and his home folder is a project of T3's,
# so this one is a project of its own there, and a new talk names it by its id. What the secretary is there for, and that
# it stays out of his mail (E2: "Leave mail out for now"), are this file's words: nothing in the Claude folder can change them.

SECRETARY_TITLE = 'Secretary'                 # the project's name in T3, whoever holds the position
HAND_TO = 'Hand to: '                         # its last line when what he said is a project's leader's: the city draws the button
KNOWN_SHORT, KNOWN = 'docs/nullovation-city-knowledge.md', 'docs/knowledge'      # the city's knowledge, in the repository and in the secretary's folder alike
NO_MAIL = ['mcp__claude_ai_Gmail__*', *('mcp__claude_ai_Microsoft_365__outlook_*' + x + '*' for x in ('mail', 'message', 'thread', 'draft', 'label'))]


def secretary_dir():
    return local_dir() / 'secretary'


def secretary_rules(folder):
    """What its CLAUDE.md says: who it is and what it does, for Claude to read as each of its conversations starts."""
    return """# The secretary of Nullovation City

You are the secretary of Nullovation City, the user's project tracker drawn as a pixel city, where every project is a building with a leader. The user writes to you in a narrow side panel beside the map, and reads your answer there. The first line of a conversation says whose voice you speak in: `Secretary: <name>, <role>`.

The city's setup writes this file, and writes over it: never change it. What the user asks you to remember goes in your memory for this folder, and you know it in the next conversation.

## How you answer

- Plain words, one to three short sentences. More only when the user asks for more. No headings and no tables. Never an em dash or an en dash.
- Answer what was asked, also when it has nothing to do with the city.
- When something you need is missing, ask one short question.

## What the city is now

`""" + str(folder / 'city' / 'summary.json') + """` is the city as it is now: each building with its leader, its milestones, its open tasks and its notes. Read it before you say what is there or not. Never guess a building, a task or a date.

## How the city works

You know Nullovation City itself as well as anyone: what each button does, which model a send uses, what a mark in the add line means, why a building turns red. That is yours to answer, in every city, also in one that has no building for Nullovation City. The knowledge its makers work from is beside this file, and the setup keeps it up to date.

- `""" + KNOWN_SHORT + """` ends with the list of topics and what each is for. Pick the topic, search in `""" + KNOWN + """/<topic>.md` for the words of the question, and read the parts that come up. The topics are long, and a question often needs two: never read one whole.
- Look it up each time, before you answer. A line that begins `**Replaced since` wins over the one above it, and what stands under Open items may not be there yet.
- Say what the user sees and presses, in the words on the screen. No names of files or code and no versions, unless the user asks for them.
- When the knowledge does not say, or is not there yet, say that you do not know. Only then is the question for the leader of Nullovation City's own building, when this city has one. Never guess how the city works.
- It is written for those who build the city: what it says of building, testing, drawing and commits is not for you to do.

## A problem, or something to do, becomes a task

- When the user tells you of a problem, or asks for a task, add it at once, without asking first. Find the building it is about and the milestone it fits, and write the title and a short description from what the user said, as the nullovation-city skill says. Invent nothing. Ask only when two buildings fit as well, or when none does.
- An open task already about the same thing: add nothing, and say which one it is, in which building.
- A date only when the user gave one (`due`). The city knows days and not hours: an hour the user names goes in the title.
- Send it with the nullovation-city skill, as an update with `thread`, the id of this conversation. The city draws the task under your answer, with its buttons, so your answer says in one sentence where it went and does not repeat it.
- No notes, no links and no rounds unless the user asks for one. An update is only for what the user asked you to put in the city, never to report on your own conversation.

## What belongs to a project stays there

- A project's work, its files, its code and its commits belong to its leader. Never open or change a project's folder, never start or write to another conversation in T3, and never do the work of a task yourself.
- When what the user says is for a project's leader, a question about its work or something to change there now, and not how the city itself works, say so, with what you found out and what you could not tell, and end your answer with a line of its own, the building's name exactly as the summary has it:

`""" + HAND_TO + """<the building's name>`

The city takes that line out and shows a button that sends this whole conversation to that leader, your words as well as the user's, for the leader to go on from there. Never say that you sent them, and never write the line together with a task you added for the same thing.

## What is left out

- The user's mail, for now: you cannot open it. Say so if it is asked for, and do not offer it.
- You cannot do anything later by yourself, at an hour or each morning.
"""


def secretary_ready():
    """Its folder, with what it is there for and its rule on the mail, written again only when they differ."""
    here = secretary_dir()
    for at, text in ((here / 'CLAUDE.md', secretary_rules(claude_folder() or here)), (here / '.claude' / 'settings.json', json.dumps({'permissions': {'deny': NO_MAIL}}, indent=2) + '\n')):
        try:
            same = at.read_text(encoding='utf-8') == text
        except Exception:
            same = False
        if not same:
            at.parent.mkdir(parents=True, exist_ok=True)
            tmp = at.with_suffix('.tmp')
            tmp.write_text(text, encoding='utf-8', newline='\n')
            os.replace(tmp, at)
    return here


def at_the_desk(s):
    """A new talk with the secretary, in its own T3 project: (the send naming it, None), or (the send, why it cannot go)."""
    try:
        here = str(secretary_ready())
    except Exception as e:
        return s, {'ok': False, 'error': 'The secretary\'s folder could not be made on this PC: ' + str(e)[:200]}
    rt = t3_server()
    if not rt:
        return s, {'ok': False, 'down': True, 'error': 'T3 Code is not running. Open it, then send again.'}
    try:
        mcp = reading(rt)
        pid = project_of(mcp, here, exact=True)
        if not pid:
            code, _, err = run_t3(['project', 'add', '--title', SECRETARY_TITLE, here])
            if code != 0:
                return s, failed(code, err)
            pid = project_of(mcp, here, exact=True)
    except Exception as e:
        return s, {'ok': False, 'error': 'T3 did not open the secretary\'s folder: ' + str(e)[:200]}
    return ({**s, 'project': pid}, None) if pid else (s, {'ok': False, 'error': 'T3 did not add the secretary\'s folder as a project of its own.'})


# ---------- what the secretary knows of the city (his task "Let Proxima read the knowledge of Nullovation City") ----------
# "She might be in every city, and Talal won't be. So what she knows has to come with her, also in a city that has no
# Nullovation City project in it." So the watcher keeps the city's knowledge in the secretary's folder, at the paths it has
# in the repository, which its texts name. It comes from the city's own repository on GitHub, as a newer setup does, and never
# from the Claude folder, where anything could have written it. GitHub lists the files with each one's git id: only what
# changed is fetched, and kept only when it is the file the list named, since GitHub can hand out the one before for some minutes.
# When it last came in whole is the date of the short file: fetched last, and dated again by every look that brought everything.
# The city says it in her panel once looks fail (his task "Say when what Proxima knows is out of date").

KNOWN_LIST = 'https://api.github.com/repos/AbdurrahmanKh/nullovation-city/contents/'
KNOWN_FROM = 'https://raw.githubusercontent.com/AbdurrahmanKh/nullovation-city/main/'
KNOWN_NAME = re.compile(r'^[a-z0-9][a-z0-9-]{0,60}\.md$')
KNOWN_MAX = 2 * 1024 * 1024                   # bytes: no topic is near it
KNOWN_EVERY, KNOWN_AGAIN = 30 * 60.0, 5 * 60.0      # seconds to the next look, and after one that did not bring everything


def fetch_known(url):
    """One address of the city's repository on GitHub, as bytes. Nothing of the city or of this PC is sent with the ask."""
    import urllib.request
    req = urllib.request.Request(url, headers={'User-Agent': 'nullovation-city-setup', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read(KNOWN_MAX + 1)


def git_id(data):
    """The id git gives a file's content."""
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


class Unreached(Exception):
    """GitHub gave no answer at all."""


class Knowledge:
    """Keeps the city's knowledge in the secretary's folder while the watcher runs, in a thread of its own: a slow network
    never holds up a look."""

    def __init__(self):
        self.said, self.failed, self.off = '', 0, False      # why the last look failed, how many did in a row, and whether GitHub gave no answer at all

    def start(self):
        import threading
        threading.Thread(target=self.run, daemon=True).start()

    def state(self):
        """What watch.json says of it: when it last came in whole (ms, 0 for never), and how the looks since went."""
        try:
            at = int((secretary_dir() / KNOWN_SHORT).stat().st_mtime * 1000)
        except OSError:
            at = 0
        return {'at': at, 'failed': self.failed, 'off': self.off}

    @staticmethod
    def ask(url):
        try:
            return fetch_known(url)
        except Exception as e:
            if getattr(e, 'code', None):          # an answer that says no has one: GitHub was reached
                raise
            raise Unreached(str(e) or type(e).__name__)

    def run(self):
        while True:
            time.sleep(KNOWN_EVERY if self.turn() else KNOWN_AGAIN)

    def turn(self):
        """One look: whether the folder now holds the knowledge as GitHub has it. What is there stays when it does not."""
        off = False
        try:
            why = self.bring()
        except Exception as e:
            why, off = str(e) or type(e).__name__, isinstance(e, Unreached)
        self.failed, self.off = self.failed + 1 if why else 0, off
        if why and why != self.said:              # said once, not at every try of a PC with no internet
            watch_log('The city\'s knowledge for the secretary is not up to date: ' + why)
        self.said = why
        return not why

    def listed(self):
        """Each file of the knowledge as GitHub lists it: its path and its git id."""
        out = {}
        for folder in (KNOWN_SHORT.rsplit('/', 1)[0], KNOWN):
            for x in json.loads(self.ask(KNOWN_LIST + folder + '?ref=main')):
                path = folder + '/' + str(x.get('name'))
                if x.get('type') == 'file' and KNOWN_NAME.match(str(x.get('name'))) and (folder == KNOWN or path == KNOWN_SHORT):
                    out[path] = str(x.get('sha'))
        if KNOWN_SHORT not in out or len(out) < 2:
            raise ValueError('GitHub does not list it')
        return out

    def bring(self):
        """Fetches what changed and takes out a topic that is gone: '' once all of it is here, else what is not."""
        here, want, late = secretary_dir(), self.listed(), []
        for path, sha in sorted(want.items(), key=lambda x: x[0] == KNOWN_SHORT):
            at = here / path
            if at.is_file() and git_id(at.read_bytes()) == sha:
                continue
            data = self.ask(KNOWN_FROM + path)
            if git_id(data) != sha:
                late.append(path)
                continue
            at.parent.mkdir(parents=True, exist_ok=True)
            tmp = at.with_suffix('.tmp')
            tmp.write_bytes(data)
            os.replace(tmp, at)
        for at in (here / KNOWN).glob('*'):
            if at.is_file() and KNOWN + '/' + at.name not in want:
                at.unlink()
        if late:
            return 'GitHub still hands out an older ' + ', '.join(late[:3])
        os.utime(here / KNOWN_SHORT)
        return ''


# ---------- the secretary from any window (A2, his words: "can I do P, and Ctrl+Alt+` ?") ----------
# Windows gives the key to this watcher wherever he is, and lets whoever it gave it to bring a window to the front. The city
# hears of it in t3/call.json, which says that the key was pressed and whether the city was in front already, and opens the
# panel itself.

CALL_FILE = 'call.json'
CALL_AGAIN = 30.0                             # seconds before the key is asked for again, when another program has it
CITY_WINDOW = re.compile(r'^(?:Nullovation City - )?(?:\(\d+\) )?Nullovation City(?: and \d+ more pages?)?(?: - Google Chrome(?: - .{1,60})?| - .{0,60}Microsoft.{0,2}Edge)?$')
CITY_SHORTCUTS = ('Chrome Apps/Nullovation City.lnk', 'Nullovation City.lnk')      # where Chrome and Edge put the installed city


class Desktop:
    """What the key needs of Windows: holding it, the windows there are, and bringing one to the front."""
    CODE = 0x29                                   # the key left of 1, by its place on the keyboard, in any language

    def __init__(self):
        import ctypes
        from ctypes import wintypes as w
        self.c, self.w, self.u = ctypes, w, ctypes.WinDLL('user32', use_last_error=True)
        self.each = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
        for name, back, *takes in (('RegisterHotKey', w.BOOL, w.HWND, ctypes.c_int, w.UINT, w.UINT), ('MapVirtualKeyW', w.UINT, w.UINT, w.UINT),
                                   ('GetMessageW', ctypes.c_int, ctypes.POINTER(w.MSG), w.HWND, w.UINT, w.UINT), ('EnumWindows', w.BOOL, self.each, w.LPARAM),
                                   ('GetWindowTextW', ctypes.c_int, w.HWND, w.LPWSTR, ctypes.c_int), ('GetClassNameW', ctypes.c_int, w.HWND, w.LPWSTR, ctypes.c_int),
                                   ('IsWindowVisible', w.BOOL, w.HWND), ('IsIconic', w.BOOL, w.HWND), ('ShowWindow', w.BOOL, w.HWND, ctypes.c_int),
                                   ('GetForegroundWindow', w.HWND), ('SetForegroundWindow', w.BOOL, w.HWND), ('SwitchToThisWindow', None, w.HWND, w.BOOL)):
            f = getattr(self.u, name)
            f.restype, f.argtypes = back, takes

    def hold(self):
        """Ctrl+Alt+` for this thread, once however long it is held down; False when another program has it."""
        return bool(self.u.RegisterHotKey(None, 1, 0x1 | 0x2 | 0x4000, self.u.MapVirtualKeyW(self.CODE, 1) or 0xC0))

    def pressed(self):
        """Waits for the key; False when Windows ends the wait."""
        m = self.w.MSG()
        while self.u.GetMessageW(self.c.byref(m), None, 0, 0) > 0:
            if m.message == 0x0312:               # WM_HOTKEY
                return True
        return False

    def windows(self):
        """The windows that show, the one used last first: each its handle and title, a browser's only."""
        out = []
        def one(h, _):
            kind, title = self.c.create_unicode_buffer(64), self.c.create_unicode_buffer(300)
            if self.u.IsWindowVisible(h) and self.u.GetClassNameW(h, kind, 64) and kind.value == 'Chrome_WidgetWin_1' and self.u.GetWindowTextW(h, title, 300):
                out.append((h, title.value))
            return True
        self.u.EnumWindows(self.each(one), 0)
        return out

    def front(self):
        return self.u.GetForegroundWindow()

    def show(self, h):
        if self.u.IsIconic(h):
            self.u.ShowWindow(h, 9)               # SW_RESTORE: a minimized window as it was
        self.u.SetForegroundWindow(h)
        if self.u.GetForegroundWindow() != h:
            self.u.SwitchToThisWindow(h, True)

    def start(self, path):
        os.startfile(str(path))


class CallKey:
    """Holds the key while the watcher runs, and answers it."""

    def __init__(self, folder, desktop=Desktop):
        self.folder, self.desktop, self.state = folder, desktop, ''

    def start(self):
        import threading
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        while True:
            self.turn()
            time.sleep(CALL_AGAIN)

    def turn(self):
        """Holds the key for as long as Windows lets it, in the thread that asked for it. The state is what watch.json says:
        held, or taken, when another program has it."""
        try:
            desk = self.desktop()
            self.state = 'held' if desk.hold() else 'taken'
            while self.state == 'held' and desk.pressed():
                try:
                    self.press(desk)
                except Exception as e:
                    watch_log('The secretary\'s key: ' + str(e))
        except Exception as e:
            self.state = ''
            watch_log('The secretary\'s key could not be held: ' + str(e))

    def press(self, desk):
        """Says it to the city, then brings its window to the front; with none open, the installed city starts."""
        mine, front = [h for h, title in desk.windows() if CITY_WINDOW.match(title)], desk.front()
        out = self.folder / SUB / CALL_FILE
        tmp = out.with_suffix('.tmp')
        tmp.write_text(json.dumps({'app': APP, 'kind': 't3-call', 'version': 1, 'at': int(time.time() * 1000), 'front': front in mine}), encoding='utf-8')
        os.replace(tmp, out)
        if front in mine:
            return
        if mine:
            return desk.show(mine[0])
        programs = pathlib.Path(os.environ.get('APPDATA') or str(home() / 'AppData' / 'Roaming')) / 'Microsoft' / 'Windows' / 'Start Menu' / 'Programs'
        for name in CITY_SHORTCUTS:
            if (programs / name).is_file():
                return desk.start(programs / name)
        watch_log('The secretary\'s key was pressed, and no window of the city was open to bring to the front.')


# ---------- what each task of an attack looks like so far (Attack UX: Creative, Round 1, A3) ----------
# "A wall of cards", each with the last picture its Claude looked at while checking its own work. Claude Code writes every
# picture Claude looks at whole into the conversation's transcript, as it was at that moment, so they are read from there:
# the file itself may have been drawn over since, or be gone with the task's copy of the folder.
LOOKED_FILE = 'pictures.json'                 # in the attack's results folder: each task's pictures, the oldest first
LOOKED_MOST = 12                              # the newest kept of a task
LOOKED_READ = 0.4                             # seconds one look spends on transcripts, so an attack never waits for them
LOOKED_FIND = 20.0                            # seconds before a conversation's transcripts are looked for again
STAMP = re.compile(rb'"timestamp":\s?"(\d{4}-\d\d-\d\dT[\d:.]+Z)"')


class Looked:
    def __init__(self, folder, budget=LOOKED_READ):
        self.folder, self.budget = folder, budget
        self.found, self.runs, self.hooked, self.said = {}, {}, (0.0, {}), ''

    def sessions(self, tid):
        """The Claude sessions of a conversation: as T3's own data has them, else as Claude's hooks named their thread."""
        ids = set()
        try:
            db = sqlite3.connect('file:' + urllib.parse.quote((t3_home() / 'userdata' / 'statev2.sqlite').as_posix()) + '?mode=ro', uri=True, timeout=2)
            try:
                for (raw,) in db.execute('select payload_json from orchestration_v2_projection_provider_threads where thread_id = ?', (tid,)):
                    ids.add(str(((json.loads(raw) or {}).get('nativeThreadRef') or {}).get('nativeId') or ''))
            finally:
                db.close()
        except Exception as e:
            if str(e) != self.said:               # said once, not at every look
                self.said = str(e)
                watch_log("Reading T3's sessions: " + str(e))
        ids = {i for i in ids if SLUG.match(i)}
        if not ids:
            if time.monotonic() - self.hooked[0] > LOOKED_FIND or not self.hooked[0]:
                by = {}
                for f in self.folder.glob('*.json'):
                    d = load_json(f) or {}
                    if d.get('kind') == 'claude-session' and isinstance(d.get('thread'), str) and SLUG.match(str(d.get('session') or '')):
                        by.setdefault(d['thread'], set()).add(d['session'])
                self.hooked = (time.monotonic(), by)
            ids = self.hooked[1].get(tid, set())
        return ids

    def transcripts(self, tid):
        had = self.found.get(tid)
        if not had or time.monotonic() - had[0] > LOOKED_FIND:
            roots = {str(h): h / 'projects' for h in claude_homes().values()}.values()       # every Claude keeps its own (Claude Account, Round 1)
            had = self.found[tid] = (time.monotonic(), sorted(str(f) for i in self.sessions(tid) for root in roots for f in root.glob('*/' + i + '.jsonl')))
        return had[1]

    def of_run(self, run):
        """What is kept of an attack: when its pictures last changed, and each task's, as its file has them."""
        st = self.runs.get(run)
        if not st:
            d = load_json(results_dir(self.folder, run) / LOOKED_FILE) or {}
            kept = d.get('tasks') if isinstance(d.get('tasks'), dict) else {}
            st = self.runs[run] = {'at': d.get('at') if isinstance(d.get('at'), int) else 0, 'tasks': {
                k: {'list': [x for x in v if isinstance(x, dict) and FILE_NAME.match(str(x.get('file') or '')) and isinstance(x.get('at'), int)]} for k, v in kept.items() if isinstance(v, list)}}
        return st

    def at(self, run):
        return self.of_run(run)['at']

    def line(self, st, line, started):
        """One line of a transcript: a file Claude reads, or what it saw."""
        if not st.get('from'):                    # its work begins with the first line after the attack did
            m = STAMP.search(line)
            if not m or iso_ms(m.group(1).decode()) < started:
                return
            st['from'] = iso_ms(m.group(1).decode())
        reads, saw = b'"tool_use"' in line and b'"Read"' in line, b'"tool_result"' in line and b'"image"' in line
        if not reads and not saw:
            return
        try:
            d = json.loads(line)
        except ValueError:
            return
        content = (d.get('message') or {}).get('content') if isinstance(d, dict) and d.get('type') in ('user', 'assistant') and isinstance(d.get('message'), dict) else None
        at = iso_ms(d.get('timestamp')) if content else 0
        for b in content if isinstance(content, list) else []:
            if not isinstance(b, dict):
                continue
            if b.get('type') == 'tool_use' and isinstance(b.get('input'), dict):
                st['paths'][b.get('id')] = str(b['input'].get('file_path') or '')
            elif b.get('type') == 'tool_result' and isinstance(b.get('content'), list) and at >= started:
                path = st['paths'].pop(b.get('tool_use_id'), '')
                for i in b['content']:
                    src = i.get('source') if isinstance(i, dict) and i.get('type') == 'image' else None
                    if isinstance(src, dict) and src.get('type') == 'base64' and src.get('media_type') in IMAGE_EXT and isinstance(src.get('data'), str) and self.its_own(path, st['from']):
                        st['new'].append({'at': at, 'name': re.split(r'[\\/]', path)[-1][:120], 'data': src['data'], 'ext': IMAGE_EXT[src['media_type']]})
                        del st['new'][:-LOOKED_MOST]

    def its_own(self, path, since):
        """Whether a picture is of its work: not one you gave it, nor one from before it began, such as the art it starts
        from or a mock. One whose file is gone since was."""
        if not path:
            return True                           # a screenshot, from a tool
        try:
            p = pathlib.Path(path)
            if any(p.is_relative_to(d) for d in (t3_home() / 'userdata' / 'attachments', self.folder / SUB / FILES)):
                return False
            return p.stat().st_mtime * 1000 >= since
        except (OSError, ValueError):
            return True

    def step(self, runs):
        """The pictures of every attack at work brought up to date, for as long as a look may take."""
        end = time.monotonic() + self.budget
        for run in runs.values():
            if run.get('state') not in ('running', 'finishing', 'stopping'):
                continue
            st, moved = self.of_run(run['id']), False
            for key, t in run['tasks'].items():
                if t.get('thread') and time.monotonic() < end and self.read(run, key, st['tasks'].setdefault(key, {'list': []}), t['thread'], end):
                    moved = True
            if moved:
                self.keep(run['id'], st)

    def read(self, run, key, st, tid, end):
        for k, v in (('read', {}), ('paths', {}), ('new', [])):
            st.setdefault(k, v)
        for path in self.transcripts(tid):
            while True:
                at = st['read'].get(path, 0)
                try:
                    if os.path.getsize(path) <= at:
                        break
                    lines, to = whole_lines(path, at, USAGE_CHUNK)
                except OSError:
                    break
                for line in lines:
                    self.line(st, line, run.get('started') or 0)
                st['read'][path] = to
                if to == at:                      # a line still being written
                    break
                if time.monotonic() > end:
                    return False                  # more of it at the next look: nothing is shown half read
        if not st['new']:
            return False
        names, was = {}, st['list']
        for x in was:
            names[x['file']] = x
        for x in st['new']:                       # the same picture looked at again is one, the later
            file = 'w-' + hashlib.sha1((run['id'] + '|' + key + '|' + x['data']).encode('ascii', 'ignore')).hexdigest()[:24] + '.' + x['ext']
            out = self.folder / SUB / FILES / file
            if not out.exists():
                out.parent.mkdir(parents=True, exist_ok=True)
                tmp = out.with_suffix('.tmp')
                tmp.write_bytes(base64.b64decode(x['data']))
                os.replace(tmp, out)
            names[file] = {'file': file, 'at': max(x['at'], (names.get(file) or {}).get('at', 0)), 'name': x['name']}
        st['new'] = []
        st['list'] = sorted(names.values(), key=lambda x: x['at'])[-LOOKED_MOST:]
        for file in set(names) - {x['file'] for x in st['list']}:
            (self.folder / SUB / FILES / file).unlink(missing_ok=True)
        return st['list'] != was

    def keep(self, run, st):
        st['at'] = max(int(time.time() * 1000), st['at'] + 1)
        out = results_dir(self.folder, run) / LOOKED_FILE
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix('.tmp')
        tmp.write_text(json.dumps({'app': APP, 'kind': 't3-attack-pictures', 'version': 1, 'at': st['at'], 'tasks': {k: t['list'] for k, t in st['tasks'].items() if t['list']}}), encoding='utf-8')
        os.replace(tmp, out)


class Watcher:
    def __init__(self, folder, once=False):
        self.chats, self.helpers = Chats(folder), Helpers()
        self.looked = Looked(folder, 1e9 if once else LOOKED_READ)       # what each task of an attack looks like
        self.cafe = CafeRuns(folder)             # the Nullovation Cafe's talks, started by the clock or when the city asks
        self.later = Later(folder)               # the messages that wait for their hour
        self.looks = Looks(folder)               # the reviews of everything together, and those asked for by hand
        self.call = CallKey(folder)              # the secretary's key from any window, held once the watcher runs
        self.known = Knowledge()                 # and what the secretary knows of the city, kept up to date from then on
        self.once = once
        self.usage = Usage(1e9 if once else USAGE_READ)
        self.folder, self.mcp, self.roots, self.rooted, self.last, self.wrote, self.beat = folder, None, {}, 0, {}, '', 0.0
        self.organize_error = ''
        self.all = {}                             # every Claude thread T3 listed at the last look, by id: an attack's threads (1.0.0)
        self.pending = {}                         # how many requests wait for you, by thread, as last read
        self.checked = {}                         # folder -> (when, its state): the city's folder checks (1.0.0)
        self.lefts = {}                           # (folder, branch) -> (when, what waits on it): branches left behind (1.0.21)
        self.made = {}                            # (commit message, its place) -> (when, the commit that holds it): commits made by hand
        self.rt = None                            # T3's address at the last look, for a turn to stop there (1.0.21)
        self.stops = {}                           # why a thread stopped, by thread, as last read (1.0.20)
        self.lost = (set(), 0)                    # the attacks' threads T3 did not list, and when they were last looked for (1.0.25)
        self.cleaned = {}                         # attack -> when its stuck merge's folder was last looked at (1.0.20)
        self.homed = {}                           # and when the folder of a branch on trial was last looked at
        self.project_defaults = {}                # a project's folder -> its own default model, when it has one (1.0.13)
        self.models, self.modeled = None, 0       # Claude's models as T3 last listed them, and when (1.0.13)
        self.accounts = []                        # and T3's Claudes themselves, by the names T3 gives them (Claude Account, Round 1)
        self.copied = 0                           # when copies that came back were last looked for
        self.tracked = None                       # when the attacks' tracks were last noted, by this watcher or the one before it
        self.rows = {}                            # each thread as this look wrote it, by id: what a waiting one asks

    def connect(self, rt):
        self.mcp = reading(rt)

    def projects(self):
        """Each T3 project's folder, refreshed each minute, or at once for a project not seen yet."""
        if time.time() - self.rooted > 60:
            got = self.mcp.tool('t3_project_list', {})
            items = got.get('projects', []) if isinstance(got, dict) else got if isinstance(got, list) else []
            self.roots = {p.get('id'): p.get('workspaceRoot') or '' for p in items if isinstance(p, dict)}
            self.project_defaults = {p['workspaceRoot']: model_selection(p.get('defaultModelSelection')) for p in items
                                     if isinstance(p, dict) and isinstance(p.get('workspaceRoot'), str) and model_selection(p.get('defaultModelSelection'))}
            self.rooted = time.time()
        return self.roots

    def models_now(self):
        """Claude's models as T3 lists them, read each minute; the last list kept when a read fails, and None from a T3
        whose tools have no list."""
        if time.time() - self.modeled > MODELS_EVERY:
            self.modeled = time.time()
            try:
                caps = self.mcp.tool('orchestrator_capabilities', {})
                got = claude_models(caps)
                self.models = got or self.models
                if got:
                    self.accounts = claude_accounts(caps)
            except Exception as e:
                watch_log('Reading T3\'s models: ' + str(e))
        return self.models

    def latest(self, t):
        """A thread's latest message, and how many of its requests wait for you (T3's pendingRequestCount, None when the
        read gives none), read again only when the thread changed."""
        tid, stamp = t['threadId'], str(t.get('updatedAt')) + ':' + str(t.get('itemCount')) + ':' + str(t.get('status'))
        had = self.last.get(tid)
        if had and had[0] == stamp:
            return had[1], had[2]
        n = t.get('itemCount') if isinstance(t.get('itemCount'), int) else 0
        got = self.mcp.tool('t3_thread_read', {'threadId': tid, 'view': 'messages', 'limit': 4, 'maxCharsPerItem': LAST_MAX,
                                               **({'beforePosition': n + 1} if n else {})})
        items = got.get('items', []) if isinstance(got, dict) else []
        mine = [i for i in items if isinstance(i, dict) and i.get('type') == 'assistant_message' and str(i.get('text') or '').strip()]
        last = None
        if mine:
            text, more = whole_text(self.mcp, tid, mine[-1])
            last = {'text': text, 'more': more, 'at': iso_ms(mine[-1].get('updatedAt'))}
        th = got.get('thread') if isinstance(got, dict) else None
        n = th.get('pendingRequestCount') if isinstance(th, dict) else None
        pending = n if isinstance(n, int) and not isinstance(n, bool) else None
        self.last[tid] = (stamp, last, pending)
        self.pending[tid] = pending
        return last, pending

    def asks(self, tid):
        """What a waiting thread asks: its questions with their choices; none listed means an approval, which T3's
        tools leave out."""
        got = self.mcp.tool('t3_pending_request', {'action': 'list', 'threadId': tid})
        out = []
        for rid in (got.get('requestIds') if isinstance(got, dict) else [])[:3]:
            q = self.mcp.tool('t3_pending_request', {'action': 'read', 'threadId': tid, 'requestId': rid})
            qs = q.get('questions', []) if isinstance(q, dict) else []
            out.append({'request': rid, 'questions': [{'id': x.get('id'), 'header': x.get('header', ''), 'question': x.get('question', ''),
                'options': [{'label': o.get('label', ''), 'description': o.get('description', '')} for o in x.get('options') or [] if isinstance(o, dict)],
                'multi': bool(x.get('multiSelect')), 'custom': x.get('allowCustomAnswer') is not False} for x in qs if isinstance(x, dict)]})
        return out

    @staticmethod
    def attack_threads():
        """The conversations of the attacks still going: each task's, its review's and the merges'."""
        out = set()
        for v in read_looks().values():           # and a review's of everything together, or asked for by hand, with whoever fixes what it found
            if v['state'] not in LOOK_OVER:
                out |= {v.get('thread'), v.get('fixer'), v.get('by')}
        for r in read_attacks().values():
            if r.get('state') != 'finished':
                out |= {x for t in r['tasks'].values() for x in (t.get('thread'), (t.get('review') or {}).get('thread'))} | {(r.get('merge') or {}).get('thread')}
        return out - {None, ''}

    def listed(self, mine):
        """Claude's threads as T3 lists them, newest first, a hundred at a time: read on while a thread of an attack is not
        among them, since one that waits on you for a day is far down once several attacks work (1.0.25). One T3 no
        longer has is looked for once a minute."""
        threads, cursor = {}, None
        for _ in range(LIST_PAGES):
            got = self.mcp.tool('t3_thread_list', {'allProjects': True, 'limit': 100, **({'cursor': cursor} if cursor else {})})
            for t in got.get('threads', []) if isinstance(got, dict) else []:
                if isinstance(t, dict) and t.get('threadId') and (str(t.get('providerInstanceId') or '').startswith('claude')       # Claude only (W2b),
                                                                   or t.get('providerInstanceId') in [a['id'] for a in self.accounts]):     # every account of it
                    threads.setdefault(t['threadId'], t)
            left, cursor = mine - set(threads), got.get('nextCursor') if isinstance(got, dict) else None
            if not left or not isinstance(cursor, int) or (left == self.lost[0] and time.time() - self.lost[1] < 60):
                break
        if left != self.lost[0] or time.time() - self.lost[1] >= 60:
            self.lost = (left, time.time())
        return threads

    def snapshot(self, rt):
        now, mine = int(time.time() * 1000), self.attack_threads()
        self.all = self.listed(mine)
        keep = [t for t in self.all.values() if t['threadId'] in mine or t.get('status') in ACTIVE or now - iso_ms(t.get('updatedAt')) < RECENT_MS]
        keep.sort(key=lambda t: (t['threadId'] in mine, iso_ms(t.get('updatedAt'))), reverse=True)       # an attack's come first, and are never left out
        roots, env, out = self.projects(), environment_id(), []
        for t in keep[:MAX_THREADS + sum(t['threadId'] in mine for t in keep)]:
            if t.get('projectId') not in roots:
                self.rooted = 0
                roots = self.projects()
            row = {'id': t['threadId'], 'env': env, 'title': str(t.get('title') or '')[:200], 'status': str(t.get('status') or 'idle'), 'folder': roots.get(t.get('projectId'), ''),
                   'model': str(t.get('model') or ''), 'account': str(t.get('providerInstanceId') or '')[:80],        # the Claude it runs on: it stays there
                   'updated': iso_ms(t.get('updatedAt')), 'created': iso_ms(t.get('createdAt')),
                   'background': len(t.get('pendingBackgroundTasks') or []), 'settled': t.get('settled') is True}
            pending = None
            try:
                row['last'], pending = self.latest(t)
                if pending is not None:
                    row['pending'] = pending
            except Exception as e:
                watch_log('Reading ' + t['threadId'] + ': ' + str(e))
            row['status'], bg = thread_status(t, pending)
            if bg:                                    # Claude waits on its own command, the tests: at work, not waiting on you
                row['bgWait'] = True
                waits = awaited(t)
                if waits:
                    row['waits'] = waits              # Claude's words for it, said in the Attack panel
            elif row['status'] == 'waiting':
                try:
                    row['asks'] = self.asks(t['threadId'])
                    row['approval'] = not row['asks']
                except Exception as e:
                    watch_log('Reading ' + t['threadId'] + ': ' + str(e))
            out.append(row)
        out.sort(key=lambda r: r['updated'], reverse=True)
        self.rows = {r['id']: r for r in out}
        alive = {r['id'] for r in out}
        for k in [k for k in self.last if k not in alive]:
            del self.last[k]
        for k in [k for k in self.pending if k not in alive]:
            del self.pending[k]
        snap = {'running': True, 't3': str(rt.get('serverVersion') or ''), 'threads': out}
        models = self.models_now()                # the T3 agent list follows T3 (1.0.13)
        if models:
            snap['models'] = models
            snap['accounts'] = self.accounts      # the city offers the choice once there are two,
            snap['account'], snap['accountAt'] = picked_account(self.folder, True)     # and shows the one the helper reads: what a start will really follow
            snap['defaults'] = {'global': t3_default(), 'projects': [{'folder': f, **s} for f, s in sorted(self.project_defaults.items())]}
        return snap

    def write(self, data):
        """t3/watch.json, swapped in whole; an unchanged look is written again only every BEAT seconds."""
        body = json.dumps(data, sort_keys=True)
        if body == self.wrote and time.time() - self.beat < BEAT:
            return
        self.wrote, self.beat = body, time.time()
        out = self.folder / SUB / WATCH_FILE
        tmp = out.with_suffix('.tmp')
        tmp.write_text(json.dumps({'app': APP, 'kind': 't3-watch', 'version': 1, 'setup': SETUP, 'at': int(time.time() * 1000), **data}), encoding='utf-8')
        os.replace(tmp, out)

    def organize(self, rt, rows):
        """Settles and unsettles what the city asked (0.1.98): an unsettle at once, a settle once Claude's turn there has
        ended (the thread no longer working, waiting on you, or holding a queued message), a thread already as asked
        left alone. One asked to stop has its turn stopped first, and settles at a later look. One full-access sign-in for the
        batch. Returns the results of the last hour, for watch.json."""
        items, done = read_organize()
        now = time.time() * 1000
        seen = {r['id']: r for r in rows if isinstance(r, dict) and r.get('id')}
        was = json.dumps([items, done], sort_keys=True)
        def result(tid, do, ok, error=''):
            done.append({'thread': tid, 'do': do, 'ok': ok, 'at': int(time.time() * 1000), **({'error': error[:200]} if error else {})})
        due, halt = {}, []
        for tid, it in list(items.items()):
            r, stopped = seen.get(tid), it.get('stopped', 0)
            if it.get('stop') and not (r and r.get('status') not in ACTIVE) and now - stopped >= ORGANIZE_RETRY * 1000:
                halt.append(tid)                  # at work, or not listed yet: asked again in a while while it still is
                continue
            if now - it.get('at', 0) > ORGANIZE_DAYS * 86400000:
                del items[tid]
                result(tid, it['do'], False, 'Claude\'s turn there did not end within ' + str(ORGANIZE_DAYS) + ' days.')
            elif r and r.get('settled') is (it['do'] == 'settle'):
                del items[tid]                    # as asked already: settled in T3 itself, or never settled
                result(tid, it['do'], True)
            elif it['do'] == 'settle' and r and r.get('status') in ACTIVE:
                continue                          # settles when its turn ends
            elif now - it.get('tried', 0) >= (STOPPED_RETRY if now - stopped < ORGANIZE_RETRY * 1000 else ORGANIZE_RETRY) * 1000:
                due[tid] = it
        if due or halt:
            def go(mcp):
                for tid in halt:
                    try:
                        mcp.tool('t3_thread_interrupt', {'threadId': tid, 'stop': True, 'reason': 'The user cancelled it in Nullovation City.'})
                    except Exception as e:
                        watch_log('T3 did not stop ' + tid + ': ' + str(e))
                for tid, it in due.items():
                    try:
                        mcp.tool('t3_thread_organize', {'threadId': tid, 'action': it['do']})
                        del items[tid]
                        result(tid, it['do'], True)
                        if tid in seen:
                            seen[tid]['settled'] = it['do'] == 'settle'   # this look's watch.json says it as it is now
                    except Exception as e:
                        why = str(e).split(': ', 1)[-1]
                        if it['do'] == 'settle' and any(w in why for w in NOT_YET):
                            it['tried'] = now         # Claude is at it again: tried at its next turn's end
                        else:
                            del items[tid]
                            result(tid, it['do'], any(w in why for w in NOTHING_TO_DO), '' if any(w in why for w in NOTHING_TO_DO) else why)
            for tid in halt:
                items[tid]['stopped'] = now
            try:
                full_access(rt['origin'], go)
                self.organize_error = ''
            except Exception as e:
                for it in due.values():
                    it['tried'] = now             # T3 would not sign the watcher in: tried again in a while
                self.organize_error = str(e)[:200]
                watch_log('Settling threads failed: ' + str(e))
        done = [r for r in done if now - r['at'] < ORGANIZE_KEEP][-20:]
        if json.dumps([items, done], sort_keys=True) != was:
            write_organize(items, done)
        return done

    # ---------- whole conversations (The Leader's Terminal) ----------
    def converse(self, tid, row=None):
        """One conversation brought up to date, and its file written when it changed: its messages, those waiting in T3's queue,
        where it stands, what it asks, the model it runs on, and why it stopped. row: what this look read of it already."""
        c = self.chats.held(tid)
        th = self.chats.read(self.mcp, tid)
        n = th.get('pendingRequestCount')
        st, bg = thread_status(th, n if isinstance(n, int) and not isinstance(n, bool) else None)
        if th.get('projectId') not in self.roots:
            self.projects()
        out = {'id': tid, 'env': environment_id(), 'title': str(th.get('title') or '')[:200], 'folder': self.roots.get(th.get('projectId'), ''), 'status': st,
               'updated': iso_ms(th.get('updatedAt')), 'turn': 0 if bg or st not in ACTIVE else run_no(th.get('activeRunId') or th.get('latestRunId')), 'items': c['items']}
        if bg:
            out['bgWait'] = True
            if awaited(th):
                out['waits'] = awaited(th)
        elif st == 'waiting':
            out['asks'] = row['asks'] if row and row.get('status') == 'waiting' and 'asks' in row else self.asks(tid)
            out['approval'] = not out['asks']
        elif st in FAILED:
            out['stopped'] = self.stopped(tid, th)
        self.queue_of(tid, c)
        if c['queue']:
            out['queued'] = c['queue']
        if c['helpers']:
            out['helpers'] = c['helpers']
        if not c['agent'] or time.monotonic() - c['agentAt'] > AGENT_EVERY:
            self.agent_of(tid, c)
        if c['agent']:
            out['agent'] = c['agent']
        if c.get('asked'):
            out['asked'] = c['asked']
        self.chats.write(tid, out)
        c['stamp'] = self.stamp(th)

    def queue_of(self, tid, c):
        """The messages waiting in T3's queue for a conversation, each by the turn it will be. T3 not saying holds nothing else
        of the conversation back: then it is as it last said."""
        try:
            got = self.mcp.tool('t3_queue', {'action': 'list', 'threadId': tid, 'limit': 20})
            c['queue'] = [self.queued(tid, q)
                          for q in (got.get('items') if isinstance(got, dict) else None) or [] if isinstance(q, dict) and q.get('queuedRunId')]
        except Exception as e:
            watch_log('Reading the queue of ' + tid + ': ' + str(e))

    def queued(self, tid, q):
        text, files = self.chats.shown.yours(tid, '', self.queued_text(tid, q))      # those T3's own window queued show once it runs
        return {'run': str(q['queuedRunId']), 'text': text, **({'files': files} if files else {})}

    def queued_text(self, tid, q):
        if not q.get('truncated'):
            return str(q.get('text') or '')
        try:
            return str(self.mcp.tool('t3_queue', {'action': 'read', 'threadId': tid, 'queuedRunId': q['queuedRunId']}).get('text') or q.get('text') or '')
        except Exception:
            return str(q.get('text') or '')

    def agent_of(self, tid, c):
        """The model, effort and Ultracode a conversation goes on with, as T3 holds them now."""
        try:
            sel = self.mcp.tool('t3_thread_configure', {'threadId': tid})
            c['agent'] = model_selection(sel.get('modelSelection') if isinstance(sel, dict) else None) or c['agent']
            c['agentAt'] = time.monotonic()
        except Exception as e:
            watch_log('Reading the model of ' + tid + ': ' + str(e))

    @staticmethod
    def stamp(t):
        return ':'.join(str(t.get(k)) for k in ('updatedAt', 'itemCount', 'status', 'title'))

    def conversations(self, rows):
        """Each thread of this look whose conversation changed since it was kept, the attacks' and the latest first, while there
        is time: the rest at the next looks."""
        until, helping = time.monotonic() + (1e9 if self.once else CHAT_BUDGET), self.helpers.now()
        for r in rows:
            t = self.all.get(r['id']) or {}
            if not self.helped(r['id'], helping) and self.chats.held(r['id'])['stamp'] == self.stamp(t):
                continue
            try:
                self.converse(r['id'], r)
            except Exception as e:
                watch_log('Keeping the conversation ' + r['id'] + ': ' + str(e))
            if time.monotonic() > until:
                break
        self.chats.sweep()

    def say_on(self, rows):
        """What each conversation of this look runs on, its effort and Ultracode too, as its own file has it from T3: T3's list
        of them names the model alone. One not read yet says nothing of it."""
        for r in rows:
            agent = self.chats.held(r['id'])['agent'] or {}
            if agent.get('model') == r['model']:
                r['on'] = runs_on(agent)

    def helped(self, tid, helping):
        """Whether a conversation's helpers are others than its file says: T3 does not call it changed for an agent of a workflow."""
        c, now = self.chats.held(tid), helping.get(tid, [])
        if c['helpers'] == now:
            return False
        c['helpers'] = now
        return True

    def follow(self):
        """The conversation in view in the city, between two looks: read again when T3 says it changed, when a helper of Claude's
        there starts or ends, or while a message of yours waits for Claude to read it."""
        ids = self.chats.open_now()
        helping = self.helpers.now() if ids else {}
        for tid in ids:
            c = self.chats.held(tid)
            got = self.mcp.tool('t3_thread_read', {'threadId': tid, 'view': 'messages', 'limit': 1, 'runLimit': 1, 'maxCharsPerItem': 1})
            th = (got.get('thread') if isinstance(got, dict) else None) or {}
            if self.helped(tid, helping) or self.stamp(th) != c['stamp'] or c['queue'] or any(i['by'] != 'claude' and not i.get('read') for i in c['items'][-CHAT_TAIL:]) \
                    or time.monotonic() - c['agentAt'] > AGENT_EVERY:
                self.converse(tid)

    def chat_asks(self):
        """What the city asks of one conversation (t3/chat-ask-<id>.json): Stop, or another model. Each names the thread, and
        nothing to say to it. How it went is said in the conversation's own file. Or a file it names, to read: that one is
        answered as a send is, in <id>.done.json."""
        def fine(d):
            return isinstance(d.get('thread'), str) and SLUG.match(d['thread']) and isinstance(d.get('id'), str) and SLUG.match(d['id']) and (
                d.get('do') == 'stop' and time.time() * 1000 - d['at'] < STOP_STALE or d.get('do') == 'agent' and bool(d.get('model')) and not read_agent(d, '')[1]
                or d.get('do') == 'file' and isinstance(d.get('path'), str) and bool(BRING_PATH.match(d['path'])))
        for d in take_asks(self.folder, 'chat-ask', 't3-chat-ask', fine):
            tid, why = d['thread'], ''
            if d['do'] == 'file':
                try:
                    if not self.chats.held(tid)['items']:      # kept by a watcher from before: read whole first
                        self.converse(tid)
                except Exception as e:
                    watch_log('Reading the conversation ' + tid + ': ' + str(e))
                write_answer(self.folder, d['id'], self.chats.bring(tid, d['path']))
                continue
            if d['do'] == 'agent':
                why = configure_thread(tid, read_agent(d, '')[0])
            else:
                try:
                    full_access(self.rt['origin'], lambda mcp: mcp.tool('t3_thread_interrupt', {'threadId': tid, 'stop': True, 'reason': 'The user stopped it in Nullovation City.'}))
                except Exception as e:
                    why = str(e).split(': ', 1)[-1][:300]
            c = self.chats.held(tid)
            c['asked'] = {'id': d['id'], 'do': d['do'], 'ok': not why, 'at': int(time.time() * 1000), **({'why': why} if why else {})}
            c['agentAt'] = 0.0
            try:
                self.converse(tid)
            except Exception as e:
                watch_log('Keeping the conversation ' + tid + ': ' + str(e))

    def rest(self, wait):
        """The seconds until the next look, with the conversation in view followed meanwhile, and what is asked of one done."""
        until = time.monotonic() + wait
        while True:
            left = until - time.monotonic()
            if left <= 0:
                return
            time.sleep(min(FOLLOW_EVERY, left) if self.mcp else left)
            if self.mcp:
                try:
                    self.chat_asks()
                    self.follow()
                except Exception as e:
                    watch_log('Following a conversation: ' + str(e))

    # ---------- an attack (1.0.0) ----------
    def result(self, run, name, since=0):
        """What Claude wrote in one of the attack's result files: { result, why, ... }, or None. since: a word that waits
        or got stuck, written before the thread was at it again, is its last turn's and says nothing of this one."""
        f = results_dir(self.folder, run['id']) / name
        d = load_json(f)
        if not d or not isinstance(d.get('result'), str):
            return None
        try:
            old = bool(since) and f.stat().st_mtime * 1000 + OLD_BY < since
        except OSError:
            old = False
        return None if old and d['result'] in ('round', 'waiting', 'stuck', 'clash') else d

    def stopped(self, tid, t=None):
        """Why a thread stopped (1.0.20, Moving an Attack Along, Round 1): { why } in T3's own words, or { back }, when your
        usage is back, for one the usage limit stopped. Read once a stop, from the thread's latest items."""
        t = t or self.all.get(tid) or {}
        stamp = str(t.get('updatedAt')) + ':' + str(t.get('latestRunId')) + ':' + str(t.get('status'))
        had = self.stops.get(tid)
        if had and had[0] == stamp:
            return had[1]
        out = {'why': 'T3 ended its turn before the work was done.'}
        try:
            got = self.mcp.tool('t3_thread_read', {'threadId': tid, 'view': 'activity', 'limit': 12, 'maxCharsPerItem': 400})
            items = [i for i in (got.get('items', []) if isinstance(got, dict) else []) if isinstance(i, dict)]
            last = lambda *types: next((i for i in reversed(items) if i.get('type') in types), None)
            words = lambda i: re.sub(r'\s+', ' ', str((i or {}).get('text') or '')).strip()
            err, cut = next((i for i in reversed(items) if i.get('type') == 'error' and i.get('status') == 'failed'), None), last('run_interrupt_result')
            if t.get('status') == 'failed' and err:
                if 'usage limit' in str(err.get('title') or '').lower():
                    notice = next((i for i in reversed(items) if i.get('type') == 'system_notice' and 'limit' in words(i).lower()), None)
                    out = {'back': limit_back(words(notice), iso_ms((notice or {}).get('updatedAt'))) or self.usage_back(str(t.get('providerInstanceId') or '') or None) or 0}
                else:
                    out = {'why': words(err)[:300] or out['why']}
            elif t.get('status') == 'interrupted' and cut and 'user' in words(cut).lower():
                out = {'why': 'You stopped it in T3.'}
        except Exception as e:
            watch_log('Reading why ' + str(tid) + ' stopped: ' + str(e))
            return out                            # read again at the next look
        self.stops[tid] = (stamp, out)
        return out

    def usage_back(self, account=None):
        """When a window of Claude's that is used up starts over, by the usage the watcher reads (1.0.18), or None: the
        account's that the thread runs on, each Claude having its own."""
        try:
            u = self.usage.now(account) or {}
        except Exception:
            return None
        if account and u.get('account') != account:
            return None                           # nothing known of that Claude: never another's hour
        out = [w['resets'] for w in (u.get('week'), u.get('session')) if isinstance(w, dict) and w.get('resets') and (w.get('used') or 0) >= 100]
        return max(out) if out else None

    def status(self, tid):
        """An attack's thread as T3's window shows it: a task or the merge waiting on its own command is at work."""
        t = self.all.get(tid) if tid else None
        return thread_status(t, self.pending.get(tid))[0] if t else ''

    def waits(self, tid):
        """Claude's words for the commands an attack's thread waits on, while it waits on them rather than on you."""
        t = self.all.get(tid) if tid else None
        return awaited(t) if t and thread_status(t, self.pending.get(tid))[1] else []

    def prompt(self, run, thread, message, title):
        """One of the watcher's own prompts into the merge thread, which it starts the first time, in the building's
        folder itself, on the agent picked for the merges (1.0.23), else the attack's. Returns T3's answer."""
        if thread:
            return send_to_thread({'thread': thread, 'message': message})
        agent = run.get('mergeAgent') or run
        return start_thread({'folder': run['folder'], 'message': message, 'title': title, 'provider': agent.get('provider', ''), 'model': agent.get('model', ''),
                             'effort': agent.get('effort', ''), 'ultracode': agent.get('ultracode')})

    # ---------- a model for each task, and the next wave (1.0.23) ----------
    def tune(self, run, d, now):
        """The city changed the model of a task, or of the merges, in a running attack: its conversation goes on with it from
        its next turn, and one that has not started starts on it. When T3 would not, it says why and keeps what it has."""
        if d['do'] == 'alone':
            run.pop('then', None)
            return
        if d['do'] == 'leave':                    # told to its leader: what waits here is answered for him, from a minute on
            a = run.setdefault('away', {})
            if not self.left(run):
                a['at'] = now
            return
        if d['do'] == 'back':                     # the next questions wait for him again; what was answered stays said
            if self.left(run):
                run['away']['back'] = now
            return
        if d['do'] == 'review':                   # for what is not reviewed yet; one that stopped goes on without (1.0.24)
            run.pop('review', None)
            if d['on']:
                run['review'] = True
            for k in [] if d['on'] else run['order']:
                self.skip_review(run, k, now)
            return
        if d['do'] == 'skip':
            self.skip_review(run, d['key'], now)
            return
        if d['do'] == 'look':                     # which are reviewed: one task, or everything together at the end (Extra Review, Round 2, part 2)
            if d['key'] == WHOLE_KEY:
                began = bool((run.get('finish') or {}).get('sent'))
                if d['on'] and not began:         # once its last step began, the push does not wait for one more
                    run['whole'] = d['of']
                elif not d['on']:
                    run.pop('whole', None)
                    for v in [v for v in self.looks.of(run) if v['kind'] == 'whole' and v.get('step') == 'review'] if began else []:
                        self.looks.end(self, v, now, 'let')
            else:
                run['unpicked'] = [k for k in run.get('unpicked', []) if k != d['key']] + ([] if d['on'] else [d['key']])
                if not d['on']:
                    self.skip_review(run, d['key'], now)
            return
        if d['do'] == 'hold':                     # Wait: nothing goes until an answer changes, or Done Answering is pressed
            t = run['tasks'].get(d['key'])
            if t and t.pop('goesAt', None):
                t['held'] = True
            return
        if d['do'] == 'readFirst':                # for the merges still to come: one that waits to be read now still does
            run.pop('readFirst', None)
            if d['on']:
                run['readFirst'] = True
            return
        agent, key, t = read_agent(d, '')[0], d['key'], run['tasks'].get(d['key'])
        if key == REVIEW_KEY and not t:           # each review is a conversation of its own: the next one takes it
            run['reviewAgent'] = agent
            return
        x = t if t else run.setdefault('merge', {}) if key == MERGE_KEY else None
        if x is None or (t and t['state'] in ENDED):
            return
        why = configure_thread(x['thread'], agent) if x.get('thread') else ''
        if why:
            x.update({'agentWhy': why, 'agentAt': now})
            return
        x.pop('agentWhy', None)
        x['on'] = runs_on(agent)
        if not t:
            run['mergeAgent'] = agent
            return
        t['agent'] = agent
        for q in run.get('queue') or []:
            if q['key'] == key:
                q['agent'] = agent

    def step_start(self, run, now):
        """The next task of a wave that started by itself: one a look, so a look never waits for twenty copies of a folder.
        With T3 closed meanwhile it is asked again."""
        if not run.get('queue'):
            return
        t = run['queue'][0]
        results = results_dir(self.folder, run['id'])
        results.mkdir(parents=True, exist_ok=True)
        rec, res = start_one(run, t, results, now)
        if not res.get('ok') and res.get('down'):
            return
        run['tasks'][t['key']] = rec
        run['queue'].pop(0)
        if not run['queue']:
            run.pop('queue')

    def follow_on(self, run, runs, now):
        """The wave after a finished one, started by itself (his tick in the Attack panel, off until he turns it on): once
        the one before is over with every task merged but the ones he let go of (his task "Auto start waves should not stop
        because I let go of a task"), and its folder is ready, whatever the attacks on other buildings are doing. It waits for
        him, the city saying why (held), when a task he did not let go of is not merged, when something in the next wave waits
        for one he did, or when the folder is not ready: what comes after would be built on it. One he put back in a wave to
        come is no longer let go of. Its tasks are as the city last told them, so one ticked off since is left out, and a wave
        with no other; the rest are told to read how they stand now (asOf; Attack UX: Methodical, Round 1, 11). One he dragged into
        the wave at work since, which T3 started there, is not started again, whether it is at work there or let go of since."""
        then, says = run.pop('then'), CitySays(self.folder, run['project'])
        joined = {k for k, t in run['tasks'].items() if t.get('state') != 'failed'}      # in this wave already, so in none to come
        then = [{**g, 'tasks': [t for t in g['tasks'] if t['key'] not in joined]} for g in then]
        while then and all(says.gone(t) for t in then[0]['tasks']):
            then = then[1:]
        if run.get('stopped') or not then or then[0]['attack'] in runs:
            return None
        if not all(t['state'] in ('merged', 'let') for t in run['tasks'].values()):
            run['held'] = 'A task of the wave before it is not merged.'
            return None
        left = left_behind(run, says)
        coming = {t.get('id') or t['key'] for w in then for t in w['tasks']}
        wait = next(((t['title'], left[i]) for t in then[0]['tasks'] if not says.gone(t) for i in t.get('after') or [] if i in left and i not in coming), None)
        if wait:
            cut = lambda s: s if len(s) <= 60 else s[:57].rstrip() + '...'
            run['held'] = '\u201c' + cut(wait[0]) + '\u201d waits for \u201c' + cut(wait[1]) + '\u201d, which you let go of.'
            watch_log('The next wave on ' + str(run.get('project')) + ' waits: ' + run['held'])
            return None
        fs = folder_state(run['folder'])
        if running_in(runs, run['folder']) or not fs.get('ok') or fs.get('branch') != run['base']:
            run['held'] = 'Another attack works in its folder.' if running_in(runs, run['folder']) else str(fs.get('why') or 'Its folder is not on ' + run['base'] + ' any more.')
            watch_log('The next wave on ' + str(run.get('project')) + ' waits: ' + run['held'])
            return None
        g = then[0]
        nxt = new_run({'attack': g['attack'], 'project': run['project'], 'folder': run['folder'], 'provider': run.get('provider', ''), 'model': run.get('model', ''), 'effort': run.get('effort', ''),
                       'merge': run.get('mergeAgent'), 'then': then[1:], 'review': run.get('review'), 'reviewer': run.get('reviewAgent'), 'readFirst': run.get('readFirst'),
                       'whole': g.get('whole'), 'root': run.get('root') or run.get('head'), 'tasks': g['tasks']}, fs, now)
        if left:
            nxt['left'] = left                    # still let go of: a wave after this one may wait for one of them
        if (run.get('away') or {}).get('at'):     # left to its leader, the next wave is too; what was answered still holds the push
            nxt['away'] = {**{k: run['away'][k] for k in ('at', 'back') if run['away'].get(k)}, **({'carried': answered_for(run)} if answered_for(run) else {})}
        asked = run.get('thenAt') or run.get('started') or now
        nxt['queue'] = [{**t, 'asOf': asked, **({'kind': 'think' if says.open(t).get('needsRound') is True else 'build'} if says.open(t) else {})} for t in g['tasks'] if not says.gone(t)]
        for t in nxt['queue']:
            nxt['order'].append(t['key'])
            nxt['tasks'][t['key']] = {'title': t['title'], 'branch': t['branch'], 'kind': t['kind'], 'thread': '', 'state': 'starting', 'since': now, **({'id': t['id']} if t.get('id') else {}),
                                      **({'agent': t['agent']} if t.get('agent') else {})}
        return nxt

    def step_tasks(self, run, now):
        for key in run['order']:
            t = run['tasks'][key]
            if t['state'] in ENDED + ('done', 'merging', 'letting'):
                continue
            step = t.get('step')                  # review or fix, between done and the line (1.0.24)
            if t.pop('trying', None):             # an attack from a watcher that tried each task first: what its try was at is left to its merge
                for k in ('against', 'asked'):
                    t.pop(k, None)
                if t['state'] == 'clash':         # two that disagree, found by its try: its merge finds them again, and says so itself
                    self.place(run, key, now)
                    continue
            tid = (t.get('review') or {}).get('thread') if step == 'review' else t.get('thread')
            st = self.status(tid)
            if not st:
                continue                          # T3 has not listed it yet: it is starting
            again, r = False, None
            if st in ACTIVE:
                for k in ('back', 'asked', 'with', 'settle', 'goesAt', 'held', 'sig'):       # its turn began, so what it was told is on its way
                    t.pop(k, None)
                waits = self.waits(tid)
                if waits:                         # its own command in the background, such as the tests
                    state, t['why'] = 'background', '; '.join(waits)
                else:
                    state = 'waiting' if st == 'waiting' else 'working'
                    t.pop('why', None)
                if step and state != 'waiting':
                    state = {'review': 'reviewing', 'fix': 'fixing'}[step]      # its review, or the fix of what it found: its tests are its why
            else:
                latest = str((self.all.get(tid) or {}).get('latestRunId') or '')
                again = bool(t.get('ran')) and latest != t['ran']       # a turn began since it last handed over
                if again and t['state'] in HANDED:                      # and ended between two looks, as one the usage limit stops at once
                    t['went'] = t.get('handed', now) + OLD_BY
                t['ran'] = latest
                if t['state'] == 'clash' and not again:
                    continue                      # its merge found it and a merged task want opposite things: it waits for the user's word, not for a turn of its own
                r = None if step else self.result(run, 'task-' + key + '.json', t.get('went'))
                if step:
                    state = (self.reviewed if step == 'review' else self.fixed)(run, key, st, again, now)
                    if not state:
                        continue                  # reviewed, and being fixed or on its way to the line
                elif r and r['result'] == 'done':
                    code, n, _ = git(run['folder'], 'rev-list', '--count', run['base'] + '..' + t['branch'])
                    if code == 0 and n.isdigit() and int(n) > 0:
                        t['doneAt'] = now
                        t['report'] = read_report(r)
                        t.pop('why', None)
                        if not (run.get('review') and key not in run.get('unpicked', []) and self.review_it(run, key, now)):
                            self.place(run, key, now)
                        continue
                    else:
                        state, t['why'] = 'idle', 'It says done, but its branch has no commits.'
                elif r and r['result'] == 'round':
                    if self.answered(run, t, r, now):
                        continue                  # its last question was answered a minute ago: told so, it goes on
                    state = 'round'
                elif r and r['result'] == 'waiting':          # Claude stopped to ask what only you can decide
                    state, t['why'] = 'waiting', str(r.get('why') or '')[:300]
                elif not again and now - t.get('asked', 0) <= ATTACK_GRACE:
                    state = t['state']            # told to carry on a moment ago: T3 has not started its turn yet
                elif st in FAILED:
                    state = 'stopped'
                    self.stopped_words(t, t.get('thread'))
                elif now - t.get('since', 0) > ATTACK_GRACE:
                    state = 'idle'
                else:
                    state = t['state']
            if state != t['state'] or again:
                if state in ('working', 'background', 'reviewing', 'fixing') and t['state'] in HANDED:
                    t['went'] = now               # at it again after it handed over: with your answers, or on what you said (1.0.20)
                elif state == 'round':
                    t.pop('went', None)           # a round waits for you again
                if state in HANDED:
                    t['handed'] = now
                if state == 'round' or (state == 'idle' and not (r and r['result'] == 'done')):
                    t.pop('why', None)            # what an error or a question said is over
                t['state'] = state

    def answered(self, run, t, r, now):
        """A round with every question answered goes on by itself, a minute after the last change to an answer or a note
        (Attack UX: Intention, Round 1, A1), the city open or closed: Claude is told "done", as Done Answering tells it.
        Wait stops it until something changes. The same answers are never sent twice. True once they are sent."""
        name = r['round'] if isinstance(r.get('round'), str) and ROUND_FILE.match(r['round']) else ''
        sig = answers_of(self.folder, name) if name else ''
        if name:
            t['round'] = name
        if not sig or sig == t.get('sent'):
            for k in ('goesAt', 'held', 'sig'):
                t.pop(k, None)
            return False
        if sig != t.get('sig'):
            t.pop('held', None)
            t.update({'sig': sig, 'goesAt': now + ANSWER_WAIT})
            return False
        if t.get('held') or now < t.get('goesAt', 0):
            return False
        got = self.prompt(run, t.get('thread'), 'done', '')
        if not got.get('ok'):
            watch_log('A round\'s answers were not sent: ' + str(got.get('error')))
            t['goesAt'] = now + ANSWER_WAIT       # and again a minute from now
            return False
        for k in ('goesAt', 'held', 'sig', 'why', 'back'):
            t.pop(k, None)
        t.update({'state': 'working', 'asked': now, 'went': now, 'told': now, 'sent': sig})
        return True

    # ---------- a second Claude's review of each finished task (1.0.24, Extra review) ----------
    def review_it(self, run, key, now, again=False):
        """Asks for a task's review: a conversation of its own, in a copy of the folder made from the task's branch, on the
        agent picked for the reviews, else the attack's. It comes once: False when the task had its review. A review T3 does
        not start waits on you, since the task may only merge once it is reviewed: Carry on asks again."""
        t, results = run['tasks'][key], results_dir(self.folder, run['id'])
        rv = t.setdefault('review', {})
        if rv.get('at'):
            return False
        if again and rv.get('thread'):
            got = self.prompt(run, rv['thread'], review_prompt(run, t, key, results, True), '')
        else:
            for end in ('.json', '.png'):         # what a review before it left
                try:
                    (results / ('review-' + key + end)).unlink()
                except OSError:
                    pass
            branch, agent = t['branch'] + '-review', run.get('reviewAgent') or run
            if git(run['folder'], 'rev-parse', '--verify', '-q', 'refs/heads/' + branch)[0] == 0:
                drop_copies(run['folder'], [branch])
            got = start_thread({'folder': run['folder'], 'message': review_prompt(run, t, key, results), 'title': ('Attack review: ' + t['title'])[:80], 'provider': agent.get('provider', ''),
                                'model': agent.get('model', ''), 'effort': agent.get('effort', ''), 'ultracode': agent.get('ultracode'), 'worktree': t['branch'], 'branch': branch})
            if got.get('down') and not again:
                return True                       # T3 closed meanwhile: asked again at the next look
            if got.get('ok'):
                rv.update({'thread': got['thread'], 'branch': branch})
        for k in ('why', 'back', 'ran'):
            t.pop(k, None)
        t['step'] = 'review'
        if got.get('ok'):
            t.update({'state': 'reviewing', 'asked': now, 'went': now})
        else:
            t.update({'state': 'stopped', 'why': str(got.get('error') or 'T3 did not start it.')[:300]})
        return True

    def reviewed(self, run, key, st, again, now):
        """What a review came to, its turn over: the task's state, or None once the review is in and the task goes on: to
        what has to be fixed, else to the line."""
        t, results = run['tasks'][key], results_dir(self.folder, run['id'])
        r = self.result(run, 'review-' + key + '.json', t.get('went'))
        said = r['result'] if r else ''
        if said == 'reviewed':
            t['review'].update({**read_review(r, results, key), 'at': now})
            for k in ('step', 'asked', 'why', 'back', 'ran'):
                t.pop(k, None)
            if t['review']['critical']:
                self.fix_it(run, key, now)
            else:
                self.place(run, key, now)
            return None
        return self.not_yet(t, t['review'].get('thread'), st, again, now, plain(r.get('why'), 300) if said == 'waiting' else None, 'Its turn ended without a review.')

    def fix_it(self, run, key, now, again=False):
        """What has to be fixed before the merge, sent to the task's own conversation, once: it is not reviewed again."""
        t, results = run['tasks'][key], results_dir(self.folder, run['id'])
        if not again:
            try:
                (results / ('fix-' + key + '.json')).unlink()
            except OSError:
                pass
            t['review']['head'] = git(run['folder'], 'rev-parse', 'refs/heads/' + t['branch'])[1]
        got = self.prompt(run, t.get('thread'), fix_prompt(run, t, key, results, again), '')
        t['step'] = 'fix'
        if got.get('ok'):
            for k in ('why', 'back'):
                t.pop(k, None)
            t.update({'state': 'fixing', 'asked': now, 'went': now})
        else:
            t.update({'state': 'stopped', 'why': str(got.get('error') or 'T3 did not take it.')[:300]})

    def fixed(self, run, key, st, again, now):
        """What the fix came to, its turn over: the task's state, or None once it is fixed and goes on to the line. A
        problem Claude found is none stays in the report, with why."""
        t, rv = run['tasks'][key], run['tasks'][key]['review']
        r = self.result(run, 'fix-' + key + '.json', t.get('went'))
        said, words = r['result'] if r else '', 'Its turn ended without saying the problems are fixed.'
        if said == 'fixed':
            left = {plain(x.get('title'), 160).lower(): plain(x.get('why'), 400) or 'Claude looked again and found it is none.'
                    for x in (r.get('left') if isinstance(r.get('left'), list) else []) if isinstance(x, dict)}
            stay = [c for c in rv['critical'] if c['title'].lower() in left]
            if len(stay) == len(rv['critical']) or git(run['folder'], 'rev-parse', 'refs/heads/' + t['branch'])[1] != rv.get('head'):
                for c in stay:
                    c['left'] = left[c['title'].lower()]
                rv['fixedAt'] = now
                rv.pop('head', None)
                for k in ('step', 'asked', 'why', 'back'):
                    t.pop(k, None)
                self.place(run, key, now)
                return None
            words = 'It says fixed, but nothing was committed on its branch since the review.'
        return self.not_yet(t, t.get('thread'), st, again, now, plain(r.get('why'), 300) if said == 'waiting' else None, words)

    def not_yet(self, t, tid, st, again, now, asks, words):
        """A review or a fix whose turn is over with nothing to go on from: it asks you something, T3 has not begun the
        turn just asked for, or it stopped, with why."""
        if asks is not None:
            t['why'] = asks
            return 'waiting'
        if not again and now - t.get('asked', 0) <= ATTACK_GRACE:
            return t['state']
        if st in FAILED:
            self.stopped_words(t, tid)
        else:
            t.pop('back', None)
            t['why'] = words
        return 'stopped'

    def skip_review(self, run, key, now):
        """A task whose review waits on you, or stopped, goes on to the line without it. One at work is left to finish."""
        t = run['tasks'].get(key)
        if not t or t.get('step') != 'review' or t['state'] not in ('stopped', 'waiting') or run.get('state') != 'running':
            return
        for k in ('step', 'asked', 'why', 'back', 'ran'):
            t.pop(k, None)
        t['review']['skipped'] = True
        self.place(run, key, now)

    # ---------- a finished task's place in line, and two that disagree (Trying Before the Merge, Round 1) ----------
    def place(self, run, key, now):
        """Where a finished task goes: into the line, in the order they finished. Nothing tries it first: its merge joins
        it with what is merged, once (his task "Analyze whether an attack should try tasks before they merge"; Round 1, A1:
        "At its merge", A1a: "Never"). From 1.0.22 to 1.2.16 its own Claude tried it in its copy before it got here, and
        again after every merge git found a clash with: 116 tries in 27 attacks, none of which met two tasks that disagree."""
        t = run['tasks'][key]
        if run.get('home') and not t.get('own'):  # its work alone, as it finished: what its branch goes back to when the rest is thrown away
            t['own'] = git(run['folder'], 'rev-parse', '--verify', '-q', 'refs/heads/' + t['branch'])[1]
        for k in ('why', 'back', 'with', 'settle'):
            t.pop(k, None)
        t['state'] = 'done'
        run['line'] = sorted([k for k in run['line'] if k != key] + [key], key=lambda k: (run['tasks'][k].get('doneAt', 0), run['order'].index(k)))

    def word_at(self, run, name):
        """When one of the attack's result files was written, in ms, or 0 with none: what tells one word from the next."""
        try:
            return int((results_dir(self.folder, run['id']) / name).stat().st_mtime * 1000)
        except OSError:
            return 0

    def apart(self, run, key, r, now):
        """Two tasks that want opposite things, found at the merge: the merge thread picked neither, took its merge back
        out of the folder and said what the two disagree about. The task steps aside and waits for the user, its row
        saying so, and the line goes on with the next one, as a clash did when tasks were tried first. False while
        something of the merge is still in the folder: it is stuck there, and its row says that. Of the merge is a file
        the branch changes, uncommitted there and not so before the merge began, or committed since. Any other file is the
        user's, and holds nothing. The word is taken once (clashed): it stays in its file when the merge is asked for
        again, and is the last turn's then, however young."""
        m, t, folder = run['merge'], run['tasks'][key], run['folder']
        fs, since = folder_state(folder), set()
        if fs.get('branch') != run['base']:
            return False
        if m.get('from') and fs.get('head') != m['from']:      # something was committed there since the merge began
            code, out, _ = git(folder, 'diff', '--name-only', '--no-renames', '-z', m['from'], 'HEAD')
            if code != 0:
                return False
            since = {x for x in out.split('\0') if x}
        if ((uncommitted(folder) - set(m.get('yours') or [])) | since) & branch_files(folder, run['base'], t['branch']):
            return False
        words = lambda k, n=300: re.sub(r'\s+', ' ', str(r.get(k) or '')).strip()[:n]
        t.update({'state': 'clash', 'why': words('why'), 'with': words('with', 200), 'settle': words('settle'), 'handed': now, 'clashed': self.word_at(run, 'merge-' + key + '.json')})
        for k in ('agreed', 'back', 'asked'):
            t.pop(k, None)
        self.free(m)
        return True

    def stopped_words(self, x, tid):
        """A task, the merge or the finish that stopped says why, or when your usage is back."""
        said = self.stopped(tid)
        for k in ('why', 'back'):
            if k in said:
                x[k] = said[k]
            else:
                x.pop(k, None)

    def step_merge(self, run, now):
        m, results = run.setdefault('merge', {}), results_dir(self.folder, run['id'])
        cur = m.get('current')
        if cur and run['tasks'][cur]['state'] == 'letting':
            return                                # its merge is being taken back: the line waits for the folder (1.0.21)
        if cur:
            t, st = run['tasks'][cur], self.status(m.get('thread'))
            r = self.result(run, 'merge-' + cur + '.json', m.get('sent'))
            sha = str(r.get('commit') or '') if r and r['result'] == 'merged' else ''
            fine = self.landed(run, r)
            clash = bool(r) and r['result'] == 'clash' and not m.get('committing') and self.word_at(run, 'merge-' + cur + '.json') != t.get('clashed')
            if fine and st not in ACTIVE and credits_claude(run['folder'], sha):
                if m.get('credited') != sha:      # sent back once to be fixed; said on the row until it is
                    m['credited'] = sha
                    self.prompt(run, m.get('thread'), credit_prompt(run, sha, cur, results), '')
                    m['sent'] = now
                m['state'], m['why'] = 'stuck', 'Its commit credits Claude: sent back to be fixed.'
                return
            if fine and st not in ACTIVE:
                self.merged(run, cur, r, now)
                cur = None
            elif st in ACTIVE:
                m['state'] = 'asks' if st == 'waiting' and not self.waits(m.get('thread')) else 'merging'
                for k in ('why', 'back', 'dirty'):
                    m.pop(k, None)
            elif self.ready(run, cur, r, now):
                pass                              # in the folder, not committed: it waits there to be read
            elif clash and self.apart(run, cur, r, now):
                cur = None                        # it and a merged task want opposite things: it waits for the user, and the next one merges
            elif now - m.get('sent', 0) > ATTACK_GRACE:
                if st in FAILED and not (r and r['result'] == 'stuck'):
                    m['state'] = 'stopped'
                    self.stopped_words(m, m.get('thread'))
                else:
                    m['state'] = 'stuck'
                    m.pop('back', None)
                    moved = bool(m.get('from')) and git(run['folder'], 'rev-parse', run['base'])[1] != m['from']
                    m['why'] = (str(r.get('why') or '')[:300] if r and r['result'] == 'stuck' else
                                'It says merged, but its commit is not on ' + run['base'] + '.' if r and r['result'] == 'merged' else
                                'It says two tasks disagree, but your folder is not as it was before its merge.' if clash else
                                'The merge thread handed back without committing it.' if m.get('committing') else
                                'It says ready to read, but ' + ('it is committed already.' if moved else 'nothing of it is in your folder.') if r and r['result'] == 'ready' else
                                'The merge thread handed back without saying merged.')
                    if not m.get('committing') and self.just_cleaned(run, m, r, now):   # what waits to be committed is the merge itself
                        self.merge_again(run, now)
        if not cur and run['line'] and run.get('state') == 'running' and not self.looks.fixing(run):
            key = run['line'][0]
            t = run['tasks'][key]
            head, yours = git(run['folder'], 'rev-parse', run['base'])[1], sorted(uncommitted(run['folder']))    # what you left there is not the merge's
            got = self.prompt(run, m.get('thread'), merge_prompt(run, t, key, results), 'Attack merge: ' + run['project'])
            if got.get('ok'):
                run['line'].pop(0)
                m.update({'thread': got.get('thread') or m.get('thread'), 'current': key, 'sent': now, 'at': now, 'state': 'merging', 'from': head, 'yours': yours})
                m.pop('why', None)
                t['state'] = 'merging'
            else:
                m['state'], m['why'] = 'stopped', str(got.get('error') or 'T3 did not take the merge.')[:300]

    def ready(self, run, key, r, now):
        """A merge that waits to be read (his task "Attack System for building real apps"; Reading an Attack's Code, Round 1,
        A1: "In the folder, before the commit"): Claude says ready, and git shows its work in the building's folder with
        nothing committed. It says how much the task changed, and Claude's notes for reading it. Not once its commit is
        asked for: a word of ready after that is the last turn's."""
        m, t = run['merge'], run['tasks'][key]
        if not r or r['result'] != 'ready' or m.get('committing'):
            return False
        fs = folder_state(run['folder'])
        if fs.get('branch') != run['base'] or not uncommitted(run['folder']) - set(m.get('yours') or []) or (m.get('from') and fs.get('head') != m['from']):
            return False
        f = results_dir(self.folder, run['id']) / ('merge-' + key + '.json')
        try:
            stamp = int(f.stat().st_mtime * 1000)
        except OSError:
            stamp = 0
        if stamp and m.get('sent') and stamp + OLD_BY < m['sent']:
            return False                          # written before this merge was asked for: an earlier try's word
        had = m.get('ready') or {}
        if had.get('stamp') != stamp or not had:  # read once for each word of ready
            base = m.get('from') or run['base']
            m['ready'] = {'at': had.get('at') or now, 'stamp': stamp, 'version': plain(r.get('version'), 30), 'size': change_size(run['folder'], base, t['branch']),
                          **read_ready(r, load_json(results_dir(self.folder, run['id']) / ('task-' + key + '.json')), *changes_of(run['folder'], base, t['branch']))}
        if m.get('state') != 'ready':
            for k in ('why', 'back', 'dirty'):
                m.pop(k, None)
        m['state'] = 'ready'
        return True

    @staticmethod
    def landed(run, r):
        """Whether the commit a merge's word names is on the branch the attack merges into, and from this attack."""
        sha = str(r.get('commit') or '') if r and r['result'] == 'merged' else ''
        return bool(SHA.match(sha)) and git(run['folder'], 'merge-base', '--is-ancestor', sha, run['base'])[0] == 0 \
            and git(run['folder'], 'merge-base', '--is-ancestor', sha, run['head'])[0] != 0

    def merged(self, run, key, r, now):
        """The merge under way is in: its task merged, its copy and branch gone, the merge thread free for the next."""
        m, t = run['merge'], run['tasks'][key]
        t.update({'state': 'merged', 'mergedAt': now, 'commit': str(r.get('commit') or '')[:40], 'version': str(r.get('version') or '')[:30]})
        for k in ('ask', 'agreed', 'clashed'):
            t.pop(k, None)
        if run.get('home'):                       # its branch stays until the user keeps the work: one taken out goes on from it
            t['sum'] = git(run['folder'], 'log', '-1', '--format=%s', t['commit'])[1][:300]
            drop_copies(home_of(run)['folder'], [t['branch']], keep=True)
        else:
            drop_branch(run, t)
        drop_review(run, t, now)
        self.free(m)

    @staticmethod
    def free(m):
        for k in ('current', 'at', 'why', 'back', 'dirty', 'from', 'taking', 'credited', 'ready', 'committing', 'yours', 'held', 'leaderAt', 'leaderTry', 'toldSig', 'toldAt', 'toldN', 'toldReqs', 'mine'):
            m.pop(k, None)
        m['state'] = 'idle'

    # ---------- an attack left to its leader (his task "Tell an attack's leader I'm leaving, so it goes on without me") ----------
    @staticmethod
    def left(run):
        """Whether the user told this attack's leader they are leaving, and has not said they are back."""
        a = run.get('away') or {}
        return a.get('at', 0) > a.get('back', 0)

    def leader_things(self, run):
        """What waits in an attack that its leader may answer in the user's place, each as (its record, the task's key, what
        it is, its conversation, what tells it apart, Claude's word on it): a question Claude asks, a round not begun, what
        it stopped to ask in plain words, two tasks that disagree where Claude says how it would settle them, and a merge
        or the last step stuck on something to decide. Never an OK, which only T3's window gives; a mock, a round the user
        began, a brainstorm, code they read first, a merge stuck on files they changed, or one that stopped."""
        m, f, out = run.get('merge') or {}, run.get('finish') or {}, []
        asked = lambda tid: bool(tid) and self.status(tid) == 'waiting' and any(q.get('questions') for q in (self.rows.get(tid) or {}).get('asks') or [])
        if run.get('state') == 'reading' and run['pick'].get('state') == 'asks' and asked(m.get('thread')):
            out.append((run['pick'], PICK_KEY, 'ask', m['thread'], 'ask', None))
        for key in run['order']:
            t = run['tasks'][key]
            tid = (t.get('review') or {}).get('thread') if t.get('step') == 'review' else t.get('thread')
            if t['state'] == 'waiting' and asked(tid):
                out.append((t, key, 'ask', tid, 'ask', None))
            elif t['state'] == 'waiting' and not t.get('step') and self.status(tid) not in ACTIVE:
                r = self.result(run, 'task-' + key + '.json', t.get('went'))
                if r and r['result'] == 'waiting' and not MOCK_READY.match(str(r.get('why') or '')):
                    out.append((t, key, 'waiting', tid, 'waiting:' + str(r.get('why') or '')[:300], r))
            elif t['state'] == 'round' and round_stands(self.folder, t.get('round')) == 'none':
                out.append((t, key, 'round', tid, 'round:' + t['round'], self.result(run, 'task-' + key + '.json', t.get('went'))))
            elif t['state'] == 'clash' and t.get('settle'):
                out.append((t, key, 'clash', tid, 'clash:' + str(t.get('with')) + ':' + t['settle'], None))
        cur = m.get('current')
        if cur and run['tasks'][cur]['state'] == 'merging':
            if m.get('state') == 'asks' and asked(m.get('thread')):
                out.append((m, cur, 'ask', m['thread'], 'ask', None))
            elif m.get('state') == 'stuck' and not m.get('dirty') and not m.get('held') and not m.get('credited') and not m.get('committing'):
                r = self.result(run, 'merge-' + cur + '.json', m.get('sent'))
                if r and r['result'] == 'stuck' and not r.get('files'):
                    out.append((m, cur, 'merge', m.get('thread'), 'merge:' + cur + ':' + str(r.get('why') or '')[:300], r))
        if run.get('state') == 'finishing' and f.get('state') == 'asks' and asked(m.get('thread')):
            out.append((f, FINISH_KEY, 'ask', m['thread'], 'ask', None))
        elif run.get('state') == 'finishing' and f.get('state') == 'stuck':
            r = self.result(run, 'finish.json', f.get('sent'))
            if r and r['result'] == 'stuck':
                out.append((f, FINISH_KEY, 'finish', m.get('thread'), 'finish:' + str(r.get('why') or '')[:300], r))
        return out

    def step_away(self, run, now):
        """An attack whose leader was told "I'm leaving" goes on without the user: each thing that waits and that the
        leader may answer gets what Claude recommends, a minute after he left and a minute after it came, so a slip
        costs nothing. A question is answered as T3's window would; the rest is told in the conversation, in the
        watcher's own words. What Claude then says is the user's own ("yours": true in its result), and what comes back
        unchanged, waits for him. What was answered is kept, for the city to show, and holds the push. leaderAt says, on
        each record, when its leader answers it."""
        m, f = run.setdefault('merge', {}), run.setdefault('finish', {})
        things = self.leader_things(run) if self.left(run) and run.get('state') in ('running', 'finishing', 'reading') else []
        theirs = {id(x) for x, *_ in things}
        for x in [*run['tasks'].values(), m, f, run.get('pick') or {}]:
            if id(x) not in theirs:
                x.pop('leaderAt', None)
        a, results = run.get('away') or {}, results_dir(self.folder, run['id'])
        for x, key, kind, tid, sig, r in things:
            t = run['tasks'].get(key)
            title = t['title'] if t else ''
            more = ' ' + NO_PUSH if x is f and not f.get('holds') and not run.get('home') else ''      # answered for him in the last step: it ends before the push
            if kind == 'ask':
                reqs = [q for q in self.rows[tid]['asks'] if q.get('questions') and q.get('request') not in (x.get('toldReqs') or [])]
                if not reqs or x.get('toldN', 0) >= LEAVE_MOST or (more and not all(y.get('custom') for q in reqs for y in q['questions'])):
                    x.pop('leaderAt', None)
                    continue
            elif x.get('mine') == sig or (r and r.get('yours') is True) or x.get('toldSig') == sig or x.get('toldN', 0) >= LEAVE_MOST:
                if x.get('mine') != sig and (x.get('toldSig') == sig or (r and r.get('yours') is True)):
                    a['said'] = [e for e in a.get('said') or [] if not (e.get('key') == key and e.get('at') == x.get('toldAt'))]      # it was not answered after all
                x['mine'] = sig                   # Claude says it is the user's own, or came back with the same: it waits for him
                x.pop('leaderAt', None)
                continue
            due = max(max(a['at'], x.get('stateAt') or now) + (0 if a.get('rushed') else LEAVE_WAIT), x.get('leaderTry', 0))      # a rushed one was meant to go on: no slip to wait for
            x['leaderAt'] = due
            if now < due:
                continue
            said, ok, why = [], False, ''
            if kind == 'ask':
                answers = [leave_answers(q, more) for q in reqs]

                def go(mcp):
                    for q, (ans, _) in zip(reqs, answers):
                        mcp.tool('t3_pending_request', {'action': 'respond', 'threadId': tid, 'requestId': q['request'], 'answers': ans})
                try:
                    full_access(self.rt['origin'], go, LEAVE_LABEL)
                    ok, said = True, [e for _, es in answers for e in es]
                    x['toldReqs'] = ((x.get('toldReqs') or []) + [q['request'] for q in reqs])[-20:]
                except Exception as e:
                    why = str(e)
            elif kind == 'clash':
                was, way = t.get('with'), t['settle']
                self.carry_on(run, key, now)      # back in line, for its merge to settle the way Claude said it would
                ok, said = t['state'] == 'done', [{'q': 'It clashes with \u201c' + str(was or 'what is merged') + '\u201d.', 'a': str(way)[:200]}]
            else:
                name = 'finish.json' if kind == 'finish' else ('merge-' if kind == 'merge' else 'task-') + key + '.json'
                text = leave_prompt(LEAVE_SAYS[kind] + more, results / name)
                if kind == 'round' and a.get('rushed'):      # it stopped for its round after all: the file gets its answers here
                    got = answer_file(self.folder / ROUNDS / t['round'])
                    if got.get('picks') is not None:
                        say_answered(self.folder, run['id'], key, t['round'], got['picks'])
                    text = rushed_round(run, key, got.get('left') or [])
                got = self.prompt(run, tid, text, '')
                ok, why = bool(got.get('ok')), str(got.get('error') or '')
                if ok and kind in ('merge', 'finish'):
                    x.update({'sent': now, 'state': 'merging' if kind == 'merge' else 'working'})
                elif ok:
                    x.update({'state': 'working', 'asked': now, 'went': now})
                if ok:
                    for k in ('why', 'back'):
                        x.pop(k, None)
                q = str((r or {}).get('why') or '')[:300]
                said = [{'kind': 'round', 'round': t['round']} if kind == 'round' else {'q': re.sub(r'\s+', ' ', q).strip()}]
            if not ok:
                watch_log('Its leader could not answer for ' + (title or 'the last step') + ': ' + (why or 'T3 did not take it.'))
                x['leaderAt'] = x['leaderTry'] = now + LEAVE_WAIT        # once more in a minute
                continue
            for k in ('leaderAt', 'leaderTry', 'mine'):
                x.pop(k, None)
            x.update({'toldSig': sig, 'toldAt': now, 'toldN': x.get('toldN', 0) + 1})
            a.setdefault('said', []).extend({'at': now, 'key': key, **({'title': title} if title else {}), **e} for e in said)
            if x is f:
                f['holds'] = True                 # told so: it ends before the push

    def push_it(self, run, now):
        """Push it: the push that waited for the user, asked of the merge thread. What was answered for them is theirs now."""
        m, f = run.setdefault('merge', {}), run.setdefault('finish', {})
        got = self.prompt(run, m.get('thread'), push_prompt(run, results_dir(self.folder, run['id'])), 'Attack merge: ' + run['project'])
        if got.get('ok'):
            run.setdefault('away', {})['ok'] = now
            m['thread'] = got.get('thread') or m.get('thread')
            f.update({'sent': now, 'state': 'working', 'pushing': now})
            for k in ('why', 'back'):
                f.pop(k, None)
        else:
            f['why'] = str(got.get('error') or 'T3 did not take it.')[:300]

    # ---------- letting go of a task, and stopping the attack (1.0.21) ----------
    def let_go(self, run, key, now):
        """The city asked to take one task out of the attack: out of the line at once, let go of once Claude has stopped
        there and a merge of it is out of the building's folder. A merge at work goes in on its own: it is left."""
        t, m = run['tasks'].get(key), run.setdefault('merge', {})
        if not t or run.get('state') != 'running' or t['state'] in ENDED + ('letting',) or (m.get('current') == key and m.get('state') == 'merging'):
            return
        run['line'] = [k for k in run['line'] if k != key]
        if run.get('queue'):                      # one not started yet never does (1.0.23)
            run['queue'] = [q for q in run['queue'] if q['key'] != key]
        t.update({'state': 'letting', 'letAt': now})
        for k in ('why', 'back', 'asked', 'with', 'settle', 'agreed', 'clashed', 'step'):
            t.pop(k, None)
        if m.get('current') == key:
            m['state'] = 'taking'
            m.pop('why', None)

    def stop(self, run, now):
        """The city asked to stop the whole attack: nothing more is merged, finished or pushed."""
        if run.get('home') and self.stop_one(run, now):
            return
        if run.get('state') in ('running', 'finishing'):
            run.update({'stop': {'at': now, 'was': run['state']}, 'state': 'stopping', 'line': []})
            for k in ('queue', 'then'):           # nothing more starts, now or by itself later (1.0.23)
                run.pop(k, None)

    def halt(self, run, tids, now):
        """Stops Claude's turn in each of these threads, as Stop does in T3's own window: what it runs in the background
        ends too. One full-access sign-in for the batch, asked again in a while for one still at it. Returns why T3 would
        not, '' once asked, or None with nothing to ask."""
        asked = run.setdefault('halts', {})
        due = [x for x in dict.fromkeys(tids) if x and now - asked.get(x, 0) >= ORGANIZE_RETRY * 1000]
        if not due:
            return None
        refused = {}

        def go(mcp):
            for tid in due:
                try:
                    mcp.tool('t3_thread_interrupt', {'threadId': tid, 'stop': True, 'reason': 'The user let go of it in Nullovation City.'})
                except Exception as e:
                    refused[tid] = str(e)
        for tid in due:
            asked[tid] = now
        try:
            full_access(self.rt['origin'], go)
        except Exception as e:
            refused = {tid: str(e) for tid in due}
        for tid, why in refused.items():
            watch_log('T3 did not stop ' + tid + ': ' + why)
        return next(iter(refused.values()), '')

    def at_it(self, tid):
        return bool(tid) and self.status(tid) in ACTIVE

    @staticmethod
    def talks(t):
        """A task's conversations: its own, and its review's."""
        return [t.get('thread'), (t.get('review') or {}).get('thread')]

    def take_back(self, run, now):
        """What a merge, or the last step, left in the building's folder, taken back out of it, so the folder is as it was
        and the next merge can run: nothing to do when git shows the folder clean, but for files of yours that were there
        before it, and the branch where the merge found it, else Claude does it in the merge thread, which knows its own
        changes from yours. So does one the usage limit stopped that T3 goes on with by itself: told so, or it would merge on
        once the usage is back. True once done, or once the merge turns out to be in; until then the merge says how it
        stands: taking, asks, stuck or stopped."""
        m, results = run.setdefault('merge', {}), results_dir(self.folder, run['id'])
        key, tid = m.get('current'), m.get('thread')
        t, name = run['tasks'].get(key) if key else None, 'back-' + (key or FINISH_KEY) + '.json'
        busy, sent = self.at_it(tid), m.get('taking')
        if not sent:
            if busy:
                m['state'] = 'taking'
                return False                      # it stops there first
            r = self.result(run, 'merge-' + key + '.json') if t else None
            if self.landed(run, r) and not credits_claude(run['folder'], str(r['commit'])):
                self.merged(run, key, r, now)     # it was in as he asked: its word was not read yet
                return True
            fs = folder_state(run['folder'])
            still = not t or (m.get('from') and git(run['folder'], 'rev-parse', run['base'])[1] == m['from'])
            resumes = self.status(tid) == 'failed' and resumes_limited()
            yours = set((m if t else run.get('finish') or {}).get('yours') or [])      # there before it began: not the merge's to take back
            clean = fs.get('dirty') == 0 or not uncommitted(run['folder']) - yours
            if not tid or (clean and fs.get('branch') == run['base'] and still and not resumes):
                self.free(m)
                return True
            got = self.prompt(run, tid, back_prompt(run, t, key or FINISH_KEY, results), '')
            if got.get('ok'):
                m.update({'taking': now, 'state': 'taking'})
                for k in ('why', 'back', 'dirty'):
                    m.pop(k, None)
            else:
                m['state'], m['why'] = 'stopped', str(got.get('error') or 'T3 did not take it.')[:300]
            return False
        if busy:
            m['state'] = 'asks' if self.status(tid) == 'waiting' and not self.waits(tid) else 'taking'
            for k in ('why', 'back'):
                m.pop(k, None)
            return False
        r = self.result(run, name, sent)
        if r and r['result'] == 'back':
            self.free(m)
            return True
        if t and self.landed(run, r) and not credits_claude(run['folder'], str(r['commit'])):   # its commit was on the branch already
            self.merged(run, key, r, now)
            return True
        if now - sent > ATTACK_GRACE:
            if self.status(tid) in FAILED and not (r and r['result'] == 'stuck'):
                m['state'] = 'stopped'
                self.stopped_words(m, tid)
            else:
                m['state'] = 'stuck'
                m.pop('back', None)
                m['why'] = str(r.get('why') or '')[:300] if r and r['result'] == 'stuck' else 'The merge thread handed back without saying your folder is as it was.'
        return False

    def let(self, run, key):
        """A task out of the attack: its branch and its copy stay as they are, and what waits there is counted."""
        t = run['tasks'][key]
        for k in ('with', 'settle', 'agreed', 'clashed', 'step', 'ask'):
            t.pop(k, None)
        t.update({'state': 'let', 'work': (branch_work(run['folder'], t['branch'], run['base']) or {}).get('work', 0)})
        drop_review(run, t, int(time.time() * 1000))

    def step_ticked(self, run, now):
        """A task that waits on the user, ticked off in the city meanwhile, with nothing on its branch: let go of by itself,
        as if they pressed Let go (his task "Let go of an attack's task by itself when I tick it off"). One with commits or
        files not committed, or where git cannot say, waits for their word, so no work is left behind unseen."""
        waits = [t for t in run['tasks'].values() if t['state'] in HANDED]
        says = CitySays(self.folder, run['project']) if waits and run.get('state') == 'running' else None
        for key, t in run['tasks'].items():
            if not says or t['state'] not in HANDED or not says.gone({'id': t.get('id'), 'title': t['title']}):
                t.pop('tickedAt', None)
            elif now - t.setdefault('tickedAt', now) >= TICK_WAIT:
                had = branch_work(run['folder'], t['branch'], run['base'])
                if had and had['sure'] and not had['work']:
                    t.pop('tickedAt')
                    self.let_go(run, key, now)
                else:
                    t['tickedAt'] = now           # looked at again in a while: the work may be gone by then

    def step_let(self, run, now):
        """Each task being let go of, once Claude has stopped in its thread and its merge, if any, is taken back."""
        m, keys = run.setdefault('merge', {}), [k for k in run['order'] if run['tasks'][k]['state'] == 'letting']
        if not keys:
            return
        cur = m.get('current') if m.get('current') in keys else None
        tids = [x for k in keys for x in self.talks(run['tasks'][k])] + ([m.get('thread')] if cur and not m.get('taking') else [])
        self.halt(run, [x for x in tids if self.at_it(x)], now)
        for key in keys:
            t = run['tasks'][key]
            if key == cur and not self.take_back(run, now):
                continue
            if t['state'] == 'merged' or (any(self.at_it(x) for x in self.talks(t)) and now - t.get('letAt', now) <= STOP_WAIT):
                continue
            self.let(run, key)

    def step_stop(self, run, now):
        """The attack stopping: Claude stops everywhere, what it had begun in the building's folder is taken back, and the
        attack ends with what is merged on this PC, not pushed, and every other branch kept. A folder that could not be put
        back does not hold it up: how many changes are left there is said."""
        m, f, s = run.setdefault('merge', {}), run.setdefault('finish', {}), run['stop']
        left = lambda: [k for k in run['order'] if run['tasks'][k]['state'] not in ENDED]
        mine = m.get('current') or f.get('sent')  # the merge thread was at something in the folder
        for v in self.looks.of(run):              # nothing waits for its reviews any more
            self.looks.end(self, v, now, 'let')
        tids = [x for k in left() for x in self.talks(run['tasks'][k])] + ([m.get('thread')] if mine and not m.get('taking') else [])
        why = self.halt(run, [x for x in tids if self.at_it(x)], now)
        if why:
            s['why'] = 'T3 did not stop Claude: ' + why[:200]
        elif why == '':
            s.pop('why', None)
        if any(self.at_it(x) for k in left() for x in self.talks(run['tasks'][k])) and now - s['at'] <= STOP_WAIT:
            return
        if mine and not self.take_back(run, now) and m.get('state') not in ('stuck', 'stopped'):
            return
        dirty = len(uncommitted(run['folder']) - set((m if m.get('current') else f).get('yours') or [])) if mine and m.get('state') in ('stuck', 'stopped') else 0
        for key in left():
            run['tasks'][key]['letAt'] = s['at']
            self.let(run, key)
        up = git(run['folder'], 'rev-parse', '--abbrev-ref', run['base'] + '@{upstream}')
        pushed = s.get('was') == 'finishing' and up[0] == 0 and git(run['folder'], 'rev-parse', run['base'])[1] == git(run['folder'], 'rev-parse', up[1])[1]
        run.update({'state': 'finished', 'ended': now, 'pushed': pushed, 'stopped': True, 'finish': {k: f[k] for k in ('track',) if f.get(k)}, **({'dirty': dirty} if dirty else {}), **last_of(run, pushed)})
        if run.get('home'):                       # nothing was on its branch yet
            self.drop_one(run, [], now)

    def just_cleaned(self, run, m, r, now):
        """A stuck merge goes on by itself once what held it is out of the way (his task "Move a running attack along from
        inside the city"): the uncommitted files Claude named, else those its branch changes too, are kept as held and
        counted as dirty, and one that had some and has none now was just cleaned. Any other uncommitted file holds nothing
        (his task "Let an attack's merge work around uncommitted files it does not touch"). Only on the branch the attack
        merges into."""
        if now - self.cleaned.get(run['id'], 0) < CLEAN_EVERY:
            return False
        self.cleaned[run['id']] = now
        fs = folder_state(run['folder'])
        if fs.get('branch') != run['base'] or not isinstance(fs.get('dirty'), int):
            return False
        named = r.get('files') if r and r['result'] == 'stuck' and isinstance(r.get('files'), list) else []
        named = {os.path.normpath(x).replace('\\', '/') for x in named if isinstance(x, str) and x.strip()}
        had = m.get('held')
        m['held'] = sorted(uncommitted(run['folder']) & (named or branch_files(run['folder'], run['base'], run['tasks'][m['current']]['branch'])))
        if m['held']:
            m['dirty'] = len(m['held'])
            m['yours'] = [x for x in m.get('yours') or [] if x not in m['held']]     # settled, the merge changes it too
            return False
        for k in ('held', 'dirty'):
            m.pop(k, None)
        return bool(had)

    def merge_again(self, run, now):
        """The merge that got stuck or stopped, sent once more into its thread."""
        m, results = run['merge'], results_dir(self.folder, run['id'])
        key = m['current']
        t, r = run['tasks'][key], self.result(run, 'merge-' + key + '.json')
        sha = str(r.get('commit') or '') if r else ''
        text = credit_prompt(run, sha, key, results) if sha and m.get('credited') == sha and credits_claude(run['folder'], sha) else \
            commit_prompt(run, t, key, results) if m.get('committing') else merge_prompt(run, t, key, results, True)
        got = self.prompt(run, m.get('thread'), text, 'Attack merge: ' + run['project'])
        if got.get('ok'):
            m.update({'thread': got.get('thread') or m.get('thread'), 'sent': now, 'state': 'merging'})
            for k in ('why', 'back', 'dirty'):
                m.pop(k, None)
        else:
            m['why'] = str(got.get('error') or 'T3 did not take it.')[:300]

    def carry_on(self, run, key, now):
        """What the city asked to move along (t3/go-<id>.json), by where it stands now: the merge or the last step sent
        again, or a task that stopped told to carry on, each in its own conversation. One that moved since is left."""
        m, f, t = run.setdefault('merge', {}), run.setdefault('finish', {}), run['tasks'].get(key)
        results = results_dir(self.folder, run['id'])
        act = (run.get('one') or {}).get('act') or {}
        if key == PICK_KEY and run.get('state') == 'reading' and run['pick'].get('state') in ('stuck', 'stopped'):
            self.read_on(run, now)
        elif key == FINISH_KEY and run.get('state') == 'back' and act.get('state') in ('stuck', 'stopped'):
            self.ask_one(run, act['do'], act.get('key'), now, True)
        elif key == FINISH_KEY and run.get('state') == 'finishing' and f.get('state') == 'held':
            self.push_it(run, now)                # the push that waited for him
        elif key == FINISH_KEY and run.get('state') == 'finishing' and f.get('state') in ('stuck', 'stopped'):
            got = self.prompt(run, m.get('thread'), push_prompt(run, results) if f.get('pushing') else tested_prompt(run, results, True) if run.get('home') else finish_prompt(run, results, True, bool(f.get('holds')), bool(f.get('waits'))),
                              'Attack merge: ' + run['project'])
            if got.get('ok'):
                f.update({'sent': now, 'state': 'working'})
                for k in ('why', 'back'):
                    f.pop(k, None)
            else:
                f['why'] = str(got.get('error') or 'T3 did not take it.')[:300]
        elif t and t.get('state') == 'letting' and m.get('current') == key and m.get('state') in ('stuck', 'stopped'):
            for k in ('taking', 'why', 'back'):   # its merge is to be taken back: asked once more
                m.pop(k, None)
            m['state'] = 'taking'
        elif t and t.get('state') == 'merging' and m.get('current') == key and m.get('state') == 'ready':
            got = self.prompt(run, m.get('thread'), commit_prompt(run, t, key, results), '')      # read: now its commit
            if got.get('ok'):
                m.update({'sent': now, 'state': 'merging', 'committing': now})
                m.pop('why', None)
            else:
                m['why'] = str(got.get('error') or 'T3 did not take it.')[:300]
        elif t and m.get('current') == key and m.get('state') in ('stuck', 'stopped'):
            self.merge_again(run, now)
        elif t and t.get('step') and t.get('state') == 'stopped':      # its review, or the fix of what it found (1.0.24)
            (self.review_it if t['step'] == 'review' else self.fix_it)(run, key, now, True)
        elif t and t.get('state') == 'clash' and t.get('settle') and run.get('state') == 'running':
            t['agreed'] = True                    # Settle it that way: back in line, and its merge is told the user agrees
            self.place(run, key, now)
        elif t and t.get('state') == 'stopped' and t.get('thread'):
            got = self.prompt(run, t['thread'], carry_prompt(run, t, key, results), '')
            if got.get('ok'):
                t.update({'state': 'working', 'asked': now, 'went': now})
                for k in ('why', 'back'):
                    t.pop(k, None)
            else:
                t['why'] = str(got.get('error') or 'T3 did not take it.')[:300]

    def step_finish(self, run, now):
        m, f = run.setdefault('merge', {}), run.setdefault('finish', {})
        if m.get('current') or run['line'] or not all(run['tasks'][k]['state'] in ENDED for k in run['order']):
            return
        if not any(run['tasks'][k]['state'] == 'merged' for k in run['order']):
            if run.get('home'):                   # nothing came of it: its branch has nothing in it
                self.over_one(run, now, empty=True)
                return
            run['state'], run['ended'] = 'finished', now          # nothing started, or nothing to merge
            return
        if not f.get('sent'):
            if self.looks.fixing(run):            # the merge conversation fixes what a review found first
                return
            yours, hold = sorted(uncommitted(run['folder'])), answered_for(run) > 0       # answered for him while he was away: the push is his
            results, whole = results_dir(self.folder, run['id']), bool(run.get('review') and run.get('whole'))      # everything together, looked at while the tests run
            waits = whole or bool(self.looks.of(run))
            got = self.prompt(run, m.get('thread'), tested_prompt(run, results) if run.get('home') else finish_prompt(run, results, hold=hold, waits=waits), 'Attack merge: ' + run['project'])
            if got.get('ok'):
                m['thread'] = got.get('thread') or m.get('thread')
                f.update({'sent': now, 'at': now, 'state': 'working', 'yours': yours, **({'holds': True} if hold else {}), **({'waits': True} if waits else {})})
                f.pop('why', None)
                run['state'] = 'finishing'
                if whole:
                    self.looks.whole(self, run, now)
            else:
                f['state'], f['why'] = 'stopped', str(got.get('error') or 'T3 did not take it.')[:300]
            return
        st, r = self.status(m.get('thread')), self.result(run, 'finish.json', f.get('sent'))
        if f.get('waits') and not f.get('pushing'):       # the push waits for the full tests and for the review of it all
            if st not in ACTIVE and r and r['result'] == 'tested':
                f['tested'] = True
            left = self.looks.of(run)
            if f.get('tested') and left:
                f['state'] = 'fixing' if any(v.get('step') == 'fix' for v in left) else 'review'
                for k in ('why', 'back'):
                    f.pop(k, None)
                return
        if run.get('home') and st not in ACTIVE and r and r['result'] in ('tested', 'committed', 'pushed'):
            n = folder_state(run['folder']).get('dirty')
            if n:
                f['state'], f['why'] = 'stuck', 'It says tested, but ' + ('1 file in its copy is' if n == 1 else str(n) + ' files in its copy are') + ' not committed.'
                return
            f['state'] = 'tested'                 # it comes back: from here on it is the user's to try, keep or throw away
            f.pop('why', None)
            run.update({'state': 'back', 'backAt': now})
        elif st not in ACTIVE and r and r['result'] == 'tested' and not f.get('pushing'):
            if not answered_for(run):             # nothing was answered for him after all
                self.push_it(run, now)
            elif run.get('then'):                 # the waves that start by themselves still start, from what is merged on this PC
                run.update({'state': 'finished', 'ended': now, 'pushed': False})
                f['state'] = 'tested'
            else:
                f['state'] = 'held'               # merged and tested: the push waits for his Push it
                f.pop('why', None)
        elif st not in ACTIVE and r and r['result'] in ('pushed', 'committed'):
            code, up, _ = git(run['folder'], 'rev-parse', '--abbrev-ref', run['base'] + '@{upstream}')
            if r['result'] == 'pushed' and code == 0 and up:
                here, there = git(run['folder'], 'rev-parse', run['base'])[1], git(run['folder'], 'rev-parse', up)[1]
                if here != there:
                    f['state'], f['why'] = 'stuck', 'It says pushed, but ' + run['base'] + ' is not on ' + up + '.'
                    return
            run.update({'state': 'finished', 'ended': now, 'pushed': r['result'] == 'pushed', **last_of(run, r['result'] == 'pushed')})
            f['state'] = r['result']
            f.pop('why', None)
        elif st in ACTIVE:
            f['state'] = 'asks' if st == 'waiting' and not self.waits(m.get('thread')) else 'working'
            for k in ('why', 'back'):
                f.pop(k, None)
        elif now - f.get('sent', 0) > ATTACK_GRACE:
            if st in FAILED and not (r and r['result'] == 'stuck'):
                f['state'] = 'stopped'
                self.stopped_words(f, m.get('thread'))
            else:
                f['state'] = 'stuck'
                f.pop('back', None)
                f['why'] = str(r.get('why') or '')[:300] if r and r['result'] == 'stuck' else 'The merge thread handed back without saying pushed.'

    # ---------- the one-click attack (his task "The one-click-attack"; The One-Click Attack, Rounds 1 and 2) ----------
    # Its leader's conversation runs in a copy of the folder of its own, on the attack's own branch: it reads the open tasks
    # there and says which it takes (step_pick), then merges each one into that branch as any merge thread does. The last step
    # is the full tests and no push: the branch comes back (state back), and the user tries it in their own folder, takes a
    # task out, keeps it or throws it away. A rushed one is left to its leader from the start, and comes back without what
    # only the user can say (step_rushed).

    def step_home(self, run):
        """Where T3 made the attack's own copy, once it is there: everything of the attack happens in it."""
        if same_path(run['folder'], run['home']['folder']):
            path = copy_of(run['home']['folder'], run['base'])
            if path:
                run['folder'] = os.path.normpath(path)

    def picked(self, run, r):
        """What the leader took, out of the tasks the click brought and no more than it may: (the tasks, the merges' agent).
        Each goes on the model the leader picked when it is one the user allows, and on one the user picked himself first."""
        one, pool = run['one'], list(run['pool'])

        def find(x):
            """The task of the pool an entry names: by its id, else by its title (an id written where the title goes too)."""
            x = x if isinstance(x, dict) else {'task': x}
            for v in (x.get('taskId'), x.get('task')):
                t = next((t for t in pool if isinstance(v, str) and v.strip() and t.get('id') == v.strip()), None)
                if t:
                    return t
            return next((t for t in pool if plain(t['title'], 200).lower() == plain(x.get('task'), 200).lower()), None)

        def agent(x):
            m = next((m for m in one['models'] if m['model'] == x.get('model')), None) if isinstance(x, dict) else None
            return {'provider': m['provider'], 'model': m['model'], 'effort': x['effort'] if x.get('effort') in m['efforts'] else 'high' if 'high' in m['efforts'] else ''} if m else None
        took = []
        for x in r['tasks'] if isinstance(r.get('tasks'), list) else []:
            t = find(x)
            if t:
                pool.remove(t)
            if t and len(took) < one['most']:
                own = t.get('agent') or agent(x)
                took.append({**t, **({'agent': own} if own else {})})
        return took, agent(r.get('merge'))

    def step_pick(self, run, now):
        """The leader reading: once its turn is over, what it says it takes starts, a task a look."""
        p, tid = run['pick'], run['merge'].get('thread')
        st = self.status(tid)
        if not st:
            return                                # T3 has not listed it yet
        if st in ACTIVE:
            p['state'] = 'asks' if st == 'waiting' and not self.waits(tid) else 'reading'
            for k in ('why', 'back'):
                p.pop(k, None)
            return
        r = load_json(results_dir(self.folder, run['id']) / PICK_FILE) or {}
        took, merges = self.picked(run, r) if r.get('result') == 'picked' else ([], None)
        if took:
            for t in took:
                run['order'].append(t['key'])
                run['tasks'][t['key']] = {'title': t['title'], 'branch': t['branch'], 'kind': t['kind'], 'thread': '', 'state': 'starting', 'since': now, **({'id': t['id']} if t.get('id') else {}),
                                          **({'agent': t['agent']} if t.get('agent') else {})}
            if merges and not run.get('mergeAgent') and not configure_thread(tid, merges):
                run['mergeAgent'] = merges
                run['merge']['on'] = runs_on(merges)
            run.pop('pool', None)
            run.update({'queue': took, 'state': 'running', 'pick': {'doneAt': now}})
        elif r.get('result') in ('none', 'picked'):
            self.over_one(run, now, none=plain(r.get('why'), 300) or 'Nothing here can be finished without you.')
        elif now - p.get('sent', 0) <= ATTACK_GRACE:
            return
        elif st in FAILED:
            p['state'] = 'stopped'
            self.stopped_words(p, tid)
        elif not p.get('again'):                  # its turn ended with no word: asked once more
            p['again'] = True
            self.read_on(run, now)
        else:
            p.update({'state': 'stuck', 'why': 'It ended without saying which tasks it takes.'})

    def read_on(self, run, now):
        """The leader's reading, carried on from where it stopped."""
        p, f = run['pick'], results_dir(self.folder, run['id']) / PICK_FILE
        got = self.prompt(run, run['merge'].get('thread'), 'Carry on from where you stopped: your last turn ended before you said which tasks you take. Do it as your first message says under '
                          'What to do, write your result file, and end your turn.\n\n- Your result file: ' + str(f), '')
        if got.get('ok'):
            p.update({'sent': now, 'state': 'reading'})
            for k in ('why', 'back'):
                p.pop(k, None)
        else:
            p.update({'state': 'stopped', 'why': str(got.get('error') or 'T3 did not take it.')[:300]})

    def step_rushed(self, run, now):
        """What a rushed attack does by itself while nobody is there. The rounds Claude answered are noted for the user. What
        stopped is told to carry on: one the usage limit stopped once the usage is back, any other a few times. And once
        nothing is left but what only the user can say, it comes back without that."""
        a, m, f = run.setdefault('away', {}), run.setdefault('merge', {}), run.setdefault('finish', {})
        for key in run['order']:
            for x in said_answered(self.folder, run['id'], key):
                if not any(e.get('round') == x['file'] for e in a.get('said') or []):
                    a.setdefault('said', []).append({'at': x['at'], 'key': key, 'title': run['tasks'][key]['title'], 'kind': 'round', 'round': x['file']})
        if not self.left(run):
            return
        cur, rows = m.get('current'), [(t, k) for k, t in run['tasks'].items() if t['state'] in ('stopped', 'idle')]
        rows += [(run['pick'], PICK_KEY)] if run['state'] == 'reading' else [(f, FINISH_KEY)] if run['state'] == 'finishing' else []
        rows += [(m, cur)] if cur and run['tasks'][cur]['state'] == 'merging' else []
        for x, key in rows:
            if x.get('state') not in ('stopped', 'idle', 'stuck') or x.get('leaderAt') or x.get('mine'):
                continue
            since = x.get('stateAt') or now
            if 'back' in x:                       # out of usage: once it is back, unless T3 goes on with it by itself
                due = (x['back'] or since + 1800000) + (600000 if resumes_limited() else RUSH_REST)
            elif x.get('rushN', 0) >= RUSH_MOST:
                continue
            else:
                due = since + RUSH_REST
            if now < max(due, x.get('rushAt', 0) + RUSH_REST):
                continue
            x['rushAt'] = now
            if 'back' not in x:
                x['rushN'] = x.get('rushN', 0) + 1
            if x.get('state') == 'idle':
                x['state'] = 'stopped'            # handed back with no word: to its leader that is the same
            self.carry_on(run, key, now)
        if run['state'] != 'running' or run.get('queue'):
            return
        if cur and m.get('state') in ('stuck', 'stopped', 'asks') and 'back' not in m and now - (m.get('stateAt') or now) >= RUSH_REST \
                and (m.get('mine') or m.get('toldN', 0) >= LEAVE_MOST or m.get('rushN', 0) >= RUSH_MOST):
            m.pop('rushN', None)
            self.let_go(run, cur, now)            # this one merge holds up the rest: it is taken back, and its branch keeps the work
            return
        left = [k for k in run['order'] if run['tasks'][k]['state'] not in ENDED]
        if left and not run['line'] and not cur and all(self.theirs(run['tasks'][k], now) for k in left):
            for k in left:
                t = run['tasks'][k]
                why, was = str(t.get('why') or '')[:300], t['state']
                self.let(run, k)
                t.update({'letAt': now, 'stays': 'mock' if MOCK_READY.match(why) else was, **({'why': why} if why else {})})

    def theirs(self, t, now):
        """Whether a task of a rushed attack waits for something only the user can say, and has for a moment."""
        if t['state'] not in HANDED or now - (t.get('stateAt') or now) < RUSH_REST or t.get('leaderAt'):
            return False
        if t['state'] in ('stopped', 'idle'):
            return 'back' not in t and t.get('rushN', 0) >= RUSH_MOST
        if t['state'] == 'round':
            return round_stands(self.folder, t.get('round')) in ('', 'some') or t.get('toldN', 0) >= LEAVE_MOST
        return t['state'] != 'clash' or not t.get('settle') or bool(t.get('mine'))

    def stop_one(self, run, now):
        """Stop, on a one-click attack: what is on its branch is tested and comes back now, and the rest keep branches of
        their own. While its leader still reads, that ends and nothing is left of it. False with nothing on the branch yet:
        it then stops as any attack does."""
        m, tid = run.setdefault('merge', {}), (run.get('merge') or {}).get('thread')
        if run.get('state') == 'reading':
            self.halt(run, [tid] if self.at_it(tid) else [], now)
            self.over_one(run, now, cancelled=True)
            return True
        if run.get('state') == 'finishing':
            self.halt(run, [tid] if self.at_it(tid) else [], now)
            run['one']['untested'] = True
            run.update({'state': 'back', 'backAt': now, 'stopped': True})
            return True
        if run.get('state') != 'running' or not (m.get('current') or any(t['state'] == 'merged' for t in run['tasks'].values())):
            return False
        run['stopped'] = True
        for key in run['order']:
            self.let_go(run, key, now)
        return True

    def over_one(self, run, now, **said):
        """A one-click attack over with nothing on its branch: nothing to take, nothing finished, or cancelled."""
        run.pop('pool', None)
        run.update({'state': 'finished', 'ended': now, **said})
        self.drop_one(run, [], now)

    def drop_one(self, run, branches, now):
        """The attack's own copy and branch go, and these of its tasks. One a program still holds, as Claude's a moment after
        its turn, is tried again for a while."""
        run['drop'] = {'branches': [run['base']] + [b for b in branches if b], 'since': now}
        self.step_drop(run, now)

    def step_drop(self, run, now):
        d = run.get('drop')
        if not d or now - d.get('at', 0) < DROP_EVERY:
            return
        d['at'], home = now, run['home']['folder']
        if run['base'] in d['branches'] and not same_path(run['folder'], home) and os.path.isdir(run['folder']) and not copy_of(home, run['base']):
            remove_copy(home, run['folder'])      # it stands on no branch
        left = drop_copies(home, d['branches'])
        if left and now - d['since'] < DROP_FOR:
            d['branches'] = left
        else:
            run.pop('drop')

    def ask_one(self, run, do, key, now, again=False):
        """What the user asked of a branch that came back. While Claude works on it, only what comes next is taken."""
        one, m, act = run['one'], run['merge'], run['one'].get('act') or {}
        one['asked'] = one.get('asked', 0) + 1    # so the city knows its press was looked at, whatever came of it
        if run.get('state') != 'back' or act.get('state') in ('working', 'asks') or (do == 'out' and (run['tasks'].get(key) or {}).get('state') != 'merged'):
            return
        one.pop('why', None)
        if do == 'try':
            self.try_branch(run, now)
            return
        if not self.go_home(run) or do == 'home':
            return
        if do == 'throw':
            self.throw(run, now)
            return
        results = results_dir(self.folder, run['id'])
        name = 'keep.json' if do == 'keep' else 'out-' + key + '.json'
        try:
            (results / name).unlink()             # what an earlier try said
        except OSError:
            pass
        got = self.prompt(run, m.get('thread'), keep_prompt(run, results, again) if do == 'keep' else out_prompt(run, run['tasks'][key], key, results, again), '')
        one['act'] = {'do': do, **({'key': key} if do == 'out' else {}), 'sent': now, 'state': 'working'} if got.get('ok') else \
            {'do': do, **({'key': key} if do == 'out' else {}), 'sent': now, 'state': 'stopped', 'why': str(got.get('error') or 'T3 did not take it.')[:300]}

    def try_branch(self, run, now):
        """The user's own folder on the attack's branch (Round 1, C1: "In your folder"): the copy lets go of the branch first,
        since git has a branch in one place at a time. Only with nothing left uncommitted there, and the whole of it."""
        one, home = run['one'], run['home']
        fs = folder_state(home['folder'])
        if one.get('tryAt') or not fs.get('ok') or fs.get('dirty') or fs.get('branch') != home['base']:
            if not one.get('tryAt'):
                n = fs.get('dirty') or 0
                one['why'] = str(fs.get('why') or '') or ('Your folder has ' + ('1 file' if n == 1 else str(n) + ' files') + ' not committed. Commit them or put them back, then you can try it.' if n else
                                                          'Your folder is on ' + str(fs.get('branch')) + ', not on ' + home['base'] + '.')
            return
        git(run['folder'], 'switch', '--detach')
        why = switch_whole(home['folder'], run['base'], home['base'], ('the branch', home['base']))
        if why:
            one['why'] = why
        if folder_state(home['folder']).get('branch') == run['base']:
            one['tryAt'] = now
        else:
            git(run['folder'], 'switch', run['base'])

    def go_home(self, run):
        """The user's folder back on the branch it was on, and the copy on the attack's. False, saying why, while files there
        are not committed: they would come along."""
        one, home, why = run['one'], run['home'], ''
        if not one.get('tryAt'):
            return True
        fs = folder_state(home['folder'])
        if fs.get('branch') == run['base']:
            n = fs.get('dirty') or 0
            why = (('1 file' if n == 1 else str(n) + ' files') + ' in your folder changed while you tried it. Commit ' + ('it or put it' if n == 1 else 'them or put them') + ' back first.') if n \
                else switch_whole(home['folder'], home['base'], run['base'], (home['base'], 'the branch'))
            if why:
                one['why'] = why
                if folder_state(home['folder']).get('branch') == run['base']:
                    return False
        git(run['folder'], 'switch', run['base'])
        one.pop('tryAt', None)
        return not why

    def throw(self, run, now):
        """Throw it away: the attack's branch and those of the tasks on it go, and the rounds Claude answered for them are open
        again (Round 1, D2). A task that is not on it keeps its branch, with its own work alone."""
        on = [t for t in run['tasks'].values() if t['state'] == 'merged']
        for t in run['tasks'].values():
            if t['state'] == 'let' and t.get('own') and any(x.get('commit') and holds(run['folder'], t['branch'], x['commit']) for x in on):
                path = copy_of(run['home']['folder'], t['branch'])
                if not path:
                    git(run['home']['folder'], 'branch', '-f', t['branch'], t['own'])
                elif not uncommitted(path):
                    git(path, 'reset', '--hard', t['own'])
        cleared = [x['file'] for k, t in run['tasks'].items() if t['state'] == 'merged' for x in said_answered(self.folder, run['id'], k) if clear_file(self.folder / ROUNDS / x['file'], x['picks'])]
        for t in on:
            if t.get('thread'):
                settle_later(t['thread'], now)    # its copy is gone: the task gets a conversation of its own again
        run.update({'state': 'finished', 'ended': now, 'thrown': True, **({'cleared': cleared} if cleared else {})})
        self.drop_one(run, [t['branch'] for t in on], now)

    def step_back(self, run, now):
        """A branch that came back, while the user has it: their folder found off it again when they switched it themselves,
        and what they asked Claude of it followed until it is done, each word checked against git."""
        one, tid = run['one'], run['merge'].get('thread')
        if one.get('tryAt') and now - self.homed.get(run['id'], 0) > CLEAN_EVERY:
            self.homed[run['id']] = now
            if folder_state(run['home']['folder']).get('branch') not in (run['base'], None):
                self.go_home(run)
        act = one.get('act')
        if not act:
            return
        st = self.status(tid)
        if st in ACTIVE:
            act['state'] = 'asks' if st == 'waiting' and not self.waits(tid) else 'working'
            for k in ('why', 'back'):
                act.pop(k, None)
            return
        r = self.result(run, ('keep' if act['do'] == 'keep' else 'out-' + act['key']) + '.json', act.get('sent'))
        said, why = r['result'] if r else '', ''
        if act['do'] == 'out' and said == 'out':
            why = self.taken_out(run, act['key'], now)
        elif act['do'] == 'keep' and said in ('pushed', 'committed'):
            why = self.kept(run, said == 'pushed', now)
        elif now - act.get('sent', 0) <= ATTACK_GRACE:
            return
        elif st in FAILED and said != 'stuck':
            act['state'] = 'stopped'
            self.stopped_words(act, tid)
            return
        else:
            why = str(r.get('why') or '')[:300] if said == 'stuck' else 'Claude handed back without saying it is done.'
        if why:
            act.update({'state': 'stuck', 'why': why})
            act.pop('back', None)
        else:
            one.pop('act', None)

    def taken_out(self, run, key, now):
        """One task off the branch, checked: its commit is gone, the others' are there still, under the names dropping it gave
        them. Returns what is wrong, or ''."""
        t, folder, base = run['tasks'][key], run['folder'], run['base']
        if t.get('commit') and holds(folder, base, t['commit']):
            return 'It says the task is out, but its commit is still on the branch.'
        if folder_state(folder).get('dirty'):
            return 'It says the task is out, but files in its copy are not committed.'
        code, out, _ = git(folder, 'log', '--format=%H%x09%s', run['home']['base'] + '..' + base)
        by = {}
        for line in out.splitlines() if code == 0 else []:
            sha, _, summary = line.partition('\t')
            by.setdefault(summary, sha)
        for x in run['tasks'].values():
            if x is t or x['state'] != 'merged' or not x.get('commit') or holds(folder, base, x['commit']):
                continue
            if x.get('sum') not in by:
                return 'It took more than that task off: \u201c' + x['title'][:80] + '\u201d is not on the branch any more.'
            x['commit'] = by[x['sum']]
        t.update({'state': 'let', 'letAt': now, 'out': True, 'work': (branch_work(run['home']['folder'], t['branch'], run['home']['base']) or {}).get('work', 0)})
        run['one'].pop('untested', None)
        return ''

    def kept(self, run, pushed, now):
        """The branch in the building's own, and pushed when it says so, checked. Returns what is wrong, or ''."""
        home, folder = run['home'], run['home']['folder']
        tip = git(folder, 'rev-parse', '--verify', '-q', 'refs/heads/' + run['base'])[1]
        if not tip or not holds(folder, home['base'], tip):
            return 'It says kept, but ' + home['base'] + ' does not have the branch\'s work.'
        code, up, _ = git(folder, 'rev-parse', '--abbrev-ref', home['base'] + '@{upstream}')
        if pushed and code == 0 and up and git(folder, 'rev-parse', home['base'])[1] != git(folder, 'rev-parse', up)[1]:
            return 'It says pushed, but ' + home['base'] + ' is not on ' + up + '.'
        run.update({'state': 'finished', 'ended': now, 'kept': True, 'pushed': pushed, **last_of(run, pushed)})
        self.drop_one(run, [t['branch'] for t in run['tasks'].values() if t['state'] == 'merged'], now)
        return ''

    @staticmethod
    def one_view(run):
        """A one-click attack's own state, for the city."""
        one, view = run.get('one'), lambda d, keys: {k: d[k] for k in keys if d.get(k) not in (None, '', {}, [])}
        if not one:
            return {}
        home = home_of(run)
        return {'folder': home['folder'], 'base': home['base'], **view(run, ('none', 'empty', 'kept', 'thrown', 'cancelled', 'cleared')),
                'one': {**view(one, ('kind', 'branch', 'tryAt', 'why', 'untested', 'asked')), **view(run, ('backAt',)), **({'act': view(one['act'], ('do', 'key', 'state', 'stateAt', 'why', 'back'))} if one.get('act') else {}),
                        **({'pick': view(run['pick'], ('state', 'stateAt', 'at', 'why', 'back', 'leaderAt'))} if run.get('state') == 'reading' else {})}}

    @staticmethod
    def times(run, now):
        """Since when each task, the merge and the last step stand as they do (stateAt), for the city's tiles (Attack UX:
        Methodical, Round 1, 5: "every tile says how long"). Work is one stretch, its own commands in the background and all,
        and those say since when they run besides (runsAt). One a watcher from before left standing takes the time that one
        kept."""
        def mark(x, stand, known):
            if x.get('stand') != stand:
                x['stateAt'], x['stand'] = now if x.get('stand') else known or now, stand
        for t in run['tasks'].values():
            state, handed = 'working' if t['state'] == 'background' else t['state'], t['state'] in HANDED
            mark(t, state + (':' + str(t.get('handed')) if handed else ''), t.get('handed') if handed else t.get('went') or t.get('since'))      # handed over anew between two looks: from then
            if t['state'] == 'background':
                t.setdefault('runsAt', now)
            else:
                t.pop('runsAt', None)
        m, f = run.get('merge') or {}, run.get('finish') or {}
        if m.get('state'):
            mark(m, m['state'] + ':' + str(m.get('current') or ''), (m.get('ready') or {}).get('at') if m['state'] == 'ready' else m.get('sent'))
        if f.get('state'):
            mark(f, f['state'], f.get('sent'))
        for x in (run.get('pick'), (run.get('one') or {}).get('act')):
            if x and x.get('state'):
                mark(x, x['state'], x.get('sent'))

    def tracks(self, runs, now, closed):
        """What each attack is at, noted on its tracks; how long ago it was last looked at tells whether the PC was off since."""
        if self.tracked is None:                  # watch.json is written every half minute at least, so it says when the last watcher left
            self.tracked = (load_json(self.folder / SUB / WATCH_FILE) or {}).get('at') or 0
        away = self.tracked if self.tracked and now - self.tracked > AWAY else 0
        self.tracked = now
        for run in runs:
            for x in run['tasks'].values():
                put_track(x, track_kind(run, x, now), x.get('since'), now, closed, away)
            if run.get('finish') is not None:
                put_track(run['finish'], finish_kind(run, now), run['finish'].get('sent'), now, closed, away)

    def attacks(self, step, goes=(), lets=(), tunes=(), ones=()):
        """Each attack moved on (while T3 is open), what the city asked first, kept in AppData, and said for watch.json."""
        runs = read_attacks()
        if not runs:
            return []
        now, was, had = int(time.time() * 1000), json.dumps(runs, sort_keys=True), set(runs)
        at_work = ('running', 'finishing', 'stopping', 'reading', 'back')
        going = [r for r in runs.values() if r.get('state') in at_work]
        for run in runs.values():
            if step and run.get('state') in at_work:
                for key in dict.fromkeys(k for a, k in lets if a == run.get('id')):
                    self.stop(run, now) if key is None else self.let_go(run, key, now)
                for d in tunes:                   # before what carries on, so it goes on with the model just picked
                    if d['attack'] == run.get('id'):
                        self.tune(run, d, now)
                for key in dict.fromkeys(k for a, k in goes if a == run.get('id')):
                    try:
                        self.carry_on(run, key, now)
                    except Exception as e:
                        watch_log('Carrying on with ' + key + ' failed: ' + str(e))
                try:
                    if run['state'] == 'stopping':
                        self.step_stop(run, now)
                        continue
                    if run.get('home') and run['state'] in at_work:
                        self.step_home(run)
                        if run['state'] == 'reading':
                            self.step_pick(run, now)
                        for do, key in [(do, key) for a, do, key in ones if a == run.get('id')] if run['state'] == 'back' else []:
                            self.ask_one(run, do, key, now)
                        if run['state'] == 'back':
                            self.step_back(run, now)
                        if run['one']['kind'] == 'rushed' and run['state'] in ('reading', 'running', 'finishing'):
                            self.step_rushed(run, now)
                    if run['state'] not in ('running', 'finishing'):
                        continue
                    self.step_ticked(run, now)
                    self.step_let(run, now)
                    self.step_start(run, now)
                    self.step_tasks(run, now)
                    self.step_merge(run, now)
                    self.step_finish(run, now)
                except Exception as e:
                    watch_log('The attack on ' + str(run.get('project')) + ' did not move on: ' + str(e))
        over = [r for r in runs.values() if step and r.get('state') == 'finished' and r.get('then')]
        fresh = read_attacks() if over else {}    # what the city changed, or added, during this look
        for run in over:
            take_in(run, fresh.get(run['id'], run))
            if run['state'] != 'finished' or not run.get('then'):
                continue
            nxt = self.follow_on(run, runs, now)  # the next wave, by itself (1.0.23)
            if nxt:
                runs[nxt['id']] = nxt
        for run in runs.values() if step else []:
            if run.get('drop'):
                self.step_drop(run, now)
            if run.get('state') in at_work:
                self.times(run, now)
                try:
                    self.step_away(run, now)      # what its leader answers while he is away
                except Exception as e:
                    watch_log('The leader of the attack on ' + str(run.get('project')) + ' could not answer: ' + str(e))
        self.tracks(going, now, not step)
        for run in runs.values() if step else []:   # an attack that is over is done with its merge conversation, once
            tid = (run.get('merge') or {}).get('thread')
            if run.get('state') == 'finished' and tid and not run.get('tidied'):
                run['tidied'] = True
                if not run.get('dirty'):            # changes left in the folder: it stays, to sort them out there
                    settle_later(tid, now)
        for k in [k for k, r in runs.items() if r.get('state') == 'finished' and now - r.get('ended', now) > ATTACK_KEEP]:
            del runs[k]
        if json.dumps(runs, sort_keys=True) != was:
            def put(kept):                        # with what the helper started, or added to one, during this look (1.0.25)
                for k, other in list(kept.items()):
                    if k in runs:
                        take_in(runs[k], other)
                    elif k not in had:
                        runs[k] = other
                kept.clear()
                kept.update(runs)
            keep_attacks(put)
        env, resumes = environment_id(), resumes_limited()
        view = lambda d, keys: {k: d[k] for k in keys if d.get(k) not in (None, '', {})}
        return [{**view(r, ('id', 'project', 'folder', 'base', 'started', 'ended', 'state', 'pushed', 'last', 'stopped', 'dirty', 'held')), 'env': env, 'line': list(r.get('line') or []), **view({'on': runs_on(r)}, ('on',)),
                 **self.one_view(r),              # a one-click attack: its branch, and what the user has asked of it
                 **({'resumes': True} if resumes else {}),        # T3 goes on by itself once the usage is back (1.0.20)
                 **({'review': True} if r.get('review') else {}), 'reviewer': runs_on(r.get('reviewAgent') or r),        # Extra review, and what it runs on (1.0.24)
                 **view(r, ('whole', 'unpicked')),        # a review of everything together at its last step, and the tasks that get none
                 **({'readFirst': True} if r.get('readFirst') else {}),        # each merge waits to be read before its commit
                 **away_view(r),                  # left to its leader, and what was answered for him
                 'merge': {**view({'on': runs_on(r.get('mergeAgent') or r)}, ('on',)), **view(r.get('merge') or {}, ('thread', 'state', 'stateAt', 'current', 'at', 'why', 'back', 'dirty', 'on', 'agentWhy', 'agentAt', 'committing', 'leaderAt')),
                           **({'ready': view(r['merge']['ready'], ('at', 'version', 'size', 'order', 'doubts', 'try'))} if (r.get('merge') or {}).get('ready') else {})},
                 **({'pictured': self.looked.at(r['id'])} if self.looked.at(r['id']) else {}),        # when its pictures last changed
                 **({'then': [g['attack'] for g in r['then']]} if r.get('then') else {}),        # the waves that start by themselves after it (1.0.23)
                 'finish': {**view(r.get('finish') or {}, ('state', 'stateAt', 'at', 'why', 'back', 'leaderAt')), **track_words(r.get('finish') or {})},
                 **({'stop': view(r['stop'], ('at', 'why'))} if r.get('stop') else {}),
                 'tasks': [{'key': k, **view(r['tasks'][k], ('title', 'branch', 'kind', 'thread', 'state', 'stateAt', 'runsAt', 'why', 'with', 'settle', 'back', 'went', 'round', 'goesAt', 'held', 'told', 'version', 'commit', 'doneAt', 'mergedAt', 'letAt', 'work', 'on', 'agentWhy', 'agentAt', 'step', 'leaderAt', 'report', 'stays', 'out')), **track_words(r['tasks'][k]),
                            **({'review': view(r['tasks'][k]['review'], ('thread', 'at', 'tried', 'critical', 'rest', 'built', 'picture', 'fixedAt', 'skipped'))} if r['tasks'][k].get('review') else {})}
                           for k in r.get('order') or [] if k in r['tasks']]}
                for r in sorted(runs.values(), key=lambda r: r.get('started', 0))]

    # ---------- a copy that came back (his task "Clean up the copy of the folder a question brings back") ----------
    def came_back(self, now):
        """The copies of merged tasks that T3 made again, taken away: looked for once a minute."""
        if now - self.copied < COPY_EVERY:
            return
        self.copied, runs = now, read_attacks()
        known, held, talks = merged_tasks(runs), set(), {}
        for run in runs.values():
            for t in run['tasks'].values():
                talks.setdefault(place_of(run, t.get('branch')), set()).add(t.get('thread'))
                if run.get('state') != 'finished' and (run.get('home') or t.get('state') != 'merged'):
                    held |= {place_of(run, t.get('branch')), place_of(run, t.get('from'))}       # an attack is still at it
        for folder in dict.fromkeys(f for f, _ in known):
            code, out, _ = git(folder, 'for-each-ref', '--format=%(refname)', 'refs/heads/attack/') if os.path.isdir(folder) else (None, '', '')
            for at in [(folder, ref[11:]) for ref in out.split()] if code == 0 else []:
                if at not in known or at in held or not all(self.quiet(self.all.get(x), now) for x in talks.get(at, set()) | {known[at]}):
                    continue
                try:
                    self.take_away(*at, known[at], now)
                except Exception as e:
                    watch_log('The copy of ' + at[1] + ' that came back was not taken away: ' + str(e))

    @staticmethod
    def quiet(t, now):
        """Whether nothing happened in a conversation for a while. One T3 did not list is none of its newest."""
        return not t or not (t.get('status') in ACTIVE or t.get('pendingBackgroundTasks') or now - iso_ms(t.get('updatedAt')) < COPY_REST)

    def take_away(self, folder, branch, tid, now):
        """One branch that is back, with its copy, when nothing there would be lost. Where the copy is, T3 says, which made
        it: Claude may have left the branch there since, and then the branch alone does not find it."""
        got = self.mcp.tool('t3_thread_read', {'threadId': tid, 'view': 'messages', 'limit': 1, 'runLimit': 1, 'maxCharsPerItem': 1})
        t = got.get('thread') if isinstance(got, dict) else None
        path, on = next(((p, b) for p, b in copies_in(folder) if isinstance(t, dict) and same_path(p, t.get('worktreePath'))), ('', ''))
        if not path or not os.path.isdir(path) or not self.quiet(t, now) or (on != branch and on.startswith('attack/')):
            return
        if now - os.stat(os.path.join(path, '.git')).st_mtime * 1000 < COPY_REST:
            return                                # made a moment ago: an attack may be starting on it
        code, changed, _ = git(path, 'status', '--porcelain')
        tips = [git(path, 'rev-parse', '--verify', '-q', x)[1] for x in ('HEAD', 'refs/heads/' + branch)]
        if code != 0 or changed or not all(x and elsewhere(folder, x) for x in tips) or in_use(path):
            return
        code, err = remove_copy(folder, path, force=False)
        if code != 0:
            watch_log('Could not remove the copy ' + path + ': ' + err[:200])
        if not any(same_path(p, path) for p, _ in copies_in(folder)):
            git(folder, 'branch', '-D', branch)

    def check_ask(self):
        d = load_json(self.folder / SUB / 'attack-check.json')
        at = d.get('at') if d else None
        if not d or d.get('app') != APP or d.get('kind') != 't3-attack-check' or not isinstance(at, (int, float)) or abs(time.time() * 1000 - at) > CHECK_STALE:
            return None
        return d

    def left_behind(self):
        """The branches the city keeps on its tasks (1.0.21, in the same ask): whether each is still there, and how much
        work waits on it, so a task stops saying so once its branch is merged or gone. One whose folder cannot be read is
        left out."""
        d, out = self.check_ask(), []
        for b in (d.get('branches') if d and isinstance(d.get('branches'), list) else [])[:60]:
            folder, branch, base = (b.get(k) if isinstance(b, dict) and isinstance(b.get(k), str) else '' for k in ('folder', 'branch', 'base'))
            if not os.path.isabs(folder) or not BRANCH.match(branch) or not BASE.match(base):
                continue
            had = self.lefts.get((folder, branch))
            if not had or time.time() - had[0] > LEFT_EVERY:
                had = self.lefts[(folder, branch)] = (time.time(), branch_work(folder, branch, base) if os.path.isdir(folder) else None)
            if had[1]:
                out.append({'folder': folder, 'branch': branch, 'there': had[1]['there'], 'work': had[1]['work']})
        return out

    def commits_made(self):
        """The commit messages waiting on the city's cards (t3/commit-check.json) that are in git already, each looked for
        at most every few seconds, in every folder its building links, while the city asked in the last two minutes."""
        d, out, asked = load_json(self.folder / SUB / 'commit-check.json'), [], set()
        at = d.get('at') if d else None
        if not d or d.get('app') != APP or d.get('kind') != 't3-commit-check' or not isinstance(at, (int, float)) or abs(time.time() * 1000 - at) > CHECK_STALE:
            self.made = {}
            return out
        for c in (d.get('commits') if isinstance(d.get('commits'), list) else [])[:40]:
            if not isinstance(c, dict) or not isinstance(c.get('key'), str) or not isinstance(c.get('n'), int) or not isinstance(c.get('since'), (int, float)):
                continue
            files = [f.replace('\\', '/') for f in c['files'] if isinstance(f, str) and f.strip()][:60] if isinstance(c.get('files'), list) else []
            folders = [f for f in c['folders'] if isinstance(f, str) and os.path.isabs(f) and os.path.isdir(f)][:8] if isinstance(c.get('folders'), list) else []
            k = (c['key'][:300], c['n'])
            asked.add(k)
            had = self.made.get(k)
            if not had or (not had[1] and time.time() - had[0] > CHECK_EVERY):
                hit = next((x for x in (commit_made(f, c.get('summary'), files, int(c['since'] // 1000)) for f in folders) if x), None)
                had = self.made[k] = (time.time(), hit)
            if had[1]:
                out.append({'key': k[0], 'n': k[1], **had[1]})
        self.made = {k: v for k, v in self.made.items() if k in asked}
        return out

    def checks(self):
        """The city's folder checks for the Attack panel (t3/attack-check.json): each folder's state, each at most every
        few seconds, while the city asked in the last two minutes."""
        d = self.check_ask()
        if not d:
            return None
        out = {}
        for f in (d.get('folders') if isinstance(d.get('folders'), list) else [])[:40]:
            if not (isinstance(f, str) and os.path.isabs(f)):
                continue
            had = self.checked.get(f)
            if not had or time.time() - had[0] > CHECK_EVERY:
                had = self.checked[f] = (time.time(), folder_state(f))
            out[f] = had[1]
        return out

    def laters(self, running):
        try:
            return self.later.step(self, running)
        except Exception as e:
            watch_log('The messages for later failed: ' + str(e))
            return {}

    def look(self):
        """One look: T3's threads while it is open, else that it is closed, and since 0.1.98 the city's asks to settle
        threads taken, and done while T3 is open. Returns the seconds until the next."""
        rt = t3_server()
        try:
            take_organize(self.folder)
        except Exception as e:
            watch_log('Taking the city\'s asks failed: ' + str(e))
        settles = {'organizes': 1, 'organized': read_organize()[1], **({'organizeError': self.organize_error} if self.organize_error else {})}
        try:
            settles['folders'] = self.checks()    # the Attack popup's folder checks, and the attacks (1.0.0)
        except Exception as e:
            watch_log('Checking folders failed: ' + str(e))
        if settles.get('folders') is None:
            settles.pop('folders', None)
        try:
            left = self.left_behind()
            if left:
                settles['branches'] = left
        except Exception as e:
            watch_log('Reading the branches left behind failed: ' + str(e))
        settles['committing'] = 1                 # this watcher sees a commit made by hand (Commits You Made Yourself, Round 1)
        try:                                      # a newer setup the city asked for, taken from the city's own repository
            done, failed = update_setups(self.folder)
            settles.update(updating=1, **({'updated': done} if done else {}), **({'updateFailed': failed} if failed else {}))
        except Exception as e:
            watch_log('Updating a setup failed: ' + str(e))
        try:
            made = self.commits_made()
            if made:
                settles['commits'] = made
        except Exception as e:
            watch_log('Looking for commits failed: ' + str(e))
        settles['env'] = environment_id()         # whose branches they are: this PC's (1.0.21)
        settles['letting'] = 1                    # this watcher lets go of a task, and stops an attack (1.0.21)
        settles['attacking'] = 1
        settles['tuning'] = 1                     # each task of an attack on a model of its own, and the next wave (1.0.23)
        settles['reviewing'] = 1                  # and has a second Claude review it first, when asked to (1.0.24)
        settles['looking'] = 1                    # the reviews you pick, one of everything together, and Review it
        settles['going'] = 1                      # this watcher takes the city's asks to carry on (1.0.20)
        settles['several'] = 1                    # and runs several attacks at once, one to a folder (1.0.25)
        settles['ultracode'] = 1                  # and passes T3's Ultracode switch on
        settles['readFirst'] = 1                  # and stops a merge before its commit, for you to read it first
        settles['stopping'] = 1                   # and stops the thread of an analysis you cancel, then settles it
        settles['answering'] = 1                  # and has a task go on by itself a minute after its round is answered
        settles['files'] = 1                      # a message takes pictures and other files, and those of a conversation are kept to show
        settles['pictures'] = 1                   # and keeps the last pictures each task's Claude looked at, in an attack
        settles['docs'] = 1                       # and brings a document or a picture a conversation names, for the city to open
        settles['tracks'] = 1                     # and keeps what each task of an attack was at, over its hours
        settles['waving'] = 1                     # and takes the waves to come of a running attack, changed
        settles['pulling'] = 1                    # and does not start a task again that joined the wave before it
        settles['leaving'] = 1                    # and answers what an attack asks while you are away, once you told its leader
        settles['oneClick'] = 1                   # and has a building's leader pick the tasks of an attack, on a branch that comes back to you
        settles['chats'] = 1                      # and keeps whole conversations, stops a turn and changes a model when asked (The Leader's Terminal)
        try:
            usage = self.usage.now()              # how much of Claude is used (1.0.18), T3 open or closed
            if usage:
                settles['usage'] = usage
        except Exception as e:
            watch_log('Reading the usage failed: ' + str(e))
        try:
            skill = account_skill()
            if skill:
                settles['skill'] = skill          # the version of the city's skill on claude.ai, as this PC last saw it
        except Exception as e:
            watch_log('Reading the skill failed: ' + str(e))
        settles['using'] = 1                      # this watcher reads it: the city says to run the setup again without
        settles['sendsLater'] = 1                 # and it sends a message at its hour
        settles['cafe'] = 1                       # it starts Claude on the Nullovation Cafe's talk, by the clock and when asked
        settles['secretary'] = {'folder': str(secretary_dir()), 'key': self.call.state, 'knows': self.known.state()}      # where the secretary's conversations run, whether its key is held, and how new what it knows of the city is
        if not rt:
            self.mcp = None
            try:
                settles['cafeState'] = self.cafe.step(self, False)
            except Exception as e:
                watch_log('The cafe failed: ' + str(e))
            try:
                self.looks.load()
                settles['attacks'] = self.attacks(False)
                settles['looks'] = self.looks.keep(int(time.time() * 1000))
            except Exception as e:
                watch_log('Reading the attacks failed: ' + str(e))
            settles.update(self.laters(False))
            self.write({'running': False, 'threads': [], **settles})
            return REST_EVERY
        try:
            if not self.mcp:
                self.connect(rt)
            self.rt = rt
            snap = self.snapshot(rt)
            try:
                self.chat_asks()
                self.conversations(snap['threads'])
            except Exception as e:
                watch_log('Keeping the conversations failed: ' + str(e))
            self.say_on(snap['threads'])
            try:
                settles['organized'] = self.organize(rt, snap['threads'])
            except Exception as e:
                watch_log('Settling threads failed: ' + str(e))
            if self.organize_error:
                settles['organizeError'] = self.organize_error
            else:
                settles.pop('organizeError', None)
            try:
                self.looked.step(read_attacks())
            except Exception as e:
                watch_log('Reading what the tasks look like failed: ' + str(e))
            try:
                goes, tunes, now = take_goes(self.folder), take_tunes(self.folder), int(time.time() * 1000)
                self.looks.load()
                self.looks.step(self, goes, tunes, now)
                settles['attacks'] = self.attacks(True, goes, take_lets(self.folder), tunes, take_ones(self.folder))
                settles['looks'] = self.looks.keep(now)
            except Exception as e:
                watch_log('Running the attacks failed: ' + str(e))
            try:
                self.came_back(int(time.time() * 1000))
            except Exception as e:
                watch_log('Looking for copies that came back failed: ' + str(e))
            settles.update(self.laters(True))
            try:
                settles['cafeState'] = self.cafe.step(self, True)
            except Exception as e:
                watch_log('The cafe failed: ' + str(e))
            self.write({**snap, **settles})
        except Exception as e:
            self.mcp = None                       # T3 restarted, or a key it no longer takes: connect again next time
            watch_log('A look failed: ' + str(e))
            self.write({'running': True, 'error': str(e)[:200], 't3': str(rt.get('serverVersion') or ''), 'threads': [], **self.laters(False), **settles})
        return WATCH_EVERY


# ---------- the setups update themselves ----------
# His task "Let the T3 and Claude Code setups update themselves": "When a newer setup comes with the city I pushed, the
# one running on my PC should notice it, make sure it really is mine, and update itself. The leader tells me it
# happened. I allow it once, and I can turn it off." The allow is the city's: only then does it ask, with
# t3/update-<id>.json, naming a setup and its number. Nothing in the Claude folder says where a setup comes from or
# what is in it: the newer one is taken only from the city's own repository on GitHub, at the address below, over a
# connection Python checks; it has to be that setup of Nullovation City, with a higher number than the one here and
# no lower than the one asked for, so it never goes back; then it runs as a double-click would, keeping the folder.
# What was done, and what could not be, is kept in AppData for the city to say.

SETUPS_FROM = 'https://raw.githubusercontent.com/AbdurrahmanKh/nullovation-city/main/src/setup/'
UPDATES_FILE = 't3-updates.json'
UPDATE_EVERY = 60                             # seconds between two tries for one setup
UPDATE_KEEP = 7 * 86400000                    # ms: the city is told of an update this long
UPDATE_MAX = 4 * 1024 * 1024                  # bytes: no setup is near it
UPDATE_TRIED = {}                             # a setup: when this watcher last tried


def setups_here():
    """Each setup that updates itself: its file in the repository, where it is installed, and how the new one runs."""
    return {'claude': ('nullovation-claude-status.py', home() / '.claude' / 'hooks' / HOOK_NAME, ['--install', '--no-pause', '--update']),
            't3': (NAME, installed_path(), ['--install', '--no-pause'])}


def setup_number(text):
    m = re.search(r'^SETUP = (\d+)', text, re.M)
    return int(m.group(1)) if m else 0


def number_in(path):
    try:
        return setup_number(path.read_text(encoding='utf-8'))
    except Exception:
        return None


def number_here(ident):
    """The number of a setup as it runs on this PC: this helper's own, the hooks' from their file. None when it is not set up."""
    return SETUP if ident == 't3' else number_in(setups_here()[ident][1])


def console_python():
    """Python with a console's input and output, beside the one that runs this: a setup runs with it, in no window."""
    p = pathlib.Path(sys.executable).with_name('python.exe')
    return str(p) if p.exists() else sys.executable


def setup_python(ident):
    """The Python a setup runs with: the hooks keep the one Claude Code already runs them with."""
    if ident == 'claude':
        for h, args in our_hooks():
            if isinstance(h.get('command'), str) and pathlib.Path(h['command']).is_file():
                return h['command']
    return console_python()


def fetch_setup(name):
    """A setup as the city's repository on GitHub has it now. Nothing of the city is sent with the ask."""
    import urllib.request
    req = urllib.request.Request(SETUPS_FROM + name, headers={'User-Agent': 'nullovation-city-setup', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read(UPDATE_MAX + 1)


def update_one(ident, asked):
    """One setup brought up to date: its new number, or 0 and why not, in words the city shows after "It could not update itself:"."""
    name, at, args = setups_here()[ident]
    here = number_here(ident)
    if here is None or not at.exists():
        return 0, 'it is not set up on this PC.'
    try:
        raw = fetch_setup(name)
    except Exception as e:
        watch_log('Getting ' + name + ' from GitHub failed: ' + str(e))
        return 0, 'GitHub could not be reached.'
    try:
        text = raw.decode('utf-8')
        new = setup_number(text)
        if len(raw) > UPDATE_MAX or not re.search(r"^APP = '" + APP + "'", text, re.M) or not re.search(r"^NAME = '" + re.escape(at.name) + "'", text, re.M):
            raise ValueError('not this setup')
        compile(text, name, 'exec')
    except Exception as e:
        watch_log('What GitHub has as ' + name + ' was left alone: ' + str(e))
        return 0, 'what GitHub has is not this setup.'
    if new <= here or new < asked:
        return 0, 'GitHub does not have the newer setup yet.'
    box = local_dir() / 'update'
    try:
        box.mkdir(parents=True, exist_ok=True)
        (box / name).write_bytes(raw)
        r = subprocess.run([setup_python(ident), str(box / name), *args], capture_output=True, timeout=180, stdin=subprocess.DEVNULL,
                           env=dict(os.environ, PYTHONIOENCODING='utf-8'), creationflags=NO_WINDOW if sys.platform == 'win32' else 0)
        said = (r.stdout or b'').decode('utf-8', 'replace').strip().splitlines()
        if r.returncode != 0 or (number_in(at) or 0) < new:
            watch_log('The new ' + name + ' did not run: ' + ' / '.join(said[-3:]))
            return 0, 'the new setup did not run' + (': ' + said[-1][:160] if said else '.')
    except Exception as e:
        watch_log('Running the new ' + name + ' failed: ' + str(e))
        return 0, 'the new setup did not run.'
    finally:
        shutil.rmtree(box, ignore_errors=True)
    return new, ''


def read_updates():
    """The updates of the last week, and for each setup still old what stopped its last try."""
    d = load_json(local_dir() / UPDATES_FILE) or {}
    now = time.time() * 1000
    fine = lambda x: isinstance(x, dict) and x.get('id') in setups_here() and isinstance(x.get('at'), (int, float))
    done = [x for x in d.get('done') or [] if fine(x) and now - x['at'] < UPDATE_KEEP]
    failed = [x for x in d.get('failed') or [] if fine(x) and isinstance(x.get('setup'), int) and (number_here(x['id']) or 0) < x['setup']]
    return done, failed


def update_setups(folder):
    """The city's asks to bring a setup up to date (t3/update-<id>.json), each taken once, and what came of them."""
    done, failed = read_updates()
    want = {}
    for d in take_asks(folder, 'update', 't3-update', lambda d: isinstance(d.get('setups'), list)):
        for x in d['setups'][:4]:
            if isinstance(x, dict) and x.get('id') in setups_here() and isinstance(x.get('setup'), int) and not isinstance(x['setup'], bool):
                want[x['id']] = max(want.get(x['id'], 0), x['setup'])
    moved = False
    for ident in setups_here():                   # the hooks first: this helper's own hands the watching over
        asked, here = want.get(ident), number_here(ident)
        if not asked or (here or 0) >= asked or time.time() - UPDATE_TRIED.get(ident, 0) < UPDATE_EVERY:
            continue
        UPDATE_TRIED[ident] = time.time()
        new, why = update_one(ident, asked)
        at, moved = int(time.time() * 1000), True
        done, failed = [x for x in done if x['id'] != ident or new == 0], [x for x in failed if x['id'] != ident]
        if new:
            done.append({'id': ident, 'from': here, 'to': new, 'at': at})
        else:
            failed.append({'id': ident, 'setup': asked, 'why': why, 'at': at})
    if moved:
        out = local_dir() / UPDATES_FILE
        tmp = out.with_suffix('.tmp')
        tmp.write_text(json.dumps({'done': done, 'failed': failed}), encoding='utf-8')
        os.replace(tmp, out)
    return done, failed


def watch(once=False):
    """The watcher's loop. One runs at a time; a newer installed helper takes over from an older one running."""
    folder = claude_folder()
    if not folder or not folder.is_dir():
        watch_log('No Claude folder: run the Claude Code at work setup first.')
        return 1
    (folder / SUB).mkdir(exist_ok=True)
    lock = None
    if not once:
        local_dir().mkdir(parents=True, exist_ok=True)
        lock = open(local_dir() / 't3-watch.lock', 'a+')
        try:
            if sys.platform == 'win32':
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0                              # one is running already
    w, me = Watcher(folder, once), pathlib.Path(__file__)
    if not once and not os.environ.get('NULLOVATION_QUIET'):
        w.known.start()
        if sys.platform == 'win32':
            w.call.start()
    born = me.stat().st_mtime
    stop = local_dir() / 't3-watch.stop'
    while True:
        wait = w.look()
        if once:
            return 0
        if stop.exists():
            try:
                stop.unlink()
            except Exception:
                pass
            return 0
        try:
            if me.stat().st_mtime != born:        # the setup installed a newer helper: it carries on
                lock.close()
                subprocess.Popen([pythonw(), str(me), 'watch'], creationflags=0x00000008 if sys.platform == 'win32' else 0, close_fds=True)
                return 0
        except Exception:
            pass
        w.rest(wait)


def watcher_running():
    """Whether a watcher holds its lock now."""
    p = local_dir() / 't3-watch.lock'
    if not p.exists():
        return False
    try:
        with open(p, 'a+') as f:
            if sys.platform == 'win32':
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return False
    except OSError:
        return True


def run_at_signin(write, command=''):
    """HKCU's Run list: the watcher starts with Windows (W2a). Linux would use a systemd user service or an
    autostart entry instead; not set up yet."""
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
        if write:
            winreg.SetValueEx(k, RUN_NAME, 0, winreg.REG_SZ, command)
        else:
            try:
                winreg.DeleteValue(k, RUN_NAME)
            except OSError:
                pass


def start_watcher(script):
    subprocess.Popen([pythonw(), str(script), 'watch'], creationflags=0x00000008, close_fds=True)   # DETACHED_PROCESS: no window, not tied to the setup's


# ---------- the link type ----------

def pythonw():
    """Python with no console window, beside the Python that runs this."""
    w = pathlib.Path(sys.executable).with_name('pythonw.exe')
    return str(w if w.exists() else sys.executable)


def link_command(script):
    return '"{}" "{}" open "%1"'.format(pythonw(), script)


def registry(write, command=''):
    """HKCU\\Software\\Classes\\nullovation-t3: added with its command, or taken out."""
    import winreg
    root = KEY
    if not write:
        for sub in (r'\shell\open\command', r'\shell\open', r'\shell', ''):
            try:
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, root + sub)
            except OSError:
                pass
        return
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, root) as k:
        winreg.SetValueEx(k, '', 0, winreg.REG_SZ, 'URL:Nullovation City T3 link')
        winreg.SetValueEx(k, 'URL Protocol', 0, winreg.REG_SZ, '')
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, root + r'\shell\open\command') as k:
        winreg.SetValueEx(k, '', 0, winreg.REG_SZ, command)


def registered():
    if sys.platform != 'win32':
        return ''
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY + r'\shell\open\command') as k:
            return winreg.QueryValueEx(k, '')[0]
    except OSError:
        return ''


README = """This folder is how Nullovation City sends tasks to T3 Code, and sees T3's threads.

The city writes a send here as send-<id>.json, then follows a nullovation-t3: link that names it. The helper the
T3 setup added takes it, starts a T3 thread in the building's folder with the task sent, and writes what T3 said
back as <id>.done.json, which the city reads and clears.

The watcher the setup started writes watch.json here every few seconds while T3 is open: Claude's T3 threads, each
with its state, its latest message and what it asks while it waits. When a task is ticked off in the city, the city
writes organize-<id>.json here, and the watcher takes it and settles the task's T3 threads once Claude's turn there
ends. It also says how much of Claude's session and week is used, and each folder's part of the week, read from what T3
and Claude Code keep on this PC. An attack is written as attack-<id>.json; its tasks and its merge thread write how
each ended into attack-<attack>/, which the watcher reads before it moves the attack on, and go-<id>.json,
let-<id>.json and tune-<id>.json are the city's asks to carry on with a task, to let go of one or stop the attack, and
to change the model a task runs on. commit-check.json names the commit messages waiting on the city's cards, and the
watcher says which are in git already, reading it only. update-<id>.json asks for a newer setup, once you allowed it in
the city: it names a setup and its number, and the watcher takes that one from the city's repository on GitHub.

A message you sent for later is not kept here but in AppData, by the watcher, which sends it at its hour; later-<id>.json
asks for another time, to send it now or to take it back.

chats/ holds Claude's T3 conversations whole, one file each, for the city's panel to show: your messages and Claude's.
chat-open.json says which one the city shows now, and chat-ask-<id>.json asks to stop Claude's turn there or to change
its model. A conversation's file goes three weeks after its last change. files/ holds the pictures those conversations
show, and what you paste to a leader on its way to T3; they go with the conversations. call.json says that the
secretary's key was pressed, Ctrl+Alt and the key left of 1, for the city to open its panel. Nothing here needs keeping.
"""


def install(dry_run=False):
    if sys.platform != 'win32' and not dry_run:
        print('This setup is for Windows: the link type lives in your Windows user settings.')
        return 1
    folder = claude_folder()
    if not folder:
        print('The Claude folder was not found. Run the Claude Code at work setup first (Settings, Links, Get the setup),')
        print('then run this one: T3\'s sends go through the same folder.')
        return 1
    target = installed_path()
    command = link_command(target)
    watcher = '"{}" "{}" watch'.format(pythonw(), target)
    if dry_run:
        print('Would copy this script to ' + str(target))
        print('Would add HKEY_CURRENT_USER\\Software\\Classes\\' + SCHEME + ' with the command:')
        print('  ' + command)
        print('Would start the T3 watcher now, and at every sign-in (HKEY_CURRENT_USER\\' + RUN_KEY + ', ' + RUN_NAME + '):')
        print('  ' + watcher)
        print('Sends go through ' + str(folder / SUB))
        return 0
    local_dir().mkdir(parents=True, exist_ok=True)
    if pathlib.Path(__file__).resolve() != target.resolve():
        shutil.copyfile(__file__, target)
    registry(True, command)
    try:
        (folder / SUB).mkdir(parents=True, exist_ok=True)
        (folder / SUB / 'README-nullovation-t3.txt').write_text(README, encoding='utf-8')
    except Exception:
        pass
    print('Added the nullovation-t3: link type for this Windows user.')
    print('Sends go through ' + str(folder / SUB) + '.')
    run_at_signin(True, watcher)
    if not watcher_running():
        start_watcher(target)
    print('The T3 watcher runs now, and starts whenever you sign in: it reads Claude\'s T3 threads while T3 is open.')
    if not t3_command():
        print('T3 Code\'s t3 command was not found yet (' + str(t3_home() / 'bin' / 't3.cmd') + '). Open T3 Code once, and it writes it.')
    print('The first time the city sends a task, your browser asks to open Python: that is this helper. Allow it.')
    print('Done. In Nullovation City, open Settings, Links, and press Test T3 link.')
    return 0


def uninstall(dry_run=False):
    if dry_run:
        print('Would take out HKEY_CURRENT_USER\\Software\\Classes\\' + SCHEME + ' and ' + str(installed_path()))
        return 0
    if sys.platform == 'win32':
        registry(False)
        run_at_signin(False)
    try:
        local_dir().mkdir(parents=True, exist_ok=True)
        (local_dir() / 't3-watch.stop').write_text('stop', encoding='utf-8')   # the watcher running stops at its next look
    except Exception:
        pass
    kept = load_json(token_path()) or {}
    if kept.get('sessionId'):
        run_t3(['auth', 'session', 'revoke', str(kept['sessionId'])], timeout=60)
    revoke_keys(ORGANIZE_LABEL, all_of=True)      # any a settle or a reply left behind
    folder = claude_folder()                      # the conversations kept for the city: copies, T3 has them
    if folder:
        shutil.rmtree(folder / SUB / CHATS, ignore_errors=True)
    shutil.rmtree(secretary_dir() / KNOWN_SHORT.split('/')[0], ignore_errors=True)      # what the secretary knew of the city
    for f in (token_path(), installed_path(), organize_path(), usage_path(), local_dir() / UPDATES_FILE, secretary_dir() / 'CLAUDE.md', secretary_dir() / '.claude' / 'settings.json'):
        try:
            f.unlink()
        except Exception:
            pass
    print('Removed. The city\'s T3 tile does nothing on this PC, and the watcher stops, until the setup runs again.')
    return 0


def status():
    folder = claude_folder()
    found = t3_command()
    print('Link type: ' + (registered() or 'not added'))
    print('Claude folder: ' + (str(folder) if folder else 'not found (run the Claude Code at work setup first)'))
    print('T3\'s command: ' + (found[0][0] if found else 'not found (open T3 Code once)'))
    print('T3 watcher: ' + ('running' if watcher_running() else 'not running') + ('; T3 is open' if t3_server() else '; T3 is closed'))
    return 0


def main(argv):
    if len(argv) >= 2 and argv[0] == 'open':
        return open_link(argv[1])
    if argv[:1] == ['watch']:
        return watch(once='--once' in argv)
    if argv[:1] == ['answer']:
        return answer_command(argv[1:])
    if '--help' in argv or '-h' in argv:
        print(__doc__)
        return 0
    dry = '--dry-run' in argv
    if '--uninstall' in argv:
        code = uninstall(dry)
    elif '--status' in argv:
        code = status()
    else:
        try:
            code = install(dry)
        except Exception as e:
            print('The setup did not finish: ' + str(e))
            code = 1
    if not any(a in argv for a in ('--no-pause', '--dry-run', '--status')):
        try:
            input('Press Enter to close')
        except (EOFError, KeyboardInterrupt):
            pass
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
