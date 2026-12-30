"""mix.py BINARY COUNT SEED FOLDER...: mixes the objects of real PDFs, COUNT times, and draws what comes out.
Swaps references, nests and repeats, changes types and filters, cuts and joins streams, takes objects from other files and
puts them where another kind is expected. Says which files make the engine stop, take more than 90 seconds or 1 GB, and
leaves them in ./mix.noindex. Files with object streams are only useful once written without them (qpdf --object-streams=disable)."""
import glob, json, os, random, re, sys, time
from concurrent.futures import ThreadPoolExecutor
# a slow computer needs more than the engine gives by itself
os.environ.setdefault('SANGUINA_LIMIT', '80')

exe, count, seed, out = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), 'mix.noindex'
files = sorted(f for d in sys.argv[4:] for f in glob.glob(d + '/**/*.pdf', recursive=True) if os.path.getsize(f) < 1000000)
OBJ = re.compile(rb'(?<![0-9])(\d{1,7}) (\d{1,5}) obj\b(.*?)\bendobj', re.S)
REF = re.compile(rb'(?<![0-9.])(\d{1,7}) \d{1,5} R\b')
FILTERS = [b'FlateDecode', b'LZWDecode', b'DCTDecode', b'JPXDecode', b'JBIG2Decode', b'CCITTFaxDecode', b'RunLengthDecode', b'ASCIIHexDecode', b'ASCII85Decode', b'BrotliDecode', b'Crypt']
VALUES = [b'null', b'true', b'-1', b'0', b'1e9', b'/Name', b'()', b'[]', b'<<>>', b'[0 0 0 0 0 0]', b'[/Pattern]', b'/DeviceN', b'/Pattern']
# what an object of another file may be put as
KEYS = [b'SMask', b'Mask', b'ColorSpace', b'Group', b'OC', b'Font', b'XObject', b'Pattern', b'Shading', b'ExtGState', b'Function', b'DecodeParms',
        b'AP', b'Annots', b'Resources', b'Contents', b'FontFile2', b'FontFile3', b'ToUnicode', b'Encoding', b'CharProcs', b'DescendantFonts', b'TR', b'Kids', b'Parent', b'Metadata', b'V', b'Opt', b'JBIG2Globals', b'BG']


def read(f):
    b = open(f, 'rb').read()
    objs = {int(m[1]): m[3].strip() for m in OBJ.finditer(b)}
    t = re.findall(rb'trailer\s*(<<.*?>>)\s*startxref', b, re.S)
    root = re.findall(rb'/Root (\d+) \d+ R', b)
    enc = b'/Encrypt' in b
    return (objs, int(root[-1])) if root and int(root[-1]) in objs and not enc else None


def write(p, objs, root):
    b, at = [b'%PDF-1.7\n'], {}
    n = len(b[0])
    for i, o in objs.items():
        at[i] = n
        b.append(b'%d 0 obj\n%s\nendobj\n' % (i, o))
        n += len(b[-1])
    b.append(b'xref\n' + b''.join(b'%d 1\n%010d 00000 n \n' % x for x in at.items()))
    b.append(b'trailer<</Size %d/Root %d 0 R>>\nstartxref\n%d\n%%%%EOF\n' % (max(objs) + 1, root, n))
    open(p, 'wb').write(b''.join(b))


def head(o):
    """The dictionary of an object, and its data if it is a stream."""
    m = re.search(rb'>>\s*stream\r?\n', o)
    if not m:
        return o, None
    return o[:m.start() + 2], re.sub(rb'\r?\nendstream$', b'', o[m.end():])


def whole(d, s):
    return d if s is None else re.sub(rb'/Length \d+( \d+ R)?', b'', d)[:-2] + b'/Length %d>>\nstream\n%s\nendstream' % (len(s), s)


def one_of(rnd, d, pattern):
    m = list(re.finditer(pattern, d))
    return rnd.choice(m) if m else None


def put(d, m, v):
    return d[:m.start()] + v + d[m.end():]


def graft(rnd, objs, other):
    """Takes an object of another file, with all that it uses, and returns its new number."""
    src, base = other[0], max(objs) + 1
    first = rnd.choice(list(src))
    todo, seen = [first], {first}
    while todo and len(seen) < 300:
        d = head(src[todo.pop()])[0]
        for r in REF.findall(d):
            if int(r) in src and int(r) not in seen:
                seen.add(int(r))
                todo.append(int(r))
    for i in seen:
        d, s = head(src[i])
        objs[base + i] = whole(REF.sub(lambda m: b'%d 0 R' % (base + int(m[1])), d), s)
    return base + first


