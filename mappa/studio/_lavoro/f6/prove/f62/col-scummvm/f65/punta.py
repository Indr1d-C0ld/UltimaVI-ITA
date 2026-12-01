#!/usr/bin/env python3
"""punta.py: col cursore di T (Parla) gia' aperto, porta il cursore sul fuoco fatuo piu' vicino e preme Invio.

    python3 punta.py NOME CX CY [--prova]

NOME e' la partita di mano65.py; CX CY e' dove sta ora il cursore, in caselle dall'Avatar (positivo a destra e in
basso). Il fuoco fatuo si muove: si fotografa la finestra, si cercano le macchie blu (0,0,173) di almeno 30 pixel
nella mappa (il fuoco fatuo nel fotogramma «pallino»; quelle piu' piccole sono fiori), si sceglie la piu' vicina al
cursore e si mandano i tasti di fila, subito, poi Invio. Geometria della finestra 640x480 di col65.CFG: caselle di
32 pixel, centro della casella dell'Avatar a (174, 213) (misurato sul cursore, esiti/wisp77/w02-w03). Con --prova
non preme Invio. Stampa la nuova posizione del cursore.
"""
import os
import subprocess
import sys
import tempfile
import time
from collections import defaultdict

from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import col65  # noqa: E402

AV = (174, 213)


def macchie(png):
    im = Image.open(png).convert('RGB')
    b = defaultdict(list)
    for x in range(20, 335):
        for y in range(45, 375):
            r, g, bl = im.getpixel((x, y))
            if bl > 150 and r < 90 and g < 90:
                b[(x // 32, y // 32)].append((x, y))
    out = []
    for v in b.values():
        if len(v) >= 30:
            mx = sum(p[0] for p in v) / len(v)
            my = sum(p[1] for p in v) / len(v)
            out.append((round((mx - AV[0]) / 32), round((my - AV[1]) / 32), len(v)))
    return out


def tasto(w, k):
    subprocess.run(['xdotool', 'keydown', '--window', w, k], env=col65.ENV)
    time.sleep(0.04)
    subprocess.run(['xdotool', 'keyup', '--window', w, k], env=col65.ENV)
    time.sleep(0.06)


def main():
    nome, cx, cy = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    prova = '--prova' in sys.argv
    w = col65.finestra()
    for giro in range(40):
        f = tempfile.NamedTemporaryFile(suffix='.png', delete=False).name
        col65.schermata(w, f)
        m = macchie(f)
        os.remove(f)
        if not m:
            time.sleep(0.2)
            continue
        dx, dy, n = min(m, key=lambda t: abs(t[0] - cx) + abs(t[1] - cy))
        seq = (['Right'] * (dx - cx) if dx > cx else ['Left'] * (cx - dx)) + \
              (['Down'] * (dy - cy) if dy > cy else ['Up'] * (cy - dy))
        for k in seq:
            tasto(w, k)
        cx, cy = dx, dy
        if not prova:
            tasto(w, 'Return')
        print('giro %d: macchie %s, cursore %d %d, tasti %s%s' % (giro, m, cx, cy, ' '.join(seq),
                                                               '' if prova else ' Return'))
        return 0
    print('nessun fuoco fatuo visto; cursore %d %d' % (cx, cy))
    return 1


if __name__ == '__main__':
    sys.exit(main())
