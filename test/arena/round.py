#!/usr/bin/env python3
"""round.py: measures an engine with the arena's own scripts, keeps the result, and compares it with an earlier engine.

    python3 test/arena/round.py [COMMIT] --before COMMIT ARENA...      # measure what is not stored, then the table
    python3 test/arena/round.py [COMMIT] --before COMMIT --table [ARENA...]    # only the table, from what is stored
    python3 test/arena/round.py [COMMIT] --before COMMIT --update COMMIT ARENA...    # first, the checkouts go to that commit of the arena
    python3 test/arena/round.py --check                                # do the figures of CHANGELOG.md agree with the file?

ARENA is a checkout of pdf-arena prepared with one seed (docs/measuring.md, "Reproduce"). To compare two engines,
only the seeds in SEEDS. A seed that was never run is for the last check before a release: that needs --release.

results.jsonl has one line for each engine and seed. A line is used again if everything that affects it is the same (KEYS)
and the engine still takes the same time today; otherwise that engine is measured again, and the new line is added.

The files of a checkout are written again, with its seed, when the scripts that write them have changed.

It needs macOS, blood and node in the PATH, and the Python that runs the arena's scripts."""
import argparse, ast, collections, ctypes, datetime, glob, hashlib, json, math, os, re, shutil, signal, statistics
import subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
import traps
from slowest import SLOWER       # the arena's M1 Pro against this machine, for the estimate: by kind of page

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
RESULTS = os.path.join(HERE, 'results.jsonl')
SEEDS = (525608750, 929882226, 840069937)       # the published one, and two that are no longer new
KEYS = ('scripts', 'seed', 'machine', 'macos', 'judges', 'consensus')
JUDGES = ('mupdf', 'pdfium', 'poppler', 'pdfkit')
ADAPTERS = ['medir/adaptadores/' + n for n in ('mupdf.c', 'pdfium.c', 'poppler.cpp', 'pdfkit.swift', 'comun.h')]
CORPORA = ('reales_corpus.json', 'internet_corpus.json')
ROOM = 20               # GB that the files of a checkout may take: 13 of monsters, in their four writings, and the answers
CAP = 12 << 30          # bytes that one process of the engine may use: the arena allows 24 GB, and two hostile files take 9
PASSES = 4              # of the check of the clock
NOISE = 0.05            # two whole runs of one engine, on the same day, differ by up to this (26 Dec 2026)
TOO_NOISY = 0.10        # if the passes of the check differ by more than this, the machine is busy


def sha(*parts):
    return hashlib.sha256('\0'.join(parts).encode()).hexdigest()[:12]


def read(*path, mode='r'):
    with open(os.path.join(*path), mode, **({} if 'b' in mode else {'encoding': 'utf-8'})) as f:
        return f.read()


def out(*cmd, cwd=REPO):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


# ------------------------------------------------------------------------------------------ what affects a result

