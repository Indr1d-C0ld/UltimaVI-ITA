#!/usr/bin/env python3
"""F6.3, aiuto per le prove originale: il percorso a quattro direzioni (tasti Up/Down/Left/Right) da una casella a una
casella entro DIST (di serie 1) da un bersaglio, sulla mappa del pacchetto (banco.Mappa, praticabilita' come Nuvie;
gli attori non contano). Stampa i tasti per dos.py tasti, con una pausa dopo ciascuno.

    python3 vai.py X Y Z  TX TY [DIST]
"""
import sys
from collections import deque
sys.path.insert(0, '/data/claude/ultima6/mappa/studio/_lavoro/f6/prove/banco')
import banco  # noqa: E402

x, y, z, tx, ty = (int(a) for a in sys.argv[1:6])
dist = int(sys.argv[6]) if len(sys.argv) > 6 else 1
m = banco.Mappa()
s = banco.Salvataggio('/data/claude/ultima6/ul6/SAVEGAME')
prev = {(x, y): None}
q = deque([(x, y)])
goal = None
while q:
    p = q.popleft()
    if max(abs(p[0] - tx), abs(p[1] - ty)) <= dist and (p != (tx, ty) or dist == 0):
        goal = p
        break
    for d, (dx, dy) in (('Left', (-1, 0)), ('Right', (1, 0)), ('Up', (0, -1)), ('Down', (0, 1))):
        n = (p[0] + dx, p[1] + dy)
        if n in prev or abs(n[0] - x) > 60 or abs(n[1] - y) > 60:
            continue
        if m.praticabile(s, n[0], n[1], z):
            prev[n] = (p, d)
            q.append(n)
if goal is None:
    sys.exit('nessun percorso')
tasti = []
p = goal
while prev[p]:
    p, d = prev[p]
    tasti.append(d)
tasti.reverse()
print(' '.join('%s sleep:0.3' % t for t in tasti))
print('arrivo %d,%d (%d passi)' % (goal[0], goal[1], len(tasti)), file=sys.stderr)
