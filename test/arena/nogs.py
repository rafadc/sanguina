"""nogs.py SUITE ARGS...: runs medir/SUITE.py of the arena, reales or sorpresa, where Ghostscript may not be there. Run it from the checkout of the arena.

Ghostscript is only the witness of which pages may be looked at closely. Without it, the pages of pdf.js keep the choice that the arena publishes, and
of the surprise PDFs none is taken out because of it, so more of them are looked at closely than in the arena."""
import json, os, subprocess, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), 'medir')]
import arena, internet, reales, sorpresa

here = arena.comando(reales.TESTIGO, 'x.pdf', 'x', [1]) is not None
suite = sys.argv.pop(1)
if not here:
    draw, right = reales.dibujar, internet.acierto
    reales.dibujar = lambda l, *a, **k: (None,) * 6 if l == reales.TESTIGO else draw(l, *a, **k)
    internet.acierto = lambda l, *a, **k: {} if l == reales.TESTIGO else right(l, *a, **k)
if suite == 'reales':
    reales.main()
    if not here and sys.argv[1] in ('consenso', 'detalle'):
        theirs = json.loads(subprocess.run(['git', 'show', 'HEAD:medir/reales_corpus.json'], capture_output=True, check=True).stdout)['paginas']
        with open(reales.JUZGADAS) as f:
            ours = json.load(f)
        for k in ours['paginas'].keys() & theirs.keys():
            ours['paginas'][k]['detalle'] = theirs[k]['detalle']
        with open(reales.JUZGADAS, 'w') as f:
            json.dump(ours, f, indent=0, sort_keys=True)
            f.write('\n')
else:
    # `nueva` ends with `detalle`, which sets the seed again and stops, as it takes it for that of the fixed list
    fixed, closely = internet.SEMILLA, sorpresa.detalle
    def detalle(args):
        internet.SEMILLA = fixed
        closely(args)
    sorpresa.detalle = detalle
    sorpresa.main()
