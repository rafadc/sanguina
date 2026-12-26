"""extremes.py BINARY COUNT SEED FOLDER...: swaps one number of a PDF for an extreme one, COUNT times, and draws it.
Says which files made the engine stop, or take more than 100 seconds, and leaves them in ./extremes.noindex. No PDFs here: give it a corpus.
Watch the memory from outside: macOS does not enforce a limit."""
import glob, os, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

exe, count, rnd, out = os.path.abspath(sys.argv[1]), int(sys.argv[2]), random.Random(int(sys.argv[3])), 'extremes.noindex'
values = [b'9223372036854775807', b'-9223372036854775808', b'99999999999999999999999', b'4294967295', b'2147483648', b'65536', b'-1', b'1e300']
files = sorted(f for d in sys.argv[4:] for f in glob.glob(d + '/**/*.pdf', recursive=True) if os.path.getsize(f) < 400000)
os.makedirs(out, exist_ok=True)


def draw(job):
    i, f, k, v = job
    b = open(f, 'rb').read()
    spots = [m.span() for m in re.finditer(rb'(?<=[\s\[/(<])-?\d+(?:\.\d+)?(?=[\s\]/>])', b)]
    if not spots:
        return None
    a, z = spots[int(k * len(spots))]
    p = f'{out}/{i}.pdf'
    open(p, 'wb').write(b[:a] + v + b[z:])
    try:
        r = subprocess.run([exe, p, '100', p[:-4], '1'], capture_output=True, text=True, timeout=100)
        bad = None if r.returncode in (0, 1) else (r.stderr.strip().splitlines() or [f'exit {r.returncode}'])[0]
    except subprocess.TimeoutExpired:
        bad = 'more than 100 s'
    if os.path.exists(p[:-4] + '_p1.ppm'):
        os.remove(p[:-4] + '_p1.ppm')
    if not bad:
        os.remove(p)
        return None
    return f'{p} (from {os.path.basename(f)}, number {b[a:z]!r} became {v!r}): {bad}'


jobs = [(i, rnd.choice(files), rnd.random(), rnd.choice(values)) for i in range(count)]
with ThreadPoolExecutor(5) as ex:
    bad = [x for x in ex.map(draw, jobs) if x]
print('\n'.join(bad + [f'{count} files, {len(bad)} bad']))
sys.exit(bool(bad))
