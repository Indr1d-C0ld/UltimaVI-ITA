#!/usr/bin/env python3
"""confronta_converse.py PRIMA DOPO: confronta voce per voce CONVERSE.A e CONVERSE.B di due cartelle di gioco (dialoghi
decompressi) e stampa le voci diverse col nome del listato e le lunghezze; in fondo il dialogo piu' lungo di DOPO.
Per il collaudo F6.4: PRIMA = build/ul6 (la build vera della F6.3), DOPO = la build --out di prova."""
import os
import sys
sys.path.insert(0, '/data/claude/ultima6/tools')
import u6conv  # noqa: E402
import u6it  # noqa: E402
import u6lib  # noqa: E402

prima, dopo = sys.argv[1], sys.argv[2]
diverse = []
lunghe = []
for lettera in 'AB':
    a = u6lib.read(open(os.path.join(prima, 'CONVERSE.' + lettera), 'rb').read(), 4)
    b = u6lib.read(open(os.path.join(dopo, 'CONVERSE.' + lettera), 'rb').read(), 4)
    orig = u6lib.read(u6it.rd('CONVERSE.' + lettera), 4)
    if len(a) != len(b):
        print('CONVERSE.%s: %d voci prima, %d dopo' % (lettera, len(a), len(b)))
    for k in range(max(len(a), len(b))):
        ra = a[k] if k < len(a) else None
        rb = b[k] if k < len(b) else None
        sa = u6lib.unpack_converse(ra)[0] if ra else b''
        sb = u6lib.unpack_converse(rb)[0] if rb else b''
        if orig[k] is None:
            continue
        sid = u6it.script_id(lettera, k, u6conv.parse(u6lib.unpack_converse(orig[k])[0]))
        lunghe.append((len(sb), sid))
        if sa != sb:
            diverse.append((sid, len(sa), len(sb)))
for sid, la, lb in diverse:
    print('diversa  %-22s %5d -> %5d (%+d)' % (sid, la, lb, lb - la))
print('voci diverse: %d' % len(diverse))
lunghe.sort(reverse=True)
print('piu\' lunghi dopo:', ', '.join('%s %d' % (s, n) for n, s in lunghe[:5]))
