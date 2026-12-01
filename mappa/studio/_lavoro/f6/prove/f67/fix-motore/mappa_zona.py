#!/usr/bin/env python3
"""mappa_zona.py SAVEGAME X0 Y0 X1 Y1 [Z]: la praticabilita' di una zona della mappa, una riga per y, con la Mappa del
banco (../../banco/banco.py: terreno, oggetti, tessere come Map::is_passable di Nuvie) e gli oggetti del SAVEGAME
dato (per esempio SCRATCH/sg_NOME/SAVEGAME di svm.sh prepara). '.' praticabile, '#' no, 'A' un attore del salvataggio.
Per scegliere, nelle prove delle correzioni del motore F6.7 (fix-motore), dove mettere la compagnia e un PNG."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'banco'))
import banco  # noqa: E402

sg, x0, y0, x1, y1 = sys.argv[1], *map(int, sys.argv[2:6])
z = int(sys.argv[6]) if len(sys.argv) > 6 else 0
s = banco.Salvataggio(sg)
m = banco.Mappa()
attori = {s.pos(a): a for a in range(1, 256) if s.obj_attore(a)}
print('      ' + ''.join(str((x // 10) % 10) if x % 10 == 0 else ' ' for x in range(x0, x1 + 1)))
for y in range(y0, y1 + 1):
    r = ''
    for x in range(x0, x1 + 1):
        r += 'A' if (x, y, z) in attori else ('.' if m.praticabile(s, x, y, z) else '#')
    print('%5d %s' % (y, r))
