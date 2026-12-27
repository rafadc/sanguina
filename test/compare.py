"""compare.py OLD NEW [--all | FOLDER...]: draws the first pages of many PDFs with two engines, and says which pages differ, in pixels
or in what they say of themselves (`partial`, an error, a crash), and how the times compare.

Without folders it takes the sample of corpus.txt, or all of its files with --all. They are public test files, downloaded once to
$XDG_CACHE_HOME/sanguina, or ~/.cache/sanguina, which all the checkouts share. Both drawings of a page that differs are left in
./compare.noindex. Ends with 1 if something differs. The times are only informative: see docs/testing.md."""
import argparse, hashlib, json, math, os, shutil, statistics, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.environ.get('XDG_CACHE_HOME') or os.path.expanduser('~/.cache'), 'sanguina')
OUT = 'compare.noindex'
SIDE, PAGES = 1000, 3   # of the drawings, and how many pages of each file
LIMIT = 200             # seconds for a file: the engine stops by itself at 80 for each page
AT_ONCE, THREADS = 2, 4     # files at the same time, and threads of each engine: fewer than 3 would leave out what many threads do


def corpus(everything):
    """The files of corpus.txt: (path in the cache, address, sum)."""
    places, files = {}, []
    with open(os.path.join(HERE, 'corpus.txt')) as f:
        for line in f:
            kind, _, rest = line.rstrip('\n').partition(' ')
            if kind == 'from':
                name, address = rest.split(' ')
                places[name] = address
            elif kind in ('sample', 'more') and (everything or kind == 'sample'):
                total, path = rest.split(' ', 1)
                name, _, inside = path.partition('/')
                files.append((os.path.join(CACHE, total[:12], os.path.basename(path)), places[name] + urllib.parse.quote(inside), total))
    return files


def bring(file):
    """Downloads a file if it is not in the cache, and only keeps it if it is the one expected."""
    path, address, total = file
    if os.path.exists(path):
        return path
    for again in range(3):
        try:
            with urllib.request.urlopen(address, timeout=60) as r:
                data = r.read()
            break
        except OSError:
            if again == 2:
                raise
            time.sleep(2)
    if hashlib.sha256(data).hexdigest() != total:
        sys.exit(f'{address} is not the file that corpus.txt says')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # another checkout may be bringing the same one
    fd, part = tempfile.mkstemp(dir=os.path.dirname(path))
    with os.fdopen(fd, 'wb') as f:
        f.write(data)
    os.replace(part, path)
    return path


def draw(exe, pdf, prefix):
    """{page: (what it says of it, seconds)}; page 0 is the file: how it ended, and how long it took to open."""
    try:
        r = subprocess.run([exe, pdf, str(SIDE), prefix, *map(str, range(1, PAGES + 1))], capture_output=True, text=True, errors='replace',
                           timeout=LIMIT, env={**os.environ, 'BLOOD_THREADS': str(THREADS)})
        end, said = f'exit {r.returncode}', r.stdout
    except subprocess.TimeoutExpired:
        end, said = f'more than {LIMIT} s', ''
    got = {0: (end, 0)}
    for step in map(json.loads, filter(None, said.splitlines())):
        if step['paso'] == 'abrir':
            got[0] = (f"{end}, {step.get('error') or str(step['paginas']) + ' pages'}", step.get('s', 0))
        elif step['paso'] == 'pagina' and step.get('error') != 'no such page':
            got[step['n']] = (step.get('error') or ('partial' if step.get('parcial') else 'whole'), step.get('s', 0))
    return got


