"""gate.py [TREE] [--old ENGINE] [--only PART,...]: the quick gate. Runs on a change what has stopped a version before, against main, and ends
with a table: what passes, what got worse, and what was not run. Ends with 1 if something got worse. docs/gate.md says how to use it and how to add a case.

  gate.py                        this checkout, as it is now, against the commit where it left origin/main
  gate.py --prepare              writes or downloads what is missing of the files and the answers. Once for each computer, and it is long
  gate.py --only hostile,hard    only those parts: build is always done. The parts are in PARTS
  gate.py --find ID PAGE WHY     the line of gate.txt for a document of the public collection

Each page is drawn once with the change. What main takes and how far it is from the answer is kept for each engine. Only what looks worse is
measured again, both engines by turns, and the least of each counts."""
import argparse, array, base64, concurrent.futures, functools, glob, hashlib, io, json, os, random, re, shutil, signal, subprocess, sys, tempfile, threading, time, urllib.request, zipfile, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'arena')]
import kept
from monsters import together

ARENA = '654f6170a84176336a4cf964265ffc0d0a61a9c3'      # the commit of the arena whose scripts write the files
FROM = 'https://github.com/devruso-php-caca/pdf-arena'
NOT = ('/docs', '/functions', '/medir/adaptadores', '/medir/contrincantes')       # never brought: the programs of other readers, and the web page
COLLECTION = 'https://digitalcorpora.s3.amazonaws.com/corpora/files/CC-MAIN-2021-31-PDF-UNTRUNCATED/zipfiles/'
SEED = 512907364        # of the hostile files, of conformance and of the hard pages
SEEDS = (SEED, 647351059, 792533160, 904417731, 344430630, 525608750)      # of infinito and fractal
DEEP = (1, 982335, 999999)      # the pages of infinito that the arena draws
# of the other hard pages, those drawn here, and the writings of each
HARD = {'babel': (1, 2), 'oraculo': (1,), 'firmamento': (1,), 'enigma': (1,), 'guiones': (1,), 'ovillo': (1,), 'cebolla': (1,), 'pergamino': (1,),
        'helipuerto': (1,), 'abismo': (1,), 'malla': (1,), 'gigapixel': (1,)}
WRITINGS = {'abismo': (0, 1, 2, 3)}
LARGE = {'letras_en_su_sitio', 'runlength_cuatro', 'tinta_guiones'}      # hostile files that take over 1.9 GB: in a job of their own, that may find no room
SHORT = 8               # seconds for a page that main leaves at its 30: a change cannot make it worse but in memory, or by not ending
PATIENCE = 600          # seconds from the start after which the large ones are left out, and the table says it
DATA = os.path.join(kept.CACHE, 'gate')
SCRIPTS = os.path.join(DATA, 'arena')
LARGER = 4              # an answer that nobody can compute is the drawing of main so many times larger, made small
BLOCK = 16              # pixels: a fault of a few of them is lost in the mean of a page, and not in that of its worst square
TIMES, SECONDS, MORE = 3, .5, 100       # worse: over so many times what main takes, and so many seconds, or so many MB
SQUARE = 4              # levels that a square of BLOCK pixels may move away from its answer
AGAIN = 100             # seconds that measuring again may take, once all is drawn
HEAVY = shutil.which('heavy') or os.path.expanduser('~/.local/bin/heavy')
# name: megabytes, threads, whether it is a quick one for the queue, and the command. The hostile ones fit beside another long job of 3 GB
PARTS = {'unit': (1300, 2, True, ['blood', 'test', '--release', '--timeout', '90']),
         'smoke': (200, 1, True, ['python3', 'test/smoke.py', 'NEW']),
         'odd': (1100, 3, True, ['python3', 'test/odd.py', 'NEW']),
         'compare': (600, 3, True, ['python3', 'test/compare.py', 'OLD', 'NEW', '--all']),
         'hostile': (1900, 4, False, None),
         'large': (2500, 3, False, None),
         'hard': (1800, 3, True, None),
         'cases': (1000, 3, True, None)}
TITLES = {'build': 'build', 'unit': 'unit tests', 'smoke': 'smoke.py', 'odd': 'odd.py', 'compare': 'compare.py --all', 'hostile': 'hostile files', 'large': 'hostile files of over 1.9 GB',
          'conformance': 'conformance', 'exact': 'infinito and fractal', 'hard': 'other hard pages', 'case': 'faults of before'}


# ---------------------------------------------------------------- pages made here, for the cases that need no document

def copies(n, size, turn, body):
    """Many small copies of one heavy group (PR 171)."""
    import math
    rnd, o = random.Random(4), ['q .02 0 0 .02 0 0 cm ' + '/F Do ' * 3 + 'Q']
    for _ in range(n):
        a = rnd.uniform(0, turn)
        c, d = size / 64 * math.cos(a), size / 64 * math.sin(a)
        o.append('q %.4f %.4f %.4f %.4f %.2f %.2f cm /F Do Q' % (c, d, -d, c, rnd.uniform(0, 560), rnd.uniform(0, 560)))
    return dict(side=600, text=' '.join(o), res='/XObject<</F 5 0 R>>',
                more=[('/Type/XObject/Subtype/Form/BBox[0 0 64 64]/Resources<<>>/Group<</S/Transparency/I true>>', body(rnd))])


def dust(rnd):
    return ' '.join('%.2f %.2f 2 .01 re' % (rnd.random() * 3, rnd.random() * 3) for _ in range(20000)) + ' f 0 .5 0 rg 5 5 50 50 re f'


