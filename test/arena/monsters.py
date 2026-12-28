"""monsters.py OLD NEW ARENA...: draws the hard pages of each checkout, in all their writings, with two engines. Says each one, and ends
with 1 if NEW stops, leaves a page blank or partial, or takes over 80 s, where OLD did not. The checkouts have their files written
(docs/measuring.md). Run it with a limit of memory on Linux; the times are only informative."""
import glob, json, os, subprocess, sys, tempfile

LIMIT = 100     # seconds: the engine stops by itself at 80 for each page


def draw(exe, pdf, pages, folder):
    """For each page, None if it did not come out, or (blank, partial, seconds, bytes)."""
    pre, got = os.path.join(folder, 'p'), {}
    for f in glob.glob(pre + '*'):
        os.remove(f)
    try:
        r = subprocess.run([exe, pdf, '1000', pre, *map(str, pages)], capture_output=True, text=True, timeout=LIMIT * len(pages))
    except subprocess.TimeoutExpired:
        return {n: None for n in pages}
    said = {s['n']: s for s in map(json.loads, filter(None, r.stdout.splitlines())) if s.get('paso') == 'pagina' and 's' in s}
    for n in pages:
        path = '%s_p%d.ppm' % (pre, n)
        got[n] = None
        if n in said and os.path.exists(path):
            with open(path, 'rb') as f:
                px = f.read().split(b'\n', 3)[3]
            got[n] = (all(len(set(px[c::3])) == 1 for c in range(3)), bool(said[n].get('parcial')), said[n]['s'], px)
    return got


def worse(old, new):
    """What NEW does worse with a page, or ''."""
    if old is None:
        return ''
    if new is None:
        return 'DOES NOT COME OUT'
    return ' '.join(w for w, bad in (('BLANK', new[0] and not old[0]), ('PARTIAL', new[1] and not old[1]), ('LATE', new[2] > 80 >= old[2])) if bad)


def main(old, new, arenas):
    bad = 0
    for a in arenas:
        sessions = json.loads(subprocess.run([sys.executable, '-c', 'import json, arena; print(json.dumps(arena.SESIONES))'], check=True, capture_output=True,
                                             text=True, env={**os.environ, 'PYTHONPATH': os.path.join(a, 'medir')}, cwd=a).stdout)
        pages = {}
        for pdf, _, ns in sessions:
            pages.setdefault(pdf, set()).update(ns)
        for f in glob.glob(os.path.join(a, 'out/singularidad_*.pdf')):      # one that the arena uses for something else has only one writing
            pages.setdefault(os.path.basename(f)[13:-4], {1})
        for pdf, ns in sorted(pages.items()):
            for v in range(4):
                path = os.path.join(a, 'out', 'versiones/%d' % v if v else '', 'singularidad_%s.pdf' % pdf)
                if not os.path.exists(path):
                    print('%-10s writing %d is not there' % (pdf, v))
                    bad += pdf in {s[0] for s in sessions}
                    continue
                with tempfile.TemporaryDirectory() as folder:
                    was, now = (draw(e, path, sorted(ns), folder) for e in (old, new))
                for n in sorted(ns):
                    w, x = worse(was[n], now[n]), was[n] and now[n]
                    bad += w != ''
                    far = 'differs by %.2f of 255, %.1f -> %.1f s' % (sum(abs(p - q) for p, q in zip(x[3][::7], was[n][3][::7])) / len(x[3][::7]), was[n][2], x[2]) if x else ''
                    print('%-10s writing %d, page %-6d %s %s' % (pdf, v, n, w or 'ok', far), flush=True)
    print('%d worse' % bad)
    return bad != 0


if __name__ == '__main__':
    sys.exit(main(*map(os.path.abspath, sys.argv[1:3]), [os.path.abspath(a) for a in sys.argv[3:]]))
