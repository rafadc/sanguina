"""test_gate.py: what test/gate.py calls worse, its table and how it ends, with false engines that draw nothing."""
import argparse, array, base64, concurrent.futures, contextlib, io, json, os, signal, subprocess, sys, tempfile, time, zlib
import gate

pack = lambda *levels: base64.b64encode(zlib.compress(array.array('H', [round(v * 100) for v in levels]).tobytes())).decode()
base = dict(cpu=1., wall=.5, mb=100, end='', partial=False, blank=False, far=(.25, pack(2, 2, 30, 30)))
new = lambda **k: {**base, **k}

assert not gate.worse(base, base)
assert not gate.worse(base, new(cpu=2.9, wall=1.4, mb=199)), 'within the limits'
assert not gate.worse(new(cpu=.01), new(cpu=.4)), 'many times nothing is nothing'
assert gate.worse(base, new(cpu=3.1)) and gate.worse(base, new(wall=1.6)) and gate.worse(base, new(mb=201))
assert gate.worse(base, new(partial=True)) and gate.worse(base, new(blank=True)) and gate.worse(base, new(end='stops with 101'))
assert not gate.worse(new(partial=True), new(partial=True)), 'main does not do it either'
assert gate.worse(base, new(far=(.31, base['far'][1]))) and not gate.worse(base, new(far=(.3, base['far'][1])))
assert gate.worse(base, new(far=(.2, pack(8, 2, 20, 20)))), 'a square gets worse while the page and its worst square get better'
assert gate.worse(new(far=(0, '')), new(far=(255, ''))) == ['wrong']
assert gate.partly(base, new(far=(.2, pack(2, 2, 3, 30)))) and not gate.partly(base, new(far=(.2, pack(2, 2, 3, 3)))) and not gate.partly(base, base)
assert gate.least(base, new(cpu=.5, partial=True))['cpu'] == .5 and not gate.least(base, new(partial=True))['partial']

assert gate.least(base, new(mb=300), max)['mb'] == 300 and gate.least(base, new(mb=300))['mb'] == 100, 'of main, the most memory'
assert gate.TITLES['large'] == 'hostile files of over 1.9 GB', 'the service that runs the gate for each pull request looks for these words'

# three that do not fit together: the last one waits and is drawn again, and the first one is never stopped
began, gate.ROOM = [], 1000


def draws(exe, t, folder, cap, crowded):
    began.append(t)
    for mb in (100, 300, 450):
        time.sleep(.02)
        if crowded(mb):
            return dict(end='crowded')
    time.sleep(.05)
    return dict(end='', name=t)


real, gate.measure_once = gate.measure_once, draws
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    assert [r['name'] for r in pool.map(lambda t: gate.measure('', t, '', 0), 'abc')] == list('abc')
assert len(began) > 3 and began.count(began[0]) == 1 and not gate.RUNNING, began
gate.measure_once, gate.ROOM = real, 4000

# worse only by the clock: the processor says whether it may be the computer
late = new(cpu=1.1, wall=30.1, partial=True, blank=True, far=(255, ''))
assert gate.waits(base, new(cpu=1.9, wall=9), 30) and gate.waits(base, late, 30) and not gate.waits(base, base, 30)
assert not gate.waits(base, new(cpu=9, wall=9), 30) and not gate.waits(base, {**late, 'cpu': 29}, 30), 'it takes more processor'
assert not gate.waits(base, {**late, 'wall': 9}, 30) and not gate.waits(base, new(wall=9, mb=300), 30) and not gate.waits(base, new(wall=9, end='stops with -11'), 30), 'the clock did not do that'


def turns(mains, changes, spent=0):
    """by_turns with these seconds by the clock, or these ends, the last ones again and again: its answer, in how many turns it was slower, and the order."""
    left, order = {True: list(mains), False: list(changes)}, []

    def draw(main):
        order.append(main)
        x = left[main].pop(0) if len(left[main]) > 1 else left[main][0]
        return new(end=x) if isinstance(x, str) else new(wall=x)
    return *gate.by_turns(draw, base, gate.worse, [spent])[2:4], order