def code(text):
    """A script of the arena without what changes when a reader is added: how readers are compiled, their versions, the
    texts about them, comments."""
    t = ast.parse(text)
    t.body = [n for n in t.body if not (isinstance(n, ast.FunctionDef) and n.name == 'compilar') and not (
        isinstance(n, ast.Assign) and re.match('TEXTO_|FAMILIA', getattr(n.targets[0], 'id', '')))]
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.Module)) and ast.get_docstring(n) is not None:
            n.body = n.body[1:] or [ast.Pass()]
    used = {n.id for n in ast.walk(t) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    t.body = [n for n in t.body if not (isinstance(n, ast.Assign) and re.search(
        '_(TAG|COMMIT|SHA256|VERSION|BLOOD)$', getattr(n.targets[0], 'id', '')) and n.targets[0].id not in used
        and n.targets[0].id != 'PDFJS_COMMIT')]
    return ast.unparse(t)


def given(arena):
    """The fonts and pictures that the arena puts in its files."""
    return [os.path.relpath(f, arena) for d in ('fuentes', 'jbig2') for f in glob.glob(os.path.join(arena, d, '**'),
            recursive=True) if os.path.isfile(f) and '__pycache__' not in f and '/.' not in f]


def helpers(arena):
    """What the scripts that write the files import, and is not in every commit: the cases of faults, and the letters."""
    return sorted(os.path.basename(f) for p in ('*_fallos.py', 'letras*.py', 'tipos_letra.py') for f in glob.glob(os.path.join(arena, p)))


def scripts(arena):
    """A hash of the arena's scripts, lists and judges' adapters, and of the page that computes the score."""
    names = [n + '.py' for n in ('generar', 'conforme', 'hostil', 'corrientes', 'figuras')] + ['medir/%s.py' % n for n in (
        'arena', 'conformidad', 'estabilidad', 'interactividad', 'internet', 'paginas_corrientes', 'reales', 'referencia', 'versiones')]
    names += helpers(arena) + [n for n in ('medir/sorpresa.py', 'medir/fino.py', 'medir/texto.py') if os.path.exists(os.path.join(arena, n))]
    files = ['medir/internet_lista.json', 'docs/visor.js', *ADAPTERS, *given(arena)]
    return sha(*(n + code(read(arena, n)) for n in names),
               *(n + hashlib.sha256(read(arena, n, mode='rb')).hexdigest() for n in sorted(files)))


def judges(arena):
    """The version that each judge says it has."""
    pdf, res = sorted(glob.glob(os.path.join(arena, 'out/conforme/*.pdf')))[0], {}
    for j in JUDGES:
        for line in out(os.path.join(arena, 'lectores/bin', j), pdf, '100', os.path.join(arena, 'out/round', j), '1').splitlines():
            step = json.loads(line)
            if step.get('paso') == 'motor':
                res[j] = step['version']
    return res


def surprises(arena):
    """Whether that commit of the arena has the surprise PDFs, since 87e449d1."""
    return os.path.exists(os.path.join(arena, 'medir/sorpresa.py'))


def has_text(arena):
    """Whether that commit of the arena has the pages of text, since c4c855c7."""
    return os.path.exists(os.path.join(arena, 'medir/texto.py'))


def corpora_id(folder):
    return sha(*(read(folder, c) for c in CORPORA))


def seed_of(arena):
    return json.loads(read(arena, 'out/hostil/semilla.json'))['semilla']


def conditions(arena):
    os.makedirs(os.path.join(arena, 'out/round'), exist_ok=True)
    return {'arena': out('git', 'rev-parse', '--short=7', 'HEAD', cwd=arena), 'scripts': scripts(arena), 'seed': seed_of(arena),
            'machine': '%s, %d GB' % (out('sysctl', '-n', 'machdep.cpu.brand_string'), int(out('sysctl', '-n', 'hw.memsize')) >> 30),
            'macos': '%s (%s)' % (out('sw_vers', '-productVersion'), out('sw_vers', '-buildVersion')),
            'judges': judges(arena), 'consensus': corpora_id(os.path.join(arena, 'medir'))}


def engine(ref):
    """(the last commit that touched it, what identifies its code). The number of the version does not count: a release only
    changes that."""
    commit = out('git', 'log', '-1', '--format=%h', '--abbrev=7', ref, '--', 'engine', 'app', 'package.blood')
    main = re.sub(r'(const VERSION: str = ).*', r'\1', out('git', 'show', commit + ':app/main.blood'))
    return commit, sha(out('git', 'ls-tree', '-r', commit, '--', 'engine', 'package.blood'), main)


def lines():
    return [json.loads(l) for l in read(RESULTS).splitlines()] if os.path.exists(RESULTS) else []


def stored(all_lines, code_id, now):
    """The last line of that engine that was measured under the conditions `now`, or None."""
    return next((l for l in reversed(all_lines) if l['engine'] == code_id and all(l[k] == now[k] for k in KEYS)), None)


def why_not(all_lines, code_id, now):
    """What has changed since the nearest line of that engine on that seed."""
    old = [l for l in all_lines if l['engine'] == code_id and l['seed'] == now['seed']]
    if not old:
        return 'never measured on this seed'
    return 'changed since then: ' + ', '.join(min(([k for k in KEYS if l[k] != now[k]] for l in reversed(old)), key=len))


# ------------------------------------------------------------------------------------------ the checkouts of the arena

def update(arena, ref):
    """Takes a checkout to another commit of the arena. The files that were changed there, which are results and lists, are kept in
    out/round/before-COMMIT, and our own results go on: the estimate of older lines needs them."""
    git = lambda *a: out('git', *a, cwd=arena)
    git('fetch', '-q', 'origin')
    old, new = (git('rev-parse', '--short=7', r + '^{commit}') for r in ('HEAD', ref))
    if old == new:
        return
    if git('diff', '--name-only', old, new, '--', *ADAPTERS):
        raise SystemExit('%s: the programs of the judges change in %s: take it there by hand, and `medir/arena.py compilar`' % (arena, new))
    keep = os.path.join(arena, 'out/round/before-' + old)
    changed = [n for n in git('diff', '--name-only', 'HEAD').splitlines() if os.path.exists(os.path.join(arena, n))]
    for n in changed:
        os.makedirs(os.path.dirname(os.path.join(keep, n)), exist_ok=True)
        shutil.copy2(os.path.join(arena, n), os.path.join(keep, n))
    git('checkout', '-q', '-f', '--detach', new)
    for n in changed:
        if n.endswith('.jsonl') and os.path.exists(os.path.join(arena, n)):
            there = set(read(arena, n).splitlines())
            with open(os.path.join(arena, n), 'a', encoding='utf-8') as f:
                f.writelines(l + '\n' for l in read(keep, n).splitlines() if l not in there and json.loads(l).get('lector') == 'sanguina')
    print('%s: from %s to %s of the arena; what had changed there is in %s' % (arena, old, new, keep), flush=True)


WRITERS = (('hostil', 'todos'), ('conforme', 'todos'), ('corrientes',), ('letras',), ('generar', 'todos'), ('medir/referencia',), ('medir/versiones', 'generar'))


def written(arena):
    """What identifies the files of a checkout: its seed and all that writes them."""
    return sha(str(seed_of(arena)), *(code(read(arena, n)) for n in ('figuras.py', *(w[0] + '.py' for w in WRITERS if w[0] != 'letras'), *helpers(arena))),
               *(n + hashlib.sha256(read(arena, n, mode='rb')).hexdigest() for n in sorted(given(arena))))


def prepare(arenas):
    """Writes the files of each checkout with its seed, and the computed answers, if what writes them is not what it was."""
    for i, a in enumerate(arenas):
        mark, now = os.path.join(a, 'out/round/written'), written(a)
        done = read(mark).split('\n') if os.path.exists(mark) else []
        if done[:1] != [now]:
            done = [now]
        left = [w for w in WRITERS if w[0] not in done and (w[0] != 'letras' or has_text(a))]
        if not left:
            continue
        os.makedirs(os.path.dirname(mark), exist_ok=True)
        free = shutil.disk_usage(os.path.join(a, 'out')).free >> 30
        need = ROOM * (len(arenas) - i)     # said at the beginning, and not after hours
        if free < need:
            raise SystemExit('%s: %d GB free, and the files from here on may need %d' % (a, free, need))
        print('%s: the files of the seed %d are written again' % (a, seed_of(a)), flush=True)
        for name, *args in left:
            if name == 'medir/referencia':
                answers(a)
            else:
                script(a, name, *args, *([] if name.startswith('medir/') else ['--semilla', str(seed_of(a))]))
            done.append(name)     # one by one: they take long, and the next time it goes on from here
            with open(mark, 'w') as f:
                f.write('\n'.join(done))


# ------------------------------------------------------------------------------------------ the clock

def mean(ms):
    return math.exp(statistics.fmean((math.log(max(x, 0.01)) for x in ms)))


def drift(passes, before):
    """(today's time / the stored one, the noise). `passes`: one {page: time} for each pass; `before`: the geometric mean."""
    now = mean([statistics.median(p[q] for p in passes) for q in passes[0]])
    each = [mean(p.values()) for p in passes]
    return now / before, max(NOISE, (max(each) - min(each)) / now)


def same_speed(measured):
    """Whether every (ratio, noise) says that the stored times are still good, or None if the noise does not let it say."""
    if any(noise > TOO_NOISY for _, noise in measured):
        return None
    return all(abs(ratio - 1) <= noise for ratio, noise in measured)


def clock(arena, exe, line):
    """Under a minute: 120 pages of the internet with the engine, the way the arena times them, against what is stored. The
    monsters are not here: the arena times them only once, and one was found 7 % away from its stored time."""
    install([arena], exe)
    sys.path[:0] = [arena, os.path.join(arena, 'medir')]
    import arena as A, internet     # only the first arena that is asked for
    passes, t0, res = {'open': [], 'zoom': []}, time.time(), []
    A.esperar_libre()
    for _ in range(PASSES + 1):
        for name, test in (('open', 'abrir'), ('zoom', 'ampliar')):
            passes[name].append({})
            for doc, pages in internet.corpus()['sesiones'][test]:
                steps = internet.pasar('sanguina', doc, pages, internet.PRUEBAS[test][1], mirar=False)[1]
                for k in pages:
                    if k in steps:
                        passes[name][-1][doc, k] = 1000 * (steps[k] + (steps['abrir'] if name == 'open' else 0))
    for name, ps in passes.items():     # the first pass of a program just copied is up to 40 % slower: it does not count
        res.append(drift(ps[1:], line['times'][name + '_ms']))
        print('  %-5s %+.1f %% against what is stored, noise %.1f %%' % (name, 100 * (res[-1][0] - 1), 100 * res[-1][1]))
    print('  the check took %.0f s' % (time.time() - t0), flush=True)
    return same_speed(res)


# ------------------------------------------------------------------------------------------ measuring

def build(commit, code_id, arena):
    folder = os.path.join(arena, 'out/round/engines')
    exe, src = os.path.join(folder, code_id), os.path.join(folder, code_id + '.src')
    if not os.path.exists(exe):
        shutil.rmtree(src, ignore_errors=True)
        os.makedirs(src)
        tar = subprocess.run(['git', 'archive', commit], cwd=REPO, stdout=subprocess.PIPE, check=True).stdout
        subprocess.run(['tar', 'x', '-C', src], input=tar, check=True)
        print('building', commit, flush=True)
        subprocess.run(['blood', 'build', 'sanguina.main', '-o', exe + '.new'], cwd=src, check=True, stdout=subprocess.DEVNULL)
        os.replace(exe + '.new', exe)
        shutil.rmtree(src)
    return exe


def install(arenas, exe):
    for a in arenas:
        own = os.path.join(a, 'lectores/bin/sanguina')
        shutil.copy2(exe, own + '.new')
        os.replace(own + '.new', own)


def watch(exes, stop, peak):
    """Kills the engine over CAP: macOS does not. It counts what macOS has compressed too, unlike the arena."""
    lib = ctypes.CDLL('/usr/lib/libproc.dylib')
    exes = {os.path.realpath(e).encode() for e in exes}
    while not stop.wait(0.1):
        pids, path, info = (ctypes.c_int * 8192)(), ctypes.create_string_buffer(4096), (ctypes.c_uint64 * 64)()
        for pid in pids[:max(0, lib.proc_listallpids(pids, ctypes.sizeof(pids)))]:
            if pid > 0 and lib.proc_pidpath(pid, path, 4096) > 0 and path.value in exes and not lib.proc_pid_rusage(pid, 0, ctypes.byref(info)):
                peak[0] = max(peak[0], info[9])         # ri_phys_footprint
                if info[9] > CAP:
                    os.kill(pid, signal.SIGKILL)
                    print('KILLED: a process of the engine over %d GB' % (CAP >> 30), flush=True)


def answers(arena):
    """The computed answers of the monsters, four at a time: most use a single thread."""
    names = sorted(set(re.findall(r"\(f?'([a-z]+)_p[\d{]", read(arena, 'medir/referencia.py'))))
    if not names:
        return script(arena, 'medir/referencia')
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda n: script(arena, 'medir/referencia', n), names))


