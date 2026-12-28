"""traps.py ENGINE FOLDER...: opens every PDF of the folders and says where the engine stops by a fault of its own: a trap ends it with
101, and a crash with a signal. The arena only counts the signals. Run it with a limit of memory on Linux."""
import glob, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor


def stops(exe, path):
    """What it says when it stops, or None. An error that it tells, with 1, is not a fault."""
    with tempfile.TemporaryDirectory() as folder:
        try:
            r = subprocess.run([exe, path, '1000', os.path.join(folder, 'p'), '1'], capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            return 'over 120 s'
    if r.returncode not in (0, 1):
        return '%d %s' % (r.returncode, r.stderr.decode('utf-8', 'replace').split('\n')[0])


def look(exe, folders):
    files = [f for d in folders for f in sorted(glob.glob(os.path.join(d, '**/*.pdf'), recursive=True))]
    with ThreadPoolExecutor(2) as pool:
        bad = [(f, s) for f, s in zip(files, pool.map(lambda f: stops(exe, f), files)) if s]
    for f, s in bad:
        print('  STOPS at %s: %s' % (f, s))
    print('  %d files, the engine stops at %d' % (len(files), len(bad)), flush=True)
    return len(bad)


if __name__ == '__main__':
    sys.exit(look(os.path.abspath(sys.argv[1]), sys.argv[2:]) != 0 or len(sys.argv) < 3)
