"""gate.py [TREE] [--old ENGINE] [--only PART,...]: the quick gate. Runs on a change what has stopped a version before, against main, and ends
with a table: what passes, what got worse, and what was not run. Its code is 0 if all passes, 1 if something got worse, and 2 if nothing did
but not all of it was run. docs/gate.md says how to use it and how to add a case.

  gate.py                        this checkout, as it is now, against the commit where it left origin/main
  gate_files.py                  before the first one: writes or downloads the files and the answers
  gate.py --only hostile,hard    only those parts: build is always done. The parts are in PARTS

Each page is drawn once with the change. What main takes and how far it is from the answer is kept for each engine. Only what looks worse is
measured again, both engines by turns, and the least of each counts."""
import argparse, array, base64, concurrent.futures, functools, glob, hashlib, json, os, random, re, shutil, signal, subprocess, sys, tempfile, threading, time, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'arena')]
import kept
from monsters import together

ARENA = '0489c056e8e239477f9dff6a7e76b06c885acf33'     # the commit of the arena whose scripts write the files: theirs are in folders with its name, for the gate of an older commit may still run
SEED = 512907364        # of the hostile files, of conformance and of the hard pages
SEEDS = (SEED, 647351059, 792533160, 904417731, 344430630, 525608750)      # of infinito and fractal
DEEP = (1, 982335, 999999)      # the pages of infinito that the arena draws
ANSWERED = (SEED, 647351059, 344430630)         # the seeds of which there is an answer for all three
NOBODY = {'pergamino', 'malla', 'gigapixel'}    # hard pages of which nobody has an answer: for their time, their memory and being whole
KINDS = {'hostile': {'hostile': 314}, 'large': {'large': 4, 'conformance': 1}, 'hard': {'exact': 18, 'hard': 16}, 'cases': {'conformance': 488, 'case': 1}}    # of each part, and how many pages at least
# of the other hard pages, those drawn here, and the writings of each
HARD = {'babel': (1, 2), 'oraculo': (1,), 'firmamento': (1,), 'enigma': (1,), 'guiones': (1,), 'ovillo': (1,), 'cebolla': (1,), 'pergamino': (1,),
        'helipuerto': (1,), 'abismo': (1,), 'malla': (1,), 'gigapixel': (1,)}
WRITINGS = {'abismo': (0, 1, 2, 3)}
LARGE = {'hostile': {'contenidos_gigas', 'letras_en_su_sitio', 'runlength_cuatro', 'tinta_guiones'},
         'conforme': {'cinco_forms_blancos'}}       # what takes over 1.9 GB: in a job of their own, that may find no room
SLOW = {'torres_de_grupos': 80}   # seconds for a hostile file that main ends, but so near its 30 that the work beside it would decide
SHORT = 8               # seconds for a page that main leaves at its 30: a change cannot make it worse but in memory, or by not ending
PATIENCE = 600          # seconds from the start after which the large ones are left out, and the table says it
DATA = os.path.join(kept.CACHE, 'gate')
SCRIPTS = os.path.join(DATA, 'arena-' + ARENA[:8])
WRITTEN = f'{SEED}-{ARENA[:8]}'     # the folder of the hostile files and of conformance
LARGER = 4              # an answer that nobody can compute is the drawing of main so many times larger, made small
BLOCK = 16              # pixels: a fault of a few of them is lost in the mean of a page, and not in that of its worst square
TIMES, SECONDS, MORE = 3, .5, 100       # worse: over so many times what main takes, and so many seconds, or so many MB
SQUARE = 4              # levels that a square of BLOCK pixels may move away from its answer
AGAIN = 100             # seconds that measuring again may take, once all is drawn
CLOCK, PAUSE = 150, 5   # seconds for all the pages that are drawn by turns with main, together, and between two turns if main had no room either
ROUNDS = 3              # turns in which the change has to be slower than main beside it, if it is so only by the clock
HEAVY = shutil.which('heavy') or os.path.expanduser('~/.local/bin/heavy')
# name: megabytes, threads, whether it is a quick one for the queue, and the command. The hostile ones fit beside another long job of 3 GB
PARTS = {'unit': (1300, 2, True, ['blood', 'test', '--release', '--timeout', '90']),
         'smoke': (200, 1, True, ['python3', 'test/smoke.py', 'NEW']),
         'odd': (1100, 3, True, ['python3', 'test/odd.py', 'NEW']),
         'compare': (600, 3, True, ['python3', 'test/compare.py', 'OLD', 'NEW', '--all']),
         'hostile': (2000, 4, False, None),
         'large': (2500, 3, False, None),
         'hard': (1800, 3, True, None),
         'cases': (1000, 3, True, None),
         'count': (600, 1, True, None)}
TITLES = {'build': 'build', 'unit': 'unit tests', 'smoke': 'smoke.py', 'odd': 'odd.py', 'compare': 'compare.py --all', 'hostile': 'hostile files', 'large': 'hostile files of over 1.9 GB',
          'conformance': 'conformance', 'exact': 'infinito and fractal', 'hard': 'other hard pages', 'case': 'faults of before', 'count': 'instructions'}
