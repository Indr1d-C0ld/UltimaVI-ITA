#!/usr/bin/env python3
"""Chiusura F6.8: cerca, in un testo (JSON o markdown), le citazioni percorso:riga dei sorgenti di scummvm-it/engines/
ultima la cui riga, nell'albero di oggi, non e' piu' quella dell'albero di prima della F6.8 (v2.9.0 + prima_f68/
scummvm.diff, ricostruito in VECCHIO). Segue anche le citazioni brevi «:N» che seguono un percorso pieno nella stessa
frase. Stampa: file, riga citata, contenuto di prima, contenuto di oggi. Uso: citazioni_spostate.py VECCHIO FILE..."""
import re, sys, os
R = '/data/claude/ultima6'
vecchio = sys.argv[1]
pat = re.compile(r'((?:scummvm-it/)?engines/ultima/[\w/.-]+\.(?:cpp|h|lua))|(?<![\w/.])(N:)?([\w/]+\.(?:cpp|h)):(\d+)|:(\d+)(?:-(\d+))?')
def riga(base, f, n):
    p = os.path.join(base, f)
    try:
        l = open(p, encoding='utf-8', errors='replace').read().split('\n')
    except OSError:
        return None
    return l[n-1].strip() if 0 < n <= len(l) else '<oltre la fine>'
for nome in sys.argv[2:]:
    testo = open(nome, encoding='utf-8').read()
    for m in re.finditer(r'((?:scummvm-it/)?engines/ultima/[\w/.-]+\.(?:cpp|h)):(\d+)(?:-(\d+))?((?:[^.;\n"]{0,200}?(?:\(|, |e |\s):\d+(?:-\d+)?)*)', testo):
        f = m.group(1).replace('scummvm-it/', '')
        numeri = [int(m.group(2))] + [int(x) for x in re.findall(r':(\d+)', m.group(4) or '')]
        for n in numeri:
            a = riga(vecchio, f, n); b = riga(R + '/scummvm-it', f, n)
            if a is None or b is None or a == b:
                continue
            ctx = testo[max(0, m.start()-60):m.start()].replace('\n', ' ')
            print('%s | %s:%d\n   prima: %s\n   oggi:  %s' % (os.path.relpath(nome, R), f, n, a[:110], b[:110]))