def script(arena, name, *args):
    what = args[0] if args and args[0][0] != '-' else ''
    t0, log = time.time(), os.path.join(arena, 'out/round/%s.log' % '-'.join(filter(None, (os.path.basename(name), what))))
    with open(log, 'w') as f:
        if subprocess.run([sys.executable, name + '.py', *args], cwd=arena, stdout=f, stderr=f).returncode:
            raise SystemExit('%s failed: see %s' % (name, log))
    print('  %-26s %-9s %-12s %5.0f s' % (name, what, os.path.basename(arena), time.time() - t0), flush=True)


def consensus(arenas, now, all_lines):
    """Leaves in every arena the pages that the judges agree on. The judges draw again only if they or the lists change."""
    first = arenas[0]
    keep = os.path.join(first, 'out/reales/consensus')
    key = sha(code(read(first, 'medir/reales.py')), code(read(first, 'medir/internet.py')), read(first, 'medir/internet_lista.json'),
              now['machine'], now['macos'], json.dumps(now['judges'], sort_keys=True))
    drawn = all(os.path.exists(os.path.join(first, 'out', f)) for j in JUDGES for f in ('reales/bloques/%s.npz' % j, *(
        'internet/bloques/%s-%s.npz' % (j, p) for p in ('acierto', 'pasar', 'abrir', 'ampliar'))))
    if not drawn or not os.path.exists(os.path.join(keep, 'key')) or read(keep, 'key') != key:
        mine = os.path.join(first, 'medir')
        if drawn and any(all(l[k] == now[k] for k in KEYS if k != 'seed') for l in all_lines):
            print('consensus: that of this checkout is one of the stored ones')
        else:
            print('consensus: the lists or the judges are new, so the judges draw everything', flush=True)
            for s in ('reales', 'internet'):
                if s == 'reales' and surprises(first):      # that arena also wants Ghostscript, which may not be here
                    script(first, os.path.join(HERE, 'nogs'), s, 'consenso')
                else:
                    script(first, 'medir/' + s, 'consenso')
        os.makedirs(keep, exist_ok=True)
        for c in CORPORA:
            shutil.copy2(os.path.join(mine, c), keep)
        with open(os.path.join(keep, 'key'), 'w') as f:
            f.write(key)
    for a in arenas:
        for c in CORPORA:
            shutil.copy2(os.path.join(keep, c), os.path.join(a, 'medir'))
    for a in arenas:        # the surprise PDFs of its seed: 600 MB to download, and the judges draw them
        if surprises(a) and not os.path.exists(os.path.join(a, 'out/sorpresa/%d/detalle.json' % seed_of(a))):
            script(a, os.path.join(HERE, 'nogs'), 'sorpresa', 'nueva', '--semilla', str(seed_of(a)))
    return corpora_id(keep)