# light pages whose instructions are counted, one of each kind: files of corpus.txt, and two made here. In `strips` most of the work is in what joins them
COUNTED = {'text': 'TAMReview', 'table': 'issue6127', 'JPEG': 'cmykjpeg', 'JPEG 2000': 'jpx_subsampling', 'shading': 'perf_shadings_axial_radial', 'blends': 'blendmode',
           'pattern': 'tiling_patterns_variations', 'form': 'prefilled_f1040', 'clips': 'perf_paths_clips',
           'strips': lambda: dict(side=100, text='\n'.join(f'q 90 0 0 .45 5 {5 + i * .45:.2f} cm /I{i % 4} Do Q' for i in range(200)), res='/XObject<<%s>>' % ''.join(f'/I{i} {i + 5} 0 R' for i in range(4)),
                                  more=[('/Subtype/Image/Width 4/Height 2/BitsPerComponent 8/ColorSpace/DeviceGray', bytes(33 + (x * 7 + i * 11) % 90 for x in range(8))) for i in range(4)]),
           'empty': lambda: dict(side=100, text='')}
SMALL = 400             # pixels of their longest side
ONE, COUNTING = 60, 90  # seconds for one of them, and for all: they take 1 and 20
ALL_MORE, PAGE_MORE = .02, .05  # what is told: all of them together, and a page or the writing of the drawings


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


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(f'{path}.{os.getpid()}', 'wb') as f:
        f.write(data)
    os.replace(f'{path}.{os.getpid()}', path)


def tasks(part):
    """What is drawn: a dict for each page. `answer` is a picture, or None, or 'larger' if main has to draw it; `target` is a colour of conformance."""
    def one(kind, name, pdf, page=1, side=1000, **k):
        return dict(kind=kind, name=name, pdf=pdf, page=page, side=side, **{'threads': 2, 'limit': 30, 'answer': None, **k})
    def conformance(large):
        if not os.path.exists(where('conforme', WRITTEN, 'objetivos.json')):
            return []
        # three of them take almost 30 s here with a thread, and are right: with that limit the work beside them would decide
        return [one('conformance', n, f, side=side_of(SEED), threads=1, limit=80, target=True) for f in sorted(glob.glob(where('conforme', WRITTEN, '*.pdf')))
                if ((n := os.path.basename(f)[:-4]) in LARGE['conforme']) == large]
    if part in ('hostile', 'large'):
        got = [one(part, n, f, limit=SLOW.get(n, 30)) for f in sorted(glob.glob(where('hostile', WRITTEN, '*.pdf'))) if ((n := os.path.basename(f)[:-4]) in LARGE['hostile']) == (part == 'large')]
        return got + conformance(True) * (part == 'large')
    got = []
    if part == 'hard':
        for s in SEEDS:
            got += [one('exact', f'{n} {s} p{p}', hard(s, n), p, side_of(s), limit=80, answer=answer(s, n, p))
                    for n, ps in (('infinito', DEEP), ('fractal', (1,))) for p in ps if p == 1 or s in ANSWERED]
        for n, ps in HARD.items():
            for w in WRITINGS.get(n, (0,)):
                got += [one('hard', f'{n} p{p}' + f' writing {w}' * bool(w), hard(SEED, n, w), p, side_of(SEED), limit=80, threads=3 if n == 'firmamento' else 2,
                            answer='larger' if n == 'abismo' else None if n in NOBODY else answer(SEED, n, p)) for p in ps]
        return with_larger(got)
    got += conformance(False)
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


def cells(far):
    """How far a page of JBIG2 is, from how far each of its cells is: the worst says if it is right, and all that are wrong say how wrong."""
    return sum(d for d in far if d > 1) or max(far)


def aims():
    """What judges a page of conformance, with the arena's own sums: how far it is, in times what the arena allows. Up to 1 it is right."""
    side_of(SEED)
    import conformidad as c, conforme_fallos, numpy as np
    tests, seed = c.importar_pruebas(where('conforme', WRITTEN))
    with open(where('conforme', WRITTEN, 'objetivos.json')) as f:
        also = json.load(f).get('tambien', {})

    def judge(name, im):
        aim, zones = tests[name][2], conforme_fallos.ZONAS.get(name)
        if aim is None:
            return cells([d / c.UMBRAL_JBIG2 for _, d in c.casillas_jbig2(name, seed, im)])
        mean = c.color_zonas(im, zones) if zones else c.color_centro(im)
        return min(np.abs(mean - np.array(a, float)).mean() for a in (aim, *also.get(name, ()))) / c.UMBRAL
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


if os.path.exists('/proc/self/cmdline'):
    with open('/proc/self/cmdline') as f:
        ME = f.read()


