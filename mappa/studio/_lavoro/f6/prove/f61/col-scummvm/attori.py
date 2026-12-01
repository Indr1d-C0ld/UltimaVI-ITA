#!/usr/bin/env python3
"""attori.py SALVATAGGIO_SCUMMVM N... : posizione e lavoro degli attori N in un salvataggio di Nuvie (ultima6.NNN),
con leggi_scummvm di mappa/salvataggi.py (OBJLIST: posizioni a 0x100 + 3n, lavori a 0x11f1 + n)."""
import sys
sys.path.insert(0, '/data/claude/ultima6/mappa')
import salvataggi
ol = salvataggi.leggi_scummvm(sys.argv[1])[0]
for a in sys.argv[2:]:
    n = int(a)
    b0, b1, b2 = ol[0x100 + 3 * n:0x103 + 3 * n]
    x = b0 | (b1 & 3) << 8
    y = (b1 >> 2) | (b2 & 0xf) << 6
    z = b2 >> 4
    print('attore %3d: %d,%d,%d lavoro 0x%02x' % (n, x, y, z, ol[0x11f1 + n]))
