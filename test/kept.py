"""Draws pages with an engine, or takes what the same engine drew before: for compare.py and monsters.py, that draw OLD again and again.

What is kept is in `drawn`, in the cache of compare.py, one file for each run of the engine. Its name is the sum of all that decides
the drawing: the engine and the PDF, read whole each time, the side, the pages, the threads and the fonts of the system. A run in which
a page is partial, or took over LATE seconds, or that did not end by itself, is never kept: with more time it might be another one."""
import functools, glob, hashlib, json, os, subprocess, tempfile, zlib

CACHE = os.path.join(os.environ.get('XDG_CACHE_HOME') or os.path.expanduser('~/.cache'), 'sanguina')
KEPT = os.path.join(CACHE, 'drawn')
MOST = 5 << 30      # bytes of all of them: the ones not used for longest go first
LATE = 80           # seconds for a page: there the engine leaves it
FONTS = ('/usr/share/fonts', '/usr/local/share/fonts', '~/.local/share/fonts', '~/.fonts')      # those of system.blood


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
        return hashlib.file_digest(f, 'sha256').hexdigest()


@functools.cache
def engine(path):
    return total(path)      # once for each command: nobody changes it in the middle


@functools.cache
def fonts():
    """The engine draws with them what a file lacks."""
    seen = []
    for top in map(os.path.expanduser, FONTS):
        for d, _, names in os.walk(top):
            seen += [(os.path.join(d, n), s.st_size, s.st_mtime_ns) for n in names if os.path.exists(os.path.join(d, n)) and (s := os.stat(os.path.join(d, n)))]
    return hashlib.sha256(repr(sorted(seen)).encode()).hexdigest()


def draw(exe, pdf, side, pages, threads, limit, keep):
    """(how it ended, what it said, {page: Page}, whether it was kept). With `keep`, it may be, and will be."""
    path = None
    if keep:
        name = repr((1, engine(exe), total(pdf), side, list(pages), threads, fonts()))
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
    if path and end in ('exit 0', 'exit 1') and not any(s.get('parcial') or s.get('s', 0) > LATE for s in steps(said)):
        write(path, end, said, drawn)
    return end, said, drawn, False


def steps(said):
    return [json.loads(line) for line in said.splitlines() if line]


def write(path, end, said, drawn):
    packed = {n: zlib.compress(p.data, 1) for n, p in drawn.items()}
    head = json.dumps({'end': end, 'said': said, 'pages': [(n, p.sum, len(packed[n])) for n, p in drawn.items()]}).encode()
    os.makedirs(KEPT, exist_ok=True)
    # whole or not at all: others may be reading it, or writing the same
    fd, part = tempfile.mkstemp(dir=KEPT, prefix='part-')
    with os.fdopen(fd, 'wb') as f:
        f.write(head + b'\n' + b''.join(packed.values()))
    os.replace(part, path)


def read(path):
    try:
        with open(path, 'rb') as f:
            head = json.loads(f.readline())
            drawn = {n: Packed(f.read(size), s) for n, s, size in head['pages']}
            whole = all(len(drawn[n].data) == size for n, _, size in head['pages'])
        os.utime(path)
        return (head['end'], head['said'], drawn) if whole else None
    except (OSError, ValueError, KeyError):
        return None


def tidy(most=MOST):
    """Leaves the last ones used that fit."""
    files = []
    for p in glob.glob(os.path.join(KEPT, '*')):
        try:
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
