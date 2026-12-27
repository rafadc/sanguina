"""What compare.py sees between two engines, and what it does not: python3 test/test_compare.py"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
# An engine that draws two pages of 40 x 30, with one of its pixels of the colour that it is given.
ENGINE = '''#!%s
import json, sys
print(json.dumps({'paso': 'abrir', 's': 0.1, 'paginas': 2}))
for n in sys.argv[4:]:
    if int(n) > 2:
        print(json.dumps({'paso': 'pagina', 'n': int(n), 'error': 'no such page'}))
        continue
    px = bytearray(b'\\xff' * 3600)
    px[1500 * (int(n) == 2)] = %d
    open(sys.argv[3] + '_p' + n + '.ppm', 'wb').write(b'P6\\n40 30\\n255\\n' + px)
    print(json.dumps({'paso': 'pagina', 'n': int(n), 's': 0.1, **({'parcial': True} if %r and n == '1' else {})}))
sys.exit(1)
'''

with tempfile.TemporaryDirectory() as d:
    for name, colour, partial in (('plain', 0, False), ('other', 7, False), ('less', 0, True), ('dead', None, False)):
        with open(os.path.join(d, name), 'w') as f:
            f.write(ENGINE % (sys.executable, colour, partial) if name != 'dead' else f'#!{sys.executable}\nimport os\nos.abort()\n')
        os.chmod(os.path.join(d, name), 0o755)
    os.mkdir(os.path.join(d, 'pdfs'))
    open(os.path.join(d, 'pdfs', 'a.pdf'), 'w').close()

    def said(new):
        r = subprocess.run([sys.executable, os.path.join(HERE, 'compare.py'), './plain', './' + new, 'pdfs'], cwd=d, capture_output=True, text=True)
        return r.returncode, r.stdout, sorted(os.listdir(os.path.join(d, 'compare.noindex')))
    code, out, left = said('plain')
    assert (code, left) == (0, []) and '1 files, 2 pages timed, 0 differences' in out, out
    code, out, left = said('other')
    assert code == 1 and out.count('1 pixels, by up to 7 of 255') == 2 and left == ['0_p1_new.ppm', '0_p1_old.ppm', '0_p2_new.ppm', '0_p2_old.ppm'], out
    code, out, left = said('less')
    assert (code, left) == (1, []) and 'page 1 (0_p1): whole -> partial\n' in out and '1 differences' in out, out
    code, out, left = said('dead')
    assert code == 1 and 'exit 1, 2 pages -> exit -6' in out and 'only drawn by one' in out, out
print('compare.py sees what changes')
