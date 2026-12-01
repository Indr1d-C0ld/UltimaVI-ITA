#!/usr/bin/env python3
"""Chiusura F6.8: come citazioni_ferme.py, per le citazioni brevi dei documenti (N:views/x.cpp:12, core/x.cpp:12,
nuvie.cpp:12, metaengine.cpp:12, con le «:N» che seguono): quelle che un documento cita prima e dopo con lo stesso
numero ma la cui riga, nell'albero di oggi, non e' piu' quella dell'albero di prima della F6.8 (VECCHIO).
Uso: citazioni_ferme_brevi.py VECCHIO DOC_PRIMA DOC_OGGI"""
import re, sys, os
R = '/data/claude/ultima6/scummvm-it/'
NV = 'engines/ultima/nuvie/'
PAT = re.compile(r'(?:N:|scummvm-it/engines/ultima/nuvie/|engines/ultima/nuvie/)?((?:actors|core|views|keybinding|gui/widgets|gui|misc|save|usecode|script|sound/decoder|sound|menus)/[\w.]+\.(?:cpp|h)|nuvie\.cpp|metaengine\.cpp)`?:(\d+)(?:-\d+)?((?:`?,? ?(?:e )?`?:?\d+(?:-\d+)?)*)')
def cit(t):
    s = set()
    for m in PAT.finditer(t):
        f = NV + m.group(1)
        for n in [int(m.group(2))] + [int(x) for x in re.findall(r':(\d+)', m.group(3) or '')]:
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
    x, y = riga(v, f, n), riga(R, f, n)
    if x is not None and y is not None and x != y:
        print('%s:%d\n   prima: %s\n   oggi:  %s' % (f, n, x[:110], y[:110]))
