"""odd.py ENGINE [--against OTHER] [--keep] [NAME...]: draws the odd pages that found something in a review, and says which are worse.
Most have an answer that no engine draws: the area that the shapes cover, summed here from their numbers. For others it is the same page written in
another way. How far each page is from its answer is compared with test/odd.txt, or with OTHER. Each page is drawn with 1 thread and with 3.
NAME takes those whose name begins so, and --keep writes test/odd.txt again: only when a change is accepted.
The pages that are worse are left in ./odd.noindex. Needs numpy. To add a page: a line `case(name, function that makes it, ...)`, and what it found beside it."""
import argparse, math, multiprocessing, os, random, signal, struct, sys, time, zlib
import numpy as np
# a slow computer needs more than the engine gives by itself
os.environ.setdefault('SANGUINA_LIMIT', '80')

LATE, LARGE = 60, 800 << 20    # what a page may take, in seconds and bytes
OUT, KEPT = 'odd.noindex', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'odd.txt')
CASES = {}    # name: function that gives content, answer and the rest
BLACK, RED, GREEN = (0, 0, 0), (.8, .1, .2), (.1, .6, .3)


def case(name, make, *a, **k):
    assert name not in CASES, name
    CASES[name] = lambda: make(*a, **k)


# ---- answers

def cover(shapes, side, rows=32):
    """The part of each pixel under any of the shapes: exact across, and with some rows for each pixel. A shape is a list of arrays of
    polygons (how many, corners, 2) and whether its rule is even-odd."""
    e, eo = [], np.array([s[1] for s in shapes])
    for i, (polys, _) in enumerate(shapes):
        for p in polys:
            e.append(np.column_stack([p.reshape(-1, 2), np.roll(p, -1, 1).reshape(-1, 2), np.full(p.shape[0] * p.shape[1], i)]))
    x0, y0, x1, y1, own = np.concatenate(e).T
    down = y0 > y1
    x0, y0, x1, y1 = np.where(down, (x1, y1, x0, y0), (x0, y0, x1, y1))
    a, b = (np.clip(np.ceil(y * rows - .5), 0, side * rows).astype(int) for y in (y0, y1))
    n = b - a
    k = np.repeat(np.arange(len(n)), n)
    row = np.arange(len(k)) - np.repeat(np.cumsum(n) - n, n) + a[k]
    x = x0[k] + (x1 - x0)[k] * (((row + .5) / rows - y0[k]) / (y1 - y0)[k])
    own, w = own[k].astype(int), np.where(down, -1, 1)[k]
    # where each shape begins and ends in each row, and then where all of them do. What a shape winds in a row adds up to 0
    o = np.lexsort((x, row, own))
    x, row, w = x[o], row[o], np.cumsum(w[o])
    inside = np.where(eo[own[o]], w & 1, w != 0).astype(int)
    w = np.diff(inside, prepend=0)
    x, row, w = x[w != 0], row[w != 0], w[w != 0]
    o = np.lexsort((-w, x, row))
    x, row, inside = np.clip(x[o], 0, side), row[o], (np.cumsum(w[o]) > 0).astype(int)
    w = np.diff(inside, prepend=0)
    # each beginning adds all that is at its right, and each end takes it away
    at = np.minimum(x.astype(int), side - 1)
    row = row // rows * (side + 1) + at
    d = np.bincount(row, w * (at + 1 - x), side * (side + 1)) + np.bincount(row + 1, w * (x - at), side * (side + 1) + 1)[:-1]
    return (np.cumsum(d.reshape(side, side + 1), 1)[:, :-1] / rows)[::-1]


def sheet(rects, side, clip=None, n=20):
    """Rectangles (x, y, width, height, colour) one over another, on n x n points for each pixel."""
    a = np.full((side * n, side * n, 3), 255, np.uint8)
    f = lambda v: int(np.clip(math.ceil(v * n - .5), 0, side * n))
    for x, y, w, h, c in rects:
        x0, y0, x1, y1 = min(x, x + w), min(y, y + h), max(x, x + w), max(y, y + h)
        if clip:
            x0, y0, x1, y1 = max(x0, clip[0]), max(y0, clip[1]), min(x1, clip[2]), min(y1, clip[3])
        a[f(y0):f(y1), f(x0):f(x1)] = np.round(np.array(c) * 255)
    return a.reshape(side, n, side, n, 3).mean((1, 3))[::-1]


# ---- shapes. A path is a list of parts: (first point, pieces of 2 or 6 numbers, whether it is closed)

num = lambda v: ('%.9f' % v).rstrip('0').rstrip('.')


def ops(path):
    return ' '.join(' '.join([*map(num, p), 'm'] + [' '.join(map(num, q)) + (' l' if len(q) == 2 else ' c') for q in s]) + (' h' if c else '') for p, s, c in path)


def flat(path, scale=1):
    """[(points, whether each one is within a curve, closed)]"""
    out = []
    for p, pieces, closed in path:
        pts, soft = [np.array([p], float)], [False]
        for q in pieces:
            q = np.array(q, float).reshape(-1, 2)
            if len(q) == 3:
                a = pts[-1][-1]
                size = np.hypot(*np.diff(np.vstack([a, q]), axis=0).T).sum() * scale
                n = int(min(20000, max(8, 6 * math.sqrt(size))))
                t = (np.arange(1, n + 1) / n)[:, None]
                pts.append(a * (1 - t) ** 3 + 3 * q[0] * t * (1 - t) ** 2 + 3 * q[1] * t * t * (1 - t) + q[2] * t ** 3)
                soft += [True] * (n - 1) + [False]
            else:
                pts.append(q)
                soft.append(False)
        out.append((np.concatenate(pts), soft, closed))
    return out


def pen(path, width, cap=0, join=0, miter=10, scale=1):
    """A stroke as polygons that all turn the same way: one for each piece, one for each corner and one for each end."""
    h, out = width / 2, []

    def fan(c, a, b):
        t = np.linspace(a, b, max(2, int(abs(b - a) / .05) + 1))
        out.append(np.vstack([[c], c + h * np.column_stack([np.cos(t), np.sin(t)])])[None])
    for p, soft, closed in flat(path, scale):
        if closed and np.allclose(p[0], p[-1], atol=1e-12):
            p, soft = p[:-1], soft[:-1]
        q = np.vstack([p, p[:1]]) if closed else p
        u = np.diff(q, axis=0)
        u /= np.hypot(*u.T)[:, None]
        v = np.column_stack([-u[:, 1], u[:, 0]]) * h
        out.append(np.stack([q[:-1] + v, q[1:] + v, q[1:] - v, q[:-1] - v], 1))
        for i in range(0 if closed else 1, len(u)):
            turn, along = u[i - 1][0] * u[i][1] - u[i - 1][1] * u[i][0], u[i - 1] @ u[i]
            s = -1 if turn > 0 else 1
            a, b = v[i - 1] * s, v[i] * s
            if soft[i] or join == 1:
                w = math.atan2(a[1], a[0])
                fan(p[i], w, w + math.atan2(turn, along))
            elif join == 0 and along > -1 and 2 <= miter * miter * (1 + along):
                out.append(np.array([[p[i], p[i] + a, p[i] + (a + b) / (1 + along), p[i] + b]]))
            else:
                out.append(np.array([[p[i], p[i] + a, p[i] + b]]))
        for c, d in () if closed else ((p[0], -v[0]), (p[-1], v[-1])):
            if cap == 1:
                w = math.atan2(d[1], d[0])
                fan(c, w, w - math.pi)
            elif cap == 2:
                f = np.array([d[1], -d[0]])
                out.append(np.array([[c + d, c + d + f, c - d + f, c - d]]))
    return out


def move(polys, m):
    return [p @ np.array([m[:2], m[2:4]]) + np.array(m[4:]) for p in polys]


def one_way(polys):
    out = []
    for p in polys:
        q = p - p[:, :1]
        area = (q[:, :-1, 0] * q[:, 1:, 1] - q[:, :-1, 1] * q[:, 1:, 0]).sum(1)
        out.append(np.where((area < 0)[:, None, None], p[:, ::-1], p))
    return out


