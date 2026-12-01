#!/usr/bin/env python3
"""Chiusura F6.8: le citazioni percorso:riga (anche le brevi «:N» che seguono un percorso pieno) di engines/ultima che
un testo cita PRIMA e DOPO con lo stesso numero, ma la cui riga nell'albero di oggi non e' piu' quella dell'albero di
prima della F6.8 (VECCHIO): citazioni rimaste ferme mentre il codice si e' spostato.
Uso: citazioni_ferme.py VECCHIO TESTO_PRIMA TESTO_OGGI"""
import re, sys, os
R = '/data/claude/ultima6'
def cit(testo):
    s = set()
    for m in re.finditer(r'((?:scummvm-it/)?engines/ultima/[\w/.-]+\.(?:cpp|h)):(\d+)(?:-(\d+))?((?:[^.;\n"]{0,200}?(?:\(|, |e |\s):\d+(?:-\d+)?)*)', testo):
        f = m.group(1).replace('scummvm-it/', '')
        for n in [int(m.group(2))] + [int(x) for x in re.findall(r':(\d+)', m.group(4) or '')]:
            s.add((f, n))
    return s
def riga(base, f, n):
    try:
        l = open(os.path.join(base, f), encoding='utf-8', errors='replace').read().split('\n')
    except OSError:
        return None
    return l[n-1].strip() if 0 < n <= len(l) else '<oltre>'
v, a, b = sys.argv[1:4]
for f, n in sorted(cit(open(a, encoding='utf-8').read()) & cit(open(b, encoding='utf-8').read())):
    x, y = riga(v, f, n), riga(R + '/scummvm-it', f, n)
    if x is not None and y is not None and x != y:
        print('%s:%d\n   prima: %s\n   oggi:  %s' % (f, n, x[:120], y[:120]))