pause, clock, gate.PAUSE, gate.CLOCK = gate.PAUSE, gate.CLOCK, .01, .05
CRASH = 'stops with -11'
assert turns([.5], [.6]) == (False, 0, [True, False]), 'the computer was busy, and is not any more'
assert turns([5, 5, .5], [6, 6, .6])[:2] == (False, 0), 'it was still busy for two turns'
assert turns([5], [6])[0] is None, 'it goes on being busy, for main too'
assert turns([.5], [4]) == (True, 3, [True, False, False, True, True, False]), 'the change is the one that waits'
assert turns([.5, 5, .5], [4, 6, 4])[0] is True, 'and it does not hide behind a busy moment'
assert turns([.5], [4, 4, .6])[:2] == (False, 2), 'slow twice with main quick beside it, and then right'
assert turns([.5], [CRASH, .6])[0] is turns([.5], [4, CRASH, .6])[0] is turns([5, .5], [6, CRASH, .6])[0] is True, 'a crash counts if it is seen once'
assert turns([CRASH], [CRASH])[0] is False, 'main crashes too'
assert turns([5], [6], 1)[2] == [True, False] and turns([.5], [4], 1)[0] is True, 'no time is left: one more turn, or those that tell that it is slower'

# of conformance, a page that is wrong in main too, and how far
wrong = lambda off: new(far=(255, ''), off=off)
assert not gate.worse(wrong(1.27), wrong(1.27)) and not gate.worse(wrong(1.27), wrong(1.4)) and not gate.worse(wrong(1.27), new(far=(0, ''), off=.5))
assert gate.worse(wrong(1.27), wrong(1.6)) == ['wrong in main too, and farther: 1.27 -> 1.60 times what the arena allows'] and gate.worse(wrong(1.27), wrong(None)) == ['not drawn']
assert gate.worse(new(far=(0, ''), off=.9), wrong(1.1)) == ['wrong'] and not gate.worse(wrong(None), wrong(3.))
assert gate.least(wrong(3.), wrong(2.))['off'] == gate.least(wrong(None), wrong(2.))['off'] == 2 and gate.least(wrong(2.), new(far=(0, ''), off=.5))['far'] == (0, '')

# what is seen only in some of the drawings is told
right = new(far=(0, ''), off=.5)
assert gate.unsteady(right, right, [wrong(3.), right]) == 'wrong in 1 of 2 drawings, and right in another'
assert gate.unsteady(base, base, [new(partial=True), new(blank=True), base]).count('1 of 3') == 2
assert not gate.unsteady(base, new(blank=True), [new(blank=True)] * 2) and not gate.unsteady(base, base, [new(cpu=9), base])

apart = [new(far=(v, pack(2, 2, 30, 30 + v))) for v in (3., 4., 9.)]       # farther each time, by another figure, and only once in a square too
assert not gate.unsteady(base, apart[0], apart) and not gate.unsteady(base, apart[2], apart)
assert gate.unsteady(base, base, [apart[0], apart[1], base]) == '0.250 -> 3.000 levels from the answer in 2 of 3 drawings, and right in another'

# the cells of a page of JBIG2: more of them that are wrong is farther, and those that are right say nothing
assert gate.cells([.2, .9, 0]) == .9 and gate.cells([.9, 50, 0]) == 50 and gate.cells([50, .9, 50, 30]) == 130

crashed = new(end='stops with -11')
assert gate.worse(base, gate.least(crashed, base)) == gate.worse(base, gate.least(base, crashed)) == ['stops with -11'], 'a crash that comes only sometimes'
assert not gate.least(new(end='does not end'), base)['end']

for kind, *w in gate.listed():
    assert kind == 'everyday' and len(w) > 2 or kind == 'internet' and len(w) > 5 and len(w[4]) == 64, w

for old, now, bad in (('exit 0, 3 pages', 'exit 0, 4 pages', False), ('exit 0, 3 pages', 'exit 0, 2 pages', True), ('exit 0, 3 pages', 'exit 1, no pages', True),
                      ('exit 1, not a PDF', 'exit -11', True), ('exit 1, not a PDF', 'more than 200 s', True), ('exit 1, not a PDF', 'exit 0, 1 pages', False),
                      ('exit -11', 'exit 1, not a PDF', False), ('whole', 'partial', True), ('partial', 'not reached', True), ('partial', 'whole', False)):
    assert gate.ends_worse(old, now) == bad, (old, now)


