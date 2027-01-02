"""damage.py ENGINE [FOLDER...]: damages on purpose the headers of pictures, profiles and fonts, 40 in each PDF, and draws them.
Says what stops the engine, passes its memory or does not end, and leaves it in ./damage.noindex, one picture in each file. It ends with 1 if there is any.

  --kind A,B     only these: jpx, jpeg, jbig2, ccitt, icc, truetype, cff, type1
  --count N      how many of each kind. 2,000 if not said, which is about a minute
  --seed N       the same seed, folders and version of Pillow damage the same bytes
  --memory MB    the most that one engine may take, which the system enforces on Linux. 1,500 if not said
  --workers N    engines at once, with two threads each. 3 if not said

It writes JPEG 2000, JBIG2, CCITT and ICC itself, and more JPEG 2000 and all its JPEG with Pillow if it is there. The rest, and above all the fonts, come from the
PDFs of the folders: that of compare.py serves. A kind without originals is said and left out."""
import argparse, collections, concurrent.futures, glob, hashlib, io, multiprocessing, os, random, re, shutil, signal, struct, subprocess, sys, tempfile, threading, time, zlib

ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine')
SIDE, TOGETHER, LIMIT, OUT = 64, 40, 8, 'damage.noindex'
EDGES = [0, 1, 2, 3, 4, 5, 7, 8, 15, 16, 17, 31, 32, 33, 37, 38, 39, 63, 64, 65, 127, 128, 129, 254, 255]
WIDE = [0, 1, 2, 255, 65535, 65536, 0x7fffffff, 0x80000000, 0xfffffffe, 0xffffffff]
SPACES = ['', '/DeviceGray', '/DeviceRGB', '[/Indexed/DeviceRGB 3<000000ff000000ff000000ff>]']
# An original is (its bytes, where its headers are, the pages it may be drawn in). A page is a function of the bytes and of the first number of its
# objects, and gives the resources, the content and the objects.


def stream(head, b):
    return b'<<%s/Length %d>>stream\n%s\nendstream' % (head.encode(), len(b), b)


def image(coded, space='', more='', w=SIDE, h=SIDE, bits=8, extra=b'', under=''):
    """A page with a picture, or with a blue one of 4 x 4 that has it as `under`: its soft mask or its mask."""
    def page(b, n):
        inks = space.count('/N')
        objs = {n: stream(f'/Type/XObject/Subtype/Image/Width {w}/Height {h}/BitsPerComponent {bits}/Filter/{coded}{"/ColorSpace" + space.replace("@", f"{n + 1} 0 R") if space else ""}{more.replace("@", f"{n + 2} 0 R")}', b),
                n + 1: stream(f'/FunctionType 4/Domain[{"0 1 " * inks}]/Range[0 1 0 1 0 1]', b'{' + b'pop ' * (inks - 1) + b'dup dup}'), n + 2: stream('', extra)}
        if under:
            objs[n + 3] = stream(f'/Type/XObject/Subtype/Image/Width 4/Height 4/BitsPerComponent 8/ColorSpace/DeviceRGB/{under} {n} 0 R', b'\0\0\xff' * 16)
        return f'/XObject<</I {n + 3 if under else n} 0 R>>', '100 0 0 100 0 0 cm /I Do', objs
    return page


