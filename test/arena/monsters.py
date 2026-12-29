"""monsters.py OLD NEW ARENA... [-t THREADS] [-m GB] [--each 3] [--time]: draws the hard pages of each checkout, in all their writings,
with two engines, several at once. Says each one, and ends with 1 if NEW stops, leaves a page blank or partial, or takes over 80 s, where
OLD did not. What may come from the work beside it is drawn again alone, with all the threads, before it counts, and on Linux being late
never does. The checkouts have their files written (docs/measuring.md). THREADS and GB are for all of them, by default what `heavy`
gives or the processors and 4, and --each is the threads of each engine. What OLD draws is kept (test/kept.py), and its time is then of
another day. --time draws all of it one by one, each engine with all the threads."""
import argparse, glob, json, os, subprocess, sys, threading
from concurrent.futures import Future
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import kept

LIMIT = 100     # seconds: the engine stops by itself at 80 for each page
# GB that a page takes, for those that take more than the others: only to choose which are drawn together
MEMORY = {'gigapixel': 2.5, 'helipuerto': 2, 'abismo': 1.3}
OTHERS = 0.6
ALONE = {'firmamento'}      # it takes nearly all of its 80 s with three threads: it has them all


def together(jobs, needs, room, workers, work):
    """Runs work(job) for all, each when what it needs of each thing is left: the first that fits. The results come in the futures."""
    left, change, waiting, got = list(room), threading.Condition(), list(range(len(jobs))), [Future() for _ in jobs]
    # one that is larger than everything goes alone
    needs = [[min(n, r) for n, r in zip(need, room)] for need in needs]

    def fits(i):
        return all(n <= have for n, have in zip(needs[i], left))

    def worker():
        while True:
            with change:
                change.wait_for(lambda: not waiting or any(map(fits, waiting)))
                if not waiting:
                    return
                i = next(filter(fits, waiting))
                waiting.remove(i)
                left[:] = [have - n for n, have in zip(needs[i], left)]
            try:
                got[i].set_result(work(jobs[i]))
            except BaseException as e:
                got[i].set_exception(e)
            with change:
                left[:] = [have + n for n, have in zip(needs[i], left)]
                change.notify_all()
    for _ in range(workers):
        threading.Thread(target=worker, daemon=True).start()
    return got


def draw(exe, pdf, pages, threads, keep):
    """For each page, None if it did not come out, or (blank, partial, seconds, bytes); and whether it was kept."""
    _, out, drawn, before = kept.draw(exe, pdf, 1000, pages, threads, LIMIT * len(pages), keep)
    said, got = {s['n']: s for s in kept.steps(out) if s.get('paso') == 'pagina' and 's' in s}, {}
    for n in pages:
        got[n] = None
        if n in said and n in drawn:
            px = drawn[n].ppm().split(b'\n', 3)[3]
            got[n] = (all(len(set(px[c::3])) == 1 for c in range(3)), bool(said[n].get('parcial')), said[n]['s'], px)
    return got, before


def worse(old, new):
    """What NEW does worse with a page, or ''."""
    if old is None:
        return ''
    if new is None:
        return 'DOES NOT COME OUT'
    return ' '.join(w for w, bad in (('BLANK', new[0] and not old[0]), ('PARTIAL', new[1] and not old[1]), ('LATE', new[2] > 80 >= old[2])) if bad)


def both(engines, path, ns, threads, keep):
    """For each page, what is worse, how far they are, and whether one lacks something that the work beside it may have taken: also OLD,
    for then nothing of NEW would count as worse."""
    (was, before), (now, _) = (draw(e, path, ns, threads, keep and e == engines[0]) for e in engines)
    got = {}
    for n in ns:
        x, far = was[n] and now[n], ''
        if x:
            far = 'differs by %.2f of 255, %.1f%s -> %.1f s' % (sum(abs(p - q) for p, q in zip(x[3][::7], was[n][3][::7])) / len(x[3][::7]), was[n][2], ' (kept)' if before else '', x[2])
        w = worse(was[n], now[n])
        if not was[n]:
            far = 'OLD does not come out'
        late = sys.platform != 'linux' and any(y and y[2] > 80 for y in (was[n], now[n]))
        got[n] = w, far, w not in ('', 'LATE') or not was[n] or was[n][1] or not now[n] or now[n][1] or late
    return got


def find(a):
    """The hard pages of a checkout: (name, writing, path or None, pages)."""
    sessions = json.loads(subprocess.run([sys.executable, '-c', 'import json, arena; print(json.dumps(arena.SESIONES))'], check=True, capture_output=True,
                                         text=True, env={**os.environ, 'PYTHONPATH': os.path.join(a, 'medir')}, cwd=a).stdout)
    pages, must = {}, {s[0] for s in sessions}
    for pdf, _, ns in sessions:
        pages.setdefault(pdf, set()).update(ns)
    for f in glob.glob(os.path.join(a, 'out/singularidad_*.pdf')):      # one that the arena uses for something else has only one writing
        pages.setdefault(os.path.basename(f)[13:-4], {1})
    for pdf, ns in sorted(pages.items()):
        for v in range(4):
            path = os.path.join(a, 'out', 'versiones/%d' % v if v else '', 'singularidad_%s.pdf' % pdf)
            yield pdf, v, path if os.path.exists(path) else None, sorted(ns), pdf in must


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('old')
    p.add_argument('new')
    p.add_argument('arena', nargs='+')
    p.add_argument('-t', type=int, default=int(os.environ.get('HEAVY_THREADS') or os.cpu_count()))
    p.add_argument('-m', type=float, default=int(os.environ.get('HEAVY_MEMORY') or 4 << 30) / (1 << 30))
    p.add_argument('--each', type=int, default=3)
    p.add_argument('--time', action='store_true')
    a = p.parse_args()
    engines, bad, again = [os.path.abspath(e) for e in (a.old, a.new)], 0, []
    each = a.t if a.time else min(a.each, a.t)

    def tell(job, got, last):
        """Says it, and how many are worse. The first time, what may be for lack of time waits to be drawn alone."""
        count = 0
        for n, (w, far, lacks) in got.items():
            wait = lacks and not last
            count += bool(w) and not wait and not (w == 'LATE' and sys.platform == 'linux')
            print('%-10s writing %d, page %-6d %s %s%s' % (job[0], job[1], n, w or 'ok', far, ', and is drawn again alone' if wait else ''), flush=True)
        return count
    jobs = [j for arena in a.arena for j in find(os.path.abspath(arena))]
    # those that take most memory first: at the end they would be alone
    order = sorted((j for j in jobs if j[2]), key=lambda j: -MEMORY.get(j[0], OTHERS))
    threads = [a.t if j[0] in ALONE else each for j in order]
    done = together(list(zip(order, threads)), [(t, MEMORY.get(j[0], OTHERS)) for j, t in zip(order, threads)], (a.t, a.m), 1 if a.time else a.t // each,
                    lambda x: both(engines, x[0][2], x[0][3], x[1], not a.time))
    going = {j[2]: d for j, d in zip(order, done)}
    for j in jobs:
        if not j[2]:
            print('%-10s writing %d is not there' % j[:2])
            bad += j[4]
            continue
        got = going[j[2]].result()
        bad += tell(j, got, a.time)
        if not a.time and any(lacks for *_, lacks in got.values()):
            again.append(j)
    for j in again:
        bad += tell(j, both(engines, j[2], j[3], a.t, True), True)
    kept.tidy()
    print('%d worse' % bad)
    return bad != 0


if __name__ == '__main__':
    sys.exit(main())