def told(part, code, said):
    rows, bad, left = [], [], []
    gate.tell(part, code, said, rows, bad, left)
    return rows, bad, left, '\n'.join(gate.table(rows, bad, left, 60))


FACT = '{"kind": "%s", "pages": 2, "cpu": [2, 10], "nearer": 0, "farther": 0, "main_too": [], "unanswered": %s}\n{"seconds": 1}\n'
END = '80 files, 90 pages, 2 differences, in 3 s\n'
rows, _, _, said = told('hostile', 0, '{"kind": "hostile", "name": "a", "why": "", "bad": true, "what": "1.00 -> 9.00 s of processor"}\n' + FACT % ('hostile', '[]'))
assert not rows[0][1] and 'DOES NOT PASS' in said and '1.00 -> 9.00 s' in said
rows, _, _, said = told('cases', 0, (FACT % ('conformance', '[]')).replace('"main_too": []', '"main_too": ["a", "b"]'))
assert rows[0][1] and 'wrong in main too, 2: a, b |' in said and 'Passes, in' in said, said
rows, _, left, said = told('hard', 0, FACT % ('exact', '["infinito 1"]'))
assert rows[0][1] and left and 'Passes, but not complete' in said.splitlines()[-1] and 'infinito 1' in said.splitlines()[-1], said
rows, _, _, said = told('hard', 143, 'heavy: gate-hard PASSED ITS OWN CAP of 1G\n')
assert not rows[0][1] and 'OWN CAP of 1G' in said
assert told('compare', 1, '/x/a.pdf page 1 (0_p1): 3 pixels, by up to 9 of 255\n/x/b.pdf: exit 0, 3 pages -> exit 0, 4 pages\n/x/b.pdf page 2 (1_p2): partial -> whole; 3 pixels, by up to 9 of 255\n' + END)[0][0][1]
rows, bad, _, _ = told('compare', 1, '/x/a.pdf: exit 1, not a PDF -> exit -11\n/x/b.pdf page 2 (1_p2): whole -> partial; 3 pixels, by up to 9 of 255\n' + END)
assert not rows[0][1] and len([b for b in bad if b[1]]) == 2, bad
rows, bad, _, _ = told('compare', 1, '/x/a.pdf page 1 (0_p1): another size\n/x/a.pdf page 2 (0_p2): partial -> whole; only drawn by one\n' + END)
assert rows[0][1] and [b[1:] for b in bad] == [(False, 'a.pdf page 1 (0_p1): another size')], bad
assert not told('compare', 1, '/x/a.pdf page 1 (0_p1): only drawn by one\n' + END)[0][0][1]

# instructions: of two pages of 1000 pixels, with 30 for each pixel in the writing and 1000 for anything else
def count(text=1e6, strips=1e6, each=30, lost=None):
    main = {'text': [1030000, 1000], 'strips': [1030000, 1000], 'empty': [31000, 1000], 'smaller': [16000, 500]}
    now = {'text': [text + each * 1000, 1000], 'strips': [strips + each * 1000, 1000], 'empty': [1000 + each * 1000, 1000], 'smaller': [1000 + each * 500, 500]}
    got = list(gate.counted({n: (main[n], None if n == lost else now[n]) for n in main}))
    return got[0]['row'], [f['what'] for f in got[1:]]


assert count() == ('2 light pages, 2.1 -> 2.1 million (+0.0%); +0.0% without the writing of the drawings, which is 30.0 -> 30.0 for each pixel', [])
assert not count(text=1.03e6)[1] and not count(text=.5e6)[1], 'within the limits, and less'
assert [w.split(':')[0] for w in count(strips=1.06e6)[1]] == ['all the pages together', 'strips']
assert [w.split(':')[0] for w in count(each=80)[1]] == ['all the pages together', 'the writing of the drawings'], 'not each page'
assert count(lost='strips')[1] == ['could not be counted: strips'] and 'not counted' in count(lost='empty')[0]
rows, bad, left, said = told('count', 0, '{"kind": "count", "row": "2 light pages"}\n{"kind": "count", "what": "strips: more"}\n{"seconds": 1}\n')
assert rows == [('count', True, '2 light pages')] and 'it stops nothing:\n- instructions: strips: more' in said and 'Passes, in' in said, said
assert told('count', 1, 'Traceback\nOSError: no network\n')[0] == [('count', True, 'not counted: it did not end (code 1): OSError: no network')], 'it stops nothing either'