def drawing(k, w=SIDE, h=SIDE):
    """Rows of 0 and 1: a disc, bars, letters of a kind, or grains."""
    rnd = random.Random(k)
    signs = [[rnd.randrange(1, 255) for _ in range(8)] for _ in range(5)]
    return [[int([(x - w / 2) ** 2 + (y - h / 2) ** 2 < w * h / 9, (x + y) % 23 < 9 or y % 16 == 3, signs[(x // 9 + y // 11) % 5][y % 11 & 7] >> x % 9 & 1 if y % 11 < 8 and x % 9 < 8 else 0,
                  rnd.random() < .3][k % 4]) for x in range(w)] for y in range(h)]


def tones(n, side=40):
    return bytes((x * (5 + k) + y * (9 - k)) % 256 for y in range(side) for x in range(side) for k in range(n))


def pillow(kind, n, **how):
    """A picture of n channels by Pillow, or nothing without it."""
    try:
        from PIL import Image
    except ImportError:
        return []
    b = io.BytesIO()
    Image.frombytes({1: 'L', 2: 'LA', 3: 'RGB', 4: 'RGBA' if kind == 'JPEG2000' else 'CMYK'}[n], (40, 40), tones(n)).save(b, kind, **how)
    return [b.getvalue()]


# CCITT

class Bits:
    def __init__(self):
        self.s = ''

    def put(self, v, n):
        self.s += format(v, f'0{n}b') if n else ''

    def align(self):
        self.s += '0' * (-len(self.s) % 8)

    def bytes(self):
        self.align()
        return bytes(int(self.s[i:i + 8], 2) for i in range(0, len(self.s), 8))


def table(file, name):
    with open(os.path.join(ENGINE, file), encoding='utf-8') as f:
        return re.search(rf'^const {name}: .*? = ["\[](.*?)["\]]$', f.read(), re.M)[1]


def changes(row):
    """Where the colour changes, from white."""
    return [x for x in range(len(row)) if row[x] != (row[x - 1] if x else 0)]


def fax_row(out, row, above, words):
    """A row in one dimension, or in two if there is one `above`."""
    w, now = len(row), changes(row)

    def run(n, black):
        while n >= 64:
            k = min(n // 64, 40)
            out.s += words[2][k - 28] if k > 27 else words[black][63 + k]
            n -= k * 64
        out.s += words[black][n]
    if above is None:
        at = 0
        for i, x in enumerate(now + [w]):
            run(x - at, i % 2)
            at = x
        return
    a, black, old = -1, 0, changes(above)
    while a < w:
        ahead = [x for x in now if x > a] + [w, w]
        b = [x for i, x in enumerate(old) if x > a and i % 2 == black]
        b1 = b[0] if b else w
        b2 = next((x for x in old if x > b1), w)
        a1, a2 = ahead[0], ahead[1]
        if b2 < a1:
            out.s += '0001'
            a = b2
        elif abs(a1 - b1) < 4:
            out.s += {0: '1', 1: '011', 2: '000011', 3: '0000011', -1: '010', -2: '000010', -3: '0000010'}[a1 - b1]
            a, black = a1, 1 - black
        else:
            out.s += '001'
            run(a1 - max(a, 0), black)
            run(a2 - a1, 1 - black)
            a = a2


def fax(rows, k=-1, marks=False, align=False, end=True):
    words = [table('ccitt.blood', n).split() for n in ('WHITE', 'BLACK', 'LONG')]
    out, above = Bits(), [0] * len(rows[0])
    for i, row in enumerate(rows):
        flat = k == 0 or k > 0 and i % k == 0
        if k >= 0 and marks:
            out.s += '0' * (-(len(out.s) + 12) % 8 if align else 0) + '000000000001'
        if k > 0:
            out.s += ('' if marks else '000000000001') + '01'[flat]
        elif align and not marks:
            out.align()
        fax_row(out, row, None if flat else above, words)
        above = row
    if end:
        out.s += '000000000001' * 2 if k < 0 else ('000000000001' + '1' * (k > 0)) * 6
    return out.bytes()


def ccitt():
    for n in range(8):
        w, h = [(64, 64), (100, 40), (2600, 30), (17, 90)][n // 2]
        rows = drawing(n, w, h)
        for k, marks, align, end in [(-1, 0, 0, 1), (-1, 0, 1, 0), (0, 0, 0, 0), (0, 1, 0, 1), (0, 1, 1, 1), (0, 0, 1, 0), (4, 1, 0, 1), (2, 0, 0, 1)]:
            b = fax(rows, k, marks, align, end)
            right = f'/K {k}/Columns {w}{"/EncodedByteAlign true" * align}{"/EndOfLine true" * marks}{"/EndOfBlock false" * (not end)}'
            pages = [image('CCITTFaxDecode', '/DeviceGray', f'/DecodeParms<<{right}{more}>>', w, h, 1) for more in ('', f'/Rows {h}', '/BlackIs1 true', '/DamagedRowsBeforeError 3')]
            wrong = [image('CCITTFaxDecode', '', f'/ImageMask true/DecodeParms<</K {k}/Columns {c}/Rows {r}>>', w, h2, 1) for c, r, h2 in [
                (0, 0, h), (-3, h, h), (1, h, h), (w + 1, 1, 1), (100000, h, 300), (1 << 31, h, h), (w, 99999999999, 5), (10 ** 19, -1, h)]]
            yield b, [(0, len(b))], pages * 4 + wrong


# JBIG2

class Mq:
    """The arithmetic coder of the standard (T.88, annex E), with the table of the engine."""
    def __init__(self):
        self.states, self.seen = [int(x, 16) for x in table('mq.blood', 'MQ').split(',')], collections.defaultdict(int)
        self.a, self.c, self.left, self.out = 0x8000, 0, 12, bytearray(1)

    def byte(self):
        if self.out[-1] != 255 and self.c >> 27:
            self.out[-1] += 1
            self.c &= 0x7ffffff
        n = 20 if self.out[-1] == 255 else 19
        self.out.append(self.c >> n & 255)
        self.c &= (1 << n) - 1
        self.left = 27 - n

    def bit(self, where, v):
        s = self.seen[where]
        e = self.states[s]
        q = e >> 16
        self.a -= q
        if v == s & 1:
            if self.a & 0x8000:
                self.c += q
                return
            if self.a < q:
                self.a = q
            else:
                self.c += q
            self.seen[where] = e >> 8 & 255
        else:
            if self.a < q:
                self.c += q
            else:
                self.a = q
            self.seen[where] = e & 255
        while not self.a & 0x8000:
            self.a <<= 1
            self.c <<= 1
            self.left -= 1
            if not self.left:
                self.byte()

    def num(self, kind, v):
        """An integer, or None for out of band."""
        bits, n = [int(v is None or v < 0)], abs(v or 0)
        for i, (size, low) in enumerate([(2, 0), (4, 4), (6, 20), (8, 84), (12, 340), (32, 4436)]):
            if n < low + (1 << size):
                bits += [1] * i + [0] * (i < 5) + [int(x) for x in format(n - low, f'0{size}b')]
                break
        prev = 1
        for b in bits:
            self.bit((kind, prev), b)
            prev = prev * 2 + b if prev < 256 else (prev * 2 + b) & 511 | 256

    def name(self, v, bits):
        prev = 1
        for i in range(bits):
            b = v >> bits - 1 - i & 1
            self.bit(('id', prev), b)
            prev = prev * 2 + b

    def bytes(self):
        top = self.c + self.a
        self.c |= 0xffff
        if self.c >= top:
            self.c -= 0x8000
        for _ in range(2):
            self.c <<= self.left
            self.byte()
        return bytes(self.out[1:]) + b'\xff\xac'


def px(rows, x, y):
    return rows[y][x] if 0 <= y < len(rows) and 0 <= x < len(rows[0]) else 0


USUAL = [[(3, -1), (-3, -1), (2, -2), (-2, -2)], [(3, -1)], [(2, -1)], [(2, -1)]]


def generic(m, rows, t, at=None, typical=False):
    """A generic region: what is looked at two rows above, one above and in the row, and where the pixels that may move go."""
    two, one, own, slots = [((-2, 3), (-3, 4), 4, (4, 10, 11, 15)), ((-1, 3), (-2, 4), 3, (3,)), ((-1, 2), (-2, 3), 2, (2,)), ((0, 0), (-3, 3), 4, (4,))][t]
    was = 0
    for y, row in enumerate(rows):
        if typical:
            same = int(row == (rows[y - 1] if y else [0] * len(row)))
            m.bit(('g', [0x9b25, 0x795, 0xe5, 0x195][t]), same ^ was)
            was = same
            if same:
                continue
        for x, v in enumerate(row):
            c = 0
            for p in [(i, -2) for i in range(*two)] + [(i, -1) for i in range(*one)] + [(i, 0) for i in range(-own, 0)]:
                c = c * 2 + px(rows, x + p[0], y + p[1])
            for (i, j), s in zip(at or [], slots):
                c = c & ~(1 << s) | px(rows, x + i, y + j) << s
            m.bit(('g', c), v)


def refined(m, rows, old, t, dx=0, dy=0):
    """A region that says what changes of `old`."""
    here = [(-1, 0), (1, -1), (0, -1), (-1, -1)]
    there = [(1, 1), (0, 1), (-1, 1), (1, 0), (0, 0), (-1, 0), (1, -1), (0, -1), (-1, -1)] if t == 0 else [(1, 1), (0, 1), (1, 0), (0, 0), (-1, 0), (0, -1)]
    for y, row in enumerate(rows):
        for x, v in enumerate(row):
            looked = [px(rows, x + i, y + j) for i, j in here] + [px(old, x - dx + i, y - dy + j) for i, j in there]
            m.bit(('r', sum(b << i for i, b in enumerate(looked))), v)


def lines_of(n):
    """A standard Huffman table: the length, the bits and the lowest value of each line, and its kind."""
    return [(int(a), int(b), int(c.strip('<x')), c[-1] if c[-1] in '<x' else '') for a, b, c in (x.split() for x in table('jbig2.blood', 'HUFFS').split(';')[n - 1].split(','))]


class Huff(Bits):
    def num(self, lines, v):
        code = 0
        for n in range(1, 40):
            code *= 2
            for length, bits, low, kind in lines:
                if length == n:
                    if (v is None) == (kind == 'x') and (v is None or (low - v if kind == '<' else v - low) in range(1 << bits)):
                        self.put(code, n)
                        return self.put(0 if v is None else abs(v - low), bits)
                    code += 1
        raise ValueError(v)


def segment(n, kind, data, refs=(), size=None):
    return struct.pack('>IBB', n, kind, len(refs) << 5) + bytes(refs) + b'\1' + struct.pack('>I', len(data) if size is None else size) + data


def region(w=SIDE, h=SIDE, x=0, y=0, op=0):
    return struct.pack('>IIiiB', w, h, x, y, op)


def moved(at):
    return b''.join(struct.pack('bb', *p) for p in at)


SIGNS = [[[int((x * y + x + k) % 3 == 0 or x == k) for x in range(6 + k)] for y in range(8)] for k in range(4)]
LAID = [(4, [(3, 0), (2, 1), (2, 2), (3, 3)]), (12, [(1, 3), (4, 1), (1, 0)]), (16, [(6, 2), (2, 2)])]        # lines of text: how far below the last, and how far along and which each sign is


def symbols(coded, t=0, joined=False, packed=False):
    """A dictionary of the four signs: each by itself, or the last two made of the first ones."""
    if coded == 'huffman':
        h = Huff()
        h.num(lines_of(4), 8)
        for d in (6, 1, 1, 1, None):
            h.num(lines_of(2), d)
        rows = [sum((s[y] for s in SIGNS), []) for y in range(8)]
        if packed:
            b = fax(rows)
        else:
            b = Bits()
            for row in rows:
                b.s += ''.join(map(str, row))
                b.align()
            b = b.bytes()
        h.num(lines_of(1), len(b) if packed else 0)
        h.align()
        h.s += ''.join(format(c, '08b') for c in b)
        for v in (0, 4):
            h.num(lines_of(1), v)
        return struct.pack('>HII', 1, 4, 4) + h.bytes()
    m = Mq()
    if joined:
        # the first two by themselves are in another dictionary: one sign from the first, and one of two together
        m.num('dh', 8)
        m.num('dw', 8)
        m.num('ai', 1)
        m.name(1, 2)
        m.num('rdx', 1)
        m.num('rdy', 0)
        refined(m, SIGNS[2], SIGNS[1], t, 1, 0)
        m.num('dw', 6)
        m.num('ai', 2)
        letters(m, [(0, [(0, 0), (1, 1)])], 2, rough=True)
    else:
        m.num('dh', 8)
        for i, s in enumerate(SIGNS):
            m.num('dw', 1 if i else 6)
            generic(m, s, t)
    m.num('dw', None)
    m.num('ex', 0)
    m.num('ex', 4)
    new = 2 if joined else 4
    return struct.pack('>H', 2 | t << 12 if joined else t << 10) + moved(USUAL[0 if joined else t]) + (moved([(-1, -1)] * 2) if joined and not t else b'') + struct.pack('>II', 4, new) + m.bytes()


def letters(m, laid, bits, log=0, rough=False, rt=0):
    """Lines of text in the arithmetic coder. `rough`: each sign says whether it is drawn better, and every other one is."""
    m.num('dt', 0)
    for i, (down, line) in enumerate(laid):
        m.num('dt', down >> log)
        for k, (along, which) in enumerate(line):
            m.num('ds' if k else 'fs', along)
            if log:
                m.num('it', k % (1 << log))
            m.name(which, bits)
            if rough:
                better = bits == 2 and k % 2 and len(laid) > 1
                m.num('ri', int(better))
                if better:
                    for q in ('rdw', 'rdh', 'rdx', 'rdy'):
                        m.num(q, 0)
                    refined(m, [[1 - v if x == y else v for x, v in enumerate(r)] for y, r in enumerate(SIGNS[which])], SIGNS[which], rt)
        m.num('ds', None)


def text(flags, own=None):
    """A region of text with the lines of LAID. `own`: the lines of a table of the file for how far down each goes."""
    log, head = flags >> 2 & 3, region() + struct.pack('>H', flags)
    count = struct.pack('>I', sum(len(line) for _, line in LAID))
    if not flags & 1:
        m = Mq()
        letters(m, LAID, 2, log, flags & 2, flags >> 15)
        return head + (moved([(-1, -1)] * 2) if flags & 2 and not flags >> 15 else b'') + count + m.bytes()
    h, down = Huff(), own or lines_of(11)
    for k in range(35):
        h.put(int(k == 2), 4)
    h.put(0, 4)         # the four signs have a code of two bits
    h.align()
    h.num(down, 1)
    for d, line in LAID:
        h.num(down, max(d >> log, 1))
        for k, (along, which) in enumerate(line):
            h.num(lines_of(8 if k else 6), along)
            h.put(k % (1 << log), log)
            h.put(which, 2)
        h.num(lines_of(8), None)
    return head + struct.pack('>H', 3 << 4 if own else 0) + count + h.bytes()


def halftone(t, packed, flags=0):
    """Eight patterns of 4 x 4, and a grid of them."""
    rows = [[int((x % 4 * 5 + y * 3) % 8 < x // 4) for x in range(32)] for y in range(4)]
    grey = [[(x + y) % 8 for x in range(16)] for y in range(16)]
    planes = [[[(v ^ v >> 1) >> k & 1 for v in row] for row in grey] for k in (2, 1, 0)]
    m, n = Mq(), Mq()
    if not packed:
        generic(m, rows, t, [(-4, 0)] + USUAL[0][1:] if t == 0 else [(-4, 0)])
        for p in planes:
            generic(n, p, t)
    return [segment(1, 16, bytes([packed | t << 1, 4, 4]) + struct.pack('>I', 7) + (fax(rows) if packed else m.bytes())),
            segment(2, 22, region() + bytes([packed | t << 1 | flags]) + struct.pack('>IIiiHH', 16, 16, 0, 0, 1024, 0) + (b''.join(map(fax, planes)) if packed else n.bytes()), [1])]


def jbig2():
    def plain(k, t, at=None, typical=False, kind=38, n=1, h=SIDE, y=0, **how):
        m = Mq()
        generic(m, drawing(k, SIDE, h), t, at, typical)
        return segment(n, kind, region(h=h, y=y) + bytes([t << 1 | 8 * typical]) + moved(at or USUAL[t]) + m.bytes() + how.pop('end', b''), **how)

    def better(t, refs, typical=0):
        m = Mq()
        refined(m, drawing(1), drawing(0), t)
        return segment(2, 42, region() + bytes([t]) + (b'' if t else moved([(-1, -1)] * 2)) + m.bytes(), refs)
    many = []
    for t in range(4):
        for k in range(3):
            many += [[plain(k, t)], [plain(k, t, typical=True)], [plain(k, t, [(-5, -2)] + USUAL[0][1:] if t == 0 else [(-5, -2)])]]
        many += [halftone(t, 0), halftone(t, 0, 8)]
        for flags in (0x10, 0x14, 0x18, 0, 0x20, 0x30, 0x50, 0x40, 0x110, 0x410, 0x12, 0x8012, 0x1e):
            many.append([segment(1, 0, symbols('arithmetic', t)), segment(2, 6, text(flags), [1])])
    many += [[segment(1, 38, region() + b'\1' + fax(drawing(k)))] for k in range(3)] + [halftone(0, 1)]
    for t in (0, 1):
        many += [[plain(0, 0, kind=36), better(t, [1])], [plain(0, 0), better(t, [])]]
        many.append([segment(1, 0, symbols('arithmetic')), segment(2, 0, symbols('arithmetic', t, joined=True), [3]), segment(4, 6, text(0x10), [2])])
        two = Mq()
        two.num('dh', 8)
        for i in (0, 1):
            two.num('dw', 1 if i else 6)
            generic(two, SIGNS[i], 0)
        two.num('dw', None)
        two.num('ex', 0)
        two.num('ex', 2)
        many[-1][0] = segment(3, 0, struct.pack('>H', 0) + moved(USUAL[0]) + struct.pack('>II', 2, 2) + two.bytes())
    for packed in (False, True):
        for flags in (0x11, 0x15, 0x19, 0x51, 0x31):
            many.append([segment(1, 0, symbols('huffman', packed=packed)), segment(2, 6, text(flags), [1])])
    # a table of the file: four lines of four values, and the two that go on without end
    own, lines = Bits(), [(3, 2, i * 4, '') for i in range(4)] + [(3, 32, -1, '<'), (3, 32, 16, '')]
    for _ in range(4):
        own.put(3, 3)
        own.put(2, 3)
    own.put(3 << 3 | 3, 6)
    many.append([segment(1, 0, symbols('huffman')), segment(3, 53, bytes([2 << 1 | 2 << 4]) + struct.pack('>ii', 0, 16) + own.bytes()), segment(2, 6, text(0x11, lines), [1, 3])])
    # bands of a page that does not say how high it is, and a region that does not say how long
    many.append([plain(0, 0, h=32), segment(2, 50, struct.pack('>I', 31)), plain(1, 1, n=3, h=32, y=32), segment(4, 50, struct.pack('>I', 63))])
    many.append([plain(0, 0, size=0xffffffff, end=struct.pack('>I', SIDE)), segment(2, 49, b'')])
    for i, segments in enumerate(many):
        high = 0xffffffff if len(segments) == 4 else SIDE
        segments = [segment(0, 48, struct.pack('>IIIIBH', SIDE, high, 0, 0, 0, 0x8000 | 32 if high > SIDE else 0))] + segments
        b, heads = b''.join(segments), []
        for s in segments:
            at = heads[-1][2] if heads else 0
            heads.append((at, min(at + 50, at + len(s)), at + len(s)))
        heads = [h[:2] for h in heads]
        pages = [image('JBIG2Decode', '/DeviceGray', '', bits=1), image('JBIG2Decode', '', '/ImageMask true', bits=1)]
        if i % 3 == 0 and len(segments) > 2:
            # the first ones in a stream of their own
            cut = heads[2][0]
            pages.append(lambda b, n, cut=cut: image('JBIG2Decode', '/DeviceGray', '/DecodeParms<</JBIG2Globals @>>', bits=1, extra=b[:cut])(b[cut:], n))
        yield b, heads * 2 + heads[1:], pages


# JPEG 2000

def box(name, b):
    return struct.pack('>I', 8 + len(b)) + name + b


def codestream(n, depths=None, more=b'', levels=0, tiles=1, body=None, head=b''):
    """A picture of 16 x 16 with nothing in its packets, or noise."""
    s = b'\xff\x4f\xff\x51' + struct.pack('>HHIIIIIIIIH', 38 + 3 * n, 0, 16, 16, 0, 0, 16 // tiles, 16, 0, 0, n) + b''.join(bytes([d, 1, 1]) for d in depths or [7] * n)
    s += b'\xff\x52' + struct.pack('>HBBHBBBBBB', 12, 0, 0, 1, 0, levels, 2, 2, 0, 1) + b'\xff\x5c' + struct.pack('>HB', 4 + 3 * levels, 0x40) + bytes([64] * (1 + 3 * levels)) + more
    b = bytes(n * (levels + 1)) if body is None else body
    for t in range(tiles):
        s += b'\xff\x90' + struct.pack('>HHIBB', 10, t, 14 + len(head) + len(b), 0, 1) + head + b'\xff\x93' + b
    return s + b'\xff\xd9'


def boxes(code, n, space=16, palette=None, maps=None, kinds=None, depths=None):
    h = box(b'ihdr', struct.pack('>IIHBBBB', 16, 16, n, 255 if depths else 7, 7, 0, 0)) + (box(b'bpcc', bytes(depths)) if depths else b'') + box(b'colr', b'\1\0\0' + struct.pack('>I', space))
    h += (box(b'pclr', palette) if palette else b'') + (box(b'cmap', maps) if maps else b'')
    h += box(b'cdef', struct.pack('>H', len(kinds)) + b''.join(struct.pack('>HHH', *k) for k in kinds)) if kinds else b''
    h += box(b'res ', box(b'resc', struct.pack('>HHHHBB', 72, 1, 72, 1, 2, 2)))
    return box(b'jP  ', b'\r\n\x87\n') + box(b'ftyp', b'jp2 \0\0\0\0jp2 ') + box(b'jp2h', h) + box(b'jp2c', code)


def inks(n):
    return f'[/DeviceN[{"".join(f"/N{i}" for i in range(n))}]/DeviceRGB @]'


def jpx_of(b, *spaces):
    code = max(b.find(b'\xff\x4f\xff\x51'), 0)
    first = b.find(b'\xff\x93', code) + 2
    heads = [(0, first)] * 3 + [(code, first)] + [(m.start(), m.start() + 14) for m in re.finditer(b'\xff\x90\0\n', b[first:])]
    if (k := b.find(b'jp2h')) > 0:
        heads += [(k - 4, code - 8)] * 3
    pages = [image('JPXDecode', s, more) for s in (*spaces, *SPACES) for more in ('', '/SMaskInData 1', '/SMaskInData 2')]
    pages += [image('JPXDecode', s, more) for s in SPACES[:3] for more in ('/Decode[1 0 1 0 1 0]', '/Mask[0 9 0 9 0 9]')]
    return b, heads, pages + [image('JPXDecode', '/DeviceGray', under='SMask'), image('JPXDecode', '', '/ImageMask true', under='Mask')]


def jpx():
    for n in (1, 2, 3, 4):
        for how in ({}, dict(irreversible=True, quality_layers=[20, 5]), dict(tile_size=(16, 24), num_resolutions=2), dict(precinct_size=(32, 32), codeblock_size=(8, 8), progression='PCRL', num_resolutions=3),
                    dict(no_jp2=True, progression='RPCL', offset=(3, 5), tile_offset=(2, 1), tile_size=(20, 20))):
            for b in pillow('JPEG2000', n, **how):
                yield jpx_of(b)
    for n in range(5, 10):
        for kinds in (None, [(0, 1, 0)], [(n // 2, 1, 0)], [(n - 1, 1, 0)], [(i, 0, i + 1) for i in range(n - 1)] + [(n - 1, 1, 0)]):
            yield jpx_of(boxes(codestream(n), n, kinds=kinds), inks(min(n, 8)), *[inks(n - 1)] * 3)
    depths = [0, 1, 2, 3, 0x87, 15]
    yield jpx_of(boxes(codestream(6, depths), 6, 17, depths=depths), inks(6), inks(5))
    for space, n in ((12, 4), (16, 3), (17, 1), (18, 3)):
        yield jpx_of(boxes(codestream(n), n, space))
        yield jpx_of(boxes(codestream(n + 1), n + 1, space, kinds=[(n, 1, 0)]))
    for cols, rows, bits in ((3, 4, 8), (4, 256, 8), (1, 2, 8), (3, 16, 12), (5, 4, 8), (7, 3, 16), (3, 5, 1), (2, 4, 38)):
        palette = struct.pack('>HB', rows, cols) + bytes([bits - 1] * cols) + bytes(i * 37 % 256 for i in range(rows * cols * ((bits + 7) // 8)))
        maps = b''.join(struct.pack('>HBB', 0, 1, i) for i in range(cols))
        for n, m, kinds in ((1, maps, None), (1, maps, [(cols - 1, 1, 0)]), (3, struct.pack('>HBB', 1, 0, 0) + maps, None), (1, None, None)):
            yield jpx_of(boxes(codestream(n), n, 16, palette, m, kinds), *[inks(cols)] * (cols > 3))
    # the rarer markers: COC, QCC, RGN, POC, CRG, COM, and PPT or PPM
    rare = [(0x53, bytes([1, 0, 2, 2, 2, 0, 1])), (0x5d, b'\1\x22\x40'), (0x5e, b'\0\0\3'), (0x5f, b'\0\0\0\1\2\3\2'), (0x63, bytes(12)), (0x64, b'\0\1hi')]
    rare = b''.join(struct.pack('>BBH', 255, k, len(b) + 2) + b for k, b in rare)
    for b in (codestream(3, more=rare, levels=2), codestream(3, more=rare, levels=2, tiles=2), codestream(3, levels=1, more=b'\xff\x60' + struct.pack('>HBI', 13, 0, 6) + bytes(6)),
              boxes(codestream(3, levels=1, head=rare + b'\xff\x61' + struct.pack('>HB', 9, 0) + bytes(6)), 3)):
        yield jpx_of(b)
    rnd = random.Random(5)
    for levels in (0, 1, 3):
        yield jpx_of(codestream(2, levels=levels, body=bytes(rnd.choice([128, 192, 255, 127, rnd.randrange(256)]) for _ in range(200))))


# JPEG

def jpeg_of(b):
    heads, p = [(0, 2)], 2
    while p + 4 <= len(b) and b[p] == 255:
        end = p + 2 + int.from_bytes(b[p + 2:p + 4], 'big')
        if not 0xe1 < b[p + 1] < 0xee:
            heads += [(p, min(end, len(b))), (p, min(p + 12, end, len(b)))]
        if b[p + 1] == 0xda:
            break
        p = end
    pages = [image('DCTDecode', s, more) for s in (*SPACES, '/DeviceCMYK') for more in ('', '/Decode[1 0 1 0 1 0 1 0]')] + [image('DCTDecode', '', f'/DecodeParms<</ColorTransform {i}>>') for i in (0, 1)]
    return b, heads, pages + [image('DCTDecode', '/DeviceGray', under='SMask'), image('DCTDecode', '', '/ImageMask true', under='Mask')]


def jpeg():
    for n in (1, 3, 4):
        for how in ({}, dict(progressive=True), dict(optimize=True), dict(restart_marker_blocks=2), dict(progressive=True, restart_marker_rows=1), dict(quality=100, subsampling=2)):
            for b in pillow('JPEG', n, **how):
                yield jpeg_of(b)
                # the same bits as if they were of a rarer kind: extended, without loss, arithmetic, and of 12 and 16 bits
                if (i := b.find(b'\xff\xc0')) > 0:
                    for kind, depth in ((0xc1, 8), (0xc3, 8), (0xc9, 8), (0xca, 8), (0xcb, 8), (0xc1, 12), (0xc3, 16)):
                        yield jpeg_of(b[:i + 1] + bytes([kind]) + b[i + 2:i + 4] + bytes([depth]) + b[i + 5:])


# ICC profiles

def icc_of(b):
    n = {b'GRAY': 1, b'RGB ': 3, b'CMYK': 4}.get(b[16:20])
    if not n:
        return None
    tags = min(int.from_bytes(b[128:132], 'big'), 40)
    heads = [(12, 40), (128, 132 + 12 * tags), (0, 4)]
    for i in range(tags):
        name, at = struct.unpack('>4sI', b[132 + 12 * i:140 + 12 * i].ljust(8, b'\0'))
        heads += [(at, min(at + 60, len(b)))] * 2 if name not in (b'desc', b'cprt') and at < len(b) else []

    def page(picture, intent):
        def made(b, k):
            space = f'[/ICCBased {k} 0 R]'
            objs = {k: stream(f'/N {n}', b), k + 1: stream(f'/Type/XObject/Subtype/Image/Width 16/Height 16/BitsPerComponent 8/ColorSpace{space}', tones(n, 16))}
            if picture:
                return f'/XObject<</I {k + 1} 0 R>>', f'/{intent} ri 100 0 0 100 0 0 cm /I Do', objs
            return f'/ColorSpace<</C {space}>>', f'/{intent} ri /C cs {".3 " * n}sc 0 0 50 100 re f {".9 " * n}sc 50 0 50 100 re f', objs
        return made
    return b, heads, [page(p, i) for p in (0, 1) for i in ('Perceptual', 'RelativeColorimetric', 'Saturation', 'AbsoluteColorimetric')]


def icc():
    rnd = random.Random(5)
    unit, xyz = struct.pack('>9i', *[65536, 0, 0, 0] * 2, 65536), b'XYZ \0\0\0\0' + struct.pack('>3i', 30000, 40000, 20000)

    def curve(*v):
        return b'curv\0\0\0\0' + struct.pack(f'>I{len(v)}H', len(v), *v) + bytes(len(v) % 2 * 2)

    def formula(k):
        return b'para\0\0\0\0' + struct.pack('>HH', k, 0) + b''.join(struct.pack('>i', 65536 + i * 999) for i in range([1, 3, 4, 5, 7][k]))

    def parts(n):
        """The newer kind: curves, a matrix, curves, a table and curves."""
        all = [curve(0, 30000, 65535) * 3, struct.pack('>12i', *[65536, 0, 0] * 4), b''.join(map(formula, range(3))), bytes([3] * n + [0] * (16 - n)) + b'\1\0\0\0' + rnd.randbytes(3 ** n * 3), curve(512) * n]
        all = [b + bytes(-len(b) % 4) for b in all]
        return b'mAB \0\0\0\0' + bytes([n, 3, 0, 0]) + struct.pack('>5I', *(32 + sum(map(len, all[:i])) for i in range(5))) + b''.join(all)

    def profile(space, tags, to):
        at, head, body = 132 + 12 * len(tags), b'', b''
        for name, b in tags:
            b += bytes(-len(b) % 4)
            head += name + struct.pack('>II', at + len(body), len(b))
            body += b
        return struct.pack('>I4xI', at + len(body), 4 << 24) + (b'prtr' if tags[0][0] == b'A2B0' else b'mntr') + space + to + bytes(12) + b'acsp' + bytes(88) + struct.pack('>I', len(tags)) + head + body
    for space, n in ((b'GRAY', 1), (b'RGB ', 3), (b'CMYK', 4)):
        for to in (b'Lab ', b'XYZ '):
            small = b'mft1\0\0\0\0' + bytes([n, 3, 3, 0]) + unit + rnd.randbytes(256 * n + 3 ** n * 3 + 768)
            large = b'mft2\0\0\0\0' + bytes([n, 3, 3, 0]) + unit + struct.pack('>HH', 4, 5) + rnd.randbytes(8 * n + 3 ** n * 6 + 30)
            for b in (small, large, parts(n)):
                yield icc_of(profile(space, [(b'A2B0', b), (b'A2B1', b), (b'B2A0', large)], to))
            for c in (curve(), curve(512), curve(0, 9000, 65535), formula(0), formula(3), formula(4)) if n < 4 else ():
                yield icc_of(profile(space, [(b'wtpt', xyz)] + ([(b'kTRC', c)] if n == 1 else [(k + b'XYZ', xyz) for k in (b'r', b'g', b'b')] + [(k + b'TRC', c) for k in (b'r', b'g', b'b')]), to))


# Fonts: only those of the folders

def letters_of(key, sub, kind):
    """A page with the first 256 codes of a font: with its own encoding, with a usual one, or by number of glyph."""
    def page(b, n):
        clear = b.find(b'eexec') + 6
        size = {'FontFile': f'/Length1 {clear}/Length2 {len(b) - clear}/Length3 0', 'FontFile2': f'/Length1 {len(b)}', 'FontFile3': f'/Subtype/{sub}'}[key]
        objs = {n: stream(size, b), n + 1: f'<</Type/FontDescriptor/FontName/Z/Flags {32 if kind == "usual" else 4}/FontBBox[0 0 1000 1000]/ItalicAngle 0/Ascent 800/Descent -200/CapHeight 700/StemV 80/{key} {n} 0 R>>'.encode()}
        if kind == 'number':
            objs[n + 2] = f'<</Type/Font/Subtype/CIDFontType{2 if key == "FontFile2" else 0}/BaseFont/Z/CIDSystemInfo<</Registry(Adobe)/Ordering(Identity)/Supplement 0>>/FontDescriptor {n + 1} 0 R/DW 600>>'.encode()
            objs[n + 3] = f'<</Type/Font/Subtype/Type0/BaseFont/Z/Encoding/Identity-H/DescendantFonts[{n + 2} 0 R]>>'.encode()
            lines = [''.join(f'{c:04x}' for c in range(a, a + 20)) for a in (0, 20, 40, 60, 300, 65500)]
        else:
            objs[n + 3] = f'<</Type/Font/Subtype/{"TrueType" if key == "FontFile2" else "Type1"}/BaseFont/Z/FirstChar 0/LastChar 255/Widths[{"500 " * 256}]/FontDescriptor {n + 1} 0 R{"/Encoding/WinAnsiEncoding" if kind == "usual" else ""}>>'.encode()
            lines = [''.join(f'{c:02x}' for c in range(a, min(a + 43, 256))) for a in range(0, 256, 43)]
        return f'/Font<</F {n + 3} 0 R>>', 'BT /F 9 Tf 12 TL 2 90 Td ' + ' '.join(f'<{x}> Tj T*' for x in lines) + ' ET', objs
    return page


def font_of(b, sub=''):
    if b[:2] == b'%!':
        # the closed part is opened to damage it, and closed again
        clear = b.find(b'eexec') + 6
        if clear < 6:
            return None
        inside = b[:clear] + cipher(b[clear:], False)
        private = max(inside.find(b'/CharStrings', clear), clear)
        pages = [letters_of('FontFile', '', k) for k in ('own', 'usual')]
        return inside, [(clear, min(private + 900, len(b)))] * 2 + [(0, clear)], [lambda b, n, p=p: p(b[:(c := b.find(b'eexec') + 6)] + cipher(b[c:], True), n) for p in pages]
    heads = [(0, min(len(b), 700))] * 3 + [(0, len(b))]
    if b[:4] in (b'OTTO', b'true', b'\0\1\0\0'):
        tables = min(int.from_bytes(b[4:6], 'big'), 30)
        heads = [(0, 12 + 16 * tables)]
        for i in range(tables):
            name, _, at, size = struct.unpack('>4sIII', b[12 + 16 * i:28 + 16 * i].ljust(16, b'\0'))
            if at < len(b):
                heads += [(at, min(at + size, at + (900 if name in (b'glyf', b'fpgm', b'prep', b'CFF ') else 80), len(b)))] * 2
    if b[:4] in (b'true', b'\0\1\0\0'):
        return b, heads, [letters_of('FontFile2', '', k) for k in ('own', 'usual', 'number')]
    sub = 'OpenType' if b[:4] == b'OTTO' else sub
    return b, heads, [letters_of('FontFile3', sub, k) for k in (('number', 'usual') if sub == 'OpenType' else ('number',) if sub == 'CIDFontType0C' else ('own', 'usual'))]


def cipher(b, close):
    out, key = bytearray(), 55665
    for c in b:
        v = c ^ key >> 8
        out.append(v)
        key = ((v if close else c) + key) * 52845 + 22719 & 65535
    return bytes(out)


# What the folders bring

def found_in(path):
    """(kind, bytes, what is needed to draw them) of each picture, profile or font of a PDF, from what each stream says and how it begins."""
    with open(path, 'rb') as f:
        b = f.read()
    got = []
    if b'/Encrypt' in b:
        return got
    objs = {int(m[1]): (m[2], m.end()) for m in re.finditer(rb'(?<!\d)(\d{1,7}) \d{1,5} obj\b\s*(<<.{0,3000}?>>)\s*stream\r?\n', b, re.S)}

    def data(head, at):
        end = b.find(b'endstream', at)
        s = b[at:end if end > 0 else len(b)]
        m = re.search(rb'/Length (\d+)\s*[/>]', head)
        s = s[:int(m[1])] if m else s
        if b'FlateDecode' in head:
            s = zlib.decompressobj().decompress(s, 100000)
        return s
    for head, at in objs.values():
        number = lambda name, usual: int(m[1]) if (m := re.search(rb'/' + name + rb'\s+(-?\d{1,9})\b(?! \d+ R)', head)) else usual
        try:
            coded = re.search(rb'/Filter\s*\[?\s*/(JPX|DCT|JBIG2|CCITTFax)Decode\s*[\]/>]', head)
            if b'Predictor' in head or (b'/Filter' in head and not coded and not re.search(rb'/Filter\s*\[?\s*/FlateDecode\s*[\]/>]', head)):
                continue
            s = data(head, at)
            if not 20 < len(s) < 40000:
                continue
            if coded:
                w, h, extra = number(b'Width', 64), number(b'Height', 64), b''
                if m := re.search(rb'/JBIG2Globals (\d+) ', head):
                    extra = data(*objs[int(m[1])])
                if w * h < 10000000:
                    got.append((coded[1].decode(), s, (w, h, extra, number(b'K', 0), number(b'Columns', 1728))))
            elif s[36:40] == b'acsp':
                got.append(('icc', s, None))
            elif m := re.search(rb'/(Type1C|CIDFontType0C)\b', head):
                got.append(('cff', s, m[1].decode()))
            elif s[:4] == b'OTTO':
                got.append(('cff', s, 'OpenType'))
            elif s[:4] in (b'true', b'\0\1\0\0'):
                got.append(('truetype', s, None))
            elif s[:2] == b'%!' and b'eexec' in s:
                got.append(('type1', s, None))
        except (zlib.error, KeyError):
            pass
    return got


def brought(kind, s, need):
    if kind in ('JPX', 'DCT', 'icc'):
        return {'JPX': jpx_of, 'DCT': jpeg_of, 'icc': icc_of}[kind](s)
    if kind in ('truetype', 'cff', 'type1'):
        return font_of(s, need)
    w, h, extra, k, columns = need
    if kind == 'CCITTFax':
        return s, [(0, len(s))], [image('CCITTFaxDecode', '/DeviceGray', f'/DecodeParms<</K {k}/Columns {columns}>>', w, h, 1)]
    b, heads, p = extra + s, [], 0
    while p + 11 < len(b):
        q = p + 11 + (b[p + 5] >> 5 if b[p + 5] >> 5 < 5 else 0)
        heads.append((p, min(q + 30, len(b))))
        p = max(q, q + int.from_bytes(b[q - 4:q], 'big'))
    return b, heads, [lambda b, n, cut=len(extra): image('JBIG2Decode', '/DeviceGray', '/DecodeParms<</JBIG2Globals @>>' if cut else '', w, h, 1, b[:cut])(b[cut:], n)]


KINDS = {'jpx': jpx, 'jpeg': jpeg, 'jbig2': jbig2, 'ccitt': ccitt, 'icc': icc, 'truetype': tuple, 'cff': tuple, 'type1': tuple}
NAMES = {'JPX': 'jpx', 'DCT': 'jpeg', 'JBIG2': 'jbig2', 'CCITTFax': 'ccitt'}


def hurt(b, heads, rnd):
    """One to five damages, nearly all in the headers."""
    b, spots = bytearray(b), [i for a, z in heads for i in range(a, z)]
    for _ in range(rnd.choice([1, 1, 1, 2, 2, 3, 5])):
        if not b:
            break
        i = min(rnd.choice(spots) if spots and rnd.random() < .93 else rnd.randrange(len(b)), len(b) - 1)
        k = rnd.random()
        if k < .45:
            b[i] = rnd.choice(EDGES)
        elif k < .55:
            b[i] ^= 1 << rnd.randrange(8)
        elif k < .63:
            b[i] = b[i] + rnd.choice([1, -1, 2, -2]) & 255
        elif k < .73:
            b[i:i + 2] = struct.pack('>H', rnd.choice([0, 1, 2, 255, 256, 257, 32767, 32768, 65534, 65535, rnd.randrange(65536)]))
        elif k < .85:
            b[i:i + 4] = struct.pack('>I', rnd.choice(WIDE + [len(b), rnd.randrange(1 << 32)]))
        elif k < .9:
            del b[i:i + rnd.choice([1, 2, 4, 8, rnd.randrange(1, 40)])]
        elif k < .95:
            b[i:i] = bytes(rnd.choice([0, 255, rnd.randrange(256)]) for _ in range(rnd.choice([1, 2, 4, 12])))
        elif k < .98:
            j, n = rnd.choice(spots or [0]), rnd.randrange(2, 30)
            b[i:i + n] = b[j:j + n]
        else:
            del b[i:]
    return bytes(b)


def write(path, items):
    objs = {1: b'<</Type/Catalog/Pages 2 0 R>>', 2: f'<</Type/Pages/Count {len(items)}/Kids[{" ".join(f"{10 + i * 10} 0 R" for i in range(len(items)))}]>>'.encode()}
    for i, (b, page) in enumerate(items):
        n = 10 + i * 10
        res, content, more = page(b, n + 2)
        objs |= {n: f'<</Type/Page/Parent 2 0 R/MediaBox[0 0 100 100]/Contents {n + 1} 0 R/Resources<<{res}>>>>'.encode(), n + 1: stream('', content.encode()), **more}
    out, at = bytearray(b'%PDF-1.7\n'), {}
    for n, o in objs.items():
        at[n] = len(out)
        out += b'%d 0 obj\n%s\nendobj\n' % (n, o)
    end = len(out)
    out += b'xref\n' + b''.join(b'%d 1\n%010d 00000 n \n' % x for x in at.items()) + b'trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n' % (max(objs) + 1, end)
    with open(path, 'wb') as f:
        f.write(out)


LOCK, RUNNING = threading.Lock(), set()


def leave(number, _):
    """Who is told to end takes its engines and its folder with it."""
    LOCK.acquire()  # for good: no other engine begins
    for p in list(RUNNING) + multiprocessing.active_children():
        p.kill()
    for _ in range(50):
        shutil.rmtree(args.room, ignore_errors=True)
        if not os.path.exists(args.room):
            break
        time.sleep(.02)
    os._exit(128 + number)


def draw(path, pages, folder, whole=False):
    """What is wrong, or nothing, how many pages are of one colour, and the memory. Those of `whole` must all be written."""
    env = dict(os.environ, SANGUINA_LIMIT=str(LIMIT), BLOOD_THREADS='2')
    shell = ['sh', '-c', 'ulimit -v "$0" 2>/dev/null; exec "$@"', str(args.memory * 1024)]
    began = time.time()
    with tempfile.TemporaryFile() as err:
        with LOCK:
            p = subprocess.Popen(shell + [args.engine, path, '100', folder + '/p'] + [str(i + 1) for i in range(pages)], stdout=subprocess.DEVNULL, stderr=err, env=env)
            RUNNING.add(p)
        timer = threading.Timer((LIMIT + 4) * (1 if pages == 1 else 6), p.kill)
        timer.start()
        _, status, use = os.wait4(p.pid, 0)
        timer.cancel()
        RUNNING.discard(p)
        code = p.returncode = os.waitstatus_to_exitcode(status)
        err.seek(0)
        said = re.sub(r'#\w+', '', err.read(1000).decode('utf-8', 'replace').split('\n')[0])
    blank, written, memory = 0, 0, use.ru_maxrss // (1 << 20 if sys.platform == 'darwin' else 1 << 10)
    for f in glob.glob(folder + '/p*'):
        with open(f, 'rb') as g:
            b = g.read()
        written += len(b) > 15
        blank += b[15:] == b[15:18] * (len(b[15:]) // 3)
        os.remove(f)
    bad = f'no end in {time.time() - began:.0f} s' if code == -9 else f'exit {code}: {said}' if code not in (0, 1) else f'over {args.memory} MB' if memory > args.memory else f'{pages - written} of {pages} pages not written' if written < pages and (whole or code == 0) else ''
    return bad, blank, memory


def job(kind, n, items, whole=False):
    """Draws the items together, and one by one if something is wrong."""
    with tempfile.TemporaryDirectory(dir=args.room) as folder:
        write(folder + '/all.pdf', items)
        bad, blank, memory = draw(folder + '/all.pdf', len(items), folder, whole)
        found = []
        for i, item in enumerate(items if bad else []):
            write(folder + '/one.pdf', [item])
            if one := draw(folder + '/one.pdf', 1, folder, whole)[0]:
                found.append((one, f'{OUT}/{kind}-{args.seed}-{n}-{i + 1}.pdf', [item]))
        if bad and not found:
            found = [(bad + ' (only all together)', f'{OUT}/{kind}-{args.seed}-{n}.pdf', items)]
        for _, name, them in found:
            os.makedirs(OUT, exist_ok=True)
            write(name, them)
        return [f[:2] for f in found], blank, memory


def main():
    kinds = args.kind.split(',') if args.kind else list(KINDS)
    if set(kinds) - set(KINDS):
        sys.exit('kinds: ' + ', '.join(KINDS))
    began, all = time.time(), {k: [x for x in KINDS[k]() if x] for k in kinds}
    files = sorted({f for d in args.folders for f in glob.glob(d + '/**/*.pdf', recursive=True) if os.path.isfile(f) and os.access(f, os.R_OK) and os.path.getsize(f) < 1000000})
    others = {k: {} for k in kinds}
    with concurrent.futures.ProcessPoolExecutor(args.workers) as pool:
        for got in pool.map(found_in, files, chunksize=8):
            for kind, s, need in got:
                if NAMES.get(kind, kind) in others:
                    others[NAMES.get(kind, kind)][hashlib.sha256(s).hexdigest()] = (kind, s, need)
    wrong = 0
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        for kind in kinds:
            # the same ones each time, whatever their files are called
            all[kind] += [x for _, o in sorted(others[kind].items())[:100] if (x := brought(*o))]
            if not all[kind]:
                print(f'{kind}: no originals. Give it a folder of PDFs', flush=True)
                continue
            start, rnd = time.time(), random.Random(f'{kind} {args.seed}')
            whole = [(b, pages[0]) for b, _, pages in all[kind]]
            harmed = [(hurt(b, heads, rnd), rnd.choice(pages)) for b, heads, pages in rnd.choices(all[kind], k=args.count)]
            cut = lambda items: [items[i:i + TOGETHER] for i in range(0, len(items), TOGETHER)]
            first = [pool.submit(job, kind, f'whole{n}', x, True) for n, x in enumerate(cut(whole))]
            then = [pool.submit(job, kind, n, x) for n, x in enumerate(cut(harmed))]
            drawn = len(whole) - sum(f.result()[1] for f in first)
            done = [f.result() for f in first + then]
            found = [x for d in done for x in d[0]]
            print(f'{kind}: {len(whole)} originals, {drawn} with more than one colour; {len(harmed)} damaged, {len(found)} wrong; up to {max(d[2] for d in done)} MB, {time.time() - start:.0f} s', flush=True)
            why = collections.defaultdict(list)
            for bad, name in found:
                why[bad].append(name)
            for bad, names in sorted(why.items(), key=lambda x: -len(x[1])):
                print(f'  {len(names)} x {bad}\n      {" ".join(names[:3])}', flush=True)
            wrong += len(found)
    print(f'{wrong} wrong, in {time.time() - began:.0f} s')
    return wrong > 0


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('engine', type=os.path.abspath)
    a.add_argument('folders', nargs='*')
    a.add_argument('--kind')
    a.add_argument('--count', type=int, default=2000)
    a.add_argument('--seed', type=int, default=1)
    a.add_argument('--memory', type=int, default=1500)
    a.add_argument('--workers', type=int, default=3)
    args = a.parse_args()
    args.room = tempfile.mkdtemp(prefix='damage-', dir='/dev/shm' if os.path.isdir('/dev/shm') else None)
    for number in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(number, leave)
    try:
        sys.exit(main())
    finally:
        shutil.rmtree(args.room, ignore_errors=True)
