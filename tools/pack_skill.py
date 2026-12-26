"""Packs the city's skill into the file claude.ai takes, and refuses one claude.ai would turn down.

    python3 tools/pack_skill.py             write nullovation-city.skill into AI-nullovation-city/, one folder up
    python3 tools/pack_skill.py <folder>    write it into another folder
    python3 tools/pack_skill.py --check     only check it against the rules

The rules are the ones Anthropic's own skill-creator checks before an upload: only the header keys it knows, a name of
at most 64 characters, a description of at most 1,024 with no angle brackets, a compatibility line of at most 500, and
one SKILL.md. tests/test17_source.py checks them too, so a header that grew too long fails there first.
On Windows, use `python` for `python3`."""
import pathlib, re, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]          # the source folder: this script sits in tools/
SKILL = ROOT / '.claude' / 'skills' / 'nullovation-city'
OUT = ROOT.parent / 'AI-nullovation-city'                    # where Abdurrahman uploads it from
KEYS = {'name', 'description', 'license', 'allowed-tools', 'metadata', 'compatibility'}
LIMITS = {'name': 64, 'description': 1024, 'compatibility': 500}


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


def pack(folder=SKILL, dest=OUT):
    """Writes the package: the skill's folder at its top, its text files with LF line ends."""
    folder, dest = pathlib.Path(folder), pathlib.Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / f'{folder.name}.skill'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in files(folder):
            data = p.read_bytes()
            if p.suffix in ('.md', '.json', '.py'):
                data = data.replace(b'\r\n', b'\n')
            z.writestr(zipfile.ZipInfo.from_file(p, f'{folder.name}/{p.relative_to(folder).as_posix()}'), data, zipfile.ZIP_DEFLATED)
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    wrong = problems()
    if wrong:
        sys.exit('Not packed, claude.ai would turn it down:\n' + '\n'.join(f'- {w}' for w in wrong))
    head = header((SKILL / 'SKILL.md').read_text(encoding='utf-8'))
    print('ready for claude.ai: ' + ', '.join(f'{k} {len(head.get(k, ""))} of {most}' for k, most in LIMITS.items()))
    if args != ['--check']:
        out = pack(dest=args[0] if args else OUT)
        print(f'packed {len(files(SKILL))} files into {out}')
