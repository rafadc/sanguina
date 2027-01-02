"""The sums of slowest.py: python3 test/arena/test_slowest.py [ENGINE]     (with an engine, it also draws a page with it)"""
import json, os, subprocess, sys, tempfile
import slowest as T

# the losses of the pages of a kind add up to what the kind loses, with half of it from the worst tenth
notes = {i: 1.0 for i in range(30)}
notes[3], notes[7] = 0.5, 0.8
lost = T.losses(notes)
mean, worst = sum(notes.values()) / 30, (0.5 + 0.8 + 1) / 3
assert abs(sum(lost.values()) - (1 - (mean + worst) / 2)) < 1e-12
assert max(lost, key=lost.get) == 3 and lost[0] == 0 and T.losses({}) == {}
assert T.note(16, 16) == 1 and T.note(40, 50) == 1 and abs(T.note(320, 16)) < 1e-12 and 0 < T.note(30, 16) < 1
assert {n for n, *_ in T.KINDS.values()} | {'gigante'} <= set(T.SLOWER)
assert T.giant_note(200) == 1 and T.giant_note(20000) == 0

# a page that the arena turns and does not count is drawn and not counted, and a session with none that counts is left out
with tempfile.TemporaryDirectory() as d:
    os.mkdir(os.path.join(d, 'medir'))
    with open(os.path.join(d, 'medir', 'internet_corpus.json'), 'w') as f:
        json.dump({'sesiones': {'pasar': [['a', [1, 2, 3]], ['gone', [1]]], 'abrir': [['a', [2]]]}, 'velocidad': {'pasar': {'a|1': 9.5, 'a|3': 8, 'gone|1': 7}, 'abrir': {}}}, f)
    open(os.path.join(d, 'a.pdf'), 'w').close()
    assert T.sessions(d, d, ['turn', 'open']) == ([('turn', os.path.join(d, 'a.pdf'), 1000, [1, 2, 3], [1, 3])], 1)

if len(sys.argv) > 1:
    page = b'0 0 m 90 9 l 50 90 l f'
    pdf = (b'%%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n'
           b'3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 100 100]/Contents 4 0 R>>endobj\n4 0 obj<</Length %d>>stream\n%s\nendstream endobj\n' % (len(page), page))
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'a.pdf')
        with open(path, 'wb') as f:
            f.write(pdf)
        steps, facts, why = T.draw(sys.argv[1], path, [1], 200, d, os.path.join(d, 'profile'))
        assert steps[1] > 0 and steps['open'] > 0 and facts['start'] > 0 and facts['end'] > 0 and facts['faults'] > 0
        held = sum(v['held'] for v in why['parts'].values())
        assert abs(held - why['wall_ms']) < 0.1, (held, why['wall_ms'])
        assert why['work_ms'] <= why['wall_ms'] * why['threads'] + 0.1 and why['workers']
        out = subprocess.run([sys.executable, T.__file__, sys.argv[1], '--pages', path + ':1@300', '--rounds', '1'], capture_output=True, text=True, check=True).stdout
        assert 'own a:1' in out and '%' in out, out
print('slowest.py: ok')
