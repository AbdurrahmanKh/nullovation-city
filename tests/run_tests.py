"""Builds the tool, runs the test passes side by side, and prints one line per pass.

    python3 tests/run_tests.py                   build, then every pass
    python3 tests/run_tests.py test9 test16      build, then just these passes (by number, or the full name)
    python3 tests/run_tests.py --changed         build, then the passes the changes since the last full run that passed
                                                 touch, or every pass when the changes reach wide; it says which and why
    python3 tests/run_tests.py --no-build ...    skip the build
    python3 tests/run_tests.py -j 1 ...          one pass at a time, in order (-j 4: four at a time)

Passes run side by side, 8 at a time on a machine with 16 threads or more (half its threads on a smaller one), the
longest first by their last run. A pass listed in SOLO runs alone after the rest, for one the others' load would upset. Each pass's full output goes to tests/data/logs/<pass>.log. The exit code
is 0 only when every pass ran to its end with no FAIL line and no console errors. On Windows, use `python` in place of
`python3`.

--changed compares every file the passes read with the same file at the last full run that passed (kept in
tests/data/green.json), and runs the passes for each changed file, test17, and every pass that failed when it last ran.
It runs every pass instead when a core file changed (CORE), when a changed file in src/ has no pass found for it, when
half the passes or more would run anyway, or when no full run has passed on this copy yet. A module's passes are the
ones whose code names its functions and objects or the elements only it and at most one other module use; COVERS adds
the passes for files no pass names."""
import concurrent.futures, hashlib, json, os, pathlib, re, subprocess, sys, threading, time

TESTS = pathlib.Path(__file__).resolve().parent
ROOT = TESTS.parent                                              # the source folder
PASSES = ['test02_map', 'test04_seed_data', 'test05_bubble_art', 'test06_generics', 'test07_project_view',
          'test08_bubble_tasks', 'test09_urgency', 'test10_sidebar', 'test11_load_plan', 'test12_folder_links',
          'test13_traffic', 'test14_data_file', 'test15_notes_milestones', 'test16_dropups', 'test17_source',
          'test18_open_in_claude', 'test19_street_props', 'test20_settings', 'test21_city_settings', 'test22_edit_city',
          'test23_links', 'test24_claude_work', 'test25_garbage', 'test26_garbage_man', 'test27_tasks_map',
          'test28_repeats', 'test29_reports', 'test30_inspector', 'test31_celebrations', 'test32_ghosts',
          'test33_archive', 'test34_leaders', 'test35_all_tasks', 'test36_notes_tasks', 'test37_task_rounds',
          'test38_quick_add', 'test39_leader_lines', 'test40_leader_news', 'test41_leaders_alive', 'test42_app',
          'test43_claude_report', 'test44_leader_bubbles', 'test45_claude_notes', 'test46_sync', 'test47_phone',
          'test48_shifts', 'test49_sound', 'test50_voices', 'test51_frame_rate', 'test52_general_ux', 'test53_t3',
          'test54_claude_background', 'test55_t3_threads', 'test56_hold', 'test57_thoughts', 'test58_watcher',
          'test59_talk', 'test60_one_report', 'test61_one_card', 'test62_check_t3', 'test63_settle', 'test64_night',
          'test65_round_done', 'test66_t3_at_work', 'test67_t3_link', 'test68_main_box',
          'test69_light_city', 'test70_council', 'test71_first_visit', 'test72_find_building', 'test73_plant', 'test74_add_tick', 'test75_edit_task', 'test76_claude_t3', 'test77_review_update', 'test78_answer_round', 'test79_leaders_reports', 'test80_settings', 'test81_links_wheel', 'test82_load_plan_ux', 'test83_archive_talk', 'test84_across_city', 'test85_looks_map', 'test86_looks_settings', 'test87_brief_hold_focus', 'test88_looks_across', 'test89_building_sleep', 'test90_art_style', 'test91_need_round', 'test92_marquee', 'test93_rest_style', 'test94_repeat_copies', 'test95_messages_stay', 'test96_description', 'test97_attack', 'test98_attack_helper', 'test99_commit_push', 'test100_walkers', 'test101_t3_models', 'test102_attack_experience', 'test103_talk', 'test104_line_pace', 'test105_storage', 'test106_claude_usage', 'test107_claude_at_work', 'test108_attack_moves', 'test109_let_go_helper', 'test110_let_go', 'test111_try_early_helper', 'test112_try_early', 'test113_analyze', 'test114_attack_models_helper', 'test115_extra_review_helper', 'test116_extra_review', 'test117_several_helper', 'test118_several_attacks',
          'test119_read_first_helper', 'test120_read_first', 'test123_street_lamps', 'test124_lanterns', 'test126_parade', 'test129_hand_commit', 'test130_needs_mock', 'test131_push_rocket', 'test132_card_arrows', 'test133_own_conversation',
          'test134_analyze_lock', 'test136_attack_waves', 'test137_attack_intention', 'test139_setups', 'test140_working_card',
          'test141_leader_panel', 'test142_conversations', 'test143_attack_methodical', 'test144_leader_commands', 'test145_later_round',
          'test146_pictures', 'test147_files_helper', 'test148_cafe', 'test149_cafe_helper']