def score(arena):
    for s in ('conformidad', 'estabilidad', 'interactividad', 'reales'):
        out(sys.executable, 'medir/%s.py' % s, 'web', cwd=arena)
    out(sys.executable, os.path.join(HERE, 'score.py'), arena, cwd=arena)
    return json.loads(out('node', os.path.join(HERE, 'score.js'), 'docs', cwd=arena))[0]


def overall(scores):
    """The score of the arena's page, from those of its axes. Since 112527f3, with text, the basic ones multiply one by one."""
    if 'text' in scores:
        return statistics.fmean(scores[k] for k in ('conformance', 'performance', 'stability', 'interactivity')) * scores['everyday'] * scores['text'] * scores['real']
    return statistics.fmean(scores[k] for k in ('conformance', 'performance', 'stability', 'fidelity', 'interactivity') if k in scores) * (
        scores['everyday'] + scores['real']) / 2


def slowed(reg, by):
    """A result of internet.py or of interactividad.py, as if each page had taken longer, by what `by` says of its kind."""
    kinds = {'scroll_ms': 'scroll', 'zoom_ms': 'zoom', 'gigante_ms': 'gigante'}
    out = {k: v * by[kinds[k]] if k in kinds and v is not None else v for k, v in reg.items()}
    if reg.get('salto_muestras'):
        out['salto_muestras'] = [v if v is None else v * by['salto'] for v in reg['salto_muestras']]
    if 'ms' in reg:
        out['ms'] = {p: {q: v * by[p] for q, v in pages.items()} for p, pages in reg['ms'].items()}
    return out