def measure_once(exe, t, folder, cap, crowded=lambda mb: False):
    """Draws it, and says what it took: {cpu, wall, mb, end, partial, blank, far}. It is stopped past `cap` MB, or late."""
    pages, threads = t.get('pages', [t['page']]), t['threads']
    pre = tempfile.mktemp(dir=folder)
    side = t['side'] or max(ppm(t['answer']).shape)
    with open(pre + '.log', 'w+') as log:
        begun = time.time()
        p = subprocess.Popen([exe, t['pdf'], str(side), pre, *map(str, pages)], stdout=log, stderr=subprocess.STDOUT,
                             env={**os.environ, 'BLOOD_THREADS': str(threads), 'SANGUINA_LIMIT': str(t['limit'])})
        why, mb, own, file = '', 0, 0, 0
        while not (got := os.wait4(p.pid, os.WNOHANG))[0]:
            try:
                with open(f'/proc/{p.pid}/cmdline') as f, open(f'/proc/{p.pid}/status') as g:
                    # at first it is a copy of this program, with its memory, and not the engine yet: a page of 7 MB was of 177. What the system says at
                    # the end counts that too
                    said = f.read() != ME and g.read() or ''
                top, now, mapped = (int(re.search(k + r':\s+(\d+)', said)[1]) >> 10 for k in ('VmHWM', 'RssAnon', 'RssFile'))
                # without the pages of the PDF, which is mapped: near the cap of the job the system takes them back, and gigapixel, with 40 MB of its own, was
                # of 1773 MB or of 2689. What is between two looks is in the most that there was
                own, file = max(own, now), max(file, mapped)
                mb = max(own, top - file)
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
    # an engine that could not write, or said nothing: of a file that it cannot read it says an error
    r['drawn'] = bool(why) or os.path.exists(f'{pre}_p{pages[-1]}.ppm') or '"error"' in said or r['partial']
    if not r['drawn'] and not end:
        r['end'] = NOT_DRAWN
    out = f'{pre}_p{pages[-1]}.ppm'
    if os.path.exists(out) and not why:       # one that was stopped may be half written
        im = ppm(out)
        r['blank'] = bool((im == 255).all())      # white: one of another colour may be the right answer
        if 'target' in t:
            off = float(t['judge'](im))
            r.update(far=(0, '') if off <= 1 else (255, ''), off=round(off, 2))
        elif t['answer']:
            r['far'] = far(im, ppm(t['answer']))
    elif t['answer'] or 'target' in t:
        r.update(far=(255, ''), off=None)
    for f in glob.glob(pre + '*'):
        os.remove(f)
    return r


NOTHING = {}    # not measured yet
NOT_DRAWN = 'draws nothing and does not say why'


def least(a, b, mb=min):
    """The best of two measures of the same page. But a crash stays: a busy computer makes none. `mb` is max for main: one
    lucky measure of its memory would stop every change from then on."""
    if a is NOTHING:
        return b
    near = min((a, b), key=lambda x: (x['far'][0], x.get('off') or 1e9)) if a['far'] and b['far'] else {}
    return dict(a, cpu=min(a['cpu'], b['cpu']), wall=min(a['wall'], b['wall']), mb=mb(a['mb'], b['mb']), end=next((x['end'] for x in (a, b) if x['end'].startswith('stops')), a['end'] and b['end']), partial=a['partial'] and b['partial'],
                blank=a['blank'] and b['blank'], far=near.get('far'), **({'off': near['off']} if 'off' in near else {}))


def worse(old, new, times=TIMES, seconds=SECONDS, slack=.03):
    """What the change does worse with a page: a list of texts."""
    w = []
    if new['end'] and not old['end']:
        w.append(new['end'])
    for k, name in (('cpu', 'of processor'), ('wall', 'by the clock')):
        if new[k] > old[k] * times and new[k] > old[k] + seconds:
            w.append(f'{old[k]:.2f} -> {new[k]:.2f} s {name}')
            break
    if new['mb'] > old['mb'] + MORE:
        w.append(f"{old['mb']} -> {new['mb']} MB")
    return w + looks_worse(old, new, slack)


def looks_worse(old, new, slack=.03):
    """Of those, what is seen in the page."""
    w = [what for what in ('partial', 'blank') if new[what] and not old[what]]
    if old['far'] and new['far'] and not new['end']:
        (a, b), (c, d) = old['far'], new['far']
        # a fault of a few letters is lost in the mean, and under another fault in the worst square: each square is compared with itself
        more = max(((y - x, x, y) for x, y in zip(squares(b), squares(d)) if y > x * 1.25 + SQUARE * 100), default=None)
        if c == 255 and a < 255:
            w.append('wrong' if a == 0 else 'not drawn, or of another size')
        elif c == a == 255 and old.get('off'):      # of conformance, wrong in main too
            if not new.get('off'):
                w.append('not drawn')
            elif new['off'] > old['off'] * 1.1 + slack:
                w.append(f"wrong in main too, and farther: {old['off']:.2f} -> {new['off']:.2f} times what the arena allows")
        elif c > a * 1.1 + slack or more:
            w.append(f'{a:.3f} -> {c:.3f} levels from the answer' + (f', and {more[1] / 100:.1f} -> {more[2] / 100:.1f} in a square' if more else ''))
    return w


def waits(old, new, limit, times=TIMES, seconds=SECONDS):
    """Whether the change is worse only by the clock: with the processor of before, it is slower, or our own limit of time stopped it. The fault may be
    of the computer, if others had it."""
    rest = {**new, 'wall': old['wall']}
    if new['partial'] and new['wall'] > limit * .9:
        rest.update({k: old[k] for k in ('partial', 'blank', 'far')})
    return bool(worse(old, new, times, seconds)) and not worse(old, rest, times, seconds)