def pixels(a, b):
    """What differs between two drawings, and by how much of 255; or None."""
    a, b = (open(p, 'rb').read() if os.path.exists(p) else b'' for p in (a, b))
    if a == b:
        return None
    if not a or not b or a.split(b'\n', 3)[:3] != b.split(b'\n', 3)[:3] or len(a) != len(b):
        return ('another size' if a and b else 'only drawn by one'), 256
    count = most = 0
    for i in range(len(a) % 3, len(a), 3000):
        x, y = a[i:i + 3000], b[i:i + 3000]
        if x != y:
            apart = [abs(p - q) for p, q in zip(x, y)]
            each = [max(p) for p in zip(apart[::3], apart[1::3], apart[2::3])]
            count, most = count + sum(map(bool, each)), max(most, *each)
    return f'{count} pixels, by up to {most} of 255', most


def compare(engines, folder, job):
    """The differences of a file, each after how bad it is, and the times of its pages with each engine."""
    i, pdf = job
    prefixes = [os.path.join(folder, f'{i}_{x}') for x in ('old', 'new')]
    # each one goes first half of the times
    got = [draw(engines[k], pdf, prefixes[k]) for k in ((0, 1) if i % 2 else (1, 0))]
    if not i % 2:
        got.reverse()
    found, times = [], []
    for n in sorted(got[0].keys() | got[1].keys()):
        old, new = (g.get(n, ('not reached', 0)) for g in got)
        two = [f'{p}_p{n}.ppm' for p in prefixes]
        what, bad = ([f'{old[0]} -> {new[0]}'], 1000) if old[0] != new[0] else ([], 0)
        if n and (seen := pixels(*two)):
            what.append(seen[0])
            bad += seen[1]
            for p, x in zip(two, ('old', 'new')):
                if os.path.exists(p):
                    shutil.move(p, os.path.join(OUT, f'{i}_p{n}_{x}.ppm'))
        if what:
            found.append((bad, f"{pdf}{f' page {n} ({i}_p{n})' if n else ''}: {'; '.join(what)}"))
        if n and old[1] and new[1]:
            times.append((old[1], new[1], f'{os.path.basename(pdf)} page {n}'))
        for p in two:
            if os.path.exists(p):
                os.remove(p)
    return found, times


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('old')
    p.add_argument('new')
    p.add_argument('folder', nargs='*')
    p.add_argument('--all', action='store_true')
    a = p.parse_args()
    start, engines = time.time(), [os.path.abspath(x) for x in (a.old, a.new)]
    if a.folder:
        files = sorted(os.path.join(d, f) for top in a.folder for d, _, names in os.walk(top) for f in names if f.lower().endswith('.pdf'))
    else:
        with ThreadPoolExecutor(8) as pool:
            files = list(pool.map(bring, corpus(a.all)))
    if not files:
        sys.exit('no PDFs there')
    ready = time.time()
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    found, times = [], []
    with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(AT_ONCE) as pool:
        for f, t in pool.map(lambda job: compare(engines, folder, job), enumerate(files)):
            found += f
            times += t
    # the worst first
    for _, what in sorted(found, key=lambda x: -x[0]):
        print(what)
    print(f'{len(files)} files, {len(times)} pages timed, {len(found)} differences, in {time.time() - ready:.0f} s'
          + (f' and {ready - start:.0f} s to get the files' if ready - start > 1 else ''))
    if times:
        old, new = (sum(t[k] for t in times) for k in (0, 1))
        middle = math.exp(statistics.median(math.log(t[1] / t[0]) for t in times))
        print(f'time of the pages: {old:.1f} s -> {new:.1f} s ({new / old - 1:+.0%}); the page in the middle {middle - 1:+.0%}')
        # only where there is something to win or lose
        for o, n, page in sorted(times, key=lambda t: -abs(t[1] - t[0]))[:5]:
            print(f'  {o * 1000:7.0f} ms -> {n * 1000:7.0f} ms  {page}')
        print(f'The times are only informative, and on a busy computer they say nothing (load {os.getloadavg()[0]:.1f} on {os.cpu_count()} '
              'processors). To decide: docs/measuring.md')
    sys.exit(bool(found))


if __name__ == '__main__':
    main()
