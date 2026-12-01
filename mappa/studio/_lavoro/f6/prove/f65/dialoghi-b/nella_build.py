#!/usr/bin/env python3
"""F6.5 (dialoghi-b): nei CONVERSE.A/B di una cartella di gioco, il ramo «ha le monete» dei sei guaritori.
Disassembla gli elementi dei sei guaritori e stampa, per ciascuno, le istruzioni fra il controllo OBJCOUNT
dell'offerta e il salto alla resurrezione: dopo la F6.5 c'e' il DELETE dal portatore.

    python3 nella_build.py CARTELLA [CARTELLA...]
"""
import os
import sys
sys.path.insert(0, '/data/claude/ultima6/tools')
import u6conv, u6lib  # noqa: E402

GUARITORI = [('A', 26, 'Tiberius'), ('A', 37, 'Dargoth'), ('A', 65, 'Tara'), ('A', 81, 'Tobatha'),
             ('A', 87, 'Dezana'), ('B', 49, 'Stephanie')]


def ramo(cartella, lettera, k):
    items = u6lib.read(open(os.path.join(cartella, 'CONVERSE.' + lettera), 'rb').read(), 4)
    s, _ = u6lib.unpack_converse(items[k])
    righe = u6conv.to_listing(u6conv.parse(s)).split('\n')
    i = next(n for n, r in enumerate(righe) if 'OBJCOUNT d4:400 LT' in r or 'OBJCOUNT d4:350 LT' in r)
    return len(s), [r.strip() for r in righe[i:i + 6]]


for c in sys.argv[1:]:
    print('==', c)
    for lettera, k, nome in GUARITORI:
        n, rr = ramo(c, lettera, k)
        delete = [r for r in rr if r.startswith('DELETE')]
        print('  %-10s %5d byte  %s' % (nome, n, delete[0] if delete else 'nessun DELETE: ' + ' | '.join(rr[1:4])))