def by_turns(draw, a, bad, spent):
    """A page that is worse only by the clock, again with both engines, one beside the other: what slows one slows both. `draw(old)` draws it, `a` is the
    best of main, `bad(a, b)` what is worse, and `spent` the seconds that all the pages have taken. Gives what main and the change took in the last turn;
    True if the change crashed, or was the slower one in ROUNDS of them, False if once it was as before, and None if there was no time to tell; in how
    many turns it was the slower one, and how many there were."""
    against = turn = 0
    while True:
        begun = time.time()
        got = {main: draw(main) for main in ((False, True) if turn % 2 else (True, False))}
        r, b, turn = got[True], got[False], turn + 1
        a = least(a, r, max)
        slower = bool(bad(r, b))
        against += slower
        spent[0] += time.time() - begun
        if b['end'].startswith('stops') and not a['end']:      # seen once is enough: a busy computer makes none
            return r, b, True, against, turn
        if not bad(a, b):
            return r, b, False, against, turn
        if against == ROUNDS:
            return r, b, True, against, turn
        if not slower:
            if spent[0] > CLOCK:        # one that is slower each time is followed to its end: there are not many turns left
                return r, b, None, against, turn
            time.sleep(PAUSE)
            spent[0] += PAUSE


def partly(old, new):
    """A page that comes nearer to its answer only in some of the squares that were far: a code or a table that is now uneven (PR 166)."""
    if not (old['far'] and new['far'] and old['far'][1] and new['far'][1]):
        return ''
    far = [(x, y) for x, y in zip(squares(old['far'][1]), squares(new['far'][1])) if x > 1000]
    less = sum(y < x * .75 for x, y in far)
    return f'nearer in only {less} of the {len(far)} squares that were far: see that it is even' if 0 < less < len(far) * .75 else ''


def unsteady(old, new, drawn, slack=.03):
    """What was seen in some of the drawings of the change and not in another: the least of them hides it. It may be a race, or the clock."""
    # without the figures, that may be others each time
    seen = lambda d: {re.sub(r', and [\d.]+ -> [\d.]+ in a square|[\d.]+', '', w): w for w in looks_worse(old, d, slack)}
    always, each = seen(new), [seen(d) for d in drawn]
    some = {k: w for s in reversed(each) for k, w in s.items() if k not in always}
    return '; '.join(f'{w} in {n} of {len(drawn)} drawings, and right in another' for k, w in some.items() if (n := sum(k in s for s in each)) < len(drawn))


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


def book_of(exe, part):
    # `own`: the gates of before counted the pages of the PDF too, and their figures are not for this one
    return where('old', None, f'{kept.engine(exe)[:16]}-{part}-own.json')