def folds(rnd):
    return ''.join('.3 w 30 30 m ' + ' '.join('%.2f %.2f l' % (30 + rnd.random() * 60, 30 + rnd.random() * 60) for _ in range(150)) + ' S ' for _ in range(200))


def heat(cell, mixed):
    """A heat map of cells smaller than a pixel, over and beside small letters (PR 164)."""
    rnd, c = random.Random(7), ['0 g']
    c += ['BT /F .9 Tf 2 %.1f Td (%s) Tj ET' % (44 + y * .7, 'Mw8g' * 12) for y in range(20)]
    at = [(40 + x * cell, 40 + y * cell) for y in range(round(32 / cell)) for x in range(round(500 / cell))]
    if mixed:
        rnd.shuffle(at)
    c += ['%.2f %.2f %.2f rg %.3f %.3f %.3f %.3f re f' % (rnd.random(), rnd.random(), rnd.random(), x, y, cell, cell) for x, y in at]
    return dict(side=1000, text='\n'.join(c), res='/Font<</F<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>>>')


def seams(n):
    """Rules that are stretched pictures and large rectangles by turns, each pair a little above the last, so that all their sides are open at once (PR 187)."""
    at = [2.5 + i * 12.5 / n for i in range(n)]
    return dict(side=100, text='\n'.join(f'q 93 0 0 .06 2.5 {y:.3f} cm /I Do Q q 93 0 0 .06 2.5 {y + 75:.3f} cm /I Do Q .{i % 9 + 1} g 2.5 {y:.3f} 94 75 re f' for i, y in enumerate(at)),
                res='/XObject<</I 5 0 R>>', more=[('/Subtype/Image/Width 1/Height 1/BitsPerComponent 8/ColorSpace/DeviceGray', '0')])


MADE = {'copies turned': lambda: copies(1500, 13, 6.3, dust), 'copies folded': lambda: copies(600, 27, 6.3, folds),
        'heat map': lambda: heat(.2, False), 'heat map without order': lambda: heat(.2, True), 'table of many seams': lambda: seams(2500)}


# ---------------------------------------------------------------- where the files are

def where(kind, seed=None, *more):
    return os.path.join(DATA, kind, *([str(seed)] if seed else []), *map(str, more))


def hard(seed, name, writing=0):
    return where('hard', seed, f'singularidad_{name}{"-%d" % writing if writing else ""}.pdf')


def answer(seed, name, page):
    return where('answers', seed, f'referencia_{name}_p{page}.ppm')


def listed():
    """The cases of gate.txt: (kind, words)."""
    with open(os.path.join(HERE, 'gate.txt')) as f:
        return [l.split() for l in f if l.strip() and l[0] != '#']


def slug(name):
    return re.sub(r'\W+', '-', name)


def tasks(part):
    """What is drawn: a dict for each page. `answer` is a picture, or None, or 'larger' if main has to draw it; `target` is a colour of conformance."""
    def one(kind, name, pdf, page=1, side=1000, **k):
        return dict(kind=kind, name=name, pdf=pdf, page=page, side=side, **{'threads': 2, 'limit': 30, 'answer': None, **k})
    if part in ('hostile', 'large'):
        return [one(part, n, f) for f in sorted(glob.glob(where('hostile', SEED, '*.pdf'))) if ((n := os.path.basename(f)[:-4]) in LARGE) == (part == 'large')] or [one(part, 'all', where('hostile', SEED, 'all'))]
    got = []
    if part == 'hard':
        for s in SEEDS:
            got += [one('exact', f'{n} {s} p{p}', hard(s, n), p, side_of(s), limit=80, answer=answer(s, n, p))
                    for n, ps in (('infinito', DEEP), ('fractal', (1,))) for p in ps if p == 1 or os.path.exists(answer(s, n, p))]
        for n, ps in HARD.items():
            for w in WRITINGS.get(n, (0,)):
                got += [one('hard', f'{n} p{p}' + f' writing {w}' * bool(w), hard(SEED, n, w), p, side_of(SEED), limit=80, threads=3 if n == 'firmamento' else 2,
                            answer='larger' if n == 'abismo' else a if os.path.exists(a := answer(SEED, n, p)) else None) for p in ps]
        return with_larger(got)
    if os.path.exists(aims := where('conforme', SEED, 'objetivos.json')):
        got += [one('conformance', os.path.basename(f)[:-4], f, side=side_of(SEED), threads=1, target=True) for f in sorted(glob.glob(where('conforme', SEED, '*.pdf')))]
    else:
        got.append(one('conformance', 'all', aims))
    for kind, *w in listed():
        if kind == 'internet':
            page, _, side = w[1].partition('@')
            got.append(one('case', f'{w[0]} p{w[1]}', where('docs', None, w[0] + '.pdf'), int(page), int(side or 1000), answer='larger', why=' '.join(w[5:])))
        elif kind == 'everyday':
            f = where('everyday', None, f'{w[0]}-{w[1]}.pdf')
            got.append(one('case', f'everyday {w[1]} of {w[0]}', f, side=None, answer=f[:-4] + '.ppm', why=' '.join(w[2:])))
        else:
            sys.exit('gate.txt: what is ' + kind)
    got += [one('case', n, where('made', None, slug(n) + '.pdf'), answer='larger') for n in MADE]
    got += [one('case', os.path.basename(f)[:-4], f, answer='larger') for f in sorted(glob.glob(where('more', None, '*.pdf')))]
    return with_larger(got)


