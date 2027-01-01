"""Pass 17: the source travels. No browser: it checks that the build, tests and art scripts work from any folder,
that the archive carries what a new chat or Claude Code needs, and that applying an archive is safe."""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, zipfile
from testkit import ROOT, VERSION

def ok(label, cond): print(('PASS ' if cond else 'FAIL ') + label)
py = lambda args, cwd: subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True, encoding='utf-8',
                                       env=dict(os.environ, PYTHONUTF8='1'))
DASHES = re.compile('[\u2013\u2014]')

# no chat paths: every script finds the source from its own location (docstrings may still mention the chat folder)
scripts = [p for d in ('.', 'tools', 'tests') for p in (ROOT / d).glob('*.py')] + list((ROOT / 'art').rglob('*.py'))
SANDBOX = re.compile(r"""['"](file://)?/home/claude|['"]/tmp/|['"]/mnt/user-data""")
sandbox = [p.relative_to(ROOT).as_posix() for p in scripts if p.name != 'test17_source.py' and SANDBOX.search(p.read_text(encoding='utf-8'))]
ok(f'no script has a chat or /tmp path in its code ({len(scripts)} scripts; {sandbox or "none"})', not sandbox)

# the layout: the root keeps to the entry points, runs write nothing into src/, and git leaves out what runs make
loose = sorted(p.name for p in ROOT.glob('*.py'))
ok(f'the only script at the root is build.py ({loose})', loose == ['build.py'])
ok('src/js holds only hand-written modules: the build makes 25-generics.js, 26-extra.js and 27-portraits.js in memory',
   not any((ROOT / 'src' / 'js' / n).exists() for n in ('25-generics.js', '26-extra.js', '27-portraits.js')))

# a pass the runner does not list never runs with the rest
import run_tests
passes = {p.stem for p in (ROOT / 'tests').glob('test[0-9]*_*.py')}
ok(f'every pass is in the runner\'s list, once ({len(passes)} passes; {sorted(passes ^ set(run_tests.PASSES)) or "all listed"})', passes == set(run_tests.PASSES) and len(run_tests.PASSES) == len(passes))

# the portraits (0.1.48): Gus's and Proxima's, and Quill's since 0.1.69, 256 px on a see-through background with no half-see-through pixel, and in the page
from PIL import Image
import base64
shots = {p.stem: Image.open(p) for p in sorted((ROOT / 'src' / 'portraits').glob('*.png'))}
ok(f'src/portraits holds Gus\'s, Proxima\'s and Quill\'s portraits ({sorted(shots)})', sorted(shots) == ['gus', 'proxima', 'quill'])
for who, im in shots.items():
    a = im.convert('RGBA').getchannel('A')
    ok(f'{who}.png is 256 by 256 with a hard see-through background ({im.size}, alpha {sorted(set(a.getdata()))})',
       im.size == (256, 256) and set(a.getdata()) == {0, 255})
page_text = (ROOT / 'index.html').read_text(encoding='utf-8')
ok('the page carries every portrait, byte for byte, as PORTRAITS', 'const PORTRAITS = {' in page_text and all(
   base64.b64encode((ROOT / 'src' / 'portraits' / (who + '.png')).read_bytes()).decode() in page_text for who in shots))
ignored = (ROOT / '.gitignore').read_text(encoding='utf-8').splitlines() if (ROOT / '.gitignore').exists() else []
made = ['tests/shots/', 'tests/data/', 'art/out/', 'art/canon/out/', 'art/unslimmed/']
ok(f'git leaves out every folder that runs make ({[m for m in made if m not in ignored] or "all listed"})', all(m in ignored for m in made))
ok('nothing builds into a dist/ folder any more, and git has no rule for one', 'dist/' not in ignored)
ok('GitHub Pages serves the page as it is: .nojekyll sits at the root', (ROOT / '.nojekyll').exists())
# the Python setups ship without their notes (T3 Script Size, Round 1): the same code, every line where it was
sys.path.insert(0, str(ROOT / 'tools'))
from without_notes import same_code, without_notes
import ast, json
for name, const in (('nullovation-claude-status.py', 'CLAUDE_SETUP_PY'), ('nullovation-t3-links.py', 'T3_SETUP_PY')):
    source = (ROOT / 'src' / 'setup' / name).read_text(encoding='utf-8')
    shipped = json.loads(re.search('^const ' + const + r' = (".*");$', page_text, re.M).group(1))
    ok(f'{name} is in the page without its notes, smaller ({len(source)} to {len(shipped)})', shipped == without_notes(source, name) and len(shipped) < .85 * len(source))
    ok('it is the same code, on the same lines', same_code(ast.parse(shipped)) == same_code(ast.parse(source)) and [n.lineno for n in ast.parse(shipped).body] == [n.lineno for n in ast.parse(source).body])
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / name).write_text(shipped, encoding='utf-8')
        r = py([name, '--help'], pathlib.Path(d))
        ok('it runs, and still says how', r.returncode == 0 and name + ' --uninstall' in r.stdout)