def look(part, old, new, only):
    """All the pages of a part with both engines: what is printed is a line of JSON for each thing to tell."""
    started = time.time()
    # the hard pages are drawn the same each time, and all that they lose is many small things
    slack = lambda t: .005 if t['kind'] in ('exact', 'hard') else .03
    bad_of = lambda t, a, b, *limits: worse(a, b, *limits, slack=slack(t))
    room = [int(os.environ.get('HEAVY_THREADS') or 4), int(os.environ.get('HEAVY_MEMORY') or 3 << 30) / (1 << 30) * .85]
    todo, files, answers, seen = [], {}, {}, {}
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))      # so that its folder goes with it
    for t in tasks(part):
        seen[t['kind']] = seen.get(t['kind'], 0) + 1
        if only and not any(o in t['name'] for o in only):
            continue
        here = not t['answer'] or t.get('larger') or os.path.exists(t['answer'])
        if not os.path.exists(t['pdf']) or not here and not t['side']:
            files.setdefault(t['kind'], []).append(t['name'])
            continue
        if not here:
            answers.setdefault(t['kind'], []).append(t['name'])
            t['answer'] = None
        todo.append(t)
    for kind, least_of in KINDS[part].items():
        if seen.get(kind, 0) < least_of:
            files.setdefault(kind, []).append(f'{least_of - seen.get(kind, 0)} of {least_of}')
    if any(t['kind'] == 'conformance' for t in todo):
        judge, pages = aims()
        for t in todo:
            if t['kind'] == 'conformance':
                t['judge'], t['pages'] = functools.partial(judge, t['name']), pages.get(t['name'], [1])
    book = book_of(old, part)
    had = json.load(open(book)) if os.path.exists(book) else {}
    lock = threading.Lock()
    key = lambda t: ' '.join(map(str, [t['kind'], t['name'], t['side'], t['threads'], os.path.relpath(t['pdf'], DATA), os.path.getsize(t['pdf']), t['answer'] and int(os.path.getmtime(t['answer']))]))

    def note(t, r):
        if r['end'] in (NOT_DRAWN, 'stops with -9', 'stops with -15'):
            return r        # a full disk, an engine that is none, or somebody who stopped it: it says nothing of the page
        with lock:          # written each time: what was measured is not lost if the job is stopped
            had[key(t)] = r
            # another gate may have measured the same engine meanwhile
            put(book, json.dumps({**(json.load(open(book)) if os.path.exists(book) else {}), **had}).encode())
        return r

    with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR', '/var/tmp'), ignore_cleanup_errors=True) as folder:
        for t in todo:
            if t.get('larger') and not os.path.exists(t['answer']):      # of a case just added: gate_files.py makes those of the heavy pages
                enlarge(old, t, folder)
        known = {t['name']: had.get(key(t)) for t in todo}
        for t in todo:      # kept by a gate that did not say how far a wrong page of conformance is
            if 'target' in t and (k := known[t['name']]) and k['far'] and k['far'][0] and 'off' not in k:
                known[t['name']] = None
        # what another engine took says which fit together, until this one is measured
        others = {}
        for f in sorted(glob.glob(where('old', None, f'*-{part}-own.json')), key=os.path.getmtime):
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
            b = measure(new, t, folder, most(a))
            if a['cpu'] > max(b['cpu'] * 1.5, b['cpu'] + .3) or a['partial'] and not b['partial']:
                # main was measured once, maybe at a busy moment, and that would hide a slower change from then on
                a = note(t, {**least(a, measure(old, t, folder, 4000), max), **({'short': True} if a.get('short') else {})})
            return a, b

        todo.sort(key=lambda t: -about[t['name']]['wall'])      # the long ones first: at the end they would be alone
        got = [f.result() for f in together(todo, [(t['threads'], (about[t['name']]['mb'] + 50) / 1024) for t in todo], room, 8, both)]
        # what looks worse, by turns
        begun = time.time()

        def turns(job):
            t, a, b = job
            drawn = [b]
            if b['partial'] and b['wall'] > t['limit'] * .9 and not b['end']:
                # stopped by the clock, maybe only for the work beside it: with more time for both, what they take says it
                t, a, b = {**t, 'limit': t['limit'] * 3}, NOTHING, NOTHING
            for i in range(3):
                # once more is enough for what is twice past the limit, and for a distance or a memory: they are the same each time
                if a is not NOTHING and not bad_of(t, a, b, 2, .3) or i and bad_of(t, a, b, TIMES * 2) or time.time() - begun > AGAIN * (1 if i else 2):
                    break
                for e in ((new, old) if i % 2 else (old, new)):      # main first: the cap of the change comes from what main takes
                    r = measure(e, t, folder, 4000 if e == old else most(job[1] if a is NOTHING else a))
                    a, b = (least(a, r, max), b) if e == old else (a, least(b, r))
                    drawn += [r] * (e == new)
            if a is not NOTHING and t['limit'] == job[0]['limit']:
                note(t, dict(a, **({'short': True} if job[1].get('short') else {})))
            return (t, a, b, drawn) if NOTHING not in (a, b) else (*job, drawn)
        bad = [(t, a, b) for t, (a, b) in zip(todo, got) if bad_of(t, a, b, 2, .3)]
        clock = [(*j, [j[2]]) for j in bad if waits(j[1], j[2], j[0]['limit'], 2, .3)]
        bad = [j for j in bad if not waits(j[1], j[2], j[0]['limit'], 2, .3)]
        gone = [f.result() for f in together(bad, [(3, 3 if b['mb'] > 1000 else 1) for _, _, b in bad], room, 2, turns)]
        clock += [j for j in gone if waits(j[1], j[2], j[0]['limit'])]
        gone = [j for j in gone if not waits(j[1], j[2], j[0]['limit'])]
        # worse only by the clock: alone, when all the others are done
        spent, sure = [0], 0
        for t, a, b, drawn in clock:
            if not bad_of(t, a, b):
                continue
            r, c, slower, against, turn = a, b, None, 0, 0
            if spent[0] <= CLOCK and sure < 3:      # three are enough to stop a change
                def draw(main):
                    x = measure(old if main else new, t, folder, 4000 if main else most(a))
                    if main:
                        note(t, {**least(a, x, max), **({'short': True} if a.get('short') else {})})
                    else:
                        drawn.append(x)
                    return x
                r, c, slower, against, turn = by_turns(draw, a, lambda x, y: bad_of(t, x, y), spent)
            sure += slower is True
            if slower is False:
                what = [f'worse than main beside it in {against} of {turn} turns, and as before in another'] * bool(against) + [unsteady(a, c, drawn, slack(t))]
            else:
                how = (f"only by the clock, and the computer had no room to tell: beside it main took {r['wall']:.2f} s" if turn else 'only by the clock, and it was not drawn again') if slower is None \
                    else f'in turn {turn} with main beside it' if c['end'].startswith('stops') else f'in {ROUNDS} turns with main beside it'
                what = ['; '.join(bad_of(t, r, c) or bad_of(t, a, c)) + ', ' + how]
            if what := '; '.join(filter(None, what)):
                print(json.dumps({'kind': t['kind'], 'name': t['name'], 'why': t.get('why', ''), 'bad': bool(slower), 'untold': slower is None, 'what': what}))
        for t, a, b, drawn in gone:
            full = bad_of(t, a, b)
            some = full or [w for w in bad_of(t, a, b, 2, .5) if 'clock' not in w]
            if some:
                print(json.dumps({'kind': t['kind'], 'name': t['name'], 'why': t.get('why', ''), 'bad': bool(full), 'what': '; '.join(some)}))
            if what := unsteady(a, b, drawn, slack(t)):
                print(json.dumps({'kind': t['kind'], 'name': t['name'], 'why': t.get('why', ''), 'bad': False, 'what': what}))
        for t, (a, b) in zip(todo, got):
            if t.get('why', '').startswith('even') and (what := partly(a, b)):
                print(json.dumps({'kind': 'case', 'name': t['name'], 'why': t['why'], 'bad': True, 'what': what}))
        for t, (a, b) in zip(todo, got):
            if a['end'] == NOT_DRAWN:
                print(json.dumps({'kind': t['kind'], 'name': t['name'], 'why': '', 'bad': True, 'what': 'main itself ' + NOT_DRAWN}))
        for kind, names in files.items():
            print(json.dumps({'kind': kind, 'name': 'files that are not here', 'why': '', 'bad': True, 'what': ', '.join(names[:5]) + ('...' if len(names) > 5 else '')}))
        for kind in dict.fromkeys([t['kind'] for t in todo] + list(files)):
            n = [(a, b) for t, (a, b) in zip(todo, got) if t['kind'] == kind]
            d = [b['far'][0] - a['far'][0] for a, b in n if a['far'] and b['far']]
            print(json.dumps({'kind': kind, 'pages': len(n), 'cpu': [round(sum(x[i]['cpu'] for x in n), 1) for i in (0, 1)], 'nearer': sum(x < -.005 for x in d), 'farther': sum(x > .005 for x in d),
                              'main_too': [t['name'] for t, (a, b) in zip(todo, got) if t['kind'] == kind == 'conformance' and a['far'][0] == b['far'][0] == 255],
                              'unanswered': answers.get(kind, [])}))
    print(json.dumps({'seconds': round(time.time() - started)}))
    for f in sorted(glob.glob(where('old', None, '*.json')), key=os.path.getmtime)[:-40]:
        os.remove(f)