def with_larger(got):
    for t in got:
        if t['answer'] == 'larger':
            t['answer'] = where('larger', None, f"{slug(t['kind'] + ' ' + t['name'])}-{t['side']}.ppm")
            t['larger'] = True
    return got


def side_of(seed):
    sys.path[:0] = [p for p in (SCRIPTS, os.path.join(SCRIPTS, 'medir')) if p not in sys.path]
    import generar
    return generar.lado_de(seed)


# ---------------------------------------------------------------- drawing one page, and how far it is

def ppm(path):
    import numpy as np
    with open(path, 'rb') as f:
        b = f.read()
    w, h = map(int, b.split(b'\n', 2)[1].split())
    return np.frombuffer(b[-w * h * 3:], np.uint8).reshape(h, w, 3)


def far(a, b):
    """(mean, those of each square) of the levels between two pictures. The squares are in hundredths, packed to be kept."""
    import numpy as np
    if a.shape != b.shape:
        return 255., ''
    d = np.abs(a.astype(np.int16) - b).mean(2)
    h, w = (max(1, n // BLOCK) for n in d.shape)
    d2 = d[:h * BLOCK, :w * BLOCK]
    d2 = d2.reshape(h, d2.shape[0] // h, w, d2.shape[1] // w).mean((1, 3))
    return round(float(d.mean()), 3), base64.b64encode(zlib.compress((d2 * 100).astype('<u2').tobytes())).decode()


def squares(kept):
    return array.array('H', zlib.decompress(base64.b64decode(kept))) if kept else []


def aims():
    """What judges a page of conformance, with the arena's own sums: 0 if it is right, 255 if not."""
    side_of(SEED)
    import conformidad as c, conforme_fallos, numpy as np
    tests, seed = c.importar_pruebas(where('conforme', SEED))
    with open(where('conforme', SEED, 'objetivos.json')) as f:
        also = json.load(f).get('tambien', {})

    def judge(name, im):
        aim, zones = tests[name][2], conforme_fallos.ZONAS.get(name)
        if aim is None:
            return all(d <= c.UMBRAL_JBIG2 for _, d in c.casillas_jbig2(name, seed, im))
        mean = c.color_zonas(im, zones) if zones else c.color_centro(im)
        return min(np.abs(mean - np.array(a, float)).mean() for a in (aim, *also.get(name, ()))) <= c.UMBRAL
    return judge, {n: list(p) for n, p in conforme_fallos.PAGINAS.items()}


RUNNING, TURN = {}, threading.Condition()       # the MB of each engine that runs, by the order in which they began
ROOM = int(os.environ.get('HEAVY_MEMORY') or 4 << 30) / (1 << 20) * .95 - 150


def crowded(me, hold, mb):
    """Whether this one has to leave its memory to the others: the last one that began does, so the first always goes on."""
    with TURN:
        RUNNING[me] = max(hold, mb)
        return len(RUNNING) > 1 and sum(RUNNING.values()) > ROOM and me == max(RUNNING)


def measure(exe, t, folder, cap):
    """measure_once, and again when there is room if one that took more than it was thought left none."""
    hold = 0
    while True:
        with TURN:
            TURN.wait_for(lambda: not hold or not RUNNING or sum(RUNNING.values()) + hold < ROOM)
            me = measure.begun = getattr(measure, 'begun', 0) + 1
            RUNNING[me] = hold
        try:
            r = measure_once(exe, t, folder, cap, functools.partial(crowded, me, hold))
        finally:
            with TURN:
                had = RUNNING.pop(me)
                TURN.notify_all()
        if r['end'] != 'crowded':
            return r
        hold = had + 200


def measure_once(exe, t, folder, cap, crowded=lambda mb: False):
    """Draws it, and says what it took: {cpu, wall, mb, end, partial, blank, far}. It is stopped past `cap` MB, or late."""
    pages, threads = t.get('pages', [t['page']]), t['threads']
    pre = tempfile.mktemp(dir=folder)
    side = t['side'] or max(ppm(t['answer']).shape)
    with open(pre + '.log', 'w+') as log:
        begun = time.time()
        p = subprocess.Popen([exe, t['pdf'], str(side), pre, *map(str, pages)], stdout=log, stderr=subprocess.STDOUT,
                             env={**os.environ, 'BLOOD_THREADS': str(threads), 'SANGUINA_LIMIT': str(t['limit'])})
        why, mb = '', 0
        while not (got := os.wait4(p.pid, os.WNOHANG))[0]:
            try:
                # the last one that is read: what the system says at the end also counts what this program had when it started the engine
                with open(f'/proc/{p.pid}/status') as f:
                    mb = int(re.search(r'VmHWM:\s+(\d+)', f.read())[1]) >> 10
            except (OSError, TypeError):
                pass
            full = crowded(mb)
            if full or mb > cap or time.time() - begun > t['limit'] * 1.5 + 15:
                why = 'crowded' if full else f'over {cap:.0f} MB' if mb > cap else 'does not end'
                p.kill()
                got = os.wait4(p.pid, 0)
                break
            time.sleep(min(.05, .002 + (time.time() - begun) / 20))
        wall, p.returncode = time.time() - begun, os.waitstatus_to_exitcode(got[1])
        log.seek(0)
        said = log.read()
    end = why or ('' if p.returncode in (0, 1) else f'stops with {p.returncode}')
    r = dict(cpu=round(got[2].ru_utime + got[2].ru_stime, 2), wall=round(wall, 2), mb=got[2].ru_maxrss >> 20 if sys.platform == 'darwin' else mb, end=end,
             partial='"parcial":true' in said, blank=True, far=None)
    out = f'{pre}_p{pages[-1]}.ppm'
    if os.path.exists(out) and not why:       # one that was stopped may be half written
        im = ppm(out)
        r['blank'] = bool((im == 255).all())      # white: one of another colour may be the right answer
        if 'target' in t:
            r['far'] = (0, '') if t['judge'](im) else (255, '')
        elif t['answer']:
            r['far'] = far(im, ppm(t['answer']))
    elif t['answer'] or 'target' in t:
        r['far'] = (255, '')
    for f in glob.glob(pre + '*'):
        os.remove(f)
    return r


NOTHING = {}    # not measured yet


def least(a, b):
    """The best of two measures of the same page."""
    if a is NOTHING:
        return b
    return dict(a, cpu=min(a['cpu'], b['cpu']), wall=min(a['wall'], b['wall']), mb=min(a['mb'], b['mb']), end=a['end'] and b['end'], partial=a['partial'] and b['partial'],
                blank=a['blank'] and b['blank'], far=a['far'] and b['far'] and min(a['far'], b['far'], key=lambda f: f[0]))


def worse(old, new, times=TIMES, seconds=SECONDS, slack=.03):
    """What the change does worse with a page: a list of texts."""
    w = []
    if new['end'] and not old['end']:
        w.append(new['end'])
    w += [what for what in ('partial', 'blank') if new[what] and not old[what]]
    for k, name in (('cpu', 'of processor'), ('wall', 'by the clock')):
        if new[k] > old[k] * times and new[k] > old[k] + seconds:
            w.append(f'{old[k]:.2f} -> {new[k]:.2f} s {name}')
            break
    if new['mb'] > old['mb'] + MORE:
        w.append(f"{old['mb']} -> {new['mb']} MB")
    if old['far'] and new['far'] and not new['end']:
        (a, b), (c, d) = old['far'], new['far']
        # a fault of a few letters is lost in the mean, and under another fault in the worst square: each square is compared with itself
        more = max(((y - x, x, y) for x, y in zip(squares(b), squares(d)) if y > x * 1.25 + SQUARE * 100), default=None)
        if c == 255 and a < 255:
            w.append('wrong' if a == 0 else 'not drawn, or of another size')
        elif c > a * 1.1 + slack or more:
            w.append(f'{a:.3f} -> {c:.3f} levels from the answer' + (f', and {more[1] / 100:.1f} -> {more[2] / 100:.1f} in a square' if more else ''))
    return w


def partly(old, new):
    """A page that comes nearer to its answer only in some of the squares that were far: a code or a table that is now uneven (PR 166)."""
    if not (old['far'] and new['far'] and old['far'][1] and new['far'][1]):
        return ''
    far = [(x, y) for x, y in zip(squares(old['far'][1]), squares(new['far'][1])) if x > 1000]
    less = sum(y < x * .75 for x, y in far)
    return f'nearer in only {less} of the {len(far)} squares that were far: see that it is even' if 0 < less < len(far) * .75 else ''


def enlarge(exe, t, folder):
    """The answer of a page that nobody can compute: larger, and made small."""
    import numpy as np
    pre = tempfile.mktemp(dir=folder)
    said = subprocess.run([exe, t['pdf'], str(t['side'] * LARGER), pre, str(t['page'])], capture_output=True, text=True, env={**os.environ, 'BLOOD_THREADS': '3', 'SANGUINA_LIMIT': '300'}, timeout=400).stdout
    if '"parcial":true' in said:
        sys.exit(f"{t['name']} drawn {LARGER} times larger is partial: it cannot be an answer")
    im = ppm(out := f"{pre}_p{t['page']}.ppm")
    os.remove(out)
    # the small drawing may be rounded to another height
    subprocess.run([exe, t['pdf'], str(t['side']), pre, str(t['page'])], stdout=subprocess.DEVNULL, env={**os.environ, 'SANGUINA_LIMIT': '100'}, timeout=200)
    h, w = ppm(out).shape[:2]
    os.remove(out)
    im = im[np.minimum(np.arange(h * LARGER), len(im) - 1)][:, np.minimum(np.arange(w * LARGER), im.shape[1] - 1)]
    im = im.reshape(h, LARGER, w, LARGER, 3).mean((1, 3)).round().astype(np.uint8)
    put(t['answer'], b'P6\n%d %d\n255\n' % (w, h) + im.tobytes())


def enlarge_all(exe):
    with tempfile.TemporaryDirectory(dir='/var/tmp') as folder:
        for t in tasks('hard') + tasks('cases'):
            if t.get('larger') and not os.path.exists(t['answer']):
                enlarge(exe, t, folder)


def book_of(exe, part):
    return where('old', None, f'{kept.engine(exe)[:16]}-{part}.json')


def look(part, old, new, only):
    """All the pages of a part with both engines: what is printed is a line of JSON for each thing to tell."""
    started = time.time()
    # the hard pages are drawn the same each time, and all that they lose is many small things
    bad_of = lambda t, a, b, *limits: worse(a, b, *limits, slack=.005 if t['kind'] in ('exact', 'hard') else .03)
    room = [int(os.environ.get('HEAVY_THREADS') or 4), int(os.environ.get('HEAVY_MEMORY') or 3 << 30) / (1 << 30) * .85]
    todo, missing = [], {}
    for t in tasks(part):
        if only and not any(o in t['name'] for o in only):
            continue
        lacks = [f for f in (t['pdf'], t['answer']) if f and not os.path.exists(f) and not (f == t['answer'] and t.get('larger'))]
        if lacks:
            missing.setdefault(t['kind'], []).append(t['name'])
        else:
            todo.append(t)
    if any(t['kind'] == 'conformance' for t in todo):
        judge, pages = aims()
        for t in todo:
            if t['kind'] == 'conformance':
                t['judge'], t['pages'] = functools.partial(judge, t['name']), pages.get(t['name'], [1])
    book = book_of(old, part)
    had = json.load(open(book)) if os.path.exists(book) else {}
    lock = threading.Lock()
    key = lambda t: ' '.join(map(str, [t['kind'], t['name'], t['side'], t['threads'], os.path.getsize(t['pdf']), t['answer'] and int(os.path.getmtime(t['answer']))]))

    def note(t, r):
        with lock:          # written each time: what was measured is not lost if the job is stopped
            had[key(t)] = r
            # another gate may have measured the same engine meanwhile
            put(book, json.dumps({**(json.load(open(book)) if os.path.exists(book) else {}), **had}).encode())
        return r

    with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR', '/var/tmp')) as folder:
        for t in todo:
            if t.get('larger') and not os.path.exists(t['answer']):      # of a case just added: --prepare makes those of the heavy pages
                enlarge(old, t, folder)
        known = {t['name']: had.get(key(t)) for t in todo}
        # what another engine took says which fit together, until this one is measured
        others = {}
        for f in sorted(glob.glob(where('old', None, f'*-{part}.json')), key=os.path.getmtime):
            others.update(json.load(open(f)))
        about = {t['name']: known[t['name']] or others.get(key(t)) or {'wall': 9, 'mb': 9999} for t in todo}

        # over this it is a fault, and is stopped before it ends the whole job
        most = lambda a: min(max(a['mb'] * 1.5, a['mb'] + 400), max(room[1] / .85 * 1024 - 150, a['mb'] + MORE))

        def both(t):
            a = known[t['name']] or note(t, measure(old, t, folder, 4000))
            if t['kind'] == 'hostile' and (a.get('short') or a['partial'] and a['wall'] > t['limit'] * .9):
                t['limit'] = SHORT
                if not a.get('short'):
                    a = note(t, dict(measure(old, t, folder, 4000), short=True))
            return a, measure(new, t, folder, most(a))

        todo.sort(key=lambda t: -about[t['name']]['wall'])      # the long ones first: at the end they would be alone
        got = [f.result() for f in together(todo, [(t['threads'], (about[t['name']]['mb'] + 50) / 1024) for t in todo], room, 8, both)]
        # what looks worse, by turns
        begun = time.time()

        def turns(job):
            t, a, b = job
            if b['partial'] and b['wall'] > t['limit'] * .9:
                # stopped by the clock, maybe only for the work beside it: with more time for both, what they take says it
                t, a, b = {**t, 'limit': t['limit'] * 3}, NOTHING, NOTHING
            for i in range(3):
                # once more is enough for what is twice past the limit, and for a distance or a memory: they are the same each time
                if a is not NOTHING and not bad_of(t, a, b, 2, .3) or i and bad_of(t, a, b, TIMES * 2) or time.time() - begun > AGAIN * (1 if i else 2):
                    break
                for e in ((old, new) if i % 2 else (new, old)):
                    r = measure(e, t, folder, most(job[1]))
                    a, b = (least(a, r), b) if e == old else (a, least(b, r))
            if a is not NOTHING and t['limit'] == job[0]['limit']:
                note(t, dict(a, **({'short': True} if job[1].get('short') else {})))
            return (t, a, b) if NOTHING not in (a, b) else job
        bad = [(t, a, b) for t, (a, b) in zip(todo, got) if bad_of(t, a, b, 2, .3)]
        gone = together(bad, [(3, 3 if b['mb'] > 1000 else 1) for _, _, b in bad], room, 2, turns)
        for t, a, b in (f.result() for f in gone):
            full = bad_of(t, a, b)
            some = full or [w for w in bad_of(t, a, b, 2, .5) if 'clock' not in w]
            if some:
                print(json.dumps({'kind': t['kind'], 'name': t['name'], 'why': t.get('why', ''), 'bad': bool(full), 'what': '; '.join(some)}))
        for t, (a, b) in zip(todo, got):
            if t.get('why', '').startswith('even') and (what := partly(a, b)):
                print(json.dumps({'kind': 'case', 'name': t['name'], 'why': t['why'], 'bad': True, 'what': what}))
        for kind in dict.fromkeys([t['kind'] for t in todo] + list(missing)):
            n = [(a, b) for t, (a, b) in zip(todo, got) if t['kind'] == kind]
            d = [b['far'][0] - a['far'][0] for a, b in n if a['far'] and b['far']]
            print(json.dumps({'kind': kind, 'pages': len(n), 'cpu': [round(sum(x[i]['cpu'] for x in n), 1) for i in (0, 1)], 'nearer': sum(x < -.005 for x in d), 'farther': sum(x > .005 for x in d),
                              'missing': missing.get(kind, [])}))
    print(json.dumps({'seconds': round(time.time() - started)}))
    for f in sorted(glob.glob(where('old', None, '*.json')), key=os.path.getmtime)[:-40]:
        os.remove(f)


# ---------------------------------------------------------------- the jobs

def heavy(name, mb, threads, quick, command, cwd=None, low=False, **k):
    """Through the queue, if this computer has it."""
    if os.path.exists(HEAVY):
        command = [HEAVY, 'gate-' + name, *(['-q'] if quick else ['-p', 'low'] if low else []), '-m', f'{mb}M', '-t', str(threads), '--', *command]
    return subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', **k)


def build(tree, out, name):
    """The engine of a tree. The compiler's own cache is beside it and goes with it, unless it is a checkout where somebody works."""
    p = heavy(name, 1000, 2, True, ['blood', 'build', 'sanguina.main', '-o', out], tree)
    said = p.communicate()[0]
    if p.returncode:
        raise RuntimeError(f'{name}: it does not build\n' + said[-3000:])
    return out


def engine_of(ref, tree):
    """The engine of a commit, built once for what its code is."""
    git = lambda *a: subprocess.run(['git', '-C', tree, *a], check=True, capture_output=True, text=True).stdout.strip()
    code = hashlib.sha256(git('ls-tree', ref, 'app', 'engine', 'package.blood').encode()).hexdigest()[:12]
    exe = where('engines', None, code, 'sanguina')
    if not os.path.exists(exe):
        with tempfile.TemporaryDirectory(dir='/var/tmp') as d:
            files = subprocess.Popen(['git', '-C', tree, 'archive', ref], stdout=subprocess.PIPE)
            subprocess.run(['tar', 'x', '-C', d], stdin=files.stdout, check=True)
            os.makedirs(os.path.dirname(exe), exist_ok=True)
            os.replace(build(d, f'{exe}.{os.getpid()}', 'main'), exe)
    return exe


def tell(name, code, said, rows, bad, left):
    """Reads what a part said: rows of the table, what got worse, and what was not run."""
    last = ' '.join([l for l in said.splitlines() if l.strip() and not l.startswith('heavy: ')][-1:])[:200]
    if PARTS[name][3] is None:
        facts = [f for l in said.splitlines() if l.startswith('{') and 'kind' in (f := json.loads(l))]
        for f in facts:
            if 'pages' not in f:
                bad.append((f['kind'], f['bad'], f"{f['name']}: {f['what']}" + f" ({f['why']})" * bool(f['why'])))
        for f in facts:
            if 'pages' in f:
                n = sum(b[1] for b in bad if b[0] == f['kind'])
                rows.append((f['kind'], not n, f"{f['pages']} pages, {n} worse" + (f", {f['nearer']} nearer and {f['farther']} farther" if f['nearer'] or f['farther'] else '')
                             + f"; processor {f['cpu'][0]} -> {f['cpu'][1]} s"))
                if f['missing']:
                    left.append(f"{len(f['missing'])} of {TITLES[f['kind']]} without their files: {', '.join(f['missing'][:4])}{'...' if len(f['missing']) > 4 else ''}")
        if code or not facts:
            rows.append((name, False, f'did not end (code {code}): ' + next((l[7:] for l in said.splitlines() if l.startswith('heavy: ') and re.search('CAP|quick', l)), last)))
        return
    ok, what = not code, last
    if name == 'unit' and (m := re.search(r'passed=(\d+) failed=(\d+)', said)):
        what = f'{m[1]} passed, {m[2]} failed'
    elif name == 'odd' and (m := re.search(r'^\d+ pages, .*?(?=;)', said, re.M)):
        what = m[0]
        if code:
            bad += [(name, True, l) for l in said.splitlines() if re.match(r'\S.*: ', l) and not l.startswith('heavy')][:12]
    elif name == 'compare' and (m := re.search(r'^\d+ files, .* differences', said, re.M)):
        # other pixels may be what the change wants. Another end is not
        ends = [l for l in said.splitlines() if re.search(r': whole -> ', l) or (e := re.search(r', (\d+) pages -> (?:0, (\d+) pages)?', l)) and int(e[2] or 0) < int(e[1])]
        ok, what = not ends, m[0]
        bad += [(name, True, re.sub(r'\S*/', '', l)) for l in ends[:12]]
        bad += [(name, False, re.sub(r'\S*/', '', l)) for l in said.splitlines() if re.search(r'by up to \d+ of 255', l) and l not in ends][:5]
    elif not ok:
        bad.append((name, True, said[-1500:]))
    rows.append((name, ok, what))


def gate(a):
    begun, rows, bad, left = time.time(), [], [], []
    tree = os.path.abspath(a.tree or os.path.dirname(HERE))
    parts = [p for p in PARTS if not a.only or p in a.only.split(',')]
    with tempfile.TemporaryDirectory(dir='/var/tmp') as d:
        stop = lambda *_: sys.exit(143)
        signal.signal(signal.SIGTERM, stop)
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            base = None if a.old else subprocess.run(['git', '-C', tree, 'merge-base', 'HEAD', a.base], check=True, capture_output=True, text=True).stdout.strip()
            old = pool.submit(lambda: os.path.abspath(a.old) if a.old else engine_of(base, tree))
            new = pool.submit(lambda: os.path.abspath(a.new) if a.new else build(tree, os.path.join(d, 'sanguina'), 'build'))
            try:
                old, new = old.result(), new.result()
            except RuntimeError as e:
                sys.exit(str(e))
        rows.append(('build', True, f'in {time.time() - begun:.0f} s'))
        running, ended, asked = {}, [], time.time()

        def start(n, may=True):
            mb, threads, quick, command = PARTS[n]
            command = [{'OLD': old, 'NEW': new}.get(c, c) for c in command] if command else ['python3', os.path.join(HERE, 'gate.py'), '--look', n, '--old', old, '--new', new, *(['--name', a.name] if a.name else [])]
            # with an engine of main that was never measured it takes twice as long, over the 5 minutes of a quick job
            return heavy(n, mb, threads, may and quick and (bool(PARTS[n][3]) or os.path.exists(book_of(old, n))), command, tree)
        for n in parts:
            running[n] = start(n)
        try:
            with concurrent.futures.ThreadPoolExecutor(len(parts)) as pool:
                def wait(n):
                    try:
                        said = running[n].communicate(timeout=max(1, PATIENCE - time.time() + begun) if n == 'large' else None)[0]
                    except subprocess.TimeoutExpired:
                        running[n].terminate()
                        running[n].communicate()
                        return None
                    if 'was not quick' in said:         # what was measured of main is kept, and the rest is done again with more time
                        running[n] = start(n, False)
                        said = running[n].communicate()[0]
                    own = re.search(r'^{"seconds": (\d+)}', said, re.M)
                    ended.append((time.time() - asked, time.time() - asked - int(own[1]) if own else 0))
                    print(f'{n} done, {time.time() - begun:.0f} s', file=sys.stderr, flush=True)
                    return said
                for n, said in zip(parts, pool.map(wait, parts)):
                    if said is None:
                        left.append(f"{len(LARGE)} {TITLES[n]}, for the queue had no room for them in {PATIENCE // 60} minutes: {', '.join(sorted(LARGE))}")
                    else:
                        tell(n, running[n].returncode, said, rows, bad, left)
        finally:
            for p in running.values():
                if p.poll() is None:
                    p.terminate()       # heavy stops its command
    left += [f'{n}, as it was asked' for n in PARTS if n not in parts]
    print('\n'.join(table(rows, bad, left, time.time() - begun, max(ended)[1])))
    return not all(ok for _, ok, _ in rows)


def table(rows, bad, left, seconds, queued=0):
    yield from ('| Part | | |', '|---|---|---|')
    yield from (f"| {TITLES.get(n, n)} | {'passes' if ok else '**FAILS**'} | {what} |" for n, ok, what in rows)
    for title, kind in (('Worse', True), ('To look at, and it stops nothing', False)):
        if some := [f'- {TITLES.get(n, n)}: {what}' for n, k, what in bad if k == kind]:
            yield from ('', title + ':', *some)
    yield from ('', 'Not run: ' + ('; '.join(left) if left else 'nothing was left out') + '.', f"{'Passes' if all(ok for _, ok, _ in rows) else 'DOES NOT PASS'}, in {seconds / 60:.1f} minutes" + (f', {queued / 60:.1f} of them waiting for its turn' if queued > 20 else '') + '.')


# ---------------------------------------------------------------- the files and the answers

def fetch(url, a, n):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'curl/8', 'Range': f'bytes={a}-{a + n - 1}'}), timeout=60) as r:
        return r.read()


