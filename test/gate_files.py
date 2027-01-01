"""gate_files.py: writes and downloads what test/gate.py needs and is not here yet: the scripts of the arena at a fixed commit, the files that they write, the documents
of gate.txt and the answers. Once for each computer, and it is long.

  gate_files.py                       all that is missing
  gate_files.py --find ID PAGE WHY    the line of gate.txt for a document of the public collection"""
import argparse, concurrent.futures, glob, hashlib, io, os, shutil, signal, subprocess, sys, tempfile, urllib.request, zipfile, zlib
from gate import DATA, HARD, HEAVY, HERE, KINDS, MADE, SCRIPTS, SEED, SEEDS, WRITINGS, answer, engine_of, enlarge, hard, heavy, listed, put, side_of, slug, stop, tasks, where

ARENA = '654f6170a84176336a4cf964265ffc0d0a61a9c3'      # the commit of the arena whose scripts write the files
FROM = 'https://github.com/devruso-php-caca/pdf-arena'
NOT = ('/docs', '/functions', '/medir/adaptadores', '/medir/contrincantes')       # never brought: the programs of other readers, and the web page
COLLECTION = 'https://digitalcorpora.s3.amazonaws.com/corpora/files/CC-MAIN-2021-31-PDF-UNTRUNCATED/zipfiles/'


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
    jobs = [('small', 1500, 1, [sys.executable if not os.path.exists(HEAVY) else 'python3', os.path.join(HERE, 'gate_files.py'), '--small'], None)]
    for kind, script, many in (('hostile', 'hostil.py', KINDS['hostile']['hostile'] + KINDS['large']['large']), ('conforme', 'conforme.py', KINDS['cases']['conformance'])):
        if len(glob.glob(os.path.join(d := where(kind, SEED), '*.pdf'))) < many:
            jobs.append((kind, 2500, 1, ['python3', script, 'todos', '--semilla', str(SEED), '--out', d + '.part'], (d + '.part', d)))
    for seed, name, w in dict.fromkeys([(s, n, 0) for s in SEEDS for n in ('infinito', 'fractal')] + [(SEED, n, w) for n in HARD for w in WRITINGS.get(n, (0,))]):
        if not os.path.exists(f := hard(seed, name, w)):
            d = where('hard', seed, f'part-{name}-{w}')
            jobs.append((f'{name}-{seed}-{w}', 2500, 1, ['python3', 'generar.py', name, '--semilla', str(seed), '--escritura', str(w), '--out', d], (os.path.join(d, f'singularidad_{name}.pdf'), f)))
    for s in SEEDS:
        for n in ('infinito', 'fractal'):
            if not os.path.exists(answer(s, n, 1)):
                jobs.append((f'answer-{n}-{s}', 2500, 3, ['python3', os.path.join(HERE, 'gate_files.py'), '--compute', str(s), n, '1'], None))

    def one(job):
        name, mb, threads, command, move = job
        p = heavy(name, mb, threads, False, command, SCRIPTS, low=True)
        said = p.communicate()[0]
        if p.returncode:
            return f'{name} failed:\n{said[-800:]}'
        if move:
            if os.path.isdir(move[1]):      # only some of its files
                shutil.rmtree(move[1])
            os.renames(*move)
        return f'{name} is ready'
    def all_of(jobs):
        ok = True
        with concurrent.futures.ThreadPoolExecutor(4 if os.path.exists(HEAVY) else 1) as pool:
            for x in pool.map(one, jobs):
                print(x, flush=True)
                ok = ok and 'failed' not in x
        return ok
    # what main draws larger needs the files
    return not (all_of(jobs) and all_of([('larger', 4500, 3, ['python3', os.path.join(HERE, 'gate_files.py'), '--enlarge', engine_of('origin/main', os.path.dirname(HERE))], None)]))


def enlarge_all(exe):
    with tempfile.TemporaryDirectory(dir='/var/tmp') as folder:
        for t in tasks('hard') + tasks('cases'):
            if t.get('larger') and not os.path.exists(t['answer']):
                enlarge(exe, t, folder)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--find', nargs=3, metavar=('ID', 'PAGE', 'WHY'))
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
    signal.signal(signal.SIGTERM, stop)
    return prepare()


if __name__ == '__main__':
    sys.exit(main())