# a line that was cut: nobody knows what it said
assert told('count', 1, '{"kind": "count", "ro')[0][0][1] and told('count', 0, '{"kind": "count", "row": "2 light pages"}\n{"kind": "cou')[0] == [('count', True, '2 light pages')]
rows, _, _, said = told('hostile', 0, FACT % ('hostile', '[]') + '{"kind": "hostile", "na')
assert rows[0][1] and not rows[1][1] and 'did not end' in said and 'DOES NOT PASS' in said, said

if sys.platform == 'linux':
    with tempfile.TemporaryDirectory(dir='/var/tmp') as d:
        # a valgrind that hangs, and how its part ends: late in a page, late in all, or stopped. None waits for the other pages, nor leaves a folder
        os.mkdir(f'{d}/bin')
        with open(f'{d}/bin/valgrind', 'w') as f:
            f.write(f'#!/bin/sh\n[ "$1" = --version ] && exec echo valgrind-1\necho x >> {d}/calls; exec sleep 30\n')
        os.chmod(f.name, 0o755)
        code = f"""import sys, types
sys.modules['odd'] = types.SimpleNamespace(write=lambda path, page: open(path, 'w').close())      # the true one needs numpy
import gate, tempfile
gate.DATA, gate.ONE, gate.COUNTING, gate.COUNTED = {d!r}, %s, %s, {{n: gate.COUNTED[n] for n in ('strips', 'empty')}}
make = tempfile.TemporaryDirectory
tempfile.TemporaryDirectory = lambda dir: make(dir={d!r})
gate.count({sys.executable!r}, {sys.executable!r})"""
        for one, all_of, ends, calls in ((.3, 60, 0, 1), (60, 1, 0, 2), (60, 60, 143, 3)):
            p = subprocess.Popen([sys.executable, '-c', code % (one, all_of)], cwd=os.path.dirname(os.path.abspath(__file__)), stdout=subprocess.PIPE, text=True,
                                 env={**os.environ, 'PATH': f'{d}/bin:{os.environ["PATH"]}'})
            if ends:
                while not os.path.exists(f'{d}/calls') or len(open(f'{d}/calls').readlines()) < calls:
                    time.sleep(.02)
                p.terminate()
            said = p.communicate(timeout=20)[0]
            assert p.returncode == ends and ('late after 0 of 3' in said) == (not ends) and len(open(f'{d}/calls').readlines()) == calls, (said, p.returncode)
            assert sorted(os.listdir(d)) == ['bin', 'calls', 'old'], os.listdir(d)