# ---------------------------------------------------------------- the instructions

class Late(Exception):
    pass


def late(*_):
    raise Late


def tools():
    """What decides the count besides the engine and the page: another libc may copy memory in another way."""
    with open('/proc/self/maps') as f:
        libc = re.search(r'/\S*/libc\.so\S*', f.read())
    return subprocess.run(['valgrind', '--version'], capture_output=True, text=True).stdout.strip() + ' ' + (kept.total(libc[0]) if libc else '')


def count_page(exe, pdf, side):
    """[instructions, pixels] of its first page with one thread, or None. The same engine gives the same again, however busy the computer is.
    One that passes its time ends the part, for the others would too."""
    with tempfile.TemporaryDirectory(dir='/var/tmp') as d:
        try:
            r = subprocess.run(['valgrind', '--tool=cachegrind', '--cache-sim=no', '--cachegrind-out-file=/dev/null', exe, pdf, str(side), os.path.join(d, 'p'), '1'], capture_output=True, text=True,
                               errors='replace', timeout=ONE, env={**os.environ, 'BLOOD_THREADS': '1', 'SANGUINA_LIMIT': '900'})
        except subprocess.TimeoutExpired:
            raise Late
    n, px = re.search(r'I +refs: +([\d,]+)', r.stderr), re.search(r'"px":\[(\d+),(\d+)\]', r.stdout)
    return [int(n[1].replace(',', '')), int(px[1]) * int(px[2])] if n and px and not r.returncode else None