def strict(arena, line, by=SLOWER, corpus=None):
    """An ESTIMATE of the score on the arena's own Mac: these times made longer, against the times of the judges that the
    arena publishes, with the arena's own sums. None if the checkout no longer has the results of that engine."""
    sys.path[:0] = [arena, os.path.join(arena, 'medir')]
    import interactividad, internet     # only the first arena that is asked for
    last = {}
    for name in ('internet', 'interactividad'):
        for r in map(json.loads, read(arena, 'medir/%s.jsonl' % name).splitlines()):
            if r['lector'] == 'sanguina' and r.get('binario') == line['binary'] and r['fecha'] <= line['date']:
                last[name] = r
    if len(last) < 2 or last['interactividad'].get('semilla') != line['seed']:
        return None
    corpus = corpus or json.loads(out('git', 'show', 'HEAD:medir/internet_corpus.json', cwd=arena))     # the working file is ours
    parts, inter = interactividad.puntuar(slowed(last['interactividad'], by), internet.puntuar(slowed(last['internet'], by), corpus))
    return {'interactivity': round(inter, 5), 'overall': round(overall({**line['scores'], 'interactivity': inter}), 5),
            'parts': {k: round(v, 4) for k, v in parts.items()}, 'slower': by}


def with_strict(arena, line):
    if line.get('strict', {}).get('slower') == SLOWER:      # the older ones took 1.45 for everything
        return line
    own = json.loads(read(arena, 'medir/internet_corpus.json'))
    if not (same := strict(arena, line, dict.fromkeys(SLOWER, 1), own)):
        return line
    if abs(same['overall'] - line['overall']) > 0.0002:     # the sums above must give the score itself with nothing changed
        raise SystemExit('the estimate does not follow the sums of the arena: %s, %s' % (same, line['overall']))
    return {**line, 'strict': strict(arena, line)}


def summary(folder, binary, seed, s):
    """The part of a line that comes from the arena's result files in `folder`, for that binary, and from its score `s`."""
    def rows(name, *key):
        found = {}
        with open(os.path.join(folder, name + '.jsonl'), encoding='utf-8') as f:
            for r in map(json.loads, f):
                if r['lector'] == 'sanguina' and r.get('binario') == binary and r.get('semilla', seed) == seed:
                    found[tuple(r[k] for k in key)] = r
        if not found:
            raise SystemExit('%s has nothing of %s with the seed %s' % (name, binary, seed))
        return found
    monsters, hostile, tests = rows('resultados', 'pdf', 'sesion'), rows('estabilidad', 'caso'), rows('conformidad', 'prueba')
    versions = rows('versiones', 'pdf', 'sesion', 'version')        # each monster, written in other ways
    everyday, pdfjs, web, inter = (rows(n)[()] for n in ('paginas_corrientes', 'reales', 'internet', 'interactividad'))
    text = rows('texto')[()] if 'texto' in s['ax'] else None
    surprise = rows('sorpresa')[()] if os.path.exists(os.path.join(folder, 'sorpresa.jsonl')) else None
    fuzz = hostile.pop(('fuzz',))
    good = lambda r: r['cuenta'].get('bien', 0)
    suites = {'everyday': [good(everyday), everyday['paginas']],
              'conformance': [sum(r['clase'] == 'bien' for r in tests.values()), len(tests)],
              'monsters': [s['cu']['rend'], len(monsters)],
              'versions': [sum(not any(r['mal'].values()) for r in versions.values()), len(versions)],
              'hostile': [sum(r['estado'] == 'aguanta' for r in hostile.values()), len(hostile)],
              'mutations': [fuzz['cuenta']['aguanta'], fuzz['n']],
              'pdfjs': [good(pdfjs), pdfjs['juzgadas']], 'internet': [good(web), web['juzgadas']],
              **({'surprise': [good(surprise), surprise['juzgadas']]} if surprise else {}), **({'text': [text['bien'], text['paginas']]} if text else {})}
    axes = {'everyday': 'corr', 'conformance': 'conf', 'hostile': 'est', **({'text': 'texto'} if text else {})}
    if any(suites[k][0] != s['cu'][c] for k, c in axes.items()):
        raise SystemExit('the score of %s is not that of its results: %s, %s' % (folder, suites, s['cu']))
    heaviest = lambda d: max((round(r['rss_mb']), k[0]) for k, r in d.items())
    jump = sorted(inter['salto_muestras'])[1]
    everything = [*monsters.values(), *versions.values(), *hostile.values(), fuzz, *tests.values(), everyday, pdfjs, web, inter, *([text] if text else [])]
    return {'date': max(r['fecha'] for r in everything), 'version': monsters['babel', 'portada']['motor'].get('version'),
            'suites': suites, 'scores': {n: round(s['ax'][k], 5) for n, k in (
                ('everyday', 'corr'), ('text', 'texto'), ('conformance', 'conf'), ('performance', 'rend'), ('stability', 'estab'), ('real', 'real'),
                ('fidelity', 'fid'), ('interactivity', 'inter')) if k in s['ax']}, 'overall': round(s['m'], 5),
            'times': {'monsters_s': {p if n == 'portada' else p + '/' + n: round(sum(x.get('s', 0) for x in r['pasos'] if x['paso'] == 'pagina'), 3)
                                     for (p, n), r in monsters.items()},
                      'versions_s': {'%s, writing %d' % (p if n == 'portada' else p + '/' + n, v): round(sum(t or 0 for t in r['tiempos'].values()), 3)
                                     for (p, n, v), r in versions.items()},
                      'scroll_ms': inter['scroll_ms'], 'jump_ms': jump, 'zoom4000_ms': inter['zoom_ms'], 'giant_ms': inter['gigante_ms'],
                      **{k + '_ms': round(mean(web['ms'][p].values()), 3) for k, p in (('turn', 'pasar'), ('open', 'abrir'), ('zoom', 'ampliar'))}},
            'memory_mb': {'monsters': heaviest(monsters), 'versions': heaviest(versions), 'hostile': heaviest(hostile)},
            'busy': max(r.get('ocupado') or 0 for r in (*monsters.values(), *versions.values(), web, inter))}


