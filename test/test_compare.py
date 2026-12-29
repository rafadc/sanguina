"""What compare.py and monsters.py see between two engines, what they do not, and what is taken from the drawings kept:
python3 test/test_compare.py"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
# An engine that draws two pages of 40 x 30, with one of its pixels of the colour that it is given, and notes each time that it runs.
ENGINE = '''#!%s
import json, sys
open(sys.argv[0] + '.runs', 'a').write('x')
print(json.dumps({'paso': 'abrir', 's': 0.1, 'paginas': 2}))
for n in sys.argv[4:]:
    if int(n) > 2:
        print(json.dumps({'paso': 'pagina', 'n': int(n), 'error': 'no such page'}))
        continue
    px = bytearray(b'\\xff' * 3600)
    px[1500 * (int(n) == 2)] = %d
    open(sys.argv[3] + '_p' + n + '.ppm', 'wb').write(b'P6\\n40 30\\n255\\n' + px)
    print(json.dumps({'paso': 'pagina', 'n': int(n), 's': 0.1, **({'parcial': True} if %r and n == '1' else {})}))
sys.exit(1)
'''

with tempfile.TemporaryDirectory() as d:
    os.environ['XDG_CACHE_HOME'] = os.path.join(d, 'cache')
    for name, colour, partial in (('plain', 0, False), ('other', 7, False), ('less', 0, True), ('dead', None, False)):
        with open(os.path.join(d, name), 'w') as f:
            f.write(ENGINE % (sys.executable, colour, partial) if name != 'dead' else f'#!{sys.executable}\nimport os\nos.abort()\n')
        os.chmod(os.path.join(d, name), 0o755)
    os.mkdir(os.path.join(d, 'pdfs'))
    open(os.path.join(d, 'pdfs', 'a.pdf'), 'w').close()

    def said(new, *more):
        r = subprocess.run([sys.executable, os.path.join(HERE, 'compare.py'), './plain', './' + new, 'pdfs', *more], cwd=d, capture_output=True, text=True)
        return r.returncode, r.stdout, sorted(os.listdir(os.path.join(d, 'compare.noindex')))
    code, out, left = said('plain')
    assert (code, left) == (0, []) and '1 files, 2 pages timed, 0 differences' in out, out
    code, out, left = said('other')
    assert code == 1 and out.count('1 pixels, by up to 7 of 255') == 2 and left == ['0_p1_new.ppm', '0_p1_old.ppm', '0_p2_new.ppm', '0_p2_old.ppm'], out
    code, out, left = said('less')
    assert (code, left) == (1, []) and 'page 1 (0_p1): whole -> partial\n' in out and '1 differences' in out, out
    code, out, left = said('dead')
    assert code == 1 and 'exit 1, 2 pages -> exit -6' in out and 'only drawn by one' in out, out

    # OLD was only drawn the first time, and what is said is the same as drawing both
    def runs(name):
        with open(os.path.join(d, name + '.runs')) as f:
            return len(f.read())
    assert runs('plain') == 2 and runs('other') == 1        # once as OLD, and once as NEW
    code, both, _ = said('other', '--time')
    assert runs('plain') == 3 and 'pages timed' in both, both
    code, out, left = said('other')
    assert runs('plain') == 3 and 'kept from before for 1' in out and 'timed' not in out and len(left) == 4, out
    assert out.splitlines()[:2] == both.splitlines()[:2], (out, both)

    # the pixels that differ, by the plain way
    import compare, kept, random
    for seed in range(40):
        r = random.Random(seed)
        one = bytearray(r.choices(range(256), k=30000 + 3 * r.randrange(400)))
        two = bytearray(one)
        for _ in range(r.choice((1, 20, 9000))):
            two[r.randrange(29990, len(one)) if r.random() < .1 else r.randrange(len(one))] ^= r.choice((0, 1, 200))
        each = [max(abs(one[i + c] - two[i + c]) for c in range(3)) for i in range(0, len(one), 3)]
        got = compare.pixels(*(kept.Page(b'P6\n1 1\n255\n' + bytes(p)) for p in (one, two)))
        assert got == (one != two and (f'{sum(map(bool, each))} pixels, by up to {max(each)} of 255', max(each)) or None), (seed, got)

    # the drawings kept, one by one
    pdf, other = os.path.join(d, 'pdfs', 'a.pdf'), os.path.join(d, 'other')

    def was_kept(exe=other, side=100, pages=(1, 2), threads=3, limit=20):
        kept.engine.cache_clear()       # as another command would
        first, again = (kept.draw(exe, pdf, side, pages, threads, limit, True) for _ in range(2))
        assert first[:2] == again[:2] and {n: p.ppm() for n, p in first[2].items()} == {n: p.ppm() for n, p in again[2].items()}
        return first[3], again[3]
    new, old, never = (False, True), (True, True), (False, False)
    assert was_kept() == new and was_kept() == old
    assert was_kept(side=101) == was_kept(pages=(1,)) == was_kept(threads=4) == new
    # another engine, or another PDF, in the same place, of the same size and date
    for path, a, b in ((other, '= 7\n', '= 8\n'), (pdf, '', 'x'), (pdf, 'x', 'y')):
        date = os.stat(path)
        with open(path) as f:
            text = f.read()
        with open(path, 'w') as f:
            f.write(text.replace(a, b) if a else b)
        os.utime(path, ns=(date.st_atime_ns, date.st_mtime_ns))
        assert was_kept() == new and was_kept() == old, path
    # what might be otherwise with more time, or with less work beside it
    assert was_kept(os.path.join(d, 'less')) == was_kept(os.path.join(d, 'dead')) == never
    for name, change in (('late', ("'s': 0.1, **", "'s': 80.5, **")), ('slow', ('import json, sys\n', 'import json, sys, time\ntime.sleep(9)\n'))):
        with open(os.path.join(d, name), 'w') as f:
            f.write((ENGINE % (sys.executable, 0, False)).replace(*change))
        os.chmod(os.path.join(d, name), 0o755)
        assert was_kept(os.path.join(d, name), limit=0.5 if name == 'slow' else 20) == never, name
    # one that could not write a page, as with a full disk, ends as one that has no such page
    text = (ENGINE % (sys.executable, 0, False)).replace("    px = ", "    import os\n    if os.path.exists(sys.argv[0] + '.full'): sys.exit(1)\n    px = ")
    room = os.path.join(d, 'room')
    with open(room, 'w') as f:
        f.write(text)
    os.chmod(room, 0o755)
    open(room + '.full', 'w').close()
    assert was_kept(room) == never
    os.remove(room + '.full')
    assert was_kept(room) == new and was_kept(room, pages=(1, 2, 3)) == new
    os.environ['SANGUINA_PASSWORD'] = 'x'
    assert was_kept(room) == new
    del os.environ['SANGUINA_PASSWORD']
    # an engine built again while it draws
    with open(os.path.join(d, 'built'), 'w') as f:
        f.write((ENGINE % (sys.executable, 0, False)).replace('import json, sys\n', "import json, sys\nopen(sys.argv[0], 'a').write('#')\n"))
    os.chmod(os.path.join(d, 'built'), 0o755)
    assert was_kept(os.path.join(d, 'built')) == never
    # one that was cut is drawn again, and the ones not used for longest go first
    names = [os.path.join(kept.KEPT, n) for n in os.listdir(kept.KEPT)]
    for n in names:
        os.truncate(n, os.path.getsize(n) - 1)
    assert was_kept() == new
    now = max(names, key=os.path.getmtime)
    kept.tidy(sum(map(os.path.getsize, names)) - 1)
    assert os.path.exists(now) and len(os.listdir(kept.KEPT)) == len(names) - 1
    kept.tidy(os.path.getsize(now))
    assert os.listdir(kept.KEPT) == [os.path.basename(now)]

    # several at once: never more than there is, one that is too large by itself, and the room that it leaves is used
    sys.path.insert(0, os.path.join(HERE, 'arena'))
    import monsters as m
    import threading, time
    lock, now, most, order = threading.Lock(), [], [], []

    def work(need):
        with lock:
            order.append(need)
            now.append(need)
            most.append((sum(t for t, _ in now), sum(g for _, g in now), len(now)))
        time.sleep(0.05)
        with lock:
            now.remove(need)
        return need
    needs = [(3, 2.5), (3, 2.0), (3, 0.6), (3, 0.6), (6, 0.6)]
    assert [f.result(20) for f in m.together(needs, needs, (6, 4), 2, work)] == needs
    assert max(t for t, *_ in most) == 6 and max(g for _, g, _ in most) <= 4 and set(order[:2]) == {needs[0], needs[2]}, (most, order)
    most.clear()
    assert [f.result(20) for f in m.together([(9, 9), (1, 1)], [(9, 9), (1, 1)], (6, 4), 2, work)] == [(9, 9), (1, 1)] and max(n for *_, n in most) == 1

    # monsters.py, with an arena of two files, one in four writings
    for v in ('', 'versiones/1', 'versiones/2', 'versiones/3'):
        os.makedirs(os.path.join(d, 'arena/out', v), exist_ok=True)
        with open(os.path.join(d, 'arena/out', v, 'singularidad_one.pdf'), 'w') as f:
            f.write(v)
    open(os.path.join(d, 'arena/out/singularidad_two.pdf'), 'w').close()
    os.mkdir(os.path.join(d, 'arena/medir'))
    with open(os.path.join(d, 'arena/medir/arena.py'), 'w') as f:
        f.write("SESIONES = [('one', 0, [1, 2])]\n")

    def monsters(new, *more):
        r = subprocess.run([sys.executable, os.path.join(HERE, 'arena/monsters.py'), './plain', './' + new, 'arena', *more], cwd=d, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr
    before = runs('plain')
    code, one = monsters('other', '--time')
    assert code == 0 and one.count(' ok ') == 9 and one.count('is not there') == 3 and '0 worse' in one and runs('plain') == before + 5, one
    code, many = monsters('other', '-t', '8', '--each', '2')
    assert (code, many) == (0, one) and runs('plain') == before + 10, many
    code, many = monsters('other', '-t', '6', '--each', '2')
    assert (code, many.replace(' (kept)', '')) == (0, one) and many.count('(kept)') == 9 and runs('plain') == before + 10, many
    code, many = monsters('less')
    assert code == 1 and many.count('PARTIAL') == 10 and '5 worse' in many, many
    # OLD fails beside others, and NEW is blank: it is seen when they are drawn alone
    page = lambda s: (False, False, s, b'x' * 9)
    drawn = {'old': None, 'new': (True, False, 1, b'\0' * 9)}
    m.draw = lambda exe, *_: ({1: drawn[exe]}, False)
    assert m.both(('old', 'new'), '', [1], 3, True)[1][2]
    drawn.update(old=page(85), new=page(90))
    assert m.both(('old', 'new'), '', [1], 3, True)[1][2] == (sys.platform != 'linux')
    code, many = monsters('dead')
    assert code == 1 and '9 worse' in many, many
print('compare.py and monsters.py see what changes, and nothing old is taken for new')