def count(old, new):
    """The instructions of the pages of COUNTED with both engines. Those of main are kept."""
    import compare, odd
    started = time.time()
    if not shutil.which('valgrind'):
        return print(json.dumps({'kind': 'count', 'row': 'not counted: there is no valgrind here'}))
    book, files = book_of(old, 'count'), {os.path.basename(f[0]): f for f in compare.corpus(True)}
    had = json.load(open(book)) if os.path.exists(book) else {}
    got = {}
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))      # so that its folders go with it
    signal.signal(signal.SIGALRM, late)
    signal.alarm(COUNTING)
    try:
        with tempfile.TemporaryDirectory(dir='/var/tmp') as d:
            here = f'{kept.fonts()} {tools()}'
            for name, what in COUNTED.items():
                if callable(what):
                    odd.write(pdf := os.path.join(d, name + '.pdf'), what())
                else:
                    pdf = compare.bring(files[what + '.pdf'])
                for side in (SMALL, SMALL // 2) if name == 'empty' else (SMALL,):
                    key = ' '.join([name, str(side), kept.total(pdf), here])
                    if not had.get(key):
                        had[key] = count_page(old, pdf, side)
                    got[name if side == SMALL else 'smaller'] = had[key], count_page(new, pdf, side)
        facts = list(counted(got))
    except Late:
        facts = [{'row': f'not counted: it was late after {len(got)} of {len(COUNTED) + 1} drawings'}]
    finally:
        signal.alarm(0)
        put(book, json.dumps(had).encode())
    for f in facts:
        print(json.dumps({'kind': 'count', **f}))
    print(json.dumps({'seconds': round(time.time() - started)}))


def counted(got):
    """What is said of {page: (of main, of the change)}. The writing of a drawing is so many instructions for each pixel, whatever is in it: two empty pages
    of another size say how many. A page is compared without them, or a change in the writing would be one in all the pages."""
    lost = [n for n, two in got.items() if None in two]
    if 'empty' in lost or 'smaller' in lost:
        yield {'row': 'not counted: an empty page could not be'}
        return
    each = [(a[0] - b[0]) / (a[1] - b[1]) for a, b in zip(got['empty'], got['smaller'])]
    pages = {n: two for n, two in got.items() if n not in lost and n not in ('empty', 'smaller')}
    bare = {n: [x[0] - e * x[1] for x, e in zip(two, each)] for n, two in pages.items()}
    whole, rest = ([sum(x[i][0] if of is pages else x[i] for x in of.values()) for i in (0, 1)] for of in (pages, bare))
    up = lambda two: two[1] / two[0] - 1
    both = f'{whole[0] / 1e6:.1f} -> {whole[1] / 1e6:.1f} million ({up(whole):+.1%}); {up(rest):+.1%} without the writing of the drawings'
    yield {'row': f'{len(pages)} light pages, {both}, which is {each[0]:.1f} -> {each[1]:.1f} for each pixel'}
    if up(whole) > ALL_MORE or up(rest) > ALL_MORE:
        yield {'what': f'all the pages together: {both}'}
    if up(each) > PAGE_MORE:
        yield {'what': f'the writing of the drawings: {each[0]:.1f} -> {each[1]:.1f} for each pixel ({up(each):+.1%})'}
    for n, two in bare.items():
        if up(two) > PAGE_MORE:
            yield {'what': f'{n}: {two[0] / 1e6:.1f} -> {two[1] / 1e6:.1f} million ({up(two):+.1%}), without the writing'}
    if lost:
        yield {'what': 'could not be counted: ' + ', '.join(lost)}


# ---------------------------------------------------------------- the jobs

JOBS, STOPPED = [], []


def heavy(name, mb, threads, quick, command, cwd=None, low=False, **k):
    """Through the queue, if this computer has it."""
    if os.path.exists(HEAVY):
        command = [HEAVY, 'gate-' + name, *(['-q'] if quick else ['-p', 'low'] if low else []), '-m', f'{mb}M', '-t', str(threads), '--', *command]
    with TURN:
        if STOPPED:
            raise SystemExit(143)
        JOBS.append(p := subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', **k))
    return p


def stop(*_):
    """Ends the jobs first: leaving waits for the threads, and those for the jobs."""
    STOPPED.append(True)
    for p in JOBS:
        if p.poll() is None:
            p.terminate()       # heavy stops its command
    sys.exit(143)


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


CHANGED = re.compile(r'(?:\.pdf|\(\d+_p\d+\)): (.*?) -> ([^;]*)')        # a line of compare.py, of a file or of a page


def ends_worse(old, new):
    """Whether what compare.py says of a file ('exit 0, 3 pages', 'exit 1, no pages', 'more than 200 s') or of a page is worse than it was."""
    def good(x):
        if x in ('whole', 'partial') or not re.match(r'exit |more than ', x):
            return 3, {'whole': 2, 'partial': 1}.get(x, 0)
        pages = re.match(r'exit [01], (\d+) pages$', x)
        return 3 if re.match(r'exit [01]\b', x) else 0, int(pages[1]) if pages else 0
    return good(new) < good(old)


def facts_of(said):
    """The lines of JSON of a part, and whether one is cut."""
    facts, cut = [], False
    for l in said.splitlines():
        if l.startswith('{'):
            try:
                facts.append(json.loads(l))
            except ValueError:
                cut = True
    return [f for f in facts if 'kind' in f], cut


def tell(name, code, said, rows, bad, left):
    """Reads what a part said: rows of the table, what got worse, and what was not run."""
    last = ' '.join([l for l in said.splitlines() if l.strip() and not l.startswith('heavy: ')][-1:])[:200]
    if name == 'count':         # it stops nothing, also if it does not end
        facts, _ = facts_of(said)
        bad += [(name, False, f['what']) for f in facts if 'what' in f]
        rows.append((name, True, next((f['row'] for f in facts if 'row' in f), f'not counted: it did not end (code {code}): {last}')))
        return
    if PARTS[name][3] is None:
        facts, cut = facts_of(said)
        for f in facts:
            if 'pages' not in f:
                bad.append((f['kind'], f['bad'], f"{f['name']}: {f['what']}" + f" ({f['why']})" * bool(f['why'])))
        for kind in dict.fromkeys(f['kind'] for f in facts):
            if names := [f['name'] for f in facts if f['kind'] == kind and f.get('untold')]:
                left.append(f"whether {len(names)} of {TITLES.get(kind, kind)} are slower, for the computer was busy: {', '.join(names[:12])}{'...' if len(names) > 12 else ''}")
        for f in facts:
            if 'pages' in f:
                n = sum(b.get('bad', False) for b in facts if b['kind'] == f['kind'])
                rows.append((f['kind'], not n, f"{f['pages']} pages, {n} worse" + (f", {f['nearer']} nearer and {f['farther']} farther" if f['nearer'] or f['farther'] else '')
                             + f"; processor {f['cpu'][0]} -> {f['cpu'][1]} s"
                             + (f"; wrong in main too, {len(f['main_too'])}: {', '.join(f['main_too'])}" if f['main_too'] else '')))
                if f['unanswered']:
                    left.append(f"the distance of {len(f['unanswered'])} of {TITLES[f['kind']]}, whose answers are not on this computer: {', '.join(f['unanswered'][:12])}{'...' if len(f['unanswered']) > 12 else ''}")
        if code or cut or not facts:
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
        ends = [l for l in said.splitlines() if (e := CHANGED.search(l)) and ends_worse(e[1], e[2]) or l.endswith('): only drawn by one')]
        ok, what = not ends, m[0]
        bad += [(name, True, re.sub(r'\S*/', '', l)) for l in ends[:12]]
        # those of another size come first there, and then the farthest
        bad += [(name, False, re.sub(r'\S*/', '', l)) for l in said.splitlines() if re.search(r'by up to \d+ of 255|another size$', l) and l not in ends][:5]
    elif not ok:
        bad.append((name, True, said[-1500:]))
    rows.append((name, ok, what))


def gate(a):
    begun, rows, bad, left = time.time(), [], [], []
    tree = os.path.abspath(a.tree or os.path.dirname(HERE))
    parts = [p for p in PARTS if not a.only or p in a.only.split(',')]
    if a.old and a.new and os.path.samefile(a.old, a.new):
        sys.exit('--old and --new are the same engine')
    with tempfile.TemporaryDirectory(dir='/var/tmp') as d:
        signal.signal(signal.SIGTERM, stop)
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            base = None if a.old else subprocess.run(['git', '-C', tree, 'merge-base', 'HEAD', a.base], check=True, capture_output=True, text=True).stdout.strip()
            old = pool.submit(lambda: os.path.abspath(a.old) if a.old else engine_of(base, tree))
            new = pool.submit(lambda: os.path.abspath(a.new) if a.new else build(tree, os.path.join(d, 'sanguina'), 'build'))
            try:
                old, new = old.result(), new.result()
            except RuntimeError as e:
                sys.exit(str(e))
        against = ('the engine that was given' if a.old else f'the commit {base[:10]}, where it left {a.base}') + f'. Engines: {kept.engine(old)[:12]} -> {kept.engine(new)[:12]}'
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
                        left.append(f"{len(LARGE['hostile'])} {TITLES[n]}, and {len(LARGE['conforme'])} of conformance, that did not end in {PATIENCE // 60} minutes with their wait for the queue: {', '.join(sorted(set().union(*LARGE.values())))}")
                    else:
                        tell(n, running[n].returncode, said, rows, bad, left)
        finally:
            for p in running.values():
                if p.poll() is None:
                    p.terminate()       # heavy stops its command
    left += [f'{n}, as it was asked' for n in PARTS if n not in parts]
    if a.name:
        left.append(f'of hostile, hard and cases, the pages without {a.name} in their names, as it was asked')
    print('\n'.join(table(rows, bad, left, time.time() - begun, max(ended, default=(0, 0))[1], against)))
    return 2 if left and all(ok for _, ok, _ in rows) else int(not all(ok for _, ok, _ in rows))


def table(rows, bad, left, seconds, queued=0, against=''):
    yield from (f'Compared with {against}.', '', '| Part | | |', '|---|---|---|')
    yield from (f"| {TITLES.get(n, n)} | {'passes' if ok else '**FAILS**'} | {what} |" for n, ok, what in rows)
    for title, kind in (('Worse', True), ('To look at, and it stops nothing', False)):
        if some := [f'- {TITLES.get(n, n)}: {what}' for n, k, what in bad if k == kind]:
            yield from ('', title + ':', *some)
    yield from ('', f"Only for their time, their memory and being whole, for nobody has their answers: {', '.join(sorted(NOBODY))}.", 'Not run: ' + ('; '.join(left) if left else 'nothing was left out') + '.')
    result = 'DOES NOT PASS' if not all(ok for _, ok, _ in rows) else 'Passes, but not complete' if left else 'Passes'
    yield (f"{result}, in {seconds / 60:.1f} minutes" + (f', {queued / 60:.1f} of them waiting for its turn' if queued > 20 else '') + '.'
           + (f" Missing: {'; '.join(left)}." if left and result[0] == 'P' else ''))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('tree', nargs='?')
    p.add_argument('--old', help='the engine of main, if it is built')
    p.add_argument('--new', help='the engine of the change, if it is built')
    p.add_argument('--base', default='origin/main')
    p.add_argument('--only')
    p.add_argument('--name', help='of hostile, hard and cases, only those with any of these in their names, with commas')
    p.add_argument('--look', help=argparse.SUPPRESS)
    p.error = lambda said: sys.exit(f'{said}\n{p.format_usage()}')      # 1: 2 is for what is not complete
    a = p.parse_args()
    if a.look == 'count':
        return count(a.old, a.new)
    if a.look:
        return look(a.look, a.old, a.new, a.name and a.name.split(','))
    if a.only and set(a.only.split(',')) - set(PARTS):
        sys.exit('the parts are ' + ', '.join(PARTS))
    return gate(a)


if __name__ == '__main__':
    sys.exit(main())