def measure(arenas, exe, commit, code_id, nows, all_lines):
    install(arenas, exe)
    binary = hashlib.sha256(read(exe, mode='rb')).hexdigest()[:12]
    stop, peak = threading.Event(), [0]
    threading.Thread(target=watch, args=([os.path.join(a, 'lectores/bin/sanguina') for a in arenas], stop, peak), daemon=True).start()
    first, t0 = arenas[0], time.time()
    run = lambda jobs: [script(a, 'medir/' + s, 'medir', '--lectores', 'sanguina') for a, s in jobs]
    try:
        # The hostile files alone: some take 9 GB, and others two thirds of the time that they are given. What may need a correction goes first.
        run([(a, s) for a in arenas for s in ('estabilidad', 'conformidad', 'arena', 'versiones')])
        traps.look(os.path.join(first, 'lectores/bin/sanguina'), [os.path.join(a, 'out/hostil') for a in arenas])     # the arena does not count them
        # Here time does not count, so two queues at once.
        with ThreadPoolExecutor(2) as ex:
            list(ex.map(run, ([(first, 'reales')], [(a, s) for a in arenas for s in ('paginas_corrientes', *(['texto'] if has_text(a) else []))])))
        for a in arenas:
            if surprises(a):
                script(a, 'medir/sorpresa', 'medir', '--semilla', str(seed_of(a)), '--lectores', 'sanguina')
        run([(first, 'internet')])      # from here on there is a clock: nothing else may run
        for a in arenas[1:]:            # the real pages do not depend on the seed
            for r in ('reales.jsonl', 'internet.jsonl'):
                shutil.copy2(os.path.join(first, 'medir', r), os.path.join(a, 'medir'))
        run([(a, 'interactividad') for a in arenas])
    finally:
        stop.set()
    with ThreadPoolExecutor(len(arenas)) as ex:
        scores = list(ex.map(score, arenas))
    new = []
    for a, s in zip(arenas, scores):
        part = summary(os.path.join(a, 'medir'), binary, nows[a]['seed'], s)
        part['memory_mb']['footprint'] = peak[0] >> 20
        new.append(with_strict(a, {'commit': commit, 'engine': code_id, 'binary': binary,
                                   'first': all(l['seed'] != nows[a]['seed'] for l in all_lines), **nows[a], **part}))
    with open(RESULTS, 'a', encoding='utf-8') as f:
        f.writelines(json.dumps(l, ensure_ascii=False) + '\n' for l in new)
    print('  measured in %.1f minutes' % ((time.time() - t0) / 60), flush=True)
    return new


def results_of(ref, arenas, nows, again=False):
    """One line of that engine for each arena: the stored one while it is good, or a new one."""
    (commit, code_id), all_lines = engine(ref), lines()
    print('%s (%s)' % (ref, commit), flush=True)
    exe, have = build(commit, code_id, arenas[0]), {}
    for a in arenas:
        have[a] = None if again else stored(all_lines, code_id, nows[a])
        print('  %s: %s' % (nows[a]['seed'], 'stored on ' + have[a]['date'] if have[a] else
                            'asked to measure again' if again else why_not(all_lines, code_id, nows[a])), flush=True)
    a = next((a for a in arenas if have[a]), None)
    same = clock(a, exe, have[a]) if a else True
    if same is None:
        raise SystemExit('the machine is busy, and what is measured now is worth nothing: again when it is quiet')
    if not same:
        print('  the stored times are not good today: this engine is measured in full')
        have = dict.fromkeys(arenas)
    todo = [a for a in arenas if not have[a]]
    if todo:
        have.update(zip(todo, measure(todo, exe, commit, code_id, nows, all_lines)))
    return [with_strict(a, have[a]) for a in arenas]


