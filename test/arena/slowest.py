#!/usr/bin/env python3
"""slowest.py: which pages take most from the score, and what holds each of them up.

    python3 test/arena/slowest.py ENGINE ARENA                     # the timed pages of the internet, and the hard pages
    python3 test/arena/slowest.py ENGINE ARENA --only turn open    # some of the kinds: turn, open, enlarge, hard
    python3 test/arena/slowest.py ENGINE ARENA --pages FILE.pdf:2 FILE.pdf:1@4000     # pages of your own, with their side
    python3 test/arena/slowest.py NEW ARENA --before OLD           # the two by turns, and what changed in each part

A page is drawn --rounds times without --profile, which gives its time, and once with it, which says why. The table goes by what a page
takes from the overall score, and then by its time. The loss is with the arena's own sums, as if each page took longer than here, by
what its M1 Pro takes against our M4 in that kind of page (SLOWER), or --slower times for all of them: 1 is this computer. Times of a busy
computer mean nothing: there look at the column of processor time.

The time outside the page is what the process takes to start and to end, seen from here. It needs only Python. --pdfs says where the
PDFs of the internet are, if it is not ARENA/out/internet; those that are not there are left out, and it says how many."""
import argparse, json, math, os, statistics, subprocess, sys, tempfile, time

# of the arena's medir/internet.py: the part of the pages that count as the worst, and for each kind its name there, the side, and the ms up to which its note is 1
WORST = 0.1
KINDS = {'turn': ('pasar', 1000, 16.0), 'open': ('abrir', 1000, 100.0), 'enlarge': ('ampliar', 4000, 50.0)}
# What the arena's M1 Pro takes for each time of our M4: its published times of 0.1.9 against the median of our four runs of 0.1.9 in
# results.jsonl. How sure each one is: docs/knowledge/arena-score.md.
SLOWER = {'pasar': 1.0, 'abrir': 1.38, 'ampliar': 1.27, 'scroll': 1.35, 'salto': 1.31, 'zoom': 1.31, 'gigante': 1.19}
GIANT = (300.0, 15000.0)        # ms for a note of 1 and of 0, of its medir/interactividad.py


def note(ms, good):
    return min(1.0, max(0.0, 1 - math.log(max(ms, good) / good) / math.log(20)))


def losses(notes):
    """What each page takes from the note of its kind: half of it is the mean of all, and half that of the worst tenth."""
    if not notes:
        return {}
    worst = sorted(notes, key=notes.get)[:max(1, round(len(notes) * WORST))]
    return {q: (1 - v) / len(notes) / 2 + ((1 - v) / len(worst) / 2 if q in worst else 0) for q, v in notes.items()}


def giant_note(ms):
    good, bad = GIANT
    return min(1.0, max(0.0, (math.log(bad) - math.log(ms)) / (math.log(bad) - math.log(good))))


def draw(engine, pdf, pages, side, folder, profile=None, limit=120):
    """({page or 'open': ms}, facts of the process, the profile's line) of one process, or None if it did not end well."""
    out = os.path.join(folder, 'steps')
    cmd = [engine] + (['--profile', profile] if profile else []) + [pdf, str(side), os.path.join(folder, 'p')] + [str(p) for p in pages]
    with open(out, 'w') as f:
        t0 = time.monotonic_ns()
        proc = subprocess.Popen(cmd, stdout=f, stderr=subprocess.DEVNULL)
        try:                            # wait4 gives what only this process used
            while True:
                pid, status, use = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    break
                if time.monotonic_ns() - t0 > limit * 10**9:
                    proc.kill()
                time.sleep(0.0005)
        finally:
            proc.returncode = 0
        t1 = time.monotonic_ns()
    for p in pages:
        try:
            os.remove(os.path.join(folder, 'p_p%d.ppm' % p))
        except OSError:
            pass
    if status:
        return None
    steps = {}
    for line in open(out):
        d = json.loads(line)
        if d['paso'] == 'abrir' and 's' in d:
            steps['open'] = d['s'] * 1000
        elif d['paso'] == 'pagina' and 's' in d:
            steps[d['n']] = d['s'] * 1000
    facts = {'whole': (t1 - t0) / 1e6, 'cpu': (use.ru_utime + use.ru_stime) * 1000, 'system': use.ru_stime * 1000, 'faults': use.ru_minflt}
    why = None
    if profile:
        why = json.loads(open(profile).read().rstrip('\n').rsplit('\n', 1)[-1])
        # the clocks are the same one, on Linux and on macOS
        facts['start'], facts['end'] = (why['began'] - t0) / 1e6, (t1 - why['ended']) / 1e6
        os.remove(profile)
    return steps, facts, why


