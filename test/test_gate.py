"""test_gate.py: what test/gate.py calls worse, and its table. Draws nothing."""
import array, base64, concurrent.futures, time, zlib
import gate

pack = lambda *levels: base64.b64encode(zlib.compress(array.array('H', [round(v * 100) for v in levels]).tobytes())).decode()
base = dict(cpu=1., wall=.5, mb=100, end='', partial=False, blank=False, far=(.25, pack(2, 2, 30, 30)))
new = lambda **k: {**base, **k}

assert not gate.worse(base, base)
assert not gate.worse(base, new(cpu=2.9, wall=1.4, mb=199)), 'within the limits'
assert not gate.worse(new(cpu=.01), new(cpu=.4)), 'many times nothing is nothing'
assert gate.worse(base, new(cpu=3.1)) and gate.worse(base, new(wall=1.6)) and gate.worse(base, new(mb=201))
assert gate.worse(base, new(partial=True)) and gate.worse(base, new(blank=True)) and gate.worse(base, new(end='stops with 101'))
assert not gate.worse(new(partial=True), new(partial=True)), 'main does not do it either'
assert gate.worse(base, new(far=(.31, base['far'][1]))) and not gate.worse(base, new(far=(.3, base['far'][1])))
assert gate.worse(base, new(far=(.2, pack(8, 2, 20, 20)))), 'a square gets worse while the page and its worst square get better'
assert gate.worse(new(far=(0, '')), new(far=(255, ''))) == ['wrong']
assert gate.partly(base, new(far=(.2, pack(2, 2, 3, 30)))) and not gate.partly(base, new(far=(.2, pack(2, 2, 3, 3)))) and not gate.partly(base, base)
assert gate.least(base, new(cpu=.5, partial=True))['cpu'] == .5 and not gate.least(base, new(partial=True))['partial']

# three that do not fit together: the last one waits and is drawn again, and the first one is never stopped
began, gate.ROOM = [], 1000


def draws(exe, t, folder, cap, crowded):
    began.append(t)
    for mb in (100, 300, 450):
        time.sleep(.02)
        if crowded(mb):
            return dict(end='crowded')
    time.sleep(.05)
    return dict(end='', name=t)


gate.measure_once = draws
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    assert [r['name'] for r in pool.map(lambda t: gate.measure('', t, '', 0), 'abc')] == list('abc')
assert len(began) > 3 and began.count(began[0]) == 1 and not gate.RUNNING, began

for kind, *w in gate.listed():
    assert kind == 'everyday' and len(w) > 2 or kind == 'internet' and len(w) > 5 and len(w[4]) == 64, w

rows, bad, left = [], [], []
gate.tell('hostile', 0, '{"kind": "hostile", "name": "a", "why": "", "bad": true, "what": "1.00 -> 9.00 s of processor"}\n'
          '{"kind": "hostile", "pages": 2, "cpu": [2, 10], "nearer": 0, "farther": 0, "missing": ["b"]}\n', rows, bad, left)
gate.tell('hard', 143, 'heavy: gate-hard PASSED ITS OWN CAP of 1G\n', rows, bad, left)
gate.tell('compare', 1, 'x.pdf p1: 3.1% of the pixels, by up to 9 of 255\n80 files, 90 pages, 1 differences\n', rows, bad, left)
assert [ok for _, ok, _ in rows] == [False, False, True], rows
gate.tell('compare', 1, 'x.pdf: 0, 3 pages -> 0, 4 pages\ny.pdf page 2 (1_p2): partial -> whole; 3 pixels, by up to 9 of 255\n80 files, 90 pages, 2 differences\n', rows, [], left)
gate.tell('compare', 1, 'x.pdf: 0, 3 pages -> -11\ny.pdf page 2 (1_p2): whole -> partial\n80 files, 90 pages, 2 differences\n', rows, ends := [], left)
assert rows.pop()[1] is False and rows.pop()[1] is True and len(ends) == 2, ends
said = '\n'.join(gate.table(rows, bad, left, 60))
assert 'DOES NOT PASS' in said and '1.00 -> 9.00 s' in said and 'OWN CAP of 1G' in said and '1 of hostile files without their files: b' in said
print('gate: ok')
