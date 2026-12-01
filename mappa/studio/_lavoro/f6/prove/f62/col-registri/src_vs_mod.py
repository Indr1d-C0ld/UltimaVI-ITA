#!/usr/bin/env python3
"""Le citazioni src/converse/X.u6s:N nei JSON del sito per i listati che la F6.5 ha portato o cambiato in mod/converse:
la riga citata dell'originale esiste ancora, uguale, nel listato di mod (cioe' il gioco la esegue ancora)? Se no, la
citazione descrive un comportamento che la mod ha cambiato."""
import json, os, re, sys
P = '/data/claude/ultima6'
F65 = ['A075_Sandy', 'A035_Ephemerides', 'A061_Pridgarm', 'B017_Homer', 'B057_Morchella', 'A095_Charlotte', 'B002_Mortude',
       'A026_Tiberius', 'A037_Dargoth', 'A065_Tara', 'A081_Tobatha', 'A087_Dezana', 'B049_Stephanie']
rx = re.compile(r'src/converse/((?:%s)\.u6s):((?:\d+(?:-\d+)?)(?:,\s*\d+(?:-\d+)?)*)' % '|'.join(F65))
def walk(o, path):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, path + (str(k),))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from walk(v, path + (str(v['id']) if isinstance(v, dict) and 'id' in v else str(i),))
    elif isinstance(o, str): yield path, o
for f in sys.argv[1:] or ['mappa/web/dati/catalogo.json', 'mappa/web/dati/indizi.json', 'mappa/web/dati/reazioni.json']:
    for path, s in walk(json.load(open(os.path.join(P, f))), ()):
        for m in rx.finditer(s):
            src = open(os.path.join(P, 'src/converse', m.group(1))).read().split('\n')
            mod = [x.strip() for x in open(os.path.join(P, 'mod/converse', m.group(1))).read().split('\n')]
            for part in re.split(r',\s*', m.group(2)):
                a, _, b = part.partition('-'); a = int(a); b = int(b) if b else a
                manca = [n for n in range(a, b + 1) if src[n - 1].strip() and src[n - 1].strip() not in mod]
                print('%s %s src/converse/%s:%s %s' % (f, '/'.join(path), m.group(1), part,
                      ('RIGHE CAMBIATE NELLA MOD: ' + '; '.join('%d %r' % (n, src[n-1].strip()[:60]) for n in manca)) if manca else 'ok (ancora nella mod)'))