def sessions(arena, pdfs, only):
    """[(kind, file, side, pages, those that count)], and how many files were not there. The arena turns some pages that its note leaves out."""
    corpus = json.load(open(os.path.join(arena, 'medir', 'internet_corpus.json')))
    out, missing = [], 0
    for kind in only:
        if kind not in KINDS:
            continue
        name, side, _ = KINDS[kind]
        for i, pages in corpus['sesiones'][name]:
            path = os.path.join(pdfs, i + '.pdf')
            count = [p for p in pages if '%s|%d' % (i, p) in corpus['velocidad'][name]]
            if not count:
                continue
            if os.path.exists(path):
                out.append((kind, path, side, pages, count))
            else:
                missing += 1
    if 'hard' in only:
        folder = os.path.join(arena, 'out')
        for f in sorted(os.listdir(folder)):
            if f.startswith('singularidad_') and f.endswith('.pdf') and 'pergamino' not in f:
                out.append(('hard', os.path.join(folder, f), 1000, [1], [1]))
    return out, missing


def times(engine, s, rounds, folder):
    """{page: (median ms, median ms of processor of its process, ms outside the pages)}"""
    kind, pdf, side, pages, _ = s
    got = [g for g in (draw(engine, pdf, pages, side, folder) for _ in range(rounds)) if g]
    if not got:
        return {}
    med = lambda f: statistics.median(f(g) for g in got)
    cpu = med(lambda g: g[1]['cpu'])
    away = med(lambda g: g[1]['whole'] - sum(g[0].values()))
    return {p: (med(lambda g: g[0][p] + (g[0]['open'] if kind == 'open' else 0)), cpu, away) for p in pages if all(p in g[0] for g in got)}