# ------------------------------------------------------------------------------------------ tables

ROWS = (('Everyday pages', 'everyday'), ('Text', 'text'), ('Conformance', 'conformance'), ('Performance (monsters drawn and accepted)', 'monsters'),
        ('The monsters in other writings', 'versions'),
        ('Stability, hostile files', 'hostile'), ('Stability, mutations', 'mutations'), ('Real pages, pdf.js', 'pdfjs'),
        ('Real pages, internet', 'internet'), ('Real pages, surprise', 'surprise'))

PARTS = {'pasar': 'turn a page', 'abrir': 'open', 'ampliar': 'zoom', 'scroll': 'scroll', 'salto': 'jump', 'zoom': 'zoom of the scroll', 'gigante': 'giant page'}


def table(after, before=None, short=False):
    """Markdown, a column for each seed. `short` puts in one sentence the suites with nothing to tell."""
    rows, full, every = [], [], after + (before or [])
    pair = lambda f: [(f(b), f(a)) if before else (f(a),) for a, b in zip(after, before or after)]
    cell = lambda p: p[0] if len(set(p)) == 1 else '%s → %s' % p
    for name, k in ROWS:
        if not all(k in l['suites'] for l in every):        # the arena has it since 26 December 2026
            continue
        cells = pair(lambda l: '%d / %d' % tuple(l['suites'][k]))
        if short and all(l['suites'][k][0] == l['suites'][k][1] for l in after + (before or [])):
            full.append({'everyday': 'everyday pages', 'hostile': 'hostile files', 'versions': 'the monsters in other writings'}.get(k, k))
        else:
            rows.append((name, map(cell, cells)))
    for name, f in (('Fidelity', lambda l: '%.3f' % l['scores']['fidelity']) if all('fidelity' in l['scores'] for l in every) else
                    ('Hard pages, by how near they are', lambda l: '%.3f' % l['scores']['performance']), ('Interactivity', lambda l: '%.3f' % l['scores']['interactivity']),
                    ('**Overall, as the arena computes it**', lambda l: '%.3f' % l['overall'])):
        rows.append((name, map(cell, pair(f))))
    by = [l['strict'].get('slower', 1.45) if 'strict' in l else None for l in every]
    if by[0] and all(b == by[0] for b in by):       # two estimates made in different ways are not compared
        how = 'as if all took 1.45 times longer' if by[0] == 1.45 else 'estimate for the arena\'s M1 Pro'
        for name, k in (('Interactivity', 'interactivity'), ('Overall', 'overall')):
            rows.append(('%s, %s' % (name, how), map(cell, pair(lambda l: '%.4f' % l['strict'][k]))))
        if not short:
            for k in after[0]['strict']['parts']:
                rows.append(('%s, %s' % (PARTS.get(k, k).capitalize(), how), map(cell, pair(lambda l: '%.3f' % l['strict']['parts'][k]))))
    if not short:
        t = lambda k: lambda l: '%.1f' % l['times'][k]
        rows += [('Internet: turn a page / open / zoom, ms', map(cell, pair(lambda l: ' / '.join(t(k)(l) for k in ('turn_ms', 'open_ms', 'zoom_ms'))))),
                 ('Slowest monster, s', map(cell, pair(lambda l: '%.1f %s' % max((s, n) for n, s in l['times']['monsters_s'].items())))),
                 *([('Slowest in another writing, s', map(cell, pair(lambda l: '%.1f %s' % max((s, n) for n, s in l['times']['versions_s'].items()))))]
                   if all('versions' in l['suites'] for l in every) else []),
                 ('All the monsters, s', map(cell, pair(lambda l: '%.1f' % sum(l['times']['monsters_s'].values())))),
                 ('Most memory, monsters / hostile, MB', map(cell, pair(lambda l: '%d / %d' % (l['memory_mb']['monsters'][0], l['memory_mb']['hostile'][0]))))]
    text = ['| Suite | ' + ' | '.join('%d%s' % (l['seed'], ' (first run)' if l['first'] else '') for l in after) + ' |',
            '|---' * (len(after) + 1) + '|', *('| %s | %s |' % (n, ' | '.join(c)) for n, c in rows)]
    if full:
        text += ['', 'Full%s: %s.' % (' before and after' if before else '', ', '.join(full))]
    return '\n'.join(text)