# Passes that cannot share the machine, run alone after the rest. None at 0.2.12: test13 (cars against seconds) and
# test49 (sounds in windows of seconds), which measure time as it passes, held up beside eight others.
SOLO = []
JOBS = min(8, max(1, (os.cpu_count() or 2) // 2))
ENV = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')    # Arabic text reads and prints on Windows too
LOGS = TESTS / 'data' / 'logs'
RUNS = TESTS / 'data' / 'runs.json'      # each pass's time when it last ran, and the passes that failed when they last ran
GREEN = TESTS / 'data' / 'green.json'    # every file the passes read, as it was at the last full run that passed

# --changed: the files most passes or every page load rest on. A change to one runs every pass.
CORE = {'src/js/00-util.js', 'src/js/10-store.js', 'src/js/20-model.js', 'src/js/35-gif.js', 'src/js/40-map.js',
        'src/js/60-fullview.js', 'src/js/90-boot.js', 'src/style.css', 'src/body.html', 'build.py', 'tests/testkit.py'}
CORE_DIRS = ('src/fonts/',)                                      # the type every line of the page is set in
# The passes for files no pass's code names, by path, or by folder when it ends with a slash. For a module, added to
# the passes found for it.
COVERS = [
    ('src/js/05-prosemirror.js', (96, 52, 38)),                         # the editor a description is written in (0.3.34)
    ('src/js/19-markdown.js', (96, 52, 33)),                            # a description read as Markdown and written back
    ('src/js/58-desc.js', (96, 52, 38, 46, 47)),                         # the description's box and its full view
    ('src/js/34-artmore.js', (90, 93)),                                  # the rest of the city in the new art: drawn by every map pass
    ('src/js/36-walkart.js', (100, 13)),                                 # the walkers' art: the critters, the crew and the leaders (1.0.11)
    ('src/js/46-cafe.js', (148, 13)),                                    # the Nullovation Cafe: its breaks, its card and its talks
    ('src/js/46-locals.js', (148, 13)),                                  # the leaders living in the city, stepped with the street
    ('src/js/42-lamps.js', (123,)),                                     # the street lamps, drawn by every map pass
    ('src/js/46-parade.js', (126, 13)),                                  # Saturday's parade, down the traffic's front avenue
    ('src/js/41-marquee.js', (6, 7, 64, 92)),                           # the signs: drawn on the map, in the Building panel, at night
    ('src/js/69-setups.js', (139, 62)),                                  # an old setup: under the logo, and Proxima's word
    ('src/js/69-inbox.js', (24, 37, 43, 44, 45, 60, 61, 62, 65, 67, 68, 99, 113, 129)),   # they write change files into the inbox
    ('src/VERSION', (14, 15, 16, 17)),                                   # the version under the logo, the changelog
    ('src/buildings/', (2, 4, 5, 6, 11, 17, 19, 25, 51, 64)),            # the buildings, parks and props, decoded and drawn
    ('src/portraits/', (17, 26, 30, 34, 38, 39, 40, 41, 44, 46)),        # the faces, pixel for pixel
    ('src/app/', (17, 42)),
    ('src/setup/nullovation-claude-status.py', (24, 54, 56, 57, 62, 67, 139)),
    ('src/js/75-attack.js', (97, 102, 108, 110, 112, 113, 116)),                     # the Attack popup (1.0.0)
    ('src/setup/nullovation-t3-links.py', (53, 55, 56, 58, 59, 63, 65, 98, 101, 106, 109, 111, 114, 115, 119, 129, 139, 141, 142, 149)),
    ('tests/fake_t3.py', (142, 149)),                                       # the T3 held in memory
    ('src/js/46-airship.js', (106,)), ('src/js/71-usage.js', (106,)), ('src/air/', (106, 17)),   # how much of Claude is used (1.0.18)
    ('src/setup/nullovation-folder-links.ps1', (12,)),
    ('.claude/skills/', (11, 17, 43, 45, 113, 119, 130, 149)),
]
# the files the passes read; a change anywhere else is not theirs to check
WATCHED = ['src', 'docs', 'tools', '.claude/skills', 'tests/*.py', 'art/**/*.py', 'art/**/*.md',
           'build.py', 'CHANGELOG.md', 'CLAUDE.md', 'README.md', 'requirements.txt', '.gitignore', '.nojekyll']


def run(args, timeout=None):
    return subprocess.run([sys.executable, *args], cwd=ROOT, env=ENV, capture_output=True, text=True,
                          encoding='utf-8', errors='replace', timeout=timeout)


def find(arg):
    """A pass by its full name or its number: test09_urgency, test09, test9 and 9 all name the same pass."""
    m = re.fullmatch(r'(?:test)?0*(\d+)(?:_\w*)?(?:\.py)?', str(arg))
    hits = [p for p in PASSES if p == arg or (m and int(re.match(r'test(\d+)', p).group(1)) == int(m.group(1)))]   # test100 is 100, not 10
    return hits[0] if len(hits) == 1 else None


def load(path, empty):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return empty


# ---------- what changed, and which passes it needs ----------

def fingerprint():
    """Every watched file, by its path from the source folder, with a hash of what it holds."""
    files = set()
    for w in WATCHED:
        if any(c in w for c in '*?'):
            files.update(ROOT.glob(w))
        elif (ROOT / w).is_dir():
            files.update(p for p in (ROOT / w).rglob('*'))
        else:
            files.add(ROOT / w)
    return {p.relative_to(ROOT).as_posix(): hashlib.sha1(p.read_bytes()).hexdigest() for p in sorted(files)
            if p.is_file() and '__pycache__' not in p.parts}


class Modules:
    """Which passes use each module in src/js: those whose code names one of its functions or objects, or an element
    only it and at most one other module use (an element many modules use names none of them)."""
    def __init__(self):
        self.code = {p.stem: p.read_text(encoding='utf-8') for p in (TESTS).glob('test[0-9]*.py') if p.stem in PASSES}
        self.js = {p.name: p.read_text(encoding='utf-8') for p in (ROOT / 'src' / 'js').glob('*.js')}
        self.ids = {m: self.ids_of(js) for m, js in self.js.items()}
        self.users = {}
        for m, ids in self.ids.items():
            for i in ids:
                self.users.setdefault(i, set()).add(m)

    @staticmethod
    def names_of(js):
        names = set(re.findall(r'^(?:async\s+)?(?:const|let|var|function\*?|class)\s+([A-Za-z_$][\w$]*)', js, re.M))
        return {n for n in names if len(n) >= 4 or n[0].isupper()}     # short lower-case names would match anything

    @staticmethod
    def ids_of(js):
        ids = set(re.findall(r"""getElementById\(\s*['"]([\w-]+)['"]""", js))
        ids |= set(re.findall(r"""['"`][^'"`\n]*?#([A-Za-z][\w-]+)""", js))
        ids |= set(re.findall(r"""\bid\s*[=:]\s*\\?['"]([A-Za-z][\w-]+)""", js))
        ids |= set(re.findall(r"""id=\\?["']([A-Za-z][\w-]+)""", js))
        return ids

    def passes(self, module):
        js = self.js.get(module, '')
        names = self.names_of(js)
        ids = {i for i in self.ids.get(module, ()) if len(self.users.get(i, ())) <= 2}
        name_re = [re.compile(r'(?<![\w$.])' + re.escape(n) + r'(?![\w$])') for n in names]
        id_re = [re.compile('#' + re.escape(i) + r'(?![\w-])') for i in ids]
        return {t for t, code in self.code.items() if any(r.search(code) for r in name_re + id_re)}


def covers(path):
    hit = [nums for prefix, nums in COVERS if path == prefix or (prefix.endswith('/') and path.startswith(prefix))]
    return {find(n) for n in hit[0]} if hit else set()


def passes_for(path, gone, modules):
    """The passes a changed file needs and why, or None for every pass."""
    if path in CORE or path.startswith(CORE_DIRS):
        return None, 'a core file, so every pass'
    m = re.fullmatch(r'tests/(test\d+_\w+)\.py', path)
    if m:
        return ({m.group(1)}, 'its own pass') if m.group(1) in PASSES else (set(), 'not in PASSES, so no pass')
    if path.startswith('src/js/'):
        if gone:
            return None, 'taken out, so every pass'
        found = modules.passes(path[len('src/js/'):]) | covers(path)
        return (found, 'the passes that use it') if found else (None, 'no pass found for it, so every pass')
    found = covers(path)
    if found:
        return found, 'the passes that read it'
    if path.startswith('src/'):
        return None, 'no pass found for it, so every pass'
    return {'test17_source'}, 'test17 checks it'


def assess(green, now, failing):
    """The passes --changed runs, or None for every pass, printing what changed and why."""
    if not green:
        print('--changed: no full run has passed on this copy yet, so every pass.')
        return None
    old = green['files']
    changed = sorted(set(old) ^ set(now) | {f for f in set(old) & set(now) if old[f] != now[f]})
    print(f"--changed: since the last full run that passed ({green.get('version', '?')}, {green.get('at', '?')}): "
          + (f'{len(changed)} changed file{"s" if len(changed) != 1 else ""}' if changed else 'nothing changed'))
    modules, chosen, every = Modules(), set(), False
    for f in changed:
        found, why = passes_for(f, f not in now, modules)
        every |= found is None
        chosen |= found or set()
        shown = ' '.join(sorted(p.split('_')[0] for p in found)) if found else ''
        print(f'  {f}{" (taken out)" if f not in now else ""}: {why}' + (f': {shown}' if shown else ''))
    failing = [t for t in failing if t in PASSES]
    if failing:
        print('  failed when they last ran: ' + ' '.join(sorted(t.split('_')[0] for t in failing)))
    if every:
        return None
    chosen |= set(failing)
    if changed:
        chosen.add('test17_source')
    if 2 * len(chosen) >= len(PASSES):
        print(f'  {len(chosen)} of {len(PASSES)} passes, half or more, so every pass.')
        return None
    return [t for t in PASSES if t in chosen]


# ---------- running ----------

def run_pass(t):
    start = time.time()
    try:
        r = run(['tests/' + t + '.py'], timeout=900)
        out, stopped = r.stdout + r.stderr, r.returncode != 0
    except subprocess.TimeoutExpired as e:
        text = lambda b: (b.decode('utf-8', 'replace') if isinstance(b, bytes) else b) or ''
        out, stopped = text(e.stdout) + text(e.stderr) + '\nstopped after 900 s', True
    (LOGS / (t + '.log')).write_text(out, encoding='utf-8')
    return t, out, stopped, time.time() - start


def main(argv):
    jobs, asked, flags, args = JOBS, [], set(), list(argv)
    while args:
        a = args.pop(0)
        if a in ('--no-build', '--changed'):
            flags.add(a)
        elif re.fullmatch(r'-j\d+', a) or a == '-j':
            n = a[2:] or (args.pop(0) if args else '')
            if not n.isdigit() or int(n) < 1:
                sys.exit('-j takes how many passes run at once, such as -j 4.')
            jobs = int(n)
        else:
            asked.append(a)
    unknown = [a for a in asked if not find(a)]
    if unknown:
        sys.exit('Unknown pass: ' + ', '.join(unknown) + '. The passes are: ' + ' '.join(PASSES))
    runs = load(RUNS, {})
    times, failing = runs.get('times', {}), set(runs.get('failing', []))
    now = fingerprint()                  # before the build, so an edit made while the passes run counts next time
    chosen = [find(a) for a in asked]
    if '--changed' in flags:
        picked = assess(load(GREEN, None), now, failing)
        picked = PASSES if picked is None else picked
        chosen = [t for t in PASSES if t in picked or t in chosen]
        if not chosen:
            print('Nothing to run.')
            sys.exit(0)
    chosen = chosen or PASSES
    if '--no-build' not in flags:
        r = run(['build.py'])
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            sys.exit(1)
    r = run(['-c', 'import sys; sys.path.insert(0, "tests"); import testkit; testkit.draw_fixtures()'])
    if r.returncode:                     # drawn before passes run side by side, so two never draw one file at once
        sys.exit('Could not draw the test files:\n' + (r.stdout + r.stderr).strip())
    LOGS.mkdir(parents=True, exist_ok=True)

    alone = [t for t in chosen if t in SOLO] if jobs > 1 else []
    together = sorted((t for t in chosen if t not in alone), key=lambda t: -times.get(t, 30)) if jobs > 1 else chosen
    print(f'{len(chosen)} pass{"es" if len(chosen) != 1 else ""}, {min(jobs, len(together)) or 1} at a time'
          + (f'; {", ".join(alone)} alone after the rest' if alone and together else '') + '.')
    start, lock = time.time(), threading.Lock()
    passed = failed = 0
    problems = []

    def report(result):
        nonlocal passed, failed
        t, out, stopped, took = result
        lines = out.splitlines()
        p, f = sum(l.startswith('PASS') for l in lines), sum(l.startswith('FAIL') for l in lines)
        console = not stopped and 'no console errors' not in out
        note = ', stopped with an error' if stopped else ', console errors' if console else ''
        with lock:
            passed, failed = passed + p, failed + f
            times[t] = round(took, 1)
            print(f'{t}: {p} pass, {f} fail{note} ({took:.0f} s)')
            for l in lines:
                if l.startswith('FAIL'):
                    print('  ' + l)
            if stopped:
                for l in [l for l in lines if l.strip()][-3:]:
                    print('  | ' + l)
            sys.stdout.flush()
            if f or stopped or console:
                problems.append(t)
                failing.add(t)
            else:
                failing.discard(t)

    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        for fut in concurrent.futures.as_completed([pool.submit(run_pass, t) for t in together]):
            report(fut.result())
    for t in alone:
        report(run_pass(t))

    took = time.time() - start
    RUNS.write_text(json.dumps({'times': times, 'failing': sorted(failing)}, indent=1), encoding='utf-8')
    if set(chosen) == set(PASSES) and not problems:
        GREEN.write_text(json.dumps({'version': (ROOT / 'src' / 'VERSION').read_text(encoding='utf-8').strip(),
                                     'at': time.strftime('%Y-%m-%d %H:%M'), 'files': now}, indent=0), encoding='utf-8')
    problems = [t for t in PASSES if t in problems]
    print(f'{len(chosen)} passes, {passed} checks passed, {failed} failed, in {took // 60:.0f} min {took % 60:.0f} s'
          + ('. Look at: ' + ' '.join(problems) + ' (logs in tests/data/logs)' if problems else ''))
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