def reasons(why):
    """The three parts that hold the page up most, without what is not the page."""
    held = sorted(((v['held'], k) for k, v in why['parts'].items() if k not in ('output', 'window', 'no part of these')), reverse=True)
    whole = sum(h for h, _ in held) or 1
    return ', '.join('%s %d%%' % (k.split(':')[0] if len(k) > 24 else k, round(100 * h / whole)) for h, k in held[:3])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('engine')
    ap.add_argument('arena', nargs='?')
    ap.add_argument('--before', metavar='ENGINE')
    ap.add_argument('--only', nargs='+', choices=[*KINDS, 'hard'], default=[*KINDS, 'hard'])
    ap.add_argument('--pages', nargs='+', metavar='FILE:PAGE[@SIDE]')
    ap.add_argument('--pdfs')
    ap.add_argument('--rounds', type=int, default=3)
    ap.add_argument('--slower', type=float, help='one number for every page, and not that of its kind')
    ap.add_argument('--top', type=int, default=25)
    ap.add_argument('--json', metavar='FILE', help='a line for each page of the table, for another script')
    a = ap.parse_args()
    slower = dict.fromkeys(SLOWER, a.slower) if a.slower else SLOWER
    if a.pages:
        todo, missing = [], 0
        for x in a.pages:
            pdf, page = x.rsplit(':', 1)
            page, _, side = page.partition('@')
            todo.append(('own', pdf, int(side or 1000), [int(page)], [int(page)]))
    elif a.arena:
        todo, missing = sessions(a.arena, a.pdfs or os.path.join(a.arena, 'out', 'internet'), a.only)
    else:
        ap.error('an ARENA, or --pages')
    rows, notes = [], {}
    with tempfile.TemporaryDirectory() as folder:
        for s in todo:
            now = {}
            old = {}
            for r in range(a.rounds if a.before else 1):       # by turns, so that what the computer does falls on both
                for engine, into in ((a.engine, now), (a.before, old)) if r % 2 == 0 else ((a.before, old), (a.engine, now)):
                    if engine:
                        for p, v in times(engine, s, 1 if a.before else a.rounds, folder).items():
                            into.setdefault(p, []).append(v)
            for p in s[4]:
                if p not in now:
                    print('NOT DRAWN: %s page %d' % (os.path.basename(s[1]), p))
                    continue
                v = [statistics.median(x) for x in zip(*now[p])]
                b = [statistics.median(x) for x in zip(*old[p])] if p in old else None
                rows.append({'kind': s[0], 'pdf': s[1], 'side': s[2], 'page': p, 'ms': v[0], 'cpu': v[1], 'outside': v[2], 'before': b, 'loss': 0.0})
                if s[0] in KINDS:
                    notes.setdefault(s[0], {})[(s[1], p)] = note(v[0] * slower[KINDS[s[0]][0]], KINDS[s[0]][2])
        lost = {k: losses(n) for k, n in notes.items()}
        for r in rows:
            # a quarter of the overall is interactivity: a quarter of it for each kind, and a sixteenth for the giant page
            r['loss'] = lost.get(r['kind'], {}).get((r['pdf'], r['page']), 0) / 16
            if r['kind'] == 'hard' and 'abismo' in r['pdf']:
                r['loss'] = (1 - giant_note(r['ms'] * slower['gigante'])) / 64
        rows.sort(key=lambda r: (-round(r['loss'], 6), -r['ms']))
        print('%8s %9s %9s %8s %7s %6s  %-34s %s' % ('loss', 'ms', 'cpu ms', 'outside', 'threads', 'alone', 'page', 'what holds it up'))
        for r in rows[:a.top]:
            got = draw(a.engine, r['pdf'], [r['page']], r['side'], folder, os.path.join(folder, 'profile.txt'))
            name = '%s %s:%d' % (r['kind'], os.path.basename(r['pdf'])[:-4].replace('singularidad_', ''), r['page'])
            if not got:
                print('NOT DRAWN with --profile: ' + name)
                continue
            r['facts'], r['why'] = got[1], got[2]
            w = got[2]
            print('%8.5f %9.2f %9.1f %8.1f %7.1f %5d%%  %-34s %s' % (r['loss'], r['ms'], r['cpu'], r['outside'], w['work_ms'] / w['wall_ms'],
                  round(100 * w['one_ms'] / w['wall_ms']), name, reasons(w)))
            if r['before']:
                was = draw(a.before, r['pdf'], [r['page']], r['side'], folder, os.path.join(folder, 'profile.txt'))
                print('%8s %9.2f %9.1f %8.1f  before (%+.1f%% of time, %+.1f%% of processor)' % ('', *r['before'], 100 * (r['ms'] / r['before'][0] - 1), 100 * (r['cpu'] / max(r['before'][1], 1e-9) - 1)))
                if was and 'parts' in (was[2] or {}):
                    diff = [(w['parts'].get(k, {}).get('held', 0) - was[2]['parts'].get(k, {}).get('held', 0), k) for k in {*w['parts'], *was[2]['parts']} - {'output'}]
                    print('%38s%s' % ('', ', '.join('%s %+.2f ms' % (k, d) for d, k in sorted(diff, key=lambda x: -abs(x[0]))[:3])))
    if missing:
        print('%d documents are not there' % missing)
    for k, n in lost.items():
        print('%s: %d pages take %.5f from the overall score' % (k, len(n), sum(n.values()) / 16))
    if a.json:
        with open(a.json, 'w') as f:
            for r in rows[:a.top]:
                f.write(json.dumps(r) + '\n')


if __name__ == '__main__':
    main()