with tempfile.TemporaryDirectory(dir='/var/tmp') as d:      # on a disk, as the PDFs are: what is mapped of one in memory counts as another thing
    def engine(name, text):
        with open(os.path.join(d, name), 'w') as f:
            f.write('#!/bin/sh\n' + text)
        os.chmod(f.name, 0o755)
        return f.name

    def look(old, now):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            gate.look('hostile', old, now, None)
        return [f for f in map(json.loads, out.getvalue().splitlines()) if f.get('bad')]

    def files(seed, n):
        gate.SEED = gate.WRITTEN = seed
        os.makedirs(gate.where('hostile', seed), exist_ok=True)
        for i in range(n):
            with open(gate.where('hostile', seed, f'{i}.pdf'), 'w') as f:
                f.write('x')
    gate.DATA, gate.KINDS = os.path.join(d, 'data'), {**gate.KINDS, 'hostile': {'hostile': 3}}
    # of a file that it cannot read, an engine says so
    good, silent = engine('good', 'echo \'{"paso":"abrir","error":"no pages"}\'; echo x >> %s/drawn; exit 1\n' % d), engine('silent', 'exit 0\n')
    files(1, 0)
    assert [f['what'] for f in look(good, good)] == ['3 of 3'], 'no files'
    files(1, 1)
    assert [f['what'] for f in look(good, good)] == ['2 of 3'], 'some files'
    files(1, 3)
    assert not look(good, good)
    assert len(look(silent, silent)) == 3 and not os.path.exists(gate.book_of(silent, 'hostile')), 'neither draws, and that is not kept'
    assert len(look(good, silent)) == 3
    once = engine('once', f'[ -e $3.was ] || [ -e {d}/was-$(basename $1) ] && exec {good}; touch {d}/was-$(basename $1); kill -SEGV $$\n')
    assert ['stops with -11' in f['what'] for f in look(good, once)] == [True] * 3, 'it crashes only the first time'

    # partial the first time, and whole the second: it is told, and stops nothing
    partial = engine('partial', 'echo \'{"parcial":true}\'\n')
    first = engine('first', f'[ -e {d}/part-$(basename $1) ] && exec {good}; touch {d}/part-$(basename $1); exec {partial}\n')
    with contextlib.redirect_stdout(io.StringIO()) as out:
        gate.look('hostile', good, first, None)
    told_of = [f for f in map(json.loads, out.getvalue().splitlines()) if 'what' in f]
    assert len(told_of) == 3 and all(not f['bad'] and f['what'] == 'partial in 1 of 2 drawings, and right in another' for f in told_of), told_of
    assert [f['what'] for f in look(good, partial)] == ['partial'] * 3

    # by the clock only: one that waits each time, one that did it once, and a computer that has no room for main either
    waiting, busy = engine('waiting', f'sleep .8; exec {good}\n'), os.path.join(d, 'busy')
    was_busy = engine('was_busy', f'[ -e {d}/slept-$(basename $1) ] || sleep .8; touch {d}/slept-$(basename $1); exec {good}\n')
    main = engine('main', f'[ -e {busy} ] && sleep .8; exec {good} # main\n')
    gate.CLOCK = 60
    found = look(good, waiting)
    assert len(found) == 3 and all('by the clock, in 3 turns with main' in f['what'] for f in found), found
    assert not look(good, was_busy)

    def nth(name, *does):
        """An engine that does these things with each file, one each time, and then draws it well."""
        mine = f'{d}/{name}-$(basename $1)'
        return engine(name, f'echo >> {mine}; case $(wc -l < {mine}) in ' + ' '.join(f'{i}) {x};;' for i, x in enumerate(does, 1)) + f' esac; exec {good}\n')

    def all_told(old, now):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            gate.look('hostile', old, now, None)
        return [f for f in map(json.loads, out.getvalue().splitlines()) if 'what' in f]
    told_of = all_told(good, nth('slow_crash', 'sleep .8', 'kill -SEGV $$'))
    assert len(told_of) == 3 and all(f['bad'] and CRASH in f['what'] for f in told_of), told_of
    told_of = all_told(good, nth('slow_slow', 'sleep .8', 'sleep .8', 'sleep .8'))
    assert len(told_of) == 3 and all(not f['bad'] and not f['untold'] and 'in 2 of 3 turns' in f['what'] for f in told_of), told_of
    tasks, gate.tasks = gate.tasks, lambda part: [{**t, 'limit': .5} for t in tasks(part)]
    told_of = all_told(good, nth('stopped_crash', f'sleep .8; exec {partial}', 'kill -SEGV $$'))
    assert len(told_of) == 3 and all(f['bad'] and CRASH in f['what'] for f in told_of), told_of
    gate.tasks, gate.CLOCK = tasks, .05
    look(main, good)        # main is kept from a good moment
    open(busy, 'w').close()
    told_of = all_told(main, waiting)
    assert len(told_of) == 3 and not any(f['bad'] for f in told_of) and all(f['untold'] for f in told_of) and 'had no room to tell' in told_of[0]['what'] and 'not drawn again' in told_of[2]['what'], told_of
    rows, _, left, said = told('hostile', 0, '\n'.join(map(json.dumps, told_of)) + '\n' + FACT % ('hostile', '[]'))
    assert rows[0][1] and len(left) == 1 and 'whether 3 of hostile files are slower' in said and 'Passes, but not complete' in said, said
    gate.PAUSE, gate.CLOCK = pause, clock

    ended = engine('ended', 'kill -TERM $$\n')
    look(ended, good)
    assert not os.path.exists(gate.book_of(ended, 'hostile')), 'somebody stopped it, and that is not kept'

    if sys.platform == 'linux':
        # the pages of a PDF that is mapped are not memory of the engine, and what it takes is
        with open(os.path.join(d, 'big'), 'wb') as f:
            f.truncate(200 << 20)
        reads = 'import mmap, sys, time; f = open(sys.argv[1], "rb"); m = mmap.mmap(f.fileno(), 0, prot=mmap.PROT_READ); x = %s; time.sleep(.3); print(chr(34) + "error" + chr(34))'
        mapped, takes = (engine(n, f"exec {sys.executable} -c '{reads % x}' $1\n") for n, x in (('mapped', 'sum(m[i] for i in range(0, len(m), 4096))'), ('takes', 'm[:]')))
        t = dict(pdf=os.path.join(d, 'big'), page=1, side=9, threads=1, limit=30, answer=None)
        got = [gate.measure(e, t, d, 4000) for e in (mapped, takes)]
        assert got[0]['end'] == got[1]['end'] == '' and got[0]['mb'] < 100 < 200 <= got[1]['mb'] < 300, got

    # files of another seed, of the same name and size, are drawn again with main
    def times():
        with open(os.path.join(d, 'drawn')) as f:
            return len(f.readlines())
    other = engine('other', good + '\n')
    look(other, other)
    before = times()
    look(other, other)
    assert times() == before + 3, 'main was kept'
    files(2, 3)
    look(other, other)
    assert times() == before + 9, 'that was another seed'

    # the whole gate, with jobs that only say what they would: how it ends
    SAID = {'unit': 'passed=3 failed=0', 'smoke': 'ok', 'odd': '3 pages, 0 wrong or worse; 1 s', 'compare': END, 'hostile': FACT % ('hostile', '[]'), 'large': FACT % ('large', '[]'),
            'hard': FACT % ('exact', '[]') + FACT % ('hard', '[]'), 'cases': FACT % ('conformance', '[]') + FACT % ('case', '[]'), 'count': '{"kind": "count", "row": "2 light pages"}\n'}
    jobs, gate.heavy = gate.heavy, lambda name, *_, **k: subprocess.Popen(['printf', '%s', SAID[name]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def whole(**k):
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
            code = gate.gate(argparse.Namespace(**{'tree': d, 'old': good, 'new': other, 'base': '', 'only': None, 'name': None, **k}))
        return code, out.getvalue().splitlines()
    code, said = whole()
    assert code == 0 and said[-1].startswith('Passes, in') and 'the engine that was given' in said[0], said
    for k in ({'only': 'smoke'}, {'name': 'abismo'}):
        code, said = whole(**k)
        assert code == 2 and said[-1].startswith('Passes, but not complete') and ('hostile, as it was asked' in said[-1] or 'abismo' in said[-1]), said
    SAID['smoke'], gate.PATIENCE, gate.heavy = '', 0, lambda name, *_, **k: subprocess.Popen(['sleep', '20'] if name == 'large' else ['true'], stdout=subprocess.PIPE, text=True)
    code, said = whole(only='large')
    assert code == 2 and 'did not end' in said[-1], said
    try:
        whole(new=good)
    except SystemExit as e:
        assert 'same engine' in str(e)
    else:
        raise AssertionError('the same engine twice')

# a signal ends its jobs, and it does not wait for them
CODE = """import concurrent.futures, signal, gate
gate.HEAVY = ''
signal.signal(signal.SIGTERM, gate.stop)
with concurrent.futures.ThreadPoolExecutor(1) as pool:
    wait = pool.submit(lambda: gate.heavy('x', 1, 1, True, ['sleep', '60']).communicate())
    while not gate.JOBS: pass
    print(gate.JOBS[0].pid, flush=True)
    wait.result()
"""
p = subprocess.Popen([sys.executable, '-c', CODE], stdout=subprocess.PIPE, text=True, cwd=gate.HERE)
job = int(p.stdout.readline())
p.send_signal(signal.SIGTERM)
assert p.wait(20) == 143
try:
    os.kill(job, 0)
except ProcessLookupError:
    pass
else:
    raise AssertionError('its job goes on')
print('gate: ok')