def drawn(things, side=200):
    """Black things: ('f' or 'f*' or 'W' or 'W*', path, matrix) or ('S', path, matrix, width, cap, join)."""
    text, shapes = [], []
    for how, path, m, *k in things:
        scale = max(math.hypot(*m[:2]), math.hypot(*m[2:4]))
        t = 'q %s cm %s ' % (' '.join(map(num, m)), ops(path))
        if how == 'S':
            text.append(t + '%s w %d J %d j S Q' % (num(k[0]), *k[1:]))
            shapes.append((one_way(move(pen(path, *k, scale=scale), m)), False))
        else:
            text.append(t + (how if how[0] == 'f' else how + ' n -1e4 -1e4 2e4 2e4 re f') + ' Q')
            shapes.append((move([p[None] for p, _, _ in flat(path, scale)], m), how[-1] == '*'))
    return dict(text='\n'.join(text), side=side, answer=lambda: 255 * (1 - cover(shapes, side)))


ONE = (1, 0, 0, 1, 0, 0)
lines = lambda pts, closed=True: (pts[0], pts[1:], closed)
box = lambda x, y, w, h, s=1: lines([(x, y), (x + w, y), (x + w, y + h), (x, y + h)][::s])


def circle(x, y, r, s=1):
    k = .5522847498 * r
    return (x + r, y), [(x + r, y + s * k, x + k, y + s * r, x, y + s * r), (x - k, y + s * r, x - r, y + s * k, x - r, y),
                        (x - r, y - s * k, x - k, y - s * r, x, y - s * r), (x + k, y - s * r, x + r, y - s * k, x + r, y)], True


