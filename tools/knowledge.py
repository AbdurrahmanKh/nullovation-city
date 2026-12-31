"""The city's knowledge by topic: what there is, whether it holds together, and what a change took out.

    python3 tools/knowledge.py                    each topic with its size, and what a conversation starts with
    python3 tools/knowledge.py --lost <commit>    the lines the knowledge had at that commit and has nowhere now

docs/nullovation-city-knowledge.md is always loaded (CLAUDE.md imports it), so it stays short; the rest is one file a
topic in docs/knowledge/, opened when a task needs it. A note in .claude/rules/ names the topic of a piece of code, and
Claude Code shows it when that code is opened. tests/test17_source.py checks problems() too.
On Windows, use `python` for `python3`."""
import collections, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]          # the source folder: this script sits in tools/
SHORT, TOPICS, RULES = 'docs/nullovation-city-knowledge.md', 'docs/knowledge', '.claude/rules'
MOST = 16000                                                 # bytes of the short file: it is in every conversation
A_TOKEN = 0.36                                               # tokens a byte, as Claude counted the old file


def read(path):
    return path.read_text(encoding='utf-8')


def topics(root=ROOT):
    return {p.stem: read(p) for p in sorted((root / TOPICS).glob('*.md'))}


def rules(root=ROOT):
    """Each note in .claude/rules: the topics it names and the code it is for."""
    out = {}
    for p in sorted((root / RULES).glob('*.md')):
        text = read(p)
        out[p.name] = (re.findall(r'docs/knowledge/([\w-]+)\.md', text), re.findall(r'^  - "(.+)"$', text, re.M))
    return out


def problems(root=ROOT):
    """What does not hold together, in words; none when all does."""
    short, held, notes = read(root / SHORT), topics(root), rules(root)
    listed = re.findall(r'^\| \[([\w-]+)\]\(knowledge/\1\.md\) \|', short, re.M)
    found = []
    if len(short.encode('utf-8')) > MOST:
        found.append(f'the short file is {len(short.encode("utf-8")):,} bytes, {MOST:,} at most: move what is not for every task into a topic')
    found += [f'{t} is a topic the short file does not list' for t in held if t not in listed]
    found += [f'the short file lists {t}, which has no file' for t in listed if t not in held]
    found += [f'{t}.md is a name Claude Code loads by itself on Windows: call it something else' for t in held if t.lower() in ('claude', 'agents')]
    found += [f'{t} has no title' for t, text in held.items() if not text.startswith('# ')]
    found += [f'{n} names {t}, which has no file' for n, (named, _) in notes.items() for t in named if t not in held]
    found += [f'{n} names no topic or no code' for n, (named, paths) in notes.items() if not named or not paths]
    watched = {p for _, paths in notes.values() for p in paths}
    found += [f'{p} is in a note, and is not there' for p in sorted(watched) if p.startswith('src/js/') and not (root / p).exists()]
    rows = {m for text in held.values() for m in re.findall(r'^\| `(\d\d-[\w-]+\.js)`', text, re.M)}
    for p in sorted((root / 'src' / 'js').glob('*.js')):
        if f'src/js/{p.name}' not in watched:
            found.append(f'{p.name} has no topic: name it in a note in {RULES}/')
        if p.name not in rows:
            found.append(f'{p.name} has no row in a topic\'s Code')
    return found


def at(commit, root=ROOT):
    """The knowledge as it was at a commit: every line, with how many times it stands there."""
    git = lambda *a: subprocess.run(['git', *a], cwd=root, capture_output=True, text=True, encoding='utf-8', check=True).stdout
    names = [n for n in git('ls-tree', '-r', '--name-only', commit, '--', SHORT, TOPICS).split('\n') if n]
    return collections.Counter(l for n in names for l in git('show', f'{commit}:{n}').split('\n') if l.strip())


def lost(commit, root=ROOT):
    now = collections.Counter(l for text in [read(root / SHORT), *topics(root).values()] for l in text.split('\n'))
    return [l for l, n in at(commit, root).items() if now[l] < n]


def main():
    if sys.argv[1:2] == ['--lost'] and len(sys.argv) == 3:
        gone = lost(sys.argv[2])
        print(f'{len(gone)} of the {sum(at(sys.argv[2]).values()):,} lines at {sys.argv[2]} are nowhere now' + (':' if gone else '.'))
        for l in gone:
            print('  ' + (l if len(l) < 160 else l[:157] + '...'))
        return 0
    if sys.argv[1:]:
        print(__doc__)
        return 0 if sys.argv[1] in ('-h', '--help') else 2
    size = lambda text: f'{len(text.encode("utf-8")) / 1024:7.1f} KB  about {len(text.encode("utf-8")) * A_TOKEN / 1000:5.1f}k tokens'
    print(f'{size(read(ROOT / SHORT) + read(ROOT / "CLAUDE.md"))}  loaded in every conversation: CLAUDE.md and the short file')
    for t, text in sorted(topics().items(), key=lambda x: -len(x[1])):
        print(f'{size(text)}  {t}')
    for p in problems():
        print('PROBLEM ' + p)
    return 1 if problems() else 0


if __name__ == '__main__':
    sys.exit(main())
