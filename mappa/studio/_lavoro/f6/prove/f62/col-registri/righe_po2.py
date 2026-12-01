#!/usr/bin/env python3
"""Per ogni campo dei JSON del sito che cita traduzione/dialoghi.po:N, confronta la citazione di oggi con quella dello
stesso campo in prima_f65: se il campo non e' cambiato ma la riga citata ha cambiato contenuto, la citazione e' rimasta
indietro. Se il campo e' cambiato, controlla che le righe nuove abbiano lo stesso contenuto delle vecchie."""
import json, os, re, sys
P = '/data/claude/ultima6'
PRIMA = P + '/mappa/studio/_lavoro/f6/prima_f65'
po = open(P + '/traduzione/dialoghi.po', encoding='utf-8').read().split('\n')
po0 = open(PRIMA + '/traduzione/dialoghi.po', encoding='utf-8').read().split('\n')
rx = re.compile(r'dialoghi\.po:((?:\d+(?:-\d+)?)(?:,\s*\d+(?:-\d+)?)*)')
def walk(o, path):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, path + (str(k),))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from walk(v, path + (str(i),))
    elif isinstance(o, str): yield path, o
def nums(s):
    out = []
    for m in rx.finditer(s):
        for part in re.split(r',\s*', m.group(1)):
            a, _, b = part.partition('-'); out.append(int(a)); 
            if b: out.append(int(b))
    return out
stale = ok = 0
for f in sys.argv[1:] or ['mappa/web/dati/catalogo.json', 'mappa/web/dati/indizi.json', 'mappa/web/dati/manuale.json', 'mappa/manuale/motori.json', 'mappa/web/dati/reazioni.json']:
    cur = dict(walk(json.load(open(os.path.join(P, f))), ()))
    pf = os.path.join(PRIMA, f)
    old = dict(walk(json.load(open(pf)), ())) if os.path.exists(pf) else {}
    for path, s in cur.items():
        n1 = nums(s)
        if not n1: continue
        n0 = nums(old.get(path, ''))
        c1 = [po[n-1] for n in n1]
        if n0 and len(n0) == len(n1):
            c0 = [po0[n-1] for n in n0]
            if c0 != c1:
                stale += 1
                print('NON TORNA', f, '/'.join(path), 'prima', n0, 'oggi', n1)
                for a, b, x, y in zip(n0, n1, c0, c1):
                    if x != y: print('   prima :%d %r\n   oggi  :%d %r' % (a, x[:100], b, y[:100]))
            else: ok += 1
        else:
            print('?', f, '/'.join(path), 'prima', n0, 'oggi', n1)
print('torna', ok, 'non torna', stale)