def packed(number):
    z = int(number[:4])
    return f'{COLLECTION}{z // 1000 * 1000:04d}-{z // 1000 * 1000 + 999:04d}/{z:04d}.zip'


def document(number, at, size, total):
    """One document of the collection, out of the middle of its zip."""
    b = fetch(packed(number), at, size + 1100)
    a = 30 + int.from_bytes(b[26:28], 'little') + int.from_bytes(b[28:30], 'little')
    data = b[a:a + size]
    if b[8:10] != b'\0\0':
        data = zlib.decompress(data, -15)
    if total and hashlib.sha256(data).hexdigest() != total:
        sys.exit(f'{number} is not the file that gate.txt says')
    return data


class Far(io.RawIOBase):
    """A zip that is far away, of which only the end is read."""
    def __init__(self, url):
        with urllib.request.urlopen(urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'curl/8'}), timeout=60) as r:
            self.size = int(r.headers['Content-Length'])
        self.url, self.at, self.begins = url, 0, max(0, self.size - (1 << 19))
        self.end = fetch(url, self.begins, 1 << 19)

    seekable = readable = lambda self: True
    tell = lambda self: self.at

    def seek(self, n, way=0):
        self.at = n + (0, self.at, self.size)[way]
        return self.at

    def read(self, n=-1):
        n = min(n if n >= 0 else self.size, self.size - self.at)
        b = self.end[self.at - self.begins:][:n] if self.at >= self.begins else fetch(self.url, self.at, n)
        self.at += len(b)
        return b


