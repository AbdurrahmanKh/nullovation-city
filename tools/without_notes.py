"""A setup without its notes (T3 Script Size, Round 1, A1 and A1a): what build.py puts in the page.

The Python setups in src/setup carry notes for whoever works on them: comments, and the texts under each function. They
were a quarter of the T3 setup's 367 KB, and a PC needs none of them to run it. So the page hands out a copy without:

    without_notes(source, name)     the same code, its notes left out

- Every line stays where it was, a note's line left empty, so an error names the line it has in src/setup.
- The text at the top keeps what the setup is and how it is run: its first two parts, and each part naming the file,
  which is what --help prints.
- The code is compared with the source's before it is handed back: a copy that is not the same code stops the build."""
import ast, io, tokenize

LEFT_OUT = 'The notes for whoever works on this script are left out of this copy. They are in the source, in src/setup.'
HAS_NOTE = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def note_of(node):
    """The text under a module, a class or a function, as the piece of code it is, or None."""
    return node.body[0] if isinstance(node, HAS_NOTE) and ast.get_docstring(node, clean=False) is not None else None


def same_code(tree):
    """A tree as text, its notes left out: two scripts that run the same read the same."""
    for node in ast.walk(tree):
        if note_of(node):
            node.body = node.body[1:] or [ast.Pass()]
    return ast.dump(tree)


def header(text, name, lines):
    """The text at the top, shortened, on as many lines as it had; None when it is too short to shorten."""
    parts = text.strip('\n').split('\n\n')
    kept = '\n\n'.join([p for i, p in enumerate(parts) if i < 2 or name in p] + [LEFT_OUT])
    quoted = '"""' + kept.replace('\\', '\\\\').replace('"""', '\\"\\"\\"') + '\n"""'
    spare = lines - 1 - quoted.count('\n')
    return quoted + '\n' * spare if spare >= 0 else None


def without_notes(source, name):
    tree = ast.parse(source)
    rows = source.encode('utf-8').split(b'\n')              # ast counts a place in a line in bytes
    for node in ast.walk(tree):
        note = note_of(node)
        if not note:
            continue
        first, last = note.lineno - 1, note.end_lineno - 1
        before, after = rows[first][:note.col_offset], rows[last][note.end_col_offset:]
        if isinstance(node, ast.Module):
            short = header(note.value.value, name, last - first + 1)
            if short is None:
                continue
            put = short.encode('utf-8')
        else:
            put = b'pass' if len(node.body) == 1 else b''   # something has to stand there
            if not put and after.lstrip().startswith(b';'):   # more code on the same line
                after = after.lstrip()[1:].lstrip()
        new = (before + put).split(b'\n')
        new += [b''] * (last - first + 1 - len(new))
        new[-1] += after
        rows[first:last + 1] = [r if r.strip() else b'' for r in new]
    text = b'\n'.join(rows).decode('utf-8')
    rows = text.split('\n')
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type == tokenize.COMMENT:
            rows[t.start[0] - 1] = rows[t.start[0] - 1][:t.start[1]].rstrip()
    out = '\n'.join(rows)
    if same_code(ast.parse(out)) != same_code(tree):
        raise ValueError(name + ' without its notes is not the same code any more')
    return out