def mutate(rnd, objs, others):
    i = rnd.choice(list(objs))
    d, s = head(objs[i])
    what = rnd.randrange(12)
    ref = b'%d 0 R' % rnd.choice(list(objs))
    if what < 2 and (m := one_of(rnd, d, REF)):
        d = put(d, m, ref)
    elif what == 2 and (m := one_of(rnd, d, REF)):
        d = put(d, m, b'%d 0 R' % i)
    elif what == 3 and (m := one_of(rnd, d, rb'\[[^\[\]]*\]')):
        d = put(d, m, b'[' + m[0][1:-1] * rnd.choice([2, 40, 3000]) + b']' if len(m[0]) < 300 else b'[' * 200 + b']' * 200)
    elif what == 4 and (m := one_of(rnd, d, rb'(?<=[A-Za-z]) ?(-?[\d.]+|/[A-Za-z0-9]+|\[[^\[\]]*\]|\([^()]*\))(?=\s*[/>])')):
        d = put(d, m, b' ' + rnd.choice(VALUES + [ref]))
    elif what == 5 and s is not None:
        n = rnd.choice([1, 1, 2, 30])
        d = re.sub(rb'/Filter\s*(/\w+|\[[^\]]*\])', b'', d)[:-2] + b'/Filter[' + b''.join(b'/' + rnd.choice(FILTERS) for _ in range(n)) + b']>>'
    elif what == 6 and s:
        s = rnd.choice([s[:rnd.randrange(len(s))], s[rnd.randrange(len(s)):], s + s, s * 20 if len(s) < 50000 else s])
    elif what == 7 and s is not None:
        t = [x for x in objs.values() if head(x)[1] is not None]
        t = head(rnd.choice(t))[1]
        s = rnd.choice([t, s + t, t + s, s[:len(s) // 2] + t])
    elif what == 8 and (m := one_of(rnd, d, rb'/[A-Z][A-Za-z0-9]*(?=[\s/\[<(])')):
        d = put(d, m, b'/' + rnd.choice(KEYS))
    elif what > 8:
        new = b'%d 0 R' % graft(rnd, objs, rnd.choice(others))
        m = one_of(rnd, d, REF)
        if what == 9 and m:
            d = put(d, m, new)
        elif d.endswith(b'>>'):
            k = rnd.choice(KEYS)
            v = rnd.choice([new, new, b'[%s]' % new, b'[%s]' % b' '.join([new] * 500), b'<</X %s>>' % new])
            d = d[:-2] + b'/' + k + b' ' + v + b'>>'
    objs[i] = whole(d, s)


def draw(n):
    rnd = random.Random(seed * 1000003 + n)
    got = None
    while not got:
        got = read(rnd.choice(files))
    others = [x for x in (read(rnd.choice(files)) for _ in range(3)) if x and x[0]] or [got]
    objs, root = got
    for _ in range(rnd.choice([1, 2, 3, 5, 12])):
        mutate(rnd, objs, others)
    p = f'{out}/{seed}_{n}.pdf'
    write(p, objs, root)
    err, bad = os.open(p[:-4] + '.err', os.O_CREAT | os.O_RDWR | os.O_TRUNC), None
    a = time.time()
    pid = os.posix_spawn(exe, [exe, p, '200', p[:-4], '1', '2'], os.environ, file_actions=[(os.POSIX_SPAWN_DUP2, err, 1), (os.POSIX_SPAWN_DUP2, err, 2)])
    _, status, use = os.wait4(pid, 0)
    took, mem = time.time() - a, use.ru_maxrss * (1 if sys.platform == 'darwin' else 1024)
    said = os.pread(err, 1000, 0).decode(errors='replace')
    os.close(err)
    code = os.waitstatus_to_exitcode(status)
    if code not in (0, 1):
        bad = f'exit {code}: ' + ' '.join(x for x in said.splitlines() if not x.startswith('{'))[:200]
    elif took > 90:
        bad = f'{took:.0f} s'
    elif mem > 1 << 30:
        bad = f'{mem >> 20} MB'
    for x in glob.glob(p[:-4] + '_p*.ppm') + [p[:-4] + '.err'] + ([] if bad else [p]):
        os.remove(x)
    return n, bad, took, mem


os.makedirs(out, exist_ok=True)
with ThreadPoolExecutor(3) as pool:
    all_ = list(pool.map(draw, range(count)))
for n, bad, took, mem in all_:
    if bad:
        print(f'{out}/{seed}_{n}.pdf: {bad}')
print(f'{count} files, {sum(b is not None for _, b, _, _ in all_)} bad; the slowest {max(t for _, _, t, _ in all_):.1f} s, the largest {max(m for _, _, _, m in all_) >> 20} MB')
sys.exit(any(b for _, b, _, _ in all_))
