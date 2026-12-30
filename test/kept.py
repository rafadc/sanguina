"""Draws pages with an engine, or takes what the same engine drew before: for compare.py and monsters.py, that draw OLD again and again.

What is kept is in `drawn`, in the cache of compare.py, one file for each run of the engine. Its name is the sum of all that decides
the drawing: the engine and the PDF, read whole each time, the side, the pages, the threads, the password and the fonts of the system. A
run in which a page is partial, or took over LATE seconds, or is not told of, or that did not end by itself, is never kept: with more
time, or room on the disk, it might be another one. The engine has to be the program itself: of a script that calls it, only the script is
looked at."""
import functools, glob, hashlib, json, os, subprocess, sys, tempfile, zlib

# a slow computer needs more than the engine gives by itself, and a page that is cut can be compared with nothing
os.environ.setdefault('SANGUINA_LIMIT', '80')
CACHE = os.path.join(os.environ.get('XDG_CACHE_HOME') or os.path.expanduser('~/.cache'), 'sanguina')
KEPT = os.path.join(CACHE, 'drawn')
MOST = 5 << 30      # bytes of all of them: the ones not used for longest go first
LATE = 80           # seconds for a page: there the engine leaves it
FONTS = ('/usr/share/fonts', '/usr/local/share/fonts', '~/.local/share/fonts', '~/.fonts')      # those of system.blood
FONT = '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'     # INSTALLED of font.blood
BELOW = 8           # folders inside folders where the engine looks, also through links


class Page:
    """A drawing, the bytes of its PPM. One that was kept is only unpacked if somebody asks for them."""
    def __init__(self, data, total=None):
        self.data, self.sum = data, total or hashlib.sha256(data).hexdigest()

    def ppm(self):
        return self.data


class Packed(Page):
    def ppm(self):
        try:
            data = zlib.decompress(self.data)
        except zlib.error:
            data = b''
        if hashlib.sha256(data).hexdigest() != self.sum:
            raise OSError('a kept drawing is spoiled: remove ' + KEPT)
        return data


def total(path):
    with open(path, 'rb') as f:
        h = hashlib.sha256()
        while piece := f.read(1 << 20):
            h.update(piece)
    return h.hexdigest()


@functools.cache
def engine(path):
    return total(path)      # once for each command: nobody changes it in the middle


@functools.cache
def fonts():
    """The engine draws with them what a file lacks."""
    seen = [(FONT, s.st_size, s.st_mtime_ns) for s in ([os.stat(FONT)] if os.path.exists(FONT) else [])]
    for top in map(os.path.expanduser, FONTS):
        for d, inside, names in os.walk(top, followlinks=True):
            if d.count(os.sep) - top.count(os.sep) >= BELOW:
                inside.clear()
            seen += [(os.path.join(d, n), s.st_size, s.st_mtime_ns) for n in names if os.path.exists(os.path.join(d, n)) and (s := os.stat(os.path.join(d, n)))]
    return hashlib.sha256(repr(sorted(seen)).encode()).hexdigest()


def draw(exe, pdf, side, pages, threads, limit, keep):
    """(how it ended, what it said, {page: Page}, whether it was kept). With `keep`, it may be, and will be."""
    path = None
    if keep:
        sums = engine(exe), total(pdf)
        name = repr((2, *sums, side, list(pages), threads, os.environ.get('SANGUINA_PASSWORD', ''), fonts()))
        path = os.path.join(KEPT, hashlib.sha256(name.encode()).hexdigest())
        if got := read(path):
            return *got, True
    with tempfile.TemporaryDirectory() as folder:
        try:
            r = subprocess.run([exe, pdf, str(side), os.path.join(folder, 'p'), *map(str, pages)], capture_output=True, text=True, errors='replace', timeout=limit,
                               env={**os.environ, 'BLOOD_THREADS': str(threads)})
            end, said = f'exit {r.returncode}', r.stdout
        except subprocess.TimeoutExpired:
            end, said = f'more than {limit} s', ''
        drawn = {}
        for n in pages:
            if os.path.exists(p := os.path.join(folder, f'p_p{n}.ppm')):
                with open(p, 'rb') as f:
                    drawn[n] = Page(f.read())
    # built or written again in the middle, it would keep the name of what it was
    if path and end in ('exit 0', 'exit 1') and good(steps(said), pages, drawn) and sums == (total(exe), total(pdf)):
        write(path, end, said, drawn)
    return end, said, drawn, False


def steps(said):
    return [json.loads(line) for line in said.splitlines() if line]


def good(said, pages, drawn):
    """Whether all is told. An engine that could not write a page, as with a full disk, ends as with a page that is not there."""
    if any(s.get('parcial') or s.get('s', 0) > LATE for s in said):
        return False
    told = {s['n']: 'error' in s or s['n'] in drawn for s in said if s.get('paso') == 'pagina'}
    return any(s.get('paso') == 'abrir' and 'error' in s for s in said) or all(told.get(n) for n in pages)


def write(path, end, said, drawn):
    packed = {n: zlib.compress(p.data, 1) for n, p in drawn.items()}
    head = json.dumps({'end': end, 'said': said, 'pages': [(n, p.sum, len(packed[n])) for n, p in drawn.items()]}).encode()
    part = None
    try:
        os.makedirs(KEPT, exist_ok=True)
        # whole or not at all: others may be reading it, or writing the same
        fd, part = tempfile.mkstemp(dir=KEPT, prefix='part-')
        with os.fdopen(fd, 'wb') as f:
            f.write(head + b'\n' + b''.join(packed.values()))
        os.replace(part, path)
    except OSError as e:        # with a full disk nothing is kept, and the comparison goes on
        print('not kept:', e, file=sys.stderr)
        if part and os.path.exists(part):
            os.remove(part)


def read(path):
    try:
        with open(path, 'rb') as f:
            head = json.loads(f.readline())
            drawn = {n: Packed(f.read(size), s) for n, s, size in head['pages']}
            whole = all(len(drawn[n].data) == size for n, _, size in head['pages'])
        os.utime(path)
        return (head['end'], head['said'], drawn) if whole else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def tidy(most=MOST):
    """Leaves the last ones used that fit."""
    files = []
    for p in glob.glob(os.path.join(KEPT, '*')):
        try:
            if os.path.isfile(p):
                files.append((os.stat(p).st_mtime_ns, os.stat(p).st_size, p))
        except FileNotFoundError:
            pass
    for _, size, p in sorted(files, reverse=True):
        most -= size
        if most < 0:
            try:
                os.remove(p)
            except FileNotFoundError:
                pass