def pairs(all_lines, after_id, before_id=None):
    """For each of SEEDS, the last line of an engine and, under the same conditions, that of the other."""
    found = []
    for seed in SEEDS:
        l = next((l for l in reversed(all_lines) if l['engine'] == after_id and l['seed'] == seed), None)
        b = l and stored(all_lines, before_id, l)
        if l and (b or not before_id):
            found.append((l, b))
    return [l for l, _ in found], [b for _, b in found] if before_id else None


def check(changelog, all_lines):
    """After each `<!-- figures AFTER [BEFORE] DAY -->` comes the table of those two commits, with what was stored
    until then. DAY may have an hour, for an engine that was measured again later on the same day."""
    marks = list(re.finditer(r'<!-- figures (\w+) (?:(\w+) )?(\d{4}-\d\d-\d\d(?:T\d\d)?) -->\n', changelog))
    bad = [] if marks else ['CHANGELOG.md has no figures']
    for m in marks:
        known = [l for l in all_lines if l['date'][:len(m[3])] <= m[3] and l['commit'] in (m[1], m[2])]
        ids = {l['commit']: l['engine'] for l in known}
        after, before = pairs(known, ids.get(m[1]), ids.get(m[2])) if m[1] in ids and (not m[2] or m[2] in ids) else ([], None)
        if not after:
            bad.append('%s: nothing stored' % m[0].strip())
        elif not changelog[m.end():].startswith(table(after, before, short=True) + '\n'):
            bad.append('%sshould be followed by\n%s' % (m[0], table(after, before, short=True)))
    return bad


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('names', nargs='*', metavar='[COMMIT] ARENA...')
    p.add_argument('--before', metavar='COMMIT', help='the engine to compare with, by commit or tag')
    p.add_argument('--release', action='store_true', help='allow seeds out of SEEDS: only for the last check before a release')
    p.add_argument('--update', metavar='COMMIT', help='take the checkouts to this commit of the arena before anything else')
    p.add_argument('--again', action='store_true', help='measure the new engine even if it is stored')
    p.add_argument('--table', action='store_true', help='only print what is stored')
    p.add_argument('--check', action='store_true', help='compare the figures of CHANGELOG.md with the stored ones')
    o = p.parse_intermixed_args()      # COMMIT --before COMMIT ARENA...
    if o.check:
        bad = check(read(REPO, 'CHANGELOG.md'), lines())
        raise SystemExit('\n\n'.join(bad) if bad else print('CHANGELOG.md agrees with results.jsonl'))
    arenas = [os.path.abspath(n) for n in o.names if os.path.isdir(os.path.join(n, 'medir'))]
    refs = [n for n in o.names if not os.path.isdir(os.path.join(n, 'medir'))] or ['HEAD']
    if len(refs) > 1:
        p.error('neither a prepared arena nor the only commit: ' + ' '.join(refs))
    if o.table:
        after, before = pairs(lines(), engine(refs[0])[1], engine(o.before)[1] if o.before else None)
        where = {conditions(a)['seed']: a for a in arenas}      # with arenas, older lines get their estimate too
        after, before = ([with_strict(where[l['seed']], l) if l['seed'] in where else l for l in ls] if ls else ls for ls in (after, before))
        raise SystemExit('nothing stored for that' if not after else print(table(after, before)))
    if not arenas:
        p.error('no prepared arena')
    if out('git', 'status', '--porcelain', 'engine', 'app', 'package.blood'):
        print('NOTE: the changes that are not committed are not measured')
    if subprocess.run(['pgrep', '-f', r'medir/[a-z_]+[.]py (medir|consenso)'], stdout=subprocess.DEVNULL).returncode == 0:
        raise SystemExit('another measurement of the arena is running: the times would be worth nothing')
    for a in arenas:
        if seed_of(a) not in SEEDS and not o.release:
            raise SystemExit('%s is not one of the seeds to compare with (%s).%s' % (seed_of(a), ', '.join(map(str, SEEDS)),
                             '' if any(l['seed'] == seed_of(a) for l in lines()) else ' It was never run: keep it for the last check before a release, with --release.'))
    if o.update:
        for a in arenas:
            update(a, o.update)
    prepare(arenas)
    nows, all_lines = {a: conditions(a) for a in arenas}, lines()
    seen = {l['seed'] for l in all_lines}
    for n in nows.values():
        print('seed %s: %s' % (n['seed'], 'to compare' if n['seed'] in SEEDS else 'used before, so it proves less than a new one'
                               if n['seed'] in seen else 'NEW, this is its first run'))
    if len({n['scripts'] for n in nows.values()}) > 1:
        raise SystemExit('the arenas do not have the same scripts')
    agreed = consensus(arenas, nows[arenas[0]], all_lines)
    for n in nows.values():
        n['consensus'] = agreed
    before = results_of(o.before, arenas, nows) if o.before else None
    after = results_of(refs[0], arenas, nows, o.again)
    print('\n%s%s, arena %s\n' % (after[0]['commit'], ' against ' + before[0]['commit'] if before else '', after[0]['arena']))
    print(table(after, before))


if __name__ == '__main__':
    main()