TRICKY = '''"""Top."""
class A: """alone on its line"""
def f(a='# not a note'):  # a note
    """Under it,
    on two lines."""
    return f"{a}#", """
# still text
"""  # \u00e9 note
def g():
    '\u00e9'; return 1
'''
out = without_notes(TRICKY, 'x.py'); was, now = {}, {}
exec(TRICKY, was); exec(out, now)
ok('a # inside a text stays, and a class or a function that held only a note still stands', out.count('\n') == TRICKY.count('\n') and 'a note' not in out.replace('not a note', '')
   and was['f']() == now['f']() and now['g']() == 1 and 'A' in now and now['f'].__doc__ is None)
# The decision wizard has its own repo (0.1.17): its skill and the starter city's Decision Wizard project left this one.
# Since 0.1.55 the tool talks to it (a task's wizard round), so the checks are on what left, and on the wizard being
# opened at its own address rather than shipped here.
copies = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_dir() and '.git' not in p.parts
          and p.name.lower() in ('d-wizard', 'decision-wizard')]
ok(f'no copy of the d-wizard skill or of the wizard itself in the repo ({copies or "none"})', not copies)
model = (ROOT / 'src' / 'js' / '20-model.js').read_text(encoding='utf-8')
seed = model[model.index('function seedProjects'):]
seed = seed[:seed.index('\n}\n')]
ok('a new city starts with Nullovation City alone: no Decision Wizard project, no chat links', 'wizard' not in seed.lower())
pages = [p.relative_to(ROOT).as_posix() for p in (ROOT / 'src').rglob('*.html') if p.name != 'body.html']
rounds = (ROOT / 'src' / 'js' / '21-rounds.js').read_text(encoding='utf-8')
ok(f'the wizard opens at its own address, and no page of it ships in the tool ({pages or "no other page"})',
   not pages and 'https://abdurrahmankh.github.io/decision-wizard/' in rounds)

