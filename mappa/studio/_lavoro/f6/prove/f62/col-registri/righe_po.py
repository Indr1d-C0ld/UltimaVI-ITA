#!/usr/bin/env python3
"""Verificatore dei registri F6.5: ogni citazione traduzione/dialoghi.po:N (anche liste «N, M» e intervalli «N-M»)
nei file JSON del sito e del manuale; confronta il contenuto della riga nel .po di oggi e in quello di prima_f65.
Segnala le citazioni la cui riga e' cambiata di contenuto (quindi, se prima era giusta, ora punta altrove)."""
import json, os, re, sys
P = '/data/claude/ultima6'
PRIMA = P + '/mappa/studio/_lavoro/f6/prima_f65'
po = open(P + '/traduzione/dialoghi.po', encoding='utf-8').read().split('\n')
po0 = open(PRIMA + '/traduzione/dialoghi.po', encoding='utf-8').read().split('\n')
FILES = sys.argv[1:] or ['mappa/web/dati/catalogo.json', 'mappa/web/dati/indizi.json', 'mappa/web/dati/manuale.json',
                         'mappa/manuale/motori.json', 'mappa/web/dati/reazioni.json', 'mappa/web/dati/traguardi_nuovi.json',
                         'mappa/web/dati/traguardi_generali.json']
rx = re.compile(r'dialoghi\.po:((?:\d+(?:-\d+)?)(?:,\s*\d+(?:-\d+)?)*)')
def walk(o, path):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, path + [str(k)])
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + [str(i)])
    elif isinstance(o, str):
        yield path, o
tot = bad = 0
for f in FILES:
    fp = os.path.join(P, f)
    if not os.path.exists(fp):
        continue
    d = json.load(open(fp, encoding='utf-8'))
    for path, s in walk(d, []):
        for m in rx.finditer(s):
            for part in re.split(r',\s*', m.group(1)):
                a, _, b = part.partition('-')
                for n in ([int(a)] + ([int(b)] if b else [])):
                    tot += 1
                    cur = po[n - 1] if n <= len(po) else None
                    old = po0[n - 1] if n <= len(po0) else None
                    if cur != old:
                        bad += 1
                        print('%s %s :%d\n   oggi : %r\n   prima: %r' % (f, '/'.join(path), n, (cur or '')[:110], (old or '')[:110]))
print('citazioni', tot, 'righe cambiate', bad)