def spread(rnd, step, side=200):
    """Places in a grid, each moved up to half a pixel."""
    return [((i + .5) * step + rnd.uniform(-.5, .5), (j + .5) * step + rnd.uniform(-.5, .5)) for j in range(int(side // step)) for i in range(int(side // step))]


# ---- PR 49: round shapes too small, and strokes that count the ink of a bend twice

def rounds(kind, size):
    rnd, out = random.Random(f'{kind}{size}'), []
    near = lambda d: rnd.uniform(-d, d)
    wide = lambda f: f((100.3, 99.8))
    each = lambda step, f: [f(c) for c in spread(rnd, step)]
    ring = lambda c, a, b: [circle(*c, a), circle(*c, b, -1)]
    any_ = lambda c, d: (c[0] + near(d), c[1] + near(d))

    def bend(c):    # a gentle curve that does not fold
        a, d, b = rnd.uniform(0, 6.28), 9, rnd.uniform(-7, 7)
        q = lambda s, t: (c[0] + math.cos(a) * s - math.sin(a) * t, c[1] + math.sin(a) * s + math.cos(a) * t)
        return [(q(-d, 0), [q(-d / 3, b) + q(d / 3, b * rnd.choice([1, -1])) + q(d, 0)], False)]

    def corners(c, n, r):
        a = rnd.uniform(0, 6)
        return [lines([(c[0] + r * math.cos(a + i * math.tau / n), c[1] + r * math.sin(a + i * math.tau / n)) for i in range(n)])]
    if kind == 'disc':
        out = [('f', [circle(100.3, -size + 100.2, size)], ONE)] if size > 100 else each(max(4, 2.6 * size), lambda c: ('f', [circle(*c, size)], ONE))
    elif kind == 'oval':
        out = each(20, lambda c: ('f', [circle(0, 0, 1)], (rnd.uniform(2, 8) * size, near(5), near(5), rnd.uniform(.3, 6), *c)))
    elif kind == 'ring':
        out = each(28, lambda c: ('S', [circle(*c, rnd.uniform(max(1, size), 10))], ONE, size, 0, 0))
    elif kind == 'hoop':
        out = each(25, lambda c: ('f', ring(c, r := rnd.uniform(3, 11), r * rnd.uniform(.5, .97)), ONE))
    elif kind == 'widering':
        out = [wide(lambda c: ('S', [circle(*c, size)], ONE, 40, 0, 0))]
    elif kind == 'bend':
        out = each(25, lambda c: ('S', bend(c), ONE, size, 0, 0))
    elif kind == 'flatpen':
        out = each(40, lambda c: ('S', [circle(0, 0, 3.5)], (4, 0, 0, .3, *c), size, 0, 0))
    elif kind == 'blob':
        out = each(40, lambda c: (size, [(any_(c, 17), [any_(c, 17) + any_(c, 17) + any_(c, 17) for _ in range(3)], True)], ONE))
    elif kind == 'corners':
        out = each(40, lambda c: ('S', corners(c, rnd.randint(3, 7), 12), ONE, 3, 0, size))
    elif kind == 'many':    # short pieces, each with its corner
        out = each(50, lambda c: ('S', corners(c, 80, 13), ONE, size, 0, 1))
    elif kind == 'ends':
        out = each(25, lambda c: ('S', [lines([any_(c, 8), any_(c, 8)], False)], ONE, rnd.uniform(.3, 6), size, 0))
    return drawn(out)


for r in .6, 2, 4, 8, 5000:
    case(f'disc {r}', rounds, 'disc', r)
for s in 1, -1:
    case(f'oval {s}', rounds, 'oval', s)
for w in .1, .3, 1, 2, 5:
    case(f'ring {w}', rounds, 'ring', w)
    case(f'bend {w}', rounds, 'bend', w)
for kind, sizes in dict(hoop=[1], widering=[12, 45], flatpen=[.3, 1.3], blob=['f', 'f*', 'W', 'W*'], corners=[0, 1, 2], many=[2, 7], ends=[0, 1, 2]).items():
    for z in sizes:
        case(f'{kind} {z}', rounds, kind, z)


# ---- PR 46: parts of one path that touch and turn against each other

def parts(name, how):
    big, rnd = box(10.3, 120.4, 170, 70), random.Random(name)
    any_ = lambda q: box(*[round(rnd.uniform(5, 150) / q) * q + .3 for _ in '12'], *[max(q, round(rnd.uniform(1, 45) / q) * q) for _ in '12'], rnd.choice([1, -1]))
    path = {
        # a thin hole in a part that goes far out of the page was filled
        'hole far': lambda: [box(-49900, -10, 1e5, 110), box(50.3, 20.3, 8, 50, -1), box(-49900, 110, 1e5, 2000, -1)],
        'hole farther': lambda: [box(-4e5, -5e6, 1e6, 5.0001e6), box(50.3, 20.3, 40, 50, -1), box(-4e6, 110, 8e6, 6e6, -1)],
        'slot': lambda: [box(-900, -10, 2000, 110), box(50.3, -100, .19, 300, -1), box(-900, 110, 2000, 2000, -1)],
        # one of two that touch was turned and the other not: a seam between them
        'seam': lambda: [big, box(20.3, 20.3, 40.4, 60.3, -1), box(30.3, 30.3, 10, 10), box(60.7, 20.3, 30.4, 60.3, -1)],
        'seams': lambda: [big] + [q for i in range(14) for q in [box(10.3 + i * 11.37, 20.3, 11.37, 60.3, -1)] + [box(13.3 + i * 11.37, 30.3, 3, 10)] * (i % 2)],
        'seam flat': lambda: [big, box(20.3, 20.5, 60.4, 30, -1), box(30.3, 30.3, 10, 10), box(20.3, 50.5, 60.4, 30, -1)],
        # what the change was for, and what it had to leave alone
        'board': lambda: [box(10.3 + i * 7.31, 10.2 + j * 7.31, 7.31, 7.31, 1 - (i + j) % 2 * 2) for i in range(11) for j in range(11)],
        'strips': lambda: [box(10.3 + i * .37, 20.3, .37, 60.3, 1 - i % 2 * 2) for i in range(127)],
        'edge': lambda: [box(20.3, 20.3, 100, 60), box(20.3, 30.3, 30.4, 20.2, -1)],
        'loose': lambda: [any_([5.37, 11.13, 17.7][int(name[-1]) % 3]) for _ in range([5, 9, 20][int(name[-1]) // 3])],
    }[name.rstrip(' 0123456789')]()
    return drawn([(how, path, ONE)])


for n in ['hole far', 'hole farther', 'slot', 'seam', 'seams', 'seam flat', 'board', 'strips', 'edge'] + [f'loose {i}' for i in range(9)]:
    case(f'parts {n}', parts, n, 'f')
for n in 'hole far', 'seams':
    case(f'parts {n} clip', parts, n, 'W')


# ---- PR 57: the same in long paths, slanted, in clips, and in contents cut in pieces

TURNED = (.96, .28, -.28, .96, 28, 2)


def grown(q, d):
    """A convex part with its sides moved out by `d`, or in if it is negative."""
    q = np.array(q, float)
    a = np.roll(q, -1, 0) - q
    way = 1 if (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() > 0 else -1
    k = q + np.column_stack([a[:, 1], -a[:, 0]]) / np.hypot(*a.T)[:, None] * way * d
    return [tuple(k[i - 1] + a[i - 1] * np.linalg.solve(np.column_stack([a[i - 1], -a[i]]), k[i] - k[i - 1])[0]) for i in range(len(q))]


def mesh(kind, step, rnd):
    """Parts that cover a square and only share sides."""
    n, j = int(min(170, step * 60) / step), step * .22
    at = {(x, y): (15 + x * step + rnd.uniform(-j, j), 15 + y * step + rnd.uniform(-j, j)) for x in range(n + 1) for y in range(n + 1)}
    out = []
    for x in range(n):
        for y in range(n):
            a, b, c, d = at[x, y], at[x + 1, y], at[x + 1, y + 1], at[x, y + 1]
            if kind == 'triangles':
                out += [[a, b, c], [a, c, d]] if rnd.random() < .5 else [[a, b, d], [b, c, d]]
            elif kind == 'bricks':
                u, v = 15 + x * step + y % 2 * step / 2, 15 + y * step
                out.append([(u, v), (u + step, v), (u + step, v + step), (u, v + step)])
            else:
                out.append([a, b, c, d])
    return out


def touching(kind, how='f', m=TURNED, step=11.3, d=0, keep=1):
    rnd = random.Random(f'{kind} {step}')
    turn = lambda q: lines(q[::rnd.choice([1, -1])])
    q = [p for p in mesh(kind, step, rnd) if rnd.random() < keep]
    path = [turn(grown(p, d) if d else p) for p in q]
    if kind == 'holes':    # half of them are
        path += [turn(grown(p, -step * .2)) for p in q if rnd.random() < .3]
    if kind == 'over':
        path += [turn([(60.3, 70.2), (120.7, 61), (99, 131.1)]), box(20.3, 20.3, 9, 30, -1)]
    if kind == 'lines':    # parts that cover nothing
        path += [lines([p[0], p[1]]) for p in q[::2]] + [lines([p[1], p[2], p[1]]) for p in q[::3]]
    return drawn([(how, path, m)])


def many(n, far=0, side=200, before=0, after=0):
    """A board of n x n, and `far` squares more where they are not seen. With `before` and `after`, among so many bytes that draw nothing: pieces are
    of 1,000,000 bytes, and contents of 4,000,000 are cut. Here it falls inside the board."""
    k = side * .9 / n
    page = drawn([('f', [box(10.3 + i * k, 10.2 + j * k, k, k, 1 - (i + j) % 2 * 2) for i in range(n) for j in range(n)] + [box(-500 - i * 3, -50, 2, 2) for i in range(far)], ONE)], side)
    return {**page, 'raw': zlib.compress(('q Q ' * (before // 4) + page['text'] + ' q Q' * (after // 4)).encode())} if before else page


def fan(n, r):
    p = lambda i: (100 + r * math.cos(math.tau * i / n), 100 + r * math.sin(math.tau * i / n))
    return drawn([('f', [lines([(100, 100), p(i), p(i + 1)][::1 - i % 2 * 2]) for i in range(n)], ONE)])


def huge(v):
    b = [box(10.3 + i * 20, 10.3 + j * 20, 20, 20, 1 - (i + j) % 2 * 2) for i in range(5) for j in range(5)]
    return drawn([('f', b + [box(-v, -v, v * .5, v * .5, 1), box(-v, 150.3, 2 * v, 20, -1)], ONE)])


for k in 'triangles', 'quads', 'bricks':
    for how in 'f', 'f*', 'W', 'W*':
        case(f'touch {k} {how}', touching, k, how)
    case(f'touch {k} gaps', touching, k, keep=.6)
    case(f'touch {k} flat', touching, k, m=(1, 0, 0, .06, 0, 90))
    case(f'touch {k} tiny', touching, k, step=.6, keep=.8)
for k in 'holes', 'over', 'lines':
    for how in 'f', 'W*':
        case(f'touch {k} {how}', touching, k, how)
for d in .001, -.001, .02, -.1:    # neighbours that overlap by 0.002 of a pixel left it all as it was
    for k in 'triangles', 'bricks':
        case(f'touch {k} moved {d}', touching, k, d=d)
for n in 8, 150, 250:
    case(f'touch fan {n}', fan, n, 80)
for v in 1e4, 1e9:
    case(f'touch huge {v:g}', huge, v)
case('touch many 80', many, 80, 65536 - 6400)
case('touch many 256', many, 256)
# the path was judged whole with one thread, and not at all with more
for n, side, before in (80, 200, 1800000), (120, 400, 1600000), (160, 400, 1500000), (257, 400, 1500000):
    case(f'touch cut {n}', many, n, 0, side, before, 3000000)


# ---- PR 46: patterns with cells near a pixel, skewed, far thinner than a pixel, or very long

def cells(w, h, rects, m, side=40, n=16):
    text = ' '.join('%g %g %g rg %.9g %.9g %.9g %.9g re f' % (*c, *r) for *r, c in rects)

    def answer():
        g = np.random.default_rng(1)
        y, x = np.mgrid[0:side * n, 0:side * n]
        x, y = (x + g.random(x.shape)) / n - m[4], (y + g.random(y.shape)) / n - m[5]
        d = m[0] * m[3] - m[1] * m[2]
        u, v = (m[3] * x - m[2] * y) / d % w, (m[0] * y - m[1] * x) / d % h
        a = np.full(x.shape + (3,), 255, np.float32)
        for rx, ry, rw, rh, c in rects:
            a[(u >= rx) & (u < rx + rw) & (v >= ry) & (v < ry + rh)] = np.array(c) * 255
        return a.reshape(side, n, side, n, 3).mean((1, 3))[::-1]
    cell = '/Type/Pattern/PatternType 1/PaintType 1/TilingType 1/BBox[0 0 %.9g %.9g]/XStep %.9g/YStep %.9g/Matrix[%s]/Resources<<>>' % (w, h, w, h, ' '.join(map(num, m)))
    return dict(text='/Pattern cs /P scn 0 0 %d %d re f' % (side, side), res='/Pattern<</P 5 0 R>>', more=[(cell, text)], side=side, answer=answer)


def turned(a, sx=1, sy=1, skew=0):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return c * sx, s * sx, c * sx * skew - s * sy, s * sx * skew + c * sy, .3, .7


WAYS = dict(plain=turned(0), turn=turned(30), half=turned(45), up=turned(90), skew=turned(0, skew=.7), flat=turned(0, 1, .4), narrow=turned(0, .2), mirror=turned(0, -1))
for p in 1.05, 1.1, 1.14, 2.1, 7.4, 11.3, 25.3:
    for way in ('plain', 'half', 'skew', 'flat', 'narrow'):
        case(f'cell hatch {p} {way}', cells, p, p, [(0, 0, p * .3, p, BLACK)], WAYS[way])
    case(f'cell board {p}', cells, p, p, [(0, 0, p / 2, p / 2, BLACK), (p / 2, p / 2, p / 2, p / 2, RED)], WAYS['half'])
# plain cells painted one by one let the page be seen at their joints: both ways, with halves that meet, and with a gap that has to stay
for p in 20.7, 60.45, 151.3:
    for way in 'plain', 'up', 'mirror':
        case(f'cell joint {p} {way}', cells, p, p, [(0, 0, p * .3, p, BLACK), (p * .3, p * .2, p * .7, p * .5, RED)], WAYS[way], side=170, n=8)
    case(f'cell gap {p}', cells, p, p, [(0, p * .1, p * .97, p * .3, BLACK)], WAYS['plain'], side=170, n=8)


def behind(mode):
    """Cells that blend with what is behind them, over a coloured page, with a joint inside a pixel: the same as each cell put by hand."""
    text = '/B gs .8 .5 .6 rg 0 0 25.3 14 re f .5 .7 .8 rg 5 5 12 20.3 re f'
    state = f'/ExtGState<</B<</BM/{mode}>>>>'
    back = '.9 .8 .3 rg 0 0 170 170 re f .2 .6 .9 rg 0 0 80 170 re f '
    by_hand = ' '.join(f'q 1 0 0 1 {i * 25.3 + .3:.1f} {j * 25.3 + .7:.1f} cm 0 0 25.3 25.3 re W n {text} Q' for j in range(-1, 7) for i in range(-1, 7))
    cell = f'/Type/Pattern/PatternType 1/PaintType 1/TilingType 1/BBox[0 0 25.3 25.3]/XStep 25.3/YStep 25.3/Matrix[1 0 0 1 .3 .7]/Resources<<{state}>>'
    return dict(text=back + '/Pattern cs /P scn 0 0 170 170 re f', res='/Pattern<</P 5 0 R>>' + state, more=[(cell, text)], side=170, twin=dict(text=back + by_hand))


# the picture of such a cell knew nothing of the page
for mode in 'Multiply', 'Luminosity':
    case(f'cell behind {mode}', behind, mode)
# the mean of many thin ones, down and across
for w, h in (.02, 30.3), (.12, 25.3), (41.7, .08):
    case(f'cell thin {w}x{h}', cells, w, h, [(0, 0, w * .4, h * .6, BLACK), (w * .5, h * .5, w * .5, h * .5, RED)], WAYS['plain'])
for p in 1.6, 4.7:
    case(f'cell full {p}', cells, p, p, [(0, 0, p / 2, p, BLACK), (p / 2, 0, p / 2, p, BLACK)], WAYS['turn'])
for w, h in (.05, 1.7), (.05, 5.3), (.05, 11.9), (.05, 40.7), (.1, 5.3), (.13, 8.2):
    for way in 'plain', 'turn', 'up', 'skew':
        case(f'cell thin {w}x{h} {way}', cells, w, h, [(0, 0, w, h * .31, BLACK), (0, h * .5, w / 2, h * .2, RED)], WAYS[way])
for w, h in (2, 7000), (2, 19900), (5, 7900):
    for way in 'turn', 'half', 'skew':
        case(f'cell long {w}x{h} {way}', cells, w, h, [(0, 0, w * .3, h, BLACK)], WAYS[way], side=100)


# ---- PR 39 and 46: rectangles on a crowded page, which has a finer grid

CROWD = ' '.join('%d %d m %d %d l %d %d l f' % (x, y, x + 2, y, x, y + 6) for x in range(0, 200, 2) for y in range(0, 196, 4)) + ' 1 g 0 0 200 200 re f '


def crowd(name, size, clip=None):
    rnd, t = random.Random(5), size
    heat = lambda i, j: (round(.5 + .5 * math.sin(i * .07), 3), round(.5 + .5 * math.cos(j * .05), 3), .3)
    n = int(min(120, 190 / t))
    frame = lambda x, y, w, h: [(x, y, w, t, BLACK), (x, y + h - t, w, t, BLACK), (x, y, t, h, BLACK), (x + w - t, y, t, h, BLACK)]
    rects = {
        'tiles': lambda: [(3.3 + i * t, 4.4 + j * t, t, t, BLACK) for j in range(n) for i in range(n)],
        'heat': lambda: [(3.3 + i * t, 4.4 + j * t, t, t, heat(i, j)) for j in range(n) for i in range(n)],
        'strips': lambda: [(3.3 + i * t, 4.4, t, 180, heat(i * t * 3, 60)) for i in range(int(min(190 / t, 900)))],
        'rows': lambda: [(4.4, 3.3 + i * t, 180, t, BLACK) for i in range(int(min(190 / t, 900)))],
        'bars': lambda: [(5 + i * 1.37, 10, t, 20 + 100 * rnd.random(), (.1, .3, .7)) for i in range(130)],
        'table': lambda: [(5.2, 5 + i * 7.13, 180, t, BLACK) for i in range(26)] + [(5.2 + i * 11.27, 5, t, 178.25, BLACK) for i in range(17)],
        # a rule that touches a fill at one side
        'edge': lambda: [q for i in range(26) for q in ((5.2, 5 + i * 7.13 + t, 180, 3, (.8, .9, 1)), (5.2, 5 + i * 7.13, 180, t, BLACK))],
        'frame': lambda: [q for j in range(12) for i in range(12) for q in frame(6 + i * 15.437, 6 + j * 15.393, 10.2, 9.4)],
        'specks': lambda: [(rnd.uniform(5, 185), rnd.uniform(5, 185), t, t, BLACK) for _ in range(20000)],
    }[name]()
    text = CROWD + ('%g %g %g %g re W n ' % (clip[0], clip[1], clip[2] - clip[0], clip[3] - clip[1]) if clip else '')
    return dict(text=text + ' '.join('%g %g %g rg %.6f %.6f %.6f %.6f re f' % (*c, *r) for *r, c in rects), answer=lambda: sheet(rects, 200, clip))


for name, sizes in dict(tiles=[.45, 1.3, 2.3], heat=[1.7], strips=[.1, .2, .5], rows=[.2], bars=[.9, 1.37], table=[.2], edge=[.1, .3, .5], frame=[.2, .5], specks=[.3]).items():
    for z in sizes:
        case(f'crowd {name} {z}', crowd, name, z)
case('crowd tiles clip', crowd, 'tiles', 1.3, (20.3, 30.7, 150.6, 160.2))


def grains(w, h, many, tones=1, row=1):
    """Marks far smaller than a pixel anywhere in 24 x 24 pixels, all in 64ths, where the answer is exact. Drawn on the points of a finer grid they
    lost up to 31 levels of their ink, and in a content cut in pieces it went by the threads. In rows of `row`, those that lay on others were added up, up to all black."""
    rnd, colours = random.Random(f'{w}{h}{many}'), [(0, 0, 0), (0, 0, 1), (1, 1, 0)][:tones]
    places = [(256 + rnd.randrange(1536 - w * row), 256 + rnd.randrange(1536 - h), rnd.choice(colours)) for _ in range(many)]
    rects = [((x + i * w) / 64, y / 64, w / 64, h / 64, c) for x, y, c in places for i in range(row)]
    return dict(text='\n'.join('%g %g %g rg %.6f %.6f %.6f %.6f re f' % (*c, *r) for *r, c in rects), side=32, answer=lambda: sheet(rects, 32, n=64), near=8)


def laid_dust(size, turned):
    """Two coats of squares side by side, in order: the second hides the first, and both what is below. A third of it was seen."""
    at = [4 + i * size / 64 for i in range(16 * 64 // size)]
    rects = [(0, 0, 32, 32, (1, 0, 0))] + [((x, y) if turned else (y, x)) + (size / 64, size / 64, c) for c in ((0, 0, 1), (0, 1, 0)) for x in at for y in at]
    return dict(text='\n'.join('%g %g %g rg %.6f %.6f %.6f %.6f re f' % (*c, *r) for *r, c in rects), side=32, answer=lambda: sheet(rects, 32, n=64), near=8)


for w, h, many in (2, 2, 200000), (4, 4, 100000), (1, 30, 60000), (3, 3, 300000):
    case(f'grains {w}x{h} {many}', grains, w, h, many)
case('grains colours', grains, 3, 3, 250000, 3)
for many, row in (20000, 6), (6000, 20):
    case(f'grains rows {row}', grains, 4, 4, many, 1, row)
for size, turned in (2, 0), (4, 1), (7, 0):
    case(f'grains laid {size}', laid_dust, size, turned)


def nested(t):
    """Thin rules under many clips one inside another disappeared, or were too dark."""
    rects = [(6, (2 + i * 2.03) * 2, 188, t, BLACK) for i in range(47)]
    clips = ' '.join('%g 0 m 200 0 l 200 200 l %g 200 l h W n 1 g 0 0 200 200 re f' % (i * .008, i * .008 + 1) for i in range(200))
    return dict(text='1 g 0 0 200 200 re f ' + clips + ' 0 g ' + ' '.join('%g %g %g %g re f' % r[:4] for r in rects), answer=lambda: sheet(rects, 200))


case('nested .05', nested, .05)
case('nested .2', nested, .2)


# ---- PR 39: copies of a heavy group. The answer is the page with each copy a form of its own, that is never kept as a picture

GROUP = '/Type/XObject/Subtype/Form/BBox[0 0 100 100]/Group<</S/Transparency/I true>>/Resources<</ExtGState<</H<</ca .5>>/N<</ca 1>>>>>>'
HEAVY = ' '.join(['0 0 1 .001 re'] * 17000) + ' f '
SPECKS = ' f '.join('%g %g .4 .4 re' % (x * .5, y * .5) for x in range(200) for y in range(200)) + ' f '


def copies(body, places, knock=False):
    def page(own):
        name = lambda i: '/F%d' % (i if own else 0)
        n = len(places) if own else 1
        text = ' '.join('q %s cm %s Do Q' % (p, name(i) if not knock else '/K%d' % (i if own else 0)) for i, p in enumerate(places))
        res = lambda first: '/XObject<<' + ' '.join('/F%d %d 0 R' % (i, 5 + i) for i in range(n)) + (' '.join(' /K%d %d 0 R' % (i, 5 + n + i) for i in range(n)) if first and knock else '') + '>>'
        more = [(GROUP, body)] * n
        if knock:
            k = '/Type/XObject/Subtype/Form/BBox[0 0 100 100]/Group<</S/Transparency/K true>>/Resources<<' + res(False) + '>>'
            more += [(k, name(i) + ' Do 1 0 0 rg 0 0 .5 .5 re f') for i in range(n)]
        return dict(text=text, res=res(True), more=more)
    return dict(page(False), twin=page(True))


def clipped(many, lead):
    """A shape under three clips, many times in one place and each time in another colour. Only the last one is seen."""
    clips = '3 -2 m 204 3 l 197 204 l -3 197 l h W n 2 -3 m 205 2 l 198 205 l -2 198 l h W n 1 -4 m 206 1 l 199 206 l -1 199 l h W n'
    shape = '40.3 25.6 m 178.7 61.4 l 141.2 173.9 l 27.8 129.1 l h f'
    under = ' '.join('q %s %g %g %g rg %s Q' % (clips, i * .37 % 1, i * .61 % 1, i * .83 % 1, shape) for i in range(many))
    text = lambda t: dict(text=('/H gs .9 .8 .1 rg 60 5 90 190 re f /N gs ' if lead else '') + t + ' q %s 0 0 .4 rg %s Q' % (clips, shape), res='/ExtGState<</H<</ca .5>>/N<</ca 1>>>>')
    return dict(text(under), twin=text(''))


# what was painted before the clips sent all of it to 64 points, and one colour for each pixel after them let the copies through (0.3.2 before it was out)
case('copies clipped', clipped, 150, True)

SMALL = ['.01 0 0 .01 %g 98' % (i * 2) for i in range(4)]
case('copies specks', copies, '/H gs 0 1 0 rg 0 0 100 100 re f /N gs 1 0 0 rg ' + SPECKS + '0 0 1 rg 10 10 30 30 re f', [p.replace('98', '196') for p in SMALL] + ['.4 0 0 .4 %g 2' % (2 + i * 84) for i in range(2)])
case('copies knockout', copies, '0 g ' + HEAVY + ' '.join('%g 0 m %g 100 l S' % (x, x + 7) for x in range(0, 100, 4)), [p.replace('98', '196') for p in SMALL] + ['.9 0 0 .9 %g %g' % (2 + x * 95, 2 + y * 95) for x in (0, 1) for y in (0, 1)], True)


def greys(mode, back):
    """A grey blended with a grey gives a grey (PDF 2.0, 11.3.5.3): that behind, or with Luminosity the one in front. White came out for black."""
    all_ = [i / 40 for i in range(1, 40)]
    place = [(i % 8 * 24 + 2, i // 8 * 24 + 2) for i in range(39)]
    text = f'{back} g 0 0 200 200 re f ' + ' '.join(f'q .001 0 0 .001 199 199 cm /F{i} Do Q ' * 3 + f'q /M gs .2 0 0 .2 {x} {y} cm /F{i} Do Q' for i, (x, y) in enumerate(place))
    res = f'/ExtGState<</M<</BM/{mode}>>>>/XObject<<' + ' '.join('/F%d %d 0 R' % (i, 5 + i) for i in range(39)) + '>>'
    rects = [(0, 0, 200, 200, (back,) * 3)] + [(x, y, 20, 20, (g if mode == 'Luminosity' else back,) * 3) for g, (x, y) in zip(all_, place)]
    return dict(text=text, res=res, more=[(GROUP, HEAVY + f'{g} g 0 0 100 100 re f') for g in all_], answer=lambda: sheet(rects, 200, n=1))


for mode in 'Color', 'Luminosity':
    case(f'greys {mode}', greys, mode, 0)


# ---- PR 47: -0 was not 0 in the quick way of reading numbers, and it depended on the threads

SIGNS = '/ColorSpace<</E[/Separation/A/DeviceGray 5 0 R]/DefaultGray[/Separation/G/DeviceGray 6 0 R]/DefaultRGB[/DeviceN[/r/g/b]/DeviceRGB 7 0 R]>>'
CALC = [('/FunctionType 4/Domain[%s]/Range[%s]' % ('0 1 ' * n, '0 1 ' * n), s) for n, s in ((1, '{-1 exp}'), (1, '{dup atan 360 div}'), (3, '{' + '-1 exp 3 1 roll ' * 3 + '}'))]


def signs(op, zeros, space='', many=2, side=60, blank=''):
    """A 0 and then others written -0. With many and blanks between them the content is cut in pieces."""
    def page(zero):
        return space + ' '.join('%s %s %d %d %d %d re f' % (' '.join([z] * zeros), op, 5 + i % 60 * (side + 1), 5 + i // 60 * (side + 1), side, side) + blank for i, z in enumerate(['0'] + [zero] * many))
    return dict(text=page('-0'), res=SIGNS, more=CALC, twin=dict(text=page('0')))


case('signs scn', signs, 'scn', 1, '/E cs ')
case('signs g', signs, 'g', 1)
case('signs rg', signs, 'rg', 3)
case('signs threads', signs, 'g', 1, many=3599, side=2, blank=' ' * 1600)


# ---- PR 45: long streams read by many threads

def stored(d, last=0):
    return bytes([last]) + struct.pack('<HH', len(d), len(d) ^ 65535) + d


BLUE, OVER = b'0 0 1 rg 20 20 160 160 re f\n', b'1 0 0 rg 60 60 80 80 re f\n'
blue = lambda: sheet([(20, 20, 160, 160, (0, 0, 1))], 200, n=1)


def after(n, before):
    """The stream has its last block, and more blocks after it: what they paint is not of the page."""
    z = b''.join(stored((BLUE if i == 0 else b'').ljust(n), int(i == before)) for i in range(before + 1))
    z += stored(OVER.ljust(n)) * max(3, 300000 // n - before) + stored(b' ', 1)
    return dict(raw=b'\x78\x9c' + z, answer=blue)


def too_far(size, empty):
    """A copy of 3 bytes from 24577 before, with fewer than those read: a damaged stream, and the page must say that it is not whole."""
    bits = '010' + format(1, '07b') + format(29, '05b') + '0' * 13 + '0' * 7 + '000'    # a block with the fixed codes, and the head of an empty one
    bits = bits.ljust((len(bits) + 7) // 8 * 8, '0')
    z = stored(b'') * empty + stored(BLUE) + bytes(int(bits[i:i + 8][::-1], 2) for i in range(0, len(bits), 8)) + stored(b'')[1:]
    z += stored(OVER.ljust(40000)) + stored(b' ' * 40000) * ((size - len(z)) // 40000) + stored(b' ', 1)
    return dict(raw=b'\x78\x9c' + z, damaged=True)


def cut(pad, less):
    """A stream that ends too soon, beside its last letter, which paints. The answer is what zlib gets of it."""
    rnd = random.Random(5)
    d = ('1 0 0 rg 20 20 160 160 re ' + ''.join(rnd.choice('  \n\t') for _ in range(60000)) + ' ' * pad + 'f\n').encode()
    c = zlib.compressobj(9, 8, -15, 9, zlib.Z_HUFFMAN_ONLY)
    z = b'\x78\x9c' + c.compress(d) + c.flush()
    z = z[:len(z) - less]
    red = [(20, 20, 160, 160, (1, 0, 0))] if b'f' in zlib.decompressobj().decompress(z) else []
    return dict(raw=z, answer=lambda: sheet(red, 200, n=1), damaged=None)


def picture(side, seed):
    """A long picture packed in blocks of every kind. The answer is what was packed."""
    rnd, g = random.Random(seed), np.random.default_rng(seed)
    d, z = b'', b'\x78\x9c'
    while len(d) < side * side:
        n = rnd.choice([10, 3000, 60000, 200000])
        p = [lambda: g.integers(0, 256, n, np.uint8).tobytes(), lambda: bytes([rnd.randrange(256)]) * n, lambda: (g.integers(0, rnd.choice([2, 5, 40]), n, np.uint8) * 6).tobytes(),
             lambda: (g.integers(0, 256, k := rnd.choice([3, 700, 32768]), np.uint8).tobytes() * (n // k + 1))[:n]][rnd.randrange(4)]()[:side * side - len(d)]
        c = zlib.compressobj(rnd.choice([0, 1, 6, 9]), 8, -15, rnd.randint(1, 9), rnd.choice([0, 0, 0, 1, 2, 3, 4]))
        d, z = d + p, z + c.compress(p) + c.flush(zlib.Z_SYNC_FLUSH)
    z += stored(b'', 1) + struct.pack('>I', zlib.adler32(d))
    image = '/Type/XObject/Subtype/Image/Width %d/Height %d/BitsPerComponent 8/ColorSpace/DeviceGray/Filter/FlateDecode' % (side, side)
    return dict(text='%d 0 0 %d 0 0 cm /I Do' % (side, side), res='/XObject<</I 5 0 R>>', more=[(image, z)], side=side, answer=lambda: np.frombuffer(d, np.uint8).reshape(side, side))


def strips(high, kind, side=60, n=32):
    """A picture cut in strips, each with its own ends and greys. The stencils let the paper through in half of their samples."""
    rnd, y, text, rows = random.Random(1), 5.3, [], []
    wide = side - 8.0 if kind == 'crowd' else 21.0
    while y < side - 6:
        x, w, g = 3.4 + rnd.random(), wide + rnd.random() * 2, [rnd.randrange(120) for _ in range(4)]
        head = 'q %.9g %.9g %.9g %.9g re W n ' % (x, y, w, high) if kind == 'clip' else 'q '
        what = '/IM true/W 4/H 1/F/AHx ID 50>' if kind == 'stencil' else '/W 4/H 1/BPC 8/CS/G/F/AHx ID %s>' % bytes(g).hex()
        text.append((head + '0 g %.9g 0 0 %.9g %.9g %.9g cm BI%s EI Q ' % (w, high, x, y, what)) * (2 if kind == 'twice' else 1))
        rows.append((x, y, w, [0, None, 0, None] if kind == 'stencil' else g))
        y += high

    def answer():
        r = np.random.default_rng(1)
        a = np.full((side * n, side * n), 255, np.float32)
        v = (np.arange(side * n)[:, None] + r.random(a.shape)) / n
        u = (np.arange(side * n) + r.random(a.shape)) / n
        i = np.floor((v - rows[0][1]) / high).astype(int)
        ok = (i >= 0) & (i < len(rows))
        i = i.clip(0, len(rows) - 1)
        part = (u - np.array([q[0] for q in rows])[i]) / np.array([q[2] for q in rows])[i]
        ok &= (part >= 0) & (part < 1)
        grey = np.array([[255 if c is None else c for c in q[3]] for q in rows], np.float32)[i, (part * 4).clip(0, 3).astype(int)]
        a[ok] = grey[ok]
        return a.reshape(side, n, side, n).mean((1, 3))[::-1]
    return dict(text='\n'.join(text), side=side, answer=answer)


# strips of a scan or of a logo, from much thinner than a pixel: the paper was seen between them
for h in .05, .12, .77, 1.3, 7.7:
    for kind in 'plain', 'clip', 'stencil', 'twice', 'crowd':
        case(f'strips {h} {kind}', strips, h, kind)


for n, k in (40000, 1), (40000, 4), (60000, 2), (60000, 5):
    case(f'stream after {n} {k}', after, n, k)
case('stream too far', too_far, 300000, 17000)
case('stream too far long', too_far, 3000000, 60000)
for i in range(16):
    case(f'stream cut {i}', cut, i % 8, 1 + i // 8)    # the fault shows in one of each eight
for i in range(4):
    case(f'stream picture {i}', picture, 1000, i)
for i in range(2):
    case(f'stream picture long {i}', picture, 2600, i)


# ---- PR 39 and 42: pages without an answer, that stopped the engine or changed from one drawing to the next

# ---- PR 59: copies of a group, blended by all that is in each pixel

def laid(marks, soft, mode):
    """A group that comes from a picture, all of it alike to the eye, and a flat one over it, twice, in a blend mode: one colour in all the page."""
    many = '0 0 64 .001 re ' * 17000
    stripes = '1 g 0 0 64 64 re f 0 g ' + ' '.join(f'{x / 4} 0 {marks / 4} 64 re' for x in range(256)) + ' f'
    form = lambda s: ('/Type/XObject/Subtype/Form/BBox[0 0 64 64]/Group<</S/Transparency/I true>>', f'0 g {many} f {s}')
    c = np.array([.8, .3, .6])
    text = 'q .1 0 0 .1 0 0 cm' + ' /F Do /E Do' * 8 + ' Q 1 g 0 0 60 60 re f q 1 0 0 1 -2 -2 cm /F Do /B gs /E Do /E Do Q'
    blend = {'Difference': lambda b, s: abs(b - s), 'Multiply': lambda b, s: b * s}[mode]
    tone = 0
    for part, v in (marks, 0.), (1 - marks, 1.):
        for _ in '12':
            v = v * (1 - soft) + soft * blend(v, c)
        tone = tone + part * v
    mask = '/SMask<</S/Luminosity/G 7 0 R>>' if soft < 1 else ''
    return dict(text=text, res=f'/XObject<</F 5 0 R/E 6 0 R>>/ExtGState<</B<</BM/{mode}{mask}>>>>', side=60, answer=lambda: np.zeros((60, 60, 3)) + tone * 255,
                more=[form(stripes), form('.8 .3 .6 rg 0 0 64 64 re f'), ('/Type/XObject/Subtype/Form/BBox[-9 -9 99 99]/Group<</S/Transparency/CS/DeviceGray>>', f'{soft} g -9 -9 108 108 re f')])


# a soft mask was taken as a part of the pixel, and a mean near white was cut at white
case('copy masked', laid, 0, .4, 'Difference')
case('copy stripes', laid, .1, 1, 'Multiply')


# ---- PR 61: patches of a mesh, cut in fewer cells across their short way

def patches(wide, tall, bend, tones):
    """A page full of thin patches of straight sides, but for the short ones, which bend. Colours by corner, or one for each row of patches."""
    rnd = random.Random(3)
    xs, ys = ([-8.3 + d * i for i in range(math.ceil(216 / d) + 1)] for d in (wide, tall))
    sway = [[(rnd.uniform(-bend, bend), rnd.uniform(-bend, bend)) for _ in xs] for _ in ys]
    ink = np.array([[[rnd.random() for _ in 'rgb'] for _ in xs] for _ in ys]) if tones else np.repeat(np.array([[[rnd.random() for _ in 'rgb']] for _ in ys]), len(xs), 1)
    d = b''
    third = lambda a, b, k: a + (b - a) * k / 3
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            (x0, x1), (y0, y1) = xs[i:i + 2], ys[j:j + 2]
            low, high = ([(third(x0, x1, k), y + sway[n][i][k - 1]) for k in (1, 2)] for y, n in ((y0, j), (y1, j + 1)))
            at = [(x0, third(y0, y1, k)) for k in range(4)] + high + [(x1, third(y1, y0, k)) for k in range(4)] + low[::-1]
            c = [ink[j, i], ink[j + 1, i], ink[j + 1, i + 1], ink[j, i + 1]] if tones else [ink[j, 0]] * 4
            d += b'\0' + struct.pack('>24H', *(round((v + 100) / 400 * 65535) for q in at for v in q)) + struct.pack('>12H', *(round(v * 65535) for q in c for v in q))

    def answer():
        """The colour in the centre of each pixel. The short sides go from left to right evenly, so they are a height for each x."""
        x, y = np.meshgrid(np.arange(200) + .5, 199.5 - np.arange(200))
        i = ((x - xs[0]) // wide).astype(int)
        t = ((x - xs[0]) / wide - i)
        s = np.array(sway)
        if not tones:
            row = sum((y >= ys[n] + 3 * t * (1 - t) * ((1 - t) * s[n][i, 0] + t * s[n][i, 1])).astype(int) for n in range(len(ys))) - 1
            return ink[row, 0] * 255
        j = ((y - ys[0]) // tall).astype(int)
        t, u = t[..., None], ((y - ys[0]) / tall - j)[..., None]
        return 255 * ((ink[j, i] * (1 - t) + ink[j, i + 1] * t) * (1 - u) + (ink[j + 1, i] * (1 - t) + ink[j + 1, i + 1] * t) * u)
    kind = '/ShadingType 6/ColorSpace/DeviceRGB/BitsPerCoordinate 16/BitsPerComponent 16/BitsPerFlag 8/Decode[-100 300 -100 300 0 1 0 1 0 1]'
    return dict(text='/S sh', res='/Shading<</S 5 0 R>>', more=[(kind, d)], answer=answer)


# with cells by the length alone, a bent short side was one straight line, and four colours were joined by two triangles
case('patches bent', patches, 4.7, 53.9, 4, False)
case('patches colours', patches, 4.3, 19.7, 0, True)


def packets(tiles, come, n):
    """A JPEG 2000 picture of 1024 x 1024, grey all over, in `tiles` x `tiles` of them, with 80 packets in all, and only the first `n` of each tile that comes."""
    t = 1024 // tiles
    z = b'\xff\x4f\xff\x51' + struct.pack('>HH8I', 41, 0, 1024, 1024, 0, 0, t, t, 0, 0) + bytes([0, 1, 7, 1, 1])
    z += bytes([0xff, 0x52, 0, 14, 1, 0, 0, 1, 0, 1, 4, 4, 0, 1, 0x77, 0x77, 0xff, 0x5c, 0, 7, 0x40, 64, 64, 64, 64])
    for i in range(come):
        z += b'\xff\x90' + struct.pack('>HHIBB', 10, i, 14 + n, 0, 1) + b'\xff\x93' + bytes(n)
    image = '/Type/XObject/Subtype/Image/Width 1024/Height 1024/ColorSpace/DeviceGray/Filter/JPXDecode'
    return dict(text='1024 0 0 1024 0 0 cm /I Do', res='/XObject<</I 5 0 R>>', more=[(image, z + b'\xff\xd9')], side=1024, damaged=come < tiles ** 2 or n < 80 // tiles ** 2,
                answer=lambda: np.full((1024, 1024), 128.))


case('jpx whole', packets, 1, 1, 80)
case('jpx tiles', packets, 2, 4, 20)
case('jpx cut', packets, 1, 1, 79)
case('jpx tile lost', packets, 2, 3, 20)


STATES = '''/Font<</T<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>>>/ExtGState<</H<</ca .5>>/N<</ca 1/BM/Normal>>/M<</ca .5/BM/Multiply>>/L<</BM/Luminosity/ca .9>>
/D<</BM/ColorDodge/ca .3>>/Z<</ca 0/CA 0>>/S<</SMask<</S/Alpha/G 7 0 R>>>>/U<</SMask/None>>>>/Pattern<</P<</PatternType 2/Shading<</ShadingType 2/ColorSpace/DeviceRGB
/Coords[0 0 199 199]/Extend[true true]/Function<</FunctionType 2/Domain[0 1]/C0[1 0 0]/C1[0 0 1]/N 1>>>>>>>>'''


def extreme(seed):
    """Shapes with no width, no height, infinite or without a number, under clips that leave nothing or a sliver, with every kind of paint."""
    size = [0, 1e-7, 1e-4, .01, .05, .125, .25, 1, 20, 200, -.05, -3, 1e8, 3e38, -3e38]
    paint = '/H gs,/H gs,/M gs,/M gs,/L gs,/D gs,/N gs,/Z gs,0 g,.2 .5 .1 rg,/Pattern cs /P scn,Q q,Q q'.split(',')
    forms = '/K Do,/I Do,/S gs,/U gs,q .5 0 0 .7 3 3 cm /I Do Q,q .01 0 0 .7 3 3 cm /K Do Q,q 0 0 0 0 5 5 cm /I Do Q,q 1 0 0 0 5 5 cm /K Do Q'.split(',')
    moves = '0 0 0 0 5 5,1 0 0 0 0 50,0 1 0 0 50 0,1e30 0 0 1e30 0 0,1 0 0 1 3e38 0,1 1 1 1 0 0,1e-20 0 0 1 50 0,0 1 -1 0 200 0,.7 .7 -.7 .7 50 -20,1 0 0 1e-6 0 40,1e30 0 0 1e-30 0 0'.split(',')
    clips = '0 0 0 0 re,50 0 0 200 re,300 300 5 5 re,40.1 0 .05 200 re,0 40.01 200 .02 re,50 0 .0000001 200 re,20 20 m 20 20 l 20 20 l h,0 0 m 200 200 l h,0 0 m 200 0 l 50 200 l h,3e38 0 m 0 3e38 l -3e38 0 l h,'.split(',')

    def body(rnd, n, inner):
        at = lambda: rnd.choice([rnd.random() * 200] * 4 + [rnd.randrange(0, 1600) / 8] * 3 + [-1e7, 1e9, 2147483647, -2147483648, 3e38, -3e38])
        o = ['1 g', '/H gs 0 0 200 200 re f ' * rnd.choice([0, 6, 8]) + 'q']
        for _ in range(n):
            x, d = rnd.random(), rnd.choice(size)
            if x < .12:
                o.append(rnd.choice(paint if inner else paint + forms))
            elif x < .17:
                o.append('Q q %s cm' % rnd.choice(moves))
            elif x < .26:
                o.append('Q q ' * (x < .24) + rnd.choice(clips) + ' W n')
            elif x < .33:
                a, b, w, h = rnd.random() * 180, rnd.random() * 180, rnd.choice([.02, .1, .25]), rnd.choice([0, .02, 6, 60])
                o += ['%.5f %.5f %g %g re f' % ((a + i * w, b, w, h) if x < .3 else (b, a + i * w, h, w)) for i in range(50)]
            elif x < .36:
                o.append('%g %g m %g %g l %g %g l h f' % tuple(at() for _ in range(6)))
            elif x < .38:
                o.append('%g w %g %g m %g %g l S' % (d, at(), at(), at(), at()))
            elif x < .40:
                o.append('BT /T %g Tf %g %g Td (il.) Tj ET' % (rnd.choice([0, .01, 9, 1e9]), at(), at()))
            else:
                o.append('%.7g %.7g %.7g %.7g re %s' % (at(), at(), d, rnd.choice(size), rnd.choice('f f f f B S'.split())))
        return ' '.join(o) + ' Q'
    form = '/Type/XObject/Subtype/Form/BBox[0 0 200 200]/Resources<<' + STATES + '>>/Group<</S/Transparency%s>>'
    rnd = random.Random(seed)
    more = [(form % '/K true', body(rnd, 40, True)), (form % '/I true', CROWD * (seed % 2) + body(rnd, 40, True)), (form % '', '40 0 100 200 re f')]
    return dict(text=CROWD + 'q ' + body(rnd, 400, False) + ' Q', res=STATES + '/XObject<</K 5 0 R/I 6 0 R>>', more=more, damaged=None)


for i in range(12):
    case(f'extreme {i}', extreme, i)


def again(seed):
    """A content of 6 MB, cut in pieces, with specks under clips that change. It is drawn more times, with 3 threads."""
    rnd, o, n, deep = random.Random(seed), [], 0, 0
    clip = lambda: '%.1f %.1f m %.1f %.1f l %.1f %.1f l h W n' % tuple(rnd.uniform(a, b) for a, b in ((-40, 60), (-40, 60), (140, 260), (-20, 80), (40, 160), (140, 260)))
    blocks = []
    for _ in range(12):
        x, y, w = rnd.randrange(10, 130), rnd.randrange(10, 130), rnd.choice([.1, .2, .4, .8])
        blocks.append('\n'.join('%.2f %.2f %g %g re f' % (x + rnd.random() * 60, y + rnd.random() * 60, w, w) for _ in range(rnd.choice([300, 1100, 3000, 8000]))))
    while n < 6e6:
        t = rnd.choice(blocks)
        if rnd.random() < .4:
            out = deep and (deep > 45 or rnd.random() < .3)
            t, deep = ('Q\n' if out else 'q ' + ' '.join(clip() for _ in range(rnd.choice([1, 3, 8]))) + '\n') + t, deep + (-1 if out else 1)
        o.append(t)
        n += len(t)
    return dict(text='\n'.join(o) + ' Q' * deep, times=5)


for i in range(2):
    case(f'again {i}', again, i)


# ---- drawing and comparing

def write(path, page):
    """One page: 4 is its content, and the streams of `more` are 5 and those that follow."""
    raw, side = page.get('raw'), page.get('side', 200)
    objs = [b'<</Type/Catalog/Pages 2 0 R>>', b'<</Type/Pages/Kids[3 0 R]/Count 1>>',
            ('<</Type/Page/Parent 2 0 R/MediaBox[0 0 %d %d]/Contents 4 0 R/Resources<<%s>>>>' % (side, side, page.get('res', ''))).encode()]
    for d, s in [('/Filter/FlateDecode' if raw else '', raw or page['text'])] + page.get('more', []):
        s = s if isinstance(s, bytes) else s.encode()
        objs.append(b'<<%s/Length %d>>stream\n%s\nendstream' % (d.encode(), len(s), s))
    b, at = b'%PDF-1.7\n', []
    for i, o in enumerate(objs):
        at.append(len(b))
        b += b'%d 0 obj\n%s\nendobj\n' % (i + 1, o)
    b += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1) + b''.join(b'%010d 00000 n \n' % a for a in at) + b'trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, len(b))
    open(path, 'wb').write(b)


def draw(engine, pdf, side, threads):
    """(picture or None, what went wrong or '', whether it says that it is not whole)"""
    pre = pdf[:-4]
    log = os.open(pre + '.log', os.O_CREAT | os.O_RDWR | os.O_TRUNC)
    pid = os.posix_spawn(engine, [engine, pdf, str(side), pre, '1'], {**os.environ, 'BLOOD_THREADS': str(threads)}, file_actions=[(os.POSIX_SPAWN_DUP2, log, 1), (os.POSIX_SPAWN_DUP2, log, 2)])
    begun, wrong, wait = time.time(), '', .001
    while not (got := os.wait4(pid, os.WNOHANG))[0]:
        try:
            held = int(open(f'/proc/{pid}/statm').read().split()[1]) * os.sysconf('SC_PAGE_SIZE')
        except (OSError, IndexError):
            held = 0    # not on Linux: only looked at when it ends
        if time.time() - begun > LATE or held > LARGE:
            os.kill(pid, signal.SIGKILL)
            got = os.wait4(pid, 0)
            wrong = f'over {LARGE >> 20} MB' if held > LARGE else f'over {LATE} s'
            break
        time.sleep(wait)
        wait = min(.05, wait * 1.5)
    said = os.pread(log, 4000, 0).decode(errors='replace')
    os.close(log)
    os.remove(pre + '.log')
    code, held = os.waitstatus_to_exitcode(got[1]), got[2].ru_maxrss * (1 if sys.platform == 'darwin' else 1024)
    if not wrong and code not in (0, 1):
        wrong = f'stops ({code}): ' + ' '.join(x for x in said.splitlines() if not x.startswith('{'))[:100]
    elif not wrong and held > LARGE:
        wrong = f'{held >> 20} MB'
    try:
        b = open(pre + '_p1.ppm', 'rb').read()
        os.remove(pre + '_p1.ppm')
        w, h = map(int, b.split(b'\n', 2)[1].split())
        return np.frombuffer(b[-w * h * 3:], np.uint8).reshape(h, w, 3), wrong, 'parcial' in said
    except OSError:
        return None, wrong or 'draws nothing', False


def path(name):
    return f'{OUT}/{name.replace(" ", "-")}.pdf'


def look(job):
    """[(how far on average, how far at worst, what is wrong)] for each engine"""
    name, engines = job
    page, out = CASES[name](), []
    side, damaged, pdf = page.get('side', 200), page.get('damaged', False), path(name)
    answer = page['answer']() if 'answer' in page else None
    write(pdf, page)
    for e in engines:
        im, wrong, partial = draw(e, pdf, side, 1)
        bad = [wrong] if wrong else []
        if damaged is not None and partial != damaged:
            bad.append('partial' if partial else 'does not say that it is partial')
        many = [draw(e, pdf, side, 3) for _ in range(page.get('times', 1))]
        bad += [w + ' with 3 threads' for w in {w for _, w, _ in many} - {wrong}]
        same = lambda a, b: a[0] is not None and b[0] is not None and np.array_equal(a[0], b[0]) and a[2] == b[2]
        if not all(same(m, many[0]) for m in many):
            bad.append('changes from one drawing to the next')
        elif 'near' in page and im is not None and many[0][0] is not None:    # added up in pieces, they are not wholly alike
            apart = int(np.abs(im.astype(int) - many[0][0]).max())
            if apart > page['near']:
                bad.append(f'{apart} levels apart with 1 thread and with 3')
        elif 'times' not in page and not bad and not same((im, wrong, partial), many[0]):
            bad.append('changes with the threads')
        if 'twin' in page:
            twin = pdf[:-4] + '-twin.pdf'
            write(twin, {**page, **page['twin']})
            answer, wrong, partial = draw(e, twin, side, 1)
            os.remove(twin)
            if wrong or partial:     # without it nothing would be compared
                bad.append('written the other way: ' + (wrong or 'partial'))
        far = np.zeros(1)
        if answer is not None and im is not None:
            far = np.abs((im if answer.ndim == 3 else im[..., 0]).astype(np.float32) - answer)
        out.append((round(float(far.mean()), 3), round(float(far.max())), '; '.join(bad)))
    return name, out


def worse(new, old):
    """More than a tenth farther on average, or a pixel that was near and is not."""
    return new[0] > old[0] * 1.1 + .03 or new[1] > old[1] * 1.25 + 12


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('engine')
    p.add_argument('--against')
    p.add_argument('--keep', action='store_true')
    p.add_argument('names', nargs='*')
    a = p.parse_args()
    begun = time.time()
    os.makedirs(OUT, exist_ok=True)
    kept = {}
    if os.path.exists(KEPT):
        for l in open(KEPT):
            name, mean, most = l.rstrip('\n').split('\t')
            kept[name] = float(mean), int(most), ''
    names = [n for n in CASES if not a.names or n.startswith(tuple(a.names))]
    if not names:
        sys.exit('no page has a name that begins so')
    engines = [os.path.abspath(e) for e in (a.engine, a.against) if e]
    with multiprocessing.Pool(min(3, os.cpu_count())) as pool:
        got = dict(pool.imap_unordered(look, [(n, engines) for n in names]))
    bad, nearer = {}, 0
    for n in names:
        new, old = got[n][0], got[n][1] if a.against else kept.get(n)
        if old is None:
            print(f'{n}: {new[0]} levels off, {new[1]} at worst; not in {os.path.basename(KEPT)}')
            old = new
        if new[2] or worse(new, old):
            says = [f'{old[0]} -> {new[0]} levels off, {old[1]} -> {new[1]} at worst'] * worse(new, old) + [new[2]] * bool(new[2]) + [f'the other: {old[2]}'] * bool(old[2])
            kind = ' '.join(w for w in n.split() if w.isalpha() and w not in WAYS)
            bad.setdefault(kind, []).append((bool(new[2]), new[0] - old[0], f'{n}: ' + '; '.join(says)))
        else:
            os.remove(path(n))
        nearer += not new[2] and worse(old, new)
    for kind, all_ in bad.items():
        all_.sort(reverse=True)
        print('\n'.join(x[2] for x in all_[:3]) + (f'\n  and {len(all_) - 3} more of "{kind}"' if len(all_) > 3 else ''))
    print(f'{len(names)} pages, {sum(map(len, bad.values()))} wrong or worse, {nearer} nearer than before; {time.time() - begun:.0f} s')
    if a.keep:
        # one that stops or is partial has no distance to keep
        kept.update({n: got[n][0] for n in names if not got[n][0][2]})
        with open(KEPT, 'w') as f:
            f.writelines(f'{n}\t{kept[n][0]}\t{kept[n][1]}\n' for n in CASES if n in kept)
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
