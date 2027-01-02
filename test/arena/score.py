"""score.py ARENA: writes the arena's web data (docs/*.js) with its own functions, for sanguina only.

The published results of the other readers point to drawings that only exist on the arena's machine."""
import sys, os
R=sys.argv[1]
sys.path[:0]=[R, R+'/medir']
import arena, paginas_corrientes as pc
u=arena.ultimos; arena.ultimos=lambda: {k:r for k,r in u().items() if k[0]=='sanguina'}
c=pc.cargar; pc.cargar=lambda: {k:r for k,r in c().items() if k=='sanguina'}
if os.path.exists(R+'/medir/texto.jsonl'):
    import argparse, texto
    t=texto.cargar; texto.cargar=lambda: {k:r for k,r in t().items() if k=='sanguina'}
    texto.web(argparse.Namespace(corpus=texto.CORPUS))
pc.web(None); arena.web(None)
