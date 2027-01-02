"""When round.py uses a stored result again, and when it does not: python3 test/arena/test_round.py"""
import json, os, subprocess, tempfile
import round as T

now = {'scripts': 's', 'seed': 1, 'machine': 'm', 'macos': 'o', 'judges': {'mupdf': '1'}, 'consensus': 'c'}
old = {**now, 'engine': 'e', 'date': '1', 'arena': 'a'}
new = {**old, 'date': '2', 'arena': 'b'}        # another commit of the arena, with the same scripts
assert T.stored([old, new], 'e', now) is new
assert T.stored([old], 'other', now) is None and T.stored([], 'e', now) is None
for k in T.KEYS:
    changed = {**now, k: {'mupdf': '2'} if k == 'judges' else 2}
    assert T.stored([old, new], 'e', changed) is None, k
    assert k == 'seed' and 'never' in T.why_not([old], 'e', changed) or T.why_not([old], 'e', changed).endswith(': ' + k)

# The arena with one more reader is the same arena; with another limit it is not.
arena = "'''doc'''\nLIMITE = 90\nX_TAG = 'v1'\nTEXTO_LECTORES = 'x'\ndef compilar(a):\n    return X_TAG\ndef medir():\n    return LIMITE\n"
reader = arena.replace('v1', 'v2').replace("'x'", "'x, y'").replace('return X_TAG', 'return X_TAG, Y_TAG').replace(
    'LIMITE = 90\n', "LIMITE = 90\n# another reader\nY_TAG = 'v1'\n")
assert T.code(arena) == T.code(reader) != T.code(arena.replace('90', '80'))
assert T.code("PDFJS_COMMIT = 'a'") != T.code("PDFJS_COMMIT = 'b'")

# The clock: the same speed, 20 % slower (measure again), and passes so different that the machine is busy (measure nothing).
steady, slower = [{'p': 10, 'q': 20}, {'p': 10.1, 'q': 20.2}, {'p': 9.9, 'q': 19.9}], [{'p': 12, 'q': 24}] * 3
shaky = [{'p': 10, 'q': 20}, {'p': 13, 'q': 26}, {'p': 10, 'q': 20}]
stored = T.mean([10, 20])
assert T.same_speed([T.drift(steady, stored)]) is True
assert T.same_speed([T.drift(steady, stored), T.drift(slower, stored)]) is False
assert T.same_speed([T.drift(shaky, stored)]) is None

# The estimate for a slower machine: every time by the number of its kind, and nothing else.
reg = {'lector': 'x', 'scroll_ms': 2, 'zoom_ms': None, 'gigante_ms': 100, 'salto_muestras': [1, None, 3], 'ms': {'abrir': {'p|1': 4}}, 'lado': 1000}
by = {'scroll': 1.5, 'zoom': 9, 'gigante': 2, 'salto': 1.5, 'abrir': 3}
assert T.slowed(reg, by) == {'lector': 'x', 'scroll_ms': 3, 'zoom_ms': None, 'gigante_ms': 200, 'salto_muestras': [1.5, None, 4.5],
                              'ms': {'abrir': {'p|1': 12}}, 'lado': 1000} and reg['scroll_ms'] == 2
for l in T.lines():
    assert abs(T.overall(l['scores']) - l['overall']) < 0.0001, l['commit']

# An engine measured again on the same day does not change the figures of a version, if they say the hour.
one = dict(T.lines()[-1], seed=T.SEEDS[0], commit='aaaaaaa', engine='x', date='2026-01-01T02:59:59')
one['suites'] = {k: v for k, v in one['suites'].items() if k != 'versions'}      # as the lines from before the other writings
one['scores'] = {'fidelity': 0.9, **one['scores']}      # and from before 87e449d1
again = dict(one, date='2026-01-01T03:00:00', overall=0.5)
log = lambda when: '<!-- figures aaaaaaa %s -->\n%s\n' % (when, T.table([one], short=True))
assert T.check(log('2026-01-01T02'), [one, again]) == [] and T.check(log('2026-01-01'), [one, again]) != []
# The table has the row of the other writings only if both engines have it.
writings = dict(one, suites={**one['suites'], 'versions': [47, 48]}, times={**one['times'], 'versions_s': {'babel, writing 2': 3.25}})
assert '| The monsters in other writings | 47 / 48 |' in T.table([writings]) and '3.2 babel, writing 2' in T.table([writings])
assert 'writing' not in T.table([writings], [one])

# The arena has no fidelity apart since 87e449d1: the score is the mean of four, and the table names the hard pages. It has surprise PDFs too.
four = {'conformance': 0.9, 'performance': 0.8, 'stability': 1, 'interactivity': 0.9, 'everyday': 1, 'real': 0.5}
assert abs(T.overall(four) - 0.9 * 0.75) < 1e-9
last = dict(one, scores=four, suites={**one['suites'], 'surprise': [1273, 1275]})
assert '| Hard pages, by how near they are | 0.800 |' in T.table([last]) and '| Real pages, surprise | 1273 / 1275 |' in T.table([last])
assert 'Fidelity' not in T.table([last]) and '| Fidelity |' in T.table([one])