# the knowledge, the rules and the skills travel with the code
claude = (ROOT / 'CLAUDE.md').read_text(encoding='utf-8') if (ROOT / 'CLAUDE.md').exists() else ''
ok('CLAUDE.md loads the knowledge file with an import line', re.search(r'^@docs/nullovation-city-knowledge\.md\s*$', claude, re.M) is not None)
named = sorted({m for m in re.findall(r'`([\w./-]+\.(?:py|md|json|ps1))`', claude) if '<' not in m})
missing = [m for m in named if not (ROOT / m).exists()]
ok(f'every file CLAUDE.md names exists ({len(named)} named; missing {missing or "none"})', named and not missing)
knowledge = ROOT / 'docs' / 'nullovation-city-knowledge.md'
top = re.search(r'^## (\S+)', (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'), re.M)
ok(f'the changelog starts with this version ({top and top.group(1)})', top is not None and top.group(1) == VERSION)
# the knowledge by topic (1.1.33): a short file always loaded, the rest opened when a task needs it
sys.path.insert(0, str(ROOT / 'tools'))
import knowledge as topics
wrong = topics.problems()
ok(f'the knowledge holds together: {len(topics.topics())} topics, each listed, every module with its topic and its row, and the short file short '
   f'({wrong or "nothing wrong"})', knowledge.exists() and len(topics.topics()) > 1 and not wrong)
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp) / 'copy'
    for part in ('docs', '.claude/rules', 'src/js'):
        shutil.copytree(ROOT / part, tmp / part)
    one = sorted((tmp / 'docs' / 'knowledge').glob('*.md'))[0]
    whole = one.read_text(encoding='utf-8')
    git = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.autocrlf=false', *a], cwd=tmp, capture_output=True, check=True)
    git('init', '-q'), git('add', '-A'), git('commit', '-qm', 'one')
    words = next(l for l in whole.split('\n') if len(l) > 80 and whole.count(l) == 1)
    kept = topics.lost('HEAD', tmp)
    one.write_text(whole.replace(words, 'other words'), encoding='utf-8', newline='\n')
    ok('a line taken out of a topic is found, and nothing else', not kept and topics.lost('HEAD', tmp) == [words])
    one.write_text(whole, encoding='utf-8', newline='\n')
    (tmp / 'src' / 'js' / '99-new.js').write_text('', encoding='utf-8')
    new = topics.problems(tmp)
    (tmp / 'src' / 'js' / '99-new.js').unlink()
    (tmp / 'docs' / 'knowledge' / 'extra.md').write_text('# Extra\n', encoding='utf-8')
    extra = topics.problems(tmp)
    (tmp / 'docs' / 'knowledge' / 'extra.md').rename(tmp / 'docs' / 'knowledge' / 'claude.md')
    taken = topics.problems(tmp)
    (tmp / 'docs' / 'knowledge' / 'claude.md').unlink()
    ok('a topic named claude is turned down: Windows takes it for a CLAUDE.md, which Claude Code loads by itself', len(taken) == 2)
    one.unlink()
    gone = topics.problems(tmp)
    one.write_text(whole, encoding='utf-8', newline='\n')
    short = tmp / 'docs' / 'nullovation-city-knowledge.md'
    short.write_text(short.read_text(encoding='utf-8') + 'x' * topics.MOST, encoding='utf-8', newline='\n')
    long = topics.problems(tmp)
    ok('a module with no topic, a topic not listed, a listed one gone and a short file grown long are each named',
       len(new) == 2 and all('99-new' in x for x in new) and len(extra) == 1 and 'extra' in extra[0]
       and any(one.stem in x for x in gone) and len(long) == 1)
skills = sorted(p.parent.name for p in (ROOT / '.claude' / 'skills').glob('*/SKILL.md'))
names = [re.search(r'^name:\s*"?([\w-]+)"?', (ROOT / '.claude' / 'skills' / s / 'SKILL.md').read_text(encoding='utf-8'), re.M) for s in skills]
skill_md = (ROOT / '.claude' / 'skills' / 'nullovation-city' / 'SKILL.md').read_text(encoding='utf-8')
ver = re.search(r'^metadata:\n  version: "(\d+\.\d+\.\d+)"\n', skill_md, re.M)
ok(f'the city\'s skill names a version of its own, as the d-wizard skill does ({ver and ver.group(1)})', ver is not None)
market = json.loads((ROOT / '.claude-plugin' / 'marketplace.json').read_text(encoding='utf-8'))['plugins']
ok(f'claude.ai can take the skill from this repository: one plugin, its folder the skill\'s, with no version, so every commit counts ({market})',
   len(market) == 1 and market[0]['name'] == 'nullovation-city' and (ROOT / market[0]['source'] / 'SKILL.md').is_file() and market[0]['skills'] == ['./'] and 'version' not in market[0])
ok(f'one skill for the city (0.1.72): tasks, plans, updates and building designs, where Claude Code loads it ({skills})',
   skills == ['nullovation-city'] and all(n and n.group(1) == s for n, s in zip(names, skills))
   and (ROOT / '.claude' / 'skills' / 'nullovation-city' / 'references' / 'builder.md').exists() and 'references/builder.md' in skill_md)

# what claude.ai takes (26 December 2026): it turned 0.1.12 down for a compatibility line of 684 characters, 500 at most
import pack_skill
head = pack_skill.header(skill_md)
ok('the skill keeps to claude.ai\'s limits: ' + ', '.join(f'{k} {len(head.get(k, ""))} of {most}' for k, most in pack_skill.LIMITS.items())
   + f' ({pack_skill.problems() or "nothing it would turn down"})', not pack_skill.problems() and all(head.get(k) for k in pack_skill.LIMITS))
# and of the plugin around it (1 January 2027): it turned 0.1.30 down for a plugin description of 988, 500 at most
ok(f'the plugin\'s own description keeps to claude.ai\'s limit: {len(pack_skill.about())} of {pack_skill.PLUGIN_MOST}', not pack_skill.plugin_problems())
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    def plugin_says(n):
        (tmp / 'market.json').write_text(json.dumps({'plugins': [{'name': 'x', 'description': 'x' * n}]}), encoding='utf-8')
        return len(pack_skill.plugin_problems(tmp / 'market.json'))
    ok('a plugin description of 500 passes; one of 501, and none at all, are caught', [plugin_says(n) for n in (500, 501, 0)] == [0, 1, 1])
    good = '---\nname: a-skill\ndescription: What it does.\nmetadata:\n  version: "0.1.0"\ncompatibility: Any\n---\n\n# A skill\n'
    def says(text):
        (tmp / 'SKILL.md').write_text(text, encoding='utf-8', newline='\n')
        return pack_skill.problems(tmp)
    ok('a good header has nothing against it, at each limit too', not says(good)
       and not says(good.replace('Any', 'x' * 500).replace('What it does.', 'x' * 1024).replace('a-skill', 'a' * 64)))
    bad = {'a compatibility line of 501': good.replace('Any', 'x' * 501), 'a description of 1,025': good.replace('What it does.', 'x' * 1025),
           'a name of 65': good.replace('a-skill', 'a' * 65), 'a name with capitals': good.replace('a-skill', 'A-Skill'),
           'angle brackets': good.replace('it does', '<it> does'), 'a key it does not know': good.replace('metadata:', 'version: 1\nmetadata:'),
           'a value YAML would split': good.replace('Any', 'Needs: any'), 'no description': good.replace('description: What it does.\n', ''),
           'no header': '# A skill\n'}
    passed = [k for k, text in bad.items() if len(says(text)) != 1]
    ok(f'each thing claude.ai turns down is caught and named ({len(bad)} tried; missed {passed or "none"})', not passed)
    r = py(['tools/pack_skill.py', str(tmp / 'out')], ROOT)
    made_skill = tmp / 'out' / 'nullovation-city.skill'
    held = {n: zipfile.ZipFile(made_skill).read(n) for n in zipfile.ZipFile(made_skill).namelist()} if made_skill.exists() else {}
    folder = ROOT / '.claude' / 'skills' / 'nullovation-city'
    ok(f'pack_skill.py writes nullovation-city.skill, the folder at its top, every file whole with LF line ends ({len(held)} files)', r.returncode == 0
       and held == {f'nullovation-city/{p.relative_to(folder).as_posix()}': p.read_bytes().replace(b'\r\n', b'\n') for p in pack_skill.files(folder)})

texts = [ROOT / 'CLAUDE.md', ROOT / 'README.md', ROOT / 'CHANGELOG.md', ROOT / 'requirements.txt', knowledge, ROOT / 'tools' / 'knowledge.py',
         *(ROOT / 'docs' / 'knowledge').glob('*.md'), *(ROOT / '.claude' / 'rules').glob('*.md'),
         ROOT / 'tests' / 'testkit.py', ROOT / 'tests' / 'run_tests.py', ROOT / 'tools' / 'pack.py',
         ROOT / 'tools' / 'pack_skill.py', ROOT / 'build.py',
         ROOT / 'tests' / 'test17_source.py', ROOT / 'art' / 'sources' / 'README.md',
         *(ROOT / '.claude' / 'skills').rglob('*.md')]
dashed = [p.relative_to(ROOT).as_posix() for p in texts if p.exists() and DASHES.search(p.read_text(encoding='utf-8'))]
ok(f'no em or en dash in the docs, skills and tooling ({dashed or "none"})', not dashed)

with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    # the archive: named for the version, one nc/ folder, the right things in and out
    r = py(['tools/pack.py', str(tmp)], ROOT)
    archive = tmp / f'nullovation-city-source-v{VERSION}.zip'
    ok(f'pack.py writes nullovation-city-source-v{VERSION}.zip', r.returncode == 0 and archive.exists())
    names = zipfile.ZipFile(archive).namelist() if archive.exists() else []
    need = ['nc/CLAUDE.md', 'nc/README.md', 'nc/docs/nullovation-city-knowledge.md', 'nc/docs/knowledge/code.md', 'nc/.claude/rules/code.md', 'nc/src/VERSION', 'nc/build.py',
            'nc/tests/testkit.py', 'nc/tests/run_tests.py', 'nc/tools/pack.py', 'nc/src/buildings/meta.json', 'nc/index.html',
            'nc/.claude/skills/nullovation-city/SKILL.md', 'nc/.claude/skills/nullovation-city/references/builder.md',
            'nc/src/portraits/gus.png', 'nc/src/portraits/proxima.png', 'nc/src/portraits/quill.png', 'nc/sw.js', 'nc/src/app/manifest.webmanifest', 'nc/src/app/sw.js']
    ok('the archive holds the rules, the knowledge, the skills, the tooling, the portraits and the files of the app', all(n in names for n in need))
    left = [n for n in names if re.match(r'nc/(dist|tests/shots|tests/data|\.git|art/out|art/canon/out)/', n) or '__pycache__' in n]
    ok(f'the archive leaves out builds, screenshots, test data and caches ({len(names)} files; {left[:3] or "none left in"})',
       names and all(n.startswith('nc/') for n in names) and not left)

    # a fresh copy somewhere else builds the same file as this folder
    away = tmp / 'somewhere else'
    zipfile.ZipFile(archive).extractall(away)
    copy = away / 'nc'
    src_files = lambda: {p.relative_to(copy).as_posix(): p.read_bytes() for p in (copy / 'src').rglob('*') if p.is_file()}
    before = src_files()
    a, b = py(['build.py', str(tmp / 'here.html')], ROOT), py(['build.py', str(tmp / 'there.html')], copy)
    same = a.returncode == 0 and b.returncode == 0 and (tmp / 'here.html').read_bytes() == (tmp / 'there.html').read_bytes()
    ok('a copy unpacked in another folder builds a byte-identical tool', same)
    ok('building writes nothing into src/', b.returncode == 0 and src_files() == before)
    page = ROOT / 'index.html'
    ok('index.html at the root is the page this source builds, so the repo and GitHub Pages never show an old one',
       a.returncode == 0 and page.exists() and page.read_bytes() == (tmp / 'here.html').read_bytes())
    ok('sw.js at the root is the worker this source builds, written beside the page wherever it goes (0.1.67)',
       a.returncode == 0 and (ROOT / 'sw.js').exists() and (ROOT / 'sw.js').read_bytes() == (tmp / 'sw.js').read_bytes()
       and (copy / 'sw.js').read_bytes() == (tmp / 'sw.js').read_bytes())

    # applying an archive brings a folder back to it, keeping local test data
    (copy / 'build.py').write_text('changed locally\n', encoding='utf-8')
    (copy / 'src' / 'js' / '99-stray.js').write_text('// a file the archive no longer has\n', encoding='utf-8')
    (copy / 'tests' / 'data').mkdir(parents=True, exist_ok=True)
    (copy / 'tests' / 'data' / 'keep.txt').write_text('local\n', encoding='utf-8')
    r = py(['tools/pack.py', '--apply', str(archive), '--dry-run'], copy)
    ok('a dry run lists the changes and touches nothing', r.returncode == 0 and 'write  build.py' in r.stdout
       and 'remove src/js/99-stray.js' in r.stdout and (copy / 'build.py').read_text(encoding='utf-8') == 'changed locally\n')
    r = py(['tools/pack.py', '--apply', str(archive)], copy)
    ok('--apply restores changed files and removes stray ones', r.returncode == 0
       and (copy / 'build.py').read_bytes() == (ROOT / 'build.py').read_bytes() and not (copy / 'src' / 'js' / '99-stray.js').exists())
    ok('--apply keeps local test data', (copy / 'tests' / 'data' / 'keep.txt').exists())

    # an older archive is refused, so newer work is never overwritten by mistake
    old = tmp / 'old.zip'
    with zipfile.ZipFile(old, 'w') as z:
        z.writestr('nc/src/VERSION', '0.0.1\n')
        z.writestr('nc/build.py', 'old\n')
    r = py(['tools/pack.py', '--apply', str(old)], copy)
    ok('an older archive is refused and nothing changes', r.returncode != 0 and 'older' in (r.stdout + r.stderr)
       and (copy / 'build.py').read_bytes() == (ROOT / 'build.py').read_bytes())
    bad = tmp / 'bad.zip'
    with zipfile.ZipFile(bad, 'w') as z:
        z.writestr('nc/src/VERSION', '9.9.9\n')
        z.writestr('nc/../escape.txt', 'no\n')
    r = py(['tools/pack.py', '--apply', str(bad)], copy)
    ok('an archive with paths outside the folder is refused', r.returncode != 0 and not (away / 'escape.txt').exists())

print('no console errors (this pass has no browser)')