def find(number, page, why):
    i = next(i for i in zipfile.ZipFile(Far(packed(number))).infolist() if os.path.basename(i.filename) == number + '.pdf')
    data = document(number, i.header_offset, i.compress_size, None)
    print('internet', number, page, i.header_offset, i.compress_size, hashlib.sha256(data).hexdigest(), why)


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(f'{path}.{os.getpid()}', 'wb') as f:
        f.write(data)
    os.replace(f'{path}.{os.getpid()}', path)


def compute(seed, name, page):
    """An exact answer with the arena's own sums, its large pictures in files: it takes ten minutes or more, and 2 GB."""
    side = side_of(seed)
    import numpy as np, referencia as r

    class Mapped:
        def __getattr__(self, k):
            return getattr(np, k)

        def empty(self, shape, dtype=float, **k):
            if np.prod(shape) * np.dtype(dtype).itemsize < 3e8:
                return np.empty(shape, dtype, **k)
            with tempfile.NamedTemporaryFile(dir='/var/tmp') as f:
                return np.asarray(np.memmap(f.name, dtype, 'w+', shape=tuple(shape)))
    r.np, r.N = Mapped(), side
    im, alpha = r.ref_infinito(seed, page) if name == 'infinito' else (getattr(r, 'ref_' + name)(seed), None)
    im = (np.clip(r.con_sueltas(im, seed, name, page, alpha), 0, 1) * 255 + .5).astype(np.uint8)
    put(answer(seed, name, page), b'P6\n%d %d\n255\n' % im.shape[1::-1] + im.tobytes())


