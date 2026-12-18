"""Bundles the parts of ProseMirror in entry.js into src/js/05-prosemirror.js, as the global PM.

    python tools/prosemirror/build.py <folder with node_modules>

The folder is one outside the repo where the packages were installed (README.md beside this file). esbuild escapes
every character outside ASCII, so no em or en dash reaches the page.
"""
import json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / 'src' / 'js' / '05-prosemirror.js'
PACKAGES = ['prosemirror-model', 'prosemirror-state', 'prosemirror-view', 'prosemirror-transform', 'prosemirror-inputrules',
            'prosemirror-keymap', 'prosemirror-history', 'prosemirror-commands', 'prosemirror-schema-list', 'prosemirror-tables',
            'orderedmap', 'rope-sequence', 'w3c-keyname']

LICENCE = """Copyright (C) 2015-2017 by Marijn Haverbeke <marijn@haverbeke.berlin> and others

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE."""


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    mods = pathlib.Path(sys.argv[1]).resolve() / 'node_modules'
    versions = []
    for p in PACKAGES:
        meta = json.loads((mods / p / 'package.json').read_text(encoding='utf-8'))
        versions.append(f"{p} {meta['version']}")
    exe = next((mods / '@esbuild').glob('*/esbuild.exe'), None) or next((mods / '@esbuild').glob('*/bin/esbuild'), None)
    if not exe:
        sys.exit('esbuild is not installed in ' + str(mods.parent))
    run = subprocess.run([str(exe), str(HERE / 'entry.js'), '--bundle', '--minify', '--format=iife', '--global-name=PM',
                          '--charset=ascii', '--legal-comments=none', '--log-level=error'],
                         capture_output=True, text=True, encoding='utf-8', env={'NODE_PATH': str(mods), 'PATH': ''})
    if run.returncode:
        sys.exit(run.stderr)
    head = ('/* ProseMirror, the editing engine a task\'s description is written with (0.3.34). Bundled by\n'
            '   tools/prosemirror/build.py from ' + ', '.join(versions) + '.\n\n' + LICENCE + ' */\n')
    OUT.write_text(head + run.stdout.strip() + '\n', encoding='utf-8', newline='\n')
    print(f'wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)')


if __name__ == '__main__':
    main()