# Since 112527f3 text is an axis of its own, and the basic ones multiply one by one. The last are those that the arena published of 0.3.3 at 0489c056.
text = {**four, 'everyday': 0.5, 'text': 0.8}
assert abs(T.overall(text) - 0.9 * 0.5 * 0.8 * 0.5) < 1e-9
published = {'conformance': 483 / 489, 'performance': 0.99100390625, 'stability': 1, 'interactivity': 0.9992, 'everyday': 1, 'text': 1, 'real': 1}
assert abs(T.overall(published) - 0.9944834918999234) < 1e-12
assert '| Text | 176 / 177 |' in T.table([dict(one, scores=text, suites={**one['suites'], 'text': [176, 177]})]) and '| Text |' not in T.table([one])

# An old estimate, with one number for everything, says so, and is not put beside a new one.
new = dict(one, strict=dict(one['strict'], slower=T.SLOWER))
older = dict(one, strict={k: v for k, v in one['strict'].items() if k != 'slower'})
assert "Overall, estimate for the arena's M1 Pro" in T.table([new]) and 'Overall, as if all took 1.45 times longer' in T.table([older])
assert 'estimate' not in T.table([new], [older]) and '1.45' not in T.table([new], [older]) and T.with_strict(None, new) is new

# A checkout of the arena that goes to another commit keeps our results, and what was changed in it stays aside.
with tempfile.TemporaryDirectory() as t:
    far, near = os.path.join(t, 'far'), os.path.join(t, 'near')
    git = lambda d, *a: subprocess.run(['git', '-c', 'user.name=x', '-c', 'user.email=x@x', *a], cwd=d, check=True, capture_output=True)
    put = lambda d, n, x: (os.makedirs(os.path.dirname(os.path.join(d, n)), exist_ok=True), open(os.path.join(d, n), 'w').write(x))
    line = lambda who, n: json.dumps({'lector': who, 'n': n}) + '\n'
    os.mkdir(far)
    git(far, 'init', '-q')
    put(far, 'medir/r.jsonl', line('other', 1))
    git(far, 'add', '.')
    git(far, 'commit', '-qm', '1')
    git(t, 'clone', '-q', far, near)
    put(far, 'medir/r.jsonl', line('other', 1) + line('other', 2))
    put(far, 'medir/contrincantes/sanguina.json', 'theirs')
    git(far, 'add', '.')
    git(far, 'commit', '-qm', '2')
    put(near, 'medir/r.jsonl', line('other', 1) + line('sanguina', 3) + line('mine', 4))
    put(near, 'medir/contrincantes/sanguina.json', 'ours')
    old = T.out('git', 'rev-parse', '--short=7', 'HEAD', cwd=near)
    T.update(near, T.out('git', 'rev-parse', 'HEAD', cwd=far))
    assert T.read(near, 'medir/r.jsonl') == line('other', 1) + line('other', 2) + line('sanguina', 3)
    assert T.read(near, 'medir/contrincantes/sanguina.json') == 'theirs'
    assert line('mine', 4) in T.read(near, 'out/round/before-' + old, 'medir/r.jsonl')

# The writing of the files goes on from the step that failed, and starts again with other scripts.
with tempfile.TemporaryDirectory() as t:
    ran, key, bad, kept = [], ['k'], ['corrientes'], (T.written, T.seed_of, T.script, T.ROOM)
    def script(arena, name, *args):
        if name in bad:
            raise SystemExit(name)
        ran.append(name + (':' + args[0] if name == 'medir/referencia' else ''))
    T.written, T.seed_of, T.script, T.ROOM = lambda a: key[0], lambda a: 1, script, 0
    os.mkdir(os.path.join(t, 'out'))
    put(t, 'medir/referencia.py', "[('babel_p1', f), ('babel_p2', f), *[(f'infinito_p{n}', f) for n in (1, 9)], ('babel_tono', f)]")
    try:
        T.prepare([t])
        assert False
    except SystemExit:
        bad.clear()
    T.prepare([t])
    every = ['hostil', 'conforme', 'corrientes', 'generar', 'medir/referencia:babel', 'medir/referencia:infinito', 'medir/versiones']
    ran[4:6] = sorted(ran[4:6])
    assert ran == every
    T.prepare([t])
    assert ran == every
    key[0] = 'other'
    T.prepare([t])
    assert sorted(ran) == sorted(every * 2)
    T.written, T.seed_of, T.script, T.ROOM = kept
print('round.py decides well')