def write_small():
    """What is made here, and the everyday pages with their answers."""
    import odd
    for n, make in MADE.items():
        if not os.path.exists(f := where('made', None, slug(n) + '.pdf')):
            os.makedirs(os.path.dirname(f), exist_ok=True)
            odd.write(f + '.part', {'res': '', **make()})
            os.replace(f + '.part', f)
    side_of(SEED)
    for kind, *w in listed():
        if kind == 'everyday' and not os.path.exists(f := where('everyday', None, f'{w[0]}-{w[1]}.pdf')):
            import corrientes, numpy as np
            pdf, im = corrientes.pagina(int(w[0]), int(w[1]))[:2]
            im = np.asarray(im).round().clip(0, 255).astype(np.uint8)
            put(f[:-4] + '.ppm', b'P6\n%d %d\n255\n' % im.shape[1::-1] + im.tobytes())
            put(f, pdf)


def prepare():
    """All that is missing, each thing in its own job with its cap."""
    os.makedirs(DATA, exist_ok=True)
    if not os.path.exists(SCRIPTS):
        run = lambda *a: subprocess.run(['git', *a], check=True)
        run('clone', '-q', '--filter=blob:none', '--no-checkout', FROM, SCRIPTS + '.part')
        run('-C', SCRIPTS + '.part', 'sparse-checkout', 'set', '--no-cone', '/*', *('!' + n for n in NOT))
        run('-C', SCRIPTS + '.part', 'checkout', '-q', ARENA)
        os.rename(SCRIPTS + '.part', SCRIPTS)
    for kind, *w in listed():
        if kind == 'internet' and not os.path.exists(f := where('docs', None, w[0] + '.pdf')):
            put(f, document(w[0], int(w[2]), int(w[3]), w[4]))
    jobs = [('small', 1500, 1, [sys.executable if not os.path.exists(HEAVY) else 'python3', os.path.join(HERE, 'gate.py'), '--small'], None)]
    for kind, script in (('hostile', 'hostil.py'), ('conforme', 'conforme.py')):
        if not os.path.exists(d := where(kind, SEED)):
            jobs.append((kind, 2500, 1, ['python3', script, 'todos', '--semilla', str(SEED), '--out', d + '.part'], (d + '.part', d)))
    for seed, name, w in dict.fromkeys([(s, n, 0) for s in SEEDS for n in ('infinito', 'fractal')] + [(SEED, n, w) for n in HARD for w in WRITINGS.get(n, (0,))]):
        if not os.path.exists(f := hard(seed, name, w)):
            d = where('hard', seed, f'part-{name}-{w}')
            jobs.append((f'{name}-{seed}-{w}', 2500, 1, ['python3', 'generar.py', name, '--semilla', str(seed), '--escritura', str(w), '--out', d], (os.path.join(d, f'singularidad_{name}.pdf'), f)))
    for s in SEEDS:
        for n in ('infinito', 'fractal'):
            if not os.path.exists(answer(s, n, 1)):
                jobs.append((f'answer-{n}-{s}', 2500, 3, ['python3', os.path.join(HERE, 'gate.py'), '--compute', str(s), n, '1'], None))

    def one(job):
        name, mb, threads, command, move = job
        p = heavy(name, mb, threads, False, command, SCRIPTS, low=True)
        said = p.communicate()[0]
        if p.returncode:
            return f'{name} failed:\n{said[-800:]}'
        if move:
            os.replace(*move)
        return f'{name} is ready'
    def all_of(jobs):
        ok = True
        with concurrent.futures.ThreadPoolExecutor(4 if os.path.exists(HEAVY) else 1) as pool:
            for x in pool.map(one, jobs):
                print(x, flush=True)
                ok = ok and 'failed' not in x
        return ok
    # what main draws larger needs the files
    return not (all_of(jobs) and all_of([('larger', 4500, 4, ['python3', os.path.join(HERE, 'gate.py'), '--enlarge', engine_of('origin/main', os.path.dirname(HERE))], None)]))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('tree', nargs='?')
    p.add_argument('--old', help='the engine of main, if it is built')
    p.add_argument('--new', help='the engine of the change, if it is built')
    p.add_argument('--base', default='origin/main')
    p.add_argument('--only')
    p.add_argument('--name', help='of hostile, hard and cases, only those with any of these in their names, with commas')
    p.add_argument('--prepare', action='store_true')
    p.add_argument('--find', nargs=3, metavar=('ID', 'PAGE', 'WHY'))
    p.add_argument('--look', help=argparse.SUPPRESS)
    p.add_argument('--enlarge', help=argparse.SUPPRESS)
    p.add_argument('--small', action='store_true', help=argparse.SUPPRESS)
    p.add_argument('--compute', nargs=3, help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.find:
        return find(*a.find)
    if a.compute:
        return compute(int(a.compute[0]), a.compute[1], int(a.compute[2]))
    if a.enlarge:
        return enlarge_all(a.enlarge)
    if a.small:
        return write_small()
    if a.prepare:
        return prepare()
    if a.look:
        return look(a.look, a.old, a.new, a.name and a.name.split(','))
    if a.only and set(a.only.split(',')) - set(PARTS):
        sys.exit('the parts are ' + ', '.join(PARTS))
    return gate(a)


if __name__ == '__main__':
    sys.exit(main())
