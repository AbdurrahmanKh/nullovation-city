"""Packs the city's skill into the file claude.ai takes, and refuses one claude.ai would turn down.

    python3 tools/pack_skill.py             write nullovation-city.skill into AI-nullovation-city/, one folder up
    python3 tools/pack_skill.py <folder>    write it into another folder
    python3 tools/pack_skill.py --check     only check it against the rules
    python3 tools/pack_skill.py --plugin <folder>
                                            lay it out in a folder as the plugin claude.ai keeps, for Claude Code's
                                            SavePlugin tool

The rules are the ones Anthropic's own skill-creator checks before an upload: only the header keys it knows, a name of
at most 64 characters, a description of at most 1,024 with no angle brackets, a compatibility line of at most 500, and
one SKILL.md. The plugin around it has a description of its own, at most 500: it is the short one in
.claude-plugin/marketplace.json, never the skill's. tests/test17_source.py checks them all too, so one that grew too
long fails there first.
On Windows, use `python` for `python3`."""
import json, pathlib, re, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]          # the source folder: this script sits in tools/
SKILL = ROOT / '.claude' / 'skills' / 'nullovation-city'
MARKET = ROOT / '.claude-plugin' / 'marketplace.json'         # the plugin, as claude.ai takes it from this repository
OUT = ROOT.parent / 'AI-nullovation-city'                    # where Abdurrahman uploads it from
KEYS = {'name', 'description', 'license', 'allowed-tools', 'metadata', 'compatibility'}
LIMITS = {'name': 64, 'description': 1024, 'compatibility': 500}
PLUGIN_MOST = 500                                            # a plugin's own description, half of what a skill's may be


def header(text):
    """The header's own keys, each with its value on its line; a key with lines under it, as metadata, reads as ''."""
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    return dict((k, v.strip()) for k, v in re.findall(r'^([\w-]+):(.*)$', m.group(1), re.M)) if m else {}


def files(folder):
    return [p for p in sorted(folder.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc']


def problems(folder=SKILL):
    """What claude.ai would turn the skill down for, in words; none when it is ready to upload."""
    folder = pathlib.Path(folder)
    if not (folder / 'SKILL.md').exists():
        return ['there is no SKILL.md']
    head = header((folder / 'SKILL.md').read_text(encoding='utf-8'))
    if not head:
        return ['SKILL.md has no header between two --- lines']
    found = [f'{k} is not a key claude.ai knows' for k in sorted(set(head) - KEYS)]
    found += [f'the header has no {k}' for k in ('name', 'description') if not head.get(k)]
    for k, most in LIMITS.items():
        v = head.get(k, '')
        if len(v) > most:
            found.append(f'{k} is {len(v)} characters, {len(v) - most} over the {most} claude.ai takes')
        if v[:1] in ('|', '>') or (v[:1] not in ('"', "'") and re.search(r': | #', v)):
            found.append(f'{k} would not read as one line of YAML')
    if head.get('name') and not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', head['name']):
        found.append('name takes only small letters, digits and single hyphens')
    if re.search('[<>]', head.get('description', '')):
        found.append('description cannot hold < or >')
    if sum(p.name == 'SKILL.md' for p in files(folder)) > 1:
        found.append('it holds more than one SKILL.md')
    return found


def about(market=MARKET):
    """The plugin's own description, kept once, in the marketplace file."""
    return json.loads(pathlib.Path(market).read_text(encoding='utf-8'))['plugins'][0].get('description', '')


def plugin_problems(market=MARKET):
    """What claude.ai would turn the plugin around the skill down for, in words."""
    n = len(about(market))
    if not n:
        return ['the plugin has no description, in .claude-plugin/marketplace.json']
    return [f'the plugin\'s description is {n} characters, {n - PLUGIN_MOST} over the {PLUGIN_MOST} claude.ai takes'] if n > PLUGIN_MOST else []


def content(p):
    """A file as it goes up: a text file with LF line ends."""
    data = p.read_bytes()
    return data.replace(b'\r\n', b'\n') if p.suffix in ('.md', '.json', '.py') else data


def plugin(dest, folder=SKILL):
    """The skill as a plugin of its own name, the shape claude.ai keeps an uploaded one in; returns the plugin's folder."""
    folder = pathlib.Path(folder)
    out = pathlib.Path(dest).resolve() / folder.name
    if out.exists():
        sys.exit(f'{out} is there already: name a new folder.')
    head = header((folder / 'SKILL.md').read_text(encoding='utf-8'))
    (out / '.claude-plugin').mkdir(parents=True)
    (out / '.claude-plugin' / 'plugin.json').write_text(json.dumps({'name': head['name'], 'description': about()}, indent=2) + '\n', encoding='utf-8')
    for p in files(folder):
        to = out / 'skills' / folder.name / p.relative_to(folder)
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(content(p))
    return out


def pack(folder=SKILL, dest=OUT):
    """Writes the package: the skill's folder at its top, its text files with LF line ends."""
    folder, dest = pathlib.Path(folder), pathlib.Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / f'{folder.name}.skill'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in files(folder):
            z.writestr(zipfile.ZipInfo.from_file(p, f'{folder.name}/{p.relative_to(folder).as_posix()}'), content(p), zipfile.ZIP_DEFLATED)
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    wrong = problems() + plugin_problems()
    if wrong:
        sys.exit('Not packed, claude.ai would turn it down:\n' + '\n'.join(f'- {w}' for w in wrong))
    head = header((SKILL / 'SKILL.md').read_text(encoding='utf-8'))
    print('ready for claude.ai: ' + ', '.join(f'{k} {len(head.get(k, ""))} of {most}' for k, most in LIMITS.items()) + f', the plugin\'s description {len(about())} of {PLUGIN_MOST}')
    if args[:1] == ['--plugin']:
        if len(args) != 2:
            sys.exit('Name the folder to write the plugin into: --plugin <folder>')
        version = re.search(r'^  version: "([\d.]+)"$', (SKILL / 'SKILL.md').read_text(encoding='utf-8'), re.M).group(1)
        print(f'version {version}, as a plugin in {plugin(args[1])}')
    elif args != ['--check']:
        out = pack(dest=args[0] if args else OUT)
        print(f'packed {len(files(SKILL))} files into {out}')
